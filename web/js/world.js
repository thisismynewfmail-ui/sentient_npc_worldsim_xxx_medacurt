// Client world: chunk storage, streaming from the server, meshing through a worker pool,
// the chunk shader (day/night, seasons, biome colours, snow cover, wetness, cloud shadows, haze and fog) and voxel
// raycasting.
import * as THREE from 'three';
import { setReach } from './cull.js';
import { fetchChunk } from './net.js';
import { T, collisionBoxes, visualBoxes, WORLD_H, sinkInto } from './shapes.js';
import { hexToRgb } from './util.js';
import { CLOUD_GLSL, cloudUniforms } from './cloudfield.js';
import { ANIM_GLSL } from './kit/anim.js';
import { EDGE_GLSL } from './far/shaders.js';
import { SKY_GLSL } from './skyshade.js';
import { modelOf, connOf, setTables } from './kit/index.js';
import { names as kitTextures } from './kit/paint.js';
import { finishNames } from './kit/finish.js';

export const CS = 16, H = WORLD_H, VOL = CS * CS * H;
const PAD = 8;
const W = CS + 2 * PAD;
const NEAR_KIT = 4;          // chunks away beyond which furniture and small things are not drawn (kit meshes, mesher_worker.js)

// the chunks there are, by their names 'cx,cz'.   rev: another one whenever one has come or gone
class Chunks extends Map {
  set(k, v) { this.rev = (this.rev || 0) + 1; return super.set(k, v); }
  delete(k) { this.rev = (this.rev || 0) + 1; return super.delete(k); }
  clear() { this.rev = (this.rev || 0) + 1; super.clear(); }
}

export class ClientChunk {
  constructor(cx, cz) {
    this.cx = cx; this.cz = cz;
    this.ids = null; this.meta = null; this.tiles = {};
    this.version = 0;
    this.light = null;
    this.meshes = [];
    this.dirty = false;
    this.meshing = false;
    this.meshedVersion = -1;
    this.changeCounter = 0;
    this.height = new Uint8Array(256);   // highest rain-blocking block + 1 per column
    this.top = 0;
    this.biomes = null;                  // biome id per column (index (lx << 4) | lz), from the chunk's BIOM trailer
    this.emit = null;                    // what gives off particles or glows (emitters.js), from the mesher
  }
  computeHeights() {
    let top = 0;
    for (let lx = 0; lx < 16; lx++) for (let lz = 0; lz < 16; lz++) {
      const base = ((lx << 4) | lz) * H;
      let hgt = 0;
      for (let y = H - 1; y >= 0; y--) {
        const id = this.ids[base + y];
        if (id && (T.solid[id] || T.liquid[id] || T.leaves[id])) { hgt = y + 1; break; }
      }
      this.height[(lz << 4) | lx] = hgt;
      if (hgt > top) top = hgt;
    }
    this.top = top;
  }
}

// --------------------------------------------------------------------------- shader
const VERT = /* glsl */`
in vec4 aNor;
in vec2 aUv;
in float aLayer;
in vec4 aTint;
in vec4 aLight;
#ifdef KIT
in vec4 aAnim;
#endif
uniform float uTime;
uniform float uWind;
uniform vec2 uWindDir;
uniform float uAltSnowY;
uniform float uWindowLit;
uniform vec3 uSunDir;
out vec3 vUv;
out vec4 vTint;
out vec3 vLight;
out vec4 vExtra;
out float vWetE;
out vec3 vNormal;
out vec3 vWorld;
out float vDist;
out float vCloudLit;
flat out float vFlag;
out vec3 vSign;
${CLOUD_GLSL}
#ifdef KIT
${ANIM_GLSL}
// a piece of the kit (kit/): its part moved, its colour in the tint, how it shines beside its normal, its shade in the light
void main() {
  vec3 p = position, n = aNor.xyz / 127.0;
  vec3 cell = (modelMatrix * vec4(floor(aAnim.yzw / 128.0), 1.0)).xyz;
  kitMove(p, n, aAnim, uTime, fract(sin(dot(cell, vec3(12.9898, 4.1414, 78.233))) * 437.5453) * 6.2832, uWind, cameraPosition - modelMatrix[3].xyz);
  if (aAnim.x > 59.5 && aAnim.x < 60.5) p = mix(aAnim.yzw / 128.0, p, smoothstep(0.0, 0.06, uWindowLit));      // (a beam of light is there by night)
  vec4 wp = modelMatrix * vec4(p, 1.0);
  vWorld = wp.xyz;
  vec4 mv = viewMatrix * wp;
  gl_Position = projectionMatrix * mv;
  vDist = length(mv.xyz);
  vUv = vec3(aUv / 4096.0, aLayer);
  vTint = aTint / 255.0;
  if (aAnim.x > 89.5) {          // a window from afar: lit behind by night, some of them, fewer as the night goes on
    float r = fract(sin(dot(floor(cell / vec3(2.0, 1.0, 2.0)), vec3(27.17, 91.7, 53.3))) * 9137.31);
    if (r < uWindowLit) vTint = vec4(mix(vec3(1.0, 0.72, 0.36), vec3(0.95, 0.85, 0.66), fract(r * 37.0)) * 1.5, 0.92);
  }
  vLight = vec3(aLight.x, aLight.y, aLight.z / 255.0);
  float sw = max(0.0, aLight.w - 1.0), open = step(0.5, aLight.w);
  float high = step(127.5, sw);
  sw -= high * 128.0;
  float perm = floor(sw / 32.0);
  sw -= perm * 32.0;
  vWetE = open;
  vExtra = vec4(open, sw / 16.0, max(perm / 3.0, high * step(uAltSnowY, wp.y)), aNor.w / 100.0);
  vNormal = n;
  vCloudLit = cloudLit(wp.xyz, uSunDir);
  vFlag = 0.0;
  vSign = vec3(0.0);
}
#else
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  float flag = aTint.w;
  if (flag == 2.0 || flag == 9.0) {
    float s = sin(uTime * 1.6 + wp.x * 0.6 + wp.z * 0.45 + wp.y * 0.3);
    wp.xz += uWindDir * s * 0.035 * (0.4 + uWind);
    wp.y += cos(uTime * 1.3 + wp.x * 0.8) * 0.01 * (0.4 + uWind);
  } else if (flag == 4.0 || flag == 5.0 || flag == 7.0 || flag == 10.0) {
    float top = 1.0 - aUv.y / 16.0;
    float s = sin(uTime * 2.1 + wp.x * 0.9 + wp.z * 0.7);
    wp.xz += uWindDir * s * 0.09 * top * (0.3 + uWind);
  } else if (flag == 3.0 && abs(aNor.y) > 0.5) {
    wp.y += (sin(uTime * 1.3 + wp.x * 0.9) + cos(uTime * 1.07 + wp.z * 0.8)) * 0.025 * (0.6 + uWind) - 0.04;
  }
  vWorld = wp.xyz;
  vec4 mv = viewMatrix * wp;
  gl_Position = projectionMatrix * mv;
  vDist = length(mv.xyz);
  vUv = vec3(aUv / 16.0, aLayer);
  vTint = aTint;
  // light: sky and block light (0..240) and ambient occlusion; the same byte carries how open to the sky it is
  float lz = aLight.z;
  float e = floor(lz / 4.0);
  vLight = vec3(aLight.x, aLight.y, (lz - e * 4.0) / 3.0);
  // snow byte: snow factor (5 bits), lasting snow (2 bits), lasting snow up high (1 bit)
  float sw = aLight.w;
  float high = step(127.5, sw);
  sw -= high * 128.0;
  float perm = floor(sw / 32.0);
  sw -= perm * 32.0;
  // open to the sky: a top face as a fraction (snow and wet alike); a side face as its own column (the snow on top
  // hanging over its edge) and the air in front of it (rain wetting it)
  bool side = abs(aNor.y) < 0.5;
  float own = side ? mod(e, 2.0) : e / 63.0;
  vWetE = side ? floor(e / 2.0) * 0.7 : e / 63.0;
  vExtra = vec4(own, sw / 16.0, max(perm / 3.0, high * step(uAltSnowY, wp.y)), aNor.w / 100.0);
  vNormal = aNor.xyz;
  vCloudLit = cloudLit(wp.xyz, uSunDir);
  vFlag = flag;
  // a sign (flags 11 and 12, mesher_worker.js): where in its lettering this corner is, and the sign's style
  vSign = flag >= 11.0 ? vec3(mod(aTint.z, 2.0), mod(floor(aTint.z / 2.0), 2.0), floor(aTint.z / 4.0)) : vec3(0.0);
}
#endif`;

const FRAG = /* glsl */`
precision highp float;
precision highp int;
precision highp sampler2DArray;
uniform sampler2DArray uAtlas;
uniform float uDaylight;
uniform vec3 uSkyColor;
uniform vec3 uTorchColor;
uniform vec3 uFogColor;
uniform vec3 uFogSun;
uniform vec3 uHazeDir;
uniform float uHaze;
uniform float uFogNear;
uniform float uFogFar;
uniform float uFarOn;            // the horizon is drawn (far/): the edge of what is loaded dissolves into it
uniform float uSnow;
uniform float uWet;
uniform vec3 uGrass;
uniform vec3 uLeaf;
uniform float uAlphaTest;
uniform float uKitBlend;
uniform float uMinLight;
uniform vec3 uSunDir;
uniform vec3 uSunColor;
uniform vec3 uAmbColor;
uniform float uTime;
uniform float uFlash;
uniform float uCut;
uniform float uSnowField[16];
uniform vec4 uSnowWin;
uniform float uSnowMax;
uniform float uGroundFx;
uniform float uTintOn;
uniform sampler2D uShadowMap;
uniform mat4 uShadowMat;
uniform float uShadowOn;
uniform highp sampler2DArray uSignTex;
uniform vec4 uSignInk[16];
uniform vec4 uSignBoard[16];
// the living hall of the nearest v2 hive of the Hollow (CLIENT 3.9; hollow/conduits.js writes them, each value moved at
// most 0.02 a frame): its extent (x0, z0, x1, z1), its heights (lowest floor, the surface band, the bound between decks
// 1 and 2, between 2 and 3), the breath, the beat, the camera's deck's power and how much of it is on, each deck's power,
// and the atlas layers of its flesh, lumen veins, lamps, lumen conduits, resin, glass, bars (-1: none)
uniform vec4 uHiveBox;
uniform vec4 uHiveY;
uniform vec4 uHiveLive;
uniform vec3 uHivePw;
uniform int uLive[8];
uniform vec4 uLamps[4];          // lights that go about (android/lamps.js): x, y, z, how bright
uniform int uLampN;
uniform vec4 uFire[6]; uniform float uFireV;           // hot metal: where, how strong (android/plant/view.js) - and the hall it burns in: nothing past its walls is lit by it
uniform vec3 uFireLo, uFireHi;
uniform int uFireN;
uniform float uMist;              // how much of its light hangs in the air there
uniform vec2 uHallL; uniform sampler2D uHallMap;      // the lamps of that hall, seen from above (android/plant/hall.js): how much falls on what is highest, how high that is, is it in there, what falls below it
uniform vec4 uHallBox, uHallK;   // where the map lies (x, z, one over how wide, how deep); how much of all this there is, its lowest point, how tall it is
uniform vec3 uHallC;             // the lamps' colour
uniform vec4 uGlint[10];         // lamps and lit signs a wet street mirrors (glow.js): x, y, z, how bright; their colours, and half their height
uniform vec4 uGlintC[10];
uniform int uGlintN;
uniform float uDrops;            // how hard it rains
uniform vec2 uUnder;             // the eye is under water: where its surface is, and 1
in vec3 vSign;
in vec3 vUv;
in vec4 vTint;
in vec3 vLight;
in vec4 vExtra;
in float vWetE;
in vec3 vNormal;
in vec3 vWorld;
in float vDist;
in float vCloudLit;
flat in float vFlag;
out vec4 fragColor;
${SKY_GLSL.replace(/uSunDir/g, 'uSkySun')}
${EDGE_GLSL}
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(h2(i), h2(i + vec2(1, 0)), u.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), u.x), u.y);
}
// the per-column snow threshold, exactly as sentient/sim/weather.py snow_threshold(): the same integer hash and
// value noise, so the white here and the snow blocks the server lays agree column for column
uint h32(int x, int z, uint s) {
  uint h = uint(x) * 374761393u + uint(z) * 668265263u + s * 2246822519u;
  h = (h ^ (h >> 13u)) * 1274126177u;
  return h ^ (h >> 16u);
}
float u01(uint h) { return float(h & 0xffffffu) / 16777216.0; }
float snowThreshold(ivec2 c) {
  int gx = int(floor(float(c.x) / 8.0)), gz = int(floor(float(c.y) / 8.0));
  float fx = float(c.x - gx * 8) / 8.0, fz = float(c.y - gz * 8) / 8.0;
  float u = fx * fx * (3.0 - 2.0 * fx), v = fz * fz * (3.0 - 2.0 * fz);
  float a = u01(h32(gx, gz, 1u)), b = u01(h32(gx + 1, gz, 1u)), cc = u01(h32(gx, gz + 1, 1u)), d = u01(h32(gx + 1, gz + 1, 1u));
  float ab = a + (b - a) * u, cd = cc + (d - cc) * u;
  return 0.15 + 0.7 * (ab + (cd - ab) * v) + 0.15 * u01(h32(c.x, c.y, 2u));
}
// the regional snow depth (layers) at a column centre: bilinear over the server's weather cells, as it samples them
float snowDepth(vec2 p) {
  float G = uSnowWin.z;
  float fx = clamp(p.x / uSnowWin.w - 0.5, 0.0, G - 1.001), fz = clamp(p.y / uSnowWin.w - 0.5, 0.0, G - 1.001);
  float ix = floor(fx), iz = floor(fz);
  float tx = fx - ix, tz = fz - iz;
  int lx = int(clamp(ix - uSnowWin.x, 0.0, 2.0)), lz = int(clamp(iz - uSnowWin.y, 0.0, 2.0));
  float a = uSnowField[lz * 4 + lx], b = uSnowField[lz * 4 + lx + 1], c = uSnowField[lz * 4 + lx + 4], d = uSnowField[lz * 4 + lx + 5];
  return (a * (1.0 - tx) + b * tx) * (1.0 - tz) + (c * (1.0 - tx) + d * tx) * tz;
}
// sun shadows (shadows.js): is this point behind something in the depth map drawn from the sun? 3 x 3 filtered,
// fading out toward the edge of the map
float sunShadow(vec3 wp, vec3 n, float ndl) {
  vec4 sc = uShadowMat * vec4(wp + n * (0.03 + 0.09 * (1.0 - ndl)), 1.0);
  vec3 p = sc.xyz / sc.w;
  float edge = max(abs(p.x - 0.5), abs(p.y - 0.5));
  if (edge > 0.5 || p.z > 1.0) return 1.0;
  vec2 texel = 1.0 / vec2(textureSize(uShadowMap, 0));
  float s = 0.0;
  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) s += step(p.z - 0.00012, texture(uShadowMap, p.xy + vec2(float(i), float(j)) * texel).r);
  return mix(s / 9.0, 1.0, smoothstep(0.42, 0.5, edge));
}
// a sign's lettering (signs.js draws it, a layer of uSignTex per sign): x the ink's coverage at uv, y the raw coverage
// (a glowing style's halo). Crisp up close (the bilinear coverage sharpened about its edge over about a pixel), four
// taps over the pixel when one spans several texels, an even tone once the letters are too small to read.
// fp: texels per pixel, fw: the pixel's size in uv (both taken outside any branch).
vec2 signInk(float L, vec2 uv, float fp, vec2 fw) {
  if (fp <= 1.0) {
    float raw = textureLod(uSignTex, vec3(uv, L), 0.0).r;
    float w = clamp(fp * 0.5, 0.05, 0.5);
    return vec2(smoothstep(0.5 - w, 0.5 + w, raw), raw);
  }
  vec2 d = fw * 0.25;
  float c = 0.25 * (textureLod(uSignTex, vec3(uv - d, L), 0.0).r + textureLod(uSignTex, vec3(uv + vec2(d.x, -d.y), L), 0.0).r
    + textureLod(uSignTex, vec3(uv + vec2(-d.x, d.y), L), 0.0).r + textureLod(uSignTex, vec3(uv + d, L), 0.0).r);
  float s = mix(smoothstep(0.0, 1.0, c), c, smoothstep(1.0, 2.0, fp));
  return vec2(mix(s, 0.1, smoothstep(4.0, 10.0, fp)), c);
}
// the net of light the waves cast on what lies under them
float net(vec2 p) {
  p = floor(p * 16.0) / 16.0;
  float a = 1.0 - abs(vnoise(p * 0.8 + vec2(uTime * 0.21, uTime * 0.13)) * 2.0 - 1.0), b = 1.0 - abs(vnoise(p * 1.15 - vec2(uTime * 0.16, uTime * -0.19) + 9.0) * 2.0 - 1.0);
  return pow(a * b, 5.0) * 2.4;
}

// wet ground gives back what is above it: the sky at a glancing look, and by night every lamp and sign as a streak drawn out toward
// the eye - bright and whole where water stands in the hollows, broken on the rough stone between.  Rain sets rings in the puddles
vec3 wetMirror(float wet, vec3 P, vec3 light) {
  vec2 q = floor(P.xz * 16.0) / 16.0;
  vec3 V = normalize(cameraPosition - P);
  float pud = smoothstep(0.44, 0.6, vnoise(q * 0.42 + 7.0) * 0.66 + vnoise(q * 1.9) * 0.34), mir = wet * mix(0.3, 1.0, pud);
  float fr = 0.04 + 0.96 * pow(1.0 - clamp(V.y, 0.0, 1.0), 4.0), dist = length(cameraPosition.xz - P.xz);
  float ring = 0.0;
  if (uDrops > 0.02 && dist < 26.0) {
    vec2 c = floor(P.xz * 1.6), o = vec2(h2(c + 3.0), h2(c + 11.0)) * 0.6 + 0.2;
    float t = fract(uTime * (0.7 + 0.5 * h2(c)) + h2(c + 5.0)), r = length(floor((fract(P.xz * 1.6) - o) * 10.0 + 0.5) / 10.0);
    ring = (1.0 - smoothstep(0.03, 0.1, abs(r - t * 0.42))) * (1.0 - t) * uDrops * pud;
  }
  vec3 up = mix(uFogColor, uAmbColor * uDaylight, 0.35);
  vec3 col = up * mir * (fr * 0.62 + 0.03) + (up * 0.5 + light * 0.08) * ring * 0.5;
  if (uGlintN > 0) {
    vec3 shine = vec3(0.0);
    float H = max(0.4, cameraPosition.y - P.y), broken = 0.55 + 0.9 * h2(q * 3.1 + floor(uTime * 5.0) * uDrops * 0.13) * (1.0 - 0.6 * pud) - 0.35 * (1.0 - pud);
    for (int i = 0; i < uGlintN; i++) {
      float h = uGlint[i].y - P.y, hh = uGlintC[i].w;
      if (h < 0.3 || h - hh > 18.0) continue;
      vec2 F = uGlint[i].xz - cameraPosition.xz, rel = q - cameraPosition.xz;
      float L = max(length(F), 0.01);
      vec2 dir = F / L;
      float a0 = L * H / (H + h + hh), a1 = L * H / (H + max(0.2, h - hh)), along = dot(rel, dir), side = abs(dot(rel, vec2(-dir.y, dir.x)));     // (where its image lies, from its top to its foot)
      float a = along < a0 ? (along - a0) / (a0 * 0.42 + 0.5) : along > a1 ? (along - a1) / ((L - a1) * 0.75 + 0.35) : 0.0, s = side / (0.15 + 0.03 * max(along, 0.0) + ring * 0.3);
      shine += uGlintC[i].rgb * uGlint[i].w * exp(-s * s - a * a);
    }
    col += shine * mir * broken * (0.4 + 0.6 * fr) * mix(1.5, 2.6, pud);
  }
  return col;
}

void main() {
  if (vWorld.y > uCut) discard;
  if (uFarOn > 0.5 && smoothstep(uFogNear, uFogFar, length(vWorld.xz - cameraPosition.xz)) > ign(gl_FragCoord.xy)) discard;
  vec4 tex = texture(uAtlas, vUv);
  float flag = vFlag;
  vec2 signFw = fwidth(vSign.xy);
  float signFp = max(signFw.x * float(textureSize(uSignTex, 0).x), signFw.y * float(textureSize(uSignTex, 0).y));
  if (flag == 3.0) {
    // the surface has two faces, one for the eye above and one for the eye below it: only the one that looks at it is drawn
    if (abs(vNormal.y) > 0.5 && (cameraPosition.y - vWorld.y) * vNormal.y < 0.0) discard;
    // animated water: scroll two layers
    vec4 t2 = texture(uAtlas, vec3(vUv.xy + vec2(uTime * 0.02, uTime * 0.013), vUv.z));
    tex = mix(tex, t2, 0.5);
  }
  if (tex.a < uAlphaTest) discard;
  vec3 col = tex.rgb;
#ifdef KIT
  // the piece's colour goes in as far as this texel takes it (kit/paint.js: its alpha says so; a neutral texture's mean is 200)
  float a0 = textureLod(uAtlas, vUv, 0.0).a;
  float takes = uKitBlend > 0.5 || a0 < 0.5 ? 1.0 : clamp((a0 - 0.53) * 2.2, 0.0, 1.0);
  col *= mix(vec3(1.0), vTint.rgb * 1.275, takes);
  vec3 kitCol = col;
#endif
  // inside the living hall's box and band (never the surface, never above it): which of its layers this is, and its deck's
  // power - nothing here moves geometry (a neighbouring face would open a seam), only light and colour
  float hiveOn = 0.0, hivePw = 1.0;
  int hiveL = -1;
  if (uHiveLive.w > 0.0 && vWorld.x >= uHiveBox.x && vWorld.x <= uHiveBox.z && vWorld.z >= uHiveBox.y && vWorld.z <= uHiveBox.w
      && vWorld.y >= uHiveY.x && vWorld.y < uHiveY.y) {
    hiveOn = uHiveLive.w;
    hivePw = vWorld.y >= uHiveY.z ? uHivePw.x : (vWorld.y >= uHiveY.w ? uHivePw.y : uHivePw.z);
    int L = int(vUv.z + 0.5);
    for (int i = 0; i < 7; i++) if (uLive[i] >= 0 && L == uLive[i]) hiveL = i;
    // flesh and lumen veins: the brighter (vein) texels gain a little of their own colour with each beat, the whole a
    // faint swell with the breath
    if (hiveL == 0 || hiveL == 1) {
      float vein = smoothstep(0.25, 0.6, dot(tex.rgb, vec3(0.3, 0.59, 0.11)));
      col += col * hiveOn * (0.12 * uHiveLive.y * vein + 0.04 * uHiveLive.x);
    }
  }
  // biome colour (blended across borders by the mesher) laid over the half-desaturated texture, so the painted detail
  // stays; the season moves it from its summer look as far as this land and plant follow the seasons (vExtra.w)
  float sr = vExtra.w;
  vec3 bm = vTint.rgb / 128.0;
  vec3 recol = mix(vec3(dot(tex.rgb, vec3(0.3, 0.59, 0.11))), tex.rgb, 0.5) * bm;
  bool tint = uTintOn > 0.5;
  if (flag == 1.0 || flag == 4.0 || flag == 8.0) {
    // meadows are never one flat green: broad drier (yellower) and lusher (deeper) patches, and a finer mottle
    float dry = smoothstep(0.35, 0.85, vnoise(vWorld.xz * 0.018 + 17.0));
    float lush = smoothstep(0.45, 0.9, vnoise(vWorld.xz * 0.031 - 5.0));
    vec3 season = uGrass / vec3(1.0, 1.0, 0.86);
    vec3 base = tint ? recol : tex.rgb * vec3(1.0, 1.0, 0.86);
    if (tint) season = mix(vec3(1.0), season, sr);
    vec3 grass = base * season * mix(vec3(1.0), vec3(1.14, 1.02, 0.7), dry * 0.75) * mix(vec3(1.0), vec3(0.84, 0.92, 0.86), lush * 0.6)
      * (0.93 + 0.14 * vnoise(vWorld.xz * 0.11));
    // a grass block's side: only its green fringe takes the colour
    col = flag == 8.0 ? mix(col, grass, smoothstep(0.0, 0.05, tex.g - max(tex.r, tex.b))) : grass;
  }
  else if (flag == 2.0) {
    vec3 season = uLeaf / vec3(0.92, 1.0, 0.88);
    vec3 base = tint ? recol : tex.rgb * vec3(0.92, 1.0, 0.88);
    if (tint) season = mix(vec3(1.0), season, sr);
    col = base * season * (0.94 + 0.12 * vnoise(vWorld.xz * 0.11 + vWorld.y));
  }
  else if (flag == 9.0) col *= 0.95 + 0.1 * vnoise(vWorld.xz * 0.11 + vWorld.y);
  else if (flag == 10.0) col *= mix(vec3(1.0), uGrass / vec3(1.0, 1.0, 0.86), 0.3);
  else if (flag == 5.0) { float wht = step(0.7, min(tex.r, min(tex.g, tex.b))); col = mix(col, vTint.rgb / 255.0, wht * 0.92); }
  else if (flag == 7.0) col *= mix(vec3(1.0), uGrass, 0.35);
  else if (flag == 3.0 && tint) col *= bm;
  // a sign (11: a face with lettering, 12: the rest of a lettered sign): the board in its style's paint (or a chalkboard
  // face in its frame), then the ink, before the light - painted, carved, a glowing tube or gilt (signtext.js STYLES)
  vec3 signEmit = vec3(0.0), signGold = vec3(0.0);
  if (flag >= 11.0) {
    int st = int(vSign.z + 0.5);
    vec4 bd = uSignBoard[st];
    vec2 q = vSign.xy;
    if (bd.a < 0.5) col *= bd.rgb;
    else if (bd.a > 1.5) col = mix(vec3(dot(col, vec3(0.3, 0.59, 0.11))), col, 0.25) * bd.rgb;      // weathered silver-grey
    else if (flag == 11.0) col = min(min(q.x, 1.0 - q.x) * 1.6, min(q.y, 1.0 - q.y)) < 0.055
      ? vec3(0.34, 0.24, 0.15) * (0.88 + 0.24 * vnoise(q * vec2(30.0, 4.0))) : bd.rgb * (0.88 + 0.24 * vnoise(q * vec2(24.0, 15.0)));
    if (flag == 11.0) {
      vec4 ink = uSignInk[st];
      float L = floor(vTint.x + vTint.y * 256.0 + 0.5);
      vec2 c = signInk(L, q, signFp, signFw);
      float k = c.x * (signFp < 1.5 ? 0.86 + 0.14 * vnoise(q * vec2(90.0, 56.0)) : 0.93);   // worn a little (seen up close)
      if (ink.a < 0.5) col = mix(col, ink.rgb, k * 0.94);
      else if (ink.a < 1.5) {
        // cut into the board: dark in the groove, its upper wall in shadow, its lower wall catching the light
        float dv = 1.5 / float(textureSize(uSignTex, 0).y);
        float up = signFp < 2.0 ? signInk(L, q - vec2(0.0, dv), signFp, signFw).x : c.x;
        float dn = signFp < 2.0 ? signInk(L, q + vec2(0.0, dv), signFp, signFw).x : c.x;
        col *= 1.0 - 0.55 * k - 0.3 * k * (1.0 - up) + 0.5 * k * (1.0 - dn);
        col = mix(col, ink.rgb, k * 0.6);
      } else if (ink.a < 2.5) {
        // a glowing tube (neon, a backlit panel): dull glass by day, its own light and a halo after the light
        col = mix(col, ink.rgb * 0.45, c.x);
        signEmit = ink.rgb * (c.x * 0.95 + clamp(c.y * 2.2, 0.0, 1.0) * (1.0 - c.x) * 0.5);
      } else {
        col = mix(col, ink.rgb * 0.8, k);
        signGold = ink.rgb * k;
      }
    }
  }
  float sky = vLight.x / 240.0;
  float blk = vLight.y / 240.0;
  float ao = vLight.z;
  float skyF = pow(sky, 1.7);
  float blkF = pow(blk, 1.5);
  // the hive's halls go dark as its power fails (its lamps are lumen nodes fed by it)
  blkF *= mix(1.0, 0.35 + 0.65 * smoothstep(0.05, 0.6, hivePw), hiveOn);
  vec3 N = normalize(vNormal + vec3(0.0001));
  bool plant = flag == 4.0 || flag == 5.0 || flag == 7.0 || flag == 10.0;
  if (plant) N = normalize(N * 0.35 + vec3(0.0, 1.0, 0.0));       // (blades and leaves turn every way: they take the light of the ground they stand on)
  for (int i = 0; i < uLampN; i++) {
    vec3 to = uLamps[i].xyz - vWorld;
    float d = length(to), near = clamp(1.0 - d / 10.0, 0.0, 1.0);
    if (near > 0.0) blkF = max(blkF, uLamps[i].w * near * near * (0.34 + 0.66 * clamp(dot(N, to / max(d, 0.01)) * 1.4, 0.0, 1.0)));
  }
  float hallP = 0.0;
  if (uHallK.x > 0.001 && all(greaterThan(vWorld, uFireLo)) && all(lessThan(vWorld, uFireHi))) {
    float hy = vWorld.y + N.y * 0.1 - uHallK.y, hl = uHallK.w > 1.5 ? clamp(floor(hy / uHallK.z), 0.0, uHallK.w - 1.0) : 0.0; vec2 hu = (vWorld.xz + N.xz * 0.4 - uHallBox.xy) * uHallBox.zw; if (uHallK.w > 1.5) hu.y = (clamp(hu.y, 0.004, 0.996) + hl) / uHallK.w;      // (four halls over each other: four maps in one)
    vec4 hm = textureLod(uHallMap, hu, 0.0);
    float in_ = smoothstep(0.4, 0.6, hm.b) * uHallK.x, over = smoothstep(-0.6, -0.15, hy - (hl + hm.g) * uHallK.z);
    blkF = mix(blkF, blkF * (uHallL.x + uHallL.y * blkF), in_); skyF *= 1.0 - 0.72 * in_; hallP = 2.0 * mix(hm.a, hm.r, over) * (N.y > 0.5 ? 1.0 : N.y < -0.5 ? 0.06 : 0.46) * in_;
  }
  // outdoors: cool light from the whole sky (strongest on upward faces) plus warm direct sun (or moon) on the
  // faces turned toward it - shadowed sides go cool and soft, sunlit ones warm, like real daylight; drifting
  // clouds take the direct light away as their shadows pass
  float ndl = max(0.0, dot(N, uSunDir));
  float sunF = ndl * vCloudLit;
  if (uShadowOn > 0.5 && ndl > 0.0 && sky > 0.3) sunF *= sunShadow(vWorld, N, ndl);
  float hemi = 0.7 + 0.3 * N.y;
  vec3 outdoor = uAmbColor * hemi + uSunColor * sunF;
  vec3 light = outdoor * skyF * uDaylight + uTorchColor * blkF * (1.0 - 0.45 * skyF * uDaylight);
  light += vec3(uMinLight) * (0.35 + 0.65 * sky) + uHallC * hallP;
  light += vec3(0.85, 0.9, 1.0) * uFlash * sky;
  // indoors and at night (little direct light) the faces keep a gentle fixed shading so shapes stay readable
  float fixedShade = N.y > 0.5 ? 1.0 : (N.y < -0.5 ? 0.6 : (abs(N.x) > 0.5 ? 0.8 : 0.9));
#ifdef KIT
  fixedShade = N.y * N.y * (N.y > 0.0 ? 1.0 : 0.6) + N.x * N.x * 0.8 + N.z * N.z * 0.9;
#endif
  float direct = clamp(skyF * uDaylight * 1.2, 0.0, 1.0);
  float dirShade = mix(fixedShade, 1.0, direct * 0.85);
  float aoF = 0.38 + 0.62 * ao;
#ifdef KIT
  aoF = ao;
#endif
  vec3 bare = col;
  col *= light * dirShade * aoF;
  if (uFireN > 0 && all(greaterThan(vWorld, uFireLo)) && all(lessThan(vWorld, uFireHi))) {
    float fl = 0.0;
    for (int i = 0; i < uFireN; i++) { vec3 to = uFire[i].xyz - vWorld; float q = dot(to, to) + to.y * to.y * uFireV, e = clamp(1.0 - q / 520.0, 0.0, 1.0); fl += uFire[i].w * e * e / (1.0 + q * 0.05) * clamp(dot(N, to * inversesqrt(q + 0.01)) * 0.74 + 0.26, 0.0, 1.0); }
    fl /= 1.0 + 0.5 * fl; col += (bare * vec3(1.7, 0.62, 0.17) + vec3(0.02, 0.008, 0.002)) * fl * aoF;
  }
#ifdef KIT
  // polish and glaze: a highlight from the sun and one from the lamps' glow about it, stronger at a glancing look
  float gl = vExtra.w;
  if (gl > 0.02) {
    vec3 toEye = normalize(cameraPosition - vWorld);
    vec3 hs = normalize(toEye + uSunDir), hl = normalize(toEye + vec3(0.35, 0.86, 0.36));
    float rim = pow(1.0 - clamp(dot(N, toEye), 0.0, 1.0), 4.0);
    float sSun = pow(max(0.0, dot(N, hs)), 18.0 + 40.0 * gl) * sunF * skyF * uDaylight;
    float sLamp = pow(max(0.0, dot(N, hl)), 10.0 + 22.0 * gl) * (blkF * 0.55 + skyF * uDaylight * 0.16);
    vec3 tone = mix(vec3(1.0), kitCol * 1.6, gl > 0.65 ? 0.55 : 0.2);
    col += gl * tone * (uSunColor * sSun * 1.5 + uTorchColor * sLamp * 0.75 + (outdoor * skyF * uDaylight + uTorchColor * blkF * 0.5) * rim * 0.3) * aoF;
  }
#endif
  // a sign's glowing letters light themselves; gilt glints where the sun falls on it
  col += signEmit + signGold * (0.05 + 0.5 * sunF * uDaylight);
  // snow: lies where the regional depth (times how snowy this biome is, and deeper up high) passes the column's
  // threshold - white on the tops of the ground, roofs and leaves, hanging over the top edge of their sides - only
  // where the sky reaches; lasting snow in the snowy lands and up high
  float expo = smoothstep(0.55, 0.95, vExtra.x);
#ifdef KIT
  if (N.y < 0.45) expo = 0.0;        // (snow lies on a piece's upper faces only)
#endif
  float snowAmt = 0.0;
  // (skipped outright where no snow can lie: no lasting snow and too little depth anywhere near to pass any threshold)
  if (uGroundFx > 0.5 && expo > 0.001 && flag != 3.0 && flag != 6.0 && !plant && max(uSnowMax * vExtra.y * 1.5, vExtra.z) > 0.12 && N.y > -0.5) {
    bool top = N.y > 0.5;
    vec2 colp = floor(vWorld.xz - N.xz * 0.5);
    float yb = floor(vWorld.y - 0.01);
    float d = snowDepth(colp + 0.5) * vExtra.y * (1.0 + clamp((yb - 80.0) / 30.0, 0.0, 1.0) * 0.5);
    d = max(d, vExtra.z * 1.2);
    float t = snowThreshold(ivec2(colp));
    float cover = smoothstep(t - 0.05, t + 0.05, d);
    if (top) snowAmt = cover * expo;
    else {
      // the top two to four texels of a side, ragged
      float px = floor(vUv.x * 32.0);
      float rows = (2.0 + floor(u01(h32(int(colp.x * 7.0 + px), int(colp.y * 5.0 + yb), 5u)) * 3.0)) * cover;
      snowAmt = step(vUv.y * 32.0, rows) * cover * step(0.5, vExtra.x);
    }
    if (snowAmt > 0.0) {
      vec3 snowCol = snowTone(top ? vWorld.xz : vec2(vWorld.x + vWorld.z, vWorld.y), uSunDir, top ? 1.0 : 0.5) * light * mix(1.0, dirShade, 0.6) * aoF;
      float glint = step(0.997, h2(floor(vWorld.xz * 32.0) + floor(uTime * 0.5))) * sunF * 0.25;
      col = mix(col, snowCol + glint, snowAmt * 0.97);
    }
  }
  // wet ground after rain: darker, with a faint sheen on open tops; walls only where they face open sky
  float wetE = N.y > 0.5 ? expo : vWetE;
  float wet = uWet * wetE * (1.0 - snowAmt) * uGroundFx;
  if (wet > 0.001 && flag != 3.0) {
    col *= 1.0 - 0.3 * wet;
    if (N.y > 0.5) col += wetMirror(wet, vWorld, light);
  }
  col = film(col);
  if (flag == 6.0) col = max(col, tex.rgb * 0.92);
#ifdef KIT
  if (vTint.a > 0.004) col = mix(col, kitCol * 1.12, vTint.a);        // what gives its own light
#endif
  // the lumen lamps and conduits breathe with the Lung: a slow swell of their light along every ceiling (+/-5 %)
  if (hiveL == 2 || hiveL == 3) col *= 1.0 + hiveOn * (0.1 * uHiveLive.x - 0.05);
  float alpha = tex.a;
#ifdef KIT
  if (uKitBlend < 0.5) alpha = 1.0;
  else alpha = clamp(alpha + vExtra.w * pow(1.0 - abs(dot(N, normalize(cameraPosition - vWorld))), 3.0) * 0.45, 0.0, 1.0);
#endif
  if (flag == 3.0 && N.y > 0.5) {
    // the same water as at the horizon (far/shaders.js): it gives back the sky, the more of it the flatter one looks along it, and the
    // sun in splinters; straight down one looks into it
    vec2 q = floor(vWorld.xz * 16.0) / 16.0, a = q * 0.21, b = q * 0.047, c = q * 1.7;
    vec2 n = (vec2(vnoise(a + uTime * 0.22), vnoise(a.yx - uTime * 0.19)) - 0.5) * 0.09 + (vec2(vnoise(b - uTime * 0.05), vnoise(b.yx + uTime * 0.06)) - 0.5) * 0.05
      + (vec2(vnoise(c + uTime * 0.6), vnoise(c.yx - uTime * 0.5)) - 0.5) * 0.07 * clamp(1.0 - vDist * 0.03, 0.0, 1.0);
    vec3 E = normalize(cameraPosition - vWorld), Nw = normalize(vec3(n.x, 1.0, n.y)), R = reflect(-E, Nw);
    R = normalize(vec3(R.x, abs(R.y), R.z));
    float F = 0.05 + 0.72 * pow(1.0 - clamp(dot(E, Nw), 0.0, 1.0), 4.0), sd = max(0.0, dot(R, uSunDir));
    col = mix(col * 0.86, skyColor(R), F * skyF);
    col += uSunColor * uDaylight * vCloudLit * skyF * (pow(sd, 260.0) * 2.2 + pow(sd, 24.0) * 0.16);
    alpha = mix(0.7, 0.97, F);
  } else if (flag == 3.0) {
    float fres = clamp(1.0 - abs(vNormal.y) * 0.5, 0.0, 1.0);
    col = mix(col, uSkyColor * uDaylight * 0.6 + vec3(0.02, 0.05, 0.1), 0.25);
    col += vec3(0.25, 0.3, 0.35) * pow(sunF, 18.0) * uDaylight;
    alpha = 0.72 + 0.15 * fres;
  }
  if (uUnder.y > 0.5 && vWorld.y < uUnder.x + 0.3) {
    // seen under water: the net of light on the bottom, and what the water between takes away - the reds first; the surface from
    // below is a round window onto the sky, and past its rim a mirror of the deep
    vec3 way = vWorld - cameraPosition;
    float dp = max(0.0, uUnder.x - vWorld.y);
    if (flag == 3.0) {
      float up = way.y / max(vDist, 0.01) + (vnoise(vWorld.xz * 0.9 + uTime * 0.5) + vnoise(vWorld.xz * 2.3 - uTime * 0.7) - 1.0) * 0.16, win = smoothstep(0.6, 0.74, up);
      col = mix(uFogColor * 1.25, vec3(0.72, 0.93, 1.0) * (0.12 + 0.9 * uDaylight), win); alpha = mix(0.94, 0.62, win);
    } else {
      float day = max(uDaylight, 0.24) * (0.35 + 0.65 * smoothstep(0.02, 0.5, sky));
      col = max(col, bare * dirShade * aoF * mix(vec3(1.0), uFogColor * 2.2, 0.4) * day * 0.62);        // (light goes every way under water: nothing down there is black by day)
      col *= 1.0 + net(vWorld.xz + vWorld.y * 0.4) * day * exp(-dp * 0.07) * (N.y > 0.2 ? 1.25 : 0.4);
      col *= exp(-(vDist * 0.45 + dp * 0.35) * vec3(0.075, 0.018, 0.012));
    }
  }
  // colours a touch richer (highlights have rolled off already: film())
  float lum = dot(col, vec3(0.299, 0.587, 0.114));
  col = mix(vec3(lum), col, 1.07);
  // distance: a gentle haze that thickens with distance (warmer toward the sun), then the edge of the loaded world
  // fades out completely
  vec3 vdir = normalize(vWorld - cameraPosition);
  float haze = hazeOf(vDist, uHaze);
  float fog = uFarOn > 0.5 ? haze : max(haze, smoothstep(uFogNear, uFogFar, vDist));
  vec3 fogC = uFogColor + uFogSun * pow(max(0.0, dot(vdir, uHazeDir)), 5.0);
  col = mix(col, fogC, fog);
  // what burns in there lights the dirty air between it and the eye (the same as on whoever hangs in it: android/mat.js)
  if (uMist > 0.0) { float m = 0.0; for (int i = 0; i < uFireN; i++) { vec3 q = cameraPosition - uFire[i].xyz; float b = dot(vdir, q), d = sqrt(max(dot(q, q) - b * b, 0.0) + 0.7); m += uFire[i].w * (atan((vDist + b) / d) - atan(b / d)) / d; } col += vec3(1.0, 0.4, 0.09) * m * uMist; }
  fragColor = vec4(col, alpha);
}`;

const NIGHT = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1); NIGHT.needsUpdate = true;
export function makeChunkMaterials(atlasTex) {
  const shared = {
    uAtlas: { value: atlasTex }, uDaylight: { value: 1 }, uSkyColor: { value: new THREE.Color(1, 1, 1) },
    uTorchColor: { value: new THREE.Color(1.0, 0.78, 0.5) }, uFogColor: { value: new THREE.Color(0.6, 0.7, 0.8) },
    uFogNear: { value: 60 }, uFogFar: { value: 110 }, uSnow: { value: 0 }, uWet: { value: 0 }, uGrass: { value: new THREE.Color(1, 1, 1) },
    uLeaf: { value: new THREE.Color(1, 1, 1) }, uMinLight: { value: 0.05 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) },
    uSunColor: { value: new THREE.Color(0.6, 0.57, 0.52) }, uAmbColor: { value: new THREE.Color(0.5, 0.55, 0.62) },
    uTime: { value: 0 }, uWind: { value: 0.3 }, uWindDir: { value: new THREE.Vector2(1, 0) }, uFlash: { value: 0 }, uCut: { value: 9999 },
    // haze and fog: colour toward the horizon, extra (warm) haze toward the sun, density
    uFogSun: { value: new THREE.Color(0, 0, 0) }, uHazeDir: { value: new THREE.Vector3(0, 1, 0) }, uHaze: { value: 0.002 },
    // the horizon beyond the loaded chunks (far/index.js): whether it is there, and how far it reaches
    uFarOn: { value: 0 }, uFarEnd: { value: 2600 },
    // the regional snow depth around the player (4 x 4 weather cells: x0, z0, cells across the world, cell size)
    uSnowField: { value: new Float32Array(16) }, uSnowWin: { value: new THREE.Vector4(0, 0, 16, 128) }, uSnowMax: { value: 0 }, uAltSnowY: { value: 96 },
    uGroundFx: { value: 1 }, uTintOn: { value: 1 }, uWindowLit: { value: 0 }, uHour: { value: 12 },
    // lights that go about: a lantern in the hand, a courser with a cold fire in its ribs (android/lamps.js)
    uLamps: { value: Array.from({ length: 4 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uLampN: { value: 0 },
    uFire: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uFireV: { value: 0 }, uHallL: { value: new THREE.Vector2(0.07, 0.55) }, uFireLo: { value: new THREE.Vector3() }, uFireHi: { value: new THREE.Vector3() }, uFireN: { value: 0 }, uMist: { value: 0 },
    uHallMap: { value: NIGHT }, uHallBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uHallK: { value: new THREE.Vector4(0, 0, 32, 0) }, uHallC: { value: new THREE.Color(1, 0.74, 0.4) },
    uUnder: { value: new THREE.Vector2(-1e4, 0) },
    // the sky as env.js has it now, for what the water gives back of it (skyshade.js)
    uTop: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() }, uBottom: { value: new THREE.Color() }, uSunGlow: { value: new THREE.Color() }, uDuskCol: { value: new THREE.Color(1.0, 0.5, 0.24) },
    uDusk: { value: 0 }, uOvercast: { value: 0 }, uSkySun: { value: new THREE.Vector3(0, 1, 0) },
    uGlint: { value: Array.from({ length: 10 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uGlintC: { value: Array.from({ length: 10 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uGlintN: { value: 0 }, uDrops: { value: 0 },
    // sun shadows (shadows.js; off by default)
    uShadowMap: { value: null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowOn: { value: 0 },
    // sign lettering: signs.js puts its atlas of lettering layers here and each style's ink and board paint
    uSignTex: { value: emptyLayers() }, uSignInk: { value: Array.from({ length: 16 }, () => new THREE.Vector4(0, 0, 0, 0)) },
    uSignBoard: { value: Array.from({ length: 16 }, () => new THREE.Vector4(1, 1, 1, 0)) },
    // the living hall of the nearest v2 hive (hollow/conduits.js writes them; off - uHiveLive.w 0 - until it does)
    uHiveBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uHiveY: { value: new THREE.Vector4(0, 0, -1e4, -1e4) },
    uHiveLive: { value: new THREE.Vector4(0, 0, 1, 0) }, uHivePw: { value: new THREE.Vector3(1, 1, 1) },
    uLive: { value: new Int32Array([-1, -1, -1, -1, -1, -1, -1, -1]) },
    ...cloudUniforms(),
  };
  const mk = (alphaTest, transparent, side, kit) => new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3,
    vertexShader: VERT,
    fragmentShader: FRAG,
    defines: kit ? { KIT: 1 } : {},
    uniforms: Object.assign({}, shared, { uAlphaTest: { value: alphaTest }, uKitBlend: { value: kit && transparent ? 1 : 0 } }),
    transparent,
    depthWrite: !transparent,
    side: side || THREE.FrontSide,
  });
  const kit = mk(0.5, false, THREE.FrontSide, true), kitBlend = mk(0.02, true, THREE.DoubleSide, true);
  return { shared, opaque: mk(0.0, false), cutout: mk(0.5, false), blend: mk(0.02, true, THREE.DoubleSide),
    kit, kitNear: kit, kitLod: kit, kitBlend, kitBeam: kitBlend };      // (kitBeam: a lighthouse's beam, seen from any distance)
}

// a one-texel layer array standing in until there is lettering to show
function emptyLayers() {
  const t = new THREE.DataArrayTexture(new Uint8Array(4), 1, 1, 1);
  t.format = THREE.RedFormat;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}

export function makeAtlas(tex, maxAniso = 4) {
  const t = new THREE.DataArrayTexture(tex.data, tex.size, tex.size, tex.count);
  t.format = THREE.RGBAFormat;
  t.type = THREE.UnsignedByteType;
  t.magFilter = THREE.NearestFilter;
  t.minFilter = THREE.NearestMipmapLinearFilter;
  t.generateMipmaps = true;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = Math.max(1, Math.min(16, maxAniso));   // oblique ground keeps its detail into the distance
  t.needsUpdate = true;
  return t;
}

// --------------------------------------------------------------------------- world
export class World {
  constructor(game) {
    this.game = game;
    this.chunks = new Chunks();
    this.loading = new Map();
    this.pendingEdits = new Map();     // chunk key -> block edits that arrived while the chunk was loading
    this.viewDist = 7;
    this.center = [0, 0];
    this.workers = [];
    this.jobs = [];
    this.busy = 0;
    this.group = new THREE.Group();
    this.group.name = 'chunks';
    this.materials = null;
    this.stats = { meshed: 0, meshMs: 0, loaded: 0, faces: 0 };
    this.listeners = [];
    this.maxConcurrent = 6;
    this.emitVersion = 0;        // counts chunks (re)meshed: particles and glow refresh their emitter lists by it
    this.shownVersion = 0;       // counts chunks that came to be drawn or went: the horizon stands in for the others (far/)
    this.bare = null;            // by block id: 1 where the block is not drawn (setBare), or null
  }

  init(reg, tex, scene) {
    this.reg = reg;
    const aniso = this.game.renderer && this.game.renderer.capabilities ? this.game.renderer.capabilities.getMaxAnisotropy() : 4;
    this.materials = makeChunkMaterials(makeAtlas(tex, aniso));
    scene.add(this.group);
    const n = Math.max(2, Math.min(4, (navigator.hardwareConcurrency || 4) - 1));
    const faces = new Uint16Array(reg.blocks.length * 6);
    const front = new Int32Array(reg.blocks.length).fill(-1);
    const colors = reg.blocks.map((b) => b.color);
    for (const b of reg.blocks) {
      const t = b.tex || {};
      const L = (name) => (tex.index.has(name) ? tex.index.get(name) : 0);
      const all = t.all || t.side || t.top;
      const top = t.top || all, bottom = t.bottom || t.all || t.top, side = t.side || t.all || t.top;
      faces[b.id * 6] = L(bottom); faces[b.id * 6 + 1] = L(top);
      for (let f = 2; f < 6; f++) faces[b.id * 6 + f] = L(side);
      if (t.front) front[b.id] = L(t.front);
    }
    const blocks = reg.blocks.map((b) => ({ shape: b.shape, name: b.name, solid: b.solid, opaque: b.opaque, light: b.light, pass: b.pass,
      replaceable: b.replaceable, climb: b.climb, tags: b.tags, tint: b.tint, station: b.station, furniture: b.furniture,
      kit: b.kit, vt: b.vt, boxes: b.boxes, mount: b.mount, conn: b.conn, tall: b.tall, top: b.top, pair: b.pair, fin: b.fin, wet: b.wet, station: b.station, color: b.shape === 'bed' ? b.color : undefined }));
    if (reg.kit) setTables(reg.kit);
    const kitTex = [...kitTextures(), ...finishNames()].map((k) => [k, tex.index.get(k) || 0]);
    for (let i = 0; i < n; i++) {
      const w = new Worker(new URL('./mesher_worker.js', import.meta.url), { type: 'module' });
      w.onmessage = (ev) => this._onWorker(w, ev.data);
      w.onerror = (e) => console.error('mesher worker', e.message || e);
      w.postMessage({ type: 'init', blocks, faces, front, colors, vary: tex.vary, kit: reg.kit || null, kitTex });
      w.idle = true;
      this.workers.push(w);
    }
  }

  dispose() {
    for (const ctl of this.loading.values()) { try { ctl.abort(); } catch (e) { /* ignore */ } }
    this.loading.clear();
    this.disposed = true;
    for (const [k, c] of [...this.chunks]) this._unload(k, c);
    for (const w of this.workers) w.terminate();
    this.workers = [];
    if (this.signs) { this.signs.dispose(); this.signs = null; }
  }

  key(cx, cz) { return cx + ',' + cz; }
  chunk(cx, cz) { return this.chunks.get(cx + ',' + cz); }

  // -------------------------------------------------------------- block access
  // (it is the same chunk many times over: a column, a line of sight, a step.  So its name is not put together every time)
  _in(cx, cz) {
    const m = this.chunks;
    if (cx === this._inX && cz === this._inZ && m.rev === this._inRev) return this._inC;
    const c = m.get(cx + ',' + cz);
    if (m.rev !== undefined) { this._inX = cx; this._inZ = cz; this._inRev = m.rev; this._inC = c; }
    return c;
  }
  get(x, y, z) {
    if (y < 0) return 1;
    if (y >= H) return 0;
    const c = this._in(x >> 4, z >> 4);
    if (!c || !c.ids) return -1;
    return c.ids[((((x & 15) << 4) | (z & 15)) * H) + y];
  }
  getMeta(x, y, z) {
    if (y < 0 || y >= H) return 0;
    const c = this._in(x >> 4, z >> 4);
    if (!c || !c.ids) return 0;
    return c.meta[((((x & 15) << 4) | (z & 15)) * H) + y];
  }
  getTile(x, y, z) {
    const c = this._in(x >> 4, z >> 4);
    if (!c) return null;
    return c.tiles[String(((((x & 15) << 4) | (z & 15)) * H) + y)] || null;
  }
  loadedAt(x, z) { const c = this._in(x >> 4, z >> 4); return !!(c && c.ids); }
  lightAt(x, y, z) {
    // returns [sky 0..15, block 0..15]
    x = Math.floor(x); y = Math.floor(y); z = Math.floor(z);
    if (y >= H) return [15, 0];
    if (y < 0) return [0, 0];
    const c = this._in(x >> 4, z >> 4);
    if (!c || !c.light) return [15, 0];
    const v = c.light[((((x & 15) << 4) | (z & 15)) * H) + y];
    return [v >> 4, v & 15];
  }
  rainHeight(x, z) {
    const c = this._in(x >> 4, z >> 4);
    if (!c || !c.ids) return 0;
    return c.height[((z & 15) << 4) | (x & 15)];
  }

  set(x, y, z, id, meta, tile) {
    if (y < 0 || y >= H) return;
    const cx = x >> 4, cz = z >> 4;
    const c = this.chunks.get(cx + ',' + cz);
    if (!c || !c.ids) {
      // a chunk still on its way: its data comes over HTTP and edits over the socket, so the data may be older than
      // this edit (snow laid or melting while the world streams in) - keep the edit and replay it once the chunk is in
      const k = cx + ',' + cz;
      if (this.loading.has(k)) {
        let q = this.pendingEdits.get(k);
        if (!q) this.pendingEdits.set(k, (q = []));
        if (q.length < 20000) q.push([x, y, z, id, meta, tile]);
      }
      return;
    }
    const i = ((((x & 15) << 4) | (z & 15)) * H) + y;
    const old = c.ids[i];
    c.ids[i] = id;
    c.meta[i] = meta;
    if (tile) {
      if (tile.type === 'flower' && tile.color) tile.rgb = hexToRgb(tile.color);
      c.tiles[String(i)] = tile;
    } else if (c.tiles[String(i)] && old !== id) delete c.tiles[String(i)];
    // keep the rain height map current
    const col = ((z & 15) << 4) | (x & 15);
    const blocks = (b) => b && (T.solid[b] || T.liquid[b] || T.leaves[b]);
    if (blocks(id) && y + 1 > c.height[col]) c.height[col] = y + 1;
    else if (!blocks(id) && y + 1 === c.height[col]) {
      let hgt = 0;
      const base = ((((x & 15) << 4) | (z & 15)) * H);
      for (let yy = y; yy >= 0; yy--) if (blocks(c.ids[base + yy])) { hgt = yy + 1; break; }
      c.height[col] = hgt;
    }
    c.changeCounter++;
    // remesh this chunk and neighbours that see the change (faces at borders, light within PAD); snow settling or
    // melting (thin layers, air) changes nothing next door
    const lightChange = T.light[id] !== T.light[old] || T.opaque[id] !== T.opaque[old];
    const thin = (b) => !b || T.shape[b] === 'layer';
    const reach = lightChange ? PAD : (thin(id) && thin(old) ? 0 : 1);
    const lx = x & 15, lz = z & 15;
    this._markDirty(c, true);
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      if (!dx && !dz) continue;
      const nearX = dx === 0 || (dx < 0 ? lx < reach : lx > 15 - reach);
      const nearZ = dz === 0 || (dz < 0 ? lz < reach : lz > 15 - reach);
      if (nearX && nearZ) {
        const n = this.chunks.get((cx + dx) + ',' + (cz + dz));
        if (n && n.ids) this._markDirty(n, true);
      }
    }
    for (const fn of this.listeners) fn(x, y, z, id, meta, old);
  }

  // -------------------------------------------------------------- streaming
  setCenter(x, z) {
    this.center = [Math.floor(x) >> 4, Math.floor(z) >> 4];
  }

  update() {
    if (this.disposed) return;
    const [ccx, ccz] = this.center;
    const R = this.viewDist + 1;
    // queue loads in a spiral order (nearest first)
    // (all of it here and nothing come or gone since it was looked through: nothing to look for)
    const all = this.whole; if (this.loading.size < this.maxConcurrent && !(all && all[0] === ccx && all[1] === ccz && all[2] === R && all[3] === this.comings)) {
      const want = [];
      for (let dx = -R; dx <= R; dx++) for (let dz = -R; dz <= R; dz++) {
        if (dx * dx + dz * dz > (R + 0.5) * (R + 0.5)) continue;
        const k = (ccx + dx) + ',' + (ccz + dz);
        if (this.chunks.has(k) || this.loading.has(k)) continue;
        want.push([dx * dx + dz * dz, ccx + dx, ccz + dz]);
      }
      this.whole = want.length || this.loading.size ? null : [ccx, ccz, R, this.comings];
      want.sort((a, b) => a[0] - b[0]);
      for (const [, cx, cz] of want) {
        if (this.loading.size >= this.maxConcurrent) break;
        this._load(cx, cz);
      }
    }
    // unload far chunks
    for (const [k, c] of this.chunks) {
      const dx = c.cx - ccx, dz = c.cz - ccz;
      if (dx * dx + dz * dz > (R + 2.5) * (R + 2.5)) this._unload(k, c);
    }
    // furniture and what stands on it are drawn near only
    for (const c of this.chunks.values()) if (c.nearMeshes) { const near = (c.cx - ccx) ** 2 + (c.cz - ccz) ** 2 <= NEAR_KIT * NEAR_KIT; for (const m of c.nearMeshes) m.visible = near !== m.userData.lod; }
    if (this.signs) this.signs.update();
    this._schedule();
  }

  async _load(cx, cz) {
    const k = this.key(cx, cz);
    const ctl = new AbortController();
    this.loading.set(k, ctl);
    try {
      let buf = null;
      for (let attempt = 0; attempt < 40 && !buf && !this.disposed; attempt++) {
        buf = await fetchChunk(cx, cz, ctl.signal);
        if (!buf) await new Promise((r) => setTimeout(r, 150));
        const [ccx, ccz] = this.center;
        if ((cx - ccx) ** 2 + (cz - ccz) ** 2 > (this.viewDist + 4) ** 2) break;
      }
      if (buf && !this.disposed) this._ingest(cx, cz, buf);
    } catch (e) {
      if (e.name !== 'AbortError' && !this.disposed) console.warn('chunk', cx, cz, e.message);
    } finally {
      this.loading.delete(k);
      this.pendingEdits.delete(k);          // (not loaded after all: a later fetch brings it fresh)
    }
  }

  _ingest(cx, cz, buf) {
    const dv = new DataView(buf);
    const magic = String.fromCharCode(dv.getUint8(0), dv.getUint8(1), dv.getUint8(2), dv.getUint8(3));
    if (magic !== 'SWC1') return;
    const rcx = dv.getInt32(4, true), rcz = dv.getInt32(8, true), version = dv.getUint32(12, true), tl = dv.getUint32(16, true);
    const off = 20;
    const k = this.key(rcx, rcz);
    let c = this.chunks.get(k);
    if (!c) { c = new ClientChunk(rcx, rcz); this.chunks.set(k, c); this.comings = (this.comings || 0) + 1; }
    c.ids = new Uint16Array(buf.slice(off, off + VOL * 2));
    c.meta = new Uint8Array(buf.slice(off + VOL * 2, off + VOL * 3));
    try {
      const tj = new TextDecoder().decode(new Uint8Array(buf, off + VOL * 3, tl));
      c.tiles = tl ? JSON.parse(tj) : {};
    } catch (e) { c.tiles = {}; }
    for (const key in c.tiles) { const t = c.tiles[key]; if (t.type === 'flower' && t.color) t.rgb = hexToRgb(t.color); }
    // trailer: the biome of every column
    const bo = off + VOL * 3 + tl;
    if (buf.byteLength >= bo + 4 + 256 && dv.getUint8(bo) === 66 && dv.getUint8(bo + 1) === 73 && dv.getUint8(bo + 2) === 79 && dv.getUint8(bo + 3) === 77) {
      c.biomes = new Uint8Array(buf.slice(bo + 4, bo + 4 + 256));
    }
    c.version = version;
    c.computeHeights();
    this.stats.loaded++;
    this._markDirty(c, false);
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      if (!dx && !dz) continue;
      const n = this.chunks.get((rcx + dx) + ',' + (rcz + dz));
      if (n && n.ids) this._markDirty(n, false);
    }
    // edits that came in while it was on its way, in order (each sets one block outright, so replaying one the data
    // already holds changes nothing, and the last word on every block wins)
    const pend = this.pendingEdits.get(k);
    if (pend) {
      this.pendingEdits.delete(k);
      for (const e of pend) this.set(e[0], e[1], e[2], e[3], e[4], e[5]);
    }
    this.game.emit && this.game.emit('chunk', c);
  }

  _unload(k, c) {
    for (const m of c.meshes) { this.group.remove(m); m.geometry.dispose(); }
    c.meshes = [];
    if (this.signs) this.signs.release(c);
    c.emit = null;
    this.chunks.delete(k); this.comings = (this.comings || 0) + 1;
    this.emitVersion++;
    if (c.shown) { c.shown = false; this.shownVersion++; }
  }

  _markDirty(c, urgent) {
    c.dirty = true;
    if (urgent) c.urgent = true;
  }

  // the blocks not drawn, because a model stands in their place (hollow/devices.js; the registry's `bare`): there for
  // everything else - the player's feet, the pick, the outline, the light they give. ids: all of them, from now on; keys:
  // the chunks ('cx,cz') that hold one that changes, meshed anew (and those round them where an opaque one changes: the
  // faces and the light it hid)
  setBare(ids, keys) {
    const bare = new Uint8Array(T.n), was = this.bare;
    let any = false, wide = false;
    for (const id of ids) if (id > 0 && id < T.n) { bare[id] = 1; any = true; }
    for (let i = 0; i < T.n; i++) if (T.opaque[i] && bare[i] !== (was ? was[i] : 0)) wide = true;
    this.bare = any ? bare : null;
    const r = wide ? 1 : 0;
    for (const k of keys) {
      const c = this.chunks.get(k);
      if (!c || !c.ids) continue;
      for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
        const n = this.chunks.get((c.cx + dx) + ',' + (c.cz + dz));
        if (n && n.ids) this._markDirty(n, true);
      }
    }
  }

  _neighboursReady(c) {
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      const n = this.chunks.get((c.cx + dx) + ',' + (c.cz + dz));
      if (!n || !n.ids) return false;
    }
    return true;
  }

  _schedule() {
    const idle = this.workers.filter((w) => w.idle);
    if (!idle.length) return;
    const [ccx, ccz] = this.center;
    const cands = [];
    for (const c of this.chunks.values()) {
      if (!c.dirty || c.meshing || !c.ids) continue;
      const d = (c.cx - ccx) ** 2 + (c.cz - ccz) ** 2;
      if (d > (this.viewDist + 0.5) ** 2) continue;
      if (!this._neighboursReady(c)) continue;
      cands.push([c.urgent ? -1 : d, c]);
    }
    cands.sort((a, b) => a[0] - b[0]);
    for (const [, c] of cands) {
      const w = idle.pop();
      if (!w) break;
      this._dispatch(w, c);
    }
  }

  _dispatch(w, c) {
    const ids = new Uint16Array(W * W * H), meta = new Uint8Array(W * W * H);
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      const n = this.chunks.get((c.cx + dx) + ',' + (c.cz + dz));
      if (!n || !n.ids) continue;
      // overlap of neighbour columns with the padded window
      const ax = dx < 0 ? 16 - PAD : 0, bx = dx > 0 ? PAD : 16;
      const az = dz < 0 ? 16 - PAD : 0, bz = dz > 0 ? PAD : 16;
      for (let lx = ax; lx < bx; lx++) for (let lz = az; lz < bz; lz++) {
        const px = lx + dx * 16 + PAD, pz = lz + dz * 16 + PAD;
        const src = ((lx << 4) | lz) * H, dst = (px * W + pz) * H;
        ids.set(n.ids.subarray(src, src + H), dst);
        meta.set(n.meta.subarray(src, src + H), dst);
      }
    }
    // the biomes of the padded window (255 where a neighbour has none)
    const bio = new Uint8Array(W * W).fill(255);
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      const n = this.chunks.get((c.cx + dx) + ',' + (c.cz + dz));
      if (!n || !n.biomes) continue;
      const ax = dx < 0 ? 16 - PAD : 0, bx = dx > 0 ? PAD : 16;
      const az = dz < 0 ? 16 - PAD : 0, bz = dz > 0 ? PAD : 16;
      for (let lx = ax; lx < bx; lx++) for (let lz = az; lz < bz; lz++) bio[(lx + dx * 16 + PAD) * W + lz + dz * 16 + PAD] = n.biomes[(lx << 4) | lz];
    }
    const tiles = {};
    for (const k in c.tiles) { const t = c.tiles[k]; if (t.type === 'flower' && t.rgb) tiles[k] = t.rgb; }
    const signs = this.signs ? this.signs.forChunk(c) : null;       // lettering layers and styles of its signs (signs.js)
    c.meshing = true;
    c.dirty = false;
    c.urgent = false;
    c.jobCounter = c.changeCounter;
    w.idle = false;
    w.job = { c, t0: performance.now() };
    w.postMessage({ type: 'mesh', key: this.key(c.cx, c.cz), cx: c.cx, cz: c.cz, pad: PAD, ids, meta, tiles, bio, signs, bare: this.bare, version: c.changeCounter, have: c.sums || null },
      [ids.buffer, meta.buffer, bio.buffer]);
  }

  _onWorker(w, m) {
    if (m.type === 'ready') return;
    const job = w.job;
    w.idle = true;
    w.job = null;
    if (m.type === 'error') {
      console.error('mesh error', m.key, m.error);
      if (job) job.c.meshing = false;
      this._schedule();
      return;
    }
    const c = this.chunks.get(m.key);
    if (job) {
      this.stats.meshMs = this.stats.meshMs * 0.9 + (performance.now() - job.t0) * 0.1;
      job.c.meshing = false;
    }
    if (!c) { this._schedule(); return; }
    // the parts that are as they were stay as they are (mesher_worker.js sameAsBefore)
    const keep = new Map();
    if (m.same) {
      for (const q of c.meshes) if (m.same[q.userData.pass] !== undefined) keep.set(q.userData.pass, q);
      if (!job || job.c !== c || keep.size < Object.keys(m.same).length) { c.sums = null; c.dirty = true; this._schedule(); return; }     // (the chunk went and came back meanwhile: all of it, then)
    }
    c.sums = m.sum || null;
    this.stats.meshed++;
    c.light = m.light;
    c.emit = m.emit || null;
    this.emitVersion++;
    if (!c.shown) { c.shown = true; this.shownVersion++; }
    else if (Math.abs(c.cx - this.center[0]) <= 1 && Math.abs(c.cz - this.center[1]) <= 1) this.reshaped = (this.reshaped || 0) + 1;      // (a door opened close by: entities.js)
    for (const mesh of c.meshes) if (!keep.has(mesh.userData.pass)) { this.group.remove(mesh); mesh.geometry.dispose(); }
    c.meshes = [];
    let faces = 0;
    c.nearMeshes = null;
    const [ccx, ccz] = this.center;
    for (const pass of ['opaque', 'cutout', 'blend', 'kit', 'kitNear', 'kitBlend', 'kitLod', 'kitBeam']) {
      const d = m[pass], was = keep.get(pass);
      if (was) { if (pass === 'kitNear' || pass === 'kitBlend' || pass === 'kitLod') (c.nearMeshes || (c.nearMeshes = [])).push(was); faces += m.same[pass] / 6; c.meshes.push(was); continue; }
      if (!d) continue;
      const g = new THREE.BufferGeometry(), kit = pass.startsWith('kit'), u = kit ? 1 : 16;      // (the kit's corners are in blocks, the rest in sixteenths)
      if (d.anim) g.setAttribute('aAnim', new THREE.BufferAttribute(d.anim, 4));
      g.setAttribute('position', new THREE.BufferAttribute(d.pos, 3));
      g.setAttribute('aNor', new THREE.BufferAttribute(d.nor, 4));
      g.setAttribute('aUv', new THREE.BufferAttribute(d.uv, 2));
      g.setAttribute('aLayer', new THREE.BufferAttribute(d.layer, 1));
      g.setAttribute('aTint', new THREE.BufferAttribute(d.tint, 4));
      g.setAttribute('aLight', new THREE.BufferAttribute(d.light, 4));
      g.setIndex(new THREE.BufferAttribute(d.idx, 1));
      const mesh = new THREE.Mesh(g, this.materials[pass]); setReach(mesh, d.reach, c.cx * 16, c.cz * 16, u);
      mesh.position.set(c.cx * 16, 0, c.cz * 16);
      mesh.scale.setScalar(1 / u);
      mesh.matrixAutoUpdate = false;
      mesh.updateMatrix();
      mesh.renderOrder = pass === 'blend' ? 10 : pass === 'kitBlend' || pass === 'kitBeam' ? 11 : 0;
      if (pass === 'kitNear' || pass === 'kitBlend' || pass === 'kitLod') { mesh.userData.lod = pass === 'kitLod'; (c.nearMeshes || (c.nearMeshes = [])).push(mesh); mesh.visible = ((c.cx - ccx) ** 2 + (c.cz - ccz) ** 2 <= NEAR_KIT * NEAR_KIT) !== mesh.userData.lod; }
      mesh.userData.chunk = c; mesh.userData.pass = pass;
      faces += d.idx.length / 6;
      this.group.add(mesh);
      c.meshes.push(mesh);
    }
    c.faces = faces;
    if (c.changeCounter !== m.version) c.dirty = true;
    this._schedule();
  }

  meshedCount() { let n = 0; for (const c of this.chunks.values()) if (c.meshes.length) n++; return n; }

  readyAround(x, z, r = 1) {
    const cx = Math.floor(x) >> 4, cz = Math.floor(z) >> 4;
    for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
      const c = this.chunks.get((cx + dx) + ',' + (cz + dz));
      if (!c || !c.ids) return false;
    }
    return true;
  }

  // -------------------------------------------------------------- raycast against block shapes
  raycast(origin, dir, maxDist, opts = {}) {
    // Amanatides & Woo traversal, then exact box test inside each candidate cell
    let x = Math.floor(origin.x), y = Math.floor(origin.y), z = Math.floor(origin.z);
    const sx = Math.sign(dir.x), sy = Math.sign(dir.y), sz = Math.sign(dir.z);
    const tdx = sx ? Math.abs(1 / dir.x) : Infinity, tdy = sy ? Math.abs(1 / dir.y) : Infinity, tdz = sz ? Math.abs(1 / dir.z) : Infinity;
    let tmx = sx > 0 ? (x + 1 - origin.x) * tdx : sx < 0 ? (origin.x - x) * tdx : Infinity;
    let tmy = sy > 0 ? (y + 1 - origin.y) * tdy : sy < 0 ? (origin.y - y) * tdy : Infinity;
    let tmz = sz > 0 ? (z + 1 - origin.z) * tdz : sz < 0 ? (origin.z - z) * tdz : Infinity;
    let t = 0;
    for (let i = 0; i < 256 && t <= maxDist; i++) {
      const id = this.get(x, y, z);
      if (id > 0 && !(opts.ignoreLiquid !== false && T.liquid[id] && !T.wet[id]) && !(opts.skip && opts.skip(id))) {
        const hit = this._hitCell(x, y, z, id, origin, dir, maxDist);
        if (hit) return hit;
      }
      // a tall piece reaches up from the cell below, a thing set on a low table hangs down from the cell above
      const lo = this.get(x, y - 1, z), hi = this.get(x, y + 1, z);
      if (lo > 0 && T.tall[lo] && !(opts.skip && opts.skip(lo))) { const hit = this._hitCell(x, y - 1, z, lo, origin, dir, maxDist); if (hit) return hit; }
      if (hi > 0 && T.mount[hi] === 'top' && !(opts.skip && opts.skip(hi))) { const hit = this._hitCell(x, y + 1, z, hi, origin, dir, maxDist); if (hit) return hit; }
      if (id > 0 && T.liquid[id] && opts.liquids) {
        return { x, y, z, id, meta: this.getMeta(x, y, z), t, face: 1, point: [origin.x + dir.x * t, origin.y + dir.y * t, origin.z + dir.z * t] };
      }
      if (tmx < tmy && tmx < tmz) { x += sx; t = tmx; tmx += tdx; }
      else if (tmy < tmz) { y += sy; t = tmy; tmy += tdy; }
      else { z += sz; t = tmz; tmz += tdz; }
    }
    return null;
  }

  // the baked model of the kit piece at a cell (kit/model.js), joined to its neighbours and sunk onto what it stands on
  kitModel(x, y, z, id, meta) {
    const get = (dx, dy, dz) => [Math.max(0, this.get(x + dx, y + dy, z + dz)), this.getMeta(x + dx, y + dy, z + dz)];
    let sink = 0;
    if (T.mount[id] === 'top') { const b = get(0, -1, 0); sink = sinkInto(b[0], b[1]); }
    return modelOf(id, meta, connOf(id, meta, get), sink);
  }

  shapeBoxes(x, y, z, id, meta) {
    if (T.kit[id]) {
      const b = T.mount[id] !== 'top' && T.boxes[id] && T.boxes[id].length ? visualBoxes(id, meta, null) : null;
      if (b && b.length) return b;
      const M = this.kitModel(x, y, z, id, meta), q = M ? M.box : [0, 0, 0, 1, 1, 1];
      return [[Math.max(0, q[0]), Math.max(-1, q[1]), Math.max(0, q[2]), Math.min(1, Math.max(q[3], q[0] + 0.05)), Math.min(2, Math.max(q[4], q[1] + 0.06)), Math.min(1, Math.max(q[5], q[2] + 0.05))]];
    }
    const nb = T.fenceLike[id] ? (dx, dz) => Math.max(0, this.get(x + dx, y, z + dz)) : null;
    let boxes = visualBoxes(id, meta, nb);
    if (boxes === null || !boxes || !boxes.length) {
      const sh = T.shape[id];
      if (sh === 'cross' || sh === 'crop') boxes = [[0.15, 0, 0.15, 0.85, sh === 'crop' ? 0.3 + 0.7 * ((meta & 7) / 7) : 0.85, 0.85]];
      else if (sh === 'torch') boxes = [[0.3, 0, 0.3, 0.7, 0.75, 0.7]];
      else if (sh === 'liquid') boxes = [[0, 0, 0, 1, 0.875, 1]];
      else boxes = collisionBoxes(id, meta, nb);
      if (!boxes.length) boxes = [[0, 0, 0, 1, 1, 1]];
    }
    return boxes;
  }

  _hitCell(x, y, z, id, o, d, maxDist) {
    const meta = this.getMeta(x, y, z);
    const boxes = this.shapeBoxes(x, y, z, id, meta);
    let best = null;
    for (const b of boxes) {
      const r = rayBox(o, d, x + b[0], y + b[1], z + b[2], x + b[3], y + b[4], z + b[5]);
      if (r && r.t <= maxDist && (!best || r.t < best.t)) best = r;
    }
    if (!best) return null;
    return { x, y, z, id, meta, t: best.t, face: best.face, point: [o.x + d.x * best.t, o.y + d.y * best.t, o.z + d.z * best.t] };
  }
}

// slab test; face: 0 bottom,1 top,2 north,3 south,4 west,5 east (server convention)
export function rayBox(o, d, x0, y0, z0, x1, y1, z1) {
  let tmin = -Infinity, tmax = Infinity, face = -1;
  const axes = [[o.x, d.x, x0, x1, 4, 5], [o.y, d.y, y0, y1, 0, 1], [o.z, d.z, z0, z1, 2, 3]];
  for (const [oo, dd, a, b, fn, fp] of axes) {
    if (Math.abs(dd) < 1e-9) { if (oo < a || oo > b) return null; continue; }
    let t1 = (a - oo) / dd, t2 = (b - oo) / dd, f1 = fn, f2 = fp;
    if (t1 > t2) { [t1, t2] = [t2, t1]; [f1, f2] = [f2, f1]; }
    if (t1 > tmin) { tmin = t1; face = f1; }
    if (t2 < tmax) tmax = t2;
    if (tmin > tmax) return null;
  }
  if (tmax < 0) return null;
  return { t: Math.max(0, tmin), face };
}

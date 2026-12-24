// The Hollow devices' shaders, materials and canvas pictures (CLIENT 2 and 12.1 C0a). One set of materials serves every
// device: GLSL3 ShaderMaterials lit as the terrain's blocks are (the sky's light with the sun, and the hive's green lumen
// nodes, failing with its power) and by the six nearest Vigils' lamps, fogged and hazed like the terrain, cut by the F6
// cutaway per fragment. A material's per-device values (the light where the device stands, its glow, a fluid's level, a
// breath's phase...) are written just before each draw by APPLY from the mesh's userData.dv, the material's own defaults
// (userData.per) standing for whatever a device leaves out. devices.js makes the shared uniforms (makeUniforms) and
// writes them every frame, and makes the pictures (deviceTextures, the bio texture array among them) and the materials
// (makeMaterials) once.
//
// Materials v2 (CLIENT 2.2-2.7): every lit surface samples one texture array painted by the walls' own painters (bio
// layers, textures.js) for its grain and a relief (derivative bump mapping: no tangents), soft tissue lets light round its
// edges (wrap, and a red rim where it thins), chitin carries a thin-film sheen, the lamps leave glints. The vertex program
// VERT2 takes defines - BREATHE (a membrane's breath, or a wave along it), PERI (a bulge travelling along a tube), SWAY (a
// draught), SKIN (rigid pieces moved in one draw), BATCH (one kind's rows drawn instanced), GROW (what has grown so far:
// aT under uGrow) - so a variant (mv) is another
// program, never another material a device. New programs: the fluid in glass (a level and its meniscus, two bands
// parting, a cloudy swirl, flow and bubbles: a vessel or a ring is one draw), the glowing core of a vein (soft beads and
// one travelling front), the glyph script (CONTROLS 2.13, the strokes from panel_math.js GLYPHS), the crowd's stand-in
// boxes; the glow program also draws haze puffs, coronas and filaments. Things move through uniforms and attributes only:
// nothing is made per frame.
import * as THREE from 'three';
import { TAU, HIVE_GLOW } from './anchors.js';
import { rawCol, hexCol, seeded, toward, c01 } from './biomech.js';
import { GLYPHS, glyphStrokes } from './panel_math.js';
import { bioLayers, GLYPH_TEX, BIO_LAYERS } from '../textures.js';

// ------------------------------------------------------------------------------------------------- shaders
export const GL_COMMON = /* glsl */`
uniform float uTime, uDaylight, uMinLight, uFogNear, uFogFar, uHaze, uCut;
uniform vec3 uAmbColor, uSunColor, uSunDir, uFogColor;
float cHash(vec2 p) {
  uint h = uint(int(p.x)) * 374761393u + uint(int(p.y)) * 668265263u;
  h = (h ^ (h >> 13u)) * 1274126177u;
  h ^= h >> 16u;
  return float(h & 0xffffffu) / 16777216.0;
}
float cNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(cHash(i), cHash(i + vec2(1.0, 0.0)), u.x), mix(cHash(i + vec2(0.0, 1.0)), cHash(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fogAmt(float d) { return max((1.0 - exp(-d * uHaze)) * 0.88, smoothstep(uFogNear, uFogFar, d)); }
// the light on a surface, as the terrain's blocks are lit: the sky's (with the sun) and the lamps' - which in a hive are its
// green lumen nodes, failing with its power (ll: sky 0..1, block light 0..1, power 0..1); wrap lets the sun's light reach
// round soft tissue's edges (0: as the blocks are lit, exactly)
vec3 worldLightW(vec3 N, vec3 ll, float wrap) {
  float skyF = pow(ll.x, 1.7), blkF = pow(ll.y, 1.5);
  float ndl = max(0.0, (dot(N, uSunDir) + wrap) / (1.0 + wrap));
  vec3 outdoor = uAmbColor * (0.7 + 0.3 * N.y) + uSunColor * ndl;
  vec3 hive = vec3(0.62, 0.95, 0.72) * (0.45 + 0.55 * ll.z);
  vec3 light = outdoor * skyF * uDaylight + hive * blkF * (1.0 - 0.45 * skyF * uDaylight);
  light += vec3(uMinLight) * (0.35 + 0.65 * ll.x);
  float direct = clamp(skyF * uDaylight * 1.2, 0.0, 1.0);
  return light * mix(0.78 + 0.22 * mix(N.y, 1.0, wrap * 0.6), 1.0, direct * 0.85);
}
vec3 worldLight(vec3 N, vec3 ll) { return worldLightW(N, ll, 0.0); }
// the hall's grade (uTone 0..1, shared; 0.4 unless the hub writes it - the factory's look): toward a cold, dark, nearly
// monochrome steel - colour kept only where it is strong (flesh keeps a little of its red); the device's own lights and
// glyphs are drawn by programs that never call it, so the status colours stay whole
uniform float uTone;
vec3 tone(vec3 c) {
  if (uTone <= 0.0) return c;
  float l = dot(c, vec3(0.3, 0.56, 0.14));
  float sat = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
  float warm = clamp((c.r - max(c.g, c.b)) * 5.0, 0.0, 1.0);
  vec3 g = mix(vec3(l), c, 0.1 + 0.28 * smoothstep(0.08, 0.5, sat) + 0.4 * warm) * vec3(0.86, 0.97, 1.04);
  g *= 0.62 + 0.38 * smoothstep(0.0, 0.35, l);
  return mix(c, g, clamp(uTone, 0.0, 1.0));
}`;
// the six Vigils nearest the camera (the hub writes uLamps: xyz and strength, uLampC: colour): their light on a surface,
// stronger on the faces turned to them, and their glints (gloss) added into `glint`
export const GL_LAMPS = /* glsl */`
uniform vec4 uLamps[6];
uniform vec3 uLampC[6];
vec3 lampLight(vec3 p, vec3 N, vec3 V, float gloss, inout vec3 glint) {
  vec3 s = vec3(0.0);
  for (int i = 0; i < 6; i++) {
    vec3 d = uLamps[i].xyz - p;
    float dd = max(dot(d, d), 1e-4);
    float k = uLamps[i].w * 0.9 / (1.0 + dd * 0.35);
    vec3 L = d * inversesqrt(dd);
    s += uLampC[i] * k * (0.45 + 0.55 * max(0.0, dot(N, L)));
    float h = max(0.0, dot(N, normalize(L + V)));
    glint += uLampC[i] * k * (pow(h, 48.0) + 0.15 * pow(h, 10.0)) * gloss;      // a sharp glint and a broad sheen round it
  }
  return s;
}
// lampLight, also gathering into thru the lamps' light reaching the surface from behind (one loop for both), each glint
// with a crisp core antialiased by aw (how much a highlight's cosine changes across the pixel: one fwidth for all six) -
// the core fading out where the pixel spans more of the highlight than it can draw (small or far curved forms: no
// sparkle, no crawling) - and weighted by crisp (0 on a rough surface: no glassy core on matte bone)
vec3 lampLightT(vec3 p, vec3 N, vec3 V, float gloss, float aw, float crisp, inout vec3 glint, inout vec3 thru) {
  vec3 s = vec3(0.0);
  float core = (1.0 - smoothstep(0.018, 0.075, aw)) * crisp;
  for (int i = 0; i < 6; i++) {
    vec3 d = uLamps[i].xyz - p;
    float dd = max(dot(d, d), 1e-4);
    float k = uLamps[i].w * 0.9 / (1.0 + dd * 0.35);
    vec3 L = d * inversesqrt(dd);
    float nl = dot(N, L);
    s += uLampC[i] * k * (0.45 + 0.55 * max(0.0, nl));
    thru += uLampC[i] * k * max(0.0, -nl);
    float h = max(0.0, dot(N, normalize(L + V)));
    glint += uLampC[i] * k * (smoothstep(0.975 - aw, 0.996 + aw, h) * 1.1 * core + pow(h, 64.0) * 0.8 * (0.35 + 0.65 * core) + 0.15 * pow(h, 10.0)) * gloss;
  }
  return s;
}
// the lamps' light coming through a thin surface from behind it (membranes glow where a lamp stands beyond them)
vec3 lampThrough(vec3 p, vec3 N) {
  vec3 s = vec3(0.0);
  for (int i = 0; i < 6; i++) {
    vec3 d = uLamps[i].xyz - p;
    float dd = max(dot(d, d), 1e-4);
    s += uLampC[i] * uLamps[i].w * 0.9 / (1.0 + dd * 0.35) * max(0.0, -dot(N, d * inversesqrt(dd)));
  }
  return s;
}`;
// the bio texture array (bioLayers, textures.js): every lit device material samples this one texture
export const ENV_LAYER = BIO_LAYERS.indexOf('bio_env');
export const GL_BIO = /* glsl */`
uniform sampler2DArray uBio;`;
// WP-10b: the hall as a glossy surface mirrors it (after GL_COMMON and GL_BIO): the bio_env layer - every bearing round,
// straight down to straight up - blurred by lod (0 sharp .. 5 the hall's mean; a whole level, one fetch, so a caller
// passes a level that is the same all over a surface - a material's own, never one that varies with the pixel: a level
// stepping across a surface paints hard-edged blotches), painted at half strength. uSheen (shared, 0..1) scales it, and
// at 0 skips it - the cheap level: no reflection read, and the lit surfaces skip their curvature, the hive's veins and the
// bone's age (LIT_FRAG), each of them scaled by uSheen on the way, so easing it (stepSheen) never switches anything at once
export const GL_ENV = /* glsl */`
uniform float uSheen;
vec3 envAt(vec3 R, float lod) {
  if (uSheen <= 0.0) return vec3(0.0);
  vec2 e = vec2(atan(R.z, R.x) * 0.159155 + 0.5, clamp(0.5 + 0.5 * R.y, 0.02, 0.98));
  return textureLod(uBio, vec3(e, ${ENV_LAYER.toFixed(1)}), clamp(floor(lod + 0.5), 0.0, 5.0)).rgb * (2.0 * min(uSheen, 1.0));
}
// the same under the open sky: as much of the sky's own gradient as the sky reaches the surface (sky: 0 in a hall)
vec3 envSky(vec3 R, float lod, float sky) {
  vec3 e = envAt(R, lod);
  if (sky > 0.002) e = mix(e, (R.y > 0.0 ? mix(uFogColor, uAmbColor * 1.4 + uSunColor * 0.3, R.y) : uAmbColor * 0.25) * min(max(uSheen, 0.0), 1.0), clamp(sky, 0.0, 1.0));
  return e;
}`;
// VERT2 (CLIENT 2.3): the vertex program of every device material, plus optional attributes and deformations by define.
// Without a define it is the v1 program exactly, but for a pad's own tissue (aP: what the hive seats or lays her on).
export const VERT2 = /* glsl */`
#if defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(USE_T) || defined(SKIN) || defined(GROW)
in float aT;
in float aW;
in float aK;
out float vT;
out float vW;
out float vK;
#endif
#if defined(BREATHE) || defined(PERI) || defined(SWAY)
uniform float uPh, uAmp, uK, uBT, uBT2, uBA, uBW, uSw;
#endif
#ifdef USE_R
in float aR;
out float vR;
#endif
#ifdef BATCH
in vec4 iA;
in vec3 iC;
out vec4 vA;
out vec3 vGC;
#endif
#ifdef SKIN
uniform mat4 uBones[24];
#endif
in float aP;                        // a pad's own tissue (biomech.js TISSUE + how taut it is); 0, or no such attribute: no pad
out float vP;
out vec3 vWorld;
out vec3 vN;
out vec2 vUv;
out vec3 vObj;
out vec3 vCol;
out float vIC;                      // 1 where an instance colour is given (three tells only the vertex program so)
void main() {
  vec4 p = vec4(position, 1.0);
  vec3 n = normal;
  vObj = position;
  vP = aP;
#if defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(USE_T) || defined(SKIN) || defined(GROW)
  vT = aT; vW = aW; vK = aK;
#endif
#ifdef USE_R
  vR = aR;
#endif
#ifdef SKIN
  mat4 bm = uBones[clamp(int(aK + 0.5), 0, 23)];   // (24 pieces at most: a part keyed past 23 moves with the last)
  p = bm * p;
  n = mat3(bm) * n;
#endif
#ifdef BREATHE
  p.xyz += n * aW * uAmp * (uK > 0.0 ? sin(uPh - aT * uK) : sin(uPh));
#endif
#ifdef PERI
  float e1 = (aT - uBT) / uBW, e2 = (aT - uBT2) / uBW;
  p.xyz += n * aW * uBA * max(exp(-e1 * e1), exp(-e2 * e2));
#endif
#ifdef SWAY
  p.x += aW * uSw * sin(uPh + aT * 3.0 + aK);
#endif
#ifdef USE_INSTANCING
  p = instanceMatrix * p;
  n = mat3(instanceMatrix) * n;
#endif
#ifdef USE_INSTANCING_COLOR
  vCol = instanceColor;
  vIC = 1.0;
#else
  vCol = vec3(1.0);
  vIC = 0.0;
#endif
#ifdef BATCH
  vA = iA;
  vGC = iC;
#endif
  vec4 w = modelMatrix * p;
  vWorld = w.xyz;
  vN = normalize(mat3(modelMatrix) * n);
  vUv = uv;
  vec4 m = viewMatrix * w;
  gl_Position = projectionMatrix * m;
  // a hide lies a hair over its ribs and a tendon a hair over its hide: seen from the side they lie on, their depth (not
  // their place) is taken a little nearer to the eye, or what is under them would come through in specks where the depth
  // is coarse - far off, and at a multisampled edge. (From the other side the ribs are the nearer: nothing is moved)
  if (aP > 2.0 && aP < 6.0) {
    float l = max(length(m.xyz), 1e-4), over = clamp(4.0 * dot(vN, cameraPosition - w.xyz) / l, 0.0, 1.0);
    float d = over * min((aP < 4.0 ? 1.0 : 1.5) * (0.005 + 0.001 * l), 0.2 * l);
    gl_Position.z += projectionMatrix[3][2] * d / (l - d);
  }
}`;
export const VERT = VERT2;
export const FRAG_IN = /* glsl */`
precision highp float;
in vec3 vWorld;
in vec3 vN;
in vec2 vUv;
in vec3 vObj;
in vec3 vCol;
out vec4 fragColor;
${GL_COMMON}`;
// what VERT2 hands on under its defines
export const FRAG_T = /* glsl */`
#if defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(USE_T) || defined(SKIN) || defined(GROW)
in float vT;
in float vW;
in float vK;
#endif
#ifdef USE_R
in float vR;
#endif
#ifdef BATCH
in vec4 vA;
in vec3 vGC;
#endif`;
// What the hive seats or lays a captive on (PADS): the hide stretched over a pad's ribs, the tendons across it and the horn
// of a pad's own ribs, each a living tissue in whatever lit material the pad is drawn with (the vertices say which: aP,
// biomech.js TISSUE). Matte, in dark bone, amber and ichor: its colour slack (between the ribs; the hide mottled from
// amber to ichor) and taut (over them, where the rib shows through; a horn where the hide has worn it), dark the hide's
// veins and the gaps between a tendon's strands; gloss and rough as uGloss and uSurf.y are, relief as uBump, through how
// much of a lamp's light behind it a thin hide lets by. Never glossy, never pink or red (test_hollow_biomech.py reads it)
export const PADS = Object.freeze({
  hide: Object.freeze({ slack: [0.225, 0.16, 0.08], ichor: [0.14, 0.122, 0.062], taut: [0.54, 0.47, 0.33], dark: [0.028, 0.066, 0.05], gloss: 0.12, rough: 0.86, f0: 0.012, relief: 0.9, through: 0.4 }),
  tendon: Object.freeze({ slack: [0.36, 0.3, 0.185], taut: [0.6, 0.53, 0.38], dark: [0.12, 0.096, 0.055], gloss: 0.18, rough: 0.76, f0: 0.02, relief: 0.7 }),
  horn: Object.freeze({ slack: [0.13, 0.095, 0.055], taut: [0.46, 0.38, 0.24], dark: [0.05, 0.038, 0.024], gloss: 0.2, rough: 0.72, f0: 0.02, relief: 0.8 }),
});
const glf = (x) => (Array.isArray(x) ? `vec3(${x.map((v) => v.toFixed(4)).join(', ')})` : x.toFixed(4));
// surfaces lit like the world: chitin (glossy black plates, a dim seam of light in each groove, a thin-film sheen), bone,
// flesh (light round its edges, a red rim where it thins), black metal, sinew (twisted glistening strands), a throat
// (rings closing inward), amber resin, cartilage (pale rings, a cool rim) - each over its painting from the bio layers
export const LIT_FRAG = /* glsl */`${FRAG_IN}
${FRAG_T}
${GL_BIO}
${GL_ENV}
${GL_LAMPS}
uniform vec3 uBase, uLL, uGlowC;
uniform float uPat, uRib, uGloss, uGlowI, uLayer, uTexS, uTexK, uBump, uWrap, uIri;
uniform vec4 uSurf;
uniform float uFloorY;
in float vP;
#ifdef GROW
uniform float uGrow;
#endif
void main() {
  if (vWorld.y > uCut) discard;
#ifdef GROW
  if (vT > uGrow) discard;                                           // what has not grown yet (coral, a husk's crust)
  float tip = 1.0 - smoothstep(0.0, 0.06, uGrow - vT);               // its newest growth, pale and lit a little
#endif
#ifdef BATCH
  vec3 LL = vA.xyz, GC = vGC;
  float GI = vA.w;
#else
  vec3 LL = uLL, GC = uGlowC;
  float GI = uGlowI;
#endif
  vec3 V = normalize(cameraPosition - vWorld), Ng = normalize(vN);
  if (!gl_FrontFacing && (vP < 1.5 || dot(Ng, V) < 0.0)) Ng = -Ng;      // (a hide's ridge seen edge-on: the facet behind it is the same skin, not its underside)
  vec3 base = uBase * vCol;
  float pat = uPat, glossK = uGloss, roughK = uSurf.y, f0 = uSurf.x, creaseK = uSurf.z, thruK = uSurf.w, wrapK = uWrap, bumpK = uBump, iriK = uIri;
  // the wall's own painting, tiled uTexS a metre, over the procedural base (colour), its alpha the height: a relief
  vec4 tx = texture(uBio, vec3(vUv * uTexS, uLayer));
  float hgt = tx.a;
  base = mix(base, base * tx.rgb * 2.2, uTexK);
  // a pad's own tissue in place of all that (0: no pad, 1 its hide, 2 its tendon, 3 its horn), its place on it in its own
  // uv - so it never swims on a pad that moves (its layers read at a level taken here, outside the branch)
  float pad = floor(vP * 0.5), taut = clamp(vP - 2.0 * pad - 0.5, 0.0, 1.0), fine = length(fwidth(vUv)) * 32.0;
  if (pad > 0.5) {
    pat = 7.0 + pad; wrapK = 0.0; iriK = 0.0;
    if (pad < 1.5) {                                                 // the hide: fibres drawn from rib to rib, veins wandering through it
      vec3 cloud = textureLod(uBio, vec3(vUv * 1.3 + 0.31, 19.0), log2(max(1.0, fine * 1.3))).rgb;
      vec2 p = vUv + (vec2(cNoise(vUv * 3.3 + 7.7), cNoise(vUv * 3.3 + 31.3)) - 0.5) * 0.24 + (cloud.rg - 0.5) * 0.05;
      float fib = textureLod(uBio, vec3(vUv * vec2(9.0, 3.0), 6.0), log2(max(1.0, fine * 9.0))).a, deep = cNoise(vUv * 5.1 + 19.0);
      // (a great vein lies near the skin in one place and deep in the next, a dark halo round it; the small ones are clearest
      // where it is deep)
      float lie = smoothstep(0.2, 0.55, deep), lod = log2(max(1.0, fine * 4.3));
      vec3 at = vec3(p * vec2(4.3, 3.4), 17.0);
      // (both fade out before a pixel spans so many of their texels that they would break into dashes: the small ones a few
      // steps away, the great ones across a hall)
      float great = smoothstep(0.46, 0.9, textureLod(uBio, at, lod).a) * lie * (1.0 - smoothstep(2.0, 5.0, fine * 4.3)), halo = smoothstep(0.12, 0.5, textureLod(uBio, at, lod + 2.3).a) * lie;
      vec2 p2 = mat2(0.62, 0.78, -0.78, 0.62) * p;
      float small = 0.7 * smoothstep(0.44, 0.9, textureLod(uBio, vec3(p2 * vec2(10.5, 9.0), 17.0), log2(max(1.0, fine * 10.5))).a) * (1.0 - 0.6 * smoothstep(0.45, 0.8, deep)) * (1.0 - smoothstep(1.1, 2.6, fine * 10.5));
      float over = smoothstep(0.42, 0.95, taut), press = 1.0 - 0.55 * over;                    // (over a rib: the skin pale and thin, its veins pressed flat)
      // (its relief as below: each part of it only where a pixel is finer than its own texels)
      float near4 = 1.0 - smoothstep(0.3, 0.9, fine * 4.3), near10 = 1.0 - smoothstep(0.3, 0.9, fine * 10.5);
      hgt = 0.35 + 0.3 * fib * near10 + 0.4 * max(great * near4, small * near10) * press;
      base = mix(${glf(PADS.hide.slack)}, ${glf(PADS.hide.ichor)}, smoothstep(0.3, 0.75, cNoise(vUv * 4.3 + 5.5) * 0.7 + cloud.b * 0.3));
      base = mix(base, ${glf(PADS.hide.taut)}, 0.38 * smoothstep(0.0, 0.6, taut) + 0.62 * over) * (0.82 + 0.36 * fib);
      base = mix(base, ${glf(PADS.hide.dark)}, max(0.84 * max(great, small), 0.34 * halo) * press);
      glossK = ${glf(PADS.hide.gloss)}; roughK = ${glf(PADS.hide.rough)}; f0 = ${glf(PADS.hide.f0)}; bumpK = ${glf(PADS.hide.relief)};
      thruK = ${glf(PADS.hide.through)} * (1.0 - 0.85 * over);                                  // (light behind it shows the ribs' shadows)
    } else {                                                         // a tendon, or horn: strands drawn along it
      bool horn = pad > 2.5;
      float st = textureLod(uBio, vec3(vUv * (horn ? vec2(13.0, 1.5) : vec2(26.0, 2.5)), 6.0), log2(max(1.0, fine * (horn ? 13.0 : 26.0)))).a;
      hgt = st * (1.0 - smoothstep(0.3, 0.9, fine * (horn ? 13.0 : 26.0))); thruK = 0.0;
      if (horn) {
        base = mix(${glf(PADS.horn.dark)}, mix(${glf(PADS.horn.slack)}, ${glf(PADS.horn.taut)}, taut), smoothstep(0.08, 0.55, st));
        glossK = ${glf(PADS.horn.gloss)}; roughK = ${glf(PADS.horn.rough)}; f0 = ${glf(PADS.horn.f0)}; bumpK = ${glf(PADS.horn.relief)};
      } else {
        base = mix(${glf(PADS.tendon.dark)}, mix(${glf(PADS.tendon.slack)}, ${glf(PADS.tendon.taut)}, taut), smoothstep(0.12, 0.6, st));
        glossK = ${glf(PADS.tendon.gloss)}; roughK = ${glf(PADS.tendon.rough)}; f0 = ${glf(PADS.tendon.f0)}; bumpK = ${glf(PADS.tendon.relief)};
      }
    }
  }
  vec3 dpx = dFdx(vWorld), dpy = dFdy(vWorld);
  vec3 r1 = cross(dpy, Ng), r2 = cross(Ng, dpx);
  float det = dot(dpx, r1);
  vec3 grad = sign(det) * (dFdx(hgt) * r1 + dFdy(hgt) * r2);
  // (the relief fades where a texel of the painting is smaller than about two pixels: there its slope is noise - a
  // glittering crosshatch on fine strands and ribs - and the mipmapped colour already carries it)
  float tpp = length(fwidth(vUv * uTexS)) * 32.0;                    // texels of the painting a pixel spans
  vec3 N = normalize(abs(det) * Ng - bumpK * 0.012 * (1.0 - smoothstep(0.3, 0.9, tpp)) * grad);
  // the form's own curvature, from how its normal turns across the pixel (per metre: > 0 a ridge or an edge, < 0 a crease),
  // and the hive's veins in the world's own space, running on from part to part (what touches looks grown together) -
  // both skipped at the cheap level (uSheen 0) and scaled by uSheen on the way there (no switch); the curvature is
  // estimated a pixel quad at a time, so where the normal turns fast across the pixel (small curved forms, far detail)
  // it is noise - a checker in the highlights - and fades out
  float near = 1.0 - smoothstep(10.0, 28.0, length(vWorld - cameraPosition));   // (far off, a pixel spans too much of the form)
  float ks = clamp(uSheen, 0.0, 1.0), curv = 0.0, vnet = 0.0;
  if (uSheen > 0.0) {
    curv = dot(dFdx(Ng), dpx) / max(dot(dpx, dpx), 1e-12) + dot(dFdy(Ng), dpy) / max(dot(dpy, dpy), 1e-12);
    curv *= ks * (1.0 - smoothstep(0.12, 0.45, length(fwidth(Ng))));
    float wv = 1.0 - abs(cNoise(vec2(vWorld.x * 3.1 + vWorld.z * 2.3, vWorld.y * 3.3 + vWorld.z * 0.7)) * 2.0 - 1.0);
    float wv2 = 1.0 - abs(cNoise(vec2(vWorld.z * 3.7 - vWorld.x * 1.9, vWorld.y * 2.9 - vWorld.x * 0.8) + 11.0) * 2.0 - 1.0);
    vnet = pow(max(wv, wv2 * 0.92), 30.0) * near * ks;
  }
  float crease = smoothstep(-0.5, -9.0, curv) * near, ridge = smoothstep(5.0, 30.0, curv) * near;
  float cav = 1.0 - smoothstep(0.06, 0.5, hgt);                       // the painting's crevices
  float n = cNoise(vWorld.xz * 9.0 + vWorld.y * 7.0) * 0.6 + cNoise(vec2(vWorld.z, vWorld.y) * 23.0 + 1.3) * 0.4;
  float t = fract(vUv.y * uRib);
  float plate = smoothstep(0.0, 0.2, t) * smoothstep(1.0, 0.8, t);     // 1 on a rib, 0 in the groove between
  float sh = 1.0, seam = 0.0, gloss = glossK, rough = roughK, envK = 1.0;
  if (pat < 0.5) {                                                  // chitin: black plates, oily, a seam's depth lit green
    base *= 0.8 + 0.4 * n;
    seam = max((1.0 - smoothstep(0.02, 0.08, hgt)) * smoothstep(0.5, 0.7, n) * 0.7, vnet * vnet * 0.22);   // and the hive's veins, faintly lit
    base *= 1.0 - 0.55 * vnet;
    gloss *= 0.55 + 0.45 * smoothstep(0.1, 0.5, hgt);
    rough *= 0.7 + 1.1 * cav;
  } else if (pat < 1.5) {                                           // bone: ivory where it stands and is worn, tobacco where it sinks
    float age = 0.3, trail = 0.0;
    if (uSheen > 0.0) {
      age = mix(0.3, smoothstep(0.4, 0.8, cNoise(vWorld.xz * 1.7 + vWorld.y * 1.3 + 3.1) * 0.65 + cNoise(vWorld.zy * 4.3 - 1.7) * 0.35), ks);
      trail = smoothstep(0.55, 0.85, cNoise(vec2((vWorld.x + vWorld.z) * 9.0, vWorld.y * 0.9 + 7.0))) * near * ks;   // grime run down it
    }
    float stain = clamp(cav * 0.7 + crease * 0.85 + (0.55 - n) * 0.35 + age * 0.6 + trail * 0.35, 0.0, 1.0);
    float pore = 0.0;
    if (uSheen > 0.0) pore = smoothstep(0.35, 0.75, cNoise(vWorld.xz * 17.0 + vWorld.y * 15.0) * 0.6 + cav * 0.6) * near * ks;   // porous, matte patches
    base *= mix(vec3(0.98, 0.93, 0.8), vec3(0.52, 0.37, 0.2), stain);
    base = mix(base, base * vec3(0.5, 0.3, 0.24), vnet * vnet * 0.4);                 // (the hive's veins faint on bone)
    base *= (1.0 + 0.12 * ridge) * (1.0 - 0.12 * pore);
    // matte: bone is no metal - it shines only where it is worn smooth (its ridges), dull in its pits and stains
    gloss *= (0.4 + 1.1 * ridge + 0.3 * (1.0 - cav) + 0.25 * trail) * (1.0 - 0.6 * stain) * (1.0 - 0.5 * pore);
    rough = mix(rough, rough * 0.6, ridge) + 0.2 * pore;
    envK = 0.45 * (1.0 - 0.75 * stain) * (1.0 - 0.6 * pore) + 0.25 * ridge;
    cav *= 0.6;
  } else if (pat < 2.5) {                                           // flesh: raised veins, glistening on the lobes, dark in the creases
    float v1 = 1.0 - abs(cNoise(vec2(vWorld.x + vWorld.z, vWorld.y) * 6.0) * 2.0 - 1.0);
    float v2 = 1.0 - abs(cNoise(vec2(vWorld.z - vWorld.x, vWorld.y) * 11.0 + 5.0) * 2.0 - 1.0);
    float vein = pow(max(v1, v2 * 0.9), 7.0);
    base = mix(base * (0.8 + 0.3 * n), base * vec3(1.35, 0.55, 0.8), vein * 0.7);
    gloss *= 0.5 + 0.9 * smoothstep(0.35, 0.75, hgt);
    rough *= 0.6 + 1.0 * cav;
  } else if (pat < 3.5) {                                           // gunmetal: plates and scratches
    vec2 g = fract(vUv * 5.0);
    float edge = min(min(g.x, 1.0 - g.x), min(g.y, 1.0 - g.y));
    sh = 0.75 + 0.25 * smoothstep(0.0, 0.06, edge);
    base *= 0.85 + 0.3 * n;
    seam = (1.0 - smoothstep(0.0, 0.025, edge)) * 0.35 * smoothstep(0.5, 0.7, n);
    rough *= 0.7 + 0.6 * n;
  } else if (pat < 4.5) {                                           // sinew: twisted glistening strands
    float sa = vUv.y * uRib + vUv.x * 5.0, s = fract(sa);
    float strand = mix(0.6, smoothstep(0.0, 0.25, s) * smoothstep(1.0, 0.7, s), 1.0 - smoothstep(0.08, 0.3, fwidth(sa)));    // (strands finer than a few pixels: their mean, no sparkle)
    sh = 0.55 + 0.45 * strand;
    base *= 0.85 + 0.3 * n;
    gloss *= 0.6 + 0.6 * strand;
  } else if (pat < 5.5) {                                           // a throat: rings closing inward, dark at its heart
    float r = length(vUv - 0.5) * 2.0;
    float ring = 0.5 + 0.5 * sin(r * 30.0 + uTime * 1.4);
    sh = (0.35 + 0.65 * ring) * smoothstep(0.0, 0.85, r);
  } else if (pat < 6.5) {                                           // amber resin: ribbed, glowing a little of itself
    sh = 0.7 + 0.3 * plate;
    base *= 0.85 + 0.3 * n;
  } else if (pat < 7.5) {                                            // cartilage: pearly, light passing through (its rings are its form's)
    base *= (0.92 + 0.16 * n) * mix(vec3(1.0, 0.8, 0.8), vec3(0.94, 1.0, 1.06), smoothstep(0.3, 0.7, hgt));
    base = mix(base, base * vec3(1.0, 0.5, 0.52), vnet * 0.5);
    gloss *= 1.1 + 0.6 * smoothstep(0.4, 0.8, hgt);
  } else {                                                           // a pad's hide, tendon or horn: matte, nothing of the hall mirrored in it
    base *= 0.82 + 0.36 * n;
    sh = pat < 8.5 ? 0.7 + 0.3 * smoothstep(0.0, 0.45, taut) : 0.8 + 0.2 * taut;      // (the hide lies deep between its ribs)
    gloss *= 0.5 + 0.5 * taut;
    envK = 0.0;
    cav = 0.0;
  }
  // the crevices darken by the painting's cavities only: the curvature comes a triangle at a time, so on a fine form
  // (flutes, ribs, knobs) a crease from it would come out in blocks - it only ages bone and polishes its ridges
  float occ = 1.0 - creaseK * clamp(cav * 0.5, 0.0, 0.85);
  occ *= 1.0 - 0.55 * (1.0 - smoothstep(0.0, 0.5, vWorld.y - uFloorY)) * (1.0 - smoothstep(0.4, 0.9, Ng.y));   // dark where it meets its floor
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float nh = max(0.0, dot(N, normalize(L + V))), ro = clamp(rough, 0.0, 1.0);
  // a crisp highlight's edge a pixel wide, however wide the pixel is; where the pixel spans more of the highlight than it
  // can draw (small or far curved forms) the core fades to the broad sheen instead of sparkling; rough surfaces get none
  float aw = fwidth(nh) * 1.5, crisp = 1.0 - smoothstep(0.35, 0.7, ro);
  vec3 glint = vec3(0.0), thru = vec3(0.0);
  float hemi = 0.5 + 0.5 * smoothstep(-0.85, 0.7, N.y);               // what faces down gets less of the hall's light
  vec3 light = worldLightW(N, LL, wrapK) * hemi + lampLightT(vWorld, N, V, gloss, aw, crisp, glint, thru);
  float ll = dot(light, vec3(0.3, 0.5, 0.2));
  float nv = max(0.0, dot(N, V)), fres = 1.0 - nv;
  float spec = (pow(nh, 34.0) + smoothstep(0.962 - aw, 0.99 + aw, nh) * 0.7 * crisp * (1.0 - smoothstep(0.012, 0.05, aw))) * gloss;   // a broad sheen and a crisp, glassy highlight in it
  float rim = pow(fres, 3.0) * gloss * 0.3;
  // the hall in the surface: mirrored by what is glossy, blurred by the material's roughness (one level for the whole
  // material, a level over the 32-pixel picture's own blockiness: no level boundary on any surface, so no blotches), its
  // strength following the pixel's roughness smoothly, stronger toward grazing (Schlick)
  float F = f0 + (1.0 - f0) * pow(fres, 5.0);
  vec3 film = vec3(1.0);
  if (iriK > 0.0) film = mix(vec3(1.0), 0.6 + 0.6 * cos(6.2832 * (vec3(0.0, 0.13, 0.27) + fres * 1.2 + n * 0.35)), clamp(iriK * 1.6, 0.0, 1.0));   // (gunmetal: a narrow band of hues)
  vec3 env = envSky(reflect(-V, N), floor(1.0 + uSurf.y * 4.0), pow(LL.x, 1.7) * uDaylight) * F * (1.0 - 0.5 * ro) * (0.3 + 0.7 * clamp(ll * 1.5, 0.0, 1.0)) * envK;
  vec3 col = base * sh * light * occ + ((spec + rim) * (light * 0.9 + vec3(0.03, 0.04, 0.035)) + glint) * film * mix(1.0, occ, 0.7) + env * film * occ;
  col += wrapK * 0.35 * fres * fres * vec3(0.9, 0.25, 0.2) * base * 2.0 * (0.2 + ll);
  col += thruK * thru * base * (pat > 7.5 ? vec3(1.2, 0.95, 0.6) : vec3(1.3, 0.75, 0.65)) * (0.6 + 0.4 * fres);       // light through thin tissue from behind (a pad's: amber)
  if (pat > 0.5 && pat < 1.5) col = mix(col, vec3(dot(col, vec3(0.3, 0.56, 0.14))) * vec3(1.08, 1.0, 0.84), 0.3);    // bone stays ivory under green light
  if (pat > 5.5 && pat < 6.5) col += base * 0.16 * (0.5 + 0.5 * LL.z);
  if (pat > 6.5 && pat < 7.5) col += vec3(0.55, 0.65, 0.7) * fres * fres * 0.18 * (0.3 + ll);
  if (pat > 1.5 && pat < 2.5) col += vec3(0.3, 0.72, 0.6) * pow(fres, 4.0) * 0.22 * (0.35 + ll);    // cold light on warm flesh
#ifdef GROW
  col = mix(col, vec3(0.9, 0.86, 0.78) * (0.25 + light), tip * 0.5);
#endif
  col = (pat > 0.5 && pat < 1.5) || pat > 7.5 ? mix(col, tone(col), 0.5) : tone(col);   // (the grade takes the surface, never the device's own glow; bone keeps its ivory, a pad its amber)
  col += GC * (seam * GI + (pow(fres, 3.0) * 0.12 + pow(fres, 6.0) * 0.3) * pow(LL.y, 1.5) * (0.3 + 0.7 * LL.z) * (0.6 + 0.4 * hemi));
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// light that adds itself (additive): flat (uSoft 0), a soft disc on a quad (1), a corona of soft streaks (2), a slow swell
// travelling along filaments (3: aT along them), a noisy haze puff (4)
export const GLOW_FRAG = /* glsl */`${FRAG_IN}
${FRAG_T}
uniform vec3 uColor;
uniform float uI, uSoft;
void main() {
  if (vWorld.y > uCut) discard;
#ifdef BATCH
  float k = vA.w;
  vec3 C = vGC;
#else
  float k = uI;
  vec3 C = uColor;
#endif
  vec2 c = vUv - 0.5;
  float r = length(c) * 2.0;
  if (uSoft > 3.5) {
    float nz = cNoise(vUv * 4.0 + vWorld.xz * 0.6 + vec2(uTime * 0.09, -uTime * 0.06)) * 0.6 + cNoise(vUv * 9.0 + vWorld.y * 0.8 - uTime * 0.05) * 0.4;
    k *= pow(clamp(1.0 - r, 0.0, 1.0), 1.4) * (0.3 + 0.7 * nz);
  } else if (uSoft > 2.5) {
#if defined(USE_T) || defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(SKIN) || defined(GROW)
    k *= 0.8 + 0.17 * sin(vT * 12.0 - uTime * 2.0);
#endif
  } else if (uSoft > 1.5) {
    float a = atan(c.y, c.x), q = clamp(1.0 - r, 0.0, 1.0);
    float st = cNoise(vec2(a * 4.0 + 7.0, r * 3.0 - uTime * 0.25)) * 0.5 + 0.5;
    k *= pow(q, 1.5) * (0.5 + 0.35 * st) + exp(-r * r * 9.0) * 0.45 * q;     // a hot heart in a soft, faintly streaked halo
  } else if (uSoft > 0.5) {
    float q = clamp(1.0 - r, 0.0, 1.0);
    k *= pow(q, 2.4) * 0.6 + exp(-r * r * 16.0) * 0.55 * q;
  }
  k *= 1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92;
  fragColor = vec4(C * vCol * k, 1.0);
}`;
// glass: lids, the bell, vessels - smoky, a fresnel sheen, glints of the lamps; mist drifting inside (world space: no
// seams). One program for both passes: uSide 0 keeps the far faces (drawn first), 1 the near ones
export const GLASS_FRAG = /* glsl */`${FRAG_IN}
${GL_BIO}
${GL_ENV}
${GL_LAMPS}
uniform vec3 uLL, uTint, uMistC;
uniform float uAlpha, uMist, uSide, uEtch;
void main() {
  if (vWorld.y > uCut) discard;
  if ((uSide < 0.5) == gl_FrontFacing) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.5);
  vec3 glint = vec3(0.0);
  vec3 light = worldLight(N, uLL) + lampLight(vWorld, N, V, 1.0, glint);
  vec2 q = vec2(vWorld.x * 2.4 + vWorld.y * 1.3 + uTime * 0.12, vWorld.z * 2.4 - vWorld.y * 0.9 - uTime * 0.08);
  float n = cNoise(q) * 0.55 + cNoise(q * 2.2 + 4.1) * 0.45;
  float mist = uMist * smoothstep(0.28, 0.78, n);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 60.0);
  // the hall mirrored in the glass (Schlick), and the glass's thickness catching the light along its silhouette
  float nv = abs(dot(N, V)), F = 0.04 + 0.96 * pow(1.0 - nv, 5.0), edge = smoothstep(0.7, 0.97, 1.0 - nv);
  vec3 env = envSky(reflect(-V, N), 0.5, pow(uLL.x, 1.7) * uDaylight) * F * (0.45 + 0.55 * clamp(dot(light, vec3(0.3, 0.5, 0.2)) * 1.5, 0.0, 1.0));
  vec3 col = uTint * (0.3 + light * 0.8) + vec3(0.55, 0.72, 0.64) * fres * (0.1 + light * 0.6) + spec * (0.12 + light) + glint * 1.2 + env * 1.2;
  col += vec3(0.6, 0.75, 0.68) * edge * (0.08 + 0.4 * light);
  // a vessel's etching (uEtch, per device; 0 none): a graduated scale up one side - a fine line every 2.5 cm across a
  // narrow window, every fourth reaching farther, and the scale's spine - frosted into the glass
  float etch = 0.0;
  if (uEtch > 0.0) {
    float ea = abs(atan(vObj.z, vObj.x) + 1.9), tick = vObj.y * 40.0;
    float major = 1.0 - step(0.5, mod(floor(tick + 0.5), 4.0));
    float win = 1.0 - smoothstep(0.16 + 0.14 * major, 0.2 + 0.14 * major, ea);
    float spine = 1.0 - smoothstep(0.004, 0.012, ea * length(vObj.xz));
    etch = max(smoothstep(0.38, 0.47, abs(fract(tick) - 0.5)) * win, spine * 0.6) * clamp(uEtch, 0.0, 1.0);
  }
  col += vec3(0.72, 0.86, 0.8) * etch * (0.18 + 0.6 * light);
  col = mix(col, uMistC * (0.55 + 0.45 * light), clamp(mist, 0.0, 1.0));
  float a = clamp(uAlpha + fres * 0.38 + mist * 0.55 + spec * 0.4 + dot(glint, vec3(0.33)) * 0.5 + dot(env, vec3(0.3, 0.5, 0.2)) * 0.9 + edge * 0.3 + etch * 0.5, 0.0, 0.97) * (uSide < 0.5 ? 0.6 : 1.0);
  col = tone(col);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// a membrane: translucent, veined (big veins in object space, fine capillaries from bio_memb when uVein > 0), lit from
// within (the veins dark against its light), glinting; one program for both passes (uSide, as glass)
export const MEMB_FRAG = /* glsl */`${FRAG_IN}
${FRAG_T}
${GL_BIO}
${GL_ENV}
${GL_LAMPS}
uniform vec3 uLL, uTint, uVeinC, uInnerC;
uniform float uAlpha, uVein, uInner, uSide, uSeed;
void main() {
  if (vWorld.y > uCut) discard;
  if ((uSide < 0.5) == gl_FrontFacing) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.0);
  vec3 p = vObj * 3.0 + uSeed;
  float v1 = 1.0 - abs(cNoise(vec2(p.x + p.z, p.y) * 2.3) * 2.0 - 1.0);
  float v2 = 1.0 - abs(cNoise(vec2(p.z - p.x, p.y) * 4.1 + 7.0) * 2.0 - 1.0);
  float vein = pow(max(v1, v2 * 0.85), 9.0);
  float capil = texture(uBio, vec3(vUv * 2.2 + uSeed * 0.37, 4.0)).a;
  vein = max(vein, capil * 0.6 * step(0.001, uVein));
  float n = cNoise(vec2(p.x * 3.0 + p.y, p.z * 3.0 - p.y) + uSeed);
  vec3 glint = vec3(0.0), thru = vec3(0.0);
  vec3 light = worldLightW(N, uLL, 0.4) + lampLightT(vWorld, N, V, 0.6, 0.01, 1.0, glint, thru);
  vec3 col = uTint * (light * 0.9 + 0.05) * (0.8 + 0.4 * n);
  vec3 inner = uInnerC * uInner * (1.0 - fres * 0.75);                   // its own light (added after the grade)
  col += thru * uTint * vec3(1.0, 0.58, 0.45) * 0.75 * (1.0 - fres * 0.6);
  col = mix(col, uVeinC * (0.35 + 0.65 * uVein) + uVeinC * light * 0.3, vein * 0.85);
  float back = clamp(uInner + dot(thru, vec3(0.33)) * 1.2, 0.0, 1.0);            // lit from within or behind: the veins dark on it
  col = mix(col, col * 0.3, vein * back * 0.6);
  float F = 0.03 + 0.97 * pow(1.0 - abs(dot(N, V)), 5.0);
  vec3 env = envSky(reflect(-V, N), 1.0, pow(uLL.x, 1.7) * uDaylight) * F * (0.4 + 0.6 * clamp(dot(light, vec3(0.3, 0.5, 0.2)) * 1.5, 0.0, 1.0));
  col += glint * 0.8 + env;
  float a = clamp(uAlpha * (0.6 + 0.4 * fres) + vein * 0.2 + dot(glint, vec3(0.3)) + dot(env, vec3(0.3, 0.5, 0.2)) * 0.8, 0.0, 0.98) * (uSide < 0.5 ? 0.7 : 1.0);
  col = tone(col) + inner * (1.0 - vein * 0.85) * (1.0 - vein * back * 0.6);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// the Lumen Gland's fluid: blood swirling, gold plasma separating upward (faster while it draws), glowing of itself
export const GLAND_FRAG = /* glsl */`${FRAG_IN}
uniform float uFlow, uI;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 p = normalize(vObj);
  float ang = atan(p.z, p.x);
  float sp = 0.22 + 0.8 * uFlow;
  float sw = cNoise(vec2(ang * 2.5 + uTime * sp + p.y * 2.0, p.y * 3.0 - uTime * 0.15)) * 0.6
           + cNoise(vec2(ang * 5.0 - uTime * sp * 1.3, p.y * 6.0 + 2.0)) * 0.4;
  float sep = smoothstep(-0.05, 0.45, p.y + (sw - 0.5) * 0.9);
  vec3 blood = vec3(0.4, 0.015, 0.04) * (0.5 + 1.0 * sw);
  vec3 gold = vec3(1.0, 0.8, 0.32) * (0.8 + 0.7 * sw);
  vec3 col = mix(blood, gold, sep * (0.3 + 0.7 * uFlow)) * uI;
  col *= 1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.9;
  fragColor = vec4(col, 0.72);
}`;
// clear amber resin, mineral veins creeping through it with uGrow (uFace, uHole: a round cut in it about a point); one program
// for both passes (uSide). Nothing of today is drawn with it - the Lithic Cocoon's back-shell is the opaque lit 'resin' - but
// kinds still to be built are designed with it (CLIENT 6.8, 6.19, 6.29, 6.31)
export const RESIN_FRAG = /* glsl */`${FRAG_IN}
${GL_BIO}
${GL_ENV}
${GL_LAMPS}
uniform vec3 uLL, uHole, uVeinC;
uniform vec4 uFace;
uniform float uGrow, uSide, uSeed, uI;
void main() {
  if (vWorld.y > uCut) discard;
  if ((uSide < 0.5) == gl_FrontFacing) discard;
  float lip = 0.0;
  if (uFace.w > 0.5) {
    vec3 dd = (vWorld - uFace.xyz) / uHole;
    float e = dot(dd, dd);
    if (e < 1.0) discard;
    lip = 1.0 - smoothstep(1.0, 1.7, e);
  }
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.2);
  vec3 p = vObj * 2.6 + uSeed;
  float n = cNoise(vec2(p.x + p.z, p.y) * 3.0) * 0.6 + cNoise(vec2(p.z - p.x, p.y) * 7.0 + 3.0) * 0.4;
  float v = 1.0 - abs(cNoise(vec2(p.x * 1.7 + p.z, p.y * 1.3 - uTime * 0.02)) * 2.0 - 1.0);
  float vein = pow(v, 10.0) * smoothstep(0.0, 1.0, uGrow * 1.4 - (vObj.y - 0.1) * 0.35);
  vec3 glint = vec3(0.0);
  vec3 light = worldLight(N, uLL) + lampLight(vWorld, N, V, 0.8, glint);
  vec3 amber = vec3(0.86, 0.5, 0.13) * (0.7 + 0.45 * n);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 50.0);
  vec3 col = amber * (light * 0.85 + 0.14 * uI) + spec * (0.1 + light * 0.8) + vec3(1.0, 0.75, 0.35) * fres * 0.12 * uI + glint;
  col = mix(col, uVeinC * (0.5 + 0.5 * uI), vein * 0.8);
  col = mix(col, amber * 0.28 * (light + 0.1), lip * 0.7);
  col += envSky(reflect(-V, N), 0.5, pow(uLL.x, 1.7) * uDaylight) * (0.05 + 0.95 * pow(1.0 - abs(dot(N, V)), 5.0)) * (1.0 - lip);
  float a = clamp(0.78 + fres * 0.2 + vein * 0.2 + lip * 0.2, 0.0, 0.98) * (uSide < 0.5 ? 0.75 : 1.0);
  col = tone(col);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// crystals and gems: flat facets, lit, glowing a little of themselves
export const CRYST_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uColor;
uniform float uI;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(cross(dFdx(vWorld), dFdy(vWorld)));
  vec3 V = normalize(cameraPosition - vWorld);
  if (dot(N, V) < 0.0) N = -N;
  vec3 c = uColor * vCol;
  vec3 light = worldLight(N, uLL);
  float facet = 0.5 + 0.5 * abs(dot(N, normalize(vec3(0.45, 0.8, 0.3))));
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 24.0);
  vec3 col = c * (0.15 + 0.85 * light) * facet + c * 0.45 * uI + spec * (0.2 + light) * 0.8;
  col = mix(col, tone(col), 0.5);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// a belt's tread: chitin slats carried the way the belt goes (uScroll), a dim chevron of light on every other slat
export const TREAD_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uGlowC;
uniform float uGlowI, uScroll;
void main() {
  if (vWorld.y > uCut) discard;
  float s = (vUv.y - uScroll) * 4.0;
  float f = fract(s);
  float slat = smoothstep(0.0, 0.1, f) * smoothstep(1.0, 0.8, f);
  float side = smoothstep(0.0, 0.08, vUv.x) * smoothstep(1.0, 0.92, vUv.x);
  float n = cNoise(vec2(vUv.x * 13.0, floor(s) * 3.7));
  vec3 base = mix(vec3(0.02, 0.024, 0.022), vec3(0.075, 0.09, 0.08) * (0.8 + 0.4 * n), slat) * mix(0.45, 1.0, side);
  vec3 light = worldLight(vec3(0.0, 1.0, 0.0), uLL);
  vec3 V = normalize(cameraPosition - vWorld);
  float spec = pow(max(0.0, dot(vec3(0.0, 1.0, 0.0), normalize(normalize(vec3(0.3, 1.0, 0.25)) + V))), 30.0) * slat;
  float cx = abs(vUv.x - 0.5);
  float ch = fract(vUv.y - uScroll);
  float chev = (1.0 - smoothstep(0.012, 0.03, abs(ch - 0.62 + cx * 0.9))) * (1.0 - smoothstep(0.17, 0.19, cx));
  vec3 col = tone(base * light + spec * (light * 0.8 + 0.02)) + uGlowC * chev * uGlowI;
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// a drawing of light: memory panes (a cell of the picture atlas), the dais's glyph rings
export const TEX_FRAG = /* glsl */`${FRAG_IN}
uniform sampler2D uTex;
uniform vec4 uCell;
uniform vec3 uColor;
uniform float uI, uPane;
void main() {
  if (vWorld.y > uCut) discard;
  float a = texture(uTex, uCell.xy + vUv * uCell.zw).a;
  float edge = uPane * smoothstep(0.0, 0.12, vUv.x) * smoothstep(1.0, 0.88, vUv.x) * smoothstep(0.0, 0.12, vUv.y) * smoothstep(1.0, 0.88, vUv.y);
  float k = (a * 0.95 + 0.16 * edge) * uI * (1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92);
  fragColor = vec4(uColor * k, 1.0);
}`;
// soft points of light (the memory cloud, the vine's drops, the far beacons): colour and size per point; never smaller
// than uMinPx pixels
export const PTS_VERT = /* glsl */`
in vec3 color;
in float size;
uniform float uSize, uPx, uMinPx;
out vec3 vC;
out vec3 vWorld;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vWorld = w.xyz;
  vec4 mv = viewMatrix * w;
  vC = color;
  gl_PointSize = max(uMinPx, uSize * size * uPx / max(0.1, -mv.z));
  gl_Position = projectionMatrix * mv;
}`;
export const PTS_FRAG = /* glsl */`
precision highp float;
in vec3 vC;
in vec3 vWorld;
out vec4 fragColor;
uniform float uFogNear, uFogFar, uHaze, uCut, uI;
uniform vec3 uColor;
float fogAmt(float d) { return max((1.0 - exp(-d * uHaze)) * 0.88, smoothstep(uFogNear, uFogFar, d)); }
void main() {
  if (vWorld.y > uCut) discard;
  float r = length(gl_PointCoord - 0.5) * 2.0;
  float k = pow(clamp(1.0 - r, 0.0, 1.0), 1.5) * uI * (1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92);
  fragColor = vec4(uColor * vC * k, 1.0);
}`;
// FLUID_FRAG (CLIENT 2.4): fluid in glass. uMode 0 a vessel (nothing above uLevel, a meniscus catching the light, the
// lighter fraction floating up as uSep rises), 1 a tube's two bands (red outside, gold inside as uSep rises: aR across
// the section), 2 a cloudy swirl (sacs, fruits, the gut); flow noise and bubbles travelling with uFlow; deeper where it is
// seen through more of itself; a thin glass rim of its own, so a vessel's contents or a ring is one draw
export const FLUID_FRAG = /* glsl */`${FRAG_IN}
${FRAG_T}
${GL_BIO}
${GL_ENV}
${GL_LAMPS}
uniform vec3 uLL, uC0, uC1, uC2;
uniform float uLevel, uSep, uFlow, uBub, uI, uMode, uSeed, uAlpha;
void main() {
  if (vWorld.y > uCut) discard;
  float T = 0.0, R = 0.0;
#if defined(USE_T) || defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(SKIN) || defined(GROW)
  T = vT;
#endif
#ifdef USE_R
  R = vR;
#endif
  if (uMode < 0.5 && T > uLevel + 0.012) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0), V = normalize(cameraPosition - vWorld);
  float nv = abs(dot(N, V)), fres = pow(1.0 - nv, 2.4);
  float a = atan(vObj.z, vObj.x);
  float s;
  if (uMode < 0.5) s = smoothstep(uLevel - 0.3 * uSep - 0.06, uLevel - 0.3 * uSep + 0.06, T);
  else if (uMode < 1.5) s = 1.0 - smoothstep(-0.2, 0.2, R * (0.15 + 1.6 * uSep));
  else s = cNoise(vec2(a * 2.0 + uSeed, T * 5.0 - uTime * uFlow)) * uSep;
  vec3 c = mix(uC0, uC1, s);
  float sw = cNoise(vec2(T * 22.0 - uTime * uFlow * 22.0, a * 3.0 + uSeed)) * 0.65 + cNoise(vec2(T * 61.0 - uTime * uFlow * 61.0, a * 7.0 - uSeed)) * 0.35;
  c *= 0.76 + 0.48 * sw;
  vec2 q = uMode > 0.5 && uMode < 1.5 ? vec2(T * 230.0 - uTime * uFlow * 230.0, R * 2.2 + uSeed) : vec2(T * 64.0 - uTime * (uMode < 0.5 ? 0.9 : uFlow * 64.0), a * 4.0 + uSeed);
  float bub = step(1.0 - 0.07 * uBub, cHash(floor(q))) * smoothstep(0.45, 0.1, length(fract(q) - 0.5));
  c = mix(c, uC2, bub * 0.75);
  float men = uMode < 0.5 ? smoothstep(uLevel - 0.012, uLevel, T) : 0.0;
  c *= mix(1.2, 0.82, nv);
  vec3 glint = vec3(0.0);
  vec3 light = worldLight(N, uLL) + lampLight(vWorld, N, V, 1.0, glint);
  vec3 col = c * (0.22 + 0.78 * light) + vec3(0.55, 0.7, 0.62) * fres * (0.12 + light * 0.5) + men * 0.2 + glint;
  vec3 env = envSky(reflect(-V, N), 0.6, pow(uLL.x, 1.7) * uDaylight) * (0.04 + 0.96 * pow(1.0 - nv, 5.0));
  col += env;
  col = mix(col, tone(col), 0.5) + c * uI * 0.55;                       // (its own glow kept out of the grade)
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, clamp(uAlpha + fres * 0.3 + bub * 0.2 + dot(env, vec3(0.3, 0.5, 0.2)) * 0.5, 0.0, 0.97));
}`;
// VEIN_FRAG (CLIENT 2.4, 3.9): the glowing core of a cable or a conduit: a base glow (uI), soft beads riding along it (aT
// in metres) and one travelling front (the Heart's beat, a phrase, a relay's scream) at uFront metres, uFrontW wide, of
// strength uInner. A conduit's core (uTyped 1) takes its type's colour and beads from uTp/uTq by aK. The light rule is kept
// here whatever a caller asks: beads at most 0.4 m wide, passing a point at most twice a second, swelling at most 45 % of
// the base; the front a soft bead too - at most 0.4 m wide and of strength at most 1. Both strengths are watched glows
// (CLIENT 0.2 #2 watches uI, uGlowI and uInner: the front's is named uInner so the light-rule test sees it - CLIENT
// 2.4's uFrontI), so a caller moves them at most 0.2 a frame; the shader cannot, having no memory. Besides, a wave from a
// point (conduits.js wave): uWave its place and how far it has come, uWaveI its strength (moved like uInner), 0.6 m wide;
// the types that carry a beat carry it whole, the others half
export const VEIN_FRAG = /* glsl */`${FRAG_IN}
${FRAG_T}
uniform vec3 uColor;
uniform float uI, uSpeed, uSpacing, uWidth, uAmp, uFront, uFrontW, uInner, uTyped, uWaveI;
uniform vec4 uWave;
uniform vec4 uTp[12];
uniform vec4 uTq[12];
void main() {
  if (vWorld.y > uCut) discard;
  float T = 0.0, K = 0.0;
#if defined(USE_T) || defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(SKIN) || defined(GROW)
  T = vT; K = vK;
#endif
  vec3 col = uColor;
  float spd = uSpeed, sp = uSpacing, wd = uWidth, amp = uAmp, fi = uInner, wi = uWaveI;
  if (uTyped > 0.5) {
    int k = int(clamp(K + 0.5, 0.0, 11.0));
    col = uTp[k].rgb; spd = uTp[k].a; sp = uTq[k].x; wd = uTq[k].y; amp = uTq[k].z; fi *= uTq[k].w; wi *= 0.5 + 0.5 * uTq[k].w;
  }
  sp = max(sp, 0.05);
  wd = clamp(wd, 0.02, 0.4);
  amp = clamp(amp, 0.0, 0.45);
  spd = clamp(spd, -2.0 * sp, 2.0 * sp);
  fi = clamp(fi, 0.0, 1.0);
  float x = T - uTime * spd;
  float ph = x - sp * floor(x / sp);
  float d = min(ph, sp - ph) / (wd * 0.5);
  float bead = exp(-d * d);
  float f = (T - uFront) / clamp(uFrontW, 0.05, 0.4);
  float front = fi * exp(-f * f);
  if (wi > 0.0) { float w = (distance(vWorld, uWave.xyz) - uWave.w) / 0.6; front = max(front, min(wi, 1.0) * exp(-w * w)); }
  vec3 V = normalize(cameraPosition - vWorld);
  float core = pow(abs(dot(normalize(vN), V)), 0.6);
  float k = (uI * (0.55 + amp * bead) + front) * (0.35 + 0.65 * core);
  k *= 1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92;
  fragColor = vec4(col * k, 1.0);
}`;
// GLYPH_FRAG (CLIENT 2.4, CONTROLS 2.13, integration P-6): the glyph script round a band (glyphBand: u counts cells) or on
// single-glyph plaques. A composite token overlays its top, middle and bottom zone glyphs, each a distance field in the
// bio glyph layers (textures.js GLYPH_TEX); the numerals and the minus are drawn from the same table's numbers. A band
// reads its device's word (uWord, uWordN tokens, a gap between repeats) or, with none, a seeded run of composites; a
// plaque (an instanced quad) reads its token from its instance colour's red (token / 255) and its strength from green.
// A cell swells by at most uTw (<= 20 %) at its own phase, slower than half a hertz; a lock's clue is drawn with uTw 0
function glyphConsts() {
  const g = GLYPH_TEX, num = GLYPHS.num[5], ring = num.find((s) => s && s.ring).ring, dots = num.filter((s) => s && s.dot).map((s) => s.dot);
  const m = GLYPHS.minus[0], f = (v) => (Number.isInteger(v) ? v.toFixed(1) : String(v));
  return `const float GU = ${f(g.U)}, GMX = ${f(g.MX)}, GMY = ${f(g.MY)}, GSP = ${f(g.SPREAD)}, GHALF = ${f(g.STRIP)};
const int GL0 = ${g.L0};
const vec2 NUM_C = vec2(${f(ring[0])}, ${f(ring[1])});
const float NUM_R = ${f(ring[2])}, DOT_R = ${f(dots[0][2])};
const vec2 PENT[5] = vec2[5](${dots.map((d) => 'vec2(' + f(d[0]) + ', ' + f(d[1]) + ')').join(', ')});
const vec2 MINUS_A = vec2(${f(m[0][0])}, ${f(m[0][1])}), MINUS_B = vec2(${f(m[1][0])}, ${f(m[1][1])});
const float GZ1 = ${f(g.Z0[1])}, GZ2 = ${f(g.Z0[2])};`;
}
export const GLYPH_FRAG = /* glsl */`${FRAG_IN}
${GL_BIO}
in float vIC;
uniform vec3 uColor;
uniform float uI, uScroll, uCells, uTw, uSeed, uWordN;
uniform vec4 uWord[6];
${glyphConsts()}
float pick4(vec4 v, int i) { return dot(v, vec4(equal(ivec4(i), ivec4(0, 1, 2, 3)))); }
// one zone glyph's field (slot 0..17) at a point of the grid, from its half of its layer; dgx, dgy the grid's screen derivatives
float zoneField(int slot, float z0, vec2 g, vec2 dgx, vec2 dgy) {
  float yl = GMY + (g.y - z0) * GU, xl = GMX + g.x * GU;
  if (yl < 0.0 || yl > GHALF || xl < 0.0 || xl > 32.0) return 0.0;
  int layer = GL0 + slot / 8, hb = (slot / 4) % 2;                   // (the layer's top or bottom half)
  vec2 uv = vec2(xl / 32.0, (float(hb) * GHALF + clamp(yl, 0.5, GHALF - 0.5)) / 32.0);
  return pick4(textureGrad(uBio, vec3(uv, float(layer)), dgx * GU / 32.0, dgy * GU / 32.0), slot % 4);
}
float sdSeg(vec2 p, vec2 a, vec2 b) { vec2 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); return length(pa - ba * h); }
float distField(float d) { return clamp(1.0 - d * GU / GSP, 0.0, 1.0); }
float tokenField(int tok, vec2 g, vec2 dgx, vec2 dgy) {
  if (tok >= 0 && tok < 216) {
    return max(zoneField(tok / 36, 0.0, g, dgx, dgy), max(zoneField(6 + (tok / 6) % 6, GZ1, g, dgx, dgy), zoneField(12 + tok % 6, GZ2, g, dgx, dgy)));
  }
  if (tok >= 216 && tok < 222) {
    float d = abs(length(g - NUM_C) - NUM_R);
    for (int i = 0; i < 5; i++) if (i < tok - 216) d = min(d, max(0.0, length(g - PENT[i]) - DOT_R));
    return distField(d);
  }
  if (tok == 223) return distField(sdSeg(g, MINUS_A, MINUS_B));
  return 0.0;
}
float hash1(float n) { return fract(sin(n * 12.9898 + 4.1414) * 43758.5453); }
void main() {
  if (vWorld.y > uCut) discard;
  float cells = max(1.0, floor(uCells + 0.5));
  float u = vUv.x + uScroll;
  float cell = floor(u), cu = u - cell;
  float ci = cell - cells * floor(cell / cells);
  int tok;
  if (vIC > 0.5) tok = int(vCol.r * 255.0 + 0.5);
  else if (uWordN > 0.5) {
    int n = int(uWordN + 0.5), i = int(ci) % (n + 1);
    tok = i == n ? 222 : int(pick4(uWord[i / 4], i % 4) + 0.5);
  } else tok = int(floor(hash1(ci + uSeed * 7.31) * 216.0));
  float gy = -0.955 + (1.0 - vUv.y) * 5.909;
  vec2 g = vec2((cu * 32.0 - GMX) / GU, gy), gc = vec2((u * 32.0 - GMX) / GU, gy);
  vec2 dgx = dFdx(gc), dgy = dFdy(gc);
  float f = tokenField(tok, g, dgx, dgy);
  float aa = max(fwidth(f), 1e-3) * 0.7;
  float core = smoothstep(0.76 - aa, 0.76 + aa, f);
  float tw = 1.0 + clamp(uTw, 0.0, 0.2) * sin(uTime * 2.6 + hash1(ci * 3.7 + uSeed) * 6.2832);
  float k = uI * (core + f * f * f * 0.42) * tw;
  if (vIC > 0.5) k *= vCol.g;
  k *= 1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92;
  fragColor = vec4(uColor * k, 1.0);
}`;
// the crowd (CLIENT 4.2): every stand-in's 16 boxes in one instanced draw - iC0 above the split, iC1 below it (iP.x the
// split's height from the box's bottom), the head's front face darkened by a face layer (iP.y, or -1), lit by the sky's
// and the hive's light where it stands (iP.zw) and the lamps, shaded 15 % from top to bottom, fogged, cut
export const CROWD_VERT = /* glsl */`
in vec3 iC0;
in vec3 iC1;
in vec4 iP;
out vec3 vC0;
out vec3 vC1;
out vec4 vP;
out vec3 vWorld;
out vec3 vN;
out vec3 vObj;
void main() {
  vec4 p = vec4(position, 1.0);
  vec3 n = normal;
  vObj = position;
#ifdef USE_INSTANCING
  p = instanceMatrix * p;
  n = mat3(instanceMatrix) * n;
#endif
  vC0 = iC0; vC1 = iC1; vP = iP;
  vec4 w = modelMatrix * p;
  vWorld = w.xyz;
  vN = normalize(mat3(modelMatrix) * n);
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
export const CROWD_FRAG = /* glsl */`
precision highp float;
in vec3 vC0;
in vec3 vC1;
in vec4 vP;
in vec3 vWorld;
in vec3 vN;
in vec3 vObj;
out vec4 fragColor;
${GL_COMMON}
${GL_BIO}
${GL_LAMPS}
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0), V = normalize(cameraPosition - vWorld);
  vec3 col = vObj.y + 0.5 < vP.x ? vC1 : vC0;
  if (vP.y > -0.5 && vObj.z < -0.49) {
    float a = texture(uBio, vec3(0.5 - vObj.x, 0.5 - vObj.y, 13.0 + clamp(floor(vP.y + 0.5), 0.0, 3.0))).a;
    col *= 1.0 - 0.75 * a;
  }
  col *= 0.85 + 0.15 * (vObj.y + 0.5);
  vec3 glint = vec3(0.0);
  vec3 light = worldLight(N, vec3(vP.z, vP.w, 1.0)) + lampLight(vWorld, N, V, 0.0, glint);
  col = mix(col * light, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;

// Before each draw: the per-device values of a shared material (the light where it stands, the glow, the face to leave
// open...) from the mesh's `userData.dv`, the material's defaults for whatever it leaves out
export function APPLY(renderer, scene, camera, geometry, material) {
  const u = material.uniforms, per = material.userData && material.userData.per;
  if (!u || !per) return;
  const d = this.userData.dv;
  for (const k in per) { const t = u[k]; if (t) t.value = d && d[k] !== undefined ? d[k] : per[k]; }
  material.uniformsNeedUpdate = true;
}

// ------------------------------------------------------------------------------------------------- palettes
// FLUIDS (CLIENT 2.4): [c0, c1, c2, I] - the heavy fraction, the light one, the bubbles, its own glow (as the shaders
// take colours: sRGB values written straight)
export const FLUIDS = Object.freeze({
  blood: [[0.42, 0.02, 0.05], [1.0, 0.8, 0.32], [1, 0.6, 0.55], 0.15], haem: [[0.3, 0.01, 0.03], [0.45, 0.03, 0.05], [0.9, 0.4, 0.4], 0.1],
  plasma: [[0.95, 0.72, 0.28], [1.0, 0.9, 0.55], [1, 1, 0.8], 0.3], ichor: [[0.45, 0.95, 0.7], [0.75, 1.0, 0.85], [1, 1, 1], 0.35],
  serum: [[0.06, 0.05, 0.04], [0.9, 0.55, 0.18], [1, 0.8, 0.4], 0.2], sap: [[1.0, 0.52, 0.1], [1.0, 0.74, 0.32], [1, 0.9, 0.6], 0.3],
  gel: [[0.3, 0.38, 0.28], [0.46, 0.52, 0.34], [0.7, 0.8, 0.6], 0.12], broth: [[0.55, 0.54, 0.5], [0.82, 0.58, 0.24], [0.9, 0.9, 0.8], 0.1],
  water: [[0.2, 0.42, 0.55], [0.45, 0.72, 0.85], [0.9, 1, 1], 0.08], slurry: [[0.3, 0.21, 0.11], [0.33, 0.58, 0.24], [0.8, 0.9, 0.5], 0.25],
  bloom: [[0.45, 0.05, 0.08], [0.2, 0.6, 0.3], [1, 1, 0.9], 0.25], silk: [[1.0, 0.58, 0.58], [1.0, 0.84, 0.48], [1, 1, 0.9], 0.35],
  lumen: [[0.36, 1.0, 0.54], [0.7, 1.0, 0.8], [1, 1, 1], 0.6],
});
// the conduits' cores (CLIENT 3.9), in the order their aK names them: [core colour, bead speed m/s, spacing m, width m,
// contrast, front strength (times uInner)] - the types without beads have contrast 0; the shader keeps the light rule
// over any of these
export const CONDUITS = Object.freeze({
  haem: ['#c0102a', 0.6, 3.0, 0.5, 0.35, 1], plasma: ['#ffc860', 0.5, 2.6, 0.4, 0.3, 0], ichor: ['#9effc8', 0.3, 2.2, 0.3, 0.3, 0],
  sap: ['#ff9a1e', 0.8, 1.6, 0.6, 0.4, 1], heat: ['#ff5a1a', 0, 2.0, 0.4, 0.15, 1], water: ['#5ac8ff', 0.4, 2.4, 0.4, 0.25, 0],
  nerve: ['#e8f4ff', 0, 2.0, 0.3, 0, 1], optic: ['#c8ffd8', 3, 8.0, 0.3, 0.3, 0], trachea: ['#000000', 0, 2.0, 0.3, 0, 0],
  speak: ['#b69cff', 0.5, 3.0, 0.4, 0.3, 1], power: ['#b8ff5a', 0.4, 4.0, 0.3, 0.2, 0], shaft: ['#000000', 0, 2.0, 0.3, 0, 0],
});
export const CONDUIT_TYPES = Object.freeze(Object.keys(CONDUITS));
// CLIENT 2.2's lit materials: [uPat, base (its palette ramp named), uRib, uGloss, uLayer (bio layer), uTexS, uTexK, uBump,
// uWrap, uIri]. All are drawn two-sided, so every lit material is one program (the table's one-sided three show nothing
// more from behind: their parts are closed)
export const LIT = Object.freeze({
  chitin: [0, [0.06, 0.07, 0.065], 9, 1.0, 0, 2.0, 0.35, 0.6, 0, 0.12],          // CHITIN[2]
  bone: [1, [0.8, 0.76, 0.66], 20, 0.32, 1, 3.0, 0.5, 0.5, 0.15, 0],             // HBONE[3] (a polished sheen: uGloss 0.32)
  flesh: [2, [0.38, 0.12, 0.17], 6, 0.8, 2, 1.5, 0.4, 0.35, 0.5, 0],            // FLESH[6] (glistening: uGloss 0.8)
  metal: [3, [0.085, 0.095, 0.1], 4, 0.6, 18, 2.0, 0.3, 0.4, 0, 0.04],          // CHITIN[1], cooled
  sinew: [4, [0.27, 0.29, 0.25], 7, 1.2, 5, 4.0, 0.4, 0.5, 0.2, 0.05],          // CHITIN[5]
  throat: [5, [0.32, 0.1, 0.13], 1, 0.6, 2, 1.5, 0.25, 0.2, 0.4, 0],            // FLESH[5]
  resin: [6, [0.5, 0.3, 0.09], 9, 0.7, 3, 2.0, 0.4, 0.3, 0.3, 0],               // AMBER[3]
  cart: [7, [0.62, 0.66, 0.68], 6, 0.45, 6, 2.5, 0.5, 0.3, 0.4, 0],             // HBONE[5], cooled
});
// WP-10b: each lit material's surface as the hall's light finds it (uSurf): [F0 - how much of the hall it mirrors seen
// face on (it mirrors all of it at grazing), rough - 0 a mirror .. 1 a blur (also how much it mirrors), crease - how
// dark its crevices and creases go, through - light passing through it from behind (cartilage, flesh)]
export const SURF = Object.freeze({
  chitin: [0.1, 0.15, 0.8, 0], bone: [0.02, 0.72, 0.9, 0.06], flesh: [0.03, 0.2, 1.0, 0.3], metal: [0.38, 0.28, 0.6, 0],
  sinew: [0.04, 0.24, 0.7, 0.1], throat: [0.03, 0.3, 0.8, 0.2], resin: [0.05, 0.12, 0.5, 0.3], cart: [0.035, 0.32, 0.6, 0.45],
});

// ------------------------------------------------------------------------------------------------- the shared uniforms
export const LAMPS = 6;
// the uniforms every device material shares (GL_COMMON's, uPx for the size of points, the bio texture array, the six
// lamps): devices.js writes them each frame from the terrain's own (the lamps through stepLamp)
export function makeUniforms() {
  const lamps = [], lampC = [];
  for (let i = 0; i < LAMPS; i++) { lamps.push(new THREE.Vector4(0, -1e4, 0, 0)); lampC.push(rawCol(0.75, 1, 0.82)); }
  return { uTime: { value: 0 }, uDaylight: { value: 1 }, uMinLight: { value: 0.05 }, uFogNear: { value: 60 }, uFogFar: { value: 110 },
    uHaze: { value: 0.002 }, uCut: { value: 9999 }, uAmbColor: { value: rawCol(0.5, 0.55, 0.62) }, uSunColor: { value: rawCol(0.6, 0.57, 0.52) },
    uSunDir: { value: new THREE.Vector3(0.3, 0.9, 0.2).normalize() }, uFogColor: { value: rawCol(0.6, 0.7, 0.8) }, uPx: { value: 500 },
    uBio: { value: null }, uLamps: { value: lamps, ids: new Array(LAMPS).fill(null) }, uLampC: { value: lampC }, uTone: { value: 0.4 }, uSheen: { value: 1 } };
}
// one frame of lamp slot i toward the Vigil `id` at (x, y, z) shining `want` (0..1) in colour col (a THREE.Color or
// null): a lamp is a watched glow, so its strength moves at most 0.2 a frame; a slot changing lamps fades out where it
// was before it moves to the new one and fades in. Nothing is made. Fail-soft (CLIENT 0.2 #5): every lit surface reads
// these six values, so nothing a tile sends may break them - a strength that is not a number in 0..1 counts as 0
// (NaN, infinities, strings, undefined), a lamp with no finite place fades its slot out as if emptied, a colour that is
// not a finite THREE.Color is ignored, and a slot holding a bad value (from anywhere) is set back to dark.
export function stepLamp(U, i, id, x, y, z, want, col = null) {
  const L = U && U.uLamps, v = L && L.value ? L.value[i] : null;
  if (!v || !v.isVector4) return;
  if (!Number.isFinite(v.w) || !Number.isFinite(v.x) || !Number.isFinite(v.y) || !Number.isFinite(v.z)) v.set(0, -1e4, 0, 0);
  if (id === undefined || !Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) id = null;
  if (L.ids[i] !== id) {
    if (v.w > 0) { v.w = toward(v.w, 0, 0.2); return; }
    L.ids[i] = id;
  }
  if (id === null) { v.w = toward(v.w, 0, 0.2); return; }
  v.x = x; v.y = y; v.z = z; v.w = toward(v.w, c01(want), 0.2);
  const c = U.uLampC && U.uLampC.value ? U.uLampC.value[i] : null;
  if (c && col && col.isColor && Number.isFinite(col.r) && Number.isFinite(col.g) && Number.isFinite(col.b)) c.copy(col);
}

// the hall's grade and the cheap level (the shared U.uTone and U.uSheen) change every lit surface at once, so the hub moves
// them only through these (CLIENT 0.2 #2: a large lit surface never changes faster than the pulse rule): at most
// SURF_STEP a frame toward want (0..1; junk counts as the default - 0.4 for the grade, 1 for the full surface), a whole
// change spread over 20 frames - never a switch, whether a hall's grade is eased outdoors or a frame-time governor picks
// the cheap level; a value poisoned from outside is set back to the default. Nothing is made.
export const SURF_STEP = 0.05;
function stepShared(U, key, want, d) {
  const u = U && U[key];
  if (!u || typeof u !== 'object') return;
  if (typeof u.value !== 'number' || !Number.isFinite(u.value)) u.value = d;
  u.value = toward(clamp01(u.value), c01(want, d), SURF_STEP);
}
const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
export function stepTone(U, want) { stepShared(U, 'uTone', want, 0.4); }
export function stepSheen(U, want) { stepShared(U, 'uSheen', want, 1); }

// ------------------------------------------------------------------------------------------------- the materials
// how each material was made, so a variant (mv) is made the same way with its defines - never a clone, which would
// copy the shared uniforms and leave them behind when the hub writes them
const RECIPE = new WeakMap();
// a material of one of the shaders: the shared uniforms, the fixed ones (o.fixed) and the per-device ones with their
// defaults (per: APPLY writes each mesh's own over them before it is drawn); o: vert (VERT2), defines, transparent,
// depthWrite, blending, side, family (which variants it has)
export function shaderMaterial(U, frag, per, o = {}) {
  const uniforms = Object.assign({}, U, o.fixed || {});
  for (const k in per) uniforms[k] = { value: per[k] };
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: o.vert || VERT2, fragmentShader: frag, uniforms,
    defines: Object.assign({}, o.defines || {}), transparent: !!o.transparent, depthWrite: o.depthWrite !== undefined ? o.depthWrite : !o.transparent,
    blending: o.blending || THREE.NormalBlending, side: o.side !== undefined ? o.side : THREE.FrontSide });
  // (a part without aP is no pad: three hands a program the default of an attribute its geometry lacks - set when the
  // geometry is first drawn with it, so a value left by another program's default, 0 or 1, may stand in its place later:
  // a pad's aP is over 2, never one of those)
  if (m.defaultAttributeValues) m.defaultAttributeValues.aP = [0];
  m.userData.per = per;
  RECIPE.set(m, { U, frag, per, o });
  return m;
}
// the variants each family has (CLIENT 2.3, 2.7), and the per-device values each define brings with its defaults
export const VARIANTS = Object.freeze({ lit: ['BATCH', 'BREATHE', 'PERI', 'SKIN', 'SWAY', 'GROW'], glow: ['BATCH', 'SWAY'], memb: ['BREATHE'], fluid: ['PERI'] });
function variantPer(def) {
  if (def === 'BREATHE') return { uPh: 0, uAmp: 0.02, uK: 0 };
  if (def === 'PERI') return { uBT: 0.5, uBT2: -1, uBA: 0.03, uBW: 0.08 };
  if (def === 'SWAY') return { uPh: 0, uSw: 0.03 };
  if (def === 'GROW') return { uGrow: 1 };
  if (def === 'SKIN') { const b = []; for (let i = 0; i < 24; i++) b.push(new THREE.Matrix4()); return { uBones: b }; }
  return {};
}
// a material's variant under one define (or several joined by '+'): made once and kept in m under '<name>+<defines>'
// (so devices.js disposes it with the rest); a define the family has not got gives the material itself
export function materialVariant(m, name, defs) {
  const base = m[name];
  if (!base || !defs) return base;
  const r = RECIPE.get(base), fam = r && r.o.family, list = String(defs).split('+').filter((d) => fam && VARIANTS[fam] && VARIANTS[fam].includes(d)).sort();
  if (!list.length) return base;
  const key = name + '+' + list.join('+');
  if (m[key]) return m[key];
  const per = Object.assign({}, r.per), defines = Object.assign({}, r.o.defines || {});
  for (const d of list) { Object.assign(per, variantPer(d)); defines[d] = ''; }
  const v = shaderMaterial(r.U, r.frag, per, Object.assign({}, r.o, { defines }));
  v.userData.variantOf = name;
  m[key] = v;
  return v;
}

// every device material by name (U: makeUniforms; tex: deviceTextures); m.mv(name, 'BREATHE') gives a variant
export function makeMaterials(U, tex) {
  const m = {};
  if (tex && tex.bio) { if (!U.uBio) U.uBio = { value: null }; U.uBio.value = tex.bio; }
  const mk = (frag, per, o = {}) => shaderMaterial(U, frag, per, o);
  const ll = () => new THREE.Vector3(1, 0, 1);
  for (const name in LIT) {
    const [pat, base, rib, gloss, layer, texS, texK, bump, wrap, iri] = LIT[name];
    m[name] = mk(LIT_FRAG, { uLL: ll(), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0, uFloorY: -1e4 }, { family: 'lit', side: THREE.DoubleSide, fixed: {
      uBase: { value: rawCol(...base) }, uPat: { value: pat }, uRib: { value: rib }, uGloss: { value: gloss }, uLayer: { value: layer },
      uTexS: { value: texS }, uTexK: { value: texK }, uBump: { value: bump }, uWrap: { value: wrap }, uIri: { value: iri },
      uSurf: { value: new THREE.Vector4(...(SURF[name] || [0.04, 0.4, 0.7, 0])) } } });
  }
  const add = { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false };
  const glow = (soft) => mk(GLOW_FRAG, { uColor: hexCol(HIVE_GLOW), uI: 0 },
    Object.assign({ family: 'glow', fixed: { uSoft: { value: soft } }, side: THREE.DoubleSide, defines: { USE_T: '' } }, add));
  m.glow = glow(0); m.glowSoft = glow(1); m.corona = glow(2); m.filament = glow(3); m.haze = glow(4);
  const glassPer = () => ({ uLL: ll(), uTint: rawCol(0.05, 0.15, 0.1), uAlpha: 0.2, uMistC: rawCol(1, 0.6, 0.2), uMist: 0, uEtch: 0 });
  m.glassB = mk(GLASS_FRAG, glassPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.DoubleSide });
  m.glassF = mk(GLASS_FRAG, glassPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.DoubleSide });
  const membPer = () => ({ uLL: ll(), uTint: rawCol(0.5, 0.5, 0.45), uAlpha: 0.6, uVeinC: rawCol(0.5, 0.1, 0.1), uVein: 0.5, uInnerC: rawCol(1, 1, 1), uInner: 0, uSeed: 0 });
  m.membB = mk(MEMB_FRAG, membPer(), { family: 'memb', fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.DoubleSide });
  m.membF = mk(MEMB_FRAG, membPer(), { family: 'memb', fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.DoubleSide });
  m.gland = mk(GLAND_FRAG, { uFlow: 0, uI: 1 }, { transparent: true });
  const resinPer = () => ({ uLL: ll(), uFace: new THREE.Vector4(0, 0, 0, 0), uHole: new THREE.Vector3(0.12, 0.16, 0.12), uGrow: 0, uSeed: 0, uI: 1,
    uVeinC: rawCol(0.8, 1, 0.85) });
  m.resinB = mk(RESIN_FRAG, resinPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.DoubleSide });
  m.resinF = mk(RESIN_FRAG, resinPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.DoubleSide });
  m.cryst = mk(CRYST_FRAG, { uLL: ll(), uColor: rawCol(1, 1, 1), uI: 0.6 });
  m.tread = mk(TREAD_FRAG, { uLL: ll(), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0, uScroll: 0 }, { side: THREE.FrontSide });
  m.tex = mk(TEX_FRAG, { uTex: tex && tex.panes, uCell: new THREE.Vector4(0, 0, 1, 1), uColor: hexCol(HIVE_GLOW), uI: 0, uPane: 0 },
    Object.assign({ side: THREE.DoubleSide }, add));
  m.pts = mk(PTS_FRAG, { uColor: rawCol(1, 1, 1), uI: 0, uSize: 0.05 }, Object.assign({ vert: PTS_VERT, fixed: { uMinPx: { value: 1 } } }, add));
  m.imp = mk(PTS_FRAG, { uColor: rawCol(1, 1, 1), uI: 1, uSize: 1 }, Object.assign({ vert: PTS_VERT, fixed: { uMinPx: { value: 1.5 } } }, add));
  const fl = FLUIDS.blood;
  m.fluid = mk(FLUID_FRAG, { uLL: ll(), uC0: rawCol(...fl[0]), uC1: rawCol(...fl[1]), uC2: rawCol(...fl[2]), uLevel: 1, uSep: 0, uFlow: 0.2, uBub: 0.5,
    uI: 0, uMode: 0, uSeed: 0, uAlpha: 0.78 }, { family: 'fluid', transparent: true, depthWrite: false, side: THREE.DoubleSide, defines: { USE_T: '', USE_R: '' } });
  const tp = [], tq = [];
  for (const k of CONDUIT_TYPES) { const c = CONDUITS[k], col = hexCol(c[0]); tp.push(new THREE.Vector4(col.r, col.g, col.b, c[1])); tq.push(new THREE.Vector4(c[2], c[3], c[4], c[5])); }
  m.vein = mk(VEIN_FRAG, { uColor: hexCol(HIVE_GLOW), uI: 0, uSpeed: 0.5, uSpacing: 2.5, uWidth: 0.3, uAmp: 0.3, uFront: -1e3, uFrontW: 0.4, uInner: 0, uTyped: 0,
    uWave: new THREE.Vector4(0, 0, 0, -1e3), uWaveI: 0 }, Object.assign({ fixed: { uTp: { value: tp }, uTq: { value: tq } }, side: THREE.DoubleSide, defines: { USE_T: '' } }, add));
  const word = [];
  for (let i = 0; i < 6; i++) word.push(new THREE.Vector4());
  m.glyph = mk(GLYPH_FRAG, { uColor: hexCol(HIVE_GLOW), uI: 0, uScroll: 0, uCells: 24, uTw: 0.15, uSeed: 0, uWordN: 0, uWord: word },
    Object.assign({ side: THREE.DoubleSide }, add));
  m.crowd = mk(CROWD_FRAG, {}, { vert: CROWD_VERT, side: THREE.FrontSide });
  Object.defineProperty(m, 'mv', { value: (name, defs) => materialVariant(m, name, defs), enumerable: false });
  return m;
}
// a device's glyph word for a band (uWord, uWordN): up to 24 tokens of panel_math's glyph script, written into the
// device's own vectors (dv.uWord: six Vector4s it owns) - the panel and the band read the same word
export function setWord(dv, tokens) {
  const n = Math.min(24, Array.isArray(tokens) ? tokens.length : 0);
  if (!dv.uWord) { dv.uWord = []; for (let i = 0; i < 6; i++) dv.uWord.push(new THREE.Vector4()); }
  for (let i = 0; i < 24; i++) dv.uWord[i >> 2].setComponent(i & 3, i < n ? tokens[i] | 0 : 0);
  dv.uWordN = n;
  return dv;
}

// ------------------------------------------------------------------------------------------------- the programs (CLIENT 2.7)
// Every program the device materials make, as each is drawn: [material (a variant as 'name+DEFINE'), how: 'mesh',
// 'inst' (instanced), 'instc' (instanced with a colour each), 'batch' (instanced with the batch columns), 'points',
// 'crowd']. The materials of one family share a program (all lit materials one, glow, soft glow, corona, filaments and
// haze one, both passes of glass, membrane and resin one each), so this is the whole budget: 31 programs, at most 32.
export const PROGRAM_FORMS = Object.freeze([
  ['chitin', 'mesh'], ['chitin', 'inst'], ['chitin+BATCH', 'batch'], ['flesh+BREATHE', 'mesh'], ['flesh+PERI', 'mesh'], ['bone+SKIN', 'mesh'], ['bone+GROW', 'mesh'],
  ['sinew+SWAY', 'mesh'], ['glow', 'mesh'], ['glow', 'inst'], ['glow', 'instc'], ['glow+BATCH', 'batch'], ['filament+SWAY', 'mesh'],
  ['glassF', 'mesh'], ['membF', 'mesh'], ['membF', 'instc'], ['membF+BREATHE', 'mesh'],
  ['fluid', 'mesh'], ['fluid', 'inst'], ['fluid+PERI', 'mesh'], ['vein', 'mesh'], ['glyph', 'mesh'], ['glyph', 'instc'],
  ['cryst', 'mesh'], ['cryst', 'instc'], ['tread', 'mesh'], ['tex', 'mesh'], ['pts', 'points'], ['crowd', 'crowd'], ['resinF', 'mesh'], ['gland', 'mesh'],
]);
// a hidden scene holding one tiny object per program form (carrying every attribute its program reads), for
// renderer.compileAsync(warmScene(S.m).scene, camera) at the hub's start: the programs compile in the background before
// any device needs them. o.all also adds every other material and variant (to prove they share those programs).
export function warmScene(m, o = {}) {
  const scene = new THREE.Scene(), made = [];
  const tri = () => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 0.01, 0, 0, 0, 0.01, 0], 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1], 2));
    for (const k of ['aT', 'aW', 'aR', 'aK', 'aP']) g.setAttribute(k, new THREE.Float32BufferAttribute([0, 0, 0], 1));
    g.setAttribute('color', new THREE.Float32BufferAttribute([1, 1, 1, 1, 1, 1, 1, 1, 1], 3));
    g.setAttribute('size', new THREE.Float32BufferAttribute([1, 1, 1], 1));
    return g;
  };
  const put = (matName, how) => {
    const mat = matName.includes('+') ? m.mv(matName.split('+')[0], matName.split('+').slice(1).join('+')) : m[matName];
    if (!mat) return;
    let obj;
    const g = tri();
    if (how === 'points') obj = new THREE.Points(g, mat);
    else if (how === 'mesh') obj = new THREE.Mesh(g, mat);
    else {
      if (how === 'batch') { g.setAttribute('iA', new THREE.InstancedBufferAttribute(new Float32Array(4), 4)); g.setAttribute('iC', new THREE.InstancedBufferAttribute(new Float32Array(3), 3)); }
      if (how === 'crowd') { for (const [k, n] of [['iC0', 3], ['iC1', 3], ['iP', 4]]) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(n), n)); }
      obj = new THREE.InstancedMesh(g, mat, 1);
      obj.setMatrixAt(0, new THREE.Matrix4());
      if (how === 'instc') obj.setColorAt(0, new THREE.Color(1, 1, 1));
    }
    obj.frustumCulled = false;
    obj.onBeforeRender = APPLY;
    obj.userData.dv = null;
    scene.add(obj);
    made.push([matName, how]);
  };
  for (const [name, how] of PROGRAM_FORMS) put(name, how);
  if (o.all) {
    for (const name of Object.keys(m)) if (!name.includes('+') && name !== 'crowd' && name !== 'pts' && name !== 'imp') put(name, 'mesh');
    put('imp', 'points');
    for (const fam in VARIANTS) for (const name of Object.keys(m)) {
      const r = RECIPE.get(m[name]);
      if (r && r.o.family === fam && !name.includes('+')) for (const d of VARIANTS[fam]) put(name + '+' + d, d === 'BATCH' ? 'batch' : 'mesh');
    }
  }
  return { scene, made };
}

// ------------------------------------------------------------------------------------------------- the bio texture array
// the bio layers (textures.js, painted once a page) as the one DataArrayTexture every lit device material samples:
// 32 x 32 RGBA layers, mipmapped, repeating, its values taken as written (no colour space), as the terrain's are
let BIO = null;
export function bioTexture() {
  const B = BIO || (BIO = bioLayers({ glyphs: GLYPHS }));
  const t = new THREE.DataArrayTexture(B.data, B.size, B.size, B.count);
  t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; t.generateMipmaps = true;
  t.colorSpace = THREE.NoColorSpace;
  t.userData.layers = B.index;
  t.needsUpdate = true;
  return t;
}
// a bio layer's index by name (bio_chitin 0 .. bio_noise 19)
export const bioLayer = (name) => { const B = BIO || (BIO = bioLayers({ glyphs: GLYPHS })); return B.index.has(name) ? B.index.get(name) : 0; };

// ------------------------------------------------------------------------------------------------- canvas pictures
const hasDoc = () => typeof document !== 'undefined' && !!document.createElement;
function canvasTex(w, h, draw) {
  if (!hasDoc()) return null;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext && c.getContext('2d');
  if (!g) return null;
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
// what a memory loom draws out of her, one 64-pixel cell each (white strokes: the material tints them)
// (its cells in the order of PANES, anchors.js)
function paneAtlas() {
  return canvasTex(512, 64, (g) => {
    g.strokeStyle = '#fff'; g.fillStyle = '#fff'; g.lineCap = 'round'; g.lineJoin = 'round';
    const cell = (i, fn) => { g.save(); g.translate(i * 64, 0); g.beginPath(); fn(); g.restore(); };
    cell(0, () => {                                           // a town's roofs
      g.lineWidth = 3;
      for (const [x, w, h] of [[6, 16, 14], [20, 20, 20], [38, 18, 12], [48, 12, 18]]) {
        g.moveTo(x, 52); g.lineTo(x, 52 - h); g.lineTo(x + w / 2, 52 - h - 9); g.lineTo(x + w, 52 - h); g.lineTo(x + w, 52);
      }
      g.moveTo(4, 52); g.lineTo(60, 52); g.stroke();
      g.fillRect(27, 40, 5, 6); g.fillRect(42, 44, 4, 5);
    });
    cell(1, () => {                                           // a face
      g.lineWidth = 3; g.ellipse(32, 31, 15, 19, 0, 0, TAU); g.stroke();
      g.beginPath(); g.arc(26, 28, 2.4, 0, TAU); g.arc(38, 28, 2.4, 0, TAU); g.fill();
      g.beginPath(); g.lineWidth = 2.5; g.moveTo(26, 40); g.quadraticCurveTo(32, 43, 38, 40); g.stroke();
      g.beginPath(); g.moveTo(17, 22); g.quadraticCurveTo(32, 5, 47, 22); g.stroke();
    });
    cell(2, () => {                                           // a road running away to the hills
      g.lineWidth = 3; g.moveTo(14, 60); g.lineTo(30, 22); g.moveTo(50, 60); g.lineTo(34, 22); g.stroke();
      g.beginPath(); g.lineWidth = 2; for (let y = 54; y > 26; y -= 9) { g.moveTo(32, y); g.lineTo(32, y - 4); } g.stroke();
      g.beginPath(); g.lineWidth = 2.5; g.moveTo(2, 24); g.quadraticCurveTo(16, 10, 30, 22); g.quadraticCurveTo(46, 8, 62, 22); g.stroke();
    });
    cell(3, () => {                                           // a folded map with a route
      g.lineWidth = 3; g.moveTo(6, 14); g.lineTo(22, 8); g.lineTo(42, 14); g.lineTo(58, 8); g.lineTo(58, 52); g.lineTo(42, 58);
      g.lineTo(22, 52); g.lineTo(6, 58); g.closePath(); g.moveTo(22, 8); g.lineTo(22, 52); g.moveTo(42, 14); g.lineTo(42, 58); g.stroke();
      g.beginPath(); g.lineWidth = 2; g.setLineDash([3, 4]); g.moveTo(12, 46); g.quadraticCurveTo(28, 20, 50, 30); g.stroke(); g.setLineDash([]);
      g.beginPath(); g.arc(50, 30, 3, 0, TAU); g.fill();
    });
    cell(4, () => {                                           // a house: home
      g.lineWidth = 3; g.moveTo(12, 56); g.lineTo(12, 30); g.lineTo(32, 12); g.lineTo(52, 30); g.lineTo(52, 56); g.closePath(); g.stroke();
      g.beginPath(); g.rect(27, 40, 10, 16); g.rect(17, 34, 7, 7); g.rect(40, 34, 7, 7); g.stroke();
      g.beginPath(); g.moveTo(42, 20); g.lineTo(42, 12); g.lineTo(47, 12); g.lineTo(47, 25); g.stroke();
    });
    cell(5, () => {                                           // two faces side by side: kin, friends
      g.lineWidth = 2.5; g.ellipse(22, 30, 10, 13, 0, 0, TAU); g.moveTo(52, 32); g.ellipse(42, 32, 10, 13, 0, 0, TAU); g.stroke();
      g.beginPath(); for (const [x, y] of [[19, 28], [25, 28], [39, 30], [45, 30]]) { g.moveTo(x + 1.6, y); g.arc(x, y, 1.6, 0, TAU); } g.fill();
    });
    cell(6, () => {                                           // a river under hills
      g.lineWidth = 3; g.moveTo(2, 40); g.bezierCurveTo(16, 30, 26, 50, 40, 40); g.bezierCurveTo(50, 33, 56, 44, 62, 40);
      g.moveTo(2, 50); g.bezierCurveTo(16, 40, 26, 60, 40, 50); g.bezierCurveTo(50, 43, 56, 54, 62, 50); g.stroke();
      g.beginPath(); g.lineWidth = 2.5; g.moveTo(4, 26); g.lineTo(18, 12); g.lineTo(30, 24); g.lineTo(42, 10); g.lineTo(60, 26); g.stroke();
    });
    cell(7, () => {                                           // a blur: something she will not give up
      for (let k = 0; k < 4; k++) { g.beginPath(); g.globalAlpha = 0.25 + k * 0.12; g.lineWidth = 6 - k; g.arc(32, 32, 20 - k * 5, k, k + 4.2); g.stroke(); }
      g.globalAlpha = 1;
    });
  });
}
// the dais's glyphs: a run of the hive's own script (CONTROLS 2.13's strokes, panel_math.js GLYPHS; integration P-6),
// 24 composite glyphs (a seeded run) stroked white into a strip wrapped round its band - no letters, no human script
function glyphStrip() {
  return canvasTex(1024, 64, (g) => {
    const r = seeded(7731);
    g.strokeStyle = '#fff'; g.fillStyle = '#fff'; g.lineWidth = 3; g.lineCap = 'round'; g.lineJoin = 'round';
    const cw = 1024 / 24, sc = 9.2, ox = (cw - 4 * sc) / 2, oy = (64 - 4 * sc) / 2;
    for (let i = 0; i < 24; i++) {
      const x0 = i * cw + ox;
      for (const s of glyphStrokes(Math.floor(r() * 216))) {
        g.beginPath();
        if (Array.isArray(s)) { s.forEach((p, k) => (k ? g.lineTo(x0 + p[0] * sc, oy + p[1] * sc) : g.moveTo(x0 + p[0] * sc, oy + p[1] * sc))); g.stroke(); }
        else if (s.ring) { g.arc(x0 + s.ring[0] * sc, oy + s.ring[1] * sc, s.ring[2] * sc, 0, TAU); g.stroke(); }
        else if (s.dot) { g.arc(x0 + s.dot[0] * sc, oy + s.dot[1] * sc, s.dot[2] * sc, 0, TAU); g.fill(); }
      }
    }
    g.globalAlpha = 0.6; g.lineWidth = 2; g.beginPath(); g.moveTo(0, 4); g.lineTo(1024, 4); g.moveTo(0, 60); g.lineTo(1024, 60); g.stroke();
  });
}
// the pictures the materials draw: the memory panes and the dais's glyphs (canvas pictures: null without a page, as in
// Node - nothing depends on them), and the bio texture array every lit material samples (made in Node too)
export function deviceTextures() {
  const panes = paneAtlas(), glyphs = glyphStrip();
  if (glyphs) glyphs.wrapS = THREE.RepeatWrapping;
  return { panes, glyphs, bio: bioTexture() };
}

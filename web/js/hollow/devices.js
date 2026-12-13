// The Hollow's devices in the browser (docs/hollow.md "Device tiles"): every hive device near the camera, drawn from its
// anchor block's `hdev` tile - the living parts the block mesh cannot show: glass lids with drifting mist, the Lumen Gland
// with its swirling blood and growing gem, resin cocoons budding crystals, the loom's tendrils, the memory cloud, the
// chrysalis, the organ's pipes, the great wheel, the Maw's jaw, the bell, the vine, the skin vat, the niche and the dais -
// plus the treads of the hive's conveyor belts and the swallowing gullets. Occupants are the people whose snapshot
// `hold.at` is the anchor cell: cuffs, sleeves, masks, the cocoon's opening and the throat sac follow their joints (the
// hub calls update after the people are posed).
//
// Cheap by design: one set of materials for every device (ShaderMaterials whose per-device values - the light where the
// device stands, the hive's power, the glow colour - are written just before each draw: APPLY), the static parts of each
// kind built once and shared, LOD like display.js (built within 64 m, reduced beyond 48 m, hidden beyond 72 m, freed
// beyond 80 m after 3 s), the F6 cutaway honoured per fragment (the terrain's own uCut), each device updated in its own
// try/catch, everything disposed.
//
// Light rule (display.js's): nothing strobes. Pulses are swells of at most +/-22 % at 2 Hz or slower, a glow's strength
// moves at most 0.2 a frame, a failing hive dims with display_pose.js flickerAt - never a random brightness per frame.
//
// Where a device is: chunk payloads carry its tile (onChunk), a 'blocks' edit brings a new one or breaks it (_onBlock),
// live 'hdev_state' messages change it without a re-mesh (onState: the newer v wins, and the tile is written back into
// the chunk so a reload of the payload never undoes it).
import * as THREE from 'three';
import { clamp } from '../util.js';
import * as DP from '../display_pose.js';

const H = 128;                 // chunk height (world.js)
const BUILD_R = 64;            // visuals built within this many metres of the camera ...
const FREE_R = 80;             // ... and freed after 3 s beyond this
const LOD_FULL = 48;           // beyond: the static body and its main glow only (no attachments, tendrils, clouds)
const LOD_ANY = 72;            // beyond: nothing
const SOUND_R = 18;            // the nearest few devices within this distance sound
const SOUNDS = 3;
const PANEL_KIND = 'hdev';
const TAU = Math.PI * 2;
const UP = new THREE.Vector3(0, 1, 0);
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
const HIVE_GLOW = '#5dff8a';
// the colour of a gem growing in a gland (st.gk, an item key)
const GEM = { gem_ruby: '#ff2a3c', gem_sapphire: '#3a66ff', gem_emerald: '#22e070', gem_amethyst: '#a95cff', gem_topaz: '#ffad33',
  gem_quartz: '#f4f1ea', gem_diamond: '#cfeaff' };
// geode crystals budding on a cocoon (emerald, sapphire, ruby, diamond, amethyst)
const GEODE = ['#28d070', '#3d6dff', '#ff3348', '#d8f0ff', '#b061ff'];

const keyOf = (p) => Math.floor(p[0]) + ',' + Math.floor(p[1]) + ',' + Math.floor(p[2]);
const vOf = (t) => (t && Number.isFinite(Number(t.v)) ? Math.floor(Number(t.v)) : 0);
const num = (v, d = 0) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
const c01 = (v, d = 0) => clamp(num(v, d));
const HEX = /^#[0-9a-fA-F]{6}$/;
const NONE = [];
// a value moved toward its target by at most `max` (a glow never jumps)
const toward = (cur, want, max) => (Math.abs(want - cur) <= max ? want : cur + Math.sign(want - cur) * max);

// '#rrggbb' as written straight to the screen (these shaders draw sRGB values, like the terrain's)
function setHex(col, hex, fb = HIVE_GLOW) {
  const s = typeof hex === 'string' && HEX.test(hex) ? hex : fb;
  col.setRGB(parseInt(s.slice(1, 3), 16) / 255, parseInt(s.slice(3, 5), 16) / 255, parseInt(s.slice(5, 7), 16) / 255, THREE.LinearSRGBColorSpace);
  return col;
}
const rawCol = (r, g, b) => new THREE.Color().setRGB(r, g, b, THREE.LinearSRGBColorSpace);
const hexCol = (hex) => setHex(new THREE.Color(), hex);
// a small seeded random source (a device looks the same in every browser)
function seeded(seed) {
  let a = (seed | 0) ^ 0x9e3779b9;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function hashKey(s) { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return h >>> 0; }

// ------------------------------------------------------------------------------------------------- shaders
const GL_COMMON = /* glsl */`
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
// green lumen nodes, failing with its power (ll: sky 0..1, block light 0..1, power 0..1)
vec3 worldLight(vec3 N, vec3 ll) {
  float skyF = pow(ll.x, 1.7), blkF = pow(ll.y, 1.5);
  float ndl = max(0.0, dot(N, uSunDir));
  vec3 outdoor = uAmbColor * (0.7 + 0.3 * N.y) + uSunColor * ndl;
  vec3 hive = vec3(0.62, 0.95, 0.72) * (0.45 + 0.55 * ll.z);
  vec3 light = outdoor * skyF * uDaylight + hive * blkF * (1.0 - 0.45 * skyF * uDaylight);
  light += vec3(uMinLight) * (0.35 + 0.65 * ll.x);
  float direct = clamp(skyF * uDaylight * 1.2, 0.0, 1.0);
  return light * mix(0.78 + 0.22 * N.y, 1.0, direct * 0.85);
}`;
const VERT = /* glsl */`
out vec3 vWorld;
out vec3 vN;
out vec2 vUv;
out vec3 vObj;
out vec3 vCol;
void main() {
  vec4 p = vec4(position, 1.0);
  vec3 n = normal;
  vObj = position;
#ifdef USE_INSTANCING
  p = instanceMatrix * p;
  n = mat3(instanceMatrix) * n;
#endif
#ifdef USE_INSTANCING_COLOR
  vCol = instanceColor;
#else
  vCol = vec3(1.0);
#endif
  vec4 w = modelMatrix * p;
  vWorld = w.xyz;
  vN = normalize(mat3(modelMatrix) * n);
  vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
const FRAG_IN = /* glsl */`
precision highp float;
in vec3 vWorld;
in vec3 vN;
in vec2 vUv;
in vec3 vObj;
in vec3 vCol;
out vec4 fragColor;
${GL_COMMON}`;
// surfaces lit like the world: chitin (glossy black plates, a dim seam of light in each groove), bone, flesh, black metal,
// wet sinew (twisted strands), a throat (rings closing inward), amber resin
const LIT_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uBase, uLL, uGlowC;
uniform float uPat, uRib, uGloss, uGlowI;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  vec3 base = uBase * vCol;
  float n = cNoise(vWorld.xz * 9.0 + vWorld.y * 7.0) * 0.6 + cNoise(vec2(vWorld.z, vWorld.y) * 23.0 + 1.3) * 0.4;
  float t = fract(vUv.y * uRib);
  float plate = smoothstep(0.0, 0.2, t) * smoothstep(1.0, 0.8, t);     // 1 on a rib, 0 in the groove between
  float sh = 1.0, seam = 0.0, gloss = uGloss;
  if (uPat < 0.5) {                                                  // chitin
    sh = 0.5 + 0.5 * plate;
    base *= 0.8 + 0.4 * n;
    seam = (1.0 - smoothstep(0.0, 0.05, min(t, 1.0 - t))) * smoothstep(0.42, 0.62, n);
    gloss *= 0.35 + 0.65 * plate;
  } else if (uPat < 1.5) {                                           // bone: fine ribs, pores, yellowing in the grooves
    sh = 0.72 + 0.28 * plate;
    base = mix(base * vec3(0.86, 0.8, 0.62), base, plate);
    base *= 1.0 - 0.35 * smoothstep(0.72, 0.8, cNoise(vWorld.xz * 61.0 + vWorld.y * 47.0));
    base *= 0.9 + 0.2 * n;
  } else if (uPat < 2.5) {                                           // flesh: raised veins, wet
    float v1 = 1.0 - abs(cNoise(vec2(vWorld.x + vWorld.z, vWorld.y) * 6.0) * 2.0 - 1.0);
    float v2 = 1.0 - abs(cNoise(vec2(vWorld.z - vWorld.x, vWorld.y) * 11.0 + 5.0) * 2.0 - 1.0);
    float vein = pow(max(v1, v2 * 0.9), 7.0);
    base = mix(base * (0.8 + 0.3 * n), base * vec3(1.5, 0.6, 0.75), vein);
    sh = 0.85 + 0.15 * vein;
  } else if (uPat < 3.5) {                                           // black metal: plates and scratches
    vec2 g = fract(vUv * 5.0);
    float edge = min(min(g.x, 1.0 - g.x), min(g.y, 1.0 - g.y));
    sh = 0.75 + 0.25 * smoothstep(0.0, 0.06, edge);
    base *= 0.85 + 0.3 * n;
    seam = (1.0 - smoothstep(0.0, 0.025, edge)) * 0.35 * smoothstep(0.5, 0.7, n);
  } else if (uPat < 4.5) {                                           // sinew: twisted glistening strands
    float s = fract(vUv.y * uRib + vUv.x * 5.0);
    float strand = smoothstep(0.0, 0.25, s) * smoothstep(1.0, 0.7, s);
    sh = 0.55 + 0.45 * strand;
    base *= 0.85 + 0.3 * n;
  } else if (uPat < 5.5) {                                           // a throat: rings closing inward, dark at its heart
    float r = length(vUv - 0.5) * 2.0;
    float ring = 0.5 + 0.5 * sin(r * 30.0 + uTime * 1.4);
    sh = (0.35 + 0.65 * ring) * smoothstep(0.0, 0.85, r);
  } else {                                                           // amber resin: ribbed, glowing a little of itself
    sh = 0.7 + 0.3 * plate;
    base *= 0.85 + 0.3 * n;
  }
  vec3 light = worldLight(N, uLL);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 34.0) * gloss;
  float rim = pow(1.0 - max(0.0, dot(N, V)), 3.0) * gloss * 0.3;
  vec3 col = base * sh * light + (spec + rim) * (light * 0.9 + vec3(0.03, 0.04, 0.035));
  if (uPat > 5.5) col += base * 0.16 * (0.5 + 0.5 * uLL.z);
  col += uGlowC * (seam * uGlowI + pow(1.0 - max(0.0, dot(N, V)), 4.0) * 0.1 * pow(uLL.y, 1.5) * (0.3 + 0.7 * uLL.z));
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// light that adds itself (additive): flat, or a soft disc on a quad (uSoft)
const GLOW_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uColor;
uniform float uI, uSoft;
void main() {
  if (vWorld.y > uCut) discard;
  float k = uI;
  if (uSoft > 0.5) { float r = length(vUv - 0.5) * 2.0; k *= pow(clamp(1.0 - r, 0.0, 1.0), 1.7); }
  k *= 1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92;
  fragColor = vec4(uColor * vCol * k, 1.0);
}`;
// glass: lids, the bell, the vat - smoky, a fresnel sheen, a glint; mist drifting inside (world space: no seams)
const GLASS_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uTint, uMistC;
uniform float uAlpha, uMist, uSide;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.5);
  vec3 light = worldLight(N, uLL);
  vec2 q = vec2(vWorld.x * 2.4 + vWorld.y * 1.3 + uTime * 0.12, vWorld.z * 2.4 - vWorld.y * 0.9 - uTime * 0.08);
  float n = cNoise(q) * 0.55 + cNoise(q * 2.2 + 4.1) * 0.45;
  float mist = uMist * smoothstep(0.28, 0.78, n);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 60.0);
  vec3 col = uTint * (0.3 + light * 0.8) + vec3(0.55, 0.72, 0.64) * fres * (0.1 + light * 0.6) + spec * (0.12 + light);
  col = mix(col, uMistC * (0.55 + 0.45 * light), clamp(mist, 0.0, 1.0));
  float a = clamp(uAlpha + fres * 0.38 + mist * 0.55 + spec * 0.4, 0.0, 0.97) * (uSide < 0.5 ? 0.6 : 1.0);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// a membrane: translucent, veined, lit from within (the chrysalis, the gland's skin, the throat sac, pods, the husk)
const MEMB_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uTint, uVeinC, uInnerC;
uniform float uAlpha, uVein, uInner, uSide, uSeed;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.0);
  vec3 p = vObj * 3.0 + uSeed;
  float v1 = 1.0 - abs(cNoise(vec2(p.x + p.z, p.y) * 2.3) * 2.0 - 1.0);
  float v2 = 1.0 - abs(cNoise(vec2(p.z - p.x, p.y) * 4.1 + 7.0) * 2.0 - 1.0);
  float vein = pow(max(v1, v2 * 0.85), 9.0);
  float n = cNoise(vec2(p.x * 3.0 + p.y, p.z * 3.0 - p.y) + uSeed);
  vec3 light = worldLight(N, uLL);
  vec3 col = uTint * (light * 0.9 + 0.05) * (0.8 + 0.4 * n);
  col += uInnerC * uInner * (1.0 - fres * 0.75);
  col = mix(col, uVeinC * (0.35 + 0.65 * uVein) + uVeinC * light * 0.3, vein * 0.85);
  float a = clamp(uAlpha * (0.6 + 0.4 * fres) + vein * 0.2, 0.0, 0.98) * (uSide < 0.5 ? 0.7 : 1.0);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// the Lumen Gland's fluid: blood swirling, gold plasma separating upward (faster while it draws), glowing of itself
const GLAND_FRAG = /* glsl */`${FRAG_IN}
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
// amber resin round a cocoon's occupant: an opening for her face (uFace), mineral veins creeping with the growth
const RESIN_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uHole, uVeinC;
uniform vec4 uFace;
uniform float uGrow, uSide, uSeed, uI;
void main() {
  if (vWorld.y > uCut) discard;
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
  vec3 light = worldLight(N, uLL);
  vec3 amber = vec3(0.86, 0.5, 0.13) * (0.7 + 0.45 * n);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 50.0);
  vec3 col = amber * (light * 0.85 + 0.14 * uI) + spec * (0.1 + light * 0.8) + vec3(1.0, 0.75, 0.35) * fres * 0.12 * uI;
  col = mix(col, uVeinC * (0.5 + 0.5 * uI), vein * 0.8);
  col = mix(col, amber * 0.28 * (light + 0.1), lip * 0.7);
  float a = clamp(0.78 + fres * 0.2 + vein * 0.2 + lip * 0.2, 0.0, 0.98) * (uSide < 0.5 ? 0.75 : 1.0);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// crystals and gems: flat facets, lit, glowing a little of themselves
const CRYST_FRAG = /* glsl */`${FRAG_IN}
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
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// a belt's tread: chitin slats carried the way the belt goes (uScroll), a dim chevron of light on every other slat
const TREAD_FRAG = /* glsl */`${FRAG_IN}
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
  vec3 col = base * light + spec * (light * 0.8 + 0.02) + uGlowC * chev * uGlowI;
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// a drawing of light: memory panes (a cell of the picture atlas), the dais's glyph rings
const TEX_FRAG = /* glsl */`${FRAG_IN}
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
// soft points of light (the memory cloud, the vine's drops): colour and size per point
const PTS_VERT = /* glsl */`
in vec3 color;
in float size;
uniform float uSize, uPx;
out vec3 vC;
out vec3 vWorld;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vWorld = w.xyz;
  vec4 mv = viewMatrix * w;
  vC = color;
  gl_PointSize = max(1.0, uSize * size * uPx / max(0.1, -mv.z));
  gl_Position = projectionMatrix * mv;
}`;
const PTS_FRAG = /* glsl */`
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

// Before each draw: the per-device values of a shared material (the light where it stands, the glow, the face to leave
// open...) from the mesh's `userData.dv`, the material's defaults for whatever it leaves out
function APPLY(renderer, scene, camera, geometry, material) {
  const u = material.uniforms, per = material.userData && material.userData.per;
  if (!u || !per) return;
  const d = this.userData.dv;
  for (const k in per) { const t = u[k]; if (t) t.value = d && d[k] !== undefined ? d[k] : per[k]; }
  material.uniformsNeedUpdate = true;
}

// ------------------------------------------------------------------------------------------------- geometry kit (metres)
const V3 = (p) => new THREE.Vector3(p[0], p[1], p[2]);
function xf(g, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1]) {
  g.applyMatrix4(new THREE.Matrix4().compose(V3(pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(rot[0], rot[1], rot[2])), V3(scl)));
  return g;
}
// texture coordinates in metres (the rib patterns keep one pitch on every part)
function uvm(g, su, sv) {
  const a = g.attributes.uv;
  if (a) for (let i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * su, a.getY(i) * sv);
  return g;
}
function box(w, h, d, pos, rot) {
  const g = new THREE.BoxGeometry(w, h, d), a = g.attributes.uv;
  const sz = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];                 // +x -x +y -y +z -z
  for (let i = 0; i < a.count; i++) { const f = sz[Math.floor(i / 4)] || [1, 1]; a.setXY(i, a.getX(i) * f[0], a.getY(i) * f[1]); }
  return xf(g, pos, rot);
}
const cyl = (rt, rb, h, seg, pos, rot, open = false, ts = 0, tl = TAU) =>
  xf(uvm(new THREE.CylinderGeometry(rt, rb, h, seg, 1, open, ts, tl), TAU * Math.max(rt, rb), h), pos, rot);
const sph = (r, pos, scl, ws = 12, hs = 9) => xf(uvm(new THREE.SphereGeometry(r, ws, hs), TAU * r, Math.PI * r), pos, [0, 0, 0], scl);
const torus = (r, t, pos, rot, rs = 6, ts = 24, arc = TAU) => xf(uvm(new THREE.TorusGeometry(r, t, rs, ts, arc), r * arc, TAU * t), pos, rot);
function lathe(profile, seg = 20) {
  const pts = profile.map((p) => new THREE.Vector2(p[0], p[1]));
  let len = 0, rmax = 0;
  for (let i = 1; i < pts.length; i++) len += pts[i].distanceTo(pts[i - 1]);
  for (const p of pts) rmax = Math.max(rmax, p.x);
  return uvm(new THREE.LatheGeometry(pts, seg), TAU * rmax, len);
}
// a tube along a smooth path: r0 -> r1 (or r(t)), knuckles every `knot` metres (bone), caps to close the ends
function tube(pts, r0, r1 = r0, o = {}) {
  const curve = new THREE.CatmullRomCurve3(pts.map(V3), false, 'centripetal');
  const len = curve.getLength();
  const segs = o.segs || Math.max(4, Math.min(64, Math.round(len * 12)));
  const radial = o.radial || 7;
  const fr = curve.computeFrenetFrames(segs, false);
  const P = new THREE.Vector3();
  const pos = [], nor = [], uv = [], idx = [];
  const rOf = (t) => {
    let r = typeof r0 === 'function' ? r0(t) : r0 + (r1 - r0) * t;
    if (o.knot) r *= 1 + 0.16 * Math.pow(Math.max(0, Math.cos(t * len / o.knot * TAU)), 10);
    return r;
  };
  const rr = typeof r0 === 'function' ? r0(0.5) : Math.max(r0, r1);
  for (let i = 0; i <= segs; i++) {
    const t = i / segs, r = rOf(t), N = fr.normals[i], B = fr.binormals[i];
    curve.getPointAt(t, P);
    for (let j = 0; j <= radial; j++) {
      const a = j / radial * TAU, ca = Math.cos(a), sa = Math.sin(a);
      const nx = ca * N.x + sa * B.x, ny = ca * N.y + sa * B.y, nz = ca * N.z + sa * B.z;
      pos.push(P.x + nx * r, P.y + ny * r, P.z + nz * r);
      nor.push(nx, ny, nz);
      uv.push(j / radial * TAU * rr, t * len);
    }
  }
  for (let i = 0; i < segs; i++) for (let j = 0; j < radial; j++) {
    const a = i * (radial + 1) + j, b = a + radial + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1);
  }
  if (o.cap) {
    for (const [i, s] of [[0, -1], [segs, 1]]) {
      const T = fr.tangents[i], c = pos.length / 3;
      curve.getPointAt(i / segs, P);
      pos.push(P.x, P.y, P.z); nor.push(T.x * s, T.y * s, T.z * s); uv.push(0, 0);
      const r = rOf(i / segs), N = fr.normals[i], B = fr.binormals[i];
      for (let j = 0; j <= radial; j++) {
        const a = j / radial * TAU, ca = Math.cos(a), sa = Math.sin(a);
        pos.push(P.x + (ca * N.x + sa * B.x) * r, P.y + (ca * N.y + sa * B.y) * r, P.z + (ca * N.z + sa * B.z) * r);
        nor.push(T.x * s, T.y * s, T.z * s); uv.push(ca * r, sa * r);
      }
      for (let j = 0; j < radial; j++) { if (s > 0) idx.push(c, c + 1 + j, c + 2 + j); else idx.push(c, c + 2 + j, c + 1 + j); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}
// one geometry from many (position, normal, uv; the parts disposed)
function merge(list) {
  list = list.filter(Boolean);
  let nv = 0, ni = 0;
  for (const g of list) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2);
  const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let vo = 0, io = 0;
  for (const g of list) {
    const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
    pos.set(p.array, vo * 3);
    if (n) nor.set(n.array, vo * 3);
    if (u) uv.set(u.array, vo * 2);
    if (g.index) { const a = g.index.array; for (let i = 0; i < a.length; i++) idx[io + i] = a[i] + vo; io += a.length; }
    else { for (let i = 0; i < p.count; i++) idx[io + i] = vo + i; io += p.count; }
    vo += p.count;
    g.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeBoundingSphere();
  return g;
}
// a mirrored pair (x -> -x): ribs on both sides
const pair = (fn) => [fn(1), fn(-1)];
// a point on an upright ellipsoid (polar angle from the top, azimuth from +x toward +z)
const ell = (c, r, pol, az) => [c[0] + r[0] * Math.sin(pol) * Math.cos(az), c[1] + r[1] * Math.cos(pol), c[2] + r[2] * Math.sin(pol) * Math.sin(az)];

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
const PANES = ['town', 'face', 'road', 'map', 'home', 'kin', 'river', 'blur'];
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
// the dais's glyphs: angular marks, no letters (deterministic)
function glyphStrip() {
  return canvasTex(1024, 64, (g) => {
    const r = seeded(7731);
    g.strokeStyle = '#fff'; g.lineWidth = 3.2; g.lineCap = 'square';
    for (let i = 0; i < 24; i++) {
      const x0 = i * 42.6 + 8;
      g.beginPath();
      let x = x0 + r() * 22, y = 10 + r() * 12;
      g.moveTo(x, y);
      for (let k = 0; k < 4; k++) { x = x0 + r() * 26; y = 8 + r() * 46; if (r() < 0.3) g.moveTo(x, y); else g.lineTo(x, y); }
      g.stroke();
      g.beginPath(); g.arc(x0 + 13, 32, 3 + r() * 3, 0, TAU * (0.4 + r() * 0.6)); g.stroke();
    }
    g.globalAlpha = 0.6; g.lineWidth = 2; g.beginPath(); g.moveTo(0, 4); g.lineTo(1024, 4); g.moveTo(0, 60); g.lineTo(1024, 60); g.stroke();
  });
}

// ------------------------------------------------------------------------------------------------- the kinds
// Each kind, in its own frame (origin at the anchor cell's centre on its floor, +x its side, -z the way it faces):
//   at      the device's middle (distance, the light it stands in)
//   parts() its static geometry by part and material, built once and shared by every device of the kind
//   build   its living parts; frame: animating them (f: {dt, t, full, occ: [entities holding here], cam})
const KIND = Object.create(null);

// --- berth: a coffin pod from A to A+d, ribbed resin bed, smoky glass lid with amber mist, a breathing mask
KIND.berth = {
  at: [0, 0.35, -0.5],
  parts() {
    const chitin = [], bone = [], resin = [], lid = [], glow = [];
    for (const s of [1, -1]) {
      chitin.push(tube([[s * 0.43, 0.19, 0.5], [s * 0.45, 0.2, -0.5], [s * 0.43, 0.19, -1.5]], 0.045, 0.045, { radial: 8, cap: true }));
      chitin.push(tube([[s * 0.38, 0.05, 0.48], [s * 0.4, 0.06, -0.5], [s * 0.38, 0.05, -1.48]], 0.035, 0.035, { cap: true }));
      glow.push(tube([[s * 0.4, 0.075, 0.44], [s * 0.41, 0.075, -0.5], [s * 0.4, 0.075, -1.44]], 0.011, 0.011, { radial: 4 }));
    }
    for (let z = 0.38; z > -1.45; z -= 0.27) bone.push(tube([[-0.42, 0.19, z], [-0.3, 0.06, z], [0, 0.03, z], [0.3, 0.06, z], [0.42, 0.19, z]], 0.028, 0.028, { radial: 6 }));
    resin.push(box(0.78, 0.05, 1.92, [0, 0.05, -0.5]));
    for (const z of [0.49, -1.49]) {                                       // the end bulkheads: half discs closing the lid
      // (the head end is chitin; the foot end - the end that faces the aisle in a rack - is smoky glass like the lid
      // (built in build()), so whoever walks the aisle sees who lies in each pod)
      if (z > 0) chitin.push(cyl(0.44, 0.44, 0.05, 16, [0, 0.2, z], [-Math.PI / 2, 0, 0], false, -Math.PI / 2, Math.PI));
      chitin.push(torus(0.44, 0.03, [0, 0.2, z], [0, 0, 0], 6, 20, Math.PI));
      chitin.push(cyl(0.05, 0.06, 0.1, 8, [0, 0.46, z * 0.92], [Math.PI / 2, 0, 0]));   // the mask's hose port
    }
    for (const [x, z] of [[0.47, 0.48], [-0.47, 0.48], [0.47, -1.48], [-0.47, -1.48]]) {
      bone.push(tube([[x, 0, z], [x * 1.02, 0.5, z], [x, 1.0, z]], 0.04, 0.04, { knot: 0.3 }));   // the lattice the pods stack in
    }
    // the lid's ribs (they open with it: their own part, hinged on the +x rail)
    for (let z = 0.3; z > -1.4; z -= 0.42) lid.push(torus(0.425, 0.022, [-0.43, 0, z], [0, 0, 0], 6, 18, Math.PI));
    return { base: { chitin, bone, resin, glow }, lid: { chitin: lid } };
  },
  ownGlow: true,
  build(D, dev, v) {
    const S = D.S;
    v.lidPivot = new THREE.Group();
    v.lidPivot.position.set(0.43, 0.2, 0);
    v.grp.add(v.lidPivot);
    D._static(dev, v, 'lid', v.lidPivot);
    const glassDv = v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.16, 0.1), uAlpha: 0.18, uMistC: rawCol(0.95, 0.62, 0.22), uMist: 0.5 };
    for (const [mat, ro] of [[S.m.glassB, 8], [S.m.glassF, 9]]) {
      const m = D._mesh(S.g.lid, mat, glassDv, v.lidPivot);
      m.position.set(-0.43, 0, -0.5);
      m.renderOrder = ro;
      const cap = D._mesh(S.g.podCap, mat, glassDv, v.grp);               // the foot end's glass (fixed: it does not open)
      cap.position.set(0, 0.2, -1.49);
      cap.renderOrder = ro;
    }
    v.under = D._mesh(S.g.quad, S.m.glowSoft, v.underDv = { uColor: dev.u.uGlowC, uI: 0 }, v.grp);
    v.under.rotation.x = -Math.PI / 2;
    v.under.position.set(0, 0.07, -0.5);
    v.under.scale.set(1.7, 2.9, 1);
    v.lidA = 1.1;
    // the breathing mask and its hose (placed on her face every frame)
    v.mask = D._mesh(S.g.mask, S.m.chitin, dev.u, v.att);
    v.hose = D._mesh(S.g.unitCyl, S.m.sinew, dev.u, v.att);
    v.mask.visible = v.hose.visible = false;
  },
  frame(D, dev, v, f) {
    const st = dev.st, e = f.occ[0], on = st.on !== false && st.on !== 0;
    const want = e && on ? 0 : 1.15;                                       // the lid stands open on an empty or opened pod
    v.lidA += (want - v.lidA) * (1 - Math.exp(-f.dt * 2.2));
    v.lidPivot.rotation.z = -v.lidA;
    const fog = st.fog !== undefined ? c01(st.fog) : c01(dev.cfg.fog, 0.6);
    dev.sm.mist += ((e && on ? fog : fog * 0.25) - dev.sm.mist) * (1 - Math.exp(-f.dt * 0.8));
    v.glassDv.uMist = dev.sm.mist * (0.5 + 0.5 * dev.pwK);
    // the slowed heartbeat underneath: a swell, at most 0.5 Hz
    dev.ph = (dev.ph + TAU * (e ? 0.45 : 0.2) * f.dt) % (TAU * 1000);
    v.underDv.uI = toward(v.underDv.uI, (e ? 1.1 : 0.5) * DP.pulseWave(dev.ph) * dev.glowK, 0.2);
    v.gdv.uI = toward(v.gdv.uI, (e ? 0.9 : 0.4) * DP.pulseWave(dev.ph) * dev.glowK, 0.2);
    const m = f.full && D._model(e);
    v.mask.visible = v.hose.visible = !!m;
    if (!m) return;
    const j = m.j, q = D._q;
    j.head.localToWorld(D._v[0].set(0, 1.5, -4.05));
    j.head.getWorldQuaternion(q);
    const br = 1 + 0.045 * Math.sin(f.t * TAU * 0.22 + dev.seed);        // it breathes for her
    v.mask.position.copy(D._v[0]);
    v.mask.quaternion.copy(q);
    const k = m.s / 0.053;
    v.mask.scale.set(k * br, k * br, k * (0.9 + 0.1 * br));
    // the hose: from the side of the mask to the port in the nearer end of the pod
    const a = j.head.localToWorld(D._v[1].set(-1.9, 1.5, -4.6));
    const pz = D._toLocal(dev, a, D._v[2]).z > -0.5 ? 0.45 : -1.37;
    const b = D._toWorld(dev, D._v[3].set(0, 0.46, pz));
    D._span(v.hose, a, b, 0.016);
  },
};

// --- frame: an upright ribcage of black chitin round her, cuffs at wrists and ankles, the Lumen Gland above, the chute
const GLAND_C = [0, 2.55, 0.10], GLAND_R = [0.27, 0.31, 0.27];
KIND.frame = {
  at: [0, 1.3, 0],
  parts() {
    const chitin = [], bone = [];
    chitin.push(tube([[0, 0.04, 0.38], [0, 0.9, 0.4], [0, 1.8, 0.38], [0, 2.45, 0.44], [0, 2.95, 0.3], [0, 3.02, 0.1]], 0.075, 0.045, { radial: 9 }));
    for (const a of [0.9, 2.2, 3.5, 4.8]) {                                 // roots of the spine
      chitin.push(tube([[0, 0.2, 0.38], [Math.cos(a) * 0.25, 0.06, 0.38 + Math.sin(a) * 0.2], [Math.cos(a) * 0.45, 0.0, 0.38 + Math.sin(a) * 0.32]], 0.04, 0.012));
    }
    for (const y of [0.55, 0.85, 1.15, 1.45, 1.75]) {                       // the ribs, opened outward in front
      chitin.push(...pair((s) => tube([[s * 0.04, y, 0.37], [s * 0.32, y + 0.04, 0.28], [s * 0.5, y + 0.1, 0.02], [s * 0.57, y + 0.22, -0.25],
        [s * 0.66, y + 0.4, -0.4]], 0.045, 0.013, { radial: 7 })));
    }
    bone.push(cyl(0.2, 0.2, 0.3, 12, [0, 1.02, 0], [0, 0, 0], true, -0.95, 1.9));   // the rest at the small of her back
    bone.push(tube([[0, 1.02, 0.2], [0, 1.03, 0.3], [0, 1.0, 0.38]], 0.03, 0.03));
    // the gland's cradle: collars top and bottom, three straps over the bulb, the two feed ports
    chitin.push(torus(0.085, 0.03, [GLAND_C[0], 2.87, GLAND_C[2]], [Math.PI / 2, 0, 0]));
    chitin.push(torus(0.075, 0.028, [GLAND_C[0], 2.25, GLAND_C[2]], [Math.PI / 2, 0, 0]));
    chitin.push(tube([[0, 3.02, 0.1], [0, 2.93, 0.1], [0, 2.87, 0.1]], 0.05, 0.06));
    for (const az of [0.5, 2.6, 4.7]) {
      const pts = [];
      for (let k = 0; k <= 6; k++) pts.push(ell(GLAND_C, [GLAND_R[0] * 1.05, GLAND_R[1] * 1.05, GLAND_R[2] * 1.05], 0.2 + k * (Math.PI - 0.4) / 6, az));
      chitin.push(tube(pts, 0.013, 0.013, { radial: 5 }));
    }
    for (const s of [1, -1]) chitin.push(tube([[s * 0.1, 2.44, 0.1], [s * 0.16, 2.41, 0.1], [s * 0.19, 2.37, 0.1]], 0.03, 0.022, { cap: true }));
    // the chute: from under the gland, round her head and down in front to its mouth over the belt
    bone.push(tube([[0, 2.24, 0.1], [0.24, 2.12, 0.14], [0.66, 1.86, 0.02], [0.8, 1.45, -0.32], [0.5, 1.16, -0.68], [0.12, 1.09, -0.76], [0, 1.1, -0.75]], 0.055, 0.05,
      { radial: 9, knot: 0.22 }));
    bone.push(cyl(0.095, 0.06, 0.08, 12, [0, 1.07, -0.75], [0, 0, 0], true));
    chitin.push(...pair((s) => sph(0.07, [s * 0.11, 0.05, 0.02], [1, 0.6, 1.2], 8, 6)));   // the ankle cuffs' roots
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.gland = new THREE.Group();
    v.gland.position.set(GLAND_C[0], GLAND_C[1], GLAND_C[2]);
    v.grp.add(v.gland);
    v.coreDv = { uFlow: 0, uI: 1 };
    const core = D._mesh(S.g.sphere, S.m.gland, v.coreDv, v.gland);
    core.scale.set(GLAND_R[0] * 0.9, GLAND_R[1] * 0.9, GLAND_R[2] * 0.9);
    core.renderOrder = 7;
    v.skinDv = { uLL: dev.u.uLL, uTint: rawCol(0.7, 0.6, 0.55), uAlpha: 0.2, uVeinC: rawCol(0.5, 0.05, 0.08), uVein: 0.5,
      uInnerC: rawCol(1.0, 0.45, 0.2), uInner: 0.15, uSeed: dev.seed % 17 };
    for (const [mat, ro] of [[S.m.membB, 8], [S.m.membF, 9]]) {
      const m = D._mesh(S.g.sphere, mat, v.skinDv, v.gland);
      m.scale.set(GLAND_R[0], GLAND_R[1], GLAND_R[2]);
      m.renderOrder = ro;
    }
    v.gemDv = { uLL: dev.u.uLL, uColor: hexCol(GEM.gem_quartz), uI: 1 };
    v.gem = D._mesh(S.g.gem, S.m.cryst, v.gemDv, v.gland);
    v.gem.position.set(0, -0.08, 0);
    v.haloDv = { uColor: rawCol(1.0, 0.42, 0.18), uI: 0 };
    v.halo = D._mesh(S.g.quad, S.m.glowSoft, v.haloDv, v.gland);
    v.halo.scale.setScalar(1.05);
    // the cuffs (four bands, two struts to the ribs) and their seams of light
    v.cuffs = D._inst(S.g.openCyl, S.m.chitin, dev.u, 6, v.att);
    v.seams = D._inst(S.g.ring, S.m.glow, { uColor: dev.u.uGlowC, uI: 0 }, 8, v.att);
    v.seamDv = v.seams.userData.dv;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    const on = st.on !== false && st.on !== 0;
    sm.flow += ((on && e ? c01(st.flow, 0.5) : 0) - sm.flow) * (1 - Math.exp(-f.dt * 1.2));
    sm.gem += (c01(st.gem) - sm.gem) * (1 - Math.exp(-f.dt * 2));
    dev.ph = (dev.ph + TAU * (0.3 + 0.35 * sm.flow) * f.dt) % (TAU * 1000);     // a slow swell (< 0.7 Hz)
    const pw = DP.pulseWave(dev.ph);
    v.gland.scale.setScalar(1 + 0.03 * Math.sin(dev.ph));
    v.coreDv.uFlow = sm.flow;
    v.coreDv.uI = toward(v.coreDv.uI, (0.5 + 0.6 * sm.flow + 0.15 * (e ? 1 : 0)) * pw * dev.pwK, 0.2);
    v.skinDv.uInner = 0.08 + 0.18 * sm.flow * dev.pwK;
    v.haloDv.uI = toward(v.haloDv.uI, (0.1 + 0.28 * sm.flow) * pw * dev.pwK, 0.2);
    D._face(v.halo, v.gland, f.cam);
    v.gem.visible = sm.gem > 0.01;
    if (v.gem.visible) {
      v.gem.scale.setScalar(0.018 + 0.085 * sm.gem);
      v.gem.rotation.y += f.dt * 0.35;
      if (st.gk !== v.gk) { v.gk = st.gk; setHex(v.gemDv.uColor, (typeof st.gk === 'string' && Object.prototype.hasOwnProperty.call(GEM, st.gk) && GEM[st.gk]) || GEM.gem_quartz); }
      v.gemDv.uI = 0.6 + 0.4 * pw;
    }
    const m = f.full && D._model(e);
    v.cuffs.visible = v.seams.visible = !!m;
    if (!m) return;
    D._raise(m, 0.22 + 0.25 * sm.flow * dev.pwK);
    const pts = D._cuffPoints(m, v);
    const M = D._m, sc = D._v[5];
    for (let i = 0; i < 4; i++) {
      const c = pts[i];
      v.cuffs.setMatrixAt(i, M.compose(c.pos, c.quat, sc.set(c.r, 0.09, c.r)));
      for (let k = 0; k < 2; k++) {
        const off = D._v[4].set(0, k ? 0.04 : -0.04, 0).applyQuaternion(c.quat).add(c.pos);
        v.seams.setMatrixAt(i * 2 + k, M.compose(off, c.quat, sc.set(c.r * 1.06, c.r * 1.06, c.r * 1.06)));
      }
    }
    // struts from the wrist cuffs out to the ribs, on her own side
    for (let i = 0; i < 2; i++) {
      const c = pts[i].pos, side = D._toLocal(dev, c, D._v[2]).x < 0 ? -1 : 1;
      const b = D._toWorld(dev, D._v[3].set(side * 0.52, 0.97, 0.02));
      D._spanM(M, c, b, 0.022);
      v.cuffs.setMatrixAt(4 + i, M);
    }
    v.cuffs.instanceMatrix.needsUpdate = v.seams.instanceMatrix.needsUpdate = true;
    v.seamDv.uI = toward(v.seamDv.uI, 0.55 * dev.glowK * (0.85 + 0.15 * Math.sin(f.t * TAU * 0.5)), 0.2);
  },
};

// --- cocoon: a man-high shell of amber resin round her, an opening for the face, crystals budding
const COCOON = [[0.0, 0.0], [0.36, 0.02], [0.44, 0.25], [0.47, 0.6], [0.47, 1.05], [0.46, 1.35], [0.4, 1.58], [0.35, 1.8], [0.29, 1.97],
  [0.17, 2.09], [0.0, 2.14]];
KIND.cocoon = {
  at: [0, 1.0, 0],
  parts() {
    const chitin = [], flesh = [];
    chitin.push(torus(0.4, 0.06, [0, 0.07, 0], [Math.PI / 2, 0, 0], 7, 24));
    for (let k = 0; k < 7; k++) {
      const a = k / 7 * TAU + 0.3, c = Math.cos(a), s = Math.sin(a);
      (k % 2 ? flesh : chitin).push(tube([[c * 0.36, 0.16, s * 0.3], [c * 0.55, 0.07, s * 0.46], [c * 0.72, 0.02, s * 0.62], [c * 0.86, 0.0, s * 0.78]],
        0.05, 0.012, { radial: 6 }));
    }
    for (let k = 0; k < 3; k++) {                                          // tendrils binding the crown of the shell
      const a = k / 3 * TAU;
      flesh.push(tube([[Math.cos(a) * 0.2, 1.98, Math.sin(a) * 0.17], [Math.cos(a) * 0.12, 2.18, Math.sin(a) * 0.1], [Math.cos(a + 0.6) * 0.15, 2.4, Math.sin(a + 0.6) * 0.15]],
        0.035, 0.01, { radial: 5 }));
    }
    return { base: { chitin, flesh } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.resDv = { uLL: dev.u.uLL, uFace: new THREE.Vector4(0, 0, 0, 0), uHole: new THREE.Vector3(0.12, 0.155, 0.12), uGrow: 0, uSeed: dev.seed % 23,
      uI: 1, uVeinC: rawCol(0.78, 1.0, 0.86) };
    for (const [mat, ro] of [[S.m.resinB, 8], [S.m.resinF, 9]]) {
      const m = D._mesh(S.g.cocoon, mat, v.resDv, v.grp);
      m.renderOrder = ro;
    }
    // nine cluster sites on the shell, each of four crystals (seeded: the same cocoon in every browser)
    const r = seeded(dev.seed);
    v.crystals = D._inst(S.g.crystal, S.m.cryst, { uLL: dev.u.uLL, uColor: rawCol(1, 1, 1), uI: 0.8 }, 36, v.grp, true);
    v.sites = [];
    const n = new THREE.Vector3(), p = new THREE.Vector3();
    for (let k = 0; k < 9; k++) {
      const y = 0.35 + r() * 1.25, az = r() * TAU;
      let rad = 0.44;
      for (let i = 1; i < COCOON.length; i++) if (COCOON[i][1] >= y) { const a = COCOON[i - 1], b = COCOON[i]; rad = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]); break; }
      p.set(Math.cos(az) * rad, y, Math.sin(az) * rad * 0.88);
      n.set(Math.cos(az), 0.25, Math.sin(az)).normalize();
      const col = setHex(new THREE.Color(), GEODE[Math.floor(r() * GEODE.length)]);
      const xs = [];
      for (let c = 0; c < 4; c++) {
        const d = new THREE.Vector3(n.x + (r() - 0.5) * 0.9, n.y + (r() - 0.3) * 0.8, n.z + (r() - 0.5) * 0.9).normalize();
        xs.push({ q: new THREE.Quaternion().setFromUnitVectors(UP, d), s: 0.55 + r() * 0.6, w: 0.7 + r() * 0.5 });
      }
      v.sites.push({ p: p.clone(), xs, col });
    }
    v.crystals.count = 0;
    v.crKey = '';
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    sm.grow += (c01(st.grow) - sm.grow) * (1 - Math.exp(-f.dt * 1.5));
    v.resDv.uGrow = sm.grow;
    v.resDv.uI = toward(v.resDv.uI, (0.55 + 0.45 * (e ? 1 : 0)) * dev.pwK, 0.2);
    const ncr = clamp(Math.round(num(st.cr)), 0, 9);
    const key = ncr + ':' + sm.grow.toFixed(2);
    if (key !== v.crKey) {                                                 // the crystals: as many clusters as st.cr, as big as the growth
      v.crKey = key;
      const M = D._m, sc = D._v[5];
      let i = 0;
      for (let k = 0; k < ncr; k++) {
        const site = v.sites[k];
        for (const x of site.xs) {
          const g = (0.035 + 0.11 * sm.grow) * x.s;
          v.crystals.setMatrixAt(i, M.compose(site.p, x.q, sc.set(g * x.w * 0.55, g, g * x.w * 0.55)));
          v.crystals.setColorAt(i, site.col);
          i++;
        }
      }
      v.crystals.count = i;
      v.crystals.instanceMatrix.needsUpdate = true;
      if (v.crystals.instanceColor) v.crystals.instanceColor.needsUpdate = true;
    }
    // her face shows through an opening in the resin (an empty cocoon stands split open)
    const m = D._model(e);
    if (m) {
      m.j.head.localToWorld(D._v[0].set(0, 3.3, -4.3));
      v.resDv.uFace.set(D._v[0].x, D._v[0].y, D._v[0].z, 1);
      const hs = m.s / 0.053;
      v.resDv.uHole.set(0.2 * hs, 0.24 * hs, 0.2 * hs);
      D._raise(m, 0.2 * dev.pwK);
    } else {
      const c = D._toWorld(dev, D._v[0].set(0, 1.05, -0.42));
      v.resDv.uFace.set(c.x, c.y, c.z, 1);
      v.resDv.uHole.set(0.3, 0.8, 0.3);
    }
  },
};

// --- loom: a desk of fused bone and black metal at A+d, graft sleeves over her forearms, tendril-arms above, a tray
const LOOM_BASES = [[-0.24, 1.93, -0.88], [0, 2.02, -0.86], [0.24, 1.93, -0.88]];
KIND.loom = {
  at: [0, 0.9, -0.5],
  parts() {
    const metal = [], bone = [], chitin = [], flesh = [], glow = [];
    metal.push(box(0.96, 0.07, 0.9, [0, 0.815, -1.0]));
    bone.push(tube([[-0.49, 0.82, -0.54], [0, 0.835, -0.52], [0.49, 0.82, -0.54]], 0.045, 0.045, { knot: 0.18, cap: true }));
    bone.push(...pair((s) => tube([[s * 0.48, 0.82, -0.53], [s * 0.5, 0.83, -1.0], [s * 0.48, 0.82, -1.46]], 0.04, 0.04, { knot: 0.2, cap: true })));
    for (const z of [-0.6, -1.4]) bone.push(...pair((s) => tube([[s * 0.42, 0.8, z], [s * 0.47, 0.42, z - 0.03 * Math.sign(z + 1)], [s * 0.4, 0.0, z]], 0.05, 0.035, { knot: 0.16 })));
    chitin.push(cyl(0.16, 0.22, 0.78, 10, [0, 0.39, -1.0]));
    for (const s of [1, -1]) flesh.push(torus(0.075, 0.03, [s * 0.15, 0.86, -0.62], [Math.PI / 2, 0, 0], 6, 14));   // the sleeves' roots
    // the arch over the desk that the tendril-arms hang from
    bone.push(tube([[-0.5, 0.84, -1.38], [-0.46, 1.65, -1.12], [-0.2, 1.98, -0.9], [0, 2.06, -0.86], [0.2, 1.98, -0.9], [0.46, 1.65, -1.12], [0.5, 0.84, -1.38]],
      0.05, 0.05, { knot: 0.24, radial: 8 }));
    for (const b of LOOM_BASES) chitin.push(sph(0.05, b, [1, 0.8, 1], 8, 6));
    // the tray where parts drop, and what lies in it
    bone.push(box(0.52, 0.025, 0.24, [0, 0.862, -1.3]));
    for (const [w, d, x, z] of [[0.52, 0.02, 0, -1.19], [0.52, 0.02, 0, -1.41], [0.02, 0.24, -0.25, -1.3], [0.02, 0.24, 0.25, -1.3]]) bone.push(box(w, 0.07, d, [x, 0.89, z]));
    for (const [x, z] of [[-0.14, -1.27], [-0.06, -1.33], [0.1, -1.28]]) glow.push(cyl(0.018, 0.018, 0.09, 6, [x, 0.895, z], [0, 0.4 + x, Math.PI / 2]));
    chitin.push(box(0.08, 0.012, 0.06, [0.17, 0.882, -1.33], [0, 0.3, 0]), box(0.07, 0.012, 0.05, [0.03, 0.882, -1.25], [0, -0.5, 0]));
    // the crown cable's socket
    chitin.push(cyl(0.045, 0.06, 0.1, 10, [0, 0.9, -1.0]));
    glow.push(torus(0.04, 0.008, [0, 0.952, -1.0], [Math.PI / 2, 0, 0], 5, 14));
    return { base: { metal, bone, chitin, flesh, glow } };
  },
  build(D, dev, v) {
    // sleeves (2), their tendrils into the desk (6), the arms (3 x 5 segments) and their claws (3): one draw
    v.ten = D._inst(D.S.g.unitCyl, D.S.m.sinew, dev.u, 26, v.att);
    v.bend = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    v.tips = LOOM_BASES.map(() => ({ p: new THREE.Vector3(), j: 0, set: false }));
    v.hands = [new THREE.Vector3(), new THREE.Vector3()];
  },
  frame(D, dev, v, f) {
    const e = f.occ[0];
    v.ten.visible = f.full;
    if (!f.full) return;
    const m = D._model(e), M = D._m;
    let n = 0;
    const hand = m ? v.hands : null;
    if (m) {
      const B = m.B;
      for (const [i, el] of [[0, m.j.elbowL], [1, m.j.elbowR]]) {
        const a = el.localToWorld(D._v[0].set(0, -B.lowerArm * 0.3, 0));
        const b = el.localToWorld(D._v[1].set(0, -B.lowerArm - 1.4, -0.2));
        const r = (Math.max(B.armW, B.armD) / 2 + 0.55) * m.s;
        D._spanM(M, a, b, r); v.ten.setMatrixAt(n++, M);
        v.hands[i].copy(b);
        // three tendrils from the sleeve down into its root on the desk
        const root = D._toWorld(dev, D._v[2].set(i ? 0.15 : -0.15, 0.86, -0.62));
        for (let k = 0; k < 3; k++) {
          const t = 0.35 + k * 0.28;
          const p = D._v[3].copy(a).lerp(b, t);
          D._spanM(M, p, D._v[4].copy(root).add(D._v[6].set((k - 1) * 0.03, 0, (k - 1) * 0.02)), 0.012); v.ten.setMatrixAt(n++, M);
        }
      }
      D._raise(m, 0.18 * dev.pwK);
    }
    // the arms: their claws twitch in time with her hands (or idle over the tray)
    for (let k = 0; k < 3; k++) {
      const base = D._toWorld(dev, D._v[0].set(LOOM_BASES[k][0], LOOM_BASES[k][1], LOOM_BASES[k][2]));
      const tip = v.tips[k];
      const want = D._v[1];
      const h = hand && hand[k === 0 ? 0 : k === 2 ? 1 : (Math.sin(f.t * 0.7) > 0 ? 0 : 1)];
      if (h) want.copy(h).add(D._v[6].set(0, 0.14 + 0.03 * Math.sin(f.t * 9 + k * 2), 0));
      else D._toWorld(dev, want.set(LOOM_BASES[k][0] * 0.8, 1.12 + 0.05 * Math.sin(f.t * 0.8 + k), -1.2 + 0.08 * Math.sin(f.t * 0.5 + k * 1.7)));
      // a twitch: a quick jerk now and then, not a smooth drift (mechanical)
      tip.j -= f.dt;
      if (tip.j <= 0) { tip.j = 0.12 + Math.random() * 0.4; tip.p.copy(want).add(D._v[6].set((Math.random() - 0.5) * 0.05, (Math.random() - 0.5) * 0.04, (Math.random() - 0.5) * 0.05)); }
      if (!tip.set) { tip.p.copy(want); tip.set = true; }
      tip.p.lerp(want, 1 - Math.exp(-f.dt * 6));
      const elbow = D._ik(base, tip.p, 0.62, 0.62, D._toWorldDir(dev, D._v[7].set(0, 0.6, -1)), D._v[2]);
      // a tendril, not a rod: a bend through the joint, thinning to the claw
      const [p0, p1, ctl] = v.bend;
      ctl.copy(elbow).multiplyScalar(2).sub(D._v[3].addVectors(base, tip.p).multiplyScalar(0.5));
      p0.copy(base);
      for (let s = 1; s <= 5; s++) {
        const t = s / 5, a = (1 - t) * (1 - t), b = 2 * (1 - t) * t, c = t * t;
        p1.set(a * base.x + b * ctl.x + c * tip.p.x, a * base.y + b * ctl.y + c * tip.p.y, a * base.z + b * ctl.z + c * tip.p.z);
        D._spanM(M, p0, p1, 0.034 - 0.004 * s); v.ten.setMatrixAt(n++, M);
        p0.copy(p1);
      }
      const claw = D._v[3].copy(tip.p).sub(ctl).normalize().multiplyScalar(0.08).add(tip.p);
      D._spanM(M, tip.p, claw, 0.01); v.ten.setMatrixAt(n++, M);
    }
    v.ten.count = n;
    v.ten.instanceMatrix.needsUpdate = true;
  },
};

// --- memory: a bone stalk cupping the chair, the needle halo, a lens ring before her eyes, a cloud of light with memories
const HALO_C = [0, 1.62, 0.05];
KIND.memory = {
  at: [0, 1.25, 0],
  parts() {
    const bone = [], chitin = [];
    bone.push(tube([[0, 0.12, 0.56], [0, 0.9, 0.63], [0, 1.6, 0.53], [0, 1.96, 0.3], [0, 1.93, 0.08]], 0.065, 0.04, { knot: 0.2, radial: 8 }));
    for (const x of [-0.3, -0.1, 0.1, 0.3]) {                              // fingers cupping the chair's back: a hand
      bone.push(tube([[x * 0.8, 0.45, 0.5], [x * 1.15, 0.95, 0.52], [x * 1.4, 1.3, 0.38], [x * 1.45, 1.42, 0.2]], 0.045, 0.02, { knot: 0.13 }));
    }
    bone.push(tube([[0.42, 0.5, 0.25], [0.55, 0.85, 0.05], [0.5, 1.05, -0.15]], 0.045, 0.022, { knot: 0.12 }));   // the thumb
    bone.push(torus(0.3, 0.024, HALO_C, [Math.PI / 2, 0, 0], 6, 36));
    for (let k = 0; k < 10; k++) {                                         // the needles' sockets (tether.js draws the needles)
      const a = k / 10 * TAU;
      chitin.push(sph(0.022, [HALO_C[0] + Math.cos(a) * 0.3, HALO_C[1] - 0.01, HALO_C[2] + Math.sin(a) * 0.3], [1, 1.4, 1], 6, 5));
    }
    for (const a of [Math.PI / 2, Math.PI / 2 + TAU / 3, Math.PI / 2 - TAU / 3]) {
      chitin.push(tube([[0, 1.93, 0.08], [Math.cos(a) * 0.17, 1.8, 0.05 + Math.sin(a) * 0.17], [Math.cos(a) * 0.3, HALO_C[1], HALO_C[2] + Math.sin(a) * 0.3]], 0.014, 0.01, { radial: 5 }));
    }
    return { base: { bone, chitin } };
  },
  build(D, dev, v) {
    const S = D.S;
    // the cloud: a turning swarm of soft lights, a haze, and the panes of what is being read
    v.cloud = new THREE.Group();
    v.cloud.position.set(0, 2.32, 0.05);
    v.grp.add(v.cloud);
    v.hazeDv = { uColor: rawCol(0.55, 0.85, 1.0), uI: 0 };
    v.haze = D._mesh(S.g.quad, S.m.glowSoft, v.hazeDv, v.cloud);
    v.haze.scale.setScalar(1.3);
    v.ptsDv = { uColor: rawCol(0.7, 0.92, 1.0), uI: 0, uSize: 0.06 };
    v.pts = D._points(64, v.ptsDv, v.cloud, dev.seed);
    v.panes = [];
    for (let k = 0; k < 5; k++) {
      const dv = { uTex: S.tex.panes, uCell: new THREE.Vector4(0, 0, 1 / 8, 1), uColor: rawCol(0.75, 0.95, 1.0), uI: 0, uPane: 1 };
      const p = D._mesh(S.g.pane, S.m.tex, dv, v.cloud);
      p.visible = false;
      v.panes.push(p);
    }
    v.lens = D._mesh(S.g.lens, S.m.chitin, dev.u, v.att);
    v.lensGlass = D._mesh(S.g.disc, S.m.glassF, { uLL: dev.u.uLL, uTint: rawCol(0.4, 0.75, 0.7), uAlpha: 0.12, uMistC: rawCol(1, 1, 1), uMist: 0 }, v.att);
    v.lensGlass.renderOrder = 9;
    v.lensArm = D._mesh(S.g.unitCyl, S.m.chitin, dev.u, v.att);
    v.lensGlowDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.lensGlow = D._mesh(S.g.lensGlow, S.m.glow, v.lensGlowDv, v.att);
    v.lens.visible = v.lensGlass.visible = v.lensArm.visible = v.lensGlow.visible = false;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    const on = (st.on !== false && st.on !== 0) && !!e;
    sm.on += ((on ? 1 : 0) - sm.on) * (1 - Math.exp(-f.dt * 1.2));
    dev.ph = (dev.ph + TAU * 0.35 * f.dt) % (TAU * 1000);
    const pw = DP.pulseWave(dev.ph), k = (0.2 + 0.8 * sm.on) * dev.pwK;
    v.cloud.rotation.y += f.dt * (0.12 + 0.25 * sm.on);
    v.hazeDv.uI = toward(v.hazeDv.uI, 0.22 * k * pw, 0.2);
    v.ptsDv.uI = toward(v.ptsDv.uI, 0.9 * k, 0.2);
    D._face(v.haze, v.cloud, f.cam);
    v.cloud.visible = f.full || sm.on > 0.05;
    D._stepCloud(v.pts, f.t, 0.42, 0.22, sm.on);
    // the memories: up to five panes orbiting in the cloud, each a picture of one thing read (unknown: a blur)
    const imgs = Array.isArray(st.img) ? st.img : NONE;
    for (let i = 0; i < v.panes.length; i++) {
      const p = v.panes[i], im = imgs[i];
      p.visible = f.full && sm.on > 0.05 && im !== undefined;
      if (!p.visible) continue;
      let cell = PANES.indexOf(String(im));
      if (cell < 0) cell = PANES.length - 1;
      p.userData.dv.uCell.set(cell / 8, 0, 1 / 8, 1);
      const a = i / Math.max(1, imgs.length) * TAU + f.t * 0.08;
      p.position.set(Math.cos(a) * 0.3, 0.04 * Math.sin(f.t * 0.6 + i * 1.7), Math.sin(a) * 0.3);
      D._face(p, v.cloud, f.cam);
      p.userData.dv.uI = toward(p.userData.dv.uI, 0.85 * sm.on * dev.pwK * (0.85 + 0.15 * Math.sin(f.t * 0.9 + i)), 0.2);
    }
    const m = f.full && D._model(e);
    v.lens.visible = v.lensGlass.visible = v.lensArm.visible = v.lensGlow.visible = !!m;
    if (!m) return;
    const q = D._q;
    m.j.head.getWorldQuaternion(q);
    m.j.head.localToWorld(D._v[0].set(0, 3.3, -5.1));
    const ls = m.s / 0.053;
    for (const o of [v.lens, v.lensGlass, v.lensGlow]) { o.position.copy(D._v[0]); o.quaternion.copy(q); o.scale.setScalar(ls); }
    v.lensGlass.scale.set(0.105 * ls, 0.06 * ls, 1);
    v.lensGlowDv.uI = toward(v.lensGlowDv.uI, (0.35 + 0.5 * sm.on) * dev.glowK * pw, 0.2);
    const top = m.j.head.localToWorld(D._v[1].set(0, 5.6, -5.0));
    const halo = D._toWorld(dev, D._v[2].set(HALO_C[0], HALO_C[1] - 0.02, HALO_C[2] - 0.29));
    D._span(v.lensArm, top, halo, 0.008);
    D._raise(m, 0.25 + 0.3 * sm.on * dev.pwK);
  },
};

// --- cradle: a grey-green membrane chrysalis on fleshy cords from the ceiling, swaying, lit from within (lavender)
const CHRYS = [[0.0, -1.98], [0.14, -2.02], [0.33, -2.25], [0.48, -2.6], [0.55, -3.0], [0.55, -3.35], [0.48, -3.75], [0.32, -4.08], [0.12, -4.32],
  [0.0, -4.4]];
KIND.cradle = {
  at: [0, -3.2, 0],
  low: -4.4,
  parts() {
    const flesh = [], chitin = [];
    chitin.push(sph(0.16, [0, -0.03, 0], [1, 0.45, 1], 10, 6));
    for (let k = 0; k < 3; k++) {
      const a = k / 3 * TAU + 0.4, c = Math.cos(a), s = Math.sin(a);
      flesh.push(tube([[c * 0.1, 0.0, s * 0.1], [c * 0.16, -0.7, s * 0.15], [c * 0.1, -1.5, s * 0.1], [c * 0.13, -2.08, s * 0.12]], 0.035, 0.028, { radial: 6 }));
    }
    for (let k = 0; k < 5; k++) {                                          // cords wrapping the chrysalis
      const a = k / 5 * TAU, pts = [];
      for (let i = 1; i < CHRYS.length - 1; i++) pts.push([Math.cos(a + i * 0.12) * (CHRYS[i][0] + 0.012), CHRYS[i][1], Math.sin(a + i * 0.12) * (CHRYS[i][0] + 0.012)]);
      flesh.push(tube(pts, 0.016, 0.01, { radial: 5 }));
    }
    return { sway: { flesh, chitin } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.sway = new THREE.Group();
    v.grp.add(v.sway);
    D._static(dev, v, 'sway', v.sway);
    v.mDv = { uLL: dev.u.uLL, uTint: rawCol(0.38, 0.47, 0.36), uAlpha: 1.45, uVeinC: rawCol(0.6, 0.5, 0.78), uVein: 0.4,
      uInnerC: rawCol(0.62, 0.45, 0.95), uInner: 0, uSeed: dev.seed % 13 };
    for (const [mat, ro] of [[S.m.membB, 8], [S.m.membF, 9]]) { const m = D._mesh(S.g.chrys, mat, v.mDv, v.sway); m.renderOrder = ro; }
    v.innerDv = { uColor: rawCol(0.6, 0.42, 1.0), uI: 0 };
    v.inner = D._mesh(S.g.quad, S.m.glowSoft, v.innerDv, v.sway);
    v.inner.position.set(0, -3.2, 0);
    v.inner.scale.setScalar(1.5);
  },
  frame(D, dev, v, f) {
    const st = dev.st, e = f.occ[0], on = (st.on !== false && st.on !== 0);
    const ph = f.t * TAU / 7.5 + dev.seed;                                 // a slow sway (7.5 s), a degree or so
    v.sway.rotation.set(Math.sin(ph) * 0.02, 0, Math.cos(ph * 0.8) * 0.016);
    dev.ph = (dev.ph + TAU * 0.22 * f.dt) % (TAU * 1000);
    const pw = DP.pulseWave(dev.ph), k = (e && on ? 1 : 0.35) * dev.pwK;
    v.mDv.uInner = toward(v.mDv.uInner, 0.34 * k * pw, 0.2);
    v.innerDv.uI = toward(v.innerDv.uI, 0.28 * k * pw, 0.2);
    D._face(v.inner, v.sway, f.cam);
    const m = f.full && D._model(e);
    if (m) D._raise(m, 0.2 + 0.2 * k);
  },
};

// --- organ: a ribbed back plate she is fused to, bone pipes rising high behind, a throat sac swelling with the hum
const PIPES = [[-0.5, 6.3, 0.07], [-0.26, 7.9, 0.09], [0, 9.0, 0.11], [0.26, 7.7, 0.09], [0.5, 6.0, 0.07]];
KIND.organ = {
  at: [0, 1.6, 0.2],
  parts() {
    const chitin = [], bone = [];
    chitin.push(cyl(0.3, 0.3, 1.85, 14, [0, 1.0, -0.08], [0, 0, 0], true, -0.85, 1.7));
    for (const y of [0.35, 0.65, 0.95, 1.25, 1.55, 1.82]) bone.push(torus(0.315, 0.022, [0, y, -0.08], [Math.PI / 2, 0, Math.PI / 2 - 0.85], 5, 14, 1.7));
    chitin.push(tube([[0, 1.55, 0.24], [0, 1.85, 0.2], [0, 2.02, 0.05]], 0.07, 0.03));         // a crest behind her head
    chitin.push(tube([[-0.72, 1.6, 0.45], [0, 1.62, 0.47], [0.72, 1.6, 0.45]], 0.095, 0.095, { cap: true, radial: 9 }));   // the manifold
    chitin.push(tube([[0, 1.2, 0.22], [0, 1.45, 0.36], [0, 1.6, 0.45]], 0.06, 0.06));
    for (const [x, top, r] of PIPES) {
      bone.push(tube([[x, 1.6, 0.45], [x, (1.6 + top) / 2, 0.45], [x, top, 0.45]], r, r, { knot: 0.45, radial: 9, segs: Math.round((top - 1.6) * 6) }));
      bone.push(cyl(r * 1.35, r, 0.12, 9, [x, top + 0.04, 0.45], [0, 0, 0], true));
      chitin.push(box(r * 1.1, 0.16, 0.02, [x, 2.15, 0.45 - r]));         // the mouth of each pipe
    }
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    // the light in the pipes: a line up each one, a flare at each mouth (per pipe: flickering apart when the chord breaks)
    v.lines = D._inst(S.g.unitBox, S.m.glow, { uColor: dev.u.uGlowC, uI: 1 }, PIPES.length * 2, v.grp, true);
    const M = D._m, q = D._q.identity(), sc = D._v[5];
    PIPES.forEach(([x, top, r], i) => {
      v.lines.setMatrixAt(i * 2, M.compose(D._v[0].set(x, (2.3 + top - 0.2) / 2, 0.45 - r - 0.004), q, sc.set(0.014, top - 2.5, 0.004)));
      v.lines.setMatrixAt(i * 2 + 1, M.compose(D._v[0].set(x, 2.15, 0.45 - r - 0.012), q, sc.set(r * 0.9, 0.12, 0.004)));
    });
    v.lines.instanceMatrix.needsUpdate = true;
    v.lineCol = new THREE.Color();
    v.lineK = new Float32Array(PIPES.length);
    v.sacDv = { uLL: dev.u.uLL, uTint: rawCol(0.78, 0.72, 0.7), uAlpha: 0.6, uVeinC: rawCol(0.4, 0.95, 0.55), uVein: 0.8,
      uInnerC: rawCol(0.5, 1.0, 0.65), uInner: 0, uSeed: dev.seed % 11 };
    v.sac = [S.m.membB, S.m.membF].map((mat, i) => { const m = D._mesh(S.g.sphere, mat, v.sacDv, v.att); m.renderOrder = 8 + i; m.visible = false; return m; });
    v.sacTube = D._mesh(S.g.unitCyl, S.m.sinew, dev.u, v.att);
    v.sacTube.visible = false;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    sm.hum += (c01(st.hum) - sm.hum) * (1 - Math.exp(-f.dt * 1.5));
    sm.brk += (c01(st.brk) - sm.brk) * (1 - Math.exp(-f.dt * 1.5));
    dev.ph = (dev.ph + TAU * 0.4 * f.dt) % (TAU * 1000);
    const base = (0.12 + 0.88 * sm.hum) * dev.glowK * DP.pulseWave(dev.ph);
    for (let i = 0; i < PIPES.length; i++) {
      // a broken chord: each pipe dims and recovers on its own (slowly: flickerAt at half speed)
      const fl = 1 - sm.brk * (1 - DP.flickerAt(f.t * 0.5, dev.seed + i * 31));
      const k = clamp(base * fl * (0.9 + 0.1 * Math.sin(f.t * 0.7 + i)), 0, 2);
      const kk = v.lineK[i] = toward(v.lineK[i], k, 0.15);              // (the mouth's flare is 1.4 times this: still < 0.25 a frame)
      v.lines.setColorAt(i * 2, v.lineCol.setScalar(kk));
      v.lines.setColorAt(i * 2 + 1, v.lineCol.setScalar(kk * 1.4));
    }
    if (v.lines.instanceColor) v.lines.instanceColor.needsUpdate = true;
    const m = f.full && D._model(e);
    for (const s of v.sac) s.visible = !!m;
    v.sacTube.visible = !!m;
    if (!m) return;
    const sw = 1 + sm.hum * (0.35 + 0.25 * Math.sin(f.t * TAU * 0.45 + dev.seed));   // swelling with the hum (< 0.5 Hz)
    const throat = m.j.head.localToWorld(D._v[0].set(0, -0.3, -2.7));
    m.j.head.getWorldQuaternion(D._q);
    const r = 0.05 * sw;
    for (const s of v.sac) { s.position.copy(throat); s.quaternion.copy(D._q); s.scale.set(r * 1.25, r, r * 1.1); }
    v.sacDv.uInner = toward(v.sacDv.uInner, (0.15 + 0.4 * sm.hum) * dev.pwK, 0.2);
    D._span(v.sacTube, D._v[1].copy(throat).add(D._v[2].set(0, -0.02, 0)), D._toWorld(dev, D._v[3].set(0, 1.45, 0.2)), 0.014);
    D._raise(m, 0.18 + 0.25 * sm.hum * dev.pwK);
  },
};

// --- dynamo: a great wheel of black ribs and membrane turning about the axle, a coil at the hub throwing green arcs
const WHEEL_R = 3.5, WHEEL_W = 1.25, WHEEL_C = [0, 0.5, 0];
KIND.dynamo = {
  at: [0, -1.0, 0],
  low: -3.3,
  parts() {
    const chitin = [], bone = [], memb = [], stat = [], glow = [];
    const ax = [0, 0, Math.PI / 2];                                       // things round the axle (along x)
    for (const s of [1, -1]) {
      chitin.push(torus(WHEEL_R, 0.085, [s * WHEEL_W, 0, 0], [0, Math.PI / 2, 0], 6, 72));
      chitin.push(torus(0.55, 0.06, [s * WHEEL_W * 0.75, 0, 0], [0, Math.PI / 2, 0], 6, 16));
      for (let k = 0; k < 12; k++) {                                       // the spokes: ribs curving out to the rim
        const a = k / 12 * TAU, p = (r, da, x) => [s * x, Math.sin(a + da) * r, Math.cos(a + da) * r];
        chitin.push(tube([p(0.5, 0, WHEEL_W * 0.75), p(1.6, 0.06, WHEEL_W * 0.92), p(2.7, 0.1, WHEEL_W * 0.98), p(WHEEL_R - 0.04, 0.12, WHEEL_W)], 0.07, 0.035, { radial: 6 }));
      }
      for (let k = 0; k < 12; k += 2) {                                    // membrane stretched in every other bay
        const g = new THREE.RingGeometry(0.58, WHEEL_R - 0.06, 10, 2, k / 12 * TAU + 0.12, TAU / 12 - 0.02);
        uvm(g, 3, 3);
        memb.push(xf(g, [s * WHEEL_W * 0.97, 0, 0], [0, Math.PI / 2, 0]));
      }
    }
    for (let k = 0; k < 56; k++) {                                         // the tread inside the rim: bone slats
      const a = k / 56 * TAU;
      bone.push(cyl(0.035, 0.035, WHEEL_W * 2, 5, [0, Math.sin(a) * (WHEEL_R - 0.05), Math.cos(a) * (WHEEL_R - 0.05)], ax, false));
    }
    // the stator (not turning): the axle, its A-frames into the pit, the coils
    stat.push(cyl(0.16, 0.16, 3.3, 10, WHEEL_C, ax));
    for (const s of [1, -1]) {
      for (const z of [1.7, -1.7]) stat.push(tube([[s * 1.52, 0.5, 0], [s * 1.56, -1.4, z * 0.55], [s * 1.6, -3.3, z]], 0.09, 0.07, { radial: 7 }));
      stat.push(tube([[s * 1.6, -2.6, 1.4], [s * 1.62, -2.65, 0], [s * 1.6, -2.6, -1.4]], 0.05, 0.05));
      const pts = [];
      for (let i = 0; i <= 60; i++) { const a = i / 60 * TAU * 6; pts.push([s * (0.55 + 0.4 * i / 60), 0.5 + Math.sin(a) * 0.26, Math.cos(a) * 0.26]); }
      glow.push(tube(pts, 0.016, 0.016, { radial: 4, segs: 180 }));
      stat.push(cyl(0.2, 0.2, 0.46, 10, [s * 0.75, 0.5, 0], ax));
    }
    return { wheel: { chitin, bone }, memb: { memb }, base: { chitin: stat, glow } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.wheel = new THREE.Group();
    v.wheel.position.set(WHEEL_C[0], WHEEL_C[1], WHEEL_C[2]);
    v.grp.add(v.wheel);
    D._static(dev, v, 'wheel', v.wheel);
    v.membDv = { uLL: dev.u.uLL, uTint: rawCol(0.11, 0.12, 0.11), uAlpha: 0.78, uVeinC: rawCol(0.2, 0.55, 0.3), uVein: 0.3,
      uInnerC: rawCol(0.3, 1.0, 0.5), uInner: 0, uSeed: 3 };
    for (const [mat, ro] of [[S.m.membB, 8], [S.m.membF, 9]]) { const m = D._mesh(D._kg('dynamo').memb.memb, mat, v.membDv, v.wheel); m.renderOrder = ro; }
    // arcs: three at a time, each six short strokes of light, a new path every so often (fading in and out, never a flash)
    v.arcs = D._inst(S.g.unitCyl, S.m.glow, { uColor: dev.u.uGlowC, uI: 1 }, 32, v.att, true);   // (world space)
    v.arcT = [0.99, 0.74, 0.49, 0.24];
    v.arcPath = [0, 1, 2, 3].map(() => Array.from({ length: 9 }, () => new THREE.Vector3()));
    v.arcNew = [true, true, true, true];
    v.angle = 0;
    v.clack = 0;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm;
    sm.spin += (num(st.spin) - sm.spin) * (1 - Math.exp(-f.dt * 1.2));    // the wheel spins up and runs down
    const d = sm.spin * f.dt;
    v.angle += d;
    v.wheel.rotation.x = -(v.angle % TAU);                                 // (its bottom runs back under the walkers)
    v.clack = Math.min(4, v.clack + Math.abs(d) * 16 / TAU);              // sixteen ratchet teeth a turn (the sound's)
    v.act = toward(v.act || 0, clamp(Math.abs(sm.spin) / 0.6) * dev.glowK, 0.05);   // (smoothed: the arcs never jump with the power)
    const act = v.act;
    v.membDv.uInner = toward(v.membDv.uInner, 0.08 * act, 0.2);
    v.arcs.visible = f.full;
    if (!f.full) return;
    const M = D._m, col = D._col;
    let n = 0;
    for (let a = 0; a < 4; a++) {
      v.arcT[a] += f.dt / 0.9;
      if (v.arcT[a] >= 1 || v.arcNew[a]) {                                  // a new arc from the coil to the frame
        v.arcT[a] %= 1;
        v.arcNew[a] = false;
        // from the coil to a leg of the A-frame or the wheel's hub ring - both outside the axle block, which hides anything within
        const s = Math.random() < 0.5 ? 1 : -1, ang = Math.random() * TAU, t = 0.08 + Math.random() * 0.35, b = Math.random() * TAU;
        const p0 = [s * (0.6 + Math.random() * 0.33), 0.5 + Math.sin(ang) * 0.27, Math.cos(ang) * 0.27];
        const p1 = Math.random() < 0.55 ? [s * (1.52 + 0.04 * t), 0.5 - 1.9 * t, (Math.random() < 0.5 ? 1 : -1) * 0.94 * t]
          : [s * WHEEL_W * 0.75, 0.5 + Math.sin(b) * 0.55, Math.cos(b) * 0.55];
        const pts = v.arcPath[a];
        for (let i = 0; i <= 8; i++) {
          const t = i / 8, j = Math.sin(t * Math.PI) * 0.2;
          D._toWorld(dev, pts[i].set(p0[0] + (p1[0] - p0[0]) * t + (Math.random() - 0.5) * j, p0[1] + (p1[1] - p0[1]) * t + (Math.random() - 0.5) * j,
            p0[2] + (p1[2] - p0[2]) * t + (Math.random() - 0.5) * j));
        }
      }
      const env = Math.sin(v.arcT[a] * Math.PI) ** 2 * (0.3 + 0.7 * act);    // in and out over 0.9 s: smooth
      const pts = v.arcPath[a];
      for (let i = 0; i < 8; i++) {
        D._spanM(M, pts[i], pts[i + 1], 0.022);
        v.arcs.setMatrixAt(n, M);
        v.arcs.setColorAt(n, col.setScalar(env * 2.2));
        n++;
      }
    }
    v.arcs.count = n;
    v.arcs.instanceMatrix.needsUpdate = true;
    if (v.arcs.instanceColor) v.arcs.instanceColor.needsUpdate = true;
  },
};

// --- maw: an arch of fused ribs like a jaw (3 wide, 4 high), feelers sweeping when busy, a throat of pale light
const ARCH = (z, k = 1) => [[-1.45, 0, z], [-1.52 * k, 1.3, z], [-1.25 * k, 2.7, z], [-0.62 * k, 3.7, z], [0, 4.0, z], [0.62 * k, 3.7, z], [1.25 * k, 2.7, z],
  [1.52 * k, 1.3, z], [1.45, 0, z]];
const archAt = (z, t, k = 1) => { const c = new THREE.CatmullRomCurve3(ARCH(z, k).map(V3), false, 'centripetal'); return c.getPointAt(t); };
KIND.maw = {
  at: [0, 1.8, 0],
  parts() {
    const bone = [], chitin = [], flesh = [];
    const thin = (t) => 0.1 * (1 - 0.45 * Math.sin(t * Math.PI));
    [[0.46, 1.06, bone], [0.23, 1.0, chitin], [0.0, 0.97, chitin], [-0.23, 1.0, chitin], [-0.46, 1.06, bone]].forEach(([z, k, list]) => {
      list.push(tube(ARCH(z, k), thin, 0, { radial: 8, knot: list === bone ? 0.35 : 0, segs: 60 }));
    });
    for (let i = 1; i < 16; i++) {                                         // teeth along the inside of the front arch
      if (i === 8) continue;
      const t = i / 16, p = archAt(-0.46, t, 1.06), q = archAt(-0.46, t + 0.01, 1.06);
      const dir = new THREE.Vector3(q.y - p.y, -(q.x - p.x), 0).normalize();   // inward, across the arch
      const tip = p.clone().addScaledVector(dir, 0.26 + 0.08 * Math.sin(i * 1.7));
      bone.push(tube([[p.x, p.y, -0.48], [tip.x, tip.y, -0.52]], 0.045, 0.004, { radial: 5 }));
    }
    for (const s of [1, -1]) chitin.push(box(0.36, 0.1, 1.1, [s * 1.45, 0.05, 0]));
    flesh.push(tube(ARCH(0.5, 1.0), 0.06, 0.06, { radial: 6, segs: 60 }));
    return { base: { bone, chitin, flesh } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.throatDv = { uColor: rawCol(0.82, 0.95, 0.88), uI: 0 };
    v.throat = D._mesh(S.g.quad, S.m.glowSoft, v.throatDv, v.grp);
    v.throat.position.set(0, 1.85, 0.47);
    v.throat.scale.set(3.6, 4.6, 1);
    v.throat.rotation.y = Math.PI;
    v.scanDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.scan = D._mesh(S.g.unitBox, S.m.glow, v.scanDv, v.grp);
    v.sheetDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.sheet = D._mesh(S.g.quad, S.m.glowSoft, v.sheetDv, v.grp);
    // fourteen feelers hanging from the middle rib, four segments each
    v.feel = D._inst(S.g.unitCyl, S.m.sinew, dev.u, 14 * 5, v.att);
    v.roots = [];
    for (let i = 0; i < 14; i++) v.roots.push(archAt(0.0, 0.12 + i / 13 * 0.76, 0.97));
    v.busy = 0;
  },
  frame(D, dev, v, f) {
    const st = dev.st;
    v.busy += ((st.busy ? 1 : 0) - v.busy) * (1 - Math.exp(-f.dt * 1.5));
    dev.ph = (dev.ph + TAU * (0.2 + 0.3 * v.busy) * f.dt) % (TAU * 1000);
    v.throatDv.uI = toward(v.throatDv.uI, (0.18 + 0.32 * v.busy) * dev.pwK * DP.pulseWave(dev.ph), 0.2);
    // the scan: a band of light passing slowly up and down through the arch while it works
    const sy = 0.2 + 1.8 * (0.5 - 0.5 * Math.cos(f.t * 0.9));
    const sw = 2.7 * clamp(1 - Math.pow(sy / 3.9, 3));
    v.scan.position.set(0, sy, 0);
    v.scan.scale.set(sw, 0.012, 0.012);
    v.sheet.position.set(0, sy, 0);
    v.sheet.rotation.x = -Math.PI / 2;
    v.sheet.scale.set(sw * 1.1, 1.0, 1);
    v.scanDv.uI = toward(v.scanDv.uI, 1.2 * v.busy * dev.glowK, 0.2);
    v.sheetDv.uI = toward(v.sheetDv.uI, 0.18 * v.busy * dev.glowK, 0.2);
    v.feel.visible = f.full;
    if (!f.full) return;
    const M = D._m, a = D._v[0], b = D._v[1], dir = D._v[2];
    let n = 0;
    for (let i = 0; i < v.roots.length; i++) {
      const r = v.roots[i];
      a.copy(r);
      // hanging down and in toward the passage; sweeping (when busy) as a wave running along the jaw
      const sweep = Math.sin(f.t * 2.2 - i * 0.55) * 0.55 * v.busy + Math.sin(f.t * 0.6 + i * 1.3) * 0.06;
      const inward = -Math.sign(r.x || 1);
      for (let s = 0; s < 5; s++) {
        const ang = -Math.PI / 2 + inward * (0.2 + 0.1 * s) + sweep * (s + 1) / 5;
        dir.set(Math.cos(ang), Math.sin(ang), Math.sin(f.t * 1.7 + i + s * 0.6) * 0.45 * v.busy).normalize();
        b.copy(a).addScaledVector(dir, 0.24 - s * 0.025);
        D._spanM(M, D._toWorld(dev, D._v[3].copy(a)), D._toWorld(dev, D._v[4].copy(b)), 0.028 - s * 0.005);
        v.feel.setMatrixAt(n++, M);
        a.copy(b);
      }
    }
    v.feel.instanceMatrix.needsUpdate = true;
  },
};

// --- echo: a tall bell of dark glass over her, kneeling; a ribbed probe at her throat
const BELL = [[0.7, 0.04], [0.69, 0.5], [0.64, 1.3], [0.56, 1.75], [0.42, 2.02], [0.24, 2.16], [0.0, 2.2]];
KIND.echo = {
  at: [0, 1.0, 0],
  parts() {
    const chitin = [];
    chitin.push(torus(0.72, 0.065, [0, 0.07, 0], [Math.PI / 2, 0, 0], 7, 36));
    chitin.push(cyl(0.2, 0.27, 0.16, 12, [0, 2.21, 0]));
    chitin.push(tube([[0, 2.29, 0], [0, 2.45, 0.02], [0.05, 2.6, 0.1]], 0.05, 0.015));
    for (let k = 0; k < 8; k++) {                                          // ribs running down the outside of the glass
      const a = k / 8 * TAU + 0.2;
      chitin.push(tube(BELL.slice(0, 6).map(([r, y]) => [Math.cos(a) * (r + 0.02), y, Math.sin(a) * (r + 0.02)]), 0.022, 0.03, { radial: 5 }));
    }
    return { base: { chitin } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.bellDv = { uLL: dev.u.uLL, uTint: rawCol(0.012, 0.03, 0.03), uAlpha: 0.55, uMistC: rawCol(0.4, 0.75, 0.6), uMist: 0 };
    for (const [mat, ro] of [[S.m.glassB, 8], [S.m.glassF, 9]]) { const m = D._mesh(S.g.bell, mat, v.bellDv, v.grp); m.renderOrder = ro; }
    v.voiceDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.voice = D._mesh(S.g.ring, S.m.glow, v.voiceDv, v.grp);
    v.voiceT = 0;
    v.probe = D._inst(S.g.unitCyl, S.m.chitin, dev.u, 3, v.att);
    v.probe.visible = false;
  },
  frame(D, dev, v, f) {
    const st = dev.st, e = f.occ[0], on = !!(st.on && e);
    // her voice kept: a faint ring of light rising through the glass while she is made to speak
    v.voiceT = (v.voiceT + f.dt / 2.4) % 1;
    const y = 0.3 + v.voiceT * 1.7;
    let r = 0.7;
    for (let i = 1; i < BELL.length; i++) if (BELL[i][1] >= y) { const a = BELL[i - 1], b = BELL[i]; r = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]); break; }
    v.voice.position.set(0, y, 0);
    v.voice.scale.setScalar(r - 0.01);
    v.voiceDv.uI = toward(v.voiceDv.uI, on ? 0.5 * Math.sin(v.voiceT * Math.PI) * dev.glowK : 0, 0.2);
    v.bellDv.uMist = toward(v.bellDv.uMist, on ? 0.18 : 0.05, 0.01);
    const m = f.full && D._model(e);
    v.probe.visible = !!m;
    if (!m) return;
    const M = D._m;
    const tip = m.j.head.localToWorld(D._v[0].set(0, -0.4, -3.1));
    const base = D._toWorld(dev, D._v[1].set(0, 2.12, 0));
    const elbow = D._ik(base, tip, 0.7, 0.7, D._toWorldDir(dev, D._v[2].set(0, 0, -1)), D._v[3]);
    D._spanM(M, base, elbow, 0.04); v.probe.setMatrixAt(0, M);
    D._spanM(M, elbow, tip, 0.032); v.probe.setMatrixAt(1, M);
    const end = D._v[4].copy(tip).sub(elbow).normalize().multiplyScalar(0.09).add(tip);
    D._spanM(M, tip, end, 0.045); v.probe.setMatrixAt(2, M);
    v.probe.instanceMatrix.needsUpdate = true;
  },
};

// --- vine: a thick glistening vine hanging from the ceiling, pale weeping pods at its end, over a chitin basin
const VINE = [[0, 0, 0], [0.09, -0.5, 0.05], [-0.07, -1.0, -0.04], [0.08, -1.6, 0.03], [-0.03, -2.1, -0.02], [0, -2.42, 0]];
KIND.vine = {
  at: [0, -1.8, 0],
  low: -2.6,
  parts() {
    const sinew = [], flesh = [];
    sinew.push(tube(VINE, 0.12, 0.075, { radial: 9 }));
    const coil = [], curve = new THREE.CatmullRomCurve3(VINE.map(V3));
    for (let i = 0; i <= 40; i++) {
      const t = i / 40, a = t * TAU * 5, c = curve.getPointAt(Math.min(0.97, t));
      const r = 0.12 + (0.075 - 0.12) * t + 0.02;
      coil.push([c.x + Math.cos(a) * r, c.y, c.z + Math.sin(a) * r]);
    }
    flesh.push(tube(coil, 0.02, 0.011, { radial: 5 }));
    flesh.push(sph(0.13, [0, -2.42, 0], [1, 0.7, 1], 10, 7));
    return { sway: { sinew, flesh } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.sway = new THREE.Group();
    v.grp.add(v.sway);
    D._static(dev, v, 'sway', v.sway);
    v.podDv = { uLL: dev.u.uLL, uTint: rawCol(0.86, 0.85, 0.74), uAlpha: 0.82, uVeinC: rawCol(0.6, 0.72, 0.5), uVein: 0.3,
      uInnerC: rawCol(0.75, 0.9, 0.62), uInner: 0, uSeed: dev.seed % 7 };
    v.pods = D._inst(S.g.pod, S.m.membF, v.podDv, 6, v.sway, true);
    v.pods.renderOrder = 9;
    v.podAt = [];
    const r = seeded(dev.seed);
    for (let k = 0; k < 6; k++) {
      const a = k / 6 * TAU + r() * 0.5;
      v.podAt.push({ p: new THREE.Vector3(Math.cos(a) * 0.11, -2.46 - r() * 0.1, Math.sin(a) * 0.11), q: new THREE.Quaternion().setFromUnitVectors(UP,
        new THREE.Vector3(-Math.cos(a) * 0.22, 1, -Math.sin(a) * 0.22).normalize()), s: 0.8 + r() * 0.4 });
    }
    // drops weeping from the pods into the basin, and the basin itself on the floor below (found when built)
    v.dropDv = { uColor: rawCol(0.75, 0.85, 0.62), uI: 0.7, uSize: 0.035 };
    v.drops = D._points(8, v.dropDv, v.grp, dev.seed);
    v.dropT = v.drops.userData.t = new Float32Array(8).map(() => Math.random());
    const floor = D._floorBelow(dev, 2, 9);
    v.floorY = floor;
    v.basin = new THREE.Group();
    v.basin.position.set(0, floor, 0);
    v.grp.add(v.basin);
    D._mesh(S.g.basin, S.m.chitin, dev.u, v.basin);
    D._mesh(S.g.basinRim, S.m.bone, dev.u, v.basin);
    const gel = D._mesh(S.g.disc, S.m.membF, { uLL: dev.u.uLL, uTint: rawCol(0.42, 0.5, 0.36), uAlpha: 0.85, uVeinC: rawCol(0.5, 0.6, 0.4), uVein: 0.1,
      uInnerC: rawCol(0.5, 0.7, 0.4), uInner: 0.05, uSeed: 2 }, v.basin);
    gel.rotation.x = -Math.PI / 2;
    gel.position.y = 0.2;
    gel.scale.setScalar(0.47);
    v.podKey = '';
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm;
    sm.pods += (c01(st.pods, 0.5) - sm.pods) * (1 - Math.exp(-f.dt * 1.2));
    v.sway.rotation.set(Math.sin(f.t * TAU / 9 + dev.seed) * 0.025, 0, Math.cos(f.t * TAU / 11 + dev.seed) * 0.02);
    const key = sm.pods.toFixed(2);
    if (key !== v.podKey) {
      v.podKey = key;
      const M = D._m, sc = D._v[5];
      v.podAt.forEach((p, i) => {
        const s = (0.45 + 0.6 * sm.pods) * p.s;
        v.pods.setMatrixAt(i, M.compose(p.p, p.q, sc.set(s, s, s)));
      });
      v.pods.instanceMatrix.needsUpdate = true;
    }
    dev.ph = (dev.ph + TAU * 0.25 * f.dt) % (TAU * 1000);
    v.podDv.uInner = toward(v.podDv.uInner, 0.12 * sm.pods * dev.pwK * DP.pulseWave(dev.ph), 0.2);
    // drops: more of them the fuller the pods; each falls from a pod to the gel
    v.drops.visible = f.full;
    if (!f.full) return;
    const pos = v.drops.geometry.attributes.position, col = v.drops.geometry.attributes.color;
    const fall = Math.max(0.1, -2.55 - (v.floorY + 0.2));
    for (let i = 0; i < 8; i++) {
      v.dropT[i] += f.dt * (0.15 + 0.6 * sm.pods) / Math.sqrt(fall);
      if (v.dropT[i] >= 1) v.dropT[i] -= 1;
      const t = v.dropT[i], on = i < 2 + Math.round(6 * sm.pods);
      const p = v.podAt[i % 6].p;
      pos.setXYZ(i, p.x * 0.9, -2.55 - t * t * fall, p.z * 0.9);
      const k = on ? Math.sin(Math.min(1, t * 1.2) * Math.PI) : 0;
      col.setXYZ(i, k, k, k);
    }
    pos.needsUpdate = col.needsUpdate = true;
  },
};

// --- skin vat: a vat of murky fluid on the anchor, a pale empty husk hanging in it, growing (indistinct: no detail)
KIND.skinvat = {
  at: [0, 2.0, 0],
  parts() {
    const chitin = [], bone = [];
    chitin.push(cyl(0.52, 0.55, 0.12, 16, [0, 1.06, 0]));
    chitin.push(torus(0.5, 0.04, [0, 1.13, 0], [Math.PI / 2, 0, 0], 6, 24));
    chitin.push(cyl(0.54, 0.5, 0.16, 16, [0, 2.93, 0]));
    for (let k = 0; k < 6; k++) {
      const a = k / 6 * TAU;
      chitin.push(tube([[Math.cos(a) * 0.5, 1.12, Math.sin(a) * 0.5], [Math.cos(a) * 0.53, 2.0, Math.sin(a) * 0.53], [Math.cos(a) * 0.5, 2.86, Math.sin(a) * 0.5]], 0.028, 0.028));
    }
    for (let k = 0; k < 3; k++) {
      const a = k / 3 * TAU + 0.5;
      chitin.push(tube([[Math.cos(a) * 0.25, 3.0, Math.sin(a) * 0.25], [Math.cos(a) * 0.3, 3.3, Math.sin(a) * 0.3], [Math.cos(a) * 0.55, 3.45, Math.sin(a) * 0.55]], 0.045, 0.045));
    }
    bone.push(tube([[0, 2.86, 0], [0, 2.74, 0], [0.04, 2.66, 0], [0.0, 2.62, 0]], 0.02, 0.012));
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    // the husk: a few pale, soft shapes (head, a long sack of a body, limp arms and legs), drawn first so the fluid veils it
    v.husk = new THREE.Group();
    v.husk.position.set(0, 2.62, 0);
    v.grp.add(v.husk);
    v.huskDv = { uLL: dev.u.uLL, uTint: rawCol(0.9, 0.84, 0.78), uAlpha: 0.7, uVeinC: rawCol(0.7, 0.55, 0.55), uVein: 0.2,
      uInnerC: rawCol(0.75, 0.95, 0.8), uInner: 0.1, uSeed: dev.seed % 9 };
    for (const [p, s] of [[[0, -0.1, 0], [0.075, 0.09, 0.075]], [[0, -0.55, 0], [0.13, 0.36, 0.08]], [[-0.17, -0.5, 0], [0.035, 0.3, 0.035]],
      [[0.17, -0.5, 0], [0.035, 0.3, 0.035]], [[-0.07, -1.18, 0], [0.045, 0.36, 0.04]], [[0.07, -1.18, 0], [0.045, 0.36, 0.04]]]) {
      const m = D._mesh(S.g.sphere, S.m.membF, v.huskDv, v.husk);
      m.position.set(p[0], p[1], p[2]); m.scale.set(s[0], s[1], s[2]);
      m.renderOrder = 6;
    }
    v.fluidDv = { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.2, 0.13), uAlpha: 0.26, uMistC: rawCol(0.42, 0.5, 0.33), uMist: 0.42 };
    const fl = D._mesh(S.g.vatFluid, S.m.glassF, v.fluidDv, v.grp);
    fl.renderOrder = 7;
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.04, 0.09, 0.07), uAlpha: 0.12, uMistC: rawCol(0.4, 0.5, 0.3), uMist: 0 };
    for (const [mat, ro] of [[S.m.glassB, 8], [S.m.glassF, 9]]) { const m = D._mesh(S.g.vatGlass, mat, v.glassDv, v.grp); m.renderOrder = ro; }
    v.glowDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.glow = D._mesh(S.g.quad, S.m.glowSoft, v.glowDv, v.grp);
    v.glow.position.set(0, 1.2, 0); v.glow.rotation.x = -Math.PI / 2; v.glow.scale.setScalar(0.9);
  },
  frame(D, dev, v, f) {
    const sm = dev.sm;
    sm.grow += (c01(dev.st.grow) - sm.grow) * (1 - Math.exp(-f.dt * 1.0));
    const g = 0.25 + 0.75 * sm.grow;
    v.husk.scale.set(g, g, g);
    v.husk.rotation.y = Math.sin(f.t * 0.12 + dev.seed) * 0.35;
    v.huskDv.uAlpha = 0.35 + 0.45 * sm.grow;
    dev.ph = (dev.ph + TAU * 0.2 * f.dt) % (TAU * 1000);
    v.glowDv.uI = toward(v.glowDv.uI, 0.35 * dev.glowK * DP.pulseWave(dev.ph), 0.2);
  },
};

// --- rest: a ribbed niche glowing faintly; nexus: the Cantor's dais, a slowly turning ring of glyphs
KIND.rest = {
  at: [0, 1.1, 0.2],
  ownGlow: true,
  parts() {
    const chitin = [], flesh = [], glow = [];
    for (let k = 0; k <= 6; k++) {
      const a = k / 6 * Math.PI, c = Math.cos(a), s = Math.sin(a);
      chitin.push(tube([[c * 0.62, 0, 0.1 + s * 0.42], [c * 0.66, 1.3, 0.14 + s * 0.44], [c * 0.5, 2.15, 0.2 + s * 0.36], [c * 0.2, 2.48, 0.3 + s * 0.2], [0, 2.54, 0.38]],
        0.05, 0.03, { radial: 6 }));
    }
    flesh.push(cyl(0.6, 0.62, 2.4, 14, [0, 1.2, 0.12], [0, 0, 0], true, -(Math.PI - 0.5) / 2, Math.PI - 0.5));
    for (const x of [-0.28, 0, 0.28]) glow.push(tube([[x, 0.15, 0.62], [x * 1.1, 1.0, 0.64], [x * 0.9, 1.9, 0.56]], 0.012, 0.008, { radial: 4 }));
    return { base: { chitin, flesh, glow } };
  },
  build(D, dev, v) {},
  frame(D, dev, v, f) {
    dev.ph = (dev.ph + TAU * 0.15 * f.dt) % (TAU * 1000);
    v.gdv.uI = toward(v.gdv.uI, 0.45 * dev.glowK * DP.pulseWave(dev.ph), 0.2);
  },
};
KIND.nexus = {
  at: [0, 0.8, 0],
  parts() {
    const chitin = [], bone = [];
    chitin.push(cyl(1.25, 1.32, 0.26, 28, [0, 0.13, 0]));
    bone.push(torus(1.25, 0.035, [0, 0.26, 0], [Math.PI / 2, 0, 0], 6, 40));
    bone.push(torus(0.92, 0.025, [0, 0.265, 0], [Math.PI / 2, 0, 0], 6, 36));
    for (let k = 0; k < 8; k++) {
      const a = k / 8 * TAU;
      bone.push(tube([[Math.cos(a) * 0.32, 0.27, Math.sin(a) * 0.32], [Math.cos(a + 0.1) * 0.62, 0.275, Math.sin(a + 0.1) * 0.62], [Math.cos(a) * 0.9, 0.27, Math.sin(a) * 0.9]], 0.022, 0.016, { radial: 5 }));
      chitin.push(tube([[Math.cos(a) * 1.3, 0.0, Math.sin(a) * 1.3], [Math.cos(a) * 1.5, 0.0, Math.sin(a) * 1.5]], 0.05, 0.01, { radial: 5 }));
    }
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.ring = D._mesh(S.g.glyphBand, S.m.tex, v.ringDv = { uTex: S.tex.glyphs, uCell: new THREE.Vector4(0, 0, 3, 1), uColor: dev.u.uGlowC, uI: 0, uPane: 0 }, v.grp);
    v.ring.position.y = 1.55;
    v.floor = D._mesh(S.g.glyphDisc, S.m.tex, v.floorDv = { uTex: S.tex.glyphs, uCell: new THREE.Vector4(0, 0, 2, 1), uColor: dev.u.uGlowC, uI: 0, uPane: 0 }, v.grp);
    v.floor.position.y = 0.275;
  },
  frame(D, dev, v, f) {
    v.ring.rotation.y += f.dt * 0.12;
    v.floor.rotation.y -= f.dt * 0.07;
    dev.ph = (dev.ph + TAU * 0.25 * f.dt) % (TAU * 1000);
    const k = dev.glowK * DP.pulseWave(dev.ph);
    v.ringDv.uI = toward(v.ringDv.uI, 0.9 * k, 0.2);
    v.floorDv.uI = toward(v.floorDv.uI, 0.6 * k, 0.2);
  },
};

export const DEVICE_KINDS = Object.keys(KIND);

// ------------------------------------------------------------------------------------------------- the manager
export class DeviceVisuals {
  constructor(game, hub) {
    this.game = game;
    this.hub = hub;
    this.devs = new Map();             // 'x,y,z' -> a device as this browser knows it (and its visuals once built)
    this.beltChunks = new Map();       // 'cx,cz' -> the belts of a chunk and their tread
    this.gullets = new Map();          // 'x,y,z' -> a gullet
    this.time = 0;
    this.frameN = 0;
    this._valT = 0;
    this._sndT = 0;
    this._errs = new Map();
    this.disposed = false;
    this._occ = new Map();             // anchor key -> the people held there (this frame)
    this._kgeo = {};                   // kind -> part -> material -> geometry (shared by every device of the kind)
    this._v = Array.from({ length: 8 }, () => new THREE.Vector3());
    this._q = new THREE.Quaternion();
    this._m = new THREE.Matrix4();
    this._col = new THREE.Color();
    this._ids();
    this.group = new THREE.Group();
    this.group.name = 'hollow-devices';
    if (game.scene) game.scene.add(this.group);
    this._makeShared();
    this._onBlock = this._onBlock.bind(this);
    if (game.world && game.world.listeners) game.world.listeners.push(this._onBlock);
    this._offChunk = game.on ? game.on('chunk', (c) => this.onChunk(c)) : null;
    if (game.world && game.world.chunks) for (const c of game.world.chunks.values()) this.onChunk(c);
  }

  // the block ids: the device anchors (hdev_<kind>, kinds this browser can draw), the belt, the gullet
  _ids() {
    const reg = (this.game.reg && this.game.reg.blocks) || [];
    this.kindOf = new Map();
    this.cls = new Uint8Array(Math.max(1, reg.length));
    this.beltId = this.gulletId = -1;
    reg.forEach((b, i) => {
      if (!b || typeof b.name !== 'string') return;
      if (b.name.startsWith('hdev_') && KIND[b.name.slice(5)] && Object.prototype.hasOwnProperty.call(KIND, b.name.slice(5))) { this.kindOf.set(i, b.name.slice(5)); this.cls[i] = 1; }
      else if (b.name === 'hollow_belt') { this.beltId = i; this.cls[i] = 2; }
      else if (b.name === 'hollow_gullet') { this.gulletId = i; this.cls[i] = 3; }
    });
  }

  // ---------------------------------------------------------------------------------------------- shared assets
  _makeShared() {
    const S = this.S = { m: {}, g: {}, tex: {} };
    const U = this.U = { uTime: { value: 0 }, uDaylight: { value: 1 }, uMinLight: { value: 0.05 }, uFogNear: { value: 60 }, uFogFar: { value: 110 },
      uHaze: { value: 0.002 }, uCut: { value: 9999 }, uAmbColor: { value: rawCol(0.5, 0.55, 0.62) }, uSunColor: { value: rawCol(0.6, 0.57, 0.52) },
      uSunDir: { value: new THREE.Vector3(0.3, 0.9, 0.2).normalize() }, uFogColor: { value: rawCol(0.6, 0.7, 0.8) }, uPx: { value: 500 } };
    const mk = (frag, per, o = {}) => {
      const uniforms = Object.assign({}, U, o.fixed || {});
      for (const k in per) uniforms[k] = { value: per[k] };
      const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: o.vert || VERT, fragmentShader: frag, uniforms,
        transparent: !!o.transparent, depthWrite: o.depthWrite !== undefined ? o.depthWrite : !o.transparent, blending: o.blending || THREE.NormalBlending,
        side: o.side !== undefined ? o.side : THREE.FrontSide });
      m.userData.per = per;
      return m;
    };
    const ll = () => new THREE.Vector3(1, 0, 1);
    const lit = (base, pat, rib, gloss, side = THREE.FrontSide) => mk(LIT_FRAG, { uLL: ll(), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0 },
      { fixed: { uBase: { value: rawCol(...base) }, uPat: { value: pat }, uRib: { value: rib }, uGloss: { value: gloss } }, side });
    S.m.chitin = lit([0.06, 0.07, 0.065], 0, 9, 1.0, THREE.DoubleSide);
    S.m.bone = lit([0.8, 0.76, 0.66], 1, 20, 0.15, THREE.DoubleSide);
    S.m.flesh = lit([0.38, 0.12, 0.17], 2, 6, 0.55, THREE.DoubleSide);
    S.m.metal = lit([0.085, 0.095, 0.1], 3, 4, 0.6);
    S.m.sinew = lit([0.27, 0.29, 0.25], 4, 7, 1.2, THREE.DoubleSide);
    S.m.throat = lit([0.32, 0.1, 0.13], 5, 1, 0.6);
    S.m.resin = lit([0.5, 0.3, 0.09], 6, 9, 0.7);
    const add = { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false };
    S.m.glow = mk(GLOW_FRAG, { uColor: hexCol(HIVE_GLOW), uI: 0 }, Object.assign({ fixed: { uSoft: { value: 0 } }, side: THREE.DoubleSide }, add));
    S.m.glowSoft = mk(GLOW_FRAG, { uColor: hexCol(HIVE_GLOW), uI: 0 }, Object.assign({ fixed: { uSoft: { value: 1 } }, side: THREE.DoubleSide }, add));
    const glassPer = () => ({ uLL: ll(), uTint: rawCol(0.05, 0.15, 0.1), uAlpha: 0.2, uMistC: rawCol(1, 0.6, 0.2), uMist: 0 });
    S.m.glassB = mk(GLASS_FRAG, glassPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.BackSide });
    S.m.glassF = mk(GLASS_FRAG, glassPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.FrontSide });
    const membPer = () => ({ uLL: ll(), uTint: rawCol(0.5, 0.5, 0.45), uAlpha: 0.6, uVeinC: rawCol(0.5, 0.1, 0.1), uVein: 0.5, uInnerC: rawCol(1, 1, 1), uInner: 0, uSeed: 0 });
    S.m.membB = mk(MEMB_FRAG, membPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.BackSide });
    S.m.membF = mk(MEMB_FRAG, membPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.FrontSide });
    S.m.gland = mk(GLAND_FRAG, { uFlow: 0, uI: 1 }, { transparent: true });
    const resinPer = () => ({ uLL: ll(), uFace: new THREE.Vector4(0, 0, 0, 0), uHole: new THREE.Vector3(0.12, 0.16, 0.12), uGrow: 0, uSeed: 0, uI: 1,
      uVeinC: rawCol(0.8, 1, 0.85) });
    S.m.resinB = mk(RESIN_FRAG, resinPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.BackSide });
    S.m.resinF = mk(RESIN_FRAG, resinPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.FrontSide });
    S.m.cryst = mk(CRYST_FRAG, { uLL: ll(), uColor: rawCol(1, 1, 1), uI: 0.6 });
    S.m.tread = mk(TREAD_FRAG, { uLL: ll(), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0, uScroll: 0 }, { side: THREE.FrontSide });
    S.tex.panes = paneAtlas();
    S.tex.glyphs = glyphStrip();
    if (S.tex.glyphs) S.tex.glyphs.wrapS = THREE.RepeatWrapping;
    S.m.tex = mk(TEX_FRAG, { uTex: S.tex.panes, uCell: new THREE.Vector4(0, 0, 1, 1), uColor: hexCol(HIVE_GLOW), uI: 0, uPane: 0 },
      Object.assign({ side: THREE.DoubleSide }, add));
    S.m.pts = mk(PTS_FRAG, { uColor: rawCol(1, 1, 1), uI: 0, uSize: 0.05 }, Object.assign({ vert: PTS_VERT }, add));
    // shared shapes (unit sizes: scaled per use)
    S.g.sphere = new THREE.SphereGeometry(1, 16, 12);
    S.g.quad = new THREE.PlaneGeometry(1, 1);
    S.g.pane = new THREE.PlaneGeometry(0.22, 0.22);
    S.g.disc = new THREE.CircleGeometry(1, 24);
    S.g.unitCyl = new THREE.CylinderGeometry(1, 1, 1, 8, 1, true);
    S.g.openCyl = new THREE.CylinderGeometry(1, 1, 1, 14, 1, true);
    S.g.unitBox = new THREE.BoxGeometry(1, 1, 1);
    S.g.ring = new THREE.TorusGeometry(1, 0.06, 5, 24).rotateX(Math.PI / 2);
    S.g.gem = new THREE.OctahedronGeometry(1, 0).scale(0.72, 1, 0.72);
    S.g.crystal = merge([cyl(0.5, 0.5, 0.75, 6, [0, 0.375, 0]), cyl(0, 0.5, 0.25, 6, [0, 0.875, 0])]);
    S.g.lid = cyl(0.42, 0.42, 2.0, 24, [0, 0, 0], [-Math.PI / 2, 0, 0], true, -Math.PI / 2, Math.PI);
    S.g.podCap = cyl(0.44, 0.44, 0.05, 16, [0, 0, 0], [-Math.PI / 2, 0, 0], false, -Math.PI / 2, Math.PI);
    // the breathing mask, in metres for a head of nominal size, its front toward -z: a ribbed half shell over nose and mouth
    S.g.mask = merge([
      xf(uvm(new THREE.SphereGeometry(1, 14, 10, Math.PI, Math.PI), 0.4, 0.3), [0, 0, 0], [0, 0, 0], [0.105, 0.075, 0.06]),
      ...[-0.035, 0, 0.035].map((y) => {
        const r = Math.sqrt(Math.max(0.05, 1 - (y / 0.075) ** 2));
        return xf(torus(1, 0.09, [0, 0, 0], [-Math.PI / 2, 0, 0], 4, 14, Math.PI), [0, y, 0], [0, 0, 0], [0.108 * r, 1, 0.064 * r]).scale(1, 0.09, 1).translate(0, y - y * 0.09, 0);
      }),
      cyl(0.016, 0.02, 0.05, 8, [-0.07, -0.01, -0.03], [0, 0, Math.PI / 2 - 0.3]),
    ]);
    S.g.lens = merge([torus(0.085, 0.012, [0, 0, 0], [0, 0, 0], 6, 20)]).scale(1.3, 0.75, 1);
    S.g.lensGlow = torus(0.085, 0.004, [0, 0, -0.012], [0, 0, 0], 4, 24).scale(1.22, 0.68, 1);
    S.g.cocoon = xf(lathe(COCOON, 24), [0, 0, 0], [0, 0, 0], [1, 1, 0.88]);
    S.g.chrys = lathe(CHRYS, 20);
    S.g.bell = lathe(BELL, 28);
    S.g.pod = lathe([[0, 0.02], [0.04, 0.0], [0.085, -0.06], [0.1, -0.13], [0.085, -0.2], [0.045, -0.245], [0, -0.26]], 12);
    S.g.basin = lathe([[0, 0.02], [0.4, 0.04], [0.52, 0.12], [0.56, 0.26], [0.5, 0.24], [0.44, 0.14], [0, 0.12]], 18);
    S.g.basinRim = torus(0.54, 0.03, [0, 0.26, 0], [Math.PI / 2, 0, 0], 6, 28);
    S.g.vatGlass = cyl(0.47, 0.47, 1.74, 24, [0, 1.99, 0], [0, 0, 0], true);
    S.g.vatFluid = cyl(0.44, 0.44, 1.55, 24, [0, 1.9, 0]);
    S.g.glyphBand = cyl(1.05, 1.05, 0.3, 48, [0, 0, 0], [0, 0, 0], true);
    S.g.glyphDisc = new THREE.RingGeometry(0.42, 0.82, 48, 1).rotateX(-Math.PI / 2);
    S.g.tread = new THREE.PlaneGeometry(0.96, 1).rotateX(-Math.PI / 2);
    S.g.lips = torus(0.33, 0.085, [0, 0, 0], [Math.PI / 2, 0, 0], 8, 24);
    S.g.throatDisc = new THREE.CircleGeometry(0.34, 24).rotateX(-Math.PI / 2);
    // the panes' and glyphs' cells in texture space: a pane is 1/8 of the atlas; the band wraps three glyph strips round
    const gb = S.g.glyphBand.attributes.uv;
    for (let i = 0; i < gb.count; i++) gb.setXY(i, gb.getX(i) / (TAU * 1.05), gb.getY(i) / 0.3);
    const gd = S.g.glyphDisc.attributes.uv, gp = S.g.glyphDisc.attributes.position;
    for (let i = 0; i < gd.count; i++) { const x = gp.getX(i), z = gp.getZ(i); gd.setXY(i, (Math.atan2(z, x) / TAU + 1) % 1, (Math.hypot(x, z) - 0.42) / 0.4); }
  }

  // the static geometry of a kind (built the first time it is needed)
  _kg(kind) {
    let k = this._kgeo[kind];
    if (k) return k;
    k = this._kgeo[kind] = {};
    const parts = KIND[kind].parts();
    for (const p in parts) {
      k[p] = {};
      for (const mat in parts[p]) if (parts[p][mat].length) k[p][mat] = merge(parts[p][mat]);
    }
    return k;
  }

  // ---------------------------------------------------------------------------------------------- where devices are
  _track(pos, kind) {
    const key = keyOf(pos);
    const p = [Math.floor(pos[0]), Math.floor(pos[1]), Math.floor(pos[2])];
    const seed = hashKey(key);
    const dev = { key, pos: p, kind, v: -1, f: 0, fSet: false, occ: NONE, pw: 1, st: {}, cfg: {}, id: null, vis: null, far: 0, miss: 0, gone: 0,
      seed, ph: (seed % 1000) / 1000 * TAU, glowK: 0, pwK: 1, light: [0.5, 0.5],
      sm: { gem: 0, flow: 0, grow: 0, hum: 0, brk: 0, spin: 0, pods: 0.5, on: 0, mist: 0 },
      u: { uLL: new THREE.Vector3(0.5, 0.5, 1), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0.35 } };
    this._place(dev);
    this.devs.set(key, dev);
    return dev;
  }

  // its frame: facing (the tile's, else the block's meta), the yaw that turns local -z to face it, its middle in the world
  _place(dev) {
    const w = this.game.world;
    let f = dev.fSet ? dev.f : (w && w.getMeta ? w.getMeta(dev.pos[0], dev.pos[1], dev.pos[2]) & 3 : 0);
    if (!Number.isFinite(f)) f = 0;
    dev.f = f & 3;
    dev.yaw = -dev.f * Math.PI / 2;
    dev.cos = Math.cos(dev.yaw); dev.sin = Math.sin(dev.yaw);
    const at = KIND[dev.kind].at;
    dev.mid = this._toWorld(dev, new THREE.Vector3(at[0], at[1], at[2]));
    if (dev.vis) dev.vis.grp.rotation.y = dev.yaw;
  }

  _fromTile(dev, t) {
    dev.v = vOf(t);
    const f = Number(t.f);
    const fSet = Number.isFinite(f), was = dev.f;
    dev.fSet = fSet;
    if (fSet) dev.f = ((Math.floor(f) % 4) + 4) % 4;
    dev.occ = Array.isArray(t.occ) ? t.occ.slice(0, 8) : NONE;
    dev.pw = Number.isFinite(Number(t.pw)) ? clamp(Number(t.pw)) : 1;
    dev.st = t.st && typeof t.st === 'object' ? t.st : {};
    dev.cfg = t.cfg && typeof t.cfg === 'object' ? t.cfg : {};
    // the panel's preview stays over the server's states for a moment (an echo of an older setting never flashes back)
    if (dev.patch) { if (this.time - dev.patchT < 0.8) dev.cfg = Object.assign({}, dev.cfg, dev.patch); else dev.patch = null; }
    dev.id = typeof t.dev === 'string' ? t.dev : null;
    if (!fSet || dev.f !== was) this._place(dev);
  }

  // the browser's copy of the tile, as a payload would carry it
  _tileOf(dev) {
    return { type: 'hdev', kind: dev.kind, dev: dev.id, v: dev.v, f: dev.f, occ: dev.occ.slice(), pw: dev.pw, st: Object.assign({}, dev.st), cfg: Object.assign({}, dev.cfg) };
  }

  onChunk(c) {
    if (this.disposed || !c || !c.ids) return;
    try {
      const seen = new Set(), ids = c.ids;
      for (const k in c.tiles) {
        const t = c.tiles[k];
        if (!t || t.type !== 'hdev') continue;
        const i = +k, kind = this.kindOf.get(ids[i]);
        if (!kind || t.kind !== kind) continue;                            // (a kind this browser cannot draw, or not its block)
        const y = i % H, col = (i - y) / H;
        const pos = [c.cx * 16 + (col >> 4), y, c.cz * 16 + (col & 15)];
        let dev = this.devs.get(keyOf(pos));
        if (dev && dev.kind !== kind) { this._remove(dev.key); dev = null; }
        dev = dev || this._track(pos, kind);
        // an hdev_state that came while the chunk was on its way is newer than the payload fetched before it: kept
        if (dev.v < 0 || vOf(t) >= dev.v) this._fromTile(dev, t); else c.tiles[k] = this._tileOf(dev);
        dev.miss = dev.gone = 0;
        seen.add(i);
      }
      // devices with no tile yet (drawn empty), the belts and the gullets
      const cls = this.cls, belts = [];
      for (let i = 0; i < ids.length; i++) {
        const cl = cls[ids[i]];
        if (!cl) continue;
        const y = i % H, col = (i - y) / H;
        const x = c.cx * 16 + (col >> 4), z = c.cz * 16 + (col & 15);
        if (cl === 1) {
          if (seen.has(i)) continue;
          const kind = this.kindOf.get(ids[i]), key = x + ',' + y + ',' + z;
          let dev = this.devs.get(key);
          if (dev && dev.kind !== kind) { this._remove(key); dev = null; }
          dev = dev || this._track([x, y, z], kind);
          dev.miss = dev.gone = 0;
          if (!dev.fSet) this._place(dev);
        } else if (cl === 2) belts.push([x, y, z, c.meta[i] & 3]);
        else if (cl === 3) { const key = x + ',' + y + ',' + z; if (!this.gullets.has(key)) this.gullets.set(key, { key, pos: [x, y, z], vis: null, far: 0, ph: Math.random() * TAU }); }
      }
      this._setBelts(c.cx, c.cz, belts);
    } catch (err) { this._fail('chunk', err); }
  }

  // a world edit: a device, belt or gullet placed (its tile came with it) or broken
  _onBlock(x, y, z, id, meta, old) {
    if (this.disposed) return;
    try {
      const cl = this.cls[id] || 0, co = this.cls[old] || 0, key = x + ',' + y + ',' + z;
      if (cl === 2 || co === 2) this._beltsDirty(x >> 4, z >> 4);
      if (cl === 3) { if (!this.gullets.has(key)) this.gullets.set(key, { key, pos: [x, y, z], vis: null, far: 0, ph: Math.random() * TAU }); }
      else if (this.gullets.has(key)) this._removeGullet(key);
      if (cl === 1) {
        const kind = this.kindOf.get(id), t = this.game.world.getTile(x, y, z);
        let dev = this.devs.get(key);
        if (dev && dev.kind !== kind) { this._remove(key); dev = null; }
        dev = dev || this._track([x, y, z], kind);
        if (t && t.type === 'hdev' && t.kind === kind && (dev.v < 0 || vOf(t) >= dev.v)) this._fromTile(dev, t);
        else if (!dev.fSet) this._place(dev);
        dev.miss = dev.gone = 0;
      } else if (this.devs.has(key)) this._remove(key);
    } catch (err) { this._fail('block', err); }
  }

  // hdev_state: a device's tile changed (state, occupants, power, looks) - or it is gone
  onState(m) {
    if (this.disposed || !m || !Array.isArray(m.pos) || m.pos.length < 3) return;
    const pos = m.pos.map((v) => Math.floor(Number(v)));
    if (!pos.every(Number.isFinite)) return;
    const key = keyOf(pos);
    if (m.gone || m.tile === null) { this._remove(key); return; }
    const t = m.tile;
    if (!t || typeof t !== 'object' || (t.type && t.type !== 'hdev')) return;
    const kind = t.kind;
    if (typeof kind !== 'string' || !Object.prototype.hasOwnProperty.call(KIND, kind)) return;   // (unknown kinds: ignored)
    const w = this.game.world, here = w ? w.get(pos[0], pos[1], pos[2]) : -1;
    if (here >= 0 && this.kindOf.get(here) !== kind) return;               // (not what the block there is)
    let dev = this.devs.get(key);
    if (dev && dev.kind !== kind) { this._remove(key); dev = null; }
    dev = dev || this._track(pos, kind);
    if (dev.v >= 0 && vOf(t) < dev.v) return;                              // (an older state, late)
    this._fromTile(dev, Object.assign({ type: 'hdev' }, t));
    dev.miss = dev.gone = 0;
    // the client's copy of the tile (no world.set: nothing is re-meshed)
    const c = w && w.chunk && w.chunk(pos[0] >> 4, pos[2] >> 4);
    if (c && c.ids && here >= 0) c.tiles[String((((pos[0] & 15) << 4) | (pos[2] & 15)) * H + pos[1])] = this._tileOf(dev);
  }

  // the panel's live preview: a cosmetic setting shown at once, before the server's state confirms it
  preview(pos, patch) {
    const dev = Array.isArray(pos) && patch ? this.devs.get(keyOf(pos)) : null;
    if (!dev) return;
    dev.patch = Object.assign(dev.patch || {}, patch);
    dev.patchT = this.time;
    dev.cfg = Object.assign({}, dev.cfg, patch);
  }

  // for the other parts (tether.js, fx.js, the panel): the device at a cell as this browser knows it
  devAt(x, y, z) { return this.devs.get(x + ',' + y + ',' + z) || null; }
  // the hive's power near a point (the nearest device's), 1 when none is known
  powerNear(x, y, z, r = 48) {
    let best = 1, bd = r * r;
    for (const d of this.devs.values()) {
      const dd = (d.pos[0] - x) ** 2 + (d.pos[1] - y) ** 2 + (d.pos[2] - z) ** 2;
      if (dd < bd) { bd = dd; best = d.pw; }
    }
    return best;
  }

  _remove(key) {
    const dev = this.devs.get(key);
    if (!dev) return;
    this.devs.delete(key);
    this._freeVis(dev);
    this._stopSound(dev);
  }

  // ---------------------------------------------------------------------------------------------- every frame
  update(dt, camera) {
    if (this.disposed) return;
    const g = this.game;
    this.time += dt;
    this.frameN++;
    const cam = camera || (g.admin && g.admin.camOn ? g.admin.camera : g.camera);
    if (!cam) return;
    this._shared(cam);
    this._valT -= dt;
    if (this._valT <= 0) { this._valT = 0.5; try { this._validate(); } catch (err) { this._fail('validate', err); } }
    try { this._indexOcc(); } catch (err) { this._fail('occupants', err); }
    const f = { dt0: Math.min(0.1, Math.max(0, dt)), dt: 0, t: this.time, full: true, occ: NONE, cam };
    for (const dev of this.devs.values()) {
      try { this._updateDev(dev, f, cam); } catch (err) { this._fail('device ' + dev.kind, err); }
    }
    f.dt = f.dt0;
    this._updateBelts(f, cam);
    for (const gu of this.gullets.values()) { try { this._updateGullet(gu, f, cam); } catch (err) { this._fail('gullet', err); } }
    try { this._sounds(f, cam); } catch (err) { this._fail('sound', err); }
    try { const w = g.ui && g.ui.find && g.ui.find(PANEL_KIND); if (w && w.obj && w.obj.tick) w.obj.tick(dt); } catch (err) { this._fail('panel', err); }
  }

  // the world's light, fog and cutaway as the terrain has them this frame (one write for every material)
  _shared(cam) {
    const U = this.U, w = this.game.world, sh = w && w.materials && w.materials.shared;
    U.uTime.value = this.time % 3600;
    if (sh) {
      for (const k of ['uDaylight', 'uMinLight', 'uFogNear', 'uFogFar', 'uHaze', 'uCut']) if (sh[k]) U[k].value = sh[k].value;
      for (const k of ['uAmbColor', 'uSunColor', 'uFogColor']) if (sh[k]) U[k].value.copy(sh[k].value);
      if (sh.uSunDir) U.uSunDir.value.copy(sh.uSunDir.value);
    }
    const r = this.game.renderer, el = r && r.domElement;
    if (el && el.height) U.uPx.value = el.height / 2 / Math.tan(((cam.fov || 60) * Math.PI / 180) / 2);
  }

  // who is held where: the people whose newest snapshot holds them at an anchor (several on the wheel)
  _indexOcc() {
    const occ = this._occ;
    occ.clear();
    const ents = this.game.entities;
    if (!ents || !ents.map) return;
    for (const e of ents.map.values()) {
      const h = e.last && e.last.hold;
      if (!h || !Array.isArray(h.at) || h.at.length < 3) continue;
      const k = keyOf(h.at);
      const list = occ.get(k);
      if (list) list.push(e); else occ.set(k, [e]);
    }
    for (const list of occ.values()) if (list.length > 1) list.sort((a, b) => num(a.last.hold.s) - num(b.last.hold.s));
  }

  // every half second: devices whose block is gone are forgotten (a chunk not loaded only after a while: a state for a
  // chunk still on its way must survive until it comes); the light each one stands in
  _validate() {
    const w = this.game.world, p = this.game.player;
    if (!w) return;
    for (const dev of [...this.devs.values()]) {
      const [x, y, z] = dev.pos;
      const id = w.get(x, y, z);
      if (id === -1) {
        dev.miss += 0.5;
        const far = p && p.pos ? Math.hypot(x - p.pos[0], z - p.pos[2]) > 200 : false;
        if (dev.miss > 30 || far) this._remove(dev.key);
        continue;
      }
      dev.miss = 0;
      if (this.kindOf.get(id) !== dev.kind) { dev.gone += 0.5; if (dev.gone > 1.5) this._remove(dev.key); continue; }
      dev.gone = 0;
      if (dev.vis) this._light(dev);
    }
    for (const [k, bc] of [...this.beltChunks]) {
      const c = w.chunk && w.chunk(bc.cx, bc.cz);
      if (!c || !c.ids) { this._freeBelts(bc); this.beltChunks.delete(k); }
      else if (bc.vis) bc.light = this._lightAt(bc.mid[0], bc.mid[1], bc.mid[2]);
    }
    for (const gu of [...this.gullets.values()]) {
      const id = w.get(gu.pos[0], gu.pos[1], gu.pos[2]);
      if (id === -1 ? (p && p.pos && Math.hypot(gu.pos[0] - p.pos[0], gu.pos[2] - p.pos[2]) > 200) : id !== this.gulletId) this._removeGullet(gu.key);
    }
  }

  _lightAt(x, y, z) {
    const w = this.game.world;
    if (!w || !w.lightAt) return [1, 0];
    let sky = 0, blk = 0;
    for (const [dx, dy, dz] of [[0, 0, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0]]) {
      const L = w.lightAt(x + dx, y + dy, z + dz);
      if (L) { sky = Math.max(sky, L[0]); blk = Math.max(blk, L[1]); }
    }
    return [sky / 15, blk / 15];
  }
  _light(dev) { dev.light = this._lightAt(dev.mid.x, dev.mid.y, dev.mid.z); }

  _updateDev(dev, f, cam) {
    const dist = cam.position.distanceTo(dev.mid);
    if (dist > FREE_R) { dev.far += f.dt0; if (dev.far > 3 && dev.vis) this._freeVis(dev); } else dev.far = 0;
    if (!dev.vis) {
      if (dist > BUILD_R || !this._blockOk(dev)) return;
      this._buildVis(dev);
    }
    const v = dev.vis;
    // the F6 cutaway: hidden whole only when even its lowest part is above the cut (the shaders cut the rest, as the terrain)
    const adm = this.game.admin;
    const K = KIND[dev.kind];
    const cut = !!(adm && adm.cutAt && dev.pos[1] + (K.low || 0) >= adm.cutAt() + 0.5);
    const show = dist <= LOD_ANY && !cut;
    v.grp.visible = show;
    if (!show) { v.att.visible = false; return; }
    const full = dist <= LOD_FULL;
    v.att.visible = full;
    // the hive's power: everything dims as it fails, and a failing hive's light falters (smoothly: flickerAt)
    const pw = dev.pw;
    const fail = clamp((0.3 - pw) / 0.3);
    const falter = fail > 0 ? 1 - fail * (1 - DP.flickerAt(this.time * 0.6, dev.seed)) : 1;
    dev.pwK = (0.25 + 0.75 * pw) * falter;
    if (dev.cfg.glow !== dev.glowHex) { dev.glowHex = dev.cfg.glow; setHex(dev.u.uGlowC, dev.cfg.glow); }
    dev.glowK = toward(dev.glowK, dev.pwK, 0.2);
    dev.u.uGlowI = toward(dev.u.uGlowI, 0.4 * dev.glowK, 0.2);
    dev.u.uLL.set(dev.light[0], dev.light[1], pw);
    if (!K.ownGlow) v.gdv.uI = toward(v.gdv.uI, 0.8 * dev.glowK, 0.2);
    // far: animated every third frame (with the time gone by)
    v.acc += f.dt0;
    if (!full && (this.frameN + (dev.seed & 3)) % 3) return;
    f.dt = Math.min(0.3, v.acc);
    v.acc = 0;
    f.full = full;
    f.occ = this._occ.get(dev.key) || NONE;
    K.frame(this, dev, v, f);
  }

  _blockOk(dev) {
    const w = this.game.world;
    return !!w && this.kindOf.get(w.get(dev.pos[0], dev.pos[1], dev.pos[2])) === dev.kind;
  }

  _buildVis(dev) {
    const g = new THREE.Group();
    g.name = 'hdev ' + dev.kind + ' ' + dev.key;
    g.position.set(dev.pos[0] + 0.5, dev.pos[1], dev.pos[2] + 0.5);
    g.rotation.y = dev.yaw;
    this.group.add(g);
    const att = new THREE.Group();                                        // (in world space: what follows the occupant's joints)
    att.name = 'hdev-att ' + dev.key;
    this.group.add(att);
    const v = dev.vis = { grp: g, att, own: [], acc: 0, gdv: { uColor: dev.u.uGlowC, uI: 0 } };
    this._light(dev);
    this._own = v.own;                                                    // (what is made now is this device's own)
    try {
      this._static(dev, v, 'base', g);
      KIND[dev.kind].build(this, dev, v);
    } finally { this._own = null; }
  }

  // a kind's static part as meshes (shared geometry, shared materials; this device's values)
  _static(dev, v, part, parent) {
    const kg = this._kg(dev.kind)[part];
    if (!kg) return;
    for (const mat in kg) {
      const material = mat === 'glow' ? this.S.m.glow : this.S.m[mat];
      if (!material) continue;
      const m = this._mesh(kg[mat], material, mat === 'glow' ? v.gdv : dev.u, parent);
      if (mat === 'glow') m.renderOrder = 10;
    }
  }

  _mesh(geo, mat, dv, parent) {
    const m = new THREE.Mesh(geo, mat);
    m.userData.dv = dv;
    m.onBeforeRender = APPLY;
    if (parent) parent.add(m);
    return m;
  }

  // instances of a shared shape (their matrices set per frame; colour per instance when asked)
  _inst(geo, mat, dv, n, parent, colors = false) {
    const m = new THREE.InstancedMesh(geo, mat, n);
    m.userData.dv = dv;
    m.onBeforeRender = APPLY;
    m.frustumCulled = false;
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    if (colors) { m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3); m.instanceColor.setUsage(THREE.DynamicDrawUsage); }
    if (this._own) this._own.push(m);
    if (parent) parent.add(m);
    return m;
  }

  // soft points of light (their own small geometry: positions per frame)
  _points(n, dv, parent, seed) {
    const geo = new THREE.BufferGeometry();
    const pos = new Float32Array(n * 3), col = new Float32Array(n * 3).fill(1), size = new Float32Array(n);
    const r = seeded(seed + 101);
    const meta = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { size[i] = 0.5 + r() * 1.0; meta[i * 4] = r() * TAU; meta[i * 4 + 1] = Math.sqrt(r()); meta[i * 4 + 2] = r() * 2 - 1; meta[i * 4 + 3] = r(); }
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('size', new THREE.BufferAttribute(size, 1));
    const p = new THREE.Points(geo, this.S.m.pts);
    p.userData.dv = dv;
    p.userData.meta = meta;
    p.onBeforeRender = APPLY;
    p.frustumCulled = false;
    p.renderOrder = 12;
    if (this._own) this._own.push(p);
    parent.add(p);
    return p;
  }

  // the cloud's points: a slowly turning swirl, denser and quicker while it reads
  _stepCloud(p, t, R, Hh, on) {
    const pos = p.geometry.attributes.position, col = p.geometry.attributes.color, meta = p.userData.meta, n = pos.count;
    for (let i = 0; i < n; i++) {
      const a = meta[i * 4] + t * (0.12 + 0.3 * meta[i * 4 + 3]) * (0.4 + 0.6 * on);
      const r = R * meta[i * 4 + 1] * (0.85 + 0.15 * Math.sin(t * 0.5 + i));
      pos.setXYZ(i, Math.cos(a) * r, meta[i * 4 + 2] * Hh * (0.6 + 0.4 * on) + 0.03 * Math.sin(t * 0.8 + i * 1.3), Math.sin(a) * r);
      const k = 0.55 + 0.45 * Math.sin(t * 0.7 + meta[i * 4 + 3] * TAU);   // a slow twinkle (0.1 Hz)
      col.setXYZ(i, k, k, k);
    }
    pos.needsUpdate = col.needsUpdate = true;
  }

  _freeVis(dev) {
    const v = dev.vis;
    if (!v) return;
    dev.vis = null;
    this.group.remove(v.grp);
    this.group.remove(v.att);
    // (shared geometries and materials stay; what is this device's own goes)
    for (const o of v.own) { if (o.isInstancedMesh) o.dispose(); else if (o.isPoints) o.geometry.dispose(); }
  }

  // ---------------------------------------------------------------------------------------------- helpers for the kinds
  _toWorld(dev, p) {
    const x = p.x, z = p.z;
    return p.set(dev.pos[0] + 0.5 + x * dev.cos + z * dev.sin, dev.pos[1] + p.y, dev.pos[2] + 0.5 - x * dev.sin + z * dev.cos);
  }
  _toWorldDir(dev, p) { const x = p.x, z = p.z; return p.set(x * dev.cos + z * dev.sin, p.y, -x * dev.sin + z * dev.cos); }
  _toLocal(dev, w, out) {
    const x = w.x - dev.pos[0] - 0.5, z = w.z - dev.pos[2] - 0.5;
    return out.set(x * dev.cos - z * dev.sin, w.y - dev.pos[1], x * dev.sin + z * dev.cos);
  }
  // a person's model ready to read joints from (its world matrices brought up to date this frame), or null
  _model(e) {
    const m = e && e.model;
    if (!m || !m.j || !m.B || !m.j.head) return null;
    if (e._hdevF !== this.frameN) { e._hdevF = this.frameN; if (e.obj) e.obj.updateMatrixWorld(true); }
    if (!m.s) m.s = (m.dims && m.dims.s) || 0.056;
    return m;
  }
  // the light the device throws on its occupant (only ever raised: the world's own light is the floor)
  _raise(m, L) {
    if (!m || !m.setLight || !(L > (m.lightF || 0))) return;
    m.setLight(Math.min(1.1, L), m.torchF || 0);
  }
  // a quad turned to the camera, inside a group turned only about y
  _face(mesh, parentGrp, cam) {
    const q = this._hq || (this._hq = new THREE.Quaternion());
    parentGrp.getWorldQuaternion(q).invert();
    mesh.quaternion.copy(q).multiply(cam.quaternion);
  }
  // a unit cylinder (or box) set between two points (the helpers keep their own scratch: callers pass this._v freely)
  _spanM(M, a, b, r) {
    const h = this._h || (this._h = { d: new THREE.Vector3(), m: new THREE.Vector3(), s: new THREE.Vector3(), p: new THREE.Vector3(), q: new THREE.Quaternion() });
    const len = Math.max(1e-4, h.d.subVectors(b, a).length());
    h.q.setFromUnitVectors(UP, h.d.multiplyScalar(1 / len));
    h.m.addVectors(a, b).multiplyScalar(0.5);
    return M.compose(h.m, h.q, h.s.set(r, len, r));
  }
  _span(mesh, a, b, r) {
    this._spanM(this._m, a, b, r);
    this._m.decompose(mesh.position, mesh.quaternion, mesh.scale);
  }
  // two bones from a base to a tip, bending toward `pole`: the joint between them
  _ik(base, tip, l1, l2, pole, out) {
    const h = this._hk || (this._hk = { d: new THREE.Vector3(), p: new THREE.Vector3(), b: new THREE.Vector3() });
    const d = h.d.subVectors(tip, base);
    let L = d.length();
    if (L < 1e-4) return out.copy(base);
    d.multiplyScalar(1 / L);
    L = Math.min(L, (l1 + l2) * 0.999);
    const a = (l1 * l1 - l2 * l2 + L * L) / (2 * L);
    const hh = Math.sqrt(Math.max(0, l1 * l1 - a * a));
    const perp = h.p.copy(pole).addScaledVector(d, -pole.dot(d));
    if (perp.lengthSq() < 1e-6) perp.set(0, 1, 0).addScaledVector(d, -d.y);
    perp.normalize();
    h.b.copy(base);
    return out.copy(h.b).addScaledVector(d, a).addScaledVector(perp, hh);
  }
  // wrists and ankles (world) from the joints, the cuffs' radii (as display.js measures them)
  _cuffPoints(m, v) {
    const B = m.B, j = m.j, s = m.s;
    const pts = v.pts || (v.pts = [0, 1, 2, 3].map(() => ({ pos: new THREE.Vector3(), quat: new THREE.Quaternion(), r: 0.05 })));
    const set = (i, joint, ly, r) => { const c = pts[i]; joint.localToWorld(c.pos.set(0, ly, 0)); joint.getWorldQuaternion(c.quat); c.r = r; };
    const ra = (Math.max(B.armW, B.armD) / 2 + 0.45) * s, rl = (Math.max(B.shinW, B.shinD) / 2 + 0.45) * s;
    set(0, j.elbowL, -B.lowerArm + 1.6, ra);
    set(1, j.elbowR, -B.lowerArm + 1.6, ra);
    set(2, j.kneeL, -B.shinLen + 1.5, rl);
    set(3, j.kneeR, -B.shinLen + 1.5, rl);
    return pts;
  }
  // the floor under a hanging device: the top of the first solid block below it (else `max` blocks down)
  _floorBelow(dev, from, max) {
    const w = this.game.world, T = this.game.reg && this.game.reg.blocks;
    const [x, y, z] = dev.pos;
    for (let k = from; k <= max; k++) {
      const id = w ? w.get(x, y - k, z) : -1;
      if (id > 0 && T && T[id] && T[id].solid) return -k + 1;
    }
    return -max;
  }

  // ---------------------------------------------------------------------------------------------- belts and gullets
  _setBelts(cx, cz, list) {
    const k = cx + ',' + cz;
    let bc = this.beltChunks.get(k);
    if (!list.length) { if (bc) { this._freeBelts(bc); this.beltChunks.delete(k); } return; }
    if (!bc) { bc = { key: k, cx, cz, list: [], vis: null, scroll: Math.random(), speed: 0, light: [0.5, 0.5], mid: [0, 0, 0], dirty: true }; this.beltChunks.set(k, bc); }
    bc.list = list;
    bc.dirty = true;
    let sx = 0, sy = 0, sz = 0;
    for (const b of list) { sx += b[0]; sy += b[1]; sz += b[2]; }
    bc.mid = [sx / list.length + 0.5, sy / list.length + 1, sz / list.length + 0.5];
  }

  // an edit to a belt: the chunk's belts read again from its blocks
  _beltsDirty(cx, cz) {
    const w = this.game.world, c = w && w.chunk && w.chunk(cx, cz);
    if (!c || !c.ids) return;
    const list = [], ids = c.ids, id = this.beltId;
    for (let i = 0; i < ids.length; i++) {
      if (ids[i] !== id) continue;
      const y = i % H, col = (i - y) / H;
      list.push([cx * 16 + (col >> 4), y, cz * 16 + (col & 15), c.meta[i] & 3]);
    }
    this._setBelts(cx, cz, list);
  }

  _updateBelts(f, cam) {
    const adm = this.game.admin;
    const cutY = adm && adm.cutAt ? adm.cutAt() : Infinity;
    for (const bc of this.beltChunks.values()) {
      try { this._updateBeltChunk(bc, f, cam, cutY); } catch (err) { this._fail('belts', err); }
    }
  }

  _updateBeltChunk(bc, f, cam, cutY) {
    const dist = Math.hypot(bc.mid[0] - cam.position.x, bc.mid[1] - cam.position.y, bc.mid[2] - cam.position.z);
    if (dist > FREE_R + 12) { if (bc.vis) this._freeBelts(bc); return; }
    if (!bc.vis || bc.dirty) this._buildBelts(bc);
    const v = bc.vis;
    v.mesh.visible = dist <= LOD_ANY + 12 && bc.mid[1] - 1 < cutY + 0.5;
    if (!v.mesh.visible) return;
    // the tread runs at the items' pace (1.5 blocks/s) while the hive has power: slowing, then stopping, as it fails
    const pw = this.powerNear(bc.mid[0], bc.mid[1], bc.mid[2]);
    bc.speed += (1.5 * clamp((pw - 0.1) / 0.3) - bc.speed) * (1 - Math.exp(-f.dt * 1.5));
    bc.scroll = (bc.scroll + bc.speed * f.dt) % 1000;
    v.dv.uScroll = bc.scroll;
    v.dv.uLL.set(bc.light[0], bc.light[1], pw);
    v.dv.uGlowI = toward(v.dv.uGlowI, 0.35 * clamp(0.25 + 0.75 * pw), 0.05);
  }

  _buildBelts(bc) {
    if (bc.vis) this._freeBelts(bc);
    bc.dirty = false;
    const n = bc.list.length;
    const dv = { uLL: new THREE.Vector3(0.5, 0.5, 1), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0.3, uScroll: bc.scroll };
    const mesh = new THREE.InstancedMesh(this.S.g.tread, this.S.m.tread, n);
    mesh.userData.dv = dv;
    mesh.onBeforeRender = APPLY;
    mesh.frustumCulled = false;
    const M = this._m, q = this._q, s = this._v[5].set(1, 1, 1);
    bc.list.forEach(([x, y, z, d], i) => {
      // the plane's v runs the way the belt carries (meta & 3: N, E, S, W)
      const [dx, dz] = DIRS[d];
      q.setFromAxisAngle(UP, Math.atan2(-dx, -dz));
      mesh.setMatrixAt(i, M.compose(this._v[0].set(x + 0.5, y + 1.004, z + 0.5), q, s));
    });
    mesh.instanceMatrix.needsUpdate = true;
    mesh.renderOrder = 1;
    this.group.add(mesh);
    bc.vis = { mesh, dv };
    bc.light = this._lightAt(bc.mid[0], bc.mid[1], bc.mid[2]);
  }

  _freeBelts(bc) {
    if (!bc.vis) return;
    this.group.remove(bc.vis.mesh);
    bc.vis.mesh.dispose();
    bc.vis = null;
  }

  _updateGullet(gu, f, cam) {
    const [x, y, z] = gu.pos;
    const dist = Math.hypot(x + 0.5 - cam.position.x, y + 1 - cam.position.y, z + 0.5 - cam.position.z);
    if (dist > FREE_R) { gu.far += f.dt; if (gu.far > 3 && gu.vis) this._freeGullet(gu); return; }
    gu.far = 0;
    if (!gu.vis) {
      if (dist > BUILD_R || !this.game.world || this.game.world.get(x, y, z) !== this.gulletId) return;
      const g = new THREE.Group();
      g.position.set(x + 0.5, y + 1, z + 0.5);
      const pw = this.powerNear(x, y, z);
      const L = this._lightAt(x, y + 1, z);
      const dv = { uLL: new THREE.Vector3(L[0], L[1], pw), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0 };
      const lips = this._mesh(this.S.g.lips, this.S.m.flesh, dv, g);
      const throat = this._mesh(this.S.g.throatDisc, this.S.m.throat, dv, g);
      throat.position.y = 0.006;
      this.group.add(g);
      gu.vis = { grp: g, lips, dv };
    }
    const adm = this.game.admin;
    gu.vis.grp.visible = dist <= LOD_ANY && !(adm && adm.cutAt && y >= adm.cutAt() + 0.5);
    // a slow swallow: the lips close a little and open again every four seconds or so
    gu.ph = (gu.ph + f.dt * TAU / 4.2) % TAU;
    const sq = Math.max(0, Math.sin(gu.ph)) ** 2;
    gu.vis.lips.scale.set(1 - 0.08 * sq, 1 + 0.3 * sq, 1 - 0.08 * sq);
  }
  _removeGullet(key) { const gu = this.gullets.get(key); if (!gu) return; this.gullets.delete(key); this._freeGullet(gu); }
  _freeGullet(gu) { if (!gu.vis) return; this.group.remove(gu.vis.grp); gu.vis = null; }

  // ---------------------------------------------------------------------------------------------- sound
  // The nearest few devices within 18 m, quietly: the organ's chord (one voice per singer, a beautiful, wrong chord that
  // wobbles as it breaks), a gland's slow wet pulse, the wheel's bone ratchet, a cocoon's creak
  _sounds(f, cam) {
    const au = this.game.audio;
    if (!au || !au.ctx || !au.master) { for (const d of this.devs.values()) this._stopSound(d); return; }
    this._sndT -= f.dt;
    if (this._sndT <= 0) {
      this._sndT = 0.25;
      const near = [];
      for (const d of this.devs.values()) {
        if (!d.vis || !SOUNDING[d.kind]) continue;
        const dist = cam.position.distanceTo(d.mid);
        if (dist < SOUND_R) near.push([dist, d]);
      }
      near.sort((a, b) => a[0] - b[0]);
      this._loud = new Set(near.slice(0, SOUNDS).map((x) => x[1]));
      for (const d of this.devs.values()) if (d.snd && !this._loud.has(d)) this._stopSound(d);
    }
    const vol = au.vol && Number.isFinite(au.vol.effects) ? au.vol.effects : 0.8;
    for (const d of this._loud || NONE) {
      if (!d.vis || !this.devs.has(d.key)) continue;
      const dist = cam.position.distanceTo(d.mid), k = clamp(1 - dist / SOUND_R) * vol * (0.3 + 0.7 * d.pw);
      SOUNDING[d.kind](this, d, au, k, f);
    }
  }

  _stopSound(dev) {
    const s = dev.snd;
    dev.snd = null;
    if (!s || !s.nodes) return;
    const au = this.game.audio, t = au && au.ctx ? au.ctx.currentTime : 0;
    try { if (s.gain) s.gain.gain.setTargetAtTime(0, t, 0.15); } catch (e) { /* closed */ }
    const nodes = s.nodes;
    setTimeout(() => {
      for (const n of nodes) { try { if (n.stop) n.stop(); } catch (e) { /* stopped */ } }
      for (const n of nodes) { try { n.disconnect(); } catch (e) { /* gone */ } }
    }, 700);
  }

  // ---------------------------------------------------------------------------------------------- the end
  _fail(where, err) {
    const key = where + ' ' + (err && err.message);
    const n = (this._errs.get(key) || 0) + 1;
    this._errs.set(key, n);
    if (n === 1 && this._errs.size <= 40) console.error('hollow devices: ' + where + ' failed', err);
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    try { if (this._offChunk) this._offChunk(); } catch (e) { /* gone */ }
    const w = this.game.world;
    if (w && w.listeners) { const i = w.listeners.indexOf(this._onBlock); if (i >= 0) w.listeners.splice(i, 1); }
    for (const dev of this.devs.values()) { this._freeVis(dev); this._stopSound(dev); }
    this.devs.clear();
    for (const bc of this.beltChunks.values()) this._freeBelts(bc);
    this.beltChunks.clear();
    for (const gu of this.gullets.values()) this._freeGullet(gu);
    this.gullets.clear();
    if (this.group.parent) this.group.parent.remove(this.group);
    for (const kind in this._kgeo) for (const p in this._kgeo[kind]) for (const m in this._kgeo[kind][p]) this._kgeo[kind][p][m].dispose();
    this._kgeo = {};
    for (const k in this.S.g) this.S.g[k].dispose();
    for (const k in this.S.m) this.S.m[k].dispose();
    for (const k in this.S.tex) if (this.S.tex[k]) this.S.tex[k].dispose();
  }
}

// ------------------------------------------------------------------------------------------------- the sounds of a kind
// k: loudness 0..1 (distance, the effects volume, the hive's power)
const SOUNDING = {
  organ(D, d, au, k, f) {
    let occ = 0;
    for (const o of d.occ) if (o) occ++;
    const ctx = au.ctx, n = clamp(Math.round(num(d.st.n, occ || 1)), 1, 6);
    let s = d.snd;
    if (!s || s.n !== n) {
      if (s) D._stopSound(d);
      // a chord of human voices, a little wrong: thirds and a tritone, each voice detuned its own way
      const RATIOS = [1, 1.19, 1.498, 1.887, 2.38, 2.83];
      const g = ctx.createGain(), lp = ctx.createBiquadFilter(), bp = ctx.createBiquadFilter(), lfo = ctx.createOscillator(), lfoG = ctx.createGain();
      g.gain.value = 0;
      lp.type = 'lowpass'; lp.frequency.value = 1400;
      bp.type = 'bandpass'; bp.frequency.value = 720; bp.Q.value = 1.6;
      lfo.frequency.value = 0.15; lfoG.gain.value = 4;
      lfo.connect(lfoG);
      const oscs = [];
      for (let i = 0; i < n; i++) {
        const o = ctx.createOscillator();
        o.type = i % 2 ? 'triangle' : 'sawtooth';
        o.frequency.value = 98 * RATIOS[i];
        o.detune.value = (i % 2 ? 7 : -6) * (1 + i * 0.3);
        lfoG.connect(o.detune);
        o.connect(bp);
        o.start();
        oscs.push(o);
      }
      bp.connect(lp); lp.connect(g); g.connect(au.master);
      lfo.start();
      s = d.snd = { n, gain: g, lfo, lfoG, nodes: [...oscs, lfo, lfoG, bp, lp, g] };
    }
    const hum = d.sm.hum, brk = d.sm.brk, t = ctx.currentTime;
    // breaking: the wobble deepens and quickens into a dissonance (at most 5 Hz)
    s.lfo.frequency.setTargetAtTime(0.15 + 4.8 * brk, t, 0.3);
    s.lfoG.gain.setTargetAtTime(4 + 70 * brk, t, 0.3);
    s.gain.gain.setTargetAtTime(0.022 * k * hum / Math.sqrt(n), t, 0.25);
  },
  frame(D, d, au, k, f) {
    // a slow wet pulse on each swell of the gland (only while it draws)
    if (!(d.sm.flow > 0.05)) return;
    const beat = Math.floor(d.ph / TAU);
    if (d._beat === undefined) d._beat = beat;
    if (beat !== d._beat) {
      d._beat = beat;
      au._burst(180, 0.22, 0.09 * k * d.sm.flow, 2, 'lowpass');
      au._tone(62, 0.3, 0.05 * k * d.sm.flow, 'sine', 0.7);
    }
  },
  dynamo(D, d, au, k, f) {
    // bone ratchet clacks, one a tooth (at most ten a second)
    const v = d.vis;
    if (!v) return;
    if (v.clack >= 1) {
      const n = Math.floor(v.clack);
      v.clack -= n;
      if (D.time - (d._clackT || 0) > 0.1) {
        d._clackT = D.time;
        au._burst(2300 + Math.random() * 500, 0.035, 0.07 * k, 6);
        au._burst(800, 0.05, 0.05 * k, 3, 'bandpass', 0.012);
      }
    }
  },
  cocoon(D, d, au, k, f) {
    // a faint creak of the resin now and then
    d._creak = (d._creak === undefined ? 3 + Math.random() * 6 : d._creak) - f.dt;
    if (d._creak > 0) return;
    d._creak = 5 + Math.random() * 7;
    au._burst(260 + Math.random() * 120, 0.55, 0.035 * k, 9, 'bandpass');
    au._tone(70 + Math.random() * 25, 0.5, 0.015 * k, 'triangle', 0.85);
  },
};

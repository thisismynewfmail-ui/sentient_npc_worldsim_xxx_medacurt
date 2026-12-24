// The one material every android is made in.  Kit.js writes on each vertex what the surface is (colour, gloss, what it is made
// of, its pattern, how worn it is) and this shader paints it - in texels of half a pixel, the size of the texels on people's
// skins, so the two stand together in one world.
//
// It paints as a block model's skin is painted by hand (andPaint): a few tones of one colour, laid on texel by texel - lighter
// down the middle of a plane and along its upper edge, a line of shade at its sides and under it, the lights a little warm and
// the darks a little cool, no two texels quite the same; hair in strands that change tone on the way down, with a band of
// light across them.  Even the light is taken a texel at a time, as if each plane were a little rounded: a thigh made of four
// flats still reads as round.  Far away, where a texel is smaller than a dot of the screen, the brush is lifted.
//
// Wear is worked out here too, from the part's own quality (parts.py q 5 .. 0 -> wear 0 .. 1) and seed, in the part's own
// space: grime where it would gather, paint chipped to the metal and the metal rusted, porcelain crazed and then cracked, a
// polished ball gone dull.  A spotless part takes none of it.  (What wear does to the shape - plates gone, wires hanging - is
// the part's geometry: parts.js.)
//
// Lit as people are (person.js shadedMaterial: the same sun, sky and torchlight, the same half-lit form), with what a
// manufactured thing does besides: a highlight, a mirror's sky in chrome, a lamp that stays lit in the dark (aFx.x, turned
// down by uPower as the cell runs out).
import * as THREE from 'three';
import { PERSON_LIGHT } from '../person.js';

// What a machine does to somebody (plant/, forge.js) is done here, to the very shape they are made of - each material carries its own:
//   uBoxA, uBoxB, uCrush   the inside of a press, in the world: whatever is outside it is pushed in (x how much, y how far what is pressed from above
//                          goes out at the sides, z how rumpled it comes out)
//   uRoll, uRolled   between two rolls (or a sheet that has been between them): which way it goes (x, z), where along that the nip is, where its middle is across;
//                    how high it runs, how thick it is before the nip and after it (1: as it was), how much further it spreads
//   uGlaze  (r, g, b, how much): what has been fired on to it
//   uHeat   (y, band, how much): red, orange, white toward a surface of metal at that height
//   uCut, uEdge   a plane (n, d) past which there is nothing yet, or any more - and the colour (and width) of its edge: how one is built up
//   uScan   a plane that is a line of light on whatever it goes through
// uHot: up to six fires near by (where, how strong), the same for everybody: hot metal lights whoever hangs over it.  uHotV: how much less through floors, up and down
// uMist: how much of their light hangs in the air between (in the hall of a works);  uAbove: how far the light in there comes from over one's head;  uLampC: the lamps' colour, against what it is as a rule
export const HOT = { uHot: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) }, uHotV: { value: 0 }, uMist: { value: 0 }, uAbove: { value: 0 }, uLampC: { value: new THREE.Color(1, 1, 1) } };
// what a fire gives the dirty air in front of something: along the way from the eye to it, the light that is scattered into one's eyes.  (world.js has the same)
const MIST = `
  if (uMist > 0.0) { vec3 dv = vWP - cameraPosition; float s = length(dv), m = 0.0; dv /= max(s, 0.001); for (int i = 0; i < 6; i++) if (uHot[i].w > 0.002) { vec3 q = cameraPosition - uHot[i].xyz; float b = dot(dv, q), d = sqrt(max(dot(q, q) - b * b, 0.0) + 0.7); m += uHot[i].w * (atan((s + b) / d) - atan(b / d)) / d; } gl_FragColor.rgb += vec3(1.0, 0.4, 0.09) * m * uMist; }`;
// what the machines that are somebody have burning just now ([x, y, z, how strong], filled afresh every frame: fixtures.js), and the few of a list that count most from here:
// each keeps the place it has among the six, so that no light ever flies from one fire to another
export const HEAT = [];
export function litBy(list, c, dt, n = 3) {
  const far = (h) => 1 + 0.02 * ((h[0] - c.x) ** 2 + (h[1] - c.y) ** 2 + (h[2] - c.z) ** 2); list.sort((a, b) => b[3] / far(b) - a[3] / far(a)); const H = HOT.uHot.value, k = 1 - Math.exp(-dt * 8);
  const L = list.slice(0, n), of = new Array(H.length).fill(null); for (const h of L) { let b = -1, bd = 9; H.forEach((q, i) => { if (of[i] || q.w < 0.03) return; const d = (q.x - h[0]) ** 2 + (q.y - h[1]) ** 2 + (q.z - h[2]) ** 2; if (d < bd) { bd = d; b = i; } }); if (b >= 0) { of[b] = h; h.in = 1; } else h.in = 0; } for (const h of L) { if (h.in) continue; const i = H.findIndex((q, j) => !of[j] && q.w < 0.05); if (i < 0) continue; H[i].set(h[0], h[1], h[2], 0.03); of[i] = h; }
  H.forEach((q, i) => { const h = of[i]; if (h) { q.x += (h[0] - q.x) * k; q.y += (h[1] - q.y) * k; q.z += (h[2] - q.z) * k; q.w += (h[3] - q.w) * k; } else q.w *= 1 - k; }); return H;
}

let blank = null;
function noFace() {
  if (!blank) { blank = new THREE.DataTexture(new Uint8Array([200, 200, 200, 0]), 1, 1); blank.needsUpdate = true; blank.isShared = true; }
  return blank;
}

const VERT_HEAD = /* glsl */`
attribute vec3 aCol;
attribute vec4 aFx;
attribute vec4 aPat;
attribute vec4 aPt;
varying float vSh;
flat varying vec3 vPt;
varying vec3 vWN;
varying vec3 vWP;
varying vec3 vLP;
varying vec3 vCol;
varying vec2 vTx;
flat varying vec4 vFx;
flat varying vec4 vPat;
uniform vec4 uCrush;
uniform vec3 uBoxA, uBoxB;
uniform vec4 uRoll, uRolled;
#ifdef NODES
attribute vec4 aNode;
uniform vec4 uN[4 * NODES];
varying vec3 vOwn;
#endif`;

// A machine of many joints in one draw (plant/rig.js Baked): every shape in it has a number, and where that joint is just now is four rows of uN - three of a
// matrix, and [how brightly it burns, how far its belt has run, the height above which there is nothing of it (or its share of torchlight)].  Of a hose: four points
// of a curve (and how thick), its shape a round of the length 0..1.  Its attributes are packed (rig.js bakeGeo).
const VERT_NODES = /* glsl */`
int ni = int(aNode.x + 0.5) * 4; vec4 r0 = uN[ni], r1 = uN[ni + 1], r2 = uN[ni + 2], r3 = uN[ni + 3]; vec3 nn; vOwn = r3.xyz;
if (aNode.y > 0.5) {
  float t = position.y, u = 1.0 - t; vec3 a = r0.xyz, b = r1.xyz, c = r2.xyz, d = r3.xyz, T = normalize(u * u * (b - a) + 2.0 * u * t * (c - b) + t * t * (d - c) + vec3(1e-6, 0.0, 0.0)), ref = cross(b - a, d - a); vOwn = vec3(1.0, 0.0, r1.w);
  if (dot(ref, ref) < 1e-7) ref = cross(T, abs(T.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0)); vec3 N = normalize(cross(ref, T)), B = cross(T, N);
  nn = N * position.x + B * position.z; transformed = u * u * u * a + 3.0 * u * u * t * b + 3.0 * u * t * t * c + t * t * t * d + nn * r0.w;
} else { vec4 q = vec4(position, 1.0); transformed = vec3(dot(r0, q), dot(r1, q), dot(r2, q)); nn = vec3(dot(r0.xyz, normal), dot(r1.xyz, normal), dot(r2.xyz, normal)); }
vWN = normalize(mat3(modelMatrix) * nn);
vCol = aCol * aCol; vFx = aFx / vec4(255.0, 255.0, 1.0, 256.0); vSh = aPt.x / 8192.0; vPt = aPt.yzw / vec3(64.0, 64.0, 128.0);`;

const FRAG_HEAD = /* glsl */`
varying vec3 vWN;
varying vec3 vWP;
varying vec3 vLP;
varying vec3 vCol;
varying vec2 vTx;
flat varying vec4 vFx;
flat varying vec4 vPat;
varying float vSh;
flat varying vec3 vPt;
uniform float uLight, uTorch, uRot, uTread, uPower, uDirt, uTime, uFlash;
uniform vec3 uSunDir, uSunColor, uAmbColor;
uniform float uDirect;
uniform sampler2D uFace;
uniform vec4 uHeat, uCut, uEdge, uScan, uGlaze;
uniform vec4 uHot[6]; uniform float uHotV;
uniform float uMist, uAbove;
uniform vec3 uLampC;
#ifdef NODES
varying vec3 vOwn;
#define uTread vOwn.y
#ifdef NODELIGHT
#define uLight vOwn.x
#define uTorch vOwn.z
#else
#define uPower vOwn.x
#endif
#endif
float aH(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float aN(vec3 p) {
  vec3 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(aH(i), aH(i + vec3(1, 0, 0)), f.x), mix(aH(i + vec3(0, 1, 0)), aH(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(aH(i + vec3(0, 0, 1)), aH(i + vec3(1, 0, 1)), f.x), mix(aH(i + vec3(0, 1, 1)), aH(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float TX = 0.5;                          // a texel (a head's and its hair's are half that)
vec2 gT;                                 // the middle of the texel this is in, counted from the middle of its plane
vec2 gI;                                 // which texel of the plane it is
vec3 unpackCol(float c) { vec3 s = vec3(floor(c / 65536.0), mod(floor(c / 256.0), 256.0), mod(c, 256.0)) / 255.0; return s * s * (0.6 * s + 0.4); }
// the pattern on a surface: t its own coordinates (pixels, snapped to texels), col its colour; cut: nothing there
vec3 andPattern(vec3 col, float seed, inout float glow, inout float gloss, inout float cut) {
  int id = int(vPat.x + 0.5);
  if (id == 0) return col;
  float A = vPat.y, B = vPat.z, C = vPat.w;
  vec2 t = gT;
  if (id == 20) { vec4 f = texture2D(uFace, vTx); glow = max(glow, f.a); return f.rgb; }
  if (id == 1) {                                                              // seams: every A across, every B down, C dark
    float l = 0.0;
    if (A > 0.0) l = max(l, step(abs(fract(vTx.x / A + 0.5) - 0.5) * A, 0.13));
    if (B > 0.0) l = max(l, step(abs(fract(vTx.y / B + 0.5) - 0.5) * B, 0.13));
    return col * (1.0 - l * (C > 0.0 ? C : 0.55));
  }
  if (id == 2) { float r = abs(fract(vTx.y / A) - 0.5) * 2.0; return col * (1.0 - (B > 0.0 ? B : 0.5) * smoothstep(0.35, 1.0, r)); }          // ribs
  float W = floor(C / 4096.0) / 16.0, H = mod(C, 4096.0) / 16.0;
  if (id == 3) {                                                              // a vent of A slots, over B of the width
    float n = A > 0.0 ? A : 4.0, w = (B > 0.0 ? B : 0.6) * W * 0.5, h = min(H * 0.36, n * 0.5);
    if (abs(vTx.x) < w && abs(vTx.y) < h) col *= fract((vTx.y + h) / (2.0 * h) * n) < 0.55 ? 0.12 : 1.08;
    return col;
  }
  if (id == 4) {                                                              // punched holes: within A of the middle, B apart
    float p = B > 0.0 ? B : 0.8;
    if (length(vTx) < (A > 0.0 ? A : min(W, H) * 0.4)) { vec2 g = abs(fract(vTx / p) - 0.5); col *= g.x + g.y < 0.32 ? 0.1 : 1.0; }
    return col;
  }
  if (id == 5) return fract((t.x + t.y) / (A > 0.0 ? A : 3.0)) < 0.5 ? col : vec3(0.012);
  if (id == 6) return col * (0.88 + 0.24 * aH(vec3(floor(vTx.y * 5.0), 3.0, seed)) * (A > 0.0 ? A : 1.0));
  if (id == 7) return col;                                                    // (hair: andPaint's)
  if (id == 8) { vec2 g = t * 0.8; float d = mod(floor(g.x) + floor(g.y), 2.0) < 0.5 ? abs(fract(g.x) - fract(g.y)) : abs(1.0 - fract(g.x) - fract(g.y)); return col * (d < 0.24 ? 1.35 : 0.85); }
  if (id == 9) { float g = fract((vTx.y + uTread) / (A > 0.0 ? A : 1.4)); return col * (g < 0.34 ? 0.32 : g < 0.44 ? 1.7 : 1.0); }
  if (id == 10) {                                                             // rivets round the edge, A apart
    float s = A > 0.0 ? A : 1.7, in_ = 0.42;
    vec2 q = abs(vTx) - vec2(W, H) * 0.5 + in_;
    float d = min(length(vec2(q.x, (fract(vTx.y / s + 0.5) - 0.5) * s)), length(vec2(q.y, (fract(vTx.x / s + 0.5) - 0.5) * s)));
    if (d < 0.24) return col * (vTx.y < 0.0 ? 1.35 : 1.2);
    return d < 0.36 ? col * 0.55 : col;
  }
  // cloths: C is a second colour, packed
  vec3 c2 = unpackCol(C);
  if (id == 11) return col * (mod(floor(vTx.x * 2.0) + floor(vTx.y * 2.0), 2.0) < 1.0 ? 0.9 : 1.03);
  if (id == 12) return fract(t.y / (A > 0.0 ? A : 2.0)) < (B > 0.0 ? B : 0.36) ? c2 : col;
  if (id == 24) return fract(t.x / (A > 0.0 ? A : 2.0)) < (B > 0.0 ? B : 0.36) ? c2 : col;
  if (id == 13) { vec2 g = fract(t / (A > 0.0 ? A : 2.0)) - 0.5; return dot(g, g) < 0.045 ? c2 : col; }
  if (id == 14) { float p = A > 0.0 ? A : 3.0; float a = step(fract(t.x / p), 0.26), b = step(fract(t.y / p), 0.26); return mix(col, c2, (a + b) * 0.5); }
  if (id == 15) {
    float p = A > 0.0 ? A : 2.6; vec2 cell = floor(t / p), g = (fract(t / p) - 0.5) * p; g += (vec2(aH(vec3(cell, seed)), aH(vec3(cell, seed + 4.0))) - 0.5) * p * 0.35;
    float d = abs(g.x) + abs(g.y); return d < 0.3 ? mix(col, vec3(1.0), 0.6) : d < 0.78 ? c2 : col;
  }
  if (id == 16) return col * (fract(vTx.y) < 0.5 ? (fract(vTx.x * 0.8) < 0.5 ? 0.86 : 0.95) : 1.03);
  if (id == 17) return col * (0.9 + 0.2 * step(0.6, fract((vTx.x + vTx.y) * 1.0)) + 0.12 * (aH(vec3(t, seed)) - 0.5));
  if (id == 18) return col * (0.86 + 0.28 * aN(vec3(vTx * 1.6, seed)));
  if (id == 19) return col * (0.78 + 0.4 * aN(vec3(vTx.x * 2.4, vTx.y * 0.22, seed)));
  if (id == 21) { float a = abs(fract((t.x + t.y) / 3.0) - 0.5), b = abs(fract((t.x - t.y) / 3.0) - 0.5); return col * (min(a, b) < 0.09 ? 0.74 : 1.02); }
  if (id == 22) return col * (0.72 + 0.5 * aH(vec3(t * 2.0, seed)));
  if (id == 23) { vec2 g = vec2(t.x + mod(floor(t.y), 2.0) * 0.5, t.y); float e = length(vec2(fract(g.x) - 0.5, fract(g.y))); return col * (e > 0.55 ? 0.62 : 1.06); }
  if (id == 25) { float p = A > 0.0 ? A : 0.9; vec2 g = abs(fract((B > 0.0 ? vec2(vTx.x + vTx.y, vTx.x - vTx.y) * 0.7071 : vTx) / p) - 0.5); if (max(g.x, g.y) < (B > 0.0 ? B : 0.33)) cut = 1.0; return col; }      // (B: how open, and then its wires run aslant)
  if (id == 26) {                                                             // lace, cut out in texels: scallops A texels wide along the lower edge, an eye in each
    float n = A > 0.0 ? A : 5.0, i = mod(gI.x + C, n), up = floor(vPt.y / TX + 0.01) - 1.0 - gI.y, m = (n - 1.0) * 0.5, e = abs(i - m);
    if ((up < 0.5 && e > m - 0.75) || (up < B && i < 0.5)) cut = 1.0;
    if (abs(up - B) < 0.5 && e < 0.6) return col * 0.6;                       // (an eye worked in each)
    return abs(up - B - 1.0) < 0.5 ? col * 0.86 : col;
  }
  if (id == 27) {                                                             // a panel with its lower corners rounded off (A texels), a line of stitching B in from the edge
    vec2 q = floor(vPt.xy / TX + 0.01) - 1.0 - gI; float x = min(gI.x, q.x), y = q.y;
    vec2 k = vec2(A - 0.5 - x, A - 0.5 - y); float d = k.x > 0.0 && k.y > 0.0 ? A - length(k) : min(x, y) + 0.5;
    if (d < 0.0) cut = 1.0;
    return B > 0.0 && abs(d - B - 0.5) < 0.5 ? col * 0.86 : col;
  }
  if (id == 28) { float p = A > 0.0 ? A : 2.4, a = aN(vec3(floor(t * 2.0) * 0.5 / p, seed + 2.0)), b = aN(vec3(floor(t * 2.0) * 0.5 / p + 9.0, seed + 7.0)); return a > 0.56 ? c2 : b > 0.6 ? mix(col, c2, 0.5) * 0.55 : col; }      // camouflage
  if (id == 29) { float p = A > 0.0 ? A : 1.0; return mod(floor(t.x / p + 64.0) + floor(t.y / p + 64.0), 2.0) < 0.5 ? c2 : col; }                                                                         // checks
  if (id == 30) { float p = A > 0.0 ? A : 2.0; return fract((t.y + abs(t.x)) / p) < 0.5 ? c2 : col; }                                                                                                       // chevrons
  return col;
}

// ---- the brush: tone -1 .. 1 on a colour, its darks cool and its lights warm
vec3 andTone(vec3 c, float t, int kind) {
  if (t > 0.0) return c * (1.0 + 0.62 * t) + (kind == 6 ? c * vec3(0.30, 0.20, 0.02) : vec3(0.055, 0.050, 0.036)) * t;
  float g = dot(c, vec3(0.3, 0.55, 0.15));
  vec3 cool = kind == 6 ? vec3(0.96, 0.74, 0.66) : g > 0.45 ? vec3(0.93, 0.89, 1.0) : vec3(0.92, 0.92, 1.05);
  return c * exp2(t * (kind == 6 ? 1.75 : 1.5)) * mix(vec3(1.0), cool, clamp(-t * 1.6, 0.0, 1.0));
}
float andStroke(int kind, float seed, float id, float sh) {
  vec2 sz = vPt.xy, tp = (gI + 0.5) * TX; float q = seed + id * 3.17, t = sh;
  float h1 = aH(vec3(gI, q)), h2 = aH(vec3(floor(gI * 0.5), q + 7.0));
  if (kind == 6) {
    // strands: each column its own tone, that drifts on the way down; the band of light; the ends gone dark
    float r = TX * 2.0, v = sz.y > 0.0 ? tp.y / sz.y : 0.5, c = gI.x, st = aN(vec3(c * r * 1.1 + 3.0, gI.y * r * 0.15, q)), s2 = aH(vec3(c, floor(gI.y * r * 0.22 + h2 * 0.5), q + 2.0));
    float band = 1.0 - smoothstep(0.05, 0.15, abs(v - 0.24 - (aH(vec3(floor(c * r), q, 1.0)) - 0.5) * 0.09));
    float s3 = aH(vec3(c, q, 5.0)), s4 = aH(vec3(floor(c * 0.5), q, 8.0));
    return t + 0.2 - 0.55 * v + (st - 0.5) * 0.62 + (s2 - 0.5) * 0.2 + (s3 - 0.5) * 0.5 + (s4 - 0.5) * 0.36 + (h1 - 0.5) * 0.06 + band * 0.42;
  }
  float n = kind == 2 ? 0.42 : kind == 5 ? 0.95 : 0.7;
  t += ((h2 - 0.5) * 0.30 + (h1 - 0.5) * 0.20) * n;
  if (sz.x > 1.4) {
    float ex = min(gI.x, floor(sz.x / TX + 0.01) - 1.0 - gI.x), mid = 1.0 - abs(tp.x / sz.x - 0.5) * 2.0;
    t += 0.20 * smoothstep(0.25, 0.85, mid) - (ex < 0.5 ? 0.24 : 0.0);
  }
  if (sz.y > 1.4) { float dn = floor(sz.y / TX + 0.01) - 1.0 - gI.y; t += (gI.y < 0.5 ? 0.16 : 0.0) - (dn < 0.5 ? 0.26 : 0.0) + 0.14 * (0.5 - tp.y / sz.y); }
  return t;
}`;

const FRAG_BODY = /* glsl */`
{
  float edge_ = 0.0;
#if defined(NODES) && !defined(NODELIGHT)
  if (vWP.y > vOwn.z) discard;
#endif
  if (dot(uCut.xyz, uCut.xyz) > 0.25) { float cd = uCut.w - dot(vWP, uCut.xyz); if (cd < 0.0) discard; edge_ = 1.0 - smoothstep(0.0, max(uEdge.w, 0.0001), cd); }
  float back = gl_FrontFacing ? 0.0 : 1.0;
  vec3 n = normalize(vWN) * (1.0 - 2.0 * back);
  vec3 v = normalize(cameraPosition - vWP);
  float nv = max(dot(n, v), 0.0);
  int kind = int(vFx.z + 0.5);
  float seed = floor((vFx.w + 0.0004) * 0.5), wear = clamp(vFx.w - seed * 2.0, 0.0, 1.0);
  float glow = vFx.x, gloss = vFx.y, cut = 0.0;
  // ------------------------------------------------------------------ which texel this is, and everything as it is at the middle of it
  vec2 sz = vPt.xy, tp = vTx + sz * 0.5; float qid = floor((vPt.z + 0.0004) * 0.5), paint = clamp(vPt.z - qid * 2.0, 0.0, 1.0);
  if (qid > 63.5) { TX = 0.25; qid -= 64.0; }
  if (int(vPat.x + 0.5) == 20) { TX = 0.015625; sz = vec2(0.0); tp = vTx; }      // (a face: the texels of its own painting)
  gI = floor(tp / TX + 0.0005); gT = (gI + 0.5) * TX - sz * 0.5;
  vec2 gx = dFdx(vTx), gy = dFdy(vTx), go = gT - vTx; float det = gx.x * gy.y - gy.x * gx.y;
  vec2 st = abs(det) > 1e-10 ? vec2(gy.y * go.x - gy.x * go.y, gx.x * go.y - gx.y * go.x) / det : vec2(0.0);
  float far = smoothstep(0.55, 1.5, max(length(gx), length(gy)) / TX);
  st *= 1.0 - far;
  vec3 wx = dFdx(vWP), wy = dFdy(vWP), wpt = vWP + wx * st.x + wy * st.y, lpt = vLP + dFdx(vLP) * st.x + dFdy(vLP) * st.y;
  float sht = vSh + dFdx(vSh) * st.x + dFdy(vSh) * st.y;
  n = normalize(vWN + dFdx(vWN) * st.x + dFdy(vWN) * st.y) * (1.0 - 2.0 * back); nv = max(dot(n, normalize(cameraPosition - wpt)), 0.0);
  // (each plane a little rounded, as a painter would have it: its light turns away toward its sides)
  if (paint > 0.01 && sz.x > 0.9 && abs(det) > 1e-10) {
    vec3 Tu = (wx * gy.y - wy * gx.y) / det, Tv = (wy * gx.x - wx * gy.x) / det; float cu = kind == 3 ? 1.15 : (kind == 6 ? 0.2 : 0.42) * smoothstep(0.8, 2.4, sz.x), cx = clamp(gT.x / sz.x * 2.0, -1.0, 1.0), cy = sz.y > 0.9 ? clamp(gT.y / sz.y * 2.0, -1.0, 1.0) : 0.0;
    n = normalize(n + normalize(Tu) * cx * cu * (1.0 - far * 0.6) + normalize(Tv) * cy * cu * (kind == 3 ? 1.0 : 0.3));
  }
  v = normalize(cameraPosition - wpt); nv = max(dot(n, v), nv);
  vec3 col = andPattern(vCol, seed, glow, gloss, cut);
  col *= 1.0 - 0.78 * (1.0 - uPower) * smoothstep(0.4, 0.8, vFx.x);      // (a lamp that is out, a fire that is out: only what it was made of)
  if (cut > 0.5) discard;
  if (paint > 0.01) {
    float t = andStroke(kind, seed, qid, sht); t = floor(t * 5.5 + 0.5) / 5.5;
    col = andTone(col, mix(t, vSh - (kind == 6 ? 0.12 : 0.0), far) * paint, kind);
  }
  bool metal = kind == 1 || kind == 3, cloth = kind == 5;
  // ------------------------------------------------------------------ wear, in half-pixel texels of the part's own space
  float dirt = uDirt;
  if (wear > 0.015 || dirt > 0.04) {
    vec3 q = (sz.x > 0.0 ? lpt : (floor(vLP * 2.0) + 0.5) * 0.5) + seed * vec3(7.13, 3.71, 5.37);
    float big = aN(q * 0.42), mid = aN(q * 1.35 + 11.0), dot_ = aH(q + 3.0), run = aN(vec3(q.x * 0.9, q.y * 0.13, q.z * 0.9) + 21.0);
    float up = n.y * 0.5 + 0.5;
    if (cloth) {
      // (a garment: faded, then stained, then in holes)
      float g = dot(col, vec3(0.3, 0.55, 0.15));
      col = mix(col, vec3(g) * 1.12 + 0.012, wear * 0.4);
      col = mix(col, vec3(0.085, 0.052, 0.026), smoothstep(1.1 - wear * 0.72, 1.35 - wear * 0.6, big + mid * 0.5) * 0.62);
      col *= 1.0 - step(1.0 - wear * 0.2, dot_) * 0.3;
      if (wear > 0.55 && mid * 0.7 + big * 0.45 > 1.28 - wear * 0.36) discard;
    } else {
      float w2 = wear * wear;
      // scuffs and chips, most where the noise is highest: paint to the metal, polymer to its core, porcelain to the bisque
      float chip = step(1.03 - wear * 0.5, mid * 0.72 + dot_ * 0.32);
      vec3 under = metal ? vec3(0.17, 0.17, 0.18) : kind == 2 ? vec3(0.20, 0.17, 0.145) : kind == 6 ? col * 0.45 : vec3(0.10, 0.10, 0.105);
      if (kind != 4 && kind != 7) { col = mix(col, under, chip * step(0.1, wear)); gloss *= 1.0 - 0.7 * chip; }
      // rust: on bare metal first, then in long runs down from it
      if (metal) {
        float r = smoothstep(1.02 - wear * 0.62, 1.2 - wear * 0.45, big * 0.62 + run * 0.62 + chip * 0.2);
        vec3 rust = mix(vec3(0.21, 0.062, 0.018), vec3(0.075, 0.026, 0.012), mid);
        col = mix(col, rust * (0.8 + 0.5 * dot_), r * step(0.16, wear)); gloss *= 1.0 - 0.85 * r;
        if (kind == 3) col *= 1.0 - 0.5 * w2;
      }
      // porcelain: crazed in fine lines, then cracked through
      if (kind == 2) {
        float c1 = abs(aN(q * 0.6 + 40.0) - 0.5), c2 = abs(aN(q * 0.95 + 70.0) - 0.5);
        float line = step(c1, 0.012 + 0.03 * w2) * step(0.22, wear) + step(c2, 0.022 * w2) * step(0.5, wear);
        col = mix(col, vec3(0.045, 0.036, 0.032), clamp(line, 0.0, 1.0) * (0.55 + 0.4 * wear));
        col = mix(col, col * vec3(0.93, 0.86, 0.72), wear * 0.8);                                  // (gone yellow)
      }
      // glass and lenses: scratched, then starred
      if (kind == 7) { col += step(abs(aN(q * 1.1 + 5.0) - 0.5), 0.016 * wear) * 0.16; gloss *= 1.0 - 0.5 * wear; }
      // grime: broad, heavier below and underneath
      float g = smoothstep(1.16 - wear * 0.78, 1.42 - wear * 0.62, big * 0.95 + mid * 0.36 + (1.0 - up) * 0.14 + run * 0.12);
      col = mix(col, vec3(0.052, 0.038, 0.026), g * (0.28 + 0.5 * wear));
      col *= 1.0 - step(1.0 - wear * 0.16, dot_) * 0.42;
      gloss *= 1.0 - g * 0.8;
      col *= 1.0 - 0.16 * wear;
    }
    // what the streets have put on them since anybody wiped them down
    float mud = smoothstep(1.3 - dirt * 0.7, 1.55 - dirt * 0.6, big + mid * 0.45 + (1.0 - up) * 0.2);
    col = mix(col, vec3(0.075, 0.052, 0.034), mud * dirt * 0.8); gloss *= 1.0 - mud * dirt;
  }
  if (uGlaze.w > 0.001 && glow < 0.4) { float g_ = uGlaze.w * (0.86 + 0.14 * aN(vLP * 1.7)); col = mix(col, uGlaze.rgb * (0.75 + 0.5 * dot(col, vec3(0.4))), g_); gloss = mix(gloss, 0.94, g_); if (kind != 3) kind = g_ > 0.5 ? 7 : kind; }
  if (back > 0.5) { col *= cloth ? 0.62 : 0.2; gloss *= 0.2; glow *= 0.3; }
  // ------------------------------------------------------------------ light: a person's (person.js), and a machine's besides
  float hemi = 0.72 + 0.28 * n.y;
  float wrap = clamp((dot(n, uSunDir) + 0.35) / 1.35, 0.0, 1.0);
  float form = 0.9 + 0.1 * max(dot(n, normalize(v + vec3(0.0, 0.6, 0.0))), 0.0);
  vec3 lit = (uAmbColor * hemi * (1.0 - 0.45 * uDirect) + uSunColor * wrap * wrap * uDirect * 0.85) * form;
  lit = mix(lit, vec3(1.08, 0.86, 0.6) * (0.8 + 0.2 * hemi) * form, uTorch) * mix(vec3(1.0), uLampC * (0.36 + 0.86 * smoothstep(-0.55, 0.95, n.y)), uAbove);
  float rim = pow(1.0 - nv, 3.0);
  vec3 r = reflect(-v, n);
  vec3 warm = mix(uSunColor, vec3(1.1, 0.8, 0.5), uTorch);
  float key = max(uDirect, 0.35 + 0.4 * uTorch);
  vec3 L = mix(uSunDir, normalize(vec3(-0.35, 0.8, 0.45)), 1.0 - clamp(uDirect * 1.4, 0.0, 1.0));
  float sp = max(dot(r, L), 0.0);
  // a small stylised sky for whatever shines: bright above, a dark line of ground, floor below
  float hz = r.y + 0.04;
  vec3 env = hz > 0.0 ? mix(uAmbColor * 0.62, uAmbColor * 1.18, smoothstep(0.0, 0.85, hz)) : mix(vec3(0.20, 0.17, 0.15), vec3(0.09, 0.08, 0.08), smoothstep(0.0, -0.7, hz));
  env *= 0.4 + 0.6 * smoothstep(0.0, 0.13, abs(hz));
  env = mix(env, env * vec3(1.2, 0.92, 0.66), uTorch);
  vec3 outc;
  if (kind == 3) {
    float g = clamp(gloss, 0.0, 1.0);
    outc = col * mix(min(lit, vec3(1.25)) * 0.9, env * 1.75, g) + warm * pow(sp, 34.0) * key * 0.9 * g;
    if (gloss > 0.86) outc += (0.5 + 0.5 * cos(6.2831 * (nv * 1.1 + r.y * 0.35 + vec3(0.0, 0.33, 0.67)))) * 0.10 * col;   // (a fine ball's faint oil-colours)
  } else if (kind == 7) {
    outc = col * min(lit, vec3(1.25)) + env * (0.10 + 0.55 * rim) * gloss + warm * pow(sp, 60.0) * key * gloss * 0.9;
  } else {
    outc = col * min(lit, vec3(1.25));
    outc += env * gloss * (0.035 + 0.24 * rim);
    outc += warm * pow(sp, mix(9.0, 46.0, gloss)) * gloss * key * (kind == 6 ? 0.34 : 0.42) * mix(vec3(1.0), col * 2.0, kind == 6 ? 0.7 : 0.0);
    if (kind == 2) outc += col * vec3(0.10, 0.055, 0.04) * (1.0 - nv) * lit;                       // (a little light goes into porcelain)
  }
  outc = outc * uLight + rim * 0.2 * (0.4 + 0.6 * uDirect) * uSunColor * uLight * (kind == 4 || cloth ? 0.35 : 0.55);
  outc = outc / (1.0 + 0.22 * max(outc - 0.62, 0.0));
  // what is lit from inside
  float on = glow * uPower;
  outc = mix(outc, col * (1.04 + 0.22 * on), clamp(on, 0.0, 1.0));
  // the light of hot metal near by; a line of light across it; what is melting; the edge of what is not made yet
  for (int i = 0; i < 6; i++) if (uHot[i].w > 0.002) {
    vec3 d = uHot[i].xyz - wpt; float q2 = dot(d, d) + d.y * d.y * uHotV, k = uHot[i].w / (1.0 + q2 * 0.055), w = clamp(dot(n, d * inversesqrt(q2 + 0.01)) * 0.72 + 0.28, 0.0, 1.0);
    float kw = k * w; kw = kw / (1.0 + 0.62 * kw); outc += (col * vec3(1.5, 0.58, 0.16) + (metal ? 0.05 : 0.02) * vec3(1.0, 0.42, 0.1)) * kw;      // (however near, one still sees what it falls on)
  }
  if (dot(uScan.xyz, uScan.xyz) > 0.25) { float sd = abs(dot(vWP, uScan.xyz) - uScan.w); outc += vec3(0.25, 1.0, 0.85) * (1.0 - smoothstep(0.004, 0.022, sd)) + vec3(0.02, 0.14, 0.12) * (1.0 - smoothstep(0.0, 0.16, sd)); }
  if (uHeat.z > 0.001) {
    float hk = clamp(1.0 - (vWP.y - uHeat.x) / max(uHeat.y, 0.001), 0.0, 1.0) * uHeat.z; hk = clamp(hk + (aN(vWP * 14.0) - 0.5) * 0.22 * step(0.02, hk), 0.0, 1.0);
    vec3 hc = mix(vec3(0.42, 0.035, 0.01), vec3(1.0, 0.36, 0.05), smoothstep(0.15, 0.6, hk)); hc = mix(hc, vec3(1.0, 0.9, 0.55), smoothstep(0.65, 1.0, hk));
    outc = mix(outc * (1.0 - 0.5 * smoothstep(0.0, 0.3, hk)), hc * 1.12, smoothstep(0.08, 0.55, hk));
  }
  if (edge_ > 0.001) outc = mix(outc, uEdge.rgb * 1.25, edge_ * 0.95);
  outc += uFlash * vec3(0.55, 0.75, 1.0) * (0.25 + 0.75 * rim);
  diffuseColor = vec4(outc, 1.0);
}`;

// {face: the unit's face texture, or none}
export function androidMaterial(o = {}) {
  const m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
  const u = { uLight: { value: 1 }, uTorch: { value: 0 }, uRot: { value: 0 }, uTread: { value: 0 }, uPower: { value: 1 }, uDirt: { value: 0 }, uTime: { value: 0 },
    uFlash: { value: 0 }, uFace: { value: o.face || noFace() }, uCrush: { value: new THREE.Vector4() }, uBoxA: { value: new THREE.Vector3() }, uBoxB: { value: new THREE.Vector3() },
    uHeat: { value: new THREE.Vector4() }, uCut: { value: new THREE.Vector4() }, uEdge: { value: new THREE.Vector4(1, 0.6, 0.2, 0.02) }, uScan: { value: new THREE.Vector4() }, uRoll: { value: new THREE.Vector4(1, 0, 0, 0) }, uRolled: { value: new THREE.Vector4(0, 1, 0, 0.4) }, uGlaze: { value: new THREE.Vector4(0, 0, 0, 0) } };
  if (o.nodes) { u.uN = { value: new Float32Array(o.nodes * 16) }; m.defines = { NODES: o.nodes }; if (o.lit) m.defines.NODELIGHT = 1; }
  Object.assign(m.userData, u);
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u, PERSON_LIGHT, HOT);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>' + VERT_HEAD)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
#ifdef NODES
${VERT_NODES}
#else
vWN = normalize( mat3( modelMatrix ) * normal ); vCol = aCol; vFx = aFx; vSh = aPt.x; vPt = aPt.yzw;
#endif
vWP = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;
if (uCrush.x > 0.001) {
  float h0 = fract(sin(dot(position, vec3(12.9898, 78.233, 37.719))) * 43758.5453); vec3 mid = (uBoxA + uBoxB) * 0.5, rr = vec3(h0, fract(h0 * 57.31), fract(h0 * 113.7)) * uCrush.z, w = vWP;
  w.xz += (w.xz - mid.xz) * uCrush.y * max(0.0, w.y - uBoxB.y);
  vWP = mix(vWP, clamp(w, uBoxA + rr, max(uBoxA + rr, uBoxB - rr)), uCrush.x); transformed = ( inverse( modelMatrix ) * vec4( vWP, 1.0 ) ).xyz;
}
if (uRolled.z > 0.0001) {
  float s_ = dot(vWP.xz, uRoll.xy) - uRoll.z, k_ = smoothstep(-0.16, 0.03, s_), t_ = mix(uRolled.y, uRolled.z, k_), w_ = 1.0 + (1.0 - t_) * uRolled.w; vec2 a_ = vec2(-uRoll.y, uRoll.x); float l_ = dot(vWP.xz, a_) - uRoll.w;
  vWP.xz += a_ * l_ * (w_ - 1.0); vWP.y = uRolled.x + (vWP.y - uRolled.x) * t_; vWN = normalize(mix(vWN, vec3(vWN.x * t_, sign(vWN.y + 0.001) * (abs(vWN.y) + 1.0 - t_), vWN.z * t_), 0.7)); transformed = ( inverse( modelMatrix ) * vec4( vWP, 1.0 ) ).xyz;
}
vLP = position; vTx = uv; vPat = aPat;`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>' + FRAG_HEAD).replace('#include <map_fragment>', FRAG_BODY).replace('#include <fog_fragment>', '#include <fog_fragment>' + MIST);
  };
  m.customProgramCacheKey = () => 'android-v10';
  return m;
}

// The halls' own light and air. Every hall of a hive has a mood: the colour of its lamps, the dim light that fills it
// between them, how thick its air stands, and here and there something moving in the light. The blocks (world.js), the
// devices and the architecture (bmat.js), the people (person.js) and the lamps' halos (glow.js) all stand in it, read
// from one small volume laid over the hive, one cell a metre: painted from the plan's halls through the cells that are
// open in the world, then left to flow - so the next hall's light spills through its doorway and dies away over a few
// metres, a passage glows of what lies at its two ends, and nothing leaks through a wall. The volume is built once a
// hive, a few milliseconds a frame, and never touched again unless more of the hive has loaded.
//
// Nothing of it is drawn, nothing is picked or aimed at. Outside a hive every shader skips it in one comparison
// (uMoodO.w is 0, or the point lies outside the volume). Its colours follow the power of each deck and fade to a cold
// grey in a dead hive, every value easing over a second or more.
import * as THREE from 'three';
import { T } from '../shapes.js';

// ------------------------------------------------------------------------------------------------ the shaders' part
// After any float declarations of the shader's own: needs cameraPosition. moodAt(p) reads the hall at p (a point in the
// open air just off a surface) into the globals; mOn is 0 where there is none. moodLight is what its lamps (blk: their
// flood there, 0..1) and its own dim light give a surface; moodHaze lays its air over a colour d metres away.
export const MOOD_GLSL = /* glsl */`
uniform highp sampler3D uMoodTex;     // two halves along z: the lamps' colour (at half strength) and the air's density; the fill and the effect
uniform vec4 uMoodO;                  // the volume's corner, how much of it is on
uniform vec4 uMoodS;                  // 1 / its size; the margin of a half along z
uniform vec4 uMoodA;                  // the air at the camera: its colour, its density
uniform vec4 uMoodY;                  // the bounds between decks 1-2 and 2-3, the top, how much of the fog setting is on
uniform vec4 uMoodP;                  // the power of the three decks, how dead the hive is
uniform vec4 uMoodC;                  // the column's middle (x, z), the time, the Lung's breath
uniform vec3 uMoodF;                  // the three decks' floors
vec4 mLamp = vec4(0.0), mFill = vec4(0.0);
vec3 mHue = vec3(1.0);
float mOn = 0.0, mFx = 0.0, mPw = 1.0, mFloor = 0.0, mGain = 1.0, mBlk = 0.0, mHigh = 1.0;
float mUp = 1.0;                     // how much of moodUp a surface takes (a shader may lower it before it asks for its light: ribs and vaults, which are to stay dark)
void moodAt(vec3 p) {
  mOn = 0.0;
  if (uMoodO.w <= 0.0) return;
  vec3 q = (p - uMoodO.xyz) * uMoodS.xyz;
  if (min(q.x, min(q.y, q.z)) <= 0.0 || max(q.x, max(q.y, q.z)) >= 1.0) return;
  q.z = clamp(q.z * 0.5, uMoodS.w, 0.5 - uMoodS.w);
  mFill = textureLod(uMoodTex, vec3(q.xy, q.z + 0.5), 0.0);
  mOn = uMoodO.w * (1.0 - smoothstep(uMoodY.z - 3.0, uMoodY.z, p.y)) * min(1.0, (mFill.r + mFill.g + mFill.b) * 40.0);
  if (mOn <= 0.0) return;
  mLamp = textureLod(uMoodTex, q, 0.0);
  mFx = 0.0;
  if (mFill.a > 0.02) {
    ivec3 sz = textureSize(uMoodTex, 0);
    mFx = floor(texelFetch(uMoodTex, ivec3(clamp(vec3(q.xy, q.z + 0.5) * vec3(sz), vec3(0.0), vec3(sz) - 1.0)), 0).a * 9.107 + 0.5);      // (28 a code)
  }
  bool tall = mFx == 8.0;                                                                    // (two decks high: its light and its power are the lower one's)
  mPw = tall ? uMoodP.z : (p.y >= uMoodY.x ? uMoodP.x : (p.y >= uMoodY.y ? uMoodP.y : uMoodP.z));
  mFloor = tall ? uMoodF.z : (p.y >= uMoodY.x ? uMoodF.x : (p.y >= uMoodY.y ? uMoodF.y : uMoodF.z));
  mHigh = tall ? 1.0 - 0.7 * smoothstep(4.0, 17.0, p.y - mFloor) : 1.0 - 0.7 * smoothstep(2.4, 8.0, p.y - mFloor);     // (the dim light lies low: vaults sink into the dark)
  float up = smoothstep(0.05, 0.6, mPw), t = uMoodC.z;
  mLamp.rgb *= 2.0;
  // low power: the lamps brown out to embers and the fill sinks; a dead hive: no colour left, a grey ghost of the light
  mLamp.rgb *= mix(vec3(0.3, 0.2, 0.16) * (0.85 + 0.15 * sin(t * 1.7 + p.x * 0.21 + p.z * 0.17)), vec3(1.0), up);
  mFill.rgb *= 0.42 + 0.58 * up;
  if (uMoodP.w > 0.0) {
    mLamp.rgb = mix(mLamp.rgb, vec3(0.13, 0.15, 0.165) * dot(mLamp.rgb, vec3(0.4)), uMoodP.w);
    mFill.rgb = mix(mFill.rgb, vec3(0.062, 0.07, 0.078), uMoodP.w);
  }
  mGain = 1.0;
  if (mFx > 0.0) {
    float k = smoothstep(0.0, 0.08, mFill.a);
    if (mFx == 1.0) mGain = 1.0 + 0.32 * k * sin(length(p.xz - uMoodC.xy) * 0.42 - t * 1.5);                  // out from the column, along spoke and ring
    else if (mFx == 3.0) { float s = fract((p.x + p.z * 0.35) / 24.0 - t / 7.0) - 0.5; mGain = 1.0 + k * (1.3 * exp(-s * s * 220.0) - 0.12); }   // the counting light
    else if (mFx == 5.0) mGain = mix(1.0, 0.34 + 0.9 * exp(-max(0.0, p.y - mFloor - 1.8) * 0.42), k);        // low from the sides
  }
}
// (moving light on a vault over water)
float moodRipple(vec3 p) {
  vec2 q = p.xz + p.y * vec2(0.6, 0.45);
  float t = uMoodC.z, a = sin(q.x * 1.7 + t * 0.8 + 1.7 * sin(q.y * 1.2 - t * 0.45)), b = sin(q.y * 1.9 - t * 0.62 + 1.6 * sin(q.x * 1.05 + t * 0.53));
  float r = 1.0 - 0.5 * abs(a + b);
  return r * r * r * r;
}
// the daylight that comes down a ramp or a shaft (sky: 0..1): a pool under its mouth, gone a few metres from it. In the
// Paddock it stands as eyes used to the dark see it: blinding on the black floor
float moodSky(float sky) { float s = sky * sky; return s * s * s * (mFx == 7.0 ? 8.0 : 1.5); }
vec3 moodLight(vec3 p, vec3 N, float blk, float wrap) {
  mBlk = blk;
  float near = smoothstep(0.5, 0.82, blk), k = blk * blk * blk * blk * 5.5 * mGain;       // (steep: a pool round each lamp, the dark between)
  vec3 lamp = mix(mLamp.rgb, vec3(max(mLamp.r, max(mLamp.g, mLamp.b))), 0.35 * near);
  if (mFx == 5.0) k *= 1.25 - 0.6 * abs(N.y);
  vec3 s = lamp * k + mFill.rgb * 1.9 * mHigh * (0.7 + (mFx == 8.0 ? -0.45 : 0.3) * mix(N.y, 1.0, wrap * 0.5));      // (in the Yard it comes from below)
  if (mFx == 4.0) s += mLamp.rgb * moodRipple(p) * 0.42 * (0.6 - 0.4 * N.y);
  mHue = s / max(1e-3, max(s.r, max(s.g, s.b)));
  return s;
}
// what hangs in the air between a hall's lamps and its vault - racks on their rails, belts, hooks, lifts, capsules, the upper
// works of a device - catches the lamps' light thrown up from the floor: most of all from below, paler than the walls (so
// that goods show their own colours in a hall of one colour), an edge of it along every outline (so that they stand off
// from what is behind them), and more of it in the ways between the halls, where the racks pass right overhead. The
// vault's blocks behind them take none of it, and stay dark
vec3 moodUp(vec3 p, vec3 N) {
  float h = p.y - mFloor, k = smoothstep(1.9, 3.1, h) * (1.0 - (mFx == 8.0 ? smoothstep(13.0, 18.0, h) : smoothstep(10.0, 13.0, h)));
  if (k <= 0.0) return vec3(0.0);
  float e = 1.0 - abs(dot(N, normalize(cameraPosition - p)));
  return mix(mLamp.rgb, vec3(max(mLamp.r, max(mLamp.g, mLamp.b))), 0.4) * mGain * (mUp * (mFx == 1.0 ? 0.48 : 0.36) * k * (0.8 - 0.6 * N.y + 1.2 * e * e * e));
}
// (the air of a hall in its light: the thicker it stands, the paler)
vec3 moodAir() { return (mFill.rgb * (0.45 + 0.85 * mLamp.a) + mLamp.rgb * mGain * (0.024 + 0.1 * mBlk * mBlk)) * (mFx == 6.0 ? 1.8 : 1.0); }
// (what lies right by a lamp keeps its drawing: a shoulder instead of white)
vec3 moodSoft(vec3 c) { return c / (1.0 + 0.5 * max(vec3(0.0), c - 0.45)); }
float moodThick(vec3 p, float d) {
  float k = (uMoodA.w + mLamp.a) * 0.5 * 0.05;
  if (mFx == 6.0) {                                    // it lies low: the mean of exp(-h / 0.7) along the way to it
    float a = max(0.0, cameraPosition.y - mFloor) / 0.7, b = max(0.0, p.y - mFloor) / 0.7, e = b - a;
    k += 0.16 * (abs(e) < 0.02 ? exp(-a) : (exp(-a) - exp(-b)) / e);
  }
  return (1.0 - exp(-k * d)) * uMoodY.w;
}
vec3 moodHaze(vec3 c, vec3 p, float d) { return mix(c, mix(uMoodA.rgb, moodAir(), smoothstep(0.5, 9.0, d)), moodThick(p, d)); }
`;

// one set of uniform objects for every program (world.js makeChunkMaterials and bmat.js makeUniforms spread it); plain
// arrays, so that writing them every frame leaves nothing behind
const F4 = (...v) => ({ value: Float32Array.of(...v) });
const UNI = { uMoodTex: { value: null }, uMoodO: F4(0, 0, 0, 0), uMoodS: F4(1, 1, 1, 0), uMoodA: F4(0, 0, 0, 0), uMoodY: F4(-1e4, -1e4, -1e4, 1),
  uMoodP: F4(1, 1, 1, 0), uMoodC: F4(0, 0, 0, 0), uMoodF: F4(0, 0, 0) };
const put = (u, a, b, c, d) => { const v = u.value; v[0] = a; v[1] = b; v[2] = c; if (d !== undefined) v[3] = d; };
export const moodUniforms = () => UNI;

// ------------------------------------------------------------------------------------------------ the moods
// the lamps' colour, their strength, the fill (the dark between them: never the lamps' own hue, so that light and shadow
// differ in colour as well), the air's density (0..1), what moves in it (PULSE...)
const PULSE = 1, GLINT = 2, SWEEP = 3, RIPPLE = 4, SIDE = 5, LOW = 6, DUST = 7, BELOW = 8;
const CODE = 28;                     // (an effect in the volume's last byte: 28 a code, so nine fit)
export const MOODS = Object.freeze({
  // the column and its three landings: the hive's cold breath above, warmer and heavier toward the Heart below
  landing1: [[0.62, 1.0, 0.86], 1.15, [0.045, 0.105, 0.12], 0.36, PULSE],
  landing2: [[0.82, 0.93, 0.68], 1.15, [0.085, 0.075, 0.06], 0.4, PULSE],
  landing3: [[1.0, 0.74, 0.47], 1.2, [0.12, 0.055, 0.045], 0.44, PULSE],
  gate: [[0.45, 0.95, 0.68], 0.66, [0.02, 0.042, 0.045], 0.42, 0],               // the ramp's foot and the vestibule: nearly dark
  steel: [[0.8, 0.92, 1.08], 1.65, [0.05, 0.072, 0.125], 0.24, 0],               // Flight Works
  parchment: [[1.0, 0.83, 0.56], 1.55, [0.11, 0.07, 0.052], 0.32, 0],            // the Atelier, the Vault Hall
  bile: [[0.86, 1.0, 0.34], 1.4, [0.062, 0.092, 0.042], 0.44, 0],                // the Intake
  haze: [[1.0, 0.9, 0.76], 1.6, [0.27, 0.212, 0.175], 0.95, 0],                  // the Lavage lane: a pale warm haze, dry
  count: [[0.5, 1.0, 0.55], 1.3, [0.022, 0.078, 0.062], 0.36, SWEEP],            // the Hub, the count-room
  paddock: [[0.55, 0.72, 1.0], 0.95, [0.045, 0.068, 0.135], 0.5, DUST],          // its daylight comes down the shaft from the sky
  bone: [[0.92, 0.97, 1.0], 1.4, [0.05, 0.066, 0.092], 0.34, LOW],               // the Shelf Wards
  niche: [[0.95, 0.98, 1.0], 1.4, [0.34, 0.365, 0.4], 0.3, LOW],                 // the shelves cut into their walls, glowing of themselves
  bronze: [[1.0, 0.69, 0.34], 1.05, [0.068, 0.044, 0.036], 0.44, 0],             // the Bell-Well
  moss: [[0.62, 0.86, 0.46], 1.0, [0.034, 0.054, 0.038], 0.4, 0],                // racks, pens, the Keepers
  blood: [[1.0, 0.5, 0.2], 1.7, [0.205, 0.034, 0.04], 0.46, 0],                  // the Sanguine Hall: amber lamps in red air
  gentle: [[1.0, 0.76, 0.55], 1.5, [0.18, 0.108, 0.1], 0.32, 0],                 // Recovery, Mending
  ember: [[1.0, 0.5, 0.16], 1.65, [0.155, 0.046, 0.034], 0.44, 0],                // the Warm Gallery, the Root Hall
  violet: [[0.78, 0.56, 1.0], 1.6, [0.055, 0.03, 0.17], 0.44, 0],                // the Choir Crown, Cognition
  murk: [[0.72, 0.63, 0.66], 1.05, [0.055, 0.04, 0.06], 0.38, 0],                // the Lower Ward
  arc: [[0.45, 0.95, 1.15], 1.7, [0.018, 0.058, 0.15], 0.38, 0],                 // the Coil Hall
  brass: [[1.0, 0.73, 0.35], 1.95, [0.125, 0.05, 0.027], 0.66, SIDE],             // the Mill Hall
  lilac: [[0.82, 0.77, 1.0], 1.6, [0.07, 0.058, 0.15], 0.28, 0],                 // the Looms, the Hands, the Wrights
  amber: [[1.0, 0.65, 0.26], 1.6, [0.125, 0.052, 0.028], 0.42, 0],               // the Galley
  water: [[0.42, 0.95, 0.9], 1.4, [0.016, 0.082, 0.12], 0.44, RIPPLE],           // the Well Hall
  night: [[0.4, 0.54, 0.98], 0.95, [0.022, 0.042, 0.125], 0.38, 0],              // the Night Ward
  rock: [[0.72, 0.8, 0.88], 0.8, [0.032, 0.038, 0.05], 0.36, GLINT],             // the Deep Rock
  sump: [[0.76, 0.9, 0.38], 1.1, [0.06, 0.064, 0.03], 0.46, 0],                  // the Gut Annex
  yard: [[1.0, 0.5, 0.18], 1.5, [0.085, 0.135, 0.21], 0.46, BELOW],              // the Marshalling Yard, two decks high: cold light from below, a few deep warm lamps
  // a hall nobody has given a mood: a plain working light with a breath of its deck's accent in it
  plain1: [[0.78, 1.0, 0.84], 1.4, [0.042, 0.075, 0.07], 0.34, 0],
  plain2: [[1.0, 0.82, 0.68], 1.4, [0.09, 0.056, 0.056], 0.36, 0],
  plain3: [[0.74, 0.92, 1.0], 1.4, [0.042, 0.062, 0.088], 0.36, 0],
  // the ways between, each deck's accent: green, red, cyan, a slow pulse running out along them
  way1: [[0.45, 1.0, 0.6], 1.25, [0.03, 0.08, 0.07], 0.42, PULSE],
  way2: [[1.0, 0.4, 0.26], 1.45, [0.185, 0.055, 0.06], 0.44, PULSE],
  way3: [[0.38, 0.85, 1.0], 1.3, [0.022, 0.068, 0.112], 0.44, PULSE],
});
const NAMES = Object.keys(MOODS);
// a hall's mood by its id; what is not named takes the light of what it opens to
const HALLS = [
  [/^landing_d1/, 'landing1'], [/^landing_d2/, 'landing2'], [/^landing_d3/, 'landing3'], [/^(ramp_foot|vestibule)/, 'gate'], [/^flight_works/, 'steel'],
  [/^(atelier|vault_hall)(?!_)/, 'parchment'], [/^intake(?!_lane)/, 'bile'], [/^(lavage|intake_lane)/, 'haze'], [/^(hub$|tally)/, 'count'], [/^(paddock|light_shaft)/, 'paddock'],
  [/^shelf_[ns]_/, 'niche'], [/^shelf_[ns]/, 'bone'], [/^bell_well/, 'bronze'], [/^(racks|pens|keepers_hall)/, 'moss'], [/^sanguine/, 'blood'], [/^(recovery|mending)/, 'gentle'],
  [/^(warm_gallery|root_)/, 'ember'], [/^(choir_crown|cognition|murmur)/, 'violet'], [/^lower_ward/, 'murk'], [/^coil_hall/, 'arc'], [/^mill_/, 'brass'],
  [/^(loom_hall|atelier_hands|wright)/, 'lilac'], [/^galley_hall/, 'amber'], [/^well_hall/, 'water'], [/^(night_ward|quarters_d3)/, 'night'],
  [/^deep_rock/, 'rock'], [/^gut_/, 'sump'], [/^arbour/, 'ember'], [/^(yard|marshal)/, 'yard'],
];
const PLAIN = ['plain1', 'plain2', 'plain3'], WAYS = /^(throat|corridor|spoke|alcove|stair|shaft)$/, TALL = 12;      // (TALL: metres; a hall that high goes through two decks)
// the halls of a first-generation hive (its layout is one frozen square of 60 x 60 turned as a whole, so no plan is sent
// for it): [x0, y0, z0, x1, y1, z1] in it, y from its courtyard's floor, and the mood
const V1 = [
  ['way1', 0.12, [6, -14, 17, 8, -10, 18]], ['way1', 0.12, [28, -14, 17, 30, -9, 18]], ['way1', 0.12, [46, -14, 17, 48, -9, 18]], ['way1', 0.12, [12, -14, 39, 14, -10, 40]],
  ['way1', 0.12, [44, -14, 39, 46, -10, 40]], ['gate', 0.5, [53, -13, 30, 55, 2, 44]],
  ['landing1', 1, [6, -14, 19, 50, -7, 38]], ['blood', 1, [22, -14, 3, 36, -4, 16]], ['ember', 1, [40, -14, 3, 55, -8, 16]], ['gentle', 1, [3, -14, 3, 20, -4, 16]],
  ['moss', 1, [4, -14, 41, 21, -9, 56]], ['violet', 1, [23, -14, 41, 27, -10, 47]], ['violet', 1, [33, -14, 41, 36, -10, 47]], ['violet', 1, [29, -14, 39, 31, -10, 48]],
  ['night', 1, [23, -14, 49, 36, -11, 55]], ['gate', 1, [38, -14, 41, 56, -8, 56]],
];
const V1_SIZE = 60, V1_LOW = -15, V1_TOP = 1;

const SLICE = 1.6;                   // ms a frame while a volume is built
const MAX_CELLS = 2600000;           // (a wild plan: no moods rather than a stall)
const NEAR = 28;                     // a hive's moods are made ready this far outside its extent
const A = 0.62;                      // how far light flows on from cell to cell
const EASE = 0.02;                   // at most this much of a mood comes or goes in a frame
const toward = (v, t, k) => (Math.abs(t - v) <= k ? t : v + (t > v ? k : -k));
const c01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
const ON = 0, PW = 1, DEAD = 4, TIME = 5, WAIT = 6, DUSTY = 7, IN = 8;      // (Mood.f)
const MOTES = 220, SHAFT = 120, BOX = 13;     // specks of dust, how many of them hang in the Paddock's shaft, the metres their cloud repeats in
// (a device material's per-draw values, as bmat.js APPLY sets them: written here so that this module needs none of it)
function apply(renderer, scene, camera, geometry, material) {
  const u = material.uniforms, d = this.userData.dv;
  for (const k in d) if (u[k]) u[k].value = d[k];
  material.uniformsNeedUpdate = true;
}

// ---- the volume's loops, each over a range of cells (st: 1 an open cell; cell: the open cells in order, at: a cell's place in it;
// V: eight numbers a cell - the lamps' colour, the air, the fill's colour, the weight)
function sources(st, src, wt, cell, at, V, table, i0, i1, j) {
  for (let i = i0; i < i1; i++) {
    if (!st[i]) continue;
    cell[j] = i; at[i] = j;
    if (src[i]) { const m = table[src[i] - 1], k = wt[i] / 255, o = j * 8; for (let c = 0; c < 8; c++) V[o + c] = m[c] * k; }
    j++;
  }
  return j;
}
// the open cell before each along an axis (-1: none): a 0 x, 1 z, 2 y
function links(from, cell, at, st, step, a, w, WH, j0, j1) {
  for (let j = j0; j < j1; j++) {
    const i = cell[j];
    from[j] = i < step || !st[i - step] || (a === 0 ? i % w === 0 : a === 2 && i % WH < w) ? -1 : at[i - step];
  }
}
function flow(V, from, j0, j1) {
  for (let j = j0; j < j1; j++) {
    if (from[j] < 0) continue;
    const a = j * 8, b = from[j] * 8;
    V[a] += (V[b] - V[a]) * A; V[a + 1] += (V[b + 1] - V[a + 1]) * A; V[a + 2] += (V[b + 2] - V[a + 2]) * A; V[a + 3] += (V[b + 3] - V[a + 3]) * A;
    V[a + 4] += (V[b + 4] - V[a + 4]) * A; V[a + 5] += (V[b + 5] - V[a + 5]) * A; V[a + 6] += (V[b + 6] - V[a + 6]) * A; V[a + 7] += (V[b + 7] - V[a + 7]) * A;
  }
}
function flowBack(V, from, j0, j1) {
  for (let j = j1 - 1; j >= j0; j--) {
    if (from[j] < 0) continue;
    const b = j * 8, a = from[j] * 8;
    V[a] += (V[b] - V[a]) * A; V[a + 1] += (V[b + 1] - V[a + 1]) * A; V[a + 2] += (V[b + 2] - V[a + 2]) * A; V[a + 3] += (V[b + 3] - V[a + 3]) * A;
    V[a + 4] += (V[b + 4] - V[a + 4]) * A; V[a + 5] += (V[b + 5] - V[a + 5]) * A; V[a + 6] += (V[b + 6] - V[a + 6]) * A; V[a + 7] += (V[b + 7] - V[a + 7]) * A;
  }
}
function pack(D, V, cell, st, src, half, j0, j1) {
  for (let j = j0; j < j1; j++) {
    const i = cell[j] * 4, o = j * 8, k = V[o + 7];
    if (!(k > 1e-6)) { st[cell[j]] = 0; continue; }
    const g = 255 / k, h = half + i, m = src[cell[j]];
    D[i] = Math.min(255, V[o] * g * 0.5); D[i + 1] = Math.min(255, V[o + 1] * g * 0.5); D[i + 2] = Math.min(255, V[o + 2] * g * 0.5); D[i + 3] = Math.min(255, V[o + 3] * g);
    D[h] = Math.min(255, V[o + 4] * g + 0.5); D[h + 1] = Math.min(255, V[o + 5] * g + 0.5); D[h + 2] = Math.min(255, V[o + 6] * g + 0.5); D[h + 3] = m ? MOODS[NAMES[m - 1]][4] * CODE : 0;
  }
}
function spread(D, st, step, pass, half, i0, i1) {
  for (let i = i0; i < i1; i++) {
    if (st[i]) continue;
    const u = st[i - step], v = st[i + step], a = u && u !== pass, b = v && v !== pass;
    if (!a && !b) continue;
    const p = (a ? i - step : i + step) * 4, q = (b ? i + step : i - step) * 4, o = i * 4;
    for (let c = 0; c < 4; c++) { D[o + c] = (D[p + c] + D[q + c]) >> 1; D[half + o + c] = c < 3 ? (D[half + p + c] + D[half + q + c]) >> 1 : D[half + p + c]; }
    st[i] = pass;
  }
}

export class Mood {
  constructor(game, hub) {
    this.game = game;
    this.hub = hub;
    this.key = '';                   // the hive whose volume is laid (its id and its plan's version)
    this.id = '';
    this.vol = null;                 // {o: corner, w, h, d, data, y: [bounds, top], c: column, f: floors, seen}
    this._gen = null;                // the volume being built
    this._job = null;
    this._fails = 0;
    this.f = new Float64Array(9);    // what moves every frame: how much is on, the decks' power (3), how dead, the time, the rest till a rebuild, the dust, how far inside
    this.f[1] = this.f[2] = this.f[3] = 1;
    this._s = new Float32Array(8);   // (at's reading)
    this._air = new Float32Array(4);
    this.motes = null;               // dust in the air (one draw, only in the halls that have it)
  }

  get on() { return this.f[ON]; }
  get dead() { return this.f[DEAD]; }
  get time() { return this.f[TIME]; }
  get inside() { return this.f[IN]; }

  // ---------------------------------------------------------------------------------------------- the frame
  update(dt, camera) {
    const cam = camera || this.game.camera, p = cam && cam.position, w = this.game.world, f = this.f;
    if (!p || !w || !w.materials) return;
    const step = dt > 0 ? dt : 0;
    f[TIME] = (f[TIME] + step) % 7200;
    const job = this._nearest(p), key = job ? job.key : '';
    if (this._gen && key !== this._job.key) { this._gen = null; this._job = null; }      // (another hive while one is built)
    // laid over another hive (or none): faded out first, then the new one built and laid
    if (key === '' || key !== this.key) {
      f[ON] = toward(f[ON], 0, EASE);
      if (f[ON] <= 0 && key && !this._gen && this._fails < 3) this._start(job);
    } else if (this.vol) {
      f[ON] = toward(f[ON], 1, EASE);
      // more of the hive has loaded since: built again in the background, and swapped in
      if (this.vol.unseen > 0 && !this._gen) {
        f[WAIT] += step;
        if (f[WAIT] > 4) { f[WAIT] = 0; if (this._loaded(this.vol) > this.vol.seen) this._start(job); }
      }
    }
    if (this._gen) this._build1step();
    this._power(step);
    this._write(p, w);
    this._motes(step, p);
  }
  // a frame's share of the building
  _build1step() {
    try {
      const t0 = performance.now();
      let r;
      do r = this._gen.next(); while (!r.done && performance.now() - t0 < SLICE);
      if (r.done) { this._gen = null; if (r.value) this._lay(r.value, this._job); this._job = null; }
    } catch (e) { this._gen = null; this._job = null; this._fails++; console.warn('hollow mood:', e); }
  }

  // the hive to light: the planned one whose extent (grown) holds the camera, else a first-generation one near it
  _nearest(p) {
    const D = this.hub && this.hub.decks, P = D && D.planAt ? D.planAt(p.x, p.z, NEAR) : null;
    if (P) { const k = P._moodKey || (P._moodKey = P.id + '/' + P.v); const J = this._j || (this._j = {}); J.key = k; J.plan = P; J.v1 = null; return J; }
    const L = this.game.hives;
    if (Array.isArray(L)) for (let i = 0; i < L.length; i++) {
      const h = L[i];
      if (!h || typeof h.x !== 'number' || typeof h.z !== 'number' || typeof h.y !== 'number' || (D && D.plan && D.plan(h.id))) continue;
      if (Math.abs(p.x - h.x) > 30 + NEAR || Math.abs(p.z - h.z) > 30 + NEAR || p.y > h.y + 40) continue;
      const J = this._j || (this._j = {});
      J.key = h._moodKey || (h._moodKey = h.id + '/1'); J.plan = null; J.v1 = h;
      return J;
    }
    return null;
  }
  _start(job) {
    this._job = { key: job.key, plan: job.plan, v1: job.v1 };
    this._gen = job.plan ? this._build(this._room2(job.plan)) : this._build1(job.v1);
  }
  _lay(v, job) {
    const old = UNI.uMoodTex.value;
    const tx = new THREE.Data3DTexture(v.data, v.w, v.h, v.d * 2);
    tx.format = THREE.RGBAFormat; tx.type = THREE.UnsignedByteType; tx.minFilter = tx.magFilter = THREE.LinearFilter;
    tx.wrapS = tx.wrapT = tx.wrapR = THREE.ClampToEdgeWrapping; tx.generateMipmaps = false; tx.unpackAlignment = 4; tx.needsUpdate = true;
    UNI.uMoodTex.value = tx;
    if (old) old.dispose();
    this.vol = v; this.key = job.key; this.id = String((job.plan || job.v1).id); this.v1 = !job.plan; this.f[WAIT] = 0;
    put(UNI.uMoodS, 1 / v.w, 1 / v.h, 1 / v.d, 0.5 / (v.d * 2)); put(UNI.uMoodY, v.y[0], v.y[1], v.y[2]); put(UNI.uMoodF, v.f[0], v.f[1], v.f[2]);
    UNI.uMoodC.value[0] = v.c[0]; UNI.uMoodC.value[1] = v.c[1];
  }
  // each deck's power and the hive's life, never faster than a full change in a second and a bit
  _power(dt) {
    const f = this.f, k = Math.min(EASE, dt * 0.8), C = this.hub && this.hub.conduits, L = C && C.levels && this.id ? C.levels.get(this.id) : null;
    for (let i = 0; i < 3; i++) f[PW + i] = toward(f[PW + i], L && L.pw && typeof L.pw[i] === 'number' ? c01(L.pw[i]) : 1, k);
    let alive = true;
    const H = this.game.hives;
    if (Array.isArray(H)) for (let i = 0; i < H.length; i++) if (H[i] && H[i].alive === false && String(H[i].id) === this.id) alive = false;
    f[DEAD] = toward(f[DEAD], alive ? 0 : 1, k * 0.5);
  }
  _write(p, w) {
    const f = this.f, v = this.vol, on = v ? f[ON] * f[ON] * (3 - 2 * f[ON]) : 0;
    put(UNI.uMoodO, v ? v.o[0] : 0, v ? v.o[1] : 0, v ? v.o[2] : 0, on);
    f[IN] = 0;
    if (!on) return;
    put(UNI.uMoodP, f[PW], f[PW + 1], f[PW + 2], f[DEAD]);
    const sg = this.hub && this.hub.devices && this.hub.devices.sig;
    UNI.uMoodC.value[2] = f[TIME]; UNI.uMoodC.value[3] = sg ? c01(sg.breath || 0) : 0;
    const sh = w.materials.shared, fog = sh.uHaze ? Math.min(1, sh.uHaze.value * 600) : 1;
    UNI.uMoodY.value[3] = fog;
    // the air where the camera is, easing (a jump from hall to hall never cuts)
    const S = this.at(p.x, p.y, p.z), a = this._air, q = UNI.uMoodA.value, first = q[3] === 0;
    const k = first ? 1 : 0.06;
    if (S) { const h = 0.45 + 0.85 * S[3]; a[0] = S[4] * h + S[0] * 0.04; a[1] = S[5] * h + S[1] * 0.04; a[2] = S[6] * h + S[2] * 0.04; a[3] = S[3]; }
    for (let i = 0; i < 3; i++) q[i] += (a[i] - q[i]) * k;
    q[3] = Math.max(1e-4, q[3] + (a[3] - q[3]) * k);
    // the programs that only fade into the shared fog colour (sparks, tethers, motes) fade into this air down here
    const inn = S ? on * c01((v.y[2] - p.y) / 3) : 0, U = this.hub && this.hub.devices && this.hub.devices.U;
    f[IN] = inn;
    if (inn > 0 && U && U.uFogColor && U.uHaze) {
      const c = U.uFogColor.value;
      c.r += (q[0] - c.r) * inn; c.g += (q[1] - c.g) * inn; c.b += (q[2] - c.b) * inn;
      U.uHaze.value += (q[3] * 0.05 * fog - U.uHaze.value) * inn;
    }
  }

  // the effect of the cell a point lies in (PULSE...)
  _fx(x, y, z) {
    const v = this.vol, ix = Math.floor(x) - v.o[0], iy = Math.floor(y) - v.o[1], iz = Math.floor(z) - v.o[2];
    return ix < 0 || iy < 0 || iz < 0 || ix >= v.w || iy >= v.h || iz >= v.d ? 0 : Math.round(v.data[(v.w * v.h * v.d + ix + v.w * (iy + v.h * iz)) * 4 + 3] / CODE);
  }
  // dust hanging in the light of the Mill Hall and the Paddock: a cloud of specks that goes with the camera, each keeping its own
  // place in the world (a box of BOX metres that repeats), drifting, in the colour of the lamps. In the Paddock most of them
  // hang in the shaft its daylight comes down, in the sky's own light: bright at noon, a few blue sparks at night
  _motes(dt, p) {
    const F = this.f;
    if (!this.vol || F[ON] <= 0) { if (this.motes) this.motes.o.visible = false; return; }
    const fx = this._fx(p.x, p.y, p.z), G = this.game.settings && this.game.settings.graphics;
    F[DUSTY] = toward(F[DUSTY], (fx === SIDE || fx === DUST) && !(G && G.ambient_particles === false) ? 1 : 0, 0.02);
    if (F[DUSTY] <= 0) { if (this.motes) this.motes.o.visible = false; return; }
    if (!this.motes) {
      const D = this.hub && this.hub.devices, mat = D && D.S && D.S.m && D.S.m.imp;
      if (!mat || !D.group) return;
      const g = new THREE.BufferGeometry(), a = new Float32Array(MOTES * 3), c = new Float32Array(MOTES * 3), z = new Float32Array(MOTES), q = new Float32Array(MOTES * 4);
      let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < MOTES; i++) { z[i] = 0.008 + rnd() * rnd() * 0.02; q[i * 4] = rnd() * BOX; q[i * 4 + 1] = rnd() * BOX; q[i * 4 + 2] = rnd() * BOX; q[i * 4 + 3] = rnd() * 6.28; }
      g.setAttribute('position', new THREE.BufferAttribute(a, 3).setUsage(THREE.DynamicDrawUsage));
      g.setAttribute('color', new THREE.BufferAttribute(c, 3).setUsage(THREE.DynamicDrawUsage));
      g.setAttribute('size', new THREE.BufferAttribute(z, 1));
      g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
      const o = new THREE.Points(g, mat);
      o.name = 'hollow-dust'; o.frustumCulled = false; o.renderOrder = 12; o.onBeforeRender = apply;
      o.userData.dv = { uColor: new THREE.Color(1, 1, 1), uI: 1, uSize: 1 }; o.userData.air = true;
      D.group.add(o);
      this.motes = { o, q, a, c };
    }
    const M = this.motes, t = F[TIME], S = this.at(p.x, p.y, p.z);
    M.o.visible = !!S;
    if (!S) return;
    const Y = fx === DUST ? this.vol.sky : null, n0 = Y ? SHAFT : 0, low = Y ? 0.45 : 1;
    const m = Math.max(S[0], S[1], S[2], 1e-3), k0 = F[DUSTY] * Math.min(1, m) * 0.55 * F[ON] * low, cr = (S[0] / m) * k0, cg = (S[1] / m) * k0, cb = (S[2] / m) * k0, q = M.q, a = M.a, c = M.c;
    if (Y) {
      const U = this.game.world.materials.shared, dl = U.uDaylight.value, A0 = U.uAmbColor.value, S0 = U.uSunColor.value, k = F[DUSTY] * F[ON], h = Y[3] - Y[2];
      const r = ((A0.r * 0.5 + S0.r * 0.6) * dl + 0.05) * k, g = ((A0.g * 0.5 + S0.g * 0.6) * dl + 0.08) * k, b = ((A0.b * 0.5 + S0.b * 0.6) * dl + 0.16) * k;
      for (let i = 0; i < SHAFT; i++) {
        const o = i * 3, f = q[i * 4 + 3], u = q[i * 4 + 1] / BOX - t * 0.0035, y = (u - Math.floor(u)) * h, w = 1.05 + (h - y) * 0.05;       // (it widens a little on its way down)
        a[o] = Y[0] + (q[i * 4] / BOX - 0.5) * 2 * w + Math.sin(t * 0.17 + f) * 0.12; a[o + 1] = Y[2] + y; a[o + 2] = Y[1] + (q[i * 4 + 2] / BOX - 0.5) * 2 * w + Math.cos(t * 0.13 + f * 3) * 0.12;
        const e = c01(y / 1.5) * (0.6 + 0.4 * Math.sin(t * 0.8 + f * 5));
        c[o] = r * e; c[o + 1] = g * e; c[o + 2] = b * e;
      }
    }
    for (let i = n0; i < MOTES; i++) {
      const f = q[i * 4 + 3], o = i * 3;
      let x = q[i * 4] + Math.sin(t * 0.13 + f) * 0.7 + t * 0.05 - p.x, y = q[i * 4 + 1] - t * 0.035 + Math.sin(t * 0.21 + f * 2) * 0.25 - p.y, z = q[i * 4 + 2] + Math.cos(t * 0.11 + f * 3) * 0.7 - p.z;
      x -= Math.floor(x / BOX + 0.5) * BOX; y -= Math.floor(y / BOX + 0.5) * BOX; z -= Math.floor(z / BOX + 0.5) * BOX;
      const d = Math.sqrt(x * x + y * y + z * z), e = c01((BOX * 0.5 - d) / 2) * c01((d - 0.35) / 0.5) * (0.65 + 0.35 * Math.sin(t * 0.9 + f * 5));
      a[o] = p.x + x; a[o + 1] = p.y + y; a[o + 2] = p.z + z; c[o] = cr * e; c[o + 1] = cg * e; c[o + 2] = cb * e;
    }
    M.o.geometry.attributes.position.needsUpdate = true; M.o.geometry.attributes.color.needsUpdate = true;
  }

  // the hall at a point, for what is lit in script (people, halos): [the lamps' r, g, b, the air's density, the fill's r, g, b,
  // the effect], with the hive's power and life in them; null where there is no mood. One array, overwritten each call
  at(x, y, z) {
    const v = this.vol, s = this._s;
    if (!v || this.f[ON] <= 0) return null;
    const fx = x - v.o[0] - 0.5, fy = y - v.o[1] - 0.5, fz = z - v.o[2] - 0.5;
    if (fx < 0 || fy < 0 || fz < 0 || fx >= v.w - 1 || fy >= v.h - 1 || fz >= v.d - 1 || y >= v.y[2]) return null;
    const ix = Math.floor(fx), iy = Math.floor(fy), iz = Math.floor(fz), tx = fx - ix, ty = fy - iy, tz = fz - iz, d = v.data, half = v.w * v.h * v.d * 4;
    for (let c = 0; c < 8; c++) s[c] = 0;
    for (let q = 0; q < 8; q++) {
      const k = (q & 1 ? tx : 1 - tx) * (q & 2 ? ty : 1 - ty) * (q & 4 ? tz : 1 - tz);
      if (k <= 0) continue;
      const i = ((ix + (q & 1)) + v.w * ((iy + ((q >> 1) & 1)) + v.h * (iz + (q >> 2)))) * 4;
      s[0] += d[i] * k; s[1] += d[i + 1] * k; s[2] += d[i + 2] * k; s[3] += d[i + 3] * k;
      s[4] += d[half + i] * k; s[5] += d[half + i + 1] * k; s[6] += d[half + i + 2] * k;
    }
    if (s[4] + s[5] + s[6] < 1) return null;
    const pw = this.f[this._fx(x, y, z) === BELOW ? PW + 2 : y >= v.y[0] ? PW : y >= v.y[1] ? PW + 1 : PW + 2], u = c01((pw - 0.05) / 0.55), up = u * u * (3 - 2 * u), f = (0.42 + 0.58 * up) / 255;
    s[0] *= (0.26 + 0.74 * up) * 2 / 255; s[1] *= (0.17 + 0.83 * up) * 2 / 255; s[2] *= (0.14 + 0.86 * up) * 2 / 255; s[3] /= 255; s[4] *= f; s[5] *= f; s[6] *= f;
    if (this.f[DEAD] > 0) {
      const l = (s[0] + s[1] + s[2]) * 0.4, k = this.f[DEAD];
      s[0] += (l * 0.13 - s[0]) * k; s[1] += (l * 0.15 - s[1]) * k; s[2] += (l * 0.165 - s[2]) * k;
      s[4] += (0.062 - s[4]) * k; s[5] += (0.07 - s[5]) * k; s[6] += (0.078 - s[6]) * k;
    }
    return s;
  }
  // how a person stands in it: out = [r, g, b, strength], the colour's strongest part 1 (blk: the lamps' flood there, 0..1)
  lit(x, y, z, blk, out) {
    const s = this.at(x, y, z);
    if (!s) return false;
    const k = blk * blk * blk * blk * 5.5;                       // (moodLight's own curve)
    const r = s[0] * k + s[4] * 1.9, g = s[1] * k + s[5] * 1.9, b = s[2] * k + s[6] * 1.9, m = Math.max(r, g, b, 1e-3);
    out[0] = r / m; out[1] = g / m; out[2] = b / m; out[3] = m * this.f[ON];
    return true;
  }

  // ---------------------------------------------------------------------------------------------- the volume
  // what is painted: a planned hive's halls, the faint first (the ways between), the named halls over them
  _room2(P) {
    const e = P.ext, list = [], push = (m, k, b, ring) => { const i = NAMES.indexOf(m); if (i >= 0) list.push({ i, k, b, ring }); };
    let col = null, sky = null;
    for (const W of P.wells) { if (W.id === 'column') col = W.box; if (W.id === 'light') sky = W.box; }
    const cx = col ? (col[0] + col[3] + 1) / 2 : (e[0] + e[2] + 1) / 2, cz = col ? (col[2] + col[5] + 1) / 2 : (e[1] + e[3] + 1) / 2;
    const b1 = P.byDeck[1] && P.byDeck[2] ? P.bound[1] : -1e4, b2 = P.byDeck[2] && P.byDeck[3] ? P.bound[2] : -1e4;
    const cut = (names, k, b) => {                          // a box through several decks: each part in its own deck's
      const at = [[1e4, b1], [b1, b2], [b2, -1e4]];
      at.forEach(([hi, lo], i) => { const y0 = Math.max(b[1], Math.ceil(lo)), y1 = Math.min(b[4], Math.ceil(hi) - 1); if (y0 <= y1) push(names[i], k, [b[0], y0, b[2], b[3], y1, b[5]]); });
    };
    const ways = ['way1', 'way2', 'way3'], H = P.halls;
    for (const h of H) if (h.kind === 'throat') push(ways[h.deck - 1] || 'way1', 0.6, h.box, 24);
    for (const h of H) {
      if (h.deck < 1) continue;
      const w = ways[h.deck - 1] || 'way1';
      if (h.kind === 'corridor') push(w, 0.1, h.box); else if (h.kind === 'spoke') push(w, 0.6, h.box); else if (h.kind === 'alcove') push(w, 0.03, h.box);
      else if (h.kind === 'stair') cut(ways, 0.4, h.box);
    }
    for (const Q of P.portals) if (Q.a === 0 || Q.b === 0) cut(['gate', 'way2', 'way3'], 0.4, Q.box);
    for (const h of H) {
      if (h.deck < 1) continue;
      const g = HALLS.find((q) => q[0].test(h.id));
      if (g) push(g[1], h.kind === 'corridor' || (h.kind === 'alcove' && g[1] !== 'niche') ? 0.3 : 1, h.box);
      else if (!WAYS.test(h.kind)) push(h.deck > 1 && h.box[4] - h.box[1] >= TALL ? 'yard' : PLAIN[h.deck - 1] || 'plain1', 1, h.box);
    }
    if (col) cut(['landing1', 'landing2', 'landing3'], 1, col);
    const f = [1, 2, 3].map((k) => (P.byDeck[k] ? P.byDeck[k].y0 : P.low));
    return { list, x0: e[0] - 1, x1: e[2] + 1, z0: e[1] - 1, z1: e[3] + 1, y0: P.low - 2, y1: P.surf - 1, y: [b1, b2, P.surf - 2], c: [cx, cz], f, sky: sky ? [(sky[0] + sky[3] + 1) / 2, (sky[2] + sky[5] + 1) / 2, f[0], sky[4] + 1] : null };
  }
  // a first-generation hive: which way its square is turned is read from the world (its halls open, the rock between them not)
  *_build1(h) {
    const w = this.game.world, X = Math.floor(h.x) - V1_SIZE / 2, Z = Math.floor(h.z) - V1_SIZE / 2, y = Math.floor(h.y), n = V1_SIZE - 1;
    const turn = [(x, z) => [x, z], (x, z) => [n - z, x], (x, z) => [n - x, n - z], (x, z) => [z, n - x]];
    const open = (r, lx, ly, lz) => { const q = turn[r](lx, lz), id = w.get(X + q[0], y + ly, Z + q[1]); return id < 0 ? -1 : T.opaque[id] ? 0 : 1; };
    let best = -1, bs = 0;
    for (let r = 0; r < 4; r++) {
      let ok = 0, all = 0;
      for (const [, k, b] of V1) if (k === 1) for (let i = 1; i < 4; i++) for (let j = 1; j < 4; j++) {
        const o = open(r, Math.round(b[0] + ((b[3] - b[0]) * i) / 4), b[1] + 3, Math.round(b[2] + ((b[5] - b[2]) * j) / 4));
        if (o >= 0) { all++; ok += o; }
      }
      for (const [lx, lz] of [[1, 1], [38, 8], [1, 30], [52, 24], [21, 9], [37, 48], [2, 48], [58, 58]]) { const o = open(r, lx, -11, lz); if (o >= 0) { all++; ok += 1 - o; } }
      if (all > 30 && ok / all > bs) { bs = ok / all; best = r; }
      yield;
    }
    if (best < 0 || bs < 0.7) return null;
    const list = V1.map(([m, k, b]) => {
      const a = turn[best](b[0], b[2]), c = turn[best](b[3], b[5]);
      return { i: NAMES.indexOf(m), k, b: [X + Math.min(a[0], c[0]), y + b[1], Z + Math.min(a[1], c[1]), X + Math.max(a[0], c[0]), y + b[4], Z + Math.max(a[1], c[1])] };
    });
    const c = turn[best](28, 28);
    return yield* this._build({ list, x0: X, x1: X + n, z0: Z, z1: Z + n, y0: y + V1_LOW, y1: y + V1_TOP, y: [-1e4, -1e4, y + V1_TOP - 1], c: [X + c[0], Z + c[1]], f: [y - 14, y - 14, y - 14] });
  }
  // how many chunks of a volume are here
  _loaded(v) {
    let n = 0;
    for (let cx = v.o[0] >> 4; cx <= (v.o[0] + v.w - 1) >> 4; cx++) for (let cz = v.o[2] >> 4; cz <= (v.o[2] + v.d - 1) >> 4; cz++) { const c = this.game.world.chunk(cx, cz); if (c && c.ids) n++; }
    return n;
  }
  *_build(R) {
    const w = R.x1 - R.x0 + 1, h = R.y1 - R.y0 + 1, d = R.z1 - R.z0 + 1, N = w * h * d, WH = w * h, world = this.game.world;
    if (!(N > 0) || N > MAX_CELLS) return null;
    const out = { o: [R.x0, R.y0, R.z0], w, h, d, data: null, y: R.y, c: R.c, f: R.f, sky: R.sky || null, seen: 0, unseen: 0 };
    out.seen = this._loaded(out);
    out.unseen = ((R.x1 >> 4) - (R.x0 >> 4) + 1) * ((R.z1 >> 4) - (R.z0 >> 4) + 1) - out.seen;
    // the open cells: the world's own where its chunk is here, the halls' boxes where it is not
    const st = new Uint8Array(N), src = new Uint8Array(N), wt = new Uint8Array(N), opq = T.opaque;
    yield;
    for (let z = 0; z < d; z++) {
      for (let x = 0; x < w; x++) {
        const X = R.x0 + x, Z = R.z0 + z, c = world.chunk(X >> 4, Z >> 4);
        if (!c || !c.ids) continue;
        const H = c.ids.length >> 8, base = (((X & 15) << 4) | (Z & 15)) * H, o = x + WH * z;
        for (let y = 0; y < h; y++) { const Y = R.y0 + y; if (Y >= 0 && Y < H && !opq[c.ids[base + Y]]) st[o + y * w] = 1; }
      }
      if ((z & 3) === 3) yield;
    }
    for (const q of R.list) {
      const b = q.b, k = Math.max(1, Math.round(q.k * 255));
      for (let z = Math.max(0, b[2] - R.z0); z <= Math.min(d - 1, b[5] - R.z0); z++) for (let x = Math.max(0, b[0] - R.x0); x <= Math.min(w - 1, b[3] - R.x0); x++) {
        if (q.ring && Math.hypot(R.x0 + x + 0.5 - R.c[0], R.z0 + z + 0.5 - R.c[1]) < q.ring) continue;
        const here = world.loadedAt(R.x0 + x, R.z0 + z);
        for (let y = Math.max(0, b[1] - R.y0); y <= Math.min(h - 1, b[4] - R.y0); y++) {
          const i = x + w * y + WH * z;
          if (!here && !q.ring) st[i] = 1;
          if (st[i]) { src[i] = q.i + 1; wt[i] = k; }
        }
      }
      yield;
    }
    // the light: each open cell's own mood by its weight, then let run along x, z and y through what is open, twice
    let n = 0;
    for (let i = 0; i < N; i++) n += st[i];
    const cell = new Int32Array(n), at = new Int32Array(N), V = new Float32Array(n * 8), from = [new Int32Array(n), new Int32Array(n), new Int32Array(n)], steps = [1, WH, w], table = NAMES.map((q) => { const m = MOODS[q]; return Float32Array.of(m[0][0] * m[1], m[0][1] * m[1], m[0][2] * m[1], m[3], m[2][0], m[2][1], m[2][2], 1); });
    yield;
    let j = 0;
    for (let i0 = 0; i0 < N; i0 += 16384) { j = sources(st, src, wt, cell, at, V, table, i0, Math.min(N, i0 + 16384), j); yield; }
    for (let a = 0; a < 3; a++) for (let j0 = 0; j0 < n; j0 += 8192) { links(from[a], cell, at, st, steps[a], a, w, WH, j0, Math.min(n, j0 + 8192)); yield; }
    for (let round = 0; round < 2; round++) for (let a = 0; a < 3; a++) {
      for (let j0 = 0; j0 < n; j0 += 4096) { flow(V, from[a], j0, Math.min(n, j0 + 4096)); yield; }
      for (let j1 = n; j1 > 0; j1 -= 4096) { flowBack(V, from[a], Math.max(0, j1 - 4096), j1); yield; }
    }
    // packed; the rock's outermost cells take their open neighbours' light, so a face blends with nothing black beside it
    const D = out.data = new Uint8Array(N * 8);
    yield;
    for (let j0 = 0; j0 < n; j0 += 8192) { pack(D, V, cell, st, src, N * 4, j0, Math.min(n, j0 + 8192)); yield; }
    [1, w, WH].forEach((q, i) => { steps[i] = q; });
    for (let a = 0; a < 3; a++) for (let i0 = steps[a]; i0 < N - steps[a]; i0 += 32768) { spread(D, st, steps[a], a + 11, N * 4, i0, Math.min(N - steps[a], i0 + 32768)); yield; }
    return out;
  }

  dispose() {
    this._gen = null; this._job = null; this.vol = null; this.f[ON] = 0; this.key = '';
    UNI.uMoodO.value[3] = 0;
    if (this.motes) { this.motes.o.removeFromParent(); this.motes.o.geometry.dispose(); this.motes = null; }
    const t = UNI.uMoodTex.value;
    UNI.uMoodTex.value = null;
    if (t) t.dispose();
  }
}

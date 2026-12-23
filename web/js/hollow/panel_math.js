// The device panel's shared pure maths in the browser (CONTROLS 6.2, integration N-15): the twin of
// sentient/hollow/panel_math.py - the same functions under the same names (camelCase here, snake_case there), the same
// constants and the same rounding, proved equal bit for bit on grids and junk by tests/test_hollow_panel_math.py.
//
// No imports: the panel renderer, the part library, the glyph painter and the Node tests all read it as it is.
//
// What is here: the Display Stand's primitives (roundD, num, c01, clamp), the vitals bands and load words (BANDS, band,
// loadWord, LOAD_WORDS, VITALS), diaOf, hbGdl, pltCount; every kind's load on her (load(kind, x): the panel's toll,
// 0..1, all 56 kinds) and the projection of every kind that holds someone or has a dial (proj(kind, x), projOrrery(x)
// ...: the toll and what a dragged dial would do); IN, the inputs each kind reads (default and range); NO_EXPOSURE, the
// fifteen kinds that hold nobody (load 0 whatever the values; every kind is in PROJ_KINDS or NO_EXPOSURE, the censer in
// both); the rates the kinds' procedures share with their panels (orreryRate, orreryProj, thornTitre, titreCurve,
// bloomMob, bloomCurve, galvanicQ, galvanicPower, throughput, lungRhythm, lavageAirC, powerF); the one-way dial rule
// (dialRange, dialTake); fnv1a32 and mulberry32 (util.js strHash and rng, bit for bit); the glyph locks (lockKey,
// lockPattern, lockOk, pinsOk, timingPhase, timingOk, alignQuality) and the timing ring's glow (timingGlow: dimmest where
// a press is judged right); the glyph script (glyphWord, glyphNum, glyphLine, glyphParts, glyphStrokes, GLYPHS); the
// cosmetics' cleaning (cleanCos, cosDefault, cosDec), presetName, PRESET_KIND_MAX, PRESET_ALL_MAX; the constants
// (EXPOSURE, PHASE_PERIOD, TIMING_WIN, HOLD_MARGIN, holdOk, GAME_HOUR); FUNCS, the functions a widget source may name as
// pm:<fn>(...), keyed by their snake_case names.
//
// A kind feeds its load with its dials, its state flags and its rates as its procedure computes them now (while the
// framework eases her: its rates 0, or the stop flag its formula names); a time held is held_for (clock s since she was
// put in), never the exposure component held_s.
// The Memory Loom's dial is `filaments` (decisions D-6); the Choir Lung's load has no pacing term (audit F5).
//
// Rules that keep the two languages equal: only + - * / and comparisons on floats (no Math.pow on a value, no exp, sin
// or log - their last bit differs between V8 and libm); max, min and clamp written with comparisons (mx, mn), never
// Math.max / Math.min; every returned number passes through z (-0 becomes 0). Junk: a display conversion (band,
// loadWord, diaOf, hbGdl, pltCount) answers null; a rate, load or projection reads junk as its default; a hash of a
// non-string throws a TypeError, as in Python. Tuples in Python are arrays here ([tone, word], [cfg, changed]).

// ------------------------------------------------------------------------------------------------------ constants
export const GAME_HOUR = 50.0;
export const GAME_DAY = 24.0 * GAME_HOUR;
export const PHASE_PERIOD = 2.4;
export const TIMING_WIN = 0.22;
export const HOLD_MARGIN = 0.15;
export const CFG_KEYS_MAX = 32;
export const PRESET_NAME_MAX = 24;
export const PRESET_KIND_MAX = 8;
export const PRESET_ALL_MAX = 64;
export const ALIGN_SPAN = 0.1;
export const GLOW_MID = 0.78, GLOW_SWING = 0.22;
export const POWER_FULL = 0.6;

export const EXPOSURE = Object.freeze(['draw_ml', 'plasma_ml', 'strain', 'energy', 'hoarse', 'hush', 'bone', 'fever',
  'cold', 'heat', 'pain', 'sed', 'nausea', 'head', 'eye', 'nerve', 'hand', 'pressure', 'field', 'fear', 'thirst',
  'hunger', 'dose', 'ache', 'reading', 'voice', 'lancet', 'grip', 'spo2', 'held_s', 'held_after']);

export const ORRERY_ML = 58.0;
export const ORRERY_CAP_ML = 290.0;
export const ORRERY_HB_STOP = 0.25;
export const HB_PER_UNIT = 0.069;
export const HAEM_UNIT_ML = 100.0;
export const SPIN_PLT = 0.08;
export const SPIN_PLT_STOP = 0.35;
export const BELLOWS_ML = 35.0;
export const BELLOWS_CAP_ML = 300.0;
export const FRAME_ML = 250.0;
export const COCOON_LEACH = 0.03;
export const COCOON_FLOOR = 0.6;
export const HOARSE_REF = 0.06;
export const ORGAN_HOARSE = 0.06;
export const LEXICON_HOARSE = 0.08;
export const MURMUR_HOARSE = 0.08;
export const CONSOLER_HUSH = 0.02;
export const INMOST_S = 12.0 * GAME_HOUR;
export const LUNG_S = 8.0 * GAME_HOUR;
export const DROVER_CAP = 1.1;
export const LAVAGE_AIR_C = 45.0;
export const LAVAGE_AIR_CAP = 0.89;
export const MAW_SEARCH_S = 2.0;
export const MAW_THROUGH_S = 6.0;
export const BLOOM_MOB_S = 48.0 * GAME_HOUR;
export const BLOOM_COLLECT_S = 4.0 * GAME_HOUR;
export const TITRE_FIRST = 0.5, TITRE_FIRST_DAYS = 5.0;
export const TITRE_BOOST = 0.9, TITRE_BOOST_DAYS = 3.0;
export const TITRE_FALL = 0.05;
export const TITRE_CURVE_DAYS = 12.0;
export const GALVANIC_CELL = 0.075;

// ------------------------------------------------------------------------------------------------------ primitives
const z = (v) => v + 0;
const mx = (a, b) => (a > b ? a : b);
const mn = (a, b) => (a < b ? a : b);
const own = (o, k) => o !== null && typeof o === 'object' && !Array.isArray(o) && Object.prototype.hasOwnProperty.call(o, k);
const isObj = (o) => o !== null && typeof o === 'object' && !Array.isArray(o);
const pick = (o, k) => (own(o, k) ? o[k] : undefined);

// a finite number, else d (booleans and strings are not numbers)
export function num(v, d = null) { return typeof v === 'number' && Number.isFinite(v) ? v : d; }

function decOf(d) {
  const n = num(d);
  if (n === null) return 0;
  const i = Math.trunc(n);
  return i < 0 ? 0 : i > 9 ? 9 : i;
}

// The one rounding rule both languages compute bit for bit (halves round up): floor(v * 10**d + 0.5) / 10**d, d 0..9.
export function roundD(v, d = 0) {
  if (typeof v !== 'number') return NaN;
  if (!Number.isFinite(v)) return v;
  const p = 10 ** decOf(d);
  const t = v * p + 0.5;
  if (!Number.isFinite(t)) return t / p;
  return z(Math.floor(t) / p);
}

// 0..1 from anything: junk (NaN, strings, undefined, booleans) is 0, Infinity is 1
export function c01(v) { return typeof v === 'number' && v > 0 ? (v < 1 ? v : 1) : 0; }

// v within lo..hi; NaN and anything not a number read as lo
export function clamp(v, lo = 0, hi = 1) {
  if (typeof v !== 'number' || v !== v) return lo;
  return v < lo ? lo : v > hi ? hi : z(v);
}

function flag(v) {
  if (v === true) return true;
  const f = num(v);
  return f !== null && f !== 0;
}

// ------------------------------------------------------------------------------------------------------ bands and words
export const BANDS = Object.freeze({
  hr: [[40.0, 3, 'very slow'], [50.0, 2, 'slow'], [55.0, 1, 'low'], [100.0, 0, 'steady'], [120.0, 1, 'quick'],
    [140.0, 2, 'racing'], [null, 3, 'pounding']],
  sys: [[70.0, 3, 'collapsing'], [85.0, 2, 'very low'], [95.0, 1, 'low'], [140.0, 0, 'normal'], [160.0, 1, 'high'],
    [null, 2, 'very high']],
  spo2: [[85.0, 3, 'failing'], [90.0, 2, 'very low'], [94.0, 1, 'low'], [null, 0, 'good']],
  temp: [[34.0, 3, 'dangerously cold'], [35.0, 2, 'cold'], [36.0, 1, 'cool'], [37.5, 0, 'normal'],
    [38.5, 1, 'feverish'], [39.5, 2, 'high fever'], [null, 3, 'dangerous fever']],
  pain: [[0.15, 0, 'none'], [0.4, 1, 'aching'], [0.7, 2, 'in pain'], [null, 3, 'severe']],
  stress: [[0.3, 0, 'settled'], [0.6, 1, 'strained'], [0.8, 2, 'distressed'], [null, 3, 'overwhelmed']],
  con: [[0.25, 3, 'unconscious'], [0.55, 2, 'fading'], [0.85, 1, 'drowsy'], [null, 0, 'awake']],
  fear: [[0.15, 0, 'calm'], [0.4, 1, 'uneasy'], [0.65, 2, 'afraid'], [0.85, 3, 'terrified'],
    [null, 3, 'beside herself']],
  energy: [[0.1, 3, 'spent'], [0.25, 2, 'exhausted'], [0.5, 1, 'tired'], [null, 0, 'rested']],
  thirst: [[0.3, 0, 'fine'], [0.6, 1, 'thirsty'], [0.85, 2, 'parched'], [null, 3, 'desperate']],
  hunger: [[0.3, 0, 'fine'], [0.6, 1, 'hungry'], [0.85, 2, 'starving'], [null, 3, 'desperate']],
  blood: [[0.6, 3, 'critical'], [0.7, 2, 'heavy loss'], [0.85, 1, 'pale'], [null, 0, 'full']],
  load: [[0.05, 0, 'Idle'], [0.35, 0, 'Light'], [0.6, 0, 'Steady'], [0.85, 1, 'Heavy'], [null, 2, 'At the limit']],
});
export const BAND_ALIAS = Object.freeze({ bp: 'sys' });
export const LOAD_WORDS = BANDS.load;
export const VITALS = Object.freeze(['hr', 'bp', 'spo2', 'temp', 'pain', 'stress', 'con', 'fear', 'energy', 'thirst', 'hunger', 'blood']);

// [tone, word] of v in the named band table, or null (an unknown name, v not a finite number); bp/sys take [sys, dia]
export function band(name, v) {
  if (typeof name !== 'string') return null;
  const key = own(BAND_ALIAS, name) ? BAND_ALIAS[name] : name;
  if (!own(BANDS, key)) return null;
  const rows = BANDS[key];
  if (rows === BANDS.sys && Array.isArray(v) && v.length > 0) v = v[0];
  const f = num(v);
  if (f === null) return null;
  for (const [up, tone, word] of rows) if (up === null || f < up) return [tone, word];
  return null;
}

export function loadWord(v) { const b = band('load', v); return b === null ? null : b[1]; }

export function diaOf(sys) { const f = num(sys); return f === null ? null : roundD(0.6 * f + 9.0, 0); }

export function hbGdl(hb) { const f = num(hb); return f === null ? null : roundD(13.8 - 11.2 * clamp(f, 0, 1), 1); }

export function pltCount(plt) { const f = num(plt); return f === null ? null : roundD(300.0 * (1.0 - clamp(f, 0, 1)), 0); }

// ------------------------------------------------------------------------------------------------------ shared rates
export function powerF(power) { return clamp(num(power, 1.0) / POWER_FULL, 0, 1); }

export function orreryRate(gov, power = 1.0) { return z(ORRERY_ML * clamp(num(gov, 1.0), 0, 1) * powerF(power)); }

export function orreryProj(gov, hb, ml, cap, endT, now, power = 1.0) {
  const g = clamp(num(gov, 1.0), 0.3, 1.0);
  const h0 = clamp(num(hb, 0), 0, 1);
  const m0 = mx(num(ml, 0), 0);
  const cp = mx(num(cap, ORRERY_CAP_ML), 0);
  let left = mx(num(endT, 0) - num(now, 0), 0);
  const rate = orreryRate(g, power);
  const want = rate * (left / GAME_HOUR);
  const room = mx(cp - m0, 0);
  const toStop = mx((ORRERY_HB_STOP - h0) / HB_PER_UNIT * HAEM_UNIT_ML, 0);
  const drawn = mn(mn(want, room), toStop);
  if (rate > 0 && drawn < want) left = drawn / rate * GAME_HOUR;
  const hbEnd = h0 + drawn / HAEM_UNIT_ML * HB_PER_UNIT;
  return { draw: z(rate), drawn: z(drawn), ml_end: z(m0 + drawn), hb_end: z(hbEnd), hb_gdl: hbGdl(hbEnd), left_s: z(left) };
}

function doses(ds) {
  if (!Array.isArray(ds)) return [];
  const out = [];
  for (const v of ds) { const f = num(v); if (f !== null) out.push(f); }
  out.sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  return out;
}

function titreAt(ds, t) {
  let v = 0.0;
  for (let i = 0; i < ds.length; i++) {
    const d = ds[i];
    if (d > t) break;
    const end = i + 1 < ds.length && ds[i + 1] <= t ? ds[i + 1] : t;
    const top = mx(v, i === 0 ? TITRE_FIRST : TITRE_BOOST);
    const rise = (i === 0 ? TITRE_FIRST_DAYS : TITRE_BOOST_DAYS) * GAME_DAY;
    const s = end - d;
    if (s <= rise) v = v + (top - v) * (s / rise);
    else v = mx(top - TITRE_FALL * ((s - rise) / GAME_DAY), 0);
  }
  return v;
}

export function thornTitre(ds, now) {
  const t = num(now);
  if (t === null) return 0;
  return z(clamp(titreAt(doses(ds), t), 0, 1));
}

export function titreCurve(ds0, now) {
  const ds = doses(ds0);
  const t = num(now, 0);
  const start = ds.length ? ds[0] : t;
  const pts = [];
  for (let k = 0; k <= 2 * Math.trunc(TITRE_CURVE_DAYS); k++) {
    const day = k * 0.5;
    pts.push([day, roundD(clamp(titreAt(ds, start + day * GAME_DAY), 0, 1), 3)]);
  }
  let peak = null;
  if (ds.length) {
    const last = ds.length - 1;
    peak = roundD((ds[last] - start) / GAME_DAY + (last === 0 ? TITRE_FIRST_DAYS : TITRE_BOOST_DAYS), 2);
  }
  return { pts, now: roundD((t - start) / GAME_DAY, 2), peak };
}

export function bloomMob(t0, now) {
  const t = num(now, 0);
  return clamp((t - num(t0, t)) / BLOOM_MOB_S, 0, 1);
}

export function bloomCurve(t0, now) {
  const t = num(now, 0);
  const a = num(t0, t);
  const hMob = BLOOM_MOB_S / GAME_HOUR;
  return { pts: [[0.0, 0.0], [hMob, 1.0], [hMob + BLOOM_COLLECT_S / GAME_HOUR, 1.0]], now: roundD((t - a) / GAME_HOUR, 2), v: bloomMob(a, t) };
}

export function galvanicQ(stamina, strain) {
  return z((0.4 + 0.6 * c01(stamina)) * (1.0 - clamp((num(strain, 0) - 0.5) / 0.2, 0, 1)));
}

// cells: per seat a number (a closed cell of that quality; quality 0 is a cell that shunted itself: not counted), null
// or anything else (bridged / empty / shunted), or false (a seat her will opened: the string drops)
export function galvanicPower(cells) {
  if (!Array.isArray(cells)) return 0;
  let n = 0, q = 1.0;
  for (const c of cells) {
    if (c === false) return 0;
    const f = num(c);
    if (f === null || !(f > 0)) continue;
    n += 1;
    q = mn(q, c01(f));
  }
  return n > 0 ? z(GALVANIC_CELL * n * q) : 0;
}

export function throughput(rhythm) { return z(0.85 + 0.25 * c01(rhythm)); }

export function lungRhythm(rhythm0, ease) { return z(c01(rhythm0) * (0.75 + 0.25 * clamp(num(ease, 1.0), 0.6, 1.0))); }

export function lavageAirC(air) { return roundD(LAVAGE_AIR_C * clamp(num(air, 0.6), 0, 1), 0); }

// ------------------------------------------------------------------------------------------------------ loads (the toll)
export const FLAG = 'flag';
const TIME = Object.freeze([0.0, -1e12, 1e12]);
const R = (d, lo, hi) => Object.freeze([d, lo, hi]);
// kind -> the inputs its load and projection read: name -> [default, lo, hi] or FLAG (panel_math.py IN, field for field)
export const IN = Object.freeze({
  carousel: { lancet: R(5.0, 1.0, 5.0), horn: R(1.0, 0.4, 1.0), grip: R(1.0, 0.4, 1.0), bell: R(1.0, 0.2, 1.0), halted: FLAG, locked: FLAG, muted: FLAG },
  tally: {},
  shelfward: { temp: R(36.6, 25.0, 45.0), hunger: R(0.0, 0.0, 1.0), thirst: R(0.0, 0.0, 1.0), lamp: R(18.0, 18.0, 22.0) },
  censer: { thr: R(0.6, 0.6, 0.95), disq: R(0.0, 0.0, 1.0) },
  carillon: {},
  lavage: { floor: R(0.5, 0.2, 0.5), air: R(0.6, 0.6, 1.0), vap: R(35.0, 35.0, 38.0), halted: FLAG },
  drover: { pace: R(0.9, 0.3, 0.9), own: R(1.1, 0.0, 1.1), tone: R(0.8, 0.0, 1.0), resting: FLAG },
  consoler: { hush_rate: R(CONSOLER_HUSH, 0.0, 0.2), plain: FLAG, silent: FLAG },
  mimic: { booth: R(1.0, 0.2, 1.0), covered: FLAG, idle: FLAG },
  lexicon: { hoarse_rate: R(LEXICON_HOARSE, 0.0, 0.5), resting: FLAG },
  ignition: { field: R(1.0, 0.0, 1.0), grounded: FLAG },
  lung: { held_for: R(0.0, 0.0, 1e7), ease: R(1.0, 0.6, 1.0), rhythm0: R(0.6, 0.0, 1.0), unmasked: FLAG },
  orrery: { gov: R(1.0, 0.3, 1.0), power: R(1.0, 0.0, 1.0), hb: R(0.0, 0.0, 1.0), ml: R(0.0, 0.0, 1e5), cap: R(ORRERY_CAP_ML, 0.0, 1e5), end_t: TIME, now: TIME, clamped: FLAG },
  spinneret: { clamp: R(1.0, 0.3, 1.0), power: R(1.0, 0.0, 1.0), plt: R(0.0, 0.0, 1.0), end_t: TIME, now: TIME, braked: FLAG },
  thorn: { temp: R(36.6, 30.0, 45.0), flow: R(1.0, 0.4, 1.0), power: R(1.0, 0.0, 1.0), pressing: FLAG, dose_due: FLAG },
  bellows: { press: R(1.0, 0.3, 1.0), wave: R(1.0, 0.3, 1.0), power: R(1.0, 0.0, 1.0), ml: R(0.0, 0.0, BELLOWS_CAP_ML), end_t: TIME, now: TIME, stopped: FLAG },
  bloom: { clamp: R(1.0, 0.3, 1.0), power: R(1.0, 0.0, 1.0), ache: R(0.0, 0.0, 1.0), collecting: FLAG },
  orchard: { warm: R(36.6, 36.6, 36.9) },
  arbour: { cage: R(1.0, 0.0, 1.0), sed: R(0.0, 0.0, 1.0), healer: FLAG },
  inmost: { held_for: R(0.0, 0.0, 1e7), warm: R(36.6, 36.6, 36.9) },
  lattice: { head: R(0.0, 0.0, 1.0), energy: R(1.0, 0.0, 1.0) },
  murmur: { hoarse_rate: R(MURMUR_HOARSE, 0.0, 0.5), resting: FLAG },
  galvanic: { drain: R(1.0, 0.0, 1.0), warm: R(34.0, 34.0, 38.0), bridged: FLAG },
  stepmill: { drum: R(1.0, 0.4, 1.0), rate: R(1.0, 0.0, 2.0), still: FLAG },
  galley: { stroke: R(1.0, 0.4, 1.0), rate: R(1.0, 0.0, 2.0), shipped: FLAG },
  yoke: { bias: R(1.0, 0.4, 1.0), rate: R(1.0, 0.0, 2.0), level: FLAG },
  palate: { nausea: R(0.0, 0.0, 1.0), hush: R(1.0, 0.0, 2.0) },
  somnarium: { dim: R(1.0, 0.1, 1.0), warm: R(36.6, 36.6, 36.9) },
  mindseye: { rate: R(1.0, 0.0, 2.0), resting: FLAG },
  mirrorhands: { rate: R(1.0, 0.0, 2.0), resting: FLAG },
  throatway: {},
  vigil: { eye: R(1.0, 0.0, 2.0), drain: R(1.0, 0.0, 2.0), hooded: FLAG },
  ganglion: { rate: R(1.0, 0.0, 2.0), damp: R(0.0, 0.0, 1.0), shunted: FLAG },
  berth: {},
  frame: { pumps: R(1.0, 0.3, 1.0), rate: R(FRAME_ML, 0.0, 300.0), halted: FLAG },
  cocoon: { leach: R(1.0, 0.3, 1.0), bone_rate: R(COCOON_LEACH, 0.0, 0.2), bone: R(1.0, COCOON_FLOOR, 1.0), end_t: TIME, now: TIME },
  cradle: { rate: R(1.0, 0.0, 2.0), purged: FLAG },
  loom: { pace: R(1.0, 0.4, 1.0), rate: R(1.0, 0.0, 2.0), resting: FLAG },
  memory: { filaments: R(1.0, 0.3, 1.0), rate: R(1.0, 0.0, 2.0), still: FLAG },
  organ: { hoarse_rate: R(ORGAN_HOARSE, 0.0, 0.5), resting: FLAG },
  dynamo: { pace: R(1.0, 0.4, 1.0), rate: R(1.0, 0.0, 2.0) },
  maw: { t: R(0.0, 0.0, 1e6) },
  echo: { bell: R(1.0, 0.3, 1.0), rate: R(1.0, 0.0, 2.0) },
  vine: {},
  skinvat: {},
  rest: {},
  nexus: {},
  // the Works (the transport's eight machines and the litters)
  shunt: {},
  hoist: {},
  reacher: {},
  stacks: {},
  decanter: {},
  sorter: {},
  packer: {},
  press: {},
  litter: {},
});
for (const k of Object.keys(IN)) Object.freeze(IN[k]);

// the kinds that hold nobody (CONTROLS 4.x "Holds nobody"; a fixture's effect reaches people through the factory, never
// by holding anyone): their load is 0 whatever the values; the censer alone has a dial, and so a projection
export const NO_EXPOSURE = Object.freeze({
  tally: 'a fixture: holds nobody (the census counts what the bands report)',
  censer: 'a fixture: holds nobody (its haze reaches the ward\'s women as their own exposure)',
  carillon: 'a fixture: holds nobody (its calls reach the hushed through the factory)',
  vine: 'a fixture: holds nobody (it feeds the captives)',
  skinvat: 'a fixture: holds nobody (it grows the Masks\' faces)',
  rest: 'a fixture: holds nobody (the Hollow\'s own wounded mend in it)',
  nexus: 'a fixture: holds nobody (the Cantor\'s dais)',
  shunt: 'a fixture: holds nobody (it halts and turns its way\'s racks)',
  hoist: 'a fixture: holds nobody (it lifts the crates)',
  reacher: 'a fixture: holds nobody (it carries cassettes over the hall)',
  stacks: 'a fixture: holds nobody (they keep the stocks and what was taken)',
  decanter: 'a fixture: holds nobody (it bottles the mains)',
  sorter: 'a fixture: holds nobody (it sorts the racks\' vessels)',
  packer: 'a fixture: holds nobody (it walks the crates)',
  press: 'a fixture: holds nobody (it presses husks into plates)',
});

function getter(kind, x) {
  const spec = IN[kind];
  const src = isObj(x) ? x : {};
  return (k) => {
    const sp = spec[k];
    const v = own(src, k) ? src[k] : null;
    if (sp === FLAG) return flag(v);
    return clamp(num(v, sp[0]), sp[1], sp[2]);
  };
}

const zero = () => 0.0;
const hLeft = (g) => mx(g('end_t') - g('now'), 0) / GAME_HOUR;

const L = {
  carousel(g) {
    if (g('halted') || g('locked')) return 0.0;
    const bell = g('muted') ? 0.0 : g('bell');
    return (g('lancet') / 5.0 + g('horn') + g('grip') + bell) / 4.0;
  },
  shelfward: (g) => mx(mx(mx(36.0 - g('temp'), 0) / 2.0, g('hunger')), g('thirst')),
  lavage(g) {
    if (g('halted')) return 0.0;
    return 0.6 * g('floor') / 0.5 + 0.4 * mx(0, lavageAirC(g('air')) - 40.0) / 5.0;
  },
  drover: (g) => (g('resting') ? 0.0 : mn(g('pace'), g('own')) / DROVER_CAP * (1.3 - g('tone'))),
  consoler: (g) => (g('silent') ? 0.0 : g('hush_rate') / CONSOLER_HUSH * (g('plain') ? 0.5 : 1.0)),
  mimic: (g) => (g('idle') ? 0.0 : 0.5 * g('booth') + 0.5 * (g('covered') ? 0.0 : 1.0)),
  hoarse: (g) => (g('resting') ? 0.0 : g('hoarse_rate') / HOARSE_REF),
  ignition: (g) => (g('grounded') ? 0.0 : g('field')),
  lung: (g) => (g('unmasked') ? 0.0 : g('held_for') / LUNG_S),
  orrery: (g) => (g('clamped') ? 0.0 : orreryRate(g('gov'), g('power')) / ORRERY_ML),
  spinneret: (g) => (g('braked') ? 0.0 : g('clamp') * powerF(g('power'))),
  thorn(g) {
    const press = g('pressing') ? g('flow') * powerF(g('power')) : 0.0;
    return mx(mx((g('temp') - 37.5) / 1.0, press), g('dose_due') ? 1.0 : 0.0);
  },
  bellows: (g) => (g('stopped') ? 0.0 : mx(g('wave') * powerF(g('power')), g('press') * g('wave'))),
  bloom(g) {
    const draw = g('collecting') ? g('clamp') * powerF(g('power')) : 0.0;
    return mx(draw, g('ache'));
  },
  arbour: (g) => (g('healer') ? 0.0 : mx(g('cage'), g('sed') / 0.3)),
  inmost: (g) => g('held_for') / INMOST_S,
  lattice: (g) => mx(g('head') / 0.4, (1.0 - g('energy')) / 0.85),
  galvanic: (g) => (g('bridged') ? 0.0 : g('drain')),
  stepmill: (g) => (g('still') ? 0.0 : g('drum') * g('rate')),
  galley: (g) => (g('shipped') ? 0.0 : g('stroke') * g('rate')),
  yoke: (g) => (g('level') ? 0.0 : g('bias') * g('rate')),
  palate: (g) => mx(g('nausea') / 0.4, g('hush')),
  restingRate: (g) => (g('resting') ? 0.0 : g('rate')),
  vigil: (g) => (g('hooded') ? 0.0 : mx(g('eye'), g('drain'))),
  ganglion: (g) => (g('shunted') ? 0.0 : g('rate') * (1.0 - g('damp'))),
  frame: (g) => (g('halted') ? 0.0 : g('rate') * g('pumps') / FRAME_ML),
  cocoon: (g) => g('leach') * g('bone_rate') / COCOON_LEACH,
  cradle: (g) => (g('purged') ? 0.0 : g('rate')),
  loom: (g) => (g('resting') ? 0.0 : g('pace') * g('rate')),
  memory: (g) => (g('still') ? 0.0 : g('filaments') * g('rate')),
  dynamo: (g) => g('pace') * g('rate'),
  maw(g) { const t = g('t'); return t < MAW_SEARCH_S ? (MAW_SEARCH_S - t) / MAW_SEARCH_S : 0.0; },
  echo: (g) => g('bell') * g('rate'),
};

const LOADS = Object.freeze({
  carousel: L.carousel, tally: zero, shelfward: L.shelfward, censer: zero, carillon: zero, lavage: L.lavage,
  drover: L.drover, consoler: L.consoler, mimic: L.mimic, lexicon: L.hoarse, ignition: L.ignition, lung: L.lung,
  orrery: L.orrery, spinneret: L.spinneret, thorn: L.thorn, bellows: L.bellows, bloom: L.bloom, orchard: zero,
  arbour: L.arbour, inmost: L.inmost, lattice: L.lattice, murmur: L.hoarse, galvanic: L.galvanic,
  stepmill: L.stepmill, galley: L.galley, yoke: L.yoke, palate: L.palate, somnarium: zero, mindseye: L.restingRate,
  mirrorhands: L.restingRate, throatway: zero, vigil: L.vigil, ganglion: L.ganglion, berth: zero, frame: L.frame,
  cocoon: L.cocoon, cradle: L.cradle, loom: L.loom, memory: L.memory, organ: L.hoarse, dynamo: L.dynamo, maw: L.maw,
  echo: L.echo, vine: zero, skinvat: zero, rest: zero, nexus: zero,
  shunt: zero, hoist: zero, reacher: zero, stacks: zero, decanter: zero, sorter: zero, packer: zero, press: zero, litter: zero,
});
export const LOAD_KINDS = Object.freeze(Object.keys(IN));

// the load on her (the panel's toll, 0..1) of a kind on the values x the panel holds; null for an unknown kind; the
// kinds of NO_EXPOSURE, the care kinds and the Throatways are 0 whatever the values
export function load(kind, x = null) {
  if (typeof kind !== 'string' || !own(LOADS, kind)) return null;
  return clamp(LOADS[kind](getter(kind, x)), 0, 1);
}

// how hard the machine works her on the gauge's scale: 0.5 is the kind's ordinary pace, 1 twice that; her own state (a
// fever, an ache, the drug in her, the cold) reads as it is (panel_math.py pace)
const PACE = {
  thorn: (g) => mx(mx(g('temp') - 37.5, g('pressing') ? 0.5 * g('flow') * powerF(g('power')) : 0.0), g('dose_due') ? 0.5 : 0.0),
  bloom: (g) => mx(g('collecting') ? 0.5 * g('clamp') * powerF(g('power')) : 0.0, g('ache')),
  arbour: (g) => (g('healer') ? 0.0 : mx(0.5 * g('cage'), g('sed') / 0.3)),
  palate: (g) => mx(g('nausea') / 0.4, 0.5 * g('hush')),
};
export function pace(kind, x = null) {
  if (typeof kind !== 'string' || !own(LOADS, kind)) return null;
  const g = getter(kind, x);
  if (own(PACE, kind)) return clamp(PACE[kind](g), 0, 1);
  const usual = LOADS[kind](getter(kind, null)), v = LOADS[kind](g);
  return clamp(usual > 0 ? 0.5 * v / usual : v, 0, 1);
}

// ------------------------------------------------------------------------------------------------------ projections
// the toll at the values x and, while a dial is dragged (x with the dragged value), what the panel previews: toll
// always, head (the header gauge's ghost needle) where the dial moves it, the dial's notes; a kind that holds someone
// and has no dial projects its toll (the Maw her seconds left too)
const P = {
  carousel: (g) => ({ conf: { lancet: z(g('lancet') / 5.0), horn: g('horn'), grip: g('grip'), bell: g('muted') ? 0.0 : g('bell') } }),
  shelfward: (g) => ({ air: g('lamp') }),
  censer: (g) => ({ mark: g('thr'), breathes: g('disq') >= g('thr') }),
  lavage: (g) => ({ head: g('vap'), air_c: lavageAirC(g('air')) }),
  drover: (g) => ({ head: g('pace'), speed: mn(g('pace'), g('own')) }),
  lung(g) { const r = lungRhythm(g('rhythm0'), g('ease')); return { rhythm: r, head: throughput(r) }; },
  orrery(g) {
    const out = orreryProj(g('gov'), g('hb'), g('ml'), g('cap'), g('end_t'), g('now'), g('power'));
    out.head = out.draw;
    return out;
  },
  spinneret(g) {
    const rate = g('clamp') * powerF(g('power'));
    const eff = g('braked') ? 0.0 : rate;
    const plt = g('plt');
    const h = hLeft(g);
    const want = SPIN_PLT * eff * h;
    const gain = mn(want, mx(SPIN_PLT_STOP - plt, 0));
    let left = h * GAME_HOUR;
    if (eff > 0 && gain < want) left = gain / (SPIN_PLT * eff) * GAME_HOUR;
    return { rate: z(rate), plt_end: z(plt + gain), plt_count: pltCount(plt + gain), left_s: z(left) };
  },
  thorn: (g) => ({ rate: z(g('flow') * powerF(g('power'))) }),
  bellows(g) {
    const rate = g('wave') * powerF(g('power'));
    const eff = g('stopped') ? 0.0 : rate;
    const ml = g('ml');
    const gain = mn(BELLOWS_ML * eff * hLeft(g), mx(BELLOWS_CAP_ML - ml, 0));
    return { rate: z(rate), squeeze: z(g('press') * g('wave')), head: z(ml + gain) };
  },
  bloom: (g) => ({ rate: z(g('clamp') * powerF(g('power'))) }),
  warm: (g) => ({ temp: g('warm') }),
  galvanic: (g) => ({ trough: g('warm') }),
  somnarium: (g) => ({ canopy: g('dim'), temp: g('warm') }),
  frame: (g) => ({ head: z(g('rate') * g('pumps')) }),
  cocoon: (g) => ({ bone_end: mx(g('bone') - g('bone_rate') * g('leach') * hLeft(g), COCOON_FLOOR) }),
  maw: (g) => ({ left_s: mx(MAW_THROUGH_S - g('t'), 0) }),
  none: () => ({}),
};

// every kind that holds someone (41) and the censer (a fixture with a dial), in CONTROLS' order, the Works' after them
const PROJS = Object.freeze({
  carousel: P.carousel, shelfward: P.shelfward, censer: P.censer, lavage: P.lavage, drover: P.drover,
  consoler: P.none, mimic: P.none, lexicon: P.none, ignition: P.none, lung: P.lung,
  orrery: P.orrery, spinneret: P.spinneret, thorn: P.thorn, bellows: P.bellows, bloom: P.bloom,
  orchard: P.warm, arbour: P.none, inmost: P.warm, lattice: P.none, murmur: P.none,
  galvanic: P.galvanic, stepmill: P.none, galley: P.none, yoke: P.none, palate: P.none,
  somnarium: P.somnarium, mindseye: P.none, mirrorhands: P.none, throatway: P.none, vigil: P.none,
  ganglion: P.none, berth: P.none, frame: P.frame, cocoon: P.cocoon, cradle: P.none,
  loom: P.none, memory: P.none, organ: P.none, dynamo: P.none, maw: P.maw, echo: P.none,
  litter: P.none,
});
export const PROJ_KINDS = Object.freeze(Object.keys(PROJS));

// {toll, ...the kind's notes}; a kind of NO_EXPOSURE without a dial gives {toll: 0} alone; null for an unknown kind
export function proj(kind, x = null) {
  const t = load(kind, x);
  if (t === null) return null;
  const out = { toll: t };
  if (own(PROJS, kind)) Object.assign(out, PROJS[kind](getter(kind, x)));
  return out;
}

export const projCarousel = (x = null) => proj('carousel', x);
export const projShelfward = (x = null) => proj('shelfward', x);
export const projCenser = (x = null) => proj('censer', x);
export const projLavage = (x = null) => proj('lavage', x);
export const projDrover = (x = null) => proj('drover', x);
export const projConsoler = (x = null) => proj('consoler', x);
export const projMimic = (x = null) => proj('mimic', x);
export const projLexicon = (x = null) => proj('lexicon', x);
export const projIgnition = (x = null) => proj('ignition', x);
export const projLung = (x = null) => proj('lung', x);
export const projOrrery = (x = null) => proj('orrery', x);
export const projSpinneret = (x = null) => proj('spinneret', x);
export const projThorn = (x = null) => proj('thorn', x);
export const projBellows = (x = null) => proj('bellows', x);
export const projBloom = (x = null) => proj('bloom', x);
export const projOrchard = (x = null) => proj('orchard', x);
export const projArbour = (x = null) => proj('arbour', x);
export const projInmost = (x = null) => proj('inmost', x);
export const projLattice = (x = null) => proj('lattice', x);
export const projMurmur = (x = null) => proj('murmur', x);
export const projGalvanic = (x = null) => proj('galvanic', x);
export const projStepmill = (x = null) => proj('stepmill', x);
export const projGalley = (x = null) => proj('galley', x);
export const projYoke = (x = null) => proj('yoke', x);
export const projPalate = (x = null) => proj('palate', x);
export const projSomnarium = (x = null) => proj('somnarium', x);
export const projMindseye = (x = null) => proj('mindseye', x);
export const projMirrorhands = (x = null) => proj('mirrorhands', x);
export const projThroatway = (x = null) => proj('throatway', x);
export const projVigil = (x = null) => proj('vigil', x);
export const projGanglion = (x = null) => proj('ganglion', x);
export const projBerth = (x = null) => proj('berth', x);
export const projFrame = (x = null) => proj('frame', x);
export const projCocoon = (x = null) => proj('cocoon', x);
export const projCradle = (x = null) => proj('cradle', x);
export const projLoom = (x = null) => proj('loom', x);
export const projMemory = (x = null) => proj('memory', x);
export const projOrgan = (x = null) => proj('organ', x);
export const projDynamo = (x = null) => proj('dynamo', x);
export const projMaw = (x = null) => proj('maw', x);
export const projEcho = (x = null) => proj('echo', x);
export const projLitter = (x = null) => proj('litter', x);

// ------------------------------------------------------------------------------------------------------ one-way dials
// the safe sweep [a, b]: [lim, cur] down (dir -1), [cur, lim] up (+1); null for junk
export function dialRange(cur, lim, dir) {
  const c = num(cur), m = num(lim), d = num(dir);
  if (c === null || m === null || (d !== -1 && d !== 1)) return null;
  if (d < 0) return [mn(m, c), c];
  return [c, mx(m, c)];
}

// CONTROLS 3.3: the new setting, or null for a bad argument (not a finite number, or past the limit); a value on the
// wrong side of the current setting is clamped to it; snapped to the step's grid, rounded to dec, inside the sweep
export function dialTake(arg, cur, lim, dir, step = null, dec = 2) {
  const r = dialRange(cur, lim, dir);
  const a = num(arg);
  if (r === null || a === null) return null;
  const m = num(lim);
  const eps = 1e-9 * mx(1.0, Math.abs(m));
  if ((num(dir) < 0 && a < m - eps) || (num(dir) > 0 && a > m + eps)) return null;
  const c = num(cur);
  let v = clamp(a, r[0], r[1]);
  if (v === c) return z(c);
  const st = num(step);
  if (st !== null && st > 0) v = roundD(v / st, 0) * st;
  v = roundD(v, intOf(dec, 2, 0, 9));
  return clamp(v, r[0], r[1]);
}

export function holdOk(heldS, holdS) {
  const a = num(heldS), b = num(holdS);
  return a !== null && b !== null && a >= b - HOLD_MARGIN;
}

// ------------------------------------------------------------------------------------------------------ hashes
// FNV-1a 32-bit of a string's UTF-16 code units (util.js strHash bit for bit)
export function fnv1a32(s) {
  if (typeof s !== 'string') throw new TypeError('fnv1a32 takes a string');
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

function u32(v) {
  if (typeof v === 'string') return fnv1a32(v);
  if (typeof v !== 'number' || !Number.isFinite(v)) return 0;
  return v >>> 0;
}

// util.js rng (mulberry32) bit for bit: floats in [0, 1)
export function mulberry32(seed) {
  let a = u32(seed);
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ------------------------------------------------------------------------------------------------------ glyph locks
export const LOCK_TYPES = Object.freeze(['match', 'order', 'timing', 'pins', 'align']);

function intOf(v, d, lo, hi) {
  const f = num(v);
  if (f === null) return d;
  const i = Math.trunc(f);
  return z(i < lo ? lo : i > hi ? hi : i);
}

export function lockKey(seed, devId, lockId, epoch) {
  if (typeof devId !== 'string' || typeof lockId !== 'string') throw new TypeError('lockKey takes string ids');
  return `${u32(seed)}|${devId}|${lockId}|${intOf(epoch, 0, -2147483648, 2147483647)}`;
}

export function lockPattern(seed, devId, lockId, epoch, ltype, n = null, k = null) {
  const key = lockKey(seed, devId, lockId, epoch);
  if (ltype === 'timing') return (fnv1a32(key) % 2400) / 1000;
  if (ltype !== 'match' && ltype !== 'order' && ltype !== 'align') return null;
  const rand = mulberry32(fnv1a32(key));
  if (ltype === 'match') {
    const kk = intOf(k, 6, 1, 216), nn = intOf(n, 3, 1, 16);
    const out = [];
    for (let i = 0; i < nn; i++) out.push(Math.floor(rand() * kk));
    return out;
  }
  if (ltype === 'order') {
    const p = [];
    for (let i = 0, nn = intOf(n, 3, 1, 16); i < nn; i++) p.push(i);
    for (let i = p.length - 1; i >= 1; i--) {
      const j = Math.floor(rand() * (i + 1));
      const t = p[i]; p[i] = p[j]; p[j] = t;
    }
    return p;
  }
  const out = [];
  for (let i = 0, nn = intOf(n, 2, 1, 16); i < nn; i++) out.push(roundD(0.15 + 0.7 * rand(), 2));
  return out;
}

function seqEq(pattern, arg) {
  if (!Array.isArray(pattern) || !Array.isArray(arg) || pattern.length !== arg.length) return false;
  for (let i = 0; i < pattern.length; i++) {
    const x = num(arg[i]);
    if (x === null || x !== num(pattern[i])) return false;
  }
  return true;
}

function bools(v, rows, cols) {
  if (!Array.isArray(v)) return null;
  let flat;
  if (v.length === rows && v.every((r) => Array.isArray(r))) {
    if (v.some((r) => r.length !== cols)) return null;
    flat = [].concat(...v);
  } else {
    flat = v.slice();
  }
  if (flat.length !== rows * cols || flat.some((b) => typeof b !== 'boolean')) return null;
  const out = [];
  for (let i = 0; i < rows; i++) out.push(flat.slice(i * cols, (i + 1) * cols));
  return out;
}

export function pinsOk(rows, grid) {
  if (!Array.isArray(rows) || !rows.length || !Array.isArray(rows[0]) || !rows[0].length) return false;
  const nr = rows.length, nc = rows[0].length;
  const orig = bools(rows, nr, nc), ans = bools(grid, nr, nc);
  if (orig === null || ans === null) return false;
  for (let i = 0; i < nr; i++) {
    let diff = 0, on = 0;
    for (let j = 0; j < nc; j++) { if (ans[i][j] !== orig[i][j]) diff++; if (ans[i][j]) on++; }
    if (diff < 2 || on < 2) return false;
    for (let j = 0; j < i; j++) if (ans[i].every((b, c) => b === ans[j][c])) return false;
  }
  return true;
}

export function timingPhase(rt, t0, period = PHASE_PERIOD) {
  const a = num(rt), b = num(t0), p = num(period);
  if (a === null || b === null || p === null || p <= 0) return 0;
  const x = (a - b) / p;
  if (!Number.isFinite(x)) return 0;
  return z(x - Math.floor(x));
}

export function timingOk(rt, t0, period = PHASE_PERIOD, win = TIMING_WIN) {
  if (num(rt) === null || num(t0) === null || num(period) === null || num(period) <= 0) return false;
  return Math.abs(timingPhase(rt, t0, period) - 0.5) <= num(win, TIMING_WIN);
}

// the timing ring's brightness at real time rt: 1.0 at phase 0, 0.56 at phase 0.5 (its dimmest, where timingOk judges a
// press right), a smooth wave between (smoothstep on |2 phase - 1|; + - * / only). CONTROLS 2.10's '0.78 + 0.22 sin'
// would be dimmest at phase 0.75, outside the judged window: every ring showing a timing clue draws with this
export function timingGlow(rt, t0, period = PHASE_PERIOD) {
  const u = Math.abs(2.0 * timingPhase(rt, t0, period) - 1.0);
  return z(GLOW_MID + GLOW_SWING * (2.0 * (u * u * (3.0 - 2.0 * u)) - 1.0));
}

export function alignQuality(target, arg) {
  if (!Array.isArray(target) || !Array.isArray(arg) || !target.length || target.length !== arg.length) return 0;
  let worst = 0.0;
  for (let i = 0; i < target.length; i++) {
    const x = num(arg[i]), y = num(target[i]);
    if (x === null || y === null) return 0;
    worst = mx(worst, Math.abs(clamp(x, 0, 1) - y));
  }
  return clamp(1.0 - worst / ALIGN_SPAN, 0, 1);
}

export function lockOk(ltype, pattern, arg) {
  if (ltype === 'match' || ltype === 'order') return seqEq(pattern, arg);
  if (ltype === 'timing') return timingOk(arg, pattern);
  if (ltype === 'pins') return pinsOk(pattern, arg);
  if (ltype === 'align') return alignQuality(pattern, arg) > 0;
  return false;
}

// ------------------------------------------------------------------------------------------------------ the glyph script
export const GLYPH_NUM0 = 216;
export const GLYPH_GAP = 222;
export const GLYPH_MINUS = 223;
export const GLYPH_COUNT = 224;

export function glyphWord(key) {
  const rand = mulberry32(fnv1a32(key));
  const n = 2 + Math.floor(rand() * 3);
  const out = [];
  for (let i = 0; i < n; i++) out.push(Math.floor(rand() * 216));
  return out;
}

export function glyphNum(x) {
  const f = num(x, 0);
  let n = Math.trunc(roundD(Math.abs(f), 0));
  const out = f < 0 && n > 0 ? [GLYPH_MINUS] : [];
  if (n >= 46656) { for (let i = 0; i < 6; i++) out.push(GLYPH_NUM0 + 5); return out; }
  const digits = [];
  for (;;) {
    digits.push(GLYPH_NUM0 + (n % 6));
    n = Math.floor(n / 6);
    if (n === 0) break;
  }
  return out.concat(digits.reverse());
}

export function glyphLine(key, nums = []) {
  const out = glyphWord(key);
  for (const v of (Array.isArray(nums) ? nums : [])) { out.push(GLYPH_GAP); out.push(...glyphNum(v)); }
  return out;
}

export function glyphParts(t) {
  const f = num(t);
  if (f === null || !Number.isInteger(f) || f < 0 || f >= 216) return null;
  const n = z(f);                // the token -0 is the token 0 (Python reads it with int(): no sign)
  return [Math.floor(n / 36), Math.floor(n / 6) % 6, n % 6];
}

const PENT = [[2.0, 1.1], [2.856, 1.722], [2.529, 2.728], [1.471, 2.728], [1.144, 1.722]];
const deepFreeze = (o) => { if (o && typeof o === 'object') { Object.freeze(o); for (const k of Object.keys(o)) deepFreeze(o[k]); } return o; };
// CONTROLS 2.13's strokes: a 5 x 5 grid, y down; a stroke is a polyline [[x, y], ..], {ring: [cx, cy, r]} or
// {dot: [cx, cy, r]}; top glyphs keep to rows 0-1, middle to row 2, bottom to rows 3-4; numerals a ring with 0-5 dots
export const GLYPHS = deepFreeze({
  grid: 5,
  top: [
    [[[0, 0], [4, 0]]],
    [[[0, 1], [2, 0], [4, 1]]],
    [[[0, 0], [1, 1], [3, 1], [4, 0]]],
    [[[1, 0], [1, 1]], [[3, 0], [3, 1]]],
    [[[0, 1], [4, 1]], [[2, 0], [2, 1]]],
    [[[0, 0], [4, 1]]],
  ],
  mid: [
    [[[0, 2], [4, 2]]],
    [[[0, 2], [1.5, 2]], [[2.5, 2], [4, 2]]],
    [[[0, 2], [2, 2]], [[2, 1.6], [2, 2.4]]],
    [{ ring: [2, 2, 0.5] }],
    [[[1, 1.6], [3, 2.4]]],
    [[[0, 2], [4, 2]], [[2, 1.6], [2, 2.4]]],
  ],
  bot: [
    [[[0, 4], [4, 4]]],
    [[[0, 3], [2, 4], [4, 3]]],
    [[[0, 4], [1, 3], [3, 3], [4, 4]]],
    [[[1, 3], [1, 4]], [[3, 3], [3, 4]]],
    [[[0, 3], [4, 3]], [[2, 3], [2, 4]]],
    [[[4, 3], [0, 4]]],
  ],
  num: [0, 1, 2, 3, 4, 5].map((d) => [{ ring: [2, 2, 1.6] }].concat(PENT.slice(0, d).map(([x, y]) => ({ dot: [x, y, 0.25] })))),
  minus: [[[1, 2], [3, 2]]],
});

export function glyphStrokes(t) {
  const p = glyphParts(t);
  if (p !== null) return [...GLYPHS.top[p[0]], ...GLYPHS.mid[p[1]], ...GLYPHS.bot[p[2]]];
  const f = num(t);
  if (f !== null && Number.isInteger(f)) {
    if (f >= GLYPH_NUM0 && f < GLYPH_NUM0 + 6) return [...GLYPHS.num[f - GLYPH_NUM0]];
    if (f === GLYPH_MINUS) return [...GLYPHS.minus];
  }
  return [];
}

// ------------------------------------------------------------------------------------------------------ cosmetics
const HEX = /^#[0-9a-fA-F]{6}$/;
export const COS_TYPES = Object.freeze(['color', 'swatch', 'range', 'check', 'enum']);
const isColor = (v) => typeof v === 'string' && HEX.test(v);
const cosList = (f) => { const v = pick(f, 'list'); return Array.isArray(v) ? v.slice() : []; };

function cosRange(f) {
  const lo = num(pick(f, 'lo'), 0.0);
  const hi = num(pick(f, 'hi'), 1.0);
  return [lo, mx(hi, lo)];
}

export function cosDec(f) {
  if (isObj(f) && num(pick(f, 'dec')) !== null) return intOf(pick(f, 'dec'), 2, 0, 6);
  const st = isObj(f) ? num(pick(f, 'step')) : null;
  if (st === null || st <= 0) return 2;
  for (let d = 0; d < 7; d++) if (Math.abs(roundD(st, d) - st) < 1e-9) return d;
  return 6;
}

function cosClean(f, v) {
  const ty = pick(f, 'type');
  if (ty === 'color') return isColor(v) ? v.toLowerCase() : null;
  if (ty === 'swatch') {
    if (!isColor(v)) return null;
    const c = v.toLowerCase();
    return cosList(f).some((s) => isColor(s) && s.toLowerCase() === c) ? c : null;
  }
  if (ty === 'range') {
    const x = num(v);
    if (x === null) return null;
    const [lo, hi] = cosRange(f);
    return roundD(clamp(x, lo, hi), cosDec(f));
  }
  if (ty === 'check') {
    if (typeof v === 'boolean') return v;
    const x = num(v);
    return x !== null && (x === 0 || x === 1) ? x === 1 : null;
  }
  if (ty === 'enum') return typeof v === 'string' && cosList(f).filter((s) => typeof s === 'string').includes(v) ? v : null;
  return null;
}

function cosFields(fields) {
  const out = [];
  const seen = new Set();
  for (const f of (Array.isArray(fields) ? fields : [])) {
    if (!isObj(f)) continue;
    const k = pick(f, 'k');
    if (typeof k !== 'string' || !k || seen.has(k) || !COS_TYPES.includes(pick(f, 'type'))) continue;
    seen.add(k);
    out.push(f);
  }
  return out;
}

function cosDef(f) {
  const raw = own(f, 'def') ? f.def : pick(f, 'default');
  const v = cosClean(f, raw);
  if (v !== null) return v;
  const ty = f.type;
  if (ty === 'color' || ty === 'swatch') { const l = cosList(f).filter(isColor).map((s) => s.toLowerCase()); return l.length ? l[0] : '#000000'; }
  if (ty === 'range') return roundD(cosRange(f)[0], cosDec(f));
  if (ty === 'check') return false;
  const l = cosList(f).filter((s) => typeof s === 'string');
  return l.length ? l[0] : '';
}

export function cosDefault(fields) {
  const out = {};
  for (const f of cosFields(fields)) out[f.k] = cosDef(f);
  return out;
}

// [cfg, changed]: exactly the declared keys - cur cleaned (missing or bad at their defaults), then raw's accepted values
// over it; raw that is not an object, or has more than 32 keys, changes nothing (CONTROLS 2.12)
export function cleanCos(fields, raw, cur = null) {
  const fs = cosFields(fields);
  const base = {};
  for (const f of fs) {
    const v = own(cur, f.k) ? cosClean(f, cur[f.k]) : null;
    base[f.k] = v === null ? cosDef(f) : v;
  }
  const out = Object.assign({}, base);
  if (isObj(raw) && Object.keys(raw).length <= CFG_KEYS_MAX) {
    for (const f of fs) {
      if (!own(raw, f.k)) continue;
      const v = cosClean(f, raw[f.k]);
      if (v !== null) out[f.k] = v;
    }
  }
  return [out, fs.filter((f) => out[f.k] !== base[f.k]).map((f) => f.k)];
}

// whitespace trimmed from a name's ends (str.strip's and String.trim's together), and the code points a name may not hold
// (every one Python's str.isprintable refuses but the space, Unicode 15.1, with the noncharacters and unassigned code
// points of their blocks): explicit tables, the same in both languages
const TRIM = new Set([0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x85, 0xA0, 0x1680, 0x2028, 0x2029,
  0x202F, 0x205F, 0x3000, 0xFEFF, 0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007, 0x2008, 0x2009, 0x200A]);
const NAME_BAD = [[0x0000, 0x001F], [0x007F, 0x00A0], [0x00AD, 0x00AD], [0x0600, 0x0605], [0x061C, 0x061C],
  [0x06DD, 0x06DD], [0x070F, 0x070F], [0x0890, 0x0891], [0x08E2, 0x08E2], [0x1680, 0x1680],
  [0x180E, 0x180E], [0x2000, 0x200F], [0x2028, 0x202F], [0x205F, 0x206F], [0x3000, 0x3000],
  [0xD800, 0xF8FF], [0xFEFF, 0xFEFF], [0xFFF9, 0xFFFB], [0xFFFE, 0xFFFF], [0x110BD, 0x110BD],
  [0x110CD, 0x110CD], [0x13430, 0x1343F], [0x1BCA0, 0x1BCA3], [0x1D173, 0x1D17A], [0xE0000, 0xE007F],
  [0xF0000, 0x10FFFF]];

function nameCpOk(c) {
  for (const [lo, hi] of NAME_BAD) {
    if (c < lo) return true;
    if (c <= hi) return false;
  }
  return true;
}

// a preset's name: 1..24 printable characters once its ends are trimmed, or null (the server has the last word)
export function presetName(raw) {
  if (typeof raw !== 'string') return null;
  const cps = [];
  for (const ch of raw) cps.push(ch.codePointAt(0));
  let a = 0, b = cps.length;
  while (a < b && TRIM.has(cps[a])) a++;
  while (b > a && TRIM.has(cps[b - 1])) b--;
  const s = cps.slice(a, b);
  if (s.length < 1 || s.length > PRESET_NAME_MAX || !s.every(nameCpOk)) return null;
  return String.fromCodePoint(...s);
}

// ------------------------------------------------------------------------------------------------------ pm: sources
// the functions a widget source may name as pm:<fn>(...), by their snake_case names (panel_math.py FUNCS)
export const FUNCS = Object.freeze({
  round_d: roundD, band, load_word: loadWord, dia_of: diaOf, hb_gdl: hbGdl, plt_count: pltCount, power_f: powerF,
  orrery_rate: orreryRate, orrery_proj: orreryProj, thorn_titre: thornTitre, titre_curve: titreCurve,
  bloom_mob: bloomMob, bloom_curve: bloomCurve, galvanic_q: galvanicQ, galvanic_power: galvanicPower, throughput,
  lung_rhythm: lungRhythm, lavage_air_c: lavageAirC, load, pace, proj, glyph_word: glyphWord, glyph_num: glyphNum,
  glyph_line: glyphLine,
});

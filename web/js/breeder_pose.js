// The Breeder's settings and the maths it shares with the browser - the mirror of sentient/sim/breeder_cfg.py, line for
// line (the settings table SPEC and its cleaning rule cleanCfg, with the one rounding rule both languages compute bit
// for bit, round_d, the pain a Fertility Time puts on her - faster is more painful - and the frame's fixed pose for the
// woman).  No imports, so breeder.js, breedermenu.js and Node tests can all use it.
//
// The Breeder is a large placeable machine (a player-only device, nothing to do with the Hollow): a male NPC sealed in a
// canister and a female NPC held in a mechanical frame on the outside right, legs spread and bent so her crotch faces
// out.  When it is switched on and both are in, it makes her pregnant using him as the other parent, carries the child
// for Fertility Time, births it, rests a few moments, and starts again.  The whole thing is unwanted and humiliating for
// the woman in it.
//
// The woman rides the Display Stand's pose pipeline (display_pose.js displayPose): the frame's fixed pose is given in
// that pipeline's units (arm/leg = 0..1 abduction, hip = the ankle-cuff forward/back offset that bends the hip, tilt =
// deg recline), so the existing maths poses her without a new pose function.  These are the values the machine holds her
// at; they are inside the display envelope (hip -20..45, tilt -20..20, leg 0..1), so the maths never clamps them.

// ------------------------------------------------------------------------------------------------- the settings
// key: ("f", lo, hi, default, decimals) | ("b", default) | ("c", default) | ("e", choices, default)
export const SPEC = {
  fertility: ['f', 5.0, 600.0, 30.0, 1],       // seconds she stays pregnant (the child's time inside her); faster is more painful
  pause: ['f', 1.0, 120.0, 5.0, 1],            // seconds the machine rests between cycles (the "few moments")
  running: ['b', false],                       // the machine switched on (needs both a male and a female in it)
  face: ['f', 0.0, 359.9, 180.0, 1],           // compass deg the machine faces (0 north/-z, 90 east/+x); set when placed
  color: ['c', '#ff5d8f'],                     // the machine's accent light: the frame, the canister ring, the panel
};
export const KEYS = Object.freeze(Object.keys(SPEC));          // SPEC order: the only keys ever looked up
const _defaults = {};
for (const k of KEYS) { const s = SPEC[k]; _defaults[k] = s[0] === 'f' ? s[3] : s[0] === 'e' ? s[2] : s[1]; }
export const DEFAULTS = Object.freeze(_defaults);
export const DEFAULT_CFG = DEFAULTS;

// the panel's live keys (what a browser may change); face is set when the machine is placed and kept
export const PANEL_KEYS = Object.freeze(['fertility', 'pause', 'running']);

// the frame's fixed pose for the woman (the machine holds her this way; not a user setting) - the display pipeline's
// units, so displayPose poses her: legs spread and bent, hips forward, leaning back so her crotch faces out.  The arms
// hang low and passive - she is not restrained by them, only held.
export const FEMALE_POSE = Object.freeze({ arm: 0.12, leg: 0.92, hip: 40.0, tilt: 12.0, slack: 0.25 });
// the man in the canister: standing, hands low, no display pose (he just stands inside the glass)
export const MALE_POSE = Object.freeze({ arm: 0.05, leg: 0.0, hip: 0.0, tilt: 0.0, slack: 1.0 });

// the pose envelope the display maths keeps the woman inside (mirrors display_cfg LEG_RAD/HIP_RANGE/TILT_MAX)
export const LEG_RAD = 0.50;
export const HIP_RANGE = Object.freeze([-20.0, 45.0]), TILT_MAX = 20.0;

// ---------------------------------------------------------------------------------------------------- the cycle
export const PHASES = Object.freeze(['idle', 'impregnate', 'pregnant', 'birth', 'pause']);
export const IMPREGNATE_S = 2.5;        // the act itself, real seconds (the machine's own clock)
export const BIRTH_S = 3.0;             // the birth, real seconds (the frame holds her through it)
export const CHILD_AGE = 18.0;          // the machine takes adults only
export const MENU_REACH = 10.0;         // the panel
export const PLACE_REACH = 16.0;        // capsule J at the machine

// the pain a Fertility Time puts on her: faster is more painful.  At the default 30 s it is a steady ache; at the
// fastest (5 s) it is agony.  painFor returns the stimulus intensity to the nervous system (0..1).
export const PAIN_BASE = 0.45;          // the ache at the default 30 s
export const PAIN_REF = 30.0;           // the Fertility Time PAIN_BASE is calibrated at
export const PAIN_MAX = 1.0;

export function painFor(fertility) {
  let f = (typeof fertility === 'number' && Number.isFinite(fertility)) ? fertility : DEFAULTS.fertility;
  if (f <= 0.0) f = DEFAULTS.fertility;
  return Math.min(PAIN_MAX, PAIN_BASE * (PAIN_REF / f));
}

// the comfort word for a felt pain (the panel's meter), same bands as the display stand
export const COMFORT_WORDS = Object.freeze([[0.15, 'Tolerable'], [0.35, 'Aching'], [0.60, 'Painful'], [0.85, 'Agonising'], [9.0, 'Excruciating']]);

export function comfortWord(felt) {
  for (const [lim, w] of COMFORT_WORDS) if (felt < lim) return w;
  return 'Excruciating';
}

export function comfortBand(felt) {
  for (let i = 0; i < COMFORT_WORDS.length; i++) if (felt < COMFORT_WORDS[i][0]) return i;
  return COMFORT_WORDS.length - 1;
}

const HEX = /^#[0-9a-fA-F]{6}/;      // Python's _HEX.match: anchored at the start only (a prefix matches)
const _clamp = (v, lo = 0, hi = 1) => (v < lo ? lo : v > hi ? hi : v);

// Python's truthiness of a JSON value (breeder_cfg._apply reads the b keys with bool())
function truthy(v) {
  if (v === null || v === undefined) return false;
  if (typeof v === 'boolean') return v;
  if (typeof v === 'number') return v !== 0;                 // (NaN is true in Python)
  if (typeof v === 'string' || Array.isArray(v)) return v.length > 0;
  if (typeof v === 'object') return Object.keys(v).length > 0;
  return true;
}

// The one rounding rule Python and JS compute bit for bit (halves round up): floor(v * 10**d + 0.5) / 10**d.
export function roundD(v, d) { return Math.floor(v * 10 ** d + 0.5) / 10 ** d; }

// a finite number from a message, else null (booleans and strings are not numbers)
export function num(v) { return typeof v === 'number' && Number.isFinite(v) ? v : null; }

// Python's v % 360.0 for a finite float (the result takes the divisor's sign; a remainder of zero is +0)
function pyMod360(v) {
  let m = v % 360;
  if (m < 0) m += 360;
  return m === 0 ? 0 : m;
}

const own = (o, k) => o !== null && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k);

// raw (anything) cleaned onto out (a clean cfg) in place; only the SPEC keys are looked up, in SPEC order
function apply(out, raw) {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return out;
  for (const k of KEYS) {
    if (!own(raw, k)) continue;
    const v = raw[k], sp = SPEC[k];
    if (sp[0] === 'f') {
      let f = num(v);
      if (f === null) continue;
      if (k === 'face') f = pyMod360(f);
      f = _clamp(f, sp[1], sp[2]);
      out[k] = roundD(f, sp[4]);
    } else if (sp[0] === 'b') {
      out[k] = truthy(v);                                   // (breeder_cfg: plain bool(v), not the display stand's strict check)
    } else if (sp[0] === 'c') {
      out[k] = (typeof v === 'string' && HEX.test(v)) ? v : sp[1];   // (breeder_cfg: the raw string kept as-is, junk falls to the default)
    } else if (sp[0] === 'e') {
      if (typeof v === 'string' && sp[1].includes(v)) out[k] = v;
    }
  }
  return out;
}

// {cfg, changed}: raw (a partial settings object - anything) cleaned onto base (copied as-is when a dict, DEFAULTS
// otherwise; breeder_cfg.clean_cfg does not pre-clean the base).  changed lists the keys whose value differs from that
// base copy, in SPEC order.  Mirrors breeder_cfg.clean_cfg.
export function cleanCfg(raw, base = null) {
  const start = (base !== null && typeof base === 'object' && !Array.isArray(base)) ? Object.assign({}, base) : Object.assign({}, DEFAULTS);
  const cfg = apply(Object.assign({}, start), raw);
  return { cfg, changed: KEYS.filter((k) => cfg[k] !== start[k]) };
}

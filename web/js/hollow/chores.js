// The Hollow at work (CLIENT 7; integration 2.4; plan WP-26): what a unit of the hive does with its body while a chore
// runs at a device - a Wright's tendril fingers threading a spinneret, a valve wheel hauled round hand over hand, a ripe
// flask cut down from the Bloom's canopy, a Drone lifting a tray's goods and carrying a crate up the stairs, a Keeper's
// hand at a captive's shoulder, the Cantor's palms raised to the Lattice's glyphs.
//
// While a chore runs the unit's snapshot carries tend {k, j, at} (the device's kind, the job, its anchor) and anim 'work';
// the hub turns it into a service target (index.js serviceTarget: KIND[k].service[j], else the kind's service._, else the
// device's middle) in the unit's own frame - T {style, fwd, up, side, prop, row, face}: metres forward of its feet, up from
// them, to its right; row true for a point a service row names, false for a fallback; face (optional, for a fallback) how
// far short of the point the device's near face lies on the way to it - and person.js poses it here every frame, before
// the caste's hunch (hollow/alien.js alienPosture) is added:
//
//   chorePose(m, p, s, T, dt, out, anc)   writes the joint targets into p (person.js smooths them) and fills out (the caller's,
//       kept on the model): style (what it worked), lean (the torso's, in person.js's sense: < 0 bends forward), prop (in
//       the right hand: an item key or one of CHORE_TOOLS) and show (whether it is in the hand this frame: a lifted thing
//       is grasped at the bottom of the bend and let go when set down), k and n (where the chore's own cycle is, 0..1, and
//       how many cycles are done - a device's frame times its reaction to them, CLIENT 7.4: the pawl lifts as the lever is
//       pulled), reach (metres between the hands and where they were sent; NaN for a style that does not reach), named
//       (whether a service row named the point: a device may react only to work at a named point). anc (optional, the
//       caller's: {fwd, side}, metres in the unit's frame, NaN when unknown) is the middle of the chore's anchor cell,
//       where a held woman sits in the v1 kinds: a point no row names is kept clear of it as of the point itself
//   resolveStyle(style, job)         what a service row's style means for a job: a style of CHORE_STYLES as it is; 'tend',
//       nothing or junk: the job's own (CHORE_JOBS), else 'tend' (today's work)
//   jobStyle(job), jobProp(job)      integration 2.4's canonical jobs (ECONOMY 6.3's chores, N-10's actions, the v1 jobs
//       and the logistics' hands) -> their own style and prop
//   CHORE_STYLES, CHORE_TOOLS, CHORE_JOBS, CHORE_CYCLE (seconds a cycle, 0: none), REACH_STYLES
//
// The hands go to the work by a small solver - damped least squares over the shoulder's three turns and the elbow, warm
// from the last frame and pulled toward each style's own angles - on the skeleton person.js builds (its joints, its
// offsets, the shoulder's ZXY turn), with the torso's lean, the turn of the chest and the caste's hunch counted in: the
// hands land on the service point for every caste, tall or squat. The legs stay together (no spread: both legs alike,
// no sideways swing) - a squat for low work, a braced stance to push; a unit on the move (a crate carried) keeps its
// gait's legs.
//
// Where a hand goes (decisions.md, the coordinator's Dec 19 rule): only to a point a kind's service row names - a
// valve, a slab, a feed port, a strap's buckle, her wrist or her shoulder for a guiding hand (CLIENT 7.2) - never into
// the space a held woman fills. A point no row names (the hub's fallback, the device's middle; person.js's, the middle
// of a chore's anchor cell) is never reached for: the work is done at arm's length in front of the device's near face
// (T.face short of the point; FACE_GAP more, so a style's swing and a tool's tip stay outside it) and as far from the
// middle of the chore's anchor cell (where a woman held in a v1 kind sits, perhaps between the unit and the middle;
// NEAR_FACE + FACE_GAP), at the unit's own working height - or, with no room for that in front of the unit, the unit
// watches. A point whose near face the target does not give is watched: the hub's fallback (a device's middle - the
// device may hold someone, and its extent is the hub's to know); person.js's anchor fallback gives its cell's (NEAR_FACE,
// half a block). A guiding job (a hand to a captive: put, take, round, keep, meet, wake, tonic) with no row is always
// watched. T.row says which a point is;
// without it (a hub that does not mark its fallback) a point is a row's only when the target names a style of its own
// or a prop, which the hub's fallback never does - so a fallback is never taken for a row (a row that names neither is
// worked as a fallback until the hub marks it). A named point out of reach - FAR_OUT past what the arm reaches with the
// torso leaning in: a unit not yet at its place, a point set too high - is watched too, never bowed to.
//
// Import-free, nothing made per call (CLIENT 0.2 #3, #6): the solver's scratch is module-level, the per-unit state lives
// on `out` (its arrays made with the unit's first chore). Fail soft (0.2 #5): junk targets, styles and jobs fall back.

export const TAU = Math.PI * 2;
const fin = (v) => typeof v === 'number' && v - v === 0;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const ease = (x) => { const t = x < 0 ? 0 : x > 1 ? 1 : x; return t * t * (3 - 2 * t); };
const has = (t, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(t, k);

// ------------------------------------------------------------------------------------------------- the styles
export const CHORE_STYLES = Object.freeze(['tend', 'valve', 'lever', 'thread', 'reach_up', 'low', 'lift', 'carry', 'tap', 'probe', 'crank', 'scrape',
  'pour', 'brace', 'guide', 'read', 'watch']);
// the styles whose hands go to the service point (the reach test's; a carry holds before the chest, a watch looks)
export const REACH_STYLES = Object.freeze(['tend', 'valve', 'lever', 'thread', 'reach_up', 'low', 'lift', 'tap', 'probe', 'crank', 'scrape', 'pour',
  'brace', 'guide', 'read']);
const REACH_SET = new Set(REACH_STYLES);
// a cycle of each style, seconds (CLIENT 7.2's rates): a lever pulled every 2.5 s, a crank turned at 0.7 Hz, a stroke
// of the scraper at 0.5 Hz, taps at most 1.6 a second; 0: a still style
export const CHORE_CYCLE = Object.freeze({ tend: 2.4, valve: 2, lever: 2.5, thread: 1 / 1.4, reach_up: 1 / 0.6, low: 1.25, lift: 3, carry: 0, tap: 1.25,
  probe: 1 / 0.3, crank: 1 / 0.7, scrape: 2, pour: 4, brace: 2.5, guide: 0, read: 5, watch: 0 });
// the alien tools person.js makes (setTool): a bone rod with a glowing tip, a curved bone hook, a flat chitin blade, a
// ribbed chitin canister, a ribbed crate of goods carried in both hands - anything else a prop names is an item key
export const CHORE_TOOLS = Object.freeze(['wand', 'hook', 'scraper', 'canister', 'crate']);
// a style's own tool when the row names none
const STYLE_TOOL = { probe: 'wand', scrape: 'scraper', pour: 'canister' };
// the reach of a long tool past the grip (metres, along the forearm): its tip (the wand's glow, the hook's curl, the
// scraper's edge) is what goes to the work
const TOOL_LEN = { wand: 0.33, hook: 0.3, scraper: 0.25 };
// A point no service row names (metres): the work is done at most WORK_ARM in front of the unit and at least its face
// (T.face: the device's near face) + FACE_GAP short of the point, along the way to it, and NEAR_FACE + FACE_GAP from the
// middle of the chore's anchor cell; with less than WORK_MIN of room there (or the point not ahead, or no face given), it
// is watched. NEAR_FACE: the near face of a block about its middle (person.js's anchor fallback gives it as its face).
// FACE_GAP: past the furthest a hand gets beyond its point - a style's swing (a crank's 0.07) and the hand itself past where it
// is sent (the grip lies beyond the wrist; a long tool's tip a little past its point)
export const NEAR_FACE = 0.5, FACE_GAP = 0.15;
const WORK_ARM = 0.5, WORK_MIN = 0.2;
// a named point more than FAR_OUT past the arm's reach with the torso leaned in (metres) is watched; back to work when
// it comes within FAR_BACK (the same rule both ways would flicker at the edge)
export const FAR_OUT = 0.4;
const FAR_BACK = 0.3;

// ------------------------------------------------------------------------------------------------- the jobs
// integration 2.4: tend.j is one of ECONOMY's jobs or N-10's action names; a kind's service table is keyed by them and an
// unknown job falls back to service._. A row that names no style (or 'tend') gets its job's own: the work then reads
// as that work on every kind, a v1 kind with no table as much as a new one. [style, prop or null]
const JOBS = {
  // ECONOMY 6.3: the hive's levers and the generic chores
  repair: ['thread', null], regrow: ['pour', 'canister'], restart: ['tap', null], unjam: ['lever', null], collect: ['lift', null],
  crown: ['thread', null], spark: ['lever', null], brine: ['pour', 'canister'], turn: ['crank', null], scrape: ['scrape', 'scraper'],
  refill: ['pour', 'canister'], elute: ['tap', null], cut: ['reach_up', 'hook'], tonic: ['guide', null], grow: ['probe', 'wand'],
  apply: ['tap', 'design_slate'], install: ['crank', 'hand_spool'], resin: ['pour', 'canister'], tools: ['lift', null], carry: ['carry', null],
  water: ['low', 'canister'], bowl: ['low', null], crank: ['crank', null], keep: ['guide', null], meet: ['guide', null],
  free_capsule: ['valve', null], goods: ['lift', 'crate'], answer: ['watch', null], wake: ['guide', null], service: ['tap', null],
  // N-10's actions: a woman put in or taken out, a reading, a round, a call, a launch, a breath of the censer
  put: ['guide', null], take: ['guide', null], read: ['read', null], round: ['guide', null], call: ['tap', null], launch: ['tap', null],
  breathe: ['lever', null],
  // the v1 jobs (CLIENT 7.3 "the 14": a gland restarted, an axle unjammed, geodes cracked off, a tray collected, a face
  // grown in the vat, a machine looked over, a specimen studied)
  crack: ['scrape', 'scraper'], skin: ['pour', 'canister'], inspect: ['probe', 'wand'], study: ['read', null],
  // the logistics' hands (WP-15): a crate hauled by the stairs, the hoard sorted, a haul put away
  haul: ['carry', 'crate'], sort: ['lift', null], deposit: ['lift', null],
};
export const CHORE_JOBS = Object.freeze(Object.keys(JOBS));
export function jobStyle(job) { return has(JOBS, job) ? JOBS[job][0] : null; }
export function jobProp(job) { return has(JOBS, job) ? JOBS[job][1] : null; }
const STYLE_OK = new Set(CHORE_STYLES);
export function resolveStyle(style, job) {
  if (typeof style === 'string' && style !== 'tend' && STYLE_OK.has(style)) return style;
  return has(JOBS, job) ? JOBS[job][0] : 'tend';
}

// ------------------------------------------------------------------------------------------------- the skeleton
// person.js's arm: the shoulder at (+-(chestW/2 + armW/2), chestH - 1.5) in the chest's frame (skin pixels), turned
// Z, X, Y; the elbow (upperArm - 1.5) below it; the grip (where a held thing hangs) at (0, -(lowerArm - 1.3), -0.3) in
// the elbow's frame. The grip relative to the shoulder for turns (x, y, z) and an elbow bend e - into G[0..2]:
//   w = (0, -A - L cos e + 0.3 sin e, -L sin e - 0.3 cos e); G = Rz(z) Rx(x) Ry(y) w
// (Every number goes in and out through module scratch - SA: [A, L, tx, ty, tz, result] - and the turns in their own
// arrays: a number handed to a call V8 does not inline, or returned from one, is a new heap number every frame.)
const G = new Float64Array(3), SA = new Float64Array(6);
function grip(q) {
  const A = SA[0], L = SA[1], x = q[0], y = q[1], z = q[2], e = q[3];
  const ce = Math.cos(e), se = Math.sin(e);
  const wy = -A - L * ce + 0.3 * se, wz = -L * se - 0.3 * ce;
  const cy = Math.cos(y), sy = Math.sin(y), cx = Math.cos(x), sx = Math.sin(x), cz = Math.cos(z), sz = Math.sin(z);
  const v1 = wz * sy, v2 = wy, v3 = wz * cy;
  const u2 = v2 * cx - v3 * sx, u3 = v2 * sx + v3 * cx;
  G[0] = v1 * cz - u2 * sz; G[1] = v1 * sz + u2 * cz; G[2] = u3;
}

// The solver: the arm's turns q = [x, y, z, e] (warm, in place) toward the grip reaching (tx, ty, tz) from the shoulder,
// pulled toward q0 (the style's own angles), within the limits; returns the distance left (skin pixels). Levenberg-
// Marquardt on the 3x4 system with the prior - (J'J + MU^2 I + lam I) d = J'r - MU^2 (q - q0), the Jacobian by forward
// differences - a step kept only when it does better (else the damping grows), so it never wanders off into the
// limits. Module scratch only.
const MU2 = 0.09;                // the pull toward the style's angles: a radian off them costs as much as 0.3 px of reach
const JM = new Float64Array(12), NM = new Float64Array(16), RV = new Float64Array(4), DQ = new Float64Array(4), Q1 = new Float64Array(4);
// the cost of turns q against q0 into SA[5]
function cost(q, q0) {
  grip(q);
  const r0 = SA[2] - G[0], r1 = SA[3] - G[1], r2 = SA[4] - G[2];
  let c = r0 * r0 + r1 * r1 + r2 * r2;
  for (let j = 0; j < 4; j++) { const d = q[j] - q0[j]; c += MU2 * d * d; }
  SA[5] = c;
}
// the arm (SA: its lengths and target) solved from q (in place); the distance left into SA[5]
function solve(q, q0, lo, hi, iters) {
  const tx = SA[2], ty = SA[3], tz = SA[4];
  cost(q, q0);
  let lam = 0.3, c0 = SA[5];
  for (let it = 0; it < iters; it++) {
    grip(q);
    const r0 = tx - G[0], r1 = ty - G[1], r2 = tz - G[2];
    const g0 = G[0], g1 = G[1], g2 = G[2];
    for (let j = 0; j < 4; j++) {
      Q1[0] = q[0]; Q1[1] = q[1]; Q1[2] = q[2]; Q1[3] = q[3];
      Q1[j] += 1e-4;
      grip(Q1);
      JM[j] = (G[0] - g0) * 1e4; JM[4 + j] = (G[1] - g1) * 1e4; JM[8 + j] = (G[2] - g2) * 1e4;
    }
    for (let a = 0; a < 4; a++) {
      RV[a] = JM[a] * r0 + JM[4 + a] * r1 + JM[8 + a] * r2 - MU2 * (q[a] - q0[a]);
      for (let b = 0; b < 4; b++) NM[a * 4 + b] = JM[a] * JM[b] + JM[4 + a] * JM[4 + b] + JM[8 + a] * JM[8 + b] + (a === b ? MU2 + lam : 0);
    }
    // Gaussian elimination (symmetric positive definite: no pivoting needed)
    for (let c = 0; c < 4; c++) {
      const d = NM[c * 4 + c];
      for (let r = c + 1; r < 4; r++) {
        const f = NM[r * 4 + c] / d;
        for (let k = c; k < 4; k++) NM[r * 4 + k] -= f * NM[c * 4 + k];
        RV[r] -= f * RV[c];
      }
    }
    for (let r = 3; r >= 0; r--) {
      let v = RV[r];
      for (let k = r + 1; k < 4; k++) v -= NM[r * 4 + k] * DQ[k];
      DQ[r] = v / NM[r * 4 + r];
    }
    for (let j = 0; j < 4; j++) {
      const dq = DQ[j], v = q[j] + (dq > 0.5 ? 0.5 : dq < -0.5 ? -0.5 : dq);
      Q1[j] = v < lo[j] ? lo[j] : v > hi[j] ? hi[j] : v;
    }
    cost(Q1, q0);
    const c1 = SA[5];
    if (c1 < c0) { q[0] = Q1[0]; q[1] = Q1[1]; q[2] = Q1[2]; q[3] = Q1[3]; c0 = c1; lam = lam * 0.4 > 0.02 ? lam * 0.4 : 0.02; }
    else lam *= 5;
  }
  grip(q);
  const r0 = tx - G[0], r1 = ty - G[1], r2 = tz - G[2];
  SA[5] = Math.sqrt(r0 * r0 + r1 * r1 + r2 * r2);
}
// a first guess in the arm's own plane (the law of cosines for the elbow, the shoulder swung to the point), the twist
// and the spread the style's: where a cold arm starts
function guess(q, q0, lo, hi) {
  const A = SA[0], L = SA[1], tx = SA[2], ty = SA[3], tz = SA[4];
  const d = Math.max(1e-3, Math.sqrt(tx * tx + ty * ty + tz * tz)), b = Math.sqrt(L * L + 0.09);
  const ce = Math.max(-1, Math.min(1, (A * A + b * b - d * d) / (2 * A * b))), ca = Math.max(-1, Math.min(1, (A * A + d * d - b * b) / (2 * A * d)));
  const x = Math.atan2(-tz, -ty) - Math.acos(ca), e = Math.PI - Math.acos(ce);
  q[0] = x < lo[0] ? lo[0] : x > hi[0] ? hi[0] : x;
  q[1] = q0[1]; q[2] = q0[2];
  q[3] = e < lo[3] ? lo[3] : e > hi[3] ? hi[3] : e;
}
const QW = new Float64Array(4);

// the arms' limits [x, y, z, e] (the right arm; the left mirrors y and z)
const LO_R = [-0.9, -1.3, -0.75, 0.02], HI_R = [3.25, 1.3, 1.3, 2.5];
const LO_L = [-0.9, -1.3, -1.3, 0.02], HI_L = [3.25, 1.3, 0.75, 2.5];
const LO_A = new Float64Array(4), HI_A = new Float64Array(4), Q0 = new Float64Array(4);

// ------------------------------------------------------------------------------------------------- the pose
// the hands' targets and the body's carriage for this frame, in the unit's frame (metres: fwd, up, side) - module scratch
const H = { rf: 0.5, ru: 0.5, rs: 0.5, lf: 0.5, lu: 0.5, ls: 0.5, nR: 0, nL: 0, lean: 0.5, cy: 0.5, hip: 0.5, kn: 0.5, an: 0.5, hx: 0.5, hy: 0.5, chx: 0.5,
  show: true, k: 0.5, t: 0.5, f: 0.5, u: 0.5, sd: 0.5, Hh: 0.5, cap: 0.5 };   // (its numbers made fractions first: written in place)
// (H.cap: the furthest forward a hand may go - the point itself for a point no row names, else no limit)
// the arms' own angles (the solver's pull, and the arm that does not reach): [x, y (in: + for the right arm), z (out: +
// for the right arm), e]
const ARM_REST = [0.12, 0.0, 0.04, 0.25];
const NOM = {
  tend: [0.9, 0.22, 0.06, 1.0], valve: [1.35, 0.22, 0.0, 0.6], lever: [1.4, 0.05, 0.05, 0.3], thread: [0.9, 0.25, 0.0, 1.4], reach_up: [2.5, 0.0, 0.1, 0.35],
  low: [1.3, 0.1, 0.0, 0.4], lift: [1.2, 0.15, 0.0, 0.5], carry: [0.7, 0.3, 0.0, 1.5], tap: [1.3, 0.05, 0.0, 0.9], probe: [1.4, 0.0, 0.05, 0.25],
  crank: [1.3, 0.05, 0.05, 1.0], scrape: [1.4, 0.05, 0.05, 0.5], pour: [0.9, 0.15, 0.0, 1.3], brace: [1.35, 0.1, 0.0, 0.35], guide: [0.9, 0.0, 0.15, 0.35],
  read: [1.0, 0.3, 0.0, 1.6], watch: [0.0, 0.0, 0.04, 0.15],
};
// the arm that does not reach, by style: braced on the work (lever, crank, scrape: a point beside the right hand), or
// hanging relaxed
const BRACED = { lever: [-0.32, -0.15, 0.02], crank: [-0.3, -0.1, 0.0], scrape: [-0.3, 0.1, 0.02] };

// person.js's seedPhase (a rhythm of its own a unit, the same in every browser and run)
function phaseOf(app) {
  const sd = Math.abs(Number(app && app.seed)) || 7;
  return ((((sd * 0.6180339887 + 0.37) % 1) + 1) % 1) * TAU;
}

// both hands at the point, w to either side (offset df forward, du up)
function two(f, u, sd, w, df, du) { H.rf = f + df; H.ru = u + du; H.rs = sd + w; H.lf = f + df; H.lu = u + du; H.ls = sd - w; }
// the carriage and the hands of a style at the cycle's place H.k (H.t: seconds; the point at (H.f, H.u, H.sd); H.Hh the
// unit's height)
function stylePose(style) {
  const k = H.k, t = H.t, f = H.f, u = H.u, sd = H.sd, Hh = H.Hh;
  H.nR = 1; H.nL = 1; H.lean = 0.1; H.cy = 0; H.hip = 0; H.kn = 0; H.an = 0; H.hx = 0.3; H.hy = 0; H.chx = 0; H.show = true;
  const s2 = Math.sin(TAU * k);
  switch (style) {
    case 'valve': {
      // hand over hand round a wheel facing it (its rim 0.17 m out): both hands turn it together, back and forth
      const a = 0.45 * s2, r = 0.17;
      H.rf = f - 0.02; H.ru = u + r * Math.sin(a); H.rs = sd + r * Math.cos(a);
      H.lf = f - 0.02; H.lu = u + r * Math.sin(a + Math.PI); H.ls = sd + r * Math.cos(a + Math.PI);
      H.lean = 0.12; H.hx = 0.2;
      break;
    }
    case 'lever': {
      // a pull every 2.5 s: down and in over 0.8 s, eased back over 1.7 s; the left hand braced on the work beside it
      const pull = k < 0.32 ? ease(k / 0.32) : 1 - ease((k - 0.32) / 0.68);
      H.rf = f + 0.05 - 0.12 * pull; H.ru = u + 0.18 - 0.36 * pull; H.rs = sd;
      H.nL = 2; H.lean = 0.1 + 0.08 * pull; H.hx = 0.25;
      break;
    }
    case 'thread': {
      // fine work, the hands close together, each in turn (1.4 Hz), the head bent close over it
      two(f, u, sd, 0.05, 0, 0);
      H.ru += 0.016 * s2; H.lu -= 0.016 * s2; H.rf += 0.01 * Math.cos(TAU * k); H.lf -= 0.01 * Math.cos(TAU * k);
      H.lean = 0.18; H.hx = 0.45;
      break;
    }
    case 'reach_up': {
      // both hands up at the work, small adjustments (0.6 Hz), the head tipped back to it
      two(f, u, sd, 0.09, 0, 0);
      H.ru += 0.03 * s2; H.lu -= 0.03 * s2;
      H.lean = -0.05; H.hx = -0.35;
      break;
    }
    case 'low': {
      // a squat, knees together, the hands working at the floor (0.8 Hz)
      two(f, u, sd, 0.09, 0, 0);
      H.rf += 0.05 * s2; H.lf -= 0.05 * s2;
      H.hip = 1.65; H.kn = -2.2; H.an = 0.55; H.lean = 0.45; H.hx = 0.3;
      break;
    }
    case 'lift': {
      // three seconds: bend to it, take it (a moment at the bottom: the thing in the hands from there), rise holding it
      // before the chest, turn and set it down to the side - let go - and back
      // (for a point no row names nothing goes past the point, nor out to the side: it is lifted and set back down there)
      const A0 = 0.26, A1 = 0.36, A2 = 2 / 3, cap = H.cap;
      const hf = cap < 0.32 ? cap : 0.32, hu = 0.58 * Hh, df = cap < 0.3 ? cap : 0.3, du = 0.5 * Hh, ds = cap < 9 ? 0 : -0.32;
      let pf, pu, ps, lean, cy;
      if (k < A1) {
        const e = ease(k / A0);
        pf = df + (f - df) * e; pu = du + (u - du) * e; ps = ds + (sd - ds) * e;
        lean = 0.15 + 0.3 * e; cy = 0.5 * (1 - e);
        H.hip = 0.25 * e; H.kn = -0.45 * e;
      } else if (k < A2) {
        const e = ease((k - A1) / (A2 - A1));
        pf = f + (hf - f) * e; pu = u + (hu - u) * e; ps = sd * (1 - e);
        lean = 0.45 - 0.4 * e; cy = 0;
        H.hip = 0.25 * (1 - e); H.kn = -0.45 * (1 - e);
      } else {
        const e = ease((k - A2) / (1 - A2));
        pf = hf + (df - hf) * e; pu = hu + (du - hu) * e; ps = ds * e;
        lean = 0.05 + 0.1 * e; cy = 0.5 * e;
      }
      H.rf = pf; H.ru = pu; H.rs = ps + 0.12; H.lf = pf; H.lu = pu; H.ls = ps - 0.12;
      H.lean = lean; H.cy = cy; H.hx = 0.3;
      H.show = k > 0.3 && k < 0.95;
      break;
    }
    case 'carry': {
      // holding it before the chest (walking if it moves)
      H.rf = 0.33; H.ru = 0.6 * Hh; H.rs = 0.13; H.lf = 0.33; H.lu = 0.6 * Hh; H.ls = -0.13;
      H.lean = 0.05; H.hx = 0.15;
      break;
    }
    case 'tap': {
      // the right hand at the glyphs, tapping (at most 1.6 a second); the left relaxed
      const tp = Math.abs(s2);
      H.rf = f - 0.04 + 0.035 * tp; H.ru = u; H.rs = sd;
      H.nL = 0; H.lean = 0.08; H.hx = 0.2;
      break;
    }
    case 'probe': {
      // the wand held out to it (its tip at the point), a slow scan (0.3 Hz)
      H.rf = f; H.ru = u; H.rs = sd + 0.07 * s2;
      H.nL = 0; H.lean = 0.1; H.hx = 0.25;
      break;
    }
    case 'crank': {
      // a hand circling a handle (0.7 Hz); the left braced
      H.rf = f + 0.07 * Math.cos(TAU * k); H.ru = u + 0.11 * s2; H.rs = sd;
      H.nL = 2; H.lean = 0.12; H.hx = 0.25;
      break;
    }
    case 'scrape': {
      // strokes down (0.5 Hz): down in 0.7 s, back up in 1.3 s; the left braced
      const st = k < 0.35 ? ease(k / 0.35) : 1 - ease((k - 0.35) / 0.65);
      H.rf = f - 0.02; H.ru = u + 0.14 - 0.28 * st; H.rs = sd;
      H.nL = 2; H.lean = 0.15; H.hx = 0.3;
      break;
    }
    case 'pour': {
      // the canister held over the port in both hands: tipped over 2 s, held 1 s, back
      const tl = k < 0.5 ? ease(k / 0.5) : k < 0.75 ? 1 : 1 - ease((k - 0.75) / 0.25);
      H.rf = f + 0.06 * tl; H.ru = u + 0.16 - 0.04 * tl; H.rs = sd + 0.04;
      H.lf = f + 0.04 * tl; H.lu = u + 0.12 - 0.04 * tl; H.ls = sd - 0.1;
      H.chx = -0.1 * tl; H.lean = 0.1; H.hx = 0.3;
      break;
    }
    case 'brace': {
      // both hands planted on it, pushing (0.4 Hz)
      two(f, u, sd, 0.17, 0, 0);
      H.lean = 0.3 + 0.05 * s2; H.hip = 0.12; H.kn = -0.3; H.an = 0.1; H.hx = 0.15;
      break;
    }
    case 'guide': {
      // a hand to her forearm or her shoulder (the point the device's row names), still, settling slowly
      H.rf = f; H.ru = u + 0.01 * Math.sin(t * 0.7); H.rs = sd;
      H.nL = 0; H.lean = 0.08; H.hx = 0.25;
      break;
    }
    case 'read': {
      // the hands raised, palms to the glyphs (a hand's breadth off them), swaying (0.2 Hz); the head lifted to them
      two(f, u, sd, 0.16, -0.12, 0);
      H.rs += 0.03 * s2; H.ls += 0.03 * s2;
      H.lean = 0.0; H.hx = -0.15;
      break;
    }
    case 'watch': {
      // standing guard, the head turned toward it
      H.nR = 0; H.nL = 0; H.lean = 0;
      H.hy = clamp(-Math.atan2(sd, Math.max(0.2, f)), -1.1, 1.1);
      H.hx = clamp(Math.atan2(0.92 * Hh - u, Math.max(0.3, Math.sqrt(f * f + sd * sd))), -0.4, 0.5);
      break;
    }
    default: {
      // tend: today's work, at the point - both hands at it, busy in turn (a reach, a turn of the wrist, never a sweep)
      two(f, u, sd, 0.1, 0, 0);
      const a = Math.sin(t * 2.6), b = Math.sin(t * 2.6 + 2.1);
      H.rf += 0.03 * a; H.ru += 0.02 * b; H.lf += 0.03 * b; H.lu -= 0.02 * a;
      H.lean = 0.1; H.hx = 0.32;
      break;
    }
  }
}

// The chest's frame for the solver (skin pixels): its origin in the root's frame and its turn (the spine's tilt
// sx, the chest's tilt cx and turn cy: XYZ Euler, as person.js sets them; pelvis level, no side bend)
const FR = { ox: 0, oy: 0, oz: 0, c1: 1, s1: 0, cY: 1, sY: 0 };
// a point (px, root frame: TP[0..2]) into the chest's frame, relative to the shoulder (TP[3], TP[4]) -> TP[0..2]
const TP = new Float64Array(5);
function toChest() {
  // P_c = Ry(-cy) Rx(-(sx + cx)) (P - O)
  const shx = TP[3], shy = TP[4];
  const dx = TP[0] - FR.ox, dy = TP[1] - FR.oy, dz = TP[2] - FR.oz;
  const y1 = dy * FR.c1 + dz * FR.s1, z1 = -dy * FR.s1 + dz * FR.c1, x1 = dx;
  const x2 = x1 * FR.cY - z1 * FR.sY, z2 = x1 * FR.sY + z1 * FR.cY;
  TP[0] = x2 - shx; TP[1] = y1 - shy; TP[2] = z2;
}

// the chore's state kept on `out` (made with the unit's first chore: growth, never in steady state)
function stateOf(o) {
  if (!o.qR) { o.qR = new Float64Array(4); o.qL = new Float64Array(4); o.warm = 0; o.was = ''; o.app = undefined; o.ph = 0.5; o.far = false; o.res = ''; o.job = undefined; o.at = new Float64Array(3); o.pt = new Float64Array(3); }
  return o;
}

// The forward tilt (radians, the torso about its spine as one) that brings a point within the arm's reach from the
// shoulder - from t0, forward for a point low or far, back (the caste's hunch straightened) for one high: the first
// tilt that reaches, else the nearest. pivot: the spine's joint (height, metres); Ts: from it to the shoulder; L: the
// arm's reach; (f, u, sd): the point, sx the shoulder's side
// TI: [t0, f, u, sd, sx, pivot, Ts, L] in; the tilt out in TI[0], how far the point stays out of reach there in TI[8]
const TI = new Float64Array(9);
function tiltFor() {
  const t0 = TI[0], f = TI[1], u = TI[2], sd = TI[3], sx = TI[4], pivot = TI[5], Ts = TI[6], L = TI[7];
  TI[8] = 0;
  // (Math.hypot is a call that takes its numbers boxed: the squares written out)
  const a0 = f - Ts * Math.sin(t0), b0 = u - pivot - Ts * Math.cos(t0), e0 = sd - sx;
  const d0 = Math.sqrt(a0 * a0 + b0 * b0 + e0 * e0);
  if (d0 <= L) return;
  const up = u > pivot + Ts * Math.cos(t0) && f < L * 0.9;
  let best = t0, bd = d0;
  for (let i = 1; i <= 36; i++) {
    const t = up ? t0 - i * 0.04 : t0 + i * 0.04;
    if (t < -0.25 || t > 1.25) break;
    const a = f - Ts * Math.sin(t), b = u - pivot - Ts * Math.cos(t), d = Math.sqrt(a * a + b * b + e0 * e0);
    if (d <= L) { TI[0] = t; return; }
    if (d < bd) { bd = d; best = t; }
  }
  TI[0] = best; TI[8] = bd - L;
}

export function chorePose(m, p, s, T, dt, out, anc) {
  const o = out || {};
  o.style = 'tend'; o.lean = 0; o.prop = null; o.show = false; o.k = 0; o.n = 0; o.reach = NaN; o.named = false;
  if (!m || !m.B || !p) return o;
  stateOf(o);
  const B = m.B, S = fin(m.s) && m.s > 0 ? m.s : 0.055;
  const look = m.alien && typeof m.alien === 'object' ? m.alien : null;
  const hk = look && fin(look.hunch) ? clamp(look.hunch, 0, 1) : 0, al = !!look;   // (alienPosture adds its stance to every true form)
  const job = s && s.tend && typeof s.tend === 'object' && typeof s.tend.j === 'string' ? s.tend.j : null;
  const Tok = !!T && typeof T === 'object';
  const rowStyle = Tok && typeof T.style === 'string' ? T.style : null;
  let style = resolveStyle(rowStyle, job);
  // the prop: the row's, else the job's own when the style came from the job, else the style's tool
  const ownStyle = !!rowStyle && rowStyle !== 'tend' && STYLE_OK.has(rowStyle);
  const rowProp = Tok && typeof T.prop === 'string' && T.prop ? T.prop : null;
  o.prop = rowProp || (!ownStyle && jobProp(job)) || STYLE_TOOL[style] || null;
  // did a service row name the point? (T.row; without it, only a target that names its own style or a prop - which the
  // hub's fallback never does: a fallback is never taken for a row)
  const named = Tok && (T.row === true || (T.row !== false && (ownStyle || !!rowProp)));
  o.named = named;
  const Hh = m.dims && fin(m.dims.H) ? m.dims.H : 1.8;
  // the point in the unit's frame (metres), bounded (a junk target: watched, as a point no row names)
  let f = Tok && fin(T.fwd) ? T.fwd : 0.6, u = Tok && fin(T.up) ? T.up : 0.55 * Hh, sd = Tok && fin(T.side) ? T.side : 0;
  f = clamp(f, 0.12, 3); u = clamp(u, -0.2, 1.7 * Hh); sd = clamp(sd, -1.5, 1.5);
  // (another chore - another style or job, the same at another anchor, or a point that jumped: another row - its reach
  // judged afresh; a point that moves with the unit keeps the judgement, so the edge does not flicker)
  const at = s && s.tend && typeof s.tend === 'object' && Array.isArray(s.tend.at) ? s.tend.at : null;
  const ax = at && fin(at[0]) ? at[0] : 0, ay = at && fin(at[1]) ? at[1] : 0, az = at && fin(at[2]) ? at[2] : 0;
  const jf = f - o.pt[0], ju = u - o.pt[1], js = sd - o.pt[2];
  if (style !== o.res || job !== o.job || ax !== o.at[0] || ay !== o.at[1] || az !== o.at[2] || jf * jf + ju * ju + js * js > 0.0625) {
    o.res = style; o.job = job; o.at[0] = ax; o.at[1] = ay; o.at[2] = az; o.far = false;
  }
  o.pt[0] = f; o.pt[1] = u; o.pt[2] = sd;
  if (!named && style !== 'watch' && style !== 'carry') {
    // a point no row names: never reached for. A guiding job is watched, and so is a point whose near face the target
    // does not give (the hub's fallback: a device's middle, the device perhaps holding someone); any other is worked at
    // arm's length in front of the unit, short of the device's near face (T.face) by FACE_GAP along the way to it, at
    // the unit's own working height (a low job at the floor, a high one above its head) - or watched, with no room for that
    const face = Tok && fin(T.face) && T.face >= 0 ? (T.face < 3 ? T.face : 3) : -1;
    if (style === 'guide' || face < 0) style = 'watch';
    else {
      const dh = Math.sqrt(f * f + sd * sd), room = dh - face - FACE_GAP, ar = NEAR_FACE + FACE_GAP;
      let w = room < WORK_ARM ? room : WORK_ARM;
      if (anc && typeof anc === 'object' && fin(anc.fwd) && fin(anc.side)) {
        // ... and as far from the anchor cell's middle (a woman held between the unit and the device's middle - a loom's
        // seat with its Keeper's place behind her): the first point along the way that comes within NEAR_FACE + FACE_GAP
        // of it ends the reach; a unit already that near it only watches
        const ux = f / dh, uz = sd / dh, b = anc.fwd * ux + anc.side * uz, c = anc.fwd * anc.fwd + anc.side * anc.side - ar * ar;
        if (c <= 0) w = -1;
        else if (b > 0 && b * b > c) { const w1 = b - Math.sqrt(b * b - c); if (w1 < w) w = w1; }
      }
      if (f < 0.25 || w < WORK_MIN) style = 'watch';
      else {
        const kk = w / dh;
        f *= kk; sd *= kk;
        u = style === 'low' ? (u < 0.3 ? u : 0.3) : style === 'reach_up' ? clamp(u, 0.95 * Hh, 1.15 * Hh) : clamp(u, 0.45 * Hh, 0.75 * Hh);
      }
    }
  }
  // the cycle (its phase the unit's own: worked out once a unit)
  if (o.app !== m.app) { o.app = m.app; o.ph = phaseOf(m.app) / TAU; }
  const t = fin(m.t) ? m.t : 0;
  const moving = !!(s && fin(s.speed) && s.speed > 0.25);
  const hipA = al ? 0.04 + 0.2 * hk : 0, knA = al ? 0.08 + 0.25 * hk : 0, tiltH = al ? 0.18 + 0.6 * hk : 0;
  const shX = (B.chestW / 2 + B.armW / 2) * S;
  let tool = 0, hipsY = 0;
  for (let pass = 0; pass < 2; pass++) {
    o.k = 0; o.n = 0;
    const cyc = CHORE_CYCLE[style] || 0;
    if (cyc > 0) { const v = t / cyc + o.ph; o.n = Math.floor(v); o.k = v - o.n; }
    H.k = o.k; H.t = t; H.f = f; H.u = u; H.sd = sd; H.Hh = Hh; H.cap = named ? 9 : f;
    stylePose(style);
    // the reach of a long tool (its tip goes to the work: the forearm counted that much longer)
    tool = H.nR === 1 && style !== 'pour' && style !== 'lift' && style !== 'carry' && has(TOOL_LEN, o.prop) ? TOOL_LEN[o.prop] : 0;
    // the hips' height as the legs stand (the caste's stance counted, added after by alienPosture)
    const hipF = (moving ? 0 : H.hip) + hipA, knF = (moving ? 0 : H.kn) - knA;
    const ky = B.thighLen * Math.cos(hipF);
    hipsY = Math.max(ky, ky + B.shinLen * Math.cos(hipF + knF));
    if (pass === 1 || moving || !REACH_SET.has(style) || H.nR !== 1) break;
    // the point out of reach even with the torso leaned in as far as it goes (a unit not yet at its place, a point set
    // too high): watched, never bowed to - judged on the point itself, not on the cycle's swing about it
    TI[0] = H.lean + tiltH; TI[1] = f; TI[2] = u; TI[3] = sd; TI[4] = shX; TI[5] = (hipsY + B.hipsH) * S;
    TI[6] = (B.waistH + B.chestH - 1.5) * S; TI[7] = (B.upperArm + B.lowerArm - 2.8) * S * 0.97 + tool;
    tiltFor();
    o.far = o.far ? TI[8] > FAR_BACK : TI[8] > FAR_OUT;
    if (!o.far) break;
    style = 'watch';
  }
  o.style = style;
  o.show = !!o.prop && H.show;
  // ---- the carriage: the torso tilted (forward for a point low or far, straightened for one high) until the right hand
  // can reach it - the caste's hunch counted, added after by alienPosture
  if (tool > 0 && H.nL === 1) {
    // a long tool held in both hands: the left on its shaft, below and behind the right (the tool's tip at the work)
    const shH = (hipsY + B.hipsH + B.waistH + B.chestH - 1.5) * S;
    const dx = H.rf, dy = H.ru - shH, dz = H.rs, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1, k = (tool + 0.12) / d;
    H.lf = H.rf - dx * k; H.lu = H.ru - dy * k; H.ls = H.rs - dz * k - 0.06;
  }
  let lean = H.lean;
  if (H.nR === 1 && !moving) {
    const pivot = (hipsY + B.hipsH) * S, Ts = (B.waistH + B.chestH - 1.5) * S;
    const L = (B.upperArm + B.lowerArm - 2.8) * S * 0.97 + tool;
    TI[0] = lean + tiltH; TI[1] = H.rf; TI[2] = H.ru; TI[3] = H.rs; TI[4] = shX; TI[5] = pivot; TI[6] = Ts; TI[7] = L;
    tiltFor();
    lean = TI[0] - tiltH;
  }
  lean = clamp(lean, -0.6, 1.2);
  let cy = H.cy;
  if (style !== 'lift' && style !== 'carry' && style !== 'watch') cy += clamp(-Math.atan2(sd, Math.max(0.25, f)) * 0.5, -0.45, 0.45);
  o.lean = -lean;                                                    // (person.js: < 0 bends forward)
  // ---- the legs: together (both alike, no sideways swing); the caste's stance is added after (alienPosture)
  if (!moving) {
    p.hipLX = H.hip; p.hipRX = H.hip; p.knL = H.kn; p.knR = H.kn; p.anL = H.an; p.anR = H.an;
    p.hipLZ = 0; p.hipRZ = 0;
  }
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestZ = 0; p.chestY = cy;
  if (H.chx) p.chestX = (fin(p.chestX) ? p.chestX : 0) + H.chx;
  if (H.hy) p.headY = H.hy;
  // the chest's frame as drawn after the hunch (the hips' height: person.js keeps the lower foot on the ground)
  const sx = o.lean * 0.6 + (fin(p.spineX) ? p.spineX : 0) - (al ? 0.12 + 0.32 * hk : 0);
  const cx = o.lean * 0.4 + (fin(p.chestX) ? p.chestX : 0) - (al ? 0.06 + 0.28 * hk : 0);
  const c0 = Math.cos(sx), s0 = Math.sin(sx), tot = sx + cx;
  FR.ox = 0; FR.oy = hipsY + B.hipsH + B.waistH * c0; FR.oz = B.waistH * s0;
  FR.c1 = Math.cos(tot); FR.s1 = Math.sin(tot); FR.cY = Math.cos(cy); FR.sY = Math.sin(cy);
  // ---- the head: its eyes on the work (the hands' point - the right hand's, between both hands' for the two-handed),
  // the torso's tilt and the caste's raised head (alienPosture: -(0.1 + 0.45 hunch)) counted; a style's own bias on top
  // (a thread looked at close, a glyph read from a little off); a still style (watch) the head its own way
  if (H.nR === 1 || H.nL === 1) {
    const two2 = H.nR === 1 && H.nL === 1 && style !== 'lever' && style !== 'crank' && style !== 'scrape';
    const wf = two2 ? (H.rf + H.lf) * 0.5 : H.rf, wu = two2 ? (H.ru + H.lu) * 0.5 : H.ru, ws = two2 ? (H.rs + H.ls) * 0.5 : H.rs;
    const fwdT = -(sx + cx), eyeL = (B.waistH + B.chestH + (fin(B.neckH) ? B.neckH : 0) + 4 * (fin(B.headK) ? B.headK : 1)) * S;
    const eF = eyeL * Math.sin(fwdT), eU = (hipsY + B.hipsH) * S + eyeL * Math.cos(fwdT);
    const want = Math.atan2(eU - wu, Math.max(0.15, Math.sqrt((wf - eF) * (wf - eF) + ws * ws)));
    const bias = style === 'thread' ? 0.12 : style === 'read' ? -0.05 : 0;
    p.headX = clamp(want - fwdT + bias + (al ? 0.1 + 0.45 * hk : 0), -0.5, 0.75);
    p.headY = clamp(-Math.atan2(ws, Math.max(0.2, wf)) - cy, -0.8, 0.8);
  } else p.headX = H.hx + (al ? 0.1 + 0.45 * hk : 0);
  // ---- the arms
  const A = B.upperArm - 1.5, Lf0 = B.lowerArm - 1.3, shY = B.chestH - 1.5, shX0 = B.chestW / 2 + B.armW / 2;
  const elMin = al ? 0.28 + 0.2 * hk : 0.02, hX = al ? 0.06 + 0.2 * hk : 0, hZ = al ? 0.08 : 0;
  const nom = NOM[style] || NOM.tend;
  const cold = o.was !== style || o.warm < 1;
  o.was = style; o.warm = 1;
  let worst = 0;
  for (let side = 0; side < 2; side++) {
    const R = side === 0, mode = R ? H.nR : H.nL;
    const q = R ? o.qR : o.qL, sg = R ? 1 : -1;
    // the target of this hand (metres, the unit's frame) - its own, braced beside the right hand, or none
    let tf = NaN, tu = NaN, ts = NaN;
    if (mode === 1) {
      if (R) { tf = H.rf; tu = H.ru; ts = H.rs; } else { tf = H.lf; tu = H.lu; ts = H.ls; }
    } else if (mode === 2) {
      const b = BRACED[style] || BRACED.lever;
      tf = H.rf + b[2]; tu = H.ru + b[1]; ts = H.rs + b[0];
    }
    if (mode === 0 || !fin(tf)) {
      // relaxed: the style's own angles for a still style (watch), else hanging
      const n = style === 'watch' ? NOM.watch : ARM_REST;
      if (R) { p.shRX = n[0] - hX; p.shRY = n[1]; p.shRZ = n[2] - hZ; p.elR = Math.max(elMin, n[3]); }
      else { p.shLX = n[0] - hX; p.shLY = -n[1]; p.shLZ = -n[2] + hZ; p.elL = Math.max(elMin, n[3]); }
      q[0] = NaN;                                                     // (cold again when it reaches next)
      continue;
    }
    const Lf = R && mode === 1 ? Lf0 + tool / S : Lf0;
    // the target in the chest's frame, from this shoulder (px): the model faces -z, its right is +x
    TP[0] = ts / S; TP[1] = tu / S; TP[2] = -tf / S; TP[3] = sg * shX0; TP[4] = shY;
    toChest();
    SA[0] = A; SA[1] = Lf; SA[2] = TP[0]; SA[3] = TP[1]; SA[4] = TP[2];
    Q0[0] = nom[0]; Q0[1] = sg * nom[1]; Q0[2] = sg * nom[2]; Q0[3] = Math.max(elMin, nom[3]);
    const lo = R ? LO_R : LO_L, hi = R ? HI_R : HI_L;
    for (let j = 0; j < 4; j++) { LO_A[j] = lo[j]; HI_A[j] = hi[j]; }
    LO_A[3] = Math.max(LO_A[3], elMin);
    const fresh = cold || !fin(q[0]) || !fin(q[1]) || !fin(q[2]) || !fin(q[3]);
    if (fresh) guess(q, Q0, LO_A, HI_A);
    solve(q, Q0, LO_A, HI_A, fresh ? 16 : 6);
    let e1 = SA[5];
    if (!fresh && e1 > 1.5) {
      // (the warm arm stuck far off - a point that jumped: start it again from the guess, and keep the better)
      guess(QW, Q0, LO_A, HI_A);
      solve(QW, Q0, LO_A, HI_A, 16);
      if (SA[5] < e1) { q[0] = QW[0]; q[1] = QW[1]; q[2] = QW[2]; q[3] = QW[3]; e1 = SA[5]; }
    }
    const err = e1 * S;
    if (err > worst) worst = err;
    // into person.js's targets, less what the caste's stance adds after (alienPosture: shX +hX, shZ -/+hZ)
    if (R) { p.shRX = q[0] - hX; p.shRY = q[1]; p.shRZ = q[2] - hZ; p.elR = q[3]; }
    else { p.shLX = q[0] - hX; p.shLY = q[1]; p.shLZ = q[2] + hZ; p.elL = q[3]; }
  }
  p.wrL = 0; p.wrR = 0;
  o.reach = H.nR === 1 || H.nL === 1 ? worst : NaN;
  return o;
}

// ------------------------------------------------------------------------------------------------- the back-rack
// What stands in the rack on a Drone's back while it hauls (ways_movers.js draws it): written into out {n: pieces, 0..3; res:
// what they are, or null; on: whether it wears the rack}. s: the unit's snapshot; o: chorePose's own out of this frame. The
// server's word goes before all (s.pack [res, n]); without it a load is known only by the chore: collecting, the rack fills by
// a piece each cycle done; hauling and carrying, it is full; at any other work it is not worn. Nothing is made; junk: not worn
export const PACK_MOST = 3;
const PACK_JOBS = { haul: 1, carry: 1, collect: 1 };
export function backRack(s, o, out) {
  out.on = false; out.n = 0; out.res = null;
  if (!s || typeof s !== 'object') return out;
  const p = s.pack;
  if (Array.isArray(p) && typeof p[0] === 'string' && fin(p[1])) {
    out.on = true; out.res = p[0]; out.n = clamp(Math.round(p[1]), 0, PACK_MOST);
    return out;
  }
  const t = s.tend, j = t && typeof t === 'object' ? t.j : null;
  if (!has(PACK_JOBS, j)) return out;
  out.on = true;
  out.n = j === 'collect' ? clamp(o && fin(o.n) ? Math.floor(o.n) : 0, 0, PACK_MOST) : PACK_MOST;
  return out;
}

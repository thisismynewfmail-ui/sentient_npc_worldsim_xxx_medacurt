// The Hollow at work (CLIENT 7; integration 2.4; plan WP-26): what a unit of the hive does with its body while a chore
// runs at a device - a Wright's tendril fingers threading a spinneret, a valve wheel hauled round hand over hand, a ripe
// flask cut down from the Bloom's canopy, a Drone lifting a tray's goods and carrying a crate up the stairs, a Keeper's
// hand at a captive's shoulder, the Cantor's palms raised to the Lattice's glyphs.
//
// While a chore runs the unit's snapshot carries tend {k, j, at} (the device's kind, the job, its anchor) and anim 'work';
// the hub turns it into a service target (index.js serviceTarget: KIND[k].service[j], else the kind's service._, else the
// device's middle) in the unit's own frame - T {style, fwd, up, side, prop, row, face, her}: metres forward of its feet, up
// from them, to its right; row true for a point a service row names, false for a fallback; face (optional, for a fallback)
// how far short of the point the device's near face lies on the way to it; her (optional) {fwd, side, top}: the middle of
// the woman the device holds nearest the point, and the top of her head - and person.js works it in two steps a frame:
//
//   chorePose(m, p, s, T, dt, out, anc)   the body: the joint targets into p, before the caste's hunch (hollow/alien.js
//       alienPosture) is added and person.js eases them - and out (the caller's, kept on the model) filled: style (what it
//       works), lean (the torso's, in person.js's sense: < 0 bends forward), prop (in the right hand: an item key or one of
//       CHORE_TOOLS), show (whether it is in the hand this frame: a lifted thing from the grasp to the setting down, a
//       crate carried once both hands are at it) and lit (whether its light is up: out before it is set down), k and n (where
//       the chore's own cycle is, 0..1, and how many are done - a device's frame times its reaction to them, CLIENT 7.4: the
//       pawl lifts as the lever is pulled), named (whether a service row named the point: a device may react only to work at a
//       named point). anc (optional, the caller's: {fwd, side}, metres in the unit's frame, NaN when unknown) is the middle of
//       the chore's anchor cell, where a held woman sits in the single-cell v1 kinds: a point no row names is kept clear of it
//       as of the point itself
//   choreArms(m, c, dt, out, on, swap, yaw, wp)   the hands: the arms solved on the pose c as it is eased this frame, and on
//       after the chore has ended, until both hands are home. Fills out.on (the hands are at the work: the cycle runs from
//       then; until then k stands at the end of one, where nothing is pulled, poured or held), out.reach (metres between the
//       hands and where the style wants them; NaN for a style that does not reach), out.ready (the right hand where a thing
//       is taken up or put away though it is out: at its shoulder, for a long tool that works overhead; a crate down before
//       the body), out.high (the chore's tool is taken up at the shoulder), out.regrip (the tool in the hand is to be put
//       away and taken again, at the other end), out.tip and out.over (0..1: how far what the hands hold is tipped, how
//       far the right hand is on its way: up from hanging, or out)
//   choreDrop(out)                   both hands let go of at once (the unit struck down, seated, held)
//   resolveStyle(style, job)         what a service row's style means for a job: a style of CHORE_STYLES as it is; 'tend',
//       nothing or junk: the job's own (CHORE_JOBS), else 'tend' (today's work)
//   jobStyle(job), jobProp(job)      integration 2.4's canonical jobs (ECONOMY 6.3's chores, N-10's actions, the v1 jobs
//       and the logistics' hands) -> their own style and prop
//   CHORE_STYLES, CHORE_TOOLS, CHORE_JOBS, CHORE_CYCLE (seconds a cycle, 0: none), REACH_STYLES
//
// The hands go to the work by a small solver - damped least squares over the shoulder's three turns and the elbow, warm
// from the last frame and pulled toward each style's own angles - on the skeleton person.js builds (its joints, its
// offsets, the shoulder's ZXY turn), on the torso as it is drawn - its lean, the turn of the chest, the caste's hunch: the
// hands land on the service point for every caste, tall or squat. The legs stay together (no spread: both legs alike,
// no sideways swing) - a squat for low work, a braced stance to push; a unit on the move (a crate carried) keeps its
// gait's legs.
//
// The way of a hand (the same rule as below: a captive may be behind the point): out of its hanging it goes up, or down,
// close to the unit's own body to the point's height, and from there straight out to the point, never past it but for the
// style's own swing (a few cm); back the same way when the chore ends, whatever it holds still in it; from one point to
// another by way of the body. A thing is taken up and put away only at the unit's own body (person.js _inHand): at its side; a
// long tool for work overhead at its shoulder, where it points up already (swung up from the hip its tip would sweep wide round
// the unit); a crate set down before it. A point too near for a long tool: the shoulder drawn back from it, the chest turned.
// A thing held in both hands is held clear of the unit's own trunk, however far the caste leans over it.
//
// Where a hand goes (decisions.md, the coordinator's Dec 19 rule): only to a point a kind's service row names - a
// valve, a slab, a feed port, a strap's buckle, her wrist or her shoulder for a guiding hand (CLIENT 7.2) - never into
// the space a held woman fills, nor through it: a named point inside that space, or with her in the way to it, is watched
// (when the target says where she is; for a guiding hand the anchor cell will do), and a guiding hand goes to her near side
// only. A point no row names (the hub's fallback, the device's middle; person.js's, the middle of a chore's anchor cell) is
// never reached for: the work is done at arm's length in front of the device's near face (T.face short of the point;
// FACE_GAP more, so a style's swing and a tool's tip stay outside it) and as far from the middle of the chore's anchor cell
// (NEAR_FACE + FACE_GAP), at the unit's own working height - or, with no room for that in front of the unit, the unit
// watches. A point whose near face the target does not give is watched: the hub's fallback (a device's middle - the
// device may hold someone, and its extent is the hub's to know); person.js's anchor fallback gives its cell's (NEAR_FACE,
// half a block). A guiding job (a hand to a captive: put, take, round, keep, meet, wake, tonic) with no row is always
// watched. T.row says which a point is; without it (a hub that does not mark its fallback) a point is a row's only when the
// target names a style of its own or a prop, which the hub's fallback never does - so a fallback is never taken for a row (a
// row that names neither is worked as a fallback until the hub marks it). A named point out of reach - FAR_OUT past what the
// arm reaches with the torso leaning in: a unit not yet at its place, a point set too high - or not ahead of the unit is
// watched too, never bowed to, never worked in the air.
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
// FACE_GAP: past the furthest a hand gets beyond its point - a style's swing (a lever's 0.05, a crank's 0.04) and the hand itself past where it
// is sent (the grip lies beyond the wrist; a long tool's tip a little past its point)
export const NEAR_FACE = 0.5, FACE_GAP = 0.15;
const WORK_ARM = 0.5, WORK_MIN = 0.2, CRATE_MIN = 0.45, TOOL_MIN = 0.45;   // (a crate takes more room before the unit's own trunk, a long tool before its shoulder)
// a named point more than FAR_OUT past the arm's reach with the torso leaned in (metres) is watched; back to work when
// it comes within FAR_BACK (the same rule both ways would flicker at the edge)
export const FAR_OUT = 0.4;
const FAR_BACK = 0.3;
// ... and so is one not ahead of the unit (metres forward of its feet), until it is clearly ahead: no arm works behind its back
const AHEAD = 0.12, AHEAD_BACK = 0.2;
// Where the held woman is (metres): the target's own word (T.her: the middle of her, and the top of her head) or, for a guiding
// hand whose point could be her shoulder or her wrist there (HER_R), the anchor cell's middle. A point nearer that middle
// than HER_BODY is inside the space she fills; a guiding hand's more than HER_PAST beyond it, from where the unit stands,
// reaches across her, another's with her in the way (HER_WAY to either side of it) through her: watched, all three.
// HEAD_OFF: how far a guiding unit's head stays from hers (their middles: two heads of 0.4 m, a corner turned)
const HER_R = 0.45, HER_PAST = 0.05, HER_BODY = 0.17, HER_WAY = 0.32, HER_TOP = 1.95, HEAD_OFF = 0.56;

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
  let sw = Math.atan2(-tz, -ty);
  if (sw < -Math.PI / 2) sw += TAU;                                    // (above the shoulder and a little behind it: up past the front, not down the back)
  const x = sw - Math.acos(ca), e = Math.PI - Math.acos(ce);
  q[0] = x < lo[0] ? lo[0] : x > hi[0] ? hi[0] : x;
  q[1] = q0[1]; q[2] = q0[2];
  q[3] = e < lo[3] ? lo[3] : e > hi[3] ? hi[3] : e;
}

// the arms' limits [x, y, z, e] (the right arm; the left mirrors y and z)
const LO_R = [-0.9, -1.3, -0.75, 0.02], HI_R = [3.25, 1.3, 1.3, 2.5];
const LO_L = [-0.9, -1.3, -1.3, 0.02], HI_L = [3.25, 1.3, 0.75, 2.5];
const LO_A = new Float64Array(4), HI_A = new Float64Array(4), Q0 = new Float64Array(4);

// ------------------------------------------------------------------------------------------------- the pose
// the hands' targets and the body's carriage for this frame, in the unit's frame (metres: fwd, up, side) - module scratch
const H = { rf: 0.5, ru: 0.5, rs: 0.5, lf: 0.5, lu: 0.5, ls: 0.5, nR: 0, nL: 0, lean: 0.5, cy: 0.5, hip: 0.5, kn: 0.5, an: 0.5, hx: 0.5, hy: 0.5, chx: 0.5,
  show: true, lit: true, both: false, k: 0.5, t: 0.5, f: 0.5, u: 0.5, sd: 0.5, Hh: 0.5, cap: 0.5, hand: 0.5, tip: 0.5, pv: 0.5, tl: 0.5, nk: 0.5, bf: 0.5 };   // (its numbers made
// fractions first: written in place)
// (H.cap: the furthest forward a hand may go - the point itself for a point no row names, else no limit; H.hand: the hand that
// guides, 1 the right, -1 the left; H.both: the prop takes both hands - a crate; H.tip: how far it is tipped, 0..1; H.pv, H.tl, H.nk: the
// height the torso tilts about, the caste's own tilt, from there to the neck)
// A crate about the hands that hold it (person.js _bothHands draws it so): they are at its sides, HOLD_W either way of its middle, its
// middle 0.08 m ahead of them, its lid 0.09 over them. TIP_POUR, TIP_CRATE: how far a canister, a crate is tipped over the
// port (radians): the canister about the right hand - its mouth, 0.18 m over the hand, comes down over the point -, the
// crate about the line between the hands
export const HOLD_W = 0.165, TIP_POUR = 1.9, TIP_CRATE = 0.9;
// how far forward a crate - or a hand with anything else - must be at the height u to be clear of the unit's own trunk, the
// torso leaning as it does: into H.bf
function before(u, lean) {
  const h = u + (H.both ? 0.09 : 0) - H.pv, t = lean + H.tl;
  H.bf = (H.both ? 0.2 : 0.14) + (h > 0 ? (h < H.nk ? h : H.nk) * Math.tan(t < 1 ? t : 1) : 0);
}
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
const BRACED = { lever: [-0.28, -0.15, -0.03], crank: [-0.28, -0.1, -0.03], scrape: [-0.26, 0.1, -0.03] };

// person.js's seedPhase (a rhythm of its own a unit, the same in every browser and run)
function phaseOf(app) {
  const sd = Math.abs(Number(app && app.seed)) || 7;
  return ((((sd * 0.6180339887 + 0.37) % 1) + 1) % 1) * TAU;
}

// both hands at the point, w to either side of the way to it (df along it, du up): a point aside is worked square to it, no hand past it
function two(f, u, sd, w, df, du) {
  const d = Math.sqrt(f * f + sd * sd), c = d > 0.05 ? f / d : 1, s = d > 0.05 ? sd / d : 0, a = f + df * c, b = sd + df * s;
  H.rf = a - w * s; H.ru = u + du; H.rs = b + w * c; H.lf = a + w * s; H.lu = u + du; H.ls = b - w * c;
}
// the carriage and the hands of a style at the cycle's place H.k (H.t: seconds; the point at (H.f, H.u, H.sd); H.Hh the
// unit's height)
function stylePose(style) {
  const k = H.k, t = H.t, f = H.f, u = H.u, sd = H.sd, Hh = H.Hh;
  H.nR = 1; H.nL = 1; H.lean = 0.1; H.cy = 0; H.hip = 0; H.kn = 0; H.an = 0; H.hx = 0.3; H.hy = 0; H.chx = 0; H.show = true; H.lit = true; H.tip = 0;
  const s2 = Math.sin(TAU * k);
  switch (style) {
    case 'valve': {
      // hand over hand round a wheel facing it (its rim 0.17 m out): both hands turn it together, back and forth
      const a = 0.45 * s2, r = 0.17;
      two(f, u, sd, r * Math.cos(a), -0.02, 0);
      H.ru += r * Math.sin(a); H.lu -= r * Math.sin(a);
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
      // (held clear of the unit's own trunk - a hunched one leans over it, so it holds the thing further out and bends less -, a crate's
      // middle at the point)
      const A0 = 0.26, A1 = 0.36, A2 = 2 / 3, cap = H.cap, w = H.both ? HOLD_W : 0.12, g = H.both ? f - 0.08 : f, bend = 0.63 - H.tl;
      const hu = (cap < 9 ? 0.5 : 0.58) * Hh, du = (cap < 9 ? 0.46 : 0.5) * Hh, ds = cap < 9 ? 0 : -0.32;
      before(hu, 0.05); let hf = H.bf > 0.32 ? H.bf : 0.32; if (cap < hf) hf = cap;
      before(du, bend < 0.15 ? bend : 0.15); let df = H.bf > 0.3 ? H.bf : 0.3; if (cap < df) df = cap;
      let pf, pu, ps, lean, cy;
      if (k < A1) {
        const e = ease(k / A0);
        pf = df + (g - df) * e; pu = du + (u - du) * e; ps = ds + (sd - ds) * e;
        lean = 0.15 + 0.3 * e; cy = 0.5 * (1 - e);
        H.hip = 0.25 * e; H.kn = -0.45 * e;
      } else if (k < A2) {
        const e = ease((k - A1) / (A2 - A1));
        pf = g + (hf - g) * e; pu = u + (hu - u) * e; ps = sd * (1 - e);
        lean = 0.45 - 0.4 * e; cy = 0;
        H.hip = 0.25 * (1 - e); H.kn = -0.45 * (1 - e);
      } else {
        const e = ease((k - A2) / (1 - A2));
        pf = hf + (df - hf) * e; pu = hu + (du - hu) * e; ps = ds * e;
        lean = 0.05 + 0.1 * e; cy = 0.5 * e;
      }
      H.rf = pf; H.ru = pu; H.rs = ps + w; H.lf = pf; H.lu = pu; H.ls = ps - w;
      H.lean = lean < bend ? lean : bend; H.cy = cap < 9 ? 0 : cy; H.hx = 0.3;
      H.show = k > 0.3 && k < 0.95; H.lit = k > 0.3 && k < 0.86;           // (its light out before it is let go)
      break;
    }
    case 'carry': {
      // holding it before the chest (walking if it moves), clear of the trunk
      const w = H.both ? HOLD_W : 0.13;
      before(0.6 * Hh, 0.05);
      H.rf = H.bf > 0.33 ? H.bf : 0.33; H.ru = 0.6 * Hh; H.rs = w; H.lf = H.rf; H.lu = H.ru; H.ls = -w;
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
      H.rf = f - 0.02 + 0.06 * Math.cos(TAU * k); H.ru = u + 0.11 * s2; H.rs = sd;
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
      // the canister in both hands before the port, the right round it, the left under its base: tipped over 2 s, held 1 s, back
      // (person.js _bothHands tips it as the hands do: its mouth comes down over the point, the left lifts its base)
      // - as far before it as that takes, but clear of the unit's own trunk
      const tl = k < 0.5 ? ease(k / 0.5) : k < 0.75 ? 1 : 1 - ease((k - 0.75) / 0.25), a = TIP_POUR * tl, g = f - (H.both ? 0.2 : 0.17);
      before(u + 0.16, 0.1);
      H.rf = g > H.bf ? g : H.bf < f ? H.bf : f; H.ru = u + 0.16 - 0.04 * tl; H.rs = sd + 0.02;
      H.lf = H.rf - 0.1 * Math.sin(a); H.lu = H.ru - 0.1 * Math.cos(a); H.ls = sd - 0.03;
      if (H.both) { H.rs = sd + HOLD_W; H.lf = H.rf; H.lu = H.ru; H.ls = sd - HOLD_W; }          // (a crate emptied: a hand to either side of it)
      H.chx = -0.1 * tl; H.lean = 0.1; H.hx = 0.3; H.tip = tl;
      break;
    }
    case 'brace': {
      // both hands planted on it, pushing (0.4 Hz)
      two(f, u, sd, 0.17, 0, 0);
      H.lean = 0.3 + 0.05 * s2; H.hip = 0.12; H.kn = -0.3; H.an = 0.1; H.hx = 0.15;
      break;
    }
    case 'guide': {
      // a hand to her forearm or her shoulder (the point the device's row names), still, settling slowly - the hand on that
      // side of her, so that it never reaches across her
      H.rf = f; H.ru = u + 0.01 * Math.sin(t * 0.7); H.rs = sd;
      H.lf = H.rf; H.lu = H.ru; H.ls = H.rs;
      if (H.hand > 0) H.nL = 0; else H.nR = 0;
      H.lean = 0.08; H.hx = 0.25;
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

// ------------------------------------------------------------------------------------------------- the hands on their way
// A hand never swings to its work: turned from hanging to the point all at once, the arm's joints throw it (and the tool in
// it) through a wide arc past the point - and what is behind the point is a captive. The hand's place is moved instead, and
// the arm solved to it every frame on the torso as it is drawn (choreArms, after person.js has eased the body's pose): from
// where it hangs, up or down a column close to the unit's own body to the point's height, then straight out to the point;
// back the same way when the chore ends, the tool still in it. A point that changes: in first, then to the new height. What
// moves is the working end - the tip of a long tool, else the grip. (Metres, the unit's frame: forward, up, to its right.)
// A long tool cannot be turned from hanging to pointing overhead without its tip sweeping a wide arc before the unit or beside it: for a
// point well above the shoulder (OVER) it is not taken at the hip but at the shoulder - the bare hand goes up there, close to the
// body, and draws it, already pointing up - and put away there again.
// VH, VT: the most a hand, a long tool's tip, is moved (m/s); AH, AT: how it gathers and loses speed (m/s2); RISE: this near
// the height it begins to go out; JUMP: a target this far from the last is another point; QV: the most a joint of the arm turns (radians a second); STUCK: an arm left this far from its hand's place at the point is solved afresh; FOLD: the cosine of the elbow's
// furthest bend counted on; OFF, DIP: the furthest past its point, over or under it, a tip is held when the folded arm cannot bring it nearer
const VH = 2, VT = 3, AH = 13, AT = 18, RISE = 0.1, JUMP = 0.25, FOLD = Math.cos(2.4), OFF = 0.04, DIP = 0.15, OVER = 0.3, QV = 9, STUCK = 0.15;
// a hand's state (o.hR, o.hL): its height and the speed of that, how far out it is (0 in the column .. 1 at the point) and that speed, the
// point (3), what is left of an offset (3), seconds out and seconds at the point, out or home, coming in first (another point), its tool's
// length, the crate's way down, its tool drawn at the shoulder
const HS = 17, U = 0, VU = 1, X = 2, VX = 3, PT = 4, OFS = 7, AGE = 10, HELD = 11, OUT = 12, IN = 13, TL = 14, LOWX = 15, HIGH = 16;
// the arms' own angles on the way (the solver's pull): a bare hand rises folded before the shoulder; a long tool's tip comes up before the unit, the elbow
// out behind it; one drawn at the shoulder points up from there, the elbow forward and low
const MID_HAND = [0.25, 0.0, 0.1, 2.1], MID_TOOL = [0.1, 0.6, 0.6, 1.7], MID_HIGH = [1.15, 0.0, 0.1, 2.3];

const num = (v) => (fin(v) ? v : 0);
// the chest as drawn: its turn CM (rows; the hips', the spine's and the chest's XYZ turns as person.js sets them on the joints) and the
// shoulders SH (right, left; skin pixels, the root's frame), out of the eased pose c
const EU = new Float64Array(3), EA = new Float64Array(9), EB = new Float64Array(9), CM = new Float64Array(9), SH = new Float64Array(6);
function euler(M) {
  const a = Math.cos(EU[0]), b = Math.sin(EU[0]), cy = Math.cos(EU[1]), d = Math.sin(EU[1]), e = Math.cos(EU[2]), f = Math.sin(EU[2]);
  M[0] = cy * e; M[1] = -cy * f; M[2] = d;
  M[3] = a * f + b * d * e; M[4] = a * e - b * d * f; M[5] = -b * cy;
  M[6] = b * f - a * d * e; M[7] = b * e + a * d * f; M[8] = a * cy;
}
function turned(M, N, O) {
  for (let r = 0; r < 9; r += 3) for (let k = 0; k < 3; k++) O[r + k] = M[r] * N[k] + M[r + 1] * N[3 + k] + M[r + 2] * N[6 + k];
}
function chestOf(c, B) {
  EU[0] = 0; EU[1] = num(c.pelvisY); EU[2] = num(c.pelvisZ); euler(EA);
  let x = EA[1] * B.hipsH, y = num(c.hipsY) + EA[4] * B.hipsH, z = EA[7] * B.hipsH;
  EU[0] = num(c.lean) * 0.6 + num(c.spineX); EU[1] = -num(c.pelvisY) * 0.5; EU[2] = num(c.spineZ); euler(EB); turned(EA, EB, CM);
  x += CM[1] * B.waistH; y += CM[4] * B.waistH; z += CM[7] * B.waistH;
  for (let i = 0; i < 9; i++) EA[i] = CM[i];
  EU[0] = num(c.lean) * 0.4 + num(c.chestX); EU[1] = num(c.chestY); EU[2] = num(c.chestZ); euler(EB); turned(EA, EB, CM);
  const sx = B.chestW / 2 + B.armW / 2, sy = B.chestH - 1.5;
  for (let i = 0; i < 6; i += 3) {
    const w = i === 0 ? sx : -sx;
    SH[i] = x + CM[0] * w + CM[1] * sy; SH[i + 1] = y + CM[3] * w + CM[4] * sy; SH[i + 2] = z + CM[6] * w + CM[7] * sy;
  }
}
// the hand being moved: HV 0-2 its shoulder, 3 the folded arm's least reach (to the working end), 4 how far forward its column may be, 5 its side (+1
// right, -1 left), 6 its tool's length, 7 the height it rests at, 8 the skin pixel (metres), 9 above (+1) or below (-1) the shoulder, 10 its tool points up;
// its column at the height CO[2]: CO[0] forward, CO[1] to the side; EP the point as the hand can have it; WE a working end
const HV = new Float64Array(11), CO = new Float64Array(3), EP = new Float64Array(3), WE = new Float64Array(3), QR = new Float64Array(4), QP = new Float64Array(4), QF = new Float64Array(4), WO = new Float64Array(6);
// the working end of the arm turned q (SA: its lengths) from the shoulder at SH[i], the unit's frame -> WE
function endOf(q, i) {
  grip(q);
  const S = HV[8], x = SH[i] + CM[0] * G[0] + CM[1] * G[1] + CM[2] * G[2], y = SH[i + 1] + CM[3] * G[0] + CM[4] * G[1] + CM[5] * G[2];
  WE[0] = -(SH[i + 2] + CM[6] * G[0] + CM[7] * G[1] + CM[8] * G[2]) * S; WE[1] = y * S; WE[2] = x * S;
}
// the column: beside the hand's own shoulder, a little before it (never past the point), round what the folded arm cannot reach. A bare hand rises before
// the shoulder, and so does the tip of a tool that points up from there. The tip of one taken at the hip is brought up right under its point, as near the
// body as may be, so that it only goes forward from there (EP: the point, from within)
function column() {
  const tool = HV[6] > 0, dv = CO[2] - HV[1], r = HV[3] + (tool ? 0.06 : 0.02), h2 = r * r - dv * dv, cap = HV[4];
  if (tool && HV[10] !== 1) {
    const ff = cap < 0.32 ? cap : 0.32, a = ff - HV[0], n2 = h2 - a * a;
    let d = EP[2] - HV[2];
    if (n2 > 0 && d * d < n2) d = -HV[5] * Math.sqrt(n2);            // (before the chest, never out past the point beside it)
    CO[0] = ff; CO[1] = HV[2] + d;
    return;
  }
  let ff = HV[0] + 0.08, ss = 0.04;
  ff = ff < 0.1 ? 0.1 : ff > 0.22 ? 0.22 : ff;
  if (ff > cap) ff = cap;
  if (h2 > 0) {
    const w = HV[0] + Math.sqrt(h2), lim = tool || cap < 0.32 ? cap : 0.32;
    if (w > ff) ff = w < lim ? w : lim > ff ? lim : ff;
    const a = ff - HV[0], s2 = h2 - a * a;
    if (s2 > 0.0016) ss = Math.sqrt(s2);
  }
  CO[0] = ff; CO[1] = HV[2] + HV[5] * ss;
}
// the point as the hand can have it: one nearer the shoulder than the folded arm reaches is worked at most OFF past it and DIP over or under
// it (away from the shoulder), the rest to its side of the shoulder
function within(st) {
  const a = st[PT] - HV[0], b = st[PT + 1] - HV[1], s = st[PT + 2] - HV[2], r = HV[3], d2 = a * a + b * b + s * s;
  EP[0] = st[PT]; EP[1] = st[PT + 1]; EP[2] = st[PT + 2];
  if (d2 >= r * r) return;
  let a2 = a > 0 ? a * r / Math.sqrt(d2 > 1e-6 ? d2 : 1e-6) : a;
  if (a2 > a + OFF) a2 = a + OFF;
  // (b2: how high it would have to be)
  let b2 = Math.sqrt(Math.max(0, r * r - a2 * a2 - s * s)) * HV[9];
  b2 = b2 > b + DIP ? b + DIP : b2 < b - DIP ? b - DIP : b2;
  if (b2 * HV[9] < b * HV[9]) b2 = b;
  EP[1] = HV[1] + b2;
  const m2 = Math.max(0, r * r - b2 * b2);
  if (a2 * a2 > m2) a2 = Math.sqrt(m2);
  const s2 = Math.sqrt(m2 - a2 * a2);
  EP[0] = HV[0] + a2;
  // (to the side it is on; a long tool's away from the way out to the point - never past it)
  EP[2] = HV[2] + (HV[6] > 0 && s * s < s2 * s2 ? (st[PT + 2] > 0 ? -s2 : s2) : s < 0 ? -s2 : s2);
}
// the speed for the way that is left (w: how much, v: the speed so far), into ED: a gathering, a cruise, a stop at the end
const ED = new Float64Array(1);
function pace(w, v, dt) {
  const tool = HV[6] > 0, a = tool ? AT : AH, top = tool ? VT : VH, br = Math.sqrt(2 * a * w);
  let n = v + a * dt;
  if (n > top) n = top;
  ED[0] = n > br ? br : n;
}

// the chore's state kept on `out` (made with the unit's first chore: growth, never in steady state)
function stateOf(o) {
  if (!o.tg) {
    o.tg = new Float64Array(8); o.hR = new Float64Array(HS); o.hL = new Float64Array(HS); o.qR = new Float64Array(4); o.qL = new Float64Array(4);
    o.sR = new Float64Array(4); o.sL = new Float64Array(4); o.mv = new Float64Array(5); o.at = new Float64Array(3); o.pt = new Float64Array(3);
    o.app = undefined; o.ph = 0.5; o.kc = 0.5; o.done = 0; o.wait = 0.5; o.go = 0.5; o.tool = 0.5; o.pu = 0.5; o.hand = 1;
    o.far = false; o.past = false; o.res = ''; o.job = undefined; o.last = 'tend'; o.on = false; o.snap = o.snap === true; o.anew = true; o.low = false; o.ready = false;
    o.regrip = false; o.high = false; o.turn = false; o.tip = 0.5; o.tl = 0.5; o.over = 0.5; o.cy = 0.5; o.hy = NaN; o.tip = 0; o.tl = 0; o.over = 0;
  }
  return o;
}

// The forward tilt (radians, the torso about its spine as one) that brings a point within the arm's reach from the
// shoulder - from t0, forward for a point low or far, back (the caste's hunch straightened) for one high: the first
// tilt that reaches, else the nearest. pivot: the spine's joint (height, metres); Ts: from it to the shoulder; L: the
// arm's reach; (f, u, sd): the point, sx the shoulder's side; most: the furthest it may tilt
// TI: [t0, f, u, sd, sx, pivot, Ts, L, -, most] in; the tilt out in TI[0], how far the point stays out of reach there in TI[8]
const TI = new Float64Array(10);
function tiltFor() {
  const most = TI[9], t0 = TI[0] < most ? TI[0] : most, f = TI[1], u = TI[2], sd = TI[3], sx = TI[4], pivot = TI[5], Ts = TI[6], L = TI[7];
  TI[0] = t0; TI[8] = 0;
  // (Math.hypot is a call that takes its numbers boxed: the squares written out)
  const a0 = f - Ts * Math.sin(t0), b0 = u - pivot - Ts * Math.cos(t0), e0 = sd - sx;
  const d0 = Math.sqrt(a0 * a0 + b0 * b0 + e0 * e0);
  if (d0 <= L) return;
  const up = u > pivot + Ts * Math.cos(t0) && f < L * 0.9;
  let best = t0, bd = d0;
  for (let i = 1; i <= 36; i++) {
    const t = up ? t0 - i * 0.04 : t0 + i * 0.04;
    if (t < -0.25 || t > most) break;
    const a = f - Ts * Math.sin(t), b = u - pivot - Ts * Math.cos(t), d = Math.sqrt(a * a + b * b + e0 * e0);
    if (d <= L) { TI[0] = t; return; }
    if (d < bd) { bd = d; best = t; }
  }
  TI[0] = best; TI[8] = bd - L;
}

export function chorePose(m, p, s, T, dt, out, anc) {
  const o = out || {};
  o.style = 'tend'; o.lean = 0; o.prop = null; o.show = false; o.lit = false; o.k = 0; o.n = 0; o.reach = NaN; o.named = false;
  if (!m || !m.B || !p) return o;
  stateOf(o);
  const B = m.B, S = fin(m.s) && m.s > 0 ? m.s : 0.055;
  const look = m.alien && typeof m.alien === 'object' ? m.alien : null;
  const hk = look && fin(look.hunch) ? clamp(look.hunch, 0, 1) : 0, al = !!look;   // (alienPosture adds its stance to every true form)
  const job = s && s.tend && typeof s.tend === 'object' && typeof s.tend.j === 'string' ? s.tend.j : null;
  const Tok = !!T && typeof T === 'object';
  const rowStyle = Tok && typeof T.style === 'string' ? T.style : null;
  let style = resolveStyle(rowStyle, job);
  const meant = style;
  // the prop: the row's, else the job's own when the style came from the job, else the style's tool
  const ownStyle = !!rowStyle && rowStyle !== 'tend' && STYLE_OK.has(rowStyle);
  const rowProp = Tok && typeof T.prop === 'string' && T.prop ? T.prop : null;
  const prop = rowProp || (!ownStyle && jobProp(job)) || STYLE_TOOL[style] || null;
  // did a service row name the point? (T.row; without it, only a target that names its own style or a prop - which the
  // hub's fallback never does: a fallback is never taken for a row)
  const named = Tok && (T.row === true || (T.row !== false && (ownStyle || !!rowProp)));
  o.named = named;
  const Hh = m.dims && fin(m.dims.H) ? m.dims.H : 1.8;
  // the point in the unit's frame (metres), as given: what is out of reach is judged where it is (bounded against junk alone)
  let f = clamp(Tok && fin(T.fwd) ? T.fwd : 0.6, -60, 60), u = clamp(Tok && fin(T.up) ? T.up : 0.55 * Hh, -60, 60), sd = clamp(Tok && fin(T.side) ? T.side : 0, -60, 60);
  // (the unit's own phase, worked out once a unit)
  if (o.app !== m.app) { o.app = m.app; o.ph = phaseOf(m.app) / TAU; }
  // (another chore - another style or job, the same at another anchor, or a point that jumped: another row - its reach
  // judged afresh, its cycle from the start; a point that moves with the unit keeps the judgement, so the edge does not flicker)
  const at = s && s.tend && typeof s.tend === 'object' && Array.isArray(s.tend.at) ? s.tend.at : null;
  const ax = at && fin(at[0]) ? at[0] : 0, ay = at && fin(at[1]) ? at[1] : 0, az = at && fin(at[2]) ? at[2] : 0;
  const jf = f - o.pt[0], ju = u - o.pt[1], js = sd - o.pt[2];
  const other = style !== o.res || job !== o.job || ax !== o.at[0] || ay !== o.at[1] || az !== o.at[2];
  const anew = other || jf * jf + ju * ju + js * js > JUMP * JUMP;
  if (anew) {
    o.res = style; o.job = job; o.at[0] = ax; o.at[1] = ay; o.at[2] = az; o.far = false; o.past = false;
    // (the cycle waits for the hands, and a moment - the unit's own, so that two that begin together do not work in step)
    o.kc = 0; o.wait = 0.3 * o.ph; o.anew = true;
    if (other) o.done = 0;
  }
  if (o.snap) { o.kc = o.ph; o.wait = 0; o.on = true; o.go = 1; }                 // (first drawn at its work: in the middle of it)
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
      if (f < 0.25 || w < (prop === 'crate' ? CRATE_MIN : has(TOOL_LEN, prop) ? TOOL_MIN : WORK_MIN)) style = 'watch';
      else {
        // (a long tool stays below the shoulder: overhead its way goes wider than is known to be free; a lift is taken at the waist,
        // the hands rising to it close before the body)
        const kk = w / dh;
        f *= kk; sd *= kk;
        u = style === 'low' ? (u < 0.3 ? u : 0.3) : style === 'reach_up' && !has(TOOL_LEN, prop) ? clamp(u, 0.95 * Hh, 1.15 * Hh) : clamp(u, 0.45 * Hh, (style === 'lift' ? 0.5 : 0.75) * Hh);
      }
    }
  }
  const nk = (B.waistH + B.chestH + num(B.neckH)) * S, hd = 4 * (fin(B.headK) ? B.headK : 1) * S;   // (to the neck, to the head's middle)
  let most = 1.25;
  if (named && REACH_SET.has(style)) {
    // where is she? (a point over her head is over her)
    const gd = style === 'guide', told = !!T.her && typeof T.her === 'object' && fin(T.her.fwd) && fin(T.her.side);
    const w = told ? (u > (fin(T.her.top) ? T.her.top : HER_TOP) + 0.1 ? null : T.her)
      : gd && anc && typeof anc === 'object' && fin(anc.fwd) && fin(anc.side) && (anc.fwd - f) * (anc.fwd - f) + (anc.side - sd) * (anc.side - sd) <= HER_R * HER_R ? anc : null;
    let cross = sd, room = f - 0.42;
    if (w) {
      const d = Math.sqrt(w.fwd * w.fwd + w.side * w.side), df = f - w.fwd, ds = sd - w.side;
      let past = d > 1e-3 ? (f * w.fwd + sd * w.side) / d - d : 0;
      if (d > 1e-3) cross = (sd * w.fwd - f * w.side) / d;
      if (!gd && past > 0 && (f * w.side - sd * w.fwd) * (f * w.side - sd * w.fwd) > HER_WAY * HER_WAY * (f * f + sd * sd)) past = 0;      // (the way to it leads past her)
      o.past = past > (o.past ? 0 : HER_PAST);
      if (o.past || df * df + ds * ds < HER_BODY * HER_BODY) style = 'watch';
      room = w.fwd - Math.sqrt(Math.max(0, HEAD_OFF * HEAD_OFF - w.side * w.side));
    }
    if (gd) {
      // a captive's shoulder or wrist: the hand on the point's side of her, the unit's head kept off hers (unknown: she may be
      // right beside the point)
      if (anew || o.snap) o.hand = cross < -0.02 && !prop ? -1 : 1;
      most = Math.asin(clamp((room - 0.6 * hd) / nk, -0.25, 0.95));
    }
  }
  H.hand = o.hand; H.both = prop === 'crate';
  const t = fin(m.t) ? m.t : 0;
  const moving = !!(s && fin(s.speed) && s.speed > 0.25);
  const hipA = al ? 0.04 + 0.2 * hk : 0, knA = al ? 0.08 + 0.25 * hk : 0, tiltH = al ? 0.18 + 0.6 * hk : 0;
  { const k0 = B.thighLen * Math.cos(hipA); H.pv = (Math.max(k0, k0 + B.shinLen * Math.cos(hipA - knA)) + B.hipsH) * S; H.tl = tiltH; H.nk = nk; }
  const shX = (B.chestW / 2 + B.armW / 2) * S * (style === 'guide' ? o.hand : 1);
  // the cycle: from its start once the hands are at the work (choreArms), n counted from there; until then at the end of one,
  // where everything is let go - a lever up, nothing poured, nothing in the hands
  const cyc = CHORE_CYCLE[style] || 0;
  if (cyc > 0 && o.on && !anew) {
    const d = fin(dt) && dt > 0 ? dt : 0;
    if (o.wait > 0) o.wait -= d;
    else { o.kc += d / cyc; if (o.kc >= 1) { const w = Math.floor(o.kc); o.done += w; o.kc -= w; } }
  }
  let tool = 0, hipsY = 0;
  for (let pass = 0; pass < 2; pass++) {
    const c1 = CHORE_CYCLE[style] || 0;
    o.k = c1 > 0 ? (o.kc > 0 ? o.kc : 0.9999) : 0; o.n = c1 > 0 ? o.done : 0;
    H.k = o.k; H.t = t; H.f = f; H.u = u; H.sd = sd; H.Hh = Hh; H.cap = named ? 9 : f;
    stylePose(style);
    // the reach of a long tool (its tip goes to the work: the forearm counted that much longer)
    tool = H.nR === 1 && style !== 'pour' && style !== 'lift' && style !== 'carry' && has(TOOL_LEN, prop) ? TOOL_LEN[prop] : 0;
    // the hips' height as the legs stand (the caste's stance counted, added after by alienPosture)
    const hipF = (moving ? 0 : H.hip) + hipA, knF = (moving ? 0 : H.kn) - knA;
    const ky = B.thighLen * Math.cos(hipF);
    hipsY = Math.max(ky, ky + B.shinLen * Math.cos(hipF + knF));
    if (pass === 1 || !REACH_SET.has(style)) break;
    // the point behind the unit, or out of reach even with the torso leaned in as far as it goes (a unit not yet at its place,
    // a point set too high): watched, never bowed to - judged on the point itself, not on the cycle's swing about it
    TI[0] = H.lean + tiltH; TI[1] = f; TI[2] = u; TI[3] = sd; TI[4] = shX; TI[5] = (hipsY + B.hipsH) * S;
    TI[6] = (B.waistH + B.chestH - 1.5) * S; TI[7] = (B.upperArm + B.lowerArm - 2.8) * S * 0.97 + tool; TI[9] = most;
    tiltFor();
    if (style === 'guide' && !moving) {
      // her wrist is low, and leaning further would bring its head to hers: it bends its knees to her, as far as that helps
      // (the first few degrees lower it hardly at all: each bend judged by itself, the least that brings the hand nearest kept)
      let best = TI[8], y0 = hipsY;
      for (let i = 1; i <= 9 && best > 0.03; i++) {
        const a = 0.1 * i, k1 = B.thighLen * Math.cos(a + hipA), y1 = Math.max(k1, k1 + B.shinLen * Math.cos(hipA - knA - a));
        TI[0] = H.lean + tiltH; TI[5] = (y1 + B.hipsH) * S;
        tiltFor();
        if (TI[8] < best - 0.01) { best = TI[8]; y0 = y1; H.hip = a; H.kn = -2 * a; H.an = a; }
      }
      TI[8] = best; hipsY = y0;
    }
    o.far = TI[8] > (o.far ? FAR_BACK : FAR_OUT) || f < (o.far ? AHEAD_BACK : AHEAD);
    if (!o.far) break;
    style = 'watch';
  }
  o.style = style;
  // the prop: a unit that only watches has nothing in its hands that takes both, or that it lifts or pours at the work (a tool of one
  // hand may hang in it); a crate is only ever lifted, carried or emptied
  o.prop = style === 'watch' ? (prop === 'crate' || prop === 'canister' || meant === 'lift' || meant === 'pour' || meant === 'carry' ? null : prop)
    : prop === 'crate' && style !== 'lift' && style !== 'carry' && style !== 'pour' ? null : prop;
  // (a crate carried, or brought to be emptied, is in the hands once both are there)
  const holds = m.toolKey === 'crate' && !!m.toolMesh && m.toolMesh.visible === true;
  if (style !== 'lift' && o.prop === 'crate') { H.show = o.on || holds; H.lit = H.show; }
  o.show = !!o.prop && H.show;
  o.lit = o.show && H.lit;
  // ---- the carriage: the torso tilted (forward for a point low or far, straightened for one high) until the hand
  // can reach it - the caste's hunch counted, added after by alienPosture - as the hand goes out to it
  if (tool > 0 && H.nL === 1) {
    // a long tool held in both hands: the left on its shaft, below and behind the right (the tool's tip at the work)
    const shH = (hipsY + B.hipsH + B.waistH + B.chestH - 1.5) * S;
    const dx = H.rf, dy = H.ru - shH, dz = H.rs, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1, k = (tool + 0.12) / d;
    H.lf = H.rf - dx * k; H.lu = H.ru - dy * k; H.ls = H.rs - dz * k - 0.06;
    // (before the shoulder, not beside it: a hand cannot come up there but behind the elbow)
    const lm = H.rf < 0.3 ? H.rf : 0.3; if (H.lf < lm) H.lf = lm;
  }
  let lean = H.lean, high = false;
  if ((H.nR === 1 || (style === 'guide' && H.nL === 1)) && !moving) {
    const pivot = (hipsY + B.hipsH) * S, Ts = (B.waistH + B.chestH - 1.5) * S;
    const L = (B.upperArm + B.lowerArm - 2.8) * S * 0.97 + tool;
    TI[0] = lean + tiltH; TI[1] = H.rf; TI[2] = H.ru; TI[3] = H.rs; TI[4] = shX; TI[5] = pivot; TI[6] = Ts; TI[7] = L; TI[9] = style === 'guide' ? most : 1.25;
    tiltFor();
    lean = TI[0] - tiltH;
    // (a long tool's work well above the shoulder, as the unit stands to it: drawn there, not at the hip - choreArms)
    high = tool > 0 && u > pivot + Ts * Math.cos(TI[0]) + (o.high ? OVER - 0.08 : OVER);
    if (H.hip < 0.2 || style === 'guide') { const l0 = lean < 0.05 ? lean : 0.05; lean = l0 + (lean - l0) * o.go; }     // (a squat or a bend to the floor at once)
  }
  lean = clamp(lean, -0.6, 1.2);
  let cy = H.cy;
  if (style !== 'lift' && style !== 'carry' && style !== 'watch') cy += clamp(-Math.atan2(sd, Math.max(0.25, f)) * 0.5, -0.45, 0.45);
  if (tool > 0 && !moving) {
    // a point nearer the shoulder than the folded arm brings a long tool's tip: the shoulder is drawn back from it, the chest turned
    const a = (B.upperArm - 1.5) * S, l = (B.lowerArm - 1.3) * S + tool, r2 = (a * a + l * l + 2 * a * l * FOLD) * 1.08, Ts = (B.waistH + B.chestH - 1.5) * S;
    let th = TI[0], back = 0;
    for (let i = 0; i < 18 && (cy > -0.8 || back < 0.25); i++) {
      // (turned as far as it goes: leant back from it as well)
      if (cy <= -0.8) { back += 0.05; lean -= 0.05; th -= 0.05; }
      const sf = Ts * Math.sin(th), su = (hipsY + B.hipsH) * S + Ts * Math.cos(th), ct = Math.cos(th), st = Math.sin(th), n = shX * Math.sin(cy), df = f - sf - n * ct, du = u - su + n * st, ds = sd - shX * Math.cos(cy);
      if (df * df + du * du + ds * ds >= r2) break;
      if (cy > -0.8) cy -= 0.1;
    }
    // (turned so, the other shoulder is the nearer one: its hand hangs, it would have to go past the point)
    o.turn = cy < (o.turn ? -0.25 : -0.4);
    if (o.turn) H.nL = 0;
  } else o.turn = false;
  o.lean = -lean;                                                    // (person.js: < 0 bends forward)
  // ---- the legs: together (both alike, no sideways swing); the caste's stance is added after (alienPosture)
  if (!moving) {
    p.hipLX = H.hip; p.hipRX = H.hip; p.knL = H.kn; p.knR = H.kn; p.anL = H.an; p.anR = H.an;
    p.hipLZ = 0; p.hipRZ = 0;
  }
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestZ = 0; p.chestY = cy;
  if (H.chx) p.chestX = (fin(p.chestX) ? p.chestX : 0) + H.chx;
  if (H.hy) p.headY = H.hy;
  // the torso's tilt as drawn after the hunch
  const sx = o.lean * 0.6 + (fin(p.spineX) ? p.spineX : 0) - (al ? 0.12 + 0.32 * hk : 0);
  const cx = o.lean * 0.4 + (fin(p.chestX) ? p.chestX : 0) - (al ? 0.06 + 0.28 * hk : 0);
  // ---- the head: its eyes on the work (the hands' point - the right hand's, between both hands' for the two-handed),
  // the torso's tilt and the caste's raised head (alienPosture: -(0.1 + 0.45 hunch)) counted; a style's own bias on top
  // (a thread looked at close, a glyph read from a little off); a still style (watch) the head its own way
  if (H.nR === 1 || H.nL === 1) {
    const two2 = H.nR === 1 && H.nL === 1 && style !== 'lever' && style !== 'crank' && style !== 'scrape';
    const wf = two2 ? (H.rf + H.lf) * 0.5 : H.rf, wu = two2 ? (H.ru + H.lu) * 0.5 : H.ru, ws = two2 ? (H.rs + H.ls) * 0.5 : H.rs;
    const fwdT = -(sx + cx), eyeL = nk + hd;
    const eF = eyeL * Math.sin(fwdT), eU = (hipsY + B.hipsH) * S + eyeL * Math.cos(fwdT);
    const want = Math.atan2(eU - wu, Math.max(0.15, Math.sqrt((wf - eF) * (wf - eF) + ws * ws)));
    const bias = style === 'thread' ? 0.12 : style === 'read' ? -0.05 : 0;
    p.headX = clamp(want - fwdT + bias + (al ? 0.1 + 0.45 * hk : 0), -0.5, 0.75);
    p.headY = clamp(-Math.atan2(ws, Math.max(0.2, wf)) - cy, -0.8, 0.8);
  } else p.headX = H.hx + (al ? 0.1 + 0.45 * hk : 0);
  // ---- the hands: where each is to be this frame, and how (1 at its own target, 2 braced on the work beside the point, 0 not
  // at the work) - drawn by choreArms; the arms themselves here at rest, as a hand that is home has them
  const tg = o.tg;
  tg[0] = H.rf; tg[1] = H.ru; tg[2] = H.rs; tg[3] = H.lf; tg[4] = H.lu; tg[5] = H.ls; tg[6] = H.nR; tg[7] = H.nL;
  if (H.nL === 2) {
    const b = BRACED[style] || BRACED.lever, d = Math.sqrt(f * f + sd * sd), c = d > 0.05 ? f / d : 1, s1 = d > 0.05 ? sd / d : 0;
    tg[3] = f + b[2] * c - b[0] * s1; tg[4] = u + b[1]; tg[5] = sd + b[2] * s1 + b[0] * c;                 // (beside it, square to the way to it: never past it)
  }
  o.tool = tool; o.pu = u; o.tl = H.tip; o.high = high;
  if (H.nR || H.nL) o.last = style;
  const n = style === 'watch' ? NOM.watch : ARM_REST, elMin = al ? 0.28 + 0.2 * hk : 0.02, hX = al ? 0.06 + 0.2 * hk : 0, hZ = al ? 0.08 : 0;
  p.shRX = n[0] - hX; p.shRY = n[1]; p.shRZ = n[2] - hZ; p.elR = Math.max(elMin, n[3]);
  p.shLX = n[0] - hX; p.shLY = -n[1]; p.shLZ = -n[2] + hZ; p.elL = Math.max(elMin, n[3]);
  p.wrL = 0; p.wrR = 0;
  return o;
}

// The hands of a chore (or of one that has just ended: still on their way home) drawn on the pose c person.js has eased for
// this frame: the arms' angles in c (shRX.., elR, shLX.., elL) replaced for a hand that is out, left alone for one that is
// home. on: a chore runs (chorePose has set out.tg this frame); swap: the right hand holds something else than the chore's
// prop - it comes home for it first; yaw, wp: where the unit stands and faces (a hand still at a place in the world leaves it
// straight, whatever the unit does meanwhile). Returns which hands are out (1 the right, 2 the left): call it until 0. Fills
// out.on (the hands are at the work), out.reach, out.ready (a thing may be taken up or put away where the right hand is: at its
// shoulder; a crate held in both hands down before the body), out.high (the chore's tool is to be taken up there, not at the hip),
// out.regrip (put the tool away and take it again), out.tip and out.over (how far what the hands hold is tipped, and how far
// the right hand is raised or out: both 0..1)
export function choreArms(m, c, dt, o, on, swap, yaw, wp) {
  if (!m || !m.B || !c || !o || !o.tg) return 0;
  const B = m.B, S = fin(m.s) && m.s > 0 ? m.s : 0.055, tg = o.tg, snap = o.snap && on;
  const look = m.alien && typeof m.alien === 'object' ? m.alien : null;
  const hk = look && fin(look.hunch) ? clamp(look.hunch, 0, 1) : 0, al = !!look, elMin = al ? 0.28 + 0.2 * hk : 0.02;
  const h = fin(dt) && dt > 0 ? (dt < 1 ? dt : 1) : 0, Hh = m.dims && fin(m.dims.H) ? m.dims.H : 1.8;
  // the unit's own motion since the last frame
  const mv = o.mv, y1 = num(yaw), y0 = mv[0];
  let moved = false, mx = 0, my = 0, mz = 0;
  if (wp && fin(wp.x) && fin(wp.y) && fin(wp.z)) {
    mx = mv[1] - wp.x; my = mv[2] - wp.y; mz = mv[3] - wp.z;
    moved = mv[4] === 1 && mx * mx + my * my + mz * mz < 1 && (y0 !== y1 || mx !== 0 || my !== 0 || mz !== 0);
    mv[0] = y1; mv[1] = wp.x; mv[2] = wp.y; mv[3] = wp.z; mv[4] = 1;
  } else mv[4] = 0;
  // (the shoulder drawn back from a point too near for a long tool stays back until the tool is in from it)
  { const g = o.hR; if (g[OUT] === 1 && g[TL] > 0 && g[X] > 0.02 && (!on || swap || g[IN] === 1)) { if (fin(o.cy)) c.chestY = o.cy; } else o.cy = num(c.chestY); }
  const hy = num(c.hipsY), sink = Math.abs(hy - (fin(o.hy) ? o.hy : hy)) * S * 4;
  o.hy = hy;
  chestOf(c, B);
  HV[8] = S; HV[9] = o.pu >= SH[1] * S ? 1 : -1;
  const key = m.toolKey, long = key && has(TOOL_LEN, key) ? TOOL_LEN[key] : 0;
  // a crate in the hands when the chore ends (or another begins that does not carry it): both hands bring it down before the body
  const holds = key === 'crate' && !!m.toolMesh && m.toolMesh.visible === true;
  const down = holds && (!on || swap || (o.anew && o.style !== 'carry'));
  // a long tool for work well above the shoulder: drawn there by the bare hand (up), put away there; the one in the hand taken at the other
  // end (it points down from the hip, the work is overhead - or the other way): put away, and taken again (out.regrip)
  const hand = o.hR, hi = on && o.high;
  if (snap) hand[HIGH] = hi ? 1 : 0;
  o.regrip = on && !swap && long > 0 && (hand[HIGH] === 1) !== hi;
  if (o.regrip) swap = true;
  const up = hi && swap && !key && !m.heldKey && !snap;
  if (up) hand[HIGH] = 1;
  o.ready = false;
  const lowNow = o.low ? holds : down, wasLow = o.low;
  o.low = lowNow;
  const nom = NOM[o.last] || NOM.tend, A = B.upperArm - 1.5, L0 = B.lowerArm - 1.3;
  let bits = 0, there = true, any = false, over = 0, worst = 0, go = 0, lowAt = true;
  for (let i = 0; i < 2; i++) {
    const R = i === 0, sg = R ? 1 : -1, st = R ? o.hR : o.hL, q = R ? o.qR : o.qL, q1 = R ? o.sR : o.sL, j = i * 3, mode = on ? tg[6 + i] : 0;
    const want = mode > 0 && !lowNow && (!swap || snap || (up && !R)), draw = up && R;
    if (mode === 1) any = true;
    if (!want && !draw && st[OUT] !== 1) { if (mode === 1) there = false; if (R) st[HIGH] = 0; continue; }          // (home: the arm is the pose's own)
    const tl = !R ? 0 : on && (!swap || snap) ? o.tool : long, Lf = L0 + tl / S;
    SA[0] = A; SA[1] = Lf;
    HV[0] = -SH[j + 2] * S; HV[1] = SH[j + 1] * S; HV[2] = SH[j] * S; HV[3] = Math.sqrt(A * A + Lf * Lf + 2 * A * Lf * FOLD) * S; HV[5] = sg; HV[6] = tl;
    // where it hangs at rest
    QR[0] = ARM_REST[0]; QR[1] = sg * ARM_REST[1]; QR[2] = sg * ARM_REST[2]; QR[3] = Math.max(elMin, ARM_REST[3]);
    endOf(QR, j);
    const hang = WE[1], tall = R && tl > 0 && st[HIGH] === 1;
    HV[10] = tall ? 1 : 0;
    // (a tool that points up rests at the shoulder: the hand just above it, before it, the tip over it)
    HV[7] = draw ? HV[1] + 0.8 * (HV[3] + 0.02) : tall ? HV[1] + 0.8 * (Math.sqrt(A * A + L0 * L0 + 2 * A * L0 * FOLD) * S + 0.02) + 0.92 * tl : hang;
    const gf = tg[j], gu = tg[j + 1], gs = tg[j + 2];
    let place = false;                                                                      // (its state begun again from where the hand is drawn)
    if (st[OUT] !== 1) {
      // it goes out: from where the arm is drawn
      q[0] = num(R ? c.shRX : c.shLX); q[1] = num(R ? c.shRY : c.shLY); q[2] = num(R ? c.shRZ : c.shLZ); q[3] = num(R ? c.elR : c.elL);
      for (let a = 0; a < 4; a++) q1[a] = q[a];
      const was = st[HIGH]; st.fill(0); st[OUT] = 1; st[TL] = tl; st[HIGH] = was;
      st[PT] = gf; st[PT + 1] = gu; st[PT + 2] = gs;
      place = true;
    } else if (st[TL] !== tl || (wasLow && !lowNow)) { st[TL] = tl; place = true; if (wasLow) st[X] = 0; }
    // its point: the live target while the chore wants it there; else where it was in the world
    let pf = st[PT], pu = st[PT + 1], ps = st[PT + 2];
    if (st[IN] === 2) { st[IN] = 0; place = true; }                                          // (in from its last point: the new one from here)
    if (moved) {
      const sa = Math.sin(y0), ca = Math.cos(y0), sb = Math.sin(y1), cb = Math.cos(y1), wx = -pf * sa + ps * ca + mx, wz = -pf * ca - ps * sa + mz;
      const f1 = -wx * sb - wz * cb, s1 = wx * cb - wz * sb;
      if (want) { WO[0] = f1; WO[1] = pu + my; WO[2] = s1; } else { pf = f1; pu += my; ps = s1; }
    } else { WO[0] = pf; WO[1] = pu; WO[2] = ps; }
    if (want && st[IN] === 0) {
      if (st[X] > 0.02 && !snap) {
        const a = gf - pf, b = gu - pu, d = gs - ps, a2 = gf - WO[0], b2 = gu - WO[1], d2 = gs - WO[2];
        const j1 = a * a + b * b + d * d, j2 = a2 * a2 + b2 * b2 + d2 * d2, jj = j1 < j2 ? j1 : j2, step = (HV[6] > 0 ? VT : VH) * h * 1.5 + 0.02;
        if (jj > JUMP * JUMP && !(holds && o.style === 'carry')) { st[IN] = 1; if (j2 < j1 || moved) { pf = WO[0]; pu = WO[1]; ps = WO[2]; } }
        else {
          if (jj > step * step) {                                                            // (a small jump: eased out)
            st[OFS] += (pf - gf) * st[X]; st[OFS + 2] += (ps - gs) * st[X];
            if (holds) { st[OFS + 1] += st[U] - gu; st[U] = gu; }
          }
          pf = gf; pu = gu; ps = gs;
        }
      } else { pf = gf; pu = gu; ps = gs; }
    } else if (want && moved) { pf = WO[0]; pu = WO[1]; ps = WO[2]; }
    st[PT] = pf; st[PT + 1] = pu; st[PT + 2] = ps;
    // (the column never past the point, nor far before the body)
    HV[4] = Math.max(0.06, pf - 0.04);
    if (place) {
      endOf(q, j);
      WO[3] = WE[0]; WO[4] = WE[1]; WO[5] = WE[2];
      st[U] = CO[2] = WE[1]; st[VU] = 0; st[VX] = 0; within(st); column();
      st[OFS] = WO[3] - (CO[0] + (EP[0] - CO[0]) * st[X]); st[OFS + 1] = 0; st[OFS + 2] = WO[5] - (CO[1] + (EP[2] - CO[1]) * st[X]);
    }
    if (snap) { st[X] = 1; st[U] = pu; st[OFS] = 0; st[OFS + 1] = 0; st[OFS + 2] = 0; }
    st[AGE] += h;
    let wf, wu, ws;
    if (lowNow) {
      // both hands together, the crate between them, straight down before the body
      if (!wasLow) { endOf(q, j); st[PT] = WE[0]; st[PT + 1] = WE[1]; st[PT + 2] = WE[2]; st[X] = 1; st[VX] = 0; st[OFS] = 0; st[OFS + 1] = 0; st[OFS + 2] = 0; }
      const lf = 0.33, lu = 0.42 * Hh, ls = sg * HOLD_W, a = st[PT] - lf, b = st[PT + 1] - lu, d = st[PT + 2] - ls, D = Math.sqrt(a * a + b * b + d * d);
      if (R) {
        pace(st[X] * D, st[VX], h); st[VX] = ED[0];
        st[X] = D < 0.02 || st[X] * D <= ED[0] * h + 0.004 ? 0 : st[X] - ED[0] * h / D;
        o.hL[LOWX] = st[X];
      } else st[X] = st[LOWX];                                                               // (the left with the right: the crate stays level)
      if (st[X] > 0) lowAt = false;
      wf = lf + a * st[X]; wu = lu + b * st[X]; ws = ls + d * st[X];
      st[U] = wu;
    } else {
      const n = Math.max(1, Math.ceil(h / 0.034)), dh = h / n;
      for (let k = 0; k < n; k++) {
        CO[2] = st[U]; within(st); column();
        const a = EP[0] - CO[0], d = EP[2] - CO[1], D = Math.sqrt(a * a + d * d), out = want && st[IN] === 0;
        const hu = (out ? EP[1] : HV[7]) - st[U], ah = Math.abs(hu), x = st[X];
        // up or down: at once on the way out, on the way home when it is in
        if (out || (st[IN] === 0 && x * D < RISE)) {
          pace(ah, st[VU], dh); st[VU] = ED[0];
          if (ah <= ED[0] * dh + 0.002 || (x === 1 && ah < 0.02 + VH * dh)) { st[U] += hu; if (ah < 0.002) st[VU] = 0; }
          else st[U] += hu > 0 ? ED[0] * dh : -ED[0] * dh;
        } else st[VU] = 0;
        // out to the point once near its height, or in
        const to = out && (ah < RISE || x > 0.5) ? 1 : 0, w = Math.abs(to - x) * D;
        pace(w, st[VX], dh); st[VX] = ED[0];
        if (w <= ED[0] * dh + 0.002) { st[X] = to; st[VX] = 0; } else st[X] = to > x ? x + ED[0] * dh / D : x - ED[0] * dh / D;
        if (st[IN] === 1 && st[X] === 0) st[IN] = 2;                                         // (in: the next frame takes the new point)
      }
      // (an offset eased out, never faster than a hand goes)
      const od = Math.sqrt(st[OFS] * st[OFS] + st[OFS + 1] * st[OFS + 1] + st[OFS + 2] * st[OFS + 2]), of = od * 9 > VH ? VH * h / od : 9 * h, fade = of < 1 ? 1 - of : 0;
      st[OFS] *= fade; st[OFS + 1] *= fade; st[OFS + 2] *= fade;
      CO[2] = st[U]; within(st); column();
      const x = st[X];
      wf = CO[0] + (EP[0] - CO[0]) * x + st[OFS]; wu = st[U] + st[OFS + 1]; ws = CO[1] + (EP[2] - CO[1]) * x + st[OFS + 2];
      // (past what the folded arm cannot reach, a tool's tip across the shoulder's front: above it for a point above, else below)
      const a = wf - HV[0], b = wu - HV[1], d = ws - HV[2], r = HV[3], v2 = r * r - a * a - d * d;
      if (x > 0 && x < 1 && b * b < v2) { const w = x < 0.85 ? 1 : 1 - ease((x - 0.85) / 0.15); wu += (HV[1] + HV[9] * Math.sqrt(v2) - wu) * w; }
    }
    // the arm to it: in the chest's frame, from this shoulder (px; the model faces -z, its right is +x)
    const px = ws / S - SH[j], py = wu / S - SH[j + 1], pz = -wf / S - SH[j + 2];
    SA[2] = CM[0] * px + CM[3] * py + CM[6] * pz; SA[3] = CM[1] * px + CM[4] * py + CM[7] * pz; SA[4] = CM[2] * px + CM[5] * py + CM[8] * pz;
    // ... pulled toward its angles on the way (hanging, folded, the style's own at the work), from those it had
    const mid = draw || tall ? MID_HIGH : tl > 0 ? MID_TOOL : MID_HAND, hb = tall ? 1 : ease(Math.abs(st[U] - hang) / 0.35), xb = ease(st[X]), ab = st[AGE] < 0.25 && !snap ? ease(st[AGE] / 0.25) : 1;
    if (R) over = hb > xb ? hb : xb;
    // (a bare hand that goes up past the shoulder: the elbow comes forward before it, or the arm is left folded behind)
    const ov = tl > 0 || draw || pu < HV[1] ? 0 : ease((st[U] - HV[1] + 0.35) / 0.3);
    for (let a = 0; a < 4; a++) {
      const g = a === 1 || a === 2 ? sg : 1, r = QR[a], v = r + (g * (mid[a] + (MID_HIGH[a] - mid[a]) * ov) - r) * hb, e = v + (g * nom[a] - v) * xb;
      Q0[a] = q1[a] + (e - q1[a]) * ab;
      LO_A[a] = R ? LO_R[a] : LO_L[a]; HI_A[a] = R ? HI_R[a] : HI_L[a];
    }
    if (Q0[3] < elMin) Q0[3] = elMin;
    if (LO_A[3] < elMin) LO_A[3] = elMin;
    if (snap || !fin(q[0]) || !fin(q[1]) || !fin(q[2]) || !fin(q[3])) guess(q, Q0, LO_A, HI_A);
    else {
      // (no joint turns faster than an arm does: folded close to the shoulder, a small step of the hand can ask for half a turn of it -
      // but as fast as the body goes down or up over it: a unit rising from a squat takes its hands with it, not out before it)
      const most = QV * h + sink;
      for (let a = 0; a < 4; a++) { const l = q[a] - most, u1 = q[a] + most; if (l > LO_A[a]) LO_A[a] = l < HI_A[a] ? l : HI_A[a]; if (u1 < HI_A[a]) HI_A[a] = u1 > LO_A[a] ? u1 : LO_A[a]; }
    }
    for (let a = 0; a < 4; a++) QP[a] = q[a];
    solve(q, Q0, LO_A, HI_A, snap ? 16 : h > 0.05 ? 10 : 6);
    if (tl === 0 && st[HELD] > 0.06 && SA[5] * S > STUCK) {
      // (folded into a corner of its limits, a bare arm can be left there by small steps: solved afresh, and turned that way if it is much the better)
      const was = SA[5], lo = R ? LO_R : LO_L, hi = R ? HI_R : HI_L, most = QV * h;
      guess(QF, Q0, lo, hi);
      solve(QF, Q0, lo, hi, 10);
      if (SA[5] < 0.5 * was) for (let a = 0; a < 4; a++) { const d = QF[a] - QP[a]; q[a] = QP[a] + (d > most ? most : d < -most ? -most : d); }
    }
    if (R) { c.shRX = q[0]; c.shRY = q[1]; c.shRZ = q[2]; c.elR = q[3]; } else { c.shLX = q[0]; c.shLY = q[1]; c.shLZ = q[2]; c.elL = q[3]; }
    // there? (a hand that cannot quite get there: after a moment)
    if (mode === 1 && !lowNow) {
      endOf(q, j);
      const a = WE[0] - gf, b = WE[1] - gu, d = WE[2] - gs, r = Math.sqrt(a * a + b * b + d * d);
      if (r > worst) worst = r;
      st[HELD] = want && st[X] === 1 && Math.abs(st[U] - EP[1]) < 1e-6 ? st[HELD] + h : 0;
      if (!(st[HELD] > 0 && (r < 0.06 || st[HELD] > 0.35 || snap))) there = false;
      const e = ease(st[X]);
      if (e > go) go = e;
    }
    // home again: the arm is the pose's own from the next frame
    const rests = !want && !lowNow && st[X] === 0 && Math.abs(st[U] - HV[7]) < 0.06;
    if (rests && (draw || tall)) o.ready = true;
    if (rests && !draw && !tall) { st[OUT] = 0; if (R) st[HIGH] = 0; } else bits |= R ? 1 : 2;
  }
  if (lowNow && lowAt) o.ready = true;
  // what the hands hold, tipped with the pour (never at once: a pour cut short is brought upright first), upright in the fist as it is raised
  const tw = (on ? o.tl : 0) - o.tip, ts = 3 * h;
  o.tip = snap || (tw <= ts && tw >= -ts) ? o.tip + tw : tw > 0 ? o.tip + ts : o.tip - ts;
  o.over = o.hR[OUT] === 1 ? over : 0;
  o.on = on && any && there; o.go = snap ? 1 : go; o.reach = any ? worst : NaN;
  o.snap = false; if (!lowNow) o.anew = false;
  if (!on) o.res = '';                                               // (left off: the same chore taken up again begins its cycle anew)
  return bits;
}
// the hands let go of at once (the unit struck down, seated, held): what the pose says of its arms is drawn
export function choreDrop(o) {
  if (!o || !o.tg) return 0;
  o.hR[OUT] = 0; o.hL[OUT] = 0; o.hR[HIGH] = 0; o.res = ''; o.hy = NaN; o.on = false; o.go = 0; o.low = false; o.ready = false; o.regrip = false; o.high = false; o.snap = false; o.mv[4] = 0;
  return 0;
}

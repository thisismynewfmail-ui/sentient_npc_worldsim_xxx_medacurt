// The poses of a captive held by the Hollow (docs/hollow.md "hold.k kinds and poses"), for person.js and the crowd's
// stand-ins (standins.js): the snapshot's pose is 'hold' and hold = {k: kind, m: mode, sg: struggle 0..1, sa: sag 0..1,
// ey: lids 0..1, at, f, s, sp} - plus, composed in the browser, the device's per-slot extras (hold extras: u, rc, st, sk,
// tmp, bp, sup, sat, perch, car, lim, cup, ship, drn, gz, ach) and an imposed motion (kick: its name, ka: seconds since).
//
// Every pose is fixed and neutral - supine with the arms at the sides (berth), upright with the wrists a little out from
// the sides (frame, organ, maw), arms crossed (cocoon), seated (loom, memory; echo: upright on a low bone bench), curled
// on the side (cradle), walking in place (wheel), floating (beam, sling); never kneeling - and the person's own state
// moves it: a struggle against the restraint (sg), sagging as strength goes (sa), the mode's head, eyes and mouth (m: an
// unknown mode is neutral, an unknown kind stands still). holdPose writes absolute joint targets into p, as
// display_pose.js does (person.js smooths them), and says how the body is carried; holdGroup turns the whole figure where
// a pose needs it (on its side in the cradle, reclined in the sling or a couch) from entities.js, like the Display Stand's
// tilt, and puts it back when the hold ends.
//
// The 33 new kinds bring their poses in their own modules (pose_<key>.js, plan 0.3): each calls registerPose(name, {pose,
// head, recline, lying, speed, group, checks}) and holdPose dispatches a hold kind it does not know to that registry;
// poses_all.js imports every pose module. HOLD_KINDS is derived: the built-in kinds and every registered one. The neutral
// envelope (CLIENT 5.5, G9) is the people suite's check over every registered pose, the 32 modes, struggle and sag 0 or 1
// and every kick (KICKS: no fasciculation - audit E3 - and the arc's jolt only a flinch at its sound and light).
//
// Sign conventions (person.js; the model faces -z): shLZ < 0 / shRZ > 0 spread the arms out, shLX / shRX > 0 swing them
// forward, shLY < 0 / shRY > 0 turn them in across the body, el > 0 bends the elbows, hipLX / hipRX > 0 swing the thighs
// forward, kn < 0 bends the knees, an < 0 points the toes, spineX / chestX > 0 tilt the torso back (< 0 forward),
// headX > 0 bows the head, neckX > 0 tips it back past the look-at limit, chestZ > 0 leans to her left, headY > 0 turns
// it to her left. No wrist joint is applied: hand motions are made with the elbow and the shoulder.
//
// Nothing is made per call (CLIENT 0.2 #3): the carriage object is the caller's `out` (or one kept on the model), the
// gaze and face arrays live on it, and px is made once per model. No imports: the Node tests run it as it is.

export const TAU = Math.PI * 2;
export const PI2 = Math.PI / 2;
export const c01 = (v) => (typeof v === 'number' && v - v === 0 ? (v < 0 ? 0 : v > 1 ? 1 : v) : 0);
const fin = (v) => typeof v === 'number' && v - v === 0;   // (a finite number: the test boxes nothing)
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const has = (t, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(t, k);
const pick = (t, k, d) => (has(t, k) ? t[k] : d);

// the built-in hold kinds (the 14 v1 kinds' poses, the beam and the sling); the registered ones are appended
const BUILTIN = ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'wheel', 'maw', 'echo', 'beam', 'sling'];
export const HOLD_KINDS = BUILTIN.slice();
// held lying down (picked as a low, wide shape on the ground: entities.js pick; game.js's crosshair)
const LYING = { berth: 1, cradle: 1 };
export function holdOf(s) { return s && !s.dead && s.hold && typeof s.hold === 'object' && typeof s.hold.k === 'string' ? s.hold : null; }

// a person's own phase for the rhythms of a pose, from her seed (the look's SEED is her appearance's seed: a stand-in
// drawn from her tile look and her live model move in step, and a row of women never in step with each other)
export function holdPhase(seed) {
  const sd = Math.abs(Number(seed)) || 7;
  return ((((sd * 0.6180339887) % 1) + 1) % 1) * TAU;
}

// The mode's head, eyes and mouth: hx bows (+) or lifts (-) the head, yaw / roll the amplitude of a turn and a lolling
// tilt at rate w (rad/s), tilt a held tilt, thrash: the turn grows with the struggle; lids the eyes when the server sends
// none; talk the mouth moving (1 talking, 0.5 murmuring); hum: the mouth held open; tremble a fine shake; dart: the eyes
// darting. Every mode has every key (0 where it has none), so a pose reads them all alike, nothing boxed.
const mode = (o) => Object.freeze({ hx: o.hx || 0, yaw: o.yaw || 0, roll: o.roll || 0, w: o.w || 0, thrash: o.thrash || 0, tremble: o.tremble || 0,
  tilt: o.tilt || 0, lids: o.lids === undefined ? 1 : o.lids, talk: o.talk || 0, hum: o.hum || 0, dart: o.dart || 0 });
const MODES_IN = {
  struggle: { hx: -0.05, yaw: 0.35, roll: 0.1, w: 3.2, thrash: 1, lids: 1 },
  panic:    { hx: -0.15, yaw: 0.55, roll: 0.14, w: 5.5, thrash: 1, tremble: 1, lids: 1 },
  plead:    { hx: -0.15, roll: 0.06, w: 1.6, talk: 1, lids: 1 },
  call:     { hx: -0.3, yaw: 0.25, w: 0.9, talk: 1, lids: 1 },
  defiant:  { hx: -0.2, lids: 1 },
  endure:   { hx: 0.28, roll: 0.03, w: 1.2, lids: 0.15 },
  watch:    { hx: 0.05, yaw: 0.45, w: 0.35, lids: 1 },
  talk:     { hx: 0.0, roll: 0.05, w: 1.4, talk: 1, lids: 1 },
  sag:      { hx: 0.25, roll: 0.12, w: 0.6, lids: 0.45 },
  despair:  { hx: 0.45, roll: 0.05, w: 0.8, lids: 0.5 },
  doze:     { hx: 0.45, roll: 0.06, w: 0.4, lids: 0 },
  limp:     { hx: 0.6, roll: 0.08, w: 0.5, lids: 0 },
  engaged:  { hx: 0.15, lids: 1 },
  dream:    { hx: 0.2, roll: 0.06, w: 0.3, lids: 0 },
  faint:    { hx: 0.6, lids: 0 },
  count:    { hx: 0.1, talk: 0.5, lids: 0.8 },
  claustro: { hx: -0.1, yaw: 0.5, roll: 0.1, w: 4.5, thrash: 0.7, tremble: 1, lids: 1 },
  listen:   { hx: 0.05, tilt: 0.18, lids: 0.9 },
  shield:   { hx: 0.35, tremble: 0.5, lids: 0.1 },
  drift:    { hx: 0.25, roll: 0.1, w: 0.25, lids: 0.4 },
  relive:   { hx: 0.1, yaw: 0.2, w: 2.4, dart: 1, lids: 0.9 },
  haze:     { hx: 0.3, roll: 0.12, w: 0.3, lids: 0.35 },
  calm:     { hx: 0.15, lids: 0.6 },
  hum:      { hx: -0.1, hum: 1, lids: 0.6 },
  break:    { hx: -0.2, yaw: 0.3, w: 5, thrash: 0.6, lids: 1 },
  speak:    { hx: -0.15, talk: 1, lids: 1 },
  silence:  { hx: 0.15, lids: 0.8 },
  work:     { hx: 0.3, lids: 0.8 },
  resist:   { hx: 0.0, yaw: 0.2, w: 2.0, tremble: 0.6, lids: 1 },
  walk:     { hx: 0.12, lids: 0.8 },
  slump:    { hx: 0.5, roll: 0.06, w: 0.5, lids: 0.4 },
  terror:   { hx: -0.15, yaw: 0.5, w: 6, thrash: 0.8, tremble: 1, lids: 1 },
};
export const MODES = {};
for (const k of Object.keys(MODES_IN)) MODES[k] = mode(MODES_IN[k]);
Object.freeze(MODES);
const NEUTRAL = mode({ lids: 1 });

// how much of the mode's head a pose allows (the halo holds the head back on the memory loom, the plate on the organ; the
// resonator plate resting at her jaw keeps the echo's head about level); a registered pose says its own (`head`)
const HEAD = new Map([['memory', 0.25], ['organ', 0.35], ['berth', 0.6], ['cradle', 0.4], ['sling', 0.6], ['echo', 0.5]]);   // (a Map: read without boxing)

// The imposed motions a device gives its occupants (hub.kick: entities.js puts the name and its age into her hold for
// KICK_S seconds; a stand-in gets the same from its device). No fasciculation (audit E3): the current through a woman is
// never shown; `jolt` is a flinch at the arc's sound and light, never a sag.
export const KICKS = Object.freeze(['start', 'jolt', 'launch', 'dock', 'stutter', 'sig', 'scream', 'tug', 'bell', 'beat']);
export const KICK_S = 3;

// The seats (CLIENT 5.2, one table for the furniture and the poses: biomech.js SEAT_DEFS draws the same; the people suite
// compares the two): surface height over the floor (m), back angle from vertical, arm rests (height, x). The couch's
// back reclines (rc 0.17..0.61); the beds lie; the heart seats her on a couch (audit A3: no hammock); the transit car's
// seat is low - upright, knees up (audit A4, errata 5.3).
export const SEATS = Object.freeze({
  chair: { h: 0.46, back: 0.08, arm: [0.66, 0.3] }, throne: { h: 0.62, back: 0.06, arm: [0.82, 0.32] },
  stool: { h: 0.48 }, bench: { h: 0.46 }, seatN: { h: 0.48, back: 0.02, arm: [0.55, 0.34] },
  couch: { h: 0.55, back: 0.17, arm: [0.7, 0.33], rc: [0.17, 0.61] }, deep: { h: 0.42, back: 0.45, arm: [0.62, 0.34] },
  bed: { h: 0.62, lying: true }, trough: { h: 0.5, lying: true }, board: { h: 0.62, lying: true, raise: 0.35 },
  capsule: { h: 0.11, back: 0.1, low: true },
});

// The Echo Cistern's low bone bench (audit A1, decisions: the Echo seated): its top this far above her soles, in metres.
// Her place is the server's (Kind.body_at: upright on the anchor's carpet), so devices.js draws the bench's top this high
// over that place, and the echo case below seats her on it - her own legs solved so that her soles rest on the floor
// whatever her height (a person's legs are short for her height here: at 0.2 m her thighs lie about level).
export const ECHO_SEAT = 0.2;
// The echo's face: what her own feelings show, but never a mouth held open - her mouth moves only when she speaks (the
// talking frames). An expression whose mouth stands open has a closed-mouthed one in its stead.
const SHUT = { surprised: 'curious', scared: 'worried', humming: 'uneasy', crying: 'sad', happy: 'content', playful: 'content' };
function shutFace(o, x) {
  if (!Array.isArray(x) || typeof x[0] !== 'string') { face(o, 'neutral', 0); return; }
  face(o, has(SHUT, x[0]) ? SHUT[x[0]] : x[0], x[1]);
}
// faces held by a pose (read, never written: one array each)
const HUMMING_09 = Object.freeze(['humming', 0.9]);
const HUMMING_07 = Object.freeze(['humming', 0.7]);

// ------------------------------------------------------------------------------------------------- helpers
// (exported for the pose modules: every new kind's case is written with these, as CLIENT 5.1 and 5.3 have them)

// the eyes held on a point ([x, y] in -1..1) / the face a pose holds ([name, k]): in arrays kept on the carriage object
export function gaze(o, x, y) { const g = o._gz || (o._gz = [0, 0]); g[0] = x; g[1] = y; o.gaze = g; return g; }
export function face(o, name, k) { const e = o._ex || (o._ex = ['neutral', 0]); e[0] = name; e[1] = k; o.expr = e; return e; }
// standing, legs straight and together
export function stand(p) {
  p.hipLX = 0; p.hipRX = 0; p.knL = -0.03; p.knR = -0.03; p.anL = 0; p.anR = 0; p.hipLZ = -0.03; p.hipRZ = 0.03;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
}
// seated on a stool or a chair (the model's origin is the seat)
export function seat(p, B, o, px) {
  o.hipsY = px(0.04) + B.legD * 0.3;
  p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -1.45; p.knR = -1.45; p.anL = 0; p.anR = 0; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
}
// seated on a seat `h` metres above her soles, where her place is the floor: the hips raised onto the seat, the shins a
// little forward of upright and the thighs solved for her own legs so that the soles rest on the floor (thighs from 1.21
// to 1.93 rad; legs too short for the seat let the feet hang a little, never sink into the floor)
export function seatLow(p, B, o, px, h) {
  o.hipsY = px(h + 0.04) + B.legD * 0.3;
  const sh = 0.12, T = B.thighLen, L = B.shinLen;
  const a = Math.acos(Math.max(-0.35, Math.min(0.35, (o.hipsY - L * Math.cos(sh)) / T)));
  const s2 = Math.acos(Math.max(-1, Math.min(1, (o.hipsY - T * Math.cos(a)) / L)));
  p.hipLX = a; p.hipRX = a; p.knL = s2 - a; p.knR = s2 - a; p.anL = 0; p.anR = 0; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
}
// arms hanging at the sides, a little out (a: how far)
export function arms(p, a, el = 0.06) {
  p.shLX = 0.03; p.shRX = 0.03; p.shLY = 0; p.shRY = 0; p.shLZ = -a; p.shRZ = a; p.elL = el; p.elR = el;
}
// her breath: the chest rises and falls; returns the wave (-1..1) for anything that follows it
export function breathe(p, t, ph, hz, amp) {
  const b = Math.sin(t * hz * TAU + ph);
  p.chestX = (p.chestX || 0) - amp * b; p.shLX = (p.shLX || 0) + amp * 0.3 * b; p.shRX = (p.shRX || 0) + amp * 0.3 * b;
  return b;
}
// how fast she breathes in a mode (Hz)
const BREATH_HZ = new Map([['panic', 0.45], ['terror', 0.5], ['struggle', 0.42], ['claustro', 0.45], ['plead', 0.33], ['doze', 0.17], ['dream', 0.16],
  ['limp', 0.18], ['faint', 0.18], ['calm', 0.2], ['haze', 0.2]]);
export function breathHz(m) { return BREATH_HZ.has(m) ? BREATH_HZ.get(m) : 0.25; }
// an imposed motion's envelope: up over `rise` s, held `hold` s, down over `fall` s (0 when it is not this kick)
export function kickEnv(h, name, rise, hold, fall) {
  if (!h || h.kick !== name || !(h.ka >= 0)) return 0;
  const a = h.ka;
  return a < rise ? a / rise : a < rise + hold ? 1 : Math.max(0, 1 - (a - rise - hold) / fall);
}
// a flinch at a sound or a light (the arc's jolt, a bell, a startle: audit E3 allows nothing more): the arms draw in and
// up a little, the elbows bend, the chest and the head draw back - never a sag, never the knees (k: the envelope 0..1)
export function flinch(p, k) {
  if (!(k > 0)) return;
  p.shLX = (p.shLX || 0) + 0.12 * k; p.shRX = (p.shRX || 0) + 0.12 * k; p.shLZ = (p.shLZ || 0) + 0.04 * k; p.shRZ = (p.shRZ || 0) - 0.04 * k;
  p.elL = (p.elL || 0) + 0.35 * k; p.elR = (p.elR || 0) + 0.35 * k; p.chestX = (p.chestX || 0) - 0.05 * k; p.headX = (p.headX || 0) - 0.2 * k;
}
// sitting on a floor, knees drawn up, arms round them (the origin is the floor)
export function floorSit(p, B, o, px) {
  o.hipsY = px(0.07); p.hipLX = 2.05; p.hipRX = 2.0; p.knL = -2.25; p.knR = -2.3; p.anL = 0.25; p.anR = 0.25; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.shLX = 1.15; p.shRX = 1.15; p.shLY = -0.5; p.shRY = 0.5; p.shLZ = 0.06; p.shRZ = -0.06; p.elL = 1.5; p.elR = 1.5;
  p.spineX = (p.spineX || 0) - 0.18; p.chestX = (p.chestX || 0) - 0.12; p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// lying on her back, arms at her sides, legs straight together (the berth's)
export function lieBack(p, o) {
  o.lie = 1; o.headLying = true; arms(p, 0.08, 0.05);
  p.hipLX = 0; p.hipRX = 0; p.hipLZ = -0.01; p.hipRZ = 0.01; p.knL = -0.03; p.knR = -0.03; p.anL = -0.25; p.anR = -0.25;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// reclined in a couch or a throne: seated (origin the seat), the figure leaned back by holdGroupMath (the pose's
// `recline` or hold.rc, about the hips); the upper legs `th` above level in the world, the lower legs `sh` below it
export function recline(p, B, o, px, a, th = 0.2, sh = 0.75) {
  seat(p, B, o, px); p.hipLX = p.hipRX = PI2 - a + th; p.knL = p.knR = -(th + sh); o.look = false;
}
// a natural stride in place from m.phase (person.js advances it by holdSpeed): amplitude A, knee lift `lift`
export function walkLegs(p, m, A, lift = 0.7) {
  const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
  p.hipLX = A * w; p.hipRX = -A * w; p.knL = -Math.max(0, -wc) * lift - 0.05; p.knR = -Math.max(0, wc) * lift - 0.05;
  p.anL = Math.max(0, w) * 0.15; p.anR = Math.max(0, -w) * 0.15; p.hipLZ = -0.02; p.hipRZ = 0.02;
  p.pelvisY = 0.04 * w; p.pelvisZ = 0; p.chestY = -0.04 * w; p.spineZ = 0; return w;
}
// forearms forward along the rests of a chair (upper arm a little forward, elbow bent to lay the forearm level)
export function restArms(p, fwd = 0.3, out = 0.1, el = 1.25) {
  p.shLX = fwd; p.shRX = fwd; p.shLY = 0; p.shRY = 0; p.shLZ = -out; p.shRZ = out; p.elL = el; p.elR = el;
}

// ------------------------------------------------------------------------------------------------- the registry
// registerPose(name, def): a hold kind's pose from its own module (plan 0.3). def:
//   pose(p, o, C)        writes the joint targets into p and the carriage into o, as a case of holdPose does; C (one
//                        object, refilled each call) holds m, s, hold, k, B, S, px, t, ph, md, sg, sa, slot, side, dt
//   head                 how much of the mode's head the pose allows (default 1)
//   recline              the figure leaned back this far about the seated hips (holdGroupMath; hold.rc wins)
//   lying                true, or (hold) -> bool: picked lying, and the only poses that may lie (G9)
//   curl                 true when the pose may turn the figure on its side (G9's group rule)
//   speed                walking in place: a number (hold.sp wins) or (hold, m) -> m/s or null
//   group(m, hold, out)  the figure's turn when it is not a recline: fills out {rx, rz, pivot, ox, oy, oz}
//   breath               false: the pose breathes on its own (otherwise holdPose adds breathe at breathHz(mode))
//   shut                 true: her face is never held open (as the echo's: shutFace, over what the pose or the server
//                        shows) - the crowd's figure of her never wears the open-mouthed face either (standins.js faceOf)
//   checks(T)            the pose's numeric checks for the people suite: [[ok, what], ...] (T: the suite's toolkit)
// Names are hold kinds (`hold.k`, [a-z_]+); a built-in kind or a name taken by another pose is refused (false).
// (Nothing made per call, CLIENT 0.2 #3: a pose is posed for a few of a frame's figures, too few for the optimiser to inline
// a helper it calls - and a number computed in the pose and passed to a helper, or a number a helper returns, is boxed
// then. Pass the helpers constants, or write the arithmetic out, as the built-in cases do.)
const REG = new Map();                                       // (a Map: looked up without making anything)
export const POSE_ERRORS = [];
export function registerPose(name, def) {
  const ok = typeof name === 'string' && /^[a-z_]+$/.test(name) && def && typeof def === 'object' && typeof def.pose === 'function'
    && !BUILTIN.includes(name) && (!REG.has(name) || REG.get(name) === def);
  if (!ok) { POSE_ERRORS.push('refused pose ' + String(name)); return false; }
  if (!REG.has(name)) HOLD_KINDS.push(name);
  REG.set(name, def);
  return true;
}
export function poseDef(name) { return typeof name === 'string' && REG.has(name) ? REG.get(name) : null; }
export function holdKinds() { return HOLD_KINDS.slice(); }
export function registeredPoses() { return [...REG.keys()]; }
// the context a registered pose is called with (one object, refilled: nothing is made per call)
// (its numbers made fractions first, so they are written in place)
const CTX = { m: null, s: null, hold: null, k: '', B: null, S: 0.5, px: null, t: 0.5, ph: 0.5, md: NEUTRAL, sg: 0.5, sa: 0.5, slot: 0, side: -1, dt: 0.5 };
// a pose's targets that are not numbers (undefined is fine: nobody set it), each checked by name (nothing boxed)
const bad = (v) => v !== undefined && !(typeof v === 'number' && v - v === 0);
function badP(p) {
  return bad(p.chestX) || bad(p.spineX) || bad(p.spineZ) || bad(p.chestY) || bad(p.chestZ) || bad(p.shLX) || bad(p.shLY) || bad(p.shLZ)
    || bad(p.shRX) || bad(p.shRY) || bad(p.shRZ) || bad(p.elL) || bad(p.elR) || bad(p.hipLX) || bad(p.hipRX) || bad(p.hipLZ) || bad(p.hipRZ)
    || bad(p.knL) || bad(p.knR) || bad(p.anL) || bad(p.anR) || bad(p.pelvisY) || bad(p.pelvisZ) || bad(p.headX) || bad(p.headY) || bad(p.headZ)
    || bad(p.neckX);
}
const P_KEYS = ['chestX', 'spineX', 'spineZ', 'chestY', 'chestZ', 'shLX', 'shLY', 'shLZ', 'shRX', 'shRY', 'shRZ', 'elL', 'elR', 'hipLX', 'hipRX',
  'hipLZ', 'hipRZ', 'knL', 'knR', 'anL', 'anR', 'pelvisY', 'pelvisZ', 'headX', 'headY', 'headZ', 'neckX'];

// a carriage object to pass as holdPose's `out` (made once by its user)
export function poseOut() {
  return { hipsY: 0, lean: 0, lie: 0, spin: 0, follow: false, look: true, headLying: false, lids: 1, noBlink: false, talk: 0, expr: null, gaze: null,
    _gz: [0, 0], _ex: ['neutral', 0] };
}
// metres to skin pixels for the model being posed: one function for every model (so every call of it is the same call -
// inlined, nothing boxed), its scale set as holdPose begins (valid during that call)
const PX_S = new Float64Array([0.055]);                    // (in a typed array: setting it makes nothing)
const PX = (v) => v / PX_S[0];

// The pose for hold kind k. Returns how the body is carried: {hipsY (skin px), lean, lie (1: lying down: the berth),
// spin (rad/s: turning on the spot), follow (the feet - or the knees - stay on the floor), look (false: a look target is
// ignored - the device holds the head), headLying (the head may turn while lying), lids (0..1), noBlink, talk (0..1),
// expr ([name, k] for the face, or null: the server's), gaze ([x, y] for the eyes, or null)} - in `out` when given,
// else in an object kept on the model (one each, reused every call).
export function holdPose(m, p, s, hold, dt, out) {
  const B = m.B, S = m.s || 0.055, px = PX;
  PX_S[0] = S;
  const k = typeof hold.k === 'string' ? hold.k : '';
  const md = pick(MODES, hold.m, NEUTRAL);
  const sg0 = hold.sg, sa0 = hold.sa;                        // (struggle and sag 0..1, junk 0: inline, nothing boxed)
  const sg = sg0 > 0 ? (sg0 < 1 ? sg0 : 1) : 0, sa = sa0 > 0 ? (sa0 < 1 ? sa0 : 1) : 0;
  const t = fin(m.t) ? m.t : 0;
  // each body a phase of its own (her seed's, when the model knows her appearance)
  const ph = fin(m.holdPh) ? m.holdPh
    : (m.holdPh = m.app && Number.isFinite(Number(m.app.seed)) ? holdPhase(m.app.seed) : (B.legLen * 13.7) % 6.283);
  const slot = hold.s | 0, side = slot % 2 ? 1 : -1;     // her place in a row: a neighbour to talk to, alternating
  const o = out || m._ho || (m._ho = poseOut());
  o.hipsY = B.legLen; o.lean = 0; o.lie = 0; o.spin = 0; o.follow = false; o.look = true; o.headLying = false;
  const ey = hold.ey;
  o.lids = fin(ey) ? (ey < 0 ? 0 : ey > 1 ? 1 : ey) : md.lids; o.noBlink = false; o.talk = md.talk || 0; o.expr = null; o.gaze = null;
  p.wrL = 0; p.wrR = 0;
  let def = null;
  switch (k) {
    case 'berth': {
      // lying supine in the pod, arms at the sides; a struggle in slow motion (the stasis thickens every move)
      o.lie = 1; o.headLying = true;
      arms(p, 0.07, 0.04);
      p.hipLX = 0; p.hipRX = 0; p.hipLZ = -0.01; p.hipRZ = 0.01; p.knL = -0.03; p.knR = -0.03; p.anL = -0.25; p.anR = -0.25;
      const pull = sg * 0.5, w = 0.5 + 0.5 * Math.sin(t * 1.1 + ph), w2 = 0.5 + 0.5 * Math.sin(t * 0.9 + ph + 2);
      p.shLZ -= pull * 0.12 * w; p.shRZ += pull * 0.12 * w2;
      p.elL += pull * 0.35 * w2; p.elR += pull * 0.35 * w;
      p.knL -= pull * 0.15 * (1 - w); p.knR -= pull * 0.15 * (1 - w2);
      break;
    }
    case 'frame': {
      // upright in the ribs of the frame: wrists clamped a little out from the sides, ankles in the floor cuffs; a struggle
      // tugs at the cuffs; sagging, the knees give and the head lolls
      stand(p); arms(p, 0.24, 0.08); p.hipLZ = -0.07; p.hipRZ = 0.07;
      const om = 2.4 + 3.5 * (md.thrash || 0);
      const wL = Math.sin(t * om + ph), wR = Math.sin(t * om * 1.13 + ph + 2.1), wK = Math.sin(t * om * 0.87 + ph + 4.0);
      p.shLZ += sg * 0.1 * Math.max(0, wL) - sa * 0.04; p.shRZ -= sg * 0.1 * Math.max(0, wR) - sa * 0.04;
      p.shLX += sg * 0.14 * wR; p.shRX += sg * 0.14 * wL;
      p.elL += sg * 0.55 * Math.max(0, wL); p.elR += sg * 0.55 * Math.max(0, wR);
      p.hipLX = sg * 0.1 * wK; p.hipRX = -sg * 0.1 * wK;
      p.knL -= sg * 0.18 * Math.max(0, wK) + sa * 0.32; p.knR -= sg * 0.18 * Math.max(0, -wK) + sa * 0.32;
      p.chestY = sg * 0.18 * wR; p.pelvisY = sg * 0.08 * wL;
      p.spineX -= sa * 0.08; p.chestX -= sa * 0.1;
      p.headX = (p.headX || 0) + sa * 0.3;
      p.headZ = (p.headZ || 0) + Math.sin(t * 0.6 + ph) * 0.2 * sa;
      o.follow = true;
      break;
    }
    case 'cocoon': {
      // sealed upright in resin, arms crossed over the chest: only the head moves
      stand(p); p.hipLZ = 0; p.hipRZ = 0;
      p.shLX = 0.42; p.shRX = 0.42; p.shLY = -1.25; p.shRY = 1.25; p.shLZ = 0; p.shRZ = 0; p.elL = 1.95; p.elR = 1.85;
      o.follow = true;
      break;
    }
    case 'loom': {
      // seated at the loom, forearms forward into the graft sleeves, the hands worked in turn - jerky, slowing and driven
      // on again, when she resists
      seat(p, B, o, px);
      const resist = hold.m === 'resist';
      p.shLX = 0.85; p.shRX = 0.85; p.shLY = 0; p.shRY = 0; p.shLZ = -0.07; p.shRZ = 0.07;
      const a = Math.sin(t * 4.2 + ph), b = Math.sin(t * 4.2 + ph + Math.PI);
      let amp = 0.16;
      if (resist) amp *= 0.35 + 0.65 * Math.max(0, Math.sin(t * 0.9 + ph));
      if (hold.m === 'slump' || hold.m === 'despair') amp *= 0.6;
      // (driven on against her will: a jerk instead of a swing - written out, not a helper: a case taken by a few of a
      // frame's figures is too rare for the optimiser to inline a helper into, and every number passed to one is boxed)
      const ja = resist ? Math.sign(a) * Math.pow(Math.abs(a), 0.3) : a, jb = resist ? Math.sign(b) * Math.pow(Math.abs(b), 0.3) : b;
      p.elL = 0.7 + amp * ja; p.elR = 0.7 + amp * jb;
      p.shLX += amp * 0.25 * jb; p.shRX += amp * 0.25 * ja;
      p.spineX -= 0.12; p.chestX -= 0.06;
      p.headX = (p.headX || 0) + 0.3;
      break;
    }
    case 'memory': {
      // seated, reclined in the bone chair, arms along the rests, the head held back under the halo, the eyes held open
      seat(p, B, o, px);
      p.spineX += 0.2; p.chestX += 0.07;
      p.shLX = 0.02; p.shRX = 0.02; p.shLY = 0; p.shRY = 0; p.shLZ = -0.2; p.shRZ = 0.2; p.elL = 1.2; p.elR = 1.2;
      const w = Math.sin(t * 3.4 + ph);
      p.elL += sg * 0.25 * Math.max(0, w); p.elR += sg * 0.25 * Math.max(0, -w);
      p.headX = -0.3; p.neckX = 0.12;
      o.look = false; o.lids = 1; o.noBlink = true;
      if (md.dart) { const g = o._gz || (o._gz = [0, 0]); g[0] = Math.sin(t * 3.1 + ph) * 0.8; g[1] = Math.sin(t * 2.3) * 0.4; o.gaze = g; }
      break;
    }
    case 'cradle': {
      // curled on her side in the chrysalis: hips and knees drawn up, arms round the knees, the head bowed to them
      // (holdGroup lays the figure on its side and sways it)
      p.hipLX = 2.0; p.hipRX = 1.9; p.knL = -2.3; p.knR = -2.35; p.anL = -0.3; p.anR = -0.3; p.hipLZ = 0; p.hipRZ = 0;
      p.shLX = 1.25; p.shRX = 1.25; p.shLY = -0.45; p.shRY = 0.45; p.shLZ = 0.1; p.shRZ = -0.1; p.elL = 1.45; p.elR = 1.45;
      p.spineX -= 0.3; p.chestX -= 0.3; p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
      p.headX = (p.headX || 0) + 0.55;
      o.hipsY = B.legLen * 0.45; o.look = false; o.headLying = true;
      break;
    }
    case 'organ': {
      // upright, her back fused to the plate: arms at the sides, the head tilted back, the mouth open on the hum; a fine
      // vibration through the chest while it sounds
      stand(p); arms(p, 0.06, 0.06); p.shLX = -0.1; p.shRX = -0.1;
      p.chestX += 0.08; p.spineX += 0.04;
      p.headX = -0.4; p.neckX = 0.18;
      const sound = hold.m !== 'faint' && hold.m !== 'limp' && hold.m !== 'resist' && hold.m !== 'break';
      if (sound) { o.expr = HUMMING_09; p.chestX += Math.sin(t * 38) * 0.006; }
      if (hold.m === 'resist' || hold.m === 'break') p.headY = Math.sin(t * 2.6 + ph) * 0.22;
      o.look = false; o.follow = true;
      break;
    }
    case 'wheel': {
      // walking in place on the rim (person.js gives the gait the step speed): a stiff marionette step - thighs snapping
      // between their ends, little knee lift, arms hanging - no hip sway, no twist; resisting, a stumble now and then
      const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
      const jerk = Math.sign(w) * Math.pow(Math.abs(w), 0.35);
      p.hipLX = 0.42 * jerk; p.hipRX = -0.42 * jerk;
      p.knL = -Math.max(0, -wc) * 0.55 - 0.05; p.knR = -Math.max(0, wc) * 0.55 - 0.05;
      p.anL = Math.max(0, w) * 0.15; p.anR = Math.max(0, -w) * 0.15; p.hipLZ = -0.02; p.hipRZ = 0.02;
      arms(p, 0.06, 0.1); p.shLX = -jerk * 0.12; p.shRX = jerk * 0.12;
      p.pelvisY = 0; p.pelvisZ = 0; p.chestY = 0; p.spineZ = 0;
      if (hold.m === 'resist' && Math.sin(t * 0.55 + ph) > 0.93) { p.knL -= 0.35; p.knR -= 0.35; p.headX = (p.headX || 0) + 0.25; }
      p.headX = (p.headX || 0) + 0.08;
      o.follow = true; o.lean = 0.02;
      break;
    }
    case 'maw': {
      // standing rigid under the jaw of ribs, arms held a little out, trembling
      stand(p); arms(p, 0.38, 0.05); p.hipLZ = -0.06; p.hipRZ = 0.06;
      const q = Math.sin(t * 57) * 0.03;
      p.elL += q; p.elR -= q; p.chestX += q * 0.4; p.shLZ += q * 0.4; p.shRZ += q * 0.4;
      o.follow = true;
      break;
    }
    case 'echo': {
      // seated upright on the low bone bench under the bell: the feet flat on the floor, the knees together, the hands
      // in her lap, the head about level (the resonator plate resting at the side of her jaw: devices.js). Fighting the
      // bell her hands clench in her lap in turn; worn out she slumps a little forward. Her mouth moves only when she
      // speaks - the mode's talk (made to speak, pleading, calling) - and her face is never held open (shutFace)
      seatLow(p, B, o, px, ECHO_SEAT);
      p.shLX = 0.42; p.shRX = 0.42; p.shLY = -0.3; p.shRY = 0.3; p.shLZ = -0.06; p.shRZ = 0.06; p.elL = 0.78; p.elR = 0.78;
      const w = Math.sin(t * 2.3 + ph);
      p.elL += sg * 0.2 * Math.max(0, w); p.elR += sg * 0.2 * Math.max(0, -w);
      p.shLX += sg * 0.05 * w; p.shRX -= sg * 0.05 * w;
      p.spineX -= sa * 0.1; p.chestX -= sa * 0.08;
      p.headX = (p.headX || 0) + sa * 0.15;
      o.look = false;
      shutFace(o, s && s.expr);
      break;
    }
    case 'beam': {
      // floating up the beam, limp - or flailing when awake and struggling - turning slowly
      const f = sg, w1 = Math.sin(t * 3.1 + ph), w2 = Math.sin(t * 2.6 + ph + 1), w3 = Math.sin(t * 2.2 + ph + 2.4);
      p.shLZ = -(0.35 + f * 0.5 * (0.5 + 0.5 * w1)); p.shRZ = 0.35 + f * 0.5 * (0.5 + 0.5 * w2);
      p.shLX = 0.1 + f * 0.6 * w2; p.shRX = 0.1 + f * 0.6 * w1; p.shLY = 0; p.shRY = 0;
      p.elL = 0.3 + f * 0.6 * Math.max(0, w3); p.elR = 0.3 + f * 0.6 * Math.max(0, -w3);
      p.hipLX = 0.15 + f * 0.4 * w3; p.hipRX = 0.05 - f * 0.4 * w3; p.hipLZ = -0.06; p.hipRZ = 0.06;
      p.knL = -0.35 - f * 0.5 * Math.max(0, w1); p.knR = -0.25 - f * 0.5 * Math.max(0, -w1); p.anL = -0.4; p.anR = -0.4;
      p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0;
      p.headX = (p.headX || 0) + 0.5 * (1 - f);
      o.spin = 0.35;
      break;
    }
    case 'sling': {
      // floating limp behind the holder in a pale grav-field, a little reclined (holdGroup), the head fallen back
      p.shLZ = -0.16; p.shRZ = 0.16; p.shLX = 0.15; p.shRX = 0.12; p.shLY = 0; p.shRY = 0; p.elL = 0.28; p.elR = 0.22;
      p.hipLX = 0.25; p.hipRX = 0.18; p.knL = -0.45; p.knR = -0.35; p.anL = -0.3; p.anR = -0.3; p.hipLZ = -0.02; p.hipRZ = 0.02;
      p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0;
      p.headX = (p.headX || 0) - 0.3;
      p.headZ = (p.headZ || 0) + Math.sin(t * 0.5 + ph) * 0.1;
      break;
    }
    default: {
      def = REG.has(k) ? REG.get(k) : null;
      if (def) {
        // a kind's own pose (pose_<key>.js): called with the context it needs, then its breath; a pose that throws or
        // writes a value that is not a number leaves her standing still (never a broken figure)
        const C = CTX;
        C.m = m; C.s = s; C.hold = hold; C.k = k; C.B = B; C.S = S; C.px = px; C.t = t; C.ph = ph; C.md = md; C.sg = sg; C.sa = sa;
        C.slot = slot; C.side = side; C.dt = dt > 0 ? dt : m.dt > 0 ? m.dt : 0;
        let broken = false;
        try {
          def.pose(p, o, C);
          if (def.breath !== false) {                          // (her breath, at her mode's pace: breathe(), written out)
            const bh = BREATH_HZ.has(hold.m) ? BREATH_HZ.get(hold.m) : 0.25, bw = Math.sin(t * bh * TAU + ph);
            p.chestX = (p.chestX || 0) - 0.02 * bw; p.shLX = (p.shLX || 0) + 0.006 * bw; p.shRX = (p.shRX || 0) + 0.006 * bw;
          }
          broken = badP(p) || !fin(o.hipsY) || !fin(o.lean) || !fin(o.spin);
        } catch (e) { broken = true; if (POSE_ERRORS.length < 40) POSE_ERRORS.push(k + ': ' + (e && e.message)); }
        if (broken) {
          // nothing of the broken pose is kept - not even the finite values it wrote before it failed (a lean, a bowed or
          // turned head): every joint it could write back to neutral, then the plain standing pose, the carriage and the
          // face reset; the mode's head at the plain factor (not the pose's), and its turn off while it stays broken
          for (let i = 0; i < P_KEYS.length; i++) p[P_KEYS[i]] = 0;
          p.wrL = 0; p.wrR = 0;
          stand(p); arms(p, 0.08, 0.1); o.hipsY = B.legLen; o.lean = 0; o.lie = 0; o.spin = 0; o.follow = true;
          o.look = true; o.headLying = false; o.expr = null; o.gaze = null; o.talk = md.talk || 0; o.noBlink = false;
          o.lids = fin(ey) ? (ey < 0 ? 0 : ey > 1 ? 1 : ey) : md.lids;
          m.poseBroken = k;
          def = null;
        } else m.poseBroken = null;
      } else {
        // a kind this browser does not know yet: standing still, arms at the sides
        stand(p); arms(p, 0.08, 0.1); o.follow = true;
      }
    }
  }
  // the mode: the head, a fine tremble
  const hk = def ? (fin(def.head) ? clamp(def.head, 0, 1) : 1) : HEAD.has(k) ? HEAD.get(k) : 1;
  if (md.hx) p.headX = (p.headX || 0) + md.hx * hk;
  if (md.tilt) p.headZ = (p.headZ || 0) + md.tilt * hk;
  const sw = md.thrash ? 0.35 + 0.65 * sg : 1;
  if (md.yaw) p.headY = (p.headY || 0) + Math.sin(t * (md.w || 1) + ph) * md.yaw * sw * hk;
  if (md.roll) p.headZ = (p.headZ || 0) + Math.sin(t * (md.w || 1) * 0.7 + ph + 1) * md.roll * hk;
  if (md.tremble && k !== 'berth') {
    const q = Math.sin(t * 57 + ph) * 0.02 * md.tremble;
    p.chestX = (p.chestX || 0) + q * 0.5; p.elL = (p.elL || 0) + q; p.elR = (p.elR || 0) - q;
  }
  if (md.hum && !o.expr && k !== 'berth') o.expr = HUMMING_07;
  if (def && def.shut) shutFace(o, o.expr || (s && s.expr));                // (what the pose shows, else what she feels)
  return o;
}

// The whole figure's turn for a hold (CLIENT 5.4): into out {rx, rz, pivot, ox, oy, oz} - on its side in the cradle,
// reclined in the sling, leaned back about the seated hips for a reclining pose (its `recline`, or hold.rc from the
// device, which wins), or the pose's own `group` (a raised head, a step toward a grille); zeros for every other hold.
export function holdGroupMath(m, hold, out) {
  const g = out || {};
  g.rx = 0; g.rz = 0; g.pivot = 0; g.ox = 0; g.oy = 0; g.oz = 0;
  if (!hold || typeof hold !== 'object') return g;
  const k = hold.k, t = fin(m.t) ? m.t : 0, s = m.s || 0.055;
  if (k === 'cradle') {
    g.rz = 1.45 + Math.sin(t * 0.45) * 0.05; g.rx = Math.sin(t * 0.3 + 1) * 0.04;
    g.pivot = (m.B ? m.B.legLen * 0.45 : 6) * s;
  } else if (k === 'sling') {
    g.rx = 0.42 + Math.sin(t * 0.7) * 0.03;
    g.pivot = m.dims ? m.dims.legLen : 0.9;
  } else {
    const def = REG.has(k) && !(m && m.poseBroken === k) ? REG.get(k) : null;   // (a pose that broke is drawn standing: no turn)
    if (def && typeof def.group === 'function') {
      try { def.group(m, hold, g); } catch (e) { g.rx = 0; g.rz = 0; g.pivot = 0; g.ox = 0; g.oy = 0; g.oz = 0; }
    } else if (def && fin(def.recline)) {
      g.rx = fin(hold.rc) ? clamp(hold.rc, 0, 0.65) : def.recline;
      g.pivot = 0.04 + (m.B ? m.B.legD * 0.3 : 1.2) * s;            // the seated hips' height over the seat
    }
    if (!fin(g.rx)) g.rx = 0;                                // (each value checked by name: nothing boxed)
    if (!fin(g.rz)) g.rz = 0;
    if (!fin(g.pivot)) g.pivot = 0;
    if (!fin(g.ox)) g.ox = 0;
    if (!fin(g.oy)) g.oy = 0;
    if (!fin(g.oz)) g.oz = 0;
  }
  return g;
}

// The turn eased in (a body moved into a device does not snap): m.holdTurn keeps where the figure is now, and the place
// that keeps the pivot still (P - R P, R = Rx Rz: the Euler XYZ order turns a point by z first) plus the pose's offset.
// Fills and returns m.holdTurn {rx, rz, x, y, z}. The crowd's figures (standins.js) and holdGroup share it.
// (made with fractions, then zeroed: its fields hold doubles from the start, so a frame's turn is written in place)
function turnObj() {
  const T = { rx: 0.5, rz: 0.5, ox: 0.5, oy: 0.5, oz: 0.5, x: 0.5, y: 0.5, z: 0.5 };
  T.rx = 0; T.rz = 0; T.ox = 0; T.oy = 0; T.oz = 0; T.x = 0; T.y = 0; T.z = 0;
  return T;
}
export function holdTurn(m, hold, dt) {
  const T = m.holdTurn || (m.holdTurn = turnObj());
  const G = holdGroupMath(m, hold, m._hg || (m._hg = { rx: 0, rz: 0, pivot: 0, ox: 0, oy: 0, oz: 0 }));
  const d = dt > 0 ? dt : m.dt > 0 ? m.dt : 0;             // (a caller that keeps its step on the model passes 0: nothing boxed)
  const e = 1 - Math.exp(-Math.min(0.5, d) * 4);
  T.rx += (G.rx - T.rx) * e; T.rz += (G.rz - T.rz) * e;
  T.ox += (G.ox - T.ox) * e; T.oy += (G.oy - T.oy) * e; T.oz += (G.oz - T.oz) * e;
  const pv = G.pivot;
  T.x = pv * Math.sin(T.rz) + T.ox;
  T.y = pv - pv * Math.cos(T.rz) * Math.cos(T.rx) + T.oy;
  T.z = -pv * Math.cos(T.rz) * Math.sin(T.rx) + T.oz;
  return T;
}

// The whole figure turned where a pose needs it (entities.js calls this every frame while the hold lasts, with dt, and
// once with hold null when it ends): everything back to exact zeros then.
export function holdGroup(m, hold, dt) {
  const g = m.group;
  if (!g) return;
  if (!hold) { g.rotation.set(0, 0, 0); g.position.set(0, 0, 0); m.holdTurn = null; return; }
  const T = holdTurn(m, hold, dt);
  g.rotation.set(T.rx, 0, T.rz);
  g.position.set(T.x, T.y, T.z);
}

// the step speed of a pose that walks in place (m/s of the walk cycle), or null: nothing else held walks (a body moved
// along by a beam, a sling or a conveyor must not walk on air). The wheel's, and each registered pose's `speed`.
// holdSpeedTo writes it into out[0] and says whether she walks (a caller in a frame's hot path gets no number back:
// nothing boxed); holdSpeed returns it.
// (every check written out - no helper called with a number: a walker is a few of a frame's figures, too few for the
// optimiser to inline a helper into these branches, and a number passed to one is boxed: CLIENT 0.2 #3)
export function holdSpeedTo(hold, m, out) {
  if (!hold || typeof hold !== 'object') return false;
  if (hold.k === 'wheel') {
    out[0] = 1.1;
    const v = hold.sp;
    if (typeof v === 'number' && v - v === 0) out[0] = v < 0 ? 0 : v > 3 ? 3 : v;
    return true;
  }
  const def = REG.has(hold.k) ? REG.get(hold.k) : null;
  if (!def || def.speed === undefined || def.speed === null) return false;
  let v = null;
  if (typeof def.speed === 'function') { try { v = def.speed(hold, m); } catch (e) { v = null; } }
  else {
    const sp = hold.sp;
    if (typeof sp === 'number' && sp - sp === 0) { out[0] = sp < 0 ? 0 : sp > 3 ? 3 : sp; return true; }
    v = def.speed;
  }
  if (!(typeof v === 'number' && v - v === 0)) return false;
  out[0] = v < 0 ? 0 : v > 3 ? 3 : v;
  return true;
}
const SPEED = new Float64Array(1);
export function holdSpeed(hold, m = OF) { return holdSpeedTo(hold, m, SPEED) ? SPEED[0] : null; }
let OF = null;                                       // the person whose update runs: person.js names her first, then asks holdOf and holdSpeed
export function poseOf(m) { OF = m; }

// held lying down: the berth and the cradle, and every registered pose that says so (by its mode, for some)
export function holdLying(hold) {
  if (!hold || typeof hold !== 'object' || typeof hold.k !== 'string') return false;
  if (has(LYING, hold.k)) return true;
  const def = REG.has(hold.k) ? REG.get(hold.k) : null;
  if (!def || !def.lying) return false;
  if (typeof def.lying !== 'function') return true;
  try { return !!def.lying(hold); } catch (e) { return false; }
}

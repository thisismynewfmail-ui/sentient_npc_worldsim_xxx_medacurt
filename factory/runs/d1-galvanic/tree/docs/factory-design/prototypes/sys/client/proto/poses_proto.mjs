// The poses of a captive held by the Hollow (docs/hollow.md "hold.k kinds and poses"), for person.js: the snapshot's pose
// is 'hold' and hold = {k: kind, m: mode, sg: struggle 0..1, sa: sag 0..1, ey: lids 0..1, at, f, s, sp}.
//
// Every pose is fixed and neutral - supine with the arms at the sides (berth), upright with the wrists a little out from
// the sides (frame, organ, maw), arms crossed (cocoon), seated (loom, memory), curled on the side (cradle), kneeling
// (echo), walking in place (wheel), floating (beam, sling) - and the person's own state moves it: a struggle against the
// restraint (sg), sagging as strength goes (sa), the mode's head, eyes and mouth (m: an unknown mode is neutral, an
// unknown kind stands still). holdPose writes absolute joint targets into p, as display_pose.js does (person.js smooths
// them), and says how the body is carried; holdGroup turns the whole figure where a pose needs it (on its side in the
// cradle, reclined in the sling) from entities.js, like the Display Stand's tilt, and puts it back when the hold ends.
//
// Sign conventions (person.js; the model faces -z): shLZ < 0 / shRZ > 0 spread the arms out, shLX / shRX > 0 swing them
// forward, shLY < 0 / shRY > 0 turn them in across the body, el > 0 bends the elbows, hipLX / hipRX > 0 swing the thighs
// forward, kn < 0 bends the knees, an < 0 points the toes, spineX / chestX > 0 tilt the torso back (< 0 forward),
// headX > 0 bows the head, neckX > 0 tips it back past the look-at limit.
//
// No imports: the Node tests run it as it is.

const c01 = (v) => (Number.isFinite(v) ? Math.max(0, Math.min(1, v)) : 0);
const has = (t, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(t, k);
const pick = (t, k, d) => (has(t, k) ? t[k] : d);

export const HOLD_KINDS = ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'wheel', 'maw', 'echo', 'beam', 'sling'];
// held lying down (picked as a low, wide shape on the ground: entities.js pick)
const LYING = { berth: 1, cradle: 1 };
export function holdLying(hold) { return !!(hold && has(LYING, hold.k)); }
export function holdOf(s) { return s && !s.dead && s.hold && typeof s.hold === 'object' && typeof s.hold.k === 'string' ? s.hold : null; }

// The mode's head, eyes and mouth: hx bows (+) or lifts (-) the head, yaw / roll the amplitude of a turn and a lolling
// tilt at rate w (rad/s), tilt a held tilt, thrash: the turn grows with the struggle; lids the eyes when the server sends
// none; talk the mouth moving (1 talking, 0.5 murmuring); hum: the mouth held open; tremble a fine shake.
export const MODES = {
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
const NEUTRAL = { lids: 1 };

// how much of the mode's head a pose allows (the halo holds the head back on the memory loom, the plate on the organ)
const HEAD = { memory: 0.25, organ: 0.35, berth: 0.6, cradle: 0.4, sling: 0.6 };

// standing, legs straight and together
function stand(p) {
  p.hipLX = 0; p.hipRX = 0; p.knL = -0.03; p.knR = -0.03; p.anL = 0; p.anR = 0; p.hipLZ = -0.03; p.hipRZ = 0.03;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
}
// seated on a stool or a chair (the model's origin is the seat)
function seat(p, B, o, px) {
  o.hipsY = px(0.04) + B.legD * 0.3;
  p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -1.45; p.knR = -1.45; p.anL = 0; p.anR = 0; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
}
// arms hanging at the sides, a little out (a: how far)
function arms(p, a, el = 0.06) {
  p.shLX = 0.03; p.shRX = 0.03; p.shLY = 0; p.shRY = 0; p.shLZ = -a; p.shRZ = a; p.elL = el; p.elR = el;
}

const TAU = Math.PI * 2, PI2 = Math.PI / 2;
// her breath: the chest rises and falls; returns the wave (-1..1) for anything that follows it
function breathe(p, t, ph, hz, amp) { const b = Math.sin(t * hz * TAU + ph); p.chestX = (p.chestX || 0) - amp * b; p.shLX += amp * 0.3 * b; p.shRX += amp * 0.3 * b; return b; }
// how fast she breathes in a mode (Hz)
function breathHz(m) { return ({ panic: 0.45, terror: 0.5, struggle: 0.42, claustro: 0.45, plead: 0.33, doze: 0.17, dream: 0.16, limp: 0.18, faint: 0.18, calm: 0.2, haze: 0.2 })[m] || 0.25; }
// an imposed motion's envelope: up over `rise` s, held `hold` s, down over `fall` s (0 when not this kick)
function kickEnv(h, name, rise, hold, fall) { if (h.kick !== name || !(h.ka >= 0)) return 0; const a = h.ka; return a < rise ? a / rise : a < rise + hold ? 1 : Math.max(0, 1 - (a - rise - hold) / fall); }
// sitting on a floor, knees drawn up, arms round them (the origin is the floor)
function floorSit(p, B, o, px) {
  o.hipsY = px(0.07); p.hipLX = 2.05; p.hipRX = 2.0; p.knL = -2.25; p.knR = -2.3; p.anL = 0.25; p.anR = 0.25; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.shLX = 1.15; p.shRX = 1.15; p.shLY = -0.5; p.shRY = 0.5; p.shLZ = 0.06; p.shRZ = -0.06; p.elL = 1.5; p.elR = 1.5;
  p.spineX -= 0.18; p.chestX -= 0.12; p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// lying on her back, arms at her sides, legs straight together (the berth's)
function lieBack(p, o) {
  o.lie = 1; o.headLying = true; arms(p, 0.08, 0.05);
  p.hipLX = 0; p.hipRX = 0; p.hipLZ = -0.01; p.hipRZ = 0.01; p.knL = -0.03; p.knR = -0.03; p.anL = -0.25; p.anR = -0.25;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// reclined in a couch or a throne: seated (origin the seat), the figure leaned back by holdGroupMath (RECLINE[k] or hold.rc
// about the hips); the thighs `th` above level in the world, the shins `sh` below it
function recline(p, B, o, px, a, th = 0.2, sh = 0.75) { seat(p, B, o, px); p.hipLX = p.hipRX = PI2 - a + th; p.knL = p.knR = -(th + sh); o.look = false; }
// a natural stride in place from m.phase (person.js advances it by holdSpeed): amplitude A, knee lift `lift`
function walkLegs(p, m, A, lift = 0.7) {
  const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
  p.hipLX = A * w; p.hipRX = -A * w; p.knL = -Math.max(0, -wc) * lift - 0.05; p.knR = -Math.max(0, wc) * lift - 0.05;
  p.anL = Math.max(0, w) * 0.15; p.anR = Math.max(0, -w) * 0.15; p.hipLZ = -0.02; p.hipRZ = 0.02;
  p.pelvisY = 0.04 * w; p.pelvisZ = 0; p.chestY = -0.04 * w; p.spineZ = 0; return w;
}
// forearms forward along the rests of a chair (upper arm a little forward, elbow bent to lay the forearm level)
function restArms(p, fwd = 0.3, out = 0.1, el = 1.25) { p.shLX = fwd; p.shRX = fwd; p.shLY = 0; p.shRY = 0; p.shLZ = -out; p.shRZ = out; p.elL = el; p.elR = el; }

const LIE_SHELF = { doze: 1, limp: 1, faint: 1, dream: 1, haze: 1, drift: 1, despair: 1 };
const GRILLE_SHELF = { talk: 1, plead: 1, call: 1, defiant: 1, struggle: 1, panic: 1, terror: 1, watch: 1 };

// The pose for hold kind k. Returns how the body is carried: {hipsY (skin px), lean, lie (1: lying down: the berth),
// spin (rad/s: turning on the spot), follow (the feet - or the knees - stay on the floor), look (false: a look target is
// ignored - the device holds the head), headLying (the head may turn while lying), lids (0..1), noBlink, talk (0..1),
// expr ([name, k] for the face, or null: the server's), gaze ([x, y] for the eyes, or null)}.
export function holdPose(m, p, s, hold, dt) {
  const B = m.B, S = m.s || 0.055, px = (v) => v / S;
  const k = typeof hold.k === 'string' ? hold.k : '';
  const md = pick(MODES, hold.m, NEUTRAL);
  const sg = c01(hold.sg), sa = c01(hold.sa);
  const t = Number.isFinite(m.t) ? m.t : 0;
  const ph = (m.holdPh ??= (B.legLen * 13.7) % 6.283);       // each body a phase of its own
  const slot = hold.s | 0, side = slot % 2 ? 1 : -1;
  const o = { hipsY: B.legLen, lean: 0, lie: 0, spin: 0, follow: false, look: true, headLying: false,
    lids: Number.isFinite(hold.ey) ? c01(hold.ey) : (md.lids ?? 1), noBlink: false, talk: md.talk || 0, expr: null, gaze: null };
  p.wrL = 0; p.wrR = 0;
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
      const jerk = (w) => (resist ? Math.sign(w) * Math.pow(Math.abs(w), 0.3) : w);
      let amp = 0.16;
      if (resist) amp *= 0.35 + 0.65 * Math.max(0, Math.sin(t * 0.9 + ph));
      if (hold.m === 'slump' || hold.m === 'despair') amp *= 0.6;
      p.elL = 0.7 + amp * jerk(a); p.elR = 0.7 + amp * jerk(b);
      p.shLX += amp * 0.25 * jerk(b); p.shRX += amp * 0.25 * jerk(a);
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
      if (md.dart) o.gaze = [Math.sin(t * 3.1 + ph) * 0.8, Math.sin(t * 2.3) * 0.4];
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
      if (sound) { o.expr = ['humming', 0.9]; p.chestX += Math.sin(t * 38) * 0.006; }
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
      // kneeling under the bell, hands on the thighs, the head raised; the mouth open when it makes her speak
      p.hipLX = 0.05; p.hipRX = 0.05; p.knL = -1.62; p.knR = -1.62; p.anL = 0.6; p.anR = 0.6; p.hipLZ = -0.03; p.hipRZ = 0.03;
      p.shLX = 0.35; p.shRX = 0.35; p.shLY = 0; p.shRY = 0; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.45; p.elR = 0.45;
      p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.spineX += 0.02;
      p.headX = (p.headX || 0) - 0.3;
      if (hold.m === 'speak') { o.talk = 1; o.expr = ['surprised', 0.7]; }
      o.follow = true;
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
    case 'carousel': {   // standing on the weighing plate, her back to the cradle-plate, wrists in loose cuffs at her sides
      stand(p); arms(p, 0.16, 0.1); p.spineX += 0.03;
      const st = hold.st | 0;                                          // the station she is at (hx.st)
      if (st === 2) { const b = Math.sin(t * 0.3 * TAU + ph); p.chestX -= 0.05 * b; p.shLZ -= 0.02 * b; p.shRZ += 0.02 * b; }   // the breath horn
      if (st === 3) o.gaze = [0.7 * Math.sin(t * Math.PI), 0.05];      // the pendulum (0.5 Hz)
      if (st === 4) p.headY = (p.headY || 0) + 0.45;                   // the lantern pane at her left
      const kk = kickEnv(hold, 'start', 0.08, 0.15, 1.2);              // the startle bell behind her
      if (kk) { p.shLX += 0.3 * kk; p.shRX += 0.3 * kk; p.elL += 0.7 * kk; p.elR += 0.7 * kk; p.chestX -= 0.06 * kk; p.headX = (p.headX || 0) - 0.12 * kk; p.headY = (p.headY || 0) + 0.4 * kk; }
      if (md.talk) p.headY = (p.headY || 0) - 0.35;                    // whispering to the next cradle (on her right)
      o.look = false; o.follow = true; break;
    }
    case 'shelfward': {  // free in her niche: four sub-poses by mode (holdGroupMath moves her to the grille or lays her down)
      const m = hold.m;
      if (LIE_SHELF[m]) { lieBack(p, o); if (m === 'despair') { p.hipLX = 1.6; p.hipRX = 1.5; p.knL = -2.0; p.knR = -2.05; p.shLX = 1.0; p.shRX = 1.0; p.elL = 1.5; p.elR = 1.5; } }   // flat, or curled on her side
      else if (GRILLE_SHELF[m] && (m !== 'watch' || ph < 0.3 * TAU)) {  // standing at the grille, hands on the bars (3 in 10 watchers)
        stand(p); p.shLX = 1.35; p.shRX = 1.35; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.9; p.elR = 0.9;
        if (m === 'call' || m === 'struggle') p.elR += 0.35 * Math.max(0, Math.sin(t * 1.6 * TAU + ph));   // knocking (<= 2 Hz)
        if (m === 'talk') { p.shRZ = 0.55; p.shRX = 0.6; p.elR = 0.2; p.headY = (p.headY || 0) - 0.4; }   // a hand through the bars toward the next niche
        o.follow = true;
      } else floorSit(p, B, o, px);                                     // sitting, hugging her knees (the default)
      break;
    }
    case 'lavage': {     // walking on the moving floor (holdSpeed: the floor's pace), a loop at the right wrist to the rail
      walkLegs(p, m, 0.2, 0.55); arms(p, 0.07, 0.12); p.shRX = 0.22; p.shRZ = 0.14; p.elR = 0.25;
      const u = Number.isFinite(hold.u) ? hold.u : 0.5;                 // where she is along the colonnade (0 entry .. 1 exit)
      const vap = u > 0.06 && u < 0.62 ? Math.min(1, (u - 0.06) / 0.04, (0.62 - u) / 0.04) : 0;   // under the vapour arches
      p.shLX += 1.45 * vap; p.shLY -= 0.6 * vap; p.elL += 2.0 * vap;     // a forearm across her brow
      p.headX = (p.headX || 0) + 0.2 * vap - 0.1 * (u > 0.62 ? 1 : 0); // head bowed into the vapour, lifted in the warm air
      o.follow = true; o.lean = 0.03; break;
    }
    case 'drover': {     // walking the ring (holdSpeed: the boom's pace), the cuffed right wrist lifted toward the cord
      if (hold.sat) {                                                   // eased down: sitting on the track, legs out together
        o.hipsY = px(0.08); p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -0.15; p.knR = -0.15; p.anL = 0; p.anR = 0; p.hipLZ = -0.02; p.hipRZ = 0.02;
        p.shLX = 0.45; p.shRX = 0.45; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.9; p.elR = 0.9; p.spineX -= 0.05; break;
      }
      const sup = !!hold.sup;                                           // at the supported arm: forearms on the padded bar
      walkLegs(p, m, sup ? 0.24 : 0.38);
      if (sup) { p.shLX = 1.05; p.shRX = 1.05; p.shLY = -0.15; p.shRY = 0.15; p.shLZ = -0.05; p.shRZ = 0.05; p.elL = 1.45; p.elR = 1.45; o.lean = 0.08; }
      else { arms(p, 0.08, 0.15); p.shRX = 0.35; p.shRZ = 0.2; p.elR = 0.3; p.shLX = -0.12 * Math.sin(m.phase || 0); o.lean = 0.03; }
      if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
      if (hold.m === 'watch' && Math.sin(t * 0.3 + ph) > 0.6) { p.headX = (p.headX || 0) - 0.3; p.headY = (p.headY || 0) - 0.3; }   // up at the light
      const kk = kickEnv(hold, 'tug', 0.1, 0.1, 0.6); if (kk) { p.shRZ += 0.25 * kk; p.shRX += 0.2 * kk; p.chestZ = (p.chestZ || 0) - 0.06 * kk; }
      o.follow = true; break;
    }
    case 'consoler': {   // on the bench beside the effigy (at her left); its hand over her left hand
      seat(p, B, o, px); p.shLX = 0.3; p.shLZ = -0.1; p.elL = 1.25; p.shRX = 0.35; p.shRY = 0.3; p.shRZ = 0.05; p.elR = 1.3;
      const m = hold.m;
      if (m === 'sag' || m === 'despair') { p.chestX -= 0.12; p.spineX -= 0.05; p.headX = (p.headX || 0) + 0.3; }
      else if (m === 'calm' || m === 'doze' || m === 'listen') { p.chestZ = (p.chestZ || 0) + 0.12; p.headZ = (p.headZ || 0) + 0.25; }   // leaning on it
      else if (m === 'struggle' || m === 'resist' || m === 'defiant') { p.chestY = (p.chestY || 0) - 0.35; p.headY = (p.headY || 0) - 0.6; p.shLX = 0.1; p.elL = 0.4; }   // turned away
      o.look = false; break;
    }
    case 'mimic': case 'lexicon': case 'murmur': {   // seated upright, wrists cuffed on the rests (murmur: in the speaking cowl)
      seat(p, B, o, px); restArms(p); p.spineX += 0.04;
      if (k === 'lexicon') { p.headX = (p.headX || 0) + 0.12; p.chestX -= 0.06; o.gaze = [0, -0.4]; o.talk = hold.m === 'silence' ? 0 : Math.max(o.talk, 0.6); }
      if (k === 'murmur') { p.headX = (p.headX || 0) + 0.1; p.chestX -= 0.05; o.talk = hold.m === 'silence' ? 0 : Math.max(o.talk, hold.m === 'speak' || hold.m === 'talk' ? 1 : 0.4); }
      if (k === 'mimic') {                                              // her face is the work: talked with, expressions shift
        o.look = false;
        if (hold.m === 'silence' || hold.m === 'defiant') { o.expr = ['neutral', 1]; o.talk = 0; }                    // a blank face
        else if (hold.m === 'resist') o.expr = [Math.sin(t * 0.7 + ph) > 0 ? 'surprised' : 'bored', 0.8];         // deliberately wrong
        else { const E = ['uneasy', 'worried', 'neutral', 'sad', 'curious']; o.expr = [E[Math.floor((t * 0.22 + ph) % E.length)], 0.5]; o.talk = 0.5; }
      }
      break;
    }
    case 'ignition': {   // on the pedestal, both hands resting on the waist-high globe in front
      stand(p); p.shLX = 0.62; p.shRX = 0.62; p.shLY = -0.12; p.shRY = 0.12; p.shLZ = -0.14; p.shRZ = 0.14; p.elL = 0.35; p.elR = 0.35;
      const kk = kickEnv(hold, 'jolt', 0.06, 0.12, 0.5), s2 = kickEnv(hold, 'jolt', 0.6, 0.4, 1.4);   // the arc: a start, then a sag
      p.shLX += 0.12 * kk; p.shRX += 0.12 * kk; p.elL += 0.35 * kk; p.elR += 0.35 * kk; p.chestX -= 0.06 * kk; p.headX = (p.headX || 0) - 0.2 * kk;
      p.knL -= 0.12 * s2; p.knR -= 0.12 * s2; p.headX = (p.headX || 0) + 0.2 * s2;
      o.follow = true; o.lean = 0.06; break;
    }
    case 'lung': {       // deep in the throne, the mask over nose and mouth, breathing with the lung
      recline(p, B, o, px, 0.45, 0.25, 0.9); restArms(p, 0.25, 0.1, 1.1); p.headX = (p.headX || 0) - 0.1;
      const strike = hold.m === 'break' || hold.m === 'panic' || hold.m === 'terror';
      if (!strike && Number.isFinite(hold.bp)) p.chestX -= 0.035 * (hold.bp * 2 - 1);                  // with the lung's phase
      else if (strike) { p.chestX -= 0.05 * Math.sin(t * 0.5 * TAU + ph); p.headX = (p.headX || 0) - 0.25; o.gaze = [0.5 * Math.sin(t * 2.3), 0]; }
      const kk = kickEnv(hold, 'stutter', 0.1, 0.2, 1.0); if (kk) p.headX = (p.headX || 0) - 0.2 * kk;
      o.lids = strike ? 1 : Math.min(o.lids, 0.5); break;
    }
    case 'orrery': {     // reclined on the couch (its tilt in hold.rc), arms out on the rests, inner elbows up
      recline(p, B, o, px, Number.isFinite(hold.rc) ? hold.rc : 0.45, 0.15, 0.6);
      p.shLX = 0.12; p.shRX = 0.12; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 0.15; p.elR = 0.15;
      const d = c01(hold.drn);                                          // the bowl filling: quicker breath, a shiver
      breathe(p, t, ph, 0.25 + 0.2 * d, 0.015);
      if (d > 0.6) { const q = Math.sin(t * 40 + ph) * 0.012 * d; p.elL += q; p.elR -= q; }
      if (Array.isArray(hold.gz)) o.gaze = hold.gz;                     // her eyes on the outer band
      break;
    }
    case 'spinneret': {  // standing, her back to the board, arms low and out on the spars
      stand(p); p.spineX += 0.03;
      const low = !!hold.rest;                                          // spars lowered: arms rest
      p.shLX = 0.12; p.shRX = 0.12; p.shLZ = low ? -0.2 : -0.38; p.shRZ = low ? 0.2 : 0.38; p.elL = low ? 0.3 : 0.12; p.elR = p.elL;
      const pump = Math.sin(t * 0.5 * TAU + ph); p.elL += 0.08 * Math.max(0, pump); p.elR += 0.08 * Math.max(0, pump);   // the pump reflex
      p.headY = (p.headY || 0) + 0.25 * Math.sin(t * 0.15 * TAU + ph);   // following the spindles
      if (md.talk) o.talk = Math.max(o.talk, 0.4);                      // whispering across the aisle
      o.follow = true; break;
    }
    case 'thorn': {      // reclined in the trunk-chair, arms a little out on its arms; the fever moves her
      recline(p, B, o, px, 0.42, 0.2, 0.75); p.shLX = 0.2; p.shRX = 0.2; p.shLZ = -0.2; p.shRZ = 0.2; p.elL = 0.9; p.elR = 0.9;
      const f = c01(hold.tmp);                                          // 0 at 37 C .. 1 at 38.5 C
      if (f > 0.4) { const q = Math.sin(t * 38 + ph) * 0.015 * f; p.elL += q; p.elR -= q; p.chestX -= q * 0.4; }   // a fine tremor
      if (f > 0.55) p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.12 * TAU + ph);                    // restless
      if (f > 0.6) { o.talk = Math.max(o.talk, 0.3); o.lids = Math.min(o.lids, 0.4); }                 // murmuring, half asleep
      break;
    }
    case 'bellows': case 'bloom': case 'somnarium': {   // lying on her back
      lieBack(p, o);
      if (k === 'bellows') { p.hipLX = 0.25; p.hipRX = 0.25; p.knL = -0.45; p.knR = -0.45; p.shLZ = -0.12; p.shRZ = 0.12; o.gaze = [0, 0.6]; }   // the bolster; eyes on the flasks
      if (k === 'bloom') { p.shLZ = -0.15; p.shRZ = 0.15; const a = c01(hold.ach) * Math.max(0, Math.sin(t * 0.1 * TAU + ph)); p.knL -= 0.12 * a; p.knR -= 0.12 * a; p.hipLX += 0.05 * a; p.hipRX += 0.05 * a; o.gaze = [0, 0.7]; }
      if (k === 'somnarium') { p.shLZ = -0.06; p.shRZ = 0.06; p.neckX = 0.08; if (hold.m !== 'watch') o.lids = 0;
        const turn = Math.sin(t * 0.007 * TAU + ph * 3); if (Math.abs(turn) > 0.7) p.headY = (p.headY || 0) + 0.3 * Math.sign(turn); }   // a sleeper's slow shift
      break;
    }
    case 'orchard': {    // reclined at 30 degrees facing the tree, forearms in cuffs, the line in her left forearm
      recline(p, B, o, px, 0.52, 0.2, 0.7); restArms(p, 0.35, 0.12, 1.05);
      if (md.talk) p.headY = (p.headY || 0) + 0.4 * side;
      if (Math.sin(t * TAU / 47 + ph) > 0.93) { p.shRX = 0.7; p.shRY = 0.55; p.elR = 1.7; }           // her hand going to the line, drawn back
      break;
    }
    case 'arbour': {     // the patient: lying on the sloped board (holdGroupMath raises her head), the hurt limb still in the cage
      lieBack(p, o); const L = hold.lim | 0;                            // 1 L forearm, 2 R forearm, 3 L shin, 4 R shin
      if (L === 1) { p.shLZ = -0.18; p.elL = 0.08; } if (L === 2) { p.shRZ = 0.18; p.elR = 0.08; }
      if (L !== 2) { p.shRZ = 0.25; p.elR = 0.35; }                     // her free hand at the board's edge
      breathe(p, t, ph, 0.45 - 0.2 * c01(hold.u), 0.03);                // hard breathing that slows as the bone knits
      p.headY = (p.headY || 0) + (L === 1 || L === 3 ? 0.35 : -0.35); o.lids = Math.min(o.lids, 0.5);
      break;
    }
    case 'healer': {     // the captive healer, standing at the board, both hands at work over the limb
      stand(p); p.shLX = 0.95; p.shRX = 0.95; p.shLY = -0.18; p.shRY = 0.18; p.shLZ = -0.05; p.shRZ = 0.05; p.elL = 1.15; p.elR = 1.15;
      const a = Math.sin(t * 0.8 * TAU + ph); p.shLX += 0.04 * a; p.shRX -= 0.04 * a; p.elL += 0.06 * a; p.elR -= 0.06 * a;
      p.headX = (p.headX || 0) + 0.45; o.lean = 0.12; o.follow = true; break;
    }
    case 'inmost': {     // in the membrane hammock, arms at her sides, wrists in pulse-cuffs; holding calm, or not
      recline(p, B, o, px, 0.26, 0.1, 0.35); p.shLX = 0.05; p.shRX = 0.05; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.15; p.elR = 0.15;
      if (hold.m === 'calm' || hold.m === 'endure') { o.lids = 0; o.talk = Math.max(o.talk, 0.25); }   // eyes closed, lips moving
      else if (hold.m === 'panic' || hold.m === 'watch') p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.2 * TAU + ph);
      break;
    }
    case 'lattice': {    // on the tall throne facing the ring, a filament net on her hair; eyes open, unfocused
      seat(p, B, o, px); restArms(p, 0.3, 0.1, 1.25); p.spineX += 0.06;
      const sac = Math.floor(t * 1.25 + ph);                            // a saccade every 0.8 s (deterministic)
      o.gaze = [((sac * 7919) % 13) / 13 * 0.5 - 0.25, ((sac * 104729) % 11) / 11 * 0.3 - 0.15];
      o.lids = Math.min(o.lids, 0.9); o.talk = Math.max(o.talk, 0.3);   // lips moving silently
      p.headX = (p.headX || 0) + 0.05 * Math.sin(t * 0.4 * TAU + ph);  // a slight nodding rhythm
      if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
      o.look = false; break;
    }
    case 'galvanic': {   // on the stool in the half-shell, forearms forward in the troughs, palms on the plates
      seat(p, B, o, px); p.shLX = 0.8; p.shRX = 0.8; p.shLZ = -0.06; p.shRZ = 0.06; p.elL = 0.85; p.elR = 0.85;
      const kk = kickEnv(hold, 'fasc', 0.05, 0.05, 0.25); if (kk) { p.shRZ += 0.06 * kk; p.chestX -= 0.03 * kk; }   // a fasciculation
      const d = c01(hold.drn); p.chestX -= 0.15 * d; p.headX = (p.headX || 0) + 0.3 * d;                  // the slow slump
      if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
      break;
    }
    case 'stepmill': {   // climbing in place in her stall, hands on the rail in soft loops
      const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
      p.hipLX = 0.35 + 0.35 * w; p.hipRX = 0.35 - 0.35 * w; p.knL = -0.25 - 0.75 * Math.max(0, -wc); p.knR = -0.25 - 0.75 * Math.max(0, wc);
      p.anL = 0.1; p.anR = 0.1; p.hipLZ = -0.02; p.hipRZ = 0.02; p.pelvisY = 0; p.pelvisZ = 0; p.chestY = 0; p.spineZ = 0;
      p.shLX = 0.95; p.shRX = 0.95; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.85; p.elR = 0.85;
      p.headX = (p.headX || 0) + 0.2; o.lean = 0.12; o.follow = true; break;
    }
    case 'galley': {     // rowing on the bench, facing aft; the stroke phase from the oars (hold.u: 0 catch .. 0.45 finish .. 1)
      seat(p, B, o, px); p.hipLX = 1.35; p.hipRX = 1.35; p.knL = -1.15; p.knR = -1.15;
      if (hold.ship || sa > 0.7) { p.chestX -= 0.5; p.headX = (p.headX || 0) + 0.6; p.shLX = 0.9; p.shRX = 0.9; p.elL = 0.4; p.elR = 0.4; break; }   // slumped over the oar
      const u = Number.isFinite(hold.u) ? hold.u : (t * 0.4) % 1;
      const d = u < 0.45 ? u / 0.45 : 1 - (u - 0.45) / 0.55, e = d * d * (3 - 2 * d);      // 0 at the catch, 1 at the finish
      p.chestX += -0.32 + 0.44 * e; p.spineX += -0.18 + 0.23 * e;
      p.shLX = 1.45 - 0.9 * e; p.shRX = p.shLX; p.elL = 0.15 + 1.5 * e; p.elR = p.elL; p.shLZ = -0.12; p.shRZ = 0.12;
      p.knL += 0.1 * e; p.knR += 0.1 * e;                               // the legs drive
      if (hold.m === 'resist') { p.elL = 0.1; p.elR = 0.1; }            // arms rigid (the crown answers)
      p.headX = (p.headX || 0) + 0.2; break;
    }
    case 'yoke': {       // at the beam's end facing her partner, the jawbone bar across her shoulders, hands on its grips
      stand(p); p.shLX = 1.7; p.shRX = 1.7; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 2.0; p.elR = 2.0;
      const u = Number.isFinite(hold.u) ? hold.u : 0.5;                 // 1 = her end down
      const amp = hold.car === slot + 1 ? 1.2 : 1;                         // carrying for both: heavier
      const rest = hold.car && hold.car !== slot + 1;                      // the other carries: she stands slumped
      const b = rest ? 0.3 : u * amp;
      p.knL = -0.05 - 0.4 * b; p.knR = p.knL; p.hipLX = 0.25 * b; p.hipRX = p.hipLX; p.anL = 0.1 * b; p.anR = p.anL; o.lean = 0.05 * b;
      if (rest) { p.elL = 1.7; p.elR = 1.7; p.headX = (p.headX || 0) + 0.4; }
      o.follow = true; break;
    }
    case 'palate': {     // reclined in the fold of the gut, head back on a rest, forearms in shallow troughs
      recline(p, B, o, px, 0.35, 0.2, 0.75); p.shLX = 0.42; p.shRX = 0.42; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.95; p.elR = 0.95;
      p.headX = (p.headX || 0) - 0.25; p.neckX = 0.1;
      const cup = !!hold.cup, refuse = hold.m === 'resist' || hold.m === 'defiant' || hold.m === 'struggle';
      if (cup && refuse) { p.headY = (p.headY || 0) + 0.55; o.expr = ['disgusted', 0.6]; }             // she turns her face away
      else if (cup) { p.headX = (p.headX || 0) + 0.1; o.talk = 0.2; }                                    // a mouthful from the cup
      if (hold.u > 0.5) { o.lids = 0.2; o.expr = ['sad', 0.5]; }                                       // the taste of home (hx.u = home batch)
      break;
    }
    case 'mindseye': {   // reclined facing the slab, wrists cuffed, whiskers at her temples
      recline(p, B, o, px, 0.52, 0.2, 0.75); restArms(p, 0.35, 0.1, 1.1);
      o.gaze = [0.12 * Math.sin(t * 0.9 + ph), 0.25]; o.lids = hold.m === 'doze' ? 0.3 : Math.min(o.lids, 0.85); break;
    }
    case 'mirrorhands': {   // on the bench, forearms forward into the glass sleeves, her trade's motions on nothing
      seat(p, B, o, px); p.shLX = 1.0; p.shRX = 1.0; p.shLZ = -0.07; p.shRZ = 0.07; p.elL = 0.5; p.elR = 0.5; p.headX = (p.headX || 0) + 0.25;
      const sk = hold.sk | 0, a = t + ph;
      if (sk === 0) { p.shLY = 0.12 * Math.sin(a * 1.1 * TAU); p.shRY = -p.shLY; p.elL += 0.08 * Math.cos(a * 1.1 * TAU); }   // weaving
      else if (sk === 1) { p.elR += 0.22 * ((a * 0.7) % 1); p.elL = 0.6; }                                                       // carving: strokes toward her
      else if (sk === 2) { const k2 = Math.sin(a * 0.6 * TAU); p.shLX += 0.12 * k2; p.shRX += 0.12 * k2; p.elL -= 0.15 * k2; p.elR -= 0.15 * k2; }   // kneading
      else if (sk === 3) { p.shRY = 0.08 * Math.sin(a * TAU); p.elR += 0.08 * Math.cos(a * TAU); p.elL = 0.7; p.shLY = -0.15; }   // stitching
      else if (sk === 4) { const k2 = Math.sin(a * 0.35 * TAU); p.elL += 0.05 * k2; p.elR -= 0.05 * k2; p.shLY = -0.1; p.shRY = 0.1; }   // setting a bone
      else { p.elR += 0.06 * Math.abs(Math.sin(a * 1.4 * TAU)); p.shRY = 0.1; p.elL = 1.0; p.shLY = -0.2; }                     // strings
      if (hold.m === 'resist' && Math.sin(t * 0.4 + ph) > 0.8) { p.elL += 0.15; p.elR -= 0.15; }   // her quiet errors
      break;
    }
    case 'throatway': {  // curled in the padded capsule, knees drawn up, arms round them
      floorSit(p, B, o, px); p.hipLX = 2.05; p.hipRX = 2.05; p.knL = -2.3; p.knR = -2.3; p.spineX -= 0.08; p.chestX -= 0.13; p.headX = (p.headX || 0) + 0.5;
      const L = kickEnv(hold, 'launch', 0.1, 0.6, 1.0), sh = L || (hold.m === 'panic' || hold.m === 'terror' ? 1 : 0);
      if (L) p.chestX += 0.12 * Math.sin(hold.ka * 4.0) * L;            // rocked at the launch
      if (sh) { p.shLX = 1.8; p.shRX = 1.8; p.elL = 2.3; p.elR = 2.3; p.shLY = -0.3; p.shRY = 0.3; }      // arms over her head
      if (hold.u > 0.5) { p.hipLX = 1.6; p.hipRX = 1.6; p.knL = -1.6; p.knR = -1.6; p.headX = (p.headX || 0) - 0.4; }   // opened: uncurling
      o.look = false; break;
    }
    case 'vigil': {      // standing in the glass, wrists in soft bands at her sides, a ribbed rest at her neck
      if (hold.perch) { seat(p, B, o, px); o.hipsY = B.legLen * 0.82; p.hipLX = 0.55; p.hipRX = 0.55; p.knL = -0.55; p.knR = -0.55; }   // half-sitting on the perch
      else { stand(p); p.pelvisZ = 0.03 * Math.sin(t * 0.08 * TAU + ph); }                            // small weight shifts
      arms(p, 0.06, 0.08);
      if (hold.m === 'watch') p.headY = (p.headY || 0) + 0.22 * Math.sin(t * 0.13 * TAU + ph);      // scanning as shapes pass
      if (hold.m === 'shield' || hold.m === 'silence') { p.headX = (p.headX || 0) + 0.35; o.lids = 0.1; }   // eyes averted (hood, or her choice)
      else o.lids = Math.min(o.lids, 0.6);                              // narrowed against her own light
      if (Array.isArray(hold.gz)) o.gaze = hold.gz;                     // a slide of the eyes (guiding)
      o.follow = !hold.perch; o.look = false; break;
    }
    case 'ganglion': {   // in the narrow seat against the spine-plate, palms flat on the two plates beside her thighs
      seat(p, B, o, px); p.spineX += 0.04; p.shLX = 0.2; p.shRX = 0.2; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.45; p.elR = 0.45;
      const g = kickEnv(hold, 'sig', 0.04, 0.04, 0.12); if (g) p.headY = (p.headY || 0) + 0.06 * g * (Math.sin(hold.ka * 50) > 0 ? 1 : -1);
      const sc = kickEnv(hold, 'scream', 0.15, 2.0, 0.8);
      if (sc) { p.headX = (p.headX || 0) - 0.45 * sc; p.neckX = 0.25 * sc; o.expr = ['scared', sc]; o.talk = sc; }
      o.lids = sc ? 1 : Math.min(o.lids, 0.4); o.gaze = [0.1 * Math.sin(t * 7 + ph), 0]; o.talk = Math.max(o.talk, 0.3); o.look = false; break;
    }
    default: {
      // a kind this browser does not know yet: standing still, arms at the sides
      stand(p); arms(p, 0.08, 0.1); o.follow = true;
    }
  }
  // the mode: the head, a fine tremble
  const hk = pick(HEAD, k, 1);
  if (md.hx) p.headX = (p.headX || 0) + md.hx * hk;
  if (md.tilt) p.headZ = (p.headZ || 0) + md.tilt * hk;
  const sw = md.thrash ? 0.35 + 0.65 * sg : 1;
  if (md.yaw) p.headY = (p.headY || 0) + Math.sin(t * (md.w || 1) + ph) * md.yaw * sw * hk;
  if (md.roll) p.headZ = (p.headZ || 0) + Math.sin(t * (md.w || 1) * 0.7 + ph + 1) * md.roll * hk;
  if (md.tremble && k !== 'berth') {
    const q = Math.sin(t * 57 + ph) * 0.02 * md.tremble;
    p.chestX = (p.chestX || 0) + q * 0.5; p.elL += q; p.elR -= q;
  }
  if (md.hum && !o.expr && k !== 'berth') o.expr = ['humming', 0.7];
  return o;
}

// The whole figure turned where a pose needs it (entities.js calls this every frame while the hold lasts, with dt, and
// once with hold null when it ends): on its side in the cradle, swaying, pivoting about the curled body's middle;
// reclined in the sling about the hips. Eased in, so a body moved into a device does not snap.
export function holdGroup(m, hold, dt) {
  const g = m.group;
  if (!g) return;
  if (!hold) { g.rotation.set(0, 0, 0); g.position.set(0, 0, 0); m.holdTurn = null; return; }
  const k = hold.k, t = Number.isFinite(m.t) ? m.t : 0;
  let rx = 0, rz = 0, pivot = 0;
  if (k === 'cradle') {
    rz = 1.45 + Math.sin(t * 0.45) * 0.05; rx = Math.sin(t * 0.3 + 1) * 0.04;
    pivot = (m.B ? m.B.legLen * 0.45 : 6) * (m.s || 0.055);
  } else if (k === 'sling') {
    rx = 0.42 + Math.sin(t * 0.7) * 0.03;
    pivot = m.dims ? m.dims.legLen : 0.9;
  }
  const cur = m.holdTurn || (m.holdTurn = { rx: 0, rz: 0 });
  const e = 1 - Math.exp(-Math.max(0, Math.min(0.5, dt || 0)) * 4);
  cur.rx += (rx - cur.rx) * e; cur.rz += (rz - cur.rz) * e;
  g.rotation.set(cur.rx, 0, cur.rz);
  // about a pivot P = (0, pivot, 0): position = P - R P, R = Rx Rz (the Euler's XYZ order turns a point by z first)
  const x = -pivot * Math.sin(cur.rz), y = pivot * Math.cos(cur.rz) * Math.cos(cur.rx), z = pivot * Math.cos(cur.rz) * Math.sin(cur.rx);
  g.position.set(-x, pivot - y, -z);
}

// the step speed on the wheel (m/s of the walk cycle), or null: nothing else held walks (a body moved along by a beam, a
// sling or a conveyor must not walk on air)
export function holdSpeed(hold) {
  if (!hold || hold.k !== 'wheel') return null;
  return Number.isFinite(hold.sp) ? Math.max(0, Math.min(3, hold.sp)) : 1.1;
}

// The poses of a captive held by the Hollow (docs/hollow.md "hold.k kinds and poses"), for person.js: the snapshot's pose
// is 'hold' and hold = {k: kind, m: mode, sg: struggle 0..1, sa: sag 0..1, ey: lids 0..1, at, f, s, sp}.
//
// Every pose is fixed and neutral - supine with the arms at the sides (berth), upright with the wrists a little out from
// the sides (frame, organ, maw), arms crossed (cocoon), seated (loom, memory; echo: upright on a low bone bench), curled
// on the side (cradle), walking in place (wheel), floating (beam, sling); never kneeling - and the person's own state
// moves it: a struggle against the restraint (sg), sagging as strength goes (sa), the mode's head, eyes and mouth (m: an
// unknown mode is neutral, an unknown kind stands still). holdPose writes absolute joint targets into p, as
// display_pose.js does (person.js smooths them), and says how the body is carried; holdGroup turns the whole figure where
// a pose needs it (on its side in the cradle, reclined in the sling) from entities.js, like the Display Stand's tilt, and
// puts it back when the hold ends.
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

// how much of the mode's head a pose allows (the halo holds the head back on the memory loom, the plate on the organ; the
// resonator plate resting at her jaw keeps the echo's head about level)
const HEAD = { memory: 0.25, organ: 0.35, berth: 0.6, cradle: 0.4, sling: 0.6, echo: 0.5 };

// The Echo Cistern's low bone bench (audit A1, decisions: the Echo seated): its top this far above her soles, in metres.
// Her place is the server's (Kind.body_at: upright on the anchor's carpet), so devices.js draws the bench's top this high
// over that place, and the echo case below seats her on it - her own legs solved so that her soles rest on the floor
// whatever her height (a person's legs are short for her height here: at 0.2 m her thighs lie about level).
export const ECHO_SEAT = 0.2;
// The echo's face: what her own feelings show, but never a mouth held open - her mouth moves only when she speaks (the
// talking frames). An expression whose mouth stands open has a closed-mouthed one in its stead.
const SHUT = { surprised: 'curious', scared: 'worried', humming: 'uneasy', crying: 'sad', happy: 'content', playful: 'content' };
const QUIET_FACE = ['neutral', 0];
function shutFace(x) {
  if (!Array.isArray(x) || typeof x[0] !== 'string') return QUIET_FACE;
  return has(SHUT, x[0]) ? [SHUT[x[0]], x[1]] : x;
}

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
// seated on a seat `h` metres above her soles, where her place is the floor: the hips raised onto the seat, the shins a
// little forward of upright and the thighs solved for her own legs so that the soles rest on the floor (thighs from 1.21
// to 1.93 rad; legs too short for the seat let the feet hang a little, never sink into the floor)
function seatLow(p, B, o, px, h) {
  o.hipsY = px(h + 0.04) + B.legD * 0.3;
  const sh = 0.12, T = B.thighLen, L = B.shinLen;
  const a = Math.acos(Math.max(-0.35, Math.min(0.35, (o.hipsY - L * Math.cos(sh)) / T)));
  const s2 = Math.acos(Math.max(-1, Math.min(1, (o.hipsY - T * Math.cos(a)) / L)));
  p.hipLX = a; p.hipRX = a; p.knL = s2 - a; p.knR = s2 - a; p.anL = 0; p.anR = 0; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
}
// arms hanging at the sides, a little out (a: how far)
function arms(p, a, el = 0.06) {
  p.shLX = 0.03; p.shRX = 0.03; p.shLY = 0; p.shRY = 0; p.shLZ = -a; p.shRZ = a; p.elL = el; p.elR = el;
}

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
      o.expr = shutFace(s && s.expr);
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

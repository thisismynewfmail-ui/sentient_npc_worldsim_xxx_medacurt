// What people do with their bodies about weapons, beyond holding them and being struck by them: the poses person.js
// update() lays over (or in place of) whatever they are at. Written like its own: p.* are the joints' targets, a positive
// lean, spineX or chestX bows the trunk forward, headX the chin down; left arm out is shLZ -, right shRZ +.
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const mix = (a, b, k) => a + (b - a) * k;
const { sin, cos, max, min, abs, floor, PI } = Math;

// on fire and running with it: the arms beating at the flames, then thrown up and out, never still; the head back. Returns
// how far they lean
export function ablazePose(p, t, seed) {
  const a = t * 1.9 + seed, w = Math.sin(a), hi = smooth(w * 3 - 0.4), lo = smooth(-w * 3 - 0.4), beat = Math.sin(t * 17), b2 = Math.sin(t * 17 + 2.2);
  // each arm in turn: flung up, or slapping at the chest and the other shoulder
  p.shLX = 0.95 + 0.35 * beat + 0.5 * hi; p.shLY = -0.75 * (1 - hi); p.shLZ = -0.1 - 1.7 * hi + 0.2 * b2 * hi; p.elL = 1.75 - 0.5 * beat - 1.1 * hi;
  p.shRX = 0.95 + 0.35 * b2 + 0.5 * lo; p.shRY = 0.75 * (1 - lo); p.shRZ = 0.1 + 1.7 * lo + 0.2 * beat * lo; p.elR = 1.75 - 0.5 * b2 - 1.1 * lo;
  p.wrL = 0.4 * beat; p.wrR = 0.4 * b2;
  p.chestY = 0.28 * Math.sin(t * 6.3); p.chestZ = 0.1 * Math.sin(t * 4.1 + 1);
  p.headX = -0.32 + 0.12 * Math.sin(t * 7.7); p.headY = 0.4 * Math.sin(t * 5.1); p.headZ = 0.16 * Math.sin(t * 6.1 + 2);
  return -0.05;
}

// ================================================================== a weapon on them, or on somebody else, or heard
// The body's answer, by the names ai/gunpoint.py gives it (n.wp). An arm is [x, y, z, elbow] as the RIGHT one has it (x up in
// front, y the forearm turned in across the body, z out to the side), the other side mirrored; `s` is the side that leads.
let P = null, O = null;
const HANG = [0.03, 0, 0.08, 0.18], UP = [0.12, -1.25, 1.32, 1.72], HIGH = [0.1, -0.75, 2.3, 0.7], HALF = [0.62, -0.5, 0.42, 2.0];
const NAPE = [0, -2.25, 1.72, 2.5], PALM = [1.05, -0.05, 0.14, 0.7], CLASP = [0.92, 0.85, 0, 1.5], FACE = [1.5, 0.55, -0.15, 2.32];
const MOUTH = [1.2, 0.62, -0.05, 2.35], OVER = [2.55, 0.5, 0.05, 1.9], HEART = [0.6, 0.98, 0, 1.95], BELLY = [0.36, 1.08, 0.05, 1.42], HIP = [-0.2, 1.45, 0.7, 1.6];
const EARS = [1.85, 0.2, 0.18, 2.1], CROSS = [0.42, 1.25, 0, 1.9], CHIN = [0.95, 0.6, 0.02, 2.25], HUG = [0.75, 1.1, -0.18, 2.05], POCKET = [-0.05, 0.75, 0.16, 0.85];
const REACH = [1.38, 0, 0.1, 0.18], OPEN = [0.55, -0.6, 0.5, 1.3], WALL = [-0.3, 0, 0.92, 0.12], WIDE = [0.2, 0.1, 1.2, 0.25], FIST = [0.12, 0.15, 0.26, 0.9];

function arm(s, a, dx = 0, de = 0) {
  if (O.busy) return;
  if (s > 0) { P.shRX = a[0] + dx; P.shRY = a[1]; P.shRZ = a[2]; P.elR = a[3] + de; } else { P.shLX = a[0] + dx; P.shLY = -a[1]; P.shLZ = -a[2]; P.elL = a[3] + de; }
}
function armMix(s, a, b, k, dx = 0, de = 0) {
  if (O.busy) return;
  const x = mix(a[0], b[0], k) + dx, y = mix(a[1], b[1], k), z = mix(a[2], b[2], k), e = mix(a[3], b[3], k) + de;
  if (s > 0) { P.shRX = x; P.shRY = y; P.shRZ = z; P.elR = e; } else { P.shLX = x; P.shLY = -y; P.shLZ = -z; P.elL = e; }
}
function leg(s, h, k, a, z = 0) {
  if (O.moving || O.busy) return;
  if (s > 0) { P.hipRX = h; P.knR = -k; P.anR = a; P.hipRZ = z; } else { P.hipLX = h; P.knL = -k; P.anL = a; P.hipLZ = -z; }
}
const legs = (h, k, a, z = 0) => { leg(1, h, k, a, z); leg(-1, h, k, a, z); };
// down on both knees (k of the way there): upright on them, or sat back on the heels (w)
const kneel2 = (k, w = 0) => legs(mix(0.02, 1.35, w) * k, mix(1.56, 2.6, w) * k, mix(1.05, 1.15, w) * k, 0.04);
// one knee down, the leading side's up in front
const kneel1 = (s, k) => { leg(s, 1.5 * k, 1.5 * k, 0.04 * k, 0.05); leg(-s, -0.12 * k, 1.5 * k, 1.0 * k); };
const squat = (k, z = 0.06) => legs(1.6 * k, 2.15 * k, 0.55 * k, z);
// which of n ways, changing every `per` seconds, each in their own order
const turn = (n, per) => { const i = floor(O.t / per + O.v * 7); return ((i % n) + n) % n; };
const gate = (w, a = 0) => smooth(sin(w) * 2.4 - a);          // (on for a while, off for a while)

const POSES = {
  // ---- it is on them
  freeze(t, f, s) {
    const j = 1 - smooth((t - 0.12) / 0.5), v = O.v;
    if (v < 0.36) { arm(s, [0.55, 0.1, 0.24, 1.6]); arm(-s, [0.12, 0, 0.3, 0.6]); }          // one hand caught half way up
    else if (v < 0.66) { arm(s, [0.42, -0.35, 0.42, 1.25]); arm(-s, [0.38, -0.35, 0.44, 1.1]); }
    else { arm(s, HEART); arm(-s, [0.1, 0, 0.24, 0.55]); }
    leg(s, -0.08, 0.1, 0.02, 0.03); leg(-s, 0.12, 0.2, 0.08, 0.03);
    P.chestX -= 0.05; P.headX = -0.12 - 0.22 * j;
    return -0.07 - 0.12 * j;
  },
  up(t, f, s) {
    const v = O.v, low = f < 0.42, A = low || (v > 0.62 && v < 0.8) ? HALF : v > 0.44 && v <= 0.62 ? HIGH : UP, B = v >= 0.8 && !low ? HALF : A;
    // held up a good while they sink - and are jerked up again
    const saw = (t * 0.17 + v) % 1, sag = smooth((t - 11) / 7) * smooth(saw / 0.85) * (saw < 0.93 ? 1 : 0);
    armMix(s, A, HALF, sag * 0.55, 0.05 * sin(O.T * 0.9)); armMix(-s, B, HALF, sag * 0.75);
    if (sag > 0 && !O.busy) { P.shLZ += 0.12 * sag; P.shRZ -= 0.12 * sag; }
    leg(s, -0.08, 0.08, 0.02, 0.05); leg(-s, 0.14, 0.24, 0.1, 0.05);
    P.headX = 0.06 + 0.14 * f; P.headZ = 0.06 * sin(O.T * 0.6 + v * 6);
    return -0.06;
  },
  away(t, f, s) {
    const w = sin(O.T * 2.3);
    if (O.v < 0.55) { arm(s, PALM, 0.13 * w, -0.1 * w); arm(-s, [0.95, -0.05, 0.18, 0.85], -0.13 * w, 0.1 * w); }
    else { arm(s, [1.18, -0.05, 0.16, 0.5], 0.08 * w); arm(-s, [-0.5, 0, 0.34, 0.25], 0.14 * sin(O.T * 3.1)); P.chestY += -0.16 * s; }     // (one hand feeling behind them)
    leg(s, -0.12, 0.18, 0.05, 0.04); leg(-s, 0.22, 0.3, 0.08, 0.04);
    P.headX = 0.08; P.chestX -= 0.03;
    return -0.1;
  },
  beg(t, f, s) {
    const k = smooth(t / 0.6), w = turn(3, 3.3), sh = 0.15 * sin(O.T * 8.4), rock = sin(O.T * 1.15);
    if (w === 0) { arm(s, CLASP, 0.22 + sh); arm(-s, CLASP, 0.2 + sh); }                       // clasped, and shaken at them
    else if (w === 1) { arm(s, [1.2, -0.3, 0.2, 0.4], sh * 0.5); arm(-s, [1.12, -0.3, 0.24, 0.5], sh * 0.5); }
    else { arm(s, HEART); arm(-s, [1.25, -0.2, 0.18, 0.45], sh * 0.6); }
    if (O.old > 0.5) legs(0.32 * k, 0.6 * k, 0.28 * k, 0.03); else kneel2(k, 0.22 + 0.14 * rock);
    P.headX = -0.28; P.headZ = 0.1 * sin(O.T * 2.1);
    return 0.16 * k + 0.05 * rock;
  },
  pray(t, f, s) {
    const k = f > 0.55 && O.old < 0.5 ? smooth(t / 0.7) : 0, r = sin(O.T * 1.5);
    arm(s, [1.02, 0.74, 0, 2.0], 0.03 * r); arm(-s, [1.02, 0.74, 0, 2.0], 0.03 * r);
    if (k > 0) kneel2(k, 0.35); else legs(0.03, 0.08, 0.03);
    P.headX = 0.5 + 0.05 * r;
    return 0.1 + 0.05 * r;
  },
  thanks(t, f, s) {
    const k = smooth((t - 1.3) / 0.6);
    arm(s, CLASP, 0.12); arm(-s, CLASP, 0.12); legs(0.06, 0.14, 0.05);
    P.headX = mix(-0.5, 0.45, k); P.chestX += mix(-0.1, 0.08, k);
    return mix(-0.05, 0.1, k);
  },
  cower(t, f, s) {
    const k = smooth(t / 0.35), r = 0.05 * sin(O.T * 2.4), v = O.v;
    O.amp = 1.4;
    P.headX = 0.55; P.chestX += 0.1 + r;
    if (O.old > 0.5) { arm(s, OVER); arm(-s, OVER); legs(0.35 * k, 0.7 * k, 0.32 * k, 0.03); return 0.4 * k; }
    if (v < 0.46 || O.kid > 0.3) { arm(s, OVER, 0, 0.1); arm(-s, OVER); squat(k, 0.02); return (0.5 + r) * k; }             // a ball
    if (v < 0.76) { arm(s, OVER, 0.1); arm(-s, OVER, 0.1); kneel2(k, 1); return (0.95 + r) * k; }                          // face to the floor
    arm(s, OVER); arm(-s, [1.05, 0.95, 0, 1.6]); squat(k * 0.94, 0.02); P.chestY += 0.22 * s; P.spineZ += 0.1 * s;          // half turned away
    return (0.42 + r) * k;
  },
  ward(t, f, s) {
    const j = smooth(sin(O.T * 2.9 + O.v * 6) * 3 - 1.6);          // (another flinch, now and then)
    O.amp = 1.3;
    arm(s, [1.72, 0.5, 0.12, 1.3], 0.12 * j, 0.25 * j); arm(-s, [1.28, 0.85, 0, 2.05], 0.06 * j);
    leg(s, 0.42 + 0.2 * j, 0.85 + 0.3 * j, 0.28); leg(-s, 0.16, 0.38, 0.2, 0.03);
    P.headY = 0.85 * s; P.headX = 0.32 + 0.12 * j; P.headZ = 0.12 * s; P.spineZ += 0.13 * s; P.chestY += 0.18 * s;
    return 0.12 + 0.1 * j;
  },
  wall(t, f, s) {
    if (O.v < 0.55) { arm(s, WALL); arm(-s, WALL, 0.05, 0.06); } else { arm(s, [1.0, -0.2, 0.25, 1.1]); arm(-s, WALL); }
    leg(s, 0.3, 0.55, 0.22, 0.04); leg(-s, -0.06, 0.05, 0, 0.05);
    P.headX = -0.2; P.chestX -= 0.08 + 0.05 * sin(O.T * 7) * f; P.headZ = -0.1 * s;
    return -0.08;
  },
  hunch(t, f, s) {
    const v = O.v;
    if (!O.moving) legs(0.35, 0.7, 0.3, 0.03);
    if (v < 0.45) arm(s, OVER, -0.1);                               // one arm over the head, the other working
    else if (v < 0.72) { arm(s, OVER, 0, 0.12); arm(-s, OVER); }
    else if (!O.busy) { P.shLZ -= 0.12; P.shRZ += 0.12; P.elL += 0.35; P.elR += 0.35; P.headY = s * 1.05 * gate(O.T * 1.7); }
    P.headX = 0.32; P.chestX += 0.12;
    return 0.16;
  },
  peek(t, f, s) {
    const k = gate(O.T * 0.95 + O.v * 6, 0.9);
    arm(s, [1.2, 0.2, 0.12, 1.2]); arm(-s, [0.72, 0.9, 0, 1.9]);
    P.spineZ -= 0.3 * k * s; P.headZ = -0.16 * k * s; P.headX = mix(0.28, -0.08, k); P.headY = 0.4 * s * (1 - k);
    return 0.06;
  },
  talk(t, f, s) {
    const w = turn(4, 2.5), b = sin(O.T * 4.1), b2 = sin(O.T * 2.3 + 1);
    if (w === 0) { arm(s, [0.92, -0.05, 0.16, 1.0], 0.13 * b, 0.08 * b); arm(-s, [0.88, -0.05, 0.18, 1.05], 0.13 * b, 0.08 * b); }       // easy, easy
    else if (w === 1) { arm(s, PALM, 0.08 * b); arm(-s, HEART); }
    else if (w === 2) { arm(s, OPEN, 0.1 * b2); arm(-s, OPEN, 0.1 * b2); P.headZ = 0.12 * s; }
    else { arm(s, [1.12, -0.1, 0.18, 0.75], -0.22 * smooth(b2 * 2), 0.1); arm(-s, [0.35, -0.2, 0.3, 0.9]); }
    leg(s, -0.1, 0.12, 0.03, 0.04); leg(-s, 0.16, 0.24, 0.08, 0.04);
    P.headX = 0.05 + 0.09 * sin(O.T * 3.2);
    return -0.02;
  },
  defy(t, f, s) {
    const w = (O.v < 0.5 ? 0 : 2) + turn(2, 3.1), b = sin(O.T * 6.2) * gate(O.T * 1.3);
    O.amp = 0.4;
    if (w === 0) { arm(s, [0.15, -0.6, 0.95, 0.4], 0, 0.15 * b); arm(-s, [0.15, -0.6, 0.98, 0.4], 0, 0.15 * b); P.chestX -= 0.16; P.headX = -0.24; legs(0.0, 0.03, 0, 0.09); return -0.03; }     // go on, then
    if (w === 1) { arm(s, REACH, 0.06 * b, 0.12 * b); arm(-s, FIST); P.headX = -0.08; P.chestY += 0.14 * s; }
    else if (w === 2) { arm(s, FIST, 0.05 * b); arm(-s, FIST, -0.05 * b); P.headX = 0.06; P.chestX -= 0.04; }
    else { arm(s, CROSS); arm(-s, CROSS, 0, -0.08); P.headX = -0.16; P.pelvisZ += 0.05 * s; legs(0, 0.03, 0, 0.06); return -0.04; }
    leg(s, -0.18, 0.12, 0.06, 0.05); leg(-s, 0.28, 0.24, 0, 0.05);
    return 0.1;
  },
  scold(t, f, s) {
    const g = 0.4 + 0.6 * gate(O.T * 1.6), b = sin(O.T * 9.5) * g;
    O.amp = 0.4;
    arm(-s, HIP); arm(s, [1.05, 0.02, 0.24, 1.4], 0, 0.24 * b);
    P.headZ = 0.07 * sin(O.T * 4.4); P.headX = 0.08; P.pelvisZ -= 0.05 * s; leg(s, 0.1, 0.16, 0.06, 0.03);
    return 0.07;
  },
  laugh(t, f, s) {
    const b = abs(sin(O.T * 8.6)), d = gate(O.T * 0.95 + O.v * 5, 0.5);
    O.amp = 0;
    arm(s, BELLY); if (d > 0.5) arm(-s, [0.5, 0.1, 0.06, 0.3], 0.12 * b); else arm(-s, [1.22, 0.05, 0.12, 0.4], 0.05 * b);
    P.chestX += 0.08 * b; P.headX = mix(-0.3, 0.15, d) + 0.06 * b; P.headZ = 0.08 * sin(O.T * 1.4); legs(0.16 * d, 0.34 * d, 0.16 * d, 0.02);
    return mix(-0.07, 0.32, d);
  },
  wonder(t, f, s) {
    const w = sin(O.T * 0.75 + O.v * 6), k = smooth((t - 1.7) / 0.9) * (0.55 + 0.45 * sin(O.T * 1.4));
    O.amp = 0.5;
    if (O.kid > 0.3) { arm(s, [0.4, 0.05, 0.05, 0.3]); arm(-s, [0.4, 0.05, 0.05, 0.3]); legs(0.35, 0.6, 0.25, 0.03); P.headZ = 0.3 * w; P.headX = -0.2; return 0.42; }
    armMix(s, CHIN, [1.2, 0.05, 0.1, 0.35], k); arm(-s, CROSS);
    leg(s, 0.2, 0.15, 0, 0.02); leg(-s, -0.14, 0.12, 0.06, 0.02);
    P.headZ = 0.27 * w; P.headX = 0.05;
    return 0.16 + 0.06 * k;
  },
  shield(t, f, s) {
    if (O.v < 0.55) { arm(s, WIDE, 0.04 * sin(O.T * 1.7)); arm(-s, WIDE, 0.04 * sin(O.T * 1.7 + 1)); }
    else { arm(s, [1.32, -0.05, 0.16, 0.35], 0.05 * sin(O.T * 2.2)); arm(-s, [-0.6, 0, 0.5, 0.25]); P.chestY += 0.18 * s; }       // (one hand holding them back behind)
    legs(0.12, 0.28, 0.12, 0.17);
    P.headX = 0.1;
    return 0.09;
  },
  behind(t, f, s) {
    const k = gate(O.T * 1.1 + O.v * 6, 0.6);
    arm(s, [1.15, 0.22, 0.02, 0.95]); arm(-s, [1.0, 0.22, 0.05, 1.15]);          // (a fistful of whoever is in front)
    legs(0.38, 0.72, 0.32, 0.02);
    P.spineZ -= 0.26 * k * s; P.headZ = -0.14 * k * s; P.headX = mix(0.35, 0.02, k);
    return 0.16;
  },
  sob(t, f, s) {
    const b = max(0, sin(O.T * 5.6)) * (sin(O.T * 0.75) > -0.35 ? 1 : 0.3), v = O.v, down = f > 0.7 && v > 0.45 && O.old < 0.5;
    if (O.kid > 0.3 || v < 0.3) { arm(s, [1.42, 0.66, -0.1, 2.36], 0.06 * sin(O.T * 7)); arm(-s, [1.42, 0.66, -0.1, 2.36], -0.06 * sin(O.T * 7)); }       // fists in the eyes
    else if (v < 0.72) { arm(s, FACE, 0.03 * b); arm(-s, FACE, 0.03 * b); }
    else { arm(s, MOUTH); arm(-s, HUG); }
    if (down) kneel2(smooth(t / 0.8), 0.95); else legs(0.12, 0.28, 0.13, -0.02);
    P.headX = 0.44 + 0.08 * b; P.chestX += 0.13 + 0.07 * b;
    if (!O.busy) { P.shLZ += 0.05 * b; P.shRZ -= 0.05 * b; }
    return down ? 0.22 : 0.1;
  },
  drop(t, f, s) {
    // slowly, where they can see it: the free hand up, down, laid on the ground, and up again with both
    const a = smooth(t / 0.45), d = smooth((t - 0.45) / 0.55) * (1 - smooth((t - 1.3) / 0.65)), r = smooth((t - 1.35) / 0.65);
    armMix(-1, HANG, UP, a); armMix(1, [0.35, -0.1, 0.4, 0.3], [1.15, 0, 0.12, 0.1], d); if (r > 0) armMix(1, [0.6, 0, 0.2, 0.3], UP, r);
    legs(1.45 * d, 2.0 * d, 0.55 * d, 0.05);
    P.headX = 0.22 * d;
    return 0.5 * d;
  },
  kneel(t, f, s) {
    const k = smooth(t / 0.75), up = O.v < 0.72;
    kneel2(k, 0.06); if (up) { arm(s, NAPE); arm(-s, NAPE); } else { arm(s, UP); arm(-s, UP); }
    P.headX = 0.26; P.headZ = 0.06 * sin(O.T * 0.7);
    return 0.04 * k;
  },
  purse(t, f, s) {
    const out = smooth((t - 0.75) / 0.45), back = smooth((t - 2.0) / 0.4), dig = 0.1 * sin(O.T * 11) * (1 - out);
    arm(-s, HALF); if (back > 0) armMix(s, [1.35, 0, 0.06, 0.28], HALF, back); else armMix(s, POCKET, [1.35, 0, 0.06, 0.28], out, dig, dig);
    leg(s, 0.1, 0.16, 0.05, 0.03); leg(-s, -0.06, 0.08, 0.02, 0.03);
    P.headX = 0.16; P.headZ = -0.14 * s; P.chestY += 0.16 * s * out * (1 - back); O.amp = 1.7;
    return -0.03;
  },
  go(t, f, s) {
    arm(s, O.v < 0.5 ? HALF : UP); arm(-s, HALF);
    if (!O.moving) leg(-s, 0.14, 0.24, 0.1, 0.04);
    P.headX = 0.2; P.chestX += 0.06;
    return 0.04;
  },
  leave(t, f, s) {
    if (O.v < 0.5) { arm(s, [0.6, 1.05, -0.05, 1.75]); arm(-s, [0.55, 1.05, -0.05, 1.85]); } else if (!O.busy) { P.shLZ += 0.05; P.shRZ -= 0.05; P.elL += 0.25; P.elR += 0.25; }
    P.headX = 0.16; P.chestX += 0.07; P.headY = s * 0.9 * gate(O.T * 1.3 + O.v * 5, 1.2);
    return 0.05;
  },
  // ---- it is over
  relief(t, f, s) {
    const i = smooth(t / 0.9) * (1 - smooth((t - 1.1) / 0.8)), o = smooth((t - 1.1) / 0.8);        // a long breath in, and out
    O.amp = 0.6;
    if (O.v < 0.6) { arm(s, HEART); arm(-s, HANG); } else { arm(s, HIP); arm(-s, HIP); }
    legs(0.04 + 0.08 * o, 0.1 + 0.16 * o, 0.05 + 0.08 * o, 0.04);
    P.chestX += -0.16 * i + 0.16 * o; P.headX = -0.4 * i + 0.26 * o;
    if (!O.busy) { P.shLZ -= 0.1 * i; P.shRZ += 0.1 * i; }
    return -0.05 * i + 0.08 * o;
  },
  sag(t, f, s) {
    // bent over with their hands on their thighs, blowing
    const k = smooth(t / 0.55), b = sin(O.T * 6.4), h = smooth((t - 2.1) / 0.6);
    O.amp = 0.5;
    arm(s, [0.24, 0.04, 0.05, 0.12], 0.03 * b); arm(-s, [0.24, 0.04, 0.05, 0.12], 0.03 * b);
    legs(0.52 * k, 0.88 * k, 0.36 * k, 0.09);
    P.chestX += 0.06 * b; P.headX = mix(0.35, -0.35, h);
    return 1.0 * k;
  },
  brow(t, f, s) {
    const w = sin(O.T * 2.4), k = 1 - smooth((t - 1.6) / 0.4);
    armMix(s, HANG, [1.4, 0.45 + 0.35 * w, 0.02, 2.2], k); arm(-s, HANG); legs(0.04, 0.12, 0.05, 0.03);
    P.headX = 0.12 * k - 0.05; P.headY = 0.22 * w * k; P.headZ = 0.08 * sin(O.T * 3.6) * (1 - k);
    return -0.01;
  },
  sink(t, f, s) {
    // the legs go: down where they stand, sat on the ground with their knees up
    const k = smooth(t / 0.85), v = O.v;
    legs(2.32 * k, 2.2 * k, -0.12 * k, 0.05); O.dy = -0.3 * k;
    if (v < 0.62) { arm(s, [1.28, 0.2, 0.02, 1.15 + (v < 0.3 ? 0.9 : 0)]); arm(-s, [1.28, 0.2, 0.02, 1.15 + (v < 0.3 ? 0.9 : 0)]); P.headX = 0.42; return 0.3 * k; }
    arm(s, [-0.62, 0, 0.3, 0.12]); arm(-s, [-0.62, 0, 0.3, 0.12]); P.headX = -0.3 + 0.1 * sin(O.T * 1.3);
    return -0.3 * k;
  },
  shake(t, f, s) {
    // holding their hands up in front of them: look at that
    O.amp = 2.6;
    arm(s, [0.88, 0.22, -0.02, 1.42]); arm(-s, [0.82, 0.22, -0.02, 1.5]); legs(0.08, 0.2, 0.1, 0.02);
    P.headX = 0.42;
    return 0.06;
  },
  nervous(t, f, s) {
    const b = abs(sin(O.T * 7.5)) * gate(O.T * 1.1, -0.4);
    arm(s, [1.7, 0.25, 0.42, 2.45], 0.05 * sin(O.T * 5)); arm(-s, [0.6, -0.35, 0.28, 1.15], 0.08 * b, 0.2 * sin(O.T * 4.6));
    P.headZ = -0.14 * s; P.headX = -0.04 + 0.05 * b; P.chestX += 0.05 * b; P.pelvisZ += 0.05 * s;
    leg(-s, 0.1, 0.22, 0.1, 0.02);
    return 0.02;
  },
  shout(t, f, s) {
    const w = turn(3, 1.25), b = sin(O.T * 10.5);
    O.amp = 0.4;
    if (w === 0) { arm(s, [2.3, 0, 0.26, 1.0], 0.2 * b, 0.3 * b); arm(-s, FIST); } else if (w === 1) { arm(s, [1.3, 0.48, 0.06, 2.1]); arm(-s, [1.3, 0.48, 0.06, 2.1]); }
    else { arm(s, REACH, 0.08 * b); arm(-s, [0.3, -0.2, 0.4, 0.8]); }
    leg(s, -0.2, 0.14, 0.06, 0.04); leg(-s, 0.32, 0.26, 0, 0.04);
    P.headX = -0.16; P.chestX -= 0.03;
    return 0.16;
  },
  comfort(t, f, s) {
    const r = sin(O.T * 1.35);
    O.amp = 0.4;
    arm(s, [1.18, 0.85, 0.1, 1.15]); arm(-s, [0.85, 0.92, 0.1, 1.3], 0.14 * sin(O.T * 2.3)); legs(0.05, 0.12, 0.05, 0.03);
    P.headX = 0.32; P.headZ = 0.17 * s; P.pelvisZ += 0.05 * r; P.spineZ -= 0.05 * r;
    return 0.16;
  },
  cradle(t, f, s) {
    // down to a child's height, the arms round them
    const k = smooth(t / 0.5), r = sin(O.T * 1.35);
    O.amp = 0.4;
    kneel1(s, k); arm(s, [1.15, 0.8, 0.08, 1.2]); arm(-s, [0.95, 0.9, 0.08, 1.3], 0.14 * sin(O.T * 2.3));
    P.headX = 0.3; P.headZ = 0.17 * s; P.spineZ += 0.04 * r;
    return 0.3 * k;
  },
  pat(t, f, s) {
    // is there a hole in me? - both hands, everywhere
    const i = floor(t / 0.36), A = PATS[i % 5], B = PATS[(i + 2) % 5], b = 0.16 * abs(sin(O.T * 13)), end = smooth((t - 2.3) / 0.35);
    armMix(s, A, [0.88, 0.22, -0.02, 1.42], end, 0, b * (1 - end)); armMix(-s, B, [0.82, 0.22, -0.02, 1.5], end, 0, b * (1 - end));
    legs(0.12, 0.26, 0.12, 0.04);
    P.headX = 0.46; P.headZ = 0.14 * sin(O.T * 2.6); P.chestY += 0.12 * sin(O.T * 3.1);
    return 0.14;
  },
  // ---- it is on somebody else, or only there
  stare(t, f, s) {
    const v = O.v;
    if (v < 0.4) { arm(s, HEART); arm(-s, HANG); } else if (v < 0.7) { arm(s, MOUTH); arm(-s, [0.4, 1.15, 0, 1.7]); } else { arm(s, [0.15, 0, 0.12, 0.6]); arm(-s, [0.1, 0, 0.12, 0.5]); }
    leg(s, -0.08, 0.1, 0.03, 0.02); leg(-s, 0.1, 0.18, 0.07, 0.02);
    P.headX = -0.06; P.headZ = 0.08 * sin(O.T * 0.8);
    return v < 0.7 ? -0.05 : 0.07;
  },
  gasp(t, f, s) {
    const j = 1 - smooth((t - 0.1) / 0.5);
    arm(s, MOUTH); arm(-s, O.v < 0.6 ? MOUTH : HEART); leg(s, 0.22, 0.42, 0.18); leg(-s, -0.06, 0.12, 0.04);
    P.headX = -0.14 * j; P.chestX -= 0.05;
    return -0.06 - 0.12 * j;
  },
  protest(t, f, s) {
    const w = turn(3, 1.8), b = sin(O.T * 6.8);
    O.amp = 0.5;
    if (w === 0) { arm(s, REACH, 0.05 * b, 0.1); arm(-s, [0.45, -0.3, 0.55, 0.7]); } else if (w === 1) { arm(s, [0.95, -0.5, 0.7, 0.9], 0.18 * b); arm(-s, [0.95, -0.5, 0.7, 0.9], 0.18 * b); }
    else { arm(s, [1.3, -0.2, 0.25, 0.5], 0.12 * b); arm(-s, [1.25, -0.2, 0.25, 0.55], -0.12 * b); }
    leg(s, -0.2, 0.14, 0.06, 0.05); leg(-s, 0.3, 0.26, 0, 0.05);
    P.headX = -0.06; P.chestY += 0.1 * sin(O.T * 2.1);
    return 0.13;
  },
  pleadfor(t, f, s) {
    const w = turn(2, 2.4), b = sin(O.T * 7.6);
    if (w) { arm(s, [1.28, -0.12, 0.14, 0.38], 0.06 * b); arm(-s, [1.22, -0.12, 0.16, 0.42], 0.06 * b); } else { arm(s, CLASP, 0.2 + 0.12 * b); arm(-s, CLASP, 0.2 + 0.12 * b); }
    leg(s, 0.34, 0.6, 0.26, 0.03); leg(-s, 0.05, 0.4, 0.3, 0.03);
    P.headX = -0.16; P.headZ = 0.1 * sin(O.T * 1.9);
    return 0.2;
  },
  callout(t, f, s) {
    const w = turn(2, 1.15);
    O.amp = 0.5;
    if (w) { arm(s, [0.15, -0.2, 2.55, 0.35], 0, 0.4 * sin(O.T * 8.5)); arm(-s, [1.35, 0.5, 0.06, 2.15]); } else { arm(s, [1.35, 0.5, 0.06, 2.15]); arm(-s, [1.35, 0.5, 0.06, 2.15]); }
    P.headX = -0.2; P.headY = 0.5 * sin(O.T * 1.7); P.chestY += 0.2 * sin(O.T * 1.7); leg(s, -0.08, 0.1, 0.03, 0.04); leg(-s, 0.14, 0.14, 0.02, 0.04);
    return -0.02;
  },
  film(t, f, s) {
    O.prop = 'smartphone'; O.amp = 0.4;
    arm(1, [1.32, 0.2, 0.02, 0.85], 0.03 * sin(O.T * 0.9)); arm(-1, O.v < 0.6 ? [1.24, 0.32, 0, 0.95] : [0.3, 1.1, 0.02, 1.5]);
    P.chestY += 0.06 * sin(O.T * 0.7); P.headX = -0.02; leg(s, -0.1, 0.12, 0.04, 0.03); leg(-s, 0.12, 0.16, 0.04, 0.03);
    return -0.03;
  },
  admire(t, f, s) {
    const v = O.v, n = gate(O.T * 1.2 + v * 5, 0.6);
    O.amp = 0;
    if (v < 0.36) { arm(s, HIP); arm(-s, HIP); } else if (v < 0.7) { arm(s, CHIN); arm(-s, CROSS); } else { armMix(s, OPEN, [1.2, 0, 0.12, 0.45], n); arm(-s, [0.3, -0.2, 0.25, 0.8]); }
    leg(s, 0.2, 0.15, 0, 0.03); leg(-s, -0.12, 0.1, 0.05, 0.03);
    P.headZ = 0.2 * sin(O.T * 0.85); P.headX = 0.04 + 0.1 * n * sin(O.T * 7);
    return 0.15;
  },
  lead(t, f, s) {
    arm(s, [-0.5, -0.1, 0.28, 0.22]); arm(-s, [0.75, 0.1, 0.2, 1.1]);          // (a child's hand in the one behind)
    P.headX = 0.12; P.chestY -= 0.12 * s; P.headY = -0.7 * s * gate(O.T * 1.5, 1.0);
    return 0.12;
  },
  // ---- a shot
  jump(t, f, s) {
    const a = smooth(t / 0.07) * (1 - smooth((t - 0.22) / 0.25)), h = smooth((t - 0.3) / 0.2);
    O.quick = 2.4; O.dy = (O.short ? 1.2 : 1.7) * sin(PI * clamp(t / 0.26)) * (O.moving || O.busy ? 0 : 1);
    armMix(s, [0.85, -0.6, 0.75, 1.6], HEART, h); armMix(-s, [0.8, -0.6, 0.8, 1.5], [0.45, 0.2, 0.2, 1.3], h);
    legs(0.3 * a + 0.1, 0.65 * a + 0.24, 0.25 * a + 0.12, 0.03);
    P.headX = 0.22 * a - 0.08 * h; if (!O.busy) { P.shLZ -= 0.1 * a; P.shRZ += 0.1 * a; }
    return -0.12 * a - 0.03;
  },
  duck(t, f, s) {
    const k = smooth(t / 0.12), u = smooth((t - 1.0) / 0.4) * (0.7 + 0.3 * sin(O.T * 2));          // (and then a look over the arm)
    O.quick = 2; O.amp = 1.2;
    armMix(s, OVER, [1.9, 0.5, 0.12, 1.5], u); if (O.v < 0.6) armMix(-s, OVER, [1.5, 0.6, 0.05, 1.8], u); else arm(-s, [1.1, 0, 0.2, 0.3]);
    squat(0.72 * k, 0.05);
    P.headX = mix(0.55, -0.15, u); P.chestX += 0.08;
    return mix(0.5, 0.34, u) * k;
  },
  ears(t, f, s) {
    const k = smooth(t / 0.18);
    O.quick = 1.6;
    arm(s, EARS); arm(-s, EARS); legs(0.42 * k, 0.8 * k, 0.36 * k, 0.03);
    P.headX = 0.42; P.headZ = 0.08 * sin(O.T * 2.7); P.chestX += 0.1;
    return 0.32 * k;
  },
  lookout(t, f, s) {
    const w = sin(O.T * 1.75 + O.v * 6);
    arm(s, [0.62, 0.35, 0.12, 1.5]); arm(-s, [0.5, 0.25, 0.16, 1.3]); legs(0.28, 0.55, 0.25, 0.06);
    P.headY = 1.05 * w; P.chestY += 0.3 * w; P.headX = -0.04;
    return 0.14;
  },
  ready(t, f, s) {
    const w = sin(O.T * 1.4 + O.v * 6);
    O.amp = 0.2;
    arm(1, [-0.12, 0.05, 0.22, 0.62]); arm(-1, [0.72, 0.1, 0.22, 0.95]);          // (a hand at the holster)
    leg(1, -0.22, 0.36, 0.14, 0.07); leg(-1, 0.42, 0.46, 0.05, 0.07);
    P.headY = 0.5 * w; P.chestY += 0.12; P.headX = 0.04;
    return 0.12;
  },
  // ---- a moment's gesture over whatever they are at
  wary(t, f, s) {
    const k = smooth(t / 0.3);
    if (!O.moving) armMix(s, HANG, [0.55, 0.8, 0.02, 1.85], k);
    P.headX = (P.headX || 0) - 0.12 * k; P.headZ = 0.06 * s * k; P.chestX -= 0.03 * k;
    leg(s, -0.1 * k, 0.12 * k, 0.04 * k); leg(-s, 0.12 * k, 0.2 * k, 0.08 * k);
    return -0.08 * k;
  },
  jolt(t, f, s) {
    const k = smooth(t / 0.06) * (1 - smooth((t - 0.3) / 0.55)) * (0.6 + 0.4 * f);
    O.quick = 2.4; O.amp = 0;
    P.elL = max(P.elL, 1.1 * k); P.elR = max(P.elR, 1.2 * k); P.shLZ -= 0.22 * k; P.shRZ += 0.22 * k; P.shLX = mix(P.shLX, 0.35, k * 0.7); P.shRX = mix(P.shRX, 0.4, k * 0.7);
    P.headX = (P.headX || 0) + 0.38 * k; P.headZ = 0.14 * s * k; P.chestX += 0.12 * k;
    if (!O.moving && !O.busy) { P.knL -= 0.42 * k; P.knR -= 0.42 * k; P.hipLX += 0.22 * k; P.hipRX += 0.22 * k; P.anL += 0.2 * k; P.anR += 0.2 * k; }
    return 0.08 * k;
  },
  // ---- with somebody who has been hurt (ai/aftermath.py): the body of it.  The hands are put where they belong, on the other
  // one's body, once both have been posed (aid.js); what is said of the arms here is the way there, and what an arm with
  // nothing to do does
  rouse(t, f, s) {
    // on their knees by them: shaken by the shoulders, then a hand to the cheek, a look round for anybody - and again
    const k = smooth(t / 0.5), c = t % 3.1, j = c < 1.7 ? sin(O.T * 27) : 0, look = smooth((c - 2.5) / 0.2) * (1 - smooth((c - 2.95) / 0.15));
    O.amp = 0.3;
    kneel2(k, 0.72); arm(s, [1.15, 0.05, 0.08, 0.4], 0.05 * j); arm(-s, [1.15, 0.05, 0.08, 0.4], 0.05 * j);
    P.headX = mix(-0.12, -0.62, look); P.headY = 0.9 * s * look; P.headZ = 0.08 * sin(O.T * 2.1); P.chestY += 0.02 * j;
    return (0.86 + 0.015 * j) * k;
  },
  kneelby(t, f, s) {
    // a hand on them, the other on their own knee
    const k = smooth(t / 0.55), w = sin(O.T * 0.9 + O.v * 6), look = gate(O.T * 0.55 + O.v * 6, 1.6);
    O.amp = 0.4;
    kneel2(k, 0.62 + 0.3 * O.v);
    arm(s, [1.15, 0.05, 0.08, 0.4]); arm(-s, O.v < 0.45 ? [0.72, 0.25, 0.02, 0.75] : [0.5, 0.15, 0.02, 0.7]);
    P.headX = mix(-0.14, -0.6, look); P.headY = -0.8 * s * look; P.headZ = 0.12 * w; P.chestY -= 0.1 * s;
    return (0.72 + 0.03 * w) * k;
  },
  takeup(t, f, s) {
    // down by what lies there and over it, the one hand to the ground: on a knee, the other hand on the one that is up; on
    // their heels, that arm held out behind them; or, with the years, on both knees and leaning on that hand
    const v = O.v, k = smooth(t / (O.old > 0.5 ? 0.6 : 0.42)), got = O.part ? 0 : 1;
    O.amp = 0.3;
    armMix(s, HANG, [1.55, 0.05, 0.06, 0.1], k);
    // (they have it: the back straightens first, then they are up)
    if (got) { P.headX = -0.12; O.quick = 0.55; }
    if (O.old > 0.5) { kneel2(k, 0.75); armMix(-s, HANG, [1.35, 0.1, 0.14, 0.25], k); }
    else if (v < 0.62) { leg(-s, 1.55 * k, 1.95 * k, 0.4 * k, 0.12); leg(s, 0.32 * k, 2.3 * k, 1.1 * k, 0.05); armMix(-s, HANG, [0.95, 0.3, 0.06, 0.7], k); }
    else { squat(k, 0.16); armMix(-s, HANG, [-0.5, 0, 0.5, 0.35], k); }
    if (got) return (v < 0.62 || O.old > 0.5 ? 0.16 : 0.3) * k;
    P.headX = -0.15 * k; P.spineZ += 0.1 * s * k; P.chestY += 0.14 * s * k;
    return (v < 0.62 || O.old > 0.5 ? 0.92 : 0.8) * k;
  },
  scoop(t, f, s) {
    // something to throw, off the ground: bent right down, the one hand to it, and up again with it - the eyes back on whoever
    // it is for as soon as they can be
    const k = smooth(t / 0.36) * (1 - smooth((t - 0.5) / 0.4)), g = smooth((t - 0.1) / 0.2) * (1 - smooth((t - 0.44) / 0.2));
    O.amp = 0.2; O.quick = 2.2;
    leg(s, 1.35 * k, (O.short ? 2.5 : 2.35) * k, 0.75 * k, 0.1); leg(-s, (O.short ? 1.8 : 1.6) * k, (O.short ? 2.35 : 2.1) * k, 0.45 * k, 0.12);
    armMix(s, HANG, [1.5, 0.05, 0.05, 0.12], k); armMix(-s, HANG, [-0.55, 0, 0.42, 0.35], k);
    P.headX = mix(-0.75 * k, 0.12, g); P.chestY += 0.2 * s * k; P.spineZ += 0.06 * s * k;
    return 1.28 * k;
  },
  // ---- what has been spilt on the ground (ai/traces.py)
  trace(t, f, s) {
    // on a knee by it, two fingers to it; then up before their eyes, the thumb going over them - and a look along the way it leads
    const k = smooth(t / 0.5), up = smooth((t - 1.05) / 0.35), on = smooth((t - 2.35) / 0.4), r = up * (1 - on) * sin(O.T * 9);
    O.amp = 0.3;
    const TO = [1.42, 0.05, -0.2, 0.04], EYE = [1.02, 0.42, 0.02, 1.86], ON = [0.85, 0.15, 0.1, 0.85];
    if (O.old > 0.5) kneel2(k, 0.85); else { leg(-s, 1.8 * k, 2.1 * k, 0.3 * k, 0.16); leg(s, 0.95 * k, 2.5 * k, 1.1 * k, 0.06); }
    armMix(-s, HANG, [0.95, 0.3, 0.06, 0.7], k);
    if (up <= 0) armMix(s, HANG, TO, k); else if (up < 1) armMix(s, TO, EYE, up); else armMix(s, EYE, ON, on, 0.02 * r, 0.05 * r);
    P.headX = mix(mix(-0.12, 0.3, up), -0.42, on) * k; P.headY = mix(0.12 * s * up, 0.3 * s * sin(O.T * 0.9), on); P.headZ = 0.1 * s * up * (1 - on);
    P.spineZ += 0.1 * s * k * (1 - up); P.chestY += 0.14 * s * k * (1 - up);
    return mix(1.12, 0.3, up) * k;
  },
  scrub(t, f, s) {
    // on their knees over it, the weight on the one hand and the other going to and fro with the shoulder behind it; now and
    // then back on their heels for a breath, a forearm across the brow
    const k = smooth(t / 0.55), c = (t + O.v * 4) % 9.6, r = smooth((c - 7.2) / 0.45) * (1 - smooth((c - 8.8) / 0.5)), b = sin(O.T * 6.4) * (1 - r) * smooth((t - 0.5) / 0.3);
    O.amp = 0.1; O.quick = 1.5;
    kneel2(k, mix(0.5, 0.92, r));
    armMix(s, [1.7 + 0.26 * b, 0.12 + 0.12 * sin(O.T * 3.2), 0, 0.22 + 0.16 * b], [1.62, 0.7, 0.06, 2.2], r); armMix(-s, [1.65, 0.02, 0.16, 0.26], [0.5, 0.2, 0.05, 0.7], r);
    P.chestY += 0.12 * b * s; P.spineZ += 0.05 * s * (1 - r) * k; P.headX = mix(-0.12, 0.08, r) * k; P.headZ = 0.05 * b;
    return mix(1.6 + 0.05 * b, 0.16, r) * k;
  },
  wipe(t, f, s) {
    // the same at a wall: up and down it, a hand flat beside it
    const b = sin(O.T * 5.6), h = sin(O.T * 0.55 + O.v * 6), k = smooth(t / 0.4);
    O.amp = 0.2; O.quick = 1.4;
    armMix(s, HANG, [1.35 + 0.22 * h + 0.2 * b, 0.12, 0.04, 0.42 - 0.2 * b], k); armMix(-s, HANG, [1.2, 0, 0.18, 0.6], k);
    leg(s, -0.14, 0.12, 0.05, 0.04); leg(-s, 0.2, 0.28, 0.08, 0.04);
    P.headX = 0.1 - 0.2 * h; P.chestY += 0.1 * b * s;
    return 0.12 * k + 0.02 * b;
  },
  letsee(t, f, s) {
    // bent to it, the head on one side, then on the other
    const w = sin(O.T * 1.15 + O.v * 6);
    O.amp = 0.4;
    arm(s, [0.95, 0.35, 0.02, 1.0]); arm(-s, [0.85, 0.35, 0.05, 1.15]);
    P.headZ = 0.18 * w; P.chestY += 0.05 * w;
    return down(s, t, 0.4 + 0.05 * w) + 0.03 * w;
  },
  press(t, f, s) {
    // over it with their weight on their hands
    const k = smooth(t / 0.45), b = sin(O.T * 2.4);
    O.amp = 0.5;
    kneel2(k, 0.66); arm(s, [1.3, 0.22, -0.02, 0.12]); arm(-s, [1.3, 0.22, -0.02, 0.12]);
    P.headX = mix(-0.2, -0.5, gate(O.T * 0.7 + O.v * 6, 0.9)); P.headZ = 0.07 * sin(O.T * 1.3);
    return (0.92 + 0.035 * b) * k;
  },
  staunch(t, f, s) {
    // the same, on somebody who is standing (or down on a knee before them, if it is a leg)
    const b = sin(O.T * 2.4);
    O.amp = 0.5;
    arm(s, [1.0, 0.4, -0.02, 0.8]); arm(-s, [0.95, 0.4, 0, 0.9]);
    P.headZ = 0.1 * sin(O.T * 0.9) * s;
    return down(s, t, 0.32 + 0.03 * b) + 0.025 * b;
  },
  bind(t, f, s) {
    // winding it round, pulled tight every so often
    const k = smooth(t / 0.45), a = t * 5.2, tug = tight(t);
    O.amp = 0.3;
    kneel2(k, 0.72);
    arm(s, [1.0, 0.3, 0.02, 0.8], 0.06 * sin(a)); arm(-s, [1.0, 0.3, 0.02, 0.8]);
    P.headX = -0.08; P.headZ = 0.1 * sin(O.T * 0.8); P.chestY += (0.06 * sin(a) - 0.14 * tug) * s;
    return (0.78 - 0.05 * tug) * k;
  },
  dress(t, f, s) {
    const a = t * 6.6, tug = tight(t);
    O.amp = 0.3;
    arm(s, [0.95, 0.35, 0.02, 1.0], 0.06 * sin(a)); arm(-s, [0.9, 0.35, 0.05, 1.1]);
    P.headZ = 0.1 * sin(O.T * 0.8); P.chestY += (0.05 * sin(a) - 0.14 * tug) * s;
    return down(s, t, 0.36) - 0.04 * tug;
  },
  rub(t, f, s) {
    // some warmth into it, or some feeling
    const b = sin(O.T * 12.5);
    O.amp = 0;
    arm(s, [1.0, 0.25, 0.02, 0.9], 0.09 * b); arm(-s, [1.0, 0.25, 0.02, 0.9], -0.09 * b);
    P.headZ = 0.08 * sin(O.T * 1.4); P.chestY += 0.05 * b;
    return down(s, t, 0.32 - 0.24 * gate(O.T * 1.1 + O.v * 6, 0.8)) + 0.01 * b;
  },
  chafe(t, f, s) {
    // the same, on somebody lying down
    const k = smooth(t / 0.45), b = sin(O.T * 12.5);
    O.amp = 0;
    kneel2(k, 0.72); arm(s, [1.15, 0.2, 0, 0.5], 0.08 * b); arm(-s, [1.15, 0.2, 0, 0.5], -0.08 * b);
    P.headX = -0.1 - 0.35 * gate(O.T * 1.1 + O.v * 6, 0.8); P.headZ = 0.08 * sin(O.T * 1.4); P.chestY += 0.05 * b;
    return (0.8 + 0.012 * b) * k;
  },
  steadying(t, f, s) {
    // by the shoulder and the arm, and looking them in the face
    const w = sin(O.T * 1.3);
    O.amp = 0.2;
    arm(s, [1.25, 0.1, 0.1, 0.6]); arm(-s, [1.0, 0.1, 0.12, 0.8]); leg(s, 0.14, 0.18, 0.04, 0.03); leg(-s, -0.06, 0.1, 0.04, 0.03);
    P.headX = 0.1 + 0.08 * max(0, sin(O.T * 3.4)) * gate(O.T * 0.8); P.headZ = 0.14 * w; P.pelvisZ += 0.02 * w;
    return 0.09;
  },
  helpup(t, f, s) {
    // a hand down to them - and a pull, leaning back into it
    const d = smooth(t / 0.35) * (1 - smooth((t - 0.75) / 0.85)), pull = smooth((t - 0.7) / 0.3) * (1 - smooth((t - 1.35) / 0.4));
    O.quick = 1.4; O.amp = 0.2;
    legs(0.75 * d + 0.1, 1.15 * d + 0.18, 0.4 * d + 0.08, 0.07);
    arm(s, [1.25, 0.05, 0.08, 0.35], 0, 0.5 * pull); arm(-s, [0.85, 0.1, 0.12, 0.8]);
    P.headX = 0.32 * d + 0.06; P.chestX -= 0.1 * pull;
    return mix(0.05, 0.62, d) - 0.2 * pull;
  },
  holdhand(t, f, s) {
    // their hand in both of theirs
    const k = smooth(t / 0.55), r = sin(O.T * 1.2);
    O.amp = 0.5;
    kneel2(k, 0.82); arm(s, [0.9, 0.55, 0, 1.0]); arm(-s, [0.9, 0.55, 0, 1.0]);
    P.headX = 0.1 + 0.05 * r; P.headZ = 0.15 * s + 0.05 * r;
    return (0.48 + 0.04 * r) * k;
  },
  pulse(t, f, s) {
    // two fingers to the neck, and listening: not a breath of their own
    const k = smooth(t / 0.55), l = smooth((t - 0.7) / 0.4) * (1 - smooth((t - 2.9) / 0.4));
    O.amp = 0;
    kneel2(k, 0.7); arm(s, [1.2, 0.1, 0.06, 0.35]); arm(-s, [1.15, 0.15, 0.05, 0.45]);
    P.headX = mix(-0.1, -0.2, l); P.headZ = -0.38 * s * l; P.headY = 0.35 * s * l;
    return (0.9 + 0.08 * l) * k;
  },
  bowed(t, f, s) {
    const k = smooth(t / 0.7);
    O.amp = 0;
    armMix(s, HANG, [0.4, 0.86, 0.02, 1.02], k); armMix(-s, HANG, [0.38, 0.86, 0.02, 1.06], k); legs(0.02, 0.05, 0.02, 0.01);
    P.headX = 0.62 * k; P.chestX += 0.05 * k + 0.02 * sin(O.T * 1.1);
    return 0.05 * k;
  },
  // ---- and the one it is done to
  holdout(t, f, s) {
    // the arm held out for it, the other hand gripping it above the place; the face turned away - then they have to look
    const k = smooth(t / 0.45), away = 1 - gate(O.T * 0.8 + O.v * 6, -0.3), w = 0.035 * sin(O.T * 17) * smooth(1 - t / 6);
    O.amp = 0.8;
    armMix(s, HANG, [0.98, 0.12, 0.1, 0.62], k, w); armMix(-s, HANG, [0.5, 1.12, 0.02, 1.5], k);
    leg(s, -0.06, 0.1, 0.04, 0.03); leg(-s, 0.1, 0.18, 0.06, 0.03);
    P.headY = -0.7 * s * away * k; P.headX = mix(0.34, 0.05, away) * k; P.headZ = -0.12 * s * away * k; P.chestY -= 0.1 * s * k;
    return 0.02;
  },
  beheld(t, f, s) {
    // standing still for it: what is in the way held out of it
    const k = smooth(t / 0.4), p = O.part || 'chest', w = sin(O.T * 1.1 + O.v * 6), away = gate(O.T * 0.75 + O.v * 6, 0.4), back = O.face === 1;
    O.amp = 0.8;
    if (back && /thigh|shin|foot/.test(p)) {
      // (their back to whoever it is, looking down over the shoulder, and the leg given to them behind, as a horse does)
      const q = p[0] === 'l' ? -1 : 1;
      if (/thigh/.test(p)) leg(q, -0.06 * k, 0.12, 0.05, 0.05); else leg(q, 0.08 * k, (/foot/.test(p) ? 1.32 : 1.02) * k, -0.2 * k, 0.03);
      leg(-q, 0.04, 0.12, 0.05, 0.02); P.pelvisZ += 0.07 * q * k;
      arm(-q, [0.62, 0.2, 0.3, 0.6], 0.05 * w); arm(q, [0.2, -0.2, 0.42, 0.6]); P.headX = mix(0.3, 0.05, away); P.headY = 0.95 * q * (1 - away) * k * -1;
      return 0.16 * k;
    }
    if (/thigh|shin|foot/.test(p)) {
      // (the weight on the other leg, a hand on the shoulder of whoever is down there)
      const q = p[0] === 'l' ? -1 : 1;
      // (a foot, or a shin, put up on their knee)
      if (/thigh/.test(p)) leg(q, 0.36 * k, 0.34 * k, 0.05 * k, 0.05); else if (/foot/.test(p)) leg(q, 1.22 * k, 0.62 * k, 0.1 * k, 0.03); else leg(q, 1.1 * k, 0.8 * k, 0.12 * k, 0.03);
      leg(-q, -0.05, 0.08, 0.02, 0.02); P.pelvisZ += 0.07 * q * k;
      arm(-q, [0.85, 0.1, 0.1, 0.3]); arm(q, [0.35, -0.2, 0.3, 0.8]); P.headX = mix(0.52, 0.05, away); P.headY = -0.4 * q * away;
      return 0.12 * k;
    }
    if (p === 'head' || p === 'neck') {
      // the chin up, or the head held over; the hands do not know where to go
      arm(s, [0.42, 0.15, 0.1, 1.25], 0.05 * w); arm(-s, [0.38, 0.15, 0.12, 1.15], -0.05 * w); legs(0.05, 0.12, 0.05, 0.03);
      P.headX = -0.14 * k; P.headZ = 0.14 * s * k; P.chestX -= 0.03;
      return -0.03;
    }
    if (back || p === 'back' || p === 'buttocks') {
      arm(s, HEART); arm(-s, [0.55, 0.5, 0.05, 1.4]); legs(0.1, 0.22, 0.1, 0.03); P.headY = 0.95 * s * k; P.headX = 0.12; P.chestY += 0.16 * s;
      return 0.1 * k;
    }
    if (O.face > 1) {
      // (their side: the arm there is up out of the way, the hand behind their head)
      const q = O.face === 2 ? -1 : 1;
      armMix(q, HANG, NAPE, k, 0, 0.03 * w); arm(-q, [0.25, 0.1, 0.12, 0.7]); legs(0.05, 0.14, 0.06, 0.04);
      P.headY = -0.75 * q * (1 - away) * k; P.headX = mix(0.42, 0, away) * k; P.pelvisZ -= 0.04 * q * k; P.chestY += 0.08 * q * k;
      return -0.02 * k;
    }
    if (p === 'pelvis') { arm(s, [0.5, 0.75, 0.05, 1.2]); arm(-s, [0.1, -0.2, 0.4, 0.7]); } else { arm(s, [0.18, -0.3, 0.72, 0.95]); arm(-s, [0.1, -0.25, 0.68, 0.8]); }
    legs(0.05, 0.14, 0.06, 0.04);
    P.headX = mix(0.5, -0.12, away) * k; P.headY = 0.4 * s * away * k; P.chestX -= 0.06 * k;
    return -0.04 * k;
  },
  disapprove(t, f, s) {
    O.amp = 0;
    if (O.v < 0.6) { arm(s, CROSS); arm(-s, CROSS, 0, -0.08); } else { arm(s, HIP); arm(-s, HANG); }
    P.headZ = 0.09 * sin(O.T * 3.3); P.headX = 0.1; P.headY = 0.16 * sin(O.T * 3.3); P.pelvisZ += 0.05 * s;
    return -0.04;
  },
  // ---- a greeting, as each people gives it (sentient/life/culture.py hands): there, held a moment, and gone again
  wave(t, f, s) {
    const k = smooth(t / 0.28) * (1 - smooth((t - 1.5) / 0.4));
    O.amp = 0; armMix(s, HANG, [0.35, -0.5, 1.9, 0.75], k); if (s > 0) P.elR += 0.36 * k * sin(O.T * 11); else P.elL += 0.36 * k * sin(O.T * 11);
    P.headZ = 0.12 * s * k; P.pelvisZ += 0.05 * s * k; return -0.03 * k;
  },
  nod(t, f, s) {
    const k = smooth(t / 0.18) * (1 - smooth((t - 0.75) / 0.4)); O.amp = 0; P.headX = 0.34 * k; P.headY = 0.06 * s * k; P.chestX += 0.17 * k; return 0.2 * k;
  },
  salute(t, f, s) {
    // two fingers to the brow, and away
    const k = smooth(t / 0.24) * (1 - smooth((t - 0.95) / 0.3)), o = smooth((t - 0.8) / 0.25) * (1 - smooth((t - 1.1) / 0.4));
    O.amp = 0; O.quick = 1.3; armMix(s, HANG, [1.28, 0.1, 0.72, 2.12], k); if (o > 0) armMix(s, [1.28, 0.1, 0.72, 2.12], [1.3, -0.2, 0.75, 0.9], o); P.headX = -0.06 * k; legs(0.02, 0.04, 0.02, 0.0); return -0.04 * k;
  },
  heart(t, f, s) {
    // the hand to the heart, and the head bent over it
    const k = smooth(t / 0.4) * (1 - smooth((t - 1.6) / 0.45));
    O.amp = 0; armMix(s, HANG, HEART, k); armMix(-s, HANG, [0.05, -0.1, 0.22, 0.4], k); P.headX = 0.3 * k; P.headZ = 0.06 * s * k; P.chestX += 0.06 * k; return 0.12 * k;
  },
  fist(t, f, s) {
    // the fist against the breast, once, hard
    const k = smooth(t / 0.2) * (1 - smooth((t - 1.0) / 0.35)), b = t > 0.18 && t < 0.42 ? sin(((t - 0.18) / 0.24) * PI) : 0;
    O.amp = 0; O.quick = 1.6; armMix(s, HANG, [0.62, 1.0, 0, 1.9], k, 0.1 * b); P.chestX += -0.08 * k + 0.1 * b; P.headX = 0.12 * k; return -0.04 * k + 0.05 * b;
  },
  bow(t, f, s) {
    // both hands open, a little out from the sides, and down
    const k = smooth(t / 0.5) * (1 - smooth((t - 1.5) / 0.5));
    O.amp = 0; armMix(1, HANG, [0.12, -0.7, 0.42, 0.5], k); armMix(-1, HANG, [0.12, -0.7, 0.42, 0.5], k); P.headX = 0.34 * k; P.chestX += 0.12 * k; return 0.3 * k;
  },
  deepbow(t, f, s) {
    // hands to the thighs, a straight back, a count of one
    const k = smooth(t / 0.45) * (1 - smooth((t - 1.45) / 0.5));
    O.amp = 0; armMix(1, HANG, [0.5, 0.12, 0.02, 0.12], k); armMix(-1, HANG, [0.5, 0.12, 0.02, 0.12], k); P.headX = 0.16 * k; return 0.62 * k;
  },
  curtsy(t, f, s) {
    // one foot back, down on it, the arms out as if there were a skirt to hold (and there often is)
    const k = smooth(t / 0.45) * (1 - smooth((t - 1.35) / 0.5));
    O.amp = 0; leg(s, 0.5 * k, 0.62 * k, 0.14 * k, 0.02); leg(-s, -0.34 * k, 0.72 * k, 0.5 * k, -0.06); armMix(1, HANG, [0.02, -0.4, 0.72, 0.42], k); armMix(-1, HANG, [0.02, -0.4, 0.72, 0.42], k);
    P.headX = 0.26 * k; P.headZ = 0.1 * s * k; return 0.14 * k;
  },
  point(t, f, s) {
    O.amp = 0.6;
    arm(s, REACH, 0.05 * sin(O.T * 3)); arm(-s, O.v < 0.5 ? MOUTH : [0.3, 0.1, 0.2, 0.9]);
    leg(-s, 0.18, 0.2, 0.03, 0.02); P.chestY += 0.16 * s; P.headX = 0.02;
    return 0.05;
  },
};
// how somebody gets down to where another one is hurt who is still standing: on their feet for an arm or the chest, on their
// knees and sat back for a leg (head: how far they look down to it).  Returns how far that has them lean
function down(s, t, head) {
  const p = O.part || '', k = smooth(t / 0.5);
  if (/shin|foot/.test(p)) { kneel2(k, 0.92); O.low = true; P.headX = head - 0.3; return 0.42 * k; }
  if (/pelvis|buttocks|thigh/.test(p)) { kneel2(k, 0.78); O.low = true; P.headX = head - 0.1; return 0.2 * k; }
  leg(s, 0.14, 0.24, 0.08, 0.04); leg(-s, -0.02, 0.14, 0.08, 0.04); P.headX = p === 'head' || p === 'neck' ? 0.04 : head;
  return p === 'head' || p === 'neck' ? 0.02 : 0.1;
}
// (a bandage: wound, and every so often pulled tight)
export const tight = (t) => { const c = t % 2.7; return smooth((c - 2.15) / 0.16) * (1 - smooth((c - 2.45) / 0.2)); };
const PATS = [[0.6, 0.98, 0, 1.9], [0.36, 1.08, 0.05, 1.36], [0.05, 0.9, 0.2, 1.15], [0.45, 0.12, 0.05, 0.32], [0.9, 1.15, 0, 2.08]];
export const WEAPON_POSES = Object.keys(POSES).concat(['flat', 'dive']);

// o: {T their own clock, t seconds in it, f how frightened, s the side that leads (1 right, -1 left), v their own way of it (0..1), kid, old (0..1),
// moving, busy (at something with their hands: the head and the back only), part (where somebody is hurt: the poses of those who
// see to it)}; written back: dy (px), quick (how fast the body follows), prop (something in the right hand), low (down on a knee).
// Returns how far they lean.
export function weaponPose(p, name, o) {
  o.dy = 0; o.quick = 1; o.amp = 1; o.prop = null; o.low = false;
  const fn = POSES[name];
  if (!fn) return 0;
  P = p; O = o;
  const lean = fn(o.t, o.f, o.s) || 0;
  tremble(p, o);
  P = O = null;
  return lean;
}

// the fright itself: the hands shake (what the smoothing leaves of it is about a third), the breath comes short
function tremble(p, o) {
  const a = (o.f * o.f * 0.13 + max(0, o.f - 0.3) * 0.05) * o.amp, T = o.T, f = o.f;
  if (a > 0.004 && !o.busy) {
    p.shLX += a * sin(T * 33 + 1.3); p.shRX += a * sin(T * 31 + o.v * 9); p.elL += a * 1.2 * sin(T * 37); p.elR += a * 1.2 * sin(T * 35 + 2); p.shLZ += a * 0.4 * sin(T * 29); p.shRZ += a * 0.4 * sin(T * 27 + 1);
    p.headZ = (p.headZ || 0) + a * 0.3 * sin(T * 30 + 2); if (!o.moving) { p.knL += a * 0.5 * sin(T * 26); p.knR += a * 0.5 * sin(T * 28 + 1); }
  }
  p.chestX += 0.035 * f * o.amp * sin(T * (4.5 + 3 * f));
}

// Down on their front (u of the way: 0 standing .. 1 flat): onto the knees, onto the hands, and down - and back the same way.
// p is moved towards it; returns [lean, how far the whole of them has turned over (0..1)].
export function pronePose(p, u, o, lean) {
  o.quick = o.dive ? 2.6 : 1.5;
  const w = smooth(u / 0.22), k = smooth(u / 0.42), h = smooth((u - 0.22) / 0.33), r = smooth((u - 0.55) / 0.45), s = o.s;
  const to = (key, v, q = w) => { p[key] = mix(p[key] || 0, v, q); };
  const lg = 1.56 * k * (1 - r) + 0.03 + 0.42 * sin(Math.PI * r);        // (the feet lifted as the toes go over)
  to('hipLX', 0.04); to('hipRX', 0.04); to('knL', -lg); to('knR', -lg); to('anL', mix(1.05 * k, -1.35, r)); to('anR', mix(1.05 * k, -1.35, r)); to('hipLZ', -0.06); to('hipRZ', 0.06);
  // the hands: to the floor in front, then to the head with the elbows out on the ground (or stretched out before them, or
  // wrapped over it)
  const E = o.dive ? [0.45, -2.75, 2.86, 1.16] : o.v < 0.55 ? [0.42, -2.25, 2.36, 1.92] : [0.24, -1.6, 2.7, 0.31], F = [1.32, 0, 0.12, 0.15];
  for (const q of [1, -1]) {
    const n = q > 0 ? 'R' : 'L';
    to('sh' + n + 'X', mix(mix(HALF[0], F[0], h), E[0], r)); to('sh' + n + 'Y', mix(mix(HALF[1], F[1], h), E[1], r) * q); to('sh' + n + 'Z', mix(mix(HALF[2], F[2], h), E[2], r) * q);
    to('el' + n, mix(mix(HALF[3], F[3], h), E[3], r));
  }
  // the face to the ground, the chest a little off it (a head is thicker than a chest); now and then a look up at whoever it is
  const up = smooth((sin(o.T * 0.55 + o.v * 6.3) - 0.35 - o.f * 0.3) * 3) * (o.dive ? 0.4 : 1);
  to('headX', mix(mix(0.1, -0.62, h), mix(0.34, -0.3, up), r)); to('headY', 0.12 * s * r); to('headZ', 0); to('chestY', 0); to('chestZ', 0); to('spineZ', 0); to('pelvisY', 0); to('pelvisZ', 0); to('spineX', -0.12 * r);
  p.chestX = mix(p.chestX, -0.21 * r + 0.015 * sin(o.T * 6) * o.f, w);
  o.f > 0.3 && tremble(p, Object.assign(o, { amp: 0.6 }));
  return [mix(lean, 1.25 * h * (1 - r), w), r];
}

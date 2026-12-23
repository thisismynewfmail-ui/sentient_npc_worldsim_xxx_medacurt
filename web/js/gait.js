// The walk (person.js): where the legs are at each moment of a stride, so that a foot on the ground stays where it was put
// while the body passes over it - walking, running, crouched, backing away, stepping sideways, limping, turning on the spot.
//
// A stride is one turn of the phase (cycles). Each leg is planted for the first part of it (its duty: more than half,
// walking; about a quarter, running - so there is a moment with neither foot down) and is carried back under the body at
// exactly the body's own pace; then it is lifted and swung through, leaving and meeting the ground at the ground's speed.
// The right leg goes half a stride after the left. How long the steps are, and so how quick, follows from the speed against
// the length of the leg: a child takes many small ones. A hurt leg is put down for a shorter time and the body dips and
// hurries over it: a limp.
//
// Everything is in the root's frame, skin pixels (x the person's right, y up, z their back; the floor y = 0); the legs are
// solved to it from wherever the hips are (legTo), so the pelvis may sway, turn and roll without dragging the feet about.
// The same solver keeps the feet planted under a body that a blow rocks (weapons/reactions.js). No three.js here: plain
// numbers, so a Node harness can drive it alone.

const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };

// ------------------------------------------------------------------------------------------------- two-bone legs
// The hips: {x, y, z} and a quaternion {x, y, z, w} (their rotation in the root's frame).
function toHips(H, Q, x, y, z, out) {
  // the root's frame -> the hips' own: less their place, turned back by their rotation
  const vx = x - H.x, vy = y - H.y, vz = z - H.z, qx = -Q.x, qy = -Q.y, qz = -Q.z, qw = Q.w;
  const tx = 2 * (qy * vz - qz * vy), ty = 2 * (qz * vx - qx * vz), tz = 2 * (qx * vy - qy * vx);
  out[0] = vx + qw * tx + (qy * tz - qz * ty);
  out[1] = vy + qw * ty + (qz * tx - qx * tz);
  out[2] = vz + qw * tz + (qx * ty - qy * tx);
  return out;
}
function fromHips(H, Q, x, y, z, out) {
  const qx = Q.x, qy = Q.y, qz = Q.z, qw = Q.w;
  const tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x);
  out[0] = H.x + x + qw * tx + (qy * tz - qz * ty);
  out[1] = H.y + y + qw * ty + (qz * tx - qx * tz);
  out[2] = H.z + z + qw * tz + (qx * ty - qy * tx);
  return out;
}

// where a leg's foot is (the end of the shin), in the root's frame: side -1 left, 1 right; hip x and z, the knee's bend
export function footOf(B, H, Q, side, hx, hz, kn, out) {
  // in the hip joint's own frame before it turns: thigh down, shin turned about x by the knee
  const cy = -B.thighLen - B.shinLen * Math.cos(kn), cz = -B.shinLen * Math.sin(kn);
  // the hip's turn: about z, then about x (Euler XYZ with y = 0)
  const x1 = -cy * Math.sin(hz), y1 = cy * Math.cos(hz);
  return fromHips(H, Q, side * B.legX + x1, y1 * Math.cos(hx) - cz * Math.sin(hx), y1 * Math.sin(hx) + cz * Math.cos(hx), out);
}

const T3 = [0, 0, 0];
// turn a leg so its foot is at (x, y, z) in the root's frame: out = [hip x, hip z, knee]; returns how far short it fell
export function legTo(B, H, Q, side, x, y, z, out) {
  const t = toHips(H, Q, x, y, z, T3);
  const L1 = B.thighLen, L2 = B.shinLen;
  let tx = t[0] - side * B.legX, ty = t[1], tz = t[2];
  let D = Math.sqrt(tx * tx + ty * ty + tz * tz) || 0.001;
  const max = L1 + L2 - 0.02, min = Math.abs(L1 - L2) + Math.min(L1, L2) * 0.32;
  const short = Math.max(0, D - max);
  if (D > max || D < min) { const k = (D > max ? max : min) / D; tx *= k; ty *= k; tz *= k; D = D > max ? max : min; }
  const kn = -Math.acos(clamp((D * D - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1, 1));
  const cy = L1 + L2 * Math.cos(kn), cz = -L2 * Math.sin(kn);              // the foot from the hip, the leg hanging: (0, -cy, cz)
  const hz = Math.asin(clamp(tx / Math.max(0.01, cy), -0.95, 0.95));
  let hx = Math.atan2(tz, ty) - Math.atan2(cz, -cy * Math.cos(hz));
  while (hx > Math.PI) hx -= TAU;
  while (hx < -Math.PI) hx += TAU;
  out[0] = hx; out[1] = hz; out[2] = kn;
  return short;
}

// ------------------------------------------------------------------------------------------------- the stride
// one leg's foot along its travel (px, + ahead) and off the floor, at phase q (cycles) of a leg planted for D of it
// (kk: how high the heel is thrown up behind as it comes off, over and above the lift: an android's walk)
function footAt(q, D, F, lift, run, out, kk = 0) {
  q -= Math.floor(q);
  if (q < D) { const u = q / D; out[0] = F * (1 - 2 * u); out[1] = 0; out[2] = u; return out; }
  // through the air: leaving and meeting the ground at the ground's own speed (a cubic between), so nothing jerks
  const w = (q - D) / (1 - D), w2 = w * w, w3 = w2 * w;
  const m = Math.max(-2 * F * (1 - D) / D, -3.4 * F);
  out[0] = (2 * w3 - 3 * w2 + 1) * -F + (w3 - 2 * w2 + w) * m + (-2 * w3 + 3 * w2) * F + (w3 - w2) * m;
  out[1] = lift * Math.sin(Math.PI * Math.pow(w, run > 0.5 ? 0.78 : 0.9)) + (kk ? kk * Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(w, 0.62))), 1.35) : 0);
  out[2] = 1 + w;
  return out;
}

export class Gait {
  constructor() {
    this.ph = 0;            // cycles
    this.w = 0;             // how far the walk has the legs (0 standing .. 1)
    this.L = [0, 0, 0]; this.R = [0, 0, 0];             // each foot: along the travel, off the floor, 0..1 planted / 1..2 swinging
    this.footL = [0, 0, 0]; this.footR = [0, 0, 0];     // each foot in the root's frame
    this.h = 12; this.sway = 0; this.run = 0; this.rate = 0; this.F = 0; this.dip = 0;
  }

  // o: {f, r: metres a second forward and to the right, drop: skin px lower than standing (crouched), short: shorter steps
  // (0..1 of the usual), limpL, limpR: 0..1 how hurt each leg is, turn: how fast they turn on the spot (rad/s), weary: 0..1;
  // and of an android's (android/moves.js style): narrow: 0..1 how near to one line the feet are set down, kick: 0..1 the heel
  // thrown up behind, hips: how many times as far the weight goes over}
  step(dt, B, S, o) {
    const L = B.thighLen + B.shinLen, Lm = L * S;
    const f = o.f || 0, r = o.r || 0, sp = Math.sqrt(f * f + r * r);
    const vn = sp / Math.sqrt(9.81 * Math.max(0.12, Lm));            // the speed against the leg's own (1: about where one breaks into a run)
    const df = sp > 0.01 ? f / sp : 1, dr = sp > 0.01 ? r / sp : 0;
    const drop = Math.max(0, o.drop || 0);
    const run = this.run = df > 0.4 ? smooth((vn - 0.95) / 0.4) * (drop > 1.5 ? 0.4 : 1) : 0;
    const back = df < -0.3 ? Math.min(1, -df) : 0, side = Math.abs(dr);
    // how far a foot reaches ahead of the hip, and for how much of the stride it is down
    const A = 0.8 * (1 - Math.exp(-1.75 * vn));
    let F = L * lerp(Math.sin(A), 0.46, run) * (o.short || 1) * (1 - 0.28 * back);
    F = lerp(F, Math.min(F, L * 0.2), side);
    let D = lerp(0.62, 0.27, run) + 0.03 * back;
    const lim = Math.max(o.limpL || 0, o.limpR || 0);
    if (lim) { F *= 1 - 0.4 * lim; D = lerp(D, 0.62, lim * 0.8); }
    // the hips' height: over a planted leg, a little lower as both feet are down and apart - and in a run lowest over the
    // foot, highest in the air
    let hTop = L * lerp(0.985, 0.915, run) - drop - (o.weary || 0) * L * 0.02;
    const reach = Math.sqrt(Math.max(1, L * L - hTop * hTop)) + L * 0.16;
    if (F > reach) F = lerp(F, reach, 0.5);
    this.F = F;
    // the pace: the planted foot goes back under them just as fast as they go forward
    const turn = sp < 0.25 ? clamp(Math.abs(o.turn || 0) / 1.6) : 0;
    const rate = sp >= 0.12 ? (sp / S) * D / (2 * Math.max(0.6, F)) : turn * 1.7;
    this.rate = rate;
    this.ph += dt * rate;
    const DL = D * (1 - 0.34 * (o.limpL || 0)), DR = D * (1 - 0.34 * (o.limpR || 0));
    const lift = sp < 0.12 ? L * 0.06 : L * lerp(0.075 - 0.02 * back + 0.02 * side, 0.36, run);
    const st = sp < 0.12 ? 0 : 1, kk = (o.kick || 0) * st * (1 - side) * (1 - back) * L * lerp(0.25, 0.2, run) * Math.min(1, vn * 3), nw = (o.narrow || 0) * st * (1 - side);
    footAt(this.ph, DL, F * (DL / D) * st, lift * (1 - 0.35 * (o.limpL || 0)), run, this.L, kk * (1 - (o.limpL || 0)));
    footAt(this.ph + 0.5, DR, F * (DR / D) * st, lift * (1 - 0.35 * (o.limpR || 0)), run, this.R, kk * (1 - (o.limpR || 0)));
    // walking, lowest with both feet down and apart; running, lowest in the middle of a step and highest in the air
    const ds = L - Math.sqrt(Math.max(1, L * L - F * F));
    let h = hTop - (1 - run) * ds * 0.5 * (0.5 + 0.5 * Math.cos(2 * TAU * (this.ph - (D - 0.5) / 2)));
    if (run > 0) h -= run * (0.028 / S) * Math.cos(2 * TAU * (this.ph - D / 2));
    // a hurt leg taking the weight: they drop onto it, and off it again as quickly as they can
    let dip = 0;
    if (o.limpL && this.L[2] < 1) dip += o.limpL * Math.sin(Math.PI * this.L[2]);
    if (o.limpR && this.R[2] < 1) dip += o.limpR * Math.sin(Math.PI * this.R[2]);
    this.dip = dip;
    h -= dip * L * 0.055;
    this.h = h;
    // the weight over whichever foot is down
    const sL = this.L[2] < 1 ? Math.sin(Math.PI * this.L[2]) : 0, sR = this.R[2] < 1 ? Math.sin(Math.PI * this.R[2]) : 0;
    this.sway = (sR - sL) * B.legX * 0.22 * (1 - run * 0.5) * (sp >= 0.12 || turn ? 1 : 0) * (o.hips || 1);
    // sideways the feet part and close, never crossing: the leading foot works out to that side, the other comes after it
    const shift = side * F * 0.9;
    for (let sd = -1; sd < 2; sd += 2) {
      const P = sd < 0 ? this.L : this.R, foot = sd < 0 ? this.footL : this.footR;
      foot[0] = sd * B.legX * (1 - 0.18 * (o.fem || 0) * (1 - side)) * (1 - nw * (P[2] < 1 ? 1 : 1 - 0.6 * Math.sin(Math.PI * (P[2] - 1)))) + dr * (P[0] + (dr * sd > 0 ? shift : -shift));      // (one foot past the other: round it)
      foot[1] = P[1];
      foot[2] = -df * P[0];
    }
    return this;
  }

  // how far the left leg is ahead (-1..1): the arms swing against it
  ahead() { return Math.cos(TAU * this.ph); }
}

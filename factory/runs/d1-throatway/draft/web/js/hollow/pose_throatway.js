// pose_throatway.js - her pose in the Throatway's car: upright on the low padded seat, her back to the hull, the knees up
// and together, her soles on the slatted floor, a hand on each knee. What the ride does to her shows in the arms and the head:
//   curled (endure, shield) and in despair the hands close on the knees and the head goes down over them; counting (listen)
//   the hands lie still and the head leans back against the hull; wedging (resist) one hand is out against the hatch's edge,
//   and it gives as the hatch wins; calling and in panic the palms go to the hatch and the hull.
// The kind fills hold.hat (how far the hatch stands open, 0..1) and hold.mx (1 the hatch is on her right, -1 on her left: the
// Hub's blood gate). A pose module imports nothing but ./poses.js and says everything through ONE registerPose call.
import { SEATS, c01, flinch, kickEnv, registerPose } from './poses.js';

// the hatch's edge and the hull in HER SEAT'S FRAME, metres (x to her right, y up from the seat's surface, z to her back)
const EDGE = Object.freeze({ x: 0.47, y: 0.5, z: -0.24, drop: 0.16 });      // (where a hand on the closing hatch is; how far it gives)
const PALM = Object.freeze({ x: 0.44, y: 0.56, z: -0.2 });

// ---- a hand on a point: closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), after the torso
// is set. HAND[0..2]: the point for the grip, seat frame, metres; HAND[3]: how far the elbow stands out (rad). side -1 her
// left, 1 her right. HAND[4]: how far the grip stays from the point (m). (Typed arrays in and out: a computed number passed
// to a helper is boxed, and a pose allocates nothing per frame.)
const HAND = new Float64Array(5), KNEE = new Float64Array(2);
function reach(p, o, C, side) {
  const B = C.B, S = C.S;
  // the chest's frame: the spine leans by sx at the hips' top, the chest by cx more (> 0 is BACK), then turns by chestY
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, dy = HAND[1] / S - o.hipsY - B.hipsH - B.waistH * Math.cos(sx), dz = HAND[2] / S - B.waistH * Math.sin(sx);
  const y1 = dy * Math.cos(a) + dz * Math.sin(a), z1 = dz * Math.cos(a) - dy * Math.sin(a);
  const tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * (B.chestW + B.armW) / 2, ty = y1 - B.chestH + 1.5, tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  // the elbow for the distance; w: the grip from the shoulder with the arm not yet turned
  const A = B.upperArm - 1.5, L = B.lowerArm - 1.3, b = Math.sqrt(L * L + 0.09);
  const d2 = tx * tx + ty * ty + tz * tz, q = (d2 - A * A - b * b) / (2 * A * b);
  let e = Math.acos(q > 1 ? 1 : q < -1 ? -1 : q) - Math.atan2(0.3, L);
  if (e < 0.02) e = 0.02;
  if (e > 2.4) e = 2.4;
  const wy = -A - L * Math.cos(e) + 0.3 * Math.sin(e), wz = -L * Math.sin(e) - 0.3 * Math.cos(e);
  // the elbow out by z; what is left sideways is the forearm turned in or out about the upper arm (y); then x lifts it
  let z = side * HAND[3], y = 0, x2 = 0, y2 = 0;
  for (let i = 0; i < 6; i++) {
    x2 = tx * Math.cos(z) + ty * Math.sin(z); y2 = ty * Math.cos(z) - tx * Math.sin(z);
    const r = x2 / wz;
    if (r > -0.94 && r < 0.94) { y = Math.asin(r); break; }
    y = r > 0 ? 1.22 : -1.22;
    z += (x2 > 0 ? 1 : -1) * 0.1;                                     // too far to that side for the forearm alone
  }
  const zMax = side > 0 ? 0.62 : 0.12, zMin = side > 0 ? -0.12 : -0.62;       // (G9: the arms never wide, with room for the breath)
  z = z > zMax ? zMax : z < zMin ? zMin : z;
  const wx = wz * Math.sin(y), wc = wz * Math.cos(y);
  let x = Math.atan2(tz, y2) - Math.atan2(wc, wy);
  if (x < -Math.PI) x += 2 * Math.PI; else if (x > Math.PI) x -= 2 * Math.PI;
  x = x < -0.55 ? -0.55 : x > 2.5 ? 2.5 : x;
  // where the grip really comes, back in the chest's frame: the miss
  const gy = wy * Math.cos(x) - wc * Math.sin(x), gz = wy * Math.sin(x) + wc * Math.cos(x);
  const ex = wx * Math.cos(z) - gy * Math.sin(z) - tx, ey = wx * Math.sin(z) + gy * Math.cos(z) - ty, ez = gz - tz;
  HAND[4] = Math.sqrt(ex * ex + ey * ey + ez * ez) * S;
  if (side < 0) { p.shLX = x; p.shLY = y; p.shLZ = z; p.elL = e; } else { p.shRX = x; p.shRY = y; p.shRZ = z; p.elR = e; }
}

// the low seat, knees up: the hips a little over the seat's surface, the soles on the floor SEATS.capsule.h below it, `d` metres
// forward of the hips - the thighs and shins solved for her own legs. KNEE: where her knees are now (y, z, seat frame, metres)
function kneesUp(p, C, o, d) {
  const B = C.B, S = C.S, T = B.thighLen, L = B.shinLen;
  o.hipsY = 0.04 / S + B.legD * 0.3;
  const h = o.hipsY + (SEATS.capsule.h + 0.012) / S, z = d / S;
  let D = Math.sqrt(h * h + z * z);
  const most = (T + L) * 0.985;
  if (D > most) D = most;
  const f = Math.atan2(z, h), c1 = (T * T + D * D - L * L) / (2 * T * D), c2 = (L * L + D * D - T * T) / (2 * L * D);
  const a = f + Math.acos(c1 > 1 ? 1 : c1 < -1 ? -1 : c1), s = f - Math.acos(c2 > 1 ? 1 : c2 < -1 ? -1 : c2);
  p.hipLX = a; p.hipRX = a; p.knL = s - a; p.knR = s - a; p.anL = -s * 0.9; p.anR = -s * 0.9; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
  KNEE[0] = (o.hipsY - T * Math.cos(a)) * S; KNEE[1] = -T * Math.sin(a) * S;
}

registerPose('throatway', {
  seat: 'capsule', seatH: SEATS.capsule.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = h.m, mx = h.mx < 0 ? -1 : 1;
    kneesUp(p, C, o, 0.29);
    const down = m === 'endure' || m === 'shield' || m === 'despair' || m === 'doze' || m === 'claustro', deep = m === 'despair' ? 1 : 0;
    const out = m === 'resist' || m === 'struggle' || m === 'break', palms = m === 'panic' || m === 'terror' || m === 'call' || m === 'plead';
    // 1. the back: against the hull, or bent over the knees
    p.spineX = (p.spineX || 0) - (down ? 0.12 + 0.05 * deep : -0.05) - 0.05 * C.sa; p.chestX = (p.chestX || 0) - (down ? 0.12 + 0.06 * deep : 0) - 0.04 * C.sa;
    p.headX = (p.headX || 0) + (down ? 0.1 : m === 'listen' || m === 'count' ? -0.12 : 0) + 0.1 * C.sa;
    p.chestY = -mx * (out ? 0.1 : palms ? 0.05 : 0) + 0.07 * C.sg * Math.sin(C.t * 2.2 + C.ph);
    p.chestX -= 0.012 * Math.sin(C.t * 6.2832 * (palms ? 0.45 : out ? 0.42 : m === 'doze' ? 0.17 : 0.25) + C.ph);
    // 2. the hands
    const ky = KNEE[0] * 0.86 + 0.095, kz = KNEE[1] * 0.8, w = Math.sin(C.t * 1.7 + C.ph), w2 = Math.sin(C.t * 2.1 + C.ph + 2);
    HAND[3] = down ? 0.26 : 0.14;
    // (the hand on the hatch's side)
    if (out) { const give = c01(1 - c01(h.hat)); HAND[0] = mx * EDGE.x; HAND[1] = EDGE.y - EDGE.drop * give + 0.012 * w; HAND[2] = EDGE.z; HAND[3] = 0.3; }
    else if (palms) { HAND[0] = mx * PALM.x; HAND[1] = PALM.y + 0.03 * w * C.sg; HAND[2] = PALM.z; HAND[3] = 0.3; }
    else if (down) { HAND[0] = mx * 0.12; HAND[1] = ky + 0.01; HAND[2] = kz - 0.05; }
    else { HAND[0] = mx * 0.195; HAND[1] = ky + 0.025 * C.sg * (w > 0 ? w : 0); HAND[2] = kz; }
    reach(p, o, C, mx);
    // (the other: on her knee, or held under the first; in panic it comes up against the hull too)
    HAND[3] = down ? 0.26 : 0.14;
    if (m === 'panic' || m === 'terror') { HAND[0] = -mx * PALM.x; HAND[1] = PALM.y - 0.06 + 0.03 * w2 * C.sg; HAND[2] = PALM.z; HAND[3] = 0.3; }
    else if (down) { HAND[0] = -mx * 0.12; HAND[1] = ky + 0.04; HAND[2] = kz - 0.03; }
    else { HAND[0] = -mx * 0.195; HAND[1] = ky + 0.025 * C.sg * (w2 > 0 ? w2 : 0); HAND[2] = kz; }
    reach(p, o, C, -mx);
    // 3. what happens round her: the launch and the docking press her into the seat, a startle, a cry elsewhere
    const l = kickEnv(h, 'launch', 0.3, 0.8, 1.2), d = kickEnv(h, 'dock', 0.1, 0.1, 0.8);
    p.headX = (p.headX || 0) - 0.12 * l + 0.14 * d; p.chestX -= 0.03 * d;
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    // 4. her head: to the hatch while it is open, or while she wants it to be
    if (out || palms || m === 'watch') p.headY = (p.headY || 0) - mx * 0.35;
  },
  head: 0.7,
  gallery: [
    { seat: 'capsule', hold: { m: 'watch', hat: 1, mx: 1 }, label: 'the hatch open' },
    { seat: 'capsule', hold: { m: 'endure', hat: 0, mx: 1 }, label: 'curled, riding' },
    { seat: 'capsule', hold: { m: 'listen', hat: 0, mx: 1 }, label: 'counting the floors' },
    { seat: 'capsule', hold: { m: 'resist', sg: 0.6, hat: 0.5, mx: 1 }, s: { expr: ['determined', 0.6] }, label: 'a hand against the hatch' },
    { seat: 'capsule', hold: { m: 'panic', sg: 1, hat: 0, mx: 1 }, s: { expr: ['scared', 0.7] }, label: 'palms to the hull' },
  ],
  checks(T) {
    const r = T.pose({ k: 'throatway', m: 'watch', hat: 1, mx: 1 });
    const out = [[Math.abs(r.gx) < 0.05 && r.lie < 0.01, 'throatway: she sits upright, not leaned back, not lying (' + r.gx.toFixed(3) + ')']];
    out.push([HAND[4] < 0.02, 'throatway: her hand lies on her knee (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    out.push([KNEE[0] > 0.17, 'throatway: her knees are up, ' + KNEE[0].toFixed(2) + ' m over the seat']);
    return out;
  },
});

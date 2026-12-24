// pose_inmost.js - her pose in the Inmost Heart: reclined on a couch of bone as in a dentist's chair, clothed, her knees bent,
// both soles on the ribbed plate before it and a hand on each of its two palm rests - at every height: her legs and arms are
// solved for her own bones. Nothing holds her but the two bands at her wrists, and those only read. Kept: she lies still, her
// eyes shut, breathing slowly, her lips moving when she counts or talks herself down. Afraid or watching: her head turns toward
// the landing and the shaft, side to side.
import { SEATS, seat, flinch, kickEnv, registerPose } from './poses.js';

const TAU = Math.PI * 2;
const LEAN = 0.26, SL = Math.sin(LEAN), CL = Math.cos(LEAN);
// What the couch's model must match, in HER SEAT'S FRAME, upright, in metres (x to her right, y up from the seat, z to her back):
// the middle of a palm rest's top surface, and where both ankles stand on the foot plate
export const REST = Object.freeze({ x: 0.33, y: 0.39, z: -0.17 });
export const FOOT = Object.freeze({ y: -0.18, z: -0.385 });

// ---- a hand on a point: the closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), after the
// torso is set. HAND[0..2]: the grip's point in the pose's own (leaned) frame, metres; HAND[3]: how far the elbow stands out
// (rad). side -1 her left, 1 her right. HAND[4]: how far the grip stays from the point (m)
const HAND = new Float64Array(5);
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
// (a grip lies this far over what the hand lies on: half the hand's thickness and its forward dip, her skin px)
const PALM = 0.7;
// the point in HAND, given in the upright seat's frame, turned into the leaned one about her seated hips
function aim(C, o) {
  const piv = o.hipsY * C.S, d = HAND[1] - piv, z = HAND[2];
  HAND[1] = piv + d * CL + z * SL; HAND[2] = z * CL - d * SL;
}
const LEG = new Float64Array(1);        // how far her soles stay from the plate (m)

registerPose('inmost', {
  seat: 'couch', seatH: SEATS.couch.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = h.m, t = C.t, ph = C.ph, B = C.B, S = C.S;
    seat(p, B, o, C.px); o.look = false;
    // her legs: thigh and shin from the hips to the plate, whatever their length
    const T = B.thighLen, L = B.shinLen, dy = FOOT.y / S - o.hipsY, dz = -FOOT.z / S, D0 = Math.sqrt(dy * dy + dz * dz), D = D0 > (T + L) * 0.999 ? (T + L) * 0.999 : D0;
    const al = Math.atan2(dy, dz), th = al + Math.acos((T * T + D * D - L * L) / (2 * T * D)), sh = al - Math.acos((L * L + D * D - T * T) / (2 * L * D));
    LEG[0] = (D0 - D) * S;
    p.hipLX = Math.PI / 2 - LEAN + th; p.hipRX = p.hipLX; p.knL = sh - th; p.knR = p.knL;
    p.hipLZ = -0.03; p.hipRZ = 0.03;
    const g = C.sg;
    p.chestY = 0.08 * g * Math.sin(t * 1.9 + ph);
    let tap = 0;
    if (m === 'calm' || m === 'endure' || m === 'sag' || m === 'doze') {
      // at rest: the eyes closed; holding on, a hand opens and closes on the rest in the time of her counting
      o.lids = 0;
      if (m === 'endure') { o.talk = Math.max(o.talk, 0.25); tap = 0.012 * (0.5 + 0.5 * Math.sin(t * 0.25 * TAU + ph)); }
      p.headX = (p.headX || 0) + (m === 'sag' ? 0.16 : 0.04);
    } else if (m === 'panic' || m === 'watch' || m === 'listen') {
      p.headY = (p.headY || 0) + (m === 'listen' ? 0.12 : 0.3) * Math.sin(t * 0.2 * TAU + ph);
      p.headX = (p.headX || 0) + 0.12;
    } else if (m === 'despair') { p.headY = (p.headY || 0) + 0.34; p.headX = (p.headX || 0) + 0.18; }
    // her hands on the rests; she strains, the bands give and follow: they come up off them a little, first one, then the other
    const y = REST.y + (B.armD * 0.5 + PALM) * S, wL = Math.sin(t * 2.1 + ph), wR = Math.sin(t * 1.8 + ph + 2);
    let up = wL > 0 ? g * wL : 0;
    HAND[0] = -REST.x; HAND[1] = y + tap + 0.07 * up; HAND[2] = REST.z + 0.05 * up; HAND[3] = 0.16; aim(C, o); reach(p, o, C, -1);
    up = wR > 0 ? g * wR : 0;
    HAND[0] = REST.x; HAND[1] = y + 0.07 * up; HAND[2] = REST.z + 0.05 * up; HAND[3] = 0.16; aim(C, o); reach(p, o, C, 1);
    if (C.md.talk) p.headY = (p.headY || 0) + 0.2 * C.side;
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.5,
  recline: LEAN,
  gallery: [
    { seat: 'couch', hold: { m: 'endure' }, label: 'keeping still' },
    { seat: 'couch', hold: { m: 'panic', sg: 0.7 }, s: { expr: ['scared', 0.7] }, label: 'afraid' },
    { seat: 'couch', hold: { m: 'watch' }, label: 'watching the landing' },
  ],
  checks(T) {
    const r = T.pose({ k: 'inmost', m: 'calm' });
    return [[Math.abs(r.gx - LEAN) < 0.01 && r.lie < 0.01, 'inmost: reclined on the couch, never lying (' + r.gx.toFixed(3) + ')'],
      [HAND[4] < 0.01, 'inmost: her palm lies on its rest (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)'],
      [LEG[0] < 0.005, 'inmost: her soles stand on the plate (off by ' + (LEG[0] * 1000).toFixed(1) + ' mm)']];
  },
});

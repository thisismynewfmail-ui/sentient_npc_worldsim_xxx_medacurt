// pose_ganglion.js - her pose at the Ganglion: upright in the narrow seat grown into the knot, legs together, a palm on each of
// the two contact plates, the head left free under the threads that rest on it. The plates are where the model draws them
// (kind_ganglion.js reads PLATE), so hand and plate never part. What moves her is her own state: worn she sinks a little
// forward, fighting she lifts one palm and then the other, a spark coming in turns her head, a scream takes it back.
import { SEATS, seat, flinch, kickEnv, registerPose } from './poses.js';

// the middle of a palm lying on its plate, in HER SEAT'S FRAME (metres: x to her right, y up from the seat's surface, z to
// her back), and how far under it the plate's face lies
export const PLATE = Object.freeze({ x: 0.33, y: 0.39, z: -0.24, under: 0.085 });

// where a unit's hand works on the knot, in the MODEL's frame: the rod in its cradle, the junction's claw. One side wall of the
// place stands at x 0.5 or -0.5, whichever: both points lie inside that, before the knot's brow
export const HANDS = Object.freeze({ restart: Object.freeze([0.391, 2.246, -0.532]), rejoin: Object.freeze([-0.391, 2.246, -0.532]) });

// ---- a hand on a point -----------------------------------------------------------------------------------------------
// The closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), solved after the torso is set.
// HAND[0..2]: the point for the middle of the hand, seat frame, metres; HAND[3]: how far the elbow stands out (rad). side -1
// her left, 1 her right. Writes p.sh?X/Y/Z and p.el?; HAND[4]: how far the hand stays from the point (m). (A Float64Array in
// and out: a computed number passed to a helper is boxed, and a pose allocates nothing per frame.)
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

registerPose('ganglion', {
  seat: 'seatN', seatH: SEATS.seatN.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold;
    seat(p, C.B, o, C.px);
    // worn out she sinks a little forward and lets the head go; fighting she turns from side to side against the threads' pull
    p.spineX -= 0.07 * C.sa; p.chestX -= 0.05 * C.sa;
    p.chestY = 0.1 * C.sg * Math.sin(C.t * 2.2 + C.ph);
    p.headX = (p.headX || 0) + 0.1 * C.sa;
    // the hands: on the plates; struggling, now one palm comes up off its plate and is drawn back, now the other
    const wL = Math.sin(C.t * 1.8 + C.ph), wR = Math.sin(C.t * 1.6 + C.ph + 2.2);
    HAND[3] = 0.0;                                                   // (elbows in: there is rock at one side of her)
    let off = wL > 0 ? C.sg * wL : 0;
    HAND[0] = -PLATE.x; HAND[1] = PLATE.y + 0.08 * off; HAND[2] = PLATE.z + 0.06 * off;
    reach(p, o, C, -1);
    off = wR > 0 ? C.sg * wR : 0;
    HAND[0] = PLATE.x; HAND[1] = PLATE.y + 0.08 * off; HAND[2] = PLATE.z + 0.06 * off;
    reach(p, o, C, 1);
    // an order arriving: a small turn of the head, as at a name called in another room
    const s = kickEnv(h, 'sig', 0.12, 0.1, 0.6);
    if (s > 0) { p.headY = (p.headY || 0) + 0.2 * s * C.side; p.headX -= 0.06 * s; }
    // the scream through the nerve: her head goes back against the spine-plate and stays there while it lasts (her own voice is not in it)
    const k = kickEnv(h, 'scream', 0.15, 2.0, 0.8);
    if (k > 0) { p.headX -= 0.42 * k; p.chestX += 0.05 * k; p.elL += 0.12 * k; p.elR += 0.12 * k; }
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.3 * C.side;
  },
  head: 0.5,
  gallery: [
    { seat: 'seatN', hold: { m: 'engaged', sg: 0, sa: 0 }, label: 'carrying orders' },
    { seat: 'seatN', hold: { m: 'defiant', sg: 0.4, sa: 0, kick: 'scream', ka: 0.6 }, s: { expr: ['angry', 0.8] }, label: 'the scream' },
    { seat: 'seatN', hold: { m: 'drift', sg: 0, sa: 0.9 }, label: 'near the end of a shift' },
  ],
  checks(T) {
    const r = T.pose({ k: 'ganglion', m: 'engaged' });
    const out = [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'ganglion: she sits upright, not leaned back, not lying (' + r.gx.toFixed(3) + ')']];
    out.push([HAND[4] < 0.012, 'ganglion: her palm lies on its plate (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    const free = Object.values(HANDS).every((q) => Math.abs(q[0]) + 0.08 < 0.5 && q[2] < -0.45);
    out.push([free, 'ganglion: a unit works in the open whichever side of the seat is rock']);
    return out;
  },
});

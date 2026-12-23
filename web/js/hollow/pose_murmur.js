// pose_murmur.js - her pose in the Murmur Conduit: seated upright under the sounding shell, both hands on the arms' ends, her mouth to
// the horn. The horn stands before her and a little to her left, lower than her mouth: speaking she bends to it, silent she
// holds her chin up and away from it, listening she turns an ear to the wall the veins run into, resting she leans back.
//   the kind's side:  seats: [[SEAT.x, SEAT.y, SEAT.z, 0]], pose: 'murmur'; the server's hold: cw (the shell is up), rs (at rest)
import { c01, seat, flinch, kickEnv, registerPose } from './poses.js';

// Where the model and the pose meet. SEAT: her place in the machine's frame (the server's Kind.body_at is the same); GRIP: the
// arms' ends under her palms, in HER SEAT'S frame (x to each side, y over the seat, z before her)
export const SEAT = Object.freeze({ x: -0.14, y: 0.64, z: -0.22 });
export const GRIP = Object.freeze({ x: 0.3, y: 0.46, z: -0.3 });

// ---- a hand on a point -----------------------------------------------------------------------------------------------
// Closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), after the torso is set. HAND[0..2]:
// the point for the GRIP (the middle of the closed hand), seat frame, metres; HAND[3]: how far the elbow stands out (rad).
// side -1 her left, 1 her right. Writes p.sh?X/Y/Z and p.el?; HAND[4]: how far the grip stays from the point (m).
// (A Float64Array in and out: a computed number passed to a helper is boxed, and a pose allocates nothing per frame.)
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

registerPose('murmur', {
  seat: 'throne', seatH: 0.62, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = h.m, rest = c01(h.rs), up = c01(h.cw), shut = m === 'silence', ear = m === 'listen' || m === 'hush';
    seat(p, C.B, o, C.px);
    // the torso: bent to the horn while she speaks (forward is negative), straight and closed when she will not, back at rest
    const to = shut || rest > 0.5 || ear ? 0 : 1;
    p.spineX += 0.03 - 0.07 * to - 0.05 * C.sa + 0.03 * rest;
    p.chestX -= 0.05 * to + 0.06 * C.sa;
    p.chestY = 0.12 * C.sg * Math.sin(C.t * 2.3 + C.ph) + (ear ? 0.08 : 0);
    // the head: down and a little left, to the bell; away from it in silence; turned to the wall when the halls are heard
    p.headX = (p.headX || 0) + 0.1 * to - (shut ? 0.1 : 0) - 0.12 * rest - 0.08 * up;
    p.headY = (p.headY || 0) + (ear ? 0.3 : 0.1 * to - (shut ? 0.26 : 0));
    p.headZ = (p.headZ || 0) + (ear ? 0.05 : 0);
    // the hands, last: on the arms' ends. Fighting she pulls one and then the other a little way off (the claws give no more)
    const wL = Math.sin(C.t * 2.1 + C.ph), wR = Math.sin(C.t * 1.8 + C.ph + 2.2);
    // (a word that matters lifts two fingers' breadth of her right hand: her own rhythm, never the machine's)
    const say = C.md.talk && !shut ? 0.012 * (0.5 + 0.5 * Math.sin(C.t * 1.35 + C.ph)) : 0;
    let off = wL > 0 ? C.sg * wL : 0;
    HAND[3] = 0.12;
    HAND[0] = -GRIP.x; HAND[1] = GRIP.y + 0.03 * off; HAND[2] = GRIP.z + 0.03 * off;
    reach(p, o, C, -1);
    off = wR > 0 ? C.sg * wR : 0;
    HAND[0] = GRIP.x; HAND[1] = GRIP.y + say + 0.03 * off; HAND[2] = GRIP.z + 0.03 * off;
    reach(p, o, C, 1);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    // her voice: nothing at all in silence or at rest, else what the mode or the server says she is saying
    if (shut || rest > 0.5) o.talk = 0;
    else if (C.md.talk && !(o.talk > 0.4)) o.talk = 0.4;
  },
  head: 0.8,
  gallery: [
    { seat: 'throne', hold: { m: 'speak' }, label: 'giving the words' },
    { seat: 'throne', hold: { m: 'silence' }, s: { expr: ['angry', 0.4] }, label: 'giving none' },
    { seat: 'throne', hold: { m: 'listen' }, label: 'the halls answer' },
    { seat: 'throne', hold: { m: 'calm', rs: 1 }, label: 'resting' },
    { seat: 'throne', hold: { m: 'struggle', sg: 1 }, s: { expr: ['scared', 0.7] }, label: 'pulling away' },
  ],
  checks(T) {
    const r = T.pose({ k: 'murmur', m: 'speak' }), miss = HAND[4];
    const out = [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'murmur: she sits upright, not lying (' + r.gx.toFixed(3) + ')']];
    out.push([miss < 0.01, 'murmur: her hand lies on the end of the arm (off by ' + (miss * 1000).toFixed(1) + ' mm)']);
    T.pose({ k: 'murmur', m: 'struggle', sg: 1 });
    out.push([HAND[4] < 0.01, 'murmur: pulling, it leaves the arm by no more than the cuff gives (' + (HAND[4] * 1000).toFixed(1) + ' mm from its aim)']);
    return out;
  },
});

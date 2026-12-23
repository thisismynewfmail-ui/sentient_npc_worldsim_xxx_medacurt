// pose_orchard.js - her pose at the Replenishment Orchard: leaned back on a couch, a forearm on each rest, feet on the rail.
import { recline, flinch, kickEnv, registerPose } from './poses.js';

// The couch's rests in HER SEAT'S FRAME, metres (x to her right, y up from the seat, z to her back): kind_orchard.js REST
export const HANDS = Object.freeze({ x: 0.34, y: 0.375, z: -0.17 });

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

registerPose('orchard', {
  seat: 'couch', seatH: 0.55, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, sg = C.sg, sa = C.sa, t = C.t, ph = C.ph;
    recline(p, C.B, o, C.px, 0.52, 0.2, 0.7);
    // tired she sinks into it: the head rolls to one side, the shoulders let go
    p.headY = (p.headY || 0) + 0.22 * sa * C.side; p.headX = (p.headX || 0) + 0.08 * sa;
    // she pulls at the line: the left arm draws back against its cuff, the shoulders turn with it, she looks at it
    let w = 0, k = 0;
    if (sg > 0.01) {
      w = Math.sin(t * 1.7 + ph); w = w > 0 ? sg * w : 0;
      p.chestY += 0.1 * w;
      p.headY += 0.3 * sg; p.headX -= 0.08 * sg;
    }
    // now and then, about once in three quarters of a minute, her right hand lifts toward the line, and thinks better of it
    if (sg < 0.2) {
      const q = Math.sin(t * 0.134 + ph);
      k = q > 0.93 ? (q - 0.93) / 0.07 : 0; p.headY += 0.14 * k;
    }
    HAND[3] = 0.1;
    HAND[0] = -HANDS.x; HAND[1] = HANDS.y + 0.05 * w; HAND[2] = HANDS.z + 0.09 * w;
    reach(p, o, C, -1);
    HAND[0] = HANDS.x - 0.12 * k; HAND[1] = HANDS.y + 0.12 * k; HAND[2] = HANDS.z - 0.02 * k;
    reach(p, o, C, 1);
    if (C.md.talk) p.headY += 0.42 * C.side;               // (to the next couch, across the roots)
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.9, recline: 0.52,
  gallery: [
    { seat: 'couch', hold: { m: 'doze', sa: 0.6 }, s: { expr: ['calm', 0.6] }, label: 'calm: under the fruit' },
    { seat: 'couch', hold: { m: 'refuse', sg: 1 }, s: { expr: ['angry', 0.7] }, label: 'fighting: pulling at the line' },
  ],
  checks(T) {
    const r = T.pose({ k: 'orchard', m: 'rest' }), z = T.pose({ k: 'orchard', m: 'refuse', sg: 1 }, 4);
    return [[Math.abs(Math.abs(r.gx) - 0.52) < 0.03 && r.lie < 0.01, 'orchard: she leans back 0.52 on her couch and does not lie (' + r.gx.toFixed(3) + ')'],
      [Math.abs(Math.abs(z.gx) - 0.52) < 0.03 && z.lie < 0.01, 'orchard: pulling at the line she stays on it (' + z.gx.toFixed(3) + ')']];
  },
});

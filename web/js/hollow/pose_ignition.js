// pose_ignition.js - her pose at the Spark Gallery: upright on her pedestal, legs together, a hand on each side of the
// globe before her. When the arc goes up the spire she starts: arms and head only, never the knees.
//   the kind's side:  seats: her soles, on the pedestal's top (kind_ignition.js), pose 'ignition', no hx (the arc is a kick).
import { stand, flinch, kickEnv, registerPose } from './poses.js';

// The globe in HER FRAME, metres (x to her right, y up from her soles, z to her back: she faces -z). kind_ignition.js draws
// its globes from these numbers, so hand and glass never part. The same place for everybody: a tall woman's arms hang lower
// to it, a short one's lie higher.
export const GLOBE = Object.freeze({ y: 0.94, z: -0.46, r: 0.23 });
// where a grip rests on it: low on its near side, left and right (a direction from its middle, unit) - higher up, a short
// woman's forearms would lie through it. OFF: the grip is the MIDDLE of a hand, its palm this much nearer the glass; the
// taller she is, the steeper her hand comes to it, and the less of it stands between
const NX = 0.66, NY = 0.33, NZ = 0.68, OFF = 0.12, TALL = 0.03;

// ---- a hand on a point (the closed form of the handbook's demo) ------------------------------------------------------
// HAND[0..2]: the point for the GRIP, her frame, metres; HAND[3]: how far the elbow stands out (rad); HAND[4]: the miss (m).
// side -1 her left, 1 her right.  A Float64Array in and out: a pose allocates nothing.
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

registerPose('ignition', {
  seatH: 0, origin: 'floor',
  pose(p, o, C) {
    const h = C.hold, sg = C.sg, sa = C.sa;
    stand(p);
    // her soles stay where they are: whoever fights it twists from side to side over them, whoever tires droops a little
    p.chestX = (p.chestX || 0) - 0.05 - 0.05 * sa;
    p.spineX = (p.spineX || 0) - 0.03 - 0.05 * sa;
    p.chestY = 0.13 * sg * Math.sin(C.t * 2.3 + C.ph);
    p.headX = (p.headX || 0) - 0.12 + 0.1 * sa;
    // the hands, last: on the glass; fighting, she plucks one off it, then the other, and it comes back
    const wL = Math.sin(C.t * 1.9 + C.ph), wR = Math.sin(C.t * 1.6 + C.ph + 2.3);
    let off = wL > 0 ? sg * wL : 0;
    const rr = GLOBE.r + OFF - TALL * (C.S < 0.0525 ? 0 : C.S > 0.0585 ? 1 : (C.S - 0.0525) / 0.006);
    HAND[3] = 0.1;
    HAND[0] = -rr * NX; HAND[1] = GLOBE.y + rr * NY + 0.06 * off; HAND[2] = GLOBE.z + rr * NZ + 0.05 * off;
    reach(p, o, C, -1);
    off = wR > 0 ? sg * wR : 0;
    HAND[0] = rr * NX; HAND[1] = GLOBE.y + rr * NY + 0.06 * off; HAND[2] = GLOBE.z + rr * NZ + 0.05 * off;
    reach(p, o, C, 1);
    // the crack of the arc, a cry, a start: a flinch and no sag (audit E3)
    flinch(p, kickEnv(h, 'jolt', 0.06, 0.12, 0.5));
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.3 * C.side;
  },
  head: 0.9,
  gallery: [
    { hold: { m: 'endure' }, label: 'hands on the globe' },
    { hold: { m: 'panic', sg: 0.5 }, s: { expr: ['scared', 0.7] }, label: 'afraid of the strike' },
    { hold: { m: 'struggle', sg: 1 }, s: { expr: ['angry', 0.6] }, label: 'plucking her hands off it' },
  ],
  checks(T) {
    const r = T.pose({ k: 'ignition', m: 'endure' }), miss = HAND[4];
    const out = [[Math.abs(r.gx) < 0.01 && Math.abs(r.gz) < 0.01 && r.lie < 0.01, 'ignition: she stands upright (' + r.gx.toFixed(3) + ', ' + r.gz.toFixed(3) + ')']];
    out.push([miss < 0.01, 'ignition: her hand lies on the globe (off by ' + (miss * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});

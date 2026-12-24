// pose_thorn.js - her pose in the Fever Thorn's lap: seated and leaned back into the fork of the tree, her forearms on two
// rib rests, her feet on the root-rail.  What the tree does to her shows here and nowhere else on her: a fever (hold.tmp,
// 0..1 of 1.5 C) makes her hands shake, then her head roll, then her lids sink and her mouth run on.
//   the kind's side: seats [[0, SEATS.couch.h, 0, 0]], pose 'thorn'; the server's snap (or KIND.hx) gives {tmp}.
import { SEATS, TAU, c01, recline, flinch, kickEnv, registerPose } from './poses.js';

export const LEAN = 0.42;                              // how far the fork leans back (rad); kind_thorn.js turns the back by it

// Where her hands lie on the two rib rests, in HER SEAT'S FRAME (metres; x to her right, y up from the seat, z to her back):
// kind_thorn.js grows its ribs through the same points, so a short woman's hand and a tall one's come to the same bone.
export const REST = Object.freeze({ x: 0.34, y: 0.235, z: 0.0 });
// Where her soles stand on the root-rail, in the same frame: her knees come up as far as her legs are long.
export const SOLE = Object.freeze({ y: -0.075, z: -0.59 });

// ---- a hand on a point -----------------------------------------------------------------------------------------------
// Closed form for her arm (shoulder turned Z, X, Y; the elbow bends about X), after the torso is set: folk/model.js's, whose
// shoulder sits a little lower and nearer (B.grip: how far her grip lies up her forearm), or person.js's own. HAND[0..2]:
// the point for the GRIP (the middle of the closed hand) in the seat's frame, turned back here by the lean of the fork;
// HAND[3]: how far the elbow stands out (rad); HAND[4]: how far the grip stays from the point (m). side -1 her left, 1 her
// right. (A Float64Array in and out: a computed number passed to a helper is boxed, and a pose allocates nothing per frame.)
const HAND = new Float64Array(5);
function reach(p, o, C, side) {
  const B = C.B, S = C.S;
  // the chest's frame: the spine leans by sx at the hips' top, the chest by cx more (> 0 is BACK), then turns by chestY
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, hy = HAND[1] / S - o.hipsY, hz = HAND[2] / S;
  const dy = hy * CL + hz * SL - B.hipsH - B.waistH * Math.cos(sx), dz = hz * CL - hy * SL - B.waistH * Math.sin(sx);
  const y1 = dy * Math.cos(a) + dz * Math.sin(a), z1 = dz * Math.cos(a) - dy * Math.sin(a);
  const folk = B.grip > 0, tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * ((B.chestW + B.armW) / 2 - (folk ? 0.05 : 0)), ty = y1 - B.chestH + (folk ? 1.62 : 1.5), tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  // the elbow for the distance; w: the grip from the shoulder with the arm not yet turned
  const A = B.upperArm - 1.5, L = B.lowerArm - (folk ? B.grip : 1.3), b = Math.sqrt(L * L + 0.09);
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
const PALM = 0.7;                                     // half her hand's thickness more than her arm's, skin px
const CL = Math.cos(LEAN), SL = Math.sin(LEAN);

// ---- her soles on the rail: the thigh raised and the knee bent for the legs she has (the fork's lean carries both of them back)
function stand(p, o, C) {
  const B = C.B, S = C.S, T = B.thighLen, K = B.shinLen, f = -SOLE.z / S, h = o.hipsY - SOLE.y / S;
  let d = Math.sqrt(f * f + h * h); if (d > (T + K) * 0.985) d = (T + K) * 0.985;
  const a = (T * T + d * d - K * K) / (2 * T * d), b = (T * T + K * K - d * d) / (2 * T * K);
  p.hipLX = p.hipRX = Math.PI / 2 - LEAN - Math.atan2(h, f) + Math.acos(a > 1 ? 1 : a < -1 ? -1 : a);
  p.knL = p.knR = Math.acos(b > 1 ? 1 : b < -1 ? -1 : b) - Math.PI;
}

registerPose('thorn', {
  seat: 'couch', seatH: SEATS.couch.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, f = c01(h.tmp), t = C.t, ph = C.ph;
    recline(p, C.B, o, C.px, LEAN, 0.2, 0.75);
    stand(p, o, C);
    p.spineX -= 0.08 * C.sa + 0.1 * C.sg; p.chestX -= 0.05 * C.sa;       // worn out: she sinks forward a little; fighting: her back comes off the scutes
    p.chestY = 0.1 * C.sg * Math.sin(t * 2.6 + ph);                     // fighting the thorns: shoulder after shoulder
    // the forearms along the rests; pulling away, one arm and then the other lifts off its rest and comes back
    const l = C.sg * Math.max(0, Math.sin(t * 2.6 + ph)), r = C.sg * Math.max(0, Math.sin(t * 2.6 + ph + 2.6));
    const top = REST.y + (C.B.armD * 0.5 + PALM) * C.S - (C.S < 0.052 ? (0.052 - C.S) * 2.8 : 0);   // (a short arm comes down on the rib more steeply)
    HAND[3] = 0.16;
    HAND[0] = -REST.x + 0.03 * l; HAND[1] = top + 0.12 * l; HAND[2] = REST.z + 0.08 * l; reach(p, o, C, -1);
    HAND[0] = REST.x - 0.03 * r; HAND[1] = top + 0.12 * r; HAND[2] = REST.z + 0.08 * r; reach(p, o, C, 1);
    // the fever: a tremor past 37.6, the head rolling past 37.8, half-lidded and talking past 37.9
    if (f > 0.4) {
      const q = Math.sin(t * 38 + ph) * 0.015 * f;
      p.elL += q; p.elR -= q; p.chestX -= q * 0.4;
    }
    if (f > 0.55) p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.12 * TAU + ph);
    if (f > 0.6) {
      if (!(o.talk >= 0.3)) o.talk = 0.3;
      if (!(o.lids <= 0.4)) o.lids = 0.4;
    }
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.8, recline: LEAN,
  gallery: [
    { seat: 'couch', hold: { m: 'endure', tmp: 0 }, label: 'waiting for the thorns' },
    { seat: 'couch', hold: { m: 'fever', tmp: 0.87 }, s: { expr: ['sad', 0.4] }, label: '38.3 C' },
    { seat: 'couch', hold: { m: 'struggle', sg: 1, tmp: 0 }, s: { expr: ['scared', 0.7] }, label: 'pulling her arms away' },
  ],
  checks(T) {
    const a = T.pose({ k: 'thorn', m: 'endure', tmp: 0 }), off = HAND[4], b = T.pose({ k: 'thorn', m: 'endure', tmp: 1 });
    return [[off < 0.01, 'thorn: her hand lies on its rest (off by ' + (off * 1000).toFixed(1) + ' mm)'], [Math.abs(a.gx - LEAN) < 0.03 && a.lie < 0.01, 'thorn: she leans back ' + a.gx.toFixed(3) + ' rad into the fork, not lying'],
      [Math.abs(b.gx - a.gx) < 0.01, 'thorn: a fever moves her hands and head, never her place']];
  },
});

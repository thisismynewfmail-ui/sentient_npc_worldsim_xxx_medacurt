// pose_demo.js - her pose at the made-up DEMO device: seated upright, a hand on each of two palm plates that rise and
// fall. A pose module imports nothing but ./poses.js and says everything through ONE registerPose call.
//   the kind's side:  seats: [[0, SEATS.seatN.h, 0, 0]], pose: 'demo', and each frame hx() fills {pu}: how far up the
//   plates are now (0..1). The snapshot's hold wins over hx; the crowd's figures get the same hx, but always sg 0.
import { SEATS, c01, seat, flinch, kickEnv, registerPose } from './poses.js';

// The plates' TOP SURFACE in HER SEAT'S FRAME, in metres (x to her right, y up from the seat's surface, z to her back: she
// faces -z). Export what the model must match: the kind draws its plates from the same numbers, so hand and plate never part.
// (0.34: the tallest woman's thighs reach 0.28 over the seat; a plate 3 cm thick fits between them and her palm.)
export const PLATE = Object.freeze({ x: 0.27, y: 0.34, z: -0.3, rise: 0.06 });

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
// A hand LIES ON a surface when its grip is this far over it (her skin px): half the hand's thickness and its forward dip.
// (her hands are the forearm's own box, 0.16-0.2 m thick: a grip put ON the surface sinks the hand through it)
const PALM = 0.7;

registerPose('demo', {
  // ---- for the people gallery only (nothing in the game reads these three)
  seat: 'seatN', seatH: SEATS.seatN.h, origin: 'seat',
  // ---- her pose: called once per posed woman and frame. p: joint targets (rad), o: her carriage, C: the context
  pose(p, o, C) {
    const h = C.hold;
    // 1. the body: hips on the seat (the origin of this pose is the seat's surface), knees bent, legs together
    seat(p, C.B, o, C.px);
    // 2. her state: worn out she slumps a little forward (spineX + chestX < 0 is forward), fighting she turns from side
    //    to side. C.sg, C.sa are 0..1 already; C.ph is her own phase, so a row never moves in step
    p.spineX -= 0.1 * C.sa; p.chestX -= 0.06 * C.sa;
    p.chestY = 0.14 * C.sg * Math.sin(C.t * 2.4 + C.ph);
    p.headX = (p.headX || 0) + 0.12 * C.sa;
    // 3. the hands, last (they are solved from the torso as it now stands): on the plates wherever the plates are. An
    //    extra may be missing (a far machine, the gallery): c01(undefined) is 0, the plates down
    const y = PLATE.y + PLATE.rise * c01(h.pu) + (C.B.armD * 0.5 + PALM) * C.S;
    const wL = Math.sin(C.t * 1.9 + C.ph), wR = Math.sin(C.t * 1.7 + C.ph + 2.2);
    HAND[3] = 0.1;
    // (struggling she pulls a hand off its plate, now one, now the other: the target itself lifts and comes back to her)
    let off = wL > 0 ? C.sg * wL : 0;
    HAND[0] = -PLATE.x; HAND[1] = y + 0.09 * off; HAND[2] = PLATE.z + 0.07 * off;
    reach(p, o, C, -1);
    off = wR > 0 ? C.sg * wR : 0;
    HAND[0] = PLATE.x; HAND[1] = y + 0.09 * off; HAND[2] = PLATE.z + 0.07 * off;
    reach(p, o, C, 1);
    // 4. what happens round her: a startle, an arc nearby, another's cry - a flinch of the arms and head, never the knees
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    // 5. talking (plead, call, talk): toward her neighbour in the row
    if (C.md.talk) p.headY = (p.headY || 0) + 0.3 * C.side;
  },
  head: 0.8,                 // how much of the mode's own head motion this pose lets through (1: all)
  // recline: 0.3,           // leaned back about the seated hips (hold.rc wins, 0..0.65); her pose is then in the leaned frame
  // lying: true,            // or (hold) => bool: only a pose that says so may lie (o.lie = 1)
  // speed: 0.6,             // walking in place, m/s (hold.sp wins), or (hold) => m/s; then o.follow = true
  // shut: true,             // never an open-mouthed face in the crowd
  // ---- the people gallery's rows: one per look worth a picture (hx extras are NOT composed there: name them here)
  gallery: [
    { seat: 'seatN', hold: { m: 'endure', pu: 0 }, label: 'plates down' },
    { seat: 'seatN', hold: { m: 'struggle', sg: 1, pu: 1 }, s: { expr: ['scared', 0.7] }, label: 'plates up, pulling away' },
  ],
  // ---- numbers the suite can check: [[ok, what], ...]. T.pose(hold, secs) poses a live woman (1.67 m)
  checks(T) {
    const r = T.pose({ k: 'demo', m: 'endure', pu: 1 });
    const out = [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'demo: she sits upright, not leaned back, not lying (' + r.gx.toFixed(3) + ')']];
    out.push([HAND[4] < 0.005, 'demo: her hand lies on its plate at the top of the stroke (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});

// The Reckoning Lattice (WP-D6.1; CLIENT 5.3, 6.21): her pose on a throne of the ring.  Upright, her hands on two palm plates,
// her eyes open on something that is not in the room, a slow nod to a count nobody hears, her lips moving without a sound.
import { SEATS, c01, seat, flinch, kickEnv, gaze, registerPose } from './poses.js';

// the palm plates in HER SEAT'S frame, metres (x to her right, y from the seat's surface, z to her back): kind_lattice.js draws
// them, and the padded bands over her wrists, from these numbers
export const PALM = Object.freeze({ x: 0.27, y: 0.48, z: -0.3 });

// how far the soles hang under the seat's surface for a woman of 1.67 m (metres)
const REST = -0.238;

// ---- a hand on a point -----------------------------------------------------------------------------------------------
// Closed form for the arm of person.js's figure and of folk/model.js's (B.grip tells which: the hand's and the shoulder's own
// places) - the shoulder turned Z, X, Y, the elbow about X -, after the torso is set. HAND[0..2]:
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
  const tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * ((B.chestW + B.armW) / 2 - (B.grip ? 0.05 : 0)), ty = y1 - B.chestH + (B.grip ? 1.62 : 1.5), tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  // the elbow for the distance; w: the grip from the shoulder with the arm not yet turned
  const A = B.upperArm - 1.5, L = B.lowerArm - (B.grip || 1.3), b = Math.sqrt(L * L + 0.09);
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

registerPose('lattice', {
  seat: 'throne', seatH: SEATS.throne.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, t = C.t, ph = C.ph, sa = C.sa, sg = C.sg, ache = c01(h.hp) * 2.5;          // (hp: the ache the ring has put in her head, 0..0.4)
    seat(p, C.B, o, C.px);
    // her soles on the one rail whatever her height: the thighs slope down a little for short legs, up for long ones (half of
    // the way: the rest is skirt's room over the seat), the shins stay as they were
    const cs = (o.hipsY - C.B.shinLen * Math.cos(0.05) - (REST / C.S)) / C.B.thighLen, a0 = Math.acos(0.0707 + 0.5 * ((cs > 0.24 ? 0.24 : cs < -0.1 ? -0.1 : cs) - 0.0707));
    p.hipLX = a0; p.hipRX = a0; p.knL = 0.05 - a0; p.knR = 0.05 - a0;
    // upright; tired or aching she sinks a little forward (forward is negative); arguing, she turns her shoulders from side to side
    p.spineX += 0.03 - 0.13 * sa - 0.05 * ache; p.chestX -= 0.07 * sa;
    p.chestY = 0.1 * sg * Math.sin(t * 1.9 + ph);
    // (arms too short for the plates: she leans to them a little)
    const near = (0.355 - (C.B.upperArm - 1.5 + C.B.lowerArm - (C.B.grip || 1.3)) * C.S) * 4.5;
    p.spineX -= near < 0 ? 0 : near > 0.14 ? 0.14 : near;
    // the hands lie on the plates; now and then a finger's count: one hand lifts a finger's breadth and comes down
    const c = Math.sin(t * 1.7 + ph), lift = c > 0.6 ? (c - 0.6) * 0.03 : 0;
    const wL = Math.sin(t * 1.9 + ph), wR = Math.sin(t * 1.6 + ph + 2.1);
    HAND[3] = 0.1;
    HAND[0] = -PALM.x; HAND[1] = PALM.y + lift + (wL > 0 ? 0.012 * sg * wL : 0); HAND[2] = PALM.z;
    reach(p, o, C, -1);
    HAND[0] = PALM.x; HAND[1] = PALM.y + (wR > 0 ? 0.012 * sg * wR : 0); HAND[2] = PALM.z;
    reach(p, o, C, 1);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    // the nod of someone counting (0.4 Hz), her head heavier as it aches
    p.headX = (p.headX || 0) + 0.05 * Math.sin(t * 2.513 + ph) + 0.12 * ache + 0.1 * sa;
    if (C.md.talk) p.headY = (p.headY || 0) + 0.35 * C.side;                                     // (a word to the woman beside her)
    else if (h.m === 'defiant') p.headY = (p.headY || 0) + 0.16 * C.side * (0.5 + 0.5 * Math.sin(t * 0.7 + ph));   // (a glance at her, and away)
    // eyes that jump from figure to figure every 0.8 s, on nothing
    const n = Math.floor(t * 1.25 + ph), a = Math.sin(n * 12.9898 + ph) * 43758.5453, b = Math.sin(n * 78.233 + ph) * 12543.1234;
    if (h.nt !== 0) {
      gaze(o, (a - Math.floor(a) - 0.5) * 0.7, (b - Math.floor(b)) * 0.45 - 0.05);
      if (!(o.talk > 0.3)) o.talk = 0.3;                                                         // (her lips move; no sound comes)
    }
    if (!(o.lids < 0.9)) o.lids = 0.9;
    if (o.lids > 0.9 - 0.45 * ache) o.lids = 0.9 - 0.45 * ache;
    o.look = false;
  },
  head: 0.6,
  gallery: [
    { seat: 'throne', hold: { m: 'work', nt: 1, hp: 0.02 }, label: 'counting' },
    { seat: 'throne', hold: { m: 'defiant', nt: 1, hp: 0.05 }, label: 'agreeing on a lie' },
    { seat: 'throne', hold: { m: 'resist', sg: 0.6, nt: 1, hp: 0.1 }, s: { expr: ['angry', 0.5] }, label: 'arguing every figure' },
    { seat: 'throne', hold: { m: 'sag', sa: 0.8, nt: 1, hp: 0.36 }, label: 'her head aches' },
  ],
  checks(T) {
    const r = T.pose({ k: 'lattice', m: 'work', nt: 1, hp: 0 });
    const out = [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'lattice: she sits upright, not leaned back, not lying (' + r.gx.toFixed(3) + ')'],
      [HAND[4] < 0.006, 'lattice: her hand lies on its palm plate (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']];
    T.pose({ k: 'lattice', m: 'sag', sa: 1, nt: 1, hp: 0.4 });
    out.push([HAND[4] < 0.012, 'lattice: and when she sinks with an ache (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});

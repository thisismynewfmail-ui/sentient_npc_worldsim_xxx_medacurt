// pose_galvanic.js - her pose at the Galvanic String: upright on the stool in her shell, a palm on each resin plate, the sleeved
// forearms on the sealed cushions. What she does with her hands is her own (a palm lifted: her will to open the string); nothing
// of the machine ever moves her: no current is shown in her (audit E3), no kick but the flinch at an arc's crack.
//   the kind's side: hx() fills {drn} her drain 0..1 and {off} how far her palms are up
import { c01, seatLow, flinch, kickEnv, registerPose } from './poses.js';

// the palm plates in her seat's frame (x to her right, y up from the seat's surface, z to her back): kind_galvanic.js draws them
// from the same numbers, over any skirt's lap; under: how far the
// plate's face lies below the middle of her closed hand. SEAT: her seat's surface over the floor (the seat's block is 0.625 m high) and how
// far it stands before the middle of its cell, so that her shins hang clear of the block; dev_galvanic.body_at says the same.
export const PLATE = Object.freeze({ x: 0.3, y: 0.5, z: -0.3, under: 0.14 });
export const SEAT = Object.freeze({ h: 0.64, z: -0.16 });
export const STEP = 0.25;                          // the step under her feet, this far below her seat

// a hand on a point (closed form for person.js's arm; HAND[0..2] the grip's point in the
// seat's frame, HAND[3] the elbow out, HAND[4] the miss in metres)
const HAND = new Float64Array(5);
function reach(p, o, C, side) {
  const B = C.B, S = C.S;
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, dy = HAND[1] / S - o.hipsY - B.hipsH - B.waistH * Math.cos(sx), dz = HAND[2] / S - B.waistH * Math.sin(sx);
  const y1 = dy * Math.cos(a) + dz * Math.sin(a), z1 = dz * Math.cos(a) - dy * Math.sin(a);
  const tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * (B.chestW + B.armW) / 2, ty = y1 - B.chestH + 1.5, tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  const A = B.upperArm - 1.5, L = B.lowerArm - 1.3, b = Math.sqrt(L * L + 0.09);
  const d2 = tx * tx + ty * ty + tz * tz, q = (d2 - A * A - b * b) / (2 * A * b);
  let e = Math.acos(q > 1 ? 1 : q < -1 ? -1 : q) - Math.atan2(0.3, L);
  if (e < 0.02) e = 0.02;
  if (e > 2.4) e = 2.4;
  const wy = -A - L * Math.cos(e) + 0.3 * Math.sin(e), wz = -L * Math.sin(e) - 0.3 * Math.cos(e);
  let z = side * HAND[3], y = 0, x2 = 0, y2 = 0;
  for (let i = 0; i < 6; i++) {
    x2 = tx * Math.cos(z) + ty * Math.sin(z); y2 = ty * Math.cos(z) - tx * Math.sin(z);
    const r = x2 / wz;
    if (r > -0.94 && r < 0.94) { y = Math.asin(r); break; }
    y = r > 0 ? 1.22 : -1.22;
    z += (x2 > 0 ? 1 : -1) * 0.1;
  }
  const zMax = side > 0 ? 0.62 : 0.12, zMin = side > 0 ? -0.12 : -0.62;
  z = z > zMax ? zMax : z < zMin ? zMin : z;
  const wx = wz * Math.sin(y), wc = wz * Math.cos(y);
  let x = Math.atan2(tz, y2) - Math.atan2(wc, wy);
  if (x < -Math.PI) x += 2 * Math.PI; else if (x > Math.PI) x -= 2 * Math.PI;
  x = x < -0.55 ? -0.55 : x > 2.5 ? 2.5 : x;
  const gy = wy * Math.cos(x) - wc * Math.sin(x), gz = wy * Math.sin(x) + wc * Math.cos(x);
  const ex = wx * Math.cos(z) - gy * Math.sin(z) - tx, ey = wx * Math.sin(z) + gy * Math.cos(z) - ty, ez = gz - tz;
  HAND[4] = Math.sqrt(ex * ex + ey * ey + ez * ez) * S;
  if (side < 0) { p.shLX = x; p.shLY = y; p.shLZ = z; p.elL = e; } else { p.shRX = x; p.shRY = y; p.shRZ = z; p.elR = e; }
}

registerPose('galvanic', {
  seat: 'stool', seatH: SEAT.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, d = c01(h.drn), up = c01(h.off);
    // seated, her own legs solved so that her soles find the step; the origin is the seat's surface
    seatLow(p, C.B, o, C.px, STEP);
    o.hipsY = C.px(0.04) + C.B.legD * 0.3;
    // spent, she sinks toward the plates (forward is negative) and her head goes down; never past the slump's bound (0.35)
    p.spineX -= 0.08 * d + 0.06 * C.sa; p.chestX -= 0.1 * d + 0.05 * C.sa;
    p.headX = (p.headX || 0) + 0.2 * d + 0.1 * C.sa;
    // struggling she turns from side to side and pulls at the soft straps, one palm at a time
    p.chestY = 0.12 * C.sg * Math.sin(C.t * 2.1 + C.ph);
    const wL = Math.sin(C.t * 1.7 + C.ph), wR = Math.sin(C.t * 1.9 + C.ph + 2.2);
    let off = up + (wL > 0 ? C.sg * wL * (1 - up) : 0);
    HAND[3] = 0.1;
    HAND[0] = -PLATE.x; HAND[1] = PLATE.y + 0.09 * off; HAND[2] = PLATE.z + 0.06 * off;
    reach(p, o, C, -1);
    off = up + (wR > 0 ? C.sg * wR * (1 - up) : 0);
    HAND[0] = PLATE.x; HAND[1] = PLATE.y + 0.09 * off; HAND[2] = PLATE.z + 0.06 * off;
    reach(p, o, C, 1);
    // the crack of an arc at the pile, a cry down the row: arms and head only
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.35 * C.side;            // to her neighbour
  },
  head: 0.9,
  gallery: [
    { seat: 'stool', hold: { m: 'endure', drn: 0.1 }, label: 'palms on the plates' },
    { seat: 'stool', hold: { m: 'slump', drn: 0.95 }, label: 'nearly spent' },
    { seat: 'stool', hold: { m: 'resist', sg: 0.7, off: 1 }, s: { expr: ['angry', 0.7] }, label: 'she has taken her hands off' },
    { seat: 'stool', hold: { m: 'talk', drn: 0.3 }, label: 'a word to her neighbour' },
  ],
  checks(T) {
    const out = [];
    let r = T.pose({ k: 'galvanic', m: 'endure', drn: 0 });
    out.push([Math.abs(r.gx) < 0.05 && r.lie < 0.01, 'galvanic: she sits upright (' + r.gx.toFixed(3) + ')']);
    out.push([HAND[4] < 0.005, 'galvanic: her palm lies on its plate (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    r = T.pose({ k: 'galvanic', m: 'slump', drn: 1 });
    out.push([HAND[4] < 0.03, 'galvanic: spent, her palm still lies on it (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});

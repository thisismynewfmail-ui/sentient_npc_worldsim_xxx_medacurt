// pose_palate.js - the taster in the Palate's fold: seated and leaned back, her head on its rest, a hand in each of the two
// shallow troughs, her feet on the ribbed step. The bone cup is held out to her and never reaches her: she tastes, or turns
// her face away, or keeps it still. A pose module imports nothing but ./poses.js.
//   hx (kind_palate.js) and the snapshot give {cup}: 0..1 how near the cup has come, {u}: 1 when the batch tastes of home.
import { SEATS, c01, recline, face, gaze, flinch, kickEnv, registerPose } from './poses.js';

export const LEAN = 0.35;                                   // how far the fold's chair leans back (rad)
// where her closed hands lie, in HER SEAT'S FRAME (x to her right, y up from the seat, z behind her): the ends of the
// troughs. kind_palate.js grows its troughs through these same points
export const TROUGH = Object.freeze({ x: 0.4, y: 0.335, z: -0.055 });
export const STEP = Object.freeze({ y: -0.17, z: -0.62 });  // under her soles

// ---- a hand on a point: person.js's arm (the shoulder turned Z, X, Y; the elbow bends about X) solved in closed form after
// the torso is set. HAND[0..2]: the point in her LEANED frame, metres; [3]: how far the elbow stands out; [4]: the miss (m).
// (Two bodies come here: the people as folk/model.js draws them, whose measures carry `grip`, and the crowd's figure on
// person.js's older ones; their shoulders and grips stand a little apart.)
// (A typed array in and out: a number handed to a helper is boxed, and a pose makes nothing per frame.)
const HAND = new Float64Array(5);
const CL = Math.cos(LEAN), SL = Math.sin(LEAN);
function reach(p, o, C, side) {
  const B = C.B, S = C.S;
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, dy = HAND[1] / S - o.hipsY - B.hipsH - B.waistH * Math.cos(sx), dz = HAND[2] / S - B.waistH * Math.sin(sx);
  const y1 = dy * Math.cos(a) + dz * Math.sin(a), z1 = dz * Math.cos(a) - dy * Math.sin(a);
  const tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * ((B.chestW + B.armW) / 2 - (B.grip ? 0.05 : 0)), ty = y1 - B.chestH + (B.grip ? 1.62 : 1.5), tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  const A = B.upperArm - 1.5, L = B.lowerArm - (B.grip || 1.3), b = Math.sqrt(L * L + 0.09);
  const d2 = tx * tx + ty * ty + tz * tz, q = (d2 - A * A - b * b) / (2 * A * b);
  let e = Math.acos(q > 1 ? 1 : q < -1 ? -1 : q) - Math.atan2(0.3, L);
  if (e < 0.02) e = 0.02;
  if (e > 2.4) e = 2.4;
  const wy = -A - L * Math.cos(e) + 0.3 * Math.sin(e), wz = -L * Math.sin(e) - 0.3 * Math.cos(e);
  let z = side * HAND[3], y = 0, x2 = 0, y2 = 0;
  for (let i = 0; i < 24; i++) {
    x2 = tx * Math.cos(z) + ty * Math.sin(z); y2 = ty * Math.cos(z) - tx * Math.sin(z);
    const r = x2 / wz;
    if (r > -0.94 && r < 0.94) { y = Math.asin(r); break; }
    y = r > 0 ? 1.22 : -1.22;
    z += (x2 > 0 ? 1 : -1) * 0.02;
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
// the trough's end on one side, lifted by `off` (0..1) when she pulls at the cuff, turned into her leaned frame
const SIDE = new Float64Array(2);
function rest(side, off) {
  const y = TROUGH.y + 0.05 * off, z = TROUGH.z + 0.03 * off;
  HAND[0] = side * TROUGH.x; HAND[1] = y * CL + z * SL; HAND[2] = z * CL - y * SL; HAND[3] = 0.16;
}

registerPose('palate', {
  seat: 'couch', seatH: SEATS.couch.h, origin: 'seat',      // (the people gallery's prop)
  recline: LEAN, head: 0.8,
  pose(p, o, C) {
    const h = C.hold, m = h.m, cup = c01(h.cup), home = h.u > 0.5;
    recline(p, C.B, o, C.px, 0.35, 0.2, 0.75);
    // worn out she sinks a little into the chair's shape; fighting she turns from side to side against the cuffs
    p.spineX -= 0.05 * C.sa; p.chestX -= 0.05 * C.sa;
    p.chestY = 0.12 * C.sg * Math.sin(C.t * 2.6 + C.ph);
    p.neckX = 0.1; p.headX = (p.headX || 0) - 0.12 + 0.1 * C.sa;
    // the cup: three answers. Away, and her face says why; still, with her mouth shut (she lies with her face); or a sip
    if (cup > 0.02) {
      if (m === 'resist' || m === 'struggle') { p.headY = (p.headY || 0) + 0.55 * cup; p.headZ = (p.headZ || 0) + 0.06 * cup; face(o, 'disgusted', 0.6); }
      else if (m === 'defiant') { p.headX += 0.05 * cup; face(o, 'neutral', 0.4); gaze(o, 0.35, -0.1); }
      else { p.headX += 0.16 * cup; if (cup > 0.9) { o.lids = 0.55; gaze(o, 0.1, -0.5); } }
    } else if (m === 'sag') { p.headY = (p.headY || 0) - 0.22; face(o, 'uneasy', 0.7); }      // the nausea: her face to the cool side
    // the taste of her own kitchen: her eyes close on it
    if (home && m !== 'resist' && m !== 'struggle' && m !== 'defiant') { o.lids = 0.2; face(o, 'sad', 0.5); }
    // her hands, last: in the troughs, whatever her height; struggling she draws one up against its cuff, then the other
    const w = Math.sin(C.t * 2.1 + C.ph);
    SIDE[0] = w > 0 ? C.sg * w : 0; SIDE[1] = w < 0 ? -C.sg * w : 0;
    for (let i = 0; i < 2; i++) { rest(i ? 1 : -1, SIDE[i]); reach(p, o, C, i ? 1 : -1); }
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.2 * C.side;
  },
  gallery: [
    { seat: 'couch', hold: { m: 'endure', cup: 1 }, label: 'a spoonful, tasted' },
    { seat: 'couch', hold: { m: 'resist', cup: 1, sg: 0.45 }, s: { expr: ['disgusted', 0.6] }, label: 'she turns her head' },
    { seat: 'couch', hold: { m: 'defiant', cup: 1 }, label: 'her face kept still' },
    { seat: 'couch', hold: { m: 'relive', u: 1 }, s: { expr: ['sad', 0.5] }, label: 'it tastes of home' },
  ],
  checks(T) {
    const r = T.pose({ k: 'palate', m: 'endure', cup: 0 });
    const miss = HAND[4], out = [[Math.abs(r.gx - LEAN) < 0.02 && r.lie < 0.01, 'palate: she leans back ' + LEAN + ' and does not lie (' + r.gx.toFixed(3) + ')']];
    out.push([miss < 0.006, 'palate: her hands lie in the troughs (off by ' + (miss * 1000).toFixed(1) + ' mm)']);
    T.pose({ k: 'palate', m: 'struggle', sg: 1, cup: 1 });
    out.push([HAND[4] < 0.03, 'palate: struggling she stays in the cuffs (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});

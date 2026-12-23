// The Endless Stair's pose (first draft): she climbs in place in her stall, upright, both hands on the bone rail, her feet on
// the paddles.  `hold.u` (0..1, from KIND.hx) is the phase of two paddles passing under her: the left foot rides one down
// while the right lifts to the next.  `hold.st` 1: her stall stands still, both feet on one step.
import { c01, stand, flinch, kickEnv, registerPose } from './poses.js';

// HER SEAT'S FRAME, metres (the kind's model draws rail and paddles from the same numbers)
export const STAIR = Object.freeze({ PADDLES: 42, RISE: 0.158, RUN: 0.107, RAIL_Y: 1.1, RAIL_Z: -0.42, HAND_X: 0.2, LIFT: 0.05 });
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

// one leg: the foot at (fwd, up) from the mean step, the hip `H` over it; both segments `a` long: thigh and knee angles
function leg(p, left, fwd, up, H, a) {
  const y = H - up, d = Math.min(1.985 * a, Math.sqrt(y * y + fwd * fwd)), half = Math.acos(Math.min(1, d / (2 * a)));
  const hip = Math.atan2(fwd, y) + half, kn = -2 * half;
  if (left) { p.hipLX = hip; p.knL = kn; p.anL = 0.12 * (half > 0.5 ? 1 : 0.4); } else { p.hipRX = hip; p.knR = kn; p.anR = 0.12 * (half > 0.5 ? 1 : 0.4); }
}
const wrap = (x) => x - Math.floor(x);

registerPose('stepmill', {
  seat: null, seatH: 0, origin: 'floor',
  pose(p, o, C) {
    const h = C.hold, B = C.B, S = C.S, still = h.st === 1 || h.st === true;
    stand(p);
    p.hipLZ = -0.02; p.hipRZ = 0.02;
    const a = B.legLen * S / 2, { RISE, RUN, LIFT } = STAIR;
    const H = Math.sqrt(3.940225 * a * a - RUN * RUN / 4) - RISE / 2;      // the hip's height at which the trailing leg is nearly straight
    if (still) { p.hipLX = 0.06; p.hipRX = 0.02; p.knL = -0.1; p.knR = -0.04; o.hipsY = B.legLen * 0.998; } else {
      const u = Number.isFinite(h.u) ? h.u : (C.m && Number.isFinite(C.m.phase) ? C.m.phase / (2 * Math.PI) : 0);
      for (let k = 0; k < 2; k++) {
        const q = wrap(u + 0.5 * k), st = q < 0.5, w = st ? 1 - 4 * q : 4 * q - 3;   // +1 landed high in front ... -1 low behind
        leg(p, k === 0, RUN / 2 * w, RISE / 2 * w + (st ? 0 : LIFT * Math.sin((q - 0.5) * 2 * Math.PI)), H, a);
      }
      o.hipsY = H / S;
    }
    o.follow = false;
    o.lean = still ? -0.03 : -0.1;                                                     // (into the climb: negative is forward)
    p.spineX -= 0.08 * C.sa; p.chestX -= 0.05 * C.sa;
    p.chestY = 0.1 * C.sg * Math.sin(C.t * 2.2 + C.ph);
    p.headX = (p.headX || 0) + 0.12 + 0.12 * C.sa;
    const off = 0.05 * C.sg * Math.max(0, Math.sin(C.t * 3 + C.ph));
    HAND[3] = 0.12; HAND[0] = -STAIR.HAND_X; HAND[1] = STAIR.RAIL_Y + off; HAND[2] = STAIR.RAIL_Z; reach(p, o, C, -1);
    HAND[3] = 0.12; HAND[0] = STAIR.HAND_X; HAND[1] = STAIR.RAIL_Y; HAND[2] = STAIR.RAIL_Z; reach(p, o, C, 1);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.6)); flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.4));
  },
  head: 1, speed: 0.45,
  gallery: [{ hold: { m: 'climb', u: 0.0 }, label: 'a step taken' }, { hold: { m: 'climb', u: 0.3 }, label: 'riding it down' },
    { hold: { m: 'slump', sa: 1, st: 1 }, label: 'her stall still' }, { hold: { m: 'resist', sg: 1, u: 0.6 }, label: 'resisting' }],
  checks(T) {
    const r = T.pose({ k: 'stepmill', m: 'climb', u: 0.1, st: 0 });
    return [[Math.abs(r.gx) < 0.2 && r.lie < 0.01, 'stepmill: she stands upright on the stair (' + r.gx.toFixed(3) + ')'],
      [HAND[4] < 0.03, 'stepmill: her hand is on the rail (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']];
  },
});

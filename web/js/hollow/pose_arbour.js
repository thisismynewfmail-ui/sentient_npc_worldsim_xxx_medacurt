// The Mending Arbour's two holds (plan 0.3): 'arbour', the patient on the sloped board, the hurt limb held away from the
// rest of her where the cage can close round it (hold.lim: 1 left forearm, 2 right forearm, 3 left shin, 4 right shin;
// hold.u: how far it has knit), and 'healer', the captive beside her with both hands on the splint.
import { TAU, c01, stand, lieBack, flinch, kickEnv, registerPose } from './poses.js';

// What the model draws too (kind_arbour.js), so that body and bone never part:
export const SLOPE = 0.2;                                   // the board's slope (rad)
export const LIFT = 0.68;                                   // how far a hurt leg's hip and knee bend: its shin lies level on the cradle
export const OUT = 0.36;                                    // how far a hurt arm lies out from her side
// where the healer's two hands hold, by the limb at work (hold.lim 0..4): [left, right] grips in HER frame, metres (x to
// her right, y up from her soles, z to her back: she looks along -z, across the board); her palms lie on the bar under them
export const GRIP = Object.freeze([
  [[-0.24, 1.02, -0.34], [0.24, 1.02, -0.34]],
  [[-0.34, 1.16, -0.47], [0.2, 1.14, -0.47]],
  [[-0.36, 1.2, -0.47], [0.18, 1.18, -0.47]],
  [[0.1, 1.07, -0.42], [0.46, 1.05, -0.38]],
  [[0.1, 1.07, -0.42], [0.46, 1.05, -0.38]],
].map((r) => Object.freeze(r.map(Object.freeze))));

registerPose('arbour', {
  lying: true, head: 0.6, breath: false,
  pose(p, o, C) {
    const h = C.hold, L = h.lim | 0, u = c01(h.u), sg = C.sg, sa = C.sa;
    lieBack(p, o);
    // the hurt limb is the cage's: it does not move, whatever she does
    if (L === 3) { p.hipLX = LIFT; p.knL = -LIFT; } else if (L === 4) { p.hipRX = LIFT; p.knR = -LIFT; }
    // the free hands lie on the board; one or the other closes and draws up when she fights it
    const w = Math.sin(C.t * 1.7 + C.ph), up = 0.3 * sg;
    p.shRZ = 0.22; p.elR = 0.1 + (w > 0 ? up * w : 0); p.shLZ = -0.22; p.elL = 0.1 - (w < 0 ? up * w : 0);
    // (a short woman's arm lies further out: the cage must stand clear of her hips and her skirt)
    const out = OUT + Math.max(0, 0.0515 - C.S) * 30;
    if (L === 1) { p.shLZ = -out; p.elL = 0.05; } else if (L === 2) { p.shRZ = out; p.elR = 0.05; }
    // the breath, slower as the bone heals and quicker when she fights (written out: a number handed to a helper is boxed)
    const b = Math.sin(C.t * (0.3 - 0.1 * u) * TAU + C.ph) * (0.025 + 0.015 * sg);
    p.chestX = (p.chestX || 0) - b; p.chestY = 0.06 * sg * Math.sin(C.t * 2.3 + C.ph);
    // she watches the limb; worn out or fighting she turns from it; talking, she turns to whoever is at the step
    const to = C.md.talk ? -0.7 : L === 1 || L === 3 ? 0.35 : L ? -0.35 : 0;
    p.headY = (p.headY || 0) + to * (sa > 0.5 || sg > 0.4 ? -0.8 : 1);
    if (o.lids > 0.7) o.lids = 0.7;                         // (the sap: a little drowsy, never asleep)
  },
  group(m, hold, g) { g.rx = SLOPE; g.pivot = 0.06; },
  gallery: [
    { seat: 'board', hold: { m: 'endure', lim: 3, u: 0.4 }, label: 'left shin in the cage' },
    { seat: 'board', hold: { m: 'endure', lim: 4, u: 0.4 }, label: 'right shin in the cage' },
    { seat: 'board', hold: { m: 'sag', sg: 0.5, lim: 1, u: 0 }, s: { expr: ['worried', 0.7] }, label: 'left forearm being set' },
    { seat: 'board', hold: { m: 'panic', sg: 1, lim: 2, u: 0 }, s: { expr: ['scared', 0.8] }, label: 'right forearm, afraid of it' },
    { seat: 'board', hold: { m: 'despair', sa: 0.8, lim: 3, u: 0.1 }, s: { expr: ['sad', 0.7] }, label: 'worn out, looking away' },
    { seat: 'board', hold: { m: 'plead', lim: 3, u: 0.2 }, s: { expr: ['worried', 0.6] }, label: 'talking to her healer' },
    { seat: 'board', hold: { m: 'watch', lim: 0, u: 1 }, label: 'mended' },
  ],
  checks(T) {
    const r = T.pose({ k: 'arbour', m: 'endure', lim: 3, u: 0.4 }), a = T.pose({ k: 'arbour', m: 'sag', sg: 1, lim: 1, u: 0 });
    return [[r.lie > 0.99 && Math.abs(r.gx - SLOPE) < 0.01, 'arbour: she lies on the slope of the board (' + r.lie.toFixed(2) + ', ' + r.gx.toFixed(2) + ' rad)'],
      [a.lie > 0.99, 'arbour: she lies while a forearm is set']];
  },
});

// ---- a hand on a point: the closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), after the
// torso is set. HAND[0..2]: the point for the grip in her frame, metres; [3]: how far the elbow stands out (rad); [4], out:
// how far the grip stays from the point. side -1 her left, 1 her right. (An array in and out: a number handed over is boxed)
export const HAND = new Float64Array(5);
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

registerPose('healer', {
  head: 0.6,
  pose(p, o, C) {
    stand(p);
    const L = Math.min(4, Math.max(0, C.hold.lim | 0)), G = GRIP[L], hide = C.hold.m === 'resist', B = C.B;
    const a = Math.sin(C.t * 0.8 * TAU + C.ph), work = L ? 1 : 0;
    // she bends to it as far as her height asks, and turns to the end of the board the limb lies at; hiding her craft she
    // bends lower over her own hands and turns her shoulder to the hall
    const tall = (o.hipsY || B.legLen) * C.S - 0.7;
    p.spineX = (p.spineX || 0) - 0.12 - 0.9 * (tall > 0 ? tall : 0) - 0.05 * C.sa - (hide ? 0.12 : 0);
    p.chestX = (p.chestX || 0) - 0.06 - (hide ? 0.08 : 0);
    p.chestY = (L > 2 ? -0.3 : L ? 0.22 : 0) + (hide ? (L > 2 ? 0.28 : -0.28) : 0);
    p.headX = (p.headX || 0) + (C.md.talk ? -0.08 : 0.12 + 0.1 * C.sa);
    p.headY = (p.headY || 0) + (C.md.talk ? 0.55 : L > 2 ? -0.15 : L ? 0.12 : 0);      // (talking, she looks up to her patient's face)
    // the hands stay on the grips and work in turn, a finger's breadth
    HAND[3] = hide ? 0.05 : 0.16;
    HAND[0] = G[0][0]; HAND[1] = G[0][1] + 0.012 * a * work; HAND[2] = G[0][2]; reach(p, o, C, -1);
    HAND[0] = G[1][0]; HAND[1] = G[1][1] - 0.012 * a * work; HAND[2] = G[1][2]; reach(p, o, C, 1);
    flinch(p, kickEnv(C.hold, 'start', 0.06, 0.15, 0.7)); flinch(p, kickEnv(C.hold, 'jolt', 0.05, 0.1, 0.5));
    o.follow = true;
  },
  gallery: [{ hold: { m: 'work', lim: 4 }, label: 'at a shin, both hands on the splint' }, { hold: { m: 'work', lim: 2 }, label: 'at a forearm' },
    { hold: { m: 'resist', lim: 4 }, label: 'hiding her craft' }, { hold: { m: 'talk', lim: 3 }, label: 'talking to her patient' }, { hold: { m: 'watch', lim: 0 }, label: 'nothing to do: hands on the rim' }],
  checks(T) {
    const out = [];
    for (let L = 0; L < 5; L++) {
      const r = T.pose({ k: 'healer', m: 'work', lim: L });
      out.push([r.lie < 0.01 && Math.abs(r.gx) < 0.01 && HAND[4] < 0.02, 'healer: she stands, her hand on its grip, limb ' + L + ' (off by ' + (HAND[4] * 1000).toFixed(0) + ' mm)']);
    }
    return out;
  },
});

// pose_stepmill.js - her climb on the Endless Stair: upright in her stall, a hand in each of two soft loops on the rail, the
// feet taking step after step of a drum that never carries her up. The legs are a stair climb, not a walk: the foot goes up
// onto the next step, takes her weight there and sinks with it while the other one lifts.
//   the kind's side: seats at the floor (hers is the step the drum brings to the floor's height), pose 'stepmill', and each
//   frame hx() fills {sp}: how fast HER segment comes down (m/s; 0: her stall stands, and she stands on a still step).
import { TAU, c01, stand, flinch, kickEnv, registerPose } from './poses.js';

// The loops on the rail in HER frame, metres (x to her right, y over her soles, z to her back): kind_stepmill.js draws the
// rail and its loops from these numbers, so hand and loop never part.
export const RAIL = Object.freeze({ x: 0.19, y: 1.06, z: -0.4 });
const FULL = 0.2;            // m/s: from here on she climbs with whole steps; slower, with smaller ones

// ---- a hand on a point (the demo's closed form for person.js's arm; the torso must be set first). HAND[0..2]: the point for
// the grip, her frame, metres; HAND[3]: how far the elbow stands out (rad); HAND[4], back: how far the grip stays from it (m)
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

// one leg at the phase u (0..1): 0..0.5 the step under it sinks and the knee straightens, 0.5..1 it lifts to the next one.
// (The shin stays back under the knee: a long hem follows the thigh, and the toes must not come through it.)
// LEG in: u, a (0..1 how much of a stride); out: hip, knee (read back at once: no number is passed or returned)
const LEG = new Float64Array(4);
function leg() {
  const u = LEG[0], a = LEG[1];
  if (u < 0.5) {
    const s = 0.5 + 0.5 * Math.cos(u * TAU);                           // 1 as it takes her weight, 0 as it leaves
    LEG[2] = 0.05 + 0.42 * a * s; LEG[3] = -0.08 - 1.1 * a * s;
  } else {
    const s = 0.5 - 0.5 * Math.cos((u - 0.5) * TAU), l = Math.sin((u - 0.5) * TAU);
    LEG[2] = 0.05 + a * (0.42 * s + 0.1 * l); LEG[3] = -0.08 - a * (1.1 * s + 0.45 * l);
  }
}

registerPose('stepmill', {
  seat: 'floor', seatH: 0, origin: 'floor',
  pose(p, o, C) {
    const h = C.hold, m = C.m, B = C.B;
    const sp = Number.isFinite(h.sp) ? h.sp : 0.45, a = c01(sp / FULL), sa = C.sa, sg = C.sg;
    stand(p);
    // 1. the legs
    let u = ((m.phase || 0) / TAU) % 1;
    if (u < 0) u += 1;
    LEG[0] = u; LEG[1] = a; leg(); p.hipLX = LEG[2]; p.knL = LEG[3];
    LEG[0] = u < 0.5 ? u + 0.5 : u - 0.5; leg(); p.hipRX = LEG[2]; p.knR = LEG[3];
    p.hipLZ = -0.015; p.hipRZ = 0.015;
    p.anL = 0.04 - 0.25 * (p.hipLX + p.knL); p.anR = 0.04 - 0.25 * (p.hipRX + p.knR);
    // worn out on a still step her knees give a little, one more than the other
    const w = sa * (1 - a);
    p.hipLX += 0.3 * w; p.knL -= 0.5 * w; p.hipRX += 0.16 * w; p.knR -= 0.28 * w;
    // the hips' height for the arms: over the lower of the two feet (person.js keeps that foot on the step: o.follow)
    const shin = B.legLen * 0.5, thigh = B.legLen - shin;
    const yL = thigh * Math.cos(p.hipLX) + shin * Math.cos(p.hipLX + p.knL), yR = thigh * Math.cos(p.hipRX) + shin * Math.cos(p.hipRX + p.knR);
    o.hipsY = yL > yR ? yL : yR; o.follow = true;
    // 2. the body: leaning into the climb; fighting it she hangs back from the rail and drags; spent she lies on it
    o.lean = -0.05 * a * (1 - sg) + 0.12 * sg - 0.05 * sa;
    p.pelvisY = 0.07 * a * Math.sin(u * TAU); p.chestY = -0.06 * a * Math.sin(u * TAU) + 0.12 * sg * Math.sin(C.t * 1.9 + C.ph);
    p.spineX -= 0.22 * sa; p.chestX = (p.chestX || 0) - 0.12 * sa;
    p.headX = (p.headX || 0) + 0.12 * (1 - sg) + 0.42 * sa;
    // 3. the hands in their loops; fighting, one pulls against its loop and then the other
    HAND[3] = 0.12 + 0.25 * sa;
    const k = 1 - 0.35 * sa;
    let f = sg * Math.sin(C.t * 2.3 + C.ph); if (f < 0) f = 0;
    HAND[0] = -RAIL.x * k; HAND[1] = RAIL.y + 0.02 * f; HAND[2] = RAIL.z + 0.05 * f;
    reach(p, o, C, -1);
    f = sg * Math.sin(C.t * 2.1 + C.ph + 2.4); if (f < 0) f = 0;
    HAND[0] = RAIL.x * k; HAND[1] = RAIL.y + 0.02 * f; HAND[2] = RAIL.z + 0.05 * f;
    reach(p, o, C, 1);
    // 4. what happens round her; the crown's pulse (jolt) goes through the shoulders and the head
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.12, 0.6));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.45 * C.side;           // (to the partition she whispers past)
  },
  head: 0.8,
  speed: 0.45,
  gallery: [
    { seat: 'floor', hold: { m: 'walk', sp: 0.45 }, label: 'climbing' },
    { seat: 'floor', hold: { m: 'resist', sg: 0.8, sp: 0.18 }, s: { expr: ['angry', 0.7] }, label: 'dragging her heels' },
    { seat: 'floor', hold: { m: 'slump', sa: 0.9, sp: 0 }, s: { expr: ['tired', 0.8] }, label: 'spent, her step still' },
    { seat: 'floor', hold: { m: 'talk', sp: 0.45 }, label: 'whispering past the partition' },
    { seat: 'floor', hold: { m: 'despair', sa: 0.4, sp: 0.4 }, label: 'despair' },
  ],
  checks(T) {
    const out = [], r = T.pose({ k: 'stepmill', m: 'walk', sp: 0.45 });
    out.push([Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'stepmill: she climbs upright (' + r.gx.toFixed(3) + ')']);
    out.push([HAND[4] < 0.03, 'stepmill: her hand is in its loop as she climbs (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    T.pose({ k: 'stepmill', m: 'slump', sa: 0.9, sp: 0 });
    out.push([HAND[4] < 0.03, 'stepmill: and spent, her step still (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    let most = 0;
    for (let i = 0; i < 40; i++) {
      LEG[0] = i / 40; LEG[1] = 1; leg(); const hip = LEG[2];
      LEG[0] = (i / 40 + 0.5) % 1; leg(); most = Math.max(most, Math.abs(hip - LEG[2]));
    }
    out.push([most <= 0.9, 'stepmill: her two legs are never more than 0.9 rad apart (' + most.toFixed(2) + ')']);
    return out;
  },
});

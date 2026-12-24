// pose_stepmill.js - her climb on the Endless Stair: upright in her stall, a hand in each of two soft loops on the rail, the
// feet taking step after step of a drum that never carries her up. The legs are a stair climb, not a walk: a foot goes up onto the
// next step, takes her weight there and sinks with it while the other one lifts - and it is the very step the drum shows there.
//   the kind's side: seats at the floor (hers is the step the drum brings to the floor's height), pose 'stepmill', and each
//   frame hx() fills {sp, ph}: how fast HER segment comes down (m/s; 0: her stall stands, and she stands on a still step), and how far
//   the step under her has sunk (0..1 under her left foot, 1..2 under her right; without it the gait's own clock counts).
import { TAU, c01, stand, flinch, kickEnv, registerPose } from './poses.js';

// The loops on the rail in HER frame, metres (x to her right, y over her soles, z to her back): kind_stepmill.js draws the
// rail and its loops from these numbers, so hand and loop never part.
export const RAIL = Object.freeze({ x: 0.26, y: 1.04, z: -0.36 });
// The drum she climbs, over the row's floor (y) and from her place (z), metres. under: the angle at the axle from level to the step that
// lies at the floor's height; r: the radius of its lips; pads: its steps; foot: how far behind her hips her ankle stands (she leans up the
// stair, her hips before her feet, so that the shoe she lifts stays inside a long hem); ball: how far before it the lip lies (she climbs on the
// balls of her feet, her heels over the edge, as on any stair as steep as this).
const drum = (under, r, pads, foot, ball) => Object.freeze({ under, r, pads, foot, ball, ay: 0.0625 - r * Math.sin(under), az: foot - ball - r * Math.cos(under) });
export const DRUM = drum(0.785, 2.33, 86, 0.1, 0.08);
const STEP = TAU / DRUM.pads, UNDER = DRUM.under, Y0 = DRUM.r * Math.sin(UNDER), Z0 = DRUM.r * Math.cos(UNDER) - DRUM.foot;
// the line of the lips before her, for a long hem to lie on (person.js, needs.md 5): [its height at her hips' z, m; its rise a metre to her front]
const STAIR = Object.freeze([(DRUM.foot - DRUM.ball) / Math.tan(UNDER), 1 / Math.tan(UNDER)]);
const FULL = 0.08;           // m/s: from here on she climbs step by step; slower, both feet come to rest on one

// ---- a hand on a point (the demo's closed form for person.js's arm; the torso must be set first). HAND[0..2]: the point for
// the grip, her frame, metres; HAND[3]: how far the elbow stands out (rad); HAND[4], back: how far the grip stays from it (m)
const HAND = new Float64Array(5);
function reach(p, o, C, side) {
  const B = C.B, S = C.S, own = B.grip ? 1 : 0;                       // (own: the people's bodies, folk/model.js; 0: person.js's plain frame)
  // the chest's frame: the spine leans by sx at the hips' top, the chest by cx more (> 0 is BACK), then turns by chestY
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, dy = HAND[1] / S - o.hipsY - B.hipsH - B.waistH * Math.cos(sx), dz = HAND[2] / S - B.waistH * Math.sin(sx);
  const y1 = dy * Math.cos(a) + dz * Math.sin(a), z1 = dz * Math.cos(a) - dy * Math.sin(a);
  const tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * ((B.chestW + B.armW) / 2 - 0.05 * own), ty = y1 - B.chestH + 1.5 + 0.12 * own, tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  // the elbow for the distance; w: the grip from the shoulder with the arm not yet turned
  const A = B.upperArm - 1.5, L = B.lowerArm - (own ? B.grip : 1.3), b = Math.sqrt(L * L + 0.09);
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

// ---- her feet. A step k above the floor's (0: the one level with it, 1: the next) stands at (y, z) from where she stands; the drum
// turns, so the step she is on goes from 1 to 0 while the other foot goes from 0 to 1 behind its lip and over it.
// FOOT in: [0] how high, [1] how far to her back (m), [4] her hips' height, [5] her thigh's length, [10] her shin's; out: [2] hip, [3] knee
// (a foot out of reach: the leg straight). onStep: [6] which step -> [0], [1]. (No number is passed: nothing boxed.)
const FOOT = new Float64Array(11);
function leg() {
  const y = FOOT[4] - FOOT[0], z = FOOT[1], a = FOOT[5], b = FOOT[10], far = Math.sqrt(y * y + z * z) / (a + b), d = (far > 0.999 ? 0.999 : far < 0.35 ? 0.35 : far) * (a + b);
  FOOT[2] = Math.atan2(-z, y) + Math.acos((a * a + d * d - b * b) / (2 * a * d)); FOOT[3] = Math.acos((a * a + b * b - d * d) / (2 * a * b)) - Math.PI;
}
// the same leg with the foot on its ball: her shin leans over the step, so its front edge would stand IN the lip; the foot comes up by that much
function ball() {
  leg();
  const up = 0.5 * DEEP[0] * Math.abs(Math.sin(FOOT[2] + FOOT[3])) - 0.027;
  if (up > 0) { FOOT[0] += up; leg(); }
}
const DEEP = new Float64Array(1);        // (how deep a leg of hers is, front to back, m)
// how high her hips go over the step that bears her: the shorter her legs, the softer her knees (the stair is the same for all, and G9
// allows her legs 0.9 rad between them)
function tall() { const l = FOOT[5] + FOOT[10], k = 0.975 + 0.15 * (l - 0.52); FOOT[4] = l * (k > 0.985 ? 0.985 : k); }
function onStep() { const a = UNDER + FOOT[6] * STEP; FOOT[0] = DRUM.r * Math.sin(a) - Y0 + 0.012; FOOT[1] = DRUM.r * Math.cos(a) - Z0; }

// the other foot, FOOT[9] of the way from the floor's step to the next: up first, a little back from the lips, and only then over the next one
const OVER = 0.4;
function lift() {
  const q = FOOT[9], l = Math.sin(q * Math.PI);
  let k = q / (1 - 0.6 * OVER); if (k > 1) k = 1;
  FOOT[6] = k * k * (3 - 2 * k); onStep(); const y = FOOT[0];
  k = (q - OVER) / (1 - OVER); if (k < 0) k = 0;
  FOOT[6] = k * k * (3 - 2 * k); onStep();
  FOOT[0] = y + 0.05 * l; FOOT[1] += 0.06 * l;
}

const GRIP = 0.066;           // m: her hand lies on the near side of the rail and round it, not in the middle of it

registerPose('stepmill', {
  seat: 'floor', seatH: 0, origin: 'floor',
  pose(p, o, C) {
    const h = C.hold, m = C.m, B = C.B;
    const sp = Number.isFinite(h.sp) ? h.sp : 0.2, a = c01(sp / FULL), sa = C.sa, sg = C.sg;
    stand(p);
    // 1. the legs: q, how far the step under her has sunk; the left foot's turn on it, or the right's
    if (typeof h.ph === 'number' && h.ph - h.ph === 0) FOOT[9] = h.ph; else FOOT[9] = (m.phase || 0) / TAU * 2;
    FOOT[9] -= 2 * Math.floor(FOOT[9] / 2);
    const u = FOOT[9], left = u < 1, still = 1 - a;
    if (!left) FOOT[9] -= 1;
    const q = FOOT[9];
    // (standing still she has both feet on the step nearest the floor's height)
    if (q < 0.5) FOOT[6] = -q; else FOOT[6] = 1 - q;
    onStep(); FOOT[7] = FOOT[0]; FOOT[8] = FOOT[1];
    FOOT[5] = B.thighLen * C.S; FOOT[10] = B.shinLen * C.S; DEEP[0] = B.legD * C.S; tall();
    FOOT[4] = FOOT[4] * (1 - 0.02 * sa * still) + still * FOOT[7];
    FOOT[6] = 1 - q; onStep();
    FOOT[0] = FOOT[0] * a + FOOT[7] * still; FOOT[1] = FOOT[1] * a + FOOT[8] * still;
    ball();
    if (left) { p.hipLX = FOOT[2]; p.knL = FOOT[3]; } else { p.hipRX = FOOT[2]; p.knR = FOOT[3]; }
    lift();
    FOOT[0] = FOOT[0] * a + FOOT[7] * still; FOOT[1] = FOOT[1] * a + FOOT[8] * still;
    ball();
    if (left) { p.hipRX = FOOT[2]; p.knR = FOOT[3]; } else { p.hipLX = FOOT[2]; p.knL = FOOT[3]; }
    p.hipLZ = -0.015; p.hipRZ = 0.015;
    p.anL = 0.04 - 0.25 * (p.hipLX + p.knL); p.anR = 0.04 - 0.25 * (p.hipRX + p.knR);
    o.hipsY = FOOT[4] / C.S; o.follow = false; o.stair = STAIR;
    // (a stall is a metre wide: a broad woman, half a metre from her middle to her sleeve, keeps her elbows in and her chest straight)
    let wide = (B.chestW / 2 + B.armW) * C.S - 0.41;
    if (wide < 0) wide = 0; else if (wide > 0.12) wide = 0.12;
    // 2. the body: leaning into the climb; fighting it she hangs back from the rail and drags; spent she lies on it
    o.lean = -0.05 * a * (1 - sg) + (0.12 - 0.7 * wide) * sg - 0.05 * sa;
    const sway = 1 - 8 * wide;
    p.pelvisY = 0.05 * a * sway * Math.sin(u * Math.PI); p.chestY = -0.06 * a * sway * Math.sin(u * Math.PI) + 0.12 * sway * sg * Math.sin(C.t * 1.9 + C.ph);
    p.spineX -= 0.1 * sa; p.chestX = (p.chestX || 0) - 0.04 * sa;
    p.headX = (p.headX || 0) + 0.12 * (1 - sg) + 0.3 * sa;
    // 3. the hands in their loops; fighting, one pulls against its loop and then the other
    HAND[3] = 0.08 - 1.75 * wide;
    let f = sg * Math.sin(C.t * 2.3 + C.ph); if (f < 0) f = 0;
    HAND[0] = -RAIL.x; HAND[1] = RAIL.y + 0.02 * f; HAND[2] = RAIL.z + GRIP + 0.3 * wide + 0.05 * f;
    reach(p, o, C, -1);
    f = sg * Math.sin(C.t * 2.1 + C.ph + 2.4); if (f < 0) f = 0;
    HAND[0] = RAIL.x; HAND[1] = RAIL.y + 0.02 * f; HAND[2] = RAIL.z + GRIP + 0.3 * wide + 0.05 * f;
    reach(p, o, C, 1);
    // 4. what happens round her; the crown's pulse (jolt) goes through the shoulders and the head
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.12, 0.6));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.45 * C.side;           // (to the partition she whispers past)
  },
  head: 0.8,
  speed: 0.2,
  gallery: [
    { seat: 'floor', hold: { m: 'walk', sp: 0.2 }, label: 'climbing' },
    { seat: 'floor', hold: { m: 'resist', sg: 0.8, sp: 0.1 }, s: { expr: ['angry', 0.7] }, label: 'dragging her heels' },
    { seat: 'floor', hold: { m: 'slump', sa: 0.9, sp: 0 }, s: { expr: ['tired', 0.8] }, label: 'spent, her step still' },
    { seat: 'floor', hold: { m: 'talk', sp: 0.2 }, label: 'whispering past the partition' },
    { seat: 'floor', hold: { m: 'despair', sa: 0.4, sp: 0.18 }, label: 'despair' },
  ],
  checks(T) {
    const out = [], r = T.pose({ k: 'stepmill', m: 'walk', sp: 0.2 });
    out.push([Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'stepmill: she climbs upright (' + r.gx.toFixed(3) + ')']);
    out.push([HAND[4] < 0.03, 'stepmill: her hand is in its loop as she climbs (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    T.pose({ k: 'stepmill', m: 'slump', sa: 0.9, sp: 0 });
    out.push([HAND[4] < 0.03, 'stepmill: and spent, her step still (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    // (a short woman and a tall one, narrow and broad: folk/measure.js's least and most; the arm must reach without her leaning out of her stall)
    let miss = 0;
    for (const [h, chestW, armW] of [[1.5, 5.2, 2.2], [1.5, 8.6, 3.4], [1.92, 5.2, 2.2], [1.92, 8.6, 3.4]]) for (const side of [-1, 1]) {
      const B = { chestW, armW, chestH: 5.04, waistH: 1.71, hipsH: 2.76, upperArm: 5, lowerArm: 4.6, grip: 1.05 };
      HAND[0] = side * RAIL.x; HAND[1] = RAIL.y; HAND[2] = RAIL.z + GRIP; HAND[3] = 0.08;
      reach({}, { lean: -0.05, hipsY: 14.2 * 0.98 }, { B, S: h / 32 }, side); miss = Math.max(miss, HAND[4]);
    }
    out.push([miss < 0.02, 'stepmill: a woman of 1.50 m and one of 1.92 m, narrow or broad, both reach their loops (off by ' + (miss * 1000).toFixed(1) + ' mm)']);
    let most = 0, off = 0;
    for (const bone of [0.26, 0.3, 0.38]) for (let i = 0; i <= 40; i++) {      // (both legs over one step: short, middling and long bones)
      const q = i / 40;
      FOOT[5] = bone; FOOT[10] = bone * 1.083; tall(); const up = FOOT[4];
      FOOT[6] = 1 - q; onStep(); const y = FOOT[0], z = FOOT[1]; leg(); const hip = FOOT[2], kn = FOOT[3];
      off = Math.max(off, Math.abs(up - bone * (Math.cos(hip) + 1.083 * Math.cos(hip + kn)) - y), Math.abs(-bone * (Math.sin(hip) + 1.083 * Math.sin(hip + kn)) - z));
      FOOT[9] = q; lift(); leg(); most = Math.max(most, Math.abs(hip - FOOT[2]));
    }
    out.push([off < 0.004, 'stepmill: the foot that bears her stays on its step all the way down (off by ' + (off * 1000).toFixed(1) + ' mm)']);
    out.push([most <= 0.9, 'stepmill: her two legs are never more than 0.9 rad apart (' + most.toFixed(2) + ')']);
    return out;
  },
});

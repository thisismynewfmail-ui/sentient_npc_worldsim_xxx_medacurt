// pose_mimic.js - her pose at the Mimic Glass (CLIENT 5.3): seated upright before the glass, her forearms along the rests, her
// feet on the rail. She is talked with, so most of what she does here is her face: empty while she holds it empty, never at
// rest while she answers, wrong on purpose while she spoils the reel. The veil follows her head, so she may turn it.
import { SEATS, seat, face, flinch, kickEnv, registerPose } from './poses.js';

// where her hands lie, in her seat's frame, metres: over the ends of the rests (kind_mimic.js draws them from the same numbers)
export const REST = Object.freeze({ x: 0.3, y: 0.36, z: -0.26 });

// ---- a hand on a point -----------------------------------------------------------------------------------------------
// Closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), after the torso is set. HAND[0..2]:
// the point for the GRIP (the middle of the closed hand), seat frame, metres; HAND[3]: how far the elbow stands out (rad).
// side -1 her left, 1 her right. Writes p.sh?X/Y/Z and p.el?; HAND[4]: how far the grip stays from the point (m).
// (A Float64Array in and out: a computed number passed to a helper is boxed, and a pose allocates nothing a frame.)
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

// the faces she passes through while she talks, a slow round on her own phase (constants: a pose allocates nothing)
const TALK = ['neutral', 'worried', 'curious', 'neutral', 'sad', 'uneasy'];
const WRONG = ['happy', 'surprised', 'bored', 'happy', 'neutral', 'surprised'];

registerPose('mimic', {
  seat: 'chair', seatH: SEATS.chair.h, origin: 'seat', head: 0.6,
  pose(p, o, C) {
    seat(p, C.B, o, C.px);
    p.spineX += 0.04 - 0.1 * C.sa;
    p.chestY = 0.05 * C.sg * Math.sin(C.t * 1.6 + C.ph);
    o.look = false;                                                    // (she looks at the glass, not at you)
    const m = C.m && C.hold ? C.hold.m : '';
    if (m === 'resist' || m === 'silence') { face(o, 'neutral', 0.0); o.talk = 0; p.headX = (p.headX || 0) - 0.03; }
    else if (m === 'defiant') { face(o, WRONG[Math.floor(C.t / 2.6 + C.ph) % 6 | 0], 0.7); o.talk = 0.35; p.headY = (p.headY || 0) + 0.1 * Math.sin(C.t * 0.7 + C.ph); }
    else if (m === 'speak' || m === 'talk') { face(o, TALK[Math.floor(C.t / 3.4 + C.ph) % 6 | 0], 0.5); o.talk = 0.5; p.chestX -= 0.02; }
    HAND[0] = -REST.x; HAND[1] = REST.y; HAND[2] = REST.z; HAND[3] = 0.12; reach(p, o, C, -1);
    HAND[0] = REST.x; HAND[1] = REST.y; HAND[2] = REST.z; reach(p, o, C, 1);
    flinch(p, kickEnv(C.hold, 'start', 0.06, 0.15, 0.7)); flinch(p, kickEnv(C.hold, 'scream', 0.1, 0.2, 1.1));
  },
  gallery: [
    { seat: 'chair', hold: { m: 'speak' }, label: 'answering it' },
    { seat: 'chair', hold: { m: 'resist' }, label: 'her face held empty' },
    { seat: 'chair', hold: { m: 'defiant' }, label: 'the wrong faces' },
  ],
  checks(T) {
    const r = T.pose({ k: 'mimic', m: 'speak' }), b = T.pose({ k: 'mimic', m: 'resist' });
    return [[HAND[4] < 0.03, 'mimic: her hands lie at the ends of the rests (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)'], [Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'mimic: she sits upright as she answers (' + r.gx.toFixed(3) + ')'],
      [Math.abs(b.gx) < 0.01 && b.lie < 0.01, 'mimic: and as she holds her face empty']];
  },
});

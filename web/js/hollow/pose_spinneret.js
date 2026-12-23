// How she is held at the Clot Spinneret (WP-D4.2, CLIENT 5.3; docs/hollow-kinds/spinneret.md): standing upright on her own
// feet, a plate at her back, a hand on the knob of each spar, the spars low and a little out so that the inner elbows
// lie open to the two lines. Her hands are solved from the spars' own points, so they travel with them when somebody lowers
// the spars, whatever her height. A pose module imports nothing but ./poses.js.
import { c01, stand, flinch, kickEnv, registerPose, TAU } from './poses.js';

// the knob her right hand closes on, in the device's frame (her left hand's is mirrored): kind_spinneret.js draws the
// spars from these numbers. `drop`: how far the spars sink when they are lowered (st.rest, eased by the model: hx `sd`)
export const GRIP = Object.freeze({ x: 0.48, y: 0.98, z: -0.17, drop: 0.18 });

// a hand on a point, in closed form for person.js's arm (the art pass's reach): HAND[0..2] the point for the grip, metres;
// HAND[3] how far the elbow stands out; HAND[4] the miss. Numbers in and out of an array: nothing is made per frame
const HAND = new Float64Array(5);
function reach(p, o, C, side) {
  const B = C.B, S = C.S;
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, dy = HAND[1] / S - B.legLen - B.hipsH - B.waistH * Math.cos(sx), dz = HAND[2] / S - B.waistH * Math.sin(sx);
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

registerPose('spinneret', {
  origin: 'floor',
  pose(p, o, C) {
    const h = C.hold, w = C.t * TAU;
    stand(p);
    o.follow = true;
    // how far down the spars are: the model's own eased number near her, the server's flag for a far figure
    const sd = h.sd === undefined ? (h.rest ? 1 : 0) : c01(h.sd);
    // weary she sinks a little forward and her weight shifts; fighting she turns from one side to the other
    p.spineX = -0.05 * C.sa - 0.02; p.chestX = (p.chestX || 0) - 0.08 * C.sa + 0.02 * sd;
    p.spineZ = 0.025 * Math.sin(w * 0.045 + C.ph);
    p.chestY = 0.16 * C.sg * Math.sin(C.t * 2.3 + C.ph);
    p.headX = (p.headX || 0) + 0.14 * C.sa;
    // she watches what is being wound: up and to her left, to the comb, and back
    if (h.m === 'watch') { p.headY = (p.headY || 0) + 0.42 + 0.14 * Math.sin(w * 0.11 + C.ph); p.headX -= 0.1; }
    else if (C.md.talk) p.headY = (p.headY || 0) + 0.34 * C.side;
    else p.headY = (p.headY || 0) + 0.12 * Math.sin(w * 0.06 + C.ph);
    // the hands on the knobs: she works them open and shut (nothing else keeps the cold out), more slowly when worn;
    // when she fights, now one and now the other is hauled off its knob and comes back
    const pump = Math.sin(w * 0.45 + C.ph), lift = 0.012 * (pump > 0 ? pump : 0) * (1 - C.sa);
    const pl = Math.sin(C.t * 1.9 + C.ph), pr = Math.sin(C.t * 1.7 + C.ph + 2.2);
    const y = GRIP.y - GRIP.drop * sd - 0.005;                    // (her soles stand 0.085 up: her palms a hand's height over the points)
    let off = pl > 0 ? C.sg * pl : 0;
    HAND[0] = -GRIP.x; HAND[1] = y + lift + 0.07 * off; HAND[2] = GRIP.z - 0.01 * off; HAND[3] = 0.16;
    reach(p, o, C, -1);
    off = pr > 0 ? C.sg * pr : 0;
    HAND[0] = GRIP.x; HAND[1] = y + lift + 0.07 * off; HAND[2] = GRIP.z - 0.01 * off;
    reach(p, o, C, 1);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.85,
  gallery: [
    { hold: { m: 'endure', sd: 0 }, label: 'at the spars' },
    { hold: { m: 'watch', sd: 1 }, label: 'spars lowered, watching it wind' },
    { hold: { m: 'struggle', sg: 1, sd: 0 }, s: { expr: ['scared', 0.7] }, label: 'pulling crooked on purpose' },
    { hold: { m: 'sag', sa: 1, sd: 1 }, label: 'light-headed' },
  ],
  checks(T) {
    const out = [], a = T.pose({ k: 'spinneret', m: 'endure', sd: 0 });
    out.push([HAND[4] < 0.01, 'spinneret: her hand closes on the knob (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    out.push([Math.abs(a.gx) < 0.01 && a.lie < 0.01, 'spinneret: she stands upright, not leaned back, not lying']);
    T.pose({ k: 'spinneret', m: 'endure', sd: 1 });
    out.push([HAND[4] < 0.02, 'spinneret: and still on it with the spars lowered (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});

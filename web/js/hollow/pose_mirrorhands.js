// pose_mirrorhands.js - her pose at Mirror Hands: on a stool, upright, her forearms forward in the two glass sleeves, her hands
// making her trade's motions on nothing. The hands are solved onto moving points (so every height reaches them), and the kind
// lays the sleeves round the forearms where they really are (kind_mirrorhands.js).
//   hold.sk  whose motion: 0 weaving, 1 carving, 2 kneading, 3 stitching, 4 setting a bone, 5 strings; -1 her hands in her lap
//   hold.fd  how true she works (0.2..1, the server's): under 0.9 a quiet wrong turn comes into it, more the lower it is
import { SEATS, c01, seat, flinch, kickEnv, registerPose, TAU } from './poses.js';

// Where a woman of middle size has her hands at home, in her seat's frame (x to her right, y up from the seat, z to her back: she
// faces -z), metres. Her own body moves it (below): as far apart as her shoulders, so that the sleeves run side by side; clear of
// her chest by the sleeve's mouth and of her thighs by its half depth, whatever the trade does with them.
export const HOME = Object.freeze({ x: 0.26, y: 0.48, z: -0.42 });
// The trades' own beats, Hz (dev_mirrorhands.HZ is the same list: the panel's line moves as her hands do)
export const BEAT = Object.freeze([1.1, 0.7, 0.6, 1.0, 0.35, 1.4]);
// how far each trade carries a hand back toward her and down (m): room her home keeps for it
const BACK = Object.freeze([0.035, 0.07, 0.055, 0.04, 0.034, 0.05]), DOWN = Object.freeze([0.02, 0.03, 0.045, 0.02, 0.008, 0.05]);
const LAP_X = 0.13, LAP_Y = 0.36, LAP_Z = -0.27;

// ---- a hand on a point (the handbook's closed form for person.js's arm): HAND[0..2] the point for the grip, seat frame, metres;
// HAND[3] how far the elbow stands out (rad); side -1 her left, 1 her right. HAND[4]: how far the grip stays from the point (m).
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

registerPose('mirrorhands', {
  seat: 'stool', seatH: SEATS.stool.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, t = C.t, ph = C.ph, sg = C.sg, sa = C.sa;
    seat(p, C.B, o, C.px);
    p.spineX -= 0.04 + 0.04 * sa; p.chestX -= 0.05 + 0.03 * sa;                    // over her work; lower as she tires
    p.chestY = 0.05 * sg * Math.sin(t * 2.3 + ph);
    p.headX = (p.headX || 0) + 0.1 - 0.16 * sa;                                             // she watches her hands
    // (a fright goes through her back and head; her hands are held by nothing, but the sleeves are where they were)
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    const sk = Number.isFinite(h.sk) ? h.sk | 0 : 0;
    // the two hands' places off their homes (x is mirrored for neither: + is always her right)
    let lx = 0, ly = 0, lz = 0, rx = 0, ry = 0, rz = 0;
    if (sk < 0 || sk > 5) {                                                        // let be: one hand in the other, still twitching
      const tw = 0.006 * Math.max(0, Math.sin(t * 5.1 + ph)) * Math.max(0, Math.sin(t * 0.7 + ph));
      HAND[3] = 0.1;
      HAND[0] = -LAP_X; HAND[1] = LAP_Y + tw; HAND[2] = LAP_Z; reach(p, o, C, -1);
      HAND[0] = LAP_X; HAND[1] = LAP_Y; HAND[2] = LAP_Z + tw; reach(p, o, C, 1);
    } else {
      const w = TAU * BEAT[sk] * t + ph, s = Math.sin(w), c = Math.cos(w), k = 1 - 0.45 * sa;      // (tired: smaller, never slower - a beat that changes jumps)
      if (sk === 0) {                                                              // weave: throw, catch, and the beat pulled home
        const beat = Math.max(0, Math.sin(2 * w + 0.9));
        lx = 0.045 * s; rx = 0.045 * s; ly = 0.02 * c; ry = -0.02 * c; lz = 0.035 * beat; rz = 0.035 * beat;
      } else if (sk === 1) {                                                       // carve: the left holds the work, the right draws the blade
        const u = (w / TAU) % 1, cut = u < 0.7 ? u / 0.7 : (1 - u) / 0.3;
        lx = 0.03; ly = 0.012 * s; rx = -0.03 * cut; ry = -0.03 * cut + 0.02; rz = 0.09 * cut - 0.02;
      } else if (sk === 2) {                                                       // knead: heels of both hands, one after the other, down and away
        const c2 = Math.sin(w - 0.7);
        ly = -0.045 * s; ry = -0.045 * c2; lz = 0.02 - 0.035 * c; rz = 0.02 - 0.035 * Math.cos(w - 0.7);
      } else if (sk === 3) {                                                       // stitch: the left holds the hem, the right draws the thread up
        const up = Math.max(0, s);
        lx = 0.02; ly = 0.02; lz = 0.02; rx = -0.02 + 0.05 * up; ry = -0.02 + 0.08 * up; rz = 0.04 * up;
      } else if (sk === 4) {                                                       // set a bone: two hands drawing apart, slowly, and listening
        lx = -0.022 * s; rx = 0.022 * s; ly = 0.008 * Math.sin(3 * w); ry = 0.02; lz = 0.02; rz = 0.02 + 0.014 * s;
      } else {                                                                     // strings: the left high on the neck, the right over the hole
        lx = -0.01 + 0.012 * Math.sin(w * 0.37); ly = 0.045; lz = 0.02 + 0.018 * Math.sin(w * 0.25); rx = -0.02; ry = -0.05 * Math.abs(s); rz = 0.05;
      }
      // the wrong turn she puts into it: slow, small, never on the beat (outward: the sleeves stay apart)
      const fd = h.fd, bad = Number.isFinite(fd) ? c01((0.9 - fd) * 1.4) : 0, e = bad * Math.max(0, Math.sin(w * 0.31 + 1.3));
      lx = lx * k - 0.03 * e; ly = ly * k; lz = lz * k + 0.02 * e; rx = rx * k; ry = ry * k + 0.035 * e; rz = rz * k;
      const off = sg * Math.max(0, s) * 0.015;                                     // (fighting: she draws them back an inch, now and again)
      const B = C.B, S = C.S, big = S > 0.056 ? Math.min(1.16, S / 0.056) : 1;
      const wide = Math.max(0.2, (B.chestW + B.armW) * 0.5 * S);
      const deep = Math.min(HOME.z * big, -(B.chestD * 0.5 + 0.4) * S - 0.17 - BACK[sk]);
      const over = (o.hipsY + B.legD * 0.5) * S + (B.armD * 0.5 * S + 0.012) * 1.25 + 0.05 + DOWN[sk];
      const high = Math.max(HOME.y * big - 0.03 * sa, over);                       // (tired, they sink: to her lap's height and no lower)
      HAND[3] = 0.04;
      HAND[0] = -wide + lx; HAND[1] = high + ly; HAND[2] = deep + lz + off; reach(p, o, C, -1);
      HAND[0] = wide + rx; HAND[1] = high + ry; HAND[2] = deep + rz + off; reach(p, o, C, 1);
    }
  },
  head: 0.8,
  gallery: [
    { seat: 'stool', hold: { m: 'work', sk: 0, fd: 1 }, label: 'weaving on nothing' },
    { seat: 'stool', hold: { m: 'work', sk: 3, fd: 1 }, label: 'stitching' },
    { seat: 'stool', hold: { m: 'defiant', sk: 1, fd: 0.3 }, label: 'carving it wrong' },
    { seat: 'stool', hold: { m: 'watch', sk: -1 }, label: 'let be' },
  ],
  checks(T) {
    const out = [];
    for (let sk = 0; sk < 6; sk++) {
      const r = T.pose({ k: 'mirrorhands', m: 'work', sk, fd: 1 });
      out.push([Math.abs(r.gx) < 0.01 && r.lie < 0.01 && HAND[4] < 0.006, 'mirrorhands: trade ' + sk + ' upright, the hand on its path (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    }
    T.pose({ k: 'mirrorhands', m: 'watch', sk: -1 });
    out.push([HAND[4] < 0.01, 'mirrorhands: let be, her hand lies in her lap (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
  },
});

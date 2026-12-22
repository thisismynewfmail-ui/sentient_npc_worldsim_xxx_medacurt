// What people do with their bodies about weapons, beyond holding them and being struck by them: the poses person.js
// update() lays over (or in place of) whatever they are at. Written like its own: p.* are the joints' targets, a positive
// lean, spineX or chestX bows the trunk forward, headX the chin down; left arm out is shLZ -, right shRZ +.
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };

// on fire and running with it: the arms beating at the flames, then thrown up and out, never still; the head back. Returns
// how far they lean
export function ablazePose(p, t, seed) {
  const a = t * 1.9 + seed, w = Math.sin(a), hi = smooth(w * 3 - 0.4), lo = smooth(-w * 3 - 0.4), beat = Math.sin(t * 17), b2 = Math.sin(t * 17 + 2.2);
  // each arm in turn: flung up, or slapping at the chest and the other shoulder
  p.shLX = 0.95 + 0.35 * beat + 0.5 * hi; p.shLY = -0.75 * (1 - hi); p.shLZ = -0.1 - 1.7 * hi + 0.2 * b2 * hi; p.elL = 1.75 - 0.5 * beat - 1.1 * hi;
  p.shRX = 0.95 + 0.35 * b2 + 0.5 * lo; p.shRY = 0.75 * (1 - lo); p.shRZ = 0.1 + 1.7 * lo + 0.2 * beat * lo; p.elR = 1.75 - 0.5 * b2 - 1.1 * lo;
  p.wrL = 0.4 * beat; p.wrR = 0.4 * b2;
  p.chestY = 0.28 * Math.sin(t * 6.3); p.chestZ = 0.1 * Math.sin(t * 4.1 + 1);
  p.headX = -0.32 + 0.12 * Math.sin(t * 7.7); p.headY = 0.4 * Math.sin(t * 5.1); p.headZ = 0.16 * Math.sin(t * 6.1 + 2);
  return -0.05;
}

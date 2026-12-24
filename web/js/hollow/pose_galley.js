// The Galley's pose (docs/hollow-kinds/galley.md; CLIENT 6.25): seated upright on her bench facing the drum, both hands on
// the loom of an oar that lies across her lap toward the keel. Her hands are ON it: the oar's angle comes with the hold
// (kind_galley.js hx: `fi`, `li`, `ship`), and the arms are solved from where the loom is, so the woman, the wood and the
// crank are one motion - at the drum's stroke, late behind it, dragged against it, or adrift when the crank stands.
import { SEATS, c01, seat, flinch, kickEnv, registerPose } from './poses.js';

// The oar in HER SEAT'S FRAME, metres (x to her right, y up from the bench, z to her back; the keel lies on the side `-bank`:
// bank 1 for the even slots, whose benches stand at x = +2). The model draws the same oar from these numbers.
//   px, py, pz: the oarlock it pivots in, seen from the seat; hand: her two hands on it, measured out from the pivot; end: the
//   butt of the loom; amp: how far it swings each way (rad); lift: how far it rises on the way back; in: the pivot to the pin
//   that takes it at the rack; stow: where it lies when it is shipped (rad: the loom forward, along the keel)
export const OAR = Object.freeze({ px: 0.62, py: 0.325, pz: -0.305, hand: Object.freeze([0.36, 0.87]), end: 0.925, amp: 0.16, lift: 0.05, in: 1.08, stow: 1.25 });
const IN = OAR.hand[0], OUT = OAR.hand[1], PX = OAR.px, PY = OAR.py, PZ = OAR.pz, AMP = OAR.amp, LIFT = OAR.lift;      // (a pose reads plain numbers)
export const DRIVE = 0.45;                                   // the share of a stroke that is the pull

// the stroke's place for its phase u: 0 at the catch (arms out), 1 at the finish (the loom at her)
export function pull(u) { const v = u - Math.floor(u); return 0.5 - 0.5 * Math.cos(Math.PI * (v < DRIVE ? v / DRIVE : 1 + (v - DRIVE) / (1 - DRIVE))); }

// ---- a hand on a point: closed form for person.js's arm (shoulder turned Z, X, Y; the elbow bends about X), after the torso
// is set. HAND[0..2]: the point for the middle of the closed hand, seat frame, metres; HAND[3]: how far the elbow stands out;
// side -1 her left, 1 her right; HAND[4]: how far the grip stays from the point (m). Nothing is made.
const HAND = new Float64Array(5), LAST = new Float64Array(6);        // (LAST[4]: how far her head is turned, LAST[5]: how far she leans, for the checks)
function reach(p, o, C, side) {
  const B = C.B, S = C.S;
  // the chest's frame: the spine leans by sx at the hips' top, the chest by cx more (> 0 is BACK), then turns by chestY
  const sx = o.lean * 0.6 + (p.spineX || 0), a = sx + o.lean * 0.4 + (p.chestX || 0), cy = p.chestY || 0;
  const dx = HAND[0] / S, dy = HAND[1] / S - o.hipsY - B.hipsH - B.waistH * Math.cos(sx), dz = HAND[2] / S - B.waistH * Math.sin(sx);
  const y1 = dy * Math.cos(a) + dz * Math.sin(a), z1 = dz * Math.cos(a) - dy * Math.sin(a);
  const tx = dx * Math.cos(cy) - z1 * Math.sin(cy) - side * (B.chestW + B.armW) / 2, ty = y1 - B.chestH + 1.5, tz = dx * Math.sin(cy) + z1 * Math.cos(cy);
  // the elbow for the distance (the bar lies a third of a pixel short of her fingers' end); w: the grip from the shoulder with the arm not yet turned
  const A = B.upperArm - 1.5, L = B.lowerArm - 0.3, b = Math.sqrt(L * L + 0.09);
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
  LAST[side < 0 ? 1 : 2] = HAND[4];
  if (side < 0) { p.shLX = x; p.shLY = y; p.shLZ = z; p.elL = e; LAST[0] = e; } else { p.shRX = x; p.shRY = y; p.shRZ = z; p.elR = e; LAST[3] = e; }
}

registerPose('galley', {
  seat: 'bench', seatH: SEATS.bench.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, bank = C.slot % 2 === 0 ? 1 : -1;
    // 1. where the oar is: as the model says, else from the stroke's phase alone (the gallery, a snapshot without its device)
    const ship = c01(h.ship) * 1, own = !(typeof h.fi === 'number' && h.fi - h.fi === 0);
    let fi, li;
    if (own) {
      let u = typeof h.u === 'number' ? h.u * 1 : C.t * 0.4;
      u -= Math.floor(u);
      const e = 0.5 - 0.5 * Math.cos(Math.PI * (u < DRIVE ? u / DRIVE : 1 + (u - DRIVE) / (1 - DRIVE)));
      fi = AMP * (1 - 2 * e); li = LIFT * Math.sin(Math.PI * (u < DRIVE ? 0 : (u - DRIVE) / (1 - DRIVE)));
    } else { fi = h.fi * 1; li = c01(h.li) * 1; }                // (times one: numbers in hand, never boxed)
    // 2. the body follows the oar: forward to the catch and turned with it (the outer shoulder leads), back through the pull; her legs push. Spent, or the oar in: she
    //    sits slumped a little forward over her knees, her hands in her lap
    const on = 1 - ship;
    let e = 0.5 - 0.5 * fi / AMP;
    e = e < 0 ? 0 : e > 1 ? 1 : e;
    seat(p, C.B, o, C.px);
    p.hipLX = 1.42; p.hipRX = 1.42; p.knL = -1.2 + 0.12 * e * on; p.knR = p.knL;
    const sag = C.sa * (1 - 0.7 * on * (1 - e));               // (tired she hangs lower at the finish; at the catch she is bent as far as she goes)
    p.spineX += on * (-0.21 + 0.23 * e) - 0.1 * ship - 0.05 * sag;
    p.chestX += on * (-0.4 + 0.52 * e) - 0.14 * ship - 0.06 * sag;
    p.chestY = 0.16 * bank * (1 - e) * on + 0.05 * C.sg * Math.sin(C.t * 2.1 + C.ph);
    p.headX = (p.headX || 0) - 0.3 * (1 - e) * on - 0.05 + 0.2 * C.sa * on + 0.22 * ship;      // (bent into the catch she keeps her face up, to the drum)
    if (h.m === 'resist') p.headX -= 0.16;                    // (holding it back she looks up, at the drum)
    if (h.m === 'shield') { p.headX += 0.2; p.chestX -= 0.08 * (ship + on * e); }     // (the crown burned: her head goes down between her shoulders, her hands stay shut on the oar)
    if (h.m === 'talk') p.headY = (p.headY || 0) + 0.24 * bank;          // (a whisper: toward the bench across the keel)
    LAST[4] = p.headY || 0; LAST[5] = p.spineX + p.chestX;
    // 3. the hands, last: on the loom wherever it is; as it slides home they let it go and come to her knees
    HAND[3] = 0.08;
    const c = Math.cos(fi), s = Math.sin(fi);
    const rl = bank > 0 ? IN : OUT, rr = bank > 0 ? OUT : IN;
    HAND[0] = bank * (rl * c - PX) * on - 0.1 * ship; HAND[1] = (PY + rl * li) * on + 0.17 * ship; HAND[2] = (PZ - rl * s) * on - 0.27 * ship;
    reach(p, o, C, -1);
    HAND[0] = bank * (rr * c - PX) * on + 0.1 * ship; HAND[1] = (PY + rr * li) * on + 0.17 * ship; HAND[2] = (PZ - rr * s) * on - 0.27 * ship;
    reach(p, o, C, 1);
    // 4. what happens round her: a start, the arc of a neighbour's crown, a cry - the arms and the head, never the knees
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.6,
  gallery: [
    { seat: 'bench', hold: { m: 'row', u: 0 }, label: 'the catch: arms out, the drum beats' },
    { seat: 'bench', hold: { m: 'row', u: 0.24 }, label: 'the pull' },
    { seat: 'bench', hold: { m: 'row', u: 0.45 }, label: 'the finish' },
    { seat: 'bench', hold: { m: 'resist', sg: 1, u: 0.12 }, s: { expr: ['angry', 0.6] }, label: 'holding it back' },
    { seat: 'bench', hold: { m: 'slump', sa: 0.9, ship: 1 }, label: 'the oar shipped, spent' },
  ],
  checks(T) {
    const out = [];
    for (const s of [0, 1]) {
      let lo = 9, hi = -9, fore = 9, back = -9, miss = 0, pitch = 0, at = '';
      for (const u of [0, 0.1, 0.2, 0.3, 0.45, 0.6, 0.75, 0.9]) {
        const r = T.pose({ k: 'galley', m: 'row', s, u });
        miss = Math.max(miss, LAST[1], LAST[2]); at += ' ' + u + ':' + Math.round(LAST[1] * 1000) + '/' + Math.round(LAST[2] * 1000); pitch = Math.max(pitch, Math.abs(r.gx || 0));
        const el = LAST[s ? 0 : 3]; lo = Math.min(lo, el); hi = Math.max(hi, el); fore = Math.min(fore, LAST[5]); back = Math.max(back, LAST[5]);
      }
      out.push([pitch < 0.01, 'galley: she sits upright on her bench, bank ' + s]);
      out.push([miss < 0.02, 'galley: her hand lies on the oar all through the stroke (off by ' + (miss * 1000).toFixed(1) + ' mm at ' + at + '), bank ' + s]);
      out.push([hi - lo > 0.35 && back - fore > 0.6, 'galley: she rows with her back and her elbows bend with the pull (' + fore.toFixed(2) + ' .. ' + back.toFixed(2) + ', ' + lo.toFixed(2) + ' .. ' + hi.toFixed(2) + '), bank ' + s]);
    }
    // a whisper goes across the keel: the even slots sit at +x, so toward it is her left (headY > 0), the odd ones' their right
    for (const s of [0, 1]) {
      const bank = s ? -1 : 1, turned = (m) => { T.pose({ k: 'galley', m, s, u: 0.2 }); return LAST[4]; }, d = turned('talk') - turned('row');
      out.push([d * bank > 0.15, 'galley: whispering she turns to the bench across the keel, bank ' + s + ' (' + d.toFixed(2) + ')']);
    }
    out.push([OAR.hand[1] < OAR.end && Math.abs(pull(0)) < 1e-9 && Math.abs(pull(DRIVE) - 1) < 1e-9, 'galley: her hands are on the loom; the pull runs from the catch to the finish']);
    return out;
  },
});

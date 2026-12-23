// kind_yoke.js - the Twin Yoke: one dead thing, buried to the brows in the well. Its skull is the pivot; out of the crown a
// neck of vertebrae carries the beam, twelve metres of one spine, great vertebrae by the skull and small ones at the ends; the
// forked process of the pivot holds its stays; at each end a jawbone hangs from two cords and lies across a woman's shoulders. The beam's rocking works the skull's own lower jaw, the jaw pumps, and the water comes out of the
// mouth into a trough and round through two throats to three caged cisterns behind the skull.
//
// WHAT EACH PART SHOWS: the beam's swing - st.sr (level: st.lock); its reach - st.bias; the bars - who stands there, and
// how deep she bends (st.car: who carries for both); the jaw and the piston - the pump at work; the water from the mouth -
// that it delivers (none when st.vlv); the cisterns - st.cis; the sockets' light - the deck's power and the Looks.
import * as THREE from 'three';
import { setHex, mergeX, sweep, latheX, tubeGrid, spineColumn, rootFlare, boneKnot, tendonWrap, ribBand, longBone, frameAt,
  knuckles, pathArc, webbing } from './biomech.js';
import { setWord } from './bmat.js';
import { DROP } from './pose_yoke.js';                      // (how far her shoulders come down: the bar follows them)
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan, metres: x east, y up from the anchor cell's floor, z south (the stand and the skull's face are north, -z)
const BY = 2.36;                                   // the beam's axis at the pivot
const END = 6.0;                                   // half the beam: the women stand right under its ends
const HC = [0, 1.08, -0.08], HR = [0.72, 0.74, 0.82];      // the cranium
const ORB = [0.33, 1.13, -0.66];                   // an eye socket's middle (the other mirrored)
const MORE = [[0.43, 1.47, 0, 0.1]];               // the smaller pair behind and over them: x, y, (z), how wide
const HINGE = [0, 0.74, 0.02];                     // the lower jaw's hinge
const MOUTH = [0, 0.6, -1.17], WATER_Y = 0.265;
const TROUGH = [[-0.62, 0.275, -1.24], [-0.3, 0.255, -1.3], [0.3, 0.255, -1.3], [0.62, 0.275, -1.24]];
const WELL = [0, 0, -0.78];
const CIS = [[-1.18, 0.74, 1.42, 0.27], [0.04, 1.12, 1.98, 0.3], [1.14, 0.8, 1.2, 0.25]];     // x, z, height, radius
const THETA = 0.0085;                              // the swing at the hive's bias (rad): an end travels as far as her shoulders do
const HANG = 1.3, STAND_SH = 1.2;                  // an empty bar's height; a middling woman's shoulders over the floor
const PX0 = 0.05, HALF0 = 0.27;                    // the bar is drawn for this many metres a skin pixel, and this half width
const mir = (p) => [-p[0], p[1], p[2]];
const dip = (x) => -0.012 * x * x * 0.25;          // the beam droops a little toward its ends

// the cranium: dry bone, in plates.  Where the skin of it lies, asked by a direction from its middle: everything that grows on it is laid on this
function skin(x, y, z, off = 0) {
  const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l;
  const front = Math.max(0, -z), k = 1 + 0.075 * Math.exp(-(x * x) / 0.012) * Math.max(0, y) + 0.05 * Math.exp(-((z - 0.72) ** 2) / 0.02) * Math.max(0, y + 0.3);     // the keel, the ridge of the nape
  let X = x * HR[0] * k, Y = y * HR[1] * k, Z = z * HR[2] * k * (z > 0 ? 1.06 : 1);
  X *= 1 - 0.16 * front * Math.max(0, 0.3 - y);                                              // narrowing to the cheek
  X *= 1 - 0.2 * Math.exp(-((z + 0.02) ** 2) / 0.05 - ((y - 0.12) ** 2) / 0.1);                // hollow at the temples, behind the arch
  for (const s of [-1, 1]) {
    const dx = X - s * ORB[0], dy = Y + HC[1] - ORB[1] - s * dx * 0.45, d2 = (dx * dx) / 0.03 + (dy * dy) / 0.016;
    Z += 0.42 * front * Math.exp(-d2 * d2);                                                   // the socket, pressed deep in
    for (const [ox, oy, , w] of MORE) { const ex = X - s * ox, ey = Y + HC[1] - oy, e2 = (ex * ex + ey * ey) / (w * w); Z += 2.4 * w * front * Math.exp(-e2 * e2); }
    X += s * 0.08 * Math.exp(-((Z + 0.3) * (Z + 0.3)) / 0.05 - ((dy + 0.24) * (dy + 0.24)) / 0.012);     // the cheekbone
  }
  return [X + (off * x) + HC[0], Y + off * y + HC[1], Z + off * z + HC[2]];
}
function cranium(q) {
  const n = q < 0.7 ? 9 : 17, prof = [];
  for (let i = 0; i <= n; i++) { const a = -1.12 + (i / n) * (Math.PI / 2 + 1.12); prof.push([Math.max(0.001, Math.cos(a)), Math.sin(a)]); }
  const g = latheX(prof, { q: 1, seg: q < 0.7 ? 18 : 32 }), P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const p = skin(P.getX(i), P.getY(i), P.getZ(i)); P.setXYZ(i, p[0], p[1], p[2]); }
  g.computeVertexNormals();
  return g;
}
// the seams between its plates: black and jagged, half sunk in the bone (directions from its middle; the right side's)
const SEAMS = [[[0.02, 1, -0.32], [0.35, 0.9, -0.2], [0.75, 0.62, -0.12], [1, 0.2, 0.02]], [[0.02, 0.8, 0.62], [0.4, 0.66, 0.68], [0.8, 0.3, 0.55], [1, -0.1, 0.4]],
  [[1, 0.2, 0.02], [0.95, 0.42, 0.3], [0.8, 0.3, 0.55]]];
function seam(D3, s, n) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n * (D3.length - 1), a = Math.min(D3.length - 2, Math.floor(u)), f = u - a, A = D3[a], B = D3[a + 1], j = (i % 2 ? 0.045 : -0.045) * (i % 3 ? 1 : 0.5);
    out.push(skin(s * (A[0] + (B[0] - A[0]) * f), A[1] + (B[1] - A[1]) * f + j * 0.5, A[2] + (B[2] - A[2]) * f + j, 0.004));
  }
  return out;
}
// how far forward the bare egg stands at (x, y): what lies on the face is laid on this
const face = (x, y, off = 0.02) => HC[2] - off - HR[2] * Math.sqrt(Math.max(0, 1 - (x / HR[0]) ** 2 - ((y - HC[1]) / HR[1]) ** 2));
// a U of bone: the tooth row's line at height y, half width w, front at z
const uPath = (w, y, back, front) => [[-w, y, back], [-w * 0.94, y, back + (front - back) * 0.45], [-w * 0.6, y - 0.01, front * 0.9 + back * 0.1], [0, y - 0.02, front],
  [w * 0.6, y - 0.01, front * 0.9 + back * 0.1], [w * 0.94, y, back + (front - back) * 0.45], [w, y, back]];

// a row of teeth along a jaw's line: long thin prongs of uneven length, the middle ones longest, raked back
function teeth(list, line, dir, far, n) {
  const N = far ? Math.ceil(n / 2) : n;
  for (let i = 0; i < N; i++) {
    const t = (i + 0.5) / N, F = frameAt(line, t), l = (0.1 + 0.07 * Math.sin(Math.PI * t)) * (0.75 + 0.5 * ((i * 5) % 4) / 3), P = F.P;
    list.push(sweep([[P.x, P.y - dir * 0.03, P.z], [P.x * 1.02, P.y + dir * l * 0.55, P.z - 0.02], [P.x * 0.97, P.y + dir * l, P.z + 0.025]], (u) => 0.026 * (1.1 - 0.95 * u), { q: 1, radial: far ? 3 : 4, nseg: far ? 2 : 3 }));
  }
}
// the bar across her shoulders: a jawbone worn from behind.  Its arch lies low, behind the shoulder blades, so her head can go back; its rami rise over
// the shoulders outside her head and arms and come down in front to a grip across each palm.
// Origin: the middle of the line between her shoulder joints; her hands' ends come to (+-HALF0, 1.0 px, -5.2 px), the grips lie across the palms just before that
const CLAW = [-0.118, 0.385];                                         // the tip of a claw of the beam (y, z): a cord comes out of the knot there
const LUG = [0.365, 0.18, 0.03];                                      // where a cord is tied to it (the other mirrored)
function bar(q) {
  const w = HALF0, gy = 1.0 * PX0 + 0.045, gz = -5.2 * PX0 - 0.04, far = q < 0.7, half = [[0.43, gy + 0.01, gz - 0.01], [0.43, 0.145, gz + 0.07], [0.385, 0.175, -0.08], [0.365, 0.168, 0.06], [0.32, 0.07, 0.195], [0.19, -0.08, 0.235]];
  const u = [...half.map(mir), [0, -0.115, 0.235], ...half.slice().reverse()];
  const L = [sweep(u, (t) => 0.034 + 0.012 * Math.cos((t - 0.5) * TAU), { q, radial: far ? 5 : 8, segs: far ? 20 : 12, profile: [[1, 0], [0.7, 0.6], [0, 0.72], [-0.7, 0.6], [-1, 0], [-0.7, -0.5], [0, -0.6], [0.7, -0.5]].reverse() })];
  for (const s of [-1, 1]) {
    L.push(sweep([[s * 0.445, gy, gz], [s * w, gy + 0.006, gz], [s * (w - 0.045), gy, gz]], (t) => 0.02 * (1 - 0.35 * t), { q: 1, radial: far ? 4 : 6, nseg: far ? 2 : 5, cap: true }));      // the grip
    L.push(boneKnot([s * LUG[0], LUG[1], LUG[2]], 0.045, { q: far ? 0.3 : 0.5, seed: 5 + s }));                                                                                          // the lug its cord is tied to
    if (!far) L.push(knuckles([[s * 0.345, 0.13, 0.15], [s * 0.21, -0.06, 0.24]], { r: 0.022, out: [0, 0.3, 1], q: 0.35, seed: 9 + s }));
  }
  if (!far) L.push(knuckles([[-0.07, -0.11, 0.245], [0.07, -0.11, 0.245]], { r: 0.026, out: [0, 0, 1], q: 0.4, seed: 14 }));
  return mergeX(L);
}
function shapes(g) {
  if (g.yokeBar) return;
  g.yokeBar = bar(1);
  // the cisterns' water: one shape, one level (aT the height fraction in each), and the trough's still surface (always wet)
  const column = (q) => {
    const L = CIS.map(([x, z, h, r]) => latheX([[0, 0], [r * 0.72, 0.01], [r * 0.8, h * 0.3], [r * 0.76, h * 0.7], [r * 0.6, h], [0, h]], { q, seg: 12 }).translate(x, 0.2, z));
    const t = sweep(TROUGH.map((c) => [c[0] * 0.94, WATER_Y, c[2]]), 0.165, { q, segs: 14, up: [0, 1, 0], aR: true, profile: [[0.02, 0.76], [0.02, 0], [0.02, -0.76], [0, 0]] });
    const a = t.attributes.aT; for (let i = 0; i < a.count; i++) a.setX(i, 0.001);
    L.push(t);
    return mergeX(L);
  };
  g.yokeWater = column(1); g.yokeWaterFar = column(0.45);
  // the water from the mouth: strands between the front teeth, each from its gap down into the trough (aT 0 at the teeth, 1 in the water)
  const low = WATER_Y - 0.03 - MOUTH[1];
  g.yokeSpurt = mergeX([[-0.125, 0.017, 0.4], [-0.045, 0.028, 1.9], [0.04, 0.022, 3.1], [0.115, 0.014, 5.2]].map(([x, w, k]) => sweep([[x * 0.9, 0.03, 0.07], [x, -0.03, -0.03], [x * 1.08 + 0.008 * Math.sin(k), low * 0.5, -0.1], [x * 1.15, low, -0.125]],
    (t) => w * (1 - 0.35 * t + 0.16 * Math.sin(t * 9 + k)), { q: 1, nseg: 8, radial: 5, profile: FLATTISH, aT: 'frac' })));
  // a thread of light in the depth of a socket (one size: the smaller pair is this scaled)
  g.yokeEye = sweep(pathArc([0, 0, 0], 1, 2.0, 5.6, 12, 'z'), (t) => 0.16 * Math.sin(Math.PI * (0.06 + 0.88 * t)), { q: 1, radial: 4, nseg: 10 });
}
// the floor spine's section, [height, across] (its foot at the floor; wide and high enough to close over a socket block: 0.63 square, 0.625 high)
// and where its rings lie: three to a vertebra, one in the pinch between
const VERTEBRA = [[-0.02, -0.54], [0.36, -0.51], [0.65, -0.37], [0.75, -0.12], [0.75, 0.12], [0.65, 0.37], [0.36, 0.51], [-0.02, 0.54]];
const FLOOR_TS = [0.66];
for (let n = 1; n < 6; n++) FLOOR_TS.push(...(n > 1 ? [n - 0.34] : []), n, n + 0.34, n + 0.5);
for (let i = 0; i < FLOOR_TS.length; i++) FLOOR_TS[i] = (FLOOR_TS[i] - 0.66) / 4.84;
const swell = (x) => 1 + 0.2 * Math.max(0, 1 - Math.abs(x - 1.2) / 1.4);       // the spine is thickest by the skull
const FLOOR_FAR = [0.66, 5.34, 5.5].map((x) => (x - 0.66) / 4.84);
// a scute of the floor spine, [out, along it]: its hind edge stands off, so each rides over the next
const SCUTE = [[0, -1], [0.2, -0.35], [0.36, 0.72], [0.1, 1], [-0.12, 0.1]];
// the trough's section, [height, across]: a half pipe with a lip
const GUTTER = [[0.35, 1.05], [-0.3, 0.98], [-0.9, 0.55], [-1.05, 0], [-0.9, -0.55], [-0.3, -0.98], [0.35, -1.05], [0.42, -0.9], [-0.1, -0.78], [-0.6, -0.42], [-0.74, 0], [-0.6, 0.42], [-0.1, 0.78], [0.42, 0.9]];
// the stroke counter's wheel: ten teeth, raked like a ratchet's
const COG = []; for (let i = 0; i < 10; i++) COG.push([Math.cos(-i / 10 * TAU), Math.sin(-i / 10 * TAU)], [0.72 * Math.cos(-(i + 0.25) / 10 * TAU), 0.72 * Math.sin(-(i + 0.25) / 10 * TAU)]);
const RIB = (a) => [1.15 * Math.cos(a), 0.6 * Math.sin(a)];
const BLADE = (a) => [0.34 * Math.cos(a), 1.25 * Math.sin(a)];
const FORK_Y = 0.42;                                // where the fork is notched for the stays (over the beam's axis)
// the Looks as dev_yoke.py declares them: what a machine nobody has touched is drawn with
const LOOKS = { cistern: '#80e0c0', orbit: '#6fd08a' };
const TIP_Y = BY + dip(END);
const FLATTISH = (a) => [Math.cos(a) * 1.5, 0.42 * Math.sin(a) * (1 + 0.35 * Math.cos(a * 5))];

// where the light hangs in the four sockets: x, y, z, size (the first two the great pair; 1 is the one the player can rob: his left as he stands before it)
const EYES = [-1, 1].map((q) => [q * (ORB[0] - 0.01), ORB[1], ORB[2] + 0.02, 0.075]).concat([-1, 1].map((q) => { const [ox, oy, , w] = MORE[0]; return [q * ox, oy, face(ox, oy, -0.105) - w * 0.66, w * 0.42]; }));
const LATCH = [-0.31, 2.0, -0.33], WHEEL = [0.31, 2.03, -0.26];            // the bar's latch and the stroke counter, before the pivot
const V0 = new THREE.Vector3(), Q0 = new THREE.Quaternion(), WHITE = new THREE.Color(1, 1, 1), COL = new THREE.Color();
const P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), S0 = new THREE.Vector3(), M0 = new THREE.Matrix4();
const UPV = new THREE.Vector3(0, 1, 0), QS = [new THREE.Quaternion().setFromAxisAngle(UPV, -Math.PI / 2), new THREE.Quaternion().setFromAxisAngle(UPV, Math.PI / 2)];
const SH = ['shoulderL', 'shoulderR'];

// the bows a cord can hang in, by half millimetres: made once (a number worked out and handed on would be made anew each frame)
const SAGS = [null]; for (let i = 0; i <= 180; i++) SAGS.push(0.0021 + i * 0.0005);
const c01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);
const FIRST = { dt: 5 };
const DIM = 0.05;                                   // a robbed socket: this much of its light
function stops(v) {
  const t = v.tint;
  const d = v.deep, f = v.foam;
  d.r = t.r * 0.16; d.g = t.g * 0.2; d.b = t.b * 0.26; f.r = 0.45 + 0.55 * t.r; f.g = 0.45 + 0.55 * t.g; f.b = 0.45 + 0.55 * t.b;
}
// the latch's sign (st.clue.latch: three numbers of six, one glyph), steady; it changes in the dark
function showSign(dev, v) {
  const c = dev.st.clue ? dev.st.clue.latch : null, dv = v.clue;
  const w = Array.isArray(c) && c.length === 3 ? (c[0] | 0) * 36 + (c[1] | 0) * 6 + (c[2] | 0) : -1;
  if (w >= 0 && v.word[0] !== w && dv.uI < 0.02) { v.word[0] = w; setWord(dv, v.word); }
  dv.uI += glowStep((w >= 0 && v.word[0] === w ? 1.1 * dev.glowK : 0) - dv.uI);
}

// the two bars and their four cords (taken out of the frame: a frame too long makes its numbers anew each time)
function layBars(D, dev, v, f) {
  const s = v.s, dt = f.dt, st = dev.st;
  const car = st.car | 0, ease = 1 - Math.exp(-dt * 6);
  for (let i = 0; i < 2; i++) {
    const sd = i ? 1 : -1, e = dev.slots[i], m = D._model(e), u = i ? s.u1 : s.u0, held = !!e || !!dev.occ[i];      // (by her place: f.occ is only a list of who is here)
    const tip = TIP_Y + sd * END * s.theta;
    let hy = tip - 1.02, sx = 1, sy = 1, fx = 0, fz = 0;
    if (m) {
      D._toLocal(dev, m.j[SH[0]].getWorldPosition(P0), P0); D._toLocal(dev, m.j[SH[1]].getWorldPosition(P1), P1);
      hy = (P0.y + P1.y) / 2; fx = (P0.x + P1.x) / 2 - sd * END; fz = (P0.z + P1.z) / 2;
      sx = Math.sqrt((P0.x - P1.x) * (P0.x - P1.x) + (P0.z - P1.z) * (P0.z - P1.z)) / 2 / HALF0; sy = m.s / PX0;
    } else if (held) hy = STAND_SH - 0.76 * (car > 0 ? (car === i + 1 ? DROP.carry : DROP.rest) : DROP.own) * u;
    const k = m ? Math.min(1, ease * 4) : ease;
    const B = v.lay, o = i * 5;                             // (eased: height, the two scales, where along and across)
    B[o] += (hy - B[o]) * k; B[o + 1] += (sx - B[o + 1]) * ease; B[o + 2] += (sy - B[o + 2]) * ease; B[o + 3] += (fx - B[o + 3]) * k; B[o + 4] += (fz - B[o + 4]) * k;
    P0.x = sd * END + B[o + 3]; P0.y = B[o]; P0.z = B[o + 4]; S0.x = B[o + 1]; S0.y = B[o + 2]; S0.z = B[o + 2];
    M0.compose(P0, QS[i], S0);
    v.bars.setMatrixAt(i, M0);
    for (let j = 0; j < 2; j++) {
      const z = j ? 1 : -1;
      P0.x = sd * END; P0.y = tip + CLAW[0]; P0.z = z * CLAW[1];
      P1.x = sd * (END + 0.03 * B[o + 2]) + B[o + 3]; P1.y = B[o] + LUG[1] * B[o + 2]; P1.z = B[o + 4] + z * LUG[0] * B[o + 1];
      // a cord does not stretch: it is as long as her lowest stroke wants it, and what it has over hangs in a bow, outwards
      const dx = P0.x - P1.x, dy = P0.y - P1.y, dz = P0.z - P1.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (!j) { v.len[i] = Math.max(d, v.len[i] - 0.006 * dt); if (v.len[i] > d + 0.12) v.len[i] = d + 0.12; }
      V0.x = 0; V0.y = 0; V0.z = -z;
      v.cords.set(i * 2 + j, P0, P1, SAGS[1 + Math.min(180, Math.round(2000 * Math.sqrt(0.375 * d * Math.max(0, v.len[i] - d))))], 0.0125, V0);
    }
  }
  v.bars.instanceMatrix.needsUpdate = true;
  v.cords.commit();
}

const KIND = {
  tier: 'hero',
  at: [0, 1.3, 0],
  origin: [0, 0.0625, 0],                                         // (the middle of the two places: what the tile's g.ax names)
  far: true,
  seats: [[-END, 0.0625, 0, -Math.PI / 2], [END, 0.0625, 0, Math.PI / 2]], pose: 'yoke',
  standin: { on: 'work', off: 'watch', night: 'work', mix: [['talk', 0.2], ['sag', 0.1]] },
  demo: { st: { sr: 14, lock: 0, car: 0, cis: 0.6, vlv: 0, bias: 1, cell: 0 }, st2: { sr: 14, lock: 0, car: 1, cis: 0.85, vlv: 0, bias: 1, cell: 1 }, occ: 2 },
  reads: ['sr', 'lock', 'car', 'cis', 'vlv', 'bias', 'cell'],
  ownGlow: true,
  budget: { draws: 14, drawsFar: 4, tris: 30000 },
  view: [1.3, 9.4, 0.5, 0.42, 2.5], detail: [0, 0.95, -0.5, 2.9, 0.45, 0.14], cam: [10, 3, -0.15],
  beacons: [[0, ORB[1], ORB[2], 0.9, 'glow'], [-4, BY, 0, 0.5, 'glow'], [-2, BY, 0, 0.6, 'glow'], [2, BY, 0, 0.6, 'glow'], [4, BY, 0, 0.5, 'glow'], [0, 1.0, 1.0, 1.4, '#80e0c0', (d) => (0.2 + 0.6 * c01(d.st.cis)) * d.glowK]],
  pick: [[-0.85, 0, -1.45, 0.85, 1.95, 0.9], [-1.5, 0, 0.45, 1.5, 2.3, 1.5], [-6.1, 2.0, -0.2, 6.1, 2.6, 0.2]],
  // the pump's own jobs, at the trough's rim; no catch-all: a hand that guides her has no row here, so it stands and watches
  service: { restart: ['probe', [0.72, 0.5, -1.0], 'wand'], repair: ['thread', [0.72, 0.5, -1.0], null], unjam: ['lever', [0.72, 0.5, -1.0], null] },
  sound: { r: 22, fn: 'yoke' },

  parts(q) {
    const far = q < 0.7, k = far ? 0.45 : 0.8, bone = [], chitin = [], sinew = [];
    // ---- the skull
    bone.push(cranium(q));
    for (const s of [-1, 1]) {
      const m = (p) => (s < 0 ? mir(p) : p);
      if (!far) for (const S3 of SEAMS) chitin.push(sweep(seam(S3, s, 14), 0.017, { q: 1, nseg: 14, profile: [[1, 0], [-0.5, 0.87], [-0.5, -0.87]] }));
      // the socket: a raised rim, thorns grown out of it over the dark; the cup is filled by a black lens, the one glossy thing of the skull (the thread of light in it: v.eyes)
      const W = (a, k2, off) => { const x = ORB[0] + Math.cos(a) * 0.19 * k2, y = ORB[1] + Math.sin(a) * 0.135 * k2 + Math.cos(a) * 0.09 * k2; return [s * x, y, face(x, y, off)]; };
      const nT = far ? 3 : 6, rim = []; for (let i = 0; i < 12; i++) rim.push(W(i / 12 * TAU, 1.12 + 0.05 * Math.sin(i * 2.4), -0.015));
      bone.push(sweep(rim, (t) => 0.036 + 0.014 * Math.sin(t * TAU + 0.6), { q: 1, closed: true, radial: 4, nseg: far ? 7 : 12 }));
      for (let i = 0; i < nT; i++) {
        const a = (i / nT) * TAU + 0.35, o = 1.5 + 0.28 * ((i * 7) % 3);
        bone.push(sweep([W(a, o, -0.05), W(a, 1.2, 0.02), W(a, 0.95, 0.06), W(a, 0.66, 0.03)], (t) => 0.042 * (1 - 0.85 * t * t), { q: 1, radial: far ? 3 : 4, nseg: far ? 2 : 4 }));
      }
      const lens = (x, y, z, R) => { const g = latheX([[R, 0], [R * 0.8, R * 0.42], [R * 0.4, R * 0.66], [0.001, R * 0.72]], { q: 1, seg: far ? 6 : 12 }); g.rotateX(-Math.PI / 2); g.scale(1, 0.78, 1); g.rotateZ(s * 0.42); g.rotateY(-s * 0.3); return g.translate(s * x, y, z); };
      chitin.push(lens(ORB[0] + 0.01, ORB[1], ORB[2] + 0.13, 0.185));
      for (const [ox, oy, , w] of MORE) {
        const at = (a, k2, off) => { const x = ox + Math.cos(a) * w * k2, y = oy + Math.sin(a) * w * k2; return [s * x, y, face(x, y, off)]; };
        for (let i = 0; i < (far ? 1 : 3); i++) { const a = 0.5 + i * 2.2 + ox * 3; bone.push(sweep([at(a, 1.9, -0.04), at(a, 1.3, 0.04), at(a, 0.6, 0.03)], (t) => 0.036 * (1 - 0.82 * t), { q: 1, radial: far ? 3 : 4, nseg: far ? 2 : 4 })); }
        const b = at(0, 0, -0.105); b[0] *= s;
        if (!far) chitin.push(lens(b[0], b[1], b[2], w * 1.0));
      }
      // the cheekbone's arch, thrown wide of the skull: air behind it, where the jaw's muscle goes through
      bone.push(ribBand([m([0.14, 0.88, -1.0]), m([0.46, 0.88, -0.93]), m([0.92, 0.93, -0.42]), m([0.94, 0.98, 0.02]), m([0.66, 1.05, 0.3])], 0.07, { q: k, tip: 0.8, head: 0.7, keelSide: -s, twist: 0.6, maxSegs: far ? 5 : 14 }));
      if (!far) for (const z of [-0.2, 0.0]) sinew.push(sweep([skin(s * 0.8, 0.75, z * 1.6), m([0.8, 1.2, z - 0.04]), m([0.72, 0.86, z - 0.02]), m([0.5, 0.72, 0.02])], (t) => 0.012 + 0.046 * Math.sin(Math.PI * (0.12 + 0.8 * t)), { q: 1, radial: 5, nseg: 6 }));
      // a tusk's root and a smaller one behind it, out of the upper jaw, curving down and forward to a point
      for (const [x, z, R, l] of far ? [[0.31, -1.02, 0.07, 1]] : [[0.31, -1.02, 0.07, 1], [0.38, -0.78, 0.05, 0.7]])
        bone.push(sweep([m([x - 0.04, 0.86, z + 0.05]), m([x + 0.06, 0.74, z - 0.02]), m([x + 0.12, 0.74 - 0.15 * l, z - 0.09 * l]), m([x + 0.09, 0.74 - 0.27 * l, z - 0.2 * l])], (t) => R * (1.15 - 1.05 * t) * (1 + 0.12 * Math.cos(t * 40)), { q: 1, radial: far ? 4 : 7, nseg: far ? 3 : 9 }));
      // roots: the skull holds on to the floor with buttresses of bone, a tendon standing in the bight of each
      for (const [a, len, R] of [[0.62, 0.42, 0.12], [1.25, 1.25, 0.15], [1.9, 1.5, 0.16], [2.62, 0.62, 0.12]]) {
        const c = s * Math.sin(a), d = -Math.cos(a), at = (q2, y) => [c * q2, y, d * q2], e = 0.86 + len;
        if (far && len < 1) continue;
        bone.push(sweep([at(0.66, 0.86), at(0.78, 0.56), at(0.9 + len * 0.16, 0.24), at(0.88 + len * 0.55, 0.08), at(e, -0.02)], (t) => R * (1 - 0.74 * t), { q: 1, radial: far ? 4 : 6, nseg: far ? 4 : 7, knot: 0.24, profile: (b) => [Math.cos(b), 0.72 * Math.sin(b)], up: [0, 1, 0] }));
        if (!far) sinew.push(sweep([at(0.7, 0.98), at(0.86 + len * 0.3, 0.42), at(0.84 + len * 0.68, 0.07)], (t) => 0.026 + 0.03 * Math.abs(t - 0.5), { q: 1, radial: 4, nseg: 5 }));
      }
      // the spine in the floor, out to her plate: a vertebra over each of the hall's five sockets a side, a rib clasping it
      // (a core of sinew; scutes of black horn lie over it like a lobster's tail, each on the next, one gone and one sunk; the rest is bone)
      (far ? chitin : sinew).push(sweep([[s * 0.66, 0, 0], [s * 5.5, 0, 0]], (t) => { const x = 0.66 + 4.84 * t, e = Math.abs(x - Math.round(x)); return (x > 5.4 ? 0.58 : e > 0.42 ? 0.72 : e > 0.25 ? 0.92 : 0.98) * swell(x); },
        { q: 1, ts: far ? FLOOR_FAR : FLOOR_TS, radial: 8, profile: VERTEBRA, up: [0, 1, 0], cap: true }));
      if (!far) for (let x = 1; x < 6; x++) for (const z of [-1, 1]) {
        const lost = s > 0 ? (x === 4 && z < 0 ? 1 : -1) : (x === 2 && z < 0 ? 2 : -1), sunk = (s < 0 && x === 3) ? 0.93 : 1;
        for (let j = 0; j < 3; j++) {
          if (j === lost) continue;
          const n = x * 7 + j * 3 + (z > 0 ? 11 : 0) + (s > 0 ? 5 : 0), c = x + (j - 1) * 0.29, K = swell(c) * sunk * (1.07 - 0.11 * Math.abs(j - 1)), w = 0.03 * Math.sin(n * 2.1), foot = 0.1 + 0.09 * ((n * 5) % 4) / 3;
          chitin.push(sweep([[s * (c + 0.05), foot, z * 0.555 * K], [s * (c + 0.03 + w), 0.4 * K, z * 0.535 * K], [s * (c + w), 0.655 * K, z * 0.4 * K], [s * (c - 0.02), 0.775 * K, z * 0.17 * K], [s * (c - 0.05), 0.8 * K, z * 0.045]],
            (t) => 0.195 * (0.62 + 0.42 * Math.sin(Math.PI * (0.18 + 0.7 * t))), { q: 1, radial: 5, nseg: 3, up: [0, 0.75, z], profile: s * z > 0 ? SCUTE : SCUTE.map((c2) => [c2[0], -c2[1]]).reverse() }));
        }
        // two tendons stand in the pinch between two vertebrae
        if (x < 5) sinew.push(sweep([[s * (x + 0.24), 0.62 * swell(x), z * 0.5], [s * (x + 0.5), 0.5, z * (0.47 + 0.02 * (x % 2))], [s * (x + 0.76), 0.6 * swell(x + 1), z * 0.5]], (t) => 0.03 + 0.05 * Math.abs(t - 0.5), { q: 1, radial: 4, nseg: 4 }));
      }
      for (let x = 1; x < 6; x++) {
        const a = 0.07 * Math.sin(x * 2.3 + s), b = s * x, K = swell(x) * 1.2;
        if (far && !(x % 2)) continue;
        const rib = [[b + a, -0.02, -0.66], [b + a * 0.7, 0.2, -0.58], [b, 0.5, -0.51], [b - a, 0.76, -0.24], [b - a, 0.82, 0.02], [b - a * 0.6, 0.76, 0.24], [b, 0.5, 0.51], [b + a, -0.02, 0.62]];
        bone.push(sweep(rib.map((p) => [p[0], p[1] * K, p[2] * K]), (t) => 0.05 + 0.035 * Math.abs(2 * t - 1) + 0.014 * Math.cos(t * 26), { q: 1, radial: far ? 3 : 5, nseg: far ? 4 : 6 }));
        if (!far) bone.push(sweep([[b - a, 0.8 * K, 0], [b + s * 0.08, (0.99 - 0.03 * x) * K, 0], [b + s * 0.24, (1.08 - 0.06 * x) * K, 0]], (t) => 0.07 * (1 - 0.85 * t), { q: 1, radial: 4, nseg: 3 }));
      }
      // what she stands on: a ring let into the floor with two worn sills across it, one for her heels and one for the balls of her feet, and a groove between
      // them, where the front of a bent ankle goes down
      chitin.push(latheX([[0.33, -0.02], [0.41, 0.045], [0.44, 0.04], [0.47, 0], [0.47, -0.01]], { q, seg: 20 }).translate(s * END, 0, 0));
      if (!far) for (const [f, w] of [[0.055, 0.055], [-0.235, 0.075]]) chitin.push(sweep([[s * (END + f), 0.02, -0.29], [s * (END + f), 0.024, 0], [s * (END + f), 0.02, 0.29]], 1, { q: 1, nseg: 2, up: [0, 1, 0], cap: true, profile: [[-0.03, -w], [0.02, -w * 0.96], [0.03, -w * 0.6], [0.03, w * 0.6], [0.02, w * 0.96], [-0.03, w]] }));
      if (!far) for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.9, x = s * END + Math.cos(a) * 0.46, z = Math.sin(a) * 0.46; bone.push(boneKnot([x, 0.03, z], 0.046, { q: 0.35, seed: 30 + i })); }
    }
    // ---- the muzzle: long and low, folded across like a beast's; the nose a black slit; its bridge two struts running up between the sockets
    bone.push(tubeGrid([[0, 1.14, -0.55], [0, 1.04, -0.84], [0, 0.92, -1.12], [0, 0.82, -1.36]], (t, a) => (0.215 - 0.05 * t + 0.03 * Math.exp(-((t - 0.86) ** 2) / 0.01)) * (1 - 0.26 * Math.cos(2 * a)) * (1 - 0.1 * Math.pow(Math.abs(Math.sin(t * 11 + 0.6)), 0.6)) * (t > 0.86 ? Math.sqrt(Math.max(0.03, 1 - ((t - 0.86) / 0.15) ** 2)) : 1), { q: 1, nseg: far ? 6 : 15, radial: far ? 7 : 12, cap: true }));
    for (const s of [-1, 1]) {
      const m = (p) => (s < 0 ? mir(p) : p);
      bone.push(ribBand([m([0.07, 1.5, -0.8]), m([0.15, 1.24, -0.92]), m([0.15, 1.1, -1.16]), m([0.05, 0.96, -1.42])], 0.036, { q: k, tip: 0.5, head: 0.4, keelSide: s, radial: far ? 3 : 6, maxSegs: far ? 4 : 8 }));
    }
    chitin.push(ribBand([[0, 1.2, -1.02], [0, 1.1, -1.22], [0, 0.95, -1.42]], 0.07, { q: k, tip: 0.35, head: 0.6, k: 0.25 }));
    const up = uPath(0.27, 0.76, -0.34, -1.35);
    chitin.push(sweep(up, 0.036, { q, radial: far ? 4 : 6, segs: 9 }));
    teeth(bone, up, -1, far, 11);
    // ---- the well under the jaw, and the trough before it
    chitin.push(latheX([[0.93, -0.01], [0.84, 0.05], [0.79, 0.17], [0.82, 0.21], [0.765, 0.34], [0.79, 0.38], [0.75, 0.52], [0.77, 0.56], [0.735, 0.72], [0.72, 0.95]], { q, seg: far ? 14 : 26 }));
    chitin.push(latheX([[0.1, -0.3], [0.11, 0.05], [0.14, 0.1], [0.19, 0.05], [0.24, -0.01]], { q, seg: 16 }).translate(...WELL));
    chitin.push(sweep(TROUGH, 0.165, { q: 1, nseg: far ? 6 : 12, cap: true, up: [0, 1, 0], profile: far ? GUTTER.filter((_, i) => i % 2 === 0) : GUTTER }));
    for (const [z, w, n] of far ? [[-0.17, 0.026, 0]] : [[-0.17, 0.026, 1], [0.17, 0.022, 4]]) {
      const lip = TROUGH.map((c, i) => [c[0] * 1.03, c[1] + 0.062 - (i % 3 ? 0.01 : 0), c[2] + z]);
      bone.push(ribBand(lip, w, { q: k, tip: 0.9, head: 1 }));
      // white scale has grown on the lip, thickest where the water splashes
      if (!far) bone.push(sweep(lip.map((c) => [c[0] * 0.8, c[1] + 0.012, c[2] - z * 0.14]), (t) => 0.012 + 0.02 * Math.abs(Math.sin(t * 23 + n)) * (0.4 + 0.9 * Math.exp(-((t - 0.5) ** 2) / 0.05)), { q: 1, radial: 4, nseg: 17 }));
    }
    for (const s of [-1, 1]) for (const e of far ? [0] : [-1, 1]) bone.push(sweep([[s * 0.44, 0.26, -1.27], [s * (0.5 + 0.05 * e), 0.1, -1.29 + 0.05 * e], [s * (0.6 + 0.1 * e), -0.01, -1.31 + 0.1 * e]], (t) => 0.06 * (1 - 0.7 * t), { q: 1, radial: 4, nseg: 4 }));
    // ---- the two throats round the skull to the cisterns, and the cages
    CIS.forEach(([x, z, h, r], i) => {
      const s = i === 0 ? -1 : 1, w = i === 1;
      const path = w ? [[-1.18, 0.12, 0.78], [-0.6, 0.12, 1.24], [0.04, 0.16, 1.12]] : [[s * 0.62, 0.26, -1.23], [s * 0.98, 0.2, -0.82], [s * 1.12, 0.13, -0.1], [x, 0.2, z - 0.12]];
      const c = far ? { sheath: sweep(path, w ? 0.06 : 0.085, { q: 1, radial: 5, segs: 6 }) } : { sheath: sweep(path, w ? 0.06 : 0.085, { q: 1, radial: 6, segs: 8, knot: 0.17 }) };
      sinew.push(c.sheath);
      // (where a throat meets the trough it is shut in a knot of bone: nothing of flesh lies open)
      if (!far && !w) bone.push(boneKnot(path[0], 0.15, { q: 0.4, seed: 70 + i }), boneKnot(path[1], 0.125, { q: 0.4, seed: 74 + i, sx: 0.6 }));
      chitin.push(latheX([[r * 1.55, -0.01], [r * 1.35, 0.06], [r * 1.12, 0.14], [r * 1.05, 0.2], [r * 0.2, 0.2]], { q, seg: 20 }).translate(x, 0, z));
      // a cage of ribs, staves of horn grown between them with a slit left open in every bay; the ribs close over a sunken lid
      chitin.push(latheX([[r * 1.12, 0.2 + h * 0.95], [r * 1.16, 0.2 + h], [r * 0.98, 0.21 + h], [r * 0.7, 0.17 + h], [r * 0.4, 0.18 + h], [0.01, 0.15 + h]], { q, seg: 14 }).translate(x, 0, z));
      const n = far ? 4 : 7, R = (a, f, y) => [x + Math.sin(a) * r * f, y, z + Math.cos(a) * r * f], A = (j) => j / n * TAU + 0.2 * i;
      for (let j = 0; j < n; j++) {
        const a = A(j), P = [R(a, 1.5, 0), R(a, 1.2, 0.2), R(a, 1.17, 0.2 + h * 0.45), R(a, 1.12, 0.2 + h * 0.9), R(a, 1.24, 0.22 + h), R(a, 0.78, 0.31 + h + 0.02 * (j % 3)), R(a, 0.12, 0.33 + h)];
        bone.push(sweep(P, (t) => (0.036 + 0.012 * Math.cos(j * 2.1 + i)) * (1.45 - 0.95 * Math.pow(t, 0.8) + 0.3 * Math.exp(-((t - 0.7) ** 2) / 0.01)), { q: 1, radial: far ? 3 : 4, nseg: far ? 5 : 6, up: [Math.sin(a), 0, Math.cos(a)], profile: (b) => [0.6 * Math.cos(b), 1.2 * Math.sin(b)] }));
        if (far) continue;
        const b = A(j + 1), g = a + (b - a) * (0.34 + 0.2 * ((j * 3 + i) % 4) / 3), g2 = g + (b - a) * 0.3, c2 = (a + b) / 2, out = [Math.sin(c2), 0, Math.cos(c2)];
        const col = (q2, w2) => [R(q2, 1.13, 0.2), R(q2 + w2, 1.14, 0.2 + h * 0.36), R(q2 - w2, 1.13, 0.2 + h * 0.68), R(q2, 1.1, 0.2 + h * 0.97)];
        chitin.push(webbing(col(a, 0), col(g, 0.05), { q: 0.99, nu: 4, nv: 2, sag: 0.035, sagDir: out }), webbing(col(g2, -0.05), col(b, 0), { q: 0.99, nu: 4, nv: 2, sag: 0.03, sagDir: out }));
      }
      // the cage has grown out of the nape: two long ribs arch from it over each lid and grip it
      for (const e of far ? [0] : [-1, 1]) {
        const T = R(Math.atan2(0.0 - x, 0.4 - z) + e * 0.75, 1.12, 0.2 + h * 1.0), N0 = skin(0.42 * (i - 1) + e * 0.13, 0.35, 0.9), top = Math.max(N0[1], T[1]) + 0.2 + 0.05 * e;
        bone.push(sweep([N0, [N0[0] + (T[0] - N0[0]) * 0.4, top, N0[2] + (T[2] - N0[2]) * 0.4], [T[0], T[1] + 0.12, T[2]], [T[0] + (x - T[0]) * 0.1, T[1] - 0.12, T[2] + (z - T[2]) * 0.1]], (t) => 0.062 * (1 - 0.72 * t), { q: 1, radial: far ? 3 : 6, nseg: far ? 4 : 7, profile: (b) => [Math.cos(b), 0.6 * Math.sin(b)] }));
      }
    });
    // the main that takes the water off to the hive: out of the greatest cistern's foot and down through the floor, shut in a knot of bone
    if (!far) { sinew.push(sweep([[0.28, 0.3, 1.2], [0.52, 0.32, 1.32], [0.7, 0.18, 1.4], [0.74, -0.08, 1.42]], 0.095, { q: 1, radial: 6, nseg: 5, knot: 0.17 })); bone.push(boneKnot([0.73, 0.03, 1.42], 0.15, { q: 0.35, seed: 81 })); }
    // ---- the crest: one blade of bone from the brow over the crown, notched, running down into the first vertebra of the neck
    bone.push(sweep([[0, 1.62, -0.66], [0, 1.84, -0.4], [0, 1.95, -0.05], [0, 1.9, 0.22], [0, 1.72, 0.42], [0, 1.56, 0.5]], (t) => (0.05 + 0.1 * Math.sin(Math.PI * Math.min(1, 0.08 + t))) * (1 - 0.16 * Math.abs(Math.sin(t * 20))), { q: 1, radial: far ? 4 : 6, nseg: far ? 6 : 20, up: [1, 0, 0], profile: BLADE }));
    // ---- the neck: vertebrae from the nape to the beam's saddle
    const neck = [[0, 1.55, 0.36], [0, 1.95, 0.27], [0, 2.2, 0.08], [0, BY - 0.02, 0]];
    if (far) bone.push(sweep(neck, 0.16, { q: 1, radial: 5, segs: 7, knot: 0.3 }));
    else {
      const c = spineColumn(neck, { q: 0.5, pitch: 0.2, vert: { r: 0.165, h: 0.1, proc: 0.2, trans: 0.16, artic: true }, back: [0, 0, 1], seed: 4 });
      bone.push(c.bone); sinew.push(c.discs, c.ligament);
      for (const s of [-1, 1]) sinew.push(sweep([[s * 0.2, BY - 0.1, -0.02], [s * 0.36, 2.02, -0.06], [s * 0.5, 1.6, -0.16]], (t) => 0.036 + 0.02 * Math.abs(t - 0.5), { q, radial: 6 }));
    }
    bone.push(rootFlare([0, 1.62, 0.33], [0, 1, -0.15], 0.13, { q: far ? 0.4 : 0.55, h: 0.24, spread: 2.2, seed: 6 }));

    // ---- before the pivot: the bar's latch, a hook of bone laid over a plate of horn that shows its sign, and the stroke counter, a toothed wheel
    if (!far) {
      const [lx, ly, lz] = LATCH, [wx, wy, wz] = WHEEL;
      for (const [x, y, z] of [LATCH, WHEEL]) bone.push(sweep([skin(x, 0.86, -0.1, -0.03), [x * 1.12, 1.84, -0.14], [x, y - 0.02, z + 0.07]], (t) => 0.06 * (1 - 0.45 * t), { q: 1, radial: 5, nseg: 6 }));
      chitin.push(latheX([[0.125, 0], [0.118, 0.02], [0.1, 0.012], [0.001, 0.012]], { q: 1, seg: 9 }).rotateX(-Math.PI / 2).translate(lx, ly, lz + 0.012));
      bone.push(ribBand([[lx - 0.05, ly - 0.17, lz + 0.05], [lx - 0.16, ly - 0.02, lz], [lx - 0.1, ly + 0.15, lz - 0.02], [lx + 0.06, ly + 0.15, lz - 0.02], [lx + 0.1, ly + 0.07, lz - 0.02]], 0.034, { q: k, tip: 0.3, head: 1, maxSegs: 12 }));
      bone.push(sweep([[wx, wy, wz - 0.03], [wx, wy, wz + 0.03]], 0.13, { q: 1, nseg: 1, profile: COG, up: [0, 1, 0], cap: true }));
      chitin.push(sweep([[wx, wy, wz - 0.055], [wx, wy, wz + 0.09]], 0.035, { q: 1, nseg: 1, radial: 5, cap: true }));
    }

    // ---- the beam (its own frame: the pivot at the origin)
    const bb = [], bs = [], bg = [], bc = [], line = [];
    for (let i = 0; i <= 12; i++) { const x = -END + i; line.push([x, dip(x), 0]); }
    const thick = (t) => 0.082 + 0.175 * Math.pow(1 - Math.abs(2 * t - 1), 1.6) + 0.02 * Math.max(0, 1 - Math.min(t, 1 - t) * 14);
    bc.push(sweep(line, thick, { q: 1, radial: far ? 5 : 8, segs: far ? 1.5 : 4, knot: far ? 0 : 0.55, cap: true }));
    // the vertebrae clasp it, great ones by the skull, small at the ends, each with its blade raked back; ribs hang from them in pairs
    for (const s of [-1, 1]) {
      const N = far ? 6 : 10;
      for (let i = 0; i < N; i++) {
        const f = (i + 0.4) / N, x = 0.5 + (END - 0.85) * Math.pow(f, 1.12), t = 0.5 + x / 12, R = thick(t), y = dip(x), g = 1 - x / 7.6, L = (i ? 0.95 : 0.22) * g;                  // (the first pair is short: the crown is under it)
        const arc = []; for (let j = 0; j <= 6; j++) { const a = -2.2 + 4.4 * j / 6; arc.push([s * x, y + Math.cos(a) * R * 0.99, Math.sin(a) * R * 0.99]); }
        bb.push(sweep(arc, (u) => (0.03 + 0.06 * g) * (1 - 0.5 * Math.abs(2 * u - 1)), { q: 1, radial: far ? 3 : 4, nseg: far ? 4 : 5, up: [1, 0, 0], profile: (a) => [1.5 * Math.cos(a), 0.8 * Math.sin(a)] }));
        bb.push(sweep([[s * x, y + R * 0.85, 0], [s * (x - 0.03), y + R + 0.2 * g, 0], [s * (x - 0.2 * g), y + R + 0.4 * g, 0]], (u) => 0.105 * g * (1 - 0.8 * u), { q: 1, radial: far ? 3 : 4, nseg: far ? 2 : 4, up: [0, 0, 1], profile: BLADE }));
        if (!far || i % 2 === 0) for (const z of [-1, 1]) bb.push(sweep([[s * x, y + R * 0.5, z * R * 0.9], [s * (x - 0.02), y - R * 0.3, z * (R + 0.09)], [s * (x - 0.12), y - R - L * 0.35, z * (R + 0.02)], [s * (x - 0.32 * g - 0.05), y - R - L * 0.68, z * R * 0.35]], (u) => (0.03 + 0.024 * g) * (1.1 - u * u), { q: 1, radial: far ? 3 : 4, nseg: 4, up: [1, 0, 0], profile: RIB }));
      }
      // seams of light along both flanks of the beam, one between two ribs: its whole line can be read across the hall
      if (!far) for (const z of [-1, 1]) for (let i = 0; i < 9; i++) { const x = 0.72 + i * 0.58, R = thick(0.5 + x / 12), y = dip(x) - R * 0.25; bg.push(sweep([[s * (x - 0.19), y + 0.012, z * (R * 0.97 + 0.006)], [s * x, y - 0.012, z * (R * 0.99 + 0.014)], [s * (x + 0.19), y + 0.004, z * (R * 0.95 + 0.006)]], (t) => 0.034 * Math.sin(Math.PI * (0.1 + 0.8 * t)), { q: 1, radial: 3, nseg: 3 })); }
      // the end: a claw of bone that holds the two cords
      const y = dip(END);
      bb.push(sweep([[s * (END - 0.34), y + 0.02, 0], [s * (END - 0.1), y + 0.05, 0], [s * (END + 0.12), y + 0.05, 0], [s * (END + 0.24), y - 0.02, 0]], (t) => 0.135 * (1 - 0.86 * t * t), { q: 1, radial: far ? 4 : 6, nseg: far ? 3 : 7, up: [0, 0, 1], profile: (a) => [0.85 * Math.cos(a), Math.sin(a)] }), ribBand([[s * (END - 0.2), y + 0.02, 0], [s * END, y + 0.02, 0.2], [s * END, y + CLAW[0], CLAW[1]]], 0.04, { q: k, tip: 0.6 }), ribBand([[s * (END - 0.2), y + 0.02, 0], [s * END, y + 0.02, -0.2], [s * END, y + CLAW[0], -CLAW[1]]], 0.04, { q: k, tip: 0.6, keelSide: -1 }));
      if (!far) for (const z of [-1, 1]) bb.push(boneKnot([s * END, y + CLAW[0] + 0.004, z * CLAW[1]], 0.036, { q: 0.35, seed: 60 + z + s }));      // (the cord is tied in it)
      // the stays: two cables a side, from the notches of the fork out along the beam, under load
      for (const z of [-1, 1]) bs.push(sweep([[0, FORK_Y, z * 0.19], [s * 0.3, FORK_Y - 0.02, z * 0.17], [s * 3.9, dip(3.9) + thick(0.825) * 0.9, z * 0.06]], 0.026, { q: 1, radial: far ? 3 : 5, nseg: far ? 2 : 5 }));
      if (!far) for (const x of [3.9, 5.5]) bs.push(tendonWrap(line, 0.5 + s * x / 12 - 0.012, 0.5 + s * x / 12 + 0.012, thick(0.5 + s * x / 12) + 0.006, { q: 0.4, turns: 1.8 }));
      if (far) { const J = bar(0.45); J.rotateY(s < 0 ? -Math.PI / 2 : Math.PI / 2); J.translate(s * END, STAND_SH - BY + 0.02, 0); bb.push(J); }
    }
    // the pivot: the greatest vertebra of all, its ring clasping the beam; its spine is forked, two halves flat and branched, and holds the stays
    for (const x of [-0.17, 0.17]) { const arc = []; for (let j = 0; j <= 8; j++) { const a = -2.5 + 5 * j / 8; arc.push([x * (1 + 0.25 * Math.cos(a)), Math.cos(a) * 0.265, Math.sin(a) * 0.265]); } bb.push(sweep(arc, (u) => 0.085 * (1 - 0.35 * Math.abs(2 * u - 1)), { q: 1, radial: far ? 4 : 6, nseg: far ? 5 : 12, up: [1, 0, 0], profile: (a) => [1.3 * Math.cos(a), 0.8 * Math.sin(a)] })); }
    for (const z of [-1, 1]) {
      bb.push(sweep([[0, 0.2, z * 0.1], [0, 0.34, z * 0.17], [0, 0.47, z * 0.25], [0, 0.61, z * 0.42]], (t) => 0.17 * (1 - 0.9 * Math.pow(t, 0.8)), { q: 1, radial: far ? 4 : 6, nseg: far ? 3 : 7, up: [0, 0, 1], profile: BLADE }));
      for (const s of [-1, 1]) {
        bb.push(sweep([[s * 0.03, 0.26, z * 0.13], [s * 0.17, 0.42, z * 0.2], [s * 0.36, 0.59, z * 0.23]], (t) => 0.085 * (1 - 0.88 * t), { q: 1, radial: far ? 3 : 5, nseg: far ? 2 : 4, up: [0, 0, 1], profile: BLADE }));
        bb.push(sweep([[s * 0.05, 0.06, z * 0.24], [s * 0.18, 0.02, z * 0.4], [s * 0.3, -0.1, z * 0.46]], (t) => 0.075 * (1 - 0.85 * t), { q: 1, radial: far ? 3 : 5, nseg: far ? 2 : 4 }));
      }
      if (!far) bs.push(tendonWrap([[0, 0.3, z * 0.15], [0, 0.5, z * 0.27]], 0.3, 0.8, 0.12, { q: 0.4, turns: 2 }));
    }

    // the counter's pawl, a claw let down from the pivot onto the wheel's teeth: one tooth a stroke
    if (!far) bb.push(ribBand([[0.17, -0.16, -0.2], [0.3, -0.1, -0.29], [0.4, -0.16, -0.27], [WHEEL[0] + 0.045, WHEEL[1] - BY + 0.128, WHEEL[2]]], 0.034, { q: k, tip: 0.3, head: 1, maxSegs: 9 }));

    // ---- the lower jaw (its frame: the hinge)
    const jb = [], low = uPath(0.42, 0, 0.06, -1.1).map((p, i) => { const f = 1 - Math.abs(i - 3) / 3; return [p[0] * (i % 6 ? 0.72 : 1), -0.02 - 0.3 * Math.min(1, f * 1.7), p[2]]; });
    if (!far) {
      jb.push(sweep(low, (t) => 0.055 + 0.02 * Math.sin(Math.PI * t), { q, radial: 8, segs: 12, knot: 0.21, profile: (a) => [0.5 * Math.cos(a), 1.15 * Math.sin(a)], up: [0, 1, 0] }));
      teeth(jb, low.slice(1, 6).map((p) => [p[0] * 0.97, p[1] + 0.04, p[2] + 0.02]), 1, false, 10);
      for (const s of [-1, 1]) jb.push(boneKnot([s * 0.42, 0, 0.05], 0.1, { q: 0.7, seed: 46 + s }), ribBand([[s * 0.42, 0.02, 0.02], [s * 0.46, 0.2, -0.1], [s * 0.45, 0.34, -0.16]], 0.05, { q: 0.7, tip: 0.5 }));
    }
    // ---- the piston: a rod of vertebrae out of the well into the throat
    const rod = far ? [] : [sweep([[0, -0.7, 0], [0, 0.72, 0]], 0.06, { q: 1, radial: 5, segs: 20, knot: 0.15, cap: true })];
    const out = { base: { bone, chitin }, beam: { bone: bb, chitin: bc } };
    if (far) { out.base.chitin = chitin.concat(sinew); out.beam = { bone: bb.concat(bc, bs) }; }
    else { out.base.sinew = sinew; out.beam.chitin = bc.concat(bs); out.beam.glow = bg; out.jaw = { bone: jb }; out.rod = { bone: rod }; }
    return out;
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.beam = new THREE.Group(); v.beam.position.set(0, BY, 0); v.grp.add(v.beam);
    D._static(dev, v, 'beam', v.beam);
    v.jaw = new THREE.Group(); v.jaw.position.set(HINGE[0], HINGE[1], HINGE[2]); near.add(v.jaw);
    D._static(dev, v, 'jaw', v.jaw);
    v.rod = new THREE.Group(); v.rod.position.set(WELL[0], 0, WELL[2]); near.add(v.rod);
    D._static(dev, v, 'rod', v.rod);
    v.tint = setHex(new THREE.Color(), (dev.cfg && dev.cfg.cistern) || LOOKS.cistern); v.want = new THREE.Color().copy(v.tint); v.hex = '';
    v.eye = setHex(new THREE.Color(), (dev.cfg && dev.cfg.orbit) || LOOKS.orbit); v.eyeTo = new THREE.Color().copy(v.eye); v.eyeHex = ''; v.gdv.uColor = v.eye;
    // (all three stops of the water come from the one colour of the Looks: dark in the depth, itself above, pale where it foams)
    v.deep = new THREE.Color(); v.foam = new THREE.Color(); stops(v);
    v.water = { uLL: dev.u.uLL, uC0: v.deep, uC1: v.tint, uC2: v.foam, uLevel: 0.05, uSep: 0.9, uFlow: 0.1, uBub: 0.1, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.74 };
    D._farGeo(v, D._mesh(S.g.yokeWater, S.m.fluid, v.water, v.grp), S.g.yokeWaterFar);
    v.fallDv = { uLL: dev.u.uLL, uC0: v.tint, uC1: v.tint, uC2: v.foam, uLevel: 0.01, uSep: 0, uFlow: 1, uBub: 0.6, uI: 0, uMode: 0, uSeed: dev.seed % 5, uAlpha: 0.6 };
    v.fall = D._mesh(S.g.yokeSpurt, S.m.fluid, v.fallDv, near); v.fall.position.set(MOUTH[0], MOUTH[1], MOUTH[2]); v.fall.visible = false;
    // (whatever broke it, and whether or not its noise was heard here: nothing falls from a broken machine, which gets no frame)
    const put = v.fall.onBeforeRender;
    v.fall.onBeforeRender = function (a, b, c, d, e, g) { if (dev.gBroken || dev.gDorm) { v.fall.visible = false; v.fallDv.uLevel = -1; v.s.run = 0.01; } put.call(this, a, b, c, d, e, g); };
    v.eyes = D._inst(S.g.yokeEye, S.m.glow, v.gdv, 4, near, true);
    for (let i = 0; i < 4; i++) { const E = EYES[i]; v.eyes.setMatrixAt(i, M0.compose(P0.set(E[0], E[1], E[2]), Q0.identity(), S0.setScalar(E[3]))); v.eyes.setColorAt(i, WHITE); }
    v.eyes.instanceMatrix.needsUpdate = true;
    v.clue = setWord({ uColor: v.eye, uI: 0, uScroll: 0, uCells: 1, uTw: 0, uSeed: 0 }, [0]); v.word = [0];
    v.sign = D._mesh(S.g.quad, S.m.glyph, v.clue, near); v.sign.position.set(LATCH[0], LATCH[1], LATCH[2] - 0.022); v.sign.rotation.y = Math.PI; v.sign.scale.setScalar(0.17);
    v.bars = D._inst(S.g.yokeBar, S.m.bone, dev.u, 2, near);
    v.cords = D._flex(4, 7, 5, S.m.sinew, dev.u, near);
    v.s = { ph: 0.01, amp: 0.01, theta: 0.001, u0: 0.51, u1: 0.51, spurt: 0.01, run: 0.01, cis: 0.31, cell: 0.01, tide: 0.01 };
    if (dev.st.cell) { v.s.cell = 0.99; v.eyes.setColorAt(1, COL.setScalar(DIM)); }
    v.lay = new Float64Array([HANG, 1, 1, 0, 0, HANG, 1, 1, 0, 0]);
    v.len = new Float64Array(2);                                              // (how long the cords of each end are paid out: to where her shoulders hang from them)
    v.turn = new Float64Array([0, 0, 0, 1, 0, 0, 0, 1]);                       // (the beam's turn, the jaw's)
    v.beat = 0; v.heard = 0; v.creak = 0;
    // (a machine first seen broken gets no frame: what hangs from it hangs, what stands in it stands)
    v.s.cis = c01(dev.st.cis); v.water.uLevel = 0.03 + 0.95 * v.s.cis;
    layBars(D, dev, v, FIRST);
  },

  frame(D, dev, v, f) {
    // `live`: 1 running, 0 switched off or without power: every light goes by it, and the water's stirring.  The beam does not:
    // two women lift it (the row draws no power), so it moves for as long as the server counts strokes, in a dark hall too
    const st = dev.st, s = v.s, dt = f.dt, live = st.on !== false && st.on !== 0 ? c01(dev.pw * 5) : 0, lit = (0.25 + 0.75 * live) * dev.glowK, sr = Number.isFinite(st.sr) ? Math.max(0, Math.min(24, st.sr)) : 0;
    // 1. the stroke: a heavy thing starts and stops slowly, and comes level
    const go = !st.lock && sr > 0.2 && st.on !== false && st.on !== 0, bias = c01(st.bias);
    s.amp += ((go ? 0.62 + 0.38 * bias : 0) - s.amp) * (1 - Math.exp(-dt * (go ? 0.9 : 1.8)));
    const before = s.ph;
    s.ph += dt * TAU * (go ? sr : 6) / 60;
    if (s.ph > TAU) s.ph -= TAU;
    if ((before < Math.PI && s.ph >= Math.PI) || s.ph < before) v.beat += s.amp > 0.15 ? 1 : 0;      // a down-stroke, one end or the other
    const c = Math.cos(s.ph) * s.amp;
    const c2 = c * (dev.cfg && Number.isFinite(dev.cfg.sway) ? dev.cfg.sway : 1), lift = 0.2 * (1 - Math.min(1, s.amp * 1.6));      // (at a level beam they stand up under it: the cords go slack)
    s.theta = THETA * c2; s.u0 = 0.5 + 0.5 * c2 - lift; s.u1 = 0.5 - 0.5 * c2 - lift;
    // (turned by numbers laid in an array: handed to a setter one by one, they would each be made anew)
    const Q = v.turn; Q[2] = Math.sin(s.theta / 2); Q[3] = Math.cos(s.theta / 2); v.beam.quaternion.fromArray(Q, 0);
    // 2. the cisterns
    s.cis += (c01(st.cis) - s.cis) * (1 - Math.exp(-dt * 0.6));
    v.water.uLevel = 0.03 + 0.95 * s.cis; s.tide += (0.05 + 0.25 * s.amp) * live * dt; v.water.uFlow = s.tide / Math.max(0.01, f.t % 3600); v.water.uBub = (0.05 + 0.35 * s.amp * (st.vlv ? 0 : 1)) * live;
    v.water.uI += glowStep((0.3 + 0.5 * s.cis) * lit - v.water.uI);
    const hex = (dev.cfg && dev.cfg.cistern) || LOOKS.cistern, eye = (dev.cfg && dev.cfg.orbit) || LOOKS.orbit, kc = 1 - Math.exp(-dt * 1.2);
    if (hex !== v.hex) { v.hex = hex; setHex(v.want, hex); }
    if (eye !== v.eyeHex) { v.eyeHex = eye; setHex(v.eyeTo, eye); }
    v.tint.r += (v.want.r - v.tint.r) * kc; v.tint.g += (v.want.g - v.tint.g) * kc; v.tint.b += (v.want.b - v.tint.b) * kc; stops(v);
    v.eye.r += (v.eyeTo.r - v.eye.r) * kc; v.eye.g += (v.eyeTo.g - v.eye.g) * kc; v.eye.b += (v.eyeTo.b - v.eye.b) * kc;
    pulseStep(dev, 0.16, f);
    v.gdv.uI += glowStep((go ? 0.85 : 0.4) * lit * (0.88 + 0.12 * live * Math.sin(dev.ph)) - v.gdv.uI);
    if (!f.full) return;
    // 3. the pump: the jaw twice a cycle, the piston with it; a fouled valve lets it work and brings nothing up
    const pump = 0.5 - 0.5 * Math.cos(2 * s.ph);
    const open = 0.015 + 0.1 * pump * s.amp;
    Q[4] = Math.sin(open); Q[7] = Math.cos(open); v.jaw.quaternion.fromArray(Q, 4);
    v.rod.position.y = -0.26 + 0.3 * pump * s.amp;
    const want = st.vlv ? 0 : Math.max(0, Math.sin(2 * s.ph)) * s.amp;
    s.spurt += (want - s.spurt) * (1 - Math.exp(-dt * 5));
    // it runs from the teeth down into the trough, stands there whole, and thins out along its whole length: no end of it ever hangs in the air
    if (want > 0.05) s.run = Math.min(1.05, s.run + dt * 3.5);
    else if (s.spurt < 0.04) s.run = 0.01;
    v.fall.visible = s.run > 0.02;
    const full = Math.min(1, s.spurt * 2.4), fs = v.fall.scale;
    fs.x = 0.85 + 0.15 * full; fs.z = 0.6 + 0.4 * full;
    v.fallDv.uLevel = s.run; v.fallDv.uAlpha = 0.62 * full;
    v.fallDv.uI += glowStep(0.35 * full * lit - v.fallDv.uI);
    // the light the player took out of the left socket: a dead thread until another grows; the latch's sign: steady while there is one to read
    const bare = st.cell ? 1 : 0;
    if (s.cell !== bare) {
      s.cell += Math.max(-dt * 0.8, Math.min(dt * 0.8, bare - s.cell));
      v.eyes.setColorAt(1, COL.setScalar(1 - (1 - DIM) * s.cell)); v.eyes.instanceColor.needsUpdate = true;
    }
    showSign(dev, v);
    // 4. the bars: on her shoulders, or hanging from the beam's end
    layBars(D, dev, v, f);
  },

  // the governor bursts: a broken machine is not drawn on from here, so what falls is gone at once
  onFx(D, dev, v, m) {
    if (v && v.fall && m && m.kind === 'hollow_overload') { v.fall.visible = false; v.s.run = 0.01; v.s.spurt = 0.01; }
  },

  // what her body needs of the machine: how far her end is down, who carries
  hx(D, dev, v, s, out) {
    out.u = v && v.s ? Math.max(0, Math.min(1, s ? v.s.u1 : v.s.u0)) : 0.5;
    out.car = dev.st.car | 0;
  },
};
export default KIND;

// its voice: the bone's creak at the turn of each stroke, the pump's gulp and the water after it; dry when the valve is foul
export function sound(D, dev, au, k, f) {
  const v = dev.vis, e = au.vol.effects;
  if (!v || !v.s || e <= 0.01 || v.beat === v.heard) return;
  v.heard = v.beat;
  const own = dev.cfg && Number.isFinite(dev.cfg.creak) ? dev.cfg.creak / 0.6 : 1, g = k / e * v.s.amp;
  au._burst(230 + (dev.seed + v.beat * 37) % 90, 0.5, 0.05 * g * own, 9, 'bandpass');
  if (dev.st.vlv) { au._burst(520, 0.18, 0.06 * g, 2, 'bandpass', 0.2); return; }
  au._tone(88, 0.22, 0.09 * g, 'sine', 0.55, 0.12);
  au._burst(900, 0.5, 0.045 * g, 0.8, 'bandpass', 0.3);
}

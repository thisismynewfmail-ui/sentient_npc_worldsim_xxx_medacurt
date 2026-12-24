// kind_mimic.js - the Mimic Glass (docs/hollow-kinds/mimic.md, CLIENT 6.9). The world puts a column of dark glass a block
// wide and three high between her stool and the Mask's (hive2/deck1.py): the machine is what has grown round that column.
// Two spines rise out of the floor at its near corners, bend together over it and meet in a knot, as a pair of arms would
// round a mirror; ribs reach back from them along its sides and two claws grip its top. Between the spines, on its face, a
// tall oval; out of them blades of chitin that curl toward the seat, a pair of wings that never close. From the knot two
// horns hold the drum out over her. She sits in a rib-backed chair, her hands on rests that grow out of the spines, a band of sinew round each wrist; it is tied to them by roots
// along the floor and by the tendon that carries the crank's turning from behind her chair up to the drum.
//
// IT MAKES A THING: eight blank slates of bone stand in the claws over the press at the drum's left end. The platen turns with
// the drum; for each turn of the spiral one slate is drawn down between platen and roller, comes out with her face on it in
// lines of light, runs down the rails and lies in its slot of the rack beside her chair. A full rack is the reel: a hand of the
// hive takes it, and blank slates come back into the claws.
//
// WHAT EACH PART SHOWS: the veil - somebody is being recorded (it hangs off her face by VEIL_GAP and touches nothing; lifted,
// or with nobody there, it is drawn up to the crown); the drum, the length of its lit spiral and the slates in the rack - how
// much of her face it has (st.rec), all of it in broken lines - the reel is spoiled (st.spoil); the head and shoulders of
// threads in the glass - what it has learnt so far: it turns its head as she turned hers, half a second late, later less, and
// now and then it does what she did not; gone when a Mask sits there itself (st.mask); the pleated lids - the glass is
// covered (st.cov); the seams of light - the booth's dimmer (st.dim) and the deck's power.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, withAttr, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, ribBand, vertebralArch,
  filaments, seatGeo } from './biomech.js';
import { TAU } from './anchors.js';
import { REST } from './pose_mimic.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { timingGlow } from './panel_math.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
export const VEIL_GAP = 0.11;                      // the veil's nearest thread to her face (never under 0.08)
const SEAT_Y = 0.66, SEAT_Z = 0.14;                // dev_mimic.SEAT_Y, SEAT_Z (over the stool's block, which is 0.625 high)
const OVAL = { y: 1.42, z: -0.455, a: 0.49, b: 0.93 };           // the glass's face: the column's is at z -0.5
const COL = [[0.6, -0.02, -0.34], [0.73, 0.5, -0.43], [0.77, 1.25, -0.48], [0.68, 1.95, -0.47], [0.38, 2.44, -0.41], [0, 2.6, -0.37]];
const ARCH = [...COL, ...COL.slice(0, -1).reverse().map((p) => [-p[0], p[1], p[2]])];
const DRUM = [0, 2.74, -0.12], DRUM_R = 0.2, DRUM_L = 0.78;      // its axle along x
const CRANK = [0.5, 1.08, 0.66], LEVER = [-0.48, 1.12, 0.64];    // where the hive's hands work: behind her chair, before the stand
const MASK_Z = -2.0;                               // the Mask's seat: the middle of dev.mask_seat's cell
const LID_X = 0.64, FACE_Y = 1.56;                 // the lids fold away at the spines; her eyes' height, and the face of threads'
const REST_X = REST.x, REST_Y = SEAT_Y + REST.y - 0.075, REST_Z = SEAT_Z + REST.z;             // the rests' tops: under her wrists (pose_mimic.js puts them there)
const HEAD_FRONT = -4.5;                           // the front of her face in the head joint's frame, skin pixels
const TURNS = 8, PER = 14, SEGS = TURNS * PER, REEL_L = DRUM_L - 0.14;                          // the spiral: turns, lines a turn
// the press at the drum's left end, and the way of a slate: down from the claws, past the platen, out and back along the rails
const PRESS_X = -0.64, PLATEN_R = 0.1, ROLL = [PRESS_X, DRUM[1] + 0.005, DRUM[2] + 0.165], ROLL_R = 0.045;
const WAY = [[PRESS_X, 2.96, -0.01], [PRESS_X, 2.74, -0.01], [PRESS_X, 2.54, 0.0], [-0.67, 2.25, 0.1], [-0.79, 1.9, 0.2], [-0.87, 1.6, 0.29], [-0.87, 1.15, 0.46], [-0.87, 0.7, 0.63]];
const SLATE_W = 0.21, SLATE_H = 0.122, PITCH = 0.129;

const COLC = new THREE.CatmullRomCurve3(COL.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
// the spine's point at height y (the right one; s mirrors it)
function atY(y, s = 1) {
  let a = 0, b = 1;
  for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (COLC.getPoint(m).y < y) a = m; else b = m; }
  const p = COLC.getPoint((a + b) / 2);
  return [p.x * s, p.y, p.z];
}
const EYE = { y: 1.42, z: -1.545, a: 0.45, b: 0.86 };                 // the Mask's eyepiece, on the column's far side
const eye = (y, s) => [s * EYE.a * Math.sqrt(Math.max(0.05, 1 - ((y - EYE.y) / EYE.b) ** 2)), y, EYE.z];
const oval = (k, a) => [Math.cos(a) * OVAL.a * k, OVAL.y + Math.sin(a) * OVAL.b * k, OVAL.z];

// the way as a table: WN + 1 places, twelve numbers each (across, up, out of the slate's face, the place)
const WN = 96, WAYT = new Float64Array((WN + 1) * 12);
const wayC = new THREE.CatmullRomCurve3(WAY.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), WAY_L = wayC.getLength();
for (let i = 0; i <= WN; i++) {
  const p = wayC.getPointAt(i / WN), y = wayC.getTangentAt(i / WN).negate(), n = new THREE.Vector3(1, 0, 0).cross(y).normalize(), x = y.clone().cross(n);
  [x, y, n, p].forEach((q, k) => { WAYT[i * 12 + k * 3] = q.x; WAYT[i * 12 + k * 3 + 1] = q.y; WAYT[i * 12 + k * 3 + 2] = q.z; });
}
const U_OUT = 0.4 / WAY_L;                         // past the platen: the slate is printed and free
const SLOT = new Float64Array(TURNS);              // where each one comes to lie: the first at the foot of the rack
for (let k = 0; k < TURNS; k++) SLOT[k] = 1 - (0.05 + k * PITCH) / WAY_L;
const wayAt = (u, dx, dz) => { const i = Math.round(c01(u) * WN) * 12, g = (k) => WAYT[i + 9 + k] + WAYT[i + k] * dx + WAYT[i + 6 + k] * dz; return [g(0), g(1), g(2)]; };
// her face on a slate: level lines [x, y, half its length, half its width], no two slates alike; the last two are the slate's
// own edges, which every slate has, blank or printed
const ETCH = 15, FACE = new Float64Array(TURNS * ETCH * 4);
for (let k = 0; k < TURNS; k++) {
  const a = Math.sin(k * 2.4), b = Math.sin(k * 1.7 + 1), h = SLATE_H / 0.12;
  [[0, 0.044, 0.016], [0, 0.034, 0.028], [-0.017, 0.0235 + 0.003 * a, 0.011], [0.017, 0.0235 + 0.003 * b, 0.011], [-0.031, 0.012, 0.004], [0.031, 0.012, 0.004], [0, 0.012, 0.009], [0, 0.001, 0.007],
    [-0.024, -0.009, 0.008], [0.024, -0.009, 0.008], [0.004 * b, -0.02, 0.012 + 0.005 * a], [0, -0.031, 0.019], [0, -0.042, 0.011]].forEach((l, i) => FACE.set([l[0] * 1.6, l[1] * h, l[2] * 1.6, i === 10 ? 0.0034 : 0.0027], (k * ETCH + i) * 4));
  for (const d of [0, 1]) FACE.set([(d * 2 - 1) * (SLATE_W / 2 - 0.007), 0, 0.0022, SLATE_H / 2 - 0.02], (k * ETCH + 13 + d) * 4);
}

// the wings: five blades a side, rooted in the spine, out, forward and down at the tip; no two alike
const BLADES = [];
for (const s of [1, -1]) {
  [[0.36, 0.2, 0.42, -0.02, 0.1], [0.72, 0.22, 0.5, 0.02, 0.12], [1.08, 0.22, 0.46, 0.03, 0.12], [1.86, 0.27, 0.46, 0.05, 0.12], [2.16, 0.36, 0.4, 0.04, 0.1]].forEach(([y, out, fwd, rise, w], i) => {
    const p = atY(y, s), k = s > 0 ? 1 : 0.95, X = Math.min(0.96, Math.abs(p[0]) + out * k) * s;
    BLADES.push({ s, w, i, path: [[p[0] * 0.97, p[1], p[2] + 0.02], [p[0] + (X - p[0]) * 0.72, y + rise + 0.05, p[2] + fwd * 0.16], [X, y + rise + 0.03, p[2] + fwd * 0.55], [X - s * 0.07, y + rise - 0.07, p[2] + fwd * 0.88], [X - s * 0.16, y + rise - 0.19, p[2] + fwd]] });
  });
}

// a ring of bone round a root, where it bends (a collar of 40 triangles)
const boneClampLite = (at, R) => sweep(pathArc(at, R, 0, TAU, 9), 0.013, { closed: true, radial: 3, segs: 14 }).applyMatrix4(
  new THREE.Matrix4().makeTranslation(...at).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2)).multiply(new THREE.Matrix4().makeTranslation(-at[0], -at[1], -at[2])));

// ---- an even, empty face as a relief: x -1..1 across the cheeks, y -1..1 chin to crown -> how far it stands out (0..1);
// under 0 outside it. Nobody's face, and it never shows a feeling
const bump = (x, y, cx, cy, sx, sy) => Math.exp(-(((x - cx) / sx) ** 2) - ((y - cy) / sy) ** 2);
function relief(x, y) {
  const w = y < 0 ? 0.62 + 0.38 * Math.sqrt(Math.max(0, 1 + y)) : 1, r = (x / w) ** 2 + y * y;
  if (r > 1) return -1;
  const ax = Math.abs(x);
  let z = 0.62 * Math.sqrt(1 - r);
  z += 0.34 * bump(x, y, 0, -0.08, 0.13, 0.26) + 0.12 * bump(x, y, 0, -0.24, 0.2, 0.09);               // the nose
  z += 0.1 * bump(ax, y, 0.36, 0.27, 0.26, 0.08) - 0.17 * bump(ax, y, 0.36, 0.12, 0.17, 0.085);       // the brow, the eyes
  z += 0.07 * bump(ax, y, 0.5, -0.12, 0.2, 0.16);                                                      // the cheeks
  z += 0.1 * bump(x, y, 0, -0.49, 0.26, 0.055) + 0.09 * bump(x, y, 0, -0.62, 0.2, 0.05) - 0.07 * bump(x, y, 0, -0.55, 0.28, 0.02);   // the lips, closed
  return z + 0.08 * bump(x, y, 0, -0.82, 0.22, 0.12);                                                  // the chin
}
const geo = (pos, nor, uv, idx) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  return withAttr(withAttr(g, 'aT', 0), 'aW', 0);
};
// the head and shoulders of threads: level lines, each lifted where the face stands out; the index runs from the eyes
// outward, so a draw range that grows fills it in from there to the shoulders. Its origin is the neck, about which it turns
const NECK = 0.34;
function threads(n = 19, m = 12) {
  const pos = [], nor = [], uv = [], idx = [], rows = [];
  const line = (key, y, hw, depth) => {
    const own = [];
    let last = -1;
    for (let j = 0; j <= m; j++) {
      const x = (-1 + 2 * j / m) * hw, d = depth(x);
      if (d < 0) { last = -1; continue; }
      const px = x * 0.24, py = NECK + y * 0.34 + d * 0.075, pz = d * 0.11, w = 0.0016 + 0.0024 * d, b = pos.length / 3;
      pos.push(px, py - w, pz, px, py + w, pz); nor.push(0, 0, 1, 0, 0, 1); uv.push(0.5, 0.5, 0.5, 0.5);
      if (last >= 0) own.push(last, b, b + 1, last, b + 1, last + 1);
      last = b;
    }
    rows.push([key, own]);
  };
  for (let i = 0; i < n; i++) { const y = -0.98 + 1.96 * i / (n - 1); line(Math.abs(y - 0.12), y, 1, (x) => relief(x, y)); }
  for (let i = 0; i < 9; i++) {
    const y = -1.06 - i * 0.1, hw = i < 2 ? 0.42 : Math.min(1.6, 0.42 + Math.sqrt(i - 1) * 0.5);
    line(1.2 + i * 0.1, y, hw, (x) => 0.42 * Math.sqrt(Math.max(0, 1 - (x / hw) ** 2)) + 0.05);
  }
  rows.sort((a, b) => a[0] - b[0]);
  for (const r of rows) for (const k of r[1]) idx.push(k);
  return geo(pos, nor, uv, idx);
}
// one line of light: a unit square; every line of the reel and of the slates is one of these
const unitLine = () => geo([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1], [0, 0, 1, 0, 1, 1, 0, 1], [0, 1, 2, 0, 2, 3]);
// the parts that move, one draw: each keyed (aK) to its own matrix. 0 the drum with its platen, 1 the roller, 2 the crank's
// wheel, 3-10 the slates, 11 and 12 the lids. Each round its own middle, but the lids, hinged at theirs
const B_ROLL = 1, B_CRANK = 2, B_SLATE = 3, B_LID = 11, BONES = 13;
function moves() {
  const out = [], put = (k, ...g) => { for (const x of g) out.push(withAttr(withAttr(withAttr(x, 'aT', 0), 'aW', 0), 'aK', k)); };
  // the drum: a dark core under scutes that lie over one another round it, three spokes at each end
  put(0, latheX([[0.03, -DRUM_L / 2 + 0.02], [DRUM_R * 0.9, -DRUM_L / 2 + 0.02], [DRUM_R, -DRUM_L / 2 + 0.05], [DRUM_R * 0.975, 0], [DRUM_R, DRUM_L / 2 - 0.05], [DRUM_R * 0.9, DRUM_L / 2 - 0.02], [0.03, DRUM_L / 2 - 0.02]], { q: 0.8, seg: 22 }).rotateZ(Math.PI / 2));
  for (const s of [1, -1]) for (let k = 0; k < 3; k++) {
    const a = k / 3 * TAU + 0.3, X = s * (DRUM_L / 2 + 0.012), p = (d, b) => [X + s * 0.01, Math.cos(a + b) * d, Math.sin(a + b) * d];
    put(0, ribBand([p(0.02, 0.5), p(DRUM_R * 0.55, 0.3), p(DRUM_R * 0.96, 0)], 0.026, { q: 0.45, segs: 12, tip: 0.5, up: [s, 0, 0] }));
  }
  // the platen on the same axle, toothed; the roller against it
  const gear = (R, L, n, tooth) => sweep([[-L / 2, 0, 0], [0, 0, 0], [L / 2, 0, 0]], R, { radial: n * 2, nseg: 2, cap: true, q: 1, profile: (a) => { const k = 1 - tooth * (Math.round(a / TAU * n * 2) % 2); return [Math.cos(a) * k, Math.sin(a) * k]; } });
  put(0, gear(PLATEN_R, SLATE_W * 0.94, 11, 0.16).translate(PRESS_X, 0, 0), sweep([[PRESS_X - 0.14, 0, 0], [-DRUM_L / 2, 0, 0]], 0.026, { radial: 6, nseg: 2, q: 1 }));
  put(B_ROLL, gear(ROLL_R, SLATE_W * 0.94, 6, 0.2), sweep([[-0.14, 0, 0], [0.14, 0, 0]], 0.015, { radial: 5, nseg: 1, q: 1 }));
  // the crank's wheel: a ring, two bent spokes, a hooked grip
  put(B_CRANK, sweep(pathArc([0, 0, 0], 0.1, 0, TAU, 16, 'z'), 0.013, { closed: true, radial: 5, nseg: 14, q: 1 }));
  for (const a of [0.4, 0.4 + Math.PI]) put(B_CRANK, ribBand([[0, 0, 0], [Math.cos(a + 0.4) * 0.05, Math.sin(a + 0.4) * 0.05, 0.01], [Math.cos(a) * 0.1, Math.sin(a) * 0.1, 0]], 0.018, { q: 0.45, segs: 14, tip: 0.7, up: [0, 0, 1] }));
  put(B_CRANK, ribBand([[0.1, 0, 0], [0.105, 0.01, 0.05], [0.09, 0.03, 0.085]], 0.02, { q: 0.45, segs: 16, tip: 0.25, up: [0, 1, 0] }));
  // a slate: thin, its corners cut, a raised edge
  const w = SLATE_W / 2, h = SLATE_H / 2, c = 0.018, t = 0.007, rim = [[-w + c, -h], [w - c, -h], [w, -h + c], [w, h - c], [w - c, h], [-w + c, h], [-w, h - c], [-w, -h + c]];
  for (let k = 0; k < TURNS; k++) {
    const pos = [], nor = [], uv = [], idx = [];
    for (const sd of [1, -1]) { const b = pos.length / 3; rim.forEach((p) => { pos.push(p[0], p[1], sd * t); nor.push(0, 0, sd); uv.push(p[0] + k * 0.3, p[1]); }); for (let i = 1; i < 7; i++) idx.push(b, b + (sd > 0 ? i : i + 1), b + (sd > 0 ? i + 1 : i)); }
    rim.forEach((p, i) => { const q = rim[(i + 1) % 8], dx = q[1] - p[1], dy = p[0] - q[0], l = Math.hypot(dx, dy), b = pos.length / 3;
      for (const [e, z] of [[p, -t], [q, -t], [q, t], [p, t]]) { pos.push(e[0], e[1], z); nor.push(dx / l, dy / l, 0); uv.push(e[0], z); }
      idx.push(b, b + 1, b + 2, b, b + 2, b + 3); });
    put(B_SLATE + k, geo(pos, nor, uv, idx));
  }
  put(B_LID, lid()); put(B_LID + 1, lid());
  return mergeX(out);
}
// a sheet of glass, domed a little toward her
function pane() {
  const pos = [], nor = [], uv = [], idx = [], R = 4, A = 28;
  for (let i = 0; i <= R; i++) for (let j = 0; j <= A; j++) {
    const k = i / R * 0.985, p = oval(k, j / A * TAU), n = new THREE.Vector3((p[0]) * 0.55, (p[1] - OVAL.y) * 0.22, 1).normalize();
    pos.push(p[0], p[1], p[2] + 0.05 * (1 - k * k)); nor.push(n.x, n.y, n.z); uv.push(p[0], p[1]);
    if (i < R && j < A) { const a = i * (A + 1) + j, b = a + A + 1; idx.push(a, b, b + 1, a, b + 1, a + 1); }
  }
  return geo(pos, nor, uv, idx);
}
// one lid: half the oval in upright pleats, its hinge at x = 0 (beside the spine) and its middle edge just past the glass's
// middle; a thin closed shell. The other lid is the same turned half round about z: the shape is even above and below
function lid() {
  const pos = [], nor = [], uv = [], idx = [], U = 9, V = 4, b = OVAL.b + 0.06, W = LID_X + 0.012;
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= U; i++) for (let j = 0; j <= V; j++) {
      const v = -1 + 2 * j / V, u = i / U, x = W * (1 - u), h = Math.sqrt(Math.max(0.12, 1 - (u < 0.02 ? 0 : (LID_X - x) / (LID_X - 0.015)) ** 2)), odd = i % 2 ? 1 : -1;
      pos.push(-x, v * b * h, side * 0.007 + (i % 2 ? 0.05 : 0) - 0.035 * v * v);
      const n = new THREE.Vector3(odd * 0.45, v * 0.2, 1).normalize().multiplyScalar(side);
      nor.push(n.x, n.y, n.z); uv.push(u * 0.6, v * h);
      if (i < U && j < V) { const k = base + i * (V + 1) + j, q = k + V + 1; if (side > 0) idx.push(k, q, q + 1, k, q + 1, k + 1); else idx.push(k, q + 1, q, k, k + 1, q + 1); }
    }
  }
  return geo(pos, nor, uv, idx);
}
// the veil, in the frame of her face: (0, 0, 0) is VEIL_GAP before it, -z away from her; 40 threads, long and short, bowed round
// her face but never nearer than their middle, gathered above into three strands
function veilGeo() {
  const paths = [], N = 40;
  for (let i = 0; i < N; i++) {
    const u = i / (N - 1) * 2 - 1, x = u * 0.15, drop = -0.2 - 0.03 * Math.sin(i * 2.4) + 0.05 * u * u, z = -0.004 - 0.02 * (1 - u * u) - 0.006 * Math.abs(Math.sin(i * 1.7));
    const g = Math.round(u * 1.2) * 0.075;
    paths.push([[g, 0.36, -0.1], [x * 0.62 + g * 0.38, 0.27, z - 0.06], [x, 0.17, z - 0.012], [x * 1.02, 0.0, z], [x * 0.97, drop * 0.6, z - 0.004], [x * 0.93, drop, z - 0.012]]);
  }
  return filaments(paths, { w: 0.0013, q: 0.6 });
}

// shapes a frame grows (a draw range) or the shader sways: made once for all devices of the kind
function shapes(g) {
  if (g.mimicVeil) return;
  g.mimicVeil = veilGeo(); g.mimicFace = threads(); g.mimicLine = unitLine(); g.mimicPane = pane(); g.mimicMoves = moves();
}
// a device's own view of a shared shape (the arrays are the shape's; only how much of it is drawn is its own)
function part(D, g) {
  const o = new THREE.BufferGeometry();
  for (const k in g.attributes) o.setAttribute(k, g.attributes[k]);
  o.setIndex(g.index); o.boundingSphere = g.boundingSphere || (g.computeBoundingSphere(), g.boundingSphere); o.setDrawRange(0, 0);
  D._own.push(o);
  return o;
}

const FROM = [], TO = [];                          // the veil's three strands: from their gathers, up over the knot, onto the drum
for (let i = 0; i < 3; i++) { FROM.push(new THREE.Vector3((i - 1) * 0.075, 0.36, -0.1)); TO.push(new THREE.Vector3((i - 1) * 0.17, DRUM[1] - 0.12, DRUM[2] - 0.16)); }
const HOME = new THREE.Vector3(0, 2.2, -0.26);     // where the veil hangs with nobody under it: drawn up under the drum
const Z_AXIS = new THREE.Vector3(0, 0, 1);

// the veil's part of a frame, apart from the rest so that V8 keeps every number of it in registers (nothing is boxed)
function veilFrame(D, dev, v, m, up) {
  const s = v.s, dt = s.dt, run = s.run, cfg = dev.cfg || null;
  // the veil: down before her face while it reads her, turning as her head turns; else drawn up under the drum
  const down = m && !up && !s.shut && run > 0.02 ? 0 : 1;
  s.lift = down > s.lift ? Math.min(down, s.lift + dt * 0.7) : Math.max(down, s.lift - dt * 0.7);
  D._toWorld(dev, v.home.copy(HOME));
  D._worldQuat(v.grp, v.hq);
  const L = s.lift * s.lift * (3 - 2 * s.lift);
  v.veil.position.copy(v.home); v.veil.quaternion.copy(v.hq);
  if (m && L < 0.999) {
    const hs = m.j.head.scale, hk = hs && hs.x > 0 ? hs.x : 1;                                       // (D._headScale, written out: a number returned is boxed)
    v.p.x = 0; v.p.y = 3.4; v.p.z = HEAD_FRONT - VEIL_GAP / (m.s * hk);
    m.j.head.localToWorld(v.p); D._worldQuat(m.j.head, D._q);
    // (written out: a number handed to lerp or slerp is boxed; the two turns are never far apart, so a normalised blend will do)
    const k = 1 - L, a = v.veil.position, q = v.veil.quaternion, w = D._q, g = q.x * w.x + q.y * w.y + q.z * w.z + q.w * w.w < 0 ? -k : k;
    a.x += (v.p.x - a.x) * k; a.y += (v.p.y - a.y) * k; a.z += (v.p.z - a.z) * k;
    q.x = q.x * L + w.x * g; q.y = q.y * L + w.y * g; q.z = q.z * L + w.z * g; q.w = q.w * L + w.w * g; q.normalize();
  }
  v.veil.scale.y = 1 - 0.45 * L;
  v.veilDv.uPh = dev.ph * 1.7; v.veilDv.uSw = 0.0035 + 0.004 * (1 - L) * run;
  const shim = cfg && Number.isFinite(cfg.shimmer) ? cfg.shimmer : 0.5;
  s.tick = (s.tick + dt * 0.8) % 1;
  v.veilDv.uI += glowStep((L > 0.5 ? 0.16 : 0.42 + 0.3 * shim * 0.44 * Math.sin(TAU * s.tick)) * s.lit * (0.25 + 0.75 * run) - v.veilDv.uI);
  // its strands, up over the knot onto the drum
  v.veil.updateMatrixWorld();
  for (let i = 0; i < 3; i++) { v.a.copy(FROM[i]).applyMatrix4(v.veil.matrixWorld); D._toWorld(dev, v.b.copy(TO[i])); v.cords.set(i, v.a, v.b, -0.07, 0.0055); }
}

// the reel between two words of the server: it winds on at the rate it had, never more than a step ahead; a reel taken or
// wiped starts from the word. The drum turns once a slate, only forward, and stands when nothing is wound
function wind(s) {
  const rec = s.word, on = s.on, dt = s.dt;
  s.since += dt;
  if (rec > s.was + 0.001) { const q = (rec - s.was) / Math.max(1, s.since); s.rate = q > 0.02 ? 0.02 : q; s.was = rec; s.since = 0.001; }
  else if (rec < s.was - 0.02) { s.was = rec; s.since = 0.001; s.rate = 0.0101; }
  const before = s.rec;
  if (rec < s.rec - 0.08) s.rec = rec;
  else if (rec > s.rec + 0.005) s.rec += Math.min(rec - s.rec, dt * (0.02 + (rec - s.rec) * 0.8));
  else if (s.rec < Math.min(1, rec + 0.055)) s.rec += s.rate * on * dt;
  const d = s.rec > before && dt > 0 ? (s.rec - before) * TURNS * TAU / dt : 0;
  s.spin += ((d > 1.4 ? 1.4 : d) - s.spin) * (1 - Math.exp(-dt * 2.5));
  s.turn += s.spin * dt; if (s.turn > TAU) s.turn -= TAU;
}

// a turning part's matrix: its angle from A[i], about x (the drum, the roller) or about z (the crank); its place is set once,
// in build (a computed number handed over would be boxed: hence the arrays)
function spinX(e, A, i) { const c = Math.cos(A[i]), n = Math.sin(A[i]); e[5] = c; e[6] = n; e[9] = -n; e[10] = c; }
function spinZ(e, A, i) { const c = Math.cos(A[i]), n = Math.sin(A[i]); e[0] = c; e[1] = n; e[4] = -n; e[5] = c; }

// the drum, its press and the way of the slates
function press(v, near) {
  const s = v.s, M = v.M, sl = v.sl, at = v.at, dt = s.dt, L = v.lines.instanceMatrix.array, r = DRUM_R + 0.012;
  v.ang[0] = s.turn; v.ang[1] = -2 * s.turn;
  spinX(M[0].elements, v.ang, 0); spinX(M[B_ROLL].elements, v.ang, 1); spinZ(M[B_CRANK].elements, v.ang, 0);
  const seg = TAU * r / PER * 1.04;
  for (let i = 0; i < SEGS; i++) {
    const a = i / PER * TAU + s.turn, c = Math.cos(a), n = Math.sin(a), o = i * 16;
    L[o] = 0.046; L[o + 5] = n * seg; L[o + 6] = -c * seg; L[o + 9] = c; L[o + 10] = n;
    L[o + 12] = DRUM[0] - REEL_L / 2 + REEL_L * i / SEGS; L[o + 13] = DRUM[1] + c * r; L[o + 14] = DRUM[2] + n * r; L[o + 15] = 1;
  }
  const done = s.rec * TURNS, whole = Math.floor(done + 0.001);
  for (let k = 0; k < TURNS; k++) {
    const b = k * 4, want = done - k < 0 ? 0 : done - k > 0.999 ? 1 : done - k;
    // taken away: it goes dark, is lifted off its slot, and comes back blank into the claws
    if (sl[b + 2] > 0 || (want < sl[b] - 0.05 && sl[b] > 0)) {
      if (sl[b] > 0) { sl[b + 2] += dt * 0.9; if (sl[b + 2] >= 1) { sl[b] = 0; sl[b + 1] = 0; sl[b + 3] = k; } }
      else sl[b + 2] = Math.max(0, sl[b + 2] - dt * 0.9);
    } else {
      sl[b] = want;
      if (want >= 1) sl[b + 1] = Math.min(1, sl[b + 1] + dt * 0.55);
      const j = Math.max(0, k - whole);
      sl[b + 3] += Math.max(-dt * 1.6, Math.min(dt * 1.6, j - sl[b + 3]));
    }
    // where it is now: in the pile, in the nip, on the rails, in its slot
    const g = sl[b + 2], z = sl[b + 1], u = z > 0 ? U_OUT + (SLOT[k] - U_OUT) * z * z * (3 - 2 * z) : U_OUT * sl[b], x = u * WN, i0 = Math.min(WN - 1, Math.floor(x)), w = x - i0, big = 1 - g * g * (3 - 2 * g);
    for (let n = 0; n < 12; n++) { const p = i0 * 12 + n; at[n] = WAYT[p] + (WAYT[p + 12] - WAYT[p]) * w; }
    const off = (sl[b] > 0 ? 0 : sl[b + 3] * 0.026) + g * 0.12, lift = sl[b] > 0 ? 0 : g * 0.16;
    at[9] += at[6] * off; at[10] += at[7] * off + lift; at[11] += at[8] * off;
    const e = M[B_SLATE + k].elements;
    e[0] = at[0] * big; e[1] = at[1] * big; e[2] = at[2] * big; e[4] = at[3] * big; e[5] = at[4] * big; e[6] = at[5] * big; e[8] = at[6] * big; e[9] = at[7] * big; e[10] = at[8] * big;
    e[12] = at[9]; e[13] = at[10]; e[14] = at[11];
    for (let l = 0; l < ETCH; l++) {
      const o = (SEGS + k * ETCH + l) * 16, q = (k * ETCH + l) * 4, X = FACE[q] * big, Y = FACE[q + 1] * big, W = FACE[q + 2] * 2 * big * near, H = FACE[q + 3] * 2 * big;
      L[o] = at[0] * W; L[o + 1] = at[1] * W; L[o + 2] = at[2] * W; L[o + 4] = at[3] * H; L[o + 5] = at[4] * H; L[o + 6] = at[5] * H; L[o + 8] = at[6]; L[o + 9] = at[7]; L[o + 10] = at[8];
      L[o + 12] = at[9] + at[0] * X + at[3] * Y + at[6] * 0.0085; L[o + 13] = at[10] + at[1] * X + at[4] * Y + at[7] * 0.0085; L[o + 14] = at[11] + at[2] * X + at[5] * Y + at[8] * 0.0085; L[o + 15] = 1;
    }
  }
  v.lines.instanceMatrix.needsUpdate = true;
}

// their light: the spiral as long as the reel, a slate's lines as far as it has passed the platen; broken where she lied
function light(v) {
  const s = v.s, col = v.col, C = v.lines.instanceColor.array, sl = v.sl, lvl = s.lit * (0.35 + 0.65 * s.run), wound = s.rec * SEGS;
  s.broke += (s.wrong - s.broke) * (1 - Math.exp(-s.dt * 2));
  for (let i = 0; i < SEGS + TURNS * ETCH; i++) {
    let on = 0.001;
    if (i < SEGS) on = i < wound ? 0.9 * v.ang[2] : 0.001;
    else {
      const k = Math.floor((i - SEGS) / ETCH), l = (i - SEGS) % ETCH, b = k * 4;
      on = l > 12 ? 0.34 : sl[b + 2] > 0 ? 0.001 : (l + 0.5) / 13 < 1 - (1 - sl[b]) * 1.6 ? 0.95 : 0.001;
    }
    const hole = i < SEGS ? (i * 7) % 11 < 5 : (i - SEGS) % ETCH < 13 && (i * 5) % 7 < 3;
    const want = on * lvl * (hole ? 1 - 0.94 * s.broke : 1), d = want - col[i];
    col[i] += d > 0.15 ? 0.15 : d < -0.15 ? -0.15 : d;
    const o = i * 3; C[o] = col[i]; C[o + 1] = col[i]; C[o + 2] = col[i];
  }
  v.lines.instanceColor.needsUpdate = true;
}

// the one in the glass: her head's turn as a mirror gives it, but late - half a second with an empty reel, less with a full
// one - and every half minute something she did not do: it tilts its head, and looks at her
function mirror(D, v, m, f) {
  const s = v.s, H = v.head, h = v.ht, p = v.p;
  D._worldQuat(v.grp, v.hq);
  if (m) {
    const e = m.j.head.matrixWorld.elements;
    p.x = -e[8]; p.y = -e[9]; p.z = -e[10]; p.normalize(); v.hi.copy(v.hq).invert(); p.applyQuaternion(v.hi);
    h[0] = Math.atan2(p.x, p.z < -0.2 ? -p.z : 0.2); h[1] = p.y;
  } else { h[0] = 0.12 * Math.sin(f.t * 0.31); h[1] = 0.05 * Math.sin(f.t * 0.23); }
  h[2] += s.dt;
  if (h[2] >= 0.05) { h[2] = h[2] > 0.1 ? 0 : h[2] - 0.05; v.hn = (v.hn + 1) & 63; H[v.hn * 2] = h[0]; H[v.hn * 2 + 1] = h[1]; }
  const i = (v.hn - Math.round((0.5 - 0.35 * s.rec) * 20) + 64) & 63, k = (1 - Math.exp(-s.dt * 9)) * (s.run > 0.01 ? 1 : 0);          // (dead glass is only glass)
  s.own = (s.own + s.dt * s.run) % 29;
  const g = s.own < 3.2 && s.rec > 0.15 ? Math.sin(Math.PI * s.own / 3.2) ** 2 : 0;
  const y = (H[i * 2] * 1.3 * (1 - 0.7 * g) + 0.1 * g) * 0.5, x = (-H[i * 2 + 1] * 1.2 + 0.1 * g) * 0.5, z = 0.24 * g * 0.5;
  const sy = Math.sin(y), cy = Math.cos(y), sx = Math.sin(x), cx = Math.cos(x), sz = Math.sin(z), cz = Math.cos(z), ax = cy * sx, ay = sy * cx, az = -sy * sx, aw = cy * cx;
  const Q = v.fq;
  Q[0] += (ax * cz + ay * sz - Q[0]) * k; Q[1] += (ay * cz - ax * sz - Q[1]) * k; Q[2] += (az * cz + aw * sz - Q[2]) * k; Q[3] += (aw * cz - az * sz - Q[3]) * k;
  const l = 1 / Math.sqrt(Q[0] * Q[0] + Q[1] * Q[1] + Q[2] * Q[2] + Q[3] * Q[3]);
  Q[0] *= l; Q[1] *= l; Q[2] *= l; Q[3] *= l; v.face.quaternion.fromArray(Q);
}

// her cuffs: a band of sinew round each wrist, tied to the rest. They follow her arms, which are no two alike, half a
// finger off her sleeve; with nobody there they stand open on the rests' ends. Corners of a band: (x, z) of the forearm's frame,
// its under side at +z; each link from one corner to the next, the last down to the rest
const CUFF = [[-1, 1, -1, -1], [-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [0, 1, 0, 0]];
function cuffFrame(D, dev, v, m) {
  const a = v.a, b = v.b, w = v.w;
  for (let k = 0; k < 2; k++) {
    const side = k ? 1 : -1, j = m ? (k ? m.j.elbowR : m.j.elbowL) : null;
    if (j) { w[0] = m.B.armW * 0.5 + 0.024 / m.s; w[1] = m.B.armD * 0.5 + 0.024 / m.s; w[2] = -m.B.lowerArm * 0.6; j.updateWorldMatrix(true, false); }
    for (let i = 0; i < 5; i++) {                  // (component by component: a computed number handed to set() is boxed)
      const c = CUFF[i];
      if (j) {
        a.x = c[0] * w[0]; a.y = w[2]; a.z = c[1] * w[1]; a.applyMatrix4(j.matrixWorld);
        b.x = c[2] * w[0]; b.y = w[2]; b.z = c[3] * w[1]; b.applyMatrix4(j.matrixWorld);
      } else {
        a.x = side * REST_X + c[0] * 0.07; a.y = REST_Y + 0.09 - c[1] * 0.075; a.z = REST_Z - 0.03; D._toWorld(dev, a);
        b.x = side * REST_X + c[2] * 0.07; b.y = REST_Y + 0.09 - c[3] * 0.075; b.z = REST_Z - 0.03; D._toWorld(dev, b);
      }
      if (i === 4) { b.x = side * REST_X; b.y = REST_Y; b.z = REST_Z - 0.03; D._toWorld(dev, b); }
      v.cords.set(3 + k * 5 + i, a, b, 0, 0.0145);
    }
  }
  v.cords.commit();
}

const OUT = wayAt(SLOT[3], 0, 0.14);               // (before the slates' faces, half-way down the rack)
const KIND = {
  tier: 'standard', at: [0, 1.3, -0.4], far: true, batch: false,
  seats: [seat(0, SEAT_Y, SEAT_Z)], pose: 'mimic',
  standin: { on: 'talk', off: 'watch', night: 'doze', mix: [['silence', 0.15], ['listen', 0.2]] },
  demo: { st: { rec: 0.55, cov: 0, dim: 0, spoil: 0, mask: 0, clue: 0 }, st2: { rec: 0.85, cov: 0, dim: 0.25, spoil: 1, mask: 0, clue: 0 }, occ: 1 },
  reads: ['rec', 'cov', 'dim', 'spoil', 'mask', 'clue'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.45, 4.6, 0.12, 2.35, 0.3], detail: [0, 1.6, -0.3, 3.0, 2.5, 0.12], cam: [4.6, 1.9, -0.12],
  beacons: [[0, OVAL.y, OVAL.z, 0.9, 'glow', (d) => (0.25 + 0.45 * c01(d.st.rec)) * (1 - 0.6 * c01(d.st.cov)) * d.glowK], [DRUM[0], DRUM[1], DRUM[2], 0.5, 'glow']],
  pick: [[-0.85, 0, -0.55, 0.85, 2.65, -0.3], [-0.74, 0, -0.3, 0.74, 1.45, 0.7], [-0.74, 2.5, -0.35, 0.5, 3.05, 0.25], [-0.98, 0.6, 0.15, -0.75, 1.75, 0.72]],
  // (three places behind her chair, the near side of the machine: the crank of the drum, the lids' lever and its root. No
  // hand of theirs comes near her)
  service: { collect: ['tend', OUT], uncover: ['lever', LEVER], restart: ['probe', [-0.24, 1.08, 0.64], 'wand'], _: ['tend', CRANK] },
  sound: { r: 10, fn: 'mimic' },
  ownGlow: true,
  out: OUT, in: [PRESS_X, 3.05, 0.09],               // the full rack; where blank slates are set into the claws

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], glow = [], qb = far ? q : 0.7;
    // the two spines and their knot: one arch, thinning upward, each vertebra riding on a dark cord
    if (far) bone.push(sweep(ARCH, (t) => 0.085 - 0.03 * Math.sin(Math.PI * t), { radial: 5, segs: 7, q: 1 }));
    else {
      bone.push(vertebralArch(ARCH, { q: 0.5, pitch: 0.46, scale: (t) => 1.25 - 0.42 * Math.sin(Math.PI * t), vert: { r: 0.075, h: 0.12, proc: 0.11, trans: 0.07, artic: false }, back: [0, 0, -1] }));
      chitin.push(sweep(ARCH, (t) => 0.06 - 0.02 * Math.sin(Math.PI * t), { radial: 4, segs: 5 }));
    }
    for (const s of [1, -1]) bone.push(rootFlare([s * 0.6, 0, -0.34], [0, 1, 0], 0.085, { q: far ? q : 0.55, seed: 5 + s, spread: 2.2, h: 0.24 }));
    bone.push(boneKnot([0, 2.6, -0.37], 0.085, { q: qb, seed: 8, sx: 1.4 }));
    // the glass's lip: a dark lid-like rim, a thin line of light in it
    const ring = []; for (let i = 0; i < 40; i++) ring.push(oval(1, i / 40 * TAU));
    chitin.push(sweep(ring, (t) => (0.034 + 0.008 * Math.sin(t * TAU * 9)) * (1 - 0.45 * Math.exp(-(((t - 0.75) / 0.13) ** 2))), { closed: true, radial: far ? 4 : 5, segs: 6, profile: (a) => [Math.cos(a), 1.5 * Math.sin(a)] }));
    const seam = ring.map((p) => [p[0] * 0.945, OVAL.y + (p[1] - OVAL.y) * 0.968, p[2] + 0.028]);
    glow.push(sweep(seam, 0.0105, { closed: true, radial: 3, segs: far ? 6 : 8 }));
    for (const [y, k] of far ? [] : [[0.8, 0.37], [1.42, 0.49], [2.0, 0.39]]) for (const s of [1, -1]) {                       // the lip held by the spines
      const p = atY(y, s); bone.push(sweep([[p[0], p[1], p[2] + 0.02], [(p[0] + s * k) / 2, y - 0.012, OVAL.z], [s * k, y - 0.02, OVAL.z + 0.01]], (t) => 0.013 + 0.03 * (t - 0.5) ** 2, { radial: 5, segs: 14 }));
    }
    // the wings: blades of chitin, a pale rib along the back of each, a seam of light along its edge
    for (const b of BLADES) {
      const up = [0, 1, 0];
      chitin.push(ribBand(b.path, b.w, { q: far ? q : 0.8, segs: 9, k: 0.13, tip: 0.22, head: 0.5, keel: 0.5, keelSide: -b.s, twist: 0.25 * b.s, up, aK: b.i }));
      if (!far) {
        bone.push(sweep(b.path.map((p) => [p[0] + b.s * 0.02, p[1] + 0.004, p[2] - 0.006]), (t) => 0.018 * (1 - 0.75 * t), { radial: 4, segs: 6 }));
        glow.push(sweep(b.path.slice(1).map((p, j) => [p[0] - b.s * 0.012, p[1] - b.w * (0.74 - 0.17 * j), p[2] + 0.004]), 0.0035, { radial: 3, segs: 7 }));
        if (b.i === 2) chitin.push(tendonWrap(b.path, 0.02, 0.12, 0.034, { q: 0.3, turns: 1.6, a0: b.i }));
      }
    }
    // the drum over the knot: a ridged shell between two bone wheels, on two horns
    const shell = latheX([[0.03, -DRUM_L / 2], [DRUM_R * 0.93, -DRUM_L / 2 + 0.01], [DRUM_R, -DRUM_L / 2 + 0.05], [DRUM_R * 0.975, 0], [DRUM_R, DRUM_L / 2 - 0.05], [DRUM_R * 0.93, DRUM_L / 2 - 0.01], [0.03, DRUM_L / 2]], { q: far ? 0.5 : 0.8, seg: 22 });
    if (far) chitin.push(shell.rotateZ(Math.PI / 2).translate(...DRUM));                                 // (near it turns: moves())
    for (const s of [1, -1]) {
      const X = s * (DRUM_L / 2 + 0.012), hub = [DRUM[0] + X, DRUM[1], DRUM[2]];
      bone.push(sweep(pathArc(hub, DRUM_R * 0.98, 0, TAU, 22, 'x'), 0.016, { closed: true, radial: far ? 3 : 4, segs: far ? 8 : 10 }), boneKnot([hub[0] + s * 0.015, hub[1], hub[2]], 0.042, { q: 0.45, seed: 12 + s }));
      const p = atY(2.3, s);
      bone.push(ribBand([p, [s * 0.64, 2.44, -0.4], [s * 0.6, 2.64, -0.24], [hub[0] + s * 0.03, hub[1], hub[2]]], 0.042, { q: qb, segs: 9, tip: 0.6, keelSide: s, up: [0, 0, 1] }));
    }
    // the column held from behind: ribs of the spines along its sides, two claws over its top
    for (const s of [1, -1]) {
      for (const y of far ? [1.3] : [0.62, 1.3, 2.05]) {
        const p = atY(y, s), e = eye(y - 0.05, s), q3 = [[p[0], y, p[2] - 0.03], [s * 0.67, y + 0.05, -0.8], [s * 0.62, y + 0.02, -1.25], e];
        bone.push(ribBand(q3, 0.045, { q: far ? q : 0.6, segs: 8, tip: 0.45, keelSide: s, up: [0, 1, 0] }));
        glow.push(sweep(q3.map((a) => [a[0] + s * 0.012, a[1] + 0.045, a[2]]), 0.0045, { radial: 3, segs: far ? 3 : 4 }));             // (a nerve of light along each, back to front)
      }
      bone.push(ribBand([[s * 0.06, 2.6, -0.4], [s * 0.2, 2.9, -0.44], [s * 0.3, 3.05, -0.66], [s * 0.36, 3.02, -1.0]], 0.05, { q: far ? q : 0.6, segs: 8, tip: 0.25, keelSide: s, up: [0, 0, 1] }));
    }
    // the eyepiece the Mask looks in at: a second lip on the column's far side, where the ribs come together
    const eyeR = []; for (let i = 0; i < 28; i++) { const a = i / 28 * TAU; eyeR.push([Math.cos(a) * EYE.a, EYE.y + Math.sin(a) * EYE.b, EYE.z]); }
    chitin.push(sweep(eyeR, (t) => 0.03 + 0.007 * Math.sin(t * TAU * 7), { closed: true, radial: far ? 3 : 4, segs: far ? 5 : 6 }));
    glow.push(sweep(eyeR.map((p) => [p[0] * 0.93, EYE.y + (p[1] - EYE.y) * 0.96, EYE.z - 0.026]), 0.008, { closed: true, radial: 3, segs: far ? 5 : 6 }));
    // the press: two cheeks of bone out of the drum's left horn, under the roller, up behind the pile, hooked over it
    for (const d of far ? [0] : [-1, 1]) {
      const X = PRESS_X + d * 0.13;
      bone.push(ribBand([[-0.6, 2.56, -0.3], [X, 2.6, -0.16], [X, 2.68, 0.06], [X, 2.84, 0.16 + 0.04], [X, 3.0, 0.235], [X * 0.995, 3.075, 0.16], [X * 0.99, 3.07, 0.07]], 0.034, { q: qb, segs: 9, tip: 0.2, keelSide: d || 1, up: [1, 0, 0] }));
    }
    // the rack: two rails from under the press down beside her chair, a rung under each slot, their feet in the floor's root
    const rail = (d) => { const o = []; for (let i = 0; i <= 9; i++) o.push(wayAt(U_OUT + (1 - U_OUT) * i / 9, d * 0.122, -0.014)); o.push([-0.87 + d * 0.06, 0.45, 0.69], [-0.76 + d * 0.02, 0.2, 0.62], [-0.56, 0.05, 0.36]); return o; };
    for (const d of [-1, 1]) bone.push(sweep([[-0.6 + d * 0.05, 2.6, -0.2], ...rail(d)], (t) => 0.019 + 0.005 * Math.sin(t * 70), { radial: far ? 3 : 4, segs: far ? 3 : 7 }));
    if (!far) for (let k = 0; k < TURNS; k++) {
      const u = SLOT[k] + (SLATE_H / 2 + 0.002) / WAY_L;
      bone.push(sweep([wayAt(u, -0.12, -0.014), wayAt(u, -0.06, 0.006), wayAt(u, 0.06, 0.006), wayAt(u, 0.12, -0.014)], 0.009, { radial: 3, nseg: 2, q: 1 }));
    }
    for (const [y, k] of far ? [[0.9, 2]] : [[0.62, 1], [1.02, 4], [1.4, 6]]) {                                                              // (held by the chair's spine: three ribs that end round its far rail)
      const a = wayAt(SLOT[k], 0.1, -0.05), b = wayAt(SLOT[k], -0.13, -0.045), c = wayAt(SLOT[k], -0.155, 0.02);
      bone.push(ribBand([[0, y, 0.59], [-0.3, y + 0.06, 0.66], [a[0] + 0.12, a[1] + 0.02, a[2] + 0.02], a, b, c], 0.042, { q: far ? q : 0.6, segs: 9, tip: 0.3, up: [0, 1, 0] }));
    }
    // two limbs out of the chair's spine: the drum's crank, the lids' lever; tendons carry their turning forward and up
    for (const [c, s] of [[CRANK, 1], [LEVER, -1]]) {
      bone.push(ribBand([[s * 0.02, 0.98, 0.6], [c[0] * 0.5, 1.0, c[2] + 0.02], [c[0] * 0.95, c[1] - 0.04, c[2] + 0.01], [c[0], c[1] + 0.05, c[2] - 0.02]], 0.045, { q: qb, segs: 10, tip: 0.4, keelSide: s, up: [0, 1, 0] }), boneKnot([c[0], c[1], c[2] - 0.012], 0.036, { q: 0.45, seed: 7 + s }));
      if (far) continue;
      if (s < 0) bone.push(ribBand([[c[0], c[1] - 0.02, c[2]], [c[0] + 0.02, c[1] + 0.14, c[2] + 0.05], [c[0] + 0.05, c[1] + 0.27, c[2] + 0.03]], 0.026, { q: 0.6, segs: 12, tip: 0.3, up: [1, 0, 0] }));
      const way = s > 0 ? [[c[0], c[1] + 0.03, c[2]], [0.66, 1.62, 0.52], [0.7, 2.2, 0.16], [DRUM_L / 2 + 0.03, DRUM[1] - 0.05, DRUM[2] + 0.02]] : [[c[0], c[1] + 0.03, c[2]], [-0.6, 1.42, 0.44], [-0.66, 1.62, 0.0], atY(1.66, -1)];
      chitin.push(sweep(way, (t) => 0.014 + 0.006 * Math.sin(t * 40), { radial: 4, segs: 9 }));
    }
    // her chair, grown from the same roots: a seat, a short spine behind it, ribs for her back above her skirts' reach, the rests
    const st = seatGeo('stool', { h: SEAT_Y, w: 0.48, d: 0.31, q: 0.3, seed: 4 });
    chitin.push(st.pad.translate(0, 0, SEAT_Z + 0.025));
    // what carries her: a trunk of its own out of the floor, five ribs fanned from it under the cushion, two out to its sides (all of it inside her skirts' reach)
    bone.push(sweep([[0, 0, SEAT_Z + 0.12], [0.01, 0.22, SEAT_Z + 0.05], [-0.01, 0.42, SEAT_Z + 0.03], [0, SEAT_Y - 0.08, SEAT_Z + 0.02]], (t) => (0.06 - 0.022 * Math.sin(Math.PI * t)) * (1 + 0.24 * Math.sin(t * 22) ** 2), { radial: far ? 4 : 6, segs: far ? 4 : 16 }));
    bone.push(rootFlare([0, 0, SEAT_Z + 0.12], [0, 1, 0], 0.062, { q: far ? q : 0.45, seed: 3, spread: 2.1, h: 0.14 }));
    for (const x of far ? [-0.2, 0.2] : [-0.2, -0.11, 0, 0.11, 0.2]) bone.push(ribBand([[x * 0.15, SEAT_Y - 0.14, SEAT_Z + 0.04], [x * 0.75, SEAT_Y - 0.09, SEAT_Z - 0.03], [x, SEAT_Y - 0.065, SEAT_Z - 0.11], [x * 1.02, SEAT_Y - 0.05, SEAT_Z - 0.135]], 0.026, { q: far ? q : 0.5, segs: 11, tip: 0.5, up: [0, 1, 0] }));
    for (const s of [1, -1]) bone.push(ribBand([[s * 0.02, 0.2, SEAT_Z + 0.07], [s * 0.1, 0.4, SEAT_Z + 0.08], [s * 0.19, SEAT_Y - 0.09, SEAT_Z + 0.07], [s * 0.205, SEAT_Y - 0.055, SEAT_Z + 0.0]], 0.04, { q: qb, segs: 10, tip: 0.4, keelSide: s, up: [0, 1, 0] }));
    const back = [[0, 0.0, 0.56], [0, 0.45, 0.6], [0, 1.0, 0.6], [0, 1.46, 0.54]];
    bone.push(sweep(back, (t) => (0.062 - 0.022 * t) * (1 + 0.3 * Math.sin(t * 40) ** 2), { radial: far ? 4 : 6, segs: far ? 5 : 16, cap: true }));
    bone.push(rootFlare([0, 0, 0.56], [0, 1, 0], 0.07, { q: far ? q : 0.5, seed: 9, spread: 2.1, h: 0.18 }));
    for (const y of far ? [1.2] : [1.12, 1.24, 1.36]) for (const s of [1, -1]) {
      const z = 0.58 - (y - 1.05) * 0.1;
      bone.push(ribBand([[s * 0.03, y, z], [s * 0.2, y + 0.04, z + 0.01], [s * 0.38, y + 0.03, z - 0.08], [s * 0.47, y - 0.03, z - 0.24]], 0.03, { q: qb, segs: 10, tip: 0.35, keelSide: s, up: [0, 1, 0] }));
    }
    for (const s of [1, -1]) {
      const rest = [atY(0.7, s), [s * 0.66, 0.9, -0.44], [s * 0.6, 1.0, -0.32], [s * 0.46, REST_Y + 0.02, REST_Z - 0.09], [s * REST_X, REST_Y, REST_Z - 0.03]];
      bone.push(ribBand(rest, 0.036, { q: qb, segs: 9, k: 0.45, tip: 0.8, keel: 0, up: [0, 1, 0], twist: 0 }));     // her rests: out of the spines, round outside her skirts, to under her hands
      // the roots along the floor: from her chair's to the spines'
      const run = [[s * 0.1, 0.03, 0.55], [s * 0.42, 0.05, 0.46], [s * 0.62, 0.045, 0.2], [s * 0.67, 0.05, -0.08], [s * 0.61, 0.06, -0.3]];
      chitin.push(sweep(run, (t) => 0.034 + 0.008 * Math.sin(t * 60) + 0.02 * (t - 0.5) ** 2 * 4, { radial: 5, segs: far ? 3 : 10 }));
      if (!far) for (const k of [1, 3]) bone.push(boneClampLite(run[k], 0.052));
      bone.push(ribBand([[s * 0.64, 0.1, -0.24], [s * 0.5, 0.31, -0.22], [s * 0.24, 0.392, -0.21], [0, 0.385, -0.22]], 0.034, { q: qb, segs: 10, tip: 0.85, up: [0, 1, 0], keel: 0 }));   // the foot rail
    }
    // the Mask's stool behind the glass, tied by one root
    const ms = seatGeo('stool', { q: 0.22, seed: 6 });
    bone.push(ms.frame.translate(0, 0, MASK_Z)); chitin.push(ms.pad.translate(0, 0, MASK_Z));
    if (!far) chitin.push(sweep([[0.05, 0.03, MASK_Z + 0.1], [0.4, 0.05, -1.75], [0.6, 0.05, -1.2], [0.62, 0.05, -0.4]], (t) => 0.03 + 0.012 * t, { radial: 5, segs: 8 }));
    return { base: { bone, chitin, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the glass
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.014, 0.034, 0.03), uAlpha: 0.45, uMistC: rawCol(0.3, 0.55, 0.48), uMist: 0 };
    D._mesh(S.g.mimicPane, S.m.glassF, v.glassDv, near).renderOrder = 9;
    // the face of threads just behind it
    v.faceDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.faceG = part(D, S.g.mimicFace);
    v.face = D._mesh(v.faceG, S.m.glow, v.faceDv, near); v.face.position.set(0, FACE_Y - NECK, OVAL.z - 0.03); v.face.renderOrder = 7;
    // what moves, one draw
    const M = v.M = [];
    for (let i = 0; i < 24; i++) { const m = new THREE.Matrix4(); m.elements.fill(0.5); M.push(m.identity()); }          // (a list of fractions from the start)
    M[0].setPosition(DRUM[0], DRUM[1], DRUM[2]); M[B_ROLL].setPosition(ROLL[0], ROLL[1], ROLL[2]); M[B_CRANK].setPosition(CRANK[0], CRANK[1], CRANK[2] + 0.05);
    v.ang = new Float64Array(3); v.ang[2] = 0.9;
    D._mesh(S.g.mimicMoves, S.m.mv('chitin', 'SKIN'), { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: dev.u.uGlowI, uFloorY: dev.u.uFloorY, uBones: M }, near).frustumCulled = false;
    // the lines of light, one draw: the spiral on the drum, and her faces on the slates
    v.lines = D._inst(S.g.mimicLine, S.m.glow, { uColor: dev.u.uGlowC, uI: 1 }, SEGS + TURNS * ETCH, v.grp, true);
    v.lines.renderOrder = 10; v.lines.instanceMatrix.array.fill(0); v.lines.instanceColor.array.fill(0);
    // the veil and its strands: in the world's frame, for it hangs from her face
    v.veilC = rawCol(0.62, 0.92, 0.82);
    v.veilDv = { uColor: v.veilC, uI: 0, uPh: 0, uSw: 0.004 };
    v.veil = D._mesh(S.g.mimicVeil, S.m.mv('filament', 'SWAY'), v.veilDv, v.att); v.veil.frustumCulled = false;
    v.cords = D._flex(3 + 2 * CUFF.length, 6, 3, S.m.sinew, dev.u, v.att);
    v.home = new THREE.Vector3(); v.hq = new THREE.Quaternion(); v.p = new THREE.Vector3(); v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.sc = new THREE.Vector3(); v.w = new Float64Array(3); v.hi = new THREE.Quaternion();
    v.q0 = new THREE.Quaternion(); v.q1 = new THREE.Quaternion().setFromAxisAngle(Z_AXIS, Math.PI);
    // the reel as the picture has it: how far it is wound (it runs on between two words of the server at the rate it last had)
    const r0 = c01(dev.st && dev.st.rec);
    v.s = { rec: r0 + 1e-9, was: r0 + 1e-9, since: 0.01, rate: 0.0101, cov: 0.01, lift: 0.99, turn: r0 * TURNS % 1 * TAU + 0.001, spin: 0.01, run: 0.99, lit: 0.01, shut: 0.01, dt: 0.01, tick: 0.01, own: dev.seed % 29 + 0.01, broke: 0.01, word: r0 + 1e-9, on: 0.01, wrong: 0.0001 };
    // of each slate: 0 how far it is printed, 1 how far it has slid, 2 how far it is being lifted off, 3 its place in the pile
    v.sl = new Float64Array(TURNS * 4);
    for (let k = 0; k < TURNS; k++) { const p = c01(r0 * TURNS - k); v.sl[k * 4] = p; v.sl[k * 4 + 1] = p >= 1 ? 1 : 0; v.sl[k * 4 + 3] = Math.max(0, k - Math.floor(r0 * TURNS)); }
    v.at = new Float64Array(13); v.col = new Float64Array(SEGS + TURNS * ETCH);
    v.head = new Float64Array(64 * 2); v.hn = 0; v.ht = new Float64Array(3); v.fq = new Float64Array([0, 0, 0, 1]);                 // (how her head stood, twenty times a second)
    v.tint = ''; v.vcol = ''; v.heard = 0; v.lastCov = -1;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, cfg = dev.cfg || null, live = st.on === 0 || st.on === false ? 0 : c01(dev.pw * 5), run = live * dev.pwK, lit = (0.15 + 0.85 * live) * dev.glowK;
    const m = f.full ? D._model(f.occ[0]) : null, e = f.occ[0], hold = e && e.last ? e.last.hold : null, up = hold && hold.vl ? 1 : 0;
    const cov = c01(st.cov), rec = c01(st.rec), busy = e && !up && cov < 0.5 ? 1 : 0;
    s.word = rec + 1e-9; s.on = run * busy; s.dt = dt; s.run = run; s.lit = lit; s.wrong = st.spoil ? 0.9999 : 0.0001;
    wind(s);
    // the lids: a second to cross, whichever way
    s.cov = cov > s.cov ? Math.min(cov, s.cov + dt) : Math.max(cov, s.cov - dt);
    // the light of the seams: the dimmed booth takes seven tenths of it
    pulseStep(dev, 0.35, f);
    const g = v.gdv, dimK = 1 - 0.7 * c01(st.dim);
    g.uI += glowStep((0.2 + 0.75 * run * dimK) * lit * (0.93 + 0.07 * Math.sin(dev.ph)) - g.uI);
    // (the drum's lock shows on the drum itself, in step with the ring on the panel: the spiral is dimmest where a catch is right)
    v.ang[2] = f.full && st.clue && typeof st.clue.drum === 'number' ? timingGlow(f.rt, st.clue.drum) : 0.9;
    press(v, f.full ? 1 : 0); light(v);
    if (!f.full) return;
    // the Looks: the glass's tint, the veil's colour, the learnt face shown or not
    if (cfg) {
      if (typeof cfg.tint === 'string' && cfg.tint !== v.tint) { v.tint = cfg.tint; setHex(v.glassDv.uTint, cfg.tint, '#203830'); v.glassDv.uTint.multiplyScalar(0.55); }
      if (typeof cfg.veil === 'string' && cfg.veil !== v.vcol) { v.vcol = cfg.veil; setHex(v.veilC, cfg.veil, '#9fe8d0'); }
    }
    // the face in the glass: as much of it as it has learnt; it gives way to a Mask behind the glass, and to the lids
    const fq = v.faceG.index.count / 6, fw = Math.ceil(s.rec * fq) * 6;
    if (v.faceG.drawRange.count !== fw) v.faceG.drawRange.count = fw;
    const show = cfg && cfg.contour === false ? 0 : 1;
    v.faceDv.uI += glowStep(0.95 * show * (1 - s.cov) * (st.mask ? 0.12 : 1) * lit * (0.3 + 0.7 * run) * (0.92 + 0.08 * Math.sin(dev.ph * 1.3)) - v.faceDv.uI);
    v.face.visible = v.faceDv.uI > 0.01;
    const dk = cfg && Number.isFinite(cfg.dark) ? c01(cfg.dark) : 0.5;
    v.glassDv.uAlpha += (0.12 + 0.36 * dk - v.glassDv.uAlpha) * (1 - Math.exp(-dt * 2));
    v.glassDv.uMist += (0.12 * dev.look.hazeK - v.glassDv.uMist) * (1 - Math.exp(-dt));
    // the lids drawn across, or folded upright beside the spines
    if (Math.abs(s.cov - v.lastCov) > 0.0005) {
      v.lastCov = s.cov;
      const k = s.cov * s.cov * (3 - 2 * s.cov);
      v.sc.x = 0.03 + 0.97 * k; v.sc.y = 0.4 + 0.6 * k; v.sc.z = 0.8 + 0.2 * k;
      v.a.x = LID_X; v.a.y = OVAL.y; v.a.z = OVAL.z - 0.06 + 0.13 * k;
      v.M[B_LID].compose(v.a, v.q0, v.sc); v.a.x = -LID_X; v.M[B_LID + 1].compose(v.a, v.q1, v.sc);
    }
    s.shut = cov;
    mirror(D, v, m, f); veilFrame(D, dev, v, m, up); cuffFrame(D, dev, v, m);
  },
};
export default KIND;

// ---- its voice: a thin high shimmer while the veil reads, and the drum's ticking, a tick for each ridge that passes
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), a = c.createOscillator(), b = c.createOscillator(), bp = c.createBiquadFilter();
    gain.gain.value = 0; a.type = b.type = 'sine'; a.frequency.value = 2093 + dev.seed % 40; b.frequency.value = a.frequency.value * 1.004;
    bp.type = 'bandpass'; bp.frequency.value = 2100; bp.Q.value = 3;
    a.connect(bp); b.connect(bp); bp.connect(gain); gain.connect(au.master); a.start(); b.start();
    dev.snd = { gain, nodes: [a, b, bp, gain] };
  }
  const near = v && v.s ? 1 - v.s.lift : 0;
  dev.snd.gain.gain.setTargetAtTime(0.006 * k * near, c.currentTime, 0.4);
  if (v && v.s && v.s.spin > 0.02) {
    const n = Math.floor(v.s.turn / TAU * 24), e = au.vol.effects, t = dev.cfg && Number.isFinite(dev.cfg.tick) ? dev.cfg.tick : 0.5;
    if (n !== v.heard) { v.heard = n; if (e > 0.01 && t > 0.01) au._burst(2600, 0.018, 0.07 * t * k / e, 11); }
  }
}

// kind_carousel.js - the Grading Carousel (CLIENT 6.1, errata D3): a black disc of chitin scales grown round one root, a mast
// of vertebrae through its middle that never turns, and from the mast's crown six folded forelegs of long bone, each ending
// in one instrument: the hive's six questions. Six ribbed plates stand on the disc like the petals of a dry seed head, a
// woman's back to each; she looks outward, at the gates.
//
// WHAT EACH PART SHOWS: the disc - st.k, a swing of sixty degrees and a hard stop (slow and even when st.tq is under 0.3: a
// Keeper leans on the capstan bar); an arm unfolded over a plate - its bit of st.act; five threads of red at the lancet cup
// - her drops, a finger each; the lantern pane beside her - st.pane: ribs, vessels, lungs and a heart, never her outline;
// the bell's clapper bound - st.mute; the pawl down and a ring of amber round the ratchet - st.lock; the pawl flung up over an
// ember, the arms stuck half out - st.jam; bracelets hanging open - st.cuf; a light on one - st.ban; the bands on the horn at
// the bed's edge - st.mag, one for one; the treadle under her soles - the weigher, and her release; the seam under the rim and
// the beads - the deck's power. Nothing here touches her but a bracelet over each sleeve and the pads at her back.
import * as THREE from 'three';
import { rawCol, setHex, mergeX, sweep, latheX, pathArc, around, rootFlare, boneKnot, ribBand, longBone, spineColumn, carapace, conduit, horn, webbing } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan, metres: x right, y up from the anchor cell's floor, z back; the wheel turns about the anchor's middle
const N = 6, STEP = TAU / N, R = 2.6, TOP = 0.32;          // six plates, their middles' radius, the sole's height (the server's body_at)
const DISC = 3.04, TEETH = 36, HUB = 0.77;                  // the disc's rim; the ratchet's teeth and their radius
const MAST = [[0, 0.1, 0], [0.05, 1.2, 0.06], [0.02, 2.5, 0.17], [-0.05, 3.7, 0.12], [0, 4.55, 0]];
const SH_R = 0.3, SH_Y = 4.55, L1 = 1.9, L2 = 2.15;         // an arm's shoulder on the crown, its two bones
// the six stations' instruments. work: where the arm's tip stands, in the frame of the woman there (x to her right, y up from
// her soles, z behind her); every bone of it stays a quarter of a metre from her face. rest: folded, above and within the ring
const WEIGH = 0, LANCET = 1, HORN = 2, BELL = 3, PANE = 4, BAND = 5;
const WORK = [[0, 2.62, 0.34], [0.86, 1.3, 0.12], [0.62, 1.98, -0.62], [0, 2.52, 0.82], [-1.0, 1.95, -0.2], [0.88, 1.24, 0.02]];
const REST = [[0, 2.66, 1.2], [0.1, 2.58, 1.28], [-0.08, 2.72, 1.16], [0.04, 2.6, 1.22], [0.06, 2.78, 1.12], [-0.1, 2.62, 1.26]];
// the way there, in three legs: up and over at HIGH (what hangs from the arm clears a head at 1.92 m), down at VIA, clear of
// her outside, and only then in to her; the same way back. (the weigher and the bell stay above and behind: no way round)
const HIGH = [2.66, 3.0, 2.82, 2.64, 3.0, 2.72], VIA = [[0, 0.34], [1.2, 0.12], [0.62, -1.02], [0, 0.82], [-1.26, -0.24], [1.2, 0.02]];
// where an instrument stands from her right wrist: the cup under her fingertips, the clamp round the sleeve. WRIST: a woman of
// 1.67 m, for whom WORK is written
const AT_CUP = [0.56, 0.64, 0.2], AT_BAND = [0.52, 0.47, 0.08], WRIST = 0.76;
const GOES = [LANCET, BAND, HORN], REACH = new Float32Array([...AT_CUP, 0.3, ...AT_BAND, 0.28, 0, 0, 0, 0]);      // (the last of each: how far outside it comes down)
const PAWL = 18, WRAP = 19, BULB = 20;
const PANE_AT = [0.2, -0.52, -0.2], PANE_YAW = -0.95, PW = 0.27, PH = 0.37;      // the pane's middle from its arm's tip, its turn, its half sizes

// a point of the frame of station angle a: her x, y, z -> the device's
const st2dev = (a, p, out) => {
  const c = Math.cos(a), s = Math.sin(a), r = R - p[2];
  return out.set(c * r - s * p[0], TOP + p[1], s * r + c * p[0]);
};
// the matrix that lays a shape made in her frame (she faces -z) at plate angle a, r metres out
const plateM = (a, r = R, y = TOP) => new THREE.Matrix4().makeRotationY(Math.atan2(-Math.cos(a), -Math.sin(a))).setPosition(Math.cos(a) * r, y, Math.sin(a) * r);

// a scute: a pointed shell plate with a keel, its root under its neighbour's tip and its own tip lifted off what it lies on.
// It lies round the hub's axis at angle a: at(t) its middle's [r, y] from root to tip, w its broadest half-width
const SCU = [-1, -0.45, 0, 0.45, 1], SCT = [0, 0.32, 0.7, 1];
function scute(a, at, w, keel) {
  const P = [], U = [], I = [];
  SCT.forEach((t, j) => {
    const [r, y] = at(t), [r1, y1] = at(t + 0.01), l = Math.hypot(r1 - r, y1 - y) || 1, nr = -(y1 - y) / l, ny = (r1 - r) / l, s = ny < 0 || (Math.abs(ny) < 1e-6 && nr < 0) ? -1 : 1;
    const half = j === 3 ? 0.004 : w * [0.8, 1, 0.66][j];
    for (const u of SCU) { const h = s * (keel * (1 - Math.abs(u)) - 0.012 * Math.abs(u)), rr = r + nr * h, b = a + u * half / r; P.push(Math.cos(b) * rr, y + ny * h, Math.sin(b) * rr); U.push(u * half, t * 0.5); }
  });
  for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { const v = j * 5 + i; I.push(v, v + 1, v + 5); if (j < 2) I.push(v + 1, v + 6, v + 5); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setIndex(I); g.computeVertexNormals();
  const n = g.attributes.normal, r0 = at(0), r1 = at(1), up = r1[0] - r0[0] > Math.abs(r1[1] - r0[1]) ? 1 : 0;      // (normals out: up on a flat bed, outward on a wall)
  let d = 0; for (let i = 0; i < n.count; i++) d += up ? n.getY(i) : n.getX(i) * Math.cos(a) + n.getZ(i) * Math.sin(a);
  if (d < 0) { for (let i = 0; i < n.array.length; i++) n.array[i] = -n.array[i]; for (let i = 0; i < I.length; i += 3) { const k = I[i]; I[i] = I[i + 1]; I[i + 1] = k; } g.setIndex(I); }
  return g;
}

// one plate in her frame: a dark leaf of shell behind her, widest at the hips, drawing in to a tip over her shoulders; ribs
// round its back that hold its edges; a spine up it; two ringed pads that reach her back either side of a hollow for her
// hair; a bracket out to each wrist
const LEAF = [[0, 0.62], [0.2, 0.84], [0.6, 1], [0.95, 0.9], [1.2, 0.66], [1.5, 0.2], [1.6, 0.04]];
const leafAt = (y) => { let i = 1; while (i < LEAF.length - 1 && y > LEAF[i][0]) i++; const a = LEAF[i - 1], b = LEAF[i], t = Math.max(0, Math.min(1, (y - a[0]) / (b[0] - a[0]))); return a[1] + (b[1] - a[1]) * t; };
const HALF = 1.02, PAD = 0.335, PADS = (a) => [Math.cos(a), 0.92 * Math.sin(a)];
function leaf(g) {
  const P = g.attributes.position, M = g.attributes.normal;
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), z = P.getZ(i), t = Math.atan2(x, z), d = t * leafAt(P.getY(i)) - t, c = Math.cos(d), n = Math.sin(d), nx = M.getX(i), nz = M.getZ(i);
    P.setX(i, x * c + z * n); P.setZ(i, z * c - x * n); M.setX(i, nx * c + nz * n); M.setZ(i, nz * c - nx * n);
  }
  return g;
}
function plate(q, k, bone, chitin) {
  const far = q < 0.7, M = plateM(k * STEP), put = (list, g) => list.push(g.applyMatrix4(M)), qq = far ? q : 0.75;
  const tall = [0, 0.04, -0.03, 0.06, 0, -0.05][k];                    // (no two grew to one height)
  put(chitin, leaf(latheX([[0.42, 0.02], [0.5, 0.12], [0.53, 0.4], [0.5, 0.75], [0.47, 1.05], [0.52, 1.3], [0.64, 1.52 + tall]], { q: 1, seg: far ? 6 : 10, arc: HALF * 2, a0: -HALF })));
  const rib = (y, r, w) => { for (const s of [-1, 1]) {
    const e = HALF * leafAt(y), at = (t, dr, dy) => [s * Math.sin(t * e) * (r + dr), y + dy, Math.cos(t * e) * (r + dr)];
    put(bone, ribBand([at(0, 0.05, -0.06), at(0.4, 0.045, 0.01), at(0.78, 0.03, 0.06), at(1.05, -0.005, 0.05)], w, { q: qq, segs: 7, radial: 6, tip: 0.28, keelSide: s, up: [0, 1, 0], aK: k }));
  } };
  for (const [y, r, w] of far ? [[0.5, 0.53, 0.05], [1.06, 0.49, 0.05]] : [[0.44, 0.54, 0.046], [0.8, 0.51, 0.05], [1.2, 0.51, 0.04]]) rib(y, r, w);
  put(bone, sweep([[0, -0.02, 0.49], [0, 0.4, 0.58], [0, 0.95, 0.52], [0, 1.36, 0.6], [0, 1.68 + tall, 0.82]], (t) => 0.06 - 0.045 * t * t, { q: 1, radial: far ? 4 : 6, segs: far ? 3 : 7, knot: far ? 0 : 0.17, cap: true }));
  if (!far) for (const s of [-1, 1]) put(bone, ribBand([[s * 0.5, 0.82, 0.3], [s * 0.6, 0.84, 0.17], [s * 0.605, 0.81, 0.03], [s * 0.545, 0.79, -0.05]], 0.024, { q: 0.7, segs: 10, radial: 6, tip: 0.6, keelSide: s, up: [0, 1, 0] }));
  if (!far) for (const s of [-1, 1]) put(chitin, sweep([[s * 0.13, 0.72, 0.42], [s * 0.135, 0.85, PAD], [s * 0.14, 0.98, PAD + 0.04], [s * 0.155, 1.12, 0.475]], (t) => (0.115 - 0.035 * Math.abs(2 * t - 1)) * (1 + 0.1 * Math.cos(Math.PI * 8 * t)), { q: 1, radial: 5, nseg: 8, up: [1, 0, 0], profile: PADS }));
  // the rail between her and the next: a low bow of bone from this plate's edge to that one's, on a foot of its own
  put(bone, sweep([[0.42, 0.74, 0.32], [0.66, 0.68, 0.42], [0.95, 0.63, 0.42], [1.21, 0.615, 0.51], [1.413, 0.63, 0.687], [1.558, 0.68, 0.938], [1.765, 0.74, 1.096]], (t) => 0.026 + 0.012 * Math.abs(2 * t - 1), { q: 1, radial: far ? 3 : 4, nseg: far ? 5 : 9 }));
  if (!far) put(bone, sweep([[1.21, 0.62, 0.51], [1.25, 0.3, 0.46], [1.22, -0.03, 0.5]], (t) => 0.02 + 0.03 * t * t, { q: 1, radial: 4, nseg: 3 }));
  // where she stands: a low ridged lip round the treadle
  put(bone, sweep(pathArc([0, 0.006, 0], 0.37, 0, TAU, 16), 0.02, { q: 1, closed: true, radial: 3, nseg: far ? 9 : 14 }));
}

// ---- the arms and what they carry: rigid pieces in one draw (SKIN: aK is the piece), so their attributes must be kept -
// made once for all carousels, under names of ours in D.S.g (the manager disposes them)
const key = (g, k) => { const a = g.attributes.aK.array; for (let i = 0; i < a.length; i++) a[i] = k; return g; };
function armBones(q) {
  const far = q < 0.7, qb = far ? 0.45 : 0.75, B = [], C = [];
  const bone = (k, g) => { if (g) B.push(key(g, k)); }, chit = (k, g) => { if (far) B.push(key(g, k)); else C.push(key(g, k)); };
  const rod = (pts, r0, r1, seg = 8) => sweep(pts, (t) => r0 + (r1 - r0) * t, { q: far ? 0.6 : 1, radial: 5, segs: seg, cap: !far });
  for (let i = 0; i < N; i++) {
    const thin = i === 3 ? 0.88 : 1;                          // (the fourth grew thinner)
    // the upper bone, a dark sheath of bands over its root half; a knot for an elbow
    bone(i, longBone([0, -0.1, 0], [0, L1, 0], { q: qb, r: 0.06 * thin, ends: 1.55, seed: 11 + i, bow: 0.02, segs: 3, radial: 8 }));
    if (!far) {
      chit(i, carapace([[0, 0.04, 0], [0, 0.5, 0.01], [0, 1.2, 0]], (t) => (0.175 - 0.105 * t) * thin, { q: 0.45, n: 4, keel: 0.7, flare: 0.26, overlap: 0.5 }));
      for (const s of [-1, 1]) chit(i, sweep([[s * 0.05, 0.9, -0.03], [s * 0.085, 1.3, -0.05], [s * 0.075, 1.62, -0.04], [s * 0.05, L1 - 0.04, 0]], (t) => 0.024 - 0.034 * t * (1 - t), { q: 1, radial: 4, nseg: 4 }));
    }
    bone(i, boneKnot([0, L1, 0], 0.1 * thin, { q: 0.45, seed: 30 + i }));
    // the lower: slimmer, a dark blade along its outer side, three spurs (all on the side away from the plates)
    bone(6 + i, longBone([0, 0, 0], [0, L2, 0], { q: qb, r: 0.042 * thin, ends: 1.5, seed: 21 + i, bow: 0.015, segs: 3, radial: 7 }));
    chit(6 + i, ribBand([[0, 0.12, -0.02], [0, 0.55, -0.1], [0, 1.2, -0.08], [0, 1.75, -0.03]], 0.06, { q: far ? q : 0.75, segs: 8, radial: 6, tip: 0.2, up: [1, 0, 0] }));
    if (!far) {
      for (let j = 0; j < 3; j++) bone(6 + i, sweep([[0, 0.4 + j * 0.32, -0.1], [0, 0.34 + j * 0.32, -0.19], [0, 0.24 + j * 0.32, -0.23 + j * 0.02]], (t) => 0.018 * (1 - 0.95 * t), { q: 1, radial: 4, nseg: 2 }));
      for (const s of [-1, 1]) chit(6 + i, sweep([[s * 0.06, 0.02, 0.02], [s * 0.05, 0.4, 0.035], [s * 0.03, 0.95, 0.03], [s * 0.02, 1.5, 0.01]], (t) => 0.024 - 0.016 * t, { q: 1, radial: 4, nseg: 4 }));
    }
    bone(12 + i, boneKnot([0, 0, 0], 0.062, { q: 0.4, seed: 40 + i }));
  }
  // one arm was broken once, and mended with a splint of three dark withies
  if (!far) for (let j = 0; j < 3; j++) { const a = j * 2.1, x = Math.cos(a) * 0.06, z = Math.sin(a) * 0.06; chit(6 + HORN, rod([[x, 0.75, z], [x * 1.3, 1.02, z * 1.3], [x, 1.3, z]], 0.014, 0.014, 8)); }
  // --- 0: the weigher: an arc like an open pair of calipers over her crown, and the dark dish the plate is read in
  const T = (i) => 12 + i;
  for (const s of [-1, 1]) bone(T(WEIGH), ribBand([[0, -0.02, 0], [s * 0.3, -0.03, -0.06], [s * 0.47, -0.24, -0.18], [s * 0.5, -0.5, -0.26]], 0.03, { q: far ? q : 0.75, segs: 14, radial: 6, tip: 0.15, keelSide: s, up: [0, 0, 1] }));
  chit(T(WEIGH), latheX([[0, -0.1], [0.12, -0.1], [0.17, -0.14], [0.15, -0.17], [0.05, -0.155], [0, -0.155]], { q, seg: 16 }).translate(0, 0, -0.12));
  // --- 1: the lancet cup: a stem down and in to a shallow tray under her right hand's fingertips, a rack for five threads
  bone(T(LANCET), rod([[0, 0, 0], [0.02, -0.4, -0.05], [-0.08, -0.7, -0.14], [-0.37, -0.815, -0.2]], 0.03, 0.02, 12));
  chit(T(LANCET), latheX([[0, -0.012], [0.056, -0.01], [0.078, 0.014], [0.088, 0.016], [0.064, -0.028], [0, -0.034]], { q, seg: 16 }).translate(-0.46, -0.8, -0.2));
  if (!far) { bone(T(LANCET), rod([[0.0, -0.18, -0.02], [-0.03, -0.18, -0.14], [-0.04, -0.18, -0.34]], 0.014, 0.01, 12)); bone(T(LANCET), rod([[-0.02, -0.62, -0.1], [-0.05, -0.62, -0.2], [-0.05, -0.62, -0.36]], 0.012, 0.009, 12)); }
  // --- 2: the breath horn, its bell a hand and a half before her mouth, never on it; the grip bulb is a piece of its own: it goes to her hand
  bone(T(HORN), rod([[0, 0, 0], [0.0, -0.26, -0.12], [-0.22, -0.48, -0.26], [-0.5, -0.52, -0.22]], 0.032, 0.022, 10));
  chit(T(HORN), horn([[-0.62, -0.5, -0.34], [-0.63, -0.53, -0.2], [-0.62, -0.55, -0.06], [-0.62, -0.56, 0.04]], { r0: 0.022, r1: 0.1, q: far ? 0.4 : 0.6, radial: 14 }));
  if (!far) {
    bone(T(HORN), sweep(pathArc([-0.62, -0.53, -0.2], 0.042, 0, TAU, 12, 'z'), 0.011, { closed: true, radial: 4, nseg: 10 }));
    chit(BULB, latheX([[0, 0.075], [0.014, 0.07], [0.022, 0.052], [0.036, 0.034], [0.031, 0.022], [0.043, 0.006], [0.036, -0.008], [0.04, -0.022], [0.022, -0.042], [0, -0.048]], { q: 1, seg: 9 }));
  }
  // --- 3: the startle bell, a hand's length and more behind the plate: a pendulum under the arm's tip
  bone(T(BELL), rod([[0, 0, 0], [0, -0.22, 0], [0, -0.42, 0]], 0.02, 0.014, 8));
  chit(T(BELL), latheX([[0.015, -0.36], [0.05, -0.39], [0.062, -0.44], [0.046, -0.46], [0.086, -0.5], [0.094, -0.55], [0.074, -0.57], [0.12, -0.62], [0.135, -0.69], [0.1, -0.67]], { q: far ? 0.5 : 0.8, seg: 11 }));
  if (!far) for (let j = 0; j < 4; j++) { const a = j * TAU / 4 + 0.4, at = (r, y) => [Math.cos(a) * r, y, Math.sin(a) * r]; bone(T(BELL), rod([at(0.02, -0.32), at(0.085, -0.42), at(0.115, -0.55), at(0.15, -0.72)], 0.012, 0.005, 8)); }
  if (!far) bone(T(BELL), rod([[0, -0.44, 0], [0, -0.6, 0], [0, -0.74, 0]], 0.012, 0.03, 10));
  if (!far) chit(WRAP, sweep([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map((j) => [Math.cos(j * 1.57) * (0.05 + j * 0.0015), -0.66 - j * 0.008, Math.sin(j * 1.57) * (0.05 + j * 0.0015)]), 0.016, { radial: 4, nseg: 13, cap: true }));
  // --- 4: the pane's frame: four thin bones about a dark lantern of glass, at her left, clear of her
  const Y = new THREE.Matrix4().makeRotationY(PANE_YAW).setPosition(...PANE_AT), w = PW + 0.02, h = PH + 0.02;
  const corner = [[-w, h, 0], [w * 0.96, h * 1.04, 0], [w, -h, 0], [-w * 1.03, -h * 0.97, 0]];
  for (let j = 0; j < 4; j++) bone(T(PANE), sweep([corner[j], [(corner[j][0] + corner[(j + 1) % 4][0]) / 2 * 1.03, (corner[j][1] + corner[(j + 1) % 4][1]) / 2, 0], corner[(j + 1) % 4]], (t) => 0.011 + 0.017 * Math.pow(Math.abs(2 * t - 1), 6), { q: 1, radial: 5, nseg: 6, cap: true }).applyMatrix4(Y));
  bone(T(PANE), rod([[0, 0, 0], [0.12, -0.02, -0.06], [PANE_AT[0], PANE_AT[1] + h + 0.01, PANE_AT[2]]], 0.026, 0.016, 10));
  // --- 5: the bander: an open clamp that comes to her right sleeve, its stack of bracelets on the stem
  bone(T(BAND), rod([[0, 0, 0], [0.03, -0.3, -0.03], [-0.12, -0.46, -0.06], [-0.34, -0.47, -0.08]], 0.03, 0.018, 12));
  for (const s of [-1, 1]) bone(T(BAND), ribBand([0.1, 0.75, 1.4, 2.0].map((a) => [-0.52 + Math.cos(a) * 0.155, -0.47, -0.08 + s * Math.sin(a) * 0.155]), 0.02, { q: far ? q : 0.75, segs: 24, radial: 6, tip: 0.35, up: [0, 1, 0], keelSide: s }));
  if (!far) for (let j = 0; j < 4; j++) chit(T(BAND), sweep(pathArc([0.012 + j * 0.002, -0.1 - j * 0.042, -0.012 - j * 0.002], 0.056, 0, TAU, 12), 0.014, { closed: true, radial: 4, nseg: 10 }));
  // --- the pawl, hung from the mast over the teeth: a hooked claw
  bone(PAWL, ribBand([[-0.34, 0.2, 0.02], [-0.16, 0.24, 0], [0.0, 0.14, 0], [0.03, 0, 0]], 0.036, { q: far ? q : 0.8, segs: 16, radial: 7, tip: 0.3, up: [0, 0, 1] }));
  return { bone: mergeX(B), chitin: C.length ? mergeX(C) : null };
}
// what the pane shows, lines of light: a back's row of bones, ribs, collar and arm bones, the two trees of the lungs, the
// great vessels. No surface, no outline, no head: a chart of works, not of her
function chart() {
  const out = [], ln = (p, r = 0.0024) => out.push(sweep(p, r, { radial: 3, nseg: p.length > 3 ? 4 : 2 }));
  for (let i = 0; i < 11; i++) { const y = 0.27 - i * 0.052; ln([[-0.014, y, 0], [0, y + 0.008, 0], [0.014, y, 0]], 0.0052); }
  for (const s of [-1, 1]) {
    for (let i = 0; i < 7; i++) { const y = 0.22 - i * 0.046, w = 0.085 + 0.05 * Math.sin((i + 1) / 8 * Math.PI); ln([[s * 0.018, y, 0], [s * w * 0.75, y + 0.014, 0], [s * w, y - 0.03, 0], [s * w * 0.55, y - 0.062, 0]]); }
    ln([[s * 0.02, 0.262, 0], [s * 0.09, 0.282, 0], [s * 0.165, 0.262, 0]], 0.0042);
    ln([[s * 0.172, 0.25, 0], [s * 0.188, 0.1, 0], [s * 0.198, -0.03, 0]], 0.0052);
    ln([[s * 0.2, -0.045, 0], [s * 0.21, -0.16, 0], [s * 0.216, -0.28, 0]], 0.0038);
    ln([[0, 0.2, 0.004], [s * 0.04, 0.13, 0.004], [s * 0.085, 0.09, 0.004]], 0.0032);                     // (the lungs' branching)
    for (const [x, y] of [[0.06, 0.18], [0.1, 0.13], [0.1, 0.05], [0.065, 0.01]]) ln([[s * 0.04, 0.13, 0.004], [s * (x + 0.04) * 0.6, (y + 0.13) / 2, 0.004], [s * x, y, 0.004]], 0.0018);
  }
  ln([[0.012, 0.08, 0.006], [0.03, 0.17, 0.006], [0.008, 0.2, 0.006], [-0.012, 0.12, 0.006], [-0.01, -0.12, 0.006], [0.0, -0.3, 0.006]], 0.0042);
  for (let i = 0; i < 6; i++) ln([[-0.26, 0.33 - i * 0.012, 0], [-0.2 - 0.02 * (i % 3), 0.33 - i * 0.012, 0]], 0.002);        // (the hive's own small marks at the pane's edge)
  return mergeX(out).applyMatrix4(new THREE.Matrix4().makeRotationY(PANE_YAW).setPosition(...PANE_AT));
}
// the five threads: glass-thin columns from the cup up to the rack, each filling to its own height (aT)
function threads() {
  const out = [];
  for (let i = 0; i < 5; i++) { const z = -0.14 - i * 0.03; out.push(sweep([[-0.43 + i * 0.012, -0.79, z], [-0.17, -0.69, z], [-0.06, -0.56, z], [-0.045, -0.3, z], [-0.04, -0.14, z]], 0.0085, { radial: 4, nseg: 8, aR: true, aK: i, cap: true })); }
  return mergeX(out);
}
function shapes(g) {
  if (g.carArm) return;
  const a = armBones(1), f = armBones(0.45);
  g.carArm = a.bone; g.carArmC = a.chitin; g.carArmFar = f.bone;
  g.carChart = chart(); g.carBlood = threads();
  g.carPane = new THREE.PlaneGeometry(PW * 2, PH * 2, 1, 1).applyMatrix4(new THREE.Matrix4().makeRotationY(PANE_YAW).setPosition(...PANE_AT));
  g.carBead = new THREE.SphereGeometry(1, 5, 3);
  g.carTread = latheX([[0, -0.002], [0.24, -0.004], [0.285, 0.006], [0.32, -0.05]], { q: 1, seg: 12 });
}

// a piece's matrix: from a to b along +y, its -z (the blades' side) turned away from `out`. Only fields read and written.
const _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3();
function lay(M, a, b, out) {
  _y.subVectors(b, a).normalize();
  _x.crossVectors(out, _y).normalize(); _z.crossVectors(_x, _y);
  M.makeBasis(_x, _y, _z);
  M.elements[12] = a.x; M.elements[13] = a.y; M.elements[14] = a.z;
}
// a turn about z by s.tilt, written into M's numbers
function tilt(M, s) { const e = M.elements, c = Math.cos(s.tilt), n = Math.sin(s.tilt); e[0] = c; e[1] = n; e[4] = -n; e[5] = c; }
const AMBER = rawCol(1.0, 0.5, 0.08), EMBER = rawCol(1.0, 0.16, 0.04), PALE = rawCol(0.95, 0.86, 0.68);
// the lights, one draw: 0-5 an instrument each, 6-11 the plates' at the rim, 12 the dish, 13 the heart, 14-15 the pawl and the tooth
// under it, 16-21 the elbows, 22-26 inside the mast, 27-32 a bracelet's own, 33-44 the ring round the ratchet
const LB = 16, LM = 22, LC = 27, LR = 33, NBEAD = 45, CORDS = 13, MAG = 12;
const STACK = [-0.4, 0.2, -3.96];                                          // the bander's stack: a horn out of the bed's near edge
const ss = (a, b, u) => { const t = u <= a ? 0 : u >= b ? 1 : (u - a) / (b - a); return t * t * (3 - 2 * t); };
const BEAD0 = new THREE.Vector3(0.045, 0, 0.045), DISH = new THREE.Vector3(0, -0.158, -0.12), HEART = new THREE.Vector3(PANE_AT[0] + 0.012, PANE_AT[1] + 0.09, PANE_AT[2]);

// ================================================================================================= the frame, in its parts
// (each small enough for the engine to keep its numbers unboxed; what one leaves for the next is in v and v.s)

const reaching = (un) => { for (let i = 0; i < N; i++) if (un[i] > 0.03) return true; return false; };
// 1. the swing. A new k: the arms draw back first, then the disc goes round sixty degrees and stops hard - a creep, even
// and slow, when a Keeper turns it
function swing(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, k = ((st.k | 0) % 6 + 6) % 6;
  if (k !== v.k) {
    s.to += ((k - v.k + 6) % 6) * STEP; s.from = s.ang; s.u = 1e-9; s.wait = 0.95;
    s.dur = st.tq >= 0.3 ? 1.2 : 3.6; v.k = k; v.mark = 1;
  }
  let settle = 0;
  if (s.wait > 0) { s.wait -= dt; if (s.wait <= 0 && reaching(v.un)) s.wait = 0.01; }      // (never under an arm that is still out)
  else if (v.mark) {
    s.u += dt / s.dur;
    const u = s.u < 1 ? s.u : 1;
    s.ang = s.from + (s.to - s.from) * (s.dur > 2 ? u * u * (3 - 2 * u) : 1 - (1 - u) * (1 - u) * (1 - u));
    if (u >= 1) {                                              // (the stop: it rocks against the pawl, and is still)
      const t = (s.u - 1) * s.dur;
      if (v.stop === v.stopped) v.stop++;
      settle = 0.022 * Math.exp(-4 * t) * Math.sin(TAU * 1.6 * t);
      if (t > 1.6) { v.mark = 0; s.to %= TAU; s.ang = s.from = s.to; v.stopped = v.stop; }
    }
  }
  s.turn = v.base0 + s.ang + settle;
  v.wheel.rotation.y = v.wheelN.rotation.y = -s.turn;
  v.tooth = Math.floor(s.ang * TEETH / TAU);
  v.going = v.mark && s.u < 1 ? 1 : 0; v.moving = v.going && s.wait <= 0 ? 1 : 0;
}
// 2. the state, eased
function ease(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, jam = st.jam ? 1 : 0, lock = st.lock ? 1 : 0;
  // (no power, no motion and next to no light: every motor goes by v.run, every light by v.lit)
  const live = st.on === false || !(dev.pw > 0) ? 0 : dev.pw < 0.2 ? dev.pw * 5 : 1;
  v.run = live * dev.pwK; v.lit = (0.25 + 0.75 * live) * dev.glowK;
  s.jam += (jam - s.jam) * (1 - Math.exp(-dt * 6)); s.kick *= Math.exp(-dt * 4);
  s.sag += ((dev.pw > 0 && st.on === false ? 0 : 1 - v.run) - s.sag) * (1 - Math.exp(-dt * 0.8));      // (no power: they hang; switched off: folded tight)
  s.wrap += ((st.mute ? 1 : 0) - s.wrap) * (1 - Math.exp(-dt * 5));
  v.act = v.going || jam || live < 0.05 ? 0 : st.act | 0;
  s.fill += (v.act >> LANCET & 1) && v.un[LANCET] > 0.9 ? dt / 8 : -dt * 0.9;
  if (s.fill < 0.001) s.fill = 0.001; else if (s.fill > 0.92) s.fill = 0.92;
  s.ring += ((v.act >> BELL & 1 ? 0.42 : 0.03 * v.run) - s.ring) * (1 - Math.exp(-dt * 0.9));
  if (s.kick > 0.5 && v.run > 0.05 && s.ring < 0.62) s.ring = 0.62;
  s.bell = (s.bell + dt * TAU * 0.5 * v.run) % TAU;
  s.br = (s.br + dt * TAU * 0.12 * v.run) % (TAU * 100);
  s.warm += (lock - s.warm) * 0.08; s.hot += (jam - s.hot) * 0.08;
  // the pawl rides over the teeth as they pass, drops and holds; wedged, it stands up out of them
  const ride = v.moving ? Math.abs(Math.sin(s.ang * TEETH / 2)) * 0.25 : 0;
  s.pawl += ((lock ? -0.12 : 0.02) + ride + 0.8 * s.jam - s.pawl) * (1 - Math.exp(-dt * 30));
  pulseStep(dev, 0.3, f);
  const gd = v.gdv;
  if (gd) gd.uI += glowStep((0.42 + 0.3 * v.moving + 0.05 * Math.sin(dev.ph)) * (1 - 0.6 * s.jam) * v.lit - gd.uI);
  v.s.armK += ((typeof dev.cfg.arms === 'number' ? (dev.cfg.arms < 0 ? 0 : dev.cfg.arms > 1 ? 1 : dev.cfg.arms) : 0.6) / 0.6 - v.s.armK) * (1 - Math.exp(-dt * 3));      // (Looks: Arm glow)
  v.armDv.uGlowI += glowStep(dev.u.uGlowI * (0.25 + 0.75 * live) * v.s.armK - v.armDv.uGlowI);
  v.beadDv.uI += 0.25 * glowStep(0.2 + 0.8 * v.lit - v.beadDv.uI);      // (a bead's light is this times its own: the two steps together stay under the bound)
}
// the treadles: down two centimetres while the weigher asks, down for good when her bracelets are open and she may step off
function treadles(dev, v, f) {
  const A = v.tread.instanceMatrix.array, st = dev.st;
  let moved = 0;
  for (let i = 0; i < N; i++) {
    const w = (i + v.k) % 6 === WEIGH && !v.going && dev.slots[i] ? 0.022 * v.un[WEIGH] : 0, want = (st.cuf | 0) >> i & 1 ? 0.028 : w, d = want - v.dip[i];
    if (Math.abs(d) > 0.0002) { v.dip[i] += d * (1 - Math.exp(-f.dt * 5)); A[i * 16 + 13] = TOP - v.dip[i]; moved = 1; }
  }
  if (moved) v.tread.instanceMatrix.needsUpdate = true;
}
// 3. the arms: base, elbow and tip of each, then its pieces' matrices; the pawl; the bell's wrap; the bulb. A jam catches them
// half out, high over the plates
function limbs(D, dev, v, f) {
  const s = v.s, B = v.bones, dt = f.dt, slack = -0.38 * s.sag - 0.06 * s.kick, stuck = dev.st.jam && v.run > 0.05 ? 0.4 : 0;
  for (let i = 0; i < N; i++) {
    const goal = v.act >> i & 1 ? 1 : stuck;
    let u = v.un[i];
    if (u < goal) { u += dt / 2.2; if (u > goal) u = goal; } else if (u > goal) { u -= dt / 1.15; if (u < goal) u = goal; }
    u = u < 0.0001 ? 0.0001 : u > 0.9999 ? 0.9999 : u;
    v.un[i] = u;
    const over = ss(0.06, 0.46, u), up = ss(0, 0.24, u), down = ss(0.4, 0.8, u), into = ss(0.76, 1, u);
    const tip = v.tip[i], a = v.rest[i], w = v.via[i], b = v.work[i], br = Math.sin(v.s.br + i * 1.9);
    tip.x = a.x + (w.x - a.x) * over + (b.x - w.x) * into; tip.z = a.z + (w.z - a.z) * over + (b.z - w.z) * into;
    tip.y = a.y + (w.y - a.y) * up + (b.y - w.y) * down + (0.045 * br * v.run + slack) * (1 - up) + 0.006 * br * v.run;
    D._ik(v.sh[i], tip, L1, L2, v.pole[i], v.elb[i]);
    lay(B[i], v.sh[i], v.elb[i], v.out[i]); lay(B[6 + i], v.elb[i], tip, v.out[i]);
    const M = B[12 + i]; M.copy(v.level[i]);
    if (i === BELL) { s.tilt = s.ring * Math.sin(s.bell); tilt(v.tilt, s); M.multiply(v.tilt); }
    const E = M.elements; E[12] = tip.x; E[13] = tip.y; E[14] = tip.z;
  }
  s.tilt = s.pawl + 0.01 * s.jam * v.run * Math.sin(f.t * 29); tilt(v.tilt, s); B[PAWL].copy(v.pawlM).multiply(v.tilt);
  const z = v.scl; z.x = z.y = z.z = s.wrap < 0.002 ? 0.0001 : s.wrap; B[WRAP].copy(B[12 + BELL]).scale(z);
  bulb(v, f);
}
// the bulb: on its cord under the horn's arm; once the arm stands, in the palm of her right hand, breathing as she squeezes
function bulb(v, f) {
  const s = v.s, slot = (HORN - v.k + 6) % 6, h = v.wrist[slot], M = v.bones[BULB], t = v.tip[HORN], o = v.out[HORN], z = v.scl;
  const g = v.un[HORN] > 0.93 && v.seen[slot] && !v.going ? f.dt / 0.7 : -f.dt / 0.22;
  s.grip = s.grip + g < 0.001 ? 0.001 : s.grip + g > 1 ? 1 : s.grip + g;
  const e = s.grip * s.grip * (3 - 2 * s.grip), q = 1.25 + 0.16 * s.grip * v.run * Math.sin(v.s.br * 2.4), E = M.copy(v.level[HORN]).elements, d = v.wr[slot] + 0.046;
  E[12] = t.x + (h.x + o.x * d - t.x) * e; E[14] = t.z + (h.z + o.z * d - t.z) * e; E[13] = t.y - 0.56 + (h.y - 0.03 - t.y + 0.56) * e;
  z.x = z.z = q; z.y = 2.5 - q; M.scale(z);
}
// where the instruments that go to her hand must stand: worked out from her wrist, whatever her height
// (one flat loop over numbers kept in typed arrays, so that it makes none)
function reach(v) {
  if (v.going) return;
  for (let j = 0; j < 3; j++) {
    const i = GOES[j], slot = (i - v.k + 6) % 6, w = v.work[i], u = v.via[i], o = v.out[i], c = v.un[i] < 0.3 ? 0.995 : i === BAND ? 0.45 : 0.12, h = v.seen[slot] ? v.wrist[slot] : v.home[i];
    if (i === HORN) { w.y += (WORK[HORN][1] + TOP + (h.y - TOP - WRIST) * 1.6 - w.y) * c; continue; }
    const kx = REACH[j * 4], ky = REACH[j * 4 + 1], kz = REACH[j * 4 + 2], x = REACH[j * 4 + 3];
    w.x += (h.x - o.z * kx - o.x * kz - w.x) * c; w.y += (h.y + ky - w.y) * c; w.z += (h.z + o.x * kx - o.z * kz - w.z) * c;
    u.x += (w.x - o.z * x - u.x) * c; u.z += (w.z + o.x * x - u.z) * c;
  }
}
// 4. near: the threads fill, the pane's chart beats
function lights(dev, v, f) {
  const s = v.s, B = v.bones;
  v.cup.matrix.copy(B[12 + LANCET]); v.cup.matrixWorldNeedsUpdate = true;
  v.pane.matrix.copy(B[12 + PANE]); v.pane.matrixWorldNeedsUpdate = true;
  v.blood.uLevel = s.fill; v.blood.uI += glowStep(0.35 * v.lit - v.blood.uI);
  v.show = dev.st.pane && v.un[PANE] > 0.6 ? 1 : 0;
  s.heart = (s.heart + f.dt * TAU * 1.1 * v.run) % TAU;
  const b = Math.sin(s.heart); s.beat = b > 0 ? b * b * b : 0;
  v.chartDv.uI += glowStep(v.show * (0.85 + 0.1 * s.beat) * v.lit - v.chartDv.uI);
  v.glassDv.uAlpha = 0.42 + 0.2 * v.show;
  // (the hive's light colour, eased: a Looks change is no jump in the beads)
  // Looks: Lantern-pane colour (read again only when it changed: a hex is a string)
  if (dev.cfg.pane !== v.paneS) { v.paneS = dev.cfg.pane; setHex(v.paneTo, v.paneS, '#7fe0d0'); }
  const h = v.paneC, to = v.paneTo, T = v.glassDv.uTint; h.r += (to.r - h.r) * 0.06; h.g += (to.g - h.g) * 0.06; h.b += (to.b - h.b) * 0.06;
  T.r = 0.02 + 0.09 * h.r; T.g = 0.02 + 0.09 * h.g; T.b = 0.02 + 0.09 * h.b;
  const g = v.gc, c = dev.u.uGlowC; g.r += (c.r - g.r) * 0.06; g.g += (c.g - g.g) * 0.06; g.b += (c.b - g.b) * 0.06;
}
// 5. the beads: an instrument at work; a plate with somebody on it, at the rim before her feet; the dish; the heart; the pawl
function beads(D, dev, v, f) {
  const s = v.s, B = v.bones, p = v.p, z = v.scl, C = v.beads.instanceColor.array, A = v.beads.instanceMatrix.array, bk = v.beadK, g = v.gc;
  for (let i = 0; i < NBEAD; i++) {
    let want = 0, kind = 0;                                    // kind: 0 the hive's colour, 1 the heart's, 2 amber to ember, 3 pale
    if (i >= LR) { want = 0.95 * s.warm * (1 - s.hot); if (want < 0.004 && bk[i] < 0.004) break; kind = 2; }   // (they stand still, placed in build; dark, they cost nothing)
    else if (i >= LM && i < LC) { if (v.odd) continue; want = 0.62 + 0.1 * Math.sin(dev.ph + i * 1.3); kind = 3; }
    else {
      z.x = z.y = z.z = 0.014;
      if (i < N) { p.copy(BEAD0).applyMatrix4(B[12 + i]); want = (0.15 + 0.9 * v.un[i]) * v.s.armK; }
      else if (i < 12) {
        const a = s.turn + (i - 6) * STEP; p.x = Math.cos(a) * 2.985; p.y = 0.315; p.z = Math.sin(a) * 2.985;
        z.y = 0.007; z.x = z.z = 0.026; want = dev.slots[i - 6] || (dev.occ && dev.occ[i - 6]) ? 0.9 : 0.12;
      } else if (i === 12) { p.copy(DISH).applyMatrix4(B[12 + WEIGH]); z.x = z.z = 0.105; z.y = 0.006; want = 0.75 * v.un[WEIGH] * v.s.armK; }
      else if (i === 13) { p.copy(HEART).applyMatrix4(B[12 + PANE]); z.x = z.z = 0.019 + 0.006 * s.beat; z.y = z.x * 1.25; want = v.show * (0.7 + 0.3 * s.beat); kind = 1; }
      else if (i < LB) { p.copy(v.pawlAt); kind = 2; if (i === 14) { p.y += 0.13; z.x = z.y = z.z = 0.02; } else { p.y -= 0.02; z.x = z.z = 0.03 + 0.03 * s.hot; z.y = 0.02 + 0.02 * s.hot; } want = 0.1 + 0.8 * s.warm; if (s.hot > want) want = s.hot; }
      else if (i < LM) { p.copy(v.elb[i - LB]); p.x += v.out[i - LB].x * 0.1; p.z += v.out[i - LB].z * 0.1; p.y -= 0.05; z.x = z.y = z.z = 0.04; want = 0.55 * v.s.armK; kind = 3; }
      else { const j = i - LC; if (bk[i] < 0.004 && !((dev.st.ban | 0) >> j & 1)) continue; p.copy(v.bandAt[j]); z.x = z.y = z.z = 0.013; want = (dev.st.ban | 0) >> j & 1 && v.seen[j] && v.shut[j] > 0.6 ? 0.95 : 0; }
      const m = i * 16;
      A[m] = z.x; A[m + 5] = z.y; A[m + 10] = z.z; A[m + 12] = p.x; A[m + 13] = p.y; A[m + 14] = p.z; A[m + 15] = 1;
    }
    bk[i] += 0.75 * glowStep(want * v.lit - bk[i]);
    const c = i * 3, b = bk[i];
    if (kind === 0) { C[c] = g.r * b; C[c + 1] = g.g * b; C[c + 2] = g.b * b; }
    else if (kind === 1) { C[c] = b; C[c + 1] = 0.13 * b; C[c + 2] = 0.08 * b; }
    else if (kind === 3) { C[c] = PALE.r * b; C[c + 1] = PALE.g * b; C[c + 2] = PALE.b * b; }
    else {
      const w = s.warm * (1 - s.hot), h = s.hot, o = i < LB ? 1 - w - h : 0;
      C[c] = (g.r * o + AMBER.r * (o ? w : 1 - h) + EMBER.r * h) * b; C[c + 1] = (g.g * o + AMBER.g * (o ? w : 1 - h) + EMBER.g * h) * b; C[c + 2] = (g.b * o + AMBER.b * (o ? w : 1 - h) + EMBER.b * h) * b;
    }
  }
  v.beads.instanceMatrix.needsUpdate = true; v.beads.instanceColor.needsUpdate = true;
}
// 6. the bracelets: round her sleeves where her model is here; let go (st.cuf), or with nobody there, they hang open from their
// brackets. Her right wrist is kept for what reaches for it. (who stands at plate i is dev.slots[i]: f.occ only lists who is
// here, in no order.) Then the stack on its horn: one ring a band the hive has ready
function bracelets(D, dev, v, f) {
  const p = v.p, q = v.q, z = v.scl, M = v.m;
  for (let i = 0; i < N; i++) {
    const m = D._model(dev.slots[i]), held = (dev.slots[i] || (dev.occ && dev.occ[i])) && !((dev.st.cuf | 0) >> i & 1) ? 1 : 0;
    v.shut[i] += (held - v.shut[i]) * 0.08;
    const at = m ? D._cuffPoints(m, v.pts6[i]) : null, pts = v.shut[i] > 0.5 ? at : null, a = v.s.turn + i * STEP, c = Math.cos(a), n = Math.sin(a), op = 1 - v.shut[i];
    v.seen[i] = at ? 1 : 0;
    if (at) {
      const h = D._toLocal(dev, at[1].pos, v.wrist[i]), b = v.bandAt[i]; v.wr[i] = at[1].r;
      const d = at[1].r * 1.2 + 0.012; b.x = h.x + c * d; b.y = h.y; b.z = h.z + n * d;
    }
    z.y = 0.05;
    for (let j = 0; j < 2; j++) {
      if (pts) { p.copy(pts[j].pos); q.copy(pts[j].quat); z.x = z.z = pts[j].r * 1.2 + 0.006; }
      else {
        const x = j ? 0.338 + 0.09 * op : -0.338 - 0.09 * op, rr = R + 0.035, h = j ? 0.28 * op : -0.28 * op;
        p.x = c * rr - n * x; p.y = TOP + 0.79; p.z = n * rr + c * x;
        D._toWorld(dev, p);
        q.identity(); q.x = c * Math.sin(h); q.z = n * Math.sin(h); q.w = Math.cos(h); z.x = z.z = 0.066;
      }
      M.compose(p, q, z); v.cuffs.setMatrixAt(2 * i + j, M);
    }
  }
  if (v.magAt !== dev.st.mag || v.setting) stack(D, dev, v);
  v.cuffs.instanceMatrix.needsUpdate = true;
}
function stack(D, dev, v) {
  const n = dev.st.mag | 0, p = v.p, q = v.q, z = v.scl;
  v.magAt = dev.st.mag; v.setting = 0;
  for (let j = 0; j < MAG; j++) {
    const to = j < n ? 1 : 0;
    let k = v.set[j] + (to - v.set[j]) * 0.07;
    if (Math.abs(k - to) < 0.004) k = to; else v.setting = 1;  // (set down, or lifted off: then it costs nothing more)
    v.set[j] = k;
    p.x = STACK[0]; p.y = STACK[1] + j * 0.056 + 0.35 * (1 - k) * (1 - k); p.z = STACK[2]; D._toWorld(dev, p);
    q.identity(); z.x = z.z = 0.074 * (k > 0.3 ? 1 : k / 0.3); z.y = 0.036 * (k > 0 ? 1 : 0.001);
    v.cuffs.setMatrixAt(2 * N + j, v.m.compose(p, q, z));
  }
}
// 7. a sinew over each elbow, slack folded, drawn at work (three arms a frame, by turns)
function sinews(D, dev, v) {
  const T = v.cord, a = v.a, b = v.b;
  v.odd = v.odd ? 0 : 1;
  for (let i = v.odd; i < N; i += 2) {
    const o = v.out[i];
    a.copy(v.sh[i]); a.y += 0.12; b.copy(v.elb[i]); b.y += 0.13; D._toWorld(dev, a); D._toWorld(dev, b);
    if (v.un[i] > 0.5) T.set(2 * i, a, b, 0.05, 0.012); else T.set(2 * i, a, b, 0.12, 0.012);
    a.copy(v.tip[i]); a.x -= o.x * 0.07; a.z -= o.z * 0.07; a.y += 0.12; D._toWorld(dev, a);
    if (v.un[i] > 0.5) T.set(2 * i + 1, b, a, 0.06, 0.009); else T.set(2 * i + 1, b, a, 0.16, 0.009);
  }
  // the bulb's cord, from under the horn's arm
  a.copy(v.tip[HORN]); a.y -= 0.05; const E = v.bones[BULB].elements; b.x = E[12]; b.y = E[13] + 0.07; b.z = E[14]; D._toWorld(dev, a); D._toWorld(dev, b);
  T.set(12, a, b, 0.05, 0.008);
  T.commit();
}

const KIND = {
  tier: 'hero', deck: 1, at: [0, 2.2, 0], far: true,
  seats: Array.from({ length: N }, (_, k) => { const c = Math.cos(k * STEP), s = Math.sin(k * STEP); return [R * c, TOP, R * s, Math.atan2(-c, -s)]; }),
  pose: 'carousel', carried: true, ownGlow: true,
  standin: { on: 'endure', off: 'watch', night: 'doze', mix: [['talk', 0.15], ['despair', 0.1], ['watch', 0.2]] },
  demo: { st: { k: 0, tq: 0.9, act: 63, mute: 0, pane: 1, jam: 0, lock: 0, cuf: 0, ban: 32, mag: 7 }, st2: { k: 1, tq: 0.9, act: 26, mute: 0, pane: 1, jam: 0, lock: 0, cuf: 8, ban: 1, mag: 9 }, occ: 6 },
  reads: ['k', 'tq', 'act', 'mute', 'pane', 'jam', 'lock', 'cuf', 'ban', 'mag'],
  out: [STACK[0], STACK[1] + 0.75, STACK[2]],                             // (a loading arm lifts the bands off the horn's tip; it eats torque alone, so no `in`)
  budget: { draws: 14, drawsFar: 4, tris: 30000, verts: 32000 },
  view: [2.3, 9.5, 0.2, 0.55, 2.4], detail: [-1.45, 1.55, -2.45, 2.9, -0.25, 0.08], cam: [10, 3, -0.15],
  beacons: [[0, 4.8, 0, 1.4, 'glow'], [0, 0.5, 0, 1.0, 'glow']],
  pick: [[-3.05, 0, -3.05, 3.05, 0.35, 3.05], [-0.8, 0.3, -0.8, 0.8, 5.2, 0.8]],
  // (a unit stands five metres before the hub: the lever at the bed's edge is what it can reach)
  service: { receive: ['guide', [0, 1.0, -3.7]], turn: ['crank', [0.5, 1.1, -4.2]], restart: ['lever', [0.5, 1.1, -4.2]], unjam: ['lever', [0.5, 1.1, -4.2]],
    service: ['tend', [0.6, 0.7, -4.02]], collect: ['tend', [STACK[0], 0.95, STACK[2] - 0.06]], _: ['tend', [0.5, 1.1, -4.2]] },
  sound: { r: 18 },

  parts(q) {
    const far = q < 0.7, qb = far ? q : 0.75, bone = [], chitin = far ? bone : [], glow = [], wb = [], wc = far ? wb : [];
    // ---- what never turns. The mast: a column of vertebrae with its discs and its ligament, grown out of the floor
    if (far) bone.push(sweep(MAST, (t) => 0.2 - 0.06 * t, { radial: 6, segs: 6, knot: 0.35, q: 1 }));
    else {
      const sp = spineColumn(MAST, { q: 0.62, pitch: 0.36, scale: (t) => 1.5 - 0.5 * t, vert: { r: 0.13, h: 0.2, proc: 0.34, trans: 0.16 }, back: [0, 0, 1], discs: 0.92 });
      bone.push(sp.bone); chitin.push(sp.discs, sp.ligament);
    }
    bone.push(rootFlare([0, 1.04, 0], [0, 1, 0], 0.19, { q: qb, seed: 5, spread: 2.5, h: 0.55, roots: 5, seg: 12, nv: 5 }));
    // the crown the six arms hang from: a knot, and out of it a splayed crest of long thorns, tallest at the back, every one
    // drawn out to a point, dark at the middle and bone at the flanks
    bone.push(boneKnot([0, SH_Y, 0], 0.32, { q: qb, seed: 8, sy: 0.7 }));
    for (let i = 0; i < 9; i++) {
      if (far && i % 2) continue;
      const u = (i - 4) / 4, a = u * 1.15, L = 0.8 - 0.38 * u * u - (i % 2 ? 0.14 : 0), sx = Math.sin(a), cy = Math.cos(a), z = i % 2 ? -0.06 : 0.1;
      const at = (d, k) => [sx * d, SH_Y + 0.12 + cy * d, z + k * L];
      (i % 2 ? bone : chitin).push(sweep([at(0.05, 0), at(0.1 + 0.4 * L, 0.05), at(0.1 + 0.75 * L, 0.2), at(0.1 + 0.95 * L, 0.46)],
        (t) => 0.004 + 0.085 * Math.pow(1 - t, 0.8), { radial: 5, nseg: 4, segs: 4, cap: true, q: 1 }));
    }
    // each arm's root grows out of the knot: a dark socket bound with tendon, and a web from it down to the mast
    for (let i = 0; i < 6 && !far; i++) {
      const a = i * STEP, c = Math.cos(a), n = Math.sin(a), sk = [[c * 0.1, SH_Y + 0.06, n * 0.1], [c * 0.26, SH_Y + 0.02, n * 0.26], [c * 0.4, SH_Y - 0.07, n * 0.4]];
      chitin.push(sweep(sk, (t) => 0.15 - 0.045 * t, { q: 1, radial: 7, nseg: 3 }));
      bone.push(sweep([0, 1, 2, 3, 4, 5, 6].map((j) => { const b = j * 1.35 + i, d = 0.15 + j * 0.036, w = 0.155 - j * 0.007; return [c * d - n * Math.cos(b) * w, SH_Y + 0.05 - 0.3 * (d - 0.12) + Math.sin(b) * w, n * d + c * Math.cos(b) * w]; }), 0.017, { q: 1, radial: 3, nseg: 11 }));
      chitin.push(webbing([[c * 0.33, SH_Y - 0.13, n * 0.33], [c * 0.2, SH_Y - 0.22, n * 0.2], [c * 0.09, SH_Y - 0.36, n * 0.09 + 0.02]], [[c * 0.13, SH_Y - 0.9, n * 0.13 + 0.06], [c * 0.11, SH_Y - 0.94, n * 0.11 + 0.06], [c * 0.07, SH_Y - 0.95, n * 0.07 + 0.06]], { q: 1, nu: 3, nv: 4, sag: 0.1, sagDir: [-c, 0, -n] }));
    }
    if (!far) {
      // the feed: a bundle of cords up one side of the mast only, bound and clamped
      for (let j = 0; j < 3; j++) { const d = j * 0.055; chitin.push(sweep([[0.42 - d, 1.0, 0.16 + d], [0.3 - d, 1.6, 0.3 + d], [0.24 - d, 2.5, 0.46 + d * 0.6], [0.2 - d, 3.6, 0.4 + d], [0.2 - d, 4.45, 0.12 + d]], 0.026 - 0.004 * j, { radial: 5, nseg: 11 })); }
      for (const y of [1.75, 3.1]) bone.push(ribBand([[-0.02, y - 0.04, 0.3], [0.1, y, 0.54], [0.28, y + 0.02, 0.5], [0.33, y, 0.32], [0.2, y - 0.02, 0.2]], 0.03, { q: 0.7, radial: 6, tip: 0.5, up: [0, 1, 0] }));
    }
    // the bed the disc turns in: a low ring, and the roots that hold it, creeping out over the floor
    chitin.push(latheX([[3.36, 0], [3.28, 0.07], [3.1, 0.125], [2.94, 0.13], [2.8, 0.08]], { q: far ? 0.6 : 1, seg: 40 }));
    // its scutes, in two sizes, points down and out over the floor
    if (!far) for (let i = 0; i < 34; i++) {
      const big = i % 2, a = (i + 0.5) / 34 * TAU + 0.02 * Math.sin(i * 2.7), L = big ? 0.56 : 0.36, y0 = big ? 0.15 : 0.125;
      if (Math.abs(a - 4.86) < 0.1) continue;                 // (the lever's root)
      chitin.push(scute(a, (t) => [3.0 + L * t, y0 + 0.045 * Math.sin(Math.PI * Math.min(1, t * 1.25) * 0.8) - (big ? 0.12 : 0.09) * t * t * t], big ? 0.29 : 0.23, big ? 0.05 : 0.035));
    }
    const rnd = [0.1, 0.75, 1.3, 2.0, 2.75, 3.4, 4.1, 4.85, 5.6];
    rnd.forEach((a, i) => {
      if (far && i % 2) return;
      const at = (r, d, y) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r], w = [0.07, 0.05, 0.09, 0.055][i % 4], s = i % 2 ? 1 : -1;
      chitin.push(sweep([at(3.08, 0, 0.12), at(3.24, 0.03 * s, 0.13), at(3.42, 0.09 * s, 0.06), at(3.56 + 0.05 * (i % 3), 0.18 * s, 0.0)], (t) => w * (1 - 0.8 * t), { radial: 5, nseg: 5, q: 1 }));
    });
    // the long lever a unit works the wheel by, at the bed's near edge: out of the ring along the floor, up, and hooked over
    chitin.push(sweep([[0.3, 0.05, -2.98], [0.44, 0.07, -3.36], [0.6, 0.12, -3.72], [0.665, 0.36, -3.94], [0.655, 0.5, -3.98]], (t) => 0.082 - 0.05 * t * t, { radial: 6, nseg: 6, segs: 6, cap: true, q: 1 }));
    bone.push(ribBand([[0.665, 0.34, -3.935], [0.65, 0.72, -4.03], [0.58, 1.02, -4.13], [0.44, 1.12, -4.22], [0.31, 1.0, -4.24]], 0.056, { q: far ? 0.5 : 0.7, segs: 10, radial: 6, tip: 0.15, up: [1, 0, 0] }));
    if (!far) for (const y of [0.62, 0.8]) bone.push(sweep([[0.66, y, -4.0 - 0.12 * (y - 0.6)], [0.74, y + 0.05, -4.03], [0.79, y + 0.15, -4.08]], (t) => 0.024 * (1 - 0.9 * t), { radial: 4, nseg: 2, cap: true, q: 1 }));
    bone.push(boneKnot([0.66, 0.41, -3.955], 0.085, { q: far ? 0.3 : 0.5, seed: 61 }));       // (the joint it was mended at)
    // the bands' horn: up out of the bed's edge, a rib to hold it, the hive's finished bracelets on it one over another
    bone.push(sweep([[STACK[0], 0, STACK[2]], [STACK[0], 0.12, STACK[2]], [STACK[0], 0.5, STACK[2]], [STACK[0], 0.9, STACK[2]], [STACK[0] + 0.02, 1.02, STACK[2] + 0.05]], (t) => 0.026 + 0.09 * Math.pow(Math.max(0, 1 - t * 5.5), 2) - 0.02 * t * t, { q: 1, radial: far ? 4 : 7, nseg: far ? 5 : 10, cap: true }));
    bone.push(ribBand([[-0.72, 0.1, -3.1], [-0.78, 0.55, -3.42], [-0.66, 0.98, -3.8], [STACK[0], 1.0, STACK[2] + 0.03]], 0.04, { q: far ? 0.4 : 0.7, segs: 8, radial: 6, tip: 0.35, up: [1, 0, 0] }));
    // the line shaft's end, out of the floor and in under the disc: ringed cartilage, dark
    const sh = conduit([[2.4, 0.0, 2.62], [2.55, 0.16, 2.42], [2.35, 0.2, 2.1], [2.05, 0.12, 1.8]], 0.12, { q: far ? 0.3 : 0.38, collarEvery: 0.42, ribs: 8, seed: 3 });
    chitin.push(sh.sheath); bone.push(sh.collars);
    // one seam of light, under the rim
    glow.push(sweep(pathArc([0, 0.155, 0], 3.03, 0, TAU, 40), 0.012, { q: 1, closed: true, radial: 3, nseg: 40 }));

    // ---- the wheel. A thin dark body, three rings of scales lapped outward on it, a rim of knuckled bone
    wc.push(latheX([[2.6, 0.2], [2.98, 0.2], [DISC, 0.25], [2.96, 0.285], [0.8, 0.27]], { q: far ? 0.7 : 1, seg: 40 }));
    if (far) [[0.6, 1.9, 10], [1.8, 3.0, 14]].forEach(([r0, r1, n], j) => {
      for (let i = 0; i < n; i++) wc.push(latheX([[r0, 0.272], [(r0 + r1) / 2, 0.3], [r1, 0.282]], { q: 1, seg: 2, arc: TAU / n * 0.94, a0: (i + (j % 2) * 0.5) * TAU / n }));
    });
    else [[0.86, 0.72, 12, 0.24], [1.3, 0.92, 15, 0.32], [1.94, 1.08, 21, 0.33]].forEach(([r0, L, n, w], j) => {
      for (let i = 0; i < n; i++) {
        const a = (i + (j === 1 ? 0.5 : 0) + (j === 2 ? 0.5 : 0)) / n * TAU, d = Math.sin(i * 2.4 + j), l = L * (1 + 0.1 * Math.sin(i * 1.7 + j * 2)), k = Math.abs(((a / STEP + 0.5) % 1) - 0.5);
        const end = j === 2 && k < 0.2 ? 0.34 : 1;              // (short of the places where they stand)
        wc.push(scute(a, (t) => [r0 + l * end * t, 0.272 + (0.052 + 0.01 * d) * Math.sin(Math.min(1, t * 1.1) * 1.9) * (end < 1 ? 0.5 : 1)], w * (1 - 0.1 * d), 0.022));
      }
    });
    wb.push(sweep(pathArc([0, 0.25, 0], DISC, 0, TAU, 36), 0.036, { q: 1, closed: true, radial: 4, nseg: far ? 48 : 64, knot: far ? 0 : 0.6 }));
    // six ribs across the disc, between the plates, their heads under the hub
    wb.push(...around(6, (i, a) => ribBand([[0.75, 0.42, 0], [1.1, 0.4, 0.05], [2.1, 0.34, 0.08], [3.02, 0.27, 0]], 0.062, { q: qb, segs: 4, radial: 6, tip: 0.45, up: [0, 1, 0], aK: i }).rotateY(-Math.PI / 6)));
    // the hub: a waisted collar, the ratchet's teeth round it (three worn short), the capstan's two spars and their struts
    wc.push(latheX([[1.06, 0.29], [0.9, 0.34], [0.79, 0.46], [0.755, 0.58], [0.785, 0.76], [0.8, 0.92], [0.74, 1.03], [0.6, 1.08], [0.3, 1.09]], { q: far ? 0.6 : 1, seg: 16 }));
    // two rows of scutes down the hub like the shoulders of a thistle, the upper row's points over the lower row's roots
    if (!far) for (let i = 0; i < 22; i++) {
      const low = i % 2, a = i / 22 * TAU + 0.05 * Math.sin(i * 1.9);
      wc.push(low ? scute(a, (t) => [0.79 + 0.05 * Math.sin(t * 1.6) + 0.06 * t * t, 0.95 - 0.3 * t], 0.235, 0.085) : scute(a, (t) => [0.46 + 0.52 * Math.sin(t * 1.45), 1.12 - 0.17 * t * t + 0.03 * Math.sin(i * 2.3) * t], 0.17, 0.09));
    }
    if (!far) for (let i = 0; i < TEETH; i++) {
      const a = i / TEETH * TAU, w = i === 5 || i === 6 || i === 21 ? 0.3 : 1, at = (r, d, y) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r];
      wb.push(sweep([at(HUB - 0.03, 0, 0.55), at(HUB + 0.04 + 0.08 * w, 0.055, 0.54)], (t) => 0.04 * (1 - 0.85 * t), { radial: 4, nseg: 1 }));
    } else wb.push(latheX([[0.75, 0.5], [0.87, 0.54], [0.75, 0.59]], { q: 1, seg: 18 }));
    for (const s of [0, 1]) {
      const a = Math.PI / 6 + s * Math.PI, at = (r, y) => [Math.cos(a) * r, y, Math.sin(a) * r];
      wb.push(longBone(at(0.72, 0.93), at(1.62, 1.03), { q: 0.45, r: 0.04, seed: 70 + s, ends: 1.6, segs: 3, bow: 0.03 }));
      if (!far) wb.push(sweep([at(0.8, 0.5), at(1.06, 0.7), at(1.2, 1.0)], 0.024, { q: 1, radial: 4, nseg: 3 }));
    }
    for (let k = 0; k < N; k++) plate(q, k, wb, wc);
    return { base: { bone, chitin, glow }, wheel: { bone: wb, chitin: wc } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // where slot 0 stands at k 0, as an angle of the device's own frame (the tile's seats are the server's word for it)
    const sc = dev.g && Array.isArray(dev.g.sc) ? dev.g.sc[0] : null;
    v.base0 = (sc && Number.isFinite(sc[0]) && Number.isFinite(sc[2]) && Math.hypot(sc[0], sc[2]) > 0.5 ? Math.atan2(sc[2], sc[0]) + dev.yaw : 0) + 1e-9;
    v.wheel = new THREE.Group(); v.grp.add(v.wheel);
    D._static(dev, v, 'wheel', v.wheel);
    // the arms: twenty rigid pieces in one draw of bone, and one of chitin near
    const Bn = []; for (let i = 0; i < 24; i++) Bn.push(new THREE.Matrix4());
    v.bones = Bn;
    v.armDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.01, uBones: Bn };
    const am = D._mesh(S.g.carArm, S.m.mv('bone', 'SKIN'), v.armDv, v.grp); am.frustumCulled = false;
    D._farGeo(v, am, S.g.carArmFar);
    const ac = D._mesh(S.g.carArmC, S.m.mv('chitin', 'SKIN'), v.armDv, near); ac.frustumCulled = false;
    const V = () => new THREE.Vector3(), six = (fn) => Array.from({ length: N }, (_, i) => fn(i));
    v.sh = six((i) => { const a = v.base0 + i * STEP; return V().set(Math.cos(a) * SH_R, SH_Y, Math.sin(a) * SH_R); });
    v.out = six((i) => { const a = v.base0 + i * STEP; return V().set(Math.cos(a), 0, Math.sin(a)); });
    v.pole = six((i) => V().copy(v.out[i]).multiplyScalar(0.8).setY(0.75));
    v.work = six((i) => st2dev(v.base0 + i * STEP, WORK[i], V())); v.home = six((i) => st2dev(v.base0 + i * STEP, [0.34, WRIST, -0.04], V()));
    v.via = six((i) => st2dev(v.base0 + i * STEP, [VIA[i][0], HIGH[i], VIA[i][1]], V()));
    v.wrist = six(() => V()); v.bandAt = six(() => V()); v.seen = new Uint8Array(N); v.wr = new Float32Array(N).fill(0.05); v.dip = new Float32Array(N);
    v.set = new Float32Array(MAG); v.magAt = -1; v.setting = 1; v.paneS = undefined; v.paneTo = setHex(new THREE.Color(), dev.cfg && dev.cfg.pane, '#7fe0d0'); v.paneC = v.paneTo.clone();
    v.rest = six((i) => st2dev(v.base0 + i * STEP, REST[i], V()));
    v.tip = six((i) => V().copy(v.rest[i])); v.elb = six(() => V());
    v.level = six((i) => plateM(v.base0 + i * STEP, 0, 0));    // (an instrument hangs level, turned as the woman under it)
    v.tilt = new THREE.Matrix4(); v.m = new THREE.Matrix4(); v.q = new THREE.Quaternion(); v.a = V(); v.b = V(); v.p = V(); v.scl = V();
    // the pawl over the teeth, at the near side of the hub; its swing is about the hoop it hangs from
    v.pawlAt = V().set(Math.cos(-0.6) * 0.9, 0.58, Math.sin(-0.6) * 0.9); v.pawlM = new THREE.Matrix4().makeRotationY(0.6).setPosition(v.pawlAt);
    // the lancets' threads and the pane ride on their arms' tips
    v.cup = new THREE.Group(); v.cup.matrixAutoUpdate = false; near.add(v.cup);
    const w = FLUIDS.blood;
    v.blood = { uLL: dev.u.uLL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 0.01, uFlow: 0.15, uBub: 0.05, uI: 0.01, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.9 };
    D._mesh(S.g.carBlood, S.m.fluid, v.blood, v.cup);
    v.pane = new THREE.Group(); v.pane.matrixAutoUpdate = false; near.add(v.pane);
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.03, 0.09, 0.07), uAlpha: 0.42 };
    D._mesh(S.g.carPane, S.m.glassF, v.glassDv, v.pane).renderOrder = 9;
    v.chartDv = { uColor: v.paneC, uI: 0.01 };
    D._mesh(S.g.carChart, S.m.glow, v.chartDv, v.pane).renderOrder = 11;
    // beads of light, coloured each: one an instrument, the dish, the heart, two at the pawl, one a plate
    v.beadDv = { uColor: rawCol(1, 1, 1), uI: 1.0 };
    v.beads = D._inst(S.g.carBead, S.m.glow, v.beadDv, NBEAD, near, true); v.beads.renderOrder = 11;
    v.beadK = new Float32Array(NBEAD).fill(0.01);
    { const M = new THREE.Matrix4(), C = new THREE.CatmullRomCurve3(MAST.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
      for (let i = LM; i < LC; i++) { const t = 0.3 + (i - LM) * 0.15, p = C.getPointAt(t), w = 0.165 * (1.5 - 0.5 * t) + 0.02;      // (five-sided: its flats lie at 0.8 of this)
        v.beads.setMatrixAt(i, M.makeScale(w, 0.022, w).setPosition(p)); }
      for (let i = LR; i < NBEAD; i++) { const a = (i - LR + 0.5) / (NBEAD - LR) * TAU; v.beads.setMatrixAt(i, M.makeScale(0.05, 0.022, 0.05).setPosition(Math.cos(a) * 0.95, 0.5, Math.sin(a) * 0.95)); }
    }
    // the treadles she stands on, riding the wheel
    v.wheelN = new THREE.Group(); near.add(v.wheelN);
    v.tread = D._inst(S.g.carTread, S.m.chitin, dev.u, N, v.wheelN);
    for (let i = 0; i < N; i++) v.tread.setMatrixAt(i, new THREE.Matrix4().makeTranslation(Math.cos(i * STEP) * R, TOP, Math.sin(i * STEP) * R));
    // the bracelets, and the arms' sinews (world space)
    v.cuffs = D._inst(S.g.openCyl, S.m.chitin, dev.u, 2 * N + MAG, v.att);
    for (let j = 0; j < MAG; j++) { v.set[j] = j < (dev.st.mag | 0) ? 0.995 : 0; v.cuffs.setMatrixAt(2 * N + j, new THREE.Matrix4().makeScale(0, 0, 0)); }
    v.cord = D._flex(CORDS, 5, 3, S.m.sinew, dev.u, v.att);
    v.shut = new Float32Array(N).fill(0.01); v.un = new Float32Array(N).fill(0.01); v.pts6 = six(() => ({ pts: null }));
    v.gc = new THREE.Color().copy(dev.u.uGlowC); v.show = 0; v.act = 0; v.run = 0.01; v.lit = 0.01; v.going = 0; v.moving = 0;
    v.s = { ang: 0.01, from: 0.01, to: 0.01, u: 1.01, dur: 1.21, wait: 0.01, fill: 0.01, ring: 0.01, bell: 0.01, pawl: 0.01, jam: 0.01, wrap: 0.01, kick: 0.01, heart: 0.01, sag: 0.01, warm: 0.01, hot: 0.01, tilt: 0.01, turn: 0.01, beat: 0.01, grip: 0.01, br: 0.01, armK: 1.01 };
    v.s.ang = v.s.from = v.s.to = 1e-9;
    v.k = ((dev.st.k | 0) % 6 + 6) % 6;                        // (first seen already turned: it stands there, it does not swing there)
    v.s.ang = v.s.from = v.s.to = v.k * STEP + 1e-9;
    v.odd = 0; v.tooth = 0; v.heard = 0; v.stop = 0; v.stopped = 0; v.mark = 0;
    for (let i = 0; i < N; i++) if ((dev.st.act | 0) >> i & 1) v.un[i] = 0.99;
    v.s.turn = v.base0 + v.s.ang; v.wheel.rotation.y = -v.s.turn;
  },

  frame(D, dev, v, f) {
    swing(dev, v, f);
    ease(dev, v, f);
    treadles(dev, v, f);
    limbs(D, dev, v, f);
    if (!f.full) return;
    lights(dev, v, f);
    bracelets(D, dev, v, f);
    reach(v);
    beads(D, dev, v, f);
    sinews(D, dev, v);
  },

  // the plate of slot s where the wheel has it this frame: the live woman and her stand-in both ride it
  slotFrame(D, dev, s, out) {
    const v = dev.vis, a = v && Number.isFinite(v.s.turn) ? v.s.turn + s * STEP : s * STEP + ((dev.st.k | 0) % 6) * STEP;
    const c = Math.cos(a), n = Math.sin(a);
    out.p.set(R * c, TOP - (v ? v.dip[s] || 0 : 0), R * n); D._toWorld(dev, out.p);
    out.yaw = dev.yaw + Math.atan2(-c, -n);
  },
  hx(D, dev, v, s, out) {
    const i = (s + v.k) % 6;
    out.at_st = v.un[i] > 0.7 ? i + 1 : 0;                     // (a name of its own: the server's hold.st is a number from 0 to 5, and wins)
    out.loose = (dev.st.cuf | 0) >> s & 1;
  },
  onFx(D, dev, v, m) {
    if (!v) return;
    if (m.kind === 'hollow_startle' || m.kind === 'hollow_jam') v.s.kick = 1;
  },
};
export default KIND;

// a groan of the disc on its bed while it moves (lower and longer turned by hand), a clack a tooth, one knock at the stop
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 33 + dev.seed % 4; o2.type = 'triangle'; o2.frequency.value = 49.5 + dev.seed % 3; lp.type = 'lowpass'; lp.frequency.value = 140;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, lp, gain] };
  }
  const go = v && v.mark && v.s.wait <= 0 && v.s.u < 1 ? 1 : 0;
  dev.snd.gain.gain.setTargetAtTime((go ? (v.s.dur > 2 ? 0.085 : 0.06) : 0.008 * v.run) * k, c.currentTime, go ? 0.08 : 0.3);
  const e = au.vol.effects;
  if (!v || !(e > 0.01)) return;
  if (v.tooth !== v.heard) { v.heard = v.tooth; if (go) au._burst(820, 0.045, 0.09 * k / e, 5); }
  if (v.stop !== v.knock) { if (v.knock !== undefined) au._burst(150, 0.16, 0.2 * k / e, 1.4); v.knock = v.stop; }
}

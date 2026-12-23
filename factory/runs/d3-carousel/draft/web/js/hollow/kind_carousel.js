// kind_carousel.js - the Grading Carousel (CLIENT 6.1, errata D3): a black disc of chitin scales grown round one root, a mast
// of vertebrae through its middle that never turns, and from the mast's crown six folded forelegs of long bone, each ending
// in one instrument: the hive's six questions. Six ribbed plates stand on the disc like the petals of a dry seed head, a
// woman's back to each; she looks outward, at the gates.
//
// WHAT EACH PART SHOWS: the disc - st.k, a swing of sixty degrees and a hard stop (slow and even when st.tq is under 0.3: a
// Keeper leans on the capstan bar); an arm unfolded over a plate - its bit of st.act; five threads of red at the lancet cup
// - her drops, a finger each; the lantern pane beside her - st.pane: ribs, vessels, lungs and a heart, never her outline;
// the bell's clapper bound - st.mute; the pawl down in the teeth - st.lock (amber beads), wedged - st.jam (ember); the seam
// under the rim and the beads - the deck's power. Nothing here touches her but a bracelet over each sleeve.
import * as THREE from 'three';
import { rawCol, mergeX, sweep, latheX, pathArc, around, rootFlare, boneKnot, ribBand, longBone, spineColumn, carapace, conduit, cableBundle, horn } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan, metres: x right, y up from the anchor cell's floor, z back; the wheel turns about the anchor's middle
const N = 6, STEP = TAU / N, R = 2.6, TOP = 0.32;          // six plates, their middles' radius, the sole's height (the server's body_at)
const DISC = 3.04, TEETH = 36, HUB = 0.62;                  // the disc's rim; the ratchet's teeth and their radius
const MAST = [[0, 0.1, 0], [0.05, 1.2, 0.06], [0.02, 2.5, 0.17], [-0.05, 3.7, 0.12], [0, 4.55, 0]];
const SH_R = 0.3, SH_Y = 4.55, L1 = 1.9, L2 = 2.15;         // an arm's shoulder on the crown, its two bones
// the six stations' instruments. work: where the arm's tip stands, in the frame of the woman there (x to her right, y up from
// her soles, z behind her); every bone of it stays a quarter of a metre from her face. rest: folded, above and within the ring
const WEIGH = 0, LANCET = 1, HORN = 2, BELL = 3, PANE = 4, BAND = 5;
const WORK = [[0, 2.62, 0.34], [0.86, 1.3, 0.12], [0.62, 1.98, -0.62], [0, 2.4, 0.82], [-1.0, 1.95, -0.2], [0.88, 1.24, 0.02]];
const REST = [[0, 2.66, 1.2], [0.1, 2.58, 1.28], [-0.08, 2.72, 1.16], [0.04, 2.6, 1.22], [0.06, 2.78, 1.12], [-0.1, 2.62, 1.26]];
const PAWL = 18, WRAP = 19, BONES = 20;
const PANE_AT = [0.2, -0.52, -0.2], PANE_YAW = -0.95, PW = 0.27, PH = 0.37;      // the pane's middle from its arm's tip, its turn, its half sizes

// a point of the frame of station angle a: her x, y, z -> the device's
const st2dev = (a, p, out) => {
  const c = Math.cos(a), s = Math.sin(a), r = R - p[2];
  return out.set(c * r - s * p[0], TOP + p[1], s * r + c * p[0]);
};
// the matrix that lays a shape made in her frame (she faces -z) at plate angle a, r metres out
const plateM = (a, r = R, y = TOP) => new THREE.Matrix4().makeRotationY(Math.atan2(-Math.cos(a), -Math.sin(a))).setPosition(Math.cos(a) * r, y, Math.sin(a) * r);

// one plate in her frame: a dark shell behind her, ribs round its back, a spine up it, a bracket out to each wrist
function plate(q, k, bone, chitin) {
  const far = q < 0.7, M = plateM(k * STEP), put = (list, g) => list.push(g.applyMatrix4(M)), qq = far ? q : 0.75;
  const tall = [0, 0.03, -0.02, 0.05, 0, -0.04][k], arc = 1.9, a0 = Math.PI / 2 - arc / 2;                  // (no two grew to one height)
  // the shell: a sector of a lathe about her own upright, open to the front, its lip rolled back
  put(chitin, latheX([[0.4, 0.02], [0.5, 0.1], [0.535, 0.45], [0.52, 0.85], [0.56, 1.2 + tall], [0.64, 1.36 + tall], [0.66, 1.33 + tall]], { q, seg: far ? 10 : 12, arc, a0 }));
  const rib = (y, r, w) => { for (const s of [-1, 1]) {
    const at = (t, dr, dy) => [s * Math.sin(t) * (r + dr), y + dy, Math.cos(t) * (r + dr)];
    put(bone, ribBand([at(0, 0.05, -0.05), at(0.45, 0.04, 0.02), at(0.85, 0.02, 0.05), at(1.12, -0.01, 0.02)], w, { q: qq, segs: 9, radial: 6, tip: 0.28, keelSide: s, up: [0, 1, 0], aK: k }));
  } };
  for (const [y, r, w] of far ? [[0.55, 0.53, 0.05], [1.16, 0.56, 0.05]] : [[0.26, 0.52, 0.036], [0.55, 0.54, 0.042], [0.86, 0.53, 0.044], [1.17 + tall, 0.565, 0.05]]) rib(y, r, w);
  put(bone, sweep([[0, -0.02, 0.5], [0, 0.4, 0.58], [0, 0.95, 0.58], [0, 1.36 + tall, 0.67], [0, 1.6 + tall, 0.84]], (t) => 0.058 - 0.04 * t * t, { q: far ? 1 : q, radial: far ? 4 : 7, segs: far ? 3 : 9, knot: far ? 0 : 0.13, cap: true }));
  if (!far) for (const s of [-1, 1]) put(bone, ribBand([[s * 0.5, 0.86, 0.26], [s * 0.57, 0.84, 0.12], [s * 0.53, 0.8, 0.0], [s * 0.46, 0.79, -0.05]], 0.024, { q: 0.7, segs: 14, radial: 6, tip: 0.6, keelSide: s, up: [0, 1, 0] }));
  // where she stands: a low ridged lip round the soles' place
  put(bone, sweep(pathArc([0, 0.012, 0], 0.37, 0, TAU, 16), 0.02, { q: far ? 0.5 : 0.8, closed: true, radial: 4, segs: 9 }));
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
    bone(i, longBone([0, -0.1, 0], [0, L1, 0], { q: qb, r: 0.062 * thin, ends: 1.55, seed: 11 + i, bow: 0.02, segs: 7 }));
    if (!far) chit(i, carapace([[0, 0.12, 0], [0, 0.6, 0.01], [0, 1.12, 0]], (t) => (0.125 - 0.04 * t) * thin, { q: 0.6, n: 5, keel: 0.3 }));
    bone(i, boneKnot([0, L1, 0], 0.1 * thin, { q: far ? 0.4 : 0.7, seed: 30 + i }));
    // the lower: slimmer, a dark blade along its outer side, three spurs (all on the side away from the plates)
    bone(6 + i, longBone([0, 0, 0], [0, L2, 0], { q: qb, r: 0.042 * thin, ends: 1.5, seed: 21 + i, bow: 0.015, segs: 7 }));
    chit(6 + i, ribBand([[0, 0.12, -0.02], [0, 0.55, -0.1], [0, 1.2, -0.08], [0, 1.75, -0.03]], 0.06, { q: far ? q : 0.75, segs: 8, radial: 6, tip: 0.2, up: [1, 0, 0] }));
    if (!far) for (let j = 0; j < 3; j++) bone(6 + i, rod([[0, 0.4 + j * 0.32, -0.1], [0, 0.34 + j * 0.32, -0.19], [0, 0.24 + j * 0.32, -0.23 + j * 0.02]], 0.017, 0.003, 14));
    bone(12 + i, boneKnot([0, 0, 0], 0.062, { q: far ? 0.4 : 0.7, seed: 40 + i }));
  }
  // one arm was broken once, and mended with a splint of three dark withies
  if (!far) for (let j = 0; j < 3; j++) { const a = j * 2.1, x = Math.cos(a) * 0.06, z = Math.sin(a) * 0.06; chit(6 + HORN, rod([[x, 0.75, z], [x * 1.3, 1.02, z * 1.3], [x, 1.3, z]], 0.014, 0.014, 8)); }
  // --- 0: the weigher: an arc like an open pair of calipers over her crown, and the dark dish the plate is read in
  const T = (i) => 12 + i;
  for (const s of [-1, 1]) bone(T(WEIGH), ribBand([[0, -0.02, 0], [s * 0.3, -0.03, -0.06], [s * 0.47, -0.24, -0.18], [s * 0.5, -0.5, -0.26]], 0.03, { q: far ? q : 0.75, segs: 14, radial: 6, tip: 0.15, keelSide: s, up: [0, 0, 1] }));
  chit(T(WEIGH), latheX([[0, -0.1], [0.12, -0.1], [0.17, -0.14], [0.15, -0.17], [0.05, -0.155], [0, -0.155]], { q, seg: 16 }).translate(0, 0, -0.12));
  // --- 1: the lancet cup: a stem down and in to a shallow tray under her right hand's fingertips, a rack for five threads
  bone(T(LANCET), rod([[0, 0, 0], [0.02, -0.4, -0.05], [-0.1, -0.76, -0.14], [-0.36, -0.86, -0.2]], 0.03, 0.02, 12));
  chit(T(LANCET), latheX([[0, -0.012], [0.07, -0.01], [0.1, 0.02], [0.112, 0.022], [0.08, -0.03], [0, -0.036]], { q, seg: 16 }).translate(-0.44, -0.84, -0.2));
  if (!far) { bone(T(LANCET), rod([[0.0, -0.18, -0.02], [-0.03, -0.18, -0.14], [-0.04, -0.18, -0.34]], 0.014, 0.01, 12)); bone(T(LANCET), rod([[-0.02, -0.62, -0.1], [-0.05, -0.62, -0.2], [-0.05, -0.62, -0.36]], 0.012, 0.009, 12)); }
  // --- 2: the breath horn, its bell a hand and a half before her mouth, never on it; the grip bulb on its cord
  bone(T(HORN), rod([[0, 0, 0], [0.0, -0.26, -0.12], [-0.22, -0.48, -0.26], [-0.5, -0.52, -0.22]], 0.032, 0.022, 10));
  chit(T(HORN), horn([[-0.62, -0.5, -0.34], [-0.63, -0.53, -0.2], [-0.62, -0.55, -0.06], [-0.62, -0.56, 0.04]], { r0: 0.022, r1: 0.1, q: far ? 0.5 : 0.9, radial: 14 }));
  if (!far) {
    bone(T(HORN), sweep(pathArc([-0.62, -0.53, -0.2], 0.042, 0, TAU, 12, 'z'), 0.011, { closed: true, radial: 5, segs: 40 }));
    chit(T(HORN), rod([[0.0, -0.06, 0], [0.03, -0.6, 0.2], [-0.05, -1.05, 0.5], [-0.24, -1.2, 0.6]], 0.01, 0.008, 9));
    chit(T(HORN), latheX([[0, 0.055], [0.026, 0.05], [0.024, 0.032], [0.038, 0.02], [0.034, 0.002], [0.038, -0.016], [0.024, -0.03], [0.026, -0.046], [0, -0.05]], { q: 0.8, seg: 12 }).translate(-0.26, -1.24, 0.57));
  }
  // --- 3: the startle bell, a hand's length and more behind the plate: a pendulum under the arm's tip
  bone(T(BELL), rod([[0, 0, 0], [0, -0.22, 0], [0, -0.42, 0]], 0.02, 0.014, 8));
  chit(T(BELL), latheX([[0.02, -0.4], [0.06, -0.42], [0.085, -0.5], [0.1, -0.6], [0.145, -0.68], [0.14, -0.69], [0.09, -0.61], [0.07, -0.5], [0.02, -0.44]], { q: far ? 0.5 : 1, seg: 16 }));
  if (!far) bone(T(BELL), rod([[0, -0.44, 0], [0, -0.6, 0], [0, -0.74, 0]], 0.012, 0.03, 10));
  if (!far) chit(WRAP, sweep([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map((j) => [Math.cos(j * 1.57) * (0.05 + j * 0.0015), -0.66 - j * 0.008, Math.sin(j * 1.57) * (0.05 + j * 0.0015)]), 0.016, { radial: 5, segs: 26, cap: true }));
  // --- 4: the pane's frame: four thin bones about a dark lantern of glass, at her left, clear of her
  const Y = new THREE.Matrix4().makeRotationY(PANE_YAW).setPosition(...PANE_AT), w = PW + 0.02, h = PH + 0.02;
  const corner = [[-w, h, 0], [w * 0.96, h * 1.04, 0], [w, -h, 0], [-w * 1.03, -h * 0.97, 0]];
  for (let j = 0; j < 4; j++) bone(T(PANE), longBone(corner[j], corner[(j + 1) % 4], { q: far ? 0.45 : 0.7, r: 0.013, ends: 1.8, seed: 50 + j, segs: 4, radial: 7 }).applyMatrix4(Y));
  bone(T(PANE), rod([[0, 0, 0], [0.12, -0.02, -0.06], [PANE_AT[0], PANE_AT[1] + h + 0.01, PANE_AT[2]]], 0.026, 0.016, 10));
  // --- 5: the bander: an open clamp that comes to her right sleeve, its stack of bracelets on the stem
  bone(T(BAND), rod([[0, 0, 0], [0.03, -0.3, -0.03], [-0.12, -0.46, -0.06], [-0.34, -0.47, -0.08]], 0.03, 0.018, 12));
  for (const s of [-1, 1]) bone(T(BAND), ribBand([0.1, 0.8, 1.6, 2.35].map((a) => [-0.52 + Math.cos(a) * 0.135, -0.47, -0.08 + s * Math.sin(a) * 0.135]), 0.02, { q: far ? q : 0.75, segs: 24, radial: 6, tip: 0.35, up: [0, 1, 0], keelSide: s }));
  if (!far) for (let j = 0; j < 7; j++) chit(T(BAND), sweep(pathArc([0.012 + j * 0.002, -0.1 - j * 0.03, -0.012 - j * 0.002], 0.056, 0, TAU, 12), 0.011, { closed: true, radial: 5, segs: 34 }));
  // --- the pawl, hung from the mast over the teeth: a hooked claw
  bone(PAWL, ribBand([[-0.34, 0.2, 0.02], [-0.16, 0.24, 0], [0.0, 0.14, 0], [0.03, 0, 0]], 0.036, { q: far ? q : 0.8, segs: 16, radial: 7, tip: 0.3, up: [0, 0, 1] }));
  return { bone: mergeX(B), chitin: C.length ? mergeX(C) : null };
}
// what the pane shows, lines of light: a back's row of bones, ribs, collar and arm bones, the two trees of the lungs, the
// great vessels. No surface, no outline, no head: a chart of works, not of her
function chart() {
  const out = [], ln = (p, r = 0.0024) => out.push(sweep(p, r, { radial: 3, segs: 30 }));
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
  for (let i = 0; i < 5; i++) { const z = -0.14 - i * 0.045; out.push(sweep([[-0.4 + i * 0.012, -0.83, z], [-0.17, -0.72, z], [-0.06, -0.56, z], [-0.045, -0.3, z], [-0.04, -0.14, z]], 0.0085, { radial: 6, segs: 13, aR: true, aK: i, cap: true })); }
  return mergeX(out);
}
function shapes(g) {
  if (g.carArm) return;
  const a = armBones(1), f = armBones(0.45);
  g.carArm = a.bone; g.carArmC = a.chitin; g.carArmFar = f.bone;
  g.carChart = chart(); g.carBlood = threads();
  g.carPane = new THREE.PlaneGeometry(PW * 2, PH * 2, 1, 1).applyMatrix4(new THREE.Matrix4().makeRotationY(PANE_YAW).setPosition(...PANE_AT));
  g.carBead = new THREE.SphereGeometry(1, 8, 6);
}

// a piece's matrix: from a to b along +y, its -z (the blades' side) turned away from `out`. Only fields read and written.
const _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3();
function lay(M, a, b, out) {
  _y.subVectors(b, a).normalize();
  _x.crossVectors(out, _y).normalize(); _z.crossVectors(_x, _y);
  M.makeBasis(_x, _y, _z);
  M.elements[12] = a.x; M.elements[13] = a.y; M.elements[14] = a.z;
}
const AMBER = rawCol(1.0, 0.5, 0.08), EMBER = rawCol(1.0, 0.16, 0.04), ONE = new THREE.Vector3(1, 1, 1);
const NBEAD = 16, CORDS = 12;
const WRIST = [new THREE.Vector3(-0.338, 0.79, -0.035), new THREE.Vector3(0.338, 0.79, -0.035)];       // a bracelet with nobody's model to follow

const KIND = {
  tier: 'hero', deck: 1, at: [0, 2.2, 0], far: true,
  seats: Array.from({ length: N }, (_, k) => { const c = Math.cos(k * STEP), s = Math.sin(k * STEP); return [R * c, TOP, R * s, Math.atan2(-c, -s)]; }),
  pose: 'carousel', carried: true,
  standin: { on: 'endure', off: 'watch', night: 'doze', mix: [['talk', 0.15], ['despair', 0.1], ['watch', 0.2]] },
  demo: { st: { k: 0, tq: 0.9, act: 63, mute: 0, pane: 1, jam: 0, lock: 0 }, st2: { k: 1, tq: 0.9, act: 63, mute: 0, pane: 1, jam: 0, lock: 0 }, occ: 6 },
  reads: ['k', 'tq', 'act', 'mute', 'pane', 'jam', 'lock'],
  budget: { draws: 14, drawsFar: 4, tris: 30000, verts: 32000 },
  view: [2.3, 9.5, 0.2, 0.55, 2.4], detail: [0, 1.5, -2.6, 3.0, 0.45, 0.1], cam: [10, 3, -0.15],
  beacons: [[0, 4.8, 0, 1.4, 'glow'], [0, 0.5, 0, 1.0, 'glow']],
  pick: [[-3.05, 0, -3.05, 3.05, 0.35, 3.05], [-0.8, 0.3, -0.8, 0.8, 5.2, 0.8]],
  service: { receive: ['guide', [0, 0.9, -2.9]], turn: ['crank', [0.9, 1.0, 0]], restart: ['lever', [0.75, 0.7, 0]], unjam: ['lever', [0.75, 0.6, 0]],
    service: ['probe', [0.4, 1.0, -2.6], 'wand'], collect: ['probe', [0.9, 1.1, -0.2], 'wand'], _: ['probe', [0.75, 0.8, 0], 'wand'] },
  sound: { r: 18 },

  parts(q) {
    const far = q < 0.7, qb = far ? q : 0.75, bone = [], chitin = far ? bone : [], glow = [], wb = [], wc = far ? wb : [];
    // ---- what never turns. The mast: a column of vertebrae with its discs and its ligament, grown out of the floor
    if (far) bone.push(sweep(MAST, (t) => 0.2 - 0.06 * t, { radial: 6, segs: 6, knot: 0.35, q: 1 }));
    else {
      const m = spineColumn(MAST, { q: 0.72, pitch: 0.29, scale: (t) => 1.5 - 0.5 * t, vert: { r: 0.125, h: 0.17, proc: 0.2, trans: 0.12 }, back: [0, 0, 1] });
      bone.push(m.bone); chitin.push(m.discs, m.ligament);
    }
    bone.push(rootFlare([0, 0.3, 0], [0, 1, 0], 0.19, { q: qb, seed: 5, spread: 2.1, h: 0.62, roots: 0 }));
    // the crown the six arms hang from: a knot, a skirt of bands over it, and a tail of the same bands curling up and back
    bone.push(boneKnot([0, SH_Y, 0], 0.32, { q: qb, seed: 8, sy: 0.7 }));
    chitin.push(carapace([[0, SH_Y + 0.02, 0], [0.02, SH_Y + 0.3, 0.05], [0.1, SH_Y + 0.62, 0.2], [0.24, SH_Y + 0.82, 0.48], [0.34, SH_Y + 0.8, 0.8]], (t) => 0.31 - 0.27 * t, { q: far ? 0.4 : 0.9, n: far ? 5 : 9, keel: 0.35 }));
    if (!far) {
      for (let i = 0; i < 6; i++) bone.push(boneKnot([Math.cos(i * STEP) * SH_R, SH_Y, Math.sin(i * STEP) * SH_R], 0.13, { q: 0.7, seed: 60 + i }));
      // the feed: a bundle of cords up one side of the mast only, bound and clamped
      const c = cableBundle([[0.3, 0.45, 0.2], [0.27, 1.3, 0.24], [0.2, 2.5, 0.42], [0.18, 3.6, 0.36], [0.16, 4.45, 0.16]], { n: 4, r: 0.06, bindEvery: 0.9, clampEvery: 1.6, q: 0.7 });
      chitin.push(c.strands, c.binds); if (c.clamps) bone.push(c.clamps);
    }
    // the bed the disc turns in: a low ring, and the roots that hold it, creeping out over the floor
    chitin.push(latheX([[3.36, 0], [3.3, 0.06], [3.16, 0.1], [3.08, 0.13], [2.92, 0.13], [2.8, 0.08], [0.6, 0.08]], { q: far ? 0.6 : 1, seg: 60 }));
    const rnd = [0.1, 0.75, 1.25, 1.95, 2.6, 3.15, 3.9, 4.35, 5.05, 5.7];
    rnd.forEach((a, i) => {
      if (far && i % 2) return;
      const at = (r, d, y) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r], w = [0.07, 0.05, 0.09, 0.055][i % 4], s = i % 2 ? 1 : -1;
      chitin.push(sweep([at(3.08, 0, 0.12), at(3.24, 0.03 * s, 0.13), at(3.42, 0.09 * s, 0.06), at(3.56 + 0.05 * (i % 3), 0.18 * s, 0.0)], (t) => w * (1 - 0.8 * t), { radial: 6, segs: 12, cap: true, q: far ? 0.6 : 1 }));
    });
    // the line shaft's end, out of the floor and in under the disc: ringed cartilage, dark
    const sh = conduit([[2.4, 0.0, 2.62], [2.55, 0.16, 2.42], [2.35, 0.2, 2.1], [2.05, 0.12, 1.8]], 0.12, { q: far ? 0.3 : 0.7, collarEvery: 0.42, ribs: 8, seed: 3 });
    chitin.push(sh.sheath); bone.push(sh.collars);
    // one seam of light, under the rim
    glow.push(sweep(pathArc([0, 0.155, 0], 3.03, 0, TAU, 40), 0.012, { q: 1, closed: true, radial: 3, nseg: far ? 40 : 84 }));

    // ---- the wheel. A thin dark body, three rings of scales lapped outward on it, a rim of knuckled bone
    wc.push(latheX([[0.4, 0.2], [2.98, 0.2], [DISC, 0.25], [2.96, 0.285], [0.4, 0.27]], { q: far ? 0.7 : 1, seg: 60 }));
    const rings = far ? [[0.6, 1.9, 10], [1.8, 3.0, 14]] : [[0.62, 1.34, 14], [1.22, 2.12, 20], [2.0, 2.98, 26]];
    rings.forEach(([r0, r1, n], j) => {
      for (let i = 0; i < n; i++) {
        const w = TAU / n, a0 = (i + (j % 2) * 0.5) * w, d = 0.006 * Math.sin(i * 2.4 + j), rr = r1 + 0.03 * Math.sin(i * 1.7 + j * 2);
        const g = latheX([[r0, 0.272], [(r0 + rr) / 2, 0.296 + d], [rr - 0.05, 0.3 + d], [rr, 0.282]], { q: 1, seg: far ? 2 : 3, arc: w * 0.94, a0 });
        (j === 2 && i === 7 ? wb : wc).push(g);                // (one scale was lost, and grew again pale)
      }
    });
    wb.push(sweep(pathArc([0, 0.25, 0], DISC, 0, TAU, 36), 0.036, { q: 1, closed: true, radial: far ? 4 : 6, nseg: far ? 48 : 108, knot: far ? 0 : 0.35 }));
    // six ribs across the disc, between the plates, their heads under the hub
    wb.push(...around(6, (i, a) => ribBand([[0.55, 0.36, 0], [1.1, 0.4, 0.05], [2.1, 0.34, 0.08], [3.02, 0.27, 0]], 0.062, { q: qb, segs: 6, radial: 6, tip: 0.45, up: [0, 1, 0], aK: i }).rotateY(-Math.PI / 6)));
    // the hub: a waisted collar, the ratchet's teeth round it (three worn short), the capstan's two spars and their struts
    wc.push(latheX([[0.86, 0.29], [0.74, 0.33], [0.6, 0.42], [0.57, 0.5], [0.6, 0.6], [0.53, 0.66], [0.44, 0.64]], { q: far ? 0.5 : 1, seg: 30 }));
    if (!far) for (let i = 0; i < TEETH; i++) {
      const a = i / TEETH * TAU, w = i === 5 || i === 6 || i === 21 ? 0.45 : 1, at = (r, d, y) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r];
      wb.push(sweep([at(0.58, 0, 0.55), at(HUB + 0.05 * w, 0.03, 0.56), at(HUB + 0.11 * w, 0.1, 0.55)], (t) => 0.034 * (1 - 0.8 * t), { radial: 4, nseg: 2, cap: true }));
    } else wb.push(latheX([[0.58, 0.51], [0.71, 0.55], [0.58, 0.59]], { q: 1, seg: 18 }));
    for (const s of [0, 1]) {
      const a = Math.PI / 6 + s * Math.PI, at = (r, d, y) => [Math.cos(a) * r - Math.sin(a) * d, y, Math.sin(a) * r + Math.cos(a) * d];
      wb.push(ribBand([at(0.55, 0, 0.5), at(0.72, 0, 0.72), at(0.8, 0, 0.95), at(0.9, 0, 1.0)], 0.04, { q: qb, segs: 14, radial: 6, tip: 0.8, up: [0, 1, 0] }));
      if (!far) wb.push(longBone(at(0.86, -0.42, 1.0), at(0.92, 0.42, 1.01), { q: 0.7, r: 0.026, seed: 70 + s, ends: 1.6, segs: 6 }));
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
    v.work = six((i) => st2dev(v.base0 + i * STEP, WORK[i], V()));
    v.rest = six((i) => st2dev(v.base0 + i * STEP, REST[i], V()));
    v.tip = six((i) => V().copy(v.rest[i])); v.elb = six(() => V());
    v.level = six((i) => plateM(v.base0 + i * STEP, 0, 0));    // (an instrument hangs level, turned as the woman under it)
    v.tilt = new THREE.Matrix4(); v.m = new THREE.Matrix4(); v.q = new THREE.Quaternion(); v.a = V(); v.b = V(); v.p = V(); v.scl = V();
    // the pawl over the teeth, at the near side of the hub; its swing is about the hoop it hangs from
    v.pawlAt = V().set(Math.cos(-0.6) * 0.72, 0.6, Math.sin(-0.6) * 0.72); v.pawlM = new THREE.Matrix4().makeRotationY(0.6).setPosition(v.pawlAt);
    // the lancets' threads and the pane ride on their arms' tips
    v.cup = new THREE.Group(); v.cup.matrixAutoUpdate = false; near.add(v.cup);
    const w = FLUIDS.blood;
    v.blood = { uLL: dev.u.uLL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 0.01, uFlow: 0.15, uBub: 0.05, uI: 0.01, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.9 };
    D._mesh(S.g.carBlood, S.m.fluid, v.blood, v.cup);
    v.pane = new THREE.Group(); v.pane.matrixAutoUpdate = false; near.add(v.pane);
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.03, 0.09, 0.07), uAlpha: 0.42 };
    D._mesh(S.g.carPane, S.m.glassF, v.glassDv, v.pane).renderOrder = 9;
    v.chartDv = { uColor: dev.u.uGlowC, uI: 0.01 };
    D._mesh(S.g.carChart, S.m.glow, v.chartDv, v.pane).renderOrder = 11;
    // beads of light, coloured each: one an instrument, the dish, the heart, two at the pawl, one a plate
    v.beadDv = { uColor: rawCol(1, 1, 1), uI: 1.0 };
    v.beads = D._inst(S.g.carBead, S.m.glow, v.beadDv, NBEAD, near, true); v.beads.renderOrder = 11;
    v.beadK = new Float32Array(NBEAD).fill(0.01);
    // the bracelets, and the arms' sinews (world space)
    v.cuffs = D._inst(S.g.openCyl, S.m.chitin, dev.u, 2 * N, v.att);
    v.cord = D._flex(CORDS, 6, 4, S.m.sinew, dev.u, v.att);
    v.shut = new Float32Array(N).fill(0.01); v.un = new Float32Array(N).fill(0.01); v.pts6 = six(() => ({ pts: null }));
    v.wristW = [V(), V()]; v.up = V().set(0, 1, 0);
    v.s = { ang: 0.01, from: 0.01, to: 0.01, u: 1.01, dur: 1.21, wait: 0.01, fill: 0.01, ring: 0.01, bell: 0.01, pawl: 0.01, jam: 0.01, wrap: 0.01, kick: 0.01, heart: 0.01, sag: 0.01 };
    v.s.ang = v.s.from = v.s.to = 1e-9;
    v.k = ((dev.st.k | 0) % 6 + 6) % 6;                        // (first seen already turned: it stands there, it does not swing there)
    v.s.ang = v.s.from = v.s.to = v.k * STEP + 1e-9;
    v.tooth = 0; v.heard = 0; v.stop = 0; v.stopped = 0; v.mark = 0;
    for (let i = 0; i < N; i++) if ((dev.st.act | 0) >> i & 1) v.un[i] = 0.99;
    v.wheel.rotation.y = -(v.base0 + v.s.ang);
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, pw = dev.pwK, jam = st.jam ? 1 : 0, lock = st.lock ? 1 : 0;
    // 1. the swing. A new k: the arms draw back first, then the disc goes round sixty degrees and stops hard - a creep,
    //    even and slow, when a Keeper turns it
    const k = ((st.k | 0) % 6 + 6) % 6;
    if (k !== v.k) {
      s.to += ((k - v.k + 6) % 6) * STEP; s.from = s.ang; s.u = 1e-9; s.wait = 0.55;
      s.dur = st.tq >= 0.3 ? 1.2 : 3.6; v.k = k; v.mark = 1;
    }
    let settle = 0;
    if (s.wait > 0) s.wait -= dt;
    else if (v.mark) {
      s.u += dt / s.dur;
      const u = s.u < 1 ? s.u : 1;
      s.ang = s.from + (s.to - s.from) * (s.dur > 2 ? u * u * (3 - 2 * u) : 1 - (1 - u) * (1 - u) * (1 - u));
      if (u >= 1) {                                            // (the stop: it rocks against the pawl, and is still)
        const t = (s.u - 1) * s.dur;
        if (v.stop === v.stopped) v.stop++;
        settle = 0.022 * Math.exp(-4 * t) * Math.sin(TAU * 1.6 * t);
        if (t > 1.6) { v.mark = 0; s.to %= TAU; s.ang = s.from = s.to; v.stopped = v.stop; }
      }
    }
    v.turn = s.ang + settle;
    v.wheel.rotation.y = -(v.base0 + v.turn);
    v.tooth = Math.floor(s.ang * TEETH / TAU);
    const moving = v.mark && s.wait <= 0 && s.u < 1 ? 1 : 0, going = v.mark && s.u < 1 ? 1 : 0;
    // 2. the eased state
    s.jam += (jam - s.jam) * (1 - Math.exp(-dt * 6)); s.kick *= Math.exp(-dt * 4);
    s.sag += ((1 - pw) - s.sag) * (1 - Math.exp(-dt * 0.8));
    s.wrap += ((st.mute ? 1 : 0) - s.wrap) * (1 - Math.exp(-dt * 5));
    const act = going || jam ? 0 : st.act | 0;
    s.fill += (((act >> LANCET & 1) && v.un[LANCET] > 0.9 ? 1 : 0) - s.fill > 0 ? dt / 8 : -dt * 0.9);
    if (s.fill < 0.001) s.fill = 0.001; else if (s.fill > 0.92) s.fill = 0.92;
    s.ring += (((act >> BELL & 1) ? 0.42 : 0.03) - s.ring) * (1 - Math.exp(-dt * 0.9));
    if (s.kick > 0.5) s.ring = Math.max(s.ring, 0.62);
    s.bell = (s.bell + dt * TAU * 0.5) % TAU;
    pulseStep(dev, 0.3, f);
    // 3. the arms: base, elbow and tip of each; then its pieces' matrices
    const B = v.bones;
    for (let i = 0; i < N; i++) {
      const want = act >> i & 1, r = want ? dt / 2.0 : dt / 0.5;
      let u = v.un[i] + (want ? r : -r);
      u = u < 0.0001 ? 0.0001 : u > 0.9999 ? 0.9999 : u;
      v.un[i] = u;
      const e = u * u * (3 - 2 * u), tip = v.tip[i], a = v.rest[i], b = v.work[i], br = Math.sin(f.t * TAU * 0.12 + i * 1.9);
      tip.x = a.x + (b.x - a.x) * e; tip.z = a.z + (b.z - a.z) * e;
      tip.y = a.y + (b.y - a.y) * e * e + (0.045 * br * pw - 0.38 * s.sag - 0.06 * s.kick) * (1 - e) + 0.006 * br;
      D._ik(v.sh[i], tip, L1, L2, v.pole[i], v.elb[i]);
      lay(B[i], v.sh[i], v.elb[i], v.out[i]); lay(B[6 + i], v.elb[i], tip, v.out[i]);
      const M = B[12 + i]; M.copy(v.level[i]);
      if (i === BELL) { v.tilt.makeRotationZ(s.ring * Math.sin(s.bell)); M.multiply(v.tilt); }
      M.elements[12] = tip.x; M.elements[13] = tip.y; M.elements[14] = tip.z;
    }
    // the pawl: it rides over the teeth as they pass, drops and holds; wedged, it stands up out of them
    const ride = moving ? Math.abs(Math.sin(s.ang * TEETH / 2)) * 0.25 : 0;
    s.pawl += ((lock ? -0.12 : 0.02) + ride + 0.3 * s.jam - s.pawl) * (1 - Math.exp(-dt * 30));
    v.tilt.makeRotationZ(s.pawl + 0.01 * s.jam * pw * Math.sin(f.t * 29)); B[PAWL].copy(v.pawlM).multiply(v.tilt);
    v.scl.setScalar(s.wrap < 0.002 ? 0.0001 : s.wrap); B[WRAP].copy(B[12 + BELL]).scale(v.scl);
    v.armDv.uGlowI = dev.u.uGlowI;
    const gd = v.gdv;
    if (gd) gd.uI += glowStep((0.42 + 0.3 * moving + 0.05 * Math.sin(dev.ph)) * (1 - 0.6 * s.jam) * dev.glowK - gd.uI);
    if (!f.full) return;

    // 4. near: the threads fill, the pane's chart beats, the beads, the bracelets, the sinews
    v.cup.matrix.copy(B[12 + LANCET]); v.cup.matrixWorldNeedsUpdate = true;
    v.pane.matrix.copy(B[12 + PANE]); v.pane.matrixWorldNeedsUpdate = true;
    v.blood.uLevel = s.fill; v.blood.uI += glowStep(0.35 * dev.glowK - v.blood.uI);
    const show = st.pane && v.un[PANE] > 0.6 ? 1 : 0;
    s.heart = (s.heart + dt * TAU * 1.1) % TAU;
    const beat = Math.max(0, Math.sin(s.heart)), beat2 = beat * beat * beat;
    v.chartDv.uI += glowStep(show * (0.85 + 0.1 * beat2) * dev.glowK - v.chartDv.uI);
    v.glassDv.uAlpha = 0.42 + 0.2 * show;
    const glowC = dev.u.uGlowC, bk = v.beadK, col = D._col, M = v.m, q = v.q, wristPts = WRIST;
    for (let i = 0; i < NBEAD; i++) {
      let want = 0;
      const p = v.p, z = v.scl;
      q.identity(); z.setScalar(0.014);
      if (i < N) {                                              // an instrument at work
        p.set(0.045, 0.0, 0.045).applyMatrix4(B[12 + i]); want = 0.15 + 0.9 * v.un[i];
      } else if (i < 12) {                                      // a plate with somebody on it: at the rim, before her feet
        const a = v.base0 + v.turn + (i - 6) * STEP; p.set(Math.cos(a) * 2.985, 0.315, Math.sin(a) * 2.985); z.y = 0.007; z.x = z.z = 0.026; want = f.occ[i - 6] || (dev.occ && dev.occ[i - 6]) ? 0.9 : 0.12;
      } else if (i === 12) { p.set(0, -0.158, -0.12).applyMatrix4(B[12 + WEIGH]); z.x = z.z = 0.105; z.y = 0.006; want = 0.75 * v.un[WEIGH]; }
      else if (i === 13) { p.set(PANE_AT[0] + 0.012, PANE_AT[1] + 0.09, PANE_AT[2]).applyMatrix4(B[12 + PANE]); z.setScalar(0.019 + 0.006 * beat2); z.y *= 1.25; want = show * (0.85 + 0.5 * beat2); }
      else { p.copy(v.pawlAt); p.y += 0.13; p.x += (i - 14.5) * 0.09; want = Math.max(lock ? 0.9 : 0.1, 1.1 * s.jam); }
      bk[i] += glowStep(want * dev.glowK - bk[i]);
      M.compose(p, q, z); v.beads.setMatrixAt(i, M);
      if (i === 13) col.setRGB(1.0, 0.13, 0.08); else if (i > 13 && s.jam > 0.4) col.copy(EMBER); else if (i > 13 && lock) col.copy(AMBER); else col.copy(glowC);
      col.r *= bk[i]; col.g *= bk[i]; col.b *= bk[i];
      v.beads.setColorAt(i, col);
    }
    v.beads.instanceMatrix.needsUpdate = v.beads.instanceColor.needsUpdate = true;
    // the bracelets follow her wrists where her model is here; with nobody there they hang open from the brackets
    for (let i = 0; i < N; i++) {
      const m = D._model(f.occ[i]), held = f.occ[i] || (dev.occ && dev.occ[i]) ? 1 : 0;
      v.shut[i] += (held - v.shut[i]) * (1 - Math.exp(-dt * 5));
      const pts = m ? D._cuffPoints(m, v.pts6[i]) : null, a = v.base0 + v.turn + i * STEP, c = Math.cos(a), n = Math.sin(a);
      for (let j = 0; j < 2; j++) {
        const p = v.wristW[j], w = wristPts[j], z = v.scl;
        if (pts) { p.copy(pts[j].pos); q.copy(pts[j].quat); z.x = z.z = pts[j].r + 0.008; }
        else {
          const x = w.x + (j ? 0.09 : -0.09) * (1 - v.shut[i]), rr = R - w.z;
          p.x = c * rr - n * x; p.y = TOP + w.y; p.z = n * rr + c * x;
          D._toWorld(dev, p);
          q.setFromAxisAngle(v.out[0], (1 - v.shut[i]) * (j ? 0.5 : -0.5)); z.x = z.z = 0.066;
        }
        z.y = 0.05;
        M.compose(p, q, z); v.cuffs.setMatrixAt(2 * i + j, M);
      }
    }
    v.cuffs.instanceMatrix.needsUpdate = true;
    const T = v.cord;
    for (let i = 0; i < N; i++) {                               // (a sinew over each elbow: slack folded, drawn straight at work)
      const a = v.a, b = v.b, o = v.out[i];
      a.copy(v.sh[i]); a.y += 0.12; b.copy(v.elb[i]); b.y += 0.13; D._toWorld(dev, a); D._toWorld(dev, b);
      if (v.un[i] > 0.5) T.set(2 * i, a, b, 0.05, 0.012); else T.set(2 * i, a, b, 0.12, 0.012);
      a.copy(v.tip[i]); a.x -= o.x * 0.07; a.z -= o.z * 0.07; a.y += 0.12; D._toWorld(dev, a);
      if (v.un[i] > 0.5) T.set(2 * i + 1, b, a, 0.06, 0.009); else T.set(2 * i + 1, b, a, 0.16, 0.009);
    }
    T.commit();
  },

  // the plate of slot s where the wheel has it this frame: the live woman and her stand-in both ride it
  slotFrame(D, dev, s, out) {
    const v = dev.vis, a = v && Number.isFinite(v.turn) ? v.base0 + v.turn + s * STEP : s * STEP + ((dev.st.k | 0) % 6) * STEP;
    const c = Math.cos(a), n = Math.sin(a);
    out.p.set(R * c, TOP, R * n); D._toWorld(dev, out.p);
    out.yaw = dev.yaw + Math.atan2(-c, -n);
  },
  hx(D, dev, v, s, out) {
    const i = (s + v.k) % 6;
    out.st = v.un[i] > 0.5 ? i + 1 : 0;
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
  dev.snd.gain.gain.setTargetAtTime((go ? (v.s.dur > 2 ? 0.085 : 0.06) : 0.008 * dev.pwK) * k, c.currentTime, go ? 0.08 : 0.3);
  const e = au.vol.effects;
  if (!v || !(e > 0.01)) return;
  if (v.tooth !== v.heard) { v.heard = v.tooth; if (go) au._burst(820, 0.045, 0.09 * k / e, 5); }
  if (v.stop !== v.knock) { if (v.knock !== undefined) au._burst(150, 0.16, 0.2 * k / e, 1.4); v.knock = v.stop; }
}

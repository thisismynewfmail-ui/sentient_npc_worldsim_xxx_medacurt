// kind_mimic.js - the Mimic Glass (docs/hollow-kinds/mimic.md, CLIENT 6.9): two spines rise out of the floor either side of
// a tall oval of dark glass, bend together over it and meet in a knot, as a pair of arms would round a mirror. Blades of
// chitin stand out of them and curl toward the seat, a pair of wings that never close. Over the knot two horns hold the
// drum. Before the glass a rib-backed chair, its rests with open cuffs; behind the glass the Mask's stool.
//
// WHAT EACH PART SHOWS: the veil - somebody is being recorded (it hangs off her face by VEIL_GAP and touches nothing; lifted,
// or with nobody there, it is drawn up to the crown); the drum's turning and the length of its lit spiral - how much of her
// face is on it (st.rec), the spiral in dashes - the reel is spoiled (st.spoil); the face of threads in the glass - what it
// has learnt so far, an even, empty face, gone when a Mask sits there itself (st.mask); the pleated lids - the glass is
// covered (st.cov); the seams of light - the booth's dimmer (st.dim) and the deck's power.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, withAttr, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, ribBand, longBone, vertebralArch,
  filaments, seatGeo } from './biomech.js';
import { TAU } from './anchors.js';
import { REST } from './pose_mimic.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
export const VEIL_GAP = 0.11;                      // the veil's nearest thread to her face (never under 0.08)
const SEAT_Y = 0.46;                               // dev_mimic.SEAT_Y, poses SEATS.chair
const OVAL = { y: 1.2, z: -0.96, a: 0.5, b: 0.92 };              // the glass
const COL = [[0.44, -0.02, -1.0], [0.6, 0.46, -1.0], [0.67, 1.12, -1.02], [0.56, 1.76, -1.05], [0.3, 2.16, -1.1], [0, 2.3, -1.14]];
const ARCH = [...COL, ...COL.slice(0, -1).reverse().map((p) => [-p[0], p[1], p[2]])];
const DRUM = [0, 2.38, -1.46], DRUM_R = 0.2, DRUM_L = 0.78;      // its axle along x
const CRANK = [0.5, 1.0, -1.6];                    // the Wright's crank (service row below)
const MASK_Z = -2.0;                               // the Mask's seat: the middle of dev.mask_seat's cell
const LID_X = 0.64, FACE_Y = 1.36;                 // the lids fold away at the spines; her eyes' height, and the face of threads'
const REST_X = REST.x, REST_Y = SEAT_Y + REST.y - 0.075;             // the rests' tops: under her wrists (pose_mimic.js puts them there)
const HEAD_FRONT = -4.5;                           // the front of her face in the head joint's frame, skin pixels
const TURNS = 8;

const COLC = new THREE.CatmullRomCurve3(COL.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
// the spine's point at height y (the right one; s mirrors it)
function atY(y, s = 1) {
  let a = 0, b = 1;
  for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (COLC.getPoint(m).y < y) a = m; else b = m; }
  const p = COLC.getPoint((a + b) / 2);
  return [p.x * s, p.y, p.z];
}
const oval = (k, a) => [Math.cos(a) * OVAL.a * k, OVAL.y + Math.sin(a) * OVAL.b * k, OVAL.z];

// the wings: five blades a side, rooted in the spine, out, forward and down at the tip; no two alike
const BLADES = [];
for (const s of [1, -1]) {
  [[0.42, 0.21, 0.52, -0.02, 0.1], [0.78, 0.25, 0.66, 0.03, 0.125], [1.14, 0.27, 0.74, 0.05, 0.13], [1.5, 0.3, 0.66, 0.02, 0.12], [1.84, 0.34, 0.5, -0.04, 0.1]].forEach(([y, out, fwd, rise, w], i) => {
    const p = atY(y, s), k = s > 0 ? 1 : 0.95, X = Math.min(0.96, Math.abs(p[0]) + out * k) * s;
    BLADES.push({ s, w, i, path: [[p[0] * 0.97, p[1], p[2] + 0.02], [p[0] + (X - p[0]) * 0.72, y + rise + 0.05, p[2] + fwd * 0.16], [X, y + rise + 0.03, p[2] + fwd * 0.55], [X - s * 0.07, y + rise - 0.07, p[2] + fwd * 0.88], [X - s * 0.16, y + rise - 0.19, p[2] + fwd]] });
  });
}

// a ring of bone round a root, where it bends (a collar of 40 triangles)
const boneClampLite = (at, R) => sweep(pathArc(at, R, 0, TAU, 9), 0.013, { closed: true, radial: 3, segs: 24 }).applyMatrix4(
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
// the face of threads: level lines, each lifted where the face stands out; the index runs from the middle line outward, so a
// draw range that grows fills the face in from the eyes to the edges
function threads(n = 28, m = 32) {
  const pos = [], nor = [], uv = [], idx = [], rows = [];
  for (let i = 0; i < n; i++) {
    const y = -0.98 + 1.96 * i / (n - 1), own = [];
    let last = -1;
    for (let j = 0; j <= m; j++) {
      const x = -1 + 2 * j / m, d = relief(x, y);
      if (d < 0) { last = -1; continue; }
      const px = x * 0.21, py = FACE_Y + y * 0.31 + d * 0.075, pz = d * 0.1, w = 0.0014 + 0.0022 * d, b = pos.length / 3;
      pos.push(px, py - w, pz, px, py + w, pz); nor.push(0, 0, 1, 0, 0, 1); uv.push(0.5, 0.5, 0.5, 0.5);
      if (last >= 0) own.push(last, b, b + 1, last, b + 1, last + 1);
      last = b;
    }
    rows.push([Math.abs(y - 0.12), own]);
  }
  rows.sort((a, b) => a[0] - b[0]);
  for (const r of rows) for (const k of r[1]) idx.push(k);
  return geo(pos, nor, uv, idx);
}
// the reel: a lit ribbon wound round the drum's axle, TURNS turns, lying on its surface; dashed: with pieces missing
function spiral(dashed) {
  const pos = [], nor = [], uv = [], idx = [], per = 18, N = TURNS * per, r = DRUM_R + 0.012, L = DRUM_L - 0.14, w = 0.017;
  for (let i = 0; i <= N; i++) {
    const a = i / per * TAU, x = -L / 2 + L * i / N, c = Math.cos(a), s = Math.sin(a);
    pos.push(x - w, c * r, s * r, x + w, c * r, s * r); nor.push(0, c, s, 0, c, s); uv.push(0.5, 0.5, 0.5, 0.5);
    if (i < N && !(dashed && (i * 7) % 11 < 5)) { const k = i * 2; idx.push(k, k + 1, k + 3, k, k + 3, k + 2); }
  }
  return geo(pos, nor, uv, idx);
}
// a sheet of glass, domed a little toward her
function pane() {
  const pos = [], nor = [], uv = [], idx = [], R = 5, A = 32;
  for (let i = 0; i <= R; i++) for (let j = 0; j <= A; j++) {
    const k = i / R * 0.985, p = oval(k, j / A * TAU), n = new THREE.Vector3((p[0]) * 0.55, (p[1] - OVAL.y) * 0.22, 1).normalize();
    pos.push(p[0], p[1], p[2] + 0.05 * (1 - k * k)); nor.push(n.x, n.y, n.z); uv.push(p[0], p[1]);
    if (i < R && j < A) { const a = i * (A + 1) + j, b = a + A + 1; idx.push(a, b, b + 1, a, b + 1, a + 1); }
  }
  return geo(pos, nor, uv, idx);
}
// one lid: half the oval in upright pleats, its outer edge at x = 0 (the hinge) and its body toward -x; a thin closed shell.
// The other lid is the same turned half round about z, so the shape is even above and below its middle
function lid() {
  const pos = [], nor = [], uv = [], idx = [], U = 11, V = 6, b = OVAL.b + 0.05;
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= U; i++) for (let j = 0; j <= V; j++) {
      const v = -1 + 2 * j / V, wide = 0.58 * Math.sqrt(Math.max(0, 1 - v * v * 0.97)) + 0.06, u = i / U, x = -LID_X + wide * (1 - u) * 1.0 - 0.012 * (1 - u);
      const pl = Math.abs(Math.sin(u * Math.PI * 5.5)), sl = Math.cos(u * Math.PI * 5.5) * Math.sign(Math.sin(u * Math.PI * 5.5) || 1);
      // (x from the hinge: u 0 at the middle of the glass, 1 at the hinge; the middle edge bows with the oval)
      pos.push(-(LID_X - 0.006) * (1 - u) * (0.72 + 0.28 * (wide / 0.64)), v * b * (0.985 - 0.02 * u), side * 0.007 + 0.03 * pl); void x;
      const n = new THREE.Vector3(-sl * 0.75, v * 0.12, 1).normalize().multiplyScalar(side);
      nor.push(n.x, n.y, n.z); uv.push(u * 0.6, v);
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
  g.mimicVeil = veilGeo(); g.mimicFace = threads(); g.mimicReel = spiral(false); g.mimicDash = spiral(true); g.mimicPane = pane(); g.mimicLid = lid();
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
for (let i = 0; i < 3; i++) { FROM.push(new THREE.Vector3((i - 1) * 0.075, 0.36, -0.1)); TO.push(new THREE.Vector3((i - 1) * 0.17, 2.41, -1.26)); }
const HOME = new THREE.Vector3(0, 1.74, -0.62);    // where the veil hangs with nobody under it: over the glass's brow
const Z_AXIS = new THREE.Vector3(0, 0, 1);

const KIND = {
  tier: 'standard', at: [0, 1.1, -0.9], far: true, batch: false,
  seats: [seat(0, SEAT_Y, 0)], pose: 'mimic',
  standin: { on: 'talk', off: 'watch', night: 'doze', mix: [['silence', 0.15], ['listen', 0.2]] },
  demo: { st: { rec: 0.55, cov: 0, dim: 0, spoil: 0, mask: 0, clue: 0 }, st2: { rec: 0.85, cov: 0, dim: 0.25, spoil: 1, mask: 0, clue: 0 }, occ: 1 },
  reads: ['rec', 'cov', 'dim', 'spoil', 'mask', 'clue'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.25, 4.3, 0.12, 2.35, 0.6], detail: [0.05, 1.32, -0.55, 1.75, 2.1, 0.08], cam: [4.4, 1.8, -0.12],
  beacons: [[0, OVAL.y, OVAL.z, 0.9, 'glow', (d) => (0.25 + 0.45 * c01(d.st.rec)) * (1 - 0.6 * c01(d.st.cov)) * d.glowK], [DRUM[0], DRUM[1], DRUM[2], 0.5, 'glow']],
  pick: [[-0.75, 0, -1.2, 0.75, 2.65, -0.7], [-0.45, 0, -0.4, 0.45, 1.3, 0.55], [-0.5, 2.1, -1.75, 0.5, 2.65, -1.1]],
  // (only at the drum's crank, behind the glass: no hand of theirs comes near her)
  service: { collect: ['crank', CRANK], uncover: ['lever', [0.72, 1.2, -1.2]], restart: ['probe', [0.62, 0.9, -1.3], 'wand'], _: ['probe', CRANK, 'wand'] },
  sound: { r: 10, fn: 'mimic' },
  ownGlow: true,

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], glow = [], qb = far ? q : 0.7;
    // the two spines and their knot: one arch, thinning upward, each vertebra riding on a dark cord
    if (far) bone.push(sweep(ARCH, (t) => 0.085 - 0.03 * Math.sin(Math.PI * t), { radial: 5, segs: 7, q: 1 }));
    else {
      bone.push(vertebralArch(ARCH, { q: 0.5, pitch: 0.3, scale: (t) => 1.25 - 0.42 * Math.sin(Math.PI * t), vert: { r: 0.075, h: 0.12, proc: 0.11, trans: 0.07, artic: false }, back: [0, 0, -1] }));
      chitin.push(sweep(ARCH, (t) => 0.06 - 0.02 * Math.sin(Math.PI * t), { radial: 6, segs: 6 }));
    }
    for (const s of [1, -1]) bone.push(rootFlare([s * 0.44, 0, -1.0], [0, 1, 0], 0.085, { q: far ? q : 0.55, seed: 5 + s, spread: 2.2, h: 0.24 }));
    bone.push(boneKnot([0, 2.3, -1.14], 0.085, { q: qb, seed: 8, sx: 1.4 }));
    // the glass's lip: a dark lid-like rim, a thin line of light in it
    const ring = []; for (let i = 0; i < 40; i++) ring.push(oval(1, i / 40 * TAU));
    chitin.push(sweep(ring, (t) => 0.034 + 0.008 * Math.sin(t * TAU * 9), { closed: true, radial: far ? 4 : 7, segs: far ? 6 : 9, profile: (a) => [Math.cos(a), 1.5 * Math.sin(a)] }));
    const seam = ring.map((p) => [p[0] * 0.945, OVAL.y + (p[1] - OVAL.y) * 0.968, p[2] + 0.028]);
    glow.push(sweep(seam, 0.0075, { closed: true, radial: 3, segs: far ? 6 : 11 }));
    for (const [y, k] of far ? [] : [[0.5, 0.36], [1.2, 0.5], [1.8, 0.39]]) for (const s of [1, -1]) {                       // the lip held by the spines
      const p = atY(y, s); bone.push(sweep([[p[0], p[1], p[2] + 0.02], [(p[0] + s * k) / 2, y - 0.012, OVAL.z], [s * k, y - 0.02, OVAL.z + 0.01]], (t) => 0.013 + 0.03 * (t - 0.5) ** 2, { radial: 5, segs: 14 }));
    }
    // the wings: blades of chitin, a pale rib along the back of each, a seam of light along its edge
    for (const b of BLADES) {
      const up = [0, 1, 0];
      chitin.push(ribBand(b.path, b.w, { q: far ? q : 0.8, segs: 9, k: 0.13, tip: 0.22, head: 0.5, keel: 0.5, keelSide: -b.s, twist: 0.25 * b.s, up, aK: b.i }));
      if (!far) {
        bone.push(sweep(b.path.map((p) => [p[0] + b.s * 0.02, p[1] + 0.004, p[2] - 0.006]), (t) => 0.018 * (1 - 0.75 * t), { radial: 4, segs: 6 }));
        glow.push(sweep(b.path.slice(1).map((p, j) => [p[0] - b.s * 0.012, p[1] - b.w * (0.74 - 0.17 * j), p[2] + 0.004]), 0.0035, { radial: 3, segs: 7 }));
        if (b.i % 2 === 0) chitin.push(tendonWrap(b.path, 0.02, 0.12, 0.034, { q: 0.3, turns: 1.6, a0: b.i }));
      }
    }
    // the drum over the knot: a ridged shell between two bone wheels, on two horns
    const shell = latheX([[0.03, -DRUM_L / 2], [DRUM_R * 0.93, -DRUM_L / 2 + 0.01], [DRUM_R, -DRUM_L / 2 + 0.05], [DRUM_R * 0.975, 0], [DRUM_R, DRUM_L / 2 - 0.05], [DRUM_R * 0.93, DRUM_L / 2 - 0.01], [0.03, DRUM_L / 2]], { q: far ? 0.5 : 0.8, seg: 22 });
    chitin.push(shell.rotateZ(Math.PI / 2).translate(...DRUM));
    for (const s of [1, -1]) {
      const X = s * (DRUM_L / 2 + 0.012), hub = [DRUM[0] + X, DRUM[1], DRUM[2]];
      bone.push(sweep(pathArc(hub, DRUM_R * 0.98, 0, TAU, 22, 'x'), 0.016, { closed: true, radial: far ? 3 : 5, segs: far ? 8 : 13 }), boneKnot([hub[0] + s * 0.015, hub[1], hub[2]], 0.042, { q: 0.45, seed: 12 + s }));
      if (!far) for (let k = 0; k < 5; k++) { const a = k / 5 * TAU + 0.3; bone.push(sweep([[hub[0], hub[1], hub[2]], [hub[0] + s * 0.012, hub[1] + Math.cos(a + 0.25) * DRUM_R * 0.55, hub[2] + Math.sin(a + 0.25) * DRUM_R * 0.55], [hub[0], hub[1] + Math.cos(a) * DRUM_R * 0.97, hub[2] + Math.sin(a) * DRUM_R * 0.97]], (t) => 0.018 - 0.008 * t, { radial: 4, segs: 14 })); }
      const p = atY(2.02, s);
      bone.push(ribBand([p, [s * 0.56, 2.2, -1.22], [s * 0.55, 2.34, -1.38], [hub[0] + s * 0.03, hub[1], hub[2]]], 0.042, { q: qb, segs: 9, tip: 0.6, keelSide: s, up: [0, 0, 1] }));
    }
    // the crank on its limb, out of the right spine, and the tendon that carries its turning up to the drum
    const el = atY(0.92);
    bone.push(longBone(el, [CRANK[0], CRANK[1], CRANK[2] + 0.03], { q: qb, r: 0.028, knobs: 1, seed: 6 }), boneKnot(CRANK, 0.055, { q: qb, seed: 7 }));
    if (!far) {
      bone.push(sweep(pathArc([CRANK[0], CRANK[1], CRANK[2] - 0.05], 0.1, 0, TAU, 18), 0.012, { closed: true, radial: 5, segs: 12 }).applyMatrix4(new THREE.Matrix4().makeTranslation(...CRANK).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2)).multiply(new THREE.Matrix4().makeTranslation(-CRANK[0], -CRANK[1], -CRANK[2]))));
      chitin.push(sweep([[CRANK[0], CRANK[1] + 0.03, CRANK[2]], [0.58, 1.5, -1.62], [0.56, 2.0, -1.6], [DRUM_L / 2 + 0.03, DRUM[1] - 0.05, DRUM[2] - 0.02]], (t) => 0.014 + 0.006 * Math.sin(t * 40), { radial: 5, segs: 14 }));
    }
    // her chair, grown from the same roots: a seat, a short spine behind it, ribs for her back above her skirts' reach, the rests
    const st = seatGeo('stool', { h: SEAT_Y, w: 0.56, q: far ? 0.3 : 0.6, seed: 4 });
    bone.push(st.frame); chitin.push(st.pad);
    const back = [[0, 0.0, 0.6], [0, 0.4, 0.62], [0, 0.85, 0.56], [0, 1.24, 0.47]];
    bone.push(sweep(back, (t) => (0.062 - 0.022 * t) * (1 + 0.3 * Math.sin(t * 40) ** 2), { radial: far ? 4 : 6, segs: far ? 5 : 16, cap: true }));
    bone.push(rootFlare([0, 0, 0.6], [0, 1, 0], 0.07, { q: far ? q : 0.5, seed: 9, spread: 2.1, h: 0.18 }));
    for (const y of far ? [0.95] : [0.9, 1.02, 1.14]) for (const s of [1, -1]) {
      const z = 0.55 - (y - 0.85) * 0.2;
      bone.push(ribBand([[s * 0.03, y, z], [s * 0.2, y + 0.04, z + 0.01], [s * 0.38, y + 0.03, z - 0.08], [s * 0.47, y - 0.03, z - 0.24]], 0.03, { q: qb, segs: 10, tip: 0.35, keelSide: s, up: [0, 1, 0] }));
    }
    for (const s of [1, -1]) {
      const rest = [[s * 0.05, 0.72, 0.58], [s * 0.34, 0.76, 0.5], [s * 0.49, 0.74, 0.24], [s * 0.42, REST_Y + 0.005, -0.08], [s * REST_X, REST_Y, -0.36]];
      bone.push(ribBand(rest, 0.036, { q: qb, segs: 12, k: 0.45, tip: 0.8, keel: 0, up: [0, 1, 0], twist: 0 }));
      if (!far) for (const z of [-0.18, -0.27]) {                                                      // the cuffs: a rib hooked over the rest, its mouth inward
        const x = s * (REST_X - (z + 0.36) * 0.1), y = REST_Y;
        chitin.push(ribBand([[x + s * 0.045, y - 0.012, z], [x + s * 0.088, y + 0.05, z], [x + s * 0.066, y + 0.118, z], [x - s * 0.01, y + 0.138, z], [x - s * 0.07, y + 0.11, z]], 0.018, { q: 0.6, segs: 16, tip: 0.6, up: [0, 0, 1] }));
      }
      // the roots along the floor: from her chair's to the spines'
      const run = [[s * 0.1, 0.03, 0.58], [s * 0.42, 0.05, 0.42], [s * 0.6, 0.045, 0.0], [s * 0.6, 0.05, -0.55], [s * 0.47, 0.06, -0.96]];
      chitin.push(sweep(run, (t) => 0.034 + 0.008 * Math.sin(t * 60) + 0.02 * (t - 0.5) ** 2 * 4, { radial: 5, segs: far ? 3 : 14 }));
      if (!far) for (const k of [1, 2, 3]) bone.push(boneClampLite(run[k], 0.052));
      bone.push(ribBand([[s * 0.58, 0.05, -0.3], [s * 0.46, 0.15, -0.36], [s * 0.22, 0.175, -0.4], [0, 0.165, -0.41]], 0.034, { q: qb, segs: 10, tip: 0.85, up: [0, 1, 0], keel: 0 }));   // the foot rail
    }
    // the Mask's stool behind the glass, tied by one root
    const ms = seatGeo('stool', { q: 0.3, seed: 6 });
    bone.push(ms.frame.translate(0, 0, MASK_Z)); chitin.push(ms.pad.translate(0, 0, MASK_Z));
    if (!far) chitin.push(sweep([[0.05, 0.03, MASK_Z + 0.1], [0.2, 0.05, -1.6], [0.38, 0.05, -1.08]], (t) => 0.03 + 0.012 * t, { radial: 5, segs: 8 }));
    return { base: { bone, chitin, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the glass
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.014, 0.034, 0.03), uAlpha: 0.5, uMistC: rawCol(0.3, 0.55, 0.48), uMist: 0 };
    D._mesh(S.g.mimicPane, S.m.glassF, v.glassDv, near).renderOrder = 9;
    v.paneB = null;
    // the face of threads just behind it
    v.faceDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.faceG = part(D, S.g.mimicFace);
    v.face = D._mesh(v.faceG, S.m.glow, v.faceDv, near); v.face.position.z = OVAL.z - 0.03; v.face.renderOrder = 7;
    // the reel on the drum
    v.reelDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.reelG = part(D, S.g.mimicReel); v.dashG = part(D, S.g.mimicDash);
    v.reel = D._mesh(v.reelG, S.m.glow, v.reelDv, v.grp); v.reel.position.set(DRUM[0], DRUM[1], DRUM[2]);
    // the lids
    v.lids = D._inst(S.g.mimicLid, S.m.chitin, dev.u, 2, near);
    // the veil and its strands: in the world's frame, for it hangs from her face
    v.veilC = rawCol(0.62, 0.92, 0.82);
    v.veilDv = { uColor: v.veilC, uI: 0, uPh: 0, uSw: 0.004 };
    v.veil = D._mesh(S.g.mimicVeil, S.m.mv('filament', 'SWAY'), v.veilDv, v.att); v.veil.frustumCulled = false;
    v.cords = D._flex(3, 9, 3, S.m.sinew, dev.u, v.att);
    v.home = new THREE.Vector3(); v.hq = new THREE.Quaternion(); v.p = new THREE.Vector3(); v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.sc = new THREE.Vector3();
    v.q0 = new THREE.Quaternion(); v.q1 = new THREE.Quaternion().setFromAxisAngle(Z_AXIS, Math.PI);
    v.s = { rec: 0.01, cov: 0.01, lift: 0.99, turn: 0.01, spin: 0.01, dash: 0.01, seam: 0.01 };
    v.tint = ''; v.vcol = ''; v.heard = 0; v.tick = 0; v.dashed = false; v.lastCov = -1;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, cfg = dev.cfg || null, run = dev.st.on === 0 || dev.st.on === false ? 0 : dev.pwK;
    const m = f.full ? D._model(f.occ[0]) : null, e = f.occ[0], hold = e && e.last ? e.last.hold : null, up = hold && hold.vl ? 1 : 0;
    const cov = c01(st.cov), rec = c01(st.rec), here = e || dev.st.rec > 0.01 && f.occ.length ? 1 : 0;
    s.rec += (rec - s.rec) * (1 - Math.exp(-dt * 1.2));
    // the lids: a second to cross, whichever way
    s.cov = cov > s.cov ? Math.min(cov, s.cov + dt) : Math.max(cov, s.cov - dt);
    // the light of the seams: the dimmed booth takes seven tenths of it
    pulseStep(dev, 0.35, f);
    const g = v.gdv, dimK = 1 - 0.7 * c01(st.dim);
    g.uI += glowStep((0.2 + 0.75 * run * dimK) * dev.glowK * (0.93 + 0.07 * Math.sin(dev.ph)) - g.uI);
    // the drum: turning while it winds; the spiral as long as the reel; in dashes once it is spoiled (changed in the dark)
    s.spin += (0.4 * rec * run * here * (1 - cov) - s.spin) * (1 - Math.exp(-dt * 1.5));
    s.turn += s.spin * dt; if (s.turn > TAU) s.turn -= TAU;
    v.reel.rotation.x = s.turn;
    const spoil = !!st.spoil, swap = spoil !== v.dashed;
    v.reelDv.uI += glowStep((swap ? 0 : (0.75 + 0.16 * run * Math.sin(TAU * 0.4167 * f.t)) * dev.glowK * (0.35 + 0.65 * run)) - v.reelDv.uI);
    if (swap && v.reelDv.uI < 0.03) { v.dashed = spoil; v.reel.geometry = spoil ? v.dashG : v.reelG; }
    const rg = v.dashed ? v.dashG : v.reelG, nq = rg.index.count / 6, want = Math.ceil(s.rec * nq) * 6;
    if (rg.drawRange.count !== want) rg.drawRange.count = want;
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
    v.faceDv.uI += glowStep(0.95 * show * (1 - s.cov) * (st.mask ? 0.12 : 1) * dev.glowK * (0.3 + 0.7 * run) * (0.92 + 0.08 * Math.sin(dev.ph * 1.3)) - v.faceDv.uI);
    v.face.visible = v.faceDv.uI > 0.01;
    v.glassDv.uMist += (0.12 * dev.look.hazeK - v.glassDv.uMist) * (1 - Math.exp(-dt));
    // the lids drawn across, or folded upright beside the spines
    if (Math.abs(s.cov - v.lastCov) > 0.0005) {
      v.lastCov = s.cov;
      const k = s.cov * s.cov * (3 - 2 * s.cov);
      v.sc.x = 0.03 + 0.97 * k; v.sc.y = 0.4 + 0.6 * k; v.sc.z = 0.8 + 0.2 * k;
      v.a.x = LID_X; v.a.y = OVAL.y; v.a.z = OVAL.z - 0.06 + 0.13 * k;
      v.lids.setMatrixAt(0, D._m.compose(v.a, v.q0, v.sc)); v.a.x = -LID_X;
      v.lids.setMatrixAt(1, D._m.compose(v.a, v.q1, v.sc));
      v.lids.instanceMatrix.needsUpdate = true;
    }
    // the veil: down before her face while it reads her, turning as her head turns; else drawn up over the glass's brow
    const down = m && !up && !cov && run > 0.02 ? 0 : 1;
    s.lift = down > s.lift ? Math.min(down, s.lift + dt * 0.7) : Math.max(down, s.lift - dt * 0.7);
    D._toWorld(dev, v.home.copy(HOME));
    D._worldQuat(v.grp, v.hq);
    const L = s.lift * s.lift * (3 - 2 * s.lift);
    v.veil.position.copy(v.home); v.veil.quaternion.copy(v.hq);
    if (m && L < 0.999) {
      v.p.x = 0; v.p.y = 3.4; v.p.z = HEAD_FRONT - VEIL_GAP / D._headScale(m);
      m.j.head.localToWorld(v.p); D._worldQuat(m.j.head, D._q);
      v.veil.position.lerp(v.p, 1 - L); v.veil.quaternion.slerp(D._q, 1 - L);
    }
    v.veil.scale.y = 1 - 0.45 * L;
    v.veilDv.uPh = dev.ph * 1.7; v.veilDv.uSw = 0.0035 + 0.004 * (1 - L) * run;
    const shim = cfg && Number.isFinite(cfg.shimmer) ? cfg.shimmer : 0.5;
    v.tick = (v.tick + dt * 0.8) % 1;
    v.veilDv.uI += glowStep((L > 0.5 ? 0.16 : 0.42 + 0.3 * shim * 0.44 * Math.sin(TAU * v.tick)) * dev.glowK * (0.25 + 0.75 * run) - v.veilDv.uI);
    // its strands, up over the knot onto the drum
    v.veil.updateMatrixWorld();
    for (let i = 0; i < 3; i++) { v.a.copy(FROM[i]).applyMatrix4(v.veil.matrixWorld); D._toWorld(dev, v.b.copy(TO[i])); v.cords.set(i, v.a, v.b, -0.07, 0.0055); }
    v.cords.commit();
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

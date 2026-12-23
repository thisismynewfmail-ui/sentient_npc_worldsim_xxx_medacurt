// The Tally Spindle (docs/hollow-kinds/tally.md; WP-D3.2, CLIENT 6.2): the hive's count, grown like a lyre. A root of dark
// chitin swells out of the floor over the anchor block and sends its toes out to where a spine climbs at one corner and two
// long ribs at the other; the three bend over and close their claws on one axle; on it turns a drum of 240 sockets, each a
// pair of thorns on one long thread of bone wound ten times round, a glass vial in all but a few that broke long ago.
//
// WHAT EACH PART SHOWS: the vials' lights - the census (st.c: well, in want, hurt, asleep, out of reach; the fewest vials
// change when it does); the drum's turning - it counts (still without power, still and straining when st.tg); the tendons
// bound across it - tangled; the script crawling round it - the Cantor has re-sorted the ledger (st.sort) or a vial has gone
// dark (st.dimv); the lectern's five columns - the shares again, each in its own colour, a notch a tenth; the black bracelets
// on the comb - the spare bands (st.bd); the hood's breath - it is alive.
import * as THREE from 'three';
import { c01, rawCol, seeded, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone,
  vertebralArch, glyphBand } from './biomech.js';
import { APPLY } from './bmat.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body (metres; the visitor stands at -z; the count-room's back wall is at z 1.5)
const CZ = 0.42;                                     // the drum's axle
const COLS = 24, ROWS = 10, N = COLS * ROWS;         // 240 sockets
const DEAD = 9, LIVE = N - DEAD;                                      // broken long ago: no glass, never a light
const Y0 = 1.26, DY = 0.25, LEAN = 0.14, LOW = 1.09, HIGH = 3.86;             // the lowest vial, the rows' pitch, how far they lean out
const TOP = [0.0, 4.2, CZ];                           // the upper bearing: the collar the spine and both ribs hold
const FOOT = [-1.27, 0, 0.98], HEEL = [1.13, 0, 0.93]; // where the spine and the ribs grow out of the floor
const TRUNK = [[-1.27, -0.02, 0.98], [-1.31, 0.45, 1.01], [-1.36, 1.1, 1.05], [-1.36, 1.8, 1.02], [-1.29, 2.8, 0.92], [-1.04, 3.8, 0.76], [-0.5, 4.42, 0.56], [0.16, 4.56, 0.32], [0.56, 4.4, -0.06], [0.66, 4.08, -0.36]];
const RIB = [[1.14, -0.02, 0.98], [1.36, 1.1, 1.0], [1.32, 2.6, 0.9], [0.95, 3.8, 0.74], [0.5, 4.36, 0.62], [0.16, 4.34, 0.53], [0.11, 4.1, 0.5]];
const LIMB = [[1.12, 0.02, 0.88], [1.3, 0.42, 0.42], [1.24, 1.1, -0.04], [1.17, 2.1, -0.16], [1.2, 3.1, 0.02], [0.9, 3.92, 0.2], [0.36, 4.4, 0.24], [0.07, 4.33, 0.3], [0.05, 4.06, 0.29]];
const DESK = [0, 1.2, -0.62];                        // the lectern's face
const BARS = 10, BW = 0.066, BH = 0.0155, BP = 0.0215;  // the lectern's columns: notches in each, a notch's size, their pitch
const TEETH = 12;                                    // ... of the comb, a spare band on each (BAND_CAP on the server)
const PITCH = TAU / COLS, SPEED = 0.05;              // one column a tooth; the drum's mean pace, rad a second
const NOTCH = PITCH / SPEED;                         // seconds a tooth (5.2)
const SWARM_S = 6, FADE_S = 2, MISS_S = 9;

// the drum swells like a wound spindle: its radius at a height
const rad = (y) => { const f = (y - LOW) / (HIGH - LOW); return 0.6 + 0.24 * Math.sin(Math.PI * (f < 0 ? 0 : f > 1 ? 1 : f)); };

// the vials' colours by palette: [well, in want, hurt, asleep, out of reach] (linear, as every glow here)
const PAL = {
  hive: [[0.16, 1.0, 0.36], [1.0, 0.5, 0.05], [1.0, 0.05, 0.04], [0.46, 0.2, 1.0], [0.012, 0.02, 0.016]],
  ember: [[1.0, 0.72, 0.36], [1.0, 0.34, 0.03], [0.85, 0.02, 0.06], [0.42, 0.16, 0.62], [0.02, 0.014, 0.01]],
  frost: [[0.3, 0.82, 1.0], [1.0, 0.78, 0.36], [1.0, 0.1, 0.22], [0.36, 0.3, 1.0], [0.012, 0.018, 0.024]],
};

// a vial's place on the drum (its own frame): the rows climb a little from column to column, so the whole is one long thread
const vialAt = (c, r) => { const a = (c + 0.5) * PITCH; return [a, Y0 + (r + c / COLS) * DY]; };

// each socket its own: where it leans, how tall the glass was blown, which of them broke
const R0 = seeded(4711), SOCK = [];
for (let i = 0; i < N; i++) SOCK.push({ lean: LEAN + (R0() - 0.5) * 0.22, yaw: (R0() - 0.5) * 0.3, roll: (R0() - 0.5) * 0.2, w: 0.9 + 0.24 * R0(), h: 0.84 + 0.32 * R0(), dead: false });
for (let k = 0; k < DEAD;) { const i = Math.floor(R0() * N); if (!SOCK[i].dead) { SOCK[i].dead = true; k++; } }

// a geometry of triangles from rows of points (each row the same length), smooth, uv in metres
function skin(rows, closed) {
  const n = rows[0].length, pos = [], uv = [], idx = [];
  let v = 0;
  for (let j = 0; j < rows.length; j++) {
    if (j) v += Math.hypot(rows[j][0][0] - rows[j - 1][0][0], rows[j][0][1] - rows[j - 1][0][1], rows[j][0][2] - rows[j - 1][0][2]);
    for (let i = 0, u = 0; i < n; i++) {
      const p = rows[j][i], o = rows[j][i ? i - 1 : 0];
      u += Math.hypot(p[0] - o[0], p[1] - o[1], p[2] - o[2]);
      pos.push(p[0], p[1], p[2]); uv.push(u, v);
    }
  }
  for (let j = 0; j + 1 < rows.length; j++) for (let i = 0; i + 1 < n; i++) { const a = j * n + i, b = a + n; idx.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeVertexNormals();
  if (closed) {                                             // (the seam: one normal on both its sides)
    const q = g.attributes.normal;
    for (let j = 0; j < rows.length; j++) { const a = j * n, b = a + n - 1, x = q.getX(a) + q.getX(b), y = q.getY(a) + q.getY(b), z = q.getZ(a) + q.getZ(b), l = Math.hypot(x, y, z) || 1; q.setXYZ(a, x / l, y / l, z / l); q.setXYZ(b, x / l, y / l, z / l); }
  }
  return g;
}

// the root: chitin in lapped folds over the anchor block (a cube a metre high), its toes run out over the floor - the two
// long ones to the spine and to the ribs - its throat closed round the axle's foot
const TOES = [[2.48, 0.92, 0.2], [0.72, 0.8, 0.22], [-2.35, 0.42, 0.16], [-0.72, 0.36, 0.19], [-1.5, 0.2, 0.13], [3.42, 0.36, 0.15], [0.04, 0.46, 0.14], [1.6, 0.26, 0.2]];     // [angle (0 +x, pi/2 +z), length m, half-width rad]
function rootMass(q) {
  const seg = q < 0.7 ? 14 : 28, rows = [];
  const lv = q < 0.7 ? [[1.14, 0], [1.05, 0.7], [0.98, 1], [0.45, 1], [-0.02, 1]] : [[1.17, 0], [1.1, 0.12], [1.06, 0.62], [1.025, 0.97], [0.93, 1], [0.8, 1], [0.76, 1], [0.6, 1], [0.44, 1], [0.4, 1], [0.24, 1], [0.1, 1], [-0.02, 1]];
  const lip = [0, 0, 0, 0.015, 0.075, 0.09, 0.03, 0.08, 0.1, 0.035, 0.06, 0.03, 0];
  for (let j = 0; j < lv.length; j++) {
    const [y, k] = lv[j], row = [], low = Math.max(0, 1 - y);
    for (let i = 0; i <= seg; i++) {
      const a = (i % seg) / seg * TAU, c = Math.cos(a), d = Math.sin(a), cube = 0.525 / Math.max(Math.abs(c), Math.abs(d));
      let out = 0;
      for (const [ta, len, w] of TOES) { let e = Math.abs(a - ta) % TAU; if (e > Math.PI) e = TAU - e; out += Math.exp(-((e / w) ** 2)) * (len * low ** 3.4 + 0.1 * low * (y > 0.9 ? 0 : 1)); }
      const fold = q < 0.7 ? 0.05 : lip[j] * (0.8 + 0.35 * Math.sin(a * 3 + j * 1.3) + 0.2 * Math.sin(a * 7 + j)), hem = y > 0.02 && y < 0.95 ? 0.045 * Math.sin(a * 2 + 0.7) + 0.02 * Math.sin(a * 5) : 0;
      const R = 0.13 * (1 - k) + (cube + fold + out) * k, z0 = CZ * (1 - k);
      row.push([c * R, Math.max(-0.02, y + hem * (low < 0.9 ? 1 : 0)), z0 + d * R]);
    }
    rows.push(row);
  }
  return skin(rows, true);
}

// the collar both ribs and the spine hold: a vertebra of no beast, broad, thin, notched, its processes raked out and down
function collar(q) {
  const far = q < 0.7, seg = far ? 10 : 17, rows = [], pr = far ? [[4.06, 0.07], [4.16, 0.27], [4.3, 0.1]] : [[4.0, 0.085], [4.07, 0.15], [4.11, 0.3], [4.15, 0.31], [4.17, 0.17], [4.2, 0.15], [4.235, 0.25], [4.265, 0.245], [4.29, 0.09], [4.3, 0.0]];
  for (let j = 0; j < pr.length; j++) {
    const [y, w] = pr[j], row = [], up = j > 4;
    for (let i = 0; i <= seg; i++) {
      const a = (i % seg) / seg * TAU, b = a + (up ? 0.55 : 0), lobe = Math.max(0, Math.cos(b * 5 + 0.6 * Math.sin(b))) ** 2, k = w > 0.2 ? 0.62 + 0.62 * lobe + 0.1 * Math.sin(a * 2 + j) : 1;
      row.push([TOP[0] + Math.cos(a) * w * k, y - (w > 0.2 ? 0.07 * lobe : 0) + 0.02 * Math.sin(a + 1), TOP[2] + Math.sin(a) * w * k]);
    }
    rows.push(row);
  }
  return skin(rows, true);
}

// the thorns: two flat blades a socket, out of the thread under it, round the glass and in over its belly
function thorns() {
  const pos = [], nor = [], uv = [], idx = [], A = new THREE.Vector3(), B = new THREE.Vector3(), D = new THREE.Vector3(), W = new THREE.Vector3(), Q = new THREE.Vector3(), M = new THREE.Matrix4(), r = seeded(77);
  for (let i = 0; i < N; i++) {
    socket(i, M);
    for (const s of [-1, 1]) {
      const k = 0.82 + 0.4 * r(), way = 0.35 + 0.35 * r(), hurt = SOCK[i].dead && s > 0;      // (a broken socket: one of its thorns snapped)
      const P = [[s * 0.006, -0.125, 0.006], [s * 0.062, -0.052, 0.02], hurt ? [s * 0.07, -0.02, 0.034] : [s * 0.05 * (1 - way), 0.055 * k, 0.062]];
      const o = pos.length / 3;
      for (let j = 0; j < 3; j++) {
        A.set(...P[Math.max(0, j - 1)]).applyMatrix4(M); B.set(...P[Math.min(2, j + 1)]).applyMatrix4(M); D.subVectors(B, A).normalize();
        W.set(P[j][0] + s * 0.02, 0.02, P[j][2]).transformDirection(M); Q.crossVectors(D, W).normalize().multiplyScalar(j === 0 ? 0.017 : 0.0115);
        A.set(...P[j]).applyMatrix4(M);
        for (const e of j < 2 ? [1, -1] : [0]) { pos.push(A.x + Q.x * e, A.y + Q.y * e, A.z + Q.z * e); D.copy(W).addScaledVector(Q, e * 40).normalize(); nor.push(D.x, D.y, D.z); uv.push(e * 0.015, j * 0.09); }
      }
      idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3, o + 2, o + 3, o + 4);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  return g;
}

const V = new THREE.Vector3(), E = new THREE.Euler(), Q = new THREE.Quaternion(), S1 = new THREE.Vector3();
// a socket's frame on the drum: y along the glass, z out
function socket(i, m) {
  const [a, y] = vialAt(Math.floor(i / ROWS), i % ROWS), k = SOCK[i];
  return m.compose(V.set(Math.sin(a) * rad(y), y, Math.cos(a) * rad(y)), Q.setFromEuler(E.set(k.lean, a + k.yaw, k.roll, 'YXZ')), S1.set(k.w, k.h, k.w));
}

function shapes(g) {
  if (g.tallyGlass) return;
  g.tallyM = []; g.tallyM.dispose = () => {};                 // (each vial's matrix; the manager disposes what it finds in S.g)
  const one = latheX([[0.033, -0.105], [0.046, 0.01], [0.024, 0.13]], { q: 1, seg: 4 }), glass = [];
  for (let i = 0; i < N; i++) { const m = socket(i, new THREE.Matrix4()); g.tallyM.push(m); if (!SOCK[i].dead) glass.push(one.clone().applyMatrix4(m)); }
  g.tallyGlass = mergeX(glass); for (const x of glass) x.dispose(); one.dispose();
  // the light in a vial: a thread of fire tapering to both its ends (a blade, its flat outward), and a soft oval of glow round it
  g.tallyDrop = skin([[[0, -0.085, 0], [0, -0.085, 0]], [[-0.0115, -0.03, 0], [0.0115, -0.03, 0]], [[0, 0.1, 0], [0, 0.1, 0]]]);
  g.tallyDrop.setIndex([0, 2, 3, 2, 4, 3]); g.tallyDrop.computeVertexNormals();             // (its points: no triangle without area)
  g.tallyHalo = new THREE.PlaneGeometry(0.2, 0.4);
  g.tallyHaloFar = new THREE.PlaneGeometry(0.34, 0.34);
  // a notch of the lectern's columns; a spare band: a flat bracelet of chitin, a little oval, hung by its rim
  g.tallyNotch = new THREE.PlaneGeometry(BW, BH);
  g.tallyBand = latheX([[0.05, -0.026], [0.064, -0.02], [0.06, 0.024], [0.05, -0.026]], { q: 1, seg: 6 }).rotateX(Math.PI / 2).scale(0.92, 1.1, 1).translate(0, -0.055, 0);
  for (const x of [g.tallyDrop, g.tallyHalo, g.tallyHaloFar, g.tallyNotch, g.tallyBand]) for (const k of ['aT', 'aW', 'aR', 'aK']) if (!x.attributes[k]) x.setAttribute(k, new THREE.Float32BufferAttribute(new Float32Array(x.attributes.position.count), 1));
  // the script: one ribbon of signs wound ten times up the drum
  const rows = [];
  for (let i = 0; i < 10; i++) {
    const b = glyphBand(1, 0.17, { cells: COLS, seg: 14 }), p = b.attributes.position, u = b.attributes.uv, t = b.attributes.aT;
    for (let j = 0; j < p.count; j++) { const y = p.getY(j) + Y0 + (i + t.getX(j)) * DY, w = rad(y) + 0.12; p.setXYZ(j, p.getX(j) * w, y, p.getZ(j) * w); u.setX(j, u.getX(j) + i * 5); }
    rows.push(b);
  }
  g.tallySwarm = mergeX(rows);
  // the sail between spine and rib, hung down behind the whole drum
  g.tallyHood = webbing(TRUNK.slice(2, 7), [[1.3, 0.62, 1.02], RIB[1], RIB[2], RIB[3], RIB[4]], { q: 1, nu: 12, nv: 7, sag: 0.3, sagDir: [0, -0.1, 1], ties: 5, flip: true });
  // the tendons of a tangle: three turns bound aslant round the drum, over the comb
  const tie = (y, dy, s) => { const pts = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * TAU + s, h = y + dy * Math.sin(a + s) + 0.05 * Math.sin(a * 2), w = rad(h) + 0.1 + 0.025 * Math.sin(a * 3 + s); pts.push([Math.sin(a) * w, h, Math.cos(a) * w]); } return pts; };
  const ties = [[1.75, 0.42, 0.4], [2.45, -0.55, 1.7], [3.05, 0.46, 3.1]].map(([y, dy, s], i) => sweep(tie(y, dy, s), (t) => 0.034 + 0.011 * Math.sin(t * 40 + i), { radial: 3, segs: 3, q: 1 }));
  g.tallyTie = mergeX(ties);
}

const KIND = {
  tier: 'fixture', at: [0, 2.2, CZ], far: true, batch: false, seats: [], pose: null,
  demo: { st: { c: [0.55, 0.2, 0.1, 0.1, 0.05], sort: 0, tg: 0, dimv: 0, bd: 9 }, st2: { c: [0.25, 0.3, 0.2, 0.15, 0.1], sort: 1, tg: 0, dimv: 1, bd: 5 }, occ: 0 },
  reads: ['c', 'sort', 'tg', 'dimv', 'bd'],
  budget: { draws: 10, drawsFar: 4, tris: 14000 },
  view: [2.25, 7.4, 0.1, -0.5, 2.6], detail: [-0.2, 1.75, -0.2, 2.2, -0.6, 0.12], cam: [7, 2.8, -0.15],
  beacons: [[0, 2.2, CZ, 1.6, 'glow']],
  pick: [[-1.45, 0, -0.9, 1.45, 4.7, 1.4]],
  service: { read: ['read', [0, 1.26, -0.66]], service: ['reach_up', [0.1, 2.1, -0.46], 'hook'], collect: ['lift', [1.2, 1.25, -0.1]], _: ['probe', [0.25, 1.4, -0.46], 'wand'] },
  sound: { r: 14, fn: 'tally' },

  parts(q) {
    const far = q < 0.7, qb = far ? q : 0.7, bone = [], chitin = [];
    // the spine: vertebrae on a dark cord, out of a rooted foot, over the drum and down in a hook
    if (far) bone.push(sweep(TRUNK, (t) => 0.17 - 0.1 * t, { radial: 5, segs: 5, q: 1 }));
    else {
      bone.push(vertebralArch(TRUNK.slice(1), { q: 0.3, pitch: 0.52, scale: (t) => 1.45 - 0.95 * t, vert: { r: 0.12, h: 0.42, proc: 0.13, trans: 0.06 }, back: [-1, 0.3, 0.5] }));
      chitin.push(sweep(TRUNK, (t) => 0.115 - 0.075 * t, { radial: 5, segs: 3, q: 1 }));
    }
    // (each foot leans with what grows out of it, and climbs over its first joints)
    bone.push(rootFlare(FOOT, [-0.1, 1, 0.07], 0.185, { q: far ? q : 0.55, seed: 5, spread: 2.1, h: 0.62, seg: 14, nv: 6 }), rootFlare(HEEL, [0.17, 1, -0.12], 0.15, { q: far ? q : 0.55, seed: 9, spread: 2.2, h: 0.5, seg: 14, nv: 6 }));
    // the two ribs, and the comb of teeth the vials are turned against
    bone.push(ribBand(RIB, 0.085, { q: qb, segs: 5, tip: 0.5, keelSide: 1, up: [1, 0, 0.2] }), ribBand(LIMB, 0.07, { q: qb, segs: 6, tip: 0.5, keelSide: -1, up: [1, 0, -0.6] }));
    if (!far) {
      for (let i = 0; i < TEETH; i++) chitin.push(sweep(tooth(i), (t) => 0.034 * (1 - t) + 0.005, { radial: 3, nseg: 3, q: 1 }));
      // ribs reach from the spine round behind the drum, and hold the sail
      for (let i = 0; i < 5; i++) {
        const y = 1.15 + i * 0.62, k = 1 - 0.05 * i, w = 0.05 * Math.sin(i * 1.9);
        bone.push(ribBand([[-1.33 * k, y - 0.1, 1.05 - 0.03 * i], [-1.02 * k, y + 0.06, 1.33], [-0.35, y + 0.02 + w, 1.42 - 0.02 * i], [0.34, y - 0.08 + w, 1.38 - 0.02 * i], [0.7 + w, y - 0.22, 1.24]], 0.05, { q: 0.45, segs: 5, tip: 0.3, keelSide: 1, up: [0, 1, 0.2] }));
      }
      chitin.push(tendonWrap(TRUNK, 0.045, 0.09, 0.17, { q: 0.4, turns: 1.6 }), tendonWrap(RIB, 0.07, 0.12, 0.12, { q: 0.4, turns: 2, a0: 1 }), tendonWrap(TRUNK, 0.67, 0.71, 0.1, { q: 0.4, turns: 2, a0: 2 }));
    }
    // the bearings: above, a collar on the axle, gripped from three sides - the ribs' claws come down over it before and
    // behind, two talons of the spine from over it; below, the root over the anchor block
    bone.push(collar(q));
    if (!far) for (const [x, z, w] of [[-0.42, 0.52, -1], [0.1, 0.35, 1]]) bone.push(ribBand([[x, 4.5 + 0.05 * w, z], [x * 0.75 + 0.08 * w, 4.42, z + 0.05 * w], [-0.17 + (w > 0 ? 0.16 : 0), 4.32, 0.42 + 0.17 * w], [-0.1 + (w > 0 ? 0.08 : 0), 4.05, 0.42 + 0.11 * w]], 0.05, { q: 0.45, segs: 9, tip: 0.12, up: [-1, 0, w] }));
    chitin.push(rootMass(q));
    // the lectern: a neck out of the boss, a hollowed shell of chitin turned up to a reader's eyes, two ribs under its rim
    bone.push(longBone([0, 0.98, -0.5], [DESK[0], DESK[1] - 0.05, DESK[2] + 0.04], { q: far ? q : 0.4, r: 0.05, segs: 3, seed: 6 }));
    const shell = latheX([[0, 0], [0.2, 0.004], [0.27, 0.02], [0.3, 0.05], [0.28, 0.03], [0, -0.055]], { q: far ? 0.5 : 1, seg: 14 }).scale(1.12, 1, 0.62);
    const sp = shell.attributes.position, su = shell.attributes.uv;                   // (its rim is no plate's: it rises, dips and is drawn out into points)
    for (let i = 0; i < sp.count; i++) { const x = sp.getX(i), z = sp.getZ(i), a = Math.atan2(z * 1.8, x), k = Math.min(1, Math.hypot(x / 0.336, z / 0.186)) ** 6, w = 0.1 * Math.max(0, Math.cos(a * 7 + 1)) - 0.05; sp.setXYZ(i, x * (1 + k * w), sp.getY(i) + k * (0.02 * Math.sin(a * 3) + 0.25 * w), z * (1 + k * w)); su.setXY(i, x * 0.12, z * 0.12); }
    const tilt = new THREE.Matrix4().makeRotationX(-0.62).setPosition(DESK[0], DESK[1], DESK[2]);
    chitin.push(shell.applyMatrix4(tilt));
    // ---- the drum (turned by the frame; its frame's origin is the axle at the floor), all of it bone
    const drum = [];
    drum.push(far ? sweep([[0, 1.0, 0], [0, 4.2, 0]], 0.08, { radial: 5, nseg: 1, q: 1 }) : sweep([[0, 1.04, 0], [0.015, 1.9, 0.01], [-0.012, 3.0, 0], [0, 4.2, 0]], (t) => 0.075 + 0.028 * Math.abs(Math.sin(t * 17)) + 0.02 * Math.cos(t * 5), { radial: 7, nseg: 16, q: 1, profile: (a) => [Math.cos(a) * (1 + 0.16 * Math.cos(a * 3)), Math.sin(a) * (1 + 0.16 * Math.cos(a * 3))] }));
    if (!far) {                                             // (tendon bound round the axle where it would stand bare under the collar)
      drum.push(tendonWrap([[0, 3.6, 0], [0, 4.12, 0]], 0, 1, 0.088, { q: 0.4, turns: 3 }));
    }
    for (const y of [LOW, HIGH]) {
      drum.push(sweep(pathArc([0, y, 0], rad(y), 0, TAU, 24), (t) => 0.036 * (1 + 0.3 * Math.cos(t * TAU * 9) + 0.15 * Math.sin(t * TAU * 5)), { closed: true, radial: 3, nseg: far ? 24 : 32, q: 1 }));
      for (let k = 0; k < (far ? 3 : 4); k++) { const a = k / (far ? 3 : 4) * TAU + y, c = Math.cos(a), z = Math.sin(a); drum.push(ribBand([[c * 0.05, y + (y > 3 ? 0.14 : -0.04), z * 0.05], [c * 0.34, y + 0.09, z * 0.34], [c * (rad(y) - 0.02), y, z * (rad(y) - 0.02)]], 0.034, { q: 0.45, segs: 6, tip: 0.55, up: [0, 1, 0] })); }
    }
    for (let i = 0; i < COLS; i += far ? 3 : 4) {           // the staves, inside the thread
      const a = i * PITCH, pts = [];
      for (let j = 0; j <= 4; j++) { const y = LOW + (HIGH - LOW) * j / 4, w = rad(y) - (j % 4 ? 0.035 : 0), b = a + 0.09 * Math.sin(i * 2.7 + j); pts.push([Math.sin(b) * w, y, Math.cos(b) * w]); }
      drum.push(sweep(pts, 0.02, { radial: 3, nseg: far ? 3 : 7, q: 1 }));
    }
    const thread = [];                                      // the thread: ten turns from the lower ring to the upper, a socket every fifteen degrees
    for (let k = -8; k <= N + 6; k += far ? 3 : 1) { const y = Y0 + (k / COLS) * DY - 0.125, a = (k + 0.5) * PITCH, w = rad(y) - 0.012; thread.push([Math.sin(a) * w, y, Math.cos(a) * w]); }
    drum.push(sweep(thread, far ? 0.02 : (t) => 0.0165 + 0.005 * Math.sin(t * 211) + 0.003 * Math.sin(t * 97), { radial: 3, nseg: far ? 90 : 126, maxSegs: 200, q: 1 }));
    if (!far) drum.push(thorns());
    return { base: { bone, chitin }, drum: { bone: drum } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.drum = new THREE.Group(); v.drum.position.set(0, 0, CZ); v.grp.add(v.drum);
    D._static(dev, v, 'drum', v.drum);
    const inDrum = D._nearGroup(v, v.drum);
    // the light in each vial (near), its halo (near and far), and the glass over them
    v.dropDv = { uColor: rawCol(1, 1, 1), uI: 0 };
    v.drops = D._inst(S.g.tallyDrop, S.m.glow, v.dropDv, N, inDrum, true); v.drops.renderOrder = 10;
    v.haloDv = { uColor: rawCol(1, 1, 1), uI: 0 };
    v.halos = D._inst(S.g.tallyHalo, S.m.glowSoft, v.haloDv, N, v.drum, true); v.halos.renderOrder = 10;
    D._farGeo(v, v.halos, S.g.tallyHaloFar);
    v.paneDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.08, 0.07), uAlpha: 0.16 };
    D._mesh(S.g.tallyGlass, S.m.glassF, v.paneDv, inDrum).renderOrder = 9;
    const rnd = seeded(dev.seed || 7);
    for (let i = 0; i < N; i++) { v.drops.setMatrixAt(i, S.g.tallyM[i]); v.halos.setMatrixAt(i, S.g.tallyM[i]); }
    v.drops.instanceMatrix.needsUpdate = v.halos.instanceMatrix.needsUpdate = true;
    // which vial shows what: a seeded order, so the colours stand scattered and only what changed is recoloured
    v.order = []; v.cls = new Uint8Array(N).fill(4); v.lum = new Float32Array(N); v.now = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) { v.lum[i] = 0.72 + 0.28 * rnd(); if (!SOCK[i].dead) v.order.push(i); }
    for (let i = v.order.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)), t = v.order[i]; v.order[i] = v.order[j]; v.order[j] = t; }
    v.want = new Int16Array(5); v.have = new Int16Array(5); v.c = new Float32Array(5).fill(-1);
    v.drops.instanceColor.array.fill(0); v.halos.instanceColor.array.fill(0);
    // the script that winds up the drum
    v.swarmDv = { uColor: dev.u.uGlowC, uI: 1e-4, uCells: COLS, uTw: 0.12, uScroll: 0.01, uSeed: dev.seed % 17 };
    v.swarm = D._mesh(S.g.tallySwarm, S.m.glyph, v.swarmDv, near); v.swarm.position.set(0, 0, CZ); v.swarm.renderOrder = 11; v.swarm.visible = false;
    // the lectern's five columns, a notch a tenth of the drum, each in its vials' colour
    v.deskDv = { uColor: rawCol(1, 1, 1), uI: 0 };
    v.desk = D._inst(S.g.tallyNotch, S.m.glow, v.deskDv, 5 * BARS, near, true); v.desk.renderOrder = 11;
    v.desk.position.set(DESK[0], DESK[1] + 0.028, DESK[2] - 0.02); v.desk.rotation.set(-Math.PI / 2 + 0.62, Math.PI, 0, 'YXZ');
    v.deskNow = new Float32Array(15 * BARS);
    const M = new THREE.Matrix4();
    for (let i = 0; i < 5 * BARS; i++) v.desk.setMatrixAt(i, M.makeTranslation((Math.floor(i / BARS) - 2) * 0.083, (i % BARS - (BARS - 1) / 2) * BP, 0));
    v.desk.instanceMatrix.needsUpdate = true; v.desk.instanceColor.array.fill(0);
    // the spare bands, each hung on its tooth of the comb near the rib
    v.bands = D._inst(S.g.tallyBand, S.m.chitin, dev.u, TEETH, near);
    for (let i = 0; i < TEETH; i++) { const p = tooth(i)[1]; v.bands.setMatrixAt(i, M.compose(V.set(p[0], p[1] + 0.014, p[2]), Q.setFromEuler(E.set(0.12 * Math.sin(i * 1.7), Math.atan2(p[0], p[2] - CZ) + 0.35 * Math.sin(i * 2.3), 0.1 * Math.sin(i * 3.1))), S1.setScalar(0.94 + 0.05 * Math.sin(i * 5)))); }
    v.bands.instanceMatrix.needsUpdate = true;
    // the hood, which breathes; the tendons, there only when somebody has tangled the drum
    v.hoodDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.13, 0.1), uAlpha: 0.7, uVeinC: rawCol(0.4, 0.12, 0.08), uVein: 0.75, uInnerC: dev.u.uGlowC, uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0, uK: 1.4 });
    D._mesh(S.g.tallyHood, S.m.mv('membF', 'BREATHE'), v.hoodDv, near).renderOrder = 8;
    v.tie = D._mesh(S.g.tallyTie, S.m.sinew, dev.u, near); v.tie.position.set(0, 0, CZ); v.tie.visible = false;
    v.s = { step: 0.01, tooth: 0.5, base: 0.01, run: 0.01, kick: 0.01, swarm: 0.01, breath: 0.01, miss: 0.01, glow: 0.6 };
    v.bands.count = hung(dev.st);
    // until devices.js darkens what stands broken (needs.md): it calls no frame() for a broken device, so its lights sink here,
    // where they are drawn
    v.halos.onBeforeRender = function (re, sc, cam, geo, mat) { if (dev.gBroken) lights(dev, v); APPLY.call(this, re, sc, cam, geo, mat); };
    v.heard = v.s.tooth;
    v.q = new Int32Array(6); v.q[OUT] = -1; v.q[SORT] = count(dev.st.sort); v.q[DIMV] = count(dev.st.dimv);
    v.pal = PAL.hive;
    state(dev.st, dev.cfg, v, v.q);
  },

  // (the tile and the looks are read in one small place and the rest goes by v.q: a tile of another shape, a vial gone dark, a
  // tangle cost that place a moment, not the whole machine)
  frame(D, dev, v, f) {
    state(dev.st, dev.cfg, v, v.q);
    turn(dev, v, v.q, f);
    share(v, dev.st.c);
    paint(v);
    if (!f.full) { glass(dev, v); return; }
    lights(dev, v);
    script(dev, v, f);
    columns(v);
    v.bands.count = hung(dev.st);
    pulseStep(dev, 0.14, f);
    hood(dev, v, f);
  },

  // the server's word that a vial went dark (fx.js has sounded it)
  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_missing') dark(v); },
};
export default KIND;

// what the tile and the looks say, as whole numbers in v.q (the player's share of the script's glow in v.s.glow): tangled,
// switched on, the re-sorts and the dark vials counted (a new one starts the script up the drum), the vial at the front that is going out
const TG = 0, ON = 1, SORT = 2, DIMV = 3, OUT = 4, WAS = 5;
function count(x) { return typeof x === 'number' && x > 0 ? Math.floor(x) : 0; }
function state(st, cfg, v, q) {
  q[TG] = st.tg ? 1 : 0;
  q[ON] = st.on === false ? 0 : 1;
  const g = cfg.glyph;
  v.s.glow = typeof g === 'number' && g >= 0 && g <= 1 ? g : 0.6;
  v.pal = PAL[cfg.palette] || PAL.hive;
  const n = count(st.sort), m = count(st.dimv);
  if (m !== q[DIMV]) { q[DIMV] = m; if (v.s.miss < MISS_S - 3) dark(v); }
  if (n !== q[SORT]) { q[SORT] = n; v.s.swarm = SWARM_S; }
}

// the drum: an escapement - it falls from one tooth to the next; tangled, it strains and does not move; freed, it jerks.  It
// stands wherever the server's turning() counts nobody: bound, switched off, on a dark deck.
function turn(dev, v, q, f) {
  const s = v.s, dt = f.dt, tg = q[TG], run = tg || !q[ON] || dev.pw < 0.05 ? 0 : dev.pwK;
  s.kick = Math.max(s.kick * Math.exp(-dt * 2.6), q[WAS] - tg);      // (1 the frame it is freed)
  q[WAS] = tg;
  s.run += ((run > 0.12 ? run : 0) - s.run) * (1 - Math.exp(-dt * (1.1 + 10.9 * tg)));
  s.step += dt / NOTCH * (s.run > 0.02 ? s.run : 0);
  const k = Math.floor(s.step);                              // (teeth passed)
  s.step -= k; s.tooth += k; s.base = (s.base + PITCH * k) % TAU;
  const e = 1e-6 + c01((s.step - 0.45) / 0.55);              // (never a whole 0: V8 would take it for an integer and start again)
  v.drum.rotation.y = s.base + PITCH * (0.12 * s.step + 0.88 * e * e * (3 - 2 * e)) - 0.09 * s.kick * Math.sin(f.t * 9) + tg * 0.004 * dev.pwK * Math.sin(f.t * 17) * (0.5 + 0.5 * Math.sin(f.t * 0.9));
  v.tie.visible = tg > 0;
  s.swarm = Math.max(0, s.swarm - dt);
  s.miss = Math.max(0, s.miss - dt);
  if (s.miss <= 0) q[OUT] = -1;
}

// the script on its way up (it climbs a drum that can turn, not a bound one)
function script(dev, v, f) {
  const d = v.swarmDv, q = v.q, dt = f.dt, to = 1e-4 + (v.s.swarm > 0 ? 1 : 0) * v.s.glow * (1 - q[TG]) * q[ON] * dev.glowK;      // (never a whole 0, as above)
  d.uI += Math.max(-Math.min(0.2, dt * 0.5), Math.min(0.2, dt * 0.8, to - d.uI));
  d.uScroll = (d.uScroll + 0.3 * dt) % COLS;
  v.swarm.visible = d.uI > 0.004;
}

// the hood breathes, slowly; it holds its breath while the drum is bound
function hood(dev, v, f) {
  const s = v.s, dt = f.dt;
  s.breath += ((0.006 + 0.03 * dev.pwK) * (1 - 0.85 * v.q[TG]) - s.breath) * (1 - Math.exp(-dt * 1.5));
  v.hoodDv.uPh = dev.ph; v.hoodDv.uAmp = s.breath;
}

// how many spare bands hang on the comb
const hung = (st) => { const n = st.bd; return typeof n === 'number' && n > 0 ? (n < TEETH ? Math.floor(n) : TEETH) : 0; };

// a tooth of the comb: out of the front rib, bent, to the vials' flank
function tooth(i) {
  const L = LCURVE || (LCURVE = new THREE.CatmullRomCurve3(LIMB.map((p) => new THREE.Vector3(...p)), false, 'centripetal'));
  const f = i / (TEETH - 1), p = L.getPointAt(0.24 + 0.4 * f), dx = p.x, dz = p.z - CZ, d = Math.hypot(dx, dz), y = p.y - 0.1 - 0.04 * Math.sin(i * 2.1), k = (rad(y) + 0.1 + 0.012 * (i % 3)) / d;
  return [[p.x, p.y, p.z], [p.x * 0.5 + dx * k * 0.5, p.y + 0.05, CZ + dz * (0.5 + 0.5 * k)], [dx * k, y, CZ + dz * k]];
}
let LCURVE = null;

// the vials alone (all that is drawn from afar); returns the light the device has: its power's, a quarter when switched off
function glass(dev, v) {
  const lit = (0.25 + 0.75 * v.q[ON]) * dev.glowK;
  v.dropDv.uI += glowStep(1.1 * lit - v.dropDv.uI);
  v.haloDv.uI += glowStep(1.3 * lit - v.haloDv.uI);
  return lit;
}

// every light of the body one frame nearer what the device's power gives it (a broken machine's sink with
// glowK, the script's too)
function lights(dev, v) {
  const lit = glass(dev, v);
  v.deskDv.uI += glowStep((0.35 + (dev.gBroken ? 0 : v.s.glow)) * lit - v.deskDv.uI);
  v.hoodDv.uInner += glowStep(0.2 * lit - v.hoodDv.uInner);
  if (dev.gBroken) v.swarmDv.uI *= 0.97;
}

// the lectern: each column lit to its share, the rest of it a trace
function columns(v) {
  const P = v.pal, a = v.desk.instanceColor.array, cur = v.deskNow;
  let any = false;
  for (let i = 0; i < 5 * BARS; i++) {
    const c = i < BARS ? 0 : i < 2 * BARS ? 1 : i < 3 * BARS ? 2 : i < 4 * BARS ? 3 : 4, up = i - c * BARS, on = v.c[c] * BARS > up + 0.01, T = P[c];
    for (let k = 0; k < 3; k++) {
      const n = i * 3 + k, d = (c === 4 ? (on ? 0.34 : 0.03) : T[k] * (on ? 0.95 : 0.06)) - cur[n];
      if (d < 0.0005 && d > -0.0005) continue;
      cur[n] += Math.max(-0.06, Math.min(0.06, d)); a[n] = cur[n]; any = true;
    }
  }
  if (any) v.desk.instanceColor.needsUpdate = true;
}

// one lit vial at the front of the drum goes out before the visitor's eyes, and the script swells
function dark(v) {
  const s = v.s, front = ((Math.PI - v.drum.rotation.y) % TAU + TAU) % TAU, col = Math.floor(front / PITCH) % COLS;
  v.q[OUT] = -1;
  for (let k = 0; k < ROWS && v.q[OUT] < 0; k++) { const i = col * ROWS + (4 + (k % 2 ? 1 + (k >> 1) : ROWS - (k >> 1))) % ROWS; if (v.cls[i] !== 4) v.q[OUT] = i; }
  s.miss = MISS_S; s.swarm = Math.max(s.swarm, SWARM_S);
}

// the shares the server sends laid over the drum's whole vials: how many of each colour, and the fewest vials changed to get there
function share(v, c) {
  let moved = false;
  for (let k = 0; k < 5; k++) { const x = c01(c ? c[k] : k === 4 ? 1 : 0); if (Math.abs(x - v.c[k]) > 1e-4) { v.c[k] = x; moved = true; } }
  if (!moved) return;
  let sum = 0, tot = 0;
  for (let k = 0; k < 5; k++) sum += v.c[k];
  for (let k = 0; k < 4; k++) { v.want[k] = sum > 0 ? Math.round(v.c[k] / sum * LIVE) : 0; if (tot + v.want[k] > LIVE) v.want[k] = LIVE - tot; tot += v.want[k]; }
  v.want[4] = LIVE - tot;
  v.have.fill(0);
  for (let j = 0; j < LIVE; j++) v.have[v.cls[v.order[j]]]++;
  let to = 0;
  for (let j = 0; j < LIVE; j++) {
    const i = v.order[j], k = v.cls[i];
    if (v.have[k] <= v.want[k]) continue;
    while (to < 5 && v.have[to] >= v.want[to]) to++;
    if (to > 4) break;
    v.have[k]--; v.have[to]++; v.cls[i] = to;
  }
}

// every vial's colour one frame nearer its own (the light rule: at most 0.2 a frame, less for a vial that dies)
function paint(v) {
  const P = v.pal, gone = v.q[OUT];
  let any = fade(v, gone, P);
  for (let i = 0; i < N; i++) {
    if (SOCK[i].dead || i === gone) continue;
    if (near1(v, i, P[v.cls[i]], v.cls[i] === 4 ? 1 : v.lum[i], 0.06)) any = true;
  }
  if (any) { v.drops.instanceColor.needsUpdate = true; v.halos.instanceColor.needsUpdate = true; }
}

// the vial that is going out before the visitor's eyes, in FADE_S
function fade(v, i, P) { return i >= 0 && near1(v, i, P[4], 1, 1 / (FADE_S * 60)); }

// one vial's light a step of at most cap nearer the colour T at strength L; whether it moved
function near1(v, i, T, L, cap) {
  const a = v.drops.instanceColor.array, b = v.halos.instanceColor.array, cur = v.now;
  let any = false;
  for (let k = 0; k < 3; k++) {
    const n = i * 3 + k, d = T[k] * L - cur[n];
    if (d < 0.0005 && d > -0.0005) continue;
    cur[n] += Math.max(-cap, Math.min(cap, d));
    a[n] = cur[n]; b[n] = cur[n]; any = true;
  }
  return any;
}

// a glassy tick a tooth, under it the thin ringing of so much glass
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 1318 + dev.seed % 9; o2.type = 'sine'; o2.frequency.value = 1327 + dev.seed % 7;
    o.connect(gain); o2.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, gain] };
  }
  const run = v ? v.s.run : 0;
  dev.snd.gain.gain.setTargetAtTime(0.0035 * k * run, c.currentTime, 0.4);
  if (v && v.s.tooth !== v.heard) {
    v.heard = v.s.tooth;
    const e = au.vol.effects;
    if (e > 0.01) { au._burst(3100 + 260 * (Math.floor(v.s.tooth) % 5), 0.05, 0.07 * k / e, 14); au._burst(620, 0.03, 0.05 * k / e, 5); }
  }
}

// kind_inmost.js - the Inmost Heart: the Vital Column grown into one heart, four metres across, hung in the shaft of the hive.
// The ventricles below, a waist at the landing's rail, two atria above; four great vessels out of its crown and one root down;
// six chitin bands grown from a keel of bone hold it. On the landing's side the muscle stands open: a window with a rim of
// bone, and in it a chamber of trabecular ribs, a valve ring and its chordae drawn as cables, and a rigid ribbed bone couch
// with a woman resting on it. Nothing closes round her: a band at each wrist reads her pulse, and two cables carry it to the wall.
//
// WHAT EACH PART SHOWS: the beat of the muscle - st.bpm, her own; its depth - st.fl; the arteries' light and the front that
// runs down them each beat - st.fl; a ragged, shallow beat - her fear (st.tp stands for it out here); an idle beat on its own
// and a dim window - st.ho, a handover; the arteries fading to embers - st.stop; froth at the crown's joints - st.bleed.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, withAttr, sweep, latheX, tubeGrid, pathArc, rootFlare, boneKnot, ribBand, longBone, knuckles, conduit, collarAt,
  cableBundle, vertebralArch, seatGeo, seeded } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';

// ---- the plan of the body, in metres about the column's axis: x to a visitor's right, y up from the hub, z toward the landing
const SEAT_Y = 1.0, SEAT_Z = 1.15;                 // her seat: dev_inmost.SEAT says the same
const COUCH_H = 0.55;                              // SEATS.couch.h
const WIN = [0, 1.55, 0];                          // the middle the window is cut from: every wall point is a direction from here
const VALVE = [0, 2.72, 0.3], VALVE_R = 0.62;
const COCK = [-1.42, 3.0, 1.72];                   // where the main's branch leaves the muscle for the console
const POST = [0.5, 2, 5.5];                        // the console's foot: the anchor cell on the landing (deck2.heart: hub 5 in, 2 down)
const SULCUS = 2.76;                               // the groove between the ventricles and the atria: the coronary trunks lie in it

// ---- the muscle: one skin over six masses (a smooth union of ellipsoids); [centre, radii, lean about z]
const MASS = [
  [[0.42, -0.2, -0.1], [1.72, 2.95, 1.74], 0.36],  // the left ventricle, its apex far to a visitor's right
  [[-0.5, 0.75, 0.42], [1.62, 2.2, 1.66], 0.24],   // the right ventricle, forward
  [[-1.12, 3.1, -0.1], [1.08, 1.4, 1.16], 0.2],    // the right atrium, low and long at the side
  [[0.72, 3.72, -0.72], [1.3, 0.84, 1.02], -0.12], // the left one, high and behind
  [[0.02, 3.3, 0.35], [1.0, 1.2, 1.1], 0],         // the root of the great vessels between them
  [[0.95, 2.6, -0.05], [1.0, 1.25, 1.25], 0.2],    // the shoulder under the left one
].map(([c, r, l]) => ({ c, r, m: Math.min(...r), cs: Math.cos(l), sn: Math.sin(l) }));
function field(x, y, z) {
  let d = 9;
  for (let i = 0; i < 6; i++) {
    const M = MASS[i], dx = x - M.c[0], dy = y - M.c[1], dz = z - M.c[2], u = (dx * M.cs + dy * M.sn) / M.r[0], w = (dy * M.cs - dx * M.sn) / M.r[1], t = dz / M.r[2];
    const e = (Math.sqrt(u * u + w * w + t * t) - 1) * M.m, k = 0.34, h = Math.max(0, Math.min(1, 0.5 + 0.5 * (d - e) / k));
    d = d * (1 - h) + e * h - k * h * (1 - h);
  }
  return d;
}
// how far the skin is along a ray (bisection; the masses are star-shaped from any point the plan uses)
function skin(o, dx, dy, dz, far = 6) {
  let a = 0, b = far;
  for (let i = 0; i < 20; i++) { const m = (a + b) / 2; if (field(o[0] + dx * m, o[1] + dy * m, o[2] + dz * m) < 0) a = m; else b = m; }
  return (a + b) / 2;
}
// a point of the skin at the azimuth az (0 at the landing, + to a visitor's right) and the height y, `off` metres out of it
const AXIS = [[-3.0, 0.75], [-1.5, 0.45], [0, 0.1], [3, 0], [5, 0]];
const axisX = (y) => { for (let i = 1; i < AXIS.length; i++) if (y <= AXIS[i][0] || i === AXIS.length - 1) { const [y0, x0] = AXIS[i - 1], [y1, x1] = AXIS[i], t = Math.max(0, Math.min(1, (y - y0) / (y1 - y0))); return x0 + (x1 - x0) * t; } return 0; };
const O3 = [0, 0, 0];
function on(az, y, off = 0) {
  O3[0] = axisX(y); O3[1] = y; O3[2] = 0;
  const s = Math.sin(az), c = Math.cos(az), r = skin(O3, s, 0, c, 4) + off;
  return [O3[0] + s * r, y, c * r];
}
// the window's half-angle round its middle (phi 0 to the right, PI/2 up): a rounded arch, broad at the sill
const winA = (phi) => { const c = Math.cos(phi), s = Math.sin(phi); return 0.54 + 0.07 * c * c + (s > 0 ? 0.05 * s : 0.02 * s) - 0.05 * Math.pow(Math.sin(2 * phi), 2) * (s > 0 ? 1 : 0.2); };
const winDir = (phi, th) => { const s = Math.sin(th); return [Math.cos(phi) * s, Math.sin(phi) * s, Math.cos(th)]; };
const rimAt = (phi, out = 0, th = 0) => { const d = winDir(phi, winA(phi) + th), r = skin(WIN, d[0], d[1], d[2]) + out; return [WIN[0] + d[0] * r, WIN[1] + d[1] * r, WIN[2] + d[2] * r]; };
// the chamber's inner face: a squared hollow (a floor she can set her feet on, a high back)
const CAV = [[0, 1.58, 0.55], [1.28, 1.36, 1.35]];
const cavity = (d) => { const p = 3.1, k = Math.pow(Math.abs(d[0]) / CAV[1][0], p) + Math.pow(Math.abs(d[1]) / CAV[1][1], p) + Math.pow(Math.abs(d[2]) / CAV[1][2], p), r = Math.pow(k, -1 / p);
  // (and never nearer the outer skin than a hand's breadth of muscle)
  const q = [CAV[0][0] + d[0] * r, CAV[0][1] + d[1] * r, CAV[0][2] + d[2] * r], e = [q[0] - WIN[0], q[1] - WIN[1], q[2] - WIN[2]], L = Math.hypot(e[0], e[1], e[2]) || 1, m = skin(WIN, e[0] / L, e[1] / L, e[2] / L) - 0.3;
  return L <= m ? q : [WIN[0] + e[0] * m / L, WIN[1] + e[1] * m / L, WIN[2] + e[2] * m / L];
};

// ---- the bands' heights: [height, tilt to the right, tilt back, half-width]; the window interrupts the second and the third
const BANDS = [[3.45, 0.2, -0.04, 0.12], [2.1, 0.13, 0.02, 0.1], [1.0, 0.2, 0.05, 0.11], [-0.5, 0.17, 0.1, 0.13], [-1.3, 0.22, 0.05, 0.105], [-1.98, 0.24, 0.0, 0.09]];
// (the heart hangs askew: its groove and its bands climb to a visitor's right)
const sulcY = (az) => SULCUS + 0.3 * Math.sin(az);
const bandY = (b, az) => b[0] + b[1] * Math.sin(az) * 2 + b[2] * Math.cos(az) * 2;

// a surface from rows of points (closed round): smooth normals from the grid itself, aT / aW a row or a point at a time
function grid(rows, at, aw, girth, uv = 1) {
  const nr = rows.length, nc = rows[0].length, n = nr * nc, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uvs = new Float32Array(n * 2), T = new Float32Array(n), W = new Float32Array(n), K = new Float32Array(n), idx = [];
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), P = (i, j) => rows[i][j];
  const vv = new Float32Array(nc);
  for (let i = 0; i < nr; i++) {
    for (let j = 0; j < nc; j++) {
      const k = i * nc + j, p = P(i, j), i0 = Math.max(0, i - 1), i1 = Math.min(nr - 1, i + 1), j0 = j > 0 ? j - 1 : nc - 2, j1 = j < nc - 1 ? j + 1 : 1;
      a.set(P(i1, j)[0] - P(i0, j)[0], P(i1, j)[1] - P(i0, j)[1], P(i1, j)[2] - P(i0, j)[2]);
      b.set(P(i, j1)[0] - P(i, j0)[0], P(i, j1)[1] - P(i, j0)[1], P(i, j1)[2] - P(i, j0)[2]);
      c.crossVectors(b, a); if (c.lengthSq() < 1e-14) c.copy(a.set(p[0] - WIN[0], p[1] - WIN[1], p[2] - WIN[2])); c.normalize().multiplyScalar(uv);
      pos.set(p, k * 3); nor[k * 3] = c.x; nor[k * 3 + 1] = c.y; nor[k * 3 + 2] = c.z; uvs[k * 2] = j / (nc - 1) * girth; uvs[k * 2 + 1] = i > 0 ? vv[j] += Math.hypot(p[0] - P(i - 1, j)[0], p[1] - P(i - 1, j)[1], p[2] - P(i - 1, j)[2]) : 0; T[k] = at(p, i / (nr - 1)); W[k] = aw(p, i / (nr - 1));
      if (i < nr - 1 && j < nc - 1) { if (uv > 0) idx.push(k, k + 1, k + nc, k + 1, k + nc + 1, k + nc); else idx.push(k, k + nc, k + 1, k + 1, k + nc, k + nc + 1); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  g.setAttribute('aT', new THREE.BufferAttribute(T, 1)); g.setAttribute('aW', new THREE.BufferAttribute(W, 1)); g.setAttribute('aK', new THREE.BufferAttribute(K, 1)); g.setIndex(idx);
  return g;
}
const still = (g, t = 0) => withAttr(withAttr(withAttr(g, 'aT', t), 'aW', 0), 'aK', 0);

// ---- the muscle's skin with its window, and the great vessels grown out of its crown (one flesh; the vessels hold still)
const VESSELS = [   // [path, radius at the root, at the end, seed]: two arch into the column's wall, two go straight up
  [[[0.05, 3.2, 0.35], [0.0, 4.3, 0.52], [0.18, 5.12, 0.32], [0.62, 5.42, -0.45], [1.15, 5.15, -1.3], [1.5, 4.7, -2.0]], 0.6, 0.46, 3],        // the great arch
  [[[0.62, 3.1, 0.7], [0.55, 3.95, 1.02], [0.08, 4.62, 0.98], [-0.72, 4.98, 0.3], [-1.35, 4.9, -0.7], [-1.72, 4.55, -1.7]], 0.5, 0.4, 5],     // the second, crossing before it
  [[[-1.25, 3.9, -0.35], [-1.3, 4.7, -0.45], [-1.22, 5.4, -0.55], [-1.25, 6.0, -0.55]], 0.46, 0.42, 7],
  [[[1.3, 3.8, -0.5], [1.5, 4.5, -0.42], [1.62, 5.2, -0.3], [1.6, 6.0, -0.25]], 0.42, 0.4, 9],
];
const EARS = [[[on(1.75, 3.75, -0.1), on(1.35, 3.6, -0.02), on(0.95, 3.38, 0), on(0.6, 3.28, -0.05)], 0.36, 1], [[on(-1.4, 3.1, -0.1), on(-1.05, 3.32, 0), on(-0.72, 3.6, 0), on(-0.42, 3.8, -0.06)], 0.32, 2]];
const ROOT = [[0.82, -2.45, -0.15], [0.86, -3.0, -0.12], [0.55, -3.55, -0.05], [0.3, -4.05, 0]];
const vesselR = (v, q) => (t, a) => { const [, r0, r1] = v; return (r0 + (r1 - r0) * t + 0.22 * Math.exp(-t * 9)) * (1 + (q < 0.7 ? 0 : 0.045 * Math.cos(a * 5 + t * 5) + 0.05 * Math.cos(t * 44))); };
function muscle(q) {
  const far = q < 0.7, nc = far ? 28 : 60, nr = far ? 13 : 30, rows = [], list = [];
  // the lip first (from the chamber's edge out to the rim), then the skin from the rim round to the back
  for (let i = 0; i <= nr; i++) {
    const u = i / nr, row = [];
    for (let j = 0; j <= nc; j++) {
      const phi = (j % nc) / nc * TAU, a0 = winA(phi), th = a0 + (Math.PI - a0) * (0.82 * u + 0.18 * u * u), d = winDir(phi, th);
      let r = skin(WIN, d[0], d[1], d[2]);
      const x = d[0] * r, y = WIN[1] + d[1] * r, z = d[2] * r, az = Math.atan2(x, z), e = Math.min(1, u * 7);
      // the muscle's swirl of fibre, the groove of the sulcus, the seams the bands press, a swollen lip at the window
      const low = Math.max(0, Math.min(1, (sulcY(az) - y) / 0.6)), up = 1 - low;
      let o = 0.05 * low * Math.cos(9 * az + 2.6 * y) * e + 0.035 * up * Math.cos(y * 13 + 3 * Math.sin(az * 2)) * e - 0.1 * Math.exp(-(((y - sulcY(az)) / 0.17) ** 2)) * e;
      if (!far) for (const b of BANDS) o -= 0.055 * Math.exp(-(((y - bandY(b, az)) / (b[3] * 1.3)) ** 2)) * e;
      o += 0.1 * Math.exp(-u * 26);
      r += o;
      row.push([WIN[0] + d[0] * r, WIN[1] + d[1] * r, WIN[2] + d[2] * r]);
    }
    rows.push(row);
  }
  const beat = (p) => { const az = Math.atan2(p[0], p[2]); let w = 1; for (const b of BANDS) w *= 1 - 0.8 * Math.exp(-(((p[1] - bandY(b, az)) / (b[3] * 1.6)) ** 2)); return w; };
  list.push(grid(rows, (p) => { const t = Math.max(0, Math.min(1, (p[1] - 2.5) / 0.7)); return t * t * (3 - 2 * t); }, (p, u) => beat(p) * Math.min(1, Math.max(0, (u - 0.03) * 7)), 9));
  for (const v of VESSELS) list.push(still(tubeGrid(v[0], vesselR(v, q), { nseg: far ? 8 : 15, radial: far ? 7 : 12, minRadial: 6, q: 1, aW: () => 0 }), 1));
  list.push(still(tubeGrid(ROOT, (t, a) => (0.62 - 0.2 * t + 0.2 * Math.exp(-t * 6)) * (1 + (far ? 0 : 0.06 * Math.cos(a * 5 + t * 4))), { nseg: far ? 4 : 12, radial: far ? 7 : 14, minRadial: 6, q: 1 }), 0));
  // the two ears of the atria, laid forward over the groove: a crimped fold each
  for (const [pts, r, sd] of EARS) list.push(still(tubeGrid(pts, (t, a) => r * Math.pow(Math.sin(Math.PI * Math.min(1, 0.1 + t * 0.9)), 0.6) * (1 + (far ? 0 : 0.13 * Math.cos(t * 30 + sd) + 0.07 * Math.cos(a * 4 + t * 8))) * (0.55 + 0.45 * Math.abs(Math.cos(a))), { nseg: far ? 5 : 15, radial: far ? 6 : 9, minRadial: 6, cap: true, q: 1 }), 1));
  list.push(chamber(q));
  if (!far) list.push(...inside());
  return mergeX(list);
}
// the chamber: the lip turned in from the rim, then the inner face, ridged where the trabeculae stand
function chamber(q) {
  const far = q < 0.7, nc = far ? 20 : 42, rows = [];
  for (let i = 0; i <= (far ? 5 : 13); i++) {
    const u = i / (far ? 5 : 13), row = [];
    for (let j = 0; j <= nc; j++) {
      const phi = (j % nc) / nc * TAU, a0 = winA(phi), A = rimAt(phi, 0.09), th = a0 * 1.35 + (Math.PI - a0 * 1.35) * u, B = cavity(winDir(phi, th));
      const k = Math.max(0, 1 - u * 4.5), kk = k * k * (3 - 2 * k), w = far ? 0 : 0.03 * Math.cos(phi * 11 + u * 5) * Math.min(1, u * 4) * (1 - u);
      row.push([A[0] * kk + (B[0] * (1 - w)) * (1 - kk), A[1] * kk + B[1] * (1 - kk), A[2] * kk + B[2] * (1 - kk)]);
    }
    rows.push(row);
  }
  return grid(rows, () => 0, () => 0, 6, -1);
}

// what is flesh inside it: the mound behind the couch, the valve's three leaflets
const LEAVES = [0, 1, 2].map((k) => {
  const a = k / 3 * TAU + 0.52, rows = [], n = 9, m = 4;
  for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1, row = []; for (let j = 0; j <= m; j++) { const v = j / m, az = a + u * 1.0 * (1 - 0.35 * v), rr = VALVE_R * (1 - 0.62 * v * (1 - 0.35 * u * u)); row.push([VALVE[0] + Math.sin(az) * rr, VALVE[1] - 0.42 * v * v * (1 - 0.45 * u * u) - 0.02, VALVE[2] + Math.cos(az) * rr]); } rows.push(row); }
  return rows;
});
function inside() {
  const list = LEAVES.map(sheet);
  list.push(still(tubeGrid([[0, 0.05, 0.02], [0, 0.5, 0], [0, 0.95, -0.02], [0, 1.24, -0.08]], (t, a) => (0.86 - 0.05 * t - 0.62 * Math.pow(Math.max(0, (t - 0.8) / 0.2), 2)) * (1 + 0.05 * Math.cos(a * 9 + t * 4)), { nseg: 7, radial: 24, q: 1, cap: true })));
  return list;
}

// ---- the coronary arteries: two trunks out of the root of the great arch, round in the sulcus; fourteen branches down the
// ventricles, each forking; aT in metres from the root, so one front runs down all of them with each beat
function arteries(q) {
  const far = q < 0.7, list = [], rnd = seeded(41), out = [];
  const lay = (pts, r0, r1, from) => {
    const g = sweep(pts, (t) => r0 + (r1 - r0) * t, { radial: far ? 3 : 4, segs: far ? 1.6 : 3.2, maxSegs: 40, aT: 'metres' }), a = g.attributes.aT.array;
    for (let i = 0; i < a.length; i++) a[i] += from;
    list.push(g); out.push(pts);
    return a[a.length - 1];
  };
  for (const s of [-1, 1]) {
    const trunk = [on(s * 0.1, 3.05, 0.03)], AZ = [];
    for (let i = 0; i <= 12; i++) trunk.push(on(s * (0.22 + i / 12 * 2.75), sulcY(s * (0.22 + i / 12 * 2.75)) + 0.06 * Math.sin(i * 1.7 + s), -0.03));
    lay(trunk, 0.066, 0.03, 0);
    for (let k = 0; k < 7; k++) AZ.push(0.74 + k * 0.38 + 0.07 * Math.sin(k * 2.3 + s));
    AZ.forEach((az0, k) => {
      // (long ones and short ones, each wandering its own way down toward the apex, never two alike)
      const pts = [], n = 10, y0 = sulcY(s * az0), y1 = [-0.75, 0.75, -1.85, 0.1, -1.2, 1.2, -1.6][(k + (s > 0 ? 3 : 0)) % 7], turn = k === 0 ? -0.62 : (rnd() - 0.62) * 1.1, w = rnd() * TAU, A = 0.09 + 0.09 * rnd();
      for (let i = 0; i <= n; i++) { const t = i / n, y = y0 + (y1 - y0) * t; pts.push(on(s * (az0 + turn * t * t * (k === 0 ? 1.0 : 0.8) + A * Math.sin(w + t * 8.5) * Math.min(1, t * 3)), y, 0.018 - 0.045 * Math.exp(-t * 14))); }
      const from = 0.4 + az0 * 1.9;
      lay(pts, 0.046, 0.013, from);
      if (far) return;
      for (const [t0, dz, dy] of [[0.3, 0.3, -0.75], [0.6, -0.27, -0.6]]) {
        const j = Math.round(t0 * n), p = pts[j], a = Math.atan2(p[0] - axisX(p[1]), p[2]), tw = [];
        for (let i = 0; i <= 4; i++) tw.push(on(a + s * dz * Math.pow(i / 4, 0.75) + 0.03 * Math.sin(i * 2.2 + k), p[1] + dy * i / 4 * (0.8 + 0.3 * rnd()), 0.014));
        lay(tw, 0.026, 0.007, from + t0 * 3.6);
      }
    });
  }
  // the light in the window's lip: the same blood, coming round the rim last
  const lip = []; for (let i = 0; i < 40; i++) { const p = rimAt(i / 40 * TAU, -0.16, -0.05); lip.push(p); }
  lay(lip.concat([lip[0]]), 0.02, 0.02, 1.2);
  return mergeX(list);
}
const ARTERY_LEN = 9.4;

function shapes(g) {
  if (g.inmost_muscle) return;
  g.inmost_muscle = muscle(1); g.inmost_muscleFar = muscle(0.45);
  g.inmost_art = arteries(1); g.inmost_artFar = arteries(0.45);
  g.inmost_cuff = mergeX([latheX([[0.9, -0.55], [1.12, -0.5], [1.22, -0.2], [1.12, 0], [1.22, 0.2], [1.12, 0.5], [0.9, 0.55]], { seg: 12 }), boneKnot([0, 0, 1.25], 0.4, { seed: 3, q: 0.7 })].map((x) => still(x)));
}

// where the wrists' cables end: on the two pillars beside the couch
const PILLAR = [0.86, 1.32, 0.18];
const CAP = [new THREE.Vector3(-PILLAR[0], PILLAR[1], PILLAR[2]), new THREE.Vector3(PILLAR[0], PILLAR[1], PILLAR[2])];
const REST = [new THREE.Vector3(-0.33, 1.2, 1.5), new THREE.Vector3(0.33, 1.2, 1.5)];
const JOINTS = VESSELS.map((v) => v[0][1]);        // the crown's joints: a bled main froths here
const NP = 160;
const LAMP = new THREE.Vector3(0.1, 2.5, 1.35), LAMP_C = rawCol(2.5, 1.62, 0.92);

const KIND = {
  tier: 'hero', at: [0, 1.4, 0], origin: [-0.5, 0, 0.5],
  lod: { build: 110, full: 70, any: 130, imp: 200, span: 'column' },
  far: true, carried: true,
  seats: [seat(0, SEAT_Y, SEAT_Z, Math.PI)], pose: 'inmost',
  standin: { on: 'calm', off: 'calm', mix: [['endure', 0.2]] },
  demo: { st: { bpm: 62, fl: 0.82, tp: 0.25, ho: 0, stop: 0, bleed: 0 }, st2: { bpm: 104, fl: 0.45, tp: 0.6, ho: 0, stop: 0, bleed: 1 }, occ: 1, g: { ax: [-1, -2, -5] } },
  reads: ['bpm', 'fl', 'tp', 'ho', 'stop', 'bleed'],
  budget: { draws: 14, drawsFar: 4, tris: 30000, verts: 32000, vertsFar: 6000 },
  low: -4.1,
  view: [1.25, 13.4, 0.08, Math.PI + 0.12, 0.75], detail: [0, 1.7, 1.5, 3.2, Math.PI, 0.18], cam: [9.5, 3.4, -0.18],
  beacons: [[0, 1.7, 2.2, 4.5, '#6dff9a', (d) => (d.vis ? d.vis.s.lit : c01(d.st.fl)) * d.glowK]],
  pick: [[-2.2, 0.1, -2.0, 2.2, 3.2, 2.2], [-2.2, 3.2, -1.7, 2.2, 4.8, 1.4], [-1.6, -2.7, -1.8, 2.1, 0.1, 1.9], [0, 2, 5.1, 1, 3.4, 5.9]],
  // (points are measured from the anchor cell: all the work is done from the landing, at the console, never at her)
  service: { bleed: ['valve', [0, 1.15, 0.1]], restart: ['brace', [0, 1.25, 0.16]], keep: ['tend', [0.28, 1.1, 0.1]], _: ['probe', [-0.2, 1.1, 0.1], 'wand'] },

  // (hung in the hive the tile names the column's axis, and the console stands out on the landing; without that there is no landing)
  variant: (dev) => (dev.g && Array.isArray(dev.g.ax) ? 'landing' : ''),

  parts(q, variant) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], qb = far ? q : 0.75;
    // ---- the six bands, each grown out of the keel behind, thickest at the sides; the window's rim takes the ends of two
    BANDS.forEach((b, i) => {
      const cut = i === 1 || i === 2, a0 = cut ? 0.76 : -Math.PI, a1 = cut ? TAU - 0.76 : Math.PI, n = far ? 14 : 30, pts = [];
      for (let k = 0; k <= n; k++) { const az = a0 + (a1 - a0) * k / n; pts.push(on(az, bandY(b, az), 0.035)); }
      // (a plated band: broad across the muscle, a ridge along its middle, notched a scale at a time)
      const w = (t) => b[3] * (cut ? 0.75 + 0.35 * Math.sin(Math.PI * t) : 1) * (far ? 1.2 : 1.12 + 0.34 * ((t * (cut ? 12 : 15)) % 1));
      chitin.push(sweep(pts, w, { closed: !cut, nseg: far ? 18 : cut ? 36 : 40, radial: far ? 4 : 5, cap: cut, up: [0, 1, 0], q: 1,
        profile: far ? undefined : (a) => [Math.cos(a), 0.3 * Math.sin(a) * (1 + 0.5 * Math.pow(Math.abs(Math.sin(a)), 5))] }));
      if (far) return;
      // clasps of bone where a band crosses the great grooves, and at the rim
      for (const az of cut ? [0.8, -0.8, 2.0, -2.0] : i === 0 ? [0.95, -1.1, 2.1, -2.2] : [0.35, -0.75, 1.55, -1.8]) {
        const y = bandY(b, az), h = b[3] * 1.5;
        bone.push(ribBand([on(az - 0.03, y + h, 0.02), on(az, y + h * 0.4, 0.13), on(az, y - h * 0.4, 0.13), on(az + 0.03, y - h, 0.02)], 0.05, { q: 0.5, segs: 10, tip: 0.7, radial: 5, up: [Math.sin(az), 0, Math.cos(az)] }));
      }
    });
    // ---- the keel: a spine down the muscle's back, where every band is rooted
    const back = []; for (let k = 0; k <= 7; k++) back.push(on(Math.PI - 0.06 * Math.sin(k), 3.5 - k * 0.86, 0.06));
    if (far) bone.push(sweep(back, (t) => 0.15 - 0.06 * t, { radial: 4, segs: 3, q: 1 }));
    else {
      bone.push(vertebralArch(back, { q: 0.4, pitch: 0.36, scale: (t) => 2.5 - 1.0 * t, back: [0, 0, -1] }));
      chitin.push(sweep(back, (t) => 0.17 - 0.07 * t, { radial: 6, segs: 5, q: 1 }));
    }
    // ---- the window's rim: a ring of bone grown out of the muscle, its knuckles, and the buttress ribs that carry it
    const rim = []; for (let k = 0; k < 48; k++) rim.push(rimAt(k / 48 * TAU, 0.06));
    bone.push(sweep(rim.concat([rim[0]]), (t) => 0.09 * (far ? 1 : 0.72 + 0.5 * Math.pow(Math.abs(Math.sin(t * TAU * 11)), 0.6)), { closed: true, nseg: far ? 22 : 70, radial: far ? 4 : 6, q: 1 }));
    if (!far) {
      const blade = []; for (let k = 0; k < 36; k++) blade.push(rimAt(k / 36 * TAU, -0.06, -0.055));
      chitin.push(sweep(blade.concat([blade[0]]), 0.062, { closed: true, nseg: 44, radial: 6, q: 1 }));                       // (the dark lip inside it)
    }
    const nb = far ? 6 : 13;
    for (let k = 0; k < nb; k++) {
      const phi = (k + 0.5) / nb * TAU, lean = 0.16 * Math.sin(k * 2.3), L = 0.36 + 0.14 * Math.sin(k * 1.9), pts = [rimAt(phi, 0.06, -0.06), rimAt(phi + lean * 0.3, 0.17, 0.09), rimAt(phi + lean * 0.7, 0.14, L * 0.62), rimAt(phi + lean, -0.02, L)];
      const d = winDir(phi, winA(phi));
      bone.push(ribBand(pts, 0.066, { q: far ? 0.4 : 0.6, segs: 13, tip: 0.2, radial: 5, up: [d[1], -d[0], 0], keelSide: k % 2 ? 1 : -1, head: 1.5 }));
    }
    // ---- in the chamber: the couch on its plinth
    const couch = seatGeo('couch', { q: far ? 0.3 : 0.52, seed: 21 }), turn = (g) => g.rotateY(Math.PI).translate(0, SEAT_Y - COUCH_H, SEAT_Z);
    couch.back.translate(...couch.hinge); couch.backPad.translate(...couch.hinge);
    bone.push(turn(couch.frame), turn(couch.back)); chitin.push(turn(couch.pad), turn(couch.backPad));
    if (!far) {
      // (the plinth: a knuckled drum of bone, so that the couch grows from the chamber's floor; a rest for her feet)
      bone.push(latheX([[0.74, 0.1], [0.66, 0.24], [0.6, 0.34], [0.62, 0.42], [0.55, 0.455], [0, 0.46]], { seg: 26, q: 1 }).translate(0, 0, SEAT_Z + 0.08));
      bone.push(knuckles(pathArc([0, 0.4, SEAT_Z + 0.08], 0.62, 0, TAU, 40), { closed: true, r: 0.05, pitch: 0.22, out: [0, 1, 0], q: 0.45, seg: 6, seed: 5 }));
      // the root of the chamber: a mound of muscle behind the couch, ribbed with bone, that its back grows from
      for (let k = 0; k < 7; k++) { const a = Math.PI / 2 + (k + 0.5) / 7 * TAU, c = Math.sin(a), d = Math.cos(a); bone.push(ribBand([[c * 0.98, 0.2, d * 0.98], [c * 0.93, 0.7, d * 0.93], [c * 0.78, 1.08, d * 0.78], [c * 0.22, 1.26, d * 0.22 - 0.05]], 0.05, { q: 0.5, segs: 8, radial: 6, tip: 0.4, up: [-d, 0, c], keelSide: 1 })); }
      // the rest for her feet: a bar of bone on two struts grown out of the drum
      bone.push(longBone([-0.36, 0.715, 1.8], [0.36, 0.715, 1.8], { r: 0.036, q: 0.5, bow: 0, seed: 4 }));
      for (const sx of [-1, 1]) bone.push(ribBand([[sx * 0.34, 0.36, 1.5], [sx * 0.4, 0.5, 1.72], [sx * 0.31, 0.7, 1.81]], 0.04, { q: 0.45, segs: 16, radial: 6, tip: 0.8, up: [1, 0, 0] }));
      // the trabeculae: ribs up the chamber's wall from the floor to the valve ring, forking, no two alike
      for (let k = 0; k < 11; k++) {
        const a = Math.PI + (k - 5) * 0.43, wob = 0.12 * Math.sin(k * 2.9), pts = [], din = (az, y) => { const s = Math.sin(az), c = Math.cos(az), p = cavity([s, y, c]); const m = 0.955; return [CAV[0][0] + (p[0] - CAV[0][0]) * m, CAV[0][1] + (p[1] - CAV[0][1]) * m, CAV[0][2] + (p[2] - CAV[0][2]) * m]; };
        for (let i = 0; i <= 5; i++) pts.push(din(a + wob * Math.sin(i * 1.3), -1.5 + i * 0.62));
        pts.push([VALVE[0] + Math.sin(a) * VALVE_R * 1.05, VALVE[1] + 0.02, VALVE[2] + Math.cos(a) * VALVE_R * 1.05]);
        bone.push(ribBand(pts, 0.05 + 0.014 * Math.sin(k * 1.7), { q: 0.6, segs: 8, radial: 6, tip: 0.55, up: [-Math.cos(a), 0, Math.sin(a)], keelSide: 1 }));
        if (k % 2 && k < 10) { const b1 = pts[2], c = din(a + 0.4, 0.35); bone.push(ribBand([b1, din(a + 0.16, -0.05), c], 0.032, { q: 0.55, segs: 9, radial: 6, tip: 0.5, up: [-Math.cos(a), 0, Math.sin(a)] })); }
      }
      // the valve: a ring of bone overhead, three leaflets drawn down from it, and the cables that hold them to two pillars
      bone.push(sweep(pathArc(VALVE, VALVE_R, 0, TAU, 28), (t) => 0.06 * (1 + 0.25 * Math.pow(Math.abs(Math.sin(t * TAU * 6)), 4)), { closed: true, nseg: 38, radial: 6, q: 1 }));
      for (const s of [-1, 1]) {
        const foot = [s * 0.98, 0.36, 0.16];
        bone.push(tubeGrid([foot, [s * 0.95, 0.75, 0.12], [s * PILLAR[0], PILLAR[1], PILLAR[2]]], (t, a) => (0.17 - 0.1 * t + 0.03 * Math.exp(-(((t - 0.96) / 0.06) ** 2))) * (1 + 0.14 * Math.cos(a * 4 + t * 3)), { nseg: 9, radial: 10, q: 1, cap: true }));
      }
      LEAVES.forEach((rows) => {
        const n = rows.length - 1, m = rows[0].length - 1;
        for (let i = 1; i < n; i += 2) {
          const e = rows[i][m], s = e[0] < 0 ? -1 : 1, top = [s * PILLAR[0] + 0.02 * (i - 4), PILLAR[1] + 0.02, PILLAR[2] + 0.02 * (i - 4)];
          sinew.push(sweep([e, [(e[0] + top[0]) / 2, (e[1] + top[1]) / 2 - 0.015, (e[2] + top[2]) / 2], top], 0.0095, { radial: 4, nseg: 4, q: 1 }));
        }
      });
    }
    // ---- the crown: a vertebral collar at each vessel's root and along it, and where it ends
    VESSELS.forEach((v, i) => {
      const r = vesselR(v, 0.45);
      for (const t of far ? [0.24] : i < 2 ? [0.22, 0.6, 0.985] : [0.42, 0.985]) bone.push(collarAt(v[0], t, r(t, 0) * 1.03, { q: far ? 0.4 : 0.55, spines: far ? 0 : 3, w: 0.13 }));
      if (!far && i !== 1) sinew.push(cableBundle([on([0.5, -0.5, -1.5, 1.6][i], 3.5, 0.02), ...v[0].slice(2, 4).map((p, k) => [p[0] + [0.5, -0.45, -0.42, 0.4][i] * (1 - 0.1 * k), p[1] - 0.1, p[2] + 0.2])], { n: 2, r: 0.045, q: 0.4, bindEvery: 0, clampEvery: 0, seed: i + 3 }).strands);
    });
    // ---- the root below: collars, and the stays that hold the whole weight of it to the shaft
    for (const t of far ? [0.6] : [0.42, 0.72, 0.97]) bone.push(collarAt(ROOT, t, 0.5 - 0.06 * t, { q: far ? 0.4 : 0.6, spines: far ? 0 : 3, w: 0.14 }));
    for (let k = 0; k < (far ? 3 : 6); k++) {
      const a = k / (far ? 3 : 6) * TAU + 0.35, p = on(a, -1.98, 0.02), e = [Math.sin(a) * 2.5, -3.7 - 0.3 * (k % 2), Math.cos(a) * 2.5], m = [(p[0] + e[0]) / 2 + 0.1 * Math.sin(a), (p[1] + e[1]) / 2 - 0.25, (p[2] + e[2]) / 2 + 0.1 * Math.cos(a)];
      if (far) sinew.length = 0; else { const c = cableBundle([p, m, e], { n: 3, r: 0.075, q: 0.4, bindEvery: 0, clampEvery: 0, seed: k + 11 }); sinew.push(c.strands); }
      bone.push(boneKnot(p, 0.13, { q: 0.4, seed: 30 + k }), boneKnot(e, 0.12, { q: 0.4, seed: 40 + k }));
      if (far) chitin.push(sweep([p, m, e], 0.07, { radial: 3, nseg: 3, q: 1 }));
    }
    // ---- the console on the landing: on the block of the anchor cell itself, two horns to brace against and the air cock's
    //      wheel; the main's branch comes to it from the sulcus, over the gap and over the heads of whoever looks in
    if (!far && variant === 'landing') {
      const at = (x, y, z) => [POST[0] + x, POST[1] + y, POST[2] + z], top = at(0, 0.98, -0.06);
      const st = conduit([on(-0.95, SULCUS - 0.1, -0.02), COCK, [-1.0, 4.5, 3.0], [0.0, 4.75, 4.6], at(-0.02, 1.9, -0.42), at(0, 1.0, -0.2)], 0.06, { q: 0.3, ribs: 5, collarEvery: 0.8, flare: [1.2, 1.3], seed: 6 });
      sinew.push(st.sheath); bone.push(st.collars, boneKnot(COCK, 0.11, { q: 0.5, seed: 12 }));
      for (const sx of [-1, 1]) bone.push(ribBand([at(sx * 0.3, 0.97, 0.3), at(sx * 0.41, 1.06, 0.36), at(sx * 0.4, 1.22, 0.38), at(sx * 0.3, 1.33, 0.33)], 0.055, { q: 0.6, segs: 8, radial: 6, tip: 0.35, up: [0, 0, 1], keelSide: sx }));
      const w = at(0, 1.13, 0.02);
      chitin.push(sweep(pathArc(w, 0.17, 0, TAU, 16), 0.022, { closed: true, nseg: 20, radial: 5, q: 1 }), sweep([top, w], 0.04, { radial: 6, nseg: 2, q: 1 }));
      for (let k = 0; k < 3; k++) { const a = k / 3 * TAU + 0.3; chitin.push(sweep([w, [w[0] + 0.17 * Math.sin(a), w[1], w[2] + 0.17 * Math.cos(a)]], 0.014, { radial: 4, nseg: 1, q: 1 })); }
    }
    return { base: far ? { bone, chitin } : { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.fleshDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uPh: 0.01, uAmp: 0.01, uK: 0.01 };
    D._farGeo(v, D._mesh(S.g.inmost_muscle, S.m.mv('flesh', 'BREATHE'), v.fleshDv, v.grp), S.g.inmost_muscleFar);
    v.artDv = { uColor: new THREE.Color('#6dff9a'), uI: 0.01, uSpeed: 0.7, uSpacing: 1.4, uWidth: 0.34, uAmp: 0.3, uFront: -50.5, uFrontW: 0.4, uInner: 0.01, uTyped: 0 };
    D._farGeo(v, D._mesh(S.g.inmost_art, S.m.vein, v.artDv, v.grp), S.g.inmost_artFar);
    v.artC = null;
    // what reads her: a band at each wrist, a cable from each to the pillar beside her
    v.cuffs = D._inst(S.g.inmost_cuff, S.m.chitin, dev.u, 2, v.att);
    v.leads = D._flex(2, 10, 5, S.m.sinew, dev.u, v.att);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.sc = new THREE.Vector3(1, 1, 1);
    // the froth of a bled main
    v.froth = D._points(NP, { uColor: rawCol(0.75, 1, 0.85), uI: 0.01, uSize: 0.24 }, near, dev.seed);
    v.fUp = new Float32Array(NP);
    for (let i = 0; i < NP; i++) v.fUp[i] = v.froth.userData.meta[i * 4 + 3];
    // eased values, all fractions: ph the time into this beat (s), T its length, jit this beat's raggedness, go how much it beats
    v.s = { ph: 0.01, T: 0.97, jit: 0.01, go: 0.99, fl: 0.6, amp: 0.01, lit: 0.31, bl: 0.01, seed: 0.37, kick: 0.01, win: 0.5, up: 0.99, pulse: 0.01 };
    v.beats = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, stop = c01(st.stop), ho = c01(st.ho), her = f.occ[0] ? 1 : 0;
    // 1. the clock of it: her pulse; on its own it idles at 40, stopped it lies still and quivers now and then
    let bpm = typeof st.bpm === 'number' && st.bpm > 20 && st.bpm < 200 ? st.bpm : 40;
    const fear = c01((bpm - 78) / 60);
    s.go += ((stop > 0.5 ? 0.1 : 1) - s.go) * (1 - Math.exp(-dt * (stop > 0.5 ? 1.1 : 0.22)));             // (it stops within three seconds; it takes six beats to come back)
    s.fl += (c01(st.fl) - s.fl) * (1 - Math.exp(-dt * 0.7));
    s.ph += dt;
    if (s.ph >= s.T) {
      s.ph = s.ph - s.T < 0.2 ? s.ph - s.T : 0.001;
      v.beats = (v.beats + 1) % 1000;
      s.seed = (s.seed * 7.13 + 0.371) % 1;
      s.jit = 1 + (s.seed - 0.5) * 0.4 * fear;                                                               // (fear: the beats come unevenly, a fifth either way)
      s.T = 60 / bpm * s.jit * (stop > 0.5 ? 1.8 : 1);
    }
    // lub at 0 and dub at 0.18: a sharp rise of 0.08 s, a release of 0.35; the atria a tenth of a second ahead
    const p = s.ph, e1 = p < 0.08 ? p / 0.08 : p < 0.43 ? 1 - (p - 0.08) / 0.35 : 0, p2 = p - 0.18, e2 = p2 <= 0 ? 0 : p2 < 0.08 ? p2 / 0.08 : p2 < 0.43 ? 1 - (p2 - 0.08) / 0.35 : 0;
    const vp = Math.max(e1 * e1 * (3 - 2 * e1), 0.5 * e2 * e2 * (3 - 2 * e2));
    let pa = s.ph + 0.1; if (pa >= s.T) pa -= s.T;
    const e3 = pa < 0.08 ? pa / 0.08 : pa < 0.36 ? 1 - (pa - 0.08) / 0.28 : 0, ap = e3 * e3 * (3 - 2 * e3);
    const depth = (dev.cfg && typeof dev.cfg.beat === 'number' ? 0.5 + 0.7 * c01(dev.cfg.beat) : 1) * (0.022 + 0.05 * s.fl) * (1 - 0.4 * fear) * (ho > 0.5 ? 0.6 : 1) * s.go;
    s.amp += (depth - s.amp) * (1 - Math.exp(-dt * 3));
    s.pulse = vp * s.go;
    // (one shader sine gives both: it is minus the ventricles' squeeze where aT is 0 and minus the atria's where it is 1)
    const dv = v.fleshDv, sv = Math.asin(vp), sa = Math.asin(ap);
    dv.uPh = -sv + TAU; dv.uK = sa - sv + TAU; dv.uAmp = s.amp;
    dv.uGlowI += glowStep((0.12 + 0.5 * s.fl) * dev.glowK * s.go - dv.uGlowI);
    // 2. the arteries: steady light by the flow, swelling on the beat only while the beat is slow enough to be calm; a front
    //    down them with every beat; embers when it has stopped
    const A = v.artDv, slow = bpm * dev.look.pulseK <= 108 ? 1 : 0;
    if (dev.cfg && dev.cfg.artery !== v.artC) { v.artC = dev.cfg.artery; setHex(A.uColor, v.artC, '#6dff9a'); }
    s.lit += ((0.1 + (0.32 + 0.42 * s.fl) * (ho > 0.5 ? 0.6 : 1) * Math.max(0, (s.go - 0.1) / 0.9)) - s.lit) * (1 - Math.exp(-dt * 1.4));
    A.uI += glowStep((s.lit * 1.15 * (1 + 0.16 * slow * vp)) * dev.glowK - A.uI);
    A.uInner += glowStep(0.85 * slow * s.go * (0.3 + 0.7 * s.fl) * dev.glowK - A.uInner);
    A.uFront = -0.6 + s.ph * 14;
    A.uAmp = 0.32 * s.go;
    s.win += ((0.35 + 0.65 * her * (1 - 0.5 * ho)) * (0.4 + 0.6 * s.go) - s.win) * (1 - Math.exp(-dt * 0.9));
    if (!f.full) return;
    // 3. froth at the crown's joints while the main is open, thinning after
    s.bl += ((st.bleed >= 2 ? 0.45 : st.bleed >= 1 ? 1 : 0) - s.bl) * (1 - Math.exp(-dt * 0.8));
    v.froth.visible = s.bl > 0.03;
    if (v.froth.visible) {
      const P = v.froth.geometry.attributes.position, a = P.array, M = v.froth.userData.meta;
      for (let i = 0; i < NP; i++) {
        let u = v.fUp[i] + dt * (0.25 + 0.2 * M[i * 4 + 1]);
        if (u >= 1) u -= 1;
        v.fUp[i] = u;
        const J = JOINTS[i & 3], r = (0.6 + 0.14 * u + 0.05 * Math.sin(u * 9 + M[i * 4])) * (i < NP * s.bl ? 1 : 0);
        a[i * 3] = J[0] + Math.sin(M[i * 4] + u) * r; a[i * 3 + 1] = J[1] - 0.1 + u * 0.75; a[i * 3 + 2] = J[2] + Math.cos(M[i * 4] + u) * r;
      }
      P.needsUpdate = true;
    }
    v.froth.userData.dv.uI += glowStep(0.85 * s.bl * dev.glowK - v.froth.userData.dv.uI);
    // 4. she lies in it: a band at each wrist, its cable to the pillar; nobody there: the cables lie over the arms of the couch
    const m = D._model(f.occ[0]), T = v.leads;
    v.cuffs.visible = !!m;
    if (m) {
      const pts = D._cuffPoints(m, v);
      for (let i = 0; i < 2; i++) {
        const c = pts[i], k = D._toLocal(dev, c.pos, v.b).x < 0 ? 0 : 1;
        v.sc.x = c.r; v.sc.y = 0.06; v.sc.z = c.r;
        v.cuffs.setMatrixAt(i, D._m.compose(c.pos, c.quat, v.sc));
        T.set(i, c.pos, D._toWorld(dev, v.a.copy(CAP[k])), 0.1, 0.011);
      }
      v.cuffs.instanceMatrix.needsUpdate = true;
      D._raise(m, dev.pwK > 0.5 ? 0.6 : 0.42);                                                              // (constants: a computed one is boxed every frame)
    } else for (let i = 0; i < 2; i++) T.set(i, D._toWorld(dev, v.b.copy(REST[i])), D._toWorld(dev, v.a.copy(CAP[i])), 0.12, 0.011);
    
  },

  // the beat, for whatever is drawn with her (0..1: the squeeze of this moment)
  sig(D, dev, out) { out.beat = dev.vis ? dev.vis.s.pulse : 0; },
  // the light in the window: warm, over her; low when nobody is there, lower when it has stopped
  lamp(D, dev, o) {
    const v = dev.vis, p = v.lp || (v.lp = new THREE.Vector3());
    D._toWorld(dev, p.copy(LAMP));
    o.x = p.x; o.y = p.y; o.z = p.z; o.col = LAMP_C; o.want = 1.15 * v.s.win * dev.pwK;
  },
  // she rises and settles a finger's breadth with the beat, as anything lying on a heart must
  slotFrame(D, dev, s, out) {
    const p = out.p; p.x = 0; p.y = SEAT_Y + (dev.vis ? 0.01 * dev.vis.s.pulse * (0.4 + 0.6 * dev.vis.s.fl) : 0); p.z = SEAT_Z; D._toWorld(dev, p); out.yaw = dev.yaw + Math.PI;
  },
  onFx(D, dev, v, m) {
    if (!v || m.kind !== 'hollow_heart') return;
    if (m.what === 'restart') v.s.go = 0.2;
  },
};

// a small sheet from rows of points (a leaflet): drawn from both sides
function sheet(rows) {
  const nr = rows.length, nc = rows[0].length, pos = [], uv = [], idx = [];
  rows.forEach((r, i) => r.forEach((p, j) => { pos.push(...p); uv.push(i * 0.1, j * 0.1); if (i < nr - 1 && j < nc - 1) { const k = i * nc + j; idx.push(k, k + 1, k + nc, k + 1, k + nc + 1, k + nc); } }));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2)); g.setIndex(idx); g.computeVertexNormals();
  return still(g);
}
export default KIND;
export { ARTERY_LEN };

// kind_inmost.js - the Inmost Heart: the Vital Column grown into one heart, four metres across, hung in the shaft of the hive.
// The ventricles below, a waist at the landing's rail, two atria above. Its four great vessels climb out of the crown to the
// underside of the deck above and are rooted there; eight stays brace its foot under the edge of the landing's own deck. Six
// chitin bands grown from a keel of bone hold it. On the landing's side the muscle stands open: a window with a rim of bone,
// and in it a chamber of trabecular ribs, a valve ring and its chordae drawn as cables, and a rigid ribbed bone couch with a
// woman resting on it. Nothing closes round her: a band at each wrist reads her pulse, and two cables carry it to the wall.
//
// WHAT EACH PART SHOWS: the beat of the muscle, and its sound - st.bpm, her own (ragged and shallow when it is a frightened
// one); its depth and the arteries' light, with the front that runs down them each beat - st.fl; the hackles over the window
// and down the keel, the arteries' hue, the lamp's warmth - st.tp, the hive's temper; an idle beat on its own and a dim window
// - st.ho, a handover; the arteries fading to embers - st.stop, or no power; froth at the crown and the cock - st.bleed.
import * as THREE from 'three';
import { rawCol, setHex, mergeX, withAttr, sweep, latheX, tubeGrid, pathArc, rootFlare, boneKnot, ribBand, longBone, knuckles, conduit, collarAt,
  cableBundle, seatGeo, seeded } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';
import { REST, FOOT } from './pose_inmost.js';

// (biomech's c01 called with a computed number makes one new number a call: the frame has its own)
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);

// ---- the plan of the body, in metres about the column's axis: x to a visitor's right, y up from the hub, z toward the landing
const SEAT_Y = 1.0, SEAT_Z = 1.15;                 // her seat: dev_inmost.SEAT says the same
const WIN = [0, 1.55, 0];                          // the middle the window is cut from: every wall point is a direction from here
const VALVE = [0, 2.86, 0.16], VALVE_R = 0.62;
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
// the window's half-angle round its middle (phi 0 to the right, PI/2 up): a rounded arch, broad at the sill
const winA = (phi) => { const c = Math.cos(phi), s = Math.sin(phi); return 0.54 + 0.07 * c * c + (s > 0 ? 0.13 * s : 0.02 * s) - 0.05 * Math.pow(Math.sin(2 * phi), 2) * (s > 0 ? 1 : 0.2); };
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

// ---- the muscle's skin as it is DRAWN: rows of points from the window's rim round to the back, the smooth masses with their
// relief (the swirl of fibre, the groove of the sulcus, the seams the bands press, a swollen lip at the window)
const MESH = {};
let SKIN = null;                                   // the one everything is laid on now: the near one's, or the far one's
function skinRows(far) {
  const nc = far ? 28 : 60, nr = far ? 13 : 30, rows = [];
  for (let i = 0; i <= nr; i++) {
    const u = i / nr, row = [];
    for (let j = 0; j <= nc; j++) {
      const phi = (j % nc) / nc * TAU, a0 = winA(phi), d = winDir(phi, a0 + (Math.PI - a0) * (0.82 * u + 0.18 * u * u));
      let r = skin(WIN, d[0], d[1], d[2]);
      const y = WIN[1] + d[1] * r, az = Math.atan2(d[0] * r, d[2] * r), e = Math.min(1, u * 7), low = Math.max(0, Math.min(1, (sulcY(az) - y) / 0.6));
      let o = 0.05 * low * Math.cos(9 * az + 2.6 * y) * e + 0.035 * (1 - low) * Math.cos(y * 13 + 3 * Math.sin(az * 2)) * e - 0.1 * Math.exp(-(((y - sulcY(az)) / 0.17) ** 2)) * e;
      if (!far) for (const b of BANDS) o -= 0.055 * Math.exp(-(((y - bandY(b, az)) / (b[3] * 1.3)) ** 2)) * e;
      r += o + 0.1 * Math.exp(-u * 26);
      row.push([WIN[0] + d[0] * r, WIN[1] + d[1] * r, WIN[2] + d[2] * r]);
    }
    rows.push(row);
  }
  return { rows, nc, nr };
}
function layOn(q) { const k = q < 0.7 ? 'far' : 'near'; SKIN = MESH[k] || (MESH[k] = skinRows(k === 'far')); return SKIN; }
// a point of the drawn skin, at the azimuth az (0 at the landing, + to a visitor's right) and about the height y, `off` metres
// out of it along its normal (the ray from the window's middle through the masses there, met with the very facet drawn)
function on(az, y, off = 0, nOut = null) {
  const ox = axisX(y), sa = Math.sin(az), ca = Math.cos(az), r = skin([ox, y, 0], sa, 0, ca, 4), M = SKIN || layOn(1);
  const e = [ox + sa * r - WIN[0], y - WIN[1], ca * r - WIN[2]], L = Math.hypot(e[0], e[1], e[2]), d = [e[0] / L, e[1] / L, e[2] / L];
  let phi = Math.atan2(d[1], d[0]); if (phi < 0) phi += TAU;
  const a0 = winA(phi), w = Math.max(0, (Math.acos(Math.max(-1, Math.min(1, d[2]))) - a0) / (Math.PI - a0)), u = (Math.sqrt(0.6724 + 0.72 * w) - 0.82) / 0.36;
  const fi = Math.min(M.nr - 1e-6, u * M.nr), fj = phi / TAU * M.nc, i = Math.floor(fi), j = Math.min(M.nc - 1, Math.floor(fj));
  const A = M.rows[i][j + 1], B = M.rows[i + 1][j], C = fi - i + fj - j <= 1 ? M.rows[i][j] : M.rows[i + 1][j + 1];
  const b = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], c = [C[0] - A[0], C[1] - A[1], C[2] - A[2]], m = [b[1] * c[2] - b[2] * c[1], b[2] * c[0] - b[0] * c[2], b[0] * c[1] - b[1] * c[0]];
  const k = m[0] * d[0] + m[1] * d[1] + m[2] * d[2], t = Math.abs(k) > 1e-9 ? (m[0] * (A[0] - WIN[0]) + m[1] * (A[1] - WIN[1]) + m[2] * (A[2] - WIN[2])) / k : L;
  const s = [WIN[0] + d[0] * t, WIN[1] + d[1] * t, WIN[2] + d[2] * t], g = [0, 1, 2].map((q) => { const h = [0, 0, 0]; h[q] = 0.03; return field(s[0] + h[0], s[1] + h[1], s[2] + h[2]) - field(s[0] - h[0], s[1] - h[1], s[2] - h[2]); }), G = Math.hypot(g[0], g[1], g[2]) || 1;
  if (nOut) for (let q = 0; q < 3; q++) nOut[q] = g[q] / G;
  return [s[0] + g[0] / G * off, s[1] + g[1] / G * off, s[2] + g[2] / G * off];
}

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
const VESSELS = [   // [path, radius at the root, at the end, seed]: up the shaft, each to its own quarter of the deck above
  [[[0.05, 3.2, 0.35], [0.0, 4.35, 0.55], [0.2, 5.2, 0.3], [0.8, 5.65, -0.5], [1.75, 6.1, -1.35], [2.55, 7.6, -2.2], [2.9, 9.6, -2.75], [3.4, 11.4, -3.3], [3.45, 12.15, -3.35]], 0.6, 0.34, 3],       // the great arch
  [[[0.62, 3.1, 0.7], [0.55, 4.0, 1.05], [0.05, 4.75, 1.0], [-0.8, 5.2, 0.3], [-1.65, 5.6, -0.9], [-2.5, 6.9, -2.1], [-2.75, 9.0, -2.55], [-3.35, 11.3, -3.3], [-3.4, 12.15, -3.35]], 0.5, 0.3, 5],      // the second, crossing before it
  [[[-1.25, 3.9, -0.35], [-1.38, 4.8, -0.3], [-1.75, 6.0, 0.2], [-2.35, 7.6, 1.2], [-2.6, 9.6, 2.2], [-3.3, 11.4, 3.25], [-3.4, 12.15, 3.35]], 0.46, 0.27, 7],
  [[[1.3, 3.8, -0.5], [1.52, 4.6, -0.35], [2.0, 5.7, 0.25], [2.2, 7.3, 1.4], [2.75, 9.4, 2.15], [3.35, 11.3, 3.2], [3.4, 12.15, 3.35]], 0.42, 0.25, 9],
];
const DECK_UP = 12, DECK = 1;                      // the undersides of the deck above and of the landing's own (hive_gen2: hub + 12, hub + 1)
const ears = () => [[[on(1.75, 3.75, -0.1), on(1.35, 3.6, -0.02), on(0.95, 3.38, 0), on(0.6, 3.28, -0.05)], 0.36, 1], [[on(-1.4, 3.1, -0.1), on(-1.05, 3.32, 0), on(-0.72, 3.6, 0), on(-0.42, 3.8, -0.06)], 0.32, 2]];
const ROOT = [[0.82, -2.35, -0.15], [0.88, -2.95, -0.12], [0.66, -3.5, -0.05], [0.22, -4.0, 0.02], [-0.2, -4.25, 0.1]];      // (its apex, closed, curling under)
const vesselR = (v, q) => (t, a) => { const [, r0, r1] = v; return (r0 + (r1 - r0) * t + 0.22 * Math.exp(-t * 9)) * (1 + (q < 0.7 ? 0 : 0.05 * Math.cos(a * 5 + t * 9) + 0.045 * Math.cos(t * 120))); };
function muscle(q) {
  const far = q < 0.7, rows = layOn(q).rows, list = [];
  const beat = (p) => { const az = Math.atan2(p[0], p[2]); let w = 1; for (const b of BANDS) w *= 1 - 0.8 * Math.exp(-(((p[1] - bandY(b, az)) / (b[3] * 1.6)) ** 2)); return w; };
  list.push(grid(rows, (p) => { const t = Math.max(0, Math.min(1, (p[1] - 2.5) / 0.7)); return t * t * (3 - 2 * t); }, (p, u) => beat(p) * Math.min(1, Math.max(0, (u - 0.03) * 7)), 9));
  for (const v of VESSELS) list.push(still(tubeGrid(v[0], vesselR(v, q), { nseg: far ? 9 : 40, radial: far ? 6 : 10, minRadial: 5, q: 1, aW: () => 0 }), 1));
  list.push(still(tubeGrid(ROOT, (t, a) => (0.6 * Math.pow(1 - t, 0.7) + 0.05 + 0.2 * Math.exp(-t * 6)) * (1 + (far ? 0 : 0.06 * Math.cos(a * 5 + t * 4))), { nseg: far ? 4 : 12, radial: far ? 7 : 12, minRadial: 6, q: 1, cap: true }), 0));
  // the two ears of the atria, laid forward over the groove: a crimped fold each
  for (const [pts, r, sd] of ears()) list.push(still(tubeGrid(pts, (t, a) => r * Math.pow(Math.sin(Math.PI * Math.min(1, 0.1 + t * 0.9)), 0.6) * (1 + (far ? 0 : 0.13 * Math.cos(t * 30 + sd) + 0.07 * Math.cos(a * 4 + t * 8))) * (0.55 + 0.45 * Math.abs(Math.cos(a))), { nseg: far ? 5 : 15, radial: far ? 6 : 9, minRadial: 6, cap: true, q: 1 }), 1));
  list.push(chamber(q));
  if (!far) list.push(...inside());
  return mergeX(list);
}
// the chamber: the lip turned in from the rim, then the inner face, ridged where the trabeculae stand
function chamberAt(phi, u, far) {
  const a0 = winA(phi), A = rimAt(phi, 0.09), th = a0 * 1.35 + (Math.PI - a0 * 1.35) * u, B = cavity(winDir(phi, th));
  const k = Math.max(0, 1 - u * 4.5), kk = k * k * (3 - 2 * k), w = far ? 0 : 0.03 * Math.cos(phi * 11 + u * 5) * Math.min(1, u * 4) * (1 - u);
  return [A[0] * kk + (B[0] * (1 - w)) * (1 - kk), A[1] * kk + B[1] * (1 - kk), A[2] * kk + B[2] * (1 - kk)];
}
function chamber(q) {
  const far = q < 0.7, nc = far ? 20 : 42, n = far ? 5 : 13, rows = [];
  for (let i = 0; i <= n; i++) { const row = []; for (let j = 0; j <= nc; j++) row.push(chamberAt((j % nc) / nc * TAU, i / n, far)); rows.push(row); }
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
  list.push(still(tubeGrid([[0, 0.05, -0.12], [0, 0.5, -0.14], [0, 0.95, -0.17], [0, 1.24, -0.22]], (t, a) => (0.8 - 0.05 * t - 0.62 * Math.pow(Math.max(0, (t - 0.8) / 0.2), 2)) * (1 + 0.05 * Math.cos(a * 9 + t * 4)), { nseg: 7, radial: 24, q: 1, cap: true })));
  return list;
}

// ---- the coronary arteries: two trunks out of the root of the great arch, round in the sulcus; fourteen branches down the
// ventricles, each forking; aT in metres from the root, so one front runs down all of them with each beat
// (each is a ridge IN the flesh, never a pipe on it: a round back, its two flanks running a hand's breadth into the muscle, so
// that no squeeze ever lifts the skin off it; at its end it goes under)
const DEEP = 0.085;
function vein(at, n, r0, r1, from, five) {
  const pos = [], nor = [], uv = [], T = [], idx = [], P = [], N = [], sec = five ? [[-1, -1], [-0.62, 0.42], [0, 0.72], [0.62, 0.42], [1, -1]] : [[-1, -1], [0, 0.7], [1, -1]], m = sec.length;
  for (let i = 0; i <= n; i++) { const nn = [0, 0, 0]; P.push(at(i / n, nn)); N.push(nn); }
  let s = 0;
  for (let i = 0; i <= n; i++) {
    const a = P[Math.max(0, i - 1)], b = P[Math.min(n, i + 1)], t = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], u = N[i], c = [u[1] * t[2] - u[2] * t[1], u[2] * t[0] - u[0] * t[2], u[0] * t[1] - u[1] * t[0]], l = Math.hypot(c[0], c[1], c[2]) || 1;
    const f = i / n, r = r0 + (r1 - r0) * f, sink = Math.max(0, (f - 0.86) / 0.14) * (r * 0.72 + 0.012);
    if (i) s += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]);
    for (let j = 0; j < m; j++) {
      const [x, y] = sec[j], h = (y < 0 ? -DEEP : y * r) - sink, nx = x * 0.9, ny = y < 0 ? 0.25 : 1, nl = Math.hypot(nx, ny);
      for (let q = 0; q < 3; q++) { pos.push(P[i][q] + c[q] / l * x * r + u[q] * h); nor.push((c[q] / l * nx + u[q] * ny) / nl); }
      uv.push(j / (m - 1) * r * 3, s); T.push(from + s);
      if (i < n && j < m - 1) { const k = i * m + j; idx.push(k, k + m, k + 1, k + 1, k + m, k + m + 1); }
    }
  }
  const g = new THREE.BufferGeometry(), z = new Float32Array(T.length);
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nor), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2));
  g.setAttribute('aT', new THREE.BufferAttribute(new Float32Array(T), 1)); g.setAttribute('aW', new THREE.BufferAttribute(z, 1)); g.setAttribute('aK', new THREE.BufferAttribute(z.slice(), 1)); g.setIndex(idx);
  return [g, from + s];
}
function arteries(q) {
  layOn(q);
  const far = q < 0.7, list = [], rnd = seeded(41);
  const lay = (at, n, r0, r1, from, five = !far) => { const [g, end] = vein(at, n, r0, r1, from, five); list.push(g); return end; };
  for (const s of [-1, 1]) {
    lay((t, nn) => { const az = s * (0.1 + 2.95 * t); return on(az, sulcY(az) + 0.3 * Math.exp(-t * 14) + 0.06 * Math.sin(t * 20 + s) * Math.min(1, t * 6), 0.012, nn); }, far ? 14 : 34, 0.074, 0.04, 0);
    for (let k = 0; k < 7; k++) {
      // (long ones and short ones, each wandering its own way down toward the apex, never two alike)
      const az0 = 0.74 + k * 0.38 + 0.07 * Math.sin(k * 2.3 + s), y0 = sulcY(s * az0), y1 = [-0.75, 0.75, -1.85, 0.1, -1.2, 1.2, -1.6][(k + (s > 0 ? 3 : 0)) % 7], turn = k === 0 ? -0.62 : (rnd() - 0.62) * 1.1, w = rnd() * TAU, A = 0.09 + 0.09 * rnd();
      const az = (t) => s * (az0 + turn * t * t * (k === 0 ? 1.0 : 0.8) + A * Math.sin(w + t * 8.5) * Math.min(1, t * 3)), yy = (t) => y0 + (y1 - y0) * t, from = 0.4 + az0 * 1.9;
      const end = lay((t, nn) => on(az(t), yy(t), 0.004, nn), far ? 8 : Math.max(10, Math.round((y0 - y1) * 5)), 0.056, 0.02, from);
      if (far) continue;
      for (const [t0, dz, dy] of [[0.3, 0.3, -0.75], [0.6, -0.27, -0.6]]) {
        const v = 0.8 + 0.3 * rnd();
        lay((t, nn) => on(az(t0) + s * dz * Math.pow(t, 0.75) + 0.03 * Math.sin(t * 9 + k) * t, yy(t0) + dy * t * v, 0.002, nn), 6, 0.034, 0.013, from + (end - from) * t0, false);
      }
    }
  }
  // the light in the window's lip: the same blood, coming round the rim last, let into the chamber's own edge
  const n = far ? 20 : 42, L = Array.from({ length: n + 1 }, (_, i) => chamberAt((i % n) / n * TAU, 0.075, far));
  lay((t, nn) => { const p = L[Math.round(t * n)], d = [WIN[0] - p[0], WIN[1] - p[1], 0.5], l = Math.hypot(...d); for (let i = 0; i < 3; i++) nn[i] = d[i] / l; return p; }, n, 0.026, 0.026, 1.2, false);
  return mergeX(list);
}
const ARTERY_LEN = 9.4;

function shapes(g) {
  if (g.inmost_muscle) return;
  g.inmost_muscle = muscle(1); g.inmost_muscleFar = muscle(0.45);
  g.inmost_art = arteries(1); g.inmost_artFar = arteries(0.45);
  // a hackle: a curved blade of chitin, its root at the origin, rising along +y and hooked toward +z
  g.inmost_hackle = still(sweep([[0, -0.05, 0], [0, 0.1, -0.012], [0, 0.22, 0.02], [0, 0.33, 0.1]], (t) => 0.034 * (1 - 0.94 * Math.pow(t, 1.5)), { nseg: 5, radial: 5, q: 1, profile: (a) => [Math.cos(a), 0.45 * Math.sin(a)], up: [1, 0, 0] }));
  g.inmost_cuff = mergeX([latheX([[0.9, -0.55], [1.12, -0.5], [1.22, -0.2], [1.12, 0], [1.22, 0.2], [1.12, 0.5], [0.9, 0.55]], { seg: 12 }), boneKnot([0, 0, 1.25], 0.4, { seed: 3, q: 0.7 })].map((x) => still(x)));
}

// where the wrists' cables end: on the two pillars beside the couch
// the rim's buttresses: [where round the window, how far they run (rad), breadth, how they bend]
const RIM = [[0.62, 0.62, 0.105, 0.22], [2.5, 0.7, 0.11, -0.3], [3.95, 0.52, 0.095, 0.25], [5.5, 0.66, 0.1, -0.2], [1.25, 0.3, 0.05, 0.3], [1.9, 0.4, 0.058, -0.15], [4.6, 0.34, 0.052, 0.3], [5.0, 0.24, 0.045, -0.3], [3.2, 0.2, 0.045, -0.2]];
// where a band is taken into the rim, on the side s
function bandEnd(b, s) {
  let best = 9, at = null;
  for (let k = 0; k <= 60; k++) { const phi = s > 0 ? -1.2 + 2.4 * k / 60 : Math.PI - 1.2 + 2.4 * k / 60, p = rimAt(phi, 0.02), e = Math.abs(p[1] - bandY(b, Math.atan2(p[0], p[2]))); if (e < best) { best = e; at = p; } }
  return at;
}
const PILLAR = [0.86, 1.32, 0.18];
const CAP = [new THREE.Vector3(-PILLAR[0], PILLAR[1], PILLAR[2]), new THREE.Vector3(PILLAR[0], PILLAR[1], PILLAR[2])];
const IDLE = [new THREE.Vector3(-REST.x, SEAT_Y + REST.y + 0.03, SEAT_Z - REST.z), new THREE.Vector3(REST.x, SEAT_Y + REST.y + 0.03, SEAT_Z - REST.z)];      // where the bands lie with nobody there
// the hackles: rows of them along the upper rim of the window, over the shoulders and down both sides of the keel: [root, the way
// each lies, out of the muscle]; they lie flat along it in a mild hive and stand up as its temper rises
const HACKLES = (() => {
  layOn(1);
  const out = [], add = (az, y, dir) => { const n = [0, 0, 0], p = on(az, y, 0.01, n), k = dir[0] * n[0] + dir[1] * n[1] + dir[2] * n[2], d = [dir[0] - n[0] * k, dir[1] - n[1] * k, dir[2] - n[2] * k], l = Math.hypot(...d) || 1; out.push([p, d.map((v) => v / l), n]); };
  for (let i = 0; i < 11; i++) { const a = -0.5 + (i + 0.5) / 11 * 1.0, phi = Math.PI / 2 + a * 2.6, d = winDir(phi, winA(phi) + 0.24 + 0.07 * (i % 2)), r = skin(WIN, d[0], d[1], d[2]), x = d[0] * r, y = WIN[1] + d[1] * r, z = d[2] * r; add(Math.atan2(x - axisX(y), z), y, [Math.cos(phi), Math.sin(phi), -0.2]); }
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++) add(s * (0.62 + 0.17 * i), 0.62 - 0.27 * i + 0.3 * s * 0.6, [s * 0.5, -1, 0]);
  for (const s of [-1, 1]) for (let i = 0; i < 6; i++) add(Math.PI + s * 0.3, 3.0 - i * 0.85, [s * 0.9, -0.7, 0]);
  return out;
})();
const NH = HACKLES.length;
const JOINTS = VESSELS.map((v) => v[0][1]);        // the crown's joints: a bled main froths here, and at the console's cock
const JR = VESSELS.map((v) => vesselR(v, 0.45)(0.16, 0));
const NP = 240, SPOUT = [POST[0], POST[1] + 0.97, POST[2] - 0.42];
const LAMP_COLD = rawCol(1.25, 2.1, 1.7);
const LAMP = new THREE.Vector3(0.1, 2.5, 1.35), LAMP_C = rawCol(2.5, 1.62, 0.92);

const KIND = {
  tier: 'hero', at: [0, 1.4, 0], origin: [-0.5, 0, 0.5],
  lod: { build: 110, full: 70, any: 130, imp: 200, span: 'column' },
  far: true, carried: true,
  seats: [seat(0, SEAT_Y, SEAT_Z, Math.PI)], pose: 'inmost',
  standin: { on: 'calm', off: 'calm', mix: [['endure', 0.2]] },
  demo: { st: { bpm: 62, fl: 0.82, tp: 0.25, ho: 0, stop: 0, bleed: 0 }, st2: { bpm: 66, fl: 0.4, tp: 1, ho: 0, stop: 0, bleed: 1 }, occ: 1, g: { ax: [-1, -2, -5] } },
  reads: ['bpm', 'fl', 'tp', 'ho', 'stop', 'bleed'],
  budget: { draws: 14, drawsFar: 4, tris: 30000, verts: 32000, farVerts: 6000 },
  low: -4.4,
  sound: { r: 90, fn: 'inmost', landmark: true },
  view: [1.25, 13.4, 0.08, Math.PI + 0.12, 0.75], detail: [0, 1.7, 1.5, 3.2, Math.PI, 0.18], cam: [9.5, 3.4, -0.18],
  beacons: [[0, 1.7, 2.2, 4.5, '#6dff9a', (d) => (d.vis ? d.vis.s.lit : k01(d.st.fl)) * d.glowK]],
  pick: [[-2.2, 0.1, -2.0, 2.2, 3.2, 2.2], [-2.2, 3.2, -1.7, 2.2, 4.8, 1.4], [-1.6, -2.7, -1.8, 2.1, 0.1, 1.9], [0, 2, 5.1, 1, 3.4, 5.9]],
  // (points in the anchor cell's own frame: all the work is done from the landing, at the console, never at her)
  service: { bleed: ['valve', [0, 1.15, 0.1], null, 'a'], restart: ['brace', [0, 1.25, 0.16], null, 'a'], keep: ['tend', [0.28, 1.1, 0.1], null, 'a'], _: ['tend', [-0.2, 1.1, 0.1], null, 'a'] },

  // (hung in the hive the tile names the column's axis, and the console stands out on the landing; without that there is no landing)
  variant: (dev) => (dev.g && Array.isArray(dev.g.ax) ? 'landing' : ''),

  // (drawn far too: the landing's console and its branch stand and hang as they do near)
  parts(q, variant) {
    layOn(q);
    const far = q < 0.7, bone = [], chitin = [], sinew = [];
    // ---- the six bands, each grown out of the keel behind, thickest at the sides; the second and the third run into the window's
    //      rim and swell where they are taken into it
    BANDS.forEach((b, i) => {
      const cut = i === 1 || i === 2, a0 = cut ? 0.72 : -Math.PI, a1 = cut ? TAU - 0.72 : Math.PI, n = far ? 14 : 30, pts = [];
      if (cut) pts.push(bandEnd(b, 1));
      for (let k = 0; k <= n; k++) { const az = a0 + (a1 - a0) * k / n; pts.push(on(az, bandY(b, az), 0.03)); }
      if (cut) pts.push(bandEnd(b, -1));
      // (a plated band: broad across the muscle, a ridge along its middle, notched a scale at a time)
      const w = (t) => b[3] * (cut ? 0.8 + 0.3 * Math.sin(Math.PI * t) + 0.75 * (Math.exp(-t * 22) + Math.exp(-(1 - t) * 22)) : 1) * (far ? 1.2 : 1.12 + 0.34 * ((t * (cut ? 12 : 15)) % 1));
      chitin.push(sweep(pts, w, { closed: !cut, nseg: far ? 18 : cut ? 36 : 40, radial: far ? 4 : 5, cap: cut, up: [0, 1, 0], q: 1,
        profile: far ? undefined : (a) => [Math.cos(a), 0.3 * Math.sin(a) * (1 + 0.5 * Math.pow(Math.abs(Math.sin(a)), 5))] }));
      if (far) return;
      // clasps of bone where a band crosses the great grooves, and at the rim
      for (const az of cut ? [1.35, -1.5] : i === 0 ? [0.95, -1.1] : [0.35, -0.75, 1.75]) {
        const y = bandY(b, az), h = b[3] * 1.5;
        bone.push(ribBand([on(az - 0.03, y + h, 0.02), on(az, y + h * 0.4, 0.13), on(az, y - h * 0.4, 0.13), on(az + 0.03, y - h, 0.02)], 0.05, { q: 0.5, segs: 10, tip: 0.7, radial: 5, up: [Math.sin(az), 0, Math.cos(az)] }));
      }
    });
    // ---- the keel: one spine down the muscle's back, its bodies standing one on the other, half in the flesh; at each band a
    //      pair of ribs runs out of it along the plate
    const KY = [3.62, 2.95, 2.2, 1.55, 0.86, 0.15, -0.55, -1.2, -1.75, -2.2], kaz = (k) => Math.PI - 0.05 * Math.sin(k * 1.3), back = KY.map((y, k) => on(kaz(k), y, 0.05));
    if (far) bone.push(sweep(back, (t) => 0.21 - 0.07 * t, { radial: 5, segs: 3, knot: 0.7, q: 1, cap: true }));
    else {
      for (let k = 0; k + 1 < KY.length; k++) {
        const A = back[k], B = back[k + 1], n = [0, 0, 0], az = (kaz(k) + kaz(k + 1)) / 2, w = 0.25 - 0.012 * k; on(az, (KY[k] + KY[k + 1]) / 2, 0, n);
        const M = (f, h, x = 0) => [A[0] + (B[0] - A[0]) * f + n[0] * h + x, A[1] + (B[1] - A[1]) * f + n[1] * h, A[2] + (B[2] - A[2]) * f + n[2] * h];
        // (a waisted body, its lips meeting the next one's; a blade of a process raked down over the one below; two short wings)
        bone.push(tubeGrid([A, M(0.5, 0.02), B], (t, a) => w * (0.74 + 0.34 * Math.pow(Math.abs(2 * t - 1), 2.2) - 0.3 * Math.pow(Math.abs(2 * t - 1), 14)) * (1 + 0.06 * Math.cos(a * 3)), { ts: [0, 0.07, 0.25, 0.5, 0.75, 0.93, 1], radial: 10, minRadial: 8, q: 1, aW: () => 0 }));
        bone.push(ribBand([M(0.3, w * 0.6), M(0.55, w * 1.35), M(1.0, w * 1.75), M(1.35, w * 1.6)], 0.085, { q: 0.6, segs: 9, radial: 6, tip: 0.18, head: 1.2, up: [1, 0, 0], k: 0.4, twist: 0 }));
        for (const x of [-1, 1]) bone.push(ribBand([M(0.45, w * 0.45, x * w * 0.7), M(0.5, w * 0.62, x * w * 1.35), M(0.72, w * 0.3, x * w * 1.8)], 0.055, { q: 0.5, segs: 9, radial: 5, tip: 0.6, up: n, twist: 0 }));
      }
      BANDS.forEach((b, i) => { for (const x of [-1, 1]) {
        const p = []; for (let k = 0; k <= 4; k++) { const az = Math.PI + x * (0.06 + 0.17 * k); p.push(on(az, bandY(b, az) + 0.02 * k * (i % 2 ? 1 : -1), 0.13 - 0.022 * k)); }
        bone.push(ribBand(p, b[3] * 0.62, { q: 0.6, segs: 11, radial: 6, tip: 0.12, head: 1.25, up: [0, 1, 0], twist: 0.1 }));
      } });
    }
    // ---- the window's rim: a ring of bone grown out of the muscle, its knuckles, and the buttress ribs that carry it
    const rim = []; for (let k = 0; k < 48; k++) rim.push(rimAt(k / 48 * TAU, 0.06));
    bone.push(sweep(rim.concat([rim[0]]), (t) => 0.088 * (far ? 1 : 1 + 0.2 * Math.sin(t * TAU * 9) + 0.12 * Math.sin(t * TAU * 4 + 1)), { closed: true, nseg: far ? 22 : 72, radial: far ? 4 : 7, q: 1 }));
    if (!far) {
      const blade = []; for (let k = 0; k < 36; k++) blade.push(rimAt(k / 36 * TAU, -0.06, -0.03));
      chitin.push(sweep(blade.concat([blade[0]]), 0.058, { closed: true, nseg: 44, radial: 6, q: 1 }));                       // (the dark lip inside it)
    }
    // (four heavy roots of it lie along the muscle and go under; slight ones between them, no two alike)
    for (const [phi, L, w, lean] of far ? RIM.slice(0, 4) : RIM) {
      const P = [[-0.02, 0.05], [0.12, 0.1], [0.42, 0.075], [0.75, 0.035], [1, -0.05]].map(([f, off]) => { const ph = phi + lean * f, d = winDir(ph, winA(ph) + L * f + 0.02), r = skin(WIN, d[0], d[1], d[2]), y = WIN[1] + d[1] * r; return on(Math.atan2(d[0] * r - axisX(y), d[2] * r), y, off); });
      const d = winDir(phi, 1.2);
      bone.push(ribBand(P, w, { q: far ? 0.4 : 0.6, segs: 12, tip: 0.15, radial: far ? 4 : 6, up: [d[1], -d[0], 0], keelSide: 1, head: 1.15, twist: 0.2 }));
    }
    // ---- in the chamber: the couch on its plinth
    //      (HER SEAT'S frame, upright, turned into the model's: she looks out of the window)
    const sf = (x, y, z) => [-x, SEAT_Y + y, SEAT_Z - z], pan = seatGeo('stool', { q: far ? 0.3 : 0.7, seed: 21 });
    pan.frame.dispose();
    chitin.push(pan.pad.scale(1, 1, 0.8).translate(0, -0.48, 0.02).rotateY(Math.PI).translate(0, SEAT_Y, SEAT_Z));
    bone.push(tubeGrid([sf(0, -0.6, 0.1), sf(0, -0.35, 0.12), sf(0, -0.1, 0.04)], (t, a) => (0.12 + 0.1 * Math.pow(Math.abs(2 * t - 1), 3)) * (1 + (far ? 0 : 0.12 * Math.cos(a * 6))), { nseg: far ? 3 : 7, radial: far ? 5 : 12, minRadial: 5, q: 1 }));
    // the couch's back: a stalk of bone out of the drum, outside her skirts, up to a spoon at her shoulder blades - and nothing
    // behind her head
    const stalk = [sf(0, -0.62, 0.42), sf(0.02, -0.3, 0.5), sf(0, 0.05, 0.52), sf(-0.01, 0.34, 0.47), sf(0, 0.44, 0.42)];
    bone.push(tubeGrid(stalk, (t, a) => (0.075 - 0.02 * t) * (1 + (far ? 0 : 0.22 * Math.pow(Math.abs(Math.sin(t * Math.PI * 6)), 3) + 0.1 * Math.cos(a * 3))), { nseg: far ? 5 : 24, radial: far ? 4 : 7, minRadial: 4, q: 1, cap: true }));
    for (const [y, w, z, h] of far ? [[0.45, 0.2, 0.385, 0.075]] : [[0.375, 0.17, 0.375, 0.03], [0.445, 0.21, 0.395, 0.034], [0.515, 0.19, 0.415, 0.03]])
      bone.push(ribBand([sf(-w, y + 0.03, z - 0.05), sf(-w * 0.55, y + 0.005, z - 0.012), sf(0, y, z + 0.005), sf(w * 0.55, y + 0.005, z - 0.012), sf(w, y + 0.03, z - 0.05)], h, { q: far ? 0.4 : 0.6, segs: 22, radial: 6, tip: 0.8, head: 1, up: [0, 1, 0], twist: 0, keelSide: 1 }));
    // the two palm rests: a rib each, out of the drum and up outside her skirts, turned in to a broad knuckle under her hand
    for (const x of [-1, 1]) {
      const top = REST.y - 0.035;
      bone.push(ribBand([sf(x * 0.4, -0.62, -0.02), sf(x * 0.53, -0.36, -0.1), sf(x * 0.55, 0.0, REST.z), sf(x * 0.52, top - 0.1, REST.z), sf(x * 0.42, top - 0.01, REST.z), sf(x * 0.27, top - 0.005, REST.z)], 0.045, { q: far ? 0.4 : 0.6, segs: 16, radial: 6, tip: 0.7, head: 1.2, up: [0, 0, 1], twist: 0 }));
      bone.push(boneKnot(sf(x * REST.x, REST.y - 0.04, REST.z), 0.075, { q: far ? 0.3 : 0.6, seed: 50 + x, sx: 1, sy: 0.53, sz: 1.35 }));
    }
    if (!far) {
      // (the plinth: a knuckled drum of bone, so that the couch grows from the chamber's floor; a rest for her feet)
      bone.push(latheX([[0.74, 0.1], [0.66, 0.24], [0.6, 0.34], [0.62, 0.42], [0.55, 0.455], [0, 0.46]], { seg: 26, q: 1 }).translate(0, 0, SEAT_Z + 0.08));
      bone.push(knuckles(pathArc([0, 0.4, SEAT_Z + 0.08], 0.62, 0, TAU, 40), { closed: true, r: 0.05, pitch: 0.22, out: [0, 1, 0], q: 0.45, seg: 6, seed: 5 }));
      // the root of the chamber: a mound of muscle behind the couch, ribbed with bone, that its back grows from
      for (let k = 0; k < 7; k++) { const a = Math.PI / 2 + (k + 0.5) / 7 * TAU, c = Math.sin(a), d = Math.cos(a); bone.push(ribBand([[c * 0.9, 0.2, d * 0.9 - 0.13], [c * 0.86, 0.7, d * 0.86 - 0.15], [c * 0.72, 1.08, d * 0.72 - 0.18], [c * 0.2, 1.26, d * 0.2 - 0.22]], 0.05, { q: 0.5, segs: 8, radial: 6, tip: 0.4, up: [-d, 0, c], keelSide: 1 })); }
      // the plate her feet stand on, whatever her height: a tilted scale of chitin ribbed with bone, on two struts of the drum
      const ft = (x, d, y = 0) => sf(x, FOOT.y - 0.012 + y - d * 0.2, FOOT.z + d);
      chitin.push(sweep([ft(0, 0.15, -0.035), ft(0, 0, -0.035), ft(0, -0.17, -0.035)], (t) => 0.27 * (1 - 0.25 * Math.pow(Math.abs(2 * t - 1), 3)), { nseg: 6, radial: 10, cap: true, q: 1, up: [1, 0, 0], profile: (a) => [Math.cos(a), 0.09 * Math.sin(a)] }));
      for (let k = 0; k < 5; k++) { const d = 0.12 - k * 0.068, w = 0.25 - 0.012 * Math.abs(k - 2) ** 2; bone.push(ribBand([ft(-w, d, -0.012), ft(-w * 0.4, d + 0.01, -0.006), ft(w * 0.4, d + 0.01, -0.006), ft(w, d, -0.012)], 0.02, { q: 0.5, segs: 14, radial: 6, tip: 0.8, head: 1.1, k: 0.6, keel: 0, up: [0, 0, 1], twist: 0 })); }
      for (const sx of [-1, 1]) bone.push(ribBand([[sx * 0.3, 0.38, 1.66], [sx * 0.33, 0.55, 1.68], [sx * 0.24, 0.79, SEAT_Z - FOOT.z]], 0.045, { q: 0.45, segs: 16, radial: 6, tip: 0.8, up: [1, 0, 0] }));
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
    // ---- the crown: a vertebral collar at each vessel's root and along it, and where it grows into the deck above
    VESSELS.forEach((v, i) => {
      const r = vesselR(v, 0.45), end = v[0][v[0].length - 1];
      for (const t of far ? [0.2] : i < 2 ? [0.17, 0.42, 0.72] : [0.24, 0.62]) bone.push(collarAt(v[0], t, r(t, 0) * 1.03, { q: far ? 0.4 : 0.55, spines: 0, w: 0.14 }));
      bone.push(rootFlare([end[0], DECK_UP + 0.02, end[2]], [0, -1, 0], v[2] * 1.02, { q: far ? 0.4 : 0.65, h: 0.55, spread: 1.75, seg: 18 }));
      if (!far) for (let k = 0; k < 3; k++) { const a = k * 2.1 + i, c = Math.cos(a), d = Math.sin(a), R = v[2]; bone.push(ribBand([[end[0] + c * R * 0.95, DECK_UP - 0.6, end[2] + d * R * 0.95], [end[0] + c * R * 1.35, DECK_UP - 0.2, end[2] + d * R * 1.35], [end[0] + c * R * 2.1, DECK_UP - 0.02, end[2] + d * R * 2.1]], 0.07, { q: 0.5, segs: 9, radial: 5, tip: 0.3, up: [-d, 0, c] })); }
    });
    // ---- the root below: its collars, and the stays that hold the whole weight of it: from the last band up and out to the four
    //      corners of the landing's deck, rooted in its underside
    for (const t of far ? [0.35] : [0.3, 0.56]) bone.push(collarAt(ROOT, t, 0.6 * Math.pow(1 - t, 0.7) + 0.09, { q: far ? 0.4 : 0.6, spines: 0, w: 0.14 }));
    for (let k = 0; k < (far ? 4 : 8); k++) {
      const a = Math.PI / 4 + (far ? k : k >> 1) * Math.PI / 2, side = far ? 0 : k % 2 ? 1 : -1, az = a + side * 0.22, R = 4.75 + 0.15 * side, w = far ? 0.075 : k % 2 ? 0.06 : 0.09, b = BANDS[k % 2 && !far ? 4 : 5];
      const p = on(az, bandY(b, az), 0.02), e = [Math.sin(a + side * 0.07) * R, DECK, Math.cos(a + side * 0.07) * R], m = [p[0] * 0.55 + e[0] * 0.45, p[1] + (e[1] - p[1]) * 0.33, p[2] * 0.55 + e[2] * 0.45], m2 = [e[0] * 0.93 + p[0] * 0.07, e[1] - 0.75, e[2] * 0.93 + p[2] * 0.07];
      if (far) chitin.push(sweep([p, m, m2, e], w, { radial: 3, nseg: 5, q: 1 }));
      else sinew.push(cableBundle([p, m, m2, e], { n: 3, r: w, q: 0.3, bindEvery: 0, clampEvery: 0, seed: k + 11 }).strands);
      if (!far) bone.push(boneKnot(p, 0.14, { q: 0.45, seed: 30 + k }));
      bone.push(rootFlare(e, [0, -1, 0], w * 1.25, { q: far ? 0.35 : 0.6, h: 0.42, spread: 2.6, seg: 14 }));
    }
    // ---- the console on the landing: on the block of the anchor cell itself, two horns to brace against and the air cock's
    //      wheel; the main's branch comes to it from the sulcus, over the gap and over the heads of whoever looks in
    if (variant === 'landing') {
      const at = (x, y, z) => [POST[0] + x, POST[1] + y, POST[2] + z], top = at(0, 0.98, -0.06), path = [on(-0.95, SULCUS - 0.1, -0.02), COCK, [-1.0, 4.5, 3.0], [0.0, 4.75, 4.6], at(-0.02, 1.9, -0.42), at(0, 1.0, -0.2)];
      // (the block of the anchor is the machine's own: a trunk of ribs out of the deck, four roots at its corners, a collar of bone
      // round its table)
      const sq = (a) => 1 / Math.pow(Math.pow(Math.abs(Math.cos(a)), 5) + Math.pow(Math.abs(Math.sin(a)), 5), 0.2);
      chitin.push(tubeGrid([at(0, 0, 0), at(0, 0.5, 0), at(0, 0.985, 0)], (t, a) => sq(a) * (0.5 + 0.022 * Math.cos(t * 44) + 0.03 * Math.pow(t, 6)) * (1 + (far ? 0 : 0.012 * Math.cos(a * 16))), { nseg: far ? 2 : 16, radial: far ? 8 : 24, minRadial: 8, q: 1, cap: true, up: [1, 0, 0], aW: () => 0 }));
      const c = []; for (let k = 0; k < 24; k++) { const a = k / 24 * TAU, r = 0.52 * sq(a); c.push(at(Math.cos(a) * r, 0.955 + 0.02 * Math.cos(k * 2.1), Math.sin(a) * r)); }
      bone.push(sweep(c.concat([c[0]]), (t) => 0.05 * (1 + (far ? 0 : 0.22 * Math.cos(t * TAU * 12))), { closed: true, nseg: far ? 8 : 48, radial: far ? 3 : 6, q: 1 }));
      if (!far) {
        for (let k = 0; k < 4; k++) { const x = k & 1 ? 1 : -1, z = k & 2 ? 1 : -1, l = 0.16 + 0.06 * ((k * 7) % 3); bone.push(ribBand([at(x * 0.47, 0.95, z * 0.47), at(x * 0.5, 0.55, z * 0.5), at(x * 0.52, 0.14, z * 0.52), at(x * (0.52 + l), 0.015, z * (0.55 + l * 0.7))], 0.075, { q: 0.6, segs: 12, radial: 6, tip: 0.35, head: 1.1, up: [z, 0, -x], keelSide: 1 })); }
        const st = conduit(path, 0.06, { q: 0.3, ribs: 5, collarEvery: 0.9, flare: [1.2, 1.3], seed: 6 });
        sinew.push(st.sheath); bone.push(st.collars, boneKnot(COCK, 0.11, { q: 0.5, seed: 12 }));
        for (const sx of [-1, 1]) bone.push(ribBand([at(sx * 0.4, 0.95, 0.36), at(sx * 0.47, 1.06, 0.4), at(sx * 0.43, 1.24, 0.4), at(sx * 0.3, 1.35, 0.33)], 0.06, { q: 0.6, segs: 8, radial: 6, tip: 0.3, up: [0, 0, 1], keelSide: sx }));
        const w = at(0, 1.13, 0.02);
        chitin.push(sweep(pathArc(w, 0.17, 0, TAU, 16), 0.022, { closed: true, nseg: 20, radial: 5, q: 1 }), sweep([top, w], (t) => 0.1 - 0.06 * t, { radial: 7, nseg: 4, q: 1 }));
        for (let k = 0; k < 3; k++) { const a = k / 3 * TAU + 0.3; chitin.push(sweep([w, [w[0] + 0.17 * Math.sin(a), w[1], w[2] + 0.17 * Math.cos(a)]], 0.014, { radial: 4, nseg: 1, q: 1 })); }
      } else chitin.push(sweep(path, 0.07, { radial: 3, nseg: 8, q: 1 }));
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
    v.hack = D._inst(S.g.inmost_hackle, S.m.chitin, dev.u, NH, near);
    for (let i = 0; i < NH; i++) v.hack.instanceMatrix.array[i * 16 + 15] = 1;
    v.lc = LAMP_C.clone(); v.hue = new THREE.Color('#6dff9a');
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.sc = new THREE.Vector3(1, 1, 1);
    // the froth of a bled main
    v.froth = D._points(NP, { uColor: rawCol(1, 0.56, 0.16), uI: 0.01, uSize: 0.1 }, near, dev.seed);
    v.fUp = new Float32Array(NP);
    for (let i = 0; i < NP; i++) v.fUp[i] = v.froth.userData.meta[i * 4 + 3];
    // eased values, all fractions: ph the time into this beat (s), T its length, jit this beat's raggedness, go how much it beats
    v.s = { ph: 0.01, T: 0.97, jit: 0.01, go: 0.99, fl: 0.6, amp: 0.01, lit: 0.31, bl: 0.01, seed: 0.37, kick: 0.01, win: 0.5, up: -0.5, pulse: 0.01, tp: 0.25, run: 0.99 };
    v.beats = 0; v.heard = 0;                                                                                   // (beats struck here, and heard: the sound goes by the same clock)
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, live = st.on !== false ? k01(dev.pw * 5) : 0, stop = Math.max(k01(st.stop), 1 - live, st.jam === true ? 1 : 0), ho = k01(st.ho), her = f.occ[0] ? 1 : 0;
    // 1. the clock of it: her pulse; on its own it idles at 40, stopped it lies still and quivers now and then
    let bpm = typeof st.bpm === 'number' && st.bpm > 20 && st.bpm < 200 ? st.bpm : 40;
    const fear = k01((bpm - 78) / 60);
    s.tp += (k01(st.tp) - s.tp) * (1 - Math.exp(-dt * 0.8));                                                 // (the hive's temper: a second or two behind it)
    s.run += (live - s.run) * (1 - Math.exp(-dt * 1.5));
    s.go += ((stop > 0.5 ? 0.1 : 1) - s.go) * (1 - Math.exp(-dt * (stop > 0.5 ? 1.1 : 0.22)));             // (it stops within three seconds; it takes six beats to come back)
    s.fl += (k01(st.fl) - s.fl) * (1 - Math.exp(-dt * 0.7));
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
    const depth = (dev.cfg && typeof dev.cfg.beat === 'number' ? 0.5 + 0.7 * k01(dev.cfg.beat) : 1) * (0.022 + 0.05 * s.fl) * (1 - 0.4 * fear) * (ho > 0.5 ? 0.6 : 1) * s.go;
    s.amp += (depth - s.amp) * (1 - Math.exp(-dt * 3));
    s.pulse = vp * s.go;
    // (one shader sine gives both: it is minus the ventricles' squeeze where aT is 0 and minus the atria's where it is 1)
    const dv = v.fleshDv, sv = Math.asin(vp), sa = Math.asin(ap);
    dv.uPh = -sv + TAU; dv.uK = sa - sv + TAU; dv.uAmp = s.amp;
    dv.uGlowI += glowStep((0.12 + 0.5 * s.fl) * dev.glowK * s.go - dv.uGlowI);
    // 2. the arteries: steady light by the flow, swelling on the beat only while the beat is slow enough to be calm; a front
    //    down them with every beat; embers when it has stopped
    const A = v.artDv, slow = bpm * dev.look.pulseK <= 108 ? 1 : 0;
    if (dev.cfg && dev.cfg.artery !== v.artC) { v.artC = dev.cfg.artery; setHex(v.hue, v.artC, '#6dff9a'); }
    // (a sharp hive burns in its own colour turned toward a sour yellow; the lamp over her cools)
    const sh = 0.75 * s.tp * s.tp, C = A.uColor, H = v.hue, W = v.lc;
    C.r = H.r + (0.95 - H.r) * sh; C.g = H.g + (0.62 - H.g) * sh; C.b = H.b + (0.05 - H.b) * sh;
    W.r = LAMP_C.r + (LAMP_COLD.r - LAMP_C.r) * sh; W.g = LAMP_C.g + (LAMP_COLD.g - LAMP_C.g) * sh; W.b = LAMP_C.b + (LAMP_COLD.b - LAMP_C.b) * sh;
    s.lit += ((0.02 + 0.08 * s.run + (0.32 + 0.42 * s.fl) * (ho > 0.5 ? 0.6 : 1) * Math.max(0, (s.go - 0.1) / 0.9)) - s.lit) * (1 - Math.exp(-dt * 1.4));
    A.uI += glowStep((s.lit * 1.15 * (1 + 0.16 * slow * vp)) * dev.glowK - A.uI);
    A.uInner += glowStep(0.85 * slow * s.go * (0.3 + 0.7 * s.fl) * dev.glowK - A.uInner);
    A.uFront = -0.6 + s.ph * 14;
    A.uAmp = 0.32 * s.go;
    s.win += ((0.35 + 0.65 * her * (1 - 0.5 * ho)) * (0.4 + 0.6 * s.go) - s.win) * (1 - Math.exp(-dt * 0.9));
    if (!f.full) return;
    // 3. the hackles: flat along the muscle in a mild hive, standing in a sharp one, and trembling when it is at its worst
    const up = 0.1 + 1.15 * s.tp + (s.tp > 0.6 ? 0.05 * s.tp * Math.sin(f.t * 21) * s.run : 0);
    if (up - s.up > 0.004 || s.up - up > 0.004) {
      s.up = up;
      const a = v.hack.instanceMatrix.array, c = Math.cos(up), n = Math.sin(up);
      for (let i = 0; i < NH; i++) {
        // (its length L turned from the way it lies toward the normal; its hook K toward the muscle's far side; its breadth across)
        const h = HACKLES[i], p = h[0], d = h[1], o = h[2], k = i * 16, g = 0.85 + 0.3 * ((i * 7) % 5) / 4;
        const lx = d[0] * c + o[0] * n, ly = d[1] * c + o[1] * n, lz = d[2] * c + o[2] * n, kx = d[0] * n - o[0] * c, ky = d[1] * n - o[1] * c, kz = d[2] * n - o[2] * c;
        a[k] = (ly * kz - lz * ky) * g; a[k + 1] = (lz * kx - lx * kz) * g; a[k + 2] = (lx * ky - ly * kx) * g;
        a[k + 4] = lx * g; a[k + 5] = ly * g; a[k + 6] = lz * g; a[k + 8] = kx * g; a[k + 9] = ky * g; a[k + 10] = kz * g;
        a[k + 12] = p[0]; a[k + 13] = p[1]; a[k + 14] = p[2];
      }
      v.hack.instanceMatrix.needsUpdate = true;
    }
    // 4. froth at the crown's joints while the main is open, thinning after: beads of sap that cling to a vessel and run down it, then
    //    let go and rise; every fifth one drips from the cock at the console
    s.bl += ((st.bleed >= 2 ? 0.45 : st.bleed >= 1 ? 1 : 0) - s.bl) * (1 - Math.exp(-dt * 0.8));
    v.froth.visible = s.bl > 0.03;
    if (v.froth.visible) {
      const P = v.froth.geometry.attributes.position, a = P.array, M = v.froth.userData.meta;
      for (let i = 0; i < NP; i++) {
        let u = v.fUp[i] + dt * (0.25 + 0.2 * M[i * 4 + 1]);
        if (u >= 1) u -= 1;
        v.fUp[i] = u;
        const w = M[i * 4], on = i < NP * s.bl;
        if (!on) { a[i * 3 + 1] = -60; continue; }
        if (i % 5 === 4 && dev.kv === 'landing') { a[i * 3] = SPOUT[0] + 0.12 * M[i * 4 + 2]; a[i * 3 + 1] = SPOUT[1] - 0.75 * u * u; a[i * 3 + 2] = SPOUT[2] - 0.05 * M[i * 4 + 1]; continue; }
        const J = JOINTS[i & 3], fall = u < 0.6 ? u / 0.6 : 1, rise = u < 0.6 ? 0 : (u - 0.6) / 0.4, r = JR[i & 3] * (1.0 + 0.16 * fall) + 0.22 * rise;
        a[i * 3] = J[0] + Math.sin(w + 0.3 * fall) * r; a[i * 3 + 1] = J[1] + 0.3 - 0.62 * fall * fall + 0.5 * rise * rise; a[i * 3 + 2] = J[2] + Math.cos(w + 0.3 * fall) * r;
      }
      P.needsUpdate = true;
    }
    v.froth.userData.dv.uI += glowStep(0.5 * s.bl * dev.glowK - v.froth.userData.dv.uI);
    // 5. she lies in it: a band at each wrist, its cable to the pillar; nobody there: the cables lie over the two rests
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
    } else for (let i = 0; i < 2; i++) T.set(i, D._toWorld(dev, v.b.copy(IDLE[i])), D._toWorld(dev, v.a.copy(CAP[i])), 0.12, 0.011);
  },

  // the beat, for whatever is drawn with her (0..1: the squeeze of this moment)
  sig(D, dev, out) { out.beat = dev.vis ? dev.vis.s.pulse : 0; },
  // the light in the window: warm, over her; low when nobody is there, lower when it has stopped
  lamp(D, dev, o) {
    const v = dev.vis, p = v.lp || (v.lp = new THREE.Vector3());
    D._toWorld(dev, p.copy(LAMP));
    o.x = p.x; o.y = p.y; o.z = p.z; o.col = v.lc; o.want = 1.15 * v.s.win * dev.pwK;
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
// its voice, one with what is seen: a lub and a dub each time the muscle above starts a beat (its raggedness with it), as loud as
// the hive's warmth is strong and the panel's volume says, halved by every deck between; nothing while it is stopped or dark.
// (a landmark: fx.js is silent for a Heart that sounds itself)
export function sound(D, dev, au, k) {
  const v = dev.vis;
  if (!v || v.heard === v.beats) return;
  v.heard = v.beats;
  const st = dev.st, e = au.vol && au.vol.effects > 0 ? au.vol.effects : 0;
  if (!e || st.stop || st.on === false || !(dev.pw > 0) || typeof au.hollowBeat !== 'function') return;
  const hub = D.game && D.game.hollow, n = hub && typeof hub.deckSteps === 'function' ? Math.min(3, hub.deckSteps(dev.pos[0] + 0.5, dev.pos[1] + 0.5, dev.pos[2] + 0.5)) || 0 : 0;
  const g = 0.9 * k / e * Math.pow(0.5, n) * (dev.cfg && typeof dev.cfg.beat === 'number' ? 1.6 * k01(dev.cfg.beat) : 1);
  if (g > 0.002) au.hollowBeat(g, 0.7 + 0.6 * k01(st.fl));
}

export default KIND;
export { ARTERY_LEN };

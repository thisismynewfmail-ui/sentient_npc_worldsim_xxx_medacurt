// kind_inmost.js - the Inmost Heart: the Vital Column grown into one heart, four metres across, hung in the shaft of the hive.
// The ventricles below, a waist at the landing's rail, two atria above. Its four great vessels climb out of the crown to the
// underside of the deck above and are rooted there; eight stays brace its foot under the edge of the landing's own deck. Six
// chitin bands grown from a keel of bone hold it. On the landing's side it is cut open, flat, like an anatomical model: in the
// cut stands a valve's frame, a tall angular portal of bone with three pointed cusps, its three stiff leaves folded back
// against the muscle like doors, and behind it a shallow rigid back wall of chitin and trabecular bone. The woman is not in the
// heart: her couch stands before the cut, on a vertebral bracket that runs on to the landing, with nothing before her and
// nothing round her. A band at each wrist reads her pulse; two cables carry it to a bar on the back wall, and the chordae, a fan
// of taut dark cables, from there to the three cusps.
//
// WHAT EACH PART SHOWS: her pulse on its way - a bead of light from each wrist to the bar, then one up every chorda, and at
// their end the muscle strikes; the beat of the muscle, and its sound - st.bpm, her own (ragged and shallow when it is a
// frightened one); its depth and the arteries' light, with the front that runs down them each beat - st.fl; the hackles beside the
// portal and down the keel, the arteries' hue, the lamp's warmth - st.tp, the hive's temper; an idle beat on its own, no beads
// and a dim portal - st.ho, a handover; the arteries fading to embers - st.stop, or no power; froth at the crown and the cock -
// st.bleed.
import * as THREE from 'three';
import { rawCol, setHex, mergeX, withAttr, sweep, latheX, tubeGrid, pathArc, rootFlare, boneKnot, ribBand, collarAt,
  seatGeo, seeded } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';
import { REST, FOOT } from './pose_inmost.js';

// (biomech's c01 called with a computed number makes one new number a call: the frame has its own)
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);

// ---- the plan of the body, in metres about the column's axis: x to a visitor's right, y up from the hub, z toward the landing
const SEAT_Y = 1.0, SEAT_Z = 1.8;                  // her seat: dev_inmost.SEAT says the same
const WIN = [0, 1.55, 0];                          // the point everything is seen from: every wall point is a direction from here
export const CUT = 1.05;                                  // the plane the front is cut off at; all of her is before it
// the portal: its corners in the cut, seven of them, straight between (from the sill's left end, sunwise seen from the landing)
const PORTAL = [[1.02, 0.22], [1.25, 0.95], [1.2, 2.15], [0.08, 2.98], [-1.2, 2.2], [-1.27, 0.88], [-1.02, 0.22]];
const APEX = 3, SHOULDER = [2, 4];                 // the corners that carry its three cusps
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
  [[0, 1.5, 0.15], [1.72, 2.05, 1.5], 0],          // the breadth of it that the portal is cut into
].map(([c, r, l]) => ({ c, r, m: Math.min(...r), cs: Math.cos(l), sn: Math.sin(l) }));
function field(x, y, z) {
  let d = 9;
  for (let i = 0; i < MASS.length; i++) {
    const M = MASS[i], dx = x - M.c[0], dy = y - M.c[1], dz = z - M.c[2], u = (dx * M.cs + dy * M.sn) / M.r[0], w = (dy * M.cs - dx * M.sn) / M.r[1], t = dz / M.r[2];
    const e = (Math.sqrt(u * u + w * w + t * t) - 1) * M.m, k = 0.34, h = Math.max(0, Math.min(1, 0.5 + 0.5 * (d - e) / k));
    d = d * (1 - h) + e * h - k * h * (1 - h);
  }
  const p = z - CUT, h = Math.max(0, Math.min(1, 0.5 + 0.5 * (d - p) / 0.16));          // (and the front cut off, its edge a little rounded)
  return p * (1 - h) + d * h + 0.16 * h * (1 - h);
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
// the portal's outline: how far it is from its middle at the bearing phi (0 to the right, PI/2 up), and the half-angle of that from WIN
const outline = (phi) => {
  const c = Math.cos(phi), s = Math.sin(phi); let best = 9;
  for (let i = 0; i < PORTAL.length; i++) {
    const A = PORTAL[i], B = PORTAL[(i + 1) % PORTAL.length], ax = A[0] - WIN[0], ay = A[1] - WIN[1], ex = B[0] - A[0], ey = B[1] - A[1], k = c * ey - s * ex;
    if (Math.abs(k) < 1e-9) continue;
    const r = (ax * ey - ay * ex) / k, t = (ax * s - ay * c) / k;
    if (r > 0 && t > -1e-6 && t < 1 + 1e-6 && r < best) best = r;
  }
  return best;
};
const winA = (phi) => Math.atan(outline(phi) / CUT);
const winDir = (phi, th) => { const s = Math.sin(th); return [Math.cos(phi) * s, Math.sin(phi) * s, Math.cos(th)]; };
const rimAt = (phi, out = 0, th = 0) => { const d = winDir(phi, winA(phi) + th), r = skin(WIN, d[0], d[1], d[2]) + out; return [WIN[0] + d[0] * r, WIN[1] + d[1] * r, WIN[2] + d[2] * r]; };
// the front of the muscle over the point (x, y), or -1 where there is none
function front(x, y) {
  if (field(x, y, -0.4) > 0) return -1;
  let a = -0.4, b = CUT + 0.2;
  for (let i = 0; i < 14; i++) { const m = (a + b) / 2; if (field(x, y, m) < 0) a = m; else b = m; }
  return a;
}

// ---- the bands' heights: [height, tilt to the right, tilt back, half-width]; the second and the third run into the portal's frame
const BANDS = [[3.45, 0.2, -0.04, 0.12], [2.1, 0.13, 0.02, 0.1], [1.0, 0.2, 0.05, 0.11], [-0.5, 0.17, 0.1, 0.13], [-1.3, 0.22, 0.05, 0.105], [-1.98, 0.24, 0.0, 0.09]];
// (the heart hangs askew: its groove and its bands climb to a visitor's right)
const sulcY = (az) => SULCUS + 0.3 * Math.sin(az);
const bandY = (b, az) => b[0] + b[1] * Math.sin(az) * 2 + b[2] * Math.cos(az) * 2;

// ---- the muscle's skin as it is DRAWN: rows of points from the portal's edge round to the back, the smooth masses with their
// relief (the swirl of fibre, the groove of the sulcus, the seams the bands press)
const MESH = {};
let SKIN = null;                                   // the one everything is laid on now: the near one's, or the far one's
function skinRows(far) {
  const nc = far ? 28 : 52, nr = far ? 13 : 25, rows = [];
  for (let i = 0; i <= nr; i++) {
    const u = i / nr, row = [];
    for (let j = 0; j <= nc; j++) {
      const phi = (j % nc) / nc * TAU, a0 = winA(phi), d = winDir(phi, a0 + (Math.PI - a0) * (0.82 * u + 0.18 * u * u));
      let r = skin(WIN, d[0], d[1], d[2]);
      const y = WIN[1] + d[1] * r, az = Math.atan2(d[0] * r, d[2] * r), e = Math.min(1, u * 7), low = Math.max(0, Math.min(1, (sulcY(az) - y) / 0.6));
      let o = 0.05 * low * Math.cos(9 * az + 2.6 * y) * e + 0.035 * (1 - low) * Math.cos(y * 13 + 3 * Math.sin(az * 2)) * e - 0.1 * Math.exp(-(((y - sulcY(az)) / 0.17) ** 2)) * e;
      if (!far) for (const b of BANDS) o -= 0.055 * Math.exp(-(((y - bandY(b, az)) / (b[3] * 1.3)) ** 2)) * e;
      r += o;
      row.push([WIN[0] + d[0] * r, WIN[1] + d[1] * r, WIN[2] + d[2] * r]);
    }
    rows.push(row);
  }
  return { rows, nc, nr };
}
function layOn(q) { const k = q < 0.7 ? 'far' : 'near'; SKIN = MESH[k] || (MESH[k] = skinRows(k === 'far')); return SKIN; }
// a point of the drawn skin, at the azimuth az (0 at the landing, + to a visitor's right) and about the height y, `off` metres
// out of it along its normal (the ray from the portal's middle through the masses there, met with the very facet drawn)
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

// ---- the muscle's skin with its cut, and the great vessels grown out of its crown (one flesh; the vessels hold still)
const VESSELS = [   // [path, radius at the root, at the end, seed]: up the shaft, each to its own quarter of the deck above
  [[[-0.05, 3.2, -0.15], [-0.08, 4.3, -0.02], [0.2, 5.15, -0.12], [0.8, 5.65, -0.7], [1.75, 6.1, -1.35], [2.55, 7.6, -2.2], [2.9, 9.6, -2.75], [3.4, 11.4, -3.3], [3.45, 12.15, -3.35]], 0.6, 0.34, 3],       // the great arch
  [[[0.6, 3.1, 0.05], [0.55, 4.0, 0.4], [0.05, 4.8, 0.66], [-0.8, 5.25, 0.2], [-1.65, 5.6, -0.9], [-2.5, 6.9, -2.1], [-2.75, 9.0, -2.55], [-3.35, 11.3, -3.3], [-3.4, 12.15, -3.35]], 0.5, 0.3, 5],      // the second, crossing before it
  [[[-1.25, 3.9, -0.35], [-1.38, 4.8, -0.3], [-1.75, 6.0, 0.2], [-2.35, 7.6, 1.2], [-2.6, 9.6, 2.2], [-3.3, 11.4, 3.25], [-3.4, 12.15, 3.35]], 0.46, 0.27, 7],
  [[[1.3, 3.8, -0.5], [1.52, 4.6, -0.35], [2.0, 5.7, 0.25], [2.2, 7.3, 1.4], [2.75, 9.4, 2.15], [3.35, 11.3, 3.2], [3.4, 12.15, 3.35]], 0.42, 0.25, 9],
];
const DECK_UP = 12, DECK = 1;                      // the undersides of the deck above and of the landing's own (hive_gen2: hub + 12, hub + 1)
const ears = () => [[[on(1.75, 3.75, -0.1), on(1.35, 3.6, -0.02), on(0.95, 3.38, 0), on(0.6, 3.28, -0.05)], 0.36, 1], [[on(-1.4, 3.1, -0.1), on(-1.05, 3.32, 0), on(-0.72, 3.6, 0), on(-0.42, 3.8, -0.06)], 0.32, 2]];
const ROOT = [[0.82, -2.35, -0.15], [0.88, -2.95, -0.12], [0.66, -3.5, -0.05], [0.22, -4.0, 0.02], [-0.2, -4.25, 0.1]];      // (its apex, closed, curling under)
const vesselR = (v, q) => (t, a) => { const [, r0, r1] = v; return (r0 + (r1 - r0) * t + 0.22 * Math.exp(-t * 9)) * (1 + (q < 0.7 ? 0 : 0.05 * Math.cos(a * 4 + t * 9) + 0.04 * Math.cos(t * 38))); };
export function muscle(q) {
  const far = q < 0.7, rows = layOn(q).rows, list = [];
  const beat = (p) => { const az = Math.atan2(p[0], p[2]); let w = 1; for (const b of BANDS) w *= 1 - 0.8 * Math.exp(-(((p[1] - bandY(b, az)) / (b[3] * 1.6)) ** 2)); return w; };
  list.push(grid(rows, (p) => { const t = Math.max(0, Math.min(1, (p[1] - 2.5) / 0.7)); return t * t * (3 - 2 * t); }, (p, u) => beat(p) * Math.min(1, Math.max(0, (u - 0.03) * 7)), 9, -1));
  for (const v of VESSELS) list.push(still(tubeGrid(v[0], vesselR(v, q), { nseg: far ? 9 : 24, radial: far ? 6 : 9, minRadial: 5, q: 1, aW: () => 0 }), 1));
  list.push(still(tubeGrid(ROOT, (t, a) => (0.6 * Math.pow(1 - t, 0.7) + 0.05 + 0.2 * Math.exp(-t * 6)) * (1 + (far ? 0 : 0.06 * Math.cos(a * 5 + t * 4))), { nseg: far ? 4 : 12, radial: far ? 7 : 12, minRadial: 6, q: 1, cap: true }), 0));
  // the two ears of the atria, laid forward over the groove: a crimped fold each
  for (const [pts, r, sd] of ears()) list.push(still(tubeGrid(pts, (t, a) => r * Math.pow(Math.sin(Math.PI * Math.min(1, 0.1 + t * 0.9)), 0.6) * (1 + (far ? 0 : 0.13 * Math.cos(t * 30 + sd) + 0.07 * Math.cos(a * 4 + t * 8))) * (0.55 + 0.45 * Math.abs(Math.cos(a))), { nseg: far ? 5 : 15, radial: far ? 6 : 9, minRadial: 6, cap: true, q: 1 }), 1));
  return mergeX(list);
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
    lay((t, nn) => { const az = s * (0.1 + 2.95 * t); return on(az, sulcY(az) + 0.55 * Math.exp(-((az / 0.62) ** 2)) + 0.05 * Math.sin(t * 13 + s) * Math.min(1, t * 4), 0.012, nn); }, far ? 14 : 34, 0.074, 0.04, 0);
    for (let k = 0; k < 7; k++) {
      // (long ones and short ones, each wandering its own way down toward the apex, never two alike)
      const az0 = 1.06 + k * 0.325 + 0.07 * Math.sin(k * 2.3 + s), y0 = sulcY(s * az0), y1 = (k === 0 ? (s > 0 ? -1.55 : -1.25) : [-0.75, 0.75, -1.85, 0.1, -1.2, 1.2, -1.6][(k + (s > 0 ? 3 : 0)) % 7]), turn = k === 0 ? 0 : (rnd() - 0.45) * 0.8, w = rnd() * TAU, A = 0.09 + 0.09 * rnd();
      // (the first of each side keeps clear of the portal, and turns in under its sill)
      const az = (t) => s * (az0 + turn * t * t * 0.8 - (k === 0 ? 0.8 * Math.pow(Math.max(0, Math.min(1, (0.0 - y0 - (y1 - y0) * t) / 1.3)), 1.3) : 0) + A * Math.sin(w + t * 8.5) * Math.min(1, t * 3)), yy = (t) => y0 + (y1 - y0) * t, from = 0.4 + az0 * 1.9;
      const end = lay((t, nn) => on(az(t), yy(t), 0.004, nn), far ? 8 : Math.max(10, Math.round((y0 - y1) * 4)), 0.056, 0.02, from);
      if (far) continue;
      for (const [t0, dz, dy] of [[0.3, 0.3, -0.75], [0.6, k ? -0.27 : 0.3, -0.6]]) {
        const v = 0.8 + 0.3 * rnd();
        lay((t, nn) => on(az(t0) + s * dz * Math.pow(t, 0.75) + 0.03 * Math.sin(t * 9 + k) * t, yy(t0) + dy * t * v, 0.002, nn), 6, 0.034, 0.013, from + (end - from) * t0, false);
      }
    }
  }
  return mergeX(list);
}
const ARTERY_LEN = 9.4;

function shapes(g) {
  if (g.inmost_muscle) return;
  g.inmost_muscle = muscle(1); g.inmost_muscleFar = muscle(0.45);
  g.inmost_art = arteries(1); g.inmost_artFar = arteries(0.45);
  // a hackle: a curved blade of chitin, its root at the origin, rising along +y and hooked toward +z
  g.inmost_hackle = still(sweep([[0, -0.05, 0], [0, 0.1, -0.012], [0, 0.22, 0.02], [0, 0.33, 0.1]], (t) => 0.034 * (1 - 0.94 * Math.pow(t, 1.5)), { nseg: 4, radial: 4, q: 1, profile: (a) => [Math.cos(a), 0.45 * Math.sin(a)], up: [1, 0, 0] }));
  g.inmost_bead = latheX([[0, -1.3], [1, 0], [0, 1.3]], { seg: 6, q: 1 });
  g.inmost_cuff = mergeX([latheX([[0.9, -0.55], [1.12, -0.5], [1.22, -0.2], [1.12, 0], [1.22, 0.2], [1.12, 0.5], [0.9, 0.55]], { seg: 10 }), boneKnot([0, 0, 1.25], 0.4, { seed: 3, q: 0.5 })].map((x) => still(x)));
}

// where a band is taken into the portal's frame, on the side s
function bandEnd(b, s) {
  let best = 9, at = null;
  for (let k = 0; k <= 60; k++) { const phi = s > 0 ? -1.2 + 2.4 * k / 60 : Math.PI - 1.2 + 2.4 * k / 60, p = rimAt(phi, 0.06), e = Math.abs(p[1] - bandY(b, Math.atan2(p[0], p[2]))); if (e < best) { best = e; at = p; } }
  return at;
}
// behind the portal: how far back the wall stands, the bar of bone across it that takes her pulse, and the chordae: from a place on
// the bar up to one of the frame's three cusps [x on the bar, cusp, how far along the cusp's root]
const WALL = 0.4, BAR = (x) => [x, 0.86 + 0.1 * Math.cos(x * 1.9 + 0.3), WALL + 0.13];
const ROOTS = [PORTAL[APEX], PORTAL[SHOULDER[0]], PORTAL[SHOULDER[1]]].map((c) => [c[0] * 0.93, WIN[1] + (c[1] - WIN[1]) * 0.93, CUT - 0.06]);
const CHORDS = [[-0.62, 0, -0.05], [-0.3, 0, -0.02], [0.18, 0, 0.02], [0.56, 0, 0.05], [0.05, 1, -0.05], [0.42, 1, -0.02], [0.72, 1, 0.01], [0.94, 1, 0.04], [-0.12, 2, 0.05], [-0.48, 2, 0.02], [-0.78, 2, -0.02], [-0.97, 2, -0.05]]
  .map(([x, c, d]) => [BAR(x), [ROOTS[c][0] + d * (c ? 0.6 : 1), ROOTS[c][1] - (c ? Math.abs(d) : 0), ROOTS[c][2] - 2 * Math.abs(d)]]);
const CAP = [-1, 1].map((s) => new THREE.Vector3(...BAR(s * 0.99)));
const IDLE = [-1, 1].map((s) => new THREE.Vector3(s * REST.x, SEAT_Y + REST.y + 0.03, SEAT_Z - REST.z));      // where the bands lie with nobody there
const NB = CHORDS.length + 2, CH = new Float32Array(CHORDS.flat(2));                                            // the beads: her two cables', then one a chorda
// three strands laid round each other, for the stays
const STRANDS = [0, 1, 2].flatMap((k) => [[0, 1.05], [1.05, 0.62]].map(([d, r]) => [Math.cos(k / 3 * TAU + d) * r, Math.sin(k / 3 * TAU + d) * r]));
// the hackles: rows of them on the muscle beside the portal and down both sides of the keel: [root, the way each lies, out of the
// muscle]; they lie flat along it in a mild hive and stand up as its temper rises
const HACKLES = (() => {
  layOn(1);
  const out = [], add = (az, y, dir) => { const n = [0, 0, 0], p = on(az, y, 0.01, n), k = dir[0] * n[0] + dir[1] * n[1] + dir[2] * n[2], d = [dir[0] - n[0] * k, dir[1] - n[1] * k, dir[2] - n[2] * k], l = Math.hypot(...d) || 1; out.push([p, d.map((v) => v / l), n]); };
  for (let i = 0; i < 6; i++) add(-0.24 - 0.12 * i, 3.42 - 0.13 * i + 0.1 * (i % 2), [-0.5, 1, 0]);
  for (const s of [-1, 1]) for (let i = 0; i < 6; i++) add(s * (0.98 + 0.1 * (i % 2) - 0.05 * i), 0.42 - 0.24 * i + 0.3 * s * 0.6, [s * 0.6, -1, 0]);
  for (const s of [-1, 1]) for (let i = 0; i < 6; i++) add(Math.PI + s * 0.3, 3.0 - i * 0.85, [s * 0.9, -0.7, 0]);
  return out;
})();
const NH = HACKLES.length;
const JOINTS = VESSELS.map((v) => v[0][1]);        // the crown's joints: a bled main froths here, and at the console's cock
const JR = VESSELS.map((v) => vesselR(v, 0.45)(0.16, 0));
const NP = 240, SPOUT = [POST[0], POST[1] + 1.0, POST[2] - 0.2];
// where a light cell comes up out of the conduit, on the console's table, and where water and gel for her are put in
const CELL = [POST[0] - 0.29, POST[1] + 1.0, POST[2] - 0.2], FEED = [POST[0] + 0.28, POST[1] + 1.0, POST[2] + 0.1];
export const HUNG = 'inmost:landing';                     // (dev.kv of a Heart with its console)
const LAMP_COLD = rawCol(1.25, 2.1, 1.7);
const LAMP = new THREE.Vector3(0.3, 2.6, 2.2), LAMP_C = rawCol(2.5, 1.62, 0.92);

const KIND = {
  tier: 'hero', at: [0, 1.4, 0], origin: [-0.5, 0, 0.5],
  lod: { build: 110, full: 70, any: 130, imp: 200, span: 'column' },
  far: true, carried: true,
  seats: [seat(0, SEAT_Y, SEAT_Z, Math.PI)], pose: 'inmost',
  standin: { on: 'calm', off: 'calm', mix: [['endure', 0.2]] },
  demo: { st: { bpm: 62, fl: 0.82, tp: 0.25, ho: 0, stop: 0, bleed: 0, cell: 1 }, st2: { bpm: 66, fl: 0.4, tp: 1, ho: 0, stop: 0, bleed: 1, cell: 0 }, occ: 1, g: { ax: [-1, -2, -5] } },
  reads: ['bpm', 'fl', 'tp', 'ho', 'stop', 'bleed', 'cell'],
  budget: { draws: 14, drawsFar: 4, tris: 30000, verts: 32000, farVerts: 6000 },
  low: -4.4,
  sound: { r: 90, fn: 'inmost', landmark: true },
  view: [1.25, 13.4, 0.08, Math.PI + 0.12, 0.75], detail: [0, 1.7, 1.5, 3.2, Math.PI, 0.18], cam: [9.5, 3.4, -0.18],
  beacons: [[0, 1.7, 2.2, 4.5, '#6dff9a', (d) => (d.vis ? d.vis.s.lit : k01(d.st.fl)) * d.glowK]],
  pick: [[-2.2, 0.1, -2.0, 2.2, 3.2, 2.5], [-2.2, 3.2, -1.7, 2.2, 4.8, 1.4], [-1.6, -2.7, -1.8, 2.1, 0.1, 1.9], [0, 2, 5.1, 1, 3.4, 5.9]],
  // (points in the anchor cell's own frame: all the work is done from the landing, at the console, never at her)
  service: { bleed: ['valve', [0, 1.15, 0.1], null, 'a'], restart: ['brace', [0, 1.25, 0.16], null, 'a'], keep: ['tend', [0.28, 1.1, 0.1], null, 'a'], _: ['tend', [-0.2, 1.1, 0.1], null, 'a'] },

  // (for the loading arms, in the model's frame: both on the console, four metres in front of her)
  out: [CELL[0], CELL[1] + 0.12, CELL[2]], in: FEED,

  // (hung in the hive the tile names the column's axis, and the console stands out on the landing; without that there is no landing)
  variant: (dev) => (dev.g && Array.isArray(dev.g.ax) ? 'landing' : ''),

  // (drawn far too: the landing's console and its branch stand and hang as they do near)
  parts(q, variant) {
    layOn(q);
    const far = q < 0.7, bone = [], chitin = [], sinew = [];
    // ---- the six bands, each grown out of the keel behind, thickest at the sides; the second and the third run into the
    //      portal's frame and swell where they are taken into it
    BANDS.forEach((b, i) => {
      const cut = i === 1 || i === 2, a0 = cut ? 1.0 : -Math.PI, a1 = cut ? TAU - 1.0 : Math.PI, n = far ? 14 : 30, pts = [];
      if (cut) pts.push(bandEnd(b, 1));
      for (let k = 0; k <= n; k++) { const az = a0 + (a1 - a0) * k / n; pts.push(on(az, bandY(b, az), 0.03)); }
      if (cut) pts.push(bandEnd(b, -1));
      // (a plated band: broad across the muscle, a ridge along its middle, notched a scale at a time)
      const w = (t) => b[3] * (cut ? 0.8 + 0.3 * Math.sin(Math.PI * t) + 0.75 * (Math.exp(-t * 22) + Math.exp(-(1 - t) * 22)) : 1) * (far ? 1.2 : 1.12 + 0.34 * ((t * (cut ? 12 : 15)) % 1));
      chitin.push(sweep(pts, w, { closed: !cut, nseg: far ? 18 : cut ? 30 : 33, radial: far ? 4 : 5, cap: cut, up: [0, 1, 0], q: 1,
        profile: far ? undefined : (a) => [Math.cos(a), 0.3 * Math.sin(a) * (1 + 0.5 * Math.pow(Math.abs(Math.sin(a)), 5))] }));
      if (far) return;
      // clasps of bone where a band crosses the great grooves, and at the rim
      for (const az of cut ? [1.4 + 0.1 * i, -1.6] : i === 0 ? [0.95] : [0.35, -0.95]) {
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
        bone.push(tubeGrid([A, M(0.5, 0.02), B], (t, a) => w * (0.74 + 0.34 * Math.pow(Math.abs(2 * t - 1), 2.2) - 0.3 * Math.pow(Math.abs(2 * t - 1), 14)) * (1 + 0.06 * Math.cos(a * 3)), { ts: [0, 0.07, 0.25, 0.5, 0.75, 0.93, 1], radial: 8, minRadial: 8, q: 1, aW: () => 0 }));
        bone.push(ribBand([M(0.3, w * 0.6), M(0.55, w * 1.35), M(1.0, w * 1.75), M(1.35, w * 1.6)], 0.085, { q: 0.6, segs: 9, radial: 6, tip: 0.18, head: 1.2, up: [1, 0, 0], k: 0.4, twist: 0 }));
        for (const x of [-1, 1]) bone.push(ribBand([M(0.45, w * 0.45, x * w * 0.7), M(0.5, w * 0.62, x * w * 1.35), M(0.72, w * 0.3, x * w * 1.8)], 0.055, { q: 0.5, segs: 9, radial: 5, tip: 0.6, up: n, twist: 0 }));
      }
      BANDS.forEach((b, i) => { for (const x of [-1, 1]) {
        const p = []; for (let k = 0; k <= 4; k++) { const az = Math.PI + x * (0.06 + 0.17 * k); p.push(on(az, bandY(b, az) + 0.02 * k * (i % 2 ? 1 : -1), 0.13 - 0.022 * k)); }
        bone.push(ribBand(p, b[3] * 0.62, { q: 0.6, segs: 11, radial: 6, tip: 0.12, head: 1.25, up: [0, 1, 0], twist: 0.1 }));
      } });
    }
    // ---- the portal: seven straight bars of bone let into the cut, stepped, a dark inner lip along them; a bolt at every corner
    const N7 = PORTAL.length, P3 = (p, z, k = 1) => [p[0] * k, WIN[1] + (p[1] - WIN[1]) * k, z], lerp = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
    const BEAM = [[1, -0.55], [1, 0.45], [0.45, 1], [-0.7, 1], [-0.7, -1], [0.6, -1]], LIP = [[1, -0.7], [0.5, 0.8], [-0.8, 0.8], [-0.8, -0.7]];
    for (let i = 0; i < N7; i++) {
      const A = PORTAL[i], B = PORTAL[(i + 1) % N7], L = Math.hypot(B[0] - A[0], B[1] - A[1]), m = far ? 1 : Math.max(2, Math.round(L / 0.29)), ts = [0];
      if (far) ts.push(1); else for (let k = 0; k < m; k++) ts.push((k + 0.86) / m, (k + 1) / m);                 // (scutes: each stands a finger over the next)
      bone.push(sweep([P3(A, CUT + 0.07, 1.07), P3(B, CUT + 0.07, 1.07)], (t) => 0.125 * (far ? 1.05 : 0.95 + 0.17 * ((t * m + 1e-4) % 1)), { ts, cap: true, q: 1, profile: BEAM, up: [0, 0, 1] }));
      if (far) continue;
      chitin.push(sweep([P3(A, CUT + 0.03, 0.97), P3(B, CUT + 0.03, 0.97)], 0.062, { nseg: 1, cap: true, q: 1, profile: LIP, up: [0, 0, 1] }));
      chitin.push(sweep([P3(A, CUT - 0.05, 1.07), P3(A, CUT + 0.2, 1.07), P3(A, CUT + 0.27, 1.07)], (t) => 0.1 - 0.05 * Math.max(0, (t - 0.75) / 0.25), { ts: [0, 0.72, 1], radial: 6, cap: true, q: 1 }));
    }
    //      its three cusps: a claw of bone from the apex and from each shoulder, out over the cut and down into the muscle
    for (const [i, dx, dy, w] of [[APEX, 0.16, 0.95, 0.15], [SHOULDER[0], 0.72, 0.5, 0.125], [SHOULDER[1], -0.74, 0.46, 0.135]]) {
      const c = P3(PORTAL[i], CUT + 0.1, 1.05), e = [c[0] + dx, c[1] + dy], z = Math.max(front(e[0], e[1]), front(c[0] + dx * 0.8, c[1] + dy * 0.8) - 0.3, -0.2);
      bone.push(ribBand([[c[0] - dx * 0.12, c[1] - dy * 0.12, CUT + 0.05], [c[0] + dx * 0.2, c[1] + dy * 0.22, CUT + 0.23], [c[0] + dx * 0.62, c[1] + dy * 0.6, Math.max(z, front(c[0] + dx * 0.62, c[1] + dy * 0.6)) + 0.16], [e[0], e[1], z - 0.06]], w, { q: far ? 0.4 : 0.7, segs: 12, radial: far ? 4 : 7, tip: 0.1, head: 1.25, up: [0, 0, 1], keelSide: 1, twist: 0 }));
    }
    //      two roots of the sill, down the muscle and into the fourth band
    for (const s of [-1, 1]) { const az = s * 0.72, y = bandY(BANDS[3], az); bone.push(ribBand([P3(PORTAL[s > 0 ? 0 : 6], CUT + 0.05, 1.05), [s * 1.0, -0.02, CUT + 0.13], on(az, y * 0.55, 0.09), on(az * 0.95, y - 0.05, 0.05)], 0.105, { q: far ? 0.4 : 0.6, segs: 12, radial: far ? 4 : 6, tip: 0.5, head: 1.2, up: [0, 0, 1], keelSide: 1, twist: 0 })); }
    //      the valve's three stiff leaves, folded back flat against the muscle like doors: a pointed plate each, ribbed to its point,
    //      on three knuckles of chitin
    for (const [i, a, b, len, lean, back] of [[1, 0.1, 0.92, 0.86, 0.1, 0.3], [4, 0.1, 0.95, 0.94, -0.12, 0.16], [2, 0.16, 0.9, 0.8, 0.05, 0.2]]) {
      const A = P3(PORTAL[i], 0, 1.17), B = P3(PORTAL[i + 1], 0, 1.17), H0 = lerp(A, B, a), H1 = lerp(A, B, b), ex = H1[0] - H0[0], ey = H1[1] - H0[1], l = Math.hypot(ex, ey), ox = ey / l, oy = -ex / l;
      const pt = (u, v, lift) => {
        const w = u + (0.5 + lean * 2 - u) * Math.pow(v, 1.5) * 0.94, x = H0[0] + ex * w + ox * len * v, y = H0[1] + ey * w + oy * len * v;
        return [x, y, Math.max(CUT + 0.17 - back * len * v * v, front(x, y) + 0.1) + 0.02 * Math.cos((u - 0.5) * 12) * (1 - v) + lift];
      };
      const rows = [], nv = far ? 2 : 6, nu = far ? 2 : 5;
      for (let j = 0; j <= nv; j++) { const r = []; for (let k = 0; k <= nu; k++) r.push(pt(k / nu, j / nv, 0)); for (let k = nu; k >= 0; k--) r.push(pt(k / nu, j / nv, -0.045)); r.push(r[0]); rows.push(r); }
      chitin.push(grid(rows, () => 0, () => 0, 2, -1));
      if (far) continue;
      for (const u of [0.0, 0.34, 0.66, 1.0]) bone.push(ribBand([pt(u, 0.02, 0.02), pt(u, 0.35, 0.02), pt(u, 0.7, 0.02), pt(u, 1.0, 0.0)], u % 1 ? 0.034 : 0.05, { q: 0.6, segs: 9, radial: 6, tip: 0.35, head: 1.3, up: [0, 0, 1], keelSide: 1, twist: 0 }));
      for (const u of [0.12, 0.5, 0.88]) { const c = lerp(H0, H1, u), d = 0.1; chitin.push(sweep([[c[0] - ex / l * d - ox * 0.05, c[1] - ey / l * d - oy * 0.05, CUT + 0.18], [c[0] + ex / l * d - ox * 0.05, c[1] + ey / l * d - oy * 0.05, CUT + 0.18]], 0.055, { nseg: 1, radial: 7, cap: true, q: 1 })); }
    }
    // ---- behind it, an arm's length back: straight jambs, a wall of chitin plates, dry and still
    const wall = [];
    for (let i = 0; i < N7; i++) {
      const A = PORTAL[i], B = PORTAL[(i + 1) % N7], z0 = CUT + 0.02;
      wall.push([P3(A, z0, 1), P3(B, z0, 1), P3(B, WALL + 0.12, 0.985), P3(A, WALL + 0.12, 0.985)], [P3(A, WALL + 0.12, 0.985), P3(B, WALL + 0.12, 0.985), P3(B, WALL + 0.05, 0.8), P3(A, WALL + 0.05, 0.8)]);
      if (far) wall.push([P3(A, WALL + 0.05, 0.8), P3(B, WALL + 0.05, 0.8), [0, WIN[1], WALL]]);
      else wall.push([P3(A, WALL + 0.05, 0.8), P3(B, WALL + 0.05, 0.8), P3(B, WALL + 0.09, 0.787), P3(A, WALL + 0.09, 0.787)], [P3(A, WALL + 0.09, 0.787), P3(B, WALL + 0.09, 0.787), P3(B, WALL - 0.02, 0.4), P3(A, WALL - 0.02, 0.4)], [P3(A, WALL - 0.02, 0.4), P3(B, WALL - 0.02, 0.4), P3(B, WALL + 0.02, 0.388), P3(A, WALL + 0.02, 0.388)], [P3(A, WALL + 0.02, 0.388), P3(B, WALL + 0.02, 0.388), [0, WIN[1], WALL]]);
    }
    chitin.push(facets(wall, [0, WIN[1], 4]));
    if (!far) {
      //    the trabeculae: ribs of bone up the wall at both sides, forking, no two alike; none behind her head
      const tz = WALL + 0.1;
      for (const [p, w] of [[[[-0.93, 0.3], [-1.08, 0.9], [-1.0, 1.55], [-1.05, 2.18]], 0.055], [[[-0.62, 0.28], [-0.8, 0.8], [-0.68, 1.5], [-0.82, 2.36]], 0.042], [[[-0.71, 1.25], [-0.5, 1.7], [-0.46, 2.55]], 0.032],
        [[[0.95, 0.3], [1.1, 1.0], [0.99, 1.6], [1.06, 2.16]], 0.05], [[[0.55, 0.28], [0.83, 0.9], [0.76, 1.6], [0.62, 2.46]], 0.045], [[[0.8, 1.15], [0.98, 1.45], [0.92, 2.2]], 0.03], [[[-0.34, 0.28], [-0.5, 0.6], [-0.42, 0.95]], 0.035], [[[0.24, 0.28], [0.36, 0.62], [0.3, 0.94]], 0.03]])
        bone.push(ribBand([...(p[0][1] < 0.31 ? [[p[0][0] * 0.93, 0.29, tz + 0.42 + 0.1 * Math.sin(p[0][0] * 9)]] : []), ...p.map(([x, y], i) => [x, y, tz + 0.05 * Math.sin(i * 2 + x * 5)])], w, { q: 0.6, segs: 9, radial: 6, tip: 0.6, up: [0, 0, 1], keelSide: 1, twist: 0.1 }));
      //    the bar that takes her pulse, and the chordae: taut, dark, each flared where it is let into bone
      bone.push(ribBand([-1.12, -0.7, -0.3, 0.1, 0.5, 0.85, 1.12].map((x) => { const p = BAR(x); return [p[0], p[1], p[2] - 0.03]; }), 0.062, { q: 0.7, segs: 14, radial: 7, tip: 1, head: 1, up: [0, 0, 1], keelSide: 1, twist: 0 }));
      for (const [a, b] of CHORDS) sinew.push(sweep([a, b], (t) => 0.0115 * (1 + 1.6 * Math.exp(-t * 30) + 1.6 * Math.exp(-(1 - t) * 30)), { ts: [0, 0.05, 0.5, 0.95, 1], radial: 4, q: 1 }));
    }
    // ---- the bracket her couch stands on: a column of vertebrae out of the muscle under the sill, forward and up to the underside of
    //      the landing's deck, and rooted there; two ribs brace it to the muscle, two cables hang it from the deck
    //      (HER SEAT'S frame, upright, turned into the model's: she looks out at the landing)
    const sf = (x, y, z) => [-x, SEAT_Y + y, SEAT_Z - z];
    const SPAN = [[0, -0.42, 0.75], [0, 0.0, 1.22], [0, 0.2, 1.75], [0.03, 0.32, 2.3], [0.08, 0.43, 2.9], [0.14, 0.58, 3.5], [0.2, 0.75, 4.15], [0.24, 0.92, 4.8], [0.26, DECK, 5.3]];
    if (far) bone.push(sweep(SPAN, 0.13, { radial: 4, nseg: 7, q: 1 }));
    else for (let k = 0; k + 1 < SPAN.length; k++) {
      const A = SPAN[k], B = SPAN[k + 1], w = 0.165 - 0.006 * k, l = Math.hypot(B[1] - A[1], B[2] - A[2]), ny = -(B[2] - A[2]) / l, nz = (B[1] - A[1]) / l, M = (f, h, x = 0) => [A[0] + (B[0] - A[0]) * f + x, A[1] + (B[1] - A[1]) * f + ny * h, A[2] + (B[2] - A[2]) * f + nz * h];
      bone.push(tubeGrid([A, M(0.5, 0), B], (t, a) => w * (0.72 + 0.34 * Math.pow(Math.abs(2 * t - 1), 2.2) - 0.3 * Math.pow(Math.abs(2 * t - 1), 14)) * (1 + 0.06 * Math.cos(a * 3)), { ts: [0, 0.07, 0.25, 0.5, 0.75, 0.93, 1], radial: 8, minRadial: 8, q: 1, aW: () => 0 }));
      bone.push(ribBand([M(0.6, w * 0.5), M(0.45, w * 1.3), M(0.05, w * 2.0), M(-0.3, w * 2.1)], 0.06, { q: 0.5, segs: 9, radial: 5, tip: 0.18, head: 1.2, up: [1, 0, 0], k: 0.4, twist: 0 }));
      for (const x of [-1, 1]) bone.push(ribBand([M(0.5, 0, x * w * 0.7), M(0.42, 0, x * w * 1.5), M(0.2, w * 0.4, x * w * 2.1)], 0.045, { q: 0.5, segs: 9, radial: 5, tip: 0.5, up: [0, ny, nz], twist: 0 }));
    }
    bone.push(rootFlare(SPAN[SPAN.length - 1], [0, -1, 0], 0.17, { q: far ? 0.35 : 0.6, h: 0.3, spread: 2.2, seg: 14 }));
    for (const s of [-1, 1]) {
      const e = [s * 1.5 + 0.2, DECK, 5.1], p = [s * 0.16, 0.36, 2.55];
      bone.push(ribBand([[s * 0.1, 0.12, 1.75], [s * 0.45, -0.2, 1.62], on(s * 0.5, -0.62, 0.12), on(s * 0.62, -1.0, -0.02)], 0.09, { q: far ? 0.4 : 0.6, segs: 12, radial: far ? 4 : 6, tip: 0.35, head: 1.15, up: [s, 0, 0.4], keelSide: 1, twist: 0 }));
      sinew.push(sweep([p, [s * 0.72, 0.5, 3.8], e], 0.034, { radial: far ? 3 : 5, nseg: far ? 3 : 9, q: 1 }));
      if (!far) bone.push(rootFlare(e, [0, -1, 0], 0.045, { q: 0.6, h: 0.22, spread: 2.4, seg: 10 }));
    }
    // ---- the couch: its pan on a neck of the bracket, a stalk of bone at the back up to a spoon at her shoulder blades - and nothing
    //      behind her head
    const pan = seatGeo('stool', { q: far ? 0.3 : 0.7, seed: 21 });
    pan.frame.dispose();
    chitin.push(pan.pad.scale(1, 1, 0.7).translate(0, -0.48, -0.005).rotateY(Math.PI).translate(0, SEAT_Y, SEAT_Z));
    bone.push(tubeGrid([sf(0, -0.8, 0.06), sf(0, -0.4, 0.06), sf(0, -0.1, -0.02)], (t, a) => (0.11 + 0.08 * Math.pow(Math.abs(2 * t - 1), 3) * (1 - 0.6 * t)) * (1 + (far ? 0 : 0.12 * Math.cos(a * 6))), { nseg: far ? 3 : 7, radial: far ? 5 : 12, minRadial: 5, q: 1 }));
    const stalk = [sf(0, -0.85, 0.3), sf(0.02, -0.42, 0.5), sf(0, 0.05, 0.54), sf(-0.01, 0.34, 0.5), sf(0, 0.44, 0.45)];
    bone.push(tubeGrid(stalk, (t, a) => (0.08 - 0.025 * t) * (1 + (far ? 0 : 0.22 * Math.pow(Math.abs(Math.sin(t * Math.PI * 6)), 3) + 0.1 * Math.cos(a * 3))), { nseg: far ? 5 : 24, radial: far ? 4 : 7, minRadial: 4, q: 1, cap: true }));
    for (const [y, w, z, h] of far ? [[0.45, 0.2, 0.42, 0.075]] : [[0.375, 0.17, 0.41, 0.03], [0.445, 0.21, 0.43, 0.034], [0.515, 0.19, 0.45, 0.03]])
      bone.push(ribBand([sf(-w, y + 0.03, z - 0.04), sf(-w * 0.55, y + 0.005, z - 0.01), sf(0, y, z + 0.005), sf(w * 0.55, y + 0.005, z - 0.01), sf(w, y + 0.03, z - 0.04)], h, { q: far ? 0.4 : 0.6, segs: 22, radial: 6, tip: 0.8, head: 1, up: [0, 1, 0], twist: 0, keelSide: 1 }));
    // the two palm rests: one rib, let through the bracket under her and up outside her skirts, each end turned in to a broad knuckle
    // under her hand
    const top = REST.y - 0.035, half = (x) => [sf(x * 0.32, top - 0.008, REST.z - 0.04), sf(x * 0.43, top - 0.015, REST.z - 0.04), sf(x * 0.54, top - 0.1, REST.z - 0.02), sf(x * 0.57, 0.0, REST.z), sf(x * 0.5, -0.36, -0.14), sf(x * 0.26, -0.6, -0.1)];
    bone.push(ribBand([...half(-1), sf(0, -0.68, -0.08), ...half(1).reverse()], 0.045, { q: far ? 0.4 : 0.6, segs: 16, maxSegs: 34, radial: 6, tip: 1, head: 1, up: [0, 0, 1], twist: 0 }));
    for (const x of [-1, 1]) bone.push(boneKnot(sf(x * (REST.x + 0.02), REST.y - 0.037, REST.z - 0.043), 0.075, { q: far ? 0.3 : 0.6, seed: 50 + x, sx: 0.85, sy: 0.56, sz: 0.88 }));
    if (!far) {
      // the plate her feet stand on, whatever her height: a tilted scale of chitin ribbed with bone, on two struts of the bracket
      const ft = (x, d, y = 0) => sf(x, FOOT.y - 0.012 + y - d * 0.2, FOOT.z + d);
      chitin.push(sweep([ft(0, 0.15, -0.035), ft(0, 0, -0.035), ft(0, -0.17, -0.035)], (t) => 0.27 * (1 - 0.25 * Math.pow(Math.abs(2 * t - 1), 3)), { nseg: 6, radial: 10, cap: true, q: 1, up: [1, 0, 0], profile: (a) => [Math.cos(a), 0.09 * Math.sin(a)] }));
      for (let k = 0; k < 5; k++) { const d = 0.12 - k * 0.068, w = 0.25 - 0.012 * Math.abs(k - 2) ** 2; bone.push(ribBand([ft(-w, d, -0.012), ft(-w * 0.4, d + 0.01, -0.006), ft(w * 0.4, d + 0.01, -0.006), ft(w, d, -0.012)], 0.02, { q: 0.5, segs: 14, radial: 6, tip: 0.8, head: 1.1, k: 0.6, keel: 0, up: [0, 0, 1], twist: 0 })); }
      for (const sx of [-1, 1]) bone.push(ribBand([[sx * 0.1, 0.32, 2.3], [sx * 0.3, 0.52, 2.28], [sx * 0.2, 0.78, SEAT_Z - FOOT.z]], 0.045, { q: 0.45, segs: 16, radial: 6, tip: 0.8, up: [1, 0, 0] }));
    }
    // ---- the crown: a vertebral collar at each vessel's root and along it, and where it grows into the deck above
    VESSELS.forEach((v, i) => {
      const r = vesselR(v, 0.45), end = v[0][v[0].length - 1];
      for (const t of far ? [0.2] : i < 2 ? [0.17, 0.42, 0.72] : [0.24, 0.62]) bone.push(collarAt(v[0], t, r(t, 0) * 1.03, { q: far ? 0.4 : 0.45, spines: 0, w: 0.14 }));
      bone.push(rootFlare([end[0], DECK_UP + 0.02, end[2]], [0, -1, 0], v[2] * 1.02, { q: far ? 0.4 : 0.65, h: 0.55, spread: 1.75, seg: 18 }));
      if (!far) for (let k = 0; k < 2; k++) { const a = k * 2.6 + i, c = Math.cos(a), d = Math.sin(a), R = v[2]; bone.push(ribBand([[end[0] + c * R * 0.95, DECK_UP - 0.6, end[2] + d * R * 0.95], [end[0] + c * R * 1.35, DECK_UP - 0.2, end[2] + d * R * 1.35], [end[0] + c * R * 2.1, DECK_UP - 0.02, end[2] + d * R * 2.1]], 0.07, { q: 0.5, segs: 9, radial: 5, tip: 0.3, up: [-d, 0, c] })); }
    });
    // ---- the root below: its collars, and the stays that hold the whole weight of it: from the last band up and out to the four
    //      corners of the landing's deck, rooted in its underside
    for (const t of far ? [0.35] : [0.3, 0.56]) bone.push(collarAt(ROOT, t, 0.6 * Math.pow(1 - t, 0.7) + 0.09, { q: far ? 0.4 : 0.6, spines: 0, w: 0.14 }));
    for (let k = 0; k < (far ? 4 : 8); k++) {
      const a = Math.PI / 4 + (far ? k : k >> 1) * Math.PI / 2, side = far ? 0 : k % 2 ? 1 : -1, az = a + side * 0.22, R = 4.75 + 0.15 * side, w = far ? 0.075 : k % 2 ? 0.06 : 0.09, b = BANDS[k % 2 && !far ? 4 : 5];
      const p = on(az, bandY(b, az), 0.02), e = [Math.sin(a + side * 0.07) * R, DECK, Math.cos(a + side * 0.07) * R], m = [p[0] * 0.55 + e[0] * 0.45, p[1] + (e[1] - p[1]) * 0.33, p[2] * 0.55 + e[2] * 0.45], m2 = [e[0] * 0.93 + p[0] * 0.07, e[1] - 0.75, e[2] * 0.93 + p[2] * 0.07];
      if (far) chitin.push(sweep([p, m, m2, e], w, { radial: 3, nseg: 5, q: 1 }));
      else sinew.push(sweep([p, m, m2, e], w, { nseg: 10, q: 1, twist: 0.9, profile: STRANDS }));
      if (!far) bone.push(boneKnot(p, 0.14, { q: 0.3, seed: 30 + k }));
      bone.push(rootFlare(e, [0, -1, 0], w * 1.25, { q: far ? 0.35 : 0.6, h: 0.42, spread: 2.6, seg: 10 }));
    }
    // ---- the console on the landing: on the block of the anchor cell itself, two horns to brace against and the air cock's
    //      wheel; the main's branch comes to it from the sulcus, over the gap and over the heads of whoever looks in
    if (variant === 'landing') {
      const at = (x, y, z) => [POST[0] + x, POST[1] + y, POST[2] + z], top = at(0, 0.98, -0.06), path = [on(-0.95, SULCUS - 0.1, -0.02), COCK, [-1.0, 4.5, 3.0], [0.0, 4.75, 4.6], at(-0.02, 1.9, -0.42), at(0, 1.0, -0.2)];
      // (the block of the anchor is the machine's own: a trunk of ribs out of the deck, four roots at its corners, a collar of bone
      // round its table)
      const sq = (a) => 1 / Math.pow(Math.pow(Math.abs(Math.cos(a)), 5) + Math.pow(Math.abs(Math.sin(a)), 5), 0.2);
      chitin.push(tubeGrid([at(0, 0, 0), at(0, 0.5, 0), at(0, 0.985, 0)], (t, a) => sq(a) * (0.5 + 0.022 * Math.cos(t * 34) + 0.03 * Math.pow(t, 6)) * (1 + (far ? 0 : 0.012 * Math.cos(a * 16))), { nseg: far ? 2 : 11, radial: far ? 8 : 20, minRadial: 8, q: 1, cap: true, up: [1, 0, 0], aW: () => 0 }));
      const c = []; for (let k = 0; k < 24; k++) { const a = k / 24 * TAU, r = 0.52 * sq(a); c.push(at(Math.cos(a) * r, 0.955 + 0.02 * Math.cos(k * 2.1), Math.sin(a) * r)); }
      bone.push(sweep(c.concat([c[0]]), (t) => 0.05 * (1 + (far ? 0 : 0.22 * Math.cos(t * TAU * 12))), { closed: true, nseg: far ? 8 : 36, radial: far ? 3 : 5, q: 1 }));
      if (!far) {
        for (let k = 0; k < 4; k++) { const x = k & 1 ? 1 : -1, z = k & 2 ? 1 : -1, l = 0.16 + 0.06 * ((k * 7) % 3); bone.push(ribBand([at(x * 0.47, 0.95, z * 0.47), at(x * 0.5, 0.55, z * 0.5), at(x * 0.52, 0.14, z * 0.52), at(x * (0.52 + l), 0.015, z * (0.55 + l * 0.7))], 0.075, { q: 0.6, segs: 12, radial: 6, tip: 0.35, head: 1.1, up: [z, 0, -x], keelSide: 1 })); }
        const RB = 42, ts = [0]; for (let k = 1; k <= RB; k++) ts.push((k - 0.25) / RB, k / RB);
        sinew.push(sweep(path, (t) => 0.056 + 0.02 * ((t * RB + 1e-4) % 1) + 0.05 * Math.exp(-(1 - t) * 40) + 0.03 * Math.exp(-t * 40), { ts: ts.filter((t) => t <= 1), radial: 6, q: 1 }));
        for (const t of [0.15, 0.38, 0.6, 0.82]) bone.push(collarAt(path, t, 0.075, { q: 0.4, spines: 0, w: 0.07 }));
        bone.push(boneKnot(COCK, 0.11, { q: 0.5, seed: 12 }));
        for (const sx of [-1, 1]) bone.push(ribBand([at(sx * 0.4, 0.95, 0.36), at(sx * 0.47, 1.06, 0.4), at(sx * 0.43, 1.24, 0.4), at(sx * 0.3, 1.35, 0.33)], 0.06, { q: 0.6, segs: 8, radial: 6, tip: 0.3, up: [0, 0, 1], keelSide: sx }));
        bone.push(latheX([[0.12, -0.03], [0.1, 0.035], [0.07, 0.05], [0.055, 0.0]], { seg: 7, q: 1 }).translate(CELL[0], CELL[1], CELL[2]));      // (the cell's socket)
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
    // what reads her: a band at each wrist, a cable from each to the end of the bar behind her
    v.cuffs = D._inst(S.g.inmost_cuff, S.m.chitin, dev.u, 2, v.att);
    v.leads = D._flex(2, 10, 5, S.m.sinew, dev.u, v.att);
    v.bead = D._inst(S.g.inmost_bead, S.m.glow, v.beadDv = { uColor: v.artDv.uColor, uI: 0.01 }, NB, near);
    v.hack = D._inst(S.g.inmost_hackle, S.m.chitin, dev.u, NH, near);
    for (let i = 0; i < NH; i++) v.hack.instanceMatrix.array[i * 16 + 15] = 1;
    v.lc = LAMP_C.clone(); v.hue = new THREE.Color('#6dff9a');
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.sc = new THREE.Vector3(1, 1, 1);
    // the light cell of the conduit, in its socket on the console
    v.cell = D._mesh(S.g.inmost_bead, S.m.glow, v.cellDv = { uColor: v.artDv.uColor, uI: 0.01 }, near);
    v.cell.scale.set(0.05, 0.1, 0.05); v.cell.visible = false;
    // the froth of a bled main
    v.froth = D._points(NP, { uColor: rawCol(1, 0.56, 0.16), uI: 0.01, uSize: 0.1 }, near, dev.seed);
    v.fUp = new Float32Array(NP);
    for (let i = 0; i < NP; i++) v.fUp[i] = v.froth.userData.meta[i * 4 + 3];
    // eased values, all fractions: ph the time into this beat (s), T its length, jit this beat's raggedness, go how much it beats
    v.s = { ph: 0.01, T: 0.97, jit: 0.01, go: 0.99, fl: 0.6, amp: 0.01, lit: 0.31, bl: 0.01, seed: 0.37, kick: 0.01, win: 0.5, up: -0.5, pulse: 0.01, tp: 0.25, run: 0.99, bp: 0.01, slow: 1, off: 0, cu: 0.01, gone: 0.99 };
    v.w0 = new Float32Array([IDLE[0].x, IDLE[0].y, IDLE[0].z, IDLE[1].x, IDLE[1].y, IDLE[1].z]);
    v.beats = 0; v.heard = 0;                                                                                   // (beats struck here, and heard: the sound goes by the same clock)
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, live = st.on !== false ? Math.max(0, Math.min(1, dev.pw * 5)) : 0, stop = Math.max(Math.max(0, Math.min(1, st.stop)), 1 - live, st.jam === true ? 1 : 0), ho = Math.max(0, Math.min(1, st.ho)), her = f.occ[0] ? 1 : 0;
    // 1. the clock of it: her pulse; on its own it idles at 40, stopped it lies still and quivers now and then
    let bpm = typeof st.bpm === 'number' && st.bpm > 20 && st.bpm < 200 ? st.bpm : 40;
    const fear = Math.max(0, Math.min(1, (bpm - 78) / 60));
    s.tp += (Math.max(0, Math.min(1, st.tp)) - s.tp) * (1 - Math.exp(-dt * 0.8));                                                 // (the hive's temper: a second or two behind it)
    s.run += (live - s.run) * (1 - Math.exp(-dt * 1.5));
    s.go += ((stop > 0.5 ? 0.1 : 1) - s.go) * (1 - Math.exp(-dt * (stop > 0.5 ? 1.1 : 0.22)));             // (it stops within three seconds; it takes six beats to come back)
    s.fl += (Math.max(0, Math.min(1, st.fl)) - s.fl) * (1 - Math.exp(-dt * 0.7));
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
    // (one shader sine gives both: minus the ventricles' squeeze where aT is 0, minus the atria's where it is 1, and between them, in
    // the groove, it stays below zero: the flesh never swells over the arteries that lie there)
    const dv = v.fleshDv, sv = Math.asin(vp), sa = Math.asin(ap);
    dv.uPh = -sv; dv.uK = Math.PI - sv - sa; dv.uAmp = s.amp;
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
    A.uFront = -0.6 + s.ph * 14;                                                                                // (from the stroke on)
    A.uAmp = 0.32 * s.go;
    s.win += ((0.35 + 0.65 * her * (1 - 0.5 * ho)) * (0.4 + 0.6 * s.go) - s.win) * (1 - Math.exp(-dt * 0.9));
    if (!f.full) return;
    s.slow = slow; s.off = stop > 0.5 || ho > 0.5 || !her ? 1 : 0;
    beads(dev, v);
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
    // 4. froth at the crown's joints while the main is open
    s.bl += ((st.bleed >= 2 ? 0.45 : st.bleed >= 1 ? 1 : 0) - s.bl) * (1 - Math.exp(-dt * 0.8));
    froth(dev, v, f);
    // (the light cell: it comes up out of its socket once it is full; taken, it is lifted off and its light goes with it)
    const full = st.cell >= 1 && dev.kv === HUNG;
    if (full) { s.gone = 0.01; s.cu += (1 - s.cu) * (1 - Math.exp(-dt * 0.9)); } else if (s.gone < 0.99) { s.gone += dt * 0.9; if (s.gone >= 0.99) { s.gone = 0.99; s.cu = 0.01; } }
    v.cellDv.uI += glowStep(0.3 * (full ? s.cu : 1 - s.gone) * s.cu * s.run * dev.glowK - v.cellDv.uI);
    v.cell.visible = full || s.gone < 0.98;
    if (v.cell.visible) { const o = v.cell.position; o.x = CELL[0]; o.y = CELL[1] - 0.13 + 0.22 * s.cu + (full ? 0 : 0.35 * s.gone); o.z = CELL[2]; }
    // 5. she lies before it: a band at each wrist, its cable to the bar on the wall; nobody there: the bands lie on the two rests
    const m = D._model(f.occ[0]), T = v.leads;
    v.cuffs.visible = !!m;
    if (m) {
      const pts = D._cuffPoints(m, v);
      for (let i = 0; i < 2; i++) {
        const c = pts[i], k = D._toLocal(dev, c.pos, v.b).x < 0 ? 0 : 1;
        v.sc.x = c.r; v.sc.y = 0.06; v.sc.z = c.r;
        v.cuffs.setMatrixAt(i, D._m.compose(c.pos, c.quat, v.sc));
        T.set(i, c.pos, D._toWorld(dev, v.a.copy(CAP[k])), 0.1, 0.011);
        v.w0[k * 3] = v.b.x; v.w0[k * 3 + 1] = v.b.y; v.w0[k * 3 + 2] = v.b.z;
      }
      v.cuffs.instanceMatrix.needsUpdate = true;
      D._raise(m, dev.pwK > 0.5 ? 0.6 : 0.42);                                                              // (constants: a computed one is boxed every frame)
    } else for (let i = 0; i < 2; i++) T.set(i, D._toWorld(dev, v.b.copy(IDLE[i])), D._toWorld(dev, v.a.copy(CAP[i])), 0.12, 0.011);
  },

  // the beat, for whatever is drawn with her (0..1: the squeeze of this moment)
  sig(D, dev, out) { out.beat = dev.vis ? dev.vis.s.pulse : 0; },
  // the light before the portal: warm, on her; low when nobody is there, lower when it has stopped
  lamp(D, dev, o) {
    const v = dev.vis, p = v.lp || (v.lp = new THREE.Vector3());
    D._toWorld(dev, p.copy(LAMP));
    o.x = p.x; o.y = p.y; o.z = p.z; o.col = v.lc; o.want = 1.15 * v.s.win * dev.pwK;
  },
  // she rises and settles a finger's breadth with the beat: the bracket is grown into the muscle
  slotFrame(D, dev, s, out) {
    const p = out.p; p.x = 0; p.y = SEAT_Y + (dev.vis ? 0.01 * dev.vis.s.pulse * (0.4 + 0.6 * dev.vis.s.fl) : 0); p.z = SEAT_Z; D._toWorld(dev, p); out.yaw = dev.yaw + Math.PI;
  },
  onFx(D, dev, v, m) {
    if (!v || m.kind !== 'hollow_heart') return;
    if (m.what === 'restart') v.s.go = 0.2;
  },
};

// her pulse on its way into the machine: before each stroke a bead of light runs from either wrist to the bar, and from there one up
// every chorda to the cusps; as they arrive the muscle strikes. At a frightened pace every second beat alone is shown (the light
// rule); none with nobody there, in a handover, or stopped.
function beads(dev, v) {
  const s = v.s, a = v.bead.instanceMatrix.array, slow = s.slow, T = slow ? s.T : 2 * s.T, on = s.off ? 0 : 1;
  s.bp = slow || v.beats % 2 === 0 ? s.ph : s.ph + s.T;                                                       // (the time into this showing)
  v.beadDv.uI += glowStep(0.8 * on * dev.glowK - v.beadDv.uI);
  v.bead.visible = v.beadDv.uI > 0.02;
  if (!v.bead.visible) return;
  const t = s.bp - T + 0.5, u1 = t / 0.2, u2 = (t - 0.22) / 0.28;
  for (let i = 0; i < NB; i++) {
    const w = i < 2 ? u1 : u2, k = i * 16; let r = 0;
    if (w > 0 && w < 1) {
      let ax, ay, az, bx, by, bz, sag = 0;
      if (i < 2) { const c = CAP[i]; ax = v.w0[i * 3]; ay = v.w0[i * 3 + 1]; az = v.w0[i * 3 + 2]; bx = c.x; by = c.y; bz = c.z; sag = 0.4 * w * (1 - w); }
      else { const j = (i - 2) * 6; ax = CH[j]; ay = CH[j + 1]; az = CH[j + 2]; bx = CH[j + 3]; by = CH[j + 4]; bz = CH[j + 5]; }
      r = 0.03 * Math.min(1, w * 6, (1 - w) * 6);
      a[k + 12] = ax + (bx - ax) * w; a[k + 13] = ay + (by - ay) * w - sag; a[k + 14] = az + (bz - az) * w;
    }
    a[k] = r; a[k + 5] = r; a[k + 10] = r; a[k + 15] = 1;
  }
  v.bead.instanceMatrix.needsUpdate = true;
}
// beads of sap at the crown's joints while the main is open, thinning after: they cling to a vessel and run down it, then let go and
// rise; every fifth one wells up round the foot of the branch on the console, under the open cock, and creeps out over its table
const J4 = new Float32Array(VESSELS.flatMap((v, i) => [...JOINTS[i], JR[i]])), SP = new Float32Array(SPOUT);
function froth(dev, v, f) {
  const s = v.s, dt = f.dt;
  v.froth.visible = s.bl > 0.03;
  if (v.froth.visible) {
    const P = v.froth.geometry.attributes.position, a = P.array, M = v.froth.userData.meta;
    for (let i = 0; i < NP; i++) {
      let u = v.fUp[i] + dt * (0.25 + 0.2 * M[i * 4 + 1]);
      if (u >= 1) u -= 1;
      v.fUp[i] = u;
      const w = M[i * 4], on = i < NP * s.bl;
      if (!on) { a[i * 3 + 1] = -60; continue; }
      if (i % 5 === 4 && dev.kv === HUNG) { const r = 0.1 + 0.26 * u; a[i * 3] = SP[0] + Math.sin(w) * r; a[i * 3 + 1] = SP[1] + 0.03 + 0.12 * (1 - u) * (1 - u); a[i * 3 + 2] = SP[2] + Math.cos(w) * r; continue; }
      const q = (i & 3) * 4, fall = u < 0.6 ? u / 0.6 : 1, rise = u < 0.6 ? 0 : (u - 0.6) / 0.4, r = J4[q + 3] * (1.0 + 0.16 * fall) + 0.22 * rise;
      a[i * 3] = J4[q] + Math.sin(w + 0.3 * fall) * r; a[i * 3 + 1] = J4[q + 1] + 0.3 - 0.62 * fall * fall + 0.5 * rise * rise; a[i * 3 + 2] = J4[q + 2] + Math.cos(w + 0.3 * fall) * r;
    }
    P.needsUpdate = true;
  }
  v.froth.userData.dv.uI += glowStep(0.5 * s.bl * dev.glowK - v.froth.userData.dv.uI);
}
// flat plates from their corners (each a polygon, fanned from its first), every one turned toward the point `to`
function facets(polys, to) {
  const pos = [], nor = [], uv = [], idx = [];
  for (const P of polys) {
    const a = P[0], b = P[1], c = P[2], u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1;
    const s = n[0] * (to[0] - a[0]) + n[1] * (to[1] - a[1]) + n[2] * (to[2] - a[2]) < 0 ? -1 : 1, k = pos.length / 3;
    for (const p of P) { pos.push(...p); nor.push(n[0] / l * s, n[1] / l * s, n[2] / l * s); uv.push(p[0] + p[2], p[1]); }
    for (let i = 1; i + 1 < P.length; i++) { if (s > 0) idx.push(k, k + i, k + i + 1); else idx.push(k, k + i + 1, k + i); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(nor), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2)); g.setIndex(idx);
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

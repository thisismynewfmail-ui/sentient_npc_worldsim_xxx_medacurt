// kind_ganglion.js - the Ganglion: one organism that has grown into the corner of a landing. Two roots of nerve come up out of
// the floor on either side of a narrow seat and swell, over it, into a knot nearly two metres through: a translucent sac wound
// about by its own cord, half sunk in the wall behind it, light racing in the filaments inside. A spine stands up the wall
// under it, and three pairs of ribs leave the spine and close round the knot as fingers round a lamp. It hangs from the roof
// by a flared stalk; crown cables hang from it. A woman sits in the hollow under its brow, clothed, upright, a palm on each of
// two plates; ten threads of glass rest on her scalp and hold nothing.
//
// WHAT EACH PART SHOWS: the light racing in the knot - the deck's nerve (st.nv: how strong, how fast) and how true she
// carries it (st.fid: it falters as the strain blurs her); its colour - what she feels (st.fe); the plates and the cords
// under them - what goes through her now; the bright cord round the outside - the junction is shunted and the orders go
// round her (st.sh); a front of light running through root, knot, plates and trunks while she turns her head - an order that
// passes through her (st.sig counts them); the cap and the rod on the crown - the grounding (st.gnd 1: the cap swung off the
// black glass of the core, 2: the rod down on it); broken, the sac sinks, two scutes and two trunks hang loose; the tendrils - how lively the knot is allowed to be (st.damp).
import * as THREE from 'three';
import { c01, rawCol, hexCol, seeded, mergeX, withAttr, sweep, latheX, sac, filaments, pathArc, rootFlare, boneKnot, longBone, ribBand,
  spineColumn, conduit, plateX, seatGeo } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { PLATE, HANDS } from './pose_ganglion.js';

// ---- the plan of the body, in metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
// (THE PLACE, by the generator: the back wall stands at z 0.5, the roof at y 3; one side wall at x 0.5 or -0.5, whichever, the
// other side open, and in one hall the back is open too. So all that tells anything lies in front of z 0.5 and is there on both
// sides or within half a metre of the middle, and what must end in rock ends in the roof over the anchor cell, |x| < 0.5: that
// is there in every place; the rest of the knot is in the rock)
const SEAT_Y = 0.64, SEAT_Z = -0.13;        // over the anchor's own stool block (0.625 high, 0.31 deep: her calves clear it); the server's body_at says the same
const PX = PLATE.x + 0.02, PY = SEAT_Y + PLATE.y - PLATE.under, PZ = SEAT_Z + PLATE.z - 0.05;                // the plates' faces, under her palms
const KC = [0, 2.38, 0.13], KR = [0.9, 0.6, 0.66];                                                   // the knot
// its shape: a brow that leans out over her, a hollow under it for her head, a lobe coming down on either side
const LOBES = [[1.2, -Math.PI / 2, 0.24, 0.6], [2.95, -Math.PI / 2, -0.6, 0.8], [2.25, 0.1, 0.26, 0.4], [2.3, 3.0, 0.22, 0.4], [1.3, -0.5, 0.08, 0.4], [1.45, -2.55, 0.1, 0.4],
  // (the folds: it is a clenched thing, not a lamp)
  [0.95, -0.95, 0.13, 0.26], [1.5, -1.15, 0.1, 0.24], [1.0, -2.2, 0.12, 0.27], [1.62, -2.0, 0.11, 0.22], [1.28, -1.55, -0.1, 0.17], [1.72, -0.55, 0.12, 0.25], [1.2, -2.95, 0.12, 0.27], [0.8, 0.1, 0.12, 0.3]];
// a point of the knot's skin (polar angle from the top, azimuth: -PI/2 is her side), k times as far from its middle
function skin(pol, az, k = 1) {
  let m = 1;
  for (const L of LOBES) {
    const cd = Math.cos(pol) * Math.cos(L[0]) + Math.sin(pol) * Math.sin(L[0]) * Math.cos(az - L[1]);
    m += L[2] * Math.exp(-((Math.acos(Math.max(-1, Math.min(1, cd))) / L[3]) ** 2));
  }
  m *= k;
  return [KC[0] + KR[0] * Math.sin(pol) * Math.cos(az) * m, KC[1] + KR[1] * Math.cos(pol) * m, KC[2] + KR[2] * Math.sin(pol) * Math.sin(az) * m];
}
// the two roots, the stalk into the roof, the spine up the wall
const ROOT = [1, -1].map((s) => [[s * 0.41, -0.02, 0.4], [s * 0.4, 0.4, 0.41], [s * 0.35, 0.95, 0.38], [s * 0.42, 1.45, 0.37], [s * 0.47, 2.06, 0.25]]);
const STALK = [[0, 2.72, 0.1], [0.01, 2.86, 0.12], [0, 3.0, 0.1]];
const SPINE = [[0, 0.1, 0.42], [0, 0.7, 0.45], [0, 1.3, 0.43], [0, 1.85, 0.46], [0, 2.3, 0.6]];
// the ribs: [height on the spine, where its bend and its tip lie on the knot's skin (polar, azimuth), its half-width]
const RIBS = [[1.42, 2.35, 2.12, 0.72, 0.052], [1.68, 1.95, 1.72, 0.98, 0.06], [1.94, 1.4, 1.22, 0.86, 0.052]];
// the crown: the socket the cap closes, turned up and forward, and the rod in its cradle beside it
const CROWN = skin(1.06, -Math.PI / 2, 1.0), CROWN_N = new THREE.Vector3(0, 0.5, -0.866).normalize();
const HINGE = [CROWN[0] - 0.13, CROWN[1] + 0.04, CROWN[2] - 0.02];
const ROD_AT = HANDS.restart, ROD_LEN = 0.5;
// the hoses from the roots to the plates, past the sides of the seat
const HOSE = [1, -1].map((s) => [[s * 0.36, 0.74, 0.39], [s * 0.425, 0.61, 0.29], [s * 0.45, 0.6, 0.12], [s * 0.45, 0.66, -0.06], [s * 0.444, 0.77, -0.24], [s * 0.415, 0.86, -0.36], [s * PX, PY - 0.055, PZ]]);
// the tail of the spine that carries her: out of the floor behind her, under her skirt's hem, up under the seat
const TAIL = [[0, 0.02, 0.4], [0, 0.1, 0.24], [0, 0.22, 0.06], [0, 0.4, -0.06], [0, SEAT_Y - 0.09, -0.11]];
// the scutes over the knot: [azimuth, where each starts and where its thorn lifts off (polar), half-width]
const SCUTES = [[0.02, 0.3, 1.5, 0.15], [-0.6, 0.26, 1.72, 0.17], [-1.1, 0.24, 1.42, 0.1], [-2.02, 0.24, 1.55, 0.12], [-2.52, 0.27, 1.78, 0.17], [-3.16, 0.3, 1.42, 0.14]];
// where the way round leaves the knot's own path: the junction a Wright closes
const JOINT = HANDS.rejoin;
// the way round the knot: out of each root under it, over its flank and its brow, into the stalk
const ROUND = [1, -1].map((s) => [[s * 0.36, 1.2, 0.34], ...(s > 0 ? [[2.42, 0.1, 1.06], [2.0, -0.6, 1.06], [1.45, -0.98, 1.06]] : [[2.42, 0.1, 1.06], [2.12, -0.62, 1.07], [1.78, -1.16, 1.1], [1.38, -1.12, 1.06]])
  .concat([[0.9, -1.12, 1.06], [0.45, -1.2, 1.06]]).map(([p, a, k]) => skin(p, s > 0 ? a : Math.PI - a, k)), [s * 0.05, 2.9, 0.06]]);

// the trunks by which the orders leave: out of the knot's crown and flanks, slung through the air and in over its shoulders,
// into the roof
const OUT_AT = 2.4;
const TRUNK = [
  [skin(1.62, -0.86, 0.93), skin(1.6, -0.84, 1.12), [0.76, 2.27, -0.62], [0.87, 2.44, -0.61], [0.85, 2.66, -0.54], [0.72, 2.86, -0.45], [0.46, 2.99, -0.38]],
  [skin(1.5, -2.42, 0.93), skin(1.5, -2.42, 1.13), [-0.85, 2.38, -0.52], [-0.94, 2.56, -0.49], [-0.88, 2.75, -0.41], [-0.7, 2.9, -0.34], [-0.45, 2.99, -0.3]],
  [skin(1.3, -0.3, 0.93), skin(1.3, -0.28, 1.12), [1.1, 2.44, -0.02], [1.12, 2.6, 0.06], [1.0, 2.78, 0.14], [0.76, 2.92, 0.2], [0.45, 2.99, 0.22]],
  [skin(1.75, -2.9, 0.93), skin(1.75, -2.88, 1.12), [-1.13, 2.24, 0.0], [-1.17, 2.46, 0.06], [-1.06, 2.72, 0.13], [-0.78, 2.91, 0.18], [-0.45, 2.99, 0.2]]];
// what a broken knot lets hang: two scutes askew, two trunks torn out of the roof (pieces 4..7 of the SKIN matrices)
const LOOSE_SC = [1, 4], LOOSE_TR = [0, 3], LOOSE0 = 4;

// a hose of the body's own: soft segments between rings, widening where it grows into what it meets
const ringed = (path, r, radial, nseg) => sweep(path, (t) => r * (1 + 0.16 * Math.cos(t * nseg * Math.PI) + 0.7 * Math.pow(1 - t, 12) + 0.5 * Math.pow(t, 14)), { radial, nseg, q: 1 });
// (one ribbon of filaments()'s two: half the triangles, so twice the points along it)
// a trunk's or a hose's hide: black, uneven, swelling between grips; its rings of cartilage sit in the pinches
const hide = (path, r, radial, nseg, seed, aK) => sweep(path, (t) => r * (1 + 0.15 * Math.sin(t * 19 + seed * 2.1) + 0.1 * Math.sin(t * 7.3 + seed) + 0.8 * Math.pow(1 - t, 10) + 0.5 * Math.pow(t, 12)), { radial, nseg, q: 1, twist: 0.6, aK });
function rings(path, r, ts, aK) {
  const cv = new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(p[0], p[1], p[2]))), list = [];
  for (const t of ts) list.push(place(latheX([[r * 0.95, -0.02], [r * 1.42, 0.002], [r * 0.95, 0.022]], { seg: 6 }), cv.getPoint(t).toArray(), cv.getTangent(t)));
  const g = mergeX(list);
  if (aK !== undefined) (g.attributes.aK || g.setAttribute('aK', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count), 1)).attributes.aK).array.fill(aK);
  return g;
}
const single = (g) => { g.setIndex(new THREE.BufferAttribute(g.index.array.slice(0, g.index.count / 2), 1)); return g; };
const metres = (g, L) => { const a = g.attributes.aT.array; for (let i = 0; i < a.length; i++) a[i] *= L; return g; };
const span = (p) => { let l = 0; for (let i = 1; i < p.length; i++) l += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1], p[i][2] - p[i - 1][2]); return l; };
// a part made standing on +y at the origin, set on a place looking along n
const place = (g, at, n) => g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), n)).translate(at[0], at[1], at[2]);

// the filaments inside: most run up through the knot from the roots to the stalk, wandering; the rest turn about the core
function tangle(q) {
  const r = seeded(4117), list = [], n = q < 0.7 ? 11 : 17, m = q < 0.7 ? 3 : 7;
  for (let i = 0; i < n; i++) {
    const a = i / n * TAU + r() * 0.5, tw = (r() - 0.5) * 3.2, s = i % 2 ? 1 : -1, pts = [[s * 0.4 + (r() - 0.5) * 0.12, 1.94 + 0.06 * r(), 0.22 + 0.1 * (r() - 0.5)]];
    const w = 0.35 + 0.55 * Math.sqrt(r()), k = q < 0.7 ? 5 : 8;
    for (let j = 1; j < k; j++) { const f = j / k; pts.push(skin(2.3 * (1 - f) + 0.25, a + tw * f + 0.4 * Math.sin(f * 9 + i), w * (0.75 + 0.3 * r()))); }
    pts.push([(r() - 0.5) * 0.1, 2.88, 0.1]);
    for (const p of pts) if (p[1] < 2.12 && Math.abs(p[0]) < 0.46) p[1] = 2.12 + 0.03 * r();            // (nothing of it hangs through the hollow over her head)
    list.push(metres(single(filaments([pts], { w: 0.009 + 0.011 * r(), q: q < 0.7 ? 0.5 : 0.85 })), span(pts)));
  }
  // (and out by the trunks: a line of light along the open side of each, its beads going the way the orders go)
  for (const p of TRUNK) {
    const g = metres(sweep(p.map((v, i) => [v[0], v[1] - (i && i < 6 ? 0.03 : 0), v[2] - (i ? 0.026 : 0)]), 0.015, { radial: 3, nseg: q < 0.7 ? 7 : 14 }), span(p)), t = g.attributes.aT.array;
    for (let i = 0; i < t.length; i++) t[i] += OUT_AT;                                                  // (an order's front leaves by them after it has crossed the knot and her)
    list.push(g);
  }
  for (let i = 0; i < m; i++) {                                     // (the core: rings of light about the middle, each on its own axis)
    const R = 0.1 + 0.022 * i, ax = new THREE.Euler(r() * TAU, r() * TAU, 0), pts = pathArc([0, 0, 0], R, 0, TAU * 0.92, 14).map((p) => { const v = new THREE.Vector3(...p).applyEuler(ax); return [v.x + KC[0], v.y + KC[1] + 0.05, v.z + KC[2] - 0.12]; });
    list.push(metres(single(filaments([pts], { w: 0.016, q: q < 0.7 ? 0.8 : 1.3 })), span(pts)));
  }
  return mergeX(list);
}
// the crown cables hanging from the knot: a swelling root, a long uneven cord, a ferrule at its end; none hangs over her seat
const CABLES = [[-0.98, 0.42], [-0.62, 0.62], [-0.2, 1.0], [0.35, 0.84], [-2.18, 0.5], [-2.6, 0.7], [-3.02, 1.1], [2.75, 0.8]];
function cables() {
  const r = seeded(77), list = [];
  CABLES.forEach(([az, len], i) => {
    const a = skin(2.02 + 0.16 * r(), az, 0.95), d = [Math.cos(az) * 0.1, Math.sin(az) * 0.08], sw = (r() - 0.5) * 0.16;
    const y1 = a[1] - len, p = [a, [a[0] + d[0] * 0.8, a[1] - (a[1] - y1) * 0.25, a[2] + d[1]], [a[0] + d[0] * 1.5 + sw, a[1] - (a[1] - y1) * 0.62, a[2] + d[1] * 1.6 - sw * 0.6], [a[0] + d[0] * 1.1 - sw, y1, a[2] + d[1] * 1.4 + sw]];
    list.push(withAttr(sweep(p, (t) => 0.034 * Math.pow(1 - t, 3) + 0.013 + 0.004 * Math.sin(t * 40) + 0.016 * Math.exp(-(((t - 0.965) / 0.022) ** 2)), { radial: 4, nseg: 8, cap: true, aW: (t) => t * t, aK: i * 1.7 }), 'aR', 0));
  });
  return mergeX(list);
}
// the core: a cut body of black glass sitting in the socket, broad under it, its root deep in the tangle; every face flat
const CORE = [[0, 0.016], [0.048, 0.008], [0.086, -0.03], [0.125, -0.1], [0.104, -0.19], [0.05, -0.27], [0, -0.31]];
function core() {
  const g = latheX(CORE, { seg: 7 }).toNonIndexed(), n = g.attributes.position.count, ix = new Uint16Array(n);
  g.computeVertexNormals();
  for (let i = 0; i < n; i++) ix[i] = i;
  g.setIndex(new THREE.BufferAttribute(ix, 1));
  return place(g, CROWN, CROWN_N);
}
// ... and the light in it: along its edges, and by eight threads that tie it into the rings of the tangle
function coreLight() {
  const list = [], r = seeded(61);
  for (let i = 0; i < 7; i++) {
    const a = i / 7 * TAU, c = Math.cos(a), d = Math.sin(a);
    list.push(place(sweep(CORE.slice(1, 6).map(([x, y]) => [c * (x + 0.003), y, -d * (x + 0.003)]), 0.0045, { radial: 3, nseg: 4 }), CROWN, CROWN_N));
  }
  for (let i = 0; i < 8; i++) {
    const a = i / 8 * TAU + 0.3, c = Math.cos(a), d = Math.sin(a), l = 0.2 + 0.12 * r();
    list.push(place(sweep([[c * 0.1, -0.16, d * 0.1], [c * (0.15 + 0.05 * r()), -0.2, d * 0.17], [c * l, -0.24 - 0.1 * r(), d * l], [c * l * 0.6, -0.42, d * l * 0.6]], (t) => 0.011 - 0.007 * t, { radial: 3, nseg: 5 }), CROWN, CROWN_N));
  }
  return mergeX(list);
}
// the metal: the two plates (piece 0), the cap (1), the rod (2), the core (3) - one draw, each piece moved by its own matrix
function metal() {
  const list = [], add = (g, k) => { const a = g.attributes.aK || g.setAttribute('aK', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count), 1)).attributes.aK; a.array.fill(k); list.push(g); };
  for (const s of [-1, 1]) {
    add(latheX([[0, 0], [0.028, 0.001], [0.034, -0.005], [0.054, -0.005], [0.07, -0.002], [0.076, 0.007], [0.086, 0.005], [0.088, -0.02]], { seg: 13 })
      .scale(0.82, 1, 1.25).translate(s * PX, PY, PZ), 0);
  }
  // the cap: a stopper screwed into the core, its thread in ridges, drawn out into a hook to turn it by; on a hinge
  add(place(latheX([[0.118, -0.012], [0.126, 0], [0.112, 0.022], [0.088, 0.03], [0.098, 0.046], [0.07, 0.066], [0.077, 0.08], [0.048, 0.1], [0.052, 0.114], [0.03, 0.14]], { seg: 11 }), CROWN, CROWN_N), 1);
  add(place(sweep([[0, 0.1, 0], [0.004, 0.17, 0.006], [0.036, 0.235, 0.012], [0.092, 0.25, 0.006], [0.128, 0.215, 0]], (t) => 0.034 * (1 - 0.88 * t), { radial: 6, nseg: 7, cap: true }), CROWN, CROWN_N), 1);
  add(place(sweep([[-0.128, 0.004, -0.05], [-0.14, 0.012, 0], [-0.128, 0.004, 0.05]], 0.012, { radial: 5, nseg: 4, cap: true }), CROWN, CROWN_N), 1);
  // the rod, standing on its foot at the origin along +y: a blunt foot, a ribbed shaft, a cross-grip
  add(latheX([[0, 0], [0.026, 0.02], [0.028, 0.05], [0.015, 0.075], [0.016, 0.17], [0.024, 0.18], [0.016, 0.19], [0.016, 0.27], [0.024, 0.28], [0.016, 0.29], [0.016, 0.37],
    [0.026, 0.4], [0.018, 0.44], [0.02, ROD_LEN], [0, ROD_LEN + 0.01]], { seg: 7 }), 2);
  add(core(), 3);
  add(sweep([[0, ROD_LEN - 0.02, 0], [0.012, ROD_LEN + 0.05, 0], [0.06, ROD_LEN + 0.085, 0], [0.1, ROD_LEN + 0.05, 0], [0.095, ROD_LEN - 0.015, 0]], (t) => 0.017 * (1 - 0.8 * t), { radial: 6, nseg: 8, cap: true }), 2);   // (a hook to take it by)
  return mergeX(list);
}
// what glows with the current: a groove of light round each plate, the cores of the two hoses, one line down the seat's sides
function currents() {
  const list = [];
  HOSE.forEach((p, i) => {
    const s = i ? -1 : 1, L = span(p);
    const ring = pathArc([0, 0, 0], 0.061, 0, TAU, 22).map((v) => [s * PX + v[0] * 0.82, PY + 0.002, PZ + v[2] * 1.25]);
    for (const g of [sweep(ring, 0.0065, { closed: true, radial: 3, nseg: 14 }), sweep(p.map((v) => [v[0] + s * 0.026, v[1] + 0.02, v[2] - 0.014]), 0.0085, { radial: 3, nseg: 14, aT: 'metres' })]) list.push(g);
    void L;
  });
  return mergeX(list);
}
// one scute, one trunk: standing in the machine, or (near) pieces that a break can let hang
const scute = (i, far, k) => {
  const [az, p0, p1, w] = SCUTES[i], d = 0.1 * Math.sin(i * 2.3), at = (f, m) => skin(p0 + (p1 - p0) * f, az + d * f, m);
  return ribBand([at(0, 1.0), at(0.3, 1.07), at(0.62, 1.075), at(0.88, 1.09), at(1.06, 1.3)], w, { q: far ? 0.4 : 0.8, segs: 11, tip: 0.05, head: 0.7, k: 0.17, keel: 0.7, keelSide: 1, twist: 0.05, up: [Math.cos(az + Math.PI / 2), 0, Math.sin(az + Math.PI / 2)], aK: k });
};
const GRIPS = [0.2, 0.42, 0.6, 0.8];
function loose() {
  const list = [];
  LOOSE_SC.forEach((i, k) => list.push(scute(i, false, LOOSE0 + k)));
  LOOSE_TR.forEach((i, k) => list.push(hide(TRUNK[i], 0.034, 6, 14, i, LOOSE0 + 2 + k), rings(TRUNK[i], 0.034, GRIPS, LOOSE0 + 2 + k)));
  return mergeX(list);
}
function shapes(g) {
  if (g.ganSac) return;
  g.ganSac = sac({ c: KC, r: KR, lobes: LOBES, seg: 25, ring: 15, stalk: 0.1, pinch: [[0.97, 0.12]] });
  g.ganSacFar = sac({ c: KC, r: KR, lobes: LOBES, seg: 14, ring: 10, stalk: 0.1 });
  g.ganIn = tangle(1); g.ganInFar = tangle(0.45);
  g.ganCables = cables(); g.ganMetal = metal(); g.ganLoose = loose(); g.ganCore = coreLight(); g.ganCurrent = currents();
  g.ganRound = mergeX(ROUND.map((q) => sweep(q.map((p) => { const d = [p[0] - KC[0], p[1] - KC[1], p[2] - KC[2]], l = Math.hypot(...d) || 1; return p.map((v, i) => v + d[i] / l * 0.034); }), 0.016, { radial: 3, nseg: 20, aT: 'metres' })));
}

// what she feels, as the knot shows it: calm, fear, anger, hope (st.fe 0..3)
const FEEL = [hexCol('#6dff9a'), hexCol('#f0f8ff'), hexCol('#c04080'), hexCol('#ffd870')];
// the threads: where each leaves the brow, and where it rests on her head (the head joint's own frame, her skin's pixels)
const THREADS = 10, FROM = [], REST = [], FREE = [];
for (let i = 0; i < THREADS; i++) {
  const a = i / THREADS * TAU + 0.2, p = skin(2.12 + 0.24 * Math.sin(a), -Math.PI / 2 + 0.42 * Math.cos(a), 0.985);
  FROM.push(new THREE.Vector3(p[0], p[1], p[2]));
  REST.push(new THREE.Vector3(Math.cos(a) * 3, 8.25, Math.sin(a) * 3));
  FREE.push(new THREE.Vector3(p[0] + 0.075 * Math.cos(a * 2.3 + 1), p[1] - 0.035 - 0.02 * (i % 3), p[2] + 0.06 * Math.sin(a * 2.3 + 1)));      // (its own end drawn up beside its root: a loop)
}
const ONE = new THREE.Vector3(1, 1, 1), HINGE_AX = new THREE.Vector3(CROWN_N.z, 0, 0).set(0, -CROWN_N.z, CROWN_N.y).normalize();
const ROD_UP = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0.12, 0.98, -0.14).normalize());
const ROD_IN = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0.2, 0.12, -0.97).normalize());      // (it leans out under the roof)
const ROD_P0 = new THREE.Vector3(ROD_AT[0], ROD_AT[1], ROD_AT[2]), ROD_P1 = new THREE.Vector3(CROWN[0], CROWN[1], CROWN[2]).addScaledVector(CROWN_N, 0.008);      // (its foot on the glass)
const SPEEDS = [1, 1.75, 2.5, 3.25, 4];                             // m/s of the light in the filaments, by the nerve

// ---- a frame, in pieces small enough that no number in them is ever boxed: what they share lies in Z (one device at a time)
const DT = 0, G = 1, RUN = 2, GND = 3, DAMP = 4, SH = 5, HER = 6, SCR = 7, NEAR = 8, Z = new Float64Array(9);
const ease = (a, b, k) => a + (b - a) * (1 - Math.exp(-Z[DT] * k));
function clock(D, dev, v, f) {
  const st = dev.st, s = v.s;
  Z[DT] = f.dt;
  // (glowK and pwK never fall under a quarter: without RUN it would glow and sway on a dead deck)
  Z[RUN] = st.on !== false ? c01(dev.pw * 5) : 0; Z[G] = dev.glowK * (0.08 + 0.92 * Z[RUN]);
  Z[GND] = st.gnd > 0 ? +st.gnd : 0; Z[DAMP] = c01(st.damp); Z[SH] = st.sh ? 1 : 0;
  Z[HER] = f.occ[0] || dev.occ && dev.occ[0] ? 1 : 0;
  const dark = Z[GND] > 0 || Z[RUN] < 0.05 ? 1 : 0;
  s.nv = ease(s.nv, c01(st.nv), 1.5);
  s.off = ease(s.off, dark, 1.4);                                                        // (the plates go dark in a second or two, before any rod)
  s.on = ease(s.on, Z[HER] * (1 - Z[SH]) * (1 - dark) * (st.fid > 0.02 ? 1 : 0.15), 2);      // (spent, spared, fainted: she carries nothing)
  s.swell *= Math.exp(-Z[DT] * 2.6);
  s.scream += Z[DT];
  // the scream: up over 0.3 s, held 2 s, down over 1 s
  Z[SCR] = Math.max(0, Math.min(1, s.scream / 0.3, 3.3 - s.scream));
  pulseStep(dev, 0.24, f);
}
// an order that passes through her: one front of light up the roots, through the knot, down to the plates, out by the trunks; she
// turns her head as it reaches her. s.fr: how far it has come, metres; a new one waits for the last to be gone. The knot's own light
// draws back before it (inside(): DUCK) and the skin over it fills as it crosses, so that the one front is seen among all the beads
function order(D, dev, v) {
  const s = v.s, n = dev.st.sig | 0;
  if (n !== v.sig) {
    const first = v.sig < 0;
    v.sig = n;
    if (!first && s.fr > 5 && s.on > 0.3) { s.fr = -0.4; v.told = false; }
  }
  if (s.fr < 9) s.fr += Z[DT] * 2.6;
  if (!v.told && s.fr > 0.9) { v.told = true; if (D.hub && D.hub.kickAt) D.hub.kickAt(dev.pos, 0, 'sig'); }
  const k = s.fr < 4.4 ? (1 - s.off) * Math.min(1, Z[G]) : 0;
  v.inDv.uFront = s.fr; v.inDv.uInner += glowStep(k - v.inDv.uInner);
  v.curDv.uFront = s.fr - 1.2; v.curDv.uInner += glowStep(k - v.curDv.uInner);
}
// broken: the sac sinks on itself, two scutes slide off it, two trunks tear out of the roof. A broken machine gets no frame, so
// this runs from the sac's own render hook, by the manager's clock (and back again when it is mended)
const HANG_AX = new THREE.Vector3(1, 0, 0);
function sink(D, dev, v) {
  const want = dev.gBroken ? 1 : 0, now = D.time, dt = Math.max(0, now - v.bt);           // (broken while nobody looked: it hangs already)
  v.bt = now;
  if (v.brk === want) return;
  v.brk = v.brk < 0 ? want : want > v.brk ? Math.min(1, v.brk + dt * 1.1) : Math.max(0, v.brk - dt * 0.6);
  const k = v.brk * v.brk * (3 - 2 * v.brk), foot = 2.02;
  v.sk.scale.set(1 + 0.05 * k, 1 - 0.36 * k, 1 + 0.03 * k); v.sk.position.y = foot * 0.36 * k;
  v.inn.visible = v.core.visible = k < 0.5;
  for (let i = 0; i < 4; i++) {
    const sc = i < 2, b = v.bones[LOOSE0 + i], L = sc ? SCUTES[LOOSE_SC[i]] : null, P = sc ? skin(L[1], L[0], 1) : TRUNK[LOOSE_TR[i - 2]][1];
    if (sc) v.q.setFromAxisAngle(v.a.set(Math.cos(L[0]), 0, Math.sin(L[0])), (i ? -0.62 : 0.5) * k); else v.q.setFromAxisAngle(HANG_AX, (i === 2 ? -2.5 : -2.15) * k);
    v.p.set(P[0], P[1] - (sc ? 0.24 * k : 0.05 * k), P[2]);
    b.compose(v.p, v.q, ONE).multiply(v.t.makeTranslation(-P[0], -P[1], -P[2]));
  }
}
// the colour of what she feels, at most 0.05 a channel a frame
function feeling(dev, v) {
  const fe = dev.st.fe | 0, want = FEEL[Z[HER] > 0 && fe > 0 && fe < 4 ? fe : 0], c = v.feel;
  c.r += Math.max(-0.05, Math.min(0.05, want.r - c.r));
  c.g += Math.max(-0.05, Math.min(0.05, want.g - c.g));
  c.b += Math.max(-0.05, Math.min(0.05, want.b - c.b));
}
// the light inside: as strong as the nerve; faltering as she blurs; a slow swell of its own; dim when the orders go round it
function inside(dev, v) {
  const s = v.s, blur = Z[HER] > 0 ? 1 - c01(dev.st.fid) : 0.3;
  s.ph += Z[DT] * 5.1; if (s.ph > 628.3) s.ph -= 628.3;
  const falter = 1 - 0.25 * blur * (0.5 + 0.5 * Math.sin(s.ph) * Math.sin(s.ph * 0.37 + 1.3));
  const base = (0.3 + 0.75 * s.nv) * (1 - 0.72 * Z[SH] * (1 - s.on)) * (1 - 0.94 * s.off) * falter * (1 - 0.3 * Z[DAMP]), scr = Z[SCR] * (1 - s.off);
  const duck = Math.max(0, Math.min(1, (s.fr + 0.3) * 2.5, (4.2 - s.fr) * 1.5)) * (1 - s.off), cross = Math.max(0, 1 - Math.abs(s.fr - 1.5) / 0.8) * (1 - s.off);
  v.inDv.uI += glowStep((base * 1.25 * (1 - 0.8 * duck) + 0.35 * s.swell + 0.7 * scr) * Z[G] - v.inDv.uI);
  v.sacDv.uInner += glowStep((base * 0.8 * (0.9 + 0.1 * Math.sin(dev.ph)) * (1 - 0.6 * duck) + 0.75 * cross + 0.22 * s.swell + 0.6 * scr) * Z[G] - v.sacDv.uInner);
  // its pace: a step of speed is taken only while the beads are faded out (a bead never jumps)
  const lv = Math.min(4, Math.round(s.nv * 4)) | 0;
  s.amp = ease(s.amp, lv === v.lvl && s.off < 0.5 ? 0.45 * (1 - 0.6 * blur) : 0, 4); v.inDv.uAmp = s.amp;
  if (lv !== v.lvl && s.amp < 0.02) { v.lvl = lv; v.inDv.uSpeed = SPEEDS[lv]; }
  // the skin breathes, slower and shallower when it is damped, not at all when the core is grounded
  v.sacDv.uPh = dev.ph; v.sacDv.uAmp = (0.016 + 0.014 * s.swell) * (1 - 0.6 * Z[DAMP]) * (1 - s.off);
}
// the current under her palms; the way round; the crown cables, which sway in no wind and damped hang still
function veins(dev, v) {
  const s = v.s, g = Z[G], lit = 1 - s.off;
  v.curDv.uI += glowStep((0.06 + s.on * (0.25 + 0.75 * s.nv) + 0.5 * Z[SCR] * s.on) * lit * g - v.curDv.uI);
  v.cur.visible = v.curDv.uI > 0.004;
  // the core's own light: dull, with the nerve; a last ember in it when the knot is switched off and the trunk still has power
  v.coreDv.uI += glowStep((dev.st.on === false && dev.pw > 0.05 && Z[GND] < 1 ? 0.2 * dev.glowK : (0.3 + 0.4 * s.nv + 0.3 * Z[SCR]) * lit * g) - v.coreDv.uI);
  v.byDv.uI += glowStep(Z[SH] * lit * (0.5 + 0.7 * s.nv) * g - v.byDv.uI);
  v.by.visible = v.byDv.uI > 0.004;
  v.metDv.uGlowI += glowStep(0.3 * s.on * g - v.metDv.uGlowI);
  s.sw = ease(s.sw, (0.045 + 0.03 * Z[SCR]) * (1 - 0.8 * Z[DAMP]) * (1 - 0.8 * s.off), 1.2);
  v.cabDv.uPh += Z[DT] * 0.9 * Z[RUN]; if (v.cabDv.uPh > 628.318) v.cabDv.uPh -= 628.318;
  v.cabDv.uSw = s.sw; v.cabDv.uGlowI += glowStep((0.12 + 0.5 * s.nv + 0.5 * Z[SCR]) * lit * (1 - 0.6 * Z[DAMP]) * g - v.cabDv.uGlowI);
}
// the cap swung off on its hinge, the rod lifted out of its cradle and down onto the core
function crown(dev, v) {
  const s = v.s;
  s.cap = ease(s.cap, Z[GND] >= 1 ? 1 : 0, 3.2);
  s.rod = ease(s.rod, Z[GND] >= 2 ? 1 : 0, 2.2);
  if (Math.abs(s.cap - s.cap0) > 1e-4) {
    s.cap0 = s.cap;
    v.q.setFromAxisAngle(HINGE_AX, 2.05 * s.cap);
    v.m.compose(v.p.set(HINGE[0], HINGE[1], HINGE[2]), v.q, ONE);
    v.bones[1].multiplyMatrices(v.m, v.t.makeTranslation(-HINGE[0], -HINGE[1], -HINGE[2]));
  }
  if (Math.abs(s.rod - s.rod0) > 1e-4) {
    s.rod0 = s.rod;
    const up = 0.16 * Math.sin(Math.PI * Math.min(1, s.rod * 1.15));
    v.p.copy(ROD_P0).lerp(ROD_P1, s.rod); v.p.y += up; v.p.z -= up;
    v.q.copy(ROD_UP).slerp(ROD_IN, s.rod);
    v.bones[2].compose(v.p, v.q, ONE);
  }
}
// the threads: resting on her scalp; lifted, or nobody there: they hang curled under the brow
function threads(D, dev, v, f) {
  const s = v.s, T = v.th;
  v.thDv.uI += glowStep((0.26 + 0.34 * s.on * (0.4 + 0.6 * s.nv) + 0.3 * Z[SCR] * s.on) * (1 - s.off) * Z[G] - v.thDv.uI);
  const e0 = f.occ[0], h = e0 && e0.last ? e0.last.hold : null, m = e0 && !(h && h.fl === 0) ? D._model(e0) : null;
  s.sag = ease(s.sag, m ? 0.03 : 0.15, 3);
  const step = (s.sag * 40 - 1) | 0;
  Z[NEAR] = 1; if (v.set) Z[NEAR] = 1 - Math.exp(-Z[DT] * 5);
  for (let i = 0; i < THREADS; i++) {
    const e = v.end[i], w = v.a;
    if (m) m.j.head.localToWorld(w.copy(REST[i])); else D._toWorld(dev, w.copy(FREE[i]));
    if (m && v.set && e.distanceToSquared(w) < 0.02) e.copy(w);                             // (laid on her at the pace of a hand, then moving with her)
    else { e.x += (w.x - e.x) * Z[NEAR]; e.y += (w.y - e.y) * Z[NEAR]; e.z += (w.z - e.z) * Z[NEAR]; }
    D._toWorld(dev, v.p.copy(FROM[i]));
    // (the constants written out: a computed number handed to a call is boxed, ten times a frame)
    if (step < 1) T.set(i, v.p, e, 0.03, 0.0035); else if (step < 2) T.set(i, v.p, e, 0.055, 0.0035); else if (step < 3) T.set(i, v.p, e, 0.08, 0.0035);
    else if (step < 4) T.set(i, v.p, e, 0.105, 0.0035); else if (step < 5) T.set(i, v.p, e, 0.13, 0.0035); else T.set(i, v.p, e, 0.15, 0.0035);
  }
  v.set = true;
  T.commit();
}

const KIND = {
  tier: 'standard', at: [0, 1.7, 0], far: true, batch: true,
  seats: [seat(0, SEAT_Y, SEAT_Z)], pose: 'ganglion',
  standin: { on: 'engaged', off: 'doze', mix: [['endure', 0.2], ['watch', 0.1]] },
  demo: { st: { nv: 0.85, fe: 0, fid: 0.92, sh: 0, gnd: 0, damp: 0, sig: 3 }, st2: { nv: 0.4, fe: 1, fid: 0.45, sh: 0, gnd: 0, damp: 0.4, sig: 4 }, occ: 1 },
  reads: ['nv', 'fe', 'fid', 'sh', 'gnd', 'damp', 'sig'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.55, 4.3, 0.04, -0.5, 0.65], detail: [0, 1.65, 0, 2.1, -0.4, 0.02], cam: [4.4, 1.7, -0.04],
  beacons: [[0, 2.3, -0.1, 1.5, 'glow', (d) => 0.25 + 0.75 * c01(d.st.nv) * d.glowK]],
  pick: [[-0.95, 0, -0.55, 0.95, 3, 0.5]],
  service: { restart: ['reach_up', [ROD_AT[0], ROD_AT[1] - 0.12, ROD_AT[2]], 'wand'], rejoin: ['reach_up', JOINT, 'wand'], _: ['reach_up', JOINT, 'wand'] },
  sound: { r: 16, fn: 'ganglion' },
  ownGlow: true,

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], cart = far ? chitin : [];
    // ---- the spine up the wall, rooted in the floor
    if (far) bone.push(sweep(SPINE, (t) => 0.085 - 0.02 * t, { radial: 5, nseg: 8, q: 1 }));
    else {
      const col = spineColumn(SPINE, { q: 0.3, pitch: 0.75, scale: (t) => 1.2 - 0.2 * t, vert: { r: 0.085, h: 0.22, proc: 0.04, trans: 0.1 }, back: [0, 0, 1], discs: 0 });
      bone.push(col.bone); chitin.push(sweep(SPINE, 0.05, { radial: 4, nseg: 7, q: 1 }));
    }
    bone.push(rootFlare([0, 0, 0.42], [0, 1, 0], 0.085, { q: far ? 0.3 : 0.6, seed: 9, spread: 2, h: 0.2, roots: 3 }));
    // ---- the ribs: fingers of bone out of the spine and round the knot, each ending on its skin
    RIBS.forEach(([y, pb, pt, az, w], i) => {
      const z = 0.4 + 0.02 * i;
      for (const s of [1, -1]) {
        const side = (a) => (s > 0 ? a : Math.PI - a), k = s > 0 ? 1 : 0.96;
        const p = [[s * 0.05, y, z], [s * 0.3, y - 0.01 + 0.03 * i, 0.4], skin(pb, side(0.32), 1.1 * k), skin((pb + pt) / 2, side(-0.25), 1.07), skin(pt, side(-az * 0.75), 1.04), skin(pt + 0.1, side(-az), 0.97)];
        bone.push(ribBand(p, w, { q: far ? q : 0.8, segs: 13, maxSegs: 7, tip: 0.08, radial: 6, keelSide: s, up: [0, 1, 0] }));
      }
      if (far || i !== 1) bone.push(boneKnot([0, y, z - 0.01], 0.09, { q: 0.45, seed: 30 + i, sx: 1.3 }));
    });
    // ---- the roots, up out of the floor and into the knot; the stalk by which it hangs from the roof
    ROOT.forEach((p, i) => {
      const c = conduit(p, (t) => (i ? 0.062 : 0.082) + 0.04 * t * t - 0.012 * Math.sin(t * 9), { q: far ? 0.3 : 0.3, ribs: 5, collarEvery: far ? 0 : 1.1, flare: [0.6, 0.75], seed: 3 + i * 4, spines: 0 });
      chitin.push(c.sheath); bone.push(c.collars);
      chitin.push(rootFlare(p[0], [0, 1, 0], 0.085, { q: far ? 0.3 : 0.6, seed: 4 + i, spread: 2.1, h: 0.16, roots: 4 }));
    });
    chitin.push(sweep(STALK, (t) => 0.15 - 0.05 * Math.sin(t * Math.PI), { radial: far ? 5 : 9, nseg: 4, q: 1 }), rootFlare([0, 2.995, 0.1], [0, -1, 0], 0.13, { q: far ? 0.3 : 0.45, seed: 5, spread: 2.2, h: 0.14, roots: 3 }));
    // ---- the scutes: black plates out of the stalk, closed over the knot like a hand, each ending in a thorn that stands off it;
    // the light shows between them. A brow of bone along the edge that leans over her
    SCUTES.forEach((x, i) => { if (far || !LOOSE_SC.includes(i)) chitin.push(scute(i, far, i)); });
    const brow = []; for (let i = 0; i <= 8; i++) { const f = i / 8, a = -3.05 + 2.96 * f; brow.push(skin(1.86 + 0.16 * Math.sin(f * 9) * (0.4 + f), a, 1.05)); }
    bone.push(ribBand(brow, 0.05, { q: far ? 0.4 : 0.85, maxSegs: 15, tip: 0.25, head: 1.0, keel: 0.4, twist: 0, up: [0, 1, 0] }));
    // ---- the trunks: a black hide in rings of cartilage, slit along its open side, a cuff where each enters the rock
    TRUNK.forEach((p, i) => {
      if (far) cart.push(ringed(p, 0.036, 3, 7));
      else if (!LOOSE_TR.includes(i)) { chitin.push(hide(p, 0.034, 6, 14, i)); cart.push(rings(p, 0.034, GRIPS)); }
      chitin.push(rootFlare(p[6], [0, -1, 0], 0.05, { q: 0.3, seed: 50 + i, spread: 1.7, h: 0.08, roots: 3 }));
    });
    // ---- the way round the knot (dark until the junction is shunted), its joint in a claw of bone
    for (const p of ROUND) chitin.push(hide(p, 0.026, far ? 3 : 4, far ? 9 : 15, 5));
    bone.push(boneKnot(JOINT, 0.06, { q: 0.5, seed: 44 }));
    if (!far) for (const [a, l] of [[0.7, 0.13], [2.5, 0.11], [4.4, 0.12]]) {
      const c = Math.cos(a), d = Math.sin(a);
      bone.push(ribBand([[JOINT[0] + c * l, JOINT[1] + d * l, JOINT[2] + 0.07], [JOINT[0] + c * 0.09, JOINT[1] + d * 0.09, JOINT[2] - 0.02], [JOINT[0] + c * 0.03, JOINT[1] + d * 0.03, JOINT[2] - 0.075]], 0.022, { q: 0.6, segs: 18, tip: 0.1, up: [-d, c, 0] }));
    }
    // ---- the seat: the tail of the same spine comes up out of the floor under it; four ribs spread from it into a pan, a hide of
    // cartilage lies on them, and three more ribs carry her soles
    const pan = seatGeo('stool', { q: far ? 0.3 : 0.6 });
    pan.frame.dispose(); chitin.push(pan.pad.scale(1, 1, 0.76).translate(0, SEAT_Y - 0.48, SEAT_Z + 0.022));
    // (tied down to the pan's ribs by bands of sinew, pulled tight over it)
    if (!far) for (const [x0, z0, x1, z1] of [[-0.24, -0.1, 0.24, 0.04], [-0.25, 0.05, 0.24, -0.09], [-0.2, 0.15, 0.21, 0.13]]) {
      const at = (f, y) => [x0 + (x1 - x0) * f, SEAT_Y + y, SEAT_Z + z0 + (z1 - z0) * f];
      cart.push(ribBand([at(-0.02, -0.06), at(0.1, -0.012), at(0.5, 0.004), at(0.9, -0.012), at(1.02, -0.06)], 0.017, { q: 0.5, segs: 16, k: 0.25, tip: 1, head: 1.1, twist: 0, keel: 0, up: [0, 0, 1] }));
    }
    if (far) bone.push(sweep(TAIL, 0.07, { radial: 5, nseg: 5, q: 1 }));
    else {
      bone.push(spineColumn(TAIL, { q: 0.3, pitch: 0.3, scale: (t) => 1.25 - 0.45 * t, vert: { r: 0.075, h: 0.12, proc: 0.03, trans: 0.05 }, back: [0, -1, 0.3], discs: 0, seed: 8 }).bone);
      chitin.push(sweep(TAIL, (t) => 0.062 - 0.012 * t, { radial: 6, nseg: 7, q: 1 }));
    }
    chitin.push(rootFlare([0, 0, 0.3], [0, 1, 0], 0.13, { q: far ? 0.3 : 0.5, h: 0.2, spread: 2.6, roots: 5, seed: 21 }));
    for (const [z, w, d] of [[-0.12, 0.21, 0.03], [-0.02, 0.25, 0.045], [0.09, 0.24, 0.04], [0.17, 0.19, 0.02]]) {
      bone.push(ribBand([[-w, SEAT_Y - 0.045, SEAT_Z + z], [-w * 0.6, SEAT_Y - 0.06 - d, SEAT_Z + z + 0.01], [0, SEAT_Y - 0.075 - d, SEAT_Z + z + 0.02], [w * 0.6, SEAT_Y - 0.06 - d, SEAT_Z + z + 0.01], [w, SEAT_Y - 0.045, SEAT_Z + z]], 0.022, { q: far ? 0.4 : 0.6, up: [0, 0, 1], tip: 0.7, head: 1.0 }));
    }
    for (const [z, w] of [[-0.27, 0.22], [-0.34, 0.24], [-0.41, 0.21]]) bone.push(ribBand([[-w, SEAT_Y - 0.275, SEAT_Z + z + 0.02], [0, SEAT_Y - 0.263, SEAT_Z + z], [w, SEAT_Y - 0.275, SEAT_Z + z + 0.02]], 0.026, { q: far ? 0.4 : 0.6, up: [0, 1, 0], tip: 0.8, head: 1.0 }));
    for (const s of [-1, 1]) chitin.push(sweep([[s * 0.05, 0.1, 0.2], [s * 0.15, 0.07, -0.08], [s * 0.17, 0.12, -0.34], [s * 0.15, SEAT_Y - 0.31, -0.45], [s * 0.13, SEAT_Y - 0.305, -0.55]], (t) => 0.046 - 0.02 * t, { radial: far ? 3 : 6, nseg: far ? 4 : 8, cap: true, q: 1 }));
    // her back: two files of small scutes on three ribs off a stub of the spine, a hand behind her shoulder blades (as near as a small woman's head lets it when she fights); between
    // the files a gap for her hair
    const Y = SEAT_Y + 0.46, Z = SEAT_Z + 0.266;
    for (const y of far ? [0] : [0.075, 0.0, -0.075]) for (const s of [1, -1]) {
      const w = 0.175 - 0.5 * Math.abs(y - 0.01);
      chitin.push(ribBand([[s * 0.05, Y + y + 0.03, Z + 0.026], [s * 0.085, Y + y + 0.014, Z + 0.004], [s * (w - 0.03), Y + y - 0.006, Z + 0.002], [s * w, Y + y - 0.035, Z + 0.024]], 0.046, { q: far ? 0.4 : 0.6, segs: 20, tip: 0.2, head: 0.8, k: 0.22, keel: 0.3, keelSide: s, twist: 0, up: [0, 1, 0] }));
    }
    for (const [y, w] of far ? [[0, 0.175]] : [[0.055, 0.15], [0, 0.18], [-0.055, 0.14]]) bone.push(ribBand([[-w, Y + y, Z + 0.022], [-w * 0.6, Y + y * 1.05, Z + 0.05], [0, Y + y * 0.9, Z + 0.085], [w * 0.6, Y + y * 1.05, Z + 0.05], [w, Y + y, Z + 0.022]], 0.019, { q: 0.6, up: [0, 1, 0], tip: 0.7, head: 1.0 }));
    bone.push(longBone([0, Y + 0.02, 0.45], [0, Y, Z + 0.08], { q: far ? 0.3 : 0.5, r: 0.036, seed: 5, segs: 4 }));
    // ---- the plates' limbs: a hose to each, a hand of bone under it
    HOSE.forEach((p, i) => {
      const s = i ? -1 : 1;
      chitin.push(hide(p, 0.031, far ? 3 : 6, far ? 8 : 16, 3 + i)); if (!far) cart.push(rings(p, 0.031, [0.16, 0.36, 0.58, 0.8]));
      // (the forearm that carries it, out of the root, and three fingers under the plate)
      bone.push(ribBand([[s * 0.38, 0.95, 0.4], [s * 0.44, 0.7, 0.33], [s * 0.468, 0.545, 0.14], [s * 0.468, 0.585, -0.08], [s * 0.45, 0.72, -0.28], [s * 0.42, 0.83, -0.39], [s * PX, PY - 0.085, PZ]], 0.04, { q: far ? 0.4 : 0.75, segs: 12, tip: 0.55, up: [s, 0, 0], twist: 0, keelSide: s }));
      if (!far) for (const a of [0.25, 1.4, 2.6]) bone.push(ribBand([[s * PX, PY - 0.075, PZ], [s * (PX + 0.075 * Math.cos(a)), PY - 0.055, PZ - 0.1 * Math.sin(a)], [s * (PX + 0.096 * Math.cos(a)), PY - 0.01, PZ - 0.128 * Math.sin(a)], [s * (PX + 0.082 * Math.cos(a)), PY + 0.004, PZ - 0.108 * Math.sin(a)]], 0.017, { q: 0.5, segs: 14, tip: 0.1, up: [0, 1, 0] }));
      bone.push(latheX([[0.086, -0.014], [0.097, -0.012], [0.1, -0.024], [0.07, -0.062], [0, -0.075]], { q: far ? 0.5 : 0.8, seg: 16 }).scale(0.86, 1, 1.25).translate(s * PX, PY, PZ));
    });
    // ---- the crown: the socket over the core and its lip, the cradle that holds the rod
    bone.push(place(latheX([[0.09, -0.05], [0.098, 0], [0.118, 0.006], [0.15, -0.006], [0.2, -0.1]], { q: far ? 0.5 : 0.7, seg: 14 }), CROWN, CROWN_N));
    if (!far) {
      // (five claws of unlike length hold the socket shut round it)
      for (const [a, l] of [[0.5, 0.2], [1.8, 0.14], [2.9, 0.22], [4.1, 0.16], [5.3, 0.24]]) {
        const c = Math.cos(a), d = Math.sin(a);
        bone.push(place(ribBand([[c * (0.14 + l), -0.13, d * (0.14 + l)], [c * 0.21, -0.01, d * 0.21], [c * 0.15, 0.045, d * 0.15], [c * 0.105, 0.05, d * 0.105]], 0.034, { q: 0.6, segs: 16, tip: 0.1, up: [-d, 0, c] }), CROWN, CROWN_N));
      }
      bone.push(boneKnot([ROD_AT[0], ROD_AT[1] - 0.01, ROD_AT[2]], 0.06, { q: 0.6, seed: 71 }));
      const c = [ROD_AT[0] + 0.03, ROD_AT[1] + 0.23, ROD_AT[2] - 0.03];
      bone.push(sweep([skin(1.35, -0.72, 1.0), [c[0] + 0.06, c[1] - 0.02, c[2] + 0.1], [c[0] + 0.045, c[1], c[2] + 0.02], [c[0], c[1], c[2] - 0.045], [c[0] - 0.045, c[1], c[2]]], (t) => 0.026 - 0.014 * t, { radial: 5, nseg: 10, cap: true }));
    }
    return { base: far ? { bone, chitin } : { bone, chitin, cart } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the light inside, the skin round it
    v.feel = FEEL[0].clone();
    v.inDv = { uColor: v.feel, uI: 0, uSpeed: 1, uSpacing: 2.2, uWidth: 0.4, uAmp: 0, uFront: -10, uFrontW: 0.4, uInner: 0 };
    const inn = D._mesh(S.g.ganIn, S.m.vein, v.inDv, v.grp);
    inn.renderOrder = 8; D._farGeo(v, inn, S.g.ganInFar);
    v.sacDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.3, 0.29, 0.36), uAlpha: 0.6, uVeinC: rawCol(0.17, 0.13, 0.22), uVein: 0.75, uInnerC: v.feel, uInner: 0, uSeed: dev.seed % 11, uPh: 0, uAmp: 0, uK: 2.2 });
    const sk = D._mesh(S.g.ganSac, S.m.mv('membF', 'BREATHE'), v.sacDv, v.grp);
    sk.renderOrder = 9; D._farGeo(v, sk, S.g.ganSacFar);
    // plates, cap and rod
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.metDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: v.bones };
    D._mesh(S.g.ganMetal, S.m.mv('metal', 'SKIN'), v.metDv, near).frustumCulled = false;
    // the light in the core; what a break lets hang
    v.coreDv = { uColor: v.feel, uI: 0, uAmp: 0, uSpeed: 0, uSpacing: 1 };
    v.core = D._mesh(S.g.ganCore, S.m.vein, v.coreDv, near); v.core.renderOrder = 8;
    D._mesh(S.g.ganLoose, S.m.mv('chitin', 'SKIN'), { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: v.bones }, near).frustumCulled = false;
    v.sk = sk; v.inn = inn; v.brk = -1; v.bt = 0;
    const draw = sk.onBeforeRender;
    sk.onBeforeRender = function (a, b, c, d, e, g) { sink(D, dev, v); draw.call(this, a, b, c, d, e, g); };
    // the current to the plates, and the way round
    v.curDv = { uColor: dev.u.uGlowC, uI: 0, uSpeed: 0.8, uSpacing: 0.9, uWidth: 0.3, uAmp: 0.4, uFront: -10, uFrontW: 0.3, uInner: 0 };
    v.cur = D._mesh(S.g.ganCurrent, S.m.vein, v.curDv, near); v.cur.renderOrder = 10;
    v.byDv = { uColor: dev.u.uGlowC, uI: 0, uSpeed: 2, uSpacing: 1.1, uWidth: 0.4, uAmp: 0.45 };
    v.by = D._mesh(S.g.ganRound, S.m.vein, v.byDv, near); v.by.renderOrder = 10; v.by.visible = false;
    // the crown cables
    v.cabDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uPh: 0, uSw: 0 };
    D._mesh(S.g.ganCables, S.m.mv('sinew', 'SWAY'), v.cabDv, near);
    // the threads on her scalp (world space, near only)
    v.thDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.th = D._flex(THREADS, 6, 3, S.m.filament, v.thDv, v.att); v.th.mesh.renderOrder = 11;
    v.end = []; for (let i = 0; i < THREADS; i++) v.end.push(new THREE.Vector3());
    v.p = new THREE.Vector3(); v.q = new THREE.Quaternion(); v.a = new THREE.Vector3(); v.m = new THREE.Matrix4(); v.t = new THREE.Matrix4();
    v.s = { nv: 0.01, amp: 0.01, cap: 0.01, rod: 0.01, ph: 0.01, sw: 0.01, swell: 0.01, scream: 9.5, off: 0.01, down: 0.01, on: 0.01, cap0: -1.5, rod0: -1.5, fr: 9.5, sag: 0.03 };
    v.lvl = 0; v.set = false; v.sig = -1; v.told = true;
  },

  frame(D, dev, v, f) {
    clock(D, dev, v, f); feeling(dev, v, f); inside(dev, v); order(D, dev, v);
    if (!f.full) return;
    veins(dev, v); crown(dev, v); threads(D, dev, v, f);
  },

  onFx(D, dev, v, m) {
    if (!v) return;
    if (m.kind === 'hollow_scream') { v.s.scream = 0.01; v.s.swell = 1; } else v.s.swell = 1;
  },
};
export default KIND;

// a deep hum of the trunk, and a dry electrical crackle that thickens with the deck's traffic: no voice in it
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 47 + dev.seed % 4; o2.type = 'sine'; o2.frequency.value = 94.6 + dev.seed % 4;
    lp.type = 'lowpass'; lp.frequency.value = 140;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, lp, nodes: [o, o2, lp, gain], next: 0.5, r: seeded(dev.seed + 3) };
  }
  const s = dev.snd, nv = v ? v.s.nv * (1 - v.s.off) : 0;
  s.gain.gain.setTargetAtTime(0.045 * k * (0.35 + 0.65 * nv), c.currentTime, 0.3);
  s.lp.frequency.setTargetAtTime(110 + 120 * nv, c.currentTime, 0.4);
  s.next -= f.dt;
  if (s.next <= 0) {
    s.next = 0.12 + s.r() * (1.6 - 1.1 * nv);
    const e = au.vol.effects;
    if (e > 0.01 && nv > 0.05) au._burst(2400 + 1800 * s.r(), 0.018, 0.045 * k * (0.4 + 0.6 * s.r()) / e, 12);
  }
}

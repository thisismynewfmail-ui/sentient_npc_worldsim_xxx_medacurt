// The Somnarium (docs/hollow-kinds/somnarium.md; WP-D2.2, CLIENT 6.28): one great spine that comes up out of the floor at
// one end of the row, arches over it, highest in the middle, and dives into the floor at the other end. Long ribs curve
// from it to both sides. A root of it runs along the floor under the row; out of that root grow the four beds, each on
// three roots that split into the ribs of an open cradle, with an open ring for her head. Over each head a crown of glass
// threads gathers down from the spine. Between the first two beds hangs the hive's shift clock.
//
// WHAT EACH PART SHOWS: the crown over a bed - st.stage of that bed and st.wake. Asleep: the threads light one after the
// other, from her side upward, and what has climbed runs on along the spine to the next sleeper, whose crown takes it up
// (the last one's runs down into the floor): bright and quick for a dreamer, faint for the others. Awake: a low, uneasy
// flicker. Being woken: every thread at once, warm and steady, and the crown drawn up out of her way. Empty: drawn up high
// and dark, the folded blanket on the pad, the lamps low. st.dim dims it all. The bands of a bed - is she held, is she woken; the clock's
// hand - st.sh, and st.cut drops it dead; the slits of light under the beds - st.warm.
//
// The beds stand two metres apart along the device's left (hive2/deck3.sleep_rock), heads toward +z; the stand cell is
// behind the heads of the first two (-1, 0, 1), so nothing roots there. No thread comes nearer to a brow than 0.25 m.
// Every bed is measured for women of 1.50 to 1.92 m in any clothes (check_fit.py): heads and arms never meet the machine.
import * as THREE from 'three';
import { sweep, merge, ribBand, boneKnot, tendonWrap, filaments, pathArc, seeded } from './biomech.js';
import { TAU } from './anchors.js';
import { pulseStep } from './kinds_common.js';

const BEDS = 4, PITCH = 2, BED_Y = 0.62, HIP_Z = -0.876;                     // (HIP_Z: dev_somnarium.body_at, a 1.67 m woman)
const bedX = (i) => -PITCH * i;
const V = (p) => new THREE.Vector3(p[0], p[1], p[2]), curveOf = (path) => { const c = new THREE.CatmullRomCurve3(path.map(V), false, 'centripetal'); c.arcLengthDivisions = 400; return c; };
// THE SPINE, from floor to floor: an arch over the row, 3.5 m high in its middle, leaning a little; and its ROOT along the floor
const X_MID = -3, HALF = 4.02, RISE = 3.5;
const SPINE = []; for (let i = 0; i <= 16; i++) { const u = Math.cos(Math.PI * i / 16), y = Math.max(0, 1 - Math.abs(u) ** 2.5) ** 0.5; SPINE.push([X_MID + HALF * u, RISE * y - 0.03, -0.42 + 0.52 * Math.min(1, y * 1.15) + 0.05 * Math.sin(i * 1.7)]); }
const ROOT = [[0.98, 0.02, -0.42], [0.3, 0.09, -0.56], [-1, 0.07, -0.66], [-2.3, 0.1, -0.54], [-3.7, 0.07, -0.68], [-5, 0.1, -0.56], [-6.3, 0.09, -0.6], [-6.98, 0.02, -0.42]];
const CURVE = curveOf(SPINE), UNDER = curveOf(ROOT);
const at = (t) => CURVE.getPointAt(t).toArray();
// where the spine passes over x, and where the root passes under it
const seek = (c, x) => { let a = 0, b = 1; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (c.getPointAt(m).x > x) a = m; else b = m; } return (a + b) / 2; };
const over = (x) => seek(CURVE, x);
const CLOCK = [-1.0, 1.72, 0.1], CLOCK_R = 0.3;
// the long ribs: x, how far to which side (- over the sleepers, + behind their heads), how deep they hang
const RIBS = [[0.42, -0.8, 0.7], [-0.45, 0.62, 0.8], [-0.62, -1.25, 0.62], [-1.5, 0.7, 0.95], [-1.62, -1.5, 0.75], [-2.55, -1.62, 0.8], [-2.8, 0.78, 1.05], [-3.5, -1.66, 0.86], [-4.1, 0.72, 0.9], [-4.5, -1.42, 0.72], [-5.45, -1.2, 0.6], [-5.5, 0.6, 0.75], [-6.4, -0.75, 0.66]];
// THE CROWNS: N threads a bed, from the spine down to a ring over her brow
const N = 9, BROW = [0, 0.95, 0.1], NEAR = 0.27, RING = 0.085, SPREAD = 0.62;      // (BROW: the highest of a face, asleep or raised, 1.50 to 1.92 m)
const LAMPS = 28, SLITS = 5, HOURS = 8;                                    // lights along the spine; under each bed; of the clock
const DEPTH = [0.3, 0.45, 1.0, 0.68];                                      // the light over a bed by its sleeper's stage
const CLIMB = [0, 0.25, 0.3, 1.0], PACE = [0.1, 0.085, 0.07, 0.12], STEP = 0.05;      // (CLIMB, PACE: what climbs from her by her stage, how many times a second; STEP: what a light, and its mesh's strength, may change a frame: multiplied they stay under 0.2)
const inch = (d) => (d > STEP ? STEP : d < -STEP ? -STEP : d);
const FALL = [0, 0.13, 0.04, 0.2, 0.02, 0.09, 0.16, 0.01, 0.07];              // how far above the ring each thread ends

// a mesh from rows of points (every row as long as the first): uv in metres, normals from the surface
function skin(rows, closed) {
  const w = rows[0].length, pos = [], uv = [], idx = [];
  let v = 0;
  rows.forEach((r, i) => {
    if (i) v += Math.hypot(r[0][0] - rows[i - 1][0][0], r[0][1] - rows[i - 1][0][1], r[0][2] - rows[i - 1][0][2]);
    let u = 0;
    r.forEach((p, j) => { if (j) u += Math.hypot(p[0] - r[j - 1][0], p[1] - r[j - 1][1], p[2] - r[j - 1][2]); pos.push(p[0], p[1], p[2]); uv.push(u, v); });
  });
  for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j + 1 < w; j++) { const a = i * w + j, b = a + w; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeVertexNormals();
  if (closed) {                                                             // (one normal where a ring closes)
    const n = g.attributes.normal;
    for (let i = 0; i < rows.length; i++) { const a = i * w, b = a + w - 1, x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = Math.hypot(x, y, z) || 1; n.setXYZ(a, x / l, y / l, z / l); n.setXYZ(b, x / l, y / l, z / l); }
  }
  return g;
}

// a length of the backbone: n dark vertebrae grown into one another (waist, rim, a wing at each side) and, along their
// backs, one unbroken pale crest whose processes rake the way it grows. rad(t), back(t, out): the way the crest looks
function backbone(curve, n, rad, back, o) {
  const rows = [], crest = [], P = new THREE.Vector3(), T = new THREE.Vector3(), O = new THREE.Vector3(), S = new THREE.Vector3(), rnd = seeded(o.seed);
  const cut = o.far ? [0, 0.5] : [0.02, 0.3, 0.8], m = n * cut.length, R = o.radial, size = [];
  for (let k = 0; k <= n; k++) size.push(0.86 + 0.28 * rnd());
  for (let i = 0; i <= m; i++) {
    const k = Math.min(n - 1, Math.floor(i / cut.length)), f = i === m ? 1 : cut[i % cut.length], t = (k + f) / n;
    curve.getPointAt(Math.min(1, t), P); curve.getTangentAt(Math.min(1, t), T);
    back(t, O); O.addScaledVector(T, -O.dot(T)).normalize(); S.crossVectors(T, O);
    const body = f > 0.1 && f < 0.5, r = rad(t) * (o.far ? 1 : f < 0.1 || f === 1 ? 0.7 : body ? 1.12 : 0.98), ring = [];
    for (let j = 0; j <= R; j++) {
      const a = j / R * TAU, c = Math.cos(a), s = Math.sin(a), q = r * (1 + (body && !o.far ? 0.38 : 0.06) * s ** 4 - 0.12 * Math.max(0, c));
      ring.push([P.x + (O.x * c + S.x * s) * q, P.y + (O.y * c + S.y * s) * q, P.z + (O.z * c + S.z * s) * q]);
    }
    rows.push(ring);
    // the crest: low where two vertebrae meet, its process leaning on over the next
    const h = rad(t) * (body ? 0.95 : 0.22 + (f > 0.5 ? 0.33 : 0)) * size[k], w = rad(t) * 0.24, b = rad(t) * 0.6, lean = body ? rad(t) * 0.75 : 0;
    crest.push([[-w, b], [0, b + rad(t) * 0.22 + h], [w, b]].map(([x, y]) => [P.x + S.x * x + O.x * y + T.x * lean * (x ? 0 : 1), P.y + S.y * x + O.y * y + T.y * lean * (x ? 0 : 1), P.z + S.z * x + O.z * y + T.z * lean * (x ? 0 : 1)]));
  }
  return { body: skin(rows, true), crest: skin(crest) };
}
const girth = (t) => 0.075 + 0.085 * Math.sin(Math.PI * t) + 0.05 * (Math.exp(-((t / 0.05) ** 2)) + Math.exp(-(((1 - t) / 0.05) ** 2)));
const outward = (t, out) => { const p = CURVE.getPointAt(Math.min(1, t)); return out.set(p.x - X_MID, Math.max(0.12, p.y) * 1.4, 0.1); };

// THE BED, station by station from her neck to past her toes: z, half its width, and how far its ribs stand up
const BED = [[-0.3, 0.6, 0.34], [-0.7, 0.66, 0.5], [-1.1, 0.62, 0.46], [-1.45, 0.56, 0.36], [-1.72, 0.42, 0.26], [-1.86, 0.3, 0.16]];
const inBed = (z, c) => { let i = 0; while (i < BED.length - 2 && BED[i + 1][0] > z) i++; const a = BED[i], b = BED[i + 1], f = Math.min(1, Math.max(0, (a[0] - z) / (a[0] - b[0]))); return a[c] + (b[c] - a[c]) * f; };
const RIB_Z = [-0.44, -0.66, -0.88, -1.08, -1.34, -1.54, -1.74];
const HEAD = [[0, 0.475, -0.33], [0.36, 0.52, -0.29], [0.57, 0.62, -0.06], [0.565, 0.69, 0.24], [0.33, 0.72, 0.53], [0, 0.735, 0.63]];

function bed(i, q, bone, chitin, sinew) {
  const x = bedX(i), rnd = seeded(40 + i), far = q < 0.7, add = (list, path, r, o) => list.push(sweep(path.map((p) => [x + p[0], p[1], p[2]]), r, Object.assign({ radial: 3, q: 1 }, o)));
  // its own spine, from the ring at her neck to a claw past her feet: vertebrae, their processes hanging down
  const V9 = far ? 4 : 7, keel = curveOf([[x, 0.475, -0.33], [x, 0.46, -0.6], [x + 0.02, 0.45, -1.0], [x - 0.02, 0.47, -1.5], [x, 0.53, -1.8], [x, 0.56, -2.0], [x + 0.02, 0.68, -2.19]]);
  const kp = backbone(keel, V9, (t) => 0.062 - 0.045 * t * t, (t, out) => out.set(0, -1, 0), { radial: 4, far: true, seed: 60 + i });
  chitin.push(kp.body); if (!far) chitin.push(kp.crest);
  // the ribs of the cradle, from that spine out and up along both sides, open to the sky, no two of a height
  RIB_Z.forEach((z0, k) => {
    if (far && k % 2) return;
    const z = z0 + 0.05 * (rnd() - 0.5), w = inBed(z, 1), h = inBed(z, 2), rise = () => 0.64 + h * (0.8 + 0.5 * rnd()), a = rise(), b = rise(), d = 0.09 * (rnd() - 0.3);
    add(k % 3 === i % 3 ? bone : chitin, [[-w + 0.07, a, z - d], [-w - 0.03, (a + 0.6) / 2 + 0.04, z - d * 0.5], [-w * 0.9, z > -1.1 ? 0.575 : 0.545, z], [-w * 0.45, 0.505, z], [0, 0.45, z], [w * 0.45, 0.505, z], [w * 0.9, z > -1.1 ? 0.575 : 0.545, z], [w + 0.03, (b + 0.6) / 2 + 0.04, z - d * 0.4], [w - 0.07, b, z - d]], (t) => 0.006 + 0.026 * Math.sin(Math.PI * t) ** 0.8, { nseg: far ? 6 : 8 });
  });
  // the pad: a hide laced over the ribs, sagging in folds between them, its edge turned up
  const zs = far ? [-0.36, -0.9, -1.4, -1.8] : [-0.36, -0.46, -0.57, -0.69, -0.81, -0.94, -1.06, -1.2, -1.34, -1.47, -1.62, -1.8], us = far ? [-1, -0.7, 0.7, 1] : [-1, -0.78, -0.4, 0.4, 0.78, 1];
  sinew.push(skin(zs.map((z, k) => us.map((u) => [x - u * (inBed(z, 1) - 0.05), (z > -1.1 ? 0.556 : 0.53) - (k % 2 ? 0.035 : 0) + (Math.abs(u) > 0.9 ? (k % 2 ? 0.04 : 0.085) : 0) + 0.008 * rnd(), z + 0.03 * Math.sin(u * 2 + k)]))));
  // the open ring her head lies in, its neck rest, and the straps that carry her head in it
  const ring = HEAD.concat(HEAD.slice(1, -1).reverse().map(([a, b, c]) => [-a, b, c]));
  add(bone, ring, far ? 0.03 : (t) => 0.026 + 0.012 * Math.cos(t * TAU) + 0.005 * Math.sin(t * TAU * 5), { closed: true, nseg: far ? 8 : 16 });
  for (const [z, w, r] of far ? [[0.12, 0.55, 0.04]] : [[0.36, 0.495, 0.03], [0.16, 0.555, 0.036], [-0.05, 0.555, 0.03]])
    add(sinew, [[-w, 0.67, z], [-w + 0.03, 0.42, z + 0.01], [-w * 0.6, 0.283 - 0.04 * z, z], [w * 0.6, 0.283 - 0.04 * z, z], [w - 0.03, 0.42, z - 0.01], [w, 0.67, z]], r, { profile: [[1, 0.2], [-1, 0.2], [0, -0.3]], radial: 3, nseg: 5, up: [0, 1, 0] });
  // three roots out of the floor that split into it
  const r3 = [[0.3, -0.42, 0.13], [-0.34, -0.82, -0.08], [0.2, -1.36, 0.03]];
  r3.forEach(([dx, z, bow], k) => { const p = UNDER.getPointAt(seek(UNDER, x + dx * 2.1)); if (!far || k < 2) chitin.push(sweep([[p.x, 0.05, p.z], [x + dx * 1.2 + bow, 0.1, p.z + (z - p.z) * 0.55], [x + dx * 0.4 + bow, 0.29, z + 0.05], [x, 0.46, z]], (t) => 0.085 - 0.1 * t + 0.06 * t * t, { radial: far ? 3 : 4, nseg: far ? 3 : 4, q: 1 })); });
}

// the small lights, all slits of one shape, each with a strength of its own: along the spine from vertebra to vertebra; under the
// beds' edges between the ribs, uneven (the warmth); and the clock's hours, where two of its segments meet. a -> b of each
function slits() {
  const out = [], rnd = seeded(23), O = new THREE.Vector3(), [cx, cy, cz] = CLOCK;
  for (let k = 0; k < LAMPS; k++) {
    const t = (k + 0.5) / LAMPS, l = 0.008 + 0.005 * rnd(), s = k % 2 ? 1 : -1, r = girth(t) * 1.2, a = at(t - l), b = at(t + l); outward(t, O).normalize();
    out.push([a, b].map((p) => [p[0] - O.x * r * 0.45, p[1] - O.y * r * 0.45, p[2] + s * r * 0.98]));
  }
  for (let i = 0; i < BEDS; i++) for (let k = 0; k < SLITS; k++) {
    const z = -0.55 - 0.23 * k, l = 0.03 + 0.05 * rnd(), s = k % 3 === 2 ? -1 : 1, w = inBed(z, 1) - 0.09, y = 0.545 + 0.02 * rnd(), x = bedX(i);
    out.push([[x + s * (w + 0.01), y, z + l], [x + s * w, y - 0.012, z - l]]);
  }
  for (let k = 0; k < HOURS; k++) { const m = (k + 1) / 8 * TAU - 0.02, r = k % 2 ? 0.31 : 0.335, c = Math.cos(m), s = Math.sin(m); out.push([[cx + c * 0.27, cy + s * 0.27, cz], [cx + c * r, cy + s * r, cz]]); }
  return out;
}

// one bed's shin band and its two arm claws, each rising from the bed's edges; y 0 is the bed's surface. The band clears a
// woman's shins, and by its height (frame) a skirt; the claws bend over her sleeves without touching them
const STRAP = [[1, 0], [0, 0.16], [-1, 0], [0, -0.16]];
function shinBand() {
  const z = HIP_Z - 0.36, w = inBed(z, 1);
  return sweep([[-w - 0.01, 0.08, z + 0.03], [-w + 0.02, 0.62, z + 0.02], [-w * 0.72, 0.93, z], [0, 1, z - 0.02], [w * 0.7, 0.95, z], [w - 0.02, 0.62, z + 0.03], [w + 0.01, 0.08, z + 0.02]], (t) => 0.05 + 0.03 * Math.abs(2 * t - 1) ** 3, { profile: STRAP, radial: 4, nseg: 8, q: 1, up: [0, 0, 1] });
}
function claws() {
  const z = HIP_Z + 0.52, w = inBed(z, 1);
  const claw = (s, dz) => sweep([[s * (w + 0.01), 0.06, z + dz], [s * (w + 0.015), 0.26, z + dz * 0.8], [s * (w - 0.05), 0.42, z + dz * 0.4], [s * (w - 0.2), 0.47, z], [s * (w - 0.31), 0.45, z - 0.02]], (t) => 0.055 * (1 - t) ** 0.7 + 0.006, { profile: STRAP, radial: 4, nseg: 4, q: 1, up: [0, 0, 1], cap: true });
  return merge([claw(-1, 0.05), claw(1, -0.03)]);
}

// one thread, from its tip (y 0) up to the spine (y 1), bowed along +x, its joints closest at the tip, which curls away from
// her. Metres across
function thread(q, w) {
  const g = filaments([[[0, 0, 0], [0, 0.5, 0], [0, 1, 0]]], { q, w }), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) ** 1.7; p.setXYZ(i, p.getX(i) + 0.1 * Math.exp(-y * 14) + 0.05 * Math.sin(Math.PI * Math.min(1, y * 1.1)), y, p.getZ(i) + 0.012 * Math.sin(y * 9)); }
  return g;
}
// a folded blanket: three folds, one on the other, round at one side; its middle at the origin, its underside at y 0
function blanket() {
  const P = [[-0.12, 0.012], [0.11, 0.0], [0.145, 0.035], [0.1, 0.062], [-0.1, 0.066], [-0.115, 0.09], [0.09, 0.105], [0.13, 0.13], [0.07, 0.155], [-0.13, 0.15], [-0.15, 0.08], [-0.12, 0.012]];
  return skin([-0.27, -0.09, 0.1, 0.26].map((x, k) => P.map(([z, y]) => [x + 0.012 * Math.sin(y * 60 + k), y * (k === 1 ? 1.06 : 1), z + 0.012 * (k % 2)])));
}

function shapes(g) {
  if (g.somThread) return;
  g.somThread = thread(0.31, 0.0105); g.somThreadFar = thread(0.1, 0.018);
  g.somSlit = sweep([[0, 0, 0], [0, 0.5, 0], [0, 1, 0]], 0.017, { radial: 3, nseg: 1, q: 1 });
  g.somBand = shinBand(); g.somClaws = claws(); g.somBlanket = blanket();
  // the hand: a long thin claw, its short counterweight and the knot it turns on
  g.somHand = merge([ribBand([[0, -0.09, 0], [0.014, 0.08, 0], [0, CLOCK_R * 0.84, 0]], 0.026, { q: 0.4, segs: 12, tip: 0.12, up: [0, 0, 1] }), boneKnot([0, 0, 0], 0.036, { q: 0.25, seed: 3 })]);
}

const CANOPY = '#a8c8ff';                                                  // (the panel's canopy colour as the hive has it)
const HEX = /^#[0-9a-f]{6}$/i, M = new THREE.Matrix4(), DIGIT = (w, i) => { const c = w.charCodeAt(i) - 48; return c >= 0 && c < 4 ? c : 0; };
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);
const lies = (dev, i) => !!(dev.slots && dev.slots[i]) || !!(dev.occ && dev.occ[i]);          // (herself, or the figure that stands for her from afar)
// how strongly the row shines from afar: the mean of its beds' threads (an empty bed all but dark)
function shine(dev) {
  const st = dev.st || {}, w = typeof st.stage === 'string' ? st.stage : '';
  let k = 0;
  for (let i = 0; i < BEDS; i++) k += dev.slots && !dev.occ ? 0.07 : dev.occ && dev.occ[i] ? DEPTH[DIGIT(w, i)] : 0.07;
  return k / BEDS * (1 - 0.7 * k01(+st.dim)) * k01(dev.glowK) * 1.4;
}
// how far she fills the bed: her length over a 1.67 m woman's, and what she wears below the waist (a skirt lies high)
function fitTo(D, e, out, i) {
  const m = e ? D._model(e) : null, k = m && m.s > 0 ? Math.min(1.2, Math.max(0.85, m.s / 0.0522)) : 1;
  out[i] = m && m.skirts && m.skirts.length ? 0.65 : 0.36; out[i + BEDS] = k;
}

const KIND = {
  tier: 'row', deck: 3, at: [-3, 1.4, -0.4],
  origin: [-3, BED_Y, HIP_Z],                                              // (the tile's g.ax names the middle of the four sleepers: N-5b)
  low: 0, far: true, batch: true,
  seats: [0, 1, 2, 3].map((i) => [bedX(i), BED_Y, HIP_Z, Math.PI]), pose: 'somnarium',
  standin: { on: 'doze', off: 'doze', night: 'doze', mix: [['dream', 0.3]] },
  demo: { st: { stage: '2031', dim: 0, warm: 0.6, sh: 0.35, wake: 0, cut: 0 }, st2: { stage: '2302', dim: 0.4, warm: 1, sh: 0.8, wake: 4, cut: 0 }, occ: 4 },
  reads: ['stage', 'dim', 'warm', 'sh', 'wake', 'cut'],
  budget: { draws: 7, drawsFar: 2, tris: 8000 }, lod: { crowd: 20 }, palette: CANOPY,
  view: [1.35, 8.2, 0.2, 0.95, 2.2], detail: [-1.0, 1.2, -0.1, 2.9, 0.45, 0.22], cam: [5.4, 1.9, -0.18],
  beacons: [[-3, 2.1, 0, 2.2, CANOPY, shine]],
  pick: [[-6.95, 0, -2.15, 0.95, 0.95, 0.72], [-7, 0.95, -0.6, 1, 3.6, 0.6]],
  service: { wake: ['guide', [-1.0, 1.0, 0.3], 'wand'], restart: ['crank', [-1.0, 1.42, 0.2]], _: ['tend', [-1.0, 1.4, 0.2]] },     // (at the clock and the beds beside it: the unit stands at (-1, 0, 1))
  sound: { r: 11, fn: 'somnarium' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], rnd = seeded(19);
    for (let i = 0; i < BEDS; i++) bed(i, q, bone, chitin, sinew);
    // the spine and its root
    const spine = backbone(CURVE, far ? 18 : 22, girth, outward, { radial: far ? 4 : 6, far, seed: 11 });
    chitin.push(spine.body); bone.push(spine.crest);
    chitin.push(sweep(ROOT, (t) => 0.1 + 0.035 * Math.sin(t * 31) * Math.sin(t * 17), { radial: far ? 3 : 4, nseg: far ? 8 : 16, q: 1 }));
    // where it dives into the floor it takes hold: claws to all sides, no two alike
    if (!far) for (const [t, sx] of [[0.012, 1], [0.988, -1]]) {
      const p = at(t);
      for (let k = 0; k < 5; k++) { const a = (k - 2) * 0.72 + 0.3 * (rnd() - 0.5), l = 0.26 + 0.22 * rnd(), cx = Math.cos(a) * sx * (k === 2 ? 0.35 : 1), cz = Math.sin(a); chitin.push(sweep([[p[0], 0.24 + 0.1 * rnd(), p[2]], [p[0] + cx * l * 0.5, 0.14, p[2] + cz * l * 0.55], [p[0] + cx * l * 0.75, -0.01, p[2] + cz * l * 1.25]], (u) => 0.062 - 0.05 * u, { radial: 3, nseg: 2, q: 1 })); }
    }
    // the long ribs to both sides of it, each its own length; one broken and bound
    RIBS.forEach(([x, reach, drop], i) => {
      if (far && i % 3 === 1) return;
      const a = at(over(x)), path = [a, [a[0] + 0.04, a[1] + 0.12, a[2] + reach * 0.32], [a[0] - 0.05, a[1] - drop * 0.24, a[2] + reach * 0.78], [a[0] + 0.03, a[1] - drop, a[2] + reach]];
      (i % 3 === 2 ? bone : chitin).push(sweep(path, (t) => 0.05 * (1 - t) ** 0.8 + 0.008, { radial: 3, nseg: far ? 4 : 7, q: 1 }));
      if (!far && i === 6) sinew.push(tendonWrap(path, 0.4, 0.55, 0.045, { q: 0.4, turns: 2, a0: i }));
    });
    // the clock: seven claw segments of uneven weight where eight were, one of them bound; two tendons hang it from the
    // spine, two uneven spokes carry the knot its hand turns on; its hours are slits of light
    const [cx, cy, cz] = CLOCK, hang = at(over(cx));
    if (far) bone.push(sweep(pathArc(CLOCK, CLOCK_R, 0.9, TAU + 0.15, 11, 'z'), 0.03, { radial: 3, nseg: 9, q: 1 }));
    else {
      for (let k = 0; k < 8; k++) {
        const a0 = k / 8 * TAU + 0.05, a1 = (k + 1) / 8 * TAU - (k === 4 ? 0.3 : 0.09);
        if (k) bone.push(sweep(pathArc(CLOCK, CLOCK_R + 0.012 * (k % 2), a0, a1, 4, 'z'), (t) => 0.036 - 0.024 * t + 0.006 * (k % 3), { radial: 3, nseg: 3, cap: true, q: 1 }));
      }
      sinew.push(tendonWrap(pathArc(CLOCK, CLOCK_R, 2.9, 3.5, 4, 'z'), 0, 1, 0.036, { q: 0.4, turns: 2 }));
      for (const [a, b] of [[1.95, 0.05], [4.4, -0.03]]) chitin.push(sweep([[cx + Math.cos(a) * CLOCK_R, cy + Math.sin(a) * CLOCK_R, cz], [cx + Math.cos(a) * 0.15 + b, cy + Math.sin(a) * 0.15, cz - 0.03], [cx, cy, cz - 0.02]], (t) => 0.013 + 0.012 * t, { radial: 3, nseg: 3, q: 1 }));
    }
    for (const s of [-1, 1]) sinew.push(sweep([[cx + s * 0.2, cy + 0.22, cz], [cx + s * 0.13, (cy + hang[1]) / 2 + 0.1, (cz + hang[2]) / 2], [hang[0] + s * 0.05, hang[1], hang[2]]], (t) => 0.014 + 0.02 * t * t, { radial: 3, nseg: 5, q: 1 }));
    return { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp), P = new THREE.Vector3(), X = new THREE.Vector3(), Z = new THREE.Vector3();
    shapes(S.g);
    v.fr = { uColor: new THREE.Color(CANOPY), uI: 0.01, uTime: dev.u.uTime }; v.want = new THREE.Color(CANOPY); v.hex = CANOPY;
    v.threads = D._inst(S.g.somThread, S.m.filament, v.fr, BEDS * N, v.grp, true);
    D._farGeo(v, v.threads, S.g.somThreadFar);
    v.bands = D._inst(S.g.somBand, S.m.sinew, dev.u, BEDS, near); v.claws = D._inst(S.g.somClaws, S.m.chitin, dev.u, BEDS, near);
    v.blankets = D._inst(S.g.somBlanket, S.m.sinew, dev.u, BEDS, near);
    // each thread: its root on the spine, the way it leans at the ring (top, dir)
    v.top = new Float64Array(BEDS * N * 3); v.dir = new Float64Array(BEDS * N * 2);
    for (let i = 0; i < BEDS; i++) {
      const mid = over(bedX(i)), len = CURVE.getLength();
      for (let k = 0; k < N; k++) {
        const j = i * N + k, a = k / N * TAU + 0.35 * Math.sin(k * 5.1 + i), c = Math.cos(a), s = Math.sin(a), p = CURVE.getPointAt(mid - c * SPREAD * (0.75 + 0.25 * Math.sin(k * 3.3 + i)) / len);
        v.top[j * 3] = p.x; v.top[j * 3 + 1] = p.y - 0.05; v.top[j * 3 + 2] = p.z + s * 0.1; v.dir[j * 2] = c; v.dir[j * 2 + 1] = s;
        v.threads.setMatrixAt(j, M.set(c, 0, -s, p.x, 0, 1, 0, p.y, s, 0, c, p.z, 0, 0, 0, 1));
      }
      v.bands.setMatrixAt(i, M.makeTranslation(bedX(i), BED_Y, 0)); v.claws.setMatrixAt(i, M); v.blankets.setMatrixAt(i, M.makeTranslation(bedX(i), 0.6, -1.5));
    }
    v.mat = v.threads.instanceMatrix.array; v.col = v.threads.instanceColor.array; v.bmat = v.bands.instanceMatrix.array; v.cmat = v.claws.instanceMatrix.array; v.kmat = v.blankets.instanceMatrix.array;
    const list = slits();
    v.warm = { uColor: v.fr.uColor, uI: 0.01 }; v.lamps = D._inst(S.g.somSlit, S.m.glow, v.warm, list.length, v.grp, true);        // (of the threads' own colour)
    list.forEach(([a, b], j) => { P.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); X.set(P.y, P.z, P.x).cross(P).normalize(); Z.crossVectors(X, P).normalize(); v.lamps.setMatrixAt(j, M.set(X.x, P.x, Z.x, a[0], X.y, P.y, Z.y, a[1], X.z, P.z, Z.z, a[2], 0, 0, 0, 1)); });
    v.lamps.instanceMatrix.needsUpdate = true; v.lcol = v.lamps.instanceColor.array;
    v.hand = D._mesh(S.g.somHand, S.m.bone, dev.u, near);
    v.hand.position.set(CLOCK[0], CLOCK[1], CLOCK[2] + 0.03);
    v.lit = new Float64Array(BEDS).fill(0.1); v.up = new Float64Array(BEDS); v.nod = new Float64Array(2);      // (nod: the hand's angle, and how dead it hangs)
    v.fit = new Float64Array(BEDS * 2); v.arch = new Float64Array(BEDS).fill(0.65); v.chime = new Float64Array(1);      // (fit: the height over her legs, her length; arch: that height, eased)
    // the night's traffic, bed by bed: where its climb stands (0..1), how much climbs, what reaches it from the one before, how high
    // its crown is drawn, how warm (woken) and how uneasy (awake) it burns, how much of a blanket's way to the rail is made
    v.cyc = new Float64Array(BEDS); v.amp = new Float64Array(BEDS); v.got = new Float64Array(BEDS); v.high = new Float64Array(BEDS).fill(0.9);
    v.hot = new Float64Array(BEDS); v.ill = new Float64Array(BEDS); v.fold = new Float64Array(BEDS); v.T = new Float64Array(1);
    v.way = new Float64Array(BEDS + 1); for (let i = 0; i < BEDS; i++) { v.cyc[i] = (i * 0.37 + (dev.seed % 7) * 0.11) % 1; v.way[i] = over(bedX(i)); } v.way[BEDS] = 1.04;
    v.run = new Float64Array(LAMPS); v.seen = new Float64Array(BEDS * N); v.glim = new Float64Array(LAMPS + BEDS).fill(0.05);      // (run: what the spine is to show; seen, glim: what threads, lamps and beds do show, at most STEP a frame nearer)
    v.who = new Array(BEDS).fill(null); v.see = 0;
    for (let i = 0; i < BEDS; i++) fitTo(D, null, v.fit, i);
  },

  frame(D, dev, v, f) {
    const st = dev.st, dt = f.dt, live = st.on !== false ? k01(dev.pw * 5) : 0, run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK, dim = k01(+st.dim), warm = k01(+st.warm);
    pulseStep(dev, 0.1 * live, f);                                         // (no power, or stopped: nothing breathes, the threads hang still)
    const word = typeof st.stage === 'string' ? st.stage : '', wake = st.wake | 0, ez = 1 - Math.exp(-dt * 0.7), slow = 1 - Math.exp(-dt * 0.9);
    // the Looks' two: the colour of the threads (it turns, it never jumps), how far they sway
    const hex = dev.cfg.canopy, sway = Number.isFinite(dev.cfg.sway) ? k01(dev.cfg.sway) : 0.5;
    if (hex !== v.hex) { v.hex = hex; v.want.set(typeof hex === 'string' && HEX.test(hex) ? hex : CANOPY); }
    v.fr.uColor.lerp(v.want, 1 - Math.exp(-dt * 1.5));
    v.T[0] += dt * run;
    const T = v.T[0], shade = (1 - 0.7 * dim) * (0.12 + 0.88 * run);
    for (let k = 0; k < LAMPS; k++) v.run[k] = 0;
    for (let i = 0; i < BEDS; i++) v.got[i] *= Math.exp(-dt * 0.5);
    // the crowns, and what climbs from them
    for (let i = 0; i < BEDS; i++) {
      const e = lies(dev, i) ? 1 : 0, w = e && (wake >> i & 1) ? 1 : 0, g = e && !w ? DIGIT(word, i) : 0, up = e && !w && g === 0 ? 1 : 0;
      v.lit[i] += ((e ? (w ? 0.75 : DEPTH[g]) : 0.045) * shade - v.lit[i]) * ez;
      v.amp[i] += ((e && !w ? CLIMB[g] : 0) - v.amp[i]) * ez; v.hot[i] += (w - v.hot[i]) * slow; v.ill[i] += (up - v.ill[i]) * slow;
      v.high[i] += ((e ? (w ? 0.5 : up ? 0.12 : 0) : 0.72) - v.high[i]) * slow;
      v.cyc[i] += dt * run * PACE[g]; if (v.cyc[i] >= 1) v.cyc[i] -= 1;
      // to whom it runs: the next sleeper along the spine, past the empty beds; from the last one into the floor
      let to = i + 1; while (to < BEDS && !lies(dev, to)) to++;
      const c = v.cyc[i], go = (c - 0.5) * 2, strong = v.amp[i] * shade;
      if (go > 0) { const x = v.way[i] + (v.way[to] - v.way[i]) * go; for (let k = 0; k < LAMPS; k++) { const d = ((k + 0.5) / LAMPS - x) * 16; if (d > -1 && d < 1) v.run[k] += (1 - d * d) * (1 - d * d) * strong * Math.min(1, go * 8, (1 - go) * 8 + (to < BEDS ? 0.4 : 0)); } }
      if (to < BEDS && go > 0.86) v.got[to] += (strong - v.got[to]) * (1 - Math.exp(-dt * 2.2));
      const high = v.high[i], hot = v.hot[i], ill = v.ill[i], L = v.lit[i], x0 = bedX(i), s = 0.012 * Math.sin(dev.ph - i * TAU / 4), dx = 0.05 * sway * Math.sin(dev.ph * 0.7 - i * 0.9), dz = 0.03 * sway * Math.sin(dev.ph * 0.5 - i * 1.3);
      for (let k = 0; k < N; k++) {
        const j = i * N + k, m = j * 16, tx = v.top[j * 3], ty = v.top[j * 3 + 1], tz = v.top[j * 3 + 2], q = (c - 0.48 * k / N) / 0.2;
        const climb = q > 0 && q < 1 ? 4 * q * (1 - q) : 0, b = L * (0.62 + 0.1 * Math.sin(dev.ph + k * 1.9)) + 0.75 * climb * strong + 0.35 * v.got[i] + ill * L * 0.55 * Math.sin(T * 3.3 + k * 2.4) * Math.sin(T * 1.1 + k) - v.seen[j];
        v.seen[j] += inch(b);
        const B = v.seen[j];
        v.col[j * 3] = B * (1 + 0.5 * hot - 0.25 * ill); v.col[j * 3 + 1] = B * (1 + 0.02 * hot - 0.2 * ill); v.col[j * 3 + 2] = B * (1 - 0.55 * hot);
        // its tip on the ring over her brow; drawn up, nearer to its root, and closer in
        const r = RING * (1 - 0.35 * high), by = BROW[1] + NEAR + s + FALL[k] + (ty - BROW[1] - NEAR) * high, bx = x0 + BROW[0] + v.dir[j * 2] * r + dx, bz = BROW[2] + v.dir[j * 2 + 1] * r + dz;
        v.mat[m + 4] = tx - bx; v.mat[m + 5] = ty - by; v.mat[m + 6] = tz - bz; v.mat[m + 12] = bx; v.mat[m + 13] = by; v.mat[m + 14] = bz;
      }
    }
    v.threads.instanceMatrix.needsUpdate = true; v.threads.instanceColor.needsUpdate = true;
    v.fr.uI += inch(1.6 * lit - v.fr.uI);
    // the slits: what runs along the spine, over a glimmer; the warmth, low under an empty bed; the hours
    v.warm.uI += inch(lit - v.warm.uI);
    let j = 0;
    for (let k = 0; k < LAMPS; k++) { const b = 0.2 * shade + 0.95 * v.run[k] - v.glim[k]; v.glim[k] += inch(b); v.lcol[j++] = v.glim[k]; v.lcol[j++] = v.glim[k]; v.lcol[j++] = v.glim[k]; }
    for (let i = 0; i < BEDS; i++) { const b = (0.2 + 0.42 * warm) * (1 - 0.4 * dim) * (0.45 + 0.55 * k01((0.72 - v.high[i]) * 4)) - v.glim[LAMPS + i], n = LAMPS + i; v.glim[n] += inch(b); for (let k = 0; k < SLITS * 3; k++) v.lcol[j++] = v.glim[n]; }
    for (let k = 0; k < HOURS * 3; k++) v.lcol[j++] = 0.4;
    v.lamps.instanceColor.needsUpdate = true;
    if (!f.full) return;
    // the bands: down over a sleeper, as high as she needs; raised when she is woken, laid back when the bed is empty
    v.see = (v.see + 1) % (BEDS * 8);                                       // (one bed measured every eighth frame: she may dress otherwise)
    for (let i = 0; i < BEDS; i++) {
      const e = dev.slots[i], in_ = lies(dev, i);
      if (e !== v.who[i] || v.see === i * 8) { if (e !== v.who[i] && e) v.arch[i] = 0.65; v.who[i] = e; fitTo(D, e, v.fit, i); }
      const open = !in_ || (wake >> i & 1) ? 1 : 0;
      v.up[i] += (open - v.up[i]) * (1 - Math.exp(-dt * 1.6));
      v.arch[i] += (v.fit[i] - v.arch[i]) * (1 - Math.exp(-dt * (v.fit[i] > v.arch[i] ? 30 : 0.9)));
      const u = v.up[i], j = i * 16, k = v.fit[i + BEDS];
      v.bmat[j + 5] = v.arch[i] * k * (1 + (in_ ? 0.45 : -0.7) * u); v.bmat[j + 9] = (in_ ? -0.18 : -0.3) * u;                  // (and leans back toward her feet)
      v.cmat[j] = 1 + 0.12 * u; v.cmat[j + 5] = (1 + (in_ ? 0.5 : -0.55) * u) * k;
      // the blanket: folded on the pad of a bed that waits; for a sleeper it is pushed down over the foot end, past her feet
      v.fold[i] += ((in_ ? 1 : 0) - v.fold[i]) * (1 - Math.exp(-dt * 3));
      v.kmat[j + 5] = 1 - 0.45 * v.fold[i]; v.kmat[j] = 1 - 0.22 * v.fold[i]; v.kmat[j + 13] = 0.59 + 0.02 * v.fold[i]; v.kmat[j + 14] = -1.45 - 0.57 * v.fold[i];
    }
    v.bands.instanceMatrix.needsUpdate = true; v.claws.instanceMatrix.needsUpdate = true; v.blankets.instanceMatrix.needsUpdate = true;
    // the clock's hand creeps with the shift, clockwise to one who stands at the row's head. Cut, it drops at once to where
    // its own weight takes it, and stays there
    v.nod[1] += ((st.cut ? 1 : 0) - v.nod[1]) * (1 - Math.exp(-dt * 2.5));
    let d = k01(+st.sh) * TAU - v.nod[0]; d -= TAU * Math.round(d / TAU);
    v.nod[0] += d * (1 - Math.exp(-dt * 0.9));
    v.hand.rotation.z = -v.nod[0] - v.nod[1] * (Math.PI + 0.12 - v.nod[0]) + 0.006 * run * (1 - v.nod[1]) * Math.sin(dev.ph * 5);
  },

  // whom she whispers to: the nearer of her neighbours who lies awake (+1 the next bed, -1 the one before, 0 nobody)
  hx(D, dev, v, s, out) {
    const w = typeof dev.st.stage === 'string' ? dev.st.stage : '', pair = s % 2 ? -1 : 1;
    const up = (i) => i >= 0 && i < BEDS && dev.slots[i] && DIGIT(w, i) === 0;
    out.nb = up(s + pair) ? pair : up(s - pair) ? -pair : 0;
  },
};
export default KIND;

// Its voice: the breath of the ward, and every half minute or so one thread touches another.
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 58 + dev.seed % 4; lp.type = 'lowpass'; lp.frequency.value = 180;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain] };
  }
  const mur = dev.cfg && Number.isFinite(dev.cfg.murmur) ? dev.cfg.murmur : 0.5;
  dev.snd.gain.gain.setTargetAtTime(0.05 * k * mur * (0.7 + 0.3 * Math.sin(dev.ph)), c.currentTime, 0.4);
  if (!v) return;
  v.chime[0] += f.dt;
  if (v.chime[0] > 21 + (dev.seed % 17)) { v.chime[0] = 0; const e = au.vol.effects; if (e > 0.01) au._burst(3100, 0.05, 0.025 * k * mur / e, 14); }
}

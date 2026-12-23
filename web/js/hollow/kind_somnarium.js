// The Somnarium (docs/hollow-kinds/somnarium.md; WP-D2.2, CLIENT 6.28): one long backbone that lies along the floor of the
// ward, rears up between the last two beds and bends back over the whole row. Out of its floor length grow the four beds,
// each a trough of ribs on a keel; from its upper length hang fine glass threads over the sleepers. A limb of the same
// bone reaches over the end bed, a root of it runs under that one. Between the first two beds hangs the hive's shift clock.
//
// WHAT EACH PART SHOWS: the threads over a bed - st.stage of that bed, st.dim and the deck's power (their colour and sway
// are the panel's Looks); the bands of a bed - is she held, is she woken (st.wake lifts them); the clock's hand - st.sh,
// and st.cut drops it dead; the slits of light under the beds - st.warm.
//
// The beds stand two metres apart along the device's left (hive2/deck3.sleep_rock), heads toward +z; the stand cell is
// behind the heads of the first two (-1, 0, 1), so nothing roots there. No thread comes within half a metre of a face.
// Every bed is measured for women of 1.50 to 1.92 m in any clothes (check_fit.py): heads and arms never meet the machine.
import * as THREE from 'three';
import { sweep, merge, ribBand, boneKnot, tendonWrap, filaments, pathArc, seeded } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

const BEDS = 4, PITCH = 2, BED_Y = 0.62, HIP_Z = -0.876;                     // (HIP_Z: dev_somnarium.body_at, a 1.67 m woman)
const bedX = (i) => -PITCH * i;
const V = (p) => new THREE.Vector3(p[0], p[1], p[2]), curveOf = (path) => { const c = new THREE.CatmullRomCurve3(path.map(V), false, 'centripetal'); c.arcLengthDivisions = 400; return c; };
// THE BACKBONE, from the claw it ends in on the floor to the claw it ends in over the first bed; each point with the way
// its crest looks (up along the floor and over the row, backward where it rears)
const SPINE = [[0.98, 0.0, -0.24], [0.3, 0.09, -0.46], [-1, 0.12, -0.54], [-2.4, 0.1, -0.44], [-3.8, 0.12, -0.52], [-4.62, 0.14, -0.22], [-5.1, 0.36, 0.34],
  [-5.27, 0.95, 0.62], [-5.04, 1.62, 0.5], [-4.25, 2.18, 0.16], [-2.75, 2.45, -0.1], [-1.1, 2.4, -0.18], [0.3, 2.14, -0.28], [0.74, 1.86, -0.34]];
const LIMB = [[-5.2, 1.3, 0.6], [-5.34, 1.84, 0.4], [-5.8, 2.2, 0.02], [-6.5, 2.1, -0.3], [-6.78, 1.86, -0.4]];
const ROOT = [[-4.7, 0.13, -0.14], [-5.3, 0.12, -0.46], [-6, 0.12, -0.54], [-6.62, 0.08, -0.4], [-7.0, 0.0, -0.18]];
const CURVE = curveOf(SPINE), SIDE = curveOf(LIMB), UNDER = curveOf(ROOT);
const at = (t) => CURVE.getPointAt(t).toArray();
// where the backbone passes over x (its upper reach) and under it (its lower)
const seek = (x, a, b, sg) => { for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if ((CURVE.getPointAt(m).x - x) * sg < 0) a = m; else b = m; } return (a + b) / 2; };
const over = (x) => seek(x, 0.62, 1, 1), REAR = 0.5;                       // (REAR: about where it rears)
const CLOCK = [-1.0, 1.7, 0.1], CLOCK_R = 0.3;
const RIBS = [[-4.4, 1.3, 0.0], [-3.55, 0.8, -0.12], [-2.45, 1.26, 0.06], [-1.55, 0.7, -0.05], [-0.35, 1.15, 0.1], [-5.95, 0.95, 0.04]];     // x, reach, drop
// the stretch each bed's threads hang from: its two ends on the backbone, and its middle
const span = (c, a, b) => { const p = c.getPointAt(a), q = c.getPointAt(b), m = c.getPointAt((a + b) / 2); return { p, q, m: [(p.x + q.x) / 2, (p.y + q.y + 2 * m.y) / 4 - 0.03, (p.z + q.z) / 2] }; };
const SPAN = [span(CURVE, over(-0.95), over(0.6)), span(CURVE, over(-3.0), over(-1.1)), span(CURVE, over(-4.8), over(-3.1)), span(SIDE, 0.95, 0.42)];
const DEPTH = [0.16, 0.45, 1.0, 0.68];                                     // the light over a bed by its sleeper's stage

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
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const girth = (t) => 0.02 + 0.115 * smooth(0, 0.09, t) + 0.06 * Math.exp(-(((t - 0.47) / 0.07) ** 2)) - 0.035 * smooth(0.55, 0.8, t) - 0.09 * smooth(0.86, 1, t);
const lookBack = (t, out) => { const k = Math.exp(-(((t - REAR - 0.02) / 0.075) ** 4)); return out.set(-0.35 * k, 1 - k, k); };

// THE BED, station by station from behind her head to past her toes: z, half its width, the height of its edge, and of its
// floor under her middle. Her head (0.29 m deep and 0.43 to a side in the tallest) hangs in the deep end
const BED = [[0.74, 0.14, 0.62, 0.5], [0.62, 0.46, 0.68, 0.25], [0.34, 0.61, 0.72, 0.245], [0.0, 0.655, 0.735, 0.255], [-0.285, 0.67, 0.735, 0.29], [-0.345, 0.665, 0.735, 0.575], [-0.7, 0.665, 0.73, 0.585], [-1.1, 0.62, 0.72, 0.585], [-1.45, 0.58, 0.7, 0.575], [-1.7, 0.38, 0.68, 0.57], [-1.84, 0.06, 0.7, 0.66]];
const KEEL = [[0.76, 0.6], [0.6, 0.215], [0.2, 0.18], [-0.25, 0.22], [-0.5, 0.42], [-1.1, 0.49], [-1.6, 0.5], [-1.88, 0.68]];         // z, height
const inBed = (z, c) => { let i = 0; while (i < BED.length - 2 && BED[i + 1][0] > z) i++; const a = BED[i], b = BED[i + 1], f = (a[0] - z) / (a[0] - b[0]); return a[c] + (b[c] - a[c]) * f; };
const inKeel = (z) => { let i = 0; while (i < KEEL.length - 2 && KEEL[i + 1][0] > z) i++; const a = KEEL[i], b = KEEL[i + 1]; return a[1] + (b[1] - a[1]) * (a[0] - z) / (a[0] - b[0]); };

function bed(i, q, bone, chitin, sinew) {
  const x = bedX(i), rnd = seeded(40 + i), far = q < 0.7, foot = i < 3 ? CURVE.getPointAt(seek(x, 0, 0.42, -1)) : UNDER.getPointAt(0.55), lift = [];
  for (let k = 0; k < BED.length * 2; k++) lift.push(k % BED.length > 0 && k % BED.length < BED.length - 1 ? 0.045 * rnd() : 0);
  const edge = (k, s) => BED[k][2] + lift[s > 0 ? k : k + BED.length];
  // the hide she lies on: laced from edge to edge, a trough, and under it, a little lower, a dark shell
  const across = far ? [-1, -0.6, 0.6, 1] : [-1, -0.84, -0.45, 0.45, 0.84, 1], st = far ? [0, 2, 4, 5, 7, 10] : BED.map((_, k) => k);
  const sheet = (dy, across, st) => st.map((k) => across.map((u) => { const [z, w, , lo] = BED[k], e = edge(k, u), deep = 6; return [x + u * w * (0.985 + (k % 2 ? 0.03 : 0)), lo + (e - 0.015 - lo) * Math.abs(u) ** deep + dy * (lo < 0.5 ? 1 : 3), z]; }));
  sinew.push(skin(sheet(0, across, st).map((r) => r.slice().reverse())));
  chitin.push(skin(sheet(-0.022, [-1, -0.6, 0.6, 1], far ? [0, 3, 5, 10] : [0, 1, 3, 5, 7, 9, 10])));
  // its two edges of pale bone, no two alike, meeting behind her head and past her feet
  for (const s of [-1, 1]) bone.push(sweep(BED.map((b, k) => [x + s * (b[1] + 0.012), edge(k, s), b[0]]), (t) => (0.014 + 0.012 * rnd()) * (0.75 + 0.5 * Math.sin(Math.PI * t)), { radial: 3, nseg: far ? 6 : 12, cap: true, q: 1 }));
  // the keel: one dark timber of horn from end to end, curling up into a claw at both
  chitin.push(sweep(KEEL.map(([z, y]) => [x + 0.02 * (rnd() - 0.5), y - 0.02, z]), (t) => 0.018 + 0.05 * Math.sin(Math.PI * t) ** 0.7, { radial: 4, nseg: far ? 6 : 9, cap: true, q: 1 }));
  // it stands on a root that swells out of the backbone
  chitin.push(sweep([[foot.x + 0.12, 0.04, foot.z + 0.02], [x + 0.05, 0.16, foot.z], [x, 0.3, foot.z + 0.03], [x, 0.44, -0.55]], (t) => 0.21 - 0.25 * t + 0.14 * t * t, { radial: far ? 5 : 6, nseg: far ? 3 : 4, q: 1 }));
  // the ribs, from the keel round to the edges: dark, uneven, one of each bed pale
  const pale = 1 + i % 3;
  [0.36, -0.06, -0.5, -0.96, -1.4].forEach((z0, k) => {
    if (far && k % 2) return;
    const z = z0 + 0.09 * (rnd() - 0.5), w = inBed(z, 1), e = inBed(z, 2), y0 = inKeel(z), lo = inBed(z, 3), d = 0.06 * (rnd() - 0.5);
    const on = (u, g) => [x + u * w, lo + (e - lo) * Math.abs(u) ** 6 - g, z + d * u];                    // (on the shell, g under it)
    const path = [[x - w - 0.035, e + 0.03 + 0.12 * rnd(), z - d], on(-0.97, 0.035), on(-0.84, 0.045), on(-0.45, 0.05), [x, y0 - 0.01, z], on(0.45, 0.05), on(0.84, 0.045), on(0.97, 0.035), [x + w + 0.035, e + 0.03 + 0.12 * rnd(), z + d]];
    (k === pale ? bone : chitin).push(sweep(path, (t) => 0.008 + 0.028 * Math.sin(Math.PI * t), { radial: 3, nseg: far ? 6 : 8, cap: true, q: 1 }));
  });
}

// the small lights: the warmth, short slits between the ribs under a bed's edge, uneven in length and place; and the
// clock's hours, a slit where two of its segments meet
function slits() {
  const out = [], [cx, cy, cz] = CLOCK, rnd = seeded(23);
  for (let i = 0; i < BEDS; i++) for (let k = 0; k < 6; k++) {
    const z = -0.42 - 0.21 * k + 0.06 * rnd(), l = 0.03 + 0.07 * rnd(), s = k % 3 === 2 ? -1 : 1, w = inBed(z, 1) - 0.035, y = 0.6 + 0.03 * rnd(), x = bedX(i);
    out.push(sweep([[x + s * (w + 0.01), y, z + l], [x + s * w, y - 0.012, z - l]], 0.007, { radial: 3, nseg: 1, q: 1 }));
  }
  for (let k = 0; k < 8; k++) { const m = (k + 1) / 8 * TAU - 0.02, r = k % 2 ? 0.31 : 0.335, c = Math.cos(m), s = Math.sin(m); out.push(sweep([[cx + c * 0.27, cy + s * 0.27, cz], [cx + c * r, cy + s * r, cz]], 0.006, { radial: 3, nseg: 1, q: 1 })); }
  return merge(out);
}

// one bed's shin band and its two arm claws, each rising from the bed's edges; y 0 is the bed's surface. The band clears a
// woman's shins, and by its height (frame) a skirt; the claws bend over her sleeves without touching them
const STRAP = [[1, 0], [0, 0.16], [-1, 0], [0, -0.16]];
function shinBand() {
  const z = HIP_Z - 0.36, w = inBed(z, 1);
  return sweep([[-w - 0.01, 0.08, z + 0.03], [-w + 0.02, 0.62, z + 0.02], [-w * 0.72, 0.93, z], [0, 1, z - 0.02], [w * 0.7, 0.95, z], [w - 0.02, 0.62, z + 0.03], [w + 0.01, 0.08, z + 0.02]], (t) => 0.05 + 0.03 * Math.abs(2 * t - 1) ** 3, { profile: STRAP, radial: 4, nseg: 10, q: 1, up: [0, 0, 1] });
}
function claws() {
  const z = HIP_Z + 0.52, w = inBed(z, 1);
  const claw = (s, dz) => sweep([[s * (w + 0.01), 0.06, z + dz], [s * (w + 0.015), 0.26, z + dz * 0.8], [s * (w - 0.05), 0.42, z + dz * 0.4], [s * (w - 0.2), 0.47, z], [s * (w - 0.31), 0.45, z - 0.02]], (t) => 0.055 * (1 - t) ** 0.7 + 0.006, { profile: STRAP, radial: 4, nseg: 5, q: 1, up: [0, 0, 1], cap: true });
  return merge([claw(-1, 0.05), claw(1, -0.03)]);
}

// one bed's threads, hanging from y 0: a deep fringe, longer at its middle, every thread its own length and lean
function fringe(q) {
  const rnd = seeded(77), n = q < 0.7 ? 14 : 22, paths = [];
  for (let k = 0; k < n; k++) {
    const x = -1 + 2 * (k + 0.2 + 0.6 * rnd()) / n, z = -0.12 + (rnd() - 0.5) * 0.44, L = 0.34 + 0.16 * Math.cos(x * 1.9) + 0.16 * rnd();
    paths.push([[x, 0, z * 0.25], [x + 0.03 * (rnd() - 0.5), -L * 0.45, z * 0.8], [x + 0.08 * (rnd() - 0.5), -L, z]]);
  }
  return filaments(paths, { q: 0.2, w: q < 0.7 ? 0.016 : 0.008 });
}

function shapes(g) {
  if (g.somFringe) return;
  g.somFringe = fringe(1); g.somFringeFar = fringe(0.45); g.somBand = shinBand(); g.somClaws = claws(); g.somSlits = slits();
  // the hand: a long thin claw, its short counterweight and the knot it turns on
  g.somHand = merge([ribBand([[0, -0.09, 0], [0.014, 0.08, 0], [0, CLOCK_R * 0.84, 0]], 0.026, { q: 0.5, segs: 16, tip: 0.12, up: [0, 0, 1] }), boneKnot([0, 0, 0], 0.036, { q: 0.35, seed: 3 })]);
}

const CANOPY = '#a8c8ff';                                                  // (the panel's canopy colour as the hive has it)
const HEX = /^#[0-9a-f]{6}$/i, M = new THREE.Matrix4(), DIGIT = (w, i) => { const c = w.charCodeAt(i) - 48; return c >= 0 && c < 4 ? c : 0; };
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);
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
  out[i] = m && m.skirts && m.skirts.length ? 0.52 : 0.36; out[i + BEDS] = k;
}

const KIND = {
  tier: 'row', deck: 3, at: [-3, 1.2, -0.4],
  origin: [-3, BED_Y, HIP_Z],                                              // (the tile's g.ax names the middle of the four sleepers: N-5b)
  low: 0, far: true, batch: true,
  seats: [0, 1, 2, 3].map((i) => [bedX(i), BED_Y, HIP_Z, Math.PI]), pose: 'somnarium',
  standin: { on: 'doze', off: 'doze', night: 'doze', mix: [['dream', 0.3]] },
  demo: { st: { stage: '2131', dim: 0, warm: 0.6, sh: 0.35, wake: 0, cut: 0 }, st2: { stage: '2302', dim: 0.4, warm: 1, sh: 0.8, wake: 4, cut: 0 }, occ: 4 },
  reads: ['stage', 'dim', 'warm', 'sh', 'wake', 'cut'],
  budget: { draws: 7, drawsFar: 2, tris: 8000 }, lod: { crowd: 20 }, palette: CANOPY,
  view: [1.0, 7.4, 0.24, 0.95, 2.2], detail: [-1.0, 1.2, -0.1, 2.9, 0.45, 0.22], cam: [5.4, 1.9, -0.18],
  beacons: [[-3, 1.9, -0.2, 2.2, CANOPY, shine]],
  pick: [[-6.95, 0, -1.85, 0.95, 0.85, 0.72], [-6.8, 0.85, -0.7, 0.8, 2.65, 0.8]],
  service: { wake: ['guide', [-1.0, 1.0, 0.3], 'wand'], restart: ['crank', [-1.0, 1.42, 0.2]], _: ['tend', [-1.0, 1.4, 0.2]] },     // (at the clock and the beds beside it: the unit stands at (-1, 0, 1))
  sound: { r: 11, fn: 'somnarium' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [];
    for (let i = 0; i < BEDS; i++) bed(i, q, bone, chitin, sinew);
    // the backbone, its limb over the end bed and its root under it
    const spine = backbone(CURVE, far ? 22 : 30, girth, lookBack, { radial: far ? 4 : 6, far, seed: 11 });
    const limb = backbone(SIDE, far ? 4 : 5, (t) => 0.085 - 0.07 * t, (t, out) => out.set(0, 1 - 0.7 * Math.max(0, 0.4 - t), 0.6 * Math.max(0, 0.5 - t)), { radial: far ? 4 : 6, far, seed: 12 });
    const root = backbone(UNDER, far ? 4 : 6, (t) => 0.13 - 0.11 * t * t, (t, out) => out.set(0, 1, 0), { radial: far ? 4 : 6, far, seed: 13 });
    for (const p of [spine, limb, root]) { chitin.push(p.body); bone.push(p.crest); }
    // feet of the backbone: claws that take hold of the floor to both sides, no two alike
    const rnd = seeded(19);
    if (!far) for (let k = 0; k < 10; k++) {
      const c = k < 8 ? CURVE : UNDER, t = k < 8 ? 0.05 + 0.045 * k + 0.014 * rnd() : 0.42 + 0.26 * (k - 8), p = c.getPointAt(t), s = k % 2 ? 1 : -1, l = 0.24 + 0.2 * rnd(), d = 0.24 * (rnd() - 0.5);
      if (Math.abs(p.z) > 0.3) chitin.push(sweep([[p.x, 0.12, p.z], [p.x + d * 0.3, 0.13, p.z + s * l * 0.55], [p.x + d, -0.01, p.z + s * l]], (u) => 0.05 - 0.042 * u, { radial: 3, nseg: 3, cap: true, q: 1 }));
    }
    // a second hold, grown out of the floor length between the middle beds, so that the long reach is carried
    const top = at(over(-3.35)), low = at(seek(-3.0, 0, 0.42, -1));
    chitin.push(sweep([[low[0], 0.05, low[2]], [-2.96, 0.5, -0.12], [-3.08, 1.3, 0.24], [-3.24, 2.0, 0.12], top], (t) => 0.036 + 0.1 * Math.exp(-t * 12) + 0.045 * Math.exp((t - 1) * 9) + 0.008 * Math.sin(t * 19), { radial: far ? 4 : 5, nseg: far ? 5 : 10, q: 1 }));
    // the ribs: from the backbone forward over the row, each its own length, two short and bound
    RIBS.forEach(([x, reach, drop], i) => {
      const a = x < -5 ? SIDE.getPointAt(0.55).toArray() : at(over(x)), path = [a, [a[0] + 0.05, a[1] + 0.13, a[2] - reach * 0.4], [a[0] - 0.04, a[1] + 0.02 - drop, a[2] - reach * 0.8], [a[0], a[1] - 0.2 - drop, a[2] - reach]];
      (i % 2 || i === 2 ? chitin : bone).push(ribBand(path, 0.042 - 0.004 * (i % 3), { q: far ? 0.3 : 0.5, segs: far ? 6 : 12, radial: 4, tip: 0.18, keelSide: i % 2 ? 1 : -1 }));
      if (!far && i % 2) sinew.push(tendonWrap(path, 0.02, 0.12, 0.045, { q: 0.4, turns: 1.6, a0: i }));
    });
    // the clock: seven claw segments of uneven weight where eight were, one of them bound; two tendons hang it from the
    // backbone, two uneven spokes carry the knot its hand turns on; its hours are slits of light
    const [cx, cy, cz] = CLOCK, hang = at(over(cx));
    if (far) bone.push(sweep(pathArc(CLOCK, CLOCK_R, 0.9, TAU + 0.15, 11, 'z'), 0.03, { radial: 3, nseg: 11, q: 1 }));
    else {
      for (let k = 0; k < 8; k++) {
        const a0 = k / 8 * TAU + 0.05, a1 = (k + 1) / 8 * TAU - (k === 4 ? 0.3 : 0.09);
        if (k) bone.push(sweep(pathArc(CLOCK, CLOCK_R + 0.012 * (k % 2), a0, a1, 4, 'z'), (t) => 0.036 - 0.024 * t + 0.006 * (k % 3), { radial: 4, nseg: 3, cap: true, q: 1 }));
      }
      sinew.push(tendonWrap(pathArc(CLOCK, CLOCK_R, 2.9, 3.5, 4, 'z'), 0, 1, 0.036, { q: 0.4, turns: 2.4 }));
      for (const [a, b] of [[1.95, 0.05], [4.4, -0.03]]) chitin.push(sweep([[cx + Math.cos(a) * CLOCK_R, cy + Math.sin(a) * CLOCK_R, cz], [cx + Math.cos(a) * 0.15 + b, cy + Math.sin(a) * 0.15, cz - 0.03], [cx, cy, cz - 0.02]], (t) => 0.013 + 0.012 * t, { radial: 4, nseg: 4, q: 1 }));
    }
    for (const s of [-1, 1]) sinew.push(sweep([[cx + s * 0.2, cy + 0.22, cz], [cx + s * 0.13, (cy + hang[1]) / 2 + 0.1, (cz + hang[2]) / 2], [hang[0] + s * 0.05, hang[1], hang[2]]], (t) => 0.014 + 0.02 * t * t, { radial: 4, nseg: 5, q: 1 }));
    return { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.fr = { uColor: new THREE.Color(CANOPY), uI: 0.01, uTime: dev.u.uTime }; v.want = new THREE.Color(CANOPY); v.hex = CANOPY;
    v.fringe = D._inst(S.g.somFringe, S.m.filament, v.fr, BEDS, v.grp, true);
    D._farGeo(v, v.fringe, S.g.somFringeFar);
    v.bands = D._inst(S.g.somBand, S.m.sinew, dev.u, BEDS, near); v.claws = D._inst(S.g.somClaws, S.m.chitin, dev.u, BEDS, near);
    for (let i = 0; i < BEDS; i++) {
      const { p, q, m } = SPAN[i];                                             // (sheared: the fringe follows the backbone's line)
      v.fringe.setMatrixAt(i, M.set((q.x - p.x) / 2, 0, 0, m[0], (q.y - p.y) / 2, 1, 0, m[1], (q.z - p.z) / 2, 0, 1, m[2], 0, 0, 0, 1));
      v.bands.setMatrixAt(i, M.makeTranslation(bedX(i), BED_Y, 0)); v.claws.setMatrixAt(i, M);
    }
    v.mat = v.fringe.instanceMatrix.array; v.col = v.fringe.instanceColor.array; v.bmat = v.bands.instanceMatrix.array; v.cmat = v.claws.instanceMatrix.array;
    v.warm = { uColor: v.fr.uColor, uI: 0.01 }; D._mesh(S.g.somSlits, S.m.glow, v.warm, near);        // (of the threads' own colour)
    v.hand = D._mesh(S.g.somHand, S.m.bone, dev.u, near);
    v.hand.position.set(CLOCK[0], CLOCK[1], CLOCK[2] + 0.03);
    v.lit = new Float64Array(BEDS).fill(0.1); v.up = new Float64Array(BEDS); v.nod = new Float64Array(2);      // (nod: the hand's angle, and how dead it hangs)
    v.fit = new Float64Array(BEDS * 2); v.arch = new Float64Array(BEDS).fill(0.36); v.chime = new Float64Array(1);      // (fit: the height over her legs, her length; arch: that height, eased)
    v.who = new Array(BEDS).fill(null); v.see = 0;
    for (let i = 0; i < BEDS; i++) fitTo(D, null, v.fit, i);
  },

  frame(D, dev, v, f) {
    const st = dev.st, dt = f.dt, live = st.on !== false ? k01(dev.pw * 5) : 0, run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK, dim = k01(+st.dim), warm = k01(+st.warm);
    pulseStep(dev, 0.1 * live, f);                                         // (no power, or stopped: nothing breathes, the threads hang still)
    const word = typeof st.stage === 'string' ? st.stage : '', wake = st.wake | 0, ez = 1 - Math.exp(-dt * 0.7);
    // the Looks' two: the colour of the threads (it turns, it never jumps), how far they sway
    const hex = dev.cfg.canopy, sway = Number.isFinite(dev.cfg.sway) ? k01(dev.cfg.sway) : 0.5;
    if (hex !== v.hex) { v.hex = hex; v.want.set(typeof hex === 'string' && HEX.test(hex) ? hex : CANOPY); }
    v.fr.uColor.lerp(v.want, 1 - Math.exp(-dt * 1.5));
    // the threads: each bed's own depth, its breath a quarter turn behind the bed before it
    for (let i = 0; i < BEDS; i++) {
      const want = (dev.slots[i] ? DEPTH[DIGIT(word, i)] : 0.07) * (1 - 0.7 * dim) * (0.12 + 0.88 * run);
      v.lit[i] += (want - v.lit[i]) * ez;
      const s = Math.sin(dev.ph - i * TAU / 4), k = v.lit[i] * (1 + 0.15 * s), c3 = i * 3;
      v.col[c3] = k; v.col[c3 + 1] = k; v.col[c3 + 2] = k;
      v.mat[i * 16 + 5] = 0.92 + (0.03 + 0.09 * v.lit[i]) * s;                  // (the length of the threads: they rise and fall)
      v.mat[i * 16 + 4] = 0.07 * sway * Math.sin(dev.ph * 0.7 - i * 0.9); v.mat[i * 16 + 6] = 0.03 * sway * Math.sin(dev.ph * 0.5 - i * 1.3);
    }
    v.fringe.instanceMatrix.needsUpdate = true; v.fringe.instanceColor.needsUpdate = true;
    v.fr.uI += glowStep(1.15 * lit - v.fr.uI);
    v.warm.uI += glowStep((0.18 + 0.42 * warm) * (1 - 0.4 * dim) * lit - v.warm.uI);
    if (!f.full) return;
    // the bands: down over a sleeper, as high as she needs; raised when she is woken, laid back when the bed is empty
    v.see = (v.see + 1) % (BEDS * 8);                                       // (one bed measured every eighth frame: she may dress otherwise)
    for (let i = 0; i < BEDS; i++) {
      const e = dev.slots[i];
      if (e !== v.who[i] || v.see === i * 8) { if (e !== v.who[i] && e) v.arch[i] = 0.52; v.who[i] = e; fitTo(D, e, v.fit, i); }
      const open = !e || (wake >> i & 1) ? 1 : 0;
      v.up[i] += (open - v.up[i]) * (1 - Math.exp(-dt * 1.6));
      v.arch[i] += (v.fit[i] - v.arch[i]) * (1 - Math.exp(-dt * (v.fit[i] > v.arch[i] ? 5 : 0.9)));
      const u = v.up[i], j = i * 16, k = v.fit[i + BEDS];
      v.bmat[j + 5] = v.arch[i] * k * (1 + (e ? 0.45 : -0.7) * u); v.bmat[j + 9] = (e ? -0.18 : -0.3) * u;                  // (and leans back toward her feet)
      v.cmat[j] = 1 + 0.12 * u; v.cmat[j + 5] = (1 + (e ? 0.5 : -0.55) * u) * k;
    }
    v.bands.instanceMatrix.needsUpdate = true; v.claws.instanceMatrix.needsUpdate = true;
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

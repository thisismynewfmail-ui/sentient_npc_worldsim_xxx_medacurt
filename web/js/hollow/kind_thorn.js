// kind_thorn.js - the Fever Thorn, Iraeth-Nai: a black twisted thorn tree with a lap (WP-D4.3, CLIENT 6.15).  Its trunk
// stands behind her, leans away from her back and comes over her head again; a ridge of bone winds up it, vertebrae down its
// back; four fans of torn, cupped leaves grow from the crown and close over her; two claw-boughs of bone hang from its
// shoulders, a glass thorn at the end of each.  What it makes goes round it: town dust in at the horn on its right shoulder, up
// to the thorns and into her; her blood through the bole, a glass window full of white coral; and out of its left side a twig
// on which glass thorns ripen with the gold, one plucked for every dose and set in the wheel of twelve.
//
// WHAT EACH PART SHOWS: the ember seams of the roots - her temperature (st.tmp); the leaves' beat - st.fan; the boughs - st.bough
// (coming, tapped, missed), st.bind (the left one latched up, the right one crossed over it by the pin, the glyph alight); the
// amber in their glass and the dust in the horn - st.ch; the coral's gold and the thorn on the twig - st.fr; the column in the
// bole - st.press; the wheel - st.vi, vial by vial; the three galls on the trunk - st.gall; the line from the root over its claw to
// her elbow - st.line; the glyph on the trunk - the bind lock's clue (st.clue.bind).
import * as THREE from 'three';
import { HIVE_GLOW, TAU } from './anchors.js';
import { c01, rawCol, setHex, mergeX, withAttr, sweep, tubeGrid, latheX, frameAt, pathArc, tendonWrap, webbing, ribBand, longBone,
  coral, seatGeo } from './biomech.js';
import { FLUIDS, setWord } from './bmat.js';
import { seat } from './kinds_common.js';
import { LEAN, REST } from './pose_thorn.js';

// ---- the plan, metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const PURE = new THREE.Vector3(0, 1, 0);
const SEAT = [0, 0.55, -0.14];                          // (the server's body_at says the same: dev_thorn.SEAT_Y, SEAT_FWD)
const TRUNK = [[0.03, -0.08, 1.06], [-0.05, 0.62, 1.12], [0.05, 1.35, 1.27], [-0.04, 2.1, 1.24], [0.03, 2.75, 1.0], [0, 3.3, 0.62], [0.04, 3.72, 0.2]];
const trunkR = (t) => 0.33 - 0.21 * t + 0.24 * Math.exp(-((t / 0.075) ** 2));
const at = (t) => { const p = frameAt(TRUNK, t).P; return [p.x, p.y, p.z]; };
const BOLE = [0.74, 1.1, 0.72], BOLE_H = 0.68, BOLE_R = 0.145;     // the window: its foot, height and radius
const HUB = [-0.75, 1.24, 0.62], WHEEL_R = 0.13;                   // the vial wheel's axle (it turns about z)
const TWIG_AT = [-0.47, 1.62, 0.8], PICK_AT = [-0.4, 1.24, 0.98], FEED_A = 1.05;   // where a thorn ripens; the picker's root; the wheel's socket it fills
const HORN = [0.53, 2.15, 0.84];                                   // the dust horn's mouth
// a point on the trunk's skin at t of its length, toward d (what lies along the trunk taken off it), k of its radius out: [point, way out]
const skin = (t, d, k = 1) => {
  const f = frameAt(TRUNK, t), T = f.T, q = d[0] * T.x + d[1] * T.y + d[2] * T.z, n = [d[0] - T.x * q, d[1] - T.y * q, d[2] - T.z * q], l = Math.hypot(...n) || 1, R = trunkR(t) * k;
  return [[f.P.x + n[0] / l * R, f.P.y + n[1] / l * R, f.P.z + n[2] / l * R], [n[0] / l, n[1] / l, n[2] / l]];
};
const GALLS = [skin(0.38, [1, 0, -0.75], 0.86), skin(0.45, [0.85, 0, -1], 0.86), skin(0.525, [1, 0, -0.5], 0.86)];   // the galls of ease, rooted in the bark
const PIN = [0, 2.86, 0.68];                                       // the bone pin through the knuckle both boughs hang from
const SHOULDER = [[-0.2, 2.66, 0.94], [0.2, 2.62, 0.94]], L1 = 1.02, L2 = 0.98, L3 = 0.3;
const HIGH = [[-0.98, 2.62, -0.16], [0.92, 2.78, -0.3]];           // where the boughs' wrists hang when nothing is wanted,
const CROSS = [[0.5, 3.0, 0.16], [-0.52, 2.92, 0.3]], SLACK = [[-1.12, 1.62, 0.5], [1.2, 1.5, 0.36]];   // bound: one hauled over the other; broken: how they fall
const MARK = [0.02, 2.04, 1.0];                                  // the glyph, over her head, on the trunk's face
const LINE_AT = [-0.7, 0.4, 0.62], GUIDE = [-0.6, 0.97, 0.02];   // the root's mouth her line comes out of, and the claw outside her arm it runs over
const COLD = [0.5, 0.5, 0.47], GOLD = [1.0, 0.7, 0.24], AMBER = [1.0, 0.52, 0.12], DUST = [0.4, 0.27, 0.16], CLEAR = [0.34, 0.36, 0.33];
const FRONDS = 12, VIALS = 12, EMBER = '#ff5a1a';
const G_TIP = FRONDS + VIALS, G_RIPE = G_TIP + 2, G_DUST = G_TIP + 3, G_DROP = G_TIP + 4, GEMS = G_TIP + 5;   // the spindles: twigs, vials, two thorns, the ripening one, the dust, a spilled drop

// the four fans: where each stalk leaves the crown, its bend, and the ways its leaves point, from one side of the fan to the
// other.  One leaf of the third is broken short and bound
const FANS = [
  { t: 0.86, bend: [-0.62, 3.5, 0.62], tips: [[-1.5, 3.36, 1.12], [-1.9, 3.92, 0.1], [-0.92, 3.72, -0.92]], n: 5 },
  { t: 0.92, bend: [0.6, 3.72, 0.34], tips: [[1.3, 4.42, 0.7], [1.86, 3.86, -0.16], [0.86, 3.5, -1.02]], n: 5 },
  { t: 0.8, bend: [0.5, 3.42, 1.22], tips: [[0.3, 4.12, 1.72], [1.14, 3.94, 1.5], [1.5, 3.3, 0.96]], n: 4 },
  { t: 1.0, bend: [-0.12, 4.05, -0.12], tips: [[-0.95, 4.6, 0.02], [-0.1, 4.8, -0.8], [0.72, 4.5, -0.55]], n: 5 },
];
const mix3 = (a, b, u) => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
// every leaf of the crown: {b its root, d its way (its length in it), w half its width, k its fan, small, torn (where its edge is
// torn), up (its rib is bone)}
const LEAVES = [];
FANS.forEach((f, i) => {
  for (let j = 0; j < f.n; j++) {
    const u = j / (f.n - 1), e = u < 0.5 ? mix3(f.tips[0], f.tips[1], u * 2) : mix3(f.tips[1], f.tips[2], u * 2 - 1), g = (j * 7 + i * 3) % 5 / 4;
    const cutShort = i === 2 && j === 1 ? 0.45 : 0.86 + 0.2 * g, d = [0, 1, 2].map((q) => (e[q] - f.bend[q]) * cutShort);
    LEAVES.push({ b: f.bend, d, w: 0.185 + 0.045 * g, k: i, torn: (j * 3 + i) % 4, up: j % 3 === 1 });
  }
  // the small ones, up the stalk
  const a = at(f.t);
  for (let j = 0; j < 4; j++) {
    const u = 0.35 + 0.16 * j, b = mix3(a, f.bend, u), sg = j % 2 ? 1 : -1, ax = [f.bend[0] - a[0], f.bend[1] - a[1], f.bend[2] - a[2]], l = Math.hypot(...ax);
    b[1] += 0.1 * Math.sin(Math.PI * u);
    LEAVES.push({ b, d: [ax[0] / l * 0.24 - ax[2] / l * sg * 0.34, 0.08 + 0.06 * j, ax[2] / l * 0.24 + ax[0] / l * sg * 0.34], w: 0.095, k: i, small: true, torn: 9 });
  }
});
// the leaves over her: out of the trunk's leaning neck, forward and down a little
[[-0.5, 0.05, -0.62], [0.05, -0.04, -0.86], [0.56, 0.04, -0.6]].forEach((d, j) => LEAVES.push({ b: [-0.1 + 0.1 * j, 3.42 + 0.06 * j, 0.42], d, w: 0.17, k: 4, torn: j, up: j === 1 }));
const leafAt = (l, t) => { const L = Math.hypot(...l.d); return [l.b[0] + l.d[0] * t, l.b[1] + l.d[1] * t + L * (0.13 * Math.sin(Math.PI * t) - 0.12 * t * t), l.b[2] + l.d[2] * t]; };
// one leaf: a blade of `n` rows, cupped down from its rib, its edges scalloped and torn.  Its weight for the beat grows to the tip
function leaf(l, n) {
  const pos = [], nor = [], uv = [], T = [], W = [], R = [], K = [], idx = [], L = Math.hypot(...l.d), h = Math.hypot(l.d[0], l.d[2]) || 1, sd = [-l.d[2] / h, 0, l.d[0] / h];
  const wide = (t, sg) => l.w * Math.pow(Math.sin(Math.PI * Math.min(1, 0.06 + 0.94 * Math.pow(t, 0.8))), 0.75) * (1 - 0.3 * Math.pow(Math.abs(Math.sin(Math.PI * t * 3.5 + (sg > 0 ? 0.9 : 0))), 3)) * (l.torn === (sg > 0 ? 1 : 2) && t > 0.45 && t < 0.75 ? 0.42 : 1);
  for (let i = 0; i <= n; i++) {
    const t = i / n, p = leafAt(l, t);
    for (let c = -1; c <= 1; c++) {
      const w = c ? wide(t, c) : 0;
      pos.push(p[0] + sd[0] * w * c, p[1] - w * 0.42, p[2] + sd[2] * w * c); uv.push(t * L, 0.5 * l.w + c * w); T.push(t); W.push(Math.pow(t, 1.5)); R.push(c); K.push(l.k); nor.push(-sd[0] * c * 0.38, -1, -sd[2] * c * 0.38);
    }
  }
  for (let i = 0; i < n; i++) for (let c = 0; c < 2; c++) { const v = i * 3 + c, q = v + 3; idx.push(v, v + 1, q, v + 1, q + 1, q); }
  const g = new THREE.BufferGeometry(), set = (k, a, m) => g.setAttribute(k, new THREE.Float32BufferAttribute(a, m));
  for (let i = 0; i < nor.length; i += 3) { const q = 1 / Math.hypot(nor[i], nor[i + 1], nor[i + 2]); nor[i] *= q; nor[i + 1] *= q; nor[i + 2] *= q; }
  set('position', pos, 3); set('normal', nor, 3); set('uv', uv, 2); set('aT', T, 1); set('aW', W, 1); set('aR', R, 1); set('aK', K, 1); g.setIndex(idx);
  return g;
}
// the roots: [path, radius at the trunk]; the last two come round the seat, low, and go into the floor in
// front of her; another root loops up between them and carries her feet
const ROOTS = [
  [[[-0.12, 0.34, 1.06], [-0.72, 0.36, 1.2], [-1.4, 0.16, 1.06], [-2.12, -0.07, 1.22]], 0.13],
  [[[0.12, 0.36, 1.1], [0.66, 0.3, 1.42], [1.24, 0.2, 1.34], [1.96, -0.07, 1.62]], 0.12],
  [[[-0.1, 0.3, 1.2], [-0.42, 0.26, 1.66], [-1.02, -0.07, 1.98]], 0.1],
  [[[0.1, 0.3, 1.2], [0.24, 0.3, 1.72], [0.82, -0.07, 2.12]], 0.09],
  [[[-0.2, 0.5, 0.98], [-0.64, 0.4, 0.62], [-0.78, 0.25, -0.02], [-0.84, 0.13, -0.62], [-1.12, -0.09, -1.2]], 0.13],
  [[[0.2, 0.46, 0.98], [0.66, 0.36, 0.6], [0.79, 0.26, -0.08], [0.82, 0.15, -0.56], [0.98, -0.09, -1.28]], 0.125],
];
// a root's radius: thick at the trunk, knuckled, thin where it goes into the floor
const RAIL = [[-0.86, -0.06, -0.3], [-0.8, 0.2, -0.5], [-0.62, 0.41, -0.71], [-0.25, 0.432, -0.738], [0.25, 0.436, -0.742], [0.6, 0.42, -0.72], [0.8, 0.22, -0.56], [0.93, -0.06, -0.42]];
// the bough behind her back: how far back its scutes stand at the height y (she leans by LEAN), and its way out of the trunk and in again
const STAY_Z = (y) => SEAT[2] + 0.145 + Math.tan(LEAN) * (y - SEAT[1]);
const STAY = [[0, 0.5, 0.95], [0, 0.56, 0.56], [0.01, 0.74, STAY_Z(0.74) + 0.075], [0, 0.89, STAY_Z(0.89) + 0.09], [-0.01, 1.02, 0.58], [0.02, 1.18, 1.02]];
const rootR = (r) => (t, a) => r * (1 - 0.62 * t) * (1 + 0.16 * Math.cos(3 * a + 5 * t)) * (1 + 0.2 * Math.pow(Math.max(0, Math.cos(t * 19)), 8));
// the seam of light along a root's side: the same path, just proud of its skin
const seam = (path, r, s, q) => sweep(path.map((p, i) => { const t = i / (path.length - 1), k = r * (1 - 0.62 * t) * 1.02; return [p[0] + s[0] * k, p[1] + s[1] * k, p[2] + s[2] * k]; }),
  (t) => 0.019 * (1 - 0.6 * t) * (0.7 + 0.5 * Math.abs(Math.sin(t * 17))), { radial: 3, segs: 4, q, cap: true });

// ---- shapes that move or that a shader reads, made once for the kind (the manager disposes S.g)
// a piece of a moving limb, `L` long, laid by _spanM from joint to joint: its length made 1 about its middle, its normals with it
function piece(g, L, k) {
  const P = g.attributes.position, N = g.attributes.normal;
  for (let i = 0; i < P.count; i++) { P.setY(i, P.getY(i) / L - 0.5); N.setY(i, N.getY(i) / L); }
  return keyed(g, k);
}
// every vertex of a shape keyed to the limb's piece k (withAttr leaves an attribute that is already there)
function keyed(g, k) { withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', k).attributes.aK.array.fill(k); return g; }
// a membrane seen from both sides in one draw (the shader throws away the back of a face): a second copy turned over, which
// breathes the same way (its weight is negative along the turned normal)
function twoSided(g) {
  const b = g.clone(), N = b.attributes.normal.array, W = b.attributes.aW.array, I = b.index.array;
  for (let i = 0; i < N.length; i++) N[i] = -N[i];
  for (let i = 0; i < W.length; i++) W[i] = -W[i];
  for (let i = 0; i < I.length; i += 3) { const t = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = t; }
  return mergeX([g, b]);
}
// a growth of the tree: a limpet of `n` sharp ridges round the middle c, r across and h tall (never a smooth knob)
const ridged = (c, r, h, n, q, sg = 1) => tubeGrid([[c[0], c[1] - h * 0.5 * sg, c[2]], [c[0], c[1], c[2]], [c[0], c[1] + h * 0.5 * sg, c[2]]],
  (t, a) => r * (0.12 + 0.88 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.22 + 0.76 * t)), 0.8)) * (1 + 0.24 * Math.cos(n * a) * (1 - 0.5 * t)), { radial: Math.max(5, Math.round(n * 2 * q)), nseg: q < 0.7 ? 3 : 5, twist: 3, q: 1, cap: true });
function limbs() {
  const out = [];
  for (let s = 0; s < 2; s++) {
    const k = s * 3;
    out.push(piece(longBone([0, 0, 0], [0, L1, 0], { q: 0.5, r: 0.05, ends: 1.25, knobs: 2, bow: 0.05, seed: 3 + s }), L1, k));
    out.push(piece(longBone([0, 0, 0], [0, L2, 0], { q: 0.5, r: 0.038, ends: 1.3, knobs: 2, bow: 0.04, seed: 7 + s }), L2, k + 1));
    // the claw: three hooked fingers closing round the root of the thorn
    for (let i = 0; i < 3; i++) {
      const a = i / 3 * TAU + s, c = Math.cos(a), n = Math.sin(a);
      out.push(piece(ribBand([[c * 0.01, 0, n * 0.01], [c * 0.055, L3 * 0.3, n * 0.055], [c * 0.05, L3 * 0.52, n * 0.05], [c * 0.016, L3 * 0.68, n * 0.016]], 0.016, { q: 0.6, tip: 0.3, keel: 0, up: [0, 0, 1] }), L3, k + 2));
    }
  }
  // the wheel: a boss, a ring, twelve cups for twelve vials
  out.push(keyed(latheX([[0, -0.05], [0.032, -0.045], [0.045, 0], [0.032, 0.05], [0, 0.055]], { q: 0.6, seg: 8 }).rotateX(Math.PI / 2), 6));
  for (let i = 0; i < VIALS; i++) {
    const a = i / VIALS * TAU, p = (r, d) => [Math.cos(a + d) * r, Math.sin(a + d) * r, 0];
    out.push(keyed(sweep([p(0.03, 0.5), p(0.075, 0.2), p(0.118, 0)], (t) => 0.008 + 0.019 * t * t, { radial: 4, nseg: 2 }), 6));
  }
  out.push(keyed(sweep(pathArc([0, 0, 0.012], WHEEL_R * 0.76, 0, TAU, 14, 'z'), 0.009, { closed: true, radial: 3, segs: 12 }), 6));
  // the galls: ridged knots growing out of the bark (about their roots, for the frame to swell)
  GALLS.forEach(([, n], i) => {
    const g = ridged([0, 0.035, 0], 0.12 - 0.014 * i, 0.12, 6 - i, 0.68);
    out.push(keyed(g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(PURE, new THREE.Vector3(...n))), 7 + i));
  });
  // the picker: a thin arm with two fingers, laid from its root to the thorn it holds
  out.push(piece(longBone([0, 0, 0], [0, 0.4, 0], { q: 0.4, r: 0.017, ends: 1.4, knobs: 1, seed: 11 }), 0.42, 11));
  for (const sg of [-1, 1]) out.push(piece(sweep([[0, 0.36, 0], [sg * 0.04, 0.4, 0.01], [sg * 0.012, 0.45, 0.02]], (t) => 0.01 * (1 - 0.8 * t), { radial: 3, nseg: 3 }), 0.42, 11));
  out.push(keyed(longBone([-0.34, 0, 0], [0.34, 0, 0], { q: 0.6, r: 0.02, ends: 2, knobs: 1, seed: 5 }), 10));
  return mergeX(out);
}
function shapes(g) {
  if (g.thornFans) return;
  const fans = (q) => twoSided(mergeX(LEAVES.filter((l) => q === 1 || !l.small).map((l) => leaf(l, l.small ? 2 : q === 1 ? 6 : 3))));
  g.thornFans = fans(1); g.thornFansFar = fans(0.5);
  g.thornLimbs = limbs();
  // the column in the bole (its surface is read against aT), and the spindle the thorns, the vials and the gold are laid with
  const w = [[0, 0], [0.55, 0.01], [0.86, 0.1], [1, 0.32], [0.94, 0.62], [0.7, 0.86], [0.4, 0.97], [0, 1]].map((p) => [p[0] * BOLE_R, p[1] * BOLE_H]);
  g.thornColumn = withAttr(latheX(w, { seg: 14, q: 1 }), 'aR', 0);
  g.thornSpindle = latheX([[0, -0.5], [0.42, -0.4], [0.5, -0.12], [0.26, 0.26], [0, 0.5]], { seg: 5, q: 1 });
}

// where the gold sits on the coral: twelve twigs up the bole, laid once a device
const TWIG = [];
for (let i = 0; i < FRONDS; i++) {
  const a = i * 2.4, r = 0.03 + 0.045 * ((i * 7) % 5) / 4, y = 0.1 + 0.46 * i / (FRONDS - 1);
  TWIG.push([[Math.cos(a) * r * 0.5, y, Math.sin(a) * r * 0.5], [Math.cos(a) * (r + 0.035), y + 0.1, Math.sin(a) * (r + 0.035)]]);
}
const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const V0 = new THREE.Vector3(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), M0 = new THREE.Matrix4();
// (a width that is worked out goes to _spanK in here, never as a number: it would be boxed.  The first key is this file's own: a bare
// { r } shares its hidden shape with every other { r } of the client, and one of those with no number in it boxes each write here)
const WIDE = { thornWide: true, r: 0.5 };
const TINT = new THREE.Color(), NONE = new THREE.Matrix4().makeScale(0, 0, 0);

// the tile's fractions, bounded (junk is 0), taken over when a new state comes and looked at again four times a second: a fraction read
// off a tile is a new number each time it is read, and a frame makes nothing
function heed(v, st) {
  v.st = st; v.wait = 15;
  v.t[0] = c01(st.tmp); v.t[1] = c01(st.fan); v.t[2] = c01(st.fr); v.t[3] = c01(st.gall); v.t[4] = c01(st.ch / 4);
}
// ---- the frame's parts, near her: small functions that take only objects (nothing they work out is boxed on the way)
// a bough laid from its shoulder over its elbow to v.wrist[i], and the glass thorn at its end; v.lay[i] how far it is down (0..1)
function lay(D, v, i) {
  const sg = i ? 1 : -1, w = v.wrist[i], p = v.tip[i], k = v.lay[i], q = 1 - k;
  D._ik(v.shoulder[i], w, L1, L2, v.pole[i], v.elbow[i]);
  const dx = -sg * 0.75 * k - sg * 0.28 * q, dy = -0.66 * k - 0.94 * q, dz = 0.06 * k - 0.18 * q, l = L3 / Math.sqrt(dx * dx + dy * dy + dz * dz);
  p.x = w.x + dx * l; p.y = w.y + dy * l; p.z = w.z + dz * l;
  const B = v.limbDv.uBones, o = i * 3;
  D._spanM(B[o], v.shoulder[i], v.elbow[i], 1); D._spanM(B[o + 1], v.elbow[i], w, 1); D._spanM(B[o + 2], w, p, 1);
  // the thorn itself: from inside the claw to its point
  V1.x = w.x + dx * l * 0.42; V1.y = w.y + dy * l * 0.42; V1.z = w.z + dz * l * 0.42;
  D._spanM(M0, V1, p, 0.034); v.gems.setMatrixAt(G_TIP + i, M0);
}
function boughs(D, dev, v, f) {
  const st = dev.st, s = v.s, n = v.n, dt = f.dt, live = s.live, run = s.run;
  // 3. the boughs: high, stirring; st.bough 1 brings them down in ten seconds to the outside of each upper arm, over the sleeve, where
  // they wait for the word: 2, they tap, stay two seconds and go up in six; 3, they stop beside her arm and the drop falls on
  // the chair; 0, somebody stopped them, and their tendons draw them home the way they came
  const b = st.bough | 0, bd = st.bind | 0, m = D._model(f.occ[0]);
  if (b !== n.bough) {
    if (b === 1 || (b > 1 && n.bough === 0 && s.down < 0)) { if (m) s.down = Math.max(s.down, 0.001); }
    n.bough = b; s.hit = b > 1 ? b - 1 : 0;
  }
  if (bd !== n.bind) { if (n.bind >= 0 && bd === 1) s.strain = 1; if (n.bind >= 0 && bd === 2) s.start = 1; n.bind = bd; }
  s.latch += ((bd >= 1 ? 1 : 0) - s.latch) * (1 - Math.exp(-dt * 2.5));
  s.bind += ((bd >= 2 ? 1 : 0) - s.bind) * (1 - Math.exp(-dt * 3));
  s.strain = Math.max(0, s.strain - dt * 0.8);
  if (s.down >= 0) {
    if (s.down < 10) { s.down += (b === 1 || s.hit > 0) && run > 0 && bd < 1 ? dt * run * (s.hit > 0 ? 3 : 1) : -0.5 * dt; if (s.hit < 1 && s.down > 9.4) s.down = 9.4; }
    else s.down += dt * (0.25 + 0.75 * run);
    if (s.down > 18 || s.down < 0) s.down = -1.01;
  }
  s.gap += ((s.down >= 9 && s.down < 12 && s.hit === 1 ? 0 : 0.09) - s.gap) * (1 - Math.exp(-dt * 7));   // (a hand's breadth off her sleeve until the word)
  let k = s.down < 0 ? 0 : s.down < 10 ? s.down / 10 : s.down < 12 ? 1 : 1 - (s.down - 12) / 6;
  k = k < 0 ? 0 : k * k * (3 - 2 * k);
  const wide = s.hit > 1 ? 0.15 : s.gap;
  s.slack += (0 - s.slack) * (1 - Math.exp(-dt * 1.2));
  for (let i = 0; i < 2; i++) {
    const sg = i ? 1 : -1, w = v.wrist[i], h = v.high[i], c = v.cross[i], a = v.arm[i], held = i ? s.bind : s.latch, free = run * (1 - held);
    if (m && k > 0) {
      const j = i ? m.j.shoulderR : m.j.shoulderL;
      V0.x = sg * (m.B.armW * 0.5 + 0.12); V0.y = 1.5 - m.B.upperArm * 0.55; V0.z = 0; j.localToWorld(V0); D._toLocal(dev, V0, a);
    }
    const t = f.t * (i ? 0.31 : 0.27) + dev.seed, e = 1 - (1 - held) * (1 - held);
    const pull = i ? 0 : 0.2 * s.strain * Math.sin(s.strain * 9);           // (the latched one strains at its latch, once)
    const hx = h.x + (c.x - h.x) * e + Math.sin(t * TAU * 0.5) * 0.05 * free + pull, hy = h.y + (c.y - h.y) * e + Math.sin(t * 2.3 + i) * 0.045 * free - pull * 0.8, hz = h.z + (c.z - h.z) * e + Math.cos(t * 1.9) * 0.05 * free;
    // (the claw's root stops a thorn's length outside her sleeve and a little over it: the glass alone goes on)
    w.x = hx + (a.x + sg * (0.225 + wide) - hx) * k; w.y = hy + (a.y + 0.2 - hy) * k + 0.1 * Math.sin(Math.PI * k); w.z = hz + (a.z - 0.02 - hz) * k;
    v.lay[i] = k; lay(D, v, i);
  }
  // (a miss: the drop off her left thorn, down past the rest)
  if (s.hit > 1 && s.down >= 10 && s.down < 11.2) { V0.copy(v.tip[0]); V0.y -= 2.4 * (s.down - 10) * (s.down - 10) + 0.02; V1.copy(V0); V1.y -= 0.045; D._spanM(M0, V1, V0, 0.024); v.shed = 1; v.gems.setMatrixAt(G_DROP, M0); }
  else if (v.shed) { v.shed = 0; v.gems.setMatrixAt(G_DROP, NONE); }
}
// a machine that broke gets no frame: its render asks this instead, until the boughs hang slack and the leaves are down
function fall(D, v) {
  const s = v.s;
  if (s.slack > 0.995) return;
  s.slack += (1 - s.slack) * 0.06; if (s.slack > 0.99) s.slack = 1;
  for (let i = 0; i < 2; i++) { const w = v.wrist[i], z = v.slack[i], q = s.slack * 0.12 + 0.02; w.x += (z.x - w.x) * q; w.y += (z.y - w.y) * q; w.z += (z.z - w.z) * q; if (s.slack === 1) w.copy(z); v.lay[i] *= 0.9; lay(D, v, i); }
  s.down = -1.01; v.gems.instanceMatrix.needsUpdate = true;
  v.fanDv.uK = 0; v.fanDv.uPh = 1.5708; v.fanDv.uAmp += (0.42 - v.fanDv.uAmp) * 0.06;
}

function wheel(D, dev, v, f) {
  const st = dev.st, s = v.s, n = v.n, dt = f.dt, live = s.live;
  // 4. the wheel shows as many vials as lie in the rack.  On the twig over it a glass thorn ripens with the gold on the fronds; when
  // a Wright has tapped the bole the picker takes the ripe one, sets it in the next cup, the wheel ticks on, and the next swells
  const vi = Math.min(VIALS, Math.max(0, st.vi | 0));
  if (n.vi < 0) { n.vi = vi; n.turn = 99; }
  // (carried away: drawn out of its cup, one after the other, the last one first)
  if (vi < n.vi && s.pick < 0) {
    s.lift += dt * 3.2; n.turn = 99;
    if (s.lift >= 1) { s.lift = 0; n.vi--; v.tick++; }
  }
  if (vi > n.vi && s.pick < 0) s.pick = 0.001;
  if (s.pick >= 0) {
    s.pick += dt * live;
    if (s.pick >= 2.6) { s.pick = -1.01; s.ripe = 0.05; n.vi++; n.turn = 99; v.tick++; }
  }
  s.ripe += ((s.pick >= 0 ? 1 : 0.25 + 0.75 * s.fr) - s.ripe) * (1 - Math.exp(-dt * (s.pick >= 0 ? 4 : 0.8)));
  s.turn += (FEED_A - n.vi * TAU / VIALS - s.turn) * (1 - Math.exp(-dt * 5));
  if (Math.abs(s.turn - n.turn) > 1e-3) {
    n.turn = s.turn;
    const c = Math.cos(s.turn), q = Math.sin(s.turn), e = v.limbDv.uBones[6].elements;
    e[0] = c; e[1] = q; e[4] = -q; e[5] = c; e[12] = HUB[0]; e[13] = HUB[1]; e[14] = HUB[2];
    for (let i = 0; i < VIALS; i++) {
      const a = s.turn + i / VIALS * TAU, x = Math.cos(a), y = Math.sin(a);
      const l0 = i === n.vi - 1 && vi < n.vi ? s.lift : 0, q = l0 * l0 * (3 - 2 * l0), o = 0.1 + 0.16 * q, l = 0.15 * (1 - 0.9 * q);
      V0.x = HUB[0] + x * o; V0.y = HUB[1] + y * o; V0.z = HUB[2] - 0.12 * q; V1.x = V0.x + x * l; V1.y = V0.y + y * l; V1.z = V0.z;
      if (i < n.vi) { WIDE.r = 0.052 * (1 - 0.9 * q); D._spanK(M0, V0, V1, WIDE); v.gems.setMatrixAt(FRONDS + i, M0); } else v.gems.setMatrixAt(FRONDS + i, NONE);
    }
  }
}
// the thorn that ripens on the twig, and the picker that takes it to its cup
function ripen(D, v, f) {
  const s = v.s;
  // the ripening thorn: root at the twig, point down; carried over in an arc, root first into its cup
  let u = s.pick < 1.2 ? 0 : s.pick < 2.4 ? (s.pick - 1.2) / 1.2 : 1; u *= u * (3 - 2 * u);
  const cx = HUB[0] + Math.cos(FEED_A) * 0.1, cy = HUB[1] + Math.sin(FEED_A) * 0.1, L = 0.05 + 0.1 * s.ripe;
  V0.x = TWIG_AT[0] + (cx - TWIG_AT[0]) * u; V0.y = TWIG_AT[1] + (cy - TWIG_AT[1]) * u + 0.1 * Math.sin(Math.PI * u); V0.z = TWIG_AT[2] + (HUB[2] - TWIG_AT[2]) * u;
  const an = -1.5708 + (FEED_A + 1.5708) * u;
  V1.x = V0.x + Math.cos(an) * L; V1.y = V0.y + Math.sin(an) * L; V1.z = V0.z;
  WIDE.r = 0.02 + 0.032 * s.ripe; D._spanK(M0, V0, V1, WIDE); v.gems.setMatrixAt(G_RIPE, M0);
  // (its picker: at rest a hand's breadth off, closing on the thorn it is to carry)
  s.near += ((s.pick >= 0 ? 1 : 0) - s.near) * (1 - Math.exp(-f.dt * 5));
  V2.x = (V0.x + V1.x) * 0.5 + 0.1 * (1 - s.near); V2.y = (V0.y + V1.y) * 0.5 - 0.12 * (1 - s.near); V2.z = V0.z + 0.03 + 0.05 * (1 - s.near);
  D._spanM(v.limbDv.uBones[11], v.pickAt, V2, 1);
}
function stores(D, dev, v, f) {
  const st = dev.st, s = v.s, n = v.n, dt = f.dt;
  // the dust in the horn: a heap that goes down with the doses
  s.dust += (v.t[4] - s.dust) * (1 - Math.exp(-dt * 1.5));
  if (Math.abs(s.dust - n.dust) > 2e-3) {
    n.dust = s.dust; V0.x = V1.x = HORN[0] - 0.012; V0.z = V1.z = HORN[2] + 0.006; V0.y = HORN[1] - 0.2; V1.y = V0.y + 0.02 + 0.24 * s.dust;
    WIDE.r = 0.08 + 0.15 * s.dust; D._spanK(M0, V0, V1, WIDE); v.gems.setMatrixAt(G_DUST, s.dust > 0.02 ? M0 : NONE);
  }
  v.gems.instanceMatrix.needsUpdate = true;
  // 5. the galls, slack when spent; the pin, home when bound
  s.gall += (v.t[3] - s.gall) * (1 - Math.exp(-dt * 1.5));
  if (Math.abs(s.gall - n.gall) > 2e-3) {
    n.gall = s.gall;
    for (let i = 0; i < 3; i++) {
      const e = v.limbDv.uBones[7 + i].elements, g = 0.55 + 0.6 * s.gall, p = GALLS[i][0];
      e[0] = e[5] = e[10] = g; e[12] = p[0]; e[13] = p[1]; e[14] = p[2];
    }
  }
  if (Math.abs(s.bind - n.pin) > 2e-3) { n.pin = s.bind; const e = v.limbDv.uBones[10].elements; e[12] = PIN[0] - 0.42 * (1 - s.bind); e[13] = PIN[1] + 0.1 * (1 - s.bind); e[14] = PIN[2]; }
}

function bole(D, dev, v, f) {
  const st = dev.st, s = v.s, n = v.n, dt = f.dt, live = s.live, run = s.run;
  // 6. the press: the column climbs with what the fronds hold and stirs in strokes; the coral goes gold twig by twig
  s.press += ((st.press ? 1 : 0) * run - s.press) * (1 - Math.exp(-dt * 1.2));
  s.fr += (v.t[2] - s.fr) * (1 - Math.exp(-dt * 0.9));
  s.stroke += dt * TAU * 0.5 * s.press; if (s.stroke > 6283) s.stroke -= 6283.185307179586;
  s.tide += (0.05 * live + 0.5 * s.press) * dt; if (s.tide > 512) s.tide -= 512;
  v.col.uLevel = 0.12 + 0.72 * Math.max(s.press * (0.9 + 0.04 * Math.sin(s.stroke)), 0.75 * s.fr);
  v.col.uFlow = s.tide / Math.max(0.01, f.t % 3600); v.col.uBub = 0.1 + 0.5 * s.press;       // (the shader multiplies it by that clock: the way gone, never a speed)
  const lit = (0.25 + 0.75 * live) * dev.glowK;
  let g = (0.08 + 0.34 * s.press + 0.22 * s.fr) * lit - v.col.uI;                 // (the light rule written out: never over 0.2 a frame)
  v.col.uI += g > 0.2 ? 0.2 : g < -0.2 ? -0.2 : g;
  g = (0.25 + 0.4 * s.press + 0.25 * s.fr) * lit - v.gem.uI;
  v.gem.uI += g > 0.2 ? 0.2 : g < -0.2 ? -0.2 : g;
  const dry = (st.ch | 0) < 1 || s.down >= 10.4 ? 1 : 0;                // (no drop in the thorns: spent, drained or never filled)
  if (Math.abs(s.fr - n.gold) > 4e-3 || n.tip !== dry) {
    n.gold = s.fr; n.tip = dry;
    const C = v.gems.instanceColor.array;
    for (let i = 0; i < FRONDS; i++) { const g = c01(s.fr * FRONDS - i), o = i * 3; C[o] = COLD[0] + (GOLD[0] - COLD[0]) * g; C[o + 1] = COLD[1] + (GOLD[1] - COLD[1]) * g; C[o + 2] = COLD[2] + (GOLD[2] - COLD[2]) * g; }
    for (let i = FRONDS; i < GEMS; i++) { const o = i * 3, T = i === G_DUST ? DUST : dry && (i === G_TIP || i === G_TIP + 1) ? CLEAR : AMBER; C[o] = T[0]; C[o + 1] = T[1]; C[o + 2] = T[2]; }
    v.gems.instanceColor.needsUpdate = true;
  }
}

function ties(D, dev, v, f) {
  const st = dev.st, s = v.s, live = s.live, m = D._model(f.occ[0]);
  // 7. the glyph: cut and all but dark until the boughs are bound
  const cl = st.clue ? st.clue.bind : null, tok = Array.isArray(cl) && cl.length === 3 ? (cl[0] | 0) * 36 + (cl[1] | 0) * 6 + (cl[2] | 0) : -1;
  if (tok !== v.wordN && v.mark.uI < 0.03) { v.wordN = tok; v.word[0] = tok < 0 ? 222 : tok; setWord(v.mark, v.word); }
  const g = (tok === v.wordN && tok >= 0 ? (st.bind | 0) > 2 ? 0.95 : 0.4 : 0) * (0.25 + 0.75 * live) * dev.glowK - v.mark.uI;
  v.mark.uI += g > 0.2 ? 0.2 : g < -0.2 ? -0.2 : g;
  // 8. what lies on her: a tendon over each wrist, and the line
  const T = v.ties;
  if (m) {
    const cu = D._cuffPoints(m, v);
    for (let i = 0; i < 2; i++) {
      // (a hoop of tendon: up from the rest's outer edge, over her sleeve's end, down between her arm and her hip to its inner edge)
      const c = cu[i], a = v.a, b = v.b, w = v.c;
      w.x = c.pos.x; w.y = c.pos.y; w.z = c.pos.z; D._toLocal(dev, w, w);
      a.x = w.x - c.r - (i ? -0.025 : 0.03); b.x = w.x + c.r + (i ? 0.03 : -0.025); a.y = b.y = Math.min(0.83, w.y - 0.02); a.z = b.z = w.z;
      v.rise.y = w.y + c.r * 1.35 - a.y; D._toWorld(dev, a); D._toWorld(dev, b);   // (the hoop's height as a vector)
      T.set(i, a, b, -1, 0.011, v.rise);
    }
    if (st.line) {
      // (where it goes in: just under her elbow, on the side of the sleeve that looks at the claw now, however she turns the arm)
      V2.x = GUIDE[0]; V2.y = GUIDE[1]; V2.z = GUIDE[2]; D._toWorld(dev, V2); m.j.elbowL.worldToLocal(V2);
      const k = Math.min((m.B.armW * 0.5 + 0.2) / Math.max(1e-3, Math.abs(V2.x)), (m.B.armD * 0.5 + 0.2) / Math.max(1e-3, Math.abs(V2.z)));
      V2.x *= k; V2.z *= k; V2.y = -m.B.lowerArm * 0.3; m.j.elbowL.localToWorld(V2); v.inner.copy(V2);
    }
    if (s.tmp > 0.2) D._raise(m, 0.45);
  } else { T.hide(0); T.hide(1); }
  // (up the outside of the rest to the claw beside her arm, over it and in under her elbow from outside: never
  // through the arm.  Drawn out, its tip runs back over the claw into the root's mouth and is gone; put in, it comes the same way)
  s.line += ((m && st.line ? 1 : 0) - s.line) * (1 - Math.exp(-f.dt * 2.2));
  if (s.line > 0.04) {
    const q = s.line > 0.985 ? 1 : s.line, g = v.guide, a = v.a, up = Math.min(1, q / 0.55), over = Math.max(0, (q - 0.55) / 0.45);
    a.x = LINE_AT[0]; a.y = LINE_AT[1]; a.z = LINE_AT[2]; D._toWorld(dev, a);
    g.x = GUIDE[0]; g.y = GUIDE[1]; g.z = GUIDE[2]; D._toWorld(dev, g);
    V2.x = a.x + (g.x - a.x) * up; V2.y = a.y + (g.y - a.y) * up; V2.z = a.z + (g.z - a.z) * up;
    v.hang.y = 0.06 * up; T.set(2, a, V2, 1, 0.008, v.hang);
    if (over > 0) {
      V2.x = g.x + (v.inner.x - g.x) * over; V2.y = g.y + (v.inner.y - g.y) * over; V2.z = g.z + (v.inner.z - g.z) * over;
      v.hang.y = 0.03 * over; T.set(3, g, V2, -1, 0.008, v.hang);
    } else T.hide(3);
  } else { T.hide(2); T.hide(3); }
  T.commit();
}

const KIND = {
  tier: 'standard', at: [0, 1.4, 0.4], low: -0.1, far: true, batch: true, ownGlow: true,
  seats: [seat(SEAT[0], SEAT[1], SEAT[2])], pose: 'thorn',
  standin: { on: 'endure', off: 'doze', mix: [['drift', 0.2], ['haze', 0.1]] },
  demo: { st: { tmp: 0.45, fan: 0.5, dose: 1, bough: 2, ch: 3, press: 0, fr: 0.35, vi: 5, bind: 0, gall: 1, line: 1, clue: { bind: [2, 4, 1] } },
    st2: { tmp: 0.87, fan: 1, dose: 2, bough: 2, ch: 1, press: 1, fr: 0.9, vi: 11, bind: 0, gall: 0.3, line: 1, clue: { bind: [2, 4, 1] } }, occ: 1 },
  reads: ['on', 'tmp', 'fan', 'dose', 'bough', 'ch', 'press', 'fr', 'vi', 'bind', 'gall', 'line'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [2.35, 7.2, 0.06, 0.62, 2.5], detail: [0.5, 1.35, 0.35, 1.9, 0.75, 0.08], cam: [5, 2, -0.1],
  beacons: [[0, 0.1, 0.8, 2.2, '#ff5a1a', (d) => 0.25 + 0.6 * c01(d.st.tmp)], [0, 3.0, 0.6, 1.6, 'glow']],
  pick: [[-0.8, 0, -0.95, 0.95, 1.5, 1.5], [-0.5, 1.5, 0.3, 0.95, 3.6, 1.6], [-1.9, 3.3, -0.9, 1.9, 4.8, 1.7]],
  in: [HORN[0], HORN[1] + 0.05, HORN[2]], out: [HUB[0], HUB[1], HUB[2]],     // for the loading arms: dust in at the horn, vials off the wheel
  service: { refill: ['reach_up', [0.58, 2.02, 0.68], 'canister'], elute: ['tap', [0.9, 1.3, 0.6], 'flask'], collect: ['lift', [-0.8, 1.16, 0.46], 'serum_vial'],
    unjam: ['lever', [0.5, 1.7, 0.75]], _: ['tend', [-0.6, 0.9, 0.7]] },
  sound: { r: 16, fn: 'thorn' },

  parts(q) {
    const far = q < 0.7, h = far ? q : 0.75, chitin = [], bone = [], glow = [];
    // the trunk: five buttresses that wind up it, a knuckle every third of a metre
    chitin.push(tubeGrid(TRUNK, (t, a) => trunkR(t) * (1 + 0.24 * Math.cos(5 * a) - 0.07 * Math.cos(10 * a)) * (1 + 0.09 * Math.pow(Math.max(0, Math.cos(t * 4.7 / 0.33 * Math.PI)), 6)),
      { radial: far ? 10 : 15, segs: far ? 5 : 6.2, twist: 2.3, q: 1, cap: true }));
    // the ridge: one band of bone winding once round it from the roots to the crown (what the eye keeps at night)
    const wind = [];
    for (let i = 0; i <= 14; i++) {
      const t = 0.03 + 0.95 * i / 14, f = frameAt(TRUNK, t), a = -1.1 + 5.4 * t, r = trunkR(t) * 1.08, c = Math.cos(a), s = Math.sin(a);
      wind.push([f.P.x + (f.N.x * c + f.B.x * s) * r, f.P.y + (f.N.y * c + f.B.y * s) * r, f.P.z + (f.N.z * c + f.B.z * s) * r]);
    }
    bone.push(sweep(wind, (t) => 0.05 * (1 - 0.65 * t) * (0.8 + 0.35 * Math.abs(Math.sin(t * 16))), { radial: far ? 4 : 5, nseg: far ? 12 : 22, cap: true }));
    // a pale edge down each side of it, and down its back a row of vertebrae: long spines with a hook, short ones to either side
    for (const sg of [-1, 1]) {
      const e = []; for (let i = 0; i <= 9; i++) { const t = 0.05 + 0.84 * i / 9; e.push(skin(t, [sg, 0, 0.55 + 0.35 * Math.sin(i * 1.7 + sg)], 1.02)[0]); }
      bone.push(sweep(e, (t) => 0.03 * (1 - 0.6 * t) * (0.7 + 0.5 * Math.abs(Math.sin(t * 13 + sg))), { radial: far ? 3 : 4, nseg: far ? 7 : 13, cap: !far }));
    }
    for (let i = 0; i < 11; i++) {
      if (far && i % 2) continue;
      const t = 0.1 + 0.077 * i, R = trunkR(t), [a, n] = skin(t, [0.12 * (i % 3 - 1), 0, 1], 0.8), l = (0.21 + 0.05 * (i * 5 % 4) / 3) * (1 - 0.045 * i), o = (k, y) => [a[0] + n[0] * k, a[1] + n[1] * k + y, a[2] + n[2] * k];
      bone.push(sweep([o(0, 0), o(R * 0.2 + l * 0.55, 0.02), o(R * 0.2 + l, -0.06 - 0.03 * (i % 2))], (u) => 0.055 * (1 - 0.055 * i) * (1 - 0.88 * u), { radial: 4, nseg: far ? 2 : 3 }));
      if (!far) for (const sg of [-1, 1]) {
        const [b, m] = skin(t + 0.012, [sg, 0, 0.72], 0.84), k = R * 0.16 + l * (sg > 0 ? 0.42 : 0.54);
        bone.push(sweep([b, [b[0] + m[0] * k * 0.6, b[1] + m[1] * k + 0.035, b[2] + m[2] * k * 0.6], [b[0] + m[0] * k, b[1] + m[1] * k + 0.02, b[2] + m[2] * k]], (u) => 0.036 * (1 - 0.05 * i) * (1 - 0.85 * u), { radial: 3, nseg: 2 }));
      }
    }
    // the roots, their seams of ember, the fork of the lap
    ROOTS.forEach(([p, r], i) => {
      if (far && (i === 2 || i === 3)) return;
      chitin.push(tubeGrid(p, rootR(r), { radial: far ? 5 : 6, segs: far ? 4 : 5.4, q: 1, grain: 'along' }));
      glow.push(seam(p, r, i < 4 ? [0, 0.98, i % 2 ? -0.2 : 0.2] : [i === 4 ? -0.75 : 0.75, 0.66, 0], far ? 0.5 : 1));
      if (i >= 4 || !far) glow.push(seam(p, r, i < 4 ? [0.3, 0.6, -0.74] : [i === 4 ? 0.5 : -0.5, 0.86, 0], far ? 0.5 : 1));
    });
    if (!far) { bone.push(tendonWrap(ROOTS[0][0], 0.34, 0.46, 0.105, { turns: 3, q: 0.6 })); }
    // (the two that come round her end in toes, gripping the floor)
    if (!far) for (const i of [4, 5]) {
      const p = ROOTS[i][0], e = p[3], z = p[4], sg = i === 4 ? -1 : 1;
      for (const [dx, dz] of [[0.34, -0.3], [-0.16, -0.62], [0.3, 0.14]]) chitin.push(sweep([[e[0] + (z[0] - e[0]) * 0.2, 0.1, e[2] + (z[2] - e[2]) * 0.2], [e[0] + sg * dx * 0.55, 0.06, e[2] + dz * 0.55], [e[0] + sg * dx, -0.07, e[2] + dz]], (t) => 0.06 * (1 - 0.7 * t), { radial: 4, nseg: 4 }));
    }
    // the root under her feet: up out of the floor, across before the chair, down again on the other side
    chitin.push(tubeGrid(RAIL, (t, a) => (0.043 + 0.05 * Math.pow(Math.abs(2 * t - 1), 5)) * (1 + 0.1 * Math.cos(3 * a + 9 * t)) * (1 + 0.14 * Math.pow(Math.max(0, Math.cos(t * 40)), 6)), { radial: far ? 4 : 7, nseg: far ? 9 : 16, q: 1 }));
    // the lap: three thin roots that run under the floor's skin and rise beneath her, and the hide pan (no wider than her skirt falls)
    const c = seatGeo('couch', { q: far ? 0.3 : 0.5, seed: 5 });
    for (const [x, z, k] of [[-0.17, -0.3, 1], [0.14, -0.14, 0.9], [0.19, -0.42, 0.8]]) {
      chitin.push(sweep([[x * 0.3, 0.02, 0.5], [x * 1.3, 0.03, 0.06], [x * 1.45, 0.2, z * 0.7], [x * 0.9, 0.36, z], [x * 0.7, 0.46, z]], (t) => k * (0.034 + 0.02 * Math.pow(Math.abs(2 * t - 1), 3)), { radial: far ? 3 : 5, nseg: far ? 4 : 5, knot: 0.25, cap: true }));
    }
    chitin.push(c.pad.scale(0.88, 1, 0.8).translate(0, SEAT[1] - 0.575, SEAT[2] - 0.09));
    for (const k of ['frame', 'back', 'backPad']) if (c[k]) c[k].dispose();
    // what carries her back: a bough of the trunk that leaves it low, runs up behind her and goes into it again over her
    // shoulders, and across it five scutes like a beetle's belly, each riding on the next, the lower ones giving way at their ends
    chitin.push(tubeGrid(STAY, (t, a) => (0.05 + 0.05 * Math.pow(Math.abs(2 * t - 1), 3)) * (1 + 0.18 * Math.cos(3 * a)), { radial: far ? 4 : 6, nseg: far ? 6 : 9, q: 1 }));
    for (let i = 0; i < 5; i++) {
      const y = 0.655 + 0.056 * i, z = STAY_Z(y) + [0.018, 0.007, 0.005, 0.012, 0.075][i], b = i < 3 ? 0.014 : -0.006, w = 0.19 - 0.014 * Math.abs(i - 2) - (i === 3 ? 0.03 : 0);
      chitin.push(tubeGrid([[-w, y + 0.035, z + b], [-w * 0.5, y + 0.005, z + b * 0.3], [0.01 * (i % 2), y - 0.012, z], [w * 0.5, y + 0.005, z + b * 0.3], [w * 0.96, y + 0.03, z + b]],
        (t, a) => 0.062 * (0.3 + 0.7 * Math.sin(Math.PI * t)) / Math.sqrt(Math.cos(a) ** 2 + (Math.sin(a) / 0.3) ** 2) * (1 + 0.12 * Math.cos(4 * a)), { radial: 6, nseg: far ? 3 : 5, q: 1, up: [0, 1, 0], cap: true }));
    }
    // the opened ribs over her: out of the trunk, round, none alike; three of them, the fourth broken short long ago
    for (const [s, y, w, drop, cutAt] of [[-1, 1.32, 0.03, 0.16, 0], [1, 1.36, 0.034, 0.2, 0], [-1, 1.62, 0.024, 0.06, 0], [1, 1.58, 0.022, 0.02, 1]]) {
      const t = (y + 0.08) / 4.6, a = at(t), p = [[a[0] + s * 0.18, a[1], a[2] - 0.14], [s * 0.5, y + 0.05, 0.92], [s * 0.6, y - drop * 0.4, 0.6], [s * 0.5, y - drop, 0.62]];
      bone.push(ribBand(cutAt ? p.slice(0, 3) : p, w, { q: h, k: 0.62, tip: cutAt ? 0.12 : 0.4, keelSide: s, up: [0, 1, 0], segs: far ? 6 : 10 }));
    }
    // the rests for her forearms and the rail under her feet, out of the side roots
    for (const s of [-1, 1]) {
      // one long rib a side: out of the trunk, along her arm at its outside, up under her wrist and over in a claw
      const x = REST.x, y = SEAT[1] + REST.y - 0.004, z = SEAT[2] + REST.z;                 // (its keel stands over its middle line)
      bone.push(ribBand([[s * 0.17, 0.74, 1.0], [s * 0.5, 0.76, 0.7], [s * 0.53, 0.73, 0.36], [s * (x + 0.08), y - 0.03, z + 0.24], [s * x, y, z], [s * (x - 0.01), y - 0.03, z - 0.13], [s * x, y - 0.12, z - 0.18]], 0.05, { q: h, tip: 0.18, keel: 0, up: [0, 1, 0], head: 1.5, segs: far ? 6 : 10 }));
      chitin.push(sweep([[s * 0.78, 0.2, 0.06], [s * 0.64, 0.42, 0.05], [s * 0.5, 0.62, 0.09], [s * 0.425, 0.735, 0.1]], (t) => 0.036 + 0.05 * Math.pow(Math.abs(2 * t - 1), 2.4), { radial: far ? 4 : 6, nseg: far ? 3 : 7 }));
    }
    // the claw her line runs over, outside her left arm, and the ruff the line comes out of
    if (!far) {
      const g = GUIDE;
      bone.push(ribBand([[-0.76, 0.3, 0.12], [-0.77, 0.6, 0.1], [-0.69, 0.87, 0.05], [g[0] - 0.02, g[1] + 0.005, g[2] - 0.012], [g[0] + 0.05, g[1] - 0.03, g[2] - 0.03]], 0.024, { q: 0.6, tip: 0.3, keel: 0.3, up: [0, 0, 1], segs: 10 }));
      bone.push(ridged([LINE_AT[0], LINE_AT[1] + 0.005, LINE_AT[2]], 0.055, 0.07, 5, 0.8));
    }
    // the crown: a knuckled collar of bone the boughs hang from, a stalk and three fingers a fan
    const hub = at(0.665);
    bone.push(tubeGrid(pathArc([hub[0], 2.7, hub[2] + 0.02], 0.215, 0, TAU, 14, 'y'), (t, a) => 0.052 * (1 + 0.45 * Math.pow(Math.abs(Math.sin(t * TAU * 3.5)), 5)) * (1 + 0.2 * Math.cos(3 * a)), { closed: true, radial: far ? 4 : 6, nseg: far ? 9 : 20, q: 1 }));
    bone.push(ridged(at(0.99), 0.13, 0.17, 6, q * 0.8));
    FANS.forEach((f) => {
      const a = at(f.t);
      chitin.push(sweep([a, [(a[0] + f.bend[0]) / 2, (a[1] + f.bend[1]) / 2 + 0.1, (a[2] + f.bend[2]) / 2], f.bend], (t) => 0.1 - 0.045 * t, { radial: far ? 4 : 6, nseg: far ? 3 : 5, knot: 0.2 }));
      if (!far) chitin.push(ridged(f.bend, 0.085, 0.13, 5, 0.7));
    });
    // every leaf's own rib, one in three of them bone; the broken one is bound
    LEAVES.forEach((l) => {
      if (l.small) return;
      (l.up ? bone : chitin).push(sweep([0, 0.35, 0.7, 0.98].map((t) => leafAt(l, t)), (t) => (l.up ? 0.021 : 0.018) * (1 - 0.85 * t), { radial: 3, nseg: far ? 2 : 3 }));
    });
    if (!far) { const l = LEAVES.find((x) => x.k === 2 && !x.small && x.torn === 1) || LEAVES[0]; bone.push(tendonWrap([0, 0.35, 0.7, 0.98].map((t) => leafAt(l, t)), 0.5, 0.8, 0.02, { turns: 3, q: 0.5 })); }
    // short thorns on the trunk's sides, away from her
    if (!far) for (let i = 0; i < 6; i++) {
      const [a, n] = skin(0.36 + 0.085 * i, [i % 2 ? 1 : -1, 0, 0.1 + 0.2 * (i % 3)], 0.85), k = 0.05 + 0.02 * (i % 3), o = (d, y) => [a[0] + n[0] * d, a[1] + n[1] * d + y, a[2] + n[2] * d];
      chitin.push(sweep([o(0, 0), o(k + 0.05, 0.01), o(k + 0.13, 0.07)], (u) => 0.036 * (1 - 0.95 * u), { radial: 4, nseg: 3 }));
    }
    // her right: the limb that holds the bole, the cage of four claws round it, the white coral inside
    const [bx, by, bz] = BOLE, limb = [[0.22, 0.52, 1.02], [0.6, 0.62, 0.98], [bx + 0.04, 0.86, bz + 0.04], [bx, by + 0.03, bz]], back = [[bx, by + BOLE_H - 0.03, bz], [bx - 0.03, by + BOLE_H + 0.17, bz + 0.13], [0.5, 1.98, 1.1], [0.1, 2.16, 1.22]];
    for (const [p, r] of [[limb, 0.075], [back, 0.052]]) {
      chitin.push(sweep(p, (t) => r * (1 + 0.35 * Math.exp(-((t / 0.12) ** 2)) + 0.3 * Math.exp(-(((1 - t) / 0.12) ** 2))), { radial: far ? 4 : 8, nseg: far ? 6 : 10, knot: far ? 0 : 0.2, q: 1 }));
    }
    bone.push(ridged([bx, by - 0.03, bz], 0.13, 0.12, 7, q, -1), ridged([bx, by + BOLE_H + 0.02, bz], 0.1, 0.12, 6, q));
    for (let i = 0; i < 4; i++) {
      const a = i / 4 * TAU + 0.55, p = (r, y, d = 0) => [bx + Math.cos(a + d) * r, by + y, bz + Math.sin(a + d) * r];
      bone.push(ribBand([p(0.07, -0.03), p(BOLE_R + 0.035, 0.14, 0.1), p(BOLE_R + 0.04, 0.4, 0.3), p(0.1, 0.62 + 0.03 * i, 0.45)], 0.022, { q: h, tip: 0.35, up: [0, 1, 0], segs: far ? 6 : 10 }));
    }
    if (!far) bone.push(coral({ q: 0.4, h: 0.42, r: 0.016, depth: 2, branch: 3, seed: 13 }).translate(bx, by + 0.03, bz));
    else glow.push(sweep([[bx, by + 0.1, bz], [bx, by + 0.55, bz]], 0.05, { radial: 4, nseg: 2 }));
    // her left: the limb of the wheel and its pawl
    chitin.push(sweep([[-0.24, 0.62, 1.04], [-0.66, 0.78, 0.98], [HUB[0] - 0.02, 1.06, 0.84], [HUB[0], HUB[1], HUB[2] + 0.06]], (t) => 0.07 - 0.03 * t, { radial: far ? 4 : 7, nseg: far ? 4 : 9, knot: 0.22 }));
    if (!far) bone.push(ribBand([[HUB[0] - 0.02, 1.0, 0.84], [HUB[0] - 0.19, 1.04, 0.7], [HUB[0] - 0.17, HUB[1] - 0.14, HUB[2]]], 0.016, { q: 0.6, tip: 0.3 }), tendonWrap([[-0.66, 0.78, 0.98], [HUB[0] - 0.02, 1.06, 0.84]], 0.1, 0.7, 0.056, { turns: 2, q: 0.5 }));
    // the twig over the wheel, where the glass thorns ripen
    { const [a] = skin(0.36, [-1, 0, -0.5], 0.8); bone.push(sweep([a, [-0.34, a[1] + 0.13, 0.94], [TWIG_AT[0] + 0.01, TWIG_AT[1] + 0.05, TWIG_AT[2] + 0.02], [TWIG_AT[0], TWIG_AT[1] - 0.015, TWIG_AT[2]]], (t) => 0.034 * (1 - 0.6 * t) + 0.012 * Math.exp(-(((t - 1) / 0.08) ** 2)), { radial: far ? 3 : 5, nseg: far ? 3 : 8, knot: 0.12 })); }
    // on its right shoulder the horn the town dust goes in at, toothed, and the two veins that carry it up to the boughs
    chitin.push(tubeGrid([[0.2, 1.72, 1.16], [0.42, 1.8, 1.0], [0.5, 1.96, 0.88], [HORN[0], HORN[1], HORN[2]]], (t, a) => (0.062 + 0.1 * smooth((t - 0.35) / 0.6)) * (1 + 0.1 * Math.cos(5 * a) * t), { radial: far ? 5 : 10, nseg: far ? 4 : 8, q: 1 }));
    if (!far) {
      for (let i = 0; i < 7; i++) {
        const a = i / 7 * TAU + 0.3, c1 = Math.cos(a), s1 = Math.sin(a), k = 0.05 + 0.03 * (i * 3 % 4) / 3;
        bone.push(sweep([[HORN[0] + c1 * 0.15, HORN[1] - 0.08, HORN[2] + s1 * 0.15], [HORN[0] + c1 * 0.175, HORN[1] + 0.02, HORN[2] + s1 * 0.175], [HORN[0] + c1 * 0.15, HORN[1] + 0.03 + k, HORN[2] + s1 * 0.15]], (u) => 0.021 * (1 - 0.9 * u), { radial: 3, nseg: 3 }));
      }
      for (const [x, z] of [[0.13, 0.95], [-0.12, 1.2]]) bone.push(sweep([[0.36, 1.78, 1.05], [0.3, 2.15, z + 0.16], [x + 0.06, 2.5, z + 0.05], [x, 2.68, z]], 0.017, { radial: 4, nseg: 7, knot: 0.1 }));
    }
    // (48 m off the boughs are part of the crown: always high)
    if (far) for (let s = 0; s < 2; s++) { const sg = s ? 1 : -1, el = [sg * 1.05, 3.05, 0.5]; bone.push(sweep([SHOULDER[s], el, HIGH[s], [HIGH[s][0], HIGH[s][1] - 0.3, HIGH[s][2]]], (t) => 0.05 * (1 - 0.7 * t), { radial: 4, nseg: 7 })); }
    return { base: { chitin, bone, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp), pl = FLUIDS.plasma;
    shapes(S.g);
    v.fanDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.24, 0.12, 0.075), uAlpha: 0.78, uVeinC: rawCol(0.62, 0.2, 0.06), uVein: 0.8, uInnerC: rawCol(1.0, 0.36, 0.1), uInner: 0.05, uSeed: dev.seed % 13, uPh: 0, uAmp: 0.02, uK: 1.3 });
    const fans = D._mesh(S.g.thornFans, S.m.mv('membF', 'BREATHE'), v.fanDv, v.grp);
    fans.renderOrder = 9; D._farGeo(v, fans, S.g.thornFansFar);
    // every bone that moves, in one draw: two boughs of three pieces, the wheel, the galls, the pin
    const bones = []; for (let i = 0; i < 24; i++) bones.push(new THREE.Matrix4());
    v.limbDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uFloorY: dev.u.uFloorY === undefined ? -1e4 : dev.u.uFloorY, uBones: bones };
    const lm = D._mesh(S.g.thornLimbs, S.m.mv('bone', 'SKIN'), v.limbDv, near), lit = lm.onBeforeRender;
    lm.frustumCulled = false;
    // (a machine that broke gets no frame any more: what is left of it falls slack as it is drawn)
    lm.onBeforeRender = function (a, b, c, d, e, g) { if (dev.gBroken) fall(D, v); lit.call(this, a, b, c, d, e, g); };
    // the column behind the coral, the glass and the gold (thorns, vials, twigs: one draw of spindles)
    v.col = { uLL: dev.u.uLL, uC0: rawCol(...pl[0]), uC1: rawCol(...pl[1]), uC2: rawCol(...pl[2]), uLevel: 0.3, uSep: 0, uFlow: 0.1, uBub: 0.3, uI: 0.1, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.5 };
    const col = D._mesh(S.g.thornColumn, S.m.fluid, v.col, near); col.position.set(BOLE[0], BOLE[1], BOLE[2]); col.renderOrder = 8;
    v.gem = { uLL: dev.u.uLL, uColor: rawCol(1, 1, 1), uI: 0.35 };
    v.gems = D._inst(S.g.thornSpindle, S.m.cryst, v.gem, GEMS, near, true);
    for (let i = 0; i < FRONDS; i++) {
      const [a, b] = TWIG[i];
      D._spanM(M0, V0.set(BOLE[0] + a[0], BOLE[1] + a[1], BOLE[2] + a[2]), V1.set(BOLE[0] + b[0], BOLE[1] + b[1], BOLE[2] + b[2]), 0.036);
      v.gems.setMatrixAt(i, M0); v.gems.setColorAt(i, TINT.setRGB(COLD[0], COLD[1], COLD[2], THREE.LinearSRGBColorSpace));
    }
    for (let i = FRONDS; i < GEMS; i++) v.gems.setMatrixAt(i, NONE);
    v.gems.instanceMatrix.needsUpdate = true;
    // the bind lock's composite glyph, cut in the trunk over her head; it burns while the boughs are bound
    v.mark = { uColor: rawCol(1.0, 0.5, 0.16), uI: 0, uCells: 1, uTw: 0 }; v.word = [0]; setWord(v.mark, v.word); v.wordN = -1;
    const mk = D._mesh(S.g.quad, S.m.glyph, v.mark, near);
    mk.position.set(MARK[0], MARK[1], MARK[2] - 0.06); mk.rotation.set(0, Math.PI, 0, 'YXZ'); mk.scale.setScalar(0.24);
    // world space, near only: two soft tendons over her wrists, and the root's line in two spans, up to its claw and over it
    v.ties = D._flex(4, 7, 4, S.m.sinew, dev.u, v.att);
    v.shoulder = SHOULDER.map((p) => new THREE.Vector3(...p)); v.high = HIGH.map((p) => new THREE.Vector3(...p)); v.cross = CROSS.map((p) => new THREE.Vector3(...p)); v.slack = SLACK.map((p) => new THREE.Vector3(...p));
    v.pole = [new THREE.Vector3(-0.8, 0.7, 0.15), new THREE.Vector3(0.8, 0.62, 0.15)];
    v.wrist = [new THREE.Vector3(...HIGH[0]), new THREE.Vector3(...HIGH[1])]; v.arm = [new THREE.Vector3(-0.42, 1.1, 0.1), new THREE.Vector3(0.42, 1.1, 0.1)];
    v.elbow = [new THREE.Vector3(), new THREE.Vector3()]; v.tip = [new THREE.Vector3(), new THREE.Vector3()];
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.rise = new THREE.Vector3(0, 0.1, 0); v.inner = new THREE.Vector3(); v.hang = new THREE.Vector3(0, 0.06, 0); v.guide = new THREE.Vector3(); v.pickAt = new THREE.Vector3(...PICK_AT); v.lay = new Float64Array(2); v.shed = 0;
    v.s = { tmp: 0.01, fan: 0.01, ph: 0.01, beat: 0.01, fr: 0.01, press: 0.01, bind: 0.01, gall: 0.99, turn: 0.01, down: -1.01, stroke: 0.01, crack: 0.01, line: 0.01, tide: 0.01, hit: 0, gap: 0.09, latch: 0.01, strain: 0.01, start: 0.01, live: 0.01, run: 0.01, slack: 0.01, pick: -1.01, lift: 0.01, ripe: 0.3, near: 0.01, dust: 0.01 };
    v.t = new Float64Array(5); v.st = null; v.wait = 0;
    v.n = { bough: -1, bind: -1, dust: -1, vi: -1, gold: -1, gall: -1, turn: 99, pin: -1, tip: -1 };
    v.hue = null; v.ember = null; v.tick = 0; v.heard = 0; v.leaf = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, n = v.n, dt = f.dt, pw = dev.pw * 5, live = st.on === false || !(pw > 0) ? 0 : pw < 1 ? pw : 1, run = live * dev.pwK;
    s.live = live; s.run = run;
    const lit = (0.25 + 0.75 * live) * dev.glowK, cfg = dev.cfg, leaf = cfg.leaf;     // (bounded in place: a worked-out number passed to a helper is boxed)
    if (st !== v.st || --v.wait < 0) heed(v, st);
    // 1. her fever, in the roots: a slow swell of light, a sixth up and down
    s.tmp += (v.t[0] - s.tmp) * (1 - Math.exp(-dt * 0.6));
    dev.ph += TAU * 0.4 * dt * live; if (dev.ph > 6283) dev.ph -= 6283.185307179586;
    const pulse = 1 + 0.15 * Math.sin(dev.ph), warm = (0.16 + 0.62 * s.tmp) * pulse * lit;
    // (the one tree in the hive with a fire of its own colour, its cosmetic `ember`, unless the player gave the whole device a hue)
    if (v.hue !== dev.look.hue || v.ember !== cfg.ember) { v.hue = dev.look.hue; v.ember = cfg.ember; setHex(dev.u.uGlowC, v.hue === HIVE_GLOW ? v.ember : v.hue, EMBER); }
    if (v.gdv) { const g = warm - v.gdv.uI; v.gdv.uI += g > 0.2 ? 0.2 : g < -0.2 ? -0.2 : g; }
    const inner = (0.05 + 0.32 * s.tmp) * 2 * (leaf >= 0 ? leaf < 1 ? leaf : 1 : 0.5) * lit - v.fanDv.uInner;
    v.fanDv.uInner += inner > 0.2 ? 0.2 : inner < -0.2 ? -0.2 : inner;   // (the cosmetic `leaf`)
    // 2. the leaves: a sleeper's breath, or a fan
    s.fan += (v.t[1] * run - s.fan) * (1 - Math.exp(-dt * 0.9));
    s.beat += dt * live * TAU * (0.09 + 0.55 * s.fan); if (s.beat > 6283) s.beat -= 6283.185307179586;
    s.start = Math.max(0, s.start - dt * 0.9);                            // (the pin going home: one short shudder through all of them)
    v.fanDv.uK = 1.3; v.fanDv.uPh = s.beat + 5 * s.start * s.start; v.fanDv.uAmp = (0.03 + 0.14 * s.fan) * (0.3 + 0.7 * run) + 0.1 * s.start;
    if (!f.full) return;
    boughs(D, dev, v, f); wheel(D, dev, v, f); ripen(D, v, f); stores(D, dev, v, f); bole(D, dev, v, f); ties(D, dev, v, f);
  },
};
export default KIND;

// ---- its voice: the leaves (a dry rustle at each beat), the crackle of the roots, the press's slow stroke, the wheel's tick
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), hum = c.createOscillator(), hg = c.createGain();
    hum.type = 'sine'; hum.frequency.value = 46 + dev.seed % 4; hg.gain.value = 0; gain.gain.value = 0;
    hum.connect(hg); hg.connect(gain); gain.connect(au.master); hum.start();
    dev.snd = { gain, hg, nodes: [hum, hg, gain] };
  }
  const s = v ? v.s : null, S = dev.snd, t = c.currentTime;
  S.gain.gain.setTargetAtTime(k, t, 0.2);
  S.hg.gain.setTargetAtTime(0.03 + (s ? 0.09 * s.press * (0.5 + 0.5 * Math.sin(s.stroke)) : 0), t, 0.15);
  const e = au.vol.effects;
  if (!s || e <= 0.01) return;
  const beat = Math.floor(s.beat / Math.PI);                            // (a rustle down, a rustle up: louder as they fan harder)
  if (beat !== v.leaf) { v.leaf = beat; if (s.fan > 0.05) au._burst(beat & 1 ? 2400 : 1900, 0.42, 0.055 * s.fan * k / e, 0.7); }
  s.crack -= f.dt * (0.25 + 2.2 * s.tmp) * dev.pwK;                     // the roots tick as they heat and cool
  if (s.crack <= 0) { s.crack = 0.35 + ((f.t * 7.31) % 1) * 1.3; au._burst(900 + ((f.t * 3.7) % 1) * 1500, 0.02, 0.035 * k / e, 6); }
  if (v.tick !== v.heard) { v.heard = v.tick; au._burst(2300, 0.03, 0.07 * k / e, 9); }
}

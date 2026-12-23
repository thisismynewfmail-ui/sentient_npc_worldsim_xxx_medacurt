// kind_mindseye.js - the Mind's-Eye Lathe: one spine. It roots in the floor behind the slab, climbs behind it as a stem and
// bows over its head; four pairs of ribs come round from the stem and hold a leaning pane of clouded resin; below, the
// same spine runs forward along the floor and rises as the back of a tall chair, whose two horns carry the whiskers.
//
// WHAT EACH PART SHOWS: the lines on the pane - st.des (the drawing's progress) of st.kind (the machine it is a plan of);
// the two long filaments from the horns to the pane - where the line is being drawn now; the whiskers at her temples -
// they rest on her skin while she draws, and curl away when lifted (hold.wh) or resting (st.rest); a filament that strays
// - a line drawn false (hold.fl); the three pieces in the resin - the lock's order (st.clue.frags); the shelf - st.tools;
// the bladder on the stem - is the slab fed (st.on, the deck's power).
import * as THREE from 'three';
import { c01, rawCol, setHex, seeded, hashKey, mergeX, withAttr, sweep, pathArc, sac, seatGeo, vertebralArch, ribBand, longBone, boneKnot, rootFlare,
  tendonWrap, conduit, carapace } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, in metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const SLAB = [0, 1.36, -1.45], TILT = -0.14, SW = 0.7, SH = 1.1;             // the pane's middle, its lean, its half sizes
const STEM = [[0, -0.02, -1.78], [0, 0.42, -1.92], [0, 1.1, -1.98], [0, 1.9, -2.02], [0, 2.52, -1.93], [0, 2.86, -1.62], [0, 2.8, -1.32]];
const KEEL = [[0, 0.16, -1.84], [0, 0.09, -1.3], [0, 0.075, -0.7], [0, 0.1, -0.1], [0, 0.22, 0.42], [0, 0.6, 0.66]];
const RC = 0.35;                                                               // (the couch's own back leans 0.17: 0.52 in all)
const HORN = [0.37, 1.5, 0.3];                                               // a horn's tip, where its whiskers root (x mirrored)
const SHELF = [0.95, 1.0, -0.5];
const FAN = 5, PENS = 2, SHELF_N = 4;
const FRAG_AT = [[-0.36, 0.5], [0.34, 0.12], [-0.22, -0.52]];                  // the three pieces in the resin (slab frame)
const inSlab = (u, v, d = 0) => {                                             // a point of the pane, in the device's frame
  const c = Math.cos(TILT), s = Math.sin(TILT);
  return [SLAB[0] + u, SLAB[1] + v * c - d * s, SLAB[2] + v * s + d * c];
};
// the pane's outline: grown, not cut - a tall leaf with an uneven edge. a: 0 at its right, turning up
const edge = (a) => {
  const c = Math.cos(a), s = Math.sin(a), k = 1 + 0.018 * Math.sin(a * 5 + 0.7) + 0.012 * Math.sin(a * 9 + 2);
  const e = 0.42, x = Math.sign(c) * Math.pow(Math.abs(c), e), y = Math.sign(s) * Math.pow(Math.abs(s), e);
  return [SW * x * k * (1 - 0.1 * y), SH * y * k];
};

// ---------------------------------------------------------------------------------------- the drawing: a plan in strokes
// A plan of the machine st.kind names, as fine lines on the pane: each family of machine its own figure, each kind its own
// numbers (seeded by its name), with the ground line, the measures and the small marks of a working drawing. In the pane's
// frame, metres; drawn from the bottom (her side) up.
const FAMILY = { berth: 'rack', frame: 'ribs', cocoon: 'pod', loom: 'wheel', memory: 'halo', cradle: 'chair', organ: 'pipes', dynamo: 'wheel', maw: 'jaw', vine: 'tree',
  echo: 'bell', skinvat: 'vat', rest: 'chair', nexus: 'halo', mindseye: 'slate', lung: 'vat', bellows: 'vat', ganglion: 'tree', carousel: 'wheel', stepmill: 'wheel',
  arbour: 'tree', orchard: 'tree', lattice: 'halo', murmur: 'pipes', galvanic: 'rack', shelfward: 'rack', somnarium: 'pod', ignition: 'jaw', vigil: 'bell', palate: 'jaw', yoke: 'wheel', galley: 'ribs' };
const FAMILIES = ['rack', 'ribs', 'pod', 'wheel', 'halo', 'chair', 'pipes', 'jaw', 'tree', 'bell', 'vat', 'slate'];
const SEGS = 460;                                                              // (the longest plan is 386 line pieces)
function planOf(kind) {
  const key = typeof kind === 'string' && kind ? kind : 'x', h = hashKey(key), rnd = seeded(h % 99991 + 3), out = [];
  const fam = Object.prototype.hasOwnProperty.call(FAMILY, key) ? FAMILY[key] : FAMILIES[h % FAMILIES.length];
  const line = (pts, w = 0.006) => out.push({ pts, w });
  const both = (pts, w) => { line(pts, w); line(pts.map((p) => [-p[0], p[1]]), w); };
  const arc = (cx, cy, rx, ry, a0, a1, w = 0.006, n = 26) => { const p = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]); } line(p, w); };
  const curve = (pts, w, n = 14) => {                                           // (a uniform spline through the points)
    const p = [], m = pts.length - 1, at = (i) => pts[i < 0 ? 0 : i > m ? m : i];
    for (let i = 0; i <= n; i++) {
      const t = i / n * m, j = Math.min(m - 1, Math.floor(t)), u = t - j, a = at(j - 1), b = at(j), c = at(j + 1), d = at(j + 2), q = [0, 0];
      for (let k = 0; k < 2; k++) q[k] = 0.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * u * u * u);
      p.push(q);
    }
    line(p, w);
  };
  const curve2 = (pts, w, n) => { curve(pts, w, n); curve(pts.map((p) => [-p[0], p[1]]), w, n); };
  const spine = (y0, y1, x = 0, n = 11) => { for (let i = 0; i < n; i++) { const y = y0 + (y1 - y0) * i / n, d = (y1 - y0) / n, r = 0.05 - 0.02 * i / n; line([[x - r, y], [x - r * 0.7, y + d * 0.7], [x + r * 0.7, y + d * 0.7], [x + r, y], [x - r, y]], 0.005); } };
  const B = 0.013, y0 = -0.72;                                                 // (B: the figure's own outline, bold enough to read across the hall)
  // the ground, its hatching, the measure under it
  line([[-0.56, y0], [0.56, y0]], 0.009);
  for (let i = 0; i < 14; i++) { const x = -0.54 + i * 0.08; line([[x, y0], [x - 0.035, y0 - 0.05]], 0.004); }
  line([[-0.42, y0 - 0.12], [0.42, y0 - 0.12]], 0.004); both([[0.42, y0 - 0.15], [0.42, y0 - 0.09]], 0.004); both([[0.42, y0 - 0.12], [0.39, y0 - 0.105]], 0.004);
  const k = () => 0.9 + 0.2 * rnd();
  if (fam === 'wheel') {
    const r = 0.36 * k(), cy = y0 + r + 0.2;
    both([[0.1, y0], [0.05, cy]], B); both([[0.3, y0], [0.06, cy - 0.03]], 0.006);
    arc(0, cy, r, r, -Math.PI / 2, TAU - Math.PI / 2, B, 40); arc(0, cy, r * 0.86, r * 0.86, -Math.PI / 2, TAU - Math.PI / 2, 0.005, 36); arc(0, cy, 0.07, 0.07, 0, TAU, 0.008, 18);
    const n = 8 + (h % 3) * 2; for (let i = 0; i < n; i++) { const a = i / n * TAU; curve([[Math.cos(a) * 0.07, cy + Math.sin(a) * 0.07], [Math.cos(a + 0.2) * r * 0.5, cy + Math.sin(a + 0.2) * r * 0.5], [Math.cos(a) * r * 0.86, cy + Math.sin(a) * r * 0.86]], 0.006, 6); }
    curve2([[0.04, cy + r + 0.02], [0.2, cy + r + 0.2], [0.12, cy + r + 0.42], [0, cy + r + 0.5]], B); spine(cy + r + 0.05, cy + r + 0.48);
  } else if (fam === 'vat' || fam === 'pod' || fam === 'bell') {
    const w = (fam === 'bell' ? 0.42 : 0.34) * k(), t = fam === 'pod' ? 0.95 : 0.7;
    const out1 = fam === 'bell' ? [[w, y0 + 0.24], [w * 0.8, y0 + 0.4], [w * 0.62, y0 + 0.8], [w * 0.3, y0 + 1.1], [0, y0 + 1.16]] : [[0.08, y0 + 0.1], [w, y0 + 0.3], [w * 1.05, y0 + 0.3 + t * 0.5], [w * 0.7, y0 + 0.2 + t], [0.05, y0 + 0.3 + t]];
    both([[0.16, y0], [0.12, y0 + 0.16]], B); curve2(out1, B, 18); curve2(out1.map((p) => [p[0] * 0.86, p[1] * 0.97 + y0 * 0.03]), 0.005, 16);
    for (let i = 1; i < 7; i++) { const y = y0 + 0.24 + i * 0.12; arc(0, y, w * (0.95 - 0.08 * Math.abs(i - 3)), 0.03, Math.PI, TAU, 0.005, 12); }
    if (fam === 'bell') arc(0, y0 + 0.2, 0.07, 0.07, 0, TAU, 0.008, 16); else spine(y0 + 0.36, y0 + 0.2 + t * 0.9);
    curve2([[0.03, y0 + 1.2], [0.16, y0 + 1.36], [0.08, y0 + 1.5], [0, y0 + 1.54]], 0.009);
  } else if (fam === 'pipes' || fam === 'ribs' || fam === 'rack') {
    const n = fam === 'ribs' ? 7 : 6, top = 1.35 * k();
    spine(y0 + 0.04, y0 + top, 0, 16);
    for (let i = 0; i < n; i++) {
      const y = y0 + 0.18 + i * (top - 0.3) / n, f = Math.sin((i + 1) / (n + 1) * Math.PI);
      if (fam === 'ribs') curve2([[0.04, y + 0.1], [0.24 + 0.18 * f, y + 0.13], [0.3 + 0.2 * f, y - 0.02], [0.18 + 0.12 * f, y - 0.12]], 0.009, 10);
      else if (fam === 'rack') { both([[0.05, y + 0.04], [0.46, y + 0.04], [0.46, y - 0.04], [0.05, y - 0.04]], 0.008); curve2([[0.1, y + 0.03], [0.25, y - 0.02], [0.42, y + 0.02]], 0.005, 6); }
      else { const x = 0.09 + i * 0.075, hh = 0.5 + 0.85 * Math.abs(Math.cos(i * 0.5 + (h % 5) * 0.1)); both([[x - 0.026, y0 + 0.12], [x - 0.026, y0 + hh], [x, y0 + hh + 0.05], [x + 0.026, y0 + hh], [x + 0.026, y0 + 0.12]], 0.008); both([[x - 0.02, y0 + 0.24], [x + 0.02, y0 + 0.28]], 0.005); }
    }
  } else if (fam === 'halo' || fam === 'chair' || fam === 'slate') {
    const s = k();
    line([[-0.02, y0], [0.02, y0 + 0.36], [-0.2, y0 + 0.4], [-0.24, y0 + 0.04]], B); curve([[0.02, y0 + 0.36], [0.16, y0 + 0.62], [0.26, y0 + 0.98 * s]], B); curve([[0.07, y0 + 0.34], [0.22, y0 + 0.6], [0.32, y0 + 0.96 * s]], 0.006);
    line([[0.02, y0], [0.14, y0 + 0.3], [0.24, y0]], 0.008); for (let i = 0; i < 6; i++) line([[0.06 + i * 0.035, y0 + 0.42 + i * 0.09], [0.13 + i * 0.034, y0 + 0.4 + i * 0.09]], 0.005);
    if (fam === 'slate') { line([[-0.52, y0 + 0.1], [-0.42, y0 + 1.2], [-0.36, y0 + 1.19], [-0.46, y0 + 0.09], [-0.52, y0 + 0.1]], B); for (let i = 0; i < 5; i++) curve([[0.24, y0 + 0.94], [0, y0 + 1.1 - i * 0.06], [-0.38, y0 + 1.0 - i * 0.17]], 0.004, 12); }
    else { curve([[0.3, y0 + 0.9], [0.34, y0 + 1.3], [0.08, y0 + 1.5], [-0.08, y0 + 1.36]], 0.009); const n = fam === 'halo' ? 3 : 1; for (let i = 0; i < n; i++) arc(-0.06, y0 + 1.2, 0.26 - i * 0.07, 0.09 - i * 0.022, 0, TAU, i ? 0.005 : B, 28); if (fam === 'halo') for (let i = 0; i < 9; i++) line([[-0.3 + i * 0.06, y0 + 1.16], [-0.3 + i * 0.06, y0 + 1.04]], 0.004); }
  } else if (fam === 'jaw') {
    curve2([[0.05, y0 + 0.1], [0.4, y0 + 0.2], [0.46, y0 + 0.6], [0.3, y0 + 0.72]], B, 16); curve2([[0.04, y0 + 1.3], [0.38, y0 + 1.2], [0.44, y0 + 0.9], [0.3, y0 + 0.78]], B, 16);
    for (let i = 0; i < 6; i++) { const x = 0.03 + i * 0.048; both([[x, y0 + 0.4 + i * 0.05], [x + 0.022, y0 + 0.52 + i * 0.04], [x + 0.044, y0 + 0.4 + i * 0.05]], 0.007); both([[x, y0 + 1.08 - i * 0.05], [x + 0.022, y0 + 0.96 - i * 0.04], [x + 0.044, y0 + 1.08 - i * 0.05]], 0.007); }
    spine(y0 + 1.3, y0 + 1.56, 0, 5);
  } else {                                                                     // the tree
    curve([[0.02, y0], [-0.06, y0 + 0.4], [0.05, y0 + 0.8], [0, y0 + 1.4]], B, 20); curve([[0.09, y0], [0.02, y0 + 0.4], [0.1, y0 + 0.8], [0.03, y0 + 1.4]], 0.007, 20);
    for (let i = 0; i < 7; i++) { const s = i % 2 ? 1 : -1, y = y0 + 0.34 + i * 0.15, l = (0.44 - i * 0.03) * k(); curve([[0.03, y], [s * l * 0.6, y + 0.14], [s * l, y + 0.02]], 0.009, 10); arc(s * l, y - 0.05, 0.045, 0.065, Math.PI / 2, TAU + Math.PI / 2, 0.007, 12); }
  }
  // the marks: a column of small signs, leaders to the figure, a height measure; seeded, no two plans alike
  line([[0.56, y0], [0.56, y0 + 1.42]], 0.004); line([[0.53, y0 + 1.42], [0.59, y0 + 1.42]], 0.004);
  for (let i = 0; i < 9; i++) {
    const s = i % 2 ? 1 : -1, y = y0 + 0.2 + i * 0.145, x = s * (0.49 - 0.02 * rnd());
    line([[s * 0.3, y + 0.05 * rnd()], [x - s * 0.05, y + 0.03], [x, y + 0.03]], 0.0035);
    for (let j = 0; j < 3; j++) { const gx = x - s * 0.03 * j, a = rnd(); line(a < 0.4 ? [[gx, y], [gx + 0.012, y - 0.026], [gx - 0.01, y - 0.03]] : a < 0.7 ? [[gx - 0.01, y - 0.004], [gx + 0.01, y - 0.028]] : [[gx, y - 0.002], [gx, y - 0.03], [gx + 0.012, y - 0.018]], 0.004); }
  }
  for (let i = 0; i < 3; i++) arc(FRAG_AT[i][0], FRAG_AT[i][1], 0.15, 0.15, i, i + 4.4, 0.0035, 20);          // (each piece in the resin ringed: this is what she was given)
  return out;
}
// the drawing's buffer: quads flat on the pane, rewritten only when another machine is drawn. `at`: where the line is after
// i pieces (the filaments' tips follow it)
const PLANS = new Map();                                                       // (kind -> its plan, laid out once: a hive has some fifty kinds)
function laid(kind) {
  let L = PLANS.get(kind);
  if (L) return L;
  const pos = new Float32Array(SEGS * 12), at = new Float32Array((SEGS + 1) * 2);
  let n = 0;
  for (const s of planOf(kind)) for (let i = 0; i + 1 < s.pts.length && n < SEGS; i++, n++) {
    const a = s.pts[i], b = s.pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * s.w / 2, ny = dx / l * s.w / 2, ex = dx / l * s.w * 0.3, ey = dy / l * s.w * 0.3, o = n * 12;
    pos[o] = a[0] + nx - ex; pos[o + 1] = a[1] + ny - ey; pos[o + 3] = a[0] - nx - ex; pos[o + 4] = a[1] - ny - ey;
    pos[o + 6] = b[0] + nx + ex; pos[o + 7] = b[1] + ny + ey; pos[o + 9] = b[0] - nx + ex; pos[o + 10] = b[1] - ny + ey;
    at[n * 2] = a[0]; at[n * 2 + 1] = a[1]; at[n * 2 + 2] = b[0]; at[n * 2 + 3] = b[1];
  }
  L = { pos, at, n };
  if (PLANS.size > 80) PLANS.clear();
  PLANS.set(kind, L);
  return L;
}
function drawing() {
  const pos = new Float32Array(SEGS * 12), nor = new Float32Array(SEGS * 12), uv = new Float32Array(SEGS * 8), idx = new Uint16Array(SEGS * 6), at = new Float32Array((SEGS + 1) * 2);
  for (let i = 0; i < SEGS; i++) { const v = i * 4, j = i * 6; idx[j] = v; idx[j + 1] = v + 1; idx[j + 2] = v + 2; idx[j + 3] = v + 2; idx[j + 4] = v + 1; idx[j + 5] = v + 3; }
  for (let i = 0; i < SEGS * 4; i++) { nor[i * 3 + 2] = 1; uv[i * 2] = i & 1; uv[i * 2 + 1] = (i >> 1) & 1; }
  const g = new THREE.BufferGeometry(), P = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('position', P); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.setDrawRange(0, 0);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1.4);
  const d = { geo: g, at, n: 0, kind: null, write(kind) {
    const L = laid(kind);
    d.kind = kind; pos.set(L.pos); at.set(L.at); d.n = L.n; P.needsUpdate = true;
  } };
  return d;
}

// ---------------------------------------------------------------------------------------- the shelf's tools
// six plain shapes stand for everything the hands bring (a stolen tool of iron and wood): by the item's name
const TOOL = [[/hoe|rake|scythe|sickle/, 0], [/pick|axe/, 1], [/shovel|spade/, 2], [/hammer|mallet|maul/, 3], [/shear|scissor|tong|plier/, 4]];
function toolOf(key) { const s = String(key); for (const t of TOOL) if (t[0].test(s)) return t[1]; return 5; }
function toolShapes() {
  const st = (a, b, r, r1 = r) => sweep([a, b], (t) => r + (r1 - r) * t, { radial: 6, nseg: 3, cap: true, q: 1 }), flat = (pts, r, k = 0.3) => sweep(pts, r, { radial: 6, nseg: 6, cap: true, q: 1, profile: (a) => [Math.cos(a), k * Math.sin(a)] });
  const haft = () => st([0, 0, 0], [0, 0.4, 0.02], 0.013, 0.011);
  return [[haft(), flat([[0, 0.39, 0.02], [0.05, 0.41, 0.02], [0.11, 0.36, 0.02]], (t) => 0.014 + 0.02 * t)],
    [haft(), flat([[-0.15, 0.34, 0.02], [0, 0.41, 0.02], [0.15, 0.34, 0.02]], (t) => 0.006 + 0.018 * Math.sin(Math.PI * t))],
    [haft(), flat([[0, 0.38, 0.02], [0, 0.46, 0.03], [0, 0.55, 0.02]], (t) => 0.012 + 0.045 * Math.sin(Math.PI * (0.2 + 0.7 * t)), 0.2)],
    [haft(), st([-0.07, 0.39, 0.02], [0.07, 0.39, 0.02], 0.028)],
    [flat([[-0.05, 0, 0], [0.03, 0.2, 0], [-0.02, 0.4, 0]], 0.011, 0.5), flat([[0.05, 0, 0], [-0.03, 0.2, 0.01], [0.02, 0.4, 0.01]], 0.011, 0.5)],
    [sweep(pathArc([0, 0.09, 0], 0.075, 0, TAU, 20, 'z'), 0.014, { closed: true, radial: 5, nseg: 16, q: 1 }), st([-0.06, 0.09, 0], [0.06, 0.09, 0], 0.006), st([0, 0.03, 0], [0, 0.19, 0], 0.005)],
  ].map((l) => mergeX(l.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0))));
}
const TOOL_V = 1100, TOOL_I = 5400;
function toolRack(shapes) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array(TOOL_V * 3), nor = new Float32Array(TOOL_V * 3), uv = new Float32Array(TOOL_V * 2), idx = new Uint16Array(TOOL_I);
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.setDrawRange(0, 0); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(SHELF[0], SHELF[1] + 0.2, SHELF[2]), 0.6);
  return { geo: g, was: null, n: 0, write(list) {
    let nv = 0, ni = 0;
    const n = Math.min(SHELF_N, list.length);
    for (let i = 0; i < n; i++) {
      const s = shapes[toolOf(list[i])], P = s.attributes.position, N = s.attributes.normal, U = s.attributes.uv, I = s.index;
      if (nv + P.count > TOOL_V || ni + I.count > TOOL_I) break;
      const a = 0.34 + 0.05 * (i % 2), c = Math.cos(a), sn = Math.sin(a), z0 = SHELF[2] - 0.2 + i * 0.13, x0 = SHELF[0] - 0.12;                            // (each leans outward on the shelf's back)
      for (let k = 0; k < P.count; k++) {
        const x = P.getZ(k), y = P.getY(k), z = P.getX(k), o = (nv + k) * 3;                                                                                // (turned edge on to her: side by side)
        pos[o] = x0 + x * c + y * sn; pos[o + 1] = SHELF[1] + 0.045 - x * sn + y * c; pos[o + 2] = z0 + z * 0.75;
        nor[o] = N.getZ(k) * c + N.getY(k) * sn; nor[o + 1] = -N.getZ(k) * sn + N.getY(k) * c; nor[o + 2] = N.getX(k);
        uv[(nv + k) * 2] = U.getX(k); uv[(nv + k) * 2 + 1] = U.getY(k);
      }
      for (let k = 0; k < I.count; k++) idx[ni + k] = nv + I.getX(k);
      nv += P.count; ni += I.count;
    }
    for (const k of ['position', 'normal', 'uv']) g.attributes[k].needsUpdate = true;
    g.index.needsUpdate = true; g.setDrawRange(0, ni); this.n = ni;
  } };
}

// ---------------------------------------------------------------------------------------- shapes the shaders move
function paneGeo(q) {
  const na = q < 1 ? 20 : 36, nr = q < 1 ? 1 : 3, pos = [], nor = [], uv = [], aT = [], aW = [], aK = [], idx = [];
  for (let s = 0; s < 2; s++) {
    const base = pos.length / 3, sd = s ? -1 : 1;
    for (let j = 0; j <= nr; j++) for (let i = 0; i <= na; i++) {
      const [x, y] = edge(i / na * TAU), r = j / nr, th = 0.028 * Math.sqrt(Math.max(0, 1 - r ** 6)) + 0.006 * Math.sin(x * 9 * r + 2) * Math.cos(y * 6 * r) * (1 - r);
      pos.push(x * r, y * r, sd * th); const e = r ** 5; nor.push(x / SW * e, y / SH * e, sd * (1 - 0.7 * e)); uv.push(x * r, y * r); aT.push(0); aW.push(1 - r); aK.push(0);
    }
    for (let j = 0; j < nr; j++) for (let i = 0; i < na; i++) { const v = base + j * (na + 1) + i, w = v + na + 1; if (s) idx.push(v, v + 1, w, w, v + 1, w + 1); else idx.push(v, w, v + 1, w, w + 1, v + 1); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('aT', new THREE.Float32BufferAttribute(aT, 1)); g.setAttribute('aW', new THREE.Float32BufferAttribute(aW, 1)); g.setAttribute('aK', new THREE.Float32BufferAttribute(aK, 1));
  g.setIndex(idx); g.normalizeNormals();
  return g;
}
function shapes(g) {
  if (g.meyePane) return;
  g.meyePane = paneGeo(1); g.meyePaneFar = paneGeo(0.4);
  // a piece of an alien machine: a broken curve of rib with its socket
  g.meyeFrag = mergeX([sweep(pathArc([0, 0, 0], 0.085, 0.4, 4.3, 14, 'z'), (t) => 0.02 - 0.009 * t, { radial: 5, nseg: 10, cap: true, q: 1 }), sweep(pathArc([0, 0, 0], 0.035, 0, TAU, 12, 'z'), 0.009, { radial: 4, nseg: 10, closed: true, q: 1 }),
    ...[0.8, 1.7, 2.6, 3.5].map((a) => sweep([[Math.cos(a) * 0.045, Math.sin(a) * 0.045, 0], [Math.cos(a + 0.15) * 0.08, Math.sin(a + 0.15) * 0.08, 0]], 0.006, { radial: 3, nseg: 1, q: 1 }))]
    .map((x) => withAttr(withAttr(withAttr(x, 'aT', 0), 'aW', 0), 'aK', 0)));
  g.meyeSac = sac({ r: [0.12, 0.19, 0.11], seg: 14, ring: 10, stalk: 0, q: 0.8 });
  toolShapes().forEach((t, i) => { g['meyeTool' + i] = t; });
}

const SIDE = [-1, 1];
// frame()'s two near parts, functions of their own (small enough for the engine to keep their numbers unboxed)
function pens(D, dev, v, f, run) {
  const s = v.s, dt = f.dt, e = f.occ[0], h = e && e.hold ? e.hold : null, n = v.draw.n;
    // 5. where the line is now, and the two filaments there: they scratch back and forth over its last hand's breadth. Drawing
    // false, one strays off it and comes back
    const m = D._model(e), work = m && run && s.rest < 0.6 && s.fadeK === 1 && s.des < 0.995 && (!h || h.wh !== 0) ? 1 : 0;
    s.scratch += (work - s.scratch) * (1 - Math.exp(-dt * 2));
    s.tick += dt * 0.55; if (s.tick > 1) s.tick -= 1;
    s.bend += ((h && h.fl ? work : 0) - s.bend) * (1 - Math.exp(-dt * 1.5));
    const T = v.pt;
    for (let i = 0; i < PENS; i++) {
      const p = v.pen[i], back = Math.floor((i ? 1 - s.tick : s.tick) * 9);
      let j = s.lines - back - i * 3; if (j < 0) j = 0; if (j > n) j = n;
      const wx = s.scratch > 0.05 ? v.draw.at[j * 2] : (i ? 0.3 : -0.3), wy = s.scratch > 0.05 ? v.draw.at[j * 2 + 1] : -0.95, ea = 1 - Math.exp(-dt * 7);
      p.x += (wx + (i ? s.bend * 0.09 * Math.sin(f.t * 1.7) : 0) - p.x) * ea; p.y += (wy + (i ? s.bend * 0.06 * Math.sin(f.t * 1.3 + 1) : 0) - p.y) * ea;
      const c = Math.cos(TILT), sn = Math.sin(TILT), t0 = T[0];
      t0.x = SLAB[0] + p.x; t0.y = SLAB[1] + p.y * c - 0.045 * sn; t0.z = SLAB[2] + p.y * sn + 0.045 * c;
      D._toWorld(dev, t0); D._toWorld(dev, T[1].copy(v.horn[i]));
      v.wh.set(FAN * 2 + i, T[1], t0, 0.13, 0.007);
    }
}
function whiskers(D, dev, v, f) {
  const s = v.s, T = v.pt, e = f.occ[0], h = e && e.hold ? e.hold : null, m = D._model(e), dt = f.dt;
    // 6. the whiskers: on her skin at the temples; lifted or resting they curl back to the horns
    const down = m && (!h || h.wh !== 0) && s.rest < 0.9 ? 1 : 0;
    s.lift += (1 - down - s.lift) * (1 - Math.exp(-dt * 2.5));
    for (let i = 0; i < 2; i++) {
      const sd = i ? 1 : -1, root = D._toWorld(dev, T[2].copy(v.horn[i]));
      for (let j = 0; j < FAN; j++) {
        const tip = T[3], a = (j - 2) * 0.5, o = T[4];
        o.x = sd * (HORN[0] - 0.05 - 0.012 * j); o.y = HORN[1] - 0.05 - 0.03 * j; o.z = HORN[2] - 0.05 + 0.02 * a + 0.006 * Math.sin(f.t * 1.1 + j + i * 2);
        D._toWorld(dev, o);
        if (m) { tip.x = sd * 4.35; tip.y = 4.5 + a * 0.85; tip.z = -1.2 - Math.abs(a) * 0.5; m.j.head.localToWorld(tip); } else tip.copy(o);
        tip.x += (o.x - tip.x) * s.lift; tip.y += (o.y - tip.y) * s.lift; tip.z += (o.z - tip.z) * s.lift;
        v.wh.set(i * FAN + j, root, tip, -0.06, 0.0042);
      }
    }
    v.wh.commit();
    if (m) D._raise(m, 0.22 + 0.3 * s.k * s.des);
}
const KIND = {
  tier: 'standard', at: [0, 1.3, -0.7], far: true,
  seats: [seat(0, 0.55, 0.1)], pose: 'mindseye',
  standin: { on: 'engaged', off: 'doze', mix: [['endure', 0.2]] },
  demo: { st: { on: 1, des: 0.72, rest: 0, smear: 0, tools: ['iron_hoe', 'iron_pickaxe', 'compass'], kind: 'loom', clue: { frags: [1, 0, 2] } },
    st2: { on: 1, des: 1, rest: 0, smear: 0, tools: ['shears', 'iron_shovel', 'hammer', 'compass'], kind: 'organ', clue: { frags: [2, 1, 0] } }, occ: 1, hold: { wh: 1 } },
  reads: ['on', 'des', 'rest', 'smear', 'tools', 'kind'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.4, 4.7, 0.14, 1.75, 2.6], detail: [0.05, 1.45, -0.35, 2.3, 1.45, 0.14], cam: [4.4, 1.9, -0.12],
  beacons: [[0, 1.4, -1.45, 1.6, 'glow', (d) => c01(d.sm.on) * d.glowK * (0.35 + 0.65 * c01(d.st.des))]],
  pick: [[-0.85, 0, -2.15, 0.85, 2.95, -1.1], [-0.5, 0, -0.5, 0.5, 1.6, 0.85], [0.7, 0, -0.85, 1.2, 1.4, -0.15]],
  service: { apply: ['tap', [0, 1.5, -1.25], 'design_slate'], tools: ['lift', [0.95, 1.0, -0.5]], collect: ['lift', [0.55, 0.62, -1.2], 'design_slate'], restart: ['probe', [0.62, 1.1, -1.7], 'wand'] },
  sound: { r: 12, fn: 'mindseye' },

  parts(q) {
    const far = q < 1, Q = far ? 0.4 : 0.6, LB = far ? 0.4 : 0.45, bone = [], chitin = far ? bone : [], glow = [];
    // the stem, bowed over the pane's head, and the keel along the floor: one line of vertebrae
    if (far) {
      bone.push(sweep(STEM, (t) => 0.13 - 0.075 * t, { radial: 5, segs: 5, q: 1 }), sweep(KEEL, 0.075, { radial: 4, segs: 3, q: 1 }));
    } else {
      bone.push(vertebralArch(STEM, { q: 0.4, pitch: 0.34, scale: (t) => 1.3 - 0.75 * t, vert: { r: 0.09, h: 0.15, proc: 0.13, trans: 0.09 }, back: [0, 0, -1] }));
      chitin.push(sweep(STEM, (t) => 0.1 - 0.05 * t, { radial: 7, segs: 6, q: 1 }));
      bone.push(vertebralArch(KEEL, { q: 0.36, pitch: 0.42, scale: (t) => 0.85 - 0.15 * t, vert: { r: 0.08, h: 0.17, proc: 0.08, trans: 0.08 }, back: [0, 1, 0] }));
      chitin.push(sweep(KEEL, 0.05, { radial: 5, nseg: 9, q: 1 }));                                        // (the cord both are strung on)
      bone.push(rootFlare([0, 0, -1.78], [0, 1, 0], 0.13, { q: 0.75, nv: 6, seg: 14, seed: 5, roots: 4, spread: 2.4, h: 0.32 }));
    }
    // the ribs that hold the pane: from the stem out and round to its edge, each tip a finger over the rim
    for (let i = 0; i < 4; i++) for (const s of SIDE) {
      const v = [-0.78, -0.26, 0.3, 0.84][i], ey = v * SH / 1.1, wx = SW * (1 - 0.1 * v) * (s < 0 ? 1 : 0.985);
      const root = [s * 0.05, [0.62, 1.18, 1.74, 2.3][i], [-1.95, -1.99, -2.02, -1.99][i]], a = inSlab(s * (wx + 0.05), ey + 0.05, -0.12), b = inSlab(s * (wx + 0.055), ey, 0.01), c = inSlab(s * (wx - 0.09), ey - 0.05, 0.06);
      bone.push(ribBand([root, [s * wx * 0.62, (root[1] + a[1]) / 2 + 0.05, Math.min(root[2], a[2]) - 0.07], a, b, c], 0.046 - 0.004 * i, { q: Q, segs: far ? 5 : 11, tip: 0.35, keelSide: s, up: [0, 1, 0], aK: i }));
      if (!far) { chitin.push(boneKnot(root, 0.075, { q: 0.4, seed: 20 + i * 2 + s }), ...(i % 3 ? [] : [tendonWrap([a, b, c], 0.05, 0.6, 0.036, { q: 0.4, turns: 1.6, a0: i })])); }
    }
    // the rim: a dark lip grown round the pane, knuckled at its foot
    const rim = []; for (let i = 0; i < 40; i++) { const [x, y] = edge(i / 40 * TAU); rim.push(inSlab(x, y)); }
    chitin.push(sweep(rim, (t) => 0.03 + 0.012 * Math.sin(t * TAU * 7) ** 2, { closed: true, radial: far ? 4 : 6, nseg: far ? 28 : 50, q: 1 }));
    // the bowed tip looks down on the pane: a little hood of bands
    if (!far) chitin.push(carapace([[0, 2.46, -1.97], [0, 2.76, -1.8], [0, 2.89, -1.56], [0, 2.84, -1.32], [0, 2.7, -1.2]], (t) => 0.15 - 0.1 * t, { q: 0.4, n: 6 }));
    // the pane's feet: two bones to the keel; the tray the finished slates drop into, at her right
    for (const s of SIDE) bone.push(longBone([s * 0.05, 0.12, -1.5], inSlab(s * 0.45, -SH + 0.02), { q: LB, r: 0.032, knobs: 1, seed: 9 + s }));
    const tray = sweep([[0.36, 0.42, -1.24], [0.56, 0.38, -1.16], [0.76, 0.44, -1.24]], (t) => 0.05 + 0.04 * Math.sin(Math.PI * t), { q: Q, radial: 8, segs: 12, cap: true, profile: (a) => [Math.cos(a) * 1.3, Math.sin(a) * 0.35] });
    chitin.push(tray); if (!far) bone.push(ribBand([[0.1, 0.12, -1.3], [0.4, 0.2, -1.2], [0.56, 0.36, -1.18]], 0.026, { q: 0.6 }));
    // the chair: the library's couch (its heights are the poses'), its back high and leaned with her, the spine running up it
    const chair = seatGeo('couch', { q: far ? 0.3 : 0.42, tall: 0.9, arm: [0.8, 0.33] }), hz = chair.hinge, lay = (g) => g.rotateX(RC).translate(hz[0], hz[1], hz[2] + 0.1);
    bone.push(chair.frame.translate(0, 0, 0.1), lay(chair.back)); chitin.push(chair.pad.translate(0, 0, 0.1), lay(chair.backPad));
    // the seat's skirt: a dark lip grown round the cushion's tray (and round the anchor's own slab), standing on the keel
    const lip = []; for (let i = 0; i < 20; i++) { const a = i / 20 * TAU, c = Math.cos(a), sn = Math.sin(a); lip.push([Math.sign(c) * Math.pow(Math.abs(c), 0.45) * 0.455, 0.45, Math.sign(sn) * Math.pow(Math.abs(sn), 0.45) * 0.455 + 0.01]); }
    chitin.push(sweep(lip, (t) => 0.075 + 0.012 * Math.sin(t * TAU * 9), { closed: true, radial: far ? 4 : 6, nseg: far ? 12 : 32, q: 1, up: [0, 1, 0], profile: (a) => [Math.cos(a) * 0.9, Math.sin(a) * 0.55] }));
    if (!far) bone.push(boneKnot([0, 0.22, 0.02], 0.15, { q: 0.4, seed: 12 }), ...SIDE.map((sd) => longBone([sd * 0.06, 0.16, 0.05], [sd * 0.34, 0.4, 0.05], { q: 0.45, r: 0.03, knobs: 1, seed: 14 + sd })));
    // the horns: out of the chair's back beside her head, their tips turned in; the whiskers root there
    for (const s of SIDE) {
      const path = [[s * 0.2, 0.92, 0.72], [s * 0.4, 1.12, 0.76], [s * 0.47, 1.4, 0.58], [s * HORN[0], HORN[1], HORN[2]]];
      bone.push(sweep(path, (t) => 0.034 - 0.02 * t, { q: Q, radial: 7, segs: 14, cap: true, knot: 0.25 }));
      if (!far) { chitin.push(boneKnot([s * HORN[0], HORN[1], HORN[2]], 0.026, { q: 0.4, seed: 40 + s }), tendonWrap(path, 0.02, 0.22, 0.034, { q: 0.4, turns: 2.4 }));
        // the soft cuffs on the rests: a padded band over each wrist, its ends grown into the rest
        const cx = s * 0.33, cz = 0.17; chitin.push(sweep([[cx - 0.075, 0.8, cz], [cx - 0.085, 0.89, cz], [cx, 0.95, cz], [cx + 0.085, 0.89, cz], [cx + 0.075, 0.8, cz]], 0.036, { q: 0.7, radial: 8, segs: 40, cap: true, profile: (a) => [Math.cos(a) * 0.4, Math.sin(a)], up: [0, 0, 1] })); }
    }
    // the shelf: a bone out of the keel, a dished plate with a low back
    bone.push(longBone([0.04, 0.1, -0.5], [0.62, 0.42, -0.5], { q: LB, r: 0.034, seed: 3 }), longBone([0.62, 0.42, -0.5], [SHELF[0], SHELF[1] - 0.04, SHELF[2]], { q: LB, r: 0.03, seed: 4, knobs: 1 }));
    if (!far) bone.push(boneKnot([0.62, 0.42, -0.5], 0.052, { q: 0.6, seed: 6 }));
    chitin.push(sweep([[SHELF[0], SHELF[1], SHELF[2] - 0.3], [SHELF[0], SHELF[1] - 0.012, SHELF[2]], [SHELF[0], SHELF[1], SHELF[2] + 0.3]], (t) => 0.15 + 0.03 * Math.sin(Math.PI * t), { q: Q, radial: 10, segs: 10, cap: true, up: [0, 1, 0], profile: (a) => [0.16 * Math.sin(a), Math.cos(a)] }));
    if (!far) for (let i = 0; i < 5; i++) { const z = SHELF[2] - 0.26 + i * 0.13; bone.push(ribBand([[SHELF[0] + 0.05, SHELF[1], z], [SHELF[0] + 0.16, SHELF[1] + 0.08, z], [SHELF[0] + 0.14, SHELF[1] + 0.24, z]], 0.02, { q: 0.45, up: [0, 0, 1] })); }
    // the nerve hose: from the bladder on the stem down round the pane's foot to the keel (what feeds the slab)
    if (!far) {
      const hose = conduit([[-0.14, 1.36, -2.02], [-0.36, 0.9, -1.96], [-0.4, 0.42, -1.72], [-0.22, 0.16, -1.36], [-0.06, 0.11, -1.0]], 0.034, { q: 0.36, collarEvery: 0.7, flare: [0.6, 0.8], seed: 3 });
      chitin.push(hose.sheath); bone.push(hose.collars);
      // seams of light: up the stem's flanks to the pane, along the keel to her chair
      for (const s of SIDE) {
        glow.push(sweep(STEM.slice(1, 6).map((p) => [s * 0.09, p[1], p[2] + 0.05]), 0.006, { radial: 3, segs: 8, q: 1 }));
        glow.push(sweep(KEEL.slice(1, 5).map((p) => [s * 0.085, p[1] - 0.02, p[2]]), 0.005, { radial: 3, segs: 6, q: 1 }));
        glow.push(sweep([[s * 0.4, 1.12, 0.725], [s * 0.455, 1.4, 0.555], [s * HORN[0], HORN[1] + 0.012, HORN[2] - 0.005]], 0.004, { radial: 3, segs: 9, q: 1 }));
      }
    }
    return { base: far ? { bone } : { bone, chitin, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.slab = new THREE.Group(); v.slab.position.set(SLAB[0], SLAB[1], SLAB[2]); v.slab.rotation.x = TILT; v.grp.add(v.slab);
    const slabNear = D._nearGroup(v, v.slab);
    // the pane: pale clouded resin, lit from within by what is drawn on it
    v.paneDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.3, 0.34, 0.31), uAlpha: 0.72, uVeinC: rawCol(0.16, 0.2, 0.17), uVein: 0.45, uInnerC: dev.u.uGlowC, uInner: 0, uSeed: dev.seed % 13 });
    const pane = D._mesh(S.g.meyePane, S.m.membF, v.paneDv, v.slab);
    pane.renderOrder = 8; D._farGeo(v, pane, S.g.meyePaneFar);
    // the drawing on it
    v.draw = drawing(); D._own && D._own.push(v.draw.geo);
    v.lineDv = { uColor: dev.u.uGlowC.clone(), uI: 0 }; v.cfgWas = null;                       // (the Looks' slate glow; else the machine's own)
    v.lines = D._mesh(v.draw.geo, S.m.glow, v.lineDv, v.slab); v.lines.renderOrder = 11; v.lines.position.z = 0.036;
    // the three pieces in the resin, each with its own light (the lock's order is read off them)
    v.fragDv = { uColor: v.lineDv.uColor, uI: 1 };
    v.frags = D._inst(S.g.meyeFrag, S.m.glow, v.fragDv, 3, slabNear, true); v.frags.renderOrder = 10;
    const m4 = new THREE.Matrix4(), e = new THREE.Euler(), qn = new THREE.Quaternion(), one = new THREE.Vector3();
    for (let i = 0; i < 3; i++) v.frags.setMatrixAt(i, m4.compose(new THREE.Vector3(FRAG_AT[i][0], FRAG_AT[i][1], 0.03), qn.setFromEuler(e.set(0, 0, i * 2.1 + dev.seed % 6)), one.setScalar([1.15, 1, 1.3][i])));
    v.frags.instanceMatrix.needsUpdate = true;
    v.fk = [0.01, 0.01, 0.01];
    // the bladder on the stem: it fills and gives as long as the slab is fed
    v.sacDv = { uLL: dev.u.uLL, uPh: 0, uAmp: 0.001, uK: 1.5 };
    v.sac = D._mesh(S.g.meyeSac, S.m.mv('flesh', 'BREATHE'), v.sacDv, near); v.sac.position.set(-0.13, 1.5, -2.03);
    // the shelf's tools
    v.rack = toolRack([0, 1, 2, 3, 4, 5].map((i) => S.g['meyeTool' + i])); D._own && D._own.push(v.rack.geo);
    v.toolMesh = D._mesh(v.rack.geo, S.m.metal, dev.u, near);
    // the whiskers: two fans of threads from the horns to her temples, and a long filament from each horn to the pane, its tip
    // where the line is being drawn (world space, near only)
    v.wh = D._flex(FAN * 2 + PENS, 8, 3, S.m.cart, dev.u, v.att);
    v.pt = []; for (let i = 0; i < 7; i++) v.pt.push(new THREE.Vector3());
    v.horn = SIDE.map((s) => new THREE.Vector3(s * HORN[0], HORN[1], HORN[2]));
    v.pen = [new THREE.Vector3(-0.2, -0.7, 0.05), new THREE.Vector3(0.2, -0.7, 0.05)];
    v.s = { des: 0.001, lift: 0.501, fade: 1.001, dim: 0.501, clock: 0.001, scratch: 0.001, tick: 0.001, bend: 0.001, rest: 0.001, k: 0.001, fadeK: 1, lines: 0, first: 1 };
    v.up = new THREE.Vector3(0, 1, 0);
    v.smearWas = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, s = v.s, dt = f.dt, e = f.occ[0], h = e && e.hold ? e.hold : null;
    const run = st.on !== false && st.on !== 0, rest = c01(st.rest === true ? 1 : st.rest);
    sm.on += ((run ? 1 : 0) - sm.on) * (1 - Math.exp(-dt * 1.4));
    if (v.cfgWas !== dev.cfg) { v.cfgWas = dev.cfg; v.lineDv.uColor.copy(dev.u.uGlowC); if (dev.cfg && typeof dev.cfg.slate === 'string') setHex(v.lineDv.uColor, dev.cfg.slate); }
    // 1. the drawing: the lines come as st.des rises; another machine or a smear: what was there runs and fades (2 s), then the new one
    const des = c01(st.des), smear = st.smear ? 1 : 0, away = v.draw.n > 0 && (st.kind !== v.draw.kind || (smear && !v.smearWas) || des < s.des - 0.2);
    if (away && s.fade > 0.999) s.fade = 0.998;
    if (s.fade < 0.999) { s.fade -= dt * 0.5; if (s.fade <= 0) { s.fade = 1.001; s.des = 0.001; v.draw.n = 0; } }
    v.smearWas = smear;
    if (!v.draw.n) { v.draw.write(st.kind || 0); if (s.first) { s.des = des + 0.0001; s.first = 0; } }
    const fade = s.fade < 0.999 ? s.fade : 1;
    s.des += (des - s.des) * (fade < 1 ? 0 : 1 - Math.exp(-dt * 1.1));
    const n = v.draw.n, shown = Math.floor(s.des * n + 0.5);
    v.draw.geo.setDrawRange(0, (shown > n ? n : shown) * 6);
    v.lines.position.y = -0.1 * (1 - fade); v.lines.scale.y = 1 - 0.08 * (1 - fade); v.lines.scale.x = 1 + 0.05 * (1 - fade);
    // (drawn on the side of the pane the eye is on: seen from behind it shows through, mirrored)
    const cx = f.cam.x - dev.ox, cz = f.cam.z - dev.oz, side = cx * dev.sin + cz * dev.cos < SLAB[2] ? -1 : 1;
    v.lines.position.z = 0.036 * side;
    // 2. the lights: all through glowStep, dimmed to 0.15 at rest
    s.dim += ((1 - 0.85 * rest) * (0.12 + 0.88 * sm.on) - s.dim) * (1 - Math.exp(-dt * 1.5));
    pulseStep(dev, 0.3, f);
    const pw = 0.94 + 0.06 * Math.sin(dev.ph), k = s.dim * dev.glowK * pw;
    v.lineDv.uI += glowStep(1.5 * k * fade * fade - v.lineDv.uI);
    v.paneDv.uInner += glowStep((0.1 + 0.3 * s.des) * k - v.paneDv.uInner);
    if (!f.full) return;
    // 3. the pieces: lit in the lock's order, one after another, then a pause (each at rest at 0.3)
    const order = st.clue ? st.clue.frags : null, no = Array.isArray(order) ? order.length : 0;
    s.clock = (s.clock + dt) % 5.4;
    const at = Math.floor(s.clock / 0.9), lit = at < no && s.clock - at * 0.9 < 0.6 ? order[at] : -1, col = v.frags.instanceColor.array;
    for (let i = 0; i < 3; i++) { v.fk[i] += glowStep((i === lit ? 1.25 : 0.3) * k - v.fk[i]); col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = v.fk[i]; }
    v.frags.instanceColor.needsUpdate = true; v.frags.position.z = side < 0 ? -0.06 : 0;
    // 4. the bladder, the shelf
    v.sacDv.uPh = dev.ph; v.sacDv.uAmp += (0.018 * sm.on * dev.pwK * (1 - 0.6 * rest) - v.sacDv.uAmp) * (1 - Math.exp(-dt * 1.5));
    if (v.rack.was !== st.tools) { v.rack.was = st.tools; v.rack.write(Array.isArray(st.tools) ? st.tools : NONE); }
    s.lines = shown; s.fadeK = fade; s.rest = rest; s.k = k;
    pens(D, dev, v, f, run); whiskers(D, dev, v, f);
  },
};
const NONE = [];
export default KIND;

// ---- its voice: the slab's hum, and a dry scratching while a line creeps (2 to 4 strokes a second)
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 58 + dev.seed % 7; o2.type = 'triangle'; o2.frequency.value = 87.6 + dev.seed % 7; lp.type = 'lowpass'; lp.frequency.value = 220;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, next: 0, n: 0, nodes: [o, o2, lp, gain] };
  }
  const s = v ? v.s : null, S = dev.snd;
  S.gain.gain.setTargetAtTime(0.035 * k * (s ? s.dim : 0), c.currentTime, 0.4);
  if (s && s.scratch > 0.3 && f.t >= S.next) {
    S.n++; S.next = f.t + 0.27 + 0.2 * Math.abs(Math.sin(S.n * 2.3));
    const e = au.vol.effects;
    if (e > 0.01) au._burst(2600 + 500 * Math.sin(S.n * 1.7), 0.06, 0.04 * k * c01(dev.cfg && dev.cfg.scratch !== undefined ? dev.cfg.scratch : 0.5) / e, 4);
  }
}

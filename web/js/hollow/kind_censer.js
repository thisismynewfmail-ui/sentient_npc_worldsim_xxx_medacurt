// The Lull Censer: a ribcage grown shut round a flask of resin, swinging on a backbone over a gallery of the ward. On the
// floor, a lectern grown of the same bone, and a cord that climbs from its lever to the spine's root in the vault.
//
// WHAT EACH PART SHOWS: the swing - it works (a braked, capped, stopped or dark one hangs still); the crown of tines - the
// ward's disquiet (st.dq); the glass belt - the resin left (st.ch) and its crack (st.crack); the ember behind the gills -
// charge and power; the ribs drawing in and the haze - a breath (st.br, st.hz); the shutters over the gills - the cap (st.cap).
//
// THE BODY HANGS AWAY FROM ITS ANCHOR: the tile's g.h (cells, world axes) goes from the console to the cell its gills are
// in. In the ward's galleries the vault is three cells over that cell's floor; in the deep pens (g.h less than LOW_H up) one:
// there a small one hangs on a short spine. The console, the cord and the spine's root depend on it, so they are a variant.
import * as THREE from 'three';
import { num, c01, rawCol, setHex, seeded, mergeX, latheX, sweep, around, pathArc, vessel, vertebralArch, rootFlare, boneKnot, longBone, ribBand } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep } from './kinds_common.js';

const H0 = [2, 5, 1.5], LOW_H = 4.5;                        // where it hangs when the tile does not say; the pens' low vault
const CEIL = 3, CEIL_LOW = 1, SMALL = 0.54;               // the vault over the hang cell's floor; a small one's scale
const CHAIN = 1.9, CHAIN_LOW = 0.34;                      // the spine's length (metres of its own)
const GILL_Y = -1.0;                                      // the gills' middle under the neck
const SLITS = 6, TINES = 12, PUFFS = 26;
const SWING = 6 * Math.PI / 180, SWING_HZ = 1 / 8, DRAW_S = 2, LIFE = 40;
const LEVER = [0.3, 1.2, -0.3];                           // the chain pull (the server's Keeper, chores.js)
const VIOLET = '#b48cff', AMBER = '#e6a861';

const lowOf = (h) => h[1] < LOW_H;
const ceilOf = (h) => h[1] + (lowOf(h) ? CEIL_LOW : CEIL);
const hangOf = (dev) => { const h = dev.g && dev.g.h; return Array.isArray(h) && h.length > 2 && Number.isFinite(h[0]) && Number.isFinite(h[1]) && Number.isFinite(h[2]) ? h : H0; };

// a curved plate of the wall between the bearings a0 and a1, following a profile [[r, y], ...], `bow` metres proud in its middle
function panel(a0, a1, prof, bow, q) {
  const nu = q < 0.7 ? 2 : 5, nv = prof.length - 1, g = new THREE.PlaneGeometry(1, 1, nu, nv), P = g.attributes.position, U = g.attributes.uv;
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const u = i / nu, a = a0 + (a1 - a0) * u, r = prof[j][0] + bow * Math.sin(Math.PI * u), k = j * (nu + 1) + i;
    P.setXYZ(k, Math.cos(a) * r, prof[j][1], Math.sin(a) * r);
    U.setXY(k, u * (a1 - a0) * prof[j][0], prof[j][1]);
  }
  g.computeVertexNormals();
  return g;
}

// a pointed scale of the carapace: a panel round the bearing a, `half` wide at its root and closing to its tip
function scale(a, half, prof, bow) {
  const g = panel(-1, 1, prof, 0, 1), P = g.attributes.position, nu = 5, nv = prof.length - 1;
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const v = j / nv, u = i / nu * 2 - 1, w = half * (v < 0.35 ? 0.86 + 0.4 * v : Math.sqrt(1 - (v - 0.35) / 0.65)) + 0.004, r = prof[j][0] + bow * (1 - u * u) + 0.045 * v * v, b = a + u * w;
    P.setXYZ(j * (nu + 1) + i, Math.cos(b) * r, prof[j][1], Math.sin(b) * r);
  }
  g.computeVertexNormals();
  return g;
}

// a flat one: hung from its root at the origin, its tip down and standing off toward -z, a keel along it
function leaf(half, h) {
  const nu = 4, nv = 5, g = new THREE.PlaneGeometry(1, 1, nu, nv), P = g.attributes.position, U = g.attributes.uv;
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const v = j / nv, u = i / nu * 2 - 1, w = half * (v < 0.4 ? 0.9 + 0.25 * v : Math.sqrt(1 - (v - 0.4) / 0.6)) + 0.006, k = j * (nu + 1) + i;
    P.setXYZ(k, u * w, -h * v, -0.05 * (1 - Math.abs(u)) - 0.07 * v * v);
    U.setXY(k, u * w, h * v);
  }
  g.computeVertexNormals();
  return g;
}

// ---- the hanging body, y = 0 at the closing of the neck, hanging down. (Its shapes keep the channels their shaders read, so
// they are made here once for all censers, not in parts().)
const RIB_R = [[0.13, 0.0], [0.33, -0.05], [0.65, -0.3], [0.7, -0.6], [0.6, -1.1], [0.455, -1.54], [0.43, -1.94], [0.47, -2.12], [0.31, -2.4], [0.08, -2.62]];
function bodyBone(q, len) {
  const far = q < 0.7, out = [chainBone(len, q).translate(0, len, 0)], rnd = seeded(17);
  // six ribs from the neck, over the shoulder and down past the gills and the glass, knotted under the foot
  for (let i = 0; i < SLITS; i++) {
    const a = (i + 0.5) / SLITS * TAU, tw = 0.1;
    const path = RIB_R.map(([r, y], k) => { const b = a + tw * Math.sin(k * 0.8); return [Math.cos(b) * r, y - 0.02 * rnd(), Math.sin(b) * r]; });
    out.push(ribBand(path, 0.07, { q: far ? 0.45 : 0.7, segs: 8, tip: 0.45, k: 0.42, keel: 0.5, keelSide: 1, up: [0, 1, 0], twist: 0.5 }));
  }
  if (!far) {
    // the hoops that hold the glass, the lip of the shoulder
    for (const [y, r, w] of [[-1.53, 0.4, 0.024], [-1.99, 0.4, 0.024]]) out.push(sweep(pathArc([0, y, 0], r, 0, TAU, 24), w, { q: 0.7, closed: true, radial: 5, segs: 13 }));
    out.push(boneKnot([0, -2.56, 0], 0.13, { q: 0.6, seed: 9, sy: 0.6 }));
  }
  // the crown: twelve tines out of the shoulder, bent outward and up, no two alike; their tips tremble (aW); short under a low vault
  for (let i = 0; i < TINES; i++) {
    if (far && i % 2) continue;
    const a = i / TINES * TAU, L = (i % 2 ? 0.7 : 1.12) * (0.9 + 0.2 * rnd()) * (len < 1 ? 0.6 : 1), c = Math.cos(a), s = Math.sin(a), lean = (i % 2 ? 0.26 : 0.4) + 0.08 * rnd();
    const at = (r, y) => [c * r, y, s * r];
    const g = sweep([at(0.46, -0.32), at(0.64, -0.25), at(0.64 + lean * 0.75, -0.25 + L * 0.4), at(0.64 + lean * 0.62, -0.25 + L)], (t) => 0.046 * (1 - 0.95 * Math.pow(t, 0.8)) + 0.014 * Math.exp(-(((t - 0.1) / 0.06) ** 2)),
      { q: far ? 0.45 : 0.75, radial: 5, segs: 7, cap: true, up: [0, 1, 0] });
    const T = g.attributes.aT.array, W = g.attributes.aW.array, K = g.attributes.aK.array;
    for (let k = 0; k < T.length; k++) { W[k] = Math.pow(T[k], 1.7); K[k] = 1 + i * 1.7; }
    g.userData.sway = true;
    out.push(g);
  }
  for (const g of out) if (!g.userData.sway && g.attributes.aW) g.attributes.aW.array.fill(0);
  return mergeX(out);
}
function bodyChitin(q) {
  const far = q < 0.7, out = [], half = TAU / SLITS * 0.33;
  // the collar and the shoulder, stepped like a carapace
  out.push(latheX([[0.09, 0.05], [0.15, 0.02], [0.175, -0.05], [0.15, -0.09], [0.36, -0.14], [0.39, -0.17], [0.36, -0.2], [0.54, -0.27], [0.58, -0.32], [0.55, -0.37], [0.46, -0.42]], { q, seg: 20 }));
  // the wall: six plates with the gills between them, straight-sided
  const wall = [[0.55, -0.37], [0.6, -0.55], [0.575, -0.8], [0.51, -1.1], [0.42, -1.4], [0.385, -1.53]];
  for (let i = 0; i < SLITS; i++) {
    const a = (i + 0.5) / SLITS * TAU;
    out.push(panel(a - half, a + half, wall, 0.02, q));
    if (far) continue;
    // scales lapped down each plate, over the shoulder's edge and under the glass
    out.push(scale(a - 0.2, 0.3, [[0.4, -0.13], [0.6, -0.24], [0.66, -0.4], [0.665, -0.62]], 0.03), scale(a + 0.2, 0.3, [[0.4, -0.12], [0.61, -0.23], [0.675, -0.42], [0.67, -0.68]], 0.03));
    out.push(scale(a - 0.13, 0.27, [[0.6, -0.6], [0.63, -0.74], [0.59, -0.92], [0.53, -1.1]], 0.03), scale(a + 0.14, 0.25, [[0.585, -0.72], [0.6, -0.86], [0.54, -1.06], [0.47, -1.26]], 0.03), scale(a - 0.08, 0.28, [[0.53, -0.98], [0.545, -1.1], [0.48, -1.3], [0.41, -1.5]], 0.03));
    out.push(scale(i / SLITS * TAU, 0.44, [[0.4, -1.97], [0.47, -2.06], [0.44, -2.2], [0.3, -2.42]], 0.03));
  }
  // the edges of each gill: two raked blades
  if (!far) for (let i = 0; i < SLITS; i++) for (const k of [-1, 1]) {
    const p = (r, y, d) => { const a = i / SLITS * TAU + k * d; return [Math.cos(a) * r, y, Math.sin(a) * r]; };
    out.push(ribBand([p(0.55, -0.42, 0.15), p(0.585, -0.62, 0.145), p(0.53, -1.0, 0.15), p(0.4, -1.5, 0.16)], 0.034, { q: 0.45, segs: 5, tip: 0.6, keel: 0, radial: 5, k: 0.3, up: [Math.cos(i / SLITS * TAU), 0, Math.sin(i / SLITS * TAU)] }));
  }
  // what burns inside it: a ribbed column, black against its own light
  if (!far) out.push(latheX([[0.05, -0.36], [0.13, -0.5], [0.09, -0.58], [0.15, -0.7], [0.1, -0.79], [0.15, -0.92], [0.1, -1.01], [0.13, -1.14], [0.08, -1.24], [0.1, -1.4], [0.3, -1.5]], { q: 0.45, seg: 14 }));
  // the foot under the glass, and three hooked claws curling out of it (pointed, never a drop)
  out.push(latheX([[0.385, -1.52], [0.38, -1.55], [0.28, -1.56]], { q, seg: 20 }), latheX([[0.38, -1.97], [0.42, -2.03], [0.34, -2.18], [0.35, -2.23], [0.24, -2.36], [0.25, -2.41], [0.05, -2.56]], { q, seg: 18 }));
  for (let i = 0; i < 3; i++) {
    const a = (i + 0.25) / 3 * TAU, p = (r, y, d = 0) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r], s = 1 + 0.16 * (i - 1);
    out.push(sweep([p(0.05, -2.42), p(0.1, -2.72), p(0.3 * s, -3.0 * (0.98 + 0.02 * s), 0.1), p(0.58 * s, -2.96, 0.24), p(0.7 * s, -2.7, 0.36), p(0.58 * s, -2.54, 0.42), p(0.48 * s, -2.62, 0.4)], (t) => 0.075 * Math.pow(1 - t, 0.75) + 0.002, { q: far ? 0.45 : 0.8, radial: 7, segs: 11, cap: true, knot: 0.25 }));
  }
  return mergeX(out);
}
// its light: a vein in each gill's depth and one down each edge, joined under the shoulder
function bodyGlow() {
  const out = [];
  for (let i = 0; i < SLITS; i++) {
    const p = (r, y, d = 0) => { const a = i / SLITS * TAU + d; return [Math.cos(a) * r, y, Math.sin(a) * r]; };
    for (const k of [-1, 1]) out.push(sweep([p(0.16, -0.43, 0.1 * k), p(0.2, -0.72, 0.3 * k), p(0.19, -1.0, -0.26 * k), p(0.22, -1.22, 0.2 * k), p(0.19, -1.43, 0)], (t) => 0.013 - 0.006 * t + 0.004 * Math.sin(9 * t + k), { q: 1, radial: 3, segs: 9 }));
    for (const k of [-1, 1]) out.push(sweep([p(0.56, -0.45, k * 0.115), p(0.575, -0.65, k * 0.115), p(0.52, -1.02, k * 0.12), p(0.4, -1.46, k * 0.13)], (t) => 0.0085 - 0.004 * t, { q: 1, radial: 3, segs: 7 }));
  }
  return mergeX(out);
}
// the spine it hangs by: from the vault (y 0) down to the neck (y -len), thinning, the last vertebra a jaw round the collar
function chainBone(len, q) {
  const far = q < 0.7, path = [[0, 0.06, 0], [0.03, -len * 0.33, 0.01], [-0.02, -len * 0.7, 0], [0, -len - 0.02, 0]];
  if (far) return sweep(path, (t) => 0.1 - 0.035 * t, { q: 1, radial: 5, segs: 8, knot: 0.4 });
  const out = [vertebralArch(path, { q: 0.5, pitch: 0.22, scale: (t) => 1.3 - 0.55 * t, vert: { r: 0.075, h: 0.115, proc: 0.15, trans: 0.1 }, back: [0, 0, 1] })];
  for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.4, p = (r, y) => [Math.cos(a) * r, y - len, Math.sin(a) * r]; out.push(ribBand([p(0.05, 0.16), p(0.15, 0.11), p(0.2, -0.03), p(0.17, -0.12)], 0.04, { q: 0.6, segs: 22, tip: 0.35, up: [0, 1, 0] })); }
  return mergeX(out);
}
// the cap: six shutters that lie folded on the shoulder and slide down over the gills
function shutters() {
  const out = [];
  for (let i = 0; i < SLITS; i++) { const a = i / SLITS * TAU; out.push(panel(a - 0.21, a + 0.21, [[0.6, 0.02], [0.645, -0.05], [0.66, -0.3], [0.57, -0.75], [0.46, -1.13]], 0.02, 1)); }
  out.push(sweep(pathArc([0, 0.0, 0], 0.61, 0, TAU, 20), 0.022, { q: 0.7, closed: true, radial: 4, segs: 9 }));
  return mergeX(out);
}
function crack() {
  const out = [], pt = (a, y) => [Math.cos(a) * 0.352, y, Math.sin(a) * 0.352];
  for (const p of [[[-1.35, -1.6], [-1.22, -1.7], [-1.4, -1.8], [-1.25, -1.91], [-1.33, -1.97]], [[-1.4, -1.8], [-1.66, -1.76], [-1.8, -1.86]], [[-1.25, -1.91], [-1.02, -1.86], [-0.9, -1.95]]]) out.push(sweep(p.map(([a, y]) => pt(a, y)), (t) => 0.011 * (1.1 - 0.8 * t), { q: 0.6, radial: 4, segs: 26, cap: true, profile: (a) => [Math.cos(a), 0.5 * Math.sin(a)] }));
  return mergeX(out);
}
function shapes(g) {
  if (g.censerChitin) return;
  for (const [k, len] of [['', CHAIN], ['Low', CHAIN_LOW / SMALL]]) { g['censerBone' + k] = bodyBone(1, len); g['censerBoneFar' + k] = bodyBone(0.45, len); }
  g.censerChitin = bodyChitin(1); g.censerChitinFar = bodyChitin(0.45); g.censerGlow = bodyGlow();
  g.censerCap = shutters(); g.censerCrack = crack();
  const v = vessel({ q: 0.9, seg: 22, wall: 0.02, cap: null, profile: [[0.32, 0], [0.345, 0.05], [0.35, 0.22], [0.342, 0.38], [0.32, 0.44]] });
  g.censerGlass = v.glass; g.censerFluid = v.fluid;
}

// ---- the lectern over the anchor block, its lever, port and grate; the cord; the root in the vault. h: g.h in this frame
function statics(q, h) {
  const far = q < 0.7, bone = [], chitin = [], glow = [], top = ceilOf(h), low = lowOf(h), put = far ? chitin : bone;
  // four corner spines leaning in, joined by ribs; plates between; the block is inside
  const foot = 0.56, hd = 0.5;
  for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
    // (the back two rise on over the slab, bow toward each other and end in points: the reader stands between horns)
    const path = [[sx * (foot + 0.1), 0, sz * (foot + 0.1)], [sx * (foot + 0.015), 0.3, sz * (foot + 0.015)], [sx * (hd + 0.045), 0.8, sz * (hd + 0.045)]]
      .concat(sz > 0 ? [[sx * (hd + 0.05), 1.25, 0.56], [sx * 0.52, 1.7, 0.5], [sx * 0.36, 2.05, 0.3], [sx * 0.2, 2.16, 0.06]] : [[sx * (hd + 0.04), 1.08, -(hd + 0.05)]]);
    if (far) chitin.push(sweep(path, 0.06, { q: 1, radial: 4, segs: 3 }));
    else bone.push(sweep(path, (t) => (sz > 0 ? 0.07 * (1 - 0.92 * Math.pow(t, 1.6)) : 0.066 - 0.02 * t), { q: 1, radial: 6, segs: 11, knot: 0.5, cap: true }), rootFlare([sx * (foot + 0.1), 0, sz * (foot + 0.1)], [0, 1, 0], 0.05, { q: 0.45, seed: 3 + sx + 2 * sz, h: 0.12, seg: 10, nv: 5 }));
  }
  chitin.push(new THREE.BoxGeometry(1.07, 1.02, 1.07).translate(0, 0.51, 0));               // (the block is inside)
  for (let k = 0; k < 4; k++) {
    const m = new THREE.Matrix4().makeRotationY(k * Math.PI / 2);
    // five lapped plates a side, hung from the slab, pointed and standing off at their tips
    if (!far) for (const [x, w, y, h1, z] of [[-0.3, 0.27, 0.98, 0.88, 0.545], [0.3, 0.27, 0.98, 0.82, 0.55], [0, 0.29, 1.0, 0.62, 0.575]]) chitin.push(leaf(w, h1).translate(x, y, -z).applyMatrix4(m));
    if (!far) for (const s of [-1, 1]) bone.push(ribBand([[s * 0.53, 0.98, -0.56], [s * 0.36, 0.8, -0.61], [s * 0.2, 0.42, -0.62], [s * 0.16, 0.06, -0.63]], 0.032, { q: 0.45, segs: 9, tip: 0.3, keelSide: s, up: [0, 0, -1] }).applyMatrix4(m));
  }
  // the top: a sloped slab with the port in it and the grate behind
  const slab = new THREE.Matrix4().makeRotationX(-0.14).setPosition(0, 1.075, 0);
  chitin.push(new THREE.BoxGeometry(1.12, 0.24, 1.12).translate(0, -0.085, 0).applyMatrix4(slab));
  if (!far) {
    bone.push(sweep(pathArc([0, 1.075, -0.33], 0.12, 0, TAU, 18), 0.028, { q: 0.7, closed: true, radial: 6, segs: 24 }));      // the port the resin is poured in
    chitin.push(latheX([[0.125, 1.08], [0.1, 1.04], [0.03, 1.035], [0, 1.035]], { q, seg: 14 }).translate(0, 0, -0.33));
    for (let i = -3; i <= 3; i++) bone.push(sweep([[i * 0.1, 1.105, 0.02], [i * 0.1, 1.17, 0.22], [i * 0.1, 1.165, 0.44]], 0.016, { q: 1, radial: 5, segs: 7, cap: true }));   // the grate
    { const c = 0.55, y = (z) => 1.115 + z * 0.141; bone.push(sweep([[-c, y(-0.5), -0.5], [-0.5, y(-c), -c], [0.5, y(-c), -c], [c, y(-0.5), -0.5], [c, y(0.5), 0.5], [0.5, y(c), c], [-0.5, y(c), c], [-c, y(0.5), 0.5]], 0.026, { q: 1, closed: true, radial: 5, nseg: 24 })); }
    glow.push(sweep([[-0.44, 1.06, -0.59], [-0.2, 1.05, -0.6], [0.2, 1.05, -0.6], [0.44, 1.06, -0.59]], 0.008, { q: 1, radial: 4, segs: 8 }));
    for (const s of [-1, 1]) glow.push(sweep([[s * 0.2, 0.97, -0.63], [s * 0.05, 0.62, -0.685], [s * 0.09, 0.3, -0.69], [s * 0.02, 0.12, -0.67]], 0.007, { q: 1, radial: 4, segs: 9 }));
    // the lever: a long bone in a yoke, a ring of bone hung from it, and the cord
    bone.push(boneKnot([0.3, 1.11, -0.12], 0.085, { q: 0.6, seed: 4, sy: 0.8 }), longBone([0.3, 1.14, -0.12], [LEVER[0], LEVER[1] + 0.09, LEVER[2] - 0.06], { q: 0.8, r: 0.024, knobs: 1, seed: 6 }));
    bone.push(sweep(pathArc([LEVER[0], LEVER[1] - 0.005, LEVER[2] - 0.06], 0.055, 0, TAU, 16, 'z'), 0.014, { q: 0.7, closed: true, radial: 5, segs: 40 }));
  }
  // the cord: up to a knuckle in the vault, then along under it to the spine's root, a bead of bone at every ell
  const hook = [LEVER[0] + 0.05, top - 0.12, LEVER[2] + 0.02], root = [h[0], top - 0.1, h[2]], mid = [(hook[0] + root[0]) / 2, top - (low ? 0.3 : 0.5), (hook[2] + root[2]) / 2];
  chitin.push(sweep([[LEVER[0], LEVER[1] + 0.09, LEVER[2] - 0.06], [LEVER[0] + 0.03, 2.2, LEVER[2] - 0.02], [hook[0], top - 0.6, hook[2]], hook], 0.013, { q: 1, radial: far ? 3 : 5, segs: 1.5 }), sweep([hook, mid, root], 0.013, { q: 1, radial: far ? 3 : 5, segs: 2 }));
  put.push(rootFlare([hook[0], top, hook[2]], [0, -1, 0], 0.05, { q: 0.45, seed: 12, h: 0.16, seg: 12, nv: 6 }));
  if (!far) for (let y = 2.3, i = 0; y < top - 0.7; y += 0.9, i++) bone.push(boneKnot([LEVER[0] + 0.035, y, LEVER[2] - 0.01], 0.034, { q: 0.45, seed: 40 + i, sy: 1.5 }));
  // the root of the spine: chitin gripping the vault, a crown of bone round where it leaves
  const rs = low ? 0.62 : 1;
  chitin.push(rootFlare([h[0], top + 0.01, h[2]], [0, -1, 0], 0.17 * rs, { q: far ? 0.45 : 0.7, seed: 8, spread: 3, h: 0.34 * rs, roots: 6, seg: 16 }));
  if (!far) bone.push(...around(5, (i) => ribBand([[0.42 * rs, 0, 0], [0.27 * rs, -0.12 * rs, 0], [0.16 * rs, -0.3 * rs, 0.02], [0.13 * rs, -0.46 * rs, 0]], 0.04 * rs, { q: 0.6, segs: 18, tip: 0.3, up: [0, 1, 0], aK: i })).map((g) => g.translate(h[0], top, h[2])));
  return { base: far ? { chitin } : { bone, chitin, glow } };
}

// its hang in its own frame: g.h turned back by the facing (whole cells: a clean key)
const local = (dev) => { const h = hangOf(dev), c = Math.round(dev.cos), s = Math.round(dev.sin); return [h[0] * c - h[2] * s, h[1], h[0] * s + h[2] * c]; };
const BEAM = [H0[0], H0[1] + 0.3, H0[2], 1.1, AMBER, null];      // (the beacon's place is this censer's own: written as its strength is asked for, just before it is read)
BEAM[5] = (dev) => {
  const h = hangOf(dev);
  BEAM[0] = h[0] * dev.cos - h[2] * dev.sin; BEAM[1] = h[1] + 0.1; BEAM[2] = h[0] * dev.sin + h[2] * dev.cos;
  return (0.25 + 0.5 * c01(dev.st.ch) + 0.4 * c01(dev.st.hz)) * (dev.st.cap ? 0.15 : 1) * dev.glowK;
};
const EXIT = [];                                                // each puff's bearing and reach (the same for all censers)
{ const r = seeded(77); for (let i = 0; i < PUFFS; i++) EXIT.push([(i % SLITS) / SLITS * TAU + (r() - 0.5) * 0.7, 2.6 + 3.6 * r(), r(), 2.6 + 1.6 * r()]); }

const KIND = {
  tier: 'fixture', far: true, batch: false,
  at: [0, 1.25, 0],
  atOf(dev, out) { const h = hangOf(dev); out.set(dev.pos[0] + 0.5 + h[0], dev.pos[1] + h[1], dev.pos[2] + 0.5 + h[2]); return out; },
  variant(dev) { const h = local(dev); return h.map((x) => Math.round(x * 2) / 2).join(','); },
  seats: [], pose: null,
  demo: { st: { on: 1, dq: 0.5, hz: 0, ch: 0.75, cap: 0, crack: 0, br: 2 }, st2: { on: 1, dq: 0.9, hz: 1, ch: 0.46, cap: 0, crack: 0, br: 3 }, occ: 0, g: { h: H0.slice() } },
  reads: ['on', 'dq', 'hz', 'ch', 'cap', 'crack', 'br'],
  budget: { draws: 10, drawsFar: 4, tris: 14000 },
  view: [4.0, 11.5, 0.03, 0.55, 2.4], detail: [2.0, 5.0, 1.5, 3.2, 0.5, -0.1], cam: [7, 3, 0.1],
  beacons: [BEAM],
  pick: [[-0.66, 0, -0.66, 0.66, 1.4, 0.66]],
  service: { refill: ['pour', [0, 1.0, -0.35], 'hush_resin'], breathe: ['lever', LEVER], restart: ['lever', LEVER], _: ['probe', [0.2, 1.05, -0.4], 'wand'] },
  sound: { r: 18, fn: 'censer' },

  parts(q, variant) {
    const h = typeof variant === 'string' ? variant.split(',').map(Number) : H0;
    return statics(q, h.length === 3 && h.every(Number.isFinite) ? h : H0);
  },

  build(D, dev, v) {
    const S = D.S, g = S.g, h = local(dev), low = lowOf(h), k = low ? SMALL : 1, len = low ? CHAIN_LOW / SMALL : CHAIN, L = low ? 'Low' : '';
    shapes(g);
    // the pendulum: turned about the spine's root in the vault
    v.swing = new THREE.Group(); v.swing.position.set(h[0], ceilOf(h), h[2]); v.swing.scale.setScalar(k); v.grp.add(v.swing);
    v.urn = new THREE.Group(); v.urn.position.set(0, -len, 0); v.swing.add(v.urn);
    const near = D._nearGroup(v, v.urn);
    v.boneDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.3, uPh: 0.01, uSw: 0.004 };
    D._farGeo(v, D._mesh(g['censerBone' + L], S.m.mv('bone', 'SWAY'), v.boneDv, v.urn), g['censerBoneFar' + L]);
    D._farGeo(v, D._mesh(g.censerChitin, S.m.chitin, dev.u, v.urn), g.censerChitinFar);
    v.cap = D._mesh(g.censerCap, S.m.chitin, dev.u, near);
    v.crack = D._mesh(g.censerCrack, S.m.chitin, dev.u, near); v.crack.visible = false;
    // the resin in its belt of smoked glass
    v.glass = new THREE.Group(); v.glass.position.set(0, -1.985, 0); near.add(v.glass);
    v.resin = { uLL: dev.u.uLL, uC0: rawCol(0.45, 0.3, 0.6), uC1: rawCol(0.7, 0.55, 0.35), uC2: rawCol(0.85, 0.7, 0.5), uLevel: 0.5, uFlow: 0.06, uBub: 0.12, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.92 };
    v.fluid = D._mesh(g.censerFluid, S.m.fluid, v.resin, v.glass);
    v.pane = { uLL: dev.u.uLL, uTint: rawCol(0.09, 0.06, 0.07), uAlpha: 0.34 };
    D._mesh(g.censerGlass, S.m.glassF, v.pane, v.glass).renderOrder = 9;
    // the ember behind the gills
    v.coalC = setHex(new THREE.Color(), AMBER);
    v.coalDv = { uColor: v.coalC, uI: 0 };
    v.veins = D._mesh(g.censerGlow, S.m.glow, v.coalDv, near); v.veins.renderOrder = 8;
    v.coal = D._mesh(g.quad, S.m.glowSoft, v.coalDv, v.urn); v.coal.position.set(0, GILL_Y + 0.05, 0); v.coal.scale.set(1.5, 2.0, 1); v.coal.renderOrder = 8;
    // the haze: twenty-six puffs in the world's own frame (they do not swing), each to its own bearing, turned to the camera
    v.hazeC = setHex(new THREE.Color(), VIOLET); v.tint = new THREE.Color(); v.warm = setHex(new THREE.Color(), AMBER); v.tintKey = '';
    v.hazeDv = { uColor: new THREE.Color(1, 1, 1), uI: 0 };
    v.puffs = D._inst(g.quad, S.m.haze, v.hazeDv, PUFFS, v.att, true); v.puffs.renderOrder = 11; v.puffs.visible = false; v.puffs.instanceColor.array.fill(0);
    v.m4 = new THREE.Matrix4(); v.p3 = new THREE.Vector3(); v.s3 = new THREE.Vector3();
    const w = hangOf(dev);
    v.from = new THREE.Vector3(dev.pos[0] + 0.5 + w[0], dev.pos[1] + ceilOf(w) + (GILL_Y - len) * k, dev.pos[2] + 0.5 + w[2]);
    v.floor = dev.pos[1] + 1.35; v.k = k;
    v.s = { t: (dev.seed % 800) / 100 + 0.01, amp: 0.01, dq: 0.01 + c01(dev.st.dq), ch: 0.01 + 0.98 * c01(dev.st.ch), hz: 0.01, cap: dev.st.cap ? 0.99 : 0.01, draw: 0.01, wait: 0.01, ph: 0.01, em: 0.01, end: 0.01 };
    v.br = Math.floor(num(dev.st.br)); v.creak = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, br = num(st.br), whole = Math.floor(br), braked = br - whole > 0.25;
    const works = st.on !== 0 && st.on !== false && !st.cap && !braked && dev.pwK > 0.12;
    // 1. the pendulum: eased to a stand by the brake, the cap, the dark
    s.amp += ((works ? 1 : 0.02) - s.amp) * (1 - Math.exp(-dt * (works ? 0.35 : 1.6)));
    s.t += dt; if (s.t > 800) s.t -= 800;
    const th = SWING * s.amp * Math.sin(TAU * SWING_HZ * s.t);
    v.swing.rotation.z = th; v.swing.rotation.x = 0.35 * SWING * s.amp * Math.sin(TAU * SWING_HZ * 0.5 * s.t + 1.1);
    // 2. the tines hear the ward: a tremor of seven a second, wider with its disquiet
    s.dq += (c01(st.dq) - s.dq) * (1 - Math.exp(-dt * 1.2));
    s.ph += TAU * 7 * dt; if (s.ph > TAU * 700) s.ph -= TAU * 700;
    v.boneDv.uPh = s.ph; v.boneDv.uSw = 0.003 + 0.03 * s.dq * dev.pwK;
    v.boneDv.uGlowI += glowStep(dev.u.uGlowI - v.boneDv.uGlowI);
    // 3. a breath: the ribs draw in for two seconds (told by the count, or by the effect: whichever comes first)
    if (whole > v.br && s.wait <= 0.02) { s.draw = DRAW_S; s.wait = 30; }
    v.br = whole;
    if (s.wait > 0.02) s.wait = Math.max(0.01, s.wait - dt);
    if (s.draw > 0.02) s.draw = Math.max(0.01, s.draw - dt);
    const pull = s.draw > 0.02 ? Math.sin(Math.PI * (1 - s.draw / DRAW_S)) : 0;
    v.urn.scale.x = v.urn.scale.z = 1 - 0.1 * pull; v.urn.scale.y = 1 + 0.03 * pull;
    s.hz += (c01(st.hz) - s.hz) * (1 - Math.exp(-dt * 0.5));
    // 4. the ember: its charge, its power, a slow pulse; out when the glass is dry
    const cracked = !!st.crack;
    const cf = dev.cfg, glow = Number.isFinite(cf.ember) ? c01(cf.ember) : 0.5;
    s.em = (s.em + TAU * 0.2 * dt * dev.look.pulseK) % TAU;
    const want = cracked || s.ch < 0.015 ? 0 : (0.3 + 0.4 * s.ch + 0.35 * s.hz) * (0.8 + 0.2 * Math.sin(s.em)) * (0.5 + 1.4 * glow) * dev.glowK * (st.on === 0 || st.on === false ? 0.25 : 1);
    v.coalDv.uI += glowStep(want - v.coalDv.uI);
    v.coal.visible = v.veins.visible = v.coalDv.uI > 0.004;
    if (v.coal.visible) { const far = 1 + 1.4 * c01((dev.dist - 20) / 28); v.coal.scale.set(1.5 * far, 2.0 * far, 1); D._face(v.coal, v.urn, f.cam); }    // (far off its halo stands out round the body)
    if (!f.full) return;
    // 5. the resin and its crack
    s.ch += (c01(st.ch) - s.ch) * (1 - Math.exp(-dt * (cracked ? 0.12 : 0.8)));
    v.resin.uLevel = 0.03 + 0.95 * s.ch; v.resin.uFlow = 0.05 + 0.3 * pull + (cracked ? 0.3 * Math.min(1, s.ch * 8) : 0);
    v.resin.uI += glowStep(0.4 * dev.glowK - v.resin.uI);
    v.fluid.visible = s.ch > 0.012;
    v.crack.visible = cracked;
    // 6. the shutters
    s.cap += ((st.cap ? 1 : 0) - s.cap) * (1 - Math.exp(-dt * 2.2));
    v.cap.position.y = -0.17 - 0.24 * s.cap; v.cap.scale.set(0.72 + 0.28 * s.cap, 0.13 + 0.87 * s.cap, 0.72 + 0.28 * s.cap);
    // 7. the haze: out of the gills, down and outward, thinning; never brighter than its density allows
    if (typeof cf.haze === 'string' && cf.haze !== v.tintKey) { v.tintKey = cf.haze; setHex(v.hazeC, cf.haze, VIOLET); }
    v.hazeDv.uI += glowStep(0.35 * s.hz * dev.look.hazeK - v.hazeDv.uI);
    const seen = v.hazeDv.uI > 0.004;
    v.puffs.visible = seen;
    if (!seen) return;
    const C = v.puffs.instanceColor.array, M = v.m4, P = v.p3, R = v.s3, F = v.from;
    for (let i = 0; i < PUFFS; i++) {
      const e = EXIT[i], p = ((D.time / LIFE + i / PUFFS + e[2] * 0.05) % 1 + 1) % 1, out = 1 - (1 - p) * (1 - p), fall = p * p * (3 - 2 * p), a = e[0] + 0.5 * p;
      const r = 0.45 * v.k + e[1] * out, size = 0.7 * v.k + e[3] * Math.pow(p, 0.7), kk = 2.3 * Math.sin(Math.PI * Math.pow(p, 0.55)) * (1 - 0.35 * p);
      P.set(F.x + Math.cos(a) * r, F.y + (v.floor + e[2] * 0.8 - F.y) * fall, F.z + Math.sin(a) * r);
      M.compose(P, f.cam.quaternion, R.set(size, size * 0.62, size));
      M.toArray(v.puffs.instanceMatrix.array, i * 16);
      v.tint.copy(v.hazeC).lerp(v.warm, 0.35 * p);
      const j = i * 3;
      C[j] += glowStep(v.tint.r * kk - C[j]); C[j + 1] += glowStep(v.tint.g * kk - C[j + 1]); C[j + 2] += glowStep(v.tint.b * kk - C[j + 2]);
    }
    v.puffs.instanceMatrix.needsUpdate = true; v.puffs.instanceColor.needsUpdate = true;
  },

  onFx(D, dev, v, m) {
    if (v && m.kind === 'hollow_haze' && m.on && v.s.wait <= 0.02) { v.s.draw = DRAW_S; v.s.wait = 30; }
  },
};
export default KIND;

// its voice: the spine creaks at each end of the swing, the tines rattle with the ward's unrest (its breath is fx.js's)
export function sound(D, dev, au, k, f) {
  const v = dev.vis, e = au.vol.effects;
  if (!v || !v.s || e <= 0.01) return;
  const s = v.s, side = Math.floor(s.t * SWING_HZ * 2 + 0.5);
  if (side !== v.creak) {
    v.creak = side;
    if (s.amp > 0.3) { au._burst(210 + (dev.seed % 60), 0.4, 0.05 * k * s.amp / e, 8, 'bandpass'); au._tone(58 + dev.seed % 9, 0.5, 0.012 * k * s.amp / e, 'triangle', 0.85); }
  }
  v.rattle = (v.rattle || 0) - f.dt;
  if (v.rattle <= 0 && s.dq > 0.3) { v.rattle = 0.09 + 0.5 * (1 - s.dq) * ((dev.seed + side * 7) % 5 + 1) / 5; au._burst(2600 + 90 * (side % 7), 0.025, 0.02 * k * s.dq / e, 11); }
}

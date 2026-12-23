// The Lull Censer: a ribcage grown shut round a flask of resin, swinging on a backbone over a gallery of the ward. On the
// floor, a root of the same spine that has swallowed the anchor block: a trunk of vertebrae leans over a small slab its ribs
// hold up, and its tip is the hook the cord runs through, from the lever to the vault and along it to the hanging spine.
//
// WHAT EACH PART SHOWS: the swing - it works (a braked, capped, stopped or dark one hangs still); the crown of tines - the
// ward's disquiet (st.dq); the glass belt - the resin left (st.ch) and its crack (st.crack); the ember deep in the gills -
// charge and power; the lever's dip, the cord's shiver, the ribs drawing in and the haze - a breath (st.br, st.hz); the
// shutters over the gills - the cap (st.cap); the lights in the vault's root - that the hive feeds it at all: with the gills
// shut the coal's glow has nowhere to go but up the spine, and stands round the root instead of the body.
//
// THE BODY HANGS AWAY FROM ITS ANCHOR: the tile's g.h (cells, world axes) goes from the console to the cell its gills are
// in. In the ward's galleries the vault is three cells over that cell's floor; in the deep pens (g.h less than LOW_H up) one:
// there a small one hangs on a short spine, and the console's own vault is a cell lower still. The console, the cord and the
// spine's root depend on it, so they are a variant.
import * as THREE from 'three';
import { num, c01, rawCol, setHex, seeded, mergeX, latheX, sweep, around, pathArc, vessel, vertebralArch, rootFlare, boneKnot, ribBand, tendonWrap } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep } from './kinds_common.js';

const H0 = [2, 6, 4], LOW_H = 4.5;                        // where it hangs when the tile does not say; the pens' low vault
const CEIL = 3, CEIL_LOW = 1, SMALL = 0.54;               // the vault over the hang cell's floor; a small one's scale
const DESK_LOW = 3;                                       // the pens' vault over the console
const CHAIN = 1.9, CHAIN_LOW = 0.34;                      // the spine's length (metres of its own)
const GILL_Y = -1.0;                                      // the gills' middle under the neck
const SLITS = 6, TINES = 12, PUFFS = 26;
const SWING = 6 * Math.PI / 180, SWING_LOW = 0.4, SWING_HZ = 1 / 8, DRAW_S = 2, LIFE = 40;
const LEVER = [0.3, 1.2, -0.3];                           // the chain pull (the server's Keeper, chores.js)
const VIOLET = '#b48cff', AMBER = '#e6a861';              // the panel's own defaults (haze, lk_hue)
const BODY = 0, CAP = 1, CRACK = 2, PULL = 3, CORD = 4;    // the pieces of the one skinned draw (biomech aK -> uBones)

const lowOf = (h) => h[1] < LOW_H;
const deskTop = (h) => (lowOf(h) ? Math.min(DESK_LOW, h[1] + CEIL_LOW) : ceilOf(h));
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
      { q: far ? 0.45 : 0.8, radial: 5, segs: 9, cap: true, up: [0, 1, 0] });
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
  if (!far) out.push(latheX([[0.05, -0.36], [0.13, -0.5], [0.09, -0.58], [0.15, -0.7], [0.1, -0.79], [0.15, -0.92], [0.1, -1.01], [0.13, -1.14], [0.08, -1.24], [0.1, -1.4], [0.3, -1.5]], { q: 0.45, seg: 11 }));
  // the foot under the glass, and three hooked claws curling out of it (pointed, never a drop)
  out.push(latheX([[0.385, -1.52], [0.38, -1.55], [0.28, -1.56]], { q, seg: 20 }), latheX([[0.38, -1.97], [0.42, -2.03], [0.34, -2.18], [0.35, -2.23], [0.24, -2.36], [0.25, -2.41], [0.05, -2.56]], { q, seg: 18 }));
  for (let i = 0; i < 3; i++) {
    const a = (i + 0.25) / 3 * TAU, p = (r, y, d = 0) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r], s = 1 + 0.16 * (i - 1);
    out.push(sweep([p(0.05, -2.42), p(0.1, -2.72), p(0.3 * s, -3.0 * (0.98 + 0.02 * s), 0.1), p(0.58 * s, -2.96, 0.24), p(0.7 * s, -2.7, 0.36), p(0.58 * s, -2.54, 0.42), p(0.48 * s, -2.62, 0.4)], (t) => 0.075 * Math.pow(1 - t, 0.75) + 0.002, { q: far ? 0.45 : 0.8, radial: 7, segs: 11, cap: true, knot: 0.25 }));
  }
  return mergeX(out);
}
// its light: no lamp - in each gill's depth one uneven vein of the coal behind the column, forking once, no two alike
function bodyGlow() {
  const out = [], rnd = seeded(23);
  for (let i = 0; i < SLITS; i++) {
    const p = (r, y, d = 0) => { const a = i / SLITS * TAU + d; return [Math.cos(a) * r, y, Math.sin(a) * r]; }, w = () => (rnd() - 0.5) * 0.5, y0 = -0.6 - 0.25 * rnd(), y1 = -1.12 - 0.25 * rnd(), ym = (y0 + y1) / 2 + 0.1 * (rnd() - 0.5), dm = w();
    out.push(sweep([p(0.17, y0, w()), p(0.19, (y0 + ym) / 2, w()), p(0.185, ym, dm), p(0.17, (ym + y1) / 2, w()), p(0.2, y1, w())], (t) => 0.004 + 0.011 * Math.sin(Math.PI * t) ** 2, { q: 1, radial: 3, nseg: 11 }));
    out.push(sweep([p(0.185, ym, dm), p(0.21, ym - 0.07, dm + 0.2), p(0.23, ym - 0.2, dm + 0.3 + 0.2 * rnd())], (t) => 0.008 * (1 - 0.9 * t), { q: 1, radial: 3, nseg: 5 }));
  }
  return mergeX(out);
}
// the spine it hangs by: from the vault (y 0) down to the neck (y -len), thinning, the last vertebra a jaw round the collar
function chainBone(len, q) {
  const far = q < 0.7, path = [[0, 0.06, 0], [0.03, -len * 0.33, 0.01], [-0.02, -len * 0.7, 0], [0, -len - 0.02, 0]];
  if (far) return sweep(path, (t) => 0.1 - 0.035 * t, { q: 1, radial: 5, segs: 8, knot: 0.4 });
  const out = [vertebralArch(path, { q: 0.5, pitch: 0.22, scale: (t) => 1.3 - 0.55 * t, vert: { r: 0.078, h: 0.19, proc: 0.15, trans: 0.1 }, back: [0, 0, 1] }),
    // the cord of gristle they are threaded on, whole from the vault to the jaw, and the tendons that bind both ends
    sweep(path, (t) => 0.078 - 0.03 * t, { q: 1, radial: 6, segs: 6 }), tendonWrap(path, 0.0, Math.min(0.3, 0.45 / len), 0.115, { q: 0.45, turns: 2 }), tendonWrap(path, 1 - Math.min(0.3, 0.22 / len), 1, 0.07, { q: 0.45, turns: 2 })];
  for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.4, p = (r, y) => [Math.cos(a) * r, y - len, Math.sin(a) * r]; out.push(ribBand([p(0.05, 0.16), p(0.15, 0.11), p(0.2, -0.03), p(0.17, -0.12)], 0.04, { q: 0.6, segs: 22, tip: 0.35, up: [0, 1, 0] })); }
  return mergeX(out);
}
// the cap: six shutters that lie folded on the shoulder and slide down over the gills
function shutters() {
  const out = [];
  for (let i = 0; i < SLITS; i++) { const a = i / SLITS * TAU; out.push(panel(a - 0.21, a + 0.21, [[0.6, 0.02], [0.645, -0.05], [0.66, -0.3], [0.57, -0.75], [0.46, -1.13]], 0.02, 1)); }
  out.push(sweep(pathArc([0, 0.0, 0], 0.61, 0, TAU, 20), 0.022, { q: 0.7, closed: true, radial: 4, nseg: 14 }));
  return mergeX(out);
}
function crack() {
  const out = [], pt = (a, y) => [Math.cos(a) * 0.352, y, Math.sin(a) * 0.352];
  for (const p of [[[-1.35, -1.6], [-1.22, -1.7], [-1.4, -1.8], [-1.25, -1.91], [-1.33, -1.97]], [[-1.4, -1.8], [-1.66, -1.76], [-1.8, -1.86]], [[-1.25, -1.91], [-1.02, -1.86], [-0.9, -1.95]]]) out.push(sweep(p.map(([a, y]) => pt(a, y)), (t) => 0.011 * (1.1 - 0.8 * t), { q: 0.6, radial: 4, segs: 26, cap: true, profile: (a) => [Math.cos(a), 0.5 * Math.sin(a)] }));
  return mergeX(out);
}
// a piece of the skinned draw: which bone moves it
const piece = (g, k) => { g.attributes.aK.array.fill(k); return g; };
// the lever: a hooked rib in its knuckle (y 0 at the pin), and the ring its cord is knotted to
function lever() {
  const t = [LEVER[0] - PIN[0], LEVER[1] + 0.09 - PIN[1], LEVER[2] - 0.06 - PIN[2]];
  return mergeX([ribBand([[0, -0.03, 0.05], [0, t[1] * 0.6, t[2] * 0.4], t, [0, t[1] - 0.05, t[2] - 0.05]], 0.026, { q: 0.75, segs: 22, tip: 0.2, k: 0.7, up: [1, 0, 0] }),
    sweep(pathArc([0, t[1] - 0.095, t[2]], 0.055, 0, TAU, 12, 'z'), 0.014, { q: 0.7, closed: true, radial: 5, nseg: 14 })]);
}
// the cord from the ring up through the trunk's hook into the knuckle in the vault, a bead of chitin at every ell
function cord(top) {
  const out = [sweep([[LEVER[0], LEVER[1] + 0.08, LEVER[2] - 0.06], [LEVER[0] + 0.03, 2.0, LEVER[2] - 0.02], [LEVER[0] + 0.05, top - 0.5, LEVER[2] + 0.02], [LEVER[0] + 0.05, top - 0.02, LEVER[2] + 0.02]], 0.014, { q: 1, radial: 5, segs: 1.5 })];
  for (let y = 1.55, i = 0; y < top - 0.45; y += 1.15 + 0.12 * (i % 3), i++) out.push(latheX([[0.012, -0.07], [0.036, -0.015], [0.028, 0.02], [0.012, 0.055]], { q: 0.7, seg: 9 }).translate(LEVER[0] + 0.035, y, LEVER[2] - 0.02));
  return mergeX(out);
}
const PIN = [0.3, 1.14, -0.1];
function shapes(g, low, top) {
  if (!g.censerGlow) {
    for (const [k, len] of [['', CHAIN], ['Low', CHAIN_LOW / SMALL]]) { g['censerBone' + k] = bodyBone(1, len); g['censerBoneFar' + k] = bodyBone(0.45, len); }
    g.censerGlow = bodyGlow();
    const v = vessel({ q: 0.9, seg: 22, wall: 0.02, cap: null, profile: [[0.32, 0], [0.345, 0.05], [0.35, 0.22], [0.342, 0.38], [0.32, 0.44]] });
    g.censerGlass = v.glass; g.censerFluid = v.fluid;
  }
  const key = 'censerSkin' + Math.round(top * 2);
  if (!g[key]) {
    g[key] = mergeX([piece(bodyChitin(1), BODY), piece(shutters(), CAP), piece(crack(), CRACK), piece(lever(), PULL), piece(cord(top), CORD)]);
    g[key + 'Far'] = mergeX([piece(bodyChitin(0.45), BODY)]);
  }
  return key;
}

// ---- the root that has swallowed the anchor block, the slab in its ribs, its port and grate; the run of the cord; the root
// in the vault. h: g.h in this frame
// what covers the block: a hide of chitin drawn square over it and spilling into toes, no side like another
function hide(q) {
  const nu = q < 0.7 ? 12 : 24, ys = q < 0.7 ? [0, 0.35, 1.03, 1.05] : [0, 0.14, 0.42, 0.8, 1.0, 1.045, 1.06], nv = ys.length - 1, g = new THREE.PlaneGeometry(1, 1, nu, nv), P = g.attributes.position, U = g.attributes.uv;
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const a = i / nu * TAU, c = Math.cos(a), n = Math.sin(a), y = ys[j], k = j * (nu + 1) + i, sq = Math.pow(Math.pow(Math.abs(c), 7) + Math.pow(Math.abs(n), 7), -1 / 7);
    const toe = Math.max(0, 1 - y / 0.5) ** 2 * (0.06 + 0.3 * (0.5 + 0.5 * Math.sin(5 * a + 0.8)) ** 2 * (0.65 + 0.35 * Math.sin(a * 2 + 2))), bulge = (0.07 + 0.07 * Math.sin(5 * a + 0.8 - y)) * Math.sin(Math.PI * Math.min(1, 0.12 + 0.86 * y));
    // (it rises at the back, where the trunk comes out of it)
    const hump = j >= nv - 2 && j < nv ? 0.34 * Math.max(0, Math.sin(a - 0.25)) ** 2 : 0;
    const r = j === nv ? 0.05 : j === nv - 1 ? 0.5 * sq : (0.565 + toe + Math.max(0, bulge)) * sq;
    P.setXYZ(k, c * r, y + hump, n * r); U.setXY(k, a * 0.6, y + (j === nv ? 0.4 : 0));
  }
  g.computeVertexNormals();
  return g;
}
// the slab the reader's hands lie on: small, tilted, its outline worn uneven. [x, z] of its edge at the bearing a, its height
const SLAB = (a, k = 1) => { const r = (0.43 + 0.035 * Math.sin(3 * a + 0.6) + 0.025 * Math.sin(5 * a)) * k; return [0.04 + Math.cos(a) * r * 1.08, -0.06 + Math.sin(a) * r]; };
const slabY = (z) => 1.115 + z * 0.16;
function slab() {
  const nu = 22, rows = [[0.86, -0.075], [1.0, -0.05], [1.02, -0.015], [0.95, 0], [0.02, 0.002]], g = new THREE.PlaneGeometry(1, 1, nu, 4), P = g.attributes.position, U = g.attributes.uv;
  for (let j = 0; j < 5; j++) for (let i = 0; i <= nu; i++) { const [x, z] = SLAB(i / nu * TAU, rows[j][0]), k = j * (nu + 1) + i; P.setXYZ(k, x, slabY(z) + rows[j][1], z); U.setXY(k, x + rows[j][1], z); }
  g.computeVertexNormals();
  return g;
}
const TRUNK = [[-0.33, 0, 0.72], [-0.44, 0.45, 0.76], [-0.43, 0.95, 0.74], [-0.3, 1.45, 0.66], [-0.08, 1.88, 0.44], [0.15, 2.12, 0.12], [0.27, 2.12, -0.2], [0.36, 2.02, -0.39], [0.44, 1.91, -0.38], [0.43, 1.86, -0.27]];
function statics(q, h) {
  const far = q < 0.7, bone = [], chitin = [], glow = [], top = ceilOf(h), low = lowOf(h), desk = deskTop(h);
  chitin.push(hide(q));
  // the trunk: vertebrae as far as they carry weight, then a horn that hooks over the cord; one flared foot
  if (far) chitin.push(sweep(TRUNK, (t) => 0.1 * (1 - 0.85 * t), { q: 1, radial: 4, nseg: 7 }));
  else {
    bone.push(sweep(TRUNK, (t) => 0.062 * (1 - 0.88 * Math.pow(t, 2)), { q: 1, radial: 6, nseg: 26, cap: true }), rootFlare(TRUNK[0], [-0.12, 1, 0.05], 0.1, { q: 0.55, seed: 5, spread: 2.6, h: 0.3, roots: 5, seg: 14, nv: 6 }));
    bone.push(vertebralArch(TRUNK.slice(1, 6), { q: 0.5, pitch: 0.36, scale: (t) => 1.3 - 0.62 * t, vert: { r: 0.09, h: 0.27, proc: 0.17, trans: 0.1 }, back: [-0.3, 0, 1] }));
    // two ribs out of it close on the slab, unequal
    for (const [path, w, tip] of [
      [[[-0.42, 1.16, 0.74], [-0.68, 1.28, 0.4], [-0.67, 1.2, -0.06], [-0.5, 1.1, -0.4], [-0.3, 1.1, -0.47]], 0.062, 0.2],
      [[[-0.36, 1.32, 0.7], [0.08, 1.46, 0.7], [0.52, 1.34, 0.44], [0.62, 1.2, 0.1]], 0.056, 0.2]]) bone.push(ribBand(path, w, { q: 0.62, segs: 12, maxSegs: 17, tip, keel: 0.45, keelSide: 1, up: [0, 1, 0], twist: 0.5 }));
    // and the cage that has closed on the block: a rib down the crest of each fold of the hide, its toe hooked into the floor
    for (let i = 0; i < 5; i++) {
      const a = 0.154 + i * TAU / 5 + 0.09 * Math.sin(i * 2.3), sq = Math.pow(Math.pow(Math.abs(Math.cos(a)), 7) + Math.pow(Math.abs(Math.sin(a)), 7), -1 / 7), c = Math.cos(a), n = Math.sin(a), toe = 0.06 + 0.3 * (0.65 + 0.35 * Math.sin(a * 2 + 2));
      const P = (r, y, d = 0) => [Math.cos(a + d) * r * sq, y, Math.sin(a + d) * r * sq], up = 1.06 + 0.3 * Math.max(0, n);
      bone.push(ribBand([P(0.34, up - 0.06), P(0.5, up + 0.03), P(0.64, up - 0.06), P(0.75, 0.66, 0.03), P(0.79, 0.38, 0.02), P(0.66 + toe, 0.13), P(0.86 + toe, -0.02, -0.05)], 0.058 + 0.012 * ((i * 2) % 3), { q: 0.62, segs: 12, maxSegs: 17, tip: 0.22, keel: 0.55, keelSide: 1, up: [-n, 0, c], twist: 0.3 }));
    }
    chitin.push(slab());
    { const rim = []; for (let i = 0; i < 14; i++) { const [x, z] = SLAB(i / 14 * TAU, 1.02); rim.push([x, slabY(z) - 0.012, z]); } bone.push(sweep(rim, (t) => 0.02 + 0.008 * Math.sin(t * TAU * 3), { q: 1, closed: true, radial: 4, nseg: 20 })); }
    // the port the resin is poured in, the grate over the throat it smokes from
    bone.push(sweep(pathArc([0, slabY(-0.3), -0.3], 0.1, 0, TAU, 14), 0.024, { q: 0.7, closed: true, radial: 6, nseg: 18 }));
    chitin.push(latheX([[0.1, slabY(-0.3)], [0.08, 1.03], [0, 1.025]], { q: 0.7, seg: 14 }).translate(0, 0, -0.3));
    for (let i = 0; i < 5; i++) { const x = -0.2 + i * 0.1 + 0.012 * (i % 2), l = 0.13 + 0.03 * ((i * 3) % 4), y = slabY(0.12); bone.push(ribBand([[x, y - 0.02, 0.12 - l], [x + 0.01, y + 0.045, 0.1], [x - 0.01, slabY(0.12 + l) - 0.02, 0.12 + l]], 0.022, { q: 0.45, segs: 16, tip: 0.3, up: [0, 1, 0] })); }
    bone.push(boneKnot([PIN[0], PIN[1] - 0.03, PIN[2]], 0.07, { q: 0.55, seed: 4, sy: 0.8 }));
    // its light: one vein forking down the hide on the reader's side, and one up the trunk's hollow
    glow.push(sweep([[-0.05, 1.0, -0.64], [0.03, 0.78, -0.655], [-0.03, 0.55, -0.655], [0.05, 0.3, -0.67]], (t) => 0.008 * (1 - 0.7 * t), { q: 1, radial: 4, nseg: 8 }), sweep([[-0.03, 0.55, -0.655], [-0.13, 0.4, -0.66], [-0.15, 0.2, -0.68]], (t) => 0.006 * (1 - 0.8 * t), { q: 1, radial: 3, nseg: 5 }));
  }
  // the run of the cord: from the knuckle over the console along the vault to the spine's root (in the pens out from under the
  // console's lower vault first)
  const hook = [LEVER[0] + 0.05, desk - 0.12, LEVER[2] + 0.02], root = [h[0], top - 0.1 - (low ? 0.05 : 0), h[2]], L = Math.hypot(root[0] - hook[0], root[2] - hook[2]) || 1, on = (d, y) => [hook[0] + (root[0] - hook[0]) * d / L, y, hook[2] + (root[2] - hook[2]) * d / L];
  chitin.push(sweep(low ? [hook, on(0.5, desk - 0.24), on(Math.min(1.5, L * 0.4), desk - 0.2), on(L * 0.62, top - 0.42), root] : [hook, on(L / 2, top - 0.5), root], 0.014, { q: 1, radial: far ? 3 : 5, segs: 2 }));
  if (far) chitin.push(sweep([[LEVER[0], LEVER[1], LEVER[2]], [hook[0], desk, hook[2]]], 0.014, { q: 1, radial: 3, nseg: 1 }));
  (far ? chitin : bone).push(rootFlare([hook[0], desk, hook[2]], [0, -1, 0], 0.05, { q: 0.45, seed: 12, h: 0.16, seg: 10, nv: 5 }));
  // the root of the spine: chitin gripping the vault, a crown of bone round where it leaves, and the hive's lights in its folds
  const rs = low ? 0.62 : 1;
  chitin.push(rootFlare([h[0], top + 0.01, h[2]], [0, -1, 0], 0.17 * rs, { q: far ? 0.45 : 0.7, seed: 8, spread: 3, h: 0.34 * rs, roots: 6, seg: 12 }));
  if (!far) {
    bone.push(...around(5, (i) => ribBand([[0.42 * rs, 0, 0], [0.27 * rs, -0.12 * rs, 0], [0.16 * rs, -0.3 * rs, 0.02], [0.13 * rs, -0.46 * rs, 0]], 0.04 * rs, { q: 0.6, segs: 16, tip: 0.3, up: [0, 1, 0], aK: i })).map((g) => g.translate(h[0], top, h[2])));
    glow.push(...around(5, (i) => sweep([[0.36 * rs, -0.05 * rs, 0.13 * rs], [0.25 * rs, -0.16 * rs, 0.1 * rs], [0.2 * rs, -0.33 * rs, 0.09 * rs]], (t) => 0.016 * rs * Math.sin(Math.PI * (0.1 + 0.8 * t)), { q: 1, radial: 4, nseg: 4 })).map((g) => g.translate(h[0], top, h[2])));
  }
  return { base: far ? { chitin } : { bone, chitin, glow } };
}

// its hang in its own frame: g.h turned back by the facing (whole cells: a clean key)
const local = (dev) => { const h = hangOf(dev), c = Math.round(dev.cos), s = Math.round(dev.sin); return [h[0] * c - h[2] * s, h[1], h[0] * s + h[2] * c]; };
// its lit glow: the panel's Light hue, which is amber until the player says otherwise (a new machine's cfg may be empty)
const hueOf = (dev) => { const c = dev.cfg && dev.cfg.lk_hue; return typeof c === 'string' && /^#[0-9a-f]{6}$/i.test(c) ? c : AMBER; };
const emberOf = (dev) => (0.25 + 0.5 * c01(dev.st.ch) + 0.4 * c01(dev.st.hz)) * (dev.st.cap || dev.st.crack ? 0.15 : 1) * dev.glowK;
const rootOf = (dev) => (dev.st.cap ? 1 : 0.6) * dev.glowK;
// each puff's own way: its turn from its gill, how far it reaches, a die, how wide it grows (the same for all censers)
const WAY = new Float64Array(PUFFS * 4);
{ const r = seeded(77); for (let i = 0; i < PUFFS; i++) { WAY[i * 4] = (r() - 0.5) * 0.7; WAY[i * 4 + 1] = 2.6 + 3.6 * r(); WAY[i * 4 + 2] = r(); WAY[i * 4 + 3] = 2.6 + 1.6 * r(); } }

// The haze. A puff is born at a gill while a breath is under way and nowhere else: a crowd of them in the draw, then one after
// another; each leaves through its slit lit by the ember, sinks and spreads. The breath over, none is born, and what hangs
// there ages at half the pace; vented, it is drawn up into the vault. v.age: 0..1 of a life, 1 and over: gone
function haze(dev, v, f) {
  const hz = c01(dev.st.hz), s = v.s, N = v.n, dt = f.dt;
  if (N[0] > 0.5) {
    if (hz > N[1]) N[1] = hz;
    // (over: it thins, the power went, or no haze ever came of it)
    if (hz < N[1] - 0.12 || N[9] === 0 || (s.wait < 18 && hz < 0.05)) { N[0] = 0; N[2] = 0; }
  } else { N[2] += dt; if (N[2] < 9 && hz < 0.62 * N[1] && N[9] > 0) N[3] = 1; }
  if (N[0] > 0.5) {
    N[4] += dt * (s.draw > 0.02 ? 4.5 : 0.62);
    if (N[4] >= 1) born(v);
  }
  if (N[3] > 0.5) N[8] += (1 - N[8]) * (1 - Math.exp(-dt * 0.35));
  // seen from where the full model ends it has thinned away already; what still lies there goes with the density of it
  // (a quarter of a light's step: it multiplies the puffs' own colours, which go to 2)
  v.hazeDv.uI += 0.25 * glowStep(4 * (0.35 * dev.look.hazeK * (0.25 + 0.75 * N[9]) * c01((46 - dev.dist) / 12) - v.hazeDv.uI));
  N[10] = (0.45 + 0.55 * s.hz) * Math.min(1, s.hz * 8 + (s.draw > 0.02 ? 1 : 0) + N[0]);
  // (in a dead hive the air stands still, and it hangs there)
  N[11] = dt / LIFE * (N[0] > 0.5 ? 1 : 0.5) * Math.ceil(N[9]) * (1 + 5 * N[3]);
  puffs(v, f.cam.quaternion);
  v.puffs.visible = N[7] > 0.5 && v.hazeDv.uI > 0.004;
}
function born(v) {
  const N = v.n, i = N[5] | 0;
  N[4] -= 1;
  if (v.age[i] >= 1) { v.age[i] = 0; v.gill[i] = N[6]; N[6] = (N[6] + 1) % SLITS; N[5] = (i + 1) % PUFFS; }
}
function puffs(v, q) {
  const N = v.n, A = v.age, G = v.gill, C = v.puffs.instanceColor.array, M = v.puffs.instanceMatrix.array, F = v.from, hz = v.hazeC, em = v.coalC, da = N[11], dens = N[10], k = v.k, y0 = F.y, yf = v.floor, yt = v.vault;
  // the camera's right and up (its quaternion's first two columns): every puff faces it
  const x = q.x, y = q.y, z = q.z, w = q.w;
  const rx = 1 - 2 * (y * y + z * z), ry = 2 * (x * y + z * w), rz = 2 * (x * z - y * w), ux = 2 * (x * y - z * w), uy = 1 - 2 * (x * x + z * z), uz = 2 * (y * z + x * w);
  N[7] = 0;
  for (let i = 0; i < PUFFS; i++) {
    const o = i * 16, j = i * 3, e = i * 4;
    if (A[i] < 1) {
      A[i] += da;
      const p = Math.min(1, A[i]), out = 1 - (1 - p) * (1 - p) * (1 - p), fall = p * p * (3 - 2 * p), a = G[i] / SLITS * TAU + WAY[e] * Math.min(1, p * 5) + 0.5 * p;
      const far = 0.42 * k + WAY[e + 1] * out, wide = 0.3 * k + 1.45 * WAY[e + 3] * Math.pow(p, 0.6), tall = wide * 0.6 + 0.55 * k * (1 - Math.min(1, p * 8));
      M[o] = rx * wide; M[o + 1] = ry * wide; M[o + 2] = rz * wide; M[o + 4] = ux * tall; M[o + 5] = uy * tall; M[o + 6] = uz * tall; M[o + 8] = 0; M[o + 9] = 0; M[o + 10] = 1; M[o + 15] = 1;
      // (vented it climbs from wherever it hangs: N[8], how far the vault has it)
      const low = y0 + (yf + WAY[e + 2] * 0.8 - y0) * fall;
      M[o + 12] = F.x + Math.cos(a) * far; M[o + 13] = low + (yt - low) * N[8]; M[o + 14] = F.z + Math.sin(a) * far;
      const kk = 2.3 * Math.min(1, p * 28) * Math.sin(Math.PI * Math.pow(0.04 + 0.96 * p, 0.55)) * (1 - 0.35 * p) * dens * (1 - N[8]), lit = 0.6 * Math.max(0, 1 - p * 9) + 0.12 * p;
      C[j] += glowStep((hz.r + (em.r - hz.r) * lit) * kk - C[j]); C[j + 1] += glowStep((hz.g + (em.g - hz.g) * lit) * kk - C[j + 1]); C[j + 2] += glowStep((hz.b + (em.b - hz.b) * lit) * kk - C[j + 2]);
    } else { C[j] += glowStep(-C[j]); C[j + 1] += glowStep(-C[j + 1]); C[j + 2] += glowStep(-C[j + 2]); }
    if (C[j] + C[j + 1] + C[j + 2] > 0.01) N[7] = 1;
  }
}
// (the frame's parts take objects only and stay small: a number handed on, or a step too deep in a long function, is boxed)
// the pendulum, its tines and a breath's draw: the lever, the cord, the ribs
function hang(dev, v, f) {
  const dt = f.dt, st = dev.st, s = v.s, N = v.n, br = num(st.br), whole = Math.floor(br), braked = br - whole > 0.25;
  // no power or switched off: at rest (pwK and glowK keep a floor of their own)
  N[9] = st.on === 0 || st.on === false ? 0 : c01(dev.pw * 5);
  const works = N[9] > 0.4 && !st.cap && !braked;
  // eased to a stand by the brake, the cap, the dark
  s.amp += ((works ? 1 : 0) - s.amp) * (1 - Math.exp(-dt * (works ? 0.35 : 1.6)));
  if (s.amp < 0.0005) s.amp = 0;
  s.t += dt; if (s.t > 800) s.t -= 800;
  const w = SWING * v.amp * s.amp;
  v.swing.rotation.z = w * Math.sin(TAU * SWING_HZ * s.t); v.swing.rotation.x = 0.35 * w * Math.sin(TAU * SWING_HZ * 0.5 * s.t + 1.1);
  // the tines hear the ward: a tremor of seven a second, wider with its disquiet
  s.dq += (c01(st.dq) - s.dq) * (1 - Math.exp(-dt * 1.2));
  s.ph += TAU * 7 * dt * Math.ceil(N[9]); if (s.ph > TAU * 700) s.ph -= TAU * 700;
  v.boneDv.uPh = s.ph; v.boneDv.uSw = (0.003 + 0.03 * s.dq) * N[9] * dev.pwK;
  // a breath: the lever dips to the pull, the cord runs down with it and shivers itself still, the ribs draw in for two seconds
  if (whole > v.br && s.wait <= 0.02) begin(v);
  v.br = whole;
  if (s.wait > 0.02) s.wait = Math.max(0.01, s.wait - dt);
  if (s.draw > 0.02) s.draw = Math.max(0.01, s.draw - dt);
  s.hz += (c01(st.hz) - s.hz) * (1 - Math.exp(-dt * 0.5));
  draw(v);
}
function draw(v) {
  const s = v.s, u = 1 - s.draw / DRAW_S, on = s.draw > 0.02 ? 1 : 0, dip = on * Math.sin(Math.PI * Math.sqrt(Math.max(0, u))), age = 30 - s.wait;
  s.pull = on * Math.sin(Math.PI * u);
  v.urn.scale.x = v.urn.scale.z = 1 - 0.1 * s.pull; v.urn.scale.y = 1 + 0.03 * s.pull;
  v.swing.updateMatrix(); v.urn.updateMatrix();
  const B = v.bones, P = B[PULL].elements, K = B[CORD].elements;
  P[5] = P[10] = Math.cos(0.5 * dip); P[9] = Math.sin(0.5 * dip); P[6] = -P[9];
  K[13] = -0.1 * dip; K[12] = s.wait > 0.02 ? 0.02 * Math.exp(-age * 0.8) * Math.sin(age * 31) : 0;
  B[BODY].multiplyMatrices(v.swing.matrix, v.urn.matrix);
  B[CAP].multiplyMatrices(B[BODY], v.cap.matrix); B[CRACK].copy(v.cracked ? B[BODY] : NOWHERE);
}
// the ember: its charge, its power, a slow pulse; out when the glass is dry, shut in when it is capped
function ember(dev, v, f) {
  const dt = f.dt, st = dev.st, s = v.s, cf = dev.cfg, lit = (0.25 + 0.75 * v.n[9]) * dev.glowK;
  // (the root's lights: a capped machine is switched off, and still fed)
  s.root = st.cap ? (0.25 + 0.75 * c01(dev.pw * 5)) * dev.glowK : lit;
  v.cracked = !!st.crack;
  if (typeof cf.lk_hue === 'string' && cf.lk_hue !== v.hueKey) { v.hueKey = cf.lk_hue; setHex(v.coalC, cf.lk_hue, AMBER); setHex(dev.u.uGlowC, cf.lk_hue, AMBER); }
  s.cap += ((st.cap ? 1 : 0) - s.cap) * (1 - Math.exp(-dt * 2.2));
  s.em = (s.em + TAU * 0.2 * dt * dev.look.pulseK * Math.ceil(v.n[9])) % TAU;
  s.want = v.cracked || s.ch < 0.015 ? 0 : (0.3 + 0.4 * s.ch + 0.35 * s.hz) * (0.8 + 0.2 * Math.sin(s.em)) * (0.5 + 1.4 * (Number.isFinite(cf.ember) ? c01(cf.ember) : 0.5)) * lit * (1 - 0.9 * s.cap);
  s.lit = lit;
  shine(dev, v);
  // (far off its halo stands out round the body; round the root, where it is when the gills are shut, it is wider than high)
  if (v.coal.visible) { const far = 1 + 1.4 * c01((dev.dist - 20) / 28); v.coal.scale.x = (v.up ? 1.7 : 1.35) * far; v.coal.scale.y = (v.up ? 1.0 : 1.9) * far; }
}
function shine(dev, v) {
  const s = v.s, L = dev.u.uLL, own = (0.8 + 0.4 * v.coalDv.uI) * s.root, up = s.cap > 0.5 ? 1 : 0;
  // the halo goes out where it is before it comes on where it goes
  if (v.up !== up && v.coalDv.uI < 0.004) { v.up = up; v.coal.position.y = up ? v.rootY : GILL_Y + 0.05; }
  v.coalDv.uI += glowStep((v.up !== up ? 0 : up ? 0.6 * s.root : s.want) - v.coalDv.uI);
  v.veinDv.uI += glowStep(0.55 * s.want - v.veinDv.uI);
  if (v.gdv) v.gdv.uI += glowStep(0.8 * s.root - v.gdv.uI);      // (the vault root's lights and the console's vein)
  v.boneDv.uGlowI += glowStep(0.4 * s.root - v.boneDv.uGlowI); v.skinDv.uGlowI = v.boneDv.uGlowI;
  v.coal.visible = v.coalDv.uI > 0.004; v.veins.visible = v.veinDv.uI > 0.004;
  // its own bones stand in its own light, and in the vault root's when the ember is shut in
  v.ll.x = L.x; v.ll.y = Math.max(L.y, own); v.ll.z = Math.max(L.z, own);
}
// the resin in its glass, the crack, the shutters
function glass(dev, v, f) {
  const dt = f.dt, st = dev.st, s = v.s, R = v.resin, C = v.cap, cf = dev.cfg;
  s.ch += (c01(st.ch) - s.ch) * (1 - Math.exp(-dt * (v.cracked ? 0.12 : 0.8)));
  R.uLevel = 0.03 + 0.95 * s.ch; 
  // (the shader draws at time * speed: how far it has run is what is kept, so a change of pace never throws the current about)
  s.tide += (0.05 + 0.3 * s.pull + (v.cracked ? 0.3 * Math.min(1, s.ch * 8) : 0)) * dt; R.uFlow = s.tide / Math.max(0.01, f.t % 3600);
  R.uI += glowStep(0.4 * s.lit - R.uI);
  v.fluid.visible = s.ch > 0.012;
  C.position.y = -0.17 - 0.24 * s.cap; C.scale.x = C.scale.z = 0.72 + 0.28 * s.cap; C.scale.y = 0.13 + 0.87 * s.cap; C.updateMatrix();
  if (typeof cf.haze === 'string' && cf.haze !== v.tintKey) { v.tintKey = cf.haze; setHex(v.hazeC, cf.haze, VIOLET); }
}
// a breath begins: told by the count of them, or by the effect, whichever comes first
function begin(v) { const s = v.s, N = v.n; s.draw = DRAW_S; s.wait = 30; N[0] = 1; N[1] = 0.01; N[3] = 0; N[4] = 1; N[8] = 0; }

const NOWHERE = new THREE.Matrix4().makeScale(0, 0, 0);
const KIND = {
  tier: 'fixture', far: true, batch: false, ownGlow: true,
  at: [0, 1.25, 0],
  atOf(dev, out) { const h = hangOf(dev); out.set(dev.pos[0] + 0.5 + h[0], dev.pos[1] + h[1], dev.pos[2] + 0.5 + h[2]); return out; },
  variant(dev) { const h = local(dev); return h.map((x) => Math.round(x * 2) / 2).join(','); },
  seats: [], pose: null,
  demo: { st: { dq: 0.5, hz: 1, ch: 0.75, cap: 0, crack: 0, br: 2 }, st2: { dq: 0.9, hz: 1, ch: 0.46, cap: 0, crack: 0, br: 3 }, occ: 0, g: { h: H0.slice() } },
  reads: ['on', 'dq', 'hz', 'ch', 'cap', 'crack', 'br'],
  budget: { draws: 10, drawsFar: 4, tris: 14000 },
  view: [4.0, 11.5, 0.03, 0.55, 2.4], detail: [H0[0], 6.0, H0[2], 3.2, 0.5, -0.1], cam: [7, 3, 0.1],
  beacons: [[H0[0], H0[1] + 0.1, H0[2], 1.1, 'glow', emberOf], [H0[0], H0[1] + CEIL - 0.25, H0[2], 0.5, 'glow', rootOf]],
  // its two far lights follow its hang (the ember, and the root's); the hue here too: a far one is seen before it is built
  layoutOf(dev) {
    if (dev.u && dev.u.uGlowC) setHex(dev.u.uGlowC, hueOf(dev), AMBER);
    const h = local(dev);
    return { beacons: [[h[0], h[1] + 0.1, h[2], 1.1, 'glow', emberOf], [h[0], ceilOf(h) - 0.25, h[2], 0.5, 'glow', rootOf]] };
  },
  pick: [[-0.66, 0, -0.66, 0.66, 1.4, 0.66]],
  service: { refill: ['pour', [0, 1.0, -0.35], 'hush_resin'], breathe: ['lever', LEVER], restart: ['lever', LEVER], _: ['tend', [0.2, 1.08, -0.38]] },
  in: [0, 1.0, -0.35],       // (the port on the slab: where resin goes in)
  sound: { r: 18, fn: 'censer' },

  parts(q, variant) {
    const h = typeof variant === 'string' ? variant.split(',').map(Number) : H0;
    return statics(q, h.length === 3 && h.every(Number.isFinite) ? h : H0);
  },

  build(D, dev, v) {
    const S = D.S, g = S.g, h = local(dev), low = lowOf(h), k = low ? SMALL : 1, len = low ? CHAIN_LOW / SMALL : CHAIN, L = low ? 'Low' : '', skin = shapes(g, low, deskTop(h));
    // the pendulum: turned about the spine's root in the vault
    v.swing = new THREE.Group(); v.swing.position.set(h[0], ceilOf(h), h[2]); v.swing.scale.setScalar(k); v.grp.add(v.swing);
    v.urn = new THREE.Group(); v.urn.position.set(0, -len, 0); v.swing.add(v.urn);
    const near = D._nearGroup(v, v.urn);
    v.ll = new THREE.Vector3(1, 0, 1); v.boneDv = { uLL: v.ll, uGlowC: dev.u.uGlowC, uGlowI: 0.3, uPh: 0.01, uSw: 0.004 };
    D._farGeo(v, D._mesh(g['censerBone' + L], S.m.mv('bone', 'SWAY'), v.boneDv, v.urn), g['censerBoneFar' + L]);
    // everything of chitin that moves, in one draw: the carapace, the shutters, the crack, the lever and the cord, a bone each
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.skinDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.01, uBones: v.bones };
    const hung = D._mesh(g[skin], S.m.mv('chitin', 'SKIN'), v.skinDv, v.grp); hung.frustumCulled = false;
    D._farGeo(v, hung, g[skin + 'Far']);
    v.cap = new THREE.Object3D(); v.bones[PULL].setPosition(PIN[0], PIN[1], PIN[2]);
    // the resin in its belt of smoked glass
    v.glass = new THREE.Group(); v.glass.position.set(0, -1.985, 0); near.add(v.glass);
    v.resin = { uLL: dev.u.uLL, uC0: rawCol(0.45, 0.3, 0.6), uC1: rawCol(0.7, 0.55, 0.35), uC2: rawCol(0.85, 0.7, 0.5), uLevel: 0.5, uFlow: 0.06, uBub: 0.12, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.92 };
    v.fluid = D._mesh(g.censerFluid, S.m.fluid, v.resin, v.glass);
    v.pane = { uLL: dev.u.uLL, uTint: rawCol(0.09, 0.06, 0.07), uAlpha: 0.34 };
    D._mesh(g.censerGlass, S.m.glassF, v.pane, v.glass).renderOrder = 9;
    // the ember behind the gills
    v.hueKey = hueOf(dev); v.coalC = setHex(new THREE.Color(), v.hueKey); setHex(dev.u.uGlowC, v.hueKey);
    v.coalDv = { uColor: v.coalC, uI: 0.01 }; v.veinDv = { uColor: v.coalC, uI: 0.01 };
    v.veins = D._mesh(g.censerGlow, S.m.glow, v.veinDv, near); v.veins.renderOrder = 8;
    v.coal = D._mesh(g.quad, S.m.glowSoft, v.coalDv, v.urn); v.up = dev.st.cap ? 1 : 0; v.rootY = len - 0.3; v.coal.position.set(0, v.up ? v.rootY : GILL_Y + 0.05, 0); v.coal.scale.set(1.35, 1.9, 1); v.coal.renderOrder = 8;
    // the haze: twenty-six puffs in the world's own frame (they do not swing), turned to the camera
    v.hazeC = setHex(new THREE.Color(), VIOLET); v.tintKey = VIOLET;
    v.hazeDv = { uColor: new THREE.Color(1, 1, 1), uI: 0.01 };
    v.puffs = D._inst(g.quad, S.m.haze, v.hazeDv, PUFFS, v.att, true); v.puffs.renderOrder = 11; v.puffs.visible = false; v.puffs.instanceColor.array.fill(0);
    const w = hangOf(dev);
    v.from = new THREE.Vector3(dev.pos[0] + 0.5 + w[0], dev.pos[1] + ceilOf(w) + (GILL_Y - len) * k, dev.pos[2] + 0.5 + w[2]);
    v.floor = dev.pos[1] + 1.35; v.vault = dev.pos[1] + ceilOf(w) - 0.2; v.k = k; v.amp = low ? SWING_LOW : 1.01;
    // breath under way, the haze's top in it, seconds since it ended, vented, births due, the next puff, the next gill, anything
    // to see, how far the vault has drawn it, its power (0 at rest), its density, a frame's ageing. Whoever comes in mid-breath finds the puffs of all ages
    const under = c01(dev.st.hz) >= 0.5;
    v.n = new Float64Array([under ? 1 : 0, c01(dev.st.hz), 0, 0, 0, 0, 0, 0, 0, 1, 0, 0]); v.age = new Float32Array(PUFFS).fill(1); v.gill = new Float32Array(PUFFS);
    if (under) for (let i = 0; i < PUFFS; i++) { v.age[i] = ((PUFFS - i) / PUFFS) * 0.98; v.gill[i] = i % SLITS; }
    v.s = { t: (dev.seed % 800) / 100 + 0.01, amp: 0.01, dq: 0.01 + c01(dev.st.dq), ch: 0.01 + 0.98 * c01(dev.st.ch), hz: 0.01, cap: dev.st.cap ? 0.99 : 0.01, draw: 0.01, pull: 0.01, want: 0.01, lit: 0.01, root: 0.01, wait: 0.01, ph: 0.01, em: 0.01, end: 0.01, tide: 0.01 };
    v.br = Math.floor(num(dev.st.br)); v.creak = 0;
  },

  frame(D, dev, v, f) {
    hang(dev, v, f);
    ember(dev, v, f);
    if (v.coal.visible) D._face(v.coal, v.urn, f.cam);
    if (!f.full) return;
    glass(dev, v, f);
    haze(dev, v, f);
    if (v.puffs.visible) { v.puffs.instanceMatrix.needsUpdate = true; v.puffs.instanceColor.needsUpdate = true; }
  },

  onFx(D, dev, v, m) {
    if (!v || m.kind !== 'hollow_haze') return;
    if (!m.on) { if (v.n[0] > 0.5) { v.n[0] = 0; v.n[2] = 0; } } else if (v.s.wait <= 0.02) begin(v);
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

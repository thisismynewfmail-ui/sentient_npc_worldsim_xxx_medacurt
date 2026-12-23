// What the halls' dress is built with (WP-33): the reading of a hall's real voxels, its bays, the mask of places nothing may
// stand in, and the builder that turns a hall's parts into a few draws. halls.js (the hub's part and most halls) and
// halls_great.js (the great spaces) both build with it; nothing here knows the hub or the scene.
//
//   * The frame: everything is built in the hive's own LOCAL frame (docs/factory-design/design/layout.md: feet -14, -25,
//     -36; a cell x spans x .. x + 1); a hive's group carries its turn (a pure rotation, never a mirror) and its place.
//   * Cells: a hall's voxels (their classes and their lamp light) read once into typed arrays, in slices; every question
//     after that (is there a wall, how high is the vault, how bright is it here) is an array read.
//   * Bays: the bone strips that are really there, along a hall's axis or round a dome - from the voxels, so a changed layout
//     is followed without a word said here.
//   * Mask: devices (their blocks and their kinds' bodies), consoles, doorways, plaques, pipe runs, tanks, buds, veins, rails
//     and the headroom over every floor cell a person can stand in - but for the 0.3 m along a wall no body can enter.
//   * Builder: one hall's geometry, a pile of vertices a material, and kits - one small part drawn many times by one draw.
//
// The light: every vertex (or every copy of a kit part) carries its own baked light through the devices' batch program
// (bmat.js, the BATCH variant: iA = sky, lamp light, power, seam glow; iC = the colour of its seams and rims) - an
// InstancedMesh of one whose iA and iC are plain vertex attributes. No shader program of its own.
import * as THREE from 'three';
import { MATTERS } from './bmat.js';
import { seeded, hashKey } from './biomech.js';

export const TAU = Math.PI * 2;
export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (v, lo = 0, hi = 1) => (v < lo ? lo : v > hi ? hi : v);
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const fin = Number.isFinite;

// ------------------------------------------------------------------------------------------------- the hive's frame
// local (layout.md) <-> world, from the clean plan: the Vital Column's box is centred on the core's axis, (30, 30) of the
// layout, whatever the hive's turn. null: a plan without a column (nothing is dressed)
export function hiveFrame(P) {
  const w = P && Array.isArray(P.wells) ? P.wells.find((q) => q && q.id === 'column' && Array.isArray(q.box) && q.box.length >= 6) : null;
  if (!w || !w.box.every(fin) || !fin(P.surf)) return null;
  const b = w.box, cx = (b[0] + b[3] + 1) / 2, cz = (b[2] + b[5] + 1) / 2, y0 = P.surf, rot = ((P.rot | 0) % 4 + 4) % 4;
  const c = [1, 0, -1, 0][rot], s = [0, 1, 0, -1][rot];
  const F = { rot, cx, cz, y0, c, s,
    toWorld(p, o = [0, 0, 0]) { const u = p[0] - 30, v = p[2] - 30, y = p[1]; o[0] = cx + u * c - v * s; o[1] = y + y0; o[2] = cz + u * s + v * c; return o; },
    toLocal(p, o = [0, 0, 0]) { const u = p[0] - cx, v = p[2] - cz, y = p[1]; o[0] = 30 + u * c + v * s; o[1] = y - y0; o[2] = 30 - u * s + v * c; return o; },
    // a box of world cells (inclusive) as local cells (inclusive)
    box(q) {
      const a = F.toLocal([q[0] + 0.5, q[1], q[2] + 0.5]), d = F.toLocal([q[3] + 0.5, q[4], q[5] + 0.5]);
      const x0 = Math.floor(Math.min(a[0], d[0])), x1 = Math.floor(Math.max(a[0], d[0])), z0 = Math.floor(Math.min(a[2], d[2])), z1 = Math.floor(Math.max(a[2], d[2]));
      return [x0, Math.min(a[1], d[1]), z0, x1, Math.max(a[1], d[1]), z1];
    },
    // the group's place: local coordinates drawn as they are
    place(g) {
      g.rotation.set(0, -rot * Math.PI / 2, 0);
      const o = F.toWorld([0, 0, 0]);
      g.position.set(o[0], o[1], o[2]);
      g.matrixAutoUpdate = false; g.updateMatrix(); g.updateMatrixWorld(true);
      return g;
    } };
  return F;
}

// ------------------------------------------------------------------------------------------------- the voxels of a hall
export const CLS = Object.freeze({ NONE: 0, AIR: 1, WALL: 2, BONE: 3, DECK: 4, LAMP: 5, BARS: 6, DEV: 7, GLASS: 8, VEIN: 9, STEP: 10, PIPE: 11, DOOR: 12, OTHER: 13, FLESH: 14, RESIN: 15 });
const SOLID = new Uint8Array(16), OPEN = new Uint8Array(16);
for (const k of ['WALL', 'BONE', 'DECK', 'LAMP', 'GLASS', 'PIPE', 'FLESH', 'RESIN']) SOLID[CLS[k]] = 1;
for (const k of ['AIR', 'VEIN', 'BARS', 'DEV', 'STEP', 'DOOR', 'OTHER']) OPEN[CLS[k]] = 1;
// block id -> class (one table a registry)
export function classTable(blocks) {
  const n = blocks.reduce((m, b) => Math.max(m, b.id), 0) + 1, t = new Uint8Array(n).fill(CLS.OTHER);
  const by = { hollow_bone: 'BONE', hollow_deck: 'DECK', hollow_grate: 'DECK', hollow_lamp: 'LAMP', hollow_bars: 'BARS', hollow_vein: 'VEIN', hollow_conduit: 'PIPE',
    hollow_glass: 'GLASS', hollow_stairs: 'STEP', hollow_door: 'DOOR', hollow_flesh: 'FLESH', hollow_resin: 'RESIN' };
  for (const b of blocks) {
    const nm = String(b.name || '');
    if (b.id === 0 || nm === 'air') t[b.id] = CLS.AIR;
    else if (by[nm]) t[b.id] = CLS[by[nm]];
    else if (/^hdev_|^hollow_(socket|pad|belt|gullet|vault|spines)|display/.test(nm)) t[b.id] = CLS.DEV;
    else if (b.opaque && b.solid) t[b.id] = CLS.WALL;
  }
  return t;
}
const WH = 128;
export class Cells {
  // the local cells of `box` and `pad` more on every side
  constructor(world, table, frame, box, pad = 3) {
    this.w = world; this.t = table; this.f = frame;
    this.x0 = box[0] - pad; this.y0 = box[1] - pad; this.z0 = box[2] - pad;
    this.nx = box[3] - box[0] + 1 + 2 * pad; this.ny = box[4] - box[1] + 1 + 2 * pad; this.nz = box[5] - box[2] + 1 + 2 * pad;
    this.C = new Uint8Array(this.nx * this.ny * this.nz);
    this.L = new Uint8Array(this.C.length);
    this.I = null;                                 // the block ids of the device cells (their kinds): {index: [id, meta]}
    this.ready = false; this.lit = false; this.sum = 0;
  }
  // read everything; a generator: a yield every few hundred columns. ready: every chunk was there; lit: with its light
  *read() {
    const F = this.f, w = this.w, t = this.t, q = [0, 0, 0], C = this.C, L = this.L;
    let ready = true, lit = true, ck = null, kx = NaN, kz = NaN, n = 0, h = 0x811c9dc5;
    this.dev = []; this.gates = [];
    for (let i = 0; i < this.nx; i++) for (let k = 0; k < this.nz; k++) {
      F.toWorld([this.x0 + i + 0.5, this.y0, this.z0 + k + 0.5], q);
      const X = Math.floor(q[0]), Z = Math.floor(q[2]), Y = Math.floor(q[1]);
      if ((X >> 4) !== kx || (Z >> 4) !== kz) { kx = X >> 4; kz = Z >> 4; ck = w.chunks && w.chunks.get ? w.chunks.get(kx + ',' + kz) : null; }
      const base = (i * this.nz + k) * this.ny;
      if (!ck || !ck.ids) { ready = false; C.fill(CLS.NONE, base, base + this.ny); continue; }
      if (!ck.light) lit = false;
      const src = (((X & 15) << 4) | (Z & 15)) * WH;
      for (let j = 0; j < this.ny; j++) {
        const y = Y + j;
        let c = CLS.WALL, l = 0;
        if (y >= 0 && y < WH) {
          const id = ck.ids[src + y];
          c = id < t.length ? t[id] : CLS.OTHER;
          if (ck.light) l = ck.light[src + y] & 15;
          if (c === CLS.DOOR) this.gates.push([this.x0 + i, this.y0 + j, this.z0 + k]);
          if (c === CLS.DEV) this.dev.push([this.x0 + i, this.y0 + j, this.z0 + k, id, ck.meta ? ck.meta[src + y] : 0]);
        }
        C[base + j] = c; L[base + j] = l;
        h = Math.imul(h ^ (c + 1), 0x01000193);
      }
      if ((++n & 255) === 0) yield;
    }
    this.ready = ready; this.lit = lit; this.sum = h >>> 0;
  }
  idx(x, y, z) {
    const i = x - this.x0, j = y - this.y0, k = z - this.z0;
    return i >= 0 && j >= 0 && k >= 0 && i < this.nx && j < this.ny && k < this.nz ? (i * this.nz + k) * this.ny + j : -1;
  }
  at(x, y, z) { const i = this.idx(x, y, z); return i < 0 ? CLS.NONE : this.C[i]; }
  solid(x, y, z) { const i = this.idx(x, y, z); return i >= 0 && SOLID[this.C[i]] === 1; }
  air(x, y, z) { const i = this.idx(x, y, z); return i >= 0 && this.C[i] === CLS.AIR; }
  open(x, y, z) { const i = this.idx(x, y, z); return i >= 0 && OPEN[this.C[i]] === 1; }
  // solid at a point
  solidAt(px, py, pz) { return this.solid(Math.floor(px), Math.floor(py), Math.floor(pz)); }
  // the lamps' light at a point, 0..1, smooth: the cells round it by their nearness, walls left out
  light(px, py, pz) {
    const x = Math.floor(px - 0.5), y = Math.floor(py - 0.5), z = Math.floor(pz - 0.5), fx = px - 0.5 - x, fy = py - 0.5 - y, fz = pz - 0.5 - z;
    let s = 0, w = 0;
    for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) for (let c = 0; c < 2; c++) {
      const i = this.idx(x + a, y + b, z + c);
      if (i < 0 || !OPEN[this.C[i]]) continue;
      const k = (a ? fx : 1 - fx) * (b ? fy : 1 - fy) * (c ? fz : 1 - fz) + 1e-4;
      s += this.L[i] * k; w += k;
    }
    return w > 1e-3 ? s / (w * 15) : 0;
  }
  // the ceiling's underside over a column (from the hall's top down): the highest open cell's top, or NaN (none)
  top(x, z, y1, y0) { for (let y = y1; y >= y0; y--) if (this.open(x, y, z)) return y + 1; return NaN; }
  // the floor under a point: the top of the first solid cell at or below y
  floor(x, y, z, down = 40) { for (let i = 0; i < down; i++) if (this.solid(x, y - 1 - i, z)) return y - i; return NaN; }
}

// ------------------------------------------------------------------------------------------------- a hall's shape
// A hall has its own right-handed frame: u across it, y up, s along it (a hall lying along x has s = -x: a turn, never a
// mirror), and h.P(u, y, s) gives the local point. From its record and its cells:
//   { box, feet, top, axis 'x' | 'z' | 'o' (round), c [x, z], r, u0, u1 (the faces of its side walls), s0, s1 (of its end walls), um, sm, wide, len, V, S (the unit
//     vectors of u and s), bays, pitch, doors, ceil(u) (the underside of the ceiling there) }
export function shapeHall(rec, cells, box) {
  const [x0, y0, z0, x1, y1, z1] = box, W = x1 - x0 + 1, D = z1 - z0 + 1, mx = (x0 + x1 + 1) / 2, mz = (z0 + z1 + 1) / 2, ym = Math.min(y1, y0 + 2);
  const h = { id: rec.id, kind: rec.kind, deck: rec.deck, box, feet: y0, top: y1 + 1, c: [mx, mz], r: Math.min(W, D) / 2, bays: [], doors: [], cells };
  // round: its box's corners are rock
  let corner = 0;
  for (const [x, z] of [[x0, z0], [x1, z0], [x0, z1], [x1, z1]]) if (cells.solid(x, ym, z)) corner++;
  let fill = 0; for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) if (!cells.solid(x, ym, z)) fill++;
  h.open = fill;
  h.round = fill > 0 && rec.kind !== 'corridor' && Math.abs(W - D) <= 2 && W > 7 && (corner >= 3 || (corner >= 2 && fill < W * D * 0.9));
  // the axis: along the side the vault does not rise across; else the longer side
  const T = (x, z) => cells.top(x, z, y1, y0), cx = Math.floor(mx), cz = Math.floor(mz);
  const rise = (get, n) => {
    let e = -1e9, m = -1e9;
    for (let i = 0; i < n; i++) { const t = get(i); if (!fin(t)) continue; if (i < 1 || i >= n - 1) e = Math.max(e, t); else m = Math.max(m, t); }
    return e > -1e8 && m > -1e8 ? m - e : 0;
  };
  const rx = rise((i) => T(x0 + i, cz), W), rz = rise((i) => T(cx, z0 + i), D);
  const ax = rx > rz ? 'z' : rz > rx ? 'x' : W > D ? 'x' : 'z';
  h.axis = h.round ? 'o' : ax;
  const X = !h.round && ax === 'x';
  h.V = X ? [0, 0, 1] : [1, 0, 0]; h.S = X ? [-1, 0, 0] : [0, 0, 1];
  h.u0 = X ? z0 : x0; h.u1 = X ? z1 + 1 : x1 + 1; h.s0 = X ? -(x1 + 1) : z0; h.s1 = X ? -x0 : z1 + 1;
  h.um = (h.u0 + h.u1) / 2; h.sm = (h.s0 + h.s1) / 2; h.len = h.s1 - h.s0; h.wide = h.u1 - h.u0;
  h.P = X ? (u, y, s) => [-s, y, u] : (u, y, s) => [u, y, s];
  h.U = X ? (p) => [p[2], p[1], -p[0]] : (p) => [p[0], p[1], p[2]];                   // (and back)
  // the same by whole cells of (u, y, s)
  const cellX = X ? (u, s) => -s - 1 : (u) => u, cellZ = X ? (u) => u : (u, s) => s;
  h.cell = (u, y, s) => cells.at(cellX(u, s), y, cellZ(u, s));
  h.isSolid = (u, y, s) => cells.solid(cellX(u, s), y, cellZ(u, s));
  h.isOpen = (u, y, s) => cells.open(cellX(u, s), y, cellZ(u, s));
  h.topAt = (u, s) => cells.top(cellX(u, s), cellZ(u, s), y1, y0);
  // the vault's profile: over each cell across, the height most of its length has
  h.prof = [];
  for (let u = h.u0; u < h.u1; u++) {
    const cnt = new Map();
    for (let s = h.s0 + 1; s < h.s1 - 1; s++) { const t = h.topAt(u, s); if (fin(t)) cnt.set(t, (cnt.get(t) || 0) + 1); }
    let best = h.top, n = 0;
    for (const [t, c] of cnt) if (c > n) { n = c; best = t; }
    h.prof.push(best);
  }
  h.topSide = h.prof.length ? Math.min(h.prof[0], h.prof[h.prof.length - 1]) : h.top;
  h.ceil = (u) => h.prof[clamp(Math.floor(u - h.u0), 0, h.prof.length - 1)];
  h.topMid = h.ceil(h.um);
  if (h.round) domeBays(h, cells); else { stripBays(h); wallsOf(h); }
  doorsOf(h, cells);
  return h;
}
// a straight hall's four walls: { side, D (out of the wall into the hall), A (along it: D x Y), at (a) -> a point of its foot, lo, hi (its ends, along it: s, or u on
// an end wall), strips: [the middles of its bone strips], spans: [the middles of the bays between two of them] }
function wallsOf(h) {
  const neg = (v) => [-v[0], -v[1], -v[2]], Y = [0, 1, 0]; h.walls = {};
  for (const side of ['u0', 'u1', 's0', 's1']) {
    const lat = side[0] === 'u', D = side === 'u0' ? h.V : side === 'u1' ? neg(h.V) : side === 's0' ? h.S : neg(h.S), f = lat ? h[side] : h[side], lo = lat ? h.s0 : h.u0, hi = lat ? h.s1 : h.u1;
    const at = lat ? (a, y = 0) => h.P(f, y, a) : (a, y = 0) => h.P(a, y, f), strips = [], c = side[1] === '0' ? f - 1 : f, bone = [];
    for (let a = lo; a < hi; a++) {
      let b = 0, w = 0;
      for (let y = h.feet; y < h.feet + 5; y++) { const k = lat ? h.cell(c, y, a) : h.cell(a, y, c); if (SOLID[k]) { w++; if (k === CLS.BONE) b++; } }
      bone.push(w ? b / w : 0);
    }
    if (lat) for (const b of h.bays) strips.push(b.s);
    else bone.forEach((v, i) => { if (v >= 0.4 && !(i && bone[i - 1] >= 0.4)) strips.push(lo + i + 0.5); });
    const spans = []; for (let i = 0; i + 1 < strips.length; i++) if (strips[i + 1] - strips[i] < (h.pitch || 3) * 1.4) spans.push((strips[i] + strips[i + 1]) / 2);
    h.walls[side] = { side, D, A: cross(D, Y), at, lo, hi, strips, spans };
  }
}
// the bone strips along a straight hall: where the side walls' columns are bone (a door or a device in a wall hides some)
function stripBays(h) {
  const a = h.u0 - 1, b = h.u1, y0 = h.feet, y1 = Math.min(h.topSide - 1, y0 + 8), score = [];
  for (let s = h.s0; s < h.s1; s++) {
    let bone = 0, wall = 0;
    for (const u of [a, b]) for (let y = y0; y <= y1; y++) { const c = h.cell(u, y, s); if (SOLID[c]) { wall++; if (c === CLS.BONE) bone++; } }
    score.push(wall ? bone / wall : 0);
  }
  score.forEach((v, i) => {
    if (v < 0.4 || (i && score[i - 1] >= 0.4)) return;                        // (a bone wall is one strip, at its start)
    const s = h.s0 + i + 0.5;
    h.bays.push({ i: h.bays.length, s, seed: hashKey('b' + Math.round(s * 2)) });
  });
  h.pitch = h.bays.length > 1 ? median(h.bays.slice(1).map((q, i) => q.s - h.bays[i].s)) : 3;
}
// a dome's bone strips: their bearings (radians from +x toward +z), by 64ths of the turn
function domeBays(h, cells) {
  const n = 64, on = new Array(n).fill(0), y0 = h.feet + 1, y1 = Math.min(h.top - 1, h.feet + 4);
  for (let k = 0; k < n; k++) {
    const a = (k + 0.5) / n * TAU, dx = Math.cos(a), dz = Math.sin(a);
    let bone = 0, all = 0;
    for (let y = y0; y <= y1; y++) for (let r = h.r - 0.6; r < h.r + 1.8; r += 0.2) {
      const x = Math.floor(h.c[0] + dx * r), z = Math.floor(h.c[1] + dz * r);
      if (cells.solid(x, y, z)) { all++; if (cells.at(x, y, z) === CLS.BONE) bone++; break; }
    }
    on[k] = all ? bone / all : 0;
  }
  for (let k = 0; k < n; k++) {
    if (on[k] < 0.5 || on[(k + n - 1) % n] >= 0.5) continue;
    let e = k; while (on[(e + 1) % n] >= 0.5 && e < k + n) e++;
    h.bays.push({ i: h.bays.length, a: ((k + e + 1) / 2) / n * TAU, seed: hashKey('d' + k) });
  }
}
// a straight room whose shell has no strips takes evenly spaced ones: every piece of its dress then has its place all the same
export function fitBays(h, pitch = 3) {
  if (h.round || h.bays.length) return h;
  const n = Math.max(1, Math.round(h.len / pitch)), d = h.len / n, even = (lo, hi) => { const k = Math.max(1, Math.round((hi - lo) / pitch)), q = (hi - lo) / k; return Array.from({ length: k + 1 }, (_, i) => clamp(lo + i * q, lo + 0.5, hi - 0.5)); };
  h.pitch = d; h.fitted = true;
  for (let i = 0; i < n; i++) h.bays.push({ i, s: h.s0 + (i + 0.5) * d, seed: hashKey('f' + i) });
  for (const k in h.walls) { const w = h.walls[k]; w.strips = even(w.lo, w.hi); w.spans = w.strips.slice(1).map((v, i) => (v + w.strips[i]) / 2); }
  return h;
}
const median = (a) => { const b = a.slice().sort((p, q) => p - q); return b.length ? b[b.length >> 1] : 0; };
// the openings in a hall's walls: { side 'u0' | 'u1' | 's0' | 's1' | 'o' (round), a0, a1 (its extent along the wall: s, or u on an end wall; metres of arc round a
// dome), y0, y1 (its floor and its lintel's underside), w, at (the middle of its foot on the wall's face), O (out through it), R (to its right as one looks
// out through it: R x Y = -O ... a right-handed frame [R, Y, -O]), a (round: its bearing) }
function doorsOf(h, cells) {
  const y0 = h.feet, mk = (side, a0, a1, y1, at, O) => ({ side, a0, a1, w: a1 - a0, y0, y1, at, O, R: cross([0, 1, 0], [-O[0], -O[1], -O[2]]) });
  const scan = (n, open, put) => {
    let run = -1;
    for (let i = 0; i <= n; i++) {
      const o = i < n && open(i, y0) && open(i, y0 + 1);
      if (o && run < 0) run = i;
      else if (!o && run >= 0) {
        const m = (run + i - 1) >> 1; let y = y0 + 1;
        while (y < h.top + 1 && open(m, y + 1)) y++;
        if (i - run < n) put(run, i, y + 1);
        run = -1;
      }
    }
  };
  if (h.round) {
    const n = 128, R = h.r + 0.9, at = (k, y) => { const a = (k + 0.5) / n * TAU; return cells.open(Math.floor(h.c[0] + Math.cos(a) * R), y, Math.floor(h.c[1] + Math.sin(a) * R)); };
    let st = 0; while (st < n && at(st, y0)) st++;
    if (st === n) return;
    scan(n, (i, y) => at((st + i) % n, y), (i, j, y) => {
      const a = (st + (i + j) / 2) / n * TAU, c = Math.cos(a), s = Math.sin(a), X = Math.abs(c) > Math.abs(s), O = X ? [Math.sign(c), 0, 0] : [0, 0, Math.sign(s)], L = [-O[2], 0, O[0]];
      // (the way through runs along an axis: from without inward, the last place where rock stands on both sides of the opening is the wall's face)
      const at2 = (t, k, q) => cells.open(Math.floor(h.c[0] + O[0] * t + L[0] * k), y0 + q, Math.floor(h.c[1] + O[2] * t + L[2] * k)), k0 = Math.floor((X ? s * L[2] : c * L[0]) * R) + 0.5;
      for (let t = h.r + 2.75; t > h.r - 2; t -= 0.5) {
        if (!at2(t, k0, 1)) continue;
        let p = k0, q = k0; while (q - p < 9 && at2(t, p - 1, 1)) p--; while (q - p < 9 && at2(t, q + 1, 1)) q++;
        if (q - p > 6.5) continue;
        let e = t; while (e > 1 && at2(e - 0.5, (p + q) / 2, 1) && !at2(e - 0.5, p - 1, 1) && !at2(e - 0.5, q + 1, 1)) e -= 0.5;
        const m = (p + q) / 2, f = Math.round(e - 0.25), w = q - p + 1, d = mk('o', -w / 2, w / 2, y, [h.c[0] + O[0] * f + L[0] * m, y0, h.c[1] + O[2] * f + L[2] * m], O);
        d.a = a; if (!h.doors.some((v) => Math.abs(v.at[0] - d.at[0]) + Math.abs(v.at[2] - d.at[2]) < 1)) h.doors.push(d);
        return;
      }
    });
    return;
  }
  const L = h.s1 - h.s0, W = h.u1 - h.u0, V = h.V, S = h.S, neg = (v) => [-v[0], -v[1], -v[2]];
  scan(L, (i, y) => h.isOpen(h.u0 - 1, y, h.s0 + i), (i, j, y) => h.doors.push(mk('u0', h.s0 + i, h.s0 + j, y, h.P(h.u0, y0, h.s0 + (i + j) / 2), neg(V))));
  scan(L, (i, y) => h.isOpen(h.u1, y, h.s0 + i), (i, j, y) => h.doors.push(mk('u1', h.s0 + i, h.s0 + j, y, h.P(h.u1, y0, h.s0 + (i + j) / 2), V)));
  scan(W, (i, y) => h.isOpen(h.u0 + i, y, h.s0 - 1), (i, j, y) => h.doors.push(mk('s0', h.u0 + i, h.u0 + j, y, h.P(h.u0 + (i + j) / 2, y0, h.s0), neg(S))));
  scan(W, (i, y) => h.isOpen(h.u0 + i, y, h.s1), (i, j, y) => h.doors.push(mk('s1', h.u0 + i, h.u0 + j, y, h.P(h.u0 + (i + j) / 2, y0, h.s1), S)));
}

// ------------------------------------------------------------------------------------------------- the mask
export const SKIN = 0.3;                              // (a body's half-width, physics.js: nobody's eye is nearer a wall)
export const HEAD = 3;                                // (the headroom over a floor cell, metres)
export const FINE = 2.35;                             // (a piece whose copies are smaller than this round their middles is small detail: not drawn from afar)
export const WHY = Object.freeze({ HEAD: 1, DEVICE: 2, DOOR: 3, RUN: 4, PLAQUE: 5, TANK: 6, BUD: 7, VEIN: 8, RAIL: 9, ROCK: 10, STAND: 11, LOOK: 12, WAY: 13 });
const YAW = [[1, 0], [0, 1], [-1, 0], [0, -1]];       // (cos, sin of a quarter turn of a facing: north, east, south, west)
export class Mask {
  constructor(cells) {
    this.c = cells;
    this.F = new Uint8Array(cells.C.length);          // 1: headroom; 2: shapes to try; 4: an open doorway
    this.S = new Map();                               // cell index -> its shapes
    this.n = 0;
  }
  // every floor cell one can stand in, spreading from the hall's own floor (steps of one up, falls of three down)
  *walk(feet, seeds) {
    const c = this.c, F = this.F, q = [], seen = new Uint8Array(c.C.length);
    const stand = (x, y, z) => c.open(x, y, z) && c.open(x, y + 1, z) && !(c.at(x, y, z) === CLS.BARS) && c.at(x, y, z) !== CLS.DEV && (c.solid(x, y - 1, z) || c.at(x, y - 1, z) === CLS.STEP);
    const put = (x, y, z) => { const i = c.idx(x, y, z); if (i >= 0 && !seen[i] && stand(x, y, z)) { seen[i] = 1; q.push(x, y, z); return true; } return false; };
    for (const p of seeds) put(p[0], p[1], p[2]);
    let n = 0;
    for (let k = 0; k < q.length; k += 3) {
      const x = q[k], y = q[k + 1], z = q[k + 2];
      for (let j = 0, n = HEAD + (c.at(x, y, z) === CLS.STEP ? 1 : 0); j < n; j++) { const i = c.idx(x, y + j, z); if (i >= 0 && OPEN[c.C[i]]) F[i] |= 1; }
      for (let d = 0; d < 4; d++) {
        const X = x + (d === 0 ? 1 : d === 1 ? -1 : 0), Z = z + (d === 2 ? 1 : d === 3 ? -1 : 0);
        if (put(X, y, Z) || put(X, y + 1, Z)) continue;
        for (let e = 1; e <= 3; e++) { if (!c.open(X, y - e + 1, Z)) break; if (put(X, y - e, Z)) break; }
      }
      if ((++n & 255) === 0) yield;
    }
    this.walked = q.length / 3;
  }
  _reg(x0, y0, z0, x1, y1, z1, s) {
    const c = this.c;
    for (let x = Math.floor(x0); x <= Math.floor(x1); x++) for (let y = Math.floor(y0); y <= Math.floor(y1); y++) for (let z = Math.floor(z0); z <= Math.floor(z1); z++) {
      const i = c.idx(x, y, z);
      if (i < 0) continue;
      this.F[i] |= 2;
      const L = this.S.get(i); if (L) L.push(s); else this.S.set(i, [s]);
    }
    this.n++;
  }
  box(x0, y0, z0, x1, y1, z1, why) { if ([x0, y0, z0, x1, y1, z1].every(fin)) this._reg(x0, y0, z0, x1, y1, z1, { b: [x0, y0, z0, x1, y1, z1], why }); }
  // a pipe run's stretch from a to b, r round it (true: it touches this hall). why 0: only asked
  rod(a, b, r, why) {
    if (!a.every(fin) || !b.every(fin)) return false;
    const lo = [0, 1, 2].map((i) => Math.min(a[i], b[i]) - r), hi = [0, 1, 2].map((i) => Math.max(a[i], b[i]) + r), c = this.c;
    if (hi[0] < c.x0 || hi[1] < c.y0 || hi[2] < c.z0 || lo[0] > c.x0 + c.nx || lo[1] > c.y0 + c.ny || lo[2] > c.z0 + c.nz) return false;
    if (why) this._reg(lo[0], lo[1], lo[2], hi[0], hi[1], hi[2], { a, d: [b[0] - a[0], b[1] - a[1], b[2] - a[2]], r2: r * r, why });
    return true;
  }
  // what a rack sweeps along its rail from a to b: w to each side of it, from dn under it to up over it (true: it touches this hall)
  lane(a, b, w, dn, up, why) {
    if (!a.every(fin) || !b.every(fin)) return false;
    const lo = [Math.min(a[0], b[0]) - w, Math.min(a[1], b[1]) - dn, Math.min(a[2], b[2]) - w], hi = [Math.max(a[0], b[0]) + w, Math.max(a[1], b[1]) + up, Math.max(a[2], b[2]) + w], c = this.c, dx = b[0] - a[0], dz = b[2] - a[2];
    if (hi[0] < c.x0 || hi[1] < c.y0 || hi[2] < c.z0 || lo[0] > c.x0 + c.nx || lo[1] > c.y0 + c.ny || lo[2] > c.z0 + c.nz) return false;
    if (why) this._reg(lo[0], lo[1], lo[2], hi[0], hi[1], hi[2], { l: [a[0], a[1], a[2], dx, b[1] - a[1], dz, dx * dx + dz * dz || 1e-9], w2: w * w, dn, up, why });
    return true;
  }
  // an upright drum: r round (x, z), from y0 to y1
  drum(x, z, r, y0, y1, why) { if ([x, z, r, y0, y1].every(fin)) this._reg(x - r, y0, z - r, x + r, y1, z + r, { c: [x, z], r2: r * r, y0, y1, why }); }
  // 0: free; else why not (WHY). air: what only shines may stand in the air of a way or a look, never in a device, a tank, a bud, before a plate
  hit(x, y, z, air = false) {
    // (what lies on the border of two cells is held to both: a turned hive's world counts it to the other one)
    const h = this._hit(x, y, z, air); if (h) return h; const e = 3e-5, a = x - Math.floor(x) < e, b = z - Math.floor(z) < e;
    return (a && this._hit(x - e, y, z, air)) || (b && this._hit(x, y, z - e, air)) || 0;
  }
  _hit(x, y, z, air) {
    const c = this.c, X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), i = c.idx(X, Y, Z);
    if (i < 0) return 0;
    const f = this.F[i];
    if ((f & 1) && !air) {
      // the skin of a wall's face: within SKIN of a solid neighbour on this cell's own side
      const fx = x - X, fz = z - Z;
      if (!((fx <= SKIN && c.solid(X - 1, Y, Z)) || (fx >= 1 - SKIN && c.solid(X + 1, Y, Z)) || (fz <= SKIN && c.solid(X, Y, Z - 1)) || (fz >= 1 - SKIN && c.solid(X, Y, Z + 1)))) return WHY.HEAD;
    }
    if (f & 2) for (const s of this.S.get(i)) {
      if (air && (s.why === WHY.DOOR || s.why === WHY.RUN || s.why === WHY.LOOK || s.why === WHY.STAND || s.why === WHY.WAY)) continue;
      if (s.l) { const l = s.l, px = x - l[0], pz = z - l[2], t = clamp((px * l[3] + pz * l[5]) / l[6]), ex = px - l[3] * t, ez = pz - l[5] * t, v = y - l[1] - l[4] * t; if (ex * ex + ez * ez < s.w2 && v > -s.dn && v < s.up) return s.why; continue; }
      if (s.c) { const u = x - s.c[0], v = z - s.c[1]; if (y > s.y0 && y < s.y1 && u * u + v * v < s.r2) return s.why; }
      else if (s.b) { const b = s.b; if (x > b[0] && x < b[3] && y > b[1] && y < b[4] && z > b[2] && z < b[5]) return s.why; }
      else {
        const dx = x - s.a[0], dy = y - s.a[1], dz = z - s.a[2], d = s.d, l2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2] || 1e-9;
        const t = clamp((dx * d[0] + dy * d[1] + dz * d[2]) / l2), ex = dx - d[0] * t, ey = dy - d[1] * t, ez = dz - d[2] * t;
        if (ex * ex + ey * ey + ez * ez < s.r2) return s.why;
      }
    }
    return 0;
  }
  // the first hit among a geometry's vertices under a matrix (every `step`th), or 0
  test(geo, m, step = 1) {
    const p = geo.attributes.position.array, e = m ? m.elements : null;
    for (let i = 0; i < p.length; i += 3 * step) {
      const x = p[i], y = p[i + 1], z = p[i + 2];
      const h = e ? this.hit(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]) : this.hit(x, y, z);
      if (h) return h;
    }
    return 0;
  }
  // the same for a pile's vertices
  pile(p, m, step = 1, v0 = 0, v1 = p.nv) {
    const P = p.P, e = m.elements;
    for (let i = v0 * 3; i < v1 * 3; i += 3 * step) {
      const x = P[i], y = P[i + 1], z = P[i + 2], h = this.hit(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14], p.glow);
      if (h) return h;
    }
    return 0;
  }
  // the same for its faces (a face can cross a place none of its corners stand in): every edge a few hands long is looked at along its length, every wide face within, and
  // where an edge passes from one height of cells to the next, just under it
  faces(p, m, i0 = 0, i1 = p.ni) {
    const P = p.P, I = p.I, e = m ? m.elements : null, X = this._X || (this._X = new Float64Array(9)), air = p.glow;
    for (let k = i0; k < i1; k += 3) {
      for (let j = 0; j < 3; j++) {
        const v = I[k + j] * 3, x = P[v], y = P[v + 1], z = P[v + 2];
        if (e) { X[j * 3] = e[0] * x + e[4] * y + e[8] * z + e[12]; X[j * 3 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; X[j * 3 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14]; } else { X[j * 3] = x; X[j * 3 + 1] = y; X[j * 3 + 2] = z; }
      }
      let l = 0;
      for (let j = 0; j < 3; j++) {
        const a = j * 3, b = (j + 1) % 3 * 3, ya = X[a + 1], yb = X[b + 1], fa = Math.floor(ya), fb = Math.floor(yb), dx = X[b] - X[a], dz = X[b + 2] - X[a + 2], dy = yb - ya; l = Math.max(l, dx * dx + dy * dy + dz * dz);
        if (fa !== fb) for (let y = Math.min(fa, fb) + 1; y <= Math.max(fa, fb); y++) { const t = (y - 0.02 - ya) / dy; if (t < 0 || t > 1) continue; const h = this.hit(X[a] + dx * t, y - 0.02, X[a + 2] + dz * t, air); if (h) return h; }
      }
      if (l <= 0.09) continue; l = Math.sqrt(l); const n = Math.min(64, Math.ceil(l / 0.3));
      for (let j = 0; j < 3; j++) {
        if (I[k + j] > I[k + (j + 1) % 3]) continue; const a = j * 3, b = (j + 1) % 3 * 3;                   // (an edge of two faces is asked once)
        for (let q = 1; q < n; q++) { const t = q / n, h = this.hit(X[a] + (X[b] - X[a]) * t, X[a + 1] + (X[b + 1] - X[a + 1]) * t, X[a + 2] + (X[b + 2] - X[a + 2]) * t, air); if (h) return h; }
      }
      const ax = X[3] - X[0], ay = X[4] - X[1], az = X[5] - X[2], bx = X[6] - X[0], by = X[7] - X[1], bz = X[8] - X[2]; if (Math.hypot(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx) < 0.3 * l) continue;
      for (let q = 1; q < n - 1; q++) for (let r = 1; r < n - q; r++) { const u = q / n, v = r / n, h = this.hit(X[0] + ax * u + bx * v, X[1] + ay * u + by * v, X[2] + az * u + bz * v, air); if (h) return h; }
    }
    return 0;
  }
  // is a ball free (its middle and 14 points of its skin)
  ball(x, y, z, r) {
    if (this.hit(x, y, z)) return false;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) {
      const n = Math.abs(a) + Math.abs(b) + Math.abs(c);
      if (n !== 1 && n !== 3) continue;
      const k = r / Math.sqrt(n);
      if (this.hit(x + a * k, y + b * k, z + c * k)) return false;
    }
    return true;
  }
}
// the line a way's trolley runs on: its polygon [[x, y, z, rc], ...], every corner rounded by an arc of radius rc; two arcs that want more of a side than it has
// share it in proportion (sentient/hollow/ways_path.py, fillet). A loop's first metre is where its side pts[0] -> pts[1] begins, after pts[0]'s own arc.
// Out: { P: points at most `step` apart, S: how far along each lies, len }
export function wayPath(pts, loop, step = 0.7) {
  const n = pts.length, m = loop ? n : n - 1, L = [], C = [], want = [], half = [], P = [], S = []; let len = 0;
  const far = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), way = (a, b) => { const l = far(a, b) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, (b[2] - a[2]) / l]; };
  for (let i = 0; i < m; i++) L.push(far(pts[i], pts[(i + 1) % n]));
  for (let i = 0; i < n; i++) {
    const rc = +pts[i][3] || 0; want.push(0); half.push(0); if ((!loop && (i === 0 || i === n - 1)) || !(rc > 0) || L[(i + n - 1) % n] < 1e-6 || L[i % m] < 1e-6) continue;
    const u = way(pts[i], pts[(i + n - 1) % n]), v = way(pts[i], pts[(i + 1) % n]), h = Math.acos(clamp(u[0] * v[0] + u[1] * v[1] + u[2] * v[2], -1, 1)) / 2;        // (half the angle between its two sides)
    if (h > Math.PI / 2 - 1e-3 || h < 1e-3) continue; half[i] = h; want[i] = rc / Math.tan(h);
  }
  const f = L.map((l, i) => { const w = want[i] + want[(i + 1) % n]; return w > l ? l / w : 1; });
  for (let i = 0; i < n; i++) {
    const p = pts[i], t = want[i] ? want[i] * Math.min(f[(i + n - 1) % n], f[i % m]) : 0; if (!(t > 1e-6)) { C.push([p]); continue; }
    const h = half[i], r = t * Math.tan(h), U = way(p, pts[(i + n - 1) % n]), V = way(p, pts[(i + 1) % n]), M = U.map((q, k) => q + V[k]), lm = Math.hypot(...M) || 1, c = M.map((q, k) => p[k] + q / lm * r / Math.sin(h)), A = U.map((q, k) => p[k] + q * t - c[k]), B = V.map((q, k) => p[k] + q * t - c[k]), turn = Math.PI - 2 * h, a = Math.max(1, Math.ceil(r * turn / Math.min(step, Math.sqrt(0.064 * r)))), o = [];           // (chords within 8 mm of the arc)
    for (let k = 0; k <= a; k++) { const g = Math.sin((1 - k / a) * turn) / Math.sin(turn), q = Math.sin(k / a * turn) / Math.sin(turn); o.push([c[0] + A[0] * g + B[0] * q, c[1] + A[1] * g + B[1] * q, c[2] + A[2] * g + B[2] * q]); }
    C.push(o);
  }
  const put = (q) => { const l = P.length ? P[P.length - 1] : null; if (!l) { P.push([q[0], q[1], q[2]]); S.push(0); return; } const d = far(l, q), k = Math.min(400, Math.ceil(d / step)); if (d < 1e-6) return; for (let i = 1; i <= k; i++) { const t = i / k; P.push([lerp(l[0], q[0], t), lerp(l[1], q[1], t), lerp(l[2], q[2], t)]); S.push(len + d * t); } len += d; };
  if (loop) { put(C[0][C[0].length - 1]); for (let i = 1; i <= n; i++) for (const q of C[i % n]) put(q); } else for (const c of C) for (const q of c) put(q);
  return { P, S, len };
}
// a kind's body as boxes of its own frame turned to a local facing f (0 north -z, 1 east, 2 south, 3 west) about the anchor
// cell's floor centre: written into the mask with `grow` round it
export function maskBody(mask, at, f, boxes, grow = 0.04) {
  const [c, s] = YAW[f & 3];
  for (const b of boxes) {
    const xs = [b[0], b[3]], zs = [b[2], b[5]];
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    for (const x of xs) for (const z of zs) { const X = x * c - z * s, Z = x * s + z * c; x0 = Math.min(x0, X); x1 = Math.max(x1, X); z0 = Math.min(z0, Z); z1 = Math.max(z1, Z); }
    mask.box(at[0] + 0.5 + x0 - grow, at[1] + b[1] - grow, at[2] + 0.5 + z0 - grow, at[0] + 0.5 + x1 + grow, at[1] + b[4] + grow, at[2] + 0.5 + z1 + grow, WHY.DEVICE);
  }
}

// ------------------------------------------------------------------------------------------------- what is seen from where
// For a room of the plan the rooms one can see from it: lines cast through the voxels from eyes in it (inside each of its doorways, in its corners, over its floor) to
// places all through the others. Worked out once a room, a slice at a time, when the camera first comes near it; until then everything counts as seen
// a room that runs round the deck (a long throat): its box holds every other room of the deck, it is itself only the ring, so many metres deep
const RING = 6.5;
export const onRing = (b, x, z, by = 0) => { const u = x - (b[0] + b[3] + 1) / 2, v = z - (b[2] + b[5] + 1) / 2, r = (b[3] - b[0] + 1) / 2 - RING - by; return u * u + v * v > r * r; };
// does a box reach out to a ring
const reaches = (ring, b) => { for (const x of [b[0], b[3] + 1]) for (const z of [b[2], b[5] + 1]) if (onRing(ring, x, z, 1.5)) return true; return false; };
export class Sight {
  constructor(world, table, rooms /* boxes of world cells, inclusive */, ring = null /* a byte a room: 1 for one that runs round the deck, RING cells deep */) {
    this.w = world; this.t = table; this.R = rooms; this.n = rooms.length; this.ring = ring || new Uint8Array(rooms.length);
    this.e = new Float64Array(3); this.q = new Float64Array(3); this.ri = 0; this.ti = 0; this.on = false; this.turn = 0; this.left = 0; this.g = null;
    this.see = new Array(this.n).fill(null); this.todo = []; this.job = null; this.asked = new Uint8Array(this.n);
    let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const r of rooms) { a = Math.min(a, r[0]); b = Math.min(b, r[2]); c = Math.max(c, r[3]); d = Math.max(d, r[5]); }
    this.kx = a >> 4; this.kz = b >> 4; this.gx = Math.min(64, (c >> 4) - this.kx + 1); this.gz = Math.min(64, (d >> 4) - this.kz + 1);
  }
  forget() { this.g = null; this.on = false; this.see.fill(null); this.asked.fill(0); this.todo.length = 0; this.job = null; }
  // the rooms seen from room i, one byte a room, or null (not known yet: asked for)
  from(i) { if (!this.see[i] && !this.asked[i]) { this.asked[i] = 1; this.todo.push(i); } return this.see[i]; }
  get busy() { return this.job !== null || this.todo.length > 0; }
  step(until, now) {
    while (now() < until) {
      if (!this.job) { if (!this.todo.length) return; this.job = this._look(this.todo.shift()); }
      if (this.job.next().done) this.job = null;
    }
  }
  _grid() { const g = this.g = []; for (let i = 0; i < this.gx; i++) for (let j = 0; j < this.gz; j++) { const c = this.w.chunks && this.w.chunks.get((this.kx + i) + ',' + (this.kz + j)); g.push(c && c.ids ? c.ids : null); } }
  shut(x, y, z) {
    const i = (x >> 4) - this.kx, j = (z >> 4) - this.kz; if (i < 0 || j < 0 || i >= this.gx || j >= this.gz || y < 0 || y >= WH) return true;
    const c = this.g[i * this.gz + j]; return !c || SOLID[this.t[c[(((x & 15) << 4) | (z & 15)) * WH + y]]] === 1;
  }
  // is the line from a to b free of rock
  clear(a, b) {
    let x = Math.floor(a[0]), y = Math.floor(a[1]), z = Math.floor(a[2]); const X = Math.floor(b[0]), Y = Math.floor(b[1]), Z = Math.floor(b[2]), dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    const sx = dx > 0 ? 1 : -1, sy = dy > 0 ? 1 : -1, sz = dz > 0 ? 1 : -1, ux = Math.abs(1 / (dx || 1e-9)), uy = Math.abs(1 / (dy || 1e-9)), uz = Math.abs(1 / (dz || 1e-9));
    let tx = (dx > 0 ? x + 1 - a[0] : a[0] - x) * ux, ty = (dy > 0 ? y + 1 - a[1] : a[1] - y) * uy, tz = (dz > 0 ? z + 1 - a[2] : a[2] - z) * uz;
    for (let n = 0; n < 400; n++) {
      this.left--;
      if (this.shut(x, y, z)) return false;
      if (x === X && y === Y && z === Z) return true;
      if (tx <= ty && tx <= tz) { if (tx > 1) return true; x += sx; tx += ux; } else if (ty <= tz) { if (ty > 1) return true; y += sy; ty += uy; } else { if (tz > 1) return true; z += sz; tz += uz; }
    }
    return true;
  }
  // from one eye: which of the rooms known to be seen from about here (cand) are seen from the eye itself. begin() takes the eye, spend() goes on for so many cells
  // of line (true: done), hold[i] = how long room i counts as seen from now on; the places looked at shift from one time to the next. Nothing is made
  begin(x, y, z) { const e = this.e; e[0] = x; e[1] = y; e[2] = z; this.ri = 0; this.ti = 0; this.on = true; this.turn = (this.turn + 1) % 4; if (!this.g) this._grid(); }
  spend(cells, cand, hold, secs) {
    const q = this.q; this.left = cells;
    for (; this.ri < this.n; this.ri++, this.ti = 0) {
      const i = this.ri; if (cand[i] !== 1) continue;
      const b = this.R[i], w = b[3] - b[0] + 1, h = b[4] - b[1] + 1, l = b[5] - b[2] + 1, gx = clamp(Math.round(w / 3), 2, 6), gz = clamp(Math.round(l / 3), 2, 8), rg = this.ring[i] === 1, n = rg ? 96 : gx * gz * 3, ox = 0.3 + 0.4 * (this.turn & 1), oz = 0.3 + 0.2 * (this.turn & 2);
      for (; this.ti < n; this.ti++) {
        if (this.left < 0) return false;
        const t = (this.ti * 7) % n, k = t % 3, a = (t - k) / 3, u = a % gx, v = (a - u) / gx;
        if (rg) { const f = (a + ox) / 32 * TAU; q[0] = b[0] + w / 2 + Math.cos(f) * (w / 2 - 2.6); q[2] = b[2] + l / 2 + Math.sin(f) * (l / 2 - 2.6); } else { q[0] = b[0] + w * (u + ox) / gx; q[2] = b[2] + l * (v + oz) / gz; }
        q[1] = b[1] + h * (k === 0 ? 0.3 : k === 1 ? 0.62 : 0.92);
        if (this.shut(Math.floor(q[0]), Math.floor(q[1]), Math.floor(q[2])) || !this.clear(this.e, q)) continue;
        hold[i] = secs; break;
      }
    }
    this.on = false; return true;
  }
  *_look(i) {
    this._grid();
    const b = this.R[i], y = b[1] + 1.62, E = [], add = (x, z) => { if (!this.shut(Math.floor(x), Math.floor(y), Math.floor(z))) E.push([x, y, z]); };
    // eyes: over the floor, and just within every opening of its walls
    const W = b[3] - b[0] + 1, L = b[5] - b[2] + 1, nx = clamp(Math.round(W / 6), 1, 4), nz = clamp(Math.round(L / 6), 1, 5);
    const round = (B, fn) => { for (let k = 0; k < 24; k++) { const f = (k + 0.5) / 24 * TAU; fn((B[0] + B[3] + 1) / 2 + Math.cos(f) * ((B[3] - B[0] + 1) / 2 - 2.6), (B[2] + B[5] + 1) / 2 + Math.sin(f) * ((B[5] - B[2] + 1) / 2 - 2.6)); } };
    if (this.ring[i]) round(b, add); else for (let p = 0; p < nx; p++) for (let q = 0; q < nz; q++) add(b[0] + W * (p + 0.5) / nx, b[2] + L * (q + 0.5) / nz);
    if (!this.ring[i]) for (const x of [b[0] + 0.5, b[3] + 0.5]) for (const z of [b[2] + 0.5, b[5] + 0.5]) add(x, z);
    const Y = b[1] + 1, side = (n, at) => { let r = -1; for (let k = 0; k <= n; k++) { const o = k < n && !this.shut(...at(k, 1)) && !this.shut(...at(k, 0)); if (o && r < 0) r = k; if (!o && r >= 0) { for (const m of new Set([r, (r + k - 1) >> 1, k - 1])) { const q = at(m, 0); add(q[0] + 0.5, q[2] + 0.5); } r = -1; } } };
    side(L, (k, o) => [b[0] - o, Y, b[2] + k]); side(L, (k, o) => [b[3] + o, Y, b[2] + k]); side(W, (k, o) => [b[0] + k, Y, b[2] - o]); side(W, (k, o) => [b[0] + k, Y, b[5] + o]);
    yield;
    const out = new Uint8Array(this.n);
    for (let j = 0; j < this.n; j++) {
      const c = this.R[j], rg = this.ring[i] !== this.ring[j], near = c[0] <= b[3] + 2 && c[3] >= b[0] - 2 && c[2] <= b[5] + 2 && c[5] >= b[2] - 2 && c[1] <= b[4] + 2 && c[4] >= b[1] - 2;
      if (j === i || (near && (rg ? reaches(this.ring[i] ? b : c, this.ring[i] ? c : b) : this._touch(b, c)))) { out[j] = 1; continue; }
      const w = c[3] - c[0] + 1, h = c[4] - c[1] + 1, l = c[5] - c[2] + 1, gx = clamp(Math.round(w / 4), 2, 5), gz = clamp(Math.round(l / 4), 2, 6), T = [];
      if (this.ring[j]) round(c, (x, z) => { for (const k of [0.3, 0.62, 0.92]) if (!this.shut(Math.floor(x), Math.floor(c[1] + h * k), Math.floor(z))) T.push([x, c[1] + h * k, z]); });
      else for (const k of [0.3, 0.62, 0.92]) for (let p = 0; p < gx; p++) for (let q = 0; q < gz; q++) { const x = c[0] + w * (p + 0.5) / gx, yy = c[1] + h * k, z = c[2] + l * (q + 0.5) / gz; if (!this.shut(Math.floor(x), Math.floor(yy), Math.floor(z))) T.push([x, yy, z]); }
      let n = 0; out: for (const e of E) for (const t of T) { if (this.clear(e, t)) { out[j] = 1; break out; } if (++n % 60 === 0) yield; }
      yield;
    }
    this.see[i] = out;
  }
  // do two boxes stand door to door: an open cell of one with an open cell of the other beside it
  _touch(a, b) {
    const x0 = Math.max(a[0], b[0]) - 1, x1 = Math.min(a[3], b[3]) + 1, z0 = Math.max(a[2], b[2]) - 1, z1 = Math.min(a[5], b[5]) + 1, y = Math.max(a[1], b[1]) + 1;
    for (let x = Math.min(x0, x1); x <= Math.max(x0, x1); x++) for (let z = Math.min(z0, z1); z <= Math.max(z0, z1); z++) if (!this.shut(x, y, z)) return true;
    return false;
  }
}

// ------------------------------------------------------------------------------------------------- piles of vertices
// one merged mesh growing: positions, normals (bytes), uv (metres), the light column iA and the glow colour iC (bytes), and,
// for the glows, fluids and veins, the generators' aT aW aK aR
export class Pile {
  constructor(n = 512, ex = false) {
    this.nv = 0; this.ni = 0; this.ex = ex; this.places = null; this.seen = null; this.glow = false; this.row = 0; this.grp = 0;
    this.parts = [];                                  // its parts: [first vertex, end, first index, end, tie] (-1: up to where the next begins; the parts of one tie stand or fall together)
    this.O = new Uint8Array(n);                       // how open the part itself is there (its light without the place's)
    this.P = new Float32Array(n * 3); this.N = new Int8Array(n * 4); this.U = new Float32Array(n * 2);
    this.A = new Uint8Array(n * 4); this.G = new Uint8Array(n * 4); this.X = ex ? new Float32Array(n * 4) : null;
    this.I = new Uint32Array(n * 6);
  }
  need(v, i) {
    const up = (a, n) => { if (a.length >= n) return a; const b = new a.constructor(Math.max(n, a.length * 2)); b.set(a); return b; };
    const n = this.nv + v;
    this.O = up(this.O, n); this.P = up(this.P, n * 3); this.N = up(this.N, n * 4); this.U = up(this.U, n * 2); this.A = up(this.A, n * 4); this.G = up(this.G, n * 4);
    if (this.ex) this.X = up(this.X, n * 4);
    this.I = up(this.I, this.ni + i);
  }
  // another pile's vertices after these
  append(q) {
    this.need(q.nv, q.ni); const n = this.nv, put = (k, a) => this[k].set(q[k].subarray(0, q.nv * a), n * a);
    put('P', 3); put('N', 4); put('U', 2); put('A', 4); put('G', 4); put('O', 1); if (this.ex && q.X) put('X', 4);
    for (let i = 0; i < q.ni; i++) this.I[this.ni + i] = q.I[i] + n;
    this.nv += q.nv; this.ni += q.ni; return this;
  }
  mark() { this.parts.push([this.nv, -1, this.ni, -1, this.grp]); }
  // the k-th part's extent: [v0, v1, i0, i1]
  part(k) { const q = this.parts[k], n = this.parts[k + 1]; return [q[0], q[1] >= 0 ? q[1] : n ? n[0] : this.nv, q[2], q[3] >= 0 ? q[3] : n ? n[2] : this.ni]; }
  geometry(plain = false) {
    const g = new THREE.BufferGeometry(), n = this.nv;
    g.setAttribute('position', new THREE.BufferAttribute(this.P.slice(0, n * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(this.N.slice(0, n * 4), 4, true));
    g.setAttribute('uv', new THREE.BufferAttribute(this.U.slice(0, n * 2), 2));
    if (!plain) {
      const c = this.places ? this.places.length : 1, w = this.glow ? new Float32Array(c * 4) : null; if (w) for (let i = 0; i < c; i++) { w[i * 4 + 2] = 1; w[i * 4 + 3] = 1; }
      g.setAttribute('iA', w ? new THREE.InstancedBufferAttribute(w, 4) : new THREE.BufferAttribute(this.A.slice(0, n * 4), 4, false)); g.setAttribute('iC', new THREE.BufferAttribute(this.G.slice(0, n * 4), 4, true));
    }
    if (this.ex) {
      const ib = new THREE.InterleavedBuffer(this.X.slice(0, n * 4), 4);
      ['aT', 'aW', 'aK', 'aR'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(ib, 1, i)));
    }
    g.setIndex(new THREE.BufferAttribute(n > 65535 ? this.I.slice(0, this.ni) : Uint16Array.from(this.I.subarray(0, this.ni)), 1));
    return g;
  }
}

// ------------------------------------------------------------------------------------------------- curves and sections
// a line of points with a frame at each: B is `side` (kept square to the way), N = B x T; or, without a side, carried along
export function rail(pts, side = null) {
  const n = pts.length, F = { n, P: pts, T: [], N: [], B: [], s: [0] };
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    let x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2]; const l = Math.hypot(x, y, z) || 1;
    F.T.push([x / l, y / l, z / l]);
    if (i) { const p = pts[i - 1], q = pts[i]; F.s.push(F.s[i - 1] + Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2])); }
  }
  let prev = side || (Math.abs(F.T[0][1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]);
  if (!side) { const t = F.T[0]; prev = cross(t, prev); }
  for (let i = 0; i < n; i++) {
    const t = F.T[i], s = side || prev, d = s[0] * t[0] + s[1] * t[1] + s[2] * t[2];
    let b = [s[0] - t[0] * d, s[1] - t[1] * d, s[2] - t[2] * d]; const l = Math.hypot(b[0], b[1], b[2]);
    b = l > 1e-6 ? [b[0] / l, b[1] / l, b[2] / l] : prev;
    F.B.push(b); F.N.push(cross(b, t)); prev = b;
  }
  F.len = F.s[n - 1];
  return F;
}
// a place d metres along a rail: [point, way, outward, side]
export function along(F, d) {
  let i = 0; while (i < F.n - 2 && F.s[i + 1] < d) i++;
  const k = clamp((d - F.s[i]) / Math.max(1e-6, F.s[i + 1] - F.s[i])), m = (a, b) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)], u = (v) => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
  const T = u(m(F.T[i], F.T[i + 1])), B = u(m(F.B[i], F.B[i + 1]));
  return [m(F.P[i], F.P[i + 1]), T, cross(B, T), B];
}
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// n + 1 points along a polyline of control points, smoothed (centripetal Catmull-Rom by hand would do no better at these spans)
export function curve(ctl, n) {
  const c = new THREE.CatmullRomCurve3(ctl.filter((p) => p.every(fin)).map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
  return c.getSpacedPoints(n).map((v) => [v.x, v.y, v.z]);
}
// a hanging line from a to b, sagging g metres at its middle
export function hang(a, b, g, n = 10) {
  const o = [];
  for (let i = 0; i <= n; i++) { const t = i / n; o.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t) - 4 * g * t * (1 - t), lerp(a[2], b[2], t)]); }
  return o;
}
// a section round a ring: n points of radius 1 (flat k across B)
export function ringSec(n, k = 1, turn = 0) { const o = []; for (let j = 0; j < n; j++) { const a = j / n * TAU + turn; o.push([Math.cos(a), Math.sin(a) * k, 1]); } return o; }

// ------------------------------------------------------------------------------------------------- the builder
const ROW = new Map(MATTERS.map((n, i) => [n, 2 + i]));                             // (a matter's number in the byte form of iA: bmat.js, LIT_FRAG)
const LITS = new Set(['lit', ...MATTERS]), GLOWS = new Set(['glow', 'glowSoft', 'haze', 'corona']);
const BATCHED = (name) => LITS.has(name) || GLOWS.has(name);                       // (drawn by the batch program: iA and iC; the others bring aT aW aK aR)
const litOf = (name) => LITS.has(name);
const M4 = THREE.Matrix4;
const add = (p, v, k = 1) => [p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k], mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
const _m = new M4(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(), _e = new THREE.Euler();
// a matrix from a place, a turn (Euler radians, or the axes [x, y, z] of a frame) and a scale
export function mat(p, rot = null, s = 1) {
  const m = new M4();
  if (rot && Array.isArray(rot[0])) {
    const [x, y, z] = rot, k = typeof s === 'number' ? [s, s, s] : s;
    m.set(x[0] * k[0], y[0] * k[1], z[0] * k[2], p[0], x[1] * k[0], y[1] * k[1], z[1] * k[2], p[1], x[2] * k[0], y[2] * k[1], z[2] * k[2], p[2], 0, 0, 0, 1);
    return m;
  }
  _e.set(rot ? rot[0] : 0, rot ? rot[1] : 0, rot ? rot[2] : 0);
  return m.compose(_v.set(p[0], p[1], p[2]), _q.setFromEuler(_e), typeof s === 'number' ? _s.set(s, s, s) : _s.set(s[0], s[1], s[2]));
}
// is some of a stretch of a cross piece (u, y, s) under the height where its wall begins on that side: cut = [the low wall's, the high wall's, the hall's middle]
function under(p, v0, v1, cut) { for (let v = v0; v < v1; v++) { const x = p.P[v * 3], y = p.P[v * 3 + 1]; if (y < (x < cut[2] ? cut[0] : cut[1])) return true; } return false; }
const SAVE = 420;                                    // (the vertices a draw must save to be worth it)
export class Builder {
  // hall: shapeHall's; cells, mask; o: { q (1 | 0.45), glow [r, g, b] (the hall's seam and rim colour), amb (the light nothing takes away) }
  constructor(hall, cells, mask, o = {}) {
    this.h = hall; this.cells = cells; this.mask = mask;
    this.q = o.q === undefined ? 1 : o.q; this.low = this.q < 0.7;
    this.glow = o.glow || [0.3, 1, 0.55]; this.gi = 0; this.amb = o.amb === undefined ? 0.05 : o.amb; this.kv = o.kv === undefined ? 1 : o.kv;
    this.lamps = []; this.piles = new Map(); this.kits = new Map(); this.meshes = [];
    this.vmax = o.vmax || 9000; this.price = o.price || 1e9;       // (stored vertices up to which small parts are merged, a draw saved for each; and the most such a draw may cost)
    this.meter = { draws: 0, tris: 0, verts: 0, inst: 0, dropped: 0, ms: 0, why: {} };
    this.frames = null;                               // (a module's own places: the light is taken as their mean)
    this.grp = 0; this.ties = 0;
    this.lib = null; this.room = 0;                   // (the ways of a deck: pieces drawn once for all its rooms, gather(); which of them this is)
    this.raw = !cells;                                // (a sketch: a kit part's own geometry, no mask and no light)
    this.T = null;                                    // (the frame everything is given in: see within())
  }
  // from here on everything is given in the hall's own frame: a straight hall's [u across, y up, s along], a round one's [x, y, z] from its middle
  within(h = this.h) { this.T = h.round ? mat([h.c[0], 0, h.c[1]]) : mat(h.P(0, 0, 0), [h.V, [0, 1, 0], h.S]); return this; }
  pt(p) { if (!this.T) return p; const e = this.T.elements; return [e[0] * p[0] + e[4] * p[1] + e[8] * p[2] + e[12], e[1] * p[0] + e[5] * p[1] + e[9] * p[2] + e[13], e[2] * p[0] + e[6] * p[1] + e[10] * p[2] + e[14]]; }
  // (and a place of the hive's local frame in the hall's own)
  own(p) { return this.h.round ? [p[0] - this.h.c[0], p[1], p[2] - this.h.c[1]] : this.h.U(p); }
  get _x() { return this.T && !this.frames && !this.raw ? this.T : null; }
  // is a place of the hall free of everything the mask knows; is it in something solid
  free(p) { const q = this.pt(p); return !this.mask.hit(q[0], q[1], q[2]); }
  solid(p) { const q = this.pt(p); return this.cells.solidAt(q[0], q[1], q[2]); }
  n(k, least = 3) { return Math.max(least, Math.round(k * this.q)); }
  // ---- the light
  // a baked lamp: at p, reaching about r metres, k strong
  lamp(p, r, k) { const q = this.pt(p); this.lamps.push([q[0], q[1], q[2], 1 / (r * r), k]); }
  // the light at a point on a surface facing n (0..1 as the shader's block light wants it), ao: how open the part itself is there
  shade(x, y, z, nx, ny, nz, ao = 1) {
    if (this.raw) return ao;
    const F = this.frames;
    if (!F) return this._shade(x, y, z, nx, ny, nz, ao);
    let s = 0;
    for (const m of F) {
      const e = m.elements;
      s += this._shade(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14],
        e[0] * nx + e[4] * ny + e[8] * nz, e[1] * nx + e[5] * ny + e[9] * nz, e[2] * nx + e[6] * ny + e[10] * nz, ao);
    }
    return s / F.length;
  }
  _shade(x, y, z, nx, ny, nz, ao) {
    const c = this.cells, v = c.light(x + nx * 0.45, y + ny * 0.45, z + nz * 0.45);
    let o = 1;
    if (c.solidAt(x + nx * 0.3, y + ny * 0.3, z + nz * 0.3)) o -= 0.38;
    if (c.solidAt(x + nx * 0.75, y + ny * 0.75, z + nz * 0.75)) o -= 0.2;
    if (c.solidAt(x + nx * 1.5, y + ny * 1.5, z + nz * 1.5)) o -= 0.1;
    let e = this.amb + this.kv * v * Math.sqrt(v) * 0.9;
    for (const L of this.lamps) {
      const dx = L[0] - x, dy = L[1] - y, dz = L[2] - z, d2 = dx * dx + dy * dy + dz * dz, k = L[4] / (1 + d2 * L[3] * 4);
      if (k < 0.004) continue;
      const nl = (dx * nx + dy * ny + dz * nz) / Math.sqrt(d2 + 0.01);
      e += k * (0.22 + 0.78 * Math.max(0, nl)) * (d2 * L[3] > 4 ? Math.max(0, 1 - (d2 * L[3] - 4) / 12) : 1);
    }
    e *= o * ao;
    return Math.pow(clamp(e, 0, 1.4) / 1.4 * 1.4, 2 / 3);
  }
  // the ceiling's underside over a point, and the floor under one (by the voxels), as heights
  above(p, up = 14) { p = this.pt(p); const c = this.cells, x = Math.floor(p[0]), z = Math.floor(p[2]); let y = Math.floor(p[1]); for (let i = 0; i < up; i++, y++) if (c.solid(x, y, z)) return y; return y; }
  floorAt(p, down = 20) { p = this.pt(p); const c = this.cells, x = Math.floor(p[0]), z = Math.floor(p[2]); let y = Math.floor(p[1]); for (let i = 0; i < down; i++, y--) if (c.solid(x, y, z)) return y + 1; return y + 1; }
  // ---- merged parts
  pile(name) {
    if (name === 'glow') name = 'glowSoft';           // (a flat glow is a soft one seen in its middle: _v writes its uv so, and both are one draw)
    let p = this.piles.get(name);
    if (!p) { this.piles.set(name, p = new Pile(1024, !BATCHED(name.split(':')[0]))); p.glow = GLOWS.has(name); p.row = ROW.get(name) || 0; }
    p.grp = this.grp;
    return p;
  }
  // what fn draws in a module stands or falls together: where one part of it is refused, none of it is laid (so nothing is left hanging by itself)
  tie(fn) { const was = this.grp; this.grp = ++this.ties; try { return fn(); } finally { this.grp = was; } }
  // one vertex into a pile; ao: how open the part itself is there (its light is baked at the end: _bake). A glow's strength goes into its colour: the
  // light column's own strength is then one number a mesh, which the hall moves (its power, the hive's breath)
  _v(p, x, y, z, nx, ny, nz, u, v, ao, gi, col) {
    const i = p.nv++, i3 = i * 3, i4 = i * 4, i2 = i * 2, k = p.glow ? clamp(gi) : 1;
    p.P[i3] = x; p.P[i3 + 1] = y; p.P[i3 + 2] = z;
    p.N[i4] = Math.round(nx * 127); p.N[i4 + 1] = Math.round(ny * 127); p.N[i4 + 2] = Math.round(nz * 127);
    p.U[i2] = u; p.U[i2 + 1] = v; p.O[i] = Math.round(clamp(ao) * 255);
    p.A[i4] = 0; p.A[i4 + 1] = 0; p.A[i4 + 2] = p.row; p.A[i4 + 3] = Math.round(clamp(gi) * 255);
    p.G[i4] = Math.round(clamp(col[0] * k) * 255); p.G[i4 + 1] = Math.round(clamp(col[1] * k) * 255); p.G[i4 + 2] = Math.round(clamp(col[2] * k) * 255); p.G[i4 + 3] = 255;
    return i;
  }
  // the light of a pile's vertices, a hundred and some a step
  *_bake(p) {
    const f = this.frames; let n = 0;
    for (let i = 0; i < p.nv; i++) {
      this.frames = p.seen || null;
      p.A[i * 4 + 1] = Math.round(clamp(this.shade(p.P[i * 3], p.P[i * 3 + 1], p.P[i * 3 + 2], p.N[i * 4] / 127, p.N[i * 4 + 1] / 127, p.N[i * 4 + 2] / 127, p.O[i] / 255)) * 255);
      n += p.seen ? p.seen.length : 1; if (n > 160) { n = 0; this.frames = f; yield; }
    }
    this.frames = f;
  }
  // a finished geometry (biomech's) put down under a matrix. o: ao (a number or (x, y, z of its own frame) => 0..1), gi, col, free (dispose
  // it after), force (put it though the mask says no). false: the mask refused it
  add(name, geo, m = null, o = {}) {
    if (!geo) return false;
    if (this._x && !o.laid) m = m ? new M4().multiplyMatrices(this._x, m) : this._x;
    if (!o.force && !this.frames && !this.raw) { const w = this.mask.test(geo, m, o.step || 1); if (w) { if (o.free) geo.dispose(); return this._no(name, w); } }
    const p = this.pile(name), fl = name === 'glow', i00 = p.ni; p.mark();
    const a = geo.attributes, P = a.position.array, N = a.normal.array, U = a.uv.array, nv = a.position.count, I = geo.index ? geo.index.array : null, ni = I ? I.length : nv;
    p.need(nv, ni);
    const e = (m || _m.identity()).elements, base = p.nv, gi = o.gi === undefined ? this.gi : o.gi, col = o.col || this.glow;
    const sx = 1 / (Math.hypot(e[0], e[1], e[2]) || 1), sy = 1 / (Math.hypot(e[4], e[5], e[6]) || 1), sz = 1 / (Math.hypot(e[8], e[9], e[10]) || 1);
    const ks = o.uv || 1;
    for (let i = 0; i < nv; i++) {
      const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], a0 = N[i * 3] * sx * sx, a1 = N[i * 3 + 1] * sy * sy, a2 = N[i * 3 + 2] * sz * sz;
      let nx = e[0] * a0 + e[4] * a1 + e[8] * a2, ny = e[1] * a0 + e[5] * a1 + e[9] * a2, nz = e[2] * a0 + e[6] * a1 + e[10] * a2;
      const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      const X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
      const ao = typeof o.ao === 'function' ? o.ao(x, y, z) : o.ao === undefined ? 1 : o.ao;
      this._v(p, X, Y, Z, nx, ny, nz, fl ? 0.5 : U[i * 2] * ks, fl ? 0.5 : U[i * 2 + 1] * ks, ao, typeof gi === 'function' ? gi(x, y, z) : gi, col);
      if (p.ex) { const j = (p.nv - 1) * 4; p.X[j] = a.aT ? a.aT.array[i] : 0; p.X[j + 1] = a.aW ? a.aW.array[i] : 0; p.X[j + 2] = a.aK ? a.aK.array[i] : 0; p.X[j + 3] = a.aR ? a.aR.array[i] : 0; }
    }
    for (let i = 0; i < ni; i++) p.I[p.ni++] = base + (I ? I[i] : i);
    if (o.free) geo.dispose();
    if (!o.force && !this.frames && !this.raw) { const w = this.mask.faces(p, null, i00, p.ni); if (w) { p.nv = base; p.ni = i00; p.parts.pop(); return this._no(name, w); } }
    return true;
  }
  // a skin through rows of points: get(i, j) -> [x, y, z, ao?] for i < ni (along), j < nj (across); normals from the grid itself. o: closed
  // (the last column joins the first), flip, gi (a number or (i, j) => ), col, hard (j => true: a crease at that column), us, vs (uv scales), ao
  skin(name, ni, nj, get, o = {}) {
    if (o.split > 1 && this.T && !this.frames && !this.raw && !o.force) return this._alone(name, () => this.skin(name, ni, nj, get, o));
    const p = this.pile(name), fl = name === 'glow', Q = [], cl = !!o.closed, cols = [];
    const X = this._x;
    for (let i = 0; i < ni; i++) { const row = []; for (let j = 0; j < nj; j++) { const q = get(i, j); if (X) { const e = X.elements, x = q[0], y = q[1], z = q[2]; row.push([e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14], q[3]]); } else row.push(q); } Q.push(row); }
    // columns to write: a crease writes its column twice (each with its own side's normal)
    for (let j = 0; j < nj; j++) { if (o.hard && o.hard(j) && (cl || (j > 0 && j < nj - 1))) { cols.push([j, -1], [j, 1]); } else cols.push([j, 0]); }
    if (cl) cols.push([0, o.hard && o.hard(0) ? -1 : 0, 1]);
    if (cl && o.hard && o.hard(0)) cols.shift();      // (column 0's first copy is the closing one)
    const nc = cols.length;
    if (!o.force && !this.frames && !this.raw) for (let i = 0; i < ni; i++) for (let j = 0; j < nj; j++) { const w = this.mask.hit(Q[i][j][0], Q[i][j][1], Q[i][j][2]); if (w) return this._no(name, w); }
    const sp = o.split > 1 ? Math.min(o.split, ni - 1) : 1, R = this._rows(Q, sp, o), nr = R.length;      // (the rows that are drawn)
    p.need(nr * nc, (nr - 1) * (nc - 1) * 6); p.mark();
    const i00 = p.ni, np = p.parts.length;
    const base = p.nv, col = o.col || this.glow, sg = o.flip ? -1 : 1, us = o.us || 1, vs = o.vs || 1;
    const at = (i, j) => Q[i][cl ? (j + nj) % nj : clamp(j, 0, nj - 1)];
    const V = new Array(nj + 1).fill(0);
    for (let r = 0; r < nr; r++) {
      const i = R[r], i0 = r ? R[r - 1] : 0; let u = 0, last = null;
      for (let c = 0; c < nc; c++) {
        const [j, side, end] = cols[c], q = Q[i][j];
        const a = side > 0 ? q : at(i, j - 1), b = side < 0 ? q : at(i, j + 1), d = Q[Math.max(0, i - 1)][j], f = Q[Math.min(ni - 1, i + 1)][j];
        const ax = b[0] - a[0], ay = b[1] - a[1], az = b[2] - a[2], bx = f[0] - d[0], by = f[1] - d[1], bz = f[2] - d[2];
        let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; const l = Math.hypot(nx, ny, nz);
        if (l > 1e-9) { nx *= sg / l; ny *= sg / l; nz *= sg / l; } else { nx = 0; ny = sg; nz = 0; }
        if (last) u += Math.hypot(q[0] - last[0], q[1] - last[1], q[2] - last[2]);
        last = q;
        const k = end ? nj : j;
        if (i && !(side > 0)) V[k] += Math.hypot(q[0] - Q[i0][j][0], q[1] - Q[i0][j][1], q[2] - Q[i0][j][2]);
        const gi = typeof o.gi === 'function' ? o.gi(i, j) : o.gi === undefined ? this.gi : o.gi, ao = (q[3] === undefined ? 1 : q[3]) * (typeof o.ao === 'function' ? o.ao(i, j) : o.ao === undefined ? 1 : o.ao);
        this._v(p, q[0], q[1], q[2], nx, ny, nz, fl ? 0.5 : u * us, fl ? 0.5 : V[k] * vs, ao, gi, typeof col === 'function' ? col(i, j) : col);
        if (p.ex) { const x = (p.nv - 1) * 4; p.X[x] = o.t ? o.t(i, j) : V[k]; p.X[x + 1] = 1; p.X[x + 2] = o.k || 0; p.X[x + 3] = o.r ? o.r(i, j) : Math.cos(j / nj * TAU); }
      }
    }
    // (o.split: so many parts along it, each of which stands or falls alone where the piece is laid)
    const J = sp > 1 && this.frames ? [0] : null; let was = p.ni, r0 = 0, part = 0;
    if (sp > 1) p.parts.pop();
    for (let i = 0; i + 1 < nr; i++) {
      for (let c = 0; c + 1 < nc; c++) {
        if (cols[c][0] === cols[c + 1][0] && !cols[c + 1][2]) continue;     // (the two copies of a crease)
        const a = base + i * nc + c, b = a + 1, d = a + nc, e = d + 1;
        if (o.flip) { p.I[p.ni] = a; p.I[p.ni + 1] = d; p.I[p.ni + 2] = b; p.I[p.ni + 3] = d; p.I[p.ni + 4] = e; p.I[p.ni + 5] = b; } else { p.I[p.ni] = a; p.I[p.ni + 1] = b; p.I[p.ni + 2] = d; p.I[p.ni + 3] = d; p.I[p.ni + 4] = b; p.I[p.ni + 5] = e; }
        p.ni += 6;
      }
      const e = R[i + 1]; if (sp > 1 && Math.floor(e * sp / (ni - 1)) > part) { part = Math.floor(e * sp / (ni - 1)); p.parts.push([base + r0 * nc, base + (i + 2) * nc, was, p.ni, p.grp]); r0 = i + 1; was = p.ni; if (J) J.push(e); }
    }
    if (J && cl) (p.chains = p.chains || []).push({ k: p.parts.length - sp, n: sp, flip: !!o.flip, R: J.map((i) => { const m = (k) => { const c = [0, 0, 0]; for (const q of Q[k]) for (let a = 0; a < 3; a++) c[a] += q[a] / nj; return c; }, a = m(Math.max(0, i - 1)), b = m(Math.min(ni - 1, i + 1)), l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1; return { c: m(i), t: [(b[0] - a[0]) / l, (b[1] - a[1]) / l, (b[2] - a[2]) / l], q: Q[i] }; }) });
    if (!o.force && !this.frames && !this.raw) { const w = this.mask.faces(p, null, i00, p.ni); if (w) { p.nv = base; p.ni = i00; p.parts.length = np - 1; return this._no(name, w); } }
    return true;
  }
  // of a skin's rows those that matter: one is left out where it lies within `eps` metres of the straight between its neighbours (and as open, and as bright), no two that
  // stay further apart than `far` (the light is taken at them, the mask asks them); the borders of a split piece's stretches stay
  _rows(Q, sp, o) {
    const n = Q.length, nj = Q[0].length, all = o.all || n < 3 || typeof o.col === 'function', out = [0]; if (all) { for (let i = 1; i < n; i++) out.push(i); return out; }
    const eps = this.raw ? 0.004 : this.low ? 0.03 : 0.016, far = this.raw ? 1e9 : 1.7, S = [0], gf = typeof o.gi === 'function' ? o.gi : null, af = typeof o.ao === 'function' ? o.ao : null;
    for (let i = 1; i < n; i++) { let l = 0; for (let j = 0; j < nj; j++) l += Math.hypot(Q[i][j][0] - Q[i - 1][j][0], Q[i][j][1] - Q[i - 1][j][1], Q[i][j][2] - Q[i - 1][j][2]); S.push(S[i - 1] + l / nj); }
    const border = (i) => sp > 1 && Math.floor(i * sp / (n - 1)) > Math.floor((i - 1) * sp / (n - 1)), w = (q) => (q[3] === undefined ? 1 : q[3]);
    const fits = (a, b) => {
      const A = Q[a], B = Q[b]; if (S[b] - S[a] > far) return false;
      for (let i = a + 1; i < b; i++) {
        const t = (S[i] - S[a]) / Math.max(1e-9, S[b] - S[a]), C = Q[i];
        for (let j = 0; j < nj; j++) {
          const x = C[j][0] - lerp(A[j][0], B[j][0], t), y = C[j][1] - lerp(A[j][1], B[j][1], t), z = C[j][2] - lerp(A[j][2], B[j][2], t);
          if (x * x + y * y + z * z > eps * eps || Math.abs(w(C[j]) - lerp(w(A[j]), w(B[j]), t)) > 0.1) return false;
          if ((gf && Math.abs(gf(i, j) - lerp(gf(a, j), gf(b, j), t)) > 0.06) || (af && Math.abs(af(i, j) - lerp(af(a, j), af(b, j), t)) > 0.1)) return false;
        }
      }
      return true;
    };
    for (let a = 0; a < n - 1;) { let b = a + 1; while (b < n - 1 && !border(b) && fits(a, b + 1)) b++; out.push(b); a = b; }
    return out;
  }
  // a section carried along a rail (rail()): sec: [[n, b, ao?], ...] in units of r, or (i, t) => such a list; r: a number, [rn, rb] or (t, i) => either. o:
  // as skin's (closed unless o.open), cap (0 none, 1 the start, 2 the end, 3 both)
  loft(name, F, sec, r = 1, o = {}) {
    if (o.split > 1 && this.T && !this.frames && !this.raw && !o.force) return this._alone(name, () => this.loft(name, F, sec, r, o));
    const n = F.n, rows = [], fnS = typeof sec === 'function', fnR = typeof r === 'function';
    let nj = 0, rev = false;
    if (!o.open) { const S = fnS ? sec(0, 0) : sec; let a = 0; for (let j = 0; j < S.length; j++) { const p = S[j], q = S[(j + 1) % S.length]; a += p[0] * q[1] - q[0] * p[1]; } rev = a < 0; }
    for (let i = 0; i < n; i++) {
      const t = n > 1 ? F.s[i] / (F.len || 1) : 0, S = fnS ? sec(i, t) : sec, R = fnR ? r(t, i) : r, rn = Array.isArray(R) ? R[0] : R, rb = Array.isArray(R) ? R[1] : R;
      const P = F.P[i], N = F.N[i], B = F.B[i];
      nj = S.length;
      rows.push((rev ? S.slice().reverse() : S).map((q) => { const a = q[0] * rn, b = q[1] * rb; return [P[0] + N[0] * a + B[0] * b, P[1] + N[1] * a + B[1] * b, P[2] + N[2] * a + B[2] * b, q[2] === undefined ? 1 : q[2]]; }));
    }
    const ok = this.skin(name, n, nj, (i, j) => rows[i][j], Object.assign({ closed: !o.open }, o));
    if (ok && o.cap) {
      const p = this.pile(name), fl = name === 'glow', col = typeof o.col === 'function' ? o.col(0, 0) : o.col || this.glow, gi = typeof o.gi === 'function' ? o.gi(0, 0) : o.gi === undefined ? this.gi : o.gi;
      if (o.split > 1) p.mark();
      for (const [bit, i, sg] of [[1, 0, -1], [2, n - 1, 1]]) {
        if (!(o.cap & bit)) continue;
        const X = this._x, e = X ? X.elements : null, t = F.T[i], T = e ? [e[0] * t[0] + e[4] * t[1] + e[8] * t[2], e[1] * t[0] + e[5] * t[1] + e[9] * t[2], e[2] * t[0] + e[6] * t[1] + e[10] * t[2]] : t;
        const R = X ? rows[i].map((q) => this.pt(q)) : rows[i], c = [0, 0, 0];
        for (const q of R) for (let k = 0; k < 3; k++) c[k] += q[k] / nj;
        p.need(nj + 1, nj * 3);
        const nx = T[0] * sg, ny = T[1] * sg, nz = T[2] * sg, b0 = this._v(p, c[0], c[1], c[2], nx, ny, nz, fl ? 0.5 : 0, fl ? 0.5 : 0, 0.9, gi, col);
        for (let j = 0; j < nj; j++) this._v(p, R[j][0], R[j][1], R[j][2], nx, ny, nz, fl ? 0.5 : R[j][0] - c[0] + R[j][2] - c[2], fl ? 0.5 : R[j][1] - c[1], 0.9, gi, col);
        for (let j = 0; j < nj; j++) { const a = b0 + 1 + j, d = b0 + 1 + (j + 1) % nj; if (sg > 0) p.I.set([b0, a, d], p.ni); else p.I.set([b0, d, a], p.ni); p.ni += 3; }
      }
    }
    return ok;
  }
  // a round rope along points
  rope(name, pts, r, o = {}) {
    const F = rail(pts, o.side || null), k = o.radial || this.n(6, 4);
    return this.loft(name, F, ringSec(k, o.flat || 1), r, o);
  }
  // ---- light seen: a soft disc in the plane of a and b (unit vectors), ra x rb, of colour col, k strong; v0..v1: the stretch of it along b
  disc(p, a, b, ra, rb, col, k, v0 = 0, v1 = 1, name = 'glowSoft') {
    // (drawn in, or left out, where it would stand in something of the hall's)
    if (!this.frames && !this.raw) for (let n = 0; ; n++) {
      const ni = Math.max(2, Math.ceil(ra / 0.3)), nj = Math.max(4, Math.ceil(rb * (v1 - v0) * 2 / 0.3));
      let w = 0; for (let i = -ni; i <= ni && !w; i++) for (let j = 0; j <= nj && !w; j++) { const s = i / ni * ra, t = lerp(v0 * 2 - 1, v1 * 2 - 1, j / nj) * rb, q = this.pt([p[0] + a[0] * s + b[0] * t, p[1] + a[1] * s + b[1] * t, p[2] + a[2] * s + b[2] * t]); w = this.mask.hit(q[0], q[1], q[2], true); }
      if (!w) break; if (n > 2) return this._no('disc', w); ra *= 0.66; rb *= v0 > 0 ? 1 : 0.66;
    }
    const pl = this.pile(name), X = this._x, n = cross(a, b); pl.need(4, 6); pl.mark();
    const i0 = pl.nv, N = X ? this.pt([p[0] + n[0], p[1] + n[1], p[2] + n[2]]).map((v, i) => v - this.pt(p)[i]) : n;
    for (const [s, t] of [[-1, v0 * 2 - 1], [1, v0 * 2 - 1], [1, v1 * 2 - 1], [-1, v1 * 2 - 1]]) {
      let q = [p[0] + a[0] * s * ra + b[0] * t * rb, p[1] + a[1] * s * ra + b[1] * t * rb, p[2] + a[2] * s * ra + b[2] * t * rb]; if (X) q = this.pt(q);
      this._v(pl, q[0], q[1], q[2], N[0], N[1], N[2], s / 2 + 0.5, t / 2 + 0.5, 0, k, col);
    }
    pl.I.set([i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3], pl.ni); pl.ni += 6;
  }
  // a halo round p: three crossed discs; and a shaft of light falling from p: crossed sheets, brightest at the top, gone after len metres
  halo(p, r, col, k) { const X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1]; this.disc(p, X, Y, r, r, col, k); this.disc(p, Z, Y, r, r, col, k); this.disc(p, X, Z, r, r, col, k); }
  shaft(p, r, len, col, k, n = 3) { for (let i = 0; i < n; i++) { const a = i / n * Math.PI + 0.4; this.disc(p, [Math.cos(a), 0, Math.sin(a)], [0, -1, 0], r, len, col, k, 0.5, 1); } }
  // ---- kits: one part, many places
  // a part (made once by fn() -> geometry) in one material; put(key, matrix, o) lays a copy: its light taken at its own middle
  // (o.far: it is seen from another room, too, however small it is)
  kit(key, name, fn, o = {}) { if (!this.kits.has(key)) this.kits.set(key, { name, fn, geo: null, M: [], A: [], C: [], far: !!o.far }); return key; }
  put(key, m, o = {}) {
    const k = this.kits.get(key);
    if (!k) return false;
    if (!k.geo) { k.geo = k.fn(); k.geo.computeBoundingSphere(); }
    if (this.frames || this.raw) return this.add(k.name, k.geo, m, { gi: o.gi, col: o.col, ao: o.ao });       // (inside a module: part of it)
    if (this._x) { m = new M4().multiplyMatrices(this._x, m); if (o.n) { const e = this._x.elements, v = o.n; o = Object.assign({}, o, { n: [e[0] * v[0] + e[4] * v[1] + e[8] * v[2], e[1] * v[0] + e[5] * v[1] + e[9] * v[2], e[2] * v[0] + e[6] * v[1] + e[10] * v[2]] }); } }
    if (!o.force) { if (!k.f) { const I = k.geo.index; k.f = { P: k.geo.attributes.position.array, I: I ? I.array : null, ni: I ? I.count : 0, glow: false }; } const w = this.mask.test(k.geo, m, o.step || 1) || (k.f.I ? this.mask.faces(k.f, m) : 0); if (w) return this._no(key, w, m); }
    const e = m.elements, c = k.geo.boundingSphere.center, x = e[0] * c.x + e[4] * c.y + e[8] * c.z + e[12], y = e[1] * c.x + e[5] * c.y + e[9] * c.z + e[13], z = e[2] * c.x + e[6] * c.y + e[10] * c.z + e[14];
    let n = o.n || null, l;
    if (o.lit !== undefined) l = o.lit;
    else if (n) l = this.shade(x, y, z, n[0], n[1], n[2], o.ao === undefined ? 1 : o.ao);
    else l = (this.shade(x, y, z, 0, -1, 0, 1) + this.shade(x, y, z, 1, 0, 0, 1) + this.shade(x, y, z, -1, 0, 0, 1) + this.shade(x, y, z, 0, 0, 1, 1) + this.shade(x, y, z, 0, 0, -1, 1)) / 5 * (o.ao === undefined ? 1 : o.ao);
    for (let i = 0; i < 16; i++) k.M.push(e[i]);
    k.A.push(0, l, 1, o.gi === undefined ? this.gi : o.gi);
    const g = o.col || this.glow; k.C.push(g[0], g[1], g[2]);
    return true;
  }
  // ---- modules: a piece of the hall built once and drawn at several places (matrices): its light is the mean of the first, the middle and the
  // last. o.share: the name a deck's ways know it by: drawn once for all their rooms. fn(B) draws it. Where some of it would stand in the way, that place gets the parts of it that do not, merged (o.whole: none of it).
  // o.hold: points of it that must lie in the rock or the shell (a wall dug away takes its dressing with it). The places kept whole are returned.
  // A place's matrix may carry .cut: the heights under which its feet have no wall (under())
  *module(key, places, fn, o = {}) {
    if (!places.length) return [];
    if (this.T) places = places.map((m) => { const q = new M4().multiplyMatrices(this.T, m); if (m.cut) q.cut = m.cut; q.from = m; return q; });
    const some = places.length > 3 ? [places[0], places[places.length >> 1], places[places.length - 1]] : places, real = this.piles, keep = [];
    let E = this.lib && o.share ? this.lib.get(o.share) : null, mine = E ? E.mine : null;
    if (!mine) {
      this.frames = some; mine = this.piles = new Map(); try { yield* fn(this); } finally { this.piles = real; this.frames = null; }
      if (this.lib && o.share) { this.lib.set(o.share, E = { mine, by: this, key, at: [] }); for (const p of mine.values()) p.seen = some; }
    }
    const L = [];
    for (const m of places) {
      if (o.hold && !this.held(o.hold, m)) { this._no(key, WHY.ROCK, m); continue; }
      let w = 0;
      if (!o.force) for (const p of mine.values()) if ((w = this.mask.pile(p, m, o.step || 1) || this.mask.faces(p, m))) break;
      if (!w && !m.cut) { keep.push(m); L.push({ m, r: this.room, st: null, ends: null }); yield; continue; }
      if (o.whole) { this._no(key, w, m); yield; continue; }
      yield;
      const c = yield* this._place(key, mine, m, o, w); if (c) L.push(c);
      yield;
    }
    if (E) E.at.push(...L); else yield* this._sort(key, mine, L);
    this._shoes(L); return keep;
  }
  // one split skin or loft drawn straight into the hall: laid like a module's at one place
  _alone(name, draw) {
    const real = this.piles, mine = this.piles = new Map(), m = this.T; this.frames = [m];
    try { draw(); } finally { this.piles = real; this.frames = null; }
    const run = (it) => { let r = it.next(); while (!r.done) r = it.next(); return r.value; }, c = run(this._place(name, mine, m, {}, 0)); if (c) { run(this._sort(name, mine, [c])); this._shoes([c]); } return true;
  }
  _shoes(L) { const T = this.T; this.T = null; try { for (const c of L) for (const e of c.ends || []) this._shoe(e); } finally { this.T = T; } }
  // a module's places by what of it stands there: the parts that the same places have are one set, { P: name -> pile, at: [places of L], v: its vertices }, the largest first.
  // L: [{ m, st: null (all of it) | name -> a byte a part (0 stays) }]
  *_sets(mine, L) {
    const G = new Map(), real = this.piles, I = new M4(), size = (g) => { g.v = 0; for (const p of g.P.values()) g.v += p.nv; return g; };
    if (L.every((c) => !c.st)) return L.length ? [size({ P: mine, at: L })] : [];
    for (const [n, p] of mine) {
      const S = L.map((c) => (c.st ? c.st.get(n) : null));
      for (let k = 0; k < p.parts.length; k++) {
        let s = '', c = 0; for (const q of S) if (!q || !q[k]) { s += '1'; c++; } else s += '0'; if (!c) continue;
        let g = G.get(s); if (!g) G.set(s, g = { P: new Map(), at: L.filter((_, i) => s[i] === '1'), runs: new Map() }); let R = g.runs.get(n); if (!R) g.runs.set(n, R = []);
        const [a, b, i0, i1] = p.part(k), z = R[R.length - 1]; if (z && a <= z[1] && i0 === z[3]) { z[1] = Math.max(z[1], b); z[3] = i1; } else R.push([a, b, i0, i1]);     // (stretches side by side share their ring)
      }
      yield;
    }
    for (const g of G.values()) { this.piles = g.P; try { for (const [n, R] of g.runs) for (const r of R) this._lay(n, mine.get(n), I, ...r); } finally { this.piles = real; } size(g); yield; }
    return [...G.values()].filter((g) => g.v).sort((a, b) => b.v * b.at.length - a.v * a.at.length);
  }
  // those sets into the hall: copies at their places, or - where that saves less than a draw is worth - laid into the merged parts
  *_sort(key, mine, L) {
    let i = 0;
    for (const g of yield* this._sets(mine, L)) {
      const P = g.at.map((c) => c.m); if ((P.length - 1) * g.v <= SAVE) { for (const m of P) { for (const [n, p] of g.P) if (p.nv) this._lay(n, p, m); yield; } continue; }
      for (const [n, p] of g.P) if (p.nv) { p.places = P; p.seen = P.length > 3 ? [P[0], P[P.length >> 1], P[P.length - 1]] : P; this.piles.set(n + '@' + key + (i ? '~' + i : ''), p); } i++;
    }
  }
  // a module at a place where some of it stands in the way: its parts one by one. What is split along its length (an arch, a keel) may be cut: its loose
  // ends are mended (_mend), and what hung on a lost stretch goes with it. What stays is told ({ m, st: a byte a part, 0 stays, ends }): _cuts lays it
  *_place(key, mine, m, o, w0) {
    const st = new Map(), no = new Set(); let lost = 0, chain = false, w = w0;
    for (const [n, p] of mine) {
      const s = new Uint8Array(p.parts.length); st.set(n, s); if (p.chains) chain = true;
      for (let k = 0; k < p.parts.length; k++) {
        const g = p.parts[k][4] || 0; if (g && no.has(g)) { s[k] = 1; continue; }
        const [v0, v1, i0, i1] = p.part(k), u = m.cut && under(p, v0, v1, m.cut), q = u ? WHY.ROCK : this.mask.pile(p, m, 1, v0, v1) || this.mask.faces(p, m, i0, i1);
        if (q) { w = q; s[k] = u ? 3 : 1; lost++; this._no(key + '/' + n, q, m); if (g) no.add(g); }
      }
      yield;
    }
    if (no.size) for (const [n, p] of mine) { const s = st.get(n); for (let k = 0; k < s.length; k++) if (!s[k] && no.has(p.parts[k][4])) s[k] = 1; }
    const ends = lost && chain ? this._mend(mine, st, m) : []; yield;
    // (o.most: a piece that would lose more than this share of itself stays away as a whole)
    if (o.most !== undefined) { let a = 0, b = 0; for (const [n, p] of mine) { const s = st.get(n); b += p.nv; for (let k = 0; k < s.length; k++) if (!s[k]) { const [v0, v1] = p.part(k); a += v1 - v0; } } if (a < b * (1 - o.most)) { this._no(key, w || WHY.HEAD, m); return null; } }
    return { m, r: this.room, st, ends };
  }
  // the loose ends of what was cut: a run of stretches that hangs in the vault between two cuts, or is held by one wall, stays where a rod can hold each of its
  // ends from the rock over it; otherwise it goes. st: a byte a part: 0 stays, 1 refused, 2 lost with another, 3 under where its wall begins (a sleeve is there)
  _mend(mine, st, m) {
    const e = m.elements, at = (p) => [e[0] * p[0] + e[4] * p[1] + e[8] * p[2] + e[12], e[1] * p[0] + e[5] * p[1] + e[9] * p[2] + e[13], e[2] * p[0] + e[6] * p[1] + e[10] * p[2] + e[14]], out = [], C = [];
    for (const [n, p] of mine) for (const c of p.chains || []) {
      const s = st.get(n);
      for (let a = 0; a < c.n; a++) {
        if (s[c.k + a]) continue; let b = a; while (b + 1 < c.n && !s[c.k + b + 1]) b++;
        const lo = a === 0 || s[c.k + a - 1] === 3, hi = b === c.n - 1 || s[c.k + b + 1] === 3, E = [];
        if (!lo) E.push([c.R[a], -1]); if (!hi) E.push([c.R[b + 1], 1]);
        const H = E.map(([r, d]) => { const w = this._reach(c, d < 0 ? a : b + 1, d, at, m); if (w) return { n, rows: w, flip: c.flip !== (d < 0), y: 0 };
          const q = at(r.c), k = add(at(add(r.c, r.t, d)), q, -1), i = add(q, k, -0.08); return { q: r.q.map(at), c: q, t: k, flip: c.flip !== (d < 0), y: this._up(i), h: i }; });
        if (H.length && (H.some((h) => h.y === null) || (!lo && !hi && b === a))) for (let j = a; j <= b; j++) s[c.k + j] = 2; else out.push(...H);
        a = b;
      }
      for (let j = 0; j < c.n; j++) C.push([mid(c.R[j].c, c.R[j + 1].c), s[c.k + j]]);
      // (is the first stretch at either wall gone: then nothing need carry it. Told to who laid the place: .lost = [the low end's, the high end's])
      const f = m.from || m; if (!f.lost) { let a = 0, b = c.n - 1; while (a < c.n - 1 && s[c.k + a] === 3) a++; while (b > 0 && s[c.k + b] === 3) b--; f.lost = [s[c.k + a] > 0, s[c.k + b] > 0]; }
    }
    if (C.some((c) => c[1])) for (const [n, p] of mine) {
      const s = st.get(n), own = new Set(); for (const c of p.chains || []) for (let j = 0; j < c.n; j++) own.add(c.k + j);
      for (let k = 0; k < s.length; k++) {
        if (s[k] || own.has(k)) continue; const [v0, v1] = p.part(k), c = [0, 0, 0]; if (v1 <= v0) continue;
        for (let v = v0; v < v1; v++) for (let a = 0; a < 3; a++) c[a] += p.P[v * 3 + a] / (v1 - v0);
        let d = 1e9, z = 0; for (const [q, l] of C) { const r = (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2 + (q[2] - c[2]) ** 2; if (r < d) { d = r; z = l; } } if (z) s[k] = 2;
      }
    }
    return out;
  }
  // a cut arch's loose end at ring i of its chain c, a hoop of the goods' ways on the missing stretch (m.hoops: arches(), ribs()): its rings on to that hoop's side, or null
  _reach(c, i, d, at, m) {
    const L = (m.from || m).hoops; if (!L || !L.length) return null; const rows = [c.R[i].q.map(at)];
    // (its rings are flattened against the side of the hoop they come to: nothing of them reaches into the opening)
    const flat = (w, o) => { const X = (p) => (p[0] - w.c[0]) * w.u[0] + (p[2] - w.c[2]) * w.u[2], x = X(o), y = o[1] - w.c[1], a = Math.abs(x) - w.x, t = y - w.y1, b = w.y0 - y, e = 0.012;
      return (p) => { if (a >= t && a >= b) { const d = w.x + e - X(p) * Math.sign(x); if (d > 0) { p[0] += w.u[0] * d * Math.sign(x); p[2] += w.u[2] * d * Math.sign(x); } } else if (t >= b) p[1] = Math.max(p[1], w.c[1] + w.y1 + e); else p[1] = Math.min(p[1], w.c[1] + w.y0 - e); return p; }; };
    for (let k = i, g = 0; g < 3 && k + d >= 0 && k + d <= c.n; k += d, g++) {
      const A = c.R[k], B = c.R[k + d], l = Math.hypot(B.c[0] - A.c[0], B.c[1] - A.c[1], B.c[2] - A.c[2]);
      for (let v = 1; v <= 6; v++) {
        const t = v / 6, t2 = t * t, t3 = t2 * t, h0 = 2 * t3 - 3 * t2 + 1, h1 = (t3 - 2 * t2 + t) * l * d, h2 = 3 * t2 - 2 * t3, h3 = (t3 - t2) * l * d, o = [0, 1, 2].map((a) => h0 * A.c[a] + h1 * A.t[a] + h2 * B.c[a] + h3 * B.t[a]);
        const row = A.q.map((q, j) => at([0, 1, 2].map((a) => o[a] + (q[a] - A.c[a]) * (1 - t) + (B.q[j][a] - B.c[a]) * t))), p = at(o);
        for (const w of L) { const x = (p[0] - w.c[0]) * w.u[0] + (p[2] - w.c[2]) * w.u[2], y = p[1] - w.c[1]; if (Math.abs(x) < w.x + 0.14 && y > w.y0 - 0.14 && y < w.y1 + 0.14) { rows.push(row); if (rows.length < 2) return null; const f = flat(w, p); return rows.map((r) => r.map((q) => f([q[0], q[1], q[2]]))); } }
        if (row.some((q) => { const w = this.mask.hit(q[0], q[1], q[2]); return w && w !== WHY.ROCK && w !== WHY.WAY; })) return null; if (v % 2 === 0) rows.push(row);
      }
    }
    return null;
  }
  // the rock straight over a place of the hive, where a rod up to it crosses nothing: its height, or null
  _up(p) {
    const c = this.cells; let y = null; for (let i = 0; i < 9 && y === null; i++) if (c.solidAt(p[0], Math.floor(p[1]) + i + 0.5, p[2])) y = Math.floor(p[1]) + i;
    if (y === null) return null; for (let v = p[1] + 0.1; v < y; v += 0.25) if (this.mask.hit(p[0], v, p[2])) return null; return y;
  }
  // an iron shoe on a cut member's end, and the rod that holds it
  _shoe(e) {
    if (e.rows) { this.skin(e.n, e.rows.length, e.rows[0].length, (i, j) => e.rows[i][j], { closed: true, flip: e.flip, force: true }); return; }
    const n = e.q.length, row = (d, k) => e.q.map((q) => [e.c[0] + (q[0] - e.c[0]) * k + e.t[0] * d, e.c[1] + (q[1] - e.c[1]) * k + e.t[1] * d, e.c[2] + (q[2] - e.c[2]) * k + e.t[2] * d]);
    const rows = (k) => [row(-0.22, 0.99), row(-0.2, k), row(-0.01, k), row(0, 0.02)];
    let R = rows(1.13); if (R.some((r) => r.some((q) => this.mask.hit(q[0], q[1], q[2])))) R = rows(1.01);
    this.skin('metal', 4, n, (i, j) => R[i][j], { closed: true, flip: e.flip, force: true });
    const [x, , z] = e.h, y0 = e.h[1], y1 = e.y + 0.02; if (y1 - y0 < 0.25) return;
    const ym = y0 + Math.min(0.6, (y1 - y0) * 0.5), Y = y1 - y0 > 0.7 ? [y0, ym - 0.12, ym - 0.1, ym + 0.1, ym + 0.12, y1 - 0.09, y1] : [y0, y1 - 0.09, y1]; this.loft('metal', rail(Y.map((y) => [x, y, z]), [1, 0, 0]), ringSec(5), (t, i) => (Y.length > 3 ? [0.034, 0.034, 0.06, 0.06, 0.034, 0.034, 0.14] : [0.034, 0.034, 0.14])[i], { force: true });
  }
  // do most of these points lie in something solid
  held(pts, m = null) {
    let n = 0; const e = m ? m.elements : null;
    for (const [x, y, z] of pts) if (e ? this.cells.solidAt(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]) : this.cells.solidAt(x, y, z)) n++;
    return n >= pts.length * 0.6;
  }
  // a stretch of a pile laid under a matrix (a turn and a shift) into its material's merged pile
  _lay(name, p, m, v0 = 0, v1 = p.nv, i0 = 0, i1 = p.ni) {
    const d = this.pile(name), e = m.elements; d.need(v1 - v0, i1 - i0); d.mark();
    const off = d.nv - v0;
    for (let v = v0; v < v1; v++) {
      const x = p.P[v * 3], y = p.P[v * 3 + 1], z = p.P[v * 3 + 2], a = p.N[v * 4] / 127, b = p.N[v * 4 + 1] / 127, c = p.N[v * 4 + 2] / 127, i = d.nv++;
      const X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
      let nx = e[0] * a + e[4] * b + e[8] * c, ny = e[1] * a + e[5] * b + e[9] * c, nz = e[2] * a + e[6] * b + e[10] * c; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      d.P[i * 3] = X; d.P[i * 3 + 1] = Y; d.P[i * 3 + 2] = Z;
      d.N[i * 4] = Math.round(nx * 127); d.N[i * 4 + 1] = Math.round(ny * 127); d.N[i * 4 + 2] = Math.round(nz * 127);
      d.U[i * 2] = p.U[v * 2]; d.U[i * 2 + 1] = p.U[v * 2 + 1]; d.O[i] = p.O[v];
      d.A[i * 4] = 0; d.A[i * 4 + 1] = p.A[v * 4 + 1]; d.A[i * 4 + 2] = p.A[v * 4 + 2]; d.A[i * 4 + 3] = p.A[v * 4 + 3];
      for (let k = 0; k < 4; k++) d.G[i * 4 + k] = p.G[v * 4 + k];
      if (d.ex) for (let k = 0; k < 4; k++) d.X[i * 4 + k] = p.X[v * 4 + k];
    }
    for (let k = i0; k < i1; k++) d.I[d.ni++] = p.I[k] + off;
  }
  // a piece the mask refused: counted, by why
  _no(name, w, m = null) { const M = this.meter; M.dropped++; M.why[w] = (M.why[w] || 0) + 1; if (this.log) this.log.push(name + ':' + w + (m ? '@' + [12, 13, 14].map((i) => m.elements[i].toFixed(1)).join(',') : '')); return false; }
  // ---- the meshes, a few a step. mk(name, geometry, places | null, count) makes the mesh in the hub's materials ('lit': of every matter, each vertex
  // naming its own)
  *finish(mk) { yield* this.join(); yield* this.light(); yield* this.emit(mk); }
  // first the small modules and kits join the merged parts - a draw saved for each - as long as the hall stays within its vertices (vmax Infinity: every
  // one of them); then all the lit matters of the same places become one pile
  *join() {
    const it = new Map(), all = this.vmax === Infinity, base = new Set(); let used = 0;
    for (const [n, p] of this.piles) {
      used += p.nv; const [name, key] = n.split('@'), b = litOf(name) ? 'lit' : name;
      if (!p.places) { if (p.nv) base.add(b); continue; }
      const k = b + '@' + key; let q = it.get(k); if (!q) it.set(k, q = { b, L: [], own: 0, n: p.places.length }); q.L.push([n, name, p]); q.own += p.nv;
    }
    for (const [key, k] of this.kits) if (k.geo && k.M.length) { const v = k.geo.attributes.position.count; used += v; it.set('kit ' + key, { b: litOf(k.name) ? 'lit' : k.name, k, key, own: v, n: k.M.length / 16 }); }
    const L = [...it.values()]; for (const q of L) q.more = q.own * (q.n - 1);
    L.sort((x, y) => x.more - y.more);
    for (const q of L) {
      if (!all && (used + q.more > this.vmax || q.more > this.price)) break;
      if (!all && !base.has(q.b) && !L.some((o) => o !== q && o.b === q.b && used + q.more + o.more <= this.vmax)) continue;
      used += q.more; base.add(q.b);
      if (!q.k) { for (const [n, name, p] of q.L) { this.piles.delete(n); for (const m of p.places) { this._lay(name, p, m); yield; } } continue; }
      const M = new M4(), k = q.k;
      for (let i = 0; i < q.n; i++) { M.fromArray(k.M, i * 16); this.add(k.name, k.geo, M, { laid: true, force: true, gi: k.A[i * 4 + 3], col: [k.C[i * 3], k.C[i * 3 + 1], k.C[i * 3 + 2]] }); if (i % 6 === 5) yield; }
      k.geo.dispose(); this.kits.delete(q.key); yield;
    }
    const G = new Map();
    for (const [n, p] of [...this.piles]) {
      const [name, key] = n.split('@'); if (!litOf(name) || name === 'lit') continue;
      this.piles.delete(n); if (!p.nv) continue;
      const k = key === undefined ? 'lit' : 'lit@' + key, q = G.get(k); if (q) q.append(p); else G.set(k, p);
      yield;
    }
    for (const [k, p] of G) this.piles.set(k, p);
  }
  // then every vertex takes its light
  *light() { for (const [n, p] of this.piles) if (p.nv && litOf(n.split('@')[0])) yield* this._bake(p); }
  *emit(mk) {
    for (const [n, p] of this.piles) {
      if (!p.nv) continue;
      const name = n.split('@')[0], g = p.geometry(!BATCHED(name)), c = p.places ? p.places.length : 1;
      this.meter.verts += p.nv; this.meter.tris += p.ni / 3 * c;
      const mesh = mk(name, g, p.places || null, c, n.split('@')[1]);
      if (mesh) { this.meshes.push(mesh); this.meter.draws++; if (p.rooms) mesh.userData.rooms = p.rooms; if (c > 1 && !p.glow) { g.computeBoundingSphere(); if (g.boundingSphere.radius < FINE) mesh.userData.fine = true; } }
      yield;
    }
    for (const [key, k] of this.kits) {
      const c = k.M.length / 16, row = ROW.get(k.name) || 0;
      if (!c || !k.geo) { if (k.geo) k.geo.dispose(); continue; }
      const s = k.geo, g = new THREE.BufferGeometry(), A = new Float32Array(k.A);
      if (row) for (let i = 0; i < c; i++) { A[i * 4 + 1] *= 255; A[i * 4 + 2] = row; A[i * 4 + 3] *= 255; }
      for (const a of ['position', 'normal', 'uv']) g.setAttribute(a, s.attributes[a]);
      if (s.index) g.setIndex(s.index);
      g.setAttribute('iA', new THREE.InstancedBufferAttribute(A, 4));
      g.setAttribute('iC', new THREE.InstancedBufferAttribute(new Float32Array(k.C), 3));
      this.meter.verts += s.attributes.position.count; this.meter.inst += c; this.meter.tris += (s.index ? s.index.count : s.attributes.position.count) / 3 * c;
      const mesh = mk(row ? 'lit' : k.name, g, new Float32Array(k.M), c, key);
      if (mesh) { this.meshes.push(mesh); this.meter.draws++; if (!k.far && c > 1 && s.boundingSphere.radius < FINE) mesh.userData.fine = true; }
      yield;
    }
    this.piles.clear(); this.kits.clear(); this.lamps.length = 0;
  }
}
// the ways of a deck, each room dressed by a builder of its own (Bs, joined and lit) with the pieces they share (lib): one pile of everything, room after room, and
// the pieces used most often as copies, as long as it stays within vmax vertices. A pile's .rooms: [room, first, end, ...] - its indices, or its copies
export function* gather(Bs, lib, vmax) {
  const L = [], out = Bs[0]; let used = 0;
  for (const B of Bs) for (const p of B.piles.values()) used += p.nv;
  for (const E of lib.values()) for (const g of yield* out._sets(E.mine, E.at)) {
    const G = new Map(); for (const [n, p] of g.P) { if (!p.nv) continue; const b = litOf(n) ? 'lit' : n, q = G.get(b); if (q) q.append(p); else G.set(b, p); }
    L.push({ key: E.key, G, at: g.at, more: g.v * (g.at.length - 1), in: false }); used += g.v;
  }
  L.sort((a, b) => a.more - b.more); for (const E of L) if ((E.in = used + E.more <= vmax || E.more <= SAVE)) used += E.more;
  const all = new Map(), rooms = Bs.map((B) => B.piles); out.piles = all; yield;
  for (let i = 0; i < Bs.length; i++) {
    const r = Bs[i].room, was = new Map(); for (const [n, p] of all) was.set(n, p.ni);
    for (const [n, p] of rooms[i]) if (p.nv) { const q = all.get(n); if (q) q.append(p); else { all.set(n, p); was.set(n, 0); p.rooms = []; } }
    yield;
    for (const E of L) if (E.in) for (const c of E.at) if (c.r === r) for (const [n, p] of E.G) { const q = out.pile(n); if (!q.rooms) { q.rooms = []; was.set(n, 0); } out._lay(n, p, c.m); yield; }
    for (const [n, p] of all) if (p.ni > was.get(n)) p.rooms.push(r, was.get(n), p.ni);
  }
  let i = 0;
  for (const E of L) if (!E.in) {
    const R = []; E.at.forEach(({ r }, k) => { if (R.length && R[R.length - 3] === r) R[R.length - 1] = k + 1; else R.push(r, k, k + 1); });
    for (const [n, p] of E.G) { p.places = E.at.map((q) => q.m); p.rooms = R; all.set(n + '@' + E.key + i, p); } i++;
  }
  return out;
}
// a kit part's own geometry drawn with the builder's words (one material): fn(b, name)
export function sketch(fn, q = 1) {
  const b = new Builder(null, null, null, { q });
  fn(b, 'bone');
  const p = b.piles.get('bone');
  return p ? p.geometry(true) : new THREE.BufferGeometry();
}
export { seeded, hashKey };

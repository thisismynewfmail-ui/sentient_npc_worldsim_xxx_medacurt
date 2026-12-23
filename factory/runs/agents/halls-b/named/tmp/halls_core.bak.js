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
    this.dev = [];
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
  h.round = rec.kind !== 'corridor' && Math.abs(W - D) <= 2 && W > 7 && (corner >= 3 || (corner >= 2 && fill < W * D * 0.9));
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
      const a = (st + (i + j) / 2) / n * TAU, w = (j - i) / n * TAU * h.r, O = [Math.cos(a), 0, Math.sin(a)];
      const d = mk('o', -w / 2, w / 2, y, [h.c[0] + O[0] * h.r, y0, h.c[1] + O[2] * h.r], O); d.a = a; d.half = (j - i) / n * TAU / 2; h.doors.push(d);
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
export const WHY = Object.freeze({ HEAD: 1, DEVICE: 2, DOOR: 3, RUN: 4, PLAQUE: 5, TANK: 6, BUD: 7, VEIN: 8, RAIL: 9, ROCK: 10, STAND: 11 });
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
      for (let j = 0; j < HEAD; j++) { const i = c.idx(x, y + j, z); if (i >= 0 && OPEN[c.C[i]]) F[i] |= 1; }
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
  // a pipe run's stretch from a to b, r round it (true: it touches this hall)
  rod(a, b, r, why) {
    if (!a.every(fin) || !b.every(fin)) return false;
    const lo = [0, 1, 2].map((i) => Math.min(a[i], b[i]) - r), hi = [0, 1, 2].map((i) => Math.max(a[i], b[i]) + r), c = this.c;
    if (hi[0] < c.x0 || hi[1] < c.y0 || hi[2] < c.z0 || lo[0] > c.x0 + c.nx || lo[1] > c.y0 + c.ny || lo[2] > c.z0 + c.nz) return false;
    this._reg(lo[0], lo[1], lo[2], hi[0], hi[1], hi[2], { a, d: [b[0] - a[0], b[1] - a[1], b[2] - a[2]], r2: r * r, why });
    return true;
  }
  // 0: free; else why not (WHY)
  hit(x, y, z) {
    const c = this.c, X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), i = c.idx(X, Y, Z);
    if (i < 0) return 0;
    const f = this.F[i];
    if (f & 1) {
      // the skin of a wall's face: within SKIN of a solid neighbour on this cell's own side
      const fx = x - X, fz = z - Z;
      if (!((fx <= SKIN && c.solid(X - 1, Y, Z)) || (fx >= 1 - SKIN && c.solid(X + 1, Y, Z)) || (fz <= SKIN && c.solid(X, Y, Z - 1)) || (fz >= 1 - SKIN && c.solid(X, Y, Z + 1)))) return WHY.HEAD;
    }
    if (f & 2) for (const s of this.S.get(i)) {
      if (s.b) { const b = s.b; if (x > b[0] && x < b[3] && y > b[1] && y < b[4] && z > b[2] && z < b[5]) return s.why; }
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
      const x = P[i], y = P[i + 1], z = P[i + 2], h = this.hit(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]);
      if (h) return h;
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

// ------------------------------------------------------------------------------------------------- piles of vertices
// one merged mesh growing: positions, normals (bytes), uv (metres), the light column iA and the glow colour iC (bytes), and,
// for the glows, fluids and veins, the generators' aT aW aK aR
export class Pile {
  constructor(n = 512, ex = false) {
    this.nv = 0; this.ni = 0; this.ex = ex; this.places = null;
    this.parts = [];                                  // its parts: [first vertex, end, first index, end] (-1: up to where the next begins)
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
  mark() { this.parts.push([this.nv, -1, this.ni, -1]); }
  // the k-th part's extent: [v0, v1, i0, i1]
  part(k) { const q = this.parts[k], n = this.parts[k + 1]; return [q[0], q[1] >= 0 ? q[1] : n ? n[0] : this.nv, q[2], q[3] >= 0 ? q[3] : n ? n[2] : this.ni]; }
  geometry(plain = false) {
    const g = new THREE.BufferGeometry(), n = this.nv;
    g.setAttribute('position', new THREE.BufferAttribute(this.P.slice(0, n * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(this.N.slice(0, n * 4), 4, true));
    g.setAttribute('uv', new THREE.BufferAttribute(this.U.slice(0, n * 2), 2));
    if (!plain) { g.setAttribute('iA', new THREE.BufferAttribute(this.A.slice(0, n * 4), 4, true)); g.setAttribute('iC', new THREE.BufferAttribute(this.G.slice(0, n * 4), 4, true)); }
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
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// n + 1 points along a polyline of control points, smoothed (centripetal Catmull-Rom by hand would do no better at these spans)
export function curve(ctl, n) {
  const c = new THREE.CatmullRomCurve3(ctl.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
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
const LITS = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'resin', 'cart']), GLOWS = new Set(['glow', 'glowSoft', 'haze', 'corona']);
const BATCHED = (name) => LITS.has(name) || GLOWS.has(name);                       // (drawn by the batch program: iA and iC; the others bring aT aW aK aR)
const litOf = (name) => LITS.has(name.split(':')[0]);
const M4 = THREE.Matrix4;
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
export class Builder {
  // hall: shapeHall's; cells, mask; o: { q (1 | 0.45), glow [r, g, b] (the hall's seam and rim colour), amb (the light nothing takes away) }
  constructor(hall, cells, mask, o = {}) {
    this.h = hall; this.cells = cells; this.mask = mask;
    this.q = o.q === undefined ? 1 : o.q; this.low = this.q < 0.7;
    this.glow = o.glow || [0.3, 1, 0.55]; this.gi = 0; this.amb = o.amb === undefined ? 0.05 : o.amb; this.kv = o.kv === undefined ? 1 : o.kv;
    this.lamps = []; this.piles = new Map(); this.kits = new Map(); this.meshes = [];
    this.vmax = o.vmax || 9000;                       // (stored vertices up to which small parts are merged, a draw saved for each)
    this.meter = { draws: 0, tris: 0, verts: 0, inst: 0, dropped: 0, ms: 0, why: {} };
    this.frames = null;                               // (a module's own places: the light is taken as their mean)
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
    if (!p) this.piles.set(name, p = new Pile(1024, !BATCHED(name.split(':')[0])));
    return p;
  }
  // one vertex into a pile
  _v(p, x, y, z, nx, ny, nz, u, v, ao, gi, col) {
    const i = p.nv++, i3 = i * 3, i4 = i * 4, i2 = i * 2;
    p.P[i3] = x; p.P[i3 + 1] = y; p.P[i3 + 2] = z;
    p.N[i4] = Math.round(nx * 127); p.N[i4 + 1] = Math.round(ny * 127); p.N[i4 + 2] = Math.round(nz * 127);
    p.U[i2] = u; p.U[i2 + 1] = v;
    p.A[i4] = 0; p.A[i4 + 1] = Math.round(clamp(ao) * 255); p.A[i4 + 2] = 255; p.A[i4 + 3] = Math.round(clamp(gi) * 255);
    p.G[i4] = Math.round(clamp(col[0]) * 255); p.G[i4 + 1] = Math.round(clamp(col[1]) * 255); p.G[i4 + 2] = Math.round(clamp(col[2]) * 255); p.G[i4 + 3] = 255;
    return i;
  }
  // a finished geometry (biomech's) put down under a matrix. o: ao (a number or (x, y, z of its own frame) => 0..1), gi, col, free (dispose
  // it after), force (put it though the mask says no). false: the mask refused it
  add(name, geo, m = null, o = {}) {
    if (!geo) return false;
    if (this._x && !o.laid) m = m ? new M4().multiplyMatrices(this._x, m) : this._x;
    if (!o.force && !this.frames && !this.raw) { const w = this.mask.test(geo, m, o.step || 1); if (w) { if (o.free) geo.dispose(); return this._no(name, w); } }
    const p = this.pile(name), fl = name === 'glow'; p.mark();
    const a = geo.attributes, P = a.position.array, N = a.normal.array, U = a.uv.array, nv = a.position.count, I = geo.index ? geo.index.array : null, ni = I ? I.length : nv;
    p.need(nv, ni);
    const e = (m || _m.identity()).elements, base = p.nv, gi = o.gi === undefined ? this.gi : o.gi, col = o.col || this.glow, lit = litOf(name);
    const sx = 1 / (Math.hypot(e[0], e[1], e[2]) || 1), sy = 1 / (Math.hypot(e[4], e[5], e[6]) || 1), sz = 1 / (Math.hypot(e[8], e[9], e[10]) || 1);
    const ks = o.uv || 1;
    for (let i = 0; i < nv; i++) {
      const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], a0 = N[i * 3] * sx * sx, a1 = N[i * 3 + 1] * sy * sy, a2 = N[i * 3 + 2] * sz * sz;
      let nx = e[0] * a0 + e[4] * a1 + e[8] * a2, ny = e[1] * a0 + e[5] * a1 + e[9] * a2, nz = e[2] * a0 + e[6] * a1 + e[10] * a2;
      const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      const X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
      const ao = typeof o.ao === 'function' ? o.ao(x, y, z) : o.ao === undefined ? 1 : o.ao;
      this._v(p, X, Y, Z, nx, ny, nz, fl ? 0.5 : U[i * 2] * ks, fl ? 0.5 : U[i * 2 + 1] * ks, lit ? (o.lit === undefined ? this.shade(X, Y, Z, nx, ny, nz, ao) : o.lit) : 0, typeof gi === 'function' ? gi(x, y, z) : gi, col);
      p.O[p.nv - 1] = Math.round(clamp(ao) * 255);
      if (p.ex) { const j = (p.nv - 1) * 4; p.X[j] = a.aT ? a.aT.array[i] : 0; p.X[j + 1] = a.aW ? a.aW.array[i] : 0; p.X[j + 2] = a.aK ? a.aK.array[i] : 0; p.X[j + 3] = a.aR ? a.aR.array[i] : 0; }
    }
    for (let i = 0; i < ni; i++) p.I[p.ni++] = base + (I ? I[i] : i);
    if (o.free) geo.dispose();
    return true;
  }
  // a skin through rows of points: get(i, j) -> [x, y, z, ao?] for i < ni (along), j < nj (across); normals from the grid itself. o: closed
  // (the last column joins the first), flip, gi (a number or (i, j) => ), col, hard (j => true: a crease at that column), us, vs (uv scales), ao
  skin(name, ni, nj, get, o = {}) {
    const p = this.pile(name), fl = name === 'glow', Q = [], cl = !!o.closed, cols = [];
    const X = this._x;
    for (let i = 0; i < ni; i++) { const row = []; for (let j = 0; j < nj; j++) { const q = get(i, j); if (X) { const e = X.elements, x = q[0], y = q[1], z = q[2]; row.push([e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14], q[3]]); } else row.push(q); } Q.push(row); }
    // columns to write: a crease writes its column twice (each with its own side's normal)
    for (let j = 0; j < nj; j++) { if (o.hard && o.hard(j) && (cl || (j > 0 && j < nj - 1))) { cols.push([j, -1], [j, 1]); } else cols.push([j, 0]); }
    if (cl) cols.push([0, o.hard && o.hard(0) ? -1 : 0, 1]);
    if (cl && o.hard && o.hard(0)) cols.shift();      // (column 0's first copy is the closing one)
    const nc = cols.length;
    if (!o.force && !this.frames && !this.raw) for (let i = 0; i < ni; i++) for (let j = 0; j < nj; j++) { const w = this.mask.hit(Q[i][j][0], Q[i][j][1], Q[i][j][2]); if (w) return this._no(name, w); }
    p.need(ni * nc, (ni - 1) * (nc - 1) * 6); p.mark();
    const base = p.nv, col = o.col || this.glow, sg = o.flip ? -1 : 1, lit = litOf(name), us = o.us || 1, vs = o.vs || 1;
    const at = (i, j) => Q[i][cl ? (j + nj) % nj : clamp(j, 0, nj - 1)];
    const V = new Array(nj + 1).fill(0);
    for (let i = 0; i < ni; i++) {
      let u = 0, last = null;
      for (let c = 0; c < nc; c++) {
        const [j, side, end] = cols[c], q = Q[i][j];
        const a = side > 0 ? q : at(i, j - 1), b = side < 0 ? q : at(i, j + 1), d = Q[Math.max(0, i - 1)][j], f = Q[Math.min(ni - 1, i + 1)][j];
        const ax = b[0] - a[0], ay = b[1] - a[1], az = b[2] - a[2], bx = f[0] - d[0], by = f[1] - d[1], bz = f[2] - d[2];
        let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; const l = Math.hypot(nx, ny, nz);
        if (l > 1e-9) { nx *= sg / l; ny *= sg / l; nz *= sg / l; } else { nx = 0; ny = sg; nz = 0; }
        if (last) u += Math.hypot(q[0] - last[0], q[1] - last[1], q[2] - last[2]);
        last = q;
        const k = end ? nj : j;
        if (i && !(side > 0)) V[k] += Math.hypot(q[0] - Q[i - 1][j][0], q[1] - Q[i - 1][j][1], q[2] - Q[i - 1][j][2]);
        const gi = typeof o.gi === 'function' ? o.gi(i, j) : o.gi === undefined ? this.gi : o.gi, ao = (q[3] === undefined ? 1 : q[3]) * (typeof o.ao === 'function' ? o.ao(i, j) : o.ao === undefined ? 1 : o.ao);
        this._v(p, q[0], q[1], q[2], nx, ny, nz, fl ? 0.5 : u * us, fl ? 0.5 : V[k] * vs, lit ? this.shade(q[0], q[1], q[2], nx, ny, nz, ao) : 0, gi, typeof col === 'function' ? col(i, j) : col);
        p.O[p.nv - 1] = Math.round(clamp(ao) * 255);
        if (p.ex) { const x = (p.nv - 1) * 4; p.X[x] = o.t ? o.t(i, j) : V[k]; p.X[x + 1] = 1; p.X[x + 2] = o.k || 0; p.X[x + 3] = o.r ? o.r(i, j) : Math.cos(j / nj * TAU); }
      }
    }
    // (o.split: so many parts along it, each of which stands or falls alone where the piece is laid)
    const sp = o.split > 1 ? Math.min(o.split, ni - 1) : 1; let was = p.ni, r0 = 0, part = 0;
    if (sp > 1) p.parts.pop();
    for (let i = 0; i + 1 < ni; i++) {
      for (let c = 0; c + 1 < nc; c++) {
        if (cols[c][0] === cols[c + 1][0] && !cols[c + 1][2]) continue;     // (the two copies of a crease)
        const a = base + i * nc + c, b = a + 1, d = a + nc, e = d + 1;
        if (o.flip) { p.I[p.ni] = a; p.I[p.ni + 1] = d; p.I[p.ni + 2] = b; p.I[p.ni + 3] = d; p.I[p.ni + 4] = e; p.I[p.ni + 5] = b; } else { p.I[p.ni] = a; p.I[p.ni + 1] = b; p.I[p.ni + 2] = d; p.I[p.ni + 3] = d; p.I[p.ni + 4] = b; p.I[p.ni + 5] = e; }
        p.ni += 6;
      }
      if (sp > 1 && Math.floor((i + 1) * sp / (ni - 1)) > part) { part = Math.floor((i + 1) * sp / (ni - 1)); p.parts.push([base + r0 * nc, base + (i + 2) * nc, was, p.ni]); r0 = i + 1; was = p.ni; }
    }
    return true;
  }
  // a section carried along a rail (rail()): sec: [[n, b, ao?], ...] in units of r, or (i, t) => such a list; r: a number, [rn, rb] or (t, i) => either. o:
  // as skin's (closed unless o.open), cap (0 none, 1 the start, 2 the end, 3 both)
  loft(name, F, sec, r = 1, o = {}) {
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
      const p = this.pile(name), fl = name === 'glow', lit = litOf(name), col = typeof o.col === 'function' ? o.col(0, 0) : o.col || this.glow, gi = typeof o.gi === 'function' ? o.gi(0, 0) : o.gi === undefined ? this.gi : o.gi;
      for (const [bit, i, sg] of [[1, 0, -1], [2, n - 1, 1]]) {
        if (!(o.cap & bit)) continue;
        const X = this._x, e = X ? X.elements : null, t = F.T[i], T = e ? [e[0] * t[0] + e[4] * t[1] + e[8] * t[2], e[1] * t[0] + e[5] * t[1] + e[9] * t[2], e[2] * t[0] + e[6] * t[1] + e[10] * t[2]] : t;
        const R = X ? rows[i].map((q) => this.pt(q)) : rows[i], c = [0, 0, 0];
        for (const q of R) for (let k = 0; k < 3; k++) c[k] += q[k] / nj;
        p.need(nj + 1, nj * 3);
        const nx = T[0] * sg, ny = T[1] * sg, nz = T[2] * sg, b0 = this._v(p, c[0], c[1], c[2], nx, ny, nz, fl ? 0.5 : 0, fl ? 0.5 : 0, lit ? this.shade(c[0], c[1], c[2], nx, ny, nz, 0.9) : 0, gi, col);
        p.O.fill(230, b0, b0 + nj + 1);
        for (let j = 0; j < nj; j++) this._v(p, R[j][0], R[j][1], R[j][2], nx, ny, nz, fl ? 0.5 : R[j][0] - c[0] + R[j][2] - c[2], fl ? 0.5 : R[j][1] - c[1], lit ? this.shade(R[j][0], R[j][1], R[j][2], nx, ny, nz, 0.9) : 0, gi, col);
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
  kit(key, name, fn) { if (!this.kits.has(key)) this.kits.set(key, { name, fn, geo: null, M: [], A: [], C: [] }); return key; }
  put(key, m, o = {}) {
    const k = this.kits.get(key);
    if (!k) return false;
    if (!k.geo) { k.geo = k.fn(); k.geo.computeBoundingSphere(); }
    if (this.frames || this.raw) return this.add(k.name, k.geo, m, { gi: o.gi, col: o.col, ao: o.ao });       // (inside a module: part of it)
    if (this._x) { m = new M4().multiplyMatrices(this._x, m); if (o.n) { const e = this._x.elements, v = o.n; o = Object.assign({}, o, { n: [e[0] * v[0] + e[4] * v[1] + e[8] * v[2], e[1] * v[0] + e[5] * v[1] + e[9] * v[2], e[2] * v[0] + e[6] * v[1] + e[10] * v[2]] }); } }
    if (!o.force) { const w = this.mask.test(k.geo, m, o.step || 1); if (w) return this._no(key, w, m); }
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
  // last. fn(B) draws it. Where some of it would stand in the way, that place gets the parts of it that do not, merged (o.whole: none of it).
  // o.hold: points of it that must lie in the rock or the shell (a wall dug away takes its dressing with it). The places kept whole are returned
  *module(key, places, fn, o = {}) {
    if (!places.length) return [];
    if (this.T) places = places.map((m) => new M4().multiplyMatrices(this.T, m));
    this.frames = places.length > 3 ? [places[0], places[places.length >> 1], places[places.length - 1]] : places;
    const real = this.piles, mine = this.piles = new Map(), keep = [];
    try { yield* fn(this); } finally { this.piles = real; this.frames = null; }
    for (const m of places) {
      if (o.hold && !this.held(o.hold, m)) { this._no(key, WHY.ROCK, m); continue; }
      let w = 0;
      if (!o.force) for (const p of mine.values()) if ((w = this.mask.pile(p, m, o.step || 1))) break;
      if (!w) { keep.push(m); yield; continue; }
      if (o.whole) { this._no(key, w, m); yield; continue; }
      yield;
      for (const [n, p] of mine) {
        for (let k = 0; k < p.parts.length; k++) {
          const [v0, v1, i0, i1] = p.part(k);
          if ((w = this.mask.pile(p, m, 1, v0, v1))) this._no(key + '/' + n, w, m); else this._lay(n, p, m, v0, v1, i0, i1);
        }
        yield;
      }
    }
    if (keep.length) for (const [n, p] of mine) if (p.nv) { p.places = keep; real.set(n + '@' + key, p); }
    return keep;
  }
  // do most of these points lie in something solid
  held(pts, m = null) {
    let n = 0; const e = m ? m.elements : null;
    for (const [x, y, z] of pts) if (e ? this.cells.solidAt(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]) : this.cells.solidAt(x, y, z)) n++;
    return n >= pts.length * 0.6;
  }
  // a stretch of a pile laid under a matrix (a turn and a shift) into its material's merged pile, in the light of its new place
  _lay(name, p, m, v0 = 0, v1 = p.nv, i0 = 0, i1 = p.ni) {
    const d = this.pile(name), e = m.elements, lit = litOf(name); d.need(v1 - v0, i1 - i0); d.mark();
    const off = d.nv - v0;
    for (let v = v0; v < v1; v++) {
      const x = p.P[v * 3], y = p.P[v * 3 + 1], z = p.P[v * 3 + 2], a = p.N[v * 4] / 127, b = p.N[v * 4 + 1] / 127, c = p.N[v * 4 + 2] / 127, i = d.nv++;
      const X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
      let nx = e[0] * a + e[4] * b + e[8] * c, ny = e[1] * a + e[5] * b + e[9] * c, nz = e[2] * a + e[6] * b + e[10] * c; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      d.P[i * 3] = X; d.P[i * 3 + 1] = Y; d.P[i * 3 + 2] = Z;
      d.N[i * 4] = Math.round(nx * 127); d.N[i * 4 + 1] = Math.round(ny * 127); d.N[i * 4 + 2] = Math.round(nz * 127);
      d.U[i * 2] = p.U[v * 2]; d.U[i * 2 + 1] = p.U[v * 2 + 1]; d.O[i] = p.O[v];
      d.A[i * 4] = 0; d.A[i * 4 + 1] = lit ? Math.round(clamp(this.shade(X, Y, Z, nx, ny, nz, p.O[v] / 255)) * 255) : 0; d.A[i * 4 + 2] = 255; d.A[i * 4 + 3] = p.A[v * 4 + 3];
      for (let k = 0; k < 4; k++) d.G[i * 4 + k] = p.G[v * 4 + k];
      if (d.ex) for (let k = 0; k < 4; k++) d.X[i * 4 + k] = p.X[v * 4 + k];
    }
    for (let k = i0; k < i1; k++) d.I[d.ni++] = p.I[k] + off;
  }
  // a piece the mask refused: counted, by why
  _no(name, w, m = null) { const M = this.meter; M.dropped++; M.why[w] = (M.why[w] || 0) + 1; if (this.log) this.log.push(name + ':' + w + (m ? '@' + [12, 13, 14].map((i) => m.elements[i].toFixed(1)).join(',') : '')); return false; }
  // ---- the meshes, a few a step. mk(name, geometry, places | null, count) makes the mesh in the hub's materials. First the small modules
  // and kits join the merged piles of their materials - a draw saved for each - as long as the hall stays within its vertices
  *finish(mk) {
    const it = []; let used = 0;
    for (const [n, p] of this.piles) { used += p.nv; if (p.places) it.push({ n, name: n.split('@')[0], p, own: p.nv, all: p.nv * p.places.length }); }
    for (const [key, k] of this.kits) if (k.geo && k.M.length) { const v = k.geo.attributes.position.count; used += v; it.push({ n: key, name: k.name, k, own: v, all: v * k.M.length / 16 }); }
    it.sort((a, b) => a.all - b.all);
    for (const q of it) {
      if (used + q.all - q.own > this.vmax) break;
      if (!this.piles.has(q.name) && !it.some((o) => o !== q && o.name === q.name && used + q.all - q.own + o.all - o.own <= this.vmax)) continue;
      used += q.all - q.own;
      if (q.p) { this.piles.delete(q.n); for (const m of q.p.places) { this._lay(q.name, q.p, m); yield; } } else {
        const M = new M4(), k = q.k;
        for (let i = 0; i < k.M.length / 16; i++) { M.fromArray(k.M, i * 16); this.add(k.name, k.geo, M, { laid: true, force: true, gi: k.A[i * 4 + 3], col: [k.C[i * 3], k.C[i * 3 + 1], k.C[i * 3 + 2]] }); if (i % 6 === 5) yield; }
        k.geo.dispose(); this.kits.delete(q.n); yield;
      }
    }
    for (const [n, p] of this.piles) {
      if (!p.nv) continue;
      const name = n.split('@')[0], g = p.geometry(!BATCHED(name)), c = p.places ? p.places.length : 1;
      this.meter.verts += p.nv; this.meter.tris += p.ni / 3 * c;
      const mesh = mk(name, g, p.places || null, c, n.split('@')[1]);
      if (mesh) { this.meshes.push(mesh); this.meter.draws++; }
      yield;
    }
    for (const [key, k] of this.kits) {
      const c = k.M.length / 16;
      if (!c || !k.geo) { if (k.geo) k.geo.dispose(); continue; }
      const s = k.geo, g = new THREE.BufferGeometry();
      for (const a of ['position', 'normal', 'uv']) g.setAttribute(a, s.attributes[a]);
      if (s.index) g.setIndex(s.index);
      g.setAttribute('iA', new THREE.InstancedBufferAttribute(new Float32Array(k.A), 4));
      g.setAttribute('iC', new THREE.InstancedBufferAttribute(new Float32Array(k.C), 3));
      this.meter.verts += s.attributes.position.count; this.meter.inst += c; this.meter.tris += (s.index ? s.index.count : s.attributes.position.count) / 3 * c;
      const mesh = mk(k.name, g, new Float32Array(k.M), c, key);
      if (mesh) { this.meshes.push(mesh); this.meter.draws++; }
      yield;
    }
    this.piles.clear(); this.kits.clear(); this.lamps.length = 0;
  }
}
// a kit part's own geometry drawn with the builder's words (one material): fn(b, name)
export function sketch(fn, q = 1) {
  const b = new Builder(null, null, null, { q });
  fn(b, 'bone');
  const p = b.piles.get('bone');
  return p ? p.geometry(true) : new THREE.BufferGeometry();
}
export { seeded, hashKey };

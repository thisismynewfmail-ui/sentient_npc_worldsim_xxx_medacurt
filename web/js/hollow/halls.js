// The halls' architecture (WP-33): over the voxel shell of every hall of a second-generation hive stands a grown one - arches on the shell's bone
// strips, vault shells between them, keels and looms of cable, wall relief, portals, balustrades, and each hall's own set piece, so that a hall is known at a
// glance. halls_core.js reads the voxels, finds the bays, keeps what may not be hidden or crossed, and piles up the geometry; halls_rooms.js says how each room
// is dressed, halls_great.js the great spaces (the Vital Column, the Throat, the stairs, the Crown ...). This file is the hub's part: which halls are
// built, drawn and freed, and how their lights live.
//
//   * Built in slices of BUILD_MS a frame, the hall nearest the camera first; drawn only where the camera's deck, the hall's box and the lines of
//     sight between the plan's rooms (Sight) say so; freed once the hive is far.
//   * The ways between the rooms (links, doors, alcoves) of a deck are one set of meshes: a handful of draws for all of them.
//   * Never picked, never aimed at; draws with the devices' own programs (bmat.js): no shader of its own.
//   * Their glows follow the deck's power (over a second or more) and the hive's breath, a little.
//   * Fail soft: no plan, no column, a chunk not there yet, a block dug away: nothing drawn, or the hall read and dressed again.
import * as THREE from 'three';
import { APPLY, makeUniforms, makeMaterials, deviceTextures } from './bmat.js';
import { rawCol } from './biomech.js';
import { junctions } from './decks.js';
import { kindMeta } from './devices.js';
import { densePath } from './conduits.js';
import { gather, WHY, Builder, Cells, Mask, Pile, Sight, onRing, classTable, clamp, wayPath, fitBays, hiveFrame, maskBody, seeded, hashKey, shapeHall } from './halls_core.js';
import { ANY, ROOMS } from './halls_rooms.js';

const BUILD_MS = 3;                                  // the most a frame spends building
const NEAR = 62, FAR = 78;                           // a hall within NEAR metres is built, one drawn beyond FAR is not
const FREE_R = 260, FREE_S = 20;                     // a hive this far for this long gives its halls back
const PRICE = 600;                                   // (vertices stored to save a draw: a small part drawn at several places is laid into the hall's merged ones as long as its copies cost no more)
const WAY_V = 14000;                                 // the vertices a deck's ways may keep (up to which their shared pieces are merged)
const AFAR = 17;                                      // (metres from a hall's box, a storey counting double: beyond it a hall goes without its small parts)
const HOLD_S = 2.5, LOOK_CELLS = 2500;               // a room once seen counts as seen this long; so many cells of line of sight are followed a frame
const DIM_S = 1.6;                                   // a deck's power takes this long to leave (or come back to) the halls' glows
const NEW = [0.3, 1, 0.55];                          // the glow of a hall nobody gave one

// ================================================================================================= who dresses a hall
const FLUID = {                                      // the vessels' contents: deep, only their edges and bubbles bright
  red: { c: [[0.15, 0.004, 0.01], [0.55, 0.04, 0.025], [1, 0.45, 0.3]], i: 0.55, flow: 0.045, a: 0.94 },
  amber: { c: [[0.3, 0.1, 0.008], [0.85, 0.42, 0.08], [1, 0.85, 0.5]], i: 0.5, flow: 0.03, a: 0.92 },
  water: { c: [[0.01, 0.1, 0.1], [0.06, 0.4, 0.36], [0.7, 1, 0.95]], i: 0.45, flow: 0.04, a: 0.9 },
};
const VEIN = [[0.4, 1, 0.6], [0.4, 1, 0.6], [1, 0.3, 0.2], [0.3, 0.82, 1]];
let GREAT = null, greatAsked = false;
function great(done) {
  if (greatAsked) return;
  greatAsked = true;
  import('./halls_great.js').then((m) => { GREAT = m && m.GREAT ? m.GREAT : null; done(); }, () => {});
}
// a hall's dress by its id: the table's own name for it, else the longest beginning (a name ending in *); a room of a name nobody knows gets the plain dress of
// its kind (ANY: a hall's or a passage's) - but not the great spaces' (theirs is in halls_great.js, which may not be there yet)
const THEIRS = /^(column|landing|ramp|vestibule|stair|tower|throat|spoke|shelf|bell|choir|light_shaft|paddock)/, SHAFTS = new Set(['stair', 'shaft', 'throat', 'spoke', 'landing', 'mezzanine']);
function dressOf(id, kind) {
  for (const T of [ROOMS, GREAT]) {
    if (!T) continue;
    if (Object.prototype.hasOwnProperty.call(T, id)) return T[id];
    let best = null;
    for (const k in T) if (k.endsWith('*') && id.startsWith(k.slice(0, -1)) && (!best || k.length > best.length)) best = k;
    if (best) return T[best];
  }
  if (kind === undefined || THEIRS.test(id) || SHAFTS.has(kind)) return null;
  return kind === 'corridor' || kind === 'alcove' ? ANY.way : ANY.hall;
}

// how far a run's pipe keeps everything else away from its middle line (its drawn radius, its collars, a capsule's car on the line)
const RUN_R = { trachea: 1.35, nerve: 0.62, heat: 0.3, shaft: 0.28, sap: 0.24, haem: 0.22, water: 0.22, plasma: 0.17, power: 0.17, ichor: 0.16, speak: 0.12, optic: 0.12 };
// what the goods on a way sweep, by how they go: [to each side of the rail, under it, over it]
const WAY_M = 0.03;                                  // (and a finger's width round that)
const WAY_R = { rack: [0.5, 2.15, 0.45], litter: [0.5, 2.15, 0.45], rope: [0.4, 1.6, 0.45], belt: [0.45, 0.3, 0.5], throat: [0.35, 0.35, 0.35], hoist: [0.6, 0.6, 0.6], auger: [0.45, 0.45, 0.45] };
const HATCH = [1.0, 2.6, 0.85];                      // (and round a hatch in the rock, its frame: the ways' own)
const RING = { r: [28.55, 27.45], y: 5.5 };          // the rails of the rings of decks 2 and 3, where the plan does not lay its ways itself
// the devices' keep-outs in their kinds' own frames (forward -z, the anchor cell's floor centre), as the hive's plan books them: a kind laid out in several
// ways lists them all, and the one its own blocks fill is taken
const HULL = {
  arbour: [[-1.5, 0, -2.5, 1.5, 4, 0.5]], bellows: [[-0.5, 0, -1.5, 0.5, 3, 0.5]], bloom: [[-0.5, 0, -0.5, 0.5, 4, 1.5]],
  carillon: [[-1.5, 4, -1.5, 1.5, 8, 1.5]], carousel: [[-4.5, 0, -4.5, 4.5, 9, 4.5]],
  censer: [[2.5, 5, -3.5, 5.5, 8, -0.5], [-9.5, 5, -3.5, -6.5, 8, -0.5], [-2.5, 2, -6.5, 0.5, 5, -3.5]], cocoon: [[-0.5, 1, -0.5, 0.5, 3, 0.5]],
  consoler: [[-1.5, 0, -1.5, 0.5, 3, 0.5], [-0.5, 0, -0.5, 0.5, 3, 0.5], [-0.5, 0, -1.5, 1.5, 3, 0.5]], drover: [[-3.5, 5, -10.5, 4.5, 9, -2.5]],
  dynamo: [[-3.5, -3, -3.5, 3.5, 4, 3.5]], frame: [[-0.5, 1, -0.5, 0.5, 4, 0.5]], galley: [[-4.5, 0, -2.5, 0.5, 4, 11.5], [-4.5, 0, -2.5, 0.5, 4, 9.5]],
  galvanic: [[-15.5, 0, -1.5, 1.5, 3, 0.5], [-1.5, 0, -1.5, 15.5, 3, 0.5]], ganglion: [[-0.5, 0, -0.5, 0.5, 3, 0.5]],
  ignition: [[-1.5, 0, -5.5, 5.5, 9, 1.5], [-5.5, 0, -9.5, 5.5, 9, 1.5]], inmost: [[-4.5, -6, -9.5, 3.5, 4, -1.5]],
  lattice: [[-3.5, 2, -6.5, 2.5, 5, -0.5]], lavage: [[-1.5, 0, -19.5, 1.5, 6, -0.5], [-1.5, 0, -7.5, 1.5, 4, -0.5]],
  lexicon: [[-0.5, 0, -1.5, 0.5, 5, 1.5]], loom: [[-0.5, 1, -1.5, 0.5, 3, -0.5]],
  lung: [[-1.5, 2, -11.5, 8.5, 10, -1.5], [-2.5, 2, -9.5, 7.5, 10, 0.5]], mimic: [[-0.5, 0, -2.5, 0.5, 3, 0.5]],
  mindseye: [[-1.5, 0, -2.5, 1.5, 4, -0.5]], mirrorhands: [[-1.5, 1, -1.5, 1.5, 3, -0.5]], murmur: [[-1.5, 0, -1.5, 0.5, 3, 0.5]],
  orchard: [[-2.5, 0, -5.5, 4.5, 5, 1.5]], orrery: [[-1.5, 1, -1.5, 1.5, 4, 2.5]], palate: [[-0.5, 0, -0.5, 0.5, 3, 0.5]],
  shelfward: [[-8.5, 0, -0.5, 10.5, 2, 1.5], [-10.5, 0, -0.5, 8.5, 2, 1.5]], skinvat: [[-1.5, 0, -1.5, 1.5, 4, 1.5]],
  somnarium: [[-6.5, 0, -1.5, 0.5, 4, 0.5]], spinneret: [[-1.5, 1, -0.5, 1.5, 4, 0.5]], stepmill: [[-2.5, 0, -7.5, 2.5, 4, 1.5]],
  tally: [[-1.5, 0, -1.5, 1.5, 8, 1.5]], thorn: [[-2.5, 3, -1.5, 2.5, 7, 2.5]],
  throatway: [[-0.5, 0, -0.5, 0.5, 3, 0.5], [-1.5, 0, -0.5, 0.5, 3, 1.5], [-0.5, 0, -0.5, 1.5, 4, 1.5]], vigil: [[-0.5, 0, -0.5, 0.5, 3, 0.5]],
  yoke: [[-6.5, 0, -1.5, 6.5, 4, 1.5]],
};
const PICK = new Map(), picks = (kind) => { if (!PICK.has(kind)) { const m = kindMeta(kind); PICK.set(kind, m && Array.isArray(m.pick) ? m.pick : null); } return PICK.get(kind); };     // (and their drawn bodies)
const ROUND = { lung: 3.4, inmost: 3.4, drover: 3.4 };      // (these hang in the middle of a round room: a drum of this radius, not their whole booking)

// of a kind's ways to lie those that can be this device's: the ones with no rock in them - a hive never says which it took -, or the one with the least
function hullsOf(cells, x, y, z, f, sets) {
  if (!sets || sets.length < 2) return sets || [];
  const [c, s] = [[1, 0], [0, 1], [-1, 0], [0, -1]][f & 3], out = []; let best = null, least = 2;
  for (const b of sets) {
    let n = 0, k = 0; for (let u = b[0] + 0.5; u < b[3]; u++) for (let v = b[2] + 0.5; v < b[5]; v++) for (let h = Math.max(0, b[1]) + 0.5; h < b[4]; h++) { const X = x + 0.5 + u * c - v * s, Z = z + 0.5 + u * s + v * c; n++; if (cells.idx(Math.floor(X), Math.floor(y + h), Math.floor(Z)) < 0 || cells.solidAt(X, y + h, Z)) k++; }
    const q = k / (n || 1); if (q < 0.02) out.push(b); if (q < least) { least = q; best = b; }
  }
  return out.length ? out : [best];
}

// how high over its floor a hall's arches must spring, that the racks along its walls run under them (0: none do)
function liftOf(H) {
  let y = 0; const b = H.box;
  for (const w of H.ways) for (const [p, q] of w.at) {
    const x = (p[0] + q[0]) / 2, z = (p[2] + q[2]) / 2; if (x < b[0] || x > b[3] + 1 || z < b[2] || z > b[5] + 1) continue;
    const U = H.round ? 0 : H.U([x, 0, z])[0], d = H.round ? H.r - Math.hypot(x - H.c[0], z - H.c[1]) : Math.min(U - H.u0, H.u1 - U); if (d < 2.8) y = Math.max(y, Math.max(p[1], q[1]) + w.r[2] + 0.42 - H.feet);
  }
  return y;
}

// ================================================================================================= the hub's part
const PL = new Float64Array(24), PM = new Float64Array(16);
// the six planes of a camera (one side of each: a x + b y + c z + d >= 0 is in)
function planes(cam) {
  const a = cam.projectionMatrix.elements, b = cam.matrixWorldInverse.elements;
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) PM[c * 4 + r] = a[r] * b[c * 4] + a[r + 4] * b[c * 4 + 1] + a[r + 8] * b[c * 4 + 2] + a[r + 12] * b[c * 4 + 3];
  for (let i = 0; i < 6; i++) { const r = i >> 1, s = i & 1 ? -1 : 1; for (let c = 0; c < 4; c++) PL[i * 4 + c] = PM[c * 4 + 3] + s * PM[c * 4 + r]; }
}
// can some of a box of cells be in view
function inView(b) {
  for (let i = 0; i < 24; i += 4) if ((PL[i] > 0 ? b[3] + 1 : b[0]) * PL[i] + (PL[i + 1] > 0 ? b[4] + 1 : b[1]) * PL[i + 1] + (PL[i + 2] > 0 ? b[5] + 1 : b[2]) * PL[i + 2] + PL[i + 3] < 0) return false;
  return true;
}
const NOPICK = () => {};
const now = () => performance.now();
const okBox = (b) => Array.isArray(b) && b.length >= 6 && b.every(Number.isFinite) && b[0] <= b[3] && b[1] <= b[4] && b[2] <= b[5] && b[3] - b[0] < 160 && b[4] - b[1] < 100 && b[5] - b[2] < 160;
export class Halls {
  constructor(game, hub, opts = {}) {
    this.game = game; this.hub = hub;
    const D = hub && hub.devices;
    this.U = opts.uniforms || (D && D.U) || makeUniforms();
    this.m = opts.materials || (D && D.S && D.S.m) || makeMaterials(this.U, deviceTextures());
    this.group = new THREE.Group(); this.group.name = 'hollow-halls';
    if (game && game.scene) game.scene.add(this.group);
    this.on = true; this.only = null; this.log = false; this.whole = false; this.tune = { ms: BUILD_MS, v: 1, price: PRICE };        // (whole: a tool wants every way drawn, seen or not)
    this.hives = new Map(); this.list = [];          // hive id -> { P, F, group, halls: [hall], sight, far }; and the same in an array
    this.job = null; this._errs = new Set(); this._table = null; this._v = -1; this._n = 0;
    this.ms = { build: 0, frame: 0, most: 0 };
    const w = game && game.world;
    this._edit = (x, y, z) => this._dirty(x, y, z);
    if (w && Array.isArray(w.listeners)) w.listeners.push(this._edit);
  }
  _fail(where, e) {
    const k = where + ': ' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k); console.warn('hollow halls ' + where + ':', e);
  }
  get errors() { return [...this._errs]; }
  get low() { const g = this.game && this.game.settings && this.game.settings.graphics; return !!(g && g.npc_detail === 'low'); }
  // a block changed: the halls round it are read again
  _dirty(x, y, z) {
    for (const H of this.list) { const e = H.P.ext; if (x >= e[0] - 2 && x <= e[2] + 2 && z >= e[1] - 2 && z <= e[3] + 2) H.recheck = 1.5; }
    for (const H of this.list) for (const h of H.halls) for (const r of h.recs) { const b = r.box; if (x >= b[0] - 3 && x <= b[3] + 3 && y >= b[1] - 3 && y <= b[4] + 3 && z >= b[2] - 3 && z <= b[5] + 3) { h.dirty = true; break; } }
  }

  // the plans near: each its frame, its group, its halls (nothing is built here)
  _sync() {
    const L = this.hub && this.hub.decks ? this.hub.decks.list : [];
    for (const [id, H] of [...this.hives]) if (!L.some((P) => P === H.P)) this._drop(id, H);
    if (!this._table && this.game && this.game.reg) this._table = classTable(this.game.reg.blocks);
    for (const P of L) {
      if (this.hives.has(P.id)) continue;
      const F = hiveFrame(P); if (!F || !this._table) continue;
      const g = new THREE.Group(); g.name = 'halls:' + P.id; F.place(g); this.group.add(g);
      const recs = P.halls.filter((r) => r && okBox(r.box)).slice(0, 240), H = { P, F, group: g, far: 0, halls: [], rooms: recs.map((r) => r.box), at: new Uint8Array(recs.length), was: new Uint8Array(recs.length).fill(2), seen: new Uint8Array(recs.length).fill(1), pw: new Float64Array([1, 1, 1, 1]), away: false, stale: true, waiting: false, known: false, recheck: 0, hold: new Float32Array(recs.length).fill(HOLD_S), eye: new Float64Array([1e9, 0, 0]), more: 0 };
      H.ring = Uint8Array.from(recs, (r) => (r.kind === 'throat' ? 1 : 0)); H.sight = new Sight(this.game.world, this._table, H.rooms, H.ring);
      const ways = new Map(), seen = new Set(), add = (id, r, i, dress, way) => { const hg = new THREE.Group(); hg.name = 'hall:' + id; hg.matrixAutoUpdate = false; hg.visible = false; g.add(hg); hg.updateMatrixWorld(true);
        const h = { id, deck: r.deck, recs: [r], rooms: [i], dress, way, box: r.box.slice(0, 6), H, group: hg, meshes: [], lights: [], fluids: [], lits: [], w: 1, state: 0, wait: 0, dirty: false, sum: '', meter: null, low: false, d: 1e9 }; H.halls.push(h); return h; };
      recs.forEach((r, i) => {
        const dress = seen.has(r.id) ? null : dressOf(r.id, r.deck >= 1 && r.deck <= 3 ? r.kind : undefined); if (!dress) return; seen.add(r.id);
        if (!dress.way) { add(r.id, r, i, dress, false); return; }
        const w = ways.get(r.deck); if (!w) { ways.set(r.deck, add(r.id, r, i, dress, true)); return; }
        w.recs.push(r); w.rooms.push(i); for (let k = 0; k < 3; k++) { w.box[k] = Math.min(w.box[k], r.box[k]); w.box[k + 3] = Math.max(w.box[k + 3], r.box[k + 3]); }
      });
      this.hives.set(P.id, H);
    }
    this.list = [...this.hives.values()];
  }
  _clear(h) {
    for (const m of h.meshes) { h.group.remove(m); m.geometry.dispose(); if (m.isInstancedMesh) m.dispose(); }
    h.meshes.length = h.lights.length = h.fluids.length = h.lits.length = 0; h.state = 0; h.meter = null; h.group.visible = false;
  }
  _drop(id, H) {
    if (this.job && this.job.h.H === H) this.job = null;
    for (const h of H.halls) this._clear(h);
    this.group.remove(H.group); this.hives.delete(id); this.list = [...this.hives.values()];
  }

  // one hall (or a deck's ways) from its voxels to its meshes, a step at a time. false: not everything is there yet
  *_make(h) {
    const P = h.H.P, F = h.H.F, w = this.game.world, t0 = now(), low = this.low, sums = [], got = [];
    for (const r of h.recs) {
      if (h.way && this.only && !this.only.has(r.id)) continue;
      const c = new Cells(w, this._table, F, F.box(r.box), 3); yield* c.read();
      if (!c.ready || !c.lit) { h.wait = 0.6; return false; }
      sums.push(c.sum); got.push([r, c]);
    }
    h.dirty = false; const sum = sums.join();
    if (h.state === 2 && h.sum === sum && h.low === low) return true;
    const made = [], lights = [], fluids = [], lits = [], floor = F.y0 + h.recs[0].box[1] - P.surf, log = h.log = this.log ? [] : null, Bs = [], lib = h.way ? new Map() : null; let M = null;
    const mk = (name, geo, places, n, key) => { const m = this._mesh(name, geo, places, n, floor); if (!m) return null; m.name = h.id + ':' + name + (key ? ':' + key : ''); made.push(m); 
      if (name === 'lit') lits.push(m.userData.dv); else if (name.startsWith('fluid') || name.startsWith('vein')) fluids.push(m.userData.dv);
      else if (name.startsWith('glow') || name === 'haze' || name === 'corona') { const a = geo.attributes.iA; if (a.isInstancedBufferAttribute) lights.push([a, a.array.filter((_, i) => i % 4 === 3)]); } return m; };
    for (const [r, c] of got) {
      let B = null;
      try { B = yield* this._dress(h, r, c, P, F, low, log, lib); } catch (e) { this._fail('dress ' + r.id, e); }
      if (!B) { yield; continue; }
      if (!h.way) { yield* B.finish(mk); M = B.meter; continue; }
      B.room = h.recs.indexOf(r); yield* B.join(); yield* B.light(); for (const E of lib.values()) if (E.by === B) for (const [n, p] of E.mine) if (p.nv && !p.glow) yield* B._bake(p);
      Bs.push(B); yield;
    }
    if (Bs.length) { const all = yield* gather(Bs, lib, (low ? WAY_V * 0.4 : WAY_V) * this.tune.v); M = all.meter; for (const B of Bs) if (B !== all) { M.dropped += B.meter.dropped; for (const k in B.meter.why) M.why[k] = (M.why[k] || 0) + B.meter.why[k]; } yield* all.emit(mk); }
    // (the old dress goes as the new one comes)
    this._clear(h); h.fine = true;
    for (const m of made) { h.group.add(m); m.updateMatrixWorld(true); h.meshes.push(m); }
    if (h.way) { h.vis = new Uint8Array(h.recs.length).fill(2); for (const m of made) if (m.userData.rooms) m.userData.all = (m.userData.many = m.isInstancedMesh && m.count > 1) ? m.instanceMatrix.array.slice() : m.geometry.index.array.slice(); }
    h.lights = lights; h.fluids = fluids; h.lits = lits; this._glow(h, h.H.pw[h.deck & 3]);
    h.meter = M || { draws: 0, tris: 0, verts: 0, inst: 0, dropped: 0, ms: 0, why: {} }; h.meter.ms = now() - t0; h.state = 2; h.sum = sum; h.low = low;
    return true;
  }
  // one room read, masked and drawn into a builder; null: a room with nothing to hold a dress on
  *_dress(h, rec, cells, P, F, low, log, lib = null) {
    const dress = h.way ? dressOf(rec.id, rec.kind) : h.dress, H = shapeHall(rec, cells, F.box(rec.box)); yield;
    if (H.open < 6 || !(H.wide >= 2) || !(H.len >= 2)) { if (dress.own) return null; }             // (nothing but rock, or a hole in it)
    if (dress.own) fitBays(H); else if (!H.bays.length && !H.round && !dress.free) return null;
    const mask = new Mask(cells);
    yield* this._mask(H, cells, mask, P, F, dress); H.lift = liftOf(H);
    const B = new Builder(H, cells, mask, { q: low ? 0.45 : 1, glow: dress.glow || NEW, vmax: h.way ? Infinity : (dress.vmax || 9000) * (low ? 0.4 : 1) * this.tune.v, price: this.tune.price });
    B.log = log; B.lib = lib; B.room = h.recs.indexOf(rec); B.rnd = seeded(hashKey(P.id + rec.id)); H.rnd = B.rnd; H.P0 = P; H.frame = F; H.mask = mask; H.low = B.low; H.q = B.q; H.seed = hashKey(rec.id);
    B.devs = (kind) => H.devs.filter((d) => d[3] === kind);
    if (dress.own) B.within(H);
    yield* dress(B, H);
    return B;
  }
  // what may be neither hidden nor crossed in a hall
  *_mask(H, cells, mask, P, F, dress) {
    const f = H.feet, seeds = [];
    for (const y of [f, ...(Array.isArray(dress.feet) ? dress.feet : [])]) for (let x = H.box[0]; x <= H.box[3]; x++) for (let z = H.box[2]; z <= H.box[5]; z++) if (((x * 7 + z * 3) % 5) === 0) seeds.push([x, y, z]);
    for (const d of H.doors) seeds.push([Math.floor(d.at[0] + d.O[0] * 0.5), f, Math.floor(d.at[2] + d.O[2] * 0.5)]);
    // (and round it every place one could stand on, a neighbour's gallery, too; within its box the floors of rooms the plan lays over or under it)
    for (let x = cells.x0; x < cells.x0 + cells.nx; x++) for (let z = cells.z0; z < cells.z0 + cells.nz; z++) if (x < H.box[0] || x > H.box[3] || z < H.box[2] || z > H.box[5]) for (let y = cells.y0 + 1; y < cells.y0 + cells.ny - 1; y++) seeds.push([x, y, z]);
    for (const r of P.halls) {
      if (!r || !okBox(r.box)) continue; const b = F.box(r.box); if (b[0] > cells.x0 + cells.nx || b[3] < cells.x0 || b[2] > cells.z0 + cells.nz || b[5] < cells.z0 || b[1] < cells.y0 || b[1] >= cells.y0 + cells.ny || b[1] === f) continue;
      for (let x = Math.max(b[0], cells.x0); x <= Math.min(b[3], cells.x0 + cells.nx - 1); x++) for (let z = Math.max(b[2], cells.z0); z <= Math.min(b[5], cells.z0 + cells.nz - 1); z++) seeds.push([x, b[1], z]);
    }
    yield* mask.walk(f, seeds);
    // the devices: every block of theirs, and the body of the kind on its anchor
    const names = this.game.reg.blocks; H.devs = []; let n = 0;
    for (const [x, y, z, id, meta] of cells.dev) {
      mask.box(x - 0.04, y - 0.04, z - 0.04, x + 1.04, y + 1.04, z + 1.04, WHY.DEVICE);
      if ((++n & 63) === 0) yield;
      const nm = names[id] && names[id].name; if (!nm || !nm.startsWith('hdev_')) continue;
      const kind = nm.slice(5), fc = ((meta & 3) - F.rot + 4) & 3; H.devs.push([x, y, z, kind, fc]);
      const body = picks(kind), hulls = hullsOf(cells, x, y, z, fc, HULL[kind]); if (body) maskBody(mask, [x, y, z], fc, body, 0.02);
      for (const hull of hulls) if (ROUND[kind]) { const [c, s] = [[1, 0], [0, 1], [-1, 0], [0, -1]][fc & 3], u = (hull[0] + hull[3]) / 2, v = (hull[2] + hull[5]) / 2; mask.drum(x + 0.5 + u * c - v * s, z + 0.5 + u * s + v * c, ROUND[kind], y + hull[1], y + hull[4], WHY.DEVICE); }
      else maskBody(mask, [x, y, z], fc, [hull]);
      yield;
    }
    // the gates (their leaves and a step before and behind), and the doorways: the opening itself, and a step to either side of it
    for (const [x, y, z] of cells.gates) { const g = 0.38, a = cells.solid(x - 1, y, z) ? 0 : g, b = cells.solid(x + 1, y, z) ? 0 : g, c = cells.solid(x, y, z - 1) ? 0 : g, d = cells.solid(x, y, z + 1) ? 0 : g; mask.box(x - a, y, z - c, x + 1 + b, y + 1, z + 1 + d, WHY.DOOR); }
    for (const d of H.doors) {
      const n = 0.9, a = [d.at[0] - d.O[0] * n - d.R[0] * d.w / 2, d.at[2] - d.O[2] * n - d.R[2] * d.w / 2], b = [d.at[0] + d.O[0] * 1.6 + d.R[0] * d.w / 2, d.at[2] + d.O[2] * 1.6 + d.R[2] * d.w / 2];
      mask.box(Math.min(a[0], b[0]), d.y0, Math.min(a[1], b[1]), Math.max(a[0], b[0]), d.y1, Math.max(a[1], b[1]), WHY.DOOR);
    }
    yield;
    // the pipe runs, the tanks, the buds, the doorway plaques and the looks at them
    const q = [0, 0, 0], r = [0, 0, 0];
    H.runs = [];
    for (const run of yield* this._runs(P, F)) {
      // (a lane of its points close enough together: the curve the conduits draw, not the plan's few corners. Only the capsules' line keeps everything away:
      // a thinner pipe may be held by a rib)
      let on = false;
      for (let i = 1; i < run.p.length; i++) { if (mask.rod(run.p[i - 1], run.p[i], run.r, run.type === 'trachea' ? WHY.RUN : 0)) on = true; if ((i & 63) === 0) yield; }
      if (on) H.runs.push(run);
    }
    // the ways of the goods: what a rack sweeps along its rail, the frames of the hatches it goes through the rock by
    H.ways = [];
    for (const w of yield* this._ways(P, F)) {
      const at = [], [a, b, c] = w.r;
      for (let i = 1; i < w.P.length; i++) {
        const p = w.P[i - 1], q = w.P[i]; if ((i & 63) === 0) yield; if (w.rock[i - 1]) continue;
        // (a rack is as long as it is wide: where its rail climbs, its ends hang lower and stand higher than the rail over them)
        const run = Math.hypot(q[0] - p[0], q[2] - p[2]), dy = Math.abs(q[1] - p[1]), up = run < dy * 0.5, tilt = up ? 0 : a * dy / (run || 1), on = up ? mask.rod(p, q, Math.max(a, 0.5) + WAY_M, WHY.WAY) : mask.lane(p, q, a + WAY_M, b + tilt + WAY_M, c + tilt + WAY_M, WHY.WAY); if (on) at.push([p, q]);
        if (on && !up && !w.hatch) for (const j of [i - 2, i]) if (w.rock[j]) mask.lane(j < i - 1 ? p : q, j < i - 1 ? p : q, HATCH[0] + WAY_M, HATCH[1] + WAY_M, HATCH[2] + WAY_M, WHY.WAY);
      }
      for (const [a, b] of w.hatch || []) mask.lane(a, b, HATCH[0] + WAY_M, HATCH[1] + WAY_M, HATCH[2] + WAY_M, WHY.WAY); for (const q of w.wheels || []) mask.drum(q[0], q[2], q[3] + 0.55, q[1] - w.r[1], q[1] + w.r[2], WHY.WAY);
      if (at.length) H.ways.push({ m: w.m, r: w.r, at });
    }
    yield;
    for (const t of P.tanks || []) { const b = F.box(t.box), u = (b[0] + b[3] + 1) / 2, v = (b[2] + b[5] + 1) / 2; mask.box(b[0], b[1], b[2], b[3] + 1, b[4] + 1, b[5] + 1, WHY.TANK); mask.rod([u, b[4] + 1, v], [u, b[4] + 1.7, v], 0.25, WHY.TANK); }
    for (const b of P.buds || []) { F.toLocal([b.a[0] + 0.5, b.a[1], b.a[2] + 0.5], q); mask.box(q[0] - 0.8, q[1], q[2] - 0.8, q[0] + 0.8, q[1] + 1.6, q[2] + 0.8, WHY.BUD); }
    try {
      for (const j of junctions(P)) {
        F.toLocal([j.at[0], j.at[1], j.at[2]], q); F.toLocal([j.at[0] + j.dir[0], j.at[1], j.at[2] + j.dir[1]], r);
        const dx = r[0] - q[0], dz = r[2] - q[2], wx = Math.abs(dz) > Math.abs(dx) ? 0.8 : 0.35, wz = 1.15 - wx;
        mask.box(q[0] - wx, q[1] - 0.45, q[2] - wz, q[0] + wx, q[1] + 0.45, q[2] + wz, WHY.PLAQUE);
        // (from an eye on the floor before it, near and far)
        const y = cells.floor(Math.floor(q[0] + dx * 1.5), Math.floor(q[1]) - 1, Math.floor(q[2] + dz * 1.5), 6); if (!(y === y)) continue;
        for (const d of [1.5, 3, 5, 8]) for (const e of [-0.45, 0, 0.45]) mask.rod([q[0] + dx * 0.15 + dz * e, q[1], q[2] + dz * 0.15 + dx * e], [q[0] + dx * d + dz * e * 0.5, y + 1.62, q[2] + dz * d + dx * e * 0.5], 0.13, WHY.LOOK);
      }
    } catch (e) { this._fail('plaques', e); }
    yield;
  }
  // the plan's ways of goods in local metres: [{ m (how), r (what they sweep), P: points, rock: is the stretch after each in the rock }], once a plan. (A plan that
  // lays none: the two rails of each ring, which stand wherever a deck has one)
  *_ways(P, F) {
    if (P._hallWays) return P._hallWays;
    const out = [], ring = new Set();
    for (const w of (Array.isArray(P.ways) ? P.ways : []).slice(0, 256)) {
      if (!w || !Array.isArray(w.pts) || w.pts.length < 2 || w.pts.length > 512 || !w.pts.every((p) => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1]) && Number.isFinite(p[2]))) continue;
      const D = wayPath(w.pts.map((p) => { const q = F.toLocal([p[0], p[1], p[2]], [0, 0, 0]); q.push(+p[3] || 0); return q; }), !!w.loop); yield; if (D.P.length > 6000) continue;
      const R = (Array.isArray(w.rock) ? w.rock : []).filter((r) => Array.isArray(r) && Number.isFinite(r[0]) && Number.isFinite(r[1])), k = Number.isFinite(w.len) && w.len > 0 ? w.len / (D.len || 1) : 1;
      const rock = D.S.map((s, i) => { const s0 = s * k, s1 = (i + 1 < D.S.length ? D.S[i + 1] : s) * k; return R.some(([a, b]) => (a <= b ? s0 >= a - 0.02 && s1 <= b + 0.02 : s0 >= a - 0.02 || s1 <= b + 0.02)); });      // (all of it)
      if (/ring/.test(String(w.id))) ring.add(+w.deck);
      // (its hatches' frames and its return wheels, where it names them)
      const num = (a, n) => Array.isArray(a) && a.length >= n && a.slice(0, n).every(Number.isFinite), hatch = [], wheels = [];
      for (const q of Array.isArray(w.hatch) ? w.hatch.slice(0, 64) : []) if (q && num(q.p, 3) && num(q.n, 2)) { const a = F.toLocal([q.p[0], q.p[1], q.p[2]], [0, 0, 0]), b = F.toLocal([q.p[0] + q.n[0], q.p[1], q.p[2] + q.n[1]], [0, 0, 0]); hatch.push([a, b]); }
      for (const q of Array.isArray(w.wheels) ? w.wheels.slice(0, 32) : []) if (num(q, 4)) wheels.push([...F.toLocal([q[0], q[1], q[2]], [0, 0, 0]), Math.min(3, q[3])]);
      out.push({ m: String(w.m || 'rack'), r: WAY_R[w.m] || WAY_R.rack, P: D.P, rock, hatch: Array.isArray(w.hatch) ? hatch : null, wheels });
    }
    for (const h of P.halls || []) if (h && h.kind === 'throat' && h.deck > 1 && !ring.has(h.deck) && okBox(h.box)) {
      const b = F.box(h.box), x = (b[0] + b[3] + 1) / 2, z = (b[2] + b[5] + 1) / 2; if (b[3] - b[0] < 50) continue;
      for (const r of RING.r) { const n = 240, L = Array.from({ length: n + 1 }, (_, i) => { const a = i / n * Math.PI * 2; return [x + Math.cos(a) * r, b[1] + RING.y, z + Math.sin(a) * r]; }); out.push({ m: 'rack', r: WAY_R.rack, P: L, rock: L.map(() => false) }); } yield;
    }
    P._hallWays = out;
    return out;
  }
  // the plan's pipe runs in local metres, as the conduits draw them: [{ type, r (what they keep clear), p: points a half metre or so apart }], once a plan
  *_runs(P, F) {
    if (P._hallRuns) return P._hallRuns;
    const out = [];
    for (const run of P.runs || []) {
      if (!run || !Array.isArray(run.pts) || run.pts.length < 2) continue;
      const D = densePath(run.pts), p = []; let last = -1; yield;
      if (D) for (let i = 0; i < D.n; i++) if (i === 0 || i === D.n - 1 || D.cum[i] - last >= 0.45) { p.push(F.toLocal([D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2]], [0, 0, 0])); last = D.cum[i]; }
      if (p.length > 1) out.push({ type: run.type, r: Math.max(RUN_R[run.type] || 0.15, Math.min(1.2, run.r || 0) * 1.2), p });
    }
    P._hallRuns = out;
    return out;
  }
  // a mesh in the hub's materials: the lit ones and the glows through the batch program, the fluids and the glass through their own
  _mesh(name, geo, places, n, floor) {
    const m = this.m, [base, kind] = name.split(':');
    let mt, dv = {}, inst = true, order = 0;
    if (base === 'fluid') {
      const f = FLUID[kind] || FLUID.red, c = (v) => rawCol(v[0], v[1], v[2]);
      mt = m.fluid; inst = !!places; order = 2;
      dv = { uLL: new THREE.Vector3(0, 0.75, 1), uC0: c(f.c[0]), uC1: c(f.c[1]), uC2: c(f.c[2]), uMode: 2, uSep: 0.8, uFlow: f.flow, uBub: 0.5, uI: f.i, uAlpha: f.a, uSeed: 3 };
    } else if (base === 'glass') { mt = m.glassF; inst = false; order = 3; dv = { uLL: new THREE.Vector3(0, 0.6, 1), uTint: rawCol(0.1, 0.05, 0.04), uAlpha: 0.16 }; }
    else if (base === 'vein') {                      // (threads of light with slow pulses along them, a deck's own colour)
      const c = VEIN[+kind || 0] || VEIN[0]; mt = m.vein; inst = false; order = 4;
      dv = { uColor: rawCol(c[0], c[1], c[2]), uI: 0.62, uSpeed: 1.5, uSpacing: 5.5, uWidth: 0.4, uAmp: 0.45, uFront: -1e3, uFrontW: 0.4, uInner: 0, uTyped: 0 };
    } else { const lit = base === 'lit'; mt = m.mv(lit ? 'bone' : base, 'BATCH'); dv = lit ? { uFloorY: floor, uGlowI: 1 } : { uFloorY: floor }; if (base.startsWith('glow') || base === 'haze' || base === 'corona') order = 4; }
    if (!mt) { geo.dispose(); return null; }
    let o;
    if (inst) {
      o = new THREE.InstancedMesh(geo, mt, n);
      if (places instanceof Float32Array) o.instanceMatrix.array.set(places);
      else if (places) places.forEach((M, i) => M.toArray(o.instanceMatrix.array, i * 16));
      else o.instanceMatrix.array.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
    } else o = new THREE.Mesh(geo, mt);
    o.userData.dv = dv; if (dv.uI) dv.i0 = dv.uI; o.onBeforeRender = APPLY; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = order; o.raycast = NOPICK;
    return o;
  }
  // a hall's glows, seams and fluids at strength w (of what they were made with)
  _glow(h, w) {
    h.w = w;
    for (let i = 0; i < h.lights.length; i++) { const a = h.lights[i][0], b = h.lights[i][1], A = a.array; for (let k = 0; k < b.length; k++) A[k * 4 + 3] = b[k] * w; a.needsUpdate = true; }
    for (let i = 0; i < h.fluids.length; i++) { const d = h.fluids[i]; d.uI = d.i0 * w; }
    for (let i = 0; i < h.lits.length; i++) h.lits[i].uGlowI = w;
  }

  // the frame: the halls in reach and in view drawn, the nearest one still bare built a slice further
  update(dt, camera) {
    const cam = camera || (this.game && this.game.camera);
    this.group.visible = this.on;
    if (!this.on || !cam) return;
    const D = this.hub && this.hub.decks;
    if (D && D.version !== this._v) { this._v = D.version; this._sync(); if (!greatAsked) great(() => { this._v = -1; for (const [id, H] of [...this.hives]) this._drop(id, H); }); }
    if (this.list.length === 0) return;
    planes(cam);
    const p = cam.position, low = this.low;
    let best = null, bd = 1e9, look = null;
    for (let k = 0; k < this.list.length; k++) {
      const H = this.list[k], e = H.P.ext, dx = Math.max(e[0] - p.x, 0, p.x - e[2] - 1), dz = Math.max(e[1] - p.z, 0, p.z - e[3] - 1), hd = Math.sqrt(dx * dx + dz * dz);
      H.group.visible = hd < FAR;
      if (hd > FREE_R) { H.far += dt; if (H.far > FREE_S && !H.away) { H.away = true; if (this.job && this.job.h.H === H) this.job = null; for (let i = 0; i < H.halls.length; i++) if (H.halls[i].state) this._clear(H.halls[i]); H.sight.forget(); H.stale = true; H.known = false; } continue; }
      H.far = 0; H.away = false;
      if (hd >= FAR) continue;
      if (H.recheck > 0 && (H.recheck -= dt) <= 0) { H.recheck = 0; H.sight.forget(); H.waiting = true; }
      this._where(H, p); this._eye(H, p, dt); if (H.sight.busy) look = H.sight;
      this._power(H, dt);
      for (let i = 0; i < H.halls.length; i++) {
        const h = H.halls[i], b = h.box, ax = Math.max(b[0] - p.x, 0, p.x - b[3] - 1), ay = Math.max(b[1] - p.y, 0, p.y - b[4] - 1), az = Math.max(b[2] - p.z, 0, p.z - b[5] - 1), d = Math.sqrt(ax * ax + ay * ay * 4 + az * az);
        h.d = d; let on = false;
        if (d < FAR && (!D || D.seenIn(H.P, h.deck))) for (let j = 0; j < h.rooms.length; j++) if (H.hold[h.rooms[j]] > 0 && inView(H.rooms[h.rooms[j]])) { on = true; break; }
        if (h.state === 2) { h.group.visible = on; if (on) { if (h.way) this._stretch(h); else this._fine(h, d); const w = H.pw[h.deck & 3]; if (w > h.w + 0.012 || w < h.w - 0.012 || (w === 0 && h.w > 0)) this._glow(h, w); } }
        if (h.wait > 0) { h.wait -= dt; continue; }
        if (this.only !== null && !this._wanted(h)) continue;
        const q = on ? d : d + 24; if (d < NEAR && q < bd && (h.state !== 2 || h.dirty || h.low !== low)) { bd = q; best = h; }
      }
    }
    if (!this.job && !best && !look) return;
    const t0 = now(), until = t0 + this.tune.ms;
    if (look) { look.step(t0 + this.tune.ms * 0.5, now); }
    if (!this.job && best) this.job = { h: best, g: this._make(best) };
    if (this.job) this._step(until);
    this.ms.frame += (now() - t0 - this.ms.frame) * 0.05;
  }
  // a hall seen from afar, through a door or across the column, goes without its small parts: out there they are a few points of the picture each
  _fine(h, d) {
    const on = this.whole || d < (h.fine ? AFAR + 1.5 : AFAR); if (on === h.fine) return; h.fine = on;
    for (let i = 0; i < h.meshes.length; i++) if (h.meshes[i].userData.fine) h.meshes[i].visible = on;
  }
  // of a deck's ways only the stretches of the rooms in sight are drawn (laid out anew when those change, not a frame's work)
  _stretch(h) {
    const T = h.H.hold, R = h.rooms, V = h.vis; let same = true;
    for (let j = 0; j < R.length; j++) { const on = this.whole || T[R[j]] > 0 ? 1 : 0; if (on !== V[j]) { V[j] = on; same = false; } }
    if (same) return;
    for (const m of h.meshes) {
      const L = m.userData.rooms, A = m.userData.all, many = m.userData.many; if (!L || !A) continue;
      const at = many ? m.instanceMatrix : m.geometry.index, k = many ? 16 : 1; let n = 0;
      for (let i = 0; i < L.length; i += 3) if (V[L[i]]) { at.array.set(A.subarray(L[i + 1] * k, L[i + 2] * k), n); n += (L[i + 2] - L[i + 1]) * k; }
      m.visible = n > 0; if (!n) continue;
      if (many) m.count = n / 16; else m.geometry.setDrawRange(0, n);
      at.clearUpdateRanges(); at.addUpdateRange(0, n); at.needsUpdate = true;
    }
  }
  _wanted(h) { for (let i = 0; i < h.recs.length; i++) if (this.only.has(h.recs[i].id)) return true; return false; }
  // which rooms the camera stands in, and so which are seen (worked out again only when that changes); none: the last ones
  _where(H, p) {
    const R = H.rooms, A = H.at, W = H.was; let any = false, same = !H.stale;
    for (let i = 0; i < R.length; i++) {
      const b = R[i], x = Math.max(b[0] - p.x, p.x - b[3] - 1), z = Math.max(b[2] - p.z, p.z - b[5] - 1), y = Math.max(b[1] - p.y, p.y - b[4] - 1), m = Math.max(x, z), v = m < 0.7 && y < 0.7 && (H.ring[i] === 0 || onRing(b, p.x, p.z)) ? 1 : 0;
      A[i] = v; if (v) any = true; if (v !== W[i]) same = false;
      if (!v && m < 5 && y < 2 && H.sight.see[i] === null) H.sight.from(i);
    }
    if (same && !H.waiting) return;
    if (!any && !H.stale) return;
    // (nobody's room: outside, or in the rock - everything the decks let through)
    W.set(A); H.stale = false; H.waiting = false;
    for (let i = 0; i < R.length; i++) if (A[i] && !H.sight.from(i)) H.waiting = true;
    if (!any || (H.waiting && !H.known)) { H.seen.fill(1); return; }
    if (H.waiting) { for (let i = 0; i < R.length; i++) if (A[i]) H.seen[i] = 1; return; }                    // (being worked out again: the last ones meanwhile)
    H.known = true; H.seen.fill(0);
    for (let i = 0; i < R.length; i++) { if (!A[i]) continue; const S = H.sight.from(i); H.seen[i] = 1; for (let j = 0; j < R.length; j++) if (S[j]) H.seen[j] = 1; }
  }
  // and of those rooms the ones the eye itself sees (looked at again as it moves, and twice more once it stands still); a leap counts them all as seen at first
  _eye(H, p, dt) {
    const S = H.sight, e = H.eye, h = H.hold, dx = p.x - e[0], dy = p.y - e[1], dz = p.z - e[2], d2 = dx * dx + dy * dy + dz * dz;
    for (let i = 0; i < h.length; i++) if (h[i] > 0) h[i] -= dt;
    if (d2 > 64) for (let i = 0; i < h.length; i++) if (H.seen[i] === 1) h[i] = HOLD_S;
    for (let i = 0; i < h.length; i++) if (H.at[i] === 1) h[i] = HOLD_S;
    if (!S.on && (d2 > 0.5 || H.more > 0)) { H.more = d2 > 0.5 ? 3 : H.more - 1; e[0] = p.x; e[1] = p.y; e[2] = p.z; S.begin(p.x, p.y, p.z); } else if (!S.on) { for (let i = 0; i < h.length; i++) if (h[i] > 0) h[i] = Math.min(HOLD_S, h[i] + dt); return; }
    S.spend(LOOK_CELLS, H.seen, h, HOLD_S);
  }
  // the decks' power as the glows follow it (all of it in DIM_S seconds), times the hive's breath
  _power(H, dt) {
    const c = this.hub && this.hub.conduits, L = c && c.levels ? c.levels.get(H.P.id) : null, sig = this.hub && this.hub.devices && this.hub.devices.sig, q = sig && sig.breath > 0 ? (sig.breath < 1 ? sig.breath : 1) : 0, st = dt / DIM_S;
    if (!H.raw) H.raw = new Float64Array([1, 1, 1, 1]);
    for (let d = 1; d < 4; d++) { const t = L && L.pw ? L.pw[d - 1] : 1, w = H.raw[d]; H.raw[d] = t > w ? Math.min(t, w + st) : Math.max(t, w - st); H.pw[d] = H.raw[d] * (0.92 + 0.08 * q); }
  }
  _step(until) {
    const J = this.job;
    try {
      while (now() < until) {
        const a = now(), r = J.g.next(), b = now() - a;
        if (b > this.ms.most) this.ms.most = b;
        this.ms.build += b;
        if (r.done) { this.job = null; if (r.value === false && !(J.h.wait > 0)) J.h.wait = 1; return; }
      }
    } catch (e) { this._fail('build ' + J.h.id, e); this._clear(J.h); J.h.state = 2; J.h.dirty = false; J.h.low = this.low; this.job = null; }
  }
  // everything in reach at once (the gallery tool, tests)
  buildNow() {
    const cam = this.game && this.game.camera, was = this.tune.ms;
    this.tune.ms = 1e9;
    try {
      for (let i = 0; i < 400; i++) {
        this.update(0.05, cam);
        let more = this.job !== null;
        for (const H of this.list) { if (H.sight.busy || H.waiting) more = true; for (const h of H.halls) if (h.d < NEAR && (h.state !== 2 || h.dirty) && !(h.wait > 0) && (!this.only || this._wanted(h))) more = true; }
        if (!more) break;
      }
      // (and what the eye sees, once it has stood here a while)
      for (const H of this.list) if (cam && !H.away) { H.hold.fill(0); for (let i = 0; i < H.at.length; i++) if (H.at[i]) H.hold[i] = HOLD_S; for (let k = 0; k < 4; k++) { H.sight.begin(cam.position.x, cam.position.y, cam.position.z); H.sight.spend(1e9, H.seen, H.hold, HOLD_S); } H.more = 0; H.eye[0] = cam.position.x; H.eye[1] = cam.position.y; H.eye[2] = cam.position.z; }
    } finally { this.tune.ms = was; }
    this.update(0, cam);
  }
  stats() {
    const o = { halls: {}, draws: 0, tris: 0, verts: 0, ms: Object.assign({}, this.ms) };
    for (const H of this.list) for (const h of H.halls) {
      if (h.state !== 2 || !h.meter) continue;
      o.verts += h.meter.verts;
      if (h.group.visible && H.group.visible) { o.draws += h.meter.draws; o.tris += h.meter.tris; o.halls[h.id] = { draws: h.meter.draws, tris: Math.round(h.meter.tris), verts: h.meter.verts, inst: h.meter.inst, dropped: h.meter.dropped, why: h.meter.why, ms: Math.round(h.meter.ms) }; }
    }
    return o;
  }
  dispose() {
    const w = this.game && this.game.world;
    if (w && Array.isArray(w.listeners)) { const i = w.listeners.indexOf(this._edit); if (i >= 0) w.listeners.splice(i, 1); }
    for (const [id, H] of [...this.hives]) this._drop(id, H);
    this.job = null;
    if (this.group.parent) this.group.parent.remove(this.group);
  }
}

// The living hall (CLIENT 3.9; integration P-1, P-2; audit A5, 2 #5, 2 #10): what a v2 hive's plan, its levels and its
// growth draw beside its devices - one hub part (index.js) for every planned hive near the camera.
//
//   * Conduits: the plan's runs (veins and mains laid along walls, ceilings and the column) built once per plan into
//     per-deck merged geometry, grown as one organism with the part library's junctions - each run's sheath (a grown,
//     ribbed conduit: cartilage, flesh or chitin by its type) with vertebral collars, a glowing vein along its belly (the
//     vein shader: its type's colour and beads from aK, aT in metres from the run's root at the column), knots of bone
//     where runs meet, root flares where a run grows into the rock, bone clamps bracing the long stretches to the
//     ceiling, tendons bound round them, membrane webbing between the mains that climb the column side by side. Per deck:
//     at most 3 sheath draws (cartilage, flesh, chitin) + 1 vein draw; the line shafts turn (one mesh a straight stretch).
//   * The breath and the beat (the device manager's signals: the Lung's phase, the Heart's beat): every vein's strength
//     x (0.9 + 0.1 breath); a beat sends a front out along the veins from the column (2.5 m/s) - and the world's living
//     hall uniforms (world.js: uHiveBox, uHiveY, uHiveLive, uHivePw, uLive), each moved at most 0.02 a frame.
//   * Capsules in transit (hollow_capsule, integration 3.5): a capsule on the path between its two stations along the
//     trachea runs, moving with an ease-in-out velocity over its trip (4..25 s), an instanced car and an instanced band of
//     membrane swelling round the tube at it - the peristaltic bulge. A captive's own model is hidden while she rides.
//   * Sparks (the Ganglion trunk's orders): beads along the nerve runs from the dais end, at most 32 a deck, at a rate
//     that follows the Hollow at work on the deck; the lumen veins' beads come and go with their lines (levels).
//   * Tanks (P-2, audit 2 #5: live): the plan's six reserved bays filled - a flask of glass on a chitin plinth, clawed in
//     bone, its fluid at the hive's level of that stock (levels: water, sap, haem, gel, serum, resin), eased.
//   * Buds (P-1, audit A5): every growth slot not grown yet - a chitin burl ringed by crystalline shards, dormant until a
//     growth is queued there, thickening with its progress (gr) and cracking along glowing seams near the end; dropped
//     once its cell holds the grown device's anchor. Batched per deck.
//   * Plaques (audit 2 #10): at every doorway a passage meets a named room, a plate under the passage's ceiling with the
//     room's name in the glyph script and its translation line (a stair's also the deck it leads to).
//   * Pending moves (audit 2 #5, WP-17's moves message): women moved out of the world walk their legs on the player's
//     deck as stand-ins (the crowd's figures), along the halls (a path on the deck's floor), arriving when the server says.
//
// Fail soft (CLIENT 0.2 #5): a missing or junk plan, level, bud, move or effect draws nothing and throws nothing; every
// part of the frame runs in its own try/catch. The light rule (0.2 #2): every glow eased, beads small and slow.
import * as THREE from 'three';
import { conduit, sweep, rootFlare, boneKnot, tendonWrap, boneClamp, webbing, mergeX, withAttr, flask, capsule as carGeo, sac, cyl,
  latheX, seeded, toward, rawCol, collarAt } from './biomech.js';
import { APPLY, CONDUIT_TYPES, FLUIDS, makeMaterials, makeUniforms, deviceTextures } from './bmat.js';
import { Crowd, Figure, parseLook, crowdMaterial } from './standins.js';
import { glyphWord, GLYPH_GAP } from './panel_math.js';
import { deckAtY, junctions, inBox, DECK_NAMES } from './decks.js';

const TAU = Math.PI * 2;
const NEAR_R = 220;            // a hive's living hall, its conduits and its plaques are made within this of its extent
const FREE_R = 300;            // ... and let go beyond this (after FREE_T seconds)
const FREE_T = 20;
const BUILD_MS = 3;            // building a plan's geometry: at most this a frame (a run at least)
const DENSE = 0.5;             // a run's smooth path sampled every this many metres
const SUB = 12;                // a run's sheath made in stretches of at most this many metres (one build step each)
const CAPS = 8;                // capsules in transit at once
const SPARKS = 32;             // sparks a deck
const SPARK_V = 6;             // m/s
const FRONT_V = 2.5;           // the Heart's beat out along the veins, m/s
const WALKERS = 32;            // pending moves drawn walking at once
const TRIP_MIN = 4, TRIP_MAX = 25;
// what each run type is drawn as: the sheath's material, whether a vein of light runs along it, the radius used when
// the plan gives none (CLIENT 3.9), rings a metre, collars every so many metres
const TYPE = {
  trachea: { m: 'cart', core: false, r: 0.7, rmin: 0.7, ribs: 3, collar: 3.4, radial: 12 },
  haem: { m: 'cart', core: true, r: 0.12, ribs: 6, collar: 2.4 },
  plasma: { m: 'cart', core: true, r: 0.08, ribs: 6, collar: 2.6 },
  ichor: { m: 'cart', core: true, r: 0.07, ribs: 6, collar: 2.6 },
  sap: { m: 'cart', core: true, r: 0.14, ribs: 7, collar: 2.2 },
  water: { m: 'cart', core: true, r: 0.12, ribs: 4, collar: 2.8 },
  nerve: { m: 'cart', core: true, r: 0.5, ribs: 3, collar: 2.0 },
  heat: { m: 'flesh', core: true, r: 0.2, ribs: 2, collar: 3.0 },
  speak: { m: 'flesh', core: true, r: 0.05, ribs: 5, collar: 2.6 },
  optic: { m: 'chitin', core: true, r: 0.05, ribs: 8, collar: 3.0 },
  power: { m: 'chitin', core: true, r: 0.08, ribs: 4, collar: 2.4 },
  shaft: { m: 'bone', core: false, r: 0.18, ribs: 0, collar: 0 },
};
const SHEATHS = ['cart', 'flesh', 'chitin'];
// the tanks' fluids by the plan's tank kind, and the levels message's key for each (P-2)
const TANK_LEVEL = { cistern: 'water', sap: 'sap', haem: 'haem', gel: 'gel', serum: 'serum', resin: 'resin' };
const RESIN = [[0.3, 0.16, 0.04], [0.72, 0.42, 0.1], [1, 0.82, 0.45], 0.18];       // (an amber resin: FLUIDS has none)
const fluidOf = (kind) => (kind === 'cistern' ? FLUIDS.water : kind === 'resin' ? RESIN : FLUIDS[kind] || FLUIDS.serum);
// which levels key wakes each vein type's beads (a line standing still shows a dim, still vein)
const BEADS_BY = { haem: 'haem', sap: 'sap', water: 'water', plasma: 'serum', heat: 'pw', power: 'pw' };
// the levels' stocks by index (a hive's levels are kept in typed arrays: st[i] its value, kn[i] whether a message named it)
const STOCKS = ['tq', 'sap', 'water', 'pneuma', 'haem', 'gel', 'serum', 'resin'];
const STOCK_I = Object.fromEntries(STOCKS.map((k, i) => [k, i]));
// (a scratch number handed to pathAtI: a frame passes no number to a call, which would box it)
const _S = new Float64Array(2);

const fin = (v) => typeof v === 'number' && v - v === 0;
const num = (v, d) => (fin(v) ? v : d);
const c01 = (v) => (fin(v) ? (v < 0 ? 0 : v > 1 ? 1 : v) : 0);
const sstep = (a, b, x) => { const t = c01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
// the capsule's ease: zero velocity at both ends, monotone between (smootherstep), u = time / trip
export const ease = (u) => { const t = u <= 0 ? 0 : u >= 1 ? 1 : u; return t * t * t * (t * (t * 6 - 15) + 10); };
const _v0 = new THREE.Vector3(), _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3();
const _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _s = new THREE.Vector3(), _col = new THREE.Color();
const _up = new THREE.Vector3(0, 1, 0), _zf = new THREE.Vector3(0, 0, 1);

// ------------------------------------------------------------------------------------------------- polylines
// a smooth path through a run's points (as the sheath's sweep draws it: centripetal Catmull-Rom), sampled every DENSE
// metres: {pts: Float32Array xyz, cum: Float32Array (metres from the first), n, len}
export function densePath(pts) {
  const P = [];
  for (const p of pts) if (Array.isArray(p) && fin(p[0]) && fin(p[1]) && fin(p[2])) { const l = P[P.length - 1]; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]) > 1e-3) P.push(p); }
  if (P.length < 2) return null;
  const curve = new THREE.CatmullRomCurve3(P.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
  const L = curve.getLength(), n = Math.max(2, Math.ceil(L / DENSE) + 1);
  const out = new Float32Array(n * 3), cum = new Float32Array(n);
  const v = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    curve.getPointAt(i / (n - 1), v);
    out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = v.z;
    if (i) cum[i] = cum[i - 1] + Math.hypot(v.x - out[i * 3 - 3], v.y - out[i * 3 - 2], v.z - out[i * 3 - 1]);
  }
  return { pts: out, cum, n, len: cum[n - 1] };
}
// the point (and the unit tangent, when T is given) at s metres along a dense path; i0: where to start looking (a hint)
export function pathAt(D, s, out, T, i0 = 0) {
  _S[1] = s;
  return pathAtI(D, _S, 1, out, T, i0);
}
// (the same with its metres read from arr[k]: the frame's way, which hands no number to a call - a number handed on is
// boxed)
export function pathAtI(D, arr, k, out, T, i0) {
  const c = D.cum, n = D.n, p = D.pts;
  let s = arr[k];
  if (!(s > 0)) s = 0; else if (s > D.len) s = D.len;
  let i = i0 > 0 && i0 < n - 1 && c[i0] <= s ? i0 : 0;
  while (i < n - 2 && c[i + 1] < s) i++;
  const seg = c[i + 1] - c[i], u = seg > 1e-9 ? (s - c[i]) / seg : 0, a = i * 3, b = a + 3;
  out.set(p[a] + (p[b] - p[a]) * u, p[a + 1] + (p[b + 1] - p[a + 1]) * u, p[a + 2] + (p[b + 2] - p[a + 2]) * u);
  if (T) { T.set(p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]); const l = T.length(); if (l > 1e-9) T.multiplyScalar(1 / l); else T.set(0, 1, 0); }
  return i;
}
// (a matrix written outright into an instancer's array at o: point p, turn q, scale sc - objects handed on, no number)
function composeInto(a, o, p, q, sc) {
  const x = q.x, y = q.y, z = q.z, w = q.w, x2 = x + x, y2 = y + y, z2 = z + z;
  const xx = x * x2, xy = x * y2, xz = x * z2, yy = y * y2, yz = y * z2, zz = z * z2, wx = w * x2, wy = w * y2, wz = w * z2;
  const sx = sc.x, sy = sc.y, sz = sc.z;
  a[o] = (1 - (yy + zz)) * sx; a[o + 1] = (xy + wz) * sx; a[o + 2] = (xz - wy) * sx; a[o + 3] = 0;
  a[o + 4] = (xy - wz) * sy; a[o + 5] = (1 - (xx + zz)) * sy; a[o + 6] = (yz + wx) * sy; a[o + 7] = 0;
  a[o + 8] = (xz + wy) * sz; a[o + 9] = (yz - wx) * sz; a[o + 10] = (1 - (xx + yy)) * sz; a[o + 11] = 0;
  a[o + 12] = p.x; a[o + 13] = p.y; a[o + 14] = p.z; a[o + 15] = 1;
}
// (deckAtY for a point's object {y}: the frame's way, which hands no number to the call)
function deckAtV(P, v) {
  const y = v.y;
  if (!P || !fin(y)) return -1;
  if (y >= P.bound[0]) return 0;
  const D = P.decks;
  for (let i = 0; i < D.length; i++) if (y >= P.bound[D[i].id]) return D[i].id;
  return D.length ? D[D.length - 1].id : 0;
}
const ptArr = (D, i) => [D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2]];

// A dense path cut into its pieces on each deck: [{deck, s0, s1, pts: [[x, y, z]...]}], a cut put exactly where the path
// crosses a deck's bound (so the pieces meet)
export function deckPieces(P, D) {
  const out = [];
  let cur = null;
  for (let i = 0; i < D.n; i++) {
    const p = ptArr(D, i), d = deckAtY(P, p[1]);
    if (cur && d !== cur.deck) {
      // the crossing between the last point and this one: at the bound between the two decks
      const q = cur.pts[cur.pts.length - 1];
      // (the surface's bound when either is the surface, else the lower bound of the upper deck - the smaller id)
      const by = d === 0 || cur.deck === 0 ? P.bound[0] : P.bound[Math.min(d, cur.deck)];
      const yb = fin(by) ? by : (q[1] + p[1]) / 2, t = Math.abs(p[1] - q[1]) > 1e-6 ? c01((yb - q[1]) / (p[1] - q[1])) : 0.5;
      const x = [q[0] + (p[0] - q[0]) * t, yb, q[2] + (p[2] - q[2]) * t], sx = D.cum[i - 1] + (D.cum[i] - D.cum[i - 1]) * t;
      cur.pts.push(x); cur.s1 = sx;
      out.push(cur);
      cur = { deck: d, s0: sx, s1: sx, pts: [x] };
    }
    if (!cur) cur = { deck: d, s0: D.cum[i], s1: D.cum[i], pts: [] };
    cur.pts.push(p); cur.s1 = D.cum[i];
  }
  if (cur) out.push(cur);
  return out.filter((pc) => pc.pts.length >= 2 && pc.s1 - pc.s0 > 0.05);
}

// a deck piece in stretches of at most len metres (each its own sheath: one build step), consecutive stretches sharing
// their joint point
export function subPieces(pc, len) {
  const out = [], P = pc.pts;
  let cur = { deck: pc.deck, s0: pc.s0, s1: pc.s0, pts: [P[0]] }, acc = 0;
  for (let i = 1; i < P.length; i++) {
    const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]);
    acc += d; cur.pts.push(P[i]); cur.s1 = cur.s0 + acc;
    if (acc >= len && i < P.length - 2) { out.push(cur); cur = { deck: pc.deck, s0: cur.s1, s1: cur.s1, pts: [P[i]] }; acc = 0; }
  }
  if (cur.pts.length >= 2) out.push(cur);
  return out;
}

// ------------------------------------------------------------------------------------------------- one hive's network
// Everything drawn for one plan: its geometry made in steps (build: a generator, a run a step), its meshes per deck,
// its trachea graph (capsules), its nerve runs (sparks), its tanks, buds and plaques.
class HiveNet {
  constructor(C, P) {
    this.C = C; this.P = P; this.id = P.id;
    this._anchT = 0.25;                            // (till the buds' next look for their anchors)
    this.group = new THREE.Group();
    this.group.name = 'hollow-conduits:' + P.id;
    this.deckG = [0, 1, 2, 3].map((d) => { const g = new THREE.Group(); g.name = 'deck' + d; this.group.add(g); return g; });
    this.acc = [0, 1, 2, 3].map(() => ({ cart: [], flesh: [], chitin: [], core: [], glassB: [], shaft: [] }));
    this.meshes = [0, 1, 2, 3].map(() => []);     // per deck: the deck's static draws (sheaths, veins, glass)
    this.coreDv = [0, 1, 2, 3].map(() => null);    // per deck: its vein mesh's uniforms (uI, the front)
    this.litDv = [0, 1, 2, 3].map(() => null);     // per deck: its lit meshes' uniforms (uLL: the light, the power)
    this.front = [0, 1, 2, 3].map(() => ({ s: -1e3, k: 0, want: 0, next: false }));
    this.runs = [];                                // {id, type, k, D (dense), root (0/1: which end is at the column), r, pieces}
    this.byRun = new Map();
    this.shafts = [];                              // {mesh, a: [x, y, z], axis: Vector3, ang}
    this.tanks = [];                               // {t, deck, dv, mesh, level, want}
    this.buds = new Map();                         // id -> {b, deck, gr, crack, glow, seed}
    this.budMesh = null;                           // per deck {burl, shard, glow} InstancedMeshes
    this.plaques = [];
    this.sparkMesh = [null, null, null, null];
    this.spark = null;
    this.built = false;
    this.step = this._build();
    this.far = 0;
    this.err = null;
    C.group.add(this.group);
  }

  // ---------------------------------------------------------------------------------------------- building
  // the plan's geometry, a step at a time: each run (sheath, collars, vein, its pieces per deck), the junctions, the
  // tanks, the plaques; then the meshes. The caller gives it a few milliseconds a frame.
  *_build() {
    const P = this.P;
    const col = P.wells.find((w) => w.id === 'column');
    const axis = col ? [(col.box[0] + col.box[3] + 1) / 2, (col.box[2] + col.box[5] + 1) / 2] : null;
    for (const r of P.runs) {
      const T = TYPE[r.type];
      if (!T) continue;
      const D = densePath(r.pts);
      if (!D || D.len < 0.3) continue;
      // the root: the end at the column (where the Heart's beat comes from), else the first point
      let root = 0;
      if (axis) {
        const a = Math.hypot(D.pts[0] - axis[0], D.pts[2] - axis[1]), b = Math.hypot(D.pts[D.n * 3 - 3] - axis[0], D.pts[D.n * 3 - 1] - axis[1]);
        if (b + 0.5 < a && b < 14) root = 1;
      }
      const rad = Math.max(T.rmin || 0.04, Math.min(1.2, num(r.r, T.r) || T.r));
      const run = { id: r.id, type: r.type, k: Math.max(0, CONDUIT_TYPES.indexOf(r.type)), D, root, r: rad, pieces: deckPieces(P, D) };
      this.runs.push(run); this.byRun.set(r.id, run);
      // (a piece in stretches of at most SUB m - each its own step: no frame carries a long run)
      for (const pc of run.pieces) {
        if (run.type === 'shaft') { this._shaft(run, pc); yield; continue; }
        const subs = subPieces(pc, SUB);
        for (let i = 0; i < subs.length; i++) { this._piece(run, subs[i], T, i > 0); yield; }
      }
    }
    const knots = [];
    for (const run of this.runs) { this._ends(run, knots); yield; }
    for (const run of this.runs) yield* this._clamps(run);
    this._webs();
    yield;
    for (const t of P.tanks) { this._tank(t); yield; }
    this._plaques();
    yield;
    for (let d = 0; d < 4; d++) { this._finishDeck(d); yield; }
    this._finish();
  }

  // a stretch of a run's piece on one deck: its sheath and collars, a collar over the seam where it meets the stretch
  // before it (joint), the vein along its belly
  _piece(run, pc, T, joint) {
    const A = this.acc[pc.deck < 0 ? 0 : pc.deck], seed = hashStr(run.id) + Math.round(pc.s0 * 10);
    const q = run.r > 0.4 ? 0.6 : 0.5;
    const c = conduit(pc.pts, run.r, { q, ribs: T.ribs, ribAmp: run.type === 'trachea' ? 0.16 : 0.2, collarEvery: T.collar, radial: T.radial || 8,
      seed, jitter: 0.35, bulge: run.type === 'heat' ? 0.28 : 0.18, flare: [0, 0] });
    A[T.m].push(c.sheath);
    if (c.collars) A.chitin.push(c.collars);
    if (joint) A.chitin.push(withAttr(collarAt(pc.pts, 0, run.r * 0.98, { q, seed: seed + 1, aK: 0 }), 'aR', 0));   // (the run's own collars' size)
    if (!T.core) return;
    // the vein: a thin glowing vessel along the sheath's belly (or its outer side where the run climbs), aT the metres
    // from the run's root at the column
    const off = [], n = pc.pts.length;
    for (let i = 0; i < n; i++) {
      const p = pc.pts[i], a = pc.pts[Math.max(0, i - 1)], b = pc.pts[Math.min(n - 1, i + 1)];
      _v0.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize();
      _v1.set(0, -1, 0).addScaledVector(_v0, _v0.y);              // down, off the tangent
      if (_v1.lengthSq() < 0.05) _v1.set(1, 0, 0).addScaledVector(_v0, -_v0.x);
      _v1.normalize().multiplyScalar(run.r * 1.03);
      off.push([p[0] + _v1.x, p[1] + _v1.y, p[2] + _v1.z]);
    }
    const g = sweep(off, Math.max(0.022, run.r * 0.2), { aT: 'metres', aK: run.k, radial: 5, segs: 2.5, maxSegs: 600 });
    const at = g.attributes.aT;
    if (at) for (let i = 0; i < at.count; i++) { const s = pc.s0 + at.array[i]; at.array[i] = run.root ? Math.max(0, run.D.len - s) : s; }
    A.core.push(g);
  }

  // a line shaft's straight stretches: each a bone rod knuckled every 0.8 m that turns about its own axis (one mesh each)
  _shaft(run, pc) {
    const pts = pc.pts, A = this.acc[pc.deck < 0 ? 0 : pc.deck];
    // straight stretches: where the path's direction changes by more than 0.2 rad, a new one begins (a knot at the bend)
    let i0 = 0;
    const dir = (i) => _v0.set(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2]).normalize();
    for (let i = 1; i <= pts.length - 1; i++) {
      let bend = i === pts.length - 1;
      if (!bend) { const a = dir(i - 1).clone(), b = dir(i); bend = a.dot(b) < 0.98; }
      if (!bend) continue;
      const a = pts[i0], b = pts[i], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      if (L > 0.6) {
        const r = run.r, knob = [];
        for (let k = 0; k * 0.8 <= L; k++) knob.push(withAttr(withAttr(withAttr(cyl(r * 1.35, r * 1.35, 0.12, 8, [0, k * 0.8, 0], [0, 0, 0]), 'aT', 0), 'aW', 0), 'aK', 0));
        const rod = mergeX([withAttr(withAttr(withAttr(cyl(r, r, L, 8, [0, L / 2, 0], [0, 0, 0], true), 'aT', 0), 'aW', 0), 'aK', 0), ...knob]);
        A.shaft.push({ geo: rod, a: a.slice(), axis: new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), deck: pc.deck });
      }
      if (i < pts.length - 1) A.chitin.push(withAttr(boneKnot(pts[i], run.r * 2.1, { seed: i + 7, q: 0.5 }), 'aR', 0));
      i0 = i;
    }
  }

  // the network grown together: a knot of bone where a run's end meets another run, a root flare where it ends in the
  // rock (a riser up into the ceiling first for a run that ends level)
  _ends(run, knots) {
    const runs = this.runs, P = this.P, D = run.D, T = TYPE[run.type];
    const deckOf = (p) => { const d = deckAtY(P, p[1]); return d < 0 ? 0 : d; };
    for (const end of [0, D.n - 1]) {
      const p = ptArr(D, end);
      let meet = null;
      for (const o of runs) {
        if (o === run) continue;
        for (let i = 0; i < o.D.n; i++) {
          const dx = o.D.pts[i * 3] - p[0], dy = o.D.pts[i * 3 + 1] - p[1], dz = o.D.pts[i * 3 + 2] - p[2];
          if (dx * dx + dy * dy + dz * dz < 1.44) { meet = o; break; }
        }
        if (meet) break;
      }
      if (meet) {
        if (!knots.some((k) => Math.hypot(k[0] - p[0], k[1] - p[1], k[2] - p[2]) < 1.0)) {
          knots.push(p);
          this.acc[deckOf(p)].chitin.push(withAttr(boneKnot(p, Math.max(run.r, meet.r) * 1.7, { seed: knots.length * 13, q: 0.5 }), 'aR', 0));
        }
        continue;
      }
      if (run.type === 'shaft') continue;
      pathAt(D, end ? D.len : 0, _v0, _v1);
      const A = this.acc[deckOf(p)];
      if (Math.abs(_v1.y) < 0.7) {
        const top = [p[0], p[1] + 1.6, p[2]];
        const rs = conduit([p, [p[0], p[1] + 0.8, p[2]], top], run.r, { q: 0.5, ribs: T.ribs || 4, collarEvery: 0, radial: 8, seed: knots.length + 3 });
        A[T.m === 'bone' ? 'chitin' : T.m].push(rs.sheath);
        A.chitin.push(withAttr(rootFlare([p[0], p[1] + 1.55, p[2]], [0, -1, 0], run.r, { q: 0.6, seed: hashStr(run.id) + end, roots: 4 }), 'aR', 0));
      } else {
        const sg = end ? 1 : -1;
        A.chitin.push(withAttr(rootFlare(p, [-_v1.x * sg, -_v1.y * sg, -_v1.z * sg], run.r, { q: 0.6, seed: hashStr(run.id) + end, roots: 4 }), 'aR', 0));
      }
    }
  }
  // the level stretches: a clamp of bone every ~7 m braced up into the ceiling, a tendon bound round between every other
  // pair (a step every four clamps)
  *_clamps(run) {
    if (run.type === 'shaft') return;
    const D = run.D;
    let n0 = 0;
    for (const pc of run.pieces) {
      const L = pc.s1 - pc.s0, n = Math.floor(L / 7);
      for (let k = 1; k <= n; k++) {
        const t = k / (n + 1), s = pc.s0 + t * L;
        pathAt(D, s, _v0, _v1);
        if (Math.abs(_v1.y) > 0.3) continue;
        const A = this.acc[pc.deck < 0 ? 0 : pc.deck];
        A.chitin.push(withAttr(boneClamp(pc.pts, t, run.r * 1.05, { to: [_v0.x, _v0.y + 1.6, _v0.z], q: 0.6, seed: k + 5 }), 'aR', 0));
        if (k % 2 === 0 && t + 0.6 / L < 1) A.flesh.push(withAttr(tendonWrap(pc.pts, t + 0.35 / L, Math.min(0.99, t + 1.2 / L), run.r * 1.02, { turns: 4, q: 0.6, aK: 0 }), 'aR', 0));
        if (++n0 % 4 === 0) yield;
      }
    }
    yield;
  }
  // webbing: two runs climbing the column side by side (vertical stretches within 2.6 m, 2 m of height in common)
  _webs() {
    const runs = this.runs;
    const vert = [];
    for (const run of runs) {
      const D = run.D;
      let i0 = -1;
      for (let i = 0; i < D.n - 1; i++) {
        const dy = Math.abs(D.pts[i * 3 + 4] - D.pts[i * 3 + 1]), d = Math.hypot(D.pts[i * 3 + 3] - D.pts[i * 3], dy, D.pts[i * 3 + 5] - D.pts[i * 3 + 2]);
        const up = d > 1e-6 && dy / d > 0.92;
        if (up && i0 < 0) i0 = i;
        if ((!up || i === D.n - 2) && i0 >= 0) {
          const i1 = up ? i + 1 : i;
          if (i1 > i0 && Math.abs(D.pts[i1 * 3 + 1] - D.pts[i0 * 3 + 1]) > 2) vert.push({ run, a: ptArr(D, i0), b: ptArr(D, i1) });
          i0 = -1;
        }
      }
    }
    for (let i = 0; i < vert.length; i++) for (let j = i + 1; j < vert.length; j++) {
      const A = vert[i], B = vert[j];
      if (A.run === B.run) continue;
      const lo = Math.max(Math.min(A.a[1], A.b[1]), Math.min(B.a[1], B.b[1])), hi = Math.min(Math.max(A.a[1], A.b[1]), Math.max(B.a[1], B.b[1]));
      if (hi - lo < 2) continue;
      const ax = (A.a[0] + A.b[0]) / 2, az = (A.a[2] + A.b[2]) / 2, bx = (B.a[0] + B.b[0]) / 2, bz = (B.a[2] + B.b[2]) / 2, dist = Math.hypot(ax - bx, az - bz);
      if (dist > 2.6 || dist < 0.3) continue;
      const ex = (bx - ax) / dist, ez = (bz - az) / dist;
      const pa = [[ax + ex * A.run.r, hi - 0.3, az + ez * A.run.r], [ax + ex * A.run.r, lo + 0.3, az + ez * A.run.r]];
      const pb = [[bx - ex * B.run.r, hi - 0.3, bz - ez * B.run.r], [bx - ex * B.run.r, lo + 0.3, bz - ez * B.run.r]];
      const d = deckAtY(this.P, (hi + lo) / 2);
      this.acc[d < 0 ? 0 : d].flesh.push(withAttr(webbing(pa, pb, { sag: 0.12, sagDir: [0, 0, 0], ties: Math.max(1, Math.round((hi - lo) / 3)), nu: 10, nv: 4, q: 0.6 }), 'aR', 0));
    }
  }

  // a tank: a flask of glass on a chitin plinth in its bay, clawed in bone, its fluid its own mesh (the level from levels)
  _tank(t) {
    const b = t.box, x = (b[0] + b[3] + 1) / 2, y = b[1], z = (b[2] + b[5] + 1) / 2;
    const wx = b[3] + 1 - b[0], wz = b[5] + 1 - b[2], hgt = b[4] + 1 - b[1];
    const R = Math.max(0.3, Math.min(wx, wz) * 0.36), H = Math.max(1.0, hgt - 0.75);
    const F = flask({ h: H, r: R, neck: 0.34, lean: 0.03, lobes: 4, lobeAmp: 0.08, rings: 4, claws: 4, tubes: 2, fill: 0.92, seed: hashStr(t.id), q: 0.6 });
    const plinth = 0.28, d = t.deck < 0 ? 0 : t.deck, A = this.acc[d];
    const mv = (g) => { g.translate(x, y + plinth, z); return g; };
    A.glassB.push(mv(F.glass));
    A.chitin.push(withAttr(mv(F.claws), 'aR', 0));
    if (F.cap) A.chitin.push(withAttr(mv(F.cap), 'aR', 0));
    if (F.tubes) A.cart.push(withAttr(mv(F.tubes), 'aR', 0));
    A.chitin.push(withAttr(withAttr(withAttr(withAttr(latheX([[0, 0], [R * 1.5, 0], [R * 1.62, plinth * 0.35], [R * 1.42, plinth * 0.8], [R * 1.1, plinth], [0, plinth]], { seg: 20, q: 1 }).translate(x, y, z), 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0));
    // a feed from the sleeve's top up into the ceiling: the tank is one with the hall's veins
    const top = F.dims.top, p0 = [x + top[0], y + plinth + top[1], z + top[2]], ceil = y + hgt + 0.6;
    if (ceil > p0[1] + 0.3) {
      const fd = conduit([p0, [p0[0], (p0[1] + ceil) / 2, p0[2]], [p0[0], ceil, p0[2]]], R * 0.22, { q: 0.5, ribs: 7, collarEvery: 0.7, radial: 8, seed: hashStr(t.id) + 1 });
      A.cart.push(fd.sheath);
      if (fd.collars) A.chitin.push(fd.collars);
      A.chitin.push(withAttr(rootFlare([p0[0], ceil - 0.05, p0[2]], [0, -1, 0], R * 0.22, { q: 0.6, seed: hashStr(t.id) + 2, roots: 4 }), 'aR', 0));
    }
    const fl = fluidOf(t.kind), dv = { uLL: new THREE.Vector3(0, 0.7, 1), uC0: rawCol(...fl[0]), uC1: rawCol(...fl[1]), uC2: rawCol(...fl[2]), uLevel: 0, uSep: 0.35,
      uFlow: 0.25, uBub: 0.45, uI: fl[3] * 0.6, uMode: 2, uSeed: hashStr(t.id) % 97, uAlpha: 0.86 };
    this.tanks.push({ t, deck: d, geo: mv(F.fluid), dv, mesh: null, level: 0, want: 0, key: TANK_LEVEL[t.kind] || null, ki: TANK_LEVEL[t.kind] ? STOCK_I[TANK_LEVEL[t.kind]] : -1, known: false });
  }

  // the plaques: a plate under each doorway's lintel, the named room's word in the glyph script on it, and its
  // translation line (the room's name; a stair's also the deck it leads to) when the browser can paint one
  _plaques() {
    for (const j of junctions(this.P)) {
      const toks = glyphWord(j.key);
      if (j.other >= 0) { toks.push(GLYPH_GAP); for (const t of glyphWord('deck' + j.other)) toks.push(t); }
      const text = j.other >= 0 ? j.name + ' - ' + DECK_NAMES[j.other] : j.name;
      this.plaques.push({ j, toks: toks.slice(0, 10), text, deck: j.deck < 0 ? 0 : j.deck });
    }
  }

  // the meshes: every deck's merged sheaths, its vein, its glass; the tanks' fluids; the shafts; the buds' and the plaques'
  // instancers; the sparks' instancer
  _finishDeck(d) {
    const C = this.C, S = C.m;
    {
      const A = this.acc[d], G = this.deckG[d];
      const lit = this.litDv[d] = { uLL: new THREE.Vector3(0, 0.75, 1), uGlowC: rawCol(0.36, 1, 0.54), uGlowI: 0, uFloorY: -1e4 };
      for (const name of SHEATHS) {
        if (!A[name].length) continue;
        const g = mergeX(A[name].map(fixAttr));
        this.meshes[d].push(C.mesh(g, S[name], lit, G, name));
      }
      if (A.core.length) {
        const dv = this.coreDv[d] = { uColor: rawCol(0.4, 1, 0.6), uI: 0, uSpeed: 0.5, uSpacing: 2.5, uWidth: 0.3, uAmp: 0.3, uFront: -1e3, uFrontW: 0.4, uInner: 0, uTyped: 1 };
        this.meshes[d].push(C.mesh(mergeX(A.core), S.vein, dv, G, 'core'));
      }
      if (A.glassB.length) {
        const g = mergeX(A.glassB.map(fixAttr)), gl = { uLL: lit.uLL, uTint: rawCol(0.05, 0.12, 0.09), uAlpha: 0.22, uMistC: rawCol(0.6, 0.9, 0.7), uMist: 0.08, uEtch: 0.3 };
        const back = C.mesh(g, S.glassB, gl, G, 'glassB'), front = C.mesh(g, S.glassF, gl, G, 'glassF');
        back.renderOrder = 1; front.renderOrder = 3;
        this.meshes[d].push(back, front);
      }
      for (const sh of A.shaft) {
        const mesh = C.mesh(sh.geo, S.bone, lit, G, 'shaft');
        mesh.position.set(sh.a[0], sh.a[1], sh.a[2]);
        mesh.quaternion.setFromUnitVectors(_up, sh.axis);
        mesh.matrixAutoUpdate = true;
        this.shafts.push({ mesh, q0: mesh.quaternion.clone(), axis: sh.axis, ang: 0 });
      }
      this.acc[d] = null;
    }
  }
  _finish() {
    const C = this.C, S = C.m;
    for (const tk of this.tanks) {
      tk.mesh = C.mesh(tk.geo, S.fluid, tk.dv, this.deckG[tk.deck], 'fluid');
      tk.mesh.renderOrder = 2;
    }
    this._budsMake();
    this._plaquesMake();
    this._sparksMake();
    for (const b of this.P.buds) this.setBud(b.id, b.gr, b);
    this.built = true;
    this.step = null;
  }

  // ---------------------------------------------------------------------------------------------- the buds
  // one instancer a deck for each of the burls (chitin), the shards (crystal: six round each burl) and the seams' glow
  _budsMake() {
    const C = this.C, S = C.m, P = this.P, per = [0, 0, 0, 0];
    for (const b of P.buds) per[b.deck < 0 ? 0 : b.deck]++;
    const burlG = withAttr(sac({ r: [1, 0.78, 1], c: [0, 0.62, 0], lobes: [[0.9, 0.4, 0.28, 0.55], [1.7, 2.3, 0.24, 0.5], [2.4, 4.4, 0.3, 0.6], [0.4, 5.6, 0.2, 0.5]], stalk: 0, seg: 14, ring: 9, q: 1 }), 'aR', 0);
    const shardG = shardGeo();
    const glowG = new THREE.PlaneGeometry(1, 1);
    this.budMesh = [0, 1, 2, 3].map((d) => {
      const n = per[d];
      if (!n) return null;
      const G = this.deckG[d];
      const burl = C.inst(burlG, S.chitin, this.litDv[d], n, G, false);
      const shard = C.inst(shardG, S.cryst, { uLL: this.litDv[d].uLL, uColor: rawCol(0.55, 0.85, 0.7), uI: 0.12 }, n * 6, G, true);
      const glow = C.inst(glowG, S.glowSoft, { uColor: rawCol(0.36, 1, 0.54), uI: 1 }, n, G, true);
      return { burl, shard, glow, n: 0, list: [] };
    });
  }
  // a bud's progress (the plan's buds, a bud message): kept, its look eased toward it in the frame
  setBud(id, gr, b0) {
    let b = this.buds.get(id);
    if (!b) {
      const src = b0 || this.P.buds.find((x) => x.id === id);
      if (!src || !this.budMesh) return false;
      const d = src.deck < 0 ? 0 : src.deck, M = this.budMesh[d];
      if (!M || M.n >= M.burl.count) return false;
      const yaw = -(src.f & 3) * Math.PI / 2, back = 0.32;
      b = { b: src, deck: d, slot: M.n++, gr: 0.5, shown: 0.5, crack: 0.5, glow: 0.5, seed: hashStr(src.id),
        x: src.a[0] + 0.5 + Math.sin(yaw) * back, y: src.a[1], z: src.a[2] + 0.5 + Math.cos(yaw) * back, yaw, gone: false, fresh0: true, rnd: null };
      b.gr = c01(gr); b.shown = b.gr; b.crack = 0; b.glow = 0;    // (made 0.5 first: the record's number slots are doubles)
      const R = seeded(b.seed);
      b.rnd = new Float32Array(19);                         // (its draws, made once: a frame that moves it makes nothing)
      for (let k = 0; k < 19; k++) b.rnd[k] = R();
      M.list.push(b);
      this.buds.set(id, b);
    }
    b.gr = c01(gr);
    return true;
  }
  _budsFrame() {
    if (!this.budMesh) return;
    const dt = this.C._dt;
    // (the anchors looked for twice a second: a world's cell read makes its chunk's key)
    this._anchT -= dt;
    const look = this._anchT <= 0;
    if (look) this._anchT = 0.5;
    const w = look && this.C.game ? this.C.game.world : null;
    for (let d = 0; d < 4; d++) {
      const M = this.budMesh[d];
      if (!M) continue;
      let dirty = false;
      for (let i = 0; i < M.list.length; i++) {
        const b = M.list[i];
        // its cell now holds a device's anchor (the grown device): the bud is gone
        if (!b.gone && w && w.get && this.C.isAnchor(w.get(b.b.a[0], b.b.a[1], b.b.a[2]))) b.gone = true;
        // (worked out here, no call: shown eased toward gr, the crack a smoothstep from 0.82, the glow toward it 0.04 a frame)
        // (on: 0 or 1, multiplied in - a number chosen by ?: against a constant can be boxed)
        const on = b.gone ? 0 : 1;
        const was = b.shown, wc = b.crack, wg = b.glow;
        const dv = b.gr * on - b.shown, lo = -0.4 * dt, hi = 0.25 * dt;
        b.shown += Math.max(lo, Math.min(hi, dv));
        const cu = Math.max(0, Math.min(1, (b.shown - 0.82) / 0.18));
        b.crack = on * cu * cu * (3 - 2 * cu);
        b.glow += Math.max(-0.04, Math.min(0.04, 0.85 * b.crack * on - b.glow));
        if (b.shown === was && b.crack === wc && b.glow === wg && !b.fresh0) continue;
        b.fresh0 = false;
        this._budSet(M, b);
        dirty = true;
      }
      if (dirty) { M.burl.instanceMatrix.needsUpdate = true; M.shard.instanceMatrix.needsUpdate = true; M.glow.instanceMatrix.needsUpdate = true;
        if (M.shard.instanceColor) M.shard.instanceColor.needsUpdate = true; if (M.glow.instanceColor) M.glow.instanceColor.needsUpdate = true; }
    }
  }
  // one bud's instances: a dormant knot (0.2 m) thickening into a burl up to 0.8 m across, its shards growing from 0.12
  // to 0.85 m and leaning out along their seams as it cracks; a gone bud is scaled to nothing
  _budSet(M, b) {
    const g = b.gone && b.shown <= 0.001, sz = g ? 0 : 0.2 + 0.6 * b.shown, r = b.rnd;
    _q.setFromAxisAngle(_up, b.yaw + r[0] * TAU);
    _m.compose(_v0.set(b.x, b.y, b.z), _q, _s.set(sz * 0.55, sz * 0.62, sz * 0.55));
    M.burl.setMatrixAt(b.slot, _m);
    for (let k = 0; k < 6; k++) {
      const a = (k + r[1 + k * 3] * 0.5) / 6 * TAU, tilt = 0.35 + 0.25 * r[2 + k * 3] + 0.55 * b.crack, len = g ? 0 : (0.12 + 0.73 * b.shown) * (0.75 + 0.5 * r[3 + k * 3]);
      _v1.set(Math.cos(a), 0, Math.sin(a));
      _v2.crossVectors(_up, _v1).normalize();
      _q.setFromAxisAngle(_v2, tilt);
      const rx = sz * 0.36 * (1 + 0.25 * b.crack);
      _m.compose(_v0.set(b.x + _v1.x * rx, b.y + sz * 0.12, b.z + _v1.z * rx), _q, _s.set(len * 0.42, len, len * 0.42));
      M.shard.setMatrixAt(b.slot * 6 + k, _m);
      const sc = M.shard.instanceColor.array, os = (b.slot * 6 + k) * 3;
      sc[os] = 0.75 + 0.25 * b.crack; sc[os + 1] = 1; sc[os + 2] = 0.85;
    }
    // the seams' glow: a soft pool of the hive's green inside the cracking husk (eased: the light rule)
    _q.identity();
    _m.compose(_v0.set(b.x, b.y + sz * 0.5, b.z), _q, _s.set(sz * 1.3, sz * 1.3, sz * 1.3));
    M.glow.setMatrixAt(b.slot, _m);
    const gc = M.glow.instanceColor.array, og = b.slot * 3;
    gc[og] = b.glow; gc[og + 1] = b.glow; gc[og + 2] = b.glow;
  }

  // ---------------------------------------------------------------------------------------------- the plaques
  _plaquesMake() {
    const C = this.C, S = C.m, per = [0, 0, 0, 0], tok = [0, 0, 0, 0];
    for (const p of this.plaques) { per[p.deck]++; tok[p.deck] += p.toks.length; }
    const plateG = withAttr(withAttr(withAttr(withAttr(plateGeo(), 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0), glyphG = new THREE.PlaneGeometry(0.15, 0.15);
    this.plaqueMesh = [0, 1, 2, 3].map((d) => {
      if (!per[d]) return null;
      const G = this.deckG[d];
      const plate = C.inst(plateG, S.chitin, this.litDv[d], per[d], G, false);
      const glyph = C.inst(glyphG, S.glyph, { uColor: rawCol(0.36, 1, 0.54), uI: 0.9, uScroll: 0, uCells: 1, uTw: 0, uSeed: 0, uWordN: 0 }, tok[d], G, true);
      return { plate, glyph, np: 0, ng: 0, text: null };
    });
    for (const p of this.plaques) {
      const M = this.plaqueMesh[p.deck], j = p.j;
      const yaw = Math.atan2(j.dir[0], j.dir[1]);              // (the plate's face, +z, toward the passage)
      _q.setFromAxisAngle(_up, yaw);
      _m.compose(_v0.set(j.at[0], j.at[1], j.at[2]), _q, _s.set(1, 1, 1));
      M.plate.setMatrixAt(M.np++, _m);
      // the glyphs in a row across its face, a little proud of it
      const n = p.toks.length, w = 0.17, x0 = -(n - 1) * w / 2;
      for (let i = 0; i < n; i++) {
        _v1.set(x0 + i * w, 0.04, 0.035).applyQuaternion(_q);
        _m.compose(_v0.set(j.at[0] + _v1.x, j.at[1] + _v1.y, j.at[2] + _v1.z), _q, _s.set(1, 1, 1));
        M.glyph.setMatrixAt(M.ng, _m);
        _col.setRGB(p.toks[i] / 255, 0.85, 0);
        M.glyph.setColorAt(M.ng++, _col);
      }
    }
    for (const M of this.plaqueMesh) if (M) { M.plate.count = M.np; M.glyph.count = M.ng; M.plate.instanceMatrix.needsUpdate = true; M.glyph.instanceMatrix.needsUpdate = true; if (M.glyph.instanceColor) M.glyph.instanceColor.needsUpdate = true; }
    this._labels();
  }
  // the translation lines: every plaque's name painted into one canvas (a row each), one quad under each plate (a deck's in
  // one mesh) - only where the browser can paint (never in Node: the glyphs say it alone there)
  _labels() {
    if (typeof document === 'undefined' || !this.plaques.length) return;
    const rows = this.plaques.length, RH = 32, W = 512, cv = document.createElement('canvas');
    cv.width = W; cv.height = Math.min(4096, rows * RH);
    const g = cv.getContext('2d');
    if (!g) return;
    g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, cv.width, cv.height);
    g.font = '22px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    this.plaques.forEach((p, i) => { if ((i + 1) * RH > cv.height) return; g.fillStyle = '#b9f5cc'; g.fillText(p.text, W / 2, i * RH + RH / 2, W - 16); });
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, color: 0xffffff });
    this.labelMat = mat;
    const byDeck = [[], [], [], []];
    this.plaques.forEach((p, i) => { if ((i + 1) * RH <= cv.height) byDeck[p.deck].push([p, i]); });
    for (let d = 0; d < 4; d++) {
      if (!byDeck[d].length) continue;
      const pos = [], uv = [], idx = [];
      for (const [p, i] of byDeck[d]) {
        const j = p.j, yaw = Math.atan2(j.dir[0], j.dir[1]), c = Math.cos(yaw), s = Math.sin(yaw), w2 = 0.62, h2 = 0.045, cy = j.at[1] - 0.13;
        const v0 = 1 - (i * RH) / cv.height, v1 = 1 - ((i + 1) * RH) / cv.height, base = pos.length / 3;
        for (const [lx, ly, u, v] of [[-w2, -h2, 0, v1], [w2, -h2, 1, v1], [w2, h2, 1, v0], [-w2, h2, 0, v0]]) {
          pos.push(j.at[0] + lx * c + 0.034 * s, cy + ly, j.at[2] - lx * s + 0.034 * c); uv.push(u, v);
        }
        idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.setIndex(idx);
      const mesh = new THREE.Mesh(geo, mat);
      mesh.name = 'plaque-lines';
      mesh.renderOrder = 4;
      this.deckG[d].add(mesh);
      this.meshes[d].push(mesh);
    }
  }

  // ---------------------------------------------------------------------------------------------- the sparks
  _sparksMake() {
    const nerve = this.runs.filter((r) => r.type === 'nerve');
    this.nerve = nerve;
    if (!nerve.length) return;
    const C = this.C, S = C.m, geo = new THREE.PlaneGeometry(0.3, 0.3);
    // state of every spark: run index, s, life (0 free)
    this.spark = { run: new Int16Array(SPARKS * 4), s: new Float32Array(SPARKS * 4), age: new Float32Array(SPARKS * 4), dir: new Int8Array(SPARKS * 4),
      n: new Int16Array(4), acc: 0 };
    for (let d = 1; d < 4; d++) {
      const M = C.inst(geo, S.glowSoft, { uColor: rawCol(0.91, 0.96, 1), uI: 1 }, SPARKS, this.deckG[d], true);
      M.count = 0;
      this.sparkMesh[d] = M;
    }
  }

  dispose() {
    this.group.traverse((o) => { if ((o.isMesh || o.isInstancedMesh) && o.geometry) o.geometry.dispose(); });
    if (this.labelMat) { if (this.labelMat.map) this.labelMat.map.dispose(); this.labelMat.dispose(); }
    if (this.group.parent) this.group.parent.remove(this.group);
    this.buds.clear();
  }
}

// a shard of the crystalline husk: a six-sided prism tapering to a point, its base at the origin, 1 long up +y
function shardGeo() {
  const g = mergeX([withAttr(withAttr(withAttr(withAttr(cyl(0.5, 0.42, 0.72, 6, [0, 0.36, 0], [0, 0, 0]), 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0),
    withAttr(withAttr(withAttr(withAttr(cyl(0, 0.5, 0.28, 6, [0, 0.86, 0], [0, 0, 0]), 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0)]);
  return g;
}
// a plaque: a carved chitin plate 1.4 m wide, its face +z, with a raised rim
function plateGeo() {
  const W = 0.72, H = 0.2, D = 0.03, pts = [];
  const face = new THREE.BoxGeometry(W * 2, H * 2, D);
  const rim = [new THREE.BoxGeometry(W * 2 + 0.06, 0.03, D * 1.6).translate(0, H + 0.015, 0.006), new THREE.BoxGeometry(W * 2 + 0.06, 0.03, D * 1.6).translate(0, -H - 0.015, 0.006),
    new THREE.BoxGeometry(0.03, H * 2, D * 1.6).translate(W + 0.015, 0, 0.006), new THREE.BoxGeometry(0.03, H * 2, D * 1.6).translate(-W - 0.015, 0, 0.006),
    new THREE.BoxGeometry(0.05, 0.36, 0.05).translate(-W * 0.7, H + 0.2, -0.01), new THREE.BoxGeometry(0.05, 0.36, 0.05).translate(W * 0.7, H + 0.2, -0.01)];
  pts.push(face, ...rim);
  return mergeX(pts);
}
// every attribute a lit mesh's merge reads present (aT aW aK aR: 0 where a part has none)
const fixAttr = (g) => withAttr(withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0);
function hashStr(s) { let h = 0x811c9dc5; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return h >>> 0; }

// ------------------------------------------------------------------------------------------------- the trachea graph
// The capsules' ways: the trachea runs' dense paths as one graph - its nodes every dense point, joined along each run and
// across where a run's end lies within 1.5 m of another run: to that run's nearest point, for EVERY such run (two
// branches that meet the Spine at one point join each other and the Spine both - the generator ends the Intake's and the
// Works' branches on the same point of the column). tripPath(net, from, to) -> a dense path between two stations (their
// run and metres along it) along the shortest way, or null.
export function graphOf(net) {
  if (net.graph) return net.graph;
  const runs = net.runs.filter((r) => r.type === 'trachea'), base = [], pts = [], rad = [];
  let n = 0;
  for (const r of runs) { base.push(n); for (let i = 0; i < r.D.n; i++) { pts.push(ptArr(r.D, i)); rad.push(radAt(r, r.D.cum[i])); } n += r.D.n; }
  const adj = Array.from({ length: n }, () => []);
  const link = (a, b) => { const w = Math.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1], pts[a][2] - pts[b][2]); adj[a].push(b, w); adj[b].push(a, w); };
  runs.forEach((r, k) => { for (let i = 0; i + 1 < r.D.n; i++) link(base[k] + i, base[k] + i + 1); });
  runs.forEach((r, k) => {
    for (const e of [0, r.D.n - 1]) {
      const a = base[k] + e;
      runs.forEach((o, m) => {
        if (m === k) return;
        let best = -1, bd = 2.25;
        for (let i = 0; i < o.D.n; i++) { const b = base[m] + i, dx = pts[b][0] - pts[a][0], dy = pts[b][1] - pts[a][1], dz = pts[b][2] - pts[a][2], d = dx * dx + dy * dy + dz * dz; if (d < bd) { bd = d; best = b; } }
        if (best >= 0) link(a, best);
      });
    }
  });
  net.graph = { runs, base, pts, adj, n, rad: Float32Array.from(rad) };
  return net.graph;
}
export function tripPath(net, from, to) {
  const G = graphOf(net), stOf = (dev) => net.P.stations.find((s) => s.dev === dev);
  const A = typeof from === 'string' ? stOf(from) : from, B = typeof to === 'string' ? stOf(to) : to;
  if (!A || !B) return null;
  const ra = G.runs.findIndex((r) => r.id === A.run), rb = G.runs.findIndex((r) => r.id === B.run);
  if (ra < 0 || rb < 0) return null;
  const na = G.base[ra] + nearestIdx(G.runs[ra].D, A.s), nb = G.base[rb] + nearestIdx(G.runs[rb].D, B.s);
  // Dijkstra (a few hundred nodes)
  const dist = new Float64Array(G.n).fill(Infinity), prev = new Int32Array(G.n).fill(-1), done = new Uint8Array(G.n);
  dist[na] = 0;
  for (;;) {
    let u = -1, du = Infinity;
    for (let i = 0; i < G.n; i++) if (!done[i] && dist[i] < du) { du = dist[i]; u = i; }
    if (u < 0 || u === nb) break;
    done[u] = 1;
    const e = G.adj[u];
    for (let k = 0; k < e.length; k += 2) { const v = e[k], d = du + e[k + 1]; if (d < dist[v]) { dist[v] = d; prev[v] = u; } }
  }
  if (!fin(dist[nb])) return null;
  const chain = [];
  for (let v = nb; v >= 0; v = prev[v]) chain.push(G.pts[v]);
  chain.reverse();
  if (chain.length < 2) chain.push([chain[0][0], chain[0][1] + 0.01, chain[0][2]]);
  const pts = new Float32Array(chain.length * 3), cum = new Float32Array(chain.length);
  chain.forEach((p, i) => { pts[i * 3] = p[0]; pts[i * 3 + 1] = p[1]; pts[i * 3 + 2] = p[2]; if (i) cum[i] = cum[i - 1] + Math.hypot(p[0] - chain[i - 1][0], p[1] - chain[i - 1][1], p[2] - chain[i - 1][2]); });
  return { pts, cum, n: chain.length, len: cum[chain.length - 1] };
}
// the tube's radius s metres along a run (a trachea's stretches each have their own, run.rads: [s0, s1, r, ...] as it was
// built), else the run's own
export function radAt(run, s) {
  const R = run && run.rads;
  if (R && R.length >= 3) { for (let i = 0; i + 2 < R.length; i += 3) if (s <= R[i + 1] + 1e-6) return R[i + 2]; return R[R.length - 1]; }
  return run && fin(run.r) ? run.r : TYPE.trachea.r;
}
// a path begun exactly at a point (a rerouted capsule's place now: it moves on from there, never jumping to a node)
function fromHere(path, p) {
  const d = Math.hypot(path.pts[0] - p.x, path.pts[1] - p.y, path.pts[2] - p.z);
  if (d < 1e-3) return path;
  const n = path.n + 1, pts = new Float32Array(n * 3), cum = new Float32Array(n);
  pts[0] = p.x; pts[1] = p.y; pts[2] = p.z; pts.set(path.pts, 3);
  for (let i = 1; i < n; i++) cum[i] = path.cum[i - 1] + d;
  return { pts, cum, n, len: cum[n - 1] };
}
const nearestIdx = (D, s) => { let i = 0; while (i < D.n - 1 && D.cum[i + 1] <= s) i++; return i < D.n - 1 && s - D.cum[i] > D.cum[i + 1] - s ? i + 1 : i; };

// ------------------------------------------------------------------------------------------------- the hub part
// (the distance across the land from a point to a plan's extent [x0, z0, x1, z1], its cells inclusive; nothing made)
function extDist(e, x, z) {
  const dx = x < e[0] ? e[0] - x : x > e[2] + 1 ? x - e[2] - 1 : 0, dz = z < e[1] ? e[1] - z : z > e[3] + 1 ? z - e[3] - 1 : 0;
  return Math.sqrt(dx * dx + dz * dz);
}

export class Conduits {
  constructor(game, hub, opts = {}) {
    this.game = game;
    this.hub = hub;
    const D = hub && hub.devices;
    this.U = opts.uniforms || (D && D.U) || makeUniforms();
    this.m = opts.materials || (D && D.S && D.S.m) || makeMaterials(this.U, deviceTextures());
    this.group = new THREE.Group();
    this.group.name = 'hollow-conduits';
    if (game && game.scene) game.scene.add(this.group);
    this.nets = new Map();             // hive id -> HiveNet (made when near)
    this.levels = new Map();           // hive id -> the last levels values {pw: [..3], tq, sap, water, pneuma, haem, gel, serum, resin}
    this.time = 0;
    this._errs = new Set();
    this.caps = [];                    // capsules in transit
    this.capMesh = null;
    this.walkers = new Map();          // nid -> walker
    this.walkCrowd = null;
    this.moves = new Map();            // hive id -> the last moves message's list (with the browser time it came)
    this.inTransit = new Set();        // nids riding a capsule now
    this.live = { box: [0, 0, 0, 0], y: [0, 0, 0, 0], on: 0, breath: 0, beat: 0, pw: [1, 1, 1], pwCam: 1, hive: null };
    this._anchor = null;
    this._prevBeat = 0.5; this._prevBeat = 0; this._fire = false;   // (a double slot from the start)
    this._tq = this.m.vein && this.m.vein.uniforms && this.m.vein.uniforms.uTq ? this.m.vein.uniforms.uTq.value : null;
    this._tq0 = this._tq ? this._tq.map((v) => v.z) : null;
    this._activity = [0, 0, 0, 0]; this._actT = 0;
    this._camL = [0.3, 0.6]; this._camLT = 0; this._capLL = new THREE.Vector3(0.3, 0.6, 1); this._dt = 0; this._now = 0; this._clkT = NaN; this._clkAt = NaN; this._clk0 = 0;   // (the world's light at the camera, read 4 times a second)
    this._live1 = new Set();           // (the walkers seen this frame: kept, cleared each frame)
  }

  _fail(where, e) {
    const k = where + ':' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k);
    if (typeof console !== 'undefined') console.warn('hollow conduits ' + where + ':', e);
  }
  get errors() { return [...this._errs]; }

  // ---------------------------------------------------------------------------------------------- meshes (the hub's way)
  mesh(geo, mat, dv, parent, name) {
    const m = new THREE.Mesh(geo, mat);
    m.userData.dv = dv; m.onBeforeRender = APPLY; m.name = name || '';
    m.matrixAutoUpdate = false; m.updateMatrix();
    if (parent) parent.add(m);
    return m;
  }
  inst(geo, mat, dv, n, parent, colors) {
    const m = new THREE.InstancedMesh(geo, mat, Math.max(1, n));
    m.userData.dv = dv; m.onBeforeRender = APPLY; m.frustumCulled = false;
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    m.instanceMatrix.array.fill(0);
    if (colors) { m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(Math.max(1, n) * 3), 3); m.instanceColor.setUsage(THREE.DynamicDrawUsage); }
    if (parent) parent.add(m);
    return m;
  }
  // a block id is a device's anchor (hdev_*): a bud whose cell holds one is gone
  isAnchor(id) {
    if (!this._anchor) {
      const reg = (this.game && this.game.reg && this.game.reg.blocks) || [];
      this._anchor = new Uint8Array(Math.max(1, reg.length));
      reg.forEach((b, i) => { if (b && typeof b.name === 'string' && b.name.startsWith('hdev_')) this._anchor[i] = 1; });
    }
    return id > 0 && id < this._anchor.length && this._anchor[id] === 1;
  }

  // ---------------------------------------------------------------------------------------------- messages
  onMsg(m) {
    if (!m || typeof m !== 'object') return;
    if (m.kind === 'plan') this.onPlan(m);
    else if (m.kind === 'levels') this.onLevels(m);
    else if (m.kind === 'bud') this.onBud(m);
    else if (m.kind === 'moves') this.onMoves(m);
  }
  // a plan (decks.js read it first): a hive's network made again when near
  onPlan(m) {
    const D = this.hub && this.hub.decks, P = D && D.plan ? D.plan(m.hive) : null;
    const old = this.nets.get(String(m.hive));
    if (old && (!P || old.P !== P)) { old.dispose(); this.nets.delete(String(m.hive)); }
  }
  // the hive-wide levels (P-2): kept per hive, each 0..1 (junk: left as it was)
  onLevels(m) {
    const id = typeof m.hive === 'string' || typeof m.hive === 'number' ? String(m.hive) : null;
    if (!id) return;
    const L = this.levels.get(id) || { pw: new Float64Array([1, 1, 1]), tq: 0, sap: 0, water: 0, pneuma: 0, haem: 0, gel: 0, serum: 0, resin: 0, known: {},
      st: new Float64Array(STOCKS.length), kn: new Uint8Array(STOCKS.length), bead: new Float64Array(CONDUIT_TYPES.length).fill(1) };
    if (Array.isArray(m.pw)) for (let i = 0; i < 3; i++) if (fin(m.pw[i])) L.pw[i] = c01(m.pw[i]);
    for (let i = 0; i < STOCKS.length; i++) { const k = STOCKS[i]; if (fin(m[k])) { L[k] = c01(m[k]); L.known[k] = 1; L.st[i] = L[k]; L.kn[i] = 1; } }
    // how much each vein type's line runs (its beads' strength): its stock, or the decks' power (heat and power lines)
    for (let k = 0; k < CONDUIT_TYPES.length; k++) {
      const by = BEADS_BY[CONDUIT_TYPES[k]];
      L.bead[k] = !by ? 1 : by === 'pw' ? (L.pw[0] + L.pw[1] + L.pw[2]) / 3 : (L.known[by] ? L[by] : 1);
    }
    this.levels.set(id, L);
  }
  // a growth's progress in a slot (P-1: every 0.05 step)
  onBud(m) {
    const net = this.nets.get(String(m.hive));
    const id = typeof m.id === 'string' ? m.id : null;
    if (!id || !fin(m.gr)) return;
    const D = this.hub && this.hub.decks, P = D && D.plan ? D.plan(m.hive) : null;
    if (P) { const b = P.buds.find((x) => x.id === id); if (b) b.gr = c01(m.gr); }      // (kept with the plan: a net made later starts there)
    if (net && net.built) net.setBud(id, m.gr);
  }
  // the pending moves on the player's deck (WP-17's background.moves_msg): each woman's legs, kept with the time it came
  onMoves(m) {
    const id = m.hive !== undefined && m.hive !== null ? String(m.hive) : null;
    if (!id) return;
    const list = [];
    for (const e of (Array.isArray(m.list) ? m.list : []).slice(0, 64)) {
      if (!e || (typeof e.nid !== 'string' && typeof e.nid !== 'number')) continue;
      const legs = [];
      for (const lg of (Array.isArray(e.legs) ? e.legs : []).slice(0, 16)) {
        if (!lg || !Array.isArray(lg.from) || !Array.isArray(lg.to) || !fin(lg.t0) || !fin(lg.t1) || lg.t1 < lg.t0) continue;
        const a = lg.from.slice(0, 3).map(Number), b = lg.to.slice(0, 3).map(Number);
        if (!a.every(fin) || !b.every(fin)) continue;
        legs.push({ a, b, t0: lg.t0, t1: lg.t1, deck: fin(lg.deck) ? lg.deck : -1 });
      }
      if (legs.length) list.push({ nid: String(e.nid), lk: typeof e.lk === 'string' ? e.lk : null, legs });
    }
    this.moves.set(id, { hive: id, list, at: this.time });
  }

  // ---------------------------------------------------------------------------------------------- effects
  onFx(m) {
    if (!m || typeof m.kind !== 'string') return;
    if (m.kind === 'hollow_capsule') this._capsule(m);
  }
  // a capsule's trip (integration 3.5 hollow_capsule {id, from, to, dur, cargo, nid}): on the way between the stations
  // along the trachea runs over dur (4..25) seconds; a trip of the same id again moves it (a reroute: from null - from
  // where it is now)
  _capsule(m) {
    const dur = typeof m.dur === 'number' ? m.dur : typeof m.dur === 'string' && m.dur.trim() ? Number(m.dur) : NaN;
    if (!fin(dur)) return;
    const id = m.id !== undefined && m.id !== null ? String(m.id) : (m.nid !== undefined && m.nid !== null ? 'nid:' + m.nid : null);
    if (!id || typeof m.to !== 'string') return;
    let net = null;
    for (const n of this.nets.values()) if (n.built && n.P.stations.some((s) => s.dev === m.to)) { net = n; break; }
    if (!net) return;
    const old = this.caps.find((c) => c.id === id);
    let path = null;
    if ((m.from === null || m.from === undefined) && old) {
      // a reroute: from the capsule's place now to the new station
      const G = graphOf(net), here = _v3, st = net.P.stations.find((s) => s.dev === m.to);
      capPos(old, this.time, here);
      let best = -1, bd = Infinity;
      for (let i = 0; i < G.n; i++) { const p = G.pts[i], d = (p[0] - here.x) ** 2 + (p[1] - here.y) ** 2 + (p[2] - here.z) ** 2; if (d < bd) { bd = d; best = i; } }
      if (best >= 0 && st) {
        let ri = 0; while (ri + 1 < G.runs.length && G.base[ri + 1] <= best) ri++;
        path = tripPath(net, { run: G.runs[ri].id, s: G.runs[ri].D.cum[best - G.base[ri]] }, st);
        if (path) path = fromHere(path, here);
      }
    } else if (typeof m.from === 'string') path = tripPath(net, m.from, m.to);
    if (!path) return;
    const c = old || { id, net, inst: -1 };
    c.path = path; c.t0 = this.time; c.dur = Math.min(TRIP_MAX, Math.max(TRIP_MIN, dur)); c.cargo = typeof m.cargo === 'string' ? m.cargo : 'goods';
    c.nid = m.nid !== undefined && m.nid !== null ? String(m.nid) : null; c.net = net; c.i = 0;
    if (!old) {
      if (this.caps.length >= CAPS) { const o = this.caps.shift(); if (o.nid) this.inTransit.delete(o.nid); }
      this.caps.push(c);
    }
    if (c.nid) this.inTransit.add(c.nid);
  }

  // ---------------------------------------------------------------------------------------------- the frame
  update(dt, camera) {
    const d0 = Math.min(0.1, Math.max(0, fin(dt) ? dt : 0));
    this.time += d0;
    const cam = camera && camera.position ? camera : (this.game && this.game.camera);
    const p = cam && cam.position;
    if (!p) return;
    const sig = this.hub && this.hub.devices && this.hub.devices.sig, b0 = sig && fin(sig.beat) ? sig.beat : 0;
    const beat = Math.max(0, Math.min(1, b0));
    this._fire = beat > 0.6 && this._prevBeat <= 0.6;          // (the Heart's beat rising: a front out along the veins)
    this._prevBeat = beat;
    this._camLT -= d0;
    this._dt = d0;                                             // (the parts read the step here: a number handed to a call is boxed)
    try { this._nets(p); } catch (e) { this._fail('nets', e); }
    try { this._live(p); } catch (e) { this._fail('living hall', e); }
    try { this._beads(); } catch (e) { this._fail('beads', e); }
    for (const net of this.nets.values()) {
      if (!net.built) continue;
      try { this._show(net, p); } catch (e) { this._fail('show', e); }
      try { net._budsFrame(); } catch (e) { this._fail('buds', e); }
      try { this._tanks(net); } catch (e) { this._fail('tanks', e); }
      try { this._sparks(net); } catch (e) { this._fail('sparks', e); }
      try { this._shafts(net); } catch (e) { this._fail('shafts', e); }
    }
    try { this._caps(); } catch (e) { this._fail('capsules', e); }
    try { this._walk(p); } catch (e) { this._fail('moves', e); }
  }

  // every planned hive near: its network made (a few milliseconds a frame), kept while near, let go when far
  _nets(p) {
    const dt = this._dt;
    const D = this.hub && this.hub.decks;
    if (!D || !D.list) return;
    let budget = BUILD_MS;
    for (const P of D.list) {
      const dist = extDist(P.ext, p.x, p.z);
      let net = this.nets.get(P.id);
      if (net && net.P !== P) { net.dispose(); this.nets.delete(P.id); net = null; }
      if (!net && dist <= NEAR_R) { net = new HiveNet(this, P); this.nets.set(P.id, net); }
      if (!net) continue;
      if (dist > FREE_R) { net.far += dt; if (net.far > FREE_T) { net.dispose(); this.nets.delete(P.id); continue; } } else net.far = 0;
      if (net.step && budget > 0) {
        const t0 = now();
        try { while (net.step && now() - t0 < budget) { if (net.step.next().done) net.step = null; } }
        catch (e) { this._fail('build ' + P.id, e); net.step = null; net.err = e; }
        budget -= now() - t0;
      }
    }
    for (const net of this.nets.values()) if (!D.plans.has(net.P.id)) { net.dispose(); this.nets.delete(net.P.id); }
  }
  // build every network near now, whatever it costs (tests, the tour)
  buildNow() {
    const D = this.hub && this.hub.decks;
    if (D && D.list) for (const P of D.list) if (!this.nets.has(P.id)) this.nets.set(P.id, new HiveNet(this, P));
    for (const net of this.nets.values()) while (net.step) { if (net.step.next().done) net.step = null; }
  }

  // a network's decks shown as the camera sees them (decks.js: seenIn), the light they stand in, the power, the breath and
  // the beat's front
  _show(net, p) {
    const dt = this._dt;
    const D = this.hub.decks, P = net.P, L = this.levels.get(P.id), sig = this.hub.devices && this.hub.devices.sig;
    const breath = sig ? c01(sig.breath) : 0;
    // a beat (the Heart's, rising past 0.6): a new front out along the veins (the one still running fades first)
    const fire = this._fire === true;
    for (let d = 0; d < 4; d++) {
      const G = net.deckG[d], on = !D || D.seenIn(P, d);
      if (G.visible !== on) G.visible = on;
      const lit = net.litDv[d];
      if (lit) {
        const pw = d >= 1 && L ? L.pw[d - 1] : 1;
        lit.uLL.z = toward(lit.uLL.z, pw, 0.02);
        if (D && D.cur === P && D.deck === d && this.game.world && this.game.world.lightAt) {
          if (this._camLT <= 0) { const W = this.game.world.lightAt(p.x, p.y, p.z); this._camL[0] = c01(W[0] / 15); this._camL[1] = c01(W[1] / 15); this._camLT = 0.25; }
          lit.uLL.x = toward(lit.uLL.x, this._camL[0], 0.02); lit.uLL.y = toward(lit.uLL.y, this._camL[1], 0.02);
        }
      }
      const dv = net.coreDv[d];
      if (!dv) continue;
      const pw = d >= 1 && L ? L.pw[d - 1] : 1;
      const want = (0.25 + 0.75 * sstep(0.05, 0.6, pw)) * (0.9 + 0.1 * breath) * 0.8;
      dv.uI = toward(dv.uI, on ? want : 0, 0.05);
      const F = net.front[d];
      if (fire) F.next = true;
      if (F.next) { F.k = toward(F.k, 0, 0.2); if (F.k === 0) { F.next = false; F.s = 0; F.want = 1; } }
      else if (F.s > -1e2) { F.s += FRONT_V * dt; F.k = toward(F.k, F.want, 0.2); if (F.s > 120) { F.want = 0; if (F.k === 0) F.s = -1e3; } }
      dv.uFront = F.s; dv.uInner = F.k;
    }
  }
  // the lumen veins' beads come with their lines: each type's bead contrast (the shared table's) x how much its line runs,
  // moved at most 0.02 a frame (the vein shader keeps the light rule over any of these)
  _beads() {
    const tq = this._tq, t0 = this._tq0;
    if (!tq || !t0) return;
    const D = this.hub && this.hub.decks, P = D && D.cur, L = P ? this.levels.get(P.id) : null;
    for (let k = 0; k < CONDUIT_TYPES.length && k < tq.length; k++) {
      const a = L ? L.bead[k] : 1;
      tq[k].z = toward(tq[k].z, t0[k] * (0.15 + 0.85 * c01(a)), 0.02);
    }
  }

  // the world's living hall (world.js): the nearest planned hive within 220 m - its box and heights, the breath, the beat,
  // the power of each deck - every value moved at most 0.02 a frame
  _live(p) {
    const w = this.game && this.game.world, sh = w && w.materials && w.materials.shared, D = this.hub && this.hub.decks, Lv = this.live;
    let best = null, bd = NEAR_R;
    if (D && D.list) for (const P of D.list) { const d = extDist(P.ext, p.x, p.z); if (d <= bd) { bd = d; best = P; } }
    const sig = this.hub && this.hub.devices && this.hub.devices.sig;
    if (best && best !== Lv.hive) {
      // a new hive: its box is set while the effect is off (the old one faded out first)
      if (Lv.on <= 0.001 || !Lv.hive) {
        Lv.hive = best;
        Lv.box[0] = best.ext[0]; Lv.box[1] = best.ext[1]; Lv.box[2] = best.ext[2] + 1; Lv.box[3] = best.ext[3] + 1;
        const b1 = best.byDeck[1], b2 = best.byDeck[2], b3 = best.byDeck[3];
        Lv.y[0] = best.low - 1; Lv.y[1] = best.surf - 2;
        Lv.y[2] = b1 && b2 ? best.bound[1] : -1e4; Lv.y[3] = b2 && b3 ? best.bound[2] : -1e4;
      }
    }
    const want = best && best === Lv.hive ? 1 : 0;
    Lv.on = toward(Lv.on, want, 0.02);
    Lv.breath = toward(Lv.breath, sig ? c01(sig.breath) : 0, 0.02);
    Lv.beat = toward(Lv.beat, sig ? c01(sig.beat) : 0, 0.02);
    const L = Lv.hive ? this.levels.get(Lv.hive.id) : null;
    for (let i = 0; i < 3; i++) Lv.pw[i] = toward(Lv.pw[i], L ? L.pw[i] : 1, 0.02);
    const cd = D && D.cur === Lv.hive ? D.deck : 0;
    Lv.pwCam = toward(Lv.pwCam, cd >= 1 ? Lv.pw[cd - 1] : 1, 0.02);
    if (Lv.on <= 0 && !best) Lv.hive = null;
    if (!sh || !sh.uHiveLive) return;
    sh.uHiveBox.value.set(Lv.box[0], Lv.box[1], Lv.box[2], Lv.box[3]);
    sh.uHiveY.value.set(Lv.y[0], Lv.y[1], Lv.y[2], Lv.y[3]);
    sh.uHiveLive.value.set(Lv.breath, Lv.beat, Lv.pwCam, Lv.on);
    sh.uHivePw.value.set(Lv.pw[0], Lv.pw[1], Lv.pw[2]);
    this._liveLayers(sh);
  }
  // uLive: the atlas layers of the hive's flesh, veins, lamps, lumen conduits, resin, glass and bars (world.js reads them)
  _liveLayers(sh) {
    if (this._layersSet || !sh.uLive || !this.game.tex || !this.game.tex.index) return;
    const idx = this.game.tex.index, names = ['hollow_flesh', 'hollow_vein', 'hollow_lamp', 'hollow_conduit', 'hollow_resin', 'hollow_glass', 'hollow_bars'];
    const v = sh.uLive.value;
    names.forEach((n, i) => { v[i] = idx.has(n) ? idx.get(n) : -1; });
    v[7] = -1;
    this._layersSet = true;
  }

  // the tanks: each fluid eased toward the hive's level of its stock (0.08 a second; unknown until a levels message
  // names it: drawn three quarters full, still)
  _tanks(net) {
    const dt = this._dt;
    const L = this.levels.get(net.P.id);
    for (const tk of net.tanks) {
      if (tk.ki >= 0 && L && L.kn[tk.ki]) { tk.want = L.st[tk.ki]; tk.known = true; } else if (!tk.known) tk.want = 0.75;
      const was = tk.level;
      tk.level += Math.max(-0.08 * dt, Math.min(0.08 * dt, tk.want - tk.level));
      tk.dv.uLevel = 0.04 + 0.92 * tk.level;
      tk.dv.uFlow = 0.12 + 0.5 * Math.min(1, Math.abs(tk.level - was) / Math.max(1e-6, dt) * 12);
    }
  }

  // the sparks: spawned at the nerve runs' dais end (their first point) at 0.4 + 1.6 x the deck's Hollow at work a second,
  // at most SPARKS a deck, each travelling the run at 6 m/s, its strength ramped in and out over 0.2 s
  _sparks(net) {
    const dt = this._dt;
    const S = net.spark;
    if (!S || !net.nerve.length) return;
    this._actT -= dt;
    if (this._actT <= 0) { this._actT = 0.5; this._countWork(net); }
    const D = this.hub.decks, act = this._activity, cap = SPARKS * 4;
    // spawning
    S.acc += dt * (0.4 + 1.6 * Math.min(1, (act[1] + act[2] + act[3]) / 4));
    while (S.acc >= 1) {
      S.acc -= 1;
      const ri = (Math.random() * net.nerve.length) | 0, run = net.nerve[ri];
      _v0.set(run.D.pts[0], run.D.pts[1], run.D.pts[2]);
      const dk = deckAtV(net.P, _v0);
      if (dk < 1 || S.n[dk] >= SPARKS) continue;
      for (let i = 0; i < cap; i++) if (S.age[i] <= 0) { S.run[i] = ri; S.s[i] = 0; S.age[i] = 1e-6; S.dir[i] = 1; break; }
    }
    S.n[0] = S.n[1] = S.n[2] = S.n[3] = 0;
    for (let d = 1; d < 4; d++) if (net.sparkMesh[d]) net.sparkMesh[d].count = 0;
    for (let i = 0; i < cap; i++) {
      if (S.age[i] <= 0) continue;
      const run = net.nerve[S.run[i]];
      if (!run) { S.age[i] = 0; continue; }
      S.s[i] += SPARK_V * dt; S.age[i] += dt;
      const left = run.D.len - S.s[i];
      if (left <= 0) { S.age[i] = 0; continue; }
      pathAtI(run.D, S.s, i, _v0, null, 0);
      const d = deckAtV(net.P, _v0), M = d >= 1 ? net.sparkMesh[d] : null;
      if (!M || S.n[d] >= SPARKS || (D && !D.seenIn(net.P, d))) continue;
      const k = Math.min(1, S.age[i] / 0.2, left / (SPARK_V * 0.2));
      const j = S.n[d]++;
      // (its matrix and colour written outright: a frame hands no number to a call)
      const a = M.instanceMatrix.array, o = j * 16, ca = M.instanceColor.array, oc = j * 3;
      a[o] = 1; a[o + 1] = 0; a[o + 2] = 0; a[o + 3] = 0; a[o + 4] = 0; a[o + 5] = 1; a[o + 6] = 0; a[o + 7] = 0;
      a[o + 8] = 0; a[o + 9] = 0; a[o + 10] = 1; a[o + 11] = 0; a[o + 12] = _v0.x; a[o + 13] = _v0.y - run.r * 0.4; a[o + 14] = _v0.z; a[o + 15] = 1;
      ca[oc] = k * 0.9; ca[oc + 1] = k * 0.95; ca[oc + 2] = k;
      M.count = j + 1;
    }
    for (let d = 1; d < 4; d++) { const M = net.sparkMesh[d]; if (M && M.count) { M.instanceMatrix.needsUpdate = true; if (M.instanceColor) M.instanceColor.needsUpdate = true; } }
  }
  // the Hollow at work on each deck (aliens whose snapshot has a chore at a device), for the sparks' rate
  _countWork(net) {
    const act = this._activity, E = this.game && this.game.entities;
    act[0] = act[1] = act[2] = act[3] = 0;
    if (!E || !E.map) return;
    for (const e of E.map.values()) {
      const s = e && e.last;
      if (!s || !s.tend || !e.pos) continue;
      const d = deckAtY(net.P, e.pos[1] + 0.9);
      if (d >= 0) act[d]++;
    }
  }
  // the line shafts turn with the line's torque (levels.tq), eased
  _shafts(net) {
    const dt = this._dt;
    const L = this.levels.get(net.P.id), w = 1.6 * (L ? L.tq : 0);
    for (const s of net.shafts) {
      s.w = s.w === undefined ? w : s.w + (w - s.w) * Math.min(1, dt * 1.5);
      if (!s.w) continue;
      s.ang = (s.ang + s.w * dt) % TAU;
      _q.setFromAxisAngle(_up, s.ang);
      s.mesh.quaternion.copy(s.q0).multiply(_q);
      s.mesh.updateMatrix();
    }
  }

  // ---------------------------------------------------------------------------------------------- capsules
  _caps() {
    if (!this.caps.length && !this.capMesh) return;
    if (!this.capMesh) this._capMake();
    const M = this.capMesh, D = this.hub && this.hub.decks;
    let n = 0;
    for (let i = this.caps.length - 1; i >= 0; i--) {
      const c = this.caps[i], el = this.time - c.t0;
      // arrived: her trip is over (she steps out at the station); the car gone a moment later (a reroute may still come)
      if (el >= c.dur && c.nid) this.inTransit.delete(c.nid);
      if (el >= c.dur + 0.25 || !c.net || !this.nets.has(c.net.id)) {
        this.caps.splice(i, 1);
        if (c.nid) this.inTransit.delete(c.nid);
      }
    }
    for (let ci = 0; ci < this.caps.length; ci++) {
      const c = this.caps[ci];
      const s = ease((this.time - c.t0) / c.dur) * c.path.len;
      _S[0] = s;
      c.i = pathAtI(c.path, _S, 0, _v0, _v1, c.i);
      const d = deckAtV(c.net.P, _v0);
      if (D && !D.seenIn(c.net.P, d < 0 ? 0 : d)) continue;
      // the car along the tube
      _q.setFromUnitVectors(_zf, _v1);
      const sc = Math.max(0.3, (TYPE.trachea.r * 0.7) / 0.85);
      _s.x = sc; _s.y = sc; _s.z = sc;
      composeInto(M.car.instanceMatrix.array, n * 16, _v0, _q, _s);
      // the bulge: a ring of membrane round the tube at the car, swelling as it passes, the ring contracting ahead of it
      let R = c.net.trR;
      if (R === undefined) { R = TYPE.trachea.r; for (let k = 0; k < c.net.runs.length; k++) if (c.net.runs[k].type === 'trachea') { R = c.net.runs[k].r; break; } c.net.trR = R; }
      const sw = 1.3 + 0.05 * Math.sin(this.time * 6 + s * 0.8);
      _s.x = R * sw; _s.y = R * sw; _s.z = 1.6;
      composeInto(M.band.instanceMatrix.array, n * 16, _v0, _q, _s);
      n++;
    }
    M.car.count = n; M.band.count = n;
    M.car.instanceMatrix.needsUpdate = true; M.band.instanceMatrix.needsUpdate = true;
    // (lit as the hall at the camera is: the light read there, moved 0.02 a frame)
    const LL = this._capLL;
    LL.x += Math.max(-0.02, Math.min(0.02, this._camL[0] - LL.x)); LL.y += Math.max(-0.02, Math.min(0.02, this._camL[1] - LL.y));
  }
  _capMake() {
    const S = this.m, car = carGeo({ q: 0.6 });
    const shell = fixAttr(car.shell);
    shell.computeBoundingBox();
    const bb = shell.boundingBox;
    shell.translate(-(bb.min.x + bb.max.x) / 2, -(bb.min.y + bb.max.y) / 2, -(bb.min.z + bb.max.z) / 2);   // (its axis through the origin)
    const band = fixAttr(latheX([[1.0, -0.8], [1.08, -0.5], [1.14, -0.1], [1.16, 0], [1.14, 0.1], [1.08, 0.5], [1.0, 0.8]], { seg: 18, q: 1 }).rotateX(Math.PI / 2));
    // the car (amber chitin, a faint warmth of its own) inside the tube; round the tube at it, the tube's own cartilage
    // swelling - the peristaltic bulge, lit as the tube is (no light of its own: a travelling light would be a bead)
    const amber = { uLL: this._capLL, uGlowC: rawCol(1, 0.62, 0.2), uGlowI: 0.15, uFloorY: -1e4 };
    const swell = { uLL: this._capLL, uGlowC: rawCol(1, 0.62, 0.2), uGlowI: 0, uFloorY: -1e4 };
    this.capMesh = { car: this.inst(shell, S.chitin, amber, CAPS, this.group, false), band: this.inst(band, S.cart, swell, CAPS, this.group, false) };
    this.capMesh.car.count = 0; this.capMesh.band.count = 0;
  }
  // whether a woman rides a capsule now (entities.js hides her own model meanwhile)
  riding(nid) { return nid !== undefined && nid !== null && this.inTransit.has(String(nid)); }

  // ---------------------------------------------------------------------------------------------- pending moves
  // each woman of the moves message on her current leg on the player's deck: a crowd figure walking from its start to its
  // end over its time - along the deck's floor (a path found on the loaded blocks), or straight on a stair - from the
  // server's game clock as the browser keeps it (env.clock); she arrives when the server says and is gone after
  _walk(p) {
    if (!this.moves.size && !this.walkers.size) return;
    const has = this._gameNow();
    const D = this.hub && this.hub.decks;
    const live = this._live1;
    live.clear();
    if (has) {
      const now = this._now;
      for (const mv of this.moves.values()) {
        const P = D && D.plan ? D.plan(mv.hive) : null;
        for (let i = 0; i < mv.list.length; i++) {
          const e = mv.list[i];
          let lg = null;
          for (let j = 0; j < e.legs.length; j++) { const x = e.legs[j]; if (now >= x.t0 && now < x.t1) { lg = x; break; } }
          if (!lg) continue;
          live.add(e.nid);
          let w = this.walkers.get(e.nid);
          if (!w) { w = this._walker(e); if (!w) continue; this.walkers.set(e.nid, w); }
          if (w.leg !== lg) { w.leg = lg; w.path = legPath(this.game.world, lg); }
          this._walkFrame(w, lg, P);
        }
      }
    }
    for (const w of this.walkers.values()) if (!live.has(w.nid)) { this._unwalk(w); this.walkers.delete(w.nid); }
    if (this.walkCrowd) this.walkCrowd.flush();
  }
  // the server's game clock as the browser keeps it, into this._now (false: no clock)
  _gameNow() {
    const env = this.game && this.game.env, c = env && env.clock;
    if (!c || !fin(c.t)) return false;
    // the clock's last word kept against this hall's own time (the frame reads no wall clock: a read makes a number)
    if (c.t !== this._clkT || env.clockAt !== this._clkAt) {
      this._clkT = c.t; this._clkAt = env.clockAt;
      this._clk0 = this.time - (fin(env.clockAt) ? Math.max(0, (now() - env.clockAt) / 1000) : 0);
    }
    const sc = c.paused ? 0 : num(c.scale, 1);
    this._now = c.t + Math.max(0, this.time - this._clk0) * sc;
    return true;
  }
  _walker(e) {
    if (!this.walkCrowd) {
      this.walkCrowd = new Crowd(crowdMaterial(this.U), WALKERS);
      this.walkCrowd.mesh.name = 'hollow-moves';
      this.group.add(this.walkCrowd.mesh);
    }
    const b = this.walkCrowd.alloc();
    if (b < 0) return null;
    const F = new Figure(), look = parseLook(e.lk, 'move:' + e.nid);
    F.reset(look, 0);
    this.walkCrowd.setLook(b, look, false, 0);
    return { b, F, hold: { k: 'wheel', m: 'walk', sg: 0, sa: 0, ey: NaN, at: null, f: 0, s: 0, sp: 1.1, kick: null, ka: -1 }, leg: null, path: null, nid: e.nid, lt: 0, sky: 0.2, blk: 0.6 };
  }
  _unwalk(w) { if (this.walkCrowd && w.b >= 0) this.walkCrowd.release(w.b); w.b = -1; }
  _walkFrame(w, lg, P) {
    const path = w.path, D = this.hub && this.hub.decks, dt = this._dt;
    const u = (this._now - lg.t0) / Math.max(1e-3, lg.t1 - lg.t0);
    _S[0] = c01(u) * path.len;
    pathAtI(path, _S, 0, _v0, _v1, 0);
    const hidden = D && D.hidesV ? D.hidesV(_v0) : false;
    const F = w.F;
    w.hold.sp = Math.min(2.4, Math.max(0.3, path.len / Math.max(0.5, lg.t1 - lg.t0)));
    // (her matrix written outright: turned to face along the path, standing at its point)
    const yaw = Math.atan2(-_v1.x, -_v1.z), cy = Math.cos(yaw), sy = Math.sin(yaw), e = F.world.elements;
    e[0] = cy; e[1] = 0; e[2] = -sy; e[3] = 0; e[4] = 0; e[5] = 1; e[6] = 0; e[7] = 0;
    e[8] = sy; e[9] = 0; e[10] = cy; e[11] = 0; e[12] = _v0.x; e[13] = _v0.y; e[14] = _v0.z; e[15] = 1;
    F.stepDt = dt;
    F.poseStep(w.hold);
    // on a deck the camera does not see: her figure let go (drawn by nobody); seen again: a figure taken again
    if (hidden) { if (w.b >= 0) { this.walkCrowd.release(w.b); w.b = -1; } return; }
    if (w.b < 0) { w.b = this.walkCrowd.alloc(); if (w.b < 0) return; this.walkCrowd.setLook(w.b, F.look, false, 0); }
    w.lt -= dt;
    if (w.lt <= 0) {                                       // (the light she walks in, read 4 times a second)
      const L = this.game.world && this.game.world.lightAt ? this.game.world.lightAt(_v0.x, _v0.y + 1, _v0.z) : null;
      w.sky = L ? c01(L[0] / 15) : 0.2; w.blk = L ? c01(L[1] / 15) : 0.6; w.lt = 0.25;
    }
    F.sky = w.sky; F.blk = w.blk;
    this.walkCrowd.setLight(w.b, F);
    this.walkCrowd.setBody(w.b, F);
  }

  dispose() {
    for (const net of this.nets.values()) net.dispose();
    this.nets.clear();
    if (this.walkCrowd) this.walkCrowd.dispose();
    if (this.capMesh) { this.capMesh.car.geometry.dispose(); this.capMesh.band.geometry.dispose(); }
    if (this.group.parent) this.group.parent.remove(this.group);
    this.caps.length = 0; this.inTransit.clear(); this.walkers.clear();
  }
}

// a capsule's place at time t (out) and its tangent (T): the ease of its trip along its path; returns its metres along it
export function capPos(c, t, out, T) {
  const u = (t - c.t0) / c.dur, s = ease(u) * c.path.len;
  c.i = pathAt(c.path, s, out, T, c.i || 0);
  return s;
}

// a pending move's leg as a path to walk: on one deck's floor, the way through the halls found on the loaded blocks
// (a search on the cells where she can stand, within the leg's box grown by 24 m); a stair, or no blocks to search: the
// straight line
export function legPath(world, lg) {
  const a = lg.a, b = lg.b, straight = () => { const pts = new Float32Array([a[0], a[1], a[2], b[0], b[1], b[2]]), L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); return { pts, cum: new Float32Array([0, L]), n: 2, len: L }; };
  if (!world || !world.get || Math.abs(a[1] - b[1]) > 1.5) return straight();
  const y = Math.floor(Math.min(a[1], b[1]) + 0.01), pad = 24;
  const x0 = Math.floor(Math.min(a[0], b[0])) - pad, z0 = Math.floor(Math.min(a[2], b[2])) - pad;
  const W = Math.floor(Math.max(a[0], b[0])) + pad - x0 + 1, Hh = Math.floor(Math.max(a[2], b[2])) + pad - z0 + 1;
  if (W * Hh > 160 * 160) return straight();
  const open = (x, yy, z) => { const id = world.get(x, yy, z); return id === 0; };
  const stand = (x, z) => open(x, y, z) && open(x, y + 1, z) && world.get(x, y - 1, z) > 0;
  const sx = Math.floor(a[0]) - x0, sz = Math.floor(a[2]) - z0, ex = Math.floor(b[0]) - x0, ez = Math.floor(b[2]) - z0;
  if (!stand(sx + x0, sz + z0) || !stand(ex + x0, ez + z0)) return straight();
  const prev = new Int32Array(W * Hh).fill(-1), q = new Int32Array(W * Hh);
  let qh = 0, qt = 0;
  const si = sz * W + sx, ei = ez * W + ex;
  prev[si] = si; q[qt++] = si;
  while (qh < qt) {
    const c = q[qh++];
    if (c === ei) break;
    const cx = c % W, cz = (c - cx) / W;
    for (let k = 0; k < 4; k++) {
      const nx = cx + (k === 0 ? 1 : k === 1 ? -1 : 0), nz = cz + (k === 2 ? 1 : k === 3 ? -1 : 0);
      if (nx < 0 || nz < 0 || nx >= W || nz >= Hh) continue;
      const ni = nz * W + nx;
      if (prev[ni] >= 0 || !stand(nx + x0, nz + z0)) continue;
      prev[ni] = c; q[qt++] = ni;
    }
  }
  if (prev[ei] < 0) return straight();
  const cells = [];
  for (let c = ei; ; c = prev[c]) { cells.push(c); if (c === si) break; }
  cells.reverse();
  // the cells' path pulled straight where nothing blocks it (each corner kept only where a straight walk would leave the floor)
  const P = [[a[0], a[1], a[2]]];
  let i = 0;
  const cx = (c) => (c % W) + x0 + 0.5, cz = (c) => Math.floor(c / W) + z0 + 0.5;
  const clear = (x1, z1, x2, z2) => { const n = Math.ceil(Math.hypot(x2 - x1, z2 - z1) * 3); for (let k = 1; k < n; k++) { const t = k / n; if (!stand(Math.floor(x1 + (x2 - x1) * t), Math.floor(z1 + (z2 - z1) * t))) return false; } return true; };
  while (i < cells.length - 1) {
    let j = cells.length - 1;
    while (j > i + 1 && !clear(cx(cells[i]), cz(cells[i]), cx(cells[j]), cz(cells[j]))) j--;
    P.push([cx(cells[j]), y, cz(cells[j])]);
    i = j;
  }
  P[P.length - 1] = [b[0], b[1], b[2]];
  const pts = new Float32Array(P.length * 3), cum = new Float32Array(P.length);
  P.forEach((p, k) => { pts[k * 3] = p[0]; pts[k * 3 + 1] = p[1]; pts[k * 3 + 2] = p[2]; if (k) cum[k] = cum[k - 1] + Math.hypot(p[0] - P[k - 1][0], p[2] - P[k - 1][2]); });
  return { pts, cum, n: P.length, len: cum[P.length - 1] };
}

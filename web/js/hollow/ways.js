// The Ways (docs/hollow-kinds/ways.md; design/transport.md 3 and 8): the racks over everybody's head. A hub part beside
// conduits.js that draws a v2 hive's `rack`, `bridge` and `hoist` ways: the grown rail and its tendon chain, the trolleys, the
// racks swinging under them, what they carry, the hatches they go into the rock by, the hoist's chain and wheels. (Belts, small
// throats, ropes, screws, pumps and loading arms are ways_movers.js's.)
//
// Where a rack is, is the server's: slot k hangs at (k * pitch + S(t)) mod len, S(t) the closed form of ways_math.js run on from
// the last `ways` message; a difference a new message brings is eased away, never so fast that a line runs backwards. What it holds is the server's too (slot, q, ride), and
// changes only where nobody sees it: inside the rock, behind a wall, outside the picture.
//
// One set of instanced meshes for every way of every hive, refilled each frame from typed arrays (nothing is made in a frame):
// at most 14 draws of racks and loads - trolleys, near racks, middle racks, lights (the seam's too), two middle vessels, eight near
// kinds - and four of rail (near, far, blades, hatches; one more where a hoist's wheels or a ring's return wheels are in sight). Every material is one of bmat.js's own.
// Sight: the camera's decks (decks.js), its picture, and per stretch of a way a ray over the deck's floor plan (Net.wall).
import * as THREE from 'three';
import { APPLY, makeMaterials, makeUniforms, deviceTextures } from './bmat.js';
import { T as BLOCKS, WORLD_H as H } from '../shapes.js';
import { atI, fillet, fro, metres, mix32, shown, slotRes, slotU, speed, wrap } from './ways_math.js';
import { EMPTY, LOADS, RACK, SEG, VESSELS, bladeGeo, loadIndex, midVessels, places, rackGeo, rackMid, railGeo, railMid, hatchGeo, returnGeo, vesselGeo, wheelGeo } from './vessels.js';

const TAU = Math.PI * 2;
export const LOD = Object.freeze({ near: 12, mid: 28, far: 72, rail: 17, chain: 15 });
export const DRAWN = Object.freeze({ rack: 1, bridge: 1, hoist: 2 });             // the modes this file draws (2: upright, on a chain)
const MAX_WAYS = 96, MAX_SLOTS = 4000, MAX_LEN = 6000, NK = LOADS.length, KINDS = 8;
const NEAR_CAP = 20, MID_CAP = 96, RACK_CAP = 420, VES_CAP = NEAR_CAP * 12, MIDV_CAP = 1500, SEG_NEAR = 170, SEG_FAR = 900, BLADES = 1100, WHEELS = 24, HATCHES = 32, LIGHTS = 2400;
const NEAR_R = 160, FREE_R = 230, BUILD_MS = 2.5, BIN = 2, INSIDE = 0.72;         // (INSIDE: a rack this far past a hatch is all in the rock)
const WAVE = 12;                                                                  // m/s: how fast a lurch runs down a line
const W0 = 2.55, DAMP = 0.34, G = 9.8;                                            // the pendulum: its rate, its damping
const EASE = 0.8, KEEP = 0.8, CREEP = 0.25;                                       // s: a correction of S fades by e; at most KEEP of the line's own metres, and CREEP m/s forward
const HUNG = 0.545, LIFT = 0.613, CHAIN = 0.42;                                      // a hoist's crate: the rack at this size, hung round the line itself (0.5 m over and under it are kept free), its chain so far to its side
const CRANES = 4, GIRD = -0.15;                                                   // cranes drawn whole; the girder's height about its line
const GLOW = 1.5;                                                                 // a rack's light moves at most this much a second (and 0.045 a frame)
// a way's numbers (Float64Array W.z), so a frame writes no number into an object
const S0 = 0, V0 = 1, V1 = 2, TAUS = 3, AGE = 4, ERR = 5, S = 6, V = 7, WV0 = 8, WV1 = 9, WTAU = 10, WAGE = 11, WAT = 12, PW = 13, WR = 14, WG = 15, WB = 16, WK = 17, NZ = 18;
const ST = Object.freeze({ run: [0.35, 1, 0.55, 0.5], slow: [1, 0.72, 0.2, 0.42], halt: [0.75, 0.42, 0.14, 0.16], jam: [1, 0.12, 0.05, 0.5], cut: [0.4, 0.1, 0.06, 0.0] });
const RIDE_NONE = -2;

const fin = (v) => typeof v === 'number' && v - v === 0;
const own = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
const smooth = (a, b, x) => { const t = x <= a ? 0 : x >= b ? 1 : (x - a) / (b - a); return t * t * (3 - 2 * t); };

// a load's own numbers in typed arrays (LOADS's order)
const L_N = new Uint8Array(NK), L_MID = new Uint8Array(NK), L_SZ = new Float32Array(NK * 3), L_COL = new Float32Array(NK * 3), L_GLOW = new Float32Array(NK * 4), L_TURN = new Float32Array(NK), L_BACK = new Uint8Array(NK);
LOADS.forEach((k, i) => {
  const v = VESSELS[k];
  L_N[i] = v.n; L_MID[i] = v.mid; L_TURN[i] = v.turn; L_BACK[i] = v.back;
  for (let j = 0; j < 3; j++) { L_SZ[i * 3 + j] = v.size[j]; L_COL[i * 3 + j] = v.col[j]; L_GLOW[i * 4 + j] = v.glow[j]; }
  L_GLOW[i * 4 + 3] = v.k;
});
const PLACES = LOADS.map((k, i) => places(i));

// ------------------------------------------------------------------------------------------------- a way
class Way {
  constructor(w, i, F) {
    this.id = String(w.id).slice(0, 64); this.i = i; this.m = w.m; this.up = DRAWN[w.m] === 2;
    this.deck = fin(w.deck) ? Math.max(0, Math.min(3, w.deck | 0)) : 0;
    this.decks = (Array.isArray(w.decks) ? w.decks : [this.deck]).filter((d) => fin(d) && d >= 0 && d <= 3).map((d) => d | 0).slice(0, 4);
    if (!this.decks.length) this.decks.push(this.deck);
    this.loop = !!w.loop; this.F = F; this.len = F.len;
    const pitch = fin(w.pitch) && w.pitch >= 0.8 ? w.pitch : 2;
    this.slots = Math.max(1, Math.min(MAX_SLOTS, fin(w.slots) && w.slots >= 1 && w.slots <= F.len / 0.7 ? w.slots | 0 : Math.floor(F.len / pitch + 1e-9)));
    this.pitch = F.len / this.slots;
    this.mix = [];
    for (const q of (Array.isArray(w.mix) ? w.mix : []).slice(0, 24)) if (Array.isArray(q) && typeof q[0] === 'string' && fin(q[1]) && q[1] > 0) this.mix.push([q[0], Math.min(1000, Math.round(q[1]))]);
    this.rock = [];
    for (const r of (Array.isArray(w.rock) ? w.rock : []).slice(0, 48)) if (Array.isArray(r) && fin(r[0]) && fin(r[1])) {
      const a = Math.max(0, Math.min(this.len, r[0])), b = r[1] < r[0] && this.loop ? r[1] + this.len : r[1];
      if (b - a > 0.1) this.rock.push([a, Math.min(b, a + this.len)]);
    }
    this.st = (Array.isArray(w.st) ? w.st : []).filter((s) => s && typeof s === 'object' && fin(s.s)).slice(0, 64);
    const n = this.slots;
    this.z = new Float64Array(NZ); this.z[TAUS] = 1; this.z[WTAU] = 1; this.z[WAGE] = 1e6; this.z[PW] = 1;
    this.z[WR] = ST.halt[0]; this.z[WG] = ST.halt[1]; this.z[WB] = ST.halt[2]; this.z[WK] = ST.halt[3];
    this.state = 'halt'; this.told = false;
    this.use = new Int8Array(n); this.u = new Float32Array(n); this.ph = new Float32Array(n);    // -1 a gap, else the load it is meant for
    this.wl = new Int8Array(n); this.wn = new Uint8Array(n);                                    // wanted: load, vessels
    this.cl = new Int8Array(n); this.cn = new Uint8Array(n);                                    // carried now
    this.rl = new Int8Array(n).fill(RIDE_NONE); this.rn = new Uint8Array(n);                     // a ride's goods
    this.gl = new Float32Array(n * 3);                                                            // the light it gives now: r, g, b (eased in sight)
    this.sw = new Float32Array(n * 4); this.lod = new Uint8Array(n); this.fresh = new Uint8Array(n).fill(1);
    for (let k = 0; k < n; k++) {
      const h = mix32(i, k), j = slotRes(h, this.mix);
      this.use[k] = j === -1 ? -1 : j < 0 ? EMPTY : Math.max(-1, loadIndex(this.mix[j][0]) < 0 ? EMPTY : loadIndex(this.mix[j][0]));
      this.u[k] = slotU(h); this.ph[k] = (h & 1023) / 1023 * TAU;
    }
    // stretches of BIN metres: where, its light [sky, block] and the light read, its bend, seen by the camera now, how long unseen
    const nb = this.nb = Math.max(1, Math.ceil(this.len / BIN));
    this.bl = this.len / nb;
    this.bp = new Float32Array(nb * 3); this.bL = new Float32Array(nb * 2); this.bT = new Float32Array(nb * 2).fill(0.4); this.bk = new Float32Array(nb); this.vis = new Uint8Array(nb).fill(1); this.off = new Float32Array(nb);
    // an upright way's racks all face one way: across the plane its chain runs in
    // (where it is seen: inside the rock it may run any way; a hive is laid square to the grid)
    let hx = 0, hz = 0;
    if (this.up) for (let s = 0, a = new Float64Array(6), q = new Float64Array(1); s < F.len; s += 0.25) { q[0] = s; if (this.inRock(s)) continue; atI(F, q, 0, a, 0); hx += Math.abs(a[3]); hz += Math.abs(a[5]); }
    this.face = hx > hz ? [1, 0] : [0, 1];
    // a crane: an open line its girder travels to and fro, `span` metres of it to each side; its grab goes along the girder, so many times a round
    this.span = w.m === 'bridge' && !this.loop && fin(w.span) && w.span > 0.5 ? Math.min(12, w.span) : 0; this.trips = Math.max(1, Math.round(this.len * 0.1));
    this.box = [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity];
    this.hat = []; this.shown = 0;                                       // (shown: racks of it drawn in the last frame)
  }
  // (in: how far past the rock's end counts as inside it)
  inRock(s, inn = 0) { for (const r of this.rock) { const a = r[0] + inn, b = r[1] - inn; if ((s > a && s < b) || (s + this.len > a && s + this.len < b)) return true; } return false; }
}

// ------------------------------------------------------------------------------------------------- a hive's ways
class Net {
  constructor(C, P, raw) {
    this.C = C; this.P = P; this.raw = raw; this.ways = []; this.by = new Map(); this.built = false; this.far = 0; this.q = null; this.wall = [null, null, null, null];
    this.step = this._build();
  }
  *_build() {
    const P = this.P, X = P.room, scr = new Float64Array(6), s1 = new Float64Array(1), W0_ = this.C.game && this.C.game.world;
    for (let i = 0; i < this.raw.length && i < MAX_WAYS; i++) {
      const w = this.raw[i];
      if (!w || typeof w !== 'object' || typeof w.m !== 'string' || !own(DRAWN, w.m) || (typeof w.id !== 'string' && !fin(w.id))) continue;
      if (!Array.isArray(w.pts) || w.pts.some((p) => !Array.isArray(p) || !fin(p[0]) || !fin(p[1]) || !fin(p[2]) || (X && (p[0] < X[0] - 1 || p[0] > X[3] + 2 || p[1] < X[1] - 1 || p[1] > X[4] + 2 || p[2] < X[2] - 1 || p[2] > X[5] + 2)))) continue;
      const F = fillet(w.pts, w.loop);
      if (!F || F.len < 2 || F.len > MAX_LEN) continue;
      const A = new Way(w, i, F);
      this.ways.push(A); this.by.set(A.id, A);
      yield;
      // its stretches
      for (let b = 0; b < A.nb; b++) {
        s1[0] = (b + 0.5) * A.bl; atI(F, s1, 0, scr, 0);
        for (let j = 0; j < 3; j++) { A.bp[b * 3 + j] = scr[j]; A.box[j] = Math.min(A.box[j], scr[j]); A.box[j + 3] = Math.max(A.box[j + 3], scr[j]); }
        const tx = scr[3], tz = scr[5];
        s1[0] += 0.5; atI(F, s1, 0, scr, 0);
        A.bk[b] = A.up ? 0 : Math.max(-1.2, Math.min(1.2, ((scr[3] - tx) * tz - (scr[5] - tz) * tx) / 0.5));         // (toward its right: +)
        if (W0_ && W0_.lightAt) { const L = W0_.lightAt(A.bp[b * 3], A.bp[b * 3 + 1] - 1.3, A.bp[b * 3 + 2]); if (L) { A.bT[b * 2] = L[0] / 15; A.bT[b * 2 + 1] = L[1] / 15; } }
        A.bL[b * 2] = A.bT[b * 2]; A.bL[b * 2 + 1] = A.bT[b * 2 + 1];
        if ((b & 31) === 31) yield;
      }
      yield* this._rail(A, scr, s1, w.wheels);
      yield* this._hatches(A, scr, s1, w.hatch);
    }
    for (let d = 1; d < 4; d++) if (this.ways.some((w) => w.deck === d && !w.up)) { yield* this._wall(d); }
    this.C._apply(this);
    this.built = true;
  }
  // the arcs of a ring that a return wheel carries: [{w: the plan's wheel, k: the pieces of the path round it}]
  _turns(A, raw) {
    const F = A.F, out = [];
    if (A.up || !Array.isArray(raw)) return out;
    for (const q of raw.slice(0, 8)) {
      if (!Array.isArray(q) || !fin(q[0]) || !fin(q[1]) || !fin(q[2]) || !(q[3] > 0.2) || !(q[3] < 3)) continue;
      const k = [];
      for (let i = 0; i < F.n; i++) if (F.kind[i] && Math.abs(F.r[i] - q[3]) < 0.1 && Math.hypot(F.c[i * 3] - q[0], F.c[i * 3 + 1] - q[1], F.c[i * 3 + 2] - q[2]) < 0.15) k.push(i);
      if (k.length) out.push({ q, k });
    }
    return out;
  }
  // the rail laid out: a matrix a segment, its stretch, whether it is drawn (not in the rock), the sinews that hold it. Round a
  // return wheel only the chain runs (segW 1): the trolleys hang on the wheel's own rim there
  *_rail(A, scr, s1, wheels) {
    const F = A.F, W = this.C.game && this.C.game.world, bl = [], turns = this._turns(A, wheels), cuts = [], bare = new Set();
    for (const T of turns) for (const k of T.k) { bare.add(k); cuts.push([F.s0[k], F.s0[k] + F.l[k], 1]); }
    cuts.sort((a, b) => a[0] - b[0]);
    let s0 = 0;
    const run = [];
    for (const c of cuts) { if (c[0] - s0 > 1e-6) run.push([s0, c[0], 0]); run.push(c); s0 = c[1]; }
    if (A.len - s0 > 1e-6) run.push([s0, A.len, 0]);
    const lanes = A.span ? [-(A.span - 0.2), A.span - 0.2] : [0];                  // (a crane's girder rides on two rails, one at each of its ends)
    let n = 0;
    for (const r of run) n += r[3] = Math.max(r[2] ? 2 : 1, Math.round((r[1] - r[0]) / SEG));
    n *= lanes.length;
    const M = new Float32Array(n * 12), bin = new Uint16Array(n), segW = new Uint8Array(n), e = new Float64Array(6);
    let i = 0;
    // (the vault over a point: how far up its rock begins, or d)
    const vault = (x, y, z, d) => { if (W && W.get) { const cx = Math.floor(x), cy = Math.floor(y + 0.5), cz = Math.floor(z); for (let j = 0; j < 7; j++) if (W.get(cx, cy + j, cz) > 0) return Math.max(0.3, cy + j - y); } return d; };
    for (const lane of lanes) for (const [a, b, round, m] of run) for (let j = 0, step = (b - a) / m; j < m; j++, i++) {
      s1[0] = a + j * step; atI(F, s1, 0, scr, 0);
      s1[0] = A.loop && a + (j + 1) * step >= A.len - 1e-9 ? 0 : a + (j + 1) * step; atI(F, s1, 0, e, 0);
      let fx = e[0] - scr[0], fy = e[1] - scr[1], fz = e[2] - scr[2];
      const l = Math.hypot(fx, fy, fz) || 1; fx /= l; fy /= l; fz /= l;
      let rx, ry = 0, rz;
      if (A.up) { rx = -A.face[1]; rz = A.face[0]; } else { const h = Math.hypot(fx, fz) || 1; rx = fz / h; rz = -fx / h; }
      const ux = fy * rz - fz * ry, uy = fz * rx - fx * rz, uz = fx * ry - fy * rx, k = l / SEG * 1.004;
      // (laid on a little way into the rock, so that nothing ends before the hatch)
      const mid = wrap(a + (j + 0.5) * step, A.len, A.loop), hide = A.inRock(mid, 0.4);
      bin[i] = hide ? 0xffff : Math.min(A.nb - 1, Math.floor(mid / A.bl)); segW[i] = round;
      // (an upright way's chain runs beside its racks, not through them)
      const ox = A.up ? rx * CHAIN : rx * lane, oz = A.up ? rz * CHAIN : rz * lane;
      M.set([rx, ry, rz, ux, uy, uz, fx * k, fy * k, fz * k, (scr[0] + e[0]) / 2 + ox, (scr[1] + e[1]) / 2, (scr[2] + e[2]) / 2 + oz], i * 12);
      if (!A.up && !hide && !round && i % 3 === 1 && !A.inRock(mid)) {  // two sinews to the vault over it
        const x = M[i * 12 + 9], y = M[i * 12 + 10], z = M[i * 12 + 11], top = vault(x, y, z, 0.55);
        for (const sd of [-1, 1]) bl.push([bin[i], x, y, z, rx, rz, fx, fz, sd, top]);
      }
      if ((i & 63) === 63) yield;
    }
    A.seg = M; A.segN = n; A.segBin = bin; A.segW = segW; A.segL = A.len / (n / lanes.length);
    // the sinews' blades: from the vault down to the rail's back, leaning in
    const B = [], bb = [], put = (b, w, t, wx, wy, wz, tx, ty, tz, top, foot) => { B.push(wx * w, wy * w, wz * w, top[0] - foot[0], top[1] - foot[1], top[2] - foot[2], tx * t, ty * t, tz * t, ...top); bb.push(b); };
    bl.forEach(([b, x, y, z, rx, rz, fx, fz, sd, top], j) => {
      const o = 0.07 + 0.3 * top, lean = ((j * 7) % 5 - 2) * 0.05;
      put(b, 0.085, 0.05, rx, 0, rz, fx, 0, fz, [x + rx * sd * o + fx * lean, y + top + 0.06, z + rz * sd * o + fz * lean], [x + rx * sd * 0.06, y + 0.2, z + rz * sd * 0.06]);
    });
    // the wheels: an upright way's at every bend of its chain; a ring's where the plan has them, lying flat, each in a claw of the
    // vault - five fingers of two joints that close on its spindle - and the rail's own ends run out in horn beside its rim
    A.wheels = [];
    if (A.up) for (let k = 0; k < F.n; k++) if (F.kind[k] && F.r[k] > 0.35) {
      const j = k * 3, rx = -A.face[1], rz = A.face[0], dir = Math.sign((F.b[j + 1] * F.t[j + 2] - F.b[j + 2] * F.t[j + 1]) * rx + (F.b[j] * F.t[j + 1] - F.b[j + 1] * F.t[j]) * rz) || 1;
      // (the two arcs of a half turn go round one wheel)
      if (!A.inRock(F.s0[k] + F.l[k] / 2) && !A.wheels.some((w) => Math.abs(w.r - F.r[k]) < 0.05 && Math.hypot(w.p[0] - F.c[j] - rx * CHAIN, w.p[1] - F.c[j + 1], w.p[2] - F.c[j + 2] - rz * CHAIN) < 0.1)) A.wheels.push({ p: [F.c[j] + rx * CHAIN, F.c[j + 1], F.c[j + 2] + rz * CHAIN], r: F.r[k], dir, flat: false, bin: Math.min(A.nb - 1, Math.floor((F.s0[k] + F.l[k] / 2) / A.bl)) });
    }
    for (const { q, k } of turns) {
      const j = k[0] * 3, r = F.r[k[0]], x = F.c[j], y = F.c[j + 1], z = F.c[j + 2], dir = F.b[j] * F.t[j + 2] - F.b[j + 2] * F.t[j] >= 0 ? 1 : -1, sm = F.s0[k[0]] + F.l[k[0]] / 2, b = Math.min(A.nb - 1, Math.floor(sm / A.bl));
      if (A.inRock(sm)) continue;
      A.wheels.push({ p: [x, y, z], r, dir, flat: true, bin: b });
      const top = Math.max(0.9, vault(x, y + 0.5, z, 0.9) + 0.5), hub = y + 1.02 * r, knee = y + top - (top - 1.02 * r) * 0.35;
      for (let f = 0; f < 5; f++) {
        const a = f / 5 * TAU + 0.4, c = Math.cos(a), sn = Math.sin(a), K = [x + c * 0.36, knee, z + sn * 0.36];
        put(b, 0.17, 0.11, sn, 0, -c, c, 0, sn, [x + c * 0.62, y + top + 0.08, z + sn * 0.62], K);
        put(b, 0.12, 0.085, sn, 0, -c, c, 0, sn, [K[0] + c * 0.02, K[1] + 0.05, K[2] + sn * 0.02], [x + c * 0.045, hub - 0.12, z + sn * 0.045]);
      }
      for (const i of k) for (const end of [0, 1]) {
        const s = end ? F.s0[i] + F.l[i] : F.s0[i];
        if (k.some((o) => o !== i && Math.abs(wrap((end ? F.s0[o] : F.s0[o] + F.l[o]) - s + A.len / 2, A.len, true) - A.len / 2) < 1e-6)) continue;       // (the next piece goes on round the wheel)
        s1[0] = wrap(s, A.len, A.loop); atI(F, s1, 0, scr, 0);
        const w = end ? -1 : 1, fx = scr[3] * w, fz = scr[5] * w, rx = fz, rz = -fx, P = (o, u, l) => [scr[0] + rx * o + fx * l, scr[1] + u, scr[2] + rz * o + fz * l];
        for (const sd of [-1, 1]) put(b, 0.075, 0.07, rx, 0, rz, 0, 1, 0, P(sd * 0.13, 0, -0.03), P(sd * 0.165, 0.02, 0.17));
        put(b, 0.07, 0.05, rx, 0, rz, fx, 0, fz, [x, hub - 0.16, z], P(0, 0.2, -0.05));
      }
    }
    A.sinN = bb.length; A.sin = Float32Array.from(B); A.sinBin = Uint16Array.from(bb);
    yield;
  }
  // a hatch where a way goes into the rock or comes out of it: a frame of black ribs round a dark mouth, square in the shoulders
  // (where the plan names its hatches - the rail's point on the wall's face, the way out of the wall - they stand there; else at the
  // ends of each stretch of rock)
  *_hatches(A, scr, s1, raw) {
    if (A.up) return;
    const L = [];
    for (const h of (Array.isArray(raw) ? raw : []).slice(0, 96)) if (h && fin(h.s) && h.s >= 0 && h.s <= A.len && Array.isArray(h.p) && fin(h.p[0]) && fin(h.p[1]) && fin(h.p[2]) && Array.isArray(h.n) && fin(h.n[0]) && fin(h.n[1])) {
      s1[0] = h.s; atI(A.F, s1, 0, scr, 0);
      const l = Math.hypot(h.n[0], h.n[1]), dot = scr[3] * h.n[0] + scr[5] * h.n[1];
      if (l > 0.5 && Math.abs(dot) > 0.3 * l && Math.hypot(h.p[0] - scr[0], h.p[1] - scr[1], h.p[2] - scr[2]) < 1) L.push([h.s, dot > 0 ? -1 : 1, h.p, [h.n[0] / l, h.n[1] / l]]);
    }
    if (!L.length) for (const r of A.rock) L.push([r[0], 1, null, null], [r[1], -1, null, null]);
    for (const [s, into, at_, out] of L) {
      if (!A.loop && (s <= 0.05 || s >= A.len - 0.05)) continue;
      s1[0] = wrap(s, A.len, A.loop); atI(A.F, s1, 0, scr, 0);
      const h = Math.hypot(scr[3], scr[5]);
      if (h < 0.3) continue;
      const n = -into, fx = out ? out[0] * n : scr[3] / h, fz = out ? out[1] * n : scr[5] / h, rx = fz, rz = -fx, st = [];     // (n: the way out of the wall, along f)
      if (at_) for (let j = 0; j < 3; j++) scr[j] = at_[j];
      const px = scr[0], py = scr[1], pz = scr[2];
      const blade = (x, y, d, dx, dy, dd, w, t, dark) => st.push(rx * w * 1, 0, rz * w * 1, -(rx * dx + fx * n * dd), -dy, -(rz * dx + fz * n * dd), fx * t, 0, fz * t, px + rx * x + fx * n * d, py + y, pz + rz * x + fz * n * d, dark);
      // the dark behind the curtain, in three overlapping leaves
      for (const x of [-0.36, 0, 0.36]) blade(x, 0.36, 0.03, 0, -2.62, 0, 0.56, 0.03, 0);
      A.hat.push({ s: s1[0], n, f: [fx, fz], p: [px, py, pz], bin: Math.min(A.nb - 1, Math.floor(wrap(s1[0] - into * 0.6, A.len, A.loop) / A.bl)), st: Float32Array.from(st), a: new Float32Array(2) });
      yield;
    }
  }
  // the deck's floor plan of walls: a cell is one when it is solid at 2, 3 and 4 m over the floor (what hides a rack from an eye)
  *_wall(d) {
    const P = this.P, D = P.byDeck[d], W = this.C.game && this.C.game.world;
    if (!D || !W || !W.chunks || !BLOCKS || !BLOCKS.opaque) return;
    const x0 = Math.floor(P.ext[0]) - 1, z0 = Math.floor(P.ext[1]) - 1, w = Math.min(1100, Math.ceil(P.ext[2]) - x0 + 2), h = Math.min(1100, Math.ceil(P.ext[3]) - z0 + 2);
    const G_ = this.wall[d] = { x0, z0, w, h, y: D.y0, a: new Uint8Array(w * h), list: [], i: 0 };
    for (let cx = x0 >> 4; cx <= (x0 + w) >> 4; cx++) for (let cz = z0 >> 4; cz <= (z0 + h) >> 4; cz++) G_.list.push([cx, cz]);
    for (let i = 0; i < G_.list.length; i++) { this._wallChunk(G_, i); if ((i & 1) === 1) yield; }
  }
  _wallChunk(G_, i) {
    const [cx, cz] = G_.list[i], W = this.C.game.world, c = W.chunks.get(cx + ',' + cz), O = BLOCKS.opaque, ids = c && c.ids, y = G_.y | 0;
    if (y < 0 || y + 4 >= H) return;
    for (let x = 0; x < 16; x++) for (let z = 0; z < 16; z++) {
      const gx = (cx << 4) + x - G_.x0, gz = (cz << 4) + z - G_.z0;
      if (gx < 0 || gz < 0 || gx >= G_.w || gz >= G_.h) continue;
      const b = ((x << 4) | z) * H + y;
      G_.a[gz * G_.w + gx] = ids && O[ids[b + 2]] && O[ids[b + 3]] && O[ids[b + 4]] ? 1 : 0;
    }
  }
}

// ------------------------------------------------------------------------------------------------- the part
export class Ways {
  constructor(game, hub, opts = {}) {
    this.game = game; this.hub = hub;
    const D = hub && hub.devices;
    this.U = opts.uniforms || (D && D.U) || makeUniforms();
    this.m = opts.materials || (D && D.S && D.S.m) || makeMaterials(this.U, deviceTextures());
    this.clock = opts.clock || now;                                     // ms (a test's own)
    this.occlude = opts.occlude !== false;
    this.low = !!opts.low; this._lowSet = 'low' in opts;
    this.group = new THREE.Group(); this.group.name = 'hollow-ways';
    if (game && game.scene) game.scene.add(this.group);
    this.raws = new Map(); this.msgs = new Map(); this.nets = new Map(); this.list = [];
    this._errs = new Set();
    this._t = new Float64Array(4);                                       // [last clock, dt, time, light timer]
    this.stat = new Int32Array(8);                                       // racks near, middle, far; vessels near, middle; segments; blades; lights
    // the nearest moving line, for the sounds (fx.js): [distance, speed, x, y, z, slots gone by, the nearest rack's distance, its bend]
    this.ear = new Float64Array(8); this.ear[0] = 1e9; this.ear[6] = 1e9; this.jolt = [];
    // the frame's scratch
    this._v = new Float64Array(24); this._p = new Float64Array(8); this._s1 = new Float64Array(1); this._fr = new Float64Array(16);
    this._M = new Float64Array(16); this._g = new Float64Array(8); this._k = new Float32Array(NK); this._sel = new Int8Array(NK); this._near = new Float64Array(1); this._near[0] = LOD.near;
    this._rw = new Int32Array(RACK_CAP); this._rk = new Int32Array(RACK_CAP); this._rd = new Float32Array(RACK_CAP); this._rn = 0; this._flat = [];
    this._make();
  }
  _fail(where, e) {
    const k = where + ':' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k);
    if (typeof console !== 'undefined') console.warn('hollow ways ' + where + ':', e);
  }
  get errors() { return [...this._errs]; }

  // ---------------------------------------------------------------------------------------------- the meshes
  _inst(geo, mat, dv, n, kind, name) {
    const m = new THREE.InstancedMesh(geo, mat, n);
    m.name = 'ways-' + name; m.userData.dv = dv; m.onBeforeRender = APPLY; m.frustumCulled = false; m.count = 0; m.visible = false;
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    const up = [], add = (a) => { const r = { start: 0, count: 0 }; a.setUsage(THREE.DynamicDrawUsage); up.push([a, r]); };
    up.push([m.instanceMatrix, { start: 0, count: 0 }]);
    let A = null, B = null;
    if (kind === 'batch') {
      const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), c = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3);
      geo.setAttribute('iA', a); geo.setAttribute('iC', c); add(a); add(c); A = a.array; B = c.array;
    } else if (kind === 'color') { m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); add(m.instanceColor); B = m.instanceColor.array; }
    else m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(3), 3);          // (its geometry's own colours are bound instead)
    this.group.add(m);
    return { m, M: m.instanceMatrix.array, A, C: B, cap: n, up, n: 0 };
  }
  _make() {
    const m = this.m, bone = m.mv('bone', 'BATCH'), chitin = m.mv('chitin', 'BATCH'), horn = m.mv('sinew', 'BATCH') || bone, soft = m.mv('glowSoft', 'BATCH'), R = rackGeo();
    this.vLL = new THREE.Vector3(0.1, 0.4, 1);
    const cr = { uLL: this.vLL, uColor: new THREE.Color(1, 1, 1), uI: 1 }, dv = {};
    this.trolley = this._inst(R.trolley, chitin, dv, NEAR_CAP + CRANES * 3, 'batch', 'trolley');
    this.rack = this._inst(R.rack, bone, dv, NEAR_CAP, 'batch', 'rack');
    this.mid = this._inst(rackMid(), bone, dv, MID_CAP, 'batch', 'mid');
    const g3 = midVessels();
    this.midT = this._inst(g3[0], m.cryst, cr, MIDV_CAP, 'color', 'mid-turned');
    this.midB = this._inst(g3[1], m.cryst, cr, MIDV_CAP, 'color', 'mid-block');
    g3[2].dispose();
    this.kind = LOADS.map((k, i) => this._inst(vesselGeo(i), m.cryst, cr, VES_CAP, 'own', 'load-' + k));
    this.light = this._inst(new THREE.PlaneGeometry(1, 1), soft, dv, LIGHTS, 'batch', 'light');
    this.light.m.renderOrder = 3;
    this.rail = this._inst(railGeo(), bone, dv, SEG_NEAR, 'batch', 'rail');
    this.railM = this._inst(railMid(), bone, dv, SEG_FAR, 'batch', 'rail-far');
    this.blade = this._inst(bladeGeo(), horn, dv, BLADES, 'batch', 'blade');
    this.gate = this._inst(hatchGeo(), chitin, dv, HATCHES, 'batch', 'hatch');
    this.wheel = this._inst(wheelGeo(), bone, dv, WHEELS, 'batch', 'wheel');
    this.turn = this._inst(returnGeo(), bone, dv, WHEELS, 'batch', 'return');
    this.sets = [this.trolley, this.rack, this.mid, this.midT, this.midB, ...this.kind, this.light, this.rail, this.railM, this.blade, this.gate, this.wheel, this.turn];
  }

  // ---------------------------------------------------------------------------------------------- messages
  onMsg(m) {
    if (!m || typeof m !== 'object') return;
    if (m.kind === 'plan') this.onPlan(m); else if (m.kind === 'ways') this.onWays(m);
  }
  onPlan(m) {
    const id = String(m.hive), D = this.hub && this.hub.decks, P = D && D.plan ? D.plan(id) : null;
    const old = this.nets.get(id);
    if (!P || !Array.isArray(m.ways)) { this.raws.delete(id); if (old) this._drop(id); return; }
    const was = this.raws.get(id), key = JSON.stringify(m.ways);
    this.raws.set(id, { ways: m.ways, key });
    // (the same ways sent again: the net stays, its racks where they are)
    if (old && was && was.key === key) { old.P = P; return; }
    if (old) this._drop(id);
  }
  onWays(m) {
    const id = String(m.hive);
    if (this.msgs.size > 64 && !this.msgs.has(id)) return;
    this.msgs.set(id, { m, at: this.clock() });
    const net = this.nets.get(id);
    if (net && net.built) this._apply(net);
  }
  // the last message put to a hive's ways (one that came before they were built is run on from its own moment)
  _apply(net) {
    const e = this.msgs.get(net.P.id);
    const m = e && e.m, w = m && m.w && typeof m.w === 'object' ? m.w : {}, late = e ? Math.max(0, (this.clock() - e.at) / 1000) : 0;
    net.q = m && m.q && typeof m.q === 'object' ? m.q : {};
    for (const A of net.ways) {
      const a = own(w, A.id) ? w[A.id] : null, z = A.z;
      if (Array.isArray(a) && fin(a[0])) {
        const v0 = fin(a[1]) ? Math.max(-8, Math.min(8, a[1])) : 0, v1 = fin(a[2]) ? Math.max(-8, Math.min(8, a[2])) : 0, tau = fin(a[3]) ? Math.max(0.05, Math.min(60, a[3])) : 1, st = typeof a[4] === 'string' && own(ST, a[4]) ? a[4] : 'run';
        let S1 = metres(a[0], v0, v1, tau, late), turn = 0;
        if (A.span && A.told) { turn = Math.round((z[S] - S1) / A.len) * A.len; S1 += turn; }          // (S comes modulo the line's length: a crane goes on the way it was going)
        let err = 0;
        if (A.told) { err = z[S] - S1; if (A.loop) err -= Math.round(err / A.len) * A.len; if (!(Math.abs(err) < A.pitch * 1.5)) err = 0; }
        // a new target (or a new state): a lurch that runs down the line from where it is driven
        if (A.told && (Math.abs(v1 - z[V1]) > 0.04 || (st !== A.state && st === 'jam'))) {
          z[WV0] = z[V]; z[WV1] = v1; z[WTAU] = tau; z[WAGE] = 0; z[WAT] = A.st.length ? wrap(A.st[0].s, A.len, A.loop) : 0;
          if (this.jolt.length < 8) this.jolt.push({ way: A, st, from: z[V], to: v1 });
        }
        z[S0] = a[0] + turn; z[V0] = v0; z[V1] = v1; z[TAUS] = tau; z[AGE] = late; z[ERR] = err; z[S] = S1 + err; z[V] = speed(v0, v1, tau, late); A.state = st; A.told = true;
      }
      A.rl.fill(RIDE_NONE);
    }
    for (const r of (m && Array.isArray(m.ride) ? m.ride : []).slice(0, 256)) {
      if (!Array.isArray(r)) continue;
      const A = net.by.get(String(r[0])), l = loadIndex(r[2]);
      if (!A || !fin(r[1]) || r[1] < 0 || r[1] >= A.slots || l < 0) continue;
      if (fin(r[4]) && r[4] > 0) continue;                               // (still r[4] metres from the station that loads it: till then the slot's own store)
      A.rl[r[1] | 0] = l; A.rn[r[1] | 0] = Math.max(1, Math.min(L_N[l], fin(r[3]) ? Math.ceil(r[3]) : L_N[l]));
    }
    for (const A of net.ways) this._want(net, A);
  }
  // what every slot of a way is meant to hold
  _want(net, A) {
    const q = net.q || {};
    for (let k = 0; k < A.slots; k++) {
      let l = A.use[k], n = 0;
      if (A.rl[k] !== RIDE_NONE) { l = A.rl[k]; n = A.rn[k]; }
      else if (l >= 0 && l !== EMPTY) { const v = own(q, LOADS[l]) ? q[LOADS[l]] : 0; n = shown(L_N[l], fin(v) ? Math.max(0, Math.min(20, v)) : 0, A.u[k]); }
      A.wl[k] = l; A.wn[k] = n;
    }
  }

  // ---------------------------------------------------------------------------------------------- asked by others (ways_movers.js, tests)
  way(hive, id) { const n = this.nets.get(String(hive)); return (n && n.built && n.by.get(String(id))) || null; }
  // where a way's slot is now: out = [x, y, z, tx, ty, tz] and true, or false
  slotAt(hive, id, k, out) {
    const A = this.way(hive, id);
    if (!A || !(k >= 0) || k >= A.slots) return false;
    this._s1[0] = A.span ? fro(k * A.pitch + A.z[S], A.len) : k * A.pitch + A.z[S]; atI(A.F, this._s1, 0, out, 0);
    return true;
  }
  // seconds until slot k next reaches s metres of its way (Infinity: it does not move)
  slotIn(hive, id, k, s) { const A = this.way(hive, id), v = A ? A.z[V1] : 0; if (!A || A.span || !(v > 0.02)) return Infinity; return wrap(s - k * A.pitch - A.z[S], A.len, true) / v; }
  // an arm's work done in sight: slot k carries n of res from this moment (kept until the next message says otherwise)
  setLoad(hive, id, k, res, n) {
    const A = this.way(hive, id), l = res === null ? EMPTY : loadIndex(res);
    if (!A || l < 0 || !(k >= 0) || k >= A.slots) return false;
    A.rl[k] = l; A.rn[k] = Math.max(0, Math.min(L_N[l], n | 0)); A.wl[k] = A.cl[k] = l; A.wn[k] = A.cn[k] = A.rn[k];
    return true;
  }

  // the metres a way has travelled, as it is drawn (ways_movers.js's `S`), or NaN
  metres(hive, id) { const A = this.way(hive, id); return A ? A.z[S] : NaN; }

  // ---------------------------------------------------------------------------------------------- the frame
  update(dt, camera) {
    const cam = camera && camera.position ? camera : (this.game && this.game.camera), T = this._t, t = this.clock();
    let d = T[0] > 0 ? (t - T[0]) / 1000 : (fin(dt) ? dt : 0);
    T[0] = t; if (!(d > 0)) d = 0;
    T[1] = d; T[2] += d;
    if (!cam || !cam.position || !fin(cam.position.x + cam.position.y + cam.position.z)) return;
    const D = this.hub && this.hub.devices;
    if (!this._lowSet) this.low = !!(D && D.lodScale <= 0.61);
    try { this._nets(cam.position); } catch (e) { this._fail('nets', e); }
    for (let i = 0; i < this.sets.length; i++) this.sets[i].n = 0;
    this._frame(cam);
    this._rn = 0; this.ear[0] = 1e9; this.ear[6] = 1e9;
    const L = this.list;
    for (let i = 0; i < L.length; i++) {
      if (!L[i].built) continue;
      try { this._move(L[i]); this._see(L[i], cam); this._gather(L[i]); } catch (e) { this._fail('move', e); }
      try { this._rails(L[i]); } catch (e) { this._fail('rails', e); }
    }
    try { this._racks(); } catch (e) { this._fail('racks', e); }
    this._send();
  }
  _nets(p) {
    const D = this.hub && this.hub.decks;
    if (!D || !D.list) return;
    let left = BUILD_MS, change = false;
    for (let i = this.list.length - 1; i >= 0; i--) if (D.plans && !D.plans.has(this.list[i].P.id)) { this.raws.delete(this.list[i].P.id); this._drop(this.list[i].P.id); }      // (a hive forgotten: nothing of it stays)
    for (let i = 0; i < D.list.length; i++) {
      const P = D.list[i], raw = this.raws.get(P.id), e = P.ext;
      if (!raw) continue;
      const dx = p.x < e[0] ? e[0] - p.x : p.x > e[2] ? p.x - e[2] : 0, dz = p.z < e[1] ? e[1] - p.z : p.z > e[3] ? p.z - e[3] : 0, dd = dx * dx + dz * dz;
      let net = this.nets.get(P.id);
      if (net && dd > FREE_R * FREE_R) { this._drop(P.id); continue; }
      if (!net && dd <= NEAR_R * NEAR_R) { net = new Net(this, P, raw.ways); this.nets.set(P.id, net); change = true; }
      if (net && net.step && left > 0) {
        const t0 = now();
        try { while (net.step && now() - t0 < left) if (net.step.next().done) net.step = null; } catch (err) { this._fail('build ' + P.id, err); net.step = null; }
        left -= now() - t0;
      }
    }
    if (change) this.list = [...this.nets.values()];
  }
  buildNow() {
    const D = this.hub && this.hub.decks;
    for (const P of (D && D.list) || []) if (this.raws.has(P.id) && !this.nets.has(P.id)) this.nets.set(P.id, new Net(this, P, this.raws.get(P.id).ways));
    this.list = [...this.nets.values()];
    for (const n of this.list) { try { while (n.step) if (n.step.next().done) n.step = null; } catch (e) { this._fail('build ' + n.P.id, e); n.step = null; } }
  }
  _drop(id) { this.nets.delete(id); this.list = [...this.nets.values()]; }

  // the picture's shape: [eye, right, up, back, tan half width, tan half height]
  _frame(cam) {
    const f = this._fr, e = cam.matrixWorld ? cam.matrixWorld.elements : null, p = cam.position;
    f[0] = p.x; f[1] = p.y; f[2] = p.z;
    if (e) for (let i = 0; i < 9; i++) f[3 + i] = e[i + (i / 3 | 0)];
    const h = Math.tan((cam.fov > 0 ? cam.fov : 70) * Math.PI / 360) / (cam.zoom > 0 ? cam.zoom : 1);
    f[13] = h; f[12] = h * (cam.aspect > 0 ? cam.aspect : 1.6);
  }
  // is what stands within 1.7 m of the scratch point _p[0..2] in the picture
  _inView() {
    const f = this._fr, p = this._p, x = p[0] - f[0], y = p[1] - f[1], z = p[2] - f[2];
    const d = -(x * f[9] + y * f[10] + z * f[11]);
    if (d < -1.7) return false;
    const a = Math.abs(x * f[3] + y * f[4] + z * f[5]), b = Math.abs(x * f[6] + y * f[7] + z * f[8]), D = d > 0 ? d : 0;
    return a < D * f[12] + 1.7 * Math.sqrt(1 + f[12] * f[12]) + 0.1 && b < D * f[13] + 1.7 * Math.sqrt(1 + f[13] * f[13]) + 0.1;
  }
  // every way carried on, its power and its lamps' colour eased
  _move(net) {
    const dt = this._t[1], lv = this.hub && this.hub.conduits && this.hub.conduits.levels, L = lv && lv.get ? lv.get(net.P.id) : null, st = Math.min(0.05, dt * 1.5 + 1e-3);
    for (let i = 0; i < net.ways.length; i++) {
      const A = net.ways[i], z = A.z;
      z[AGE] += dt; z[WAGE] += dt;
      const g = Math.exp(-z[AGE] / z[TAUS]), was = z[S] - z[ERR];
      z[V] = z[V1] + (z[V0] - z[V1]) * g;
      const at_ = z[S0] + z[V1] * z[AGE] + (z[V0] - z[V1]) * z[TAUS] * (1 - g);
      // a correction: gone at once while no rack of the line is in sight; in sight a line drawn too far on waits for its own metres (at
      // most KEEP of what it runs this frame: slower, never backwards, and a halted one stays where it is), one behind catches up
      if (z[ERR] !== 0) {
        const e = z[ERR], run = at_ - was, ahead = run < 0 ? e < 0 : e > 0, own1 = KEEP * (run < 0 ? -run : run), cap = ahead ? own1 : own1 + CREEP * dt, d = Math.min(cap, (e < 0 ? -e : e) * (1 - Math.exp(-dt / EASE)));
        z[ERR] = A.shown === 0 || dt > 1 ? 0 : e > 0 ? e - d : e + d;
        if (z[ERR] < 1e-4 && z[ERR] > -1e-4) z[ERR] = 0;
      }
      z[S] = at_ + z[ERR];
      const pw = A.deck >= 1 && L && L.pw && fin(L.pw[A.deck - 1]) ? L.pw[A.deck - 1] : 1, c = ST[A.state];
      z[PW] += Math.max(-0.02, Math.min(0.02, pw - z[PW]));
      for (let j = 0; j < 4; j++) z[WR + j] += Math.max(-st, Math.min(st, c[j] - z[WR + j]));
    }
  }
  // which stretches of the ways the eye may see: their deck shown, near enough, no wall between (a ray over the floor plan)
  _see(net) {
    const D = this.hub && this.hub.decks, f = this._fr, dt = this._t[1], ex = f[0], ey = f[1], ez = f[2], W = this.game && this.game.world, T = this._t;
    const cur = !!D && D.cur === net.P, far2 = LOD.far * LOD.far;
    // (the halls' own sight, where they have one: `hub.halls.sight.sees(deck, x, y, z)`, false for a place no eye here can see. It may only hide more)
    const hs = cur && this.occlude && this.hub.halls ? this.hub.halls.sight : null, ask = !!hs && typeof hs.sees === 'function' && !this._blind;
    let lit = false;
    T[3] -= dt;
    for (let i = 0; i < net.ways.length; i++) {
      const A = net.ways[i], b = A.box;
      let on = false;
      for (let j = 0; j < A.decks.length; j++) if (!D || D.seenIn(net.P, A.decks[j])) on = true;
      const ox = ex < b[0] ? b[0] - ex : ex > b[3] ? ex - b[3] : 0, oz = ez < b[2] ? b[2] - ez : ez > b[5] ? ez - b[5] : 0;
      A.on = on && ox * ox + oz * oz < far2;
      if (!A.on) { if (A.shut !== true) { A.vis.fill(0); A.shut = true; } continue; }
      const back = A.shut !== false; A.shut = false;
      const G_ = this.occlude && cur && D.deck === A.deck && !A.up ? net.wall[A.deck] : null, B = A.bp;
      for (let n = 0; n < A.nb; n++) {
        const x = B[n * 3], z = B[n * 3 + 2], dx = x - ex, dz = z - ez, dd = dx * dx + dz * dz;
        let see = dd < far2 ? 1 : 0;
        if (see && G_ && dd > 9) {
          // (a step a cell at most 0.7 long; the last metre before the rail is its own)
          const l = Math.sqrt(dd), c = Math.ceil((l - 1.2) / 0.7), sx = dx / l * 0.7, sz = dz / l * 0.7, a = G_.a, w = G_.w, h = G_.h;
          let px = ex - G_.x0, pz = ez - G_.z0;
          for (let j = 0; j < c; j++) {
            px += sx; pz += sz;
            const cx = px | 0, cz = pz | 0;
            if (cx >= 0 && cz >= 0 && cx < w && cz < h && a[cz * w + cx] === 1) { see = 0; break; }
          }
        }
        if (see && ask && dd > 9) { try { if (hs.sees(A.deck, x, B[n * 3 + 1], z) === false) see = 0; } catch (e) { this._blind = true; this._fail('sight', e); } }
        // (seen at once; let go only after a second unseen)
        if (see) { A.vis[n] = 2; A.off[n] = 0; } else if (A.vis[n]) { A.off[n] += dt; if (back || A.off[n] > 1) A.vis[n] = 0; }
        // the light where it runs: one stretch read afresh every 60 ms, everything eased to what was read
        const L = A.bL, R = A.bT, k = n * 2;
        L[k] += Math.max(-0.02, Math.min(0.02, R[k] - L[k])); L[k + 1] += Math.max(-0.02, Math.min(0.02, R[k + 1] - L[k + 1]));
      }
      if (T[3] <= 0 && !lit && W && W.lightAt) {
        A.li = ((A.li | 0) + 1) % A.nb;
        const k = A.li;
        if (((T[2] * 16 | 0) + i) % net.ways.length === 0 || net.ways.length === 1) { lit = true; T[3] = 0.06; const q = W.lightAt(B[k * 3], B[k * 3 + 1] - 1.3, B[k * 3 + 2]); if (q) { A.bT[k * 2] = q[0] / 15; A.bT[k * 2 + 1] = q[1] / 15; } }
      }
    }
    // the floor plan kept true, a chunk every half second
    net.wt = (net.wt | 0) + 1;
    if (net.wt >= 30) { net.wt = 0; net.wd = ((net.wd | 0) + 1) & 3; const G_ = net.wall[net.wd]; if (G_ && G_.list.length) { G_.i = (G_.i + 1) % G_.list.length; net._wallChunk(G_, G_.i); } }
  }
  // the racks in sight: their swing carried on, and their place in the frame's list; what is out of sight takes its new load
  _gather(net) {
    this._p[7] = Math.min(0.045, this._t[1] * GLOW);
    const p = this._p, s1 = this._s1, f = this._fr, dt = Math.min(0.05, this._t[1]), T = this._t[2], far2 = LOD.far * LOD.far, ear = this.ear;
    for (let i = 0; i < net.ways.length; i++) {
      const A = net.ways[i], z = A.z, n = A.slots, rock = A.rock, len = A.len, moving = z[V] > 0.02 || z[V] < -0.02;
      const dv = z[WV1] - z[WV0], wtau = z[WTAU], wage = z[WAGE], wave = dv !== 0 && wage < len / WAVE / (A.loop ? 2 : 1) + wtau * 6;
      const vq = z[V] * z[V] / G * 1.4;
      A.shown = 0;
      if (A.span) {                                                      // a crane: _crane draws it; its load changes while its grab is out of sight
        if (!A.on) { A.cl[0] = A.wl[0]; A.cn[0] = A.wn[0]; continue; }
        A.shown = 1; this._grab(A);
        if (A.fresh[0] || A.vis[Math.min(A.nb - 1, s1[0] / A.bl | 0)] === 0 || !this._inView()) { A.cl[0] = A.wl[0]; A.cn[0] = A.wn[0]; A.fresh[0] = 0; }
      } else for (let k = 0; k < n; k++) {
        let s = k * A.pitch + z[S];
        if (A.loop) { s %= len; if (s < 0) s += len; } else { s %= len; if (s < 0) s += len; }
        let out = !A.on, hid = false;
        for (let r = 0; r < rock.length; r++) { const a = rock[r][0] + INSIDE, b = rock[r][1] - INSIDE; if ((s > a && s < b) || (s + len > a && s + len < b)) { hid = true; break; } }
        const bin = Math.min(A.nb - 1, s / A.bl | 0);
        if (hid || A.vis[bin] === 0) out = true;
        if (!out) {
          s1[0] = s; atI(A.F, s1, 0, p, 0);
          out = !this._inView();
        }
        if (out) {
          A.cl[k] = A.wl[k]; A.cn[k] = A.wn[k]; A.fresh[k] = 0; this._lamp(A, k, true);
          if (hid) { A.sw[k * 4] = 0; A.sw[k * 4 + 1] = 0; A.sw[k * 4 + 2] = 0; A.sw[k * 4 + 3] = 0; }
          if (hid || !A.on) continue;
        } else if (A.fresh[k]) { A.cl[k] = A.wl[k]; A.cn[k] = A.wn[k]; A.fresh[k] = 0; this._lamp(A, k, true); } else this._lamp(A, k, false);
        if (A.use[k] < 0 && A.rl[k] === RIDE_NONE) continue;
        if (A.vis[bin] === 0) continue;
        // the pendulum: thrown back by the line's gain, outward by its bends, stirred by a breath of its own
        const o = k * 4, w = A.sw;
        let af = 0;
        if (wave) {
          let d = s - z[WAT]; if (d < 0) d = -d; if (A.loop && d > len / 2) d = len - d;
          const t = wage - d / WAVE;
          if (t > 0) { af = dv / wtau * Math.exp(-t / wtau) / G * 1.5; if (af > 0.42) af = 0.42; else if (af < -0.42) af = -0.42; }
        }
        const ph = A.ph[k], stir = moving ? 0.022 : 0.006, h = W0 * W0;
        const tf = af + Math.sin(T * 1.13 + ph) * stir, ts = -A.bk[bin] * vq + Math.sin(T * 0.83 + ph * 3) * stir * 0.8;
        w[o + 1] += (-h * (w[o] - tf) - 2 * DAMP * w[o + 1]) * dt; w[o] += w[o + 1] * dt;
        w[o + 3] += (-h * (w[o + 2] - ts) - 2 * DAMP * w[o + 3]) * dt; w[o + 2] += w[o + 3] * dt;
        for (let j = 0; j < 4; j += 2) { if (w[o + j] > 0.34) { w[o + j] = 0.34; w[o + j + 1] *= -0.2; } else if (w[o + j] < -0.34) { w[o + j] = -0.34; w[o + j + 1] *= -0.2; } }
        if (out) continue;
        const dx = p[0] - f[0], dy = p[1] - 1.3 - f[1], dz = p[2] - f[2], dd = dx * dx + dy * dy + dz * dz;
        if (dd > far2 || this._rn >= RACK_CAP) continue;
        const d = Math.sqrt(dd), j = this._rn++;
        A.shown++;
        this._flat[j] = A; this._rk[j] = k; this._rd[j] = d;
        if (d < ear[6]) ear[6] = d;
      }
      // (what is heard: the nearest stretch of a line and how fast it runs)
      if (A.on) for (let b = 0; b < A.nb; b += 2) {
        const dx = A.bp[b * 3] - f[0], dy = A.bp[b * 3 + 1] - f[1], dz = A.bp[b * 3 + 2] - f[2], d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (d < ear[0]) { ear[0] = d; ear[1] = z[V]; ear[2] = A.bp[b * 3]; ear[3] = A.bp[b * 3 + 1]; ear[4] = A.bp[b * 3 + 2]; ear[5] = z[S] / A.pitch; ear[7] = Math.abs(A.bk[b]); }
      }
    }
  }
  // slot k's light moved toward what its load gives: at once out of sight, else by at most _p[7] a colour (goods hung in sight light up
  // as they settle)
  _lamp(A, k, now_) {
    const l = A.cl[k], n = l >= 0 && l !== EMPTY ? L_N[l] : 0, w = n > 0 ? L_GLOW[l * 4 + 3] * A.cn[k] / n : 0, G_ = A.gl, o = k * 3, by = now_ ? 1e3 : this._p[7];
    for (let j = 0; j < 3; j++) { const d = (n > 0 ? L_GLOW[l * 4 + j] : 0) * w - G_[o + j]; G_[o + j] += d > by ? by : d < -by ? -by : d; }
  }
  // the frame's racks drawn: near ones whole, middle ones plain, far ones a shape and its light
  _racks() {
    const N = this._rn, D = this._rd, K = this._k, sel = this._sel, st = this.stat, T = this._t[2], f = this._fr, M = this._M, p = this._p, s1 = this._s1, g = this._g;
    // the near distance drawn in while more are near than NEAR_CAP allows; the eight near kinds are those whose first rack is nearest
    let nr = 0;
    const nd = this._near[0];
    K.fill(1e9);
    for (let j = 0; j < N; j++) { if (D[j] < nd + 0.6) { nr++; const A = this._flat[j], l = A.cl[this._rk[j]]; if (l >= 0 && D[j] - (sel[l] ? 1 : 0) < K[l]) K[l] = D[j] - (sel[l] ? 1 : 0); } }
    this._near[0] = nr > NEAR_CAP - 2 ? Math.max(5, nd - 0.12) : Math.min(LOD.near, nd + 0.03);
    sel.fill(0);
    for (let c = 0; c < KINDS; c++) { let b = -1; for (let l = 0; l < NK; l++) if (!sel[l] && K[l] < 1e8 && (b < 0 || K[l] < K[b])) b = l; if (b < 0) break; sel[b] = 1; }
    let near = 0, mid = 0, far = 0, vn = 0, light0 = 0, light1 = 0, lw = 0;
    for (let j = 0; j < N; j++) {
      const A = this._flat[j], k = this._rk[j], z = A.z, d = D[j], w = A.sw, o = k * 4, l = A.cl[k], cn = A.cn[k];
      let lod = A.lod[k];
      if (d < nd + (lod === 1 ? 0.5 : 0)) lod = 1; else if (d < LOD.mid + (lod === 2 ? 0.8 : 0)) lod = 2; else lod = 3;
      if (lod === 1 && near >= NEAR_CAP) lod = 2;
      if (lod === 2 && mid >= MID_CAP) lod = 3;
      A.lod[k] = lod;
      let s = k * A.pitch + z[S]; s %= A.len; if (s < 0) s += A.len;
      s1[0] = s; atI(A.F, s1, 0, p, 0);
      const bin = Math.min(A.nb - 1, s / A.bl | 0), L0 = A.bL[bin * 2], L1 = A.bL[bin * 2 + 1], pw = z[PW];
      light0 += L0 / (1 + d); light1 += L1 / (1 + d); lw += 1 / (1 + d);
      let fx, fz;
      if (A.up) { fx = A.face[0]; fz = A.face[1]; } else { const h = Math.sqrt(p[3] * p[3] + p[5] * p[5]); if (h > 0.05) { fx = p[3] / h; fz = p[5] / h; } else { fx = A.face[0]; fz = A.face[1]; } }
      const rx = fz, rz = -fx, cf = Math.cos(w[o]), sf = Math.sin(w[o]), cs = Math.cos(w[o + 2]), ss = Math.sin(w[o + 2]);
      // M = the way's yaw x the fore-and-aft swing x the sideways one, about the rail
      M[0] = rx * cs + fx * ss * sf; M[1] = ss * cf; M[2] = rz * cs + fz * ss * sf;
      M[4] = -rx * ss + fx * cs * sf; M[5] = cs * cf; M[6] = -rz * ss + fz * cs * sf;
      M[8] = fx * cf; M[9] = -sf; M[10] = fz * cf;
      M[12] = p[0]; M[13] = p[1]; M[14] = p[2];
      if (A.up) { for (let c = 0; c < 11; c++) M[c] *= HUNG; M[13] = p[1] + LIFT; }
      const full = L_N[l] > 0 && l !== EMPTY ? cn / L_N[l] : 0, G_ = A.gl, gk = Math.max(G_[k * 3], G_[k * 3 + 1], G_[k * 3 + 2]), gi = gk > 1e-4 ? 1 / gk : 0, gr = G_[k * 3] * gi, gg = G_[k * 3 + 1] * gi, gb = G_[k * 3 + 2] * gi;
      if (A.up && lod < 3) {                                             // two horn arms from the chain to the crate
        const X = this._v; g[0] = L0; g[1] = L1; g[2] = pw;
        for (let c = -1; c < 2; c += 2) {
          X[0] = 0; X[1] = -0.09; X[2] = 0; X[3] = rx * (CHAIN - 0.1); X[4] = 0.05; X[5] = rz * (CHAIN - 0.1); X[6] = fx * 0.05; X[7] = 0; X[8] = fz * 0.05;
          X[9] = p[0] + rx * CHAIN; X[10] = p[1] + 0.3 * c + 0.03; X[11] = p[2] + rz * CHAIN; this._blade(X, 0);
        }
      }
      if (lod === 1 && !A.up) {
        near++;
        const Q = this.trolley, q = Q.n++, B = Q.M, u = q * 16;
        B[u] = rx; B[u + 1] = 0; B[u + 2] = rz; B[u + 3] = 0; B[u + 4] = 0; B[u + 5] = 1; B[u + 6] = 0; B[u + 7] = 0; B[u + 8] = fx; B[u + 9] = 0; B[u + 10] = fz; B[u + 11] = 0; B[u + 12] = p[0]; B[u + 13] = p[1]; B[u + 14] = p[2]; B[u + 15] = 1;
        Q.A[q * 4] = L0; Q.A[q * 4 + 1] = L1; Q.A[q * 4 + 2] = pw; Q.A[q * 4 + 3] = 0.25 * z[WK]; Q.C[q * 3] = z[WR]; Q.C[q * 3 + 1] = z[WG]; Q.C[q * 3 + 2] = z[WB];
        g[0] = L0; g[1] = L1; g[2] = pw; g[3] = gk * 0.3; g[4] = gr; g[5] = gg; g[6] = gb; this._put(this.rack);
      } else if (lod === 1) { near++; g[0] = L0; g[1] = L1; g[2] = pw; g[3] = gk * 0.3; g[4] = gr; g[5] = gg; g[6] = gb; this._put(this.rack); } else if (lod === 2) { mid++; g[0] = L0; g[1] = L1; g[2] = pw; g[3] = gk * 0.3; g[4] = gr; g[5] = gg; g[6] = gb; this._put(this.mid); } else far++;
      // the vessels
      const n = l >= 0 ? L_N[l] : 0, P = PLACES[l], back = L_BACK[l] === 1, whole = l === EMPTY, step = this.low ? 2 : 1;
      if (lod < 3 && P) {
        const own1 = lod === 1 && sel[l] === 1, jolt = Math.min(1, Math.abs(w[o + 1]) + Math.abs(w[o + 3])), tr = 0.0012 + 0.011 * jolt;
        for (let v = 0; v < n; v += step) {
          const fill = whole || v < cn;
          if (!fill && !back) continue;
          const kind = fill ? l : EMPTY, a = v * 4, phv = A.ph[k] + v * 2.1;
          const lx = P[a] + Math.sin(T * 27 + phv) * tr, ly = P[a + 1] + (lod === 1 ? Math.abs(Math.sin(T * 19 + phv * 1.7)) * tr * 0.7 : 0), lz = P[a + 2] + Math.sin(T * 23 + phv * 2.3) * tr;
          const x = M[12] + M[0] * lx + M[4] * ly + M[8] * lz, y = M[13] + M[1] * lx + M[5] * ly + M[9] * lz, zz = M[14] + M[2] * lx + M[6] * ly + M[10] * lz;
          const yaw = P[a + 3] + L_TURN[kind] * T, c = Math.cos(yaw), e = Math.sin(yaw);
          const near1 = own1 && (fill || sel[EMPTY] === 1);
          const Q = near1 ? this.kind[kind] : L_MID[kind] === 1 ? this.midB : this.midT;
          if (Q.n >= Q.cap) continue;
          const q = Q.n++, u = q * 16, B = Q.M, X = near1 ? 1 : L_SZ[kind * 3], Y = near1 ? 1 : L_SZ[kind * 3 + 1], Z = near1 ? 1 : L_SZ[kind * 3 + 2];
          B[u] = (M[0] * c - M[8] * e) * X; B[u + 1] = (M[1] * c - M[9] * e) * X; B[u + 2] = (M[2] * c - M[10] * e) * X; B[u + 3] = 0;
          B[u + 4] = M[4] * Y; B[u + 5] = M[5] * Y; B[u + 6] = M[6] * Y; B[u + 7] = 0;
          B[u + 8] = (M[0] * e + M[8] * c) * Z; B[u + 9] = (M[1] * e + M[9] * c) * Z; B[u + 10] = (M[2] * e + M[10] * c) * Z; B[u + 11] = 0;
          B[u + 12] = x; B[u + 13] = y; B[u + 14] = zz; B[u + 15] = 1;
          if (!near1) { Q.C[q * 3] = L_COL[kind * 3]; Q.C[q * 3 + 1] = L_COL[kind * 3 + 1]; Q.C[q * 3 + 2] = L_COL[kind * 3 + 2]; }
          if (near1) vn++;
        }
      } else if (lod === 3 && this.midB.n + 1 < MIDV_CAP) {
        // far off: the rack's dark shape, and in it the body of what it carries
        g[0] = 0.62; g[1] = 1.5; g[2] = 0.94; g[3] = RACK.foot; g[4] = 0.055; g[5] = 0.052; g[6] = 0.045; this._slab();
        if (l >= 0 && l !== EMPTY && cn > 0) { g[0] = 0.66; g[1] = 1.2 * (0.35 + 0.65 * full); g[2] = 0.8; g[3] = RACK.shelf[2] + 0.02; g[4] = L_COL[l * 3] * 0.75; g[5] = L_COL[l * 3 + 1] * 0.75; g[6] = L_COL[l * 3 + 2] * 0.75; this._slab(); }
      }
      // the light it gives, drawn a little toward the eye so nothing cuts it; the trolley's lamp, fore and aft
      const Q = this.light;
      if (gk > 0.01 && Q.n < Q.cap) {
        const e = d > 1 ? 0.55 / d : 0.5, gx = M[12] + M[4] * -1.35, gy = M[13] + M[5] * -1.35, gz = M[14] + M[6] * -1.35;
        p[0] = gx + (f[0] - gx) * e; p[1] = gy + (f[1] - gy) * e; p[2] = gz + (f[2] - gz) * e;
        { const e1 = A.up ? HUNG : 1; g[0] = (2.3 + 0.7 * Math.min(1, gk)) * e1; g[1] = 2.7 * e1; g[2] = gk * 0.95 * smooth(1.2, 6, d); g[3] = gr; g[4] = gg; g[5] = gb; this._glow(); }
      }
      if (d < 45 && !A.up && Q.n < Q.cap) {
        const sd = (f[0] - M[12]) * fx + (f[2] - M[14]) * fz > 0 ? 1 : -1;
        p[0] = M[12] + fx * 0.39 * sd; p[1] = M[13] - 0.165; p[2] = M[14] + fz * 0.39 * sd;
        { g[0] = 0.2; g[1] = 0.06; g[2] = z[WK] * 1.5; g[3] = z[WR]; g[4] = z[WG]; g[5] = z[WB]; this._glow(); }
        { g[0] = 0.55; g[1] = 0.4; g[2] = z[WK] * 0.32; g[3] = z[WR]; g[4] = z[WG]; g[5] = z[WB]; this._glow(); }
      }
    }
    if (lw > 0) { const q = this.vLL, a = light0 / lw, b = light1 / lw; q.x += Math.max(-0.02, Math.min(0.02, a - q.x)); q.y += Math.max(-0.02, Math.min(0.02, b - q.y)); if (N) { const pz = this._flat[0].z[PW]; q.z += Math.max(-0.02, Math.min(0.02, pz - q.z)); } }
    st[0] = near; st[1] = mid; st[2] = far; st[3] = vn; st[4] = this.midT.n + this.midB.n; st[7] = this.light.n;
  }
  // the scratch matrix as one more instance of a lit batch, its seams lit in the load's colour (_g: light, power, glow, colour)
  // (what these take in numbers comes in the scratch _g: a number handed to a call is made on the heap)
  _put(Q) {
    if (Q.n >= Q.cap) return;
    const g = this._g, q = Q.n++, u = q * 16, B = Q.M, M = this._M;
    for (let i = 0; i < 15; i++) B[u + i] = M[i];
    B[u + 3] = B[u + 7] = B[u + 11] = 0; B[u + 15] = 1;
    Q.A[q * 4] = g[0]; Q.A[q * 4 + 1] = g[1]; Q.A[q * 4 + 2] = g[2]; Q.A[q * 4 + 3] = g[3];
    Q.C[q * 3] = g[4]; Q.C[q * 3 + 1] = g[5]; Q.C[q * 3 + 2] = g[6];
  }
  _slab() {
    const a = this._g, w = a[0], h = a[1], d = a[2], y = a[3], r = a[4], g = a[5], b = a[6], Q = this.midB, q = Q.n++, u = q * 16, B = Q.M, M = this._M;
    B[u] = M[0] * w; B[u + 1] = M[1] * w; B[u + 2] = M[2] * w; B[u + 3] = 0; B[u + 4] = M[4] * h; B[u + 5] = M[5] * h; B[u + 6] = M[6] * h; B[u + 7] = 0; B[u + 8] = M[8] * d; B[u + 9] = M[9] * d; B[u + 10] = M[10] * d; B[u + 11] = 0;
    B[u + 12] = M[12] + M[4] * y; B[u + 13] = M[13] + M[5] * y; B[u + 14] = M[14] + M[6] * y; B[u + 15] = 1;
    Q.C[q * 3] = r; Q.C[q * 3 + 1] = g; Q.C[q * 3 + 2] = b;
  }
  // a soft light at _p, w by h, facing the eye
  _glow() {
    const a = this._g, w = a[0], h = a[1], k = a[2], r = a[3], g = a[4], b = a[5], Q = this.light;
    if (Q.n >= Q.cap || !(k > 0.004)) return;
    const q = Q.n++, u = q * 16, B = Q.M, f = this._fr, p = this._p;
    B[u] = f[3] * w; B[u + 1] = f[4] * w; B[u + 2] = f[5] * w; B[u + 3] = 0; B[u + 4] = f[6] * h; B[u + 5] = f[7] * h; B[u + 6] = f[8] * h; B[u + 7] = 0; B[u + 8] = f[9]; B[u + 9] = f[10]; B[u + 10] = f[11]; B[u + 11] = 0;
    B[u + 12] = p[0]; B[u + 13] = p[1]; B[u + 14] = p[2]; B[u + 15] = 1;
    Q.A[q * 4 + 3] = k; Q.C[q * 3] = r; Q.C[q * 3 + 1] = g; Q.C[q * 3 + 2] = b;
  }

  // a stretch of the seam along a rail's back: a soft streak turned about the rail to face the eye
  _seam(X, o) {
    const Q = this.light, q = Q.n++, u = q * 16, B = Q.M, f = this._fr, k = this._g[0], x = X[o + 9] + X[o + 3] * 0.13, y = X[o + 10] + X[o + 4] * 0.13, z = X[o + 11] + X[o + 5] * 0.13;
    const ax = X[o + 6], ay = X[o + 7], az = X[o + 8], ex = f[0] - x, ey = f[1] - y, ez = f[2] - z, w = ex * ex + ez * ez < 400 ? 0.11 : 0.18;
    let nx = ay * ez - az * ey, ny = az * ex - ax * ez, nz = ax * ey - ay * ex; const l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1; nx *= w / l; ny *= w / l; nz *= w / l;
    B[u] = ax * 1.15; B[u + 1] = ay * 1.15; B[u + 2] = az * 1.15; B[u + 3] = 0; B[u + 4] = nx; B[u + 5] = ny; B[u + 6] = nz; B[u + 7] = 0; B[u + 8] = 0; B[u + 9] = 1; B[u + 10] = 0; B[u + 11] = 0;
    B[u + 12] = x; B[u + 13] = y; B[u + 14] = z; B[u + 15] = 1;
    Q.A[q * 4 + 3] = k; Q.C[q * 3] = 0.3; Q.C[q * 3 + 1] = 0.95; Q.C[q * 3 + 2] = 0.55;
  }
  // a blade: three columns and a place from X at o (12 numbers), lit L0 L1 pw
  _blade(X, o) {
    const Q = this.blade, g = this._g;
    if (Q.n >= Q.cap) return;
    const q = Q.n++, u = q * 16, B = Q.M;
    B[u] = X[o]; B[u + 1] = X[o + 1]; B[u + 2] = X[o + 2]; B[u + 3] = 0; B[u + 4] = X[o + 3]; B[u + 5] = X[o + 4]; B[u + 6] = X[o + 5]; B[u + 7] = 0; B[u + 8] = X[o + 6]; B[u + 9] = X[o + 7]; B[u + 10] = X[o + 8]; B[u + 11] = 0;
    B[u + 12] = X[o + 9]; B[u + 13] = X[o + 10]; B[u + 14] = X[o + 11]; B[u + 15] = 1;
    Q.A[q * 4] = g[0]; Q.A[q * 4 + 1] = g[1]; Q.A[q * 4 + 2] = g[2]; Q.A[q * 4 + 3] = 0; Q.C[q * 3] = 0.3; Q.C[q * 3 + 1] = 0.8; Q.C[q * 3 + 2] = 0.5;
  }
  // the rails in sight: segments near and far, their seam, the chain that runs in them, sinews, hatches, the hoist's wheels
  _rails(net) {
    const f = this._fr, p = this._p, X = this._v, g = this._g;
    for (let i = 0; i < net.ways.length; i++) {
      const A = net.ways[i], z = A.z, S_ = A.seg, n = A.segN, up = A.up, pw = z[PW];
      if (!A.on || !S_) continue;
      // the seam: dim, dying with the deck's power, breathing with nothing
      const glow = (0.1 + 0.9 * pw) * pw * 0.8, run = (A.span ? fro(z[S], A.len) : z[S]) / A.segL, slip = (run - Math.floor(run)) * A.segL;
      for (let j = 0; j < n; j++) {
        const b = A.segBin[j];
        if (b === 0xffff || A.vis[b] === 0) continue;
        const o = j * 12, x = S_[o + 9], y = S_[o + 10], zz = S_[o + 11], dx = x - f[0], dy = y - f[1], dz = zz - f[2], dd = dx * dx + dy * dy + dz * dz;
        p[0] = x; p[1] = y; p[2] = zz;
        if (!this._inView()) continue;
        const L0 = A.bL[b * 2], L1 = A.bL[b * 2 + 1];
        if (!up && A.segW[j] === 0) {
          const Q = dd < LOD.rail * LOD.rail && this.rail.n < SEG_NEAR ? this.rail : this.railM;
          if (Q.n < Q.cap) {
            const q = Q.n++, u = q * 16, B = Q.M;
            for (let c = 0; c < 3; c++) { B[u + c * 4] = S_[o + c * 3]; B[u + c * 4 + 1] = S_[o + c * 3 + 1]; B[u + c * 4 + 2] = S_[o + c * 3 + 2]; B[u + c * 4 + 3] = 0; }
            B[u + 12] = x; B[u + 13] = y; B[u + 14] = zz; B[u + 15] = 1;
            Q.A[q * 4] = L0; Q.A[q * 4 + 1] = L1; Q.A[q * 4 + 2] = pw; Q.A[q * 4 + 3] = 0.1 * pw; Q.C[q * 3] = 0.36; Q.C[q * 3 + 1] = 1; Q.C[q * 3 + 2] = 0.6;
          }
          if (glow > 0.004 && this.light.n < LIGHTS - 700) { g[0] = glow; this._seam(S_, o); }
        }
        // the chain: two links a segment, one flat, one on edge, carried on by the way's own metres
        if (dd < (up ? 2500 : LOD.chain * LOD.chain)) {
          const kx = S_[o + 6], ky = S_[o + 7], kz = S_[o + 8], wide = up ? 0.2 : 0.075, deep = up ? 0.1 : 0.035, y0 = up ? 0 : 0.06;
          g[0] = L0; g[1] = L1; g[2] = pw;
          for (let c = 0; c < 2; c++) {
            const t = (c * 0.5 + slip / A.segL - 0.5) * SEG, l = SEG * 0.6, r = c === 0 ? wide : deep, h = c === 0 ? deep : wide;
            X[0] = S_[o] * r; X[1] = S_[o + 1] * r; X[2] = S_[o + 2] * r; X[3] = -kx * l; X[4] = -ky * l; X[5] = -kz * l; X[6] = S_[o + 3] * h; X[7] = S_[o + 4] * h; X[8] = S_[o + 5] * h;
            X[9] = x + kx * t + S_[o + 3] * y0; X[10] = y + ky * t + S_[o + 4] * y0; X[11] = zz + kz * t + S_[o + 5] * y0;
            this._blade(X, 0);
          }
        }
      }
      for (let j = 0; j < A.sinN; j++) {
        const b = A.sinBin[j], o = j * 12;
        if (A.vis[b] === 0) continue;
        p[0] = A.sin[o + 9]; p[1] = A.sin[o + 10]; p[2] = A.sin[o + 11];
        const dx = p[0] - f[0], dz = p[2] - f[2];
        if (dx * dx + dz * dz > 900 || !this._inView()) continue;
        g[0] = A.bL[b * 2]; g[1] = A.bL[b * 2 + 1]; g[2] = pw; this._blade(A.sin, o);
      }
      if (A.span) this._crane(A);
      for (let j = 0; j < A.hat.length; j++) { const h = A.hat[j]; if (A.vis[h.bin] !== 0) this._hatch(A, h, X); }
      for (let j = 0; j < A.wheels.length; j++) {
        const w = A.wheels[j], Q = w.flat ? this.turn : this.wheel;
        if (Q.n >= Q.cap || A.vis[w.bin] === 0) continue;
        const q = Q.n++, u = q * 16, B = Q.M, a = z[S] / w.r * w.dir, c = Math.cos(a) * w.r, s = Math.sin(a) * w.r, fx = A.face[0], fz = A.face[1], rx = -fz, rz = fx;
        if (w.flat) { B[u] = c; B[u + 1] = 0; B[u + 2] = s; B[u + 3] = 0; B[u + 4] = 0; B[u + 5] = w.r; B[u + 6] = 0; B[u + 7] = 0; B[u + 8] = -s; B[u + 9] = 0; B[u + 10] = c; B[u + 11] = 0; } else {
        B[u] = fx * c; B[u + 1] = s; B[u + 2] = fz * c; B[u + 3] = 0; B[u + 4] = -fx * s; B[u + 5] = c; B[u + 6] = -fz * s; B[u + 7] = 0; B[u + 8] = rx * w.r; B[u + 9] = 0; B[u + 10] = rz * w.r; B[u + 11] = 0; }
        B[u + 12] = w.p[0]; B[u + 13] = w.p[1]; B[u + 14] = w.p[2]; B[u + 15] = 1;
        Q.A[q * 4] = A.bL[w.bin * 2]; Q.A[q * 4 + 1] = A.bL[w.bin * 2 + 1]; Q.A[q * 4 + 2] = pw; Q.A[q * 4 + 3] = 0.1 * pw; Q.C[q * 3] = 0.36; Q.C[q * 3 + 1] = 1; Q.C[q * 3 + 2] = 0.6;
      }
    }
    this.stat[5] = this.rail.n + this.railM.n; this.stat[6] = this.blade.n;
  }
  // where a crane's grab hangs now: _p = its place on the girder and the way the crane travels, _s1 = the girder's metre of the line.
  // Both only from the metres it has run, so it stands when the line stands
  _grab(A) {
    const p = this._p, S_ = A.z[S], o = (A.span - 1) * 0.8 * Math.sin(S_ / A.len * Math.PI * A.trips);
    this._s1[0] = fro(S_, A.len); atI(A.F, this._s1, 0, p, 0);
    const h = Math.sqrt(p[3] * p[3] + p[5] * p[5]) || 1; p[3] /= h; p[5] /= h;
    p[6] = o; p[0] += p[5] * o; p[2] -= p[3] * o;
  }
  // a crane: a girder of the rail's own bone across the hall, a trolley at each end on its rail and one on the girder with a grab of
  // four horn claws drawn up under it, that holds one vessel of what it carries (all of it within 0.6 m under the line: racks run below)
  _crane(A) {
    const p = this._p, g = this._g, X = this._v, f = this._fr, z = A.z; this._grab(A);
    const fx = p[3], fz = p[5], rx = fz, rz = -fx, o = p[6], cx = p[0] - rx * o, cz = p[2] - rz * o, gx = p[0], gz = p[2], y = p[1], yg = y + GIRD, w = A.span - 0.2, n = Math.max(1, Math.round(2 * w / SEG)), l = 2 * w / n, b = Math.min(A.nb - 1, this._s1[0] / A.bl | 0), L0 = A.bL[b * 2], L1 = A.bL[b * 2 + 1], pw = z[PW];
    if (A.vis[b] === 0) return;
    const dx = cx - f[0], dz = cz - f[2], Q = dx * dx + dz * dz < LOD.rail * LOD.rail && this.rail.n + n < SEG_NEAR ? this.rail : this.railM;
    for (let i = 0; i < n; i++) {
      const t = -w + (i + 0.5) * l, k = l / SEG * 1.004;
      p[0] = cx + rx * t; p[1] = yg; p[2] = cz + rz * t;
      if (Q.n >= Q.cap || !this._inView()) continue;
      const q = Q.n++, u = q * 16, B = Q.M;
      B[u] = -fx; B[u + 1] = 0; B[u + 2] = -fz; B[u + 3] = 0; B[u + 4] = 0; B[u + 5] = 1; B[u + 6] = 0; B[u + 7] = 0; B[u + 8] = rx * k; B[u + 9] = 0; B[u + 10] = rz * k; B[u + 11] = 0; B[u + 12] = p[0]; B[u + 13] = yg; B[u + 14] = p[2]; B[u + 15] = 1;
      Q.A[q * 4] = L0; Q.A[q * 4 + 1] = L1; Q.A[q * 4 + 2] = pw; Q.A[q * 4 + 3] = 0.1 * pw; Q.C[q * 3] = 0.36; Q.C[q * 3 + 1] = 1; Q.C[q * 3 + 2] = 0.6;
    }
    const T_ = this.trolley;
    for (let i = -1; i < 2 && T_.n < CRANES * 3; i++) {                  // the ends' trolleys along the rails, the middle one along the girder
      const mid = i === 0, ax = mid ? rx : fx, az = mid ? rz : fz; p[0] = mid ? gx : cx + rx * w * i; p[1] = mid ? yg : y; p[2] = mid ? gz : cz + rz * w * i;
      if (!this._inView()) continue;
      const q = T_.n++, u = q * 16, B = T_.M;
      B[u] = az; B[u + 1] = 0; B[u + 2] = -ax; B[u + 3] = 0; B[u + 4] = 0; B[u + 5] = 1; B[u + 6] = 0; B[u + 7] = 0; B[u + 8] = ax; B[u + 9] = 0; B[u + 10] = az; B[u + 11] = 0; B[u + 12] = p[0]; B[u + 13] = p[1]; B[u + 14] = p[2]; B[u + 15] = 1;
      T_.A[q * 4] = L0; T_.A[q * 4 + 1] = L1; T_.A[q * 4 + 2] = pw; T_.A[q * 4 + 3] = 0.25 * z[WK]; T_.C[q * 3] = z[WR]; T_.C[q * 3 + 1] = z[WG]; T_.C[q * 3 + 2] = z[WB];
    }
    p[0] = gx; p[1] = yg; p[2] = gz;
    if (!this._inView()) return;
    const load = A.cl[0], held = load >= 0 && load !== EMPTY && A.cn[0] > 0, top = y - 0.24, foot = y - 0.6, wide = held ? 0.17 : 0.07;
    g[0] = L0; g[1] = L1; g[2] = pw;
    for (let i = 0; i < 4; i++) {
      const a = (i + 0.5) / 4 * TAU, c = Math.cos(a), s = Math.sin(a);
      X[0] = s * 0.08; X[1] = 0; X[2] = -c * 0.08; X[3] = c * (0.13 - wide); X[4] = top - foot; X[5] = s * (0.13 - wide); X[6] = c * 0.045; X[7] = 0; X[8] = s * 0.045; X[9] = gx + c * 0.13; X[10] = top; X[11] = gz + s * 0.13;
      this._blade(X, 0);
    }
    if (!held) return;
    const V_ = L_MID[load] === 1 ? this.midB : this.midT;
    if (V_.n >= V_.cap) return;
    const k = Math.min(0.24 / Math.max(L_SZ[load * 3], L_SZ[load * 3 + 2]), 0.3 / L_SZ[load * 3 + 1]), q = V_.n++, u = q * 16, B = V_.M, sx = L_SZ[load * 3] * k, sy = L_SZ[load * 3 + 1] * k, sz = L_SZ[load * 3 + 2] * k;
    B[u] = rx * sx; B[u + 1] = 0; B[u + 2] = rz * sx; B[u + 3] = 0; B[u + 4] = 0; B[u + 5] = sy; B[u + 6] = 0; B[u + 7] = 0; B[u + 8] = fx * sz; B[u + 9] = 0; B[u + 10] = fz * sz; B[u + 11] = 0; B[u + 12] = gx; B[u + 13] = foot + 0.02; B[u + 14] = gz; B[u + 15] = 1;
    V_.C[q * 3] = L_COL[load * 3]; V_.C[q * 3 + 1] = L_COL[load * 3 + 1]; V_.C[q * 3 + 2] = L_COL[load * 3 + 2];
  }
  // a hatch: its frame, and nine leaves of baleen that a rack pushes aside and that fall back after it
  _hatch(A, h, X) {
    const p = this._p, g = this._g, T = this._t[2], z = A.z, f = this._fr, st = h.st, b = h.bin, L0 = A.bL[b * 2], L1 = A.bL[b * 2 + 1], pw = z[PW], dt = Math.min(0.05, this._t[1]);
    p[0] = h.p[0]; p[1] = h.p[1] - 1; p[2] = h.p[2];
    // the nearest slot to the wall and how far it is (slots stand a pitch apart: no search)
    let r = (h.s - z[S]) / A.pitch, k = Math.floor(r + 0.5), d = (r - k) * A.pitch;
    k %= A.slots; if (k < 0) k += A.slots;
    const on = A.use[k] >= 0 || A.rl[k] !== RIDE_NONE ? 1 : 0, want = on * (1 - smooth(0.45, 1.05, d < 0 ? -d : d)), a = h.a, dir = z[V] < 0 ? -1 : 1;
    a[1] += (-60 * (a[0] - want) - 7 * a[1]) * dt; a[0] += a[1] * dt;
    if (!this._inView()) return;
    const Q = this.gate;
    if (Q.n < Q.cap) {
      const q = Q.n++, u = q * 16, B = Q.M, nx = h.f[0] * h.n, nz = h.f[1] * h.n;
      B[u] = nz; B[u + 1] = 0; B[u + 2] = -nx; B[u + 3] = 0; B[u + 4] = 0; B[u + 5] = 1; B[u + 6] = 0; B[u + 7] = 0; B[u + 8] = nx; B[u + 9] = 0; B[u + 10] = nz; B[u + 11] = 0;
      B[u + 12] = h.p[0]; B[u + 13] = h.p[1]; B[u + 14] = h.p[2]; B[u + 15] = 1;
      Q.A[q * 4] = L0; Q.A[q * 4 + 1] = L1; Q.A[q * 4 + 2] = pw; Q.A[q * 4 + 3] = 0.12 * pw; Q.C[q * 3] = 0.3; Q.C[q * 3 + 1] = 0.9; Q.C[q * 3 + 2] = 0.5;
    }
    for (let o = 0; o < st.length; o += 13) { const lit = st[o + 12]; g[0] = L0 * lit; g[1] = L1 * lit; g[2] = pw * lit; this._blade(st, o); }
    const fx = h.f[0], fz = h.f[1], rx = fz, rz = -fx, dx = f[0] - p[0], dz = f[2] - p[2];
    if (dx * dx + dz * dz > 1600) return;
    g[0] = L0 * 0.55; g[1] = L1 * 0.55; g[2] = pw;
    for (let i = 0; i < 9; i++) {
      const u = (i - 4) / 4, w = a[0] * (1.05 - 0.2 * Math.abs(u)) + Math.sin(T * 0.9 + i * 1.7) * 0.012, sw = w * dir, out = a[0] * u * 0.16;
      const l = 2.0 - 0.12 * ((i * 5) % 3), sn = Math.sin(sw), cs = Math.cos(sw), t = 0.2 * h.n;
      X[0] = rx * 0.15; X[1] = 0; X[2] = rz * 0.15;
      X[3] = -(fx * sn + rx * out) * l; X[4] = cs * l; X[5] = -(fz * sn + rz * out) * l;
      X[6] = fx * 0.03 * cs; X[7] = 0.03 * sn; X[8] = fz * 0.03 * cs;
      X[9] = h.p[0] + rx * u * 0.6 + fx * t; X[10] = h.p[1] - 0.26 + 0.05 * (i & 1); X[11] = h.p[2] + rz * u * 0.6 + fz * t;
      this._blade(X, 0);
    }
  }
  _send() {
    for (let i = 0; i < this.sets.length; i++) {
      const Q = this.sets[i], n = Q.n, m = Q.m, on = n > 0;
      if (m.visible !== on) m.visible = on;
      m.count = n;
      if (!on) continue;
      for (let j = 0; j < Q.up.length; j++) {
        const a = Q.up[j][0], r = Q.up[j][1];
        r.count = n * a.itemSize;
        if (a.updateRanges && a.updateRanges.length === 0) a.updateRanges.push(r);
        a.needsUpdate = true;
      }
    }
  }
  // what the frame draws: {racks, rails: draw calls, tris: of racks and loads, railTris} (tests, the gallery)
  budget() {
    const R = { racks: 0, rails: 0, tris: 0, railTris: 0 }, rails = new Set([this.rail, this.railM, this.blade, this.gate, this.wheel, this.turn]);
    for (const Q of this.sets) { if (!Q.n) continue; const t = Q.n * Q.m.geometry.index.count / 3; if (rails.has(Q)) { R.rails++; R.railTris += t; } else { R.racks++; R.tris += t; } }
    return R;
  }
  dispose() {
    if (this.group.parent) this.group.parent.remove(this.group);
    for (const Q of this.sets) { Q.m.geometry.dispose(); Q.m.dispose(); }
    this.sets = []; this.nets.clear(); this.list = []; this.raws.clear(); this.msgs.clear();
  }
}

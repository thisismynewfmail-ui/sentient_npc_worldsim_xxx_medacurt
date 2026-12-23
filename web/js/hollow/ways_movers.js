// The Ways' other movers (design/transport.md section 2: W5 raised belts, W6 small throats, W8 bucket ropes, W9 screws, W11
// pumps on the mains, W12 the Drones' back-racks) and the loading arms' bodies (ways_arms.js is their anatomy and conduct).
//
//   makeMovers(hub, env)   one part a hub: {update(dt, camera), onMsg(m), onFx(m), dispose(), buildNow(), stats,
//                          holding(hive, way, slot), carrying(hive, way, slot), taken(hive, way, slot)}. See interface notes
//                          at its class
//
// Everything moves by the server's word: a way's metres run by the closed form of design 3.2 from the `ways` message (S, v0,
// v1, tau), so a belt, a rope, a screw and a canister slow, stand and start with the line that drives them, and what hangs on
// a slot is what the stock really fills (3.3) or what a machine really made (`ride`). With no word yet a way stands still.
//
// What it draws, all in the hub's own materials (no program of its own): a deck's fixed work merged into three meshes (bone,
// cartilage, glass) and five instancers shared by every hive - ribs of dark chitin (a belt's slats, a screw's blade, claws,
// joints, pump shoes), limbs of bone, carriers (cassettes, buckets, back-racks), and the goods in two shapes. Only what is
// within SEE metres and on a deck the camera sees. Nothing is made in a frame: typed scratch, matrices written in place, no
// number handed to a call. Fail soft: junk ways, stations, resources draw nothing and throw nothing.
import * as THREE from 'three';
import { sweep, latheX, ribBand, longBone, boneKnot, rootFlare, mergeX, withAttr, rawCol, seeded, cyl } from './biomech.js';
import { APPLY, makeMaterials, makeUniforms, deviceTextures } from './bmat.js';
import { pumpSites } from './conduits.js';
import { deckAtY } from './decks.js';
import { backRack } from './chores.js';
import * as ARM from './ways_arms.js';

const SEE = 46, FINE = 17;             // m: nothing past SEE; claws, tendons and every other slat only within FINE
const BUILD_MS = 2.5;                  // a frame's share of building the fixed work and planning arms
const NEAR_R = 200;                    // a hive's movers are made within this of the camera ...
const FREE_R = 280;                    // ... and let go beyond this
const MOST_WAYS = 128, MOST_SLOTS = 1024, MOST_ST = 64, MOST_PTS = 256, MOST_ARMS = 160;
const SLAT = 0.25, SCREW = 0.5, SCREW_N = 9;          // m between a belt's slats; a screw's pitch, and its blades a turn
const DROOP = 0.28, SPAN = 5.2;        // the rope's sag between two yokes, and how far apart they hang
const CAP = { ribs: 760, limbs: 340, carts: 120, flasks: 200, cases: 160 };
const TAU = Math.PI * 2;
const fin = (v) => typeof v === 'number' && v - v === 0;
const LINK_W = new Float64Array([0.16, 0.12, 0.125]);                      // the links' breadth: the upper one, a hook's boom, the lower one
const c01 = (v) => (v > 0 ? (v < 1 ? v : 1) : 0);
const isPt = (p) => Array.isArray(p) && p.length >= 3 && fin(p[0]) && fin(p[1]) && fin(p[2]) && Math.abs(p[0]) < 1e7 && Math.abs(p[1]) < 1e4 && Math.abs(p[2]) < 1e7;
const now = () => (typeof performance !== 'undefined' ? performance.now() : 0);
const str = (s) => (typeof s === 'string' && s.length && s.length <= 96 ? s : null);
const mod = (a, n) => { const r = a % n; return r < 0 ? r + n : r; };

// ------------------------------------------------------------------------------------------------- the goods
// a resource's look here (until its own vessel is there: vessels.js): the shape (0 a stoppered flask, 1 a banded case), its
// width and height (m), its colour. An unknown one is a plain case
const G = (shape, w, h, r, g, b) => ({ shape, w, h, c: [r, g, b] });
export const GOODS = Object.freeze({
  haem: G(0, 0.16, 0.32, 0.34, 0.015, 0.03), ichor: G(0, 0.15, 0.32, 0.5, 0.62, 0.16), serum: G(0, 0.11, 0.3, 0.86, 0.78, 0.5), gel: G(0, 0.2, 0.28, 0.72, 0.84, 0.86),
  bloom: G(0, 0.15, 0.3, 0.2, 0.03, 0.07), medicine: G(0, 0.12, 0.24, 0.32, 0.75, 0.62), lumen: G(0, 0.15, 0.3, 0.6, 0.86, 1.0), voices: G(0, 0.16, 0.26, 0.58, 0.46, 0.85),
  empty: G(0, 0.15, 0.3, 0.09, 0.12, 0.11), water: G(0, 0.18, 0.3, 0.24, 0.5, 0.66), sap: G(0, 0.17, 0.3, 0.75, 0.38, 0.08),
  clotsilk: G(0, 0.17, 0.26, 0.55, 0.2, 0.1), silk: G(0, 0.16, 0.28, 0.17, 0.09, 0.27),
  salt: G(1, 0.2, 0.22, 0.82, 0.84, 0.86), resin: G(1, 0.2, 0.2, 0.72, 0.36, 0.06), plates: G(1, 0.3, 0.12, 0.1, 0.12, 0.13), gems: G(1, 0.22, 0.12, 0.25, 0.75, 0.55),
  geodes: G(1, 0.26, 0.2, 0.46, 0.36, 0.6), crowns: G(1, 0.24, 0.14, 0.62, 0.52, 0.24), food: G(1, 0.26, 0.2, 0.42, 0.33, 0.2), tools: G(1, 0.3, 0.16, 0.22, 0.24, 0.26),
  designs: G(1, 0.22, 0.26, 0.3, 0.36, 0.42), hoard: G(1, 0.3, 0.24, 0.3, 0.2, 0.14), census: G(1, 0.2, 0.26, 0.5, 0.5, 0.42), towndust: G(1, 0.2, 0.18, 0.4, 0.36, 0.3),
  crate: G(1, 0.3, 0.24, 0.2, 0.17, 0.13), hands: G(1, 0.24, 0.14, 0.36, 0.35, 0.32), mimic: G(1, 0.24, 0.14, 0.36, 0.35, 0.32),   // (closed cases: what is in them is never seen)
});
const RES = Object.keys(GOODS), RES_I = Object.fromEntries(RES.map((r, i) => [r, i]));
const resI = (r) => (typeof r === 'string' && Object.prototype.hasOwnProperty.call(RES_I, r) ? RES_I[r] : RES_I.crate);
const EMPTY = RES_I.empty, GN = RES.length;
const G_SHAPE = new Uint8Array(GN), G_W = new Float64Array(GN), G_H = new Float64Array(GN), G_C = new Float32Array(GN * 3);
RES.forEach((r, i) => { const g = GOODS[r]; G_SHAPE[i] = g.shape; G_W[i] = g.w; G_H[i] = g.h; const c = rawCol(...g.c); G_C[i * 3] = c.r; G_C[i * 3 + 1] = c.g; G_C[i * 3 + 2] = c.b; });

// ------------------------------------------------------------------------------------------------- the path (design 3.2)
// the polygon of a way with its corners rounded, by the server's own rule (sentient/hollow/ways_path.py; tests/ways_vectors.json
// holds both to it): straight stretches and arcs, thirteen numbers each. A corner wants rc * tan(turn / 2) off its two sides; two
// corners that want more of a side than it has share it in proportion. A loop's metres begin after its first corner's arc
export function fillet(pts, loop) {
  const P = [];
  for (const p of (Array.isArray(pts) ? pts : []).slice(0, MOST_PTS)) {
    if (!isPt(p)) return null;
    const l = P[P.length - 1];
    if (!l || Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]) > 1e-6) P.push(p);
  }
  if (loop && P.length > 2 && Math.hypot(P[0][0] - P[P.length - 1][0], P[0][1] - P[P.length - 1][1], P[0][2] - P[P.length - 1][2]) < 1e-6) P.pop();
  const n = P.length;
  if (n < 2 || (loop && n < 3)) return null;
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], len = (a) => Math.hypot(a[0], a[1], a[2]);
  const sides = loop ? n : n - 1, D = [], Ls = [];
  for (let i = 0; i < sides; i++) { const d = sub(P[(i + 1) % n], P[i]), l = len(d); D.push(d.map((x) => x / l)); Ls.push(l); }
  const cut = new Array(n).fill(0), arcs = new Array(n).fill(null), want = new Array(n).fill(0), turn = new Array(n).fill(null);
  for (let i = loop ? 0 : 1; i < (loop ? n : n - 1); i++) {
    const a = (i - 1 + sides) % sides, b = i % sides, d1 = D[a], d2 = D[b], rc = fin(P[i][3]) ? P[i][3] : 0;
    const dot = Math.max(-1, Math.min(1, d1[0] * d2[0] + d1[1] * d2[1] + d1[2] * d2[2])), phi = Math.acos(dot);
    if (!(rc > 0) || phi < 1e-6 || Math.PI - phi < 1e-6) continue;
    turn[i] = { a, b, d1, d2, dot, phi, t: Math.tan(phi / 2) }; want[i] = rc * turn[i].t;
  }
  const give = Ls.map((l, i) => { const w = want[i] + want[(i + 1) % n]; return w > l ? l / w : 1; });
  for (let i = 0; i < n; i++) {
    if (!turn[i]) continue;
    const { a, b, d1, d2, dot, phi, t } = turn[i], L = want[i] * Math.min(give[a], give[b]), r = L / t;
    if (!(L >= 1e-9)) continue;
    cut[i] = L;
    const s = [P[i][0] - d1[0] * L, P[i][1] - d1[1] * L, P[i][2] - d1[2] * L], nn = [d2[0] - d1[0] * dot, d2[1] - d1[1] * dot, d2[2] - d1[2] * dot], nl = len(nn);
    const nv = nn.map((x) => x / nl);
    arcs[i] = { r, phi, c: [s[0] + nv[0] * r, s[1] + nv[1] * r, s[2] + nv[2] * r], u: nv.map((x) => -x * r), v: d1.map((x) => x * r) };
  }
  const rows = [];
  let s = 0;
  const line = (i) => {
    const j = (i + 1) % n, l = Ls[i] - cut[i] - cut[j], d = D[i];
    if (l > 1e-9) { rows.push([s, l, 0, P[i][0] + d[0] * cut[i], P[i][1] + d[1] * cut[i], P[i][2] + d[2] * cut[i], d[0], d[1], d[2], 0, 0, 0, 0]); s += l; }
  };
  const arc = (i) => { const a = arcs[i]; if (a) { rows.push([s, a.r * a.phi, a.r, ...a.c, ...a.u, ...a.v, 0]); s += a.r * a.phi; } };
  for (let i = 0; i < sides; i++) { line(i); if (loop || i + 1 < n - 1) arc((i + 1) % n); }
  if (!rows.length) return null;
  const W = 13, seg = new Float64Array(rows.length * W);
  rows.forEach((r, i) => seg.set(r, i * W));
  return { seg, n: rows.length, len: s, hint: 0, W };
}
// the point and unit tangent at Q[0] metres along a path: into Q[1..3] and Q[4..6]
export function pathAtQ(path, Q) {
  const g = path.seg, W = path.W, s = Q[0];
  let i = path.hint;
  if (i >= path.n || g[i * W] > s) i = 0;
  while (i < path.n - 1 && g[(i + 1) * W] <= s) i++;
  path.hint = i;
  const o = i * W, d = s - g[o], r = g[o + 2];
  if (r === 0) {
    Q[1] = g[o + 3] + g[o + 6] * d; Q[2] = g[o + 4] + g[o + 7] * d; Q[3] = g[o + 5] + g[o + 8] * d;
    Q[4] = g[o + 6]; Q[5] = g[o + 7]; Q[6] = g[o + 8];
  } else {
    const a = d / r, c = Math.cos(a), k = Math.sin(a);
    Q[1] = g[o + 3] + g[o + 6] * c + g[o + 9] * k; Q[2] = g[o + 4] + g[o + 7] * c + g[o + 10] * k; Q[3] = g[o + 5] + g[o + 8] * c + g[o + 11] * k;
    Q[4] = (g[o + 9] * c - g[o + 6] * k) / r; Q[5] = (g[o + 10] * c - g[o + 7] * k) / r; Q[6] = (g[o + 11] * c - g[o + 8] * k) / r;
  }
}
// the metres a way has run t seconds after its word (v0 toward v1 with the time constant tau)
export const metres = (S0, v0, v1, tau, t) => S0 + v1 * t + (v0 - v1) * tau * (1 - Math.exp(-t / tau));
// a slot's draw (design 3.3; ways_path.py): a 32-bit mix of the way's index and the slot's
export function mix32(i, k) {
  let h = (Math.imul(i + 1, 0x9e3779b1) ^ Math.imul(k + 1, 0x85ebca77)) >>> 0;
  h = Math.imul(h ^ (h >>> 16), 0x85ebca6b) >>> 0; h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}
// what hangs there by the rule: {gap, empty, res, u}. mix: [[resource, weight], ...]
export function slotRule(i, k, mix) {
  const h = mix32(i, k), o = { gap: h % 9 === 0, empty: false, res: null, u: (h >>> 16) / 65536 };
  if (o.gap) return o;
  let w = 0;
  for (const q of mix) w += Math.floor(q[1]);
  if (!(w > 0)) { o.empty = true; return o; }
  let r = Math.floor((h & 0xfff) * w / 4096);
  for (const q of mix) { r -= Math.floor(q[1]); if (r < 0) { o.res = q[0]; break; } }
  o.empty = (h >>> 8) % 7 === 0;
  return o;
}
// how much of a full carrier it shows at a store of q (0..1)
export const shownOf = (N, q, u) => { const x = (q * 1.15 - u) * 3 + 0.5; return Math.floor(N * (x > 0 ? x < 1 ? x : 1 : 0) + 0.5); };

// ------------------------------------------------------------------------------------------------- a way as this browser runs it
const L_S0 = 0, L_V0 = 1, L_V1 = 2, L_TAU = 3, L_AGE = 4, L_ERR = 5, L_S = 6, L_V = 7, L_A = 8, L_ON = 9, L_AT = 10;
const MINE = { belt: 1, post: 2, rope: 3, auger: 4 };
const ON_IT = { belt: 3, post: 1, rope: 3, auger: 1 };          // how many pieces a slot of mine carries
class Way {
  constructor(P, m, i, env) {
    this.P = P; this.id = str(m.id); this.i = i; this.m = m.m; this.t = MINE[m.m] || 0;
    this.path = fillet(m.pts, !!m.loop);
    this.ok = !!(this.id && this.path && this.path.len > 0.5 && this.path.len < 20000);
    if (!this.ok) return;
    // (every field from the start: ways of one shape are read without a detour)
    this.loop = !!m.loop; this.len = this.path.len; this.near = false; this.far = false; this.twin = null; this.mark = null; this.ax = null; this.spans = null;
    const pitch = fin(m.pitch) && m.pitch > 0.2 ? m.pitch : 2;
    this.slots = Math.max(1, Math.min(MOST_SLOTS, fin(m.slots) && m.slots >= 1 ? Math.floor(m.slots) : Math.floor(this.len / pitch)));
    this.pitch = this.len / this.slots;
    this.L = new Float64Array(11); this.L[L_TAU] = 1;
    this.deck = 0; this.st = 'halt';
    this.rock = (Array.isArray(m.rock) ? m.rock : []).filter((r) => Array.isArray(r) && fin(r[0]) && fin(r[1]) && r[1] > r[0]).slice(0, 32);
    this.rockA = Float64Array.from(this.rock.flatMap((r) => [r[0], r[1]]));
    // its mouths in the walls: [the line's point on the wall's face, out of the rock into the hall]; where the plan names none,
    // the ends of its stretches in the rock
    this.hatch = [];
    const H = Array.isArray(m.hatch) ? m.hatch.filter((h) => h && typeof h === 'object' && isPt(h.p) && Array.isArray(h.n) && fin(h.n[0]) && fin(h.n[1]) && Math.hypot(h.n[0], h.n[1]) > 0.5).slice(0, 64) : [];
    if (H.length) for (const h of H) { const l = Math.hypot(h.n[0], h.n[1]); this.hatch.push([h.p, [h.n[0] / l, h.n[1] / l]]); } else {
      const Z = new Float64Array(8);
      for (const r of this.rock) for (const e of [0, 1]) {
        if (!this.loop && (e ? r[1] >= this.len - 0.1 : r[0] <= 0.1)) continue;
        Z[0] = mod(r[e], this.len); pathAtQ(this.path, Z);
        const l = Math.hypot(Z[4], Z[6]), g = e ? 1 : -1;
        if (l > 0.3) this.hatch.push([[Z[1], Z[2], Z[3]], [Z[4] / l * g, Z[6] / l * g]]);
      }
    }
    // what each slot carries by the rule: its resource, its threshold, whether it is a gap or a carrier of empties
    const mix = (Array.isArray(m.mix) ? m.mix : []).filter((r) => Array.isArray(r) && str(r[0]) && fin(r[1]) && r[1] > 0).slice(0, 16);
    const n = this.slots;
    this.res = new Uint8Array(n).fill(EMPTY); this.name = new Array(n).fill('empty'); this.u = new Float32Array(n).fill(2); this.gap = new Uint8Array(n);
    this.shown = new Uint8Array(n); this.ride = new Uint8Array(n); this.rideRes = new Uint8Array(n); this.rideName = new Array(n).fill(null);
    this.hold = new Uint8Array(n); this.took = new Uint8Array(n); this.fresh = new Uint8Array(n).fill(1);
    this.due = new Float32Array(n);                              // (metres until a ride is aboard: until then its own store hangs there)
    this.lent = new Uint8Array(n); this.lentName = new Array(n).fill(null);     // (a machine's goods hung on another slot than the one named)
    for (let k = 0; k < n; k++) {
      let r = null;
      if (typeof env.slot === 'function') { try { r = env.slot(this, k); } catch (e) { r = null; } }
      if (!r || typeof r !== 'object') r = slotRule(i, k, mix);
      if (r.gap || (!r.empty && !str(r.res))) this.gap[k] = 1;
      else if (!r.empty) { this.res[k] = resI(r.res); this.name[k] = r.res; this.u[k] = fin(r.u) ? c01(r.u) : 0.5; }
    }
    this.most = ON_IT[m.m] || 6;
    // its stations, in order along it
    this.sts = [];
    for (const s of (Array.isArray(m.st) ? m.st : []).slice(0, MOST_ST)) {
      if (!s || typeof s !== 'object' || !fin(s.s) || s.s < -1 || s.s > this.len + 1) continue;
      this.sts.push({ s: mod(s.s, this.len), dev: str(s.dev), do: ['load', 'drop', 'both'].includes(s.do) ? s.do : 'both', p: isPt(s.p) ? s.p : null,
        res: (Array.isArray(s.res) ? s.res : [s.res]).filter(str), arm: str(s.arm), id: str(s.id) });
    }
    this.sts.sort((a, b) => a.s - b.s);
    const Q = new Float64Array(8);
    Q[0] = 0; pathAtQ(this.path, Q);
    const d = fin(m.deck) ? m.deck : deckAtY(P, Q[2]);
    this.deck = d >= 0 && d < 4 ? Math.floor(d) : 0;
    const b = this.box = [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity];
    for (let s = 0; s < this.len; s += 1) { Q[0] = s; pathAtQ(this.path, Q); for (let a = 0; a < 3; a++) { b[a] = Math.min(b[a], Q[1 + a] - 1.5); b[a + 3] = Math.max(b[a + 3], Q[1 + a] + 1.5); } }
  }
  inRock(s) { for (let i = 0; i < this.rock.length; i++) { const r = this.rock[i]; if (s > r[0] && s < r[1]) return true; } return false; }
}

// ------------------------------------------------------------------------------------------------- an instancer, and the scratch
class Pool {
  constructor(geo, mat, dv, cap, colors, group, name) {
    const m = this.mesh = new THREE.InstancedMesh(geo, mat, cap);
    m.name = name; m.userData.dv = dv; m.onBeforeRender = APPLY; m.frustumCulled = false; m.visible = false; m.count = 0; m.matrixAutoUpdate = false;
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    if (colors) { m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3); m.instanceColor.setUsage(THREE.DynamicDrawUsage); }
    this.a = m.instanceMatrix.array; this.c = colors ? m.instanceColor.array : null;
    this.cap = cap; this.n = 0;
    group.add(m);
  }
  flush() {
    const m = this.mesh, on = this.n > 0;
    m.count = this.n; if (m.visible !== on) m.visible = on;
    if (on) { m.instanceMatrix.needsUpdate = true; if (this.c) m.instanceColor.needsUpdate = true; }
    this.n = 0;
  }
}
// B: a frame to write - its place, then its three axes (each as long as its scale); E: a span - from, to, its width, its
// thickness, a hint for its broad side; Q: pathAtQ's
const B = new Float64Array(12), E = new Float64Array(11), Q = new Float64Array(8);
// V: what the camera sees: its forward line and its four side planes through its own place (x, y, z each, turned inwards), then
// its place; V[15] 1 while they stand. What lies wholly outside is not drawn (a hand's breadth of a frame's turning allowed for)
const V = new Float64Array(20), VM = new THREE.Matrix4();
function sight(cam) {
  V[15] = 0;
  const q = cam && cam.projectionMatrix && cam.projectionMatrix.elements;
  if (!q || !cam.quaternion || !cam.isPerspectiveCamera || !(q[0] > 0) || !(q[5] > 0)) return;
  const e = VM.makeRotationFromQuaternion(cam.quaternion).elements, nx = Math.sqrt(1 + q[0] * q[0]), ny = Math.sqrt(1 + q[5] * q[5]);
  for (let i = 0; i < 3; i++) {
    const r = e[i], u = e[i + 4], f = -e[i + 8];
    V[i] = (f + r * q[0]) / nx; V[i + 3] = (f - r * q[0]) / nx; V[i + 6] = (f + u * q[5]) / ny; V[i + 9] = (f - u * q[5]) / ny;
  }
  V[12] = cam.position.x; V[13] = cam.position.y; V[14] = cam.position.z; V[15] = 1;
}
function put(I) {
  if (I.n >= I.cap) return;
  if (V[15]) {
    const x = B[0] - V[12], y = B[1] - V[13], z = B[2] - V[14], m = -0.5 - 0.06 * Math.sqrt(x * x + y * y + z * z) - Math.sqrt(B[3] * B[3] + B[4] * B[4] + B[5] * B[5] + B[6] * B[6] + B[7] * B[7] + B[8] * B[8] + B[9] * B[9] + B[10] * B[10] + B[11] * B[11]);
    if (x * V[0] + y * V[1] + z * V[2] < m || x * V[3] + y * V[4] + z * V[5] < m || x * V[6] + y * V[7] + z * V[8] < m || x * V[9] + y * V[10] + z * V[11] < m) return;
  }
  const a = I.a, o = I.n++ * 16;
  a[o] = B[3]; a[o + 1] = B[4]; a[o + 2] = B[5]; a[o + 3] = 0; a[o + 4] = B[6]; a[o + 5] = B[7]; a[o + 6] = B[8]; a[o + 7] = 0;
  a[o + 8] = B[9]; a[o + 9] = B[10]; a[o + 10] = B[11]; a[o + 11] = 0; a[o + 12] = B[0]; a[o + 13] = B[1]; a[o + 14] = B[2]; a[o + 15] = 1;
}
function span(I) {
  const yx = E[3] - E[0], yy = E[4] - E[1], yz = E[5] - E[2], l2 = yx * yx + yy * yy + yz * yz;
  if (!(l2 > 1e-10)) return;
  const l = Math.sqrt(l2), k = (E[8] * yx + E[9] * yy + E[10] * yz) / l2;
  let x = E[8] - yx * k, y = E[9] - yy * k, z = E[10] - yz * k, h = Math.sqrt(x * x + y * y + z * z);
  if (h < 1e-4) { if (Math.abs(yy) < 0.9 * l) { x = -yx * yy / l2; y = 1 - yy * yy / l2; z = -yz * yy / l2; } else { x = 1 - yx * yx / l2; y = -yy * yx / l2; z = -yz * yx / l2; } h = Math.sqrt(x * x + y * y + z * z); }
  x /= h; y /= h; z /= h;
  const w = E[6], t = E[7] / l;
  B[0] = E[0]; B[1] = E[1]; B[2] = E[2]; B[3] = x * w; B[4] = y * w; B[5] = z * w; B[6] = yx; B[7] = yy; B[8] = yz;
  B[9] = (y * yz - z * yy) * t; B[10] = (z * yx - x * yz) * t; B[11] = (x * yy - y * yx) * t;
  put(I);
}

// ------------------------------------------------------------------------------------------------- the shapes
function shapes() {
  // a rib of chitin: along y from 0 to 1, a metre broad (scaled), tapering a little to its far end - a slat, a claw, a shoe
  const rib = ribBand([[0, 0, 0], [0, 0.5, 0.06], [0, 1, 0]], 0.5, { k: 0.3, head: 1.05, tip: 0.55, keel: 0.35, twist: 0, q: 0.5, segs: 6, radial: 8, up: [0, 0, 1] });
  // a limb: two bones grown side by side, crossing once, a tendon down their back, bound by three collars of vertebra with a
  // spur each - a forearm of no creature's
  const knob = (r) => (t) => r * (1 + 0.75 * Math.exp(-((t / 0.07) ** 2)) + 0.6 * Math.exp(-(((1 - t) / 0.06) ** 2)) + 0.16 * Math.sin(t * 9));
  const limbs = [sweep([[-0.22, 0, 0], [-0.13, 0.35, 0.06], [0.05, 0.7, 0.02], [0.16, 1, 0.03]], knob(0.31), { radial: 6, nseg: 5, q: 1, cap: true }), sweep([[0.26, 0.01, 0.04], [0.2, 0.35, -0.08], [0, 0.7, -0.06], [-0.2, 0.99, 0]], knob(0.2), { radial: 4, nseg: 5, q: 1, cap: true }),
    sweep([[0, 0.03, 0.4], [0.05, 0.3, 0.62], [-0.03, 0.62, 0.6], [0, 0.97, 0.36]], () => 0.1, { radial: 3, nseg: 3, q: 1 })];
  for (const [y, w] of [[0.16, 0.62], [0.47, 0.5], [0.8, 0.56]]) {
    limbs.push(round(sweep([[-w, y, 0], [-w * 0.5, y + 0.012, w * 0.86], [w * 0.5, y - 0.012, w * 0.86], [w, y, 0], [w * 0.5, y + 0.01, -w * 0.8], [-w * 0.5, y, -w * 0.8]], 0.08, { closed: true, radial: 3, nseg: 6, q: 1 })));
    limbs.push(sweep([[0, y, w * 0.8], [0, y + 0.03, w * 1.3], [0, y + 0.075, w * 1.75]], (t) => 0.17 * (1 - t) + 0.02, { radial: 3, nseg: 2, q: 1 }));
  }
  const limb = mergeX(limbs.map(plain));
  // a carrier: an open cradle of thin ribs on a spine's keel, a metre wide, deep and high (scaled): its rim at y 0
  const c = [];
  for (let i = 0; i < 4; i++) {
    const z = -0.42 + i * 0.28, w = i === 0 || i === 3 ? 0.46 : 0.5;
    c.push(sweep([[-w, 0.02, z], [-w * 1.04, -0.42, z], [-w * 0.62, -0.86, z * 0.9], [0, -0.97, z * 0.86], [w * 0.62, -0.86, z * 0.9], [w * 1.04, -0.42, z], [w, 0.02, z]], (t) => 0.034 + 0.02 * Math.sin(Math.PI * t), { radial: 3, nseg: 4, q: 1 }));
  }
  for (const s of [-1, 1]) c.push(sweep([[s * 0.46, 0, -0.56], [s * 0.52, 0.02, -0.2], [s * 0.52, 0.02, 0.2], [s * 0.46, 0, 0.56]], () => 0.04, { radial: 3, nseg: 3, q: 1, cap: true }));
  c.push(sweep([[0, -0.94, -0.62], [0, -1.02, -0.2], [0, -1.02, 0.2], [0, -0.94, 0.62]], (t) => 0.05 + 0.04 * Math.sin(Math.PI * t), { radial: 4, nseg: 3, q: 1, cap: true }));
  for (const [s, y] of [[-1, -0.5], [1, -0.5]]) c.push(sweep([[s * (y < -0.6 ? 0.42 : 0.52), y, -0.44], [s * (y < -0.6 ? 0.44 : 0.55), y, 0], [s * (y < -0.6 ? 0.42 : 0.52), y, 0.44]], () => 0.024, { radial: 3, nseg: 2, q: 1 }));
  const cart = mergeX(c.map(plain));
  // the goods, hung by their tops at y 0, a metre wide and high (scaled): an angular flask with a stopper in a claw, a banded case
  const flask = mergeX([latheX([[0.001, 0], [0.14, 0], [0.16, -0.07], [0.12, -0.11], [0.12, -0.2], [0.2, -0.24], [0.46, -0.42], [0.5, -0.55], [0.47, -0.9], [0.36, -1], [0.001, -1]].reverse(), { seg: 7, q: 1 })].map(plain));
  const case_ = mergeX([[1, 1, 0], [1.07, 0.14, -0.3]].map(([w, h, y]) => new THREE.BoxGeometry(w, h, w * 0.78, 1, 1, 1).translate(0, y - h / 2, 0)).concat([new THREE.BoxGeometry(0.3, 0.08, 0.12).translate(0, 0.03, 0)]).map(plain));
  return { rib: across(plain(rib), 3), limb: across(limb, 7), cart, flask, case: case_ };
}
// (a span is drawn k times as long as it is broad, and the program carries a normal as it carries a point: its share along the
// span is made k * k times smaller here, so that it stands square on the drawn surface)
const across = (g, k) => { const a = g.attributes.normal.array, f = 1 / (k * k); for (let i = 1; i < a.length; i += 3) a[i] *= f; return g; };
// (a collar's normals straight out from the limb's middle: so few faces would else shade as a bright edge)
const round = (g) => { const p = g.attributes.position.array, a = g.attributes.normal.array; for (let i = 0; i < a.length; i += 3) { const l = Math.hypot(p[i], p[i + 2]) || 1; a[i] = p[i] / l; a[i + 1] = 0; a[i + 2] = p[i + 2] / l; } return g; };
const plain = (g) => { for (const k of ['aT', 'aW', 'aR', 'aK']) withAttr(g, k, 0); return g; };

// ------------------------------------------------------------------------------------------------- the part
class Movers {
  constructor(hub, env) {
    this.hub = hub; this.game = hub && hub.game; this.env = env;
    const D = hub && hub.devices;
    this.U = env.uniforms || (D && D.U) || makeUniforms();
    this.m = env.materials || (D && D.S && D.S.m) || makeMaterials(this.U, deviceTextures());
    this.group = new THREE.Group(); this.group.name = 'hollow-movers'; this.group.matrixAutoUpdate = false;
    if (this.game && this.game.scene) this.game.scene.add(this.group);
    this.hives = new Map();
    this._dt = 0; this._errs = new Set(); this.stats = { arms: 0, ribs: 0, ways: 0, ms: 0 };
    this.lit = { uLL: new THREE.Vector3(0, 0.75, 1), uGlowC: rawCol(0.36, 1, 0.54), uGlowI: 0, uFloorY: -1e4 };
    this.gdv = { uLL: this.lit.uLL, uColor: rawCol(1, 1, 1), uI: 0.4 };
    const S = shapes(), M = this.m;
    this.ribs = new Pool(S.rib, M.chitin, this.lit, CAP.ribs, false, this.group, 'ribs');
    this.limbs = new Pool(S.limb, M.bone, this.lit, CAP.limbs, false, this.group, 'limbs');
    this.carts = new Pool(S.cart, M.bone, this.lit, CAP.carts, false, this.group, 'carriers');
    this.flasks = new Pool(S.flask, M.cryst, this.gdv, CAP.flasks, true, this.group, 'flasks');
    this.cases = new Pool(S.case, M.cryst, this.gdv, CAP.cases, true, this.group, 'cases');
    this.pools = [this.ribs, this.limbs, this.carts, this.flasks, this.cases];
    this.F = new Float64Array(24); this.F[19] = 1;         // the frame's own numbers (the camera, a pump's phase ...)
    this.io = new Float64Array(6);
    this.men = new Float64Array(3 * 48); this.nMen = 0;
    this.pack = { on: false, n: 0, res: null };
    this._man = (e) => this._person(e);
    this._mat = new THREE.Matrix4();
  }
  _fail(where, e) {
    const k = where + ':' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k);
    if (typeof console !== 'undefined') console.warn('hollow movers ' + where + ':', e);
  }
  get errors() { return [...this._errs]; }

  // ---------------------------------------------------------------------------------------------- the server's word
  onMsg(m) {
    if (!m || typeof m !== 'object') return;
    try {
      if (m.kind === 'plan') this._plan(m);
      else if (m.kind === 'ways') this._word(m);
    } catch (e) { this._fail('msg', e); }
  }
  onFx() {}
  _plan(m) {
    const id = String(m.hive === undefined ? m.id : m.hive), D = this.hub && this.hub.decks, P = (D && D.plans && D.plans.get(id)) || null;
    const old = this.hives.get(id);
    if (old) { this._free(old); this.hives.delete(id); }
    if (!Array.isArray(m.ways) && !P) return;
    const H = { id, P: P || { id, halls: [], decks: [], ext: null }, ways: [], by: new Map(), q: new Uint8Array(GN), arms: [], g: null, step: null, pumps: null, waited: 0, raw: m.ways, heard: false,
      ext: null, decks: [null, null, null, null], litv: null, near: false, built: false, tick: 0, last: null };
    (Array.isArray(m.ways) ? m.ways : []).slice(0, MOST_WAYS).forEach((w, i) => {
      if (!w || typeof w !== 'object') return;
      let W = null;
      try { W = new Way(H.P, w, i, this.env); } catch (e) { this._fail('way', e); }
      if (!W || !W.ok) return;
      H.ways.push(W); H.by.set(W.id, W);
      const e = H.ext || (H.ext = [Infinity, Infinity, -Infinity, -Infinity]);
      e[0] = Math.min(e[0], W.box[0]); e[1] = Math.min(e[1], W.box[2]); e[2] = Math.max(e[2], W.box[3]); e[3] = Math.max(e[3], W.box[5]);
      for (const st of W.sts) if (st.dev && st.arm !== 'hand' && H.arms.length < MOST_ARMS) H.arms.push(this._armAt(H, W, st));
    });
    this.hives.set(id, H);
    if (old && old.last) this._word(old.last);
  }
  _armAt(H, W, st) {
    Q[0] = mod(st.s, W.len); pathAtQ(W.path, Q);
    return { H, W, st, at: [Q[1], Q[2], Q[3]], tan: [Q[4], Q[5], Q[6]], arm: null, gen: null, dev: null, tried: null, look: 0, feed: 4 + (W.i * 7 + st.s * 3) % 17, near: 1e9, ceil: NaN, has: null, big: 1 };
  }
  _word(m) {
    const H = this.hives.get(String(m.hive));
    if (!H) return;
    H.last = m;
    if (m.q && typeof m.q === 'object') for (const r in m.q) if (Object.prototype.hasOwnProperty.call(RES_I, r) && fin(m.q[r])) H.q[RES_I[r]] = Math.max(0, Math.min(20, Math.round(m.q[r])));
    if (m.w && typeof m.w === 'object') for (const id in m.w) {
      const W = H.by.get(id), a = m.w[id];
      if (!W || !Array.isArray(a) || !fin(a[0]) || !fin(a[1]) || !fin(a[2])) continue;
      const L = W.L, was = L[L_S], first = !L[L_ON];
      L[L_S0] = a[0]; L[L_V0] = Math.max(-20, Math.min(20, a[1])); L[L_V1] = Math.max(-20, Math.min(20, a[2])); L[L_TAU] = fin(a[3]) && a[3] > 0.01 ? Math.min(60, a[3]) : 1; L[L_AGE] = 0; L[L_AT] = this.F[19]; L[L_ON] = 1;
      let d = mod(was - a[0], W.len); if (d > W.len / 2) d -= W.len;
      L[L_ERR] = first || Math.abs(d) > 6 ? 0 : d;                    // (a difference is eased away; a jump that no ease can hide is one jump)
      W.st = str(a[4]) || 'run';
    }
    if (Array.isArray(m.ride)) this._rides(H, m.ride);
    H.heard = true;
  }
  // the goods in transit, [way, slot, resource, pieces, metres to go to where it is loaded (0: aboard), metres to where it is set
  // down (0: no ride at all, only a rack somebody took from)]: one still to be loaded is handed to the arm of its station
  _rides(H, list) {
    for (const W of H.ways) W.mark = null;
    for (const r of list.slice(0, 256)) {
      if (!Array.isArray(r)) continue;
      const W = H.by.get(r[0]), k = r[1];
      if (!W || !Number.isInteger(k) || k < 0 || k >= W.slots || !str(r[2])) continue;
      const n = fin(r[3]) ? Math.max(0, Math.min(12, Math.round(r[3]))) : 1, to = fin(r[4]) ? r[4] : -1, had = W.ride[k] > 0 && W.rideName[k] === r[2];
      (W.mark || (W.mark = new Set())).add(k);
      W.ride[k] = n; W.rideRes[k] = resI(r[2]); W.rideName[k] = r[2]; W.due[k] = to > 0 && !W.hold[k] ? to : 0;
      if (r[5] === 0) continue;
      // (told again while it is still on its way there: only an arm that was not ready before takes it up)
      if (to >= 0 ? to > 0 && !W.hold[k] && (!had || to > ARM.TRACK * 2) : !had && H.heard) this._load(H, W, k, r[2], n, to);
    }
    for (const W of H.ways) for (let k = 0; k < W.slots; k++) if (W.ride[k] && !(W.mark && W.mark.has(k))) { W.ride[k] = 0; W.hold[k] = 0; W.due[k] = 0; W.rideName[k] = null; }
  }
  _load(H, W, k, res, n, to) {
    const s = mod(k * W.pitch + W.L[L_S], W.len);
    let best = null, bd = to > 0 ? 1.6 : 9;
    for (const A of H.arms) {
      if (A.W !== W || !A.arm || !A.arm.out || A.st.do === 'drop' || A.near > SEE) continue;
      if (A.st.res.length && !A.st.res.includes(res)) continue;
      let d = mod(A.st.s - s, W.len);                                          // (metres the slot has still to go to the station)
      if (to > 0) d = Math.min(Math.abs(d - to), W.len - Math.abs(d - to)); else if (d > W.len / 2) d -= W.len;
      if ((to > 0 || d > -ARM.TRACK * 3) && Math.abs(d) < bd) { bd = Math.abs(d); best = A; }
    }
    if (best && ARM.giveJob(best.arm, 1, k, res, n)) { W.hold[k] = 1; W.due[k] = 0; }
  }
  // the racks' own part (ways.js), where there is one: its record of the way - z[6] the metres it has run, cn[k] what slot k shows
  _twin(H, W) {
    const R = this.hub.ways, A = R && typeof R.way === 'function' ? R.way(H.id, W.id) : null;
    return A && A.z && A.cn && A.slots === W.slots && Math.abs(A.len - W.len) < 0.01 ? A : null;
  }
  _slot(hive, way, k) { const H = this.hives.get(String(hive)), W = H && H.by.get(way); return W && k >= 0 && k < W.slots ? W : null; }
  holding(hive, way, k) { const W = this._slot(hive, way, k); return W ? W.hold[k] : 0; }
  carrying(hive, way, k) { const W = this._slot(hive, way, k); return W && W.lent[k] ? W.lentName[k] : null; }
  taken(hive, way, k) { const W = this._slot(hive, way, k); return W ? W.took[k] : 0; }

  // ---------------------------------------------------------------------------------------------- the fixed work
  // how far above (x, y, z) the vault is: the world's own cells where they are loaded, else the hall's box; NaN: no telling
  _vault(H, x, y, z) {
    const w = this.game && this.game.world, reg = this.game && this.game.reg && this.game.reg.blocks;
    if (w && w.get && reg) {
      try {
        for (let i = 1; i < 16; i++) { const b = reg[w.get(Math.floor(x), Math.floor(y) + i, Math.floor(z))]; if (b && b.solid) return Math.floor(y) + i - y; }
      } catch (e) { /* the hall's box then */ }
    }
    const h = this._hall(H, x, y, z);
    return h ? h.box[4] + 1 - y : NaN;
  }
  _hall(H, x, y, z) {
    for (const h of H.P.halls || []) { const b = h.box; if (x >= b[0] && x < b[3] + 1 && y >= b[1] && y < b[4] + 1 && z >= b[2] && z < b[5] + 1) return h; }
    return null;
  }
  *_build(H) {
    const acc = [0, 1, 2, 3].map(() => ({ bone: [], cart: [], glass: [] })), C = this.hub && this.hub.conduits;
    for (const W of H.ways) {
      if (!W.t) continue;
      const A = acc[W.deck];
      try {
        if (W.t === 1) yield* this._belt(H, W, A);
        else if (W.t === 2) yield* this._post(H, W, A);
        else if (W.t === 3) yield* this._rope(H, W, A);
        else yield* this._auger(H, W, A);
        yield* this._mouths(W, A);
      } catch (e) { this._fail('build ' + W.id, e); }
      yield;
    }
    // the pumps: a yoke of two bone jaws round the main, held off the wall by its own roots
    H.pumps = [];
    const net = C && C.nets && C.nets.get(H.id);
    for (const s of pumpSites(net)) {
      const T = new THREE.Vector3(...s.t).normalize(), S = new THREE.Vector3(T.z, 0, -T.x).normalize(), U = new THREE.Vector3().crossVectors(S, T).normalize(), r = s.r + 0.1;
      const P = (t, a, k) => [s.p[0] + T.x * t + S.x * Math.cos(a) * k + U.x * Math.sin(a) * k, s.p[1] + T.y * t + S.y * Math.cos(a) * k + U.y * Math.sin(a) * k, s.p[2] + T.z * t + S.z * Math.cos(a) * k + U.z * Math.sin(a) * k];
      const A = acc[s.deck].bone;
      for (const t of [-0.42, 0.42]) for (const f of [0, Math.PI]) A.push(ribBand([-1.45, -0.75, 0, 0.75, 1.45].map((a) => P(t * (1 - 0.12 * Math.cos(a)), f + a, r + 0.07)), 0.05, { q: 0.4, segs: 7, head: 1.5 }));
      for (const a of [0.35, Math.PI - 0.35, -Math.PI / 2]) A.push(longBone(P(-0.44, a, r + 0.1), P(0.44, a, r + 0.1), { r: 0.026, q: 0.5, segs: 6 }));
      H.pumps.push({ p: s.p, T: [T.x, T.y, T.z], S: [S.x, S.y, S.z], U: [U.x, U.y, U.z], r: s.r, deck: s.deck, key: s.key, ph: new Float64Array(3), seed: (Math.abs(s.p[0] * 7 + s.p[2] * 3) % 6.28) });
      yield;
    }
    for (let d = 0; d < 4; d++) {
      const A = acc[d];
      if (!A.bone.length && !A.cart.length && !A.glass.length) continue;
      const g = new THREE.Group(); g.matrixAutoUpdate = false; g.visible = false;
      this.group.add(g);
      const lit = { uLL: new THREE.Vector3(0, 0.75, 1), uGlowC: this.lit.uGlowC, uGlowI: 0, uFloorY: -1e4 };
      H.decks[d] = { g, lit, meshes: [] };
      const add = (list, mat, dv, name) => {
        if (!list.length || !mat) return;
        const m = new THREE.Mesh(mergeX(list.map(plain)), mat);
        m.name = name; m.userData.dv = dv; m.onBeforeRender = APPLY; m.matrixAutoUpdate = false; m.updateMatrix(); g.add(m); H.decks[d].meshes.push(m);
      };
      add(A.bone, this.m.bone, lit, 'bone'); yield;
      add(A.cart, this.m.cart, lit, 'cartilage'); yield;
      add(A.glass, this.m.glassF, { uLL: lit.uLL, uTint: rawCol(0.05, 0.12, 0.09), uAlpha: 0.2, uMistC: rawCol(0.6, 0.9, 0.7), uMist: 0.06, uEtch: 0.25 }, 'glass'); yield;
    }
    H.built = true;
  }
  // a way's points every `d` metres from s0 to s1, shifted: side metres across, up over it
  _line(W, s0, s1, d, side = 0, up = 0, bob = null) {
    const n = Math.max(1, Math.ceil((s1 - s0) / d)), out = [];
    for (let i = 0; i <= n; i++) {
      const s = s0 + (s1 - s0) * i / n;
      Q[0] = Math.min(W.len, mod(s, W.len + 1e-9)); pathAtQ(W.path, Q);
      const h = Math.hypot(Q[4], Q[6]) || 1;
      out.push([Q[1] - Q[6] / h * side, Q[2] + up + (bob ? bob(s) : 0), Q[3] + Q[4] / h * side]);
    }
    return out;
  }
  // the stretches of a way that are in the open, cut into pieces of at most `most` metres
  _open(W, most) {
    const out = [];
    let s = 0;
    const rock = W.rock.slice().sort((a, b) => a[0] - b[0]);
    const cut = (a, b) => { const n = Math.max(1, Math.ceil((b - a) / most)); for (let i = 0; i < n; i++) out.push([a + (b - a) * i / n, a + (b - a) * (i + 1) / n]); };
    for (const [a, b] of rock) { if (a - s > 0.3) cut(s, a); s = Math.max(s, b); }
    if (W.len - s > 0.3) cut(s, W.len);
    return out;
  }
  // a belt: two bone beams on a keel like an opened rib cage, held off the wall by brackets or hung from the vault
  // the nearer wall across a way at m (x, z: level, square to it), from the hall's own box: how far, and on which side (0: none)
  _wall(H, m, x, z) {
    const box = this._hall(H, m[0], m[1], m[2]);
    let best = 2.2, sg = 0;
    if (box) for (const k of [-1, 1]) {
      const bx = x * k > 0.5 ? box.box[3] + 1 - m[0] : x * k < -0.5 ? m[0] - box.box[0] : Infinity, bz = z * k > 0.5 ? box.box[5] + 1 - m[2] : z * k < -0.5 ? m[2] - box.box[2] : Infinity, d = Math.min(bx, bz);
      if (d < best) { best = d; sg = k; }
    }
    return [best, sg];
  }
  *_belt(H, W, A) {
    for (const [a, b] of this._open(W, 8)) {
      for (const k of [-0.33, 0.33]) A.bone.push(sweep(this._line(W, a, b, 0.7, k, -0.05), (t) => 0.034 + 0.008 * Math.sin(t * (b - a) * 5.2 + k), { radial: 5, segs: 2, q: 1, cap: true }));
      A.cart.push(sweep(this._line(W, a, b, 0.8, 0, -0.2), (t) => 0.045 + 0.018 * Math.cos(t * (b - a) / 0.6 * TAU), { radial: 4, segs: 4, maxSegs: 40, q: 1, cap: true }));
      yield;
      for (let s = a + 0.5; s < b; s += 1) {
        const m = this._line(W, s, s, 1)[0], h = Math.hypot(Q[4], Q[6]) || 1, x = -Q[6] / h, z = Q[4] / h, p = (k, y) => [m[0] + x * k, m[1] + y, m[2] + z * k];
        A.bone.push(ribBand([p(-0.35, -0.04), p(-0.2, -0.19), p(0, -0.23), p(0.2, -0.19), p(0.35, -0.04)], 0.032, { q: 0.4, segs: 5, tip: 0.8 }));
      }
      yield;
      for (let s = a + 1.1; s < b; s += 2.4) {
        const m = this._line(W, s, s, 1)[0], h = Math.hypot(Q[4], Q[6]) || 1, x = -Q[6] / h, z = Q[4] / h, [best, sg] = this._wall(H, m, x, z);
        if (sg) {
          const p = (k, y) => [m[0] + x * sg * k, m[1] + y, m[2] + z * sg * k];
          A.bone.push(ribBand([p(best, -0.75), p(best * 0.6, -0.62), p(0.1, -0.36), p(-0.32, -0.1)], 0.07, { q: 0.45, segs: 8, tip: 0.5, head: 1.7 }));
          A.bone.push(sweep([p(best, -0.02), p((best + 0.33) / 2, -0.09), p(0.33, -0.05)], (t) => 0.024 + 0.03 * Math.pow(1 - t, 5), { radial: 4, nseg: 4, q: 1 }));
          A.bone.push(rootFlare(p(best - 0.01, -0.75), [-x * sg, 0, -z * sg], 0.05, { q: 0.4, seg: 8, nv: 4 }));
        } else {
          const v = this._vault(H, m[0], m[1] + 0.3, m[2]) + 0.3;
          if (v === v && v < 14) for (const k of [-1, 1]) { const p = (d, y) => [m[0] + x * k * d, m[1] + y, m[2] + z * k * d]; A.bone.push(sweep([p(0.36, -0.12), p(0.44, 0.35), p(0.42, v * 0.6), p(0.62, v)], (t) => 0.028 + 0.05 * Math.pow(t, 5) + 0.012 * Math.exp(-t * 14), { radial: 5, nseg: 8, q: 1, cap: true })); }
        }
        yield;
      }
    }
  }
  // a small throat: a ribbed tube of cartilage thick as two fingers, a window of glass every two metres between bone collars
  *_post(H, W, A) {
    let turn = 0;
    for (const [a, b] of this._open(W, 2)) {
      const L = b - a, w0 = a + L * 0.36, w1 = a + L * 0.64;
      for (const [s, e] of [[a, w0], [w1, b]]) A.cart.push(sweep(this._line(W, s, e, 0.25), (t) => 0.062 + 0.011 * Math.cos(t * (e - s) / 0.2 * TAU), { radial: 5, nseg: Math.max(5, Math.round((e - s) / 0.1)), q: 1 }));
      A.glass.push(sweep(this._line(W, w0, w1, 0.2), () => 0.056, { radial: 6, nseg: W.path.n > 1 ? 3 : 1, q: 1 }));
      for (const t of [w0, w1]) {                                          // (a collar of bone where glass meets cartilage, a spur on its back)
        const m = this._line(W, t, t, 1)[0], T = new THREE.Vector3(Q[4], Q[5], Q[6]), X = new THREE.Vector3(-Q[6], 0, Q[4]); if (X.lengthSq() < 1e-4) X.set(1, 0, 0); X.normalize();
        const Y = new THREE.Vector3().crossVectors(X, T), at = (g, r) => [m[0] + (X.x * Math.cos(g) + Y.x * Math.sin(g)) * r, m[1] + (X.y * Math.cos(g) + Y.y * Math.sin(g)) * r, m[2] + (X.z * Math.cos(g) + Y.z * Math.sin(g)) * r];
        A.bone.push(sweep([0, 1, 2, 3, 4, 5].map((i) => at(i / 6 * TAU, 0.075)), 0.023, { closed: true, radial: 3, nseg: 7, q: 1 }));
        A.bone.push(sweep([at(Math.PI / 2, 0.075), at(Math.PI / 2 + 0.2, 0.12), at(Math.PI / 2 + 0.5, 0.17)], (u) => 0.022 * (1 - u) + 0.003, { radial: 3, nseg: 2, q: 1 }));
      }
      const m = this._line(W, a, a, 1)[0], h = Math.hypot(Q[4], Q[6]), v = this._vault(H, m[0], m[1] + 0.2, m[2]) + 0.2;
      const [far, sg] = h > 0.5 ? this._wall(H, m, -Q[6] / h, Q[4] / h) : [0, 0];
      if (turn++ & 1 && L > 1) { yield; continue; }
      if (sg) {                                                            // (it runs along a wall: a claw out of the wall holds it)
        const x = -Q[6] / h * sg, z = Q[4] / h * sg, p = (k, y) => [m[0] + x * k, m[1] + y, m[2] + z * k];
        A.bone.push(ribBand([p(far, 0.34), p(far * 0.55, 0.26), p(0.08, 0.1), p(-0.09, 0.02), p(-0.05, -0.1)], 0.05, { q: 0.4, segs: 7, tip: 0.45, head: 1.8 }));
        A.bone.push(rootFlare(p(far - 0.01, 0.34), [-x, 0, -z], 0.035, { q: 0.4, seg: 7, nv: 3 }));
      } else if (h > 0.5 && v === v && v < 3.5) A.bone.push(ribBand([[m[0], m[1] + v, m[2]], [m[0] - Q[6] / h * 0.14, m[1] + v * 0.5, m[2] + Q[4] / h * 0.14], [m[0] - Q[6] / h * 0.1, m[1], m[2] + Q[4] / h * 0.1], [m[0], m[1] - 0.09, m[2]]], 0.034, { q: 0.45, segs: 8, head: 1.8 }));
      yield;
    }
  }
  // where a way of mine goes into the rock: a ring of ribs grown out of the wall like the lips of a wound that healed round it,
  // and, over a belt's or a rope's, baleen hanging in it - it lies back over whatever passes (the static fringe clears the load)
  *_mouths(W, A) {
    const [hw, up, dn] = W.t === 1 ? [0.6, 0.72, 0.42] : W.t === 3 ? [0.62, 0.45, 1.75] : [0.14, 0.14, 0.14];
    for (const [c, n] of W.hatch) {
      const x = -n[1], z = n[0], p = (s, y, o) => [c[0] + x * s + n[0] * o, c[1] + y, c[2] + z * s + n[1] * o], my = (up - dn) / 2, hh = (up + dn) / 2;
      const ring = (k, o, r) => { const q = []; for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; q.push(p(Math.cos(a) * hw * k * (1 + 0.1 * Math.abs(Math.sin(2 * a))), my + Math.sin(a) * hh * k * (1 + 0.1 * Math.abs(Math.sin(2 * a))), o)); } return sweep(q, r, { closed: true, radial: 5, nseg: 18, q: 1 }); };
      A.bone.push(ring(1.08, 0.03, Math.min(0.09, hw * 0.3)), ring(1.26, -0.01, Math.min(0.06, hw * 0.24)));
      if (W.t !== 2) {
        for (let i = 0; i < 9; i++) {
          const a = (i + 0.5) / 9 * TAU, ca = Math.cos(a), sa = Math.sin(a);
          A.bone.push(ribBand([p(ca * hw * 1.6, my + sa * hh * 1.45, 0), p(ca * hw * 1.3, my + sa * hh * 1.22, 0.12), p(ca * hw * 1.02, my + sa * hh * 1.0, 0.07)], 0.075, { q: 0.4, segs: 4, head: 1.6, tip: 0.6 }));
        }
        for (let i = 0; i < 9; i++) { const s = (i / 8 * 2 - 1) * hw * 0.86, y0 = my + hh * Math.sqrt(1 - (s / hw) ** 2 * 0.8); A.cart.push(sweep([p(s, y0, 0.02), p(s * 1.02, y0 - hh * 0.16, 0.05), p(s * 1.05, y0 - hh * (0.26 + 0.05 * (i & 1)), 0.03)], (t) => 0.016 * (1 - t) + 0.004, { radial: 3, nseg: 2, q: 1 })); }
      }
      yield;
    }
  }
  // how far the rope hangs under its way's line at s
  _sag(W, s) { const n = W.spans || (W.spans = Math.max(1, Math.round(W.len / SPAN))), u = mod(s / W.len * n, 1); return -DROOP * 4 * u * (1 - u); }
  // a bucket rope: a cable of sinew bound with cartilage, drooping between yokes of bone hung from the vault
  *_rope(H, W, A) {
    const bob = (s) => this._sag(W, s);
    for (const [a, b] of this._open(W, 6)) { A.cart.push(sweep(this._line(W, a, b, 0.6, 0, 0, bob), (t) => 0.034 + 0.01 * Math.cos(t * (b - a) / 0.66 * TAU), { radial: 4, segs: 4.6, maxSegs: 40, q: 1 })); yield; }
    bob(0);
    for (let i = 0; i < W.spans + (W.loop ? 0 : 1); i++) {
      const s = i / W.spans * W.len;
      if (W.inRock(s)) continue;
      const m = this._line(W, s, s, 1)[0], h = Math.hypot(Q[4], Q[6]) || 1, x = -Q[6] / h, z = Q[4] / h, p = (k, y, t = 0) => [m[0] + x * k + Q[4] / h * t, m[1] + y, m[2] + z * k + Q[6] / h * t];
      const v0 = this._vault(H, m[0], m[1] + 0.4, m[2]) + 0.4, v = v0 === v0 && v0 < 14 ? v0 : 1.4;
      A.bone.push(sweep([p(0.1, v), p(0.2, v * 0.72), p(0.05, v * 0.36 + 0.1), p(0, 0.16)], (t) => 0.05 + 0.09 * Math.pow(1 - t, 6) + 0.022 * Math.cos(t * v / 0.7 * TAU), { radial: 5, nseg: Math.min(14, Math.max(6, Math.round(v * 4))), q: 1, cap: true }));
      for (const k of [-1, 1]) A.bone.push(ribBand([p(0, 0.3), p(k * 0.16, 0.2, k * 0.1), p(k * 0.15, 0.0, k * 0.2), p(k * 0.03, -0.06, k * 0.26)], 0.05, { q: 0.5, segs: 11, head: 1.5 }));
      A.bone.push(boneKnot(p(0, 0.17), 0.085, { q: 0.4 }));
      if (v0 === v0) A.bone.push(rootFlare(p(0.1, v - 0.01), [0, -1, 0], 0.09, { q: 0.4, seg: 8, nv: 4 }));
      yield;
    }
  }
  // a screw's throat: a ribbed barrel of glass in a cage of turning bones, a foot of roots, a lipped head
  *_auger(H, W, A) {
    const L = W.len, line = this._line(W, 0, L, 0.4);
    const F = this._axes(W, 0);
    A.glass.push(sweep(line, () => 0.24, { radial: 12, segs: 2, q: 1 }));
    A.cart.push(sweep(line, (t) => 0.036 + 0.008 * Math.cos(t * L / 0.25 * TAU), { radial: 5, segs: 8, maxSegs: 90, q: 1, cap: true }));
    yield;
    for (let k = 0; k < 3; k++) {
      const pts = [];
      for (let i = 0; i <= Math.ceil(L / 0.35); i++) { const s = Math.min(L, i * 0.35), a = k / 3 * TAU + s * 0.55; Q[0] = s; pathAtQ(W.path, Q); pts.push([0, 1, 2].map((c) => Q[1 + c] + (F.x[c] * Math.cos(a) + F.z[c] * Math.sin(a)) * 0.285)); }
      A.bone.push(sweep(pts, (t) => 0.026 + 0.014 * Math.pow(Math.abs(Math.cos(t * L / 1.1 * Math.PI)), 6) + 0.03 * (Math.exp(-t * L * 4) + Math.exp(-(1 - t) * L * 4)), { radial: 4, segs: 3.6, maxSegs: 60, q: 1, cap: true }));
    }
    yield;
    for (let s = 0.12; s < L; s += 1.1) {
      Q[0] = s; pathAtQ(W.path, Q);
      const ring = []; for (let i = 0; i < 10; i++) { const a = i / 10 * TAU; ring.push([0, 1, 2].map((c) => Q[1 + c] + (F.x[c] * Math.cos(a) + F.z[c] * Math.sin(a)) * 0.262)); }
      A.bone.push(sweep(ring, 0.026, { closed: true, radial: 4, nseg: 11, q: 1 }));
    }
    A.bone.push(rootFlare([line[0][0], line[0][1] - 0.12, line[0][2]], [0, 1, 0], 0.2, { q: 0.7, roots: 5, h: 0.3, spread: 1.7 }));
    yield;
  }
  _axes(W, s) {
    Q[0] = s; pathAtQ(W.path, Q);
    const T = new THREE.Vector3(Q[4], Q[5], Q[6]), X = new THREE.Vector3(1, 0, 0); if (Math.abs(T.x) > 0.9) X.set(0, 0, 1);
    X.addScaledVector(T, -X.dot(T)).normalize();
    const Z = new THREE.Vector3().crossVectors(X, T);
    return W.ax || (W.ax = { x: [X.x, X.y, X.z], z: [Z.x, Z.y, Z.z] });
  }
  buildNow() { for (const H of this.hives.values()) { if (!H.built && !H.step) H.step = this._build(H); while (H.step) if (H.step.next().done) H.step = null; } }
  _free(H) {
    for (const d of H.decks) if (d) { for (const m of d.meshes) m.geometry.dispose(); this.group.remove(d.g); }
    H.decks = [null, null, null, null]; H.built = false; H.step = null; H.pumps = null;
  }
  dispose() {
    for (const H of this.hives.values()) this._free(H);
    this.hives.clear();
    for (const p of this.pools) { p.mesh.geometry.dispose(); p.mesh.dispose(); this.group.remove(p.mesh); }
    if (this.group.parent) this.group.parent.remove(this.group);
    if (this.hub && MADE.get(this.hub) === this) MADE.delete(this.hub);
  }

  // ---------------------------------------------------------------------------------------------- the frame
  update(dt, camera) {
    const F = this.F;
    F[3] = dt > 0 ? dt : 0; if (F[3] < 60) F[19] += F[3]; if (F[3] > 0.1) F[3] = 0.1;             // (F[19]: the time that has passed; F[3]: a step no motion jumps in)
    F[15] += F[3];                       // (the part's own clock)
    const cam = camera && camera.position ? camera : this.game && this.game.camera, p = cam && cam.position;
    if (!p || !this.hives.size) return;
    F[0] = p.x; F[1] = p.y; F[2] = p.z;
    this.nMen = 0;
    sight(cam);
    try { this._people(); } catch (e) { this._fail('people', e); }
    for (const H of this.hives.values()) {
      try { this._near(H); } catch (e) { this._fail('near', e); }
      if (!H.near) continue;
      for (let i = 0; i < H.ways.length; i++) { try { this._run(H, H.ways[i]); } catch (e) { this._fail('way', e); } }
      try { this._arms(H); } catch (e) { this._fail('arms', e); }
      if (H.pumps) { try { this._pumps(H); } catch (e) { this._fail('pumps', e); } }
    }
    try { this._racks(); } catch (e) { this._fail('back-racks', e); }
    this.stats.ribs = this.ribs.n;
    for (let i = 0; i < this.pools.length; i++) this.pools[i].flush();
  }
  // a hive near: its fixed work made and shown as the camera's deck asks; the light it stands in (the living hall's own)
  _near(H) {
    const F = this.F, e = H.ext || (H.P && H.P.ext && fin(H.P.ext[0]) ? H.P.ext : null);
    const dx = e ? Math.max(e[0] - F[0], 0, F[0] - e[2]) : 0, dz = e ? Math.max(e[1] - F[2], 0, F[2] - e[3]) : 0, d = Math.sqrt(dx * dx + dz * dz);
    H.near = d < SEE;
    if (d > FREE_R && H.built) this._free(H);
    const D = this.hub.decks, C = this.hub.conduits, net = C && C.nets && C.nets.get(H.id);
    if (!H.built && d < NEAR_R) {
      // (the mains are built first: the pumps grip what is there; without them, after a while, none)
      H.waited += F[3];
      if (!H.step && (!C || (net && net.built) || H.waited > 6)) H.step = this._build(H);
      if (H.step) { const t = now(); while (now() - t < BUILD_MS) if (H.step.next().done) { H.step = null; break; } }
    }
    for (let i = 0; i < 4; i++) {
      const K = H.decks[i];
      if (!K) continue;
      const on = H.near && (!D || !D.seenIn || !H.P.byDeck || D.seenIn(H.P, i));
      if (K.g.visible !== on) K.g.visible = on;
      const L = net && net.litDv && net.litDv[i];
      if (L) K.lit.uLL.copy(L.uLL);
      if (D && D.cur === H.P && D.deck === i) this.lit.uLL.copy(K.lit.uLL);
    }
  }
  _seen(H, deck) { const D = this.hub.decks; return !D || !D.seenIn || !H.P.byDeck || D.seenIn(H.P, deck); }

  // the way's metres this frame; and, if it is one of mine and near, everything that moves on it
  _run(H, W) {
    const L = W.L, F = this.F, dt = F[3], was = L[L_S];
    if (L[L_AT] > 0) L[L_AGE] = F[19] - L[L_AT];
    // (a way that runs even, and one whose last correction is spent, reckon no powers)
    const x = L[L_V0] === L[L_V1] || L[L_AGE] > 30 * L[L_TAU] ? 0 : Math.exp(-L[L_AGE] / L[L_TAU]), v = L[L_V1] + (L[L_V0] - L[L_V1]) * x;
    L[L_A] = -(L[L_V0] - L[L_V1]) * x / L[L_TAU]; L[L_V] = v;
    if (L[L_ERR] !== 0) { if (L[L_ERR] < 1e-4 && L[L_ERR] > -1e-4) L[L_ERR] = 0; else L[L_ERR] *= Math.exp(-dt * 0.8); }
    // (its metres: said from outside, the racks' own, or by the message; into typed arrays at once - a number that may also be
    // something else is an object to the engine)
    F[21] = L[L_S0] + L[L_V1] * L[L_AGE] + (L[L_V0] - L[L_V1]) * L[L_TAU] * (1 - x) + L[L_ERR];
    if (this.env.S) this._told(H, W); else if (W.t === 0) { W.twin = this._twin(H, W); if (W.twin !== null && fin(W.twin.z[6])) F[21] = W.twin.z[6]; }
    L[L_S] = F[21] % W.len; if (L[L_S] < 0) L[L_S] += W.len;
    F[18] = L[L_S] - was; if (F[18] < 0) F[18] += W.len; if (F[18] > W.pitch) F[18] = 0;              // (what it ran this frame)
    const b = W.box, dx = Math.max(b[0] - F[0], 0, F[0] - b[3]), dy = Math.max(b[1] - F[1], 0, F[1] - b[4]), dz = Math.max(b[2] - F[2], 0, F[2] - b[5]);
    W.near = dx * dx + dy * dy + dz * dz < SEE * SEE && this._seen(H, W.deck);
    if (!W.near) { if (!W.far) { W.far = true; W.fresh.fill(1); W.took.fill(0); W.lent.fill(0); } return; }
    W.far = false;
    if (W.t === 1) { this._slats(W); this._riders(H, W); } else if (W.t === 2) this._riders(H, W); else if (W.t === 3) this._riders(H, W); else if (W.t === 4) { this._blade(W); this._riders(H, W); }
  }
  _told(H, W) { const S = this.env.S(H.id, W.id); if (fin(S)) this.F[21] = S; }
  // (in: how far past a hatch a thing must be to be wholly in the rock)
  _hidden(W, m) { const R = W.rockA; for (let i = 0; i < R.length; i += 2) if (Q[0] > R[i] + m && Q[0] < R[i + 1] - m) return true; return false; }
  // the slats of a belt: every SLAT metres, carried by it; from afar every other one, twice as broad
  _slats(W) {
    const F = this.F, L = W.L, n = Math.floor(W.len / SLAT), d = W.len / n, I = this.ribs, off = L[L_S] % d, turn = Math.floor(L[L_S] / d);
    for (let i = 0; i < n; i++) {
      Q[0] = i * d + off;
      if (W.rock.length && this._hidden(W, 0.15)) continue;
      pathAtQ(W.path, Q);
      const dx = Q[1] - F[0], dy = Q[2] - F[1], dz = Q[3] - F[2], r2 = dx * dx + dy * dy + dz * dz;
      if (r2 > SEE * SEE * 0.24) continue;
      const far = r2 > FINE * FINE * 0.6;
      if (far && ((i - turn) & 1)) continue;
      const h = Math.sqrt(Q[4] * Q[4] + Q[6] * Q[6]) + 1e-9, x = -Q[6] / h, z = Q[4] / h, w = ((i - turn) & 1) ? -0.31 : 0.31;       // (they taper from alternate sides, as ribs interleave)
      E[0] = Q[1] - x * w; E[1] = Q[2]; E[2] = Q[3] - z * w; E[3] = Q[1] + x * w; E[4] = Q[2]; E[5] = Q[3] + z * w;
      E[6] = far ? 0.4 : 0.23; E[7] = 0.13; E[8] = Q[4]; E[9] = Q[5]; E[10] = Q[6];
      span(I);
    }
  }
  // the blade of a screw: wedges round its core, turning so that the thread climbs at the way's own speed
  _blade(W) {
    const F = this.F, L = W.L, n = Math.floor(W.len / SCREW * SCREW_N), I = this.ribs, A = W.ax, spin = L[L_S] / SCREW * TAU;
    if (!A) return;
    for (let i = 0; i < n; i++) {
      Q[0] = (i + 0.5) * SCREW / SCREW_N; pathAtQ(W.path, Q);
      const dx = Q[1] - F[0], dy = Q[2] - F[1], dz = Q[3] - F[2], r2 = dx * dx + dy * dy + dz * dz;
      if (r2 > SEE * SEE * 0.36) continue;
      const far = r2 > FINE * FINE;
      if (far && (i & 1)) continue;
      const a = i * TAU / SCREW_N - spin, c = Math.cos(a), s = Math.sin(a), x = A.x[0] * c + A.z[0] * s, y = A.x[1] * c + A.z[1] * s, z = A.x[2] * c + A.z[2] * s;
      E[0] = Q[1] + x * 0.222; E[1] = Q[2] + y * 0.222; E[2] = Q[3] + z * 0.222; E[3] = Q[1] + x * 0.02; E[4] = Q[2] + y * 0.02; E[5] = Q[3] + z * 0.02;
      // (each blade lies along the thread's own slope, broad enough to touch the next: one winding skin, not a stair)
      const tx = A.z[0] * c - A.x[0] * s, ty = A.z[1] * c - A.x[1] * s, tz = A.z[2] * c - A.x[2] * s, up = SCREW / TAU / 0.15;
      E[6] = far ? 0.36 : 0.19; E[7] = 0.07; E[8] = tx + Q[4] * up; E[9] = ty + Q[5] * up; E[10] = tz + Q[6] * up;
      span(I);
    }
  }
  // what a slot of mine carries this moment: the rule's count (changed only while nobody sees the slot), a machine's own goods
  // once they hang there, less what an arm has taken
  _count(H, W, k) {
    if (W.fresh[k]) { W.fresh[k] = 0; const x = (H.q[W.res[k]] / 20 * 1.15 - W.u[k]) * 3 + 0.5; W.shown[k] = W.gap[k] ? 0 : Math.floor(W.most * (x > 0 ? x < 1 ? x : 1 : 0) + 0.5); }
    const n = W.shown[k] - W.took[k];
    return n > 0 ? n : 0;
  }
  // the cassettes, buckets, canisters and lumps of one of mine
  _riders(H, W) {
    const F = this.F, L = W.L, t = W.t, n = W.slots;
    const ran = F[18];
    for (let k = 0; k < n; k++) {
      if (W.due[k] > 0) W.due[k] -= ran;
      Q[0] = k * W.pitch + L[L_S]; if (Q[0] >= W.len) Q[0] -= W.len;
      if (W.rock.length && this._hidden(W, W.t === 2 ? 0.3 : 0.7)) { W.fresh[k] = 1; W.took[k] = 0; W.lent[k] = 0; continue; }
      const s = Q[0];
      pathAtQ(W.path, Q);
      const dx = Q[1] - F[0], dy = Q[2] - F[1], dz = Q[3] - F[2], r2 = dx * dx + dy * dy + dz * dz;
      if (r2 > SEE * SEE) { W.fresh[k] = 1; W.took[k] = 0; W.lent[k] = 0; continue; }
      const ride = W.rideName[k] !== null && !W.hold[k] && !(W.due[k] > 0);
      let m = this._count(H, W, k), res = W.res[k];
      if (W.gap[k] && !ride && !W.lent[k]) continue;
      if (ride) { res = W.rideRes[k]; m = W.ride[k]; } else if (W.lent[k]) { res = resI(W.lentName[k]); m = 1; }
      if (m > W.most) m = W.most;
      const h = Math.sqrt(Q[4] * Q[4] + Q[6] * Q[6]) + 1e-9, ux = Q[4] / h, uz = Q[6] / h;
      if (t === 2) {
        // a canister shot through its throat: two dark cuffs and what it carries between them
        if (r2 > FINE * FINE * 4) continue;
        F[4] = Q[1]; F[5] = Q[2]; F[6] = Q[3];
        E[0] = Q[1] - Q[4] * 0.13; E[1] = Q[2] - Q[5] * 0.13; E[2] = Q[3] - Q[6] * 0.13; E[3] = Q[1] + Q[4] * 0.13; E[4] = Q[2] + Q[5] * 0.13; E[5] = Q[3] + Q[6] * 0.13;
        E[6] = 0.088; E[7] = 0.088; E[8] = 0; E[9] = 1; E[10] = 0.01;
        this._goodsSpan(res);
        continue;
      }
      if (t === 4) {
        // loose matter lying on the thread, carried up and round it
        const c = r2 > FINE * FINE ? m : m * 2;
        for (let j = 0; j < c; j++) {
          const a = k * 2.4 + j * 1.9, rr = 0.1 + 0.05 * ((j * 7 + k) % 3) / 2, x = W.ax ? W.ax.x : null, z = W.ax ? W.ax.z : null;
          if (!x) break;
          const c1 = Math.cos(a) * rr, s1 = Math.sin(a) * rr, y = (j - c / 2) * 0.07;
          B[0] = Q[1] + x[0] * c1 + z[0] * s1 + Q[4] * y; B[1] = Q[2] + x[1] * c1 + z[1] * s1 + Q[5] * y; B[2] = Q[3] + x[2] * c1 + z[2] * s1 + Q[6] * y;
          F[14] = a; this._lump(res);
        }
        continue;
      }
      // a frame to stand in: along the way, upright, across
      let y = Q[2], tilt = 0;
      if (t === 3) {
        F[7] = s; this._sagF(W); y += F[12];
        // it swings back as the rope starts and forward as it stops, and a little of itself always; at a drop it tips right over
        tilt = Math.max(-0.5, Math.min(0.5, -L[L_A] / 6)) + 0.05 * Math.sin(F[15] * 1.7 + k * 2.1) * Math.min(1, Math.abs(L[L_V]) * 2);
        this._tip(W); const tip = F[13];
        if (tip >= 0) { tilt += 2.1 * tip; }
        if (F[8] === 0 && !ride) m = 0;
      }
      const c = Math.cos(tilt), sn = Math.sin(tilt), wide = t === 3 ? 0.46 : 0.5, deep = t === 3 ? 0.42 : 0.56, high = t === 3 ? 0.44 : 0.26;
      const upx = -ux * sn, upy = c, upz = -uz * sn, fx = ux * c, fy = sn, fz = uz * c, sx = uz, sz = -ux;
      const drop = t === 3 ? -0.52 : 0.33;
      B[0] = Q[1] + upx * drop; B[1] = y + upy * drop; B[2] = Q[3] + upz * drop;
      B[3] = sx * wide; B[4] = 0; B[5] = sz * wide; B[6] = upx * high; B[7] = upy * high; B[8] = upz * high; B[9] = fx * deep; B[10] = fy * deep; B[11] = fz * deep;
      if (r2 < SEE * SEE * 0.42) put(this.carts);
      if (t === 3 && r2 < SEE * SEE * 0.4) {
        // its bail: two claws from the cable to the rim
        for (let g = -1; g < 2; g += 2) {
          E[0] = Q[1]; E[1] = y + 0.02; E[2] = Q[3]; E[3] = B[0] + sx * g * 0.22; E[4] = B[1]; E[5] = B[2] + sz * g * 0.22; E[6] = 0.07; E[7] = 0.06; E[8] = ux; E[9] = 0; E[10] = uz;
          span(this.ribs);
          B[0] = Q[1] + upx * drop; B[1] = y + upy * drop; B[2] = Q[3] + upz * drop;
        }
      }
      if (r2 > FINE * FINE * 6) continue;
      for (let j = 0; j < m; j++) {
        const g = (j - (m - 1) / 2) * 0.17, lift = t === 3 ? -0.04 + 0.05 * (j & 1) : 0.02;
        F[9] = Q[1] + upx * drop; F[10] = y + upy * drop; F[11] = Q[3] + upz * drop;
        B[0] = F[9] + fx * g + upx * lift; B[1] = F[10] + fy * g + upy * lift; B[2] = F[11] + fz * g + upz * lift;
        if (t === 3) { F[14] = k + j * 2; this._lump(res); B[0] = F[9] + fx * g * 0.6 + sx * (0.1 - 0.2 * (j & 1)) - upx * 0.1; B[1] = F[10] + fy * g * 0.6 - upy * 0.1; B[2] = F[11] + fz * g * 0.6 + sz * (0.1 - 0.2 * (j & 1)) - upz * 0.1; F[14] = k * 3 + j; this._lump(res); continue; }
        const w = G_W[res], hh = G_H[res];
        B[3] = sx * w; B[4] = 0; B[5] = sz * w; B[6] = upx * hh; B[7] = upy * hh; B[8] = upz * hh; B[9] = fx * w; B[10] = fy * w; B[11] = fz * w;
        this._goods(res);
      }
    }
  }
  _sagF(W) { const u0 = this.F[7] / W.len * W.spans, u = u0 - Math.floor(u0); this.F[12] = W.spans ? -DROOP * 4 * u * (1 - u) : 0; }          // (into F[12]: a number handed back would be made anew each time)
  // a bucket at F[7] metres: F[13] how far it is tipped (0..1, or -1) by the drop station it passes; F[8]: whether it is full there
  // (filled at the last load station behind it, emptied at the last drop); what falls out of it falls
  _tip(W) {
    const F = this.F, s = F[7], T = W.sts;
    F[8] = 1;
    let out = -1, last = Infinity;
    for (let i = 0; i < T.length; i++) {
      if (T[i].do === 'both') continue;
      let d = s - T[i].s; if (d < 0) { if (d > -0.7 && T[i].do === 'drop') out = 0.5 - 0.5 * Math.cos((d + 0.7) / 0.7 * Math.PI); d += W.loop ? W.len : 1e6; }
      if (d < last) { last = d; F[8] = T[i].do === 'drop' ? 0 : 1; }
      if (T[i].do === 'drop' && d < 0.9) out = 0.5 + 0.5 * Math.cos(d / 0.9 * Math.PI);
      if (T[i].do === 'drop' && d < 1.4 && W.L[L_V] > 0.05) {
        // (what fell out of it, on its way down to the station's mouth)
        const t = d / W.L[L_V], y = 4.9 * t * t, foot = T[i].p ? Math.max(0.3, Q[2] - T[i].p[1]) : 2.5;
        if (y < foot && t < 1.2) for (let j = 0; j < 3; j++) { B[0] = Q[1] - Q[4] * d + (j - 1) * 0.09; B[1] = Q[2] - 0.75 - y * (1 - j * 0.12); B[2] = Q[3] - Q[6] * d + ((j * 7) % 3 - 1) * 0.08; F[14] = j * 2 + t * 5; this._lump(W.res[0] === EMPTY ? RES_I.salt : W.res[0]); }
      }
    }
    if (last > 9e5) F[8] = 1;
    F[13] = out;
  }
  // a rough lump of a resource at B's place, turned by F[14]
  _lump(res) {
    const a = this.F[14], c = Math.cos(a) * 0.115, s = Math.sin(a) * 0.115;
    B[3] = c; B[4] = 0.05 * Math.sin(a * 3); B[5] = s; B[6] = -0.045 * Math.sin(a * 3); B[7] = 0.1; B[8] = 0.03 * Math.cos(a * 2); B[9] = -s; B[10] = 0.03; B[11] = c;
    this._paint(this.cases, res);
  }
  _goods(res) { this._paint(G_SHAPE[res] ? this.cases : this.flasks, res); }
  _goodsSpan(res) {
    // (a flask lying along the span E: its stopper ahead)
    const x = E[3] - E[0], y = E[4] - E[1], z = E[5] - E[2], w = E[6];
    let ax = z, az = -x; const l = Math.sqrt(ax * ax + az * az);
    if (l < 1e-6) { ax = 1; az = 0; } else { ax /= l; az /= l; }
    const n = Math.sqrt(x * x + y * y + z * z) + 1e-9;
    B[0] = E[3]; B[1] = E[4]; B[2] = E[5]; B[3] = ax * w; B[4] = 0; B[5] = az * w; B[6] = x; B[7] = y; B[8] = z;
    B[9] = -az * y / n * w; B[10] = (az * x - ax * z) / n * w; B[11] = ax * y / n * w;
    this._paint(this.flasks, res);
  }
  _paint(I, res) {
    if (I.n >= I.cap) return;
    const o = I.n * 3, k = res * 3;
    I.c[o] = G_C[k]; I.c[o + 1] = G_C[k + 1]; I.c[o + 2] = G_C[k + 2];
    put(I);
  }

  // ---------------------------------------------------------------------------------------------- the people
  // everybody about who is not held in a machine (she is kept clear of by the arm's own proof): the arms draw back from them
  _people() {
    const g = this.game, P = g && g.player && g.player.pos, E1 = g && g.entities && g.entities.map;
    if (P && fin(P[0]) && fin(P[1]) && fin(P[2])) { this.men[0] = P[0]; this.men[1] = P[1]; this.men[2] = P[2]; this.nMen = 1; }
    if (E1 && E1.forEach) E1.forEach(this._man);
  }
  _person(e) {
    const p = e && e.pos, s = e && e.last, F = this.F;
    if (!p || !s || s.type !== 'npc' || s.hold || s.disp || this.nMen >= 48) return;
    const dx = p[0] - F[0], dy = p[1] - F[1], dz = p[2] - F[2];
    if (!(dx * dx + dy * dy + dz * dz < SEE * SEE)) return;
    const o = this.nMen++ * 3;
    this.men[o] = p[0]; this.men[o + 1] = p[1]; this.men[o + 2] = p[2];
  }
  // how near the nearest of them is to any joint of an arm (each a line from her feet to 1.75 m): into io[4]
  _closest(arm) {
    const v = arm.v, M = this.men;
    let best = 1e9;
    for (let i = 0; i < this.nMen; i++) for (let j = 0; j < 4; j++) {
      const o = j === 0 ? ARM.TIP : j === 1 ? ARM.WRI : j === 2 ? ARM.ELB : ARM.ROOT;
      const dx = v[o] - M[i * 3], dz = v[o + 2] - M[i * 3 + 2], y = v[o + 1] - M[i * 3 + 1], dy = y < 0 ? y : y > 1.75 ? y - 1.75 : 0, d = dx * dx + dy * dy + dz * dz;
      if (d < best) best = d;
    }
    this.io[4] = Math.sqrt(best);
  }

  // ---------------------------------------------------------------------------------------------- the arms
  // the machine a station names: the server writes `hive:kind:n`, a tile the same; a tile that names nothing is the nearest
  // of its kind
  _device(A) {
    const D = this.hub.devices, id = A.st.dev;
    if (!D || !D.devs || !id) return null;
    const own = A.H.id + ':', tail = id.startsWith(own) ? id.slice(own.length) : id, full = own + tail, kind = tail.split(':')[0];
    let best = null, bd = 64;
    for (const d of D.devs.values()) {
      if (!d || d.kind !== kind) continue;
      if (d.id === full || d.id === id) return d;
      if (d.id) continue;
      const x = d.ox - A.at[0], z = d.oz - A.at[2], y = d.oy - A.at[1], r = x * x + y * y + z * z;
      if (r < bd) { bd = r; best = d; }
    }
    return best;
  }
  _arms(H) {
    const F = this.F, io = this.io, dt = F[3];
    let shown = 0, left = true;
    for (let i = 0; i < H.arms.length; i++) {
      const A = H.arms[i], W = A.W, dx = A.at[0] - F[0], dy = A.at[1] - F[1], dz = A.at[2] - F[2];
      A.near = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (A.near > SEE || !this._seen(H, W.deck)) { if (A.arm && (A.arm.jobs.length || A.arm.leg >= 0)) this._letGo(A); continue; }
      const D = this.hub.devices;
      if (A.dev && D && D.devs && D.devs.get(A.dev.key) !== A.dev) { this._letGo(A); A.dev = null; A.arm = null; A.gen = null; }
      if (!A.arm) {
        A.look -= dt;
        if (A.gen && left) {
          left = false;
          const t = now();
          while (now() - t < BUILD_MS) { const r = A.gen.next(); if (r.done) { A.gen = null; A.arm = r.value || null; if (A.arm) this._mount(A); break; } }
        } else if (!A.gen && A.look <= 0) {
          A.look = 1;
          if (!A.dev) {
            const d = A.dev = this._device(A);
            if (d) A.gen = ARM.planSteps(A.at, A.tan, d, d.K, { a: A.st.arm, do: A.st.do, seed: d.seed });
          }
        }
        continue;
      }
      const arm = A.arm, L = W.L;
      if (arm.leg < 0 && !arm.jobs.length) this._offer(A);
      const J = arm.leg >= 0 ? arm.job : arm.jobs[0];
      io[0] = dt; io[1] = L[L_V]; io[2] = NaN; io[3] = W.len; io[5] = A.dev.pw === 0 ? 0 : 1;
      if (J) {
        let o = J.k * W.pitch + L[L_S] - A.st.s;
        o %= W.len; if (o < 0) o += W.len;
        // a slot that got away: a supply is let go; what was meant for the rail goes on the next rack that comes (and the slot it
        // was named for is filled out of sight)
        if (o < W.len * 0.5 && o > ARM.TRACK * 0.8 && !J.set && !J.void && L[L_V] > 0.02) {
          if (J.dir < 0) { if (arm.leg < 0) { arm.jobs.shift(); continue; } J.void = true; } else {
            if (J.home === undefined) { J.home = J.k; W.hold[J.k] = 2; }
            for (let j = 0; j < W.slots; j++) {
              J.k = J.k > 0 ? J.k - 1 : W.slots - 1; o -= W.pitch; if (o < 0) o += W.len;
              if (!W.gap[J.k] && W.rideName[J.k] === null && !W.lent[J.k]) break;
            }
          }
        }
        io[2] = o;
      }
      this._closest(arm);
      // (somebody at the very rack it serves: it hangs back until the place is free)
      if (arm.waits && A.dev.occ) for (let j = 0; j < arm.waits.length; j++) if (A.dev.occ[arm.waits[j]]) io[4] = 0;
      const ev = ARM.stepArm(arm, io);
      if (ev) this._event(A, arm, J, ev);
      this._drawArm(A);
      shown++;
    }
    this.stats.arms = shown;
  }
  // the vault over the arm's root, for the stalk it hangs by
  _mount(A) { const v = A.arm.v; A.ceil = this._vault(A.H, v[ARM.ROOT], v[ARM.ROOT + 1] + 0.3, v[ARM.ROOT + 2]) + 0.3; A.has = null; A.big = Math.max(1, Math.min(1.75, Math.sqrt(A.arm.n[ARM.N_L]) * 1.25)); const up = v[ARM.STAT + 1] + 0.12 - v[ARM.ROOT + 1]; if (up > 0.1 && !(A.ceil > up)) A.ceil = up; }
  _letGo(A) {
    const a = A.arm;
    if (!a) return;
    const free = (J) => { if (J && J.dir > 0) A.W.hold[J.home === undefined ? J.k : J.home] = 0; };
    free(a.job); a.jobs.forEach(free);
    a.jobs.length = 0; a.job = null; a.got = null; a.leg = -1; a.n[ARM.N_T] = 0;
  }
  // nothing to do: goods a machine's drop station waits for; else, while it works, what it eats from a carrier that truly has it
  _offer(A) {
    const W = A.W, arm = A.arm, L = W.L;
    if (!arm.inn) return;
    A.feed -= this.F[3];
    const v = L[L_V], ahead = -(v > 0 ? v * arm.meetIn : 0) - 1.2, feed = A.feed <= 0 && A.dev.pw !== 0 && this._works(A.dev);
    for (let k = 0; k < W.slots; k++) {
      let o = k * W.pitch + L[L_S] - A.st.s;
      o %= W.len; if (o < 0) o += W.len; if (o > W.len * 0.5) o -= W.len;
      if (o < ahead || o > 0.2) continue;
      if (A.st.do !== 'load' && W.ride[k] && !W.hold[k] && !(W.due[k] > 0) && !W.took[k] && arm.inn.res.indexOf(W.rideName[k]) >= 0) { if (ARM.giveJob(arm, -1, k, W.rideName[k], 1)) return; }
      if (!feed || W.gap[k] || W.ride[k] || W.lent[k]) continue;
      const back = W.res[k] === EMPTY, name = W.name[k];
      if (arm.inn.res.indexOf(name) < 0) continue;
      if (W.twin ? W.twin.cn[k] < 1 || W.twin.cl[k] !== W.twin.use[k] : !back && this._count(A.H, W, k) < 1) continue;
      if (ARM.giveJob(arm, -1, k, name, 1)) { A.feed = 24 + (k * 13 + A.W.i * 5) % 23; return; }
    }
    if (feed) A.feed = 1.5;
  }
  _works(d) { const o = d.occ; if (!o || !o.length) return true; for (let i = 0; i < o.length; i++) if (o[i]) return true; return false; }
  _event(A, arm, J, ev) {
    const W = A.W, v = arm.v;
    // (and the racks' own part is told at once what this arm has done to a rack in sight)
    const T = W.twin, tell = T && typeof this.hub.ways.setLoad === 'function';
    if (ev === 1) { A.has = resI(J.res); if (J.dir < 0) { J.set = true; if (W.took[J.k] < 200) W.took[J.k]++; if (tell) this.hub.ways.setLoad(A.H.id, W.id, J.k, J.res === 'empty' ? null : J.res, T.cn[J.k] > 0 ? T.cn[J.k] - 1 : 0); } }
    else if (ev === 2) { J.set = true; if (tell) this.hub.ways.setLoad(A.H.id, W.id, J.k, J.res, J.n); if (J.home === undefined) W.hold[J.k] = 0; else { W.lent[J.k] = 1; W.lentName[J.k] = J.res; } }
    const fx = this.hub.fx;
    if (fx && fx.mover) fx.mover(ev === 1 ? 'take' : ev === 2 ? 'hang' : ev === 3 ? 'set' : 'flinch', v[ARM.TIP], v[ARM.TIP + 1], v[ARM.TIP + 2]);
  }
  // an arm: its stalk to the vault and its strut to the rail, two links of bone, the wrist, four claws of two joints each -
  // open, closing, closed on what it has -, dark ribs clasping every joint
  _drawArm(A) {
    const arm = A.arm, v = arm.v, n = arm.n, I = this.limbs, R = this.ribs, near = A.near < FINE * 0.8, hook = arm.a === 'hook', big = hook ? 1 : A.big;       // (big: a longer limb is a stouter one)
    const rx = v[ARM.ROOT], ry = v[ARM.ROOT + 1], rz = v[ARM.ROOT + 2], sx = v[ARM.SIDEV], sz = v[ARM.SIDEV + 2], tx = v[ARM.TANV], tz = v[ARM.TANV + 2];
    // its stalk and its strut
    E[8] = tx; E[9] = 0; E[10] = tz;
    if (A.ceil > 0.3 && A.ceil < 14) {
      const m = Math.max(1, Math.min(8, Math.round(A.ceil / (near ? 1.35 : 4.5))));
      for (let j = 0; j < m; j++) {                                        // (a column of its own vertebrae, thickening into the vault)
        const u = j / m, u1 = (j + 1.04) / m;
        E[0] = rx + sx * 0.1 * u1 * u1; E[1] = ry + A.ceil * u1; E[2] = rz + sz * 0.1 * u1 * u1; E[3] = rx + sx * 0.1 * u * u; E[4] = ry + A.ceil * u; E[5] = rz + sz * 0.1 * u * u; E[6] = (0.12 + 0.07 * u1 * u1) * (hook ? 1 : A.big); E[7] = E[6]; span(I);
      }
    }
    E[0] = v[ARM.STAT]; E[1] = v[ARM.STAT + 1] + 0.16; E[2] = v[ARM.STAT + 2]; E[3] = rx; E[4] = Math.max(ry + 0.03, v[ARM.STAT + 1] + 0.12); E[5] = rz; E[6] = near ? 0.09 : 0.14; E[7] = 0.08; span(near ? I : R);              // (over the racks, never through them)
    if (arm.a === 'chute') { this._chute(A); return; }
    // the links
    this.F[20] = big;
    E[8] = v[ARM.POLE]; E[9] = v[ARM.POLE + 1]; E[10] = v[ARM.POLE + 2];
    this._link(arm, ARM.ROOT, ARM.ELB, hook ? 1 : 0, near);
    if (hook) { E[0] = v[ARM.ELB]; E[1] = v[ARM.ELB + 1]; E[2] = v[ARM.ELB + 2]; E[3] = v[ARM.WRI]; E[4] = v[ARM.WRI + 1]; E[5] = v[ARM.WRI + 2]; E[6] = 0.04; E[7] = 0.04; span(near ? I : R); } else this._link(arm, ARM.ELB, ARM.WRI, 2, near);
    const hx = v[ARM.HDIR], hy = v[ARM.HDIR + 1], hz = v[ARM.HDIR + 2], wx = v[ARM.WRI], wy = v[ARM.WRI + 1], wz = v[ARM.WRI + 2];
    E[0] = wx; E[1] = wy; E[2] = wz; E[3] = wx + hx * 0.17; E[4] = wy + hy * 0.17; E[5] = wz + hz * 0.17; E[6] = 0.1; E[7] = 0.1; E[8] = tx; E[9] = 0; E[10] = tz; span(near ? I : R);
    // the joints: each a knuckle - an axle of bone across it, and a cage of dark claws springing from it and closing on the
    // link beyond; near, a sinew over the bend that slackens and tightens with it
    for (let j = 0; j < 3; j++) {
      const o = j === 0 ? ARM.ROOT : j === 1 ? ARM.ELB : ARM.WRI, b = j === 0 ? ARM.ELB : j === 1 ? ARM.WRI : ARM.TIP, r = (j === 0 ? 0.15 : j === 1 ? 0.125 : 0.075) * (j === 2 ? 0.5 + big * 0.5 : big);
      let dx = v[b] - v[o], dy = v[b + 1] - v[o + 1], dz = v[b + 2] - v[o + 2];
      const l = Math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; dx /= l; dy /= l; dz /= l;
      // (the axle: level and square to the link; the third way: along the link's back)
      let ax = -dz, az = dx; const al = Math.sqrt(ax * ax + az * az);
      if (al < 0.05) { ax = tx; az = tz; } else { ax /= al; az /= al; }
      const bx = dy * az, by = dz * ax - dx * az, bz = -dy * ax;
      if (near && A.near < FINE * 0.6) { E[0] = v[o] - ax * r * 1.35; E[1] = v[o + 1]; E[2] = v[o + 2] - az * r * 1.35; E[3] = v[o] + ax * r * 1.35; E[4] = v[o + 1]; E[5] = v[o + 2] + az * r * 1.35; E[6] = r * 0.85; E[7] = r * 0.85; E[8] = bx; E[9] = by; E[10] = bz; span(I); }
      const m = near ? 6 : 3, len = l * 0.5 < r * 3.4 ? l * 0.5 : r * 3.4;
      for (let k = 0; k < m; k++) {
        const a = (k + 0.5) / m * TAU, c = Math.cos(a), q = Math.sin(a), ox = ax * c + bx * q, oy = by * q, oz = az * c + bz * q, u = len * (0.8 + 0.2 * (k & 1));
        E[0] = v[o] + ox * r * 0.95 - dx * r * 0.7; E[1] = v[o + 1] + oy * r * 0.95 - dy * r * 0.7; E[2] = v[o + 2] + oz * r * 0.95 - dz * r * 0.7;
        E[3] = v[o] + ox * r * 0.5 + dx * u; E[4] = v[o + 1] + oy * r * 0.5 + dy * u; E[5] = v[o + 2] + oz * r * 0.5 + dz * u;
        E[6] = r * (near ? 0.62 : 1.1); E[7] = r * 0.8; E[8] = dy * oz - dz * oy; E[9] = dz * ox - dx * oz; E[10] = dx * oy - dy * ox; span(R);
      }
      if (j === 1 && near) {
        const w = 0.16 * big, p0 = v[ARM.POLE], p1 = v[ARM.POLE + 1], p2 = v[ARM.POLE + 2];
        const fx = v[ARM.ELB] + p0 * w, fy = v[ARM.ELB + 1] + p1 * w, fz = v[ARM.ELB + 2] + p2 * w;
        E[8] = ax; E[9] = 0; E[10] = az; E[6] = 0.05 * big; E[7] = E[6];
        E[0] = v[ARM.ROOT] + (v[ARM.ELB] - v[ARM.ROOT]) * 0.12 + p0 * w; E[1] = v[ARM.ROOT + 1] + (v[ARM.ELB + 1] - v[ARM.ROOT + 1]) * 0.12 + p1 * w; E[2] = v[ARM.ROOT + 2] + (v[ARM.ELB + 2] - v[ARM.ROOT + 2]) * 0.12 + p2 * w;
        E[3] = fx; E[4] = fy; E[5] = fz; span(R);
        E[0] = fx; E[1] = fy; E[2] = fz; E[3] = v[ARM.ELB] + (v[ARM.WRI] - v[ARM.ELB]) * 0.8; E[4] = v[ARM.ELB + 1] + (v[ARM.WRI + 1] - v[ARM.ELB + 1]) * 0.8; E[5] = v[ARM.ELB + 2] + (v[ARM.WRI + 2] - v[ARM.ELB + 2]) * 0.8; span(R);
      }
    }
    // the hand: claws round what it holds (a pump's nozzle: three, closing on the neck)
    const px = wx + hx * 0.15, py = wy + hy * 0.15, pz = wz + hz * 0.15;
    if (A.near < FINE * 1.8) {
      let ax = -hz, az = hx, al = Math.sqrt(ax * ax + az * az);
      if (al < 0.05) { ax = tx; az = tz; al = 1; }
      ax /= al; az /= al;
      const bx = hy * az, by = hz * ax - hx * az, bz = -hy * ax, m = arm.a === 'pump' ? 3 : 4, grip = n[ARM.N_G], held = arm.got ? G_W[A.has] : 0.1;
      const open = 0.2 - (0.2 - (0.05 + held * 0.42)) * grip, tip = 0.17 - (0.17 - (0.02 + held * 0.3)) * grip;
      for (let k = 0; k < m; k++) {
        const a = (k + 0.5) / m * TAU, c = Math.cos(a), s = Math.sin(a), ox = ax * c + bx * s, oy = by * s, oz = az * c + bz * s;
        E[0] = px + ox * 0.035; E[1] = py + oy * 0.035; E[2] = pz + oz * 0.035; E[3] = px + ox * open + hx * 0.09; E[4] = py + oy * open + hy * 0.09; E[5] = pz + oz * open + hz * 0.09;
        E[6] = 0.05; E[7] = 0.06; E[8] = hy * oz - hz * oy; E[9] = hz * ox - hx * oz; E[10] = hx * oy - hy * ox; span(R);
        E[0] = E[3]; E[1] = E[4]; E[2] = E[5]; E[3] = px + ox * tip + hx * 0.31; E[4] = py + oy * tip + hy * 0.31; E[5] = pz + oz * tip + hz * 0.31; E[6] = 0.042; E[7] = 0.05; span(R);
      }
    }
    if (arm.got) {
      // what it carries hangs plumb from its grip
      const w = G_W[A.has], h = G_H[A.has];
      B[0] = v[ARM.TIP]; B[1] = v[ARM.TIP + 1] + 0.09; B[2] = v[ARM.TIP + 2]; B[3] = tx * w; B[4] = 0; B[5] = tz * w; B[6] = 0; B[7] = h; B[8] = 0; B[9] = -tz * w; B[10] = 0; B[11] = tx * w;
      this._goods(A.has);
    }
  }
  // a link from joint a to joint b: a sleeve as long as it is grown, and out of it, as far as it must reach, a thinner bone
  _link(arm, a, b, kind, near) {
    const w = LINK_W[kind] * this.F[20];
    const v = arm.v, I = this.limbs, dx = v[b] - v[a], dy = v[b + 1] - v[a + 1], dz = v[b + 2] - v[a + 2], l = Math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9, s = near ? Math.min(0.97, arm.n[ARM.N_L] * 0.92 / l) : 1;        // (far off: one bone the whole way)
    E[0] = v[a]; E[1] = v[a + 1]; E[2] = v[a + 2]; E[3] = v[a] + dx * s; E[4] = v[a + 1] + dy * s; E[5] = v[a + 2] + dz * s; E[6] = w; E[7] = w; span(I);
    if (s > 0.96) return;
    const q = Math.max(0, s - 0.2);
    E[0] = v[a] + dx * q; E[1] = v[a + 1] + dy * q; E[2] = v[a + 2] + dz * q; E[3] = v[b]; E[4] = v[b + 1]; E[5] = v[b + 2]; E[6] = w * 0.68; E[7] = w * 0.68; span(I);
  }
  // a chute: a trough of ribs from the rail's side down to the machine's mouth, and what slides in it
  _chute(A) {
    const arm = A.arm, v = arm.v, R = this.ribs, I = this.limbs, F = this.F, ax = v[ARM.HANG], ay = v[ARM.HANG + 1] - 0.45, az = v[ARM.HANG + 2];
    const bx = v[ARM.PIN], by = v[ARM.PIN + 1] + 0.3, bz = v[ARM.PIN + 2], dx = bx - ax, dy = by - ay, dz = bz - az, h = Math.sqrt(dx * dx + dz * dz) + 1e-6;
    const ox = h > 0.05 ? -dz / h : v[ARM.TANV], oz = h > 0.05 ? dx / h : v[ARM.TANV + 2], ln = Math.sqrt(dx * dx + dy * dy + dz * dz), n = Math.min(12, Math.max(4, Math.floor(ln / 0.3)));
    for (let g = -1; g < 2; g += 2) { E[0] = ax + ox * g * 0.17; E[1] = ay + 0.05; E[2] = az + oz * g * 0.17; E[3] = bx + ox * g * 0.1; E[4] = by + 0.05; E[5] = bz + oz * g * 0.1; E[6] = 0.05; E[7] = 0.05; E[8] = 0; E[9] = 1; E[10] = 0.01; span(I); }
    for (let i = 0; i <= n; i++) {
      const u = i / n, w = 0.2 - 0.08 * u, x = ax + dx * u, y = ay + dy * u, z = az + dz * u;
      for (let g = -1; g < 2; g += 2) { E[0] = x + ox * g * w; E[1] = y + 0.07; E[2] = z + oz * g * w; E[3] = x - ox * g * 0.02; E[4] = y - 0.05; E[5] = z - oz * g * 0.02; E[6] = 0.2; E[7] = 0.06; E[8] = dx; E[9] = dy; E[10] = dz; span(R); }
    }
    E[0] = v[ARM.ROOT]; E[1] = v[ARM.ROOT + 1]; E[2] = v[ARM.ROOT + 2]; E[3] = ax; E[4] = ay + 0.02; E[5] = az; E[6] = 0.07; E[7] = 0.07; E[8] = ox; E[9] = 0; E[10] = oz; span(I);
    if (!arm.got) return;
    for (let j = 0; j < 4; j++) {
      const u0 = (arm.n[ARM.N_T] - j * 0.11) / (ARM.SLIDE_S - 0.35);
      if (u0 < 0 || u0 > 1) continue;
      const u = u0 * u0 * 0.7 + u0 * 0.3;
      B[0] = ax + dx * u + ox * ((j & 1) * 0.08 - 0.04); B[1] = ay + dy * u + 0.06; B[2] = az + dz * u + oz * ((j & 1) * 0.08 - 0.04);
      F[14] = j * 2 + u * 7; this._lump(A.has);
    }
  }

  // ---------------------------------------------------------------------------------------------- the pumps
  // three rows of four shoes on cams, pressed on in turn: a wave along the main as fast as the hive's level of it drives it
  // (at most every 2.5 s), standing when nothing flows
  _pumps(H) {
    const C = this.hub.conduits, Lv = (C && C.levels && C.levels.get(H.id)) || null;
    H.tick = (H.tick | 0) + 1;
    const read = H.tick % 15 === 1;
    for (let i = 0; i < H.pumps.length; i++) this._pump(H, H.pumps[i], Lv, read);
  }
  _pump(H, p, Lv, read) {
    const F = this.F, R = this.ribs, dx = p.p[0] - F[0], dy = p.p[1] - F[1], dz = p.p[2] - F[2], d2 = dx * dx + dy * dy + dz * dz;
    if (d2 > SEE * SEE * 0.5 || !this._seen(H, p.deck)) return;
    if (read) { const lv = Lv ? Lv[p.key] : 0; p.ph[2] = lv > 0.02 ? lv < 1 ? 0.12 + 0.28 * lv : 0.4 : 0; }      // (four times a second: a number read out of an object is made anew)
    F[16] = p.ph[2] - p.ph[1]; F[17] = 0.2 * F[3]; if (F[16] > F[17]) F[16] = F[17]; else if (F[16] < -F[17]) F[16] = -F[17];
    p.ph[1] += F[16]; p.ph[0] += p.ph[1] * F[3];
    const T = p.T, S = p.S, U = p.U;
    for (let k = 0; k < 3; k++) {
      F[17] = Math.cos((p.ph[0] - k / 3) * TAU + p.seed); if (F[17] < 0) F[17] = 0;
      F[18] = p.r + 0.085 - 0.05 * F[17] * F[17];
      const r = F[18], t = (k - 1) * 0.24;
      for (let j = 0; j < 4; j++) {
        const a = (j + 0.5) * Math.PI / 2, c = Math.cos(a), s = Math.sin(a), nx = S[0] * c + U[0] * s, ny = S[1] * c + U[1] * s, nz = S[2] * c + U[2] * s, ex = -S[0] * s + U[0] * c, ey = -S[1] * s + U[1] * c, ez = -S[2] * s + U[2] * c, w2 = p.r * 0.72 + 0.03;
        const x = p.p[0] + T[0] * t + nx * r, y = p.p[1] + T[1] * t + ny * r, z = p.p[2] + T[2] * t + nz * r;
        E[0] = x - ex * w2; E[1] = y - ey * w2; E[2] = z - ez * w2; E[3] = x + ex * w2; E[4] = y + ey * w2; E[5] = z + ez * w2; E[6] = 0.17; E[7] = 0.3; E[8] = T[0]; E[9] = T[1]; E[10] = T[2];
        span(R);
      }
    }
  }

  // ---------------------------------------------------------------------------------------------- the back-racks
  _racks() {
    const g = this.game, E1 = g && g.entities && g.entities.map;
    if (E1 && E1.forEach) E1.forEach(this._drone || (this._drone = (e) => this._rack(e)));
  }
  _rack(e) {
    const s = e && e.last, m = e && e.model, F = this.F, K = this.pack;
    if (!s || !m || !m.j || !m.j.chest || !(m.s > 0) || !e.pos || !(s.tend || s.pack) || (e.obj && e.obj.visible === false)) return;
    const dx = e.pos[0] - F[0], dy = e.pos[1] - F[1], dz = e.pos[2] - F[2];
    if (dx * dx + dy * dy + dz * dz > 900) return;
    backRack(s, m._co, K);
    if (!K.on) return;
    const a = m.j.chest.matrixWorld.elements, q = 1 / m.s, hi = m.B && fin(m.B.chestH) ? m.B.chestH : 11, back = m.B && fin(m.B.chestD) ? m.B.chestD * 0.5 : 2.2;
    let res = RES_I.crate;
    if (K.res) res = resI(K.res); else if (s.tend && ARM.OUT[s.tend.k]) res = resI(ARM.OUT[s.tend.k].res[0]);
    // (the chest's own frame in pixels: x across, y up, z to her back)
    const ax = 0.36 * q, ay = 0.42 * q, az = 0.24 * q, y0 = hi * 0.86, z0 = back + 0.15 * q;
    this._joint(a, y0, z0, 0); const ox = B[0], oy = B[1], oz = B[2];
    B[3] = a[0] * ax; B[4] = a[1] * ax; B[5] = a[2] * ax; B[6] = a[4] * ay; B[7] = a[5] * ay; B[8] = a[6] * ay; B[9] = a[8] * az; B[10] = a[9] * az; B[11] = a[10] * az;
    put(this.carts);
    for (let i = 0; i < K.n; i++) {
      const w = Math.min(0.2, G_W[res]) * q, h = Math.min(0.3, G_H[res]) * q, y = (i === 2 ? 0.16 : -0.1) * q, x = (i === 2 ? 0 : i ? 0.085 : -0.085) * q;
      B[0] = ox + a[0] * x + a[4] * y; B[1] = oy + a[1] * x + a[5] * y; B[2] = oz + a[2] * x + a[6] * y;
      B[3] = a[0] * w; B[4] = a[1] * w; B[5] = a[2] * w; B[6] = a[4] * h; B[7] = a[5] * h; B[8] = a[6] * h; B[9] = a[8] * w; B[10] = a[9] * w; B[11] = a[10] * w;
      this._goods(res);
    }
  }
  _joint(a, y, z) { B[0] = a[12] + a[4] * y + a[8] * z; B[1] = a[13] + a[5] * y + a[9] * z; B[2] = a[14] + a[6] * y + a[10] * z; }
}

const MADE = new WeakMap();
// the hub's one part of movers and arms (a second call: the same, env merged in). env (all optional): S(hive, way) the metres a
// way has run (the racks' own), slot(way, k) -> {res, u, gap, empty}, materials, uniforms
export function makeMovers(hub, env = {}) {
  if (!hub || typeof hub !== 'object') return null;
  const e = env && typeof env === 'object' ? env : {}, have = MADE.get(hub);
  if (have) { Object.assign(have.env, e); return have; }
  const M = new Movers(hub, Object.assign({}, e));
  MADE.set(hub, M);
  return M;
}

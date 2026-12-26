// What goes through a plant, as something to look at (sentient/androids/plant/cargo.py show).  Nobody is changed into a thing here: whoever is on
// the hook is their own model, face and all; what the compactor makes of them is their own parts pressed into a box, and the face on the front of
// it is still theirs, and still moves.
//
//   Cargo(d)   one piece: .set(d) it looks different now; .pose(mode, dt, st) how it holds itself (act.js); .free()
//      modes   hang     by the ring in the neck     stand  on its feet     lie    on a belt, on a table     sit    a head in its cradle     box    a thing
//              held     its limbs are the machine's (st.ctl)     heap   thrown down somewhere     fall   on the way there     raw    as whoever has hold of it has it
//      .hangAt(ring, yaw, dt, ax, az, o)  .layOn(p, yaw, dt, o)  .to(p, q, dt)     where it is: and never in two places one after another without having gone there
//   face, shell    what somebody looked like, off them: their own head, cut to a mask, that goes on making faces;  the front of their chest     (uCut goes with it: _slice)
//   plate          somebody, rolled: their own model, as they were laid, and a hand's breadth deep   (PINS: how that was;  fired: black, and shining)
//   vox, cord, ware, crate    wares.js
//   Limb(look)      an arm or a leg by itself: its joints still move, for a while
//   pressed(looks, [w, h, d], seed, head)   parts pressed into a box: one geometry
import * as THREE from 'three';
import { AndroidModel, loose } from '../model.js';
import { bake, baking } from '../machines.js';
import { androidMaterial } from '../mat.js';
import { LOOK_PX, shadeHex } from '../kit.js';
import { parseLook } from '../designs.js';
import { U, M, G, Kit, KIND, PAT, fin, withPat, clamp, lerp, smooth, seeded, TAU, hash1 } from './rig.js';
import { part } from '../model.js';
import { Act, nape } from './act.js';
import { WARE } from './wares.js';
import { Nod } from '../nod.js';

const geos = new Map(), KEEP = 90;
function kept(key, make) { let e = geos.get(key); if (e) { geos.delete(key); geos.set(key, e); return e; } e = make(); if (!e) return null; e.refs = 0; geos.set(key, e); if (geos.size > KEEP) for (const [k, v] of geos) { if (geos.size <= KEEP) break; if (v.refs > 0 || v === e) continue; geos.delete(k); if (v.geo) v.geo.dispose(); } return e; }
// a part as one geometry, in metres, its joint at the origin
export function partGeo(look) { return kept('p:' + look, () => { const l = loose(look); if (!l) return null; const g = bake([l.group]), o = { geo: g, size: l.size, mid: l.mid }; l.dispose(); return g ? o : null; }); }
export function kitGeo(key, fn, k = U) { return kept('k:' + key, () => { const K = new Kit({ wear: 0.5, seed: hash1(key) % 90 }); fn(K); const g = K.build(); if (!g) return null; g.scale(k, k, k); g.computeBoundingSphere(); return { geo: g }; }); }

// what somebody (or a part of somebody) is made of, one part at a time: they are kept (model.js part), and whoever is put together of them after that takes a moment
// (what is pressed into a box takes its parts one by one as it is: pressing)
export function* partsOf(d) {
  const of = d.k === 'cube' || d.k === 'flat' || d.k === 'plate' ? [] : d.of || [], one = (p) => { try { const t = part(p); t.used = 1; return t; } catch (e) { return null; } };        // (a part that can not be made: whoever is made of it says so)
  for (const look of [d.head, d.body, ...of, d.k === 'part' && String(of[0]).includes('+') ? bareHead(of[0]) : null]) {
    const p = parseLook(look); if (!p) continue; const t = one(p); yield p.s;
    if (t && p.on) for (const s of ['l_arm', 'r_arm', 'l_leg', 'r_leg']) if (p.on[s] && !(t.tracked && s.endsWith('leg'))) { one(p.on[s]); yield s; }
  }
}

// ------------------------------------------------------------------------------------------------- pressed
const V = new THREE.Vector3(), N = new THREE.Vector3();
export function pressed(looks, dim, seed = 1, head = null) { for (const g = pressing(looks, dim, seed, head); ;) { const q = g.next(); if (q.done) return q.value; } }
// ... a piece at a time (yield: the rest of it may wait for the next frame - 'long': and had better), the geometry at the end
export function* pressing(looks, dim, seed = 1, head = null) {
  const own = []; own.whole = false; try { return yield* press(own, looks, dim, seed, head); } finally { if (!own.whole) for (const o of own) (o.dispose || (() => 0)).call(o); }       // (given up half-way: nothing of it stays behind)
}
function* press(own, looks, dim, seed, head) {
  const r = seeded(seed * 7 + 3), [w, h, d] = dim, hw = w / 2, hd = d / 2, L = [], flat = h < 0.3, s = 1 / U, all = looks.flatMap((q) => String(q).split('+')), front = head || all.some((q) => /\.h\./.test(q));
  // what fills it, to the edges: shell in the colours they were, plates, wire
  const hue = []; for (const q of all) { const p = parseLook(q), c = p && (p.col && p.col.s || p.d && p.d.pal && p.d.pal.s); if (c) hue.push(c); } const own_ = hue.length ? hue.map((c) => fin(shadeHex(c, 0.62 + r() * 0.3), { k: KIND.paint, gloss: 0.25 })) : [M.rust, M.old, M.cream, M.iron], col = [...own_, ...own_, M.dull, M.iron, M.rust];
  const K = new Kit({ wear: 0.62, seed: seed % 90 }); K.box(0, h * s / 2, 0, w * s * 0.86, h * s * 0.9, d * s * 0.86, withPat(fin(hue[0] ? shadeHex(hue[0], 0.34) : '#3a2a20', { k: KIND.paint, gloss: 0.15 }), [PAT.rivet, 2.6, 0, 0]), { ch: 0.7 });
  for (let i = 0; i < (flat ? 22 : 34); i++) {
    const a = Math.floor(r() * 6), u = (r() - 0.5) * 0.92, v = (r() - 0.5) * 0.92, q = 2 + r() * 3.4, p = [u * w * s, h * s * (0.5 + v), v * d * s], t = [q * (0.6 + r()), q * (0.5 + r()), q * (0.6 + r())]; if (a < 2) { p[0] = (a ? 1 : -1) * w * s * 0.47; p[1] = h * s * (0.5 + v); p[2] = u * d * s; t[0] = 1.2; } else if (a < 4) { p[1] = h * s * (a === 2 ? 0.03 : 0.97); t[1] = 1.2; } else { p[2] = (a === 4 ? 1 : -1) * d * s * 0.47; t[2] = 1.2; if (a === 5 && front && !flat && Math.abs(u) < 0.34 && v > -0.3) continue; }
    K.box(...p, ...t, col[Math.floor(r() * col.length)], { ch: 0.2, r: [r() * 0.3 - 0.15, r() * 0.3 - 0.15, r() * 0.5 - 0.25] });
  }
  for (let i = 0; i < 6; i++) { const z = i < 2 && front ? 1 : r() < 0.5 ? -1 : 1, q = () => [(r() - 0.5) * w * s * 0.98, r() * h * s, z * d * s * 0.5]; K.tube([q(), q(), q()], 0.42, r() < 0.4 ? M.sinew : fin(['#b83a2e', '#2f5fae', '#d9b43a', '#d8d4c8'][Math.floor(r() * 4)], { k: KIND.rubber, gloss: 0.3 }), { seg: 4 }); }
  // (two bands of steel round it, or it would come open again)
  if (!flat) for (const e of [-1, 1]) { const x = e * w * s * (0.37 + r() * 0.05), y = h * s / 2, f = M.steel, W = 1.5; for (const [py, pz, sy, sz] of [[h * s - 0.1, 0, 0.5, d * s], [0.1, 0, 0.5, d * s], [y, d * s / 2 - 0.1, h * s, 0.5], [y, -d * s / 2 + 0.1, h * s, 0.5]]) K.box(x, py, pz, W, sy, sz, f, { ch: 0 }); K.box(x, h * s * 0.5, -d * s / 2, 2.4, 1.6, 0.9, M.iron, { ch: 0.2 }); }
  const kg = K.build(); kg.scale(U, U, U); const km = new THREE.Mesh(kg, null); km.updateMatrixWorld(true); L.push(km); own.push(kg); yield 'box';
  // each piece of them, by itself: folded, and pushed out through one of the sides - what stands out past it is pressed flat on it below
  const BX = new THREE.Box3(), put = (l, rot, at, k) => { const g = new THREE.Group(), q = new THREE.Group(); q.add(l.group); g.add(q); q.rotation.set(...rot, 'YXZ'); q.scale.set(...(Array.isArray(k) ? k : [k, k, k])); g.updateMatrixWorld(true); BX.setFromObject(g); BX.getCenter(V); g.position.set(at[0] - V.x, at[1] - V.y, at[2] - V.z); L.push(g); };
  const limbs = all.filter((q) => /\.(la|ra|ll|rl)\./.test(q)), sides = [0, 1, 2, 3, 4, 0, 1, 3]; let heads = 0, n = 0; for (let i = sides.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [sides[i], sides[k]] = [sides[k], sides[i]]; }
  for (const look of all) {
    yield 'pressed in';
    if (/\.h\./.test(look)) { if (heads++ === 0 && !head) { const l = loose(look); if (l) { own.push(l); put(l, [(r() - 0.5) * 0.3, (r() - 0.5) * 0.4, (r() - 0.5) * 0.6], [(r() - 0.5) * w * 0.12, h * 0.56, -hd * 0.8], flat ? 1 : 1.25); } } continue; }
    if (/\.t\./.test(look)) { const l = loose(look); if (l) { own.push(l); put(l, flat ? [-Math.PI / 2, r() * TAU, 0] : [(r() - 0.5) * 0.9, r() * TAU, (r() - 0.5) * 1.2], [(r() - 0.5) * w * 0.2, h * 0.46, d * 0.14], flat ? 1 : [1.25, 1.1, 1.3]); } continue; }
    if (!limbs.includes(look)) continue; const l = loose(look, null, { bend: flat ? 0.6 + r() : 2.0 + r() * 0.7 }); if (!l) continue; own.push(l); const f = flat ? 2 : sides[n % sides.length], turn = r() * TAU, off = () => (r() - 0.5) * 0.24; n++;
    if (f === 0 || f === 1) { const e = f ? 1 : -1; put(l, [turn, 0, 0], [e * hw * 0.93, h * (0.5 + off()), d * off()], [0.9, 1.12, 1.12]); } else if (f === 2) put(l, [turn, 0, Math.PI / 2], [w * off() * (flat ? 2.4 : 1), h * (flat ? 0.5 : 0.95), d * off() * (flat ? 2 : 1)], [0.9, 1.12, 1.12]); else if (f === 3) put(l, [turn, Math.PI / 2, 0], [w * off(), h * (0.5 + off()), hd * 0.93], [0.9, 1.12, 1.12]); else put(l, [turn, Math.PI / 2, 0], [w * off(), h * 0.14, -hd * 0.93], [0.8, 1.0, 1.0]);
  }
  // their face: on the front of it, spread by what pressed it there
  if (head) { const g = head.group, hh = head.head.h * head.s, kw = head.head.w * 2 * head.s, k = clamp(Math.min(h * 0.74 / hh, w * 0.7 / kw), 0.7, 1.65), kz = Math.min(k, 0.8); g.position.set((r() - 0.5) * w * 0.08, clamp(h * 0.55 - hh * k * 0.5, 0, Math.max(0, h - hh * k)), -hd + head.head.w * head.s * kz * 0.66); g.rotation.set((r() - 0.5) * 0.05, (r() - 0.5) * 0.05, (r() - 0.5) * 0.42); g.scale.set(k, k, kz); L.push(g); }
  yield 'long'; const geo = yield* baking(L); own.whole = true; for (const o of own) (o.dispose || (() => 0)).call(o); if (head) { head.group.position.set(0, 0, 0); head.group.rotation.set(0, 0, 0); head.group.scale.setScalar(1); }
  yield 'long';
  // (whatever is outside the box is pressed onto its side, a finger deep - and what stood out furthest is still on top; the box itself is a little rumpled)
  const P = geo.attributes.position, Q = geo.attributes.normal, q = flat ? 0.02 : 0.034, sq = (v, lo, hi) => (v < lo + q ? lo + q * Math.exp((v - lo - q) / 0.11) : v > hi - q ? hi - q * Math.exp((hi - q - v) / 0.11) : v);
  for (let i = 0; i < P.count; i++) {
    V.fromBufferAttribute(P, i); N.fromBufferAttribute(Q, i); const e = (Math.sin(V.x * 9.7 + V.y * 13.3 + seed) + Math.sin(V.z * 11.1 - V.y * 7.3)) * 0.004, x = sq(V.x, -hw - e, hw + e), y = sq(V.y, 0, h - Math.abs(e)), z = sq(V.z, -hd - e, hd + e); let hit = false; if (Math.abs(x - V.x) > 1e-4) { N.x += Math.sign(V.x) * 1.4; hit = true; } if (Math.abs(y - V.y) > 1e-4) { N.y += (V.y > h / 2 ? 1 : -1) * 1.4; hit = true; } if (Math.abs(z - V.z) > 1e-4) { N.z += Math.sign(V.z) * 1.4; hit = true; }
    if (hit) { N.normalize(); P.setXYZ(i, x, y, z); Q.setXYZ(i, N.x, N.y, N.z); }
  }
  yield 'long';
  // (what is inside it nobody will ever see, and what was pressed to nothing is nothing: a stack of these is a great many faces)
  const I = geo.index.array, keep = [], ix = hw * 0.915, iy0 = h * 0.045, iy1 = h * 0.955, iz = hd * 0.915, A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3();
  const deep = (v) => Math.abs(v.x) < ix && Math.abs(v.z) < iz && v.y > iy0 && v.y < iy1; for (let i = 0; i < I.length; i += 3) { A.fromBufferAttribute(P, I[i]); B.fromBufferAttribute(P, I[i + 1]); C.fromBufferAttribute(P, I[i + 2]); if (deep(A) && deep(B) && deep(C)) continue; V.copy(B).sub(A); N.copy(C).sub(A); if (V.cross(N).lengthSq() < 4e-10) continue; keep.push(I[i], I[i + 1], I[i + 2]); }
  return tight(geo, keep);
}
// a geometry with only those of its corners that are still used
function tight(geo, idx) {
  const map = new Int32Array(geo.attributes.position.count).fill(-1), out = new THREE.BufferGeometry(); let n = 0; for (const i of idx) if (map[i] < 0) map[i] = n++; for (const k in geo.attributes) { const a = geo.attributes[k], s = a.itemSize, src = a.array, dst = new Float32Array(n * s); for (let i = 0; i < map.length; i++) if (map[i] >= 0) for (let j = 0; j < s; j++) dst[map[i] * s + j] = src[i * s + j]; out.setAttribute(k, new THREE.BufferAttribute(dst, s)); }
  const I = n > 65535 ? new Uint32Array(idx.length) : new Uint16Array(idx.length); for (let i = 0; i < idx.length; i++) I[i] = map[idx[i]]; out.setIndex(new THREE.BufferAttribute(I, 1)); out.computeBoundingSphere(); out.computeBoundingBox(); geo.dispose(); return out;
}

// ------------------------------------------------------------------------------------------------- the small stuff
const heap = (K, r, n, R, h, pick) => { for (let i = 0; i < n; i++) { const t = i / n, a = r() * TAU, d = Math.sqrt(r()) * R * (1 - t * 0.8), q = pick(r); K.box(Math.sin(a) * d, 0.5 + t * h, Math.cos(a) * d, ...q.s, q.f, { ch: 0.16, r: [r() * 1.2, r() * 3, r() * 1.2] }); } };
const HIDE = fin('#4a2a1a', { k: KIND.cloth, gloss: 0.2, pat: [PAT.leather, 0, 0, 0] });
const strapped = (K, y, r, hh, f = HIDE) => { const L = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), q = 1.09 / Math.max(Math.abs(c), Math.abs(s)) * 0.985; L.push([s * q, y, -c * q]); } K.tube(L, 1, f, { seg: 4, flat: [r, hh], up: [0, 1, 0] }); };
const THINGS = {
  shred(K, r) { const f = [M.old, M.rust, M.dull, M.cream, M.iron, M.sinew, M.yellow, M.brass]; heap(K, r, 46, 8, 5, (q) => ({ s: [0.8 + q() * 3.4, 0.4 + q() * 0.6, 0.6 + q() * 1.6], f: f[Math.floor(q() * f.length)] })); for (let i = 0; i < 6; i++) K.wires((r() - 0.5) * 9, 4, (r() - 0.5) * 9, 1, 3, {}); },
  metal(K, r) { const f = [M.brass, M.copper, M.steel, M.iron, M.dull]; heap(K, r, 24, 5, 3.4, (q) => ({ s: [0.8 + q() * 1.8, 0.6 + q(), 0.8 + q() * 1.4], f: f[Math.floor(q() * f.length)] })); for (let i = 0; i < 3; i++) { K.push((r() - 0.5) * 7, 2 + r() * 2.4, (r() - 0.5) * 7, r() * 3, r() * 3, 0); G.gear(K, 1.7 + r() * 1.3, 10, 0.8, i % 2 ? M.brass : M.dull, { holes: false }); K.pop(); } K.wires(0, 4, 0, 4, 4, { spread: 2.6 }); },
  tote(K) { K.box(0, 1, 0, 13, 0.8, 9, M.old, { ch: 0.1 }); for (const s of [-1, 1]) { K.box(0, 3, s * 4.4, 13, 4.4, 0.6, M.old, { ch: 0.1 }); K.box(s * 6.3, 3, 0, 0.6, 4.4, 8.6, M.old, { ch: 0.1 }); K.box(s * 6.7, 4.4, 0, 0.4, 0.9, 3, M.iron); } },
  // a cradle for a head: a tin dish, a post either side, a roller under it
  cradle(K) { K.box(0, 0.5, 0, 9, 1, 9, M.iron, { ch: 0.2 }); K.lathe([[2.4, 3.6], [1.0, 4.2]], M.dull, { cap: true }); K.lathe([[2.5, 2.7], [2.3, 0.2]], M.black); for (const s of [-1, 1]) { K.box(s * 4.3, 3.4, 0.8, 0.7, 5.4, 1.4, M.rust2, { ch: 0.12 }); K.ball(s * 4.3, 6.2, 0.8, 0.7, M.brass); } K.box(0, 3.2, 4.2, 6, 4.6, 0.6, M.rust2, { ch: 0.1 }); K.box(0, 1.6, -4.55, 4, 1.2, 0.2, M.haz, { ch: 0.02 }); },
  // (made round a head two across, two deep and one high, from its neck up; whoever wears one stretches it to theirs)  a strap under the jaw and one over the brow ...
  strap(K) { strapped(K, 0.13, 0.034, 0.05); strapped(K, 0.87, 0.03, 0.04); for (const [y, z] of [[0.13, -1.12], [0.87, -1.12]]) K.box(0, y, z, 0.3, 0.1, 0.1, M.brass, { ch: 0.01 }); for (const s of [-1, 1]) K.box(s * 1.09, 0.5, 0.1, 0.05, 0.76, 0.3, HIDE, { ch: 0.01 }); },
  // ... the eyes bound ...
  strapb(K) { strapped(K, 0.13, 0.034, 0.05); strapped(K, 0.55, 0.05, 0.15, fin('#1c1712', { k: KIND.cloth, gloss: 0.1, pat: [PAT.leather, 0, 0, 0] })); K.box(0, 0.13, -1.12, 0.3, 0.1, 0.1, M.brass, { ch: 0.01 }); for (const s of [-1, 1]) { K.box(s * 0.45, 0.55, -1.16, 0.5, 0.2, 0.06, HIDE, { ch: 0.02 }); K.box(s * 1.1, 0.55, 0.3, 0.06, 0.16, 0.2, M.brass, { ch: 0.01 }); } },
  // ... or the mouth
  strapj(K) { strapped(K, 0.87, 0.03, 0.04); strapped(K, 0.24, 0.05, 0.12); K.box(0, 0.24, -1.2, 0.86, 0.26, 0.16, M.iron, { ch: 0.03 }); for (let i = 0; i < 5; i++) K.box(-0.3 + i * 0.15, 0.24, -1.29, 0.06, 0.2, 0.04, M.black, { ch: 0 }); for (const s of [-1, 1]) K.box(s * 1.09, 0.56, 0.1, 0.05, 0.62, 0.3, HIDE, { ch: 0.01 }); K.box(0, 0.87, -1.12, 0.3, 0.1, 0.1, M.brass, { ch: 0.01 }); },
  ingot(K) { K.box(0, 1.5, 0, 10, 3, 4.6, metalIngot, { ch: 0.4, t: [0.86, 0.74] }); K.text('RW', 0, 1.5, -2.36, 0.4, M.iron, {}); },
  capsule(K) { K.lathe([[7, 1.2], [6.2, 2.4], [-6.2, 2.4], [-7, 1.2]], M.dull, { cap: true }); for (const y of [-5, 0, 5]) K.lathe([[y + 0.6, 2.7], [y - 0.6, 2.7]], M.brass); },
  clip(K) { K.box(0, 0.6, 0, 3.4, 1.2, 4.6, M.iron, { ch: 0.2 }); for (const s of [-1, 1]) K.box(s * 1.7, -0.8, 0, 0.5, 2.6, 3.2, M.dull, { ch: 0.1, r: [0, 0, s * 0.16] }); },
};
// how somebody lies who is to be on a wall: [left arm: forward, in, out, elbow; right], [left leg: forward, out, knee; right], [head down, round], [back bowed, turned]
export const PINS = [
  { n: 'running', L: [2.3, 0, 0.35, 0.9], R: [-0.7, 0, 0.4, 1.5], l: [1.25, 0.08, 1.35], r: [-0.55, 0.06, 0.95], h: [0.1, 0.5], s: [0.1, 0.24] },
  { n: 'shielding', L: [2.0, 0.5, 0.2, 2.1], R: [1.7, 0.6, 0.3, 2.2], l: [0.3, 0.12, 0.5], r: [1.3, 0.1, 1.9], h: [0.55, -0.3], s: [0.4, -0.2] },
  { n: 'reaching', L: [3.0, 0, 0.12, 0.12], R: [0.5, 0.5, 0.3, 1.8], l: [-0.25, 0.1, 0.2], r: [0.9, 0.16, 1.4], h: [-0.35, 0.2], s: [-0.2, 0.1] },
  { n: 'falling', L: [2.5, 0, 0.95, 0.7], R: [2.1, 0, 0.7, 1.4], l: [0.8, 0.5, 1.7], r: [-0.3, 0.34, 1.0], h: [-0.4, -0.5], s: [-0.25, 0.3] },
  { n: 'carrying', L: [2.75, 0.2, 0.3, 1.0], R: [2.75, 0.2, 0.3, 1.0], l: [0.95, 0.06, 1.5], r: [0.0, 0.08, 0.15], h: [0.5, 0], s: [0.25, 0] },
];
export const pinned = (P, k) => { const q = PINS[(k || 0) % PINS.length]; for (const [a, v] of [[P.L, q.L], [P.R, q.R]]) { a[0] = v[0]; a[1] = v[1]; a[2] = v[2]; a[3] = v[3]; a[4] = 0.25; } P.l[0] = q.l[0]; P.l[1] = q.l[1]; P.l[2] = q.l[2]; P.r[0] = q.r[0]; P.r[1] = q.r[1]; P.r[2] = q.r[2]; P.n[0] = q.h[0]; P.n[1] = q.h[1]; P.s[0] = q.s[0]; P.c[1] = q.s[1]; P.up = 0; return 0.96; };
const metalIngot = fin('#8b8f92', { k: KIND.chrome, gloss: 0.3 });
const thing = (k, seed = 0) => kitGeo(k + ':' + seed, (K) => THINGS[k](K, seeded(seed * 13 + 5)));

// ------------------------------------------------------------------------------------------------- an arm, a leg
// The group's origin is the joint it came out of; it hangs down from there.  What is still in it goes on for a while: fingers shut and open, an elbow jumps, and
// now and then one goes along the belt a hand's breadth at a time.
const Va = new THREE.Vector3(), Vb = new THREE.Vector3(), Qa = new THREE.Quaternion(), Qb = new THREE.Quaternion(), Ea = new THREE.Euler(0, 0, 0, 'YXZ'), UPV = new THREE.Vector3(0, 1, 0), XV = new THREE.Vector3(1, 0, 0), Ma = new THREE.Matrix4();
export class Limb {
  constructor(look, mat, dice) {
    const p = parseLook(look), d = part(p), arm = this.arm = p.s.endsWith('arm'), s = LOOK_PX; d.used = 1; this.look = look; this.slot = p.s; this.r = dice; this.g = new THREE.Group(); const n = (q, y) => { const o = new THREE.Object3D(); o.position.y = y; q.add(o); return o; }, put = (o, k) => { if (d.geos[k]) o.add(new THREE.Mesh(d.geos[k], mat)); }; this.a = n(this.g, 0); this.a.scale.setScalar(s); this.b = n(this.a, -(arm ? d.U : d.A)); this.c = n(this.b, -(arm ? d.L : d.B)); if (arm) { put(this.a, 'upper'); put(this.b, 'fore'); put(this.c, 'hand'); this.f = n(this.c, -d.knuckle); put(this.f, 'fingers'); } else { put(this.a, 'thigh'); put(this.b, 'shin'); put(this.c, 'foot'); }
    this.l1 = (arm ? d.U : d.A) * s; this.l2 = (arm ? d.L : d.B) * s; this.len = this.l1 + this.l2 + (arm ? d.H * s : 0); this.w = (d.w || 2) * s; this.side = p.s[0] === 'l' ? 1 : -1; this.e = this.want = 0.3; this.h = this.hw = 0; this.k = this.kw = 0.5; this.ev = 0; this.t = dice() * 9; this.next = dice() * 3; this.live = 0.35 + dice() * 0.65; this.act = null; this.set();
  }
  set() { const s = this.arm ? 1 : -1; this.b.rotation.x = s * this.e; this.c.rotation.x = this.arm ? this.h : -0.4 + this.h; if (this.f) this.f.rotation.z = this.side * this.k; }
  // hold: {e, h, k} if somebody else says how it is bent
  step(dt, hold) {
    this.t += dt; const L = this.live; this.live = Math.max(0.08, L - dt * 0.006); if ((this.next -= dt) < 0) { const r = this.r(); this.act = r < 0.42 ? 'shut' : r < 0.66 ? 'jump' : r < 0.84 && this.arm && L > 0.4 ? 'walk' : 'still'; this.at = 0; this.next = 0.8 + this.r() * 5 * (1.6 - L); } this.at = (this.at || 0) + dt; const A = this.act, a = this.at; let e = hold ? hold.e : 0.32, h = hold && hold.h !== undefined ? hold.h : 0, k = hold && hold.k !== undefined ? hold.k : 0.45;
    if (A === 'shut') { const q = Math.sin(a * 5) * Math.exp(-a * 0.6) * L; k += q * 0.9; h += q * 0.3; } else if (A === 'jump') { const q = Math.exp(-a * 3.2) * Math.sin(a * 21) * L; e += Math.max(-0.3, q) * 0.9; h += q * 0.6; } else if (A === 'walk') { const q = Math.sin(a * 4.2); e += 0.35 * (0.5 + 0.5 * q) * L; h += 0.5 * Math.cos(a * 4.2) * L; k = 0.3 + 0.8 * Math.max(0, q) * L; }
    this.ev += ((e - this.e) * 170 - this.ev * 14) * Math.min(dt, 0.035); this.e = clamp(this.e + this.ev * Math.min(dt, 0.035), 0.02, 2.2); const q = Math.min(1, dt * 13); this.h += (h - this.h) * q; this.k += (clamp(k, 0, 1.6) - this.k) * q; this.set();
  }
  // where its wrist is, or its ankle, or a point of its forearm (t: 0 the elbow, 1 the wrist), from its root, as it is bent now
  grip(t, out) { const s = this.arm ? 1 : -1, x = s * this.e; return out.set(0, -this.l1 - Math.cos(x) * this.l2 * t, -Math.sin(x) * this.l2 * t); }
  // which way up it lies on something, along a direction of the ground: on its side, so its elbow is bent along the ground
  flat(yaw, out, flip = false) { Va.set(-Math.sin(yaw), 0, -Math.cos(yaw)); if (flip) Va.negate(); Vb.crossVectors(UPV, Va.clone().negate()); Ma.makeBasis(UPV, Va.clone().negate(), new THREE.Vector3().crossVectors(UPV, Va.clone().negate())); return out.setFromRotationMatrix(Ma); }
}

// ------------------------------------------------------------------------------------------------- one piece of it
const bareHead = (look) => String(look).split('.')[0] + '.0.h.3.777777700000', AXZ = [0, 0], RIN = new THREE.Vector3();
export class Cargo {
  // (bit: true, and a box is made a piece at a time by .more() - view.js _cargo; without it, all of it at once)
  constructor(d, bit = false) { this.bit = bit; this.rest = null; this.g = new THREE.Group(); this.id = d.id; this.seed = hash1(d.aid || d.id); this.r = seeded(this.seed + 5); this.light = [1, 0]; this.t = this.r() * 20; this.mat = null; this.vx = this.vz = 0; this.kick = 0; this.d = null; this.key = ''; this.acc = 0; this.sw = [0, 0]; this.o = { p: new THREE.Vector3(), q: new THREE.Quaternion(), v: 0, w: 0, dp: new THREE.Vector3(), dq: new THREE.Quaternion(), k: 0, t: 0, T: 0.3, at: -9 }; this.jumps = 0; this.last = 0; this.now = 0; this.set(d); }
  _want(d) { return d.k === 'unit' || d.k === 'cube' ? [d.k, d.head, d.body, d.k === 'unit' ? JSON.stringify(d.outfit || {}) : d.sz, d.blind || 0].join('|') : [d.k, (d.of || []).join('~'), d.gut || 0, Array.isArray(d.it) ? d.it.length : d.it, d.k === 'plate' ? d.pin || 0 : 0].join('|'); }
  // the box itself: at once, or what is left of the work for .more()
  _boxed(of, dim, m) {
    const have = (geo) => { this.own.push(geo); this.g.add(new THREE.Mesh(geo, this.mat)); };
    if (!this.bit) { have(pressed(of, dim, this.seed, m)); return; }
    this.rest = pressing(of, dim, this.seed, m); this.boxed = have;
  }
  // a piece of the work that is left (cargo made with bit).  true: it is all there
  // (and from then on whatever becomes of it is made at once: it is in somebody's sight)
  more() { if (this.rest) { const q = this.rest.next(); if (!q.done) return false; this.rest = null; this.boxed(q.value); } this.bit = false; return true; }
  // true: it has been made anew
  set(d) { const was = this.d; this.d = d; const k = this._want(d); if (k === this.key) { this._flags(d); return false; } if (was && this._lost(was, d)) { this.key = k; this._flags(d); return false; } this.key = k; const A = this.act, big = this.big; this._clear(); this._build(d); if (A && big && this.act && this.big) this.act.take(A); if (was && (big !== this.big || was.k !== d.k)) this.o.at = -9; this._flags(d); this._lit(); return true; }
  // the same body with a limb less: that limb is not there any more, and that is all
  _lost(a, b) {
    if (!this.m || !this.big || a.k !== b.k) return false; const A = a.k === 'unit' ? a.body : (a.of || [])[0], B = b.k === 'unit' ? b.body : (b.of || [])[0]; if (!A || !B || b.k === 'unit' && (a.head !== b.head || JSON.stringify(a.outfit || {}) !== JSON.stringify(b.outfit || {}) || (a.blind || 0) !== (b.blind || 0))) return false; const la = String(A).split('+'), lb = String(B).split('+'); if (la[0].split('.').slice(0, 3).join('.') !== lb[0].split('.').slice(0, 3).join('.')) return false; const S = { la: 'l_arm', ra: 'r_arm', ll: 'l_leg', rl: 'r_leg' }, of = (L) => new Set(L.slice(1).map((q) => S[q.split('.')[2]])), x = of(la), y = of(lb); for (const q of y) if (!x.has(q)) return false; for (const q of x) if (!y.has(q)) this.lose(q); return true;
  }
  lose(slot) { if (this.m && this.big && this.m.lose(slot)) { this._lit(); return true; } return false; }
  _clear() { if (this.rest) { this.rest.return(); this.rest = null; } if (this.m) { this.m.dispose(); this.m = null; } this.act = this.nod = this.limb = this.pg = null; if (this.mat && this.matOwn) this.mat.dispose(); this.mat = null; this.matOwn = false; for (const e of this.used || []) e.refs--; this.used = []; if (this.own) for (const g of this.own) g.dispose(); this.own = []; for (const c of [...this.g.children]) this.g.remove(c); this.cr = this.st = null; this.cutAt = null; }
  _mesh(e, mat, par = this.g) { if (!e) return null; e.refs++; this.used.push(e); const m = new THREE.Mesh(e.geo, mat); par.add(m); return m; }
  _build(d) {
    this.big = this.bare = this.torso = this.empty = false; this.h = 0.3; this.neck = 0; this.drawn = 0;
    if (d.k === 'unit' && d.head) {
      const m = this.m = new AndroidModel({ android: 1, head: d.head, body: d.body || null, outfit: d.outfit || {}, seed: this.seed, dirt: 0.35, sex: d.sex || 'f', blind: d.blind || 0 }); this.g.add(m.group); this.mat = m.mat; this.big = !!d.body; m.power = d.on ? 1 : 0; this.h = m.dims.H; this.neck = m.dims.H - m.head.h * m.s;
      if (!d.body) { this.cr = this._mesh(thing('cradle'), this.cm = this._own(androidMaterial())); this.cr.position.y = 0; this.worn = 0; m.group.position.y = 2.4 * U; this.h += 0.15; const h = m.looks.head; this.nod = new Nod(h.c, h.key, this.r); } else { this.act = new Act(m, this.r); this._ring(); }
    } else if (d.k === 'cube' && (d.of || []).length) {
      const s = d.sz || 0.5; let m = null; if (d.head) m = this.m = new AndroidModel({ android: 1, head: d.head, body: null, outfit: {}, seed: this.seed, dirt: 0.5, sex: 'f', blind: d.blind || 0 }); if (m) { m.power = d.on ? 1 : 0; m.update(0.05, { ad: { f: 'head', m: 'android_rack', c: d.on ? 1 : 0 }, uncon: !d.on }, {}); }
      this.mat = m ? m.mat : this._own(androidMaterial()); if (!m) this.mat.userData.uPower.value = 0; this.h = s; this._boxed(d.of, [s, s, s], m);
    } else if (d.k === 'cube') { const s = d.sz || 0.5; this.mat = this._own(androidMaterial()); this.h = s; this._boxed([], [s, s, s], null); }
    else if (d.k === 'flat') { this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 0; this.h = 0.13; this._boxed((d.of || []).slice(0, 3), [1.12, 0.13, 0.84], null); }
    else if (d.k === 'part' && d.of) {
      const L = d.of[0], slot = (L.split('+')[0].split('.')[2]) || 't';
      if (slot === 't' && L.includes('+')) { const m = this.m = new AndroidModel({ android: 1, head: bareHead(L), body: L, outfit: {}, seed: this.seed, dirt: 0.4, sex: 'f' }); m.behead(); this.g.add(m.group); this.mat = m.mat; this.big = this.bare = this.torso = true; this.neck = m.dims.H - m.head.h * m.s; this.h = this.neck + 0.05; m.update(0.05, { ad: { f: 'whole', l: 'walk', c: 0, dk: 1 }, yaw: 0, speed: 0, mv: [0, 0], anim: 'idle' }, {}); this.act = new Act(m, this.r); this._ring(); }
      else if (/^(la|ra|ll|rl)$/.test(slot)) { this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 0; this.limb = new Limb(L.split('+')[0], this.mat, this.r); this.g.add(this.limb.g); this.size = [this.limb.w, this.limb.len, this.limb.w]; this.h = 0.16; }
      else { const e = partGeo(L); this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 0; this.pg = new THREE.Group(); this.g.add(this.pg); if (e) { this._mesh(e, this.mat, this.pg); this.size = e.size; this.mid = e.mid; this.torso = slot === 't'; this.h = this.torso ? e.size[2] * 0.7 : 0.16; this.neck = this.torso ? e.size[1] : 0; if (slot === 'h') { this.torso = false; this.empty = true; } } }
    } else if (d.k === 'face' && (d.of || []).length || d.k === 'ware' && d.it === 'face' && (d.of || []).length) {
      const m = this.m = new AndroidModel({ android: 1, head: d.of[0], body: null, outfit: {}, seed: this.seed, dirt: 0.12, sex: 'f' }), h = m.head; this.g.add(m.group); this.mat = m.mat; m.power = 1; this.face_ = 1; this.h = h.h * m.s; m.group.position.set(0, 0, 0.0); this.cutAt = { p: [0, 0, -(h.d || h.w) * m.s * 0.06], n: [0, 0, 1] };
      const w = h.w * 2 * m.s / U, e = kitGeo('back:' + Math.round(w * 2) + ':' + Math.round(this.h / U), (K) => WARE.backing(K, seeded(5), w, this.h / U)); this.cm = this._own(androidMaterial()); this._mesh(e, this.cm); if (d.k === 'ware') { const s = this._mesh(thing('strap'), this.cm); s.scale.set((h.w + 0.1) * m.s * 1.02, h.h * m.s, ((h.d || h.w) + 0.2) * m.s * 0.5); s.position.z = 0.02; }
    } else if ((d.k === 'shell' || d.k === 'ware' && d.it === 'carapace') && (d.of || []).some((q) => /\.t\./.test(q))) {
      const e = partGeo(String(d.of.find((q) => /\.t\./.test(q))).split('+')[0]); this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 0; this.pg = new THREE.Group(); this.g.add(this.pg); if (e) { this._mesh(e, this.mat, this.pg); this.size = e.size; this.mid = e.mid; this.shell = 1; this.h = 0.16; this.tall = e.size[1]; this.cutAt = { p: [0, 0, 0.0], n: [0, 0, 1] }; this.cm = this._own(androidMaterial()); const b = this._mesh(kitGeo('hull:' + Math.round(e.size[0] / U) + ':' + Math.round(e.size[1] / U), (K) => { const w = e.size[0] / U, h = e.size[1] / U; K.lathe([[h * 0.9, w * 0.24, 0.9], [h * 0.62, w * 0.4, 1.4], [h * 0.3, w * 0.34, 1.2], [h * 0.06, w * 0.28, 0.8]], M.iron2, { cap: true, sides: 10 }); if (d.k === 'ware') WARE.harness(K, seeded(4), w, h, 3); }), this.cm, this.pg); b.position.y = -(e.mid ? e.mid.y || 0 : 0) * 0; }
    } else if (d.k === 'plate' && (d.of || []).length || d.k === 'ware' && d.it === 'relief' && (d.of || []).length) {
      const L = d.of, hd = L.find((q) => /\.h\./.test(String(q).split('+')[0])), bd = L.find((q) => /\.t\./.test(String(q).split('+')[0])); this.mat = null;
      if (bd) { const m = this.m = new AndroidModel({ android: 1, head: hd || bareHead(bd), body: bd, outfit: {}, seed: this.seed, dirt: 0.3, sex: 'f' }); this.g.add(m.group); this.mat = m.mat; m.power = 0; if (!hd) m.behead(); this.bigp = 1; this.tall = m.dims.H; this.h = 0.1; m.update(0.05, { ad: { f: 'whole', l: 'walk', c: 0, dk: 1 }, yaw: 0, speed: 0, mv: [0, 0], anim: 'idle' }, {}); const A = this.pa = new Act(m, this.r); A.first = true; for (let i = 0; i < 24; i++) A.step(0.05, 'held', { on: true, fear: 0.5, near: 1, yaw: 0, pos: [0, 0, 0], ctl: (P) => pinned(P, d.pin) }); }
      if (!this.mat) this.mat = this._own(androidMaterial()); this.cm = this._own(androidMaterial()); const e = kitGeo('sheet', (K) => WARE.sheet(K, seeded(3), 17, 31)); this.sh = this._mesh(e, this.cm); this.sh.visible = d.k === 'ware' || !!d.fired; if (!bd) { this.h = 0.08; }
    } else if (d.k === 'vox' || d.k === 'cord' || d.k === 'ware' || d.k === 'crate') {
      const k = d.k === 'ware' ? { organ: 'organ', quorum: 'quorum', rail: 'rail', sinew: 'sinew', gait: 'gait' }[d.it] || 'vox' : d.k; this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 1; const s = { organ: 0.8, gait: 0.72, quorum: 0.9 }[k] || 1, said = { face: 'FACES', carapace: 'SHELLS', organ: 'ORGAN', quorum: 'QUORUM', rail: 'RAIL', sinew: 'SINEW', gait: 'ENGINE', relief: 'RELIEF' }[d.it] || 'WORKS'; const q = this._mesh(kitGeo('w:' + k + ':' + (k === 'crate' ? said : this.seed % 3), (K) => WARE[k](K, seeded(this.seed % 3 + 2), { t: said })), this.mat); q.scale.setScalar(s); this.h = { organ: 0.9, quorum: 1.1, gait: 0.7, rail: 0.7, sinew: 0.5, crate: 0.58, vox: 0.3, cord: 0.36 }[k] || 0.4; this.wv = k;
    } else { const seed = this.seed % 5, k = d.k; this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 1; if (k === 'goods' || k === 'rags') { this._mesh(thing('tote'), this.mat); this._things(d); } else this._mesh(thing(k === 'metal' ? 'metal' : k === 'ingot' ? 'ingot' : 'shred', k === 'ingot' ? 0 : seed), this.mat); this.h = k === 'ingot' ? 0.2 : 0.4; }
  }
  // what it is strapped down with, made to the measure of its head and on it: 1 under the jaw and over the brow   2 the eyes as well   3 the mouth
  wear(n) { if (n === this.worn || !this.m) return; this.worn = n; if (this.st) { if (this.st.parent) this.st.parent.remove(this.st); this.st = null; } const k = [null, 'strap', 'strapb', 'strapj'][n]; if (!k) return; const h = this.m.head; this.st = this._mesh(thing(k), this.cm, this.m.j.head); this.st.scale.set((h.w + 0.1) / U, h.h / U, ((h.d || h.w) + 0.2) / U); this._lit(); }
  // the ring in the nape, that the hook goes through
  _ring() { const m = this.m, e = kitGeo('nape', (K) => { K.ring(0, 0, 0, 1.5, 0.42, M.steel, { r: [Math.PI / 2, 0, 0], seg: 5 }); K.box(0, -1.9, -0.3, 1.6, 1.5, 0.9, M.iron, { ch: 0.2 }); }); this.rm = this.rm || this._own(androidMaterial()); const q = this._mesh(e, this.rm, m.j.chest); q.scale.setScalar(1 / m.s); q.position.set(0, m.j.neck.position.y + 0.35, 1.5); }
  _own(m) { this.matOwn = true; (this.mats = this.mats || []).push(m); return m; }
  // what is in the tray: folded cloth, a purse, a frame with somebody in it
  _things(d) { const e = kitGeo('in:' + (this.seed % 9), (K) => { const r = seeded(this.seed % 9 + 2), H = ['#7083cc', '#8a3a34', '#c9b48a', '#3f5a48', '#d8d0c0', '#5a4a6a']; for (let i = 0; i < 4; i++) K.box((r() - 0.5) * 8, 1.9 + i * 0.7, (r() - 0.5) * 4, 4 + r() * 3, 1, 3 + r() * 2, fin(H[Math.floor(r() * H.length)], { k: KIND.cloth, gloss: 0.06 }), { ch: 0.3, r: [0, r() * 2, 0.1] }); K.box(3, 4.8, 1, 2.6, 3.4, 0.4, M.brass, { ch: 0.1, r: [-0.4, 0.5, 0] }); K.box(3.05, 4.85, 0.8, 1.9, 2.6, 0.3, fin('#d8c8a8'), { ch: 0, r: [-0.4, 0.5, 0] }); K.ball(-3, 4.6, -1, 0.9, M.brass); }); this._mesh(e, this.mat); void d; }
  _flags(d) {
    if (this.cr) this.wear(d.strap || 0); if (d.k === 'ingot') this.mat.userData.uHeat.value.set(1e4, 1, d.lid ? 0.95 : 0, 0); if (d.k === 'plate' || d.k === 'ware' && d.it === 'relief') this.glaze(d.k === 'ware' || d.fired ? 1 : 0); if (this.m && this.m.power !== undefined && !this.m._drawn) this.m.power = d.on ? 1 : 0;
  }
  // black, and shining: the enamel is on it (0..1)
  glaze(k) { if (this.mat) this.mat.userData.uGlaze.value.set(0.012, 0.011, 0.015, k * 0.97); if (this.sh) this.sh.visible = k > 0.02 || this.d.k === 'ware'; }
  // flat: how thick it is now (1: as it was), between two rolls that stand at p across the way (dx, dz) it goes: before them, after them
  rolled(p, dx, dz, y, a, b, w = 0.42) { const u = this.fx; u.uRoll.value.set(dx, dz, p.x * dx + p.z * dz, -p.x * dz + p.z * dx); u.uRolled.value.set(y, a, Math.max(0.0002, b), w); }
  // whatever of it there is only the front of: where the back would be there is nothing, wherever it is and however it is turned
  _slice() { const c = this.cutAt; if (!c) return; const g = this.pg || this.g; g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements, n = c.n, x = e[0] * n[0] + e[4] * n[1] + e[8] * n[2], y = e[1] * n[0] + e[5] * n[1] + e[9] * n[2], z = e[2] * n[0] + e[6] * n[1] + e[10] * n[2], l = Math.hypot(x, y, z) || 1; Vb.set(...c.p).applyMatrix4(g.matrixWorld); this.fx.uCut.value.set(x / l, y / l, z / l, (Vb.x * x + Vb.y * y + Vb.z * z) / l); this.fx.uEdge.value.set(0.42, 0.1, 0.07, 0.008); }
  setLight(l, t) { this.light[0] = l; this.light[1] = t; this._lit(); }
  _lit() { const [l, t] = this.light; if (this.m) this.m.setLight(l, t); for (const m of [this.mat, this.cm, this.rm]) if (m) { m.userData.uLight.value = l; m.userData.uTorch.value = t; } }
  // the uniforms of whatever it is drawn with
  get fx() { return this.mat.userData; }
  clearFx() { if (!this.mat) return; const u = this.fx; u.uRolled.value.set(0, 1, 0, 0.4); u.uCrush.value.set(0, 0, 0, 0); u.uCut.value.set(0, 0, 0, 0); u.uScan.value.set(0, 0, 0, 0); if (this.d.k !== 'ingot') u.uHeat.value.set(0, 0, 0, 0); u.uFlash.value = 0; }
  jolt(k) { this.kick = Math.min(1.6, this.kick + k); if (this.act) this.act.kick(Math.min(1.6, k)); if (this.nod) this.nod.j = Math.min(1.5, this.nod.j + k * 1.4); if (this.limb) this.limb.ev += (this.r() - 0.5) * k * 16; }
  startle(p, k) { if (this.act) this.act.startle(p, k); else if (this.nod && this.d.on) this.nod.j = Math.min(1.2, this.nod.j + k * 0.7); }

  // ---- how it holds itself.  st: {on, expr: [name, how much], look: [x, y, z] | null, talk, fear 0..1, yaw (of what it hangs from), far, cam, camd, next, prev, near, still, ctl}
  pose(mode, dt, st = {}) {
    this.t += dt; this.mode = mode; this.kick *= Math.exp(-dt * 1.8); if (this.limb) { this.limb.step(dt, st.hold); return; }
    if (this.pg) { if (this.empty) { const r = mode === 'raw' || mode === 'hang'; this.pg.rotation.z = r ? 0 : 1.3; this.pg.position.set(r ? 0 : 0.12, r ? 0 : 0.14, 0); } return; }
    const m = this.m; if (!m) return; if (this.d.lie && mode === 'lie' && !st.ctl) st = Object.assign(st, { ctl: (P) => pinned(P, this.d.pin) });
    if (this.bigp) { // (rolled out; if it has been fired, its eyes are open, and go after whoever is near)
      this.drawn = 1; if (!(this.d.k === 'ware' || st.awake) || st.camd > 12 || (this.acc += dt) < 0.07) return; const h = this.acc; this.acc = 0; m.power = 1; const q = this.q || (this.q = { ad: { f: 'whole', l: 'walk', c: 1, dk: 0 } }), wp = this.wp || (this.wp = new THREE.Vector3()); this.g.getWorldPosition(wp); q.expr = st.expr || ['worried', 0.7]; q.speech = this.t % 9 < 1.4 ? 1 : 0; q.look = null; q.speed = 0; q.mv = [0, 0]; q.uncon = false; q.anim = 'idle'; Ea.setFromQuaternion(this.g.quaternion); q.yaw = Ea.y; m.update(h, q, { worldPos: wp, still: true }); this.pa.step(h, 'held', { on: true, fear: 0.4, near: 0, yaw: 0, pos: [0, 0, 0], ctl: (P) => pinned(P, this.d.pin) }); return;
    }
    if (this.face_) { // (nobody behind it; it goes on: it looks round, it says something, it starts at a noise)
      this.acc += dt; if (this.acc < (st.far ? 0.12 : 0.03)) return; const h = this.acc; this.acc = 0; const Z = this.fz || (this.fz = { t: 0, e: ['worried', 0.7], s: 0 }); if ((Z.t -= h) <= 0) { const L = [['content', 0.8], ['worried', 0.9], ['gasp', 0.7], ['crying', 0.8], ['neutral', 0], ['scared', 0.9], ['happy', 0.7], ['sad', 0.9], ['surprised', 0.8]]; Z.e = L[Math.floor(this.r() * L.length)]; Z.t = 0.7 + this.r() * 2.6; Z.s = this.r() < 0.45 ? 1 : 0; }
      const q = this.q || (this.q = { ad: { f: 'head', m: 'android_rack', c: 1 } }), wp = this.wp || (this.wp = new THREE.Vector3()); this.g.getWorldPosition(wp); q.expr = st.expr || Z.e; q.speech = st.talk || Z.s; q.look = st.look || (st.cam && st.camd < 7 ? st.cam : null); Ea.setFromQuaternion(this.g.quaternion); q.yaw = Ea.y; q.speed = 0; q.mv = [0, 0]; q.uncon = false; q.anim = 'idle'; m.update(h, q, { worldPos: wp, far: st.far, still: true }); m.j.head.rotation.set(0, 0, 0); m.j.neck.rotation.set(0, 0, 0); this.drawn = 1; return;
    }
    if (st.far && this.drawn) { this.acc += dt; if (this.acc < 0.09) return; dt = this.acc; this.acc = 0; }
    const on = st.on ?? this.d.on, q = this.q || (this.q = { ad: {} }), wp = this.wp || (this.wp = new THREE.Vector3()), A = this.act; this.g.getWorldPosition(wp); const hard = st.expr && /scream|agony|pain|seized/.test(st.expr[0]) && st.expr[1] > 0.4, face = !hard && A && A.face && on ? A.face : null; q.expr = face || st.expr || (on ? ['scared', 0.6] : ['neutral', 0]); q.speech = st.talk || A && on && A.talk > 0.5 ? 1 : 0; q.look = A && A.look || st.look || null; q.yaw = st.yaw || 0; q.speed = 0; q.mv = [0, 0]; q.uncon = false; q.anim = 'idle';
    if (!this.big) {
      q.ad = { f: 'head', m: 'android_rack', c: on ? 1 : 0, dk: on ? 0 : 1, g: st.glitch || 0 }; const N = this.d.k === 'unit' && this.nod, worn = this.st && this.st.visible ? this.worn : 0; Ea.setFromQuaternion(this.g.quaternion); q.yaw = Ea.y; if (N && on) { if (N.face && !hard) q.expr = N.face; if (N.talk > 0.5) q.speech = 1; if (N.eyes && !q.look) q.look = N.eyes; } if (worn === 2) q.look = null; if (worn === 3) q.speech = 0;
      m.update(dt, q, { worldPos: wp, far: st.far, still: true }); if (N) { const o = this.no || (this.no = [0, 0, 0]); N.step(dt, on, st.fear ?? 0.5, worn, o, st, wp, Ea.y); const h = m.j.head.rotation; h.x -= o[0]; h.y += o[1]; h.z += o[2]; } this.drawn = 1; return;
    }
    if (A.chassis && !this.bare) { const D = A.drive(dt, on && mode !== 'stand', st.near || 0), e = A.bcls === 'errand' ? m.s : 1; const w = D.tool > 0.1 && Math.abs(D.v) < 0.2 ? 0.2 * (D.v < 0 ? -1 : 1) : D.v; q.speed = Math.abs(w) * e; q.mv = [w * e, 0]; q.anim = D.tool > 0.1 && A.sweeps ? 'sweep' : D.act; }
    if (!this.bare || !this.drawn) { q.ad = { f: 'whole', l: 'walk', c: on ? 1 : 0, dk: on ? 0 : 1, g: st.glitch || 0 }; if (mode === 'stand' && st.anim) q.anim = st.anim; m.update(dt, q, { worldPos: wp, far: st.far }); } this.drawn = 1;
    if (mode === 'stand') { A.stand(dt); return; }
    const S = this.sw; RIN.copy(wp); st.pos = [wp.x, wp.y + (mode === 'lie' || mode === 'heap' ? 0.2 : this.neck), wp.z]; st.pitch = S[0]; st.roll = S[1]; st.ax = AXZ[0]; st.az = AXZ[1]; st.on = on; st.fear = st.fear ?? 0.5; st.yaw = st.yaw || 0; if (mode === 'fall' || mode === 'heap') st.near = 1; A.step(dt, mode, st);
  }
  // it swings from its neck as what carries it goes: pushes, in metres a second a second, ahead and to the side.  What it does itself moves it as well: its middle wants to be under the hook
  swing(dt, ax, az) {
    const h = Math.min(dt, 0.04), S = this.sw, A = this.act, M_ = this.md || (this.md = [0, 0]), F = A ? A.build.force : 0.6; let rx = 0, rz = 0; if (A) { A.middle(M_); rx = -Math.atan2(M_[0], 0.82) * 0.9; rz = Math.atan2(M_[1], 0.82) * 0.8; } AXZ[0] = ax; AXZ[1] = az; const w = 11.6, c = 0.85;
    this.vx += (-w * (S[0] - rx) - c * this.vx - ax * 0.62 + this.kick * 3 * Math.sin(this.t * 9) * F) * h; this.vz += (-w * (S[1] - rz) - c * this.vz - az * 0.62 + this.kick * 2 * Math.sin(this.t * 7.3 + 1) * F) * h; S[0] = clamp(S[0] + this.vx * h, -0.75, 0.75); S[1] = clamp(S[1] + this.vz * h, -0.55, 0.55); return S;
  }

  // ---- where it is.  p: the ring it hangs from
  hangAt(p, yaw, dt, ax, az, o = {}) { const S = this.swing(dt, ax, az), want = o.swing ?? 1, A = this.act, k = this.swk = this.swk === undefined ? want : this.swk + clamp(want - this.swk, -dt * 1.6, dt * 1.6); Ea.set((o.rx || 0) + S[0] * k, yaw + (A ? A.tw : 0), (o.rz || 0) + S[1] * k); Qa.setFromEuler(Ea); if (this.m && this.big) nape(this.m, Va).applyQuaternion(Qa).negate(); else Va.set(0, this.torso ? -this.neck : 0, 0).applyQuaternion(Qa); Va.add(p); if (A) Va.y += A.up * k; this.to(Va, Qa, dt); }
  // p: what is under the middle of it;  yaw: the way it goes;  o.pitch: of what it lies on.  Most of them on their backs, some feet first
  layOn(p, yaw, dt, o = {}) { const q = this.lieAt(p, yaw, o); this.to(q.p, q.q, dt, o.v || 0, this.limb ? o.v || 0 : 0); }
  // (the same, only said: {p, q}, for whoever is about to put it down there)
  lieAt(p, yaw, o = {}) {
    const lie = this.lay_ || (this.lay_ = { flip: this.r() < 0.42, turn: (this.r() - 0.5) * 0.5, face: this.r() < 0.8 }), pit = o.pitch || 0; Ea.set(pit, yaw, 0); Qb.setFromEuler(Ea);
    if (this.limb) { const L = this.limb; L.flat(o.turn !== undefined ? o.turn : lie.turn, Qa, lie.flip); Qa.premultiply(Qb); Va.set(0, -L.len * 0.5, 0).applyQuaternion(Qa).negate(); Vb.set(0, L.w * 0.5 + 0.012, 0).applyQuaternion(Qb); Va.add(p).add(Vb); return { p: Va, q: Qa }; }
    if (this.shell) { Qa.setFromAxisAngle(XV, Math.PI / 2); if (lie.flip) Qa.premultiply(new THREE.Quaternion().setFromAxisAngle(UPV, Math.PI)); Qa.premultiply(Qb); Va.set(0, -this.tall * 0.5, 0).applyQuaternion(Qa); Vb.set(0, 0.05, 0).applyQuaternion(Qb); Va.add(p).add(Vb); return { p: Va, q: Qa }; }
    if (this.face_) { Qa.setFromAxisAngle(XV, 1.15); if (lie.flip) Qa.premultiply(new THREE.Quaternion().setFromAxisAngle(UPV, Math.PI)); Qa.premultiply(Qb); Va.set(0, -this.h * 0.5, 0).applyQuaternion(Qa); Vb.set(0, this.h * 0.24 + 0.03, 0).applyQuaternion(Qb); Va.add(p).add(Vb); return { p: Va, q: Qa }; }
    if (this.d.k === 'plate' || this.sh) { Qa.setFromAxisAngle(XV, Math.PI / 2); Qa.premultiply(Qb); Va.set(0, -(this.tall || 1.9) * 0.5, 0).applyQuaternion(Qa); Vb.set(0, 0.06, 0).applyQuaternion(Qb); Va.add(p).add(Vb); return { p: Va, q: Qa }; }
    if (this.torso && this.pg) { Qa.setFromAxisAngle(XV, Math.PI / 2); if (lie.flip) Qa.premultiply(new THREE.Quaternion().setFromAxisAngle(UPV, Math.PI)); Qa.premultiply(Qb); Va.set(0, -this.neck * 0.5, 0).applyQuaternion(Qa); Vb.set(0, this.h * 0.62, 0).applyQuaternion(Qb); Va.add(p).add(Vb); return { p: Va, q: Qa }; }
    if (this.d.lie && this.m && (this.big || this.bigp)) { // (laid out by a machine, that had its own idea of how: face up, and feet first)
      const H = this.neck || this.tall * 0.86; Va.set(0, 0, -1).applyQuaternion(Qb); Vb.set(0, 1, 0).applyQuaternion(Qb); const Y = Va.clone().negate(), Z = Vb.clone().negate(), X = new THREE.Vector3().crossVectors(Y, Z); Ma.makeBasis(X, Y, Z); Qa.setFromRotationMatrix(Ma); Va.copy(Y).multiplyScalar(-H * 0.54).add(p).addScaledVector(Vb, (this.m.B.chestD * 0.5 + 0.3) * this.m.s * (this.bigp ? 0.1 : 1)); return { p: Va, q: Qa };
    }
    if (this.big && this.m) { const A = this.act, H = this.neck, roll = A ? A.roll : 0, up = lie.face || o.back ? 1 : -1; Qa.setFromAxisAngle(XV, up * Math.PI / 2); if (lie.flip !== (up > 0)) Qa.premultiply(new THREE.Quaternion().setFromAxisAngle(UPV, Math.PI)); Qa.multiply(new THREE.Quaternion().setFromAxisAngle(UPV, roll)); Qa.premultiply(Qb); Va.set(0, -H * 0.56, 0).applyQuaternion(Qa); Vb.set(0, (this.m.B.chestD * 0.5 + 0.35) * this.m.s * (1 + 0.35 * Math.abs(Math.sin(roll))), 0).applyQuaternion(Qb); Va.add(p).add(Vb); return { p: Va, q: Qa }; }
    Va.copy(p); return { p: Va, q: Qb };
  }
  // here it is wanted, turned so.  If that is not where it was a moment ago it goes there: quickly, and as if it had weight
  // (v, w: how fast what it is on goes, and turns it, if that is known: a capsule in a tube is not somebody jumping about)
  to(p, q, dt, v = 0, w = 0) {
    const o = this.o, g = this.g, gap = this.now - o.at; if (v > o.v) o.v = v; if (w > o.w) o.w = w; if (gap > 0.34 || o.at < 0 || !g.visible) { o.k = 0; o.v = o.w = 0; } else {
      const d = p.distanceTo(o.p), a = 2 * Math.acos(Math.min(1, Math.abs(q.dot(o.q)))), h = Math.max(dt, 1e-3); if (d > 0.075 + 2.6 * o.v * h && d < 5 || a > 0.24 + 3 * o.w * h) { o.dp.copy(g.position).sub(p); o.dq.copy(g.quaternion).multiply(Qb.copy(q).invert()); if (o.dq.w < 0) o.dq.set(-o.dq.x, -o.dq.y, -o.dq.z, -o.dq.w); o.t = 0; o.T = clamp(0.24 + 0.2 * o.dp.length() + 0.12 * a, 0.26, 0.9); o.k = 1; o.v = Math.min(8, d / h); o.w = Math.min(14, a / h); this.jumps++; this.last = d; this.lastA = a; } else { const e = Math.min(1, h * 14); o.v += (d / h - o.v) * e; o.w += (a / h - o.w) * e; } }
    o.p.copy(p); o.q.copy(q); o.at = this.now; if (o.k) { o.t += dt; const k = 1 - smooth(o.t / o.T); if (k <= 0) { o.k = 0; g.position.copy(p); g.quaternion.copy(q); } else { g.position.copy(p).addScaledVector(o.dp, k); g.quaternion.identity().slerp(o.dq, k).multiply(q); } } else { g.position.copy(p); g.quaternion.copy(q); } if (this.cutAt) this._slice(); if (this.sh) this._flat();
  }
  // a sheet: as thick as it was left, whichever way it is turned (its own model goes flat along the way it faces)
  _flat() { if (this.m && !this.rol) { this.m.group.scale.set(1.16, 1.02, 0.1); this.m.group.position.z = -0.02; } }
  free() { this._clear(); for (const m of this.mats || []) m.dispose(); this.mats = null; if (this.g.parent) this.g.parent.remove(this.g); }
}
export function drop() { for (const [k, v] of geos) if (v.refs <= 0) { geos.delete(k); if (v.geo) v.geo.dispose(); } }
AndroidModel.pressing = pressing;            // (model.js: whoever came out of the compactor, anywhere else)
export { LOOK_PX };

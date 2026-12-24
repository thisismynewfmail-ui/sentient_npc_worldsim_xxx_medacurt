// What goes through a plant, as something to look at (sentient/androids/plant/cargo.py show).  Nobody is changed into a thing here: whoever is on
// the hook is their own model, face and all; what the compactor makes of them is their own parts pressed into a box, and the face on the front of
// it is still theirs, and still moves.
//
//   Cargo(d)   one piece: .set(d) it looks different now; .pose(mode, dt, st) how it holds itself; .free()
//      modes   hang     by the ring in the neck: limp, or kicking, or reaching up for the hook - each in its own time
//              stand    on its feet, held     lie    on a belt, on a table     sit    a head in its cradle     box    a thing
//   pressed(looks, [w, h, d], seed, head)   parts pressed into a box: one geometry
import * as THREE from 'three';
import { AndroidModel, loose } from '../model.js';
import { bake } from '../machines.js';
import { androidMaterial } from '../mat.js';
import { LOOK_PX, shadeHex } from '../kit.js';
import { parseLook } from '../designs.js';
import { U, M, G, Kit, KIND, PAT, fin, withPat, clamp, lerp, smooth, seeded, TAU, hash1 } from './rig.js';

const geos = new Map(), KEEP = 90;
function kept(key, make) { let e = geos.get(key); if (e) { geos.delete(key); geos.set(key, e); return e; } e = make(); if (!e) return null; e.refs = 0; geos.set(key, e); if (geos.size > KEEP) for (const [k, v] of geos) { if (geos.size <= KEEP) break; if (v.refs > 0 || v === e) continue; geos.delete(k); if (v.geo) v.geo.dispose(); } return e; }
// a part as one geometry, in metres, its joint at the origin
export function partGeo(look) { return kept('p:' + look, () => { const l = loose(look); if (!l) return null; const g = bake([l.group]), o = { geo: g, size: l.size, mid: l.mid }; l.dispose(); return g ? o : null; }); }
export function kitGeo(key, fn, k = U) { return kept('k:' + key, () => { const K = new Kit({ wear: 0.5, seed: hash1(key) % 90 }); fn(K); const g = K.build(); if (!g) return null; g.scale(k, k, k); g.computeBoundingSphere(); return { geo: g }; }); }

// ------------------------------------------------------------------------------------------------- pressed
const V = new THREE.Vector3(), N = new THREE.Vector3();
export function pressed(looks, dim, seed = 1, head = null) {
  const r = seeded(seed * 7 + 3), [w, h, d] = dim, hw = w / 2, hd = d / 2, L = [], own = [], flat = h < 0.3, s = 1 / U, all = looks.flatMap((q) => String(q).split('+')), front = head || all.some((q) => /\.h\./.test(q));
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
  const kg = K.build(); kg.scale(U, U, U); const km = new THREE.Mesh(kg, null); km.updateMatrixWorld(true); L.push(km); own.push(kg);
  // each piece of them, by itself: folded, and pushed out through one of the sides - what stands out past it is pressed flat on it below
  const BX = new THREE.Box3(), put = (l, rot, at, k) => { const g = new THREE.Group(), q = new THREE.Group(); q.add(l.group); g.add(q); q.rotation.set(...rot, 'YXZ'); q.scale.set(...(Array.isArray(k) ? k : [k, k, k])); g.updateMatrixWorld(true); BX.setFromObject(g); BX.getCenter(V); g.position.set(at[0] - V.x, at[1] - V.y, at[2] - V.z); L.push(g); };
  const limbs = all.filter((q) => /\.(la|ra|ll|rl)\./.test(q)), sides = [0, 1, 2, 3, 4, 0, 1, 3]; let heads = 0, n = 0; for (let i = sides.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [sides[i], sides[k]] = [sides[k], sides[i]]; }
  for (const look of all) {
    if (/\.h\./.test(look)) { if (heads++ === 0 && !head) { const l = loose(look); if (l) { own.push(l); put(l, [(r() - 0.5) * 0.3, (r() - 0.5) * 0.4, (r() - 0.5) * 0.6], [(r() - 0.5) * w * 0.12, h * 0.56, -hd * 0.8], flat ? 1 : 1.25); } } continue; }
    if (/\.t\./.test(look)) { const l = loose(look); if (l) { own.push(l); put(l, flat ? [-Math.PI / 2, r() * TAU, 0] : [(r() - 0.5) * 0.9, r() * TAU, (r() - 0.5) * 1.2], [(r() - 0.5) * w * 0.2, h * 0.46, d * 0.14], flat ? 1 : [1.25, 1.1, 1.3]); } continue; }
    if (!limbs.includes(look)) continue; const l = loose(look, null, { bend: flat ? 0.6 + r() : 2.0 + r() * 0.7 }); if (!l) continue; own.push(l); const f = flat ? 2 : sides[n % sides.length], turn = r() * TAU, off = () => (r() - 0.5) * 0.24; n++;
    if (f === 0 || f === 1) { const e = f ? 1 : -1; put(l, [turn, 0, 0], [e * hw * 0.93, h * (0.5 + off()), d * off()], [0.9, 1.12, 1.12]); } else if (f === 2) put(l, [turn, 0, Math.PI / 2], [w * off() * (flat ? 2.4 : 1), h * (flat ? 0.5 : 0.95), d * off() * (flat ? 2 : 1)], [0.9, 1.12, 1.12]); else if (f === 3) put(l, [turn, Math.PI / 2, 0], [w * off(), h * (0.5 + off()), hd * 0.93], [0.9, 1.12, 1.12]); else put(l, [turn, Math.PI / 2, 0], [w * off(), h * 0.14, -hd * 0.93], [0.8, 1.0, 1.0]);
  }
  // their face: on the front of it, spread by what pressed it there
  if (head) { const g = head.group, hh = head.head.h * head.s, kw = head.head.w * 2 * head.s, k = clamp(Math.min(h * 0.74 / hh, w * 0.7 / kw), 0.7, 1.65), kz = Math.min(k, 0.8); g.position.set((r() - 0.5) * w * 0.08, clamp(h * 0.55 - hh * k * 0.5, 0, Math.max(0, h - hh * k)), -hd + head.head.w * head.s * kz * 0.66); g.rotation.set((r() - 0.5) * 0.05, (r() - 0.5) * 0.05, (r() - 0.5) * 0.42); g.scale.set(k, k, kz); L.push(g); }
  const geo = bake(L); for (const o of own) (o.dispose || (() => 0)).call(o); if (head) { head.group.position.set(0, 0, 0); head.group.rotation.set(0, 0, 0); head.group.scale.setScalar(1); }
  // (whatever is outside the box is pressed onto its side, a finger deep - and what stood out furthest is still on top; the box itself is a little rumpled)
  const P = geo.attributes.position, Q = geo.attributes.normal, q = flat ? 0.02 : 0.034, sq = (v, lo, hi) => (v < lo + q ? lo + q * Math.exp((v - lo - q) / 0.11) : v > hi - q ? hi - q * Math.exp((hi - q - v) / 0.11) : v);
  for (let i = 0; i < P.count; i++) {
    V.fromBufferAttribute(P, i); N.fromBufferAttribute(Q, i); const e = (Math.sin(V.x * 9.7 + V.y * 13.3 + seed) + Math.sin(V.z * 11.1 - V.y * 7.3)) * 0.004, x = sq(V.x, -hw - e, hw + e), y = sq(V.y, 0, h - Math.abs(e)), z = sq(V.z, -hd - e, hd + e); let hit = false; if (Math.abs(x - V.x) > 1e-4) { N.x += Math.sign(V.x) * 1.4; hit = true; } if (Math.abs(y - V.y) > 1e-4) { N.y += (V.y > h / 2 ? 1 : -1) * 1.4; hit = true; } if (Math.abs(z - V.z) > 1e-4) { N.z += Math.sign(V.z) * 1.4; hit = true; }
    if (hit) { N.normalize(); P.setXYZ(i, x, y, z); Q.setXYZ(i, N.x, N.y, N.z); }
  }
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
const THINGS = {
  shred(K, r) { const f = [M.old, M.rust, M.dull, M.cream, M.iron, M.sinew, M.yellow, M.brass]; heap(K, r, 46, 8, 5, (q) => ({ s: [0.8 + q() * 3.4, 0.4 + q() * 0.6, 0.6 + q() * 1.6], f: f[Math.floor(q() * f.length)] })); for (let i = 0; i < 6; i++) K.wires((r() - 0.5) * 9, 4, (r() - 0.5) * 9, 1, 3, {}); },
  metal(K, r) { const f = [M.brass, M.copper, M.steel, M.iron, M.dull]; heap(K, r, 24, 5, 3.4, (q) => ({ s: [0.8 + q() * 1.8, 0.6 + q(), 0.8 + q() * 1.4], f: f[Math.floor(q() * f.length)] })); for (let i = 0; i < 3; i++) { K.push((r() - 0.5) * 7, 2 + r() * 2.4, (r() - 0.5) * 7, r() * 3, r() * 3, 0); G.gear(K, 1.7 + r() * 1.3, 10, 0.8, i % 2 ? M.brass : M.dull, { holes: false }); K.pop(); } K.wires(0, 4, 0, 4, 4, { spread: 2.6 }); },
  tote(K) { K.box(0, 1, 0, 13, 0.8, 9, M.old, { ch: 0.1 }); for (const s of [-1, 1]) { K.box(0, 3, s * 4.4, 13, 4.4, 0.6, M.old, { ch: 0.1 }); K.box(s * 6.3, 3, 0, 0.6, 4.4, 8.6, M.old, { ch: 0.1 }); K.box(s * 6.7, 4.4, 0, 0.4, 0.9, 3, M.iron); } },
  // a cradle for a head: a tin dish, a post either side, a roller under it
  cradle(K) { K.box(0, 0.5, 0, 9, 1, 9, M.iron, { ch: 0.2 }); K.lathe([[2.4, 3.6], [1.0, 4.2]], M.dull, { cap: true }); K.lathe([[2.5, 2.7], [2.3, 0.2]], M.black); for (const s of [-1, 1]) { K.box(s * 4.3, 3.4, 0.8, 0.7, 5.4, 1.4, M.rust2, { ch: 0.12 }); K.ball(s * 4.3, 6.2, 0.8, 0.7, M.brass); } K.box(0, 3.2, 4.2, 6, 4.6, 0.6, M.rust2, { ch: 0.1 }); K.box(0, 1.6, -4.55, 4, 1.2, 0.2, M.haz, { ch: 0.02 }); },
  strap(K) { const f = fin('#4a2a1a', { k: KIND.cloth, gloss: 0.2, pat: [PAT.leather, 0, 0, 0] }), P = (y, r1, r2) => { const L = []; for (let i = 0; i <= 10; i++) { const a = -1.9 + i / 10 * 3.8; L.push([Math.sin(a) * r1, y, 0.8 - Math.cos(a) * r2]); } return L; }; K.tube(P(2.2, 4.3, 4.2), 0.42, f, { seg: 4, flat: [0.34, 1.4], up: [0, 1, 0] }); K.box(0, 2.2, -3.6, 1.1, 1.3, 0.4, M.brass, { ch: 0.06 }); },
  ingot(K) { K.box(0, 1.5, 0, 10, 3, 4.6, metalIngot, { ch: 0.4, t: [0.86, 0.74] }); K.text('RW', 0, 1.5, -2.36, 0.4, M.iron, {}); },
  capsule(K) { K.lathe([[7, 1.2], [6.2, 2.4], [-6.2, 2.4], [-7, 1.2]], M.dull, { cap: true }); for (const y of [-5, 0, 5]) K.lathe([[y + 0.6, 2.7], [y - 0.6, 2.7]], M.brass); },
  clip(K) { K.box(0, 0.6, 0, 3.4, 1.2, 4.6, M.iron, { ch: 0.2 }); for (const s of [-1, 1]) K.box(s * 1.7, -0.8, 0, 0.5, 2.6, 3.2, M.dull, { ch: 0.1, r: [0, 0, s * 0.16] }); },
};
const metalIngot = fin('#8b8f92', { k: KIND.chrome, gloss: 0.3 });
const thing = (k, seed = 0) => kitGeo(k + ':' + seed, (K) => THINGS[k](K, seeded(seed * 13 + 5)));

// ------------------------------------------------------------------------------------------------- one piece of it
export class Cargo {
  constructor(d) { this.g = new THREE.Group(); this.id = d.id; this.seed = hash1(d.aid || d.id); this.r = seeded(this.seed + 5); this.light = [1, 0]; this.t = this.r() * 20; this.mat = null; this.act = { k: 'limp', t: 0, next: 1 + this.r() * 4, w: 0 }; this.vx = this.vz = 0; this.kick = 0; this.d = null; this.key = ''; this.set(d); }
  _want(d) { return d.k === 'unit' || d.k === 'cube' ? [d.k, d.head, d.body, d.k === 'unit' ? JSON.stringify(d.outfit || {}) : d.sz, d.blind || 0].join('|') : [d.k, (d.of || []).join('~'), d.gut || 0, Array.isArray(d.it) ? d.it.length : d.it].join('|'); }
  set(d) { this.d = d; const k = this._want(d); if (k === this.key) { this._flags(d); return false; } this.key = k; this._clear(); this._build(d); this._flags(d); this._lit(); return true; }
  _clear() { if (this.m) { this.m.dispose(); this.m = null; } if (this.mat && this.matOwn) this.mat.dispose(); this.mat = null; this.matOwn = false; for (const e of this.used || []) e.refs--; this.used = []; if (this.own) for (const g of this.own) g.dispose(); this.own = []; for (const c of [...this.g.children]) this.g.remove(c); this.cr = this.st = null; }
  _mesh(e, mat, par = this.g) { if (!e) return null; e.refs++; this.used.push(e); const m = new THREE.Mesh(e.geo, mat); par.add(m); return m; }
  _build(d) {
    this.big = false; this.h = 0.3; this.neck = 0;
    if (d.k === 'unit' && d.head) {
      const m = this.m = new AndroidModel({ android: 1, head: d.head, body: d.body || null, outfit: d.outfit || {}, seed: this.seed, dirt: 0.35, sex: d.sex || 'f', blind: d.blind || 0 }); this.g.add(m.group); this.mat = m.mat; this.big = !!d.body; m.power = d.on ? 1 : 0; this.h = m.dims.H; this.neck = m.dims.H - m.head.h * m.s;
      if (!d.body) { this.cr = this._mesh(thing('cradle'), this.cm = this._own(androidMaterial())); this.cr.position.y = 0; this.st = this._mesh(thing('strap'), this.cm); m.group.position.y = 2.4 * U; this.h += 0.15; }
    } else if (d.k === 'cube' && (d.of || []).length) {
      const s = d.sz || 0.5; let m = null; if (d.head) m = this.m = new AndroidModel({ android: 1, head: d.head, body: null, outfit: {}, seed: this.seed, dirt: 0.5, sex: 'f', blind: d.blind || 0 }); if (m) { m.power = d.on ? 1 : 0; m.update(0.05, { ad: { f: 'head', m: 'android_rack', c: d.on ? 1 : 0 }, uncon: !d.on }, {}); }
      const geo = pressed(d.of, [s, s, s], this.seed, m); this.own.push(geo); this.mat = m ? m.mat : this._own(androidMaterial()); if (!m) this.mat.userData.uPower.value = 0; const q = new THREE.Mesh(geo, this.mat); this.g.add(q); this.h = s;
    } else if (d.k === 'cube') { const s = d.sz || 0.5, geo = pressed([], [s, s, s], this.seed, null); this.own.push(geo); this.mat = this._own(androidMaterial()); this.g.add(new THREE.Mesh(geo, this.mat)); this.h = s; }
    else if (d.k === 'flat') { const geo = pressed((d.of || []).slice(0, 3), [1.12, 0.13, 0.84], this.seed, null); this.own.push(geo); this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 0; this.g.add(new THREE.Mesh(geo, this.mat)); this.h = 0.13; }
    else if (d.k === 'part' && d.of) {
      const e = partGeo(d.of[0]); this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 0; this.pg = new THREE.Group(); this.g.add(this.pg); if (e) { this._mesh(e, this.mat, this.pg); this.size = e.size; this.mid = e.mid; this.torso = e.mid > 0; this.h = this.torso ? e.size[2] * 0.7 : 0.16; this.big = this.torso && d.of[0].includes('+'); this.neck = this.torso ? e.size[1] : 0; if (/\.h\./.test(d.of[0].split('+')[0])) { this.torso = false; this.empty = true; } }
    } else { const seed = this.seed % 5, k = d.k; this.mat = this._own(androidMaterial()); this.mat.userData.uPower.value = 1; if (k === 'goods' || k === 'rags') { this._mesh(thing('tote'), this.mat); this._things(d); } else this._mesh(thing(k === 'metal' ? 'metal' : k === 'ingot' ? 'ingot' : 'shred', k === 'ingot' ? 0 : seed), this.mat); this.h = k === 'ingot' ? 0.2 : 0.4; }
  }
  _own(m) { this.matOwn = true; (this.mats = this.mats || []).push(m); return m; }
  // what is in the tray: folded cloth, a purse, a frame with somebody in it
  _things(d) { const e = kitGeo('in:' + (this.seed % 9), (K) => { const r = seeded(this.seed % 9 + 2), H = ['#7083cc', '#8a3a34', '#c9b48a', '#3f5a48', '#d8d0c0', '#5a4a6a']; for (let i = 0; i < 4; i++) K.box((r() - 0.5) * 8, 1.9 + i * 0.7, (r() - 0.5) * 4, 4 + r() * 3, 1, 3 + r() * 2, fin(H[Math.floor(r() * H.length)], { k: KIND.cloth, gloss: 0.06 }), { ch: 0.3, r: [0, r() * 2, 0.1] }); K.box(3, 4.8, 1, 2.6, 3.4, 0.4, M.brass, { ch: 0.1, r: [-0.4, 0.5, 0] }); K.box(3.05, 4.85, 0.8, 1.9, 2.6, 0.3, fin('#d8c8a8'), { ch: 0, r: [-0.4, 0.5, 0] }); K.ball(-3, 4.6, -1, 0.9, M.brass); }); this._mesh(e, this.mat); void d; }
  _flags(d) {
    if (this.st) this.st.visible = !!d.strap; if (d.k === 'ingot') this.mat.userData.uHeat.value.set(1e4, 1, d.lid ? 0.95 : 0, 0); if (this.m && this.m.power !== undefined && !this.m._drawn) this.m.power = d.on ? 1 : 0;
  }
  setLight(l, t) { this.light[0] = l; this.light[1] = t; this._lit(); }
  _lit() { const [l, t] = this.light; if (this.m) this.m.setLight(l, t); for (const m of [this.mat, this.cm]) if (m) { m.userData.uLight.value = l; m.userData.uTorch.value = t; } }
  // the uniforms of whatever it is drawn with
  get fx() { return this.mat.userData; }
  clearFx() { const u = this.fx; u.uCrush.value.set(0, 0, 0, 0); u.uCut.value.set(0, 0, 0, 0); u.uScan.value.set(0, 0, 0, 0); if (this.d.k !== 'ingot') u.uHeat.value.set(0, 0, 0, 0); u.uFlash.value = 0; }
  jolt(k) { this.kick = Math.min(1.6, this.kick + k); }

  // ---- how it holds itself.  st: {on, expr: [name, how much], look: [x, y, z] | null, talk, fear 0..1, sway: [forward, sideways] pushes, yaw (of what it hangs from), far}
  pose(mode, dt, st = {}) {
    this.t += dt; const m = this.m; this.kick *= Math.exp(-dt * 1.8);
    if (this.pg) { this.pg.rotation.set(0, 0, 0); this.pg.position.set(0, 0, 0); if (mode === 'hang') { this.pg.position.y = -this.neck; } else if (mode === 'raw') { /* as whoever holds it has it */ } else if (this.torso) { this.pg.rotation.x = -Math.PI / 2; this.pg.position.set(0, this.h * 0.62, this.size[1] * 0.5); } else if (this.empty) { this.pg.rotation.z = 1.3; this.pg.position.set(0.12, 0.14, 0); } else { this.pg.rotation.x = Math.PI / 2 + 0.06; this.pg.rotation.z = (this.seed % 7) * 0.12 - 0.3; this.pg.position.set(0, 0.09, -this.size[1] * 0.5); } this.g.rotation.order = 'YXZ'; }
    if (!m) return;
    if (st.far && m._drawn) return;
    const on = st.on ?? this.d.on, q = this.q || (this.q = { ad: {} }), wp = this.wp || (this.wp = new THREE.Vector3()); this.g.getWorldPosition(wp); q.expr = st.expr || (on ? ['scared', 0.6] : ['neutral', 0]); q.speech = st.talk ? 1 : 0; q.look = st.look || null; q.yaw = st.yaw || 0; q.speed = 0; q.mv = [0, 0]; q.uncon = false;
    if (!this.big) { if (this.d.blind) q.expr = [q.expr[0], q.expr[1]]; q.ad = { f: 'head', m: 'android_rack', c: on ? 1 : 0, dk: on ? 0 : 1 }; m.update(dt, q, { worldPos: wp }); return; }
    q.anim = 'idle'; q.ad = { f: 'whole', l: 'walk', c: on ? 1 : 0, dk: on ? 0 : 1, g: st.glitch || 0 }; m.update(dt, q, { worldPos: wp, far: st.far });
    if (mode === 'stand') return;
    const j = m.j, A = this.act, fear = st.fear ?? 0.5, k = 1 - Math.exp(-dt * 7);
    // what it is doing about it: nothing; reaching up behind its neck; kicking; arms round itself; a hand out
    if ((A.next -= dt) < 0) { const r = this.r(); A.k = !on ? 'limp' : mode === 'held' ? 'held' : r < 0.26 - fear * 0.16 ? 'limp' : r < 0.52 ? 'hook' : r < 0.74 ? 'kick' : r < 0.88 ? 'hug' : 'out'; A.next = (A.k === 'limp' ? 2.5 : 1.6) + this.r() * 4; A.t = 0; } A.t += dt; if (!on) A.k = 'limp'; if (mode === 'held') A.k = 'held';
    const t = this.t, ks = this.kick, w1 = Math.sin(t * 1.3 + this.seed), w2 = Math.sin(t * 1.7 + 2), sh = 0.02 + fear * 0.05, tr = on ? Math.sin(t * 31) * sh * 0.5 : 0; let L = [0.08 + w1 * 0.04, 0.12, 0.22, 0.06 - w1 * 0.04, 0.12, 0.2], H = [0.1 + w1 * 0.04, -0.22, 0.02 - w1 * 0.05, -0.1], hd = [0.12, 0];
    if (A.k === 'hook') { const u = smooth(A.t / 0.7), a = Math.sin(t * 5.2) * 0.12; L = [2.72 * u, 0.34, 1.2 * u + a, 2.62 * u, 0.3, 1.3 * u - a]; H = [0.24 + a, -0.5, 0.1 - a, -0.3]; hd = [-0.42 * u, a]; }
    else if (A.k === 'kick') { const f = t * (5 + fear * 3), e = 0.35 + fear * 0.4; H = [Math.sin(f) * e + 0.3, -0.5 - Math.cos(f) * e * 0.7, -Math.sin(f) * e + 0.3, -0.5 + Math.cos(f) * e * 0.7]; L = [0.7 + Math.sin(f * 0.8) * 0.3, 0.6, 0.5, 0.7 - Math.sin(f * 0.8) * 0.3, 0.6, 0.5]; hd = [0.3, Math.sin(f * 0.5) * 0.4]; }
    else if (A.k === 'hug') { L = [0.86, -0.42, 1.7, 0.92, -0.4, 1.62]; H = [0.55, -0.9, 0.6, -1.0]; hd = [0.42, 0]; }
    else if (A.k === 'out') { const u = smooth(A.t / 0.9); L = [0.1, 0.16, 0.2, 1.45 * u, 0.1, 0.24 + Math.sin(t * 3) * 0.06]; hd = [0.12, -0.2]; }
    else if (A.k === 'held' && st.arms) { L = st.arms; H = st.legs || H; hd = st.head || [on ? Math.sin(t * 2.2) * 0.14 : 0.5, on ? Math.sin(t * 1.3 + this.seed) * 0.4 : 0]; }
    if (!on) hd = [0.62, 0.1];
    const P = this.jp || (this.jp = { L: L.slice(), H: H.slice(), h: hd.slice() }); for (let i = 0; i < 6; i++) P.L[i] += (L[i] - P.L[i]) * k; for (let i = 0; i < 4; i++) P.H[i] += (H[i] - P.H[i]) * k; for (let i = 0; i < 2; i++) P.h[i] += (hd[i] - P.h[i]) * k * 0.7;
    const S = ks * Math.sin(t * 26) * 0.3; j.hips.position.y = m.B.legLen; j.hips.rotation.set(0.02 + S * 0.2, 0, w2 * 0.02); j.spine.rotation.set(0.03, 0, 0); j.chest.rotation.set(-0.02 + tr, 0, S * 0.14);
    j.shoulderL.rotation.set(P.L[0] + S, 0, -P.L[1] - ks * 0.3); j.elbowL.rotation.set(P.L[2] + tr * 2, 0, 0); j.shoulderR.rotation.set(P.L[3] - S, 0, P.L[4] + ks * 0.3); j.elbowR.rotation.set(P.L[5] - tr * 2, 0, 0);
    j.hipL.rotation.set(P.H[0] + S * 0.6, 0, -0.04); j.kneeL.rotation.set(P.H[1], 0, 0); j.hipR.rotation.set(P.H[2] - S * 0.6, 0, 0.04); j.kneeR.rotation.set(P.H[3], 0, 0); j.ankleL.rotation.set(-0.5, 0, 0); j.ankleR.rotation.set(-0.46, 0, 0);
    // (its head: at what it is looking at, if there is anything, besides)
    let hy = P.h[1], hx = P.h[0]; if (q.look && on) { const dx = q.look[0] - wp.x, dy = q.look[1] - wp.y - this.neck, dz = q.look[2] - wp.z, a = Math.atan2(-dx, -dz) - (st.yaw || 0); hy = clamp(Math.atan2(Math.sin(a), Math.cos(a)), -1.0, 1.0); hx = clamp(-Math.atan2(dy, Math.hypot(dx, dz) || 0.01), -0.6, 0.7); } this.hy = lerp(this.hy || 0, hy, k * 0.6); this.hx = lerp(this.hx || 0, hx, k * 0.6); j.neck.rotation.set(-this.hx * 0.5, this.hy * 0.4, 0); j.head.rotation.set(-this.hx * 0.5 + tr, this.hy * 0.6 + S * 0.4, Math.sin(t * 0.9) * 0.05);
  }
  // it swings from its neck as what carries it goes: pushes, in metres a second a second, ahead and to the side
  swing(dt, ax, az) {
    const h = Math.min(dt, 0.04), w = 13.5, c = 0.9, kicks = this.big && this.m && this.act.k === 'kick', S = this.sw || (this.sw = [0, 0]);
    this.vx += (-w * S[0] - c * this.vx - ax * 0.55 + (kicks ? Math.sin(this.t * 6) * 1.7 : 0) + this.kick * 4 * Math.sin(this.t * 9)) * h; this.vz += (-w * S[1] - c * this.vz - az * 0.55 + (kicks ? Math.cos(this.t * 4.3) * 0.9 : 0)) * h;
    S[0] = clamp(S[0] + this.vx * h, -0.7, 0.7); S[1] = clamp(S[1] + this.vz * h, -0.5, 0.5); return S;
  }
  free() { this._clear(); for (const m of this.mats || []) m.dispose(); this.mats = null; if (this.g.parent) this.g.parent.remove(this.g); }
}
export function drop() { for (const [k, v] of geos) if (v.refs <= 0) { geos.delete(k); if (v.geo) v.geo.dispose(); } }
AndroidModel.pressed = pressed;             // (model.js: whoever came out of the compactor, anywhere else)
export { LOOK_PX };

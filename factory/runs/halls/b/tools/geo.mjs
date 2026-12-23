// The halls' geometry without a picture: the voxels of a world dump, the plan, the real builder; prints the meters, checks numbers and the mask, times the steps (CPU).
//   WEB=$PWD/web node --import tools/gl/three_hook.mjs tools/geo.mjs --world <dir> [--only a,b] [--deck n] [--low] [--v] [--why [prefix]] [--slow ms]
import { args, lab } from './lab.mjs';
const A = args(), L = await lab(A.world, { rails: A.rails, rename: A.rename, low: !!A.low }), H = L.halls, want = A.only ? new Set(A.only.split(',')) : null;
if (A.vmax) H.tune.v = +A.vmax; if (A.price) H.tune.price = +A.price;
const cpu = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };
const slow = []; let cur = '';
H._step = function (until) {
  const J = this.job;
  try { for (;;) { const a = cpu(), r = J.g.next(), b = cpu() - a; this.ms.most = Math.max(this.ms.most, b); this.ms.build += b; slow.push([b, J.h.id, this._at || '']); if (r.done) { this.job = null; if (r.value === false && !(J.h.wait > 0)) J.h.wait = 1; return; } if (this.tune.ms < 1e6) return; } }
  catch (e) { this._fail('build ' + J.h.id, e); this._clear(J.h); J.h.state = 2; J.h.dirty = false; this.job = null; }
};
// --src: the vertices and triangles by the line of halls_rooms.js (or halls_great.js) they are drawn on
const SRC = new Map();
if (A.src) {
  const { Builder } = await (await import('./lab.mjs')).mod('hollow/halls_core.js'), P = Builder.prototype, line = () => { const st = new Error().stack.split('\n').filter((l) => /halls_(rooms|great)\.js/.test(l)); const m = st.map((l) => /halls_\w+\.js:(\d+)/.exec(l)[1]); return m.length ? m[m.length > 1 ? 0 : 0] + (m[1] ? '<' + m[1] : '') : '?'; };
  for (const k of ['skin', 'add']) { const f = P[k]; P[k] = function (n, ...r) { const p = this.pile(n), v = p.nv, i = p.ni, ok = f.call(this, n, ...r); if (!this.raw) { const w = p.nv - v, t = (p.ni - i) / 3, key = (this.frames ? 'M ' : '') + line(), q = SRC.get(key) || SRC.set(key, [0, 0, new Set()]).get(key); q[0] += w; q[1] += t; q[2].add(n); } return ok; }; }
  const lay = P._lay; P._lay = function (n, p, m, a = 0, b = p.nv, i0 = 0, i1 = p.ni) { const key = 'LAID ' + (this._key || '?'), q = SRC.get(key) || SRC.set(key, [0, 0, new Set()]).get(key); q[0] += b - a; q[1] += (i1 - i0) / 3; q[2].add(n); return lay.call(this, n, p, m, a, b, i0, i1); };
  const mo = P.module; P.module = function* (key, ...r) { this._key = key; return yield* mo.call(this, key, ...r); };
  const jo = P.join; P.join = function* () { this._key = 'join'; return yield* jo.call(this); };
}
let tot = { draws: 0, tris: 0, verts: 0 }, n = 0; const deck = {};
for (const h of L.all()) {
  if (want && !h.recs.some((r) => want.has(r.id))) continue; if (A.deck && h.deck !== +A.deck) continue; if (A.rooms && h.way) continue; if (A.ways && !h.way) continue;
  H.ms.build = 0; H.ms.most = 0; const c = h.box; L.cam.position.set((c[0] + c[3]) / 2, c[1] + 1.6, (c[2] + c[5]) / 2); L.cam.updateMatrixWorld(true);
  H.only = new Set(h.way && !want ? h.recs.map((r) => r.id) : h.way ? h.recs.map((r) => r.id).filter((i) => want.has(i)) : [h.id]); const e0 = H.errors.length; H.buildNow();
  if (!h.meter) { console.log(h.id, 'NOT BUILT', h.state, h.wait); continue; }
  let bad = 0, big = 0; const mats = {};
  for (const m of h.meshes) { const g = m.geometry; for (const k in g.attributes) { const a = g.attributes[k].array; if (a instanceof Float32Array) for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) bad++; } const t = (g.index ? g.index.count : 0) / 3 * (m.isInstancedMesh ? m.count : 1); mats[m.name.slice(h.id.length + 1)] = [g.attributes.position.count, m.isInstancedMesh ? m.count : 1, t]; }
  const M = h.meter; tot.draws += M.draws; tot.tris += M.tris; tot.verts += M.verts; n++; const dk = deck[h.deck] = deck[h.deck] || { verts: 0, halls: 0 }; dk.verts += M.verts; dk.halls++;
  console.log((h.way ? 'WAYS ' + h.recs.length + ' ' : '') + h.id.padEnd(18), 'draws', String(M.draws).padStart(3), 'tris', String(Math.round(M.tris)).padStart(6), 'verts', String(M.verts).padStart(6), 'inst', M.inst, 'cut', M.dropped, 'cpu', Math.round(H.ms.build), 'step', H.ms.most.toFixed(1), bad ? 'BAD ' + bad : '', JSON.stringify(M.why));
  if (A.why && h.log) { const q = {}; for (const x of h.log) { const k = A.why === true ? x.split('@')[0] : x; if (A.why === true || x.startsWith(A.why)) q[k] = (q[k] || 0) + 1; } console.log('    refused', JSON.stringify(q)); }
  if (A.v) for (const k in mats) console.log('   ', k.padEnd(22), 'v', mats[k][0], 'x', mats[k][1], 'tris', mats[k][2]);
  for (const e of H.errors.slice(e0)) console.log('  ERROR', e);
}
if (A.src) for (const [k, q] of [...SRC].sort((a, b) => b[1][0] - a[1][0]).slice(0, +A.src > 1 ? +A.src : 30)) console.log('  ', k.padEnd(22), 'verts', String(q[0]).padStart(6), 'tris', String(q[1]).padStart(6), [...q[2]].join(','));
console.log(n, 'halls', JSON.stringify(tot), 'decks', JSON.stringify(deck));
if (A.slow) { slow.sort((a, b) => b[0] - a[0]); console.log('steps', slow.length, 'over 3 ms', slow.filter((s) => s[0] > 3).length, slow.slice(0, 12).map((s) => s[0].toFixed(1) + ' ' + s[1]).join(' | ')); }
process.exit(0);

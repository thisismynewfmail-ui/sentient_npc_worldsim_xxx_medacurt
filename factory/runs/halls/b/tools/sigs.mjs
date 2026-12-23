// which parts of a module are refused at its places: do places share the same loss? (what a trimmed instance could save)
import { args, lab } from './lab.mjs';
const A = args(), L = await lab(A.world, { rails: A.rails, low: !!A.low }), H = L.halls, want = A.only ? new Set(A.only.split(',')) : null;
const { Builder } = await (await import('./lab.mjs')).mod('hollow/halls_core.js'), P = Builder.prototype, G = new Map(); let hall = '';
const lay = P._lay; let cur = null;
P._lay = function (n, p, m, v0 = 0, v1 = p.nv, i0 = 0, i1 = p.ni) { if (cur && v1 > v0) { cur.sig.push(n + v0); cur.v += v1 - v0; } return lay.call(this, n, p, m, v0, v1, i0, i1); };
const pl = P._place; P._place = function* (key, mine, m, o, w) { cur = { sig: [], v: 0 }; const c = cur; const it = pl.call(this, key, mine, m, o, w); for (;;) { cur = c; const r = it.next(); cur = null; if (r.done) break; yield; }
  const k = hall + ' ' + key; let q = G.get(k); if (!q) G.set(k, q = { n: 0, v: 0, s: new Map() }); q.n++; q.v += c.v; const s = c.sig.join(); const e = q.s.get(s) || q.s.set(s, [0, c.v]).get(s); e[0]++; };
for (const h of L.all()) { if (want && !h.recs.some((r) => want.has(r.id))) continue; if (A.rooms && h.way) continue; if (A.ways && !h.way) continue; hall = h.id; const c = h.box; L.cam.position.set((c[0] + c[3]) / 2, c[1] + 1.6, (c[2] + c[5]) / 2); L.cam.updateMatrixWorld(true); H.only = new Set(h.recs.map((r) => r.id)); H.buildNow(); }
let all = 0, save = 0; const R = [...G].map(([k, q]) => { let sv = 0; for (const [n, v] of q.s.values()) sv += (n - 1) * v; all += q.v; save += sv; return [k, q.n, q.v, sv, [...q.s.values()].map((e) => e[0]).sort((a, b) => b - a).slice(0, 8).join('/')]; }).sort((a, b) => b[2] - a[2]);
for (const r of R.slice(0, 46)) console.log(r[0].padEnd(26), 'places', String(r[1]).padStart(3), 'laid', String(r[2]).padStart(6), 'groups would save', String(r[3]).padStart(6), ' ', r[4]);
console.log('all laid', all, 'to save', save); process.exit(0);

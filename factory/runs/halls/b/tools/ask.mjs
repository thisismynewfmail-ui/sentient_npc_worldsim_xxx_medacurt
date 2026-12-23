// what the mask says at places (local metres) of a hall: node ask.mjs --world <data> --hall <id> --at "x,y,z;x,y,z"
import { args, lab, mod } from './lab.mjs';
const A = args(), { Mask } = await mod('hollow/halls_core.js'), L = await lab(A.world, { rails: A.rails, low: !!A.low }), M = []; const w = Mask.prototype.walk; Mask.prototype.walk = function* (...a) { M.push(this); return yield* w.apply(this, a); };
const H = L.halls; H.only = new Set([A.hall]); const h = L.all().find((q) => q.recs.some((r) => r.id === A.hall)), c = h.box; L.cam.position.set((c[0] + c[3]) / 2, c[1] + 1.6, (c[2] + c[5]) / 2); L.cam.updateMatrixWorld(true); H.buildNow();
for (const m of M) for (const q of String(A.at).split(';')) { const p = q.split(',').map(Number), i = m.c.idx(Math.floor(p[0]), Math.floor(p[1]), Math.floor(p[2])); console.log(q, 'hit', m.hit(...p), 'cell', i < 0 ? 'out' : m.c.C[i], 'F', i < 0 ? '' : m.F[i], (m.S.get(i) || []).filter((s) => s.why === 13).map((s) => (s.l ? 'lane ' + s.l.map((v) => +v.toFixed(2)) + ' w ' + Math.sqrt(s.w2).toFixed(2) + ' ' + s.dn + ' ' + s.up : 'x')).join(' | ')); }
process.exit(0);

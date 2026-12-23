import { args, lab, mod } from './lab.mjs';
const A = args(), { hiveFrame } = await mod('hollow/halls_core.js'), L = await lab(A.world, {}), Fr = hiveFrame(L.P);
for (const q of String(A.at).split(';')) { const p = q.split(',').map(Number); console.log(q, L.P.halls.map((h) => [h.id, h.kind, Fr.box(h.box)]).filter(([, , b]) => p[0] >= b[0] - 1 && p[0] <= b[3] + 2 && p[1] >= b[1] - 3 && p[1] <= b[4] + 3 && p[2] >= b[2] - 1 && p[2] <= b[5] + 2).map((x) => x.join(' ')).join(' | ')); }
process.exit(0);

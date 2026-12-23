// how far each wall piece stands out below 3 m, by its own faces (it may not pass 0.30), for bays of several widths
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const web = process.env.WEB, src = path.join(web, 'js/hollow/halls_rooms.js'), tmp = path.join(web, 'js/hollow/.halls_rooms_test.js');
const names = ['pilFlute','pilIron','pilCluster','pilCart','pilRoot','bayRibs','bayPipes','bayDrawers','bayStrakes','bayVents','bayStacks','bayHarp','bayPegs','bayBones','bayNiche','bayRoots','bayRock','bayGears','bayGlass','bayDucts','bayShell'];
fs.writeFileSync(tmp, fs.readFileSync(src, 'utf8') + '\nexport { ' + names.join(', ') + ', corbels, portal };\n');
let M, C; try { M = await import(pathToFileURL(tmp).href); C = await import(pathToFileURL(path.join(web, 'js/hollow/halls_core.js')).href); } finally { fs.unlinkSync(tmp); }
const args = { bayDrawers: [[3], [4]], bayDucts: [[2], [3]], bayStacks: [[2], [1]], bayRock: [[5], [9]], bayRoots: [[{ col: [1, 0, 0] }]], pilRoot: [[[1, 0, 0]]], bayVents: [[9]], bayGlass: [[{ col: [1, 1, 1] }]] };
for (const n of names) for (const a of args[n] || [[]]) {
  const out = [];
  for (const w of n.startsWith('pil') ? [1] : [0.5, 0.62, 0.75, 1.0]) for (const low of [false, true]) {
    const B = new C.Builder({ feet: 0 }, null, null, { q: low ? 0.45 : 1 }); B.rnd = Math.random; let worst = 0, at = '';
    const K = { h: { feet: 0, pitch: 3 }, low, H: 2.95, top: 3.5, w, pitch: 3 };
    for (const k of ['vert', 'small', 'band', 'claw', 'stud', 'knuckle']) B.kits.has(k) || 0;
    try { for (const _ of M[n](...a)(B, K)); } catch (e) { out.push('ERR ' + e.message.slice(0, 60)); break; }
    let nv = 0, nt = 0;
    for (const [name, p] of B.piles) { nv += p.nv; nt += p.ni / 3; if (p.glow) continue; for (let i = 0; i < p.ni; i += 3) for (let j = 0; j < 3; j++) { const u = p.I[i + j] * 3, v = p.I[i + (j + 1) % 3] * 3; for (const [x, y] of [[p.P[u], p.P[u + 1]], ...(((p.P[u + 1] - 2.98) * (p.P[v + 1] - 2.98)) < 0 ? [[C.lerp(p.P[u], p.P[v], (2.98 - p.P[u + 1]) / (p.P[v + 1] - p.P[u + 1])), 2.98]] : [])]) if (y < 3 && x > worst) { worst = x; at = name + '@' + y.toFixed(2); } } }
    out.push((low ? 'low ' : 'w' + w + ' ') + worst.toFixed(3) + (worst > 0.295 ? ' !! ' + at : '') + (low ? '' : ' ' + nv + 'v'));
  }
  console.log(n.padEnd(11), JSON.stringify(a).slice(0, 12).padEnd(12), out.join(' | '));
}
process.exit(0);

// the busiest views of a hive: which halls' draws and triangles make them. node busy.mjs --data <judge data> --web <web> [--low] [--top 8] [--halls a,b]
import fs from 'node:fs';
const A = {}; { const v = process.argv.slice(2); for (let i = 0; i < v.length; i++) if (v[i].startsWith('--')) A[v[i].slice(2)] = v[i + 1] && !v[i + 1].startsWith('--') ? v[++i] : true; }
const JS = new URL('./judge_x.mjs', import.meta.url); fs.writeFileSync(JS, fs.readFileSync('/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tests/hollow_halls_judge.mjs', 'utf8') + '\nexport { modules, letIn };\n');
const J = await import(JS);
const ST = J.stage(A.web), M = await J.modules(ST), D = J.load(A.data), g = J.makeGame(M, D), S = Object.assign({ game: g }, J.makePart(M, g, {})); S.hub.onMsg(D.meta.plan); if (A.low) g.settings.graphics.npc_detail = 'low';
await J.letIn(S, { pos: [D.meta.hive.x, D.meta.hive.y - 20, D.meta.hive.z], look: [D.meta.hive.x + 1, D.meta.hive.y - 20, D.meta.hive.z] });
const P = S.hub.decks.list[0], cams = J.camerasOf(P), { THREE } = M, fr = new THREE.Frustum(), m4 = new THREE.Matrix4(), V = [];
for (const c of cams) {
  const k = g.camera; k.position.set(...c.pos); k.lookAt(...c.look); k.updateMatrixWorld(true); S.hub.decks.update(k); S.part.buildNow(); S.hub.decks.update(k); S.part.update(1 / 60, k);
  if (A.halls && !A.halls.split(',').includes(c.hall)) continue;
  fr.setFromProjectionMatrix(m4.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse)); const by = {}; let d = 0, t = 0;
  S.part.group.traverseVisible((m) => { if (!m.isMesh || !m.geometry) return; const n = m.isInstancedMesh ? m.count : 1; if (m.frustumCulled && !fr.intersectsObject(m)) return; const q = (m.geometry.index ? m.geometry.index.count : 0) / 3 * n, id = m.name.split(':')[0]; const b = by[id] = by[id] || [0, 0]; b[0]++; b[1] += q; d++; t += q; });
  V.push({ c, d, t, by });
}
const show = (v) => `${v.c.hall.padEnd(16)} ${v.c.look.map((x, i) => (x - v.c.pos[i]).toFixed(0)).join(',').padEnd(10)} draws ${v.d} tris ${Math.round(v.t / 1000)}k  ` + Object.entries(v.by).sort((a, b) => b[1][1] - a[1][1]).slice(0, 9).map(([k, b]) => `${k} ${b[0]}/${Math.round(b[1] / 1000)}k`).join(', ');
const seen = new Set(), top = (k) => { seen.clear(); const L = []; for (const v of V.slice().sort((a, b) => b[k] - a[k])) { if (seen.has(v.c.hall)) continue; seen.add(v.c.hall); L.push(v); if (L.length >= (+A.top || 8)) break; } return L; };
console.log('by draws'); for (const v of top('d')) console.log('  ' + show(v)); console.log('by triangles'); for (const v of top('t')) console.log('  ' + show(v));
const own = {}; for (const m of J.meshesOf(S.part.group)) { const id = m.name.split(':')[0], n = m.geometry.attributes.position.count, r = P.halls.find((q) => q.id === id), o = own[id] = own[id] || [r ? r.deck : 0, 0, 0]; o[1]++; o[2] += n; } const dk = [0, 0, 0, 0]; for (const k in own) dk[own[k][0]] += own[k][2]; console.log('vertices a deck', dk.join(' '));
ST.done(); process.exit(0);

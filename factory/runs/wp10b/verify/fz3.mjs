import { pathToFileURL } from 'node:url';
const B = await import(pathToFileURL(`${process.argv[2]}/js/hollow/biomech.js`).href);
const P = [[0, 0, 0], [0, 0, 0]];
for (const [k, f] of Object.entries({ sweep: () => B.sweep(P, 0.05), ribTube: () => B.ribTube(P, 0.05), cable: () => B.cable(P), tubeGrid: () => B.tubeGrid(P, () => 0.05), conduit: () => B.conduit(P, 0.08) })) {
  try { const g = f(); const gs = g.isBufferGeometry ? [g] : Object.values(g).filter((x) => x && x.isBufferGeometry); let nan = 0; for (const x of gs) for (const v of x.attributes.position.array) if (!Number.isFinite(v)) nan++; console.log(k, nan ? 'NaN x' + nan : 'ok'); } catch (e) { console.log(k, 'THROWS', String(e.message).slice(0, 60)); }
}

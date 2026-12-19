import { pathToFileURL } from 'node:url';
const B = await import(pathToFileURL(`${process.argv[2]}/js/hollow/biomech.js`).href);
for (const [k, f] of Object.entries({
  'conduit dup': () => B.conduit([[0, 0, 0], [0, 0, 0], [0, 0, 0]], 0.08),
  'conduit repeated corner': () => B.conduit([[0, 0, 0], [1, 0, 0], [1, 0, 0], [1, 1, 0]], 0.08),
  'conduit 2 same': () => B.conduit([[0, 0, 0], [0, 0, 0]], 0.08),
  'plateX 0 0': () => B.plateX(0, 0), 'plateX 0.5 0': () => B.plateX(0.5, 0), 'plateX tiny': () => B.plateX(0.01, 0.01),
  'webbing 1pt': () => B.webbing([[0, 0, 0]], [[0, 1, 0]]),
})) {
  try { const g = f(); const gs = g.isBufferGeometry ? [g] : Object.values(g).filter((x) => x && x.isBufferGeometry); let nan = 0; for (const x of gs) for (const v of x.attributes.position.array) if (!Number.isFinite(v)) nan++; console.log(k, nan ? 'NaN x' + nan : 'ok'); }
  catch (e) { console.log(k, 'THROWS', e.stack.split('\n').slice(0, 3).join(' | ').slice(0, 300)); }
}

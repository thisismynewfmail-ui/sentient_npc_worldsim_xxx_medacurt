import { pathToFileURL } from 'node:url';
const B = await import(pathToFileURL(`${process.argv[2]}/js/hollow/biomech.js`).href);
const P1 = [[0, 0, 0]], Pdup = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
for (const [k, f] of Object.entries({ 'sweep dup': () => B.sweep(Pdup, 0.05), 'sweep 1pt': () => B.sweep(P1, 0.05), 'ribTube dup': () => B.ribTube(Pdup, 0.05), 'cable dup': () => B.cable(Pdup), 'vessel junk': () => B.vessel({ profile: 'x' }) })) {
  try { f(); console.log(k, 'ok'); } catch (e) { console.log(k, 'THROWS', String(e.message).slice(0, 60)); }
}

import { pathToFileURL } from 'node:url';
const [baseDir, newDir] = process.argv.slice(2);
const B = await import(pathToFileURL(`${newDir}/js/hollow/biomech.js`).href), BA = await import(pathToFileURL(`${baseDir}/js/hollow/biomech.js`).href);
const tri = (g) => (g.index ? g.index.count / 3 : g.attributes.position.count / 3);
const lung = { h: 7.8, w: 4.8, d: 4.0, n: 9, open: 0, r0: 0.11, r1: 0.05 };
for (const [lab, M, o] of [['new default', B, {}], ['new style tube', B, { style: 'tube' }], ['new q0.7', B, { q: 0.7 }], ['new q0.69', B, { q: 0.69 }], ['new q0.45', B, { q: 0.45 }], ['base default', BA, {}], ['base q0.45', BA, { q: 0.45 }], ['new spine:false', B, { spine: false }], ['base spine:false', BA, { spine: false }]]) {
  const g = M.ribCage(Object.assign({}, lung, o));
  console.log('lung cage', lab.padEnd(18), 'verts', g.attributes.position.count, 'tris', tri(g));
}

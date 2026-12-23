import { pathToFileURL } from 'node:url';
const dir = process.argv[2];
const T = await import(pathToFileURL(`${dir}/js/textures.js`).href), PM = await import(pathToFileURL(`${dir}/js/hollow/panel_math.js`).href);
const ts = [];
for (let i = 0; i < 7; i++) { const t0 = performance.now(); T.bioLayers({ glyphs: PM.GLYPHS }); ts.push(performance.now() - t0); }
ts.sort((a, b) => a - b);
console.log('bioLayers ms: first-run', ts.at(-1).toFixed(1), 'median', ts[3].toFixed(1), 'min', ts[0].toFixed(1));

// dump bio_face0..3 (32x32 RGBA layers) as raw RGBA into a json for a picture
const R = process.argv[2];
const T = await import(R + '/js/textures.js');
const L = T.bioLayers({});
const out = {};
for (let k = 0; k < 4; k++) {
  const i = L.index.get('bio_face' + k), N = 32 * 32 * 4;
  out['f' + k] = Array.from(L.data.slice(i * N, (i + 1) * N));
}
(await import('node:fs')).writeFileSync(process.argv[3], JSON.stringify(out));
console.log('ok');

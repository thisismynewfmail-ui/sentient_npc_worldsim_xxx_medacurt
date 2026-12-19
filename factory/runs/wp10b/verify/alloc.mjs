// WP-10b verifier: allocation per frame of the per-draw path (APPLY over every material and variant with device values,
// including the new per keys uFloorY and uEtch with non-integer values) and of stepLamp, counted: THREE constructions
// (the classes the materials use, wrapped through a Proxy-free counter on their constructors' prototypes is not possible
// in ESM, so: typed arrays counted by replacing the globals before import, and the heap's new space measured around 600
// frames). usage: node --expose-gc alloc.mjs <stage_dir>
import v8 from 'node:v8';
import { pathToFileURL } from 'node:url';
const counts = { typed: 0 };
for (const T of ['Float32Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Float64Array']) {
  const B = globalThis[T];
  globalThis[T] = class extends B { constructor(...a) { super(...a); counts.typed++; } };
}
const dir = process.argv[2];
const M = await import(pathToFileURL(`${dir}/js/hollow/bmat.js`).href);
// (three is imported by bmat.js itself)
const U = M.makeUniforms(), m = M.makeMaterials(U, null);
const mats = Object.keys(m).map((k) => m[k]).filter((x) => x && x.isMaterial);
for (const fam of ['chitin', 'flesh', 'bone', 'sinew', 'membF', 'fluid', 'glow']) for (const d of ['BREATHE', 'PERI', 'SKIN', 'SWAY', 'GROW', 'BATCH']) { const v = m.mv(fam, d); if (v && !mats.includes(v)) mats.push(v); }
// one fake mesh a material, with a device's values (non-integer floor height and etching, glow, light)
const meshes = mats.map((mat, i) => ({ userData: { dv: { uFloorY: 57.25 + i * 0.013, uEtch: 0.35, uGlowI: 0.42, uI: 0.3, uInner: 0.2 } }, mat }));
const IDS = ['L0', 'L1', 'L2', 'L3', 'L4', 'L5'];
const MODE = process.argv[3] || 'apply';
const frame = (f) => {
  if (MODE !== 'lamps') for (const o of meshes) M.APPLY.call(o, null, null, null, null, o.mat);
  if (MODE !== 'apply') for (let i = 0; i < 6; i++) M.stepLamp(U, i, IDS[i], i * 1.5, 2.2, 0.5, (f & 64) ? 1 : 0.25, null);
};
for (let f = 0; f < 2000; f++) frame(f);
globalThis.gc();
const t0 = counts.typed;
const ns = () => v8.getHeapSpaceStatistics().find((s) => s.space_name === 'new_space').space_used_size;
const res = [];
for (let w = 0; w < 10; w++) {
  globalThis.gc();
  const a = ns();
  for (let f = 0; f < 60; f++) frame(2000 + w * 60 + f);
  const b = ns();
  res.push(b - a);
}
console.log(JSON.stringify({ materials: mats.length, typedArraysIn600Frames: counts.typed - t0, newSpaceBytesPer60Frames: res, perFrameMedian: res.slice().sort((x, y) => x - y)[5] / 60 }));

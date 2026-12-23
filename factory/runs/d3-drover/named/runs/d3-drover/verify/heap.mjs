import { CFG, D, dev, game, demo, cam, sit, run, out } from './_device.mjs';
import v8 from 'node:v8';
for (let s = 0; s < 6; s++) if (CFG.all) sit(s, 1.67, 'slim');
const DT = 1 / 60;
const used = () => v8.getHeapStatistics().used_heap_size;
const meas = (label, st, n = 600) => {
  dev.st = st; const f = () => D.update(DT, cam);
  const runs = [];
  for (let k = 0; k < 6; k++) { if (globalThis.gc) gc(); const a = used(), t = performance.now(); for (let i = 0; i < n; i++) f(); runs.push([+((used() - a) / n).toFixed(1), +((performance.now() - t) / n).toFixed(4)]); }
  out[label] = runs;
};
meas('st', demo.st); meas('st2', demo.st2); meas('st again', demo.st);
const flips = []; for (let k = 0; k < 6; k++) { gc(); const a = used(); for (let i = 0; i < 600; i++) { if (i % 90 === 89) { dev.st = dev.st === demo.st ? demo.st2 : demo.st; dev.pw = dev.pw > 0.5 ? 0.1 : 0.9; } D.update(DT, cam); } flips.push(+((used() - a) / 600).toFixed(1)); }
out.flips = flips;
console.log(JSON.stringify(out));

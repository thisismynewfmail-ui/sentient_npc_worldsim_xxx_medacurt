import { THREE, D, dev, sit, run } from './_device.mjs';
sit(0, 1.67, 'slim'); run('endure', 0, 0, 5); const v = dev.vis, base = D.S.g.belFluid.attributes.aT.array.slice(), P = v.juice.attributes.position, ix = v.juice.index, per = P.count / 5;
console.error('verts a flask', per, 'the code takes', v.hole.n0, '..', v.hole.n1, 'aT of flask 0:', [...new Set([...base.slice(0, per)].map((x) => +x.toFixed(3)))].join(' '));
dev.st = { ...dev.st, wv: 1, pr: 1, fl: 0.9, punct: 1 }; const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
for (const n of [20, 100, 100, 100, 200, 400]) { run('endure', 0, 0, n); const t = v.juice.attributes.aT.array, L = v.fluid.uLevel + 0.012; let lo = [9, -9], hi = [9, -9], area = 0, all = 0;
  const rows = new Array(20).fill(0);
  for (let i = 0; i < ix.count; i += 3) { const q = [ix.getX(i), ix.getX(i + 1), ix.getX(i + 2)]; if (q[0] >= per) continue; const p = q.map((k) => new THREE.Vector3().fromBufferAttribute(P, k)); const ar = b.copy(p[1]).sub(p[0]).cross(c.copy(p[2]).sub(p[0])).length() / 2; const N = 12; for (let r = 0; r <= N; r++) for (let s = 0; r + s <= N; s++) { const w = [1 - (r + s) / N, r / N, s / N], T = w.reduce((x, y, k) => x + y * t[q[k]], 0), y = w.reduce((x, z, k) => x + z * p[k].y, 0); all += ar; if (T <= L) { area += ar; rows[Math.min(19, Math.floor((y - 0.97) / 0.29 * 20))] = 1; } } }
  console.error('crack', v.s.crack.toFixed(2), 'fluid drawn', (100 * area / all).toFixed(1) + ' % of the flask; by height foot..lip', rows.map((x) => (x ? '#' : '.')).join('')); }
console.log('{}');

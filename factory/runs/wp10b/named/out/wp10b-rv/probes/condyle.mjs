// usage: node condyle.mjs <stage>  (a copy of web/ whose 'three' import points at web/lib/three.module.min.js; stages/trunk is one)
// does longBone's head show "a pair of condyles, a notch between its two knobs"? The head's outline seen from the side, for
// every view round it: one peak = one dome, two peaks with a dip between = two knobs. (rays against the real triangles)
import { pathToFileURL } from 'node:url';
const root = process.argv[2];
const B = await import(pathToFileURL(root + '/js/hollow/biomech.js').href);
function top(g, dir, s, half) {      // the highest point of the outline at lateral offset s, seen along the horizontal direction `dir`
  const p = g.attributes.position.array, ix = g.index.array, lx = -dir[1], lz = dir[0]; let best = -1e9;
  for (let i = 0; i < ix.length; i += 3) {
    const v = [0, 1, 2].map((k) => { const j = ix[i + k] * 3; return [p[j] * lx + p[j + 2] * lz, p[j + 1]]; });
    for (let k = 0; k < 3; k++) { const a = v[k], b = v[(k + 1) % 3]; if ((a[0] - s) * (b[0] - s) <= 0 && Math.abs(a[0] - b[0]) > 1e-9) { const t = (s - a[0]) / (b[0] - a[0]); best = Math.max(best, a[1] + t * (b[1] - a[1])); } }
  }
  return best;
}
let views = 0, two = 0, worst = 0;
for (let seed = 1; seed <= 40; seed++) for (const q of [1, 0.45]) {
  const g = B.longBone([0, 0, 0], [0, 0.75, 0], { r: 0.035, seed, q }), R = 0.035 * 1.7;
  for (let k = 0; k < 12; k++) {
    const an = k * Math.PI / 12, dir = [Math.cos(an), Math.sin(an)], h = [];
    for (let j = -16; j <= 16; j++) h.push(top(g, dir, j / 16 * R * 0.9));
    let dip = 0;                       // the deepest valley that has higher ground on both sides
    for (let j = 1; j < h.length - 1; j++) dip = Math.max(dip, Math.min(Math.max(...h.slice(0, j)), Math.max(...h.slice(j + 1))) - h[j]);
    views++; worst = Math.max(worst, dip / R); if (dip > 0.1 * R) two++;
  }
}
console.log(root.split('/').pop(), 'views', views, '| views whose outline shows two knobs (dip > 10 % of the head radius):', two, '| deepest dip', (worst * 100).toFixed(1) + ' % of the radius');

// probe.mjs --hv <dir> --halls a,b : what halls_core.js reads of some halls (bays, doors, profile), the runs near them, without a picture
import fs from 'node:fs';
import path from 'node:path';
import { openClient } from '/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/tools/client.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const web = process.env.WEB, data = JSON.parse(fs.readFileSync(path.join(A.hv, 'data.json'), 'utf8'));
const C = await openClient({ web, place: path.join(A.hv, 'world.bin'), data, w: 64, h: 36 });
const K = await import('file://' + web + '/js/hollow/halls_core.js'), P = [...C.game.hollow.plans.values()][0], CP = C.game.hollow.decks.list[0];
const F = K.hiveFrame(CP), T = K.classTable(C.reg.blocks), c = F.toWorld([30, -12, 30]); C.load(c[0], c[2], 9, 0);
const r1 = (v) => Math.round(v * 100) / 100;
for (const id of String(A.halls).split(',')) for (const rec of CP.halls.filter((h) => h.id === id || (id.endsWith('*') && h.id.startsWith(id.slice(0, -1))))) {
  const box = F.box(rec.box), cells = new K.Cells(C.world, T, F, box, 3); for (const _ of cells.read()); const h = K.shapeHall(rec, cells, box);
  console.log(id, rec.id, rec.kind, 'box', box.join(','), 'axis', h.axis, 'round', h.round, 'feet', h.feet, 'top', h.top, 'pitch', h.pitch, 'u', r1(h.u0), r1(h.u1), 's', r1(h.s0), r1(h.s1));
  console.log('  bays', h.bays.map((b) => (b.a !== undefined ? r1(b.a * 57.2958) + 'deg' : r1(b.s))).join(' '));
  console.log('  doors', h.doors.map((d) => d.side + (d.a !== undefined ? '@' + r1(d.a * 57.3) + 'deg half' + r1(d.half * 57.3) : '[' + r1(d.a0) + ',' + r1(d.a1) + ']') + ' y' + d.y0 + '..' + d.y1).join('  '));
  console.log('  prof', h.prof.join(' '));
}
const D = await import('file://' + web + '/js/hollow/conduits.js'); const L = {};
for (const r of CP.runs) { const d = D.densePath(r.pts); if (d) { (L[r.type] || (L[r.type] = [0, 0]))[0]++; L[r.type][1] += d.len; } }
console.log('runs', Object.entries(L).map(([k, v]) => k + ' ' + v[0] + 'x ' + Math.round(v[1]) + 'm').join(', '));
for (const r of CP.runs.filter((q) => q.type === 'trachea' || q.type === 'nerve')) console.log(' ', r.type, r.id, r.r, r.pts.map((p) => F.toLocal(p).map(r1).join(',')).join(' > '));
process.exit(0);

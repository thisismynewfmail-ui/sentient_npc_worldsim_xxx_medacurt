import { lab, args } from './lab.mjs';
const A = args(), L = await lab(A.world, {}), { hiveFrame, Cells, classTable, shapeHall } = await import(process.env.WEB + '/js/hollow/halls_core.js');
const F = hiveFrame(L.P), T = classTable(L.blocks);
console.log('surf', L.P.surf, 'rot', L.P.rot, 'halls', L.P.halls.length, 'wells', L.P.wells.map((w) => w.id).join(' '));
for (const r of L.P.halls) {
  const b = F.box(r.box), c = new Cells(L.world, T, F, b, 3); for (const _ of c.read());
  const h = shapeHall(r, c, b), kinds = {}; for (const d of c.dev) { const n = L.blocks.find((q) => q.id === d[3]).name.replace('hollow_', 'h_'); if (d[0] >= b[0] && d[0] <= b[3] && d[2] >= b[2] && d[2] <= b[5] && d[1] >= b[1] && d[1] <= b[4]) kinds[n] = (kinds[n] || 0) + 1; }
  console.log(r.id.padEnd(18), 'd' + r.deck, (r.kind || '').padEnd(9), JSON.stringify(b), h.axis, 'w' + h.wide + ' l' + h.len + ' top' + (h.topSide - h.feet) + '/' + (h.topMid - h.feet), 'bays' + h.bays.length + ' p' + h.pitch, 'doors ' + h.doors.map((d) => d.side + ':' + d.w.toFixed(0) + 'x' + (d.y1 - d.y0) + '@' + ((d.a0 + d.a1) / 2).toFixed(1)).join(' '), A.k ? JSON.stringify(kinds) : '');
}
process.exit(0);

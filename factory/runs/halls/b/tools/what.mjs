// what stands in every hall: its size, its machines (kind, place across/along, how high), its rails. node what.mjs --world <data> [--rails f]
import { args, lab, mod } from './lab.mjs';
const A = args(), L = await lab(A.world, { rails: A.rails }), { Builder } = await mod('hollow/halls_core.js'), P = Builder.prototype, w0 = P.within; let cur = null;
P.within = function (h) { cur = this; return w0.call(this, h); };
for (const h of L.all()) { if (h.way) continue; if (A.only && !String(A.only).split(',').includes(h.id)) continue; cur = null; L.build(h.id); const B = cur, H = B && B.h; if (!H) { console.log(h.id, 'nothing'); continue; }
  const by = {}; for (const d of H.devs || []) { const q = B.own([d[0] + 0.5, d[1], d[2] + 0.5]); (by[d[3]] = by[d[3]] || []).push([q[0] - (H.round ? 0 : H.um), d[1] - H.feet, H.round ? q[2] : q[2] - H.s0].map((v) => +v.toFixed(1)).join('/')); }
  console.log(h.id.padEnd(16), H.round ? `round r ${H.r.toFixed(1)}` : `w ${H.wide} l ${H.len} pitch ${H.pitch} bays ${H.bays.length}`, 'top', H.round ? '' : (H.topSide - H.feet), H.topMid - H.feet, 'doors', H.doors.map((d) => d.side + ':' + (((d.a0 + d.a1) / 2) - (d.side && d.side[0] === 'u' ? H.s0 : H.um)).toFixed(1) + 'w' + d.w + 'h' + (d.y1 - H.feet)).join(' '), '| lift', H.lift, 'ways', (H.ways || []).map((w) => w.m).join(), '|', Object.entries(by).map(([k, v]) => k + ' ' + (v.length > 4 ? v.slice(0, 3).join(' ') + ' ..' + v.length : v.join(' '))).join(' ; ')); }
process.exit(0);

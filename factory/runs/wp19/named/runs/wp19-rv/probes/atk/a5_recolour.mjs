// A5: how often the crowd figure's garments are drawn in another colour than her clothes (farFromSkin), over the real outfits,
// and how far; never nearer than GARMENT_MIN to her skin
import fs from 'node:fs';
const [R, , DATA] = process.argv.slice(2);
const ST = await import(R + '/js/hollow/standins.js');
const d = JSON.parse(fs.readFileSync(DATA, 'utf8'));
const cd = (a, b) => Math.abs(((a >> 16) & 255) - ((b >> 16) & 255)) + Math.abs(((a >> 8) & 255) - ((b >> 8) & 255)) + Math.abs((a & 255) - (b & 255));
const hex = (c) => '#' + c.toString(16).padStart(6, '0');
const by = {};
for (const p of d.people) {
  const L = ST.parseLook(p.look, null), c = ST.boxColours(L, false, null, 0);
  const g = by[p.set] || (by[p.set] = { n: 0, top: 0, bot: 0, any: 0, dmax: 0, dsum: 0, dn: 0, ex: [] });
  g.n++;
  const t = c[3 * 4], b = c[5 * 4], dt = cd(t, L.top), db = cd(b, L.bot);
  if (dt) g.top++; if (db) g.bot++; if (dt || db) g.any++;
  for (const x of [dt, db]) if (x) { g.dn++; g.dsum += x; g.dmax = Math.max(g.dmax, x); }
  if (dt > 150 && g.ex.length < 3) g.ex.push(`skin ${hex(L.skin)} top ${hex(L.top)} drawn ${hex(t)}`);
}
for (const k of Object.keys(by).sort()) { const g = by[k]; console.log(k.padEnd(14), `n ${g.n}  top recoloured ${g.top}  bottom ${g.bot}  either ${(100 * g.any / g.n).toFixed(1)} %  mean step ${(g.dsum / Math.max(1, g.dn)).toFixed(0)} max ${g.dmax}  ${g.ex.join('; ')}`); }

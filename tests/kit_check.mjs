// Every kit piece built in Node, in every variant that differs, joined in every way it joins, running and still (tests/test_kit.py).
// Reads {defs, tables} (sentient/world/kit.py) on stdin; prints what is wrong, the textures used and how heavy each kind is.
import { readFileSync } from 'node:fs';
const { defs, tables } = JSON.parse(readFileSync(0, 'utf8'));
const K = await import('../web/js/kit/index.js');
const { hasPainter } = await import('../web/js/textures.js');
K.setTables(tables);
const bad = [], tex = new Set(), heavy = {}, warn = console.warn;
console.warn = (...a) => { bad.push(['throws', a.map(String).join(' ').slice(0, 220)]); };
const seen = new Set(), WIDE = new Set(['mill_sails', 'beacon_lens', 'tower_clock', 'great_clock']);          // (a mill's sails, a lighthouse's beam)
const COUNT = { style: 61, mat: tables.mats.length, color: tables.dyes.length, food: tables.foods.length, drink: tables.drinks.length, goods: tables.goods.length, pic: tables.pics.length, trade: tables.trades.length, book: tables.books.length, load: tables.loads.length, letter: tables.letters.length };
for (const d of defs) {
  if (d.kind.endsWith('_off')) continue;
  if (!K.hasKind(d.kind)) { bad.push(['no model', d.kind]); continue; }
  const conns = new Set([0]);
  if (d.conn.includes('x')) for (const c of [1, 2, 3]) conns.add(c);
  if (d.conn.includes('z')) for (const c of [4, 8, 12, 5, 10, 15]) conns.add(c);
  if (d.conn.includes('y')) for (const c of [16, 32, 48]) conns.add(c);
  let mx = 0, sum = 0, n = 0;
  for (let v = 0; v < COUNT[d.vt]; v++) for (const conn of conns) for (const on of d.pair ? [true, false] : [true]) {
    if (conn && v % 7 !== 1 && v % 7 !== 4) continue;
    const k = K.buildKit(d.kind, v, conn, on, 0, d.vt);
    const q = k.quads.length; mx = Math.max(mx, q); sum += q; n++;
    if (!q && !(d.kind === 'cable_run')) bad.push(['empty', `${d.kind} v${v} c${conn} on${on}`]);
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const f of k.quads) {
      tex.add(f.tex);
      const [a, b, c, e] = f.c;
      const flat = [a, b, c, e].flat();
      if (flat.some((x) => !Number.isFinite(x)) || f.n.some((x) => !Number.isFinite(x)) || f.uv.flat().some((x) => !Number.isFinite(x))) { bad.push(['not a number', `${d.kind} v${v}`]); break; }
      for (const p of f.c) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], p[i]); hi[i] = Math.max(hi[i], p[i]); }
      const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], w2 = [e[0] - a[0], e[1] - a[1], e[2] - a[2]];
      const X = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
      const n1 = X(u, w), n2 = X(w, w2), nn = [n1[0] + n2[0], n1[1] + n2[1], n1[2] + n2[2]], l = Math.hypot(...nn);
      const dot = (nn[0] * f.n[0] + nn[1] * f.n[1] + nn[2] * f.n[2]) / (l || 1);
      if (!f.two && l > 1e-4 && dot < 0.35) { const s = `${d.kind} ${dot < 0 ? 'inside out' : 'normal off'} ${dot.toFixed(2)} tex ${f.tex}`; if (!seen.has(s)) { seen.add(s); bad.push(['face', `${s} v${v} c${conn} ${JSON.stringify(f.c.map((p) => p.map((x) => +x.toFixed(1))))} n ${f.n.map((x) => x.toFixed(2))}`]); } }
      if (l <= 1e-4 && f.c.length) { const s = `${d.kind} flat`; if (!seen.has(s)) { seen.add(s); bad.push(['no area', `${s} v${v} ${JSON.stringify(f.c)}`]); } }
      if (Math.max(...f.col) > 255.01 || Math.min(...f.col) < 0 || f.col.some((x) => !Number.isFinite(x))) bad.push(['colour', `${d.kind} v${v} ${f.tex} ${f.col}`]);
    }
    const top = d.tall ? 40 : 26;
    if (!WIDE.has(d.kind)) if (lo[0] < -13 || hi[0] > 29 || lo[2] < -13 || hi[2] > 29 || lo[1] < -17 || hi[1] > top + 0.01) { const s = `${d.kind} reach`; if (!seen.has(s)) { seen.add(s); bad.push(['reach', `${d.kind} v${v} c${conn} ${lo.map((x) => x.toFixed(1))} .. ${hi.map((x) => x.toFixed(1))}`]); } }
  }
  heavy[d.kind] = [mx, Math.round(sum / Math.max(1, n))];
  for (const f of [0, 1, 2, 3]) K.bakeKit(K.buildKit(d.kind, 1, 0, true, 0, d.vt), f, d.mount);
}
console.warn = warn;
process.stdout.write(JSON.stringify({ bad, tex: [...tex].sort(), heavy, unpainted: [...tex].filter((t) => !hasPainter(t)) }));

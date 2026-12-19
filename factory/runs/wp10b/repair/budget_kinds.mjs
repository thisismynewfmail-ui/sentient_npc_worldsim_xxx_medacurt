// WP-10b repair: the parts CLIENT section 6 names for the kinds built of the changed generators - triangles near (q 1) and
// far (q 0.45), WP-10 (8214747) | WP-10b as verified (13c5d8d) | repaired - against the kind's L0 budget (table 6.0).
// usage: node budget_kinds.mjs <stage_base> <stage_verified> <stage_new>
import { pathToFileURL } from 'node:url';
const dirs = process.argv.slice(2);
const libs = [];
for (const d of dirs) libs.push(await import(pathToFileURL(`${d}/js/hollow/biomech.js`).href));
const tri = (g) => (g ? (g.index ? g.index.count / 3 : g.attributes.position.count / 3) : 0);
const vtx = (g) => (g ? g.attributes.position.count : 0);
const parts = (x) => (Array.isArray(x) ? x : [x]).filter(Boolean);
const seat = (B, t, q, n = 1) => { const s = B.seatGeo(t, { q }); return parts([s.frame, s.pad, s.back, s.backPad]).map((g) => ({ g, n })); };
const one = (g, n = 1) => [{ g, n }];
const KINDS = [
  ['6.12 lung (hero, 30k)', 30000, (B, q) => [...one(B.ribCage({ h: 7.8, w: 4.8, d: 4.0, n: 9, open: 0, r0: 0.11, r1: 0.05, q })), ...seat(B, 'deep', q, 6)], 'the cage (ribCage h 7.8, w 4.8, d 4, n 9) + 6 deep thrones'],
  ['6.17 bloom (standard, 9k)', 9000, (B, q) => [...one(B.ribCage({ h: 2.2, w: 0.9, d: 0.5, n: 8, open: Math.PI, flare: 0.35, axis: 'z', q })), ...one(B.vertebralArch(B.pathArc([0, 0, 0], 1.2, 0, Math.PI, 12, 'x').map((p) => [0, 2.6 + p[1] * 0.3, p[2]]), { q }))], 'the trough (ribCage axis z) + the canopy (vertebralArch, 2.4 m arch)'],
  ['6.21 lattice (hero, 16k)', 16000, (B, q) => seat(B, 'throne', q, 6), 'six thrones (seatGeo throne)'],
  ['6.33 ganglion (standard, 9k)', 9000, (B, q) => seat(B, 'seatN', q, 1), 'the seat (seatGeo seatN)'],
  ['6.6 lavage (hero, 20k)', 20000, (B, q) => one(B.ribArch(2.4, 3.0, 0.5, { q }), 8), 'eight ribArch (2.4, 3.0, 0.5)'],
  ['6.19 arbour (standard, 10k)', 10000, (B, q) => [...one(B.ribArch(1.8, 2.4, 2.2, { q, n: 4 })), ...seat(B, 'board', q, 1)], 'the arbour (ribArch 1.8, 2.4, 2.2, 4 ribs) + the board'],
  ['6.25 galley (hero, 20k)', 20000, (B, q) => [...one(B.ribArch(5.2, 4.2, 6, { q, n: 7 })), ...one(B.seatRow('bench', 4, 1.05, { q }).frame, 2), ...one(B.seatRow('bench', 4, 1.05, { q }).pad, 2)], '7 hull ribs (ribArch 5.2, 4.2, 6) + 2 x 4 benches'],
  ['6.28 somnarium (row, 8k)', 8000, (B, q) => [...one(B.ribArch(4.6, 2.6, 3.2, { q, n: 3 })), ...one(B.seatRow('bed', 4, 1.05, { q }).frame), ...one(B.seatRow('bed', 4, 1.05, { q }).pad)], '3 canopy arches (ribArch 4.6, 2.6) + 4 beds'],
  ['6.1 carousel (hero, 28k)', 28000, (B, q) => one(B.vertebralArch([[0, 0, 0], [0, 2.6, 0], [0, 5.2, 0]], { pitch: 0.2, scale: () => 1.6, q })), 'the column (vertebralArch 5.2 m, pitch 0.2, scale 1.6)'],
  ['6.18 orchard (hero, 14k)', 14000, (B, q) => [...one(B.vertebralArch([[0, 0, 0], [0.2, 2.2, 0.1], [0, 4.3, 0]], { pitch: 0.22, scale: (t) => 2.2 - t, q })), ...one(B.vertebralArch([[0, 2.4, 0], [0.7, 2.9, 0], [1.3, 2.4, 0]], { pitch: 0.22, scale: () => 1.2, q }), 6), ...seat(B, 'couch', q, 6)], 'the trunk + 6 boughs (vertebralArch) + 6 couches'],
];
const rows = [];
for (const [name, budget, f, what] of KINDS) {
  const r = { name, budget, what, cols: [] };
  for (const B of libs) {
    const c = {};
    for (const [lab, q] of [['near', 1], ['far', 0.45]]) { let t = 0, v = 0; for (const { g, n } of f(B, q)) { t += tri(g) * n; v += vtx(g) * n; } c[lab] = Math.round(t); c[lab + 'V'] = v; }
    r.cols.push(c);
  }
  rows.push(r);
}
console.log('| kind (tier, L0 budget) | the parts this package changed, as the design names them | WP-10 near / far | WP-10b as verified | repaired | repaired near as % of L0 |');
console.log('|---|---|---|---|---|---|');
for (const r of rows) console.log(`| ${r.name} | ${r.what} | ${r.cols[0].near} / ${r.cols[0].far} | ${r.cols[1].near} / ${r.cols[1].far} | ${r.cols[2].near} / ${r.cols[2].far} | ${Math.round(100 * r.cols[2].near / r.budget)} % |`);
console.log(JSON.stringify(rows.map((r) => [r.name, r.cols.map((c) => [c.near, c.far, c.nearV, c.farV])])));

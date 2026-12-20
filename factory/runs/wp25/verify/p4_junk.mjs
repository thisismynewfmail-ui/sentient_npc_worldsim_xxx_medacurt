// WP-25 verifier probe 4: a plan whose numbers are finite but wild (a run's point a million metres off, a huge extent):
// what cleanPlan lets through and what the living hall's first build step costs.
const ROOT = process.argv[2];
await import(ROOT + '/three_plain.mjs');
const DK = await import(ROOT + '/js/hollow/decks.js');
const CD = await import(ROOT + '/js/hollow/conduits.js');
const out = {};
for (const far of [1e4, 1e5, 1e6]) {
  const m = { t: 'hollow', kind: 'plan', hive: 'x', gen: 2, ext: [0, 0, 80, 80], surf: 100, decks: [{ id: 1, y0: 86, y1: 96 }],
    runs: [{ id: 'r', type: 'haem', deck: 1, r: 0.2, pts: [[10.5, 90, 10.5], [10.5 + far, 90, 10.5]] }] };
  const P = DK.cleanPlan(m);
  const t0 = performance.now();
  let n = null, err = null;
  try { const D = CD.densePath(P.runs[0].pts); n = D ? D.n : null; } catch (e) { err = String(e).slice(0, 120); }
  out['far ' + far] = { kept: P.runs.length, densePoints: n, ms: +(performance.now() - t0).toFixed(1), err };
}
console.log(JSON.stringify(out, null, 1));

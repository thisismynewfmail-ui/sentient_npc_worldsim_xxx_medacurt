// WP-25 verifier probe 3: legPath (a pending move's walk) on a REAL plan's deck: the rooms of deck 2 carved out of rock
// (their boxes air, a floor under them), legs between halls far apart - the time one leg's path takes (it is made in the
// frame, when her leg changes) and how many cells the search reads.
const ROOT = process.argv[2];
const fs = await import('node:fs');
await import(ROOT + '/three_plain.mjs');
const CD = await import(ROOT + '/js/hollow/conduits.js');
const out = {};
for (const f of process.argv.slice(3)) {
  const J = JSON.parse(fs.readFileSync(f, 'utf8'));
  const P = J.plan, d2 = P.decks.find((d) => d.id === 2), y0 = d2.y0;
  const rooms = P.halls.filter((h) => h.deck === 2 && h.box[1] <= y0 + 1 && h.box[4] >= y0 + 1);
  const [ex0, ez0, ex1, ez1] = P.ext, W = ex1 - ex0 + 1, H = ez1 - ez0 + 1;
  const air = new Uint8Array(W * H);
  for (const h of rooms) for (let x = h.box[0]; x <= h.box[3]; x++) for (let z = h.box[2]; z <= h.box[5]; z++) if (x >= ex0 && x <= ex1 && z >= ez0 && z <= ez1) air[(z - ez0) * W + (x - ex0)] = 1;
  let reads = 0;
  const world = { get(x, y, z) { reads++; if (x < ex0 || x > ex1 || z < ez0 || z > ez1) return 1; const a = air[(z - ez0) * W + (x - ex0)]; if (y === y0 - 1) return 1; if (y >= y0 && y <= y0 + 2) return a ? 0 : 1; return 1; } };
  const halls = rooms.filter((h) => h.kind === 'hall' || h.kind === 'landing' || h.kind === 'quarters');
  const mid = (h) => [Math.floor((h.box[0] + h.box[3]) / 2) + 0.5, y0, Math.floor((h.box[2] + h.box[5]) / 2) + 0.5];
  const legs = [];
  for (const a of halls) for (const b of halls) if (a !== b) legs.push([a, b]);
  const res = [];
  for (const [a, b] of legs) {
    reads = 0;
    const t0 = performance.now();
    const p = CD.legPath(world, { a: mid(a), b: mid(b), t0: 0, t1: 60 });
    const ms = performance.now() - t0;
    const straight = Math.hypot(mid(b)[0] - mid(a)[0], mid(b)[2] - mid(a)[2]);
    res.push({ from: a.id, to: b.id, ms: +ms.toFixed(2), reads, n: p.n, len: +p.len.toFixed(1), straight: +straight.toFixed(1) });
  }
  res.sort((x, y) => y.ms - x.ms);
  out[f.split('/').pop()] = { legs: res.length, worst: res.slice(0, 6), straightFallbacks: res.filter((r) => r.n === 2 && r.len > 0).length, medianMs: res[Math.floor(res.length / 2)].ms };
}
console.log(JSON.stringify(out, null, 1));

// WP-25 verifier probe 6: the trachea graph's links at each run's ends on a REAL plan (which run each end is joined to).
const ROOT = process.argv[2];
const fs = await import('node:fs');
await import(ROOT + '/three_plain.mjs');
const CD = await import(ROOT + '/js/hollow/conduits.js');
const DK = await import(ROOT + '/js/hollow/decks.js');
const J = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const P = DK.cleanPlan(J.plan);
// a net as tripPath needs it: runs with their dense paths
const runs = P.runs.filter((r) => r.type === 'trachea').map((r) => ({ id: r.id, type: r.type, D: CD.densePath(r.pts) }));
const net = { runs, P };
CD.tripPath(net, P.stations[0].dev, P.stations[0].dev);         // (builds net.graph)
const G = net.graph, runOf = (i) => { let k = 0; while (k + 1 < G.base.length && G.base[k + 1] <= i) k++; return G.runs[k].id; };
const out = [];
G.runs.forEach((r, k) => { for (const e of [0, r.D.n - 1]) { const a = G.base[k] + e; const links = []; for (let j = 0; j < G.adj[a].length; j += 2) { const b = G.adj[a][j]; if (runOf(b) !== r.id) links.push(runOf(b) + '#' + (b - G.base[G.runs.findIndex((x) => x.id === runOf(b))]) + ' (' + G.adj[a][j + 1].toFixed(2) + ' m)'); } out.push(r.id + (e ? ' last' : ' first') + ' -> ' + (links.join(', ') || 'nothing')); } });
console.log(JSON.stringify(out, null, 1));

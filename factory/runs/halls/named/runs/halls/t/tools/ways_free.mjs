// what stands in the racks' own way: every rail of a plan's `ways` outside the rock, its swept room tried against the voxels (each block's
// own drawn boxes) and against what the client draws there (devices' bodies, plates, pipes, the capsules' line, tanks, doors)
//   node ways_free.mjs <judge.mjs> <web> <data folder>...
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href), S = J.stage(process.argv[3]), WHY = ['', 'part', 'body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque', 'head', 'bay', 'sight', 'pipe', 'way'];
const ROOM = { rack: [0.5, 2.15, 0.45], rope: [0.4, 1.6, 0.45], belt: [0.45, 0.5, 0.5] };
try {
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js');
  for (const d of process.argv.slice(4)) {
    const D = J.load(d); M.shapes.setup(D.reg.blocks);
    const ways = D.meta.plan.ways || [], K = new J.Keep(M, D), T = M.shapes.T;
    for (const [i, L] of K.S) { const q = L.filter((s) => WHY[s.w] !== 'way'); if (q.length) K.S.set(i, q); else { K.S.delete(i); K.F[i] &= ~8; } }
    const block = (x, y, z) => { const c = D.chunks.get((x >> 4) + ',' + (z >> 4)), i = (((x & 15) << 4) | (z & 15)) * 128 + y; return c && y >= 0 && y < 128 ? [c.ids[i], c.meta[i]] : [0, 0]; };
    const inBlock = (x, y, z) => { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), [id, m] = block(X, Y, Z); if (!id) return null; for (const b of M.shapes.visualBoxes(id, m, () => 0) || [[0, 0, 0, 1, 1, 1]]) if (x - X > b[0] && x - X < b[3] && y - Y > b[1] && y - Y < b[4] && z - Z > b[2] && z - Z < b[5]) return T.name[id]; return null; };
    console.log(`== ${D.meta.size} ${D.meta.doctrine} ${D.meta.seed}: ${ways.length} ways`);
    for (const w of ways) {
      const r = ROOM[w.m || 'rack'], hits = {}; if (!r) continue;
      const L = J.rail(w.pts, !!w.loop), rock = (s) => (w.rock || []).some(([a, b]) => s > a - 0.02 && s < b + 0.02); let low = 99, lowAt = null;
      for (let i = 1; i < L.length; i++) {
        const a = L[i - 1], b = L[i], l = b[3] - a[3], n = Math.max(1, Math.ceil(l / 0.12)), h = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, ox = -(b[2] - a[2]) / h, oz = (b[0] - a[0]) / h;
        for (let k = 0; k < n; k++) {
          const f = (k + 0.5) / n, s = a[3] + l * f; if (rock(s)) continue;
          const c = [0, 1, 2].map((j) => a[j] + (b[j] - a[j]) * f);
          for (const u of [-1, -0.5, 0, 0.5, 1]) for (let y = -r[1]; y <= r[2] + 1e-9; y += (r[1] + r[2]) / 16) {
            const p = [c[0] + ox * u * (r[0] - 0.005), c[1] + y * 0.998, c[2] + oz * u * (r[0] - 0.005)], q = inBlock(...p) || (() => { const v = K.why(...p); return v && WHY[v] !== 'head' && WHY[v] !== 'sight' ? WHY[v] + ' ' + (K.at >= 0 ? K.names[K.at] : '') : null; })();
            if (q) { const e = (hits[q] = hits[q] || { s: [], y: [99, -99] }); e.s.push(s); const o = K.local(p); e.y = [Math.min(e.y[0], o[1]), Math.max(e.y[1], o[1])]; e.at = e.at || o.map((v) => +v.toFixed(1)); }
          }
          // the headroom under it: from its underside down to the first floor somebody stands on
          for (const u of [-1, 0, 1]) { const x = Math.floor(c[0] + ox * u * r[0]), z = Math.floor(c[2] + oz * u * r[0]), Y = c[1] - r[1]; for (let i4 = 0, W4 = D.keep.walk; i4 < W4.length; i4 += 4) if (W4[i4] === x && W4[i4 + 2] === z && W4[i4 + 3] < Y + 0.01 && Y - W4[i4 + 3] < low) { low = Y - W4[i4 + 3]; lowAt = K.local([x, W4[i4 + 3], z]).map((v) => +v.toFixed(1)); } }
        }
      }
      const spans = (v) => { v.sort((x, y) => x - y); const o = []; for (const s of v) { const e = o[o.length - 1]; if (e && s - e[1] < 0.6) e[1] = s; else o.push([s, s]); } return o.map((e) => e[0].toFixed(1) + (e[1] - e[0] > 0.2 ? '-' + e[1].toFixed(1) : '')).join(' '); };
      console.log(`  ${w.id}: ${L[L.length - 1][3].toFixed(1)} m, at least ${low.toFixed(2)} m over a floor (${lowAt})${Object.keys(hits).length ? '' : ', free'}`);
      for (const [k, e] of Object.entries(hits)) console.log(`      ${k}: at s ${spans(e.s)} (local y ${e.y.map((v) => v.toFixed(2)).join('..')}; first at ${e.at})`);
    }
  }
} finally { S.done(); }

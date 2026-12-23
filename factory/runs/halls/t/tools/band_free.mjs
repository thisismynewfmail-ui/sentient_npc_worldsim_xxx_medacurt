// is the band of the two rails free (transport.md 1.1: r 27.45 and 28.55 round (30, 30), rail at feet + 5.5, 0.50 m beside, 2.15 under, 0.45
// over)? Every block that is not air, by its own drawn boxes; then whatever else the judge knows of (devices, plates, pipes, tanks ...)
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href), S = J.stage(process.argv[3]), WHY = ['', 'part', 'body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque', 'head', 'bay', 'sight', 'pipe'];
const R0 = 27.45 - 0.5, R1 = 28.55 + 0.5, LO = 5.5 - 2.15, HI = 5.5 + 0.45;
const spans = (L) => { const o = []; for (const v of [...new Set(L)].sort((x, y) => x - y)) { const e = o[o.length - 1]; if (e && v - e[1] <= 2) e[1] = v; else o.push([v, v]); } return o.map((e) => (e[0] === e[1] ? e[0] : e.join('-'))).join(' '); };
try {
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js');
  for (const d of process.argv.slice(4)) {
    const D = J.load(d); M.shapes.setup(D.reg.blocks);
    const K = new J.Keep(M, D), T = M.shapes.T, block = (x, y, z) => { const c = D.chunks.get((x >> 4) + ',' + (z >> 4)), i = (((x & 15) << 4) | (z & 15)) * 128 + y; return c ? [c.ids[i], c.meta[i]] : [0, 0]; };
    for (const [i, L] of K.S) { const q = L.filter((s) => !s.h); if (q.length) K.S.set(i, q); else { K.S.delete(i); K.F[i] &= ~8; } }
    const mid = K.world([30, 0, 30]);
    for (const [deck, feet] of [[2, -25], [3, -36]]) {
      const y0 = K.world([0, feet, 0])[1], hits = {}; let cells = 0;
      const add = (k, deg, h, how) => { const q = (hits[k] = hits[k] || { deg: [], lo: 99, hi: -99, in: 0 }); q.deg.push(Math.round(deg)); q.lo = Math.min(q.lo, h[0]); q.hi = Math.max(q.hi, h[1]); q.in = Math.max(q.in, how); };
      for (let x = Math.floor(mid[0] - 31); x <= mid[0] + 31; x++) for (let z = Math.floor(mid[2] - 31); z <= mid[2] + 31; z++) for (let h = 3; h <= 5; h++) {
        const reach = (b) => {                       // (how far a box, in world metres, stands in the band across: 0 not at all)
          const nx = Math.max(b[0] - mid[0], 0, mid[0] - b[3]), nz = Math.max(b[2] - mid[2], 0, mid[2] - b[5]), fx = Math.max(mid[0] - b[0], b[3] - mid[0]), fz = Math.max(mid[2] - b[2], b[5] - mid[2]);
          return Math.min(R1 - Math.hypot(nx, nz), Math.hypot(fx, fz) - R0);
        };
        if (reach([x, 0, z, x + 1, 1, z + 1]) <= 0.01) continue;
        cells++;
        const [id, meta] = block(x, y0 + h, z); if (!id) continue;
        const B = M.shapes.visualBoxes(id, meta, () => 0) || [[0, 0, 0, 1, 1, 1]];
        for (const b of B) {
          const q = [x + b[0], h + b[1], z + b[2], x + b[3], h + b[4], z + b[5]], r = reach(q);
          if (r <= 0.01 || q[4] <= LO + 0.01 || q[1] >= HI - 0.01) continue;
          const l = K.local([(q[0] + q[3]) / 2, y0, (q[2] + q[5]) / 2]);
          add(T.name[id], (Math.atan2(l[2] - 30, l[0] - 30) * 180 / Math.PI + 360) % 360, [Math.max(LO, q[1]), Math.min(HI, q[4])], r);
        }
      }
      for (let a = 0; a < 1440; a++) for (let u = R0 + 0.02; u < R1; u += 0.1) for (let h = LO + 0.02; h < HI; h += 0.13) {
        const t = a * Math.PI / 720, w = K.why(...K.world([30 + Math.cos(t) * u, feet + h, 30 + Math.sin(t) * u]));
        if (w) add(WHY[w] + ' ' + (K.at >= 0 ? K.names[K.at] : ''), a / 4, [h, h], 0);
      }
      console.log(`${d.split('/').pop()}, deck ${deck}: ${cells} cells looked at; in the band: ${Object.keys(hits).length ? '' : 'nothing'}`);
      for (const [k, q] of Object.entries(hits)) console.log(`    ${k}: at ${spans(q.deg)} degrees, ${q.lo.toFixed(2)}..${q.hi.toFixed(2)} m over the feet${q.in ? ', at most ' + q.in.toFixed(2) + ' m into it' : ''}`);
    }
  }
} finally { S.done(); }

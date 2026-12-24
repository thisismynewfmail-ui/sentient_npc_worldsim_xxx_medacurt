// how much room is left between the racks' band (r 26.95..29.05, feet + 3.35..5.95) and the nearest drawn block, by its own boxes
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href), S = J.stage(process.argv[3]);
try {
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js');
  for (const d of process.argv.slice(4)) {
    const D = J.load(d); M.shapes.setup(D.reg.blocks); const K = new J.Keep(M, D), T = M.shapes.T, mid = K.world([30, 0, 30]);
    for (const [deck, feet] of [[2, -25], [3, -36]]) {
      const y0 = K.world([0, feet, 0])[1], best = { out: [9], in: [9], over: [9], under: [9] }; let gone = 0;
      for (let x = Math.floor(mid[0] - 33); x <= mid[0] + 33; x++) for (let z = Math.floor(mid[2] - 33); z <= mid[2] + 33; z++) for (let h = 0; h <= 8; h++) {
        const c = D.chunks.get((x >> 4) + ',' + (z >> 4)); if (!c) { gone++; continue; }
        const i = (((x & 15) << 4) | (z & 15)) * 128 + y0 + h, id = c.ids[i]; if (!id) continue;
        for (const b of M.shapes.visualBoxes(id, c.meta[i], () => 0) || [[0, 0, 0, 1, 1, 1]]) {
          const q = [x + b[0], h + b[1], z + b[2], x + b[3], h + b[4], z + b[5]];
          const nx = Math.max(q[0] - mid[0], 0, mid[0] - q[3]), nz = Math.max(q[2] - mid[2], 0, mid[2] - q[5]), near = Math.hypot(nx, nz), far = Math.hypot(Math.max(mid[0] - q[0], q[3] - mid[0]), Math.max(mid[2] - q[2], q[5] - mid[2]));
          const put = (k, v) => { if (v < best[k][0]) best[k] = [v, T.name[id] + ' at ' + K.local([x + 0.5, 0, z + 0.5]).filter((_, j) => j !== 1).map((v) => v.toFixed(1)).join(', ') + ' feet + ' + h]; };
          if (q[4] > 3.36 && q[1] < 5.94) { if (near >= 28) put('out', near - 29.05); else if (far <= 28) put('in', 26.95 - far); else put('in', -9); }
          if (near < 29.04 && far > 26.96) { if (q[1] >= 4.6) put('over', q[1] - 5.95); else put('under', 3.35 - q[4]); }
        }
      }
      console.log(`${d.split('/').pop()} deck ${deck}${gone ? ' (' + gone + ' cells without a chunk)' : ''}: ` + Object.entries(best).map(([k, v]) => `${k} ${v[0].toFixed(3)} m (${v[1]})`).join('; '));
    }
    console.log('   plate: ' + (K.S ? [...new Set([...K.S.values()].flat())].filter((s) => /plaque choir_crown by spoke_d2_n/.test(K.names[s.n] || '')).map((s) => JSON.stringify(s).slice(0, 300)).join(' ') : ''));
  }
} finally { S.done(); }

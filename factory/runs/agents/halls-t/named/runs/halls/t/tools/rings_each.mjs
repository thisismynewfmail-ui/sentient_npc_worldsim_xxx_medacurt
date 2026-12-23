// the share of each ring with rock in the racks' room, a hive at a time: as fixed on Dec 23, and lower and closer together
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href), S = J.stage(process.argv[3]);
try {
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js');
  for (const d of process.argv.slice(4)) {
    const D = J.load(d); M.shapes.setup(D.reg.blocks); const K = new J.Keep(M, D), out = [];
    for (const [h, r] of [[5.75, 28.85], [5.75, 27.15], [5.5, 28.85], [5.5, 27.15], [5.5, 28.55], [5.5, 27.45]]) for (const [deck, feet] of [[2, -25], [3, -36]]) {
      let bad = 0;
      for (let a = 0; a < 720; a++) {
        const t = a * Math.PI / 360; let hit = false;
        for (const u of [-0.55, -0.28, 0, 0.28, 0.55]) { for (let y = -2.15; y <= 0.451; y += 0.13) if (K.solid(...K.world([30 + Math.cos(t) * (r + u), feet + h + y - 1e-4, 30 + Math.sin(t) * (r + u)]).map(Math.floor))) { hit = true; break; } if (hit) break; }
        if (hit) bad++;
      }
      out.push(`+${h} r ${r} deck ${deck}: ${(bad / 7.2).toFixed(0)} %`);
    }
    console.log(d.split('/').pop() + ': ' + out.join(', '));
  }
} finally { S.done(); }

// what stands in the racks' room of the rails of each plan, before any architecture: rock, devices, pipes, the capsules' line, plates
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href), web = process.argv[3];
const S = J.stage(web);
try {
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js');
  for (const d of process.argv.slice(4)) {
    const D = J.load(d); M.shapes.setup(D.reg.blocks);
    const K = new J.Keep(M, D);
    console.log('== ' + d.split('/').pop() + ', rails from ' + K.rails.from);
    // (the same places without the rails, so that the other reasons show)
    for (const [i, L] of K.S) { const q = L.filter((s) => !s.h); if (q.length) K.S.set(i, q); else { K.S.delete(i); K.F[i] &= ~8; } }
    for (const w of K.lines) {
      const by = {}, spots = {}; let n = 0;
      for (let i = 1; i < w.L.length; i++) {
        const a = w.L[i - 1], b = w.L[i], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz) || 1, k = Math.max(1, Math.round(l / 0.25));
        for (let j = 0; j < k; j++) for (const u of [-0.53, -0.25, 0, 0.25, 0.53]) for (const y of [-2.13, -1.6, -1, -0.5, 0, 0.43]) {
          const t = (j + 0.5) / k, p = [a[0] + (b[0] - a[0]) * t - dz / l * u, a[1] + (b[1] - a[1]) * t + y, a[2] + (b[2] - a[2]) * t + dx / l * u];
          n++;
          const c = p.map(Math.floor), r = K.solid(...c) ? 'rock' : ['', 'part', 'body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque', 'head', 'bay', 'sight', 'pipe'][K.why(...p)];
          if (!r) continue;
          const who = r === 'rock' ? 'at height ' + y : r + ' ' + (K.at >= 0 ? K.names[K.at] : '');
          by[r] = (by[r] || 0) + 1; spots[who] = (spots[who] || 0) + 1;
        }
      }
      const top = Object.entries(spots).sort((p, q) => q[1] - p[1]).slice(0, 7).map(([k, v]) => k + ' ' + v).join('; ');
      console.log(`${w.id}: ${n} points, in the way: ${JSON.stringify(by)} - ${top}`);
    }
  }
} finally { S.done(); }

// at which height and radius a ring of racks is free of rock in every hive given: the share of the ring where rock stands in the racks' room
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href), web = process.argv[3];
const S = J.stage(web), KS = [];
try {
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js');
  for (const d of process.argv.slice(4)) { const D = J.load(d); M.shapes.setup(D.reg.blocks); KS.push([d.split('/').pop(), new J.Keep(M, D)]); }
} finally { S.done(); }
const HTS = [5.75, 5.55, 5.5, 5.4, 5.2, 5.0], RS = []; for (let r = 26.6; r <= 29.41; r += 0.1) RS.push(+r.toFixed(2));
for (const deck of [2, 3]) {
  console.log(`deck ${deck}: per cent of the ring with rock in the racks' room (the worst of ${KS.map((k) => k[0]).join(', ')})`);
  console.log('  r     ' + HTS.map((h) => ('+' + h.toFixed(2)).padStart(7)).join(''));
  for (const r of RS) {
    const row = HTS.map((h) => Math.max(...KS.map(([, K]) => {
      let bad = 0;
      for (let a = 0; a < 720; a++) {
        const t = a * Math.PI / 360; let hit = false;
        for (const u of [-0.55, -0.28, 0, 0.28, 0.55]) { for (let y = -2.15; y <= 0.451; y += 0.13) { const p = K.world([30 + Math.cos(t) * (r + u), { 2: -25, 3: -36 }[deck] + h + y - 1e-4, 30 + Math.sin(t) * (r + u)]); if (K.solid(...p.map(Math.floor))) { hit = true; break; } } if (hit) break; }
        if (hit) bad++;
      }
      return bad / 7.2;
    })));
    console.log('  ' + r.toFixed(2) + row.map((v) => v.toFixed(0).padStart(7)).join(''));
  }
}

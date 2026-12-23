// WP-25 verifier probe 7: the map's per-deck layer on a REAL plan - the stair runs drawn on each deck, their boxes and the
// place each label is written (map.js: x + w/2, y - 6 of the run's box): any two labels at the same place?
const ROOT = process.argv[2];
const fs = await import('node:fs');
const DK = await import(ROOT + '/js/hollow/decks.js');
const J = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const P = DK.cleanPlan(J.plan);
const out = {};
for (const d of [1, 2, 3]) {
  const L = DK.deckLayer(P, d);
  const lab = L.stairs.map((s) => ({ id: s.id, text: (s.to < d ? 'up to ' : 'down to ') + (s.to === 0 ? 'the surface' : DK.DECK_NAMES[s.to]), at: [(s.r[0] + s.r[2]) / 2, s.r[1]] }));
  const clash = [];
  for (let i = 0; i < lab.length; i++) for (let j = i + 1; j < lab.length; j++) if (Math.abs(lab[i].at[0] - lab[j].at[0]) < 6 && Math.abs(lab[i].at[1] - lab[j].at[1]) < 2) clash.push(lab[i].text + ' | ' + lab[j].text + ' @ ' + lab[i].at.join(','));
  out['deck ' + d] = { stairs: lab.map((l) => l.id + ': ' + l.text), clash };
}
console.log(JSON.stringify(out, null, 1));

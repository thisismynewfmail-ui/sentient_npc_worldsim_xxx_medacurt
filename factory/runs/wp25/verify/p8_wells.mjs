// WP-25 verifier probe 8: the devices CLIENT 3.7 sees across decks through a well (the column's organs, the carillon in
// the Bell-Well, the Drover's Ring under the Paddock's light-shaft, the Spark Gallery's spire): which well decks.js gives
// each on REAL plans (by its anchor's place; KIND.span is not read), and the anchor's distance across from each well box.
const ROOT = process.argv[2];
const fs = await import('node:fs');
const DK = await import(ROOT + '/js/hollow/decks.js');
const out = {};
for (const f of process.argv.slice(3)) {
  const J = JSON.parse(fs.readFileSync(f, 'utf8'));
  const D = new DK.Decks({ admin: { camOn: false } }, null);
  const P = D.onPlan(J.plan);
  const kinds = ['lung', 'inmost', 'palate', 'carillon', 'drover', 'ignition', 'galley', 'stepmill', 'censer'];
  out[f.split('/').pop()] = (J.devices || []).filter((d) => kinds.includes(d.kind)).map((d) => {
    const dev = { pos: d.a };
    const dist = P.wells.map((w) => w.id + ':' + DK.boxDistXZ(w.box, d.a[0] + 0.5, d.a[2] + 0.5).toFixed(1) + (d.a[1] >= w.box[1] - 1 && d.a[1] <= w.box[4] + 1 ? '' : '(y out)'));
    return d.kind + ' d' + d.deck + ' -> well ' + D.wellOf(dev) + '  [' + dist.join(' ') + ']';
  });
  out[f.split('/').pop() + ' wells'] = P.wells.map((w) => w.id + ' box ' + w.box.join(',') + ' decks ' + w.decks.join(''));
}
console.log(JSON.stringify(out, null, 1));

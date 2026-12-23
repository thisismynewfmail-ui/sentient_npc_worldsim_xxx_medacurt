// WP-25 verifier probe 9: CLIENT 3.7's named case on REAL plans - standing on the surface at the Paddock's grate (the
// light-shaft's top) the Drover's Ring below must be drawn; at the spire shaft's top the Spark Gallery's spire. Also which
// wells are seen and whether the device is visible.
const ROOT = process.argv[2];
const fs = await import('node:fs');
const DK = await import(ROOT + '/js/hollow/decks.js');
const out = {};
for (const f of process.argv.slice(3)) {
  const J = JSON.parse(fs.readFileSync(f, 'utf8'));
  const D = new DK.Decks({ admin: { camOn: false } }, null);
  const P = D.onPlan(J.plan);
  const cam = { position: { x: 0, y: 0, z: 0 } };
  const res = [];
  for (const [kind, wid] of [['drover', 'light'], ['ignition', 'spire'], ['carillon', 'bell'], ['lung', 'column']]) {
    const dv = (J.devices || []).find((d) => d.kind === kind), w = P.wells.find((x) => x.id === wid);
    if (!dv || !w) { res.push(kind + ': none'); continue; }
    // the camera on the surface at the shaft's top (2 m beside it), or for bell/column on the deck the well lists, 5 m off
    const onSurf = wid === 'light' || wid === 'spire';
    const x = w.box[3] + 2.5, z = (w.box[2] + w.box[5] + 1) / 2, y = onSurf ? P.surf + 1.62 : (wid === 'column' ? P.byDeck[2].y0 + 1.62 : P.byDeck[1].y0 + 1.62);
    cam.position.x = x; cam.position.y = y; cam.position.z = z; D.update(cam);
    const dev = { pos: dv.a };
    res.push(kind + ' (anchor y ' + dv.a[1] + ', deck ' + dv.deck + ') seen from ' + (onSurf ? 'the surface' : 'deck ' + D.deck) + ' beside the ' + wid + ' well: wells seen ' +
      P.wells.filter((q) => q.seen).map((q) => q.id).join('+') + ', its well ' + D.wellOf(dev) + ', visible ' + D.visible(dev));
  }
  out[f.split('/').pop()] = res;
}
console.log(JSON.stringify(out, null, 1));

// WP-25 verifier probe 1: the camera's deck after a stair climb on a REAL plan (hysteresis), standing and crouched.
const ROOT = process.argv[2];
const fs = await import('node:fs');
const DK = await import(ROOT + '/js/hollow/decks.js');
const files = process.argv.slice(3);
const out = {};
const EYE = 1.62, CROUCH = 1.27;
for (const f of files) {
  const J = JSON.parse(fs.readFileSync(f, 'utf8'));
  const game = { admin: { camOn: false } };
  const D = new DK.Decks(game, null);
  const P = D.onPlan(J.plan);
  const res = { decks: P.decks.map((d) => [d.id, d.y0, d.y1]), bound: P.bound, cases: [] };
  const cam = { position: { x: 0, y: 0, z: 0 } };
  const at = (x, y, z) => { cam.position.x = x; cam.position.y = y; cam.position.z = z; D.update(cam); return { deck: D.deck, see: [...D.see] }; };
  // a hall of a deck whose middle is far (> 8 m) from every portal box: the camera steps there after the climb
  const farHall = (deck) => P.halls.filter((h) => h.deck === deck && h.kind === 'hall').map((h) => ({ h, x: (h.box[0] + h.box[3] + 1) / 2, z: (h.box[2] + h.box[5] + 1) / 2 }))
    .find((q) => P.portals.every((p) => !DK.inBox(p.box, q.x, P.byDeck[deck].y0 + 1, q.z, 4, 4)));
  for (const [lo, hi] of [[2, 1], [3, 2]]) {
    const pt = P.portals.find((p) => (p.a === hi && p.b === lo) || (p.a === lo && p.b === hi));
    if (!pt) { res.cases.push({ from: lo, to: hi, err: 'no portal' }); continue; }
    const px = (pt.box[0] + pt.box[3] + 1) / 2, pz = (pt.box[2] + pt.box[5] + 1) / 2;
    const H = farHall(hi);
    for (const eye of [EYE, CROUCH]) {
      D.cur = null; D.deck = -1;
      const steps = [];
      steps.push(['on deck ' + lo + ' in its hall', at(farHall(lo).x, P.byDeck[lo].y0 + eye, farHall(lo).z)]);
      steps.push(['in the stair box, foot', at(px, P.byDeck[lo].y0 + eye, pz)]);
      steps.push(['in the stair box, top', at(px, P.byDeck[hi].y0 + eye, pz)]);
      const s = at(H.x, P.byDeck[hi].y0 + eye, H.z);
      // a device anchored in that hall and a woman standing beside the camera on that deck
      s.deviceThereVisible = D.visible({ pos: [Math.floor(H.x) + 2, P.byDeck[hi].y0, Math.floor(H.z)] });
      s.womanBesideHidden = D.hides(H.x + 1, P.byDeck[hi].y0, H.z);
      steps.push(['stepped out onto deck ' + hi + ' (' + H.h.id + ')', s]);
      res.cases.push({ climb: lo + '->' + hi, eye, portal: pt.id, steps, wrong: s.deck !== hi });
    }
  }
  out[f.split('/').pop()] = res;
}
console.log(JSON.stringify(out, null, 1));

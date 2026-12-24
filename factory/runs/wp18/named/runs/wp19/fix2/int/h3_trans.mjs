// H3: the server's own snapshot radius (72 m) - women come and go as the player moves: approach and retreat, a deck hidden and
// shown, the F6 cutaway, teleports, at several frame rates. Every frame: a live woman is drawn by exactly one figure.
import { setup } from './env.mjs';
const [, , R, three, data, hiveArg] = process.argv;
const { makeGame, DATA, CLK } = await setup(R, three, data);
const hive = DATA.hives.find((h) => (h.name + ' r' + h.rot) === (hiveArg || 'v1 large r0'));
const run = (title, dt, cost, fn, opts = {}) => {
  CLK.cost = 0;
  const G = makeGame(hive, opts.who || (() => 'live'));
  G.dt = dt;
  const cs = G.women.map((w) => w.d.live[w.s][1]);
  const mid = [0, 1, 2].map((i) => cs.reduce((a, c) => a + c[i], 0) / cs.length);
  const viol = {}, spans = new Map();
  let frames = 0;
  const aoi = () => { G.live.clear(); for (const w of G.women) if (G.dist(w) <= 72) G.live.add(w.id); };
  const step = (tag) => {
    aoi(); CLK.cost = cost; G.frame(); CLK.cost = 0; frames++;
    for (const w of G.women) {
      const { live, crowd, e } = G.src(w), n = (live ? 1 : 0) + (crowd ? 1 : 0), dev = G.devOf(w);
      const occShown = dev && dev.vis && dev.shown >= 0;
      // in the snapshot: exactly one; not in it: the stand-in (one) while her device is shown, none while it is not
      const want = e ? 1 : occShown ? null : 0;
      if (want === null || n === want) { spans.delete(w.id); continue; }
      const st = !dev ? 'no device' : !dev.vis ? 'unbuilt' : dev.shown === -1 ? 'hidden' : dev.shown === 0 ? 'near tier' : 'far tier';
      const k = tag + ' | ' + (n === 0 ? 'NOBODY' : n === 2 ? 'DOUBLE' : 'one where none') + ' | ' + st, d = G.dist(w);
      const v = viol[k] || (viol[k] = { womanFrames: 0, spans: 0, longest: 0, minD: 1e9, maxD: 0, kinds: {} });
      v.womanFrames++; v.minD = +Math.min(v.minD, d).toFixed(1); v.maxD = +Math.max(v.maxD, d).toFixed(1); v.kinds[w.d.kind] = (v.kinds[w.d.kind] || 0) + 1;
      let sp = spans.get(w.id); if (!sp) { sp = { n: 0 }; spans.set(w.id, sp); v.spans++; }
      sp.n++; v.longest = Math.max(v.longest, sp.n);
    }
  };
  const at = (dx, look = true) => { G.cam.position.set(mid[0] + dx, mid[1] + 1.6, mid[2] + 2); if (look) G.cam.lookAt(mid[0] + (Math.abs(dx) < 8 ? 40 : 0), mid[1], mid[2]); };
  fn({ G, step, at, mid });
  console.log('== ' + title + ' (' + frames + ' frames, dt ' + dt.toFixed(4) + ') ' + (Object.keys(viol).length ? '' : 'no violation') + ' errs ' + JSON.stringify([[...G.hub._errs].slice(0, 3), [...G.D._errs.keys()].slice(0, 3), G.C.errors]));
  for (const k in viol) console.log('   ' + k + ' ' + JSON.stringify(viol[k]));
};
const walk = (speed) => ({ step, at }) => {
  for (let round = 0; round < 2; round++) {
    const dt = 1 / 60, N = Math.ceil(130 / speed * 60);
    for (let i = 0; i <= N; i++) { at(-130 + speed / 60 * i); step('approach ' + (round + 1)); }
    for (let i = 0; i <= N; i++) { at(-speed / 60 * i); step('retreat ' + (round + 1)); }
  }
};
run('walk 5 m/s, twice in and out', 1 / 60, 0, walk(5));
run('fly 25 m/s, twice in and out', 1 / 60, 0, walk(25));
run('fly 25 m/s, builds slow (0.4 ms a clock call)', 1 / 60, 0.0004, walk(25));
for (const [fps, dt] of [['60', 1 / 60], ['30', 1 / 30], ['144', 1 / 144]]) {
  for (const d of [14, 25, 30, 38, 45, 55, 65]) {
    run('decks hide and show again at ' + d + ' m, ' + fps + ' fps', dt, 0, ({ G, step, at }) => {
      at(-d); for (let i = 0; i < 90; i++) step('settling');
      let vis = true;
      G.D.decks = { update() {}, visible: () => vis, deckOf: () => 0 };
      for (let r = 0; r < 6; r++) { vis = false; for (let i = 0; i < 20 + r; i++) step('hidden'); vis = true; for (let i = 0; i < 20 + r; i++) step('shown again'); }
    });
  }
}
run('F6 cutaway on and off at 45 m', 1 / 60, 0, ({ G, step, at, mid }) => {
  at(-45); for (let i = 0; i < 90; i++) step('settling');
  for (let r = 0; r < 4; r++) { G.game.admin.cut = mid[1] - 20; for (let i = 0; i < 20; i++) step('cut'); G.game.admin.cut = Infinity; for (let i = 0; i < 20; i++) step('cut off'); }
});
run('teleports 10 <-> 50 <-> 200 m', 1 / 60, 0, ({ step, at }) => {
  for (let r = 0; r < 4; r++) for (const d of [10, 50, 10, 200, 50, 10, 200, 10]) { at(-d); for (let i = 0; i < 60; i++) step('to ' + d + ' m'); }
});

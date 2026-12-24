// H1: every woman live in the snapshot, the camera flown through the hive from 150 m out to the far side and back: at every
// frame each held woman is drawn by exactly one figure (her model or the crowd) - or, by a fresh approach, not yet drawn at
// all only while nothing of her device is.
import { setup } from './env.mjs';
const [, , R, three, data, speedArg, costArg, hiveArg] = process.argv;
const { makeGame, DATA, CLK, THREE } = await setup(R, three, data);
CLK.cost = +(costArg || 0);
const out = [];
for (const hive of DATA.hives) {
  if (hiveArg && !(hive.name + ' r' + hive.rot).includes(hiveArg)) continue;
  const G = makeGame(hive, () => 'live');
  const cs = G.women.map((w) => w.d.live[w.s][1]);
  const mid = [0, 1, 2].map((i) => cs.reduce((a, c) => a + c[i], 0) / cs.length);
  const speed = +(speedArg || 12), far = 150;
  const viol = {}, ex = [];
  const spans = new Map();
  let frames = 0, worst = 0;
  const step = (tag) => {
    G.frame(); frames++;
    for (const w of G.women) {
      const { live, crowd, e } = G.src(w), n = (live ? 1 : 0) + (crowd ? 1 : 0);
      const dev = G.devOf(w), d = G.dist(w);
      const st = !dev ? 'no device' : !dev.vis ? 'unbuilt' : dev.shown === -1 ? 'hidden' : dev.shown === 0 ? 'near tier' : 'far tier';
      if (n === 1 || !e) { const sp = spans.get(w.id); if (sp) { sp.done = true; } spans.delete(w.id); continue; }
      const k = tag + ' | ' + (n === 0 ? 'NOBODY' : 'DOUBLE') + ' | ' + st;
      const v = viol[k] || (viol[k] = { womanFrames: 0, spans: 0, longest: 0, minDist: 1e9, maxDist: 0, kinds: {} });
      v.womanFrames++; v.minDist = Math.min(v.minDist, d); v.maxDist = Math.max(v.maxDist, d); v.kinds[w.d.kind] = (v.kinds[w.d.kind] || 0) + 1;
      let sp = spans.get(w.id);
      if (!sp) { sp = { n: 0 }; spans.set(w.id, sp); v.spans++; }
      sp.n++; v.longest = Math.max(v.longest, sp.n);
      if (ex.length < 14 && sp.n === 1) ex.push([tag, frames, w.d.kind, n, st, +d.toFixed(1), e._crowd, e._shown]);
    }
  };
  const fly = (x0, x1, tag) => {
    const dir = Math.sign(x1 - x0), n = Math.ceil(Math.abs(x1 - x0) / speed * 60);
    for (let i = 0; i <= n; i++) { G.cam.position.set(x0 + dir * speed / 60 * i, mid[1] + 1.6, mid[2] + 3); G.cam.lookAt(mid[0], mid[1], mid[2]); if (Math.abs(G.cam.position.x - mid[0]) < 6) G.cam.lookAt(mid[0] + dir * 40, mid[1], mid[2]); step(tag); }
  };
  fly(mid[0] - far, mid[0] + far, 'in and out');
  fly(mid[0] + far, mid[0] - far, 'back');
  for (const k in viol) { viol[k].minDist = +viol[k].minDist.toFixed(1); viol[k].maxDist = +viol[k].maxDist.toFixed(1); }
  out.push({ hive: hive.name + ' r' + hive.rot, women: G.women.length, frames, viol, ex, errs: [...G.hub._errs].slice(0, 6), dErrs: [...G.D._errs.keys()].slice(0, 6), cErr: G.C.errors });
}
for (const o of out) { console.log('== ' + o.hive + ' women ' + o.women + ' frames ' + o.frames + ' errs ' + JSON.stringify([o.errs, o.dErrs, o.cErr])); for (const k in o.viol) console.log('  ' + k + ' ' + JSON.stringify(o.viol[k])); if (Object.keys(o.viol).length) for (const e of o.ex) console.log('     e.g. ' + JSON.stringify(e)); }

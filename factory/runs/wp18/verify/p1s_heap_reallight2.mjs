// P1: the heap a frame in the steady scene under different protocols (env: WARMN warm frames, PRE=1 the test's 480
// frames first, LOOKS=1 the Looks flipped too)
const WARMN = +(process.env.WARMN || 120), PRE = process.env.PRE === '1', LOOKS = process.env.LOOKS === '1';
out.p1s = G(() => {
  const g = makeGame(), w = g.world; if (process.env.REAL_LIGHT === '1') w.lightAt = (x, y, z) => { const c = w.chunks.get((x >> 4) + ',' + (z >> 4)); return c ? [3, 10] : [15, 0]; }; const D = new DeviceVisuals(g, null), cam = g.camera;
  const GR = gridOf(ALL, 4, 4);
  for (const k of ALL) { const [x, z] = GR[k]; place(g, k, x, z); }
  for (const k of ALL) if (kindMeta(k).batch) { const [x, z] = GR[k]; place(g, k, x, z + 40, { empty: true }); }
  if (process.env.REAL_LIGHT === '1') for (const c of w.chunks.values()) { c.light = new Uint8Array(16 * 16 * 128).fill(58); }
  for (const c of w.chunks.values()) D.onChunk(c);
  const xs = Object.values(GR).map((p) => p[0]), zs = Object.values(GR).map((p) => p[1]);
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cz = (Math.min(...zs) + Math.max(...zs)) / 2 + 12;
  cam.position.set(cx, 46, cz + 6); cam.lookAt(cx, 40, cz); cam.updateMatrixWorld();
  const devs = [...D.devs.values()];
  const stA = devs.map((d) => d.st), stB = devs.map((d) => Object.assign({}, d.st, { on: 0, hum: 0, flow: 0, busy: 0, spin: 0, pulse: 0.15, glyphs: 0, fault: 1 }));
  const cfgA = devs.map((d) => d.cfg), cfgB = devs.map((d) => Object.assign({}, d.cfg, { lk_light: 1, lk_hue: '#ff6030', lk_pulse: 2, lk_membrane: 1, lk_sparks: 0 }));
  const people = [...g.entities.map.values()], base = people.map((e) => e.obj.position.clone());
  let round = 0, n = 0;
  const flip = (looks) => {
    round++;
    for (let i = 0; i < devs.length; i++) {
      const d = devs[i];
      d.pw = round % 2 ? 0.05 : 1;
      d.st = round % 2 ? stB[i] : stA[i];
      if (!looks) continue;
      d.cfg = round % 3 === 1 ? cfgB[i] : cfgA[i];
      D._looks(d);
    }
  };
  const move = (k) => { for (let i = 0; i < people.length; i++) { const p = people[i].obj.position, b = base[i]; p.x = b.x + Math.sin(k * 0.05 + i) * 0.01; p.z = b.z + Math.cos(k * 0.04 + i) * 0.01; } };
  frames(D, cam, PRE ? 120 : 0);
  if (PRE) for (let r = 0; r < 4; r++) { flip(true); for (let i = 0; i < 90; i++) { n++; move(n); advance(1 / 60); D.update(1 / 60, cam); } }
  for (let i = 0; i < WARMN; i++) { n++; if (i % 90 === 89) flip(LOOKS); move(n); advance(1 / 60); D.update(1 / 60, cam); }
  const space = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
  let fr = 0;
  const measure = (renderer, o) => {
    globalThis.gc && globalThis.gc();
    const h0 = space(), hb = space();
    for (let i = 0; i < 60; i++) { fr++; if (renderer && fr % 90 === 0) flip(LOOKS); n++; move(n); advance(1 / 60); if (renderer) D.update(1 / 60, cam); }
    const h1 = space();
    o.push(h1 >= hb ? (h1 - hb - (hb - h0)) / 60 : null);
  };
  const wins = [], nul = [];
  while (fr < 600) measure(true, wins);
  fr = 0;
  while (fr < 240) measure(false, nul);
  const mean = (a) => { const q = a.filter((x) => x !== null); return q.length ? q.reduce((p, r) => p + r, 0) / q.length : null; };
  const res = { warm: WARMN, pre: PRE, looks: LOOKS, perFrame: +(mean(wins) - (mean(nul) || 0)).toFixed(1), raw: wins.map((x) => (x === null ? null : Math.round(x))), harness: +(mean(nul) || 0).toFixed(1), built: devs.filter((d) => d.vis).length, devs: devs.length, errs: [...D._errs.keys()].slice(0, 5) };
  D.dispose();
  return res;
});

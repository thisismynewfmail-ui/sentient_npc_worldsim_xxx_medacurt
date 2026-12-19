// P5: the 14 kinds' static vertices (merged base, and every static part) and their far parts' (CLIENT 0.4: base <= 20k,
// hero 32k; its far part <= 6k)
out.p5 = G(() => {
  const g = makeGame(), D = new DeviceVisuals(g, null);
  const res = {};
  for (const k of ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'dynamo', 'maw', 'echo', 'vine', 'skinvat', 'rest', 'nexus']) {
    const kg = D._kg(k), kf = D._kg(k, 0.45);
    const cnt = (set, only) => { let n = 0; for (const p in set) { if (only && p !== only) continue; for (const m in set[p]) n += set[p][m].attributes.position.count; } return n; };
    res[k] = { tier: kindMeta(k).tier, far: kindMeta(k).far, base: cnt(kg, 'base'), allStatic: cnt(kg), farBase: cnt(kf, 'base'), farAll: cnt(kf), parts: Object.keys(kg) };
  }
  D.dispose();
  return res;
});

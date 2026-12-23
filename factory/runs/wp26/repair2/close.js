// trace: a wand at a near point
for (const [caste, style, prop, f, sd] of [['cantor','probe','wand',0.3,0.25],['pilot','probe','wand',0.3,0.25],['cantor','scrape','scraper',0.4,0.25],['cantor','probe','wand',0.4,0]]) {
  const m = begin(caste), u = 0.6 * m.dims.H, L = Math.hypot(f, sd), T = { style, prop, row: true, fwd: f, up: u, side: sd }, a = V();
  console.log('==', caste, style, f, sd, 'u', u.toFixed(2), 'H', m.dims.H.toFixed(2));
  for (let i = 0; i < 110; i++) { m.update(1 / 30, i < 70 ? { anim: 'work', tend: { k: 'x', j: 'zz', at: [0,0,0] }, tendT: T, yaw: 0, speed: 0 } : { anim: 'idle', yaw: 0, speed: 0 }, { worldPos: V() }); m.group.updateMatrixWorld(true); tipR(m, a); const past = (a.x * sd - a.z * f) / L - L;
    const o = m._co, s = o.hR, c = m.cur;
    if (past > 0.05) console.log(i, m.toolKey, 'past', past.toFixed(3), 'tip f,u,s', (-a.z).toFixed(2), a.y.toFixed(2), a.x.toFixed(2), 'X', s[2].toFixed(2), 'U', s[0].toFixed(2), 'ofs', s[7].toFixed(2), s[8].toFixed(2), s[9].toFixed(2), 'high', s[16], 'q', c.shRX.toFixed(2), c.shRY.toFixed(2), c.shRZ.toFixed(2), c.elR.toFixed(2), 'cy', c.chestY.toFixed(2)); }
  m.dispose();
}

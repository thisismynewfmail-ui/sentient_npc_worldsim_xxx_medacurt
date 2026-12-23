const rows=[];
for (const [caste, style, prop, f, u, sd] of [['wright','scrape','scraper',0.3,1.4,0],['wright','scrape','scraper',0.3,1.4,-0.4],['cantor','probe','wand',0.3,1.31,0.25]]) {
  const m = begin(caste), L = Math.hypot(f, sd), T = { style, prop, row: true, fwd: f, up: u, side: sd }, a = V();
  console.log('==', caste, style, f, sd, 'u', u.toFixed(2), 'H', m.dims.H.toFixed(2));
  for (let i = 0; i < 110; i++) { m.update(1 / 30, i < 70 ? { anim: 'work', tend: { k: 'x', j: 'zz', at: [0,0,0] }, tendT: T, yaw: 0, speed: 0 } : { anim: 'idle', yaw: 0, speed: 0 }, { worldPos: V() }); m.group.updateMatrixWorld(true); tipR(m, a); const past = (a.x * sd - a.z * f) / L - L;
    const o = m._co, s = o.hR, c = m.cur, sh = m.j.shoulderR.getWorldPosition(V());
    if (past > 0.05 && (i<20||i>=70||i%8===0)) console.log(i, m.toolKey, 'past', past.toFixed(3), 'tip', (-a.z).toFixed(2), a.y.toFixed(2), a.x.toFixed(2), 'sh', (-sh.z).toFixed(2), sh.y.toFixed(2), sh.x.toFixed(2), 'r', a.distanceTo(sh).toFixed(2), 'X', s[2].toFixed(2), 'U', s[0].toFixed(2), 'high', s[16], 'q', c.shRX.toFixed(2), c.shRY.toFixed(2), c.shRZ.toFixed(2), c.elR.toFixed(2), 'cy', c.chestY.toFixed(2)); }
  m.dispose();
}

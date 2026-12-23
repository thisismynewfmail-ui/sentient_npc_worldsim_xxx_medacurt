for (const [caste,style,prop,f,u0,sd] of [['wright','scrape','scraper',0.32,1.4,-0.375],['wright','probe','wand',0.55,0.8,-0.2],['drone','probe','wand',0.3,0,0.25]]) {
  const m = begin(caste), u=u0||0.6*m.dims.H, L = Math.hypot(f, sd), T = { style, prop, row: true, fwd: f, up: u, side: sd }, a = V(), b=V();
  console.log('==',caste,style,f,sd,u.toFixed(2));
  for (let i = 0; i < 106; i++) { m.update(1 / 30, i < 70 ? { anim: 'work', tend: { k: 'x', j: 'stalk', at: [0,0,0] }, tendT: T, yaw: 0, speed: 0 } : { anim: 'idle', yaw: 0, speed: 0 }, { worldPos: V() }); m.group.updateMatrixWorld(true); tipR(m, a); handL(m,b); const P=(a)=>(a.x * sd - a.z * f) / L - L;
    const o = m._co, s = o.hR, c = m.cur, sh = m.j.shoulderR.getWorldPosition(V());
    if ((P(a) > 0.08||P(b)>0.08) && (i<25||i>69||i%10==0)) console.log(i, m.toolKey, 'past', P(a).toFixed(3), P(b).toFixed(3), 'tip', (-a.z).toFixed(2), a.y.toFixed(2), a.x.toFixed(2), 'L', (-b.z).toFixed(2), b.y.toFixed(2), b.x.toFixed(2),'sh', (-sh.z).toFixed(2), sh.y.toFixed(2),sh.x.toFixed(2), 'X', s[2].toFixed(2), o.hL[2].toFixed(2),'OL',o.hL[11].toFixed(1),'U',s[0].toFixed(2),'tg',[...o.tg].map(x=>x.toFixed(2)).join(' '), 'cy', c.chestY.toFixed(2)); }
}

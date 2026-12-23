{ let r = 16; Math.random = () => (r = (Math.imul(r, 1103515245) + 12345) & 0x7fffffff) / 0x80000000; } nth=3; [2.1, 8.7, 6.35, 4.9].forEach((x,i)=>{CLOCKS[i]=x;});
G('way', () => {
  const R = { guide: { cases: 0, watched: 0, beyond: 0, near: [], before: [], heads: [], off: [], worst: 9, headD: 9 }, glass: { cases: 0, near: [], past: [], through: [], worst: 9, deep: -9, far: -9 } };
  const woman = (h) => ({ sex: 'f', age: 30, h, w: 60, fat: 0.22, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: {}, seed: 515, form: 'slim' });
  const seg = (p, a, b) => { const ab = V().subVectors(b, a), t = Math.max(0, Math.min(1, V().subVectors(p, a).dot(ab) / Math.max(1e-9, ab.lengthSq()))); return p.distanceTo(a.clone().addScaledVector(ab, t)); };
  const units = {}, unit = (c) => units[c] || (units[c] = new P.HumanModel(alienApp(c)));
  const wr = new THREE.Group(), a = V(), b = V(), q = V(), wp = V();
  const at = [0, 0, 0], X = 0.5;                                               // (she stands at the cell's middle; so does the glass)
  // one case: the unit at (ux, uz) about her, facing her; each frame's hands given to see
  const go = (caste, job, T0, p, ux, uz, frames, see) => {
    const yaw = Math.atan2(ux, uz), sn = Math.sin(yaw), cs = Math.cos(yaw), k = unit(caste), kr = new THREE.Group();
    wp.set(ux + X, 0, uz + X); again(k, { anim: 'idle', yaw, speed: 0 }, wp);
    kr.position.set(ux, 0, uz); kr.rotation.y = yaw; kr.add(k.group);
    const dx = p.x - ux, dz = p.z - uz, T = Object.assign({ row: true, up: p.y, fwd: -dx * sn - dz * cs, side: dx * cs - dz * sn }, T0);
    const s = { anim: 'work', tend: { k: 'x', j: job, at }, tendT: T, yaw, speed: 0 }, idle = { anim: 'idle', yaw, speed: 0 };
    let style = null;
    for (let i = 0; i < frames + 36; i++) {
      k.update(1 / 30, i < frames ? s : idle, { worldPos: wp });
      if (i === 0) style = k.chore.style;
      kr.updateMatrixWorld(true);
      see(k, tipR(k, a), handL(k, b), i, i < frames);
    }
    kr.remove(k.group);
    return style;
  };
  for (const h of [1.5, 1.85]) {
    const w = new P.HumanModel(woman(h)); wr.add(w.group);
    for (let i = 0; i < 40; i++) w.update(1 / 30, IDLE, { worldPos: V() });
    wr.updateMatrixWorld(true);
    const J = {}; for (const k of ['hips', 'chest', 'neck', 'head', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'gripL', 'gripR']) J[k] = w.j[k].getWorldPosition(V());
    const body = (p) => Math.min(seg(p, J.hips, J.chest), seg(p, J.chest, J.neck), seg(p, J.neck, J.head));
    const out = (p, up = 0) => p.clone().add(V().set(0.07 * Math.sign(p.x), up, 0));             // (a hand's breadth outside her)
    const PL = [['her right shoulder', out(J.shoulderR, 0.04)], ['her left shoulder', out(J.shoulderL, 0.04)], ['her right forearm', out(J.elbowR.clone().lerp(J.gripR, 0.5))], ['her left forearm', out(J.elbowL.clone().lerp(J.gripL, 0.5))]];
    const HB = w.j.head;
    let n = 0;
    for (const [pn, p] of PL) for (const rad of [0.6, 0.85, 1.1]) for (let i8 = 0; i8 < 8; i8++) {
      const caste = n++ % 2 ? 'drone' : 'keeper', ang = i8 * Math.PI / 4, ux = Math.sin(ang) * rad, uz = -Math.cos(ang) * rad, G2 = R.guide;
      let best = 9, before = 0, goal = 9, heads = 0, hd = 9;
      const style = go(caste, 'put', { style: 'guide', prop: null }, p, ux, uz, 50, (k, r, l, i, on) => {
        for (const x of [r, l]) { best = Math.min(best, body(x)); if (Math.abs(x.x) < 0.17 && Math.abs(x.z) < 0.3 && x.y > J.hips.y - 0.02 && x.y < J.chest.y + 0.08) before++; if (on && k.chore.on) goal = Math.min(goal, x.distanceTo(p)); }
        if (on && i >= 15 && (i % 5 === 0 || i === 49)) {                      // (its head and hers, while its hand is at her: a corner of its head in hers)
          let c = 0; for (const cx of [-4, 0, 4]) for (const cy of [0, 4, 8]) for (const cz of [-4, 0, 4]) { HB.worldToLocal(k.j.head.localToWorld(q.set(cx, cy, cz))); if (Math.abs(q.x) < 4 && q.y > 0 && q.y < 8 && Math.abs(q.z) < 4) c++; }
          heads = Math.max(heads, c); hd = Math.min(hd, k.j.head.localToWorld(V().set(0, 4, 0)).distanceTo(HB.localToWorld(V().set(0, 4, 0))));
        }
      });
      const id = [h, caste, pn, rad, i8 * 45]; G2.cases++;
      const past = (p.x * -ux + p.z * -uz) / rad;                              // (how far beyond her middle the point lies, from there)
      if (style === 'watch') { G2.watched++; if (past < 0) G2.off.push(id.concat(['watched'])); continue; }
      if (past > 0.06) G2.beyond++;
      G2.worst = Math.min(G2.worst, best); G2.headD = Math.min(G2.headD, hd);
      if (best < 0.15) G2.near.push(id.concat([+best.toFixed(3)]));
      if (before) G2.before.push(id.concat([before]));
      if (heads) G2.heads.push(id.concat([heads, +hd.toFixed(2)]));
      if (goal > 0.35) G2.off.push(id.concat([+goal.toFixed(2)]));
    }
    if (h > 1.6) for (const [name, style, prop, p] of [['a wand up over the glass', 'reach_up', 'wand', [0, 2.2, -0.45]], ['a scraper at the glass', 'scrape', 'scraper', [0, 1.4, -0.65]], ['a hand at the glass', 'tap', null, [0, 1.3, -0.65]], ['a wand low at the glass', 'probe', 'wand', [0, 0.8, -0.65]]])
      for (const uz of [-0.95, -1.05, -1.2, -1.4]) for (const ux of [-0.4, 0, 0.4]) {
        const P0 = V().set(...p), d = V().set(p[0] - ux, 0, p[2] - uz), L = d.length(); d.divideScalar(L);
        let best = 9, deep = -9, past = -9; const log=[];
        go('wright', 'stalk', { style, prop }, P0, ux, uz, 70, (k, r, l, i) => { const pp=(x)=>(x.x - ux) * d.x + (x.z - uz) * d.z - L; log.push([i,k.toolKey,'past',pp(r).toFixed(3),pp(l).toFixed(3),'inR',(0.65-Math.hypot(r.x,r.z)).toFixed(3),'R',r.toArray().map(x=>x.toFixed(2)).join(' '),'L',l.toArray().map(x=>x.toFixed(2)).join(' '),'X',k._co.hR[2].toFixed(2),k._co.hL[2].toFixed(2),'U',k._co.hR[0].toFixed(2),'k',k._co.k.toFixed(2),'q',k.cur.shRX.toFixed(2),k.cur.shRY.toFixed(2),k.cur.shRZ.toFixed(2),k.cur.elR.toFixed(2),'cy',k.cur.chestY.toFixed(2),k._co.turn,[...k._co.tg].map(x=>x.toFixed(2)).join(' ')].join(' ')); for (const x of [r, l]) {
          best = Math.min(best, body(x)); past = Math.max(past, (x.x - ux) * d.x + (x.z - uz) * d.z - L);
          if (x.y < 2.0) deep = Math.max(deep, 0.65 - Math.hypot(x.x, x.z)); } });      // (how far inside the glass, under its hood)
        const id = [name, uz, ux], G2 = R.glass; G2.cases++;
        G2.worst = Math.min(G2.worst, best); G2.deep = Math.max(G2.deep, deep); G2.far = Math.max(G2.far, past);
        if (best < 0.3) G2.near.push(id.concat([+best.toFixed(3)]));
        if (past>0.1||deep>0.1) { console.log('==',id.join('|'),past.toFixed(3),deep.toFixed(3)); log.forEach((x,n)=>{ const y=x.split(' '); if (+y[3]>0.07||+y[4]>0.07||+y[6]>0.07) if(n%2==0) console.log(x); }); }
 if (past > 0.1) G2.past.push(id.concat([+past.toFixed(3)]));
        if (deep > 0.1) G2.through.push(id.concat([+deep.toFixed(3)]));
      }
    wr.remove(w.group); w.dispose();
  }
  for (const k in units) units[k].dispose();
  for (const g of [R.guide, R.glass]) for (const k of ['worst', 'deep', 'far', 'headD']) if (k in g) g[k] = +g[k].toFixed(3);
  // (a tool too long for a point right before the unit is as near it as the folded arm brings it: at most 0.1 m past it, for every caste)
  return R; R.close = { cases: 0, worst: -9, past: [] };
  for (const caste of IN.castes) for (const [style, prop] of [['probe', 'wand'], ['scrape', 'scraper'], ['reach_up', 'hook']]) for (const f of [0.3, 0.4]) for (const sd of [-0.25, 0, 0.25]) {
    const m = begin(caste), u = (style === 'reach_up' ? 0.95 : 0.6) * m.dims.H, L = Math.hypot(f, sd), T = { style, prop, row: true, fwd: f, up: u, side: sd };
    let past = -9;
    for (let i = 0; i < 110; i++) { m.update(1 / 30, i < 70 ? { anim: 'work', tend: { k: 'x', j: 'zz', at }, tendT: T, yaw: 0, speed: 0 } : IDLE, { worldPos: V() }); m.group.updateMatrixWorld(true); tipR(m, a); past = Math.max(past, (a.x * sd - a.z * f) / L - L); }
    R.close.cases++; R.close.worst = Math.max(R.close.worst, past);
    if (past > 0.1) R.close.past.push([caste, style, f, sd, +past.toFixed(3)]);
    m.dispose();
  }
  R.close.worst = +R.close.worst.toFixed(3);
  return R;
});


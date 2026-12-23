// H12: the memory loom's contact filaments (tether.js _filaments) with the real model, hub, manager v2 and tethers: for women of
// 1.50 to 1.92 m, settled in the chair: how many of the threads' points lie inside her head box, how deep, how far each thread's
// end is from her scalp, and how far the hung ends are off the ring the loom draws (haloOf).
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA, THREE } = await setup(R, three, data);
const hive = DATA.hives.find((h) => h.devices.some((d) => d.kind === 'memory'));
const d = hive.devices.find((x) => x.kind === 'memory');
const out = [];
for (const h of [1.5, 1.6, 1.67, 1.72, 1.8, 1.85, 1.92]) {
  const G = makeGame({ devices: [d] }, () => 'live', { noG: true, hi: 1 }), w = G.women[0];
  G.E.onApps({ [w.id]: { sex: 'f', age: 29, h, fat: 0.2, build: 0, skin: '#e2b896', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 77, form: 'slim' } });
  const p = d.live[0][1]; G.cam.position.set(p[0] + 2, p[1] + 1.4, p[2] + 2.5); G.cam.lookAt(p[0], p[1] + 0.8, p[2]);
  let worstEver = -99;
  const look = () => {
    const e = G.E.map.get(w.id), T = G.hub.tethers, it = T && T.items.get(w.id + ':filaments');
    if (!e || !e.model || !it || !it.chains.length) return null;
    e.model.group.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(e.model.j.head.matrixWorld).invert(), q = new THREE.Vector3(), H = G.D.haloOf ? G.D.haloOf(d.a) : null;
    let n = 0, inside = 0, deep = -99, offRing = 0, vis = 0;
    for (const c of it.chains) {
      if (c.mesh.visible) vis++;
      for (let k = 0; k < c.p.length; k += 3) { q.set(c.p[k], c.p[k + 1], c.p[k + 2]).applyMatrix4(inv); const dd = Math.min(4 - Math.abs(q.x), q.y, 8 - q.y, 4 - Math.abs(q.z)); n++; if (dd > 0.05) inside++; deep = Math.max(deep, dd); }
      if (H) { q.set(c.p[0], c.p[1], c.p[2]).sub(H.c); const a = q.dot(H.up); q.addScaledVector(H.up, -a); offRing = Math.max(offRing, Math.hypot(a, q.length() - H.r)); }
    }
    return { threads: it.chains.length, vis, n, inside, deep, offRing, s: e.model.s };
  };
  for (let i = 0; i < 600; i++) { G.frame(); const r = look(); if (r && i > 20) worstEver = Math.max(worstEver, r.deep); }
  const r = look();
  out.push(h.toFixed(2) + ' m: ' + (r ? r.vis + ' threads drawn, points in her head ' + r.inside + ' of ' + r.n + ', deepest ' + r.deep.toFixed(2) + ' px (' + (r.deep * r.s * 100).toFixed(1) + ' cm), hung ends up to ' + r.offRing.toFixed(2) + ' m off the drawn ring; worst from frame 20 on ' + worstEver.toFixed(2) + ' px' : 'no threads') + ' errs ' + JSON.stringify([[...G.hub._errs].slice(0, 2), [...G.D._errs.keys()].slice(0, 2)]));
}
console.log(out.join('\n'));

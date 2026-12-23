import { THREE, D, dev, sit, run, game, LOOKS, out, CFG } from './_device.mjs';
let v = dev.vis; const R = { rows: [], power: {} }, V = () => new THREE.Vector3();
const base = Object.assign({}, dev.st);
// the pad's top under her and the lowest point of her pelvis and thighs over it
sit(0, 1.67, 'slim'); run('work', 0, 0.15, 40); v = dev.vis; game.scene.updateMatrixWorld(true);

{ let top = -9; dev.vis.grp.traverse((o) => { if (!o.isMesh || o.isInstancedMesh) return; const p = o.geometry.attributes.position, q = V(); for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, q, q); if (Math.abs(q.x) < 0.1 && Math.abs(q.z + 0.06) < 0.12 && q.y > 0.4 && q.y < 0.75) top = Math.max(top, q.y); } }); R.padTop = top; }
R.under = {};
for (const h of [1.5, 1.67, 1.92]) { const m = sit(0, h, 'slim').model; run('work', 0, 0.15, 40); game.scene.updateMatrixWorld(true); let lo = 9;
  m.group.traverse((o) => { if (!o.isMesh || !o.parent || !/hip|pelvis|hips/i.test(o.parent.name || '')) return; const p = o.geometry.attributes.position, q = V(); for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, q, q); if (Math.abs(q.z + 0.06) < 0.14 && Math.abs(q.x) < 0.3) lo = Math.min(lo, q.y); } }); R.under[h] = +lo.toFixed(3); }
// the tendons' sleeve ends against the bone they should be tied to; the two necks against one another
const cuffPts = (i) => { const M = new THREE.Matrix4(); v.cuff.getMatrixAt(i, M); const p = v.cuff.geometry.attributes.position, a = []; for (let k = 0; k < p.count; k++) a.push(V().fromBufferAttribute(p, k).applyMatrix4(M)); return a; };
const SIDE = [-1, 1];
for (const [mode, sg, sa, st] of [['work', 0, .15, {}], ['work', 0, .15, { sk: 1 }], ['work', 0, .15, { sk: 2 }], ['work', 0, .15, { sk: 3 }], ['work', 0, .15, { sk: 4 }], ['work', 0, .15, { sk: 5 }], ['slump', 0, .55, {}], ['despair', 0, 1, {}], ['watch', 0, .15, { rest: 1 }]])
  for (const h of [1.5, 1.67, 1.8, 1.92]) for (const look of ['slim', 'broad and long-haired']) {
    dev.st = Object.assign({}, base, st); sit(0, h, look); let gap = [0, 0], cross = 9;
    run(mode, sg, sa, 80, (n) => { v = dev.vis; if (!v || !v.cuff || n < 50 || n % 5) return;
      const pts = [cuffPts(0), cuffPts(1)];
      for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const p = v.p[i], d = v.d[i], at = (j ? -0.24 : 0.09) * v.fit[2];
        const a = V().set(p.x - d.x * at + SIDE[i] * 0.06, p.y - d.y * at + 0.15 * v.fit[1], p.z - d.z * at); let b = 9; for (const q of pts[i]) b = Math.min(b, q.distanceTo(a)); gap[j] = Math.max(gap[j], b); }
      for (const a of pts[0]) if (a.z < v.p[0].z - 0.2) for (const b of pts[1]) if (b.z < v.p[1].z - 0.2) cross = Math.min(cross, a.distanceTo(b));
      // signed: how far the left sleeve's neck line passes the middle
      R.mid = R.mid || {}; });
    v = dev.vis; const necks = [0, 1].map((i) => v.p[i].x + v.d[i].x * 0.55);
    R.rows.push([mode, st, h, look.slice(0, 5), 'mouth tendon ' + (gap[0] * 100).toFixed(1), 'waist tendon ' + (gap[1] * 100).toFixed(1), 'necks apart ' + (cross * 100).toFixed(1), 'neck x ' + necks.map((x) => x.toFixed(2)).join('/')]);
  }
// power
const D0 = (label, st, pw, wk) => { v = dev.vis; dev.st = Object.assign({}, base, st); dev.pw = pw; const e = sit(0, 1.67, 'slim'); run('work', 0, .15, 5); v = dev.vis;
  for (let i = 0; i < 160; i++) { dev.pw = pw; if (wk !== undefined) e.last.wk0 = wk; run('work', 0, .15, 1); if (wk !== undefined) {} }
  const a = v.s.turn; dev.pw = pw; run('work', 0, .15, 20); R.power[label] = { pwK: +dev.pwK.toFixed(3), busy: v.busy, sk: dev.hx && dev.hx[0] ? dev.hx[0].sk : null, act: +v.s.act.toFixed(2), turned: +(v.s.turn - a).toFixed(4), hold: +v.s.hold.toFixed(2), thr: +(v.thrDv.uI * v.thr.instanceColor.array[0]).toFixed(3) }; };
D0('pw .9', {}, .9); D0('pw .1', {}, .1); D0('pw 0', {}, 0); D0('off', { on: false }, .9); D0('fault', { fault: 1 }, .9);
R.errors = out.errors; console.log(JSON.stringify(R));

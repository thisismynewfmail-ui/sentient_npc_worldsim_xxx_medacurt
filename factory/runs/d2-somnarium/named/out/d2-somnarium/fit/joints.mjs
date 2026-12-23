import { THREE, D, dev, slot, sit, run, out } from './_device.mjs';
const r = {};
for (const [m, sg, sa, em] of [['doze',0,0,['fear',.2]],['dream',0,0,['fear',.2]],['watch',0,.2,['joy',.1]],['watch',0,.2,['fear',.8]],['watch',0,.2,['sadness',.8]],['talk',0,0,['joy',.1]],['calm',0,.3,['joy',.1]],['drift',0,.5,['joy',.1]]]) for (const s of [0,1]) {
  const e = sit(s, 1.67, 'slim'); e.em = em; const L=[]; 
  run(m, sg, sa, 300, (i) => { if (i>60 && i%20===0) { e.obj.updateMatrixWorld(true); const h = e.model.j.head, p = h.getWorldPosition(new THREE.Vector3()), t=new THREE.Vector3(0,8,0).applyMatrix4(h.matrixWorld), f=new THREE.Vector3(0,0,-1).transformDirection(h.matrixWorld); D._toLocal(dev,p,p); D._toLocal(dev,t,t);
    const y=dev.yaw||0, c=Math.cos(y), si=Math.sin(y); L.push([p.y, t.y, f.x*c - f.z*si, f.y, e.model.j.elbowR.rotation.x, e.model.j.elbowL.rotation.x]); } });
  const mm = (k) => { const a=L.map((x)=>x[k]); return Math.min(...a).toFixed(2)+'..'+Math.max(...a).toFixed(2); };
  r[[m,em[0],s].join(' ')] = { headY: mm(0), topY: mm(1), faceX: mm(2), faceY: mm(3), elR: mm(4), elL: mm(5) };
}
out.r = r; console.log(JSON.stringify(out));

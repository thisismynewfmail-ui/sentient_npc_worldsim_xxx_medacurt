import { CFG, THREE, D, dev, demo, slot, out, sit, run } from './_device.mjs';
const m=sit(3,1.67,'slim').model; const L={};
for (const md of ['endure','share']) { dev.st=Object.assign({},demo.st,{q:[.8,.9,.2,.7,.9,.8,.7,.9]}); run(md,0,0,40,()=>{},-1); const v=new THREE.Vector3(0,0,-1); const q=new THREE.Quaternion(); (m.j.head).getWorldQuaternion(q); v.applyQuaternion(q); const t=new THREE.Vector3(0,0,-1); m.j.chest.getWorldQuaternion(q); t.applyQuaternion(q);
 L[md]=[dev.hx[3].nb, v.toArray().map(x=>+x.toFixed(2)), t.toArray().map(x=>+x.toFixed(2)), dev.cos]; }
out.L=L; console.log(JSON.stringify(out));

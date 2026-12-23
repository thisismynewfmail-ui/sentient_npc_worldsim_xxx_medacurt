import { CFG, THREE, D, dev, game, sit, run, out } from './_device.mjs';
const N=[null,null,null,null,null,null];dev.st={a:0,w:0.2,sup:0,sat:0,jam:0,slip:0,rest:N};for(let s=0;s<6;s++)sit(s,1.67,'slim');
run('walk',0,.1,200,()=>{});game.scene.updateMatrixWorld(true);const V=new THREE.Vector3();out.r=[];
for(let s=0;s<6;s++){const H=dev.vis.B[s*3+2].elements;const T=new THREE.Vector3(H[12],H[13],H[14]);D._toWorld(dev,T);game.entities.map.get('w'+s).model.j.elbowR.localToWorld(V.set(0,-3.5,0));out.r.push([+(T.x-V.x).toFixed(2),+(T.z-V.z).toFixed(2),+V.y.toFixed(2)])}
console.log(JSON.stringify(out));

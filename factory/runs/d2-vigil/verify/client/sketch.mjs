import { CFG, THREE, D, dev, game, out, sit, run, nameOf } from './_device.mjs';
const v=new THREE.Vector3(), R={errors:out.errors};
sit(0,1.67,'slim'); run('watch',0,.1,40);
const s=dev.vis.s; const pts={water:[.42,.2,-.5],glass:[.2,2.13,-.5]};
R.near={};
for(const k in pts){let b=[9,''];for(const root of [dev.vis.grp]) root.traverse(o=>{if(!o.isMesh||o.isInstancedMesh||!o.geometry.attributes.position||o.visible===false||['glowSoft'].includes(nameOf(o)))return;
 if(o.parent===dev.vis.shade||o.parent===dev.vis.lids||o.parent===dev.vis.perch)return;const p=o.geometry.attributes.position;o.updateWorldMatrix(true,false);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);D._toLocal(dev,v,v);const d=Math.hypot(v.x-pts[k][0],v.y-pts[k][1],v.z-pts[k][2]);if(d<b[0])b=[+d.toFixed(3),nameOf(o),v.x.toFixed(2),v.y.toFixed(2),v.z.toFixed(2)]}});R.near[k]=b;}
// lens drift + gaze sign
R.lens=[];for(let i=0;i<6;i++){run('watch',0,.1,60);R.lens.push(+(((dev.vis.eyes.rotation.y*180/Math.PI)%30).toFixed(1)));}
R.gz={};for(const g of [1,-1]){dev.st=Object.assign({},dev.st,{gd:g});run('defiant',0,.1,60);const m=game.entities.map.get('w0').model;R.gz[g]={hx:dev.hx[0].gz.slice(),eyeYaw:+m.eyeYaw.toFixed(3)};}
// clue swing
dev.st=Object.assign({},dev.st,{gd:0,clue:{loop:.1}});let lo=9,hi=0;run('watch',0,.1,60);run('watch',0,.1,100,()=>{const c=dev.vis.s.clue;lo=Math.min(lo,c);hi=Math.max(hi,c)});R.clue=[lo,hi];
// perch gap: hips box back vs perch
dev.st=Object.assign({},dev.st,{clue:0,perch:1,lt:7});
R.perch={};for(const h of [1.5,1.67,1.92]){sit(0,h,'slim');run('doze',0,.5,120);const m=game.entities.map.get('w0').model;m.j.hips.getWorldPosition(v);D._toLocal(dev,v,v);const pp=dev.vis.perch.position;R.perch[h]={hips:[v.x,v.y,v.z].map(x=>+x.toFixed(3)),perch:[pp.y,pp.z].map(x=>+x.toFixed(3)),rot:dev.vis.perch.rotation.x};}
R.bodyBoxHip=null;console.log(JSON.stringify(R));

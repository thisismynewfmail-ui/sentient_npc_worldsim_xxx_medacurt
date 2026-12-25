import { THREE, D, dev, sit, run } from './_device.mjs';
const R=[],inv=new THREE.Matrix4(),W=new THREE.Vector3(),A=new THREE.Vector3();
const gap=(m,p,only)=>{let b=9,w='';for(const x of m._boxes()){if(only&&!only(x.j))continue;inv.copy(m.j[x.j].matrixWorld).invert();W.copy(p).applyMatrix4(inv);const e=['x','y','z'].map((k,i)=>Math.abs(W[k]-x.c[i])-x.s[i]/2);const o=Math.hypot(...e.map(q=>Math.max(0,q)));const d=(o>0?o:Math.max(...e))*m.s;if(d<b){b=d;w=x.j;}}return [b,w];};
for(const h of [1.5,1.67,1.92])for(const l of ['slim','broad and long-haired','dress'])for(const md of [['endure',0],['struggle',1],['panic',1]]){
 const m=sit(0,h,l).model;dev.st.bough=0;run('endure',0,0,240);const v=dev.vis;dev.st.bough=1;let bone=[9,''],head=9,tip=9;
 const each=i=>{if(i===199)dev.st.bough=2;for(let s=0;s<2;s++){const pts=[v.shoulder[s],v.elbow[s],v.wrist[s]];for(let k=0;k<2;k++)for(let q=0;q<=20;q++){A.lerpVectors(pts[k],pts[k+1],q/20);D._toWorld(dev,A);const g=gap(m,A);if(g[0]<bone[0])bone=g;head=Math.min(head,gap(m,A,j=>j==='head')[0]);}D._toWorld(dev,A.copy(v.tip[s]));tip=Math.min(tip,gap(m,A)[0]);}};
 run(md[0],md[1],0,360,each);R.push([h,l,md[0],'bough axis to her',+(bone[0]*100).toFixed(1),bone[1],'to her head',+(head*100).toFixed(1),'tip',+(tip*100).toFixed(1)]);}
const v=dev.vis,lm=v.near?0:0;let mesh=null;v.grp.traverse(o=>{if(o.isMesh&&o.geometry===D.S.g.thornLimbs)mesh=o;});dev.st.bough=0;run('endure',0,0,240);const was=v.wrist[0].toArray().map(x=>+x.toFixed(2));dev.gBroken=true;const cam=new THREE.PerspectiveCamera();try{for(let i=0;i<300;i++)mesh.onBeforeRender({},null,cam,mesh.geometry,mesh.material,null);}catch(e){R.push(String(e));}
R.push(['broken: wrist',was,'->',v.wrist[0].toArray().map(x=>+x.toFixed(2)),'leaves droop',v.fanDv.uAmp]);
console.log(JSON.stringify(R));

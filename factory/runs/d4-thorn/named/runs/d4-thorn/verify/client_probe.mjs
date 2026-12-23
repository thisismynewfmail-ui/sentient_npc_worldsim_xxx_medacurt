import { CFG, THREE, D, dev, game, sit, run } from './_device.mjs';
const R=[]; const inv=new THREE.Matrix4(), W=new THREE.Vector3();
const partName=(m,o)=>{let q=o;while(q&&!m.j[q.name])q=q.parent;return q?q.name:'?';};
function boxes(m){const L=[];m.group.traverse(o=>{if(!o.isMesh||!o.geometry.userData.boxes)return;for(const b of o.geometry.userData.boxes){if(Math.min(...b.s)<0.35||b.rot)continue;L.push({o,b,n:partName(m,o)});}});return L;}
function depth(m,p){ // deepest per part
  let best={d:0,n:''};for(const {o,b,n} of boxes(m)){inv.copy(o.matrixWorld).invert();W.copy(p).applyMatrix4(inv);const e=[0,1,2].map(i=>Math.abs([W.x,W.y,W.z][i]-b.c[i])-b.s[i]/2);const d=-Math.max(...e)*m.s;if(d>best.d)best={d,n};}return best;}
run('endure',0,0,8);const v=dev.vis,A=new THREE.Vector3(),B=new THREE.Vector3();
D._toWorld;
function lineIn(m){const a=v.a.clone(),e=v.inner.clone();a.set(-0.46,0.52,0.78);D._toWorld(dev,a);const parts={};let len=0;const N=300,L=a.distanceTo(e);for(let i=0;i<=N;i++){A.lerpVectors(a,e,i/N);A.y-=0.1*0*Math.sin(Math.PI*i/N);const q=depth(m,A);if(q.d>0.003){parts[q.n]=parts[q.n]||{cm:0,max:0};parts[q.n].cm+=L/N*100;parts[q.n].max=Math.max(parts[q.n].max,q.d*100);}}
 const l=D._toLocal(dev,e,new THREE.Vector3());return {L:+L.toFixed(2),end:[l.x,l.y,l.z].map(x=>+x.toFixed(2)),parts:Object.fromEntries(Object.entries(parts).map(([k,q])=>[k,q.cm.toFixed(1)+'cm long, '+q.max.toFixed(1)+' deep']))};}
for(const h of [1.5,1.67,1.92]) for(const look of ['slim','dress','broad and long-haired']) for(const [mode,sg] of [['endure',0],['struggle',1],['fever',0]]){
  const e=sit(0,h,look);dev.st.line=1;run(mode,sg,0,60);R.push(['line',h,look,mode,lineIn(e.model)]);}
// the boughs: dose, and how close the glass comes and how deep; angle
for(const h of [1.5,1.67,1.92]) for(const [mode,sg] of [['endure',0],['struggle',1]]){
  const e=sit(0,h,'slim');v.s.down=-1.01;run(mode,sg,0,40);dev.st.dose=(dev.st.dose|0)+1;const t=[];let mx=[0,0],hit=['',''],minT=null,down=null;
  run(mode,sg,0,20*20,i=>{for(let k=0;k<2;k++){D._toWorld(dev,A.copy(v.tip[k]));const q=depth(e.model,A);if(q.d>mx[k]){mx[k]=q.d;hit[k]=q.n;}}
   for(let k=0;k<2;k++)for(let j=0;j<=20;j++){ // limb pieces against her
     A.lerpVectors(v.elbow[k],v.wrist[k],j/20);D._toWorld(dev,A);const q=depth(e.model,A);if(q.d>0.01)(t.push([i,k,q.n,+q.d.toFixed(3)]));}});
  R.push(['bough',h,mode,'tip deepest cm',mx.map(x=>+(x*100).toFixed(1)),hit,'limb in her',t.length,t.slice(0,3),'n.tip',v.n.tip]);}
console.log(JSON.stringify(R));

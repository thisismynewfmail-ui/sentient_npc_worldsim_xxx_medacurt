import { CFG, THREE, D, dev, game, sit, run } from './_device.mjs';
const R=[],inv=new THREE.Matrix4(),W=new THREE.Vector3(),A=new THREE.Vector3(),P0=new THREE.Vector3();
// depth of a world point in each box of her body
function hit(m,p,out){m.group.traverse(o=>{if(!o.isMesh||!o.geometry.userData.boxes)return;let q=o;while(q&&!m.j[q.name])q=q.parent;for(const b of o.geometry.userData.boxes){if(Math.min(...b.s)<0.35||b.rot)continue;inv.copy(o.matrixWorld).invert();W.copy(p).applyMatrix4(inv);const e=['x','y','z'].map((k,i)=>b.s[i]/2-Math.abs(W[k]-b.c[i]));const d=Math.min(...e)*m.s*100;if(d>0){const n=q?q.name:'?';out[n]=Math.max(out[n]||0,+d.toFixed(1));}}});}
function dist(m,p){let best=[9,''];m.group.traverse(o=>{if(!o.isMesh||!o.geometry.userData.boxes)return;let q=o;while(q&&!m.j[q.name])q=q.parent;for(const b of o.geometry.userData.boxes){if(Math.min(...b.s)<0.35||b.rot)continue;inv.copy(o.matrixWorld).invert();W.copy(p).applyMatrix4(inv);const e=['x','y','z'].map((k,i)=>Math.max(0,Math.abs(W[k]-b.c[i])-b.s[i]/2));const d=Math.hypot(...e)*m.s;if(d<best[0])best=[d,q?q.name:'?'];}});return best;}
const v0=()=>dev.vis;
// the line: every vertex of its two spans, in every state
let e;const all={};
for(const h of [1.5,1.67,1.92])for(const l of ['slim','broad and long-haired','dress'])for(const [m,g] of [['endure',0],['struggle',1],['fever',0]]){e=sit(0,h,l);dev.st.line=1;const o={};run(m,g,0,100,i=>{if(i%9)return;const v=v0(),T=v.ties,G=T.geo||T.mesh.geometry,PP=G.attributes.position;const per=PP.count/4;for(let k=per*2;k<PP.count;k++){A.fromBufferAttribute(PP,k);T.mesh.localToWorld(A);hit(e.model,A,o);}});for(const k in o)all[k]=Math.max(all[k]||0,o[k]);}
R.push(['line: deepest in her, cm, by part, 27 cases',all]);
const v=v0();
const tipd=()=>[0,1].map(k=>{D._toWorld(dev,A.copy(v.tip[k]));const d=dist(e.model,A);return (d[0]*100).toFixed(1)+' '+d[1];});
for(const h of [1.5,1.67,1.92])for(const l of ['slim','broad and long-haired','dress']){e=sit(0,h,l);dev.st.bough=0;run('endure',0,0,40);dev.st.bough=1;let mn=[9,9];run('endure',0,0,20*14,()=>[0,1].forEach(k=>{D._toWorld(dev,A.copy(v.tip[k]));mn[k]=Math.min(mn[k],dist(e.model,A)[0]*100);}));const w=v.s.down;const a=tipd();dev.st.bough=2;run('endure',0,0,20);const b=tipd();run('endure',0,0,200);R.push([h,l,'waits at',w,a,'tapped',b,'after 11 s down =',v.s.down]);}
const go=(tag,f)=>{dev.st.bough=0;dev.st.bind=0;dev.st.on=true;dev.pw=0.9;run('endure',0,0,200);dev.st.bough=1;run('endure',0,0,100);const k=v.s.down;f();run('endure',0,0,240);R.push([tag,'at 5 s',+k.toFixed(2),'12 s later',+v.s.down.toFixed(2),'wrist',v.wrist[0].toArray().map(x=>+x.toFixed(2))]);};
go('stopped (bough 0)',()=>{dev.st.bough=0;});go('latched',()=>{dev.st.bind=1;dev.st.bough=0;});go('pinned',()=>{dev.st.bind=2;dev.st.bough=0;});go('power gone',()=>{dev.pw=0;});
dev.pw=0.9;dev.st.bind=0;dev.st.bough=0;run('endure',0,0,200);dev.st.bough=1;run('endure',0,0,220);dev.st.bough=3;run('endure',0,0,20);R.push(['missed',tipd(),'drop falls',v.shed]);dev.st.bough=0;run('endure',0,0,200);
const C=i=>Array.from(v.gems.instanceColor.array.slice(i*3,i*3+3)).map(x=>+x.toFixed(2));dev.st.ch=0;run('endure',0,0,40);const c0=C(24);dev.st.ch=2;run('endure',0,0,40);R.push(['tip colour ch 0 / 2',c0,C(24),'dust',v.s.dust]);
// the wheel: counts
const M=new THREE.Matrix4(),cnt=()=>{let n=0;for(let i=12;i<24;i++){v.gems.getMatrixAt(i,M);if(Math.abs(M.elements[5])+Math.abs(M.elements[4])+Math.abs(M.elements[0])>1e-6)n++;}return n;};
const o=[];for(const k of [0,1,5,12,11,3]){dev.st.vi=k;run('endure',0,0,20*3*Math.max(1,12));o.push([k,cnt()]);}R.push(['vials shown for vi',o]);
console.log(JSON.stringify(R));

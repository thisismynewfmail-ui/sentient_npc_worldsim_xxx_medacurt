import { CFG, THREE, D, dev, game, sit, run } from './_device.mjs';
const R=[],inv=new THREE.Matrix4(),W=new THREE.Vector3(),A=new THREE.Vector3();
function dist(m,p){let best=[9,''];m.group.traverse(o=>{if(!o.isMesh||!o.geometry.userData.boxes)return;let q=o;while(q&&!m.j[q.name])q=q.parent;for(const b of o.geometry.userData.boxes){if(Math.min(...b.s)<0.35||b.rot)continue;inv.copy(o.matrixWorld).invert();W.copy(p).applyMatrix4(inv);const e=['x','y','z'].map((k,i)=>Math.max(0,Math.abs(W[k]-b.c[i])-b.s[i]/2));const d=Math.hypot(...e)*m.s;if(d<best[0])best=[d,q?q.name:'?'];}});return best;}
const mk=(h,look)=>{const e=sit(0,h,look);run('endure',0,0,40);return e;};
mk(1.67,'slim');const v=dev.vis;
function dose(e,tag,mode,sg,at){dev.st.dose=(dev.st.dose|0)+1;let mn=[[9,''],[9,'']],when=[0,0],tipCol=null;run(mode,sg,0,20*19,i=>{if(at)at(i);for(let k=0;k<2;k++){D._toWorld(dev,A.copy(v.tip[k]));const d=dist(e.model,A);if(d[0]<mn[k][0]){mn[k]=d;when[k]=i/20;}}if(v.n.tip&&!tipCol)tipCol=i/20;});
 R.push([tag,'closest tip-to-her cm',mn.map(x=>(x[0]*100).toFixed(1)+' '+x[1]),'at s',when,'glass goes clear at',tipCol,'pose down',v.s.down.toFixed(2)]);run('endure',0,0,30);}
for(const h of [1.5,1.67,1.92])for(const l of ['slim','broad and long-haired','dress']){const e=mk(h,l);dose(e,h+' '+l+' endure','endure',0);dose(e,h+' '+l+' struggle','struggle',1);}
const e=mk(1.67,'slim');
dose(e,'player withdraws the line at 3 s (st.line 0)','endure',0,i=>{if(i===60)dev.st.line=0;});dev.st.line=1;
dose(e,'pw 0 at 5 s','endure',0,i=>{if(i===100)dev.pw=0;});R.push(['pw',dev.pw]);dev.pw=0.9;
dose(e,'bound at 5 s','endure',0,i=>{if(i===100)dev.st.bind=1;});dev.st.bind=0;run('endure',0,0,80);
// tips' colour in each state
const C=()=>Array.from(v.gems.instanceColor.array.slice(18*3,18*3+3)).map(x=>+x.toFixed(2));R.push(['tip colour',C()]);
dev.st.press=1;run('endure',0,0,200);R.push(['press on: uI',v.col.uI,v.gem.uI,'level',v.col.uLevel]);
dev.st.on=false;const b0=v.s.beat,s0=v.s.stroke;run('endure',0,0,200);R.push(['off: beat moved',v.s.beat-b0,'stroke',v.s.stroke-s0,'glow',v.col.uI,v.gem.uI,v.mark.uI,v.gdv&&v.gdv.uI]);
const b1=v.s.beat,s1=v.s.stroke,w1=v.wrist[0].clone();run('endure',0,0,40);R.push(['off settled: beat',v.s.beat-b1,'stroke',v.s.stroke-s1,'wrist',w1.distanceTo(v.wrist[0])]);
console.log(JSON.stringify(R));

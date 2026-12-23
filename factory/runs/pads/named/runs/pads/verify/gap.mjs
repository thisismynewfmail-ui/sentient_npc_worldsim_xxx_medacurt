// exact-ish gaps (0.002 m sampling of small triangles): the stool's legs to everything else; each trough hide rib to the cage
import {pathToFileURL} from 'node:url';
const B=await import(pathToFileURL(process.argv[2]+'/js/hollow/biomech.js'));const THREE=await import(pathToFileURL(process.argv[2]+'/lib/three.module.min.js'));
function comps(g){const p=g.attributes.position,ix=g.index.array,par=Array.from({length:p.count},(_,i)=>i),f=i=>{while(par[i]!==i)i=par[i]=par[par[i]];return i},m=new Map();
 for(let i=0;i<p.count;i++){const k=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>Math.round(v*1e5)).join();if(m.has(k))par[f(i)]=f(m.get(k));else m.set(k,i)}
 for(let t=0;t<ix.length;t+=3){par[f(ix[t])]=f(ix[t+1]);par[f(ix[t+1])]=f(ix[t+2])}
 const c=new Map();for(let t=0;t<ix.length;t+=3){const r=f(ix[t]);if(!c.has(r))c.set(r,[]);c.get(r).push([0,1,2].map(k=>new THREE.Vector3().fromBufferAttribute(p,ix[t+k])))}return [...c.values()]}
const P=new THREE.Vector3(),Q=new THREE.Vector3(),T=new THREE.Triangle();
function gap(A,Bt){let b=9;const box=new THREE.Box3();const bb=Bt.map(t=>new THREE.Box3().setFromPoints(t));for(const t of A){const e=Math.max(t[0].distanceTo(t[1]),t[1].distanceTo(t[2]),t[0].distanceTo(t[2])),n=Math.max(1,Math.min(10,Math.ceil(e/0.004)));
 for(let i=0;i<=n;i++)for(let j=0;j<=n-i;j++){P.copy(t[0]).multiplyScalar(1-(i+j)/n).addScaledVector(t[1],i/n).addScaledVector(t[2],j/n);Bt.forEach((s,k)=>{if(bb[k].distanceToPoint(P)>=b)return;T.set(...s);T.closestPointToPoint(P,Q);b=Math.min(b,P.distanceTo(Q))})}}return b}
const mm=v=>(v*1000).toFixed(1);
for(const q of [1,.45])for(const o of [{seed:3},{seed:9},{seed:37},{seed:5,w:0.6,d:0.6},{seed:5,w:0.44,d:0.44}]){const s=B.seatGeo('stool',{q,...o}),C=comps(s.frame),pad=comps(s.pad).flat();
 const leg=c=>Math.min(...c.flat().map(v=>v.y))<0.05;const legs=C.filter(leg),rest=C.filter(c=>!leg(c)).flat();
 console.log('stool q',q,JSON.stringify(o),'leg->bone mm',legs.map(l=>mm(gap(l,rest))).join(' '),' leg->pad mm',legs.map(l=>mm(gap(l,pad))).join(' '))}
for(const seed of [3,9,37,74]){const s=B.seatGeo('trough',{seed}),C=comps(s.frame),h=0.5;const is=c=>{const f=c.flat();const xs=f.map(v=>v.x),zs=f.map(v=>v.z),ys=f.map(v=>v.y);return Math.min(...ys)>h-0.06&&Math.max(...xs)-Math.min(...xs)>0.6&&Math.max(...zs)-Math.min(...zs)<0.12};
 const R=C.filter(is),rest=C.filter(c=>!is(c)).flat();console.log('trough',seed,'ribs',R.length,'rib->cage mm',R.map(r=>mm(gap(r,rest))).join(' '))}

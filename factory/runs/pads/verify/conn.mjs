// node conn.mjs <web root>: which parts of a seat's bone hang free (no surface within 6 mm of the rest)
import {pathToFileURL} from 'node:url';
const B=await import(pathToFileURL(process.argv[2]+'/js/hollow/biomech.js'));
function comps(g){const p=g.attributes.position,ix=g.index.array,par=Array.from({length:p.count},(_,i)=>i),f=i=>{while(par[i]!==i)i=par[i]=par[par[i]];return i};const m=new Map();
 for(let i=0;i<p.count;i++){const k=[p.getX(i),p.getY(i),p.getZ(i)].map(v=>Math.round(v*1e5)).join();if(m.has(k))par[f(i)]=f(m.get(k));else m.set(k,i)}
 for(let t=0;t<ix.length;t+=3){par[f(ix[t])]=f(ix[t+1]);par[f(ix[t+1])]=f(ix[t+2])}
 const c=new Map();for(let t=0;t<ix.length;t+=3){const r=f(ix[t]);if(!c.has(r))c.set(r,[]);const T=[0,1,2].map(k=>[p.getX(ix[t+k]),p.getY(ix[t+k]),p.getZ(ix[t+k])]);
  const l=c.get(r),e=Math.max(...[[0,1],[1,2],[0,2]].map(([a,b])=>Math.hypot(...T[a].map((v,k)=>v-T[b][k])))),n=Math.max(1,Math.min(14,Math.ceil(e/0.008)));
  for(let i=0;i<=n;i++)for(let j=0;j<=n-i;j++)l.push(T[0].map((v,k)=>v+(T[1][k]-v)*i/n+(T[2][k]-v)*j/n))}
 return [...c.values()]}
for(const t of Object.keys(B.SEAT_DEFS))for(const seed of [3,9,37]){const s=B.seatGeo(t,{q:1,seed});const C=comps(s.back?s.back:s.frame);const all=[['frame',comps(s.frame)]];if(s.back)all.push(['back',comps(s.back)]);
 for(const [n,C] of all){const S=0.02,grid=new Map();C.forEach((l,i)=>l.forEach(q=>{const k=q.map(v=>Math.floor(v/S)).join();if(!grid.has(k))grid.set(k,[]);grid.get(k).push([i,q])}));
 const par=C.map((_,i)=>i),f=i=>par[i]===i?i:(par[i]=f(par[i])),near=C.map(()=>9);
 C.forEach((l,i)=>l.forEach(q=>{const c=q.map(v=>Math.floor(v/S));for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(let d=-1;d<2;d++)for(const [j,r] of grid.get([c[0]+a,c[1]+b,c[2]+d].join())||[]){if(j===i)continue;const h=Math.hypot(q[0]-r[0],q[1]-r[1],q[2]-r[2]);near[i]=Math.min(near[i],h);if(h<0.008)par[f(i)]=f(j)}}));
 const G=new Map();C.forEach((l,i)=>{const r=f(i);if(!G.has(r))G.set(r,[]);G.get(r).push(i)});
 const out=[...G.values()].sort((a,b)=>b.length-a.length).slice(1).map(g=>{const q=g.flatMap(i=>C[i]);const lo=[0,1,2].map(k=>q.reduce((m,v)=>Math.min(m,v[k]),9).toFixed(2)),hi=[0,1,2].map(k=>q.reduce((m,v)=>Math.max(m,v[k]),-9).toFixed(2));return g.length+'@['+lo+'..'+hi+'] '+(1000*Math.min(...g.map(i=>near[i]))).toFixed(0)+'mm'});
 console.log(t,n,seed,'parts',C.length,'free groups',out.length,out.join(' | '))}}

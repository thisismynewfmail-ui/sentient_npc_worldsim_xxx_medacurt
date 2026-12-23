// is the mirrored station's geometry sound? vertex normals against face normals, for '' and 'm'
import { register } from 'node:module';
const W=process.argv[2];
register('data:text/javascript,'+encodeURIComponent(`export function resolve(s,c,n){return s==='three'?{url:'file://${W}/web/lib/three.module.min.js',shortCircuit:true}:n(s,c)}`));
const K=(await import('file://'+W+'/web/js/hollow/kind_throatway.js')).default;
for (const v of ['','m']) { const P=K.parts(1,v); for (const p in P) for (const m in P[p]) { let good=0,bad=0,noidx=0; for (const g of P[p][m]) { const a=g.attributes.position.array,n=g.attributes.normal.array,ix=g.index?g.index.array:null; if(!ix) noidx++; const N=ix?ix.length:a.length/3;
 for(let i=0;i+2<N;i+=3){const [A,B,C]=[0,1,2].map(k=>(ix?ix[i+k]:i+k)*3);const e=[0,1,2].map(k=>a[B+k]-a[A+k]),f=[0,1,2].map(k=>a[C+k]-a[A+k]);const c=[e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]];const l=Math.hypot(...c);if(l<1e-9)continue;const d=[0,1,2].reduce((s,k)=>s+c[k]/l*(n[A+k]+n[B+k]+n[C+k])/3,0);d>0?good++:bad++;}}
 console.log(v||'plain',p+'.'+m,'faces whose normals agree',good,'against',bad,'unindexed',noidx);}}

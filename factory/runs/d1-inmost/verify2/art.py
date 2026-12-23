import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K, re
ctx=K.Ctx("inmost",5)
# expose arteries by patching the copied js only
tmp=K._js_copy(); p=os.path.join(tmp,"js/hollow/kind_inmost.js"); s=open(p).read(); s=s.replace("function arteries(q) {","export function arteries(q) {"); open(p,"w").write(s)
print(ctx.node(r"""
import { muscle, arteries } from './js/hollow/kind_inmost.js';
const res={};
for (const q of [1,0.45]) for (const sq of [0,0.072]) {
 const M=muscle(q), A=arteries(q), P=M.attributes.position.array.slice(), N=M.attributes.normal.array, W=M.attributes.aW.array, I=M.index.array;
 for (let i=0;i<P.length/3;i++) for(let k=0;k<3;k++) P[i*3+k]-=N[i*3+k]*sq*W[i];
 const a=A.attributes.position.array, n=A.attributes.position.count, o=[0,1.55,0]; let above=0,below=0,maxAbove=0,floatN=0;
 // group rings by uv y? use vertices with the crest: uv.x mid; simple: every vertex
 const hist=[];
 for (let v=0; v<n; v+=1){ const u=A.attributes.uv; const d=[a[v*3]-o[0],a[v*3+1]-o[1],a[v*3+2]-o[2]], L=Math.hypot(...d); d[0]/=L;d[1]/=L;d[2]/=L; let best=1e9,hit=-1;
  for (let i=0;i<I.length;i+=3){ const A0=I[i]*3,B=I[i+1]*3,C=I[i+2]*3; const e1=[P[B]-P[A0],P[B+1]-P[A0+1],P[B+2]-P[A0+2]],e2=[P[C]-P[A0],P[C+1]-P[A0+1],P[C+2]-P[A0+2]]; const h=[d[1]*e2[2]-d[2]*e2[1],d[2]*e2[0]-d[0]*e2[2],d[0]*e2[1]-d[1]*e2[0]], de=e1[0]*h[0]+e1[1]*h[1]+e1[2]*h[2]; if(Math.abs(de)<1e-12)continue; const s=[o[0]-P[A0],o[1]-P[A0+1],o[2]-P[A0+2]], uu=(s[0]*h[0]+s[1]*h[1]+s[2]*h[2])/de; if(uu<-1e-6||uu>1.000001)continue; const qv=[s[1]*e1[2]-s[2]*e1[1],s[2]*e1[0]-s[0]*e1[2],s[0]*e1[1]-s[1]*e1[0]], vv=(d[0]*qv[0]+d[1]*qv[1]+d[2]*qv[2])/de; if(vv<-1e-6||uu+vv>1.000001)continue; const t=(e2[0]*qv[0]+e2[1]*qv[1]+e2[2]*qv[2])/de; if(t>0.2 && Math.abs(t-L)<Math.abs(best-L))best=t; }
  hist.push(L-best);
 }
 // rings: split where aT/uv.x returns to 0
 const ux=A.attributes.uv.array; let r=[],rings=0,under=0,clear=0,sum=[];
 const flush=()=>{ if(!r.length)return; rings++; const mx=Math.max(...r),mn=Math.min(...r); if(mx<0.0)under++; if(mn>0)clear++; sum.push(mx); r=[]; };
 for(let v=0;v<n;v++){ if(ux[v*2]===0) flush(); r.push(hist[v]); } flush();
 sum.sort((x,y)=>x-y); res[q+'/'+sq]={rings,under,clear,med:sum[sum.length>>1],p95:sum[Math.floor(sum.length*.95)],max:sum[sum.length-1]};
}
console.log(JSON.stringify(res));
""",timeout=280))

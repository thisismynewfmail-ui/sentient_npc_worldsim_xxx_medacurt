"""Triangles of each builder call in kind_galley.js by source line (near)."""
import sys, os, re, tempfile, shutil, subprocess
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look")
import _mods
R=os.getcwd(); tmp=tempfile.mkdtemp(prefix="tri_")
three=_mods.copy(R,tmp)
b=os.path.join(tmp,"hollow","biomech.mjs"); t=open(b).read()
open(os.path.join(tmp,"hollow","bio0.mjs"),"w").write(t.replace("biomech.mjs","bio0.mjs"))
names=re.findall(r"^export (?:function|const) (\w+)",t,re.M)
wrapn=[n for n in "sweep latheX rootFlare boneKnot webbing ribBand longBone vertebralArch collarAt sac torus sph tubeGrid plates tendonWrap carapace conduit seatGeo spar".split()]
open(b,"w").write("import * as B from './bio0.mjs';\nexport * from './bio0.mjs';\nglobalThis.__T={};let deep=0;\nconst cnt=(g)=>!g?0:g.isBufferGeometry?(g.index?g.index.count:g.attributes.position.count)/3:Object.values(g).reduce((a,x)=>a+(x&&x.isBufferGeometry?cnt(x):0),0);\nconst W=(n,f)=>function(...a){deep++;const g=f(...a);deep--;if(!deep){const l=(new Error().stack.split('\\n')[2]||'').match(/:(\\d+):\\d+\\)?$/);const k=(l?l[1]:'?')+' '+n;(globalThis.__T[k]=globalThis.__T[k]||[0,0])[0]+=cnt(g);globalThis.__T[k][1]++;}return g;};\n"+"".join("export const %s=W('%s',B.%s);\n"%(n,n,n) for n in wrapn))
open(os.path.join(tmp,"t.mjs"),"w").write("""
const K=(await import('./hollow/kind_galley.mjs')).default; const T=globalThis.__T;
const D={S:{g:{},m:{}}};
const sum=()=>{const o=Object.entries(T).map(([k,v])=>[+k.split(' ')[0],k,v]);o.sort((a,b)=>a[0]-b[0]);let s=0;for(const x of o){s+=x[2][0];console.log(String(x[2][0]).padStart(6),'x'+x[2][1],x[1]);}console.log('TOTAL',s);for(const k in T)delete T[k];};
const near=K.parts(1);sum();const c=(g)=>(g.index?g.index.count:g.attributes.position.count)/3;
for(const m in near.base)console.log(m,near.base[m].reduce((a,g)=>a+c(g),0),near.base[m].reduce((a,g)=>a+g.attributes.position.count,0));
const far=K.parts(.45);for(const k in T)delete T[k];let ft=0,fv=0;for(const m in far.base){ft+=far.base[m].reduce((a,g)=>a+c(g),0);fv+=far.base[m].reduce((a,g)=>a+g.attributes.position.count,0);}console.log('far static',ft,'verts',fv);
if(K._shapes){K._shapes(D.S.g);sum();for(const k in D.S.g)console.log(k,c(D.S.g[k]));}
""")
r=subprocess.run(["node",os.path.join(tmp,"t.mjs")],capture_output=True,text=True); print(r.stdout,r.stderr[-1500:]); shutil.rmtree(tmp)

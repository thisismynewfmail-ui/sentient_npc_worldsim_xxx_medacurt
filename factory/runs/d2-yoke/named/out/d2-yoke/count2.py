import sys,re,os,shutil,subprocess,tempfile
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke/clone/tests"); sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke/clone")
import kinds as K
ctx=K.Ctx("yoke",seed=1)
src=ctx.js("kind")
names=re.search(r"import \{([^}]*)\} from './biomech.js'",src).group(1)
js="""
import * as B from './js/hollow/biomech.js';
import K from './js/hollow/kind_yoke_c.js';
"""
wrap="import * as B from './biomech.js';\nexport const CNT={};export const st={d:0};\n"
for n in [x.strip() for x in names.split(",")]:
    if n in("c01","rawCol","setHex","pathArc","mergeX"): wrap+="export const %s=B.%s;\n"%(n,n)
    else: wrap+="export const %s=(...a)=>{st.d++;let r;try{r=B.%s(...a);}finally{st.d--;}if(!st.d){const ln=(new Error().stack.split('\\n')[2]||'').match(/:(\\d+):\\d+/);const k='%s:'+(ln?ln[1]:'');const c=(g)=>g&&g.index?g.index.count/3:g&&g.attributes?g.attributes.position.count/3:0;let t=0;if(r.attributes)t=c(r);else for(const q in r)t+=c(r[q]);CNT[k]=(CNT[k]||0)+t;}return r;};\n"%(n,n,n)
open("/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke/clone/web/js/hollow/bm_count.js","w").write(wrap)
open("/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke/clone/web/js/hollow/kind_yoke_c.js","w").write(src.replace("'./biomech.js'","'./bm_count.js'"))
try:
    print(ctx.node("import K from './js/hollow/kind_yoke_c.js';import {CNT} from './js/hollow/bm_count.js';K.parts(1);const a=Object.entries(CNT).sort((x,y)=>y[1]-x[1]).slice(0,34);for(const k in CNT)delete CNT[k];K.parts(.45);console.log(JSON.stringify([a,Object.entries(CNT).sort((x,y)=>y[1]-x[1]).slice(0,16)]))"))
finally:
    os.remove("/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke/clone/web/js/hollow/bm_count.js");os.remove("/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke/clone/web/js/hollow/kind_yoke_c.js")

import re,os,sys,subprocess,tempfile
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look")
import _mods
D="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/draft/web/js/hollow/"
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon"
with tempfile.TemporaryDirectory() as t:
    _mods.copy(W,t,[D+"kind_lexicon.js",D+"pose_lexicon.js"])
    p=t+"/hollow/kind_lexicon.mjs"; L=open(p).read().split("\n")
    for i,l in enumerate(L):
        L[i]=re.sub(r"\b(bone|chitin|sinew|glow)\.push\(",r"LOG(%d,\1,"%(i+1),l)
    s="\n".join(L)+"\nexport const T={};function LOG(n,a,...g){for(const x of g){a.push(x);const k=n;T[k]=(T[k]||0)+(x.index?x.index.count:x.attributes.position.count)/3;}}\nexport {shapes};"
    s=s.replace("function shapes(","function shapes("); open(p,"w").write(s)
    open(t+"/x.mjs","w").write("import * as K from './hollow/kind_lexicon.mjs';for(const q of [1,.45]){for(const k in K.T)delete K.T[k];K.default.parts(q);console.log(q,Object.values(K.T).reduce((a,b)=>a+b),JSON.stringify(K.T));}const g={};K.shapes(g);for(const k in g)console.log(k,g[k].index?g[k].index.count/3:0);")
    r=subprocess.run(["node",t+"/x.mjs"],capture_output=True,text=True); print(r.stdout,r.stderr[-1500:])
    if len(sys.argv)>1:
        pass

"""an angry ring over a session: how many stutters; one angry woman among strangers; tied ring with one angry"""
import sys,random
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-lung"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from sentient.hollow import social as SOC
def run(seed,mode,secs=390):
    random.seed(seed); bed=TK.Run("lung",seed,verbose=False).ctx().bed(mind=True)
    six=[bed.put("rested",days=2.0) for _ in range(6)]
    for h in six: h.med.setdefault("grade",{})["nerve"]=0.6
    if "tied" in mode:
        for i,a in enumerate(six):
            for b in six[i+1:]: SOC.bond(bed.H,a.nid,b.nid,0.7,bed.now if hasattr(bed,"now") else 5000)
    who=six if "all" in mode else six[:2] if "two" in mode else six[:1] if "one" in mode else []
    rh=[];sh=0
    for i in range(secs//3):
        for h in who: h.set(anger=0.7,fear=0.1)
        if "by" in mode:
            for h in six: h.ah["by"]="alien1"
        bed.run(3); rh.append(bed.eco["line"]["rhythm"]); sh+=sum(h.mode=="strike" for h in six if h.held)
    return bed.dev["st"]["stut"],round(sum(rh)/len(rh),2),round(sh/len(rh)/6,3)
for m in ("by","one","two","all","tied one","tied all"):
    print(m,[run(s,m) for s in (21,77,405)],flush=True)

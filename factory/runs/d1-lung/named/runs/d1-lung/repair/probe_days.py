"""An untouched ring by how long its women have been held (rested, no hush), nerve 0.6 as the entry gate asks; near and far."""
import os, sys, random
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-lung"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
def run(seed,secs=390,out=False,**over):
    random.seed(seed); bed=TK.Run("lung",seed,verbose=False).ctx().bed(mind=True)
    six=[bed.put("rested",out=out,**over) for _ in range(6)]
    for h in six: h.med.setdefault("grade",{})["nerve"]=0.6
    rh=[]; st=0; tot=0
    for i in range(secs//3):
        bed.run(3); rh.append(bed.eco["line"]["rhythm"])
        for h in six:
            if h.held and h.n: tot+=1; st+=h.mode=="strike"
    return bed.dev["st"]["stut"],sum(rh)/len(rh),rh[-1],st/max(1,tot)
for days in (float(x) for x in os.environ.get("DAYS","2,8").split(",")):
    for ov in ({}, {"fear":0.1}):
        o=[run(s,days=days,**ov) for s in (21,77,405)]
        print("days",days,ov,"stutters a session",[x[0] for x in o],"mean rhythm",["%.2f"%x[1] for x in o],"last",["%.2f"%x[2] for x in o],"striking share",["%.2f"%x[3] for x in o],flush=True)
print("far:",["%.2f"%run(s,out=True)[1] for s in (21,77,405)])

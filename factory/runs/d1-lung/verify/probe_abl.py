"""What sets the ring off: scores of an untouched rested ring over its first minute, and the ring by temper; ablation of the stranger's pull."""
import os, sys, random
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-lung-server"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from sentient.hollow import dev_lung as DL
seed=int(os.environ.get("FUZZ_SEED","21"))
L=type(TK.D.KINDS["lung"])
orig=L.scores; o_feel=L.feel
rows=[]
def ring(who,over=None,secs=330,label=""):
    random.seed(seed); ctx=TK.Run("lung",seed,verbose=False).ctx(); bed=ctx.bed(mind=True)
    six=[bed.put(who,**(over or {})) for _ in range(6)]
    rh=[]; first=None
    for i in range(secs//3):
        bed.run(3); rh.append(bed.eco["line"]["rhythm"])
    notes={k:v.get("strike") for k,v in (bed.hive.get("notes") or {}).items() if v.get("strike")}
    print(label or who,"stutters",bed.dev["st"]["stut"],"mean rhythm %.2f"%(sum(rh)/len(rh)),"notes",notes,flush=True)
    return bed,six
def spy(self,c,d,cm,now):
    s=orig(self,c,d,cm,now); rows.append((now,round(d["resist"],2),round(c["stub"],2),round(cm.get("lung_tie",0),2),round(c["Ag"],2),round(c["F"],2),{k:round(v,2) for k,v in s.items()})); return s
L.scores=spy
ring("rested",secs=60); 
for x in rows[::max(1,len(rows)//16)]: print("  t%.0f resist %.2f stub %.2f tie %.2f anger %.2f fear %.2f %s"%(x[0]-5000,x[1],x[2],x[3],x[4],x[5],x[6]))
L.scores=orig
ring("rested",dict(anger=0.0,fear=0.0),label="rested, no anger or fear at the start")
ring("rested",dict(anger=0.2),label="rested, anger 0.2")
def feel(self,H,n,ah,rt,cm,c,now,dt):
    o_feel(self,H,n,ah,rt,cm,c,now,dt)
    if cm.get("lung_tie"): cm["lung_tie"]=max(0.0,(cm["lung_tie"]-0.35)/0.65)
L.feel=feel
ring("rested",label="ablation: the pull is her tie alone (the design's 0.4 x tie)")
L.feel=o_feel

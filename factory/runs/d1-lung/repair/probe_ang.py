"""anger, modes and strike of an untouched ring over a session."""
import sys,random
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-lung/repair")
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-lung"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from sentient.hollow import dev_lung as DL
L=type(TK.D.KINDS["lung"]); o=L.scores; rows=[]
def spy(self,c,d,cm,now):
    s=o(self,c,d,cm,now); rows.append((now-5000,c["Ag"],c["stub"],c["F"],d["resist"],d["endure"],cm.get("lung_tie",0),c["held_a"]/1200,s)); return s
L.scores=spy
random.seed(21); bed=TK.Run("lung",21,verbose=False).ctx().bed(mind=True)
six=[bed.put("rested",days=float(sys.argv[1])) for _ in range(6)]
for i in range(130):
    bed.run(3)
for r in rows[::max(1,len(rows)//25)]: print("t%.0f Ag %.2f stub %.2f F %.2f resist %.2f endure %.2f tie %.2f days %.1f"%r[:8], {k:round(v,2) for k,v in r[8].items()})
import collections
print(max(r[1] for r in rows), "stut", bed.dev["st"]["stut"], "excess anger", max(r[1]-0.45*r[2] for r in rows))
print([round(n.mind.emotions.get("anger",0),2) if hasattr(n,"mind") and hasattr(n.mind,"emotions") else None for n in [h.n for h in six]])

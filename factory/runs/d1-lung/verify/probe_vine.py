import sys, random
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-lung-server"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from sentient.hollow import economy as ECO
ctx=TK.Run("lung",9,verbose=False).ctx()
Q=dict(fear=0.0,anger=0.0,nausea=0.0)
def run(still):
    random.seed(1); bed=ctx.bed(mind=False,others=("vine",)); six=[bed.put("rested",**Q) for _ in range(6)]; bed.run(5)
    if still:
        for v in ("decouple","valve1","valve2","valve3"): assert bed.act(v).ok
    a=bed.made("gel")
    for _ in range(4):
        for h in six: h.set(**Q)
        bed.run(50)
    v=bed.k.vals(bed.H,bed.hive,bed.dev,0,six[0].n,six[0].sm)
    print("stilled" if still else "breathing","gel made in 4 gh: %.4f"%(bed.made("gel")-a),"panel says vines",v["vines"],"eco.pacers",bed.eco["pacers"])
run(False); run(True)

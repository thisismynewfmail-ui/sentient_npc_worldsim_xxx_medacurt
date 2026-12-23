import sys
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-tally-server"
sys.path[:0]=[W+"/tests",W]
import kinds as K
from sentient.hollow import ambient as A
ctx=K.Ctx("tally",seed=3)
b=ctx.bed(others=("cradle",)); h=b.put("rested",dev=b.other("cradle")); b.far(5.0)
fn=[n for n in dir(A) if callable(getattr(A,n)) and getattr(getattr(A,n),"__module__","")==A.__name__]
print(fn)
for n in ("record","update","beat","tick","settle","build"):
    f=getattr(A,n,None)
    if f:
        import inspect; print(n,inspect.signature(f))
import inspect
from sentient.hollow import kindspec as KS
o=b.other("cradle"); b.hive["devices"][b.dev["id"]]["on"]=True
o["hall"]=o["room"]=b.dev.get("hall"); o["deck"]=b.dev["deck"]; b.D.index_hive(b.hive)
for i in range(6):
    b.H.s.clock.t+=6; A.update(b.H,b.hive,b.now)
recs=A._recs(b.hive); print("tally occ",b.dev["occ"],"row amb",KS.SPECS["tally"]["amb"],"hall",b.dev.get("hall")); print("sights by deck",[r.get("sights") for r in recs])
b.dev["occ"]=["x"]; b.H.s.clock.t+=6; A.update(b.H,b.hive,b.now); print("with somebody in it (impossible):",[r.get("sights") for r in A._recs(b.hive)])

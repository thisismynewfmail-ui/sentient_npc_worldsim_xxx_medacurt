import sys, random
V="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-carousel-server"
sys.path[:0]=[V+"/tests",V]
import kinds as K
from sentient.hollow import cantor as C, alloc as A, economy as ECO, devices as D
GH,DAY=50.,1200.
def ctx(seed=3): return K.Ctx("carousel",seed=seed)
def drive(b, secs, near=True):
    t=0
    while t<secs:
        b.run(5.0,every=None); t+=5
def show(b,h): 
    e=b.hive["ledger"].get(h.nid) or {}
    return "held=%s t=%s c=%s"%(h.held, e.get("t"), (e.get("g") or {}).get("c"))
print("--- P1 regrade of a stale entry: does the Cantor's exit rule hold at once?")
c=ctx(); b=c.bed(others=("shelfward","berth"))
h=b.woman("rested")
b.hive["ledger"][h.nid]={"t":b.now-4*DAY if b.now>4*DAY else 1.0,"g":{k:.5 for k in("build","stamina","voice","nerve","mind")}|{"c":1.0}}
b.put(h)
b.run(10.0)
cs=C._cs(b.hive)
snap=C.snapshot(b.H,b.hive,b.now,cs)
D_=A._Decision(snap,b.now,random.Random(1))
print("now",b.now,"entry",b.hive["ledger"][h.nid]["t"],"fresh",D_.fresh(b.hive["ledger"][h.nid]))
print("exits after 10 s of 50:",[(e[0],e[1],e[2],e[3]) for e in A._exit_list(D_)])
mv=A.allocate(snap,b.now,random.Random(1),D=D_)
print("moves:",mv)
print("--- P1b newcomer control")
b=ctx().bed(others=("shelfward","berth")); h=b.put("rested"); b.run(10.0)
snap=C.snapshot(b.H,b.hive,b.now,C._cs(b.hive)); D_=A._Decision(snap,b.now,random.Random(1))
print([(e[0],e[2],e[3]) for e in A._exit_list(D_)])

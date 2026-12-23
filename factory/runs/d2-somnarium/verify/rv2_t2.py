from common import *
import hollowstand as HS, random
from collections import Counter
from sentient.hollow import cantor as C
random.seed(1)
H=HS.stand_h(); hive=HS.v2_hive(H,HS.load_plan()); HS.fill(H,hive,40,seed=1)
from sentient.hollow import background as BG
for i in range(300):
    HS.run(H,hive,10.0,dt=10.0); now=H.now()
    if i%30==29:
        snap=C.snapshot(H,hive,now)
        dd=A._Decision(snap,now,random.Random(1))
        c=[c for c in snap["cands"] if c["nid"]=="w5"][0]
        ex=[e for e in A._exit_list(dd) if e[1]=='w5']; allx=[(e[1],e[3],e[2]) for e in A._exit_list(dd)]
        print(round(now),c["kind"],c["st"],c.get("held_h"),c.get("moved_t"),c.get("ah"),c["med"],c.get("body"),c.get("roster"),c.get("group"),"pend",BG.pending(hive,"w5"))
        print('   EX',[e[2:4] for e in ex],'ALL',allx[:20],'open',A.exit_open(dd,c) if hasattr(A,'exit_open') else ''); print("   mv",[(m.nid,m.kind,m.dest,m.why) for m in A.allocate(snap,now,random.Random(1))][:12], snap["movers"])

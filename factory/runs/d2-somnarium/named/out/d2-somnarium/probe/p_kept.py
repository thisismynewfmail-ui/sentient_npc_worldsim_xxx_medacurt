from common import *
import hollowstand as HS, random
from sentient.hollow import cantor as C
random.seed(1); H=HS.stand_h(); hive=HS.v2_hive(H,HS.load_plan()); HS.fill(H,hive,40,seed=1)
soms=[d for d in hive["devices"].values() if d["kind"]=="somnarium"]
for i in range(400):
    HS.run(H,hive,5.0,dt=5.0)
    if i in (200,280,360):
        s=C.snapshot(H,hive,H.now()); Dn=A._Decision(s,H.now(),random.Random(1))
        print(i,{k:sum(p[3] for p in v) for k,v in Dn.free.items() if k in("berth","shelfward","somnarium","loom")}, s["movers"],
          [(c["nid"],c["dev"],round((H.now()-c["since"])/50,1),c["med"].get("strain"),c.get("ask"),c.get("appt")) for c in s["cands"] if c.get("kind")=="somnarium"], len(hive.get("moves") or ()), len(hive.get("orders") or ()),
          [e[:4] for e in A._exit_list(Dn)][:4], [d["id"] for d in soms])

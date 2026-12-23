from common import *
import hollowstand as HS, random
from collections import Counter
from sentient.hollow import cantor as C
KS.SPECS["shelfward"].update(live=True, session={"kind":"hold"}); A._PLANS.clear()
random.seed(1); H=HS.stand_h(); hive=HS.v2_hive(H,HS.load_plan()); HS.fill(H,hive,40,seed=1)
where=lambda: Counter((hive["devices"].get((H.s.npcs.index[i].get("taken") or {}).get("dev")) or {}).get("kind") for i in hive["captives"])
print(where(), "cantor",hive.get("cantor"), "units",len(hive.get("units") or ()))
for i in range(300):
    HS.run(H,hive,10.0,dt=10.0)
    if i%50==0 or i==299:
        now=H.now(); snap=C.snapshot(H,hive,now) if hasattr(C,"snapshot") else None
        print(round(now),len(hive["captives"]),dict(where()))
        if snap:
            print("  movers",snap["movers"], Counter(c.get("st") for c in snap["cands"]), "ros?",A.rosters_run(snap),"targets",A.shift_targets(snap,now))
            sl=[c for c in snap["cands"] if c["kind"]=="somnarium"]
            print("  sleepers",[(c["nid"],c["st"],round(c.get("held_h") or 0,1),c["med"].get("strain"),c.get("moved_t")) for c in sl][:4])
            dd=A._Decision(snap,now,random.Random(1)); print("  exits",[(e[1],e[2],e[3]) for e in A._exit_list(dd)][:6])
            mv=A.allocate(snap,now,random.Random(1)); print("  moves",[(m.nid,m.kind,m.why,m.via) for m in mv][:8])
print([e for e in (hive.get("log") or [])][-8:])
print({k:v for k,v in hive.items() if k in("orders","moves")})

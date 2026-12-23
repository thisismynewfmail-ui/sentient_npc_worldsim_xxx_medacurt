from common import *
import hollowstand as HS, random
from sentient.hollow import cantor as C, background as BG
random.seed(1)
H=HS.stand_h(); hive=HS.v2_hive(H,HS.load_plan()); HS.fill(H,hive,40,seed=1)
soms=[d for d in hive["devices"].values() if d["kind"]=="somnarium"]
real=A.allocate; realr=A.rosters
def wrap(name,f):
    def g(s,*a,**k):
        r=f(s,*a,**k); mv=r["moves"] if isinstance(r,dict) else r
        by={c["nid"]:c for c in s["cands"]}
        for m in mv:
            if m.kind=="somnarium":
                c=by[m.nid]; log.append((name,round(s["now"]),m.nid,"from",c["kind"],m.why,"strain",(c.get("med") or {}).get("strain"),"body",(c.get("body") or {}).get("energy"),"roster",c.get("roster"),c.get("group")))
        return r
    return g
log=[]
A.allocate=wrap("alloc",real); A.rosters=wrap("roster",realr)
for i in range(500): HS.run(H,hive,10.0,dt=10.0)
for l in log: print(l)

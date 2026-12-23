import sys,os
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
from sentient.hollow import economy as E
def _fail(H,hive,d,now):
    pw=hive["eco"]["power"]; pw["failed"][d]=True; pw["bank"][d]=0.0; pw["band"][d]="failed"; pw["fail_t"][d]=round(now,1)
E._fail=_fail
sys.argv=["x","--full"]
import test_hollow_controls_fuzz as T
o=T.twin_world
def tw(seed):
    H,hive=o(seed)
    hive["eco"]["line"]["charge"]=1.0
    for d in hive["devices"].values():
        if d["kind"]=="ignition": d.setdefault("st",{})["gnd"]=7; d["proc"]["c0"]=1.0; print("gallery occ",d["occ"],"deck",d.get("deck"))
    return H,hive
T.twin_world=tw
lv=T.twin_levers
def tl(H,hive,kinds):
    r=lv(H,hive,kinds); print("levers",[(x[0],x[3],round(x[5])) for x in r]); return r
T.twin_levers=tl
# judge the gallery's verbs whichever deck is dark
import hivetwin as HT
HS=T.HS
for d in (1,3):
    H,h=tw(900+d); E._fail(H,h,d-1,H.now())
    for nm in ("nothing","noise draw","slip","chain4","slip@200s","chain4@200s"):
        G=HS.clone(T.twin_ready(H)); gh=G.hives[h["id"]]
        did=[x for x,y in gh["devices"].items() if y["kind"]=="ignition"][0]
        def lever(*a,nm=nm):
            import random
            if nm=="noise draw": random.random()
            if nm[:4] in("slip","chai"):
                return T.lever_of(did,nm.split("@")[0],None,"tamper",[])(*a)
        w,b,t=HT.check(G,gh["id"],lever,200 if "@" in nm else 1200,seed=77); print("dark",d,nm,w[:3])

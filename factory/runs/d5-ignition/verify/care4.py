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
src=T.sec_care(["ignition"])
for d in (1,2,3):
    H,h=tw(900+d); E._fail(H,h,d-1,H.now()); T.twin_ready(H)
    for label,did,verb,place,tab,span in lv(H,h,["ignition"]):
        if verb in("chain4","slip"):
            for hold in (True,False):
                w,log=T.twin_check(H,h,did,verb,place,tab,24*50.0,77,hold); print("dark",d,verb,"hold" if hold else "cantor",log[:1],w[:3])

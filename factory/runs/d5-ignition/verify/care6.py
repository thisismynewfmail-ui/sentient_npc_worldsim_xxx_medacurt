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
H,h=tw(903); E._fail(H,h,2,H.now())
for nm in ("frame halt","dynamo jam","alarm only","ground","slot move"):
    G=HS.clone(T.twin_ready(H)); gh=G.hives[h["id"]]; kd=nm.split()[0]; hit=[]
    def lever(HH,hive,*a,nm=nm,kd=kd,hit=hit):
        if nm=="alarm only": hive["alarm"]=hive.get("alarm",0)+0.05; hit.append(1); return
        if nm=="ground": 
            for d in hive["devices"].values():
                if d["kind"]=="ignition": d["st"]["gnd"]=15
            hit.append(1); return
        if nm=="slot move": hive["eco"]["line"]["charge"]=0.0; hit.append(1); return
        did=[x for x,y in hive["devices"].items() if y["kind"]==kd][0]
        hit.append(E.sabotage(HH,hive,hive["devices"][did],{"halt":"stop","jam":"jam"}[nm.split()[1]],"p",HH.now()).get("ok"))
    try: w,b,t=HT.check(G,gh["id"],lever,200,seed=77); print(nm,hit,w[:4])
    except Exception as e: print(nm,type(e).__name__,e)

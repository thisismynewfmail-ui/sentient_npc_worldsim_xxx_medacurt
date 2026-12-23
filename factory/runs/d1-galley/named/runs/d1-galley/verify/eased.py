import sys,os
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import hollowstand as HS
from sentient.hollow import devices as D, economy as ECO, panel as P, dev_galley as G
H=HS.stand_h(); hive=HS.v2_hive(H)
dev=next((d for d in hive["devices"].values() if d["kind"]=="galley"),None) or HS.device(H,hive,"galley",deck=3)
ns=[]
for s in range(8):
    n=HS.woman(H,"w%d"%s,seed=s+3); print("in",s,HS.hold_in(H,hive,dev,n,s)); ns.append(n)
k=D.KINDS["galley"]
ECO.is_v2(hive); k.tile(H,dev,hive,push=False)
def show(t):
    n=ns[0]; v=k.vals(H,hive,dev,0,n,H.s.npcs.index.get(n.id))
    print(t,"| ship",v["shipped"],"pull",v["pull"],"rate",v["rate"],"word:",v["word"],"| rows",v["rows"],"sr",dev["st"]["sr"],"ship bits",dev["st"]["ship"],"| running",ECO.running(dev))
    print("   benches",v["benches"],"gain",v["gain"])
show("normal")
ns[0].d["ahold"]["ease"]="blood loss"; k.tile(H,dev,hive,push=False); show("eased")
a=dict(ns[0].d["ahold"]); print({x:a[x] for x in a if x in("ease","m","eased","k")})
print("exposure",k.exposure(H,hive,dev,0,ns[0],None),"body_text",k.body_text(ns[0],0))

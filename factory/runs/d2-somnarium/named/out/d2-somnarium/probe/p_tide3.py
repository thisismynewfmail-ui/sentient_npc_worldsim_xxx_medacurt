from common import *
import hollowstand as HS, sys, random
from collections import Counter
from sentient.hollow import cantor as C
seed=int(sys.argv[1]) if len(sys.argv)>1 else 1
live=sys.argv[2:] 
for k in live: KS.SPECS[k]["live"]=True
A._PLANS.clear()
random.seed(seed)
H=HS.stand_h(); hive=HS.v2_hive(H,HS.load_plan()); HS.fill(H,hive,40,seed=seed)
print(dict(Counter(d["kind"] for d in hive["devices"].values())))

if len(hive["units"])==0 or True:
    for i,c in enumerate(("keeper","keeper","wright","drone")):
        uid="u%d"%i; H.s.npcs.index[uid]={"id":uid,"name":uid,"alive":True,"ax":"unit","hcaste":c,"hdeck":3,"hollow":{"hive":hive["id"],"caste":c},"hive":hive["id"],"sex":"n","age":0}
        if uid not in hive["units"]: hive["units"].append(uid)
soms=[d for d in hive["devices"].values() if d["kind"]=="somnarium"]
K0=D.KINDS["somnarium"]; calls=[]; ocu=type(K0).call_up
def cu(self,*a,**k):
    r=ocu(self,*a,**k); calls.append(r); return r
type(K0).call_up=cu
from sentient.hollow import background as BG
mlog=[]; omv=BG.move
def mv(H_,hive_,nid,to,why="",prio=1,fb=(),now=None,end_t=None):
    r=omv(H_,hive_,nid,to,why=why,prio=prio,fb=fb,now=now,end_t=end_t)
    if why in("the bell","to sleep"): mlog.append((why,nid,to.split(":")[1],round(H_.now()-A.shift_start(A.shift_n(H_.now()))),round(r["eta"]-H_.now()) if isinstance(r,dict) and "eta" in r else r))
    return r
BG.move=mv
inbed={}; stays=[]; prev=None; atbell=[]
end=H.now()+1200*5
while H.now()<end:
    HS.run(H,hive,5.0,dt=5.0); now=H.now(); n=A.shift_n(now)
    cur={o for d in soms for o in d["occ"] if o}
    if n!=prev:
        ro=hive["eco"]["shift"].get("roster") or {}
        if prev is not None:
            left=[(o,(S.group_of(hive,o))) for o in inbed]
            atbell.append((n,"abed at the bell",len(left),"rostered of them",sum(g is not None for _,g in left)))
        prev=n
        print("shift",n,{k:[len(x) for x in g] for k,g in ro.items()},"asleep",len(cur),"/",4*len(soms))
    for o in cur: inbed.setdefault(o,(now,S.group_of(hive,o),n))
    for o in [o for o in inbed if o not in cur]:
        t0,g,n0=inbed.pop(o); sm=H.s.npcs.index[o]; dv=hive["devices"].get((sm.get("taken") or {}).get("dev")) or {}
        stays.append((round((now-t0)/50,1),"r%s"%g if g is not None else "-",round((sm.get("med") or {}).get("strain",0),2),dv.get("kind")))
print(atbell); print("stays",sorted(stays,key=lambda e:-e[0])[:60],len(stays)); print("still abed",[(o,round((now-t[0])/50,1),t[1]) for o,t in inbed.items()]); print("calls",Counter(calls))
from sentient.core import errors; print("errors",list(errors._seen)[:5])

print(*mlog,sep='\n')

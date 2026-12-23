from common import *
import hollowstand as HS, sys, random
from collections import Counter, defaultdict
seed=int(sys.argv[1]) if len(sys.argv)>1 else 1
size=sys.argv[2] if len(sys.argv)>2 else "small"
KS.SPECS["shelfward"].update(live=True, session={"kind":"hold"}); A._PLANS.clear(); print("holding",A.plan_of(None).holding)
random.seed(seed)
H=HS.stand_h(); plan=HS.load_plan(); hive=HS.v2_hive(H,plan)
print(Counter(d["kind"] for d in hive["devices"].values()))
HS.fill(H,hive,40,seed=seed)
soms=[d for d in hive["devices"].values() if d["kind"]=="somnarium"]
calls=[];due=[];K0=D.KINDS["somnarium"]; ocu=type(K0).call_up
def cu(self,H_,hive_,dev,by=None,push=True):
    r=ocu(self,H_,hive_,dev,by,push); calls.append((round(H_.now()),r)); return r
type(K0).call_up=cu
inbed={}; stays=[]; blocked=0; prev=None
t_end=H.now()+1200*5
while H.now()<t_end:
    HS.run(H,hive,10.0,dt=10.0)
    now=H.now(); n=A.shift_n(now); ro=hive["eco"]["shift"].get("roster") or {}
    cur={o:d["id"] for d in soms for o in d["occ"] if o}
    for o in cur:
        inbed.setdefault(o,(now,n))
        g=S.group_of(hive,o)
        if g==(n+1)%3: due.append((round(now),o))
    for o in [o for o in inbed if o not in cur]:
        t0,n0=inbed.pop(o); sm=H.s.npcs.index[o]; stays.append((round((now-t0)/50,1),n0,n,round((sm.get("med") or {}).get("strain",0),2), sm.get("taken",{}).get("dev")))
    if n!=prev:
        prev=n; wk={k:len(g[n%3]) for k,g in ro.items() if isinstance(g,list)}
        print("shift",n,"working",wk,"asleep",len(cur),"of",4*len(soms),"clock cut",hive["eco"]["shift"].get("cut"))
print("stays (gh, from shift, to shift, strain):",stays[:40])
print("call_up calls that woke someone:",sum(1 for c in calls if c[1]),"of",len(calls)," samples when a sleeper belonged to the coming shift:",len(due))

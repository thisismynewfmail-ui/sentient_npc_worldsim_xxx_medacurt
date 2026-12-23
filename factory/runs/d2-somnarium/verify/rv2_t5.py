# tide with keepers standing in the hive
from common import *
import hollowstand as HS, sys, random
from sentient.hollow import dev_cradle as DC
keep=sys.argv[1]=="1"
if keep:
    S.has_caste=lambda H,h,c: True
random.seed(1); H=HS.stand_h(); hive=HS.v2_hive(H,HS.load_plan()); HS.fill(H,hive,40,seed=1)
soms=[d for d in hive["devices"].values() if d["kind"]=="somnarium"]
calls=[]; o=S.Somnarium.call_up
def cu(self,*a,**k):
    r=o(self,*a,**k); calls.append(r); return r
S.Somnarium.call_up=cu
inb={}; stays=[]; ent=[]
for i in range(600):
    HS.run(H,hive,10.0,dt=10.0); now=H.now(); n=A.shift_n(now)
    cur={x:d["id"] for d in soms for x in d["occ"] if x}
    for x in cur:
        if x not in inb:
            st=((H.s.npcs.index[x].get("med") or {}).get("strain") or 0); inb[x]=(now,st,S.group_of(hive,x)); ent.append(st)
    for x in list(inb):
        if x not in cur:
            t0,st,g=inb.pop(x); stays.append((round((now-t0)/50,1),round(st,2),g))
for x,(t0,st,g) in inb.items(): stays.append((">%.1f"%((now-t0)/50),round(st,2),g))
print("keepers",keep,"calls",calls.count(True),"/",len(calls))
print("entries",len(ent),"with strain<.05:",sum(e<.05 for e in ent))
print("stays",stays)

import sys,random,collections
sys.path[:0]=[".","tests"]
import hollowstand as HS, test_hollow_ground as G
from sentient.hollow import beat2, background as BG, cantor as C, alloc as A, economy as ECO
from sentient.hollow.hive_gen2 import build_hive2
doc,size,seed=sys.argv[1],sys.argv[2],int(sys.argv[3])
random.seed(seed)
H=HS.stand_h(); H.lands_between=True
hive=HS.v2_hive(H,HS.trim_plan(build_hive2(seed,doc,size)))
HS.fill(H,hive,max(8,int(H.capacity_of(hive)*.45)),seed=seed)
def beat(H,hive,dtc,now):
    for _ in range(10): BG.land_between(H,hive,now)
    beat2.run(H,hive,dtc,now); BG.turned_away(H,hive,now)
for i in range(48):
    HS.run(H,hive,100.0,dt=20.0,beat=beat)
    if i%3==2:
        v=ECO.view(hive); cs=hive["eco"]["cantor"]
        need=cs.get("need") or cs.get("needs") or {}
        print((i+1)*2,"loom",G.occ_by_kind(hive).get("loom",0),"silk %.1f/%s plates %.1f"%(v["stock"].get("silk",-1),v["cap"].get("silk"),v["stock"].get("plates",-1)),
          {k:(x if not isinstance(x,float) else round(x,2)) for k,x in list(need.items())[:20]} if isinstance(need,dict) else need, list(cs)[:30] if i==2 else "")
for d in H.devices.devices_of(hive,"loom"): print(d["st"],d.get("tray"),d.get("broken"))
print(H.capacity_of(hive), hive["eco"]["stats"].keys())
import json; print({k:round(v,2) for k,v in ECO.view(hive)["stock"].items() if isinstance(v,(int,float))})

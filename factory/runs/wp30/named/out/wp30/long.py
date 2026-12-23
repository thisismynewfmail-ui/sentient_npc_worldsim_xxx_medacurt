import sys,random,collections,time
sys.path[:0]=[".","tests"]
import hollowstand as HS, test_hollow_ground as G
from sentient.hollow import beat2, background as BG, economy as ECO
from sentient.hollow.hive_gen2 import build_hive2
doc,size,seed,days=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
random.seed(seed)
H=HS.stand_h(); H.lands_between=True
hive=HS.v2_hive(H,HS.trim_plan(build_hive2(seed,doc,size)))
HS.fill(H,hive,max(8,int(H.capacity_of(hive)*.45)),seed=seed)
def beat(H,hive,dtc,now):
    for _ in range(10): BG.land_between(H,hive,now)
    beat2.run(H,hive,dtc,now); BG.turned_away(H,hive,now)
t0=time.time()
from sentient.life.body import Body
for i in range(days*12):
    occ=collections.Counter(); 
    HS.run(H,hive,100.0,dt=20.0,beat=beat)
    if i%6==5:
        v=ECO.view(hive); e=[]; st=collections.Counter()
        for n in hive["captives"]:
            sm=H.s.npcs.index[n]; st[(sm.get("taken") or {}).get("stage")]+=1
            r=H.s.npcs.get_record(n) if hasattr(H.s.npcs,"get_record") else None
            if r: b=r.get("body") or {}; e.append(b.get("energy",0))
        sh=lambda d:{k:round(x,1) for k,x in d.items() if isinstance(x,(int,float)) and x>.05}
        print((i+1)*2,dict(st),G.occ_by_kind(hive),[round(b,2) for b in hive["eco"]["power"]["bank"]],"E %.2f"%(sum(e)/max(1,len(e))),"fb",v["fb"],sh(v["line"]),sh(v["stock"]))
print(time.time()-t0,"s")

"""why nobody is sent to the looms: loomneed.py <doctrine> <size> <seed>: every decision's want, gate count, exits"""
import sys,random,collections
sys.path[:0]=[".","tests"]
import hollowstand as HS, test_hollow_ground as G
from sentient.hollow import beat2, background as BG, alloc as A, economy as ECO
from sentient.hollow.hive_gen2 import build_hive2
doc,size,seed=sys.argv[1],sys.argv[2],int(sys.argv[3])
random.seed(seed)
H=HS.stand_h(); H.lands_between=True
hive=HS.v2_hive(H,HS.trim_plan(build_hive2(seed,doc,size)))
HS.fill(H,hive,max(8,int(H.capacity_of(hive)*.45)),seed=seed)
log=[]
real=A._needs
def spy(D,snap,budget,moves,moved):
    needs=snap.get("needs") if isinstance(snap.get("needs"),dict) else A.need_vector(D.levels)
    want=snap.get("wants") if isinstance(snap.get("wants"),dict) else A.wants(needs,snap)
    n0=len(moves); b0=dict(budget)
    N=A._Need(D,[c for c in A.top_candidates(D) if c.get("nid") not in moved])
    kd=D.plan.kinds["loom"]; m,relax=N.gate_mask(kd)
    real(D,snap,budget,moves,moved)
    log.append((dict(want),bin(m).count("1"),N.n,len(D.women),{k:round(needs.get(k,0),2) for k in("plates","silk","lumen","gel","food","power","haem","ichor","bloom")},b0,[(x.to if hasattr(x,"to") else x)for x in moves[n0:]][:0] ,collections.Counter(getattr(x,"kind",str(x)) for x in moves),D.rosters,D.free.get("loom")))
A._needs=spy
def beat(H,hive,dtc,now):
    for _ in range(10): BG.land_between(H,hive,now)
    beat2.run(H,hive,dtc,now); BG.turned_away(H,hive,now)
for i in range(48):
    HS.run(H,hive,100.0,dt=20.0,beat=beat)
    if i in(2,5,8,11,20,30,40):
        w,g,n,all_,need,b,_,mv,ro,fr=log[-1]
        print("h",(i+1)*2,"loom want",w.get("loom"),"gate",g,"of",n,"cands of",all_,need,"budget",b,"moves",dict(mv),"rosters",ro,"free",len(fr or ()))
        print("   wants",{k:v for k,v in sorted(w.items(),key=lambda x:-x[1]) if v>0}, G.occ_by_kind(hive))
        if i in (8,20,40):
            st=hive["eco"]["stats"]; print("   target",getattr(ECO,"targets",lambda h:None)(hive)); print("   made",st["made"]); print("   used",st["used"])

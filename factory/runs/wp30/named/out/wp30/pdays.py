import sys,random,collections
sys.path[:0]=[".","tests"]
import hollowstand as HS, test_hollow_ground as G
from sentient.hollow import beat2, background as BG, cantor as C, alloc as A
from sentient.hollow.hive_gen2 import build_hive2
doc,size=sys.argv[1:3]; mode=sys.argv[3] if len(sys.argv)>3 else ""
random.seed(3)
H=HS.stand_h(); hive=HS.v2_hive(H,HS.trim_plan(build_hive2(3,doc,size)))
HS.fill(H,hive,max(8,int(H.capacity_of(hive)*.45)),seed=3)
if "g" in mode: H.lands_between=True
def beat(H,hive,dtc,now):
    if "g" in mode:
        for _ in range(8):
            BG.land_between(H,hive,now)
    beat2.run(H,hive,dtc,now)
    if "t" in mode: BG.turned_away(H,hive,now)
print("units",len(hive["units"]),"hands",BG._hands(H,hive),"pens",len(hive["pens"]),"inside",hasattr(H,"inside"))
for i in range(48):
    HS.run(H,hive,100.0,dt=20.0,beat=beat)
    if i%4==3:
        st=collections.Counter()
        for n in hive["captives"]:
            tk=(H.s.npcs.index[n].get("taken") or {}); st[tk.get("stage")]+=1
        mv=collections.Counter((m["why"].split(":")[0], str(m["to"]).split(":")[0] if str(m["to"]).startswith("pen") else H.devices.get(m["to"])[1]["kind"]) for m in hive.get("moves") or ())
        dm=(hive["eco"]["cantor"] or {})
        print((i+1)*2,dict(st),{k:v for k,v in G.occ_by_kind(hive).items()},"mv",dict(mv),[round(b,2) for b in hive["eco"]["power"]["bank"]],
          "orders",len(hive.get("orders") or ()), "ask",dict(collections.Counter(dm.get("ask",{}).values())))

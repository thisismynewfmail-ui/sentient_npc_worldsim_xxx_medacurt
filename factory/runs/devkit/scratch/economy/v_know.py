import sys
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path[:0]=[W,W+"/tests"]; sys.dont_write_bytecode=True
import hollowstand as HS
from sentient.hollow import kindspec as KS, economy as ECO, logistics as LG
H=HS.stand_h()
hive=HS.v2_hive(H)
print("gen",hive.get("gen"),"eco" in hive)
if "eco" not in hive: ECO.init_eco(hive,"small") if "size" in ECO.init_eco.__code__.co_varnames else ECO.init_eco(hive)
print("study keys",sorted(hive["eco"]["study"].items(),key=str))
dev={"id":"x","kind":"mimic","deck":1}
for r in KS.KNOWLEDGE+("medicine",):
    a=ECO.learn(hive,r,0.1); b=ECO.learn(hive,r,0.1,"t1") if r in ECO.STUDY_SUB else None
    p=ECO.put(hive,r,0.1); l=LG.put(hive,r,1.0,dev)
    print("%-12s learn %-6s with sub %-6s ECO.put %-6s LG.put %s"%(r,a,b,p,l))
print({k:hive.get(k) for k in ("faces","reach","money")}, {k:v for k,v in hive["eco"]["stock"].items() if k in KS.KNOWLEDGE})
print("---- LG.put of knowledge, a fresh hive each")
for r in ("mimic","hands","census","voices","reckon"):
    H=HS.stand_h(); hive=HS.v2_hive(H); dev=HS.device(H,hive,"frame",deck=1)
    x=LG.put(hive,r,0.06,dev); print(r,"returns",x,"study",hive["eco"]["study"].get(r),"tray",dev.get("tray"))

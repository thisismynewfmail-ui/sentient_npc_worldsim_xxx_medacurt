import sys
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path[:0]=[W,W+"/tests"]; sys.dont_write_bytecode=True
from sentient.hollow import kindspec as KS, logistics as LG, alloc as A
import collections
c=collections.Counter(); per={}
for k in KS.FACTORY_KEYS:
    row=KS.SPECS[k]; e=[]
    for f in ("session","entry","exit","fit","med","stops","body","chores","verbs","effects","stores","doctrine","mult","recovery","harsh","amb","social","st"):
        if not row.get(f): c[f]+=1; e.append(f)
    per[k]=e
print("empty in N of 33 stubs:",dict(c))
print("filled chores:",{k:[x.get("job") for x in KS.SPECS[k]["chores"]] for k in KS.FACTORY_KEYS if KS.SPECS[k].get("chores")})
print("filled med:",{k:KS.SPECS[k]["med"] for k in KS.FACTORY_KEYS if KS.SPECS[k].get("med")})
print("filled effects:",{k:KS.SPECS[k]["effects"] for k in KS.FACTORY_KEYS if KS.SPECS[k].get("effects")})
print("STRICT",KS.STRICT)
print("recovery",{k:KS.field(k,"recovery",2) for k in KS.BLOCK_ORDER if KS.field(k,"recovery",2)})
print("fluids or knowledge in a tray:",{k:[r for r in (KS.field(k,"tray",2) or {}) if r in LG.FLUIDS or r in KS.KNOWLEDGE] for k in KS.BLOCK_ORDER if [r for r in (KS.field(k,"tray",2) or {}) if r in LG.FLUIDS or r in KS.KNOWLEDGE]})
print("alloc roles",A.ROLES,"specials",[n for n in dir(A) if n.startswith("_plan_")],"\nCantor's:",A.ANSWERS)
for n in dir(A.plan_of(None)):
    if n.startswith("_"): continue
    v=getattr(A.plan_of(None),n)
    if not callable(v) and n not in ("kinds",): print("plan.",n,str(v)[:200])

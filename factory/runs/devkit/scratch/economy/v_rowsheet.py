import sys
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path[:0]=[W,W+"/tests"]; sys.dont_write_bytecode=True
from sentient.hollow import kindspec as KS
from sentient.hollow.hive2 import table as TB
for k in KS.BLOCK_ORDER:
    f=lambda n:KS.field(k,n,2)
    s=f("session") or {}
    d=f("doctrine") or {}
    print("%-10s t%s sl%s dr%g id%g np%d sh%s heat%g care%d rec%s | mk%s et%s st%s mult%s tray%s | ses%s doc%s | base %s"%(k,KS.SPECS[k]["tier"],TB.SLOTS2.get(k,f("slots")),f("draw") or 0,f("idle") or 0,bool(f("needs_power")),f("shed"),f("heat") or 0,bool(f("care")),(f("recovery") or {}).get("prio") if f("recovery") else "-",f("makes"),f("eats"),f("stores"),f("mult"),f("tray"),{a:b for a,b in s.items()},d.get("wants"),TB.BASE.get(k)))

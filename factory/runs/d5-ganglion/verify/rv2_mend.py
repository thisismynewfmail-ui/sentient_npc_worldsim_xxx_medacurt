import sys, os
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()]; sys.dont_write_bytecode=True
from kinds import Ctx
from sentient.hollow import economy as ECO
b=Ctx("ganglion",seed=5).bed(mind=False); h=b.put("rested"); b.run(100)
def p(t): print(t,"line",round(b.line("nerve"),3),"held",h.held,"occ",b.dev["occ"],"s",b.dev["proc"]["s"],"st",b.dev["st"],"broken",b.dev.get("broken"),"ease",(h.ah or {}).get("ease"),"holds",[x for x in b.eco["hold"]],"usable",ECO.usable(b.dev),"run",ECO.running(b.dev),"pf",ECO.power_factor(b.hive,b.dev),flush=True)
p("start")
b.dev["broken"]=True; ECO.invalidate(b.hive)
for i in range(4): b.run(50); p("broken %d"%i)
b.dev["broken"]=False; ECO.invalidate(b.hive)
for i in range(4): b.run(75); p("mended %d"%i)
if not h.held:
    w=b.put("rested"); b.run(200); p("a new one")

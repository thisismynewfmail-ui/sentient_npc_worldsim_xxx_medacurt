import sys, os
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P
def ctx(seed=5): return K.Ctx("mindseye", seed)
print("## stop: energy 0.2 while drawing")
for e in (0.9,0.24,0.1):
    b=ctx().bed(mind=False); w=b.put("rested"); b.run(5); w.pin(energy=e); p0=b.eco["study"]["designs_p"]; a0=w.body.parts["head"]["pain"]; b.run(2*GH); print(e,"held",w.held,"drew",round(b.eco["study"]["designs_p"]-p0,3),"ache",a0,"->",w.body.parts["head"]["pain"])
print("## exposure vs what happens in blocked state; next hour")
b=ctx().bed(mind=False); w=b.put("rested"); b.eco["study"]["designs_p"]=1.0; b.dev.setdefault("tray",{})["designs"]=1.0; b.run(2)
print("exposure",P.exposure(b.H,b.hive,b.dev,0)); b.run(w.ah["end_t"]-b.now-1); print("really",w.body.parts["head"]["pain"])
print("## belts standing (torque 0), hive real ledger: tray blocks; then smear")
for v in (None,"smear","slate"):
    b=ctx().bed(mind=False); b.line("torque",0.0); w=b.put("rested"); b.eco["study"]["designs_p"]=0.97; b.dev.setdefault("tray",{})["designs"]=0.0; b.run(0.3*GH); b.eco["study"]["designs_p"]=1.0; b.run(0.8*GH)
    a=w.body.parts["head"]["pain"]; r=b.act(v) if v else None; b.run(1.5*GH); print(v,r and r.ok,"tray",b.tray("designs"),"ache",round(a,3),"->",round(w.body.parts["head"]["pain"],3))
print("## rest at glare; energy; chores new device")
b=ctx().bed(mind=False); print("open at birth",b.open_chores()); 
b.put("rested"); b.run(1); print("open occupied",b.open_chores())
b=ctx().bed(mind=False,nominal=False); print("open at birth (poor)",b.open_chores())
print("## upgrade planned + flaw log; collect")
b=ctx().bed(mind=False); b.put("rested"); b.dev.setdefault("tray",{})["designs"]=1.0; b.run(1); s0=ECO.stock_of(b.hive,"designs"); print("collect",b.do("collect"),"tray",b.tray("designs"),"goods",b.goods("designs"),s0)
print("## broken / overload with her in / empty")
b=ctx().bed(mind=False); w=b.put("rested"); print("ov_open held", b.act("ov_open").ok)
print("offers empty", {k:v for k,v in ctx().bed(mind=False).offers().items()} if True else "")

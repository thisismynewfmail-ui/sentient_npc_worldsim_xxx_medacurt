import sys, os, random, json
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P, devices as DV
def ctx(s=5): return K.Ctx("mindseye", s)
HP=lambda w: w.body.parts["head"]["pain"]
total=lambda b: b.eco["study"]["designs_p"]+b.tray("designs")
print("## A scarce hoard, no shelf: drawn vs tools")
for hoard in (0.0,0.003,0.05,0.3):
  for beat in (None,20.0,120.0):
    b=ctx().bed(mind=False,nominal=False); b.eco['stock'].update(tools=hoard); b.line('nerve',1.0); b.line("torque",0.0)
    if beat: b.put("rested",out=True)
    else: b.put("rested").pin(energy=.95)
    d0=total(b); 
    if beat:
        for _ in range(int(2.5*GH/beat)): b.run(beat,scale=beat,step=beat,every=beat)
    else: b.run(2.5*GH)
    print(hoard,beat,"drawn",round(total(b)-d0,5),"stock left",b.eco["stock"]["tools"],"used",round(b.used("tools"),5),"ref",b.dev["proc"].get("ref"),"shelf",b.dev["proc"].get("shelf"))

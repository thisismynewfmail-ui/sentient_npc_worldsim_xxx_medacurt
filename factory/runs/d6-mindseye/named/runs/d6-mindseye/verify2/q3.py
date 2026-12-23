import sys, os
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import devices as DV
import sentient.hollow.dev_mindseye as M
HP=lambda w: w.body.parts["head"]["pain"]
def go(frac, verb, later=0.0, floor=False):
    DV.MONOTONE.clear()
    b=K.Ctx("mindseye",5).bed(mind=False); b.line("torque",0.0); w=b.put("rested"); b.eco["study"]["designs_p"]=1.0; b.dev["tray"]={"designs":1.0}
    b.run(2); b.run(frac)
    if floor:
        p=b.dev["proc"]["s"][0]; p["free_t"]=min(p["free_t"],b.now)
    p=b.dev["proc"]["s"][0]; d=p["free_t"]-b.now
    if later: b.run(later) if later>=1 else None
    r=b.act(verb); m=dict(DV.MONOTONE); return round(d*1000,3), r.ok, r.text[:40], m
for verb in ("smear","slate"):
    bad=0; tot=0
    for i in range(40):
        f=0.1+i*0.01137
        x=go(f,verb); tot+=1; bad+= not x[1]
        if i<6: print(verb,round(f,5),x)
    print(verb,"refused",bad,"of",tot,"| with free_t not after now:",sum(not go(0.1+i*0.01137,verb,floor=True)[1] for i in range(40)))

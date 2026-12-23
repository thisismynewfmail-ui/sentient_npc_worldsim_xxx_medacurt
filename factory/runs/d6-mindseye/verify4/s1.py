import sys, os, json, random
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import devices as DV, panel as P
total=lambda b: b.eco["study"]["designs_p"]+b.tray("designs")
print("## price out of the world, device worked once before she came (r4 without its unworked first beat); + JSON round trip of the record mid-way")
for start in (0.05,0.3,0.9,2.4):
  for beat in (7.3,20.,120.):
    b=K.Ctx("mindseye",5).bed(mind=False,nominal=False); b.eco["stock"].update(tools=start); b.run(2); b.put("rested",out=True); d0=total(b); n=int(2.8*GH/beat)
    for i in range(n):
        b.run(beat,scale=beat,step=beat,every=beat)
        if i==n//2:
            r=json.loads(json.dumps({k:v for k,v in b.dev.items() if k in("proc","pend","st","tray","sat")})); b.dev.update(r)
    print(start,beat,"drawn",round(total(b)-d0,4),"spent",round(start-b.eco["stock"]["tools"],4))
print("## device's very first beat (no work yet)")
b=K.Ctx("mindseye",5).bed(mind=False,nominal=False); b.eco["stock"].update(tools=2.0); print("pend at birth",b.dev.get("pend")); b.put("rested",out=True); b.run(120,scale=120,step=120,every=120); print("drawn",total(b),"left",b.eco["stock"]["tools"])
print("## acts past her session's end, fractional, near: monitor and head against twin")
bad=[]
for seed in range(40):
    rng=random.Random(seed); b=K.Ctx("mindseye",seed+50).bed(mind=False); b.line("torque",0.0); w=b.put("rested"); w.pin(energy=.95)
    b.eco["study"]["designs_p"]=rng.choice([0.3,0.6,0.9]); b.dev["tray"]={"designs":rng.choice([0.0,1.0])}; b.dev["proc"].update(ref=1.0,shelf=["compass"])
    e=w.ah["end_t"]; b.run(e-b.now-rng.choice([3.3,0.77,0.013])); t=b.twin(); tw=next(iter(t.women.values()))
    s=rng.choice([0,0.77,3.31,5.0]); 
    if s: b.run(s); t.run(s)
    for k in range(6):
        v=rng.choice(["rest","whiskers","smear","slate","tool","root","dial"]); m=dict(DV.MONOTONE)
        r=b.act(v,arg=["glare",.5] if v=="dial" else None,slot=0 if v=="whiskers" else None)
        if dict(DV.MONOTONE)!=m: bad.append((seed,v,"mono"))
        s=rng.uniform(.1,6); b.run(s); t.run(s)
        if not w.held or not tw.held: break
        if w.body.parts["head"]["pain"]>tw.body.parts["head"]["pain"]+1e-3: bad.append((seed,v,"worse"))
        if w.ah["end_t"]>e+1e-6: bad.append((seed,v,"end moved"))
print("bad",bad[:6],len(bad))
print("## two lathes, one drawing: smear / slate at either, fractional")

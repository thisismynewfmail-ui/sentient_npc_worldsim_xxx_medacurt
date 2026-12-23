import sys, os, random
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P, devices as DV
def ctx(seed=5): return K.Ctx("mindseye", seed)
b=ctx().bed(mind=False); w=b.put("rested"); b.run(5)
for arg in ({"glare":0.4},{"d":"glare","v":0.4},["glare",0.4],{"id":"glare","v":0.4},{"k":"glare","v":0.4}):
    r=b.act("dial",arg=arg); print(arg,r.ok,r.text,b.dev["p"])
    if r.ok: good=arg; break
print("raise back", b.act("dial",arg={"glare":1.0}).ok, b.dev["p"]); b.run(GH); print("ache after an hour dim", b.dev["proc"]["s"][0]["ache"], b.eco["study"]["designs_p"])
print("## walks with dial + standing belts; exposure and REAL further ache against twin")
rose={}
for seed in range(40):
    rng=random.Random(9000+seed); b=ctx(seed+500).bed(mind=False); b.line("torque",0.0 if seed%2 else 0.8); w=b.put("rested"); b.eco["study"]["designs_p"]=rng.choice([0.2,0.9,1.0]); b.dev["tray"]={"designs":rng.choice([0.0,1.0])}
    b.run(rng.uniform(2,40)); end=w.ah["end_t"]
    v=rng.choice(["rest","whiskers","smear","slate","dial","bend","root","cool"]); 
    if not w.held: continue
    t=b.twin(); tw=[x for x in t.women.values()][0]
    arg={"glare":rng.uniform(.4,1)} if v=="dial" else P.clue_st(b.H,b.hive,b.dev)["frags"] if v=="bend" else None
    x0=P.exposure(b.H,b.hive,b.dev,0); r=b.act(v,arg=arg,slot=0 if v in("cool","whiskers") else None); 
    if not r.ok: continue
    x1=P.exposure(b.H,b.hive,b.dev,0)
    if any(x1[k]>x0.get(k,0)+1e-6 for k in x1): print("EXPOSURE ROSE",v)
    s=end-b.now-1; b.run(s,scale=5.0); t.run(s,scale=5.0)
    a,c=w.body.parts["head"]["pain"],tw.body.parts["head"]["pain"]
    k=rose.setdefault(v,[0,0]); k[1]+=1
    if a>c+0.005: k[0]+=1; print(seed,v,"torque",0.0 if seed%2 else 0.8,"ache",round(a,3),"twin",round(c,3))
print({k:"%d of %d worse than the twin"%tuple(x) for k,x in rose.items()}, "MONOTONE", dict(getattr(DV,"MONOTONE",{})))

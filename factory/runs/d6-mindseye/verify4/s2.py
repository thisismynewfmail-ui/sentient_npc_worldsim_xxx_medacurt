# two lathes share the hive's one drawing; long idle beats; hive restart of a rooted slab by the beat; rate changes after an act
import sys, os, random
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import devices as DV
HP=lambda w: w.body.parts["head"]["pain"]
worse=[];mono=[];n=0
for seed in range(80):
    rng=random.Random(9000+seed); b=K.Ctx("mindseye",seed+900).bed(mind=False); w=b.put("rested"); w.pin(energy=.95)
    b.line("torque",rng.choice([0.,.3,1.])); b.eco["study"]["designs_p"]=rng.uniform(.7,1); b.dev["tray"]={"designs":rng.choice([0.,1.])}
    if rng.random()<.4: b.dev["p"]=dict(b.dev.get("p") or {},glare=rng.choice([.4,.7,1.]))
    b.run(rng.uniform(1,40)); t=b.twin(); tw=next(iter(t.women.values())); acts=[]
    for i in range(8):
        v=rng.choice(["smear","slate","rest","whiskers","root"]); m=dict(DV.MONOTONE); r=b.act(v,slot=0 if v=="whiskers" else None); n+=bool(r.ok); acts.append((v,r.ok))
        if dict(DV.MONOTONE)!=m: mono.append((seed,v))
        if rng.random()<.5 and not b.dev["st"].get("on"): b.do("restart")
        q=rng.choice([0.,.3,1.]); b.line("torque",q); t.line("torque",q)       # the hive's pace changes for both
        s=rng.uniform(.05,18); b.run(s); t.run(s)
        if not w.held or not tw.held: break
        if HP(w)>HP(tw)+.002: worse.append((seed,i,round(HP(w),3),round(HP(tw),3),acts)); break
print("acts",n,"mono",mono[:4],"worse",len(worse),worse[:4])

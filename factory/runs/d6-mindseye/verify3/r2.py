# random walks: near, fractional times, irregular act times, vs twin; monitor; designs==tools
import sys, os, random
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P, devices as DV
HP=lambda w: w.body.parts["head"]["pain"]
bad=[];worse=[];price=[];nact=0
for seed in range(120):
    rng=random.Random(77000+seed); b=K.Ctx("mindseye",seed+300).bed(mind=False); b.line("torque",rng.choice([0.0,0.0,0.8])); w=b.put("rested")
    b.eco["study"]["designs_p"]=rng.choice([0.0,0.5,0.97,0.995,1.0]); b.dev["tray"]={"designs":rng.choice([0.0,1.0])}
    if rng.random()<.5: b.dev["proc"].update(ref=rng.choice([0.01,0.05,1.0]),shelf=["compass"])
    b.run(rng.uniform(2,rng.choice([30,300])))
    if not w.held: continue
    t=b.twin(); tw=next(iter(t.women.values())); acts=[]
    for step in range(12):
        v=rng.choice(["rest","whiskers","smear","slate","dial","root","tool","bend","cool"])
        arg=["glare",round(rng.uniform(.4,1),2)] if v=="dial" else P.clue_st(b.H,b.hive,b.dev)["frags"] if v=="bend" else None
        m=dict(DV.MONOTONE); r=b.act(v,arg=arg,slot=0 if v in("cool","whiskers") else None)
        if dict(DV.MONOTONE)!=m: bad.append((seed,step,v,r.ok,r.text))
        if r.ok: acts.append(v); nact+=1
        if rng.random()<.3 and b.dev["st"].get("on") is False: b.do("restart"); acts.append("RS")
        s=rng.choice([0,rng.uniform(.01,.9),rng.uniform(1,25)])
        if s: b.run(s); t.run(s)
        if not w.held or not tw.held: break
        if HP(w)>HP(tw)+0.004: worse.append((seed,step,round(HP(w),3),round(HP(tw),3),acts[:])); break
print("acts",nact,"monitor",bad[:5],len(bad),"worse",worse[:5],len(worse))

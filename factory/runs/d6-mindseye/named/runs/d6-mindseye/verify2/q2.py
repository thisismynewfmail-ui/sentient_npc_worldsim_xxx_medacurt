import sys, os, random, copy, json
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P, devices as DV
def ctx(seed=5): return K.Ctx("mindseye", seed)
HP=lambda w: w.body.parts["head"]["pain"]
def state(b): 
    pr=b.dev["proc"]; s=(pr.get("s") or [{}])[0]
    return dict(now=round(b.now,2),works=pr.get("works"),quiet=pr.get("quiet"),spent=pr.get("spent"),rest_t=pr.get("rest_t"),wh=s.get("wh_t"),free=s.get("free_t"),till=s.get("till"),worn=s.get("worn"),ref=pr.get("ref"),des=b.eco["study"]["designs_p"],tray=b.tray("designs"),rate=ECO.rate(b.hive,b.dev),on=b.dev["st"].get("on"))
for seed in range(60):
    rng=random.Random(4000+seed); b=ctx(seed+900).bed(mind=False); b.line("torque",rng.choice([0.0,0.0,0.8]))
    w=b.put("rested"); b.eco["study"]["designs_p"]=rng.choice([0.0,0.3,0.8,0.97,1.0]); b.dev["tray"]={"designs":rng.choice([0.0,1.0])}
    if rng.random()<.5: b.dev["proc"].update(ref=rng.choice([0.05,1.0]),shelf=["compass"])
    b.run(rng.uniform(2,30))
    if not w.held: continue
    acts=[]
    for step in range(14):
        if rng.random()<.6:
            v=rng.choice(["rest","whiskers","smear","slate","dial","root","tool","bend","cool","speak"])
            arg=["glare",round(rng.uniform(.4,1),2)] if v=="dial" else P.clue_st(b.H,b.hive,b.dev)["frags"] if v=="bend" else "help" if v=="speak" else None
            m0=dict(DV.MONOTONE); s0=state(b)
            r=b.act(v,arg=arg,slot=0 if v in("cool","whiskers","speak") else None)
            if dict(DV.MONOTONE)!=m0: print("SEED",seed,"step",step,v,"ok",r.ok,r.code,r.text,"after",acts,"\n  before",s0,"\n  after ",state(b))
            if r.ok: acts.append((v,round(b.now,1)))
        if rng.random()<.25 and b.dev["st"].get("on") is False: b.do("restart"); acts.append("RESTART")
        b.run(rng.uniform(1,14))
        if not w.held: break
print("## simplest: drawing just finished between two works, then the act; sweep the moment")
for v in ("smear","slate"):
  for wait in (0,0.3,1,2,4,8):
    DV.MONOTONE.clear()
    b=ctx().bed(mind=False); b.line("torque",0.0); w=b.put("rested"); b.eco["study"]["designs_p"]=0.985; b.dev["tray"]={"designs":1.0}; b.run(1)
    k=0
    while not b.k.blocked(b.hive,b.dev) and k<60: b.run(1); k+=1
    if wait: b.run(wait)
    r=b.act(v); x=(r.ok,r.code); b.run(GH); print(v,wait,x,dict(DV.MONOTONE),HP(w),state(b)["till"])
print("## far stop")
b=ctx().bed(mind=False); w=b.put("rested"); b.run(3); w.pin(energy=0.1); b.run(0.5) ; b.leave(w); ix=b.H.s.npcs.index.get(w.nid); print({k:(v if k!='med' else '..') for k,v in ix.items()} if ix else None); b.far(75,5); print(b.dev["proc"]["s"])
b=ctx().bed(mind=False); w=b.put("rested"); b.run(3); b.leave(w); ix=b.H.s.npcs.index.get(w.nid); (ix.setdefault("needs",{}))["energy"]=0.1; b.far(75,5); print(b.dev["proc"]["s"])

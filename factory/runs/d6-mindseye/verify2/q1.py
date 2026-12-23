import sys, os, random, copy, json
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P, devices as DV, growth as GR
def ctx(seed=5): return K.Ctx("mindseye", seed)
HP=lambda w: w.body.parts["head"]["pain"]
print("## random multi-act sequences vs untouched twin (peak pain and pain-time integral), random belts, states, near", flush=True)
worse={}; n=0
for seed in range(60):
    rng=random.Random(4000+seed); b=ctx(seed+900).bed(mind=False); b.line("torque",rng.choice([0.0,0.0,0.8]))
    w=b.put("rested"); b.eco["study"]["designs_p"]=rng.choice([0.0,0.3,0.8,0.97,1.0]); b.dev["tray"]={"designs":rng.choice([0.0,1.0])}
    if rng.random()<.5: b.dev["proc"].update(ref=rng.choice([0.05,1.0]),shelf=["compass"])
    b.run(rng.uniform(2,30))
    if not w.held: continue
    t=b.twin(); tw=next(iter(t.women.values())); acts=[]; ii=[0,0]
    for step in range(14):
        if rng.random()<.6:
            v=rng.choice(["rest","whiskers","smear","slate","dial","root","tool","bend","cool","speak"])
            arg=["glare",round(rng.uniform(.4,1),2)] if v=="dial" else P.clue_st(b.H,b.hive,b.dev)["frags"] if v=="bend" else "help" if v=="speak" else None
            r=b.act(v,arg=arg,slot=0 if v in("cool","whiskers","speak") else None)
            if r.ok: acts.append(v)
        if rng.random()<.25 and b.dev["st"].get("on") is False: b.do("restart"); acts.append("RESTART")
        s=rng.uniform(1,14); b.run(s); t.run(s)
        if not w.held or not tw.held: break
        a,c=HP(w),HP(tw); ii[0]+=a*s; ii[1]+=c*s
        if a>c+0.004: worse.setdefault(seed,[]).append((step,round(a,3),round(c,3),list(acts)))
    n+=1
print(n,"runs; worse",len(worse)); [print(k,v[0],len(v)) for k,v in list(worse.items())[:10]]
print("MONOTONE",dict(DV.MONOTONE))
print("## save/restore after act: till kept", flush=True)
b=ctx().bed(mind=False); w=b.put("rested"); b.eco["study"]["designs_p"]=1.0; b.dev["tray"]={"designs":1.0}; b.run(2); b.act("slate"); 
b.dev["proc"]=json.loads(json.dumps(b.dev["proc"])); b.run(GH); print(HP(w), b.dev["proc"]["s"])
print("## out of world: act then she goes far", flush=True)
b=ctx().bed(mind=False); w=b.put("rested"); b.eco["study"]["designs_p"]=1.0; b.dev["tray"]={"designs":1.0}; b.run(2); b.act("smear"); b.act("slate"); b.leave(w); b.far(100,10); print(b.dev["proc"]["s"]); b.come(w); b.run(2); print(HP(w))
print("## player acts with the seat empty, next woman; act in the very second she was seated (before work)", flush=True)
b=ctx().bed(mind=False); b.eco["study"]["designs_p"]=1.0; b.dev["tray"]={"designs":1.0}; b.run(2); w=b.put("rested"); print("free_t before any work", b.dev["proc"].get("s")); t=b.twin(); r=b.act("slate"); b.run(GH); t.run(GH); print(r.ok,HP(w),HP(next(iter(t.women.values()))), b.dev["proc"]["s"])
print("## stop: far, energy low in the index", flush=True)
b=ctx().bed(mind=False); w=b.put("rested"); b.run(3); w.body.energy=0.1; b.leave(w); b.far(75,5); print(b.dev["proc"]["s"], b.eco["study"]["designs_p"])
print("## tool item", flush=True)
b=ctx().bed(mind=False); w=b.put("rested"); b.dev["proc"].update(ref=.5,shelf=["spyglass"]); r=b.act("tool"); print(r, getattr(r,"items",None), vars(r) if hasattr(r,"__dict__") else "")
print("log", [k for k in b.dev if "log" in k], (b.dev.get("log") or b.dev.get("lg")))
print("## false slate: two false slates 99 tray / collected by the hive then new slate looted", flush=True)
b=ctx().bed(mind=False); w=b.put("rested"); pr=b.dev["proc"]
b.eco["study"]["designs_p"]=0.99; b.run(1); b.act("bend",arg=P.clue_st(b.H,b.hive,b.dev)["frags"]); b.run(6); print("flaws",b.eco["growth"].get("flaws"),"false",pr.get("false"),"tray",b.tray("designs"))
b.dev["tray"]["designs"]=0.0; b.eco["study"]["designs_p"]=0.99; w.ah["flaw"]=0.0; w.pin(flaw=0.0); b.run(6); print("collected; new sound slate: flaws",b.eco["growth"].get("flaws"),"false",pr.get("false")); b.act("slate"); print("after loot",b.eco["growth"].get("flaws"))

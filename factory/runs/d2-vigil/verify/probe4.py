import sys, os, traceback, json, time
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, devices as DV, economy as ECO, panel as P
from tests.kinds import vigil as TV
def ctx(seed=5): return K.Ctx("vigil", seed)
b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
def cnt(k): return sum((x or {}).get("n",0) for x in b.H.s.player.inv.to_json()["slots"] if x and x.get("k")==k) if hasattr(b.H.s.player.inv,"to_json") else None
sp=b.D.panel_spec(b.hive,b.dev)
print("spec bytes",len(json.dumps(sp)),"tabs",[t.get("id",t) if isinstance(t,dict) else t for t in sp.get("tabs",[])])
def ids(o,acc):
    if isinstance(o,dict):
        if "id" in o and ("t" in o or "type" in o or "w" in o): acc.append((o.get("t") or o.get("type") or o.get("w"),o["id"]))
        for v in o.values(): ids(v,acc)
    elif isinstance(o,list):
        for v in o: ids(v,acc)
    return acc
print(ids(sp,[]))
t=time.perf_counter()
for _ in range(300): b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
print("vals ms",round((time.perf_counter()-t)/300*1000,3))
print("lumen cells before",cnt("lumen_cell")); b.tray("lumen",1.0); r=b.act("cell"); print(r.ok,r.text,cnt("lumen_cell"))
for v,a in (("blind",None),("shade",None),("hood",0),("junction",None)):
    al=b.hive.get("alarm"); r=b.act(v,a); print(v,r.ok,r.text,"alarm",al,"->",b.hive.get("alarm"),"sab",b.dev.get("sab"))
r=b.act("catch"); print("catch",r.ok,r.code,r.text,b.dev["proc"].get("jn")); r=b.act("close"); print("close",r.ok,r.text,b.dev["st"]["loop"])
al=b.hive.get("alarm"); did={}; print("out",b.sequence("out",0,did=did),"held",h.held,"alarm",al,"->",b.hive.get("alarm")); print({k:v.ok for k,v in did.items()})
print("st after",b.dev["st"])
# next woman: her machine still blind and shaded, loop?
h2=b.put("calm"); b.run(5); print("next woman st",b.dev["st"], b.k.vals(b.H,b.hive,b.dev,0,h2.n,h2.sm)["word"])
# modes from real scene
import collections
for prof in (dict(anger=.8,fear=.1),dict(hope=.9,fear=.1),dict(fear=.95,hope=0),dict(sadness=.9,hope=0,fear=.2)):
    b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); m=collections.Counter()
    for i in range(120):
        h.set(**prof); TV._stranger(b,h); b.run(1); m[h.mode]+=1 if True else 0
    print(prof,dict(m),"seen",len(b.fx("hollow_seen")),"st gd/rel",b.dev["st"]["gd"],b.dev["st"]["rel"])

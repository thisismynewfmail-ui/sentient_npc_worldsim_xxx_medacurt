import sys, os, traceback
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, devices as DV, economy as ECO, panel as P, hooks as HK, alien_actions as AA
from tests.kinds import vigil as TV
GH=50.0
def ctx(seed=5): return K.Ctx("vigil", seed)
print("== P5 with her will held (no avert)")
for stage in ("pen","taken","gallery","loose","tether"):
    b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5); h.pin(avert=0.0)
    o=b.woman("rested"); o.n.d["taken"]["stage"]=stage; o.sm.setdefault("taken",{})["stage"]=stage
    if stage=="gallery": o.n.d["display"]={"by":"hive"}
    if stage=="tether": o.n.d["tether"]={"by":"a1"}
    if stage=="taken": b.hive.setdefault("orders",[]).append({"id":o.nid})
    o.n.pos=[h.n.pos[0],h.n.pos[1],h.n.pos[2]-6.0]; o.n.body.unconscious=False
    tot=0; last=None
    for _ in range(100):
        pc={"kind":"person","id":o.nid,"pos":tuple(o.n.pos),"dist":6.0}
        HK.percept(b.H.s.npcs,h.n,o.n,pc); h.n.percepts=[pc]; b.run(1)
    print(stage,"stage_of",AA.stage_of(b.H,o.n),"sightings sent in 100 s:",len(b.fx("hollow_seen")),"modes",h.m if hasattr(h,'m') else '')
print("== far, energy .45")
b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); h.n.body.energy=.45; b.run(1); t0=b.now; b.leave(h); b.away()
for i in range(39):
    b.run(10); s=b.dev["proc"]["s"][0]
    if s.get("dark") or i%8==0 or not any(b.dev["occ"]): print(round((b.now-t0)/GH,2),"occ",b.dev["occ"],"en",s["en"],"dark",s["dark"],"eye",round(s["eye"],3)); 
    if s.get("dark") or not any(b.dev["occ"]): break
print("== stop: which switches?")
for how in ("st.on","dev.on","stopped","running"):
    b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5); h.pin(avert=0.0)
    if how=="st.on": b.dev["st"]["on"]=False
    if how=="dev.on": b.dev["on"]=False
    if how=="stopped": b.dev["st"]["on"]=False; b.dev["proc"]["stopped"]=True
    e0=b.dev["proc"]["s"][0]["eye"]
    for _ in range(20): TV._stranger(b,h); b.run(1)
    print(how,"running",ECO.running(b.dev),"lt",b.dev["st"]["lt"],"seen",len(b.eco.get("seen") or []),"eye+",round(b.dev["proc"]["s"][0]["eye"]-e0,4),"lumen",b.dev["tray"].get("lumen"))

import sys, os, copy, json, math
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import growth as GR, panel as P, devices as DV
KD="mindseye"
def ctx(seed=5): return K.Ctx(KD, seed)
FIT=dict(energy=0.95,hunger=0.15,thirst=0.15,strain=0.0)
def sec(n): print("\n##",n)

sec("designs over 30 gh, kept staffed, tray never carried / carried")
for carry in (False,True):
    b=ctx().bed(mind=False); w=b.put("rested"); w.pin(**FIT); g=[]
    for i in range(30):
        b.run(GH)
        if carry: b.carry(0.01) if False else b.dev["tray"].update(designs=0.0) if b.tray("designs")>=1 and g.append(i) is None else None
        for x in b.women.values():
            if not x.held: b.try_put(x,**FIT)
    print("carry",carry,"held",w.held,"gained",b.gained("designs"),"tray",b.tray("designs"),"p",b.eco["study"]["designs_p"],"n",b.dev["proc"].get("n"),"ache",b.dev["proc"].get("s"), "drops",g)

sec("craft: near vs out of the world")
for out in (False,True):
    b=ctx().bed(mind=False); w=b.woman("rested")
    n=w.n; sk=getattr(n,"skills",None); print("skills type",type(sk), (sk or {}).get("crafting"))
    if n is not None: n.skills["crafting"]=0.9
    w.med["grade"]={"mind":0.5}
    b.try_put(w,out=out)
    (b.far(GH,1) if out else b.run(GH))
    print("out",out,"held",w.held,"craft",b.dev["proc"]["s"],"p",b.eco["study"]["designs_p"])

sec("near: goes out then back: craft kept?")
b=ctx().bed(mind=False); w=b.woman("rested"); w.n.skills["crafting"]=0.9; b.try_put(w); b.run(5); print(b.dev["proc"]["s"]); b.leave(w); b.run(5); print(b.dev["proc"]["s"]); b.come(w); b.run(2); print(b.dev["proc"]["s"], w.body.parts["head"]["pain"])

sec("smear / slate when the plan is whole and the tray full: her headache against the twin's")
def blocked():
    b=ctx(9).bed(mind=False); w=b.put("rested"); b.eco["study"]["designs_p"]=1.0; b.dev.setdefault("tray",{})["designs"]=1.0; b.run(2); return b,w
for v in (None,"smear","slate"):
    b,w=blocked()
    x0=b.D.exposure(b.hive,b.dev,0) if hasattr(b.D,"exposure") else None
    r=b.act(v) if v else None
    b.run(2.5*GH); print(v, r and (r.ok,r.text), "ache", w.body.parts["head"]["pain"], "body.pain", w.body.pain, "exp", x0)

sec("bend with nobody ever here, then a finished false plan -> who")
b=ctx().bed(mind=False,others=("loom",)); b.eco["study"]["designs_p"]=0.99
lock=P.clue_st(b.H,b.hive,b.dev)["frags"]; r=b.act("bend",arg=lock); print(r.ok,r.text,b.dev["proc"].get("by"))
w=b.put("rested"); b.run(0.5*GH); print("flaws",b.eco["growth"].get("flaws"),"her",w.nid,"hist",b.dev["proc"].get("hist"))
b=ctx().bed(mind=False,others=("loom",)); w=b.put("rested"); b.eco["study"]["designs_p"]=0.9; b.run(1); w.pin(flaw=0.0) 
r=b.act("bend",arg=P.clue_st(b.H,b.hive,b.dev)["frags"]); b.run(1.2*GH); print("player bent; blamed:",b.eco["growth"].get("flaws"),"her",w.nid)
up=b.other("loom"); print("player loots the false slate", b.act("slate").ok, "tray", b.tray("designs"), "flaws still:",b.eco["growth"].get("flaws"))
GR.upgrade(b.H,b.hive,up,b.unit("wright"),b.now); print("next (sound) slate's upgrade ->",up.get("flaw"))
b.far(6*DAY,60); print("notes", {k:v for k,v in (b.hive.get("notes") or {}).items()})

import sys, os, traceback
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, devices as DV, economy as ECO, panel as P, hooks as HK, alien_actions as AA
from tests.kinds import vigil as TV
GH=50.0
def ctx(seed=5): return K.Ctx("vigil", seed)
def P_(name):
    def d(f):
        print("==",name)
        try: f()
        except Exception: traceback.print_exc(limit=4)
    return d

@P_("P5 the hive's own captives as strangers (6 m)")
def p():
    for stage in ("pen","taken","gallery","loose","tether"):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
        o=b.woman("rested"); o.n.d["taken"]["stage"]=stage; o.sm.setdefault("taken",{})["stage"]=stage
        if stage=="gallery": o.n.d["display"]={"by":"hive"}
        if stage=="tether": o.n.d["tether"]={"by":"a1"}
        if stage=="taken": b.hive.setdefault("orders",[]).append({"id":o.nid})
        o.n.pos=[h.n.pos[0],h.n.pos[1],h.n.pos[2]-6.0]
        for _ in range(16):
            pc={"kind":"person","id":o.nid,"pos":tuple(o.n.pos),"dist":6.0,"displayed":(o.n.d.get("display") or {}).get("by")}
            HK.percept(b.H.s.npcs,h.n,o.n,pc); h.n.percepts=[pc]; b.run(1)
        v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
        print(stage,"| AA.stage_of",AA.stage_of(b.H,o.n),"| reported to the hive",len(b.eco.get("seen") or []),"| panel list",v["sees"],"| words",[w for w in b.words() if w=="sight"])

@P_("P27b energy: near, far, the panel's forecast")
def p():
    for e0 in (0.9,0.6,0.45):
        for far in (0,1):
            b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); h.n.body.energy=e0; b.run(1)
            v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); t0=b.now
            dark=None
            if far:
                b.leave(h); b.away(); b.run(390,step=1.0)
                s=b.dev["proc"]["s"][0]; dark=s["dark"]
            else:
                for _ in range(390):
                    b.run(1)
                    s=b.dev["proc"]["s"][0]
                    if s["dark"] is not None: dark=s["dark"]; break
                    if not h.held: break
            print("energy",e0,"far" if far else "near","panel says it burns another:",v["burn"],"(%.1f gh)"%(b.k.left(b.dev,dict(b.k.look(b.H,b.dev)),t0,400)[2]/GH),"| dark after",None if dark is None else round((dark-t0)/GH,2),"gh")

@P_("P13 unconscious water")
def p():
    b=ctx().bed(); h=b.put("calm"); b.run(3); h.n.body.thirst=0.4; h.n.body.unconscious=True; h.n.body.consciousness=0.1
    off=[k for k in b.offers(0) if k[0]=="water"]; r=b.act("water",0); print("offered",off,r.ok,r.text,"thirst",round(h.n.body.thirst,2),"unconscious",h.n.body.unconscious)

@P_("P3b far failing")
def p():
    for f in (0,1):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm",out=True)
        if f: h.sm["failing"]={"v":"blood","t":b.now}
        b.far(50.0,steps=50); print("failing",f,"eye",b.dev["proc"]["s"][0]["eye"],"lumen",(b.dev.get("tray") or {}).get("lumen"))

@P_("P30 asleep: eyes strained while shut")
def p():
    b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
    H,k=b.H,b.k; h.ah["m"]="doze"; e=b.dev["proc"]["s"][0]["eye"]
    for _ in range(50):
        H.s.clock.t+=1; h.ah["m"]="doze"; k.tick(H,b.hive,b.dev,0,h.n,h.ah,1.0,H.now())
    print("doze 1 gh: eye +",round(b.dev["proc"]["s"][0]["eye"]-e,4), "word", k.vals(H,b.hive,b.dev,0,h.n,h.sm)["word"], k.vals(H,b.hive,b.dev,0,h.n,h.sm)["said"])
    h.n.body.unconscious=True; print("unconscious word",k.vals(H,b.hive,b.dev,0,h.n,h.sm)["word"])
@P_("P31 empty/pw0/broken")
def p():
    b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5); b.dev["on"]=False; b.run(5); print("switched off: lt",b.dev["st"]["lt"],"word",b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["word"]); 
    TV._stranger(b,h); 
    for _ in range(15): TV._stranger(b,h); b.run(1)
    print("off, stranger seen:",len(b.eco.get("seen") or []), "lumen",b.dev["tray"].get("lumen"),"eye",b.dev["proc"]["s"][0]["eye"])
@P_("P32 spec: tabs and widgets; values size; log widget")
def p():
    b=ctx().bed(); h=b.put("calm"); b.run(3)
    k,C=P.kind_of(b.dev,b.H,b.hive)
    pn=K.Panel(b,b.dev,0)
    import json
    print(pn.tabs)
    def ids(o,acc):
        if isinstance(o,dict):
            if "id" in o and "t" in o: acc.append((o["t"],o["id"]))
            for v in o.values(): ids(v,acc)
        elif isinstance(o,list):
            for v in o: ids(v,acc)
        return acc
    m=[x for x in b.sent if isinstance(x,dict) and x.get("t")=="hdev_open"]
    print(len(m)); 
    if m: print(ids(m[-1],[])[:80])
    print([ (l.id,l.ltype,getattr(l,'noise',None),getattr(l,'tries',None)) for l in C.locks])

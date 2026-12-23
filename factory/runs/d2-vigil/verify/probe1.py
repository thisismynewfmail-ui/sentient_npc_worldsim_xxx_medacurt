import sys, copy, math, os, traceback
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, devices as DV, economy as ECO, panel as P
from sentient.core import errors
from tests.kinds import vigil as TV
GH=50.0
def ctx(seed=5): return K.Ctx("vigil", seed)
def P_(name):
    def d(f):
        print("==",name)
        try: f()
        except Exception: traceback.print_exc(limit=4)
    return d
ERR=[]
_r=errors.report
def rep(*a,**k):
    ERR.append((a,sys.exc_info()[1])); 
errors.report=rep
for m in (V,DV,ECO):
    pass

@P_("P1 first far beat")
def p():
    for n in (1,2,79,395):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm",out=True); b.far(395.0-1 if 0 else 395.0,steps=n); print(n,"steps lt",b.dev["st"]["lt"],"lumen",round(b.dev["tray"].get("lumen",0),3))

@P_("P2 dark noticed by work first: event/log")
def p():
    for order in ("tick first","work first"):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
        s=b.dev["proc"]["s"][0]; s["eye"]=0.5995; k=b.k; H=b.H
        got=[]
        H.s.clock.t+=1.0
        if order=="work first": k.work(H,b.hive,b.dev,1.0,H.now())
        got+=k.tick(H,b.hive,b.dev,0,h.n,h.ah,1.0,H.now())
        H.s.clock.t+=1.0
        got+=k.tick(H,b.hive,b.dev,0,h.n,h.ah,1.0,H.now())
        print(order,"dark:",s["dark"],"events",got,"log",[x for x in str(getattr(b.dev,'log',''))][:0])

@P_("P3 eased: machine goes on?")
def p():
    for ease in (None,"blood"):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
        s=b.dev["proc"]["s"][0]; k=b.k; H=b.H; e0=s["eye"]; l0=b.dev["tray"].get("lumen",0)
        if ease: h.ah["ease"]=ease
        for i in range(100):
            H.s.clock.t+=0.5
            if i%2: (k.ease if ease else k.tick)(H,b.hive,b.dev,0,h.n,h.ah,1.0,H.now())
            else: k.work(H,b.hive,b.dev,1.0,H.now())
        print(ease,"50 s: eye +%.4f lumen +%.4f"%(s["eye"]-e0,b.dev["tray"].get("lumen",0)-l0),"lt",b.dev["st"]["lt"])
    # out of the world, failing
    b=ctx().bed(); TV._at(b,7.0); h=b.put("calm",out=True); h.sm["failing"]={"v":"blood","t":b.now}
    b.far(50.0,steps=50); print("far, failing: eye",b.dev["proc"]["s"][0]["eye"],"lumen",b.dev["tray"].get("lumen"))

@P_("P4 a dark woman let out: the glass open")
def p():
    for wait in (5,60):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
        s=b.dev["proc"]["s"][0]; s["eye"]=0.5995; b.run(2)
        for _ in range(wait):
            if not h.held: break
            b.run(1)
        held=h.held; 
        if held: b.let_out(h,"freed")
        a=b.dev["st"]["open"]; b.run(2); print("dark",wait,"s, held",held,"open at once",a,"2 s later",b.dev["st"]["open"], "open_t",b.dev["proc"].get("open_t"),"now",b.now)

@P_("P5 the hive's own captives as strangers")
def p():
    from sentient.hollow import hooks as HK
    for stage in ("pen","taken","gallery","loose"):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
        o=b.woman("rested"); o.n.d["taken"]["stage"]=stage; o.sm.setdefault("taken",{})["stage"]=stage
        if stage=="gallery": o.n.d["display"]={"by":"hive"}
        if stage=="taken": b.hive.setdefault("orders",[]).append({"id":o.nid})
        o.n.pos=[h.n.pos[0],h.n.pos[1],h.n.pos[2]-9.0]
        from sentient.hollow import alien_actions as AA
        n0=len(b.fx("hollow_seen"))
        for _ in range(16):
            pc={"kind":"person","id":o.nid,"pos":tuple(o.n.pos),"dist":9.0,"displayed":(o.n.d.get("display") or {}).get("by")}
            HK.percept(b.H.s.npcs,h.n,o.n,pc); h.n.percepts=[pc]; b.run(1)
        print(stage,"stage_of",AA.stage_of(b.H,o.n),"strangers",b.k.strangers(b.H,h.n),"seen",len(b.eco.get("seen") or []),"fx",len(b.fx("hollow_seen"))-n0)

@P_("P6 cell at reserve, at cap, v1 battery")
def p():
    for lum in (0,1,3,10,1e6):
        b=ctx().bed(); h=b.put("calm"); b.run(3); b.tray("lumen",1.0)
        b.hive["lumen"]=int(min(lum,10**6)); 
        was=b.hive.get("lumen"); inv=str(sum(1 for x in b.H.s.player.inv.slots if x)) if hasattr(b.H.s.player.inv,'slots') else ''
        r=b.act("cell"); print(lum,"was",was,"->",b.hive.get("lumen"),r.ok,r.code,r.text,"tray",b.tray("lumen"))

@P_("P13 water and an unconscious woman")
def p():
    b=ctx().bed(); h=b.put("calm"); b.run(3); h.n.body.thirst=0.4; h.n.body.consciousness=0.1
    print("unconscious",h.n.body.unconscious); r=b.act("water",0); print(r.ok,r.text,"thirst",h.n.body.thirst, "mind",h.n.mind.emotions.get("contentment"))

@P_("P15 junk in proc")
def p():
    for junk in ([{}],[{"nid":"SAME"}],[{"nid":"SAME","t0":"x","at":None,"eye":"no","rep":None,"dark":"x"}],"x",[{"nid":"SAME","rep":[],"sg":{"id":"p"},"at":5}]):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(3)
        j=copy.deepcopy(junk)
        if isinstance(j,list) and j[0].get("nid"): j[0]["nid"]=h.nid
        b.dev["proc"]["s"]=j; ERR.clear(); b.run(20); n=len(ERR); 
        e=None
        try: r=b.act("perch",0); e=(r.ok,r.code,r.text)
        except Exception as x: e=repr(x)
        print(str(junk)[:70],"errors in 20 s:",n,repr(ERR[-1][1]) if ERR else "","perch",e,"lt",b.dev["st"]["lt"])
    b=ctx().bed(); h=b.put("calm"); b.run(3); b.dev["proc"].update(lt="x",hood_t="x",loop_t=None,jn="q",open_t=[]); b.dev["st"].update(hood=1,loop=1); ERR.clear(); b.run(120); print("proc junk errors",len(ERR),[repr(x[1]) for x in ERR[:2]],b.dev["st"])

@P_("P27 near vs far: energy, eye")
def p():
    out=[]
    for far in (0,1):
        b=ctx().bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5); e=h.n.body.energy; t=b.now
        if far:
            b.leave(h); b.away(); b.run(300); b.come(h); b.come_near(); b.run(1)
        else: b.run(301)
        out.append((far,round(e,4),h.held,round(h.n.body.energy,4),h.ah and h.ah.get("eye"),round(b.dev["tray"]["lumen"],3)))
    print(out)

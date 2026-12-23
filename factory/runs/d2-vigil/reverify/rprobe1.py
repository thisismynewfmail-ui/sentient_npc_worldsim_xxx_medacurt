import sys, os, traceback, math, random
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, devices as DV, economy as ECO, panel as P, hooks as HK, alien_actions as AA
from sentient.core import errors
from tests.kinds import vigil as TV
GH=50.0
ERR=[]; errors.report=lambda *a,**k: ERR.append((a,repr(sys.exc_info()[1])))
def bedof(hour=7.0, seed=5):
    b=K.Ctx("vigil",seed).bed(); TV._at(b,hour); return b
def T(name):
    def d(f):
        print("==",name)
        try: f()
        except Exception: traceback.print_exc(limit=5)
        if ERR: print("   ERRORS",len(ERR),ERR[:2]); ERR.clear()
    return d
ev=lambda b:[b.act(v).ok for v in ("junction","catch","close")]
@T("A1 junction only / caught, unsealed, then serviced; then loop")
def p():
    for steps in (("junction",),("junction","catch"),("junction","catch","close")):
        b=bedof(); b.put("calm"); b.run(3)
        r=[b.act(v).ok for v in steps]; b.k.service(b.H,b.hive,b.dev); b.run(2)
        got=ev(b); print(steps,r,"after service",got,"loop",b.dev["st"]["loop"],[ (k) for k in b.offers() if k[0] in ("junction","catch","close")])
@T("A2 far: loop ends with nobody near; occupant changes")
def p():
    b=bedof(); h=b.put("calm"); b.run(3); print(ev(b)); b.leave(h); b.away(); b.run(130,scale=5.0) ; b.come(h); b.come_near(); b.run(2); print("loop",b.dev["st"]["loop"],"again",ev(b))
@T("A2b empty lantern loops")
def p():
    b=bedof(); b.run(1); print(ev(b),b.dev["st"]["loop"]); b.run(120,scale=5.0); b.wait(40); print(ev(b))
@T("A3 energy near/far with perch, vent, several start energies, step sizes; dark hour vs forecast")
def p():
    for care in ((),("perch",),("perch","vent")):
        for e0 in (0.95,0.5,0.3):
            out=[]
            for mode in ("near1","near5","far","far-long","mixed"):
                b=bedof(7.0); h=b.put("calm"); h.n.percepts=[]; h.n.body.energy=e0; b.run(1)
                for c in care: b.act(c,0)
                t0=b.now; says=b.k.left(b.dev,b.k.look(b.H,b.dev),b.now,8*GH)[2]; s=b.dev["proc"]["s"][0]
                if mode.startswith("far"): b.leave(h); b.away()
                if mode=="far-long":
                    b.far(390.0,steps=1)
                else:
                    for i in range(78):
                        if mode=="mixed" and i==10: b.leave(h); b.away()
                        if mode=="mixed" and i==30: b.come(h); b.come_near()
                        b.run(5,scale=5.0 if mode=="near5" else 1.0)
                        if s["dark"] is not None or s["nid"] is None: break
                out.append((mode,round(says),None if s["dark"] is None else round(s["dark"]-t0),s["en"] and round(s["en"],3),round(h.n.body.energy,3) if not mode.startswith("far") else None))
            print(care,e0,out)
@T("A4 dark told once, random order of clocks, energies")
def p():
    bad=0;log=[]
    for seed in range(60):
        r=random.Random(seed); b=bedof(); h=b.put("calm"); b.run(3); H=b.H;k=b.k; s=b.dev["proc"]["s"][0]
        if seed%2: s["eye"]=0.6-0.0015*r.uniform(1,6)
        else: h.n.body.energy=0.15+0.002*r.uniform(1,5)
        got=[];tt=H.now()+r.random();tw=H.now()+r.random();lt=lw=H.now()
        n0=sum(1 for x in b.dev.get("log",[]) if "dark" in str(x))
        for _ in range(40):
            t=min(tt,tw); H.s.clock.t+=t-H.now()
            if tt<=tw: got+=k.tick(H,b.hive,b.dev,0,h.n,h.ah,t-lt,t); lt=t; tt=t+1.0
            else: k.work(H,b.hive,b.dev,t-lw,t); lw=t; tw=t+1.0
        n=sum(1 for x in b.dev.get("log",[]) if "dark" in str(x))-n0
        if got.count("dark")!=1 or n!=1: bad+=1; log.append((seed,got,n,s["dark"]))
    print("bad",bad,log[:4])
@T("A5 dark, then opened 45+ s later by the player: does the glass stand open 40 s?")
def p():
    for w in (0,20,41,60):
        b=bedof(); h=b.put("calm"); b.run(3); b.dev["proc"]["s"][0]["eye"]=0.6; b.run(2)
        held=0
        for i in range(w):
            b.run(1)
            if not h.held: break
            held+=1
        if h.held: b.let_out(h,"freed")
        n=0
        while b.dev["st"]["open"] and n<60: b.run(1); n+=1
        print("wait",w,"held on",held,"s after dark; open for",n)
@T("A6 junk fields every kind")
def p():
    vals=["x",None,-1e99,float("nan"),float("inf"),[],{},True,3]
    bad=[]
    for f in V.FRESH:
        for v in vals:
            if f=="nid": continue
            b=bedof(); h=b.put("calm"); b.run(2); b.dev["proc"]["s"][0][f]=v; ERR.clear()
            TV._stranger(b,h)
            try: b.run(6); b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); r=b.act("perch",0)
            except Exception as x: bad.append((f,v,repr(x))); continue
            if ERR: bad.append((f,v,len(ERR),ERR[0][1]))
            if not h.held or not r.ok: bad.append((f,v,"held",h.held,r.text,b.dev["proc"]["s"][0]["dark"]))
    ERR.clear(); print(len(bad)); [print("  ",x) for x in bad]
@T("A7 junk proc-level fields")
def p():
    for f in ("jn","loop_t","hood_t","open_t","spout","spout_t","lt","lt_t"):
        for v in ("x",None,float("nan"),[],-1e99,1e99):
            b=bedof(); h=b.put("calm"); b.run(2); b.dev["proc"][f]=v; b.dev["st"].update(loop=1,hood=1); ERR.clear(); b.run(10); 
            try: b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
            except Exception as x: print(f,v,"vals",repr(x))
            if ERR: print(f,v,len(ERR),ERR[0][1])
            if not math.isfinite(b.dev["st"]["lt"]): print(f,v,"lt",b.dev["st"]["lt"])
            elif b.dev["st"]["lt"]!=11.0: print(f,v,"lt after 10 s",b.dev["st"]["lt"])
    ERR.clear()
@T("A8 strangers: npc in pen then loosed; pen w/o orders; crown; carried; dist; person gone")
def p():
    b=bedof(); h=b.put("calm"); b.run(5); h.pin(avert=0.0)
    o=b.woman("rested"); o.n.pos=[h.n.pos[0],h.n.pos[1],h.n.pos[2]-6.0]
    for stage in ("pen","taken","loose","pen"):
        o.n.d["taken"]["stage"]=stage; o.sm.setdefault("taken",{})["stage"]=stage; n0=len(b.fx("hollow_seen"))
        for _ in range(45):
            pc={"kind":"person","id":o.nid,"pos":tuple(o.n.pos),"dist":6.0}; HK.percept(b.H.s.npcs,h.n,o.n,pc); h.n.percepts=[pc]; b.run(1)
        print(stage,AA.stage_of(b.H,o.n),"sent",len(b.fx("hollow_seen"))-n0)
@T("A9 player's hood over a rest; service during; hive rest lifts; hood during doze")
def p():
    b=bedof(12.0); h=b.put("rested"); h.n.percepts=[]; b.run(1); b.dev["proc"]["s"][0]["t0"]=b.now-140+2
    w=lambda: (b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["word"],b.dev["st"]["hood"],b.dev["st"]["rel"])
    b.run(20); print("rest",w()); r=b.act("hood",0); print("hood in rest",r.ok,r.text,w()); b.run(45); print("rest over",w()); b.run(20); print("60 s after",w(),[x for x in b.dev.get("log",[])][-2:])
    b.act("hood",0); b.run(3); b.k.service(b.H,b.hive,b.dev); b.run(1); print("serviced",w())

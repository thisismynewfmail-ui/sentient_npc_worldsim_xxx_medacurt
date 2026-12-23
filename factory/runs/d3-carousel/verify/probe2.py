import sys, random, traceback, math
exec(open(__file__.replace("probe2","probe1")).read().split('print("--- P1 regrade')[0])
from sentient.core import errors
from sentient.hollow import dev_carousel as CAR, panel as P, alarm as AL
def sec(name):
    def w(f):
        print("\n###",name)
        try: f()
        except Exception: traceback.print_exc()
    return w
def exits(b,movers=None):
    snap=C.snapshot(b.H,b.hive,b.now,C._cs(b.hive))
    if movers: snap["movers"]={"world":5,"calls":0,"bg":5}
    D_=A._Decision(snap,b.now,random.Random(1))
    return A._exit_list(D_), A.allocate(snap,b.now,random.Random(1),D=D_)
@sec("P1c regrade carried off by the exit; the entry never refreshed")
def _():
    b=ctx().bed(others=("shelfward","berth"))
    h=b.woman("rested"); b.hive["ledger"][h.nid]={"t":200.0,"g":dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)}
    b.put(h); b.run(10.0)
    print(exits(b,True)[1]); b.let_out(h,"transfer"); print(show(b,h), "now",b.now, "in", h.dev and h.dev["kind"])
    pl=C._plan_carousel
@sec("P2 low torque: session length and whether hand turned finishes")
def _():
    b=ctx().bed(); b.line("torque",.1); h=b.put("rested"); print("session gh",(h.ah["end_t"]-b.now)/GH)
    for i in range(80):
        if "turn" in b.open_chores(): b.do("turn","u" if 0 else None)
        b.run(2.5)
    print(show(b,h), h.events)
    b=ctx().bed(); b.line("torque",.1); h=b.put("rested",out=True); b.away(); print("far session gh",(h.sm["taken"]["end_t"]-b.now)/GH); b.run(200.0,every=20.0); print(show(b,h))
    b=ctx().bed(); h=b.put("rested"); b.line("torque",.1); b.run(30); b.run(40); print("in sight, no keeper, torque lost after put:",show(b,h))
@sec("P3 far reading v near truth")
def _():
    out=[]
    for s in range(12):
        c=ctx(s); b=c.bed(); 
        h=b.woman("rested"); T=CAR.truths(h.n,None,h.nid)
        b.put(h,out=True); b.run(GH*1.2,every=5.0)
        g=b.hive["ledger"][h.nid]["g"]
        out.append((round(T["stamina"],2),g["stamina"],round(T["voice"],2),g["voice"],round(T["build"],2),g["build"],round(T["mind"],2),g["mind"],"c",g["c"]))
    for o in out: print(o)
@sec("P3b archive: far then near, no falter -> suspected?")
def _():
    n=0;tot=0
    for s in range(30):
        c=ctx(s); b=c.bed(doctrine="archive"); h=b.woman("rested"); h.pin(falter=0.0)
        b.put(h,out=True); b.run(GH*1.2,every=5.0)
        if h.held: b.let_out(h)
        b.hive["ledger"][h.nid]["t"]=b.now-2.2*DAY
        b.come(h); b.put(h); h.pin(falter=0.0); b.run(GH*1.1)
        tot+=1; e=b.hive["ledger"][h.nid]; n+=bool(e["sus"])
    print("honest women marked as holding back:",n,"of",tot, b.hive.get("doctrine"))
@sec("P4 archive: poor reading over a 2.2 day old entry")
def _():
    b=ctx().bed(doctrine="archive"); h=b.woman("rested")
    b.hive["ledger"][h.nid]={"t":b.now-2.2*DAY,"g":dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)}
    t=b.hive["ledger"][h.nid]["t"]
    b.put(h)
    for k,v in (("lancet",1),("horn",.4),("grip",.4),("bell",.2)): b.act("dial",arg=[k,v])
    b.run(GH*1.2); print("entry replaced:",b.hive["ledger"][h.nid]["t"]!=t, "hive doctrine",b.hive.get("doctrine"))
    print("cloud offered on an entry already stale (archive 2.2 d):", ("cloud",0) in b.offers(0))
@sec("P4b clouded at an early clock, poor reading")
def _():
    b=ctx().bed(); b.H.s.clock.t=1000.0; h=b.woman("rested")
    b.hive["ledger"][h.nid]={"t":0,"g":dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)}
    b.put(h)
    for k,v in (("lancet",1),("horn",.4),("grip",.4),("bell",.2)): b.act("dial",arg=[k,v])
    b.run(GH*1.2); print(b.hive["ledger"][h.nid].get("t"))
@sec("P5 junk")
def _():
    errs=[]; orig=errors.report
    def rep(*a,**k):
        errs.append((a, repr(sys.exc_info()[1]))); 
    errors.report=rep
    J=[None,"x",float("nan"),float("inf"),-1e9,1e300,[],{},True]
    try:
        for f in ("ph","pt","rate","halt","halt_ph","s","bt","day","today","loot","hand_t","lock_t","hand"):
            for j in J:
                b=ctx().bed(); h=b.put("rested"); b.run(3.0); b.dev["proc"][f]=j; errs.clear(); r=None
                try:
                    b.run(12.0); b.offers(h.slot); b.act("halt"); b.act("band"); b.run(3.0); n1=len(errs)
                    b.run(65.0); e=b.hive["ledger"].get(h.nid)
                    ph=b.dev["proc"].get("ph")
                    bad=not(isinstance(ph,(int,float)) and math.isfinite(ph))
                except Exception as ex: r=repr(ex)[:120]; bad=False
                if errs or r or bad: print(f,repr(j),"->",len(errs),"errors", errs[0][1][:90] if errs else "", "RAISED "+r if r else "", "ph bad" if bad else "")
        for f in ("id","p0","p","dw","q","rd","tru","cuff","done"):
            for j in J:
                b=ctx().bed(); h=b.put("rested"); b.run(3.0); b.dev["proc"]["s"][h.slot][f]=j; errs.clear(); r=None
                try: b.run(12.0); b.offers(h.slot); b.run(60.0)
                except Exception as ex: r=repr(ex)[:120]
                if errs or r: print("s."+f,repr(j),"->",len(errs),errs[0][1][:90] if errs else "", r or "")
        for what in ("tray","st"):
            for j in ({},):
                b=ctx().bed(); h=b.put("rested"); b.dev[what]=j; errs.clear(); r=None
                try: b.run(12.0); b.offers(h.slot); b.act("lock"); b.run(10.0)
                except Exception as ex: r=repr(ex)[:120]
                if errs or r: print(what,j,len(errs),errs[0][1][:90] if errs else "",r or "")
        for j in J:
            b=ctx().bed(); h=b.woman("rested"); b.hive["ledger"][h.nid]=j; b.put(h); errs.clear(); r=None
            try: b.run(12.0); b.offers(h.slot); b.act("cloud",slot=h.slot); b.run(60.0)
            except Exception as ex: r=repr(ex)[:120]
            if errs or r: print("ledger",repr(j),len(errs),errs[0][1][:90] if errs else "",r or "")
            b=ctx().bed(); h=b.woman("rested"); b.hive["ledger"][h.nid]={"t":j,"g":j,"cf":j}; b.put(h); errs.clear(); r=None
            try: b.run(12.0); b.offers(h.slot); b.act("cloud",slot=h.slot); b.run(60.0)
            except Exception as ex: r=repr(ex)[:120]
            if errs or r: print("ledger.t/g/cf",repr(j),len(errs),errs[0][1][:90] if errs else "",r or "")
    finally: errors.report=orig

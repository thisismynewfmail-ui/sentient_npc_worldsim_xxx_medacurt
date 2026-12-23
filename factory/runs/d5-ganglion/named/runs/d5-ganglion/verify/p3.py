import sys, os, collections, json, math, random
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()]
sys.dont_write_bytecode=True
from kinds import Ctx, GH, PROFILES
from sentient.hollow import kindspec as KS, economy as ECO, alarm as AL
only=set(sys.argv[1:])
def sec(f):
    if only and f.__name__ not in only: return
    print("=====",f.__name__)
    try: f()
    except Exception:
        import traceback; traceback.print_exc()
@sec
def screams60():
    for scale in (1.0,60.0):
        ctx=Ctx("ganglion",seed=3); b=ctx.bed(mind=False); d=KS.deck_index(b.dev); two=b.device("ganglion",deck=d+1)
        for x in (b.dev,two): b.put("rested",dev=x).pin(scream=1.0)
        b.run(390,scale=scale)
        print("x%g"%scale,"real s",390/scale,"screams",len(b.fx("hollow_scream")),"per real s",round(len(b.fx("hollow_scream"))/(390/scale),2),"nerve",b.line("nerve"))
@sec
def chain():
    # same-deck pair, real minds, seeds: total screams and slack share over a shift, per seed
    for scale in (1.0,60.0):
        for seed in range(6):
            ctx=Ctx("ganglion",seed=seed); b=ctx.bed(); d=KS.deck_index(b.dev); ds=[b.dev,b.device("ganglion",deck=d+1),b.device("ganglion",deck=(d+1)%3+1)]
            for x in ds: b.put("angry",dev=x)
            sl=0; n=0
            for i in range(35):
                b.run(10,scale=scale); n+=1; sl+=b.line("nerve")<0.05
            print("x%g seed %d screams %d slack share %.2f real %.0fs"%(scale,seed,len(b.fx("hollow_scream")),sl/n,350/scale))
@sec
def floor():
    bad=0; low={}
    for prof in PROFILES:
        for scale in (40.0,200.0):
            for out in (False,True):
                ctx=Ctx("ganglion",seed=11); b=ctx.bed(mind=not out,others=("cradle","vine","berth"))
                why=b.try_put(prof,out=out)
                if why: print(prof,"refused",why); continue
                h=b.last; m=collections.defaultdict(lambda:9.0)
                if out: b.far(2400,48); b.come(h); b.run(5)
                else:
                    for i in range(48):
                        b.run(50,scale=scale)
                        if h.n is None: break
                        B=h.body
                        m["en"]=min(m["en"],B.energy); m["blood"]=min(m["blood"],1-B.blood_loss); m["cons"]=min(m["cons"],B.consciousness)
                        if not B.alive: bad+=1; print("DEAD",prof,scale)
                n=h.n
                if n is not None and not n.body.alive: bad+=1; print("DEAD",prof,out)
                print(prof,scale,"out" if out else "in",{k:round(v,2) for k,v in m.items()},"held",bool(h.dev),"head",round(max([p.get("pain",0) for k,p in n.body.parts.items() if k=="head"] or [0]),2) if n else None)
    print("bad",bad)
@sec
def broken_line():
    ctx=Ctx("ganglion",seed=3); b=ctx.bed(mind=False); d=KS.deck_index(b.dev); others=[b.device("ganglion",deck=x+1) for x in range(3) if x!=d]
    b.run(300); print("empty, whole",b.line("nerve")); b.dev["broken"]=True; ECO.invalidate(b.hive); b.run(300); print("the deck's only knot broken",b.line("nerve"))
    ctx=Ctx("ganglion",seed=3); b=ctx.bed(mind=False); h=b.put("rested"); b.run(100); b.equip(); b.act("cap"); b.wait(3); b.run(3); b.act("rod"); b.run(5); print("grounded",b.line("nerve")); b.dev["broken"]=True; b.run(300); print("only knot of the hive, grounded then broken, 6 gh on",b.line("nerve"),b.eco["hold"])
@sec
def hidden():
    import inspect; print(inspect.getsource(AL.hidden))
    from unittest import mock
    ctx=Ctx("ganglion",seed=3); b=ctx.bed(mind=False); b.equip(); b.put("rested")
    with mock.patch.object(AL,"hidden",lambda *a,**k:True):
        b.act("cap"); b.wait(3); b.run(3); r=b.act("rod"); b.run(30); print("hidden rod",r.ok,"alarm",b.hive.get("alarm"), "held", b.eco["hold"])
        print("out", b.sequence("out",0)); b.run(30); print("alarm",b.hive.get("alarm"), b.hive.get("notes"))
@sec
def text():
    ctx=Ctx("ganglion",seed=3); b=ctx.bed(); h=b.put("rested"); b.run(100); b.act("shunt",0); b.act("filaments",0); b.run(3); print("shunted, filaments up:",b.k.body_text(h.n,b.now))
    print(b.panel(0,"held").vals)
@sec
def stress():
    import statistics as S
    for prof in ("calm","rested"):
        for act in (None,"shunt"):
            r=[]
            for seed in range(12):
                ctx=Ctx("ganglion",seed=seed); b=ctx.bed(); h=b.put(prof); b.run(5); 
                if act: b.act("shunt",0)
                s0,f0=h.n.mind.stress,h.feel("fear"); b.run(45); r.append((h.n.mind.stress-s0,h.feel("fear")-f0))
            print(prof,act,"d stress %.3f d fear %.3f over 45 s"%(S.mean(x[0] for x in r),S.mean(x[1] for x in r)))

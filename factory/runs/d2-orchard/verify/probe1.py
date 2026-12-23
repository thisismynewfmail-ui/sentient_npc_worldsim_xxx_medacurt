import sys, os, json, math, copy, traceback
sys.path.insert(0, os.getcwd()+"/tests"); sys.path.insert(0, os.getcwd())
import test_hollow_kind as TK
from sentient.hollow import dev_orchard as O, economy as ECO, devices as D, kindspec as KS
from sentient.core import errors
r = TK.Run("orchard", int(sys.argv[1]) if len(sys.argv)>1 else 5150, False)
ctx = r.ctx("OWN")
GH=O.GH
def sec(name):
    def d(f):
        print("=====", name)
        try: f()
        except Exception: traceback.print_exc()
    return d
def S(bed, her): return bed.dev["proc"]["s"][her.slot]

@sec("bone/hush/titre, near vs far, 18 h")
def _():
    for out in (False, True):
        bed=ctx.bed(mind=False); bed.stock("haem",0)
        w=bed.put("rested", out=out, bone=0.7)
        w.med["bone"]=0.7; w.med["hush"]=0.5; w.med["calls"]={"rest":0.5}; w.med["titre"]=0.4
        if w.body is not None and not out: w.body.bone=0.7
        bed.run(18*GH, scale=10)
        print("out" if out else "in ", {k:w.med.get(k) for k in ("bone","hush","calls","titre","tone")})
    from sentient.hollow import dev_cradle as C
    m={"bone":0.7}; C.drift(m,18); print("OUT would give bone", m)

@sec("warm event & temperature")
def _():
    for t0,dial in ((36.9,None),(37.0,None),(35.5,None),(35.5,36.9)):
        bed=ctx.bed(mind=False)
        w=bed.put("rested", temp=t0)
        if dial:
            for v in (36.7,36.8,36.9): print(bed.act("dial", w.slot, {"id":"warm","v":v}).__dict__ if hasattr(bed.act,'__call__') else None)
        tr=[]
        for i in range(12):
            bed.run(0.5*GH); tr.append(round(w.body.temp,2))
        print(t0,dial,"temps",tr,"warm events",[round(e[0]-bed.events[0][0]) for e in bed.events if e[2]=="warm"], bed.k and O.P.dial(bed.dev,"warm",w.slot))

@sec("events of a rested woman over a stay")
def _():
    bed=ctx.bed(mind=False); w=bed.put("drained")
    bed.run(12*GH)
    from collections import Counter
    print(Counter(e[2] for e in bed.events))

@sec("empty crown")
def _():
    bed=ctx.bed(mind=False); ws=bed.fill("drained")
    bed.dev["proc"]["fr"]=0.0; bed.eco["debt"]["gel"]=50.0; bed.stock("gel",0)
    p=ws[0].med["plasma"]; bed.run(2*GH); 
    print("fr",bed.dev["st"]["fr"],"dr",bed.dev["st"]["dr"],"plasma/day",(p-ws[0].med["plasma"])*12,"debt",bed.eco["debt"])
    v=bed.panel(ws[0].slot).vals; print({k:v.get(k) for k in ("fn:trunk","trunk","fn:why","fn:fr")}) 

@sec("junk in a save")
def _():
    junk=[("proc",{"s":[None]*6}),("proc",{"s":"x"}),("proc",{"s":[{"h":"x","ml":None,"r":"q","txh":"z","tx":None}]*6}),("proc",{"s":[{"h":float('nan'),"ml":float('nan'),"r":float('nan'),"txh":float('nan')}]*6}),
      ("proc","x"),("proc",None),("proc",{"fr":"x"}),("proc",{"fr":float("nan")}),("st",{"dr":"x"}),("st",{"dr":[None]*6}),("st",{"dr":[1]}),("st",{}),("pend","x"),("shown","x"),("shown",{"dr":["x"]*6}),("sc",None),("sc",[[1,2]])]
    for k,v in junk:
        bed=ctx.bed(mind=False); w=bed.put("drained"); wo=bed.put("drained",out=True); bed.run(5)
        n0=TK.errs()
        v=copy.deepcopy(v)
        if k=="proc" and isinstance(v,dict) and isinstance(v.get("s"),list) and v["s"] and isinstance(v["s"][0],dict):
            v["s"]=[dict(v["s"][0], nid=(bed.dev["occ"][i] if i<len(bed.dev["occ"]) else None)) for i in range(6)]
        bed.dev[k]=v
        e=None
        try:
            bed.run(60); bed.run(60)
            try: bed.panel(w.slot).vals
            except Exception as x: e="panel %r"%x
        except Exception as x: e=repr(x)
        es=TK.errs() if hasattr(TK,"errs") else None
        print("JUNK",k,repr(v)[:60],"->",e, "ERRS",{str(a)[:80]:b for a,b in TK.new_in(es,n0).items()}, "proc", json.dumps(bed.dev.get("proc"),default=str)[:140])

@sec("pour: which food, loops")
def _():
    bed=ctx.bed(mind=False); w=bed.put("drained"); bed.dev["proc"]={"fr":1.0}; bed.run(2)
    inv=bed.H.s.player.inv
    from sentient.items import items as I
    d=I.get("drip_flask"); print("drip_flask", d and {k:d.get(k) for k in ("cat","food","nut","name")})
    foods=[k for k in ("bread","drip_flask","apple","hollow_gel","cake") if I.get(k)]
    print(foods,[I.get(k).get("cat") for k in foods])
    print(I.get("bread"))

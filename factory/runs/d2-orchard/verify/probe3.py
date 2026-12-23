import sys, os, json, math, copy, traceback
sys.path.insert(0, os.getcwd()+"/tests"); sys.path.insert(0, os.getcwd())
import test_hollow_kind as TK
from sentient.hollow import dev_orchard as O, economy as ECO, devices as D, kindspec as KS, panel as P
GH=O.GH
def mk(kind="orchard"):
    return TK.Run(kind, int(sys.argv[1]) if len(sys.argv)>1 else 5150, False).ctx("OWN")
ctx=mk()
def sec(name):
    def d(f):
        print("=====", name)
        try: f()
        except Exception: traceback.print_exc()
    return d
def S(bed, her): return bed.dev["proc"]["s"][her.slot]
def why(x): return (x.ok, x.code, x.text)

@sec("starving, parched, frozen, exhausted, but no deficits")
def _():
    bed=ctx.bed(mind=True); w=bed.put("rested", hunger=0.95, thirst=0.9, temp=34.0, energy=0.05, plasma=0.0,hb=0.0,plt=0.0)
    bed.run(1.1*GH)
    print({k:round(getattr(w.body,k),2) for k in ("hunger","thirst","temp","energy","starve","dehyd")}, [e[2] for e in bed.events])
    v=bed.k.vals(bed.H,bed.hive,bed.dev,w.slot,w.n,None); print({k:v[k] for k in ("whole","why","for_blood")}); print(bed.k.body_text(w.n,bed.now))
    print("exit rule met?", [KS.test(c, n=w.n, dev=bed.dev, hive=bed.hive) if False else c for c in KS.field("orchard","exit",2)[0][0]])
@sec("empty couch vals / no slot")
def _():
    bed=ctx.bed(mind=False); print({k:v for k,v in bed.k.vals(bed.H,bed.hive,bed.dev,0,None,None).items() if k in("whole","why","type","rate","trunk")})
@sec("reset by the hive")
def _():
    for unit in (False,True):
        bed=ctx.bed(mind=False); w=bed.put("drained"); 
        if unit: print("unit", bed.unit("drone"), O.has_caste(bed.H,bed.hive,"drone"))
        bed.run(5); print(why(bed.act("close",w.slot))); bed.run(10); bed.away(); bed.run(1.3*GH); print(unit, S(bed,w)["shut"], S(bed,w)["seal_t"])
@sec("alarm of a release, against other kinds")
def _():
    for k in ("orchard","cradle","frame"):
        c=mk(k); bed=c.bed(mind=False); w=bed.put("drained" if k!="frame" else "rested"); bed.run(20); a0=bed.hive.get("alarm"); 
        print(k, a0, bed.release(w), bed.hive.get("alarm"))
    bed=ctx.bed(mind=False); w=bed.put("drained"); bed.run(5); 
    for v in ("close","easeout","free"):
        bed.act(v,w.slot); print(v, bed.hive.get("alarm")); bed.wait(3)
@sec("creative hidden release/loot")
def _():
    bed=ctx.bed(mind=False); w=bed.put("drained"); bed.run(5)
    p=bed.H.s.player
    for attr in ("creative","mode"): print(attr, getattr(p,attr,None))
@sec("empty crown, panel words")
def _():
    bed=ctx.bed(mind=False); ws=bed.fill("drained"); bed.dev["proc"]["fr"]=0.0; bed.eco["debt"]["gel"]=50.0; bed.stock("gel",0); bed.run(20)
    v=bed.k.vals(bed.H,bed.hive,bed.dev,0,ws[0].n,None); print({k:v[k] for k in ("fr","trunk","rate","drops","fruits","sap","canister","why","drip6")}, "full offered", [k for k in bed.offers(0) if k[0] in("full","pour")])
@sec("I-MS exposures: pull on refuse, mode of her")
def _():
    bed=ctx.bed(mind=False); bed.stock("haem",20); ws=[bed.put("drained",hb=0.3) for _ in range(6)]; bed.run(60); print(ECO.stock_of(bed.hive,"haem"), [S(bed,w)["tx"] for w in ws], bed.dev["st"]["tx"])
@sec("matched: rare types")
def _():
    print({t:sum(s for k,s in O.SHARES if k in O.MATCH[t]) for t in O.MATCH})

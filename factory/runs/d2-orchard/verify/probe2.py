import sys, os, json, math, copy, traceback
sys.path.insert(0, os.getcwd()+"/tests"); sys.path.insert(0, os.getcwd())
import test_hollow_kind as TK
from sentient.hollow import dev_orchard as O, economy as ECO, devices as D, kindspec as KS, panel as P
r = TK.Run("orchard", int(sys.argv[1]) if len(sys.argv)>1 else 5150, False)
ctx = r.ctx("OWN"); GH=O.GH
def sec(name):
    def d(f):
        print("=====", name)
        try: f()
        except Exception: traceback.print_exc()
    return d
def S(bed, her): return bed.dev["proc"]["s"][her.slot]
def why(x): return (x.ok, x.code, x.text)

@sec("dial warm effect, body temp per 6 real min")
def _():
    for t0 in (34.5,35.5,36.5):
        for v in (None,36.9):
            bed=ctx.bed(mind=False); w=bed.put("rested", temp=t0)
            if v:
                for q in (36.7,36.8,36.9): a=bed.act("dial", w.slot, ["warm",q])
                print(why(a), O.P.dial(bed.dev,"warm",w.slot))
            tr=[]
            for i in range(10): bed.run(10); tr.append(round(w.body.temp,3))
            print(t0,v,tr,"st.warm",bed.dev["st"]["warm"], [e[2] for e in bed.events])
@sec("feverish")
def _():
    bed=ctx.bed(mind=False); w=bed.put("rested", temp=38.9)
    tr=[]
    for i in range(8): bed.run(10); tr.append(round(w.body.temp,3))
    print(tr,[e[2] for e in bed.events])
@sec("verbs: full, transfuse, close mid-unit, reopen by the hive, override")
def _():
    bed=ctx.bed(mind=False); bed.stock("haem",10); w=bed.put("rested", blood_loss=0.12)
    print("before taste", why(bed.act("transfuse", w.slot)))
    bed.run(30); b0=w.body.blood
    h0=ECO.stock_of(bed.hive,"haem")
    print("transfuse", why(bed.act("transfuse", w.slot)), "haem", h0, ECO.stock_of(bed.hive,"haem"))
    bed.run(25); print("half", round(w.body.blood-b0), S(bed,w)["txh"], bed.dev["st"]["tx"], [e[2] for e in bed.events])
    print("full", why(bed.act("full", w.slot)), why(bed.act("full", w.slot)))
    print("free early", why(bed.act("free", w.slot)), why(bed.act("easeout", w.slot)))
    print("close", why(bed.act("close", w.slot)), why(bed.act("close", w.slot)))
    bed.run(5); print(bed.dev["st"]["tx"],bed.dev["st"]["dr"])
    bed.away(); bed.run(1.2*GH); print("unseen 1.2h", S(bed,w), bed.dev["st"])
    bed.come_near(); print("override offers", {k:(getattr(v,'en',None) or str(v)[:80]) for k,v in bed.offers(w.slot).items()})
@sec("women effect of dial/verbs on out-of-world")
def _():
    bed=ctx.bed(mind=False); bed.stock("haem",10); w=bed.put("drained", out=True, hb=0.1, plasma=0.1); bed.run(40)
    print(sorted(str(k) for k in bed.offers(w.slot)))
    for v in ("full","transfuse","close","easeout"): print(v, why(bed.act(v,w.slot)))
    print(S(bed,w)); print("free", why(bed.act("free",w.slot)), bed.dev["occ"])
@sec("near/far twin with drained, haem, 1 step vs many")
def _():
    for n in (1,7,50,1200):
        bed=ctx.bed(mind=False); bed.stock("haem",20); w=bed.put("drained", out=True, plasma=0.6,hb=0.3,plt=0.4); bed.far(1200,steps=n)
        print(n,{k:w.med.get(k) for k in ("plasma","hb","plt","tone","strain","bl")}, {k:S(bed,w)[k] for k in ("ml","h","tx","txh")}, bed.dev["proc"]["fr"])
@sec("save/reload mid session")
def _():
    bed=ctx.bed(mind=False); bed.stock("haem",20); w=bed.put("drained", plasma=0.6,hb=0.3); bed.run(40)
    d=json.loads(json.dumps(bed.dev)); print("json ok", d["proc"]["s"][w.slot]==S(bed,w))
@sec("pour loop with a flask")
def _():
    bed=ctx.bed(mind=False); w=bed.put("drained"); bed.dev["proc"]["fr"]=2.0; bed.stock("gel",30); bed.stock("water",30); bed.run(2)
    inv=bed.H.s.player.inv
    print("take", why(bed.act("dripflask")), [s for s in inv.slots if s] if hasattr(inv,"slots") else inv)
    f=bed.dev["proc"]["fr"]
    print("pour", why(bed.act("pour")), bed.dev["proc"]["fr"]-f)
    bed.wait(5)
    inv.add("salt",1) if hasattr(inv,"add") else None
    print("pour again", why(bed.act("pour")))
@sec("logs/close alarm hidden")
def _():
    bed=ctx.bed(mind=False); w=bed.put("drained"); bed.run(60)
    a=bed.hive.get("alarm"); print("alarm",a, bed.release(w), bed.hive.get("alarm"))
@sec("dark deck")
def _():
    bed=ctx.bed(mind=False); w=bed.put("drained"); bed.band("shed"); bed.run(20); print(bed.dev["st"]); bed.band("release"); bed.run(20); print(bed.dev["st"], bed.dev["occ"][w.slot]);
@sec("left_h vs reality")
def _():
    bed=ctx.bed(mind=False); bed.stock("haem",0); w=bed.put("drained",plasma=0.3,hb=0.1,plt=0.2); bed.run(1)
    left=bed.k.left_h(bed.hive,bed.dev,w.slot,w.med); t=0
    while bed.k.left_h(bed.hive,bed.dev,w.slot,w.med)>0 and t<60: bed.run(GH/2); t+=.5
    print("said",left,"took",t, [e for e in bed.events if e[2]=="mended"], S(bed,w)["ml"])

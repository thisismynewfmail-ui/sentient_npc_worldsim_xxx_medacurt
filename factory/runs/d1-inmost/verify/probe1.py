import sys, os, json, copy, traceback
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
import tests.kinds as K
from sentient.hollow import cantor as CANTOR, economy as ECO, devices as D, panel as P, kindspec as KS, ambient as AMB
import sentient.hollow.dev_inmost as DI
seed=int(os.environ.get("FUZZ_SEED","5"))
ctx=K.Ctx("inmost",seed); GH=50.0
def sec(name):
    def w(f):
        print("==",name)
        try: f()
        except Exception: traceback.print_exc(limit=6)
    return w
@sec("P1 warm dial and her fear (twin beds, mind on, fear set 0.02)")
def _():
    a,b=ctx.beds(2)
    out=[]
    for i,bed in enumerate((a,b)):
        h=bed.put("calm"); h.set(fear=0.02)
        bed.run(30)
        if i: print("  act dial", bed.act("dial",None,{"id":"warm","v":36.9}), bed.act("dial",None,["warm",36.9]), P.dial(bed.dev,"warm"))
        h.set(fear=0.0); s0=h.n.mind.stress
        tr=[]
        for _ in range(12):
            bed.run(50); tr.append((round(h.feel("fear"),4)))
        out.append(tr); print("  warm" if i else "  base", tr, "stress %.4f->%.4f"%(s0,h.n.mind.stress),"temp",round(h.body.temp,2),"flow",round(bed.line("flow"),4),
              [s["why"] for s in h.n.mind.sources.get("fear",[])][-2:])
@sec("P1b direct: dial set, isolated feel()")
def _():
    for f0 in (0.0,0.05,0.3,0.8):
        r=[]
        for warm in (36.6,36.9):
            bed=ctx.bed(mind=False); h=bed.put("calm"); bed.dev.setdefault("p",{})["warm"]=warm
            n=h.n; n.mind.emotions["fear"]=f0
            for _ in range(300): bed.k.feel(bed.H,n,h.ah,{},{},{"dev":bed.dev,"held_d":0.0},bed.now,1.0)
            r.append(round(n.mind.emotions["fear"],4))
        print("  fear0",f0,"-> 300 feel() calls: dial 36.6:",r[0]," dial 36.9:",r[1], " P.dial=",P.dial(bed.dev,"warm"))
@sec("P2 the player frees her after the Cantor's order is out (released set)")
def _():
    for arranged in (0,1):
        bed=ctx.bed(mind=False); h=bed.put("rested"); bed.run(4*GH)
        if arranged: CANTOR._cs(bed.hive)["heart"].setdefault(bed.dev["id"],{})["released"]=round(bed.now,1)
        a0=bed.hive["alarm"]; bed.run(20)
        a0=bed.hive["alarm"]; r=bed.act("cut",0)
        print("  arranged",arranged,"cut",bool(r),"alarm +%.2f"%(bed.hive["alarm"]-a0),"stumble",bed.eco.get("stumble_t"),"fx",[m["what"] for m in bed.fx("hollow_heart")],"st",bed.tile()["st"])
@sec("P14 ways out")
def _():
    for w in ctx.WAYS:
        bed=ctx.bed(mind=False); h=bed.put("rested"); bed.run(2*GH); a0=bed.hive["alarm"]
        try: ok=bed.let_out(h,w)
        except Exception as e: ok=repr(e)
        print("  %-9s out=%s alarm+%.2f stumble=%s fx=%s st=%s"%(w,ok,bed.hive["alarm"]-a0,bool(bed.eco.get("stumble_t")),[m["what"] for m in bed.fx("hollow_heart")],bed.tile()["st"]))
@sec("P8 the line itself through a handover")
def _():
    bed=ctx.bed(mind=False); h=bed.put("rested"); bed.run(6*GH); 
    CANTOR._cs(bed.hive)["heart"].setdefault(bed.dev["id"],{})["released"]=round(bed.now,1); print("  before",round(bed.line("flow"),3)); bed.let_out(h,"transfer")
    print("  ",[ (t, (bed.run(10,hive="work"),round(bed.line("flow"),3))[1], bed.tile()["st"]["ho"]) for t in range(10,130,10)])
@sec("P5 eased")
def _():
    bed=ctx.bed(); h=bed.put("rested"); bed.run(100)
    print("  before",bed.dev["proc"]["her"],bed.tile()["st"]["bpm"],round(h.body.hr))
    h.set(energy=0.05); h.set(fear=0.9)
    bed.run(5); print("  ease=",h.ah.get("ease") if h.held else "out", "her",bed.dev["proc"].get("her"),"st",bed.tile()["st"], "hr",round(h.body.hr) if h.body else None)
    bed.run(60); print("  ease=",h.held and h.ah.get("ease"),"her",bed.dev["proc"].get("her"),"st",bed.tile()["st"],"failing",h.n and h.n.d.get("failing"), "energy",h.body.energy, "flow",bed.line("flow"),"lumen made",bed.gained("lumen"))
    for v in ("thirst","blood_loss"):
        bed=ctx.bed(); h=bed.put("rested"); bed.run(100); h.set(blood_loss=0.33); h.set(fear=0.9); bed.run(8)
        print("  blood .33: ease",h.held and h.ah.get("ease"),"proc.her",bed.dev["proc"].get("her"),"real fear",round(h.feel("fear"),2),"real hr",round(h.body.hr),"tile bpm",bed.tile()["st"]["bpm"]); break
@sec("P6 stopped / fault / jam states")
def _():
    for name,fn in (("on False",lambda b:b.dev.update(on=False)),("jam",lambda b:b.dev.update(jam=True)),("broken",lambda b:b.dev.update(broken=True)),("fault",lambda b:b.dev.update(fault=True)),("bank0",lambda b:b.bank(0.0,deck=2)),("shed",lambda b:b.band("shed",deck=2)),("failed",lambda b:b.band("failed",deck=2))):
        bed=ctx.bed(mind=False); h=bed.put("rested"); bed.run(4*GH); f0=bed.line("flow"); g0=bed.gained("lumen"); fn(bed); bed.run(3*GH)
        AMB.update(bed.H,bed.hive,bed.now)
        print("  %-8s held=%s flow %.2f->%.2f lumen+%.4f rate=%.2f st=%s lamp=%s amb=%s open=%s"%(name,h.held,f0,bed.line("flow"),bed.gained("lumen")-g0,bed.rate(),bed.tile()["st"],bed.k.lamp(bed.H,bed.hive,bed.dev),[a.get("bpm") for a in bed.eco["amb"]],bed.open_chores()))
        try:
            v=bed.panel(0).vals; print("      says:",v.get("word"), v.get("taken"), v.get("bpm"), v.get("band"))
        except Exception as e: print("      panel",repr(e))

import sys, os, json, copy, random
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()]
sys.dont_write_bytecode=True
import kinds as K
from kinds import Ctx, GH
from sentient.hollow import economy as ECO, kindspec as KS, social as SOC, dev_ganglion as G
from sentient.core import errors
only=set(sys.argv[1:])
def sec(f):
    if only and f.__name__ not in only: return
    print("=====",f.__name__)
    try: f(Ctx("ganglion",seed=int(os.environ.get("S","5"))))
    except Exception:
        import traceback; traceback.print_exc()
@sec
def shunt_fear(ctx):
    for act in (None,"shunt","dark"):
        b=ctx.bed(); h=b.put("calm"); b.run(20); h.set(fear=0.0,anxiety=0.0)
        s0=h.n.mind.stress
        if act=="shunt": print(b.act("shunt",0).ok)
        if act=="dark": b.equip(); print(b.act("cap").ok)
        out=[]
        for i in range(12):
            b.run(10); out.append((round(h.feel("fear"),3), round(h.n.mind.stress,3)))
        print(act, out, "ns",h.ah["ns"], h.mode)
@sec
def rumours(ctx):
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(5)
    b.k.sign(b.H,b.hive,b.dev,0,h.nid,b.now); b.k._learn(b.H,b.hive,b.dev,h.nid,"route",b.now)
    print(json.dumps((b.hive.get("social") or {}).get("rum"))[:600])
    b=ctx.bed(mind=False); h=b.put("rested",out=True); b.far(5)
    b.k.sign(b.H,b.hive,b.dev,0,h.nid,b.now)
    print("out",json.dumps((b.hive.get("social") or {}).get("rum"))[:300])
@sec
def farnear(ctx):
    for steps in (1,7,400):
        b=ctx.bed(mind=False); h=b.put("rested",out=True); b.far(1200,steps)
        s=b.dev["proc"]["s"][0]; print(steps, s, b.dev["proc"].get("sc_h"), b.dev["proc"].get("tp_h"), b.dev["st"], b.line("nerve"))
    b=ctx.bed(mind=False); h=b.put("rested",out=True); e0=(h.rec or {}).get("body",{}).get("energy"); b.far(400,8)
    print("released out of the world", b.let_out(h,"record")); b.come(h); print("energy",e0,"->",h.n.body.energy, "head", h.body.parts["head"].get("pain"))
    b=ctx.bed(mind=False); h=b.put("rested",out=True); e0=(h.rec or {}).get("body",{}).get("energy"); b.far(400,8)
    b.come(h); b.run(2); print("came back: energy",e0,"->",h.n.body.energy)
@sec
def midleave(ctx):
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(100); print("ns",h.ah["ns"],"e",h.body.energy)
    b.leave(h); b.far(100,3); b.come(h); b.run(1); print("ns after 4h",h.ah["ns"],"e",h.body.energy, b.dev["proc"]["s"])
@sec
def reload(ctx):
    b=ctx.bed(mind=False); h=b.put("rested"); b.act("dial",None,["damp",0.1]); b.run(60); b.act("shunt",0); b.run(60)
    j=json.dumps(b.hive); d2=json.loads(j)["devices"][b.dev["id"]]
    print("roundtrip equal", d2==json.loads(json.dumps(b.dev)), d2["proc"], d2["st"], d2.get("p"))
    st0=dict(b.dev["st"]); b.dev.clear(); b.dev.update(d2); b.run(5); print(b.dev["st"], st0)
@sec
def junk(ctx):
    J=[None,"x",float("nan"),float("inf"),-5,[],{}, [1],{"a":1},1e300, True]
    n=bad=0
    for where in ("proc","s0","st","hold"):
        keys={"proc":["s","ord","ord_n","seen","cap_t","sh_t","rejoin","slack_t","scr_t","heard_t","silent","ev","sc_h","tp_h","dark_felt"],"s0":list(G.FRESH),"st":list(b0:=("nv","fe","fid","sh","gnd","damp")),"hold":["x"]}[where]
        for key in keys:
            for v in J:
              for out in (False,True):
                b=ctx.bed(mind=False); h=b.put("rested",out=out); 
                (b.far(5) if out else b.run(5))
                e0=len(getattr(errors,"_seen",{}) or {})
                if where=="proc": b.dev["proc"][key]=v
                elif where=="s0": b.dev["proc"]["s"][0][key]=v
                elif where=="st": b.dev["st"][key]=v
                else: b.eco["hold"].append(v)
                try:
                    (b.far(60,3) if out else b.run(60)); b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); b.k.lamp(b.H,b.hive,b.dev); b.k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm)
                    b.k.scream(b.H,b.hive,b.dev,0,h.nid,h.n,b.now); b.k.sign(b.H,b.hive,b.dev,0,h.nid,b.now)
                    if not out: b.run(20)
                    ok=json.dumps(b.dev)
                except Exception as e:
                    bad+=1; print("RAISES",where,key,repr(v),out,type(e).__name__,e)
                if b.dev["proc"].get("ord_n") is not None and not isinstance(b.dev["proc"]["ord_n"],int): print("unhealed",key,v)
                n+=1
    print(n,"junk cases",bad,"raised")
@sec
def states(ctx):
    # break the only knot of a deck; the line afterwards
    b=ctx.bed(mind=False); d=KS.deck_index(b.dev); h=b.put("rested"); h.set(ns=0.5); b.run(200); print("line staffed",b.line("nerve"))
    b.let_out(h,"broken"); 
    for i in range(8): b.run(50); print(round(b.line("nerve"),3), end=" ")
    print("broken",b.dev.get("broken"), [x for x in b.eco["hold"]])
    # next woman in after shunt
    b=ctx.bed(mind=False); a=b.put("rested"); b.run(5); b.act("shunt",0); b.act("filaments",0); print("free",b.act("free",0).ok, b.dev["st"]); c=b.put("rested"); b.run(3); print("next",b.dev["st"],b.dev["proc"]["s"])
    # grounded: does the hive put someone in
    b=ctx.bed(mind=False); b.equip(); b.act("cap"); b.wait(3); b.run(3); print("rod",b.act("rod").ok, "usable",ECO.usable(b.dev), "running", ECO.running(b.dev)); print("put into a grounded knot:",b.try_put("rested")); b.run(60); print(b.line("nerve"), b.dev["st"])
@sec
def grip(ctx):
    b=ctx.bed(mind=False); b.run(300); v=b.panel(None,"machine").vals; d=KS.deck_index(b.dev); print("line",b.line("nerve"),"panel grip",v.get("grip"),"economy _grip_f",ECO._grip_f(b.hive,d))
@sec
def hidden_ev(ctx):
    b=ctx.bed(mind=False); h=b.put("rested",out=True); b.far(5); print("shunt out",b.act("shunt",0).ok, b.dev["proc"].get("ev")); b.far(60,2); print(b.dev["st"], b.dev["proc"].get("ev")); b.come(h); b.run(3); print("events",h.events)
@sec
def creative(ctx):
    for hid in (False,True):
        b=ctx.bed(mind=False); b.equip(); b.put("rested")
        try: b.H.s.player.creative=hid; b.H.s.player.hidden=hid
        except Exception as e: print(e)
        b.act("cap"); b.wait(3); b.run(3); a0=b.hive.get("alarm"); r=b.act("rod"); b.run(30); print(hid, r.ok, "alarm",a0,"->",b.hive.get("alarm"))

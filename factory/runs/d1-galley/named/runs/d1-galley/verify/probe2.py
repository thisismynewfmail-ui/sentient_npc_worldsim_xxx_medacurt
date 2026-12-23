import os,sys,json
R=os.getcwd(); sys.path[:0]=[R,os.path.join(R,"tests")]
import kinds as K
from kinds import CM,D,ECO,GH,KS,P
from sentient.hollow import dev_galley as G
from sentient.core import errors
from sentient.items import items as I
import traceback, math
ctx=K.Ctx("galley",int(os.environ.get("FUZZ_SEED","4711")))
def say(*a): print(*a,flush=True)
def part(f):
    say("\n==",f.__name__,"-",f.__doc__)
    try: f()
    except Exception: traceback.print_exc()
def rate(b): return round(ECO.made(b.H,b.hive,b.dev,"sap",1.0),4)
def vals(b,s):
    p=b.panel(s); v=p.vals; v=v() if callable(v) else v; p.close(); return v
say("HELD_BOUND",D.HELD_BOUND,"GH",GH)
@part
def A():
    "spent oar: watched vs unwatched twin, 4 gh"
    for out in (0,1):
        b=ctx.bed(mind=False); h=b.put("rested"); b.run(2.0); h.set(energy=0.07); b.run(1.0)
        if out: b.leave(h); b.far(4*GH,20); r=rate(b); b.come(h); b.run(1.0)
        else: b.run(4*GH); r=rate(b)
        say("out" if out else "in ", "energy",round(h.body.energy,3),"ship",G.look(b.dev,h.slot)["ship"],"rate",r,"held",h.held)
@part
def B():
    "limp when she leaves, 4 gh away, body wakes only in the world"
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(2.0); h.body.unconscious=True; h.body.consciousness=0.1; b.run(1.0)
    o=b.put("rested"); b.run(1.0)
    b.leave(h); b.leave(o); b.far(4*GH,20); say("limp",G.look(b.dev,h.slot)["limp"],"strain",h.med.get("strain"),"other",o.med.get("strain"),"rate",rate(b))
@part
def C():
    "session ended, still seated"
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(3.0)
    h.ah["end_t"]=b.now-1; b.H.s.npcs.index[h.nid]["taken"]["end_t"]=h.ah["end_t"]
    s0,l0=h.med.get("strain"),b.eco["line"]["sap"]; b.run(8.0); v=vals(b,h.slot)
    say("held",h.held,"strain moved",h.med.get("strain")-s0,"sr",b.dev["st"]["sr"],"rate",rate(b),"word",v.get("word"),v["h.state"],"toll",v["toll"],"stroke_b",v["stroke_b"],"made",b.made("sap"))
@part
def Cout():
    "session ended out of the world"
    b=ctx.bed(mind=False); h=b.put("rested",out=True); h.sm["taken"]["end_t"]=b.now-1; b.far(8.0,4)
    say("held",h.held,"strain",h.med.get("strain"),"sr",b.dev["st"]["sr"],"rate",rate(b))
@part
def Fl():
    "floor's ease"
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(3.0); h.body.blood=h.body.blood_max*0.66; b.run(4.0)
    if h.held:
        v=vals(b,h.slot); say("ease",h.ah.get("ease"),"rate",rate(b),"sr",b.dev["st"]["sr"],"st",v["h.state"],"word",v["word"],"toll",v["toll"],"stroke_b",v["stroke_b"],"slots",v["slots"][0])
@part
def Junk():
    "junk messages through the panel"
    b=ctx.bed(mind=False); hs=b.fill("rested",n=3); b.run(2.0); p=b.panel(0); a=json.dumps(b.dev["st"],sort_keys=True)+json.dumps(b.dev["proc"].get("s"),sort_keys=True)+json.dumps(b.dev.get("p"))
    nan=float("nan")
    for verb in ("dial","ship","crown","free","openv","rise","restart","retune","rekey","roll","override","speak","tap","service","x",None,5,[1]):
        for slot in (None,0,7,99,-1,"0",nan,1.5,[0]):
            for arg in (None,nan,"stroke",["stroke",nan],["stroke",9],["stroke",-5],["stroke",True],["x",.5],[],{},[["stroke"],.4],"zzz"):
                if verb=="ship" and slot in(0,None,7) : continue
                if verb=="dial" and arg==["stroke",-5]: continue
                if verb in("speak","tap","override"): 
                    if arg is not None and not isinstance(arg,str): pass
                    if verb=="override": continue
                try: p.raw(verb,slot,arg)
                except Exception as e: say("EXC",verb,slot,arg,type(e).__name__,e); 
    z=json.dumps(b.dev["st"],sort_keys=True)+json.dumps(b.dev["proc"].get("s"),sort_keys=True)+json.dumps(b.dev.get("p"))
    say("unchanged",a==z, "" if a==z else (a,z), "held",sum(h.held for h in hs))
@part
def Junksave():
    "junk in saved state"
    for st,pr in (({"rel":"x","cpl":None},{"s":[None,3],"crack_t":"a"}),({"rel":float("nan"),"cpl":"0","sr":[]},{"s":{},"halt_t":"q"}),({"rel":0.25},{"s":[{"ship":"zz","ev":5}],"crack_t":None})):
        b=ctx.bed(mind=False); h=b.put("rested"); b.run(1.0); b.dev["st"].update(st); b.dev["proc"].update(pr)
        n0=len(b.sent)
        try: b.run(3.0); v=vals(b,0); say("ok",b.dev["st"],b.dev["proc"],h.held)
        except Exception as e: say("EXC",st,pr,type(e).__name__,e, traceback.format_exc()[-300:])
@part
def Ach():
    "after release: aches left on her"
    b=ctx.bed(mind=False); h=b.put("rested",strain=.5); b.run(20.0); f=lambda:{k:(round(p.get("pain",0),3) if isinstance(p,dict) else p) for k,p in h.body.parts.items() if isinstance(p,dict) and p.get("pain",0)>0.01}
    say("before",f()); say(b.release(h)); say("after",f())
@part
def Two():
    "energy: a long watched hour vs left and back"
    r=[]
    for out in (0,1):
        b=ctx.bed(mind=False); h=b.put("rested"); b.run(1.0); h.ah["resist"]=.15
        e=h.body.energy
        if out: b.leave(h); b.far(4*GH,4); b.come(h); b.run(1.0)
        else:
            for _ in range(40): h.ah["resist"]=.15; b.run(GH/10)
        r.append((round(e-h.body.energy,4),round(h.med["strain"],4)))
    say(r)
@part
def Texts():
    "with 1 rower: ship all"
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(1.0); d=b.act("shipall"); say(d.text)
@part
def Slack2():
    "sap already low when valve opened; two galleys; unwatched crew"
    b=ctx.bed(mind=False); b.fill("rested",n=2,out=True); b.eco["line"]["sap"]=.8; b.act("crack"); b.far(7,2); say(b.act("openv").text); b.run(20.0,every=2)
    say(b.dev["st"], "slack",b.dev["proc"].get("slack"), "rumours",(b.hive.get("social")or{}).get("rum"))

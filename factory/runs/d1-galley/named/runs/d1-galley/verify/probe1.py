import os,sys,json,copy
R=os.getcwd(); sys.path[:0]=[R,os.path.join(R,"tests")]
import kinds as K
from kinds import CM,D,ECO,GH,KS,P
from sentient.hollow import dev_galley as G
from sentient.core import errors
from sentient.items import items as I
import traceback
ctx=K.Ctx("galley",4711)
def say(*a): print(*a,flush=True)
def part(f):
    say("\n==",f.__name__,"-",f.__doc__)
    try: f()
    except Exception: traceback.print_exc()
def rate(b): return round(ECO.made(b.H,b.hive,b.dev,"sap",1.0),4)
@part
def A():
    "a spent oar, she leaves the world for 12 gh in 60s steps"
    b=ctx.bed(); h=b.put("rested"); b.run(2.0); h.set(energy=0.07); b.run(3.0)
    say("ship",G.look(b.dev,h.slot)["ship"],"energy",round(h.body.energy,3),"rate",rate(b))
    b.leave(h); s0=h.med.get("strain",0)
    for i in range(12):
        b.far(GH,20)
    say("after 12 gh away: ship",G.look(b.dev,h.slot)["ship"],"rate",rate(b),"strain",s0,h.med.get("strain"),"end_t",(h.sm.get("taken") or {}).get("end_t"),"now",b.now, "energy in rec",h.rec["body"].get("energy"))
    b.come(h); b.run(2.0); say("back: energy",h.body.energy,"ship",G.look(b.dev,h.slot)["ship"])
@part
def B():
    "unconscious when she leaves: limp frozen; singing frozen"
    b=ctx.bed(); h=b.put("rested"); o=b.put("rested"); b.run(2.0); h.body.consciousness=0.0
    try: h.body.unconscious=True
    except Exception as e: say("uncon attr",e)
    b.run(1.0); say("limp",G.look(b.dev,h.slot)["limp"],"unc",h.body.unconscious)
    G.place(b.dev,o.slot)["sing"]=True
    b.leave(h); b.leave(o); b.far(10*GH,100)
    say("after 10 gh: limp",G.look(b.dev,h.slot)["limp"],"strain h",h.med.get("strain"),"strain o",o.med.get("strain"),"sing",G.look(b.dev,o.slot)["sing"],"rate",rate(b))
@part
def C():
    "session past its end / eased: still rowing for ledger, tile, panel?"
    b=ctx.bed(); h=b.put("rested"); b.run(3.0); say("end_t",h.ah.get("end_t"),"t",h.ah.get("t"),"gh",(( h.ah.get("end_t") or 0)-b.now)/GH, "sr",b.dev["st"]["sr"],"rate",rate(b))
    h.ah["end_t"]=b.now-1; b.H.s.npcs.index[h.nid]["taken"]["end_t"]=h.ah["end_t"]
    b.run(5.0); say("ended: held",h.held,"ease",h.ah.get("ease"),"eased",h.ah.get("eased"),"sr",b.dev["st"]["sr"],"rate",rate(b), "strain",h.med.get("strain"))
    s0=h.med.get("strain"); b.run(20.0); say("strain moves",h.med.get("strain")-s0)
    if h.held:
        p=b.panel(h.slot); v=p.vals; v=v() if callable(v) else v
        say({k:v[k] for k in v if k in("toll","pull","word","stroke_b","oar_r","eased","slots","stroke_r","rate")})
@part
def D1():
    "vital floor eased (hurt blood): sap, sr, panel"
    b=ctx.bed(); h=b.put("rested"); b.run(3.0); h.body.blood=h.body.blood_max*0.72; b.run(3.0)
    say("ease",h.held and h.ah.get("ease"),"rate",rate(b),"sr",b.dev["st"]["sr"],"pull",h.held and G.pull(b.dev,h.slot,h.ah))
    if h.held:
        p=b.panel(h.slot); v=p.vals; v=v() if callable(v) else v
        say(json.dumps(v,default=str)[:1800])
@part
def Emodes():
    "modes with her oar shipped by hand, 6 women, 300 s"
    b=ctx.bed(); hs=b.fill("rested",n=6); b.run(20.0)
    hs[0].set(strain=.45); 
    b.act("shipall")
    from collections import Counter
    c=Counter(); said=[]
    for i in range(300):
        b.run(1.0)
        for h in hs: c[h.m]+=1
    say(c); 
    for h in hs[:4]:
        say(h.said if not callable(h.said) else h.said())
@part
def Emodes2():
    "modes rowing on, strain .5: slump while the oar is out"
    b=ctx.bed(); hs=b.fill("rested",n=4); 
    from collections import Counter
    for h in hs: h.set(strain=.5,energy=.3)
    c=Counter()
    for i in range(200):
        b.run(1.0)
        for h in hs: c[(h.m,G.look(b.dev,h.slot)["ship"])]+=1
    say(c)
@part
def S():
    "shipped by hand -> a Wright's service closes? p_low"
    b=ctx.bed(); h=b.put("rested"); b.run(2.0); say("open before",b.open_chores()); b.act("ship",h.slot); b.run(1.0)
    say("open",b.open_chores(),"p_low",b.dev.get("p_low"))
    say("service",b.do("service")); b.run(1.0); say("open after",b.open_chores(),"p_low",b.dev.get("p_low"),"ship",G.look(b.dev,h.slot)["ship"])
    b.act("ship",h.slot); b.act("crown",h.slot); b.run(1.0); say("bare:",G.look(b.dev,h.slot),b.open_chores()); say("svc",b.do("service"),b.open_chores(),"p_low",b.dev.get("p_low"))
    s0=h.med.get("strain"); e=h.body.energy; b.run(3*GH,step=1.0); say("bare 3 gh: held",h.held,"end",h.held and h.ah.get("end_t"),"strain",s0,h.med.get("strain"),"energy",e,h.body.energy,"exits",[KS.test(x[0],b.rule_ctx(h.slot)) for x in KS.field("galley","exit",2)] if h.held else None, G.look(b.dev,0))
@part
def F():
    "ship with grease: toll"
    b=ctx.bed(); h=b.put("rested",strain=.2); b.run(2.0); k=b.k
    def r(): return dict(k.vals(b.H,b.hive,b.dev,h.slot,h.n,h.sm)._all())["rate"], G.load(b.hive,b.dev,h.slot,h.ah)
    say(r()); b.act("grease",h.slot); say("greased",r())
@part
def J():
    "json round trip with valve open, then hold ends"
    b=ctx.bed(); b.fill("rested",n=3); b.eco["line"]["sap"]=.8; b.act("crack"); b.run(7.0); say(bool(b.act("openv"))); b.run(3)
    d=json.loads(json.dumps(b.hive)); say("same",d["devices"][b.dev["id"]]==json.loads(json.dumps(b.dev)), b.dev["proc"], b.dev["st"])
say("errors",len(getattr(errors,"RECENT",[]) or []))

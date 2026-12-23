import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"probe1.py")).read().split('@sec("1 ')[0]
exec(src)
@sec("guide quality, one woman aboard, empty drum")
def _():
    b=ctx().bed(mind=False); print("empty offers",sorted(k[0] for k in b.panel(None,"machine").offers)); g=b.act("guide"); print("empty",g.ok,g.code,g.text)
    h=b.put("rested"); b.run(1); p=b.panel(None,"machine"); g=p.raw("guide",None,0.0); print("bad set",g.ok,g.code,g.text,b.dev["proc"].get("fit")); b.wait(5); g=p.act("guide"); print(g.ok,g.text,b.dev["proc"].get("fit"))
@sec("dial")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); h.pin(resist=0.); b.run(3); f=b.panel(None,"machine").find("dial"); print(f[1].__dict__ if hasattr(f[1],"__dict__") else [ (a,getattr(f[1],a)) for a in f[1].__slots__])
@sec("words when the drum is off while the panel calls it")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); b.run(3); b.dev["st"]["on"]=False; b.run(3)
    print(b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["word"]); 
    p=b.panel(0,"held"); print([ (x.get("id"),x.get("why")) for x in json.loads(json.dumps(p.msg.get("offers") or p.msg.get("acts") or [],default=str)) if isinstance(x,dict)][:20]); print(p.act("stopstall",0).__dict__ if hasattr(p.act("stopstall",0),"__dict__") else "")
    r=p.raw("stopstall",0); print(r.ok,r.code,r.text); r=p.raw("jam",None); print(r.ok,r.code,r.text)
@sec("scores: whisper with nobody; slump at .3; modes")
def _():
    for sd in range(3):
        b=K.Ctx("stepmill",sd).bed(mind=True); b.fill("rested"); 
        from collections import Counter; m=Counter()
        for i in range(60): b.run(10); m.update(h.mode for h in b.women.values() if h.held and h.n)
        print(dict(m))
    b=ctx().bed(mind=True); h=b.put("rested"); m=Counter()
    for i in range(40): b.run(10); m.update([h.mode])
    print("alone",dict(m), [str(x)[:90] for x in (h.said or [])][-12:])
@sec("resist reads: torque")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); h.pin(resist=1.); b.run(30); 
    for bank in (1.,.3): b.bank(bank); b.run(100); print("bank",bank,"torque",b.line("torque"),"w",b.dev["st"]["w"],"strain",h.med["strain"])
@sec("drain while eased beyond end; long unseen stay 3 days")
def _():
    b=ctx().bed(mind=False,others=K.CARE); h=b.put("rested",out=True); 
    for i in range(6): b.run(600,hive="work"); print(round(h.med.get("strain",0),3) if h.held else "out", b.k.look(b.dev,0)["still"],b.k.look(b.dev,0)["e"])

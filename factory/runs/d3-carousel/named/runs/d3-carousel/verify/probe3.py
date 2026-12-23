import sys
exec(open(__file__.replace("probe3","probe2")).read().split('@sec("P1c')[0].replace('"probe2"','"probe3"'))
G=dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)
@sec("P1d regrade: moves with real destinations, then the ledger after the move")
def _():
    b=ctx().bed(others=("loom","dynamo","berth","cradle","vine"))
    h=b.woman("rested"); b.hive["ledger"][h.nid]={"t":200.0,"g":dict(G)}
    b.put(h); b.run(10.0); ex,mv=exits(b,True); print("exits",ex and ex[0][:4]); print("moves",mv)
    if mv:
        with b._registry(): b.D.transfer(h.n,mv[0].dev if hasattr(mv[0],"dev") else mv[0][1],None,"a1")
    print("in",h.dev and h.dev["kind"],"ledger t",b.hive["ledger"][h.nid]["t"],"min_h",CAR.ROW["session"])
    b=ctx().bed(others=("loom","dynamo","berth","cradle","vine")); h=b.put("rested"); b.run(10.0); print("newcomer:",exits(b,True))
@sec("P1e far regrade the same")
def _():
    b=ctx().bed(others=("loom","dynamo","berth","cradle","vine")); b.away()
    h=b.woman("rested"); b.hive["ledger"][h.nid]={"t":200.0,"g":dict(G)}
    b.put(h,out=True); b.run(10.0,every=5.0); print(exits(b,True))
@sec("P3b archive: far then near, honest both times")
def _():
    n=tot=0
    for s in range(30):
        c=ctx(s); b=c.bed(doctrine="archive"); h=b.woman("rested")
        b.put(h,out=True); b.run(GH*1.2,every=5.0)
        if h.held: b.let_out(h,"record")
        e=b.hive["ledger"][h.nid]; e["t"]=b.now-2.2*DAY if b.now>2.2*DAY else 1.0
        b.come(h); b.put(h); h.pin(falter=0.0); b.run(GH*1.1); tot+=1; n+=bool(b.hive["ledger"][h.nid]["sus"])
    print("honest women marked as holding back:",n,"of",tot,"doctrine",b.hive.get("doctrine"))
@sec("P6 hidden player: each verb")
def _():
    def hide(b):
        p=b.H.s.player
        for k,v in (("mode","creative"),("creative",True),("gamemode","creative")):
            try: setattr(p,k,v)
            except Exception: pass
        o=getattr(b.H.s,"options",None); 
        return AL.hidden(b.H,p.id)
    for hid in (False,True):
        for v in ("jam","cloud","band","lock","halt","mute","override"):
            b=ctx().bed(); b.equip(); h=None
            if v not in("jam",): h=b.put("rested"); b.hive["ledger"][h.nid]={"t":b.now-GH,"g":dict(G)}; b.run(2.0)
            if hid: 
                if not hide(b): print("cannot hide"); return
            a0=b.hive.get("alarm"); r=b.act(v,slot=h.slot if h and v in("cloud","override") else None)
            rec={k:(len(x) if hasattr(x,"__len__") else x) for k,x in b.dev.items() if k in("sab",)}
            b.run(5.0)
            try: b.do("service"); b.do("restart") if v!="jam" else b.do("unjam")
            except Exception as ex: print("  do",repr(ex)[:80])
            print("hidden" if hid else "seen",v,bool(r),getattr(r,"text","")[:60],"alarm",a0,"->",b.hive.get("alarm"),"sab",b.dev.get("sab"),rec)
@sec("P13 eased by the floor while the wheel turns: her place")
def _():
    b=ctx().bed(); h=b.put("rested",slot=0); b.run(1.0); at=list(h.ah["at"])
    real=b.k.tick
    b.D  # force ease through the framework: a mild soft-mark
    h.n.body.blood=h.n.body.blood_max*0.70
    b.run(20.0)
    want=b.k.body_at(b.dev,0,h.n)[0] if h.held else None
    print("held",h.held,"ease",h.ah and h.ah.get("ease"),"k",b.dev["st"]["k"],"at",h.ah and h.ah["at"],"plate",want,"st",h.ah and h.ah.get("st"))
@sec("P14 trip one woman's cuffs: the others")
def _():
    b=ctx().bed(); hs=b.fill("rested",n=3); b.equip(); b.run(10.0); e0=[h.ah["end_t"] for h in hs]
    print("offers",[k for k in b.offers(0) if k[0] in("override","free","cuffs")]); r=b.act("override",slot=0); print(r)
    print([h.held for h in hs],"on",b.dev["st"],b.dev["proc"].get("stopped"),"chores",b.open_chores(),"ends",e0,[h.ah and h.ah["end_t"] for h in hs])
    b.do("restart"); print("after restart",b.dev["st"],[b.k.look(b.dev,i)["cuff"] for i in range(3)],b.open_chores())
@sec("P15 chores close: each what it does")
def _():
    for j in ("turn","unjam","restart","service","collect"):
        b=ctx().bed(); h=None
        if j!="unjam": h=b.put("rested")
        print(j,"unmet",b.meet(b.chores()[j]["when"]),"done",b.do(j),"still open",j in b.open_chores())
@sec("P16 junk chore: jam then lock; restart open while jammed?")
def _():
    b=ctx().bed(); b.act("lock"); b.run(5.0); b.act("jam"); print(b.dev["st"],b.open_chores()); print("restart",b.do("restart"),"unjam",b.do("unjam"),"then",b.open_chores(), b.do("restart"), b.open_chores())
@sec("P17 spo2 comes back; strain; band after release")
def _():
    b=ctx().bed(); h=b.put("rested",slot=0); lo=100
    for i in range(60):
        b.run(1.0)
        if not h.held: break
        lo=min(lo,h.n.body.spo2)
    if h.held: b.release(h)
    b.run(10.0); print("lowest",lo,"after",h.n.body.spo2,"band",h.med.get("band"),"strain",h.med.get("strain"),"parts",{k:v for k,v in (getattr(h.n.body,'parts',{}) or {}).items() if 'hand' in k})
@sec("P18 full wheel far, one long step v many; one woman ends early")
def _():
    a,b=ctx().beds(2)
    for x in (a,b): x.away(); x.fill("rested",n=6,out=True)
    a.far(1200.0,1); b.far(1200.0,240)
    for i in range(6):
        ea=a.hive["ledger"].get("w%d"%i); eb=b.hive["ledger"].get("w%d"%i); 
        if ea!=eb: print(i,ea,eb)
    print("tray",a.dev["tray"],b.dev["tray"],"dust",a.made("towndust"),b.made("towndust"),"census",len(a.hive["census"]),len(b.hive["census"]),"study",ECO.study(a.hive,"reflex"),ECO.study(b.hive,"reflex"),ECO.study(a.hive,"anatomy"),ECO.study(b.hive,"anatomy"))
@sec("P19 save round trip mid-swing")
def _():
    import json
    b=ctx().bed(); h=b.put("rested"); b.run(20.0); d=json.loads(json.dumps(b.dev)); b.dev.clear(); b.dev.update(d); b.run(40.0); print(show(b,h))
@sec("P20 60x")
def _():
    b=ctx().bed(); hs=b.fill("rested"); b.run(3*GH,scale=60.0); print([show(b,h) for h in hs][:2],[h.events for h in hs][:2])

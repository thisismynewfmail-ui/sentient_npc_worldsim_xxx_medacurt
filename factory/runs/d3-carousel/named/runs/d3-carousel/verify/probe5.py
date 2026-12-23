import sys
exec(open(__file__.replace("probe5","probe2")).read().split('@sec("P1c')[0].replace('"probe2"','"probe5"'))
G=dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)
@sec("P13 eased while the wheel turns")
def _():
    b=ctx().bed(); h=b.put("rested",slot=0); b.run(1.0)
    for i in range(24):
        h.n.body.temp=39.6; b.run(1.0)
        if i%4==3: print("ease",h.ah.get("ease"),"k",b.dev["st"]["k"],"her",h.ah["at"][0::2],"plate",[round(x,2) for x in b.k.body_at(b.dev,0,h.n)[0][0::2]],"st",h.ah.get("st"),"way",round(b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["prog"],2),"stn",b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["stn"])
@sec("P13b eased the whole way: what is written")
def _():
    b=ctx().bed(); h=b.put("rested",slot=0)
    for i in range(56):
        if not h.held: break
        h.n.body.temp=39.6; b.run(1.0)
    print(show(b,h), b.hive["ledger"].get(h.nid,{}).get("g"))

@sec("P22 stale women, real Cantor beats, staggered starts: how many leave unread")
def _():
  for near in (False,True):
    bad=[];tot=0
    for off in range(0,240,20):
        b=ctx().bed(others=("loom","dynamo","berth","cradle","vine")); b.away() if not near else None
        b.H.s.clock.t=6000.0; b.unit("keeper"); b.run(5.0+off,every=5.0,hive="full")
        h=b.woman("rested"); b.hive["ledger"][h.nid]={"t":1.0,"g":dict(G)}
        b.put(h,out=not near); t0=b.now
        while h.dev is not None and h.dev["kind"]=="carousel" and b.now<t0+300: b.run(5.0,every=5.0,hive="full")
        tot+=1; t=b.hive["ledger"][h.nid]["t"]
        o=[x for x in (b.hive.get("orders") or [])+(b.hive.get("moves") or []) if x.get("id")==h.nid]
        bad.append((off,round(b.now-t0),"UNREAD" if t==1.0 else "c %s"%b.hive["ledger"][h.nid]["g"]["c"],h.dev and h.dev["kind"],[(x.get("why"),x.get("to")) for x in o][:1]))
    print("near" if near else "far",sum(1 for x in bad if x[2]=="UNREAD"),"of",tot); [print("  ",x) for x in bad]
@sec("P23 first order time while in session")
def _():
    b=ctx().bed(others=("loom","dynamo","berth","cradle","vine")); b.unit("keeper"); b.H.s.clock.t=6000.0
    h=b.woman("rested"); b.hive["ledger"][h.nid]={"t":1.0,"g":dict(G)}; b.put(h); t0=b.now
    for i in range(60):
        b.run(1.0,hive="full"); o=[x for x in (b.hive.get("orders") or []) if x.get("id")==h.nid]
        if o: print("order after",round(b.now-t0,1),"s of a 50 s grading:",o[0]); break
@sec("P24 panel far-graded")
def _():
    b=ctx().bed(); h=b.put("rested",out=True); b.run(30.0,every=5.0); b.come(h); b.run(28.0); print(b.hive["ledger"][h.nid]["g"], CAR.truths(h.n,None,h.nid))

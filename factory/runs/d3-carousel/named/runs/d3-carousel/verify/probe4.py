import sys
exec(open(__file__.replace("probe4","probe2")).read().split('@sec("P1c')[0].replace('"probe2"','"probe4"'))
G=dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)
@sec("P13 eased while the wheel turns")
def _():
    b=ctx().bed(); h=b.put("rested",slot=0); b.run(1.0)
    for i in range(24):
        h.n.body.dehyd=0.3; b.run(1.0)
        if i%4==3: print("ease",h.ah.get("ease"),"k",b.dev["st"]["k"],"her",h.ah["at"][0::2],"plate",[round(x,2) for x in b.k.body_at(b.dev,0,h.n)[0][0::2]],"st",h.ah.get("st"),"way",round(b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["prog"],2),"stn",b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["stn"])
@sec("P13b eased the whole way: what is written")
def _():
    b=ctx().bed(); h=b.put("rested",slot=0)
    for i in range(56):
        if not h.held: break
        h.n.body.dehyd=0.3; b.run(1.0)
    print(show(b,h), b.hive["ledger"].get(h.nid,{}).get("g"))
@sec("P3b archive honest twice, many ids")
def _():
    o=CAR._hash01; n=0
    for s in range(60):
        CAR._hash01=lambda *p,s=s:o("salt%d"%s,*p)
        b=ctx(s).bed(doctrine="archive"); h=b.woman("rested"); b.put(h,out=True); b.run(GH*1.2,every=5.0)
        if h.held: b.let_out(h,"record")
        e=b.hive["ledger"][h.nid]; g0=dict(e["g"]); e["t"]=b.now-2.2*DAY
        b.come(h); b.put(h); h.pin(falter=0.0); b.run(GH*1.1); e=b.hive["ledger"][h.nid]
        if e["sus"]:
            n+=1
            if n==1: print("e.g.",g0,"->",e["g"],b.hive.get("notes"))
    CAR._hash01=o; print("honest women marked as holding back:",n,"of 60")
@sec("P21 real Cantor decides: a stale woman far, 2 game days of beats")
def _():
    b=ctx().bed(others=("loom","dynamo","berth","cradle","vine")); b.away()
    h=b.woman("rested"); b.hive["ledger"][h.nid]={"t":1.0,"g":dict(G)}; b.H.s.clock.t=6000.0
    b.put(h,out=True); tr=[]
    for i in range(240):
        b.run(10.0,every=10.0,hive="full"); d=h.dev and h.dev["kind"]
        if not tr or tr[-1][1]!=d: tr.append((round(b.now-6000),d,b.hive["ledger"][h.nid]["t"]))
    print(tr)

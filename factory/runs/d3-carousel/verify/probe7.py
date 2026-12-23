import sys
exec(open(__file__.replace("probe7","probe2")).read().split('@sec("P1c')[0].replace('"probe2"','"probe7"'))
G=dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)

@sec("P13 eased while the wheel turns: her place, her panel")
def _():
    b=ctx().bed(); h=b.put("rested",slot=0); b.run(1.0)
    h.pin(spo2=84.0)
    for i in range(70):
        b.run(1.0)
        if not h.held: print("out at",i); break
        if i%8==3:
            v=b.k.vals(b.H,b.hive,b.dev,0,h.n,None); print("ease",h.ah.get("ease"),"k",b.dev["st"]["k"],"her",h.ah["at"][0::2],"her plate",[round(x,2) for x in b.k.body_at(b.dev,0,h.n)[0][0::2]],"ah.st",h.ah.get("st"),"way",round(v["prog"],2),v["stn"],"snap",b.k.snap(b.H,b.dev,0,h.n,h.ah),"exposure",b.k.exposure(b.H,b.hive,b.dev,0,h.n,None))
    print(show(b,h), b.hive["ledger"].get(h.nid,{}).get("g"))

import sys
exec(open(__file__.replace("probe6","probe2")).read().split('@sec("P1c')[0].replace('"probe2"','"probe6"'))
G=dict(build=.5,stamina=.5,voice=.5,nerve=.5,mind=.5,c=1.0)

import inspect
from sentient.hollow import background as BG, beat2 as B2
print({k:getattr(BG,k,None) for k in("CANTOR_AT","EVERY")}, C.V2_STEP)
def one(near,off,known=True,world=1):
    b=ctx().bed(others=("loom","dynamo","berth","cradle","vine"))
    if not near: b.away()
    b.H.s.clock.t=6000.0; b.run(5.0+off,every=5.0,hive="full")
    old=C.snapshot
    def snap(*a,**k):
        s=old(*a,**k)
        if near: s["movers"]={"world":world,"calls":0,"bg":5}
        return s
    C.snapshot=snap
    try:
        h=b.woman("rested")
        if known: b.hive["ledger"][h.nid]={"t":1.0,"g":dict(G)}
        b.put(h,out=not near); t0=b.now; first=None
        while h.dev is not None and h.dev["kind"]=="carousel" and b.now<t0+300:
            b.run(5.0,every=5.0,hive="full")
            o=[x for x in list(b.hive.get("orders") or [])+list(b.hive.get("moves") or []) if x.get("id")==h.nid]
            if o and first is None: first=(round(b.now-t0),{k:o[0].get(k) for k in("why","to","eta","t","prio")})
        t=(b.hive["ledger"].get(h.nid) or {}).get("t")
        return off,"order at",first,"left at",round(b.now-t0),"UNREAD" if t in(None,1.0) else "read",h.dev and h.dev["kind"]
    finally: C.snapshot=old
for near in (True,False):
    for known in (True,False):
        print("NEAR" if near else "FAR","regrade" if known else "newcomer")
        for off in (0,10,20,30,40,60,80,100): print("  ",one(near,off,known))

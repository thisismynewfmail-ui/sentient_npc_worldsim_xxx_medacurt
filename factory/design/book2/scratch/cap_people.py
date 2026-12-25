import sys,time
sys.path.insert(0,sys.argv[1])
from sentient.hollow import manager as M, devices as D
from sentient.hollow import pen_room, CREW
for sz in ("small","medium","large"):
    t=time.time()
    p=M.HollowManager._build_plan(2,1234,"harvest",sz)
    devs=p["devices"] if isinstance(p,dict) else p.devices
    it=devs.values() if isinstance(devs,dict) else devs
    it=list(it)
    pens=(p.get("pens") if isinstance(p,dict) else p.pens) or []
    print(sz,"devices",len(it),"slots",sum(int(d.get("slots",1)) for d in it),"capacity",(p.get("capacity") if isinstance(p,dict) else None),"pens",len(pens),sum(pen_room(x) for x in pens),"spawn",len(p.get("spawns") or p.get("spawn") or []),"crew",sum(CREW[sz].values()),round(time.time()-t,1),"s")
print("keys",sorted(p)[:60])
print("CROWNED",D.CROWNED, "stasis",[k for k,v in D.KINDS.items() if getattr(v,'stasis',False)], "recovery",[k for k,v in D.KINDS.items() if getattr(v,'recovery',False)])

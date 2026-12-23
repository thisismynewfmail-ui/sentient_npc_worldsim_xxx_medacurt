import sys,os,json; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T, test_hollow_logistics as TL
from sentient.hollow import ways as W, ways_path as P, logistics as L, economy as E, hive_gen2 as G
from sentient.core import errors
bad=[]; errors.report=lambda *a,**k: bad.append((a,sys.exc_info()[1]))
for size in ("small","medium"):
    plan=G.build_hive2(7,"harvest",size); H,h=T.rig(player=T.LOOMS); H.plans={h["id"]:plan}; W.forget(); E.put(h,"haem",3)
    H.s.app.broadcast=lambda m:None
    for i in range(600):
        H.s.clock.t+=2.0; H.s.tick_n+=10; H.logi.beat(h); W.tick(H)
        if i%50==0: L.put(h,"silk",3,T.dev_of(h,"loom:1"))
    net=W._net(h); d=max(abs(w.len-r["len"]) for w,r in zip(net.ways.values(),plan["ways"])); sl=all(w.slots==r["slots"] for w,r in zip(net.ways.values(),plan["ways"]))
    n=diff=0
    for w in net.ways.values():
        for k in range(w.slots):
            x=P.slot(w.i,k,[tuple(m) for m in w.mix],{r:W._q(h,r) for r,_ in w.mix},W.VESSELS); y=W.load_of(h,w.id,k); n+=1
            diff+=x["n"]!=y["n"] and y["ride"] is None or (not x["gap"] and not x["empties"] and x["res"]!=y["res"] and y["ride"] is None)
    print(size,len(net.ways),"ways, len off",d,"slots same",sl,"loads differ",diff,"of",n,"silk home",E.stock_of(h,"silk"),"rode",h["eco"]["stats"].get("ways"),"faults",bad[:2])

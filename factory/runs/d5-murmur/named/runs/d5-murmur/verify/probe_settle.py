import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
c=K.Ctx("murmur",5)
for out in (False,True):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=out)
    b.dev  # every vein cut: restless from the first second, so the settling hour is all that differs
    for d in (1,2,3): b.effect("cut",arg=d)
    tk=(b.H.s.npcs.index[h.nid].get("taken") or {})
    print("out of the world" if out else "in the world","now",b.now,"taken.t",tk.get("t"),"record hold t",(h.ah or {}).get("t"))
    t0=b.now; first=None
    for i in range(140):
        b.run(1.0,every=1.0)
        if first is None and ((b.hive.get("notes") or {}).get(h.nid) or {}).get("restless_h"): first=b.now-t0
    print("   restless noted after %s clock s in the seat; restless %.2f; ask %s"%(first,b.dev["proc"].get("restless",0),b.hive["eco"]["cantor"].get("ask")))

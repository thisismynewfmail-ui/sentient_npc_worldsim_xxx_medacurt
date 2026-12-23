from h import *
import sys
from sentient.hollow import dev_orrery as O
def reset(b,h):   # as good as after days of rest
    m=h.med if h.n is None else h.n.d["med"]; m["hb"]=0.0; m["bl"]=0.0
def show(tag,b,h): 
    r=rec(b); print("  ",tag,"ml %.1f"%r["ml"],"stop",r["stop"],"flow",r["flow"],"bowl %.0f"%r["bowl"],"taken.drawn",(h.sm.get("taken") or {}).get("drawn"),"held",h.held,"haem",round(b.tray("haem")+b.made("haem"),3))
for label in ("as committed","recall off"):
    if label!="as committed": O.Orrery.recall=staticmethod(lambda s,d:None)
    print("==",label)
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested",out=True)
    b.far(300,6); show("1st session, 300 s out of the world, then let go by the hive (release_record)",b,h)
    b.D.release_record(h.nid,"freed","hive") if h.held else None
    print("   loose: taken",h.sm.get("taken"))
    b.far(3600*3,3)
    reset(b,h); 
    rr=h.sm.get("med"); rr["draw_t"]=b.now-5000
    print("   put_record again ->",b.D.put_record(h.nid,b.dev["id"],0,by=b.BY))
    g0=b.tray("haem")+b.made("haem"); b.tray("haem",0.0)
    b.far(10,1); show("2nd session after 10 s",b,h)
    b.far(100,2); show("2nd session after 110 s",b,h)

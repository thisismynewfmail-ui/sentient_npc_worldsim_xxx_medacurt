from h import *
from sentient.hollow import dev_orrery as O
for label in ("as committed","recall off"):
    if label!="as committed": O.Orrery.recall=staticmethod(lambda s,d:None)
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested",out=True); b.far(300,6)
    if h.held: b.D.release_record(h.nid,"freed","hive")
    b.far(3600,3); h.med["hb"]=0.0; h.med["bl"]=0.0; b.come(h); h.n.d["med"]["hb"]=0.0
    print(label,"put in the world:",b.D.put(h.n,b.dev["id"],0,b.BY)); b.run(20); r=rec(b); print("  in the world 20 s: ml %.1f stop %s"%(r["ml"],r["stop"]),"taken.drawn",h.sm["taken"].get("drawn"))
    b.leave(h); b.far(5,1); r=rec(b); print("  player walks off, 5 s: ml %.1f stop %s flow %s held %s"%(r["ml"],r["stop"],r["flow"],h.held)); b.far(60,2); print("  65 s: held",h.held,"haem made",round(b.tray("haem")+b.made("haem"),3))

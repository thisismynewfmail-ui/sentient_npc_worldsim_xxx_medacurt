import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K, math
from sentient.hollow import economy as ECO, panel as P
def mk(tray,bank,who=True):
    b=K.Ctx("inmost",9).bed(mind=False)
    if who: b.put("rested")
    b.run(3)
    ECO._set_lumen(b.hive,bank); b.dev["tray"]=tray; b.k.work(b.H,b.hive,b.dev,0.0,b.now); return b
def show(tag,b):
    c0=b.tile()["st"]["cell"]; l0=ECO.lumen_total(b.hive); t0=dict(b.dev["tray"]) if isinstance(b.dev["tray"],dict) else b.dev["tray"]
    try: d=b.act("tap")
    except Exception as e: d="EXC "+repr(e)
    print(tag,"cell",c0,"->",b.tile()["st"]["cell"],"tray",t0,"->",b.dev.get("tray"),"bank %.2f->%.2f"%(l0,ECO.lumen_total(b.hive)),d, getattr(d,"items",None), getattr(d,"text",None))
    return b
print("reserve",ECO.care_reserve(mk({},50).hive))
b=show("one",mk({"lumen":1.0},50)); b.run(5); print(" later",b.tile()["st"]["cell"],b.dev["tray"])
show("just under",mk({"lumen":0.9999},50)); show("many",mk({"lumen":3.2},50)); show("other res",mk({"lumen":1.0,"gel":2.0},50))
show("empty heart",mk({"lumen":1.0},50,False)); show("junk",mk("x",50)); show("junk2",mk({"lumen":"a"},50)); show("nan",mk({"lumen":float("nan")},50))
show("eps",mk({"lumen":1-1e-10},50))
show("zero bank",mk({"lumen":1.0},0))
b=mk({"lumen":1.0},50); b.dev["broken"]=True; show("broken",b)
b=mk({"lumen":1.0},50); b.act("tap"); b.dev["proc"]["tap_t"]-=90000; b.dev["tray"]={"lumen":1.0}; b.k.work(b.H,b.hive,b.dev,0.0,b.now); show("next day",b)
print(b.panel(tab="machine").labels)

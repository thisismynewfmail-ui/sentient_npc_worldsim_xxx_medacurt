import sys,os,copy,json; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K
from sentient.hollow import economy as ECO, logistics as LG
def mk(tray,bank=50):
    b=K.Ctx("inmost",9).bed(mind=False); b.put("rested"); b.run(3); ECO._set_lumen(b.hive,bank); b.dev["tray"]=tray; b.k.work(b.H,b.hive,b.dev,0.0,b.now); return b
def inv(b):
    p=b.H.s.player; return sum(int(x.get("n",1)) for x in getattr(p.inv,"slots",None) or getattr(p.inv,"items",[]) if x and "lumen" in str(x.get("k","")))
b=mk({"lumen":1.0}); i0=inv(b); a0=b.hive.get("alarm"); d=b.act("tap"); print("items in pack",i0,"->",inv(b),d.items if hasattr(d,"items") else d, "alarm",a0,b.hive.get("alarm"))
print("tags",[ (t.get("what"),t.get("lvl")) if isinstance(t,dict) else t for t in (b.eco.get("tags") or [])][-6:])
# save/restore between
b=mk({"lumen":1.0}); b.dev.update(json.loads(json.dumps(b.dev))); print("restored",b.act("tap").text,b.dev["tray"])
# tap while bled, halted, eased, empty, dark
for nm,f in {"bled":lambda b:b.dev["st"].update(bleed=2),"halt":lambda b:b.dev["proc"].update(halt=1),"off":lambda b:b.dev["st"].update(on=0),"dark":lambda b:b.dev.update(dark=True)}.items():
    b=mk({"lumen":1.0}); f(b); d=b.act("tap"); print(nm,d.code,d.text,b.dev["tray"],b.tile()["st"]["cell"])
# conservation: after a tap, next cell takes >= 8 h and is one cell
b=mk({"lumen":1.0}); L0=ECO.lumen_total(b.hive); b.act("tap"); h=0
while b.tile()["st"]["cell"]==0 and h<30: b.run(3600,scale=40); h+=1
print("next cell after h",h,b.dev["tray"],ECO.lumen_total(b.hive)-L0)

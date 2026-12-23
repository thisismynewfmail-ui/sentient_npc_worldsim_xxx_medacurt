import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K
from sentient.hollow import cantor as C
def rel(b): C._cs(b.hive)["heart"].setdefault(b.dev["id"],{})["released"]=round(b.now,1)
def res(b): return [m["what"] for m in b.fx("hollow_heart")],b.eco.get("stumble_t") is not None,C.heart_flow(b.hive,b.dev,b.now)
# other vitals with order, cradle/orchard/berth free
for vit in ({"blood_loss":.42},{"temp":33.0},{"temp":41.5},{"o2":0.5},{"thirst":1.0},{"energy":0.0},{"hr":200}):
  for sc in (1.0,20.0):
    b=K.Ctx("inmost",9).bed(mind=False,others=("berth","cradle","orchard")); h=b.put("rested"); b.run(100); rel(b)
    try:
      for _ in range(10):
        h.set(**vit); b.run(1*sc,scale=sc)
        if not any(b.dev["occ"]): break
    except Exception as e: print(vit,"exc",repr(e)); continue
    print(vit,sc,"in",(h.n.d.get("ahold") or {}).get("kind"),getattr(h.n,"hollow_floor",None),res(b))
# floored once, long ago, from this heart; later a real handover
b=K.Ctx("inmost",9).bed(mind=False); h=b.put("rested"); b.run(100)
h.n.hollow_floor=(round(b.now-1.5,1),"inmost","blood",False); rel(b); b.let_out(h,"transfer"); print("old stamp ->",res(b))
b=K.Ctx("inmost",9).bed(mind=False); h=b.put("rested"); b.run(100)
h.n.hollow_floor=(round(b.now,1),"frame","blood",False); rel(b); b.let_out(h,"transfer"); print("other kind's stamp ->",res(b))
for j in ("x",None,(1,),("a","inmost"),{}):
  b=K.Ctx("inmost",9).bed(mind=False); h=b.put("rested"); b.run(100); h.n.hollow_floor=j; rel(b); b.let_out(h,"transfer"); print("junk",j,res(b))
# out of world transfer/floor

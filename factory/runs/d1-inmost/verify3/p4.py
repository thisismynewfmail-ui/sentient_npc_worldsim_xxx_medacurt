import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K, json
GH=50.0
b=K.Ctx("inmost",9).bed(mind=False); h=b.put("rested")
seen=[]
for i in range(30):
    b.run(GH,scale=5.0); h.set(energy=1.0) 
    seen.append((b.tile()["st"]["cell"],round((b.dev.get("tray") or {}).get("lumen",0),2)))
print(seen)
print("tray before tap",b.dev["tray"],"hive lumen",b.hive.get("lumen"))
print("vals cell",b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["cell"])
r=b.act("tap",0) if True else None
b.run(2); print("tap",bool(r),b.dev["tray"],b.hive.get("lumen"),b.tile()["st"]["cell"])
# old save without the key / after json round trip
d=b.dev; b.dev["st"].pop("cell"); b.run(3); print("old st healed",b.tile()["st"])
# damaged tray
for t in (None,"x",{"lumen":"a"},{"lumen":float("nan")},{"lumen":-3},{"lumen":5}):
    b.dev["tray"]=t
    try: b.k._show(b.hive,b.dev,b.dev["proc"],b.dev["st"],True,b.now); print(repr(t),b.dev["st"]["cell"])
    except Exception as e: print(repr(t),"EXC",repr(e))

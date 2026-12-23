import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K
b=K.Ctx("inmost",9).bed(mind=False); h=b.put("rested"); b.hive["lumen"]=50; b.run(100)
b.dev["tray"]={"lumen":1.0}; b.run(3)
n=b.H.s.npcs.active.get(h.nid) if hasattr(h,"nid") else h.n
print("bank full", b.dev["tray"], b.hive["lumen"], b.tile()["st"]["cell"]); print(b.act("tap",0)); b.run(5)
print("after", b.dev["tray"], b.hive["lumen"], b.tile()["st"]["cell"])
b.hive["lumen"]=0; b.dev["proc"].pop("tap_t",None); b.dev["proc"].pop("tapped",None); b.run(3)
v=b.k.vals(b.H,b.hive,b.dev,0,h.n,None); print("bank empty: cell in socket", b.tile()["st"]["cell"], "vals.cell", v["cell"])
print(b.act("tap",0))

import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K
from sentient.hollow import economy as ECO
GH=50.0
b=K.Ctx("inmost",9).bed(mind=False); h=b.put("rested")
for i in range(11):
    b.run(GH,scale=5.0); h.set(energy=1.0)
def s(w): print(w,"held",h.held,"tray",b.dev["tray"],"lumen",b.hive.get("lumen"),"cell",b.tile()["st"]["cell"],"dry",ECO.take_loot(b.H,b.hive,b.dev,"take:lumen_cell:1",None,now=b.now,dry=True))
s("before"); print("act",b.act("tap",0)); b.run(2); s("after")
b.hive["lumen"]=5; b.dev["proc"].pop("tap_t",None); s("bank 5"); print("act",b.act("tap",0)); b.run(2); s("after")

import sys, os
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,'tests')]; sys.dont_write_bytecode=True
import hollowstand as HS
from sentient.hollow import devices as D, kindspec as K, panel as P
c={"job":"tend","caste":("drone",),"when":[["dev.p.rate","<",0.5]],"w":1.0,"dur":4.0,"needs":{},"fn":"tend"}
cls=type("Z",(D.Kind,),{"controls":P.Controls(dials=[P.Dial("rate","Rate",0.0,1.0,0.1,0.6)])})
HS.standin_kind("zzz",cls,slots=1,holds=True,pose="zzz",chores=[c]); print("whole kind registers")
D.KINDS.pop("zzz")
try: D.load_kinds(); print("husk", type(D.KINDS["zzz"]).__name__)
except Exception as e: print("load_kinds RAISED", e)
# a crowned woman moved out of a crowned kind to one without a crown, and dead/transfer
HS.forget_kind("zzz")
from sentient.hollow import economy as E
for world in (True,False):
    H=HS.stand_h(); hive=HS.v2_hive(H,kinds=())
    a=HS.device(H,hive,"loom"); b=HS.device(H,hive,"frame",i=9)
    n=HS.woman(H,"w",seed=3); H.s.npcs.active["w"]=n
    H.devices.put(n,a["id"],None,"a1"); s=E.stock_of(hive,"crowns")
    if world: r=H.devices.put(n,b["id"],None,"a1"); d=n.d
    else:
        H.s.npcs._write(n.to_json()); H.s.npcs.active.pop("w"); r=H.devices.put_record("w",b["id"],None,by="a1"); d=H.s.npcs.load_record("w")
    print("loom->frame world",world,r,"crown",bool(d.get("crown")),"stock change",E.stock_of(hive,"crowns")-s)

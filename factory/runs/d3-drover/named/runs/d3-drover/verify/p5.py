import sys
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.hollow import dev_drover as DR, economy as ECO, panel as P
GH=50.0
ctx=K.Ctx("drover",7)
print("== unseen restart, longer")
b=ctx.bed(mind=False); h=b.put("rested",tone=.3); b.run(3); b.act("lock"); b.unit("wright"); b.away()
for i in range(8): b.run(25); print(round(b.now-b.t0),ECO.running(b.dev),round(b.dev["st"]["w"]*4,3),b.dev["proc"].get("vmax"),"rest",b.k.look(b.dev,h.slot)["rest"], "held",h.held)
print("== energy at 200x, ring still or walking")
for tq in (0.0,1.0):
    b=ctx.bed(mind=False); h=b.put("spent"); b.line("torque",tq); b.run(4*GH,scale=200); print("torque",tq,h.body.energy,h.body.consciousness)
print("== rescue + shift change: in world end then out-of-world fill, real beat")
b=ctx.bed(mind=False); q=[b.put("rested",tone=.3) for _ in range(6)]
for i,x in enumerate(q): x.ah["end_t"]=b.now+10+7*i; x.sm["taken"]["end_t"]=x.ah["end_t"]
b.run(80,hive="full"); print("vmax left",b.dev["proc"].get("vmax"))
b.away(); q=[b.put("rested",out=True,tone=.3) for _ in range(6)]; b.run(4*GH,hive="full"); print("next shift after a full 4 gh: tone",[round((x.sm.get("med") or {}).get("tone",0),3) for x in q],"boom",b.dev["st"]["w"]*4)
print("== fractured shin / mobility")
for part in (None,"l_shin"):
    b=ctx.bed(mind=False); h=b.put("rested",tone=.4,**({"frac":part} if part else {})); b.run(5); p=b.panel(slot=h.slot,tab="held")
    print(part,h.body.parts["l_shin"]["frac"],"mobility %.2f"%h.body.mobility(),"boom",round(b.dev["st"]["w"]*4,2),"own",p.vals.get("paces"),"legs",p.vals.get("legs"))
print("== bones widget elsewhere:"); 

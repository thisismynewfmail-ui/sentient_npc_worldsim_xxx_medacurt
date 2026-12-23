import sys
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.hollow import dev_drover as DR, economy as ECO, devices as DV, panel as P
GH=50.0
ctx=K.Ctx("drover",int(sys.argv[2]) if len(sys.argv)>2 else 7)
print("== natural sedation / exhaustion: does an unconscious woman walk?")
b=ctx.bed(mind=False); h=b.put("rested",tone=.4,sedation=.95,consciousness=.1); 
for i in range(6): b.run(2); print(round(b.now-b.t0),"con %.2f"%h.body.consciousness,"unconscious",h.body.unconscious,"boom %.2f"%(b.dev["st"]["w"]*4),"rest",b.k.look(b.dev,h.slot)["rest"],"sat",b.dev["st"]["sat"])
print("== framework-eased: vals while eased"); 
b=ctx.bed(mind=False); h=b.put("rested",tone=.4); b.run(3); h.pin(blood_loss=.27); b.run(3)
p=b.panel(slot=h.slot,tab="held"); print("ease",h.ah and h.ah.get("ease"),"rest",b.k.look(b.dev,0)["rest"],{k:p.vals.get(k) for k in("pull","word","count","tone")})
print("== after care ease: does she ever get up?"); 
b=ctx.bed(mind=False); h=b.put("rested",tone=.3); g=b.put("rested",tone=.3); b.run(3); b.act("ease",h.slot); print("end",h.ah["end_t"]-b.now); b.run(3*GH); print("rest",b.k.look(b.dev,h.slot)["rest"],"tone",h.med["tone"],g.med["tone"],"held",h.held)
print("== events flood: stumbles per real second at 60x, weakest legs, lever full; memories")
b=ctx.bed(); q=[b.put("rested",energy=.42,tone=.1) for _ in range(6)]; b.run(2*GH,scale=60); 
from collections import Counter
print("slips",b.dev["st"]["slip"],Counter(m if isinstance(m,str) else m.get("text") for m in q[0].memories).most_common(4))
b=ctx.bed(); _=setattr(b.H.s.clock,"daylight",lambda:1.0); q=[b.put("angry") for _ in range(4)]
for x in q: x.set(sit=1.0)
b.run(4*GH,scale=60); print("strike notes",(b.hive.get("notes") or {}).get(q[0].nid),"stall logs",sum(1 for l in (b.H.devices.logs.get(b.dev["id"]) if hasattr(b.H.devices,"logs") else []) or [] if "sit" in str(l)), Counter(str(m)[:60] if isinstance(m,str) else str(m.get("text"))[:60] for m in q[0].memories).most_common(3))
print("== stall flapping: third sitter oscillates"); 
b=ctx.bed(); q=[b.put("rested") for _ in range(4)]
for x in q[:2]: x.pin(sit=1.0)
for i in range(40):
    q[2].pin(sit=1.0 if i%2 else 0.0); b.run(1)
print("strike",(b.hive.get("notes") or {}))

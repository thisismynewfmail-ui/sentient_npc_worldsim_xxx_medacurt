import sys,os,math,random
sys.path.insert(0,os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, devices as DV
from tests.kinds import vigil as TV
GH=50.
def bed(hour=7.,seed=5):
    b=K.Ctx("vigil",seed).bed(); TV._at(b,hour); return b
print("== first long step, various")
for first in (1,37,395):
  for e in ("calm","rested","afraid","sad"):
    try:
        b=bed(); h=b.put(e); h.n.percepts=[]; b.run(first,scale=float(first)) if first>1 else b.run(1); print(first,e,b.dev["st"]["lt"],b.dev["proc"]["s"][0]["want"])
    except Exception as x: print(first,e,repr(x)[:100])
print("== occupied fresh from background, one far step only")
for secs in (5,60,390):
    b=bed(); h=b.put("calm"); b.leave(h); b.away(); b.dev["proc"]={}; b.dev["st"]=b.k.st0(b.dev); b.far(secs,steps=1); print(secs,b.dev["st"]["lt"],b.dev["occ"])
print("== forecast vs reality over hour, energy, care; day-into-night")
bad=[]
for hour in (6.5,12,17,20,1):
  for e0 in (.25,.5,.8):
    for care in ((),("perch","vent")):
      b=bed(hour); h=b.put("calm"); h.n.percepts=[]; h.n.body.energy=e0; b.run(1)
      for c in care: b.act(c,0)
      t0=b.now; says=b.k.left(b.dev,b.k.look(b.H,b.dev),b.now,8*GH)[2]; s=b.dev["proc"]["s"][0]
      while s["dark"] is None and b.now-t0<394 and h.held: b.run(1); h.n.percepts=[]
      real=(s["dark"] or b.now)-t0
      if s["dark"] is None: real=max(real,min(says,400)) if real>388 else real
      if abs(real-says)>4: bad.append((hour,e0,care,round(says),round(real),s["dark"] is not None))
print("off:",bad)
print("== forecast while dozing / hooded at start")
print("== unconscious near: energy near vs far")
print("== occupant swap: old record gone, junction kept")
b=bed(); h=b.put("calm"); b.run(3); b.act("junction"); b.act("catch"); b.let_out(h,"freed"); b.run(50); g=b.put("calm"); b.run(3); print(b.dev["proc"]["jn"],b.act("close").ok,b.dev["st"]["loop"],b.dev["st"]["rel"],b.dev["st"]["lt"])
print("== rel after waking / ease ends / restart")
b=bed(); h=b.put("calm"); h.n.percepts=[]; b.run(5); H=b.H
for m in ("doze","watch"):
    for _ in range(4): H.s.clock.t+=1; h.ah["m"]=m; b.k.tick(H,b.hive,b.dev,0,h.n,h.ah,1.,H.now())
    print(m,b.dev["st"]["rel"],b.dev["st"]["lt"])
b.dev["st"]["on"]=False; b.run(5); print("off",b.dev["st"]["rel"],b.dev["st"]["lt"]); b.dev["st"]["on"]=True; b.run(5); print("on",b.dev["st"]["rel"],b.dev["st"]["lt"])
b.act("blind"); b.run(3); h.n.body.unconscious=True; b.run(3); print("blind+out",b.dev["st"]["rel"]); h.n.body.unconscious=False; b.run(3); print("blind",b.dev["st"]["rel"])
print("== far: rel & hood while nobody near (stopped, dark, rest)")
b=bed(12.); h=b.put("rested"); b.run(2); b.leave(h); b.away(); s=b.dev["proc"]["s"][0]; s["t0"]=b.now-140+2; b.run(8); print("rest far hood",b.dev["st"]["hood"],b.k.lamp_word(b.dev,b.k.look(b.H,b.dev),b.dev["occ"][0],b.H)); b.run(70); print(b.dev["st"]["hood"])
b.dev["st"]["on"]=False; b.run(5); print("far off rel",b.dev["st"]["rel"],"lt",b.dev["st"]["lt"]); b.dev["st"]["on"]=True; b.run(5); print("far on rel",b.dev["st"]["rel"],"lt",b.dev["st"]["lt"])
print("== left dozing, then far: eyes rest whole shift?")
b=bed(21.); h=b.put("calm"); b.run(3); H=b.H
for _ in range(3): H.s.clock.t+=1; h.ah["m"]="doze"; b.k.tick(H,b.hive,b.dev,0,h.n,h.ah,1.,H.now())
b.leave(h); b.away(); s=b.dev["proc"]["s"][0]; print("shut",s["shut"]); b.run(300,scale=5.); print("far 6 gh after doze: eye",s["eye"],"shut",s["shut"],"dark",s["dark"],"rel",b.dev["st"]["rel"],"want",s["want"])

import sys, os, random
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, panel as P
from tests.kinds import vigil as TV
b=K.Ctx("vigil",5).bed(); TV._at(b,7.0); h=b.put("calm"); b.run(10)
print("clue with nobody ever at the panel:",b.dev["st"]["clue"])
bad=0
for seed in range(60):
    r=random.Random(seed); b=K.Ctx("vigil",5).bed(); TV._at(b,7.0); h=b.put("calm"); b.run(3); H=b.H;k=b.k; s=b.dev["proc"]["s"][0]
    if seed%2: s["eye"]=0.6-0.0015*r.uniform(1,6)
    else: h.n.body.energy=0.15+0.002*r.uniform(1,5)
    got=[];tt=H.now()+r.random();tw=H.now()+r.random();lt=lw=H.now()
    for _ in range(40):
        t=min(tt,tw); H.s.clock.t+=t-H.now()
        if tt<=tw: got+=k.tick(H,b.hive,b.dev,0,h.n,h.ah,t-lt,t); lt=t; tt=t+1.0
        else: k.work(H,b.hive,b.dev,t-lw,t); lw=t; tw=t+1.0
    n=sum(1 for e in b.D.logs.get(b.dev["id"],()) if "light is out" in e["text"])
    bad+= got.count("dark")!=1 or n!=1
print("dark told/logged not exactly once:",bad,"of 60")
for stage in ("shut","junction"):
    b=K.Ctx("vigil",5).bed(); h=b.put("calm"); b.run(3); print([ (v,b.act(v).text) for v in ("junction","catch","close","junction","catch")])
    break

import sys, os
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import dev_vigil as V, panel as P
from tests.kinds import vigil as TV
b=K.Ctx("vigil",5).bed(); TV._at(b,7.0); h=b.put("calm"); b.run(5)
for rnd in range(3):
    out=[]
    for v in ("junction","catch","close"):
        r=b.act(v); out.append((v,r.ok,r.code,r.text))
    print(rnd,out,"loop",b.dev["st"]["loop"],"clue",b.dev["st"]["clue"])
    if rnd==1: b.k.service(b.H,b.hive,b.dev); print("  serviced")
    b.run(110,scale=5.0); b.wait(40); b.run(1)
    print("   2.2 gh on: loop",b.dev["st"]["loop"],"jn",b.dev["proc"].get("jn"),"ring",b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["ring"], [k for k in b.offers() if k[0] in("junction","catch","close")])

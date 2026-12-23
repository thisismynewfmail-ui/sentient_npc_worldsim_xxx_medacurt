import sys,os,random
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G, economy as ECO
ctx=[c for c in [getattr(K,'Ctx',None),getattr(K,'Context',None)] if c][0]
import inspect
print(inspect.signature(ctx.__init__))
c=ctx("galvanic") if 'seed' not in inspect.signature(ctx.__init__).parameters or True else None
for seed in range(5):
    random.seed(seed)
    bed=c.bed(mind=True)
    w=bed.fill("rested")
    w[5].set(anger=1.0,rebellious=1.0,fear=0.0)
    log=[];prev=None;dark=0
    for t in range(300):
        w[5].set(anger=1.0,rebellious=1.0,fear=0.0)
        bed.run(1)
        o=bed.dev["st"]["open"]; dark+=o
        s=(o,w[5].mode,round(w[5].ah.get("open",0),2))
        if (s[0],s[1])!=prev: log.append((t,)+s); prev=(s[0],s[1])
    print(seed,"dark",dark,"of 300", log[:24], (bed.hive.get("notes") or {}).get(w[5].nid), [l for l in w[5].said][:8])

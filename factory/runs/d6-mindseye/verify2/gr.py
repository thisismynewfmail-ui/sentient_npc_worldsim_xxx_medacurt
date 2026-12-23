import sys,os
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
b=K.Ctx("mindseye",11).bed(mind=False); w=b.put("rested"); w.pin(energy=.95,hunger=.1,thirst=.1)
b.run(w.ah["end_t"]-b.now-0.5); 
for i in range(12):
    p,u=b.eco["study"]["designs_p"],b.used("tools"); b.run(2.5)
    if not w.held: print("let up at end_t +",round(b.now-e,1)); break
    e=w.ah["end_t"]; v=b.k.vals(b.H,b.hive,b.dev,0,w.n,None)
    print("t-end %.1f drew %.4f tools %.4f works %s pace %s doing %r ache %.3f"%(b.now-e,b.eco["study"]["designs_p"]-p,b.used("tools")-u,b.dev["proc"].get("works"),v["pace"],v["doing"][:45],w.body.parts["head"]["pain"]))

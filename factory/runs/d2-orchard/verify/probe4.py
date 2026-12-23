import sys, os
sys.path.insert(0, os.getcwd()+"/tests"); sys.path.insert(0, os.getcwd())
import test_hollow_kind as TK
from sentient.hollow import dev_orchard as O
for seed in (1,2,3,4,5,6):
    ctx=TK.Run("orchard",seed,False).ctx("OWN")
    for nm,o in (("rested",{}),("cold",{"temp":34.5}),("spent",{"energy":0.05}),("drained",{"plasma":0.5,"hb":0.2})):
        bed=ctx.bed(); w=bed.put("rested",**o); modes={}
        for i in range(20*50//10):
            bed.run(10); modes[w.mode]=modes.get(w.mode,0)+1
            if not w.held: break
        ev={}
        for e in bed.events: ev.setdefault(e[2],[]).append(round((e[0]-5000)/50,1))
        print(seed,nm,modes,{k:v[:4] for k,v in ev.items()}, "energy",round(w.body.energy,2),"T",round(w.body.temp,2))

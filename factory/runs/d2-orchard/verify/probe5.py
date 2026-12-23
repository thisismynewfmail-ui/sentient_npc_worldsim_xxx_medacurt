import sys, os
sys.path.insert(0, os.getcwd()+"/tests"); sys.path.insert(0, os.getcwd())
import test_hollow_kind as TK
from collections import Counter
for seed in (1,2,3):
  for scale in (1,60):
    ctx=TK.Run("orchard",seed,False).ctx("OWN")
    bed=ctx.bed(); ws=bed.fill("drained"); bed.D and None
    for w in ws: bed.dev["proc"]["s"][w.slot]["full"]=True
    real=20 if scale==60 else 1200
    bed.run(real*scale, scale=scale)
    print(seed,"scale",scale,"real s",real,"events",Counter(e[2] for e in bed.events),"said",[len(w.said) for w in ws],"memories",[len(w.memories) for w in ws])

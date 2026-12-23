from common import *
from collections import Counter
# frightened woman, 2 game days in bed, natural mind; how do fear and memories go
for who in ("rested","fresh","worst","calm","angry"):
  for seed in (1,2):
    c=ctx(seed); bed=c.bed(near=True); her=bed.put(who)
    f=[]; nm0=len(her.n.mind.memories)
    for h in range(24):
        bed.run(50); 
        if not her.held: print("out",h);break
        f.append(round(her.feel("fear"),2))
    ev=Counter(her.events)
    mem=Counter(m.get("kind") for m in her.n.mind.memories)
    print(who,seed,"fear/h",f,"\n   ev",dict(ev),"mem",nm0,len(her.n.mind.memories),dict(mem), "stress",round(her.n.mind.stress,2),"energy",round(her.body.energy,2))

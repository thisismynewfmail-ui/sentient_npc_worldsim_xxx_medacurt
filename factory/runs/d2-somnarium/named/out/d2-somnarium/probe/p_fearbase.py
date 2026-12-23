from common import *
import sys
from collections import Counter
for scale in (1,20,60):
  for off in (0,1):
    S.FEAR_DREAM=9.0 if off else 0.5
    c=ctx(4); bed=c.bed(); L=[bed.put("fresh") for i in range(4)]; out=[]
    for day in range(4):
        n=[len(h.events) for h in L]; bed.run(1200,scale=float(scale))
        out.append((" ".join("%.2f"%h.feel("fear") for h in L), sum(h.events[a:].count("nightmare") for h,a in zip(L,n)), sum(len(h.events)-a for h,a in zip(L,n))))
    print(scale,"no nightmares at all" if off else "as built",out)

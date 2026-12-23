from common import *
from collections import Counter
for scale in (1,20,60):
  for who in ("fresh","worst"):
    c=ctx(4); bed=c.bed(); L=[bed.put(who) for i in range(4)]
    out=[]
    for day in range(4):
        n=[len(h.events) for h in L]; s=[len(h.said) for h in L]
        bed.run(1200,scale=float(scale))
        out.append((["%.2f"%h.feel("fear") for h in L],[dict(Counter(h.events[a:])) for h,a in zip(L,n)][:2],[len(h.said)-a for h,a in zip(L,s)]))
    print("scale",scale,who); [print("   day",i,o) for i,o in enumerate(out)]

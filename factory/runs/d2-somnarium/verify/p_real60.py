from common import *
from collections import Counter
for scale in (1,20,60,200):
    c=ctx(4); bed=c.bed(); L=[bed.put("fresh" if i%2 else "rested") for i in range(4)]
    bed.run(2400,scale=float(scale))
    real=2400/scale
    print("scale",scale,"real s",real,[(dict(Counter(h.events)),len(h.said)) for h in L])
    print("   dream mems", [sum(m.get("kind")=="dream" for m in h.n.mind.memories) for h in L], "logs", len(bed.dev.get("log") or bed.dev.get("lg") or []))

from common import *
c=ctx(4); bed=c.bed(); h=bed.put("rested")
for i in range(400):
    h.n.mind.remember(bed.now-1e5+i,"talk","a real thing %d"%i,None,None,0.2,0.25)
def cnt(): 
    from collections import Counter
    return Counter(m.get("kind") for m in h.n.mind.memories)
print(cnt())
for d in range(10):
    bed.run(1200); print(d,h.held,dict(cnt()))

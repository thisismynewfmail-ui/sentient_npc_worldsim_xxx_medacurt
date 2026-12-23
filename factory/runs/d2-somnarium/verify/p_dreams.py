from common import *
c=ctx(4); bed=c.bed(); h=bed.put("rested"); n0=len(h.n.mind.memories); bed.run(1200)
for m in h.n.mind.memories[-25:]: print(m.get("kind"),m.get("imp"),m.get("v"),str(m.get("text"))[:140])
print(n0,len(h.n.mind.memories))

import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"probe1.py")).read().split('@sec("1 ')[0]
exec(src)
from collections import Counter
for n in (1,3,6):
    m=Counter(); ever=Counter(); w=0
    for sd in range(500,508):
        b=K.Ctx("stepmill",sd).bed(mind=True); hs=b.fill("rested",n=n); seen={}
        for i in range(35):
            b.run(10)
            for h in hs:
                if h.held and h.n: m[h.mode]+=1; seen.setdefault(h.nid,set()).add(h.mode)
        w+=len(hs)
        for s in seen.values(): ever.update(s)
    t=sum(m.values()); print(n,"aboard:",{k:"%.1f%%"%(100*v/t) for k,v in m.most_common()},"| women who ever, of",w,dict(ever))

import sys,os
T=os.getcwd(); sys.path[:0]=[T,T+"/tests",os.environ["GD"]]
sys.argv=["gate.py","--kind","drover","--tree",T]
import gate as G
from sentient.hollow import panel as P, devices as DV
k=G.load()
o=P._breaches
def b(c,m0,m1):
    r=o(c,m0,m1)
    if r:
        print("BREACH",r, "p",c.dev.get("p"),"proc",c.dev["proc"],"st",c.dev["st"])
        for i,n in enumerate(c.dev["occ"]):
            if n:
                a=c.H.s.npcs.active.get(n); print(i,n,"act",a is not None,(a.d.get("ahold") or {}).get("end_t") if a else None,(a.d.get("med")or{}).get("tone") if a else None,c.H.s.npcs.index[n].get("taken"))
        print(m0);print(m1);sys.exit()
    return r
P._breaches=b
G.A.walks=60
C=P.compiled("drover")
for f in ("sec_walks",):
    getattr(G,f)(k)

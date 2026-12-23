import sys,os,random
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from collections import Counter
from sentient.hollow import dev_galvanic as G, economy as ECO
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
who=sys.argv[1] if len(sys.argv)>1 else "rested"; T=int(sys.argv[2]) if len(sys.argv)>2 else 800
tot=dark=0; out=0.0; full=0.0; m=Counter(); sp=[]
for seed in range(5):
    c=Ctx("galvanic",seed=seed+20); b=c.bed(mind=True); random.seed(seed); w=b.fill(who); cur=None;n=0; by=[]
    if seed==0: print({k:round(getattr(w[0].n.mind,'e',{}).get(k,0),2) if isinstance(getattr(w[0].n.mind,'e',None),dict) else None for k in ("anger","fear","joy")})
    d=0
    for t in range(T):
        b.run(1); p=ECO.power_of(b.H,b.hive,b.dev); tot+=1; z=p==0; dark+=z; d+=z; out+=p
        ln=b.k.line(b.H,b.hive,b.dev); full+=G.PM.galvanic_power([ln.q[i] for i in ln.live])
        for x in w: m[x.m]+=1
        op=b.dev["proc"].get("opener")
        if op!=cur:
            if cur: sp.append(n)
            cur=op;n=0
        n+=1
    print("seed",seed,"dark %.2f"%(d/T))
print(who,"dark %.2f output/possible %.2f"%(dark/tot,out/full),"spells",len(sp),"modes",{k:round(v/sum(m.values()),3) for k,v in m.items()})

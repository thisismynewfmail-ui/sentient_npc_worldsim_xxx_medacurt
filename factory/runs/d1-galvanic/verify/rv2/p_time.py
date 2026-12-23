import sys,os,random
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G, economy as ECO
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
kw=eval(sys.argv[2]) if len(sys.argv)>2 else {}
B=[[0,0] for _ in range(8)]
for seed in range(5):
    c=Ctx("galvanic",seed=seed+20); b=c.bed(mind=True); random.seed(seed); w=b.fill(sys.argv[1],**kw)
    for t in range(400):
        b.run(1); ln=b.k.line(b.H,b.hive,b.dev); q=[ln.q[i] for i in ln.live]
        B[t//50][0]+=ln.output(); B[t//50][1]+=G.PM.galvanic_power(q)*ln.factor()
print(sys.argv[1:], [round(a/x,2) if x else None for a,x in B])

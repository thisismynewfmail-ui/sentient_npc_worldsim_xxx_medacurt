import sys,os,random
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G, economy as ECO
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
who=sys.argv[1]; first=sec=0; wrong=[];live=0;run=0;ex=0;pwr=[0,0];mo=0
for seed in range(6):
    c=Ctx("galvanic",seed=seed+20); b=c.bed(mind=True); random.seed(seed); w=b.fill(who)
    for t in range(300):
        b.run(1); ln=b.k.line(b.H,b.hive,b.dev); live+=1
        pwr[0]+=ln.output(); q=[ln.q[i] for i in ln.live]; pwr[1]+=G.PM.galvanic_power(q)*ln.factor()
        op=[i for i in ln.live if ln.seats[i]["world"] and G.opener(ln.seats[i]["ah"])]
        if op: first+=1
        if len(op)>1: sec+=1; ex=ex or (seed,t,op,[(ln.seats[i]["ah"].get("m") or w[i].m) for i in op],bin(b.dev["st"]["cells"]))
print(who,"string-seconds",live,"with a refuser",first,"with a second refuser at the same time",sec,ex,"power near / possible %.2f"%(pwr[0]/pwr[1]))

import sys,os,random
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
def client(st,s):
    q,c=st["q"],st["cells"]
    lo=q[s-1] if s>0 and c>>(s-1)&1 else 2; hi=q[s+1] if s<7 and c>>(s+1)&1 else 2
    return 0 if lo>1 and hi>1 else -1 if lo<=hi else 1
for spread in (0,1):
    ok=bad=0; ex=None; msec=mbad=0
    for seed in range(12):
        c=Ctx("galvanic",seed=seed+20); b=c.bed(mind=True); random.seed(seed); w=b.fill("calm",kind=1.0)
        for x in w: x.set(strain=random.uniform(0,.45),grade={"stamina":random.uniform(.3,.9) if spread else .5})
        for t in range(120):
            b.run(1); ln=b.k.line(b.H,b.hive,b.dev)
            for i,near in ln.help.items():
                if 0<i<7 and ln.share[i]>.3 and len(near)==1 and ln.up:
                    srv=near[0]-i; cl=client(b.dev["st"],i); hit= srv==cl
                    ok+=hit; bad+=not hit
                    if not hit and not ex: ex=(seed,t,i,"server helps",near[0],"q",[round(v,3) for v in ln.q],"tile q",b.dev["st"]["q"],"strain",[round(m.get("strain",0),2) for m in ln.med], w[i].m)
    print("spread",spread,"sharing seconds right",ok,"wrong",bad,ex)

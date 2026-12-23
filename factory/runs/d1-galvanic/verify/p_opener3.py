# second by second: one refusal, her real mind (others pinned willing)
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
c=Ctx("galvanic",seed=102); b=c.bed(mind=True); w=b.fill("rested")
for x in w:
    if x is not w[5]: x.pin(open=0.0)
n=0
real=G.opener
me=w[5]
G.opener=lambda ah: real(ah) and ah is me.ah      # (only she can hold it open: the others' wills are out of this)
for t in range(400):
    w[5].set(anger=1.0,rebellious=1.0,fear=0.0)
    e0=len(w[5].events); s0=len(w[5].said); pm=w[5].mode; b.run(1)
    ev=w[5].events[e0:]; sd=w[5].said[s0:]
    if ev or sd or pm!=w[5].mode or b.dev["proc"].get("opener"):
        print(t,"mode",pm,"->",w[5].mode,"open flag",w[5].ah.get("open"),"opener is her",b.dev["proc"].get("opener")==w[5].nid,"events",ev,"says",sd); n+=1
    if n>45: break

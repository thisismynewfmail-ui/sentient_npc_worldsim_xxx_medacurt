import sys,os,random
sys.path[:0]=[os.getcwd(),"tests"]
import tests.kinds as K
from sentient.hollow import dev_galvanic as G
c=K.Ctx("galvanic",seed=1446029388)
bed=c.bed(mind=True); random.seed(c.seed*10); w=bed.fill("rested")
for x in w:
    if x is not w[5]: x.pin(open=0.0)
last=0
for t in range(120):
    w[5].set(anger=1.0,rebellious=1.0,fear=0.0)
    bed.run(1)
    ev=w[5].events; op=[i for i,x in enumerate(w) if G.opener(x.ah)]
    if len(ev)!=last: print(t,ev[last:],w[5].mode,"will",G.KS.will(w[5].ah,"open",0),"openers",op,"proc",bed.dev["proc"].get("opener") and "her","up",w[5].ah.get("up"),"kinds",bed.dev["proc"]["kl"][5], "said",w[5].said[-1:]); last=len(ev)

import sys,os,collections
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
import kinds as K
ctx=K.Ctx("bellows",5)
for scale in (1,20,60):
    bed=ctx.bed(); her=bed.put("rested")
    c=collections.Counter(); w=0; real=100 if scale==1 else 16 if scale==20 else 7
    for i in range(real):
        her.set(anger=1.0,energy=1.0,fear=0.1)
        bed.run(float(scale),scale=float(scale)); c[her.mode]+=1
    ev=collections.Counter(e for e in her.events if isinstance(e,str))
    print("scale",scale,"real s",real,"angry woman's modes",dict(c),"events",dict(ev),"on",bed.dev["st"]["wv"])

import sys,os
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import kindspec as KS, chores as CH, panel as P
ctx=K.Ctx("yoke",seed=3)
b=ctx.bed(mind=False)
print("st",b.dev["st"],"broken",b.dev.get("broken"),"on",b.dev.get("on"))
CH.refresh(b.H,b.hive,b.dev,b.now); print("ch empty",b.dev.get("ch"))
x,y=b.fill("rested"); b.run(3); CH.refresh(b.H,b.hive,b.dev,b.now); print("ch held",b.dev.get("ch"),b.dev["st"])
b=ctx.bed(); x,y=b.fill("rested")
r=b.act("speak",slot=0,arg="help"); print(r, x.ah.get("phrase_ev")); b.run(3); print(b.events[:6], x.ah.get("phrase_ev"))
r=b.act("miscount",arg=b.k._cam(b.dev)); print("miscount",r)
b.act("level"); print("both", b.act("both"))

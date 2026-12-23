import sys; sys.path[:0]=["tests","."]
import kinds as K
from sentient.hollow import dev_thorn as TH
bed=K.Ctx("thorn",4242,reach=None).bed(mind=False); her=bed.put("rested"); bed.dev["proc"]["s"][0]["lk"]=[.99,.99]
bed.run(130)
print("fever",her.body.temp)
called=[0]; o=TH.Thorn.ease
def e(*a,**k): called[0]+=1; return o(*a,**k)
TH.Thorn.ease=e
import types
log=[]
for i in range(110):
    her.body.stamina=0.05; her.body.hydration=0.12 if hasattr(her.body,"hydration") else 0
    if hasattr(her.body,"thirst"): her.body.thirst=0.93
    bed.run(1.)
    if not her.ah: print("released at",i,her.body.temp); break
    if i%15==0: log.append((i,round(her.body.temp,3),called[0],her.ah.get("ease"),bed.dev["proc"]["s"][0]["py"]))
print(*log,sep="\n")
# closed form
v=dict(TH.NOBODY,mode="dose",w=45.,td=0.,f=.85,py=1.6,lag=0.,sap=TH.GALL_SAP)
for _ in range(10):
    TH.advance(v,.2,{"run":True,"bough":True},1.,1.,0.); print(round(v["f"],3),end=" ")

import sys,os
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
b=K.Ctx("mindseye",11).bed(mind=False); w=b.put("rested"); w.pin(energy=.95,hunger=.1,thirst=.1); w.med["grade"]={"mind":.5}
g=0; u0=b.used("tools"); drawn=0; hours=0
for i in range(150):
    p0=b.eco["study"]["designs_p"]+b.tray("designs"); b.run(GH/10); d=b.eco["study"]["designs_p"]+b.tray("designs")-p0; drawn+=d; hours+=.1*(d>1e-6)
    if b.tray("designs")>=1: b.dev["tray"]["designs"]=0.0; g+=1
    if not w.held: w=b.put("rested")
print("slates",g,"drawn",round(drawn,3),"per working hour",round(drawn/hours,4),"tools",round(b.used("tools")-u0,3))

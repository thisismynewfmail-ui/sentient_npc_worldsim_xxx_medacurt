import os,sys
R=os.getcwd(); sys.path[:0]=[R,os.path.join(R,"tests")]
import kinds as K
from kinds import P,D
ctx=K.Ctx("galley",3)
b=ctx.bed(mind=False); hs=b.fill("rested"); b.run(1.0)
g=b.D.geometry(b.hive,b.dev); a=b.dev["a"]; pl=b.H.s.player
print("a",a,"stand",b.dev.get("stand"),"OPEN_R",P.OPEN_R,"PANEL_R",P.PANEL_R)
import math
def tryat(name,pos):
    pl.pos=list(pos); c=K.Conn(); P.on_message(b.D,c,{"t":"hdev_open","pos":list(a),"focus":0})
    print(name,"dist %.1f"%math.dist(pl.pos,[a[0]+.5,a[1]+.5,a[2]+.5]),"opened",b.D.panels.get(id(c)) is not None)
s=b.dev.get("stand"); tryat("its own stand",[s[0]+.5,s[1],s[2]+.5])
W=[b.k.body_at(b.dev,i)[0] for i in range(8)]
print(W)
for i,p in enumerate(W):
    q=W[i^1]; d=[p[0]-q[0],p[2]-q[2]]; L=math.hypot(*d)
    tryat("beside bench %d"%i,[p[0]+d[0]/L*1.2,a[1],p[2]+d[1]/L*1.2])

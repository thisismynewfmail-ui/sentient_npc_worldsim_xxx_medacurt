import sys, os, json, math, copy
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
from sentient.hollow import dev_censer as DC, economy as ECO, devices as D
ctx=K.Ctx("censer",5); k=ctx.k
for cap in (False,True):
    bed=ctx.bed(); w=[T.under(bed,r=1+i,turn=i,**T.WILD) for i in range(4)]
    bed.dev["st"]["cap"]=cap
    for i in range(660):
        T.life(bed,1)
        if i%60==0 or i in range(470,560,10):
            h=w[0]; b=h.body
            print("cap",cap,"t",i,"alive",[x.body.alive for x in w],"active",[x.n is not None and x.nid in bed.H.s.npcs.active for x in w],"cons %.2f sed %.3f spo2 %.1f hz %.3f gate %s eff %s cod %s"%(b.consciousness,b.sedation,b.spo2,bed.dev["st"]["hz"],bed.panel().vals["gate"],b.effects,b.cause_of_death))

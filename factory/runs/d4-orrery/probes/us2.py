# U-S with the runner's rule brought about again where the MACHINE reads her (after the body's own step), not a step before
import sys; sys.path[:0]=['tests','.']
import test_hollow_kind as T, kinds as K
from sentient.hollow import dev_orrery as O
rule=[None]; f=O.Orrery.tick
def tick(self,H,hive,dev,slot,n,ah,dtc,now):
    b=n.body; R=rule[0]
    if R and R[0][0]=='body.blood_loss' and b.blood_loss<0.12: b.blood=b.blood_max*(1-0.12001)
    if R and R[0][0]=='body.consciousness': b.consciousness=min(b.consciousness,.59)
    if R and R[0][0]=='body.hr': b.hr=max(b.hr,131.)
    return f(self,H,hive,dev,slot,n,ah,dtc,now)
O.Orrery.tick=tick
r=T.Run('orrery',5,False); sp=T.spared
def spared(r,text,bring,holds,R,makes):
    rule[0]=R; sp(r,text,bring,holds,R,makes); rule[0]=None
T.spared=spared
T.us(r)
for x in r.out: print(*x)

import sys; sys.path[:0]=['.','tests']
import hollowstand as HS
H=HS.stand_h(); hive=HS.v1_hive(H); d=HS.device(H,hive,'carousel')
w=[HS.woman(H,'w%d'%s,seed=s,age=30.0) for s in range(6)]
for s,n in enumerate(w): HS.hold_in(H,hive,d,n,s)
from sentient.hollow import devices as DV
K=DV.KINDS["carousel"]
for s,n in enumerate(w): K.on_enter(H,hive,d,s,n,n.d["ahold"],H.now())
print('k',d['st'].get('k'),'act',d['st'].get('act'))
for s,n in enumerate(w): print('slot',s,'snapshot hold.st',H.devices.snap(n).get('st'),'client hx.st when arm out',(s+int(d['st'].get('k',0)))%6+1)

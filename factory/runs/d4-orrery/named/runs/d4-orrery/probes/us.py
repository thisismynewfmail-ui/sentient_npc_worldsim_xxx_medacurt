import sys; sys.path[:0]=['tests','.']
import test_hollow_kind as T, kinds as K
from sentient.hollow import dev_orrery as O
r=T.Run('orrery',5,False)
seen=[]
f=O.Orrery.tick
def tick(self,H,hive,dev,slot,n,ah,dtc,now):
    b=n.body; seen.append((round(now,2),round(dtc,2),round(b.hr,1),round(b.consciousness,3),round(b.blood_loss,5),ah.get('drawn')))
    return f(self,H,hive,dev,slot,n,ah,dtc,now)
O.Orrery.tick=tick
for rule in r.f('stops'):
    b=r.ctx('stops').beds(1,mind=False)[0]; h=b.put('rested'); print('==',rule,'left',b.meet(rule,0),'body',h.body.hr,h.body.consciousness,h.body.blood_loss)
    seen.clear(); b.run(3.0); print(seen[:4]); s=b.k.look(b.dev,0); print({k:s[k] for k in('stop','flow','wait','ml','bowl','hr_s')}, 'holds', b.holds_true(rule,0), 'hr',h.body.hr, h.body.consciousness)

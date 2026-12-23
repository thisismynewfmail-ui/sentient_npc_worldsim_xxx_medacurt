import sys, os
sys.path.insert(0, os.getcwd())
from tests import kinds as K
from sentient.hollow import devices as DV
b=K.Ctx("vigil",5).bed(); h=b.put("calm"); b.run(2)
import copy
for ex in (0.0,0.03,0.1):
    for w in (1.1,1.4,1.8,2.2):
        r=[]
        for step in (60,150,300,476):
            B=copy.deepcopy(h.n.body); B.temp=37.2
            env=dict(DV.HIVE_ENV); env.update(warmth=w,exertion=ex); ev=B.tick(step,env,step/50.0); r.append((step,round(B.temp,1),'DEATH' if 'death' in ev else ''))
        print(ex,w,r)

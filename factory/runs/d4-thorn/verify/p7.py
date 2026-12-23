import sys; sys.path[:0]=["tests","."]
import kinds as K
from sentient.hollow import dev_thorn as TH
bed=K.Ctx("thorn",4242,reach=None).bed(mind=False); her=bed.put("rested"); bed.dev["proc"]["s"][0]["lk"]=[.99,.99]
bed.run(75); k=bed.k; n=her.n; t=bed.now
print("start",n.body.temp)
for i in range(300):
    t+=1.; k.ease(bed.H,bed.hive,bed.dev,0,n,her.ah,1.,t)
    if i%25==0: print(i/50.,round(n.body.temp,3),end="; ")

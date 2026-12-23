from lib import *
import collections
print('== mind over a shift')
from sentient.hollow import social
for seed in (5,6,7,8):
    C2=KT.Ctx('yoke',seed)
    for who,tie in (('rested',0.),('rested',.8),('angry',.8)):
        bed=C2.bed(mind=True); a,b=bed.fill(who)
        for _ in range(int(tie*10)): social.bond(bed.H,a.nid,b.nid,.1,bed.now)
        cnt=collections.Counter(); hold=collections.Counter(); why=collections.Counter(); car=0
        def ob(bd):
            for x in(a,b):
                if x.held: cnt[x.mode]+=1; hold[x.m]+=1
            why[(bd.dev.get('proc') or {}).get('why')]+=1
            return False
        w0=bed.made('water'); bed.run(8*GH,scale=5.0,until=ob)
        n=sum(cnt.values()); m=sum(why.values())
        print(seed,who,tie,{k:round(v/n,2) for k,v in cnt.most_common()},'why',{k:round(v/m,2) for k,v in why.items()},'water %.1f'%(bed.made('water')-w0),'ev',collections.Counter(w for _,_,w in bed.events if isinstance(w,str)).most_common(8),'strain',[round(x.med['strain'],2) for x in(a,b)],'en',[round(x.body.energy,2) if x.n else None for x in(a,b)], 'mem',len(set(a.memories)),len(a.memories))

import sys,math;sys.path.insert(0,'.')
from sentient.hollow import hive_gen2 as G2
from sentient.world import blocks as B
from sentient.hollow import kindspec
names=lambda i: getattr(B,'BLOCKS',None)
for size in ('small','medium','large'):
    p=G2.build_hive2(1234,'choir',size)
    d=[x for x in p['devices'] if x['kind']=='inmost'][0]
    g=p['grid']; print(size,{k:d[k] for k in d if k in('a','f','hub','stand','fp')})
    0 and print([m for m in dir(g) if not m.startswith('_')][:20])
    for y in range(-32,-13):
        rows=[]
        for deg in range(0,360,45):
            r=0
            while r<9:
                x=30+r*math.cos(math.radians(deg)); z=30+r*math.sin(math.radians(deg))
                v=g.get(math.floor(x),y,math.floor(z))
                if v not in(0,): break
                r+=.05
            rows.append(round(r,1))
        print(' y',y,'free radius (block):',rows)

import sys,pickle
sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1/z')
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import ways as W
W.place=lambda h:(setattr(h,'transport',[]),setattr(h,'way_space',None))
s=sys.argv[1]; occ={}
for v in range(16):
    for d in (('harvest','labor') if s!='small' else('harvest',)):
        h=G2.build(5,d,s,variant=v)
        g=h.g
        for x in range(30,100):
            for z in range(30,100):
                for y in range(-39,-6):
                    try: q=g.get(x,y,z)
                    except Exception: q=None
                    if q is not None: occ.setdefault((x,y,z),set()).add(v)
        # tubes
        ex=G2._assemble(h,h.reach,False,0)
        print(s,v,d,ex['extent'],ex['radius'],flush=True)
pickle.dump(occ,open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1/occ_%s.pkl'%s,'wb'))

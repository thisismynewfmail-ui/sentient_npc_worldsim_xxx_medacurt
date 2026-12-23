import os,sys,math; sys.path.insert(0,os.getcwd())
from sentient.hollow import hive_gen2 as G2
for size in ('small','medium','large'):
  for doc in ('harvest','transport','study','breed','mind'):
    try: plan=G2.build_hive2(1234,doc,size)
    except Exception as e: print(size,doc,repr(e)[:80]); continue
    c=[(d.get('hall'),d['a'],d['hang'],d['f']) for d in plan['devices'] if d['kind']=='censer']
    ds=[round(math.dist(x[2],y[2]),1) for i,x in enumerate(c) for y in c[:i]]
    print(size,doc,c,'dists',ds)

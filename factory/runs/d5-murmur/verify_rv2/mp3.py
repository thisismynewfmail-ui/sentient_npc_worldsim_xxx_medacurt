import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from sentient.hollow import dev_murmur as M
c=K.Ctx("murmur",5)
print("== in the world: ease() for 140 s against bg() of a failing woman")
b=c.bed(mind=False); h=b.put("rested"); h.ah.update(hope=.1,silence=.1); b.run(5); a=(h.med["hoarse"],b.dev["st"]["ph"],b.dev["proc"].get("restless"))
now=b.now
for i in range(28):
    now+=5; b.k.ease(b.H,b.hive,b.dev,0,h.n,h.ah,5.,now)
print(a,(h.med["hoarse"],b.dev["st"]["ph"],b.dev["proc"].get("restless")))
print("== sleep clock (40x) and fast clock, calm 0, script, step .5 s real, hive beat every 1/2/5 s real")
for sc in (20.,40.,100.,200.):
  for real in (1.,2.,5.):
    b=c.bed(mind=False); b.hive["eco"]["line"]["calm"]=[0.]*3; h=b.put("rested"); h.ah.update(hope=.1,silence=.1); 
    b.run(149,scale=sc,step=.5*sc,every=real*sc); print(sc,real,round(b.dev["proc"].get("restless",0),2),(b.hive.get("notes") or {}).get(h.nid))

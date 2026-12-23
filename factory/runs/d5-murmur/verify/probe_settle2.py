import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
c=K.Ctx("murmur",5)
for calm0 in (0.0,0.1,0.3):
  for out in (False,True):
    for every in (1.,20.,120.):
        b=c.bed(mind=False,near=False)
        b.hive["eco"]["line"]["calm"]=[calm0]*3
        h=b.put("rested",out=out)
        if not out: h.ah.update(hope=0.1,silence=0.1)
        b.run(120.0,every=every)
        print("calm at the start %.1f %-5s step %5.0f: restless %.2f gh, notes %s, ask %s"%(calm0,"far" if out else "near",every,b.dev["proc"].get("restless",0),(b.hive.get("notes") or {}).get(h.nid),(b.hive["eco"].get("cantor") or {}).get("ask")))

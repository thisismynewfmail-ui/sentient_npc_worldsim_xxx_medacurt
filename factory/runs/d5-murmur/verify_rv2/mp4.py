import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
c=K.Ctx("murmur",5)
for t in (50.,145.):
  r=[]
  for out in (False,True):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=out)
    if not out: h.ah.update(hope=.1,silence=.1)
    b.run(t,every=2.); r.append((round(b.line("calm",deck=1),4),round(h.med["hoarse"],4),b.dev["st"]["ph"]))
  print(t,r)

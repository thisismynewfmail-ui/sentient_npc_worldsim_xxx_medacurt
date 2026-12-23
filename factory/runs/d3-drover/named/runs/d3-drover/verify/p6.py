import sys,traceback
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.hollow import dev_drover as DR, economy as ECO, devices as DV
GH=50.0
ctx=K.Ctx("drover",7)
of=DR.Drover.on_free
def spy(self,H,hive,dev,slot,nid,n,by,how):
    print("  on_free",slot,nid,"by",by,"how",how,[f.name for f in traceback.extract_stack()][-7:-1]); return of(self,H,hive,dev,slot,nid,n,by,how)
DR.Drover.on_free=spy
for act in (None,"lock"):
  for away in (False,True):
    print("==",act,"away",away)
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(3)
    if act: print(b.act(act).ok)
    if away: b.away()
    b.run(30); print("held",h.held,"end",(h.ah or {}).get("end_t") if h.held else None,"now",b.now)

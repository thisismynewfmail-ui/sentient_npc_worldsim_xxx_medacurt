"""The same far woman with the settling hour counted from the time she sat down."""
import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from sentient.hollow import dev_murmur as M
c=K.Ctx("murmur",5); orig=M.Murmur.speak
def fixed(self,H,hive,dev,nid,med,ah,dtc,now,seated): return orig(self,H,hive,dev,nid,med,ah,dtc,now,SEAT[0])
SEAT=[None]; M.Murmur.speak=fixed
b=c.bed(mind=False,near=False); b.hive["eco"]["line"]["calm"]=[0.0]*3; h=b.put("rested",out=True); SEAT[0]=b.now; b.run(120.0,every=1.0)
print("far, calm from 0, seat time right: restless %.2f"%b.dev["proc"].get("restless",0),"notes",(b.hive.get("notes") or {}).get(h.nid))

import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import collections, test_hollow_floor2 as T
D=T.D; T.OPT.seed=20261223
from sentient.hollow import cantor as C
log=[]
orl=D.Devices.release
def rel(self,n,why="floor",*a,**k):
    r=orl(self,n,why,*a,**k); h=self.H.hives and list(self.H.hives.values())[0]
    log.append((round(self._now()-5000,1),n.id,"release",why,D.failing(self.H,n),round(1-n.body.blood/n.body.blood_max,3),n.d.get("failing"),(n.d.get("tended") or {}).get("why"),[ (o["to"],o["why"]) for o in h["orders"] if o.get("id")==n.id])); return r
D.Devices.release=rel
of=D.Devices._fetch
def fe(self,hive,nid,*a,**k):
    r=of(self,hive,nid,*a,**k); log.append((round(self._now()-5000,1),nid,"fetch",r and r.get("to"),len(self.recovery_places(hive,a[1],nid,a[3])))); return r
D.Devices._fetch=fe
op=D.Devices.put
def pu(self,n,did,*a,**k):
    r=op(self,n,did,*a,**k); log.append((round(self._now()-5000,1),n.id,"put",did,r)); return r
D.Devices.put=pu
import json
f=T.Found(); add=f.add
seen=[]
def ad(key,text):
    if "no Keeper" in text and not seen:
        seen.append(1); print(text); nid=None
        [print(e) for e in log if e[1]=="f3"]
    return add(key,text)
f.add=ad
with T.AsLive("throatway"):
    T.fuzz_in("throatway",2,200.0,T.PROFILES,found=f)

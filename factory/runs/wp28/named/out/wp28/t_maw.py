import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import test_hollow_floor2 as T
D=T.D; T.OPT.seed=1
o=D.Devices.release_record; o2=D.Devices.put_record
def rr(self,nid,why,*a,**k):
    r=o(self,nid,why,*a,**k); sm=self.s.npcs.index[nid]; print("release_record",nid,why,sm.get("failing"),sm.get("tended"),sm.get("taken")); return r
def pr(self,nid,did,*a,**k):
    r=o2(self,nid,did,*a,**k)
    if nid=="o9": print("put_record",nid,did,r,k)
    return r
D.Devices.release_record=rr; D.Devices.put_record=pr
b0=T.back
def bk(H,nid):
    n=b0(H,nid)
    if nid=="o9": print("back",{k:n.d.get(k) for k in("taken","ahold","tended","failing")}, H.s.npcs.index[nid].get("taken"),H.s.npcs.index[nid].get("tended"),H.s.npcs.index[nid].get("failing"), n.body.temp, n.pos)
    return n
T.back=bk
f=T.Found()
T.fuzz_out("maw",2,"far",T.collections.OrderedDict([(k,v) for k,v in T.PROFILES.items()]),found=f)
print(f.lines())

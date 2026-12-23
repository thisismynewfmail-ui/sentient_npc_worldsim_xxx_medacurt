# exit when no holding place is free: does she go round the beds?  a woman OOW/in world strain 0
from common import *
import importlib.util, random
c=ctx(2); sp=importlib.util.spec_from_file_location("ks",R+"/tests/kinds/somnarium.py"); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
now=A.shift_start(A.shift_n(400000.0))+350.0
def som(i,free): return {"id":i,"kind":"somnarium","deck":3,"hall":"rest","slots":4,"free":free,"on":True}
for w0 in (True,False):
  w=T._woman("idle",now,kind="somnarium",dev="som",st="hold",med={"strain":0.0,"tone":.8,"bone":1.0},hall="rest",held_h=20.0,world=w0,moved_t=now-5000)
  if not w0: w["body"]=None
  w["ah"]={"t":now-900.0} if w0 else None
  for devs in ([som("som",0),som("som2",4)],[som("som",2)]):
    s=T._snap(c,now,[w],devs,needs={}); s.pop("kinds")
    print(w0,[d["id"] for d in devs],[(m.nid,m.dest,m.kind,m.why) for m in A.allocate(s,now,random.Random(1))])

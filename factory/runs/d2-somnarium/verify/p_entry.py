from common import *
import importlib.util, random
c=ctx(2); sp=importlib.util.spec_from_file_location("ks",R+"/tests/kinds/somnarium.py"); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
now=A.shift_start(A.shift_n(400000.0))+350.0
def som(i,free,hall="rest"): return {"id":i,"kind":"somnarium","deck":3,"hall":hall,"slots":4,"free":free,"on":True}
shelf={"id":"shelf","kind":"shelfward","deck":1,"hall":"shelf_s","slots":40,"free":40,"on":True}
w=T._woman("idle",now,kind="somnarium",dev="som",st="hold",med={"strain":0.0,"tone":.8,"bone":1.0},hall="rest",held_h=20.0,world=False,moved_t=now-5000)
for w0 in (True,False):
  w["world"]=w0
  if not w0: w["body"]=None
  mv=A.allocate(T._snap(c,now,[w],[som("som",0),som("som2",4),shelf],needs={}),now,random.Random(1))
  print("in world" if w0 else "out of world",[(m.nid,m.dest,m.kind,m.why) for m in mv])

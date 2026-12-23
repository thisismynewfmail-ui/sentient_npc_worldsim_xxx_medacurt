import sys,os,random; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K
from sentient.hollow import economy as ECO, logistics as LG
b=K.Ctx("inmost",9).bed(mind=False); b.put("rested"); b.run(3); random.seed(1); bad=0
for t in range(20000):
    b.dev["tray"]={"lumen":0.0}
    for i in range(200):
        LG.put(b.hive,"lumen",random.uniform(1e-5,.03),b.dev)
    v=b.dev["tray"]["lumen"]
    if 1-1e-9<=v<1: bad+=1
    if t>2000: break
print("near-one trays",bad,"last",v)

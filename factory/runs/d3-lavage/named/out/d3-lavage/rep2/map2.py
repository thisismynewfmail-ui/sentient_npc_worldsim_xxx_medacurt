import os,sys
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import hive_gen2 as G
xs,y=range(-3,12),-14
h=G.build(77,"harvest","large")
for z in range(35,54): print(z," ".join("%4s"%(h.bid(x,y,z)) for x in xs),"|"," ".join("s" if h.standable(x,y,z) else "." for x in xs),"|"," ".join("R" if (x,y,z) in h.reserved else "." for x in xs),"| up"," ".join("%d"%sum(1 for q in range(1,4) if h.bid(x,y+q,z)) for x in xs),"| under"," ".join("%d"%(1 if h.bid(x,y-1,z) else 0) for x in xs))
p=G.build_hive2(77,"harvest","large")
import json
for k,v in p.items():
    for e in (v if isinstance(v,list) else v.values() if isinstance(v,dict) else []):
        s=json.dumps(e,default=str)
        if isinstance(e,dict):
            for key in ("a","stand","at","pos"):
                q=e.get(key)
                if isinstance(q,(list,tuple)) and len(q)==3 and all(isinstance(c,(int,float)) for c in q) and -3<=q[0]<=11 and 36<=q[2]<=53 and abs(q[1]+14)<4: print(k,e.get("kind"),e.get("id"),key,q)

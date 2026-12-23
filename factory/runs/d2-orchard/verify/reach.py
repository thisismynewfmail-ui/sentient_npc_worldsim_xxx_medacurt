# where a unit at the hive's stand is, in the model's own frame, and how far the service points are from it
import os,sys,math;sys.path.insert(0,os.getcwd())
from sentient.hollow import hive_gen2 as G2, dev_orchard as O
for size,doc in (("small","labor"),("medium","archive"),("large","harvest")):
    plan=G2.build_hive2(1234,doc,size)
    ds=[d for d in plan["devices"] if d["kind"]=="orchard"]+[a["spec"] for a in plan["alcoves"] if a.get("spec") and a["spec"].get("kind")=="orchard"]
    for d in ds:
        pts=[O.Orchard().body_at({"a":d["a"],"sc":d["sc"],"f":d["f"]},i)[0] for i in range(6)]
        cx=sum(p[0] for p in pts)/6; cz=sum(p[2] for p in pts)/6
        yaw=-(d["f"]%4)*math.pi/2; c,s=math.cos(yaw),math.sin(yaw)
        X,Z=d["stand"][0]+.5-cx,d["stand"][2]+.5-cz
        lx,lz=X*c-Z*s,X*s+Z*c
        ax,az=d["a"][0]+.5-cx,d["a"][2]+.5-cz
        print(size,"stand in the model's frame (%.2f, %.2f); to the cup (0.05,0.95) %.2f m, to the tap (0.05,0.75) %.2f m; anchor in frame (%.2f, %.2f)"%(lx,lz,math.hypot(lx-.05,lz-.95),math.hypot(lx-.05,lz-.75),ax*c-az*s,ax*s+az*c))

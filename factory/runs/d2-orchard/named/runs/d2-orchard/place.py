import os,sys;sys.path.insert(0,os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
from sentient.world import blocks as B
from sentient.hollow import devices
from sentient.hollow import dev_orchard as O
for size,doc in (("large","harvest"),("small","labor"),("medium","archive")):
    plan=G2.build_hive2(1234,doc,size)
    cells=G2.overlay(plan,present=(lambda s:not s["id"].startswith("grow:")),standins=True)
    w=W.World(plan["grid"],plan["columns"],plan["y_max"],overlay=cells)
    nm=lambda x,y,z:(lambda b:"?" if b is None else str(B.NAME[b] if hasattr(B,"NAME") else B.BLOCKS[b].name if hasattr(B,"BLOCKS") else b))(w.get(x,y,z))
    ds=[d for d in plan["devices"] if d["kind"]=="orchard"]+[a["spec"] for a in plan["alcoves"] if a.get("spec") and a["spec"].get("kind")=="orchard"]
    for d in ds:
        print(size,doc,{k:d.get(k) for k in("a","f","stand","hall","sc","ax","fp","parts")})
        a=d["a"];sc=d["sc"];cx=sum(c[0] for c in sc)/6;cz=sum(c[2] for c in sc)/6;y=a[1]
        for yy in range(y,y+7):
            print("y",yy-y); 
            for z in range(int(cz)-5,int(cz)+6): print("  "," ".join("%-11s"%nm(x,yy,z)[:11] for x in range(int(cx)-5,int(cx)+6)))
        k=O.Orchard()
        dev={"a":a,"sc":sc,"f":d.get("f",0)}
        try: print([k.body_at(dev,i) for i in range(6)])
        except Exception as e: print(e)
        break
    if size=="large": continue

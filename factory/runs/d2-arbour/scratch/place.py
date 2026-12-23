import os, sys
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
from sentient.world import blocks as B
seen=set()
for size in ("small","medium","large"):
    plan=G2.build_hive2(1234,"harvest",size)
    cells=G2.overlay(plan, present=lambda s: True, standins=True)
    w=W.World(plan["grid"],plan["columns"],plan["y_max"],overlay=cells)
    nm=lambda x,y,z:(lambda b:"?" if b is None else (B.NAME[b] if hasattr(B,"NAME") else str(b)))(w.get(x,y,z))
    ds=[d for d in plan["devices"] if d["kind"]=="arbour"]+[a["spec"] for a in plan["alcoves"] if a.get("spec") and a["spec"].get("kind")=="arbour"]
    print("==",size,len(ds))
    for d in ds[:3]:
        a=d["a"]; print(a,{k:v for k,v in d.items() if k!="a"})
        for y in range(-1,5):
            print(" y",y)
            for dz in range(1,-4,-1): print("   z%+d "%dz, " ".join("%-14s"%nm(a[0]+dx,a[1]+y,a[2]+dz)[:14] for dx in range(-2,4)))
        break

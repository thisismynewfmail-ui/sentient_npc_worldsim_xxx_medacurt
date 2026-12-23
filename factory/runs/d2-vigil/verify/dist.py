import sys,math
sys.path.insert(0,'.')
from sentient.hollow import hive_gen2 as G
for size in ("small","medium","large"):
    p=G.build_hive2(7,"archive",size)
    D=p["devices"]; V=[d for d in D if d["kind"]=="vigil"]
    print(size,len(V),[d["hall"] for d in V if d["hall"].startswith("throat")], sorted({d["hall"] for d in V}), 'pad',p.get('pad'))
    for v in V:
        near=[]
        for q in p["pens"]:
            m=min(math.dist(c,v["a"]) for c in q["cells"])
            if m<15.5 : near.append((q["id"],round(m,1)))
        for d in D:
            if d["kind"]=="stand" and math.dist(d["a"],v["a"])<15.5: near.append((d["id"],round(math.dist(d["a"],v["a"]),1)))
        pad=p.get("pad")
        if v["deck"]==0: print("  ",v["id"],v["a"],"near",near,"pad",pad)
        elif near: print("  ",v["id"],v["a"],"near",near)

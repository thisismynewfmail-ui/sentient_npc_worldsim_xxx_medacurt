import os,sys,json,math,collections; sys.path.insert(0,os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
P=json.load(open(sys.argv[1])); plan=G2.build_hive2(1234,'harvest','medium')
cells=G2.overlay(plan,present=(lambda s:not s["id"].startswith("grow:")),standins=True); w=W.World(plan["grid"],plan["columns"],plan["y_max"],overlay=cells)
for d in plan["devices"]:
    if d["kind"]!="censer": continue
    a=d["a"]; hit=collections.Counter(); ex={}
    for t,x,y,z in P[d["hall"]]:
        q=(math.floor(a[0]+x),math.floor(a[1]+y),math.floor(a[2]+z))
        if q==tuple(a): continue
        b=w.get(*q)
        if b is None or b:
            fr=min(a[1]+y-q[1],q[1]+1-a[1]-y,a[0]+x-q[0],q[0]+1-a[0]-x,a[2]+z-q[2],q[2]+1-a[2]-z)
            hit[t,q]+=1; ex[t,q]=max(ex.get((t,q),0),round(fr,3))
    print(d["hall"],d["f"],[(k,n,ex[k]) for k,n in hit.items()])

# heights.py <T's data> <cx> <cz> <y0> <y1> <r max>: a round room's section: for bearings 0, 22.5, 45, 67.5 the open stretch of blocks (lowest..highest) at each half metre from its axis
import json, struct, sys, math
src=sys.argv[1]; cx,cz=float(sys.argv[2]),float(sys.argv[3]); y0,y1=int(sys.argv[4]),int(sys.argv[5]); R=float(sys.argv[6]); meta=json.load(open(src+"/meta.json")); reg=json.load(open(src+"/registry.json")); buf=open(src+"/chunks.bin","rb").read(); C={(c[0],c[1]):c[2] for c in meta["chunks"]}
solid={b["id"]: bool(b.get("solid",True)) and b["name"]!="air" for b in reg["blocks"]}; names={b["id"]:b["name"] for b in reg["blocks"]}; h=meta["hive"]
def at(x,y,z):
    X,Y,Z=h["x"]-30+math.floor(x), h["y"]+y, h["z"]-30+math.floor(z); off=C[(X>>4,Z>>4)]+20; i=(((X&15)<<4)|(Z&15))*128+Y
    return struct.unpack_from("<H",buf,off+i*2)[0]
for a in (0,22.5,45,67.5,90,180,270):
    s=[]
    r=0.25
    while r<R:
        x,z=cx+math.cos(math.radians(a))*r, cz+math.sin(math.radians(a))*r; top=None
        for y in range(y0,y1+1):
            n=names[at(x,y,z)]
            if n!="air" and not n.startswith(("hollow_bars","hdev","hollow_grate")): top=y; break
        s.append("%.1f:%s"%(r,"-" if top is None else top)); r+=0.5
    print("a %5.1f "%a," ".join(s))

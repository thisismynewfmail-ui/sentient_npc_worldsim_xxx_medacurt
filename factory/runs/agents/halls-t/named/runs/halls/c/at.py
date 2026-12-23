# at.py <T's data folder> x,y,z[:x1,y1,z1] ...: which blocks stand at local cells (medium harvest 1234, not turned)
import json, struct, sys
src=sys.argv[1]; meta=json.load(open(src+"/meta.json")); reg=json.load(open(src+"/registry.json")); buf=open(src+"/chunks.bin","rb").read(); C={(c[0],c[1]):c[2] for c in meta["chunks"]}
names={b["id"]:b["name"] for b in reg["blocks"]}; h=meta["hive"]
def at(x,y,z):
    X,Y,Z=h["x"]-30+x, h["y"]+y, h["z"]-30+z; off=C[(X>>4,Z>>4)]+20; i=(((X&15)<<4)|(Z&15))*128+Y
    return names[struct.unpack_from("<H",buf,off+i*2)[0]], buf[off+32768*2+i]
for a in sys.argv[2:]:
    p=[tuple(map(int,q.split(","))) for q in a.split(":")]; q=p[-1]; p=p[0]
    for y in range(p[1],q[1]+1):
        print("y",y); 
        for z in range(p[2],q[2]+1): print("  z",z," ".join("%s/%d"%at(x,y,z) for x in range(p[0],q[0]+1)))

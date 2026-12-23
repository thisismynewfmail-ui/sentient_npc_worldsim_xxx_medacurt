# plane.py <T's data folder> <y> <x0> <z0> <x1> <z1>: one level of blocks in local cells, a letter a block
import json, struct, sys
src=sys.argv[1]; y,x0,z0,x1,z1=map(int,sys.argv[2:7]); meta=json.load(open(src+"/meta.json")); reg=json.load(open(src+"/registry.json")); buf=open(src+"/chunks.bin","rb").read(); C={(c[0],c[1]):c[2] for c in meta["chunks"]}
names={b["id"]:b["name"] for b in reg["blocks"]}; h=meta["hive"]; L={}
def at(x,y,z):
    X,Y,Z=h["x"]-30+x, h["y"]+y, h["z"]-30+z; off=C[(X>>4,Z>>4)]+20; i=(((X&15)<<4)|(Z&15))*128+Y
    return names[struct.unpack_from("<H",buf,off+i*2)[0]]
K={"air":".","hollow_deck":"#","hollow_chitin":"X","hollow_bone":"B","hollow_grate":"g","hollow_bars":"|","hollow_lamp":"*"}; free=iter("abcdefhijklmnopqrstuvwyzACDEFGHIJKLMNOPQRSTUVWYZ0123456789")
print("     x "+"".join(str(abs(x)%10) for x in range(x0,x1+1)))
for z in range(z0,z1+1):
    s=""
    for x in range(x0,x1+1):
        n=at(x,y,z)
        if n not in K: K[n]=next(free)
        L[n]=K[n]; s+=K[n]
    print("z %4d %s"%(z,s))
print({v:k for k,v in L.items()})

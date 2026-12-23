import os, sys, collections
root=sys.argv[1]; sys.path.insert(0, os.path.join(root,"tests")); sys.path.insert(0, root)
v,size,doc=int(sys.argv[2]),sys.argv[3],sys.argv[4]
import test_hive_gen2 as TT
G2,B=TT.G2,TT.B
p=G2.build_hive2(1234,doc,size,variant=v)
g=G2.materialize(p,G2.overlay(p,present=lambda s: not s["id"].startswith("grow:"),standins=True,tanks=True))
np_=TT.not_parted(p,g)
print(len(np_), collections.Counter(c[2] for c in np_))
from sentient.hollow.hive2.graph import RoomIndex
rix=RoomIndex(p["rooms"])
by=collections.Counter()
for x,z,up in np_:
    y=TT.HB.FEET[up]; yl=TT.HB.FEET[up+1]
    names=[k for k,r in p["rooms"].items() if r["box"][0]-1<=x<=r["box"][3]+1 and r["box"][2]-1<=z<=r["box"][5]+1 and r["deck"] in (up,up+1)]
    col=[(yy, "-" if g.get(x,yy,z) is None else B.block_name(g.get(x,yy,z)) if g.get(x,yy,z) else "air") for yy in range(y-5,y+2)]
    by[(tuple(sorted(names)), tuple(n for _,n in col))]+=1
for k,n in by.most_common(12): print(n,k)
print(np_[:10])

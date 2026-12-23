from pr import *
s,wid=sys.argv[1:3]
h=mk(load(s)[0]); W.place(h); w=next(w for w in h.ways if w['id']==wid); P=WP.fillet(w['pts'],w['loop'])
import itertools
sp=h.way_space
fs=[f for f in W.prove(sp,w)+W.prove_rock(sp,w)]
for f in fs:
    p=WP.at(P,f[1]%w['len']); q=[(x,y,z) for x in range(int(p[0])-1,int(p[0])+2) for y in range(math.floor(p[1])-2,math.floor(p[1])+2) for z in range(int(p[2])-1,int(p[2])+2) if not sp.solid(x,y,z)]
    print(f,[round(v,1) for v in p[:3]],q[:4],[r for r,b in h.rooms.items() if q and b['box'][0]<=q[0][0]<=b['box'][3] and b['box'][1]<=q[0][1]<=b['box'][4] and b['box'][2]<=q[0][2]<=b['box'][5]])

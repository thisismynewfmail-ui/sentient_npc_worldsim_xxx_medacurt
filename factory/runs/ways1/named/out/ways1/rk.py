"""rk.py size variant way: rock stretches; first solid cells touched in each, bearing, r, bend"""
from vp import *
from sentient.hollow.hive2 import common as C
from sentient.world import blocks as B
s,d=sys.argv[1].split(':') if ':' in sys.argv[1] else (sys.argv[1],'harvest')
h=pickle.load(open('%s/%s_%s_%s.pkl'%(O,s,d,sys.argv[2]),'rb')); W.place(h); sp=h.way_space
print(h.var.d2,h.var.d3,h.var.forms, h.var.sector)
for w in h.ways:
    if sys.argv[3] not in w['id']: continue
    P=WP.fillet(w['pts'],w['loop']); env=W.env_of(w); print(w['id'],w['rock'],[(q['s'],q['p'],q['n']) for q in w['hatch']])
    for a,b in w['rock']:
        for q in (a+.1,(a+b)/2,b-.1):
            p=WP.at(P,q%P['len']); dx,dz=p[0]-30,p[2]-30; be=math.degrees(math.atan2(dz,dx))%360
            L=[]
            for hw,lo,hi in env:
                for x in range(math.floor(p[0]-hw),math.floor(p[0]+hw)+1):
                    for z in range(math.floor(p[2]-hw),math.floor(p[2]+hw)+1):
                        for y in range(math.floor(p[1]+lo+1e-6),math.ceil(p[1]+hi-1e-6)):
                            if sp.solid(x,y,z): v=h.g.get(x,y,z); L.append((x,y,z,v))
            print('   s%.1f'%q,[round(c,2) for c in p[:3]],'bear %.1f r %.2f bend %.2f'%(be,math.hypot(dx,dz),C.bend(h,w['deck'],be)),len(L),L[:3])

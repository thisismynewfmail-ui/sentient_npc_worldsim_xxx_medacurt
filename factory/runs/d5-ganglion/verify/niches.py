"""Which side of every real Ganglion is rock (blueprint of build_hive2)?  model +x = DIRS[(f+1)&3]"""
import sys; sys.path.insert(0,'.')
from sentient.hollow import hive2 as H, hive_gen2 as G
D=[(0,-1),(1,0),(0,1),(-1,0)]
from sentient.hollow.hive2 import build as B
grab=[]
o=B.Hive2.dev if hasattr(B,'Hive2') else None
cls=[c for c in vars(B).values() if isinstance(c,type) and hasattr(c,'carve_spans')][0]
hs=[];i0=cls.__init__
def init(s,*a,**k): i0(s,*a,**k); hs.append(s)
cls.__init__=init
od=cls.dev
def dev(s,kind,at,f,stand,room,*a,**k):
    if kind=='ganglion': grab.append((at,f,stand,room,k.get('built')))
    return od(s,kind,at,f,stand,room,*a,**k)
cls.dev=dev
for size,doc in (('small','harvest'),('medium','harvest'),('large','choir')):
    grab.clear(); G.build(5,doc,size); h=hs[-1]
    for (x,y,z),f,st,room,built in grab:
        def c(d,dy): return h.g.get(x+d[0],y+dy,z+d[1])
        r,l,b=D[(f+1)&3],D[(f+3)&3],D[(f+2)&3]
        print(size,room,'built' if built else '-', 'f',f,'| +x',[c(r,k) for k in (0,1,2)],'-x',[c(l,k) for k in (0,1,2)],'back',[c(b,k) for k in (0,1,2)],'behind the open cell',[h.g.get(x+q[0]+b[0],y+k,z+q[1]+b[1]) for q in (r,l) for k in (1,2)],'front',c(D[f],1),'roof',h.g.get(x,y+3,z))

from vp import *
from sentient.hollow.hive2 import ways as W
for v,wid in ((5,'d2.ring'),(10,'d2.ring'),(12,'d2.ring'),(13,'d2.ring'),(15,'d2.ring'),(4,'d3.ring'),(11,'d3.ring')):
    h=pickle.load(open('%s/small_harvest_%d.pkl'%(O,v),'rb')); W.TRIAL=None; W.place(h); sp=h.way_space
    print(v,wid,h.var.sector,h.form('meander'))
    for e in (0.4,0.7,1.0,1.4):
      W.TRIE=e
      for off in [3,3.5,4,4.5,5,5.5,6,6.5,7,7.5,8,9,10]:
        W.TRIAL=off
        try: H=[q for q in W._halls(h) if q[0]==wid][0]
        except Exception as x: print(off,x); continue
        pts=[[round(a,3) for a in p] for p in H[4]]; P=WP.fillet(pts,True)
        w={'id':wid,'m':'rack','loop':True,'pts':pts,'len':P['len'],'rock':[],'k':.9}
        w['rock']=W.bore(sp,w,P); w['hatch']=W.hatches(sp,w,P)
        c=collections.Counter((r,round(q/6)*6 ) for r,q,x in W.prove(sp,w,P)+W.prove_rock(sp,w,P))
        print('  e',e,off,dict(c))

import sys; sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1')
from pr import *
for a in sys.argv[1].split(','):
    s,_,d=a.partition(':')
    h=G2.build(1234,d or 'harvest',s); p=G2._assemble(h,h.reach,True,0); p['_reach']=h.reach; p['_yard']=h.yard
    pickle.dump(p,open('%s/%s_%s.pkl'%(O,s,d or 'harvest'),'wb'),4)
    run(p, sys.argv[2] if len(sys.argv)>2 else None)

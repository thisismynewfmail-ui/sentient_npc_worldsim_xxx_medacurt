import sys,pickle,time
R='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1'; sys.path.insert(0,R)
O='/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1/v'
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import ways as W
import os; os.makedirs(O,exist_ok=True)
W.place=lambda h:(setattr(h,'ways',[]),setattr(h,'way_space',None))
s,d=sys.argv[1].split(':'); vs=range(16) if len(sys.argv)<3 else map(int,sys.argv[2].split(','))
sys.setrecursionlimit(100000)
for v in vs:
    h=G2.build(1234,d,s,variant=v); h.world=h.edges=None; h.way_space=None
    pickle.dump(h,open('%s/%s_%s_%d.pkl'%(O,s,d,v),'wb'),4)
    print(s,d,v,len(h.reach),h.yard['door'],flush=True)

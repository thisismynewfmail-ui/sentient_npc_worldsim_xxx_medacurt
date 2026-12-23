import sys
sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1')
from sentient.hollow import hive_gen2 as G2
from sentient.world import blocks as B
C={0:'.',None:' ',B.HOLLOW_LAMP:'*',B.HOLLOW_BARS:'|',B.HOLLOW_STAIRS:'/',B.HOLLOW_GRATE:'+',B.HOLLOW_DECK:'=',B.HOLLOW_VEIN:',',B.HOLLOW_BONE:'B',B.HOLLOW_CONDUIT:'o',B.HOLLOW_DOOR:'D',B.HOLLOW_RESIN:'%'}
h=G2.build(1234,'harvest',sys.argv[1]); g=h.g
for y in map(int,sys.argv[2].split(',')):
    print('y',y); print('    '+''.join(str(x%10) for x in range(50,84)))
    for z in range(43,83): print('%3d '%z+''.join(C.get(g.get(x,y,z),'#') for x in range(50,84)))

import sys
sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1'); sys.path.insert(0,sys.path[0]+'/tests')
from sentient.hollow import hive_gen2 as G2
import test_hive_gen2 as TG
from sentient.hollow.hive2 import walk as HW
for s in sys.argv[1].split(','):
    a=s.split(':'); d=a[1] if len(a)>1 else 'harvest'
    h=G2.build(1234,d,a[0]); p=G2._assemble(h,h.reach,True,0)
    print(s,p['extent'],p['radius'],h.yard,{k:sum(1 for c in h.reach if (h.yard['box'][0]<=c[0] and h.yard['box'][1]<=c[2] and c[1]==k)) for k in(-36,-25)})
    TG.FAILS.clear(); TG.EXAMPLES.clear()
    TG.check_extent(p,s)
    cells=G2.overlay(p,tanks=True)
    g=G2.materialize(p,cells)
    w=HW.World(g,p['columns'],p['y_max'])
    TG.check_lining(g,w,p,s,'today'); TG.walk_plan(p,s,'today',w,g,cells); TG.check_escape(p,w,g,s)
    for k,n in TG.FAILS.items(): print('  FAIL',k,n,TG.EXAMPLES[k])

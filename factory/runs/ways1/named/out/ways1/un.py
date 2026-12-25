import sys; sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1')
from sentient.hollow import hive_gen2 as G2, ways_path as WP
from sentient.hollow.hive2 import ways as W
import math
s,v=sys.argv[1],int(sys.argv[2])
h=G2.build(1234,sys.argv[3] if len(sys.argv)>3 else 'harvest',s,variant=v)
served={t['dev'] for w in h.ways for t in w['st']}; halls={d['hall'] for d in h.devices if d['id'] in served}
for w in h.ways:
    if '.ring' in w['id']: print(w['id'],w['wheels'])
for d in h.devices:
    mk,eat=W.goods_of(d['kind'])
    if (mk or eat) and d.get('hall') in halls and d['id'] not in served:
        f=h.frame(d['hall']); print(d['id'],d['hall'],'own',f.own(d['a'][0],d['a'][2]),d['a'][1],mk,eat, h.form('sanguine'), 'deck',d['deck'])

import sys,json,collections
sys.path[:0]=['tools','tests']
import hollow_economy as E
from sentient.hollow import alloc as AL, economy as ECO, background as BG, cantor as CT
C=collections.Counter(); show={}
real=AL.allocate
def al(snap,now=None,rng=None,D=None):
    if D is None: D=AL._Decision(snap,now,rng)
    mv=real(snap,now,rng,D=D); day=int(D.now/1200)
    if day in (13,16,18,22) and day not in show:
        show[day]=1
        need=AL.need_vector(D.levels); w=AL.wants(need,snap)
        print('DAY',day,'cands',len(snap['cands']),'st',collections.Counter(c.get('st') for c in snap['cands']),'movers',snap.get('movers'),'tagged',D.tagged,'moves',len(mv))
        print('  power need',{k:v for k,v in need.items() if k in('power','lumen')},'wants',{k:round(v,3) for k,v in w.items() if v>.01})
        print('  free dynamo',D.free.get('dynamo'),'greedy',D.plan.kinds['dynamo'].greedy,'levels',{k:v for k,v in D.levels.items() if k in('power','bank','gen')})
        print('  sample',{k:v for k,v in snap['cands'][0].items() if k!='sm'} if snap['cands'] else None)
        print('  snap keys',list(snap))
    return mv
AL.allocate=al
r=E.run_cell('large','labor',3,24.0,wide=False,keep=True)
w=r['_run'].w; h=w.hive
for d in h['devices'].values():
    if d['kind']=='dynamo': print({k:v for k,v in d.items() if k not in('st',)}, 'usable',ECO.usable(d),'st',d.get('st'))
print('alarm',h.get('alarm'),'orders',len(h.get('orders') or ()),'moves',len(h.get('moves') or ()),'cantor',str(h['eco'].get('cantor'))[:600]); print('power',h['eco']['power'])
print(BG.io_moves(w.H,h), BG.queued(h)); print(r['errors'])
u=collections.Counter((w.s.npcs.index[x].get('hcaste'),w.s.npcs.index[x].get('alive')) for x in h['units']);print(u)

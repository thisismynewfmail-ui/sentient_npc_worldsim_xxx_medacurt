from pr import *
sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1/tests')
import test_hollow_ways as T, collections
for a in ('small','medium','large'):
    p,sp=load(a); h=mk(p); W.place(h); p['ways']=h.ways
    ix=sp.rix
    T.FAILS.clear(); T.EXAMPLES.clear(); fails=set()
    T.check=lambda c,k,w='':(c or fails.add((k,w)),c)[1]
    T.check_methods(W,sp,p,a); T.check_stations(W,p,a)
    for f in sorted(fails): 
        r=f[1].split(' ')[1]; print(f, p['rooms'].get(r,{}).get('kind'))
    for w in h.ways:
        if w['id']in('d1.wards','d3.post.gel'):
            q=WP.fillet(w['pts'],w['loop']); print(w['id'],w['rock'],w['len'],[ (round(i*.5,1),ix.room_of(tuple(int(math.floor(v)) for v in WP.at(q,i*.5)[:3]))) for i in range(int(q['len']*2)) if not W.in_rock(w,i*.5,q['len'])][:12] if w['m']=='post' else '')
print(p['rooms']['bell_well'],p['rooms']['shelf_n'],p['rooms']['shelf_s'])

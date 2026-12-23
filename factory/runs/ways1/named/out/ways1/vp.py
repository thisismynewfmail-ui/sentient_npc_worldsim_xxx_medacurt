import sys,pickle,time,collections,math
R='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1'; sys.path.insert(0,R)
O='/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1/v'
from sentient.hollow import ways_path as WP
from sentient.hollow.hive2 import ways as W
import os
def go(s,d,v,only=None,rep=None):
    h=pickle.load(open('%s/%s_%s_%d.pkl'%(O,s,d,v),'rb'))
    t=time.process_time(); W.place(h); t=time.process_time()-t
    n=0
    for w in h.ways:
        if only and only not in w['id']: continue
        c=collections.OrderedDict()
        for r,q,x in W.prove(h.way_space,w)+W.prove_rock(h.way_space,w): c.setdefault((r,str(x) if r in('body','tube') else ''),[]).append((q,x))
        P=WP.fillet(w['pts'],w['loop'])
        for k,l in c.items():
            n+=1; p=WP.at(P,l[0][0]%P['len']); q=WP.at(P,l[-1][0]%P['len'])
            print('  %s %s v%d %-14s %s x%d s%.1f..%.1f %s..%s %s'%(s,d,v,w['id'],k,len(l),l[0][0],l[-1][0],[round(a,1) for a in p[:3]],[round(a,1) for a in q[:3]],l[0][1]))
    seen=collections.Counter((a[0],a[2]) for a in W.prove_apart(h.ways))
    for k,m in seen.items(): n+=1; print('  %s %s v%d MEET %s x%d'%(s,d,v,k,m))
    print('%s %s v%-2d %d ways %d racks %.2fs faults %d'%(s,d,v,len(h.ways),sum(w['slots'] for w in h.ways if w['m']=='rack'),t,n),flush=True)
    return h
if __name__=='__main__':
    for sd in sys.argv[1].split(','):
        s,_,d=sd.partition(':')
        for v in (range(16) if len(sys.argv)<3 or sys.argv[2]=='all' else map(int,sys.argv[2].split(','))): go(s,d or 'harvest',v,sys.argv[3] if len(sys.argv)>3 else None)

import sys, pickle, time
sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next')
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2.grid import UNDEF
from sentient.hollow.hive2 import table as T
out={}
import resource
for size,doc in (('large','labor'),('large','harvest'),('medium','harvest'),('small','harvest')):
    U={}; per={}; ts=[]
    for v in range(16):
        t=time.time(); p=G2.build_hive2(99,doc,size,variant=v); ts.append(time.time()-t)
        g=p['grid']; per[v]=p['extent']
        for i in range(g.nx):
            for k in range(g.nz):
                b=(i*g.nz+k)*g.ny; c=g.ids[b:b+g.ny]
                m=0
                if c.count(UNDEF)!=g.ny:
                    for j in range(g.ny):
                        if c[j]!=UNDEF: m|=1<<j
                if m: U.setdefault((g.x0+i,g.z0+k),[0]*16)[v]=m
        if v==1:
            print(size,doc,'cells',p['stats'],'rooms',len(p['rooms']),'dev',len(p['devices']),'alc',len(p['alcoves']),'seg',len(p['segments']),'port',len(p['portals']),'cap',p['capacity'],'box',p['box'],flush=True)
    print(size,doc,'build s min/mean/max',round(min(ts),2),round(sum(ts)/16,2),round(max(ts),2),'ext',sorted(set(map(tuple,per.values()))),flush=True)
    out[(size,doc)]=U
print('rss MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
pickle.dump(out,open('/tmp/claude-0/s/700943689241/scratchpad/factory/design/book2/work_space/s/occ.pkl','wb'))

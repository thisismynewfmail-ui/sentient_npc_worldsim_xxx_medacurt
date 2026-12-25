import sys, json, math, random, time
sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next')
from sentient.world import genesis as G
from sentient.hollow import site as S, hive_gen2 as G2
seed=int(sys.argv[1]); size=int(sys.argv[2]); out=sys.argv[3]; tmax=float(sys.argv[4])
wm,hist,dt=G.create_world(seed,size)
print('world',seed,size,round(dt,1),'towns',len(hist.towns),flush=True)
class W:
    chunks={}
    def _chunk_path(self,a,b): return '/nonexistent/%d.%d'%(a,b)
class P: pos=[-9e6,0,-9e6]
class Ss: pass
s=Ss(); s.wm=wm; s.towns=hist.towns; s.world=W(); s.player=P()
S.FLOOR_MIN,S.FLOOR_MAX=0,250
b=G2.build_meta_and_cover(1235,'harvest','large')
base=tuple(b['extent']); cov=b['cover']
def ring(e, base, c):
    m=dict(cov)
    for x in range(e[0],e[2]+1,3):
        for z in range(e[1],e[3]+1,3):
            if not(base[0]<=x<=base[2] and base[1]<=z<=base[3]): m[(x,z)]=c
    return m
B=G2.EXTENT_BOX['large']
CF={'base':(B,cov),
    'ew32':((B[0]-32,B[1],B[2]+32,B[3]),None),
    'all32':((B[0]-32,B[1]-32,B[2]+32,B[3]+32),None)}
for k in ('ew32','all32'): CF[k]=(CF[k][0],ring(CF[k][0],B,-15))
towns=[t for t in hist.towns if not t.get('destroyed')]
random.Random(1).shuffle(towns)
res={k:[] for k in CF}; t0=time.time(); st={k:{} for k in CF}; ntry={k:0 for k in CF}
heights=[]
r=random.Random(5)
for _ in range(4000):
    x=r.randrange(size); z=r.randrange(size)
    h,bi,info=wm.column(x,z); heights.append((h,1 if info and info.get('water') is not None else 0))
nt=0
for t in towns:
    if time.time()-t0>tmax: break
    nt+=1
    for k,(e,cv) in CF.items():
        half=max(30-e[0],e[2]+1-30,30-e[1],e[3]+1-30)
        ok=[]
        for look in (1,2):
            for q in range(4):
                rng=random.Random((hash((t['x'],t['z']))&0xffff)*8+q+look*97)
                kw={} if look==1 else dict(near_min=S.NEAR_MIN*.8,near_max=S.NEAR_MAX*1.6,slope=13,town_pad=.7)
                c=S.run_iter(S.candidates2(s,t,rng,e,half,tries=55,keep=10**6,stats=st[k],**kw))
                for d in c[:6]:
                    w=S.run_iter(S.check2(s,d,e,cv))
                    if w is None: ok.append([d['y'],int(d['hidden'])])
                    else: st[k]['x_'+w]=st[k].get('x_'+w,0)+1
            if ok and look==1 and len(ok)>=3: break
        res[k].append(ok)
json.dump({'seed':seed,'size':size,'res':res,'stats':st,'heights':heights,'towns':nt},open(out,'w'))
print('towns done',nt,round(time.time()-t0,1),{k:sum(1 for o in v if o) for k,v in res.items()})

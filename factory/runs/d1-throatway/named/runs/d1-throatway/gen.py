# the generic rules of wp31r's interface.md section 5 for this kind, in stand-in form until tests/test_hollow_kind.py exists
import sys, copy; X='/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-throatway/tree'
sys.path[:0]=[X,X+'/tests']
import kinds, kinds.throatway as K
from sentient.hollow import devices as D, kindspec as KS, economy as ECO
from sentient.core import errors
seed=int((sys.argv[1:] or ['1'])[0]); c=kinds.Ctx('throatway',seed); k=c.k; sp=c.sp
rec={'n':0}; o=errors.report
def rep(*a,**kw): rec['n']+=1; print('ERR',a,kw); return o(*a,**kw)
errors.report=rep
b=c.bed(); c.check(set(k.st0(b.dev))==set(KS.SPECS['throatway']['st']),'U1 st keys')
# U2: an hour against a halted twin
b=c.bed(mind=False); h=b.put('rested'); t=b.twin(halted=True); ht=t.women[h.nid]
b.run(50); t.run(50)
if h.dev is None: print('she is out at',b.now-b.t0)
for f in ('energy','hunger','thirst','nausea','pain','blood','temp','spo2','stamina'):
    x,y=getattr(h.body,f,None),getattr(ht.body,f,None)
    if x is not None: c.near('U2 body.'+f,x,y,rel=0.01,tol=0.005)
c.check({k2:v for k2,v in h.med.items()}=={k2:v for k2,v in ht.med.items()},'U2 med untouched')
# U3 worst, two days at 20
b=c.bed(others=c.CARE); h=b.woman('worst'); b.try_put(h)
outs=0
g0=sum(D.GUARDED.values()) if hasattr(D.GUARDED,'values') else len(D.GUARDED)
for i in range(48):
    b.run(50,scale=20.0)
    if h.dev is None:
        outs+=1; r=b.try_put(h)
    if not h.alive: break
c.check(h.alive and h.body.nausea<=0.5,'U3 the worst woman lives two days (out %d times; nausea %.2f)'%(outs,h.body.nausea))
g1=sum(D.GUARDED.values()) if hasattr(D.GUARDED,'values') else len(D.GUARDED)
c.check(g0==g1,'U3 nothing guarded %s'%(dict(D.GUARDED)))
# U7 snap/vals keys in every phase
keys=set(); vk=set()
w=K.Net(c); her=w.put()
for i in range(60):
    w.bed.run(1.0)
    if her.dev is None: break
    s=w.bed.snap(her); keys.add(tuple(sorted(s))); vk.add(tuple(sorted(k.vals(w.bed.H,w.bed.hive,her.dev,0,her.n,her.sm))))
vk.add(tuple(sorted(k.vals(w.bed.H,w.bed.hive,w.bed.dev,None,None,None))))
c.check(len(keys)<=2,'U7 snap %s'%keys); c.check(len(vk)==1,'U7 vals the same keys')
# U8/U9 closed form
for off in (0,):
    a,b2=c.beds(2); ha,hb=a.put('rested',out=True),b2.put('rested',out=True)
    a.far(95,1); b2.far(95,95)
    pa,pb=a.dev['proc'],b2.dev['proc']
    0 and print('   ',pa,a.dev['occ'],a.io); 
    c.check(a.dev['st']==b2.dev['st'] and a.dev['occ']==b2.dev['occ'],'U8 st %s %s'%(a.dev['st'],b2.dev['st']))
    c.check((pa.get('trip') or {}).get('ph')==(pb.get('trip') or {}).get('ph'),'U8 phase')
    ta,tb=pa.get('trip') or {},pb.get('trip') or {}
    for f in ('t0','e'): 
        if ta.get(f) is not None: c.near('U8 trip.'+f,ta[f],tb[f],tol=0.01)
# every way out
for way in c.WAYS:
    b=c.bed(others=('berth',)); h=b.put('calm',out=way=='record') if way!='record' else b.put('calm'); b.run(9); d=b.dev
    b.let_out(h,way); b.run(3); c.check(h.nid not in d['occ'] and not (d.get('proc') or {}).get('trip'),'way out: '+way)
# modes
from collections import Counter
cnt=Counter(); wd=Counter()
for i in range(100):
    b=c.bed(); who=('rested','fresh','worst','angry','calm')[i%5]; h=b.put(who); 
    for _ in range(30):
        b.run(1.0); 
        if h.dev is None: break
        cnt[h.mode]+=1
print('modes',dict(cnt))
c.check(set(KS.SPECS['throatway']['mind']['modes'])<=set(cnt),'U-M every mode reached')
bad=[w for ok,w in c.results if not ok]; print(len(c.results),'checks',len(bad),'fail; errors',rec['n']); [print('  FAIL',x) for x in bad]

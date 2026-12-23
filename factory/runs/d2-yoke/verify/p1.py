import sys, copy, json, math, random
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1]+'/tests')
import kinds as KT
from kinds import *
import inspect
def ctx():
    return KT.Ctx('yoke', 5) if hasattr(KT,'Ctx') else None
C=ctx()
OFF=dict(carry=0.,rest=0.,defy=0.)
def pair(**kw):
    bed=C.bed(mind=False,**kw); a,b=bed.fill('rested')
    for x in(a,b): x.set(tone=1.0); x.pin(**OFF)
    bed.run(2.0); return bed,a,b
def errs(): 
    try: return errors.recent() if hasattr(errors,'recent') else [ (k,v) for k,v in list(getattr(errors,'_seen',{}).items())]
    except Exception as e: return repr(e)
print('== P1 far, A past her session 2h in, B has 8h; work 8h')
for steps in (1,4,400):
    bed,a,b=pair()
    bed.leave(a); bed.leave(b)
    t=bed.now
    a.sm['taken']['end_t']=t+2*GH; b.sm['taken']['end_t']=t+7.9*GH
    s0=(a.med['strain'],b.med['strain'])
    # block the bound release: a move is under way
    bed.hive.setdefault('moves',[]).append({'id':a.nid,'eta':1e18})
    bed.far(6*GH,steps=steps)
    print(steps,'dA %.4f dB %.4f'%(a.med['strain']-s0[0],b.med['strain']-s0[1]),'occ',bed.dev['occ'],'st',bed.dev['st'],bed.k._going(bed.dev,bed.now), 'eco water', ECO.made(bed.H,bed.hive,bed.dev,'water',1.0))
print('== P1b in world, A past end')
bed,a,b=pair()
a.ah['end_t']=bed.now+1; b.ah['end_t']=bed.now+400
a.sm['taken']['end_t']=a.ah['end_t']
s0=(a.med['strain'],b.med['strain']); bed.run(20)
print('dA %.4f dB %.4f'%(a.med['strain']-s0[0],b.med['strain']-s0[1]),bed.dev['occ'],bed.dev['st'],bed.k._going(bed.dev,bed.now),a.ah and {k:a.ah.get(k) for k in('ease','sdone')})
print('== P2 one in the world one out, 1 vs many')
for ev in (1.0,25.0):
    bed,a,b=pair(); bed.leave(b)
    s0=(a.med['strain'],b.med['strain'],bed.made('water')); bed.run(3*GH,every=ev)
    print(ev,'%.4f %.4f %.3f'%(a.med['strain']-s0[0],b.med['strain']-s0[1],bed.made('water')-s0[2]),'en',a.body.energy)
print('== P3 energy near and far, 6h')
bed,a,b=pair(); e0=a.body.energy; bed.run(6*GH); print('near',e0,a.body.energy,a.med['strain'])
bed,a,b=pair(); e0=a.body.energy; bed.leave(a);bed.leave(b); bed.run(6*GH,every=50.); 
from sentient.hollow import background as BGM
bed.come(a); bed.run(1.0); print('far',e0,a.body.energy,a.med['strain'])
print('== P3b level locked far')
print(C and [x for x in dir(bed.k) if 0])

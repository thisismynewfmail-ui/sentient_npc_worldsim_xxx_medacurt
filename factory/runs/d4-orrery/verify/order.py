import sys, os, json; sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),'tests')]
import kinds as K
ctx=K.Ctx('orrery',1); bed=ctx.bed(); her=bed.put('rested'); bed.run(20); bed.tray('haem',1.99)
bed.dev['st']['fl']=1
D=bed.H.devices; log=[]
for nm in ('touch','push','_push','broadcast_state'):
    if hasattr(D,nm):
        f=getattr(D,nm); setattr(D,nm,(lambda f,nm:lambda *a,**k:(log.append((bed.now,nm,bed.dev['st'].get('fl'))),f(*a,**k))[1])(f,nm))
app=bed.H.s.app
for nm in ('broadcast','broadcast_near','send_near'):
    if hasattr(app,nm):
        g=getattr(app,nm); setattr(app,nm,(lambda g,nm:lambda *a,**k:(log.append((bed.now,nm,[x.get('kind') or x.get('t') for x in a if isinstance(x,dict)],bed.dev['st'].get('fl'))),g(*a,**k))[1])(g,nm))
bed.run(8)
for l in log[:12]: print(l)
print([type(x).__name__ for x in bed.sent][:3], len(bed.sent)); print(str(bed.sent[-3:])[:500])

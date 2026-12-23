import sys; sys.path[:0]=['tests','.']; sys.dont_write_bytecode=True
import kinds as K
from sentient.hollow import devices as D
k=D.KINDS['mirrorhands']
print('exertion attr',getattr(k,'exertion',None))
for ex in (.08,.1,.12):
    for scale in (5,40,200):
        for who in ('rested','worst'):
            ctx=K.Ctx('mirrorhands',9); 
            type(k).exertion=ex
            try: k.exertion=ex
            except Exception: pass
            bed=ctx.bed(others=ctx.CARE); her=bed.put(who); mx=0
            for i in range(max(1,int(150/scale))):
                bed.run(scale,scale=scale)
                if her.n is not None and her.held: mx=max(mx,max((v for a,v in vars(her.body).items() if 'temp' in a and isinstance(v,(int,float))),default=0))
            print(ex,scale,who,'max temp',round(mx,2),'held',her.held)

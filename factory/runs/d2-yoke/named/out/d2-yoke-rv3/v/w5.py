from lib import *
def go(steps,mut=False):
    bed,a,b=pair(); bed.act('dial',arg=['bias',.4])
    for x in(a,b): x.set(energy=.4); x.unpin(); x.ah['end_t']=x.sm['taken']['end_t']=bed.now+20*GH
    bed.run(1.0); bed.leave(a); bed.leave(b); tot=0
    occ=[{'med':a.med},{'med':b.med}]
    for i in range(steps):
        bed.far(7.5*GH/steps)
        if mut: bed.dev['proc']['em']=bed.dev['proc']['e']
        tot+=8*7.5/steps*bed.k.eco_units(bed.hive,bed.dev,'water',occ)
    return tot
print('units x hours: 1 step %.4f, 400 steps %.4f; mutant 1 step %.4f'%(go(1),go(400),go(1,True)))

import sys, collections
sys.path[:0]=['tools','tests']
import hollow_economy as E
import sentient.hollow as HL
from sentient.hollow import manager as M
C=collections.Counter()
real=E.Meter.beat
def beat(self,*a):
    w=self.w
    if int(w.now()/E.GH)%24==0:
        ix=w.s.npcs.index
        ppl=[n for n,s in ix.items() if not s.get('taken')]
        C['free']+=len(ppl); C['takeable']+=sum(1 for n in ppl if HL.takeable(ix[n]) if True)
        C['undressed']+=sum(1 for n in ppl if HL.undressed(ix[n]))
    return real(self,*a)
E.Meter.beat=beat
for sz,do in (('large','labor'),('medium','harvest'),('small','harvest')):
    C.clear(); r=E.run_cell(sz,do,3,15)
    print(sz,do,dict(C),r['missions'],r['women0'],r['women'])
    for e in r['events'][-12:]: print('   ',e[:150])

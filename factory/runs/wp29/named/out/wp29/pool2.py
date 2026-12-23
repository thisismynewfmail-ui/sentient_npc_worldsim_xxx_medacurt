import sys, collections
sys.path[:0]=['tools','tests']
import hollow_economy as E
import sentient.hollow as HL
C=collections.Counter(); ends={}
real=E.Meter.beat
def beat(self,*a):
    w=self.w
    if int(w.now()/E.GH)%24==0:
        for n,s in w.s.npcs.index.items():
            if not s.get('taken') and HL.takeable(s): C[HL.takeable_id(w.s.npcs,n)]+=1
    for m in w.hive.get('missions') or (): ends[m.get('id')]=dict(m,_gh=round(w.now()/E.GH,1))
    return real(self,*a)
E.Meter.beat=beat
r=E.run_cell('large','labor',3,15)
print('takeable by id',dict(C),r['missions'])
for m in ends.values(): print({k:(v if len(str(v))<60 else str(v)[:60]) for k,v in m.items()})

# who holds what strain, where, as the hive goes dark (WP-30's loop, large labour, seed 3)
import sys
sys.path[:0]=['tools','tests']
import hollow_economy as E
from sentient.hollow import kindspec as KS, economy as ECO
rows=[]
real=E.Meter.beat
def beat(self,*a):
    r=real(self,*a); w=self.w; gh=w.now()/E.GH
    if int(round(gh))%48==0:
        by={}
        for n in w.hive['captives']:
            sm=w.s.npcs.index[n]; k=(w.hive['devices'].get((sm.get('taken') or {}).get('dev')) or {}).get('kind') or (sm.get('taken') or {}).get('stage')
            by.setdefault(k,[]).append(float((sm.get('med') or {}).get('strain',0)))
        ch=w.hive['eco'].get('fb')
        print('day %2d bank %s '%(gh/24,[round(b,2) for b in w.hive['eco']['power']['bank']]),' '.join('%s:%d(%.2f-%.2f)'%(k,len(v),min(v),max(v)) for k,v in sorted(by.items(),key=lambda x:str(x[0]))),flush=True)
    return r
E.Meter.beat=beat
r=E.run_cell('large','labor',3,30.0,wide=False)
print('strain rates of the live kinds:',{k:(KS.field(k,'med',2) or {}).get('strain') for k in KS.live_kinds() if (KS.field(k,'med',2) or {}).get('strain')})
print('treat strain:',[k for k in KS.live_kinds() if 'strain' in str(KS.field(k,'recovery',2))], {k:KS.field(k,'recovery',2) for k in KS.live_kinds() if KS.field(k,'recovery',2)})
print({k:e for k,e in r['empty'].items()} )

# 30 days, large and small, labor and harvest: as it is | clot-silk and bloom kept at their founding value (the parts a Wright mends with)
import sys
sys.path[:0]=['tools','tests']
import hollow_economy as E
from sentient.hollow import economy as ECO
real=E.Meter.beat; on=[0]
def beat(self,*a):
    r=real(self,*a)
    if on[0]:
        st=self.w.hive['eco']['stock']
        for k in ('clotsilk','bloom'): st[k]=max(st.get(k,0.0),ECO.STOCK0[k])
    return r
E.Meter.beat=beat
for s in ('small','medium','large'):
  for d in ('labor','harvest'):
    for on[0] in (0,1):
        r=E.run_cell(s,d,3,30.0,wide=False); ck={e['key']:e for e in r['checks']}
        print(s,d,'parts kept' if on[0] else 'as it is','| dark',ck['H5.dark']['value'],'from',ck['H5.dark'].get('first'),'rel',ck['H5.release']['value'],'bank',[round(r['means']['bank%d'%i][0],2) for i in (1,2,3)],'mend',ck['H12.mend']['value'],ck['H12.mend'].get('first'),'torn at the end',len(ck['H12.mend']['waiting']),'short*',[e['key'] for e in r['checks'] if e['decides'] and not e['pass']],flush=True)
        if s=='large' and d=='labor' and not on[0]: print(ck['H12.mend'].get('why'))

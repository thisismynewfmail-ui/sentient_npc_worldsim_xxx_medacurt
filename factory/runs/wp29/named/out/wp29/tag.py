import sys
sys.path[:0]=['tools','tests']
import hollow_economy as E
from sentient.hollow import alloc as AL, economy as ECO
last=[None]
real=E.Meter.beat
def beat(self,*a):
    r=real(self,*a); w=self.w; gh=w.now()/E.GH; sab=w.hive['eco'].get('sab') or {}
    if gh>=119 and int(gh)%6==0:
        print('gh %5.1f'%gh,{k:(round((v.get('until') or 0)/E.GH,1),v.get('eff')) for k,v in sab.items()},'torque %.2f sap %.2f'%(w.hive['eco']['line']['torque'],w.hive['eco']['line']['sap']),'stair',[(d.get('broken'),bool(d.get('fault')),d['st'].get('jam'),sum(1 for o in d['occ'] if o)) for d in w.hive['devices'].values() if d['kind']=='stepmill'],'clot',round(ECO.stock_of(w.hive,'clotsilk'),1),flush=True)
    return r
E.Meter.beat=beat
for sc in ('sabotage:stepmill:jam:5','sabotage:galley:relief:5'):
    print(sc); E.run_cell('small','labor',3,10.0,sc,live=E.WAVES[1][0],wide=False)

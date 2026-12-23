# the open findings: one thing changed at a time, 30 days, seed 3 (argv: the cells)
import sys, copy
cells=sys.argv[1:] ; sys.argv=sys.argv[:1]
sys.path[:0]=['tools','tests']
import hollow_economy as E
from sentient.hollow import kindspec as KS, growth as GR, cantor as CT, alloc as AL
def gate(p):
    for k in ('dynamo','loom'):
        v=copy.deepcopy(KS.SPECS[k]['v2']); v['entry']=[['med.strain','<',0.40] if c[0]=='med.strain' else c for c in v['entry']]
        SAVE.append((k,KS.SPECS[k]['v2'])); KS.SPECS[k]['v2']=v
def clot(p):
    real=GR.needs_of; can=lambda r: r=='core' or KS.kinds_making(r,2)
    p.set(GR,'needs_of',lambda job,dev=None:{r:n for r,n in real(job,dev).items() if can(r)})
def dose(p):
    real=CT._mission_need; p.set(CT,'_mission_need',lambda H,h,k: 1.0 if not KS.kinds_making('serum',2) else real(H,h,k))
V={'as it is':(), 'strain gate .40':(gate,), 'parts nobody makes not asked':(clot,), 'undosed while nobody makes serum':(dose,), 'all three':(gate,clot,dose)}
for c in cells:
    s,d=c.split(':')
    for name,fs in V.items():
        SAVE=[]
        with E.Patch() as p:
            for f in fs: f(p)
            E._PLANS.clear()
            try: r=E.run_cell(s,d,3,30.0,rule='wave',wide=False)
            finally:
                for k,v in SAVE: KS.SPECS[k]['v2']=v
        ck={e['key']:e for e in r['checks']}
        print('%-6s %-8s %-34s dark %-22s bank %s women %d>%d taken %d lapsed %d | mend %s spent-waits %s dyn %s loom %s | %s'%(s,d,name,ck['H5.dark']['value'],[round(r['means']['bank%d'%i][0],2) for i in (1,2,3)],r['women0'],r['women'],r['missions']['taken'],r['missions']['lapsed'],ck['H12.mend']['value'],ck['H8.wait']['value'],*[(r['empty'].get(k) or {}).get('gh') for k in ('dynamo','loom')],[e['key'] for e in r['checks'] if e['decides'] and not e['pass']]),flush=True)

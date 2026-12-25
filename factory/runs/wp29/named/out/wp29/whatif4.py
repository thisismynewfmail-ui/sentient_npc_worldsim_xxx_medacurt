# the open findings: one thing added at a time, 30 days, seed 3 (argv: size:doctrine ...)
import sys, copy
cells=sys.argv[1:]; sys.argv=sys.argv[:1]
sys.path[:0]=['tools','tests']
import hollow_economy as E
from sentient.hollow import kindspec as KS, growth as GR, cantor as CT, alloc as AL, economy as ECO
def gate(p):
    for k in ('dynamo','loom','yoke'):
        r=KS.SPECS[k]; ent=lambda e:[['med.strain','<',0.40] if c[0]=='med.strain' else c for c in e]
        SAVE.append((k,r.get('v2'),r['entry']))
        if r.get('v2',{}).get('entry'): r['v2']=dict(r['v2'],entry=ent(r['v2']['entry']))
        else: r['entry']=ent(r['entry'])
def clot(p):
    real=GR.needs_of; can=lambda r: r=='core' or KS.kinds_making(r,2)
    p.set(GR,'needs_of',lambda job,dev=None:{r:n for r,n in real(job,dev).items() if can(r)})
def dose(p):
    real=CT._mission_need; p.set(CT,'_mission_need',lambda H,h,k: 1.0 if not KS.kinds_making('serum',2) else real(H,h,k))
def tie(p): p.set(AL,'PAIR_TIE',0.0)
V=[('as it is',()),('strangers at the yoke',(tie,)),('+ parts nobody makes not asked',(tie,clot)),('+ strain gate .40',(tie,clot,gate)),('+ undosed while nobody makes serum',(tie,clot,gate,dose))]
for c in cells:
    s,d=c.split(':')
    for name,fs in V:
        SAVE=[]
        with E.Patch() as p:
            for f in fs: f(p)
            AL._PLANS.clear()
            try: r=E.run_cell(s,d,3,30.0,rule='full',wide=False)
            finally:
                for k,v,e in SAVE:
                    KS.SPECS[k]['entry']=e
                    if v is not None: KS.SPECS[k]['v2']=v
                AL._PLANS.clear()
        ck={e['key']:e for e in r['checks']}
        print('%-6s %-8s %-34s dark %s bank %s water %s debt %s women %d>%d taken %d lapsed %d mend %s empty gh dyn %s loom %s yoke %s'%(s,d,name,[round(x) for x in ck['H5.dark']['value']],[round(r['means']['bank%d'%i][0],2) for i in (1,2,3)],ck['H6.water']['value'],ck['H1.debt']['value'],r['women0'],r['women'],r['missions']['taken'],r['missions']['lapsed'],ck['H12.mend']['value'],*[(r['empty'].get(k) or {}).get('gh') for k in ('dynamo','loom','yoke')]),flush=True)

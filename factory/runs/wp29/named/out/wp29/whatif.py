# 10 days, seed 3: the game as it is | the known faults of an unwatched hive taken away (tests/test_hollow_balance.py)
import sys, contextlib
sys.path[:0]=['tools','tests']
sys.argv=sys.argv[:1]
import hollow_economy as E, test_hollow_balance as T
for s in E.SIZES:
    for d in ('labor','harvest'):
        for name,cm in (('as it is',contextlib.nullcontext),('without',T.without_the_faults)):
            with cm(): r=E.run_cell(s,d,3,10.0,rule='wave',wide=False)
            ck={e['key']:e for e in r['checks']}
            em={k:(e['gh'],max(e['why'],key=e['why'].get)) for k,e in list(r['empty'].items())[:3]}
            print(s,d,name,'| dark',ck['H5.dark']['value'],'rel',ck['H5.release']['value'],'bank avg',[round(r['means']['bank%d'%i][0],2) for i in (1,2,3)],'loose',ck['H12.loose']['value'],'| short*',[e['key'] for e in r['checks'] if e['decides'] and not e['pass']],em,flush=True)

import sys,cProfile,pstats,time
sys.path[:0]=['tools','tests']
import hollow_economy as E
def go():
    for s in E.SIZES:
        for d in ('labor','harvest'):
            r=E.run_cell(s,d,3,3.0,rule='short',wide=3)
            print(s,d,r['secs'],r['women0'])
c=time.process_time(); 
p=cProfile.Profile(); p.runcall(go)
st=pstats.Stats(p); st.sort_stats('cumtime').print_stats(60)
st.sort_stats('tottime').print_stats(30)

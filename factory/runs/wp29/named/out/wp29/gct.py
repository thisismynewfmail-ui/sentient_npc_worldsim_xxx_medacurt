import sys,time,gc
sys.path[:0]=['tools','tests']
import hollow_economy as E
E.run_cell('small','labor',3,0.3,rule='short')
def go():
    E._PLANS.clear(); c=time.process_time()
    for s,d in (('small','labor'),('medium','harvest')): E.run_cell(s,d,3,3.0,rule='short',wide=3)
    return time.process_time()-c
P=E.HS.Pace(4)
for i in range(4):
    for on in (1,0):
        P.ms.clear(); P.tick(10); (gc.enable if on else gc.disable)(); t=go(); gc.enable(); P.tick(10); print('gc',on,round(t,2),'quiet',round(t/P.slow(),2)); gc.collect()
import resource; print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')

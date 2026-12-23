import sys,time,cProfile,pstats
exec(open(__file__.replace('prof2','own')).read().split("m=importlib")[0])
from sentient.hollow import panel as P
c=K.Ctx("orchard",3); b=c.bed(); b.fill("drained"); b.run(20)
k=b.k; H=b.H
for tab in ("held","machine"):
    P.values(H,b.hive,b.dev,0,tab,H.devices)
    best=9
    for _ in range(5):
        t=time.process_time()
        for i in range(100): P.values(H,b.hive,b.dev,0,tab,H.devices)
        best=min(best,(time.process_time()-t)*10)
    print(tab,"ms",round(best,3))
p=cProfile.Profile();p.enable()
for i in range(300): P.values(H,b.hive,b.dev,0,"held",H.devices)
p.disable();pstats.Stats(p).sort_stats("tottime").print_stats(16)
pstats.Stats(p).sort_stats("cumtime").print_stats(24)

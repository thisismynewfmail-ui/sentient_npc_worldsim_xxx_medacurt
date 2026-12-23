exec(open(__file__.replace("prof","probe1")).read().split('print("--- P1 regrade')[0])
import time,cProfile,pstats
b=ctx().bed(others=("loom","dynamo","berth")); hs=b.fill("rested"); b.run(20.0)
t=time.process_time()
for i in range(300):
    for s in range(6): b.k.vals(b.H,b.hive,b.dev,s,hs[s].n,None)
print("six vals ms",(time.process_time()-t)/300*1e3)
p=cProfile.Profile(); p.enable()
for i in range(300):
    for s in range(6): b.k.vals(b.H,b.hive,b.dev,s,hs[s].n,None)
p.disable(); pstats.Stats(p).sort_stats("tottime").print_stats(7)

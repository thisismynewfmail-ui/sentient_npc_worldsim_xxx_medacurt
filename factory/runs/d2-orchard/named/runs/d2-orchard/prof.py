import sys,time,cProfile,pstats
exec(open(__file__.replace('prof','own')).read().split("m=importlib")[0])
c=K.Ctx("orchard",3); b=c.bed(); b.fill("drained"); b.run(20)
k=b.k; o=b.dev["occ"][0]; n=b.H.s.npcs.active[o]; sm=b.H.s.npcs.index[o]
t=time.perf_counter()
for i in range(500): k.vals(b.H,b.hive,b.dev,0,n,sm)
print("vals us",(time.perf_counter()-t)/500*1e6)
p=cProfile.Profile();p.enable()
for i in range(500): k.vals(b.H,b.hive,b.dev,0,n,sm)
p.disable();pstats.Stats(p).sort_stats("cumtime").print_stats(14)

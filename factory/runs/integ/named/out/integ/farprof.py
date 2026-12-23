import os, sys, random, time, cProfile, pstats
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.dont_write_bytecode=True
import test_hollow_background as T, hollowstand as HS
from sentient.hollow import beat2
T.register()
with HS.lives():
    H,hive,ids=T.large_hive(n=110); T.lived_in(H); x0,z0,x1,z1=hive["bounds"]; H.s.player.pos=[x1+400.,61.,(z0+z1)/2.]
    G=HS.clone(H); random.seed(6); hv=G.hives["h1"]
    pr=cProfile.Profile(time.thread_time)
    for i in range(44):
        G.s.clock.t+=20.; G.s.tick_n+=1
        if i>=4: pr.enable()
        beat2.run(G,hv,20.,G.now()); pr.disable()
st=pstats.Stats(pr); st.strip_dirs().sort_stats("cumtime").print_stats(45); st.sort_stats("tottime").print_stats(18)

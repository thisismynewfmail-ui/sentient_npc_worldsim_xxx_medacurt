import os, sys, random, gc, time, cProfile, pstats
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.dont_write_bytecode=True
import test_hollow_background as T, hollowstand as HS
from sentient.hollow import beat2, background as BG
T.register()
with HS.lives():
    H,hive,ids=T.large_hive(n=110)
    x0,z0,x1,z1=hive["bounds"]
    for name,p,b,dt,w,at in (("near",((x0+x1)/2.,hive["y"]-13.,(z0+z1)/2.),45,1.,30,44),("far",(x1+400.,61.,(z0+z1)/2.),19,20.,4,17),("remote",(x1+3000.,61.,(z0+z1)/2.),3,120.,2,1)):
        
        for rep in (0,1):
         G=HS.clone(H); random.seed(6); T.timed(G,G.hives["h1"],w,dt,p); G.s.player.pos=list(p)
         for i in range(b):
             G.s.clock.t+=dt; G.s.tick_n+=1
             if i==at and rep:
                pr=cProfile.Profile(time.thread_time); pr.enable()
             beat2.run(G,G.hives["h1"],dt,G.now())
             if i==at and rep:
                pr.disable(); print("=====",name,i); pstats.Stats(pr).sort_stats("tottime").print_stats(6); pstats.Stats(pr).print_callers("dumps|loads|deepcopy")

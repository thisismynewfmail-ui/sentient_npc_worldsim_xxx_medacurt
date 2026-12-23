import os, sys, random, cProfile, pstats
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.dont_write_bytecode=True
import test_hollow_background as T, hollowstand as HS
from sentient.hollow import beat2, background as BG
T.register()
with HS.lives():
    H,hive,ids=T.large_hive(n=110)
    x0,z0,x1,z1=hive["bounds"]
    for name,p,b,dt,w in (("near",((x0+x1)/2.,hive["y"]-13.,(z0+z1)/2.),120,1.,30),("far",(x1+400.,61.,(z0+z1)/2.),30,20.,4),("remote",(x1+3000.,61.,(z0+z1)/2.),12,120.,2)):
        rounds=[]
        with T.QuietHeap():
            for r in range(3):
                G=HS.clone(H); T.QuietHeap.still(); random.seed(6)
                T.timed(G,G.hives["h1"],w,dt,p); rounds.append(T.timed(G,G.hives["h1"],b,dt,p))
        q=T.least(rounds); print(name,"pace",[round(sum(r["pace"])/len(r["pace"]),2) for r in rounds]); print("  least",[round(x,1) for x in q("ms")]); 
        for r in rounds: print("  raw",[round(x,1) for x in r["ms"]][:40])
        # calls
        G=HS.clone(H); random.seed(6); T.timed(G,G.hives["h1"],w,dt,p); G.s.player.pos=list(p); out=[]
        for i in range(b):
            n=[0]
            def prof(f,e,a): 
                if e=="call": n[0]+=1
            G.s.clock.t+=dt; G.s.tick_n+=1
            sys.setprofile(prof); beat2.run(G,G.hives["h1"],dt,G.now()); sys.setprofile(None); out.append(round(n[0]/1000,1))
        print("  kcalls",out)

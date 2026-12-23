import os, sys, random, gc, time, cProfile, pstats
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.dont_write_bytecode=True
import builtins, traceback
import test_hollow_background as T, hollowstand as HS
from sentient.hollow import beat2, background as BG
T.register()
import importlib._bootstrap_external as BE
o=BE.SourceLoader.source_to_code
def stc(self,data,path,**k):
    print("COMPILE",path); print("".join(traceback.format_stack()[-9:-1])[-1500:]) if "sentient" in path else None
    return o(self,data,path,**k)
BE.SourceLoader.source_to_code=stc
with HS.lives():
    H,hive,ids=T.large_hive(n=110)
    x0,z0,x1,z1=hive["bounds"]
    for name,p,b,dt,w,at in (("far",(x1+400.,61.,(z0+z1)/2.),19,20.,4,17),("near",((x0+x1)/2.,hive["y"]-13.,(z0+z1)/2.),45,1.,30,44),("far",(x1+400.,61.,(z0+z1)/2.),19,20.,4,17),("remote",(x1+3000.,61.,(z0+z1)/2.),3,120.,2,1)):
        G=HS.clone(H); random.seed(6); T.timed(G,G.hives["h1"],w,dt,p); G.s.player.pos=list(p)
        for i in range(b):
            G.s.clock.t+=dt; G.s.tick_n+=1
            before=set(sys.modules); real=builtins.compile
            beat2.run(G,G.hives["h1"],dt,G.now())
            new=set(sys.modules)-before
            if new: print(name,i,"new modules",sorted(new)[:12])

import os, sys, random, time
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.dont_write_bytecode=True
import test_hollow_background as T, hollowstand as HS
from sentient.hollow import beat2, background as BG
T.register()
with HS.lives():
    H,hive,ids=T.large_hive(n=110)
    x0,z0,x1,z1=hive["bounds"]
    N=type(H.s.npcs); w=[0]; o=N._write
    def wr(self,*a,**k): w[0]+=1; return o(self,*a,**k)
    N._write=wr
    for name,p,b,dt in (("far",(x1+400.,61.,(z0+z1)/2.),90,20.),("remote",(x1+3000.,61.,(z0+z1)/2.),20,120.)):
        G=HS.clone(H); T.QuietHeap.still(); random.seed(6); G.s.player.pos=list(p); r=[];ms=[];held=[]
        for i in range(b):
            G.s.clock.t+=dt; G.s.tick_n+=1; w[0]=0; c=time.thread_time(); beat2.run(G,G.hives["h1"],dt,G.now()); ms.append(round(1000*(time.thread_time()-c)));r.append(w[0]); held.append(sum(x is not None for d in G.hives["h1"]["devices"].values() for x in d["occ"]) if isinstance(G.hives["h1"]["devices"],dict) else 0)
        print(name,"writes",r); print("  ms",ms); print("  held",held)
print("pace",HS.Pace(20).slow())

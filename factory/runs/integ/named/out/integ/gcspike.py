import os, sys, random, gc, time
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.dont_write_bytecode=True
import test_hollow_background as T, hollowstand as HS
from sentient.hollow import beat2, background as BG
T.register()
ev=[]; t=[0]
def cb(ph,info):
    if ph=="start": t[0]=time.thread_time()
    else: ev.append((info["generation"],round(1000*(time.thread_time()-t[0]),1),info["collected"]))
gc.callbacks.append(cb)
print(sys.version, gc.get_threshold())
with HS.lives():
    H,hive,ids=T.large_hive(n=110)
    x0,z0,x1,z1=hive["bounds"]
    for name,p,b,dt,w in (("far",(x1+400.,61.,(z0+z1)/2.),30,20.,4),("remote",(x1+3000.,61.,(z0+z1)/2.),12,120.,2)):
        with T.QuietHeap():
            G=HS.clone(H); T.QuietHeap.still(); random.seed(6)
            T.timed(G,G.hives["h1"],w,dt,p); del ev[:]
            G.s.player.pos=list(p)
            for i in range(b):
                G.s.clock.t+=dt; G.s.tick_n+=1; m=len(ev); c=time.thread_time()
                beat2.run(G,G.hives["h1"],dt,G.now()); c=1000*(time.thread_time()-c)
                e=[x for x in ev[m:] if x[0]>=1 or x[1]>1]
                if e or c>25: print(name,i,"%.1f"%c,e, "frozen",gc.get_freeze_count(),"tracked",len(gc.get_objects()))

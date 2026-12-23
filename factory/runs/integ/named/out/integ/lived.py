import os, sys, random, time
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.dont_write_bytecode=True
import test_hollow_background as T, hollowstand as HS
from sentient.hollow import beat2
T.register()
def kc(G,b,dt,p):
    G.s.player.pos=list(p); out=[]; ms=[]
    for i in range(b):
        n=[0]
        def prof(f,e,a):
            if e[-4:]=="call": n[0]+=1
        G.s.clock.t+=dt; G.s.tick_n+=1
        sys.setprofile(prof); beat2.run(G,G.hives["h1"],dt,G.now()); sys.setprofile(None); out.append(round(n[0]/1000))
    return out
held=lambda G: sum(1 for d in G.hives["h1"]["devices"].values() for o in d["occ"] if o)
with HS.lives():
    H,hive,ids=T.large_hive(n=110); T.lived_in(H)
    x0,z0,x1,z1=hive["bounds"]; far=(x1+400.,61.,(z0+z1)/2.)
    for live in (0,12,24):
        L=HS.clone(H); random.seed(6); kc(L,live,20.,far); print("lived",live,"held",held(L))
        for name,p,b,dt,w in (("far",far,30,20.,4),("remote",(x1+3000.,61.,(z0+z1)/2.),12,120.,2)):
            G=HS.clone(L); random.seed(6); kc(G,w,dt,p); print(" ",name,kc(G,b,dt,p),held(G))

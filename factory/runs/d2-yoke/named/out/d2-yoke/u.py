import sys,os,collections
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K, test_hollow_kind as TK
b=K.Ctx("yoke",seed=3).bed(mind=False); b.fill("rested"); b.run(2)
tot=collections.Counter(); m0=b.made("water"); t0=b.now
for dt in b._walk(38*K.GH if hasattr(K,"GH") else 1900,scale=1.0,step=.5,every=1.0):
    for w in list(b.women.values()):
        if not w.held and w.alive: b.try_put(w,**TK.FIT)
    g=b.k._going(b.dev,b.now); tot[(g[1] or "lifting",round(g[0],2))]+=dt
n=sum(tot.values()); print({k:round(v/n,4) for k,v in tot.items()}, "water/h",(b.made("water")-m0)/((b.now-t0)/50))

import os, sys, time
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT)
import test_hollow_background as T, hollowstand as HS
T.register(); tot=0
with HS.lives():
    for s in T.SECTIONS:
        p=HS.Pace(4); c=time.process_time(); b=T.B6_RETRY_S[0]; s(); p.tick(4); d=time.process_time()-c-(T.B6_RETRY_S[0]-b); tot+=d/p.slow(); print("##",getattr(s,"__name__",s),round(d,2),"quiet",round(d/p.slow(),2))
print("## total quiet",round(tot,2))

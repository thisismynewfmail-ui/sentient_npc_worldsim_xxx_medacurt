import sys,os
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P
from sentient.hollow import chores as C
for near in (True,False):
    b=K.Ctx("ignition",777).bed(mind=False); hs=b.fill("calm"); w=b.unit("wright"); b.free("charge"); b.free("bank"); b.eco["line"]["charge"]=1.0
    pw=b.eco["power"]; pw["failed"][2]=True; pw["bank"][2]=0.0; pw["band"][2]="failed"; b.k.work(b.H,b.hive,b.dev,1,b.now)
    print("dark",b.dev["proc"]["dark"],"ref",C.refusal(b.H,b.hive,b.dev,"spark",w,b.now))
    if near: print("do",C.do(b.H,b.hive,b.dev,"spark",w),pw["failed"],b.eco["line"]["charge"],len(b.fx("hollow_arc")))
    else:
        b.away()
        for i in range(70): 
            b.H.s.clock.t+=1; b.eco["line"]["charge"]=max(1.0 if pw["failed"][2] else 0,0); b.k.work(b.H,b.hive,b.dev,1.0,b.now)
        print("unseen",pw["failed"],b.dev["proc"].get("dark"))

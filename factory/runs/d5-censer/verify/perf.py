import sys, os, time
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
ctx=K.Ctx("censer",5); k=ctx.k
for tot,near in ((0,0),(20,10),(40,20),(88,30)):
    bed=ctx.bed()
    for i in range(tot): T.under(bed,r=(1+(i%9)) if i<near else 30+i,turn=i,**T.WILD)
    bed.far(60,60); bed.panel()
    best=[]
    for f in (lambda:k.vals(bed.H,bed.hive,bed.dev,None,None,None), lambda:k.work(bed.H,bed.hive,bed.dev,0.001,bed.now)):
        m=9e9
        for _ in range(60):
            t=time.process_time(); f(); m=min(m,time.process_time()-t)
        best.append(m*1000)
    print("active %d, in reach %d, devices %d: vals %.3f ms, work %.3f ms (best of 60)"%(tot,near,len(bed.hive["devices"]),*best))

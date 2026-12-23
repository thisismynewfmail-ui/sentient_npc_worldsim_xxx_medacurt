import sys,os,collections
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
import kinds as K
ctx=K.Ctx("bellows",5)
for scale in (1,20,60):
    bed=ctx.bed(); her=bed.put("rested"); bed.run(60*scale if scale<60 else 240,scale=float(scale))
    real=(60*scale if scale<60 else 240)/scale
    print("scale",scale,"real s",real,collections.Counter(e if isinstance(e,str) else str(e) for e in her.events),"lines said",len(her.said or ()))

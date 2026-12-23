import os,sys,time,json
R=os.getcwd(); sys.path[:0]=[R,os.path.join(R,"tests")]
import kinds as K
from kinds import P
import cProfile,pstats
ctx=K.Ctx("galley",3); b=ctx.bed(mind=False); hs=b.fill("rested"); b.run(5.0)
C=P.compiled(b.k); S=P.struct(C,8,None)
D=b.H.devices
def cost():
    best=9
    for _ in range(9):
        t=time.process_time()
        for _ in range(60): P.values(b.H,b.hive,b.dev,0,"held",D)
        best=min(best,(time.process_time()-t)/60*1e3)
    return best
print("held ms",cost())
real=type(b.k).vals
frozen={i:dict(b.k.vals(b.H,b.hive,b.dev,i,hs[i].n,hs[i].sm)._all()) for i in range(8)}
type(b.k).vals=lambda self,H,hive,dev,slot,n,sm: frozen[slot]
print("the panel's own part",cost()); type(b.k).vals=real
pr=cProfile.Profile(); pr.enable()
for _ in range(500): P.values(b.H,b.hive,b.dev,0,"held",D)
pr.disable(); pstats.Stats(pr).sort_stats("tottime").print_stats(22)

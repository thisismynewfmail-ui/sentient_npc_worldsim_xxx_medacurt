import sys, os, collections
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()]
sys.dont_write_bytecode=True
from kinds import Ctx, GH
from sentient.hollow import kindspec as KS
# the chain: three knots, real minds; the first scream given by hand; does it end by itself? 1x and 60x
for scale in (1.0,60.0):
  for seed in (1,2,3):
    ctx=Ctx("ganglion",seed=seed); b=ctx.bed(); ds=[b.dev]+[b.device("ganglion",deck=d) for d in (1,2)]
    ws=[b.put("rested",dev=d) for d in ds]
    b.run(60,scale=scale); base=b.now; b.k.scream(b.H,b.hive,b.dev,0,ws[0].nid,ws[0].n,b.now)
    T=300.0 if scale==1 else 2400.0
    b.run(T,scale=scale)
    c=collections.Counter((w if not isinstance(w,tuple) else w[0]) for t,_,w in b.events if t>=base)
    ts=[round(t-base) for t,_,w in b.events if w=="scream"]
    mem=[collections.Counter(str(getattr(m,"text",m))[:60] for m in w.memories).most_common(3) for w in ws]
    print("x%d seed %d real s %.0f"%(scale,seed,T/scale),dict(c),"scream at",ts[:25], "slack logs",sum(1 for l in str(b.dev.get("log")).split("slack"))-1)
    print("   ns",[w.ah and round(w.ah["ns"],2) for w in ws],"modes",[w.mode for w in ws],"mem",mem[0])

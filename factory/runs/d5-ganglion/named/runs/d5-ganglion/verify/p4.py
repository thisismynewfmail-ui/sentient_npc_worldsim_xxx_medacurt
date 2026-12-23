import sys, os
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()]
sys.dont_write_bytecode=True
from kinds import Ctx
from sentient.hollow import dev_ganglion as G
import collections
orig=G.Ganglion.scores
def deaf(self,c,d,cm,now): return orig(self,c,d,{k:v for k,v in cm.items() if k!="scream_heard"},now)
for who in ("rested","angry"):
  for name,fn in (("as built",orig),("nobody hears",deaf)):
    G.Ganglion.scores=fn; tot=[];late=[]
    for seed in range(8):
        ctx=Ctx("ganglion",seed=seed); b=ctx.bed(); ds=[b.dev]+[b.device("ganglion",deck=d) for d in (1,2)]
        for x in ds: b.put(who,dev=x)
        b.run(350); tot.append(sum(1 for t,_,w in b.events if w=="scream")); 
    print(who,name,"screams in 350 s, 3 knots:",tot,sum(tot)/8)
G.Ganglion.scores=orig
# what she does while the knot is shunted
c=collections.Counter(); said=[]
for seed in range(8):
    ctx=Ctx("ganglion",seed=seed); b=ctx.bed(); h=b.put("rested"); b.run(5); b.act("shunt",0); b.run(3)
    for i in range(40): b.run(1); c[h.mode]+=1
    said+= [x[1] if isinstance(x,tuple) else x for x in h.said][-3:]
print("modes over 40 s shunted, 8 women",c); print(said)

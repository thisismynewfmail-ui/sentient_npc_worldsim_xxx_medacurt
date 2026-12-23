import sys; T="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/tree"; sys.path[:0]=[T,T+"/tests"]
import tests.kinds as K
from sentient.hollow import devices as D; D.load_kinds()
import tests.kinds.galvanic as g
ctx=K.Ctx("galvanic",3)
for s0 in (0,.2,.45):
  r=[]
  for st in (1,1200):
    b,w=g.full(ctx,out=True,strain=s0); b.far(1200,steps=st)
    r.append(([round(x.sm["med"]["strain"],4) for x in w],{k:v for k,v in b.dev["st"].items()},b.dev["proc"].get("dl")))
    # single woman
  for x in r: print(x)

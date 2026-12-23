import sys
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.hollow import dev_drover as DR, panel as P
GH=50.0
for seed in (7,8,9):
  for sc in (1,60):
    ctx=K.Ctx("drover",seed); b=ctx.bed(); b.H.s.clock.daylight=lambda:1.0
    tot=0; strikes={}
    st=[0]; o=b.k.tick
    def tk(*a,**k):
        r=o(*a,**k); st[0]+=r.count("stall"); return r
    b.k.tick=tk
    q=[b.put("angry",tone=.2) for _ in range(6)]
    b.run(3.9*GH,scale=sc)
    print("seed",seed,"scale",sc,"stall events",st[0],"strike",[(b.hive.get("notes") or {}).get(x.nid) for x in q],"slips",b.dev["st"]["slip"],"tones",[round(x.med["tone"],2) for x in q if x.held])
    del b.k.tick

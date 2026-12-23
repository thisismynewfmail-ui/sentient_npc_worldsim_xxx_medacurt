# out of the world: a hoard with less than one tool in it; what the unseen Drone does with it
import sys, os
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
import sentient.hollow.dev_mindseye as M
o=M.LG.take
def tk(hive,res,n,*a,**k):
    s=hive["eco"]["stock"].get(res); g=o(hive,res,n,*a,**k)
    if res=="tools": print("   LG.take(tools,%s) got %s; hoard %s -> %s"%(n,g,s,hive["eco"]["stock"].get(res)))
    return g
M.LG.take=tk
for start,beat in ((0.3,20.),(0.9,20.),(0.9,120.),(2.4,20.),(2.4,120.)):
    b=K.Ctx("mindseye",5).bed(mind=False,nominal=False); b.eco["stock"].update(tools=start)
    print("start",start,"beat",beat); b.put("rested",out=True); d=0;t=0
    for i in range(int(2.8*GH/beat)):
        b.run(beat,scale=beat,step=beat,every=beat)
    print("  drawn",b.eco["study"]["designs_p"]+b.tray("designs"),"hoard",b.eco["stock"]["tools"],"ref",b.dev["proc"].get("ref"),"sat",b.dev.get("sat"),"rate",ECO.rate(b.hive,b.dev),"on",ECO.running(b.dev),"units",getattr(b.hive,'x',None))

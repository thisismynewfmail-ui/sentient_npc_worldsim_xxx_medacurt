import sys,os
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
for mode in("survival","creative"):
    b=K.Ctx("yoke",seed=3).bed(mind=False); w=b.fill("rested"); b.run(5); b.H.s.player.gamemode=mode; b.hive["alarm"]=0.0
    rows=b.k.pins(b.H,b.hive,b.dev,"counter"); g=[[(i+j)%3!=0 for j in range(6)] for i in range(3)]
    g=[a if sum(x!=y for x,y in zip(a,o))>=2 else [not x for x in o] for a,o in zip(g,rows)]
    r=b.act("miscount",arg=g); sab=list(b.dev.get("sab") or {}); hi=0
    for _ in range(12): b.run(50); hi=max(hi,float(b.hive.get("alarm") or 0))
    print(mode,"miscount ok",r.ok,"alarm",hi,"sab",sab)

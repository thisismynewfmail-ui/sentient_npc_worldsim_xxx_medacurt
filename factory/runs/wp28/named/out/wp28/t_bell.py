import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import random,copy
import test_hollow_floor2 as T
from sentient.hollow import dev_carillon as DC, beat2
def run(kinds):
    H,hive=T.scene(scale=40.0)
    n=T.newcomer(H,"b1",random.Random(5),at=[0.5,38.0,0.5])
    dv=[T.at(H,hive,k,i*4,0,2) for i,k in enumerate(kinds)]
    n.d["med"]["calls"]={}
    T.gone(H,n); H.devices.put_record(n.id,dv[0]["id"],None,by="a1",how="keeper")
    t0=H.now()
    for i in range(72):
        H.s.clock.t+=1200/72*1.0; H.s.tick_n+=300; T.rich(hive)
        hive["eco"]["amb"][1]={} if False else hive["eco"]["amb"][1]
        H.devices.work(hive,1200/72,H.now()); beat2.drift_and_escapes(H,hive,1200/72,H.now())
        for d in dv:
            k=T.D.KINDS[d["kind"]]
            if d["kind"]=="carillon": k.amb(H,hive,d,hive["eco"]["amb"][1],H.now())
    heard={}
    if len(kinds)>1:
        for t,p in DC.rounds_between(hive,t0,H.now()):
            heard[p]=heard.get(p,0)+0.04*(min(t+DC.EAR_H*50,H.now())-t)/50
    print(kinds, H.s.npcs.index[n.id]["med"].get("calls"), "Carillon alone would teach",{k:round(v,3) for k,v in heard.items()})
run(["cradle"]); run(["cradle","carillon"])

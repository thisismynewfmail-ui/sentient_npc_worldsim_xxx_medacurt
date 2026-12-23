import os, sys, collections
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import dev_bloom as B, economy as ECO, growth as G
c=K.Ctx("bloom",int(sys.argv[1]) if len(sys.argv)>1 else 5)
bed=c.bed(others=("cradle","vine","cradle","frame","berth"),mind=False,near=False,nominal=False)
bed.away()
ws=[bed.woman("rested") for _ in range(6)]
for w in ws: 
    try: bed.put(w,dev=bed.other("cradle"),out=True)
    except Exception as e: print("put",str(e)[:80]); break
bed.other("frame")["broken"]=True; bed.hive["eco"]["stock"].update(bloom=0.0,ichor=300.0,plates=12.0,clotsilk=6.0)
bed.free("bloom")
last=None
for i in range(480):
    bed.run(20,every=20,hive="full")
    s=bed.dev["proc"]["s"][0] if isinstance(bed.dev.get("proc"),dict) and bed.dev["proc"].get("s") else {}
    now=(s.get("who"),s.get("mode"),s.get("given"),[round(x,2) for x in bed.dev["proc"].get("fl",[])] if isinstance(bed.dev.get("proc"),dict) else None,dict(bed.dev.get("tray") or {}),round(ECO.stock_of(bed.hive,"bloom"),1),tuple(sorted((w.nid,(w.med.get("mob") or {}).get("n"),(w.med.get("mob") or {}).get("t") is not None) for w in ws if w.med.get("mob"))))
    if now!=last: print(round((bed.now-5000)/50,1),"gh",now); last=now
print("queue",(bed.hive["eco"].get("growth") or {}).get("queue"),(bed.hive["eco"].get("growth") or {}).get("plan"))

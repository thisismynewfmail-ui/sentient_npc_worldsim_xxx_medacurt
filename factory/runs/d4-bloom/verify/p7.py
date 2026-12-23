import os, sys
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import cantor as C, alloc as A, economy as ECO
c=K.Ctx("bloom",5)
real=C._plan_bloom
last=[None]
def pb(D,snap,cs,now):
    r=real(D,snap,cs,now)
    m=(round((snap.get("needs") or {}).get("bloom",0),2),len(D.women),[ (w.get("nid"),w.get("kind"),C._ready(D,w)) for w in D.women][:4],len(C._devs_of(D,["bloom"])),[(x["nid"],x["why"]) for x in r])
    if m!=last[0]: print("plan",round((bed.now-5000)/50,1),m); last[0]=m
    return r
C._plan_bloom=pb
bed=c.bed(others=("berth","berth","vine","cradle","cradle","frame","orchard"),mind=False,near=False,nominal=False); bed.away()
ws=[]
for k in ():
    for i in range(2):
        w=bed.woman("rested")
        try: bed.put(w,dev=bed.other(k),out=True); ws.append(w)
        except Exception as e: print(k,str(e)[:60])
for i in range(4): ws.append(bed.woman("rested")); bed.put(ws[-1],dev=[d for d in bed.D.devices_of(bed.hive) if d["kind"]=="berth" and not any(d["occ"])][0] if i<2 else bed.other("orchard"),out=True)
bed.other("frame")["broken"]=True
bed.free("bloom"); 
seen=None
for i in range(320):
    if i<300: bed.hive["eco"]["stock"]["bloom"]=0.0
    bed.hive["eco"]["stock"]["ichor"]=200.0
    bed.run(10,every=10,hive="full")
    p=bed.dev.get("proc") or {}; s=(p.get("s") or [{}])[0]
    x=(s.get("who"),s.get("mode"),s.get("given"),p.get("ripe"),dict(bed.dev.get("tray") or {}),round(ECO.stock_of(bed.hive,"bloom"),1),[(w.nid,(w.sm.get("taken") or {}).get("dev"),(w.med.get("mob") or {}).get("t"),(w.med.get("mob") or {}).get("n")) for w in ws if w.med.get("mob")])
    mv=[(m.get("id"),m.get("dev") or m.get("dest"),m.get("why")) for m in (bed.hive.get("moves") or []) if isinstance(m,dict)]; od=[(o.get("id"),o.get("dev") or o.get("dest"),o.get("why")) for o in (bed.hive.get("orders") or [])]
    x=(s.get("mode"),round(s.get("h",0),2),round(s.get("pend",0),3),[round(q,3) for q in p.get("fl",[])],round(s.get("ml",0)),bed.dev.get("sat"),bed.dev.get("mx"),ws[0].med.get("plasma"),ws[0].med.get("bl"))
    if x!=seen: print(round((bed.now-5000)/50,1),x); seen=x

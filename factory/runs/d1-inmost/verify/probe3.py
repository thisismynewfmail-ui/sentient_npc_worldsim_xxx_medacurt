import sys, os, traceback
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
import tests.kinds as K
from collections import Counter
from sentient.hollow import cantor as CANTOR, economy as ECO, ambient as AMB, panel as P
GH=50.0
print("== alarm -> hold with the ambient record running")
for al in (0.0,0.2,0.4,0.6,0.9):
    cnt=Counter(); hs=[]; ev=Counter(); fear=[]; tp=[]
    for s in range(8):
        bed=K.Ctx("inmost",300+s).bed(); h=bed.put("rested")
        for _ in range(50): AMB.update(bed.H,bed.hive,bed.now); bed.run(2)
        for _ in range(100):
            bed.hive["alarm"]=al; AMB.update(bed.H,bed.hive,bed.now); bed.run(2); cnt[h.mode]+=1; hs.append(bed.dev["proc"]["her"]["hold"]); fear.append(h.feel("fear"))
        tp.append(bed.line("temper"))
        ev.update(w for _,_,w in bed.events)
    print("  alarm",al,dict(cnt),"mean hold %.3f fear %.2f temper %.3f"%(sum(hs)/len(hs),sum(fear)/len(fear),sum(tp)/len(tp)),dict(ev))
print("== real handover through Cantor: order out, then player's cut (cantor-made released flag)")
bed=K.Ctx("inmost",9).bed(mind=False,others=("berth","cradle","consoler") if "consoler" in ECO.K.SPECS else ("berth","cradle"))
h=bed.put("rested")
others=[bed.woman("rested") for _ in range(3)]
for o in others:
    try: o.set(days=5); o.med.setdefault("grade",{})["nerve"]=0.9
    except Exception as e: print(repr(e))
got=False
for i in range(int(13*GH/5)):
    bed.run(5,hive="full")
    r=CANTOR._cs(bed.hive)["heart"].get(bed.dev["id"]) or {}
    if r.get("released") and h.held: got=True; break
    if not h.held: break
print("  released while she still lies there:",got,"t held gh %.2f"%((i+1)*5/GH),r,"orders",[ (o.get("id"),o.get("why"),o.get("to")) for o in bed.hive.get("orders") or ()][:4])
if got:
    t0=bed.now
    for j in range(60):                       # nobody carries her (no Keeper body in the stand-in): how long does the flag stand
        bed.run(5,hive="full")
        r=CANTOR._cs(bed.hive)["heart"].get(bed.dev["id"]) or {}
        if not r.get("released") or not h.held: break
    print("  the flag stood for %.0f clock s, held %s"%(bed.now-t0,h.held))
if got and h.held and r.get("released"):
    a0=bed.hive["alarm"]; print("  cut",bed.act("cut",0),"alarm+%.2f"%(bed.hive["alarm"]-a0),"stumble",bed.eco.get("stumble_t"),"fx",[m["what"] for m in bed.fx("hollow_heart")])

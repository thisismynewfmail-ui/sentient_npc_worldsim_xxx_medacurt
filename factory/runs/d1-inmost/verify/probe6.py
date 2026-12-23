import sys, os, json
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
import tests.kinds as K
from sentient.hollow import panel as P, economy as ECO, kindspec as KS
GH=50.0
b=K.Ctx("inmost",5).bed(); h=b.put("rested"); b.run(200)
pn=b.panel(0,"held"); print("held note at alarm 0, mode hold:")
seen=set()
for i in range(200):
    b.run(2); her=b.dev["proc"]["her"]
    if h.mode=="hold":
        v=b.k.vals(b.H,b.hive,b.dev,0,h.n,None)
        if v["holds"] not in seen: seen.add(v["holds"]); print("  alarm",b.hive["alarm"],"hold",her["hold"],"|",v["holds"])
print("  lines said with no alarm:", [s for s in h.said][:12])
print("== bleed vs panel text; labels of release verbs")
print(sorted((str(k),o.hold) for k,o in b.offers(0).items()))
print("== flutter why with a bled main")
b.dev["st"]["bleed"]=2; b.dev["proc"]["bled_until"]=b.now+100; h.set(fear=0.95); b.run(5)
print([x for x in (b.dev.get("log") or [])][-3:])
print("== curve while eased/at stop; vals JSON", len(json.dumps(b.k.vals(b.H,b.hive,b.dev,0,h.n,None))))
print("== energy at the row's stop: does the heart go on?")
b=K.Ctx("inmost",5).bed(mind=False); h=b.put("rested"); b.run(4*GH); h.pin(energy=0.2); g=b.gained("lumen"); b.run(4*GH)
print("  energy .2: flow %.3f lumen +%.3f in 4 gh; rule true: %s; eco_units %s"%(b.line("flow"),b.gained("lumen")-g, b.holds_true(KS.SPECS['inmost']['stops'][0],0), b.k.eco_units(b.hive,b.dev,"lumen",[1])))
print("== phrases: name on fear")
for key in ("breathe","hold","name","help"):
    b=K.Ctx("inmost",5).bed(); h=b.put("rested"); b.run(120); h.set(fear=0.5); f0=h.feel("fear"); b.act("speak",0,key); b.run(2); print("  ",key,"fear %.3f -> %.3f"%(f0,h.feel("fear")),"mode",h.mode)

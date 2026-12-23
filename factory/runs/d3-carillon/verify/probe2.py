import sys, os, copy, json, random
ROOT=os.environ.get("TREE"); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT+"/tests")
import kinds as K
from sentient.hollow import dev_carillon as DC, economy as ECO, panel as P, alloc as A
from sentient.core import errors
GH, DAY = 50.0, 1200.0
def ctx(s): return K.Ctx("carillon", s)
def sect(s): print("\n==", s)
def order(bed,w,to,call="call",**k):
    o={"id":w.nid,"to":to["id"],"why":"work","t":bed.now,"prio":1,"fb":[],"after":None,"call":call,"legs":None,**k}; bed.hive.setdefault("orders",[]).append(o); return o

sect("A who is counted and paid for by a call: a woman out of the world, asleep, already led by a Keeper")
bed=ctx(3).bed(others=("loom","cradle")); loom=bed.other("loom"); bed.line("sap",0.9); bed.free("sap")
ws=[bed.woman("calm") for _ in range(3)]
for w in ws: w.med.update(hush=0.9,calls={"work":0.9}); w.set(fear=0.0); order(bed,w,loom)
bed.hive["orders"][1]["by"]="k9"
ws[0].body.unconscious=True if not isinstance(getattr(type(ws[0].body),"unconscious",None),property) else None
bed.leave(ws[2]); s0=bed.line("sap")
print("rang",bed.k.play(bed.H,bed.hive,bed.dev,"work",bed.unit("keeper")),bed.dev["proc"]["last"],"sap",round(s0-bed.line("sap"),4), "unconscious", ws[0].body.unconscious)

sect("B creative (hidden) player")
bed=ctx(4).bed()
from sentient import hollow as HOL
bed.H.s.player.mode="creative"; bed.H.s.player.creative=True
try: print("hidden:",HOL.player_hidden(bed.H.s))
except Exception as e: print(e)
bed.hive["alarm"]=0.0
print(bed.act("spindle"),bed.act("wedge"),bed.act("muffle",arg=2),"alarm",bed.hive["alarm"],"sab",bed.dev.get("sab"),[m for m in bed.sent if "alarm" in str(m.get("t"))][:3])

sect("C save round trip")
bed=ctx(5).bed(others=("cradle",),mind=False); lies=bed.put("rested",dev=bed.other("cradle"),out=True)
bed.far(3000,steps=7); bed.act("muffle",arg=1)
a=json.loads(json.dumps(bed.hive)); print("json stable", a["devices"][bed.dev["id"]]==json.loads(json.dumps(bed.dev)))
tw=bed.dev; saved=json.loads(json.dumps(bed.dev)); 
print({k:v for k,v in saved["proc"].items()})

sect("D step independence: random step sizes, same day, with alarm/wedge constant")
res=[]
for k,steps in enumerate(([25.0]*240,[6000.0],None)):
    bed=ctx(6).bed(others=("cradle",),mind=False); l=bed.put("rested",dev=bed.other("cradle"),out=True); w=bed.woman("rested"); w.med["calls"]={"work":0.9,"ring":0.5}
    if steps is None:
        r=random.Random(3); steps=[]
        while sum(steps)<6000: steps.append(min(r.uniform(.05,900),6000-sum(steps)+1e-9))
    t=bed.now
    for s in steps:
        t+=s; bed.k.work(bed.H,bed.hive,bed.dev,s,t)
    res.append((l.med["calls"],w.med["calls"],bed.dev["st"]["call"],len(bed.dev["proc"]["rings"])))
    print(res[-1])

sect("E clock step in real play: work called every 0.05..1 s, does pr.t lag make a round late?")
bed=ctx(7).bed(); t=bed.now; r0=DC.next_round(bed.hive,t); print(r0); at=None
c0=bed.dev["st"]["call"]
while at is None and t<bed.now+2000:
    t+=1.0; bed.k.work(bed.H,bed.hive,bed.dev,1.0,t)
    if bed.dev["st"]["call"]!=c0: at=t
print("due",r0,"rang at",at)

sect("F two seeds: strokes per pattern, and lone-tube strokes")
import collections
cnt=collections.Counter(len(DC.seq_of({"seed":s},p)) for s in range(300) for p in DC.PATTERNS); print(cnt)
sect("G _seed junk + id seeds identical bank?")
print(DC.rows_of({"id":"h1"})["work"],DC.rows_of({"id":"h2"})["work"],DC.rows_of({"seed":True,"id":"h1"})["work"],DC.rows_of({})["work"])
sect("H the call strengths reached in a real rest; hush in a cradle is purged?")
bed=ctx(8).bed(others=("cradle",),mind=False); l=bed.put("rested",dev=bed.other("cradle"))
for d in range(1,5):
    bed.far(DAY,steps=48); print(d,l.med["calls"])

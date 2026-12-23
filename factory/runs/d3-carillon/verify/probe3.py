import sys, os, json
ROOT=os.environ.get("TREE"); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT+"/tests")
import kinds as K
from sentient.hollow import dev_carillon as DC, alien_actions as AA, chores as C, panel as P
bed=K.Ctx("carillon",3).bed(others=("loom","cradle")); loom=bed.other("loom"); bed.line("sap",0.9); bed.free("sap")
print("callers", [d["id"] for d in AA.callers(bed.H,bed.hive)], "own", C._own("carillon","pattern_of"), C._own("carillon","play"))
w=bed.put("calm",dev=bed.other("cradle")); w.med.update(hush=0.9,calls={"work":0.9,"sleep":1.0}); w.set(fear=0.0)
o={"id":w.nid,"to":loom["id"],"why":"work","t":bed.now,"prio":1,"fb":[],"after":None,"call":"cradles","legs":None}; bed.hive.setdefault("orders",[]).append(o)
print("call_for", AA.call_for(bed.hive,bed.dev,o,w.n), "answers", AA.call_answer(w.n,"work"), DC.answer_of(bed.H,bed.hive,w.nid,"work"))
class Npc: id=bed.unit("keeper"); pos=[0,0,0]
class Ctx: 
    active=bed.H.s.npcs.active; brains={}
    def now(self): return bed.now
h=object.__new__(AA.HollowCall); h.H,h.hive,h.dev=bed.H,bed.hive,bed.dev; up=[]
AA.HollowCall._up=lambda self,npc,ctx,o,her: up.append(her.id) or True
print("may_call", len(AA.may_call(bed.H,Ctx(),bed.hive,bed.dev)))
h._play(Npc(),Ctx()); print("up",up,"last",bed.dev["proc"].get("last"),"called",bed.hive["eco"]["stats"].get("called"))
# a woman who gave way to an alarm while walking: does the Carillon take the call off her order?
bed.hive["alarm"]=0.45; o["call"]="cradles"; o["walk"]=bed.now; bed.far(30); print("order of a woman already walking, alarm 0.45 ->", o)
n=0
for i in range(100):
    x=bed.woman("calm"); x.med.update(hush=.9,calls={p:.9 for p in DC.CALLING})
m=bed.panel(tab="hive").msg; print("panel msg with 100 captives", len(json.dumps(m)), {k:len(json.dumps(v)) for k,v in m.items() if len(json.dumps(v))>800})

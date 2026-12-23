import sys, os, copy, json, math, time, random
ROOT=os.environ.get("TREE"); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT+"/tests")
import kinds as K
from sentient.hollow import dev_carillon as DC, economy as ECO, panel as P, kindspec as KS, panel_math as PM
from sentient.core import errors
GH, DAY = 50.0, 1200.0
def ctx(seed): return K.Ctx("carillon", seed)
def sect(s): print("\n==", s)

sect("P1 muffling ONE chime: how many patterns turn to noise (plan: every pattern using it)")
tot=hit=0; fr=[]
for s in range(400):
    h={"seed": s*7919+3}
    used=k=0
    for p in DC.PATTERNS:
        q=DC.seq_of(h,p)
        for t in set(q):
            tot+=1; used+=1
            g = q.count(t) >= DC.MUTE*len(q)-1e-9
            hit+=g; k+=g
    fr.append(k/used)
print("tube-pattern pairs %d, made noise by that one muffle %d (%.1f%%)"%(tot,hit,100*hit/tot))
c=ctx(5); bed=c.bed(others=("loom",))
q=DC.seq_of(bed.hive,"work"); print("work seq",q)
for t in dict.fromkeys(q):
    r=bed.act("muffle",arg=t); print(" muffle",t,r.ok,"garbled:",DC.garbled(bed.hive,bed.dev,"work",bed.now), "strokes left", sum(1 for x in q if not bed.dev["st"]["muf"]>>x&1),"/",len(q))
    if DC.garbled(bed.hive,bed.dev,"work",bed.now): break

sect("P2 rescramble after the day is over")
c=ctx(6); bed=c.bed()
def scr(bed):
    rows=bed.k.pins(bed.H,bed.hive,bed.dev,"drum"); out=[]
    for r0 in rows:
        for b in range(64):
            r=[bool(b>>j&1) for j in range(6)]
            if sum(r)==3 and r not in out and sum(a!=b for a,b in zip(r,r0))>=2: out.append(r); break
    return out
r=bed.act("pins",arg=scr(bed)); print("first",r.ok,r.code,r.text)
bed.far(1.0); print("again while scrambled:", bed.act("pins",arg=scr(bed)))
bed.wait(40); bed.far(24*GH+30,steps=20); print("scr",bed.dev["st"]["scr"],"locked",ECO.locked_out(bed.hive,bed.dev,bed.now), "rows" in bed.dev["proc"])
bed.wait(40); r=bed.act("pins",arg=scr(bed)); print("second day",r.ok,r.code,r.text)

sect("P3 a woman let go: do learned calls fade?")
c=ctx(7); bed=c.bed(others=("cradle",),mind=False)
w=bed.woman("rested"); w.med["calls"]={"work":0.6}; w.med["hush"]=0.6
bed.far(DAY,steps=48); print("in the hive after a day:", w.med["calls"])
bed.hive["captives"].remove(w.nid)
bed.far(3*DAY,steps=48); print("out of the hive, 3 days later:", w.med["calls"], "hush", w.med["hush"])

sect("P4 broken / wedged: forgetting goes on")
c=ctx(8); bed=c.bed(others=("cradle",),mind=False)
w=bed.woman("rested"); w.med["calls"]={"work":0.6}
bed.dev["broken"]=True; bed.far(DAY,steps=48); print(w.med["calls"], bed.dev["st"]["call"])

sect("P5 junk")
import itertools
rep=[]
_r=errors.report
def report(*a,**k):
    import traceback; rep.append((a[0], traceback.format_exc().strip().splitlines()[-1])); 
errors.report=report
J=[None,True,-1,1e308,float("nan"),float("inf"),"x","",[],{}, [1,2],{"a":1},b"x"]
c=ctx(9); bed=c.bed(others=("cradle","loom"),mind=False)
w=bed.woman("rested"); lies=bed.put("rested",dev=bed.other("cradle"))
base_dev=copy.deepcopy(bed.dev); fails={}
def run(tag):
    n=len(rep)
    for nm,f in (("work",lambda: bed.k.work(bed.H,bed.hive,bed.dev,30.0,bed.now)),("play",lambda: bed.k.play(bed.H,bed.hive,bed.dev,"work","hive")),
                 ("vals",lambda: json.dumps(bed.k.vals(bed.H,bed.hive,bed.dev,None,None,None))),("amb",lambda: bed.k.amb(bed.H,bed.hive,bed.dev,{},bed.now)),
                 ("tune",lambda: bed.k.tune(bed.H,bed.hive,bed.dev,"hive")),("restart",lambda: bed.k.restart(bed.H,bed.hive,bed.dev,"hive"))):
        try: f()
        except Exception as e: fails.setdefault((nm,type(e).__name__+": "+str(e)[:80]),[]).append(tag)
    for x in rep[n:]: fails.setdefault(("report",x),[]).append(tag)
for key in ("t","rings","last","still","spin_t","rows","n_called","n_noise"):
    for j in J+[[["work",None]],[["nope",1.0]],[[1]],[[[],2]],{"pat":[],"t":"q"}]:
        bed.dev.clear(); bed.dev.update(copy.deepcopy(base_dev)); bed.dev.setdefault("proc",{})[key]=j; run("proc.%s=%r"%(key,j))
for key in ("wedge","muf","scr","call","clue"):
    for j in J:
        bed.dev.clear(); bed.dev.update(copy.deepcopy(base_dev)); bed.dev["st"][key]=j; run("st.%s=%r"%(key,j))
for key in ("proc","st","peal","hall"):
    for j in J:
        bed.dev.clear(); bed.dev.update(copy.deepcopy(base_dev)); bed.dev[key]=j; run("%s=%r"%(key,j))
bed.dev.clear(); bed.dev.update(copy.deepcopy(base_dev))
for j in J+[{"work":float("nan")},{"work":"x"},{1:2},{"work":5}]:
    w.med["calls"]=j; lies.med["calls"]=copy.deepcopy(j); run("med.calls=%r"%(j,))
w.med["calls"]={}; lies.med["calls"]={}
for j in J+[[None],[{"id":1,"call":"x"}],[{"id":w.nid,"call":[] }],[{"id":w.nid,"call":["work"]}],[{"id":w.nid,"call":"call","to":[]}],[{"id":w.nid,"call":{"a":1},"to":"z"}]]:
    bed.hive["orders"]=j; run("orders=%r"%(j,))
bed.hive["orders"]=[]
for j in J:
    try: bed.k.play(bed.H,bed.hive,bed.dev,j,"hive")
    except Exception as e: print("play",j,e)
for j in J:
    for k2,(o) in {"seed":bed.hive.get("seed"),"alarm":bed.hive.get("alarm")}.items():
        bed.hive[k2]=j; run("hive.%s=%r"%(k2,j)); bed.hive[k2]=o
for k_,v in fails.items(): print(k_, len(v), v[:5])
errors.report=_r

sect("P6 cost and size")
for n in (12,60,120):
    c=ctx(10); bed=c.bed(others=("cradle",),mind=False)
    for i in range(n):
        x=bed.woman("calm"); x.med.update(hush=random.random(),calls={p:random.random() for p in DC.CALLING})
    t=time.process_time(); 
    for i in range(100): v=bed.k.vals(bed.H,bed.hive,bed.dev,None,None,None)
    print(n,"women: vals %.3f ms, %d bytes"%((time.process_time()-t)*10,len(json.dumps(v))), end="; ")
    t=time.process_time()
    for i in range(100): bed.k.work(bed.H,bed.hive,bed.dev,25.0,bed.now+25*(i+1))
    print("work step %.3f ms"%((time.process_time()-t)*10))
    t=time.process_time(); bed.k.work(bed.H,bed.hive,bed.dev,30*DAY,bed.now+2500+30*DAY); print("   month: %.1f ms"%((time.process_time()-t)*1000))
print("panel msg bytes", len(json.dumps(bed.panel().msg)))
sect("P2b service re-keys the drum")
c=ctx(6); bed=c.bed()
bed.act("pins",arg=scr(bed)); print("sab rec", bed.dev.get("sab"), "open", bed.open_chores())
bed.act("spindle"); bed.act("wedge"); print("sab rec", bed.dev.get("sab"), bed.open_chores())
try: print("service", bed.do("service"), bed.dev.get("locks"), bed.dev.get("sab"))
except Exception as e: print("service", repr(e))
bed.do("restart")
bed.wait(40); bed.far(24*GH+30,steps=20); bed.wait(40)
r=bed.act("pins",arg=scr(bed)); print("again",r.ok,r.code,r.text)

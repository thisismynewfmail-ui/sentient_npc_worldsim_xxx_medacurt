import sys, os, copy, json, math, random
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import growth as GR, panel as P, devices as DV
from sentient.hollow import dev_mindseye as M
KD="mindseye"
def ctx(seed=5): return K.Ctx(KD, seed)
def sec(n): print("\n##",n)
nan=float("nan")
reports=[]
orig=errors.report
def rep(*a,**k):
    import traceback; reports.append((a, traceback.format_exc()[-400:])); return orig(*a,**k)
errors.report=rep

sec("junk records")
junk=[{"s":"x"},{"s":[None]},{"s":[{"nid":"w0","ache":nan,"wh_t":"q","craft":{}}]},{"rest_t":1e300},{"rest_t":"x"},{"hist":"abc"},{"hist":[1,None]},{"hist":[{"k":[1],"by":5,"t":"z"}]},{"hist":[{"k":"loom","by":{}, "t":nan}]},
 {"what":"loom"},{"what":{"k":["a"]}},{"what":{"k":"nosuch"}},{"what":7},{"shelf":"compass"},{"shelf":{"a":1}},{"shelf":[None,5]},{"ref":nan},{"ref":-4},{"ref":1e9},{"bend":nan},{"bend":-5},{"bend":1e30},{"n":"x"},{"n_line":[]},{"bare_t":"a"},{"halt_t":None},{"halt_t":"a"},{"smear_t":"x"},{"smear_t":nan}]
for j in junk:
    b=ctx().bed(mind=True); w=b.put("rested"); b.run(1)
    b.eco["study"]["designs_p"]=0.98; reports.clear()
    b.dev["proc"].update(copy.deepcopy(j)); bad=[]
    if "bare_t" in j or "ref" in j: pass
    if "halt_t" in j: b.dev["st"]["on"]=False
    for what,fn in (("run",lambda:b.run(12)),("panel",lambda:b.panel(0).close()),("rest",lambda:b.act("rest")),("tool",lambda:b.act("tool")),("smear",lambda:b.act("smear")),("far",lambda:b.far(60,3))):
        try: fn()
        except Exception as e: bad.append((what,type(e).__name__,str(e)[:100]))
    s=json.dumps(b.dev["st"],allow_nan=True)
    if bad or reports or "NaN" in s or "Infinity" in s: print(j,"RAISED",bad,"REPORTS",[ (r[0][:1], r[1].strip().split("\n")[-1]) for r in reports[:3]], "NaN" in s)
for j in ({"glare":nan},{"glare":"x"},{"glare":-1},{"glare":9}):
    b=ctx().bed(mind=False); w=b.put("rested"); b.dev["p"]=dict(j); b.run(10); print(j,b.k.glare(b.dev),b.dev["proc"]["s"][0]["ache"])
for t in ({"designs":nan},{"designs":"x"},{"designs":-3},{"designs":99}):
    b=ctx().bed(mind=False); w=b.put("rested"); b.dev["tray"]=dict(t); 
    try: b.run(5); b.panel(0).close(); r=b.act("slate"); print(t,r.ok,b.dev["tray"])
    except Exception as e: print(t,"RAISED",repr(e)[:200])

sec("time partitions, far: 1x150, 5x30, 150x1 clock s, with hoard tools / shelf tool / none")
for tools,ref in ((5,0),(0,1.0),(0,0.05),(5,0.05),(0,0)):
    row=[]
    for st in (1,5,150,1500):
        b=ctx().bed(mind=False); w=b.put("rested",out=True); b.stock("tools",float(tools)); b.dev["proc"]["ref"]=ref
        if ref: b.dev["proc"]["shelf"]=["compass"]; b.dev["pend"]={"tools":0.0}
        b.far(150,st); row.append((st,round(b.eco["study"]["designs_p"],4),round(b.dev["proc"].get("ref",0),4),round(b.used("tools"),4),round((b.dev["proc"].get("s")or[{}])[0].get("ache",-1),4)))
    print(tools,ref,row)

sec("dimming mid; exposure truth for 1.. h; monotone after every act in random walks")
for seed in range(12):
    rng=random.Random(seed); b=ctx(seed+100).bed(mind=False); w=b.put("rested"); 
    end=w.ah["end_t"]
    for i in range(60):
        b.run(rng.uniform(0.5,6))
        if not w.held: break
        v=rng.choice(["rest","cool","whiskers","smear","bend","root","slate","tool","dial","speak","tap","ov_open"])
        x0=P.exposure(b.H,b.hive,b.dev,0); 
        arg=None
        if v=="dial": arg={"id":"glare","v":rng.uniform(0,2)}
        if v=="bend": arg=P.clue_st(b.H,b.hive,b.dev)["frags"]
        r=b.act(v,arg=arg,slot=0 if v in("cool","whiskers","speak","tap") else None)
        if not w.held: break
        x1=P.exposure(b.H,b.hive,b.dev,0)
        for k in x1:
            if x1[k]>x0.get(k,0)+1e-6: print("ROSE",seed,i,v,k,x0,x1)
        if w.ah["end_t"]>end: print("END ROSE",v)
        if rng.random()<.2: b.dev["st"]["on"] is False and b.do("restart",by=b.unit("wright"))
print("walks done", dict(getattr(DV,"MONOTONE",{})))
print("reports",len(reports))

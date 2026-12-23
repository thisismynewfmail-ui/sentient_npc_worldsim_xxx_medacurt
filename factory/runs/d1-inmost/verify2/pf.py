import sys,os,random,json,copy
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K
from sentient.hollow import cantor as C, economy as ECO
GH=50.
# A: floor's own transfer while the order stands
for arranged in (0,1):
    bed=K.Ctx("inmost",5).bed(mind=False,others=("berth","cradle","orchard")); h=bed.put("rested"); bed.run(2*GH)
    if arranged: C._cs(bed.hive)["heart"].setdefault(bed.dev["id"],{})["released"]=round(bed.now,1)
    h.set(blood_loss=0.44)
    k=bed.k
    r=bed.H.devices._let_out(h.n,k,bed.hive,bed.dev,h.ah,"blood",bed.now)
    print("floor lets out; arranged",arranged,r,"now in",(h.n.d.get("ahold") or {}).get("kind"),[m["what"] for m in bed.fx("hollow_heart")],"stumble",bed.eco.get("stumble_t"))
# B: step size fuzz
bad=0
for seed in range(60):
    rnd=random.Random(seed); cfg=dict(halt=rnd.random()<.5,bleed=rnd.choice([0,0,1,2]),left=rnd.uniform(5,400),keeper=rnd.random()<.6,wright=rnd.random()<.6,gel=rnd.choice([None,0.3]),unk=rnd.uniform(0,5),secs=rnd.randint(60,900),empty=rnd.random()<.15,ho=rnd.random()<.5,strain=rnd.uniform(0,.5),alarm=0)
    got=[]
    for steps in (1,3,cfg["secs"]):
        bed=K.Ctx("inmost",7).bed(mind=False)
        if not cfg["empty"]: bed.put("rested",out=True); 
        bed.run(2*GH); bed.away()
        if cfg["keeper"]: bed.unit("keeper")
        if cfg["wright"]: bed.unit("wright")
        pr,st=bed.dev["proc"],bed.dev["st"]; pr["unkept_h"]=cfg["unk"]
        if cfg["halt"]: pr["halt"]=1; pr["halt_t"]=bed.now-3
        if cfg["bleed"]==2: bed.effect("line_zero:flow:2"); pr["bled_until"]=bed.now+cfg["left"]
        if cfg["bleed"]: st["bleed"]=cfg["bleed"]; pr["cock_t"]=bed.now
        if cfg["empty"] and cfg["ho"]: pr["handover_t"]=bed.now
        n0=bed.gained("lumen"); g0=ECO.stock_of(bed.hive,"gel")
        bed.far(cfg["secs"],steps=steps)
        got.append([round(x,4) for x in (pr["flow"],pr["temper"],bed.gained("lumen")-n0,g0-ECO.stock_of(bed.hive,"gel"),pr["unkept_h"],bool(pr.get("halt")),st["bleed"],st["stop"],st["ho"])])
    off=max(abs(a-b) for g in got[:2] for a,b in zip(g,got[2]))
    if off>.012: bad+=1; print(seed,cfg,got)
print("step fuzz bad",bad)

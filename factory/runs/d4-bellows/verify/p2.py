import sys,os,json,copy,random
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
import kinds as K
from sentient.hollow import economy as ECO, devices as DV
ctx=K.Ctx("bellows",4321)
def head(s): print("\n##",s)
head("one full flask: how many vials, how much ichor")
for crown,stock in ((70,500),(70,80),(130,500),(60,60)):
    bed=ctx.bed(mind=False); bed.free("ichor","stock:ichor")
    bed.dev["proc"]["crown"]=float(crown); bed.hive["eco"]["stock"]["ichor"]=float(stock)
    n0=ECO.stock_of(bed.hive,"ichor"); r=bed.act("vials")
    print(crown,stock,"->",r.ok, getattr(r,"items",None), "bank -",n0-ECO.stock_of(bed.hive,"ichor"),"crown",bed.dev["proc"]["crown"], [ (k,v) for k,v in vars(r).items()] if hasattr(r,"__dict__") else r)
head("backflush: booked as spoiled?")
bed=ctx.bed(mind=False); bed.free("ichor","stock:ichor"); bed.stock("ichor",500.0); bed.dev["proc"]["crown"]=140.0
st0=copy.deepcopy(bed.eco["stats"]); print(bed.act("backflush").ok); 
print("stats before",{k:v for k,v in st0.items() if v}, "after",{k:v for k,v in bed.eco["stats"].items() if v}, "stock",ECO.stock_of(bed.hive,"ichor"), bed.dev.get("tray"))
st0=copy.deepcopy(bed.eco["stats"]); bed.act("puncture"); print("puncture stats",{k:v for k,v in bed.eco["stats"].items() if v})
head("puncture repeat after patch / repeat backflush cycles, tray leftovers")
head("jam + valve: Keeper puts someone in")
bed=ctx.bed(mind=False); her=bed.put("rested"); bed.run(20); print(bed.act("cam").ok, bed.act("valve",0).ok, bed.dev.get("jam"))
bed.run(30); print("withdraw",bed.act("withdraw",0).ok,"free",bed.act("free",0).ok, bed.dev["occ"], bed.dev.get("jam"), bed.dev["proc"].get("valve"))
print("put again:", bed.try_put("rested"), "jam", bed.dev.get("jam"), "running", ECO.running(bed.dev))
head("thirst with cisterns at 0, .5, in game time, fed clamp")
for sat in (0.0,0.3,0.5,1.0):
    bed=ctx.bed(mind=True); her=bed.put("rested"); bed.free("water")
    seen=set(); mx=0
    for i in range(80):
        bed.dev["sat"]={"water":sat}; bed.eco["water_u"]=0.0 if sat==0 else bed.eco["water_u"]
        bed.run(5.0); mx=max(mx,her.body.thirst) if her.n else mx
        seen|={e for e in her.events if isinstance(e,str)}
        if not bed.dev["occ"][0]: break
    print(sat,"max thirst",round(mx,3),"events",sorted(seen),"ichor",round(bed.made("ichor"),1),"sat now",bed.dev["sat"])
head("in/out of the world: blood")
bed=ctx.bed(mind=False); her=bed.put("rested"); b0=her.body.blood; bed.run(60); print("bladder",bed.dev["proc"]["s"][0]["bladder_ml"],"blood",round(b0-her.body.blood,2))
bed.leave(her); bed.far(100,steps=5); print("out: bladder",bed.dev["proc"]["s"][0]["bladder_ml"],"bl",her.med.get("bl"))
bed.come(her); bed.run(5); print("back: missing",round(b0-her.body.blood,2),"bladder",bed.dev["proc"]["s"][0]["bladder_ml"], her.ah.get("ichor_ml"))
bed.let_out(her,"freed"); print("free: missing",round(b0-her.body.blood,2))
head("json roundtrip + vals speed + junk record")
bed=ctx.bed(); her=bed.put("rested"); bed.run(60)
json.dumps(bed.hive); k=bed.k
import time; t=time.perf_counter()
for _ in range(300): k.vals(bed.H,bed.hive,bed.dev,0,her.n,her.sm)
print("vals ms",(time.perf_counter()-t)/300*1000)
bed2=ctx.bed(); her=bed2.put("rested")
bad=0
R=random.Random(9)
J=[None,float("nan"),float("inf"),-1e9,"x",[],{},True,1e300]
for i in range(400):
    b=bed2; k=b.k; d=b.dev; sv=copy.deepcopy((d["proc"],d["st"],d.get("sat"),d.get("p")))
    tgt=R.choice([d["proc"],d["st"],d["proc"]["s"][0]]); key=R.choice(list(tgt)+["crown","valve","short","why","dry"]); tgt[key]=R.choice(J)
    for nm,fn in (("vals",lambda:k.vals(b.H,b.hive,d,0,her.n,her.sm)),("expo",lambda:k.exposure(b.H,b.hive,d,0,her.n,her.sm)),("tick",lambda:k.tick(b.H,b.hive,d,0,her.n,her.ah,1.0,b.now)),("work",lambda:k.work(b.H,b.hive,d,1.0,b.now)),("snap",lambda:k.snap(b.H,d,0,her.n,her.ah)),("bg",lambda:k.bg(b.H,b.hive,d,0,her.nid,her.sm,5.0,b.now))):
        try:
            r=fn()
            if nm in("vals","snap"): json.dumps(r,allow_nan=False)
        except Exception as e:
            bad+=1
            if bad<9: print("junk",nm,key,repr(tgt.get(key) if isinstance(tgt,dict) else None)[:30],type(e).__name__,e)
    d["proc"],d["st"],d["sat"],d["p"]=sv[0],sv[1],sv[2] or {},sv[3] or {}
print("junk failures",bad)

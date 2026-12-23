import sys,os,collections
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
import kinds as K
from sentient.hollow import economy as ECO, devices as DV
ctx=K.Ctx("bellows",77)
print("## natural thirst, nobody sets it; cisterns at sat")
for sat in (0.0,0.3,0.5,0.8,1.0):
    bed=ctx.bed(); her=bed.put("rested"); first=None; th=[]
    for i in range(43):
        for _ in range(10):
            bed.dev["sat"]={"water":sat}; bed.run(1.0)
        if not her.held or her.n is None: break
        th.append(round(her.body.thirst,3))
        if first is None and "dry" in her.events: first=(i+1)*10
    print(sat,"thirst",th[0],th[len(th)//2],th[-1],"held s",len(th)*10,"dry first at",first,"count",collections.Counter(her.events))
print("## 60x stop/flask/dry/still/warm spam: valve opened, restarted repeatedly")
for scale in (1.0,60.0):
    bed=ctx.bed(); her=bed.put("rested"); rs=0; c=collections.Counter()
    for i in range(40):
        if not her.held: break
        if i%4==0: bed.act("valve",0)
        if i%4==2: bed.do("restart")
        her.set(anger=1.0,energy=1.0); bed.dev["sat"]={"water":0.1}; bed.run(scale,scale=scale); c[her.mode]+=1
    print(scale,sum(c.values()),dict(c),collections.Counter(her.events))
print("## unconscious woman: drip")
bed=ctx.bed(); her=bed.put("rested"); bed.run(5); her.set(thirst=0.4)
b=her.body
for a in ("consciousness","conscious","sedation"): print(a,getattr(b,a,None))
for a in ("sedation",):
    if hasattr(b,a): setattr(b,a,1.0)
try: b.consciousness=0.0
except Exception as e: print(e)
r=bed.act("drip",0); print("drip on unconscious ->",r.ok,getattr(r,"why",None),getattr(r,"msg",None))
print("## drip with dry cisterns / while valve open / out of line")
bed=ctx.bed(others=("yoke",)); her=bed.put("rested"); her.set(thirst=0.4); bed.free("water","line:water"); bed.eco["water_u"]=0.0; r=bed.act("drip",0); print(r.ok,vars(r) if hasattr(r,'__dict__') else r, her.body.thirst)
print("## at stops: any act restarts draw?")
bed=ctx.bed(mind=False); her=bed.put("rested"); bed.run(30); her.ah["ichor_ml"]=300.0; bed.run(1)
m=bed.made("ichor")
for v in ("cam","rings","puncture","vials","backflush","retlast","seat"):
    try: r=bed.act(v,0 if v in("retlast","seat") else None); print(v,r.ok)
    except Exception as e: print(v,type(e).__name__,e)
print(bed.do("restart")); bed.run(60); print("made after",bed.made("ichor")-m, her.held, her.ah and her.ah.get("end_t"), bed.now)
print("## save/restore mid-session, burst+punct persistence, 6h mend")
import json,copy
bed=ctx.bed(mind=False); bed.stock("ichor",500.0); bed.dev["proc"]["crown"]=200.0
print(bed.act("backflush").ok,bed.act("puncture").ok); d=json.loads(json.dumps(bed.dev)); print({k:d["proc"].get(k) for k in ("crown","yield","valve")},d["st"])
b0=bed.eco["stats"].get("spoiled"); bed.run(7*50); print(bed.dev["st"], bed.dev["proc"].get("yield"))
print("## backflush with bank < crown, crown 0, bank 0")
for crown,ml in ((200.,50.),(0.,300.),(200.,0.)):
    bed=ctx.bed(mind=False); bed.free("ichor","stock:ichor"); bed.hive["eco"]["stock"]["ichor"]=ml; bed.dev["proc"]["crown"]=crown
    sp=dict(bed.eco["stats"].get("spoiled") or {}).get("ichor",0); r=bed.act("backflush"); print(crown,ml,r.ok,getattr(r,"why",None),"stock",ECO.stock_of(bed.hive,"ichor"),"spoiled",dict(bed.eco["stats"].get("spoiled") or {}).get("ichor",0)-sp,bed.dev["st"].get("back"))
print("## vials, pack / hoard conserve")
bed=ctx.bed(mind=False); bed.free("ichor","stock:ichor"); bed.dev["proc"]["crown"]=299.9; bed.hive["eco"]["stock"]["ichor"]=60.0
r=bed.act("vials"); print(r.ok,getattr(r,"items",None),ECO.stock_of(bed.hive,"ichor"),bed.dev["proc"]["crown"])

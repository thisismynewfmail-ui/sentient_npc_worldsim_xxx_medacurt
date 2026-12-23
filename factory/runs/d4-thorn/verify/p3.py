import sys; sys.path[:0]=["tests","."]
import kinds as K, random
from sentient.hollow import dev_thorn as TH, economy as ECO
GH,DAY=50.,1200.
def ctx(s=4242): return K.Ctx("thorn",s,reach=None)
def lucky(bed): bed.dev["proc"]["s"][0]["lk"]=[.99,.99]
def prime(bed,her):
    now=bed.now; ts=[now-3*DAY]
    ts=[now-6*DAY,now-3*DAY]; her.med["dose"]={"n":2,"t":ts[1],"ts":ts,"peak":now}; her.med["titre"]=.9; her.med.pop("draw_t",None)
    bed.dev["proc"]["s"]=[dict(TH.NOBODY)]
    TH.Thorn.on_enter(bed.k,bed.H,bed.hive,bed.dev,0,her.n,her.ah,now); bed.D.new_session(bed.hive,bed.dev,0,her.med)
print("--- fan in a press"); bed=ctx().bed(mind=False); her=bed.put("rested"); prime(bed,her); bed.run(20)
print(bed.act("fan",0)); bed.run(110); print("air",bed.dev["proc"]["s"][0]["air"],"st.fan",bed.dev["st"]["fan"],bed.act("fan",0))
print("--- fan while waiting"); bed=ctx().bed(mind=False); her=bed.put("rested"); lucky(bed); print(bed.act("fan",0)); bed.run(40); print(bed.dev["proc"]["s"][0]["air"],bed.act("fan",0))
print("--- drain while the last charge is up"); bed=ctx().bed(mind=False); her=bed.put("rested"); lucky(bed); bed.run(38); print(bed.dev["proc"]["s"][0]["w"],bed.dev["proc"]["ch"],bed.act("drain")); bed.run(20); print((her.med.get("dose") or {}).get("n"))
print("--- gall when galls are empty"); bed=ctx().bed(mind=False); her=bed.put("rested"); lucky(bed); bed.run(120); bed.dev["proc"].update(g=0.,gz=bed.now); print(bed.act("gall",0),bed.dev["proc"]["s"][0]["sap"],bed.dev["st"]["gall"])
print("--- stopped/dark dose at fever, unconscious, cut power in press")
bed=ctx().bed(mind=False); her=bed.put("rested"); prime(bed,her); bed.run(30); p=her.med["plasma"]; ECO.halt(bed.dev,"x") if hasattr(ECO,"halt") else bed.effect("jam"); bed.run(60); print("jammed: plasma",p,her.med["plasma"],"held",bed.dev["proc"]["s"][0]["pml"],"ret",bed.act("ret",0)); bed.run(20); print("after",her.med["plasma"],bed.act("withdraw",0),bed.act("free",0),her.ah)
print("--- junk")
bed=ctx().bed(mind=False); her=bed.put("rested"); rnd=random.Random(99); bad=0; n=0
from sentient.core import errors
junk=[None,0,-1,1e308,float("nan"),"x",[],{},["flow",9],["flow",-1],["flow",float("nan")],["flow","a"],[1,2,3],[None]*3,True,"flow","name"]
verbs=list(TH.ROW["verbs"])+["start","","dose","press","branch",None,5,["fan"]]
import io,contextlib
for i in range(6000):
    vb=rnd.choice(verbs); a=rnd.choice(junk); s=rnd.choice([0,0,None,1,-1,"0",7])
    if vb in("free","ov_push","override"): continue
    b4=(dict(bed.dev["proc"]["s"][0]),her.med.get("plasma",0))
    try: bed.act(vb,s,a); n+=1
    except Exception as e: bad+=1; print("EXC",vb,s,a,type(e),str(e)[:100]) if bad<8 else None
    if i%20==0: bed.run(1.)
    if not her.ah: her=bed.put("rested"); 
    if her.body.temp>38.5: print("HOT")
print("junk",n,"exceptions",bad)

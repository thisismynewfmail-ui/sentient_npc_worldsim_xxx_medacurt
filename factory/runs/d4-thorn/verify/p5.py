import sys; sys.path[:0]=["tests","."]
import kinds as K
from sentient.hollow import dev_thorn as TH, economy as ECO, devices as DV
GH,DAY=50.,1200.
def ctx(s=4242): return K.Ctx("thorn",s,reach=None)
print("--- full course cycle on one woman, far (dose, press, booster, press), then she forgets")
bed=ctx().bed(mind=False); her=bed.put("rested",out=True); med=her.med
t0=bed.now
for what,wait in (("dose",0),("press",120),("dose",6),("press",72),("dose",6),("press",72)):
    if what!="dose" or wait: 
        pass
    if wait:
        try: bed.let_out(her,"transfer") if bed.dev["occ"][0] else None
        except Exception as e: print("letout",e)
        d=her.med["dose"]; shift=wait*GH if what=="press" else wait*GH
        # time passes: move her record back instead
        for k in ("t","peak","press","kt"):
            if d.get(k) is not None: d[k]-=shift
        d["ts"]=[x-shift for x in d["ts"]]
        if her.med.get("draw_t") is not None: her.med["draw_t"]-=shift
        her.med["plasma"]=0.; her.med["titre"]=TH.titre_of(d,bed.now)
        try: bed.put(her,out=True)
        except Exception as e: print("put",repr(e)[:200]); break
    bed.dev["proc"]["ch"]=4; before=her.med.get("titre"); m=TH.visit_of(her.med,bed.now); bed.far(290. if what=="dose" else 149.,10)
    d=her.med["dose"]; print(what,"visit",m,"titre",before,"->",her.med.get("titre"),"n",d.get("n"),"k",d.get("k"),"kt",d.get("kt") is not None,"load",round(bed.dev["proc"].get("load",0),2))
print("--- floor eases her at the fever's height; and in a press")
for mode in ("dose",):
    bed=ctx().bed(mind=False); her=bed.put("rested"); bed.dev["proc"]["s"][0]["lk"]=[.99,.99]; bed.run(130)
    her.ah["ease"]=1; t=her.body.temp; m=t
    for _ in range(100):
        bed.run(1.)
        if her.ah: m=max(m,her.body.temp)
    print(mode,"at ease",t,"max",m,"end",her.body.temp,"held",her.ah is not None)
print("--- power off all the way: fever tops")
bed=ctx().bed(mind=False); her=bed.put("rested"); bed.dev["proc"]["s"][0]["lk"]=[.99,.99]; bed.run(60); bed.effect("jam"); top=0
for _ in range(240):
    bed.run(1.); top=max(top,her.body.temp)
print("top",top,"end",her.body.temp)
print("--- 60x")
bed=ctx().bed(mind=False); her=bed.put("rested"); bed.dev["proc"]["s"][0]["lk"]=[.99,.99]; top=0
for _ in range(10):
    bed.run(30.,scale=60.); top=max(top,her.body.temp)
print(top,her.body.temp,(her.med.get("dose") or {}).get("n"),[w for *_,w in bed.events])

import sys; sys.path[:0]=["tests","."]
import kinds as K
from sentient.hollow import dev_thorn as TH
GH,DAY=50.,1200.
def ctx(): return K.Ctx("thorn",4242,reach=None)
def lucky(bed): bed.dev["proc"]["s"][0]["lk"]=[.99,.99]
def flat(m): return {k:m.get(k) for k in ("titre","plasma","draw_t","dose")}
print("--- A: last charge, small steps vs one step")
for ch in (2,1):
  for out,steps in ((False,None),(True,300),(True,7),(True,1)):
    c=ctx(); bed=c.bed(mind=False); bed.dev["proc"]["ch"]=ch
    her=bed.put("rested",out=out)
    if not out: lucky(bed)
    try: bed.stock("towndust")
    except Exception: pass
    if out: bed.far(300.,steps)
    else:
      for _ in range(300): bed.run(1.)
    d=her.med.get("dose") or {}
    print("ch",ch,"out",out,steps,"doses",d.get("n"),"left",bed.dev["proc"]["ch"],"fin",bed.dev["proc"]["s"][0]["fin"],"nd",bed.dev["proc"].get("nd"),[w for *_,w in bed.events][:9])
print("--- B: second press of a course")
c=ctx(); bed=c.bed(mind=False); her=bed.put("rested"); now=bed.now
ts=[round(now-3*DAY-5*DAY,1),round(now-3*DAY,1)]
her.med["dose"]={"n":2,"t":ts[1],"ts":ts,"peak":now,"k":.35,"kt":ts[1]}   # as _dosed leaves it after press 1
her.med["titre"]=TH.titre_of(her.med["dose"],now); her.med.pop("draw_t",None)
bed.dev["proc"]["s"]=[dict(TH.NOBODY)]
TH.Thorn.on_enter(bed.k,bed.H,bed.hive,bed.dev,0,her.n,her.ah,now); bed.D.new_session(bed.hive,bed.dev,0,her.med)
print("before",her.med["titre"],bed.dev["proc"]["s"][0]["mode"])
bed.run(149.); print("after 2nd press",flat(her.med),"load",bed.dev["proc"]["load"],"fin",bed.dev["proc"]["s"][0]["fin"])

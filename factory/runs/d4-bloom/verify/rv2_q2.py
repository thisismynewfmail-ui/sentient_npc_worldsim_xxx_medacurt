import os, sys, traceback
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import dev_bloom as B, economy as ECO
c=K.Ctx("bloom",9)
def donor(bed,h=48,never=True,**o):
    her=bed.put("rested",mob={"t":bed.now-h*50,"n":0,"last":None,"bar":False},**o)
    if never: bed.dev["proc"]["s"][0]["rib"]=1e9
    return her
S=lambda b:b.dev["proc"]["s"][0]
V=lambda b,h:b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
def sec(t):
    def d(f):
        print("==",t)
        try: f()
        except Exception: traceback.print_exc()
    return d
@sec("1 ribs: texts and phase after, lines")
def _():
    bed=c.bed(mind=False); her=donor(bed); bed.run(20); S(bed)["rib"]=S(bed)["h"]+.01
    for i in range(4): bed.run(1); print(V(bed,her)["phase"],bed.dev["st"]["ln"],S(bed)["ml"],bed.k.body_text(her.n,bed.now))
@sec("2 blood conservation over all exits at .15 loss, regen excluded")
def _():
    for w in c.WAYS:
        bed=c.bed(mind=False); her=donor(bed); bed.run(20); her.set(blood_loss=.12); b=her.body.blood+S(bed)["ml"]; bed.let_out(her,w); print(w, round(her.body.blood-b,1) if her.n else her.med.get("bl"))
@sec("3 broken / power off / chill mid ret")
def _():
    bed=c.bed(mind=False); her=donor(bed); bed.run(20); her.set(blood_loss=.12); bed.dev["proc"]["fl"]=[.5,0.,0.,0.,0.]
    t=her.body.blood+S(bed)["ml"]; bed.act("ret",0); bed.run(3); r=bed.act("chill"); bed.run(20); print(r.code,her.body.blood+S(bed)["ml"]-t,S(bed)["ml"],V(bed,her)["phase"])
    for k in ("restart",): print(k, bed.open_chores(), bed.do(k) if k in bed.open_chores() else None)
    bed.run(20); print("after restart, circuit after player's return:",S(bed)["ml"],S(bed)["ret"])
@sec("4 saved ahold without bed key")
def _():
    bed=c.bed(mind=False); her=donor(bed); bed.run(5); her.ah.pop("bed"); print(repr(bed.k.body_text(her.n,bed.now))); bed.run(2); print(her.ah["bed"])
@sec("5 junk proc: s record junk types, fl nested")
def _():
    for junk in ({"mode":5},{"who":7},{"ml":"x"},{"h":float("inf")},{"end":[]},{"lines":None},{"mode":"zzz"}):
        bed=c.bed(mind=False); her=donor(bed); bed.run(20); S(bed).update(junk); bed.run(20); print(junk,S(bed)["mode"],round(S(bed)["ml"]),S(bed)["h"],V(bed,her)["phase"])
@sec("6 lend cap: ml in circuit when full; out-of-world step short vol")
def _():
    bed=c.bed(mind=False); her=donor(bed); bed.run(50); bed.leave(her); bed.far(20,2); her.med.update(bl=.21,bl_t=bed.now); bed.far(20,2); print(S(bed)["mode"],S(bed)["end"],S(bed)["ml"],her.med.get("bl"))
@sec("7 stock empties mid-session with true eating")
def _():
    bed=c.bed(mind=False); her=donor(bed); bed.free("ichor"); bed.hive["eco"]["stock"]["ichor"]=15.0; last=None
    for i in range(200):
        bed.run(1); p=(V(bed,her)["phase"],bed.dev["st"]["sep"],bed.dev["st"]["ln"])
        if p!=last: print(i,p,"stock %.2f"%ECO.stock_of(bed.hive,"ichor"),"plasma",her.med["plasma"],"fl %.3f"%sum(bed.dev["proc"]["fl"]),"ml",round(S(bed)["ml"])); last=p

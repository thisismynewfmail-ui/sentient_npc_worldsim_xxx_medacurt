import os, sys, copy, json
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K, test_hollow_kind as T
from sentient.hollow import dev_bloom as B, economy as ECO, kindspec as KS, devices as DV
def ctx():
    for a in ((("bloom",7),),(("bloom",),)):
        try: return K.Ctx(*a[0])
        except TypeError: pass
c=ctx()
GH=50.
def donor(bed,h=48,never=True,**o):
    her=bed.put("rested",mob={"t":bed.now-h*GH,"n":0,"last":None,"bar":False},**o)
    if never: bed.dev["proc"]["s"][0]["rib"]=1e9
    return her
def S(bed): return bed.dev["proc"]["s"][0]
def P(*a): print(*a)
P("--1 wither and the bank")
bed=c.bed(mind=False); donor(bed); bed.free("bloom"); bed.hive["eco"]["stock"]["bloom"]=4.0
bed.dev["proc"]["fl"]=[0.4,0,0,0,0]; b0=ECO.stock_of(bed.hive,"bloom")
r=bed.act("wither"); P(r.ok,r.code,r.text,"fl",bed.dev["proc"]["fl"],"bank",b0,"->",ECO.stock_of(bed.hive,"bloom"), "cap",ECO.cap_of(bed.hive,"bloom"))
P("--2 rib/stop inside session_done")
for name,setup in (("rib in last seconds",lambda b,s:s.update(h=3.95,rib=3.97)),("chilled just before end",lambda b,s:(s.update(h=3.9),b.dev["st"].update(on=False)))):
    bed=c.bed(mind=False); her=donor(bed); bed.run(30); s=S(bed); setup(bed,s); ml=s["ml"]; l0=her.body.blood_loss; bl=her.body.blood
    bed.k.session_done(bed.H,bed.hive,bed.dev,0,her.nid,her.n,her.sm,bed.now)
    P(name,"ml before",round(ml),"after",round(s["ml"]),"her blood",round(bl),"->",round(her.body.blood),"mode",s["mode"])
    bed.let_out(her,"freed"); P("  after release loss",round(her.body.blood_loss,4),"unreturned ml",round(her.body.blood_max-her.body.blood))
P("--3 yield meter honesty")
bed=c.bed(mind=False); her=donor(bed); her.pin(tense=1.0); bed.run(100); P("tense: fl",sum(bed.dev["proc"]["fl"]), "yield", bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,her.sm)["yield"])
r=bed.act("dial",None,["clamp",0.3]); P(r.code,"clamp .3 at hour 2 -> yield",bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,her.sm)["yield"],"fl",sum(bed.dev["proc"]["fl"]))
P("--4 no ichor: drawn for nothing?")
bed=c.bed(mind=False); her=donor(bed); bed.stock("ichor",0.0); p0=her.med.get("plasma",0); bed.run(205); P("fl",bed.dev["proc"]["fl"],"plasma",p0,her.med.get("plasma"),"n",her.med["mob"])
P("--5 all flasks ripe")
bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]["fl"]=[1.0]*5; p0=her.med.get("plasma",0); i0=bed.used("ichor"); bed.run(205); P("fl",bed.dev["proc"]["fl"],"plasma",p0,her.med.get("plasma"),"ichor",bed.used("ichor")-i0,her.med["mob"])
P("--6 body_text in every phase")
bed=c.bed(mind=False); her=bed.put("rested"); P("before prick:",bed.k.body_text(her.n,bed.now)); 
her2=None
bed=c.bed(mind=False); her=bed.put("rested",mob={"t":None,"n":1,"last":bed.now-100,"bar":True}); P("barred, never drawn now:",bed.k.body_text(her.n,bed.now))
bed=c.bed(mind=False); her=donor(bed); bed.run(20); bed.act("cancel",0); bed.run(20); P("cancelled:",bed.k.body_text(her.n,bed.now)); 
bed=c.bed(mind=False); her=donor(bed); bed.run(20); bed.act("ret",0); bed.run(20); r=bed.act("withdraw",0); P("lines out",r.code,S(bed)["lines"],bed.k.body_text(her.n,bed.now))
P("--7 chill then wth; 8 wither ripe w/ full pack flask")
bed=c.bed(mind=False); donor(bed); bed.dev["proc"]["fl"]=[0.6,0,0,0,0]; bed.act("wither"); r=bed.act("chill"); P(r.code,bed.dev["st"])
bed=c.bed(mind=False); donor(bed); bed.dev["proc"]["fl"]=[1.0,0,0,0,0]; bed.k.work(bed.H,bed.hive,bed.dev,1,bed.now); r=bed.act("flask",None,0); P("flask",r.code,r.text,bed.dev["proc"]["fl"],"bank",ECO.stock_of(bed.hive,"bloom"))
P("--9 chill, restart mid-collect")
bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]["fl"]=[.3,0,0,0,0]; bed.run(50); bed.act("chill"); bed.run(20); P("ml",S(bed)["ml"]); bed.do("restart"); bed.run(20); P("ml",S(bed)["ml"],"mode",S(bed)["mode"])
P("--10 let out by every way: ml")
for w in c.WAYS:
    try:
        bed=c.bed(mind=False); her=donor(bed); bed.run(40); ml=S(bed)["ml"]; l0=her.body.blood_loss; bed.let_out(her,w); P(w,round(ml),"loss",round(l0,3),"->",round(her.body.blood_loss,3) if her.n else ("clock",her.med.get("bl")),"back pain",her.body.parts["back"]["pain"] if her.n else None,her.med.get("mob"),"rec who",S(bed)["who"])
    except Exception as e: P(w,"EXC",repr(e))
P("--11 leave/come mid-collection")
bed=c.bed(mind=False); her=donor(bed); bed.run(40); P(round(S(bed)["ml"]),S(bed)["h"],her.body.blood_loss); bed.leave(her); bed.run(50); P(round(S(bed)["ml"]),S(bed)["h"],her.med.get("bl")); bed.come(her); bed.run(10); P(round(S(bed)["ml"]),S(bed)["h"],her.body.blood_loss)
P("--12 bg one step over all")
bed=c.bed(mind=False); her=donor(bed); bed.leave(her); bed.far(205,1); P(S(bed),her.med.get("bl"),her.med["mob"],bed.dev["proc"]["fl"])

import os, sys, traceback
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import dev_bloom as B, economy as ECO, panel as PN
c=K.Ctx("bloom",9)
def donor(bed,h=48,never=True,**o):
    her=bed.put("rested",mob={"t":bed.now-h*50,"n":0,"last":None,"bar":False},**o)
    if never: bed.dev["proc"]["s"][0]["rib"]=1e9
    return her
S=lambda b:b.dev["proc"]["s"][0]
def sec(t):
    def d(f):
        print("==",t)
        try: f()
        except Exception: traceback.print_exc()
    return d
@sec("A player acts that make room for more: total taken, by act")
def _():
    for fl in ([1,1,1,1,.75],[1,1,1,1,.5]):
        for act in (None,("wither",None),("flask",0),("chill",None)):
            bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]["fl"]=[float(x) for x in fl]; bed.k.work(bed.H,bed.hive,bed.dev,0.0,bed.now)
            bed.run(10); r=None
            if act: 
                e0=bed.k.exposure(bed.H,bed.hive,bed.dev,0,her.n,her.sm)
                r=bed.act(act[0],None,act[1]) if act[1] is not None else bed.act(act[0])
                e1=bed.k.exposure(bed.H,bed.hive,bed.dev,0,her.n,her.sm)
            for i in range(230):
                bed.run(1)
                if act and act[0]=="chill" and i==5 and "restart" in bed.open_chores(): bed.do("restart")
            print(fl,act,r and r.code,"plasma %.4f hb %.4f"%(her.med["plasma"],her.med["hb"]),"n",her.med["mob"]["n"], (e0,e1) if act else "")
@sec("B natural temperature through a session")
def _():
    for o in ({}, {"temp":37.2},{"temp":37.4}):
        bed=c.bed(mind=False); her=donor(bed,**o); hi=0
        for i in range(200):
            bed.run(1); hi=max(hi,her.body.temp)
        print(o,"max temp %.2f"%hi, S(bed)["end"], sum(bed.dev["proc"]["fl"]))
@sec("C step size: bg 1x vs many, with ripening, rib, glass")
def _():
    for lab,setup in (("plain",lambda b:None),("rib",lambda b:S(b).update(rib=1.7)),("glass",lambda b:b.dev["proc"].update(fl=[1.,1.,1.,.9,.6]))):
        for n,dt in ((1,250),(25,10),(250,1)):
            bed=c.bed(mind=False); her=donor(bed); setup(bed); bed.leave(her); bed.far(dt*n,n) 
            print(lab,n,dt,"plasma",her.med.get("plasma"),"fl %.3f"%(sum(bed.dev["proc"]["fl"])+B.CELLS_H*(bed.dev["proc"]["pend"]+S(bed)["pend"])),her.med["mob"],"ml",S(bed)["ml"],"ichor %.1f"%bed.used("ichor"))
@sec("D low ichor partial")
def _():
    for sat in (0.5,2.0,10.0,30.0):
        bed=c.bed(mind=False); her=donor(bed); bed.stock("ichor",sat); ph=set()
        for i in range(210):
            bed.run(1); ph.add(bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,her.sm)["phase"])
        print(sat,"plasma",her.med["plasma"],"fl",sum(bed.dev["proc"]["fl"]),"ichor left",ECO.stock_of(bed.hive,"ichor"),her.med["mob"]["n"],ph)
@sec("E stops then every verb")
def _():
    for kw in ({"temp":37.6},{"blood_loss":0.21}):
        for v,a in (("wither",None),("flask",0),("chill",None),("dial",["clamp",.5]),("ease",None),("cancel",None),("ret",None)):
            bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]["fl"]=[1.,.3,0.,0.,0.]; bed.run(20); her.set(**kw); bed.run(2)
            slot=0 if v in("ease","cancel","ret") else None
            r=bed.act(v,slot,a) if a is not None else bed.act(v,slot)
            her.set(temp=37.0, blood_loss=0.05); p=her.med["plasma"]
            if "restart" in bed.open_chores(): bed.do("restart")
            bed.run(60); print(kw,v,r.code,"plasma %+.5f"%(her.med["plasma"]-p),S(bed)["mode"],S(bed)["ml"])
@sec("F re-entry: same woman, stop then again")
def _():
    bed=c.bed(mind=False); her=donor(bed); bed.run(3); her.set(temp=37.8); bed.run(3); print(S(bed)["mode"],S(bed)["end"],S(bed)["h"],her.med["mob"]); her.set(temp=36.9); bed.run(40); print(S(bed)["mode"],her.held)
@sec("G eased")
def _():
    bed=c.bed(mind=False); her=donor(bed); bed.run(30); her.ah["ease"]=True; her.ah.pop("bed",None); bed.k.ease(bed.H,bed.hive,bed.dev,0,her.n,her.ah,1.0,bed.now); print(bed.dev["st"],bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,her.sm)["phase"],her.body.blood_loss)

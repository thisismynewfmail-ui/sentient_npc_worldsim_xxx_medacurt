import os; exec(open(os.path.dirname(__file__)+"/probe1.py").read().split('if __name__')[0])
from sentient.hollow import devices as D
def TR():
    c=ctx(); b=c.bed(); TA.plain(b); w=b.woman("rested"); print([p for p,_ in D.body_parts(w.n.body)])
    for part in [p for p,_ in D.body_parts(w.n.body) if p not in A.LIMB]:
        b=c.bed(); TA.plain(b); b.tray("clotsilk",3.); w=b.woman("rested"); p=w.n.body.parts[part]; p["bleed"]=.5; p["infect"]=.5; b.put(w,slot=0); b.run(8); print(part,"dressed",p.get("dressed"),"bleed",round(p["bleed"],3),"infect",round(p["infect"],3),"silk",b.tray("clotsilk"),"events",sorted(b.words()),"limb label",b.k.vals(b.H,b.hive,b.dev,0,w.n,{})["limb"])
def U8():
    # the runner's own U8 pattern, with a hurt patient and a healer (1200 s)
    for steps in (1,1200):
        c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin","r_forearm","l_forearm","r_shin"); h=b.woman("rested"); h.n.skills["medicine"]=.8; b.put(h,slot=1); b.run(2); TA.rec(b)["cast"]=True; b.leave(her); b.leave(h); b.far(1200,steps); print(steps,{k:round(v[4],4) for k,v in TA.rec(b)["inj"].items()},her.sm["med"].get("inj"),"st.knit",b.dev["st"]["knit"])
    for steps in (1,1200):
        c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); b.run(2); TA.rec(b)["cast"]=True; b.leave(her); b.far(1200,steps); print("no healer",steps,TA.rec(b)["h"],TA.rec(b)["inj"],her.sm["med"].get("bone"))
def SC():
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); h=b.woman("rested"); h.n.skills["medicine"]=.8; b.put(h,slot=1); TA.to_knit(b); 
    for hide in (0.,1.):
        h.pin(hide=hide); m=ECO.study(b.hive,"medicine"); b.run(GH/2); print("hide",hide,ECO.study(b.hive,"medicine")-m)
    print("released healer", b.release(h)); print("released patient", b.release(her), her.med.get("inj"), b.fx())
def FAST():
    # 60x real-time: event floors
    for sc in (1,60,200):
        c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin","r_forearm","l_thigh",bleed=.1); h=b.woman("rested"); h.n.skills["medicine"]=.8; b.put(h,slot=1); b.stock_for("resin")
        t0=b.H.s.tick_n
        for i in range(14):
            b.run(GH,scale=sc); b.do("resin") if "resin" in b.open_chores() else None
        from collections import Counter
        print("scale",sc,"real s",(b.H.s.tick_n-t0)/20,Counter(w for _,_,w in b.events),"breaks",TA.rec(b)["inj"])
if __name__=="__main__":
    for f in (sys.argv[1:] or ["TR","U8","SC","FAST"]):
        print("==",f)
        try: globals()[f]()
        except Exception: traceback.print_exc(limit=-3,file=sys.stdout)

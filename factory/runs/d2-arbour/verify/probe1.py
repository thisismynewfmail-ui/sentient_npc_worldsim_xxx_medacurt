import sys, os, math, traceback, random, copy, json
R=os.getcwd(); sys.path[:0]=[R, R+"/tests"]
import test_hollow_kind as TK
import kinds as K
from kinds import arbour as TA
from sentient.hollow import dev_arbour as A, economy as ECO, background as BG, cantor as CA, panel as P
GH=A.GH
def ctx(s=5): 
    return K.Ctx('arbour',s)
def P1():
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); 
    her.n.body.parts["r_forearm"]["bleed"]=0.4
    b.run(2); b.leave(her); b.far(20*GH,20)
    print("far record", TA.rec(b)["inj"], TA.rec(b)["ph"], "med.inj", her.sm["med"].get("inj"))
    r=b.device("rest"); print("moved far to rest:", b.D.put_record(her.nid,r["id"],None,by="a1",how="keeper"))
    b.come(her); b.run(3); p=her.n.body.parts
    print("back in the world in the niche: frac", p["l_shin"]["frac"], "bleed", p["r_forearm"]["bleed"], p["r_forearm"].get("dressed"), her.n.d["med"].get("inj"))
def P1b():
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); b.run(2); b.leave(her); b.far(20*GH,20)
    b.D.release_record(her.nid,"freed","p"); b.come(her); print("released out of world, frac:", her.n.body.parts["l_shin"]["frac"])
def P2():
    for st in (1,12,120):
        c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin","r_forearm"); h=b.woman("rested"); h.n.skills["medicine"]=.8; b.put(h,slot=1); b.run(2)
        TA.rec(b)["cast"]=True
        m=ECO.study(b.hive,"medicine"); b.leave(her); b.leave(h); b.far(16*GH,st)
        print("far steps",st,"learned",round(ECO.study(b.hive,"medicine")-m,4),"strain",h.sm["med"].get("strain"),"bone",her.sm["med"].get("bone"),"inj",her.sm["med"].get("inj"),TA.rec(b)["h"])
def P3():
    c=ctx(); b=c.bed(); TA.plain(b); her=b.woman("rested"); p=her.n.body.parts["l_thigh"]; p["bleed"]=.6; p["dressed"]=True
    b.put(her,slot=0)
    for i in range(6):
        b.run(20); print("predressed wound t",(i+1)*20,"bleed",round(p["bleed"],3),"blood",round(her.n.body.blood,3),"mended",her.ah.get("mended") if her.ah else None,TA.rec(b)["ph"])
def P4():
    c=ctx(); b=c.bed(); TA.plain(b); b.tray("clotsilk",0); b.stock("clotsilk",0); her=b.woman("rested"); TA.hurt(her,"l_shin",bleed=.3); b.put(her,slot=0); b.run(10); print("no silk:", her.n.body.parts["l_shin"]["dressed"], "debt", b.eco["debt"])
    # a wound got during the knit
    b.run(40); print("ph",TA.rec(b)["ph"]); q=her.n.body.parts["l_forearm"]; q["bleed"]=.5; b.tray("clotsilk",4); b.run(GH); print("new wound while knitting, 1gh later dressed:",q["dressed"],q["bleed"])
def P5():
    c=ctx(); b=c.bed(); TA.plain(b); b.stock("medicine",9.); her=TA.patient(b,"l_shin"); b.tray("clotsilk",1); b.tray("medicine",0); 
    b.stock_for("carry"); m=b.used("medicine"); print("carry",b.do("carry"),"tray",b.dev["tray"],"used med",b.used("medicine")-m, "tray made/lost items?")
    print("loot", bool(b.act("splint")), [i for i in b.items][-1:])
def P6():
    c=ctx(); bad=0; rnd=random.Random(99); junk=[None,[],{},"x",-1,1e9,float("nan"),float("inf"),True,[[]],{"a":1},[1,2],{"l_shin":None},{"l_shin":[1]},{"l_shin":[True,0,0,False,"x"]},{"zz":[True,0,0,False,0.1]},"set","knit","feel"]
    keys=list(A.FRESH); seen={}
    for i in range(1200):
        b=None
        if i%40==0:
            base=c.bed(); TA.plain(base); h0=TA.patient(base,"l_shin"); h1=base.put("rested",slot=1); base.run(40)
        b=base.twin(); s=b.dev["proc"]["s"][rnd.choice([0,0,0,1])]
        w=rnd.random()
        what=None
        if w<.75: k=rnd.choice(keys); v=copy.deepcopy(rnd.choice(junk)); s[k]=v; what=(k,v)
        elif w<.85: v=copy.deepcopy(rnd.choice(junk)); b.dev["proc"]["s"]=v; what=("s",v)
        elif w<.92: v=copy.deepcopy(rnd.choice(junk)); b.dev["tray"]=v; what=("tray",v)
        else: v=copy.deepcopy(rnd.choice(junk)); list(b.women.values())[0].med["inj"]=v; what=("med.inj",v)
        k=b.k; H=b.H; n=b.women[h0.nid].n; ah=n.d["ahold"]
        for nm,f in (("tick",lambda:k.tick(H,b.hive,b.dev,0,n,ah,1.0,b.now)),("work",lambda:k.work(H,b.hive,b.dev,1.0,b.now)),("vals",lambda:k.vals(H,b.hive,b.dev,0,n,{})),("expo",lambda:k.exposure(H,b.hive,b.dev,0,n,{})),("bg",lambda:k.bg(H,b.hive,b.dev,0,h0.nid,b.H.s.npcs.index[h0.nid],50.,b.now)),("bg1",lambda:k.bg(H,b.hive,b.dev,1,h1.nid,b.H.s.npcs.index[h1.nid],50.,b.now))):
            try: f()
            except Exception as e:
                seen.setdefault((nm,what[0],type(e).__name__),(repr(what[1]),str(e)[:80], traceback.extract_tb(e.__traceback__)[-1].lineno))
    print("junk-save crashes",len(seen)); [print("  ",k,v) for k,v in sorted(seen.items(),key=str)]
def P7():
    # junk player messages
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); b.run(14)
    for v in ("guide","draught","warm","cage","bands","fingers","free","pour","cast","resin","restart","rekey","splint","silk"):
        for a in (None,float("nan"),float("inf"),-5,99,"x",[],[.1],[1,2,3],{"a":1},[float("nan"),0]):
            try: r=b.act(v,0,a)
            except Exception as e: print("CRASH",v,a,repr(e)); continue
        print(v, r.ok, r.code, r.text, "q",TA.rec(b).get("q"), "bands",TA.rec(b).get("bands"))
def P8():
    c=ctx(); b=c.bed(); TA.plain(b); h=b.woman("rested"); TA.hurt(h,"l_shin"); 
    r=b.device("rest"); b.put(TA.patient.__globals__['hurt'](b.woman("rested"),"r_shin"),slot=0); print("slot for 2nd injured:", b.D.free_slot(b.dev, h.nid), "refusal", b.try_put(h)); print(h.slot)
    b.run(5); print("ah hurt",h.ah.get("hurt")); print("chore patient help", b.k._helper(b.H,b.dev))
def P9():
    # opened by the player and left, still held: machine closes again; emergency then
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); b.run(5)
    b.k.emergency(b.H,b.hive,b.dev,0); print("emerg", TA.rec(b)["bands"], her.dev is not None); b.run(2.2*GH); print("after 2.2gh bands", TA.rec(b)["bands"], TA.rec(b)["ph"])
def P10():
    # sleeping/unconscious or silent healer near; healer not healer at all
    c=ctx(); b=c.bed(); TA.plain(b); TA.patient(b,"l_shin"); h=b.woman("rested"); h.n.skills["medicine"]=0.0; b.put(h,slot=1); TA.to_knit(b); m=ECO.study(b.hive,"medicine"); b.run(GH); print("medicine learned from a healer with NO skill", ECO.study(b.hive,"medicine")-m)
def P11():
    # power out
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); 
    for band in ("dim","shed","release","failed"):
        b.band(band); r0=copy.deepcopy(TA.rec(b)); b.run(30); print(band,"running",ECO.running(b.dev),"factor",ECO.power_factor(b.hive,b.dev,ECO.row("arbour")),"ph",TA.rec(b)["ph"],"held",her.dev is not None,"st",{k:b.dev["st"][k] for k in("lim","knit","cg","fing")})
        if her.dev is None: break
def P12():
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); TA.to_knit(b); b.run(5*GH)
    b.run(4*GH); print("whole", not her.n.body.parts["l_shin"]["frac"], "hurt",her.ah.get("hurt"),"mended",her.ah.get("mended"),"sed",round(her.n.body.sedation,3),"text",b.k.body_text(her.n,b.now)); print("exit rule", [ (e[1]) for e in K.KS.SPECS["arbour"]["exit"] if b.holds_true(e[0],0)])
if __name__=="__main__":
    for f in (sys.argv[1:] or ["P1","P1b","P2","P3","P4","P5","P6","P7","P8","P9","P10","P11","P12"]):
        print("==",f)
        try: globals()[f]()
        except Exception: traceback.print_exc(limit=-4,file=sys.stdout)

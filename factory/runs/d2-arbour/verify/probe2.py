import os; exec(open(os.path.dirname(__file__)+"/probe1.py").read().split('if __name__')[0])
from sentient.hollow import panel_math as PM, cantor as CT
def G():
    for a in (None,float("nan"),-5,99,"x",[.1],[0,0],[1,1],[.5,.5],[1,2,3],[float("nan"),0],[1e9,-3],{"a":1},True):
        c=ctx(); b=c.bed(); TA.plain(b); TA.patient(b,"l_shin"); b.run(14); r=b.act("guide",0,a); print("guide",a,r.ok,r.code,r.text,"q",TA.rec(b)["q"],"clue",b.dev["st"]["clue"])
    c=ctx(); b=c.bed(); TA.plain(b); TA.patient(b,"l_shin"); b.run(14); cl=b.dev["st"]["clue"]; cl=cl.get("set") if isinstance(cl,dict) else cl; print(cl)
    r=b.act("guide",0,cl); print("exact",r.ok,r.text,TA.rec(b)["q"])
    r=b.act("guide",0,[1-x for x in cl]); print("then poor",r.ok,TA.rec(b)["q"])
def W():
    for kind in ("arbour","cradle"):
        for band in ("full","dim","shed","release","failed"):
            c=ctx(); b=c.bed(); TA.plain(b); d=b.dev if kind=="arbour" else b.device("cradle"); b.band(band); b.run(5); print(kind,band,ECO.running(d),ECO.power_factor(b.hive,d,ECO.row(kind)),ECO.rate(b.hive,d))
def S():
    # step independence with a healer over 1200 s (U8's step), and with infection
    for st in (1,4,24,1200):
        c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin","r_forearm"); her.n.body.parts["l_shin"]["infect"]=.6; h=b.woman("rested"); h.n.skills["medicine"]=.8; b.put(h,slot=1); b.run(2); TA.rec(b)["cast"]=True; b.leave(her); b.leave(h)
        b.far(600,st); print(st,TA.rec(b)["inj"],b.dev["st"]["knit"],ECO.study(b.hive,"medicine"))
def C():
    # the hive's own way: a far patient mended, the Cantor's move out, then seen
    from sentient.hollow import cantor
    c=ctx(); b=c.bed(); TA.plain(b); r=b.device("rest"); her=TA.patient(b,"l_shin"); b.run(2); b.leave(her); b.far(14*GH,14); print("ask",cantor._cs(b.hive)["ask"])
def D():
    # chore resin in a far hive; stolen medicine for a break when the vault holds only its reserve
    c=ctx(); b=c.bed(); b.nominal(); her=TA.patient(b,"l_shin"); b.run(40); print("x",TA.rec(b)["x"],b.used("medicine"), "tray", b.dev["tray"])
def T():
    # the healer when no patient on the board; and hurt/ill healer
    c=ctx(); b=c.bed(); TA.plain(b); h=b.put("rested",slot=1); b.run(5*GH,step=2.); print("healer alone 5gh: spell",h.ah.get("spell"),"strain",h.med.get("strain"),"learned",ECO.study(b.hive,"medicine"),[e[1] for e in K.KS.SPECS["arbour"]["exit"] if b.holds_true(e[0],1)])
def E():
    # exposure vs actual: ache the set gives
    for q in (0,.5,1.):
        c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin","r_forearm"); 
        for p in her.n.body.parts.values(): p["pain"]=0
        b.run(12); TA.rec(b)["q"]=q; e=b.k.exposure(b.H,b.hive,b.dev,0,her.n,{}); tot=0
        b.run(25,until=lambda x:TA.rec(b)["ph"]=="knit"); print("q",q,"exposure",e,"pain in limb",her.n.body.parts["l_shin"]["pain"],her.n.body.parts["r_forearm"]["pain"], TA.rec(b)["part"])
def I():
    # the player's draught, warm, cage; then the hive: is care kept?
    c=ctx(); b=c.bed(); TA.plain(b); b.stock("medicine",12.); b.free("medicine"); b.eco["stock"]["medicine"]=12.; her=TA.patient(b,"l_shin","r_forearm"); her.n.body.temp=35.5; b.run(45)
    p0={k:v["pain"] for k,v in her.n.body.parts.items() if v["pain"]}; print("pain",her.n.body.pain,p0); r=b.act("draught",0); print(r.ok,r.text,b.eco["stock"]["medicine"],{k:v["pain"] for k,v in her.n.body.parts.items() if v["pain"]}); r=b.act("warm",0); print(r.ok,r.text,her.n.body.temp); r=b.act("warm",0); print("cd",r.ok,r.code)
    print("offers",sorted((v,s) for v,s in b.offers(0)))
def F():
    # unmended healer hides; far hide constant
    c=ctx(); b=c.bed(); TA.plain(b); her=TA.patient(b,"l_shin"); b.run(200*1,step=1.); print("override"); 
    r=b.act("override",0); print(r.ok,r.code,r.text,her.dev, TA.rec(b)["bands"])
for f in (sys.argv[1:] or ["G","W","S","C","D","T","E","I","F"]):
    print("==",f)
    try: globals()[f]()
    except Exception: traceback.print_exc(limit=-3,file=sys.stdout)

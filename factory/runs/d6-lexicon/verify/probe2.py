import sys,os,traceback
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import kinds as K
from sentient.hollow import dev_lexicon as LX, economy as ECO, logistics as LG, panel as P, devices as D
from sentient.core import errors
from kinds.lexicon import goods
from sentient.items import items as I
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 7
GH=50.0
def ctx(): return K.Ctx("lexicon",SEED)
def P_(n):
    def deco(f):
        print("=====",n)
        try: f()
        except Exception: traceback.print_exc(limit=6,file=sys.stdout)
    return deco
def bed(c=None,**k):
    b=(c or ctx()).bed(**k); LG.hoard_add(b.hive,goods(8),"haul"); b.unit("drone"); return b
def lex(b): return dict(b.eco["study"]["lexicon"])


@P_("P4 products")
def _():
    b=ctx().bed(mind=False)
    for k in sorted(LG.PRODUCT):
        b.hive["vault_q"]=[]; LG._st(b.hive)["sorted"]=0
        LG.hoard_add(b.hive,[{"k":k,"n":1,"owner":"wA0"}],"haul"); it=dict(LX.waiting(b.hive)[0][1])
        r=LG.hoard_route(b.hive,1,by="lexicon"); print(k,"| tray says:",LX.WHERE[LX.route_of(it)],"| really:",[x["to"] for x in r])

@P_("P2 eased by flag")
def _():
    b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(5)
    l0=lex(b);n0=b.dev["proc"].get("n",0);m=h.med["hoarse"]
    b.k.tick; h.ah["ease"]=True
    from sentient.hollow import economy as E
    occ=E.occ_of(b.H,b.dev); print("occ failing",[o["failing"] for o in occ.get(b.dev["id"],[])])
    b.k.work(b.H,b.hive,b.dev,10.0,b.now+10); print("lex",l0,lex(b),"n",n0,b.dev["proc"].get("n"))

@P_("creative mode: every sabotage, take and free raises nothing, later either")
def _():
    from sentient.hollow import alarm as AL
    for v,arg in (("salt",None),("take",0),("plug",None),("wedge",None),("swap",None),("free",None)):
        for hid in (False,True):
            b=bed(mind=False); b.equip(); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(8)
            was=AL.player_hidden
            AL.player_hidden=lambda s,hid=hid: hid
            try:
                a0=b.hive.get("alarm",0); 
                if v=="free": r=b.release(h)
                else: r=b.act(v,None,arg)
                b.run(30)
                print(v,"hidden" if hid else "seen",getattr(r,"ok",r),getattr(r,"code",""),"alarm",a0,b.hive.get("alarm"),"sabo",b.dev.get("sab") or b.dev["proc"].get("sab"))
            finally: AL.player_hidden=was

@P_("take: a stack, junk indexes, the same index until bare; conservation")
def _():
    b=ctx().bed(mind=False); b.equip(); q=[{"k":"bread","n":9,"owner":"wA"},{"k":"coin_purse","n":1,"coins":6,"owner":"wB"},{"k":"iron_knife","n":1,"owner":"wC"}]
    LG.hoard_add(b.hive,q,"haul"); b.do("carry"); b.run(1)
    for a in (99,-1,2.5,"0","x",None,True,float("nan"),[0],{"i":0}):
        r=b.act("take",None,a); print("  arg",repr(a),r.ok,r.code,sum(s["n"] for s in b.hive["vault_q"]))
    for i in range(5):
        r=b.act("take",None,0); b.wait(2); print("  take 0:",r.ok,r.text,"q",b.dev["st"]["q"],"load",b.dev["proc"].get("load"),[(s["k"],s["n"]) for s in b.hive["vault_q"]])

@P_("in the world: 1 s steps, 20x, 60x; and out")
def _():
    for sc in (1.0,20.0,60.0):
        b=bed(mind=False); b.away(); h=b.put("rested"); b.run(2*GH,scale=sc); print(sc,lex(b),round(h.med["hoarse"],4),b.dev["proc"]["n"],b.dev["proc"]["tot"])
    for n in (1,10,100):
        b=bed(mind=False); b.away(); h=b.put("rested",out=True); b.far(2*GH,n); print("far",n,lex(b),h.sm["med"].get("hoarse"),b.dev["proc"]["n"],b.dev["proc"]["tot"])

@P_("the rested voice across long steps; rest pressed, then far")
def _():
    for n in (1,3,40):
        b=bed(mind=False); b.away(); h=b.put("rested",out=True); b.dev["proc"]["rest_until"]=b.now+70; b.far(2*GH,n); print(n,lex(b),h.sm["med"].get("hoarse"),b.dev["proc"]["n"])

@P_("swap with a stack")
def _():
    b=ctx().bed(mind=False); b.away(); LG.hoard_add(b.hive,[{"k":"bread","n":9,"owner":"wA"}]+[{"k":"iron_knife","n":1,"owner":"w%d"%i} for i in range(9)],"haul"); h=b.put("rested")
    b.dev["proc"].update(swap=12,load=12); b.run(GH); print("n",b.dev["proc"]["n"],b.dev["proc"]["tot"],"swap left",b.dev["proc"]["swap"],"sorted",LX._sorted(b.hive),"food",ECO.stock_of(b.hive,"food"))

@P_("the dial")
def _():
    b=bed(mind=False); h=b.put("rested"); b.run(5)
    for a in (0.4,0.9,0.1,"x",None,1.0,2.0,float("nan")):
        r=b.act("dial",None,{"id":"pace","v":a}); r2=b.act("dial",None,["pace",a]); print(a,r.ok,r.code,r2.ok,r2.code,LX.pace(b.dev))
    m=h.med["hoarse"]; b.run(10); print("hoarse in 10 s",h.med["hoarse"]-m,"exposure",b.k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm))

@P_("at her stop: no player's act sets the horn on her again")
def _():
    b=bed(mind=False); b.equip(); h=b.put("rested"); h.set(hoarse=0.6); b.run(3)
    for v,a in (("salt",None),("take",0),("rest",None),("water",None),("swap",None),("wedge",None)):
        r=b.act(v,None,a); b.run(3); print(v,r.ok,h.med["hoarse"],lex(b))
    b.run(60); print(h.med["hoarse"],h.held)

@P_("a quiet or lying woman's session is noted as her best")
def _():
    b=bed(mind=False); h=b.put("rested"); h.pin(silence=1.0,lie=1.0); b.run(3*GH+5,scale=5.0); print("held",h.held,b.hive.get("notes"))

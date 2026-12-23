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

@P_("P1 unconscious woman, player near")
def _():
    b=bed(mind=True); b.equip(); h=b.put("rested"); b.dev["proc"]["load"]=12
    b.run(5); h.set(sedation=0.95); h.body.consciousness=0.05
    l0=lex(b); m0=h.med["hoarse"]; n0=b.dev["proc"].get("n",0)
    for i in range(20):
        h.body.consciousness=0.05; b.run(1)
    print("uncon",h.body.unconscious,"mode",h.mode,"lex",l0,"->",lex(b),"hoarse",m0,h.med["hoarse"],"named",n0,b.dev["proc"].get("n"),b.dev["proc"].get("ans",[])[-2:])
    print("offers",[o for o in b.offers() if o=="water" or (isinstance(o,(list,tuple,dict)) and "water" in str(o))][:3])
    h.body.consciousness=0.05; h.body.thirst=0.4; r=b.act("water"); print("water on unconscious:",r.ok,r.code,r.text,h.body.thirst)
    v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); print("panel word:",v["word"],v["asks"],v["horn"])

@P_("P2 eased")
def _():
    b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(5)
    h.set(blood=0.72) if False else None
    h.body.blood=h.body.blood_max*0.70
    l0=lex(b);n0=b.dev["proc"].get("n",0);m=h.med["hoarse"]
    b.run(10); print("ease",h.ah.get("ease"),"lex",l0,lex(b),"n",n0,b.dev["proc"].get("n"),"hoarse",m,h.med["hoarse"])

@P_("P3 salt again and again")
def _():
    b=bed(mind=False); b.away(); h=b.put("rested"); b.run(3*GH-5); 
    b.eco["study"]["lexicon"]["other"]=0.6
    b.come_near(); print("before",lex(b))
    for i in range(4):
        r=b.act("salt"); print(i,r.ok,r.code,r.text,lex(b),"rec",b.dev["proc"].get("rec")); b.run(2); b.wait(3)

@P_("P4 the hive's own products on the tray")
def _():
    b=ctx().bed(mind=False)
    for k in sorted(LG.PRODUCT)[:40]:
        it={"k":k,"n":1}
        print(k,LG.klass(it),"tray says",LX.WHERE[LX.route_of(it)],"| really", end=" ")
        b2=b; b.hive["vault_q"][:]=[]; LG._st(b.hive)["sorted"]=0
        LG.hoard_add(b.hive,[dict(it)],"haul"); r=LG.hoard_route(b.hive,1,by="lexicon"); print([x["to"] for x in r])

@P_("P5 spoken naming")
def _():
    import collections
    bad=collections.Counter(); ex={}
    for k,d in I.ITEMS.items() if hasattr(I,"ITEMS") else []:
        if LG.klass({"k":k}) is None: continue
        for t in range(12):
            w=LX.town_word("t%d"%t,k)
            for tpl in LX.NAMING:
                s=tpl.format(thing=LX.thing_name(k),word=str(w).replace("a ","",1) if str(w).startswith("a ") else w)
                import re
                for name,rx in (("a an",r"\ba an?\b"),("a+vowel",r"\b[Aa] [aeiou]"),("plural",r"\b[Aa] (vittles|clippers|snips|two-knives|chinks|leaves|irons|duds|Sunday things|hemp|stuff|brass|tackle|gear|yardage|clutter|market-silver|doctor's stuff|coins)\b")):
                    if re.search(rx,s): bad[name]+=1; ex.setdefault(name,set()).add(s)
                bad["all"]+=1
    print(bad); [print(n,sorted(v)[:6]) for n,v in ex.items()]

@P_("P23 silent woman: what the panel says she named")
def _():
    b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; h.pin(silence=1.0); b.run(20)
    v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); print("silence",h.ah.get("silence"),v["answers"]); print([e for e in (b.dev.get("log") or [])][-4:])

@P_("P6 power")
def _():
    b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(3)
    for band in ("full","dim","shed","release","failed"):
        try:
            b.band(band); b.run(2); l=sum(lex(b).values()); m=h.med["hoarse"]; b.run(10); print(band,"rate",round(b.rate(),3),"lex+",round(sum(lex(b).values())-l,5),"hoarse+",round(h.med["hoarse"]-m,5), b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["word"])
        except Exception as e: print(band,repr(e))

@P_("P9 junk in a save")
def _():
    import copy
    n0=len(getattr(errors,"LOG",[]) or [])
    for name,junk in [("lexicon_lie",[]),("lexicon_lie","x"),("lexicon_lie",{"t":"x"}),("lexicon_by",[]),("lexicon_by",7)]:
        b=bed(mind=False); h=b.put("rested"); h.pin(lie=1.0); b.dev["proc"]["load"]=12; b.eco[name]=junk
        try: b.k.work(b.H,b.hive,b.dev,5.0,b.now+5); print("eco",name,repr(junk),"ok",type(b.eco[name]).__name__)
        except Exception as e: print("eco",name,repr(junk),"RAISES",repr(e))
    for key in ("load","load_t","acc","n","rec","rec_t","lie","town","ans","tot","cur","voice","swap","rest_until","salted_t","hush_t","halt_t","want","log"):
        for junk in (None,"x",[],{}, [1,"a"],-5,1e308,float("nan"),True):
            for mode in ("run","off"):
                b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(2); b.dev["proc"][key]=junk
                if mode=="off": b.dev["st"]["on"]=False
                try:
                    now=b.now
                    b.k.work(b.H,b.hive,b.dev,1.0,now+1); b.k.tick(b.H,b.hive,b.dev,0,h.n,h.ah,1.0,now+1); b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); b.k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm)
                except Exception as e: print("proc",key,repr(junk),mode,"RAISES",repr(e)[:100], traceback.extract_tb(e.__traceback__)[-1][1:3])

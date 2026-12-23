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


@P_("60x with real-game steps of 3 clock s")
def _():
    for sc,st in ((60.0,3.0),(60.0,30.0),(200.0,10.0)):
        b=bed(mind=False); b.away(); h=b.put("rested"); b.run(2*GH,scale=sc,step=st); print(sc,st,lex(b),round(h.med["hoarse"],4))

@P_("take with load; stacks; who the log names")
def _():
    b=ctx().bed(mind=False); b.equip(); q=[{"k":"bread","n":9,"owner":"wA"},{"k":"coin_purse","n":1,"coins":6,"owner":"wB"},{"k":"iron_knife","n":1,"owner":"wC"}]
    LG.hoard_add(b.hive,q,"haul"); b.dev["proc"]["load"]=12; b.run(1)
    pan=b.panel(); 
    for a in (99,-1,2.5,"0","x",None,True,float("nan"),[0]):
        r=b.act("take",None,a); print("  arg",repr(a),r.ok,r.code,sum(s["n"] for s in b.hive["vault_q"]))
        if r.ok: LG.hoard_add(b.hive,[{"k":"apple","n":1,"owner":"wA"}],"haul"); b.run(1)
        b.wait(2)
    for i in range(4):
        r=b.act("take",None,0); b.wait(2); print("  take 0:",r.ok,r.text,"q",b.dev["st"]["q"],"load",b.dev["proc"].get("load"),[(s["k"],s["n"]) for s in b.hive["vault_q"]])
    import json; m=[json.dumps(x,default=str) for x in b.sent if "missing" in json.dumps(x,default=str) or "absent" in json.dumps(x,default=str)]
    print("log",m[:3], b.dev.get("log"), [k for k in b.dev])

@P_("her speech aloud")
def _():
    b=bed(mind=True); h=b.put("rested"); b.dev["proc"]["load"]=12; h.pin(silence=0.0)
    b.run(150,scale=1.0)
    print(h.said if not callable(h.said) else h.said())

@P_("salt far: 40 real seconds of clicking")
def _():
    b=bed(mind=False); h=b.put("rested"); b.eco["study"]["lexicon"].update(a=0.9,t1=0.9); b.run(5); n=0
    for i in range(40):
        r=b.act("salt"); n+=bool(r.ok); b.run(1)
    print("salted",n,"times in 40 s:",lex(b))

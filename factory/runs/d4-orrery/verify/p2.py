from h import *
GH=50.0
c=ctx()
def cons(b,h):
    """her blood + bowl"""
    B=h.body.blood if h.n else None
    return B
print("== pack full")
b=c.bed(mind=False); b.tray("haem",2.0)
inv=b.H.s.player.inv
n0=0
it=K.I
for i in range(200):
    try:
        if inv.add(it.make("iron_sword",1)) : pass
    except Exception as e: print(e); break
r=b.act("flask"); print("flask full:",r.ok,getattr(r,'code',None),"tray",b.tray("haem"),"sab",list(b.eco["sab"]))
print("== flask items / bank")
b=c.bed(mind=False); b.tray("haem",2.0); s0=b.stock("haem")
r=b.act("flask"); print(r.ok, getattr(r,'text',None), "tray",b.tray("haem"),"bank",s0,b.stock("haem"), [ (x.get('k') if isinstance(x,dict) else getattr(x,'k',x), getattr(x,'n',None)) for x in getattr(b.H.s.player.inv,'slots',[]) if x], "looted", (b.eco.get("stat") or b.eco.get("stats") or {}))
print("== unseat through lock on tray, with her in it at her stop")
for held in (0,1):
    b=c.bed(mind=False)
    if held: h=b.put("rested"); b.run(30)
    b.tray("haem",2.4)
    print("offers",{k[0]:v for k,v in ((kk, getattr(v,'ok',getattr(v,'why',v))) for kk,v in b.offers(0 if held else None).items())} if held else sorted(k[0] for k in b.offers()))
    P.ensure_clues(b.H,b.hive,b.dev); cl=b.dev["st"].get("clue"); print("clue",cl)
    a=cl["catches"] if cl else None
    r=b.act("unseat",None,a); print("unseat",r.ok,getattr(r,'code',None),getattr(r,'text',None),"tray",b.dev["tray"],"fl",b.dev["st"]["fl"],"alarm",b.hive.get("alarm"),"sab",b.dev.get("sab"))
    b.run(5); print("after 5s",b.dev["tray"],b.dev["st"]["fl"])
print("== hr wait: clamp / exposure; loss stop")

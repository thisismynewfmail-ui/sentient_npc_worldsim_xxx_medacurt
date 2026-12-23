import sys,os,random,json,copy
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G, economy as ECO, devices as D, panel as P
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
c=Ctx("galvanic",seed=7)
def bed8(out=False,**kw):
    b=c.bed(mind=False,**kw); w=b.fill("rested",out=out)
    for x in w: x.set(strain=0.1,grade={"stamina":1.0})
    return b,w
def pw(b): return round(ECO.power_of(b.H,b.hive,b.dev),4)
def sect(n,f):
    try: print("##",n); f()
    except Exception as e:
        import traceback; traceback.print_exc(limit=4)
def give(b,k,n=1):
    from sentient.items import items as I
    from sentient.items.inventory import Inventory
    if getattr(b.H.s.player,"inv",None) is None: b.H.s.player.inv=Inventory(24)
    b.H.s.player.inv.add(I.make(k,n))
def water():
    b,w=bed8(); print("power full",pw(b)); b.dev["sat"]={"water":0.0}; print("sat water 0 ->",pw(b)); b.dev["sat"]={"salt":0.0}; print("sat salt 0 ->",pw(b))
def persist():
    b,w=bed8(); b.run(20); 
    for v in ("cover",): b.act(v,slot=2)
    s=json.loads(json.dumps(b.dev)); print("json ok", {k:s["proc"][k] for k in s["proc"] if k!="s"}); 
def junkrec():
    for bad in ({"proc":{"s":None}},{"proc":{"s":[1,2,None]}},{"proc":{"s":[{"cover":"x","away_h":"z"}]}},{"st":{}},{"st":{"pile":"abc","cur":None,"q":None}},{"proc":{"quiet":"x","opener":5,"halt_t":"no","ld":[1],"ldt":None}},{"proc":{"quiet":float("nan")}},{"proc":{"ld":[1,2],"ldt":1e12}},{"mx":"a"},{"p":{"warm":"hot"}},{"p":{"warm":1e9}}):
        b,w=bed8(out=False)
        for k,v in bad.items():
            if k=="mx": b.dev[k]=v
            else: b.dev.setdefault(k,{}).update(v) if v else b.dev.__setitem__(k,v)
        from sentient.core import errors
        n0=len(getattr(errors,"_seen",{}) or {}) if hasattr(errors,"_seen") else None
        try:
            b.run(5); b.far(60); p=b.panel(slot=0); p.live(); print(str(bad)[:60],"->",pw(b),b.dev["st"].get("pile"), [round(float(x.med.get("strain",0)),4) for x in w][:3])
        except Exception as e: print(str(bad)[:60],"RAISED",type(e).__name__,e)
def restartloop():
    b,w=bed8(); b.act("open"); b.free("charge"); b.eco["line"]["charge"]=0.0
    u=b.unit("wright") if hasattr(b,"unit") else None
    print("open chores with no charge:", b.open_chores()); 
    for i in range(3): print("do restart:", b.do("restart"), "on", b.dev["st"].get("on"))
def quiet():
    # freeing the refuser vs. waiting
    b,w=bed8(); b.run(5); w[5].pin(open=1.0); b.run(5); print("dark",pw(b), b.dev["proc"].get("opener")==w[5].nid)
    b.let_out(w[5],"freed"); b.run(5); print("5 s after freed",pw(b),"quiet",b.dev["proc"].get("quiet")); b.run(60); print("after 1.2gh",pw(b))
def wayoutworld():
    b,w=bed8(); b.run(5); r=[(v,b.act(v,slot=0).code) for v in ("cover","closec","lay","lift","free","override")]; print(r); print("held",w[0].held)
def creative():
    b,w=bed8(); b.run(5); a=b.hive["alarm"]; b.H.s.player.creative=True; b.H.s.player.mode="creative"; r=b.act("open"); print("creative open",r.code,"alarm",a,"->",b.hive["alarm"]);
def tap0():
    b,w=bed8(); b.free("lumen"); b.dev["st"]["pile"]=1.0; b.hive["lumen"]=0; r=b.act("tap"); print("tap with no lumen:",r.code,r.text,"pile",b.dev["st"]["pile"],"lumen",b.hive["lumen"]); 
    b.hive["lumen"]=40; b.dev["st"]["pile"]=1.0; print([ (b.act("tap").code,round(b.dev["st"]["pile"],2),b.hive["lumen"]) for _ in range(5)])
def broken():
    b,w=bed8(); b.run(5); s=[x.med["strain"] for x in w]; b.dev["broken"]=True; b.run(20); print("broken: power",pw(b),"strain change",w[0].med["strain"]-s[0],"st",b.dev["st"])
def eased():
    b,w=bed8(); w[1].set(energy=0.02); s=w[1].med["strain"]; b.run(20); print("failing woman: strain",s,w[1].med["strain"],"energy",w[1].body.energy,"held",w[1].held,b.dev["st"]["br"])
def order():
    # out of the world, one step against many, long, with shunts on the way
    r=[]
    for steps in (1,7,60,600):
        b,w=bed8(out=True)
        for i,x in enumerate(w): x.set(strain=0.05*i+0.2)
        b.far(600,steps=steps); r.append((steps,[round(x.med["strain"],3) for x in w],round(b.dev["st"]["pile"],3),b.dev["st"]["cells"]))
    for x in r: print(x)
def mixed():
    b=c.bed(mind=False); a=b.fill("rested",n=4); d=[b.put("rested",slot=i,out=True) for i in range(4,8)]
    for x in a+d: x.set(strain=0.1)
    b.run(100); print("near",[round(x.med["strain"],4) for x in a],"far",[round(x.med["strain"],4) for x in d], "en", [round(x.body.energy,3) for x in a])
def leavecome():
    b,w=bed8(); e=w[0].body.energy; b.leave(w[0]); b.far(300,steps=1); b.come(w[0]); b.run(2); print("energy",e,"->",w[0].body.energy,"strain",w[0].med["strain"],"away",b.dev["proc"]["s"][0])
for n,f in list(globals().items()):
    if callable(f) and n in ("junkrec","order"): sect(n,f)

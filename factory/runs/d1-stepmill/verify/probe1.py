import sys,os,json,math,traceback
R="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-stepmill-server"
sys.path[:0]=[R+"/tests",R]
import kinds as K
from kinds import D,ECO,P,errors
from sentient.items import items as I
seed=int(sys.argv[1]) if len(sys.argv)>1 else 11
def ctx(): return K.Ctx("stepmill",seed)
def sec(name):
    def d(f):
        print("\n##",name)
        try: f()
        except Exception: traceback.print_exc()
    return d
def show(b,slot=0):
    p=b.panel(slot,"held"); v=dict(p.vals); 
    p.focus(slot,"machine"); v.update(p.vals); return v
def pick(v,*ks): return {k:v.get(k) for k in ks}
@sec("1 early restart of a second stall")
def _():
    b=ctx().bed(mind=False); s=b.fill("rested")
    for h in s:h.pin(resist=0.)
    b.run(5); b.act("stopstall",slot=0); b.run(26); print("open",b.open_chores())
    print(b.act("stopstall",slot=3).ok, "stopped just now, stall bits",b.dev["st"]["stall"])
    print("restart",b.do("restart"),"slot0",b.k.look(b.dev,0)["still"],"slot3",b.k.look(b.dev,3)["still"],"energy")
@sec("2 power: panel vs truth")
def _():
    for bank in (1.0,0.3,0.1,0.0):
        b=ctx().bed(mind=False); h=b.put("rested"); h.pin(resist=0.); b.run(3); b.bank(bank); b.run(30)
        s0=h.med["strain"]; b.run(20); pw=ECO.power_factor(b.hive,b.dev)
        v=show(b)
        print("bank",bank,b.band(),"pw %.2f"%pw,"true climb",b.k.place(b.dev,0)["c"],"w %.3f"%b.dev["st"]["w"],"strain/h %.4f"%((h.med["strain"]-s0)*2.5))
        for k,x in v.items():
            if k in("climbing","word","count","segs","ring","gear","tread","h.state","roll","step","toll","h.toll","h.power"): print("    ",k,json.dumps(x)[:230])
@sec("3 broken/off/dark word")
def _():
    for how in ("off","jam"):
        b=ctx().bed(mind=False); h=b.put("rested"); b.run(3)
        if how=="off": b.dev["st"]["on"]=False
        else: ECO.sabotage(b.H,b.hive,b.dev,"jam","p")
        b.run(10); v=show(b); print(how,pick(v,"word","gear","h.state"), "still",b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["still"], sorted(str(x) for x in b.offers(0)))
        print(" restart in chores",b.open_chores(), "do restart",b.do("restart"),"running",ECO.running(b.dev))
@sec("4 eased")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); b.run(3); h.ah["ease"]="blood"; print(b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["word"],pick(b.k.vals(b.H,b.hive,b.dev,0,h.n,None),"climb","left","still"), b.k.snap(b.H,b.dev,0,h.n,h.ah))
@sec("5 crown off out of the world on a jammed drum, then unjam")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); b.run(3); b.leave(h)
    ECO.sabotage(b.H,b.hive,b.dev,"jam","p"); b.run(3)
    r=b.act("crown",slot=0); print("crown",r.ok,r.code,r.text, b.k.look(b.dev,0)); print("unjam",b.do("unjam")); s0=b.k.look(b.dev,0)["steps"]; b.far(50,5); print("steps",s0,"->",b.k.look(b.dev,0)["steps"], b.k.look(b.dev,0))
    b.come(h); b.run(10); print("back in world; crown on her:",bool(h.n.d.get("crown")),b.k.look(b.dev,0), "snap",b.snap(h))
@sec("5b in-world")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); b.run(3)
    ECO.sabotage(b.H,b.hive,b.dev,"jam","p"); b.run(3); r=b.act("crown",slot=0); print(r.ok,r.code); b.k.unjam(b.H,b.hive,b.dev,by="hive"); b.run(5); print(b.k.look(b.dev,0),b.snap(h))
@sec("6 junk proc/st")
def _():
    for junk in (None,"x",5,{},[None],["a",3],[{"still":3,"e":"x","steps":"q","still_t":None}],[{}]*3):
        b=ctx().bed(mind=False); h=b.put("rested"); g=b.put("rested",slot=1,out=True); b.run(2); n0=len(errors.recent()) if hasattr(errors,"recent") else None
        b.dev["proc"]["s"]=junk; b.dev["proc"]["fit"]="x"; b.dev["proc"]["idle_n"]=None
        try:
            b.run(5); b.far(20); b.k.vals(b.H,b.hive,b.dev,0,h.n,None); print(repr(junk)[:40],"ok",repr(b.dev["proc"]["s"])[:80], "w",b.dev["st"]["w"])
        except Exception as e: print(repr(junk)[:40],"RAISED",type(e).__name__,e)
    for j in ({"w":None,"jam":0,"stall":"x","n":None},{"w":"x"},{"w":float("nan")}):
        b=ctx().bed(mind=False); h=b.put("rested"); b.run(2); b.dev["st"].update(j)
        try: b.run(5); print(j,"->",b.dev["st"]); b.k.on_free(b.H,b.hive,b.dev,0,h.nid,h.n,"p","freed")
        except Exception as e: print(j,"RAISED",type(e).__name__,e)
    print("errors:",[k for k in dir(errors) if not k.startswith("_")])
@sec("7 one long step = many (bg) and world vs out")
def _():
    out=[]
    for steps in (1,12,400):
        b=ctx().bed(mind=False); h=b.put("rested",out=True); b.far(400,steps); out.append((round(h.med["strain"],4),round(b.k.look(b.dev,0)["e"],4),round(b.k.look(b.dev,0)["steps"],1),round(b.dev["st"]["w"],3),b.k.look(b.dev,0)["still"]))
    print(out)
    b=ctx().bed(mind=False); h=b.put("rested"); h.set(energy=.9); h.pin(resist=.15); b.run(200); e=h.body.energy; st=h.med["strain"]; print("in world 4h: energy",e,"strain",st)
    b=ctx().bed(mind=False); h=b.put("rested"); h.set(energy=.9); b.run(1); b.leave(h); b.far(200,4); b.come(h); b.run(1); print("out 4h: energy",h.body.energy,"strain",h.med["strain"])
@sec("8 stale energy after ease")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); h.set(energy=.3); b.run(3); print("e",b.k.look(b.dev,0)["e"])
    h.ah["end_t"]=b.now-1; h.set(energy=.8); b.run(5,hive=None); print("ended session; body",h.body.energy,"proc e",b.k.look(b.dev,0)["e"]); b.leave(h); b.far(30); b.come(h); b.run(1); print("after a short absence",h.body.energy)
@sec("9 bg past end")
def _():
    b=ctx().bed(mind=False); h=b.put("rested",out=True); print("end in",(h.sm["taken"].get("end_t")or 0)-b.now)
@sec("10 no crown at all")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); print("crowned at put",bool(h.n.d.get("crown")))

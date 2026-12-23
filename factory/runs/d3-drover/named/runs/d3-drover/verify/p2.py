import sys,math,json,random,copy,traceback
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.core import errors
from sentient.hollow import dev_drover as DR, devices as DV, economy as ECO, panel as P
GH=50.0
seen=[]
_r=errors.report
def rep(*a,**k):
    seen.append((a,k.get("who"),traceback.format_exc().strip().splitlines()[-1])); 
errors.report=rep
def errs(tag):
    if seen: print("  ERRORS",tag,len(seen),seen[0]); seen.clear()
def boom(b): return b.dev["st"]["w"]*4
def sect(s): print("\n==",s)
ctx=K.Ctx("drover",int(sys.argv[2]) if len(sys.argv)>2 else 7)
sect("C put out of the world with low energy")
b=ctx.bed(mind=False); b.away(); h=b.put("rested",out=True,energy=.42,tone=.3)
b.far(GH,steps=2); print("e",b.k.look(b.dev,h.slot)["e"],"speed",b.k.speed(b.hive,b.dev),"own",DR.own_pace(.42),"rec energy",h.sm.get("energy"), {k:v for k,v in h.sm.items() if k!="med" and "ener" in str(k)})
b.come(h); b.run(1); print("after come",b.k.look(b.dev,h.slot)["e"],"energy",h.body.energy)
errs("C")
sect("D one long step = many short; near v far")
for out,steps in((True,1),(True,100)):
    b=ctx.bed(mind=False); b.away(); q=[b.put("rested",out=True,energy=.6,tone=.4) for _ in range(3)]; b.far(3*GH,steps=steps); print("far steps",steps,[round(x.sm["med"]["tone"],4) for x in q],"a",b.dev["st"]["a"],"owe",b.k.look(b.dev,0)["owe"])
b=ctx.bed(mind=False); q=[b.put("rested",energy=.6,tone=.4) for _ in range(3)]
for x in q: x.pin(sit=.15)
b.run(3*GH); print("near",[round(x.med["tone"],4) for x in q],"e",q[0].body.energy)
errs("D")
sect("G break / regrow with the ratchet locked and the pin out")
b=ctx.bed(mind=False); h=b.put("rested"); b.run(2)
print([bool(b.act(v,s)) for v,s in(("lock",None),("pin",None),("free",h.slot))])
print("jam now offered?",b.act("jam").code)
b.let_out  # nobody
class F: pass
a=b.dev["a"]
with b._registry(): b.D.on_block_broken(a[0],a[1],a[2],None,0,None,"test")
print("broken",b.dev.get("broken"),"proc",{k:v for k,v in b.dev["proc"].items() if k!="s"},"st",b.dev["st"])
for name in("regrow","restore","mend","_regrow","regrown"):
    if hasattr(b.D,name): print("has",name)
sect("H hidden player: every verb raises nothing")
from sentient.hollow import alarm
import inspect
print("hidden fn:",[n for n in dir(alarm) if "hid" in n],[n for n in dir(DV) if "hid" in n],[n for n in dir(P) if "hid" in n])
sect("E junk saves")
junk=[{"a":"x","w":None,"sup":[],"sat":"q","rest":None},{"rest":[1,2]},{"rest":"abc"},{"rest":[{},[],"z",None,1e308,-5]},{"a":float("nan"),"w":float("inf")},{"rest":{"0":1}},{}]
pj=[{"s":None},{"s":{}},{"s":[None,1,"x"]},{"s":[{}]},{"s":[{"rest":"huh","e":"no","lap":None,"trip":"q","owe":None,"fit":[]}]},{"vmax":"x","slip_t":"y","halt_t":[]},{"slip_t":1e300,"slipper":99},{"vmax":float("nan")}]
for what,cases in(("st",junk),("proc",pj)):
    for c in cases:
        b=ctx.bed(mind=False); h=b.put("rested"); g=b.put("rested"); b.leave(g); b.run(1); errs("pre")
        if what=="st": b.dev["st"].update(copy.deepcopy(c)) if c else b.dev.__setitem__("st",{})
        else: b.dev["proc"]=copy.deepcopy(c)
        try:
            b.run(10); n1=len(seen); one=seen[0] if seen else None; seen.clear(); b.run(20)
            p=b.panel(slot=h.slot); p.act("ease",h.slot)
            w=b.dev["st"].get("w"); a=b.dev["st"].get("a")
            print(what,str(c)[:70],"errors first 10 s",n1,"next 20 s",len(seen),"boom",w,"a",a,one and one[2])
        except Exception as e: print(what,str(c)[:70],"RAISED",repr(e))
        seen.clear()

exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-palate/verify/p1.py").read().split('print("A.')[0])
from collections import Counter
from sentient.hollow import dev_palate as M
print("1. foul food and gel (docs: gone bad gives less)")
for foul in (0.0,0.6):
    b=mk(mind=False); b.run(5); p=b.dev["proc"]; g=b.made("gel"); 
    for i in range(20): p["foul"]=foul; b.run(5)
    print("   foul",foul,"gel in 2 gh %.3f"%(b.made("gel")-g))
print("2. another town's batch, her mode")
c=Counter()
for s in range(12):
    b=K.Ctx("palate",900+s).bed(); b.eco["study"]["home"]={"t9":1.0}; b.run(100)
    for _ in range(60):
        if b.dev["st"]["home"] and b.dev["proc"]["bt"]<0.2: break
        b.run(2)
    h=b.put("calm")
    for i in range(22):
        b.run(1.0)
        if b.dev["proc"]["home"]=="t9": c[h.mode]+=1
        if h.mode=="remember" and b.dev["proc"]["home"]=="t9" and h.said and not getattr(b,"shownn",0): b.shownn=1; print("   she is of",b.k.town_of(b.H,b.dev),"batch t9:",h.said[-1])
print("  ",dict(c))
print("3. crop shut, not soured: does the hive reopen it?")
b=mk(mind=False); h=b.put("rested"); b.run(5); print("  ",b.act("crop").text,"sab",b.dev.get("sab"),"open chores",b.open_chores()); b.run(150); print("   after 3 gh shut",b.dev["proc"]["shut"],b.open_chores())
print("4. lie note with the cup away")
b=mk(); h=b.put("rested"); b.run(3); b.act("cup"); l0=h.ah.get("lied"); b.run(150); print("   lied",l0,"->",h.ah.get("lied") if h.ah else None,h.mode)
print("5. feeding pots back")
for k in ("home_gel","hollow_gel","bread"): print("  ",k,M.food_of(k),"-> gel at q=1: %.2f (a pot is 0.2)"%(M.food_of(k)[0]*0.04*1.5))

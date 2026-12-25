exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-palate/verify/p1.py").read().split('print("A.')[0])
import copy, json, math
rnd=random.Random(20261224)
print("1. food book: ledger's used against digested + queued")
for trial in range(6):
    b=mk(mind=False,others=("yoke",)); d=b.dev; b.run(20)
    if rnd.random()<.5: b.put("rested")
    p=d["proc"]; q0=p["q"]; a0=2*(p["b"]+p["bt"]); u0=b.used("food"); 
    for i in range(60):
        if rnd.random()<.3: b.line("torque",rnd.choice([0,0.1,0.2,0.5,1.0]))
        if rnd.random()<.2: b.bank(rnd.choice([0,0.1,0.3,0.6,1.0]))
        if rnd.random()<.2: b.stock("food",rnd.choice([0,0.5,1.5,3,30]))
        b.run(rnd.choice([1,5,20,50,200]))
        p=d["proc"]
        assert all(math.isfinite(x) for x in (p["q"],p["pts"],p["foul"],p["nau"],p["bt"])) and 0<=p["q"]<=6.001 and 0<=p["bt"]<1,p
    print("   used %.3f digested+dq %.3f"%(b.used("food")-u0, 2*(p["b"]+p["bt"])-a0+p["q"]-q0))
print("2. bg in one step against many (record woman)")
for nau in (0.0,0.3,0.39):
  for hours in (1,3,8,24):
    out=[]
    for steps in (1,hours*10):
        b=mk(mind=False); h=b.put("rested"); b.run(5); b.leave(h); p=b.dev["proc"]; p["nau"]=nau
        g0=b.made("gel"); q0=b.eco["study"]["gel_q"]; b.far(hours*50.0,steps); b.far(1.0,1)
        out.append((round(b.eco["study"]["gel_q"]-q0,4),round(p["nau"],3),round(b.made("gel")-g0,3),p["sick"]))
    print("  nau %.2f %2d gh"%(nau,hours),out)
print("3. save round trip of the device"); 
b=mk(mind=False); h=b.put("rested"); b.run(130); d=json.loads(json.dumps(b.dev)); print("  same:",d==b.dev)
print("4. junk")
bad=[None,1,-1,1e309,float("nan"),"x"*9999,[],[0],[0,0,0],[2,1,0,3],{"a":1},True,["a","b","c"],[[],[],[]],"take:hoard"]
for v in ("cup","rinse","feed","crop","valves","lift","gel","homegel","salt","speak","tap","free","override","nope"):
    for a in bad:
        for s in (None,0,7,-1,"x"):
            try: b.act(v,arg=a,slot=s) if s is not None else b.act(v,arg=a)
            except Exception as e: print("  EXC",v,repr(a)[:30],s,type(e).__name__,str(e)[:100]); break
b.run(50); show(b,"after junk")
print("5. feeding loop: home gel back into the gut")

import sys, os, random
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()]
sys.dont_write_bytecode=True
from kinds import Ctx
ctx=Ctx("ganglion",seed=int(os.environ.get("S","77"))); rng=random.Random(ctx.seed)
V=["free","shunt","tap","cap","rod","filaments","dial","restart","rejoin","ov_open","ov_push","override","take:gem","__class__","",None,5,["cap"],{"v":1},"do_rod"]
A=[None,"hope","x"*5000,float("nan"),float("inf"),-1,["damp",float("nan")],["damp",-5],["damp",99],["damp","1"],["ghost",1],{"a":[1]},True,["damp",None],[]]
S=[None,0,1,-1,99,"0",float("nan"),True,[],{}]
P=[None,"go","down","up","x",3,[]]
b=ctx.bed(); b.equip(); h=b.put("rested"); b.run(3); pn=b.panel(0,"held"); ns0=h.ah["ns"]; dm=0
for i in range(6000):
    try: pn.raw(rng.choice(V),slot=rng.choice(S),arg=rng.choice(A),ph=rng.choice(P))
    except Exception as e: print("RAISE",type(e).__name__,e); break
    if i%50==0:
        b.run(1); d=(b.dev.get("p") or {}).get("damp",0.0)
        if d<dm: print("damp fell",dm,d)
        dm=d
        if h.dev is None: h=b.put("rested"); dm=0 if not (b.dev.get("p") or {}).get("damp") else dm; pn=b.panel(0,"held")
        if b.dev.get("broken"): print("broken by overload at",i,"occ",b.dev["occ"]); break
print("done",i,b.dev["st"],b.dev.get("p"),"held",h.dev is not None)

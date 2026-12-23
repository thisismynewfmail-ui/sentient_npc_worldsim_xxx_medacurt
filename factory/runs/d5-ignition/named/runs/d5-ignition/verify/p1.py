import sys,os,json,math,copy,random
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P
from sentient.hollow import background as BG
def ctx(): return K.Ctx("ignition",777)
def sec(t): print("\n== "+t)
def u(b): return b.k.eco_units(b.hive,b.dev,"charge",BG.occ_of(b.H,b.dev).get(b.dev["id"]) or ())
sec("session over, still standing")
b=ctx().bed(mind=False); h=b.put("calm",slot=0); b.free("charge"); b.eco["line"]["charge"]=0.2
b.run(40); h.ah["end_t"]=b.now+1
c0=None
for i in range(12):
    b.run(2)
    p=b.k.place(b.dev,0); v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); e=b.k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm)
    print(round(b.now-h.ah["end_t"],1),"tgt",p["tgt"],"f",v["field"],v["gword"],"units",u(b),"strain",round(h.med.get("strain",0),5),"exp",e,"ch",round(b.line("charge"),4)) if h.held else print("gone")
sec("out of world: session over")
b=ctx().bed(mind=False); h=b.put("calm",slot=0,out=True); print({k:v for k,v in h.sm["taken"].items()})
sec("near vs far, 4 women 3 gh")
for out in (False,True):
    b=ctx().bed(mind=False); hs=b.fill("rested",out=out); b.free("charge"); b.eco["line"]["charge"]=0.0
    b.run(150, every=(1 if not out else 150))
    print(out,"charge",round(b.line("charge"),4),[round(x.sm["med"].get("strain",0),4) for x in hs],[round(b.k.look(b.dev,i)["f"],3) for i in range(4)])
sec("bg one step vs many")
for st in (1,7,100):
    b=ctx().bed(mind=False); hs=b.fill("rested",out=True); b.far(150,steps=st); print(st,[round(x.sm["med"].get("strain",0),5) for x in hs],[round(b.k.vals(b.H,b.hive,b.dev,i,None,hs[i].sm)["field"],4) for i in range(4)])
sec("leave the world hot & scared, come back; save")
b=ctx().bed(mind=False); h=b.put("calm",slot=1); b.run(20); h.body.hr=150; b.run(2); print(h.ah.get("over"),h.ah.get("hot"),u(b)); b.leave(h); print("out units",u(b)); b.run(60); b.come(h); b.run(2); print(h.ah.get("over"),u(b),h.ah.get("hot"))
s=json.dumps(b.dev); print("json ok",len(s),b.dev["proc"])
sec("junk state")
for junk in ({"st":None,"proc":None},{"st":{"gnd":"x","ch":float("nan")},"proc":{"s":"abc","arc_t":"q","c0":"z"}},{"proc":{"s":[None,3,{"f":"nan","t":None,"tgt":[],"r":-3,"calm":"x"}]}},{"proc":{"s":{}}}, {"st":{"gnd":float("nan")}}, {"st":{"gnd":float("inf")}}, {"proc":{"arc":5,"dark":"x","c0":float("nan"),"arc_t":float("inf")}}):
    b=ctx().bed(mind=False); h=b.put("calm",slot=2)
    for k,v in junk.items(): b.dev[k]=v
    for nm,f in (("work",lambda:b.k.work(b.H,b.hive,b.dev,1.0,b.now)),("bg",lambda:b.k.bg(b.H,b.hive,b.dev,2,h.nid,h.sm,1.0,b.now)),("tick",lambda:b.k.tick(b.H,b.hive,b.dev,2,h.n,h.ah,1.0,b.now)),("vals",lambda:b.k.vals(b.H,b.hive,b.dev,2,h.n,h.sm)),("units",lambda:u(b)),("exp",lambda:b.k.exposure(b.H,b.hive,b.dev,2,h.n,h.sm)),("ground",lambda:b.k.do_ground(b.H,b.hive,b.dev,2,None,"p",None)),("free",lambda:b.k.on_free(b.H,b.hive,b.dev,2,h.nid,h.n,"p","freed"))):
        try: f()
        except Exception as e: print(junk,nm,type(e).__name__,e)

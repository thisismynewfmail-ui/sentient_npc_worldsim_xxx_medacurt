import sys,os,json,math,copy,random
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P
def ctx(s=777): return K.Ctx("ignition",s)
def sec(t): print("\n== "+t)
def chores(b): return sorted(c if isinstance(c,str) else c["job"] for c in b.open_chores())
sec("override then who restarts it")
b=ctx().bed(mind=False); hs=b.fill("calm"); b.unit("wright"); b.run(20)
r=b.act("override"); print("override",r, "held",[h.held for h in hs],b.dev["st"],b.dev["proc"].get("stopped"))
b.run(2); print("open chores",chores(b),"running",ECO.running(b.dev))
b.run(400); print("8 gh later, player near: open",chores(b),"running",ECO.running(b.dev),b.dev["st"])
v=b.k.vals(b.H,b.hive,b.dev,0,None,None); print({k:v[k] for k in("off","slip","belt","bits","hold","gword")})
b.away(); b.run(200,every=5); print("4gh away running",ECO.running(b.dev))
sec("slip then override / slip twice offers")
b=ctx().bed(mind=False); b.fill("calm"); print(b.act("slip")); b.run(2); print(chores(b), sorted(k for k,o in b.offers(0).items()))
sec("junk messages")
b=ctx().bed(); hs=b.fill("calm"); b.run(5); before=json.dumps(b.dev["st"],sort_keys=True)
for v in ("restart","unjam","spark","service","chain4","chain2","free","",None,5,"do_ground","launch","tick","_ground","stop","ov_push","lk_hue"):
  for s in (0,3,4,-1,99,None,"0",1.5,float("nan"),True,[1],{}):
    for a in (None,float("nan"),"x",{},[],1e99):
      try: r=b.act(v,slot=s,arg=a)
      except Exception as e: print("EXC",repr(v),repr(s),repr(a),type(e).__name__,str(e)[:100]); break
print("held",[h.held for h in hs], before==json.dumps(b.dev["st"],sort_keys=True), b.dev["st"])
sec("chains")
b=ctx().bed(mind=False); hs=b.fill("calm",n=2); b.free("charge"); b.eco["line"]["charge"]=.9; b.run(30)
for i in (1,2,3): print(i,b.act("chain%d"%i).ok)
print([k for k in b.offers(0)]); print(b.act("chain4").ok,b.line("charge"),b.dev["st"]); b.run(6)
print("free offered",("free",0) in b.offers(0)); h2=None
print("seq out",b.release(hs[0]), hs[0].held); n=b.put("rested",slot=0); b.run(2); print("after new woman",b.dev["st"], "offers",[k for k in b.offers(0) if k[0].startswith('chain')])
b.eco["line"]["charge"]=.4; b.dev["st"]["gnd"]=15; b.run(1); print("bleed state",b.dev["st"],[k for k in b.offers(0) if k[0].startswith('chain')])
sec("bleed stays; pile regathers by other means")
b=ctx().bed(mind=False); b.fill("calm"); b.free("charge"); b.eco["line"]["charge"]=.9
for i in (1,2,3,4): b.act("chain%d"%i)
b.eco["line"]["charge"]=.5; b.run(2); print(b.dev["st"],[k for k in b.offers(0) if k[0].startswith('chain')])
sec("creative/hidden")
b=ctx().bed(mind=False); hs=b.fill("calm"); b.unit("wright"); b.H.s.player.creative=True
print([a for a in dir(b.H.s.player)][-25:])
sec("body worst cases, 5x sessions, scale 60")
for who in K.PROFILES:
  for sc in (1,60,200):
    b=ctx(5).bed(mind=False)
    try: h=b.put(who)
    except Exception as e: print(who,"refused",e); break
    b.run(230,scale=sc); bo=h.body
    print(who,sc,"held",h.held,"hr",round(bo.hr),"T",round(bo.temp,2),"en",round(bo.energy,2),"cons",round(bo.consciousness,2),"strain",round(h.med.get("strain",0),3),"hot",(h.ah or {}).get("hot"))

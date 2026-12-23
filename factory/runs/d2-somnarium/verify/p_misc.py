from common import *
# failing woman in the bed
c=ctx(6); bed=c.bed(others=("cradle","vine"))
h=bed.put("rested"); h.set(blood_loss=0.3); 
for i in range(6):
    bed.run(50); print("gh",i+1,"held",h.held,"in",h.dev and h.dev.get("kind"),"failing",D.failing(bed.H,h.nid),"blood",round(h.body.blood_loss,3) if h.n else None, "asks",(bed.hive.get("orders"),(bed.eco.get("cantor") or {}).get("asks")))
# log honesty: one sleeper on no roster, at a shift change
c=ctx(7); bed=c.bed(); h=bed.put("rested"); now=bed.now; nxt=A.shift_start(A.shift_n(now)+1)
bed.run(nxt-now+5); print("stage at the bell",bed.dev["st"]["stage"],"events",h.events); 
print({k:v for k,v in bed.dev.items() if "log" in k or k in("lg","tel")})
# creative/junk panel msgs
for v,a,s in (("dim",float("nan"),None),("dim",2.0,None),("warm",30.0,None),("warm",1e9,None),("speak",{"x":1},0),("tap",[1],0),("wake",None,99),("free","x",-1),("cutclock",None,"q"),("dim","0.5",None)):
    try: r=bed.act(v,s,a); print(v,repr(a),s,r.ok,r.code, bed.dev.get("p"))
    except Exception as e: print(v,a,s,"RAISED",type(e).__name__,e)

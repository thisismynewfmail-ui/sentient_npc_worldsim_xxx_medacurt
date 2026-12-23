import sys,os,json,random; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.core import errors
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
b=Ctx("galvanic",seed=7).bed(mind=False); w=b.fill("rested"); b.run(5)
p=b.panel(slot=0); rep=[]; r0=errors.report; errors.report=lambda *a,**k:(rep.append((a,k)),r0(*a,**k))
J=[None,{},[],{"a":1},"x","",-1,99,1e99,float("nan"),float("inf"),True,[[]],"cover","warm","restart","brine","retune","closec","free"]
R=random.Random(4); a=list(b.dev["a"]); codes={}; changed=0
def snap(): return json.dumps([{k:v for k,v in b.dev.items() if k!="cfg"},[(x.med,x.body.energy,x.held) for x in w]],sort_keys=True,default=str)
for i in range(6000):
    m={"t":R.choice(["hdev_act","hdev_act","hdev_act","hdev_cfg","hdev_preset","hdev_focus","hdev_find"]),"pos":a if R.random()<.8 else R.choice(J),"a":R.choice(J),"slot":R.choice(J),"arg":R.choice(J),"rid":R.choice(J),"cfg":R.choice(J+[{"cable":5,"arc":"red","x":1}]),"tab":R.choice(J),"q":R.choice(J),"name":R.choice(J),"ph":R.choice(J)}
    s=snap(); ok_before=len(b.H.s.sent)
    b.D.on_message(p.conn,m)
    got=[x for c,x in b.H.s.sent[ok_before:] if isinstance(x,dict) and x.get("t")=="hdev_result"]
    for x in got: codes[x.get("code")]=codes.get(x.get("code"),0)+1
    if snap()!=s:
        changed+=1; print([k for k in json.loads(snap())[0] if json.loads(snap())[0].get(k)!=json.loads(s)[0].get(k)]); print("changed by",{k:m[k] for k in ("t","a","slot","arg")},[x.get("code") for x in got]) if changed<6 else None
print("codes",codes,"changed",changed,"reports",len(rep),[str(x)[:200] for x in rep[:3]],"cfg",b.dev.get("cfg"))

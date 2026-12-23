import sys,os,traceback
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; kind=sys.argv[1]; sys.argv=sys.argv[:1]
import test_hollow_panel_kind as KG
from sentient.hollow import devices as D
KG.KIND=kind
for seed in (11,12,13):
    W=KG.world(fill=True,seed=seed,pack=KG.PACK,warm=0.0)
    H=W.H; real={}
    def wrap(name):
        f=getattr(H.devices,name,None)
        if f is None: return
        def g(*a,**k):
            before=list(W.dev["occ"]); r=f(*a,**k)
            if list(W.dev["occ"])!=before:
                print("  EMPTIED via",name,"args",[str(x)[:50] for x in a[2:]],"<-"," / ".join("%s:%d"%(os.path.basename(s.filename)+"."+s.name,s.lineno) for s in traceback.extract_stack()[-6:-1])); 
            return r
        setattr(H.devices,name,g)
    for n in ("free_slot_by","release","free","free_slot","_let_go","_release"): wrap(n)
    n=H.s.npcs.active.get(W.dev["occ"][0]); print("seed",seed,"start",W.dev["occ"],"end_t-now",(n.d["ahold"].get("end_t") or 0)-H.now(),"st",W.dev["st"], "pregnant",getattr(n.body,"pregnant",None))
    for i in range(30):
        W.advance(2.0)
        if not any(W.dev["occ"]): print("  empty after",(i+1)*2,"s"); break
    else: print("  still in:",W.dev["occ"])

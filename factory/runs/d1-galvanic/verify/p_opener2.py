# how long one woman's refusal lasts with her real mind: as built / with the word "drop" kept from the refuser herself (control)
import sys,os,random
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G
from sentient.hollow import kindspec as KS
real=G.Galvanic.tick
def ctl(self,H,hive,dev,slot,n,ah,dtc,now):
    ln=self.line(H,hive,dev); me=ln.who==slot
    ev=real(self,H,hive,dev,slot,n,ah,dtc,now)
    return [e for e in ev if not(me and e=="drop")]
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
for name,f in (("as built",real),("control",ctl)):
    G.Galvanic.tick=f
    runs=[];self_drop=0;notes=0;thanks=0
    for seed in range(8):
        c=Ctx("galvanic",seed=seed+100)
        bed=c.bed(mind=True); w=bed.fill("rested")
        for x in w:
            if x is not w[5]: x.pin(open=0.0)
        cur=0; me=w[5]; G.opener=lambda ah,me=me: KS.will(ah,'open',G.OPEN_BG)>G.OPEN_AT and ah is me.ah
        for t in range(400):
            w[5].set(anger=1.0,rebellious=1.0,fear=0.0)
            bed.run(1)
            if bed.dev["proc"].get("opener")==w[5].nid: cur+=1
            elif cur: runs.append(cur);cur=0
        if cur: runs.append(cur)
        notes+=((bed.hive.get("notes") or {}).get(w[5].nid) or {}).get("open",0)
        self_drop+=sum(1 for e in w[5].events if e=="drop")
    runs.sort()
    print(name,"refusals",len(runs),"median s",runs[len(runs)//2] if runs else None,"mean %.1f"%(sum(runs)/max(1,len(runs))),"notes",notes,"drop events to herself",self_drop, runs)

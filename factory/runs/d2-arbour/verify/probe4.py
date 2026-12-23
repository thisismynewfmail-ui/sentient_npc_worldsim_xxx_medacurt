import os; exec(open(os.path.dirname(__file__)+"/probe1.py").read().split('if __name__')[0])
from sentient.core import errors
def bod(n): return dict(pain=n.body.pain,lp=sum(p["pain"] for p in n.body.parts.values()),bleed=sum(p["bleed"] for p in n.body.parts.values()),inf=sum(p["infect"] for p in n.body.parts.values()),fr=sum(p["frac"] for p in n.body.parts.values()),sed=n.body.sedation,hp=sum(p["hp"] for p in n.body.parts.values()),blood=n.body.blood)
def WALK():
    bad=[];acts=0
    for seed in range(40):
        rnd=random.Random(8800+seed); c=ctx(seed+300); b=c.bed(); TA.plain(b); b.stock("medicine",9.); her=TA.patient(b,*rnd.sample(["l_shin","r_shin","l_forearm","r_forearm","l_thigh"],rnd.randint(1,3)),bleed=rnd.choice([0,.2,.5])); h=None
        if rnd.random()<.5: h=b.put("rested",slot=1)
        maxsed=0
        for st in range(14):
            b.run(rnd.choice([1,3,12,40]))
            if her.dev is None: break
            of=[(v,s) for v,s in b.offers(0) if v not in("override","free") or rnd.random()<.1]; v,s=rnd.choice(sorted(of,key=str)); arg={"guide":[rnd.random(),rnd.random()],"dial":{"id":"cage","v":rnd.uniform(.4,1.1)},"speak":"hold","tap":"hope"}.get(v)
            pass
            t=b.twin(); x=bod(her.n); r=b.act(v,s,arg); acts+=1; y=bod(her.n)
            for k in x:
                if (y[k]<x[k]-1e-6 if k in("hp","blood") else y[k]>x[k]+1e-6): bad.append((seed,v,k,x[k],y[k]))
            if v in("guide","draught","warm","dial","speak","tap"):
                a=b.twin(); a.run(60); t.run(60)
                if a.women[her.nid].n and t.women[her.nid].n:
                    x,y=bod(t.women[her.nid].n),bod(a.women[her.nid].n)
                    for k in x:
                        if (y[k]<x[k]-1e-3 if k in("hp","blood") else y[k]>x[k]+1e-3): bad.append(("after60",seed,v,arg,k,round(x[k],4),round(y[k],4)))
            json.loads(json.dumps(b.dev,default=str)); maxsed=max(maxsed,her.n.body.sedation)
        assert maxsed<=.3,maxsed
    print("acts",acts,"worse",len(bad),bad[:12])
print("==WALK"); WALK()

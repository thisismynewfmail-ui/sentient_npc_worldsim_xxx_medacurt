exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-palate/verify/p1.py").read().split('print("A.')[0])
from collections import Counter
def modes(b,h,secs):
    c=Counter()
    for i in range(secs):
        b.run(1.0)
        if h.dev is None: break
        c[h.mode]+=1
    return dict(c)
def go(tag,fn):
    tot=Counter(); said=[]
    for who in ("rested","angry","calm"):
        b=mk(); h=b.put(who); b.run(3); fn(b,h); b.run(60); n0=len(h.said)
        off=0
        c=Counter()
        for i in range(100):
            b.run(1.0)
            if h.dev is None: break
            c[h.mode]+=1; off+= bool(b.k.offers(b.dev,b.now) and b.dev["proc"]["run"]>0)
        tot.update(c); said+=h.said[n0:][:3]
    print(tag,"| cup on offer in",off,"of 100 s |",dict(tot)); [print("     ",s) for s in said[:8]]
go("cup withdrawn",lambda b,h:b.act("cup"))
go("crop shut",lambda b,h:b.act("crop"))
go("no power",lambda b,h:b.bank(0.0))
def nofood(b,h):
    b.stock("food",0.0); b.dev["proc"]["q"]=0.0
go("no food, gut empty",nofood)

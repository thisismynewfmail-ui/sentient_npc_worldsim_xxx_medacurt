exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-palate/verify/p1.py").read().split('print("A.')[0])
from collections import Counter
def modes(b,h,secs):
    c=Counter()
    for i in range(secs):
        b.run(1.0); c[h.mode]+=1
        if h.dev is None: break
    return dict(c)
for who in ("rested","angry","calm"):
    b=mk(); h=b.put(who); b.run(3)
    print(who,"before:",modes(b,h,60))
    r=b.act("cup"); n0=len(h.said); print("  cup:",r.ok,r.text, "offers",b.k.offers(b.dev,b.now))
    print("  after withdrawal (100 s):",modes(b,h,100),"st.cup",b.dev["st"]["cup"])
    for s in h.said[n0:][:14]: print("     ",s)
print("--- batch of another town in the crop as she sits down")
b=mk(); b.eco["study"]["home"]={"t9":1.0}; b.run(400)
while not b.dev["st"]["home"]: b.run(5)
h=b.put("rested"); print("town of batch",b.dev["proc"]["home"],"hers",b.k.town_of(b.H,b.dev),"st.home",b.dev["st"]["home"])
print("  modes",modes(b,h,20)); print("  said",h.said[:6])
print("--- home flavour, cup withdrawn")
b=mk(); h=b.put("rested"); t=b.k.town_of(b.H,b.dev); b.eco["study"]["home"]={t:1.0}; b.run(30); b.act("cup"); 
print("  modes",modes(b,h,120),"st.home",b.dev["st"]["home"]); print("  said",h.said[-6:])

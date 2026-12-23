import sys; sys.path[:0]=["tests","."]
import kinds as K, random, copy
from sentient.hollow import dev_thorn as TH, kindspec as KS
GH,DAY=50.,1200.
rule=TH.ROW["entry"]; now=60*DAY
def ent(m): return KS.test(rule,KS.context(med=m,now=now))
def mk(n,h,skip=None,press=None,k=None):
    t=now-h*GH; ts=[t-3*DAY*(n-1-i) for i in range(n)]
    d={"n":n,"t":t if skip is None else now-skip*GH,"ts":ts,"peak":t+(5 if n==1 else 3)*DAY}
    m={"dose":d,"plasma":0.}
    if press is not None: d["press"]=now-press*GH; d["k"]=.35; m["draw_t"]=d["press"]
    m["titre"]=TH.titre_of(d,now); return m
from collections import Counter
for tag,kw in (("plain",{}),("pressed at peak",{"press":0}),("skipped",{"skip":0})):
    bad=[]
    for n in (1,2,3):
        for h in range(0,264,2):
            kk=dict(kw)
            opts=[{}]
            if "press" in kw:
                pk=120 if n==1 else 72
                opts=[{"press":h-pk-o} for o in (-12,0,12) if h-pk-o>=0]
            if "skip" in kw: opts=[{"skip":s} for s in range(0,h,6) if n<3 and h-s>=48]
            for o in opts:
                m=mk(n,h,**o); e=ent(m); v=TH.visit_of(m,now)
                if e and v=="rest": bad.append((n,h,o,m["titre"]))
                if not e and v=="press" and "press" not in o: bad.append(("press day refused",n,h,o,m["titre"]))
    print(tag,len(bad),bad[:6],bad[-3:])

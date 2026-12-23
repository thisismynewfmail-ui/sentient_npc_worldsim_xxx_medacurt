import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import devices as D, captive_mind as CM, kindspec as KS
CM.load_minds()
for k in sorted(set(KS.SPECS)):
    for m in CM._modes(k):
        h=CM._hm(k,m); ey=CM._spec(k,m)[3]
        w=str(CM.WORDS.get((k,m)) or CM.WORDS.get(m))
        sl=h in("doze","dream") and ey<=.05
        if sl or any(x in w.lower() for x in("sleep","dream","doz","nap","slumber")): print(k,m,h,ey,"SLEEPS" if sl else "awake",repr(w))

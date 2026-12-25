"""Reproduce I-MS on yoke 'both' at FUZZ_SEED=777: print what changed."""
import os, sys, random, collections
os.environ["FUZZ_SEED"]="777"
sys.argv=["x","--kind","yoke"]
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import test_hollow_controls_fuzz as F
F.stand_ins()
seed=F.run_seed("yoke"); print("seed",seed)
real=F.act
def act(W,conn,dev,verb,place,ao,arg,rid):
    if verb!="both": return real(W,conn,dev,verb,place,ao,arg,rid)
    import json
    a=json.dumps([dev.get("st"),dev.get("p"),dev.get("on")],default=str)[:900]; t=W.H.now(); m0=F.measure(W)
    r=real(W,conn,dev,verb,place,ao,arg,rid)
    m1=F.measure(W); b=F.i_ms(m0,m1)
    if b:
        print("BOTH hold",ao.hold,"t",t,W.H.now(),r); print(" before",a); print(" after ",json.dumps([dev.get("st"),dev.get("p"),dev.get("on")],default=str)[:900]); print(b)
        for i in m0[dev["id"]]["places"]: print(m0[dev["id"]]["places"][i], m1[dev["id"]]["places"].get(i))
    return r
F.act=act
n=0
import inspect; print(inspect.getsource(F.sec_walks))
for w in range(F.FUZZ_N):
    st=collections.Counter()
    bad=F.walk("yoke", seed+w, stats=st)
    if bad: print(w,bad[:3]); n+=1
print("bad walks",n)

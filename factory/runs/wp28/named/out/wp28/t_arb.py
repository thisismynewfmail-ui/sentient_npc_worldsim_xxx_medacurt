import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import test_hollow_floor2 as T
T.OPT.seed=20261223
m={}
o=T._look
def lk(H,kind,gen,w,others,caps,found,where,now):
    b=w.n.body
    if w.n.d.get("ahold",{}).get("kind")=="arbour":
        k=(w.prof,"temp"); m[k]=max(m.get(k,0),b.temp)
    return o(H,kind,gen,w,others,caps,found,where,now)
T._look=lk
with T.AsLive("arbour"):
    T.fuzz_in("arbour",2,40.0,T.PROFILES)
print({k[0]:round(v,4) for k,v in m.items()})

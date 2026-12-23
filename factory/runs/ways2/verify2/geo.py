import sys,os,json,math,types,random; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import subprocess
from sentient.hollow import ways as W
src=subprocess.check_output(["git","-C","/home/user/sentient_npc_worldsim_xxx_medacurt","show","fp/ways1:sentient/hollow/ways_path.py"],text=True)
P=types.ModuleType("P"); exec(src,P.__dict__)
print("uses", W.fillet.__module__)
R="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/"
for z in ("small","medium","large"):
    L=json.load(open(R+"fixture_%s.json"%z))["local_ways"]; dl=dp=0; bs=0; skipped=0
    for i,d in enumerate(L):
        w=W.Way(i,d); p=P.fillet(d["pts"],d["loop"])
        dl=max(dl,abs(w.len-d["len"])); bs+=w.slots!=d["slots"]
        dp=max([dp]+[math.dist(w.at(s)[:3],P.at(p,s)[:3]) for s in [j*.37 for j in range(int(w.len/.37))]])
    print(z,len(L),"ways len off",dl,"apart",dp,"slots differ",bs)
rng=random.Random(5); dl=dp=0; n=0
for _ in range(1500):
    lp=rng.random()<.6; k=rng.randint(2,9); pts=[[rng.uniform(-30,30),rng.choice((0,0,5)),rng.uniform(-30,30),rng.choice((0,1,4,20,50))] for _ in range(k)]
    if rng.random()<.1: pts[1]=list(pts[0])
    a=W._fillet(pts,lp); b=P.fillet(pts,lp); dl=max(dl,abs(a["len"]-b["len"])); n+=1
    for j in range(20):
        s=rng.uniform(-5,b["len"]+5); dp=max(dp,math.dist(W._at(a,s),P.at(b,s)))
print("random polygons",n,"len off",dl,"points+tangents off",dp)
bad=0;m=0
for _ in range(60000):
    i,k=rng.randrange(80),rng.randrange(400); mix=[(r,rng.randint(1,5)) for r in rng.sample(["haem","gel","silk","plates","hoard"],rng.randint(0,4))]; q=rng.randint(0,20); N=rng.choice((6,9,12))
    x,y=W._slot(i,k,mix,q,N),P.slot(i,k,mix,q,N); m+=1; bad+=any(x[c]!=y[c] for c in ("gap","empties","res","u","n"))
print("slots differ",bad,"of",m)

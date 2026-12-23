import sys,os,json,math,types; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
from sentient.hollow import ways as W
import subprocess
src=subprocess.check_output(["git","show","fp/ways1:sentient/hollow/ways_path.py"],text=True)
P=types.ModuleType("P"); exec(src,P.__dict__)
R="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/"
for z in ("small","medium","large"):
    f=json.load(open(R+"fixture_%s.json"%z)); L=f["local_ways"]
    for i,d in enumerate(L):
        try: w=W.Way(i,d)
        except Exception as e: print(z,d.get("id"),"ERR",e); continue
        p=P.fillet(d["pts"],d["loop"]); worst=max(math.dist(w.at(s)[:3],P.at(p,s)[:3]) for s in [j*.5 for j in range(int(min(w.len,p["len"])*2))])
        print(z,d["id"],d["m"],"plan len",round(d["len"],3),"path",round(p["len"],3),"ways2",round(w.len,3),"slots",d["slots"],w.slots,"worst apart m",round(worst,3),"st",[(s["do"],s["dev"],s["arm"]) for s in w.st][:3])
mix=[["haem",5],["gel",2],["silk",3]]
W.mix32=P.mix32
bad=n=0
for i in range(20):
    for k in range(200):
        a=P.slot(i,k,mix,10,8); b=W.slot_rule(i,k,mix); n+=1
        A=(a["gap"],a["empties"],a["res"] if not a["gap"] and not a["empties"] else None); B=(b is None, b is not None and not b[0], b[0] if b and b[0] else None)
        bad+=A!=B
print("slot rule differs (with ways1's mix32 imported)",bad,"of",n)

"""Each citation of 03_economy.md that names a file, with the line it points to AT A COMMIT (cites_at.py <commit>)."""
import re, subprocess, sys
R="/home/user/sentient_npc_worldsim_xxx_medacurt"; c=sys.argv[1]
doc=open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md",encoding="utf-8").read().split("\n")
cache={}
def lines(f):
    if f not in cache:
        cache[f]=None
        for d in ("sentient/hollow/","tests/","tools/","sentient/hollow/hive2/","sentient/net/","sentient/",""):
            g=subprocess.run(["git","-C",R,"show","%s:%s%s"%(c,d,f)],capture_output=True,text=True)
            if g.returncode==0: cache[f]=g.stdout.split("\n"); break
    return cache[f]
n=bad=0
for i,l in enumerate(doc,1):
    for m in re.finditer(r"([a-z_0-9/]+\.py):(\d+)(?:-(\d+))?((?:, \d+)*)",l):
        f=m.group(1); L=lines(f)
        for k in [m.group(2)]+([m.group(3)] if m.group(3) else [])+[x for x in m.group(4).replace(" ","").split(",") if x]:
            n+=1
            if L is None: print("NO FILE",i,f); bad+=1; continue
            t=L[int(k)-1] if int(k)<=len(L) else "OUT OF FILE"
            if t in ("","OUT OF FILE"): bad+=1
            print("%4d %-22s %5s | %s"%(i,f,k,t.strip()[:110]))
print(n,"citations,",bad,"bad")

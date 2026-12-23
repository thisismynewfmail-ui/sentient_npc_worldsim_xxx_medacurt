"""cmp_owner.py <gate file> - each kind's red checks on the trial tree against its builder's own newest log of the same runner"""
import re,sys,glob,os
F="/tmp/claude-0/s/700943689241/scratchpad/factory/"
dirs=[os.path.basename(d) for d in glob.glob(F+"runs/d*") if os.path.isdir(d)]
res={}
for l in open(sys.argv[1]):
    m=re.search(r"--kind (\w+)\] (\w+) rc=(\d+).*log=(\S+)",l)
    if not m or m[3]=="0": continue
    k,su,rc,log=m.groups()
    t=open(log,errors="replace").read()
    fails=[x[:260] for x in t.splitlines() if x.startswith("FAIL")]
    own=[d for d in dirs if d.split("-",1)[-1]==k or d.split("-",1)[-1].startswith(k+"-")]
    logs=sorted([x for d in own for x in glob.glob(F+"runs/%s/logs/*%s*.log"%(d,su))],key=os.path.getmtime)
    logs=[x for x in logs if "--kind %s"%k in open(x,errors="replace").readline() ]
    o=logs[-1] if logs else None
    ot=open(o,errors="replace").read() if o else ""
    of={re.sub(r"[\d.]+","#",x[:70]) for x in ot.splitlines() if x.startswith("FAIL")}
    res.setdefault(k,[]).append((su,rc,log,fails,o,(ot.strip().splitlines() or [""])[-1][:20],[f for f in fails if re.sub(r"[\d.]+","#",f[:70]) not in of]))
if __name__=="__main__":
    for k,v in sorted(res.items()):
        for su,rc,log,f,o,orc,new in v:
            print("##",k,su,"rc",rc,len(f),"red; owner's",o and os.path.relpath(o,F),orc,"| red only here:",len(new))
            for x in new: print("    ",x[:230])

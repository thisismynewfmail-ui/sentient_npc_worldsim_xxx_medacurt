"""the way on, waiting, aside: the server's own places as seats for check_fit.  fit.py <heights> [set-regex]"""
import re,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
M=os.getcwd(); sys.path[:0]=[M]
from sentient.hollow.dev_lavage import Lavage as K
O=os.path.dirname(os.path.abspath(__file__))
src=open(M+"/web/js/hollow/kind_lavage.js").read()
want=re.compile(sys.argv[2] if len(sys.argv)>2 else ".")
jobs=[]
for v,var in (("lo","long"),("sh","short")):
    dev={"var":var,"path":[0]*(20 if var=="long" else 9)}
    at=lambda s,p: (lambda r:[r[0],r[3],-r[1],r[2]])(K.stand_at(dev,s,p))
    sets={"wait":[(s,-2) for s in range(4)],"aside":[(s,99) for s in range(4)]}
    for s in range(4): sets["on%d"%s]=[(s,p) for p in (-.9,-.6,-.45,-.3)]
    for s in ((1,2) if var=="long" else (3,0)): sets["off%d"%s]=[(s,K.off_at(dev,s)+d) for d in (.3,.55,.8,1.0)]
    for n,ps in sets.items():
        if not want.search(v+"_"+n): continue
        seats=[at(s,p) for s,p in ps]; d=f"{O}/fit/{v}_{n}"; os.makedirs(d,exist_ok=True)
        t=re.sub(r"seats: \[\[-1\.1.*?\]\], pose","seats: "+repr([[round(x,4) for x in q] for q in seats])+", pose",src,count=1); assert t!=src
        t2=re.sub(r"  demo: \{ st: .*?occ: 4 \},","  demo: { st: { d: 0, v: 0, o: [3, 3, 3, 3], vap: 1, ht: 1, vw: 0, jam: 0, n: 4 }, occ: 4%s },"%(", g: { var: 'short' }" if v=="sh" else ""),t,1); assert t2!=t
        t3=t2.replace("  carried: true,\n","").replace("  slotFrame(D, dev, s, out) {","  slotFrameX(D, dev, s, out) {"); assert t3!=t2
        open(d+"/kind_lavage.js","w").write(t3)
        for i in range(4): jobs.append((v+"_"+n,i,ps[i],seats[i]))
H="/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun"
def run(j):
    r=subprocess.run([H,"d3-lavage","light","600","/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/check_fit.py",f"{O}/fit/{j[0]}/kind_lavage.js",M+"/web/js/hollow/pose_lavage.js","--repo",M,"--slot",str(j[1]),"--modes","walk","--heights",sys.argv[1]],cwd=M,capture_output=True,text=True)
    m=re.search(r"log=(\S+)",r.stdout+r.stderr)
    return j,open(m.group(1)).read() if m else r.stdout+r.stderr
with ThreadPoolExecutor(4) as ex:
    for (n,i,(s,p),seat),o in ex.map(run,jobs):
        print("==",n,"slot",s,"p %.2f"%p,[round(x,2) for x in seat], "" if "seat at" in o else "NO RESULT "+o[-400:])
        print("\n".join(l[:190] for l in o.splitlines() if not l.startswith("#") and ("FAIL" in l or l.startswith("       ") or "Error" in l)),flush=True)

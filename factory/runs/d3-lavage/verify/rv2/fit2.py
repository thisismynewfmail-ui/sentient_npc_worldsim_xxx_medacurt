import re,os,math,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
M,O=sys.argv[1:3]; src=open(M+"/web/js/hollow/kind_lavage.js").read()
FL=.085
def lane(short,slot,p):
    s=-1 if slot%2==0 else 1; row=(slot>>1)&1; off=(7 if short else 17)+1.6+(1-row)
    if p<0:
        k=min(1,-p/1.2); return [s*(1.5 if short else 1.1)*k, FL*(1-k)+.24*k*(1-k), row*k+(1.6*k*(1-k) if short else 0), 0]
    if p<=off: return [0,FL,-p,0]
    k=min(1,(p-off)/1.2); return [s*1.1*k, FL*(1-k), -off, s*.5*math.pi*k]
sets={}
for v,sh in (("lo",0),("sh",1)):
    L=17 if not sh else 7
    sets[v+"_wait"]=(sh,[lane(sh,s,-2) for s in range(4)])
    sets[v+"_aside"]=(sh,[lane(sh,s,99) for s in range(4)])
    sets[v+"_on0"]=(sh,[lane(sh,0,p) for p in (-.9,-.6,-.3,0)])
    sets[v+"_on3"]=(sh,[lane(sh,3,p) for p in (-.9,-.6,-.3,0)])
    sets[v+"_on1"]=(sh,[lane(sh,1,p) for p in (-.9,-.6,-.3,0)])
    sets[v+"_off2"]=(sh,[lane(sh,2,L+1.6+d) for d in (0,.3,.6,.9)])
    sets[v+"_off1"]=(sh,[lane(sh,1,L+2.6+d) for d in (0,.3,.6,.9)])
    sets[v+"_pil"]=(sh,[lane(sh,0,p) for p in ((1,3,5,7) if sh else (3,9,13,17))])
    sets[v+"_ribs"]=(sh,[lane(sh,0,p) for p in ((.4,1.6,5.6,7.6) if sh else (2.4,3.6,12.4,17.6))])
sets={k:v for k,v in sets.items() if k in ("sh_wait","lo_wait","lo_on1","lo_on3","sh_on3","sh_on1","lo_off2","sh_aside")}
jobs=[]
for n,(sh,seats) in sets.items():
    d=f"{O}/fit2/{n}"; os.makedirs(d,exist_ok=True)
    t=src.replace("seats: [[-1.1, 0, 0, 0], [1.1, 0, 0, 0], [-1.1, 0, 1, 0], [1.1, 0, 1, 0]]","seats: "+repr([[round(x,4) for x in q] for q in seats]),1)
    assert t!=src
    t2=re.sub(r"  demo: \{ st: .*?occ: 4 \},","  demo: { st: { d: 0, v: 0, o: [3, 3, 3, 3], vap: 1, ht: 1, vw: 0, jam: 0, n: 4 }, occ: 4%s },"%(", g: { var: 'short' }" if sh else ""),t,1); assert t2!=t
    # carried hold off so she stands at the seat
    t3=t2.replace("  carried: true,\n","").replace("  slotFrame(D, dev, s, out) {","  slotFrameX(D, dev, s, out) {"); assert t3!=t2
    open(d+"/kind_lavage.js","w").write(t3)
    for s in range(4): jobs.append((n,s,seats[s]))
H="/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun"
def run(j):
    n,s,seat=j
    r=subprocess.run([H,"d3-lavage-rv2","light","400","/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/check_fit.py",f"{O}/fit2/{n}/kind_lavage.js",M+"/web/js/hollow/pose_lavage.js","--repo",M,"--slot",str(s),"--modes","walk,panic:1","--heights",sys.argv[3]],cwd=M,capture_output=True,text=True)
    log=re.search(r"log=(\S+)",r.stdout+r.stderr).group(1)
    return j,open(log).read()
with ThreadPoolExecutor(3) as ex:
    for (n,s,seat),o in ex.map(run,jobs):
        print("==",n,s,[round(x,2) for x in seat]); print("\n".join(l[:200] for l in o.splitlines() if not l.startswith("#") and ("FAIL" in l or l.startswith("       ") or "seat at" in l or "Error" in l)),flush=True)

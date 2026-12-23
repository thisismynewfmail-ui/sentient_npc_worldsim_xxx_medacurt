"""the edge: at x off the middle and z behind the entry, which heights of her soles are neither in the machine nor in the air"""
import re,os,subprocess
from concurrent.futures import ThreadPoolExecutor
M=os.getcwd(); O=os.path.dirname(os.path.abspath(__file__)); F="/tmp/claude-0/s/700943689241/scratchpad/factory"
src=open(M+"/web/js/hollow/kind_lavage.js").read(); jobs=[]
P=[(v,x,z,u) for v,z in (("lo",0.),("sh",.38)) for x in (.6,.66,.72,.78,.84) for u in (0,.03,.06,.085)]
P+=[("lo",.4,z,u) for z in (.55,.62,.7,.78) for u in (0,.03,.06,.085)]
G={}
for q in P: G.setdefault(q[0],[]).append(q)
for v,qs in G.items():
    for a in range(0,len(qs),4):
        c=qs[a:a+4]; seats=[[x,u,z,0] for _,x,z,u in c]; d=f"{O}/fit/sw_{v}{a}"; os.makedirs(d,exist_ok=True)
        t=re.sub(r"seats: \[\[-1\.1.*?\]\], pose","seats: "+repr(seats)+", pose",src,count=1)
        t=re.sub(r"  demo: \{ st: .*?occ: 4 \},","  demo: { st: { d: 0, v: 0, o: [3, 3, 3, 3], vap: 1, ht: 1, vw: 0, jam: 0, n: 4 }, occ: 4%s },"%(", g: { var: 'short' }" if v=="sh" else ""),t,count=1)
        t=t.replace("  carried: true,\n","").replace("  slotFrame(D, dev, s, out) {","  slotFrameX(D, dev, s, out) {")
        open(d+"/kind_lavage.js","w").write(t); jobs+=[(d,i,c[i]) for i in range(4)]
def run(j):
    r=subprocess.run([F+"/plan/bin/hrun","d3-lavage","light","600",F+"/runs/devkit/demo/look/check_fit.py",j[0]+"/kind_lavage.js",M+"/web/js/hollow/pose_lavage.js","--repo",M,"--slot",str(j[1]),"--modes","walk","--heights","1.5,1.67,1.92"],cwd=M,capture_output=True,text=True)
    m=re.search(r"log=(\S+)",r.stdout+r.stderr); return j,open(m.group(1)).read() if m else r.stdout+r.stderr
with ThreadPoolExecutor(5) as ex:
    for (d,i,q),o in ex.map(run,jobs):
        inside=re.findall(r"([\d.]+) cm at",o); sole=re.search(r"FAIL both soles.*?;(.*)",o); cl=re.findall(r"about (\d+) cm2",o)
        print(q,"in",max(map(float,inside),default=0),"cloth",max(map(int,cl),default=0),"sole",(sole.group(1).strip() if sole else "ok"),"" if "seat at" in o else "NORES",flush=True)

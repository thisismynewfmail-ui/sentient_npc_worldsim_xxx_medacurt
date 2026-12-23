"""a7_lung.mjs on the Lung branch's client (tmp/wp19-rv/lung), as it is and with my patch 4 (argument: a7b.mjs or a7_lung.mjs)"""
import os,shutil,subprocess,sys,tempfile
base="/tmp/claude-0/s/700943689241/scratchpad/factory"
D=base+"/tmp/wp19-rv/lung"
three="file://"+D+"/web/lib/three.module.min.js"
for patch in (None, base+"/runs/wp19-rv/fix/4_shut_on_her_model.patch"):
    tmp=tempfile.mkdtemp(prefix="lung_",dir=base+"/tmp/wp19-rv")
    shutil.copytree(D+"/web", tmp+"/web")
    if patch:
        r=subprocess.run(["patch","-p1","-f","-s","-i",patch],cwd=tmp,capture_output=True,text=True); assert r.returncode==0, r.stdout+r.stderr
    for sub in ("","hollow"):
        os.makedirs(os.path.join(tmp,"js",sub),exist_ok=True)
        d=os.path.join(tmp,"web","js",sub)
        for n in os.listdir(d):
            if n.endswith(".js"): open(os.path.join(tmp,"js",sub,n),"w").write(open(os.path.join(d,n),encoding="utf-8").read().replace("from 'three'","from '%s'"%three))
    open(tmp+"/package.json","w").write('{"type":"module"}')
    shutil.copy(base+"/runs/wp19-rv/probes/atk/a7_lung.mjs",tmp+"/p.mjs")
    r=subprocess.run(["nice","-n","12","node",tmp+"/p.mjs","file://"+tmp],capture_output=True,text=True,timeout=100)
    print("== "+("with patch 4" if patch else "as it is")); print(r.stdout[-1800:],r.stderr[-1200:]); shutil.rmtree(tmp)

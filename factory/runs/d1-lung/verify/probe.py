import sys, os, shutil, subprocess, tempfile, importlib.util
F="/tmp/claude-0/s/700943689241/scratchpad/factory"; V=F+"/runs/d1-lung/verify"; W=sys.argv[1]; tail=sys.argv[2]
sp=importlib.util.spec_from_file_location("run",F+"/runs/devkit/demo/client/run.py"); R=importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
tmp=tempfile.mkdtemp(prefix="lungv_")
p=R.start(W,tmp,"lung"); p.kill(); p.wait()
shutil.copy(V+"/geo/geom.json",tmp)
src=open(tmp+"/check.mjs").read(); i=src.index("\n{\n  // ---"); open(tmp+"/probe.mjs","w").write(src[:i]+"\n"+open(tail).read())
q=subprocess.run([R.NODE,tmp+"/probe.mjs","file://"+tmp,"lung"],capture_output=True,text=True); print(q.stdout[-20000:]); print(q.stderr[-3000:]); shutil.rmtree(tmp)

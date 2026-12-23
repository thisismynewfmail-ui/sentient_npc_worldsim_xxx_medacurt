# probe.py key body.js out : FIT_JS's world and women with another loop
import sys, json, os, tempfile, shutil
root=os.getcwd(); sys.path.insert(0, root+"/tests"); sys.path.insert(0, root)
import test_hollow_people as T
key=sys.argv[1]; tmp=tempfile.mkdtemp()
T.fit_modules(tmp)
js=T.FIT_JS; js=js[:js.index("// ---- each seat in turn")]+open(sys.argv[2]).read()+"\nconsole.log(JSON.stringify(out));"
cfg={"clothes":T.clothes_templates(),"every":4,"h":0.008,"heights":[1.5,1.67,1.92],"looks":[],"key":key,"modes":T.fit_modes(T.captive_mind(),key,True)}
r=T.node_run("node",tmp,"probe.mjs",js.replace("/*CFG*/{}",json.dumps(cfg)))
shutil.rmtree(tmp)
json.dump(r,open(sys.argv[3],"w"))

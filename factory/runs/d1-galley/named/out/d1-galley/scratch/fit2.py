"""The suite's own fit (tests/test_hollow_people.py FIT_JS) for the seats named, each hit with the bone of the moving mesh, the oar's place and the demo state."""
import sys, os, json, tempfile, shutil
R=os.getcwd(); sys.path[:0]=[R, R+"/tests"]
import test_hollow_people as T
slots=json.loads(sys.argv[1]) if len(sys.argv)>1 else [0,1]
js=T.FIT_JS
def r(a,b):
    global js
    assert js.count(a)==1,(js.count(a),a); js=js.replace(a,b)
r("for (let slot = 0; slot < M.seats.length; slot++) {","for (const slot of %s) {"%json.dumps(slots))
r("for (let i = 0; i < P4.length; i += 4) {","for (let i = 0; i < P4.length; i += 4) { const ak = bones ? '#' + Math.floor(P4[i + 3] + 0.5) : ''; if (ak) { who = names.indexOf(label + ak); if (who < 0) { who = names.length; names.push(label + ak); } }")
r("where = [h, look, mode]","where = [h, look, mode + ' ' + (st === demo.st2 ? 'st2' : 'st') + ' i' + i + ' fi ' + dev.vis.a.fi[slot].toFixed(2) + ' ship ' + dev.vis.a.ship[slot].toFixed(2)]")
import subprocess
node=shutil.which("node")
tmp=tempfile.mkdtemp(prefix="fit2_"); T.fit_modules(tmp)
quick="-q" in sys.argv
cfg={"clothes":T.clothes_templates(),"every":4,"h":0.01,"heights":[1.5,1.67,1.92],"looks":["slim","broad and long-haired","long skirt","dress"],"modes":[["endure",0,0],["struggle",1,0],["despair",0,1]],"key":"galley"}
res=T.node_run(node,tmp,"f.mjs",js.replace("/*CFG*/{}",json.dumps(cfg)))
shutil.rmtree(tmp)
for s,seat in zip(slots,res["seats"]):
    print("seat",s,res["errors"])
    for k,v in seat["hits"][:26]:
        print("  %s %5.1f cm  %s  %s %s"%("BAD" if v["v"]>T.fit_limit(k) else "   ",v["v"]*100,k,v["at"],v["where"]))
    for f in T.fit_faults(dict(seat,hits=[]),res["h"]): print("  CLOTH",f)

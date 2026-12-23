"""What of her leaves her niche (x +-0.5, z the wall's back 1.5 = 1.1 in her frame, y the ceiling 2.0 = 1.92 above the treadle), per mode, height, look."""
import sys,json,shutil,tempfile,re,os
L="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look"; sys.path.insert(0,L)
import _mods
repo=sys.argv[1]; pose=repo+"/web/js/hollow/pose_shelfward.js"
s=open(L+"/check_pose.mjs").read()
s=re.sub(r"const CALM = .*","const CALM = CFG.modes.map((m) => [m, 0, 0.2]), FIGHT = [];",s)
s=s.replace("for (const [mode, sg, sa] of list) {","for (const [mode, sg, sa] of list) for (const slot of [0,1]) {",1).replace("s: 0, f: 0 }, cb)","s: slot, f: 0 }, cb)",1)
s=s.replace("const n = part(m, o), b = box[n] || (box[n] =","const n = mode + (['watch','count','listen'].includes(mode) ? slot : '') + '|' + look + '|' + part(m, o), b = box[n] || (box[n] =")
s=s.replace("CFG.modes) for (const h of [1.52","['doze']) for (const h of [1.52")
d=tempfile.mkdtemp(prefix="sw_"); open(d+"/check_room.mjs","w").write(s); shutil.copy(L+"/_device.mjs",d)
_mods.__file__=d+"/_mods.py"
t=tempfile.mkdtemp(prefix="sw_")
three=_mods.copy(repo,t,[pose])
modes="doze despair endure limp faint call talk panic struggle watch walk hum".split()
r=_mods.run(t,three,"check_room.mjs",{"key":"shelfward","file":"shelfward","hx":{},"modes":modes,"heights":[1.5,1.67,1.92],"clothes":_mods.clothes(repo)})
shutil.rmtree(t);shutil.rmtree(d)
for h,what,b in r["room"]:
    if what!="calm":continue
    agg={}
    for k,v in b.items():
        m,look,p=k.split("|")
        # v: x0 y0 z0 x1 y1 z1
        for nm,o in (("side",max(-v[0],v[3])-0.5),("back",v[5]-1.1),("ceiling",v[4]-1.92),("floor",-v[1]),("front of grille",-v[2]-0.84)):
            if o>0.02:
                a=agg.setdefault((m,nm),[]); a.append((round(o*100,1),p,look))
    for k in sorted(agg): print("%.2f"%h,*k,"worst cm:",sorted(agg[k],reverse=True)[:5])

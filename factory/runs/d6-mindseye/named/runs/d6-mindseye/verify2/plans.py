import os,re,json,subprocess,shutil,sys
sys.path.insert(0,"/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d6-mindseye"); from sentient.hollow import kindspec as KS
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d6-mindseye"; T="/tmp/claude-0/s/066931837401/scratchpad/d6-mindseye-v-rv2/js"; shutil.rmtree(T,ignore_errors=True)
three="file://"+W+"/web/lib/three.module.min.js"
for sub in ("","hollow"):
    os.makedirs(os.path.join(T,sub),exist_ok=True); s=os.path.join(W,"web/js",sub)
    for n in os.listdir(s):
        if n.endswith(".js"): open(os.path.join(T,sub,n),"w").write(re.sub(r"from 'three'","from '%s'"%three,open(os.path.join(s,n)).read()))
open(T+"/package.json","w").write('{"type":"module"}')
open(T+"/r.js","w").write("import {planOf} from './hollow/kind_mindseye.js';const o={};for(const k of %s)o[k]=planOf(k);console.log(JSON.stringify(o));"%json.dumps(sorted(KS.SPECS)))
o=json.loads(subprocess.run(["node",T+"/r.js"],capture_output=True,text=True).stdout)
from PIL import Image,ImageDraw
ks=sorted(o); C=8; w,h=190,240; im=Image.new("RGB",(C*w,-(-len(ks)//C)*h),"white"); d=ImageDraw.Draw(im)
for i,k in enumerate(ks):
    x0,y0=i%C*w+w/2,i//C*h+h/2+8
    for l in o[k]: d.line([(x0+p[0]*125,y0-p[1]*125) for p in l["pts"]],fill="black",width=max(1,round(l["w"]*170)))
    d.text((i%C*w+4,i//C*h+2),k,fill="red")
im.save("/tmp/claude-0/s/066931837401/scratchpad/d6-mindseye-v-rv2/plans.png"); print(im.size,len(ks))

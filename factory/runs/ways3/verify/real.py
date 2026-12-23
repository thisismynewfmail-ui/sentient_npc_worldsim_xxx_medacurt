# the server's slots and path against the browser's, over the ways of a real plan (fp/ways1 at its tip)
import json,subprocess,sys,glob
sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-ways3b')
from sentient.hollow import ways_path as WP
m=json.load(open(sorted(glob.glob('/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways3-v/real/cache/*/meta.json'))[0]))
W=m['plan']['ways'];print(len(W),'ways:',[(w['id'],w['m'],w['slots'],round(w['len'],2),len(w['hatch']),len(w['wheels'])) for w in W])
js="""import fs from 'node:fs';import * as M from '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-ways3b/web/js/hollow/ways_math.js';
const W=JSON.parse(fs.readFileSync(0));console.log(JSON.stringify(W.map((w,i)=>{const F=M.fillet(w.pts,w.loop),a=[];for(let k=0;k<w.slots;k++){const s=M.slot(i,k,w.mix,Object.fromEntries(w.mix.map(q=>[q[0],.5])));a.push([s.gap,s.empty,s.res,...M.at(F,k*w.pitch).slice(0,3)])}return [F.len,a]})))"""
r=json.loads(subprocess.run(['node','--input-type=module','-e',js],input=json.dumps(W),capture_output=True,text=True,check=True).stdout)
dl=dp=0;bad=n=0
for i,(w,(l,a)) in enumerate(zip(W,r)):
    P=WP.fillet(w['pts'],w['loop']);dl=max(dl,abs(l-P['len']))
    for k,x in enumerate(a):
        s=WP.slot(i,k,w['mix'],10,9);n+=1
        bad+= (s['gap'],s['empties'],None if s['gap'] or s['empties'] else s['res'])!=(x[0],x[1],x[2])
        p=WP.at(P,k*w['pitch']);dp=max(dp,sum((p[j]-x[3+j])**2 for j in range(3))**.5)
print('len diff',dl,'m; point diff',dp,'m; slots showing another thing than the server says',bad,'of',n)

"""triangles by source line of kind_lexicon.js (parts(1) and the skinned shapes)"""
import os,re,sys,tempfile,shutil,subprocess
sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look')
import _mods
W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon'
t=tempfile.mkdtemp()
_mods.copy(W,t)
p=t+'/hollow/kind_lexicon.mjs'; s=open(p).read()
for f in ('sweep','latheX','ribBand','webbing','horn','conduit','carapace','rootFlare','boneKnot','tendonWrap','spineColumn','box','seatGeo'):
    s=re.sub(r'(?<![\w.])%s\('%f,'T_("%s",%s)('%(f,f),s)
s+='''
export const TT={};
function T_(n,f){return (...a)=>{const r=f(...a),L=(new Error().stack.split('\\n')[2].match(/mjs:(\\d+)/)||[])[1];const c=(g)=>g&&g.index?g.index.count/3:0;let k=r.isBufferGeometry?c(r):Object.values(r).reduce((x,g)=>x+(g&&g.isBufferGeometry?c(g):0),0);const key=L+' '+n;if(globalThis.ON)TT[key]=(TT[key]||0)+k;return r;};}
'''
open(p,'w').write(s)
open(t+'/x.mjs','w').write('''import {default as K,TT} from './hollow/kind_lexicon.mjs';globalThis.ON=1;K.parts(1);for(const k in TT)console.log(TT[k],k);''')
r=subprocess.run(['node',t+'/x.mjs'],capture_output=True,text=True); 
src=open(p).read().split('\n')
for l in sorted(r.stdout.split('\n'),key=lambda l:-int(l.split()[0]) if l else 0):
    if l: print(l, '|', src[int(l.split()[1])-1].strip()[:90])
print(r.stderr[-800:]); shutil.rmtree(t)

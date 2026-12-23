# triangles by the line of kind_thorn.js that makes them (biomech calls wrapped), near
import re,os,shutil,subprocess
F='/tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn/pt'; W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/web'
shutil.rmtree(F,ignore_errors=True); shutil.copytree(W+'/js',F+'/js')
for r,_,fs in os.walk(F+'/js'):
    for f in fs:
        if f.endswith('.js'):
            p=r+'/'+f; s=open(p).read(); s=s.replace("from 'three'","from 'file://%s/lib/three.module.min.js'"%W)
            if f=='kind_thorn.js': s+="\nexport { shapes };\n"
            open(p,'w').write(s)
open(F+'/package.json','w').write('{"type":"module"}')
open(F+'/go.mjs','w').write('''
import KIND, {shapes} from './js/hollow/kind_thorn.js';
const tri=(g)=>g.index?g.index.count/3:g.attributes.position.count/3;
for (const q of [1,.5]) { const o={}; const P=Array.prototype.push; Array.prototype.push=function(...a){ for(const g of a) if(g&&g.isBufferGeometry){const l=(new Error().stack.split('\\n').find(x=>x.includes('kind_thorn'))||'').match(/js:(\\d+)/); const k=l?l[1]:'?'; P.call(L,[k,tri(g)]);} return P.apply(this,a)}; const L=[]; const r=KIND.parts(q); const n=L.length; for(let i=0;i<n;i++) o[L[i][0]]=(o[L[i][0]]||0)+L[i][1]; Array.prototype.push=P; console.log(q,JSON.stringify(o)); }
const g={}; shapes(g); for(const k in g) console.log(k,tri(g[k]));
''')
print(subprocess.run(['node',F+'/go.mjs'],capture_output=True,text=True))

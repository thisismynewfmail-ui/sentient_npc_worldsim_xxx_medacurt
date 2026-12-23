"""triangles of every part list of kind_throatway.js (near), by index: python3 -B count.py"""
import subprocess,os,tempfile,shutil,glob
X='/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-throatway/tree'
t=tempfile.mkdtemp()
try:
    os.makedirs(t+'/js/hollow'); lib='file://'+X+'/web/lib/three.module.min.js'
    for d in ('js','js/hollow'):
        for f in glob.glob(X+'/web/'+d+'/*.js'): open(t+'/'+d+'/'+os.path.basename(f),'w').write(open(f).read().replace("from 'three'","from '%s'"%lib))
    open(t+'/package.json','w').write('{"type":"module"}')
    open(t+'/c.mjs','w').write("""import K from './js/hollow/kind_throatway.js';
for (const q of [1,.45]) { const P=K.parts(q,''); for (const p in P) for (const m in P[p]) { const n=P[p][m].map(g=>(g.index?g.index.count:g.attributes.position.count)/3); console.log(q,p,m,n.reduce((a,b)=>a+b,0),n.join(' ')); } }""")
    print(subprocess.run(['node',t+'/c.mjs'],capture_output=True,text=True))if 0 else print(subprocess.run(['node',t+'/c.mjs'],capture_output=True,text=True).stdout)
finally: shutil.rmtree(t)

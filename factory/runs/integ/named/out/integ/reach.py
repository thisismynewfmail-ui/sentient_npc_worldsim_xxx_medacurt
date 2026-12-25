import os,sys; sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import test_hollow_people as T, shutil, tempfile, json
tmp=tempfile.mkdtemp(prefix="hollow_reach_"); T.copy_modules(tmp)
import re
PSET=[a.split('=') for a in sys.argv[1:]]
for k,v in PSET:
    f=tmp+'/hollow/pose_%s.mjs'%k; q=open(f).read(); x,y,z=v.split(','); q=re.sub(r'(PLATE|REST|GRIP) = Object.freeze\(\{ x: \S+ y: \S+ z: [-0-9.]+',r'\1 = Object.freeze({ x: %s, y: %s, z: %s'%(x,y,z),q); open(f,'w').write(q)
JS=T.FIT_JS.split("// ---- a small world")[0].replace("const KEY = CFG.key, K = kindDef(KEY), M = kindMeta(KEY), out = { errors: PO.POSE_ERRORS.slice() };\n","").split("if (!K)")[0]+r"""
const woman = (h, x) => Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' }, x);
for (const [k, ms] of [['lexicon', ['answer', 'hoarse', 'lie', 'struggle']], ['murmur', ['speak', 'endure','struggle']], ['ganglion', ['engaged','struggle']], ['inmost', ['calm','panic']]]) for (const h of [1.5, 1.67, 1.92]) {
  const R = [];
  for (const [nm,x] of Object.entries({ slim: {}, broad: { fat: 0.6, form: 'classic', face: { hips: 1.8 } }, sturdy: { form: 'sturdy' } })) for (const m of ms) for (const sa of [0, 1]) {
    const M = new P.HumanModel(woman(h, x)); PO.HAND[4] = 9; let w = 0;
    for (let i = 0; i < 40; i++) { const hold = { k, m, sg: m==='struggle'?1:0, sa, at: [0,0,0], s: 0, f: 0 }; M.holdPlace(hold, .05); M.update(.05, { anim: 'idle', pose: 'hold', em: ['fear', .5], hold }, { worldPos: { x:0,y:0,z:0 }, dist: 4 }); w = Math.max(w, PO.HAND[4]); }
    R.push((w * 1000).toFixed(0));
  }
  console.log(k, h, R.join(' '));
}
"""
JS=JS.replace("/*CFG*/{}",json.dumps({"clothes":T.clothes_templates()})).replace("console.log(k, h, R.join(' '))","OUT.push([k, h, R.join(' ')])").replace("for (const [k, ms]","const OUT = [];\nfor (const [k, ms]",1)+"\nconsole.log(JSON.stringify(OUT));"
for x in T.node_run(shutil.which("node"),tmp,"reach.mjs",JS) or []: print(*x)
shutil.rmtree(tmp)

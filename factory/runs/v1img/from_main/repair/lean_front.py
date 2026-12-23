"""Which way is a person's front, and which way do person.js's bends go?  z of the knees when she sits and of the hands when she reaches
(her front), and of the neck when she bends, crouches, runs, is sad.  Usage: lean_front.py <worktree>"""
import importlib.util, os, shutil, sys, tempfile
wt = sys.argv[1]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
src = tp.COCOON_JS
JS = src[:src.index("const THREE = await import('three');")] + r"""
const THREE = await import('three');
const P = await import('./person.mjs');
const { setReg } = await import('./reg.mjs');
setReg({ clothes: {} });
const app = { sex: 'f', age: 28, h: 1.7, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: {}, seed: 909, form: 'slim' };
const V = new THREE.Vector3(), out = {};
const run = (st) => {
  const m = new P.HumanModel(app), o = new THREE.Group(); o.add(m.group);
  for (let i = 0; i < 120; i++) m.update(1 / 30, Object.assign({ anim: 'idle', yaw: 0 }, st), { worldPos: o.position, dist: 6 });
  o.updateMatrixWorld(true);
  const z = (j) => +(100 * m.j[j].getWorldPosition(V).z).toFixed(0);
  return { hips: z('hips'), knee: z('kneeL'), neck: z('neck'), elbow: z('elbowL') };
};
for (const [k, st] of [['stands', {}], ['sits (knees = her front)', { sit: true }], ['bends', { anim: 'bend' }], ['crouches', { anim: 'crouch' }], ['vomits', { anim: 'vomit' }], ['saws', { anim: 'saw' }], ['sad', { em: ['sadness', 1] }], ['runs', { anim: 'run', speed: 5 }]]) out[k] = run(st);
console.log(JSON.stringify(out));
"""
TMP = tempfile.mkdtemp(prefix="lean_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
try:
    tp.copy_modules(TMP)
    for k, v in (tp.node_run(shutil.which("node"), TMP, "lean.mjs", JS) or {}).items(): print("%-26s z in cm: %s" % (k, v))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

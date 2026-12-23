"""Which way does each part of person.js's body language tip her?  The neck joint and the shoulders of a 1.92 m woman in the cocoon's
hold, and of a free one, against the same woman with no feeling: dz > 0 is backward (her face is toward -z).
Usage: lean_sign.py <worktree>"""
import importlib.util, json, os, shutil, sys, tempfile
wt = sys.argv[1]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
JS = tp.COCOON_JS[:tp.COCOON_JS.index("const { DeviceVisuals")] + r"""
const { setReg } = await import('./reg.mjs').catch(() => ({ setReg: null }));
""" if False else None
src = tp.COCOON_JS
head = src[:src.index("const THREE = await import('three');")]
JS = head + r"""
const THREE = await import('three');
const P = await import('./person.mjs');
const { setReg } = await import('./reg.mjs');
setReg({ clothes: {} });
const app = { sex: 'f', age: 28, h: 1.92, w: 70, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: {}, seed: 909, form: 'slim' };
const V = new THREE.Vector3();
const run = (st) => {
  const m = new P.HumanModel(app), o = new THREE.Group();
  o.add(m.group);
  let zn = 0, zs = 0, n = 0;
  for (let i = 0; i < 180; i++) {
    m.update(1 / 30, Object.assign({ anim: 'idle', yaw: 0 }, st), { worldPos: o.position, dist: 6 });
    if (i >= 60) { o.updateMatrixWorld(true); zn += m.j.neck.getWorldPosition(V).z; zs += m.j.shoulderL.getWorldPosition(V).z; n++; }
  }
  return [zn / n, zs / n];
};
const hold = { pose: 'hold', hold: { k: 'cocoon', m: 'endure', at: [0, 0, 0], s: 0, f: 0, sg: 0, sa: 0 } };
const out = {};
for (const [name, base] of [['held in the cocoon', hold], ['standing free', {}]]) {
  const z0 = run(base), L = out[name] = {};
  for (const [lab, st] of [['sadness', { em: ['sadness', 1] }], ['fear', { em: ['fear', 1] }], ['shame', { em: ['shame', 1] }], ['boredom', { em: ['boredom', 1] }], ['pride', { em: ['pride', 1] }], ['joy', { em: ['joy', 1] }],
    ['cold', { cold: 1 }], ['pain', { pain: 1 }], ['flinch', { flinch: 1 }], ['cold + pain', { cold: 1, pain: 1 }], ['sadness + cold + pain', { em: ['sadness', 1], cold: 1, pain: 1 }], ['pride + flinch', { em: ['pride', 1], flinch: 1 }]]) {
    const z = run(Object.assign({}, base, st)); L[lab] = z.map((v, i) => +(100 * (v - z0[i])).toFixed(1));
  }
}
const zc = run({ anim: 'crouch' }), z1 = run({}); out['crouch (free)'] = zc.map((v, i) => +(100 * (v - z1[i])).toFixed(1));
console.log(JSON.stringify(out));
"""
TMP = tempfile.mkdtemp(prefix="lean_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
try:
    tp.copy_modules(TMP)
    r = tp.node_run(shutil.which("node"), TMP, "lean.mjs", JS)
    if not r: sys.exit(1)
    for k, v in r.items():
        print(k + "   [neck, shoulder] cm toward her back" if isinstance(v, dict) else "%s: %s" % (k, v))
        if isinstance(v, dict):
            for a, b in v.items(): print("   %-24s %s" % (a, b))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

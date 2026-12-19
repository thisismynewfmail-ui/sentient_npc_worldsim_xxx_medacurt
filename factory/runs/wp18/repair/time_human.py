import json, os, shutil, subprocess, sys, tempfile
wt = os.path.abspath(sys.argv[1]); sys.path.insert(0, wt); sys.path.insert(0, os.path.join(wt, "tests")); os.chdir(wt)
import test_hollow_people as TP
JS = r"""
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} fillRect() {} drawImage() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const t0 = performance.now();
const THREE = await import('three');
const P = await import('./person.mjs');
const t1 = performance.now();
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const ms = [];
for (let i = 0; i < 21; i++) ms.push(new P.HumanModel(Object.assign({}, woman, { h: 1.5 + i * 0.02 })));
const t2 = performance.now();
const hold = { k: 'memory', m: 'panic', at: [8, 40, 8], s: 0, f: 0, sg: 0.3, sa: 0.2 };
for (let f = 0; f < 150; f++) for (const m of ms) m.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold }, { worldPos: new THREE.Vector3(), dist: 6 });
const t3 = performance.now();
console.log(JSON.stringify({ load: (t1 - t0).toFixed(0), build21: (t2 - t1).toFixed(0), update150x21: (t3 - t2).toFixed(0) }));
"""
tmp = tempfile.mkdtemp(prefix="wp18r_th_")
try:
    TP.copy_modules(tmp)
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    open(os.path.join(tmp, "run.mjs"), "w").write(JS.replace("import('three')", "import('file://%s')" % TP.THREE))
    pr = subprocess.run([shutil.which("node"), os.path.join(tmp, "run.mjs")], capture_output=True, text=True, cwd=tmp, timeout=300)
    print(pr.stdout, pr.stderr[-2000:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

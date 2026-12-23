import sys, os, tempfile, shutil, json
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look")
import _mods
tmp = tempfile.mkdtemp(prefix="alloc_")
three = _mods.copy(_mods.REPO, tmp, [_mods.__file__.replace("_mods.py", "pose_demo.js")])
js = r'''
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.document = { createElement: () => new Canvas() };
const PO = await import('./hollow/poses.mjs');
const SI = await import('./hollow/standins.mjs');
await import('./hollow/pose_demo.mjs');
const R = {};
PO.registerPose('empty', { pose(p, o, C) { PO.stand(p); PO.arms(p, 0.08); o.follow = true; } });
PO.registerPose('flinchy', { pose(p, o, C) { PO.stand(p); PO.arms(p, 0.08); o.follow = true; PO.flinch(p, PO.kickEnv(C.hold, 'jolt', 0.05, 0.1, 0.5)); } });
PO.registerPose('sins', { pose(p, o, C) { PO.stand(p); PO.arms(p, 0.08); o.follow = true; p.chestY = 0.1 * Math.sin(C.t * 2.4 + C.ph); } });
import { readFileSync, writeFileSync } from 'fs';
const src = readFileSync(new URL('./hollow/pose_demo.mjs', import.meta.url), 'utf8');
const V = { noc: [[/c01\(h.pu\)/, '(h.pu > 0 ? (h.pu < 1 ? h.pu : 1) : 0)']], noseat: [[/    seat\(p, C.B, o, C.px\);/, '    o.hipsY = 0.04 / C.S + C.B.legD * 0.3; p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -1.45; p.knR = -1.45;']],
  noheadx: [[/    p.headX = \(p.headX.*\n/, '']], nospine: [[/    p.spineX -= .*\n/, '']], nohead: [[/  head: 0.8,/, '']],
  all: [[/c01\(h.pu\)/, '(h.pu > 0 ? (h.pu < 1 ? h.pu : 1) : 0)'], [/    seat\(p, C.B, o, C.px\);/, '    o.hipsY = 0.04 / C.S + C.B.legD * 0.3; p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -1.45; p.knR = -1.45;']] };
for (const n in V) { let s = src.replace("registerPose('demo'", "registerPose('" + n + "'"); for (const [a, b] of V[n]) s = s.replace(a, b); writeFileSync(new URL('./hollow/pose_v' + n + '.mjs', import.meta.url), s); await import('./hollow/pose_v' + n + '.mjs'); }
for (const k of ['loom', 'empty', 'demo', 'noc', 'noseat', 'noheadx', 'nospine', 'nohead', 'all']) {
  const F = new SI.Figure(); F.reset(SI.parseLook(null, 'x'), 0);
  const hold = { k, m: 'watch', sg: 0, sa: 0.2, ey: NaN, at: [0, 60, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1, pu: 0.5 };
  F.stepDt = 1 / 60;
  for (let i = 0; i < 100000; i++) F.poseStep(hold);
  let best = 1e9;
  for (let r = 0; r < 6; r++) { globalThis.gc(); const a = process.memoryUsage().heapUsed; for (let i = 0; i < 20000; i++) F.poseStep(hold); best = Math.min(best, (process.memoryUsage().heapUsed - a) / 20000); }
  R[k + (R[k] !== undefined ? '2' : '')] = +best.toFixed(1);
}
console.log(JSON.stringify(R));
'''
open(os.path.join(tmp, "a.mjs"), "w").write(js)
import subprocess
r = subprocess.run(["node", "--expose-gc", os.path.join(tmp, "a.mjs")], capture_output=True, text=True, cwd=tmp)
print(r.stdout[-600:], r.stderr[-1500:])
shutil.rmtree(tmp)

"""Verifier probe (WP-10): does an upright seated adult fit inside biomech.capsule() with its own 'capsule' seat?
Copies web/js into a scratch dir (outside the repository), poses a HumanModel seated upright (poses.js 'loom', whose
origin is the seat surface) at several heights, and compares her crown with the capsule hull's inner top.
usage: python3 -B probe_capsule_fit.py <worktree>"""
import json, os, re, subprocess, sys, tempfile, shutil
WT = sys.argv[1]
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10-v/capsule_fit"
shutil.rmtree(OUT, ignore_errors=True)
THREE = os.path.join(WT, "web", "lib", "three.module.min.js")
for sub in ("", "hollow"):
    src = os.path.join(WT, "web", "js", sub)
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    for fn in sorted(os.listdir(src)):
        if not fn.endswith(".js"):
            continue
        txt = open(os.path.join(src, fn), encoding="utf-8").read()
        txt = re.sub(r"from '\./hollow/([a-z_]+)\.js'", r"from './hollow/\1.mjs'", txt)
        txt = re.sub(r"from '(\.\.?)/([a-z_]+)\.js'", r"from '\1/\2.mjs'", txt)
        open(os.path.join(OUT, sub, fn[:-3] + ".mjs"), "w", encoding="utf-8").write(txt.replace("from 'three'", "from 'file://%s'" % THREE))
JS = r"""
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('file://%THREE%');
const P = await import('./person.mjs');
const B = await import('./hollow/biomech.mjs');
const run = (m, s, secs) => { const n = Math.round(secs * 30); for (let i = 0; i < n; i++) { m.update(1 / 30, s, { worldPos: new THREE.Vector3(), dist: 4 }); if (s.hold) m.holdPlace(s.hold, 1 / 30); } };
const out = { women: [] };
for (const h of [1.5, 1.6, 1.67, 1.75, 1.85]) {
  const woman = { sex: 'f', age: 28, h, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' };
  const m = new P.HumanModel(woman);
  run(m, { anim: 'idle', pose: 'hold', hold: { k: 'loom', m: 'work' } }, 2);
  m.group.position.set(0, 0, 0); m.group.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(m.group);
  out.women.push({ h, crownAboveSeat: +box.max.y.toFixed(3), lowest: +box.min.y.toFixed(3), depth: +(box.max.z - box.min.z).toFixed(3) });
}
const c = B.capsule({});
const hull = new THREE.Box3().setFromBufferAttribute(c.shell.attributes.position);
const pad = new THREE.Box3().setFromBufferAttribute(c.pad.attributes.position);
// the hull's inner top right above the seat (x = 0, z = 0): the highest hull vertex near the seat's vertical
const p = c.shell.attributes.position; let topAtSeat = -1e9;
for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) < 0.08 && Math.abs(p.getZ(i)) < 0.15) topAtSeat = Math.max(topAtSeat, p.getY(i));
out.capsule = { hullMinY: +hull.min.y.toFixed(3), hullMaxY: +hull.max.y.toFixed(3), topAtSeat: +topAtSeat.toFixed(3), padTop: +pad.max.y.toFixed(3), seatH: B.SEAT_DEFS.capsule.h };
out.fit = out.women.map((w) => ({ h: w.h, crown: +(out.capsule.seatH + w.crownAboveSeat).toFixed(3), roof: out.capsule.topAtSeat, through: +(out.capsule.seatH + w.crownAboveSeat - out.capsule.topAtSeat).toFixed(3) }));
console.log(JSON.stringify(out));
""".replace("%THREE%", THREE)
open(os.path.join(OUT, "run.mjs"), "w").write(JS)
open(os.path.join(OUT, "package.json"), "w").write('{"type": "module"}')
r = subprocess.run(["node", os.path.join(OUT, "run.mjs")], capture_output=True, text=True, cwd=OUT, timeout=120)
print(r.stderr[-3000:])
print(json.dumps(json.loads(r.stdout.strip().splitlines()[-1]), indent=1))

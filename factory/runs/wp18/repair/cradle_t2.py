"""The cradle's bed gap over time for one woman (person.js HumanModel), dt 1/60: when she is laid down and after."""
import json, os, shutil, subprocess, sys, tempfile
wt = os.path.abspath(sys.argv[1]); sys.path.insert(0, wt); sys.path.insert(0, os.path.join(wt, "tests")); os.chdir(wt)
H_ = float(sys.argv[2]) if len(sys.argv) > 2 else 1.92
MODE = sys.argv[3] if len(sys.argv) > 3 else "struggle"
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
const THREE = await import('three');
const P = await import('./person.mjs');
const { DeviceVisuals, cradleBedTop } = await import('./hollow/devices.mjs');
const woman = { sex: 'f', age: 28, h: __H__, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const NAMES = ['air', 'hollow_deck', 'hdev_cradle'];
const reg = { blocks: NAMES.map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: name === 'hdev_cradle' ? 'chain' : 'cube' })) };
const H = 128, Y = 50, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
const chunks = new Map();
const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); };
const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0), getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
const x = 8, z = 8, f = 0;
chunkOf(x, z).ids[idx(x, Y + 1, z)] = 1;
const c = chunkOf(x, z), i0 = idx(x, Y, z);
c.ids[i0] = 2; c.meta[i0] = f;
c.tiles[String(i0)] = { type: 'hdev', kind: 'cradle', dev: 'h1:cradle', v: 1, f, occ: ['p1'], pw: 1, st: { on: 1, pulse: 0.55 }, cfg: {} };
const model = new P.HumanModel(woman), obj = new THREE.Group();
obj.add(model.group); obj.position.set(x + 0.5, Y - 3.6, z + 0.5);
game.scene.add(obj);
const hold = { k: 'cradle', m: '__M__', at: [x, Y, z], s: 0, f, sg: 0.8, sa: 0.3 };
const e = { id: 'p1', model, obj, last: { name: 'Mara', hold } };
game.entities.map.set('p1', e);
const D = new DeviceVisuals(game, null);
for (const ch of chunks.values()) D.onChunk(ch);
const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
cam.position.set(x + 3, Y - 3, z + 4); cam.lookAt(x, Y - 3.5, z); cam.updateMatrixWorld();
const dev = D.devAt(x, Y, z);
const v = new THREE.Vector3(), inv = new THREE.Matrix4();
const rows = [];
for (let i = 0; i < 600; i++) {
  model.update(1 / 60, { anim: 'idle', pose: 'hold', expr: ['scared', 0.3], hold }, { worldPos: obj.position, dist: 6 });
  model.holdPlace(hold, 1 / 60);
  D.update(1 / 60, cam);
  if (i > 120 && i % 10) continue;
  game.scene.updateMatrixWorld(true);
  inv.copy(dev.vis.rockIn.matrixWorld).invert();
  let minGap = 9;
  model.group.traverse((o) => {
    if (!o.isMesh || !o.visible || !o.geometry || !o.geometry.attributes.position) return;
    const pos = o.geometry.attributes.position;
    for (let k = 0; k < pos.count; k++) {
      v.fromBufferAttribute(pos, k).applyMatrix4(o.matrixWorld).applyMatrix4(inv);
      if (v.x < -1.22 || v.x > 0.42 || v.z < -0.88 || v.z > 0.38) continue;
      const gap = v.y - cradleBedTop(v.x, v.z) - (dev.vis.pad ? dev.vis.pad.position.y : 0);
      if (gap < minGap) minGap = gap;
    }
  });
  const ht = model.holdTurn || {};
  rows.push([i, +(minGap * 1000).toFixed(1), +(ht.rz || 0).toFixed(3), +(ht.rx || 0).toFixed(3), +dev.vis.rock.rotation.z.toFixed(3), +dev.vis.rock.rotation.x.toFixed(3)]);
}
console.log(JSON.stringify(rows));
"""
tmp = tempfile.mkdtemp(prefix="wp18r_ct_")
try:
    TP.copy_modules(tmp)
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    open(os.path.join(tmp, "run.mjs"), "w").write(JS.replace("__H__", str(H_)).replace("__M__", MODE).replace("import('three')", "import('file://%s')" % TP.THREE))
    pr = subprocess.run([shutil.which("node"), os.path.join(tmp, "run.mjs")], capture_output=True, text=True, cwd=tmp, timeout=600)
    try:
        rows = json.loads(pr.stdout.strip().splitlines()[-1])
        print("frame gapMm her.rz her.rx rock.rz rock.rx")
        for r in rows: print(r)
    except Exception:
        print(pr.stdout[-2000:], pr.stderr[-3000:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

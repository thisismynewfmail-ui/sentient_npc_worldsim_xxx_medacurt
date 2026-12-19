"""P7: the Hush Cradle's bed against real women (person.js HumanModel posed by poses.js, holdPlace as entities.js does):
the smallest gap between her body's vertices and the bed's top (devices.js cradleBedTop) in the cradle's own frame, and
the bed's vertices inside her limbs - 1.50 to 1.92 m, modes drift, doze, struggle, wake. Also the canopy's lowest
point over her highest. usage: python3 -B p7_cradle_real.py <worktree>"""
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
const THREE = await import('three');
const P = await import('./person.mjs');
const { DeviceVisuals, cradleBedTop } = await import('./hollow/devices.mjs');
const out = [];
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' },
  face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const NAMES = ['air', 'hollow_deck', 'hdev_cradle'];
const reg = { blocks: NAMES.map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: name === 'hdev_cradle' ? 'chain' : 'cube' })) };
const H = 128, Y = 50, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
for (const h of [1.5, 1.67, 1.92]) for (const mode of ["drift", "struggle"]) for (const f of [0]) {
  const chunks = new Map();
  const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz),
    get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0),
    getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
  const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null },
    player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const x = 8, z = 8;
  chunkOf(x, z).ids[idx(x, Y + 1, z)] = 1;
  const c = chunkOf(x, z), i0 = idx(x, Y, z);
  c.ids[i0] = 2; c.meta[i0] = f;
  c.tiles[String(i0)] = { type: 'hdev', kind: 'cradle', dev: 'h1:cradle', v: 1, f, occ: ['p1'], pw: 1, st: { on: 1, pulse: 0.55 }, cfg: {} };
  const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const model = new P.HumanModel(Object.assign({}, woman, { h })), obj = new THREE.Group();
  obj.add(model.group); obj.position.set(x + 0.5, Y - 3.6, z + 0.5); obj.rotation.y = Math.atan2(-DIRS[f][0], -DIRS[f][1]);
  game.scene.add(obj);
  const hold = { k: 'cradle', m: mode, at: [x, Y, z], s: 0, f, sg: mode === 'struggle' ? 0.8 : 0.2, sa: 0.3 };
  const e = { id: 'p1', model, obj, last: { name: 'Mara', hold } };
  game.entities.map.set('p1', e);
  const D = new DeviceVisuals(game, null);
  for (const ch of chunks.values()) D.onChunk(ch);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(x + 3, Y - 3, z + 4); cam.lookAt(x, Y - 3.5, z); cam.updateMatrixWorld();
  const dev = D.devAt(x, Y, z);
  const v = new THREE.Vector3(), inv = new THREE.Matrix4();
  let minGap = 9, minAt = null, belowCount = 0, highest = -9, nVerts = 0, hiName = '', thruMemb = 0, rimNear = 9, postNear = 9, solidOver = 0;
  const CC = [-0.72, -3.34, -0.22], CR = 0.86, RIMY = CC[1] + CR * Math.cos(0.85), RIMR = CR * Math.sin(0.85);
  const posts = [[[-0.72, -2.77, 0.426], [-0.64, -3.49, 0.46]], [[-0.72, -2.77, -0.866], [-0.64, -3.49, -0.96]]];
  const dseg = (p, a, b) => { const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]];
    const t = Math.max(0, Math.min(1, (ab[0] * ap[0] + ab[1] * ap[1] + ab[2] * ap[2]) / (ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2)));
    return Math.hypot(ap[0] - ab[0] * t, ap[1] - ab[1] * t, ap[2] - ab[2] * t); };
  for (let i = 0; i < 150; i++) {
    model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.3], hold }, { worldPos: obj.position, dist: 6 });
    model.holdPlace(hold, 1 / 30);
    D.update(1 / 30, cam);
    if (i < 60 || i % 6) continue;
    game.scene.updateMatrixWorld(true);
    inv.copy(dev.vis.rockIn.matrixWorld).invert();
    model.group.traverse((o) => {
      if (!o.isMesh || !o.visible || !o.geometry || !o.geometry.attributes.position) return;
      const pos = o.geometry.attributes.position;
      for (let k = 0; k < pos.count; k++) {
        v.fromBufferAttribute(pos, k).applyMatrix4(o.matrixWorld).applyMatrix4(inv);
        nVerts++;
        if (v.x < -1.22 || v.x > 0.42 || v.z < -0.88 || v.z > 0.38) continue;
        const gap = v.y - cradleBedTop(v.x, v.z);
        if (gap < minGap) { minGap = gap; minAt = [+v.x.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]; }
        if (gap < 0) belowCount++;
        if (v.x < -0.4 && v.y > highest) { highest = v.y; hiName = (o.name || o.geometry.type) + '/' + (o.parent && o.parent.name); }
        const dc = Math.hypot(v.x - CC[0], v.y - CC[1], v.z - CC[2]);
        if (v.x <= CC[0] && v.y > RIMY && dc > CR) thruMemb++;
        if (v.x <= CC[0] + 0.03) { const dr = Math.hypot(Math.hypot(v.x - CC[0], v.z - CC[2]) - RIMR, v.y - RIMY); rimNear = Math.min(rimNear, dr); }
        postNear = Math.min(postNear, dseg([v.x, v.y, v.z], posts[0][0], posts[0][1]), dseg([v.x, v.y, v.z], posts[1][0], posts[1][1]));
      }
    });
  }
  out.push({ hiName, thruMemb, rimNearM: +rimNear.toFixed(3), postNearM: +postNear.toFixed(3), rimY: +RIMY.toFixed(3), h, mode, f, minGapMm: +(minGap * 1000).toFixed(1), minAt, vertsBelowBed: belowCount, highestUnderCanopy: +highest.toFixed(3), errs: [...D._errs.keys()].slice(0, 3) });
  D.dispose();
}
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="wp18v_p7_")
try:
    TP.copy_modules(tmp)
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    open(os.path.join(tmp, "run.mjs"), "w").write(JS.replace("import('three')", "import('file://%s')" % TP.THREE))
    node = shutil.which("node") or "/opt/node22/bin/node"
    pr = subprocess.run([node, os.path.join(tmp, "run.mjs")], capture_output=True, text=True, cwd=tmp, timeout=1200)
    try:
        rows = json.loads(pr.stdout.strip().splitlines()[-1])
        for r in rows: print(r)
        print("WORST gap mm", min(r["minGapMm"] for r in rows), "max verts below", max(r["vertsBelowBed"] for r in rows), "highest under canopy", max(r["highestUnderCanopy"] for r in rows))
    except Exception:
        print(pr.stdout[-3000:], pr.stderr[-3000:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

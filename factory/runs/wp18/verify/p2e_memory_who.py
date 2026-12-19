"""P2b: the Memory Loom's halo against a real woman (person.js HumanModel posed by poses.js, as test_hollow_people.py's
device part does) - put in after the loom was built (the usual case in play) and settled - for 1.50-1.92 m.
usage: python3 -B p2b_halo_real.py <worktree>"""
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
const { DeviceVisuals } = await import('./hollow/devices.mjs');
const out = [];
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' },
  face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const NAMES = ['air', 'hollow_deck', 'hdev_memory'];
const reg = { blocks: NAMES.map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: name === 'hdev_memory' ? 'chair' : 'carpet' })) };
const H = 128, Y = 40, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
for (const h of [1.8, 1.85, 1.92]) for (const mode of ['relive']) {
  const chunks = new Map();
  const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz),
    get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0),
    getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
  const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null },
    player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const x = 8, z = 8, f = 2;
  for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) chunkOf(x + dx, z + dz).ids[idx(x + dx, Y - 1, z + dz)] = 1;
  const c = chunkOf(x, z), i0 = idx(x, Y, z);
  c.ids[i0] = 2; c.meta[i0] = f;
  c.tiles[String(i0)] = { type: 'hdev', kind: 'memory', dev: 'h1:memory', v: 1, f, occ: [null], pw: 1, st: { on: 1 }, cfg: {} };
  const D = new DeviceVisuals(game, null);
  for (const ch of chunks.values()) D.onChunk(ch);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(x + 3, Y + 2, z + 4); cam.lookAt(x, Y + 1, z); cam.updateMatrixWorld();
  const people = [];
  const step = (n, each) => { for (let i = 0; i < n; i++) { for (const e of people) e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 }); D.update(1 / 30, cam); game.scene.updateMatrixWorld(true); if (each) each(i); } };
  step(60);                                                    // (the loom built and running, nobody in it: the halo at rest)
  const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const model = new P.HumanModel(Object.assign({}, woman, { h })), obj = new THREE.Group();
  obj.add(model.group); obj.position.set(x + 0.5, Y + 0.5, z + 0.5); obj.rotation.y = Math.atan2(-DIRS[f][0], -DIRS[f][1]);
  game.scene.add(obj);
  const e = { id: 'p1', model, obj, last: { name: 'Mara', hold: { k: 'memory', m: mode, at: [x, Y, z], s: 0, f, sg: 0.3, sa: 0.2 } } };
  game.entities.map.set('p1', e); people.push(e);
  const dev = D.devAt(x, Y, z); dev.occ = ['p1'];
  const hv = new THREE.Vector3();
  const inHead = () => {
    const vis = dev.vis, hj = e.model.j.head; let n = 0, deep = -9; globalThis.__who = globalThis.__who || {};
    const solids = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'resin'].map((k) => D.S.m[k]));
    const Mx = new THREE.Matrix4(), I = new THREE.Matrix4();
    for (const root of [vis.grp, vis.att]) root.traverse((o) => {
      if (!o.isMesh || !o.visible || !solids.has(o.material)) return;
      let par = o, vis2 = true; while (par) { if (!par.visible) { vis2 = false; break; } par = par.parent; }
      if (!vis2) return;
      const pos = o.geometry.attributes.position, cnt = o.isInstancedMesh ? o.count : 1;
      for (let q = 0; q < cnt; q++) {
        if (o.isInstancedMesh) { o.getMatrixAt(q, I); Mx.multiplyMatrices(o.matrixWorld, I); } else Mx.copy(o.matrixWorld);
        for (let k = 0; k < pos.count; k++) { hv.fromBufferAttribute(pos, k).applyMatrix4(Mx); hj.worldToLocal(hv);
          const d = Math.min(4 - Math.abs(hv.x), hv.y, 8 - hv.y, 4 - Math.abs(hv.z)); if (d > 0) { n++; const key = (o.isInstancedMesh ? 'inst ' : '') + (o.parent && o.parent.name) + '/' + (o.material === D.S.m.bone ? 'bone' : o.material === D.S.m.chitin ? 'chitin' : 'other') + (o === vis.halo ? ' HALO' : '') + ' at ' + hv.x.toFixed(1) + ',' + hv.y.toFixed(1) + ',' + hv.z.toFixed(1); globalThis.__who[key.split(' at ')[0]] = key; } deep = Math.max(deep, d); }
      }
    });
    return [n, deep];
  };
  let clip = 0, clip06 = 0, worst = -9, last = -1;
  step(45, (i) => { const [n, d] = inHead(); if (n) { clip++; last = i; } if (d > 0.6) clip06++; worst = Math.max(worst, d); });
  let sClip = 0, sWorst = -9;
  step(60, () => { const [n, d] = inHead(); if (n) sClip++; sWorst = Math.max(sWorst, d); });
  out.push({ who: Object.values(globalThis.__who || {}).slice(0, 8), h, mode, enteringFramesInside: clip, enteringFramesDeeper06: clip06, enteringWorstPx: +worst.toFixed(2), lastClipFrame: last, settledFramesInside: sClip, settledWorstPx: +sWorst.toFixed(2), errs: [...D._errs.keys()].slice(0, 3) });
  globalThis.__who = {};
  D.dispose();
}
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="wp18v_p2b_")
try:
    TP.copy_modules(tmp)
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    open(os.path.join(tmp, "run.mjs"), "w").write(JS.replace("from 'three'", "from 'file://%s'" % TP.THREE).replace("import('three')", "import('file://%s')" % TP.THREE))
    node = shutil.which("node") or "/opt/node22/bin/node"
    pr = subprocess.run([node, os.path.join(tmp, "run.mjs")], capture_output=True, text=True, cwd=tmp, timeout=900)
    try:
        for r in json.loads(pr.stdout.strip().splitlines()[-1]): print(r)
    except Exception:
        print(pr.stdout[-3000:], pr.stderr[-3000:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

"""WP-18 repair probe: the Memory Loom against person.js's HumanModel posed by poses.js (as test_hollow_people does), for
women of 1.50-1.92 m in many modes: (a) where her head is in the device's frame (the head box's top corners, the hair
cap's), (b) every solid part of the loom (halo included) against her head box (the people test's criterion: deeper than
0.6 px is 'inside') while she is put into a loom already built (entering, 45 frames), settled (60 frames), and released
(she is taken out: the halo going back to rest, 45 frames, her figure left standing where she sat).
usage: python3 -B memprobe.py <worktree> [modes,comma] [heights,comma]"""
import json, os, shutil, subprocess, sys, tempfile
wt = os.path.abspath(sys.argv[1]); sys.path.insert(0, wt); sys.path.insert(0, os.path.join(wt, "tests")); os.chdir(wt)
modes = (sys.argv[2] if len(sys.argv) > 2 else "relive,engaged,despair,watch,struggle,panic,doze,limp,faint,calm,break,terror").split(",")
heights = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1.5,1.6,1.67,1.72,1.8,1.85,1.92").split(",")]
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
const MODES = __MODES__, HEIGHTS = __HEIGHTS__;
const out = [];
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' },
  face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const NAMES = ['air', 'hollow_deck', 'hdev_memory'];
const reg = { blocks: NAMES.map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: name === 'hdev_memory' ? 'chair' : 'carpet' })) };
const H = 128, Y = 40, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
for (const h of HEIGHTS) for (const mode of MODES) for (const f of [2]) {
  const chunks = new Map();
  const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz),
    get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0),
    getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
  const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null },
    player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const x = 8, z = 8;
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
  step(60);
  const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const model = new P.HumanModel(Object.assign({}, woman, { h })), obj = new THREE.Group();
  obj.add(model.group); obj.position.set(x + 0.5, Y + 0.5, z + 0.5); obj.rotation.y = Math.atan2(-DIRS[f][0], -DIRS[f][1]);
  game.scene.add(obj);
  const e = { id: 'p1', model, obj, last: { name: 'Mara', hold: { k: 'memory', m: mode, at: [x, Y, z], s: 0, f, sg: 0.3, sa: 0.2 } } };
  game.entities.map.set('p1', e); people.push(e);
  const dev = D.devAt(x, Y, z); dev.occ = ['p1'];
  const hv = new THREE.Vector3(), lv = new THREE.Vector3();
  const solids = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'resin'].map((k) => D.S.m[k]));
  const Mx = new THREE.Matrix4(), I = new THREE.Matrix4();
  let who = {};
  const inHead = () => {
    const vis = dev.vis, hj = e.model.j.head; let n = 0, deep = -9;
    for (const root of [vis.grp, vis.att]) root.traverse((o) => {
      if (!o.isMesh || !o.visible || !solids.has(o.material)) return;
      let par = o, vis2 = true; while (par) { if (!par.visible) { vis2 = false; break; } par = par.parent; }
      if (!vis2) return;
      const pos = o.geometry.attributes.position, cnt = o.isInstancedMesh ? o.count : 1;
      for (let q = 0; q < cnt; q++) {
        if (o.isInstancedMesh) { o.getMatrixAt(q, I); Mx.multiplyMatrices(o.matrixWorld, I); } else Mx.copy(o.matrixWorld);
        for (let k = 0; k < pos.count; k++) { hv.fromBufferAttribute(pos, k).applyMatrix4(Mx); hj.worldToLocal(hv);
          const d = Math.min(4 - Math.abs(hv.x), hv.y, 8 - hv.y, 4 - Math.abs(hv.z));
          if (d > 0.6) { n++; const key = (o === vis.halo ? 'halo' : o.material === D.S.m.bone ? 'bone' : o.material === D.S.m.chitin ? 'chitin' : 'solid'); who[key] = Math.max(who[key] || 0, +d.toFixed(2)); }
          deep = Math.max(deep, d); }
      }
    });
    return [n, deep];
  };
  // her head's top in the device's frame: the box's four top corners (8 px) and the hair cap's (4.3 px half, 8.2 px up)
  let topY = -9, topZmax = -9, topZmin = 9;
  const bb = [9, -9, 9, -9, 9, -9];
  const headTop = () => {
    const hj = e.model.j.head;
    for (const [hx, hy, hz] of [[-4.3, 8.2, -4.3], [4.3, 8.2, -4.3], [-4.3, 8.2, 4.3], [4.3, 8.2, 4.3], [-4, 8, -4], [4, 8, -4], [-4, 8, 4], [4, 8, 4]]) {
      hj.localToWorld(lv.set(hx, hy, hz)); D._toLocal(dev, lv, lv);
      if (lv.y > topY) topY = lv.y; topZmax = Math.max(topZmax, lv.z); topZmin = Math.min(topZmin, lv.z);
    }
    for (const hx of [-4.3, 4.3]) for (const hy of [0, 8.2]) for (const hz of [-4.3, 4.3]) {
      hj.localToWorld(lv.set(hx, hy, hz)); D._toLocal(dev, lv, lv);
      bb[0] = Math.min(bb[0], lv.x); bb[1] = Math.max(bb[1], lv.x); bb[2] = Math.min(bb[2], lv.y); bb[3] = Math.max(bb[3], lv.y); bb[4] = Math.min(bb[4], lv.z); bb[5] = Math.max(bb[5], lv.z);
    }
  };
  let eIn = 0, eDeep = -9;
  step(45, () => { const [n, d] = inHead(); if (n) eIn++; eDeep = Math.max(eDeep, d); headTop(); });
  const whoE = who; who = {};
  let sIn = 0, sDeep = -9;
  step(60, () => { const [n, d] = inHead(); if (n) sIn++; sDeep = Math.max(sDeep, d); headTop(); });
  const whoS = who; who = {};
  const hw = D.haloOf([x, Y, z]), halo = hw ? { cy: +(hw.c.y - Y).toFixed(3), cz: +(D._toLocal(dev, hw.c, new THREE.Vector3()).z).toFixed(3), r: +hw.r.toFixed(3) } : null;
  // released: she is out of the device (no hold), standing where she sat - the halo going back to rest
  e.last.hold = null; game.entities.map.delete('p1'); dev.occ = [null];
  let rIn = 0, rDeep = -9;
  step(45, () => { const [n, d] = inHead(); if (n) rIn++; rDeep = Math.max(rDeep, d); });
  out.push({ h, mode, f, entering: [eIn, +eDeep.toFixed(2)], settled: [sIn, +sDeep.toFixed(2)], released: [rIn, +rDeep.toFixed(2)], who: { e: whoE, s: whoS },
    headTopY: +topY.toFixed(3), headZ: [+topZmin.toFixed(2), +topZmax.toFixed(2)], bb: bb.map((v) => +v.toFixed(2)), halo, errs: [...D._errs.keys()].slice(0, 3) });
  D.dispose();
}
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="wp18r_mem_")
try:
    TP.copy_modules(tmp)
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    js = JS.replace("__MODES__", json.dumps(modes)).replace("__HEIGHTS__", json.dumps(heights))
    open(os.path.join(tmp, "run.mjs"), "w").write(js.replace("from 'three'", "from 'file://%s'" % TP.THREE).replace("import('three')", "import('file://%s')" % TP.THREE))
    node = shutil.which("node") or "/opt/node22/bin/node"
    pr = subprocess.run([node, os.path.join(tmp, "run.mjs")], capture_output=True, text=True, cwd=tmp, timeout=1800)
    try:
        rows = json.loads(pr.stdout.strip().splitlines()[-1])
        bad = 0
        for r in rows:
            flag = "" if r["entering"][0] == 0 and r["settled"][0] == 0 else "  <-- INSIDE"
            bad += 1 if flag else 0
            print("%.2f %-8s enter %-12s settled %-12s top %.3f bb %s halo %s who %s %s%s" % (r["h"], r["mode"], r["entering"], r["settled"],
                  r["headTopY"], r["bb"], r["halo"], r["who"], r["errs"], flag))
        print("CASES %d, INSIDE (entering or settled, > 0.6 px) %d; worst head top %.3f" % (len(rows), bad, max(r["headTopY"] for r in rows)))
    except Exception:
        print(pr.stdout[-3000:], pr.stderr[-3000:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

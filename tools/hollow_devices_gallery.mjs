// Pictures of every Hollow device (web/js/hollow/devices.js), a belt line with its gullet, and the device panel
// (devpanel.js), without a running world: the real modules in headless Chromium with a stand-in game.
//
//   node tools/hollow_devices_gallery.mjs [--out <dir>] [--kinds frame,berth,...] [--port 8831]
//
// A tiny world holds each device's anchor block and tile (stand-in meshes for the blocks themselves: the chunk mesher is
// not run), people from person.js stand, sit, kneel or lie at the occupant spots in the stock poses (the device poses are
// poses.js's, not used here), and each device is drawn occupied and empty, in daylight and in a dark hive lit by its lumen
// nodes, close up and from 30 m: one sheet per kind (<kind>.png), belts.png, panel_full.png and panel_empty.png. The
// registry and the people come from the server's own code (Python); browser errors are printed at the end.
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const TOOL = 'hollow_devices_gallery';
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return a;
}, []));
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything this tool writes goes outside the repository: its out dir, resolved against the working directory and through
// any symlink, may not be the repository's root or under it - this checkout's, and for a worktree its main checkout's too
// (every folder above holding a .git). One inside: exit 2 with a one-line reason, before anything is written. With no
// --out it writes to os.tmpdir()/hollow_devices_gallery and says so; --dry-run prints the paths and stops.
function realOf(p) {
  let cur = path.resolve(p);
  const rest = [];
  for (;;) {
    try { return path.join(fs.realpathSync(cur), ...rest); } catch (e) { /* not there yet: its nearest existing folder */ }
    const up = path.dirname(cur);
    if (up === cur) return path.resolve(p);
    rest.unshift(path.basename(cur));
    cur = up;
  }
}
function repoRoots() {
  const out = [realOf(ROOT)];
  for (let d = path.dirname(out[0]); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) out.push(d);
  return out;
}
function insideRepo(p) {
  const r = realOf(p);
  return repoRoots().find((R) => { const rel = path.relative(R, r); return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel)); }) || null;
}
function guardPaths(named) {
  for (const [what, p] of named) {
    const R = insideRepo(p);
    if (R) { process.stderr.write(`${TOOL}: refused: the ${what} ${p} lies inside the repository (${R}); give a path outside it\n`); process.exit(2); }
  }
}
const out = path.resolve(typeof args.out === 'string' ? args.out : path.join(os.tmpdir(), TOOL));
guardPaths([['out dir', out]]);
console.log('out: ' + out);
if (args['dry-run']) process.exit(0);
fs.mkdirSync(out, { recursive: true });
const port = +(args.port || 8831);

// the block registry and a few women's looks, from the server's code
const PY = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.world import blocks as B
apps = []
try:
    from sentient.life.npc import make_npc, NPC
    rng = random.Random(7)
    for i, cult in enumerate(["neo", "elder", "neo", "neo"]):
        d = make_npc(rng, "g%d" % i, None, None, culture=cult, sex="f", age=24 + i * 6, wealth_tier=2)
        apps.append(NPC(d).appearance())
except Exception as e:
    sys.stderr.write("no people: %r\\n" % e)
print(json.dumps({"blocks": B.client_registry(), "apps": apps}))
`;
function serverData() {
  const r = spawnSync('python3', ['-B', '-c', PY], { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 << 20, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  if (r.status !== 0) throw new Error('python failed:\n' + r.stderr);
  if (r.stderr) process.stderr.write(r.stderr);
  return JSON.parse(r.stdout);
}

const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>hollow devices</title>
<link rel="stylesheet" href="/css/style.css">
<script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script>
<style>html, body { overflow: hidden; background: #000; } canvas#g { position: fixed; inset: 0; }</style>
</head><body><canvas id="g"></canvas><div id="ui"></div></body></html>`;
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.html': 'text/html', '.json': 'application/json', '.svg': 'image/svg+xml' };
function serve() {
  const web = path.join(ROOT, 'web');
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (u === '/' || u === '/__hdev.html') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
    const f = path.normalize(path.join(web, u));
    if (!f.startsWith(web) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => srv.listen(port, '127.0.0.1', () => ok(srv)));
}

// ------------------------------------------------------------------------------------------------- in the page
async function inPage({ data, only }) {
  const THREE = await import('three');
  const { DeviceVisuals, DEVICE_KINDS } = await import('/js/hollow/devices.js');
  const { devicePanel } = await import('/js/hollow/devpanel.js');
  const { HumanModel } = await import('/js/person.js');
  const icons = await import('/js/icons.js');
  icons.installIcons();
  const reg = { blocks: data.blocks };
  const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
  const H = 128, DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  // ---- a tiny world: chunks made as needed
  const chunks = new Map();
  const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const chunkAt = (x, z) => {
    const k = (x >> 4) + ',' + (z >> 4);
    let c = chunks.get(k);
    if (!c) { c = { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }; chunks.set(k, c); }
    return c;
  };
  const light = { now: [15, 6] };
  const shared = { uDaylight: { value: 1 }, uMinLight: { value: 0.035 }, uFogNear: { value: 60 }, uFogFar: { value: 110 }, uHaze: { value: 0.0016 }, uCut: { value: 9999 },
    uAmbColor: { value: new THREE.Color() }, uSunColor: { value: new THREE.Color() }, uSunDir: { value: new THREE.Vector3(0.4, 0.8, 0.3).normalize() }, uFogColor: { value: new THREE.Color() } };
  const world = {
    chunks, listeners: [], materials: { shared },
    chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
    get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt() { return light.now; },
  };
  const put = (x, y, z, name, meta = 0, tile = null) => { const c = chunkAt(x, z), i = idx(x, y, z); c.ids[i] = idOf(name); c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; };
  // ---- the page: a renderer, a scene with stand-ins for the blocks
  const canvas = document.getElementById('g');
  const W = 512, Hh = 384;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setPixelRatio(1);
  renderer.setSize(W, Hh, false);
  const scene = new THREE.Scene();
  const amb = new THREE.AmbientLight(0xffffff, 0.6), sun = new THREE.DirectionalLight(0xffffff, 0.9);
  sun.position.set(4, 8, 3);
  scene.add(amb, sun);
  const handlers = {};
  const sent = [];
  const game = { scene, camera: null, renderer, world, reg, entities: { map: new Map(), rt: 0 }, admin: { cutAt: () => Infinity, camOn: false },
    ui: { find: () => null, close() {} }, player: { pos: [0, 40, 0], dead: false }, link: { send: (m) => sent.push(m) }, audio: null,
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; } };
  const blockMats = new Map();
  const blockMat = (name) => {
    if (!blockMats.has(name)) { const b = reg.blocks[idOf(name)]; const c = b && b.color ? b.color : [60, 60, 60]; blockMats.set(name, new THREE.MeshLambertMaterial({ color: new THREE.Color(c[0] / 255, c[1] / 255, c[2] / 255) })); }
    return blockMats.get(name);
  };
  const floorMat = new THREE.MeshLambertMaterial({ color: 0x1d2420 });
  const wallMat = new THREE.MeshLambertMaterial({ color: 0x2a1418 });
  const boxAt = (x, y, z, w, h, d, mat) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); scene.add(m); return m; };
  // the anchor blocks' shapes, roughly (the real ones are the chunk mesher's)
  const anchorMesh = (kind, x, y, z) => {
    const name = 'hdev_' + kind, b = reg.blocks[idOf(name)], mat = blockMat(name), cx = x + 0.5, cz = z + 0.5;
    const shape = b ? b.shape : 'carpet';
    if (shape === 'carpet') boxAt(cx, y + 0.031, cz, 1, 0.0625, 1, mat);
    else if (shape === 'stool') { boxAt(cx, y + 0.56, cz, 0.62, 0.1, 0.62, mat); boxAt(cx, y + 0.26, cz, 0.12, 0.52, 0.12, mat); }
    else if (shape === 'chair') { boxAt(cx, y + 0.45, cz, 0.8, 0.1, 0.8, mat); boxAt(cx, y + 0.22, cz, 0.14, 0.44, 0.14, mat); }
    else if (shape === 'chain') boxAt(cx, y + 0.5, cz, 0.08, 1, 0.08, mat);
    else boxAt(cx, y + 0.5, cz, 1, 1, 1, mat);
  };
  const people = [];
  const addPerson = (app, id, at, slot, kind, pos, yaw, s) => {
    const model = new HumanModel(app);
    const obj = new THREE.Group();
    obj.add(model.group);
    obj.position.set(pos[0], pos[1], pos[2]);
    obj.rotation.y = yaw;
    scene.add(obj);
    const e = { id, model, obj, pos, last: { name: app.first || 'Mara', hold: { k: kind, m: 'endure', at, s: slot, sg: 0, sa: 0.2, ey: 1 } }, snap: s };
    game.entities.map.set(id, e);
    people.push(e);
    return e;
  };
  const yawOf = (dx, dz) => Math.atan2(-dx, -dz);
  // ---- the devices: each kind occupied (z = 0) and empty (z = 70), 150 m apart, on a deck floor
  const KINDS = only && only.length ? DEVICE_KINDS.filter((k) => only.includes(k)) : DEVICE_KINDS;
  const ST = { berth: { fog: 0.7, on: 1 }, frame: { gem: 0.6, gk: 'gem_ruby', flow: 0.8, on: 1 }, cocoon: { grow: 0.7, cr: 7 }, cradle: { on: 1 },
    organ: { hum: 0.75, n: 3, brk: 0.25 }, dynamo: { spin: 0.45, n: 3 }, maw: { busy: 1 }, echo: { on: 1 }, memory: { on: 1, img: ['town', 'face', 'road', 'map', 'home'] },
    vine: { pods: 0.8 }, skinvat: { grow: 0.65 }, rest: {}, nexus: {}, loom: { on: 1 } };
  const HANG = new Set(['cradle', 'vine']);
  const places = {};
  KINDS.forEach((kind, i) => {
    for (const occupied of [true, false]) {
      const f = 0;                                                  // facing north: the camera looks from the north
      const x = 8 + i * 150, z = occupied ? 8 : 78, y = HANG.has(kind) ? 45 : kind === 'dynamo' ? 44 : 40;
      const floorY = 40;
      for (let dx = -6; dx <= 6; dx++) for (let dz = -6; dz <= 6; dz++) put(x + dx, floorY - 1, z + dz, 'hollow_deck');
      const fl = new THREE.Mesh(new THREE.BoxGeometry(13, 1, 13), floorMat);
      fl.position.set(x + 0.5, floorY - 0.5, z + 0.5);
      scene.add(fl);
      if (HANG.has(kind)) { put(x, y + 1, z, 'hollow_flesh'); boxAt(x + 0.5, y + 1.5, z + 0.5, 5, 1, 5, wallMat); }
      if (kind === 'dynamo') {                                      // the pit the wheel turns in
        const pit = new THREE.Mesh(new THREE.BoxGeometry(5, 0.2, 9), floorMat);
        pit.position.set(x + 0.5, y - 3.25, z + 0.5);
        scene.add(pit);
      }
      const occ = occupied && !['vine', 'skinvat', 'rest', 'nexus'].includes(kind) ? (kind === 'dynamo' ? ['p1', 'p2', 'p3'] : ['p1']) : [null];
      const tile = { type: 'hdev', kind, dev: 'h1:' + kind + ':' + i, v: 1, f, occ: occ.map((o) => (o ? kind + '_' + o : null)), pw: 0.85,
        st: occupied ? ST[kind] : (kind === 'vine' || kind === 'skinvat' || kind === 'nexus' || kind === 'rest' ? ST[kind] : {}), cfg: { glow: '#5dff8a', fog: 0.6 } };
      put(x, y, z, 'hdev_' + kind, f, tile);
      anchorMesh(kind, x, y, z);
      if (kind === 'frame') for (let k = 1; k <= 3; k++) { put(x + k - 2, floorY, z - 1, 'hollow_belt', 1); boxAt(x + k - 1.5, floorY + 0.5, z - 0.5, 1, 1, 1, blockMat('hollow_belt')); }
      if (kind === 'organ') boxAt(x + 0.5, y + 5, z + 1.6, 3, 10, 0.4, wallMat);
      places[kind + (occupied ? '' : '_empty')] = { x, y, z, f };
      if (!occupied || occ[0] === null) continue;
      const [ddx, ddz] = DIRS[f], cx = x + 0.5, cz = z + 0.5, app = (k) => data.apps[k % Math.max(1, data.apps.length)] || { sex: 'f', age: 28, h: 1.68 };
      const at = [x, y, z];
      const face = yawOf(ddx, ddz);
      const Hm = (a) => (a && a.h) || 1.68;
      if (kind === 'berth') {
        const a = app(0), hh = Hm(a);
        addPerson(a, kind + '_p1', at, 0, 'berth', [cx + ddx * (0.5 + 0.22 * hh), y + 0.12, cz + ddz * (0.5 + 0.22 * hh)], yawOf(-ddx, -ddz), { anim: 'sleep' });
      } else if (kind === 'loom') addPerson(app(1), kind + '_p1', at, 0, 'loom', [cx, y + 0.625, cz], face, { anim: 'idle', sit: true });
      else if (kind === 'memory') addPerson(app(2), kind + '_p1', at, 0, 'memory', [cx, y + 0.5, cz], face, { anim: 'idle', sit: true });
      else if (kind === 'echo') addPerson(app(3), kind + '_p1', at, 0, 'echo', [cx, y + 0.0625, cz], face, { anim: 'kneel' });
      else if (kind === 'cradle') {
        const e = addPerson(app(0), kind + '_p1', at, 0, 'cradle', [cx, y - 3.6, cz], face, { anim: 'kneel' });
        e.curl = true;                                                // (on her side: a stand-in for the fetal pose)
      } else if (kind === 'dynamo') {
        [-0.9, 0, 0.9].forEach((s, k) => addPerson(app(k), kind + '_p' + (k + 1), at, k, 'wheel', [cx + -ddz * s, y - 2.92, cz + ddx * s], face, { anim: 'walk', speed: 1.1 }));
      } else addPerson(app(kind.length), kind + '_p1', at, 0, kind, [cx, y + 0.0625, cz], face, { anim: 'idle' });
    }
  });
  // ---- a belt line: east along a row, then south, into a gullet (with an ossuary beside it)
  const BX = 8, BZ = 160, BY = 40;
  for (let dx = -8; dx <= 10; dx++) for (let dz = -6; dz <= 8; dz++) put(BX + dx, BY - 1, BZ + dz, 'hollow_deck');
  const bf = new THREE.Mesh(new THREE.BoxGeometry(19, 1, 15), floorMat); bf.position.set(BX + 1.5, BY - 0.5, BZ + 1.5); scene.add(bf);
  const belts = [];
  for (let k = -5; k < 4; k++) belts.push([BX + k, BY, BZ, 1]);
  for (let k = 0; k < 4; k++) belts.push([BX + 4, BY, BZ + k, 2]);
  for (const [x, y, z, d] of belts) { put(x, y, z, 'hollow_belt', d); boxAt(x + 0.5, y + 0.5, z + 0.5, 1, 1, 1, blockMat('hollow_belt')); }
  put(BX + 4, BY, BZ + 4, 'hollow_gullet'); boxAt(BX + 4.5, BY + 0.5, BZ + 4.5, 1, 1, 1, blockMat('hollow_gullet'));
  put(BX + 5, BY, BZ + 4, 'hollow_vault'); boxAt(BX + 5.5, BY + 0.45, BZ + 4.5, 0.9, 0.9, 0.9, blockMat('hollow_vault'));
  // item stand-ins riding the belt (entities.js draws the real ones)
  const gems = [];
  for (let k = 0; k < 4; k++) { const g = new THREE.Mesh(new THREE.OctahedronGeometry(0.09, 0), new THREE.MeshLambertMaterial({ color: [0xff3048, 0x40a0ff, 0x30e070, 0xf0f0e0][k], emissive: 0x222222 })); scene.add(g); gems.push(g); }
  // ---- the devices
  const D = new DeviceVisuals(game, null);
  for (const c of chunks.values()) D.onChunk(c);
  const cam = new THREE.PerspectiveCamera(45, W / Hh, 0.05, 600);
  game.camera = cam;
  const setLight = (night) => {
    light.now = night ? [0, 9] : [15, 7];
    shared.uDaylight.value = night ? 0.12 : 1.1;
    shared.uAmbColor.value.setRGB(...(night ? [0.06, 0.08, 0.1] : [0.52, 0.57, 0.66]), THREE.LinearSRGBColorSpace);
    shared.uSunColor.value.setRGB(...(night ? [0.02, 0.02, 0.03] : [0.62, 0.58, 0.52]), THREE.LinearSRGBColorSpace);
    shared.uFogColor.value.setRGB(...(night ? [0.015, 0.02, 0.02] : [0.62, 0.72, 0.82]), THREE.LinearSRGBColorSpace);
    scene.background = new THREE.Color(...(night ? [0.008, 0.012, 0.012] : [0.55, 0.68, 0.82]));
    amb.intensity = night ? 0.12 : 0.6; sun.intensity = night ? 0.08 : 0.9;
    floorMat.color.setHex(night ? 0x0c100e : 0x2a332e);
    for (const e of people) e.model.setLight(night ? 0.14 : 1.0);
    D._valT = 0;
  };
  let T = 0;
  const step = (n, dt = 1 / 30) => {
    for (let i = 0; i < n; i++) {
      T += dt;
      for (const e of people) {
        e.model.update(dt, Object.assign({ look: null, expr: ['neutral', 0], yaw: e.obj.rotation.y, speed: 0, pose: 'hold' }, e.snap), { worldPos: e.obj.position });
        if (e.curl) { e.model.group.rotation.z = Math.PI / 2 * 0.92; e.model.group.position.set(0.48, 0.3, 0.05); }
      }
      gems.forEach((g, k) => { const u = (T * 1.5 + k * 2.2) % 13; const p = u < 9 ? [BX - 5 + u, BZ + 0.5] : [BX + 4.5, BZ + (u - 9)]; g.position.set(p[0] + (u < 9 ? 0 : 0), BY + 1.18, p[1]); g.rotation.y = T * 1.5; });
      D.update(dt, cam);
    }
  };
  const shot = (target, dist, az, el, n = 6) => {
    cam.position.set(target[0] + Math.sin(az) * Math.cos(el) * dist, target[1] + Math.sin(el) * dist, target[2] - Math.cos(az) * Math.cos(el) * dist);
    cam.lookAt(target[0], target[1], target[2]);
    cam.updateMatrixWorld();
    step(n);
    renderer.render(scene, cam);
    const c = document.createElement('canvas'); c.width = W; c.height = Hh;
    c.getContext('2d').drawImage(canvas, 0, 0);
    return c;
  };
  // where to look from, per kind: [middle (local up), close distance, elevation, bearing, second bearing] and a close look at
  // what follows her joints: [local x, y, z, distance, bearing, elevation]
  const VIEW = { berth: [0.35, 3.0, 0.45, 0.55, 2.4], frame: [1.55, 4.3, 0.12, 0.55, 2.4], cocoon: [1.1, 3.6, 0.1, 0.55, 2.4], loom: [1.0, 3.3, 0.3, 1.25, 2.3],
    memory: [1.55, 3.6, 0.15, 0.55, 2.4], cradle: [-2.4, 5.8, 0.02, 0.55, 2.4], organ: [3.8, 9.5, 0.1, 0.55, 1.4], dynamo: [-0.8, 11.5, 0.08, 0.55, 2.2],
    maw: [2.0, 7.0, 0.08, 0.55, 2.4], echo: [1.1, 4.0, 0.12, 0.55, 2.4], vine: [-2.2, 5.0, 0.05, 0.55, 2.4], skinvat: [2.0, 4.0, 0.1, 0.55, 2.4],
    rest: [1.2, 3.8, 0.12, 0.55, 2.4], nexus: [0.9, 5.2, 0.35, 0.55, 2.4] };
  const DETAIL = { berth: [0, 0.45, 0.2, 0.75, 1.0, 1.15], frame: [0, 1.0, 0, 1.9, 0.5, 0.15], cocoon: [0, 1.55, 0, 1.6, 0.25, 0.05], loom: [0, 1.0, -0.4, 1.7, 1.1, 0.45],
    memory: [0, 1.45, 0, 1.4, 0.45, 0.1], cradle: [0, -3.2, 0, 2.6, 0.4, 0.05], organ: [0, 1.55, 0, 1.3, 0.45, 0.05], dynamo: [0, 0.2, 0, 3.4, 0.85, 0.12],
    maw: [0, 2.6, 0, 3.0, 0.4, -0.25], echo: [0, 1.0, 0, 1.6, 0.6, 0.15], vine: [0, -2.5, 0, 1.6, 0.5, 0.05], skinvat: [0, 2.0, 0, 2.0, 0.4, 0.05],
    rest: [0, 1.3, 0.3, 2.4, 0.4, 0.1], nexus: [0, 1.5, 0, 3.0, 0.4, 0.3] };
  const sheet = (cells, cols, labels) => {
    const rows = Math.ceil(cells.length / cols), c = document.createElement('canvas');
    c.width = W * cols; c.height = Hh * rows;
    const g = c.getContext('2d');
    g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
    cells.forEach((cc, i) => {
      const x = (i % cols) * W, y = Math.floor(i / cols) * Hh;
      g.drawImage(cc, x, y);
      g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(x, y, W, 18);
      g.fillStyle = '#e8f0e8'; g.font = '12px monospace'; g.fillText(labels[i], x + 5, y + 13);
    });
    return c.toDataURL('image/png');
  };
  setLight(false);
  step(90);
  const result = {};
  for (const kind of KINDS) {
    const p = places[kind], pe = places[kind + '_empty'], [up, dist, el, az, az2] = VIEW[kind], dt = DETAIL[kind];
    const mid = (q) => [q.x + 0.5, q.y + up, q.z + 0.5];
    const det = [p.x + 0.5 + dt[0], p.y + dt[1], p.z + 0.5 + dt[2]];   // (the devices face north: local = world here)
    const cells = [], labels = [];
    setLight(false); step(20);
    cells.push(shot(mid(p), dist, az, el)); labels.push(kind + ' occupied - day');
    setLight(true); step(20);
    cells.push(shot(mid(p), dist, az, el)); labels.push(kind + ' occupied - hive at night');
    cells.push(shot(mid(p), dist * 0.85, az2, el + 0.1)); labels.push(kind + ' occupied - night, another side');
    setLight(false); step(20);
    cells.push(shot(mid(pe), dist, az, el)); labels.push(kind + ' empty - day');
    setLight(true); step(20);
    cells.push(shot(mid(pe), dist, az, el)); labels.push(kind + ' empty - night');
    cells.push(shot(mid(p), 30, az - 0.3, 0.18)); labels.push(kind + ' occupied - night, 30 m');
    const dev = D.devAt(p.x, p.y, p.z);
    const keep = dev && dev.st;
    if (dev && kind === 'berth') { dev.st = Object.assign({}, keep, { on: 0 }); step(90); }   // (the lid open: the mask in view)
    setLight(false); step(10);
    cells.push(shot(det, dt[3], dt[4], dt[5])); labels.push(kind + ' close look - day' + (kind === 'berth' ? ' (lid open)' : ''));
    setLight(true); step(10);
    cells.push(shot(det, dt[3], dt[4], dt[5])); labels.push(kind + ' close look - night' + (kind === 'berth' ? ' (lid open)' : ''));
    if (dev) { dev.st = keep; step(60); }
    if (dev) dev.pw = 0.1;                                           // a failing hive: dim, faltering
    step(40);
    cells.push(shot(mid(p), dist, az, el)); labels.push(kind + ' occupied - night, hive power failing');
    if (dev) dev.pw = 0.85;
    result[kind] = sheet(cells, 3, labels);
  }
  // the belt line and gullet, day and night
  if (!only || !only.length || only.includes('belts')) {
    const cells = [], labels = [];
    setLight(false); step(20);
    cells.push(shot([BX + 1, BY + 1, BZ + 1.5], 7, 0.5, 0.55)); labels.push('belts and gullet - day');
    setLight(true); step(20);
    cells.push(shot([BX + 1, BY + 1, BZ + 1.5], 7, 0.5, 0.55)); labels.push('belts and gullet - night');
    cells.push(shot([BX + 4.5, BY + 1, BZ + 4.5], 2.2, 2.6, 0.75)); labels.push('the gullet - night, close');
    cells.push(shot([BX + 2, BY + 1, BZ + 0.5], 30, 0.9, 0.35)); labels.push('belts - night, 30 m');
    result.belts = sheet(cells, 2, labels);
  }
  // ---- the panel, docked over the world: a full spec (a frame, her condition, actions, settings) and an empty one
  const showPanel = async (m, ui) => {
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    cam.aspect = window.innerWidth / window.innerHeight; cam.updateProjectionMatrix();
    setLight(true);
    const p = places[m.place || m.kind] || places.frame;
    if (p) { const [up, dist, el] = VIEW[m.kind] || VIEW.frame; shot([p.x + 0.5, p.y + up, p.z + 0.5], dist, 0.55, el, 10); }
    const P = devicePanel(game, m);
    P.el.classList.add('win');
    document.getElementById('ui').appendChild(P.el);
    game.ui.find = (k) => (k === 'hdev' ? { obj: P } : null);
    if (ui) await ui(P);
    return P;
  };
  window.__showPanel = async (which) => {
    document.getElementById('ui').innerHTML = '';
    sent.length = 0;
    if (which === 'full') {
      const pf = places.frame || { x: 0, y: 40, z: 0 };
      await showPanel({ t: 'hdev_open', pos: [pf.x, pf.y, pf.z], kind: 'frame', label: 'Harvest Frame', dev: 'h1:frame:3', v: 4,
        occ: [{ slot: 0, id: 'frame_p1', name: 'Mara Velden', mode: 'endure', words: 'Enduring it, jaw set, watching her blood climb',
          vit: { hp: 0.82, blood: 0.74, fear: 0.62, conscious: 0.8, plasma: 0.45 } }],
        st: ST.frame, cfg: { glow: '#5dff8a', pulse: 0.5, veins: true }, pw: 0.85,
        actions: [{ a: 'free', label: 'Unclamp her', slot: 0, enabled: true }, { a: 'halt', label: 'Halt the draw', enabled: true },
          { a: 'jam', label: 'Jam the gland', enabled: false, why: 'Only the dynamo can be jammed' }],
        fields: [{ k: 'glow', type: 'color', label: 'Glow', value: '#5dff8a' }, { k: 'pulse', type: 'range', label: 'Pulse', value: 0.5, min: 0, max: 1, step: 0.05 },
          { k: 'veins', type: 'check', label: 'Glowing veins', value: true }] });
    } else if (which === 'armed') {
      const po = places.organ || places.frame || { x: 0, y: 40, z: 0 };
      await showPanel({ t: 'hdev_open', pos: [po.x, po.y, po.z], kind: 'organ', label: 'Choir Organ Alcove', v: 2,
        occ: [{ slot: 0, id: 'organ_p1', name: 'Ilsa Marrow', mode: 'hum', vit: { blood: 0.95, fear: 0.4, conscious: 0.9 } }], st: ST.organ, cfg: {}, pw: 0.22,
        actions: [{ a: 'free', label: 'Unfasten her', slot: 0, enabled: true }], fields: [] }, async (P) => {
        P.el.querySelector('button[data-a="free"]').click();
      });
    } else {
      const pc = places.cocoon_empty || places.frame || { x: 0, y: 40, z: 0 };
      await showPanel({ t: 'hdev_open', pos: [pc.x, pc.y, pc.z], kind: 'cocoon', place: 'cocoon_empty', label: 'Lithic Cocoon', v: 1,
        occ: [null], st: {}, cfg: { glow: '#5dff8a' }, pw: 1, actions: [{ a: 'free', label: 'Cut her out', slot: 0, enabled: false, why: 'Nobody is inside' }],
        fields: [{ k: 'glow', type: 'color', label: 'Glow', value: '#5dff8a' }] });
    }
    return sent.slice();
  };
  return result;
}

async function main() {
  const { chromium } = createRequire(import.meta.url)('playwright');   // the preinstalled Playwright (found via NODE_PATH)
  const data = serverData();
  const srv = await serve();
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 860 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(`http://127.0.0.1:${port}/__hdev.html`);
  const only = args.kinds ? String(args.kinds).split(',') : null;
  const res = await page.evaluate(inPage, { data, only });
  for (const [name, url] of Object.entries(res)) {
    const f = path.join(out, name + '.png');
    fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64'));
    console.log(f);
  }
  if (!only || only.includes('panel')) {
    for (const which of ['full', 'armed', 'empty']) {
      const sent = await page.evaluate((w) => window.__showPanel(w), which);
      await new Promise((r) => setTimeout(r, 700));
      const f = path.join(out, 'panel_' + which + '.png');
      await page.screenshot({ path: f });
      console.log(f + (sent.length ? '  sent: ' + JSON.stringify(sent) : ''));
    }
  }
  const errs = [...new Set(errors)].filter((e) => !/GPU stall|swiftshader|Automatic fallback/i.test(e));
  console.log(errs.length ? 'browser errors:\n  ' + errs.slice(0, 30).join('\n  ') : 'no browser errors');
  await browser.close();
  srv.close();
  process.exit(errs.some((e) => !e.startsWith('warning')) ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });

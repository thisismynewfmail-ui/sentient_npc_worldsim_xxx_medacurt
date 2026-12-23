// WP-V1IMG: pictures of the Lithic Cocoon (web/js/hollow/devices.js) - a scratch copy of WP-18's gallery18.mjs cut down to
// the cocoon: women of 1.50, 1.67 and 1.92 m (person.js, posed by poses.js through their hold and placed by holdPlace as
// entities.js does), a stand-in (standins.js's crowd, as the hub wires it), the bands reaching round a woman as she is put
// in, the empty cocoon, day and night, the hive's power failing, near and from 30 m.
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
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');   // the preinstalled Playwright (found via NODE_PATH)

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return a;
}, []));
const ROOT = process.env.HOLLOW_ROOT || path.dirname(path.dirname(new URL(import.meta.url).pathname));
const out = path.resolve(args.out || '/tmp/claude-0/s/700943689241/scratchpad/factory/out/v1img-v/gallery');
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
from sentient.items import clothing as C
outfits = {}
try:
    T = C.client_templates()
    outfits = {"skirt": {"outer_bottom": {"k": "clothes:long_skirt", "col": "#5a3a48"}, "inner_top": {"k": "clothes:blouse", "col": "#d8d0c0"}},
               "gown": {"outer_top": {"k": "clothes:work_dress", "col": "#4a5a3a"}}}
except Exception as e:
    T = {}
    sys.stderr.write("no clothes: %r\\n" % e)
print(json.dumps({"blocks": B.client_registry(), "apps": apps, "clothes": T, "outfits": outfits}))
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
  const { setReg } = await import('/js/reg.js');
  setReg({ blocks: data.blocks, clothes: data.clothes });
  const { DeviceVisuals, kindMeta, cocoonBands } = await import('/js/hollow/devices.js');
  const { Standins, lookOfApp } = await import('/js/hollow/standins.js');
  const { HumanModel } = await import('/js/person.js');
  const reg = { blocks: data.blocks, clothes: data.clothes };
  const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
  const H = 128;
  const chunks = new Map();
  const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const chunkAt = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); let c = chunks.get(k); if (!c) { c = { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }; chunks.set(k, c); } return c; };
  const light = { now: [15, 6] };
  const shared = { uDaylight: { value: 1 }, uMinLight: { value: 0.035 }, uFogNear: { value: 60 }, uFogFar: { value: 110 }, uHaze: { value: 0.0016 }, uCut: { value: 9999 },
    uAmbColor: { value: new THREE.Color() }, uSunColor: { value: new THREE.Color() }, uSunDir: { value: new THREE.Vector3(0.4, 0.8, 0.3).normalize() }, uFogColor: { value: new THREE.Color() } };
  const world = { chunks, listeners: [], materials: { shared },
    chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
    get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt() { return light.now; } };
  const put = (x, y, z, name, meta = 0, tile = null) => { const c = chunkAt(x, z), i = idx(x, y, z); c.ids[i] = idOf(name); c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; };
  const canvas = document.getElementById('g');
  const W = 512, Hh = 384;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setPixelRatio(1); renderer.setSize(W, Hh, false);
  const scene = new THREE.Scene();
  const amb = new THREE.AmbientLight(0xffffff, 0.6), sun = new THREE.DirectionalLight(0xffffff, 0.9);
  sun.position.set(4, 8, 3); scene.add(amb, sun);
  const game = { scene, camera: null, renderer, world, reg, entities: { map: new Map(), rt: 0, apps: new Map() }, admin: { cutAt: () => Infinity, camOn: false },
    ui: { find: () => null, close() {} }, player: { pos: [0, 40, 0], dead: false }, link: { send() {} }, audio: null, env: { daylight: 1 },
    on() { return () => {}; } };
  const floorMat = new THREE.MeshLambertMaterial({ color: 0x1d2420 }), carpetMat = new THREE.MeshLambertMaterial({ color: 0x96642a });
  const people = [];
  const addPerson = (app, id, at, pos, yaw, mode) => {
    const model = new HumanModel(app), obj = new THREE.Group();
    obj.add(model.group); obj.position.set(pos[0], pos[1], pos[2]); obj.rotation.y = yaw; scene.add(obj);
    const e = { id, model, obj, pos, last: { name: 'Mara', hold: { k: 'cocoon', m: mode || 'endure', at, s: 0, f: 0, sg: 0, sa: 0.1, ey: 1 } } };
    game.entities.map.set(id, e); game.entities.apps.set(id, app); people.push(e);
    return e;
  };
  // the cocoons: each facing north (the camera's default side), on a deck floor, 40 m apart
  const places = {};
  const site = (name, x, z, occ, st, lk) => {
    const y = 40;
    for (let dx = -4; dx <= 4; dx++) for (let dz = -4; dz <= 4; dz++) put(x + dx, y - 1, z + dz, 'hollow_deck');
    const fl = new THREE.Mesh(new THREE.BoxGeometry(9, 1, 9), floorMat); fl.position.set(x + 0.5, y - 0.5, z + 0.5); scene.add(fl);
    const cp = new THREE.Mesh(new THREE.BoxGeometry(1, 0.0625, 1), carpetMat); cp.position.set(x + 0.5, y + 0.031, z + 0.5); scene.add(cp);
    const tile = { type: 'hdev', kind: 'cocoon', dev: 'h1:cocoon:' + name, v: 1, f: 0, occ: [occ], pw: 0.85, st: st || { grow: 0.7, cr: 7 }, cfg: { glow: '#5dff8a' } };
    if (lk) tile.lk = [lk];
    put(x, y, z, 'hdev_cocoon', 0, tile);
    places[name] = { x, y, z };
  };
  // ---- the verifier's scenes (WP-V1IMG verify): the angles and bodies the builder's sheets did not show
  const base = (k) => data.apps[k % Math.max(1, data.apps.length)] || { sex: 'f', age: 28, h: 1.68 };
  const BROAD = { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } };
  const BRAID = { hairstyle: { style: 'braid' } };
  const LIST = [
    ['w150', 1.5, 0, {}, null, 'endure'], ['w167', 1.67, 1, {}, null, 'endure'], ['w192', 1.92, 2, {}, null, 'endure'],
    ['broad192', 1.92, 0, BROAD, null, 'endure'], ['gown192', 1.92, 1, {}, 'gown', 'endure'], ['skirt150', 1.5, 1, {}, 'skirt', 'endure'],
    ['braid167', 1.67, 2, BRAID, null, 'endure'], ['fear192', 1.92, 3, {}, null, 'call'], ['hat192', 1.92, 0, { hairstyle: { style: 'twin_braids' } }, 'hat', 'endure'],
    ['putin', 1.67, 2, {}, null, 'endure'],
  ];
  const EM = { fear192: ['fear', 1.0], hat192: ['grief', 1.0] };
  LIST.forEach(([name, h, k, extra, fit, mode], i) => {
    const app = Object.assign({}, base(k), { h }, extra, fit === 'hat' ? { outfit: { hat: { k: 'clothes:sun_hat', col: '#5a4a3a' } } } : fit ? { outfit: data.outfits[fit] } : {});
    const x = 8 + i * 40, z = 8;
    site(name, x, z, name === 'putin' ? null : 'p_' + name);
    const e = addPerson(app, 'p_' + name, [x, 40, z], [x + 0.5, 40.0625, z + 0.5], 0, mode);
    e.em = EM[name] || null;
    if (name === 'hat192') { e.cold = e.pain = 1; e.look = [x + 0.5, 46, z - 6]; }
    if (name === 'putin') { e.obj.visible = false; e.last.hold.at = [-999, 40, -999]; }
  });
  site('empty', 8, 60, null, { grow: 0.7, cr: 7 });
  site('empty0', 48, 60, null, { grow: 0.0, cr: 0 });
  site('dimocc', 88, 60, 'p_dim', { grow: 1, cr: 9 }); places.dimocc.tile = 1;
  addPerson(Object.assign({}, base(1), { h: 1.67 }), 'p_dim', [88, 40, 60], [88.5, 40.0625, 60.5], 0, 'claustro');
  world.getTile(88, 40, 60).pw = 0.12;
  site('stand', 128, 60, 'nobody_near', { grow: 0.5, cr: 4 }, lookOfApp(Object.assign({}, base(0), { h: 1.72 })));
  const D = new DeviceVisuals(game, null);
  const S = new Standins(game, null, { uniforms: D.U });
  D.standins = S; S.managed = true;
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
    game.env.daylight = night ? 0.1 : 1;
    for (const e of people) e.model.setLight(night ? 0.14 : 1.0);
    D._valT = 0;
  };
  let T = 0;
  const step = (n, dt = 1 / 30) => {
    for (let i = 0; i < n; i++) {
      T += dt;
      for (const e of people) {
        e.model.update(dt, { look: e.look || null, cold: e.cold || 0, pain: e.pain || 0, expr: ['scared', 0.5], em: e.em || undefined, yaw: e.obj.rotation.y, speed: 0, pose: 'hold', hold: e.last.hold, anim: 'idle', sit: false }, { worldPos: e.obj.position });
        if (e.model.holdPlace) e.model.holdPlace(e.last.hold, dt);
      }
      D.update(dt, cam);
      S.update(dt, cam);
    }
  };
  const lastCam = new THREE.Vector3(0, -1e4, 0);
  const shot = (target, dist, az, el, n = 6) => {
    cam.position.set(target[0] + Math.sin(az) * Math.cos(el) * dist, target[1] + Math.sin(el) * dist, target[2] - Math.cos(az) * Math.cos(el) * dist);
    cam.lookAt(target[0], target[1], target[2]); cam.updateMatrixWorld();
    if (cam.position.distanceTo(lastCam) > 10) n = Math.max(n, 45);
    lastCam.copy(cam.position);
    step(n);
    renderer.render(scene, cam);
    const c = document.createElement('canvas'); c.width = W; c.height = Hh;
    c.getContext('2d').drawImage(canvas, 0, 0);
    return c;
  };
  const sheet = (cells, cols, labels) => {
    const rows = Math.ceil(cells.length / cols), c = document.createElement('canvas');
    c.width = W * cols; c.height = Hh * rows;
    const g = c.getContext('2d');
    g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
    cells.forEach((cc, i) => { const x = (i % cols) * W, y = Math.floor(i / cols) * Hh; g.drawImage(cc, x, y); g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(x, y, W, 18); g.fillStyle = '#e8f0e8'; g.font = '12px monospace'; g.fillText(labels[i], x + 5, y + 13); });
    return c.toDataURL('image/png');
  };
  const mid = (n, up = 1.15, dz = 0.1) => { const p = places[n]; return [p.x + 0.5, p.y + up, p.z + 0.5 + dz]; };
  const result = {}, info = {};
  setLight(false);
  step(90);
  const mk = (name, rows) => { const cs = [], ls = []; for (const [l, f] of rows) { cs.push(f()); ls.push(l); } result[name] = sheet(cs, 3, ls); };
  const PI = Math.PI, at = (n, up, dz, d, az, el, k) => () => shot(mid(n, up, dz), d, az, el, k);
  mk('heights', [].concat(...[['w150', '1.50'], ['w167', '1.67'], ['w192', '1.92']].map(([n, h]) => [[h + ' m front', at(n, 1.2, 0.2, 3.3, 0, 0.05)], [h + ' m three-quarter', at(n, 1.2, 0.2, 3.3, 0.7, 0.12)], [h + ' m side', at(n, 1.2, 0.3, 3.3, PI / 2, 0.03)]])));
  mk('clip', [['broad 1.92 behind-side', at('broad192', 1.35, 0.15, 1.7, 2.2, 0.15)], ['broad 1.92 front', at('broad192', 1.3, 0.1, 2.6, 0.3, 0.05)], ['dress 1.92 behind-side hem', at('gown192', 0.5, 0.1, 2.2, 2.3, 0.15)],
    ['dress 1.92 side hem', at('gown192', 0.35, 0.1, 1.8, PI / 2, 0.05)], ['skirt 1.50 hem', at('skirt150', 0.3, 0.1, 1.6, -PI / 2, 0.05)], ['braid 1.67 side', at('braid167', 1.0, 0.2, 1.9, PI / 2 + 0.25, 0.05)],
    ['afraid 1.92 calling, head and spine', at('fear192', 1.7, 0.4, 1.9, PI / 2 + 0.4, 0.1)], ['sun hat, grief cold pain, looking up', at('hat192', 1.5, 0.4, 2.4, PI / 2 + 0.3, 0.1)], ['sun hat from above behind', at('hat192', 1.5, 0.4, 2.4, 2.4, 0.6)]]);
  mk('gate', [['1.67 front at hips', at('w167', 0.95, 0, 1.6, 0, 0)], ['1.67 front at arms', at('w167', 1.25, 0, 1.6, 0, 0)], ['skirt 1.50 low 3/4', at('skirt150', 0.8, 0, 1.6, 0.5, -0.1)],
    ['empty front', at('empty', 1.25, 0.3, 3.4, 0, 0.02)], ['empty side', at('empty', 1.25, 0.4, 3.4, PI / 2, 0)], ['empty no growth 3/4', at('empty0', 1.25, 0.3, 3.4, 0.6, 0.2)],
    ['empty behind', at('empty', 1.25, 0.4, 3.4, PI, 0.1)], ['empty above', at('empty', 1.0, 0.4, 3.4, 0.5, 0.9)], ['stand-in 1.72', at('stand', 1.2, 0.2, 3.3, 0.5, 0.1, 60)]]);
  const far = [['30 m occupied day', at('w167', 1.2, 0, 30, 0.3, 0.06)], ['30 m empty day', at('empty', 1.2, 0, 30, 0.3, 0.06)]];
  const pt = world.getTile(places.putin.x, 40, places.putin.z);
  at('putin', 1.2, 0.2, 3.0, 0.4, 0.08)();
  const pe = people.find((e) => e.id === 'p_putin'); pe.obj.visible = true; pe.last.hold.at = [places.putin.x, 40, places.putin.z]; pt.occ = ['p_putin']; pt.v++;
  if (D.onTile) D.onTile(places.putin.x, 40, places.putin.z, pt); else D.onChunk(chunkAt(places.putin.x, places.putin.z));
  mk('states', [['put in 0.5 s', at('putin', 1.2, 0.2, 3.0, 0.4, 0.08, 15)], ['put in 1.2 s', at('putin', 1.2, 0.2, 3.0, 0.4, 0.08, 21)], ['put in 3 s', at('putin', 1.2, 0.2, 3.0, 0.4, 0.08, 54)]].concat(far,
    [['power failing day', at('dimocc', 1.2, 0.2, 3.3, 0.5, 0.1)]]));
  setLight(true); step(30);
  mk('night', [['1.67 night', at('w167', 1.2, 0.2, 3.3, 0.5, 0.1)], ['1.92 night front', at('w192', 1.2, 0.2, 3.3, 0, 0.05)], ['empty night', at('empty', 1.25, 0.3, 3.4, 0, 0.05)],
    ['power failing night', at('dimocc', 1.2, 0.2, 3.3, 0.5, 0.1)], ['30 m night', at('w167', 1.2, 0, 30, 0.3, 0.06)], ['empty night behind', at('empty', 1.25, 0.4, 3.4, PI, 0.1)]]);
  info.bands = Object.fromEntries(Object.keys(places).map((n) => [n, (() => { const b = cocoonBands(D.devAt(places[n].x, 40, places[n].z)); return b && { reach: b.reach, y: b.bands.map((q) => +q.y.toFixed(3)) }; })()]));
  info.errors = [...D._errs.keys()];
  info.bands = Object.fromEntries(Object.keys(places).map((n) => [n, (() => { const b = cocoonBands(D.devAt(places[n].x, 40, places[n].z)); return b && { reach: b.reach, y: b.bands.map((q) => +q.y.toFixed(3)), ext: b.bands.map((q) => q.ext.map((v) => +v.toFixed(3))) }; })()]));
  result.__info = JSON.stringify(info);
  return result;
}

async function main() {
  const data = serverData();
  const srv = await serve();
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 640, height: 480 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(`http://127.0.0.1:${port}/__hdev.html`);
  const only = args.kinds ? String(args.kinds).split(',') : null;
  const res = await page.evaluate(inPage, { data, only });
  for (const [name, url] of Object.entries(res)) {
    if (name === '__info') { fs.writeFileSync(path.join(out, 'info.json'), url); console.log('info: ' + url.slice(0, 1500)); continue; }
    const f = path.join(out, name + '.png');
    fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64'));
    console.log(f);
  }
  const errs = [...new Set(errors)].filter((e) => !/GPU stall|swiftshader|Automatic fallback/i.test(e));
  console.log(errs.length ? 'browser errors:\n  ' + errs.slice(0, 30).join('\n  ') : 'no browser errors');
  await browser.close();
  srv.close();
  process.exit(errs.some((e) => !e.startsWith('warning')) ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });

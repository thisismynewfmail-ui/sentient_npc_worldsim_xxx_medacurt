// Scratch tool (WP-19, outside the repository): the crowd's stand-ins beside live models, rendered in headless Chromium.
//   node standins_sheet.mjs <repo root> <out dir>
// Row per v1 stand-in kind: the live HumanModel (left) and its crowd figure (right) posed by the same hold; then rows of
// varied looks (hair, sleeves, skirt lengths, builds, heights) standing as crowd figures, and a far view of a crowd.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(process.argv[2]), OUT = path.resolve(process.argv[3]);
fs.mkdirSync(OUT, { recursive: true });
const PY = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.life.npc import make_npc, NPC
from sentient.items import clothing as C
rng = random.Random(11)
out = []
for i, (a, c) in enumerate([(27, "neo"), (34, "elder"), (23, "hearth"), (41, "neo"), (30, "hearth"), (38, "elder"), (25, "frost"), (45, "stone"), (29, "verdant"), (33, "neo"), (26, "elder"), (39, "hearth")]):
    d = make_npc(rng, "w%d" % i, None, None, culture=c, sex="f", age=a, wealth_tier=1 + i % 3)
    n = NPC(d)
    w = {k: v for k, v in d["wardrobe"].items() if isinstance(v, dict)}
    n.outfit = {k: v for k, v in w[sorted(w)[i % len(w)]].items() if k != "hat"}
    out.append(n.appearance())
print(json.dumps({"clothes": C.client_templates(), "women": out}))
`;
const r = spawnSync('python3', ['-c', PY], { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 << 20, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
if (r.status !== 0) throw new Error(r.stderr);
const PEOPLE = JSON.parse(r.stdout);
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script></head><body style="margin:0;background:#222"></body></html>`;
const web = path.join(ROOT, 'web');
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (u === '/') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
  const f = path.normalize(path.join(web, u));
  if (!f.startsWith(web) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
});
await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 640, height: 480 } });
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e)));
await page.goto(`http://127.0.0.1:${srv.address().port}/`);
const png = await page.evaluate(async ({ people }) => {
  const THREE = await import('three');
  const P = await import('/js/person.js');
  const S = await import('/js/hollow/standins.js');
  const BM = await import('/js/hollow/bmat.js');
  const { setReg } = await import('/js/reg.js');
  setReg({ clothes: people.clothes, items: {} });
  const U = BM.makeUniforms();
  const mats = BM.makeMaterials(U, BM.deviceTextures());
  U.uFogNear.value = 200; U.uFogFar.value = 400; U.uHaze.value = 0.0005; U.uMinLight.value = 0.2;
  U.uAmbColor.value.setRGB(0.78, 0.84, 0.95); U.uSunColor.value.setRGB(1.0, 0.95, 0.88); U.uSunDir.value.set(-0.35, 0.8, 0.45).normalize();
  const CW = 240, CH = 260;
  const cells = [];
  const W = people.women;
  const kinds = Object.keys(S.V1_STANDINS);
  kinds.forEach((k, i) => cells.push({ kind: k, app: W[i % W.length], label: k + ' (live | crowd)' }));
  const out = document.createElement('canvas');
  const cols = 2, rows = Math.ceil(cells.length / cols) + 2;
  out.width = CW * cols * 2; out.height = (CH + 16) * rows;
  const g = out.getContext('2d'); g.fillStyle = '#111'; g.fillRect(0, 0, out.width, out.height);
  const canvas = document.createElement('canvas'); canvas.width = CW * 2; canvas.height = CH;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const L = P.PERSON_LIGHT;
  L.uSunDir.value.set(-0.35, 0.8, 0.45).normalize(); L.uSunColor.value.setRGB(1.0, 0.95, 0.88); L.uAmbColor.value.setRGB(0.78, 0.84, 0.95); L.uDirect.value = 0.75;
  const errs = [];
  const drawPair = (cell, ci) => {
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0x93aec4);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: 0x6c7a5c })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
    const spec = S.standinSpec(cell.kind, null);
    const hold = { k: S.poseOfSlot(spec.pose, 0), m: spec.mood.on, sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
    // her place: on the seat the kind seats her at (the v1 body_at's height over the anchor's floor), the floor at 0
    const seat = spec.seat([0, 0, 0], 0, 0, cell.app.h || 1.65, [0, 0, 0, 0]);
    const y0 = cell.kind === 'cradle' ? 0.35 : cell.kind === 'dynamo' ? 0 : seat[1];
    if (y0 > 0.08) { for (const x of [-0.6, 0.6]) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.5, y0, 0.5), new THREE.MeshBasicMaterial({ color: 0xb8b0a0 })); s.position.set(x, y0 / 2, cell.kind === 'berth' ? -0.4 : 0); if (cell.kind === 'berth') s.scale.set(1.4, 1, 4); scene.add(s); } }
    const m = new P.HumanModel(cell.app);
    const obj = new THREE.Group(); obj.add(m.group); obj.position.set(-0.6, y0, 0); obj.rotation.y = Math.PI + 0.5; scene.add(obj);
    const crowd = new S.Crowd(mats.crowd, 4);
    scene.add(crowd.mesh);
    const F = new S.Figure(); F.reset(S.lookOfApp(cell.app, { clothes: people.clothes }), 0);
    const o2 = new THREE.Object3D(); o2.position.set(0.6, y0, 0); o2.rotation.y = Math.PI + 0.5; o2.updateMatrixWorld(true); F.world.copy(o2.matrixWorld);
    F.block = crowd.alloc(); F.crowned = spec.crowned; F.sky = 1; F.blk = 0.25;
    crowd.setLook(F.block, F.look, F.crowned);
    m.t = 0; F.M.t = 0;
    for (let i = 0; i < 75; i++) { m.holdPlace(hold, 1 / 30); m.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, { worldPos: new THREE.Vector3(-0.6, y0, 0) }); F.pose(hold, 1 / 30); }
    crowd.setBody(F.block, F); crowd.setLight(F.block, F); crowd.flush();
    m.setLight(1, 0);
    const camera = new THREE.PerspectiveCamera(30, (CW * 2) / CH, 0.05, 60);
    const ty = cell.kind === 'berth' || cell.kind === 'cradle' ? y0 + 0.3 : y0 + 0.75;
    camera.position.set(0, ty + 0.9, 4.2); camera.lookAt(0, ty, 0);
    renderer.render(scene, camera);
    const cx = (ci % cols) * CW * 2, cy = Math.floor(ci / cols) * (CH + 16);
    g.drawImage(canvas, cx, cy); g.fillStyle = '#cfd8d0'; g.font = '11px sans-serif'; g.fillText(cell.label, cx + 4, cy + CH + 12);
    m.dispose(); crowd.dispose();
  };
  cells.forEach((c, i) => { try { drawPair(c, i); } catch (e) { errs.push(c.label + ': ' + (e && e.stack || e)); } });
  // varied looks as crowd figures (hair 0-3, sleeves 0-2, skirt to the ankle/knee/trousers, builds, heights, skin tones)
  const looks = [];
  const skins = ['f2d6c0', 'e2b896', 'c99a76', '8d5a3c', '5a3a26', '3a2418'];
  for (let i = 0; i < 12; i++) {
    const s = skins[i % 6];
    const top = i === 2 ? s : ['7a2030', '2a4a7a', '3a5a3a', 'd8d0c0', '6b6458', '4a2a5a'][i % 6];
    const bot = i === 5 ? s : ['2a2a30', '5a3a2a', '30405a', '6a5a40'][i % 4];
    looks.push(['a', s, ['3a2a1a', '1a1a1a', 'a07040', 'd0c090'][i % 4], i % 4, top, i % 3, bot, (i >> 1) % 3, '2a2420', String(150 + i * 4), ((i % 7) - 3), 1000 + i].join(':'));
  }
  try {
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0x93aec4);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ color: 0x6c7a5c })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
    const crowd = new S.Crowd(mats.crowd, 32); scene.add(crowd.mesh);
    looks.forEach((str, i) => {
      const F = new S.Figure(); F.reset(S.parseLook(str, 'k' + i), 0);
      const o2 = new THREE.Object3D(); o2.position.set(-3.3 + i * 0.6, 0, 0); o2.rotation.y = Math.PI + 0.35; o2.updateMatrixWorld(true); F.world.copy(o2.matrixWorld);
      F.block = crowd.alloc(); F.crowned = false; F.sky = 1; F.blk = 0.2;
      crowd.setLook(F.block, F.look, false);
      const hold = { k: 'frame', m: 'endure', sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
      for (let k = 0; k < 40; k++) F.pose(hold, 1 / 30);
      crowd.setBody(F.block, F); crowd.setLight(F.block, F);
    });
    crowd.flush();
    const big = document.createElement('canvas'); big.width = CW * 4; big.height = CH;
    const r2 = new THREE.WebGLRenderer({ canvas: big, antialias: true, preserveDrawingBuffer: true }); r2.outputColorSpace = THREE.SRGBColorSpace;
    const cam = new THREE.PerspectiveCamera(30, (CW * 4) / CH, 0.05, 80); cam.position.set(0, 1.6, 6.2); cam.lookAt(0, 0.9, 0);
    r2.render(scene, cam);
    const cy = Math.ceil(cells.length / cols) * (CH + 16);
    g.drawImage(big, 0, cy); g.fillStyle = '#cfd8d0'; g.fillText('crowd figures: hair 0-3, sleeves 0-2, bottoms (trousers / knee / ankle), builds -3..3, 150-194 cm; tops and skirts of her own skin tone (3rd, 6th)', 4, cy + CH + 12);
    // a far view: forty figures in rows of beds and frames, one draw call
    const scene2 = new THREE.Scene(); scene2.background = new THREE.Color(0x10141a);
    const floor2 = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshBasicMaterial({ color: 0x1c2018 })); floor2.rotation.x = -Math.PI / 2; scene2.add(floor2);
    const crowd2 = new S.Crowd(mats.crowd, 64); scene2.add(crowd2.mesh);
    for (let i = 0; i < 40; i++) {
      const kind = ['frame', 'berth', 'loom', 'maw', 'organ'][i % 5], spec = S.standinSpec(kind, null);
      const F = new S.Figure(); F.reset(S.parseLook(looks[i % looks.length], 'f' + i), i * 0.37);
      const seat = spec.seat([-10 + (i % 10) * 2.2, 0, -4 - Math.floor(i / 10) * 3], 2, 0, 1.65, [0, 0, 0, 0]);
      const o3 = new THREE.Object3D(); o3.position.set(seat[0], seat[1], seat[2]); o3.rotation.y = seat[3]; o3.updateMatrixWorld(true); F.world.copy(o3.matrixWorld);
      F.block = crowd2.alloc(); F.crowned = spec.crowned; F.sky = 0.1; F.blk = 0.8;
      crowd2.setLook(F.block, F.look, F.crowned);
      const hold = { k: S.poseOfSlot(spec.pose, 0), m: spec.mood.on, sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 2, s: 0, sp: NaN, kick: null, ka: -1 };
      for (let k = 0; k < 40; k++) F.pose(hold, 1 / 30);
      crowd2.setBody(F.block, F); crowd2.setLight(F.block, F);
    }
    crowd2.flush();
    U.uDaylight.value = 0.1;
    const cam2 = new THREE.PerspectiveCamera(40, (CW * 4) / CH, 0.05, 120); cam2.position.set(0, 5, 9); cam2.lookAt(0, 0.5, -8);
    r2.info.reset(); r2.render(scene2, cam2);
    const calls = r2.info.render.calls;
    g.drawImage(big, 0, cy + CH + 16); g.fillStyle = '#cfd8d0'; g.fillText('a hall at night, lit by the hive: 40 stand-ins in frames, berths, looms, maws, organs - ' + calls + ' draw calls (floor + crowd)', 4, cy + 2 * CH + 28);
  } catch (e) { errs.push('looks: ' + (e && e.stack || e)); }
  return { png: out.toDataURL('image/png'), errs };
}, { people: PEOPLE });
fs.writeFileSync(path.join(OUT, 'standins.png'), Buffer.from(png.png.split(',')[1], 'base64'));
console.log(path.join(OUT, 'standins.png'));
console.log('errors:', JSON.stringify(png.errs.concat(errors).slice(0, 10)));
await browser.close(); srv.close();

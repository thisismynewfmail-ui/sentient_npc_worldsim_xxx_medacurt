// Repair scratch sheet (outside the repository): crowd figures through the real look -> colours -> face path, for the
// re-verification of findings 1 and 2 - the verifier's five figures (skin-toned trousers, a skin-toned long dress,
// near-skin trousers on dark skin, the echo in silence), then faces by mode (the echo in panic, terror, struggle and
// speaking: never the open mouth; a frame woman in panic: afraid; dozing: eyes closed; at rest).
//   node crowd_sheet.mjs <repo root> <out dir>
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(process.argv[2]), OUT = path.resolve(process.argv[3]);
fs.mkdirSync(OUT, { recursive: true });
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
const page = await browser.newPage({ viewport: { width: 400, height: 300 } });
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e)));
await page.goto(`http://127.0.0.1:${srv.address().port}/`);
const out = await page.evaluate(async () => {
  const THREE = await import('three');
  const S = await import('/js/hollow/standins.js');
  const BM = await import('/js/hollow/bmat.js');
  const U = BM.makeUniforms();
  const mats = BM.makeMaterials(U, BM.deviceTextures());
  U.uFogNear.value = 200; U.uFogFar.value = 400; U.uHaze.value = 0.0005; U.uMinLight.value = 0.2;
  U.uAmbColor.value.setRGB(0.78, 0.84, 0.95); U.uSunColor.value.setRGB(1.0, 0.95, 0.88); U.uSunDir.value.set(-0.35, 0.8, 0.45).normalize();
  const draw = (figs, cz) => {
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0x93aec4);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ color: 0x6c7a5c })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
    const crowd = new S.Crowd(mats.crowd, 8); scene.add(crowd.mesh);
    const faces = [];
    const n = figs.length;
    figs.forEach(([str, k, m], i) => {
      const F = new S.Figure(); F.reset(S.parseLook(str, 'v' + i), 0);
      const o2 = new THREE.Object3D(); o2.position.set((n - 1) * 0.6 - i * 1.2, 0.0625, 0); o2.updateMatrixWorld(true); F.world.copy(o2.matrixWorld);
      F.block = crowd.alloc(); F.crowned = false; F.sky = 1; F.blk = 0.2;
      const hold = { k, m, sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
      Object.assign(F.hold, hold);
      const face = F.faceNow();                        // (the figure's own face for her hold, as the crowd picks it)
      faces.push([k, m, face]);
      crowd.setLook(F.block, F.look, false, face);
      for (let s = 0; s < 60; s++) F.pose(hold, 1 / 30);
      crowd.setBody(F.block, F); crowd.setLight(F.block, F);
    });
    crowd.flush();
    const W = 1200, H = 520;
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const r = new THREE.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true }); r.outputColorSpace = THREE.SRGBColorSpace;
    const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 80); cam.position.set(0, 1.0, cz); cam.lookAt(0, 0.85, 0);
    r.render(scene, cam);
    const url = c.toDataURL('image/png');
    r.dispose();
    return { url, faces };
  };
  const a = draw([
    ['a:e2b896:3a2a1a:2:304050:2:e0b694:0:2a2420:168:0:11', 'frame', 'endure'],
    ['a:c9a27e:3a2a1a:3:c8a07c:2:c8a07c:2:2a2420:165:0:12', 'frame', 'endure'],
    ['a:5a3a26:1a1a1a:1:4a2a5a:1:5c3c28:0:2a2420:170:0:14', 'frame', 'endure'],
    ['a:c9a27e:3a2a1a:2:2a4a7a:2:30405a:2:2a2420:165:0:1003', 'echo', 'silence'],
    ['a:c9a27e:3a2a1a:2:2a4a7a:2:30405a:2:2a2420:165:0:1002', 'echo', 'silence'],
  ], -6.4);
  const b = draw([
    ['a:c9a27e:3a2a1a:2:2a4a7a:2:30405a:2:2a2420:165:0:1003', 'echo', 'panic'],
    ['a:c9a27e:3a2a1a:2:2a4a7a:2:30405a:2:2a2420:165:0:1007', 'echo', 'terror'],
    ['a:d8a888:3a2a1a:1:6b6458:1:4a4038:1:2a2420:160:0:1005', 'echo', 'struggle'],
    ['a:8d5a3c:1a1a1a:3:7a2a2a:2:2a2a40:2:2a2420:172:0:1011', 'echo', 'speak'],
    ['a:e2b896:5a3a22:2:3a5a3a:2:4a4038:0:2a2420:166:0:21', 'frame', 'panic'],
    ['a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:165:0:22', 'frame', 'doze'],
    ['a:a87050:2a1a10:0:304060:0:5a4a30:1:2a2420:178:0:23', 'frame', 'watch'],
  ], -7.6);
  return { a: a.url, b: b.url, facesA: a.faces, facesB: b.faces };
});
fs.writeFileSync(path.join(OUT, 'crowd_a.png'), Buffer.from(out.a.split(',')[1], 'base64'));
fs.writeFileSync(path.join(OUT, 'crowd_b.png'), Buffer.from(out.b.split(',')[1], 'base64'));
console.log(JSON.stringify({ facesA: out.facesA, facesB: out.facesB }));
console.log('errors:', JSON.stringify(errors.slice(0, 10)));
await browser.close(); srv.close();

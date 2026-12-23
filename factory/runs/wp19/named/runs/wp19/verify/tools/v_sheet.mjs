// Verifier scratch sheet (outside the repository): crowd figures for the two boundary findings.
//   node v_sheet.mjs <repo root> <out dir>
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
const png = await page.evaluate(async () => {
  const THREE = await import('three');
  const S = await import('/js/hollow/standins.js');
  const BM = await import('/js/hollow/bmat.js');
  const U = BM.makeUniforms();
  const mats = BM.makeMaterials(U, BM.deviceTextures());
  U.uFogNear.value = 200; U.uFogFar.value = 400; U.uHaze.value = 0.0005; U.uMinLight.value = 0.2;
  U.uAmbColor.value.setRGB(0.78, 0.84, 0.95); U.uSunColor.value.setRGB(1.0, 0.95, 0.88); U.uSunDir.value.set(-0.35, 0.8, 0.45).normalize();
  const figs = [
    ['a:e2b896:3a2a1a:2:304050:2:e0b694:0:2a2420:168:0:11', 'frame', 'endure'],
    ['a:c9a27e:3a2a1a:3:c8a07c:2:c8a07c:2:2a2420:165:0:12', 'frame', 'endure'],
    ['a:5a3a26:1a1a1a:1:4a2a5a:1:5c3c28:0:2a2420:170:0:14', 'frame', 'endure'],
    ['a:c9a27e:3a2a1a:2:2a4a7a:2:30405a:2:2a2420:165:0:1003', 'echo', 'silence'],
    ['a:c9a27e:3a2a1a:2:2a4a7a:2:30405a:2:2a2420:165:0:1002', 'echo', 'silence'],
  ];
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x93aec4);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ color: 0x6c7a5c })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
  const crowd = new S.Crowd(mats.crowd, 8); scene.add(crowd.mesh);
  figs.forEach(([str, k, m], i) => {
    const F = new S.Figure(); F.reset(S.parseLook(str, 'v' + i), 0);
    const o2 = new THREE.Object3D(); o2.position.set(2.4 - i * 1.2, 0.0625, 0); o2.rotation.y = 0; o2.updateMatrixWorld(true); F.world.copy(o2.matrixWorld);
    F.block = crowd.alloc(); F.crowned = false; F.sky = 1; F.blk = 0.2;
    crowd.setLook(F.block, F.look, false);
    const hold = { k, m, sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
    for (let n = 0; n < 60; n++) F.pose(hold, 1 / 30);
    crowd.setBody(F.block, F); crowd.setLight(F.block, F);
  });
  crowd.flush();
  const W = 1200, H = 520;
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const r = new THREE.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true }); r.outputColorSpace = THREE.SRGBColorSpace;
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 80); cam.position.set(0, 1.0, -6.4); cam.lookAt(0, 0.85, 0);
  r.render(scene, cam);
  return c.toDataURL('image/png');
});
fs.writeFileSync(path.join(OUT, 'v_sheet.png'), Buffer.from(png.split(',')[1], 'base64'));
console.log(path.join(OUT, 'v_sheet.png'));
console.log('errors:', JSON.stringify(errors.slice(0, 10)));
await browser.close(); srv.close();

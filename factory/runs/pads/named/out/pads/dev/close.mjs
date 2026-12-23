// node seats.mjs <root> <out.png> [types]  : every seat type: near day 3/4, near day above, near night, back/low, 5 m day, 14 m (far part) night
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const [root, out, types] = process.argv.slice(2); const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const web = path.join(root, 'web'); const T = { '.js': 'text/javascript', '.png': 'image/png', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const u = q.url.split('?')[0]; if (u === '/') { r.writeHead(200, { 'content-type': 'text/html' }); r.end('<script type="importmap">{"imports":{"three":"/lib/three.module.min.js"}}</script>'); return; }
  const f = path.join(web, u); if (!fs.existsSync(f)) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
await new Promise((k) => srv.listen(0, '127.0.0.1', k));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage();
p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log(m.text().slice(0, 300)); }); p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/`);
const png = await p.evaluate(async (types) => {
  const THREE = await import('three'), BM = await import('/js/hollow/biomech.js'), B = await import('/js/hollow/bmat.js');
  const CW = 900, CH = 700, c = document.createElement('canvas'); c.width = CW; c.height = CH;
  const R = new THREE.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true }); R.outputColorSpace = THREE.SRGBColorSpace;
  const list = types ? types.split(',') : Object.keys(BM.SEAT_DEFS), o = document.createElement('canvas'); o.width = CW * 3; o.height = (CH + 14) * list.length; const g = o.getContext('2d');
  const DAY = { dir: [-0.35, 0.8, 0.45], sun: [1.0, 0.95, 0.88], amb: [0.78, 0.84, 0.95], bg: 0x93aec4, fl: 0x6c7a5c, d: 1 }, NIGHT = { dir: [0.3, 0.7, -0.4], sun: [0.3, 0.36, 0.55], amb: [0.2, 0.24, 0.36], bg: 0x0a0f18, fl: 0x161a1c, d: 0.12 };
  const U = B.makeUniforms(), M = B.makeMaterials(U, B.deviceTextures());
  const V = [['day', 1, 0.6, 0.35, 1.1, DAY], ['above', 1, 0.15, 0.95, 1.1, DAY], ['night', 1, -0.7, 0.45, 1.1, NIGHT], ['low side', 1, 1.5, 0.12, 1.1, DAY], ['5 m', 1, 0.7, 0.35, 5, DAY], ['far part, night 9 m', 0, 0.6, 0.35, 9, NIGHT]];
  list.forEach((t, r) => V.slice(0,3).forEach(([n, q, yaw, el, dist, lt], k) => {
    U.uDaylight.value = lt.d; U.uMinLight.value = 0.06; U.uSunDir.value.set(...lt.dir).normalize(); U.uSunColor.value.setRGB(...lt.sun.map((v) => v * 0.7)); U.uAmbColor.value.setRGB(...lt.amb.map((v) => v * 0.7)); U.uFogNear.value = 60; U.uFogFar.value = 200; U.uHaze.value = 0.0005;
    const s = new THREE.Scene(); s.background = new THREE.Color(lt.bg); const f = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: lt.fl })); f.rotation.x = -Math.PI / 2; s.add(f);
    const sg = BM.seatGeo(t, { q, seed: 3 }), LL = new THREE.Vector3(1, 0.35, 1);
    const add = (geo, m) => { if (!geo) return null; const x = new THREE.Mesh(geo, m); x.userData.dv = { uLL: LL, uGlowC: BM.hexCol('#5dff8a'), uGlowI: 0, uFloorY: 0 }; x.onBeforeRender = B.APPLY; s.add(x); return x; };
    add(sg.frame, M.bone); add(sg.pad, M.flesh); for (const [a, m] of [[sg.back, M.bone], [sg.backPad, M.flesh]]) { const x = add(a, m); if (x) x.position.set(...sg.hinge); }
    const bx = new THREE.Box3(); s.updateMatrixWorld(true); s.children.slice(1).forEach((x) => bx.expandByObject(x)); const ct = bx.getCenter(new THREE.Vector3()), rad = bx.getSize(new THREE.Vector3()).length() / 2;
    const cam = new THREE.PerspectiveCamera(2 * Math.atan(rad * (dist > 4 ? 1.1 : 0.5) / dist) * 180 / Math.PI * (dist > 4 ? 2 : 1), CW / CH, 0.02, 80);
    cam.position.set(ct.x + Math.sin(yaw) * Math.cos(el) * dist, ct.y + Math.sin(el) * dist, ct.z - Math.cos(yaw) * Math.cos(el) * dist); cam.lookAt(ct); R.render(s, cam);
    g.drawImage(c, k * CW, r * (CH + 14)); g.fillStyle = '#fff'; g.font = '11px sans-serif'; g.fillText(t + ' ' + n, k * CW + 4, r * (CH + 14) + CH + 11);
  }));
  return o.toDataURL('image/png');
}, types || null);
fs.writeFileSync(out, Buffer.from(png.split(',')[1], 'base64')); await b.close(); srv.close();

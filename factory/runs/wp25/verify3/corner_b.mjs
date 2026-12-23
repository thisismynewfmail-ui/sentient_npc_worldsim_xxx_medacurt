// node shots.mjs <repo> <plan.json> <outdir>: the real hub's trachea and a car in transit, the client's own materials
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const [REPO, PLAN, OUT] = process.argv.slice(2); fs.mkdirSync(OUT, { recursive: true });
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const PAGE = '<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{margin:0;background:#000}</style><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script></head><body></body></html>';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end(PAGE); } if (u === '/plan') return r.end(fs.readFileSync(PLAN)); const f = path.join(REPO, 'web', u); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream'); r.end(fs.readFileSync(f)); });
await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await b.newPage({ viewport: { width: 900, height: 640 } });
page.on('console', (m) => { if (m.type() === 'error') console.log('page:', m.text().slice(0, 400)); }); page.on('pageerror', (e) => console.log('ERR', String(e).slice(0, 500)));
await page.goto('http://127.0.0.1:' + srv.address().port + '/');
console.log(await page.evaluate(async () => {
  const THREE = await import('three'), { Hollow } = await import('/js/hollow/index.js'), CD = await import('/js/hollow/conduits.js');
  const d = await (await fetch('/plan')).json();
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(900, 640); document.body.appendChild(R.domElement); R.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x1a2320);
  const cam = new THREE.PerspectiveCamera(55, 900 / 640, 0.05, 300);
  const w = { chunks: new Map(), listeners: [], materials: null, get: () => 0, getMeta: () => 0, getTile: () => null, lightAt: () => [11, 11], chunk: () => null };
  const game = { scene, camera: cam, world: w, reg: { blocks: [] }, tex: { index: new Map() }, env: { clock: { t: 0, scale: 1 }, clockAt: performance.now() }, entities: { map: new Map(), kick() {} }, admin: { camOn: true, camera: null, cutAt: () => Infinity }, ui: { find: () => null, notify() {} }, player: { pos: [2000, 60, 3000] }, link: { send() {} }, audio: null, hives: [], on: () => () => {} };
  const h = new Hollow(game); game.hollow = h; h.onMsg(d.plan); const C = h.conduits; cam.position.set(2000, 60, 3000); h.decks.update(cam); C.update(1 / 60, cam); C.buildNow();
  const net = [...C.nets.values()][0]; for (let i = 0; i < 200; i++) { h.decks.update(cam); C.update(0.05, cam); }
  for (const l of net.litDv) if (l) l.uLL.set(0.85, 0.85, 1);
  const inv = (u) => { let a = 0, b = 1; for (let i = 0; i < 36; i++) { const m = (a + b) / 2; if (CD.ease(m) < u) a = m; else b = m; } return (a + b) / 2; };
  const dev = (n) => d.stations.find((s) => s.name === n).dev;
  window.shot = (f, t, s, off, near) => { C.caps.length = 0; if (s !== null) { h.onFx({ kind: 'hollow_capsule', id: 'x', from: dev(f), to: dev(t), dur: 10, cargo: 'goods' }); }
    const p = CD.tripPath(net, dev(f), dev(t)), at = new THREE.Vector3(), T = new THREE.Vector3(); CD.pathAt(p, near, at, T);
    if (s !== null) { const c = C.caps[0]; c.amp = 1; c.t0 = C.time - inv(s / c.path.len) * c.dur; }
    cam.position.set(at.x + off[0], at.y + off[1], at.z + off[2]); cam.lookAt(at); cam.updateMatrixWorld(); h.decks.update(cam); C.update(0, cam);
    for (const l of net.litDv) if (l) l.uLL.set(0.85, 0.85, 1); C._capLL && C._capLL.set(0.85, 0.85, 1);
    R.render(scene, cam); return [p.len, C.capMesh ? C.capMesh.car.count : 0]; };
  window.hideShot = (h) => { const L = []; C.group.traverse((o) => { if (o.isMesh && o.visible && (h === 'car' ? o === C.capMesh.car : o.name === h)) L.push(o); }); L.forEach((o) => { o.visible = false; }); R.render(scene, cam); L.forEach((o) => { o.visible = true; }); return L.length; };
  return Object.keys(net).length + ' ' + d.stations.map((s) => s.name).join();
}));

const off=[3.4,1.2,2.4], P='spine_d3', Q='fold';
for (const [k,s] of [['a30',25],['b31',26],['c32',26.5],['d325',27],['e33',27.5],['f335',28],['g34',28.5],['h35',29.5]]) { const r=await page.evaluate((a)=>window.shot(...a),[P,Q,s,off,27.5]); console.log(k,JSON.stringify(r)); await page.screenshot({path:path.join(OUT,k+'.png')}); }
for (const hide of ['car','swell','chitin','cart']) { const n=await page.evaluate(([a,h])=>{ window.shot(...a); return window.hideShot(h); },[[P,Q,27.5,off,27.5],hide]); console.log(hide,n); await page.screenshot({path:path.join(OUT,'hide_'+hide+'.png')}); }
await b.close(); srv.close();

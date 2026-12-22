// Every effect a weapon makes (web/js/weapons/index.js), stopped mid-flight across a backdrop half bright noon and half
// night, for checking that each reads - and keeps its colour - on both: tracers, bolts in every maker's colours, beams,
// the railgun's corkscrew, electric arcs, muzzle stars, smoke, sparks, casings, blood.  No world is made: a quarter of
// a minute.
//
//   node tools/fx_shots.mjs [--port 8795] [--out <dir>]
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return a;
}, []));
const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname));
const port = +(args.port || 8795);
const data = fs.mkdtempSync(path.join(os.tmpdir(), 'fx-shots-'));
const out = path.resolve(args.out || path.join(ROOT, '.shots', 'arsenal'));
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function main() {
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: 'ignore' });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  for (let i = 0; i < 100; i++) { try { await (await fetch(base + '/api/state')).json(); break; } catch (e) { await sleep(150); } }
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const W = 1600, H = 1000;
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e) + '\n' + (e.stack || '')));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });
  const n = await page.evaluate(async ({ W, H }) => {
    const THREE = await import('three');
    const X = await import('/js/weapons/index.js');
    document.body.innerHTML = '';
    document.body.style.margin = '0';
    const canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    canvas.style.cssText = 'position:absolute;left:0;top:0';
    document.body.appendChild(canvas);
    const sheet = canvas.getContext('2d');
    const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const bg = document.createElement('canvas'); bg.width = 64; bg.height = 40;
    const g = bg.getContext('2d');
    for (const [x, sky, wall, sand] of [[0, '#8fb6d8', '#e9e2d4', '#e0c78e'], [32, '#0b1020', '#1c1a1e', '#17140f']]) {
      g.fillStyle = sky; g.fillRect(x, 0, 32, 14); g.fillStyle = wall; g.fillRect(x, 14, 32, 12); g.fillStyle = sand; g.fillRect(x, 26, 32, 14);
    }
    const tex = new THREE.CanvasTexture(bg); tex.magFilter = THREE.NearestFilter; tex.colorSpace = THREE.SRGBColorSpace;
    const A = [-1.5, 0.1, 0], B = [1.5, 0.0, 0];
    const bolt = (c) => [c, (F) => F.projectile(A, B, { color: c, energy: true }), 0.034];
    const list = [
      ['bullet, brass', (F) => F.projectile([-6, 0.1, 0], [9, 0, 0], { color: '#fff4c8' }), 0.02],
      ['bullet, tracer', (F) => F.projectile([-6, 0.1, 0], [9, 0, 0], { color: '#ffb050' }), 0.02],
      ...['#5ae0ff', '#f0c040', '#5dff8a', '#ff5a8a', '#9a5cff', '#ff6a2a'].map((c) => { const b = bolt(c); return ['bolt ' + b[0], b[1], b[2]]; }),
      ['beam', (F) => F.projectile(A, B, { color: '#ff5ad0', beam: true }), 0.05],
      ['railgun', (F) => F.projectile(A, B, { color: '#48c8e8', beam: true, spiral: true }), 0.06],
      ['current', (F) => F.arc(A, B, { color: '#bfe8ff', dur: 0.4, n: 3, jag: 0.08, glow: 0.4 }), 0.05],
      ['neural arc', (F) => F.arc(A, B, { color: '#ff7ab8', dur: 0.4, n: 3, jag: 0.08, glow: 0.4 }), 0.05],
      ['muzzle star', (F) => { for (const x of [-0.8, 0.8]) F.flash([x, 0, 0], { size: 0.6 }); }, 0.01],
      ['energy star', (F) => { for (const x of [-0.8, 0.8]) F.flash([x, 0, 0], { size: 0.6, color: '#5dff8a' }); }, 0.01],
      ['powder smoke', (F) => { for (const x of [-0.8, 0.8]) F.smoke([x, -0.2, 0], { n: 6, size: 0.6 }); }, 0.35],
      ['sparks', (F) => { for (const x of [-0.8, 0.8]) F.sparks([x, 0, 0], [0, 0.2, 0], 0xffd070, 14); }, 0.09],
      ['sparks, electric', (F) => { for (const x of [-0.8, 0.8]) F.sparks([x, 0, 0], [0, 0.2, 0], 0xbfe8ff, 14); }, 0.09],
      ['casings', (F) => { for (const x of [-0.8, 0.8]) { F.casing([x, -0.2, 0], [0.2, 0.7, 0], 'brass'); F.casing([x + 0.2, -0.2, 0], [0.2, 0.7, 0], 'shell'); } }, 0.12],
      ['blood', (F) => { for (const x of [-0.8, 0.8]) F.blood([x, 0, 0], [0.4, 0.1, 0], 0.9); }, 0.1],
    ];
    const cols = 4, rows = Math.ceil(list.length / cols), cw = Math.floor(W / cols), ch = Math.floor(H / rows);
    // (a renderer the size of one cell, each cell copied out: points are sized by the whole canvas, not by a viewport in it)
    renderer.setSize(cw, ch, false);
    const said = [];
    list.forEach(([label, make, t], i) => {
      const scene = new THREE.Scene();
      const wall = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), new THREE.MeshBasicMaterial({ map: tex }));
      wall.position.set(0, 0, -1.6);
      scene.add(wall, new THREE.AmbientLight(0xffffff, 1.4));
      const F = new X.Arsenal({ link: { send() {} }, player: { pos: [0, 0, 0] }, entities: { map: new Map() }, audio: null, settings: {} });
      F.init(scene);
      try { make(F); for (let k = 0; k < 4; k++) F.update(t / 4); } catch (e) { said.push(label + ': ' + e); }
      const cam = new THREE.PerspectiveCamera(40, cw / ch, 0.05, 50);
      cam.position.set(0, 0, 3.1);
      const x = (i % cols) * cw, y = Math.floor(i / cols) * ch;
      renderer.render(scene, cam);
      sheet.drawImage(renderer.domElement, x, y);
      const lab = document.createElement('div');
      lab.style.cssText = `position:absolute;left:${x + 6}px;top:${y + 4}px;font:12px monospace;color:#fff;background:rgba(0,0,0,.6);padding:1px 4px`;
      lab.textContent = label;
      document.body.appendChild(lab);
    });
    return { n: list.length, said };
  }, { W, H });
  await sleep(200);
  const file = path.join(out, 'fx.png');
  await page.screenshot({ path: file });
  console.log('wrote', file, JSON.stringify(n));
  if (errors.length) console.log('browser messages:\n  ' + [...new Set(errors)].slice(0, 12).join('\n  '));
  await browser.close();
  const gone = new Promise((r) => { srv.once('exit', r); setTimeout(r, 8000); });
  stop();
  await gone;
  fs.rmSync(data, { recursive: true, force: true, maxRetries: 8, retryDelay: 250 });
  process.exit(0);
}
main().catch((e) => { console.error(e); process.exit(1); });

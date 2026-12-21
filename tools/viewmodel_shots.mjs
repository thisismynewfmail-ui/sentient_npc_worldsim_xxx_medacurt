// The first-person weapon (web/js/weapons/viewmodel.js) on its own, for checking how each kind of sight looks from the
// hip and aimed down: iron sights looked over, a red dot, a holographic ring, a crystal, the Hollow's eye seen through
// (the optic out of the way, its reticle drawn), a scope's full picture - and where the hands sit.
//
//   node tools/viewmodel_shots.mjs [--port 8796] [--out <dir>]
import { spawn, execFileSync } from 'node:child_process';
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
const port = +(args.port || 8796);
const data = fs.mkdtempSync(path.join(os.tmpdir(), 'vm-shots-'));
const out = path.resolve(args.out || path.join(ROOT, '.shots', 'arsenal'));
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// one weapon per kind of sight, from the server's own generator (the first seed that rolls that sight)
const py = `
import json, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.items import weapongen as WG
want = [("rifle", "meridian", "scope"), ("rifle", "meridian", "dot"), ("smg", "neon", "holo"), ("sniper", "relic", "crystal"),
        ("pistol", "hollow", "eye"), ("shotgun", "oldworld", "iron"), ("revolver", "oldworld", "iron"), ("sniper", "foundry", "scope")]
out = []
for a, f, sg in want:
    for seed in range(1, 6000):
        w = WG.generate(seed=seed, faction=f, archetype=a, rarity=2, tech=0.95)["w"]
        if (w.get("pt") or {}).get("sgt") == sg:
            out.append(w)
            break
print(json.dumps(out))
`;
const specs = JSON.parse(execFileSync('python3', ['-c', py], { encoding: 'utf8' }));

async function main() {
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  for (let i = 0; i < 100; i++) { try { await (await fetch(base + '/api/state')).json(); break; } catch (e) { await sleep(200); } }
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const W = 1280, H = 720;
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e) + '\n' + (e.stack || '')));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });
  // a stage: the page cleared, the viewmodel scene alone in front of a plain backdrop, with the stylesheet kept
  await page.evaluate(async ({ W, H }) => {
    const THREE = await import('three');
    const VM = await import('/js/weapons/viewmodel.js');
    for (const el of [...document.body.children]) if (el.tagName !== 'LINK' && el.tagName !== 'STYLE') el.remove();
    document.body.style.margin = '0';
    const canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    canvas.style.cssText = 'position:absolute;left:0;top:0';
    document.body.appendChild(canvas);
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const scene = new THREE.Scene();
    // a backdrop to aim at: sky, a far wall of stripes, the ground
    const bg = document.createElement('canvas'); bg.width = 64; bg.height = 64;
    const g2 = bg.getContext('2d');
    g2.fillStyle = '#8fb6d8'; g2.fillRect(0, 0, 64, 40);
    g2.fillStyle = '#c9b27f'; g2.fillRect(0, 40, 64, 24);
    for (let x = 0; x < 64; x += 8) { g2.fillStyle = x % 16 ? '#a46c4a' : '#d9d2c2'; g2.fillRect(x, 26, 8, 14); }
    scene.background = new THREE.CanvasTexture(bg);
    scene.background.magFilter = THREE.NearestFilter;
    scene.add(new THREE.AmbientLight(0xffffff, 0.75));
    const dl = new THREE.DirectionalLight(0xffffff, 0.6); dl.position.set(-1, 2, 1); scene.add(dl);
    const root = new THREE.Group();
    scene.add(root);
    const cam = new THREE.PerspectiveCamera(70, W / H, 0.01, 10);
    const stub = { starTex: null, glowTex: null };
    const vm = new VM.WeaponViewmodel(root, stub);
    window.__vm = { THREE, renderer, scene, cam, vm };
  }, { W, H });
  const sheets = [];
  for (const spec of specs) {
    for (const ads of [false, true]) {
      await page.evaluate(({ spec, ads }) => {
        const { renderer, scene, cam, vm } = window.__vm;
        vm.set({ k: 'wpn_' + spec.a, w: spec, ld: 10 });
        for (let i = 0; i < 90; i++) vm.update({ dt: 1 / 60, moving: false, sprint: false, crouch: false, ads, drawn: true, lookDX: 0, lookDY: 0, bobPhase: 0, pitch: 0 });
        renderer.render(scene, cam);
      }, { spec, ads });
      await sleep(150);
      const f = path.join(out, `vm_${spec.a}_${spec.pt.sgt}_${ads ? 'ads' : 'hip'}.png`);
      await page.screenshot({ path: f });
      sheets.push(f);
      console.log('wrote', f, '-', spec.nm);
    }
  }
  // the Shock Stick, mid-jab, its current crackling between the prongs and leaping ahead
  const shock = JSON.parse(execFileSync('python3', ['-c', `
import json, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.items import weapongen as WG
print(json.dumps(WG.make_shock_stick()["w"]))
`], { encoding: 'utf8' }));
  await page.evaluate(async ({ spec }) => {
    const { renderer, scene, cam, vm, THREE } = window.__vm;
    const glow = document.createElement('canvas'); glow.width = glow.height = 32;
    const g = glow.getContext('2d'); const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 32);
    vm.arsenal.glowTex = new THREE.CanvasTexture(glow);
    vm.set({ k: 'wpn_shockstick', w: spec, ld: 24 });
    for (let i = 0; i < 40; i++) vm.update({ dt: 1 / 60, moving: false, sprint: false, crouch: false, ads: false, drawn: true, lookDX: 0, lookDY: 0, bobPhase: 0, pitch: 0 });
    vm.prod(true);
    for (let i = 0; i < 9; i++) vm.update({ dt: 1 / 60, moving: false, sprint: false, crouch: false, ads: false, drawn: true, lookDX: 0, lookDY: 0, bobPhase: 0, pitch: 0 });
    renderer.render(scene, cam);
  }, { spec: shock });
  await sleep(150);
  await page.screenshot({ path: path.join(out, 'vm_shockstick_jab.png') });
  console.log('wrote', path.join(out, 'vm_shockstick_jab.png'));
  if (errors.length) console.log('browser messages:\n  ' + [...new Set(errors)].slice(0, 20).join('\n  '));
  await browser.close();
  // (the server saves as it goes down: its folder is taken away once it has)
  const gone = new Promise((r) => { srv.once('exit', r); setTimeout(r, 15000); });
  stop();
  await gone;
  fs.rmSync(data, { recursive: true, force: true, maxRetries: 8, retryDelay: 250 });
  process.exit(0);
}
main().catch((e) => { console.error(e); process.exit(1); });

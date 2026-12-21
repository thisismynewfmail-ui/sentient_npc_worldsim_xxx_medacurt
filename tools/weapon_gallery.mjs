// A picture of the procedural arsenal: every maker's take on its archetypes, as the browser builds them from the
// server's generated specs (sentient/items/weapongen.py -> web/js/weapons/wmodel.js), side by side with their
// inventory icons (wicon.js) - for comparing with weapon_concept_images/.
//
//   node tools/weapon_gallery.mjs [--port 8797] [--out <dir>] [--set makers|random|shock] [--seed N]
//
// Starts the server (menu only), opens the client in headless Chromium, draws the weapons three-quarter from the side
// (the concept art's view) on the concept art's backdrop, and saves gallery_*.png; reports browser errors.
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
const port = +(args.port || 8797);
const data = fs.mkdtempSync(path.join(os.tmpdir(), 'wgallery-'));
const out = path.resolve(args.out || path.join(ROOT, '.shots', 'weapons'));
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const set = args.set || 'makers';
const seed = +(args.seed || 7);

// the specs, from the server's own generator
const py = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.items import weapongen as WG
set_, seed = ${JSON.stringify(set)}, ${seed}
rng = random.Random(seed)
out = []
if set_ == 'makers':
    for fk, F in WG.FACTIONS.items():
        for ak in F['arch']:
            out.append(WG.generate(seed=rng.getrandbits(32), faction=fk, archetype=ak, tech=0.95, rarity=rng.choice([0, 1, 2, 3]))['w'])
elif set_ == 'shock':
    out.append(WG.make_shock_stick()['w'])
    for fk in ('foundry', 'meridian', 'neon', 'scrap', 'proto', 'hollow'):
        out.append(WG.generate(seed=rng.getrandbits(32), faction=fk, archetype='shockstick', tech=0.95)['w'])
else:
    for i in range(48):
        out.append(WG.generate(seed=rng.getrandbits(32), tech=rng.random(), culture=rng.choice(['ashen', 'iron', 'meridian', 'neo', 'elder', 'hearth']))['w'])
print(json.dumps(out))
`;
const specs = JSON.parse(execFileSync('python3', ['-c', py], { maxBuffer: 64 << 20 }).toString());

async function main() {
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  for (let i = 0; i < 100; i++) { try { await (await fetch(base + '/api/state')).json(); break; } catch (e) { await sleep(200); } }
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const W = 1800, H = 1100;
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });
  const cols = 6, rows = 4, per = cols * rows;
  for (let pg = 0; pg * per < specs.length; pg++) {
    const chunk = specs.slice(pg * per, pg * per + per);
    await page.evaluate(async ({ chunk, cols, rows, W, H }) => {
      const THREE = await import('three');
      const M = await import('/js/weapons/wmodel.js');
      const I = await import('/js/weapons/wicon.js');
      document.body.innerHTML = '';
      document.body.style.margin = '0';
      document.body.style.background = '#40424a';
      const canvas = document.createElement('canvas');
      canvas.width = W; canvas.height = H;
      canvas.style.cssText = 'position:absolute;left:0;top:0';
      document.body.appendChild(canvas);
      const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
      renderer.setScissorTest(true);
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      const cw = Math.floor(W / cols), ch = Math.floor(H / rows);
      for (let i = 0; i < chunk.length; i++) {
        const spec = chunk[i];
        const cx = (i % cols) * cw, cy = Math.floor(i / cols) * ch;
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x3c3f48);
        scene.add(new THREE.AmbientLight(0xffffff, 1.05));
        const dl = new THREE.DirectionalLight(0xffffff, 1.35); dl.position.set(-0.4, 1.4, 1.2); scene.add(dl);
        const w = M.buildWeapon(spec);
        scene.add(w.group);
        const bb = w.asset.bbox;
        const len = Math.max(bb.max.x - bb.min.x, (bb.max.y - bb.min.y) * 1.6);
        const cam = new THREE.PerspectiveCamera(22, cw / ch, 1, 4000);
        const mid = new THREE.Vector3((bb.min.x + bb.max.x) / 2, (bb.min.y + bb.max.y) / 2, 0);
        const dist = len * 2.9;
        cam.position.set(mid.x + dist * 0.22, mid.y + dist * 0.2, dist * 0.95);
        cam.lookAt(mid);
        renderer.setViewport(cx, H - cy - ch, cw, ch);
        renderer.setScissor(cx, H - cy - ch, cw, ch);
        renderer.render(scene, cam);
        w.dispose();
        const lab = document.createElement('div');
        lab.style.cssText = `position:absolute;left:${cx + 6}px;top:${cy + 4}px;font:11px monospace;color:${['#ddd', '#7f7', '#8af', '#c9f', '#fb5'][spec.r]};text-shadow:0 1px 0 #000`;
        lab.textContent = `${spec.f}/${spec.a} ${spec.pk} ${spec.pat}  ${spec.nm}`;
        document.body.appendChild(lab);
        const img = document.createElement('img');
        img.src = I.weaponIcon(spec);
        img.style.cssText = `position:absolute;left:${cx + cw - 70}px;top:${cy + ch - 70}px;width:64px;height:64px;image-rendering:pixelated;background:#2a2c33;border:1px solid #555`;
        document.body.appendChild(img);
      }
    }, { chunk, cols, rows, W, H });
    await sleep(400);
    const file = path.join(out, `gallery_${set}_${pg + 1}.png`);
    await page.screenshot({ path: file });
    console.log('wrote', file);
  }
  if (errors.length) console.log('browser errors:\n' + errors.slice(0, 20).join('\n'));
  await browser.close();
  stop();
  process.exit(0);
}
main().catch((e) => { console.error(e); process.exit(1); });

// A picture of the procedural arsenal: every maker's take on its archetypes, as the browser builds them from the
// server's generated specs (sentient/items/weapongen.py -> web/js/weapons/wmodel.js), side by side with their
// inventory icons (wicon.js) - for comparing with weapon_concept_images/.
//
//   node tools/weapon_gallery.mjs [--port 8797] [--out <dir>] [--set makers|random|shock|concept|fittings] [--seed N]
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
CONCEPT = [
    ("concept_blunderbust_00.png", "scrap", "blunderbuss", "scrap_bare", {}),
    ("concept_experiment_00.png", "proto", "projector", "proto_teal", {}),
    ("concept_minigun_00.png", "foundry", "minigun", "foundry_copper", {}),
    ("concept_pistol_alien_00.png", "hollow", "raygun", "hollow_crimson", {}),
    ("concept_pistol_scrap_00.png", "scrap", "pistol", "scrap_rust", {}),
    ("concept_pistol_scrap_01.png", "scrap", "pistol", "scrap_bare", {}),
    ("concept_railgun_alien_00.png", "hollow", "railgun", "hollow_teal", {}),
    ("concept_rifle_00.png", "oldworld", "rifle", "old_walnut_iron", {}),
    ("concept_rifle_01.png", "foundry", "rifle", "foundry_copper", {"sgt": "scope"}),
    ("concept_rifle_scrap_00.png", "scrap", "rifle", "scrap_molten", {}),
    ("concept_shotgun_scrap_00.png", "scrap", "shotgun", "scrap_copper_plum", {"sgt": "scope"}),
    ("concept_sniper_alien_00.png", "hollow", "sniper", "hollow_magenta", {}),
    ("concept_spear_scrap_00.png", "scrap", "spear", "scrap_bare", {}),
    ("concept_special_shotgun_00.png", "oldworld", "shotgun", "old_black_brass", {}),
    ("concept_steampunk_00.png", "foundry", "smg", "foundry_copper", {}),
    ("concept_tomygun_00.png", "foundry", "smg", "old_walnut_iron", {}),
]
rng = random.Random(seed)
out = []
if set_ == 'makers':
    for fk, F in WG.FACTIONS.items():
        for ak in F['arch']:
            out.append(WG.generate(seed=rng.getrandbits(32), faction=fk, archetype=ak, tech=0.95, rarity=rng.choice([0, 1, 2, 3]))['w'])
elif set_ == 'concept':
    # each concept image beside its nearest look-alike: (image, maker, archetype, palette, parts forced)
    for img, fk, ak, pk, pt in CONCEPT:
        best = None
        for i in range(400):
            w = WG.generate(seed=rng.getrandbits(32), faction=fk, archetype=ak, tech=0.95, rarity=2, palette=pk)['w']
            score = sum(1 for k, v in (pt or {}).items() if (w.get('pt') or {}).get(k) == v)
            if best is None or score > best[0]:
                best = (score, w)
            if score == len(pt or {}):
                break
        w = best[1]
        w['_img'] = img
        out.append(w)
elif set_ == 'fittings':
    # one weapon for every part and every extra there is, on as many different archetypes as come up: how each is fitted
    want, guns = {}, [a for a, d in WG.ARCH.items() if d['kind'] != 'melee']
    for slot, vals in WG.PARTS.items():
        for v in vals:
            if v != 'none':
                want[(slot, v)] = None
    for i in range(6000):
        w = WG.generate(seed=rng.getrandbits(32), faction=rng.choice(list(WG.FACTIONS)), archetype=rng.choice(guns), tech=0.95)['w']
        pt = w.get('pt') or {}
        for key in [(k, v) for k, v in pt.items() if k != 'x' and k != 'bdy'] + [('x', e) for e in pt.get('x') or []]:
            if want.get(key, 0) is None or (key[0] == 'x' and key not in want):
                want[key] = 1
                out.append(dict(w, _lab='%s: %s' % key))
                break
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
  if (set === 'concept') {
    const imgs = {};
    for (const sp of specs) imgs[sp._img] = 'data:image/png;base64,' + fs.readFileSync(path.join(ROOT, 'weapon_concept_images', sp._img)).toString('base64');
    const per = 8;
    for (let pg = 0; pg * per < specs.length; pg++) {
      const chunk = specs.slice(pg * per, pg * per + per);
      const prof = await page.evaluate(async ({ chunk, imgs, W, H }) => {
        const THREE = await import('three');
        const M = await import('/js/weapons/wmodel.js');
        const profiles = [];
        document.body.innerHTML = '';
        document.body.style.margin = '0';
        document.body.style.background = '#2c2e34';
        const canvas = document.createElement('canvas');
        canvas.width = W; canvas.height = H;
        canvas.style.cssText = 'position:absolute;left:0;top:0';
        document.body.appendChild(canvas);
        const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, alpha: true });
        renderer.setScissorTest(true);
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        const cw = Math.floor(W / 4), ch = Math.floor(H / 4);
        for (let i = 0; i < chunk.length; i++) {
          const spec = chunk[i];
          const col = (i % 2) * 2, row = Math.floor(i / 2);
          const ix = col * cw, rx = (col + 1) * cw, cy = row * ch;
          const im = document.createElement('img');
          im.src = imgs[spec._img];
          im.style.cssText = `position:absolute;left:${ix + 6}px;top:${cy + 16}px;max-width:${cw - 12}px;max-height:${ch - 22}px;image-rendering:pixelated`;
          document.body.appendChild(im);
          const scene = new THREE.Scene();
          scene.background = new THREE.Color(0x2c2e34);
          scene.add(new THREE.AmbientLight(0xffffff, 1.05));
          const dl = new THREE.DirectionalLight(0xffffff, 1.35); dl.position.set(-0.4, 1.4, 1.2); scene.add(dl);
          const w = M.buildWeapon(spec);
          scene.add(w.group);
          const bb = w.asset.bbox;
          const len = Math.max(bb.max.x - bb.min.x, (bb.max.y - bb.min.y) * 2.2);
          const cam = new THREE.PerspectiveCamera(20, cw / ch, 1, 4000);
          const mid = new THREE.Vector3((bb.min.x + bb.max.x) / 2, (bb.min.y + bb.max.y) / 2, 0);
          const dist = len * 2.05;
          cam.position.set(mid.x + dist * 0.12, mid.y + dist * 0.16, dist * 0.98);
          cam.lookAt(mid);
          renderer.setViewport(rx, H - cy - ch, cw, ch);
          renderer.setScissor(rx, H - cy - ch, cw, ch);
          renderer.render(scene, cam);
          // the silhouette from the side, as for the concept images: length over height, and the height at ten stations
          {
            const bx = w.asset.boxes;
            let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
            for (const b of bx) { x0 = Math.min(x0, b.a[0]); x1 = Math.max(x1, b.b[0]); y0 = Math.min(y0, b.a[1]); y1 = Math.max(y1, b.b[1]); }
            const L = x1 - x0, st = [];
            for (let k = 0; k < 10; k++) {
              const x = x0 + (k + 0.5) * L / 10;
              let lo = Infinity, hi = -Infinity;
              for (const b of bx) if (b.a[0] <= x && b.b[0] >= x) { lo = Math.min(lo, b.a[1]); hi = Math.max(hi, b.b[1]); }
              st.push(hi > lo ? +((hi - lo) / L).toFixed(2) : 0);
            }
            profiles.push(`${spec._img.padEnd(34)} L:H ${(L / (y1 - y0)).toFixed(2)}  profile [${st.join(', ')}]  (L ${L.toFixed(0)})`);
          }
          w.dispose();
          const lab = document.createElement('div');
          lab.style.cssText = `position:absolute;left:${ix + 6}px;top:${cy + 2}px;font:11px monospace;color:#ddd;text-shadow:0 1px 0 #000`;
          lab.textContent = `${spec._img.replace('.png', '')}  ->  ${spec.f}/${spec.a} ${spec.pk} ${spec.pat}`;
          document.body.appendChild(lab);
        }
        return profiles;
      }, { chunk, imgs, W, H });
      for (const l of prof) console.log('  ours: ' + l);
      await sleep(600);
      const file = path.join(out, `gallery_concept_${pg + 1}.png`);
      await page.screenshot({ path: file });
      console.log('wrote', file);
    }
    if (errors.length) console.log('browser errors:\n' + errors.slice(0, 20).join('\n'));
    await browser.close();
    stop();
    process.exit(0);
  }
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
        lab.textContent = `${spec._lab ? '[' + spec._lab + ']  ' : ''}${spec.f}/${spec.a} ${spec.pk} ${spec.pat}  ${spec.nm}`;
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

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
# (picture, maker, archetype, palette, the parts it shows)
CONCEPT = [
    ("concept_rifle_00.png", "meridian", "rifle", "meridian_service", dict(bar="std", mz="suppressor", mag="box", stk="skeletal", sgt="iron", grp="wood", und="bayonet")),
    ("concept_rifle_01.png", "foundry", "rifle", "foundry_copper", dict(bar="finned", mz="brake", mag="box", stk="wood", sgt="scope", grp="std", und="bayonet")),
    ("concept_rifle_scrap_00.png", "scrap", "rifle", "scrap_molten", dict(bar="std", mz="none", mag="drum", stk="wood", sgt="iron", grp="wood", und="bayonet")),
    ("concept_shotgun_scrap_00.png", "scrap", "shotgun", "scrap_copper_iron", dict(bar="vented", mz="brake", mag="tube", stk="wood", sgt="scope", grp="wood", und="none")),
    ("concept_tomygun_00.png", "foundry", "smg", "foundry_blued", dict(bar="std", mz="comp", mag="drum", stk="wood", sgt="iron", grp="wood", und="none")),
    ("concept_steampunk_00.png", "foundry", "smg", "foundry_copper", dict(bar="std", mz="none", mag="box", stk="wood", sgt="none", grp="wood", und="none")),
    ("concept_blunderbust_00.png", "oldworld", "blunderbuss", "old_walnut_iron", dict(bar="std", mz="flare", mag="none", stk="wood", sgt="none", grp="wood", und="none")),
    ("concept_special_shotgun_00.png", "oldworld", "shotgun", "old_black_brass", dict(bar="twin", mz="none", mag="none", stk="wood", sgt="iron", grp="wood", und="none")),
    ("concept_pistol_scrap_00.png", "scrap", "pistol", "scrap_rust", dict(bar="std", mz="suppressor", mag="box", stk="none", sgt="iron", grp="std", und="none")),
    ("concept_pistol_scrap_01.png", "scrap", "pistol", "scrap_bare", dict(bar="std", mz="suppressor", mag="box", stk="none", sgt="none", grp="wood", und="none")),
    ("concept_pistol_alien_00.png", "hollow", "raygun", "hollow_crimson", dict(bar="std", mz="none", mag="none", stk="none", sgt="none", grp="std", und="none", x=["antenna", "stripes"])),
    ("concept_sniper_alien_00.png", "hollow", "sniper", "hollow_magenta", dict(bar="long", mz="brake", mag="long", stk="chitin", sgt="none", grp="std", und="blade")),
    ("concept_railgun_alien_00.png", "hollow", "railgun", "hollow_teal", dict(bar="std", mz="none", mag="cell", stk="skeletal", sgt="none", grp="std", und="none")),
    ("concept_minigun_00.png", "foundry", "minigun", "foundry_copper", dict(bar="std", mz="none", mag="drum", stk="none", sgt="none", grp="std", und="none")),
    ("concept_experiment_00.png", "proto", "projector", "proto_teal", dict(bar="coil", mz="coil_tip", mag="canister", stk="none", sgt="none", grp="std", und="none")),
    ("concept_spear_scrap_00.png", "scrap", "spear", "scrap_bare", {}),
]
rng = random.Random(seed)
out = []
if set_ == 'makers':
    for fk, F in WG.FACTIONS.items():
        for ak in F['arch']:
            out.append(WG.generate(seed=rng.getrandbits(32), faction=fk, archetype=ak, tech=0.95, rarity=rng.choice([0, 1, 2, 3]))['w'])
elif set_ == 'concept':
    # each concept image beside the weapon it shows, as its maker builds it
    for img, fk, ak, pk, pt in CONCEPT:
        w = WG.generate(seed=rng.getrandbits(32), faction=fk, archetype=ak, tech=0.95, rarity=2, palette=pk)['w']
        w['pt'].update(dict({'bdy': 0, 'hd': 0, 'x': []}, **pt))
        w['pat'] = 'molten' if pk == 'scrap_molten' else 'plain'
        w['wr'], w['id'], w['_img'] = 0.35, w['id'] + '_c', img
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

// the camera of the concept pictures: a little ahead of a weapon's side (yaw) and above it (pitch), as close as it all fits
function aim(THREE, bb, aspect, yaw, pitch, fov = 24) {
  const cam = new THREE.PerspectiveCamera(fov, aspect, 1, 8000), dir = new THREE.Vector3(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
  const P = [], v = new THREE.Vector3(), mid = bb.getCenter(new THREE.Vector3());
  for (const x of [bb.min.x, bb.max.x]) for (const y of [bb.min.y, bb.max.y]) for (const z of [bb.min.z, bb.max.z]) P.push([x, y, z]);
  let dist = 40;
  for (let k = 0; k < 60; k++) {
    let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
    cam.position.copy(mid).addScaledVector(dir, dist); cam.lookAt(mid); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    for (const p of P) { v.set(...p).project(cam); x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y); }
    // (centred on what is seen of it)
    const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), up = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1), h = Math.tan(fov * Math.PI / 360) * dist;
    mid.addScaledVector(right, (x0 + x1) / 2 * h * aspect).addScaledVector(up, (y0 + y1) / 2 * h);
    const fit = Math.max((x1 - x0) / 2, (y1 - y0) / 2) / 0.92;
    if (Math.abs(fit - 1) < 0.004 && Math.abs(x0 + x1) < 0.01) break;
    dist *= Math.min(1.5, Math.max(0.6, fit));
  }
  cam.position.copy(mid).addScaledVector(dir, dist); cam.lookAt(mid);
  return cam;
}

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
    const per = 4;
    for (let pg = 0; pg * per < specs.length; pg++) {
      const chunk = specs.slice(pg * per, pg * per + per);
      const prof = await page.evaluate(async ({ chunk, imgs, W, H, AIM }) => {
        const THREE = await import('three');
        const aim = new Function('return ' + AIM)();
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
        const cw = Math.floor(W / 2), ch = Math.floor(H / 4);
        for (let i = 0; i < chunk.length; i++) {
          const spec = chunk[i];
          const col = 0, row = i;
          const ix = col * cw, rx = (col + 1) * cw, cy = row * ch;
          const im = document.createElement('img');
          im.src = imgs[spec._img];
          im.style.cssText = `position:absolute;left:${ix + 6}px;top:${cy + 16}px;max-width:${cw - 12}px;max-height:${ch - 22}px;image-rendering:pixelated`;
          document.body.appendChild(im);
          const scene = new THREE.Scene();
          scene.background = new THREE.Color(0x2c2e34);
          scene.add(new THREE.AmbientLight(0xffffff, 2.5));             // (light of pi shows a texel as it was painted)
          const dl = new THREE.DirectionalLight(0xffffff, 0.9); dl.position.set(-0.4, 1.4, 1.2); scene.add(dl);
          const w = M.buildWeapon(spec);
          scene.add(w.group);
          const bb = w.asset.bbox;
          const cam = aim(THREE, bb, cw / ch, 0.36, 0.17);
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
      }, { chunk, imgs, W, H, AIM: aim.toString() });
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
    await page.evaluate(async ({ chunk, cols, rows, W, H, AIM }) => {
      const THREE = await import('three');
      const aim = new Function('return ' + AIM)();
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
        scene.add(new THREE.AmbientLight(0xffffff, 2.5));
        const dl = new THREE.DirectionalLight(0xffffff, 0.9); dl.position.set(-0.4, 1.4, 1.2); scene.add(dl);
        const w = M.buildWeapon(spec);
        scene.add(w.group);
        const bb = w.asset.bbox;
        const cam = aim(THREE, bb, cw / ch, 0.36, 0.17);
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
    }, { chunk, cols, rows, W, H, AIM: aim.toString() });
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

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
# (picture, maker, archetype, palette, the parts it shows; where each was seen from: CAMS below)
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
        w['wr'], w['sz'], w['id'], w['_img'] = 0.35, 1.0, w['id'] + '_c', img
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

// where each concept picture was taken from, found by matching the straight edges in it: its size, the way it looks (yaw, pitch), its focal
// length and the place its axis meets it (its own pixels), where the eye stands (the models' units, the grip at the origin)
const CAMS = {
  rifle: [876, 232, 0.4858, 0.0013, 1084.6, 457.9, 20.7, [102.10, 18.42, 113.95]],
  rifle_01: [959, 292, 0.7159, 0.0186, 1153.8, 112.6, 89.7, [90.54, 20.48, 123.33]],
  rifle_scrap: [838, 191, 0.3988, 0.0205, 1080.0, 414.8, 41.0, [85.97, 15.04, 126.57]],
  shotgun_scrap: [897, 249, 0.7858, 0.0002, 1094.3, 86.3, 13.7, [101.11, 20.87, 122.71]],
  tomygun: [764, 258, 0.6011, 0.0218, 1080.2, 205.3, 8.9, [77.89, 21.11, 113.91]],
  steampunk: [593, 256, 0.5204, 0.0032, 1082.7, 271.4, 28.9, [99.59, 20.93, 143.90]],
  blunderbust: [580, 216, 0.5265, 0.0106, 1080.6, 284.2, -8.5, [87.05, 21.02, 118.45]],
  special_shotgun: [513, 146, 0.5245, 0.0049, 1079.4, 417.1, -226.5, [116.86, 44.03, 120.70]],
  pistol_scrap: [497, 208, 0.3461, 0.0353, 1080.5, 348.5, 4.5, [77.98, 22.08, 113.85]],
  pistol_scrap_01: [532, 238, 0.2172, 0.0017, 1080.4, 478.7, -1.5, [75.07, 18.73, 119.36]],
  pistol_alien: [573, 344, 0.5566, 0.0143, 1067.8, 229.6, -4.0, [73.17, 31.03, 98.87]],
  sniper_alien: [799, 247, 0.7534, 0.0083, 1088.7, 37.0, 26.4, [102.82, 14.70, 137.88]],
  railgun_alien: [605, 229, 0.5787, 0.2055, 1103.3, 285.6, 152.1, [99.58, 27.84, 114.84]],
  minigun: [457, 303, 0.8471, 0.0709, 1087.3, 141.0, 15.8, [128.43, 12.00, 91.92]],
  experiment: [451, 297, 0.8148, 0.1330, 1071.3, 245.8, 55.0, [106.82, 48.03, 94.59]],
  spear_scrap: [638, 327, 0.8105, 0.0286, 1081.2, 402.2, -105.4, [157.12, 34.88, 97.21]],
};

// a three-quarter view like the concept pictures': a little ahead of a weapon's side (yaw) and above it (pitch), as close as it all fits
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
      const chunk = specs.slice(pg * per, pg * per + per).map((w) => ({ ...w, _cam: CAMS[w._img.replace('concept_', '').replace('_00.png', '').replace('.png', '')] }));
      const said = await page.evaluate(async ({ chunk, imgs, W, H }) => {
        const THREE = await import('three');
        const M = await import('/js/weapons/wmodel.js');
        const lines = [];
        document.body.innerHTML = '';
        document.body.style.cssText = 'margin:0;background:#2c2e34';
        const page = document.createElement('canvas');
        page.width = W; page.height = H; page.style.cssText = 'position:absolute;left:0;top:0';
        document.body.appendChild(page);
        const g = page.getContext('2d');
        g.imageSmoothingEnabled = false; g.font = '11px monospace';
        const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, alpha: true });
        renderer.setPixelRatio(1); renderer.setClearColor(0, 0); renderer.outputColorSpace = THREE.SRGBColorSpace;
        const cw = Math.floor(W / 2), ch = Math.floor(H / 4);
        for (let i = 0; i < chunk.length; i++) {
          // the picture on the left; on the right ours, seen from the same place through the same lens, nothing but its own paint on it
          const spec = chunk[i], [w, h, yaw, pitch, F, cx, cy, eye] = spec._cam, y0 = i * ch + 16;
          const im = new Image();
          im.src = imgs[spec._img]; await im.decode();
          const k = Math.min((cw - 24) / w, (ch - 24) / h), pw = Math.round(w * k), ph = Math.round(h * k), m = 12;
          const scene = new THREE.Scene();
          scene.add(new THREE.AmbientLight(0xffffff, Math.PI));             // (light of pi shows a texel as it was painted)
          const model = M.buildWeapon(spec);
          scene.add(model.group);
          const cam = new THREE.PerspectiveCamera(), n = 10, u = (px) => (px - cx) / F * n, v = (py) => (cy - py) / F * n;
          cam.position.set(...eye); cam.rotation.set(-pitch, yaw, 0, 'YXZ'); cam.updateMatrixWorld(true);
          cam.projectionMatrix.makePerspective(u(-m / k), u(w + m / k), v(-m / k), v(h + m / k), n, 2000);
          cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
          renderer.setSize(pw + m * 2, ph + m * 2); renderer.render(scene, cam);
          g.drawImage(im, m, y0, pw, ph); g.drawImage(renderer.domElement, cw, y0 - m);
          // how much of the two outlines they share, and the colour of each as a whole
          const a = document.createElement('canvas'); a.width = pw + m * 2; a.height = ph + m * 2;
          const A = a.getContext('2d', { willReadFrequently: true }); A.imageSmoothingEnabled = false; A.drawImage(im, m, m, pw, ph);
          const P = A.getImageData(0, 0, a.width, a.height).data; A.clearRect(0, 0, a.width, a.height); A.drawImage(renderer.domElement, 0, 0);
          const Q = A.getImageData(0, 0, a.width, a.height).data, sum = [0, 0, 0, 0, 0, 0]; let both = 0, any = 0;
          for (let q = 0; q < P.length; q += 4) { const x = P[q + 3] > 127, y = Q[q + 3] > 127; if (x || y) any++; if (x && y) { both++; for (let c = 0; c < 3; c++) { sum[c] += P[q + c]; sum[c + 3] += Q[q + c]; } } }
          const hex = (c) => '#' + c.map((t) => Math.round(t / both).toString(16).padStart(2, '0')).join('');
          const line = `${spec._img.replace('.png', '')}  ->  ${spec.f}/${spec.a} ${spec.pk} ${spec.pat}   overlap ${(both / any).toFixed(3)}   picture ${hex(sum.slice(0, 3))} ours ${hex(sum.slice(3))}`;
          g.fillStyle = '#ddd'; g.fillText(line, 8, y0 - 5); lines.push(line);
          model.dispose();
        }
        renderer.dispose();
        return lines;
      }, { chunk, imgs, W, H });
      for (const l of said) console.log('  ' + l);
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

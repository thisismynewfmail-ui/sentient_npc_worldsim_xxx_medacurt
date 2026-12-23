// The first-person weapon (web/js/weapons/viewmodel.js) on its own, for checking how each kind of sight looks from the
// hip and aimed down: iron sights looked over, a red dot, a holographic ring, a crystal, the Hollow's eye seen through
// (the optic out of the way, its reticle drawn), a scope's full picture - and where the hands sit.
//
// With --set strip instead: every archetype's animations as strips of frames (at rest, firing or striking, reloading -
// each kind of feed its own way), and a sheet of icons: every weapon, every ammunition, every component.
//
// With --set rest: the weapons of weapon_concept_images/ and one of every other archetype, each at rest in your hands, twelve to a page.
//
//   node tools/viewmodel_shots.mjs [--set sights|strip|rest] [--one <archetype>] [--port 8796] [--out <dir>]
// (--one, with strip: one archetype close up, eight frames of its shot or blow and eight of its reload; with rest: only that archetype)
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
sys.path[:0] = [${JSON.stringify(ROOT)}, ${JSON.stringify(path.join(ROOT, 'tools'))}]
from sentient.items import weapongen as WG
from concept_specs import concept_specs
want = [("rifle", "meridian", "scope"), ("rifle", "meridian", "dot"), ("smg", "neon", "holo"), ("sniper", "relic", "crystal"),
        ("pistol", "hollow", "eye"), ("shotgun", "oldworld", "iron"), ("revolver", "oldworld", "iron"), ("sniper", "foundry", "scope")]
out = []
for a, f, sg in want:
    for seed in range(1, 6000):
        w = WG.generate(seed=seed, faction=f, archetype=a, rarity=2, tech=0.95)["w"]
        if (w.get("pt") or {}).get("sgt") == sg:
            out.append(w)
            break
set_ = ${JSON.stringify(args.set || 'sights')}
if set_ == "strip":
    out = list(WG.demo_specs().values())
elif set_ == "rest":
    out = concept_specs()
    out += [w for w in WG.demo_specs().values() if w["a"] not in {c["a"] for c in out} or w["a"] == "pistol"]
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
    // (lit as player.js lights it at noon)
    const am = new THREE.AmbientLight(0xffffff, 1), dl = new THREE.DirectionalLight(0xffffff, 1); dl.position.set(-1, 2, 1); scene.add(am, dl);
    am.intensity = 0.88; dl.intensity = 0.63;
    const root = new THREE.Group();
    scene.add(root);
    const cam = new THREE.PerspectiveCamera(70, W / H, 0.01, 10);
    const stub = { starTex: null, glowTex: null };
    const vm = new VM.WeaponViewmodel(root, stub);
    window.__vm = { THREE, renderer, scene, cam, vm };
  }, { W, H });
  if (args.set === 'rest') {
    const list = typeof args.one === 'string' ? specs.filter((x) => x.a === args.one) : specs, cols = list.length < 5 ? 2 : 3, CW = cols < 3 ? 900 : 600, CH = CW * 9 / 16, per = cols < 3 ? 4 : 12;
    await page.setViewportSize({ width: cols * CW, height: Math.ceil(Math.min(per, list.length) / cols) * CH });
    for (let pg = 0; pg * per < list.length; pg++) {
      await page.evaluate(({ chunk, cols, CW, CH }) => {
        const { THREE, scene, cam, vm } = window.__vm;
        for (const el of [...document.body.children]) if (el.tagName !== 'LINK' && el.tagName !== 'STYLE') el.remove();
        const sheet = document.createElement('canvas'); sheet.width = cols * CW; sheet.height = Math.ceil(chunk.length / cols) * CH; sheet.style.cssText = 'position:absolute;left:0;top:0'; document.body.appendChild(sheet);
        const g = sheet.getContext('2d'), R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
        R.outputColorSpace = THREE.SRGBColorSpace; R.setSize(CW, CH, false); cam.aspect = CW / CH; cam.updateProjectionMatrix();
        chunk.forEach((spec, i) => {
          vm.set(null); vm.set({ k: 'wpn_' + spec.a, w: spec, ld: 8 });
          for (let q = 0; q < 90; q++) vm.update({ dt: 1 / 60, moving: false, sprint: false, crouch: false, ads: false, drawn: true, lookDX: 0, lookDY: 0, bobPhase: 0, pitch: 0 });
          R.render(scene, cam); g.drawImage(R.domElement, (i % cols) * CW, Math.floor(i / cols) * CH);
          g.fillStyle = '#000'; g.font = '12px monospace'; g.fillText(`${spec.f} ${spec.a} ${spec.pk}`, (i % cols) * CW + 6, Math.floor(i / cols) * CH + 14);
        });
      }, { chunk: list.slice(pg * per, pg * per + per), cols, CW, CH });
      await sleep(200);
      const f = path.join(out, `vm_rest_${typeof args.one === 'string' ? args.one : pg + 1}.png`);
      await page.screenshot({ path: f });
      console.log('wrote', f);
    }
    if (errors.length) console.log('browser messages:\n  ' + [...new Set(errors)].slice(0, 12).join('\n  '));
    await browser.close(); stop(); process.exit(0);
  }
  if (args.set === 'strip') {
    const one = typeof args.one === 'string' ? args.one : null;
    if (one) specs.splice(0, specs.length, ...specs.filter((x) => x.a === one));
    const COLS = one ? 4 : 8, CW = one ? 448 : 224, CH = one ? 252 : 126, per = one ? 4 : 11;
    await page.setViewportSize({ width: COLS * CW, height: per * CH });
    for (let pg = 0; pg * per < specs.length; pg++) {
      const said = await page.evaluate(({ chunk, COLS, CW, CH, per, one }) => {
        const { THREE, scene, cam, vm } = window.__vm;
        const said = [];
        for (const el of [...document.body.children]) if (el.tagName !== 'LINK' && el.tagName !== 'STYLE') el.remove();
        const canvas = document.createElement('canvas');
        canvas.width = COLS * CW; canvas.height = per * CH;
        canvas.style.cssText = 'position:absolute;left:0;top:0';
        document.body.appendChild(canvas);
        const sheet = canvas.getContext('2d');
        // (a renderer the size of one cell, each cell copied out: points are sized by the whole canvas, not by a viewport in it)
        const R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
        R.outputColorSpace = THREE.SRGBColorSpace;
        R.setSize(CW, CH, false);
        const tex = (() => { const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d'); const q = g.createRadialGradient(16, 16, 0, 16, 16, 16);
          q.addColorStop(0, '#fff'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
        vm.arsenal.glowTex = vm.arsenal.starTex = tex;
        cam.aspect = CW / CH; cam.updateProjectionMatrix();
        const step = (t) => { const n = Math.max(1, Math.round(t * 120)); for (let i = 0; i < n; i++) vm.update({ dt: t / n, moving: false, sprint: false, crouch: false, ads: false, drawn: true, lookDX: 0, lookDY: 0, bobPhase: 0, pitch: 0 }); };
        chunk.forEach((spec, line0) => {
          let line = 0;
          const shoot = (col, label) => {
            const row = one ? line : line0;
            R.render(scene, cam);
            sheet.drawImage(R.domElement, col * CW, row * CH);
            const d = document.createElement('div');
            d.style.cssText = `position:absolute;left:${col * CW + 3}px;top:${row * CH + 2}px;font:10px monospace;color:#fff;background:rgba(0,0,0,.55);padding:0 3px`;
            d.textContent = label;
            document.body.appendChild(d);
          };
          const fresh = () => { vm.set(null); vm.set({ k: 'wpn_' + spec.a, w: spec, ld: 8 }); step(1.2); };
          try {
            if (one) {
              // eight frames of what it does, eight of its reload
              fresh();
              if (spec.a === 'shockstick') vm.prod(true); else if (spec.st.rng) vm.fire({ rec: spec.st.rec, energy: spec.st.skill === 'energy', beam: spec.st.beam, casing: 'brass' }); else vm.swing();
              const d = vm.anim && vm.anim.kind !== 'draw' ? vm.anim.dur : 0.32;
              for (let i = 0; i < 8; i++) { line = i >> 2; step(d * (i ? 1 / 8 : 1 / 16)); shoot(i & 3, `${Math.round((i + 0.5) * 12.5)}% of the act`); }
              if (spec.st.ammo) { fresh(); vm.reload(2.0); for (let i = 0; i < 8; i++) { line = 2 + (i >> 2); step(2 * (i ? 1 / 8 : 1 / 16)); shoot(i & 3, `reload ${Math.round((i + 0.5) * 12.5)}%`); } }
              return;
            }
            fresh(); shoot(0, spec.f + ' ' + spec.a);
            if (spec.a === 'shockstick') { vm.prod(true); step(0.08); shoot(1, 'jab .08'); step(0.12); shoot(2, 'jab .20'); step(0.12); shoot(3, 'jab .32'); }
            else if (spec.st.rng) { const e = { rec: spec.st.rec, energy: spec.st.skill === 'energy', beam: spec.st.beam, casing: spec.a === 'shotgun' ? 'shell' : 'brass' };
              vm.fire(e); step(0.02); shoot(1, 'shot .02'); step(0.05); shoot(2, 'shot .07'); step(0.12); shoot(3, 'shot .19'); }
            else { vm.swing(); const d = vm.anim.dur, k = vm.anim.style; step(d * 0.18); shoot(1, k + ' 18%'); step(d * 0.24); shoot(2, '42%'); step(d * 0.23); shoot(3, '65%'); }
            if (spec.st.rng || spec.a === 'shockstick') {
              fresh();
              vm.reload(2.0);
              const f = vm.anim.feed;
              step(0.4); shoot(4, f + ' 20%'); step(0.36); shoot(5, '38%'); step(0.44); shoot(6, '60%'); step(0.5); shoot(7, '85%');
            } else if (spec.a !== 'whip') { fresh(); vm.swing(); step(vm.anim.dur * 0.3); shoot(4, 'again 30%'); step(vm.anim.dur * 0.25); shoot(5, '55%'); }
            else { fresh(); vm.swing(); let d = vm.anim.dur; step(d * 0.5); shoot(4, 'crack 50%'); step(d * 0.12); shoot(5, '62%'); step(d * 0.13); shoot(6, '75%'); step(d * 0.15); shoot(7, '90%'); }
          } catch (e) { said.push(spec.a + ': ' + e + ' ' + (e.stack || '').split('\n')[1]); }
        });
        return said;
      }, { chunk: specs.slice(pg * per, pg * per + per), COLS, CW, CH, per, one });
      await sleep(150);
      const f = path.join(out, one ? `vm_strip_${one}.png` : `vm_strip_${pg + 1}.png`);
      await page.screenshot({ path: f });
      console.log('wrote', f, said.join('; '));
    }
    // the icons: each weapon's, the ammunition's, the components'
    const reg = await (await fetch(base + '/api/registry')).json();
    await page.setViewportSize({ width: 1200, height: 620 });
    await page.evaluate(async ({ reg }) => {
      const S = await import('/js/sprites.js');
      await import('/js/itemmesh.js');             // (the arsenal's pictures come from its models)
      S.initSprites(reg, null);
      for (const el of [...document.body.children]) if (el.tagName !== 'LINK' && el.tagName !== 'STYLE') el.remove();
      document.body.style.background = '#2a2c33';
      const keys = Object.entries(reg.items).filter(([k, d]) => k.startsWith('wpn_') || (d.tags || []).some((t) => t === 'ammo' || t === 'component') || d.cat === 'ammo'
        || (d.tags || []).includes('ammo_part') || ['cartridge', 'shell', 'lead_shot', 'arrow', 'gunpowder', 'lumen_cell'].includes(k)).map(([k]) => k);
      keys.forEach((k, i) => {
        const x = (i % 10) * 118 + 12, y = Math.floor(i / 10) * 118 + 8;
        const d = document.createElement('div');
        d.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:88px;height:88px;background:#1c1e23 center/80px 80px no-repeat url(${S.itemIcon({ k, n: 1 })});image-rendering:pixelated;border:1px solid #555`;
        const t = document.createElement('div');
        t.style.cssText = `position:absolute;left:${x}px;top:${y + 92}px;font:10px monospace;color:#ddd`;
        t.textContent = k;
        document.body.append(d, t);
      });
    }, { reg });
    await sleep(300);
    await page.screenshot({ path: path.join(out, 'icons.png') });
    console.log('wrote', path.join(out, 'icons.png'));
    if (errors.length) console.log('browser messages:\n  ' + [...new Set(errors)].slice(0, 12).join('\n  '));
    await browser.close();
    const gone = new Promise((r) => { srv.once('exit', r); setTimeout(r, 8000); });
    stop();
    await gone;
    fs.rmSync(data, { recursive: true, force: true, maxRetries: 8, retryDelay: 250 });
    process.exit(0);
  }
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

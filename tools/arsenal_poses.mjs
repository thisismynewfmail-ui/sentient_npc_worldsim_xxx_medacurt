// People holding the arsenal, posed by the real person model (web/js/person.js + weapons/npcweapon.js) from
// synthetic snapshots on a clean backdrop - for checking that the hands sit on the grips: a long gun shouldered and at
// the ready, a pistol aimed in both hands and at the ready, an SMG, a minigun at the hip, a prod, a sword, a whip, an
// awkward hold, the reload, the holsters - and how the body takes a blow (the arm a prod touched locked out and shaking,
// the whole body seized, a doubled-over belly blow, a snapped head, a buckled leg) - and the marks a blow leaves.
//
// And their reloads, moment by moment, for each way a weapon feeds (web/js/weapons/reload.js).
//
//   node tools/arsenal_poses.mjs [--port 8799] [--out <dir>] [--only holds,reactions,reloads]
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
const port = +(args.port || 8799);
const data = fs.mkdtempSync(path.join(os.tmpdir(), 'arsenal-poses-'));
const out = path.resolve(args.out || path.join(ROOT, '.shots', 'arsenal'));
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// people and weapons from the server's own generators
const py = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.life.npc import NPC, make_npc
from sentient.items import weapongen as WG
from sentient.life.body import Body
from sentient.life import wounds as WD
rng = random.Random(5)
town = {"id": "t", "name": "T", "culture": "meridian", "tech": 0.9, "wealth": 0.5}
apps = []
for sex in ("m", "f", "m", "f"):
    d = make_npc(rng, "n%d" % len(apps), town, None, sex=sex, age=30, profession="clerk")
    apps.append(NPC(d).appearance())
W = {}
for key, f, a in (("rifle", "meridian", "rifle"), ("pistol", "scrap", "pistol"), ("smg", "foundry", "smg"), ("minigun", "foundry", "minigun"),
                  ("shotgun", "oldworld", "shotgun"), ("sword", "relic", "sword"), ("whip", "oldworld", "whip"), ("sniper", "hollow", "sniper"),
                  ("raygun", "hollow", "raygun"), ("knife", "scrap", "knife"), ("spear", "scrap", "spear"), ("railgun", "hollow", "railgun"),
                  ("axe", "scrap", "axe"), ("club", "oldworld", "club")):
    W[key] = WG.generate(seed=rng.getrandbits(32), faction=f, archetype=a, tech=0.95, rarity=2)["w"]
W["prod"] = WG.make_shock_stick()["w"]
# ... and one that feeds each way there is (a double gun, a tube, a flintlock...)
def find(f, a, ok, tries=400):
    for _ in range(tries):
        w = WG.generate(seed=rng.getrandbits(32), faction=f, archetype=a, tech=0.95, rarity=2)["w"]
        if ok(w):
            return w
    return w
W["revolver"] = find("oldworld", "revolver", lambda w: True)
W["double"] = find("oldworld", "shotgun", lambda w: WG.breaks_open(w))
W["tube"] = find("scrap", "shotgun", lambda w: not WG.breaks_open(w) and w["pt"]["mag"] in ("tube", "none"))
W["blunderbuss"] = find("oldworld", "blunderbuss", lambda w: True)
W["flintlock"] = find("oldworld", "pistol", lambda w: True)
W["pan"] = find("foundry", "rifle", lambda w: w["pt"]["mag"] == "pan")
W["belt"] = find("foundry", "minigun", lambda w: w["pt"]["mag"] == "belt")
# marks: a prod's burns on a forearm and the chest, a welt across the back, a bruise, a gunshot wound, a burn
b = Body()
r2 = random.Random(2)
b.hit("r_forearm", 2, "shock", "p", r2, now=0, face=0, u=0.5, v=0.5, shk=0.9)
b.hit("chest", 2, "shock", "p", r2, now=0, face=0, u=0.35, v=0.4, shk=0.6)
b.hit("l_upper_arm", 9, "blunt", "p", r2, now=0, face=2, u=0.5, v=0.5)
b.hit("l_thigh", 14, "bullet_lo", "p", r2, now=0, face=0, u=0.5, v=0.5)
b.hit("abdomen", 10, "burn", "p", r2, now=0, face=0, u=0.6, v=0.5)
b.hit("r_upper_arm", 4, "whip", "p", r2, now=0, face=3, u=0.5, v=0.5, ang=0.5)
marks = WD.client_marks(b, 60)
print(json.dumps({"apps": apps, "weapons": W, "marks": marks}))
`;
const D = JSON.parse(execFileSync('python3', ['-c', py], { maxBuffer: 64 << 20 }).toString());

const POSES = [
  // [label, weapon, snapshot extras, camera yaw offset (radians round the person)]
  ['rifle aimed', 'rifle', { anim: 'aim', wst: ['aim'] }, -0.7],
  ['rifle aimed (side)', 'rifle', { anim: 'aim', wst: ['aim'] }, -1.57],
  ['rifle at the ready', 'rifle', { anim: 'idle', wst: null }, -0.7],
  ['pistol aimed', 'pistol', { anim: 'aim', wst: ['aim'] }, -0.6],
  ['pistol aimed (side)', 'pistol', { anim: 'aim', wst: ['aim'] }, -1.57],
  ['pistol at the ready', 'pistol', { anim: 'idle' }, -0.6],
  ['smg aimed', 'smg', { anim: 'aim', wst: ['aim'] }, -0.7],
  ['minigun at the hip', 'minigun', { anim: 'aim', wst: ['aim'] }, -0.7],
  ['shotgun aimed', 'shotgun', { anim: 'aim', wst: ['aim'] }, -0.8],
  ['sniper, awkward', 'sniper', { anim: 'aim', wst: ['awk'] }, -0.7],
  ['raygun, awkward', 'raygun', { anim: 'aim', wst: ['awk'] }, -0.6],
  ['rifle reloading', 'rifle', { anim: 'reload', wst: ['rl', 2.0, 1.1] }, -0.8],
  ['shock stick ready', 'prod', { anim: 'fight_stance' }, -0.6],
  ['sword in guard', 'sword', { anim: 'fight_stance' }, -0.6],
  ['whip in hand', 'whip', { anim: 'fight_stance' }, -0.6],
  ['railgun aimed', 'railgun', { anim: 'aim', wst: ['aim'] }, -0.7],
  ['holsters: pistol + rifle', null, { anim: 'idle', hol: ['rifle', 'pistol'] }, 2.6],
  ['holsters: sword + spear', null, { anim: 'idle', hol: ['spear', 'sword'] }, 2.6],
  ['holsters (side): sword + spear', null, { anim: 'idle', hol: ['spear', 'sword'] }, 1.75],
  ['holsters: whip + prod', null, { anim: 'idle', hol: ['whip', 'prod'] }, -0.4],
  ['whip cracking', 'whip', { anim: 'fight_stance', swing: 0.2 }, -1.2],
  ['whip cracked', 'whip', { anim: 'fight_stance', swing: 0.3 }, -1.2],
  ['prod jab', 'prod', { anim: 'fight_stance', swing: 0.15 }, -1.0],
  ['sword slash', 'sword', { anim: 'fight_stance', swing: 0.12 }, -0.6],
  ['sword slash (through)', 'sword', { anim: 'fight_stance', swing: 0.22 }, -0.3],
  ['axe chop', 'axe', { anim: 'fight_stance', swing: 0.2 }, -1.3],
  ['whip at rest (side)', 'whip', { anim: 'idle' }, -1.5],
  ['knife stab', 'knife', { anim: 'fight_stance', swing: 0.15 }, -1.2],
  ['club guard', 'club', { anim: 'fight_stance' }, -0.6],
  ['spear levelled', 'spear', { anim: 'fight_stance' }, -1.0],
];
const RELOADS = [];
for (const [wk, name, yaw] of [['rifle', 'rifle', 0.75], ['pistol', 'pistol', 0.6], ['revolver', 'revolver', 0.6], ['double', 'double gun', 0.75], ['tube', 'tube shotgun', 0.75],
  ['blunderbuss', 'blunderbuss', 0.5], ['flintlock', 'flintlock', 0.5], ['raygun', 'raygun', 0.6], ['prod', 'shock stick', 0.4], ['pan', 'pan rifle', 0.75]]) {
  for (const f of [0.12, 0.26, 0.4, 0.55, 0.68, 0.84]) RELOADS.push([`${name} ${Math.round(f * 100)}%`, wk, f, yaw]);
}
const REACTS = [
  ['prod to the arm: locked, shaking', 'spasm_arm', 'r_forearm', 'shock', 0.22],
  ['prod to the body: seized', 'convulse', 'chest', 'shock', 0.25],
  ['belly blow: doubled', 'double', 'abdomen', 'blunt', 0.3],
  ['head shot: snapped', 'head_snap', 'head', 'bullet_lo', 0.12],
  ['leg hit: buckled', 'leg_hit', 'l_thigh', 'bullet_hi', 0.2],
  ['arm struck: flung, clutched', 'arm_hit', 'l_upper_arm', 'blunt', 0.5],
  ['whip to the back: recoil', 'recoil', 'back', 'whip', 0.15],
  ['marks (front)', null, null, null, 0],
];

async function main() {
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  for (let i = 0; i < 100; i++) { try { await (await fetch(base + '/api/state')).json(); break; } catch (e) { await sleep(200); } }
  const reg = await (await fetch(base + '/api/registry')).json();
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const W = 1800, H = 1800;
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' || (m.type() === 'warning' && /weapon|marks/.test(m.text()))) errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e) + '\n' + (e.stack || '')));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });
  const only = args.only ? String(args.only).split(',') : null;
  for (const [set, list, cols] of [['holds', POSES, 6], ['reactions', REACTS, 4], ['reloads', RELOADS, 12]]) {
    if (only && !only.includes(set)) continue;
    await page.evaluate(async ({ D, reg, list, set, W, H, cols }) => {
      const THREE = await import('three');
      const M = await import('/js/models.js');
      const NW = await import('/js/weapons/npcweapon.js');
      M.initModels(reg);
      const specs = {};
      for (const [k, w] of Object.entries(D.weapons)) specs[w.id] = w;
      NW.setArsenal({ get: (id) => specs[id] || null });
      const byKey = (k) => D.weapons[k] ? D.weapons[k].id : null;
      document.body.innerHTML = '';
      document.body.style.margin = '0';
      document.body.style.background = '#3a3d46';
      const canvas = document.createElement('canvas');
      canvas.width = W; canvas.height = H;
      canvas.style.cssText = 'position:absolute;left:0;top:0';
      document.body.appendChild(canvas);
      const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
      renderer.setScissorTest(true);
      const rows = Math.ceil(list.length / cols);
      const cw = Math.floor(W / cols), ch = Math.floor(H / rows);
      for (let i = 0; i < list.length; i++) {
        const L = list[i];
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x3f434d);
        scene.add(new THREE.AmbientLight(0xffffff, 0.9));
        const dl = new THREE.DirectionalLight(0xffffff, 1.0); dl.position.set(-1, 2, 1.5); scene.add(dl);
        const app = D.apps[(set === 'reloads' ? Math.floor(i / 6) : i) % D.apps.length];       // (a reload: one person all through it)
        const m = new M.HumanModel(app);
        scene.add(m.group);
        // a target out in front of them, at chest height (their aim)
        const look = [0.15, 1.45, -8];
        let snap;
        let camYaw;
        if (set === 'holds') {
          const [label, wk, extra, yawOff] = L;
          snap = Object.assign({ anim: 'idle', yaw: 0, look, speed: 0, held: wk ? 'wpn_' + wk : null, hw: wk ? byKey(wk) : null }, extra);
          if (extra.hol) snap.hol = extra.hol.map(byKey);
          camYaw = yawOff;
          void label;
        } else if (set === 'reloads') {
          // the reload, played up to `f` of the way through (3 s of it)
          const [label, wk, f, yawOff] = L;
          snap = { anim: 'idle', yaw: 0, look, speed: 0, held: 'wpn_' + wk, hw: byKey(wk) };
          camYaw = yawOff;
          for (let t = 0; t < 1; t += 1 / 30) m.update(1 / 30, snap, { worldPos: new THREE.Vector3(0, 0, 0) });
          m.weaponReload(3, D.weapons[wk].st.mag, null);
          snap = Object.assign(snap, { anim: 'reload', wst: ['rl', 3, 3] });
          for (let t = 0; t < 3 * f; t += 1 / 60) { snap.wst = ['rl', 3, 3 - t]; m.update(1 / 60, snap, { worldPos: new THREE.Vector3(0, 0, 0) }); }
          void label;
        } else {
          const [label, r, part, dt, at] = L;
          snap = { anim: 'idle', yaw: 0, look, speed: 0, mk: r ? null : D.marks, mkv: r ? undefined : 1 };
          camYaw = r ? (part === 'back' ? 2.6 : -0.55) : -0.25;
          // the reaction, played up to the moment `at` seconds in
          for (let t = 0; t < 0.6; t += 1 / 30) m.update(1 / 30, snap, { worldPos: new THREE.Vector3(0, 0, 0) });
          if (r) m.react(r, part, [0.6, -0.8], 0.8, dt, []);
          for (let t = 0; t < at; t += 1 / 60) m.update(1 / 60, snap, { worldPos: new THREE.Vector3(0, 0, 0) });
          void label;
        }
        if (set === 'holds') for (let t = 0; t < 1.6; t += 1 / 30) m.update(1 / 30, snap, { worldPos: new THREE.Vector3(0, 0, 0) });
        // a swing, caught `swing` seconds in
        if (set === 'holds' && L[2].swing) {
          m.weaponSwing(snap.held ? snap.held.slice(4) === 'prod' ? 'shockstick' : snap.held.slice(4) : 'club');
          for (let t = 0; t < L[2].swing; t += 1 / 60) m.update(1 / 60, snap, { worldPos: new THREE.Vector3(0, 0, 0) });
        }
        if (set === 'reactions' && !L[1]) for (let t = 0; t < 0.2; t += 1 / 30) m.update(1 / 30, snap, { worldPos: new THREE.Vector3(0, 0, 0) });
        m.setLight(1.0, 0);
        const cam = new THREE.PerspectiveCamera(30, cw / ch, 0.05, 100);
        const r0 = set === 'reloads' ? 4.6 : 5.6;
        // (looking a little ahead of them, so a levelled weapon is in the picture as well as the person holding it)
        const ahead = set === 'holds' && L[1] ? 0.45 : 0;
        cam.position.set(Math.sin(camYaw) * r0, 1.35, -Math.cos(camYaw) * r0 - ahead);
        cam.lookAt(0, set === 'reloads' ? 1.15 : 0.95, set === 'reloads' ? -0.35 : -ahead);
        renderer.setViewport((i % cols) * cw, H - Math.floor(i / cols) * ch - ch, cw, ch);
        renderer.setScissor((i % cols) * cw, H - Math.floor(i / cols) * ch - ch, cw, ch);
        renderer.render(scene, cam);
        const lab = document.createElement('div');
        lab.style.cssText = `position:absolute;left:${(i % cols) * cw + 6}px;top:${Math.floor(i / cols) * ch + 4}px;font:12px monospace;color:#eee;text-shadow:0 1px 0 #000`;
        lab.textContent = L[0];
        document.body.appendChild(lab);
      }
    }, { D, reg, list, set, W, H, cols });
    await sleep(500);
    const file = path.join(out, 'poses_' + set + '.png');
    await page.screenshot({ path: file });
    console.log('wrote', file);
  }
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

// Pictures of the people, for checking how they are drawn and how they move without a running world.
//
//   node tools/npc_gallery.mjs [--sheet peoples,faces,forms,ages,hair,poses,gaits,quality,layers,hats,looks]
//        [--culture hearth] [--sex f] [--seed 5] [--view front|three|side|back] [--cam full|bust|head|ref] [--zoom 1.4]
//        [--key ponytail,bob] [--cells cells.json] [--cw 180 --ch 330 --cols 8] [--out <dir>] [--tag name]
//        [--port 8821] [--attach] [--data <dir>] [--bg 6f7264] [--sun 0.72]
//
// Every sheet is one PNG. The people come out of the server's own generator (sentient/life/npc.py make_npc), seeded, so the
// same sheet is the same people before and after a change to how they are drawn. --cells takes your own list:
// [{"label", "app": {...an appearance...} or "who": {"culture", "sex", "age", "seed", "profession", "tier"}, "outfit": {...laid
// over theirs...}, "state": {...a snapshot...}, "yaw", "cam", "secs"}].  --attach uses a server already running on --port.
// Browser console errors are printed at the end.
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname)), port = +(args.port || 8821);
const data = path.resolve(args.data || path.join(os.tmpdir(), 'sentient_npc_gallery')), out = path.resolve(args.out || path.join(data, 'people'));
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const CULTURES = ['hearth', 'iron', 'sun', 'frost', 'verdant', 'aurelian', 'meridian', 'ashen', 'stone', 'neo', 'elder'];

// ---- the people wanted, from the server's generator
function people(list) {
  const py = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.life.npc import NPC, make_npc
out = []
for w in json.load(sys.stdin):
    cu = w.get("culture", "hearth")
    town = {"id": "t", "name": "T", "culture": cu, "tech": w.get("tech", 0.6), "wealth": 0.5}
    r = random.Random("%s|%s|%s" % (w.get("seed", 5), cu, w.get("sex", "f")))
    d = make_npc(r, "g%s_%s_%s" % (cu, w.get("sex", "f"), w.get("seed", 5)), town, None, sex=w.get("sex", "f"), age=w.get("age", 27), profession=w.get("profession"), wealth_tier=w.get("tier", 2))
    if w.get("form"): d["phen"]["form"] = w["form"]
    if w.get("face"): d["phen"]["face"].update(w["face"])
    if w.get("phen"): d["phen"].update(w["phen"])
    if w.get("hair"): d["hair"] = dict(d["hair"], style=w["hair"])
    if w.get("wear"): d["outfit"] = d["wardrobe"].get(w["wear"]) or d["outfit"]
    out.append(NPC(d).appearance())
print(json.dumps(out))
`;
  return JSON.parse(execFileSync('python3', ['-c', py], { input: JSON.stringify(list), maxBuffer: 64 << 20 }).toString());
}

// ---- the sheets
const sex = args.sex || null, seed0 = +(args.seed || 5), cu0 = args.culture || null;
const EXPR = ['neutral', 'content', 'happy', 'smitten', 'blushing', 'proud', 'curious', 'surprised', 'scared', 'worried', 'uneasy', 'sad', 'crying', 'angry', 'disgusted', 'ashamed', 'bored', 'pain', 'sleepy', 'playful', 'dreamy', 'agony', 'scream', 'gritted', 'wince', 'gasp', 'seized', 'winded', 'dazed', 'rolled'];
const HAIRS_F = ['long_straight', 'long_waves', 'hime', 'shoulder', 'layered', 'bob', 'pixie', 'short_waves', 'ponytail', 'high_ponytail', 'side_ponytail', 'braid', 'twin_braids', 'twin_tails', 'bun', 'updo', 'space_buns', 'bun_sticks', 'messy_bun'];
const HAIRS_M = ['buzz', 'crew', 'side_part', 'messy', 'slick_back', 'undercut', 'shaggy', 'swept', 'curly_top', 'long_tied', 'long_loose', 'warrior_braid', 'receding', 'bald'];
const SHEETS = {
  peoples: () => ({ cells: CULTURES.flatMap((c) => ['f', 'm'].map((s) => ({ label: `${c} ${s}`, who: { culture: c, sex: s, seed: seed0 } }))), cols: 11, order: 'col2' }),
  crowd: () => ({ cells: Array.from({ length: +(args.n || 24) }, (_, i) => ({ label: `${cu0 || CULTURES[i % 11]} ${i}`, who: { culture: cu0 || CULTURES[i % 11], sex: sex || (i % 2 ? 'm' : 'f'), seed: seed0 + i, age: 19 + (i * 7) % 50, tier: i % 5 } })), cols: 12 }),
  turn: () => ({ cells: ['front', 'three', 'side', 'back3', 'back'].map((v) => ({ label: v, view: v, who: { culture: cu0 || 'hearth', sex: sex || 'f', seed: seed0 } })), cols: 5, cw: 230, ch: 420 }),
  faces: () => ({ cells: EXPR.map((e) => ({ label: e, who: { culture: cu0 || 'hearth', sex: sex || 'f', seed: seed0 }, state: { expr: [e, 1] }, cam: 'head', view: args.view || 'front', secs: 1.0 })), cols: 6, cw: 200, ch: 200 }),
  heads: () => ({ cells: CULTURES.flatMap((c) => ['f', 'm'].flatMap((s) => [0, 1].map((k) => ({ label: `${c} ${s}`, who: { culture: c, sex: s, seed: seed0 + k }, cam: 'head', view: args.view || 'front', secs: 1.0 })))), cols: 11, cw: 160, ch: 170 }),
  hair: () => ({ cells: (sex === 'm' ? HAIRS_M : HAIRS_F).filter((h) => !args.key || String(args.key).split(',').includes(h)).flatMap((h) => (args.view ? [args.view] : ['three', 'back3']).map((v) => ({ label: h, who: { culture: cu0 || 'hearth', sex: sex || 'f', seed: seed0, hair: h }, cam: 'bust', view: v, secs: 1.2 }))), cols: 10, cw: 170, ch: 190 }),
  forms: () => ({ cells: ['f', 'm'].flatMap((s) => (args.forms ? String(args.forms).split(',') : ['classic', 'slim', 'skinny']).flatMap((f) => ['front', 'side'].map((v) => ({ label: `${s} ${f} ${v}`, view: v, who: { culture: cu0 || 'hearth', sex: s, seed: seed0, form: f } })))), cols: 12 }),
  ages: () => ({ cells: ['f', 'm'].flatMap((s) => [0.5, 3, 7, 11, 15, 19, 30, 50, 72].map((a) => ({ label: `${s} ${a}`, who: { culture: cu0 || 'hearth', sex: s, seed: seed0, age: a } }))), cols: 9 }),
  poses: () => ({ cells: (args.key ? String(args.key).split(',') : ['idle', 'talk', 'walk', 'run', 'crouch', 'pickup', 'bend', 'farm', 'hammer', 'knead', 'sew', 'eat', 'pray', 'dance', 'cheer', 'cry', 'despair', 'rage', 'sulk', 'vomit', 'wave', 'embrace', 'fight_stance', 'jump']).map((a) => ({ label: a, who: { culture: cu0 || 'hearth', sex: sex || 'f', seed: seed0 }, state: { anim: a, speed: a === 'walk' ? 1.6 : a === 'run' ? 4.2 : 0, mv: a === 'walk' ? [1.6, 0] : a === 'run' ? [4.2, 0] : [0, 0] }, secs: +(args.secs || 1.7) })), cols: 8 }),
  stances: () => ({ cells: (args.key ? String(args.key).split(',') : ['hands_on_hips', 'hand_on_hip', 'arms_crossed', 'arms_behind_back', 'hands_clasped', 'head_tilt', 'thinking', 'hair_tuck', 'shy', 'cower', 'hands_on_counter', 'wave', 'hug_self', 'hands_to_fire', 'tend_wound', 'stretch']).map((a) => ({ label: a, who: { culture: cu0 || 'hearth', sex: sex || 'f', seed: seed0 }, state: { pose: a }, secs: 1.7 })), cols: 8 }),
  gaits: () => ({ cells: [1.5, 4.2].flatMap((v) => ['side', 'front'].flatMap((w) => Array.from({ length: 8 }, (_, i) => ({ label: `${v} m/s ${w} ${i}`, view: w, who: { culture: cu0 || 'hearth', sex: sex || 'f', seed: seed0 }, state: { anim: v > 3 ? 'run' : 'walk', speed: v, mv: [v, 0] }, secs: 2 + i * (v > 3 ? 0.08 : 0.12) })))), cols: 8 }),
};

if (!args.attach) {
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
  process.on('exit', () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } });
}
let up = false;
for (let i = 0; i < 150 && !up; i++) { try { await (await fetch(base + '/api/state')).json(); up = true; } catch (e) { await sleep(200); } }
if (!up) throw new Error('the server did not start');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } }), errors = [];
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e.stack || e)));
// (a page of its own on the server's origin: the modules are imported by hand, none of the game is started)
await page.route('**/__gallery', (r) => r.fulfill({ contentType: 'text/html', body: '<!doctype html><script type="importmap">{"imports":{"three":"/lib/three.module.min.js"}}</script><body></body>' }));
await page.goto(base + '/__gallery');

for (const name of String(args.cells ? 'cells' : args.sheet || 'peoples').split(',')) {
  const t0 = Date.now();
  const S = args.cells ? { cells: JSON.parse(fs.readFileSync(args.cells, 'utf8')) } : SHEETS[name]();
  if (S.order === 'col2') S.cells = [...S.cells.filter((_, i) => i % 2 === 0), ...S.cells.filter((_, i) => i % 2)];
  const need = S.cells.map((c, i) => [i, c]).filter(([, c]) => !c.app);
  const apps = need.length ? people(need.map(([, c]) => c.who || {})) : [];
  need.forEach(([, c], k) => { c.app = apps[k]; });
  for (const c of S.cells) { if (c.outfit) c.app.outfit = Object.assign({}, c.app.outfit, c.outfit); if (c.bare) c.app.outfit = {}; if (c.more) Object.assign(c.app, c.more); }
  const url = await page.evaluate(async ({ S, o }) => {
    const THREE = await import('/lib/three.module.min.js'), { HumanModel, initModels } = await import('/js/models.js'), F = await import('/js/person.js');
    // (skin files come over the wire: all of them first)
    { const { skinFile } = await import('/js/folk/suit.js'); for (const c of S.cells) if (c.app.skinfile && !skinFile(c.app.skinfile)) await new Promise((r) => { skinFile(c.app.skinfile, r); setTimeout(r, 4000); }); }
    if (!window.__reg) { window.__reg = await (await fetch('/api/registry')).json(); initModels(window.__reg); try { const { initSprites } = await import('/js/sprites.js'), { buildBlockTextures } = await import('/js/textures.js'), { setup } = await import('/js/shapes.js'); setup(window.__reg.blocks); initSprites(window.__reg, buildBlockTextures(window.__reg.blocks, window.__reg.stations)); } catch (e) { console.error('sprites', e); } }
    const V = { front: Math.PI, three: Math.PI + 0.62, three2: Math.PI - 0.62, side: Math.PI / 2, back: 0, back3: 0.62 };
    const zoom = +(o.zoom || 1.4), cols = +(o.cols || S.cols || 8), cw = +(o.cw || S.cw || 150), ch = +(o.ch || S.ch || 300), CW = Math.round(cw * zoom), CH = Math.round(ch * zoom);
    const cv = document.createElement('canvas'); cv.width = CW; cv.height = CH;
    const r = window.__r || (window.__r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })); r.setSize(CW, CH, false); r.outputColorSpace = THREE.SRGBColorSpace;
    const scene = new THREE.Scene(); scene.background = new THREE.Color(parseInt(String(o.bg || '8d9a86'), 16)); const L = F.PERSON_LIGHT; L.uSunDir.value.set(-0.42, 0.78, 0.46).normalize(); L.uDirect.value = +(o.sun || 0.72);
    const cap = 15, T = document.createElement('canvas'); T.width = CW * Math.min(cols, S.cells.length); T.height = (CH + cap) * Math.ceil(S.cells.length / cols); const x = T.getContext('2d'); x.fillStyle = '#23241f'; x.fillRect(0, 0, T.width, T.height); x.font = '11px sans-serif';
    const camera = new THREE.PerspectiveCamera(24, CW / CH, 0.05, 60);
    const step = +(o.step || 1 / 30);
    for (const [i, c] of S.cells.entries()) {
      let m = null, err = null;
      try {
        m = new HumanModel(c.app); const holder = new THREE.Group(); holder.add(m.group); scene.add(holder);
        const yaw = c.yaw ?? V[c.view || o.view || 'three'] ?? V.three; m.group.rotation.y = yaw; m.setLight(+(o.light || 1), 0);
        const st = Object.assign({ anim: 'idle', expr: ['content', 0.5], speed: 0, yaw }, c.state || {}), H = m.dims.H, cam = c.cam || o.cam || 'full';
        const secs = c.secs || +(o.secs || 1.2), ahead = [0, 0.62, Math.PI / 2].includes(yaw);
        const eyeY = H * 0.87, look = c.look || (ahead ? [-Math.sin(yaw) * 4, eyeY, -Math.cos(yaw) * 4] : cam === 'head' || cam === 'bust' ? [0, eyeY, 4] : [0, H * 0.8, 4]);
        // (somebody who walks goes somewhere, so that what hangs from them streams: carried back to the middle for the picture)
        for (let t = 0; t < secs; t += step) { const q = Object.assign({}, st, c.then && t >= c.at ? c.then : {}, c.look === null ? {} : { look }), v = (q.speed || 0) * step; holder.position.x -= Math.sin(yaw) * v; holder.position.z -= Math.cos(yaw) * v; holder.position.y += (q.vy || 0) * step; m.group.updateMatrixWorld(true); m.update(step, q, { worldPos: holder.position.clone() }); }
        const O = holder.position.clone();
        m.group.updateMatrixWorld(true);
        camera.fov = 24;
        if (cam === 'ref') { const p = m.j.head.localToWorld(new THREE.Vector3(0, 0, 0)), u = m.s, D = c.dist || 3.4, a = (c.pitch ?? 11) * Math.PI / 180, cy = p.y - (c.down ?? 7.1) * u; camera.fov = (2 * Math.atan(((c.units || 38.4) / 2) * u / D) * 180) / Math.PI; camera.position.set(p.x + (c.side || 0) * u, cy + Math.sin(a) * D, p.z + Math.cos(a) * D); camera.lookAt(p.x + (c.side || 0) * u, cy, p.z); }
        else if (cam === 'head' || cam === 'bust') { const p = m.j.head.localToWorld(new THREE.Vector3(0, cam === 'head' ? 4 : 1.2, 0)), d = 8 * m.s * (c.dist || (cam === 'head' ? 3.6 : 5.6)); camera.position.set(p.x, p.y + (cam === 'head' ? 0.02 : 0.06), p.z + d); camera.lookAt(p.x, p.y, p.z); }
        else { const hh = Math.max(0.9, H * (c.tall || 1.16)); camera.position.set(0, hh * (c.camY || 0.62), hh * 2.45); camera.lookAt(0, hh * 0.46, 0); }
        if (cam === 'full') { camera.position.add(O); } camera.updateProjectionMatrix(); r.render(scene, camera); x.drawImage(r.domElement, (i % cols) * CW, Math.floor(i / cols) * (CH + cap));
        scene.remove(holder); m.dispose();
      } catch (e) { err = e; console.error(c.label + ': ' + (e.stack || e)); }
      x.fillStyle = err ? '#ff6a5a' : '#e8e4d8'; x.fillText(String(c.label || '').slice(0, 40), (i % cols) * CW + 4, Math.floor(i / cols) * (CH + cap) + CH + 11);
    }
    return T.toDataURL('image/png');
  }, { S, o: args });
  const file = path.join(out, name + (args.tag ? '_' + args.tag : '') + '.png');
  fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64')); console.log(file, ((Date.now() - t0) / 1000).toFixed(1) + ' s');
}
if (errors.length) console.log('console:\n' + [...new Set(errors)].slice(0, +(args.errs || 6)).map((e) => e.slice(0, +(args.errlen || 500))).join('\n'));
await browser.close(); process.exit(0);

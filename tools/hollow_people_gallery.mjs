// Pictures of the Hollow's people for checking how they are drawn (person.js, skin.js, face.js, hollow/alien.js,
// hollow/poses.js) without a running world: every caste's true form by day and by night, a Stalker cloaking, a Mask's
// eyes by night (the glint) and by day (nothing), the gear (the Thrall Crown, the hive mark, the throat clamp), and a
// captive in every device pose, each from a few sides.
//
//   node tools/hollow_people_gallery.mjs [<out dir>] [--only castes,night,walk,stalker,mask,gear,cradle,holds] [--zoom 1]
//
// The people come from the server's own generator (sentient/life/npc.py, in Python: a woman's and a man's appearance,
// clothes and all, and the clothes registry); the aliens' snapshot fields are mocked as docs/hollow.md has them. A small
// static server (no game server) serves web/ to headless Chromium, which imports the browser's own modules and renders
// into PNG sheets in the out dir (default below). Browser console errors are printed at the end (exit code 2 if any).
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const TOOL = 'hollow_people_gallery';
const argv = process.argv.slice(2);
const flags = {};
const pos = [];
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith('--')) { flags[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; } else pos.push(argv[i]);
}
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything this tool writes goes outside the repository: its out dir, resolved against the working directory and through
// any symlink, may not be the repository's root or under it - this checkout's, and for a worktree its main checkout's too
// (every folder above holding a .git). One inside: exit 2 with a one-line reason, before anything is written. With no out
// dir it writes to os.tmpdir()/hollow_people_gallery and says so; --dry-run prints the paths and stops.
function realOf(p) {
  let cur = path.resolve(p);
  const rest = [];
  for (;;) {
    try { return path.join(fs.realpathSync(cur), ...rest); } catch (e) { /* not there yet: its nearest existing folder */ }
    const up = path.dirname(cur);
    if (up === cur) return path.resolve(p);
    rest.unshift(path.basename(cur));
    cur = up;
  }
}
function repoRoots() {
  const out = [realOf(ROOT)];
  for (let d = path.dirname(out[0]); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) out.push(d);
  return out;
}
function insideRepo(p) {
  const r = realOf(p);
  return repoRoots().find((R) => { const rel = path.relative(R, r); return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel)); }) || null;
}
function guardPaths(named) {
  for (const [what, p] of named) {
    const R = insideRepo(p);
    if (R) { process.stderr.write(`${TOOL}: refused: the ${what} ${p} lies inside the repository (${R}); give a path outside it\n`); process.exit(2); }
  }
}
const OUT = path.resolve(pos[0] || (typeof flags.out === 'string' ? flags.out : path.join(os.tmpdir(), TOOL)));
guardPaths([['out dir', OUT]]);
console.log('out: ' + OUT);
if (flags['dry-run']) process.exit(0);
const ONLY = flags.only ? String(flags.only).split(',') : null;
const ZOOM = +(flags.zoom || 1);
fs.mkdirSync(OUT, { recursive: true });

// ---------------------------------------------------------------------------------------------------- the people
const PY = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.life.npc import make_npc, NPC
from sentient.items import clothing as C
rng = random.Random(5)
def person(nid, sex, age, culture):
    d = make_npc(rng, nid, None, None, culture=culture, sex=sex, age=age, wealth_tier=2)
    n = NPC(d)
    # (no hat in these pictures: a hood or a cap would hide the crown and the head's pose)
    n.outfit = {k: v for k, v in d["wardrobe"]["casual"].items() if k != "hat"}
    return n.appearance()
women = [person("w%d" % i, "f", a, c) for i, (a, c) in enumerate([(27, "neo"), (34, "elder"), (23, "hearth"), (41, "neo"), (30, "hearth"), (38, "elder")])]
men = [person("m%d" % i, "m", a, c) for i, (a, c) in enumerate([(36, "hearth"), (31, "neo")])]
print(json.dumps({"clothes": C.client_templates(), "women": women, "men": men}))
`;
function makePeople() {
  const r = spawnSync('python3', ['-B', '-c', PY], { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 << 20, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  if (r.status !== 0) throw new Error('could not make the people:\n' + r.stderr);
  return JSON.parse(r.stdout);
}

// ---------------------------------------------------------------------------------------------------- a static server
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script></head>
<body style="margin:0;background:#222"></body></html>`;
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json' };
function serve() {
  const web = path.join(ROOT, 'web');
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (u === '/') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
    const f = path.normalize(path.join(web, u));
    if (!f.startsWith(web) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => srv.listen(0, '127.0.0.1', () => ok(srv)));
}

// ---------------------------------------------------------------------------------------------------- the sheets
// A sheet: rows of cells; a cell: {label, app, s (the snapshot state), light 'day'|'night', view (yaw of the body as
// seen: 0 its back, PI its front), prop, frames, cam: {at: 'head'|'neck'|'handL' (a close-up on that joint; otherwise the
// whole body is framed), dist (m), up (m above the target), side (m to the right)}}
const CASTES = ['cantor', 'pilot', 'seeker', 'reaper', 'keeper', 'wright', 'sentinel', 'drone', 'mask'];
const VIEWS3 = [[Math.PI + 0.6, '3/4'], [Math.PI / 2, 'side'], [0.5, 'back']];

function alienApp(man, caste, extra = {}) {
  return Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
    alien: Object.assign({ form: 'true', caste, rank: caste === 'cantor' ? 5 : caste === 'drone' || caste === 'sentinel' ? 1 : 2, hue: '#5dff8a', seed: 4242 + caste.length, variant: null }, extra) });
}

function sheets(P) {
  const man = P.men[0], W = P.women;
  const out = {};
  const idle = { anim: 'idle', expr: ['neutral', 0] };
  out.castes = { cols: 3, rows: CASTES.map((c) => VIEWS3.map(([v, n]) => ({ label: `${c} ${n}`, app: alienApp(man, c), s: idle, light: 'day', view: v }))) };
  out.night = { cols: 3, rows: CASTES.map((c) => VIEWS3.map(([v, n]) => ({ label: `${c} night ${n}`, app: alienApp(man, c), s: idle, light: 'night', view: v }))) };
  out.walk = { cols: 4, rows: ['reaper', 'drone', 'cantor'].map((c) => [0, 1, 2, 3].map((k) => ({ label: `${c} walk ${k}`, app: alienApp(man, c), s: { anim: 'walk', speed: 1.6 },
    light: 'day', view: Math.PI / 2, frames: 40 + k * 4 }))) };
  const stalker = alienApp(man, 'reaper', { variant: 'stalker' });
  out.stalker = { cols: 4, backdrop: true, rows: [
    [0, 0.35, 0.7, 1].map((k) => ({ label: `stalker night cloak ${k}`, app: stalker, s: Object.assign({ cloak: k }, idle), light: 'night', view: Math.PI + 0.5, frames: 120 })),
    [0, 0.35, 0.7, 1].map((k) => ({ label: `stalker day cloak ${k}`, app: stalker, s: Object.assign({ cloak: k }, idle), light: 'day', view: Math.PI + 0.5, frames: 120 })),
  ] };
  const mask = Object.assign({}, P.men[1], { mask: { tell: 0.8 } });
  out.mask = { cols: 4, rows: [
    [['night', 'glint'], ['night', 'glint'], ['day', 'glint'], ['night', 'none']].map(([light, g], i) => ({ label: `mask ${light}${g === 'none' ? ' (between glints)' : ''}`, app: mask, s: idle,
      light, view: Math.PI + (i === 1 ? 0.45 : 0), glint: g === 'glint', cam: { at: 'head', dist: 2.0, up: 0.02 } })),
    [['night', 'glint'], ['night', 'glint'], ['day', 'glint'], ['night', 'none']].map(([light, g], i) => ({ label: `mask ${light} at 6 m${g === 'none' ? ' (between glints)' : ''}`, app: mask, s: idle,
      light, view: Math.PI + (i === 1 ? 0.45 : 0), glint: g === 'glint', cam: { at: 'head', dist: 6, up: 0.0 } })),
  ] };
  const held = (k, extra = {}) => Object.assign({ anim: 'idle', pose: 'hold', expr: ['scared', 0.5], mark: 1, hold: Object.assign({ k, m: 'watch', sg: 0, sa: 0, ey: 1 }, extra.hold || {}) }, extra.s || {});
  out.gear = { cols: 4, rows: [
    [[Math.PI + 0.7, 'crown 3/4'], [0.4, 'crown back'], [Math.PI / 2, 'crown side'], [Math.PI, 'crown front']].map(([v, n]) => ({ label: n, app: W[0],
      s: held('loom', { s: { crown: [0.9, 0.2] }, hold: { m: 'work' } }), light: 'day', view: v, prop: 'stool', cam: { at: 'head', dist: 2.1, up: 0.35 } })),
    [[Math.PI + 0.7, 'crown night, calm'], [0.4, 'crown night, punishing'], [0.4, 'crown night, loose grip'], [Math.PI / 2, 'crown cables plug']].map(([v, n], i) => ({ label: n, app: W[0],
      s: held('loom', { s: { crown: [i === 2 ? 0.1 : 0.9, i === 1 ? 1 : 0.1] }, hold: { m: i === 1 ? 'resist' : 'work' } }), light: 'night', view: v, prop: 'stool', frames: 120,
      cam: { at: i === 3 ? 'neck' : 'head', dist: i === 3 ? 1.5 : 2.1, up: 0.35 } })),
    [[Math.PI + 0.3, 'clamp front'], [Math.PI / 2 + 0.3, 'clamp side'], [Math.PI / 2, 'mark (left hand)'], [Math.PI / 2, 'scar (left hand)']].map(([v, n], i) => ({ label: n, app: W[1],
      s: { anim: 'idle', expr: ['scared', 0.5], lead: i < 2 ? ['u7', 3, 0] : null, mark: i === 3 ? 2 : 1, pose: i >= 2 ? 'hold' : null, hold: i >= 2 ? { k: 'frame', m: 'endure', sg: 0, sa: 0, ey: 0.6 } : undefined },
      light: i === 2 ? 'night' : 'day', view: v, cam: i < 2 ? { at: 'neck', dist: 1.7, up: 0.2 } : { at: 'handL', dist: 1.1, up: 0.15 } })),
    [[Math.PI + 0.3, 'alien head night'], [Math.PI / 2, 'alien head side'], [Math.PI + 0.3, 'alien head day'], [0.3, 'alien head back']].map(([v, n], i) => ({ label: n, app: alienApp(man, i === 3 ? 'reaper' : 'seeker'),
      s: idle, light: i < 2 ? 'night' : 'day', view: v, cam: { at: 'head', dist: 2.0, up: 0.15 } })),
  ] };
  const HOLDS = [
    ['berth', { hold: { m: 'doze', ey: 0 } }, 'pod'],
    ['berth', { hold: { m: 'panic', sg: 0.8, ey: 1 }, s: { expr: ['scared', 0.9] } }, 'pod'],
    ['frame', { hold: { m: 'endure', sg: 0, sa: 0, ey: 0.3 } }],
    ['frame', { hold: { m: 'struggle', sg: 0.8, sa: 0 } }],
    ['frame', { hold: { m: 'sag', sg: 0, sa: 0.8, ey: 0.4 } }],
    ['cocoon', { hold: { m: 'claustro', sg: 0.5 } }],
    ['loom', { hold: { m: 'work' }, s: { crown: [0.8, 0.2] } }, 'stool'],
    ['loom', { hold: { m: 'resist' }, s: { crown: [1, 0.9], expr: ['pain', 0.7] } }, 'stool'],
    ['memory', { hold: { m: 'relive', ey: 1 } }, 'chair'],
    ['cradle', { hold: { m: 'drift', ey: 0.2 } }],
    ['organ', { hold: { m: 'hum', ey: 0.6 } }],
    ['wheel', { hold: { m: 'walk', sp: 1.2 }, s: { crown: [0.9, 0.3], anim: 'walk' } }],
    ['maw', { hold: { m: 'terror' }, s: { expr: ['scared', 1] } }],
    ['echo', { hold: { m: 'speak' } }],
    ['beam', { hold: { m: 'limp', ey: 0 } }],
    ['beam', { hold: { m: 'struggle', sg: 0.9, ey: 1 }, s: { expr: ['scared', 0.9] } }],
    ['sling', { hold: { m: 'limp', ey: 0 }, s: { lead: ['u7', 3, 1] } }],
    ['frame', { hold: { m: 'struggle', sg: 0.5 }, s: { mark: 1 } }, null, '__proto__'],
  ];
  // the cradle up close: curled on her side (long hair and short), from the front, the side, above and behind
  out.cradle = { cols: 4, rows: [W[3], W[2]].map((app, i) => [[Math.PI, 'front'], [Math.PI / 2, 'side'], [Math.PI + 0.5, 'above'], [0, 'back']].map(([v, n]) => ({
    label: `cradle ${n}`, app, s: held('cradle', { hold: { m: i ? 'doze' : 'drift', ey: i ? 0 : 0.3 } }), light: 'day', view: v, frames: 90,
    cam: n === 'above' ? { up: 2.2 } : {} }))) };
  out.holds = { cols: 3, rows: HOLDS.map(([k, ex, prop, odd], i) => VIEWS3.map(([v, n]) => ({ label: `${k} ${(ex.hold && ex.hold.m) || ''}${odd ? ' (mode ' + odd + ')' : ''} ${n}`,
    app: W[i % W.length], s: held(k, odd ? { hold: { m: odd, sg: 0.5 } } : ex), light: 'day', view: k === 'berth' ? v - Math.PI / 2 : v, prop, frames: 90 }))) };
  return out;
}

// ---------------------------------------------------------------------------------------------------- the page's part
async function renderSheet(page, name, sheet, clothes) {
  return page.evaluate(async ({ name, sheet, clothes, zoom }) => {
    const THREE = await import('three');
    const P = await import('/js/person.js');
    const { setReg } = await import('/js/reg.js');
    setReg({ clothes, items: {} });
    const CW = Math.round(220 * zoom), CH = Math.round(300 * zoom);
    const canvas = document.createElement('canvas');
    canvas.width = CW; canvas.height = CH;
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const rows = sheet.rows, cols = sheet.cols;
    const out = document.createElement('canvas');
    out.width = CW * cols; out.height = (CH + 16) * rows.length;
    const g = out.getContext('2d');
    g.fillStyle = '#111'; g.fillRect(0, 0, out.width, out.height);
    const L = P.PERSON_LIGHT;
    const DAY = { dir: [-0.35, 0.8, 0.45], sun: [1.0, 0.95, 0.88], amb: [0.78, 0.84, 0.95], direct: 0.75, f: 1.0, bg: 0x93aec4, floor: 0x6c7a5c };
    const NIGHT = { dir: [0.3, 0.7, -0.4], sun: [0.3, 0.36, 0.55], amb: [0.2, 0.24, 0.36], direct: 0.25, f: 0.17, bg: 0x0a0f18, floor: 0x161a1c };
    const errs = [];
    for (let r = 0; r < rows.length; r++) {
      for (let c = 0; c < rows[r].length; c++) {
        const cell = rows[r][c];
        try {
          const lt = cell.light === 'night' ? NIGHT : DAY;
          L.uSunDir.value.set(...lt.dir).normalize(); L.uSunColor.value.setRGB(...lt.sun); L.uAmbColor.value.setRGB(...lt.amb); L.uDirect.value = lt.direct;
          const scene = new THREE.Scene();
          scene.background = new THREE.Color(lt.bg);
          const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: lt.floor }));
          floor.rotation.x = -Math.PI / 2; scene.add(floor);
          if (sheet.backdrop) {
            // a striped wall behind, to see through a cloak
            const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64;
            const cg = cv.getContext('2d');
            for (let i = 0; i < 8; i++) { cg.fillStyle = i % 2 ? '#c8a060' : '#5070a0'; cg.fillRect(i * 8, 0, 8, 64); }
            const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.magFilter = THREE.NearestFilter;
            const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), new THREE.MeshBasicMaterial({ map: tx, color: cell.light === 'night' ? 0x404850 : 0xffffff }));
            wall.position.set(0, 2, -1.6); scene.add(wall);
          }
          const model = new P.HumanModel(cell.app);
          const obj = new THREE.Group();
          obj.add(model.group);
          obj.rotation.y = cell.view;
          scene.add(obj);
          const s = Object.assign({ anim: 'idle' }, cell.s);
          const hold = s.hold || null;
          // a stand-in for the device's seat or bed (devices.js draws the real thing in the game)
          const H = model.dims.H;
          let y0 = 0;
          if (cell.prop === 'stool' || cell.prop === 'chair') {
            y0 = cell.prop === 'stool' ? 0.625 : 0.5;
            const seat = new THREE.Mesh(new THREE.BoxGeometry(0.5, y0, 0.5), new THREE.MeshBasicMaterial({ color: cell.light === 'night' ? 0x2a2622 : 0xb8b0a0 }));
            seat.position.y = y0 / 2; obj.add(seat);
          } else if (cell.prop === 'pod') {
            y0 = 0.32;
            const bed = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.2, 2.0), new THREE.MeshBasicMaterial({ color: cell.light === 'night' ? 0x3a2a12 : 0xc09040 }));
            bed.position.set(0, 0.1, -0.22 * H); obj.add(bed);
          } else if (hold && (hold.k === 'beam' || hold.k === 'sling')) y0 = 0.5;
          else if (hold && hold.k === 'cradle') y0 = 0.3;
          obj.position.y = y0;
          model.setLight(lt.f, 0);
          if (cell.glint && model.tells) { model.tells.nextGlint = 0.2; model.tells.nextBlink = 1e9; }
          const frames = cell.frames || 60, dt = 1 / 30;
          for (let i = 0; i < frames; i++) {
            if (cell.glint && model.tells && i === frames - 40) { model.tells.glintAt = null; model.tells.nextGlint = model.tells.t; }
            model.update(dt, Object.assign({ speed: s.speed || 0, yaw: cell.view }, s), { worldPos: new THREE.Vector3(0, y0, 0), dist: 3 });
            if (hold) model.holdPlace(hold, dt);
          }
          // the camera, from in front of the picture: on a joint for a close-up, or framing the whole body as posed
          const cm = cell.cam || {};
          scene.updateMatrixWorld(true);
          const camera = new THREE.PerspectiveCamera(30, CW / CH, 0.02, 80);
          const tgt = new THREE.Vector3();
          let dist;
          if (cm.at) {
            const j = model.j, B = model.B;
            if (cm.at === 'head') j.head.localToWorld(tgt.set(0, 4.5, 0));
            else if (cm.at === 'neck') j.head.localToWorld(tgt.set(0, 0.5, 0));
            else j.elbowL.localToWorld(tgt.set(0, -B.lowerArm + 1, 0));
            dist = cm.dist || 1;
          } else {
            const box = new THREE.Box3().setFromObject(model.group);
            box.getCenter(tgt);
            const sz = box.getSize(new THREE.Vector3());
            const hf = Math.atan(Math.tan(15 * Math.PI / 180) * CW / CH);           // the half field of view across
            dist = Math.max((sz.y / 2 + 0.15) / Math.tan(15 * Math.PI / 180), (Math.max(sz.x, sz.z) / 2 + 0.15) / Math.tan(hf)) + Math.max(sz.x, sz.z) / 2;
          }
          const up = cm.up ?? Math.min(1.2, dist * 0.28);
          camera.position.set(tgt.x + (cm.side || 0), tgt.y + up, tgt.z + dist);
          camera.lookAt(tgt);
          renderer.render(scene, camera);
          g.drawImage(canvas, c * CW, r * (CH + 16));
          g.fillStyle = '#cfd8d0'; g.font = '11px sans-serif';
          g.fillText(cell.label, c * CW + 4, r * (CH + 16) + CH + 12);
          model.dispose();
          floor.geometry.dispose(); floor.material.dispose();
        } catch (e) { errs.push(cell.label + ': ' + (e && e.stack || e)); }
      }
    }
    renderer.dispose();
    return { png: out.toDataURL('image/png'), errs };
  }, { name, sheet, clothes, zoom: ZOOM });
}

async function main() {
  const { chromium } = createRequire(import.meta.url)('playwright');   // the preinstalled Playwright (found via NODE_PATH)
  const people = makePeople();
  const all = sheets(people);
  const srv = await serve();
  const base = `http://127.0.0.1:${srv.address().port}`;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 800, height: 600 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(base + '/');
  for (const [name, sheet] of Object.entries(all)) {
    if (ONLY && !ONLY.includes(name)) continue;
    const res = await renderSheet(page, name, sheet, people.clothes);
    const file = path.join(OUT, `hollow_${name}.png`);
    fs.writeFileSync(file, Buffer.from(res.png.split(',')[1], 'base64'));
    console.log(file);
    errors.push(...res.errs);
  }
  await browser.close();
  srv.close();
  if (errors.length) { console.log('errors:\n  ' + [...new Set(errors)].slice(0, 30).join('\n  ')); process.exit(2); }
  console.log('browser console clean');
}

main().catch((e) => { console.error(e); process.exit(1); });

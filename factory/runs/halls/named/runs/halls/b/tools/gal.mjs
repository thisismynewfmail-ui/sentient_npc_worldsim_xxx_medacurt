// The hall sheets: pictures of a v2 hive's halls, made with the game's own modules and no game server - the hive the real
// generator builds (hive_gen2, stamped into plain land by tools/hollow_halls_dump.py), the real registry, mesher, light,
// world materials, sky and lamp glow (world.js, env.js), the real hub (hollow/index.js: devices, decks, conduits) and, when
// the worktree has them, the halls' architecture (hollow/halls.js, hollow/halls_great.js).
//
//   node tools/hollow_halls_gallery.mjs [--halls <names|deckN|column|all>] [--size small|medium|large] [--doctrine harvest|
//        labor|archive|transport|choir] [--seed N] [--rot 0..3] [--out <dir>] [--cache <dir>] [--worktree <path>] [--web <folder>]
//        [--mood day|low|dead] [--quality high|low] [--views tour,corner] [--res 1280x720] [--compare <previous out dir>]
//        [--no-halls] [--ways [<fixture>]] [--native <dir>] [--dump-only] [--dry-run]
//
//   --halls     hall ids (sanguine,night_ward,throat_d2 ...; stair_* every id that begins so), a deck (deck2: all of it),
//               column (its landings: in, up, down; column_d2 one deck's), or all. The ways between the halls (stairs, the
//               ramp, spokes, shafts) by name only, seen from end to end and back. Default: sanguine
//   --worktree  whose code is drawn (its web/ and its sentient/): default the folder it is run from when that is a checkout
//               of the game, else the tool's own
//   --web       another web folder than that checkout's (its generator still makes the hive)
//   --cache     where the generator's dump is kept, by size, doctrine, seed and a hash of the generator's sources: default
//               <out>/cache. Several runs (and worktrees with the same generator) may share one
//   --mood      day: the hive's power whole; low: 0.1 (the tour's dark shots); dead: no power, nothing running
//   --quality   low: the player's low detail (graphics.npc_detail) and the cheap level the hub falls back to on slow frames
//               (hub._sheenLow), both at once; the budgets are a third
//   --views     tour: the standing points of tools/hollow_tour.mjs (deckN_hall_<id>, deckN_throat, deckN_column_in/up/down);
//               corner: one view a hall from the corner that sees farthest (deckN_corner_<id>), and one along the curve of the
//               ring, under the racks. Default both
//   --no-halls  the hall as it is without halls.js (the picture before)
//   --ways      with the racks on the rails overhead (js/hollow/ways.js, when the web folder has it). The rails are the plan message's
//               `ways`; a plan without any takes the local_ways of a fixture (a file, or a folder with a fixture_<size>.json: the hive
//               harvest 1234, no other). The racks' draws and triangles are told beside the architecture's, never in them
//   --native    draw in Node, without a browser: <dir> holds a WebGL2 context for Node (webgl2.mjs: makeCanvas(w, h) ->
//               {canvas, gl} over the machine's own OpenGL ES 3). The same page code, shaders and mesher; canvas text (the
//               plaques' small lines) stays blank. Without it: Chromium (Playwright, SwiftShader)
//   --dump-only the hive dump made (or found in the cache), nothing drawn
//
// Writes into the out dir (never inside a repository: refused with exit 2; no --out: os.tmpdir()/hollow_halls_gallery):
//   <shot>.png        1280 x 720, 13 h, clear weather, the game's own field of view
//   sheet_deckN.jpg   the deck's shots with their numbers; with --compare, sheet_compare_deckN.jpg: before | after
//   report.json       per shot: draws, triangles, mean and 5th / 95th percentile luma (0..1, as the screen's bytes hold it),
//                     the architecture's own draws and triangles in view, ms; per run: build ms, vertices, programs, timings
//   index.html        the same to look through
// Exit: 0 clean; 1 browser errors; 2 a shader error, a budget exceeded or a refused path.
//
// The architecture's part (what halls.js must be for this tool, and what the hub will want): a class - exported as Halls
// (halls.js), GreatHalls (halls_great.js) or default - with constructor(game, hub, opts), onMsg(m) (the plan and levels
// messages), update(dt, camera), buildNow() (every hall in reach of game.camera built at once, for tools), dispose(), group (its
// THREE.Group) and, if it likes, only (null, or a Set of the hall ids to build). A hub that makes it itself (hub.halls) is
// left alone.
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire, registerHooks } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { Worker as NodeWorker } from 'node:worker_threads';
import zlib from 'node:zlib';

const TOOL = 'hollow_halls_gallery';
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] !== undefined && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return a;
}, []));
const HERE = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls';
const isGame = (d) => fs.existsSync(path.join(d, 'web', 'js', 'hollow', 'index.js')) && fs.existsSync(path.join(d, 'sentient', 'hollow', 'hive_gen2.py'));
const ROOT = typeof args.worktree === 'string' ? path.resolve(args.worktree) : isGame(process.cwd()) ? process.cwd() : HERE;
const fail = (msg) => { process.stderr.write(`${TOOL}: ${msg}\n`); process.exit(2); };
if (!isGame(ROOT)) fail(`${ROOT} is not a checkout of the game`);

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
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
  const roots = [];
  for (const r of new Set([realOf(HERE), realOf(ROOT)])) {
    roots.push(r);
    for (let d = path.dirname(r); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) roots.push(d);
  }
  return roots;
}
function guardPaths(named) {
  for (const [what, p] of named) {
    const r = realOf(p);
    const R = repoRoots().find((q) => { const rel = path.relative(q, r); return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel)); });
    if (R) fail(`refused: the ${what} ${p} lies inside the repository (${R}); give a path outside it`);
  }
}
const out = path.resolve(typeof args.out === 'string' ? args.out : path.join(os.tmpdir(), TOOL));
const cache = path.resolve(typeof args.cache === 'string' ? args.cache : path.join(out, 'cache'));
guardPaths([['out dir', out], ['cache dir', cache]]);
console.log('out: ' + out);
if (args['dry-run']) process.exit(0);

const pick = (name, def, list) => {
  const v = args[name] === undefined || args[name] === true ? def : String(args[name]);
  if (!list.includes(v)) fail(`--${name} ${v}: one of ${list.join(', ')}`);
  return v;
};
const SIZE = pick('size', 'medium', ['small', 'medium', 'large']);
const DOCTRINE = pick('doctrine', 'harvest', ['harvest', 'labor', 'archive', 'transport', 'choir']);
const MOOD = pick('mood', 'day', ['day', 'low', 'dead']);
const QUALITY = pick('quality', 'high', ['high', 'low']);
const SEED = Math.floor(+(args.seed || 1234)), ROT = Math.floor(+(args.rot || 0)) & 3;
const WANT = String(args.halls && args.halls !== true ? args.halls : 'sanguine').split(',').map((s) => s.trim()).filter(Boolean);
const VIEWS = new Set(String(args.views && args.views !== true ? args.views : 'tour,corner').split(','));
const [W, H] = String(args.res || '1280x720').split('x').map((v) => Math.max(64, Math.min(3840, Math.floor(+v || 0)))).concat([720]).slice(0, 2);
const COMPARE = typeof args.compare === 'string' ? path.resolve(args.compare) : null;
if (COMPARE && realOf(COMPARE) === realOf(out)) fail(`--compare ${COMPARE} is the out dir: its pictures would be drawn over`);
if (COMPARE && !fs.existsSync(path.join(COMPARE, 'report.json'))) fail(`--compare ${COMPARE}: no report.json there, it is no out dir of an earlier run`);
const WAYS = args.ways === undefined ? null : typeof args.ways === 'string' ? path.resolve(args.ways) : '';     // (null: not asked for; '': no fixture given)
if (WAYS && !fs.existsSync(WAYS)) fail(`--ways ${WAYS}: no such file or folder`);
const NATIVE = typeof args.native === 'string' ? path.resolve(args.native) : null;
// the budgets of the architecture in view (brief WP-33): high quality, low a third of it
const LOWK = QUALITY === 'low' ? 1 / 3 : 1;
const BUDGET = { draws: Math.floor(40 * LOWK), tris: Math.floor(200000 * LOWK), deckVerts: Math.floor(120000 * LOWK), programs: 32 };
fs.mkdirSync(out, { recursive: true });
const T0 = Date.now(), timing = {};
const lap = (k, t) => { timing[k] = +((Date.now() - t) / 1000).toFixed(2); };
// seconds of work done so far by this process, its threads and its children (on a busy machine the clock tells little)
function cpuSeconds() {
  try {
    const of = new Map(), kids = new Map();
    for (const d of fs.readdirSync('/proc')) if (/^\d+$/.test(d)) {
      let t; try { t = fs.readFileSync(`/proc/${d}/stat`, 'latin1'); } catch (e) { continue; }
      const f = t.slice(t.lastIndexOf(')') + 2).split(' '), pid = +d, up = +f[1];
      of.set(pid, (+f[11] + +f[12] + +f[13] + +f[14]) / 100);
      if (!kids.has(up)) kids.set(up, []); kids.get(up).push(pid);
    }
    const sum = (p) => (of.get(p) || 0) + (kids.get(p) || []).reduce((a, k) => a + sum(k), 0);
    return +sum(process.pid).toFixed(2);
  } catch (e) { return 0; }
}

// ---------------------------------------------------------------------------------------------- the hive (Python), cached
function sourceHash() {
  const h = crypto.createHash('sha1'), files = [];
  const walk = (d) => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) { if (e.name !== '__pycache__') walk(p); } else if (/\.py$/.test(e.name)) files.push(p); } };
  for (const d of ['sentient/hollow', 'sentient/items', 'sentient/build']) if (fs.existsSync(path.join(ROOT, d))) walk(path.join(ROOT, d));
  for (const f of ['sentient/world/blocks.py', 'sentient/world/chunk.py', 'sentient/app.py']) files.push(path.join(ROOT, f));
  files.push(path.join(HERE, 'tools', 'hollow_halls_dump.py'));
  for (const f of files.sort()) { h.update(path.basename(f)); h.update(fs.readFileSync(f)); }
  return h.digest('hex').slice(0, 10);
}
function hiveDump() {
  const dir = path.join(cache, `${SIZE}_${DOCTRINE}_${SEED}${ROT ? '_r' + ROT : ''}_${sourceHash()}`);
  if (fs.existsSync(path.join(dir, 'meta.json'))) return { dir, cached: true };
  fs.mkdirSync(cache, { recursive: true });
  const r = spawnSync('python3', ['-B', path.join(HERE, 'tools', 'hollow_halls_dump.py'), '--root', ROOT, '--size', SIZE, '--doctrine', DOCTRINE, '--seed', String(SEED), '--rot', String(ROT), '--out', dir],
    { encoding: 'utf8', maxBuffer: 1 << 26, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  if (r.status !== 0 || !fs.existsSync(path.join(dir, 'meta.json'))) fail('the hive dump failed:\n' + (r.stderr || r.stdout || r.error || '').slice(-3000));
  return { dir, cached: false };
}

// ---------------------------------------------------------------------------------------------- the page
const HTML = `<!doctype html><meta charset="utf-8"><title>${TOOL}</title>
<style>html,body{margin:0;background:#000}canvas{display:block}</style>
<canvas id="g" width="${W}" height="${H}"></canvas>
<script>
// (one random sequence for every run: the same drifting motes and sparks in the picture before and the picture after)
(() => {
  let s = 1;
  window.__seed = (n) => { s = (n >>> 0) || 1; };
  Math.random = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
})();
</script>
<script>
// what the page code asks of where it runs (in Node: nativeView's)
window.__IO = {
  json: async (n) => (await fetch('/__dump/' + n)).json(),
  bin: async (n) => (await fetch('/__dump/' + n)).arrayBuffer(),
  save: async (name, cv) => { const b = await new Promise((r) => cv.toBlob(r, 'image/png')); await fetch('/__out/' + name + '.png', { method: 'POST', body: b }); },
  thumb: (cv, w, h) => createImageBitmap(cv, { resizeWidth: w, resizeHeight: h, resizeQuality: 'medium' }),
};
</script>
<script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script>
<script type="module" src="/__tool/page.js"></script>`;

const PAGE = String.raw`
import * as THREE from 'three';
import { setup as setupShapes, T } from '/js/shapes.js';
import { buildBlockTextures } from '/js/textures.js';
import { World } from '/js/world.js';
import { Environment } from '/js/env.js';
import { setReg } from '/js/reg.js';
import * as PH from '/js/physics.js';
import * as HUB from '/js/hollow/index.js';
import { kindMeta } from '/js/hollow/devices.js';

const EYE = 1.62, DT = 1 / 60, CH = 128;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const IO = window.__IO;
const now = () => performance.now();
const S = window.__S = { shaderErrors: [], laps: {}, thumbs: new Map(), parts: [], racks: null };

window.__init = async (o) => {
  let t = now();
  const lap = (k) => { const n = now(); S.laps[k] = Math.round(n - t); t = n; };
  S.o = o;
  const [meta, reg, bin] = await Promise.all([IO.json('meta.json'), IO.json('registry.json'), IO.bin('chunks.bin')]);
  S.meta = meta;
  lap('load');
  setupShapes(reg.blocks);
  setReg({ clothes: reg.clothes, items: reg.items, blocks: reg.blocks });
  const tex = buildBlockTextures(reg.blocks, reg.stations);
  lap('paint');
  // ---- the renderer, as main.js makes it
  const canvas = document.getElementById('g');
  const gl = canvas.getContext('webgl2', { antialias: false, powerPreference: 'high-performance' });
  if (!gl) throw new Error('no WebGL2');
  const renderer = S.renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setClearColor(0x000000, 1);
  renderer.setPixelRatio(1);
  renderer.setSize(o.W, o.H, false);
  renderer.debug.onShaderError = (g, prog, vs, fs) => {
    const cut = (t, n) => String(t || '').slice(0, n);
    S.shaderErrors.push(cut(g.getProgramInfoLog(prog), 300) + ' | ' + cut(g.getShaderInfoLog(vs), 500) + ' | ' + cut(g.getShaderInfoLog(fs), 500));
  };
  const settings = meta.settings || { graphics: { view_distance: 7 }, controls: { fov: 90 } };
  settings.gameplay = settings.gameplay || {};
  if (o.quality === 'low') settings.graphics.npc_detail = 'low';
  settings.controls = Object.assign({ keys: {} }, settings.controls);
  const scene = S.scene = new THREE.Scene();
  const camera = S.camera = new THREE.PerspectiveCamera(settings.controls.fov || 90, o.W / o.H, 0.05, 1200);
  camera.rotation.order = 'YXZ';
  scene.add(camera);
  // ---- a game as far as the world, the sky and the hub ask of one
  const L = {};
  const game = S.game = { scene, camera, renderer, reg, tex, settings, hives: [], world: null, env: null, audio: null, underwater: false,
    entities: { map: new Map(), apps: new Map(), rt: 0, kick() { return false; } },
    admin: { cutAt: () => Infinity, camOn: false, active: false }, ui: { find: () => null, close() {}, notify() {}, isOpen: () => false, top: () => null },
    player: { pos: [0, 0, 0], dead: false, id: 'sheet', yaw: 0, pitch: 0 }, link: { send() {} }, openWin() { return null; },
    on(ev, fn) { (L[ev] = L[ev] || []).push(fn); return () => { L[ev] = L[ev].filter((f) => f !== fn); }; },
    emit(ev, x) { for (const fn of L[ev] || []) fn(x); } };
  const world = S.world = game.world = new World(game);
  world.viewDist = settings.graphics.view_distance || 7;
  world.init(reg, tex, scene);
  const env = S.env = game.env = new Environment(game);
  env.init(scene, camera);
  env.setClock({ tod: 13 / 24, paused: true, scale: 1, season: 'summer', season_p: 0.5, bright_night: false });
  env.setWeather({ kind: 'none', cloud: 0.1, precip: 0, speed: 2, wind: [1, 0], fog: 0, storm: 0, temp: 16, snow: 0, wet: 0 });
  // the hive's power in every device's tile, before the device manager reads it
  const pw = { day: 1, low: 0.1, dead: 0 }[o.mood];
  game.on('chunk', (c) => { for (const k in c.tiles) if (c.tiles[k].type === 'hdev') c.tiles[k].pw = pw; });
  const hub = S.hub = game.hollow = new HUB.Hollow(game);
  S.warm = new Set((renderer.info.programs || []).map((p) => unlit(p.cacheKey)));   // (the devices' own programs: the hub warms them all at its start)
  S.warmForms = new Set();
  if (hub.devices && hub.devices._warmScene) hub.devices._warmScene.traverse((x) => { if (x.material) S.warmForms.add(formKey(x, x.material)); });
  lap('world');
  // ---- the architecture, when the worktree has it
  for (const m of o.modules) {
    try {
      const keep = (P) => { if (m.racks) S.racks = P; else S.parts.push(P); };
      if (hub[m.key]) { keep({ name: m.file, part: hub[m.key], own: true }); continue; }
      const mod = await import('/js/hollow/' + m.file);
      const C = m.names.map((n) => mod[n]).find((f) => typeof f === 'function') || (typeof mod.default === 'function' ? mod.default : null);
      if (!C) { if (m.key !== 'hallsGreat') console.warn(m.file + ': no class exported as ' + m.names.join(', ') + ' or default (nothing drawn from it)'); continue; }   // (halls_great.js may be a table halls.js reads)
      const p = new C(game, hub, { tool: true, quality: o.quality });
      hub[m.key] = p;
      hub.parts.push(p);
      keep({ name: m.file, part: p });
    } catch (e) { console.error(m.file + ': ' + (e && e.stack || e)); }
  }
  if (!S.racks && hub.ways) S.racks = { name: 'ways.js', part: hub.ways, own: true };
  for (const P of S.parts) {               // (what each frame of it costs)
    P.ms = 0; P.n = 0; P.max = 0;
    if (typeof P.part.update !== 'function') continue;
    const u = P.part.update.bind(P.part);
    P.part.update = (dt, cam) => { const t0 = now(); try { return u(dt, cam); } finally { const d = now() - t0; P.ms += d; P.n++; if (d > P.max) P.max = d; } };
  }
  // ---- the hive's chunks; only the ones a camera sees are meshed
  S.wanted = new Set();
  const ready = world._neighboursReady.bind(world);
  world._neighboursReady = (c) => S.wanted.has(c.cx + ',' + c.cz) && ready(c);
  S.hiveChunks = [];
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [cx, cz] of meta.chunks) { x0 = Math.min(x0, cx); x1 = Math.max(x1, cx); z0 = Math.min(z0, cz); z1 = Math.max(z1, cz); }
  for (const [cx, cz, off, len] of meta.chunks) {
    world._ingest(cx, cz, bin.slice(off, off + len));
    if (cx > x0 && cx < x1 && cz > z0 && cz < z1) S.hiveChunks.push([cx, cz]);
  }
  lap('chunks');
  // ---- the messages a joining browser gets
  const id = meta.hive.id, on = pw > 0 ? 1 : 0, low = pw < 0.5 ? 0.4 : 1;
  hub.onMsg({ t: 'hollow', kind: 'hives', list: [{ id, name: meta.hive.name, x: meta.hive.x, z: meta.hive.z, visited: true, alive: o.mood !== 'dead' }] });
  if (o.ways) meta.plan.ways = o.ways;
  hub.onMsg(meta.plan);
  hub.onMsg({ t: 'hollow', kind: 'levels', hive: id, pw: [pw, pw, pw], band: ['full', 'full', 'full'], tq: on * low, sap: on * 0.8 * low, water: on * 0.8 * low, pneuma: on * 0.8 * low,
    haem: 0.6 * on, gel: 0.6 * on, serum: 0.6 * on, resin: 0.6 * on, belt: on * low });
  if (Array.isArray(meta.plan.ways)) {     // (how far each way has gone and how fast it goes, transport.md 3.5; without power it stands; the stores two thirds full)
    const w = {}, q = {}, runs = pw >= 0.3;
    meta.plan.ways.forEach((x, i) => { const v = runs ? (x.k || 1) * (0.35 + 0.9 * low) : 0; w[x.id] = [i * 7.31, v, v, 2.5, runs ? 'run' : 'halt']; for (const [res] of x.mix || []) q[res] = 14; });
    hub.onMsg({ t: 'hollow', kind: 'ways', hive: id, w, q, ride: [] });
  }
  if (hub.conduits && hub.conduits.buildNow) hub.conduits.buildNow();
  lap('conduits');
  S.build = {};
  for (const P of S.parts) {
    const t0 = now();
    try { if (typeof P.part.setQuality === 'function') P.part.setQuality(o.quality); if (typeof P.part.buildNow === 'function') P.part.buildNow(); } catch (e) { console.error(P.name + ' buildNow: ' + (e && e.stack || e)); }
    S.build[P.name] = Math.round(now() - t0);
  }
  lap('halls');
  if (S.racks) { racksNow(); lap('racks'); }
  return { laps: S.laps, build: S.build, parts: S.parts.map((p) => p.name), racks: S.racks ? S.racks.name : null };
};
function racksNow() {
  const p = S.racks && S.racks.part;
  if (p && typeof p.buildNow === 'function') try { p.buildNow(); } catch (e) { console.error(S.racks.name + ' buildNow: ' + (e && e.stack || e)); }
}

// ------------------------------------------------------------------------------------------------- the camera
// what is drawn where a body could stand (the devices' own pick boxes, the tanks' flasks): no view of this
// tool's own looks out of one
function bodies() {
  const L = [];
  for (const d of S.meta.devices) {
    const m = kindMeta(d.kind), a = -(d.f & 3) * Math.PI / 2, c = Math.round(Math.cos(a)), s = Math.round(Math.sin(a));
    for (const b of (m && m.pick) || []) {
      const xs = [b[0] * c + b[2] * s, b[3] * c + b[5] * s], zs = [-b[0] * s + b[2] * c, -b[3] * s + b[5] * c], X = d.a[0] + 0.5, Y = d.a[1], Z = d.a[2] + 0.5;
      L.push([X + Math.min(...xs), Y + b[1], Z + Math.min(...zs), X + Math.max(...xs), Y + b[4], Z + Math.max(...zs)]);
    }
  }
  for (const t of S.meta.plan.tanks || []) L.push([t.box[0], t.box[1], t.box[2], t.box[3] + 1, t.box[4] + 1, t.box[5] + 1]);
  return L;
}
const inBody = (x, y, z) => (S.bodies = S.bodies || bodies()).some((b) => x > b[0] - 0.5 && x < b[3] + 0.5 && y > b[1] - 0.2 && y < b[4] + 0.2 && z > b[2] - 0.5 && z < b[5] + 0.5);
const solid = (x, y, z) => PH.blockBoxes(S.world, Math.floor(x), y, Math.floor(z)).length > 0;
const free = (x, y, z) => !PH.collides(S.world, x, y - 1.0, z, 0.2, 1.2);
const aim = (c, t) => ({ pos: c, yaw: Math.atan2(c[0] - t[0], c[2] - t[2]), pitch: Math.atan2(t[1] - c[1], Math.hypot(t[0] - c[0], t[2] - c[2]) || 1e-6), look: t });
// a clear spot for the camera, exactly as tools/hollow_tour.mjs finds it (__clear); own: a view of this tool's, out of every body
function clear(p, t, ground, inward, own) {
  const dx = t[0] - p[0], dz = t[2] - p[2], L = Math.hypot(dx, dz), ux = L > 1e-6 ? dx / L : 0, uz = L > 1e-6 ? dz / L : 0;
  const steps = [];
  for (let d = 0; d <= L * inward + 1e-9; d += 0.5) steps.push(d);
  for (let d = -0.5; d >= -3; d -= 0.5) steps.push(d);
  for (const d of steps) {
    const x = p[0] + ux * d, z = p[2] + uz * d;
    let y = p[1];
    if (ground) {
      const f0 = Math.floor(p[1] - EYE);
      for (const k of [0, -1, -2, -3, -4, 1, 2]) {
        const by = f0 + k - 1;
        if (solid(x, by, z) && !solid(x, by + 1, z) && !solid(x, by + 2, z)) { y = by + 1 + EYE; break; }
      }
    }
    if (free(x, y, z) && !(own && inBody(x, y, z))) return { pos: [x, y, z], moved: Math.hypot(x - p[0], y - p[1], z - p[2]) };
  }
  return null;
}
// how far an eye at p sees toward t (through what is not opaque), up to it
function sight(p, t) {
  const d = Math.hypot(t[0] - p[0], t[1] - p[1], t[2] - p[2]);
  for (let s = 0.25; s < d; s += 0.25) {
    const k = s / d, id = S.world.get(Math.floor(p[0] + (t[0] - p[0]) * k), Math.floor(p[1] + (t[1] - p[1]) * k), Math.floor(p[2] + (t[2] - p[2]) * k));
    if (id > 0 && T.opaque[id]) return s;
  }
  return d;
}
// the corner of a hall that sees farthest across it, looking to the opposite one
function corner(b, y) {
  const sx = b[3] + 1 - b[0], sz = b[5] + 1 - b[2], inset = Math.max(0.8, Math.min(1.6, Math.min(sx, sz) / 4));
  const xs = [b[0] + inset, b[3] + 1 - inset], zs = [b[2] + inset, b[5] + 1 - inset];
  let best = null, bs = -1;
  for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
    const look = [xs[1 - i], y - 0.3, zs[1 - j]], fix = clear([xs[i], y, zs[j]], look, true, 0.45, true);
    if (!fix) continue;
    const s = sight(fix.pos, look) - fix.moved;
    if (s > bs + 0.5) { bs = s; best = Object.assign(aim(fix.pos, [look[0], fix.pos[1] - 0.3, look[2]]), { moved: fix.moved }); }
  }
  return best;
}

// a way through (a stair, a ramp, a spoke, a shaft's foot): the two ends of the longest clear look between places one can
// stand in, from one to the other and back - most of all where the look climbs with the way
function through(b, deck) {
  const spots = [], surf = S.meta.plan.surf, top = deck > 0 && Number.isFinite(surf) ? Math.min(b[4], surf) : b[4];     // (the ramp's box holds a piece of the courtyard: not that)
  for (let y = b[1]; y <= top; y++) for (let x = b[0]; x <= b[3]; x++) for (let z = b[2]; z <= b[5]; z++) {
    const e = [x + 0.5, y + EYE, z + 0.5];
    if (solid(e[0], y - 1, e[2]) && free(...e) && !inBody(...e)) spots.push(e);
  }
  if (spots.length < 2) return null;
  const up = b[4] - b[1] > 7 ? 6 : 1.6;               // (a stair or a ramp: along the climb, not across its landing)
  const far = (from) => spots.map((q) => [Math.hypot(q[0] - from[0], up * (q[1] - from[1]), q[2] - from[2]), q]).sort((a, c) => c[0] - a[0]);
  const ends = [far(spots[0])[0][1]];
  ends.push(far(ends[0])[0][1], spots[0], spots[spots.length - 1], spots[spots.length >> 1]);
  let best = null, bs = -1;
  for (const e of ends) for (const [d, q] of far(e).slice(0, 60)) {
    const t = [q[0], q[1] - 0.2, q[2]], see = sight(e, t), k = see >= Math.hypot(t[0] - e[0], t[1] - e[1], t[2] - e[2]) - 0.3 ? d : see * 0.6;
    if (k > bs) { bs = k; best = [e, q]; }
  }
  return best;
}

// a shaft nobody stands in: from the floor under it up into it, or from its top down
function shaft(b, down) {
  const cx = (b[0] + b[3] + 1) / 2, cz = (b[2] + b[5] + 1) / 2, top = [cx, b[4] - 0.5, cz];
  if (down) return Object.assign(aim(top, [cx + 0.4, b[1], cz]), { fixed: true });
  for (let r = 5; r >= 0; r -= 0.5) for (const [i, j] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
    const x = cx + i * r, z = cz + j * r;
    for (let y = b[1] - 1; y > Math.max(0, b[1] - 20); y--) {
      if (!solid(x, y, z)) continue;
      const e = [x, y + 1 + EYE, z], t = [cx, Math.min(b[4], b[1] + 5), cz];
      if (y < b[1] - 2 && free(e[0], e[1], e[2]) && !inBody(e[0], e[1], e[2]) && sight(e, t) >= Math.hypot(t[0] - e[0], t[1] - e[1], t[2] - e[2]) - 0.3) return aim(e, t);
      break;
    }
  }
  return null;
}

// ------------------------------------------------------------------------------------------------- the chunks in sight
const frustum = new THREE.Frustum(), M4 = new THREE.Matrix4(), box = new THREE.Box3();
function chunksSeen() {
  const cam = S.camera, ccx = Math.floor(cam.position.x) >> 4, ccz = Math.floor(cam.position.z) >> 4, R = S.world.viewDist + 0.5;
  M4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  frustum.setFromProjectionMatrix(M4);
  const list = [];
  for (const [cx, cz] of S.hiveChunks) {
    const dx = cx - ccx, dz = cz - ccz;
    if (dx * dx + dz * dz > R * R) continue;
    box.min.set(cx * 16, 0, cz * 16); box.max.set(cx * 16 + 16, CH, cz * 16 + 16);
    if ((Math.abs(dx) <= 1 && Math.abs(dz) <= 1) || frustum.intersectsBox(box)) list.push(cx + ',' + cz);
  }
  return list;
}
// the halls whose architecture this eye can see: a hall is built from its whole box and the light in it, so all of its
// chunks are meshed, in sight or not. The parts that can be told so (part.only) build these halls and no others
function hallsSeen(list) {
  const p = S.camera.position, D = S.hub.decks, P = D && D.plan ? D.plan(S.meta.hive.id) : null, ids = new Set(), keys = new Set(list);
  if (D && D.update) D.update(S.camera);
  for (const h of P ? P.halls : []) {
    const b = h.box, d = Math.hypot(Math.max(b[0] - p.x, 0, p.x - b[3] - 1), 2 * Math.max(b[1] - p.y, 0, p.y - b[4] - 1), Math.max(b[2] - p.z, 0, p.z - b[5] - 1));
    box.min.set(b[0] - 1, b[1] - 1, b[2] - 1); box.max.set(b[3] + 2, b[4] + 2, b[5] + 2);
    if (d > 60 || (d > 0 && !frustum.intersectsBox(box)) || (D.seenIn && !D.seenIn(P, h.deck))) continue;
    ids.add(h.id);
    for (let cx = (b[0] - 4) >> 4; cx <= (b[3] + 4) >> 4; cx++) for (let cz = (b[2] - 4) >> 4; cz <= (b[5] + 4) >> 4; cz++) keys.add(cx + ',' + cz);
  }
  for (const q of S.parts) if ('only' in q.part) q.part.only = ids;
  const have = new Set(S.hiveChunks.map((c) => c[0] + ',' + c[1]));
  return [...keys].filter((k) => have.has(k));
}
async function meshed(limit) {
  const list = S.parts.length ? hallsSeen(chunksSeen()) : chunksSeen(), w = S.world, t0 = now();
  for (const k of list) S.wanted.add(k);
  w.setCenter(S.camera.position.x, S.camera.position.z);
  for (;;) {
    w._schedule();
    let left = 0;
    for (const k of list) { const c = w.chunks.get(k); if (!c || !c.light || c.dirty || c.meshing) left++; }
    if (!left) return { n: list.length, left, ms: now() - t0 };
    if (now() - t0 > limit) return { n: list.length, left, ms: now() - t0 };
    await sleep(4);
  }
}
// every other chunk of the hive meshed meanwhile (a run of many halls needs them all)
window.__prefetch = () => { for (const [cx, cz] of S.hiveChunks) S.wanted.add(cx + ',' + cz); S.world._schedule(); };

function place(v) {
  const cam = S.camera, g = S.game;
  cam.position.set(v.pos[0], v.pos[1], v.pos[2]);
  cam.rotation.set(v.pitch, v.yaw, 0);
  cam.updateMatrixWorld(true);
  cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
  g.player.pos[0] = v.pos[0]; g.player.pos[1] = v.pos[1] - EYE; g.player.pos[2] = v.pos[2];
  g.player.yaw = v.yaw; g.player.pitch = v.pitch;
}
function frames(n, dt) {
  const { env, hub, camera } = S;
  for (let i = 0; i < n; i++) { env.update(dt, camera.position); hub.update(dt, camera); }
}
// the halls' light and air (the hub's mood) is laid a slice a frame and then faded in: a still waits until all of it is there
function moodIn() {
  const m = S.hub.mood; let n = 0;
  if (m && typeof m.on === 'number') for (let idle = 0; m.on < 1 && idle < 60 && n < 6000; n += 10) { const was = m.on; frames(10, DT); idle = m.on !== was || m._gen ? 0 : idle + 1; }
  return n;
}

// ------------------------------------------------------------------------------------------------- the numbers
// the architecture's own meshes in view: draws and triangles as three would draw them (its frustum test); its vertices in
// memory, in all and the most on one deck; its programs, and those of them no device has (three finds a program by its key)
const GEO = new Set(), SRC = new Map();
const srcId = (t) => { if (!SRC.has(t)) SRC.set(t, SRC.size); return SRC.get(t); };
// what makes three compile a program of its own: the material's sources and defines, and how it is drawn
const formKey = (x, m) => [srcId(m.vertexShader), srcId(m.fragmentShader), JSON.stringify(m.defines || {}), !!x.isInstancedMesh, !!(x.isInstancedMesh && x.instanceColor), !!m.vertexColors, m.side,
  m.transparent === false && m.blending === THREE.NormalBlending && !m.alphaToCoverage, !!m.premultipliedAlpha, !!x.isPoints, String(m.customProgramCacheKey ? m.customProgramCacheKey() : '')].join('|');
const formName = (x, m) => (x.name || x.type) + ' (' + [x.isInstancedMesh ? 'instanced' + (x.instanceColor ? ', a colour each' : '') : x.isPoints ? 'points' : 'a mesh', ...Object.keys(m.defines || {}),
  m.transparent ? 'see-through' : '', m.side === THREE.DoubleSide ? 'both sides' : m.side === THREE.BackSide ? 'the far side' : ''].filter(Boolean).join(', ') + ')';
// how a program's key (three r170: getProgramCacheKey) differs from the nearest one the devices have, in words
const KEYS = ('precision outputColorSpace envMapMode envMapCubeUVHeight mapUv alphaMapUv lightMapUv aoMapUv bumpMapUv normalMapUv displacementMapUv emissiveMapUv metalnessMapUv roughnessMapUv anisotropyMapUv clearcoatMapUv ' +
  'clearcoatNormalMapUv clearcoatRoughnessMapUv iridescenceMapUv iridescenceThicknessMapUv sheenColorMapUv sheenRoughnessMapUv specularMapUv specularColorMapUv specularIntensityMapUv transmissionMapUv thicknessMapUv combine fogExp2 ' +
  'sizeAttenuation morphTargetsCount morphAttributeCount numDirLights numPointLights numSpotLights numSpotLightMaps numHemiLights numRectAreaLights numDirLightShadows numPointLightShadows numSpotLightShadows ' +
  'numSpotLightShadowsWithMaps numLightProbes shadowMapType toneMapping numClippingPlanes numClipIntersection depthPacking').split(' ');
const BITS = [{ 1: 'instanced', 2: 'a colour an instance', 3: 'a morph an instance', 11: 'vertex colours', 12: 'vertex alphas', 13: 'uv1', 14: 'uv2', 15: 'uv3', 16: 'tangents', 19: 'batched', 21: 'batch colours' },
  { 0: 'scene fog', 1: 'fog', 2: 'flat', 5: 'skinned', 6: 'morphs', 9: 'premultiplied', 10: 'shadows', 11: 'both sides', 12: 'the far side', 14: 'dithered', 17: 'opaque', 21: 'alpha to coverage' }];
// (the number of the scene's lights is in a program's key, though none of the devices' reads three's lights: a form is the same in any light)
const LIGHTS = [KEYS.indexOf('numDirLights'), KEYS.indexOf('numLightProbes')];
const unlit = (k) => { const t = k.split(','), n = t.length - 4 - KEYS.length; for (let i = LIGHTS[0]; i <= LIGHTS[1]; i++) if (n + i >= 0) t[n + i] = '*'; return t.join(); };
function whyNew(key) {
  const cut = (k) => {
    const t = k.split(','), e = t.length, n = e - 4 - KEYS.length;
    return { src: t.slice(0, 2).join(), def: t.slice(2, Math.max(2, n)).join(' '), par: t.slice(n, n + KEYS.length), bits: [+t[e - 4], +t[e - 3]], own: t[e - 1] };
  };
  const a = cut(key); let best = null;
  for (const w of S.warm) {
    const b = cut(w), L = [];
    if (a.src !== b.src) L.push('sources of its own');
    if (a.def !== b.def) L.push('defines [' + a.def + '] for [' + b.def + ']');
    a.par.forEach((v, i) => { if (v !== b.par[i]) L.push(KEYS[i] + ' ' + (v || '-') + ' for ' + (b.par[i] || '-')); });
    for (let i = 0; i < 2; i++) for (let j = 0; j < 32; j++) if ((a.bits[i] ^ b.bits[i]) >>> j & 1) L.push((a.bits[i] >>> j & 1 ? 'with ' : 'without ') + (BITS[i][j] || 'bit ' + i + '.' + j));
    if (a.own !== b.own) L.push('a key of its own');
    const n = L.length + (a.src !== b.src ? 20 : 0);
    if (!best || n < best.n) best = { n, L };
  }
  return best ? best.L.join(', ') || 'the same key' : 'no device program known';
}
function archStats() {
  const o = { draws: 0, tris: 0, verts: 0, deckVerts: 0, meshes: 0, programs: 0, fresh: 0 }, decks = {}, keys = new Set(), forms = new Map();
  const D = S.hub.decks, P0 = D && D.plan ? D.plan(S.meta.hive.id) : null, deckOf = new Map(((P0 && P0.halls) || []).map((h) => ['hall:' + h.id, h.deck]));
  GEO.clear();
  M4.multiplyMatrices(S.camera.projectionMatrix, S.camera.matrixWorldInverse);
  frustum.setFromProjectionMatrix(M4);
  const walk = (x, vis, deck) => {
    vis = vis && x.visible;
    if (deckOf.has(x.name)) deck = deckOf.get(x.name);
    if ((x.isMesh || x.isPoints || x.isLine) && x.geometry) {
      const g = x.geometry, n = g.index ? g.index.count : g.attributes.position ? g.attributes.position.count : 0;
      o.meshes++;
      if (!GEO.has(g)) { const v = g.attributes.position ? g.attributes.position.count : 0; GEO.add(g); o.verts += v; decks[deck] = (decks[deck] || 0) + v; }
      for (const m of Array.isArray(x.material) ? x.material : [x.material]) {
        const q = m && S.renderer.properties.get(m).programs; if (!q) continue;
        for (const k of q.keys()) keys.add(unlit(k));
        const f = formKey(x, m);
        if (!S.warmForms.has(f) && !forms.has(f)) forms.set(f, formName(x, m));
      }
      if (vis && (!x.frustumCulled || frustum.intersectsObject(x))) {
        const dr = Math.min(n, Number.isFinite(g.drawRange.count) ? g.drawRange.count : n), inst = x.isInstancedMesh ? x.count : 1;
        if (dr > 0 && inst > 0) { o.draws += Array.isArray(x.material) ? Math.max(1, g.groups.length) : 1; if (x.isMesh) o.tris += dr / 3 * inst; }
      }
    }
    for (const c of x.children) walk(c, vis, deck);
  };
  for (const P of S.parts) { const g = P.part.group || P.part.root; if (g && g.isObject3D) walk(g, true, 0); }
  o.tris = Math.round(o.tris); o.deckVerts = Math.max(0, ...Object.values(decks));
  o.programs = keys.size; for (const k of keys) if (!S.warm.has(k)) o.fresh++;
  o.all = S.warm.size + o.fresh;
  if (o.fresh) { o.forms = [...forms.values()].slice(0, 12); o.why = [...keys].filter((k) => !S.warm.has(k)).map(whyNew); }
  return o;
}
// what of a group three would draw from here
function drawnOf(group) {
  const o = { draws: 0, tris: 0 };
  if (group && group.isObject3D) group.traverseVisible((x) => {
    const g = x.geometry, n = x.isInstancedMesh ? x.count : 1; if (!(x.isMesh || x.isPoints || x.isLine) || !g || !n || (x.frustumCulled && !frustum.intersectsObject(x))) return;
    const c = g.index ? g.index.count : g.attributes.position ? g.attributes.position.count : 0, k = Math.min(c, Number.isFinite(g.drawRange.count) ? g.drawRange.count : c);
    if (k > 0) { o.draws++; if (x.isMesh) o.tris += k / 3 * n; }
  });
  o.tris = Math.round(o.tris);
  return o;
}
let PX = null;
function luma() {
  const gl = S.renderer.getContext(), w = S.o.W, h = S.o.H;
  if (!PX) PX = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, PX);
  const hist = new Uint32Array(256);
  let sum = 0;
  for (let i = 0; i < PX.length; i += 4) { const L = 0.2126 * PX[i] + 0.7152 * PX[i + 1] + 0.0722 * PX[i + 2]; sum += L; hist[Math.min(255, L + 0.5 | 0)]++; }
  const n = w * h, q = (f) => { let a = 0; for (let i = 0; i < 256; i++) { a += hist[i]; if (a >= f * n) return i / 255; } return 1; };
  return { mean: +(sum / n / 255).toFixed(4), p5: +q(0.05).toFixed(3), p50: +q(0.5).toFixed(3), p95: +q(0.95).toFixed(3) };
}

// ------------------------------------------------------------------------------------------------- a shot
window.__shot = async (s) => {
  const t0 = now(), rec = { notes: [] };
  let v = null;
  if (s.through) {
    const w = through(s.box, s.deck), back = s.through === 'back';
    v = !w ? shaft(s.box, back) : back ? aim(w[1], [w[0][0], w[0][1] - 0.2, w[0][2]]) : aim(w[0], [w[1][0], w[1][1] - 0.2, w[1][2]]);
    if (!w) rec.notes.push(v ? (back ? 'nowhere to stand in it: from its top down' : 'nowhere to stand in it: from the floor below') : 'nowhere to stand in it or under it');
  }
  if (s.corner) { v = corner(s.box, s.y); if (v) rec.moved = +v.moved.toFixed(2); else rec.notes.push('no clear corner'); }
  if (!v) {
    const fix = clear(s.pos, s.look, !!s.ground, s.fixedAim ? 0.4 : 0.8);
    if (!fix) rec.notes.push('no clear spot for the camera here (inside the walls all the way in)');
    v = !fix || fix.moved <= 0.05 ? { pos: s.pos, yaw: s.yaw, pitch: s.pitch } : s.fixedAim ? { pos: fix.pos, yaw: s.yaw, pitch: s.pitch } : aim(fix.pos, s.look);
    if (fix && fix.moved > 0.05) rec.moved = +fix.moved.toFixed(2);
  }
  rec.pos = v.pos.map((x) => +x.toFixed(2)); rec.yaw = +v.yaw.toFixed(3); rec.pitch = +v.pitch.toFixed(3);
  window.__seed(s.seed || 7);
  place(v);
  const m = await meshed(120000);
  if (m.left) rec.notes.push(m.left + ' chunks not meshed in time');
  const t1 = now();
  // the architecture of the halls in sight, built at once (in the game: a slice a frame)
  for (const P of S.parts) if (typeof P.part.buildNow === 'function') { try { P.part.buildNow(); } catch (e) { console.error(P.name + ' buildNow: ' + (e && e.stack || e)); } }
  racksNow();
  const tb = now();
  // the hub's cheap level is a matter of slow frames (index.js _surfaces): brought about once, by slow frames, and kept
  const low = S.o.quality === 'low';
  if (low && !S.low) { frames(170, 0.05); S.low = true; }
  const mf = moodIn(); if (S.hub.mood && typeof S.hub.mood.on === 'number' && S.hub.mood.on < 1) rec.notes.push('the mood is ' + Math.round(S.hub.mood.on * 100) + ' % on after ' + mf + ' frames');
  for (const P of S.parts) { P.ms = 0; P.n = 0; P.max = 0; }
  frames(s.steps || 80, low ? 0.03 : DT);
  const t2 = now();
  S.renderer.info.autoReset = true;
  S.renderer.render(S.scene, S.camera);
  const info = S.renderer.info;
  { const n = new Map(); for (const p of info.programs || []) { const k = unlit(p.cacheKey); n.set(k, (n.get(k) || 0) + 1); } rec.twice = [...n.values()].filter((v) => v > 1).length; }
  rec.draws = info.render.calls; rec.tris = info.render.triangles; rec.programs = info.programs ? info.programs.length : 0;
  rec.luma = luma();
  const t3 = now();
  rec.arch = archStats();
  if (S.racks) rec.racks = drawnOf(S.racks.part.group || S.racks.part.root);
  rec.upd = S.parts.map((P) => ({ part: P.name, ms: +(P.n ? P.ms / P.n : 0).toFixed(3), max: +P.max.toFixed(2) }));
  if (IO.thumb) S.thumbs.set(s.name, await IO.thumb(S.renderer.domElement, S.o.TW, S.o.TH));
  await IO.save(s.name, S.renderer.domElement, PX, S.o.W, S.o.H);
  rec.ms = { mesh: Math.round(t1 - t0), chunks: m.n, build: Math.round(tb - t1), frames: Math.round(t2 - tb), draw: Math.round(t3 - t2), save: Math.round(now() - t3) };
  rec.lowLevel = !!S.hub._sheenLow;
  return rec;
};

// ------------------------------------------------------------------------------------------------- a sheet
// cells: [{img: a shot's name (this run's) or a url, label, sub, bad}], in rows of cols
window.__sheet = async ({ file, title, cells, cols }) => {
  const { TW, TH } = S.o, pad = 6, lab = 34, top = 30;
  const rows = Math.ceil(cells.length / cols), cv = document.createElement('canvas');
  cv.width = cols * (TW + pad) + pad; cv.height = top + rows * (TH + lab + pad) + pad;
  const c = cv.getContext('2d');
  c.fillStyle = '#16181a'; c.fillRect(0, 0, cv.width, cv.height);
  c.fillStyle = '#e8e6d8'; c.font = '15px sans-serif'; c.textBaseline = 'middle';
  c.fillText(title, pad, top / 2);
  for (let i = 0; i < cells.length; i++) {
    const e = cells[i], x = pad + (i % cols) * (TW + pad), y = top + Math.floor(i / cols) * (TH + lab + pad);
    let img = e.img ? S.thumbs.get(e.img) : null;
    if (!img && e.url) { try { const r = await fetch(e.url); if (r.ok) img = await createImageBitmap(await r.blob()); } catch (err) { /* no such picture */ } }
    c.fillStyle = '#000'; c.fillRect(x, y, TW, TH);
    if (img) c.drawImage(img, x, y, TW, TH);
    c.font = '13px sans-serif'; c.fillStyle = e.bad ? '#ff8a7a' : '#f0e6b0'; c.fillText(e.label, x + 2, y + TH + 10, TW - 4);
    c.font = '12px sans-serif'; c.fillStyle = e.bad ? '#ff8a7a' : '#a8b0a8'; c.fillText(e.sub || '', x + 2, y + TH + 25, TW - 4);
  }
  const blob = await new Promise((r) => cv.toBlob(r, 'image/jpeg', 0.9));
  await fetch('/__out/' + file, { method: 'POST', body: blob });
  return [cv.width, cv.height];
};
window.__shaderErrors = () => S.shaderErrors;
window.__ready = true;
`;

// ---------------------------------------------------------------------------------------------- the shots
// the standing points of tools/hollow_tour.mjs (deckShots), and a corner view a hall (its spot found in the page)
const EYE = 1.62;
const aim = (c, t) => ({ pos: c, yaw: Math.atan2(c[0] - t[0], c[2] - t[2]), pitch: Math.atan2(t[1] - c[1], Math.hypot(t[0] - c[0], t[2] - c[2]) || 1e-6), look: t });
// the rooms between the halls (seen from end to end, by name only); whatever else a plan has, a kind of room made after this tool
// included, is a hall. (The courtyard is a `yard` too: the one above ground)
const BETWEEN = ['throat', 'spoke', 'stair', 'shaft', 'corridor', 'alcove'];
const isHall = (h) => !BETWEEN.includes(h.kind) && !(h.kind === 'yard' && !(h.deck > 0));
function deckShots(plan, deck) {
  const shots = [], D = (plan.decks || []).find((d) => d.id === deck);
  if (!D) return shots;
  const feet = D.y0, eye = feet + EYE, col = (plan.wells || []).find((w) => w.id === 'column');
  const axis = col ? [(col.box[0] + col.box[3] + 1) / 2, (col.box[2] + col.box[5] + 1) / 2] : [(plan.ext[0] + plan.ext[2]) / 2, (plan.ext[1] + plan.ext[3]) / 2];
  const halls = (plan.halls || []).filter((h) => h.deck === deck);
  const center = (b) => [(b[0] + b[3] + 1) / 2, (b[2] + b[5] + 1) / 2];
  for (const h of halls.filter(isHall)) {
    const b = h.box, c = center(b), sx = b[3] + 1 - b[0], sz = b[5] + 1 - b[2], inset = Math.max(0.8, Math.min(1.6, Math.min(sx, sz) / 4));
    const dx = axis[0] - c[0], dz = axis[1] - c[1];
    const cam = Math.abs(dx) / sx > Math.abs(dz) / sz ? [dx > 0 ? b[3] + 1 - inset : b[0] + inset, c[1]] : [c[0], dz > 0 ? b[5] + 1 - inset : b[2] + inset];
    const y = Math.max(b[1], feet) + EYE;
    shots.push(Object.assign({ name: `deck${deck}_hall_${h.id}`, view: 'tour', deck, hall: h.id, title: h.name, ground: true }, aim([cam[0], y, cam[1]], [c[0], y - 0.4, c[1]])));
    shots.push(Object.assign({ name: `deck${deck}_corner_${h.id}`, view: 'corner', deck, hall: h.id, title: h.name + ', from a corner', ground: true, corner: true, box: b, y }, aim([cam[0], y, cam[1]], [c[0], y - 0.4, c[1]])));
  }
  const th = halls.find((x) => x.kind === 'throat' || /^throat/.test(x.id));
  if (th) {
    const b = th.box, sx = b[3] + 1 - b[0], sz = b[5] + 1 - b[2], c = center(b), y = Math.max(b[1], feet) + EYE;
    const from = sx >= sz ? [b[0] + 1, c[1]] : [c[0], b[2] + 1], to = sx >= sz ? [b[3], c[1]] : [c[0], b[5]];
    shots.push(Object.assign({ name: `deck${deck}_throat`, view: 'tour', deck, hall: th.id, title: th.name, ground: true }, aim([from[0], y, from[1]], [to[0], y - 0.3, to[1]])));
    const r = Math.min(sx, sz) / 2 - 2, [p, q] = [3.6, 4.2].map((a) => [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r]);      // (the middle of the ring, between two spokes)
    shots.push(Object.assign({ name: `deck${deck}_corner_${th.id}`, view: 'corner', deck, hall: th.id, title: th.name + ', along its curve', ground: true }, aim([p[0], y, p[1]], [q[0], y + 1, q[1]])));
  }
  if (col) {
    const ang = deck * 1.9, r = 6.4, p = [axis[0] + Math.sin(ang) * r, eye, axis[1] + Math.cos(ang) * r], inn = aim(p, [axis[0], eye - 0.2, axis[1]]), hall = 'column_d' + deck;
    shots.push(Object.assign({ name: `deck${deck}_column_in`, view: 'tour', deck, hall, title: 'the column landing, looking in', ground: true }, inn));
    shots.push({ name: `deck${deck}_column_up`, view: 'tour', deck, hall, title: 'looking up', pos: p, yaw: inn.yaw, pitch: 1.15, look: inn.look, fixedAim: true, ground: true });
    shots.push({ name: `deck${deck}_column_down`, view: 'tour', deck, hall, title: 'looking down', pos: p, yaw: inn.yaw, pitch: -1.15, look: inn.look, fixedAim: true, ground: true });
  }
  return shots;
}
function chosen(plan) {
  if (args.cams) {
    const C = JSON.parse(fs.readFileSync(args.cams, 'utf8')), L = [];
    for (const w of WANT) for (const n in C) {
      const c = C[n]; if (!(n === w || c.hall === w || w === 'all')) continue; const h = plan.halls.find((q) => q.id === c.hall); if (!h) { console.log('no hall ' + c.hall); continue; }
      const b = h.box, at = (q) => [b[0] + (b[3] + 1 - b[0]) * q[0], b[1] + q[1], b[2] + (b[5] + 1 - b[2]) * q[2]];
      L.push(Object.assign({ name: n, view: 'cam', deck: h.deck, hall: h.id, title: h.name }, aim(at(c.p), at(c.t))));
    }
    if (!args.tour) return L; return [...L, ...chosen0(plan)];
  }
  return chosen0(plan);
}
function chosen0(plan) {
  const all = [1, 2, 3].flatMap((d) => deckShots(plan, d)), known = new Set();
  const hit = (s, w) => w === 'all' || w === s.hall || w === s.name || w === 'deck' + s.deck || (w === 'column' && /^column_/.test(s.hall)) || (w === 'throat' && /_throat/.test(s.name));
  const list = all.filter((s) => { const w = WANT.filter((x) => hit(s, x)); w.forEach((x) => known.add(x)); return w.length && (VIEWS.has(s.view) || WANT.includes(s.name)); });
  // (a name with a * at its end: every room whose id begins so. The ways between the halls: seen from end to end)
  for (const w of WANT) {
    if (known.has(w)) continue;
    const m = plan.halls.filter((h) => h.id === w || (w.endsWith('*') && h.id.startsWith(w.slice(0, -1)))), mine = new Set(m.map((h) => h.id));
    const L = all.filter((s) => mine.has(s.hall) && VIEWS.has(s.view)), had = new Set(all.map((s) => s.hall));
    for (const h of m) if (!had.has(h.id)) for (const t of ['through', 'back']) {
      const c = [(h.box[0] + h.box[3] + 1) / 2, h.box[1] + EYE, (h.box[2] + h.box[5] + 1) / 2];
      L.push(Object.assign({ name: `deck${h.deck}_${t}_${h.id}`, view: t, deck: h.deck, hall: h.id, title: h.name + (t === 'back' ? ', back' : ', through'), box: h.box, through: t, ground: true }, aim(c, [c[0] + 1, c[1], c[2]])));
    }
    if (L.length) { known.add(w); for (const s of L) if (!list.includes(s)) list.push(s); }
  }
  const bad = WANT.filter((w) => !known.has(w));
  if (bad.length) console.log(`no such hall in this hive: ${bad.join(', ')} (it has: ${plan.halls.map((h) => h.id).join(' ')})`);
  return list;
}

// where the racks run (--ways), as the plan message carries it (transport.md 3.1): its own `ways`, else a fixture's, or null
function waysFor(meta) {
  const P = meta.plan, file = WAYS && (fs.statSync(WAYS).isDirectory() ? path.join(WAYS, `fixture_${SIZE}.json`) : WAYS), none = (why) => { console.log(`no racks: ${why}`); return null; };
  if (!fs.existsSync(path.join(WEB, 'js', 'hollow', 'ways.js'))) return none(`${WEB} has no js/hollow/ways.js`);
  if (Array.isArray(P.ways) && P.ways.length) return P.ways;
  if (!file) return none('this plan has no ways (a fixture: --ways <file or folder>)');
  if (DOCTRINE !== 'harvest' || SEED !== 1234 || ROT) return none('a fixture is of the hive harvest 1234 alone, unturned');
  if (!fs.existsSync(file)) return none(`there is no ${file}`);
  const list = JSON.parse(fs.readFileSync(file, 'utf8')).local_ways, ring = P.halls.find((h) => h.kind === 'throat');
  if (!Array.isArray(list) || !ring) return none(ring ? `${file} has no local_ways` : 'this plan has no ring');
  // (the plan's own frame starts at the corner of the ring's box, on the ground's surface)
  const o = [ring.box[0], P.surf, ring.box[2]], at = (p) => p && [p[0] + o[0], p[1] + o[1], p[2] + o[2], ...p.slice(3)], all = (L, f) => (L || []).map(f);
  return list.map((w) => ({ ...w, pts: all(w.pts, at), wheels: all(w.wheels, at), hatch: all(w.hatch, (h) => ({ ...h, p: at(h.p) })), st: all(w.st, (q) => ({ ...q, p: at(q.p), stand: at(q.stand) })) }));
}

// ---------------------------------------------------------------------------------------------- where it is drawn
// both views answer call(name, arg) (a function of the page code) and close()
const NOISE = /GPU stall|swiftshader|Automatic fallback|GL Driver Message|WebGL: too many errors|THREE\.WebGLRenderer: KHR_parallel_shader_compile/i;
const OPTIONAL = /^ \/js\/hollow\/(halls|ways)\w*\.js$/;  // (a module of the halls' or the racks' another one asks for: it may not be there yet)
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
async function browserView(dumpDir, errors, ignored) {
  const server = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (req.method === 'POST' && u.startsWith('/__out/')) {
      const name = path.basename(u), parts = [];
      req.on('data', (d) => parts.push(d));
      req.on('end', () => { fs.writeFileSync(path.join(out, name), Buffer.concat(parts)); res.writeHead(200); res.end('ok'); });
      return;
    }
    if (u === '/' || u === '/index.html') { res.writeHead(200, { 'Content-Type': 'text/html' }); res.end(HTML); return; }
    if (u === '/__tool/page.js') { res.writeHead(200, { 'Content-Type': 'text/javascript' }); res.end(PAGE); return; }
    if (u === '/favicon.ico') { res.writeHead(204); res.end(); return; }
    const [base, rel] = u.startsWith('/__dump/') ? [dumpDir, u.slice(8)] : u.startsWith('/__cmp/') && COMPARE ? [COMPARE, u.slice(7)] : [WEB, u.slice(1)];
    const f = path.join(base, rel);
    if (!f.startsWith(base + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    fs.createReadStream(f).pipe(res);
  });
  await new Promise((r) => server.listen(+(args.port || 0), '127.0.0.1', r));
  const { chromium } = createRequire(import.meta.url)('playwright');
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--disable-accelerated-2d-canvas'] });
  const close = async () => { await browser.close().catch(() => null); server.close(); };
  try {
    const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    page.on('console', (m) => {
      const s = m.text(), u = /Failed to load resource/.test(s) ? ' ' + String((m.location() || {}).url || '').replace(/^https?:\/\/[^/]+/, '') : '';
      if (m.type() !== 'error' && m.type() !== 'warning') return;
      (NOISE.test(s) || OPTIONAL.test(u) ? ignored : errors).push(`${m.type()}: ${s}${u}`.slice(0, 1200));
    });
    page.on('pageerror', (e) => errors.push('pageerror: ' + (e && e.stack || e)));
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
    return { call: (name, arg) => page.evaluate(([n, a]) => window[n](a), [name, arg]), sheet: (o) => page.evaluate((x) => window.__sheet(x), o), gone: () => page.isClosed(), close };
  } catch (e) { await close(); throw e; }
}

// the same page code in this process: the web modules through Node's module hooks, the mesher in worker threads, a DOM as
// far as the world, the sky and the hub ask of one (its canvases know solid rectangles, which is what the motes' and the
// sun's sprites are made of; text and strokes stay blank)
const MODULE_HOOKS = (web, reg, toUrl) => {
  const base = toUrl(web).href;
  reg({
    resolve(s, c, next) {
      if (s === 'three') return { url: base + '/lib/three.module.min.js', shortCircuit: true, format: 'module' };
      if (/^\/(js|lib)\//.test(s)) return { url: base + s, shortCircuit: true, format: 'module' };
      return next(s, c);
    },
    load(u, c, next) { return u.startsWith(base + '/') ? next(u, { ...c, format: 'module' }) : next(u, c); },
  });
};
const WORKER_SRC = `const { parentPort, workerData } = require('node:worker_threads');
(${MODULE_HOOKS})(workerData.web, require('node:module').registerHooks, require('node:url').pathToFileURL);
const early = [];
globalThis.self = { postMessage: (m, t) => parentPort.postMessage(m, t) };
parentPort.on('message', (m) => { if (self.onmessage) self.onmessage({ data: m }); else early.push(m); });
import(workerData.url).then(() => { for (const m of early.splice(0)) self.onmessage({ data: m }); });`;
function writePng(file, w, h, px) {                  // (px: RGBA, bottom row first, as readPixels gives it)
  const raw = Buffer.alloc((w * 3 + 1) * h);
  for (let y = 0, o = 0; y < h; y++) { o++; for (let i = (h - 1 - y) * w * 4, e = i + w * 4; i < e; i += 4) { raw[o++] = px[i]; raw[o++] = px[i + 1]; raw[o++] = px[i + 2]; } }
  const chunk = (type, d) => { const l = Buffer.alloc(4), td = Buffer.concat([Buffer.from(type), d]), c = Buffer.alloc(4); l.writeUInt32BE(d.length); c.writeUInt32BE(zlib.crc32(td) >>> 0); return Buffer.concat([l, td, c]); };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 2;
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw, { level: 3 })), chunk('IEND', Buffer.alloc(0))]));
}
const SHEET_PY = String.raw`
import json, os, sys
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit(3)
o = json.load(sys.stdin)
TW, TH, cols, cells = o["TW"], o["TH"], o["cols"], o["cells"]
pad, lab, top = 6, 34, 30
rows = -(-len(cells) // cols)
im = Image.new("RGB", (cols * (TW + pad) + pad, top + rows * (TH + lab + pad) + pad), (22, 24, 26))
d = ImageDraw.Draw(im)
def font(n):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", n)
    except OSError:
        return ImageFont.load_default()
f15, f13, f12 = font(15), font(13), font(11)
d.text((pad, 7), o["title"], fill=(232, 230, 216), font=f15)
for i, c in enumerate(cells):
    x, y = pad + (i % cols) * (TW + pad), top + (i // cols) * (TH + lab + pad)
    if c.get("path") and os.path.exists(c["path"]):
        im.paste(Image.open(c["path"]).convert("RGB").resize((TW, TH), Image.LANCZOS), (x, y))
    bad = c.get("bad")
    d.text((x + 2, y + TH + 2), c["label"], fill=(255, 138, 122) if bad else (240, 230, 176), font=f13)
    d.text((x + 2, y + TH + 18), c.get("sub") or "", fill=(255, 138, 122) if bad else (168, 176, 168), font=f12)
im.save(o["file"], quality=90)
`;
async function nativeView(dumpDir, errors) {
  for (const f of ['webgl2.mjs']) if (!fs.existsSync(path.join(NATIVE, f))) fail(`--native ${NATIVE}: no ${f} there`);
  // (Mesa keeps the shaders it has compiled: the next run's first picture comes sooner. Read when its library is loaded)
  if (!process.env.MESA_SHADER_CACHE_DIR) { process.env.MESA_SHADER_CACHE_DIR = path.join(cache, 'mesa'); fs.mkdirSync(process.env.MESA_SHADER_CACHE_DIR, { recursive: true }); }
  const { makeCanvas } = await import(pathToFileURL(path.join(NATIVE, 'webgl2.mjs')).href);
  const { canvas, gl } = await makeCanvas(W, H);
  const colour = (s) => {
    const m = /^#([0-9a-f]{3,8})$/i.exec(s), n = /^rgba?\(([^)]*)\)$/i.exec(s);
    if (m) { const h = m[1].length < 6 ? [...m[1]].map((c) => c + c).join('') : m[1]; return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)).concat(1); }
    if (n) { const v = n[1].split(',').map(Number); return [v[0], v[1], v[2], v[3] === undefined ? 1 : v[3]]; }
    return null;
  };
  class Ctx {
    constructor(c) { this.canvas = c; this.fillStyle = '#000'; }
    fillRect(x, y, w, h) {
      const c = typeof this.fillStyle === 'string' ? colour(this.fillStyle) : null, C = this.canvas, d = C._pixels();
      if (!c || !c[3]) return;
      for (let j = Math.max(0, Math.round(y)); j < Math.min(C.height, Math.round(y + h)); j++) for (let i = Math.max(0, Math.round(x)); i < Math.min(C.width, Math.round(x + w)); i++) {
        const k = (j * C.width + i) * 4, a0 = d[k + 3] / 255, a = c[3] + a0 * (1 - c[3]);
        for (let q = 0; q < 3; q++) d[k + q] = Math.round((c[q] * c[3] + d[k + q] * a0 * (1 - c[3])) / a);
        d[k + 3] = Math.round(a * 255);
      }
    }
    clearRect() { this.canvas._pixels().fill(0); }
    measureText(s) { return { width: String(s).length * 7 }; }
    getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
    createImageData(w, h) { return this.getImageData(0, 0, w, h); }
    createRadialGradient() { return { addColorStop() {} }; }
    createLinearGradient() { return { addColorStop() {} }; }
  }
  const DUMB = 'save restore translate rotate scale setTransform beginPath closePath moveTo lineTo arc arcTo ellipse rect quadraticCurveTo bezierCurveTo fill stroke clip fillText strokeText strokeRect drawImage putImageData setLineDash';
  for (const n of DUMB.split(' ')) Ctx.prototype[n] = function () {};
  class El {
    constructor(tag) {
      this.tagName = String(tag).toUpperCase(); this.style = {}; this.children = []; this.dataset = {};
      this.classList = { add() {}, remove() {}, toggle() {}, contains: () => false };
      if (tag === 'canvas') { this.width = 300; this.height = 150; }
    }
    getContext(k) { return k === '2d' ? (this._c = this._c || new Ctx(this)) : null; }
    _pixels() { const n = this.width * this.height * 4; if (!this._d || this._d.length !== n) this._d = new Uint8Array(n); return this._d; }
    appendChild(c) { this.children.push(c); return c; }
    getBoundingClientRect() { return { left: 0, top: 0, width: 0, height: 0 }; }
    getAttribute() { return null; } querySelector() { return null; } querySelectorAll() { return []; }
  }
  for (const n of ['append', 'remove', 'removeChild', 'addEventListener', 'removeEventListener', 'setAttribute', 'removeAttribute']) El.prototype[n] = function () {};
  let s = 1;
  const g = globalThis;
  const kept = new Map();
  Object.assign(g, {
    window: g, innerWidth: W, innerHeight: H, devicePixelRatio: 1, HTMLElement: El, Image: class {}, requestAnimationFrame: () => 0, cancelAnimationFrame() {}, addEventListener() {}, removeEventListener() {},
    location: { href: 'http://local/', host: 'local', protocol: 'http:', search: '' }, matchMedia: () => ({ matches: false, addEventListener() {} }),
    localStorage: { getItem: (k) => (kept.has(k) ? kept.get(k) : null), setItem: (k, v) => kept.set(k, String(v)), removeItem: (k) => kept.delete(k) },
    document: { createElement: (t) => new El(t), createElementNS: (n, t) => new El(t), getElementById: (k) => (k === 'g' ? canvas : null),
      body: new El('body'), head: new El('head'), documentElement: new El('html'), addEventListener() {}, removeEventListener() {},
      querySelector: () => null, querySelectorAll: () => [], fonts: { ready: Promise.resolve(), load: async () => [] } },
    Worker: class {
      constructor(url) {
        this.w = new NodeWorker(WORKER_SRC, { eval: true, workerData: { web: WEB, url: String(url) } });
        this.w.on('message', (d) => this.onmessage && this.onmessage({ data: d }));
        this.w.on('error', (e) => { errors.push('mesher worker: ' + (e && e.stack || e)); if (this.onerror) this.onerror(e); });
        this.w.unref();
      }
      postMessage(m, transfer) { this.w.postMessage(m, transfer); }
      terminate() { this.w.terminate(); }
    },
    __seed: (n) => { s = (n >>> 0) || 1; },
    __IO: {
      json: async (n) => JSON.parse(fs.readFileSync(path.join(dumpDir, n), 'utf8')),
      bin: async (n) => { const b = fs.readFileSync(path.join(dumpDir, n)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); },
      save: async (name, cv, px, w, h) => writePng(path.join(out, name + '.png'), w, h, px),
    },
  });
  Math.random = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  canvas.getContext = () => gl;
  for (const [k, lv] of [['warn', 'warning'], ['error', 'error']]) console[k] = (...a) => { const x = a.map((v) => (v && v.stack) || String(v)).join(' '); if (!NOISE.test(x)) errors.push(`${lv}: ${x}`.slice(0, 1200)); };
  MODULE_HOOKS(WEB, registerHooks, pathToFileURL);
  await import('data:text/javascript;base64,' + Buffer.from(PAGE).toString('base64'));
  let noSheets = false;
  const sheet = async (o) => {
    if (noSheets) return null;
    const cells = o.cells.map((c) => ({ ...c, path: c.url ? path.join(COMPARE, path.basename(c.url)) : path.join(out, c.img + '.png') }));
    const r = spawnSync('python3', ['-B', '-c', SHEET_PY], { input: JSON.stringify({ ...o, cells, file: path.join(out, o.file), TW: 480, TH: Math.round(480 * H / W) }), encoding: 'utf8' });
    if (r.status !== 0) { noSheets = true; console.log('no contact sheets here: ' + (r.status === 3 ? 'Python has no PIL' : (r.stderr || '').slice(-400)) + ' (index.html shows every shot)'); }
    return null;
  };
  return { call: (name, arg) => g[name](arg), sheet, gone: () => false, close: async () => {} };
}

// ---------------------------------------------------------------------------------------------- the run
const WEB = typeof args.web === 'string' ? path.resolve(args.web) : path.join(ROOT, 'web');
if (!fs.existsSync(path.join(WEB, 'js', 'hollow', 'index.js'))) fail(`${WEB} is no web folder of the game`);
// the numbers in words, and the page that shows them beside the pictures
const K = (n) => Math.round(n / 1000) + 'k';
const lumaOf = (r) => `luma ${r.luma.mean.toFixed(3)} (${r.luma.p5.toFixed(2)}..${r.luma.p95.toFixed(2)})`;
function indexPage(report, timing) {
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const over = (r) => r.over || [], told = (r) => `${lumaOf(r)}, ${r.draws} draws, ${r.tris} triangles, halls ${r.arch.draws} / ${r.arch.tris}; ${over(r).join(', ')} ${r.notes.join('; ')}`;
  const figure = (r) => `<figure><img src="${r.name}.png" loading="lazy"><figcaption${over(r).length || r.error ? ' class="bad"' : ''}>${esc(r.name)} - ${esc(r.title)}<br>${esc(r.error || told(r))}</figcaption></figure>`;
  return `<!doctype html><meta charset="utf-8"><title>${esc(`${SIZE} ${DOCTRINE} ${SEED}`)}</title>
<style>body{background:#16181a;color:#ddd;font:14px sans-serif}figure{display:inline-block;margin:6px;width:620px}img{width:100%}.bad{color:#ff8a7a}</style>
<h1>${esc(`${SIZE} ${DOCTRINE} ${SEED}, ${MOOD}, ${QUALITY}`)}</h1><p>mean luma ${report.meanLuma}; ${report.errors.length} browser errors; ${esc(JSON.stringify(timing))}</p>
${report.errors.map((e) => `<pre class="bad">${esc(e)}</pre>`).join('')}${report.shots.map(figure).join('\n')}`;
}

async function main() {
  let t = Date.now();
  const dump = hiveDump();
  lap('dump', t);
  if (args['dump-only']) { console.log(`dump: ${dump.dir}${dump.cached ? ' (cached)' : ` (${timing.dump} s)`}`); return; }
  const meta = JSON.parse(fs.readFileSync(path.join(dump.dir, 'meta.json'), 'utf8'));
  const shots = chosen(meta.plan);
  if (!shots.length) fail('nothing to draw');
  const modules = args['no-halls'] ? [] : [{ key: 'halls', file: 'halls.js', names: ['Halls'] }, { key: 'hallsGreat', file: 'halls_great.js', names: ['GreatHalls', 'HallsGreat'] }]
    .filter((m) => fs.existsSync(path.join(WEB, 'js', 'hollow', m.file)));
  const ways = WAYS === null ? null : waysFor(meta);
  if (ways) modules.push({ key: 'ways', file: 'ways.js', names: ['Ways'], racks: true });
  const errors = [], ignored = [];
  t = Date.now();
  const view = NATIVE ? await nativeView(dump.dir, errors) : await browserView(dump.dir, errors, ignored);
  lap('open', t);
  const report = { tool: TOOL, root: ROOT, size: SIZE, doctrine: DOCTRINE, seed: SEED, rot: ROT, mood: MOOD, quality: QUALITY, drawn: NATIVE ? 'node' : 'browser', res: [W, H], hive: meta.hive, budget: BUDGET, shots: [] };
  let init = null, broken = false;
  try {
    t = Date.now();
    init = await view.call('__init', { W, H, TW: 480, TH: Math.round(480 * H / W), mood: MOOD, quality: QUALITY, modules, ways });
    lap('init', t);
    console.log(`${meta.hive.name}: ${SIZE} ${DOCTRINE} ${SEED}${dump.cached ? ' (dump cached)' : ` (dump ${timing.dump} s)`}, architecture: ${init.parts.join(', ') || 'none'}${init.racks ? `, the racks: ${init.racks}` : ''}; ${shots.length} shots`);
    if (shots.length > 8) await view.call('__prefetch');
    for (const [i, s] of shots.entries()) {
      const rec = { name: s.name, deck: s.deck, hall: s.hall, title: s.title, view: s.view };
      const t1 = Date.now();
      try {
        Object.assign(rec, await view.call('__shot', s));
        rec.seconds = +((Date.now() - t1) / 1000).toFixed(2);
        rec.over = [];
        if (rec.arch.draws > BUDGET.draws) rec.over.push(`${rec.arch.draws} draws of ${BUDGET.draws}`);
        if (rec.arch.tris > BUDGET.tris) rec.over.push(`${Math.round(rec.arch.tris / 1000)}k triangles of ${Math.round(BUDGET.tris / 1000)}k`);
        if (rec.arch.deckVerts > BUDGET.deckVerts) rec.over.push(`${Math.round(rec.arch.deckVerts / 1000)}k vertices a deck of ${Math.round(BUDGET.deckVerts / 1000)}k`);
        if (rec.arch.fresh > 0 && rec.arch.all > BUDGET.programs) {
          const whose = [...(rec.arch.forms || []), ...(rec.arch.why || []).map((q) => 'as a device\'s but ' + q)].join('; ');
          rec.over.push(`${rec.arch.all} programs of ${BUDGET.programs} (no device has ${rec.arch.fresh}: ${whose})`);
        }
        const built = rec.ms.build > 1 ? ` built in ${rec.ms.build} ms` : '', halls = init.parts.length ? `  halls ${rec.arch.draws} draws ${K(rec.arch.tris)} tris${built}` : '';
        console.log(`${s.name}  ${rec.seconds}s  ${lumaOf(rec)}  ${rec.draws} draws ${K(rec.tris)} tris${halls}${rec.racks ? `  racks ${rec.racks.draws} draws ${K(rec.racks.tris)} tris` : ''}` +
          (rec.over.length ? '  OVER BUDGET: ' + rec.over.join(', ') : '') + (rec.notes.length ? '  (' + rec.notes.join('; ') + ')' : ''));
      } catch (e) {
        rec.error = String(e && e.message || e).slice(0, 600);
        console.log(`${s.name}: ${rec.error}`);
        errors.push(`${s.name}: ${rec.error}`);
        if (view.gone()) { broken = true; report.shots.push(rec); break; }
      }
      if (i === 0) { timing.first = +((Date.now() - T0) / 1000).toFixed(2); timing.cpuFirst = cpuSeconds(); }
      report.shots.push(rec);
    }
    report.shaderErrors = await view.call('__shaderErrors');
    // ---- the sheets
    t = Date.now();
    const before = COMPARE ? JSON.parse(fs.readFileSync(path.join(COMPARE, 'report.json'), 'utf8')) : {}, old = new Map((before.shots || []).map((r) => [r.name, r]));
    report.sheets = [];
    const line = (r) => {
      if (r.error) return r.error;
      const built = r.ms && r.ms.build > 1 ? `, built in ${r.ms.build} ms` : '';
      return `${lumaOf(r)}  ${r.draws} draws ${K(r.tris)}${init.parts.length ? `, halls ${r.arch.draws} / ${K(r.arch.tris)}${built}` : ''}${r.racks ? `, racks ${r.racks.draws} / ${K(r.racks.tris)}` : ''}`;
    };
    const head = `${SIZE} ${DOCTRINE} ${SEED}, ${MOOD}, ${QUALITY}`;
    for (const d of [0, 1, 2, 3]) {                                        // (0: the stairs and rooms above ground)
      const list = report.shots.filter((r) => r.deck === d);
      if (!list.length) continue;
      const cells = list.map((r) => ({ img: r.name, label: r.name, sub: line(r), bad: !!r.error || (r.over || []).length > 0 }));
      report.sheets.push(`sheet_deck${d}.jpg`);
      await view.sheet({ file: `sheet_deck${d}.jpg`, title: `deck ${d} - ${head}`, cells, cols: Math.min(4, cells.length) });
      const both = list.filter((r) => old.has(r.name));
      if (!both.length) continue;
      const pairs = both.flatMap((r) => {
        const b = old.get(r.name), was = b.luma ? line({ arch: { draws: 0, tris: 0 }, ...b }) : '';
        return [{ url: `/__cmp/${r.name}.png`, label: r.name + ' before', sub: was }, { img: r.name, label: r.name + ' after', sub: line(r), bad: !!r.error || (r.over || []).length > 0 }];
      });
      report.sheets.push(`sheet_compare_deck${d}.jpg`);
      await view.sheet({ file: `sheet_compare_deck${d}.jpg`, title: `deck ${d}, before | after - ${head}`, cells: pairs, cols: pairs.length > 4 ? 4 : 2 });
    }
    lap('sheets', t);
    timing.cpu = cpuSeconds();
  } finally {
    await view.close();
  }
  lap('all', T0);
  report.init = init; report.timing = timing; report.errors = [...new Set(errors)]; report.ignored = [...new Set(ignored)].slice(0, 10);
  const ok = report.shots.filter((r) => r.luma), mean = ok.length ? ok.reduce((a, r) => a + r.luma.mean, 0) / ok.length : 0;
  report.verts = ok.length ? Math.max(...ok.map((r) => r.arch.verts)) : 0;
  report.programs = ok.length ? Math.max(...ok.map((r) => r.programs)) : 0;
  report.twice = ok.length ? Math.max(...ok.map((r) => r.twice)) : 0;        // (forms compiled more than once, for another number of lights in the scene)
  report.hubPrograms = ok.length ? Math.max(...ok.map((r) => r.arch.all)) : 0; report.newPrograms = ok.length ? Math.max(...ok.map((r) => r.arch.fresh)) : 0;
  report.meanLuma = +mean.toFixed(4);
  fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(report, null, 1));
  fs.writeFileSync(path.join(out, 'index.html'), indexPage(report, timing));
  const over = report.shots.some((r) => (r.over || []).length);
  const programs = (init && init.parts.length ? `${report.hubPrograms} hub programs of ${BUDGET.programs} (${report.newPrograms} new), ` : '') +
    `${report.programs} programs in all${report.twice ? ` (${report.twice} compiled twice)` : ''}`;
  console.log(`${ok.length} of ${shots.length} shots, mean luma ${mean.toFixed(3)}, ${programs}, ${report.errors.length} browser errors, ${(report.shaderErrors || []).length} shader errors; ` +
    `${timing.all} s, ${timing.cpu} s of work (the first shot at ${timing.first} / ${timing.cpuFirst}): ${JSON.stringify(timing)}`);
  for (const s of report.sheets || []) console.log('sheet: ' + path.join(out, s));
  for (const e of report.errors.slice(0, 12)) console.log('FAIL browser: ' + e.split('\n')[0]);
  for (const e of (report.shaderErrors || []).slice(0, 4)) console.log('FAIL shader: ' + e.slice(0, 400));
  process.exit((report.shaderErrors || []).length || over ? 2 : report.errors.length || broken || ok.length < shots.length ? 1 : 0);
}
await main();                                          // (an error goes to Node itself: it names the file, and exits with 1)

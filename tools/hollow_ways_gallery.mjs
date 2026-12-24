// The Ways' sheets: pictures of the racks overhead made with the game's own modules and no game server - the hive the real
// generator builds, stamped into plain land; the real registry, mesher, light, sky, hub and ways.js.
//
//   node tools/hollow_ways_gallery.mjs [--out <dir>] [--cache <dir>] [--views all|name,name] [--size small|medium|large]
//        [--doctrine harvest|labor|archive|transport|choir] [--seed N] [--res 1280x720] [--synth] [--hide name,name] [--dry-run]
//
//   --views   ring    from the ring's floor, along it (both lines passing)      gallery  the same at the racks' own height
//             hall    under a hall's loop                                       hatch    a rack coming out of the wall
//             hoist   the hoist                                                 night    the ring with the power failing
//             halt    a halted line in the dark                                 jam      a jam, half a second after it
//             loads   every load at 2 m (one sheet)                             film     eight pictures 0.25 s apart (one sheet)
//             rail    the rail and a trolley close by                           wheel    a ring's return wheel (four looks)
//             crane   a crane's girder and grab, close by (plans that have one)
//             time    seconds of script a frame, budgets (no picture)
//   --hide    meshes left out (ways.js's names without 'ways-': light, hatch, rack ...; all: none of them)
//   --synth   lay the tool's own lines (each deck's ring, a hall loop, a hoist) even where the plan has ways; without ways in the
//             plan they are laid anyway
// The hive's dump is kept in --cache by size, doctrine and seed and a hash of the generator. Paths inside a repository are
// refused (exit 2). Prints a line a picture (draws, triangles, racks) and every console error; exit 1 on any.
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { at, fillet } from '../web/js/hollow/ways_math.js';

const TOOL = 'hollow_ways_gallery', ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), args = {};
for (let i = 2; i < process.argv.length; i++) if (process.argv[i].startsWith('--')) { const k = process.argv[i].slice(2), v = process.argv[i + 1]; if (v === undefined || v.startsWith('--')) args[k] = true; else { args[k] = v; i++; } }
const fail = (m) => { process.stderr.write(`${TOOL}: ${m}\n`); process.exit(2); };
function realOf(p) {
  let cur = path.resolve(p); const rest = [];
  for (;;) { try { return path.join(fs.realpathSync(cur), ...rest); } catch (e) { /* not there yet */ } const up = path.dirname(cur); if (up === cur) return path.resolve(p); rest.unshift(path.basename(cur)); cur = up; }
}
function guard(what, p) { for (let d = realOf(p); ; d = path.dirname(d)) { if (fs.existsSync(path.join(d, '.git'))) fail(`refused: the ${what} ${p} lies inside a repository (${d}); give a path outside it`); if (d === path.dirname(d)) return; } }
const out = path.resolve(typeof args.out === 'string' ? args.out : path.join(os.tmpdir(), TOOL)), cache = path.resolve(typeof args.cache === 'string' ? args.cache : path.join(out, 'cache'));
guard('out dir', out); guard('cache dir', cache);
console.log('out: ' + out);
if (args['dry-run']) process.exit(0);
const one = (k, d, L) => { const v = typeof args[k] === 'string' ? args[k] : d; if (!L.includes(v)) fail(`--${k} ${v}: one of ${L.join(', ')}`); return v; };
const SIZE = one('size', 'medium', ['small', 'medium', 'large']), DOC = one('doctrine', 'harvest', ['harvest', 'labor', 'archive', 'transport', 'choir']), SEED = Math.floor(+(args.seed || 1234)) || 0;
const [W, H] = String(typeof args.res === 'string' ? args.res : '1280x720').split('x').map((v) => Math.max(64, Math.min(2560, +v | 0 || 720)));
const ALL = ['ring', 'gallery', 'rail', 'hall', 'hatch', 'hoist', 'night', 'halt', 'jam', 'wheel', 'crane', 'loads', 'film', 'time'];
const VIEWS = typeof args.views === 'string' && args.views !== 'all' ? args.views.split(',') : ALL;
for (const v of VIEWS) if (!ALL.includes(v)) fail(`--views ${v}: ${ALL.join(', ')}`);
fs.mkdirSync(out, { recursive: true });

// ------------------------------------------------------------------------------------------------- the hive (Python)
const DUMP = String.raw`
import json, os, sys
from array import array
root, out, size, doc, seed = sys.argv[1:6]
sys.path.insert(0, root)
from sentient.hollow import hive_gen2 as G2, stamp as ST
from sentient.hollow.manager import HollowManager
from sentient.items import clothing as C, items as I
from sentient.world import blocks as B
from sentient.world.chunk import CS, H, Chunk
plan = G2.build_hive2(int(seed), doc, size)
at = (4096, 64, 4096)
hive = {"id": "h1", "name": "the drawn hive", "gen": 2, "seed": int(seed), "doctrine": doc, "size": size, "x": at[0], "y": at[1], "z": at[2], "rot": 0, "devices": {}, "grown": [], "dead": False}
tw, r = ST.transform(hive, plan)
ex = plan["extent"]
a, b = tw(ex[0], 0, ex[1]), tw(ex[2], 0, ex[3])
hive["bounds"] = [min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2])]
hive["extent"] = list(hive["bounds"])
class S:
    plans = {"h1": plan}
    def __init__(self):
        self._growth_progress = HollowManager._growth_progress
msg = HollowManager.plan_msg(S(), hive)
col = array("H", [B.bid("stone")]) * H
for y in range(H):
    col[y] = 0 if y > at[1] else B.bid("grass") if y == at[1] else B.bid("dirt") if y >= at[1] - 3 else B.bid("stone")
land = col * (CS * CS)
wr = ST.compile_hive2(hive, plan)
xs, zs = [k[0] for k in wr], [k[1] for k in wr]
os.makedirs(out, exist_ok=True)
idx, off = [], 0
with open(os.path.join(out, "chunks.bin"), "wb") as f:
    for cx in range(min(xs) - 1, max(xs) + 2):
        for cz in range(min(zs) - 1, max(zs) + 2):
            c = Chunk(cx, cz)
            c.ids[:] = land
            if (cx, cz) in wr:
                ST.apply(c, wr[(cx, cz)])
            d = c.to_client()
            f.write(d)
            idx.append([cx, cz, off, len(d)])
            off += len(d)
st = [{"key": k, "label": l, "prof": p, "store": s, "color": "#%02x%02x%02x" % tuple(c), "motif": m} for (k, l, p, s, c, m) in B.STATION_DEFS]
json.dump({"blocks": B.client_registry(), "stations": st, "items": I.client_registry(), "clothes": C.client_templates()}, open(os.path.join(out, "registry.json"), "w"))
from sentient.app import DEFAULT_SETTINGS as DS
json.dump({"settings": {"graphics": dict(DS["graphics"]), "controls": {"fov": DS["controls"]["fov"]}}, "plan": msg, "mid": list(tw(30, 0, 30)), "chunks": idx}, open(os.path.join(out, "meta.json"), "w"))
`;
function hive() {
  const h = crypto.createHash('sha1').update(DUMP), walk = (d) => { for (const e of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) { const p = path.join(d, e.name); if (e.isDirectory()) { if (e.name !== '__pycache__') walk(p); } else if (e.name.endsWith('.py')) h.update(fs.readFileSync(p)); } };
  walk(path.join(ROOT, 'sentient', 'hollow')); h.update(fs.readFileSync(path.join(ROOT, 'sentient', 'world', 'blocks.py')));
  const dir = path.join(cache, `${SIZE}_${DOC}_${SEED}_${h.digest('hex').slice(0, 10)}`);
  if (!fs.existsSync(path.join(dir, 'meta.json'))) {
    const r = spawnSync('python3', ['-B', '-c', DUMP, ROOT, dir, SIZE, DOC, String(SEED)], { encoding: 'utf8', cwd: ROOT, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
    if (r.status !== 0) fail('the hive dump failed:\n' + (r.stderr || r.error || '').slice(-2500));
  }
  return dir;
}

// ------------------------------------------------------------------------------------------------- the tool's own lines
// the rings of decks 2 and 3 as the server lays them (out on r 28.55, back on 27.45, a return wheel at each end of a gap of 5 m, feet + 5.5), a
// loop in the largest high hall that goes out through its wall and comes back, a hoist in it
function synth(meta) {
  const [mx, , mz] = meta.mid, P = meta.plan, ways = [], fy = (d) => P.decks.find((q) => q.id === d).y0;
  const ring = (id, d, a0, mix) => {
    const y = fy(d) + 5.5, pts = [], N = 6, lo = a0 + 2.5 / 28, hi = a0 + 2 * Math.PI - 2.5 / 28, w = (hi - lo) / N, rw = 0.55, p = (r, a, l, rc) => pts.push([mx + Math.cos(a) * r - Math.sin(a) * l, y, mz + Math.sin(a) * r + Math.cos(a) * l, rc]);
    for (let i = 0; i < N; i++) p(28.55 / Math.cos(w / 2), lo + (i + 0.5) * w, 0, 28.55);
    p(28.55, hi, rw, rw); p(27.45, hi, rw, rw);
    for (let i = N - 1; i >= 0; i--) p(27.45 / Math.cos(w / 2), lo + (i + 0.5) * w, 0, 27.45);
    p(27.45, lo, -rw, rw); p(28.55, lo, -rw, rw);
    ways.push({ id, m: 'rack', deck: d, decks: [d], loop: true, pts, pitch: 2, rock: [], hatch: [], wheels: [hi, lo].map((a) => [mx + Math.cos(a) * 28, y, mz + Math.sin(a) * 28, rw]), mix, st: [], k: 0.9 });
  };
  const A = [['haem', 5], ['ichor', 2], ['serum', 3], ['clotsilk', 3], ['silk', 2], ['lumen', 3], ['gel', 2], ['food', 2]], B = [['plates', 3], ['gems', 2], ['geodes', 2], ['salt', 3], ['resin', 3], ['designs', 2], ['lumen', 2], ['crowns', 1], ['hoard', 2], ['tools', 2], ['medicine', 2], ['bloom', 2]];
  ring('d2.ring', 2, Math.PI / 2, A.concat(B)); ring('d3.ring', 3, Math.PI, B.concat(A));
  const hall = P.halls.filter((h) => h.deck >= 2 && h.kind === 'hall' && h.box[4] - h.box[1] >= 7 && !/sanguine|night|crown|recovery/.test(h.id)).sort((a, b) => (b.box[3] - b.box[0]) * (b.box[5] - b.box[2]) - (a.box[3] - a.box[0]) * (a.box[5] - a.box[2]))[0];
  if (hall) {
    const b = hall.box, dk = hall.deck, y = Math.min(fy(dk) + 6.2, b[4] + 1 - 0.55), x0 = b[0] + 3, x1 = b[3] + 6, z0 = b[2] + 3, z1 = b[5] - 2;
    const w = { id: 'hall.loop', m: 'rack', deck: dk, decks: [dk], loop: true, pts: [[x0, y, z0, 1.7], [x1, y, z0, 1.7], [x1, y, z1, 1.7], [x0, y, z1, 1.7]], pitch: 2, rock: [], mix: A.concat(B.slice(0, 5)), st: [], k: 0.7 };
    const F = fillet(w.pts, true); let a = null;
    for (let s = 0; s < F.len; s += 0.01) { const inn = at(F, s)[0] > b[3] + 1; if (inn && a === null) a = s; if (!inn && a !== null) { w.rock.push([a, s]); a = null; } }
    if (a !== null) w.rock.push([a, F.len]);
    ways.push(w);
    const hx = b[0] + 6, hz = (b[2] + b[5]) / 2, lo = fy(dk) + 2.5, hi = b[4] - 0.4;
    ways.push({ id: 'marrow', m: 'hoist', deck: dk, decks: [dk], loop: true, pts: [[hx, lo, hz - 1, 0.95], [hx, hi, hz - 1, 0.95], [hx, hi, hz + 1, 0.95], [hx, lo, hz + 1, 0.95]], pitch: 2.6, rock: [], mix: A, st: [], k: 0.6 });
    meta.hall = hall;
  }
  return ways;
}

const PAGE = String.raw`
import * as THREE from 'three';
import { setup, T } from '/js/shapes.js';
import { buildBlockTextures } from '/js/textures.js';
import { World } from '/js/world.js';
import { Environment } from '/js/env.js';
import { setReg } from '/js/reg.js';
import * as HUB from '/js/hollow/index.js';
import { LOADS } from '/js/hollow/vessels.js';
import { at } from '/js/hollow/ways_math.js';
const S = {}, now = () => performance.now(), sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let clock = 1000;
window.init = async (o) => {
  const [meta, reg, bin] = await Promise.all([fetch('/__dump/meta.json').then((r) => r.json()), fetch('/__dump/registry.json').then((r) => r.json()), fetch('/__dump/chunks.bin').then((r) => r.arrayBuffer())]);
  meta.plan.ways = o.ways; S.meta = meta; S.o = o;
  setup(reg.blocks); setReg({ clothes: reg.clothes, items: reg.items, blocks: reg.blocks });
  const tex = buildBlockTextures(reg.blocks, reg.stations), canvas = document.getElementById('g');
  const gl = canvas.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true }), renderer = S.renderer = new THREE.WebGLRenderer({ canvas, context: gl, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setPixelRatio(1); renderer.setSize(o.W, o.H, false); S.bad = [];
  renderer.debug.onShaderError = (g, p, v, f) => S.bad.push(String(g.getProgramInfoLog(p) + g.getShaderInfoLog(v) + g.getShaderInfoLog(f)).slice(0, 500));
  const scene = S.scene = new THREE.Scene(), camera = S.camera = new THREE.PerspectiveCamera(80, o.W / o.H, 0.05, 1200), L = {};
  camera.rotation.order = 'YXZ'; scene.add(camera);
  const game = S.game = { scene, camera, renderer, reg, tex, settings: { graphics: meta.settings.graphics, controls: { fov: 80, keys: {} }, gameplay: {} }, hives: [], audio: null, underwater: false,
    entities: { map: new Map(), apps: new Map(), rt: 0, kick() { return false; } }, admin: { cutAt: () => Infinity, camOn: false, active: false }, ui: { find: () => null, close() {}, notify() {}, isOpen: () => false, top: () => null },
    player: { pos: [0, 0, 0], dead: false, id: 'sheet', yaw: 0, pitch: 0 }, link: { send() {} }, openWin() { return null; },
    on(ev, fn) { (L[ev] = L[ev] || []).push(fn); return () => {}; }, emit(ev, x) { for (const fn of L[ev] || []) fn(x); } };
  const world = S.world = game.world = new World(game); world.viewDist = 7; world.init(reg, tex, scene);
  const env = S.env = game.env = new Environment(game); env.init(scene, camera);
  env.setClock({ tod: 13 / 24, paused: true, scale: 1, season: 'summer', season_p: 0.5, bright_night: false });
  env.setWeather({ kind: 'none', cloud: 0.1, precip: 0, speed: 2, wind: [1, 0], fog: 0, storm: 0, temp: 16, snow: 0, wet: 0 });
  const hub = S.hub = game.hollow = new HUB.Hollow(game);
  S.wanted = new Set(); const ready = world._neighboursReady.bind(world); world._neighboursReady = (c) => S.wanted.has(c.cx + ',' + c.cz) && ready(c);
  for (const [cx, cz, off, len] of meta.chunks) world._ingest(cx, cz, bin.slice(off, off + len));
  if (!hub.ways) throw new Error('the hub has no ways');
  hub.ways.clock = () => clock; hub.ways._t[0] = clock;
  hub.onMsg(meta.plan); hub.conduits.buildNow(); hub.ways.buildNow();
  for (const Q of hub.ways.sets) if (o.hide.includes('all') || o.hide.includes(Q.m.name.slice(5))) Q.m.layers.disableAll();
  window.say({ v: 1, st: 'run', pw: 1 });
  return { ways: hub.ways.list.map((n) => n.ways.map((w) => [w.id, w.slots, +w.len.toFixed(2)])), errors: hub.ways.errors };
};
// the hive's messages: speed, state, power, stock
window.say = (o) => {
  Object.assign(S, { said: Object.assign({ v: 1, st: 'run', pw: 1, tau: 1.2, q: 15 }, S.said, o) });
  const A = S.said, w = {}, q = {};
  for (const n of S.hub.ways.list) for (const a of n.ways) { const v = A.v * (S.meta.plan.ways.find((x) => x.id === a.id).k || 1); w[a.id] = [a.z[6] || 3.3, o.snap ? v : a.z[7], v, A.tau, A.st]; }
  for (const l of LOADS) q[l] = A.q;
  S.hub.onMsg({ t: 'hollow', kind: 'levels', hive: S.meta.plan.hive, pw: [A.pw, A.pw, A.pw], band: ['full', 'full', 'full'], tq: A.v, sap: 0.8, water: 0.8, pneuma: 0.8, haem: 0.6, gel: 0.6, serum: 0.6, resin: 0.6, belt: A.v });
  S.hub.onMsg({ t: 'hollow', kind: 'ways', hive: S.meta.plan.hive, w, q, ride: [] });
};
window.run = (n, dt) => { for (let i = 0; i < n; i++) { clock += dt * 1000; S.env.update(dt, S.camera.position); S.hub.update(dt, S.camera); } };
const look = (p, t) => { const c = S.camera; c.position.set(...p); const d = [t[0] - p[0], t[1] - p[1], t[2] - p[2]]; c.rotation.set(Math.atan2(d[1], Math.hypot(d[0], d[2])), Math.atan2(-d[0], -d[2]), 0); c.updateMatrixWorld(true); c.matrixWorldInverse.copy(c.matrixWorld).invert(); S.game.player.pos = [p[0], p[1] - 1.62, p[2]]; };
window.look = look;
// close to a crane's grab, from under it and to one side
window.lookCrane = (id) => { const W = S.hub.ways, A = W.way(S.meta.plan.hive, id); if (!A) return; W._grab(A); const [x, y, z, tx, , tz] = W._p; look([x + tx * 2.2 + tz * 1.1, y - 1.3, z + tz * 2.2 - tx * 1.1], [x, y - 0.3, z]); };
window.meshed = async () => {
  const w = S.world, x = S.camera.position.x >> 4, z = S.camera.position.z >> 4, keys = [];
  for (const [cx, cz] of S.meta.chunks) if (Math.abs(cx - x) <= 3 && Math.abs(cz - z) <= 3) { const c = w.chunks.get(cx + ',' + cz); if (c) { keys.push(c); S.wanted.add(cx + ',' + cz); } }
  w.setCenter(S.camera.position.x, S.camera.position.z);
  for (const t0 = now(); now() - t0 < 60000;) { w._schedule(); const xs = S.meta.chunks.map((q) => q[0]), zs = S.meta.chunks.map((q) => q[1]), e = [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)]; if (!keys.some((c) => (!c.light || c.dirty || c.meshing) && c.cx > e[0] && c.cx < e[1] && c.cz > e[2] && c.cz < e[3])) return true; await sleep(5); }
  return false;
};
window.shoot = () => { S.renderer.render(S.scene, S.camera); const W = S.hub.ways; return Object.assign(W.budget(), { stat: [...W.stat], err: W.errors.concat(S.bad) }); };
window.save = async (name, cv) => { const b = await new Promise((r) => (cv || document.getElementById('g')).toBlob(r, 'image/png')); await fetch('/__out/' + name + '.png', { method: 'POST', body: b }); };
// a sheet of n pictures: each made by fn(i), cut from the middle, with its name
window.sheet = async (name, n, cols, w, h, fn, label) => {
  const cv = document.createElement('canvas'), g0 = document.getElementById('g'), k = Math.min(g0.width / w, g0.height / h); cv.width = cols * w; cv.height = Math.ceil(n / cols) * h; const g = cv.getContext('2d');
  let last = null;
  for (let i = 0; i < n; i++) { await fn(i); last = window.shoot(); g.drawImage(g0, (g0.width - w * k) / 2, (g0.height - h * k) / 2, w * k, h * k, (i % cols) * w, Math.floor(i / cols) * h, w, h); g.fillStyle = '#9fb'; g.font = '13px sans-serif'; g.fillText(label(i), (i % cols) * w + 8, Math.floor(i / cols) * h + 18); }
  await window.save(name, cv); return last;
};
// four looks at a return wheel: L = [[eye, target], ...]
window.wheel = (L) => window.sheet('wheel', L.length, 2, 900, 640, (i) => { look(...L[i]); window.run(45, 1 / 60); }, (i) => ['from the gap', 'from the floor', 'from above', 'the hooks on its rim'][i]);
window.film = () => window.sheet('film', 8, 2, 640, 360, () => window.run(15, 1 / 60), (i) => (i * 0.25).toFixed(2) + ' s');
// every load, 2 m away, from the corridor's middle
window.loads = async () => {
  const W = S.hub.ways, hv = S.meta.plan.hive, id = 'd2.ring', A = W.way(hv, id), K = A.slots, o = new Float64Array(6), use = A.use.slice(), m = S.meta.mid;
  let k = 3; A.use.fill(-1);                                                            // (every other rack out of the way)
  const done = await window.sheet('loads', LOADS.length, 7, 360, 440, async (i) => {
    // (a slot of the outer stream, where the ring is a plain curve)
    for (let j = 0; j < K; j++) { k = (k + 1) % K; W.slotAt(hv, id, k, o); const a = Math.atan2(o[2] - m[2], o[0] - m[0]); if (use[k] >= 0 && Math.hypot(o[0] - m[0], o[2] - m[2]) > 28.4 && Math.abs(o[4]) < 0.01 && a > 0.4 && a < 1.2) break; }
    A.rl.fill(-2);
    W.setLoad(hv, id, k, LOADS[i] === 'empty' ? null : LOADS[i], 12);
    W.slotAt(hv, id, k, o); const dx = o[0] - m[0], dz = o[2] - m[2], l = Math.hypot(dx, dz), q = 26.6 / l;
    look([m[0] + dx * q + o[3] * 0.75, o[1] - 0.95, m[2] + dz * q + o[5] * 0.75], [o[0], o[1] - 1.22, o[2]]); window.run(3, 1 / 60);
  }, (i) => LOADS[i]);
  A.use.set(use);                                                                      // (and back again, for the views after this one)
  return done;
};
window.time = (n) => {
  const W = S.hub.ways, t = [];
  for (let i = 0; i < n; i++) { clock += 1000 / 60; S.hub.decks.update(S.camera); const a = now(); W.update(1 / 60, S.camera); t.push(now() - a); }
  t.sort((a, b) => a - b); return { p50: t[n >> 1], p95: t[Math.floor(n * 0.95)], max: t[n - 1], stat: [...W.stat], b: W.budget() };
};
window.ready = true;
`;
const HTML = `<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#000}</style><canvas id="g" width="${W}" height="${H}"></canvas><script type="importmap">{"imports":{"three":"/lib/three.module.min.js"}}</script><script type="module" src="/__tool/page.js"></script>`;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.css': 'text/css', '.jpg': 'image/jpeg' };

async function main() {
  const dump = hive(), meta = JSON.parse(fs.readFileSync(path.join(dump, 'meta.json'), 'utf8')), errors = [];
  const own = synth(meta), ways = !args.synth && Array.isArray(meta.plan.ways) && meta.plan.ways.length ? meta.plan.ways : own;
  const server = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (req.method === 'POST' && u.startsWith('/__out/')) { const b = []; req.on('data', (d) => b.push(d)); req.on('end', () => { fs.writeFileSync(path.join(out, path.basename(u)), Buffer.concat(b)); res.end('ok'); }); return; }
    const say = (t, b) => { res.writeHead(200, { 'Content-Type': t, 'Cache-Control': 'no-store' }); res.end(b); };
    if (u === '/') return say('text/html', HTML);
    if (u === '/__tool/page.js') return say('text/javascript', PAGE);
    const [base, rel] = u.startsWith('/__dump/') ? [dump, u.slice(8)] : [path.join(ROOT, 'web'), u.slice(1)], f = path.join(base, rel);
    if (!f.startsWith(base + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); return res.end(); }
    return say(TYPES[path.extname(f)] || 'application/octet-stream', fs.readFileSync(f));
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const { chromium } = createRequire(import.meta.url)('playwright');
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--disable-accelerated-2d-canvas'] });
  try {
    const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    page.on('console', (m) => { const s = m.text(); if ((m.type() === 'error' || m.type() === 'warning') && !/GPU stall|swiftshader|fallback|GL Driver|KHR_parallel|favicon/i.test(s)) errors.push(s.slice(0, 600)); });
    page.on('pageerror', (e) => errors.push('pageerror: ' + (e && e.stack || e)));
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.waitForFunction(() => window.ready === true, null, { timeout: 60000 }).catch(() => { for (const e of errors) console.log('ERROR ' + e); throw new Error('the page did not start'); });
    const call = (f, ...a) => page.evaluate(([n, x]) => window[n](...x), [f, a]);
    page.setDefaultTimeout(600000);
    console.log(JSON.stringify(await call('init', { W, H, ways, hide: String(args.hide || '').split(',') })));
    const [mx, , mz] = meta.mid, fy = meta.plan.decks.find((d) => d.id === 2).y0, ringP = (a, r, y) => [mx + Math.cos(a) * r, fy + y, mz + Math.sin(a) * r];
    const h = own.find((w) => w.id === 'hall.loop'), hb = meta.hall && meta.hall.box, hy = h && h.pts[0][1], hf = hb && hb[1];
    // (the first hatch of a deck the tool looks at, and the ring's first wheel: of the plan's own ways, or the tool's)
    const ring = ways.find((w) => w.id === 'd2.ring'), wh = ring && ring.wheels && ring.wheels[0], ha = ways.filter((w) => w.m === 'rack').flatMap((w) => w.hatch || [])[0];
    const wa = wh && Math.atan2(wh[2] - mz, wh[0] - mx), wd = ring && wh && ring.pts.some((q) => { const d = Math.atan2(q[2] - mz, q[0] - mx) - wa, e = d - Math.round(d / 2 / Math.PI) * 2 * Math.PI; return e > 0.02 && e < 0.6; }) ? -1 : 1;
    // (the plan's own hoist, from beside its lowest wheel, and its crane, from under one end)
    const ho = ways.find((w) => w.m === 'hoist' && (w.wheels || []).length), hp = ho && ho.pts.reduce((a, q) => (q[1] < a[1] ? q : a)), hn = ho && ho.pts[(ho.pts.indexOf(hp) + 1) % ho.pts.length], ax = hn && Math.abs(hn[0] - hp[0]) > Math.abs(hn[2] - hp[2]) ? [0, 1] : [1, 0];
    const sg = hp && (mx - hp[0]) * ax[0] + (mz - hp[2]) * ax[1] > 0 ? 1 : -1, br = ways.find((w) => w.m === 'bridge' && w.span), b0 = br && br.pts[0], b1 = br && br.pts[1];
    const V = {
      ring: [ringP(0.62, 27.9, 1.62), ringP(0.98, 28.15, 4.1)], gallery: [ringP(0.6, 28.0, 4.7), ringP(0.98, 28.1, 4.4)], rail: [ringP(0.62, 28.0, 4.9), ringP(0.68, 28.6, 5.4)],
      night: [ringP(0.62, 27.9, 1.62), ringP(0.98, 28.15, 4.1)], halt: [ringP(0.62, 27.9, 1.62), ringP(0.98, 28.15, 4.1)], jam: [ringP(0.6, 28.0, 4.7), ringP(0.98, 28.1, 4.4)], film: [ringP(0.6, 27.9, 2.4), ringP(0.98, 28.15, 4.3)], time: [ringP(0.6, 28.0, 4.7), ringP(0.98, 28.1, 4.4)], loads: [ringP(0.6, 28, 4), ringP(1, 28, 4)],
      hall: hb && [[hb[0] + 7, hf + 1.62, hb[2] + 14], [hb[3] - 3, hy - 0.9, hb[2] + 3]], wheel: wh && [ringP(wa + wd * 0.09, 27.8, 4.9), ringP(wa, 28, 5.6)],
      hatch: ha ? [[ha.p[0] + ha.n[0] * 3.4 + ha.n[1] * 1.5, ha.p[1] - 1.9, ha.p[2] + ha.n[1] * 3.4 - ha.n[0] * 1.5], [ha.p[0], ha.p[1] - 1.0, ha.p[2]]] : hb && [[hb[3] - 2.2, hy - 1.7, hb[2] + 5.6], [hb[3] + 0.6, hy - 1.0, hb[2] + 3]], crane: br && [[b0[0] + (b1[0] - b0[0]) * 0.05, b0[1] - 3.2, b0[2] + (b1[2] - b0[2]) * 0.05], [b0[0] + (b1[0] - b0[0]) * 0.7, b0[1] - 0.3, b0[2] + (b1[2] - b0[2]) * 0.7]],
      hoist: ho ? [[hp[0] + ax[0] * 4.5 * sg, hp[1] + 2.6, hp[2] + ax[1] * 4.5 * sg], [hp[0], hp[1] + 3.2, hp[2]]] : hb && ways.some((w) => w.m === 'hoist') && [[hb[0] + 11.5, hf + 2, (hb[2] + hb[5]) / 2 + 3.4], [hb[0] + 6, hf + 4.8, (hb[2] + hb[5]) / 2]],
    };
    for (const v of VIEWS) {
      if (!V[v]) { console.log(v + ': no place for it in this hive'); continue; }
      await call('look', ...V[v]);
      await call('say', { v: 1, st: 'run', pw: v === 'night' ? 0.12 : v === 'halt' ? 0 : 1, q: v === 'halt' ? 9 : 15, snap: true, tau: 1.2 });
      await call('run', 2, 1 / 60);
      if (!(await call('meshed'))) errors.push(v + ': the chunks were not meshed in time');
      await call('run', 150, 1 / 60);
      let r;
      if (v === 'crane') { await call('lookCrane', br.id); await call('run', 30, 1 / 60); }
      if (v === 'halt') { await call('say', { v: 0, st: 'halt', pw: 0 }); await call('run', 240, 1 / 60); }
      if (v === 'jam') { await call('say', { v: 0, st: 'jam', tau: 0.25 }); await call('run', 34, 1 / 60); }
      if (v === 'time') { console.log('time: ' + JSON.stringify(await call('time', 600))); continue; }
      if (v === 'loads') { await call('say', { v: 0, st: 'run', snap: true }); await call('run', 5, 1 / 60); r = await call('loads'); } else if (v === 'film') r = await call('film');
      else if (v === 'wheel') r = await call('wheel', [V.wheel, [ringP(wa + wd * 0.07, 27.2, 1.7), ringP(wa, 28, 5.4)], [ringP(wa + wd * 0.07, 27.4, 6.5), ringP(wa, 28, 5.5)], [ringP(wa + wd * 0.055, 28.3, 5.3), ringP(wa, 28.1, 5.6)]]);
      else { r = await call('shoot'); await call('save', v); }
      console.log(`${v}: racks and loads ${r.racks} draws ${Math.round(r.tris)} triangles, rails ${r.rails} draws ${Math.round(r.railTris)}; near ${r.stat[0]} mid ${r.stat[1]} far ${r.stat[2]}`);
      if (r.err.length) errors.push(...r.err);
      if (['ring', 'gallery', 'film', 'jam'].includes(v) && !(r.stat[0] + r.stat[1])) errors.push(v + ': no rack in the picture');
    }
  } finally { await browser.close().catch(() => null); server.close(); }
  for (const e of new Set(errors)) console.log('ERROR ' + e);
  process.exit(errors.length ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });

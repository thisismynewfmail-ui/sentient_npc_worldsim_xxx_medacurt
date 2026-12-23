// Pictures of a machine in every layout a hive gives it, in the place it stands in there. A kind's default seats show a
// machine no hive has: the generator decides how high the Spark Gallery climbs, how deep a niche is, from which vault a
// censer hangs. The layouts are the generator's own (tools/hollow_layouts.json, made and checked by hollow_layouts.py); each
// becomes a real device record (Devices.make with the kind's code on this tree), a woman held in every place where that
// code holds her, its tile as the browsers get it - drawn by the game's own world, chunk mesher, atlas, sky, people and hub
// over the blocks round it, turned to facings 1, 2, 3. No game server. Walls between the eye and the machine are not
// drawn (a doll's house); where the hive goes on, there is nothing.
//
//   node tools/hollow_layouts.mjs --kinds consoler[,vigil] [--out <dir>] [--views day,eye,her,back,top] [--only 2[,3]]
//        [--place 0] [--facing 0..3] [--size 512x384] [--marks off] [--walls off] [--blocks drawn] [--empty] [--st '<json>']
//
// Writes into the out dir (never inside the repository: refused with exit 2; default os.tmpdir()/hollow_layouts):
//   layouts_<kind>.png   a row a layout (six to a sheet: _2, _3 ...), its cells: day - from outside, before it and to its
//                        side; eye - as one sees it in the hive who stands where its keeper stands; her - who is held in
//                        it, close (the place that is worst off, or --place n, counted from 0); back - from the other
//                        side; top - from above, its front up. The marks (day, back, top): white the anchor's cell, blue
//                        its further cells, green where its keeper stands (and looks), amber the cells that are free here
//                        and rock in other places with the same layout, red another machine's, violet its service points
//   layouts.json         a layout's numbers, also under its row: how far she is held from the model's own seat (a kind of
//                        one place), how near the machine comes to each of them; how much of the model is inside rock; whether it touches the floor, a wall, the vault, or floats
//   --only: these layouts (as the sheet numbers them); --marks off, --walls off (the floor stays); --blocks drawn: the
//   blocks that the models stand for drawn too (to compare); --empty: nobody held; --st: over the kind's demo state
// Exit: 0 clean; 1 browser errors or a kind whose code failed; 2 a shader error or a refused path.
//
// The galleries make them too (hollow_devices_gallery, hollow_people_gallery): layoutPictures({ browser, kinds, out, ... }).
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const TOOL = 'hollow_layouts';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const VIEWS = ['day', 'eye', 'her', 'back', 'top'];
const ROWS = 6;                                     // layouts to a sheet

// ============================================================================================== in the page
const HTML = '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#101010}#ui{position:fixed;inset:0;display:none}</style><canvas id="g"></canvas><div id="ui"></div>'
  + '<script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script><script type="module" src="/__tool/page.js"></script>';
const PAGE = String.raw`
import * as THREE from 'three';
import { setup as setupShapes, T } from '/js/shapes.js';
import { buildBlockTextures } from '/js/textures.js';
import { initSprites } from '/js/sprites.js';
import { installIcons } from '/js/icons.js';
import { World } from '/js/world.js';
import { Environment } from '/js/env.js';
import { Entities } from '/js/entities.js';
import { setReg } from '/js/reg.js';
import * as HUB from '/js/hollow/index.js';
import { kindMeta, kindDef } from '/js/hollow/devices.js';

const H = 128, VOL = 16 * 16 * H, GAP = 1024, DT = 1 / 30, EYE = 1.62;
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
const S = window.__S = { shaderErrors: [], tick: 0, day: false, floor: 0 };
// the tool's own clock: a frame is a thirtieth of a second however long it took to draw
const real = performance.now.bind(performance);
let clock = 5000;
performance.now = () => clock;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const V = (x, y, z) => new THREE.Vector3(x, y, z);

window.__init = async (o) => {
  S.o = o;
  const d = await (await fetch('/__stage.json')).json();
  S.L = d.layouts;
  setupShapes(d.blocks);
  setReg({ clothes: d.clothes, items: d.items, blocks: d.blocks });
  installIcons();
  const reg = S.reg = { blocks: d.blocks, items: d.items, clothes: d.clothes, stations: d.stations };
  const tex = buildBlockTextures(d.blocks, d.stations);
  initSprites(reg, tex);
  const canvas = document.getElementById('g');
  const gl = canvas.getContext('webgl2', { antialias: true, preserveDrawingBuffer: true });
  if (!gl) throw new Error('no WebGL2');
  const renderer = S.renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: true, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setPixelRatio(1);
  renderer.setSize(o.w, o.h, false);
  renderer.debug.onShaderError = (g, prog, vs, fs) => S.shaderErrors.push([g.getProgramInfoLog(prog), g.getShaderInfoLog(vs), g.getShaderInfoLog(fs)].map((t) => String(t || '').slice(0, 400)).join(' | '));
  const scene = S.scene = new THREE.Scene();
  const cam = S.cam = new THREE.PerspectiveCamera(75, o.w / o.h, 0.05, 1200), near = S.near = cam.clone();
  cam.rotation.order = near.rotation.order = 'YXZ';
  scene.add(cam);
  const L = {};
  const game = S.game = { scene, camera: cam, renderer, reg, tex, settings: { graphics: { view_distance: 7 }, gameplay: {}, controls: { fov: 75, keys: {} } }, hives: [], audio: null, underwater: false,
    admin: { cutAt: () => Infinity, camOn: false, active: false }, ui: { find: () => null, close() {}, notify() {}, isOpen: () => false, top: () => null },
    player: { pos: [0, 0, 0], dead: false, id: 'layouts', yaw: 0, pitch: 0 }, link: { send() {} }, openWin() { return null; },
    on(ev, fn) { (L[ev] = L[ev] || []).push(fn); return () => { L[ev] = L[ev].filter((f) => f !== fn); }; }, emit(ev, x) { for (const fn of L[ev] || []) fn(x); } };
  const world = S.world = game.world = new World(game);
  world.init(reg, tex, scene);
  const env = S.env = game.env = new Environment(game);
  env.init(scene, cam);
  env.setClock({ tod: 11.5 / 24, paused: true, scale: 1, season: 'summer', season_p: 0.5, bright_night: false });
  env.setWeather({ kind: 'none', cloud: 0, precip: 0, speed: 0, wind: [1, 0], fog: 0, storm: 0, temp: 16, snow: 0, wet: 0 });
  const ents = S.ents = game.entities = new Entities(game);
  ents.init(scene);
  S.hub = game.hollow = new HUB.Hollow(game);
  S.D = S.hub.devices;
  // only a layout's own chunks are meshed, and only the faces of the blocks round it are kept (the rock that closes it in
  // is there to keep the daylight out)
  S.wanted = new Set(); S.box = null;
  const ready = world._neighboursReady.bind(world), onW = world._onWorker.bind(world), lightAt = world.lightAt.bind(world), bare = world.setBare ? world.setBare.bind(world) : null;
  world._neighboursReady = (c) => S.wanted.has(c.cx + ',' + c.cz) && ready(c);
  world._onWorker = (w, m) => { onW(w, m); const c = m.key && world.chunks.get(m.key); if (c && m.type !== 'error') trim(c); };
  world.lightAt = (x, y, z) => { if (S.day) return [15, 6]; const l = lightAt(x, y, z); return [l[0], Math.max(l[1], S.floor)]; };
  if (bare && o.blocks) world.setBare = () => {};
  return { layouts: S.L.length };
};

// ------------------------------------------------------------------------------------------------- a layout's blocks
const inBox = (b, x, y, z) => x >= b[0] && y >= b[1] && z >= b[2] && x <= b[3] && y <= b[4] && z <= b[5];
function trim(c) {
  const b = S.box, own = S.own;
  for (const mesh of c.meshes) {
    const g = mesh.geometry, pos = g.attributes.position.array, nor = g.attributes.aNor.array, idx = g.index.array, light = g.attributes.aLight, keep = [], of = [];
    for (let i = 0; i < idx.length; i += 6) {
      const q = Math.min(idx[i], idx[i + 1], idx[i + 2], idx[i + 3], idx[i + 4], idx[i + 5]), m = [0, 0, 0];
      for (let k = 0; k < 4; k++) for (let a = 0; a < 3; a++) m[a] += pos[(q + k) * 3 + a] / 64;
      const p = m.map((v, a) => Math.floor(v - 0.02 * Math.sign(nor[q * 4 + a]))), x = p[0] + c.cx * 16, z = p[2] + c.cz * 16;
      if (!b || !inBox(b, x, p[1], z)) continue;
      if (S.o.walls === false && p[1] >= S.at[1] && !own.has(x + ',' + p[1] + ',' + z)) continue;
      for (let k = 0; k < 6; k++) keep.push(idx[i + k]);
      of.push(x + ',' + p[1] + ',' + z);
    }
    g.setIndex(keep);
    mesh.userData.light = light.array.slice(); mesh.userData.keep = keep; mesh.userData.of = of;
  }
  shine(c);
}
// by day every face is as light as outdoors; in the hive's night the lamps of the halls beyond the box give what they give
// the stand there (S.floor)
function shine(c) {
  for (const mesh of c.meshes) {
    const a = mesh.geometry.attributes.aLight, was = mesh.userData.light;
    if (!was) continue;
    a.array.set(was);
    for (let i = 0; i < a.array.length; i += 4) { if (S.day) a.array[i] = 240; else a.array[i + 1] = Math.max(a.array[i + 1], S.floor * 16); }
    a.needsUpdate = true;
  }
}
// the blocks between the camera and the machine left out of a view (null: every block is drawn)
function leaveOut(cells) {
  for (const k of S.wanted) {
    const c = S.world.chunks.get(k);
    for (const mesh of c && c.meshes || []) {
      const { keep, of } = mesh.userData;
      if (!keep) continue;
      const out = [];
      for (let q = 0; q < of.length; q++) if (!cells || !cells.has(of[q])) for (let j = 0; j < 6; j++) out.push(keep[q * 6 + j]);
      mesh.geometry.setIndex(out);
    }
  }
}
const idOf = (name) => { const i = S.reg.blocks.findIndex((b) => b && b.name === name); return i < 0 ? 0 : i; };
function lay(L, n) {
  const X = 8 + n * GAP, Y = 40, Z = 8, b = L.box, rock = idOf('stone'), chunks = new Map();
  S.at = [X, Y, Z]; S.box = [X + b[0], Y + b[1], Z + b[2], X + b[3], Y + b[4], Z + b[5]]; S.own = new Set();
  const c0 = [(S.box[0] >> 4) - 1, (S.box[2] >> 4) - 1], c1 = [(S.box[3] >> 4) + 1, (S.box[5] >> 4) + 1];
  for (let cx = c0[0]; cx <= c1[0]; cx++) for (let cz = c0[1]; cz <= c1[1]; cz++) chunks.set(cx + ',' + cz, { cx, cz, ids: new Uint16Array(VOL).fill(rock), meta: new Uint8Array(VOL), tiles: {} });
  const put = (dx, dy, dz, id, meta = 0, tile = null) => {
    const x = X + dx, y = Y + dy, z = Z + dz, c = chunks.get((x >> 4) + ',' + (z >> 4)), i = (((x & 15) << 4) | (z & 15)) * H + y;
    c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile;
  };
  for (let x = b[0]; x <= b[3]; x++) for (let z = b[2]; z <= b[5]; z++) for (let y = b[1]; y <= b[4]; y++) put(x, y, z, 0);
  for (const [x, y, z, name, meta] of L.cells) if (name !== 'neighbour') put(x, y, z, idOf(name), meta);
  const M = kindMeta(L.kind), t = L.tile || { type: 'hdev', kind: L.kind, dev: 'h1:' + L.kind + ':' + L.i, v: 1, f: L.f, occ: [], lk: [], cfg: {} };
  t.st = Object.assign({}, t.st, M && M.demo ? JSON.parse(JSON.stringify(M.demo.st || {})) : null, S.o.st || null);
  t.pw = Number.isFinite(S.o.pw) ? S.o.pw : 0.85;
  if (S.o.empty) { t.occ = t.occ.map(() => null); t.lk = t.occ.slice(); L.people = []; }
  S.wanted = new Set();
  for (const [x, y, z, name, meta] of L.parts) {
    const anchor = !x && !y && !z;
    put(x, y, z, idOf(name), meta, anchor ? t : { type: 'hpart', dev: t.dev });
    S.own.add((X + x) + ',' + (Y + y) + ',' + (Z + z));
  }
  for (let cx = S.box[0] >> 4; cx <= S.box[3] >> 4; cx++) for (let cz = S.box[2] >> 4; cz <= S.box[5] >> 4; cz++) S.wanted.add(cx + ',' + cz);
  S.world.setCenter(X, Z);
  S.keys = [...chunks.keys()];
  for (const c of chunks.values()) {                                          // (as GET /api/chunk gives them)
    const tj = new TextEncoder().encode(JSON.stringify(c.tiles)), buf = new ArrayBuffer(20 + VOL * 3 + tj.length + 4 + 256), dv = new DataView(buf);
    'SWC1'.split('').forEach((ch, i) => dv.setUint8(i, ch.charCodeAt(0)));
    dv.setInt32(4, c.cx, true); dv.setInt32(8, c.cz, true); dv.setUint32(12, 1, true); dv.setUint32(16, tj.length, true);
    new Uint8Array(buf, 20, VOL * 2).set(new Uint8Array(c.ids.buffer)); new Uint8Array(buf, 20 + VOL * 2, VOL).set(c.meta); new Uint8Array(buf, 20 + VOL * 3, tj.length).set(tj);
    const e = 20 + VOL * 3 + tj.length; 'BIOM'.split('').forEach((ch, i) => dv.setUint8(e + i, ch.charCodeAt(0))); new Uint8Array(buf, e + 4, 256).fill(4);
    S.world._ingest(c.cx, c.cz, buf);
  }
  // the people, as a snapshot of the server gives them
  const mode = M && M.standin && M.standin.on ? M.standin.on : 'endure';
  S.ents.onApps(Object.fromEntries(L.people.map((p) => [p.id, p.app])));
  S.ents.onSnapshot({ tick: S.tick += 2, list: L.people.map((p) => ({ id: p.id, type: 'npc', p: [X + p.p[0], Y + p.p[1], Z + p.p[2]], yaw: p.yaw, anim: 'idle', pose: 'hold', expr: ['scared', 0.45], look: null,
    name: p.name, hp: 1, v: 0, hold: Object.assign({}, p.hold, { m: mode, sg: 0, sa: 0.15, ey: 1, at: [X, Y, Z], f: L.f, s: p.s }) })) });
}
async function meshed() {
  const t0 = real();
  for (;;) {
    S.world._schedule();
    let left = 0;
    for (const k of S.wanted) { const c = S.world.chunks.get(k); if (!c || !c.light || c.dirty || c.meshing) left++; }
    if (!left) return true;
    if (real() - t0 > 90000) return false;
    await sleep(4);
  }
}

// ------------------------------------------------------------------------------------------------- light, frames, cameras
function light(day) {
  S.day = day;
  for (const k of S.wanted) { const c = S.world.chunks.get(k); if (c) shine(c); }
}
function frame(cam, near) {
  const { env, ents, hub, world } = S, sh = world.materials.shared;
  clock += DT * 1000;
  env.update(DT, cam.position);
  for (const m of [env.sky, env.sun, env.moon, env.stars, env.rain]) if (m) m.visible = false;
  const cl = env.clouds && (env.clouds.group || env.clouds.mesh); if (cl) cl.visible = false;
  if (S.day) { sh.uShadowOn.value = 0; sh.uCloudShadow.value = 0; sh.uFogNear.value = 500; sh.uFogFar.value = 1000; sh.uHaze.value = 0; }
  ents.update(DT, near);
  hub.update(DT, near);
}
const frames = (n, cam = S.cam, near = S.near) => { for (let i = 0; i < n; i++) frame(cam, near); };
function aim(cam, pos, look, up = null) {
  cam.position.copy(pos);
  cam.up.copy(up || V(0, 1, 0));
  cam.lookAt(look);
  cam.updateMatrixWorld(true);
  cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
}
// as near as shows all of a box, from a direction
function fit(cam, box, dir, fov, up = null) {
  const c = box.getCenter(V(0, 0, 0)), pts = [];
  for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) pts.push(V(x, y, z));
  cam.fov = fov; cam.updateProjectionMatrix();
  let lo = 0.5, hi = 200;
  for (let i = 0; i < 26; i++) {
    const d = (lo + hi) / 2;
    aim(cam, c.clone().addScaledVector(dir, d), c, up);
    const ok = pts.every((p) => { const q = p.clone().applyMatrix4(cam.matrixWorldInverse); if (q.z > -0.1) return false; q.applyMatrix4(cam.projectionMatrix); return Math.abs(q.x) < 0.95 && Math.abs(q.y) < 0.93; });
    if (ok) hi = d; else lo = d;
  }
  aim(cam, c.clone().addScaledVector(dir, hi), c, up);
  return hi;
}
const solidId = (id) => id > 0 && T.opaque[id];
const coverAt = (x, y, z) => { const c = [Math.floor(x), Math.floor(y), Math.floor(z)], id = S.world.get(...c); return id > 0 && (T.solid[id] || T.opaque[id]) && inBox(S.box, ...c) && !S.own.has(c.join()); };   // (a wall, a fence, a rail: what stands before a machine)
const rockAt = (x, y, z) => { const c = [Math.floor(x), Math.floor(y), Math.floor(z)]; return inBox(S.box, ...c) ? solidId(S.world.get(...c)) && !S.own.has(c.join()) : null; };   // (null: nobody knows)

// ------------------------------------------------------------------------------------------------- what of the machine is where
// its solid parts' points (not its light, its glass, its mist), in the world
function points(dev, most = 24000) {
  const out = [], M = new THREE.Matrix4(), p = V(0, 0, 0), all = [];
  for (const root of [dev.vis.grp, dev.vis.att]) {
    root.updateMatrixWorld(true);
    root.traverseVisible((o) => {
      if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return;
      const m = Array.isArray(o.material) ? o.material[0] : o.material;
      if (!m || m.transparent || m.depthWrite === false || m.blending !== THREE.NormalBlending) return;
      const n = o.geometry.attributes.position.count, k = o.isInstancedMesh ? o.count : 1;
      if (n * k) all.push([o, n, k]);
    });
  }
  const total = all.reduce((a, e) => a + e[1] * e[2], 0), step = Math.max(1, Math.ceil(total / most));
  let at = 0;
  for (const [o, n, k] of all) for (let i = 0; i < k; i++) {
    if (o.isInstancedMesh) { o.getMatrixAt(i, M); M.premultiply(o.matrixWorld); } else M.copy(o.matrixWorld);
    if (Math.abs(M.determinant()) < 1e-12) { at += n; continue; }
    const pos = o.geometry.attributes.position;
    for (let j = (step - at % step) % step; j < n; j += step) { p.fromBufferAttribute(pos, j).applyMatrix4(M); out.push(p.x, p.y, p.z); }
    at += n;
  }
  return out;
}
function measure(L, dev) {
  const [X, Y, Z] = S.at, r = { people: [] }, B = new THREE.Box3(), P = dev && dev.vis ? points(dev) : [], other = new Set(L.other.map((c) => (X + c[0]) + ',' + (Y + c[1]) + ',' + (Z + c[2]))),
    theirs = new Set(L.cells.filter((c) => c[3] === 'neighbour').map((c) => (X + c[0]) + ',' + (Y + c[1]) + ',' + (Z + c[2])));
  let deep = 0, inOther = 0, inTheirs = 0, beyond = 0;
  const touch = { floor: false, wall: false, vault: false };
  for (let i = 0; i < P.length; i += 3) {
    const x = P[i], y = P[i + 1], z = P[i + 2], k = Math.floor(x) + ',' + Math.floor(y) + ',' + Math.floor(z);
    B.expandByPoint(V(x, y, z));
    const here = rockAt(x, y, z);
    if (here === null) { beyond++; continue; }
    if (other.has(k)) inOther++;
    if (theirs.has(k)) inTheirs++;
    if (here && [[0.2, 0, 0], [-0.2, 0, 0], [0, 0.2, 0], [0, -0.2, 0], [0, 0, 0.2], [0, 0, -0.2]].every((d) => rockAt(x + d[0], y + d[1], z + d[2]) !== false)) deep++;
    if (!touch.floor && (here || rockAt(x, y - 0.08, z)) && rockAt(x, y + 0.3, z) === false) touch.floor = true;
    if (!touch.vault && (here || rockAt(x, y + 0.08, z)) && rockAt(x, y - 0.3, z) === false) touch.vault = true;
    if (!touch.wall && [[0.08, 0], [-0.08, 0], [0, 0.08], [0, -0.08]].some((d) => rockAt(x + d[0], y, z + d[1])) && rockAt(x, y + 0.4, z) !== false) touch.wall = true;
  }
  const n = P.length / 3 || 1, pc = (v) => +(100 * v / n).toFixed(1);
  r.solid = P.length / 3; r.inRock = pc(deep); r.inOther = pc(inOther); r.inTheirs = pc(inTheirs); r.beyond = pc(beyond);
  r.touches = Object.keys(touch).filter((k) => touch[k]);
  r.stub = !!(kindDef(L.kind) || {}).stub;
  r.size = B.isEmpty() ? null : B.getSize(V(0, 0, 0)).toArray().map((v) => +v.toFixed(2));
  r.low = B.isEmpty() ? null : +(B.min.y - Y).toFixed(2); r.high = B.isEmpty() ? null : +(B.max.y - Y).toFixed(2);
  const Q = V(0, 0, 0), J = V(0, 0, 0);
  for (const p of L.people) {
    const e = S.ents.map.get(p.id), h = { s: p.s };
    if (dev && e) {
      const hold = e.last.hold, cp = [0, 0, 0], cr = { y: 0 };
      h.carried = !!(S.hub.carriedFrame && S.hub.carriedFrame(hold, cp, cr));
      // (a kind of one place says itself where its seat is; one of many follows tile.g, and how near it comes to her tells)
      const seat = L.people.length === 1 && dev.K.seats.length === 1 ? dev.K.seats[0] : null;
      if (seat && !h.carried) {
        S.D._toWorld(dev, Q.set(seat[0], seat[1], seat[2]));
        const turn = dev.yaw + seat[3] - p.yaw;
        h.off = +Math.hypot(Q.x - (X + p.p[0]), Q.y - (Y + p.p[1]), Q.z - (Z + p.p[2])).toFixed(2);
        h.turn = Math.round(Math.abs(Math.atan2(Math.sin(turn), Math.cos(turn))) * 180 / Math.PI);
      }
      if (e.model && e.model.j) {
        e.model.group.updateMatrixWorld(true);
        let near = Infinity;
        for (const k of ['hips', 'chest', 'neck', 'head', 'footL', 'footR']) {
          const j = e.model.j[k]; if (!j) continue;
          j.getWorldPosition(J);
          for (let i = 0; i < P.length; i += 3) { const a = P[i] - J.x, b = P[i + 1] - J.y, c = P[i + 2] - J.z, d2 = a * a + b * b + c * c; if (d2 < near) near = d2; }
        }
        if (P.length) h.near = +Math.sqrt(near).toFixed(2);
        h.inside = [];
        for (const k of ['head', 'hips', 'footL', 'footR', 'kneeL', 'kneeR']) { const j = e.model.j[k]; if (!j) continue; j.getWorldPosition(J); B.expandByPoint(J); if (rockAt(J.x, J.y + (k.startsWith('foot') ? 0.1 : 0), J.z)) h.inside.push(k); }
        if (!h.inside.length) delete h.inside;
      }
    }
    r.people.push(h);
  }
  // what a picture has to show: the machine, its cells, whoever stands before it
  for (const c of L.parts) B.expandByPoint(V(X + c[0], Y + c[1], Z + c[2])).expandByPoint(V(X + c[0] + 1, Y + c[1] + 0.3, Z + c[2] + 1));
  if (L.stand) B.expandByPoint(V(X + L.stand[0], Y + L.stand[1], Z + L.stand[2])).expandByPoint(V(X + L.stand[0] + 1, Y + L.stand[1] + 1.8, Z + L.stand[2] + 1));
  const lim = V(X + 0.5, Y, Z + 0.5);
  B.min.max(lim.clone().addScalar(-30)); B.max.min(lim.clone().addScalar(30));
  return [r, B];
}

// ------------------------------------------------------------------------------------------------- what stands in the way
// the places a view is of: some of the machine's own points that are not in rock, and hers
function marked(L, dev) {
  const P = dev && dev.vis ? points(dev, 900) : [], out = [], p = V(0, 0, 0);
  for (let i = 0; i < P.length; i += 3) if (!rockAt(P[i], P[i + 1], P[i + 2]) && P[i + 1] > S.at[1] - 0.05) out.push([P[i], P[i + 1], P[i + 2]]);
  for (const q of L.people) { const e = S.ents.map.get(q.id); if (e && e.model && e.model.j) for (const k of ['head', 'chest', 'hips', 'footL', 'footR']) if (e.model.j[k]) { e.model.j[k].getWorldPosition(p); out.push([p.x, p.y, p.z]); } }
  if (!out.length) for (const c of L.parts) out.push([S.at[0] + c[0] + 0.5, S.at[1] + c[1] + 0.5, S.at[2] + c[2] + 0.5]);
  return out;
}
// the blocks between a camera and those places, and how much of the places it sees past them
function before(eye, pts, into = null) {
  const cells = new Map();
  let seen = 0;
  for (const p of pts) {
    const d = [p[0] - eye.x, p[1] - eye.y, p[2] - eye.z], len = Math.hypot(...d), n = Math.ceil(len / 0.12);
    let free = true, last = '';
    for (let i = 1; i < n; i++) {
      const t = i / n;
      if (len * (1 - t) < 0.3) break;
      const x = eye.x + d[0] * t, y = eye.y + d[1] * t, z = eye.z + d[2] * t;
      if (!coverAt(x, y, z)) continue;
      free = false;
      const k = Math.floor(x) + ',' + Math.floor(y) + ',' + Math.floor(z);
      if (k !== last) cells.set(last = k, (cells.get(k) || 0) + 1);
    }
    if (free) { seen++; if (into) into.push(p); }
  }
  return { cells, seen: pts.length ? seen / pts.length : 1 };
}
// which way somebody turns her head who wants to see the machine from where she stands: where most of what she can see of it is
// in her view at once (the nearer the more it counts), else the way "rather" points
function turnTo(eye, pts, cam, rather) {
  const vis = []; before(eye, pts, vis);
  const ty = Math.tan(cam.fov * Math.PI / 360) * 0.92, tx = ty * cam.aspect, dir = V(0, 0, 0), rt = V(0, 0, 0), up = V(0, 0, 0), d = V(0, 0, 0);
  let best = null, bs = 0;
  for (let a = 0; a < 32; a++) for (const el of [-0.45, -0.2, 0, 0.2, 0.45, 0.7]) {
    dir.set(Math.sin(a / 16 * Math.PI) * Math.cos(el), Math.sin(el), Math.cos(a / 16 * Math.PI) * Math.cos(el));
    rt.set(-dir.z, 0, dir.x).normalize(); up.crossVectors(rt, dir);
    let n = 0;
    for (const p of vis) {
      const w = d.set(p[0] - eye.x, p[1] - eye.y, p[2] - eye.z).dot(dir);
      if (w > 0.3 && Math.abs(d.dot(rt)) < tx * w && Math.abs(d.dot(up)) < ty * w) n += (1.5 - Math.max(Math.abs(d.dot(rt)) / (tx * w), Math.abs(d.dot(up)) / (ty * w))) / (1 + 0.15 * w);
    }
    n *= 1 + 0.08 * dir.dot(rather);
    if (n > bs) { bs = n; best = dir.clone(); }
  }
  return best;
}

// ------------------------------------------------------------------------------------------------- the marks
function marks(L, dev) {
  const g = new THREE.Group(), [X, Y, Z] = S.at;
  const lines = (cells, colour, grow, deep = true) => {
    if (!cells.length) return;
    const v = [];
    for (const [x, y, z] of cells) {
      const a = [X + x - grow, Y + y - grow, Z + z - grow], b = [X + x + 1 + grow, Y + y + 1 + grow, Z + z + 1 + grow], c = [];
      for (let i = 0; i < 8; i++) c.push([i & 1 ? b[0] : a[0], i & 2 ? b[1] : a[1], i & 4 ? b[2] : a[2]]);
      for (const [i, j] of [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]]) v.push(...c[i], ...c[j]);
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
    const m = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: colour, depthTest: deep, fog: false, transparent: true, opacity: 0.95 }));
    m.renderOrder = 50; m.frustumCulled = false; g.add(m);
  };
  lines(L.parts.filter((c) => c[0] || c[1] || c[2]), 0x66b8ff, -0.02);
  lines([[0, 0, 0]], 0xffffff, -0.01);
  lines(L.other, 0xffb020, -0.06);
  lines(L.cells.filter((c) => c[3] === 'neighbour'), 0xff5040, -0.08);
  if (L.stand) {
    const [x, y, z] = [X + L.stand[0] + 0.5, Y + L.stand[1] + 0.03, Z + L.stand[2] + 0.5], to = V(X + 0.5 - x, 0, Z + 0.5 - z), len = to.length();
    const mat = new THREE.MeshBasicMaterial({ color: 0x30e070, fog: false, transparent: true, opacity: 0.85 });
    const disc = new THREE.Mesh(new THREE.RingGeometry(0.22, 0.32, 24).rotateX(-Math.PI / 2), mat); disc.position.set(x, y, z); disc.renderOrder = 50; g.add(disc);
    if (len > 0.1) { to.normalize(); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.24, 12).rotateX(Math.PI / 2), mat); tip.position.set(x + to.x * 0.44, y, z + to.z * 0.44); tip.rotation.y = Math.atan2(to.x, to.z); tip.renderOrder = 50; g.add(tip); }
  }
  // where a unit's hand goes: the kind's service rows, as this layout has them
  const K = kindDef(L.kind), svc = dev && (dev.service || (K && K.service));
  if (svc) {
    const mat = new THREE.MeshBasicMaterial({ color: 0xd060ff, fog: false, depthTest: false, transparent: true, opacity: 0.9 }), dot = new THREE.SphereGeometry(0.045, 10, 8);
    for (const k in svc) {
      const row = svc[k], q = Array.isArray(row) && row[1];
      if (!Array.isArray(q) || q.length < 3 || !q.every(Number.isFinite)) continue;
      const own = row[3] !== 'a', m = new THREE.Mesh(dot, mat);
      m.position.set((own ? dev.ox : X + 0.5) + q[0] * dev.cos + q[2] * dev.sin, (own ? dev.oy : Y) + q[1], (own ? dev.oz : Z + 0.5) - q[0] * dev.sin + q[2] * dev.cos); m.renderOrder = 51; g.add(m);
    }
  }
  return g;
}

// ------------------------------------------------------------------------------------------------- a layout's row
const cellFree = (x, y, z) => { const id = S.world.get(Math.floor(x), Math.floor(y), Math.floor(z)); return id <= 0 || !T.solid[id]; };
window.__row = async (i, views) => {
  const L = S.L[i], t0 = real(), W = S.o.w, Hh = S.o.h;
  S.floor = L.light || 0;
  lay(L, i);
  const [X, Y, Z] = S.at, f = DIRS[L.f & 3], front = V(f[0], 0, f[1]);
  aim(S.near, V(X + 0.5, Y + 2, Z + 0.5).addScaledVector(front, 4.5), V(X + 0.5, Y + 1.2, Z + 0.5));
  aim(S.cam, S.near.position, V(X + 0.5, Y + 1.2, Z + 0.5));
  S.game.player.pos = [X + 0.5, Y, Z + 0.5];
  light(false);
  let ok = await meshed();
  const D = S.D, dev = D.devAt(X, Y, Z);
  for (let k = 0; k < 40 && !(dev && dev.vis); k++) frames(3);
  frames(30);                                              // (the models stand: the world is told, a quarter second later)
  ok = await meshed() && ok;
  frames(10);
  ok = await meshed() && ok;
  const [r, B] = measure(L, dev);
  if (!ok) r.unmeshed = true;
  if (!dev) r.missing = true;
  const mk = S.o.marks === false ? null : marks(L, dev);
  if (mk) { mk.visible = false; S.scene.add(mk); }
  const strip = document.createElement('canvas');
  strip.width = W * views.length; strip.height = Hh;
  const g = strip.getContext('2d');
  const right = V(-f[1], 0, f[0]);
  const from = (az, el) => front.clone().multiplyScalar(Math.cos(az)).addScaledVector(right, Math.sin(az)).multiplyScalar(Math.cos(el)).setY(Math.sin(el)).normalize();
  const aims = marked(L, dev), gone = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x5c6670, fog: false, transparent: true, opacity: 0.55 }));
  gone.frustumCulled = false; gone.visible = false; S.scene.add(gone);
  const openUp = () => {
    const b = before(S.cam.position, aims), cells = new Set(b.cells.keys()), v = [];
    leaveOut(cells);
    // (the outline of what was left out: the edges of its outer faces)
    for (const k of cells) {
      const [x, y, z] = k.split(',').map(Number);
      for (const [a, b1, c1] of [[0, 1, 2], [1, 2, 0], [2, 0, 1]]) for (const i of [0, 1]) for (const j of [0, 1]) {
        const o = [0, 0, 0], n1 = [0, 0, 0], n2 = [0, 0, 0]; n1[b1] = i ? 1 : -1; n2[c1] = j ? 1 : -1;
        const has = (d) => cells.has([x + d[0], y + d[1], z + d[2]].join());
        if (has(n1) || has(n2)) continue;
        o[b1] = i; o[c1] = j;
        const e = o.slice(); e[a] = 1;
        v.push(x + o[0], y + o[1], z + o[2], x + e[0], y + e[1], z + e[2]);
      }
    }
    gone.geometry.dispose(); gone.geometry = new THREE.BufferGeometry(); gone.geometry.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
    gone.visible = v.length > 0 && S.o.marks !== false;
    return cells.size;
  };
  for (const [v, name] of views.entries()) {
    const day = name !== 'eye';
    let c = B.getCenter(V(0, 0, 0)), nobody = false;
    if (day !== S.day) light(day);
    leaveOut(null); gone.visible = false;
    if (name === 'eye') {
      const s = L.stand ? [X + L.stand[0] + 0.5, Y + L.stand[1], Z + L.stand[2] + 0.5] : [X + 0.5 + f[0] * 2, Y, Z + 0.5 + f[1] * 2];
      const look = V(c.x, Math.max(s[1] + 0.7, Math.min(s[1] + 2.6, c.y)), c.z), back = V(s[0] - look.x, 0, s[2] - look.z);
      if (back.length() < 0.8) { look.set(X + 0.5, look.y, Z + 0.5); back.set(s[0] - look.x, 0, s[2] - look.z); }
      if (back.length() < 0.3) back.copy(front);
      back.normalize();
      let d = 0;
      while (d < 1.4 && [0.15, 1, 1.75].every((h) => cellFree(s[0] + back.x * (d + 0.35), s[1] + h, s[2] + back.z * (d + 0.35)))) d += 0.2;
      S.cam.fov = 75; S.cam.updateProjectionMatrix();
      // (a step back if there is room, and her eyes on what she sees of it: a lectern before her, a vessel under the vault)
      const eye = V(s[0] + back.x * d, s[1] + EYE, s[2] + back.z * d), way = turnTo(eye, aims, S.cam, V(look.x - eye.x, 0, look.z - eye.z).normalize());
      aim(S.cam, eye, way ? eye.clone().add(way) : look);
      S.near.position.copy(S.cam.position);
    } else if (name === 'her') {
      // (all her joints, from before her and a little to her side)
      const of = (p) => S.ents.map.get(p.id), have = L.people.filter((p) => of(p) && of(p).model && of(p).model.j);
      const worse = (q) => { const h = r.people[L.people.indexOf(q)]; return Math.max(h.off || 0, h.near > 0.4 ? h.near : 0); };
      const p = have.find((q) => q.s === S.o.place) || have.reduce((a, q) => (!a || worse(q) > worse(a) + 0.05 ? q : a), null);
      nobody = !p;
      if (p) {
        const b = new THREE.Box3(), q = V(0, 0, 0), m = of(p).model, d = V(0, 0, 0), side = V(0, 0, 0);
        m.group.updateMatrixWorld(true);
        for (const k in m.j) if (m.j[k] && m.j[k].isObject3D) b.expandByPoint(m.j[k].getWorldPosition(q));
        b.expandByScalar(0.22);
        m.j.chest.getWorldDirection(d).multiplyScalar(-1).setY(0);                            // (the models face -z)
        if (d.length() < 0.35) d.copy(front);
        d.normalize(); side.set(-d.z, 0, d.x);
        c = b.getCenter(V(0, 0, 0));
        const dir = d.multiplyScalar(0.8).addScaledVector(side, 0.6).setY(0.35).normalize();
        fit(S.cam, b, dir, 34); openUp();
        S.near.position.copy(c).addScaledVector(dir, 2.5);
      }
    } else {
      // (from the front and a little to one side, or from where the walls hide least of it)
      const turns = name === 'top' ? [0] : name === 'back' ? [Math.PI - 0.75, Math.PI + 0.75] : [0.62, -0.62, 0.35, -0.35, 0.12];
      const dirOf = (az) => (name === 'top' ? V(0, 1, 0) : from(az, name === 'back' ? 0.5 : 0.36));
      let best = turns[0], bs = -1;
      for (const az of turns) { fit(S.cam, B, dirOf(az), 34); const q = before(S.cam.position, aims).seen; if (q > bs + 0.08) { bs = q; best = az; } if (bs > 0.92) break; }
      const dir = dirOf(best), d = fit(S.cam, B, dir, name === 'top' ? 24 : 34, name === 'top' ? front : null);
      openUp();
      S.near.position.copy(c).addScaledVector(dir, Math.min(d, 6));
    }
    S.near.up.copy(S.cam.up); S.near.quaternion.copy(S.cam.quaternion); S.near.updateMatrixWorld(true);
    S.scene.background = day ? new THREE.Color(0.42, 0.47, 0.5) : new THREE.Color(0.004, 0.006, 0.006);
    if (mk) mk.visible = day;
    frames(v === 0 || day !== (views[v - 1] !== 'eye') ? 45 : 8);
    S.renderer.info.autoReset = true;
    if (nobody) { g.fillStyle = '#1a1d20'; g.fillRect(v * W, 0, W, Hh); g.fillStyle = '#a8b4ac'; g.font = '13px sans-serif'; g.fillText('nobody is held here', v * W + 12, Hh / 2); continue; }
    S.renderer.render(S.scene, S.cam);
    if (name === 'eye' || r.draws === undefined) r.draws = S.renderer.info.render.calls;
    g.drawImage(S.renderer.domElement, 0, 0, W, Hh, v * W, 0, W, Hh);
    g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(v * W, 0, 40, 16);
    g.fillStyle = '#e8f0e8'; g.font = '11px monospace'; g.fillText(name, v * W + 4, 12);
  }
  S.scene.remove(gone); gone.geometry.dispose(); gone.material.dispose();
  if (mk) { S.scene.remove(mk); mk.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); }
  S.strips = S.strips || new Map();
  S.strips.set(i, strip);
  S.ents.onSnapshot({ tick: S.tick += 2, list: [] });
  for (const k of S.keys) { const c = S.world.chunks.get(k); if (c) S.world._unload(k, c); }
  r.errors = D && D._errs ? [...D._errs.keys()].filter((e) => !(S.said = S.said || new Set()).has(e) && S.said.add(e)) : [];
  r.ms = Math.round(real() - t0);
  return r;
};

// ------------------------------------------------------------------------------------------------- a sheet: rows of layouts
const KEY = [['#ffffff', 'its anchor'], ['#66b8ff', 'its other cells'], ['#30e070', 'where one stands at it'], ['#d060ff', "a unit's hand (service)"], ['#ffb020', 'rock in other places like this'],
  ['#ff5040', "another machine's cell"], ['#5c6670', 'a block left out of the view']];
window.__sheet = async ({ file, title, rows, cols, key }) => {
  const W = S.o.w, Hh = S.o.h, lab = 46, top = key ? 46 : 28, cv = document.createElement('canvas');
  cv.width = W * cols; cv.height = top + rows.length * (Hh + lab);
  const g = cv.getContext('2d');
  g.fillStyle = '#121416'; g.fillRect(0, 0, cv.width, cv.height);
  g.textBaseline = 'middle'; g.fillStyle = '#e8e6d8'; g.font = '15px sans-serif'; g.fillText(title, 6, 14, cv.width - 12);
  if (key) {
    g.font = '11px sans-serif';
    let x = 8;
    const all = KEY.reduce((a, e) => a + g.measureText(e[1]).width + 24, 0), k = Math.min(1, (cv.width - 16) / all);
    for (const [col, what] of KEY) { g.strokeStyle = col; g.lineWidth = 2; g.strokeRect(x, 31, 9, 9); g.fillStyle = '#a8b4ac'; const w = g.measureText(what).width * k; g.fillText(what, x + 13, 36, w); x += w + 24 * k; }
  }
  rows.forEach((r, n) => {
    const y = top + n * (Hh + lab);
    g.fillStyle = r.bad ? '#ff8a7a' : '#f0e6b0'; g.font = '14px sans-serif'; g.fillText(r.label, 6, y + 13, cv.width - 12);
    g.fillStyle = r.bad ? '#ff8a7a' : '#a8b4ac'; g.font = '12px sans-serif'; g.fillText(r.sub, 6, y + 32, cv.width - 12);
    if (S.strips.has(r.i)) g.drawImage(S.strips.get(r.i), 0, y + lab);
    S.strips.delete(r.i);
  });
  const blob = await new Promise((ok) => cv.toBlob(ok, 'image/png'));
  const res = await fetch('/__out/' + encodeURIComponent(file), { method: 'POST', body: blob });
  if (!res.ok) throw new Error('the sheet ' + file + ' could not be written');
  return [cv.width, cv.height];
};
window.__shaderErrors = () => S.shaderErrors.splice(0);
window.__ready = true;
`;

// ============================================================================================== in Node
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml' };
const NOISE = /GPU stall|swiftshader|Automatic fallback|GL Driver Message|WebGL: too many errors|KHR_parallel_shader_compile/i;

// what the pictures are made from, by the server's own code (tools/hollow_layouts.py --stage)
export function layoutStage(kinds, facing = null, root = ROOT) {
  const r = spawnSync('python3', ['-B', path.join(root, 'tools', 'hollow_layouts.py'), '--stage', kinds.join(','), ...(facing === null ? [] : ['--facing', String(facing)])],
    { encoding: 'utf8', maxBuffer: 1 << 29, env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  if (r.status !== 0) throw new Error('hollow_layouts.py failed: ' + (r.stderr || r.error || '').toString().slice(-1500));
  return JSON.parse(r.stdout.slice(r.stdout.indexOf('{')));
}

// a layout's numbers in words, and whether something in them is wrong
export function said(L, r) {
  const out = [], bad = [];
  if (L.error) bad.push('its code fails: ' + L.error);
  if (r.failed) bad.push(r.failed);
  if (r.missing) bad.push('no device came of its tile');
  if (r.unmeshed) bad.push('not all of its chunks were meshed in time');
  const off = r.people ? r.people.filter((p) => p.off > 0.25 || p.turn > 20) : [], far = off.length ? Math.max(...off.map((p) => p.off)) : 0;
  if (r.stub) out.push('a placeholder: no model yet');
  if (off.length) bad.push(`${off.length === 1 ? 'place ' + off[0].s + ' is' : off.length + ' places are'} held up to ${far} m${off.some((p) => p.turn > 20) ? ' and ' + Math.max(...off.map((p) => p.turn)) + ' degrees' : ''} from the model's seat`);
  else if (r.people && r.people.length) out.push(r.people.every((p) => p.carried) ? 'carried by the machine' : r.people.some((p) => p.off !== undefined) ? `held ${Math.max(0, ...r.people.map((p) => p.off || 0))} m from the model's seat` : `${r.people.length} places`);
  const lone = r.stub ? [] : (r.people || []).filter((p) => p.near > 0.4);
  if (lone.length) bad.push(`nothing of the machine within ${Math.min(...lone.map((p) => p.near))} m of ${lone.length === 1 ? 'the woman in place ' + lone[0].s : 'those in places ' + lone.map((p) => p.s).join(', ')}`);
  const ins = (r.people || []).filter((p) => p.inside);
  if (ins.length) bad.push(ins.map((p) => `place ${p.s}: her ${p.inside.join(', ')} inside a wall`).join('; '));
  if (r.size) {
    out.push(`${r.size.join(' x ')} m, from ${r.low} to ${r.high}`, r.touches.length ? 'touches ' + r.touches.join(', ') : '');
    if (!r.touches.length && !r.stub) bad.push('it floats: nothing of it touches the floor, a wall or the vault');
    if (r.inRock) (r.inRock > 25 ? bad : out).push(`${r.inRock} % of it inside rock`);
    if (r.inTheirs) (r.inTheirs > 1 ? bad : out).push(`${r.inTheirs} % in another machine's cells`);
    if (r.inOther) out.push(`${r.inOther} % in cells that are rock in other places`);
  }
  for (const e of r.errors || []) bad.push('error: ' + e);
  return { bad: bad.length > 0, text: [...bad, ...out].filter(Boolean).join('; ') };
}

// The pictures of these kinds. browser: a Playwright browser (left open); say: a function for a line of progress.
// -> { files, rows: [{kind, i, name, ...numbers}], errors, shaderErrors }
export async function layoutPictures({ browser, kinds, out, views = ['day', 'eye'], size = [512, 384], only = null, facing = null, marks = true, walls = true, blocks = false, empty = false, st = null, pw = null,
  place = null, prefix = 'layouts_', root = ROOT, say = () => {} }) {
  const data = layoutStage(kinds, facing, root), web = path.join(root, 'web'), errors = [], res = { files: [], rows: [], errors, shaderErrors: [] };
  const json = JSON.stringify(data);
  const server = http.createServer((req, rs) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (req.method === 'POST' && u.startsWith('/__out/')) {
      const parts = [];
      req.on('data', (d) => parts.push(d));
      req.on('end', () => { fs.writeFileSync(path.join(out, path.basename(u)), Buffer.concat(parts)); rs.writeHead(200); rs.end('ok'); });
      return;
    }
    const send = (type, body) => { rs.writeHead(200, { 'Content-Type': type, 'Cache-Control': 'no-store' }); rs.end(body); };
    if (u === '/') return send('text/html', HTML);
    if (u === '/__tool/page.js') return send('text/javascript', PAGE);
    if (u === '/__stage.json') return send('application/json', json);
    const f = path.join(web, u);
    if (!f.startsWith(web + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { rs.writeHead(404); rs.end(); return; }
    rs.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    fs.createReadStream(f).pipe(rs);
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  let page = null;
  try {
    page = await browser.newPage({ viewport: { width: size[0], height: size[1] }, deviceScaleFactor: 1 });
    page.on('console', (m) => { if ((m.type() === 'error' || m.type() === 'warning') && !NOISE.test(m.text()) && !/favicon/.test((m.location() || {}).url || '')) errors.push(`${m.type()}: ${m.text()}`.slice(0, 700)); });
    page.on('pageerror', (e) => errors.push('pageerror: ' + String(e && e.stack || e).slice(0, 700)));
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
    await page.evaluate((o) => window.__init(o), { w: size[0], h: size[1], marks, walls, blocks, empty, st, pw, place });
    for (const kind of kinds) {
      const mine = data.layouts.map((L, i) => [L, i]).filter(([L]) => L.kind === kind && (!only || only.includes(L.i + 1)));
      if (!mine.length) { say(`${kind}: ${only ? 'no such layout' : 'no hive builds or grows it'}`); continue; }
      for (let s = 0; s < mine.length; s += ROWS) {
        const rows = [];
        for (const [L, i] of mine.slice(s, s + ROWS)) {
          let r;
          try { r = await page.evaluate(([k, v]) => window.__row(k, v), [i, views]); } catch (e) { r = { failed: String(e && e.message || e).slice(0, 400), people: [] }; }
          const w = said(L, r), label = `${L.i + 1} of ${L.of}: ${L.name}  -  ${L.n} in the fifteen hives (${L.sizes.join(', ')}; ${L.halls}), facing ${L.f}, free height ${L.clear[0] === L.clear[1] ? L.clear[0] : L.clear.join(' to ')} m`;
          rows.push({ i, label, sub: w.text, bad: w.bad });
          res.rows.push({ kind, i: L.i + 1, name: L.name, n: L.n, f: L.f, bad: w.bad, said: w.text, ...r });
          say(`${kind} ${L.i + 1} of ${L.of} (${L.name}), ${((r.ms || 0) / 1000).toFixed(1)} s: ${w.text}`);
          res.shaderErrors.push(...await page.evaluate(() => window.__shaderErrors()));
        }
        const file = `${prefix}${kind}${s ? '_' + (s / ROWS + 1) : ''}.png`;
        await page.evaluate((o) => window.__sheet(o), { file, title: `${kind}: ${mine.length} of ${mine[0][0].of} layouts a hive gives it, each where it stands most often${blocks ? ' - its blocks drawn' : ''}`, key: marks, rows, cols: views.length });
        res.files.push(file);
      }
    }
  } finally {
    if (page) await page.close().catch(() => null);
    server.close();
  }
  fs.writeFileSync(path.join(out, prefix === 'layouts_' ? 'layouts.json' : prefix + 'numbers.json'), JSON.stringify({ views, size, rows: res.rows, errors, shaderErrors: res.shaderErrors }, null, 1));
  return res;
}

// ---------------------------------------------------------------------------------------------- alone
function outside(p) {                                 // (nothing is written into the repository, through a link or not)
  const realOf = (q) => { let cur = path.resolve(q); const rest = []; for (;;) { try { return path.join(fs.realpathSync(cur), ...rest); } catch (e) { rest.unshift(path.basename(cur)); const up = path.dirname(cur); if (up === cur) return path.resolve(q); cur = up; } } };
  const at = realOf(p), roots = [realOf(ROOT)];
  for (let d = path.dirname(roots[0]); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) roots.push(d);
  return !roots.some((r) => { const rel = path.relative(r, at); return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel)); });
}
async function main() {
  const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
  const known = ['kinds', 'out', 'views', 'only', 'facing', 'size', 'marks', 'walls', 'blocks', 'empty', 'st', 'pw', 'place', 'help'], odd = Object.keys(args).filter((k) => !known.includes(k));
  if (args.help || typeof args.kinds !== 'string' || odd.length) {
    if (odd.length) console.log(`no such option: ${odd.map((k) => '--' + k).join(', ')}`);
    console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').filter((l, i, a) => a.slice(0, i + 1).every((x) => x.startsWith('//'))).map((l) => l.slice(3)).join('\n'));
    process.exit(args.help ? 0 : 2);
  }
  const out = path.resolve(typeof args.out === 'string' ? args.out : path.join(os.tmpdir(), TOOL));
  if (!outside(out)) { console.error(`${TOOL}: refused: the out dir ${out} lies inside the repository; give a path outside it`); process.exit(2); }
  fs.mkdirSync(out, { recursive: true });
  const views = String(args.views && args.views !== true ? args.views : 'day,eye').split(',').filter((v) => VIEWS.includes(v));
  if (!views.length) { console.error(`${TOOL}: --views: ${VIEWS.join(', ')}`); process.exit(2); }
  const only = typeof args.only === 'string' ? args.only.split(',').map(Number) : null;
  if (args.only && !(only && only.every((n) => Number.isInteger(n) && n > 0))) { console.error(`${TOOL}: --only takes the sheet's numbers: --only 2,3`); process.exit(2); }
  const size = String(args.size || '512x384').split('x').map((v) => Math.max(160, Math.min(1600, Math.floor(+v || 0))));
  const { chromium } = createRequire(import.meta.url)('playwright');
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog', '--disable-accelerated-2d-canvas'] });
  let res;
  try {
    res = await layoutPictures({ browser, kinds: args.kinds.split(',').map((k) => k.trim()).filter(Boolean), out, views, size, only,
      facing: typeof args.facing === 'string' ? +args.facing & 3 : null, marks: args.marks !== 'off', walls: args.walls !== 'off', blocks: args.blocks === 'drawn', empty: !!args.empty,
      st: typeof args.st === 'string' ? JSON.parse(args.st) : null, pw: typeof args.pw === 'string' ? +args.pw : null, place: typeof args.place === 'string' ? +args.place : null, say: (l) => console.log(l) });
  } finally { await browser.close().catch(() => null); }
  for (const f of res.files) console.log('sheet: ' + path.join(out, f));
  for (const e of [...new Set(res.errors)].slice(0, 12)) console.log('FAIL browser: ' + e.split('\n').slice(0, 3).join(' / '));
  for (const e of [...new Set(res.shaderErrors)].slice(0, 4)) console.log('FAIL shader: ' + e.slice(0, 500));
  process.exit(res.shaderErrors.length ? 2 : res.errors.length || !res.rows.length || res.rows.some((r) => /^its code fails/.test(r.said)) ? 1 : 0);
}
if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) main().catch((e) => { console.error(e && e.stack || e); process.exit(1); });

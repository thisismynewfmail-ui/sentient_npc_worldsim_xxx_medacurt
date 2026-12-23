// The game's own client parts (World, Environment, Glow, Hollow, people) in Node over Mesa, no browser: art explorer A.
//   const C = await openClient({ web, place, data, w, h, settings }); C.shot({ pos, yaw, pitch, hour, ... }, file)
// place: a .bin of SWC1 payloads (dump_hive.py, capture.py); data: {registry, plan, levels, hives, states}
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { makeCanvas } from './gl/webgl2.mjs';
import { writePng } from './gl/png.mjs';

// ---- a very small DOM: canvases that paint nothing (labels stay blank) and inert elements
// (a canvas that really keeps pixels for what the game paints people and tiles with: putImageData, getImageData, fillRect, clearRect,
// drawImage by nearest pixel, all under an integer translate / scale; text, paths and gradients draw nothing)
class ImageDataN { constructor(a, b, c) { if (typeof a === 'number') { this.width = a; this.height = b; this.data = new Uint8ClampedArray(a * b * 4); } else { this.data = a; this.width = b; this.height = c || a.length / 4 / b; } } }
const NAMED = { black: '#000', white: '#fff', red: '#f00', transparent: 'rgba(0,0,0,0)' };
function css(s) {
  s = String(s || '').trim().toLowerCase(); s = NAMED[s] || s; let m;
  if (s[0] === '#') { let h = s.slice(1); if (h.length < 6) h = [...h].map((c) => c + c).join(''); const v = parseInt(h.slice(0, 6), 16); return [v >> 16 & 255, v >> 8 & 255, v & 255, h.length > 6 ? parseInt(h.slice(6, 8), 16) : 255]; }
  if ((m = /^rgba?\(([^)]+)\)/.exec(s))) { const q = m[1].split(/[,\/ ]+/).filter(Boolean).map(parseFloat); return [q[0], q[1], q[2], q[3] === undefined ? 255 : q[3] * 255]; }
  return [0, 0, 0, 255];
}
class Ctx2D {
  constructor(c) { this.canvas = c; this.font = ''; this.fillStyle = '#000'; this.globalAlpha = 1; this._t = [1, 0, 0, 1, 0, 0]; this._st = []; return new Proxy(this, { get: (t, k) => (k in t ? t[k] : /^create.*Gradient$/.test(String(k)) ? () => ({ addColorStop() {} }) : () => {}), set: (t, k, v) => { t[k] = v; return true; } }); }
  measureText(s) { return { width: String(s).length * 7 }; }
  save() { this._st.push([this._t.slice(), this.fillStyle, this.globalAlpha]); } restore() { const q = this._st.pop(); if (q) { this._t = q[0]; this.fillStyle = q[1]; this.globalAlpha = q[2]; } }
  translate(x, y) { const t = this._t; t[4] += t[0] * x; t[5] += t[3] * y; } scale(x, y) { this._t[0] *= x; this._t[3] *= y; } setTransform(a, b, c, d, e, f) { this._t = typeof a === 'number' ? [a, b, c, d, e, f] : [1, 0, 0, 1, 0, 0]; } resetTransform() { this._t = [1, 0, 0, 1, 0, 0]; }
  _box(x, y, w, h) { const t = this._t; let a = t[0] * x + t[4], b = t[3] * y + t[5], c = t[0] * (x + w) + t[4], d = t[3] * (y + h) + t[5]; if (c < a) [a, c] = [c, a]; if (d < b) [b, d] = [d, b]; return [Math.round(a), Math.round(b), Math.round(c), Math.round(d)]; }
  _fill(x, y, w, h, col) { const [a, b, c, d] = this._box(x, y, w, h), P = this.canvas._buf(), W = this.canvas.width, H = this.canvas.height, k = col ? (col[3] / 255) * this.globalAlpha : 0; for (let j = Math.max(0, b); j < Math.min(H, d); j++) for (let i = Math.max(0, a); i < Math.min(W, c); i++) { const o = (j * W + i) * 4; if (!col) { P[o] = P[o + 1] = P[o + 2] = P[o + 3] = 0; continue; } const ia = 1 - k, A = k + (P[o + 3] / 255) * ia; if (A <= 0) continue; for (let q = 0; q < 3; q++) P[o + q] = (col[q] * k + P[o + q] * (P[o + 3] / 255) * ia) / A; P[o + 3] = A * 255; } }
  fillRect(x, y, w, h) { if (typeof this.fillStyle === 'string') this._fill(x, y, w, h, css(this.fillStyle)); }
  clearRect(x, y, w, h) { this._fill(x, y, w, h, null); }
  createImageData(w, h) { return typeof w === 'object' ? new ImageDataN(w.width, w.height) : new ImageDataN(w, h); }
  getImageData(x, y, w, h) { const out = new ImageDataN(w, h), P = this.canvas._buf(), W = this.canvas.width, H = this.canvas.height; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = x + i, b = y + j; if (a < 0 || b < 0 || a >= W || b >= H) continue; for (let q = 0; q < 4; q++) out.data[(j * w + i) * 4 + q] = P[(b * W + a) * 4 + q]; } return out; }
  putImageData(im, x, y) { const P = this.canvas._buf(), W = this.canvas.width, H = this.canvas.height; for (let j = 0; j < im.height; j++) for (let i = 0; i < im.width; i++) { const a = x + i, b = y + j; if (a < 0 || b < 0 || a >= W || b >= H) continue; for (let q = 0; q < 4; q++) P[(b * W + a) * 4 + q] = im.data[(j * im.width + i) * 4 + q]; } }
  drawImage(src, ...r) { if (!src || !src._buf) return; const S = src._buf(), [sx, sy, sw, sh, dx, dy, dw, dh] = r.length >= 8 ? r : r.length >= 4 ? [0, 0, src.width, src.height, ...r] : [0, 0, src.width, src.height, r[0], r[1], src.width, src.height], [a, b, c, d] = this._box(dx, dy, dw, dh), P = this.canvas._buf(), W = this.canvas.width, H = this.canvas.height, fx = this._t[0] < 0, fy = this._t[3] < 0;
    for (let j = Math.max(0, b); j < Math.min(H, d); j++) for (let i = Math.max(0, a); i < Math.min(W, c); i++) { let u = (i + 0.5 - a) / (c - a), v = (j + 0.5 - b) / (d - b); if (fx) u = 1 - u; if (fy) v = 1 - v; const X = Math.floor(sx + u * sw), Y = Math.floor(sy + v * sh); if (X < 0 || Y < 0 || X >= src.width || Y >= src.height) continue; const o = (j * W + i) * 4, q = (Y * src.width + X) * 4, k = (S[q + 3] / 255) * this.globalAlpha, A = k + (P[o + 3] / 255) * (1 - k); if (k <= 0) continue; for (let e = 0; e < 3; e++) P[o + e] = (S[q + e] * k + P[o + e] * (P[o + 3] / 255) * (1 - k)) / A; P[o + 3] = A * 255; } }
}
class El {
  constructor(tag) { this.tagName = tag; this.style = {}; this.children = []; this.classList = { add() {}, remove() {}, toggle() {}, contains: () => false }; this.dataset = {}; if (tag === 'canvas') { this._w = 300; this._h = 150; } }
  get width() { return this._w || 0; } set width(v) { this._w = Math.floor(v); this._px = null; } get height() { return this._h || 0; } set height(v) { this._h = Math.floor(v); this._px = null; }
  _buf() { return this._px || (this._px = new Uint8ClampedArray(this.width * this.height * 4)); }
  getContext(k) { return k === '2d' ? (this._c || (this._c = new Ctx2D(this))) : null; }
  _pixels() { const b = this._buf(); return new Uint8Array(b.buffer, b.byteOffset, b.length); }
  appendChild(c) { this.children.push(c); return c; } append() {} remove() {} addEventListener() {} removeEventListener() {} setAttribute() {} getAttribute() { return null; } querySelector() { return null; } querySelectorAll() { return []; } replaceChildren() { this.children = []; } insertBefore(c) { this.children.push(c); return c; } get offsetWidth() { return 60; } get offsetHeight() { return 16; } get firstChild() { return this.children[0] || null; }
  getBoundingClientRect() { return { left: 0, top: 0, width: 0, height: 0 }; }
}
export function polyfill(w, h) {
  const doc = { createElement: (t) => new El(t), createElementNS: (n, t) => new El(t), getElementById: () => new El('div'), body: new El('body'), head: new El('head'), documentElement: new El('html'), addEventListener() {}, removeEventListener() {}, querySelector: () => null, querySelectorAll: () => [], fonts: { ready: Promise.resolve(), load: async () => [] } };
  const store = new Map();
  Object.assign(globalThis, { document: doc, window: globalThis, innerWidth: w, innerHeight: h, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {},
    localStorage: { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)), removeItem: (k) => store.delete(k) },
    location: { href: 'http://local/', search: '', host: 'local', protocol: 'http:' }, requestAnimationFrame: () => 0, cancelAnimationFrame() {}, HTMLElement: El, HTMLCanvasElement: El, ImageData: ImageDataN, Image: class { }, matchMedia: () => ({ matches: false, addEventListener() {} }) });
}
export function readPlace(file) {
  const b = fs.readFileSync(file), out = new Map();
  for (let o = 0; o < b.length;) { const n = b.readUInt32LE(o); o += 4; const p = b.subarray(o, o + n); o += n; out.set(p.readInt32LE(4) + ',' + p.readInt32LE(8), p); }
  return out;
}
export async function openClient({ web, place, data, w = 1280, h = 720, settings = {}, samples = 0, hollow = true, people = null, log = () => {} }) {
  polyfill(w, h);
  let seed = 1; const reseed = (n) => { seed = n >>> 0 || 1; }; reseed(12345);
  Math.random = () => { seed = (Math.imul(seed ^ (seed >>> 15), 0x2c1b3c6d) + 0x9e3779b9) >>> 0; let t = seed ^ (seed >>> 13); t = Math.imul(t, 0x297a2d39); return ((t ^ (t >>> 16)) >>> 0) / 4294967296; };   // (the same picture every run)
  const mod = (p) => import(pathToFileURL(path.join(web, 'js', p)).href);
  const THREE = await import('three');
  const t0 = Date.now(), T = () => ((Date.now() - t0) / 1000).toFixed(1) + 's';
  const chunks = typeof place === 'string' ? readPlace(place) : place;
  // the mesher: the worker module itself, in this thread (its onmessage called at once)
  const posted = []; let cur = null;
  globalThis.self = { postMessage: (m) => { if (cur && cur.onmessage) cur.onmessage({ data: m }); else posted.push(m); } };
  await mod('mesher_worker.js');
  const onmsg = globalThis.self.onmessage;
  let initDone = false;
  globalThis.Worker = class { constructor() { this.idle = true; } postMessage(m) { if (m.type === 'init') { if (initDone) { queueMicrotask(() => this.onmessage && this.onmessage({ data: { type: 'ready' } })); return; } initDone = true; } const was = cur; cur = this; try { onmsg({ data: m }); } finally { cur = was; } } terminate() {} };
  const { canvas, gl } = await makeCanvas(w, h, { samples });
  const renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setClearColor(0x05080a, 1); renderer.setSize(w, h, false);
  const errs = [];
  const warn = console.warn, error = console.error;
  console.warn = (...a) => { errs.push(a.map((x) => (x && x.stack) || String(x)).join(' ')); if (errs.length < 12) warn(...a); };
  console.error = (...a) => { errs.push(a.map((x) => (x && x.stack) || String(x)).join(' ')); if (errs.length < 12) error(...a); };
  const { buildBlockTextures } = await mod('textures.js');
  const { World } = await mod('world.js');
  const { Environment } = await mod('env.js');
  const { Emitter } = await mod('util.js');
  const reg = data.registry;
  const tex = buildBlockTextures(reg.blocks, reg.stations || []);
  log('atlas', tex.count, T());
  const game = new Emitter();
  const off = game.on.bind(game); game.on = (k, f) => { off(k, f); return () => {}; };
  Object.assign(game, { reg, tex, renderer, canvas, running: true, underwater: false, hives: data.hives || [], tags: {}, inv: { slots: [] }, link: { send() {}, on() {} }, state: {},
    settings: { controls: { fov: 90 }, graphics: Object.assign({ view_distance: 7, clouds: true, shadows: true, ambient_occlusion: true, weather_particles: true, npc_detail: 'high', max_fps: 0, pixel_ratio: 1, fog: true, cloud_shadows: true, ambient_particles: true, glow: true, biome_colors: true, ground_fx: true, sun_shadows: false }, settings.graphics || {}), gameplay: Object.assign({ bright_night: false, gore: true, show_names: false }, settings.gameplay || {}), audio: { master: 0 } } });
  game.ui = { find: () => null, notify() {}, visible: true }; game.admin = { camOn: false, active: false };
  game.player = { pos: [0, 0, 0], yaw: 0, pitch: 0, vel: [0, 0, 0] };
  const scene = game.scene = new THREE.Scene();
  const cam = game.camera = new THREE.PerspectiveCamera(90, w / h, 0.05, 1200); cam.rotation.order = 'YXZ';
  const world = game.world = new World(game);
  world.viewDist = 7; world.init(reg, tex, scene);
  // people: null (none drawn) or { clothes, items } - then the game's own Entities draws whoever C.people() sends
  if (people) {
    const { setReg } = await mod('reg.js'); setReg({ clothes: people.clothes || {}, items: people.items || {}, blocks: reg.blocks });
    const { Entities } = await mod('entities.js'); game.entities = new Entities(game); game.entities.init(scene); globalThis.Node = globalThis.Node || class {};
  } else game.entities = { map: new Map(), kick: () => false, update() {}, byId: () => null };
  const env = game.env = new Environment(game); env.init(scene, cam);
  const { Hollow } = hollow ? await mod('hollow/index.js') : {};
  if (Hollow) game.hollow = new Hollow(game);
  const meshed = new Set();
  // load every chunk of the place within r of a point and mesh those within m
  function load(x, z, r = 7, m = 6) {
    const cx = Math.floor(x) >> 4, cz = Math.floor(z) >> 4, near = [];
    for (const [k, p] of chunks) { const [a, b] = k.split(',').map(Number), d2 = (a - cx) ** 2 + (b - cz) ** 2; if (d2 > (r + 0.5) ** 2) continue; if (!world.chunks.has(k)) world._ingest(a, b, p.buffer.slice(p.byteOffset, p.byteOffset + p.length)); if (d2 <= (m + 0.5) ** 2) near.push([d2, k]); }
    near.sort((a, b) => a[0] - b[0]);
    let n = 0;
    for (const [, k] of near) { const c = world.chunks.get(k); if (!c || meshed.has(k) || !world._neighboursReady(c)) continue; meshed.add(k); c.dirty = true; world._dispatch(world.workers[0], c); n++; }
    return n;
  }
  world._schedule = () => {};          // (load() meshes; nothing is queued behind our back)
  if (game.hollow) {
    if (data.hives) game.hollow.onMsg({ t: 'hollow', kind: 'hives', list: data.hives });
    if (data.plan) game.hollow.onMsg(data.plan);
    if (data.levels) game.hollow.onMsg(data.levels);
  }
  let now = 1000;
  globalThis.performance.now = () => now;
  const clock = (hour) => { env.setClock({ tod: hour / 24, scale: 0, paused: true, season: 'summer', season_p: 0.4, bright_night: !!game.settings.gameplay.bright_night }); };
  env.setWeather(data.weather || { kind: 'none', cloud: 0.15, speed: 2, wind: [1, 0], temp: 18, snow: 0, wet: 0 });
  let stated = false;
  const C = { THREE, game, world, env, renderer, scene, cam, gl, errs, load, tex, reg, now: () => now };
  C.frame = (dt = 0.05) => {
    now += dt * 1000; world.setCenter(cam.position.x, cam.position.z);
    env.update(dt, cam.position); if (C._snap) { C._tick += dt / 0.05; game.entities.onSnapshot({ tick: Math.round(C._tick), list: C._snap }); } game.entities.update(dt, cam); if (C.onFrame) C.onFrame(dt); if (game.hollow) game.hollow.update(dt, cam);
  };
  C.view = (s) => {
    cam.position.set(s.pos[0], s.pos[1], s.pos[2]); cam.rotation.set(s.pitch || 0, s.yaw || 0, 0); if (s.fov) { cam.fov = s.fov; cam.updateProjectionMatrix(); }
    cam.updateMatrixWorld(true); game.player.pos = [s.pos[0], s.pos[1] - 1.62, s.pos[2]]; game.player.yaw = s.yaw || 0;
    load(s.pos[0], s.pos[2], s.load || 7, s.mesh || 5);
    if (!stated && game.hollow) { stated = true; for (const m of data.states || []) game.hollow.onDeviceState(m); }
  };
  // settle: frames of simulated time before the picture (devices build a few a frame, moods ease in)
  C.shot = (s, file, frames = 60, dt = 0.05) => {
    const a = Date.now(); reseed(777);
    clock(s.hour === undefined ? 13 : s.hour); env.settle(); C.view(s);
    for (let i = 0; i < (s.frames || frames); i++) C.frame(dt);
    const b = Date.now();
    renderer.info.reset && renderer.info.reset(); gl._stats.draws = 0; gl._stats.tris = 0;
    renderer.render(scene, cam);
    const px = gl.grab(), st = stats(px, w, h);
    if (file) { fs.mkdirSync(path.dirname(file), { recursive: true }); writePng(file, w, h, px); }
    return Object.assign(st, { draws: gl._stats.draws, tris: Math.round(gl._stats.tris), programs: renderer.info.programs.length, ms: [b - a, Date.now() - b], err: gl.getError(), px });
  };
  // who stands in the world: list of entity states as the server's snapshots give them ({id, type: 'npc', p, yaw, hold...}), apps {id: appearance}
  C._tick = 0; C._snap = null;
  C.people = (list, apps) => { C._snap = list; C._tick += 1; game.entities.onSnapshot({ tick: Math.round(C._tick), list }); game.entities.onApps(apps); };
  C.set = (name, v) => { const u = world.materials.shared[name]; if (u) u.value = v; };
  return C;
}
export function stats(px, w, h) {
  const n = w * h, hist = new Uint32Array(256); let sum = 0, sat = 0;
  for (let i = 0; i < n; i++) { const r = px[i * 4], g = px[i * 4 + 1], b = px[i * 4 + 2]; const L = 0.2126 * r + 0.7152 * g + 0.0722 * b; sum += L; hist[Math.min(255, L | 0)]++; const mx = Math.max(r, g, b), mn = Math.min(r, g, b); sat += mx ? (mx - mn) / mx : 0; }
  const pc = (p) => { let c = 0; for (let i = 0; i < 256; i++) { c += hist[i]; if (c >= n * p) return i / 255; } return 1; };
  return { mean: +(sum / n / 255).toFixed(3), p5: +pc(0.05).toFixed(3), p50: +pc(0.5).toFixed(3), p95: +pc(0.95).toFixed(3), sat: +(sat / n).toFixed(3) };
}
// the tour's own camera for a hall: inside its edge nearest the column, at eye height, toward its centre
export const EYE = 1.62;
export const aim = (c, t) => ({ pos: c, yaw: Math.atan2(c[0] - t[0], c[2] - t[2]), pitch: Math.atan2(t[1] - c[1], Math.hypot(t[0] - c[0], t[2] - c[2]) || 1e-6), look: t });
export function hallCams(plan) {
  const out = {}, col = plan.wells.find((w) => w.id === 'column'), axis = [(col.box[0] + col.box[3] + 1) / 2, (col.box[2] + col.box[5] + 1) / 2];
  for (const h of plan.halls) {
    const D = plan.decks.find((d) => d.id === h.deck), feet = D ? D.y0 : h.box[1], b = h.box, c = [(b[0] + b[3] + 1) / 2, (b[2] + b[5] + 1) / 2];
    const sx = b[3] + 1 - b[0], sz = b[5] + 1 - b[2], inset = Math.max(0.8, Math.min(1.6, Math.min(sx, sz) / 4)), dx = axis[0] - c[0], dz = axis[1] - c[1];
    let cam;
    if (/throat/.test(h.kind)) { cam = [b[0] + 1, c[1]]; }
    else if (Math.abs(dx) / sx > Math.abs(dz) / sz) cam = [dx > 0 ? b[3] + 1 - inset : b[0] + inset, c[1]];
    else cam = [c[0], dz > 0 ? b[5] + 1 - inset : b[2] + inset];
    const y = Math.max(b[1], feet) + EYE;
    out[h.id] = Object.assign(aim([cam[0], y, cam[1]], [c[0], y - 0.4, c[1]]), { hall: h });
  }
  return out;
}

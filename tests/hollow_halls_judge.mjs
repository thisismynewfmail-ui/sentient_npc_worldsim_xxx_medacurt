// The judge of the halls' architecture (WP-33): any web/js/hollow/halls.js is built over real plans in Node - the real hub, its deck
// culling and its messages, on the real voxels - and everything it makes is held against the places nothing may stand in, the budgets
// and the rules of a frame. tests/test_hollow_halls.py makes the plans' data and reads the verdict; an author runs it by hand:
//
//   python3 -B tests/test_hollow_halls.py --data <folder outside the repository> [--size medium --doctrine harvest --seed 1234 --rot 0]
//   node tests/hollow_halls_judge.mjs --data <that folder> --web web --report [--halls sanguine,coil_hall] [--do keep,budget] [--samples 6]
//
// The part is whatever the hub hooks as hub.halls, else the class Halls of web/js/hollow/halls.js: constructor(game, hub, opts), group,
// update(dt, camera), buildNow() (everything in reach of game.camera at once), dispose(). A mesh of see-through air (a shaft of light,
// mist, dust) says so with userData.air = true, or in its name (haze, corona, mist, dust, beam, glowSoft): it may cross what
// is only kept free for walking and reaching (head, reach, door) and drift round a pipe, never stand in a thing.
//
// Why a point is refused (world metres; the shell's own solid cells never refuse, nothing shows in there):
//   part    a cell of a device's own blocks             body    the kind's drawn body (devices.js kindMeta: its pick boxes)
//   device  the floor plan a device's placement books   reach   the lines from a console's stand, eye and hand, to the console
//   door    a door's opening and 0.35 m before it       run     the capsules' ways: the trachea with the car and its swell
//   tank    a tank and its feed                         bud     a growth bud grown to its full size
//   plaque  a doorway's name plate                      head    3 m over the floor of a walked cell - but for the 0.3 m along a solid
//                                                               wall, where no body and no eye can be
//   sight   (a face) before a doorway's plate, seen from 1.5, 3, 5 and 8 m down the passage it names the room to
//   bay     (told, never a fault) the place of a planned device whose kind this build does not stamp yet
//   pipe    (told, never a fault) inside another run as conduits.js draws it: a rib may hold a pipe, a sheet through one looks wrong
import fs from 'node:fs';
import inspector from 'node:inspector';
import os from 'node:os';
import path from 'node:path';
import v8 from 'node:v8';
import vm from 'node:vm';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const flag = (k) => process.argv.includes('--' + k);
const H = 128, VOL = 16 * 16 * H;
const SKIN = 0.3, HEAD = 3, LIFT = 0.03;             // (a thing under LIFT lies on the floor: a seam, a drain's rim)
const EYE = 1.62;
const WHY = ['', 'part', 'body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque', 'head', 'bay', 'sight', 'pipe'];
const W = Object.fromEntries(WHY.map((k, i) => [k, i])), TOLD = (w) => w === W.bay || w === W.pipe;
// two devices hang in the column's well and book all of it, the rails' own cells too: they are held to a round body (client_arch
// 6.12: a cage 4.8 m wide, hoses from its foot to six thrones; 6.20: 6 m wide), so that a dress may frame them
const ROUND = { lung: 3.4, inmost: 3.4 };
const AIRY = /(^|[:_ -])(haze|corona|mist|dust|beam|air|glowSoft)([:_ -]|$)/;
const fin = Number.isFinite;
// (the collector on call, and no code made ready on other threads: what a frame leaves on the heap can be told)
v8.setFlagsFromString('--expose_gc'); v8.setFlagsFromString('--no-concurrent-recompilation');
const gc = vm.runInNewContext('gc');
// milliseconds this process has really worked (a loaded machine stretches the clock's)
// who makes what on the heap while f runs: ['function file:line bytes', ...], the most first (n rounds of it: bytes a round)
function makers(f, n) {
  const I = new inspector.Session(); let out = [];
  I.connect();
  I.post('HeapProfiler.startSampling', { samplingInterval: 64, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true });
  for (let i = 0; i < n; i++) f();
  I.post('HeapProfiler.stopSampling', (e, r) => {
    if (e || !r) return;
    const by = new Map(), walk = (q) => { const c = q.callFrame, k = `${c.functionName || '(top)'} ${c.url.split('/').pop()}:${c.lineNumber + 1}`; if (q.selfSize && c.url.startsWith('file:')) by.set(k, (by.get(k) || 0) + q.selfSize); q.children.forEach(walk); };
    walk(r.profile.head); out = [...by].sort((a, b) => b[1] - a[1]).slice(0, 6).map(([k, v]) => `${k} ${Math.round(v / n)}`).filter((t) => !/ 0$/.test(t));
  });
  I.disconnect();
  return out;
}
const worked = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };

// ------------------------------------------------------------------------------------------------- the browser's code, in Node
// the page's modules copied beside a plain three.js (their one bare import named outright), as the other suites do
export function stage(web) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'halls-judge-'));
  const three = pathToFileURL(path.join(web, 'lib', 'three.module.min.js')).href, target = pathToFileURL(path.join(tmp, 'three_plain.mjs')).href;
  for (const sub of ['', 'hollow']) {
    const src = path.join(web, 'js', sub), out = path.join(tmp, 'js', sub);
    fs.mkdirSync(out, { recursive: true });
    for (const f of fs.readdirSync(src)) if (f.endsWith('.js')) fs.writeFileSync(path.join(out, f), fs.readFileSync(path.join(src, f), 'utf8').replaceAll("from 'three'", `from '${target}'`));
  }
  fs.writeFileSync(path.join(tmp, 'three_plain.mjs'), `export * from '${three}';\n`);
  fs.writeFileSync(path.join(tmp, 'package.json'), '{"type":"module"}');
  return { tmp, url: pathToFileURL(tmp).href, done: () => fs.rmSync(tmp, { recursive: true, force: true }) };
}
async function modules(S) {
  globalThis.window = globalThis.window || { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.world = await at('world.js'); M.hub = await at('hollow/index.js'); M.decks = await at('hollow/decks.js');
  M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js'); M.bmat = await at('hollow/bmat.js');
  M.halls = fs.existsSync(path.join(S.tmp, 'js', 'hollow', 'halls.js')) ? await at('hollow/halls.js') : null;
  return M;
}

// ------------------------------------------------------------------------------------------------- one plan's data
export function load(dir) {
  const json = (f) => JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  const D = { dir, meta: json('meta.json'), reg: json('registry.json'), keep: json('keep.json'), chunks: new Map() };
  const buf = fs.readFileSync(path.join(dir, 'chunks.bin'));
  for (const [cx, cz, off] of D.meta.chunks) {
    const a = new Uint8Array(buf.buffer, buf.byteOffset + off, 20 + VOL * 3), dv = new DataView(a.buffer, a.byteOffset, a.byteLength), tl = dv.getUint32(16, true);
    const c = { cx, cz, version: 1, ids: new Uint16Array(a.slice(20, 20 + VOL * 2).buffer), meta: a.slice(20 + VOL * 2, 20 + VOL * 3), tiles: {}, light: new Uint8Array(VOL).fill(0x0c) };
    if (tl) c.tiles = JSON.parse(buf.toString('utf8', off + 20 + VOL * 3, off + 20 + VOL * 3 + tl));
    D.chunks.set(cx + ',' + cz, c);
  }
  return D;
}

// a game round the hub: the plan's chunks as a world, everything else a stand-in that does nothing
export function makeGame(M, D, chunks = D.chunks) {
  const { THREE } = M;
  M.shapes.setup(D.reg.blocks);                                            // (main.js does it: what is solid, opaque, how bright)
  const names = new Map(); let n = 0;
  for (const b of D.reg.blocks) for (const k of ['all', 'top', 'side', 'bottom']) { const t = b.tex && typeof b.tex === 'object' ? b.tex[k] : b.tex; if (typeof t === 'string' && !names.has(t)) names.set(t, n++); }
  for (const b of D.reg.blocks) if (!names.has(b.name)) names.set(b.name, n++);
  const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(D.meta.settings.controls.fov || 75, 16 / 9, 0.05, 600), world: null, reg: D.reg, tex: { index: names },
    env: { clock: { t: 13 * 3600, scale: 1, paused: false }, clockAt: performance.now() }, settings: JSON.parse(JSON.stringify(D.meta.settings)),
    entities: { map: new Map(), kick() { return true; } }, admin: { camOn: false, camera: null, cutAt() { return Infinity; } }, ui: { find: () => null, notify() {} },
    player: { pos: [0, 0, 0], dead: false, yaw: 0 }, link: { send() {} }, audio: null, hives: [], on() { return () => {}; } };
  const world = game.world = new M.world.World(game);                      // (the game's own look-ups; no worker, nothing meshed)
  world.chunks = chunks; world.reg = D.reg; world.materials = M.world.makeChunkMaterials(null);
  return game;
}
// the hub and the halls' part on it: the hub's own when it hooks one, else halls.js's class
export function makePart(M, game, opts = {}) {
  const hub = new M.hub.Hollow(game); game.hollow = hub;
  if (hub.halls) return { hub, part: hub.halls, hooked: true };
  const C = opts.cls || (M.halls && (M.halls.Halls || M.halls.default));
  if (!C) return { hub, part: null };
  const part = new C(game, hub, { tool: true });
  hub.halls = part;
  return { hub, part, hooked: false };
}

// ------------------------------------------------------------------------------------------------- the places nothing may stand in
export class Keep {
  constructor(M, D) {
    const P = M.decks.cleanPlan(D.meta.plan), e = P.ext, K = D.keep;
    this.M = M; this.D = D; this.P = P;
    this.x0 = e[0] - 12; this.z0 = e[1] - 12; this.y0 = 0; this.nx = e[2] - e[0] + 25; this.nz = e[3] - e[1] + 25; this.ny = H;
    const N = this.nx * this.ny * this.nz;
    this.F = new Uint8Array(N); this.lo = new Float32Array(N); this.hi = new Float32Array(N); this.owner = new Map(); this.S = new Map(); this.names = []; this.count = {};
    // the shell: every full cube a body cannot enter (and the pipes set in it)
    const solid = new Uint8Array(65536);
    for (const b of D.reg.blocks) if (b.solid && (b.shape === 'cube' || b.shape === 'pipe') && !b.name.startsWith('hdev_')) solid[b.id] = 1;
    for (let x = 0; x < this.nx; x++) for (let z = 0; z < this.nz; z++) {
      const X = x + this.x0, Z = z + this.z0, c = D.chunks.get((X >> 4) + ',' + (Z >> 4)), base = (x * this.nz + z) * H, src = (((X & 15) << 4) | (Z & 15)) * H;
      for (let y = 0; y < H; y++) if (!c ? y <= P.surf : solid[c.ids[src + y]]) this.F[base + y] = 1;
    }
    // the walked cells: [x, y, z, the surface's height] four by four
    for (let i = 0; i < K.walk.length; i += 4) {
      const x = K.walk[i], y = K.walk[i + 1], z = K.walk[i + 2], s = K.walk[i + 3];
      for (let j = Math.floor(s); j < s + HEAD - 1e-6; j++) {
        const n = this.idx(x, j, z); if (n < 0) continue;
        if (!(this.F[n] & 4)) { this.F[n] |= 4; this.lo[n] = s; this.hi[n] = s + HEAD; } else { this.lo[n] = Math.min(this.lo[n], s); this.hi[n] = Math.max(this.hi[n], s + HEAD); }
      }
      if (y < 0) throw new Error('a walked cell under the world');
    }
    this.count.head = K.walk.length / 4;
    // the devices: their blocks, the floor plan each books, their drawn bodies
    for (const d of K.devices) {
      const n = this.name(d.id);
      if (d.live) for (const c of d.cells) { const i = this.idx(c[0], c[1], c[2]); if (i >= 0) { this.F[i] |= 2; this.owner.set(i, n); } }
      if (d.live) this.count.part = (this.count.part || 0) + d.cells.length;
      const b = d.fp;
      if (b && ROUND[d.kind]) {
        const x = (b[0] + b[3] + 1) / 2, z = (b[2] + b[5] + 1) / 2, w = d.live ? W.device : W.bay, r = ROUND[d.kind];
        this.shape([x - r, b[1], z - r], [x + r, b[4] + 1, z + r], { w, n, c: [x, z], r2: r * r, y0: b[1], y1: b[4] + 1 });
        if (d.kind === 'lung') for (const c of d.cells) this.rod(w, n, [x, b[1] + 0.2, z], [c[0] + 0.5, c[1] + 1.5, c[2] + 0.5], 0.35);
      } else if (b) this.box(d.live ? W.device : W.bay, n, [b[0] + 0.02, b[1] + LIFT, b[2] + 0.02, b[3] + 0.98, b[4] + 0.98, b[5] + 0.98]);
      else if (!d.live) for (const c of d.cells) this.box(W.bay, n, [c[0] + 0.02, c[1] + LIFT, c[2] + 0.02, c[0] + 0.98, c[1] + 0.98, c[2] + 0.98]);
    }
    for (const d of D.meta.devices) {
      const m = M.devices.kindMeta(d.kind); if (!m || !m.pick) continue;
      const a = -(d.f & 3) * Math.PI / 2, c = Math.round(Math.cos(a)), s = Math.round(Math.sin(a)), n = this.name(d.id.replace(/^[^:]*:/, ''));
      for (const b of m.pick) {
        const xs = [b[0] * c + b[2] * s, b[3] * c + b[5] * s], zs = [-b[0] * s + b[2] * c, -b[3] * s + b[5] * c], X = d.a[0] + 0.5, Y = d.a[1], Z = d.a[2] + 0.5;
        this.box(W.body, n, [X + Math.min(...xs), Y + b[1] + (b[1] >= 0 ? LIFT : 0), Z + Math.min(...zs), X + Math.max(...xs), Y + b[4], Z + Math.max(...zs)]);
      }
    }
    // a console from its stand: from the eye to its top, from the hand to its front
    for (const q of K.consoles) {
      const a = q.stand, b = q.cell, d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (d < 0.5 || d > 3.2) continue;
      const n = this.name(q.dev + ' console'), t = Math.max(0, 1 - 0.5 / d);
      const to = (y) => [a[0] + 0.5 + (b[0] - a[0]) * t, b[1] + y, a[2] + 0.5 + (b[2] - a[2]) * t];
      this.rod(W.reach, n, [a[0] + 0.5, a[1] + EYE, a[2] + 0.5], to(1.0), 0.2); this.rod(W.reach, n, [a[0] + 0.5, a[1] + 1.15, a[2] + 0.5], to(0.7), 0.2);
    }
    for (const q of K.doors) for (const c of q.cells) {
      const z = (q.f & 1) === 0, o = 0.35;             // (a door facing north or south is gone through along z)
      this.box(W.door, this.name(q.id + ' door'), z ? [c[0], c[1] + LIFT, c[2] - o, c[0] + 1, c[1] + 2, c[2] + 1 + o] : [c[0] - o, c[1] + LIFT, c[2], c[0] + 1 + o, c[1] + 2, c[2] + 1]);
    }
    // the runs as conduits.js draws them: the smooth way through their points, a trachea's own room round each stretch, a car passing
    const C = M.conduits;
    for (const r of P.runs) {
      const Q = C.densePath(r.pts); if (!Q) continue;
      const n = this.name('run ' + r.id), pt = (i) => [Q.pts[i * 3], Q.pts[i * 3 + 1], Q.pts[i * 3 + 2]], tr = r.type === 'trachea';
      if (!tr) { for (let i = 1; i < Q.n; i++) this.rod(W.pipe, n, pt(i - 1), pt(i), Math.max(0.04, Math.min(1.2, r.r)) * 0.95); continue; }
      for (const pc of C.deckPieces(P, Q)) for (const s of C.subPieces(pc, 6)) {
        const R = Math.max(C.trachR(P, s.pts) * 1.1, 0.98) * 1.02;
        for (let i = 1; i < s.pts.length; i++) this.rod(W.run, n, s.pts[i - 1], s.pts[i], R);
      }
    }
    for (const t of P.tanks) {
      const b = t.box, n = this.name(t.id), x = (b[0] + b[3] + 1) / 2, z = (b[2] + b[5] + 1) / 2;
      this.box(W.tank, n, [b[0] + 0.05, b[1] + LIFT, b[2] + 0.05, b[3] + 0.95, b[4] + 1, b[5] + 0.95]); this.rod(W.tank, n, [x, b[4] + 1, z], [x, b[4] + 1.6, z], 0.2);
    }
    for (const q of P.buds) this.box(W.bud, this.name(q.id), [q.a[0], q.a[1] + LIFT, q.a[2], q.a[0] + 1, q.a[1] + 0.55, q.a[2] + 1]);
    for (const j of M.decks.junctions(P)) {
      const [x, y, z] = j.at, u = j.dir[0] ? [0.09, 0.76] : [0.76, 0.09];                            // (the plate, its hangers and its line)
      this.box(W.plaque, this.name('plaque ' + j.key + ' by ' + j.by), [x - u[0], y - 0.24, z - u[1], x + u[0], y + 0.24, z + u[1]]);
    }
    // the looks at the plates: from an eye on the passage's floor, where the voxels leave the way free
    this.L = new Map(); this.looks = [];
    const over = new Map(); for (let i = 0; i < K.walk.length; i += 4) { const k = K.walk[i] + ',' + K.walk[i + 2], q = over.get(k); if (q) q.push(K.walk[i + 3]); else over.set(k, [K.walk[i + 3]]); }
    for (const j of M.decks.junctions(P)) for (const d of [1.5, 3, 5, 8]) {
      const [x, y, z] = j.at, h = P.halls.find((q) => q.id === j.by), X = x + j.dir[0] * d, Z = z + j.dir[1] * d;
      const f = (over.get(Math.floor(X) + ',' + Math.floor(Z)) || []).filter((v) => h && Math.abs(v - h.box[1]) <= 4 && v < y - 1).sort((a, b) => Math.abs(a - h.box[1]) - Math.abs(b - h.box[1]))[0];
      if (f === undefined) continue;
      const a = [x + j.dir[0] * 0.12, y, z + j.dir[1] * 0.12], b = [X, f + EYE, Z], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / 0.05), cells = new Set(); let clear = true;
      for (let i = 0; i <= n && clear; i++) { const c = a.map((v, q) => Math.floor(v + (b[q] - v) * i / n)); if (this.solid(...c)) clear = false; cells.add(this.idx(...c)); }
      if (!clear) continue;
      const L = { a, d: [b[0] - a[0], b[1] - a[1], b[2] - a[2]], n: this.name(`the look at plaque ${j.key} by ${j.by} from ${d} m`) }; this.looks.push(L);
      for (const c of cells) if (c >= 0) { this.F[c] |= 16; const q = this.L.get(c); if (q) q.push(L); else this.L.set(c, [L]); }
    }
    this.count.sight = this.looks.length;
  }
  // the look a triangle (nine numbers) stands in, or null
  crossed(A, a, b, c) {
    const lo = [0, 1, 2].map((i) => Math.floor(Math.min(A[a + i], A[b + i], A[c + i]))), hi = [0, 1, 2].map((i) => Math.floor(Math.max(A[a + i], A[b + i], A[c + i])));
    if ((hi[0] - lo[0] + 1) * (hi[1] - lo[1] + 1) * (hi[2] - lo[2] + 1) > 4000) return null;                 // (no such face stands in a room)
    let did = null;
    for (let x = lo[0]; x <= hi[0]; x++) for (let z = lo[2]; z <= hi[2]; z++) for (let y = lo[1]; y <= hi[1]; y++) {
      const i = this.idx(x, y, z); if (i < 0 || !(this.F[i] & 16)) continue;
      for (const L of this.L.get(i)) { if (did && did.has(L)) continue; (did = did || new Set()).add(L); if (meets(L, A, a, b, c)) return L; }
    }
    return null;
  }
  name(s) { let i = this.names.indexOf(s); if (i < 0) { i = this.names.length; this.names.push(s); } return i; }
  idx(x, y, z) { const i = x - this.x0, k = z - this.z0; return i >= 0 && k >= 0 && y >= 0 && i < this.nx && k < this.nz && y < H ? (i * this.nz + k) * H + y : -1; }
  solid(x, y, z) { const i = this.idx(x, y, z); return i >= 0 && (this.F[i] & 1) === 1; }
  shape(lo, hi, s) {
    this.count[WHY[s.w]] = (this.count[WHY[s.w]] || 0) + 1;
    for (let x = Math.floor(lo[0]); x <= Math.floor(hi[0]); x++) for (let y = Math.floor(lo[1]); y <= Math.floor(hi[1]); y++) for (let z = Math.floor(lo[2]); z <= Math.floor(hi[2]); z++) {
      const i = this.idx(x, y, z); if (i < 0) continue;
      this.F[i] |= 8; const L = this.S.get(i); if (L) L.push(s); else this.S.set(i, [s]);
    }
  }
  box(w, n, b) { if (b.every(fin)) this.shape([b[0], b[1], b[2]], [b[3], b[4], b[5]], { w, n, b }); }
  rod(w, n, a, b, r) { this.shape(a.map((v, i) => Math.min(v, b[i]) - r), a.map((v, i) => Math.max(v, b[i]) + r), { w, n, a, d: [b[0] - a[0], b[1] - a[1], b[2] - a[2]], r2: r * r }); }
  // why a point may hold nothing: 0 it may; the reason's number (this.at then names whose place it is)
  why(x, y, z, airy = false) {
    const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), i = this.idx(X, Y, Z);
    if (i < 0) return 0;
    const f = this.F[i]; if (f === 0) return 0;
    if (f & 2) { this.at = this.owner.get(i); return W.part; }
    if (f & 1) return 0;
    let told = 0, whose = -1;
    if (f & 8) for (const s of this.S.get(i)) {
      if (s.c) { if (y <= s.y0 || y >= s.y1 || (x - s.c[0]) ** 2 + (z - s.c[1]) ** 2 >= s.r2) continue; }
      else if (s.b) { const b = s.b; if (!(x > b[0] && x < b[3] && y > b[1] && y < b[4] && z > b[2] && z < b[5])) continue; }
      else {
        const px = x - s.a[0], py = y - s.a[1], pz = z - s.a[2], d = s.d, t = Math.max(0, Math.min(1, (px * d[0] + py * d[1] + pz * d[2]) / (d[0] * d[0] + d[1] * d[1] + d[2] * d[2] || 1e-9)));
        if ((px - d[0] * t) ** 2 + (py - d[1] * t) ** 2 + (pz - d[2] * t) ** 2 >= s.r2) continue;
      }
      if (TOLD(s.w)) { if (!told || s.w === W.bay) { told = s.w; whose = s.n; } continue; }
      if (airy && (s.w === W.reach || s.w === W.door || s.w === W.run)) continue;
      this.at = s.n; return s.w;
    }
    if (!airy && (f & 4) && y > this.lo[i] + LIFT && y < this.hi[i] - 0.005) {
      const u = x - X, v = z - Z, k = SKIN + 0.002;
      if (!((u <= k && this.solid(X - 1, Y, Z)) || (u >= 1 - k && this.solid(X + 1, Y, Z)) || (v <= k && this.solid(X, Y, Z - 1)) || (v >= 1 - k && this.solid(X, Y, Z + 1)))) { this.at = -1; return W.head; }
    }
    if (told) this.at = whose;
    return told;
  }
  // a world point in the plan's own coordinates (docs/factory-design/design/layout.md)
  local(p) {
    const F = this.D.keep.frame, dx = p[0] - F.o[0] - (F.ex[0] + F.ez[0] < 0 ? 1 : 0), dz = p[2] - F.o[2] - (F.ex[2] + F.ez[2] < 0 ? 1 : 0);
    return [F.ex[0] * dx + F.ex[2] * dz, p[1] - F.o[1], F.ez[0] * dx + F.ez[2] * dz];
  }
}

// a segment (from a, along d) through a triangle, from either side
function meets(L, A, a, b, c) {
  const e1 = [A[b] - A[a], A[b + 1] - A[a + 1], A[b + 2] - A[a + 2]], e2 = [A[c] - A[a], A[c + 1] - A[a + 1], A[c + 2] - A[a + 2]], d = L.d;
  const p = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]], det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2];
  if (Math.abs(det) < 1e-12) return false;
  const t = [L.a[0] - A[a], L.a[1] - A[a + 1], L.a[2] - A[a + 2]], u = (t[0] * p[0] + t[1] * p[1] + t[2] * p[2]) / det; if (u < 0 || u > 1) return false;
  const q = [t[1] * e1[2] - t[2] * e1[1], t[2] * e1[0] - t[0] * e1[2], t[0] * e1[1] - t[1] * e1[0]], v = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / det; if (v < 0 || u + v > 1) return false;
  const k = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) / det; return k > 0 && k < 1;
}

// ------------------------------------------------------------------------------------------------- what is drawn, against it
const parentsOf = (o) => { const L = []; for (let q = o; q; q = q.parent) L.push(q); return L; };
export function meshesOf(group) { const L = []; group.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine) && o.geometry) L.push(o); }); return L; }
function hallOf(K, mesh, p) {
  for (const o of parentsOf(mesh)) { const m = /^hall:(.+)$/.exec(o.name || ''); if (m) return m[1]; }
  const m = /^([a-z][a-z0-9_]*):/.exec(mesh.name || ''); if (m && K.P.halls.some((h) => h.id === m[1])) return m[1];
  let best = '?', bv = Infinity;
  for (const h of K.P.halls) { const b = h.box; if (p[0] < b[0] - 1 || p[0] > b[3] + 2 || p[1] < b[1] - 1 || p[1] > b[4] + 2 || p[2] < b[2] - 1 || p[2] > b[5] + 2) continue;
    const v = (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1); if (v < bv) { bv = v; best = h.id; } }
  return best;
}
// every vertex of every mesh, every copy of every kit, and points of every face larger than STEP: {verts, faces, hits: {hall: {reason: n}}, samples}
export function intrusions(K, meshes, o = {}) {
  const STEP = 0.3, R = { meshes: meshes.length, verts: 0, faces: 0, hits: {}, told: {}, total: 0, junk: 0, samples: [], by: {} }, seen = new Map(), max = o.samples || 3;
  for (const mesh of meshes) {
    for (const q of parentsOf(mesh).reverse()) if (q.matrixAutoUpdate) q.updateMatrix();
    mesh.updateWorldMatrix(true, false);
    const g = mesh.geometry, A = g.attributes.position; if (!A) continue;
    const pos = A.array, st = A.isInterleavedBufferAttribute ? A.data.stride : A.itemSize, off = A.isInterleavedBufferAttribute ? A.offset : 0;
    const index = g.index ? g.index.array : null, dr = g.drawRange, ni = index ? index.length : A.count, i0 = Math.max(0, dr.start || 0), i1 = Math.min(ni, i0 + (fin(dr.count) ? dr.count : ni));
    const airy = !!(mesh.userData && mesh.userData.air) || AIRY.test(mesh.name || ''), copies = mesh.isInstancedMesh ? mesh.count : 1, E = new Float64Array(16), wv = new Float64Array(A.count * 3), bad = new Uint8Array(A.count);
    const m4 = new K.M.THREE.Matrix4(), hallName = o.hall ? null : undefined;
    const tell = (w, x, y, z, how) => {
      const hall = hallName === undefined ? (mesh.isInstancedMesh ? hallOf(K, mesh, [x, y, z]) : (mesh.userData._judged = mesh.userData._judged || hallOf(K, mesh, [x, y, z]))) : o.hall;
      const T = TOLD(w) ? R.told : R.hits, h = (T[hall] = T[hall] || {}); h[WHY[w]] = (h[WHY[w]] || 0) + 1;
      if (TOLD(w)) return;
      R.total++;
      // (whose places, by which meshes; of each mesh the first few points, told in the plan's own coordinates)
      const of = K.at >= 0 ? K.names[K.at] : null, by = mesh.name || mesh.type, G = ((R.by[hall] = R.by[hall] || {})[WHY[w]] = R.by[hall][WHY[w]] || { of: {}, mesh: {} });
      if (of) G.of[of] = (G.of[of] || 0) + 1; G.mesh[by] = (G.mesh[by] || 0) + 1;
      const k = hall + '|' + WHY[w] + '|' + by, c = seen.get(k) || 0; seen.set(k, c + 1);
      if (c < max) R.samples.push({ hall, why: WHY[w], of, mesh: by, how, at: K.local([x, y, z]).map((v) => +v.toFixed(2)) });
    };
    for (let k = 0; k < copies; k++) {
      m4.copy(mesh.matrixWorld);
      if (mesh.isInstancedMesh) { const q = new K.M.THREE.Matrix4(); mesh.getMatrixAt(k, q); m4.multiply(q); }
      E.set(m4.elements);
      for (let i = 0; i < A.count; i++) {
        const x = pos[i * st + off], y = pos[i * st + off + 1], z = pos[i * st + off + 2];
        const X = E[0] * x + E[4] * y + E[8] * z + E[12], Y = E[1] * x + E[5] * y + E[9] * z + E[13], Z = E[2] * x + E[6] * y + E[10] * z + E[14];
        wv[i * 3] = X; wv[i * 3 + 1] = Y; wv[i * 3 + 2] = Z; bad[i] = 0;
        if (!(fin(X) && fin(Y) && fin(Z))) { R.junk++; continue; }
        const w = K.why(X, Y, Z, airy); R.verts++;
        if (w) { bad[i] = TOLD(w) ? 0 : w; tell(w, X, Y, Z, 'vertex'); }
      }
      if (!mesh.isMesh) continue;
      for (let i = i0; i + 2 < i1; i += 3) {
        const a = (index ? index[i] : i) * 3, b = (index ? index[i + 1] : i + 1) * 3, c = (index ? index[i + 2] : i + 2) * 3;
        R.faces++;
        if (!airy) { const L = K.crossed(wv, a, b, c); if (L) { K.at = L.n; tell(W.sight, (wv[a] + wv[b] + wv[c]) / 3, (wv[a + 1] + wv[b + 1] + wv[c + 1]) / 3, (wv[a + 2] + wv[b + 2] + wv[c + 2]) / 3, 'face'); continue; } }
        if (bad[a / 3] || bad[b / 3] || bad[c / 3]) continue;
        const l = Math.sqrt(Math.max((wv[a] - wv[b]) ** 2 + (wv[a + 1] - wv[b + 1]) ** 2 + (wv[a + 2] - wv[b + 2]) ** 2, (wv[c] - wv[b]) ** 2 + (wv[c + 1] - wv[b + 1]) ** 2 + (wv[c + 2] - wv[b + 2]) ** 2,
          (wv[a] - wv[c]) ** 2 + (wv[a + 1] - wv[c + 1]) ** 2 + (wv[a + 2] - wv[c + 2]) ** 2));
        if (!(l > STEP) || l > 1e4) continue;
        const n = Math.ceil(l / STEP);
        out: for (let p = 0; p <= n; p++) for (let q = 0; q <= n - p; q++) {
          if (p + q === 0 || p === n || q === n) continue;
          const u = p / n, v = q / n, t = 1 - u - v, X = wv[a] * t + wv[b] * u + wv[c] * v, Y = wv[a + 1] * t + wv[b + 1] * u + wv[c + 1] * v, Z = wv[a + 2] * t + wv[b + 2] * u + wv[c + 2] * v, w = K.why(X, Y, Z, airy);
          if (w && !TOLD(w)) { tell(w, X, Y, Z, 'face'); break out; }
        }
      }
    }
  }
  return R;
}

// ------------------------------------------------------------------------------------------------- the frame round it
// where the eye stands to see a hall whole: each corner of the room and the middle of each side, at eye height, looking at the far middle
export function camerasOf(P) {
  const L = [];
  for (const h of P.halls) {
    if (!['hall', 'landing', 'quarters', 'mezzanine', 'throat', 'shaft', 'yard', 'stair'].includes(h.kind)) continue;
    const b = h.box, f = b[1] + EYE, cx = (b[0] + b[3] + 1) / 2, cz = (b[2] + b[5] + 1) / 2, inx = Math.min(1.4, (b[3] - b[0] + 1) / 3), inz = Math.min(1.4, (b[5] - b[2] + 1) / 3);
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1], [-1, 0], [1, 0], [0, -1], [0, 1]]) {
      const x = sx < 0 ? b[0] + inx : sx > 0 ? b[3] + 1 - inx : cx, z = sz < 0 ? b[2] + inz : sz > 0 ? b[5] + 1 - inz : cz;
      L.push({ hall: h.id, deck: h.deck, pos: [x, f, z], look: [cx + (cx - x) * 0.8 + (sx === 0 && sz === 0 ? 1 : 0), f + 0.4, cz + (cz - z) * 0.8] });
    }
  }
  return L;
}
const aim = (cam, c) => { cam.position.set(...c.pos); cam.lookAt(...c.look); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); };
// one frame of the part alone (the deck culling before it, as the device manager does)
const step = (S, dt) => { S.hub.decks.update(S.game.camera); S.part.update(dt, S.game.camera); };
function inView(M, group, cam) {
  const { THREE } = M, fr = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)), o = { draws: 0, tris: 0, verts: 0 };
  group.traverseVisible((m) => {
    if (!m.isMesh && !m.isPoints && !m.isLine) return;
    const g = m.geometry, n = m.isInstancedMesh ? m.count : 1; if (!g || !n || (m.material && m.material.visible === false)) return;
    if (m.frustumCulled && !fr.intersectsObject(m)) return;
    const c = g.index ? g.index.count : g.attributes.position.count, k = Math.min(c, fin(g.drawRange.count) ? g.drawRange.count : c);
    o.draws++; if (m.isMesh) o.tris += k / 3 * n; o.verts += g.attributes.position.count;
  });
  for (const k in o) o[k] = Math.round(o[k]);
  return o;
}
// the program forms (what makes three compile one): the devices' own (bmat.js warms them all) and those of these meshes no device has
function programs(M, S, meshes) {
  const src = new Map(), id = (t) => { if (!src.has(t)) src.set(t, src.size); return src.get(t); }, mat = S.hub.devices && S.hub.devices.S && S.hub.devices.S.m; if (!mat || !M.bmat.warmScene) return null;
  const key = (x, m) => [id(m.vertexShader), id(m.fragmentShader), JSON.stringify(m.defines || {}), !!x.isInstancedMesh, !!(x.isInstancedMesh && x.instanceColor), !!m.vertexColors, !!(m.vertexColors && x.geometry.attributes.color && x.geometry.attributes.color.itemSize === 4),
    m.side, m.transparent === false && m.blending === M.THREE.NormalBlending, !!m.premultipliedAlpha, !!x.isPoints, String(m.customProgramCacheKey ? m.customProgramCacheKey() : '')].join('|');
  const own = new Set(), fresh = new Map(); M.bmat.warmScene(mat).scene.traverse((x) => { if (x.material) own.add(key(x, x.material)); });
  for (const x of meshes) for (const m of Array.isArray(x.material) ? x.material : [x.material]) { if (!m) continue; const k = key(x, m); if (!own.has(k) && !fresh.has(k)) fresh.set(k, `${x.name || x.type}${x.isInstancedMesh ? (x.instanceColor ? ' (instanced, a colour each)' : ' (instanced)') : ''}`); }
  return { devices: own.size, fresh: [...fresh.values()], all: own.size + fresh.size, limit: 32 };
}
// a frame of one part of the hub, standing still and walking up and down: what it makes on the heap (nothing), what it costs. The
// walk is measured without the part too (the camera's and the deck culling's own share)
function frameOf(M, S, part, c) {
  const cam = S.game.camera, build = () => { if (typeof part.buildNow === 'function') part.buildNow(); }, young = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
  const cost = (round) => {
    const t = performance.now(); let n = 0, best = Infinity, ms = Infinity; while (n < 4000 && performance.now() - t < 3000) { round(); n++; }
    for (let tries = 0; tries < 12; tries++) { gc(); const a = young(), q = performance.now(); for (let i = 0; i < 500; i++) round(); const e = performance.now(), b = young(); if (b >= a) best = Math.min(best, (b - a) / 500); ms = Math.min(ms, (e - q) / 500); }
    return { bytes: best, ms };
  };
  aim(cam, c); S.hub.decks.update(cam); build();
  for (let i = 0; i < 3000 && part._gen; i++) part.update(1 / 60, cam);      // (what is still being laid out, first)
  const stand = () => part.update(1 / 60, cam), still = cost(stand), dx = (c.look[0] - c.pos[0]) / 200, dz = (c.look[2] - c.pos[2]) / 200; let i = 0, d = 1;
  for (const k of [0.25, 0.5, 0.75, 1]) { aim(cam, { pos: [c.pos[0] + dx * 60 * k, c.pos[1], c.pos[2] + dz * 60 * k], look: c.look }); S.hub.decks.update(cam); build(); }
  aim(cam, c);
  const walk = () => { if (++i > 60) { i = 1; d = -d; } cam.position.x += dx * d; cam.position.z += dz * d; cam.updateMatrixWorld(); S.hub.decks.update(cam); };
  const who = still.bytes > 16 ? makers(stand, 4000) : [], bare = cost(walk), with1 = cost(() => { walk(); part.update(1 / 60, cam); }), n1 = (v) => (fin(v) ? +Math.max(0, v).toFixed(1) : null);
  return { bytes: n1(still.bytes), ms: +still.ms.toFixed(4), ...(who.length ? { who } : {}), walking: { bytes: n1(with1.bytes - bare.bytes), ms: +Math.max(0, with1.ms - bare.ms).toFixed(4), culling: n1(bare.bytes) } };
}
const deckOfHall = (P, id) => { const h = P.halls.find((q) => q.id === id); return h ? h.deck : -1; };

async function judge(M, D, o) {
  const out = { plan: `${D.meta.size} ${D.meta.doctrine} ${D.meta.seed} rot ${D.meta.hive.rot}`, warns: [] };
  const warn = console.warn, error = console.error;
  console.warn = console.error = (...a) => { if (out.warns.length < 12) out.warns.push(a.map((q) => (q && q.stack ? String(q.stack).slice(0, 700) : String(q))).join(' ').slice(0, 900)); };
  try {
    const t0 = performance.now(), K = new Keep(M, D); out.keep = { ...K.count, ms: Math.round(performance.now() - t0) };
    if (!o.cls && !M.halls) { const g = makeGame(M, D); const T = { game: g }; Object.assign(T, makePart(M, g)); if (!T.part) {
      out.none = true;
      if (o.do.has('frame') && T.hub.mood && typeof T.hub.mood.update === 'function') { T.hub.onMsg(D.meta.plan); const h = K.P.halls.find((q) => q.id === 'landing_d2') || K.P.halls[0], p = [(h.box[0] + h.box[3] + 1) / 2, h.box[1] + EYE, (h.box[2] + h.box[5] + 1) / 2], v = { pos: p, look: [p[0] + 12, p[1], p[2] + 1] };
        aim(g.camera, v); for (let i = 0; i < 1500 && !(i > 60 && T.hub.mood.on >= 1); i++) T.hub.update(1 / 60, g.camera); out.mood = frameOf(M, T, T.hub.mood, v); }
      return out; } }
    const S = { game: makeGame(M, D) }; Object.assign(S, makePart(M, S.game, o)); out.hooked = S.hooked;
    S.hub.onMsg(D.meta.plan);
    const P = S.hub.decks.list[0], cams = camerasOf(P).filter((c) => !o.halls || o.halls.has(c.hall)), born = new Set(), gone = new Set();
    if (o.halls && S.part.only !== undefined) S.part.only = o.halls;
    // (halls_great.js and the like come by an import of their own: a few frames and turns of the loop let them in)
    aim(S.game.camera, cams[0]);
    for (let i = 0; i < 8; i++) { step(S, 1 / 60); await new Promise((r) => setTimeout(r, 15)); }
    // ---- built as the game builds it: a slice a frame, from the first camera
    if (o.do.has('slices')) {
      // (the first building of a run is timed apart: the code is cold then)
      const slices = (S) => { const ms = []; for (let i = 0; i < 6000; i++) { const a = performance.now(), b = worked(); step(S, 1 / 60); ms.push(Math.min(performance.now() - a, worked() - b)); if (!S.part.job && i > 240) break; }
        while (ms.length > 1 && ms[ms.length - 1] < 0.5) ms.pop();         // (the frames after the last piece)
        const s = ms.slice().sort((a, b) => a - b), at = (f) => +s[Math.min(s.length - 1, Math.floor(s.length * f))].toFixed(2); return { frames: ms.length, p50: at(0.5), p90: at(0.9), p99: at(0.99), most: at(1) }; };
      if (!M.warm) { const T = { game: makeGame(M, D) }; Object.assign(T, makePart(M, T.game, o)); T.hub.onMsg(D.meta.plan); if (o.halls && T.part.only !== undefined) T.part.only = o.halls; aim(T.game.camera, cams[0]); for (let i = 0; i < 8; i++) { step(T, 1 / 60); await new Promise((r) => setTimeout(r, 15)); }
        out.cold = slices(T); T.part.dispose(); M.warm = true; }
      out.slices = slices(S);
    }
    // ---- everything, from every camera: the busiest frame, then every vertex against the kept places
    const t1 = performance.now(), views = [], seenAt = new Map(), limit = o.low ? 1 / 3 : 1;
    if (o.low) S.game.settings.graphics.npc_detail = 'low';
    for (const c of cams) {
      aim(S.game.camera, c); S.hub.decks.update(S.game.camera); S.part.buildNow(); step(S, 1 / 60);
      const v = inView(M, S.part.group, S.game.camera); views.push({ hall: c.hall, ...v }); seenAt.set(c.hall, Math.max(seenAt.get(c.hall) || 0, v.draws));
    }
    const meshes = meshesOf(S.part.group); for (const m of meshes) born.add(m.geometry);
    for (const g of born) g.addEventListener('dispose', () => gone.add(g));
    const perDeck = [0, 0, 0, 0], halls = {};
    { const did = new Set(); for (const m of meshes) { const n = m.geometry.attributes.position ? m.geometry.attributes.position.count : 0, h = hallOf(K, m, [0, 0, 0]), d = deckOfHall(P, h), H1 = (halls[h] = halls[h] || { draws: 0, verts: 0, tris: 0 });
      const c = m.geometry.index ? m.geometry.index.count : n; H1.draws++; H1.tris += Math.round(c / 3 * (m.isInstancedMesh ? m.count : 1)); if (did.has(m.geometry)) continue; did.add(m.geometry); H1.verts += n; if (d >= 0) perDeck[d] += n; } }
    views.sort((a, b) => b.draws - a.draws); const byTris = views.slice().sort((a, b) => b.tris - a.tris);
    out.build = { ms: Math.round(performance.now() - t1), meshes: meshes.length, halls, perDeck }; out.busiest = { draws: views[0] || null, tris: byTris[0] || null, limit: { draws: Math.round(40 * limit), tris: Math.round(2e5 * limit), verts: 120000 } };
    out.programs = programs(M, S, meshes);
    if (o.do.has('keep')) { const t2 = performance.now(); out.intrusions = intrusions(K, meshes, o); out.intrusions.ms = Math.round(performance.now() - t2); }
    if (o.do.has('frame') && cams.length) {
      out.frame = frameOf(M, S, S.part, cams[Math.floor(cams.length / 3)]);
      if (S.hub.mood && typeof S.hub.mood.update === 'function') out.mood = frameOf(M, S, S.hub.mood, cams[Math.floor(cams.length / 3)]);
    }
    // ---- the hive left far behind: nothing kept; the part gone: nothing left of it anywhere
    if (o.do.has('free')) {
      const lis = S.game.world.listeners.length, far = { pos: [P.ext[0] - 3000, P.surf + 2, P.ext[1] - 3000], look: [0, P.surf, 0] };
      aim(S.game.camera, far); for (let i = 0; i < 1800; i++) step(S, 1 / 20);
      const kept = meshesOf(S.part.group).filter((m) => born.has(m.geometry)).length, un = [...born].filter((g) => !gone.has(g)).length;
      aim(S.game.camera, cams[0]); S.part.buildNow(); step(S, 1 / 60);
      const again = meshesOf(S.part.group), G2 = new Set(again.map((m) => m.geometry)), gone2 = new Set(); for (const g of G2) g.addEventListener('dispose', () => gone2.add(g));
      const grp = S.part.group; S.part.dispose();
      out.free = { made: born.size, kept, undisposed: un, again: again.length, afterDispose: [...G2].filter((g) => !gone2.has(g)).length, inScene: !!grp.parent, listeners: [lis, S.game.world.listeners.length] };
    }
    out.errors = Array.isArray(S.part.errors) ? S.part.errors.slice(0, 8) : [];
  } finally { console.warn = warn; console.error = error; }
  return out;
}

// ------------------------------------------------------------------------------------------------- junk plans
// plans broken every way a message can be, and a hive none of whose chunks is there: nothing thrown, nothing drawn that is not a number
function junkPlans(p) {
  const c = () => JSON.parse(JSON.stringify(p)), L = {}, mk = (k, f) => { const q = c(); const r = f(q); L[k] = r === undefined ? q : r; };
  mk('null', () => null); mk('a string', () => 'plan'); mk('no halls', (q) => { delete q.halls; }); mk('no wells', (q) => { delete q.wells; }); mk('no column', (q) => { q.wells = q.wells.filter((w) => w.id !== 'column'); });
  mk('halls of junk', (q) => { q.halls = [null, 5, 'x', {}, { id: 'sanguine' }, { id: 'sanguine', box: [1, 2] }, { id: 'sanguine', box: [NaN, 1, 2, 3, 4, 5], deck: 2, kind: 'hall' }, { id: {}, box: [0, 0, 0, 1, 1, 1] }]; });
  mk('boxes turned round', (q) => { for (const h of q.halls) h.box = [h.box[3], h.box[4], h.box[5], h.box[0], h.box[1], h.box[2]]; });
  mk('boxes past every size', (q) => { for (const h of q.halls) h.box = [-1e9, -1e9, -1e9, 1e9, 1e9, 1e9]; });
  mk('one cell halls', (q) => { for (const h of q.halls) h.box = [h.box[0], h.box[1], h.box[2], h.box[0], h.box[1], h.box[2]]; });
  mk('halls moved into the rock', (q) => { for (const h of q.halls) h.box = h.box.map((v, i) => (i % 3 === 1 ? v - 9 : v)); });
  mk('decks as words', (q) => { for (const h of q.halls) h.deck = 'two'; q.decks = 'three'; });
  mk('runs of junk', (q) => { q.runs = [null, { id: 'r', type: 'trachea', pts: [[NaN, 1, 2], [1, 2, 3]] }, { id: 's', type: 'trachea', pts: 7 }, { id: 't', type: 'x', r: Infinity, pts: [[1, 2, 3], [1, 2, 3]] }]; q.tanks = [null, { id: 'k', box: [1] }]; q.buds = [null, { a: ['x'] }]; });
  mk('a column a mile off', (q) => { const w = q.wells.find((v) => v.id === 'column'); w.box = w.box.map((v) => v + 1600); });
  mk('a surface that is no number', (q) => { q.surf = 'high'; }); mk('rot of junk', (q) => { q.rot = 'left'; }); mk('five hundred halls of one name', (q) => { q.halls = Array.from({ length: 500 }, () => q.halls[0]); });
  return L;
}
function junk(M, D, o) {
  const out = {}, warn = console.warn, error = console.error;
  const run = (name, msg, chunks) => {
    const r = { threw: null, warns: [], meshes: 0, nan: 0, far: 0 }; out[name] = r;
    console.warn = console.error = (...a) => { r.warns.push(a.map((q) => (q && q.message) || String(q)).join(' ').slice(0, 300)); };
    try {
      const S = { game: makeGame(M, D, chunks) }; Object.assign(S, makePart(M, S.game, o)); S.hub.onMsg(msg);
      const e = D.meta.plan.ext; for (const c of [[(e[0] + e[2]) / 2, D.meta.plan.surf - 23, (e[1] + e[3]) / 2], [e[0] + 9, D.meta.plan.surf + 2, e[1] + 9]]) { aim(S.game.camera, { pos: c, look: [c[0] + 1, c[1], c[2] + 1] }); for (let i = 0; i < 20; i++) step(S, 1 / 30); S.part.buildNow(); }
      const L = meshesOf(S.part.group); r.meshes = L.length;
      for (const m of L) { m.updateWorldMatrix(true, false); const a = m.geometry.attributes.position.array; for (let i = 0; i < a.length; i++) if (!fin(a[i])) { r.nan++; break; } }
      S.part.dispose();
    } catch (err) { r.threw = String(err.stack || err).slice(0, 900); } finally { console.warn = warn; console.error = error; }
  };
  for (const [k, m] of Object.entries(junkPlans(D.meta.plan))) run(k, m, D.chunks);
  run('no chunk there', D.meta.plan, new Map());
  const half = new Map([...D.chunks].filter(([k], i) => i % 2 === 0)); run('every other chunk there', D.meta.plan, half);
  const bare = new Map([...D.chunks].map(([k, c]) => [k, { ...c, ids: new Uint16Array(VOL), meta: new Uint8Array(VOL), tiles: {} }])); run('every block dug out', D.meta.plan, bare);
  return out;
}

// ------------------------------------------------------------------------------------------------- the light rule
// every number the hall's look shares (the chunk materials' and the devices' uniforms), watched while a walker goes on foot from hall
// to hall at 60 frames a second, the hive's power failing, gone and back on the way: the largest step of one frame and the quickest
// back and forth of any three seconds. Clocks, places and ways (by name, or past 8) are no light.
const NO_LIGHT = /time|phase|eye|cam|pos|box|cell|org|origin|centre|center|map|tex|size|res$|seed|dir|floor|front|clock|^uT$|wind|atlas/i;
function lightRule(M, D, o) {
  const S = { game: makeGame(M, D) }; Object.assign(S, makePart(M, S.game, o)); S.hub.onMsg(D.meta.plan);
  const P = S.hub.decks.list[0], bags = { world: S.game.world.materials.shared || {}, hub: (S.hub.devices && S.hub.devices.U) || {} }, W1 = [], had = new Set();
  const flat = (v) => (typeof v === 'number' ? [v] : !v ? [] : v.isTexture ? [] : typeof v.toArray === 'function' ? v.toArray() : ArrayBuffer.isView(v) ? Array.from(v) : Array.isArray(v) ? v.flatMap(flat) : []);
  const add = (id, u) => { if (!u || typeof u !== 'object' || !('value' in u) || had.has(u)) return; had.add(u); if (!NO_LIGHT.test(id.slice(id.lastIndexOf('.') + 1)) && flat(u.value).length) W1.push({ id, u, last: null, most: 0, dir: null, turns: null, ext: null, lo: null, hi: null }); };
  for (const [b, U] of Object.entries(bags)) for (const k in U) add(b + '.' + k, U[k]);
  const halls = ['landing_d1', 'landing_d2', 'sanguine', 'recovery', 'landing_d3', 'coil_hall', 'night_ward'].map((k) => P.halls.find((h) => h.id === k)).filter(Boolean), way = onFoot(D, halls);
  // the part's own: its materials' uniforms, and the values a mesh sets for itself before it is drawn (userData.dv: bmat.js APPLY)
  const own = () => { for (const m of meshesOf(S.part.group)) { for (const q of Array.isArray(m.material) ? m.material : [m.material]) if (q && q.uniforms) for (const k in q.uniforms) add('halls.' + k, q.uniforms[k]);
    const v = m.userData && m.userData.dv; if (v && !had.has(v)) { had.add(v); for (const k in v) if (typeof v[k] === 'number') add((m.name || 'a mesh') + '.' + k, { get value() { return v[k]; } }); } } };
  for (const p of halls.map((h) => [(h.box[0] + h.box[3] + 1) / 2, h.box[1] + EYE, (h.box[2] + h.box[5] + 1) / 2])) { aim(S.game.camera, { pos: p, look: [p[0] + 1, p[1], p[2] + 0.3] }); for (let i = 0; i < 3; i++) S.hub.update(1 / 60, S.game.camera); if (!S.hooked) S.part.update(1 / 60, S.game.camera); S.part.buildNow(); }
  own();
  // four seconds standing (whatever is laid out and faded in at the start), then the walk; a break in the way is a cut, no frame of it
  const dt = 1 / 60, PACE = 5, STAND = 240, steps = Math.floor(way.length / (PACE * dt)), power = { 8: 0.1, 16: 0, 24: 1 }; let t = 0, from = way[0];
  for (let i = -STAND; i < steps; i++) {
    const pw = i >= 0 && i % 60 === 0 ? power[i / 60] : undefined, f = Math.max(0, i) * PACE * dt, a = Math.min(way.length - 1, Math.floor(f)), b = Math.min(way.length - 1, a + 1), u = way[b].cut ? 0 : f - a, p = way[a].map((v, j) => v + (way[b][j] - v) * u);
    if (pw !== undefined) S.hub.onMsg({ t: 'hollow', kind: 'levels', hive: P.id, pw: [pw, pw, pw], band: ['full', 'full', 'full'], tq: pw, sap: pw * 0.8, water: pw * 0.8, pneuma: pw * 0.8, haem: 0.6, gel: 0.6, serum: 0.6, resin: 0.6, belt: pw });
    aim(S.game.camera, { pos: p, look: [p[0] + 1, p[1], p[2] + 0.3] }); S.game.env.clock.t += dt; S.game.env.clockAt = performance.now(); S.hub.update(dt, S.game.camera); if (!S.hooked) S.part.update(dt, S.game.camera);
    const cut = Math.hypot(p[0] - from[0], p[2] - from[2]) > 1 || i <= 0; from = p; t += dt;
    for (const w of W1) {
      const v = flat(w.u.value);
      if (!w.last || cut) { w.last = v; w.dir = v.map(() => 0); w.turns = v.map(() => []); w.ext = v.slice(); w.lo = w.lo || v.slice(); w.hi = w.hi || v.slice(); w.hz = w.hz || 0; continue; }
      for (let j = 0; j < v.length; j++) {
        const d = Math.abs(v[j] - w.last[j]); w.lo[j] = Math.min(w.lo[j], v[j]); w.hi[j] = Math.max(w.hi[j], v[j]);
        if (Math.abs(v[j]) <= 8 && d > w.most) { w.most = d; w.when = i * dt; w.part = j; }
        // (a turn counts once the value has come back by 0.02 from its last extreme)
        let turn = false;
        if (w.dir[j] >= 0) { if (v[j] > w.ext[j]) w.ext[j] = v[j]; else if (w.ext[j] - v[j] > 0.02) { turn = w.dir[j] > 0; w.dir[j] = -1; w.ext[j] = v[j]; } } else if (v[j] < w.ext[j]) w.ext[j] = v[j]; else if (v[j] - w.ext[j] > 0.02) { turn = true; w.dir[j] = 1; w.ext[j] = v[j]; }
        if (turn && Math.abs(v[j]) <= 8) { const q = w.turns[j]; q.push(t); while (q[0] < t - 3) q.shift(); w.hz = Math.max(w.hz, q.length / 2 / 3); }
        w.last[j] = v[j];
      }
    }
  }
  return { metres: way.length, seconds: +(steps * dt).toFixed(1), halls: halls.length, watched: W1.filter((w) => w.last).map((w) => ({ id: w.id, most: +w.most.toFixed(4), ...(w.most > 0.02 ? { at: +w.when.toFixed(2), part: w.part } : {}), hz: +w.hz.toFixed(2), range: [+Math.min(...w.lo).toFixed(3), +Math.max(...w.hi).toFixed(3)] })) };
}
// the way on foot from hall to hall over the walked cells, a point a metre at an eye's height; a point with .cut has no way from the last
function onFoot(D, halls) {
  const w = D.keep.walk, n = w.length / 4, at = new Map(), out = [];
  for (let i = 0; i < n; i++) { const k = w[i * 4] + ',' + w[i * 4 + 2], q = at.get(k); if (q) q.push(i); else at.set(k, [i]); }
  const near = (h) => { let best = 0, bd = Infinity; const c = [(h.box[0] + h.box[3]) / 2, h.box[1], (h.box[2] + h.box[5]) / 2]; for (let i = 0; i < n; i++) { const d = Math.hypot(w[i * 4] - c[0], (w[i * 4 + 1] - c[1]) * 8, w[i * 4 + 2] - c[2]); if (d < bd) { bd = d; best = i; } } return best; };
  const flood = (a, b) => {                                                 // (from b back to a: a's way is then read off forwards)
    const next = new Int32Array(n).fill(-1), Q = [b]; next[b] = b;
    for (let h = 0; h < Q.length && next[a] < 0; h++) { const i = Q[h]; for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (const j of at.get((w[i * 4] + dx) + ',' + (w[i * 4 + 2] + dz)) || []) if (next[j] < 0 && Math.abs(w[j * 4 + 3] - w[i * 4 + 3]) <= 1.05) { next[j] = i; Q.push(j); } }
    if (next[a] < 0) return null; const L = [a]; for (let i = a; i !== b; i = next[i]) L.push(next[i]); return L;
  };
  let a = near(halls[0]); const put = (i, cut) => { const p = [w[i * 4] + 0.5, w[i * 4 + 3] + EYE, w[i * 4 + 2] + 0.5]; if (cut) p.cut = true; out.push(p); };
  put(a); for (const h of halls.slice(1)) { const b = near(h), L = flood(a, b); if (L) for (const i of L.slice(1)) put(i); else put(b, true); a = b; }
  return out;
}

// ------------------------------------------------------------------------------------------------- the judge judged
// a small thing planted in every kind of kept place is seen for what it is, wherever its mesh carries its place (its vertices, its own
// matrix, a turned group, one copy of a kit, the middle of one large face); things where they may stand are let be
function selfTest(M, D) {
  const { THREE } = M, K = new Keep(M, D), P = K.P, out = {};
  const probe = (name, want, meshes) => { const R = intrusions(K, meshes, { samples: 2 }), got = {}; for (const h of Object.values(R.hits)) for (const k in h) got[k] = (got[k] || 0) + h[k]; out[name] = { want, got: Object.keys(got).sort(), n: R.total, told: Object.values(R.told).flatMap(Object.keys), samples: R.samples.slice(0, 2) }; };
  const bit = (p, r = 0.01) => new THREE.Mesh(new THREE.TetrahedronGeometry(r).translate(p[0], p[1], p[2]));
  const open = (x, y, z) => { const i = K.idx(x, y, z); return i >= 0 && !(K.F[i] & 3); }, only = (p, w) => [[0, 0, 0], [0.03, 0, 0], [-0.03, 0, 0], [0, 0.012, 0], [0, -0.012, 0], [0, 0, 0.03], [0, 0, -0.03]].every((o) => K.why(p[0] + o[0], p[1] + o[1], p[2] + o[2]) === w);
  const walk = []; for (let i = 0; i < D.keep.walk.length; i += 4) walk.push(D.keep.walk.slice(i, i + 4));
  const free4 = ([x, y, z]) => !K.solid(x - 1, y + 1, z) && !K.solid(x + 1, y + 1, z) && !K.solid(x, y + 1, z - 1) && !K.solid(x, y + 1, z + 1), first = (f) => { for (const w of walk) { const r = f(w); if (r) return r; } return null; };
  const head = first((w) => { const p = [w[0] + 0.5, w[3] + 1.5, w[2] + 0.5]; return free4(w) && w[3] === w[1] && only(p, W.head) ? p : null; }); probe('head', ['head'], [bit(head)]);
  probe('head: at the ankles', ['head'], [bit([head[0], head[1] - 1.35, head[2]])]); probe('head: just under three metres', ['head'], [bit([head[0], head[1] + 1.45, head[2]])]);
  const skin = first((w) => { const p = [w[0] + 0.2, w[3] + 1.5, w[2] + 0.5]; return K.solid(w[0] - 1, Math.floor(p[1]), w[2]) && open(w[0], Math.floor(p[1]), w[2]) && only(p, 0) ? p : null; }); probe('free: the skin of a wall', [], [bit(skin)]);
  probe('head: past the skin of a wall', ['head'], [bit([skin[0] + 0.25, skin[1], skin[2]])]);
  const high = first((w) => { const p = [w[0] + 0.5, w[3] + 3.4, w[2] + 0.5]; return free4(w) && open(w[0], Math.floor(p[1]), w[2]) && only(p, 0) ? p : null; }); probe('free: over the headroom', [], [bit(high)]);
  const seam = first((w) => { const p = [w[0] + 0.5, w[3] + 0.015, w[2] + 0.5]; return free4(w) && K.why(...p) === 0 && K.why(p[0], p[1] + 0.01, p[2]) === 0 ? p : null; }); probe('free: a seam in the floor', [], [bit(seam, 0.004)]);
  probe('free: inside the rock', [], [bit([P.ext[0] - 4.5, 12.5, P.ext[1] - 4.5])]);
  // each kept shape at a point only it holds
  const inShape = (w) => { for (const [i, L] of K.S) { if (K.F[i] & 3) continue; for (const s of L) if (s.w === w) { const x = Math.floor(i / H / K.nz), z = Math.floor(i / H) % K.nz, y = i % H; for (const [a, b, c] of [[0.5, 0.5, 0.5], [0.5, 0.2, 0.5], [0.25, 0.6, 0.5], [0.5, 0.6, 0.25], [0.75, 0.4, 0.75], [0.1, 0.5, 0.5], [0.9, 0.5, 0.5], [0.5, 0.5, 0.1], [0.5, 0.5, 0.9]]) { const p = [x + K.x0 + a, y + b, z + K.z0 + c]; if (only(p, w)) return p; } } } return null; };
  for (const k of ['body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque']) { const p = inShape(W[k]); if (p) probe(k, [k], [bit(p)]); else out[k] = { want: [k], got: ['(no place of it found)'], n: 0 }; }
  { const d = D.keep.devices.find((q) => q.live && q.cells.length); probe('part', ['part'], [bit([d.cells[0][0] + 0.5, d.cells[0][1] + 0.5, d.cells[0][2] + 0.5])]); }
  for (const [k, n] of [['bay', 'a bay whose kind is not stamped yet'], ['pipe', 'inside another pipe']]) { const p = inShape(W[k]); if (p) { probe(`free: ${n}, but told`, [], [bit(p)]); const c = out[`free: ${n}, but told`]; if (!c.told.includes(k)) c.got = ['not told']; } }
  // a device hung in the column's well is round: 3.3 m from its axis is its own, 3.55 m (within the box it books) is not
  { const d = D.keep.devices.find((q) => ROUND[q.kind] && q.fp), b = d && d.fp, n = d && K.names.indexOf(d.id), x = b && (b[0] + b[3] + 1) / 2, z = b && (b[2] + b[5] + 1) / 2, at = (r) => { const p = [x + r * Math.SQRT1_2, (b[1] + b[4] + 1) / 2, z + r * Math.SQRT1_2], L = K.S.get(K.idx(...p.map(Math.floor))) || [];
      return L.some((s) => s.c && s.n === n && (p[0] - s.c[0]) ** 2 + (p[2] - s.c[1]) ** 2 < s.r2); };
    if (d) out['a device in the well is round'] = { want: [true, false], got: [at(3.3), at(3.55)], n: 1 }; }
  // a trachea's clearance: the car's swell at 0.95 m from its middle, nothing at 1.5 m (looked for over open headroom)
  { let near = null, clear = null; for (const r of P.runs) if (r.type === 'trachea') { const Q = M.conduits.densePath(r.pts); for (let i = 0; i < Q.n && !(near && clear); i++) { const p = [Q.pts[i * 3], Q.pts[i * 3 + 1], Q.pts[i * 3 + 2]], a = [p[0], p[1] + 0.95, p[2]], b = [p[0], p[1] + 1.5, p[2]]; if (!near && only(a, W.run)) near = a; if (!clear && open(...b.map(Math.floor)) && only(b, 0)) clear = b; } }
    if (near) probe('run: 0.95 m from a capsule line', ['run'], [bit(near)]); if (clear) probe('free: 1.5 m from a capsule line', [], [bit(clear)]); }
  // however the place is carried
  { const g = new THREE.Group(); g.position.set(head[0], head[1], head[2]); g.rotation.y = Math.PI / 2; g.matrixAutoUpdate = false; g.updateMatrix(); const m = bit([0, 0, 0]); g.add(m); probe('head: in a placed and turned group', ['head'], [m]); }
  { const I = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(0.01), undefined, 2); I.setMatrixAt(0, new THREE.Matrix4().makeTranslation(high[0], high[1], high[2])); I.setMatrixAt(1, new THREE.Matrix4().makeTranslation(head[0], head[1], head[2])); probe('head: the second copy of a kit', ['head'], [I]);
    const J = I.clone(); J.count = 1; probe('free: a copy past the count', [], [J]); }
  { const g = new THREE.BufferGeometry(), y = K.P.byDeck[1].y0 - 1.5; g.setAttribute('position', new THREE.Float32BufferAttribute([head[0] - 0.02, y - 9, head[2], head[0] + 0.02, y - 9, head[2], head[0], y + 40, head[2]], 3)); probe('head: one long face through it', ['head'], [new THREE.Mesh(g)]); }
  { const m = bit(head); m.userData.air = true; probe('free: air in the headroom', [], [m]); const v = inShape(W.reach), u = v && bit(v); if (u) { u.name = 'recovery:mist'; probe('free: air before a console', [], [u]); } const n = bit(inShape(W.device) || inShape(W.body)); n.name = 'sanguine:haze'; const R = intrusions(K, [n], {}); out['air in a device'] = { want: ['refused'], got: R.total > 0 ? ['refused'] : [], n: R.total }; }
  // a hand's breadth of a thing before a plate, over the heads: seen for what it is; the same as air, or beside the look: let be
  { const L = K.looks.find((l) => { const p = l.a.map((v, i) => v + l.d[i] * 0.12); return Math.hypot(...l.d) > 4 && [[0, 0], [0.18, 0.06], [-0.06, 0.06], [0.18, -0.06], [-0.06, -0.06]].every((o) => K.why(p[0] + (l.d[0] ? 0 : o[0]), p[1] + o[1], p[2] + (l.d[0] ? o[0] : 0)) === 0); });
    if (!L) out.sight = { want: ['sight'], got: ['(no place of it found)'], n: 0 };
    else { const p = L.a.map((v, i) => v + L.d[i] * 0.12), alongX = Math.abs(L.d[0]) > Math.abs(L.d[2]), make = (by, name) => { const g = new THREE.PlaneGeometry(0.1, 0.1); if (alongX) g.rotateY(Math.PI / 2); g.translate(p[0] + (alongX ? 0 : by), p[1], p[2] + (alongX ? by : 0)); const m = new THREE.Mesh(g); m.name = name; return m; };
      probe('sight', ['sight'], [make(0, 'a rib')]); probe('free: air before a plate', [], [make(0, 'recovery:mist')]); probe('free: beside the look at a plate', [], [make(0.12, 'a rib')]); } }
  // the plan's own coordinates and back
  { const F = D.keep.frame, c = K.local([F.o[0] + 0.25, F.o[1] + 1, F.o[2] + 0.25]), q = D.keep.devices[0]; const l = K.local([q.a[0] + 0.5, q.a[1], q.a[2] + 0.5]); out.frame = { want: q.local.map((v, i) => (i === 1 ? v : v + 0.5)), got: l.map((v) => +v.toFixed(3)), n: c.every(fin) ? 1 : 0 }; }
  out.places = K.count;
  return out;
}

// ------------------------------------------------------------------------------------------------- run by hand or by the suite
async function main() {
  const dirs = String(arg('data', '')).split(',').filter(Boolean), web = path.resolve(arg('web', path.join(HERE, '..', 'web')));
  if (!dirs.length) { console.error('usage: node hollow_halls_judge.mjs --data <dir>[,<dir>] [--web web] [--report] [--halls a,b] [--do keep,budget,slices,frame,free,junk,light] [--self-test] [--low]'); process.exit(2); }
  const S = stage(web), out = { plans: [] };
  try {
    const M = await modules(S), which = new Set(String(arg('do', 'keep,slices,frame,free')).split(','));
    out.halls = !!M.halls; if (M.halls) out.cls = Object.keys(M.halls);
    for (const [i, d] of dirs.entries()) {
      const D = load(d), o = { do: which, halls: arg('halls') ? new Set(arg('halls').split(',')) : null, samples: +arg('samples', 3), low: flag('low') };
      if (flag('self-test')) out.self = [...(out.self || []), { plan: `${D.meta.size} rot ${D.meta.hive.rot}`, cases: selfTest(M, D) }];
      if (flag('only-self')) continue;
      if (!flag('light-only')) out.plans.push(await judge(M, D, o));
      if (i === 0 && M.halls && which.has('junk')) out.junk = junk(M, D, o);
      if (i === 0 && which.has('light')) { const said = new Set(), warn = console.warn, error = console.error; console.warn = console.error = (...a) => { said.add(a.map((q) => (q && q.message) || String(q)).join(' ').slice(0, 300)); }; try { out.light = lightRule(M, D, { ...o, cls: M.halls ? undefined : class { constructor() { this.group = new M.THREE.Group(); } update() {} buildNow() {} dispose() {} } }); } catch (e) { out.light = { err: String(e.stack || e).slice(0, 900) }; } finally { console.warn = warn; console.error = error; } out.light.warns = [...said]; }
    }
  } finally { S.done(); }
  if (!flag('report')) { console.log(JSON.stringify(out)); return 0; }
  return report(out);
}
function report(out) {
  let bad = 0;
  if (!out.halls) console.log('(no web/js/hollow/halls.js in this checkout)');
  for (const p of out.plans) {
    console.log(`== ${p.plan}: kept places ${JSON.stringify(p.keep)}`);
    if (p.mood) console.log(`   a frame of the mood standing still: ${JSON.stringify(p.mood)}`);
    if (p.none) { console.log('   no part to judge'); for (const w of p.warns) { bad++; console.log('   said: ' + w.split('\n')[0]); } continue; }
    if (p.build) {
      console.log(`   ${p.build.meshes} meshes built in ${p.build.ms} ms; vertices a deck ${JSON.stringify(p.build.perDeck)} (at most ${p.busiest.limit.verts})`);
      for (const [h, v] of Object.entries(p.build.halls).sort((a, b) => b[1].tris - a[1].tris)) console.log(`     ${h.padEnd(18)} ${String(v.draws).padStart(3)} draws  ${String(v.tris).padStart(7)} tris  ${String(v.verts).padStart(6)} vertices`);
      console.log(`   the busiest view: ${JSON.stringify(p.busiest)}`);
    }
    if (p.programs) console.log(`   programs: ${p.programs.all} of ${p.programs.limit}${p.programs.fresh.length ? ', no device has: ' + p.programs.fresh.join('; ') : ', every one a device\'s'}`);
    if (p.slices) console.log(`   build slices (ms a frame): ${JSON.stringify(p.slices)}${p.cold ? '; the first time, the code cold: ' + JSON.stringify(p.cold) : ''}`);
    if (p.frame) console.log(`   a frame standing still: ${JSON.stringify(p.frame)}`);
    if (p.free) console.log(`   freed: ${JSON.stringify(p.free)}`);
    if (p.intrusions) {
      const I = p.intrusions; bad += I.total + I.junk;
      console.log(`   ${I.total ? 'REFUSED' : 'clear'}: ${I.total} of ${I.verts} vertices and ${I.faces} faces in a kept place${I.junk ? ', ' + I.junk + ' vertices are no numbers' : ''} (${I.ms} ms)`);
      const few = (o, n) => { const L = Object.entries(o).sort((a, b) => b[1] - a[1]); return L.slice(0, n).map(([k, v]) => `${k} ${v}`).join(', ') + (L.length > n ? ` and ${L.length - n} more` : ''); };
      for (const [h, v] of Object.entries(I.hits).sort((a, b) => Object.values(b[1]).reduce((p, q) => p + q, 0) - Object.values(a[1]).reduce((p, q) => p + q, 0))) for (const w in v) {
        const g = I.by[h][w]; console.log(`     ${h}, ${w}: ${v[w]}${Object.keys(g.of).length ? ' - of ' + few(g.of, 6) : ''}`);
        for (const m of Object.keys(g.mesh)) { const S = I.samples.filter((q) => q.hall === h && q.why === w && q.mesh === m); console.log(`         ${m} ${g.mesh[m]}: ${S.map((q) => `${q.how} ${JSON.stringify(q.at)}${q.of ? ' in ' + q.of : ''}`).join('; ')}`); }
      }
      if (Object.keys(I.told).length) console.log(`     (told, no fault: bay = where a planned device will stand, its kind not stamped yet; pipe = inside a pipe: ${JSON.stringify(I.told)})`);
    }
    for (const w of [...p.warns, ...(p.errors || [])]) { bad++; console.log('   said: ' + w.split('\n').slice(0, 1).join(' ')); }
  }
  if (out.self) for (const s of out.self) for (const [k, c] of Object.entries(s.cases)) if (k !== 'places' && k !== 'frame' && JSON.stringify(c.want) !== JSON.stringify(c.got)) { bad++; console.log(`   SELF ${s.plan} ${k}: wanted ${c.want}, got ${c.got}`); }
  if (out.junk) for (const [k, r] of Object.entries(out.junk)) { const no = r.threw || r.nan || r.warns.length; if (no) bad++; console.log(`   junk, ${k}: ${no ? 'BAD ' + JSON.stringify(r).slice(0, 500) : 'quiet, ' + r.meshes + ' meshes'}`); }
  if (out.light) { console.log('   the light rule: ' + (out.light.err || out.light.watched.filter((w) => w.most > 0 || w.hz > 0).map((w) => `${w.id} ${w.most}${w.at === undefined ? '' : ` (part ${w.part}, ${w.at} s)`} ${w.hz}Hz`).join(', ') || 'nothing moves') + (out.light.metres ? `; ${out.light.metres} m on foot through ${out.light.halls} halls, ${out.light.seconds} s` : '')); for (const w of out.light.warns || []) { bad++; console.log('   said: ' + w); } }
  return bad ? 1 : 0;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) process.exitCode = await main();

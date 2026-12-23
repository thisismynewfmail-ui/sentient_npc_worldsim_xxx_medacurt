// The judge of the halls' architecture (WP-33): any web/js/hollow/halls.js is built over real plans in Node - the real hub, its deck
// culling and its messages, on the real voxels - and everything it makes is held against the places nothing may stand in, the budgets
// and the rules of a frame. tests/test_hollow_halls.py makes the plans' data and reads the verdict; an author runs it by hand:
//
//   python3 -B tests/test_hollow_halls.py --data <folder outside the repository> [--size medium --doctrine harvest --seed 1234 --rot 0]
//   node tests/hollow_halls_judge.mjs --data <that folder> --web web --report [--halls sanguine,coil_hall] [--do keep,slices,frame,free,junk,light] [--samples 6]
//
// The part is whatever the hub hooks as hub.halls, else the class Halls of web/js/hollow/halls.js: constructor(game, hub, opts), group,
// update(dt, camera), buildNow() (everything in reach of game.camera at once), dispose(). A mesh of see-through air (a shaft of light,
// mist, dust) says so with userData.air = true, or in its name (haze, corona, mist, dust, beam, glowSoft): it may cross what
// is only kept free for walking and reaching (head, reach, door) and for what goes by (run, way), and drift round a pipe, never stand in
// a thing.
//
// Why a point is refused (world metres; the shell's own solid cells never refuse, nothing shows in there):
//   part    a cell of a device's own blocks             body    the kind's drawn body (devices.js kindMeta: its pick boxes)
//   device  the floor plan a device's placement books   reach   the lines from a console's stand, eye and hand, to the console
//   door    a door's opening and 0.35 m before it       run     the capsules' ways: the trachea with the car and its swell
//   tank    a tank and its feed                         bud     a growth bud grown to its full size
//   plaque  a doorway's name plate                      head    3 m over the floor of a walked cell - but for the 0.3 m along a solid
//                                                               wall, where no body and no eye can be
//   sight   (a face) before a doorway's plate, seen from 1.5, 3, 5 and 8 m down the passage it names the room to
//   way     what hangs from an overhead rail as it goes by (transport.md 3.1): a rack 0.50 m to each side of the rail's line, from
//           2.15 m under it to 0.45 m over it, but where the rail runs in the rock; a hatch's frame, 1 m out of the wall. The rails are
//           the plan message's `ways`; a plan without any is held to the two rails of the ring on decks 2 and 3, all the way round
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
const WHY = ['', 'part', 'body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque', 'head', 'bay', 'sight', 'pipe', 'way'];
const W = Object.fromEntries(WHY.map((k, i) => [k, i])), TOLD = (w) => w === W.bay || w === W.pipe;
// two devices hang in the column's well and book all of it, the rails' own cells too: they are held to a round body (client_arch
// 6.12: a cage 4.8 m wide, hoses from its foot to six thrones; 6.20: 6 m wide), so that a dress may frame them
const ROUND = { lung: 3.4, inmost: 3.4 };
// what goes by on a way, by its method (transport.md 3.1): metres beside its line, under it, over it. The other methods' own room is not
// laid down there: told, not judged
const SWEPT = { rack: [0.5, 2.15, 0.45], rope: [0.4, 1.6, 0.45], belt: [0.45, 0.5, 0.5] };
const AIRY = /(^|[:_ -])(haze|corona|mist|dust|beam|air|glowSoft)([:_ -]|$)/;
const fin = Number.isFinite;
// (the collector on call, and no code made ready on other threads: what a frame leaves on the heap can be told)
v8.setFlagsFromString('--expose_gc'); v8.setFlagsFromString('--no-concurrent-recompilation');
const gc = vm.runInNewContext('gc');
// who makes what on the heap while f runs: ['function file:line bytes', ...], the most first (n rounds of it: bytes a round)
function makers(f, n) {
  const I = new inspector.Session(); let out = [];
  I.connect();
  I.post('HeapProfiler.startSampling', { samplingInterval: 64, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true });
  for (let i = 0; i < n; i++) f();
  I.post('HeapProfiler.stopSampling', (e, r) => {
    if (e || !r) return;
    const by = new Map(), walk = (q) => {
      const c = q.callFrame, k = `${c.functionName || '(top)'} ${c.url.split('/').pop()}:${c.lineNumber + 1}`;
      if (q.selfSize && c.url.startsWith('file:')) by.set(k, (by.get(k) || 0) + q.selfSize);
      q.children.forEach(walk);
    };
    walk(r.profile.head); out = [...by].sort((a, b) => b[1] - a[1]).slice(0, 6).map(([k, v]) => `${k} ${Math.round(v / n)}`).filter((t) => !/ 0$/.test(t));
  });
  I.disconnect();
  return out;
}
// milliseconds this process has really worked (a loaded machine stretches the clock's)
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

// ------------------------------------------------------------------------------------------------- the rails overhead
// a way's line (transport.md 3.2): its polygon with every corner rounded by an arc of its own radius (the fourth number of a point); two
// arcs that want more of the side between them than it has share it in proportion. It comes as points [x, y, z, metres from its start]
// whose chords leave the arcs by at most 5 mm. A loop starts on the side from its first point to the second and comes back there
export function rail(pts, loop) {
  const n = pts.length, sub = (p, q) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]], len = (v) => Math.hypot(v[0], v[1], v[2]), go = (p, v, t) => [p[0] + v[0] * t, p[1] + v[1] * t, p[2] + v[2] * t];
  const side = pts.map((p, i) => sub(pts[(i + 1) % n], p)), long = side.map(len), dir = side.map((v, i) => v.map((c) => c / (long[i] || 1))), prev = (i) => (i + n - 1) % n;
  const cos = pts.map((p, i) => { const a = dir[prev(i)], b = dir[i]; return Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])); }), turn = cos.map(Math.acos);
  const round = (i) => pts[i][3] > 0 && turn[i] > 1e-4 && turn[i] < Math.PI - 1e-4 && (loop || (i > 0 && i < n - 1));
  const want = pts.map((p, i) => (round(i) ? p[3] * Math.tan(turn[i] / 2) : 0)), part = long.map((l, i) => { const w = want[i] + want[(i + 1) % n]; return w > l ? l / w : 1; });
  const cut = want.map((w, i) => w * Math.min(part[prev(i)], part[i])), out = [], end = () => out[out.length - 1];
  const straight = (p) => { const d = out.length ? len(sub(p, end())) : 0; if (!out.length || d > 1e-6) out.push([...p, (out.length ? end()[3] : 0) + d]); };
  if (loop) straight(go(pts[0], dir[0], cut[0]));
  for (let j = 0; j < n; j++) {
    const i = loop ? (j + 1) % n : j, t = cut[i], d = dir[prev(i)], e = dir[i], a = go(pts[i], d, -t);
    straight(a);
    if (t < 1e-9) continue;
    // from a, going along d, round to the side e: w is the way from the line to the arc's middle
    const r = t / Math.tan(turn[i] / 2), w = go([0, 0, 0], sub(e, go([0, 0, 0], d, cos[i])), 1 / Math.sin(turn[i])), K = Math.max(2, Math.ceil(turn[i] / Math.sqrt(0.04 / r))), s0 = end()[3];
    for (let k = 1; k <= K; k++) { const f = turn[i] * k / K; out.push([...go(go(a, d, r * Math.sin(f)), w, r * (1 - Math.cos(f))), s0 + r * f]); }
  }
  return out;
}
// the pieces of a stretch s0..s1 of a way that are not in the rock
const bare = (rock, s0, s1) => (rock || []).reduce((L, [a, b]) => L.flatMap(([p, q]) => [[p, Math.min(q, a)], [Math.max(p, b), q]]).filter(([p, q]) => q - p > 1e-6), [[s0, s1]]);
// the two rails of the ring on decks 2 and 3 (transport.md 4: out and back round (30, 30), 5.5 m over the feet), in the plan's own frame
const RINGS = [2, 3].flatMap((deck) => [['out', 28.55], ['back', 27.45]].map(([k, r]) => {
  const y = { 2: -25, 3: -36 }[deck] + 5.5, S = [[-r, -r], [r, -r], [r, r], [-r, r]];
  return { id: `d${deck}.ring.${k}`, m: 'rack', deck, loop: true, pts: (k === 'out' ? S : S.reverse()).map(([x, z]) => [30 + x, y, 30 + z, r]) };
}));
// the rails of a plan, their points in the world: {from, list}
function railsOf(plan, world) {
  const list = (Array.isArray(plan.ways) ? plan.ways : []).filter((w) => w && Array.isArray(w.pts) && w.pts.length > 1 && w.pts.every((p) => Array.isArray(p) && p.length > 2 && p.slice(0, 3).every(fin)));
  if (list.length) return { from: 'the plan message', list };
  return { from: 'the ring of decks 2 and 3 alone', list: RINGS.map((w) => ({ ...w, pts: w.pts.map((p) => [...world(p), p[3]]) })) };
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
    // the rails overhead: what hangs from them wherever they are not in the rock, the frames of the hatches they go into it by (a metre out
    // of the wall) and the wheels a ring turns back on
    const rails = railsOf(D.meta.plan, (p) => this.world(p));
    this.rails = { from: rails.from, judged: {}, not: {}, metres: 0, off: [] }; this.lines = [];
    for (const r of rails.list) {
      const m = r.m || 'rack', room = SWEPT[m], n = this.name('way ' + r.id);
      if (!room) { this.rails.not[m] = (this.rails.not[m] || 0) + 1; continue; }
      const L = rail(r.pts, !!r.loop), all = L[L.length - 1][3], [side, under, over] = room;
      this.rails.judged[m] = (this.rails.judged[m] || 0) + 1; this.rails.metres += all; this.lines.push({ id: r.id, m, L });
      if (fin(r.len) && Math.abs(r.len - all) > 0.01) this.rails.off.push(`${r.id} is ${all.toFixed(2)} m as drawn here, ${r.len} m by its own word`);
      for (let i = 1; i < L.length; i++) {
        const a = L[i - 1], b = L[i], at = (s) => [0, 1, 2].map((j) => a[j] + (b[j] - a[j]) * (s - a[3]) / (b[3] - a[3]));
        for (const [p, q] of bare(r.rock, a[3], b[3])) this.hung(W.way, n, at(p), at(q), room);
      }
      for (const { p: [x, y, z], n: [u, v] } of r.hatch || []) this.box(W.way, this.name('a hatch of way ' + r.id), [x + Math.min(u, 0) - Math.abs(v), y - 2.6, z + Math.min(v, 0) - Math.abs(u), x + Math.max(u, 0) + Math.abs(v), y + 0.85, z + Math.max(v, 0) + Math.abs(u)]);
      for (const [x, y, z, w] of r.wheels || []) this.shape([x - w * 2, y - under, z - w * 2], [x + w * 2, y + over, z + w * 2], { w: W.way, n: this.name('a wheel of way ' + r.id), c: [x, z], r2: (w * 2) ** 2, y0: y - under, y1: y + over });
    }
    this.rails.metres = Math.round(this.rails.metres);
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
  // what hangs from a stretch of rail (a to b) as it goes by: up to r beside it, from `under` below it to `over` above it. In pieces of 2 m,
  // so that a long slant stretch books no more cells than it passes
  hung(w, n, a, b, [r, under, over]) {
    const k = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / 2)), at = (t) => a.map((v, i) => v + (b[i] - v) * t);
    for (let i = 0; i < k; i++) {
      const p = at(i / k), q = at((i + 1) / k), lo = p.map((v, j) => Math.min(v, q[j])), hi = p.map((v, j) => Math.max(v, q[j]));
      this.shape([lo[0] - r, lo[1] - under, lo[2] - r], [hi[0] + r, hi[1] + over, hi[2] + r], { w, n, h: p, d: q.map((v, j) => v - p[j]), r2: r * r, under, over });
    }
  }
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
      else if (s.h) { if (!hangs(s, x, y, z)) continue; }
      else if (s.b) { const b = s.b; if (!(x > b[0] && x < b[3] && y > b[1] && y < b[4] && z > b[2] && z < b[5])) continue; }
      else {
        const px = x - s.a[0], py = y - s.a[1], pz = z - s.a[2], d = s.d, t = Math.max(0, Math.min(1, (px * d[0] + py * d[1] + pz * d[2]) / (d[0] * d[0] + d[1] * d[1] + d[2] * d[2] || 1e-9)));
        if ((px - d[0] * t) ** 2 + (py - d[1] * t) ** 2 + (pz - d[2] * t) ** 2 >= s.r2) continue;
      }
      if (TOLD(s.w)) { if (!told || s.w === W.bay) { told = s.w; whose = s.n; } continue; }
      if (airy && (s.w === W.reach || s.w === W.door || s.w === W.run || s.w === W.way)) continue;
      this.at = s.n; return s.w;
    }
    if (!airy && (f & 4) && y > this.lo[i] + LIFT && y < this.hi[i] - 0.005) {
      const u = x - X, v = z - Z, k = SKIN + 0.002;
      if (!((u <= k && this.solid(X - 1, Y, Z)) || (u >= 1 - k && this.solid(X + 1, Y, Z)) || (v <= k && this.solid(X, Y, Z - 1)) || (v >= 1 - k && this.solid(X, Y, Z + 1)))) { this.at = -1; return W.head; }
    }
    if (told) this.at = whose;
    return told;
  }
  // a point of the plan's own frame in the world, and back (docs/factory-design/design/layout.md)
  world(p) {
    const F = this.D.keep.frame;
    return [F.o[0] + (F.ex[0] + F.ez[0] < 0 ? 1 : 0) + F.ex[0] * p[0] + F.ez[0] * p[2], F.o[1] + p[1], F.o[2] + (F.ex[2] + F.ez[2] < 0 ? 1 : 0) + F.ex[2] * p[0] + F.ez[2] * p[2]];
  }
  local(p) {
    const F = this.D.keep.frame, dx = p[0] - F.o[0] - (F.ex[0] + F.ez[0] < 0 ? 1 : 0), dz = p[2] - F.o[2] - (F.ex[2] + F.ez[2] < 0 ? 1 : 0);
    return [F.ex[0] * dx + F.ex[2] * dz, p[1] - F.o[1], F.ez[0] * dx + F.ez[2] * dz];
  }
}

// whether a point lies in what hangs from a stretch of rail (from s.h along s.d): the places of the stretch within reach beside it, and
// the room under and over the lowest and the highest of them
function hangs(s, x, y, z) {
  const [dx, dy, dz] = s.d, px = x - s.h[0], pz = z - s.h[2], E = dx * dx + dz * dz;
  let t0 = 0, t1 = 1;
  if (E < 1e-9) { if (px * px + pz * pz >= s.r2) return false; } else {
    const m = (px * dx + pz * dz) / E, k = (s.r2 - (px * px + pz * pz - m * m * E)) / E;
    if (k <= 0) return false;
    t0 = Math.max(0, m - Math.sqrt(k)); t1 = Math.min(1, m + Math.sqrt(k));
    if (t0 >= t1) return false;
  }
  const a = s.h[1] + dy * t0, b = s.h[1] + dy * t1;
  return y > Math.min(a, b) - s.under && y < Math.max(a, b) + s.over;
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
const ROOMS = ['hall', 'landing', 'quarters', 'mezzanine', 'throat', 'shaft', 'yard', 'stair'];
export function camerasOf(P) {
  const L = [];
  for (const h of P.halls) {
    if (!ROOMS.includes(h.kind)) continue;
    const b = h.box, f = b[1] + EYE, [cx, , cz] = middle(h);
    const inx = Math.min(1.4, (b[3] - b[0] + 1) / 3), inz = Math.min(1.4, (b[5] - b[2] + 1) / 3);
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1], [-1, 0], [1, 0], [0, -1], [0, 1]]) {
      const x = sx < 0 ? b[0] + inx : sx > 0 ? b[3] + 1 - inx : cx, z = sz < 0 ? b[2] + inz : sz > 0 ? b[5] + 1 - inz : cz;
      L.push({ hall: h.id, deck: h.deck, pos: [x, f, z], look: [cx + (cx - x) * 0.8, f + 0.4, cz + (cz - z) * 0.8] });
    }
  }
  return L;
}
const middle = (h) => [(h.box[0] + h.box[3] + 1) / 2, h.box[1] + EYE, (h.box[2] + h.box[5] + 1) / 2];
const aim = (cam, c) => { cam.position.set(...c.pos); cam.lookAt(...c.look); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); };
// a game with the hub and the part on it, the plan told
function begin(M, D, o, msg = D.meta.plan, chunks = D.chunks) {
  const S = { game: makeGame(M, D, chunks) };
  Object.assign(S, makePart(M, S.game, o));
  S.hub.onMsg(msg);
  if (o.halls && S.part && S.part.only !== undefined) S.part.only = o.halls;
  return S;
}
// one frame of the part alone (the deck culling before it, as the device manager does)
const step = (S, dt) => { S.hub.decks.update(S.game.camera); S.part.update(dt, S.game.camera); };
// one frame of the whole hub, the part's own when the hub does not know it
const frame = (S, dt) => { S.hub.update(dt, S.game.camera); if (!S.hooked) S.part.update(dt, S.game.camera); };
// (halls_great.js and the like come by an import of their own: a few frames and turns of the loop let them in)
async function letIn(S, cam) {
  aim(S.game.camera, cam);
  for (let i = 0; i < 8; i++) { step(S, 1 / 60); await new Promise((r) => setTimeout(r, 15)); }
}
// what is said on the console while f runs
async function hearing(said, f, most = 40) {
  const { warn, error } = console;
  console.warn = console.error = (...a) => {
    const t = a.map((q) => (q && q.stack ? String(q.stack) : String(q))).join(' ').slice(0, 700);
    if (said.length < most && !said.includes(t)) said.push(t);
  };
  try { return await f(); } finally { console.warn = warn; console.error = error; }
}

function inView(M, group, cam) {
  const { THREE } = M, m4 = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  const fr = new THREE.Frustum().setFromProjectionMatrix(m4), o = { draws: 0, tris: 0, verts: 0 };
  group.traverseVisible((m) => {
    if (!m.isMesh && !m.isPoints && !m.isLine) return;
    const g = m.geometry, n = m.isInstancedMesh ? m.count : 1;
    if (!g || !n || (m.material && m.material.visible === false)) return;
    if (m.frustumCulled && !fr.intersectsObject(m)) return;
    const c = g.index ? g.index.count : g.attributes.position.count, k = Math.min(c, fin(g.drawRange.count) ? g.drawRange.count : c);
    o.draws++;
    if (m.isMesh) o.tris += k / 3 * n;
    o.verts += g.attributes.position.count;
  });
  for (const k in o) o[k] = Math.round(o[k]);
  return o;
}
// the program forms (what makes three compile one): the devices' own (bmat.js warms them all) and those of these meshes no device has
function programs(M, S, meshes) {
  const mat = S.hub.devices && S.hub.devices.S && S.hub.devices.S.m;
  if (!mat || !M.bmat.warmScene) return null;
  const src = new Map(), id = (t) => { if (!src.has(t)) src.set(t, src.size); return src.get(t); };
  const alphas = (x) => { const c = x.geometry && x.geometry.attributes.color; return !!(c && c.itemSize === 4); };
  const key = (x, m) => [
    id(m.vertexShader), id(m.fragmentShader), JSON.stringify(m.defines || {}), m.customProgramCacheKey ? m.customProgramCacheKey() : '',
    !!x.isInstancedMesh, !!(x.isInstancedMesh && x.instanceColor), !!x.isPoints, !!m.vertexColors, !!m.vertexColors && alphas(x),
    m.side, m.transparent === false && m.blending === M.THREE.NormalBlending, !!m.premultipliedAlpha].join('|');
  const own = new Set(), fresh = new Map();
  M.bmat.warmScene(mat).scene.traverse((x) => { if (x.material) own.add(key(x, x.material)); });
  for (const x of meshes) for (const m of [x.material].flat()) {
    const k = m && key(x, m);
    if (!m || own.has(k) || fresh.has(k)) continue;
    fresh.set(k, (x.name || x.type) + (!x.isInstancedMesh ? '' : x.instanceColor ? ' (instanced, a colour each)' : ' (instanced)'));
  }
  return { devices: own.size, fresh: [...fresh.values()], all: own.size + fresh.size, limit: 32 };
}

// a frame of one part of the hub, standing still and walking up and down: what it makes on the heap (nothing), what it costs. The
// walk is measured without the part too (the camera's and the deck culling's own share)
function frameOf(S, part, c) {
  const cam = S.game.camera, dx = (c.look[0] - c.pos[0]) / 200, dz = (c.look[2] - c.pos[2]) / 200;
  const build = () => { if (typeof part.buildNow === 'function') part.buildNow(); };
  const young = () => v8.getHeapSpaceStatistics().find((s) => s.space_name === 'new_space').space_used_size;
  const cost = (round) => {
    const until = performance.now() + 3000;
    for (let n = 0; n < 4000 && performance.now() < until; n++) round();     // (the code warm)
    let bytes = Infinity, ms = Infinity;
    for (let tries = 0; tries < 12; tries++) {
      gc();
      const w = worked(), a = young(), t = performance.now();
      for (let i = 0; i < 500; i++) round();
      const e = performance.now(), b = young();
      if (b >= a) bytes = Math.min(bytes, (b - a) / 500);
      ms = Math.min(ms, (e - t) / 500, (worked() - w) / 500);                  // (a busy machine stretches the clock's)
    }
    return { bytes, ms };
  };
  aim(cam, c); S.hub.decks.update(cam); build();
  for (let i = 0; i < 3000 && part._gen; i++) part.update(1 / 60, cam);      // (what is still being laid out, first)
  const stand = () => part.update(1 / 60, cam), still = cost(stand), who = still.bytes > 16 ? makers(stand, 4000) : [];
  for (const k of [15, 30, 45, 60]) { aim(cam, { pos: [c.pos[0] + dx * k, c.pos[1], c.pos[2] + dz * k], look: c.look }); S.hub.decks.update(cam); build(); }
  aim(cam, c);
  let i = 0, d = 1;
  const walk = () => {
    if (++i > 60) { i = 1; d = -d; }
    cam.position.x += dx * d; cam.position.z += dz * d;
    cam.updateMatrixWorld(); S.hub.decks.update(cam);
  };
  const bare = cost(walk), with1 = cost(() => { walk(); part.update(1 / 60, cam); });
  const some = (v) => (fin(v) ? +Math.max(0, v).toFixed(1) : null);
  return { bytes: some(still.bytes), ms: +still.ms.toFixed(4), ...(who.length ? { who } : {}),
    walking: { bytes: some(with1.bytes - bare.bytes), ms: +Math.max(0, with1.ms - bare.ms).toFixed(4), culling: some(bare.bytes) } };
}
// the milliseconds of work a frame takes while everything near the camera is built, a slice a frame; which halls (by the part's own
// job) had the longest pieces
function slices(S) {
  const ms = [], slow = {}, now = () => { const j = S.part.job, h = j && j.h; return h && typeof h.id === 'string' ? h.id : null; };
  for (let i = 0; i < 6000; i++) {
    const was = now(), a = performance.now(), b = worked();
    step(S, 1 / 60);
    const t = Math.min(performance.now() - a, worked() - b), id = was || now();
    ms.push(t);
    if (id && t > 4.5) slow[id] = Math.max(slow[id] || 0, +t.toFixed(1));
    if (!S.part.job && i > 240) break;
  }
  while (ms.length > 1 && ms[ms.length - 1] < 0.5) ms.pop();                 // (the frames after the last piece)
  const s = ms.slice().sort((a, b) => a - b), at = (f) => +s[Math.min(s.length - 1, Math.floor(s.length * f))].toFixed(2);
  return { frames: ms.length, p50: at(0.5), p90: at(0.9), p99: at(0.99), most: at(1), slow: Object.fromEntries(Object.entries(slow).sort((x, y) => y[1] - x[1]).slice(0, 6)) };
}
// how much each hall and each deck holds: draws and triangles of all its meshes, vertices in memory
function holds(K, P, meshes) {
  const halls = {}, perDeck = [0, 0, 0, 0], did = new Set();
  for (const m of meshes) {
    const g = m.geometry, n = g.attributes.position ? g.attributes.position.count : 0, id = hallOf(K, m, [0, 0, 0]);
    const h = (halls[id] = halls[id] || { draws: 0, verts: 0, tris: 0 }), room = P.halls.find((q) => q.id === id);
    h.draws++;
    h.tris += Math.round((g.index ? g.index.count : n) / 3 * (m.isInstancedMesh ? m.count : 1));
    if (did.has(g)) continue;
    did.add(g);
    h.verts += n;
    if (room) perDeck[room.deck] += n;
  }
  return { halls, perDeck };
}
// the hive left far behind: nothing kept; come back to: built again; the part gone: nothing left of it anywhere
function freed(S, P, cam, born, gone) {
  const listeners = [S.game.world.listeners.length];
  aim(S.game.camera, { pos: [P.ext[0] - 3000, P.surf + 2, P.ext[1] - 3000], look: [0, P.surf, 0] });
  for (let i = 0; i < 1800; i++) step(S, 1 / 20);
  const kept = meshesOf(S.part.group).filter((m) => born.has(m.geometry)).length, undisposed = [...born].filter((g) => !gone.has(g)).length;
  aim(S.game.camera, cam); S.part.buildNow(); step(S, 1 / 60);
  const again = meshesOf(S.part.group), group = S.part.group, left = new Set(again.map((m) => m.geometry));
  for (const g of [...left]) g.addEventListener('dispose', () => left.delete(g));
  S.part.dispose();
  listeners.push(S.game.world.listeners.length);
  return { made: born.size, kept, undisposed, again: again.length, afterDispose: left.size, inScene: !!group.parent, listeners };
}

async function judge(M, D, o) {
  const out = { plan: `${D.meta.size} ${D.meta.doctrine} ${D.meta.seed} rot ${D.meta.hive.rot}`, warns: [] };
  await hearing(out.warns, async () => {
    const t0 = performance.now(), K = new Keep(M, D);
    out.keep = { ...K.count, ms: Math.round(performance.now() - t0) }; out.rails = K.rails;
    const S = begin(M, D, o), P = S.hub.decks.list[0], mood = S.hub.mood && typeof S.hub.mood.update === 'function' ? S.hub.mood : null;
    if (!S.part) {
      // no halls in this checkout: the frame of the hall's light and air, when it has them
      out.none = true;
      const h = P.halls.find((q) => q.id === 'landing_d2') || P.halls[0], p = middle(h), c = { pos: p, look: [p[0] + 12, p[1], p[2] + 1] };
      if (!mood || !o.do.has('frame')) return;
      aim(S.game.camera, c);
      for (let i = 0; i < 1500 && !(i > 60 && mood.on >= 1); i++) S.hub.update(1 / 60, S.game.camera);
      out.mood = frameOf(S, mood, c);
      return;
    }
    out.hooked = S.hooked;
    const cams = camerasOf(P).filter((c) => !o.halls || o.halls.has(c.hall));
    // ---- built as the game builds it: a slice a frame, from the first camera (the first building of a run apart: the code is cold then)
    await letIn(S, cams[0]);
    if (o.do.has('slices')) {
      if (!M.warm) { const T = begin(M, D, o); await letIn(T, cams[0]); out.cold = slices(T); T.part.dispose(); M.warm = true; }
      out.slices = slices(S);
    }
    // ---- everything, from every camera: the busiest frame, then every vertex against the kept places
    const t1 = performance.now(), views = [], share = o.low ? 1 / 3 : 1;
    if (o.low) S.game.settings.graphics.npc_detail = 'low';
    for (const c of cams) {
      aim(S.game.camera, c); S.hub.decks.update(S.game.camera); S.part.buildNow(); step(S, 1 / 60);
      views.push({ hall: c.hall, ...inView(M, S.part.group, S.game.camera) });
    }
    const meshes = meshesOf(S.part.group), most = (k) => views.reduce((a, b) => (a && a[k] >= b[k] ? a : b), null);
    const born = new Set(meshes.map((m) => m.geometry)), gone = new Set();
    for (const g of born) g.addEventListener('dispose', () => gone.add(g));
    out.build = { ms: Math.round(performance.now() - t1), meshes: meshes.length, ...holds(K, P, meshes) };
    out.busiest = { draws: most('draws'), tris: most('tris'), limit: { draws: Math.floor(40 * share), tris: Math.floor(2e5 * share), verts: Math.floor(120000 * share) } };
    out.programs = programs(M, S, meshes);
    if (o.do.has('keep')) { const t = performance.now(); out.intrusions = intrusions(K, meshes, o); out.intrusions.ms = Math.round(performance.now() - t); }
    if (o.do.has('frame') && cams.length) {
      const c = cams[Math.floor(cams.length / 3)];
      out.frame = frameOf(S, S.part, c);
      if (mood) out.mood = frameOf(S, mood, c);
    }
    if (o.do.has('free')) out.free = freed(S, P, cams[0], born, gone);
    out.errors = Array.isArray(S.part.errors) ? S.part.errors.slice(0, 8) : [];
  }, 12);
  return out;
}

// ------------------------------------------------------------------------------------------------- junk plans
// plans broken every way a message can be, and a hive none of whose chunks is there: nothing thrown, nothing drawn that is not a number
function junkPlans(p) {
  const L = {}, mk = (k, f) => { const q = JSON.parse(JSON.stringify(p)), r = f(q); L[k] = r === undefined ? q : r; }, boxes = (f) => (q) => { for (const h of q.halls) h.box = f(h.box); };
  mk('null', () => null);
  mk('a string', () => 'plan');
  mk('no halls', (q) => { delete q.halls; });
  mk('no wells', (q) => { delete q.wells; });
  mk('no column', (q) => { q.wells = q.wells.filter((w) => w.id !== 'column'); });
  mk('halls of junk', (q) => {
    q.halls = [null, 5, 'x', {}, { id: 'sanguine' }, { id: 'sanguine', box: [1, 2] }, { id: 'sanguine', box: [NaN, 1, 2, 3, 4, 5], deck: 2, kind: 'hall' },
      { id: {}, box: [0, 0, 0, 1, 1, 1] }];
  });
  mk('boxes turned round', boxes((b) => [b[3], b[4], b[5], b[0], b[1], b[2]]));
  mk('boxes past every size', boxes(() => [-1e9, -1e9, -1e9, 1e9, 1e9, 1e9]));
  mk('one cell halls', boxes((b) => [b[0], b[1], b[2], b[0], b[1], b[2]]));
  mk('halls moved into the rock', boxes((b) => b.map((v, i) => (i % 3 === 1 ? v - 9 : v))));
  mk('decks as words', (q) => { for (const h of q.halls) h.deck = 'two'; q.decks = 'three'; });
  mk('runs of junk', (q) => {
    q.runs = [null, { id: 'r', type: 'trachea', pts: [[NaN, 1, 2], [1, 2, 3]] }, { id: 's', type: 'trachea', pts: 7 }, { id: 't', type: 'x', r: Infinity, pts: [[1, 2, 3], [1, 2, 3]] }];
    q.tanks = [null, { id: 'k', box: [1] }];
    q.buds = [null, { a: ['x'] }];
  });
  mk('ways of junk', (q) => {
    q.ways = [null, 7, {}, { id: 'a', pts: 'along' }, { id: 'b', pts: [[1, 2]] }, { id: 'c', loop: true, pts: [[NaN, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]] },
      { id: 'd', m: 'rack', pts: [[1, 2, 3, 1e9], [1, 2, 3, -5], [1e9, 2, 3]], rock: 'all' }];
  });
  mk('a column a mile off', (q) => { const w = q.wells.find((v) => v.id === 'column'); w.box = w.box.map((v) => v + 1600); });
  mk('a surface that is no number', (q) => { q.surf = 'high'; });
  mk('rot of junk', (q) => { q.rot = 'left'; });
  mk('a hall of a new name and kind', (q) => { const h = q.halls.find((v) => v.id === 'night_ward') || q.halls[q.halls.length - 1]; Object.assign(h, { id: 'yard', name: 'The Marshalling Yard', kind: 'works' }); });
  mk('a hall of a new name in the rock, two decks tall', (q) => { const e = q.ext; q.halls.push({ id: 'yard', name: 'The Marshalling Yard', kind: 'hall', deck: 3, box: [e[2] - 24, q.surf - 36, e[3] - 18, e[2], q.surf - 18, e[3]] }); });
  mk('five hundred halls of one name', (q) => { q.halls = Array.from({ length: 500 }, () => q.halls[0]); });
  return L;
}
async function junk(M, D, o) {
  const out = {}, p = D.meta.plan, e = p.ext, eyes = [[(e[0] + e[2]) / 2, p.surf - 23, (e[1] + e[3]) / 2], [e[0] + 9, p.surf + 2, e[1] + 9]];
  const run = async (name, msg, chunks) => {
    const r = (out[name] = { threw: null, warns: [], meshes: 0, nan: 0 });
    await hearing(r.warns, () => {
      try {
        const S = begin(M, D, o, msg, chunks);
        for (const c of eyes) {
          aim(S.game.camera, { pos: c, look: [c[0] + 1, c[1], c[2] + 1] });
          for (let i = 0; i < 20; i++) step(S, 1 / 30);
          S.part.buildNow();
        }
        const L = meshesOf(S.part.group);
        r.meshes = L.length;
        for (const m of L) if (!Array.from(m.geometry.attributes.position.array).every(fin)) r.nan++;
        S.part.dispose();
      } catch (err) { r.threw = String(err.stack || err).slice(0, 900); }
    });
  };
  for (const [k, m] of Object.entries(junkPlans(p))) await run(k, m, D.chunks);
  await run('no chunk there', p, new Map());
  await run('every other chunk there', p, new Map([...D.chunks].filter((_, i) => i % 2 === 0)));
  await run('every block dug out', p, new Map([...D.chunks].map(([k, c]) => [k, { ...c, ids: new Uint16Array(VOL), meta: new Uint8Array(VOL), tiles: {} }])));
  return out;
}

// ------------------------------------------------------------------------------------------------- the light rule
// every number the hall's look shares (the chunk materials' and the devices' uniforms) and the halls' own, watched while a walker goes on
// foot from hall to hall at 60 frames a second, the hive's power failing, gone and back on the way: the largest step of one frame and
// the quickest back and forth of any three seconds. What a mesh sets for itself counts from one frame it is on the screen to the next: a
// hall may take up the power it missed as it comes into view. Clocks, places and ways (by name, or past 8) are no light.
const NO_LIGHT = /time|phase|eye|cam|pos|box|cell|org|origin|centre|center|map|tex|size|res$|seed|dir|floor|front|clock|^uT$|wind|atlas/i;
const WALK = ['landing_d1', 'landing_d2', 'sanguine', 'recovery', 'landing_d3', 'coil_hall', 'night_ward'];
const POWER = { 8: 0.1, 16: 0, 24: 1 };                                      // (second of the walk: what the decks have from then on)
const levels = (hive, pw) => ({ t: 'hollow', kind: 'levels', hive, pw: [pw, pw, pw], band: ['full', 'full', 'full'], tq: pw, sap: pw * 0.8, water: pw * 0.8, pneuma: pw * 0.8,
  haem: 0.6, gel: 0.6, serum: 0.6, resin: 0.6, belt: pw });
const flat = (v) => (typeof v === 'number' ? [v] : !v || v.isTexture ? [] : typeof v.toArray === 'function' ? v.toArray()
  : ArrayBuffer.isView(v) ? Array.from(v) : Array.isArray(v) ? v.flatMap(flat) : []);
// one shared value and what it did: its largest step in a frame (where and when), its turns of the last three seconds
class Watched {
  constructor(id, u, meshes = null) { this.id = id; this.u = u; this.meshes = meshes; this.last = null; this.most = 0; this.when = 0; this.part = 0; this.hz = 0; }
  // (a cut: the picture is another one, nothing is held against the last frame)
  start(v) {
    this.last = v; this.dir = v.map(() => 0); this.turns = v.map(() => []); this.ext = v.slice();
    this.lo = this.lo || v.slice(); this.hi = this.hi || v.slice();
  }
  see(t, cut, shown = true) {
    if (!shown) { this.last = null; return; }
    const v = flat(this.u.value);
    if (!this.last || cut) { this.start(v); return; }
    for (let j = 0; j < v.length; j++) {
      const x = v[j], d = Math.abs(x - this.last[j]);
      this.last[j] = x; this.lo[j] = Math.min(this.lo[j], x); this.hi[j] = Math.max(this.hi[j], x);
      if (Math.abs(x) > 8) continue;
      if (d > this.most) { this.most = d; this.when = t; this.part = j; }
      // (a turn counts once the value has come back by 0.02 from its last extreme)
      const up = this.dir[j] >= 0, back = up ? this.ext[j] - x : x - this.ext[j];
      if (back < 0) this.ext[j] = x;
      if (back <= 0.02) continue;
      const first = this.dir[j] === 0, q = this.turns[j];
      this.dir[j] = up ? -1 : 1; this.ext[j] = x;
      if (first) continue;
      q.push(t);
      while (q[0] < t - 3) q.shift();
      this.hz = Math.max(this.hz, q.length / 2 / 3);
    }
  }
  told() {
    return { id: this.id, most: +this.most.toFixed(4), ...(this.most > 0.02 ? { at: +this.when.toFixed(2), part: this.part } : {}), hz: +this.hz.toFixed(2),
      range: [+Math.min(...this.lo).toFixed(3), +Math.max(...this.hi).toFixed(3)] };
  }
}
function lightRule(M, D, o) {
  const S = begin(M, D, o), P = S.hub.decks.list[0], cam = S.game.camera, L = [], had = new Set(), own = new Map(), dt = 1 / 60;
  const add = (id, u, meshes) => {
    if (!u || typeof u !== 'object' || !('value' in u) || had.has(u)) return;
    had.add(u);
    if (!NO_LIGHT.test(id.slice(id.lastIndexOf('.') + 1)) && flat(u.value).length) L.push(new Watched(id, u, meshes));
  };
  const bags = { world: S.game.world.materials.shared, hub: S.hub.devices && S.hub.devices.U };
  for (const b in bags) for (const k in bags[b] || {}) add(b + '.' + k, bags[b][k]);
  // the part's own, once its halls stand: its materials' uniforms, and the values a mesh sets for itself before it is drawn (userData.dv:
  // bmat.js APPLY)
  const halls = WALK.map((k) => P.halls.find((h) => h.id === k)).filter(Boolean), way = onFoot(D, halls);
  for (const p of halls.map(middle)) { aim(cam, { pos: p, look: [p[0] + 1, p[1], p[2] + 0.3] }); for (let i = 0; i < 3; i++) frame(S, dt); S.part.buildNow(); }
  for (const m of meshesOf(S.part.group)) {
    for (const q of [m.material].flat()) for (const k in (q && q.uniforms) || {}) add('halls.' + k, q.uniforms[k]);
    const v = m.userData && m.userData.dv, all = own.get(v);
    if (!v) continue;
    if (all) { all.push(m); continue; }                                      // (several meshes may share one)
    own.set(v, [m]);
    for (const k in v) if (typeof v[k] === 'number') add((m.name || 'a mesh') + '.' + k, { get value() { return v[k]; } }, own.get(v));
  }
  const m4 = new M.THREE.Matrix4(), fr = new M.THREE.Frustum();
  let root = S.part.group;
  while (root.parent) root = root.parent;
  const onScreen = (m) => {
    let p = m;
    while (p.visible && p.parent) p = p.parent;
    return p === root && p.visible && (!m.frustumCulled || fr.intersectsObject(m));
  };
  // four seconds standing (whatever is laid out and faded in at the start), then the walk; a break in the way is a cut
  const PACE = 5, STAND = 240, steps = Math.floor(way.length / (PACE * dt)), last = way.length - 1;
  let from = way[0];
  for (let i = -STAND; i < steps; i++) {
    const m = Math.max(0, i) * PACE * dt, a = Math.min(last, Math.floor(m)), b = way[Math.min(last, a + 1)], u = b.cut ? 0 : m - a;
    const p = way[a].map((v, j) => v + (b[j] - v) * u), pw = i >= 0 && i % 60 === 0 ? POWER[i / 60] : undefined;
    if (pw !== undefined) S.hub.onMsg(levels(P.id, pw));
    aim(cam, { pos: p, look: [p[0] + 1, p[1], p[2] + 0.3] });
    S.game.env.clock.t += dt; S.game.env.clockAt = performance.now();
    frame(S, dt);
    const cut = i <= 0 || Math.hypot(p[0] - from[0], p[2] - from[2]) > 1;
    from = p;
    fr.setFromProjectionMatrix(m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    for (const w of L) w.see(i * dt, cut, !w.meshes || w.meshes.some(onScreen));
  }
  return { metres: way.length, seconds: +(steps * dt).toFixed(1), halls: halls.length, watched: L.filter((w) => w.last).map((w) => w.told()) };
}
// the way on foot from hall to hall over the walked cells, a point a metre at an eye's height; a point with .cut has no way from the last
function onFoot(D, halls) {
  const w = D.keep.walk, n = w.length / 4, at = new Map(), out = [], X = (i) => w[i * 4], Y = (i) => w[i * 4 + 3], Z = (i) => w[i * 4 + 2];
  for (let i = 0; i < n; i++) { const k = X(i) + ',' + Z(i), q = at.get(k); if (q) q.push(i); else at.set(k, [i]); }
  const near = (h) => {
    const [x, y, z] = middle(h), far = (i) => Math.hypot(X(i) + 0.5 - x, (Y(i) + EYE - y) * 8, Z(i) + 0.5 - z);
    let best = 0, bd = Infinity;
    for (let i = 0; i < n; i++) { const d = far(i); if (d < bd) { bd = d; best = i; } }
    return best;
  };
  // (flooded from b back to a: a's way is then read off forwards)
  const between = (a, b) => {
    const next = new Int32Array(n).fill(-1), Q = [b], L = [a];
    next[b] = b;
    for (let h = 0; h < Q.length && next[a] < 0; h++) for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const i = Q[h];
      for (const j of at.get((X(i) + dx) + ',' + (Z(i) + dz)) || []) if (next[j] < 0 && Math.abs(Y(j) - Y(i)) <= 1.05) { next[j] = i; Q.push(j); }
    }
    if (next[a] < 0) return null;
    while (L[L.length - 1] !== b) L.push(next[L[L.length - 1]]);
    return L;
  };
  const put = (i, cut) => out.push(Object.assign([X(i) + 0.5, Y(i) + EYE, Z(i) + 0.5], cut ? { cut } : {}));
  let a = near(halls[0]);
  put(a, true);
  for (const h of halls.slice(1)) {
    const b = near(h), L = between(a, b);
    if (L) for (const i of L.slice(1)) put(i, false); else put(b, true);
    a = b;
  }
  return out;
}

// ------------------------------------------------------------------------------------------------- the judge judged
// a small thing planted in every kind of kept place is seen for what it is, wherever its mesh carries its place (its vertices, its own
// matrix, a turned group, one copy of a kit, the middle of one large face); things where they may stand are let be
function selfTest(M, D) {
  const { THREE } = M, K = new Keep(M, D), P = K.P, out = {}, lost = (name, want) => { out[name] = { want, got: ['(no place of it found)'], n: 0 }; };
  const probe = (name, want, meshes) => {
    const R = intrusions(K, meshes, { samples: 2 }), got = new Set(Object.values(R.hits).flatMap(Object.keys));
    return (out[name] = { want, got: [...got].sort(), n: R.total, told: Object.values(R.told).flatMap(Object.keys), samples: R.samples.slice(0, 2) });
  };
  const bit = (p, r = 0.01, name = '') => { const m = new THREE.Mesh(new THREE.TetrahedronGeometry(r).translate(p[0], p[1], p[2])); m.name = name; return m; };
  // a free cell; a point with one answer, a little to every side too
  const open = (x, y, z) => { const i = K.idx(x, y, z); return i >= 0 && !(K.F[i] & 3); };
  const SIDES = [[0, 0, 0], [0.03, 0, 0], [-0.03, 0, 0], [0, 0.012, 0], [0, -0.012, 0], [0, 0, 0.03], [0, 0, -0.03]];
  const only = (p, w) => SIDES.every((o) => K.why(p[0] + o[0], p[1] + o[1], p[2] + o[2]) === w);
  // the first walked cell [x, y, z, the surface's height] that gives a point
  const first = (f) => { const w = D.keep.walk; for (let i = 0; i < w.length; i += 4) { const p = f(w.slice(i, i + 4)); if (p) return p; } return null; };
  const roomy = ([x, y, z]) => !K.solid(x - 1, y + 1, z) && !K.solid(x + 1, y + 1, z) && !K.solid(x, y + 1, z - 1) && !K.solid(x, y + 1, z + 1);

  // ---- the headroom: from the ankles to just under three metres; not in a wall's skin, over it, on the floor or in the rock
  const head = first((w) => { const at = (h) => [w[0] + 0.5, w[3] + h, w[2] + 0.5]; return roomy(w) && w[3] === w[1] && [0.15, 1.5, 2.95].every((h) => only(at(h), W.head)) && at(1.5); });
  probe('head', ['head'], [bit(head)]);
  probe('head: at the ankles', ['head'], [bit([head[0], head[1] - 1.35, head[2]])]);
  probe('head: just under three metres', ['head'], [bit([head[0], head[1] + 1.45, head[2]])]);
  const skin = first((w) => {
    const p = [w[0] + 0.2, w[3] + 1.5, w[2] + 0.5], y = Math.floor(p[1]);
    return K.solid(w[0] - 1, y, w[2]) && open(w[0], y, w[2]) && only(p, 0) && p;
  });
  probe('free: the skin of a wall', [], [bit(skin)]);
  probe('head: past the skin of a wall', ['head'], [bit([skin[0] + 0.25, skin[1], skin[2]])]);
  const high = first((w) => { const p = [w[0] + 0.5, w[3] + 3.4, w[2] + 0.5]; return roomy(w) && open(w[0], Math.floor(p[1]), w[2]) && only(p, 0) && p; });
  probe('free: over the headroom', [], [bit(high)]);
  const seam = first((w) => { const p = [w[0] + 0.5, w[3] + 0.015, w[2] + 0.5]; return roomy(w) && K.why(...p) === 0 && K.why(p[0], p[1] + 0.01, p[2]) === 0 && p; });
  probe('free: a seam in the floor', [], [bit(seam, 0.004)]);
  probe('free: inside the rock', [], [bit([P.ext[0] - 4.5, 12.5, P.ext[1] - 4.5])]);

  // ---- each kept shape at a point only it holds
  const SPOTS = [[0.5, 0.5, 0.5], [0.5, 0.2, 0.5], [0.25, 0.6, 0.5], [0.5, 0.6, 0.25], [0.75, 0.4, 0.75], [0.1, 0.5, 0.5], [0.9, 0.5, 0.5], [0.5, 0.5, 0.1], [0.5, 0.5, 0.9]];
  const inShape = (w) => {
    for (const [i, L] of K.S) {
      if ((K.F[i] & 3) || !L.some((s) => s.w === w)) continue;
      const x = Math.floor(i / H / K.nz) + K.x0, z = Math.floor(i / H) % K.nz + K.z0, y = i % H;
      for (const [a, b, c] of SPOTS) if (only([x + a, y + b, z + c], w)) return [x + a, y + b, z + c];
    }
    return null;
  };
  for (const k of ['body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque', 'way']) { const p = inShape(W[k]); if (p) probe(k, [k], [bit(p)]); else lost(k, [k]); }
  const part = D.keep.devices.find((q) => q.live && q.cells.length).cells[0];
  probe('part', ['part'], [bit(part.map((v) => v + 0.5))]);
  for (const [k, name] of [['bay', 'free: a bay whose kind is not stamped yet, but told'], ['pipe', 'free: inside another pipe, but told']]) {
    const p = inShape(W[k]);
    if (p && !probe(name, [], [bit(p)]).told.includes(k)) out[name].got = ['not told'];
  }
  // a device hung in the column's well is round: 3.3 m from its axis is its own, 3.55 m (within the box it books) is not
  const hung = D.keep.devices.find((q) => ROUND[q.kind] && q.fp);
  if (hung) {
    const b = hung.fp, n = K.names.indexOf(hung.id), c = [(b[0] + b[3] + 1) / 2, (b[1] + b[4] + 1) / 2, (b[2] + b[5] + 1) / 2];
    const its = (r) => {
      const p = [c[0] + r * Math.SQRT1_2, c[1], c[2] + r * Math.SQRT1_2], L = K.S.get(K.idx(...p.map(Math.floor))) || [];
      return L.some((s) => s.c && s.n === n && (p[0] - s.c[0]) ** 2 + (p[2] - s.c[1]) ** 2 < s.r2);
    };
    out['a device in the well is round'] = { want: [true, false], got: [its(3.3), its(3.55)], n: 1 };
  }
  // the capsules' line: the car's swell at 0.95 m from its middle, nothing at 1.5 m (looked for over open headroom)
  let near = null, clear = null;
  for (const r of P.runs) {
    const Q = r.type === 'trachea' ? M.conduits.densePath(r.pts) : { n: 0 };
    for (let i = 0; i < Q.n && !(near && clear); i++) {
      const [x, y, z] = Q.pts.slice(i * 3, i * 3 + 3);
      if (!near && only([x, y + 0.95, z], W.run)) near = [x, y + 0.95, z];
      if (!clear && open(Math.floor(x), Math.floor(y + 1.5), Math.floor(z)) && only([x, y + 1.5, z], 0)) clear = [x, y + 1.5, z];
    }
  }
  if (near) probe('run: 0.95 m from a capsule line', ['run'], [bit(near)]);
  if (clear) probe('free: 1.5 m from a capsule line', [], [bit(clear)]);

  // a rail: a little inside what hangs from it (beside, under, over), and a little outside
  const IN = { beside: [0.45, -1], under: [0, -2.05], over: [0, 0.4] }, OUT = { beside: [0.57, -1], under: [0, -2.25], over: [0, 0.55] }, seen = {};
  for (const w of K.lines) for (let i = 1; w.m === 'rack' && i < w.L.length; i++) {
    const a = w.L[i - 1], b = w.L[i], dx = b[0] - a[0], dz = b[2] - a[2], l = Math.hypot(dx, dz); if (l < 0.05) continue;
    const at = ([u, y]) => [(a[0] + b[0]) / 2 - dz / l * u, (a[1] + b[1]) / 2 + y, (a[2] + b[2]) / 2 + dx / l * u];
    for (const k in IN) if (!seen[k]) { const p = at(IN[k]), q = at(OUT[k]); if (only(p, W.way) && only(q, 0) && open(...q.map(Math.floor))) seen[k] = [p, q]; }
  }
  for (const k in IN) if (seen[k]) { probe(`way: just inside, ${k}`, ['way'], [bit(seen[k][0])]); probe(`free: just outside a rack's room, ${k}`, [], [bit(seen[k][1])]); } else if (k !== 'over') lost(`way: just inside, ${k}`, ['way']);
  const ring = rail([[-28, 0, -28, 28], [28, 0, -28, 28], [28, 0, 28, 28], [-28, 0, 28, 28]], true), from = ring.map((q) => Math.hypot(q[0], q[2])), last = ring[ring.length - 1];
  out['a ring is round and comes back to where it starts'] = { want: [175.93, 28, 28, true], got: [+last[3].toFixed(2), +Math.min(...from).toFixed(3), +Math.max(...from).toFixed(3), Math.hypot(last[0] - ring[0][0], last[2] - ring[0][2]) < 1e-6], n: 1 };
  const two = rail([[0, 0, 0, 0], [10, 0, 0, 6], [10, 0, 4, 2], [20, 0, 4, 0]], false), has = (x, z) => two.some((q) => Math.hypot(q[0] - x, q[2] - z) < 1e-6);
  out['two arcs share a side too short for both'] = { want: [22.28, true, true, true], got: [+two[two.length - 1][3].toFixed(2), has(7, 0), has(10, 3), has(11, 4)], n: 1 };
  out['a way in the rock is let be'] = { want: [[0, 2], [5, 6], [9, 10]], got: bare([[2, 5], [6, 9]], 0, 10), n: 1 };
  // (a slant one, up to the right: under its line at the near end, not under it at the far one)
  const slant = { h: [0, 10, 0], d: [2, 1, 0], r2: 0.5 ** 2, under: 2.15, over: 0.45 };
  out['a slant way'] = { want: [true, false, true, false], got: [hangs(slant, 0.2, 8, 0), hangs(slant, 1.8, 8, 0), hangs(slant, 1.8, 11.2, 0.3), hangs(slant, 1, 10, 0.6)], n: 1 };

  // ---- however the place is carried
  const group = new THREE.Group(), child = bit([0, 0, 0]), at = (p) => new THREE.Matrix4().makeTranslation(p[0], p[1], p[2]);
  group.position.set(...head); group.rotation.y = Math.PI / 2; group.matrixAutoUpdate = false; group.updateMatrix(); group.add(child);
  probe('head: in a placed and turned group', ['head'], [child]);
  const kit = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(0.01), undefined, 2);
  kit.setMatrixAt(0, at(high)); kit.setMatrixAt(1, at(head));
  probe('head: the second copy of a kit', ['head'], [kit]);
  const one = kit.clone(); one.count = 1;
  probe('free: a copy past the count', [], [one]);
  const tall = new THREE.BufferGeometry(), y1 = P.byDeck[1].y0 - 1.5;
  tall.setAttribute('position', new THREE.Float32BufferAttribute([head[0] - 0.02, y1 - 9, head[2], head[0] + 0.02, y1 - 9, head[2], head[0], y1 + 40, head[2]], 3));
  probe('head: one long face through it', ['head'], [new THREE.Mesh(tall)]);

  // ---- see-through air: let through the headroom and before a console, by its flag or its name; never inside a device
  const air = bit(head), reach = inShape(W.reach); air.userData.air = true;
  probe('free: air in the headroom', [], [air]);
  if (seen.beside) probe('free: a beam of light the racks go through', [], [bit(seen.beside[0], 0.01, 'throat_d2:beam')]);
  if (reach) probe('free: air before a console', [], [bit(reach, 0.01, 'recovery:mist')]);
  const haze = intrusions(K, [bit(inShape(W.device) || inShape(W.body), 0.01, 'sanguine:haze')], {});
  out['air in a device'] = { want: ['refused'], got: haze.total > 0 ? ['refused'] : [], n: haze.total };

  // ---- a hand's breadth of a thing before a plate, over the heads: seen for what it is; the same as air, or beside the look: let be
  const along = (l) => l.a.map((v, i) => v + l.d[i] * 0.12), alongX = (l) => Math.abs(l.d[0]) > Math.abs(l.d[2]), beside = (l, p, by, up) => [p[0] + (alongX(l) ? 0 : by), p[1] + up, p[2] + (alongX(l) ? by : 0)];
  const look = K.looks.find((l) => Math.hypot(...l.d) > 4 && [[0, 0], [0.18, 0.06], [-0.06, 0.06], [0.18, -0.06], [-0.06, -0.06]].every(([by, up]) => K.why(...beside(l, along(l), by, up)) === 0));
  if (look) {
    const sheet = (by, name) => {
      const g = new THREE.PlaneGeometry(0.1, 0.1), m = new THREE.Mesh(g);
      if (alongX(look)) g.rotateY(Math.PI / 2);
      g.translate(...beside(look, along(look), by, 0)); m.name = name;
      return m;
    };
    probe('sight', ['sight'], [sheet(0, 'a rib')]);
    probe('free: air before a plate', [], [sheet(0, 'recovery:mist')]);
    probe('free: beside the look at a plate', [], [sheet(0.12, 'a rib')]);
  } else lost('sight', ['sight']);

  // ---- the watch over the light: a jump in sight and three turns a second are caught, a jump behind a wall and a slow breath let be
  const watch = (f, shown = () => true) => {
    const u = { value: 0 }, w = new Watched('a lamp', u);
    for (let i = 0; i < 360; i++) { u.value = f(i / 60); w.see(i / 60, false, shown(i / 60)); }
    const r = w.told();
    return [...(r.most > 0.25 ? ['a step'] : []), ...(r.hz > 2 ? ['a flicker'] : [])];
  };
  const jump = (t) => (t < 3 ? 0 : 0.9), swing = (hz) => (t) => 0.5 + 0.1 * Math.sin(t * 2 * Math.PI * hz);
  out['light: a jump in sight'] = { want: ['a step'], got: watch(jump), n: 1 };
  out['free: a jump out of sight'] = { want: [], got: watch(jump, (t) => t < 2 || t > 4), n: 1 };
  out['light: three turns a second'] = { want: ['a flicker'], got: watch(swing(3)), n: 1 };
  out['free: a turn in two seconds'] = { want: [], got: watch(swing(0.5)), n: 1 };

  // ---- the plan's own coordinates and back
  const q = D.keep.devices[0], l = K.local([q.a[0] + 0.5, q.a[1], q.a[2] + 0.5]);
  out.frame = { want: q.local.map((v, i) => (i === 1 ? v : v + 0.5)), got: l.map((v) => +v.toFixed(3)), n: 1 };
  out.places = K.count;
  return out;
}

// ------------------------------------------------------------------------------------------------- run by hand or by the suite
const USAGE = 'usage: node hollow_halls_judge.mjs --data <dir>[,<dir>] [--web web] [--report] [--halls a,b] [--do keep,slices,frame,free,junk,light] [--low] [--samples n]\n' +
  '                                   [--self-test] [--only-self] [--light-only]';
async function main() {
  const dirs = String(arg('data', '')).split(',').filter(Boolean), web = path.resolve(arg('web', path.join(HERE, '..', 'web')));
  if (!dirs.length) { console.error(USAGE); return 2; }
  const S = stage(web), out = { plans: [] };
  try {
    const M = await modules(S), which = new Set(String(arg('do', 'keep,slices,frame,free')).split(','));
    // (without a halls.js the hub's other parts are held to the broken plans and the light rule)
    const none = M.halls ? undefined : class { constructor() { this.group = new M.THREE.Group(); } update() {} buildNow() {} dispose() {} };
    out.halls = !!M.halls;
    for (const [i, d] of dirs.entries()) {
      const D = load(d), o = { do: which, halls: arg('halls') ? new Set(arg('halls').split(',')) : null, samples: +arg('samples', 3), low: flag('low') };
      if (flag('self-test')) out.self = [...(out.self || []), { plan: `${D.meta.size} rot ${D.meta.hive.rot}`, cases: selfTest(M, D) }];
      if (flag('only-self')) continue;
      if (!flag('light-only')) out.plans.push(await judge(M, D, o));
      if (i > 0) continue;
      if (which.has('junk')) out.junk = await junk(M, D, { ...o, cls: none });
      if (which.has('light')) {
        const said = [];
        out.light = await hearing(said, () => { try { return lightRule(M, D, { ...o, cls: none }); } catch (e) { return { err: String(e.stack || e).slice(0, 900) }; } });
        out.light.warns = said;
      }
    }
  } finally { S.done(); }
  if (flag('report')) return report(out);
  console.log(JSON.stringify(out));
  return 0;
}

// ---- told in words: 0 when nothing is refused
function report(out) {
  const say = (t) => console.log('   ' + t), sum = (o) => Object.values(o).reduce((p, q) => p + q, 0), J = JSON.stringify;
  const few = (o, n) => { const L = Object.entries(o).sort((a, b) => b[1] - a[1]); return L.slice(0, n).map(([k, v]) => `${k} ${v}`).join(', ') + (L.length > n ? ` and ${L.length - n} more` : ''); };
  let bad = 0;
  const said = (L) => { for (const w of L || []) { bad++; say('said: ' + w.split('\n')[0]); } };
  if (!out.halls) console.log('(no web/js/hollow/halls.js in this checkout)');
  for (const p of out.plans) {
    console.log(`== ${p.plan}: kept places ${J(p.keep)}`);
    const r = p.rails, by = (o) => Object.entries(o).map(([m, n]) => `${n} ${m}`).join(', ');
    say(`rails: ${by(r.judged)}, ${r.metres} m (${r.from})${Object.keys(r.not).length ? '; not judged, their room is not laid down: ' + by(r.not) : ''}`);
    for (const t of r.off) { bad++; say('RAIL ' + t); }
    if (p.none) say('no part to judge');
    if (p.build) {
      say(`${p.build.meshes} meshes built in ${p.build.ms} ms; vertices a deck ${J(p.build.perDeck)} (at most ${p.busiest.limit.verts})`);
      for (const [h, v] of Object.entries(p.build.halls).sort((a, b) => b[1].tris - a[1].tris)) {
        say(`  ${h.padEnd(18)} ${String(v.draws).padStart(3)} draws  ${String(v.tris).padStart(7)} tris  ${String(v.verts).padStart(6)} vertices`);
      }
      say(`the busiest view: ${J(p.busiest)}`);
    }
    if (p.programs) say(`programs: ${p.programs.all} of ${p.programs.limit}, ${p.programs.fresh.length ? 'no device has: ' + p.programs.fresh.join('; ') : 'every one a device\'s'}`);
    if (p.slices) say(`build slices (ms a frame): ${J(p.slices)}${p.cold ? '; the first time, the code cold: ' + J(p.cold) : ''}`);
    if (p.frame) say(`a frame standing still: ${J(p.frame)}`);
    if (p.mood) say(`a frame of the mood standing still: ${J(p.mood)}`);
    if (p.free) say(`freed: ${J(p.free)}`);
    if (p.intrusions) bad += told(p.intrusions, say, few, sum);
    said(p.warns); said(p.errors);
  }
  for (const s of out.self || []) for (const [k, c] of Object.entries(s.cases)) {
    if (k === 'places' || J(c.want) === J(c.got)) continue;
    bad++; say(`SELF ${s.plan} ${k}: wanted ${c.want}, got ${c.got}`);
  }
  for (const [k, r] of Object.entries(out.junk || {})) {
    const no = r.threw || r.nan || r.warns.length;
    if (no) bad++;
    say(`junk, ${k}: ${no ? 'BAD ' + J(r).slice(0, 500) : 'quiet, ' + r.meshes + ' meshes'}`);
  }
  if (out.light) {
    const l = out.light, one = (w) => `${w.id} ${w.most}${w.at === undefined ? '' : ` (part ${w.part}, ${w.at} s)`} ${w.hz}Hz`;
    if (l.err) { bad++; say('the light rule: ' + l.err); } else {
      say(`the light rule, ${l.metres} m on foot through ${l.halls} halls in ${l.seconds} s: ${l.watched.filter((w) => w.most > 0 || w.hz > 0).map(one).join(', ') || 'nothing moves'}`);
    }
    said(l.warns);
  }
  return bad ? 1 : 0;
}
function told(I, say, few, sum) {
  say(`${I.total ? 'REFUSED' : 'clear'}: ${I.total} of ${I.verts} vertices and ${I.faces} faces in a kept place${I.junk ? ', ' + I.junk + ' vertices are no numbers' : ''} (${I.ms} ms)`);
  for (const [h, v] of Object.entries(I.hits).sort((a, b) => sum(b[1]) - sum(a[1]))) for (const w in v) {
    const g = I.by[h][w];
    say(`  ${h}, ${w}: ${v[w]}${Object.keys(g.of).length ? ' - of ' + few(g.of, 6) : ''}`);
    for (const m in g.mesh) {
      const S = I.samples.filter((q) => q.hall === h && q.why === w && q.mesh === m);
      say(`      ${m} ${g.mesh[m]}: ${S.map((q) => `${q.how} ${JSON.stringify(q.at)}${q.of ? ' in ' + q.of : ''}`).join('; ')}`);
    }
  }
  if (Object.keys(I.told).length) say(`(told, no fault: bay = where a planned device will stand, its kind not stamped yet; pipe = inside a pipe: ${JSON.stringify(I.told)})`);
  return I.total + I.junk;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) process.exitCode = await main();

export { modules, letIn };

"""The factory's device renderer in the browser (web/js/hollow/devices.js, the renderer manager v2: CLIENT 3, 11.1) run
in Node.js on the browser's own code, with a counting three (every THREE object the device code makes is counted) and
counting typed arrays installed before anything is imported, a stand-in world, stand-in people (a skeleton of joints like
person.js's) and a fake clock - on v1's 14 kinds, the factory's 33 as the deck aggregators list them (a stub,
kinds_common.stubKind, until a kind's package draws it) and synthetic kinds (a batched far kind with beacons, a lamp, a
sound and onFx; a landmark; a carried kind):

  1. registry sync: every hdev_ block of the registry has a kind; every holding kind's pose is in HOLD_KINDS and its
     seats as many as the server's slots; every kind has its v2 fields and a budget inside its class (CLIENT 0.4); every
     published st key has a reader and every key read is published (KindSpec's st, the generic keys); every SOUNDING key
     is a kind; the client half of the word scans over the renderer's own files;
  3. every kind: built occupied, empty, broken, growing (gr 0.5), dormant, faulty, failing (pw 0.1), near, far and in
     the beacon tier without an error; draws and triangles near and far within its budget (a batched kind's own draws, its
     static body the batch's), the far model's triangles at most 40 % of the near ones, its static vertices within its
     class; frame() at most 0.05 ms a device (the middle of 600 frames, all kinds; on a busy machine
     what a fixed piece of work of 0.05 ms takes there);
  4. no allocation: 600 frames with every kind built, power and states flipping every 90 frames and people moving: no
     THREE object and no typed array made, and the JS heap's new space growing at most HEAP_KIND bytes a frame for each kind;
  5. the light rule: every watched glow (uI, uGlowI, uInner, additive instance colours, the batches' glow columns, the
     six lamps, the impostor beacons) changes at most 0.25 a frame through four rounds of power, state and Looks flips -
     the kinds on a grid by their widths;
  6. tiers at each kind's radii with 2 m of hysteresis, beacons only toward and in the beacon tier, the fallback LOD step
     (lodScale) shrinking the hero kinds' radii while frames are slow and growing them back;
  7. building: 47 kinds x 4 devices appearing at once - at most 6 builds a frame and at least one, the nearest first, a
     cold kind only as a frame's first build, a merge ahead of need on fast frames, all built within 40 frames; and
     where every merge costs 2.5 ms of the clock, never two merges in one frame;
  8. batches: 30 berths and 14 rest niches - one InstancedMesh per material per part per deck, every device's row its own
     through random adds and removes, growth doubling once; a lone device draws itself;
 12. effects and sound: every hollow_* effect and junk ones through onFx without an error (a kind's kick within the light
     rule); the nearest three sounding devices and up to two landmarks; walking away stops and lets go of every node;
  + picking (CLIENT 3.12): the dynamo 3 m up on its axle found by the player's own ray (player.js's _target) at every facing,
    the distance along it to its pick box; nothing past the reach, beside it or for no ray;
  + N-5b: every holding v1 kind at every facing with the tile g the server makes for it on real blueprints (both
    generators' devices through Devices.make: the dynamo's walkers on the blueprint's own cells) drawn where it is without
    it, its seats the server's body frames; and through the hub, as the game makes it, the crowd's stand-in of every slot
    drawn there, with the tile the server sends today (no g) and with its g - and, in a device broken or growing back
    (frozen), drawn while her slot is occupied and no longer; the KIND v2 contract on the synthetic kinds - variant
    (geometry, batch and warm-up per kind:variant), origin (off to the model's side: on its tile's g.ax at every facing, alone
    and in its batch's row, which goes with the device when a push moves or turns it), atOf, sig (the hub signals), hx,
    sound.fn;
  + the residues: the Hush Cradle open (one membrane, the canopy over the head end only, its rim above her, the sides open
    between the rails and the rim) - audit A3; the Memory Loom's halo clear of the head and the hair of women 1.50-1.92 m,
    head upright or tilted, following it;
  + a third run beside the two ('people'): the residues against person.js's HumanModel posed by poses.js, as
    test_hollow_people.py poses it - the Memory Loom with women of 1.50-1.92 m put into looms already built (nothing of
    it in her head, entering or settled), and the same through the game's own path (entities.js between two snapshots, the
    hub's tile pushes: on her way in from either stand cell, seated, let go, the next one put into the same chair); the Hush
    Cradle with women of 1.50-1.92 m laid in it (the bed under her at rest and while she is laid on it, the canopy's rim
    0.2 m over her, nothing of her through it).

    python tests/test_hollow_factory_client.py [--kind <key>[,<key>]]      (these kinds alone: sections 1, 3-7 and 12)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


COUNTED_THREE = r"""
import * as T from '%s';
export * from '%s';
export const COUNT = { n: 0, by: {} };
const wrap = (Base, name) => class extends Base { constructor(...a) { super(...a); COUNT.n++; COUNT.by[name] = (COUNT.by[name] || 0) + 1; } };
export const Vector2 = wrap(T.Vector2, 'Vector2'), Vector3 = wrap(T.Vector3, 'Vector3'), Vector4 = wrap(T.Vector4, 'Vector4'), Matrix3 = wrap(T.Matrix3, 'Matrix3'), Matrix4 = wrap(T.Matrix4, 'Matrix4');
export const Quaternion = wrap(T.Quaternion, 'Quaternion'), Euler = wrap(T.Euler, 'Euler'), Color = wrap(T.Color, 'Color'), Box3 = wrap(T.Box3, 'Box3'), Sphere = wrap(T.Sphere, 'Sphere');
export const Object3D = wrap(T.Object3D, 'Object3D'), Group = wrap(T.Group, 'Group'), Mesh = wrap(T.Mesh, 'Mesh'), InstancedMesh = wrap(T.InstancedMesh, 'InstancedMesh'), Points = wrap(T.Points, 'Points');
export const BufferGeometry = wrap(T.BufferGeometry, 'BufferGeometry'), BufferAttribute = wrap(T.BufferAttribute, 'BufferAttribute'), Float32BufferAttribute = wrap(T.Float32BufferAttribute, 'Float32BufferAttribute');
export const InstancedBufferAttribute = wrap(T.InstancedBufferAttribute, 'InstancedBufferAttribute'), ShaderMaterial = wrap(T.ShaderMaterial, 'ShaderMaterial');
"""

# the synthetic kinds (their own modules, added to the deck aggregators as WP-31 will add the real ones)
SYNTH_KINDS = r"""
import * as THREE from 'three';
import { box, cyl, tube, torus } from './biomech.js';
import { glowTo, pulsePhase, rowSeats, stubKind } from './kinds_common.js';
// a batched far kind: a body of chitin, bone and a glow seam; a lamp, beacons, a sound and an effect of its own; a geometry
// variant from its tile's g.seg (CLIENT 3.1: the palate's segments) - the arch of a 'seg2' stands higher
export const batchy = {
  tier: 'standard', batch: true, far: true, at: [0, 0.8, 0],
  seats: rowSeats(2, 0.8, 0.46, 0), pose: 'frame', reads: ['on', 'lvl'], demo: { st: { on: 1, lvl: 0.5 }, occ: 2 },
  beacons: [[0, 1.2, 0, 0.8, 'glow'], [0.4, 0.5, 0, 0.5, '#ff8040', (d) => 0.5 * d.glowK]],
  sound: { r: 16 }, budget: { draws: 4, drawsFar: 2, tris: 6000 },
  variant(dev) { const s = dev.g && dev.g.seg; return s ? 'seg' + s : ''; },
  parts(q, variant) {
    const far = q < 1, chitin = [], bone = [], glow = [], top = variant === 'seg2' ? 1.6 : 1.2;
    chitin.push(cyl(0.5, 0.55, 0.3, 16, [0, 0.15, 0]));
    bone.push(tube([[-0.5, 0.3, 0], [0, top, 0], [0.5, 0.3, 0]], 0.05, 0.04, { radial: 8 }));
    if (!far) glow.push(torus(0.45, 0.01, [0, 0.31, 0], [Math.PI / 2, 0, 0], 4, 24));
    return { base: { chitin, bone, glow } };
  },
  build(D, dev, v) {
    v.lamp = D._mesh(D.S.g.quad, D.S.m.glowSoft, v.lampDv = { uColor: dev.u.uGlowC, uI: 0 }, v.grp);
    v.lamp.position.set(0, 1.25, 0);
    v.lampOn = 1;
  },
  frame(D, dev, v, f) {
    dev.ph = pulsePhase(dev, 0.4 + dev.sm.kick, f.dt);
    dev.sm.kick = Math.max(0, dev.sm.kick - f.dt);
    v.lampDv.uI = glowTo(v.lampDv.uI, (0.5 + 0.4 * dev.sm.kick) * dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph)));
  },
  lamp(D, dev, out) { D._toWorld(dev, D._v[11].set(0, 1.25, 0)); out.x = D._v[11].x; out.y = D._v[11].y; out.z = D._v[11].z; out.want = 0.8 * dev.glowK; out.col = null; },
  onFx(D, dev, v, m) { if (m.kind === 'hollow_synth') dev.sm.kick = 1; },
};
export function batchySound(D, d, au, k) {
  if (!d.snd) { const g = au.ctx.createGain(), o = au.ctx.createOscillator(); o.connect(g); g.connect(au.master); o.start(); d.snd = { gain: g, nodes: [o, g] }; }
  d.snd.gain.gain.setTargetAtTime(0.01 * k, au.ctx.currentTime, 0.2);
}
// a hero kind whose sound is a landmark (heard past the nearest three); its middle from its tile's g.h when it has one (atOf,
// world: the censer's swing, the carillon's ring), and the hub signals when its g asks (sig: the Lung's and the Heart's)
export const landmark = Object.assign(stubKind('landmark', { shape: 'cube', tier: 'hero', slots: 0 }), { stub: false, sound: { r: 60, landmark: true },
  atOf(dev, out) { const h = dev.g && dev.g.h; if (Array.isArray(h)) out.set(dev.pos[0] + 0.5 + h[0], dev.pos[1] + h[1], dev.pos[2] + 0.5 + h[2]); },
  sig(D, dev, out) { const g = dev.g; if (g && g.sig) { out.breath = 0.9; out.beat = 0.3; } } });
// a kind whose lamp hangs where its tile's g.h says (layoutOf: its pick box, its beacons and its service point there); its own
// fields for a tile without one, and for a layoutOf that throws or gives another form
export const fitted = Object.assign(stubKind('fitted', { shape: 'cube', tier: 'standard', slots: 1, pose: 'frame' }), { stub: false,
  pick: [[-0.5, 0, -0.5, 0.5, 1, 0.5]], beacons: [[0, 1.2, 0, 0.8, 'glow']], service: { _: ['tend', [0, 1, -0.5], null] },
  onFx(D, dev, v, m) { dev.heard = (dev.heard || 0) + 1; },
  layoutOf(dev, at) {
    const g = dev.g;
    if (g.bad === 'throws') return g.none.x;
    if (g.bad) return { pick: [[0, 1]], beacons: 'x', service: [] };
    if (!Array.isArray(g.h)) return null;
    const h = at(g.h);
    return { pick: [[h[0] - 0.4, h[1] - 0.4, h[2] - 0.4, h[0] + 0.4, h[1] + 0.4, h[2] + 0.4]], beacons: [[h[0], h[1], h[2], 1, '#40c0ff'], [h[0], h[1] - 1, h[2], 0.5, 'glow']],
      service: { _: ['vent', h, null] } };
  } });
// a carried kind: its slot moves round a ring (slotFrame), its live occupant placed by it; per-slot extras for her pose (hx:
// where she is round the ring, u 0..1, and her station); its sound the batched kind's (sound.fn)
export const carrier = Object.assign(stubKind('carrier', { shape: 'carpet', tier: 'standard', slots: 2, pose: 'wheel' }), { stub: false, carried: true,
  sound: { r: 16, fn: 'batchy' },
  slotFrame(D, dev, s, out) {
    const a = D.time * 0.5 + s * Math.PI;
    D._toWorld(dev, out.p.set(Math.sin(a) * 1.2, 0.06, -Math.cos(a) * 1.2));
    out.yaw = dev.yaw + Math.PI - a;
  },
  hx(D, dev, v, s, out) { out.u = (D.time * 0.08 + s * 0.5) % 1; out.st = s + 1; } });
"""

# the 33 new kinds as WP-31 will stub them (Appendix B: the anchor shape, its deck aggregator; CLIENT 6.0: tier, slots)
NEW_KINDS = [
    ("carousel", "cube", "fold", "hero", 6), ("tally", "cube", "fold", "fixture", 0), ("shelfward", "carpet", "fold", "row", 10),
    ("censer", "cube", "fold", "fixture", 0), ("carillon", "cube", "fold", "fixture", 0), ("lavage", "carpet", "fold", "hero", 4),
    ("drover", "cube", "fold", "hero", 6), ("consoler", "stool", "fold", "standard", 1), ("mimic", "stool", "fold", "standard", 1),
    ("lexicon", "chair", "fold", "standard", 1), ("ignition", "stool", "fold", "hero", 4), ("lung", "chair", "fold", "hero", 6),
    ("orrery", "carpet", "works", "standard", 1), ("spinneret", "carpet", "works", "standard", 1), ("thorn", "chair", "works", "standard", 1),
    ("bellows", "carpet", "works", "row", 1), ("bloom", "carpet", "works", "standard", 1), ("orchard", "chair", "works", "hero", 6),
    ("arbour", "carpet", "works", "standard", 2), ("inmost", "cube", "works", "hero", 1), ("lattice", "chair", "works", "hero", 6),
    ("murmur", "stool", "works", "standard", 1), ("galvanic", "stool", "engine", "hero", 8), ("stepmill", "cube", "engine", "hero", 6),
    ("galley", "stool", "engine", "hero", 8), ("yoke", "cube", "engine", "hero", 2), ("palate", "chair", "engine", "standard", 1),
    ("somnarium", "carpet", "engine", "row", 4), ("mindseye", "chair", "engine", "standard", 1), ("mirrorhands", "stool", "engine", "standard", 1),
    ("throatway", "carpet", "every", "standard", 1), ("vigil", "carpet", "every", "row", 1), ("ganglion", "stool", "every", "standard", 1),
]
SYNTH = [("batchy", "carpet"), ("landmark", "cube"), ("carrier", "carpet"), ("fitted", "cube")]
# keys a server kind may publish that no client draws (none among the 14 today)
SERVER_ONLY = {}

RUN_JS = r"""
// two runs of this script side by side: 'all' (the counting three and typed arrays: every section) and 'heap' (the plain
// three and typed arrays, the steady scene alone: the heap and the time a frame measured on the code as it ships - the
// counting subclasses make the code that touches them slower and its numbers boxier)
const MODE = process.argv[3] || 'all';
// ---- counting typed arrays, installed before anything is imported
const TA = { n: 0 };
if (MODE === 'all') for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Uint8ClampedArray', 'Int16Array', 'Int8Array']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
// ---- a fake clock (performance.now, timers)
const CLK = new Float64Array(1);   // (the time, in a typed array: a module-level number would be a heap number every tick)
const realNow = performance.now.bind(performance);
Object.defineProperty(globalThis, 'performance', { value: { now: () => CLK[0] * 1000 }, configurable: true, writable: true });
const timers = [];
let tid = 1;
globalThis.setTimeout = (fn, ms) => { const id = tid++; timers.push({ id, at: CLK[0] + (ms || 0) / 1000, fn }); return id; };
globalThis.clearTimeout = (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); };
const advance = (s) => {
  const end = CLK[0] + s;
  for (;;) {
    let bi = -1;
    for (let i = 0; i < timers.length; i++) if (timers[i].at <= end && (bi < 0 || timers[i].at < timers[bi].at)) bi = i;
    if (bi < 0) break;
    const t = timers[bi]; timers.splice(bi, 1); CLK[0] = t.at; t.fn();
  }
  CLK[0] = end;
};
const fs = await import('node:fs');
const v8 = await import('node:v8');
const ROOTDIR = process.argv[2];
const THREE = await import(ROOTDIR + (MODE === 'all' ? '/three_counted.mjs' : '/three_plain.mjs'));
const JS = ROOTDIR + (MODE === 'all' ? '/js' : '/jsp');
const DV = await import(JS + '/hollow/devices.js');
const PO = await import(JS + '/hollow/poses_all.js');
const { DeviceVisuals, DEVICE_KINDS, kindMeta, kindDef, soundKinds, fxPlaces, cradleBedTop, cradleCanopy } = DV;
const DATA = JSON.parse(fs.readFileSync(new URL(ROOTDIR + '/data.json'), 'utf8'));
const reg = { blocks: DATA.blocks };
const out = {};
const G = (fn) => { try { return fn(); } catch (e) { return { err: String(e.stack || e).slice(0, 1500) }; } };
const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
// ---- a stand-in world (as world.js keeps it: chunks by 'cx,cz' with their ids, meta, tiles and light - sky << 4 | block -
// and a lightAt that makes a key string and an array every call, as world.lightAt does: a renderer calling it in a frame
// shows in the heap)
const H = 128;
const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
function makeWorld() {
  const chunks = new Map();
  const w = {
    chunks, listeners: [],
    chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
    ensure(x, z) {
      const k = (x >> 4) + ',' + (z >> 4);
      if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {},
        light: new Uint8Array(16 * 16 * H).fill((LIGHT[0] << 4) | LIGHT[1]) });
      return chunks.get(k);
    },
    get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt(x, y, z) {
      x = Math.floor(x); y = Math.floor(y); z = Math.floor(z);
      if (y >= H) return [15, 0];
      if (y < 0) return [0, 0];
      const c = chunks.get((x >> 4) + ',' + (z >> 4));
      if (!c || !c.light) return [15, 0];
      const v = c.light[idx(x, y, z)];
      return [v >> 4, v & 15];
    },
    put(x, y, z, id, meta = 0, tile = null) { const c = w.ensure(x, z), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; return c; },
    set(x, y, z, id, meta = 0, tile = null) {
      const c = w.ensure(x, z), i = idx(x, y, z), old = c.ids[i];
      c.ids[i] = id; c.meta[i] = meta;
      if (tile) c.tiles[String(i)] = tile; else if (old !== id) delete c.tiles[String(i)];
      for (const fn of w.listeners) fn(x, y, z, id, meta, old);
    },
  };
  return w;
}
const LIGHT = [3, 10];
function makeGame() {
  const handlers = {};
  return { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world: makeWorld(), reg, entities: { map: new Map() },
    admin: { cut: Infinity, cutAt() { return this.cut; } }, ui: { find: () => null }, player: { pos: [0, 40, 0], dead: false }, link: { send() {} }, audio: null,
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; } };
}
// a person's skeleton as person.js builds it (skin pixels under a scaled root): what the attachments read
function personModel(h = 1.7) {
  const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, armW: 3, armD: 4, upperArm: 6, lowerArm: 6, legW: 4, shinW: 3.6, shinD: 3.6,
    thighLen: 6, shinLen: 6, legX: 2.2, head: 8, legLen: 12, total: 32 };
  const s = h / B.total;
  const group = new THREE.Group();
  const J = (name, parent, x = 0, y = 0, z = 0) => { const o = new THREE.Object3D(); o.name = name; o.position.set(x, y, z); parent.add(o); return o; };
  const root = J('root', group); root.scale.setScalar(s);
  const j = {};
  j.hips = J('hips', root, 0, B.legLen, 0); j.spine = J('spine', j.hips, 0, B.hipsH, 0); j.chest = J('chest', j.spine, 0, B.waistH, 0);
  j.neck = J('neck', j.chest, 0, B.chestH, 0); j.head = J('head', j.neck, 0, 0, 0);
  for (const side of ['L', 'R']) {
    const sx = side === 'L' ? -1 : 1;
    j['shoulder' + side] = J('sh' + side, j.chest, sx * (B.chestW / 2 + B.armW / 2), B.chestH - 1.5, 0);
    j['elbow' + side] = J('el' + side, j['shoulder' + side], 0, -(B.upperArm - 1.5), 0);
    j['hip' + side] = J('hp' + side, j.hips, sx * B.legX, 0, 0);
    j['knee' + side] = J('kn' + side, j['hip' + side], 0, -B.thighLen, 0);
  }
  return { group, root, j, B, s, dims: { H: h, s, B, legLen: B.legLen * s }, lightF: 0.1, torchF: 0, t: 0, lit: 0, setLight(f, t) { this.lightF = f; this.torchF = t; this.lit = Math.max(this.lit, f); } };
}
function addPerson(game, id, at, slot, pos, kind, h = 1.7) {
  const model = personModel(h);
  const obj = new THREE.Group();
  obj.add(model.group);
  obj.position.set(pos[0], pos[1], pos[2]);
  game.scene.add(obj);
  const e = { id, model, obj, pos, last: { name: 'Mara ' + id, hold: { k: kind, m: 'endure', at, s: slot } } };
  game.entities.map.set(id, e);
  return e;
}
const frames = (D, cam, n, dt = 1 / 60, each) => { for (let i = 0; i < n; i++) { advance(dt); D.update(dt, cam); if (each) each(i); } };
const look = (cam, p, d = [0, 1.6, 6]) => { cam.position.set(p.x + d[0], p.y + d[1], p.z + d[2]); cam.lookAt(p.x, p.y, p.z); cam.updateMatrixWorld(); };
const HANG = new Set(['cradle', 'vine']);
const yOf = (k) => (HANG.has(k) || kindMeta(k).low < -1 ? 50 : 40);
const tileFor = (kind, extra = {}) => Object.assign({ type: 'hdev', kind, dev: 'h1:' + kind + ':1', v: 1, f: 0, occ: kindMeta(kind).seats.map((_, s) => 'n_' + kind + '_' + s),
  pw: 0.9, st: (kindMeta(kind).demo || {}).st || {}, cfg: { glow: '#5dff8a' } }, extra);
// a device of a kind at (x, z), its floor and, occupied, a person at each seat (facing f 0: local = world)
function place(game, kind, x, z, opts = {}) {
  const w = game.world, y = yOf(kind);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) w.put(x + dx, 39, z + dz, idOf('hollow_deck'));
  if (HANG.has(kind)) w.put(x, y + 1, z, idOf('hollow_deck'));
  const occ = opts.empty ? [] : kindMeta(kind).seats.map((_, s) => 'n_' + kind + '_' + x + '_' + z + '_' + s);
  w.put(x, y, z, idOf('hdev_' + kind), 0, tileFor(kind, Object.assign({ occ: opts.empty ? [null] : occ }, opts.tile || {})));
  if (!opts.empty) kindMeta(kind).seats.forEach((st, s) => addPerson(game, occ[s], [x, y, z], s, [x + 0.5 + st[0], y + st[1], z + 0.5 + st[2]], kindMeta(kind).pose || kind, opts.h));
  return [x, y, z];
}
// the kinds on a grid by their widths (8 a row), from their pick boxes and seats
const footprint = (k) => {
  const M = kindMeta(k);
  let wd = 1.5, dp = 1.5;
  for (const b of M.pick) { wd = Math.max(wd, Math.abs(b[0]), Math.abs(b[3])); dp = Math.max(dp, Math.abs(b[2]), Math.abs(b[5])); }
  for (const s of M.seats) { wd = Math.max(wd, Math.abs(s[0]) + 0.6); dp = Math.max(dp, Math.abs(s[2]) + 0.6); }
  return [Math.ceil(2 * wd + 1), Math.ceil(2 * dp + 1)];
};
function gridOf(kinds, x0, z0) {
  const at = {}, PER = 8;
  let z = z0;
  for (let r = 0; r * PER < kinds.length; r++) {
    const row = kinds.slice(r * PER, r * PER + PER), deep = Math.max(...row.map((k) => footprint(k)[1]));
    let x = x0;
    for (const k of row) { const [wd] = footprint(k); at[k] = [x + Math.floor(wd / 2), z + Math.floor(deep / 2)]; x += wd; }
    z += deep;
  }
  return at;
}
// every glow the light rule watches on a built device (recursively), its batch columns and beacons
function watchOf(D, d, list) {
  const v = d.vis;
  if (v) v.grp.parent && [v.grp, v.att].forEach((root) => root.traverse((o) => {
    const dv = o.userData && o.userData.dv;
    if (dv) for (const key of ['uI', 'uGlowI', 'uInner']) if (typeof dv[key] === 'number') list.push({ name: d.kind + '.' + key, get: () => dv[key] });
    if (o.isInstancedMesh && o.instanceColor && o.material.blending === THREE.AdditiveBlending) list.push({ name: d.kind + '.instances', arr: o.instanceColor.array });
  }));
  list.push({ name: d.kind + '.batchLit', get: () => (d.bat ? d.bat.litA.array[d.brow * 4 + 3] : null) });
  list.push({ name: d.kind + '.batchGlow', get: () => (d.bat ? d.bat.glowA.array[d.brow * 4 + 3] : null) });
  for (let b = 0; b < d.bk.length; b++) list.push({ name: d.kind + '.beacon', get: () => d.bk[b] });
}
function watcher(D, U) {
  const list = [];
  for (const d of D.devs.values()) watchOf(D, d, list);
  for (let i = 0; i < 6; i++) list.push({ name: 'lamp' + i, get: () => U.uLamps.value[i].w });
  const prev = list.map((w) => (w.arr ? Float32Array.from(w.arr) : w.get()));
  let maxD = 0, worst = '';
  return {
    list,
    sample() {
      for (let i = 0; i < list.length; i++) {
        const w = list[i];
        if (w.arr) { for (let k = 0; k < w.arr.length; k++) { const dd = Math.abs(w.arr[k] - prev[i][k]); if (dd > maxD) { maxD = dd; worst = w.name; } } prev[i].set(w.arr); }
        else { const v = w.get(); if (v !== null && prev[i] !== null) { const dd = Math.abs(v - prev[i]); if (dd > maxD) { maxD = dd; worst = w.name; } } prev[i] = v; }
      }
    },
    result: () => ({ maxDelta: +maxD.toFixed(4), worst, watched: list.length }),
  };
}

// (--kind: the named kinds alone, the synthetic ones with them for the harness's own checks; the sections about one fixed
// machine - the batches, the cradle, the halo, N-5b, the KIND contract - are then left out)
const ONLY = DATA.only && DATA.only.length ? DATA.only : null;
const ALL = DEVICE_KINDS.filter((k) => !ONLY || ONLY.includes(k));
const WARM = 900;                 // frames of the steady scene before the allocation is measured (see 4)
const LIVE = Object.keys(DATA.specs).filter((k) => DATA.specs[k].live);

// ---------------------------------------------------------------------------------------------- 1. registry sync
if (MODE === 'all') out.reg = G(() => {
  const regKinds = reg.blocks.filter((b) => b && /^hdev_/.test(b.name)).map((b) => b.name.slice(5));
  const missing = regKinds.filter((k) => !DEVICE_KINDS.includes(k));
  const fields = [], poses = [], seats = [], budgets = [], reads = [], unread = [], stubsLive = [];
  for (const k of ALL) {
    const M = kindMeta(k);
    for (const f of ['tier', 'lod', 'demo', 'view', 'detail', 'cam', 'budget']) if (M[f] === undefined || M[f] === null) fields.push(k + '.' + f);
    const sp = DATA.specs[k];
    const slots = sp ? sp.slots : (DATA.newSlots[k] !== undefined ? DATA.newSlots[k] : M.seats.length);
    if (slots > 0 && M.seats.length !== slots) seats.push(k + ': ' + M.seats.length + ' seats, ' + slots + ' slots');
    if (slots > 0) {
      const ps = Array.isArray(M.pose) ? M.pose : [M.pose];
      for (const p of ps) if (!PO.HOLD_KINDS.includes(p) && !(PO.poseNames && PO.poseNames().includes(p)) && !M.stub && !DATA.synth.includes(k)) poses.push(k + ': ' + p);
      if (sp && JSON.stringify(M.pose) !== JSON.stringify(sp.pose)) poses.push(k + ': pose ' + M.pose + ' (server ' + sp.pose + ')');
    }
    const C = DATA.classes[M.tier], b = M.budget;
    if (!C || b.draws > C.draws || b.drawsFar > C.drawsFar || b.tris > C.tris) budgets.push(k + ': ' + JSON.stringify(b) + ' in ' + M.tier);
    if (sp && sp.live) {
      const pub = new Set(Object.keys(sp.st || {}));
      for (const key of M.reads) if (!pub.has(key) && !DATA.generic.includes(key)) reads.push(k + '.' + key);
      for (const key of pub) if (!M.reads.includes(key) && !DATA.generic.includes(key) && !(DATA.serverOnly[k] || []).includes(key) && !M.stub) unread.push(k + '.' + key);
      if (M.stub) stubsLive.push(k);
    }
  }
  const sounds = soundKinds().filter((k) => !DEVICE_KINDS.includes(k));
  return { kinds: ALL.length, missing, fields, poses, seats, budgets, reads, unread, stubsLive, sounds, v1: ALL.filter((k) => kindMeta(k).v1).length };
});

// ---------------------------------------------------------------------------------------------- 3. every kind
if (MODE === 'all') out.every = G(() => {
  const res = {};
  const g = makeGame(), w = g.world, D = new DeviceVisuals(g, null), cam = g.camera;
  const P = {};
  ALL.forEach((k, i) => {
    const x = 8 + (i % 10) * 400, z = 8 + Math.floor(i / 10) * 400;            // (each alone: nothing else in range)
    P[k] = place(g, k, x, z);
    if (kindMeta(k).batch) place(g, k, x + 6, z);                              // (a batched kind measured in its batch)
  });
  for (const c of w.chunks.values()) D.onChunk(c);
  const stats = (d) => D._drawStats(d);
  for (const k of ALL) {
    const M = kindMeta(k), [x, y, z] = P[k], d = D.devAt(x, y, z);
    const r = res[k] = { errors: [], budget: M.budget, cls: M.tier, stub: !!M.stub };
    // near (L0)
    look(cam, d.mid, [2.5, 0.8, 3]); frames(D, cam, 20);
    r.builtNear = !!d.vis; r.tierNear = d.tierN; r.near = stats(d);
    // static vertices: its base (and far part)
    const kg = D._kg(k), kf = D._kg(k, 0.45);
    let sv = 0, fv = 0;
    for (const m in kg.base || {}) sv += kg.base[m].attributes.position.count;
    for (const p in kf) for (const m in kf[p]) fv += kf[p][m].attributes.position.count;
    r.staticVerts = sv; r.farVerts = fv; r.far = M.far;
    // far (L1): between full and any
    const L = M.lod;
    look(cam, d.mid, [(L.full + L.any) / 2, 1, 0]); frames(D, cam, 20);
    r.tierFar = d.tierN; r.far = stats(d);
    // the beacon tier (L2)
    if (L.imp > L.any) { look(cam, d.mid, [(L.any + L.imp) / 2, 1, 0]); frames(D, cam, 40); r.tierImp = d.tierN; r.imp = { grp: d.vis ? d.vis.grp.visible : false, beacons: Array.from(d.bk).filter((b) => b > 0.01).length }; }
    // states: broken, growing, dormant, faulty, failing, empty - near again
    look(cam, d.mid, [2.5, 0.8, 3]);
    const st0 = d.st;
    for (const extra of [{ broken: 1 }, { gr: 0.5 }, { dorm: 1 }, { fault: 1 }]) { d.st = Object.assign({}, st0, extra); frames(D, cam, 12); }
    d.st = st0; d.pw = 0.1; frames(D, cam, 15); d.pw = 0.9;
    // what it hangs on her joints (cuffs, a mask, tendrils, a lens): kept as it breaks with her in it, gone once she is out
    const hung = () => { let n = 0; d.vis.att.traverseVisible((o) => { if (o.isMesh) n++; }); return n; };
    const her = [...g.entities.map.values()].filter((e) => D.devAt(...e.last.hold.at) === d);
    d.sm.gr = 1; frames(D, cam, 20); r.hung = [hung()];                       // (grown again after the states above)
    d.st = Object.assign({}, st0, { broken: 1 }); frames(D, cam, 6); r.hung.push(hung());
    for (const e of her) g.entities.map.delete(e.id);
    frames(D, cam, 3); r.hung.push(hung());
    for (const e of her) g.entities.map.set(e.id, e);
    d.st = st0; frames(D, cam, 6); r.hung.push(hung());
    d.occ = [null]; frames(D, cam, 12);
    r.errors = [...D._errs.keys()].filter((e) => e.includes(k));
  }
  out.everyErrs = [...D._errs.keys()];
  D.dispose();
  return res;
});

// ---------------------------------------------------------------------------------------------- 4/5. no allocation, the light rule
if (MODE !== 'people') out.steady = G(() => {
  const g = makeGame(), w = g.world, D = new DeviceVisuals(g, null), cam = g.camera;
  const GR = gridOf(ALL, 4, 4);
  const pl = {};
  for (const k of ALL) { const [x, z] = GR[k]; pl[k] = place(g, k, x, z); }
  // a second of each batched kind beside the first (rows in their batches)
  for (const k of ALL) if (kindMeta(k).batch) { const [x, z] = GR[k]; place(g, k, x, z + 40, { empty: true }); }
  for (const c of w.chunks.values()) D.onChunk(c);
  const xs = Object.values(GR).map((p) => p[0]), zs = Object.values(GR).map((p) => p[1]);
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cz = (Math.min(...zs) + Math.max(...zs)) / 2 + 12;
  cam.position.set(cx, 46, cz + 6); cam.lookAt(cx, 40, cz); cam.updateMatrixWorld();
  frames(D, cam, 120);
  const builtAll = [...D.devs.values()].filter((d) => d.vis).length, total = D.devs.size;
  // the flips: power, states (the demo state and an off one), the Looks; pre-made so the loop itself makes nothing
  const devs = [...D.devs.values()];
  const stA = devs.map((d) => d.st), stB = devs.map((d) => Object.assign({}, d.st, { on: 0, hum: 0, flow: 0, busy: 0, spin: 0, pulse: 0.15, glyphs: 0, fault: 1 }));
  const cfgA = devs.map((d) => d.cfg), cfgB = devs.map((d) => Object.assign({}, d.cfg, { lk_light: 1, lk_hue: '#ff6030', lk_pulse: 2, lk_membrane: 1, lk_sparks: 0 }));
  const people = [...g.entities.map.values()], base = people.map((e) => e.obj.position.clone());
  let round = 0;
  // (the Looks flipped too where asked: the light rule's rounds and the counting run; the heap is measured as 11.1 #4 has it,
  // over power and state flips)
  const flip = (looks = true) => {
    round++;
    for (let i = 0; i < devs.length; i++) {
      const d = devs[i];
      d.pw = round % 2 ? 0.05 : 1;
      d.st = round % 2 ? stB[i] : stA[i];
      if (!looks) continue;
      d.cfg = round % 3 === 1 ? cfgB[i] : cfgA[i];
      D._looks(d);
    }
  };
  const move = (n) => { for (let i = 0; i < people.length; i++) { const p = people[i].obj.position, b = base[i]; p.x = b.x + Math.sin(n * 0.05 + i) * 0.01; p.z = b.z + Math.cos(n * 0.04 + i) * 0.01; } };
  // 5. the light rule over four rounds of flips (watching from the start: every glow, every frame)
  const W = watcher(D, D.U);
  let n = 0;
  for (let r = 0; r < 4; r++) { flip(); for (let i = 0; i < 90; i++) { n++; move(n); advance(1 / 60); D.update(1 / 60, cam); W.sample(); } }
  const light = W.result();
  // 4. no allocation. The steady state first: the scene runs on (flips every 90 frames) until V8 has optimised its hot
  // code, as a minute of play leaves it (the node runs with early tier-up: the code made is the same, made sooner). Then
  // 600 frames, flips every 90: THREE objects and typed arrays counted; the heap's new space measured over windows of 60
  // frames after a full collection, the measuring's own allocation taken out (each window's first read of the statistics
  // against a second read), and then the harness's own (the same loop without the renderer: its clock and its people)
  if (MODE === 'all') {
    const c0 = THREE.COUNT.n, t0 = TA.n, by0 = Object.assign({}, THREE.COUNT.by);
    for (let i = 0; i < 600; i++) { n++; if (i % 90 === 89) flip(); move(n); advance(1 / 60); D.update(1 / 60, cam); }
    const by = {};
    for (const k in THREE.COUNT.by) if (THREE.COUNT.by[k] !== (by0[k] || 0)) by[k] = THREE.COUNT.by[k] - (by0[k] || 0);
    const errs = [...D._errs.keys()], batches = D._batchList.length;
    D.dispose();
    return { light, alloc: { three: THREE.COUNT.n - c0, typed: TA.n - t0, by, builtAll, total, batches }, errs };
  }
  for (let i = 0; i < WARM; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }
  globalThis.gc && globalThis.gc();
  const c0 = THREE.COUNT.n, t0 = TA.n, by0 = Object.assign({}, THREE.COUNT.by);
  const space = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
  const measure = (renderer, out) => {
    globalThis.gc && globalThis.gc();
    const h0 = space(), hb = space();
    for (let i = 0; i < 60; i++) { fr++; if (renderer && fr % 90 === 0) flip(false); n++; move(n); advance(1 / 60); if (renderer) D.update(1 / 60, cam); }
    const h1 = space();
    out.push(h1 >= hb ? (h1 - hb - (hb - h0)) / 60 : null);
  };
  const wins = [], nul = [];
  let fr = 0;
  while (fr < 600) measure(true, wins);
  const by = {};
  for (const k in THREE.COUNT.by) if (THREE.COUNT.by[k] !== (by0[k] || 0)) by[k] = THREE.COUNT.by[k] - (by0[k] || 0);
  const three = THREE.COUNT.n - c0, typed = TA.n - t0;
  fr = 0;
  while (fr < 240) measure(false, nul);
  // what each kind's own devices allocate in a frame: the same warm scene with every other kind's frame() still, windows as
  // above, less the scene with all of them still (that rest is the renderer's own: `heapBase`)
  const heapOf = (k) => {
    for (const q of ALL) kindDef(q).frame = q === k ? frame0[q] : still;
    // (one kind alone: the engine compiles the scene anew once its frame() is put still - judged too early, the base is hundreds of bytes and hides the kind's own)
    for (let i = 0; i < (ONLY ? 900 : 90); i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }
    const w1 = [];
    for (let r = 0; r < 5; r++) { fr = 0; measure(true, w1); }
    const ok = w1.filter((x) => x !== null).sort((p, q) => p - q);
    return ok.length ? ok[ok.length >> 1] : null;                             // (the middle window: a late compile lands in one)
  };
  const still = () => {}, frame0 = {}, heapKind = {};
  for (const k of ALL) frame0[k] = kindDef(k).frame;
  const heapBase = heapOf(null) || 0;
  for (const k of ALL) { const v = heapOf(k), nk = devs.filter((d) => d.kind === k).length || 1; heapKind[k] = v === null ? null : +(Math.max(0, v - heapBase) / nk).toFixed(1); }
  for (const k of ALL) kindDef(k).frame = frame0[k];
  const mean = (a) => { const g = a.filter((x) => x !== null); return g.length ? g.reduce((p, q) => p + q, 0) / g.length : null; };
  const good = wins.filter((x) => x !== null), harness = mean(nul);
  const alloc = { three, typed, by, heapPerFrame: good.length ? +Math.max(0, mean(wins) - (harness || 0)).toFixed(1) : null, raw: good.length ? +mean(wins).toFixed(1) : null,
    harness: harness === null ? null : +harness.toFixed(1), windows: good.length, worstWindow: good.length ? Math.round(Math.max(...good) - (harness || 0)) : null,
    gc: !!globalThis.gc, builtAll, total, batches: D._batchList.length, warm: WARM };
  // frame() a device: every kind's own frame timed over 600 more frames of the warm scene (its KIND entry, wrapped); the
  // middle of its times, beside the middle of a fixed piece of arithmetic timed once in each of the same frames - about
  // 0.05 ms on a quiet machine of today: CLIENT 11.1's bound, which a busy or a slower machine moves with the frames
  const YM = new Float64Array(16).map((_, i) => 0.1 + i / 16), YN = new Float64Array(16).map((_, i) => 1.1 - i / 16), YO = new Float64Array(16);
  const yard = () => { for (let r = 0; r < 700; r++) { for (let i = 0; i < 16; i++) { const a = i >> 2, b = (i & 3) * 4; YO[i] = YM[a] * YN[b] + YM[a + 4] * YN[b + 1] + YM[a + 8] * YN[b + 2] + YM[a + 12] * YN[b + 3]; }
    YM[r & 15] = 0.5 + Math.sin(YO[r & 15] + r) * 0.4; } return YO[0]; };
  const yt = new Float64Array(600), mid = (a, k) => { const s = Array.from(a.subarray(0, k)).sort((p, q) => p - q); return k ? s[k >> 1] : null; };
  const tm = {}, orig = {};
  for (const k of ALL) {
    const K = kindDef(k), f0 = orig[k] = K.frame;
    tm[k] = { t: new Float64Array(4000), n: 0 };
    K.frame = function (D2, dev, v, f) { const t0 = realNow(); try { return f0.call(this, D2, dev, v, f); } finally { if (tm[k].n < 4000) tm[k].t[tm[k].n++] = realNow() - t0; } };
  }
  // (the wrapped frames warmed first - the wrappers are new code, and so is the call into the kinds' frames through them)
  for (let i = 0; i < 300; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); yard(); }
  for (const k of ALL) tm[k].n = 0;
  for (let i = 0; i < 600; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); const t0 = realNow(); yard(); yt[i] = realNow() - t0; }
  const frameMs = {};
  for (const k of ALL) { const v = mid(tm[k].t, tm[k].n); frameMs[k] = v === null ? null : +v.toFixed(4); kindDef(k).frame = orig[k]; }
  const errs = [...D._errs.keys()];
  D.dispose();
  return { light, alloc, frameMs, yardMs: +mid(yt, 600).toFixed(4), heapKind, heapBase: +heapBase.toFixed(1), errs };
});

// ---------------------------------------------------------------------------------------------- 6. tiers at their radii
if (MODE === 'all') out.tiers = G(() => {
  const res = {};
  // (one world, one renderer: each kind's device alone, 400 m from the next - beyond every kind's radii)
  const gT = makeGame(), DT = new DeviceVisuals(gT, null), camT = gT.camera, PT = {};
  ALL.forEach((k, i) => { PT[k] = place(gT, k, 8 + i * 400, 8, { empty: true }); });
  for (const c of gT.world.chunks.values()) DT.onChunk(c);
  for (const k of ALL) {
    const D = DT, cam = camT, [x, y, z] = PT[k];
    const d = D.devAt(x, y, z), L = kindMeta(k).lod;
    const go = (dist, n = 3) => { cam.position.set(d.mid.x + dist, d.mid.y, d.mid.z); cam.lookAt(d.mid); cam.updateMatrixWorld(); frames(D, cam, n); return d.tierN; };
    go(1, 40);
    const edges = [L.full, L.any].concat(L.imp > L.any ? [L.imp] : []);
    const r = res[k] = { edges, out: [], in: [], beaconsNear: 0, beaconsImp: null };
    r.beaconsNear = Math.max(...Array.from(d.bk));
    for (let i = 0; i < edges.length; i++) { r.out.push([go(edges[i] + 1.9), go(edges[i] + 2.1)]); }
    for (let i = edges.length - 1; i >= 0; i--) { r.in.push([go(edges[i] - 1.9), go(edges[i] - 2.1)]); }
    if (L.imp > L.any) { go((L.any + L.imp) / 2, 30); r.beaconsImp = Array.from(d.bk).reduce((a, b) => Math.max(a, b), 0); r.grpImp = d.vis ? d.vis.grp.visible : false; }
    r.errs = [...D._errs.keys()].filter((e) => e.includes(k));
    go(1000, 1);                                                           // (gone from this one before the next)
  }
  DT.dispose();
  // the fallback LOD step: slow frames shrink the hero kinds' radii (down to 60 %), fast ones grow them back
  const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera;
  const [x, y, z] = place(g, 'organ', 8, 8, { empty: true });
  for (const c of g.world.chunks.values()) D.onChunk(c);
  const d = D.devAt(x, y, z), L = kindMeta('organ').lod;
  cam.position.set(d.mid.x + L.full - 8, d.mid.y, d.mid.z); cam.updateMatrixWorld();
  frames(D, cam, 30);
  const before = d.tierN;
  frames(D, cam, 400, 0.04);
  const slow = { scale: +D.lodScale.toFixed(3), tier: d.tierN, full: +d.lodR.full.toFixed(2) };
  frames(D, cam, 1200, 1 / 60);
  const fast = { scale: +D.lodScale.toFixed(3), tier: d.tierN };
  res._lodScale = { before, slow, fast, full: L.full };
  D.dispose();
  return res;
});

// ---------------------------------------------------------------------------------------------- 7. building
if (MODE === 'all') out.build = G(() => {
  const kinds = ALL.filter((k) => !DATA.synth.includes(k));
  const g = makeGame(), w = g.world, cam = g.camera;
  // four devices of each kind, all within 60 m of the camera, appearing in one chunk pass
  const all = [];
  for (let r = 0; r < 4; r++) for (const k of kinds) all.push(k);
  const side = Math.ceil(Math.sqrt(all.length));
  all.forEach((k, i) => place(g, k, 4 + (i % side) * 3, 4 + Math.floor(i / side) * 3, { empty: true }));
  const cx = 4 + side * 1.5, cz = 4 + side * 1.5;
  cam.position.set(cx, 43, cz); cam.lookAt(cx + 1, 40, cz); cam.updateMatrixWorld();
  const D = new DeviceVisuals(g, null);
  for (const c of w.chunks.values()) D.onChunk(c);
  const per = [], order = [];
  let frames_ = 0, maxMerges = 0;
  const merges0 = D.stats.merges;
  for (let i = 0; i < 80; i++) {
    const builtBefore = new Set([...D.devs.values()].filter((d) => d.vis));
    const mergedBefore = new Set(ALL.filter((k) => D._merged(k)));
    const m0 = D.stats.merges;
    advance(1 / 60); D.update(1 / 60, cam);
    maxMerges = Math.max(maxMerges, D.stats.merges - m0);
    const now = [...D.devs.values()].filter((d) => d.vis && !builtBefore.has(d));
    const left = [...D.devs.values()].filter((d) => !d.vis && d.dist <= d.K._lod.build);
    per.push(now.length);
    if (now.length) {
      const far = Math.max(...now.map((d) => d.dist));
      // nearest first: no device of a kind merged before the frame left nearer than the farthest built this frame (a kind
      // still cold is built only as a frame's first build: its devices wait for the merge)
      const nearer = left.filter((d) => mergedBefore.has(d.kind) && d.dist < far - 1e-6);
      order.push({ n: now.length, far: +far.toFixed(2), nearerLeft: nearer.length });
    }
    if (!left.length && i > 0) { frames_ = i + 1; break; }
  }
  const res = { devices: D.devs.size, built: [...D.devs.values()].filter((d) => d.vis).length, frames: frames_, maxPer: Math.max(...per), minPer: Math.min(...per.slice(0, Math.max(1, frames_ - 1))),
    nearestFirst: order.every((o) => o.nearerLeft === 0), order: order.slice(0, 6), merges: D.stats.merges - merges0, maxMerges, errs: [...D._errs.keys()] };
  D.dispose();
  // where a merge costs (each takes 2.5 ms of the clock - a slow machine): never a cold build's merge and a warm-up merge in
  // one frame (CLIENT 0.4: one static merge a frame), every device still built (one device of each kind: every kind cold)
  const g2 = makeGame(), cam2 = g2.camera;
  kinds.forEach((k, i) => place(g2, k, 4 + (i % side) * 3, 4 + Math.floor(i / side) * 3, { empty: true }));
  cam2.position.copy(cam.position); cam2.quaternion.copy(cam.quaternion); cam2.updateMatrixWorld();
  const D2 = new DeviceVisuals(g2, null), merge0 = D2._mergeKind;
  D2._mergeKind = function (kv) { CLK[0] += 0.0025; return merge0.call(this, kv); };
  for (const c of g2.world.chunks.values()) D2.onChunk(c);
  let slowMax = 0, slowFrames = 0;
  for (let i = 0; i < 200; i++) {
    const m0 = D2.stats.merges;
    advance(1 / 60); D2.update(1 / 60, cam2);
    slowMax = Math.max(slowMax, D2.stats.merges - m0);
    if ([...D2.devs.values()].every((d) => d.vis)) { slowFrames = i + 1; break; }
  }
  res.slow = { maxMerges: slowMax, frames: slowFrames, built: [...D2.devs.values()].filter((d) => d.vis).length, devices: D2.devs.size, errs: [...D2._errs.keys()] };
  D2.dispose();
  return res;
});

// ---------------------------------------------------------------------------------------------- 8. batches
if (MODE === 'all' && !ONLY) out.batches = G(() => {
  const g = makeGame(), w = g.world, cam = g.camera;
  const at = [];
  for (let i = 0; i < 30; i++) at.push(['berth', place(g, 'berth', 4 + (i % 6) * 2, 4 + Math.floor(i / 6) * 3, { empty: true })]);
  for (let i = 0; i < 14; i++) at.push(['rest', place(g, 'rest', 4 + (i % 7) * 2, 24 + Math.floor(i / 7) * 3, { empty: true })]);
  const D = new DeviceVisuals(g, null);
  for (const c of w.chunks.values()) D.onChunk(c);
  cam.position.set(10, 42, 20); cam.lookAt(10, 40, 16); cam.updateMatrixWorld();
  frames(D, cam, 60);
  const B = D._batchList.filter((b) => b.count > 0);
  const meshesOf = (kind) => B.filter((b) => b.kv === kind).map((b) => ({ part: b.part, meshes: b.meshes.length, mats: Object.keys(b.geos).length, count: b.count, cap: b.cap, grows: b.grows }));
  const ownVisible = [...D.devs.values()].filter((d) => d.bat && d.vis.statics.some((s) => s.part === 'base' && s.mesh.visible)).length;
  const rowsOk = () => {
    const M4 = new THREE.Matrix4(), M5 = new THREE.Matrix4();
    let bad = 0, rows = 0;
    for (const d of D.devs.values()) {
      if (!d.bat) continue;
      rows++;
      if (d.bat.rows[d.brow] !== d) { bad++; continue; }
      M4.fromArray(d.bat.meshes[0].instanceMatrix.array, d.brow * 16);
      M5.makeRotationY(d.yaw).setPosition(d.ox, d.oy, d.oz);
      if (M4.elements.some((v, i) => Math.abs(v - M5.elements[i]) > 1e-5)) bad++;
    }
    return { bad, rows };
  };
  const first = { berth: meshesOf('berth'), rest: meshesOf('rest'), rows: rowsOk(), ownVisible };
  // random removals and returns (a deck culler hides some devices; blocks broken and put back)
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const hidden = new Set();
  D.decks = { visible: (d) => !hidden.has(d.key) };
  const checks = [];
  for (let r = 0; r < 12; r++) {
    for (const [k, p] of at) if (rnd() < 0.3) { const key = p.join(','); if (hidden.has(key)) hidden.delete(key); else hidden.add(key); }
    if (r % 4 === 3) { const [k, p] = at[Math.floor(rnd() * at.length)]; w.set(p[0], p[1], p[2], 0, 0); frames(D, cam, 2); w.set(p[0], p[1], p[2], idOf('hdev_' + k), 0, tileFor(k, { occ: [null] })); }
    frames(D, cam, 4);
    checks.push(rowsOk());
  }
  hidden.clear();
  frames(D, cam, 20);
  const last = rowsOk();
  // a lone device of a batched kind draws itself (its own meshes)
  const g2 = makeGame(), D2 = new DeviceVisuals(g2, null);
  const p2 = place(g2, 'frame', 8, 8, { empty: true });
  for (const c of g2.world.chunks.values()) D2.onChunk(c);
  g2.camera.position.set(9, 42, 12); g2.camera.lookAt(8.5, 41, 8.5); g2.camera.updateMatrixWorld();
  frames(D2, g2.camera, 30);
  const lone = D2.devAt(p2[0], p2[1], p2[2]);
  const res = { first, checks: checks.every((c) => c.bad === 0), worst: checks.reduce((a, c) => Math.max(a, c.bad), 0), last, berthGrows: Math.max(...first.berth.map((b) => b.grows)),
    lone: { batched: !!lone.bat, own: lone.vis.statics.filter((s) => s.part === 'base' && s.mesh.visible).length }, errs: [...D._errs.keys(), ...D2._errs.keys()] };
  D.dispose(); D2.dispose();
  return res;
});

// ---------------------------------------------------------------------------------------------- 12. effects and sound
if (MODE === 'all') out.fx = G(() => {
  const g = makeGame(), w = g.world, cam = g.camera;
  const GR = gridOf(ALL, 4, 4), P = {};
  for (const k of ALL) { const [x, z] = GR[k]; P[k] = place(g, k, x, z); }
  const D = new DeviceVisuals(g, null);
  for (const c of w.chunks.values()) D.onChunk(c);
  const xs = Object.values(GR).map((p) => p[0]), zs = Object.values(GR).map((p) => p[1]);
  cam.position.set((Math.min(...xs) + Math.max(...xs)) / 2, 46, (Math.min(...zs) + Math.max(...zs)) / 2 + 10); cam.lookAt(cam.position.x, 40, cam.position.z - 10); cam.updateMatrixWorld();
  frames(D, cam, 60);
  const W = watcher(D, D.U);
  const KINDS_FX = DATA.fxKinds;
  let sent = 0;
  for (const k of ALL) {
    const [x, y, z] = P[k], d = D.devAt(x, y, z);
    for (const fk of KINDS_FX) { D.onFx({ t: 'fx', kind: fk, pos: [d.mid.x, d.mid.y, d.mid.z], n: 3, broken: true, k: 'gem_ruby', what: 'shock' }); sent++; }
    D.onFx({ t: 'fx', kind: 'hollow_synth', pos: [x + 0.5, y + 0.5, z + 0.5] });
    frames(D, cam, 2, 1 / 60, () => W.sample());
  }
  // junk: wrong types, NaN, a missing pos, strings, nested objects, proto keys
  const junk = [null, undefined, 5, 'x', {}, { kind: 3 }, { kind: 'hollow_gem' }, { kind: 'hollow_gem', pos: 'here' }, { kind: 'hollow_gem', pos: [NaN, 1, 2] },
    { kind: 'hollow_chord', pos: [1, 2] }, { kind: '__proto__', pos: [0, 0, 0] }, { kind: 'constructor', pos: [8, 40, 8] }, { kind: 'hollow_crack', pos: [1e9, -1e9, 0] },
    { kind: 'hollow_gem', pos: [Infinity, 0, 0] }, { kind: 'hollow_chord', pos: [8.5, 41, 8.5], n: 'many', broken: {} }];
  for (const j of junk) D.onFx(j);
  frames(D, cam, 90, 1 / 60, () => W.sample());
  const fxRes = { sent, light: W.result(), errs: [...D._errs.keys()] };
  D.dispose();
  // sound: a stand-in Web Audio graph - the nearest three within their radius, two landmarks beyond; walking away
  const live = new Set();
  class Param { constructor(v) { this.value = v; } setTargetAtTime(v) { this.value = v; } setValueAtTime(v) { this.value = v; } linearRampToValueAtTime(v) { this.value = v; } exponentialRampToValueAtTime(v) { this.value = v; } }
  class ANode { constructor() { live.add(this); } connect(n) { return n; } disconnect() { live.delete(this); } }
  class Osc extends ANode { constructor() { super(); this.frequency = new Param(440); this.detune = new Param(0); this.stopped = false; } start() {} stop() { this.stopped = true; } }
  const ctx = { currentTime: 0, createOscillator: () => new Osc(), createGain: () => Object.assign(new ANode(), { gain: new Param(1) }),
    createBiquadFilter: () => Object.assign(new ANode(), { frequency: new Param(350), Q: new Param(1), type: 'lowpass' }) };
  const g2 = makeGame(), w2 = g2.world;
  const master = new ANode(); live.delete(master);
  g2.audio = { ctx, master, vol: { effects: 0.8 }, _burst() {}, _tone() {} };
  const at = { organ: [10, 10], frame: [14, 10], dynamo: [10, 16], cocoon: [16, 16], batchy: [20, 10] };
  for (const [k, [x, z]] of Object.entries(at)) place(g2, k, x, z);
  for (const x of [40, -20, 60]) place(g2, 'landmark', x, 10, { empty: true });
  const D2 = new DeviceVisuals(g2, null);
  for (const c of w2.chunks.values()) D2.onChunk(c);
  const c2 = g2.camera;
  c2.position.set(14, 41.6, 13); c2.lookAt(14, 41, 12); c2.updateMatrixWorld();
  frames(D2, c2, 120, 1 / 60, () => { ctx.currentTime = CLK[0]; });
  const loud = D2._loud.map((d) => d.kind), lmX = D2._loud.filter((d) => d.kind === 'landmark').map((d) => d.pos[0]).sort((a, b) => a - b);
  const nearest = [...D2.devs.values()].filter((d) => d.vis && soundKinds().includes(d.kind) && !(kindMeta(d.kind).sound || {}).landmark)
    .sort((a, b) => a.dist - b.dist).slice(0, 3).map((d) => d.kind).sort();
  const sounding = [...D2.devs.values()].filter((d) => d.snd).map((d) => d.kind).sort();
  c2.position.set(14, 41.6, 300); c2.updateMatrixWorld();
  frames(D2, c2, 240, 1 / 60, () => { ctx.currentTime = CLK[0]; });
  advance(1);
  const after = { live: live.size, sounding: [...D2.devs.values()].filter((d) => d.snd).length };
  D2.dispose(); advance(1);
  return Object.assign(fxRes, { sound: { loud: loud.slice().sort(), nearest, landmarks: lmX, sounding, after, disposed: live.size, errs: [...D2._errs.keys()] } });
});

// ---------------------------------------------------------------------------------------------- residues: cradle, halo
if (MODE === 'all' && !ONLY) out.cradle = G(() => {
  const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera;
  const [x, y, z] = place(g, 'cradle', 8, 8, { empty: true });
  for (const c of g.world.chunks.values()) D.onChunk(c);
  const d = D.devAt(x, y, z);
  look(cam, d.mid, [2.5, 0.5, 3]); frames(D, cam, 20);
  const v = d.vis;
  v.rock.rotation.set(0, 0, 0); v.rock.position.y = -3.31; v.rockIn.position.y = 3.31;   // (at rest: the cradle's own frame)
  v.grp.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(v.grp.matrixWorld).invert(), q = new THREE.Vector3();
  const membs = [], solids = [];
  v.grp.traverse((o) => {
    if (!(o.isMesh) || !o.geometry || !o.geometry.attributes.position) return;
    const memb = o.material === D.S.m.membF || o.material === D.S.m.membB, lit = !!(o.material.uniforms && o.material.uniforms.uPat);
    if (!memb && !lit) return;
    const pos = o.geometry.attributes.position, M = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld);
    const pts = [];
    for (let i = 0; i < pos.count; i++) { q.fromBufferAttribute(pos, i).applyMatrix4(M); pts.push([q.x, q.y, q.z]); }
    (memb ? membs : solids).push({ name: o.parent && o.parent.name, mat: memb ? 'memb' : 'lit', pts, flex: !!o.geometry.attributes.aK && !o.geometry.index ? false : !!o.geometry.attributes.aK });
  });
  // the membrane: the canopy only, over the head end (x <= its centre), its lowest point above her highest there
  const mp = membs.flatMap((m) => m.pts);
  const membInfo = { meshes: membs.length, minY: Math.min(...mp.map((p) => p[1])), maxX: Math.max(...mp.map((p) => p[0])) };
  // the open sides: between the rails' top (+ 4 cm) and the canopy's rim (- 3 cm), outside the bed's long edges, nothing
  // solid but the two canopy posts (thin: within 6 cm of their line) and the cords
  const CC = cradleCanopy(), rimY = CC.rimY, posts = CC.posts;
  const dseg = (p, a, b) => { const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]];
    const t = Math.max(0, Math.min(1, (ab[0] * ap[0] + ab[1] * ap[1] + ab[2] * ap[2]) / (ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2)));
    return Math.hypot(ap[0] - ab[0] * t, ap[1] - ab[1] * t, ap[2] - ab[2] * t); };
  const bz = DATA.cradle.bedZ, railAt = (x) => Math.max(cradleBedTop(x, bz[0] + 0.05), cradleBedTop(x, bz[1] - 0.05)) + 0.075 + 0.026 + 0.02;
  let inSide = 0, sideN = 0;
  for (const s of solids) for (const p of s.pts) {
    if (p[1] < railAt(p[0]) || p[1] > rimY - 0.04 || p[0] < -1.3 || p[0] > 0.5) continue;
    if (p[2] > DATA.cradle.bedZ[0] + 0.02 && p[2] < DATA.cradle.bedZ[1] - 0.02) continue;        // (over the bed: her space, checked below)
    sideN++;
    if (posts.some(([a, b]) => dseg(p, a, b) < 0.06)) continue;
    if (s.flex) continue;
    inSide++;
  }
  // over the bed, between the rails' top and her highest point (person.js's women, measured live in the people run, which
  // checks they stay under DATA.cradle.herTop): no solid at all (she is in view from every side)
  let overBed = 0;
  for (const s of solids) for (const p of s.pts) {
    if (s.flex) continue;
    if (p[2] <= DATA.cradle.bedZ[0] + 0.02 || p[2] >= DATA.cradle.bedZ[1] - 0.02 || p[0] < -1.2 || p[0] > 0.4) continue;
    if (p[1] > railAt(p[0]) && p[1] < DATA.cradle.herTop) { if (!posts.some(([a, b]) => dseg(p, a, b) < 0.06)) overBed++; }
  }
  // the rock: the cradle turns with her (holdGroup's turn, less the lie) when she is held
  const g2 = makeGame(), D2 = new DeviceVisuals(g2, null);
  const p2 = place(g2, 'cradle', 8, 8);
  for (const c of g2.world.chunks.values()) D2.onChunk(c);
  const d2 = D2.devAt(p2[0], p2[1], p2[2]), e2 = [...g2.entities.map.values()][0];
  e2.model.holdTurn = { rx: 0.03, rz: 1.45 - 0.04 };
  look(g2.camera, d2.mid, [2.5, 0.5, 3]); frames(D2, g2.camera, 90);
  const rock = { rx: +d2.vis.rock.rotation.x.toFixed(3), rz: +d2.vis.rock.rotation.z.toFixed(3) };
  const res = { memb: membInfo, rimY, sideVerts: sideN, inSide, overBed, rock, errs: [...D._errs.keys(), ...D2._errs.keys()] };
  D.dispose(); D2.dispose();
  return res;
});
if (MODE === 'all' && !ONLY) out.halo = G(() => {
  const res = [];
  // (every height and tilt at once: 21 Memory Looms in a row 4 m apart, each with its own woman, all near the camera)
  const g = makeGame(), cam = g.camera, cases = [];
  for (const h of [1.5, 1.6, 1.67, 1.72, 1.8, 1.85, 1.92]) for (const tilt of [0, -0.3, 0.25]) {
    const n = g.entities.map.size, at = place(g, 'memory', 8 + cases.length * 4, 8, { h });
    cases.push({ h, tilt, at, e: [...g.entities.map.values()][n] });
  }
  const D = new DeviceVisuals(g, null);
  for (const c of g.world.chunks.values()) D.onChunk(c);
  for (const cs of cases) cs.e.model.j.head.rotation.x = cs.tilt;
  cam.position.set(8 + cases.length * 2, 46, 20); cam.lookAt(8 + cases.length * 2, 41, 8); cam.updateMatrixWorld();
  frames(D, cam, 90);
  for (const { h, tilt, at, e } of cases) {
    const [x, y, z] = at, d = D.devAt(x, y, z);
    const v = d.vis;
    v.grp.updateMatrixWorld(true); e.obj.updateMatrixWorld(true);
    const head = e.model.j.head, hinv = new THREE.Matrix4().copy(head.matrixWorld).invert(), q = new THREE.Vector3();
    const pos = v.halo.geometry.attributes.position, M = new THREE.Matrix4().multiplyMatrices(hinv, v.halo.matrixWorld);
    let inside = 0, deep = -9, minY = 99, maxR = 0, minR = 99;
    for (let i = 0; i < pos.count; i++) {
      q.fromBufferAttribute(pos, i).applyMatrix4(M);
      // the head (8 px, a cube on its joint) and the hair over it (8.6 px wide, to 8.2 px up)
      const dd = Math.min(4.3 - Math.abs(q.x), q.y, 8.3 - q.y, 4.3 - Math.abs(q.z));
      if (dd > 0) inside++;
      deep = Math.max(deep, dd); minY = Math.min(minY, q.y);
      const r = Math.hypot(q.x, q.z); maxR = Math.max(maxR, r); minR = Math.min(minR, r);
    }
    const hw = D.haloOf([x, y, z]);
    res.push({ h, tilt, inside, deep: +deep.toFixed(3), minY: +minY.toFixed(2), minR: +minR.toFixed(2), maxR: +maxR.toFixed(2), radiusM: +v.haloR.toFixed(3),
      haloOf: !!(hw && hw.c && Number.isFinite(hw.r)), tier: d.tierN, errs: [...D._errs.keys()] });
  }
  D.dispose();
  return res;
});
if (MODE === 'all' && !ONLY) out.carried = G(() => {
  const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera;
  const [x, y, z] = place(g, 'carrier', 8, 8);
  for (const c of g.world.chunks.values()) D.onChunk(c);
  look(cam, D.devAt(x, y, z).mid); frames(D, cam, 30);
  const o = { p: new THREE.Vector3(), yaw: 0 };
  const okA = D.carriedFrame({ at: [x, y, z], s: 1 }, o), pA = o.p.toArray();
  const okB = D.carriedFrame({ at: [x, y, z + 50], s: 0 }, o);
  const okC = D.carriedFrame({ at: 'junk', s: 0 }, o);
  D.dispose();
  return { okA, pA, okB, okC };
});

// ---------------------------------------------------------------------------------------------- picking (CLIENT 3.12)
// a big body clicked, not its anchor block (the dynamo's 3 m up): by the player's own ray, as player.js's _target makes it
// ({origin, dir}), and by one as three names it ({origin, direction}) - the anchor, and the distance along the ray to its pick
// box, at every facing; the same with a wall between (the caller holds it against its block hit's); nothing past `max`,
// beside the body, or for no ray
if (MODE === 'all') {
  const { Player } = await import(JS + '/player.js');
  out.pick = G(() => {
    const g = makeGame(), cam = g.camera, D = new DeviceVisuals(g, null), res = { found: [], onBox: [], errs: [] };
    const at = [0, 1, 2, 3].map((f) => place(g, 'dynamo', 8 + f * 16, 8, { empty: true, tile: { f } })), P = new THREE.Vector3();
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const me = { game: { admin: { active: false }, world: { raycast: () => null }, entities: { pick: () => null } }, camera: cam, outline: { visible: true } };
    const aim = (x, y, z, p) => { cam.position.set(x, y, z); cam.lookAt(p); cam.updateMatrixWorld(); Player.prototype._target.call(me, true); return me.ray; };
    const hit = (ray, max) => { const h = D.pickDevice(ray, max); return h ? [h.kind, h.pos.join(), +h.dist.toFixed(4)] : null; };
    aim(32, 60, 40, P.set(32, 50, 8)); frames(D, cam, 40);
    for (const p of at) {
      const d = D.devAt(p[0], p[1], p[2]), ray = aim(d.mid.x + 4, d.mid.y + 1, d.mid.z + 3.5, d.mid);
      const h = D.pickDevice(ray, 7), k = hit(ray, 7), t = hit({ origin: ray.origin, direction: ray.dir }, 7);
      res.found.push(!!h && h.kind === 'dynamo' && h.pos.join() === p.join() && JSON.stringify(k) === JSON.stringify(t));
      if (!h) { res.onBox.push(null); continue; }
      // (the point it names: on the surface of one of the kind's pick boxes, in the model's frame)
      const q = d.vis.grp.worldToLocal(P.copy(ray.dir).multiplyScalar(h.dist).add(ray.origin)).toArray();
      res.onBox.push(+Math.min(...d.K.pick.map((b) => Math.abs(Math.max(...[0, 1, 2].map((i) => Math.max(b[i] - q[i], q[i] - b[i + 3])))))).toFixed(5));
    }
    const d = D.devAt(at[0][0], at[0][1], at[0][2]), ray = aim(d.mid.x, d.mid.y, d.mid.z + 6, d.mid), free = hit(ray, 7);
    for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) g.world.put(at[0][0] + a, at[0][1] + b, at[0][2] + 4, idOf('hollow_deck'));
    res.wall = [free, hit(ray, 7)];
    res.none = { far: hit(aim(d.mid.x, d.mid.y, d.mid.z + 12, d.mid), 7), beside: hit(aim(d.mid.x, d.mid.y, d.mid.z + 6, P.set(d.mid.x + 12, d.mid.y, d.mid.z)), 7),
      noRay: hit(null, 7), noDir: hit({ origin: cam.position }, 7), noOrigin: hit({ dir: ray.dir }, 7) };
    res.errs = [...D._errs.keys()];
    D.dispose();
    return res;
  });
}

// ---------------------------------------------------------------------------------------------- N-5b: seats and origins
// every holding v1 kind at every facing, once with the tile g the server makes for it on real blueprints (sc: its body frames;
// ax by 3.8's rule - the dynamo's the centroid of its three walkers, 3 m under the axle) and once without: its model where it was
// (the origin and the middle, from the anchor), its seats where the server holds her (the kind's own seats against g.sc:
// the I-6 agreement); and the dynamo built both ways - its static body in the same place
if (MODE === 'all' && !ONLY) out.origins = G(() => {
  const g = makeGame(), cases = {};
  let i = 0;
  for (const k of Object.keys(DATA.geo)) for (const f of [0, 1, 2, 3]) for (const withG of [false, true]) {
    const x = 8 + (i % 16) * 8, z = 8 + Math.floor(i / 16) * 8; i++;
    cases[k + ':' + f + ':' + withG] = place(g, k, x, z, { empty: true, tile: Object.assign({ f }, withG ? { g: DATA.geo[k][String(f)] } : {}) });
  }
  const D = new DeviceVisuals(g, null);
  for (const c of g.world.chunks.values()) D.onChunk(c);
  const rel = (d) => [d.ox - d.pos[0] - 0.5, d.oy - d.pos[1], d.oz - d.pos[2] - 0.5, d.mid.x - d.pos[0], d.mid.y - d.pos[1], d.mid.z - d.pos[2]];
  const res = { n: 0, moved: [], seats: [], worstSeat: 0, worstYaw: 0, axUsed: [] };
  const v = new THREE.Vector3(), w = new THREE.Vector3(), TAU2 = Math.PI * 2;
  for (const k of Object.keys(DATA.geo)) for (const f of [0, 1, 2, 3]) {
    const pa = cases[k + ':' + f + ':false'], pb = cases[k + ':' + f + ':true'];
    const a = D.devAt(pa[0], pa[1], pa[2]), b = D.devAt(pb[0], pb[1], pb[2]);
    res.n++;
    const ra = rel(a), rb = rel(b), dm = Math.max(...ra.map((x, j) => Math.abs(x - rb[j])));
    if (dm > 1e-6) res.moved.push(k + ' f' + f + ' ' + dm.toFixed(3) + ' m');
    if (DATA.geo[k][String(f)].ax && f === 0) res.axUsed.push(k);
    const sc = DATA.geo[k][String(f)].sc;
    for (let s = 0; s < sc.length; s++) {
      const yb = D.seatOf(b, s, v), ya = D.seatOf(a, s, w);
      const dp = Math.hypot(v.x - b.pos[0] - (w.x - a.pos[0]), v.y - b.pos[1] - (w.y - a.pos[1]), v.z - b.pos[2] - (w.z - a.pos[2]));
      const dy = Math.abs((((yb - ya) % TAU2) + TAU2 + Math.PI) % TAU2 - Math.PI);
      res.worstSeat = Math.max(res.worstSeat, dp); res.worstYaw = Math.max(res.worstYaw, dy);
      if (dp > 0.01 || dy > 0.01) res.seats.push(k + ' f' + f + ' s' + s + ' ' + dp.toFixed(3) + ' m ' + dy.toFixed(3) + ' rad');
    }
  }
  res.errs = [...D._errs.keys()];
  D.dispose();
  // the dynamo built with and without WP-20's g: its static body (the stator, its coils) the same, from the anchor
  const g2 = makeGame(), cam = g2.camera;
  const pn = place(g2, 'dynamo', 8, 8, { empty: true }), pg = place(g2, 'dynamo', 24, 8, { empty: true, tile: { g: DATA.geo.dynamo['0'] } });
  const D2 = new DeviceVisuals(g2, null);
  for (const c of g2.world.chunks.values()) D2.onChunk(c);
  cam.position.set(16.5, 47, 20); cam.lookAt(16.5, 48, 8.5); cam.updateMatrixWorld();
  frames(D2, cam, 40);
  const boxOf = (p) => {
    const d = D2.devAt(p[0], p[1], p[2]), B = new THREE.Box3();
    if (!d.vis) return null;
    d.vis.grp.updateMatrixWorld(true);
    for (const st of d.vis.statics) if (st.part === 'base') B.expandByObject(st.mesh);
    return [B.min.x - p[0], B.min.y - p[1], B.min.z - p[2], B.max.x - p[0], B.max.y - p[1], B.max.z - p[2]].map((x) => +x.toFixed(3));
  };
  res.dynamo = { noG: boxOf(pn), withG: boxOf(pg), errs: [...D2._errs.keys()] };
  D2.dispose();
  return res;
});

// ---------------------------------------------------------------------------------------------- the crowd at the devices
// the hub as the game makes it (index.js: this manager driving standins.js's crowd), nobody near enough to have a model:
// the stand-in of every slot of every holding v1 kind at every facing, drawn where the server holds her on real blueprints
// (DATA.geo's sc) - from the tile the server sends today (no g: the kind's own seats place her) and from one with its g.
// Then devices that break or grow back: frozen, but not who is in them
if (MODE === 'all') {
  const { Hollow } = await import(JS + '/hollow/index.js');
  out.crowd = G(() => {
    const KS = Object.keys(DATA.geo), res = { n: 0, slots: 0, off: [], worst: 0, worstYaw: 0, errs: [] };
    const make = (withG) => {
      const g = makeGame();
      g.env = { daylight: 1 }; g.settings = { gameplay: { show_names: false } }; g.entities.apps = new Map();
      const hub = g.hollow = new Hollow(g), at = {};
      KS.forEach((k, i) => { for (let f = 0; f < 4; f++) at[k + ':' + f] = place(g, k, 8 + i * 7, 8 + f * 8, { empty: true,
        tile: Object.assign({ f, occ: kindMeta(k).seats.map((_, s) => 'n_' + k + f + s) }, withG ? { g: DATA.geo[k][String(f)] } : {}) }); });
      for (const c of g.world.chunks.values()) { hub._chunkTiles(c); hub.devices.onChunk(c); }
      const cam = g.camera;
      cam.position.set(8 + KS.length * 3.5, 62, 21); cam.lookAt(8 + KS.length * 3.5, 42, 20); cam.updateMatrixWorld();
      return { g, hub, at, run: (n) => { for (let i = 0; i < n; i++) { advance(1 / 60); hub.update(1 / 60, cam); } } };
    };
    // every kind four times, each facing another case: broken with its slots still occupied (f 0), broken as it is emptied
    // (f 1), growing back as it is emptied (f 2), emptied (f 3): the figures drawn before, half a second after, and the pose
    // steps of those kept meanwhile; then the first emptied too, and in the second a live woman the crowd draws (too far for
    // her model: entities.js has hidden it) - once she is there, and once she is out again
    const frozen = (W) => {
      const S = W.hub.standins, keyAt = (k, f) => W.at[k + ':' + f].join(','), r = {};
      const figs = (k, f) => kindMeta(k).seats.map((_, s) => S.figureAt(keyAt(k, f), s)).filter(Boolean);
      const count = () => [0, 1, 2, 3].map((f) => KS.reduce((n, k) => n + figs(k, f).length, 0));
      let ver = 1;
      const push = (f, occupied, st) => { ver++; for (const k of KS) W.hub.onDeviceState({ t: 'hdev_state', pos: W.at[k + ':' + f],
        tile: tileFor(k, { f, v: ver, occ: kindMeta(k).seats.map((_, s) => (occupied ? 'n_' + k + f + s : null)), st: Object.assign({}, kindMeta(k).demo.st, st) }) }); };
      push(2, true, { gr: 0.2 });
      W.run(12);                                                            // (growing back, and frozen, by the time it is emptied)
      r.before = count();
      push(0, true, { broken: 1 }); push(1, false, { broken: 1 }); push(2, false, { gr: 0.2 }); push(3, false, {});
      const n0 = KS.map((k) => figs(k, 0)[0]).map((F) => (F ? F.n : NaN));
      W.run(30);
      r.after = count();
      r.still = KS.filter((k, i) => { const F = figs(k, 0)[0]; return !(F && F.n > n0[i] + 3); });
      push(0, false, { broken: 1 });
      const live = KS.map((k) => { const p = W.at[k + ':1'], e = addPerson(W.g, 'live_' + k, p, 0, [p[0] + 0.5, p[1], p[2] + 0.5], kindMeta(k).pose || k); e._shown = true; e._crowd = true; return e; });
      W.run(30);
      r.taken = count();
      r.live = KS.filter((k) => S.drawn.get(keyAt(k, 1) + ':0') !== 'crowd');
      for (const e of live) W.g.entities.map.delete(e.id);
      W.run(30);
      r.gone = count();
      return r;
    };
    const P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
    for (const withG of [false, true]) {
      const W = make(withG);
      W.run(60);
      for (const k of KS) for (let f = 0; f < 4; f++) {
        const p = W.at[k + ':' + f], sc = DATA.geo[k][String(f)].sc;
        res.n++;
        for (let s = 0; s < sc.length; s++) {
          const F = W.hub.standins.figureAt(p.join(','), s);
          res.slots++;
          if (!F) { res.off.push(k + ' f' + f + ' s' + s + (withG ? ' with g' : '') + ' not drawn'); continue; }
          F.world.decompose(P, Q, S);
          const d = Math.hypot(P.x - p[0] - 0.5 - sc[s][0], P.y - p[1] - sc[s][1], P.z - p[2] - 0.5 - sc[s][2]);
          const a = 2 * Math.atan2(Q.y, Q.w) - sc[s][3], dy = Math.abs(Math.atan2(Math.sin(a), Math.cos(a)));
          res.worst = Math.max(res.worst, d); res.worstYaw = Math.max(res.worstYaw, dy);
          if (d > 0.01 || dy > 0.01) res.off.push(k + ' f' + f + ' s' + s + (withG ? ' with g ' : ' ') + d.toFixed(3) + ' m ' + dy.toFixed(3) + ' rad');
        }
      }
      if (!withG) res.frozen = frozen(W);
      res.errs.push(...W.hub.devices._errs.keys(), ...W.hub._errs);
      W.hub.dispose();
    }
    return res;
  });
}

// ---------------------------------------------------------------------------------------------- the KIND v2 contract
// variant (the static body, its batch and its warm-up per kind:variant, from tile.g), atOf (the middle from tile.g), sig
// (the hub signals), hx (per-slot extras for her pose) and sound.fn (another kind's sound) - on the synthetic kinds
if (MODE === 'all' && !ONLY) out.contract = G(() => {
  const res = {};
  {
    const g = makeGame(), cam = g.camera;
    const at = [place(g, 'batchy', 8, 8, { empty: true }), place(g, 'batchy', 11, 8, { empty: true }),
      place(g, 'batchy', 14, 8, { empty: true, tile: { g: { seg: 2 } } }), place(g, 'batchy', 17, 8, { empty: true, tile: { g: { seg: 2 } } })];
    const D = new DeviceVisuals(g, null);
    const calls = [], K = kindDef('batchy'), parts0 = K.parts;
    K.parts = function (q, variant) { calls.push((q < 1 ? 'far ' : '') + (variant || '-')); return parts0.call(this, q, variant); };
    for (const c of g.world.chunks.values()) D.onChunk(c);
    cam.position.set(12.5, 42, 14); cam.lookAt(12.5, 40.5, 8); cam.updateMatrixWorld();
    frames(D, cam, 40);
    const dv = (p) => D.devAt(p[0], p[1], p[2]);
    const top = (kv) => { const geo = D._kgeo[kv] && D._kgeo[kv].base && D._kgeo[kv].base.bone; if (!geo) return null; geo.computeBoundingBox(); return +geo.boundingBox.max.y.toFixed(3); };
    const batches = () => D._batchList.filter((b) => b.count > 0).map((b) => b.key + ' x' + b.count).sort();
    const sameGeo = (d) => !!(d.bat && d.bat.meshes.every((m) => { const mat = m.name.split(' ').pop(); return D._kgeo[d.kv].base[mat] && m.geometry.attributes.position === D._kgeo[d.kv].base[mat].attributes.position; }));
    res.variant = { kv: at.map((p) => dv(p).kv), tops: [top('batchy'), top('batchy:seg2')], batches: batches(), own: at.map((p) => sameGeo(dv(p))), calls: calls.slice().sort() };
    // the first one's g becomes seg 2 (an hdev_state): it leaves its batch, is built again with the other geometry, and the
    // one left alone draws itself
    D.onState({ t: 'hdev_state', pos: at[0], tile: Object.assign(tileFor('batchy', { occ: [null], v: 5 }), { g: { seg: 2 } }) });
    frames(D, cam, 30);
    res.variant.after = { kv: dv(at[0]).kv, built: !!dv(at[0]).vis, bat: dv(at[0]).bat ? dv(at[0]).bat.key : null, lone: dv(at[1]).bat ? dv(at[1]).bat.key : null,
      batches: batches(), own: sameGeo(dv(at[0])) };
    K.parts = parts0;
    res.variant.errs = [...D._errs.keys()];
    D.dispose();
  }
  {
    // origin: a point well off to the model's side, so that a model turned about any other point shows (the dynamo's own, 3 m
    // under its axle, looks the same turned). It must stand at the anchor's floor centre + g.ax whichever way the device
    // faces: in the batch's rows of four devices, one a facing, and in a lone device's own meshes, turned through the four by
    // pushes. Then a push gives one of the four another place and facing: its row goes there, the other three's stay
    const K = kindDef('batchy'), org0 = K.origin, org = new THREE.Vector3(1.5, 0.25, -0.75), v = new THREE.Vector3(), m = new THREE.Matrix4();
    const FRONT = [[0, -1], [1, 0], [0, 1], [-1, 0]];
    // how far a drawn matrix puts the model's origin from where it belongs, and its front (-z) from the facing's
    const off = (M, p, f, ax) => {
      v.copy(org).applyMatrix4(M);
      const d = Math.max(Math.abs(v.x - p[0] - 0.5 - ax[0]), Math.abs(v.y - p[1] - ax[1]), Math.abs(v.z - p[2] - 0.5 - ax[2]));
      v.set(0, 0, -1).transformDirection(M);
      return +Math.max(d, Math.abs(v.x - FRONT[f][0]), Math.abs(v.y), Math.abs(v.z - FRONT[f][1])).toFixed(4);
    };
    const row = (d) => { const M = d.bat.meshes[0]; M.getMatrixAt(d.brow, m); return m.premultiply(M.matrixWorld); };
    const own = (d) => { d.vis.grp.updateMatrixWorld(true); return d.vis.statics.find((s) => s.part === 'base' && s.mesh.visible).mesh.matrixWorld; };
    const midOff = (d, M) => +v.set(K.at[0], K.at[1], K.at[2]).applyMatrix4(M).distanceTo(d.mid).toFixed(4);
    const push = (D, p, ver, f, ax) => D.onState({ t: 'hdev_state', pos: p, tile: tileFor('batchy', { occ: [null], v: ver, f, g: { ax } }) });
    K.origin = org.toArray();
    try {
      const r = res.origin = { rows: [], own: [], mid: 0 };
      {
        const g = makeGame(), cam = g.camera, D = new DeviceVisuals(g, null), ax = [2, 1, -3];
        const at = [0, 1, 2, 3].map((f) => place(g, 'batchy', 8 + f * 6, 8, { empty: true, tile: { f, g: { ax } } }));
        for (const c of g.world.chunks.values()) D.onChunk(c);
        cam.position.set(18, 50, 24); cam.lookAt(18, 41, 6); cam.updateMatrixWorld();
        frames(D, cam, 40);
        const dv = at.map((p) => D.devAt(p[0], p[1], p[2]));
        r.batched = dv.filter((d) => d.bat && d.bat === dv[0].bat).length;
        dv.forEach((d, f) => { r.rows.push(off(row(d), at[f], f, ax)); r.mid = Math.max(r.mid, midOff(d, row(d))); });
        const others = () => [0, 2, 3].map((i) => row(dv[i]).elements.map((x) => +x.toFixed(4)).join()).join('|'), was = others();
        push(D, at[1], 5, 1, [-1, 0.5, 2]); frames(D, cam, 3);
        r.moved = off(row(dv[1]), at[1], 1, [-1, 0.5, 2]);
        push(D, at[1], 6, 3, [-1, 0.5, 2]); frames(D, cam, 3);
        r.turned = off(row(dv[1]), at[1], 3, [-1, 0.5, 2]);
        r.others = was === others() && dv.every((d) => d.bat && d.bat.count === 4);
        r.errs = [...D._errs.keys()];
        D.dispose();
      }
      const g = makeGame(), cam = g.camera, D = new DeviceVisuals(g, null), ax = [-2, 0.5, 1], p = place(g, 'batchy', 8, 8, { empty: true, tile: { g: { ax } } });
      for (const c of g.world.chunks.values()) D.onChunk(c);
      const d = D.devAt(p[0], p[1], p[2]);
      look(cam, d.mid); frames(D, cam, 20);
      for (const f of [0, 1, 2, 3]) { push(D, p, 5 + f, f, ax); frames(D, cam, 3); r.own.push(d.bat ? null : off(own(d), p, f, ax)); r.mid = Math.max(r.mid, midOff(d, own(d))); }
      r.errs.push(...D._errs.keys());
      D.dispose();
    } finally { K.origin = org0; }
  }
  {
    const g = makeGame(), cam = g.camera;
    const p = place(g, 'landmark', 8, 8, { empty: true, tile: { g: { h: [0, 1, 40] } } });
    const D = new DeviceVisuals(g, null);
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(p[0], p[1], p[2]);
    cam.position.set(p[0] + 0.5, p[1] + 1, p[2] + 42.5); cam.lookAt(p[0] + 0.5, p[1] + 1, p[2] + 40.5); cam.updateMatrixWorld();
    frames(D, cam, 20);
    res.atOf = { mid: [d.mid.x - p[0], d.mid.y - p[1], d.mid.z - p[2]].map((x) => +x.toFixed(2)), dist: +d.dist.toFixed(2), tier: d.tierN, built: !!d.vis,
      lightAt: [d.lx - p[0], d.ly - p[1], d.lz - p[2]], errs: [...D._errs.keys()] };
    D.dispose();
  }
  {
    // layoutOf: the pick box, the beacons and the service table of the device's own layout; its g kept over the pushes; an
    // effect at several devices
    const g = makeGame(), cam = g.camera, J = (x) => JSON.parse(JSON.stringify(x));
    const gA = { h: [0, 5, 3], ax: [2, 0, 0], sc: [[0, 1, 0, 0]] };
    const a = place(g, 'fitted', 8, 8, { empty: true, tile: { f: 1, g: J(gA) } }), b = place(g, 'fitted', 20, 8, { empty: true, tile: { dev: 'h1:fitted:2' } });
    const c = place(g, 'fitted', 32, 8, { empty: true, tile: { dev: 'h1:fitted:3', g: { bad: 'throws' } } }), e = place(g, 'fitted', 44, 8, { empty: true, tile: { dev: 'h1:fitted:4', g: { bad: 'form' } } });
    const D = new DeviceVisuals(g, null);
    for (const ch of g.world.chunks.values()) D.onChunk(ch);
    const dv = (p) => D.devAt(p[0], p[1], p[2]), da = dv(a), db = dv(b), r = {};
    cam.position.set(26, 44, 26); cam.lookAt(26, 41, 8); cam.updateMatrixWorld();
    frames(D, cam, 20);
    const hit = (x, y) => { const h = D.pickDevice({ origin: { x, y, z: 16 }, direction: { x: 0, y: 0, z: -1 } }, 9); return h ? [h.pos[0], +h.dist.toFixed(2)] : null; };
    const fields = (d) => ({ pick: d.pick === d.K.pick, beacons: d.beacons === d.K.beacons, service: d.service === null, bk: d.bk.length });
    r.hits = { lamp: hit(8.5, 45), under: hit(10.5, 40.5), own: hit(20.5, 40.5), throws: hit(32.5, 40.5), form: hit(44.5, 40.5) };
    r.fields = { a: fields(da), b: fields(db), c: fields(dv(c)), e: fields(dv(e)) };
    r.point = da.service && da.service._ ? (() => { const w = D._toWorld(da, new THREE.Vector3(...da.service._[1])); return [w.x - a[0], w.y - a[1], w.z - a[2]].map((x) => +x.toFixed(3)); })() : null;
    const L = da.lodR;
    cam.position.set(8.5, 41, 8 + (L.any + L.imp) / 2); cam.lookAt(8.5, 41, 8); cam.updateMatrixWorld();
    frames(D, cam, 60);
    r.beacons = []; for (let i = 0; i < D.imp.n; i++) r.beacons.push([D.imp.pos[i * 3], D.imp.pos[i * 3 + 1], D.imp.pos[i * 3 + 2]].map((x) => +x.toFixed(2)).join(' '));
    r.cols = da.bcol.map((x) => !!x);
    // the pushes: an equal g places nothing again and keeps the device's own; none takes nothing away; another g is another
    // place; another device's tile without one has none
    let placed = 0;
    const P0 = D._place, g0 = da.g;
    D._place = function (d) { placed++; return P0.call(this, d); };
    const push = (extra) => { placed = 0; D.onState({ t: 'hdev_state', pos: a, tile: Object.assign(tileFor('fitted', { occ: [null], f: 1 }), extra) }); return [placed, da.g === g0, +da.pick[0][1].toFixed(2)]; };
    r.push = { same: push({ v: 7, g: J(gA) }), none: push({ v: 8 }), moved: push({ v: 9, g: Object.assign(J(gA), { h: [0, 3, 3] }) }), other: push({ v: 10, dev: 'h1:fitted:9' }) };
    r.after = fields(da);
    // one effect at two devices: each told once, whatever else the list holds
    D.onFx({ t: 'fx', kind: 'hollow_arc', pos: a, also: [b, a, b, null, 'x', [NaN, 1, 2], [900, 40, 900]] });
    r.heard = [da.heard, db.heard, dv(c).heard];
    r.places = [fxPlaces({ pos: [1, 2, 3], also: 'x' }), fxPlaces({ pos: [1, 2, 3], also: Array.from({ length: 40 }, (_, i) => [i, 2, 3]) }).length, fxPlaces({ also: [[1, 2, 3]] }), fxPlaces(null)];
    r.errs = [...D._errs.keys()];
    D.dispose();
    res.layout = r;
  }
  {
    const g = makeGame(), cam = g.camera;
    const p = place(g, 'landmark', 8, 8, { empty: true, tile: { g: { sig: 1 } } });
    const D = new DeviceVisuals(g, null);
    for (const c of g.world.chunks.values()) D.onChunk(c);
    look(cam, D.devAt(p[0], p[1], p[2]).mid);
    const seq = [];
    frames(D, cam, 40, 1 / 60, () => seq.push(D.sig.breath));
    const maxStep = seq.reduce((m, x, i) => Math.max(m, Math.abs(x - (i ? seq[i - 1] : 0))), 0);
    D.onFx({ t: 'fx', kind: 'hollow_heart', pos: [p[0] + 0.5, p[1] + 1, p[2] + 0.5] });
    const shock0 = D.sig.shock;
    frames(D, cam, 70);
    res.sig = { breath: +D.sig.breath.toFixed(3), beat: +D.sig.beat.toFixed(3), maxStep: +maxStep.toFixed(3), shock0, shockAfter: +D.sig.shock.toFixed(3), errs: [...D._errs.keys()] };
    D.dispose();
  }
  {
    const g = makeGame(), cam = g.camera;
    const p = place(g, 'carrier', 8, 8);
    const node = () => ({ connect() {}, disconnect() {}, start() {}, stop() {}, gain: { value: 1, setTargetAtTime() {} }, frequency: { value: 0 } });
    g.audio = { ctx: { currentTime: 0, createOscillator: node, createGain: node }, master: node(), vol: { effects: 0.8 }, _burst() {}, _tone() {} };
    const D = new DeviceVisuals(g, null);
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(p[0], p[1], p[2]);
    look(cam, d.mid, [1, 1.2, 3]);
    frames(D, cam, 40);
    const e0 = D.holdExtras({ at: p, s: 0 }), e1 = D.holdExtras({ at: p, s: 1 });
    res.hx = { e0: e0 ? Object.assign({}, e0) : null, e1: e1 ? Object.assign({}, e1) : null, none: D.holdExtras({ at: [p[0], p[1], p[2] + 9], s: 0 }),
      soundFn: kindMeta('carrier').soundFn || null, sounding: !!d.snd, loud: D._loud.map((x) => x.kind), errs: [...D._errs.keys()] };
    D.dispose();
  }
  return res;
});

// ---------------------------------------------------------------------------------------------- people: person.js's women
// (a third run beside the two: the residues against the game's own figures - person.js's HumanModel posed by poses.js, as
// test_hollow_people.py's device part poses them - not against the skeleton above)
if (MODE === 'people' && !ONLY) {
  class Ctx2D { constructor(c) { this.c = c; }
    getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
    createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
    putImageData() {} fillRect() {} drawImage() {} }
  const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
  class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
  globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
  globalThis.document = { createElement: () => new Canvas() };
  const PM = await import(JS + '/person.js');
  const WOMAN = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' },
    face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
  const HEIGHTS = [1.5, 1.6, 1.67, 1.72, 1.8, 1.85, 1.92];
  let nid = 0;
  const woman = (game, h, at, kind, mode, pos, extra) => {
    const model = new PM.HumanModel(Object.assign({}, WOMAN, { h })), obj = new THREE.Group();
    obj.add(model.group); obj.position.set(pos[0], pos[1], pos[2]);
    game.scene.add(obj);
    const e = { id: 'w' + (nid++), model, obj, last: { name: 'Mara', hold: Object.assign({ k: kind, m: mode, at, s: 0, f: 0, sg: 0.3, sa: 0.2 }, extra || {}) } };
    game.entities.map.set(e.id, e);
    return e;
  };
  // posed as entities.js poses them (and placed by holdPlace where the pose lays her down), then the devices, then the
  // world matrices for the measures
  const step = (game, D, cam, people, n, each, place = false) => {
    for (let i = 0; i < n; i++) {
      for (const e of people) {
        e.model.update(1 / 60, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 });
        if (place) e.model.holdPlace(e.last.hold, 1 / 60);
      }
      advance(1 / 60); D.update(1 / 60, cam); game.scene.updateMatrixWorld(true);
      if (each) each(i);
    }
  };
  // every solid part of a device (its own meshes and what follows her) inside her head box (the head's frame, skin pixels:
  // x and z within 4, y within 0..8) deeper than 0.6 px - test_hollow_people.py's graze: the hair's layer is 0.25 px and a
  // box head's top corners reach a ring resting on the hair; a finger, a stalk or a needle goes deeper
  const HI = new THREE.Matrix4(), MX = new THREE.Matrix4(), IM = new THREE.Matrix4(), VV = new THREE.Vector3();
  const shown = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
  const solidsOf = (D, dev) => {
    const set = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'resin'].map((k) => D.S.m[k])), L = [];
    for (const root of [dev.vis.grp, dev.vis.att]) root.traverse((o) => { if (o.isMesh && set.has(o.material)) L.push(o); });
    return L;
  };
  const intoHead = (D, e, dev, meshes, r) => {
    HI.copy(e.model.j.head.matrixWorld).invert();
    for (const o of meshes) {
      if (!shown(o)) continue;
      const pos = o.geometry.attributes.position, cnt = o.isInstancedMesh ? o.count : 1;
      for (let q = 0; q < cnt; q++) {
        if (o.isInstancedMesh) { o.getMatrixAt(q, IM); MX.multiplyMatrices(HI, o.matrixWorld).multiply(IM); } else MX.multiplyMatrices(HI, o.matrixWorld);
        let n = 0;
        for (let k = 0; k < pos.count; k++) {
          VV.fromBufferAttribute(pos, k).applyMatrix4(MX);
          const d = Math.min(4 - Math.abs(VV.x), VV.y, 8 - VV.y, 4 - Math.abs(VV.z));
          if (d > r.deep) { r.deep = d; r.what = o === dev.vis.halo ? 'halo' : (o.isInstancedMesh ? 'instanced ' : '') + (o.material === D.S.m.bone ? 'bone' : o.material === D.S.m.chitin ? 'chitin' : 'solid'); }
          if (d > 0.6) n++;
        }
        if (n) r.n += n;
      }
    }
  };
  // the Memory Loom: women of 1.50-1.92 m put into looms already built and running (the usual case in play: the halo comes
  // from its rest over the empty chair) - entering and settled, in a turning, a thrashing and a bowed mode
  out.memoryReal = G(() => {
    const g = makeGame(), cam = g.camera, cases = [];
    for (const h of HEIGHTS) for (const mode of ['relive', 'panic', 'despair']) cases.push({ h, mode, at: place(g, 'memory', 8 + cases.length * 4, 8, { empty: true }) });
    const D = new DeviceVisuals(g, null);
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const mid = 8 + cases.length * 2;
    cam.position.set(mid, 43, 18); cam.lookAt(mid, 41, 8); cam.updateMatrixWorld();
    const people = [];
    step(g, D, cam, people, 60);                                            // (built and running, nobody in them: the halos at rest)
    for (const c of cases) {
      const [x, y, z] = c.at, dev = D.devAt(x, y, z);
      c.dev = dev; c.built = !!dev.vis; c.meshes = dev.vis ? solidsOf(D, dev) : [];
      c.e = woman(g, c.h, [x, y, z], 'memory', c.mode, [x + 0.5, y + 0.5, z + 0.5]);
      people.push(c.e);
      c.enter = { n: 0, deep: -9, what: '' }; c.settled = { n: 0, deep: -9, what: '' };
    }
    step(g, D, cam, people, 50, () => { for (const c of cases) if (c.built) intoHead(D, c.e, c.dev, c.meshes, c.enter); });
    step(g, D, cam, people, 40, (i) => { if (i % 2) return; for (const c of cases) if (c.built) intoHead(D, c.e, c.dev, c.meshes, c.settled); });
    const res = cases.map((c) => { const hw = D.haloOf(c.at); return { h: c.h, mode: c.mode, built: c.built, tier: c.dev.tierN,
      enter: [c.enter.n, +c.enter.deep.toFixed(2), c.enter.what], settled: [c.settled.n, +c.settled.deep.toFixed(2), c.settled.what], haloR: hw ? +hw.r.toFixed(3) : null }; });
    const errs = [...D._errs.keys()];
    D.dispose();
    return { cases: res, errs };
  });
  // the Memory Loom through the game's own path: entities.js draws people by its render clock, a little behind the snapshot
  // that says she is held - on her way from the stand cell to the chair, set down on it standing, then sitting - and the hub
  // takes the tile's push, which comes before, with or after that snapshot. Women of 1.50-1.92 m put into looms built and
  // running, from the cell beside the chair and from the one before it (hive v1's and v2's stand cells); let go; and another
  // put into the chair at once or a fifth of a second later. In every drawn frame: nothing solid of the loom in a head
  const { Hollow } = await import(JS + '/hollow/index.js'), { Entities } = await import(JS + '/entities.js');
  globalThis.window = { innerWidth: 800, innerHeight: 600 };
  out.memoryLive = G(() => {
    const g = makeGame(), cam = g.camera, cases = [], later = [], said = new Map();   // (the pushes to come; what the server says of each woman now)
    Object.assign(g, { env: { daylight: 1 }, settings: { gameplay: { show_names: false } } });
    const hub = g.hollow = new Hollow(g), D = hub.devices, E = g.entities = new Entities(g);
    g.scene.add(E.group);
    const MODES = ['relive', 'panic', 'despair', 'plead', 'shield', 'drift', 'terror'];
    for (let n = 0; n < 2 * HEIGHTS.length; n++) {
      const i = n >> 1, beside = n % 2 === 0, f = n % 4, yaw = -f * Math.PI / 2, x = 8 + (n % 5) * 5, z = 8 + Math.floor(n / 5) * 5;
      const [sx, sz] = beside ? [-1, 0] : [0, -1], dx = Math.cos(yaw) * sx + Math.sin(yaw) * sz, dz = Math.cos(yaw) * sz - Math.sin(yaw) * sx;
      const at = place(g, 'memory', x, z, { empty: true, tile: { f } }), h = HEIGHTS[i], h2 = HEIGHTS[HEIGHTS.length - 1 - i];
      cases.push({ h, h2, from: beside ? 'beside' : 'before', mode: MODES[(i + 3 * (n % 2)) % MODES.length], race: [0, -5, 5][n % 3], gap: beside ? 12 : 0,
        at, f, yaw, ver: 1, a: 'a' + n, b: 'b' + n, stand: [x + 0.5 + dx, at[1] + 0.01, z + 0.5 + dz], M: {} });
      E.onApps({ ['a' + n]: Object.assign({}, WOMAN, { h }), ['b' + n]: Object.assign({}, WOMAN, { h: h2, seed: 911 }) });
    }
    const free = (c, id) => said.set(id, { id, type: 'npc', p: c.stand, yaw: c.yaw + Math.PI, anim: 'idle', name: id, v: 0, speed: 0 });
    const held = (c, id, m) => said.set(id, { id, type: 'npc', p: [c.at[0] + 0.5, c.at[1] + 0.5, c.at[2] + 0.5], yaw: c.yaw, anim: 'idle', pose: 'hold', name: id, v: 0,
      expr: ['scared', 0.5], hold: { k: 'memory', m, sg: 0.5, sa: 0.2, ey: 1, at: c.at, f: c.f, s: 0 } });
    const push = (c, id) => hub.onDeviceState({ t: 'hdev_state', pos: c.at, tile: tileFor('memory', { f: c.f, v: ++c.ver, occ: [id] }) });
    let fr = 0, tick = 1000;
    const run = (n, each) => {
      for (let i = 0; i < n; i++, fr++) {
        for (const l of later) if (l.at === fr) l.fn();
        if (fr % 6 === 0) { tick += 2; E.onSnapshot({ t: 'ents', tick, list: [...said.values()] }); }     // (ten a second)
        advance(1 / 60); E.update(1 / 60, cam); hub.update(1 / 60, cam); g.scene.updateMatrixWorld(true);
        if (each) each(i);
      }
    };
    const measure = (phase, who) => {
      for (const c of cases) {
        const e = E.map.get(c[who]), r = c.M[phase] || (c.M[phase] = { n: 0, deep: -9, what: '', frames: 0 });
        if (c.built && e && e.model && e.model.group.visible) { r.frames++; intoHead(D, e, c.dev, c.meshes, r); }
      }
    };
    // the halo against the loom's own bones (the device's frame): the room, in metres, between its tube and their nearest vertex
    const bonesOf = (c) => {
      const v = c.dev.vis, L = [];
      for (const o of c.meshes) if (o !== v.halo && o !== v.lens && o !== v.arms.mesh) for (let k = 0, p = o.geometry.attributes.position; k < p.count; k++) L.push(new THREE.Vector3().fromBufferAttribute(p, k));
      return L;
    };
    const room = () => {
      for (const c of cases) {
        const v = c.dev.vis, n = new THREE.Vector3(0, 1, 0).applyQuaternion(v.haloQ);
        for (const b of c.bones) {
          const a = VV.copy(b).sub(v.haloP).dot(n), d = Math.hypot(Math.sqrt(Math.max(0, VV.lengthSq() - a * a)) - v.haloR, a) - 0.08 * v.haloR;
          if (d < c.room) c.room = d;
        }
      }
    };
    const worn = (c) => { const H = D.haloOf(c.at); return !!(H && H.on && c.dev.vis.lens.visible && c.dev.vis.lensK > 0.9); };
    for (const ch of g.world.chunks.values()) { hub._chunkTiles(ch); D.onChunk(ch); }
    cam.position.set(18.5, 58, 20); cam.lookAt(18.5, 41, 13.5); cam.updateMatrixWorld();
    for (const c of cases) { free(c, c.a); free(c, c.b); }
    run(66);                                                                // (everybody's model built; the looms running, nobody in them)
    for (const c of cases) { c.dev = D.devAt(c.at[0], c.at[1], c.at[2]); c.built = !!(c.dev && c.dev.vis); c.meshes = c.built ? solidsOf(D, c.dev) : []; c.bones = c.built ? bonesOf(c) : []; c.room = 9; }
    // put in (frame 72 is a snapshot's), the tile's push up to 5 frames before or after it
    for (const c of cases) later.push({ at: 72 + c.race, fn: () => push(c, c.a) }, { at: 72, fn: () => held(c, c.a, 'enter') }, { at: 90, fn: () => held(c, c.a, c.mode) });
    run(6);
    run(54, () => { measure('in', 'a'); room(); });
    run(48, (i) => { if (i % 3 === 0) { measure('seated', 'a'); room(); } });
    for (const c of cases) c.on = worn(c);
    // let go, and the next one put into the same chair
    for (const c of cases) later.push({ at: 174, fn: () => { free(c, c.a); push(c, null); } }, { at: 174 + c.gap, fn: () => { held(c, c.b, c.mode); push(c, c.b); } });
    run(78, () => { measure('out', 'a'); measure('next', 'b'); room(); });
    for (const c of cases) c.on2 = worn(c);
    const res = cases.map((c) => ({ h: c.h, h2: c.h2, from: c.from, mode: c.mode, race: c.race, gap: c.gap, built: c.built, tier: c.built ? c.dev.tierN : null, on: c.on, on2: c.on2, room: c.bones.length ? +c.room.toFixed(3) : null,
      M: Object.fromEntries(Object.entries(c.M).map(([k, r]) => [k, [r.n, +r.deep.toFixed(2), r.what, r.frames]])) }));
    const errs = [...D._errs.keys(), ...hub._errs];
    for (const id of [...E.map.keys()]) E.forget(id);
    hub.dispose();
    return { cases: res, errs };
  });
  // the Hush Cradle: women of 1.50-1.92 m curled in the cradle pose (drift, doze, struggle, wake), laid down by holdPlace as
  // entities.js lays them; measured in the cradle's own frame (its rocking part's: she rocks with it) - the bed's top under
  // every vertex of her (the gap: while she is laid onto it, the pad giving, and at rest), her highest point at the head
  // end against the canopy's rim, nothing of her through the canopy
  out.cradleReal = G(() => {
    const g = makeGame(), cam = g.camera, cases = [], CC = cradleCanopy();
    for (const h of [1.5, 1.6, 1.67, 1.75, 1.85, 1.92]) for (const mode of ['drift', 'doze', 'struggle', 'wake']) {
      const n = cases.length, at = place(g, 'cradle', 8 + (n % 12) * 4, 8 + Math.floor(n / 12) * 8, { empty: true });
      cases.push({ h, mode, at });
    }
    const people = [];
    for (const c of cases) {
      const [x, y, z] = c.at;
      c.e = woman(g, c.h, [x, y, z], 'cradle', c.mode, [x + 0.5, y - 3.6, z + 0.5], { sg: c.mode === 'struggle' ? 0.8 : 0.2, sa: 0.3 });
      people.push(c.e);
      Object.assign(c, { gap: 9, gapAt: null, below: 0, gapL: 9, belowL: 0, top: -9, thru: 0, n: 0 });
    }
    const D = new DeviceVisuals(g, null);
    for (const ch of g.world.chunks.values()) D.onChunk(ch);
    cam.position.set(30, 40, 26); cam.lookAt(30, 46.4, 12); cam.updateMatrixWorld();
    const inv = new THREE.Matrix4(), M = new THREE.Matrix4(), V = new THREE.Vector3(), cc = CC.c;
    step(g, D, cam, people, 240, (i) => {
      const rest = i >= 120;                                               // (laid down in her first second; at rest from 2 s)
      if (rest ? i % 6 : i % 2) return;
      for (const c of cases) {
        const dev = D.devAt(c.at[0], c.at[1], c.at[2]);
        if (!dev.vis) continue;
        const give = dev.vis.pad ? dev.vis.pad.position.y : 0;
        inv.copy(dev.vis.rockIn.matrixWorld).invert();
        c.e.model.group.traverse((o) => {
          if (!o.isMesh || !o.visible || !o.geometry || !o.geometry.attributes.position) return;
          M.multiplyMatrices(inv, o.matrixWorld);
          const pos = o.geometry.attributes.position;
          for (let k = 0; k < pos.count; k++) {
            V.fromBufferAttribute(pos, k).applyMatrix4(M);
            c.n++;
            if (V.x < -1.22 || V.x > 0.42 || V.z < -0.88 || V.z > 0.38) continue;
            const gap = V.y - cradleBedTop(V.x, V.z) - give;
            if (!rest) { if (gap < c.gapL) c.gapL = gap; if (gap < 0) c.belowL++; continue; }
            if (gap < c.gap) { c.gap = gap; c.gapAt = [+V.x.toFixed(3), +V.y.toFixed(3), +V.z.toFixed(3)]; }
            if (gap < 0) c.below++;
            if (V.x < -0.4 && V.y > c.top) c.top = V.y;
            if (V.x <= cc[0] && V.y > CC.rimY && Math.hypot(V.x - cc[0], V.y - cc[1], V.z - cc[2]) > CC.r) c.thru++;
          }
        });
      }
    }, true);
    const res = cases.map((c) => ({ h: c.h, mode: c.mode, built: !!D.devAt(c.at[0], c.at[1], c.at[2]).vis, n: c.n, gapMm: +(c.gap * 1000).toFixed(1), gapAt: c.gapAt,
      below: c.below, gapLMm: +(c.gapL * 1000).toFixed(1), belowL: c.belowL, top: +c.top.toFixed(3), thru: c.thru }));
    const errs = [...D._errs.keys()];
    D.dispose();
    return { cases: res, rimY: +CC.rimY.toFixed(3), errs };
  });
}
console.log(JSON.stringify(out));
"""


HEAP_KIND = 64                  # bytes a frame a kind's device may allocate (V8's new space, optimised code)
KEYS = []                       # --kind <key>[,<key>]: these kinds alone
NEW = {row[0] for row in NEW_KINDS}


def server_data():
    """The registry (blocks, with the 33 new kinds' rows WP-31 will add where they are missing, and the synthetic kinds),
    each live kind's KindSpec slots, pose and published st keys, the budget classes, the effect kinds of integration 3.5
    and the cradle's measured numbers."""
    from sentient.world import blocks as B
    from sentient.hollow import kindspec as KS
    blocks = B.client_registry()
    names = {b["name"] for b in blocks if b}
    nid = max(b["id"] for b in blocks if b) + 1
    extra = [(k, shape) for k, shape, *_ in NEW_KINDS] + SYNTH
    for k, shape in extra:
        if "hdev_" + k in names:
            continue
        blocks.append({"id": nid, "name": "hdev_" + k, "solid": shape not in ("chain",), "shape": shape, "color": [60, 60, 60]})
        nid += 1
    specs = {}
    for k in KS.BLOCK_ORDER:
        r = KS.spec(k)
        specs[k] = {"slots": int(r["slots"]), "pose": r["pose"] if r.get("holds") else None, "st": {key: v for key, v in (r.get("st") or {}).items()},
                    "live": bool(r["live"])}
    return {"blocks": blocks, "specs": specs, "generic": list(KS.GENERIC_ST), "serverOnly": SERVER_ONLY, "geo": server_geometry(specs),
            "newSlots": {k: n for k, _, _, _, n in NEW_KINDS}, "synth": [k for k, _ in SYNTH],
            "classes": {"hero": {"draws": 14, "drawsFar": 4, "tris": 30000}, "standard": {"draws": 9, "drawsFar": 4, "tris": 14000},
                        "row": {"draws": 7, "drawsFar": 4, "tris": 8000}, "fixture": {"draws": 10, "drawsFar": 4, "tris": 14000}},
            "fxKinds": ["hollow_arc", "hollow_peal", "hollow_haze", "hollow_startle", "hollow_capsule", "hollow_bobbin", "hollow_flask", "hollow_heart",
                        "hollow_strike", "hollow_scream", "hollow_seen", "hollow_missing", "hollow_vent", "hollow_jam", "hollow_grow", "hollow_overload",
                        "hollow_hold_noise", "hollow_free", "hollow_mark", "hollow_gem", "hollow_crack", "hollow_chord", "hollow_pulse", "hollow_crown",
                        "hollow_tether", "hollow_beam", "hollow_shed", "hollow_maw", "hollow_mask", "hollow_land", "hollow_hold", "hollow_gulp"],
            "cradle": CRADLE, "only": KEYS}


# how many devices of real blueprints the layouts below were read from, by generator; and every layout that is not its kind's
# and facing's one (none)
LAYOUTS, ODD_LAYOUTS = {}, []


def blueprint_layouts(blueprints):
    """{kind: {facing: [g, ...]}}: every different static g (integration 3.8, Devices.geometry) among the devices of these
    blueprints [(generator, size, blueprint)] - each device made as a hive's is, by the server's own Devices.make (where it
    holds each slot's body: a dynamo's walkers on the blueprint's `walk` cells, a kind's body_at for the rest), the hive
    turned each of its four ways; and how many devices that is."""
    import hollowstand as HS
    from sentient.hollow import stamp as ST
    H, out, n = HS.stand_h(), {}, 0
    for i, (gen, size, bp) in enumerate(blueprints):
        for rot in range(4):
            hive = dict(HS._base_record("bp%d" % i, 4242, "labor", size, (1000, 60, 1000)), rot=rot, gen=gen)
            to_world, turn = ST.transform(hive, bp)
            for spec in bp["devices"]:
                dev = H.devices.make(hive, spec, to_world, turn)
                gs = out.setdefault(spec["kind"], {}).setdefault(str(dev["f"]), [])
                n += 1
                if dev["g"] not in gs:
                    gs.append(dev["g"])
    return out, n


def server_geometry(specs):
    """The tile's static g of every holding v1 kind at each facing f, as the server makes it for the devices of real
    blueprints (N-5b; integration 3.8; v1's generator in its three sizes): sc - where it holds each slot's body less the
    anchor cell's floor centre, [dx, dy, dz, yaw], world axes; ax - the centroid of sc for a kind of many places (no v1 kind
    has a hub, gut, spire or wheel centre). One g a kind and facing, whatever the hive (hold_against_v2: generator v2's)."""
    from sentient.hollow.hive_gen import build_hive
    real, LAYOUTS["v1"] = blueprint_layouts([(1, size, build_hive(4242, "labor", size)) for size in ("small", "medium", "large")])
    from sentient.hollow import devices as HD
    HD.load_kinds()
    out = {}
    for k, sp in specs.items():
        K = HD.KINDS.get(k)
        # (a kind of the factory's has the g its own row makes - its hub, gut, spire - judged by test_hollow_kind.py's seats)
        if k in NEW or not sp["live"] or not sp["slots"] or K is None:
            continue
        per = {}
        for f, gs in sorted(real.get(k, {}).items()):
            per[f] = gs[0]
            ODD_LAYOUTS.extend("%s f%s %s" % (k, f, g) for g in gs[1:])
        out[k] = per
    return out


def hold_against_v2(geo):
    """The layouts the browser is shown (geo) against generator v2's own small hive: every device there has its kind's."""
    from sentient.hollow.hive_gen2 import build_hive2
    real, LAYOUTS["v2"] = blueprint_layouts([(2, "small", build_hive2(7, "harvest", "small", blocks=False))])
    ODD_LAYOUTS.extend("%s f%s %s (generator v2)" % (k, f, g) for k in geo for f in "0123" for g in real.get(k, {}).get(f, ["none"]) if g != geo[k].get(f))


# the Hush Cradle's numbers (devices.js gives the canopy's: cradleCanopy): the bed's long edges, and her highest point at the
# head end - the shoulder of person.js's tallest woman (1.92 m) curled in the cradle pose reaches -2.734 m in the cradle's
# frame; the people run measures every woman of 1.50-1.92 m live and fails if one rises above this, the all run's "nothing
# over the bed" check reaches up to it
CRADLE = {"bedZ": [-0.9, 0.4], "herTop": -2.72}


def main():
    t0 = time.time()
    from hollowstand import kinds_asked
    KEYS.extend(kinds_asked())
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    try:
        data = server_data()
    except Exception as e:                       # (the server's tables are needed: the registry sync is half the point)
        check(False, "the server's registry and KindSpec rows load (%r)" % (e,))
        return 1
    tmp = tempfile.mkdtemp(prefix="hollow_factory_client_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        # two copies of the client: js/ on the counting three, jsp/ on the plain one (the heap run)
        for tree, mod in (("js", "three_counted.mjs"), ("jsp", "three_plain.mjs")):
            target = "file://" + os.path.join(tmp, mod).replace("\\", "/")
            for sub in ("", "hollow", "weapons"):
                os.makedirs(os.path.join(tmp, tree, sub), exist_ok=True)
                src = os.path.join(ROOT, "web", "js", sub)
                for name in os.listdir(src):
                    if not name.endswith(".js"):
                        continue
                    with open(os.path.join(src, name), "r", encoding="utf-8") as f:
                        txt = f.read().replace("from 'three'", "from '%s'" % target)
                    with open(os.path.join(tmp, tree, sub, name), "w", encoding="utf-8") as f:
                        f.write(txt)
            # the synthetic kinds, added to an aggregator (and a stub for any of the 33 its aggregator should fail to list)
            hol = os.path.join(tmp, tree, "hollow")
            with open(os.path.join(hol, "kind_synth_all.js"), "w", encoding="utf-8") as f:
                f.write(SYNTH_KINDS.replace("from 'three'", "from '%s'" % target))
            groups = {"fold": [], "works": [], "engine": [], "every": []}
            for k, shape, grp, tier, slots in NEW_KINDS:
                groups[grp].append((k, shape, tier, slots))
            for grp, rows in groups.items():
                path = os.path.join(hol, "kinds_%s.js" % grp)
                with open(path, "r", encoding="utf-8") as f:
                    txt = f.read()
                add = ["import { stubKind as __stub } from './kinds_common.js';"]
                if grp == "fold":
                    add.append("import { batchy as __b, batchySound as __bs, landmark as __l, carrier as __c, fitted as __f } from './kind_synth_all.js';")
                    add.append("if (!KIND.batchy) KIND.batchy = __b; if (!SOUND.batchy) SOUND.batchy = __bs; if (!KIND.landmark) KIND.landmark = __l;"
                               " if (!SOUND.landmark) SOUND.landmark = __bs; if (!KIND.carrier) KIND.carrier = __c; if (!KIND.fitted) KIND.fitted = __f;")
                for k, shape, tier, slots in rows:
                    add.append("if (!KIND.%s) KIND.%s = __stub(%s, %s);" % (k, k, json.dumps(k), json.dumps({"shape": shape, "tier": tier, "slots": slots, "deck": grp})))
                with open(path, "w", encoding="utf-8") as f:
                    f.write(txt + "\n" + "\n".join(add) + "\n")
        with open(os.path.join(tmp, "three_counted.mjs"), "w", encoding="utf-8") as f:
            f.write(COUNTED_THREE % (three, three))
        with open(os.path.join(tmp, "three_plain.mjs"), "w", encoding="utf-8") as f:
            f.write("export * from '%s';\nexport const COUNT = { n: 0, by: {} };\n" % three)
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "data.json"), "w") as f:
            json.dump(data, f)
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS)
        # (--expose-gc for the heap's windows; V8's tier-up early - after 100 calls, not 3000 - so that the steady state of
        # 4 is reached in a second: the optimised code is the code V8 makes anyway; and in the heap run its optimising done
        # in step with the script, not on a thread beside it, so that the state reached - and the bytes measured - are the
        # same on every run). The three runs at once: all, heap and people (the residues against person.js's women).
        flags = ["--expose-gc", "--invocation-count-for-turbofan=100", "--invocation-count-for-maglev=50", "--minimum-invocations-after-ic-update=10"]
        url = "file://" + tmp.replace("\\", "/")
        procs = {mode: subprocess.Popen([node] + flags + (["--no-concurrent-recompilation"] if mode == "heap" else []) + [os.path.join(tmp, "run.mjs"), url, mode],
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=tmp) for mode in ("all", "heap", "people")}
        try:
            hold_against_v2(data["geo"])         # (built beside the runs: this process is idle otherwise)
        except Exception as e:
            check(False, "generator v2's small hive builds and its devices are made (%r)" % (e,))
        outs = {}
        for mode, pr in procs.items():
            try:
                so, se = pr.communicate(timeout=240)
            except subprocess.TimeoutExpired:
                pr.kill()
                so, se = pr.communicate()
            try:
                outs[mode] = json.loads(so.strip().splitlines()[-1])
            except (ValueError, IndexError):
                check(False, "the device renderer ran in Node (%s run: %s)" % (mode, se.strip()[-2500:] or so.strip()[-2500:]))
                return 1
        res = outs["all"]
        res["heap"] = outs["heap"].get("steady")
        res["people"] = outs["people"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    judge(res)
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.1fs" % (time.time() - t0))
    return 1 if FAILS else 0


def bad(section, res):
    if res is None and KEYS:
        return True                              # (--kind: a section about one fixed machine, left out)
    if isinstance(res, dict) and res.get("err"):
        check(False, "%s ran (%s)" % (section, res["err"][:1500]))
        return True
    return False


def judge(res):
    from test_hollow import FORBIDDEN
    from test_hollow_lines import SEXUAL
    import re
    # 1. registry sync
    R = res["reg"]
    if not bad("the registry sync", R):
        check(not R["missing"] and (R["kinds"] == len(KEYS) if KEYS else R["kinds"] >= 47 + len(SYNTH) and R["v1"] == 14),
              "a kind for every hdev_ block of the registry: the 14 of today, the 33 new (stubs until their waves), the synthetic (%d; missing %s)"
              % (R["kinds"], R["missing"]))
        check(not R["fields"], "every kind has tier, lod, demo, view, detail, cam and budget (%s)" % (R["fields"][:6] or "all"))
        check(not R["seats"], "every holding kind has as many seats as the server's slots (%s)" % (R["seats"][:6] or "all"))
        check(not R["poses"], "every holding kind's pose is in HOLD_KINDS and is the server's hold.k (%s)" % (R["poses"][:6] or "all"))
        check(not R["budgets"], "every kind's budget fits its class (CLIENT 0.4: hero 14/4/30k, standard 9/4/14k, row 7/4/8k, fixture 10/4/14k) (%s)"
              % (R["budgets"][:4] or "all"))
        check(not R["reads"] and not R["unread"], "every published st key has a reader and every key read is published (%s; %s)" % (R["reads"], R["unread"]))
        check(not R["stubsLive"], "no live kind is still a stub (%s)" % R["stubsLive"])
        check(not R["sounds"], "every SOUNDING entry is a kind (%s)" % R["sounds"])
    words = []
    prefix = re.compile(r"\b(?:%s)\w*" % "|".join(re.escape(w) for w in sorted(FORBIDDEN, key=len, reverse=True)), re.I)
    whole = re.compile(r"\b(?:%s)\b" % "|".join(re.escape(w) for w in sorted(SEXUAL, key=len, reverse=True)), re.I)
    caul = re.compile(r"caul(?!dron|k)|womb(?!at)", re.I)
    strs = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`")
    for name in ("devices.js", "kinds_common.js", "kinds_fold.js", "kinds_works.js", "kinds_engine.js", "kinds_every.js"):
        with open(os.path.join(ROOT, "web", "js", "hollow", name), encoding="utf-8") as f:
            src = f.read()
        for m in strs.finditer(src):
            for rx in (prefix, whole):
                for w in rx.findall(m.group(0)):
                    if w.lower() in ("sex",):
                        continue
                    words.append((name, w))
        words += [(name, w) for w in caul.findall(src)]
    check(not words, "the client half of the word scans over the renderer's own files (strings; 'caul' and 'womb' anywhere) (%s)" % words[:6])

    # 3. every kind
    E = res["every"]
    if not bad("every kind", E):
        errs = res.get("everyErrs") or []
        check(not errs, "every kind builds and runs occupied, empty, broken, growing, dormant, faulty, failing, near, far and in the beacon tier (%s)" % errs[:4])
        nb = [k for k, r in E.items() if not (r["builtNear"] and r["tierNear"] == 0 and r["tierFar"] == 1)]
        check(not nb, "every kind is built near and drawn in its far tier between its radii (%s)" % nb)
        yard = max(0.05, (res.get("heap") or {}).get("yardMs") or 0)       # (0.05 ms, or what it is on this machine now)
        over, farbad, tris, verts, slow, impbad = [], [], [], [], [], []
        for k, r in E.items():
            n, f = r["near"], r["far"]
            # (v1's kinds against the numbers below; a factory kind against the budget it declares, which section 1 holds to its class)
            b = BUDGETS.get(k) or (r["budget"] if k in NEW else None)
            if b is None:
                continue
            if n["draws"] > b["draws"] or n["tris"] + (n["batchTris"] if n["batched"] else 0) > b["tris"]:
                over.append("%s near %d draws %d tris (%s)" % (k, n["draws"], n["tris"] + n["batchTris"], b))
            if f["draws"] > b["drawsFar"]:
                farbad.append("%s far %d draws (%d)" % (k, f["draws"], b["drawsFar"]))
            near_t = n["tris"] + n["batchTris"]
            far_t = f["tris"] + f["batchTris"]
            if near_t and not r["stub"] and far_t > 0.4 * near_t + 1:
                tris.append("%s far %d of near %d" % (k, far_t, near_t))
            cls = CLASS_VERTS[TIER.get(k) or r["cls"]]
            # (CLIENT 0.4: the merged base within 20k, a hero's 32k; its far part - every static part at the far quality -
            # within 6k, whatever the class)
            if r["staticVerts"] > cls[0] or (r["far"] and r["farVerts"] > cls[1]):
                verts.append("%s %d / far %d" % (k, r["staticVerts"], r["farVerts"]))
            fm = (res.get("heap") or {}).get("frameMs", {}).get(k)
            if fm is None and not r["stub"] or fm is not None and fm > yard:
                slow.append("%s not timed" % k if fm is None else "%s %.4f ms" % (k, fm))
            if "imp" in r and (r["imp"]["grp"] or r["tierImp"] != 2):
                impbad.append(k)
        check(not over, "every kind near (occupied, with her attachments) within its budget - a batched kind's own draws, its body the batch's (%s)" % over[:5])
        check(not farbad, "every kind far within its far draws (<= 4, <= 2 of its own when batched) (%s)" % farbad[:5])
        check(not tris, "the far model's triangles at most 40 %% of the near ones (%s)" % tris[:5])
        check(not verts, "static vertices within the class (20k, hero 32k), the far part within 6k (%s)" % verts[:5])
        check(not slow and (res.get("heap") or {}).get("frameMs"), "frame() at most 0.05 ms a device (the middle of 600 frames of the warm scene; the same frames' fixed piece of work, 0.05 ms on a "
              "quiet machine, took %.4f) (%s)" % ((res.get("heap") or {}).get("yardMs") or 0, slow[:5]))
        check(not impbad, "in the beacon tier a kind draws only its beacons (%s)" % impbad)
        hung = {k: r["hung"] for k, r in E.items()}
        hb = ["%s %s" % (k, h) for k, h in hung.items() if h[1] != h[0] or h[2] or bool(h[3]) != bool(h[0]) or (k in HANG and not h[0])]
        check(not hb, "what a kind hangs on her joints (cuffs, a mask, tendrils, a lens) stays as it breaks with her in it, is gone once she is out of it "
              "and there again when it is mended round her (%s; %s)" % (hb[:3], {k: h[0] for k, h in hung.items() if h[0]}))
        print("     near / far (draws, triangles; batched: + the batch's): %s" % ", ".join(
            "%s %d/%d %d/%d" % (k, r["near"]["draws"], r["far"]["draws"], r["near"]["tris"] + r["near"]["batchTris"], r["far"]["tris"] + r["far"]["batchTris"])
            for k, r in E.items() if k in BUDGETS or not r["stub"] and k in NEW))
        print("     frame() ms a device (warm): %s" % ", ".join("%s %.4f" % (k, ((res.get("heap") or {}).get("frameMs") or {}).get(k) or 0) for k, r in E.items() if k in BUDGETS or not r["stub"] and k in NEW))

    # 4 / 5
    S = res["steady"]
    if not bad("the steady state", S):
        a = S["alloc"]
        check(a["builtAll"] >= a["total"] * 0.9 and (KEYS or a["batches"] >= 4), "the steady scene: %d of %d devices built, %d batches" % (a["builtAll"], a["total"], a["batches"]))
        check(a["three"] == 0 and a["typed"] == 0, "no THREE object and no typed array made in 600 frames with power, states and Looks flipping (%s)" % a)
        Hp = res.get("heap") or {}
        if not bad("the steady state (the heap run)", Hp):
            h = Hp["alloc"]
            # (a bound for every kind, not one for all of them together: a machine added never eats another's share, and the one
            # that makes garbage is named)
            K = Hp["heapKind"]
            over = {k: v for k, v in K.items() if v is None or v > HEAP_KIND}
            check(h["gc"] and K and not over, "the JS heap's new space grows at most %d bytes a frame for each kind's device in the steady state (%s; the "
                  "most: %s)" % (HEAP_KIND, over or "none over", ", ".join("%s %s" % (k, K[k]) for k in
                  sorted(K, key=lambda k: -(K[k] or 0))[:6])))
            per = Hp["heapBase"] / max(1, h["total"])
            # (one kind on its own - --kind - has no scene the renderer's share could be spread over: printed below, judged in the whole)
            check(per <= HEAP_KIND or KEYS, "... and the renderer's own at most as much a device (%.1f: %s over %d devices, every machine's frame() still)"
                  % (per, Hp["heapBase"], h["total"]))
            print("     the whole scene: %s B a frame over %d windows, worst %s; %s measured, the harness's own %s; %d devices"
                  % (h["heapPerFrame"], h["windows"], h["worstWindow"], h["raw"], h["harness"], h["total"]))
        L = S["light"]
        check(L["watched"] > (0 if KEYS else 300) and L["maxDelta"] <= 0.25, "no watched glow changes by more than 0.25 a frame (glows, instance colours, batch columns, lamps, beacons) (%s)" % L)
        check(not S["errs"], "... without an error (%s)" % S["errs"][:4])

    # 6. tiers
    T = res["tiers"]
    if not bad("the tiers", T):
        wrong = []
        for k, r in T.items():
            if k.startswith("_"):
                continue
            n = len(r["edges"])
            want_out = [[i, i + 1] for i in range(n)]
            want_in = [[i + 1, i] for i in reversed(range(n))]
            if r["out"] != want_out or r["in"] != want_in:
                wrong.append("%s out %s in %s at edges %s" % (k, r["out"], r["in"], r["edges"]))
            if r["beaconsNear"] > 0.001:
                wrong.append("%s beacons near (%.3f)" % (k, r["beaconsNear"]))
            if r["beaconsImp"] is not None and r["beaconsImp"] < 0.05:
                wrong.append("%s no beacon in the beacon tier" % k)
            if r["errs"]:
                wrong.append("%s %s" % (k, r["errs"][:2]))
        check(not wrong, "every kind's tiers change 2 m past each radius going out and 2 m inside it coming in; beacons only far (%s)" % wrong[:5])
        ls = T["_lodScale"]
        check(ls["before"] == 0 and ls["slow"]["scale"] < 0.7 and ls["slow"]["tier"] == 1 and ls["fast"]["scale"] == 1 and ls["fast"]["tier"] == 0,
              "slow frames shrink a hero kind's radii (lodScale %s: an organ %d m off goes far), fast frames grow them back (%s)" % (ls["slow"], ls["full"] - 8, ls["fast"]))

    # 7. building
    B = res["build"]
    if not bad("building", B):
        check(B["built"] == B["devices"] and 0 < B["frames"] <= 40, "every kind x 4 devices appearing at once all built within 40 frames (%d of %d in %d frames)"
              % (B["built"], B["devices"], B["frames"]))
        check(B["maxPer"] <= 6 and B["minPer"] >= 1, "at most 6 builds a frame and at least one while any wait (%d..%d)" % (B["minPer"], B["maxPer"]))
        check(B["nearestFirst"], "the nearest first: no device of a merged kind left nearer than the farthest built that frame (%s)" % B["order"])
        check(B["merges"] >= B["devices"] // 4 and not B["errs"], "every kind merged once, ahead of need or for its first build (%d merges; %s)" % (B["merges"], B["errs"][:3]))
        Sl = B["slow"]
        check(Sl["maxMerges"] <= 1 and Sl["built"] == Sl["devices"] >= (len(KEYS) or 47) and Sl["frames"] > 0 and not Sl["errs"],
              "... where a merge costs (2.5 ms each), never two in a frame - a cold build's merge and a warm-up merge (CLIENT 0.4) - and every device built "
              "(%s; where merges are cheap at most %d a frame)" % (Sl, B["maxMerges"]))

    # 8. batches
    Bt = res.get("batches")
    if not bad("the batches", Bt):
        f = Bt["first"]
        berth = {b["part"]: b for b in f["berth"]}
        rest = {b["part"]: b for b in f["rest"]}
        check("base" in berth and berth["base"]["meshes"] == berth["base"]["mats"] and berth["base"]["count"] == 30 and "base" in rest and rest["base"]["count"] == 14,
              "30 berths and 14 rest niches: one InstancedMesh per material per part per deck (%s; %s)" % (f["berth"], f["rest"]))
        check(f["ownVisible"] == 0, "a batched device's own static meshes are hidden (the batch draws its body) (%d)" % f["ownVisible"])
        check(Bt["berthGrows"] == 1, "the berths' batch grows by doubling once (16 -> 32) (%s)" % Bt["berthGrows"])
        check(f["rows"]["bad"] == 0 and Bt["checks"] and Bt["last"]["bad"] == 0 and Bt["last"]["rows"] >= 40,
              "random removals and returns keep every device's row its own, at its own place (%s; worst %d; last %s)" % (f["rows"], Bt["worst"], Bt["last"]))
        check(not Bt["lone"]["batched"] and Bt["lone"]["own"] > 0 and not Bt["errs"], "a lone device of a batched kind draws itself (%s; %s)" % (Bt["lone"], Bt["errs"][:3]))

    # 12. effects and sound
    F = res["fx"]
    if not bad("effects and sound", F):
        check(F["sent"] > (30 if KEYS else 1000) and not F["errs"], "every hollow_* effect at every kind and junk ones go through onFx without an error (%d; %s)" % (F["sent"], F["errs"][:3]))
        check(F["light"]["maxDelta"] <= 0.25, "... and the kicks they give keep the light rule (%s)" % F["light"])
        so = F["sound"]
        check(so["nearest"] and all(k in so["loud"] for k in so["nearest"]) and len([k for k in so["loud"] if k != "landmark"]) == 3 and so["landmarks"] == [-20, 40],
              "the nearest three sounding devices within their radius sound, and the two nearest of three landmarks beyond them (%s; nearest %s; landmarks at x %s)"
              % (so["loud"], so["nearest"], so["landmarks"]))
        check(so["after"]["live"] == 0 and so["after"]["sounding"] == 0 and so["disposed"] == 0 and not so["errs"],
              "walking away stops and lets go of every node (%s)" % so["after"])

    # residues
    C = res.get("cradle")
    if not bad("the cradle", C):
        m = C["memb"]
        check(m["meshes"] <= 2 and m["minY"] >= C["rimY"] - 0.01 and m["maxX"] <= -0.72 + 1e-3,
              "the Hush Cradle's only membrane is its canopy: over the head end only, its rim at %.2f m - above her (audit A3: no sac round her) (%s)" % (C["rimY"], m))
        check(C["inSide"] == 0 and C["sideVerts"] > 0 and C["overBed"] == 0,
              "its sides are open: nothing solid between the rails and the canopy's rim but its two posts and the cords, nothing over the bed up to her "
              "highest point (%.2f m) (%d of %d; %d)" % (CRADLE["herTop"], C["inSide"], C["sideVerts"], C["overBed"]))
        check(abs(C["rock"]["rx"] - 0.03) < 0.005 and abs(C["rock"]["rz"] + 0.04) < 0.005 and not C["errs"],
              "the cradle rocks with her (holdGroup's turn less the lie) (%s; %s)" % (C["rock"], C["errs"][:3]))
    Hl = res.get("halo")
    if not bad("the halo", Hl):
        badh = [x for x in Hl if x["inside"] or x["deep"] > -0.1 or x["errs"] or not x["haloOf"] or x["tier"] != 0]
        check(not badh, "the Memory Loom's halo clears the head and the hair of women 1.50-1.92 m, head upright or tilted (%s)" % badh[:3])
        check(all(6.2 <= x["minR"] and x["maxR"] <= 7.6 and 7.5 <= x["minY"] <= 9.2 for x in Hl),
              "... a ring just over her crown, sized from her head (%s)" % ", ".join("%.2f m %.2f" % (x["h"], x["radiusM"]) for x in Hl if x["tilt"] == 0))
    # the residues against person.js's women (the people run)
    if KEYS:
        return
    M = (res.get("people") or {}).get("memoryReal")
    if M is None:
        check(False, "the Memory Loom with person.js's women ran (nothing came back)")
    elif not bad("the Memory Loom with person.js's women", M):
        cs = M["cases"]
        unbuilt = [c for c in cs if not c["built"] or c["tier"] != 0 or c["haloR"] is None]
        check(len(cs) == 21 and not unbuilt and not M["errs"], "the Memory Loom with person.js's women of 1.50-1.92 m (posed by poses.js): 21 looms "
              "built near and their halos fitted (%s; %s)" % (unbuilt[:2], M["errs"][:3]))
        ins = [c for c in cs if c["enter"][0] or c["settled"][0]]
        near = max(cs, key=lambda c: max(c["enter"][1], c["settled"][1]))
        check(not ins, "... nothing of it in her head when she is put into a loom already built - the halo coming down from its rest over "
              "every head and narrowing onto hers, then settled: the stalk, the knuckle, the arms, the halo, the lens; relive, panic, despair "
              "(%d of %d cases deeper than 0.6 px: %s; the nearest %.2f px into the box: %.2f m %s, %s)"
              % (len(ins), len(cs), [(c["h"], c["mode"], c["enter"], c["settled"]) for c in ins[:3]], max(near["enter"][1], near["settled"][1]), near["h"],
                 near["mode"], near["enter"][2] if near["enter"][1] >= near["settled"][1] else near["settled"][2]))
    L = (res.get("people") or {}).get("memoryLive")
    if L is None:
        check(False, "the Memory Loom through entities.js ran (nothing came back)")
    elif not bad("the Memory Loom through entities.js", L):
        cs, PH = L["cases"], {"in": "on her way in", "seated": "seated", "out": "let go", "next": "the next one"}
        off = [c for c in cs if not c["built"] or c["tier"] != 0 or not c["on"] or not c["on2"] or any(c["M"].get(p, [0] * 4)[3] < 15 for p in PH)]
        check(len(cs) == 14 and not off and not L["errs"], "the Memory Loom through the game's own path (entities.js between two snapshots, the hub's pushes): women of "
              "1.50-1.92 m put in from the cell beside the chair and from the one before it, let go, the next one put into it at once - the halo comes down onto "
              "each of them and the lens opens before her eyes (%s; %s)" % (off[:1], L["errs"][:3]))
        all_ = [(c["M"][p][1], c["h2"] if p == "next" else c["h"], PH[p], c["mode"], "from " + c["from"], c["M"][p][2], c["M"][p][0]) for c in cs for p in PH if p in c["M"]]
        ins = sorted((a for a in all_ if a[6]), reverse=True)
        check(all_ and not ins, "... nothing solid of it in a head in any drawn frame, on her way in, seated, let go or put in next (%d of %d deeper than 0.6 px: %s; "
              "the nearest %s)" % (len(ins), len(all_), ins[:4], max(all_) if all_ else None))
        room = sorted((c["room"] if c["room"] is not None else -1, c["h"], c["h2"], c["mode"]) for c in cs)
        check(room and room[0][0] > 0.005, "... and the halo touches none of the loom's own bones, at rest, coming down onto her, round her head and rising again "
              "(metres of room, and whose: the least %s)" % (room[:2],))
    R = (res.get("people") or {}).get("cradleReal")
    if R is None:
        check(False, "the Hush Cradle with person.js's women ran (nothing came back)")
    elif not bad("the Hush Cradle with person.js's women", R):
        cs = R["cases"]
        unbuilt = [c for c in cs if not c["built"] or c["n"] < 1000]
        check(len(cs) == 24 and not unbuilt and not R["errs"], "the Hush Cradle with person.js's women of 1.50-1.92 m curled in the cradle pose (drift, doze, "
              "struggle, wake), laid down as entities.js lays them: 24 cradles built (%s; %s)" % (unbuilt[:2], R["errs"][:3]))
        lo = min(cs, key=lambda c: c["gapMm"])
        check(lo["gapMm"] >= 9 and not any(c["below"] for c in cs), "... the bed lies under her, measured live: at rest at least 9 mm under every vertex of every "
              "woman over it, none below it (the least %.1f mm: %.2f m %s at %s)" % (lo["gapMm"], lo["h"], lo["mode"], lo["gapAt"]))
        ll = min(cs, key=lambda c: c["gapLMm"])
        check(ll["gapLMm"] > 0 and not any(c["belowL"] for c in cs), "... and while she is laid onto it (holdGroup's tip onto her side; the pad giving under her) "
              "nothing of her goes into it (the least %.1f mm: %.2f m %s)" % (ll["gapLMm"], ll["h"], ll["mode"]))
        hi = max(cs, key=lambda c: c["top"])
        check(hi["top"] <= CRADLE["herTop"] and R["rimY"] >= hi["top"] + 0.2 and not any(c["thru"] for c in cs),
              "... the canopy's rim at least 0.2 m over her highest point at the head end (rim %.3f m, her highest %.3f m: %.2f m %s), nothing of her through "
              "the canopy (%d)" % (R["rimY"], hi["top"], hi["h"], hi["mode"], sum(c["thru"] for c in cs)))
    Cr = res.get("carried")
    if not bad("carried holds", Cr):
        check(Cr["okA"] and not Cr["okB"] and not Cr["okC"], "a carried kind's live occupant is placed by its slot frame (and nothing else is) (%s)" % Cr)
    Pk = res.get("pick")
    if not bad("picking", Pk):
        check(Pk["found"] == [True] * 4 and all(x is not None and x < 1e-3 for x in Pk["onBox"]) and not Pk["errs"], "picking (CLIENT 3.12): the player's own ray "
              "(player.js's _target: origin, dir) finds the dynamo's body and gives its anchor, as {origin, direction} does, at every facing - its distance to the "
              "surface of the pick box (%s; %s m off it; %s)" % (Pk["found"], Pk["onBox"], Pk["errs"][:3]))
        check(Pk["wall"][0] is not None and Pk["wall"][0] == Pk["wall"][1] and all(x is None for x in Pk["none"].values()), "... the same with a wall between (%s: the "
              "caller holds the distance against its block hit's); nothing past the reach, beside the body or for no ray (%s)" % (Pk["wall"][1], Pk["none"]))
    O = res.get("origins")
    if O is not None and not bad("seats and origins from tile.g", O):
        check(O["n"] == 40 and not O["moved"] and not O["errs"], "N-5b: every holding v1 kind at every facing drawn where it was when its tile carries the g "
              "the server makes (sc its body frames; ax by integration 3.8's rule, for %s) - its origin and middle from the anchor unchanged (%d cases; moved %s; %s)"
              % (O["axUsed"], O["n"], O["moved"][:4], O["errs"][:3]))
        check(not ODD_LAYOUTS and LAYOUTS.get("v1", 0) > 400 and LAYOUTS.get("v2", 0) > 200, "... one g a kind and facing on every device of real blueprints "
              "(Devices.make: %s of v1's hives in three sizes, %s of generator v2's small one, each turned four ways) (%s)"
              % (LAYOUTS.get("v1"), LAYOUTS.get("v2"), ODD_LAYOUTS[:3]))
        check(not O["seats"], "... its own seats where the server holds her there (the kind's seats against g.sc, the I-6 agreement: worst %.4f m, %.4f rad; %s)"
              % (O["worstSeat"], O["worstYaw"], O["seats"][:4]))
        dn = O["dynamo"]
        check(dn["noG"] is not None and dn["noG"] == dn["withG"] and not dn["errs"], "... the v1 dynamo built with WP-20's g: its static body where it is "
              "without it (from the anchor %s; without %s)" % (dn["withG"], dn["noG"]))
    Cd = res.get("crowd")
    if not bad("the crowd at the devices", Cd):
        check(Cd["n"] == 80 and Cd["slots"] == 96 and not Cd["off"] and not Cd["errs"], "the hub's crowd: the stand-in of every slot drawn where the server "
              "holds her, with the tile it sends today (no g) and with its g (%d slots; worst %.4f m, %.4f rad; %s; %s)"
              % (Cd["slots"], Cd["worst"], Cd["worstYaw"], Cd["off"][:4], Cd["errs"][:3]))
        Fz = Cd["frozen"]
        check(Fz["before"] == [12, 12, 12, 12] and Fz["after"] == [12, 0, 0, 0] and not Fz["still"], "... a device that breaks or grows back is frozen, not who is in it: "
              "broken with its slots occupied, broken as it is emptied, growing as it is emptied, emptied - %s figures before, %s after; those kept go on "
              "breathing (%s)" % (Fz["before"], Fz["after"], Fz["still"]))
        check(Fz["taken"] == [0, 10, 0, 0] and not Fz["live"] and Fz["gone"] == [0, 0, 0, 0], "... one taken out of a broken device is drawn in it no longer (%s), "
              "and a live woman too far for her model is drawn in one while she is held there (%s; then %s)" % (Fz["taken"], Fz["live"], Fz["gone"]))
    Cn = res.get("contract")
    if Cn is not None and not bad("the KIND v2 contract", Cn):
        V = Cn["variant"]
        check(V["kv"] == ["batchy", "batchy", "batchy:seg2", "batchy:seg2"] and None not in V["tops"] and V["tops"][1] > V["tops"][0] + 0.3
              and V["batches"] == ["batchy:seg2|0|base x2", "batchy|0|base x2"] and all(V["own"]) and "seg2" in V["calls"] and "-" in V["calls"],
              "variant (CLIENT 3.1): devices keyed kind:variant from their tile's g, each variant its own geometry (parts(q, variant)) and its own batch (%s)"
              % {k: V[k] for k in ("kv", "tops", "batches", "own")})
        A = V["after"]
        check(A["kv"] == "batchy:seg2" and A["built"] and A["bat"] == "batchy:seg2|0|base" and A["lone"] is None and A["own"] and not V["errs"],
              "... a device whose g turns to another variant leaves its batch and is built again with that variant's geometry; the one left alone draws "
              "itself (%s; %s)" % (A, V["errs"][:3]))
        Og = Cn["origin"]
        check(Og["batched"] == 4 and all(x is not None and x < 1e-3 for x in Og["rows"] + Og["own"]) and Og["mid"] < 1e-3 and not Og["errs"],
              "origin: a model's point off to its side stands on its tile's g.ax at every facing - in the batch's rows %s, in a lone device's own meshes %s (m), its "
              "middle with it (%s; %s)" % (Og["rows"], Og["own"], Og["mid"], Og["errs"][:3]))
        check(Og["moved"] < 1e-3 and Og["turned"] < 1e-3 and Og["others"], "... a batched device whose tile's g or facing changes: its row goes with it (%s, %s m "
              "off), the others' stay (%s)" % (Og["moved"], Og["turned"], Og["others"]))
        T = Cn["atOf"]
        check(T["mid"] == [0.5, 1, 40.5] and T["dist"] < 2.5 and T["tier"] == 0 and T["built"] and T["lightAt"] == [0, 1, 40] and not T["errs"],
              "atOf: a kind's middle from its tile's g (40 m off its anchor) - its distance, tier and light go by it (%s)" % T)
        Ly = Cn["layout"]
        check(Ly["hits"] == {"lamp": [8, 4.1], "under": None, "own": [20, 7], "throws": [32, 7], "form": [44, 7]}
              and Ly["fields"] == {"a": {"pick": False, "beacons": False, "service": False, "bk": 2}, "b": {"pick": True, "beacons": True, "service": True, "bk": 1},
                                   "c": {"pick": True, "beacons": True, "service": True, "bk": 1}, "e": {"pick": True, "beacons": True, "service": True, "bk": 1}}
              and Ly["point"] == [0.5, 5, 3.5],
              "layoutOf: a device's own pick box and service table where its tile's g hangs the lamp (5 m up, 3 m beside its anchor, the model 2 m off it, "
              "facing 1); the kind's own without a g, and when the hook throws or gives another form (%s %s)" % (Ly["hits"], Ly["point"]))
        check(Ly["beacons"] == ["8.5 45 11.5", "8.5 44 11.5", "20.5 41.2 8.5", "32.5 41.2 8.5", "44.5 41.2 8.5"] and Ly["cols"] == [True, False],
              "... its far lights there too, each with its colour (%s)" % Ly["beacons"])
        check(Ly["push"]["same"] == [0, True, 4.6] and Ly["push"]["none"] == [0, True, 4.6] and Ly["push"]["moved"] == [1, False, 2.6]
              and Ly["push"]["other"][:2] == [1, False] and Ly["after"] == {"pick": True, "beacons": True, "service": True, "bk": 1},
              "a push with an equal g places nothing again and one without a g takes nothing away; another g (or another device) is another place (%s)" % Ly["push"])
        check(Ly["heard"] == [1, 1, None] and Ly["places"] == [[[1, 2, 3]], 8, [], []] and len(Ly["errs"]) == 1 and Ly["errs"][0].startswith("layoutOf fitted"),
              "an effect with further anchors (also) is heard by the device at each, once; at most 8 places (%s; %s; %s)" % (Ly["heard"], Ly["places"][1:], Ly["errs"]))
        Sg = Cn["sig"]
        check(abs(Sg["breath"] - 0.9) < 1e-6 and abs(Sg["beat"] - 0.3) < 1e-6 and Sg["maxStep"] <= 0.05 + 1e-9 and Sg["shock0"] == 1 and Sg["shockAfter"] == 0
              and not Sg["errs"], "the hub signals (CLIENT 3.3): breath and beat from the nearest kind that gives them, moved at most 0.05 a frame; the "
              "Heart's shock on hollow_heart, gone in a second (%s)" % Sg)
        X = Cn["hx"]
        check(bool(X["e0"]) and bool(X["e1"]) and X["e0"].get("st") == 1 and X["e1"].get("st") == 2 and 0 <= X["e0"].get("u", -1) < 1 and X["none"] is None
              and not X["errs"], "hx: a kind's per-slot extras for her pose, filled after its frame and handed out by holdExtras (%s; %s)" % (X["e0"], X["e1"]))
        check(X.get("soundFn") == "batchy" and X["sounding"] and "carrier" in X["loud"], "sound.fn: a kind sounding through another kind's sound (%s)"
              % {k: X.get(k) for k in ("soundFn", "sounding", "loud")})


# the 14 kinds' tiers and budgets (devices.js) - the test asserts the measured numbers against them, and them against the
# class (section 1 checks every kind's declared budget there too). The cocoon's (WP-V1IMG): its v1 pod was a lathe of
# ~2,600 triangles; the open back-shell that replaced it - a deep U standing clear of every woman, her hair and her hem,
# with its towers, tracks, horns, the spine arched back behind her head and its ribs out to the towers, the crest and the
# roots (~9,400 in its batch) - and its four fitted bands, geodes and veins (~3,500 of its own, three draws) measure ~13,000
# near and ~3,300 far (25 %), inside its class (14k)
TIER = {"berth": "row", "frame": "standard", "cocoon": "standard", "loom": "standard", "memory": "hero", "cradle": "standard", "organ": "hero",
        "dynamo": "hero", "maw": "hero", "echo": "standard", "vine": "fixture", "skinvat": "fixture", "rest": "row", "nexus": "fixture"}
BUDGETS = {"berth": {"draws": 7, "drawsFar": 2, "tris": 7000}, "frame": {"draws": 7, "drawsFar": 2, "tris": 9000},
           "cocoon": {"draws": 4, "drawsFar": 2, "tris": 13500}, "loom": {"draws": 3, "drawsFar": 1, "tris": 4000},
           "memory": {"draws": 14, "drawsFar": 4, "tris": 6000}, "cradle": {"draws": 8, "drawsFar": 4, "tris": 12000},
           "organ": {"draws": 6, "drawsFar": 3, "tris": 7000}, "dynamo": {"draws": 8, "drawsFar": 4, "tris": 24000},
           "maw": {"draws": 7, "drawsFar": 3, "tris": 8000}, "echo": {"draws": 8, "drawsFar": 4, "tris": 6000},
           "vine": {"draws": 7, "drawsFar": 4, "tris": 3500}, "skinvat": {"draws": 7, "drawsFar": 4, "tris": 6000},
           "rest": {"draws": 0, "drawsFar": 0, "tris": 4000}, "nexus": {"draws": 4, "drawsFar": 4, "tris": 3000}}
HANG = ("berth", "frame", "loom", "memory", "organ", "dynamo", "echo")       # the kinds that hang something on her joints
CLASS_VERTS = {"hero": (32000, 6000), "standard": (20000, 6000), "row": (20000, 6000), "fixture": (20000, 6000)}


if __name__ == "__main__":
    sys.exit(main())

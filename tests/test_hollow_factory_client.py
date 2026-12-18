"""The factory's device renderer in the browser (web/js/hollow/devices.js, the renderer manager v2: CLIENT 3, 11.1) run
in Node.js on the browser's own code, with a counting three (every THREE object the device code makes is counted) and
counting typed arrays installed before anything is imported, a stand-in world, stand-in people (a skeleton of joints like
person.js's) and a fake clock - on the 14 kinds of today, the 33 new kinds as the stubs WP-31 will write
(kinds_common.stubKind, added through the deck aggregators as WP-31 will add them) and synthetic kinds (a batched far kind
with beacons, a lamp, a sound and onFx; a landmark; a carried kind):

  1. registry sync: every hdev_ block of the registry has a kind; every holding kind's pose is in HOLD_KINDS and its
     seats as many as the server's slots; every kind has its v2 fields and a budget inside its class (CLIENT 0.4); every
     published st key has a reader and every key read is published (KindSpec's st, the generic keys); every SOUNDING key
     is a kind; the client half of the word scans over the renderer's own files;
  3. every kind: built occupied, empty, broken, growing (gr 0.5), dormant, faulty, failing (pw 0.1), near, far and in
     the beacon tier without an error; draws and triangles near and far within its budget (a batched kind's own draws, its
     static body the batch's), the far model's triangles at most 40 % of the near ones, its static vertices within its
     class; frame() at most 0.05 ms a device (mean over 600 frames, all kinds);
  4. no allocation: 600 frames with every kind built, power and states flipping every 90 frames and people moving: no
     THREE object and no typed array made, and the JS heap's new space growing at most 256 bytes a frame;
  5. the light rule: every watched glow (uI, uGlowI, uInner, additive instance colours, the batches' glow columns, the
     six lamps, the impostor beacons) changes at most 0.25 a frame through four rounds of power, state and Looks flips -
     the kinds on a grid by their widths;
  6. tiers at each kind's radii with 2 m of hysteresis, beacons only toward and in the beacon tier, the fallback LOD step
     (lodScale) shrinking the hero kinds' radii while frames are slow and growing them back;
  7. building: 47 kinds x 4 devices appearing at once - at most 6 builds a frame and at least one, the nearest first, a
     cold kind only as a frame's first build, a merge ahead of need on fast frames, all built within 40 frames;
  8. batches: 30 berths and 14 rest niches - one InstancedMesh per material per part per deck, every device's row its own
     through random adds and removes, growth doubling once; a lone device draws itself;
 12. effects and sound: every hollow_* effect and junk ones through onFx without an error (a kind's kick within the light
     rule); the nearest three sounding devices and up to two landmarks; walking away stops and lets go of every node;
  + the residues: the Hush Cradle open (one membrane, the canopy over the head end only, its rim above her, the sides open
    between the rails and the rim, the bed under the underside measured from person.js's women of 1.50-1.92 m) - audit A3;
    the Memory Loom's halo clear of the head and the hair of women 1.50-1.92 m, head upright or tilted, following it.

    python tests/test_hollow_factory_client.py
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
// a batched far kind: a body of chitin, bone and a glow seam; a lamp, beacons, a sound and an effect of its own
export const batchy = {
  tier: 'standard', batch: true, far: true, at: [0, 0.8, 0],
  seats: rowSeats(2, 0.8, 0.46, 0), pose: 'frame', reads: ['on', 'lvl'], demo: { st: { on: 1, lvl: 0.5 }, occ: 2 },
  beacons: [[0, 1.2, 0, 0.8, 'glow'], [0.4, 0.5, 0, 0.5, '#ff8040', (d) => 0.5 * d.glowK]],
  sound: { r: 16 }, budget: { draws: 4, drawsFar: 2, tris: 6000 },
  parts(q) {
    const far = q < 1, chitin = [], bone = [], glow = [];
    chitin.push(cyl(0.5, 0.55, 0.3, 16, [0, 0.15, 0]));
    bone.push(tube([[-0.5, 0.3, 0], [0, 1.2, 0], [0.5, 0.3, 0]], 0.05, 0.04, { radial: 8 }));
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
// a hero kind whose sound is a landmark (heard past the nearest three)
export const landmark = Object.assign(stubKind('landmark', { shape: 'cube', tier: 'hero', slots: 0 }), { stub: false, sound: { r: 60, landmark: true } });
// a carried kind: its slot moves round a ring (slotFrame), its live occupant placed by it
export const carrier = Object.assign(stubKind('carrier', { shape: 'carpet', tier: 'standard', slots: 2, pose: 'wheel' }), { stub: false, carried: true,
  slotFrame(D, dev, s, out) {
    const a = D.time * 0.5 + s * Math.PI;
    D._toWorld(dev, out.p.set(Math.sin(a) * 1.2, 0.06, -Math.cos(a) * 1.2));
    out.yaw = dev.yaw + Math.PI - a;
  } });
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
SYNTH = [("batchy", "carpet"), ("landmark", "cube"), ("carrier", "carpet")]
# keys a server kind may publish that no client draws (none among the 14 today)
SERVER_ONLY = {}

RUN_JS = r"""
// ---- counting typed arrays, installed before anything is imported
const TA = { n: 0 };
for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Uint8ClampedArray', 'Int16Array', 'Int8Array']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
// ---- a fake clock (performance.now, timers)
let NOW = 0;
const realNow = performance.now.bind(performance);
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
const timers = [];
let tid = 1;
globalThis.setTimeout = (fn, ms) => { const id = tid++; timers.push({ id, at: NOW + (ms || 0) / 1000, fn }); return id; };
globalThis.clearTimeout = (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); };
const advance = (s) => {
  const end = NOW + s;
  for (;;) {
    let bi = -1;
    for (let i = 0; i < timers.length; i++) if (timers[i].at <= end && (bi < 0 || timers[i].at < timers[bi].at)) bi = i;
    if (bi < 0) break;
    const t = timers[bi]; timers.splice(bi, 1); NOW = t.at; t.fn();
  }
  NOW = end;
};
const fs = await import('node:fs');
const v8 = await import('node:v8');
const ROOTDIR = process.argv[2];
const THREE = await import(ROOTDIR + '/three_counted.mjs');
const DV = await import(ROOTDIR + '/js/hollow/devices.js');
const PO = await import(ROOTDIR + '/js/hollow/poses.js');
const { DeviceVisuals, DEVICE_KINDS, kindMeta, kindDef, soundKinds, cradleBedTop } = DV;
const DATA = JSON.parse(fs.readFileSync(new URL(ROOTDIR + '/data.json'), 'utf8'));
const reg = { blocks: DATA.blocks };
const out = {};
const G = (fn) => { try { return fn(); } catch (e) { return { err: String(e.stack || e).slice(0, 1500) }; } };
const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
// ---- a stand-in world
const H = 128;
const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
function makeWorld() {
  const chunks = new Map();
  const w = {
    chunks, listeners: [],
    chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
    ensure(x, z) { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); },
    get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt() { return LIGHT; },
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

const ALL = DEVICE_KINDS.slice();
const LIVE = Object.keys(DATA.specs).filter((k) => DATA.specs[k].live);

// ---------------------------------------------------------------------------------------------- 1. registry sync
out.reg = G(() => {
  const regKinds = reg.blocks.filter((b) => b && /^hdev_/.test(b.name)).map((b) => b.name.slice(5));
  const missing = regKinds.filter((k) => !ALL.includes(k));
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
      if (sp && M.pose !== sp.pose) poses.push(k + ': pose ' + M.pose + ' (server ' + sp.pose + ')');
    }
    const C = DATA.classes[M.tier], b = M.budget;
    if (!C || b.draws > C.draws || b.drawsFar > C.drawsFar || b.tris > C.tris) budgets.push(k + ': ' + JSON.stringify(b) + ' in ' + M.tier);
    if (sp && sp.live) {
      const pub = new Set(Object.keys(sp.st || {}));
      for (const key of M.reads) if (!pub.has(key) && !DATA.generic.includes(key)) reads.push(k + '.' + key);
      for (const key of pub) if (!M.reads.includes(key) && !DATA.generic.includes(key) && !(DATA.serverOnly[k] || []).includes(key)) unread.push(k + '.' + key);
      if (M.stub) stubsLive.push(k);
    }
  }
  const sounds = soundKinds().filter((k) => !ALL.includes(k));
  return { kinds: ALL.length, missing, fields, poses, seats, budgets, reads, unread, stubsLive, sounds, v1: ALL.filter((k) => kindMeta(k).v1).length };
});

// ---------------------------------------------------------------------------------------------- 3. every kind
out.every = G(() => {
  const res = {};
  const g = makeGame(), w = g.world, D = new DeviceVisuals(g, null), cam = g.camera;
  const P = {};
  ALL.forEach((k, i) => {
    const x = 8 + (i % 10) * 400, z = 8 + Math.floor(i / 10) * 400;            // (each alone: nothing else in range)
    P[k] = place(g, k, x, z);
    if (kindMeta(k).batch) place(g, k, x + 6, z);                              // (a batched kind measured in its batch)
  });
  for (const c of w.chunks.values()) D.onChunk(c);
  // frame() timed per kind (its KIND entry's own function, wrapped)
  const tm = {}, orig = {};
  for (const k of ALL) {
    const K = kindDef(k), fr = orig[k] = K.frame;
    tm[k] = { t: 0, n: 0 };
    K.frame = function (D2, dev, v, f) { const t0 = realNow(); try { return fr.call(this, D2, dev, v, f); } finally { tm[k].t += realNow() - t0; tm[k].n++; } };
  }
  const stats = (d) => D._drawStats(d);
  for (const k of ALL) {
    const M = kindMeta(k), [x, y, z] = P[k], d = D.devAt(x, y, z);
    const r = res[k] = { errors: [] };
    // near (L0)
    look(cam, d.mid, [2.5, 0.8, 3]); frames(D, cam, 30);
    r.builtNear = !!d.vis; r.tierNear = d.tierN; r.near = stats(d);
    // static vertices: its base (and far part)
    const kg = D._kg(k), kf = D._kg(k, 0.45);
    let sv = 0, fv = 0;
    for (const m in kg.base || {}) sv += kg.base[m].attributes.position.count;
    for (const p in kf) for (const m in kf[p]) fv += kf[p][m].attributes.position.count;
    r.staticVerts = sv; r.farVerts = fv;
    // far (L1): between full and any
    const L = M.lod;
    look(cam, d.mid, [(L.full + L.any) / 2, 1, 0]); frames(D, cam, 30);
    r.tierFar = d.tierN; r.far = stats(d);
    // the beacon tier (L2)
    if (L.imp > L.any) { look(cam, d.mid, [(L.any + L.imp) / 2, 1, 0]); frames(D, cam, 60); r.tierImp = d.tierN; r.imp = { grp: d.vis ? d.vis.grp.visible : false, beacons: Array.from(d.bk).filter((b) => b > 0.01).length }; }
    // states: broken, growing, dormant, faulty, failing, empty - near again
    look(cam, d.mid, [2.5, 0.8, 3]);
    const st0 = d.st;
    for (const extra of [{ broken: 1 }, { gr: 0.5 }, { dorm: 1 }, { fault: 1 }]) { d.st = Object.assign({}, st0, extra); frames(D, cam, 20); }
    d.st = st0; d.pw = 0.1; frames(D, cam, 30); d.pw = 0.9;
    d.occ = [null]; frames(D, cam, 20);
    r.errors = [...D._errs.keys()].filter((e) => e.includes(k));
  }
  // frame() over 600 frames: every kind near the camera in turn (their devices built; occupants back)
  for (const k of ALL) { tm[k].t = 0; tm[k].n = 0; }
  for (const k of ALL) { const [x, y, z] = P[k], d = D.devAt(x, y, z); d.occ = kindMeta(k).seats.map((_, s) => 'n_' + k + '_' + x + '_' + z + '_' + s); look(cam, d.mid, [2.5, 0.8, 3]); frames(D, cam, 600 / ALL.length | 0 || 1); }
  for (const k of ALL) { res[k].frameMs = tm[k].n ? +(tm[k].t / tm[k].n).toFixed(4) : null; kindDef(k).frame = orig[k]; }
  out.everyErrs = [...D._errs.keys()];
  D.dispose();
  return res;
});

// ---------------------------------------------------------------------------------------------- 4/5. no allocation, the light rule
out.steady = G(() => {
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
  const flip = () => {
    round++;
    for (let i = 0; i < devs.length; i++) {
      const d = devs[i];
      d.pw = round % 2 ? 0.05 : 1;
      d.st = round % 2 ? stB[i] : stA[i];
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
  // 4. no allocation: 600 frames, flips every 90 (THREE objects and typed arrays counted; the heap's new space measured in
  // windows of 60 frames, a window with a scavenge in it set aside)
  globalThis.gc && globalThis.gc();
  const c0 = THREE.COUNT.n, t0 = TA.n, by0 = Object.assign({}, THREE.COUNT.by);
  const space = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
  const wins = [];
  let fr = 0;
  while (fr < 600) {
    globalThis.gc && globalThis.gc();
    const h0 = space();
    for (let i = 0; i < 60; i++) { fr++; if (fr % 90 === 0) flip(); n++; move(n); advance(1 / 60); D.update(1 / 60, cam); }
    const h1 = space();
    wins.push(h1 >= h0 ? (h1 - h0) / 60 : null);
  }
  const by = {};
  for (const k in THREE.COUNT.by) if (THREE.COUNT.by[k] !== (by0[k] || 0)) by[k] = THREE.COUNT.by[k] - (by0[k] || 0);
  const good = wins.filter((x) => x !== null);
  const alloc = { three: THREE.COUNT.n - c0, typed: TA.n - t0, by, heapPerFrame: good.length ? +(good.reduce((a, b) => a + b, 0) / good.length).toFixed(1) : null,
    windows: good.length, worstWindow: good.length ? Math.round(Math.max(...good)) : null, gc: !!globalThis.gc, builtAll, total, batches: D._batchList.length };
  const errs = [...D._errs.keys()];
  D.dispose();
  return { light, alloc, errs };
});

// ---------------------------------------------------------------------------------------------- 6. tiers at their radii
out.tiers = G(() => {
  const res = {};
  for (const k of ALL) {
    const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera;
    const [x, y, z] = place(g, k, 8, 8, { empty: true });
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(x, y, z), L = kindMeta(k).lod;
    const go = (dist, n = 3) => { cam.position.set(d.mid.x + dist, d.mid.y, d.mid.z); cam.lookAt(d.mid); cam.updateMatrixWorld(); frames(D, cam, n); return d.tierN; };
    go(1, 40);
    const edges = [L.full, L.any].concat(L.imp > L.any ? [L.imp] : []);
    const r = res[k] = { edges, out: [], in: [], beaconsNear: 0, beaconsImp: null };
    r.beaconsNear = Math.max(...Array.from(d.bk));
    for (let i = 0; i < edges.length; i++) { r.out.push([go(edges[i] + 1.9), go(edges[i] + 2.1)]); }
    for (let i = edges.length - 1; i >= 0; i--) { r.in.push([go(edges[i] - 1.9), go(edges[i] - 2.1)]); }
    if (L.imp > L.any) { go((L.any + L.imp) / 2, 30); r.beaconsImp = Array.from(d.bk).reduce((a, b) => Math.max(a, b), 0); r.grpImp = d.vis ? d.vis.grp.visible : false; }
    r.errs = [...D._errs.keys()];
    D.dispose();
  }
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
out.build = G(() => {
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
  let frames_ = 0;
  const merges0 = D.stats.merges;
  for (let i = 0; i < 80; i++) {
    const builtBefore = new Set([...D.devs.values()].filter((d) => d.vis));
    const m0 = D.stats.merges;
    advance(1 / 60); D.update(1 / 60, cam);
    const now = [...D.devs.values()].filter((d) => d.vis && !builtBefore.has(d));
    const left = [...D.devs.values()].filter((d) => !d.vis && d.dist <= d.K._lod.build);
    per.push(now.length);
    if (now.length) {
      const far = Math.max(...now.map((d) => d.dist));
      // nearest first: no device of a merged kind left nearer than the farthest built this frame
      const nearer = left.filter((d) => D._merged(d.kind) && d.dist < far - 1e-6);
      order.push({ n: now.length, far: +far.toFixed(2), nearerLeft: nearer.length });
    }
    if (!left.length && i > 0) { frames_ = i + 1; break; }
  }
  const res = { devices: D.devs.size, built: [...D.devs.values()].filter((d) => d.vis).length, frames: frames_, maxPer: Math.max(...per), minPer: Math.min(...per.slice(0, Math.max(1, frames_ - 1))),
    nearestFirst: order.every((o) => o.nearerLeft === 0), order: order.slice(0, 6), merges: D.stats.merges - merges0, errs: [...D._errs.keys()] };
  D.dispose();
  return res;
});

// ---------------------------------------------------------------------------------------------- 8. batches
out.batches = G(() => {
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
out.fx = G(() => {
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
  frames(D2, c2, 120, 1 / 60, () => { ctx.currentTime = NOW; });
  const loud = D2._loud.map((d) => d.kind), lmX = D2._loud.filter((d) => d.kind === 'landmark').map((d) => d.pos[0]).sort((a, b) => a - b);
  const nearest = [...D2.devs.values()].filter((d) => d.vis && soundKinds().includes(d.kind) && !(kindMeta(d.kind).sound || {}).landmark)
    .sort((a, b) => a.dist - b.dist).slice(0, 3).map((d) => d.kind).sort();
  const sounding = [...D2.devs.values()].filter((d) => d.snd).map((d) => d.kind).sort();
  c2.position.set(14, 41.6, 300); c2.updateMatrixWorld();
  frames(D2, c2, 240, 1 / 60, () => { ctx.currentTime = NOW; });
  advance(1);
  const after = { live: live.size, sounding: [...D2.devs.values()].filter((d) => d.snd).length };
  D2.dispose(); advance(1);
  return Object.assign(fxRes, { sound: { loud: loud.slice().sort(), nearest, landmarks: lmX, sounding, after, disposed: live.size, errs: [...D2._errs.keys()] } });
});

// ---------------------------------------------------------------------------------------------- residues: cradle, halo
out.cradle = G(() => {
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
  const rimY = DATA.cradle.rimY, posts = DATA.cradle.posts;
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
  // over the bed, between the rails' top and her highest point: no solid at all (she is in view from every side)
  let overBed = 0;
  for (const s of solids) for (const p of s.pts) {
    if (s.flex) continue;
    if (p[2] <= DATA.cradle.bedZ[0] + 0.02 || p[2] >= DATA.cradle.bedZ[1] - 0.02 || p[0] < -1.2 || p[0] > 0.4) continue;
    if (p[1] > railAt(p[0]) && p[1] < DATA.cradle.herTop) { if (!posts.some(([a, b]) => dseg(p, a, b) < 0.06)) overBed++; }
  }
  // the bed under her: the underside of person.js's women of 1.50-1.92 m in the cradle pose (measured; data below)
  let worst = 9, worstAt = null;
  for (const [bx, bz, low] of DATA.cradle.under) { const top = cradleBedTop(bx, bz); if (low - top < worst) { worst = low - top; worstAt = [bx, bz, low, +top.toFixed(3)]; } }
  // the rock: the cradle turns with her (holdGroup's turn, less the lie) when she is held
  const g2 = makeGame(), D2 = new DeviceVisuals(g2, null);
  const p2 = place(g2, 'cradle', 8, 8);
  for (const c of g2.world.chunks.values()) D2.onChunk(c);
  const d2 = D2.devAt(p2[0], p2[1], p2[2]), e2 = [...g2.entities.map.values()][0];
  e2.model.holdTurn = { rx: 0.03, rz: 1.45 - 0.04 };
  look(g2.camera, d2.mid, [2.5, 0.5, 3]); frames(D2, g2.camera, 90);
  const rock = { rx: +d2.vis.rock.rotation.x.toFixed(3), rz: +d2.vis.rock.rotation.z.toFixed(3) };
  const res = { memb: membInfo, sideVerts: sideN, inSide, overBed, bedWorst: +worst.toFixed(4), worstAt, rock, errs: [...D._errs.keys(), ...D2._errs.keys()] };
  D.dispose(); D2.dispose();
  return res;
});
out.halo = G(() => {
  const res = [];
  for (const h of [1.5, 1.6, 1.67, 1.72, 1.8, 1.85, 1.92]) for (const tilt of [0, -0.3, 0.25]) {
    const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera;
    const [x, y, z] = place(g, 'memory', 8, 8, { h });
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(x, y, z), e = [...g.entities.map.values()][0];
    e.model.j.head.rotation.x = tilt;
    look(cam, d.mid, [2, 0.5, 2.5]); frames(D, cam, 90);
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
      haloOf: !!(hw && hw.c && Number.isFinite(hw.r)), errs: [...D._errs.keys()] });
    D.dispose();
  }
  return res;
});
out.carried = G(() => {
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
console.log(JSON.stringify(out));
"""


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
    return {"blocks": blocks, "specs": specs, "generic": list(KS.GENERIC_ST), "serverOnly": SERVER_ONLY,
            "newSlots": {k: n for k, _, _, _, n in NEW_KINDS}, "synth": [k for k, _ in SYNTH],
            "classes": {"hero": {"draws": 14, "drawsFar": 4, "tris": 30000}, "standard": {"draws": 9, "drawsFar": 4, "tris": 14000},
                        "row": {"draws": 7, "drawsFar": 4, "tris": 8000}, "fixture": {"draws": 10, "drawsFar": 4, "tris": 14000}},
            "fxKinds": ["hollow_arc", "hollow_peal", "hollow_haze", "hollow_startle", "hollow_capsule", "hollow_bobbin", "hollow_flask", "hollow_heart",
                        "hollow_strike", "hollow_scream", "hollow_seen", "hollow_missing", "hollow_vent", "hollow_jam", "hollow_grow", "hollow_overload",
                        "hollow_hold_noise", "hollow_free", "hollow_mark", "hollow_gem", "hollow_crack", "hollow_chord", "hollow_pulse", "hollow_crown",
                        "hollow_tether", "hollow_beam", "hollow_shed", "hollow_maw", "hollow_mask", "hollow_land", "hollow_hold", "hollow_gulp"],
            "cradle": CRADLE}


# the Hush Cradle's numbers (devices.js): the rails' top, the canopy's rim, the two canopy posts, the bed's long edges, and
# the underside of her body in the cradle pose - person.js's women of 1.50, 1.60, 1.67, 1.75, 1.85 and 1.92 m posed by
# poses.js (drift, doze, struggle), each 5 cm cell's lowest point in the cradle's rest frame (WP-18's probe: her rock
# taken out), the deepest of them per cell here: [x, z, lowest y]
CRADLE = {
    "rimY": -2.78, "bedZ": [-0.9, 0.4], "herTop": -2.95,
    "posts": [[[-0.72, -2.77, 0.426], [-0.64, -3.49, 0.46]], [[-0.72, -2.77, -0.866], [-0.64, -3.49, -0.96]]],
    "under": [],
}


def load_under():
    """The probe's underside cells (generated into scratch by WP-18's probe, copied here: tests/data would need an owner)."""
    return [
        [-1.2, -0.6, -3.40], [-1.1, -0.6, -3.47], [-1.1, -0.5, -3.42], [-1.0, -0.6, -3.44], [-1.0, -0.5, -3.48], [-0.9, -0.5, -3.48],
        [-0.9, -0.4, -3.45], [-0.9, -0.2, -3.44], [-0.9, -0.1, -3.48], [-0.8, -0.5, -3.45], [-0.8, -0.4, -3.46], [-0.8, -0.3, -3.56],
        [-0.8, -0.2, -3.56], [-0.8, -0.1, -3.49], [-0.8, 0.1, -3.62], [-0.8, 0.2, -3.61], [-0.8, 0.3, -3.51], [-0.7, -0.8, -3.52],
        [-0.7, -0.7, -3.47], [-0.7, -0.6, -3.48], [-0.7, -0.5, -3.52], [-0.7, -0.4, -3.53], [-0.7, -0.2, -3.56], [-0.7, -0.1, -3.67],
        [-0.7, 0.1, -3.62], [-0.7, 0.2, -3.63], [-0.7, 0.3, -3.52], [-0.6, -0.8, -3.51], [-0.6, -0.7, -3.53], [-0.6, -0.6, -3.50],
        [-0.6, -0.5, -3.55], [-0.6, -0.4, -3.57], [-0.6, -0.3, -3.54], [-0.6, -0.2, -3.57], [-0.6, -0.1, -3.67], [-0.6, 0.0, -3.67],
        [-0.6, 0.1, -3.63], [-0.6, 0.2, -3.61], [-0.5, -0.8, -3.50], [-0.5, -0.7, -3.50], [-0.5, -0.6, -3.54], [-0.5, -0.5, -3.58],
        [-0.5, -0.4, -3.58], [-0.5, -0.3, -3.64], [-0.5, -0.2, -3.68], [-0.5, -0.1, -3.64], [-0.5, 0.0, -3.66], [-0.5, 0.1, -3.63],
        [-0.5, 0.2, -3.56], [-0.4, -0.7, -3.51], [-0.4, -0.6, -3.59], [-0.4, -0.5, -3.59], [-0.4, -0.4, -3.59], [-0.4, -0.3, -3.67],
        [-0.4, -0.2, -3.68], [-0.4, -0.1, -3.52], [-0.4, 0.0, -3.49], [-0.4, 0.1, -3.48], [-0.3, -0.5, -3.59], [-0.3, -0.4, -3.70],
        [-0.3, -0.3, -3.70], [-0.3, -0.2, -3.68], [-0.3, -0.1, -3.53], [-0.3, 0.0, -3.48], [-0.3, 0.1, -3.51], [-0.2, -0.5, -3.51],
        [-0.2, -0.4, -3.69], [-0.2, -0.3, -3.69], [-0.2, -0.2, -3.54], [-0.2, -0.1, -3.54], [-0.2, 0.1, -3.54], [-0.2, 0.2, -3.53],
        [-0.1, -0.5, -3.52], [-0.1, -0.4, -3.55], [-0.1, -0.3, -3.55], [-0.1, -0.2, -3.53], [-0.1, -0.1, -3.53], [-0.1, 0.1, -3.55],
        [0.0, -0.3, -3.55], [0.0, -0.2, -3.55], [0.0, -0.1, -3.56], [0.0, 0.1, -3.56], [0.0, 0.2, -3.55], [0.1, -0.1, -3.56],
        [0.1, 0.0, -3.57], [0.2, -0.3, -3.57], [0.3, -0.3, -3.31],
    ]


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    CRADLE["under"] = load_under()
    try:
        data = server_data()
    except Exception as e:                       # (the server's tables are needed: the registry sync is half the point)
        check(False, "the server's registry and KindSpec rows load (%r)" % (e,))
        return 1
    tmp = tempfile.mkdtemp(prefix="hollow_factory_client_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        counted = "file://" + os.path.join(tmp, "three_counted.mjs").replace("\\", "/")
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            src = os.path.join(ROOT, "web", "js", sub)
            for name in os.listdir(src):
                if not name.endswith(".js"):
                    continue
                with open(os.path.join(src, name), "r", encoding="utf-8") as f:
                    txt = f.read().replace("from 'three'", "from '%s'" % counted)
                with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                    f.write(txt)
        # the synthetic kinds and the 33 stubs (where no real kind is listed yet), added to the aggregators as WP-31 will
        hol = os.path.join(tmp, "js", "hollow")
        with open(os.path.join(hol, "kind_synth_all.js"), "w", encoding="utf-8") as f:
            f.write(SYNTH_KINDS.replace("from 'three'", "from '%s'" % counted))
        groups = {"fold": [], "works": [], "engine": [], "every": []}
        for k, shape, grp, tier, slots in NEW_KINDS:
            groups[grp].append((k, shape, tier, slots))
        for grp, rows in groups.items():
            path = os.path.join(hol, "kinds_%s.js" % grp)
            with open(path, "r", encoding="utf-8") as f:
                txt = f.read()
            add = ["import { stubKind as __stub } from './kinds_common.js';"]
            if grp == "fold":
                add.append("import { batchy as __b, batchySound as __bs, landmark as __l, carrier as __c } from './kind_synth_all.js';")
                add.append("if (!KIND.batchy) KIND.batchy = __b; if (!SOUND.batchy) SOUND.batchy = __bs; if (!KIND.landmark) KIND.landmark = __l;"
                           " if (!SOUND.landmark) SOUND.landmark = __bs; if (!KIND.carrier) KIND.carrier = __c;")
            for k, shape, tier, slots in rows:
                add.append("if (!KIND.%s) KIND.%s = __stub(%s, %s);" % (k, k, json.dumps(k), json.dumps({"shape": shape, "tier": tier, "slots": slots, "deck": grp})))
            with open(path, "w", encoding="utf-8") as f:
                f.write(txt + "\n" + "\n".join(add) + "\n")
        with open(os.path.join(tmp, "three_counted.mjs"), "w", encoding="utf-8") as f:
            f.write(COUNTED_THREE % (three, three))
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "data.json"), "w") as f:
            json.dump(data, f)
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS)
        r = subprocess.run([node, "--expose-gc", os.path.join(tmp, "run.mjs"), "file://" + tmp.replace("\\", "/")], capture_output=True, text=True,
                           timeout=240, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the device renderer ran in Node (%s)" % (r.stderr.strip()[-2500:] or r.stdout.strip()[-2500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    judge(res)
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.1fs" % (time.time() - t0))
    return 1 if FAILS else 0


def bad(section, res):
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
        check(not R["missing"] and R["kinds"] >= 47 + len(SYNTH) and R["v1"] == 14,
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
        over, farbad, tris, verts, slow, impbad = [], [], [], [], [], []
        for k, r in E.items():
            meta_budget = r.get("budget")
            n, f = r["near"], r["far"]
            b = BUDGETS.get(k)
            if b is None:
                continue
            if n["draws"] > b["draws"] or n["tris"] + (n["batchTris"] if n["batched"] else 0) > b["tris"]:
                over.append("%s near %d draws %d tris (%s)" % (k, n["draws"], n["tris"] + n["batchTris"], b))
            if f["draws"] > b["drawsFar"]:
                farbad.append("%s far %d draws (%d)" % (k, f["draws"], b["drawsFar"]))
            near_t = n["tris"] + n["batchTris"]
            far_t = f["tris"] + f["batchTris"]
            if near_t and far_t > 0.4 * near_t + 1:
                tris.append("%s far %d of near %d" % (k, far_t, near_t))
            cls = CLASS_VERTS[TIER[k]]
            if r["staticVerts"] > cls[0] or r["farVerts"] > max(cls[1], 0.45 * r["staticVerts"]) and TIER[k] != "hero":
                verts.append("%s %d / far %d" % (k, r["staticVerts"], r["farVerts"]))
            if r["frameMs"] is not None and r["frameMs"] > 0.05:
                slow.append("%s %.4f ms" % (k, r["frameMs"]))
            if "imp" in r and (r["imp"]["grp"] or r["tierImp"] != 2):
                impbad.append(k)
        check(not over, "every kind near (occupied, with her attachments) within its budget - a batched kind's own draws, its body the batch's (%s)" % over[:5])
        check(not farbad, "every kind far within its far draws (<= 4, <= 2 of its own when batched) (%s)" % farbad[:5])
        check(not tris, "the far model's triangles at most 40 %% of the near ones (%s)" % tris[:5])
        check(not verts, "static vertices within the class (20k, hero 32k), the far part's small (%s)" % verts[:5])
        check(not slow, "frame() at most 0.05 ms a device (mean over 600 frames) (%s)" % slow[:5])
        check(not impbad, "in the beacon tier a kind draws only its beacons (%s)" % impbad)
        print("     near / far (draws, triangles; batched: + the batch's): %s" % ", ".join(
            "%s %d/%d %d/%d" % (k, r["near"]["draws"], r["far"]["draws"], r["near"]["tris"] + r["near"]["batchTris"], r["far"]["tris"] + r["far"]["batchTris"])
            for k, r in E.items() if k in BUDGETS))
        print("     frame() ms a device: %s" % ", ".join("%s %.4f" % (k, r["frameMs"] or 0) for k, r in E.items() if k in BUDGETS))

    # 4 / 5
    S = res["steady"]
    if not bad("the steady state", S):
        a = S["alloc"]
        check(a["builtAll"] >= a["total"] * 0.9 and a["batches"] >= 4, "the steady scene: %d of %d devices built, %d batches" % (a["builtAll"], a["total"], a["batches"]))
        check(a["three"] == 0 and a["typed"] == 0, "no THREE object and no typed array made in 600 frames with power, states and Looks flipping (%s)" % a)
        check(a["gc"] and a["windows"] >= 4 and a["heapPerFrame"] is not None and a["heapPerFrame"] <= 256,
              "the JS heap's new space grows at most 256 bytes a frame (%s B a frame over %d windows, worst %s)" % (a["heapPerFrame"], a["windows"], a["worstWindow"]))
        L = S["light"]
        check(L["watched"] > 300 and L["maxDelta"] <= 0.25, "no watched glow changes by more than 0.25 a frame (glows, instance colours, batch columns, lamps, beacons) (%s)" % L)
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
        check(B["built"] == B["devices"] and 0 < B["frames"] <= 40, "47 kinds x 4 devices appearing at once all built within 40 frames (%d of %d in %d frames)"
              % (B["built"], B["devices"], B["frames"]))
        check(B["maxPer"] <= 6 and B["minPer"] >= 1, "at most 6 builds a frame and at least one while any wait (%d..%d)" % (B["minPer"], B["maxPer"]))
        check(B["nearestFirst"], "the nearest first: no device of a merged kind left nearer than the farthest built that frame (%s)" % B["order"])
        check(B["merges"] >= 47 and not B["errs"], "every kind merged once, ahead of need or for its first build (%d merges; %s)" % (B["merges"], B["errs"][:3]))

    # 8. batches
    Bt = res["batches"]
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
        check(F["sent"] > 1000 and not F["errs"], "every hollow_* effect at every kind and junk ones go through onFx without an error (%d; %s)" % (F["sent"], F["errs"][:3]))
        check(F["light"]["maxDelta"] <= 0.25, "... and the kicks they give keep the light rule (%s)" % F["light"])
        so = F["sound"]
        check(so["nearest"] and all(k in so["loud"] for k in so["nearest"]) and len([k for k in so["loud"] if k != "landmark"]) == 3 and so["landmarks"] == [-20, 40],
              "the nearest three sounding devices within their radius sound, and the two nearest of three landmarks beyond them (%s; nearest %s; landmarks at x %s)"
              % (so["loud"], so["nearest"], so["landmarks"]))
        check(so["after"]["live"] == 0 and so["after"]["sounding"] == 0 and so["disposed"] == 0 and not so["errs"],
              "walking away stops and lets go of every node (%s)" % so["after"])

    # residues
    C = res["cradle"]
    if not bad("the cradle", C):
        m = C["memb"]
        check(m["meshes"] <= 2 and m["minY"] >= CRADLE["rimY"] - 0.01 and m["maxX"] <= -0.72 + 1e-3,
              "the Hush Cradle's only membrane is its canopy: over the head end only, its rim at %.2f m - above her (audit A3: no sac round her) (%s)" % (CRADLE["rimY"], m))
        check(C["inSide"] == 0 and C["sideVerts"] > 0 and C["overBed"] == 0,
              "its sides are open: nothing solid between the rails and the canopy's rim but its two posts and the cords, nothing over the bed (%d of %d; %d)"
              % (C["inSide"], C["sideVerts"], C["overBed"]))
        check(C["bedWorst"] >= 0.009, "the bed lies under her: at least 9 mm below the underside of every woman of 1.50-1.92 m in the cradle pose (%.4f m at %s)"
              % (C["bedWorst"], C["worstAt"]))
        check(abs(C["rock"]["rx"] - 0.03) < 0.005 and abs(C["rock"]["rz"] + 0.04) < 0.005 and not C["errs"],
              "the cradle rocks with her (holdGroup's turn less the lie) (%s; %s)" % (C["rock"], C["errs"][:3]))
    Hl = res["halo"]
    if not bad("the halo", Hl):
        badh = [x for x in Hl if x["inside"] or x["deep"] > -0.1 or x["errs"] or not x["haloOf"]]
        check(not badh, "the Memory Loom's halo clears the head and the hair of women 1.50-1.92 m, head upright or tilted (%s)" % badh[:3])
        check(all(6.2 <= x["minR"] and x["maxR"] <= 7.6 and 7.5 <= x["minY"] <= 9.2 for x in Hl),
              "... a ring just over her crown, sized from her head (%s)" % ", ".join("%.2f m %.2f" % (x["h"], x["radiusM"]) for x in Hl if x["tilt"] == 0))
    Cr = res["carried"]
    if not bad("carried holds", Cr):
        check(Cr["okA"] and not Cr["okB"] and not Cr["okC"], "a carried kind's live occupant is placed by its slot frame (and nothing else is) (%s)" % Cr)


# the 14 kinds' tiers and budgets (devices.js) - the test asserts the measured numbers against them, and them against the
# class (section 1 checks every kind's declared budget there too)
TIER = {"berth": "row", "frame": "standard", "cocoon": "standard", "loom": "standard", "memory": "hero", "cradle": "standard", "organ": "hero",
        "dynamo": "hero", "maw": "hero", "echo": "standard", "vine": "fixture", "skinvat": "fixture", "rest": "row", "nexus": "fixture"}
BUDGETS = {"berth": {"draws": 7, "drawsFar": 2, "tris": 7000}, "frame": {"draws": 7, "drawsFar": 2, "tris": 9000},
           "cocoon": {"draws": 5, "drawsFar": 2, "tris": 4000}, "loom": {"draws": 3, "drawsFar": 1, "tris": 4000},
           "memory": {"draws": 13, "drawsFar": 4, "tris": 6000}, "cradle": {"draws": 8, "drawsFar": 4, "tris": 12000},
           "organ": {"draws": 6, "drawsFar": 3, "tris": 7000}, "dynamo": {"draws": 8, "drawsFar": 4, "tris": 24000},
           "maw": {"draws": 7, "drawsFar": 3, "tris": 8000}, "echo": {"draws": 8, "drawsFar": 4, "tris": 6000},
           "vine": {"draws": 7, "drawsFar": 4, "tris": 3500}, "skinvat": {"draws": 7, "drawsFar": 4, "tris": 6000},
           "rest": {"draws": 0, "drawsFar": 0, "tris": 4000}, "nexus": {"draws": 4, "drawsFar": 4, "tris": 3000}}
CLASS_VERTS = {"hero": (32000, 6000), "standard": (20000, 6000), "row": (20000, 6000), "fixture": (20000, 6000)}


if __name__ == "__main__":
    sys.exit(main())

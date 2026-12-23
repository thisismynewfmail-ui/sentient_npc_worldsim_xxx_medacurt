"""The crowd and the device manager together: the real hub (index.js), manager v2 (devices.js), crowd (standins.js), poses and
people layer (entities.js) in Node, on real server devices (hive_gen through Devices.make, with the tiles the server sends).
test_hollow_standins.py drives the crowd with a manager of its own, test_hollow_factory_client.py the manager without a crowd;
this suite is the seam between them. It checks that

  * every stand-in is seated where the server seats that slot's woman (Kind.body_at; I-6: 2 cm, 0.02 rad), every v1 kind, facing
    and slot, from what a tile carries today - and a wheel with one walker live shows three women at three places;
  * a woman in the snapshot is drawn by exactly one figure in every frame (CLIENT 4.4): walking in from beyond the server's 72 m,
    standing where her device is not built yet, a deck hidden and shown again far off, the camera jumping from near to far;
  * a device that breaks, goes dormant or grows shows nobody once it is emptied, and a woman still in it is drawn once, near and far;
  * an effect that makes a held woman start reaches the women of the very device it moves (devices.js onFx's rule);
  * a pose that says `shut` never holds her face open on her own model either (the crowd's figure: test_hollow_standins.py);
  * no two boxes of a figure share a plane (they would flicker), and her soles stand on her place.
Usage: python3 -B tests/test_hollow_crowd_manager.py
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
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


MODELS_STUB = r"""
import * as THREE from 'three';
export function makeItemMesh() { return new THREE.Group(); }
class Stub { constructor() { this.group = new THREE.Group(); this.dims = { H: 1.7 }; this.t = 3.25; this.phase = 0; }
  update(dt) { this.t += dt; } setLight() {} dispose() { if (this.group.parent) this.group.parent.remove(this.group); } holdPlace() {} }
export class HumanModel extends Stub { constructor(app) { super(); this.app = app; } }
export class CreatureModel extends Stub {}
export function setPersonOptions() {}
export function shadedMaterial() { return new THREE.MeshBasicMaterial(); }
"""

RUN_JS = r"""
const ROOTDIR = process.argv[2];
const fs = await import('node:fs');
const IN = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
let NOW = 100;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
class Node_ {} globalThis.Node = Node_;
const img = (w, h) => ({ data: new Uint8ClampedArray(Math.max(1, w * h * 4)), width: w, height: h });
const CTX = { getImageData: (x, y, w, h) => img(w, h), createImageData: (w, h) => img(w, h), measureText: () => ({ width: 10 }),
  createLinearGradient: () => ({ addColorStop() {} }), createRadialGradient: () => ({ addColorStop() {} }), createPattern: () => ({}) };
const NOOP = () => {};
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
class El extends Node_ {
  getContext() { return this._g || (this._g = new Proxy({ canvas: this }, { get: (t, k) => (k in CTX ? CTX[k] : k in t ? t[k] : NOOP), set: (t, k, v) => { t[k] = v; return true; } })); }
  constructor(t) { super(); this.tagName = t; this.childNodes = []; this.style = {}; this.className = ''; }
  appendChild(c) { this.childNodes.push(c); return c; } removeChild(c) { return c; } replaceChildren() { this.childNodes = []; } remove() {}
  set innerHTML(v) { this.childNodes = []; } get textContent() { return ''; } set textContent(v) {} setAttribute() {} addEventListener() {} }
globalThis.document = { createElement: (t) => new El(t), createTextNode: () => new El('t'), getElementById: () => new El('div'), querySelectorAll: () => [] };
globalThis.window = { innerWidth: 800, innerHeight: 600, addEventListener() {} };
const THREE = await import(ROOTDIR + '/three.mjs');
const S = await import(ROOTDIR + '/js/hollow/standins.js');
const PO = await import(ROOTDIR + '/js/hollow/poses.js');
const { Entities } = await import(ROOTDIR + '/js/entities.js');
const HUB = await import(ROOTDIR + '/js/hollow/index.js');
const out = {};
const part = (name, fn) => { try { out[name] = fn(); } catch (e) { out[name] = { err: String(e && e.stack || e).slice(0, 1500) }; } };
const H = 128, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
function makeWorld() {
  const chunks = new Map(), at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  return { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz), lightAt: () => [3, 10],
    get: (x, y, z) => { const c = at(x, z); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta: (x, y, z) => { const c = at(x, z); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile: (x, y, z) => { const c = at(x, z); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    put(x, y, z, id, meta, tile) {
      const k = (x >> 4) + ',' + (z >> 4);
      if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {}, light: new Uint8Array(256 * H).fill(58) });
      const c = chunks.get(k), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; c.tiles[String(i)] = tile; } };
}
const woman = (seed) => ({ sex: 'f', age: 29, h: 1.7, fat: 0.2, build: 0, skin: '#e2b896', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed, form: 'slim' });
const tileOf = (d, occ, v, st) => ({ type: 'hdev', kind: d.kind, dev: d.id, v, f: d.f, occ, pw: st && st.broken ? 0 : 0.9, st: Object.assign({ on: st && st.broken ? 0 : 1 }, st || {}), cfg: {} });
// a game in a hive: who(device, slot) -> 'live' (in the snapshot), 'standin' (the tile alone) or null
function makeGame(hive, who) {
  const handlers = {};
  const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(70, 800 / 600, 0.05, 1200), world: makeWorld(), reg: { blocks: IN.blocks, clothes: {} },
    link: { send() {} }, env: { daylight: 1 }, settings: { gameplay: { show_names: true } }, admin: { active: false, cut: Infinity, cutAt() { return this.cut; } },
    ui: { find: () => null }, player: { pos: [0, 40, 0], dead: false }, audio: null, hives: [],
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; } };
  const rows = [];
  for (const d of hive) {
    const occ = [];
    for (let s = 0; s < d.slots; s++) {
      const w = who(d, s), id = w ? 'n:' + d.a.join(',') + ':' + s : null;
      occ.push(id);
      if (w) rows.push({ id, d, s, key: d.a.join(','), w });
    }
    game.world.put(d.a[0], d.a[1], d.a[2], IN.blocks.findIndex((b) => b && b.name === 'hdev_' + d.kind), d.f, tileOf(d, occ, 1));
  }
  const E = new Entities(game); E.labels = new El('div'); game.entities = E;
  const hub = new HUB.Hollow(game); game.hollow = hub;
  const live = rows.filter((w) => w.w === 'live'), apps = {};
  for (const w of live) apps[w.id] = woman(1 + rows.indexOf(w));
  E.onApps(apps);
  const cam = game.camera, G = { game, hub, E, cam, rows, live, D: hub.devices, C: hub.standins, near: () => true };
  let tick = 100, n = 0;
  G.snap = () => { tick += 2; E.onSnapshot({ t: 'ents', tick, list: live.filter(G.near).map((w) => { const b = w.d.body[w.s];
    const s = { id: w.id, type: 'npc', p: b.slice(0, 3), yaw: b[3], anim: 'idle', pose: 'hold', name: w.id,
      hold: Object.assign({ k: w.d.pose[w.s], m: 'endure', sg: 0, sa: 0, ey: 1, at: w.d.a.slice(), f: w.d.f, s: w.s }, w.d.kind === 'dynamo' ? { sp: 1.1 } : {}) };
    if (G.mod) G.mod(w, s); return s; }) }); };
  G.frame = () => { if (n++ % 6 === 0) G.snap(); NOW += 1 / 60; game.player.pos = cam.position.toArray(); cam.updateMatrixWorld(); E.update(1 / 60, cam); hub.update(1 / 60, cam); };
  const on = (b) => { if (!(b >= 0)) return false; const a = G.C.crowd.mesh.instanceMatrix.array; for (let i = b * S.BOXES * 16; i < (b + 1) * S.BOXES * 16; i++) if (a[i] !== 0) return true; return false; };
  // how many figures draw this slot's woman: [her own model, the crowd]
  G.src = (w) => { const e = E.map.get(w.id), F = G.C.figureAt(w.key, w.s);
    return [!!(e && e.model && e.model.group.visible && e.model.group.parent && e.obj.visible !== false), !!(F && on(F.block)), e, F]; };
  G.look = (at, d, up = 1.6) => { cam.position.set(at[0] + d, at[1] + up, at[2] + 2); cam.lookAt(at[0], at[1] + 1, at[2]); };
  G.state = (d, occ, v, st) => hub.onDeviceState({ t: 'hdev_state', pos: d.a, tile: tileOf(d, occ, v, st) });
  return G;
}
const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), eu = new THREE.Euler();
const placeOf = (F) => { F.world.decompose(p, q, sc); eu.setFromQuaternion(q, 'YXZ'); return [p.x, p.y, p.z, eu.y]; };
const errs = (G) => [...G.hub._errs].slice(0, 3).concat([...G.D._errs.keys()].slice(0, 3));

// 1. the stand-ins' seats, from the tile as it is sent, against the server's body frames
part('seats', () => {
  const per = {};
  for (const hive of IN.hives) {
    const G = makeGame(hive, () => 'standin');
    for (const w of G.rows) {
      const b = w.d.body[w.s], r = per[w.d.kind] || (per[w.d.kind] = { n: 0, off: 0, worst: 0, none: 0 });
      G.look(b, 3);
      let F = null;
      for (let i = 0; i < 40 && !(F && F.n > 0); i++) { G.frame(); F = G.C.figureAt(w.key, w.s); }
      if (!F) { r.none++; continue; }
      const a = placeOf(F), d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), y = Math.abs(Math.atan2(Math.sin(a[3] - b[3]), Math.cos(a[3] - b[3])));
      r.n++; r.worst = Math.max(r.worst, +d.toFixed(3)); if (d > 0.02 || y > 0.02) r.off++;
    }
  }
  // one walker of three in the snapshot, the other two not: three women at three places
  const wheels = [];
  for (const hive of IN.hives) for (const slot of [0, 1, 2]) {
    const G = makeGame(hive, (d, s) => (d.kind === 'dynamo' ? (s === slot ? 'live' : 'standin') : null));
    if (!G.rows.length) continue;
    G.look(G.rows[0].d.body[1], 5);
    for (let i = 0; i < 60; i++) G.frame();
    for (const d of hive.filter((x) => x.kind === 'dynamo')) {
      const pts = G.rows.filter((w) => w.d === d).map((w) => { const [l, c, e, F] = G.src(w); return l ? e.obj.position.toArray() : c ? placeOf(F) : null; }).filter(Boolean);
      let min = 9; for (let i = 0; i < pts.length; i++) for (let j = 0; j < i; j++) min = Math.min(min, Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1], pts[i][2] - pts[j][2]));
      wheels.push([pts.length, +min.toFixed(2)]);
    }
  }
  return { per, wheels };
});

// 2. one figure a woman, every frame
part('one', () => {
  const hive = IN.hives[0], R = {};
  const mid = [0, 1, 2].map((i) => { let s = 0, n = 0; for (const d of hive) for (const b of d.body) { s += b[i]; n++; } return s / n; });
  const go = (name, fn) => {
    const G = makeGame(hive, () => 'live'), r = R[name] = { frames: 0, women: G.live.length, nobody: 0, twice: 0, longest: 0, ex: null };
    const gone = new Map();
    const dist = (w) => { const b = w.d.body[w.s]; return Math.hypot(b[0] - G.cam.position.x, b[1] - G.cam.position.y, b[2] - G.cam.position.z); };
    G.near = (w) => dist(w) <= 72;                                                     // (the server's own radius)
    const at = (d) => { G.cam.position.set(mid[0] - d, mid[1] + 1.6, mid[2] + 2); G.cam.lookAt(mid[0], mid[1], mid[2]); };
    const step = (count) => {
      G.frame(); r.frames++;
      if (!count) return;
      for (const w of G.live) {
        const [l, c, e] = G.src(w), n = (l ? 1 : 0) + (c ? 1 : 0);
        if (!e || n === 1) { gone.delete(w.id); continue; }
        const dev = G.D.devs.get(w.key);
        if (n === 2) r.twice++; else { r.nobody++; gone.set(w.id, (gone.get(w.id) || 0) + 1); r.longest = Math.max(r.longest, gone.get(w.id)); }
        if (!r.ex) r.ex = [w.d.kind, +dist(w).toFixed(1), n, !dev ? 'no device' : !dev.vis ? 'not built' : dev.shown === -1 ? 'hidden' : 'tier ' + dev.shown];
      }
    };
    fn(G, at, step);
    r.errs = errs(G);
  };
  go('walking in from 100 m at 5 m/s', (G, at, step) => { for (let d = 100; d > 30; d -= 5 / 60) { at(d); step(true); } });
  go('standing 68 m off', (G, at, step) => { at(68); for (let i = 0; i < 300; i++) step(i > 6); });
  go('a deck hidden and shown again at 45 m', (G, at, step) => { let vis = true; at(45); for (let i = 0; i < 120; i++) step(false);
    G.D.decks = { update() {}, visible: () => vis, deckOf: () => 0 };
    for (let r = 0; r < 6; r++) { vis = false; for (let i = 0; i < 20 + r; i++) step(true); vis = true; for (let i = 0; i < 20 + r; i++) step(true); } });
  go('the camera jumping 10 <-> 52 m', (G, at, step) => { at(52); for (let i = 0; i < 120; i++) step(false); at(10); for (let i = 0; i < 120; i++) step(false);
    for (let r = 0; r < 3; r++) { at(52); for (let i = 0; i < 30; i++) step(true); at(10); for (let i = 0; i < 30; i++) step(true); } });
  return R;
});

// 3. broken, dormant and growing devices
part('broken', () => {
  const R = [], hive = IN.hives[0];
  for (const [name, st] of [['broken', { broken: 1 }], ['dormant', { dorm: 1 }], ['growing', { gr: 0.2 }]]) for (const who of ['standin', 'live']) for (const kind of ['frame', 'dynamo']) {
    const G = makeGame(hive, (d) => (d.kind === kind ? who : null)), w = G.rows[0], b = w.d.body[w.s];
    G.look(b, who === 'live' ? 40 : 10);
    for (let i = 0; i < 90; i++) G.frame();
    const before = G.src(w).slice(0, 2);
    // everyone in it let go and the state sent, in one push: a live woman is led away
    G.mod = (x, s) => { if (x.key === w.key) { delete s.hold; s.pose = null; s.p = [b[0] + 3, b[1], b[2] + 3]; } };
    G.state(w.d, new Array(w.d.slots).fill(null), 5, st);
    for (let i = 0; i < 30; i++) G.frame();
    const mine = G.rows.filter((x) => x.key === w.key).map((x) => G.src(x)[1]);
    R.push([name + ', ' + who + ', ' + kind, before, 'emptied', mine.some(Boolean) ? 'still drawn' : 'nobody']);
  }
  for (const [name, st] of [['broken', { broken: 1 }], ['dormant', { dorm: 1 }]]) for (const [from, to] of [[10, 40], [40, 10]]) {
    const G = makeGame(hive, (d) => (d.kind === 'frame' ? 'live' : null)), w = G.rows[0], b = w.d.body[w.s];
    G.look(b, from); for (let i = 0; i < 90; i++) G.frame();
    G.state(w.d, G.rows.filter((x) => x.key === w.key).map((x) => x.id), 5, st);
    let bad = 0;
    for (let i = 0; i < 30; i++) { G.frame(); const s = G.src(w); if (s[0] + s[1] !== 1) bad++; }
    G.look(b, to); for (let i = 0; i < 120; i++) { G.frame(); const s = G.src(w); if (s[0] + s[1] !== 1) bad++; }
    R.push([name + ', still in it, camera ' + from + ' -> ' + to + ' m', [], 'frames not drawn once', bad]);
  }
  return R;
});

// (an effect's place: the manager moves the nearest device within 4 m of it; its women start with it)
part('place', () => {
  const R = [], d = IN.hives[0].find((x) => x.kind === 'frame');
  for (const who of ['live', 'standin']) for (const [name, off, want] of [['in the anchor cell', [0.5, 0.5, 0.5], true], ['1.0 m over the anchor', [0.5, 1, 0.5], true],
    ['1.6 m over the anchor', [0.5, 1.6, 0.5], true], ['9 m over the anchor', [0.5, 9, 0.5], false]]) {
    const G = makeGame([d], () => who), w = G.rows[0];
    G.look(d.body[0], 6); for (let i = 0; i < 40; i++) G.frame();
    G.hub.onFx({ t: 'fx', kind: 'hollow_strike', pos: d.a.map((v, i) => v + off[i]) });
    const e = G.E.map.get(w.id), F = G.C.figureAt(w.key, w.s);
    R.push([who, name, who === 'live' ? !!e && e._kick === 'stutter' : !!F && F.kick === 'stutter', want]);
  }
  return R;
});

// 4. `shut` on her own model (person.js: the hold's expression, else her snapshot's)
part('shut', () => {
  const src = fs.readFileSync(new URL(ROOTDIR + '/js/face.js'), 'utf8'), EX = {}, OPEN = new Set(['o', 'grin', 'cry', 'talk1', 'talk2']);
  for (const m of src.matchAll(/^  ([a-z]+): \['([a-z]+)', \[[^\]]*\], '([a-z0-9]+)'\]/gm)) EX[m[1]] = m[3];
  PO.registerPose('zz_shutlive', { pose(a, o) { PO.stand(a); PO.arms(a, 0.1); }, shut: true });
  const R = { exprs: Object.keys(EX).length };
  for (const k of ['echo', 'zz_shutlive']) {
    let n = 0, open = 0, ex = null;
    for (const m of Object.keys(PO.MODES)) for (const en of Object.keys(EX)) for (const talk of [undefined, 1]) {
      const M = { B: S.standinB(0), s: 1.65 / 32, t: 0, dims: { H: 1.65, s: 1.65 / 32, legLen: 12 * 1.65 / 32 }, app: { seed: 7 } }, s = { expr: [en, 1] };
      if (talk && !(m === 'plead' || m === 'speak' || m === 'call')) continue;
      const o = PO.holdPose(M, {}, s, { k, m, sg: 0, sa: 0, ey: 1, at: [0, 0, 0], f: 0, s: 0 }, 1 / 60), [e2, i2] = o.expr || s.expr;
      n++; if (OPEN.has(i2 < 0.25 ? 'neutral' : EX[e2] || 'neutral')) { open++; ex = ex || [m, en, e2]; }
    }
    R[k] = { n, open, ex };
  }
  return R;
});

// 5. the figure's boxes: no two on one joint share a drawn plane; the soles on her place
part('boxes', () => {
  const shared = new Set(), soles = [], t = new Float64Array(S.BOXES * 7);
  for (const hl of [0, 1, 2, 3]) for (const b of [-3, 0, 3]) {
    const L = S.parseLook('a:c9a27e:3a2a1a:' + hl + ':6b6458:2:4a4038:2:2a2420:170:' + b + ':5', 'x');
    S.boxTable(S.standinB(b), L, t);
    const f = (i, ax, sg) => t[i * 7 + 1 + ax] + sg * t[i * 7 + 4 + ax] / 2, has = (i) => t[i * 7 + 5] > 0;
    for (let i = 0; i < S.BOXES; i++) for (let j = 0; j < i; j++) if (t[i * 7] === t[j * 7] && has(i) && has(j)) for (let ax = 0; ax < 3; ax++) for (const sg of [1, -1]) {
      if (Math.abs(f(i, ax, sg) - f(j, ax, sg)) >= 0.05) continue;
      const O = [0, 1, 2].filter((x) => x !== ax).map((x) => [x, Math.max(f(i, x, -1), f(j, x, -1)), Math.min(f(i, x, 1), f(j, x, 1))]), at = f(i, ax, sg);
      if (O.some(([, lo, hi]) => hi - lo < 0.05)) continue;
      let under = false;                                                              // (inside a third box: nobody sees it)
      for (let k = 0; k < 16; k++) if (k !== i && k !== j && t[k * 7] === t[i * 7] && has(k) && (f(k, ax, sg) - at) * sg > 0.05 && (f(k, ax, -sg) - at) * sg < 0
        && O.every(([x, lo, hi]) => f(k, x, -1) <= lo && f(k, x, 1) >= hi)) under = true;
      if (!under) shared.add('boxes ' + j + ' and ' + i + ', ' + 'xyz'[ax] + (sg > 0 ? '+' : '-'));
    }
  }
  const G = makeGame(IN.hives[0], (d) => (d.kind === 'frame' ? 'standin' : null)), w = G.rows[0], b = w.d.body[w.s], v = new THREE.Vector3();
  G.look(b, 4); for (let i = 0; i < 90; i++) G.frame();
  const F = G.C.figureAt(w.key, w.s);
  for (const i of [14, 15]) { let lo = Infinity; const B = F.boxes, o = i * 7;
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (const sy of [-1, 1]) { v.set(B[o + 1] + sx * B[o + 4] / 2, B[o + 2] + sy * B[o + 5] / 2, B[o + 3] + sz * B[o + 6] / 2).applyMatrix4(F.J[i]); lo = Math.min(lo, v.y); }
    soles.push(+(lo - b[1]).toFixed(3)); }
  return { shared: [...shared], soles };
});
console.log(JSON.stringify(out));
"""


def hives():
    """Real devices: the small and the large v1 blueprint through the server's own Devices.make, every slot's body frame."""
    from sentient.build.blueprint import rotate_xz
    from sentient.hollow import devices as D, hive_gen
    from sentient.world import blocks as B
    D.load_kinds()

    class Host:
        _spec_v2, _chute, geometry, make = staticmethod(D.Devices._spec_v2), staticmethod(D.Devices._chute), D.Devices.geometry, D.Devices.make

        def _now(self):
            return 0.0

    class Woman:
        phen = {"height": 1.7}
    res = []
    for size, rot in (("large", 0), ("small", 0), ("small", 1), ("small", 2), ("small", 3)):
        plan = hive_gen.build_hive(7, "harvest", size)
        hive, rows, host = {"id": "h", "size": size, "devices": {}}, [], Host()

        def to_world(x, y, z, rot=rot, plan=plan):
            rx, rz = rotate_xz(x, z, plan["w"], plan["d"], rot)
            return 1000 + rx, 40 + y, 2000 + rz
        for spec in plan["devices"]:
            k = D.KINDS.get(spec.get("kind"))
            if k is None or not k.holds:
                continue
            dev = host.make(hive, spec, to_world, rot)
            hive["devices"][dev["id"]] = dev
            at = [k.body_at(dev, i, Woman) for i in range(dev["slots"])]
            rows.append({"kind": dev["kind"], "a": list(dev["a"]), "f": dev["f"], "id": dev["id"], "slots": dev["slots"],
                         "pose": [D.pose_of(k, i) for i in range(dev["slots"])], "body": [[float(v) for v in q[0]] + [float(q[1])] for q in at]})
        res.append(rows)
    return {"blocks": B.client_registry(), "hives": res}


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    data = hives()
    tmp = tempfile.mkdtemp(prefix="hollow_crowdman_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            for name in os.listdir(os.path.join(ROOT, "web", "js", sub)):
                if name.endswith(".js"):
                    with open(os.path.join(ROOT, "web", "js", sub, name), encoding="utf-8") as f:
                        txt = MODELS_STUB if sub == "" and name == "models.js" else f.read()
                    with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                        f.write(txt.replace("from 'three'", "from '%s'" % three))
        for name, txt in (("three.mjs", "export * from '%s';" % three), ("package.json", '{"type": "module"}'), ("run.mjs", RUN_JS), ("in.json", json.dumps(data))):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write(txt)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), "file://" + tmp.replace("\\", "/"), os.path.join(tmp, "in.json")],
                           capture_output=True, text=True, timeout=300, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the hub ran in Node (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    def part(name):
        v = res.get(name)
        if v is None or isinstance(v, dict) and "err" in v:
            check(False, "%s ran (%s)" % (name, (v or {}).get("err", "missing")[:1200]))
            return None
        return v
    P = part("seats")
    if P:
        per = P["per"]
        check(len(per) == 10 and sum(r["n"] for r in per.values()) >= 90 and not any(r["off"] or r["none"] for r in per.values()),
              "every stand-in sits where the server seats that slot (I-6: 2 cm, 0.02 rad), from the tile as it is sent: %d seats of %d kinds (off: %s)"
              % (sum(r["n"] for r in per.values()), len(per), {k: r for k, r in per.items() if r["off"] or r["none"]} or "none"))
        check(P["wheels"] and all(n == 3 and d >= 0.9 for n, d in P["wheels"]),
              "a wheel with one of its three walkers in the snapshot shows three women, none within 0.9 m of another (%d wheels; closest %.2f m)"
              % (len(P["wheels"]), min([d for _, d in P["wheels"]] or [0])))
    P = part("one")
    if P:
        for name, r in P.items():
            check(not r["nobody"] and not r["twice"] and not r["errs"], "%s: each of %d women drawn by exactly one figure in each of %d frames (nobody %d, "
                  "for up to %d frames; twice %d; %s %s)" % (name, r["women"], r["frames"], r["nobody"], r["longest"], r["twice"], r["ex"] or "", r["errs"] or ""))
    P = part("broken")
    if P:
        g = [r for r in P if r[2] == "emptied"]
        check(len(g) == 12 and all(r[3] == "nobody" for r in g), "a device that breaks, goes dormant or grows, emptied in the same push, shows nobody (%s)"
              % ([r[0] for r in g if r[3] != "nobody"] or "12 cases"))
        s = [r for r in P if r[2] != "emptied"]
        check(len(s) == 4 and all(r[3] == 0 for r in s), "a woman still in a broken or dormant device is drawn once, near and far (%s)" % ([(r[0], r[3]) for r in s if r[3]] or "4 cases"))
    P = part("place")
    if P:
        check(len(P) == 8 and all(r[2] == r[3] for r in P), "an effect that makes a held woman start reaches the women of the device it moves, live and "
              "stand-in, and nobody 9 m away (%s)" % ([r for r in P if r[2] != r[3]] or "8 cases"))
    P = part("shut")
    if P:
        check(P["exprs"] >= 20 and all(P[k]["n"] > 500 and not P[k]["open"] for k in ("echo", "zz_shutlive")),
              "the echo's face, and any pose's that says `shut`, is never held open on her own model (%s)" % P)
    P = part("boxes")
    if P:
        check(not P["shared"], "no two boxes of a figure share a plane (%s)" % (P["shared"] or "none"))
        check(all(-0.03 <= y <= 0.02 for y in P["soles"]), "her soles stand on her place, within 3 cm (%s m)" % P["soles"])
    print("\n%d checks failed" % len(FAILS) if FAILS else "\nALL OK", "in %.1f s" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())

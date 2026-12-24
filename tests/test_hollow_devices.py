"""The Hollow's devices in the browser (web/js/hollow/devices.js) and their panel (devpanel.js), run in Node.js on the
browser's own code with a stand-in world, stand-in people (a skeleton of joints like person.js's) and a small stand-in
page with a fake clock:

  * every device kind builds (empty, and with someone held at each of its seats, whose joints the cuffs, sleeves, masks
    and the cocoon's bands follow - the kinds on a grid by their widths, in the shown states they declare: kindMeta's
    demo), animates and disposes without an error; every hdev_<kind> block of the registry has a kind;
  * a live hdev_state is taken only if its v is not older than what this browser has, and is written back into the
    chunk's tiles; a chunk payload older than the live state never undoes it;
  * unknown kinds are ignored (a state, a tile on the wrong block, a block this browser cannot draw);
  * a broken block forgets its device (and frees its visuals); far devices are hidden past their kind's own far radius,
    then freed past its free radius (kindMeta's); the F6 cutaway hides them; belts get one tread per chunk that runs with
    the hive's power and stops without it;
  * no new material or geometry is made while devices animate, and no glow changes by more than 0.25 in a frame
    (the photosensitivity rule) - also as the hive's power fails and returns;
  * the panel shows a full and an empty spec (condition, actions enabled or disabled with the reason, settings) and
    sends the right messages: actions, a free action only on a second click within 3 s, settings throttled to one per
    160 ms with a final one, a dragged value never moved by an echo, hdev_close on closing, closing itself far away;
  * the hub (index.js): after a reconnect an open panel asks for itself again as a reopen (the server takes it out to
    9 m), and an hdev_close from the server closes the panel of that device (game.js hands it over).

    python tests/test_hollow_devices.py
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


RUN_JS = r"""
import fs from 'node:fs';
// ---- a fake clock, timers driven by it
let NOW = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
const timers = [];
let tid = 1;
globalThis.setTimeout = (fn, ms) => { const id = tid++; timers.push({ id, at: NOW + (ms || 0) / 1000, fn }); return id; };
globalThis.clearTimeout = (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); };
const advance = (s) => {
  const end = NOW + s;
  for (;;) {
    timers.sort((a, b) => a.at - b.at);
    if (!timers.length || timers[0].at > end) break;
    const t = timers.shift(); NOW = t.at; t.fn();
  }
  NOW = end;
};
// ---- a small page: elements with children, classes, attributes, listeners and simple selectors
class Node_ {}
globalThis.Node = Node_;
class Txt extends Node_ { constructor(t) { super(); this.data = String(t); this.parentNode = null; } get textContent() { return this.data; } set textContent(v) { this.data = String(v); } remove() { if (this.parentNode) this.parentNode.removeChild(this); } }
const PROPS = ['disabled', 'checked', 'value', 'type', 'title', 'id', 'min', 'max', 'step', 'name'];
class El extends Node_ {
  constructor(tag) {
    super(); this.tagName = tag.toUpperCase(); this.childNodes = []; this.parentNode = null; this.style = {}; this.attrs = {}; this.on = {};
    this.disabled = false; this.checked = false; this.value = ''; this.type = ''; this.title = ''; this.id = ''; this.min = ''; this.max = ''; this.step = ''; this.name = '';
    this._cls = new Set();
    const self = this;
    this.classList = { add: (...c) => c.forEach((x) => self._cls.add(x)), remove: (...c) => c.forEach((x) => self._cls.delete(x)), contains: (c) => self._cls.has(c),
      toggle: (c, on) => { const want = on === undefined ? !self._cls.has(c) : !!on; if (want) self._cls.add(c); else self._cls.delete(c); return want; } };
  }
  get className() { return [...this._cls].join(' '); }
  set className(v) { this._cls = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get children() { return this.childNodes.filter((c) => c instanceof El); }
  get firstChild() { return this.childNodes[0] || null; }
  appendChild(c) { if (c.parentNode) c.parentNode.removeChild(c); c.parentNode = this; this.childNodes.push(c); return c; }
  append(...cs) { for (const c of cs) this.appendChild(c instanceof Node_ ? c : new Txt(c)); }
  removeChild(c) { const i = this.childNodes.indexOf(c); if (i >= 0) this.childNodes.splice(i, 1); c.parentNode = null; return c; }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  setAttribute(k, v) { this.attrs[k] = String(v); if (PROPS.includes(k)) this[k] = k === 'disabled' || k === 'checked' ? true : String(v); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  addEventListener(t, fn) { (this.on[t] = this.on[t] || []).push(fn); }
  removeEventListener(t, fn) { const a = this.on[t] || []; const i = a.indexOf(fn); if (i >= 0) a.splice(i, 1); }
  dispatch(t) { for (const fn of [...(this.on[t] || [])]) fn({ type: t, target: this }); }
  click() { if (!this.disabled) this.dispatch('click'); }
  get textContent() { return this.childNodes.map((c) => c.textContent).join(''); }
  set textContent(v) { for (const c of this.childNodes) c.parentNode = null; this.childNodes = v === '' || v === null || v === undefined ? [] : [new Txt(v)]; }
  set innerHTML(v) { this.textContent = ''; }
  all() { const out = []; const walk = (n) => { for (const c of n.children) { out.push(c); walk(c); } }; walk(this); return out; }
  matches(sel) {
    const m = sel.match(/^([a-z]*)((?:\.[\w-]+)*)((?:\[[\w-]+(?:="[^"]*")?\])*)$/i);
    if (!m) return false;
    if (m[1] && this.tagName !== m[1].toUpperCase()) return false;
    for (const c of m[2].split('.').filter(Boolean)) if (!this._cls.has(c)) return false;
    for (const a of m[3].match(/\[[^\]]+\]/g) || []) {
      const [, k, v] = a.match(/^\[([\w-]+)(?:="([^"]*)")?\]$/);
      if (!(k in this.attrs)) return false;
      if (v !== undefined && this.attrs[k] !== v) return false;
    }
    return true;
  }
  querySelectorAll(sel) { return this.all().filter((e) => e.matches(sel)); }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}
const head = new El('head');
globalThis.document = { createElement: (t) => new El(t), createTextNode: (t) => new Txt(t), head,
  getElementById: (id) => head.children.find((e) => e.id === id) || null };

const ROOTDIR = process.argv[2];
const THREE = await import(process.argv[3]);
const { DeviceVisuals, DEVICE_KINDS, kindMeta, kindDef, cocoonBands } = await import(ROOTDIR + '/js/hollow/devices.js');
const { devicePanel } = await import(ROOTDIR + '/js/hollow/devpanel.js');
const reg = JSON.parse(fs.readFileSync(new URL(ROOTDIR + '/reg.json'), 'utf8'));
const out = {};
const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
// ---- a stand-in world
const H = 192;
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
    lightAt() { return [3, 10]; },
    put(x, y, z, id, meta = 0, tile = null) { const c = w.ensure(x, z), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; return c; },
    set(x, y, z, id, meta = 0, tile = null) {           // a 'blocks' edit, as world.js applies it
      const c = w.ensure(x, z), i = idx(x, y, z), old = c.ids[i];
      c.ids[i] = id; c.meta[i] = meta;
      if (tile) c.tiles[String(i)] = tile; else if (old !== id) delete c.tiles[String(i)];
      for (const fn of w.listeners) fn(x, y, z, id, meta, old);
    },
  };
  return w;
}
function makeGame() {
  const handlers = {};
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  const sent = [];
  const game = { scene, camera, world: makeWorld(), reg, entities: { map: new Map() }, admin: { cut: Infinity, cutAt() { return this.cut; } },
    ui: { win: null, find(k) { return this.win && this.win.kind === k ? this.win : null; }, close(w) { if (this.win === w) { this.win = null; w.obj.dispose(); } } },
    player: { pos: [0, 40, 0], dead: false }, link: { send: (m) => sent.push(JSON.parse(JSON.stringify(m))) }, audio: null,
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; }, emit(ev, x) { for (const fn of handlers[ev] || []) fn(x); }, sent };
  return game;
}
// the shown states each kind declares (CLIENT 6.34: the gallery's and the tour's tables live in the kinds: kindMeta.demo)
const ST = Object.fromEntries(DEVICE_KINDS.map((k) => [k, (kindMeta(k).demo || {}).st || {}]));
// the kinds on a grid by their widths (8 a row, rows as deep as their widest kind), all within the full detail of a camera
// in its middle: a kind's footprint from its pick boxes and its seats
const footprint = (k) => {
  const M = kindMeta(k);
  let w = 1.5, d = 1.5;
  for (const b of M.pick) { w = Math.max(w, Math.abs(b[0]), Math.abs(b[3])); d = Math.max(d, Math.abs(b[2]), Math.abs(b[5])); }
  for (const s of M.seats) { w = Math.max(w, Math.abs(s[0]) + 0.6); d = Math.max(d, Math.abs(s[2]) + 0.6); }
  return [Math.ceil(2 * w + 1), Math.ceil(2 * d + 1)];
};
function gridOf(kinds, x0, z0) {
  const at = {}, PER = 8;
  let z = z0;
  for (let r = 0; r * PER < kinds.length; r++) {
    const row = kinds.slice(r * PER, r * PER + PER), deep = Math.max(...row.map((k) => footprint(k)[1]));
    let x = x0;
    for (const k of row) { const [w] = footprint(k); at[k] = [x + Math.floor(w / 2), z + Math.floor(deep / 2)]; x += w; }
    z += deep;
  }
  return at;
}
const tileFor = (kind, v = 1, extra = {}) => Object.assign({ type: 'hdev', kind, dev: 'h1:' + kind + ':1', v, f: 1, occ: ['n_' + kind], pw: 0.9, st: ST[kind] || {}, cfg: { glow: '#5dff8a', fog: 0.5 } }, extra);
// a person's skeleton as person.js builds it (skin pixels under a scaled root), enough for joints to be read
function personModel(H = 1.7) {
  const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, armW: 3, armD: 4, upperArm: 6, lowerArm: 6, legW: 4, shinW: 3.6, shinD: 3.6,
    thighLen: 6, shinLen: 6, legX: 2.2, head: 8 };
  B.legLen = 12; B.total = 32;
  const s = H / B.total;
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
    j['grip' + side] = J('gr' + side, j['elbow' + side], 0, -B.lowerArm + 1.3, -0.3);
    j['hip' + side] = J('hp' + side, j.hips, sx * B.legX, 0, 0);
    j['knee' + side] = J('kn' + side, j['hip' + side], 0, -B.thighLen, 0);
  }
  return { group, root, j, B, s, dims: { H, s, B, legLen: B.legLen * s }, lightF: 0.1, torchF: 0, t: 0, lights: [], setLight(f, t) { this.lightF = f; this.torchF = t; this.lights.push(f); } };
}
function addPerson(game, id, at, slot, pos) {
  const model = personModel();
  const obj = new THREE.Group();
  obj.add(model.group);
  obj.position.set(pos[0], pos[1], pos[2]);
  game.scene.add(obj);
  const e = { id, model, obj, pos, last: { name: 'Mara ' + id, hold: { k: 'frame', m: 'endure', at, s: slot } } };
  game.entities.map.set(id, e);
  return e;
}
const frames = (D, cam, n, dt = 1 / 60, each) => { for (let i = 0; i < n; i++) { advance(dt); D.update(dt, cam); if (each) each(i); } };

// ---------------------------------------------------------------------------------------------- 1. every kind
try {
  const regKinds = reg.blocks.filter((b) => b && /^hdev_/.test(b.name)).map((b) => b.name.slice(5));
  out.kinds = { list: DEVICE_KINDS, missing: regKinds.filter((k) => !DEVICE_KINDS.includes(k)) };
  const g = makeGame(), w = g.world;
  const placed = [], GRID = gridOf(DEVICE_KINDS, 2, 2), GRID2 = gridOf(DEVICE_KINDS, 2, 60);
  DEVICE_KINDS.forEach((k) => {
    const [x, z] = GRID[k], y = k === 'cradle' || k === 'vine' ? 50 : 40;
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) w.put(x + dx, 39, z + dz, idOf('hollow_deck'));
    w.put(x, y, z, idOf('hdev_' + k), 1, tileFor(k));
    placed.push([k, x, y, z]);
    const seats = kindMeta(k).seats;
    for (let s = 0; s < seats.length; s++) {
      // (her place: the kind's seat, turned with the device's facing f 1 - local -z faces east)
      const st = seats[s], ox = -st[2], oz = st[0];
      addPerson(g, 'n_' + k + (s ? s : ''), [x, y, z], s, [x + 0.5 + ox, y + st[1], z + 0.5 + oz]);
    }
  });
  // and the same kinds empty, farther along
  DEVICE_KINDS.forEach((k) => { const [x, z] = GRID2[k]; w.put(x, 40, z, idOf('hdev_' + k), 0, tileFor(k, 1, { occ: [null], st: {} })); });
  const D = new DeviceVisuals(g, null);
  for (const c of w.chunks.values()) D.onChunk(c);
  const cam = g.camera;
  const built = {}, errs = {};
  for (const [k, x, y, z] of placed) {
    cam.position.set(x + 0.5, y + 1.6, z + 4); cam.lookAt(x + 0.5, y + 1, z + 0.5); cam.updateMatrixWorld();
    frames(D, cam, 40);
    const [ex, ez] = GRID2[k], d = D.devAt(x, y, z), de = D.devAt(ex, 40, ez);
    cam.position.set(ex + 0.5, 41.6, ez + 4); cam.updateMatrixWorld();
    frames(D, cam, 20);
    built[k] = { full: !!(d && d.vis), empty: !!(de && de.vis), meshes: d && d.vis ? d.vis.grp.children.length + d.vis.att.children.length : 0 };
  }
  // the attachments follow the joints: the frame's cuffs sit at her wrists
  const fr = placed.find((p) => p[0] === 'frame');
  cam.position.set(fr[1] + 0.5, fr[2] + 1.6, fr[3] + 3); cam.updateMatrixWorld();
  frames(D, cam, 5);
  const fd = D.devAt(fr[1], fr[2], fr[3]), pe = g.entities.map.get('n_frame');
  const m4 = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  fd.vis.cuffs.getMatrixAt(0, m4); m4.decompose(p, q, sc);
  pe.obj.updateMatrixWorld(true);
  const wrist = pe.model.j.elbowL.localToWorld(new THREE.Vector3(0, -pe.model.B.lowerArm + 1.6, 0));
  out.cuff = { visible: fd.vis.cuffs.visible, off: +p.distanceTo(wrist).toFixed(4), raised: Math.max(...pe.model.lights) };
  // the cocoon (content gate: no shell round her) holds her by bands at her hips, her shins and her upper arms, fitted to the
  // heights of her joints; it buds seven clusters; an empty one has its bands drawn back into its tracks
  const co = placed.find((pp) => pp[0] === 'cocoon');
  const cd = D.devAt(co[1], co[2], co[3]), ce = D.devAt(GRID2.cocoon[0], 40, GRID2.cocoon[1]);
  const cm = g.entities.map.get('n_cocoon').model, cw = (j) => +(cm.j[j].getWorldPosition(new THREE.Vector3()).y - co[2]).toFixed(3);
  const cb = cocoonBands(cd), cbe = ce && ce.vis ? cocoonBands(ce) : null;
  const zMin = (b) => { if (!b) return null; let z = 1e9; for (let i = 2; i < b.pos.length; i += 3) z = Math.min(z, b.pos[i]); return +z.toFixed(3); };
  out.cocoon = { crystals: cd.vis.crystals.count, reach: cb && cb.reach, emptyReach: cbe && cbe.reach, front: zMin(cb), emptyFront: zMin(cbe),
    slabs: cb && cb.bands.map((b) => b.slab.map((v) => +v.toFixed(3))), joints: { hips: cw('hips'), knee: cw('kneeL'), shoulder: cw('shoulderL') }, s: cm.s };
  out.built = built;
  // where a unit's hand goes at the 14 (service_v1.js): how far each point it names lies off the machine as it is built
  out.service = {};
  for (const [k, , y] of placed) {
    const K = kindDef(k), d = D.devAt(GRID[k][0], y, GRID[k][1]);
    if (!kindMeta(k).v1 || !d || !d.vis) continue;
    const rows = Object.entries(d.service || K.service || {}), best = rows.map(() => 9);
    d.vis.grp.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().makeRotationY(-d.yaw).multiply(new THREE.Matrix4().makeTranslation(-d.ox, -d.oy, -d.oz));
    const T = new THREE.Triangle(), M = new THREE.Matrix4(), I = new THREE.Matrix4(), Q = new THREE.Vector3(), P = rows.map(([, r]) => new THREE.Vector3(...r[1]));
    d.vis.grp.traverse((o) => {
      if (!o.isMesh || !o.geometry.attributes.position || o.material.blending === THREE.AdditiveBlending) return;
      const p = o.geometry.attributes.position, ix = o.geometry.index, n = ix ? ix.count : p.count;
      for (let c = 0; c < (o.isInstancedMesh ? o.count : 1); c++) {
        M.copy(inv).multiply(o.matrixWorld);
        if (o.isInstancedMesh) { o.getMatrixAt(c, I); M.multiply(I); }
        for (let i = 0; i + 2 < n; i += 3) {
          [T.a, T.b, T.c].forEach((v, j) => v.fromBufferAttribute(p, ix ? ix.getX(i + j) : i + j).applyMatrix4(M));
          P.forEach((q, r) => { if (best[r] > 0.01) { const m = T.closestPointToPoint(q, Q).distanceTo(q); if (m < best[r]) best[r] = m; } });
        }
      }
    });
    out.service[k] = Object.fromEntries(rows.map(([j], r) => [j, +best[r].toFixed(3)]));
  }
  out.errors1 = [...D._errs.keys()];
  // nothing new is made while they animate (materials and geometries carry a running id)
  // (a machine freed while the camera was far off is built again as it comes near: that is over before the counting begins)
  const by = {};
  let made = 0, madeM = 0;
  for (const [k, x, y, z] of placed) {
    cam.position.set(x + 0.5, y + 1.6, z + 4); cam.updateMatrixWorld(); frames(D, cam, 40);
    const a0 = new THREE.BufferGeometry().id, b0 = new THREE.MeshBasicMaterial().id;
    frames(D, cam, 30);
    const n = new THREE.BufferGeometry().id - a0 - 1, m = new THREE.MeshBasicMaterial().id - b0 - 1;
    if (n || m) by[k] = [n, m];
    made += n; madeM += m;
  }
  out.alloc = { materials: madeM, geometries: made, by };
  // the light rule: every glow strength, frame to frame, while the hive's power fails and returns and states jump
  let maxD = 0, worst = '';
  const over = {};
  const watch = [];
  for (const d of D.devs.values()) {
    if (!d.vis) continue;
    for (const o of [...d.vis.grp.children, ...d.vis.att.children, ...d.vis.grp.children.flatMap((c) => c.children || [])]) {
      const dv = o.userData && o.userData.dv;
      if (dv) for (const key of ['uI', 'uGlowI', 'uInner', 'uSheen', 'uTone']) if (typeof dv[key] === 'number') watch.push([d.kind + '.' + key, dv, key, d]);
      if (o.isInstancedMesh && o.instanceColor && o.material.blending === THREE.AdditiveBlending) watch.push([d.kind + '.instances', o.instanceColor.array, null, d, dv]);
    }
  }
  const prev = watch.map(([, ref, key, , dv]) => (key ? ref[key] : Float32Array.from(ref, (v) => v * (dv && typeof dv.uI === 'number' ? dv.uI : 1))));
  const sample = () => watch.forEach(([name, ref, key, , dv], i) => {
    if (key) { const dd = Math.abs(ref[key] - prev[i]); if (dd > 0.25) over[name] = Math.max(over[name] || 0, +dd.toFixed(3)); if (dd > maxD) { maxD = dd; worst = name; } prev[i] = ref[key]; return; }
    const I = dv && typeof dv.uI === 'number' ? dv.uI : 1;                 // (an instance's light: its colour times its mesh's strength)
    for (let k = 0; k < ref.length; k++) { const v = ref[k] * I, dd = Math.abs(v - prev[i][k]); if (dd > 0.25) over[name] = Math.max(over[name] || 0, +dd.toFixed(3)); if (dd > maxD) { maxD = dd; worst = name; } prev[i][k] = v; }
  });
  const gx = placed.reduce((a, p) => a + p[1], 0) / placed.length, gz = placed.reduce((a, p) => a + p[3], 0) / placed.length;
  cam.position.set(gx, 44, gz + 8); cam.lookAt(gx, 40, gz); cam.updateMatrixWorld();
  for (let r = 0; r < 4; r++) {
    for (const d of D.devs.values()) { d.pw = r % 2 ? 1 : 0.05; d.st = Object.assign({}, d.st, { hum: r % 2, flow: r % 2, busy: r % 2, on: r % 2, grow: r % 2 }); }
    frames(D, cam, 90, 1 / 60, sample);
  }
  // broken, a machine goes dark - what its frame lit, what it always lights, its far lights, its lamps, whatever its kind says
  // they should be - and has it all back when it is mended; one that is come upon broken was never lit
  {
    const set = (st) => { for (const d of D.devs.values()) { d.pw = 1; d.st = Object.assign({}, d.st, st); } };
    const NK = kindDef('nexus');
    NK.lamp = (D_, d, o) => { o.x = d.mid.x; o.y = d.mid.y; o.z = d.mid.z; o.want = 0.9; };
    set({ hum: 1, flow: 1, busy: 1, on: 1, grow: 1 });
    frames(D, cam, 150, 1 / 60, sample);
    const base = watch.filter(([, , key, d]) => key && d.vis && d.vis.grp.visible), v0 = base.map(([, ref, key]) => ref[key]);
    const lamps = () => +Math.max(...D.U.uLamps.value.map((v) => v.w)).toFixed(3);
    const R = out.dark = { n: base.length, lit: v0.filter((v) => v > 0.15).length, lamps: lamps() };
    set({ broken: 1 });
    frames(D, cam, 90, 1 / 60, sample);
    R.left = base.filter(([, ref, key]) => ref[key] > 0.1001).map((v) => v[0]); R.lampsBroken = lamps();
    set({ broken: 0 });
    const top = v0.map(() => 0);                                          // (some rise and fall with a voice: the most each shows)
    frames(D, cam, 200, 1 / 60, () => { sample(); base.forEach(([, ref, key], i) => { top[i] = Math.max(top[i], ref[key]); }); });
    R.lost = base.filter((b, i) => v0[i] > 0.15 && top[i] < 0.7 * v0[i]).map((v) => v[0]);
    // (far off, by its beacons: one that says it is always lit)
    const nx = D.devAt(GRID2.nexus[0], 40, GRID2.nexus[1]), L = kindMeta('nexus').lod, far = (st) => {
      nx.st = Object.assign({}, nx.st, st); frames(D, cam, 240); return +nx.bk[0].toFixed(3); };
    nx.beacons = [[0, 1, 0, 1, 'glow', () => 1]]; nx.bcol = [null]; nx.bk = new Float32Array(1);
    cam.position.set(GRID2.nexus[0] + 0.5, 41.6, GRID2.nexus[1] + (L.any + L.imp) / 2); cam.updateMatrixWorld();
    R.beacon = far({ broken: 0 }); R.beaconBroken = far({ broken: 1 });
    // (come upon broken: the most any of its lights ever shows)
    const fx = GRID2.nexus[0], fz = GRID2.nexus[1] + 200;
    w.set(fx, 40, fz, idOf('hdev_memory'), 0, tileFor('memory', 1, { occ: [null], st: Object.assign({}, ST.memory, { broken: 1 }) }));
    const dead = D.devAt(fx, 40, fz);
    let most = 0;
    cam.position.set(fx + 0.5, 41.6, fz + 5); cam.updateMatrixWorld();
    frames(D, cam, 90, 1 / 60, () => { if (dead.vis) for (const o of [dead.vis.grp, dead.vis.att]) o.traverse((q) => { const dv = q.userData.dv; if (dv) for (const k of ['uI', 'uInner', 'uGlowI']) if (dv[k] > most) most = dv[k]; }); });
    R.dead = { built: !!dead.vis, most: +most.toFixed(3) };
  }
  out.flash = { maxDelta: +maxD.toFixed(3), worst, watched: watch.length, over };
  // and disposed: nothing left in the scene from the devices, every device forgotten
  const before = g.scene.children.length;
  D.dispose();
  delete kindDef('nexus').lamp;                                           // (the dark check's own)
  out.dispose = { before, groupGone: !g.scene.children.includes(D.group), devs: D.devs.size, errors: [...D._errs.keys()] };
} catch (e) { out.err1 = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- 2. states, unknowns, edits
try {
  const g = makeGame(), w = g.world;
  w.put(5, 40, 5, idOf('hollow_deck'));
  const c = w.put(5, 41, 5, idOf('hdev_frame'), 2, tileFor('frame', 3, { st: { gem: 0.1, gk: 'gem_ruby' } }));
  const D = new DeviceVisuals(g, null);
  D.onChunk(c);
  const d = D.devAt(5, 41, 5);
  const s0 = { v: d.v, f: d.f, gem: d.st.gem };
  D.onState({ t: 'hdev_state', pos: [5, 41, 5], tile: tileFor('frame', 5, { st: { gem: 0.5 } }) });
  const s1 = { v: d.v, gem: d.st.gem, chunkV: w.getTile(5, 41, 5).v, chunkGem: w.getTile(5, 41, 5).st.gem };
  D.onState({ t: 'hdev_state', pos: [5, 41, 5], tile: tileFor('frame', 4, { st: { gem: 0.2 } }) });
  const s2 = { v: d.v, gem: d.st.gem };
  D.onState({ t: 'hdev_state', pos: [5, 41, 5], tile: tileFor('frame', 5, { st: { gem: 0.55 } }) });
  const s3 = { v: d.v, gem: d.st.gem };
  // a payload fetched before the live state (older v) arrives: the live state stays, and is written back over it
  c.tiles[String(idx(5, 41, 5))] = tileFor('frame', 2, { st: { gem: 0.05 } });
  D.onChunk(c);
  const s4 = { v: d.v, gem: d.st.gem, chunkV: w.getTile(5, 41, 5).v };
  // unknown kinds: a state for a kind nobody knows, a tile on the wrong block, a hdev tile on plain stone
  D.onState({ t: 'hdev_state', pos: [9, 41, 9], tile: { type: 'hdev', kind: 'bogus', v: 1, st: {} } });
  D.onState({ t: 'hdev_state', pos: [9, 41, 9], tile: { type: 'hdev', kind: 'constructor', v: 1, st: {} } });
  w.put(7, 41, 7, idOf('hdev_cocoon'), 0, tileFor('frame', 1));
  w.put(8, 41, 8, idOf('stone') > 0 ? idOf('stone') : 1, 0, tileFor('organ', 1));
  D.onChunk(w.chunk(0, 0));
  D.onState({ t: 'hdev_state', pos: [5, 41, 5], tile: tileFor('organ', 9) });        // (not what the block is)
  out.unknown = { bogus: !!D.devAt(9, 41, 9), wrongBlock: D.devAt(7, 41, 7) ? D.devAt(7, 41, 7).kind : null, onStone: !!D.devAt(8, 41, 8), frameKept: d.kind,
    frameV: d.v, devs: D.devs.size };
  out.states = { s0, s1, s2, s3, s4 };
  // a block put down by an edit (its tile with it), then broken
  const cam = g.camera;
  cam.position.set(6, 43, 10); cam.lookAt(5, 41, 5); cam.updateMatrixWorld();
  frames(D, cam, 5);
  const builtBefore = !!d.vis, kids = D.group.children.length;
  w.set(5, 41, 5, 0, 0);
  out.broken = { builtBefore, forgotten: !D.devAt(5, 41, 5), freed: D.group.children.length < kids };
  w.set(6, 41, 6, idOf('hdev_organ'), 3, tileFor('organ', 2, { f: 3 }));
  const od = D.devAt(6, 41, 6);
  out.placed = { kind: od && od.kind, v: od && od.v, f: od && od.f };
  // a tile with no facing: the block's meta gives it
  w.set(6, 41, 9, idOf('hdev_rest'), 2, { type: 'hdev', kind: 'rest', v: 1, st: {} });
  out.metaFacing = D.devAt(6, 41, 9) ? D.devAt(6, 41, 9).f : null;
  D.onState({ t: 'hdev_state', pos: [6, 41, 6], tile: null });
  out.goneByState = !D.devAt(6, 41, 6);
  // far away: hidden, then (after 3 s past 80 m) freed; near again: built again; the cutaway hides it
  w.set(5, 41, 5, idOf('hdev_nexus'), 0, tileFor('nexus', 1));
  const nd = D.devAt(5, 41, 5);
  frames(D, cam, 5);
  const near = !!nd.vis;
  const NL = kindMeta('nexus').lod;
  cam.position.set(5.5, 41.8, 5.5 + (NL.any + NL.free) / 2 + 1); cam.updateMatrixWorld();   // (past its far radius: hidden, kept)
  frames(D, cam, 300);
  const hidden = nd.vis ? !nd.vis.grp.visible : false;
  cam.position.set(5.5, 41.8, 5.5 + NL.free + 12); cam.updateMatrixWorld();                // (past its free radius for 3 s: freed)
  frames(D, cam, 200);
  const freed = !nd.vis;
  cam.position.set(6, 43, 10); cam.updateMatrixWorld();
  frames(D, cam, 3);
  const again = !!nd.vis;
  g.admin.cut = 39;
  frames(D, cam, 2);
  const cut = nd.vis && !nd.vis.grp.visible;
  g.admin.cut = Infinity;
  out.lod = { near, hidden, freed, again, cut };
  // belts: one tread for the chunk's belts, running with the hive's power
  for (let x = 1; x <= 4; x++) w.set(x, 40, 12, idOf('hollow_belt'), 1);
  w.set(5, 40, 12, idOf('hollow_gullet'), 0);
  frames(D, cam, 30);
  // the intake at its end: what it is drawn from, that nothing of it ever changes its size, that it stands shut and still,
  // opens for a thing riding in, takes it down through the open blades once the server has it, and shuts again
  {
    const gu = D.gullets.get('5,40,12'), gv = gu.vis, M4 = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), S3 = new THREE.Vector3();
    const mats = [], pos = gv.blades.geometry.attributes.position;
    gv.grp.traverse((o) => { if (o.isMesh) mats.push(Object.keys(D.S.m).find((k) => D.S.m[k] === o.material) || '?'); });
    const set = () => Array.from(gv.blades.instanceMatrix.array).map((v) => v.toFixed(5)).join();
    const size = () => { let w1 = 0; gv.grp.traverse((o) => { for (const v of [o.scale.x, o.scale.y, o.scale.z]) w1 = Math.max(w1, Math.abs(v - 1)); });
      for (let i = 0; i < gv.blades.count; i++) { gv.blades.getMatrixAt(i, M4); M4.decompose(P, Q, S3); w1 = Math.max(w1, Math.abs(S3.x - 1), Math.abs(S3.y - 1), Math.abs(S3.z - 1)); } return w1; };
    // the widest circle about its middle no blade reaches into, and the farthest any part reaches from it
    const hole = () => { let r = 9; for (let i = 0; i < gv.blades.count; i++) { gv.blades.getMatrixAt(i, M4); for (let j = 0; j < pos.count; j++) { P.fromBufferAttribute(pos, j).applyMatrix4(M4); r = Math.min(r, Math.hypot(P.x, P.z)); } } return +r.toFixed(3); };
    const reach = () => { let r = 0; const c = gv.collar.geometry.attributes.position; for (let j = 0; j < c.count; j++) r = Math.max(r, Math.abs(c.getX(j)), Math.abs(c.getZ(j)));
      for (let i = 0; i < gv.blades.count; i++) { gv.blades.getMatrixAt(i, M4); for (let j = 0; j < pos.count; j++) { P.fromBufferAttribute(pos, j).applyMatrix4(M4); r = Math.max(r, Math.abs(P.x), Math.abs(P.z)); } } return +r.toFixed(3); };
    const R = out.intake = { mats, glow: gv.dv.uGlowI, shut: hole(), reach: reach(), far: gv.far };
    const still = set();
    let worst = 0, stirred = 0;
    const watch = (n, each) => frames(D, cam, n, 1 / 60, (i) => { worst = Math.max(worst, size()); if (each) each(i); });
    watch(600, () => { if (set() !== still) stirred++; });
    R.stirred = stirred;
    // a thing lying beside it opens nothing; one riding toward it does, before it is there
    const thing = (id, x, v) => { const e = { id, last: { type: 'item', v }, pos: [x, 41, 12.5], obj: new THREE.Group(), model: { group: new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 0.05), new THREE.MeshBasicMaterial()) } };
      e.obj.position.set(x, 41.3, 12.5); e.obj.add(e.model.group); g.entities.map.set(id, e); return e; };
    thing('lies', 4.6, undefined); watch(60); R.beside = hole(); g.entities.map.delete('lies');
    const e = thing('rides', 3.6, [1.5, 0, 0]);
    let at = null;
    watch(56, () => { e.pos[0] += 1.5 / 60; e.obj.position.x = e.pos[0]; if (at === null && hole() > 0.24) at = +(5.5 - e.pos[0]).toFixed(2); });
    R.openAt = at; R.open = hole(); R.reachOpen = reach();
    D.onFx({ kind: 'hollow_gulp', pos: [5.5, 41, 12.5] });
    const seen = []; let twice = 0;
    watch(6, () => { if (gu.fall && gu.fall.o.visible) twice++; });       // (the entity is still drawn: nothing of ours beside it)
    g.entities.map.delete('rides');
    watch(120, () => { if (gu.fall && gu.fall.o.visible) seen.push([gu.fall.o.position.x - 5.5, gu.fall.o.position.y - 41, hole()]); });
    const thru = seen.filter((q) => q[1] < 0.1);
    R.drop = { twice, n: seen.length, from: seen.length ? +seen[0][0].toFixed(2) : null, low: seen.length ? +Math.min(...seen.map((q) => q[1])).toFixed(2) : null,
      off: thru.length ? +Math.max(...thru.map((q) => Math.abs(q[0]))).toFixed(3) : null, gap: thru.length ? Math.min(...thru.map((q) => q[2])) : null, left: !!gu.fall };
    R.after = hole(); R.again = set() === still; R.size = +worst.toFixed(6);
    // its shapes are let go of when they are its own; a weapon, a round, an android's part share theirs, and a model's record
    // on them is not copied
    const gulp = (shared) => {
      const q = thing('g' + shared, 5.0, [1, 0, 0]), m = q.model.group; let freed = 0, read = 0;
      m.geometry.addEventListener('dispose', () => { freed++; });
      if (shared) m.userData = { free() {}, weapon: { toJSON() { read++; return {}; } } };
      const ud = m.userData;
      gu.item = q; D._gulletGulp([5.5, 41, 12.5]);
      const fell = !!gu.fall; g.entities.map.delete(q.id); D._gulletDrop(gu); gu.item = null;
      return [fell, freed, read, m.userData === ud];
    };
    R.shapes = [gulp(0), gulp(1)];
  }
  const bc = D.beltChunks.get('0,0');
  const n0 = bc && bc.vis ? bc.vis.mesh.count : 0;
  const sc0 = bc ? bc.scroll : 0;
  frames(D, cam, 60);
  const moved = bc ? bc.scroll - sc0 : 0;
  w.set(4, 40, 12, 0, 0);
  frames(D, cam, 2);
  const n1 = bc && bc.vis ? bc.vis.mesh.count : 0;
  for (const dd of D.devs.values()) dd.pw = 0.0;                      // (the hive's power gone)
  frames(D, cam, 400);
  const sc1 = bc.scroll;
  frames(D, cam, 60);
  out.belts = { n0, n1, moved: +moved.toFixed(3), stopped: +(bc.scroll - sc1).toFixed(4), gullet: D.gullets.size, gulletBuilt: !!(D.gullets.get('5,40,12') || {}).vis };
  out.errors2 = [...D._errs.keys()];
  D.dispose();
} catch (e) { out.err2 = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- 2b. sound
try {
  // a stand-in for the Web Audio graph: every node remembers whether it was started, stopped, connected
  const live = new Set();
  class Param { constructor(v) { this.value = v; } setTargetAtTime(v) { this.value = v; } setValueAtTime(v) { this.value = v; } linearRampToValueAtTime(v) { this.value = v; } exponentialRampToValueAtTime(v) { this.value = v; } }
  class ANode { constructor() { this.conn = 0; live.add(this); } connect(n) { this.conn++; return n; } disconnect() { this.conn = 0; live.delete(this); } }
  class Osc extends ANode { constructor() { super(); this.frequency = new Param(440); this.detune = new Param(0); this.started = false; this.stopped = false; } start() { this.started = true; } stop() { this.stopped = true; } }
  const ctx = { currentTime: 0, createOscillator: () => new Osc(), createGain: () => Object.assign(new ANode(), { gain: new Param(1) }),
    createBiquadFilter: () => Object.assign(new ANode(), { frequency: new Param(350), Q: new Param(1), type: 'lowpass' }) };
  const shots = { burst: 0, tone: 0, creak: 0 };
  const g = makeGame(), w = g.world;
  const master = new ANode();
  live.delete(master);
  g.audio = { ctx, master, vol: { effects: 0.8 }, _burst: (f, dur, gn, q) => { shots.burst++; if (dur === 0.55 && q === 9) shots.creak++; }, _tone: () => shots.tone++ };
  const at = { organ: [4, 40, 4], frame: [8, 40, 4], dynamo: [4, 44, 9], cocoon: [8, 40, 9] };
  for (const [k, [x, y, z]] of Object.entries(at)) w.put(x, y, z, idOf('hdev_' + k), 0, tileFor(k, 1, { pw: 1 }));
  addPerson(g, 'n_frame', at.frame, 0, [8.5, 40.06, 4.5]);            // (a gland pulses only while it draws: someone held)
  const D = new DeviceVisuals(g, null);
  for (const c of w.chunks.values()) D.onChunk(c);
  const cam = g.camera;
  cam.position.set(5, 41.6, 5); cam.lookAt(6, 41, 6); cam.updateMatrixWorld();
  frames(D, cam, 60 * 14, 1 / 60, (i) => { ctx.currentTime = NOW; });
  const organ = D.devAt(4, 40, 4);
  const oscs = [...live].filter((n) => n instanceof Osc);
  const voices = oscs.filter((o) => o.frequency.value > 60).length;
  const byDist = [...D.devs.values()].sort((a, b) => cam.position.distanceTo(a.mid) - cam.position.distanceTo(b.mid)).map((d) => d.kind);
  const sounding = [...(D._loud || [])].map((d) => d.kind);
  const gain = organ.snd ? organ.snd.gain.gain.value : 0;
  const shotsA = Object.assign({}, shots);
  const st0 = organ.st;
  organ.st = Object.assign({}, st0, { broken: 1 });
  frames(D, cam, 30, 1 / 60, () => { ctx.currentTime = NOW; });
  const brokenGain = organ.snd ? organ.snd.gain.gain.value : 0;
  organ.st = st0;
  cam.position.set(8.5, 41.6, 11); cam.updateMatrixWorld();             // (beside the cocoon: it creaks now and then)
  frames(D, cam, 60 * 14, 1 / 60, () => { ctx.currentTime = NOW; });
  const creaks = shots.creak - shotsA.creak;
  // walk away: every drone fades and every node is stopped and let go
  cam.position.set(6, 41.6, 60); cam.updateMatrixWorld();
  frames(D, cam, 120, 1 / 60, () => { ctx.currentTime = NOW; });
  const leftAfterWalk = live.size, stoppedAll = oscs.every((o) => o.stopped);
  cam.position.set(6, 41.6, 6.5); cam.updateMatrixWorld();
  frames(D, cam, 60, 1 / 60, () => { ctx.currentTime = NOW; });
  const backAgain = [...D.devs.values()].filter((d) => d.snd).length;
  D.dispose();
  advance(1);
  out.sound = { voices, sounding: sounding.sort(), nearest: byDist.slice(0, 3).sort(), gain: +gain.toFixed(4), brokenGain, shots: shotsA, creaks, leftAfterWalk, stoppedAll, backAgain,
    leftAfterDispose: live.size, errors: [...D._errs.keys()] };
} catch (e) { out.err2b = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- 2c. the blocks under the models
try {
  const R = out.bare = { flagged: reg.blocks.filter((b) => b.bare).map((b) => b.name).sort(), v1: DEVICE_KINDS.filter((k) => kindMeta(k).v1) };
  const TK = (await import(ROOTDIR + '/js/hollow/kind_tally.js')).default, stub = TK.stub, build = TK.build;
  const nameOf = (i) => reg.blocks[i].name;
  // the manager: told to the world once a model of the kind stands - not for a placeholder, nor when the model fails
  const run = (set, n = 60) => {
    const g = makeGame(), w = g.world, calls = [], cam = g.camera;
    w.setBare = (ids, keys) => calls.push([[...ids].map(nameOf).sort(), [...keys].sort()]);
    w.put(5, 41, 5, idOf('hdev_tally'), 0, tileFor('tally', 1, { occ: [] }));
    w.put(6, 41, 5, idOf('hollow_socket'), 0, { type: 'hpart', dev: 'h1:tally:1' });
    w.put(10, 41, 10, idOf('hdev_frame'), 0, tileFor('frame', 1, { occ: [null] }));
    w.put(20, 41, 5, idOf('hdev_tally'), 0, tileFor('tally', 1, { occ: [] }));
    w.put(40, 41, 5, idOf('hollow_socket'), 0);
    const D = new DeviceVisuals(g, null);
    for (const c of w.chunks.values()) D.onChunk(c);
    cam.position.set(12, 43, 14); cam.lookAt(12, 41, 5); cam.updateMatrixWorld();
    const more = set(D, g);
    frames(D, cam, n);
    if (more) more(cam, calls);
    const errs = [...D._errs.keys()];
    D.dispose();
    return { calls, errs };
  };
  TK.stub = true;
  R.stub = run(() => {}).calls;
  R.tank = run((D) => { D.socketsStand(); }).calls;
  TK.stub = false;
  R.real = run(() => {}).calls;
  R.fails = run(() => { TK.build = () => { throw new Error('no such luck'); }; });
  TK.build = build;
  R.failsLater = run((D, g) => (cam, calls) => { TK.build = () => { throw new Error('no such luck'); }; g.world.set(14, 41, 5, idOf('hdev_tally'), 0, tileFor('tally', 1, { occ: [] })); frames(D, cam, 60); }).calls;
  TK.build = build; TK.stub = stub;
  // the world: the chunks that hold one meshed anew, and those round them for one that hid the faces and the light about it
  const { World } = await import(ROOTDIR + '/js/world.js'), SH = await import(ROOTDIR + '/js/shapes.js');
  let mesh = null;
  globalThis.self = { postMessage: (m) => { mesh = m; } };
  await import(ROOTDIR + '/js/mesher_worker.js');
  const nb = reg.blocks.length;
  self.onmessage({ data: { type: 'init', blocks: reg.blocks, faces: new Uint16Array(nb * 6), front: new Int32Array(nb).fill(-1), colors: reg.blocks.map((b) => b.color) } });
  SH.setup(reg.blocks);
  const W0 = Object.assign(Object.create(World.prototype), { chunks: new Map(), bare: null });
  for (let x = 0; x < 6; x++) for (let z = 0; z < 6; z++) W0.chunks.set(x + ',' + z, { cx: x, cz: z, ids: new Uint16Array(1), dirty: false, urgent: false });
  const dirty = () => { const l = [...W0.chunks.values()].filter((c) => c.dirty).map((c) => c.cx + ',' + c.cz); for (const c of W0.chunks.values()) c.dirty = false; return l; };
  W0.setBare([idOf('hollow_socket')], ['2,2']); R.dirtySocket = dirty();
  W0.setBare([idOf('hollow_socket'), idOf('hdev_tally')], ['2,2', '9,9']); R.dirtyCube = dirty().length;
  // the mesher: a chunk of floor with a wall, a lamp, the Tally's cube and a socket on it, and one of v1's cubes
  const P = 8, W = 32, at = (x, y, z) => ((x + P) * W + (z + P)) * H + y, ids = new Uint16Array(W * W * H);
  const wall = idOf('hollow_deck'), lamp = reg.blocks.findIndex((b) => b.light >= 12 && b.solid);
  for (let x = 0; x < W; x++) for (let z = 0; z < W; z++) for (let y = 0; y <= 40; y++) ids[(x * W + z) * H + y] = wall;
  for (let x = 0; x < W; x++) for (let z = 0; z < W; z++) for (let y = 50; y <= 60; y++) ids[(x * W + z) * H + y] = wall;
  const T1 = [8, 41, 8], S1 = [11, 41, 8], V1 = [4, 41, 4];
  ids[at(...T1)] = idOf('hdev_tally'); ids[at(7, 41, 8)] = wall; ids[at(...S1)] = idOf('hollow_socket'); ids[at(...V1)] = idOf('hdev_dynamo'); ids[at(9, 41, 11)] = lamp;
  const go = (bare) => {
    mesh = null;
    self.onmessage({ data: { type: 'mesh', key: '0,0', cx: 0, cz: 0, pad: P, ids: ids.slice(), meta: new Uint8Array(ids.length), bio: new Uint8Array(W * W).fill(4), tiles: {}, signs: {}, bare, version: 0 } });
    if (!mesh || mesh.type === 'error') throw new Error('the mesher: ' + (mesh && mesh.error));
    // whose face it is: just behind its middle
    const of = {};
    for (const o of [mesh.opaque, mesh.cutout, mesh.blend]) for (let q = 0; o && q < o.pos.length / 12; q++) {
      const c = [0, 0, 0], n = [0, 1, 2].map((a) => Math.sign(o.nor[q * 16 + a]));
      for (let k = 0; k < 4; k++) for (let a = 0; a < 3; a++) c[a] += o.pos[(q * 4 + k) * 3 + a] / 64;
      const key = c.map((v, a) => Math.floor(v - 0.02 * n[a])).join(), side = n.join();
      (of[key] = of[key] || []).push(side);
    }
    const L = (x, y, z) => mesh.light[((x << 4) | z) * H + y] & 15;
    return { cube: (of[T1.join()] || []).length, socket: (of[S1.join()] || []).length, v1: (of[V1.join()] || []).length, floor: (of['8,40,8'] || []).includes('0,1,0'),
      wall: (of['7,41,8'] || []).includes('1,0,0'), light: L(...T1), beside: L(8, 41, 9) };
  };
  R.own = reg.blocks[idOf('hdev_tally')].light;
  R.drawn = go(null);
  R.hidden = go(W0.bare);
} catch (e) { out.err2c = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- 2d. a stopped machine's seams, the server's clock
try {
  const R = out.stopped = {}, TK = kindDef('tally'), frame0 = TK.frame, glow0 = TK.ownGlow, seen = [];
  TK.frame = (D_, dev, v, f) => { seen.push(f.rt); }; TK.ownGlow = false;      // (a kind that leaves its body's glow to the manager)
  const g = makeGame(), w = g.world, cam = g.camera;
  w.put(5, 41, 5, idOf('hdev_tally'), 0, tileFor('tally', 1, { occ: [], st: {} }));
  w.put(9, 41, 5, idOf('hdev_loom'), 0, tileFor('loom', 1, { occ: [null], st: { on: 1 } }));
  const D = new DeviceVisuals(g, null);
  for (const c of w.chunks.values()) D.onChunk(c);
  cam.position.set(7, 43, 9); cam.lookAt(7, 41, 5); cam.updateMatrixWorld();
  const t = D.devAt(5, 41, 5), l = D.devAt(9, 41, 5);
  let step = 0, last = null;
  const lights = (d) => [d.u.uGlowI, d.vis ? d.vis.gdv.uI : 0], see = () => { const v = [...lights(t), ...lights(l)]; if (last) v.forEach((x, i) => { step = Math.max(step, Math.abs(x - last[i])); }); last = v; };
  const at = (st) => { t.st = { ...t.st, ...st }; l.st = { ...l.st, ...st }; frames(D, cam, 120, 1 / 60, see); return { tally: lights(t).map((x) => +x.toFixed(3)), loom: +l.u.uGlowI.toFixed(3) }; };
  R.run = at({}); R.off = at({ on: false }); R.again = at({ on: true }); R.step = +step.toFixed(3);
  delete g.entities.serverNow; frames(D, cam, 5); R.own = Math.abs(seen.at(-1) - D.time) < 1e-6;
  g.entities.serverNow = (now) => now - 100; frames(D, cam, 5); R.server = Math.abs(seen.at(-1) - (performance.now() / 1000 - 100)) < 0.5;
  g.entities.serverNow = () => undefined; frames(D, cam, 5); R.none = Math.abs(seen.at(-1) - D.time) < 1e-6;
  TK.frame = frame0; TK.ownGlow = glow0; R.errs = [...D._errs.keys()];
  D.dispose();
} catch (e) { out.err2d = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- 3. the panel
try {
  const g = makeGame();
  g.world.put(10, 40, 10, idOf('hdev_frame'));
  const previews = [];
  g.hollow = { devices: { preview: (pos, patch) => previews.push(patch) } };
  const n7 = { id: 'n7', last: { name: 'Mara Velden', hold: { k: 'frame', m: 'endure', at: [10, 40, 10] } } };
  g.entities.map.set('n7', n7);
  g.player.pos = [10.5, 41, 12];
  const full = { t: 'hdev_open', pos: [10, 40, 10], kind: 'frame', label: 'Harvest Frame', dev: 'h1:frame:3', v: 4,
    occ: [{ slot: 0, id: 'n7', name: 'Mara Velden', mode: 'endure', words: 'Enduring it', vit: { hp: 0.8, blood: 0.7, fear: 0.6, conscious: 0.9, plasma: 0.4, deficit: 0.6 } }],
    st: { gem: 0.6, gk: 'gem_ruby', flow: 0.8, on: true }, cfg: { glow: '#5dff8a', pulse: 0.5, veins: true }, pw: 0.85,
    actions: [{ a: 'free', label: 'Unclamp her', slot: 0, enabled: true }, { a: 'halt', label: 'Halt the draw', enabled: true },
      { a: 'jam', label: 'Jam it', enabled: false, why: 'Only the dynamo can be jammed' }],
    fields: [{ k: 'glow', type: 'color', label: 'Glow', value: '#5dff8a' }, { k: 'pulse', type: 'range', label: 'Pulse', value: 0.5, min: 0, max: 1, step: 0.05 },
      { k: 'veins', type: 'check', label: 'Veins', value: true }] };
  const P = devicePanel(g, full);
  g.ui.win = { kind: 'hdev', obj: P, el: P.el };
  const el = P.el;
  const text = el.textContent;
  const btn = (a) => el.querySelector('button[data-a="' + a + '"]');
  out.panelFull = { kind: P.kind, id: el.id, title: el.querySelector('.ttl').textContent, name: text.includes('Mara Velden'),
    // the server's words at first, then (live) what her snapshot says she is doing
    doing: el.querySelector('.hdp-doing').textContent, meters: el.querySelectorAll('.hdp-meter').map((m) => m.querySelector('.hdp-ml').textContent),
    own: (el.querySelectorAll('.hdp-meter').find((m) => m.querySelector('.hdp-ml').textContent === 'Plasma deficit') || { querySelector: () => ({ textContent: null }) })
      .querySelector('.hdp-mv').textContent,
    desc: el.querySelector('.hdp-desc').textContent.length > 20, gem: text.includes('ruby'), samePos: P.samePos([10.2, 40.9, 10.7]) && !P.samePos([11, 40, 10]),
    halt: !!btn('halt') && !btn('halt').disabled, jamDisabled: !!btn('jam') && btn('jam').disabled, why: text.includes('Only the dynamo can be jammed'),
    freeInBlock: !!el.querySelector('.hdp-occ').querySelector('button[data-a="free"]'),
    fields: el.querySelectorAll('input').map((i) => i.attrs['data-k'] + ':' + i.type), style: !!document.getElementById('hdev-panel-style') };
  n7.last = { name: 'Mara Velden', hold: { k: 'frame', m: 'struggle', at: [10, 40, 10] } };
  advance(0.6); P.tick(0.6);
  out.panelFull.live = el.querySelector('.hdp-doing').textContent;
  // actions
  btn('halt').click();
  const afterHalt = g.sent.slice(); g.sent.length = 0;
  btn('free').click();
  const armed = { sent: g.sent.length, label: btn('free').textContent, cls: btn('free').classList.contains('armed') };
  btn('free').click();
  const freed = g.sent.slice(); g.sent.length = 0;
  btn('free').click();
  advance(3.2);
  const expired = { label: btn('free').textContent, sent: g.sent.length };
  btn('jam').click();
  out.panelActs = { afterHalt, armed, freed, expired, jamSent: g.sent.length };
  g.sent.length = 0;
  // a range dragged: one message at once, then at most one per 160 ms, a final one on release; the echo never moves it
  const r = el.querySelector('input[data-k="pulse"]');
  r.dispatch('pointerdown');
  for (let i = 1; i <= 6; i++) { r.value = String(0.5 + i * 0.05); r.dispatch('input'); advance(0.05); }
  P.onState({ t: 'hdev_state', pos: [10, 40, 10], tile: { type: 'hdev', kind: 'frame', v: 5, cfg: { glow: '#ff0000', pulse: 0.1, veins: false }, st: {}, pw: 0.5, occ: ['n7'] } });
  const dragged = r.value, glowAfterEcho = el.querySelector('input[data-k="glow"]').value;
  advance(0.3);
  r.value = '0.85'; r.dispatch('change');
  const cfgMsgs = g.sent.filter((m) => m.t === 'hdev_cfg');
  P.onState({ t: 'hdev_state', pos: [10, 40, 10], tile: { type: 'hdev', kind: 'frame', v: 3, cfg: { pulse: 0.2 }, st: {}, occ: [] } });
  out.panelCfg = { msgs: cfgMsgs.map((m) => [m.cfg.pulse, m.final, m.pos.join(',')]), times: cfgMsgs.length, dragged, glowAfterEcho, previews: previews.length,
    olderIgnored: r.value === '0.85' && el.querySelectorAll('.hdp-occ').length === 1 };
  g.sent.length = 0;
  const chk = el.querySelector('input[data-k="veins"]');
  chk.checked = true; chk.dispatch('change');
  out.panelCheck = g.sent.slice();
  g.sent.length = 0;
  // she is taken out (the tile's occupants): her block goes; walking off closes the panel, which tells the server
  P.onState({ t: 'hdev_state', pos: [10, 40, 10], tile: { type: 'hdev', kind: 'frame', v: 6, cfg: {}, st: {}, occ: [null] } });
  const emptied = el.textContent.includes('Nobody is held here.') && !!btn('free') && !!btn('halt');
  g.player.pos = [30, 41, 30];
  advance(0.6); P.tick(0.6);
  out.panelClose = { emptied, sent: g.sent.slice(), closed: P.closed, win: g.ui.win };
  g.sent.length = 0;
  // an occupant whose device the vital floor has eased: the panel says her body is failing (and nothing for junk)
  const PF = devicePanel(g, { t: 'hdev_open', pos: [10, 40, 10], kind: 'loom', label: 'Labor Loom', v: 1, st: {}, cfg: {}, pw: 1, actions: [], fields: [],
    occ: [{ slot: 0, id: 'n7', name: 'Mara Velden', mode: 'work', vit: { energy: 0.3 }, failing: 'water' }] });
  const PJ = devicePanel(g, { t: 'hdev_open', pos: [10, 40, 10], kind: 'loom', label: 'Labor Loom', v: 1, st: {}, cfg: {}, pw: 1, actions: [], fields: [],
    occ: [{ slot: 0, id: 'n7', name: 'Mara Velden', mode: 'work', vit: {}, failing: { x: 1 } }] });
  out.panelFail = { text: (PF.el.querySelector('.hdp-fail') || { textContent: '' }).textContent, junk: !PJ.el.querySelector('.hdp-fail') };
  PF.dispose(); PJ.dispose();
  g.sent.length = 0;
  // an empty spec
  const P2 = devicePanel(g, { t: 'hdev_open', pos: [10, 40, 10], kind: 'cocoon', label: 'Lithic Cocoon', v: 1, occ: [null], st: {}, cfg: {}, pw: 1,
    actions: [{ a: 'free', label: 'Cut her out', slot: 0, enabled: false, why: 'Nobody is in its bands' }], fields: [] });
  const t2 = P2.el.textContent;
  out.panelEmpty = { nobody: t2.includes('Nobody is held here.'), why: t2.includes('Nobody is in its bands'), disabled: P2.el.querySelector('button[data-a="free"]').disabled,
    settingsHidden: P2.el.querySelector('.hdp-section').style.display === 'none', meters: P2.el.querySelectorAll('.hdp-meter').length };
  // the block goes (broken): the panel closes
  g.player.pos = [10.5, 41, 11];
  g.world.put(10, 40, 10, idOf('hollow_deck'));
  advance(0.6); P2.tick(0.6);
  out.panelEmpty.closedWhenGone = P2.closed;
  out.panelEmpty.sent = g.sent.slice();
  // a malformed spec never throws
  const P3 = devicePanel(g, { pos: 'x', occ: 'nope', actions: [null, { a: 3 }], fields: [{ k: 'q', type: 'weird' }], vit: null });
  out.panelBad = { ok: !!P3.el, closedOk: (P3.dispose(), true) };
} catch (e) { out.err3 = String(e.stack || e); }
// ---- the hub (index.js) and the server's word on an open panel: after a reconnect the open panel asks for itself again
// (reopen: the server takes it out to 9 m, where the panel itself stays open); an hdev_close from the server closes it
try {
  const { Hollow } = await import(ROOTDIR + '/js/hollow/index.js');
  const g = makeGame();
  g.world.put(10, 40, 10, idOf('hdev_frame'));
  g.player.pos = [10.5, 41, 18.4];                       // (8 m off: past the 7 m an opening needs, inside the 9 m it stays)
  const P = devicePanel(g, { t: 'hdev_open', pos: [10, 40, 10], kind: 'frame', label: 'Harvest Frame', v: 1, occ: [null], st: {}, cfg: {}, pw: 1,
    actions: [], fields: [] });
  g.ui.win = { kind: 'hdev', obj: P, el: P.el };
  const fails = [];
  const hub = { game: g, _fail: (w, e) => fails.push(w + ': ' + (e && e.message)) };
  Hollow.prototype.rejoin.call(hub);
  const asked = g.sent.slice();
  g.sent.length = 0;
  Hollow.prototype.closePanel.call(hub, { t: 'hdev_close', pos: [11, 40, 10] });       // another device's: not this panel
  const keptForOther = !P.closed && g.ui.win !== null;
  Hollow.prototype.closePanel.call(hub, { t: 'hdev_close', pos: [10, 40, 10] });
  out.hub = { asked, keptForOther, closed: P.closed, win: g.ui.win, told: g.sent.slice(), fails };
  g.sent.length = 0;
  Hollow.prototype.rejoin.call(hub);                     // nothing open: nothing asked
  Hollow.prototype.closePanel.call(hub, { t: 'hdev_close', pos: [10, 40, 10] });
  out.hub.idle = g.sent.slice();
  // game.js's own handler for an open chest's contents: the first opens the window and sounds; a refresh changes the one
  // that is open, and when the player has closed it meanwhile it opens and sounds nothing
  {
    const src = /on\('container', (\(m\) => \{[\s\S]*?\n    \})\);/.exec(fs.readFileSync(new URL(ROOTDIR + '/js/game.js'), 'utf8'));
    const did = [], game = { win: null, ui: { find: () => game.win }, audio: { open: () => did.push('sound') }, openWin: (w) => { did.push('window'); game.win = { obj: w }; } };
    const P = { ContainerWindow: class { constructor(gm, m) { this.m = m; } refresh(m) { did.push('contents'); this.m = m; } } };
    const bound = src ? new Function('P', 'return function () { return ' + src[1] + '; }')(P).call(game) : null;
    const go = (m) => { did.length = 0; bound(m); return did.join(' '); };
    out.hub.chest = bound ? [go({ inv: [] }), go({ inv: [1], refresh: 1 }), (game.win = null, go({ inv: [2], refresh: 1 })), go({ inv: [3] }), go({ inv: [4] })] : null;
  }
  out.hub.fails2 = fails.slice();
} catch (e) { out.err4 = String(e.stack || e); }
console.log(JSON.stringify(out));
"""


def registry():
    try:
        from sentient.world import blocks as B
        return {"blocks": B.client_registry()}
    except Exception as e:                       # (a broken server package must not hide the browser's own checks)
        print("     (no server registry: %r; using the device names alone)" % (e,))
        names = ["air", "stone", "hollow_deck", "hollow_belt", "hollow_gullet"] + ["hdev_" + k for k in (
            "berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat", "rest", "nexus")]
        return {"blocks": [{"id": i, "name": n, "solid": n not in ("air", "hdev_cradle", "hdev_vine"), "shape": "cube"} for i, n in enumerate(names)]}


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    tmp = tempfile.mkdtemp(prefix="hollow_devices_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        for sub in [""] + sorted(d for d in os.listdir(os.path.join(ROOT, "web", "js")) if os.path.isdir(os.path.join(ROOT, "web", "js", d))):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            src = os.path.join(ROOT, "web", "js", sub)
            for name in os.listdir(src):
                if not name.endswith(".js"):
                    continue
                with open(os.path.join(src, name), "r", encoding="utf-8") as f:
                    txt = f.read().replace("from 'three'", "from '%s'" % three)
                with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                    f.write(txt)
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "reg.json"), "w") as f:
            json.dump(registry(), f)
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), "file://" + tmp.replace("\\", "/"), three], capture_output=True, text=True,
                           timeout=240, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the device code ran in Node (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 1. every kind
    if res.get("err1"):
        check(False, "every kind built and ran (%s)" % res["err1"][:1500])
    else:
        k = res["kinds"]
        check(len(k["list"]) >= 47 and not k["missing"],
              "a kind for every hdev_ block of the registry: v1's 14 and the factory's 33 (%s; missing %s)"
              % (len(k["list"]), k["missing"]))
        bad = [kk for kk, b in res["built"].items() if not (b["full"] and b["empty"] and b["meshes"] > 0)]
        check(not bad, "every kind builds, occupied and empty (%s)" % (bad or "%d kinds" % len(res["built"])))
        check(not res["errors1"], "... and animates without an error (%s)" % res["errors1"][:3])
        # where a unit's hand goes at the 14 (decisions.md, Dec 19): a row for every job the castes are sent there for, each
        # naming a point on the machine (that none is near her: test_hollow_chores.py, with posed women)
        sv = res["service"]
        off = [(kk, j, m) for kk, r in sv.items() for j, m in r.items() if m > (0.16 if kk == "dynamo" else 0.06)]
        check(len(sv) == 14 and not off, "every point the 14 kinds' service rows name lies on the machine itself (%d rows; the wheel's "
              "on its turning rim) (%s)" % (sum(map(len, sv.values())), off[:6]))
        from sentient.hollow import kindspec as KS
        lack = [(kk, j) for kk in sv for j in ({c_["job"] for g_ in (1, 2) for c_ in KS.chores_for(kk, g_)} | {"inspect", "_"}
                | ({"put", "take", "round"} if KS.SPECS[kk]["holds"] else set())) if j not in sv[kk]]
        check(not lack, "... and none of the jobs they are sent to it for is without one (%s)" % lack)
        c = res["cuff"]
        check(c["visible"] and c["off"] < 0.02, "the frame's cuffs follow her wrists (%s)" % c)
        check(c["raised"] > 0.2, "... and the gland's light falls on her (%s)" % c["raised"])
        # (WP-V1IMG, the content gate: the cocoon is no longer a pod with an opening for her face that stands split open when
        # empty - the coordinator's decision on WP-18's note 12; its bands are fitted to her joints, round her front)
        co = res["cocoon"]
        j, sc = co["joints"], co["s"]
        want = [(j["hips"] + 1.4 * sc, j["hips"] + 2.7 * sc), (j["knee"] - 3.8 * sc, j["knee"] - 2.6 * sc), (j["shoulder"] - 3.3 * sc, j["shoulder"] - 2.2 * sc),
                (j["shoulder"] - 3.3 * sc, j["shoulder"] - 2.2 * sc)]
        off = [round(max(abs(a - w[0]), abs(b - w[1])), 3) for (a, b), w in zip(co["slabs"] or [], want)]
        check(co["reach"] == 1 and len(off) == 4 and max(off) < 0.005 and co["front"] < -0.08 and co["crystals"] == 28,
              "the cocoon holds her by bands round her front at her hips, her shins and her upper arms, at the heights of her joints "
              "(off by %s m; reach %s; their front at z %s), and buds seven clusters (%s crystals)" % (off, co["reach"], co["front"], co["crystals"]))
        check(co["emptyReach"] == 0 and co["emptyFront"] is not None and co["emptyFront"] >= 0.1,
              "... an empty cocoon has its bands drawn back into its tracks: nothing of them in front of where she would stand (z %s; reach %s)"
              % (co["emptyFront"], co["emptyReach"]))
        a = res["alloc"]
        check(a["materials"] == 0 and a["geometries"] == 0, "no material or geometry is made while devices animate (%s)" % a)
        fl = res["flash"]
        check(fl["watched"] > 30 and fl["maxDelta"] <= 0.25, "no glow changes by more than 0.25 in a frame, even as the hive's power fails (%s)" % fl)
        dk = res["dark"]
        check(dk["n"] > 40 and dk["lit"] > 20 and not dk["left"] and dk["lamps"] > 0.2 and dk["lampsBroken"] <= 0.1,
              "broken, a machine goes dark: none of the %d lights its meshes carry (%d lit) is left above a tenth, nor its lamps (%s, then %s; left %s)"
              % (dk["n"], dk["lit"], dk["lamps"], dk["lampsBroken"], dk["left"][:4]))
        check(not dk["lost"], "... mended, it has them all back (%s)" % dk["lost"][:4])
        check(dk["beacon"] > 0.8 and dk["beaconBroken"] <= 0.1, "... so do its far lights, whatever its kind says they should be (%s, then %s)" % (dk["beacon"], dk["beaconBroken"]))
        check(dk["dead"]["built"] and dk["dead"]["most"] <= 0.1, "... and one that is come upon broken was never lit (%s)" % dk["dead"])
        d = res["dispose"]
        check(d["groupGone"] and d["devs"] == 0 and not d["errors"], "everything is disposed (%s)" % d)

    # 2. states, unknowns, edits
    if res.get("err2"):
        check(False, "states and edits ran (%s)" % res["err2"][:1500])
    else:
        s = res["states"]
        check(s["s0"] == {"v": 3, "f": 1, "gem": 0.1}, "a chunk's tile is read (%s)" % s["s0"])
        check(s["s1"] == {"v": 5, "gem": 0.5, "chunkV": 5, "chunkGem": 0.5}, "a newer hdev_state is taken and written back into the chunk (%s)" % s["s1"])
        check(s["s2"] == {"v": 5, "gem": 0.5}, "an older one is ignored (%s)" % s["s2"])
        check(s["s3"] == {"v": 5, "gem": 0.55}, "one of the same version is taken (%s)" % s["s3"])
        check(s["s4"] == {"v": 5, "gem": 0.55, "chunkV": 5}, "a payload older than the live state never undoes it (%s)" % s["s4"])
        u = res["unknown"]
        check(not u["bogus"] and u["wrongBlock"] == "cocoon" and not u["onStone"] and u["frameKept"] == "frame" and u["frameV"] == 5,
              "unknown kinds are ignored, and a tile that is not its block's (%s)" % u)
        b = res["broken"]
        check(b["builtBefore"] and b["forgotten"] and b["freed"], "a broken block forgets its device and frees its visuals (%s)" % b)
        check(res["placed"] == {"kind": "organ", "v": 2, "f": 3}, "a device placed by an edit comes with its tile (%s)" % res["placed"])
        check(res["metaFacing"] == 2, "a tile with no facing takes the block's (%s)" % res["metaFacing"])
        check(res["goneByState"], "a state with no tile forgets the device")
        lo = res["lod"]
        check(lo == {"near": True, "hidden": True, "freed": True, "again": True, "cut": True},
              "far devices are hidden past their kind's far radius, then freed past its free radius, built again when near; the F6 "
              "cutaway hides them (%s)" % lo)
        bl = res["belts"]
        check(bl["n0"] == 4 and bl["n1"] == 3, "a chunk's belts are one tread, read again when one is broken (%s)" % bl)
        check(bl["moved"] > 1.0 and abs(bl["stopped"]) < 0.01, "the tread runs at the belts' pace with power and stops without it (%s)" % bl)
        check(bl["gullet"] == 1 and bl["gulletBuilt"], "the gullet is drawn (%s)" % bl)
        gi = res["intake"]
        check(gi["shapes"] == [[True, 1, 0, True], [True, 0, 0, True]], "a thing swallowed lets go of shapes of its own, never of those a "
              "weapon, a round or an android's part shares with every other, whose model record is not copied (%s)" % gi["shapes"])
        check(sorted(gi["mats"]) == ["bone", "chitin"] and gi["glow"] == 0, "the belts' intake is bone and chitin in two draws - no flesh, no throat, no glow (%s)" % gi["mats"])
        check(gi["size"] < 1e-5 and gi["stirred"] == 0 and gi["shut"] < 0.02 and gi["reach"] <= 0.5 and gi["reachOpen"] <= 0.5,
              "... nothing on it pulses or changes size; shut and still for ten seconds with nothing coming, inside its block shut and open (%s)" % gi)
        check(gi["beside"] == gi["shut"] and gi["open"] >= 0.24 and gi["openAt"] is not None and gi["openAt"] >= 0.55,
              "... what lies beside it opens nothing; a thing riding in finds it open before it is at the rim (%.3f m wide of its middle, at %s m)" % (gi["open"], gi["openAt"]))
        dr = gi["drop"]
        check(dr["twice"] == 0 and dr["n"] > 10 and dr["low"] < -0.3 and dr["off"] is not None and dr["off"] < 0.15 and dr["gap"] >= 0.24 and not dr["left"] and gi["again"],
              "... and what the server took goes on over the rim and down through the open blades, once, and it shuts as it was (%s, then %s)" % (dr, gi["after"]))
        check(not res["errors2"], "... all without an error (%s)" % res["errors2"][:3])

    # 2b. sound
    if res.get("err2b"):
        check(False, "the sounds ran (%s)" % res["err2b"][:1500])
    else:
        so = res["sound"]
        check(so["voices"] == 3 and so["gain"] > 0, "the organ sounds a chord of one voice per singer (%s voices, gain %s)" % (so["voices"], so["gain"]))
        check(so["brokenGain"] == 0, "... and falls silent when it is broken (gain %s)" % so["brokenGain"])
        check(so["sounding"] == so["nearest"] and len(so["sounding"]) == 3, "only the nearest three devices sound (%s of %s)" % (so["sounding"], so["nearest"]))
        check(so["shots"]["burst"] > 10 and so["shots"]["tone"] > 1 and so["shots"]["creak"] == 0 and 1 <= so["creaks"] <= 3,
              "the gland's slow pulse, the wheel's ratchet and the cocoon's creak play (%s, %s creaks)" % (so["shots"], so["creaks"]))
        check(so["stoppedAll"] and so["leftAfterWalk"] == 0, "walking away stops and lets go of every node (%s)" % so)
        check(so["backAgain"] > 0 and so["leftAfterDispose"] == 0 and not so["errors"], "... they sound again on return, and disposing stops them all (%s)" % so)

    # 2c. the blocks under the models
    if res.get("err2c"):
        check(False, "the blocks under the models ran (%s)" % res["err2c"][:1500])
    else:
        ba = res["bare"]
        kinds = {k for k in res["kinds"]["list"]} if res.get("kinds") else set()
        check(ba["flagged"] == sorted(["hdev_" + k for k in kinds - set(ba["v1"])] + ["hollow_socket"]) and len(ba["v1"]) == 14,
              "the registry marks the factory's anchors and the socket as bare, none of v1's (%d marked)" % len(ba["flagged"]))
        check(ba["stub"] == [], "a placeholder never hides its block (%s)" % ba["stub"])
        both = ["hdev_tally", "hollow_socket"]
        check(ba["real"] == [[both, ["0,0", "1,0", "2,0"]], [[], ["0,0", "1,0", "2,0"]]],
              "once a model of its kind stands the world leaves the block and the sockets out, all at once, and draws them again when the models go (%s)" % ba["real"])
        check(ba["fails"]["calls"] == [] and "build no such luck" in ba["fails"]["errs"], "a model that fails leaves its block drawn (%s)" % ba["fails"])
        check(ba["failsLater"][:2] == ba["real"][:1] + [[[], ["0,0", "1,0", "2,0"]]], "... also one that fails after others stood (%s)" % ba["failsLater"])
        check(ba["tank"][:1] == [[["hollow_socket"], ["0,0", "2,0"]]], "a tank's flask stands in for the sockets of its bay (%s)" % ba["tank"])
        check(ba["dirtySocket"] == ["2,2"] and ba["dirtyCube"] == 9, "the chunks that hold one are meshed anew, for an opaque one those round them too (%s, %s)"
              % (ba["dirtySocket"], ba["dirtyCube"]))
        dr, hi = ba["drawn"], ba["hidden"]
        check(dr["cube"] == 4 and dr["socket"] > 4 and not dr["floor"] and not dr["wall"] and dr["light"] == ba["own"],
              "the mesher draws them as before when nothing stands in for them (%s)" % dr)
        check(hi["cube"] == 0 and hi["socket"] == 0 and hi["floor"] and hi["wall"] and hi["light"] > dr["light"] and hi["v1"] == dr["v1"] > 0,
              "... and leaves them out when it is told to: the floor under one, the wall beside it and the light through it are there; v1's cube as it was (%s)" % hi)

    # 2d. a stopped machine's seams, the server's clock
    if res.get("err2d"):
        check(False, "a stopped machine ran (%s)" % res["err2d"][:1500])
    else:
        so = res["stopped"]
        run, off, again = so["run"], so["off"], so["again"]
        check(min(run["tally"]) > 0.3 and all(abs(b - 0.25 * a) < 0.02 for a, b in zip(run["tally"], off["tally"])) and again["tally"] == run["tally"],
              "a stopped factory machine's seams sink to a quarter and come back with the restart (%s -> %s -> %s)" % (run["tally"], off["tally"], again["tally"]))
        check(off["loom"] == run["loom"] > 0.3 and so["step"] <= 0.25, "... v1's `on` is that someone works there: its seams as ever; no step over the light rule (%s, %s)"
              % (off["loom"], so["step"]))
        check(so["own"] and so["server"] and so["none"] and not so["errs"], "a kind's frame is given the server's clock (f.rt), its own browser's before the first snapshot (%s)" % so)

    # 3. the panel
    if res.get("err3"):
        check(False, "the panel ran (%s)" % res["err3"][:1500])
    else:
        p = res["panelFull"]
        check(p["kind"] == "hdev" and p["id"] == "hdev-panel" and p["title"] == "Harvest Frame" and p["style"],
              "the panel docks as 'hdev' (#hdev-panel, its style added once) with the device's label (%s)" % {k: p[k] for k in ("kind", "id", "title", "style")})
        check(p["name"] and p["doing"] == "Enduring it" and p["desc"] and p["gem"], "her name, what she is doing, what the device does and its state (%s)" % p["doing"])
        check(p["live"] == "Struggling against the restraints", "... what she is doing follows her snapshot (%s)" % p["live"])
        check(p["meters"] == ["Hive power", "Health", "Blood", "Fear", "Conscious", "Plasma deficit"], "meters: the hive's power, her condition, the frame's own (%s)" % p["meters"])
        check(p["own"] == "60% \u00b7 dangerous", "the frame's meter shows the deficit the server sends (vit.deficit 0.6, not the 0.4 of plasma left), "
              "warning past the Cantor's 0.55 (%s)" % p["own"])
        check(p["halt"] and p["jamDisabled"] and p["why"] and p["freeInBlock"], "actions enabled, or disabled with the reason; freeing her in her block (%s)" % p)
        check(p["fields"] == ["glow:color", "pulse:range", "veins:checkbox"], "the settings from the spec (%s)" % p["fields"])
        check(p["samePos"], "samePos matches the device's cell")
        a = res["panelActs"]
        check(a["afterHalt"] == [{"t": "hdev_act", "pos": [10, 40, 10], "a": "halt", "slot": None}], "an action is sent (%s)" % a["afterHalt"])
        check(a["armed"]["sent"] == 0 and a["armed"]["label"] == "Unclamp her?" and a["armed"]["cls"], "freeing her asks first (%s)" % a["armed"])
        check(a["freed"] == [{"t": "hdev_act", "pos": [10, 40, 10], "a": "free", "slot": 0}], "... and a second click does it (%s)" % a["freed"])
        check(a["expired"] == {"label": "Unclamp her", "sent": 0}, "... a first click forgotten after 3 s (%s)" % a["expired"])
        check(a["jamSent"] == 0, "a disabled action sends nothing")
        c = res["panelCfg"]
        msgs = c["msgs"]
        check(2 <= c["times"] <= 4 and msgs[0] == [0.55, False, "10,40,10"] and msgs[-1] == [0.85, True, "10,40,10"] and all(not m[1] for m in msgs[:-1]),
              "a dragged setting: sent at once, then at most every 160 ms, and a final one on release (%s)" % msgs)
        check(abs(float(c["dragged"]) - 0.8) < 1e-6 and c["glowAfterEcho"] == "#ff0000", "an echo never moves the value being dragged; the rest follow it (%s, %s)" %
              (c["dragged"], c["glowAfterEcho"]))
        check(c["previews"] >= 6 and c["olderIgnored"], "the device previews each change; an older state is ignored (%s)" % c)
        check(res["panelCheck"] == [{"t": "hdev_cfg", "pos": [10, 40, 10], "cfg": {"veins": True}, "final": True}], "a check is sent at once (%s)" % res["panelCheck"])
        pc = res["panelClose"]
        check(pc["emptied"], "her block goes when she is taken out (the actions stay offered)")
        check(pc["closed"] and pc["win"] is None and pc["sent"] == [{"t": "hdev_close", "pos": [10, 40, 10]}], "walking off closes it and tells the server (%s)" % pc)
        pf = res.get("panelFail") or {}
        check("failing (thirst)" in pf.get("text", "") and pf.get("junk"),
              "an occupant the vital floor eased: the panel says her body is failing, in words (%s)" % pf.get("text"))
        pe = res["panelEmpty"]
        check(pe["nobody"] and pe["why"] and pe["disabled"] and pe["settingsHidden"] and pe["meters"] == 1, "an empty spec: nobody held, the action disabled with why (%s)" % pe)
        check(pe["closedWhenGone"] and pe["sent"] == [{"t": "hdev_close", "pos": [10, 40, 10]}], "the panel closes when the device's block goes (%s)" % pe["sent"])
        check(res["panelBad"]["ok"], "a malformed spec never throws")

    # 4. the hub and the server's word on an open panel (a reconnect, an hdev_close)
    if res.get("err4"):
        check(False, "the hub ran (%s)" % res["err4"][:1500])
    else:
        hb = res["hub"]
        check(hb["asked"] == [{"t": "hdev_open", "pos": [10, 40, 10], "reopen": True}],
              "after a reconnect the open panel asks for itself again, as a reopen (the server takes it out to 9 m) (%s)" % hb["asked"])
        check(hb["keptForOther"] and hb["closed"] and hb["win"] is None and hb["told"] == [{"t": "hdev_close", "pos": [10, 40, 10]}],
              "the server's hdev_close for this device closes the panel (another device's does not) and the panel says so (%s)" % hb["told"])
        check(hb["idle"] == [] and not hb["fails2"], "with no panel open nothing is asked and nothing fails (%s %s)" % (hb["idle"], hb["fails2"]))
        check(hb["chest"] == ["window sound", "contents", "", "window sound", "contents sound"],
              "a chest's contents sent again change the open window and nothing else: closed meanwhile, it stays closed and silent (%s)" % hb["chest"])
        with open(os.path.join(ROOT, "web", "js", "game.js"), encoding="utf-8") as f:
            gjs = f.read()
        check("on('hdev_close', (m) => { if (this.hollow && this.hollow.closePanel) this.hollow.closePanel(m); });" in gjs
              and "this.hollow.rejoin()" in gjs, "game.js hands hdev_close to the hub and asks it to rejoin after a reconnect")

    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.0fs" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())

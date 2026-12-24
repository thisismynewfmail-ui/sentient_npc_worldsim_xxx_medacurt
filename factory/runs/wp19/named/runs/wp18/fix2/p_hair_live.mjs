// P-HAIR-LIVE: every female hairstyle through the game's own path (after p_loom_live.mjs), her hair's boxes in place of her head's: the Memory Loom through the browser's REAL path - entities.js (its render clock, its
// interpolation, its hold hand-over), the hub, the device manager, the stand-ins and person.js's HumanModel - a woman walks up
// to a loom already built, is put in (snapshot 10 Hz, tile push before / with / after it), sits in a mode, is released to the
// stand cell; and a quick refill. Every solid part of the loom against her head box in every drawn frame.
class Node_ {}
globalThis.Node = Node_;
class Txt extends Node_ { constructor(t) { super(); this.t = t; } get textContent() { return this.t; } remove() {} }
class El extends Node_ {
  constructor(tag) { super(); this.tagName = tag; this.childNodes = []; this.style = {}; this.className = ''; }
  appendChild(c) { this.childNodes.push(c); return c; } removeChild(c) { return c; } replaceChildren() { this.childNodes = []; } remove() {}
  set innerHTML(v) { this.childNodes = []; } get textContent() { return ''; } set textContent(v) {} setAttribute() {} addEventListener() {} }
globalThis.document = { createElement: (t) => (t === 'canvas' ? new Canvas() : new El(t)), createTextNode: (t) => new Txt(t), getElementById: () => new El('div'), querySelectorAll: () => [] };
globalThis.window = { innerWidth: 800, innerHeight: 600 };
const HUB = await import(JS + '/hollow/index.js');
const { Entities } = await import(JS + '/entities.js');
const RV = (DATA.rv || {});
const OPT = Object.assign({ heights: [1.5, 1.6, 1.67, 1.72, 1.8, 1.85, 1.92], modes: Object.keys(PO.MODES), fps: 60, seatT: 1.2, settleT: 1.5, leaveT: 1.5, race: [0, -5, 5], kicks: true, trace: false, enterT: 0.3 }, RV.opt || {});
const DIRV = [[0, -1], [1, 0], [0, 1], [-1, 0]];
function World() {
  const game = makeGame();
  game.env = { daylight: 1 }; game.settings = { gameplay: { show_names: false } };
  game.reg = Object.assign({}, reg, { clothes: {} });
  const hub = new HUB.Hollow(game); game.hollow = hub;
  const E = new Entities(game); E.labels = new El('div'); game.entities = E; game.scene.add(E.group);
  return { game, hub, E, D: hub.devices, tick: 1000 };
}
const appOf = (h, i, extra) => Object.assign({}, WOMAN, { h, seed: 900 + i * 37 }, extra || {});
function runCase(c) {
  const W = World(), { game, hub, E, D } = W, w = game.world, cam = game.camera;
  const x = 24, y = 40, z = 24, f = c.f | 0, dir = [0, 0];
  for (let dx = -3; dx <= 3; dx++) for (let dz = -3; dz <= 3; dz++) w.put(x + dx, 39, z + dz, idOf('hollow_deck'));
  const tile = (occ, v, st) => ({ type: 'hdev', kind: 'memory', dev: 'h1:memory:1', v, f, occ, pw: 1, st: Object.assign({ on: 1, img: ['town'] }, st || {}), cfg: { glow: '#5dff8a' } });
  w.put(x, y, z, idOf('hdev_memory'), f, tile([null], 1));
  for (const ch of w.chunks.values()) { hub._chunkTiles(ch); D.onChunk(ch); }
  // the camera: beside the loom, `cd` metres off
  const cd = c.cam || 3.5;
  const setCam = (d) => { cam.position.set(x + 0.5 + d * 0.8, y + 1.6, z + 0.5 - d * 0.6); cam.lookAt(x + 0.5, y + 1.3, z + 0.5); cam.updateMatrixWorld(); };
  setCam(cd);
  const faceYaw = -f * Math.PI / 2;                       // (the seat's yaw: she faces the device's front)
  // where she comes from and goes to: device frame [x, z] (real blueprints: the stand cell is (-1, 0), to her side), feet up
  const st = c.stand || [-1, 0], cy = Math.cos(faceYaw), sy = Math.sin(faceYaw), wx = cy * st[0] + sy * st[1], wz = -sy * st[0] + cy * st[1];
  dir[0] = wx; dir[1] = wz;
  const stand = [x + 0.5 + wx, y + 0.01 + (st[2] || 0), z + 0.5 + wz], seat = [x + 0.5, y + 0.5, z + 0.5];
  const dt = 1 / (c.fps || OPT.fps), PER = Math.max(1, Math.round(0.1 / dt));
  const who = new Map();                                  // id -> snapshot maker
  let frame = 0;
  const snap = () => { W.tick += 2; E.onSnapshot({ t: 'ents', tick: W.tick, list: [...who.values()].map((fn) => fn()) }); };
  const free = (id, p) => () => ({ id, type: 'npc', p: p.slice(), yaw: faceYaw + Math.PI, anim: 'idle', name: id, v: 0, speed: 0 });
  const held = (id, m, sg, sa) => () => ({ id, type: 'npc', p: seat.slice(), yaw: faceYaw, anim: 'idle', pose: 'hold', name: id, v: 0, expr: ['scared', 0.5], hold: { k: 'memory', m, sg, sa, ey: 1, at: [x, y, z], f, s: 0 } });
  const res = { worst: {}, first: null, trace: [] };
  let phase = 'before';
  const dev = () => D.devAt(x, y, z);
  const R = { deep: -9, what: '', n: 0 };
  const look1 = () => {
    game.scene.updateMatrixWorld(true);
    const d = dev(); if (!d || !d.vis) return;
    const meshes = solidsOf(D, d);
    for (const e of E.map.values()) {
      if (!e.model || !e.model.j || !e.model.group.visible) continue;
      R.deep = -9; R.what = ''; R.n = 0;
      if (phase === 'before' || (phase !== 'enter' && phase !== 'refill' && frame % 6)) continue;
      intoHair(D, e, d, meshes, R);
      const ph = phase + ':' + e.id, q = res.worst[ph] || (res.worst[ph] = { deep: -9, what: '', fr0: 0, fr06: 0, t0: null, t1: null, topY: -9 });
      if (R.deep > q.deep) { q.deep = R.deep; q.what = R.what; }
      const hp = e.model.j.head.localToWorld(new THREE.Vector3(0, 8, 0)); q.topY = Math.max(q.topY, hp.y - y);
      if (R.deep > 0) { q.fr0++; } if (R.deep > 0.6) { q.fr06++; if (q.t0 === null) q.t0 = +(CLK[0] - phT).toFixed(3); q.t1 = +(CLK[0] - phT).toFixed(3); }
      if (OPT.trace && res.trace.length < 400) res.trace.push([phase, e.id, +(CLK[0] - phT).toFixed(3), +R.deep.toFixed(2), R.what, +(hp.y - y).toFixed(3), +(hp.z - z - 0.5).toFixed(3), +d.vis.haloP.y.toFixed(3), +d.vis.haloP.z.toFixed(3), +d.vis.haloR.toFixed(3), !!e.last.hold]);
    }
  };
  let phT = 0;
  const later = [];                                        // [frame, fn]
  const run = (secs) => {
    const n = Math.max(1, Math.round(secs / dt));
    for (let i = 0; i < n; i++) {
      for (let k = later.length - 1; k >= 0; k--) if (later[k][0] <= frame) { later[k][1](); later.splice(k, 1); }
      if (frame % PER === 0) snap();
      advance(dt); cam.updateMatrixWorld();
      E.frame = E.frame || 0;
      E.update(dt, cam); hub.update(dt, cam);
      look1(); frame++;
    }
  };
  const push = (occ, v, st) => hub.onDeviceState({ pos: [x, y, z], tile: tile(occ, v, st) });
  const at = (name) => { phase = name; phT = CLK[0]; while (frame % PER) run(dt); phT = CLK[0]; };
  const race = Math.round((c.race || 0));
  // her model is built and idle at the stand cell
  E.onApps({ a: appOf(c.h, 1, c.app) });
  if (c.h2) E.onApps({ b: appOf(c.h2, 2, c.app) });
  const slung = (id) => () => ({ id, type: 'npc', p: [stand[0], stand[1] + 0.35, stand[2]], yaw: faceYaw, anim: 'idle', pose: 'hold', name: id, v: 0, hold: { k: 'sling', m: 'limp', sg: 0, sa: 0.6 } });
  who.set('a', c.slung ? slung('a') : free('a', stand));
  if (c.h2) who.set('b', free('b', [stand[0] + dir[0] * 1.2, stand[1], stand[2] + dir[1] * 1.2]));
  run(1.0);
  let ver = 2;
  // put in: the snapshot and the tile push within a few frames of each other
  at('enter');
  const pin = () => push(['a'], ver++);
  if (race <= 0) { pin(); if (race < 0) run(-race * dt); } else later.push([frame + race, pin]);
  who.set('a', held('a', 'enter', 0.6, 0));
  run(OPT.enterT);
  who.set('a', held('a', c.mode, c.sg ?? 0.5, c.sa ?? 0.2));
  run(OPT.seatT);
  at('settled');
  if (c.kick) { hub.kickAt([x, y, z], 0, c.kick); }
  run(OPT.settleT);
  if (c.kick) { hub.kickAt([x, y, z], 0, c.kick === 'jolt' ? 'tug' : 'jolt'); run(0.8); }
  // far while the loom is left / refilled
  if (c.far) { setCam(c.far); run(1.5); }
  at('leave');
  const pout = () => push([c.h2 && c.gap === 0 ? 'b' : null], ver++, c.brk ? { broken: 1 } : null);
  if (race <= 0) { pout(); if (race < 0) run(-race * dt); } else later.push([frame + race, pout]);
  who.set('a', free('a', stand));
  if (c.h2) {
    if (c.gap > 0) { run(c.gap); push(['b'], ver++); }
    who.set('a', free('a', [stand[0] + dir[0] * 1.4 + dir[1], stand[1], stand[2] + dir[1] * 1.4 + dir[0]]));
    phase = 'refill'; phT = CLK[0];
    who.set('b', held('b', 'enter', 0.6, 0));
    run(OPT.enterT);
    who.set('b', held('b', c.mode, 0.5, 0.2));
    if (c.far) { run(1.0); setCam(cd); phase = 'approach'; phT = CLK[0]; }
    run(OPT.leaveT);
  } else run(OPT.leaveT);
  for (const k in res.worst) { const q = res.worst[k]; q.deep = +q.deep.toFixed(2); q.topY = +q.topY.toFixed(3); }
  res.errs = [...D._errs.keys()].slice(0, 3).concat([...hub._errs].slice(0, 3));
  const d = dev(); res.tier = d ? d.tierN : null; res.halo = d && d.vis ? [+d.vis.haloP.y.toFixed(3), +d.vis.haloP.z.toFixed(3), +d.vis.haloR.toFixed(3)] : null;
  for (const e of [...E.map.keys()]) E.forget(e);
  hub.dispose();
  if (!OPT.trace) delete res.trace;
  return res;
}

const boxesOf = (geo) => { if (geo._bx) return geo._bx; const p = geo.attributes.position, L = []; for (let i = 0; i + 24 <= p.count; i += 24) { const b = new THREE.Box3(), t = new THREE.Vector3(); for (let k = i; k < i + 24; k++) b.expandByPoint(t.fromBufferAttribute(p, k)); L.push(b); } return (geo._bx = L); };
const _IV = new THREE.Matrix4(), _MM = new THREE.Matrix4(), _I2 = new THREE.Matrix4(), _P = new THREE.Vector3();
function intoHair(D, e, dev, solids, R) {
  const model = e.model; let top = -9;
  model.group.traverse((o) => {
    if (!o.isMesh || !o.visible || !o.geometry || !o.geometry.attributes.position) return;
    let onHead = false, onChest = false; for (let q = o; q; q = q.parent) { if (q === model.j.head) onHead = true; if (q === model.j.chest) onChest = true; }
    const nm = o.name || (o.parent && o.parent.name) || '?';
    if (!onHead && !(onChest && /hair|back_|tail|braid/.test(nm))) return;
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
    const b = o.geometry.boundingBox; _IV.copy(o.matrixWorld).invert();
    for (const s of solids) {
      if (!shown(s)) continue;
      const pos = s.geometry.attributes.position, cnt = s.isInstancedMesh ? s.count : 1;
      for (let k = 0; k < cnt; k++) {
        if (s.isInstancedMesh) { s.getMatrixAt(k, _I2); _MM.multiplyMatrices(_IV, s.matrixWorld).multiply(_I2); } else _MM.multiplyMatrices(_IV, s.matrixWorld);
        for (let v = 0; v < pos.count; v++) {
          _P.fromBufferAttribute(pos, v).applyMatrix4(_MM);
          if (Math.min(_P.x - b.min.x, b.max.x - _P.x, _P.y - b.min.y, b.max.y - _P.y, _P.z - b.min.z, b.max.z - _P.z) <= 0) continue;
          for (const c of boxesOf(o.geometry)) {
            const d = Math.min(_P.x - c.min.x, c.max.x - _P.x, _P.y - c.min.y, c.max.y - _P.y, _P.z - c.min.z, c.max.z - _P.z);
            if (d > R.deep) { R.deep = d; R.what = (s === dev.vis.halo ? 'halo' : s.material === D.S.m.bone ? 'bone' : s.material === D.S.m.chitin ? 'chitin' : 'solid') + ' in ' + nm + ' ' + [c.max.x - c.min.x, c.max.y - c.min.y, c.max.z - c.min.z].map((q) => +q.toFixed(1)).join('x'); }
          }
        }
      }
    }
  });
}
const STY = ['pixie', 'bob', 'short_waves', 'shoulder', 'layered', 'ponytail', 'braid', 'side_ponytail', 'bun_sticks', 'messy_bun', 'long_straight', 'long_waves', 'hime', 'twin_braids', 'twin_tails', 'high_ponytail', 'space_buns', 'bun', 'updo'];

out.hairLive = G(() => {
  const rows = []; let i = 0;
  for (const h of (OPT.hs || [1.5, 1.67, 1.8, 1.92])) for (const style of STY) for (const stand of [[-1, 0], [0, -1]]) {
    const r = runCase({ h, mode: ['relive', 'panic', 'despair'][i % 3], f: i % 4, race: [0, -5, 5][i % 3], stand, app: { hairstyle: { style } } }); i++;
    const W = {}; for (const k in r.worst) if (r.worst[k].deep > -9) W[k.split(':')[0]] = [r.worst[k].deep, r.worst[k].fr06, r.worst[k].what];
    rows.push([h, style, stand[0] ? 'beside' : 'before', W, r.errs]);
  }
  return rows;
});

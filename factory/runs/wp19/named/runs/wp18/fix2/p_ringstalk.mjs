// P-FILAMENT: the ten memory filaments (tether.js, still on the old fixed ring) through the browser's REAL path - entities.js (its render clock, its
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

out.rs = G(() => {
  // the drawn ring's vertices (its own geometry, scaled and placed as drawn) against the stalk's drawn vertices (base geometry within
  // 0.12 m of the stalk's centre line, above 1.3 m): nearest distance ring vertex -> stalk's centre line minus the stalk's radius there
  const PTS = RV.pts.map((p) => new THREE.Vector3(...p));
  const curve = new THREE.CatmullRomCurve3(PTS, false, 'centripetal'), C = []; for (let i = 0; i <= 400; i++) { const t = i / 400; C.push([curve.getPointAt(t), 0.065 + (0.04 - 0.065) * t]); }
  const gap = (v) => { v.halo.updateMatrix(); const P = v.halo.geometry.getAttribute('position'), q = new THREE.Vector3(); let best = 9, at = null;
    for (let i = 0; i < P.count; i++) { q.fromBufferAttribute(P, i).applyMatrix4(v.halo.matrix); for (const [c, r] of C) { const d = q.distanceTo(c) - r; if (d < best) { best = d; at = [+c.y.toFixed(2), +c.z.toFixed(2)]; } } }
    return [+(best * 1000).toFixed(0), at]; };
  const rows = [];
  for (const h of [0, 1.5, 1.6, 1.67, 1.72, 1.8, 1.85, 1.92]) {
    const W = World(), { game, hub, E, D } = W, w = game.world, cam = game.camera, x = 24, y = 40, z = 24;
    for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) w.put(x + dx, 39, z + dz, idOf('hollow_deck'));
    const tile = (o, v) => ({ type: 'hdev', kind: 'memory', dev: 'h1:memory:1', v, f: 0, occ: [o], pw: 1, st: { on: 1 }, cfg: {} });
    w.put(x, y, z, idOf('hdev_memory'), 0, tile(null, 1)); for (const ch of w.chunks.values()) { hub._chunkTiles(ch); D.onChunk(ch); }
    cam.position.set(x + 3, y + 1.6, z - 2); cam.lookAt(x + 0.5, y + 1.3, z + 0.5); cam.updateMatrixWorld(); if (h) E.onApps({ a: appOf(h, 1) });
    let frame = 0, held = false; const dt = 1 / 60;
    const rec = () => Object.assign({ id: 'a', type: 'npc', yaw: 0, anim: 'idle', name: 'a', v: 0 }, held ? { p: [x + 0.5, y + 0.5, z + 0.5], pose: 'hold', hold: { k: 'memory', m: 'relive', sg: 0.3, sa: 0.2, ey: 1, at: [x, y, z], f: 0, s: 0 } } : { p: [x - 0.5, y + 0.01, z + 0.5] });
    const run = (n, f) => { for (let i = 0; i < n; i++) { if (frame % 6 === 0) { W.tick += 2; E.onSnapshot({ t: 'ents', tick: W.tick, list: h ? [rec()] : [] }); } advance(dt); cam.updateMatrixWorld(); E.update(dt, cam); hub.update(dt, cam); frame++; if (f) f(); } };
    run(60); const v = D.devAt(x, y, z).vis, row = [h || 'empty', 'rest', gap(v)];
    if (h) { let lo = 9999, n = 0; held = true; hub.onDeviceState({ pos: [x, y, z], tile: tile('a', 2) }); run(60, () => { const g = gap(v)[0]; if (g < lo) lo = g; if (g < 0) n++; }); run(90); row.push('coming down', lo, n, 'settled', gap(v)); }
    rows.push(row); for (const k of [...E.map.keys()]) E.forget(k); hub.dispose();
  }
  return rows;
});

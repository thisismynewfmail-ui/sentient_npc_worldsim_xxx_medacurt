// Probe 6: a woman slung behind an alien (hold k 'sling') or lifted in a harrow-ship's beam (k 'beam') - holds with no
// device (no `at`). Seen from 40 m: is anyone drawing her?
const R = process.argv[2];
let NOW = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
class Node_ {} globalThis.Node = Node_;
class El extends Node_ { constructor(t) { super(); this.tagName = t; this.childNodes = []; this.style = {}; this.className = ''; }
  appendChild(c) { this.childNodes.push(c); return c; } removeChild(c) { return c; } replaceChildren() {} remove() {}
  set innerHTML(v) {} get textContent() { return ''; } set textContent(v) {} setAttribute() {} addEventListener() {} }
globalThis.document = { createElement: (t) => new El(t), createTextNode: () => new El('t'), getElementById: () => new El('div'), querySelectorAll: () => [] };
globalThis.window = { innerWidth: 800, innerHeight: 600 };
const THREE = await import(process.argv[3]);
const S = await import(R + '/js/hollow/standins.js');
const { Entities } = await import(R + '/js/entities.js');
const HUB = await import(R + '/js/hollow/index.js');
const scene = new THREE.Scene();
const game = { link: { send() {} }, world: { lightAt: () => [15, 0], get: () => 0, getMeta: () => 0 }, env: { daylight: 1 }, scene,
  settings: { gameplay: { show_names: true } }, admin: { active: false }, reg: { clothes: {} } };
const devs = new Map();
const hub = Object.create(HUB.Hollow.prototype);
Object.assign(hub, { game, _errs: new Set(), devices: { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null }, _tiles: new Map(),
  _cf: { p: new THREE.Vector3(), yaw: NaN }, _sv: new THREE.Vector3() });
hub.kindDef = () => null;
hub.standins = new S.Standins(game, hub, {});
hub.parts = [hub.standins];
game.hollow = hub;
const E = new Entities(game); E.labels = new El('div'); game.entities = E;
const cam = new THREE.PerspectiveCamera(70, 800 / 600, 0.05, 1200);
const woman = (seed) => ({ sex: 'f', age: 29, h: 1.67, fat: 0.2, build: 0, skin: '#e2b896', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed, form: 'slim' });
E.onApps({ s1: woman(5), b1: woman(6) });
let tick = 100;
const list = (x) => [
  { id: 's1', type: 'npc', p: [x, 60, -2], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'sling', m: 'limp', sg: 0, sa: 1, ey: 0 }, lead: ['a1', 4.2, 1], name: 'Sal' },
  { id: 'b1', type: 'npc', p: [x, 66, 2], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'beam', m: 'struggle', sg: 0.7, sa: 0.2, ey: 1, lift: 0.5 }, name: 'Bel' },
];
const out = {};
for (const [name, dist] of [['near', 10], ['far', 40], ['near again', 10]]) {
  cam.position.set(-dist, 62, 0); cam.lookAt(0, 61, 0);
  for (let i = 0; i < 90; i++) {
    if (i % 6 === 0) { tick += 2; E.onSnapshot({ t: 'ents', tick, list: list(0.5) }); }
    NOW += 1 / 60; cam.updateMatrixWorld(); E.update(1 / 60, cam); hub.update(1 / 60, cam);
  }
  const s = E.map.get('s1'), b = E.map.get('b1');
  out[name] = { sling: { modelVisible: !!(s.model && s.model.group.visible), crowd: !!s._crowd }, beam: { modelVisible: !!(b.model && b.model.group.visible), crowd: !!b._crowd },
    crowdFigures: hub.standins.figs.size };
}
console.log(JSON.stringify(out, null, 1));

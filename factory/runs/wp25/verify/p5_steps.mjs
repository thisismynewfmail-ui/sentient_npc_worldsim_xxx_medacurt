// WP-25 verifier probe 5: which build steps of a real plan's network go over the 3 ms a frame (each HiveNet method timed),
// the same plan built three times (the first cold, the last warm).
const ROOT = process.argv[2];
const fs = await import('node:fs');
const THREE = await import(ROOT + '/three_plain.mjs');
globalThis.window = globalThis.window || { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
const { Hollow } = await import(ROOT + '/js/hollow/index.js');
const { makeChunkMaterials } = await import(ROOT + '/js/world.js');
const DATA = JSON.parse(fs.readFileSync(new URL(ROOT + '/data.json'), 'utf8'));
const env = { clock: { t: 1000, scale: 1, paused: false }, clockAt: performance.now() };
const makeGame = () => ({ scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600),
  world: { chunks: new Map(), listeners: [], materials: makeChunkMaterials(null), get() { return 0; }, getMeta() { return 0; }, getTile() { return null; }, chunk() { return null; }, lightAt() { return [0, 12]; } },
  reg: { blocks: DATA.blocks }, tex: { index: new Map() }, env, entities: { map: new Map(), kick() { return true; } }, admin: { camOn: false, camera: null, cutAt() { return Infinity; } },
  ui: { find: () => null, notify() {} }, player: { pos: [0, 0, 0] }, link: { send() {} }, audio: null, hives: [], on() { return () => {}; } });
const J = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const out = [];
for (let rep = 0; rep < 3; rep++) {
  const game = makeGame(), hub = new Hollow(game); game.hollow = hub;
  hub.onMsg(J.plan);
  const C = hub.conduits, P = hub.decks.plan(J.plan.hive);
  C._dt = 1 / 60;
  C._nets({ x: (P.ext[0] + P.ext[2]) / 2, y: 50, z: (P.ext[1] + P.ext[3]) / 2 });
  const net = C.nets.get(P.id), proto = Object.getPrototypeOf(net);
  const T = {};
  // time each step and attribute it to the method that ran in it
  let cur = null;
  for (const k of ['_piece', '_shaft', '_ends', '_webs', '_tank', '_plaques', '_finishDeck', '_finish']) {
    const f = proto[k]; if (!net.hasOwnProperty(k)) net[k] = function (...a) { cur = k; return f.apply(this, a); };
  }
  const fc = proto._clamps; net._clamps = function* (...a) { cur = '_clamps'; yield* fc.apply(this, a); };
  const steps = [];
  while (net.step) { cur = '?'; const t0 = performance.now(); if (net.step.next().done) net.step = null; steps.push([cur, performance.now() - t0]); }
  const by = {};
  for (const [k, ms] of steps) { const b = by[k] || (by[k] = { n: 0, over3: 0, max: 0, sum: 0 }); b.n++; b.sum += ms; if (ms > 3) b.over3++; if (ms > b.max) b.max = ms; }
  for (const b of Object.values(by)) { b.max = +b.max.toFixed(1); b.sum = +b.sum.toFixed(1); }
  out.push({ rep, steps: steps.length, over3: steps.filter((s) => s[1] > 3).length, max: +Math.max(...steps.map((s) => s[1])).toFixed(1), by });
  hub.dispose();
}
console.log(JSON.stringify(out, null, 1));


const ROOTDIR = process.argv[2];
const fs = await import('node:fs');
const THREE = await import(ROOTDIR + '/three_plain.mjs');
const JS = ROOTDIR + '/js';
// (the hub's parts that touch the page find a little of one: nothing they draw is read here)
globalThis.window = globalThis.window || { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
const { Hollow } = await import(JS + '/hollow/index.js');
const DK = await import(JS + '/hollow/decks.js');
const CD = await import(JS + '/hollow/conduits.js');
const { makeChunkMaterials } = await import(JS + '/world.js');
const { Entities } = await import(JS + '/entities.js');
const { MapWindow } = await import(JS + '/map.js');
const DATA = JSON.parse(fs.readFileSync(new URL(ROOTDIR + '/data.json'), 'utf8'));
const reg = { blocks: DATA.blocks };
const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
const out = {};
const G = (fn) => { try { return fn(); } catch (e) { return { err: String(e.stack || e).slice(0, 1500) }; } };
const H = 128, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
// ---- a stand-in world (chunks by 'cx,cz': ids, meta, tiles, light), with the chunk materials' shared uniforms
function makeWorld() {
  const chunks = new Map();
  const w = { chunks, listeners: [], materials: makeChunkMaterials(null),
    ensure(x, z) { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {}, light: new Uint8Array(16 * 16 * H).fill(0x0c) }); return chunks.get(k); },
    chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
    get(x, y, z) { if (y < 0) return 1; if (y >= H) return 0; const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt(x, y, z) { return [0, 12]; },
    put(x, y, z, id, meta = 0, tile = null) { const c = w.ensure(x, z), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; else delete c.tiles[String(i)]; return c; },
  };
  return w;
}
const sent = [];
const env = { clock: { t: 1000, scale: 1, paused: false }, clockAt: performance.now() };
function makeGame() {
  const tex = { index: new Map([['hollow_flesh', 31], ['hollow_vein', 32], ['hollow_lamp', 33], ['hollow_conduit', 34], ['hollow_resin', 35], ['hollow_glass', 36], ['hollow_bars', 37]]) };
  return { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world: makeWorld(), reg, tex, env,
    entities: { map: new Map(), kick() { return true; } }, admin: { camOn: false, camera: null, cutAt() { return Infinity; } },
    ui: { find: () => null, notify() {} }, player: { pos: [20, 76, 25], dead: false, yaw: 0 }, link: { send(m) { sent.push(m); } }, audio: null, hives: [],
    on() { return () => {}; } };
}
// ---- the synthetic plan: ext [0, 0, 80, 80], the surface at 100, decks at 86 / 75 / 64 (feet) - the generator's shape
const SURF = 100;
function planMsg(extra = {}) {
  return Object.assign({ t: 'hollow', kind: 'plan', hive: 'hs', gen: 2, rot: 0, ext: [0, 0, 80, 80], surf: SURF,
    decks: [{ id: 1, y0: 86, y1: 96 }, { id: 2, y0: 75, y1: 84 }, { id: 3, y0: 64, y1: 73 }],
    wells: [{ id: 'column', box: [35, 64, 35, 44, 96, 44], decks: [1, 2, 3] }, { id: 'light', box: [10, 95, 60, 11, 99, 61], decks: [1] }],
    portals: [{ id: 'stair12', box: [60, 75, 10, 66, 89, 20], a: 1, b: 2 }, { id: 'ramp', box: [70, 87, 60, 76, 104, 66], a: 0, b: 1 }],
    halls: [
      { id: 'hall1', name: 'The Breath Hall', deck: 1, kind: 'hall', box: [5, 86, 5, 30, 92, 30] },
      { id: 'c1', name: 'C1', deck: 1, kind: 'corridor', box: [31, 86, 15, 40, 88, 17] },
      { id: 'hall2', name: 'The Sanguine Hall', deck: 2, kind: 'hall', box: [5, 75, 5, 30, 81, 30] },
      { id: 'c2', name: 'C2', deck: 2, kind: 'corridor', box: [31, 75, 15, 40, 77, 17] },
      { id: 'c2s', name: 'C2S', deck: 2, kind: 'corridor', box: [55, 75, 14, 59, 77, 16] },
      { id: 'landing2', name: 'The Second Landing', deck: 2, kind: 'landing', box: [30, 75, 30, 49, 84, 49] },
      { id: 'hall3', name: 'The Coil Hall', deck: 3, kind: 'hall', box: [5, 64, 5, 30, 70, 30] },
      { id: 'c3', name: 'C3', deck: 3, kind: 'corridor', box: [31, 64, 15, 40, 66, 17] },
      { id: 'stair12', name: 'The West Stair', deck: 1, kind: 'stair', box: [60, 75, 10, 66, 89, 20] },
      { id: 'column_core', name: 'The Vital Column', deck: 3, kind: 'shaft', box: [35, 64, 35, 44, 96, 44] },
      { id: 'grow_alc', name: 'Grow Alc', deck: 2, kind: 'alcove', box: [24, 75, 59, 26, 78, 61] }],
    runs: [
      { id: 'spine', type: 'trachea', deck: 1, decks: [1, 2, 3], r: 0.45, pts: [[55.5, 93.5, 30.5], [45.5, 93.5, 30.5], [40.5, 93.5, 39.5], [40.5, 82.5, 39.5], [40.5, 71.5, 39.5]] },
      { id: 'br2', type: 'trachea', deck: 2, decks: [2], r: 0.45, pts: [[20.5, 80.5, 10.5], [40.5, 80.5, 10.5], [40.5, 80.5, 39.5]] },
      { id: 'ganglion', type: 'nerve', deck: 2, decks: [1, 2, 3], r: 0.15, pts: [[10.5, 81.5, 40.5], [36.5, 81.5, 40.5], [36.5, 92.5, 40.5], [36.5, 70.5, 40.5]] },
      { id: 'haem', type: 'haem', deck: 2, decks: [2], r: 0.2, pts: [[10.5, 82.5, 20.5], [30.5, 82.5, 20.5], [38.5, 82.5, 38.5]] },
      { id: 'line_shaft', type: 'shaft', deck: 3, decks: [1, 2, 3], r: 0.25, pts: [[10.5, 70.5, 50.5], [37.5, 70.5, 50.5], [37.5, 92.5, 50.5]] },
      { id: 'sap', type: 'sap', deck: 3, decks: [1, 2, 3], r: 0.2, pts: [[5.5, 71.5, 60.5], [36.5, 71.5, 44.5], [36.5, 93.5, 44.5]] },
      { id: 'heat', type: 'heat', deck: 3, decks: [1, 2, 3], r: 0.3, pts: [[60.5, 71.5, 40.5], [44.5, 71.5, 40.5], [44.5, 93.5, 40.5]] },
      { id: 'speaking', type: 'speak', deck: 2, decks: [2], r: 0.15, pts: [[50.5, 82.5, 60.5], [44.5, 82.5, 44.5]] },
      { id: 'optic_v', type: 'optic', deck: 1, decks: [1], r: 0.1, pts: [[20.5, 91.5, 50.5], [36.5, 91.5, 44.5]] },
      { id: 'conduit', type: 'power', deck: 3, decks: [3], r: 0.2, pts: [[70.5, 71.5, 30.5], [44.5, 71.5, 36.5]] },
      { id: 'water', type: 'water', deck: 3, decks: [3], r: 0.3, pts: [[5.5, 71.5, 70.5], [35.5, 71.5, 44.5]] }],
    stations: [{ dev: 'hs:throatway:1', run: 'spine', s: 0 }, { dev: 'hs:throatway:2', run: 'spine', s: 40.6 }, { dev: 'hs:throatway:3', run: 'br2', s: 0 }],
    tanks: [{ id: 'tank:cistern', kind: 'cistern', deck: 3, box: [6, 64, 40, 7, 66, 41] }, { id: 'tank:haem', kind: 'haem', deck: 2, box: [6, 75, 40, 7, 77, 41] }],
    buds: [{ id: 'grow:frame:1', a: [25, 75, 60], f: 1, deck: 2, kinds: ['frame'], gr: 0 }, { id: 'grow:berth:1', a: [25, 86, 60], f: 0, deck: 1, kinds: ['berth'], gr: 0 }] }, extra);
}
const tileFor = (kind) => ({ type: 'hdev', kind, dev: 'hs:' + kind + ':1', v: 1, f: 0, occ: [], pw: 0.9, st: {}, cfg: { glow: '#5dff8a' } });
const game = makeGame(), w = game.world;
// floors and devices: a berth on deck 1, a frame on deck 2, a loom on deck 3, an organ in the column on deck 3, a maw on the
// surface, a berth far away (no plan)
const DEVS = { d1: ['berth', 20, 86, 20], d2: ['frame', 20, 75, 20], d3: ['loom', 20, 64, 20], col: ['organ', 39, 64, 39], surf: ['maw', 20, SURF, 50], far: ['berth', 300, 50, 300] };
for (const [kind, x, y, z] of Object.values(DEVS)) {
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) w.put(x + dx, y - 1, z + dz, idOf('hollow_deck'));
  w.put(x, y, z, idOf('hdev_' + kind), 0, tileFor(kind));
}
// deck 2's floor and a wall across it with a gap at its east end (the pending move walks round it)
for (let x = 2; x <= 32; x++) for (let z = 2; z <= 32; z++) if (!(x >= 19 && x <= 21 && z >= 19 && z <= 21)) w.put(x, 74, z, idOf('stone'));
for (let x = 2; x <= 17; x++) for (let y = 75; y <= 77; y++) w.put(x, y, 24, idOf('stone'));
const hub = new Hollow(game);
game.hollow = hub;
const D = hub.devices, DECKS = hub.decks, C = hub.conduits;
for (const c of w.chunks.values()) D.onChunk(c);
const cam = game.camera;
const at = (x, y, z) => { cam.position.set(x, y, z); cam.lookAt(x + 1, y, z + 1); cam.updateMatrixWorld(); };
const frames = (n, dt = 1 / 30, each) => { for (let i = 0; i < n; i++) { env.clock.t += dt; env.clockAt = performance.now(); hub.update(dt, cam); if (each) each(i); } };
const devOf = (k) => { const v = DEVS[k]; return D.devAt(v[1], v[2], v[3]); };
const seeAll = () => Object.fromEntries(Object.keys(DEVS).map((k) => { const d = devOf(k); return [k, d ? d.see : null]; }));

// ---------------------------------------------------------------- 1. deck culling
out.cull = G(() => {
  const r = {};
  at(20, 76.6, 25); frames(4);
  r.noPlan = seeAll();
  hub.onMsg(planMsg());
  r.planKept = !!DECKS.plan('hs');
  at(20, 76.6, 25); frames(4);
  r.deck2 = seeAll(); r.cam2 = { deck: DECKS.deck, see: [...DECKS.see] };
  r.batches2 = [0, 1, 2, 3].map((d) => DECKS.deckSeen(d)).concat([DECKS.deckSeen(-1)]);
  at(46, 76.6, 40); frames(4);                                        // (the deck-2 landing, beside the column)
  r.landing = seeAll(); r.wells = DECKS.cur ? DECKS.cur.wells.map((x) => x.id + ':' + x.seen) : null;
  at(63, 76.6, 15); frames(4);                                        // (in the stair run between decks 1 and 2)
  r.portal = seeAll(); r.camP = { deck: DECKS.deck, see: [...DECKS.see] };
  at(20, SURF + 1.6, 50); frames(4);
  r.surface = seeAll();
  at(20, 76.6, 25); frames(2);
  game.admin.camOn = true; game.admin.camera = cam; frames(4);
  r.overseer = seeAll();
  game.admin.camOn = false; frames(4);
  r.after = seeAll();
  // people: hub.hides, and entities.js drawing and animating nobody on a hidden deck (the overseer's cutaway has its say)
  r.hides = { d1: hub.hides(21, 86, 21), d2: hub.hides(21, 75, 21), d3: hub.hides(21, 64, 21), surf: hub.hides(21, SURF, 21), outside: hub.hides(300, 50, 300), col3: hub.hides(39.5, 64, 39.5) };
  const E = Object.create(Entities.prototype);
  E.game = game; E.speech = new Map(); E.rt = undefined;
  const mk = (pos) => ({ id: 'n1', snaps: [{ t: 0, s: { type: 'npc' } }], obj: new THREE.Group(), model: null, last: { type: 'npc' } });
  const step = (e, pos) => { E._modelFor = () => {}; E._place = () => ({ pos: pos.slice(), yaw: 0, s: { type: 'npc' }, jump: false }); return E._step(e, 1 / 30, 1 / 30, 1, 0, cam.position); };
  const e1 = mk();
  step(e1, [21, 86, 21]); r.ent1 = { visible: e1.obj.visible, hid: !!e1._deckHid };
  step(e1, [21, 75, 21]); r.ent2 = { visible: e1.obj.visible, hid: !!e1._deckHid };
  step(e1, [21, 86, 21]); game.admin.camOn = true; game.admin.camera = cam; frames(2); e1.obj.visible = false;   // (the cutaway hid her)
  step(e1, [21, 86, 21]); r.entAdmin = { visible: e1.obj.visible, hid: !!e1._deckHid };
  game.admin.camOn = false;
  return r;
});

// ---------------------------------------------------------------- 2. conduits, capsules, sparks
out.conduits = G(() => {
  const r = {};
  C.buildNow();
  const net = C.nets.get('hs');
  r.built = !!(net && net.built); r.buildErr = net && net.err ? String(net.err) : null;
  r.draws = net.deckG.map((g) => g.children.filter((o) => o.isMesh && !o.isInstancedMesh && ['cart', 'flesh', 'chitin', 'core'].includes(o.name)).length);
  r.names = net.deckG.map((g) => g.children.map((o) => o.name || (o.isInstancedMesh ? 'inst' : '?')).join(','));
  r.runs = net.runs.map((x) => x.id + ':' + x.pieces.map((p) => p.deck).join('/'));
  r.shafts = net.shafts.length;
  // the deck groups shown with the decks (camera on deck 2 away from the column: deck 2 only)
  at(20, 76.6, 25); frames(3);
  r.vis2 = net.deckG.map((g) => g.visible);
  at(46, 76.6, 40); frames(3);
  r.visLanding = net.deckG.map((g) => g.visible);
  // a capsule: spine station 1 -> station 3 (on the branch), 10 s
  const st = DECKS.plan('hs').stations;
  hub.onFx({ kind: 'hollow_capsule', id: 'trip1', from: st[0].dev, to: st[2].dev, dur: 10, cargo: 'goods', nid: 'n7', pos: [55.5, 94, 30.5] });
  const cap = C.caps.find((c) => c.id === 'trip1');
  r.capMade = !!cap; r.riding = hub.riding('n7');
  if (cap) {
    const v = new THREE.Vector3(), t0 = cap.t0;
    let mono = true, prev = -1, maxStep = 0;
    for (let i = 0; i <= 200; i++) { const s = CD.capPos(cap, t0 + i * cap.dur / 200, v); if (s < prev - 1e-9) mono = false; if (prev >= 0) maxStep = Math.max(maxStep, s - prev); prev = s; }
    const sEnd = CD.capPos(cap, t0 + cap.dur, v), end = v.clone(), sStart = CD.capPos(cap, t0, v), start = v.clone();
    const B = net.byRun.get('br2'), b0 = new THREE.Vector3(), a0 = new THREE.Vector3();
    CD.pathAt(B.D, 0, b0); CD.pathAt(net.byRun.get('spine').D, 0, a0);
    r.cap = { mono, len: +cap.path.len.toFixed(3), sEnd: +sEnd.toFixed(3), sStart, endToStation: +end.distanceTo(b0).toFixed(3), startToStation: +start.distanceTo(a0).toFixed(3),
      dur: cap.dur, maxStep: +maxStep.toFixed(3), velEnds: [+(CD.ease(0.01) - CD.ease(0)).toFixed(6), +(CD.ease(1) - CD.ease(0.99)).toFixed(6)] };
    // drawn while in transit (the car and its bulge), seen on its deck
    frames(30);
    r.capDrawn = C.capMesh ? C.capMesh.car.count : -1;
    // a reroute (from null) at half way: on from where it is now
    const here = new THREE.Vector3(); CD.capPos(cap, C.time, here);
    hub.onFx({ kind: 'hollow_capsule', id: 'trip1', from: null, to: st[1].dev, dur: 8, cargo: 'goods', nid: 'n7' });
    const now2 = new THREE.Vector3(); CD.capPos(cap, C.time, now2);
    r.reroute = { jump: +here.distanceTo(now2).toFixed(3), dur: cap.dur };
    frames(Math.ceil(9.5 * 30));
    r.ridingAfter = hub.riding('n7'); r.capsLeft = C.caps.length;
  }
  // the trip's clamp: 1 s -> 4 s, 100 s -> 25 s; junk never makes one
  hub.onFx({ kind: 'hollow_capsule', id: 'short', from: st[0].dev, to: st[1].dev, dur: 1 }); hub.onFx({ kind: 'hollow_capsule', id: 'long', from: st[0].dev, to: st[1].dev, dur: 100 });
  r.clamp = C.caps.filter((c) => c.id === 'short' || c.id === 'long').map((c) => c.dur);
  const n0 = C.caps.length;
  for (const junk of [{ kind: 'hollow_capsule', id: 'j1', from: 'nope', to: st[1].dev, dur: 5 }, { kind: 'hollow_capsule', id: 'j2', from: st[0].dev, to: st[1].dev, dur: 'x' },
    { kind: 'hollow_capsule', id: 'j3', from: st[0].dev, to: 7, dur: 5 }, { kind: 'hollow_capsule', from: st[0].dev, to: st[1].dev, dur: NaN }, { kind: 'hollow_capsule' }]) hub.onFx(junk);
  r.junkCaps = C.caps.length - n0;
  // sparks: however fast they come, at most 32 a deck (the Hollow busy on every deck, and a flood forced in)
  for (let i = 0; i < 12; i++) game.entities.map.set('a' + i, { id: 'a' + i, pos: [10 + i, [86, 75, 64][i % 3], 40], last: { type: 'alien', tend: { k: 'berth', j: 'tend', at: [20, 86, 20] } } });
  let maxSp = 0, anySp = 0;
  at(36, 76.6, 41);
  frames(240, 1 / 30, () => { net.spark.acc += 6; for (let d = 1; d < 4; d++) { const M = net.sparkMesh[d]; if (M) { maxSp = Math.max(maxSp, M.count); anySp += M.count; } } });
  r.sparks = { max: maxSp, any: anySp };
  for (let i = 0; i < 12; i++) game.entities.map.delete('a' + i);
  return r;
});

// ---------------------------------------------------------------- 3. tanks, buds, levels
out.tanks = G(() => {
  const r = {}, net = C.nets.get('hs');
  const tk = (k) => net.tanks.find((t) => t.t.kind === k);
  frames(10);
  r.unknown = [+tk('cistern').level.toFixed(3), +tk('haem').level.toFixed(3)];
  hub.onMsg({ t: 'hollow', kind: 'levels', hive: 'hs', pw: [1, 0.2, 1], band: [0, 0, 0], tq: 0.6, sap: 0.5, water: 0.2, pneuma: 0.4, haem: 0.9, gel: 0.3, serum: 0.1, resin: 0.4 });
  let maxStep = 0, prev = tk('cistern').level, mono = true;
  frames(30 * 20, 1 / 30, () => { const l = tk('cistern').level; maxStep = Math.max(maxStep, Math.abs(l - prev)); prev = l; });
  r.after = [+tk('cistern').level.toFixed(3), +tk('haem').level.toFixed(3)];
  r.uLevel = +tk('haem').dv.uLevel.toFixed(3);
  hub.onMsg({ t: 'hollow', kind: 'levels', hive: 'hs', water: 0.8 });
  prev = tk('cistern').level;
  frames(30 * 12, 1 / 30, () => { const l = tk('cistern').level; if (l < prev - 1e-9) mono = false; maxStep = Math.max(maxStep, Math.abs(l - prev)); prev = l; });
  r.rise = { level: +tk('cistern').level.toFixed(3), mono, maxStep: +maxStep.toFixed(7) };
  // junk levels change nothing
  for (const j of [{ t: 'hollow', kind: 'levels', hive: 'hs', water: 'x', pw: ['a', null, NaN] }, { t: 'hollow', kind: 'levels' }, { t: 'hollow', kind: 'levels', hive: 'hs', water: Infinity }]) hub.onMsg(j);
  frames(10);
  r.junk = +tk('cistern').level.toFixed(3);
  // the shafts turn with the line's torque (0.6 here)
  const s0 = net.shafts[0];
  r.shaftTurns = s0 ? +s0.ang.toFixed(3) : null;
  return r;
});
out.buds = G(() => {
  const r = {}, net = C.nets.get('hs');
  at(24, 76.6, 52); frames(5);
  const b = net.buds.get('grow:frame:1'), M = net.budMesh[2], m4 = new THREE.Matrix4();
  const scaleOf = () => { M.burl.getMatrixAt(b.slot, m4); return new THREE.Vector3().setFromMatrixColumn(m4, 0).length(); };
  const glowOf = () => M.glow.instanceColor.array[b.slot * 3];
  r.dormant = +scaleOf().toFixed(4);
  hub.onMsg({ t: 'hollow', kind: 'bud', hive: 'hs', id: 'grow:frame:1', gr: 0.5 });
  frames(30 * 5);
  r.half = +scaleOf().toFixed(4); r.crackHalf = b.crack;
  let maxGlowStep = 0, prev = glowOf();
  hub.onMsg({ t: 'hollow', kind: 'bud', hive: 'hs', id: 'grow:frame:1', gr: 0.97 });
  frames(30 * 5, 1 / 30, () => { const g = glowOf(); maxGlowStep = Math.max(maxGlowStep, Math.abs(g - prev)); prev = g; });
  r.full = +scaleOf().toFixed(4); r.crack = +b.crack.toFixed(3); r.glow = +glowOf().toFixed(3);
  // the grown device's anchor appears in the cell: the bud goes (its instances scaled to nothing, its glow eased out)
  w.put(25, 75, 60, idOf('hdev_frame'), 0, tileFor('frame'));
  frames(30 * 6, 1 / 30, () => { const g = glowOf(); maxGlowStep = Math.max(maxGlowStep, Math.abs(g - prev)); prev = g; });
  r.gone = { flag: b.gone, scale: +scaleOf().toFixed(5), glow: +glowOf().toFixed(4) };
  r.maxGlowStep = +maxGlowStep.toFixed(4);
  // junk bud messages: nothing thrown, nothing changed
  for (const j of [{ t: 'hollow', kind: 'bud', hive: 'hs', id: 'nope', gr: 0.5 }, { t: 'hollow', kind: 'bud', hive: 'hs', id: 'grow:berth:1', gr: 'x' }, { t: 'hollow', kind: 'bud' }]) hub.onMsg(j);
  r.otherGr = net.buds.get('grow:berth:1') ? net.buds.get('grow:berth:1').gr : null;
  return r;
});

// ---------------------------------------------------------------- 4. pending moves walking their legs
out.moves = G(() => {
  const r = {};
  at(10, 76.6, 10); frames(3);
  const t0 = env.clock.t + 0.05;
  hub.onMsg({ t: 'hollow', kind: 'moves', hive: 'hs', list: [{ nid: 'n9', lk: 'a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:165:0:7', legs: [{ from: [8.5, 75, 12.5], to: [8.5, 75, 30.5], deck: 2, t0, t1: t0 + 20 }] }, { nid: 'bad', legs: [{ from: 'x' }] }] });
  frames(3);
  const wk = C.walkers.get('n9');
  r.made = !!wk; r.junkWalker = C.walkers.has('bad');
  if (wk) {
    r.pathLen = +wk.path.len.toFixed(2); r.straight = 18;
    // every point of her path on the floor, clear of the wall (z 24, x 2..17)
    const P = wk.path; let clear = true;
    for (let i = 0; i + 1 < P.n; i++) for (let k = 0; k <= 10; k++) {
      const x = P.pts[i * 3] + (P.pts[i * 3 + 3] - P.pts[i * 3]) * k / 10, z = P.pts[i * 3 + 2] + (P.pts[i * 3 + 5] - P.pts[i * 3 + 2]) * k / 10;
      if (w.get(Math.floor(x), 75, Math.floor(z)) !== 0) clear = false;
    }
    r.clear = clear;
    frames(30 * 10);
    const e = wk.F.world.elements;
    const mid = new THREE.Vector3(); CD.pathAt(wk.path, wk.path.len * ((env.clock.t - t0) / 20), mid);
    r.half = { toPath: +Math.hypot(e[12] - mid.x, e[13] - mid.y, e[14] - mid.z).toFixed(3), drawn: C.walkCrowd ? C.walkCrowd.mesh.count : 0, block: wk.b };
    // the camera on deck 1: her deck hidden, her figure let go
    at(20, 87.6, 25); frames(3);
    r.hiddenBlock = wk.b;
    at(10, 76.6, 10); frames(3);
    r.backBlock = wk.b;
    frames(30 * 11);
    r.after = { walkers: C.walkers.size };
  }
  return r;
});

// ---------------------------------------------------------------- 5. the living hall, the shared surfaces, picking
out.live = G(() => {
  const r = {}, sh = w.materials.shared;
  // (the camera far away first: off; then near: on, eased)
  at(900, 80, 900); frames(90);
  r.off = +sh.uHiveLive.value.w.toFixed(3);
  at(20, 76.6, 25);
  let maxStep = 0, prev = [sh.uHiveLive.value.x, sh.uHiveLive.value.y, sh.uHiveLive.value.z, sh.uHiveLive.value.w, sh.uHivePw.value.x, sh.uHivePw.value.y, sh.uHivePw.value.z];
  D.sig.breath = 0; D.sig.beat = 0;
  frames(120, 1 / 30, (i) => {
    if (i === 40) hub.onMsg({ t: 'hollow', kind: 'levels', hive: 'hs', pw: [0.2, 1, 0.9] });
    const v = [sh.uHiveLive.value.x, sh.uHiveLive.value.y, sh.uHiveLive.value.z, sh.uHiveLive.value.w, sh.uHivePw.value.x, sh.uHivePw.value.y, sh.uHivePw.value.z];
    for (let k = 0; k < v.length; k++) maxStep = Math.max(maxStep, Math.abs(v[k] - prev[k]));
    prev = v;
  });
  r.on = +sh.uHiveLive.value.w.toFixed(3); r.box = [...sh.uHiveBox.value.toArray()]; r.y = [...sh.uHiveY.value.toArray()];
  r.pw = [...sh.uHivePw.value.toArray()].map((v) => +v.toFixed(3)); r.maxStep = +maxStep.toFixed(4);
  r.layers = [...sh.uLive.value];
  const frag = w.materials.opaque.fragmentShader;
  r.frag = ['uniform vec4 uHiveBox', 'uniform vec4 uHiveLive', 'uniform int uLive[8]', 'uHivePw'].every((s) => frag.includes(s));
  // the breath and the beat: a beat sends a front out along the veins (each deck's vein uniforms; uInner at most 0.2 a frame)
  const net = C.nets.get('hs');
  let fr = -1e9, fi = 0, maxInner = 0, maxI = 0, pI = net.coreDv[2].uI, pIn = net.coreDv[2].uInner;
  frames(60, 1 / 30, (i) => {
    D.sig.beat = (i % 30) < 6 ? 1 : 0; D.sig.breath = 0.5 + 0.5 * Math.sin(i / 10);
    const dv = net.coreDv[2];
    maxInner = Math.max(maxInner, Math.abs(dv.uInner - pIn)); maxI = Math.max(maxI, Math.abs(dv.uI - pI)); pIn = dv.uInner; pI = dv.uI;
    if (dv.uInner > fi) fi = dv.uInner; if (dv.uFront > fr) fr = dv.uFront;
  });
  r.front = { maxFront: +fr.toFixed(2), peak: +fi.toFixed(2), maxInnerStep: +maxInner.toFixed(3), maxIStep: +maxI.toFixed(3) };
  D.sig.beat = 0; D.sig.breath = 0;
  // the shared grade and the cheap level: only through the steppers (0.05 a frame)
  const U = D.U;
  let maxS = 0, pS = U.uSheen.value, minS = 1;
  D._frameRate = () => {};                                             // (the manager's own frame-time watch held: the test sets lodScale)
  D.lodScale = 0.6;
  frames(30 * 5, 1 / 30, () => { maxS = Math.max(maxS, Math.abs(U.uSheen.value - pS)); pS = U.uSheen.value; minS = Math.min(minS, U.uSheen.value); });
  r.sheenLow = { min: +minS.toFixed(3), now: +U.uSheen.value.toFixed(3) };
  D.lodScale = 1;
  frames(30 * 7, 1 / 30, () => { maxS = Math.max(maxS, Math.abs(U.uSheen.value - pS)); pS = U.uSheen.value; });
  r.sheenBack = +U.uSheen.value.toFixed(3); r.maxSheenStep = +maxS.toFixed(3);
  U.uTone.value = NaN; frames(2); r.tone = +U.uTone.value.toFixed(3);
  // picking: the hub forwards to the device manager
  let asked = null;
  const real = D.pickDevice;
  D.pickDevice = (ray, max) => { asked = max; return { pos: [1, 2, 3], kind: 'frame', dist: 2 }; };
  const hit = hub.pickDevice({ origin: new THREE.Vector3(), direction: new THREE.Vector3(1, 0, 0) });
  D.pickDevice = real;
  r.pick = { max: asked, pos: hit && hit.pos };
  r.pickNull = hub.pickDevice(null);
  return r;
});

// ---------------------------------------------------------------- 6. the map's per-deck layer
out.map = G(() => {
  const r = {}, P = DECKS.plan('hs');
  r.layers = [0, 1, 2, 3].map((d) => { const L = DK.deckLayer(P, d); return { halls: L.halls.map((h) => h.id), passages: L.passages.length, stairs: L.stairs.map((s) => s.id + '>' + s.to), wells: L.wells.map((x) => x.id), shafts: L.shafts.map((x) => x.id), plaques: L.plaques.length }; });
  r.junctions = DK.junctions(P).map((j) => j.room + '@' + j.deck + (j.other >= 0 ? '>' + j.other : '') + ':' + j.dir.join(','));
  r.markerY = [DK.markerY(P, 1), DK.markerY(P, 2), DK.markerY(P, 3), DK.markerY(P, 0)];
  // the map window's own drawing, on a recording canvas (no page): a visited hive in view, deck 2 chosen
  const calls = { fillRect: 0, strokeRect: 0, arc: 0, text: [] };
  const g = new Proxy({}, { get: (t, k) => {
    if (k === 'createRadialGradient') return () => ({ addColorStop() {} });
    if (k === 'measureText') return (s) => ({ width: String(s).length * 6 });
    if (k === 'fillText') return (s) => { calls.text.push(String(s)); };
    if (k in calls && typeof calls[k] === 'number') return () => { calls[k]++; };
    return typeof t[k] === 'function' || t[k] === undefined ? (t[k] !== undefined ? t[k] : () => {}) : t[k];
  }, set: (t, k, v) => { t[k] = v; return true; } });
  const btn = () => ({ cls: new Set(), classList: { toggle(c, on) { if (on) this._s.add(c); else this._s.delete(c); }, add(c) { this._s.add(c); }, _s: new Set() } });
  const M = Object.create(MapWindow.prototype);
  Object.assign(M, { game: Object.assign(game, { hives: [{ id: 'hs', name: 'Hive', x: 40, z: 40, visited: true }] }), scale: 1.5, cx: 40, cz: 40, creative: false, deckSel: 2, places: [],
    deckEl: btn(), deckBtns: [btn(), btn(), btn(), btn()], canvas: { clientWidth: 800, clientHeight: 600, getBoundingClientRect: () => ({ left: 0, top: 0, width: 800, height: 600 }) } });
  const toX = (x) => 400 + (x - M.cx) * M.scale, toY = (z) => 300 + (z - M.cz) * M.scale;
  M._drawDecks(g, toX, toY, 800, 600);
  r.draw = { hive: M._deckP ? M._deckP.id : null, fills: calls.fillRect, strokes: calls.strokeRect, arcs: calls.arc, title: calls.text.filter((s) => s.includes('deck')), stairText: calls.text.filter((s) => s.includes(' to ')),
    on: M.deckBtns.map((b) => b.classList._s.has('on')), hidden: M.deckEl.classList._s.has('hidden') };
  // not visited: no layer (it is your map)
  M.game.hives = [{ id: 'hs', name: 'Hive', x: 40, z: 40, visited: false }];
  M._drawDecks(g, toX, toY, 800, 600);
  r.unvisited = M._deckP ? M._deckP.id : null;
  M.game.hives = [{ id: 'hs', name: 'Hive', x: 40, z: 40, visited: true }];
  M._drawDecks(g, toX, toY, 800, 600);
  // a right-click inside the hive with deck 2 shown: the marker on deck 2, its height sent
  sent.length = 0; game.marker = null; M.onMarker = () => {}; M._markerTouched = false;
  M._rightClick({ clientX: 400 + 5 * 1.5, clientY: 300 + 5 * 1.5 });
  r.marker = { sent: sent.find((m) => m.t === 'map_marker') || null, kept: game.marker };
  r.markerDeck = M._markerDeck(game.marker).deck;
  // outside the hive: no height
  game.marker = null; sent.length = 0; M.cx = 300; M.cz = 300;
  M._rightClick({ clientX: 400, clientY: 300 });
  r.markerOut = sent.find((m) => m.t === 'map_marker') || null;
  return r;
});

// ---------------------------------------------------------------- 7. junk plans
out.junk = G(() => {
  const r = {};
  const bad = [null, 7, 'x', { kind: 'plan' }, { kind: 'plan', hive: 'j', ext: 'x', surf: 1 }, { kind: 'plan', hive: 'j', gen: 1, ext: [0, 0, 1, 1], surf: 1 },
    { kind: 'plan', hive: 'j2', ext: [0, 0, 10, 10], surf: NaN }];
  r.rejected = bad.map((m) => DK.cleanPlan(m) === null);
  const big = planMsg({ hive: 'j3', halls: Array.from({ length: 5000 }, (_, i) => ({ id: 'h' + i, deck: 2, kind: 'hall', box: [0, 75, 0, 1, 76, 1] })),
    runs: [{ id: 'r', type: 'haem', pts: [[0, 0, 0], ['a', 1, 2], [NaN, 0, 0], [1, 1, 1]] }, { id: 'r2', type: 'zzz', pts: 'x' }], decks: [{ id: 9, y0: 1, y1: 2 }, { id: 2, y0: 'x' }, { id: 1, y0: 90, y1: 80 }],
    wells: [{ id: 'w', box: [1, 2, 3] }], buds: [{ id: 'b', a: [1, 'x', 3] }, { id: 'b2', a: [1, 2, 3], gr: 9 }], stations: [{ dev: 5 }, { dev: 'd', run: 'r', s: -3 }] });
  const P = DK.cleanPlan(big);
  r.bounded = P ? { halls: P.halls.length, runs: P.runs.map((x) => x.id + ':' + x.pts.length), decks: P.decks.map((d) => [d.id, d.y0, d.y1]), wells: P.wells.length, buds: P.buds.map((b) => b.gr), stations: P.stations.map((s) => s.s) } : null;
  hub.onMsg(big);
  frames(3);
  for (const m of [{ t: 'hollow', kind: 'moves' }, { t: 'hollow', kind: 'moves', hive: 'hs', list: 'x' }, { t: 'hollow', kind: 'plan', hive: 5 }]) hub.onMsg(m);
  frames(3);
  r.errs = [...hub._errs].concat(C.errors);
  r.nan = [...w.materials.shared.uHiveLive.value.toArray()].concat([...w.materials.shared.uHivePw.value.toArray()]).some((v) => !Number.isFinite(v));
  return r;
});
// a heap check on the culling's frame: the decks' update, visible and hides make nothing
const v8 = await import('node:v8');
out.heap = G(() => {
  const devs = [...D.devs.values()], nd = devs.length;
  at(20, 76.6, 25);
  const round = () => { DECKS.update(cam); for (let k = 0; k < nd; k++) DECKS.visible(devs[k]); DECKS.hides(21, 86, 21); DECKS.hides(21, 75, 21); DECKS.deckSeen(2); };
  for (let i = 0; i < 30000; i++) round();
  // the young generation's growth over a block of rounds with no scavenge in it (a block a scavenge cut into is read again)
  const young = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
  let best = Infinity;
  for (let tries = 0; tries < 12; tries++) {
    if (globalThis.gc) gc();
    const a = young();
    for (let i = 0; i < 2000; i++) round();
    const b = young();
    if (b >= a) best = Math.min(best, (b - a) / 2000);
  }
  return { perCall: Number.isFinite(best) ? +best.toFixed(3) : null };
});
// and on the living hall's frame: the network built, the levels known, sparks running, a capsule in flight and (second) a
// pending move walking - its update makes nothing either
const youngPer = (round) => {
  const young = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
  for (let i = 0; i < 20000; i++) round();
  let best = Infinity;
  for (let tries = 0; tries < 12; tries++) {
    if (globalThis.gc) gc();
    const a = young();
    for (let i = 0; i < 2000; i++) round();
    const b = young();
    if (b >= a) best = Math.min(best, (b - a) / 2000);
  }
  return Number.isFinite(best) ? +best.toFixed(3) : null;
};
out.heapLive = G(() => {
  at(20, 76.6, 25);
  hub.onMsg({ t: 'hollow', kind: 'moves', hive: 'hs', list: [] });
  frames(3);
  C.buildNow();
  const st = DECKS.plan('hs').stations;
  hub.onFx({ kind: 'hollow_capsule', id: 'heapcap', from: st[0].dev, to: st[1].dev, dur: 25, cargo: 'goods', nid: 'n77' });
  const round = () => C.update(1e-4, cam);
  const r = { caps: C.caps.length };
  r.noMoves = youngPer(round);
  const t0 = env.clock.t;
  hub.onMsg({ t: 'hollow', kind: 'moves', hive: 'hs', list: [{ nid: 'n78', lk: null, legs: [{ from: [8.5, 75, 12.5], to: [8.5, 75, 30.5], deck: 2, t0: t0 - 1, t1: t0 + 1e6 }] }] });
  r.moves = youngPer(round);
  r.walkers = C.walkers.size; r.capsAfter = C.caps.length;
  hub.onMsg({ t: 'hollow', kind: 'moves', hive: 'hs', list: [] });
  frames(2);
  return r;
});
out.errsFinal = [...hub._errs];
console.log(JSON.stringify(out));

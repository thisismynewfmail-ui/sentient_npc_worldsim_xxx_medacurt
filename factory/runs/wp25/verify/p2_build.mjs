// WP-25 verifier probe 2: the living hall on REAL plans - build steps' cost, triangles and draws a deck, plaques (and their
// translation lines), the trachea graph: every station pair and the goods capsule's own pair (spine_dN -> fold), Dijkstra's cost,
// the column's devices in the column well.
const ROOT = process.argv[2];
const fs = await import('node:fs');
const THREE = await import(ROOT + '/three_plain.mjs');
globalThis.window = globalThis.window || { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
const { Hollow } = await import(ROOT + '/js/hollow/index.js');
const DK = await import(ROOT + '/js/hollow/decks.js');
const CD = await import(ROOT + '/js/hollow/conduits.js');
const { makeChunkMaterials } = await import(ROOT + '/js/world.js');
const DATA = JSON.parse(fs.readFileSync(new URL(ROOT + '/data.json'), 'utf8'));
const reg = { blocks: DATA.blocks };
const env = { clock: { t: 1000, scale: 1, paused: false }, clockAt: performance.now() };
function makeGame() {
  const w = { chunks: new Map(), listeners: [], materials: makeChunkMaterials(null), get() { return 0; }, getMeta() { return 0; }, getTile() { return null; }, chunk() { return null; }, lightAt() { return [0, 12]; } };
  const tex = { index: new Map([['hollow_flesh', 31], ['hollow_vein', 32], ['hollow_lamp', 33], ['hollow_conduit', 34], ['hollow_resin', 35], ['hollow_glass', 36], ['hollow_bars', 37]]) };
  return { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world: w, reg, tex, env,
    entities: { map: new Map(), kick() { return true; } }, admin: { camOn: false, camera: null, cutAt() { return Infinity; } },
    ui: { find: () => null, notify() {} }, player: { pos: [0, 0, 0], dead: false, yaw: 0 }, link: { send() {} }, audio: null, hives: [], on() { return () => {}; } };
}
const now = () => performance.now();
const out = {};
for (const f of process.argv.slice(3)) {
  const J = JSON.parse(fs.readFileSync(f, 'utf8'));
  const game = makeGame(), hub = new Hollow(game); game.hollow = hub;
  const C = hub.conduits, DECKS = hub.decks;
  hub.onMsg(J.plan);
  const P = DECKS.plan(J.plan.hive);
  const r = {};
  // build in steps, each timed (the frame's budget is 3 ms; a step always runs)
  const { Conduits } = CD;
  const cam = game.camera; cam.position.set((P.ext[0] + P.ext[2]) / 2, P.byDeck[2].y0 + 1.6, (P.ext[1] + P.ext[3]) / 2);
  // make the net as _nets would, then time each step
  C._dt = 1 / 60;
  C._nets(cam.position);                     // (makes it and runs its first budget)
  const net = C.nets.get(P.id);
  const steps = []; let frames = 1;
  const tAll0 = now();
  while (net.step) { const t0 = now(); if (net.step.next().done) net.step = null; steps.push(now() - t0); }
  r.buildMsTotal = +(now() - tAll0).toFixed(1);
  steps.sort((a, b) => b - a);
  r.steps = steps.length; r.stepMax = steps.slice(0, 6).map((v) => +v.toFixed(1)); r.stepsOver3ms = steps.filter((v) => v > 3).length; r.stepsOver10ms = steps.filter((v) => v > 10).length;
  r.err = net.err ? String(net.err) : null; r.built = net.built; r.cerrs = C.errors;
  // triangles and draws a deck
  r.decks = net.deckG.map((g) => { let tri = 0, draws = 0, inst = 0; const names = []; g.children.forEach((o) => { if (!o.geometry) return; const ix = o.geometry.index; const n = ix ? ix.count / 3 : o.geometry.attributes.position.count / 3; if (o.isInstancedMesh) { inst++; tri += n * o.count; } else { draws++; tri += n; } names.push(o.name); }); return { draws, inst, tri: Math.round(tri), names: names.join(',') }; });
  // plaques
  const J2 = DK.junctions(P);
  r.plaques = J2.length; r.labelRowsCap = 4096 / 32; r.plaquesWithoutLine = Math.max(0, J2.length - 128);
  r.plaqueNames = [...new Set(J2.map((j) => j.name + (j.other >= 0 ? ' - ' + DK.DECK_NAMES[j.other] : '')))].slice(0, 400);
  // trachea graph: stations
  const st = P.stations;
  r.stations = st.map((s) => s.dev + '@' + s.run + ':' + s.s.toFixed(1));
  const names = Object.fromEntries((J.stations || []).map((s) => [s.dev, s.name]));
  const pairs = [];
  for (const a of st) for (const b of st) if (a !== b) { const t0 = now(); const p = CD.tripPath(net, a.dev, b.dev); pairs.push({ from: names[a.dev] || a.dev, to: names[b.dev] || b.dev, ok: !!p, len: p ? +p.len.toFixed(1) : null, ms: +(now() - t0).toFixed(2) }); }
  r.pairsNull = pairs.filter((p) => !p.ok).map((p) => p.from + '->' + p.to);
  r.goodsPairs = pairs.filter((p) => /^spine_d\d$/.test(p.from) && p.to === 'fold');
  r.dijkstraMsMax = Math.max(...pairs.map((p) => p.ms));
  const G = net.graph; r.graphNodes = G ? G.n : null;
  // the column's devices in the column well
  const colKinds = ['lung', 'inmost', 'palate', 'galley', 'organ', 'heart'];
  r.wellOf = (J.devices || []).filter((d) => colKinds.includes(d.kind)).map((d) => { const dev = { pos: d.a }; return d.kind + '@d' + d.deck + ':' + DECKS.deckOf(dev) + ':' + DECKS.wellOf(dev); });
  // a capsule along the goods pair, drawn: the car's size vs a seated adult (the Throatway car R 0.85, 2.3 m)
  const sp = (J.stations || []).find((s) => s.name === 'spine_d3'), fo = (J.stations || []).find((s) => s.name === 'fold');
  if (sp && fo) { hub.onFx({ kind: 'hollow_capsule', id: 'g1', from: sp.dev, to: fo.dev, dur: 20, cargo: 'goods', nid: null }); r.goodsCapsuleMade = C.caps.some((c) => c.id === 'g1'); }
  out[f.split('/').pop()] = r;
  hub.dispose();
}
console.log(JSON.stringify(out, null, 1));

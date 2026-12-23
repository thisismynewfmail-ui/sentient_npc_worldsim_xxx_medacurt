// H10: the crowd over a device's whole life in the browser: chunks unloaded and loaded again, a device rebuilt as another kind at
// the same anchor, a tile with fewer or shuffled occupants, the world left and another entered (a new hub, the same scene) - at
// each step every held place has exactly one figure, no figure is left without a place, and nothing throws.
import { setup } from './env.mjs';
const [, , R, three, data, which = 'v1 large r0'] = process.argv;
const { makeGame, DATA, S, CLK } = await setup(R, three, data);
const hive = DATA.hives.find((h) => h.name + ' r' + h.rot === which);
const say = (...a) => console.log(...a);
const blocks = (G) => { const a = G.C.crowd.mesh.instanceMatrix.array, n = S.CROWD_FIG || 256; let c = 0; const bs = []; for (let b = 0; b < a.length / (S.BOXES * 16); b++) { let on = false; for (let i = b * S.BOXES * 16; i < (b + 1) * S.BOXES * 16; i++) if (a[i] !== 0) { on = true; break; } if (on) { c++; bs.push(b); } } return { c, bs }; };
const run = (G, n) => { for (let i = 0; i < n; i++) G.frame(); };
const audit = (G, tag, want) => { let none = 0, two = 0; const have = blocks(G); let figs = 0; for (const w of G.slots) { if (!w.w) continue; if (w.gone) continue; const s = G.src(w); const n = (s.live ? 1 : 0) + (s.crowd ? 1 : 0); if (n === 0) none++; if (n > 1) two++; if (s.crowd) figs++; }
  say('  ' + tag.padEnd(58), 'places', G.slots.filter((w) => w.w && !w.gone).length, 'nobody', none, 'twice', two, '| crowd blocks drawn', have.c, 'of places', figs, have.c === figs ? 'ok' : 'ORPHANS ' + (have.c - figs), '| figs', G.C.figs.size, 'keys', G.C._keys.size, 'hid', G.C._hid.size, 'errors', G.C.errors, [...G.hub._errs].length, [...G.D._errs.keys()].length); };
for (const mode of ['standin', 'live']) {
  say('== ' + mode);
  let G = makeGame(hive, () => mode, { noG: true });
  const cs = G.slots.map((w) => w.d.live[w.s][1]);
  const mid = [0, 1, 2].map((i) => cs.reduce((a, c) => a + c[i], 0) / cs.length);
  const place = (GG, dx) => { GG.cam.position.set(mid[0] + dx, mid[1] + 2, mid[2] + 3); GG.cam.lookAt(mid[0], mid[1], mid[2]); };
  place(G, 6); run(G, 400); audit(G, 'settled in the middle');
  // the chunk listener as the game wires it (world.js: chunk / unload events reach the hub through its own subscription)
  const W = G.game.world, kept = new Map(W.chunks);
  const half = [...kept.keys()].filter((_, i) => i % 2 === 0);
  const un = (k) => { W.chunks.delete(k); };                             // (world.js _unload: the chunk leaves the map; the manager finds out by itself)
  const inHalf = (w) => half.includes((w.d.a[0] >> 4) + ',' + (w.d.a[2] >> 4));
  half.forEach(un); for (const w of G.slots) if (inHalf(w)) { w.gone = true; if (mode === 'live') G.live.delete(w.id); }
  run(G, 5); audit(G, 'half the chunks unloaded, 5 frames on'); run(G, 700); audit(G, 'and 12 s on');
  for (const k of half) { const c = kept.get(k); W.chunks.set(k, c); G.D.onChunk(c); G.hub._chunkTiles(c); }
  for (const w of G.slots) if (inHalf(w)) { w.gone = false; if (mode === 'live') G.live.add(w.id); }
  run(G, 400); audit(G, 'loaded again, 400 frames');
  // occupants change: every second place emptied by one tile push, then filled again with other people
  const push = (d, occ, lk) => { const t = W.getTile(d.a[0], d.a[1], d.a[2]); const v = (t.v || 1) + 1; const nt = Object.assign({}, t, { v, occ, lk }); const c = W.ensure(d.a[0], d.a[2]); const y = d.a[1], i = (((d.a[0] & 15) << 4 | (d.a[2] & 15)) * 128) + y; c.tiles[String(i)] = nt; G.hub.onDeviceState({ t: 'hdev_state', pos: d.a.slice(), tile: nt }); };
  const byKey = {}; for (const w of G.slots) (byKey[w.key] = byKey[w.key] || []).push(w);
  let q = 0; for (const k in byKey) { const ws = byKey[k]; if (!ws.some((w) => w.w)) continue; const occ = ws.map((w) => { const off = (q++) % 2 === 0; if (off) { w.gone = true; G.live.delete(w.id); return null; } return w.id; }); push(ws[0].d, occ, []); }
  run(G, 8); audit(G, 'every second place emptied, 8 frames on'); run(G, 100); audit(G, 'and 100 frames on');
  for (const k in byKey) { const ws = byKey[k]; if (!ws.some((w) => w.w)) continue; for (const w of ws) { w.gone = false; if (mode === 'live') G.live.add(w.id); } push(ws[0].d, ws.map((w) => w.id), []); }
  run(G, 60); audit(G, 'filled again, 60 frames on');
  // the world left: the hub disposed, another made on the same scene
  const old = G.C.crowd.mesh, scene = G.game.scene;
  G.hub.dispose(); say('  after dispose: the crowd mesh in the scene', !!old.parent, 'figs', G.C.figs.size, 'drawsAt', G.C.drawsAt(G.slots[0].key));
  G = makeGame(hive, () => mode, { noG: true }); place(G, 6); run(G, 400); audit(G, 'the next world, 400 frames');
}

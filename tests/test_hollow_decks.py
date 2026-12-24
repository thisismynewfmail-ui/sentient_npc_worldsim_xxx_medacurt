"""The decks of the Hollow's v2 hives in the browser (WP-25; CLIENT 3.7, 3.9, 11.1 #6 and #13; integration P-1/P-2;
audit A5, 2 #5, 2 #10) run in Node.js on the browser's own code - the real hub (hollow/index.js) with its device manager,
deck culling and living hall, on a synthetic plan of three decks (a column, a stair run, a ramp, halls and passages,
runs of every drawn type, stations, tanks, growth slots) in a stand-in world:

  * deck culling (11.1 #6): nothing culled without a plan or under the overseer camera; from a deck the other decks'
    devices and batches are hidden and its own shown; the column's devices seen from a landing (the well); a stair run
    shows both its decks; the surface shows only the surface; a device of no planned hive never hidden; people on a hidden
    deck hidden through hub.hides - entities.js draws and animates nobody there, and gives the overseer's cutaway its say;
  * the plan read leniently: junk plans, levels, buds, moves and capsules never throw and draw nothing wrong;
  * conduits (11.1 #13): every deck's sheaths and veins in at most 4 draws (plus the instancers, the shafts, the tanks);
    a capsule's place monotone along its path and arriving at its station at `dur` (clamped 4..25 s), a reroute moving
    it on from where it is, its rider hidden while it rides; sparks never more than 32 a deck however fast they come;
  * the swallow (decisions.md: the tube's own cartilage swelling round the car as it passes), on a recorded real plan, by
    the triangles drawn: every vertex of the car under the swell all along the server's goods trips and through the joins,
    the swell's ends inside the tube, what grips the tube opening with it, no jump from frame to frame or at a reroute; a
    branch laid along another run's line ends where it comes to it (one tube, and no trip that doubles back);
  * tanks follow the levels message (eased, at most 0.08 a second, unknown until named); a bud thickens with its gr, a
    matte ridged knot wider than tall, lights along its ridges near the end, and crumbles and sinks once its cell holds a
    device's anchor;
  * pending moves (audit 2 #5): a woman of the moves message walks her leg as a crowd figure - along the deck's floor
    around a wall, at the server's clock - and is let go when the leg ends;
  * the living hall's uniforms (world.js) written within the light rule (0.02 a frame); the shared grade and the cheap
    level only through bmat's steppers (0.05 a frame); the hub's picking forwards to the device manager;
  * the per-deck map layer (audit 2 #10): deckLayer per deck, the map drawing the chosen deck of a visited hive, a marker
    set on a deck carrying the deck's height, the marker saying its deck; the doorway plaques' junctions;
  * the words: the new files pass the word scans (tests/test_hollow.py, tests/test_hollow_lines.py) and never say "caul".

    python tests/test_hollow_decks.py                (< 4 s; Node.js, else a skip line)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
from hollowstand import NODE_PACE   # noqa: E402
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


RUN_JS = r"""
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
const H = 192, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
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
      // (a second branch ending on the very point of the Spine br2 ends on - as the generator ends the Intake's and the
      // Works' branches: each must join the Spine, not only the other)
      { id: 'br2b', type: 'trachea', deck: 2, decks: [2], r: 0.45, pts: [[20.5, 80.5, 34.5], [30.5, 80.5, 39.5], [40.5, 80.5, 39.5]] },
      { id: 'ganglion', type: 'nerve', deck: 2, decks: [1, 2, 3], r: 0.15, pts: [[10.5, 81.5, 40.5], [36.5, 81.5, 40.5], [36.5, 92.5, 40.5], [36.5, 70.5, 40.5]] },
      { id: 'haem', type: 'haem', deck: 2, decks: [2], r: 0.2, pts: [[10.5, 82.5, 20.5], [30.5, 82.5, 20.5], [38.5, 82.5, 38.5]] },
      { id: 'line_shaft', type: 'shaft', deck: 3, decks: [1, 2, 3], r: 0.25, pts: [[10.5, 70.5, 50.5], [37.5, 70.5, 50.5], [37.5, 92.5, 50.5]] },
      { id: 'sap', type: 'sap', deck: 3, decks: [1, 2, 3], r: 0.2, pts: [[5.5, 71.5, 60.5], [36.5, 71.5, 44.5], [36.5, 93.5, 44.5]] },
      { id: 'heat', type: 'heat', deck: 3, decks: [1, 2, 3], r: 0.3, pts: [[60.5, 71.5, 40.5], [44.5, 71.5, 40.5], [44.5, 93.5, 40.5]] },
      { id: 'speaking', type: 'speak', deck: 2, decks: [2], r: 0.15, pts: [[50.5, 82.5, 60.5], [44.5, 82.5, 44.5]] },
      { id: 'optic_v', type: 'optic', deck: 1, decks: [1], r: 0.1, pts: [[20.5, 91.5, 50.5], [36.5, 91.5, 44.5]] },
      { id: 'conduit', type: 'power', deck: 3, decks: [3], r: 0.2, pts: [[70.5, 71.5, 30.5], [44.5, 71.5, 36.5]] },
      { id: 'water', type: 'water', deck: 3, decks: [3], r: 0.3, pts: [[5.5, 71.5, 70.5], [35.5, 71.5, 44.5]] }],
    stations: [{ dev: 'hs:throatway:1', run: 'spine', s: 0 }, { dev: 'hs:throatway:2', run: 'spine', s: 40.6 }, { dev: 'hs:throatway:3', run: 'br2', s: 0 },
      { dev: 'hs:throatway:4', run: 'br2b', s: 0 }],
    tanks: [{ id: 'tank:cistern', kind: 'cistern', deck: 3, box: [6, 64, 40, 7, 66, 41] }, { id: 'tank:haem', kind: 'haem', deck: 2, box: [6, 75, 40, 7, 77, 41] }],
    buds: [{ id: 'grow:frame:1', a: [25, 75, 60], f: 1, deck: 2, kinds: ['frame'], gr: 0 }, { id: 'grow:berth:1', a: [25, 86, 60], f: 0, deck: 1, kinds: ['berth'], gr: 0 }] }, extra);
}
// ---- a real plan, recorded: hive_gen2.build_hive2(77, 'transport', 'medium') + HollowManager.plan_msg at (2000, 72, 3000),
// rot 0 - its decks, stair runs, wells, trachea runs, the rooms those run through and its stations as the server sends them
// (the two hub branches are laid down the Spine's own line to one point of it, the second along the first's; the light-shaft
// and the spire shaft run from deck 1's ceiling to the surface, the column ends 3 cells under it). Its Drover's Ring:
// anchor [2000, 58, 3013], hub (its model's origin) under the light-shaft at (2000.5, 3020.5); its Spark Gallery: anchor
// [1996, 58, 2980], the spire's foot (its origin) at (1998.5, 2982.5)
const REAL = {"hive":"rt","kind":"plan","gen":2,"rot":0,"ext":[1942,2949,2057,3051],"surf":72,"decks":[{"id":1,"y0":58,"y1":68},{"id":2,"y0":47,"y1":56},{"id":3,"y0":36,"y1":45}],
  "portals":[{"id":"ramp","box":[2014,59,3000,2025,76,3008],"a":0,"b":1},{"id":"masks_stair","box":[2008,58,2974,2014,76,2987],"a":0,"b":1},{"id":"stair_d1d2_w","box":[1983,47,3004,1989,61,3015],"a":1,"b":2},
    {"id":"stair_d1d2_se","box":[2028,47,3018,2034,61,3029],"a":1,"b":2},{"id":"stair_d2d3_w","box":[1983,36,3004,1989,50,3015],"a":2,"b":3},{"id":"stair_d2d3_se","box":[2028,36,3018,2034,50,3029],"a":2,"b":3}],
  "runs":[{"id":"spine","type":"trachea","deck":0,"r":0.45,"pts":[[2024.5,69.5,2994.5],[2024.5,63.5,2994.5],[2016.5,66.5,2995.5],[2010.5,66.5,2999.5],[2008.5,62.5,2999.5],[2002.83,62.5,2997.17],[2002.83,51.5,2997.17],[2002.83,40.5,2997.17]]},
    {"id":"branch_recovery","type":"trachea","deck":2,"r":0.45,"pts":[[1994.5,52.5,3032.5],[1999.5,51.5,3029.5],[1999.5,50.5,3016.5],[1999.5,55.5,3007.5],[2002.83,51.5,2997.17]]},
    {"id":"branch_hub_blood","type":"trachea","deck":1,"r":0.45,"pts":[[2013.5,64.5,3025.5],[2018.5,62.5,3012.5],[2008.5,63.5,3006.5],[2008.5,62.5,2999.5],[2002.83,62.5,2997.17]]},
    {"id":"branch_hub_works","type":"trachea","deck":1,"r":0.45,"pts":[[2023.5,64.5,3025.5],[2018.5,62.5,3012.5],[2008.5,63.5,3006.5],[2008.5,62.5,2999.5],[2002.83,62.5,2997.17]]},
    {"id":"branch_coil","type":"trachea","deck":3,"r":0.45,"pts":[[2032.5,43.5,3004.5],[2030.5,39.5,2999.5],[2016.5,39.5,2999.5],[2002.83,40.5,2997.17]]},
    {"id":"chute","type":"trachea","deck":1,"r":0.45,"pts":[[2026.5,63.5,2980.5],[2026.5,61.5,2980.5]]}],
  "halls":[
    {"id":"lock_shaft","deck":1,"kind":"shaft","box":[2024,66,2993,2025,71,2994]},{"id":"intake","deck":1,"kind":"hall","box":[2010,58,2992,2026,67,3003]},{"id":"spoke1_e","deck":1,"kind":"spoke","box":[2006,58,2998,2011,63,3001]},
    {"id":"landing_d1","deck":1,"kind":"landing","box":[1992,58,2992,2007,67,3007]},{"id":"column_core","deck":3,"kind":"shaft","box":[1995,36,2995,2004,68,3004]},{"id":"landing_d2","deck":2,"kind":"landing","box":[1992,47,2992,2007,56,3007]},
    {"id":"throat_d2","deck":2,"kind":"throat","box":[1970,47,2970,2029,53,3029]},{"id":"landing_d3","deck":3,"kind":"landing","box":[1992,36,2992,2007,45,3007]},{"id":"throat_d3","deck":3,"kind":"throat","box":[1970,36,2970,2029,42,3029]},
    {"id":"recovery","deck":2,"kind":"hall","box":[1976,47,3032,2014,54,3046]},{"id":"recovery_link","deck":2,"kind":"corridor","box":[1998,47,3027,2001,51,3032]},{"id":"spoke_d2_s","deck":2,"kind":"spoke","box":[1998,47,3006,2001,51,3027]},
    {"id":"hub","deck":1,"kind":"hall","box":[2010,58,3012,2026,67,3028]},{"id":"hub_link_n","deck":1,"kind":"corridor","box":[2016,58,3010,2020,63,3014]},{"id":"vestibule","deck":1,"kind":"hall","box":[2006,58,3002,2011,64,3011]},
    {"id":"coil_hall","deck":3,"kind":"hall","box":[2032,36,2974,2055,45,3013]},{"id":"coil_link","deck":3,"kind":"corridor","box":[2027,36,2998,2032,40,3001]},{"id":"spoke_d3_e","deck":3,"kind":"spoke","box":[2006,36,2998,2027,40,3001]},
    {"id":"atelier","deck":1,"kind":"hall","box":[2016,58,2972,2028,66,2990]}],
  "stations":[{"dev":"hv:throatway:1","run":"spine","s":0.0},{"dev":"hv:throatway:2","run":"spine","s":6.0},{"dev":"hv:throatway:3","run":"spine","s":47.42},{"dev":"hv:throatway:4","run":"spine","s":54.42},
    {"dev":"hv:throatway:5","run":"branch_recovery","s":1.35},{"dev":"hv:throatway:6","run":"branch_hub_blood","s":0.0},{"dev":"hv:throatway:7","run":"branch_hub_works","s":0.0},{"dev":"hv:throatway:8","run":"branch_coil","s":4.47}],
  "wells":[{"id":"column","box":[1995,36,2995,2004,68,3004],"decks":[1,2,3]},{"id":"light","box":[1999,67,3019,2000,71,3020],"decks":[1]},{"id":"bell","box":[1969,58,2994,1979,66,3006],"decks":[1]},
    {"id":"spire","box":[1997,67,2981,1999,71,2983],"decks":[0,1]}]};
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
/*NODE_PACE*/
const frames = (n, dt = 1 / 30, each) => { for (let i = 0; i < n; i++) { env.clock.t += dt; env.clockAt = performance.now(); hub.update(dt, cam); if (each) each(i); } };
const devOf = (k) => { const v = DEVS[k]; return D.devAt(v[1], v[2], v[3]); };
const seeAll = () => Object.fromEntries(Object.keys(DEVS).map((k) => { const d = devOf(k); return [k, d ? d.see : null]; }));

// ---- what is drawn, as triangles in the world (nine numbers each): of every visible mesh under root that pick takes, its
// drawn range, an instancer's every instance
function trisOf(root, pick) {
  const T = [], v = new THREE.Vector3(), m4 = new THREE.Matrix4();
  root.updateMatrixWorld(true);
  root.traverseVisible((o) => {
    if (!o.isMesh || !pick(o)) return;
    const g = o.geometry, pos = g.attributes.position, ix = g.index, i1 = Math.min(ix ? ix.count : pos.count, g.drawRange.start + g.drawRange.count);
    for (let k = 0; k < (o.isInstancedMesh ? o.count : 1); k++) {
      if (o.isInstancedMesh) { o.getMatrixAt(k, m4); m4.premultiply(o.matrixWorld); } else m4.copy(o.matrixWorld);
      for (let i = g.drawRange.start; i < i1; i++) { v.fromBufferAttribute(pos, ix ? ix.getX(i) : i).applyMatrix4(m4); T.push(v.x, v.y, v.z); }
    }
  });
  return T;
}
// how far along a ray (from o, unit direction d) a triangle (at i in T) lies, or -1
function rayTri(ox, oy, oz, dx, dy, dz, T, i) {
  const e1x = T[i + 3] - T[i], e1y = T[i + 4] - T[i + 1], e1z = T[i + 5] - T[i + 2], e2x = T[i + 6] - T[i], e2y = T[i + 7] - T[i + 1], e2z = T[i + 8] - T[i + 2];
  const px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz;
  if (Math.abs(det) < 1e-12) return -1;
  const tx = ox - T[i], ty = oy - T[i + 1], tz = oz - T[i + 2], u = (tx * px + ty * py + tz * pz) / det;
  if (u < -1e-6 || u > 1 + 1e-6) return -1;
  const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (dx * qx + dy * qy + dz * qz) / det;
  return v < -1e-6 || u + v > 1 + 1e-6 ? -1 : (e2x * qx + e2y * qy + e2z * qz) / det;
}
// how many of a car's points (its own frame, its axis z) show through the triangles T round it: a ray from the axis out
// through the point meets none of them beyond it. (T sorted into cells of height and angle round that axis first)
function shows(points, inv, T) {
  const NZ = 26, NA = 24, cell = Array.from({ length: NZ * NA }, () => []), L = new Float64Array(T.length), v = new THREE.Vector3(), zi = (z) => Math.floor((z + 1.3) * 10), DA = Math.PI * 2 / NA;
  for (let i = 0; i < T.length; i += 9) {
    let z0 = 9, z1 = -9, r0 = 9, a0 = 0, lo = 0, hi = 0;
    for (let k = 0; k < 9; k += 3) {
      v.set(T[i + k], T[i + k + 1], T[i + k + 2]).applyMatrix4(inv); L[i + k] = v.x; L[i + k + 1] = v.y; L[i + k + 2] = v.z;
      z0 = Math.min(z0, v.z); z1 = Math.max(z1, v.z); r0 = Math.min(r0, Math.hypot(v.x, v.y));
      let a = Math.atan2(v.y, v.x); if (!k) { a0 = lo = hi = a; } else { a = a0 + Math.atan2(Math.sin(a - a0), Math.cos(a - a0)); lo = Math.min(lo, a); hi = Math.max(hi, a); }
    }
    if (z1 < -1.25 || z0 > 1.25) continue;
    const all = r0 < 0.3 || hi - lo > 2.4, i0 = all ? 0 : Math.floor(lo / DA), i1 = all ? NA - 1 : Math.floor(hi / DA);
    for (let z = Math.max(0, zi(z0)); z <= Math.min(NZ - 1, zi(z1)); z++) for (let a = i0; a <= i1; a++) cell[z * NA + ((a % NA) + NA) % NA].push(i);
  }
  let n = 0;
  for (const [x, y, z] of points) {
    const r = Math.hypot(x, y), C0 = cell[Math.max(0, Math.min(NZ - 1, zi(z))) * NA + ((Math.floor(Math.atan2(y, x) / DA) % NA) + NA) % NA];
    if (r > 0.02 && !C0.some((i) => rayTri(0, 0, z, x / r, y / r, 0, L, i) > r - 1e-6)) n++;
  }
  return n;
}
// the ends of a skin of triangles: the points of the edges only one of its triangles has - a flat lid's (all its triangles
// round one point) not counted, so an end closed by a lid is found as an open one is
function rimsOf(T) {
  const K = (i) => Math.round(T[i] * 1000) + ',' + Math.round(T[i + 1] * 1000) + ',' + Math.round(T[i + 2] * 1000), val = new Map(), tri = [];
  for (let i = 0; i < T.length; i += 9) {
    const k = [K(i), K(i + 3), K(i + 6)];
    if (k[0] === k[1] || k[1] === k[2] || k[0] === k[2]) continue;
    tri.push([k, i]); for (const x of k) val.set(x, (val.get(x) || 0) + 1);
  }
  const E = new Map();
  for (const [k, i] of tri) {
    if (k.some((x) => val.get(x) >= 16)) continue;
    for (let a = 0; a < 3; a++) { const b = (a + 1) % 3, e = k[a] < k[b] ? k[a] + '|' + k[b] : k[b] + '|' + k[a], h = E.get(e); if (h) h.n++; else E.set(e, { n: 1, i: i + a * 3 }); }
  }
  return [...E.values()].filter((e) => e.n === 1).map((e) => [T[e.i], T[e.i + 1], T[e.i + 2]]);
}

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

// ---------------------------------------------------------------- 1b. stairs, wells and the trachea's ways, synthetic and real
// (pure Decks instances: the camera walked up and down the stair runs standing (eye 1.62, player.js EYE) and crouched
// (1.27, EYE_CROUCH); the devices of kinds that span a well seen down it from the surface; every pair of stations joined)
out.stairs = G(() => {
  const r = {};
  const D2 = new DK.Decks({ admin: { camOn: false } }, null);
  const c2 = { position: { x: 0, y: 0, z: 0 } };
  const go = (x, y, z) => { c2.position.x = x; c2.position.y = y; c2.position.z = z; D2.update(c2); return { deck: D2.deck, see: [...D2.see] }; };
  // from a hall of the lower deck into the stair run, up, out onto the upper deck's hall; then back down the same way
  const climb = (P, lo, hi, pt, xzLo, xzHi, eye) => {
    D2.cur = null; D2.deck = -1;
    const px = (pt.box[0] + pt.box[3] + 1) / 2, pz = (pt.box[2] + pt.box[5] + 1) / 2;
    go(xzLo[0], P.byDeck[lo].y0 + eye, xzLo[1]); go(px, P.byDeck[lo].y0 + eye, pz); go(px, P.byDeck[hi].y0 + eye, pz);
    const up = go(xzHi[0], P.byDeck[hi].y0 + eye, xzHi[1]);
    go(px, P.byDeck[hi].y0 + eye, pz); go(px, P.byDeck[lo].y0 + eye, pz);
    const down = go(xzLo[0], P.byDeck[lo].y0 + eye, xzLo[1]);
    return [lo + '>' + hi + '@' + eye, up.deck, up.see.join(''), down.deck, down.see.join('')];
  };
  const PS = D2.onPlan(planMsg({ hive: 'hst' })), st12 = PS.portals.find((p) => p.id === 'stair12');
  r.synClimbs = [1.62, 1.27].map((eye) => climb(PS, 2, 1, st12, [17.5, 17.5], [17.5, 17.5], eye));
  // the slab between decks 2 and 1 (y 85..86) keeps the deck the camera came from; above it deck 1, under it deck 2
  D2.cur = null; D2.deck = -1;
  r.slab = [go(17.5, 80, 17.5).deck, go(17.5, 85.5, 17.5).deck, go(17.5, 86.2, 17.5).deck, go(17.5, 85.5, 17.5).deck, go(17.5, 84.9, 17.5).deck];
  D2.forget('hst');
  const PR = D2.onPlan(REAL), far = [1960, 2960];
  // a fall from the surface past the top deck's ceiling (its cells end at 69), into the slab and out under it
  D2.cur = null; D2.deck = -1;
  r.fall = [73.62, 69.5, 68, 60].map((y) => go(2002, y, 3010).deck);
  r.realClimbs = [];
  for (const eye of [1.62, 1.27]) {
    r.realClimbs.push(climb(PR, 2, 1, PR.portals.find((p) => p.id === 'stair_d1d2_w'), far, far, eye));
    r.realClimbs.push(climb(PR, 3, 2, PR.portals.find((p) => p.id === 'stair_d2d3_w'), far, far, eye));
    r.realClimbs.push(climb(PR, 2, 1, PR.portals.find((p) => p.id === 'stair_d1d2_se'), far, far, eye));
  }
  // wells: on the surface beside the light-shaft's top (the Paddock's grate), then beside the spire shaft's top
  const span = (pos, ox, oz, my) => ({ pos, K: { span: 'well' }, g: {}, f: 0, ox, oz, mid: { x: ox, y: my, z: oz } });
  const drover = span([2000, 58, 3013], 2000.5, 3020.5, 60.2);
  // (a device of a kind that spans no well, its record as the manager keeps it: its model's origin and middle at the very
  // place the Drover's are; and a span device whose tile came first with its model at its anchor, then with its own place)
  const plain = { pos: [2000, 58, 3013], K: {}, g: { x: 1 }, f: 0, ox: 2000.5, oz: 3020.5, mid: { x: 2000.5, y: 60.2, z: 3020.5 } };
  const late = span([2000, 58, 3010], 2000.5, 3010.5, 60.2);
  const deck2 = span([2000, 47, 3019], 2000.5, 3020.5, 49.2), wide = span([2012, 58, 3032], 2012.5, 3032.5, 60.2);
  const ignition = span([1996, 58, 2980], 1998.5, 2982.5, 60.5);
  go(1960, 73.62, 2960);
  r.surfaceAway = { deck: D2.deck, drover: D2.visible(drover), wells: PR.wells.filter((w) => w.seen).map((w) => w.id) };
  go(2002.5, 73.62, 3020);
  r.grate = { deck: D2.deck, wells: PR.wells.filter((w) => w.seen).map((w) => w.id), drover: D2.visible(drover), droverWell: D2.wellOf(drover), plain: D2.visible(plain),
    deck2: D2.visible(deck2), wide: D2.visible(wide), walker: D2.hides(2003, 58, 3020), beyond: D2.hides(2010, 58, 3020), deck1Batches: D2.deckSeen(1) };
  // the same 5.5 m off the grate, on the courtyard's grass; then the courtyard's middle, right over the Vital Column
  go(2006.5, 73.62, 3020);
  r.near = { wells: PR.wells.filter((w) => w.seen).map((w) => w.id), drover: D2.visible(drover) };
  go(2000, 73.62, 3000);
  r.court = { deck: D2.deck, wells: PR.wells.filter((w) => w.seen).map((w) => w.id), batches: [1, 2, 3].map((d) => D2.deckSeen(d)), organ: D2.visible({ pos: [2000, 40, 3000], K: { span: 'column' }, g: {}, f: 0 }) };
  go(2002.5, 73.62, 3020);
  r.late = [D2.visible(late)]; late.ox = 2000.5; late.oz = 3020.5; late.mid = { x: 2000.5, y: 60.2, z: 3020.5 }; late.g = {}; r.late.push(D2.visible(late));
  late.ox = 2000.5; late.oz = 3010.5; late.mid = null; late.f = 2; r.late.push(D2.visible(late));
  go(2001.5, 73.62, 2982);
  r.spire = { wells: PR.wells.filter((w) => w.seen).map((w) => w.id), ignition: D2.visible(ignition), ignitionWell: D2.wellOf(ignition), drover: D2.visible(drover) };
  // the trachea's ways: every pair of stations joined, on the synthetic plan (two branches ending on one point of the
  // Spine) and on the real one (the Intake's and the Works' branches likewise)
  const routes = (P) => {
    const yt = [];
    const runs = P.runs.filter((x) => x.type === 'trachea').map((x) => ({ id: x.id, type: x.type, r: x.r, D: CD.densePath(x.pts) }));
    const net = { runs, P };
    let ok = 0, all = 0, ms = 0;
    const miss = [];
    CD.tripPath(net, P.stations[0].dev, P.stations[1].dev);        // (the graph made: once a network)
    for (const a of P.stations) for (const b of P.stations) {
      if (a === b) continue;
      all++;
      yt.push(yard());
      // (its least time of three: what the machine does meanwhile is not the trip's)
      let path = null, t = Infinity;
      for (let k = 0; k < 3; k++) { const t0 = cpu(); path = CD.tripPath(net, a.dev, b.dev); t = Math.min(t, cpu() - t0); }
      ms = Math.max(ms, t);
      if (path && path.len > 0) ok++; else miss.push(a.dev + '>' + b.dev);
    }
    return { ok, all, miss: miss.slice(0, 6), maxMs: +ms.toFixed(1), slow: slowOf(yt) };
  };
  r.routesSyn = routes(DK.cleanPlan(planMsg({ hive: 'hsr' })));
  r.routesReal = routes(DK.cleanPlan(REAL));
  return r;
});

// ---------------------------------------------------------------- 2. conduits, capsules, sparks
out.conduits = G(() => {
  const r = {};
  C.buildNow();
  const net = C.nets.get('hs');
  r.built = !!(net && net.built); r.buildErr = net && net.err ? String(net.err) : null;
  // the build in small steps (CLIENT 3.8's budget: the frame gives it 3 ms and a step always runs): the same plan's
  // network made again a step at a time, three times over, each step's least time (the same step does the same work every
  // time; a busy machine only ever adds to it), judged by the yardstick taken beside it
  { const HN = Object.getPrototypeOf(net).constructor, st = [], yt = [];
    for (let k = 0; k < 3; k++) {
      const n2 = new HN(C, DECKS.plan('hs'));
      for (let i = 0; n2.step; i++) { const t0 = cpu(); if (n2.step.next().done) n2.step = null; const t = cpu() - t0; if (k === 0) { st.push(t); yt.push(yard()); } else st[i] = Math.min(st[i], t); }
      n2.dispose();
    }
    st.sort((a, b) => a - b);
    r.steps = { n: st.length, median: +st[st.length >> 1].toFixed(2), p90: +st[Math.floor(st.length * 0.9)].toFixed(2), max: +st[st.length - 1].toFixed(1), slow: slowOf(yt) }; }
  r.draws = net.deckG.map((g) => g.children.filter((o) => o.isMesh && !o.isInstancedMesh && ['cart', 'flesh', 'chitin', 'core'].includes(o.name)).length);
  r.names = net.deckG.map((g) => g.children.map((o) => o.name || (o.isInstancedMesh ? 'inst' : '?')).join(','));
  r.runs = net.runs.map((x) => x.id + ':' + x.pieces.map((p) => p.deck).join('/'));
  r.shafts = net.shafts.length;
  // the trachea's stretches: two blocks wide (1.0) where the plan's rooms give the room (the column's core), never under
  // 0.7 (in the rock between rooms); the graph's points carry them
  const tr = net.runs.filter((x) => x.type === 'trachea'), rads = [].concat(...tr.map((x) => Array.from(x.rads).filter((v, i) => i % 3 === 2)));
  r.trachR = { min: Math.min(...rads), max: Math.max(...rads), n: rads.length, wide: rads.filter((v) => v >= 0.999).length, narrow: rads.filter((v) => v <= 0.701).length };
  r.clearance = { column: +CD.clearanceAt(DECKS.plan('hs'), 40.5, 82.5, 39.5).toFixed(2), rock: CD.clearanceAt(DECKS.plan('hs'), 55.5, 93.5, 30.5), hall: +CD.clearanceAt(DECKS.plan('hs'), 17.5, 90.5, 17.5).toFixed(2) };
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
    // the car at its one size (biomech's CAR, as docked: never scaled down); the swell round it the matte cartilage's, one
    // skin among its own deck's tubes, lit by the very light they are lit by, nothing on it or the car lit
    if (C.capMesh) {
      const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), p4 = new THREE.Vector3(), s4 = new THREE.Vector3();
      C.capMesh.car.getMatrixAt(0, m4); m4.decompose(p4, q4, s4);
      const cv = new THREE.Vector3(); CD.capPos(cap, C.time, cv);
      const cd = Math.max(0, DK.deckAtY(net.P, cv.y)), on = [0, 1, 2, 3].filter((d) => net.swell && net.swell[d] && net.swell[d].mesh.visible), S = on.length ? net.swell[on[0]].mesh : null;
      r.car = { scale: [s4.x, s4.y, s4.z].map((v) => +v.toFixed(4)), dims: C.carDims.map((v) => +v.toFixed(2)), deck: cd, swells: on, among: !!S && S.parent === net.deckG[cd],
        mat: S && S.material.name, glow: [C.capMesh.car.userData.dv.uGlowI, S && S.userData.dv.uGlowI], light: !!S && S.userData.dv.uLL === net.litDv[cd].uLL };
    }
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

// ---------------------------------------------------------------- 2b. the swallow: the tube's own wall round the car
// (the recorded real plan's trachea, built and drawn under the overseer's view; the car and the swell read as the triangles
// they draw, so nothing here knows how the swell is made)
out.swallow = G(() => {
  const r = {}, g2 = makeGame(), h2 = new Hollow(g2), C2 = h2.conduits, c2 = g2.camera;
  g2.hollow = h2; g2.admin.camOn = true;
  h2.onMsg(Object.assign({ t: 'hollow' }, REAL));
  c2.position.set(2000, 80, 3000);
  const tick = (dt) => { h2.decks.update(c2); C2.update(dt, c2); };
  C2.buildNow(); tick(1 / 60);
  const net = C2.nets.get('rt'), P = net.P, st = P.stations.map((s) => s.dev), isSwell = (o) => !!o.material && o.material.name === 'hollow-matte-swell';
  // the tubes' wall: every sheath's triangles, in cells 2 m wide
  const wall = trisOf(net.group, (o) => o.name === 'cart'), key = (x, y, z) => Math.floor(x / 2) + ',' + Math.floor(y / 2) + ',' + Math.floor(z / 2);
  const tubes = net.runs.filter((x) => x.type === 'trachea'), nearest = (D, p) => {
    let bd = Infinity, bx = 0, by = 0, bz = 0, bs = 0; const q = D.pts;
    for (let i = 0; i + 1 < D.n; i++) {
      const a = i * 3, dx = q[a + 3] - q[a], dy = q[a + 4] - q[a + 1], dz = q[a + 5] - q[a + 2], u = Math.max(0, Math.min(1, ((p[0] - q[a]) * dx + (p[1] - q[a + 1]) * dy + (p[2] - q[a + 2]) * dz) / Math.max(1e-9, dx * dx + dy * dy + dz * dz)));
      const x = q[a] + dx * u, y = q[a + 1] + dy * u, z = q[a + 2] + dz * u, d = (p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - z) ** 2;
      if (d < bd) { bd = d; bx = x; by = y; bz = z; bs = D.cum[i] + (D.cum[i + 1] - D.cum[i]) * u; }
    }
    return [Math.sqrt(bd), bx, by, bz, bs];
  };
  // how far a point stands out of the tubes: from its nearest place on their lines, past the last of the wall that way
  // (looked for a little either side along the tube too: a point in the very plane of a seam has no triangle of its own).
  // all: past the knots, collars and flares round the tubes too - whatever stands there and hides it
  const cellsOf = (T) => { const M = new Map(); for (let i = 0; i < T.length; i += 9) { const k = key((T[i] + T[i + 3] + T[i + 6]) / 3, (T[i + 1] + T[i + 4] + T[i + 7]) / 3, (T[i + 2] + T[i + 5] + T[i + 8]) / 3); if (!M.has(k)) M.set(k, []); M.get(k).push(i); } return M; };
  const solid = trisOf(net.group, (o) => o.name === 'cart' || o.name === 'chitin' || o.name === 'flesh'), sCells = cellsOf(solid), cells = cellsOf(wall);
  const standsOut = (p, all) => {
    let c = [Infinity], D = null; for (const x of tubes) { const n = nearest(x.D, p); if (n[0] < c[0]) { c = n; D = x.D; } }
    const d = c[0]; if (d < 1e-3) return -0.5;                     // (on the tube's own line)
    const dx = (p[0] - c[1]) / d, dy = (p[1] - c[2]) / d, dz = (p[2] - c[3]) / d, near = [], W = all ? solid : wall, C0 = all ? sCells : cells;
    for (let i = -2; i <= 2; i += 2) for (let j = -2; j <= 2; j += 2) for (let k = -2; k <= 2; k += 2) for (const w0 of C0.get(key(c[1] + i, c[2] + j, c[3] + k)) || []) near.push(w0);
    let at = 0, bd = Infinity; for (let i = 0; i + 1 < D.n; i++) { const e = (D.pts[i * 3] + D.pts[i * 3 + 3] - 2 * c[1]) ** 2 + (D.pts[i * 3 + 1] + D.pts[i * 3 + 4] - 2 * c[2]) ** 2 + (D.pts[i * 3 + 2] + D.pts[i * 3 + 5] - 2 * c[3]) ** 2; if (e < bd) { bd = e; at = i * 3; } }
    const tx = D.pts[at + 3] - D.pts[at], ty = D.pts[at + 4] - D.pts[at + 1], tz = D.pts[at + 5] - D.pts[at + 2], tl = Math.hypot(tx, ty, tz) || 1;
    let far = 0;
    for (const e of [0, 0.03, -0.03]) for (const w0 of near) far = Math.max(far, rayTri(c[1] + tx / tl * e, c[2] + ty / tl * e, c[3] + tz / tl * e, dx, dy, dz, W, w0));
    return d - far;
  };
  // what grips the Spine's wall - its collars, its clamps, the tendons round it: every point of the other sheaths' meshes by
  // it that stands clear of the wall when no car is near - farther from the tube's line than any of the wall's own points
  // there: one sunk between them, over a flat of the seven-sided wall, the rounder swell may cover (the knots of bone where
  // runs meet, and what grips the other run there, aside)
  const crest = new Float32Array(400);
  for (let i = 0; i < wall.length; i += 3) { const n = nearest(net.byRun.get('spine').D, [wall[i], wall[i + 1], wall[i + 2]]); if (n[0] < 1.35) for (let k = Math.max(0, Math.floor(n[4] * 5) - 1); k <= Math.floor(n[4] * 5) + 1; k++) crest[k] = Math.max(crest[k], n[0]); }
  const spine = net.byRun.get('spine').D, knots = [], grips = [];
  for (const x of tubes) for (const i of [0, x.D.n - 1]) { const p = [x.D.pts[i * 3], x.D.pts[i * 3 + 1], x.D.pts[i * 3 + 2]]; if (tubes.some((y) => y !== x && nearest(y.D, p)[0] < 1.5)) knots.push(p); }
  net.group.traverse((o) => {
    if (!o.isMesh || (o.name !== 'chitin' && o.name !== 'flesh')) return;
    const a = o.geometry.attributes.position.array;
    for (let i = 0; i < a.length; i += 3) {
      const p = [a[i], a[i + 1], a[i + 2]];
      const n = nearest(spine, p);
      if (n[0] < 1.6 && n[0] > crest[Math.floor(n[4] * 5)] + 0.005 && !tubes.some((x) => x.D !== spine && nearest(x.D, p)[0] < 1.4) && !knots.some((k) => Math.hypot(k[0] - p[0], k[1] - p[1], k[2] - p[2]) < 1.75)) grips.push([a, i, p[0], p[1], p[2]]);
    }
  });
  // a trip a step at a time, the car held where the step puts it: how many of the car's outermost points show, how far the
  // swell's ends stand out of the tube, how much of what grips the tube the swell covers and how far it opens
  const inv = (u) => { let a = 0, b = 1; for (let i = 0; i < 36; i++) { const m = (a + b) / 2; if (CD.ease(m) < u) a = m; else b = m; } return (a + b) / 2; };
  let points = null;
  const ride = (from, to, step) => {
    C2.caps.length = 0;
    h2.onFx({ kind: 'hollow_capsule', id: 'sw', from: st[from], to: st[to], dur: 10, cargo: 'goods' });
    const c = C2.caps[0], o = { len: +c.path.len.toFixed(1), n: 0, held: 0, shows: 0, at: [], ends: 0, out: 0, most: 0 }, m4 = new THREE.Matrix4(), v = new THREE.Vector3(), G = { points: 0, covered: 0, opens: 0, at: [] };
    for (let s = 0; s <= c.path.len; s += step) {
      c.t0 = C2.time - inv(s / c.path.len) * c.dur; c.amp = 1; tick(0);
      if (!points) {
        const q = C2.capMesh.car.geometry.attributes.position, far = new Map();
        for (let i = 0; i < q.count; i++) { const v = [q.getX(i), q.getY(i), q.getZ(i)], k = Math.round(v[2] * 40) + ',' + Math.floor((Math.atan2(v[1], v[0]) / Math.PI + 1) * 12), w = far.get(k); if (!w || Math.hypot(v[0], v[1]) > Math.hypot(w[0], w[1])) far.set(k, v); }
        points = [...far.values()]; r.points = points.length;
      }
      const T = trisOf(C2.group, isSwell);
      o.n++;
      if (C2.capMesh.car.count > 0) { o.held++; C2.capMesh.car.getMatrixAt(0, m4); const n = shows(points, m4.invert(), T); if (n) { o.shows++; if (o.at.length < 4) o.at.push(+s.toFixed(1) + ' m: ' + n); }
        if (from === 3) {                                          // (up the Spine)
          const near = [];
          for (const [a, i, x, y, z] of grips) { v.set(a[i], a[i + 1], a[i + 2]); G.opens = Math.max(G.opens, Math.hypot(v.x - x, v.y - y, v.z - z)); v.applyMatrix4(m4); if (Math.abs(v.z) < 1 && Math.hypot(v.x, v.y) < 1.9) near.push([v.x, v.y, v.z]); }
          const k = near.length - shows(near, m4, T); G.points += near.length; G.covered += k; if (k && G.at.length < 4) G.at.push(+s.toFixed(1) + ' m: ' + k);
        } }
      const R = rimsOf(T);
      for (const e of R) { o.ends++; const d = standsOut(e, true); if (d > 0.02) o.out++; if (d > o.most) o.most = +d.toFixed(3); }
    }
    if (from === 3) r.grips = { of: grips.length, points: G.points, covered: G.covered, opens: +G.opens.toFixed(3), at: G.at };
    return o;
  };
  // the server's goods trip up the whole Spine (deck 3's station to the Fold's), the surface lock's down to it, and two
  // through the joins: the Coil's to the Recovery Wing's, the hub's two to one another
  r.goods = ride(3, 1, 0.45); r.lock = ride(0, 1, 0.45); r.joins = [ride(7, 4, 0.9), ride(5, 6, 0.9)];
  // the same goods trip in time, 60 frames a second: how much any ring of the skin grows or shrinks in a frame, how far
  // the car turns in one, its place never jumping; then turned back at half way: the same rings as far out as they were
  const rings = () => { const M = new Map(); for (const S of net.swell || []) if (S && S.mesh.visible) for (let k = 0; k < S.n; k++) { const q = k * 75, a = S.pos.array, x = (a[q] + a[q + 36]) / 2, y = (a[q + 1] + a[q + 37]) / 2, z = (a[q + 2] + a[q + 38]) / 2, R = Math.hypot(a[q] - x, a[q + 1] - y, a[q + 2] - z); if (R > 1e-3) M.set([x, y, z].map((v) => v.toFixed(2)).join(), R); } return M; };
  { C2.caps.length = 0; tick(0);
    h2.onFx({ kind: 'hollow_capsule', id: 'sw', from: st[3], to: st[1], dur: 12, cargo: 'goods', nid: 'n5' });
    const m4 = new THREE.Matrix4(), ax = new THREE.Vector3(), at0 = new THREE.Vector3(), a1 = new THREE.Vector3(), p1 = new THREE.Vector3(), p2 = new THREE.Vector3(), p3 = new THREE.Vector3();
    let prev = rings(), had = false, big = 0, jump = 0, turn = 0, step = 0, back = null, open = 0;
    const held = Float32Array.from(grips.flatMap((g) => [g[2], g[3], g[4]]));
    r.first = null;
    for (let f = 0; f < 60 * 19; f++) {
      if (f === 390) {                                             // (6.5 s in: sent back to where it came from)
        const was = rings();
        h2.onFx({ kind: 'hollow_capsule', id: 'sw', from: null, to: st[3], dur: 8, cargo: 'goods', nid: 'n5' }); tick(0);
        let d = 0, same = 0; for (const [k, v] of rings()) if (was.has(k)) { same++; d = Math.max(d, Math.abs(v - was.get(k))); }
        back = { same, of: was.size, most: +d.toFixed(3) };
      }
      tick(1 / 60);
      const now = rings();
      // (a ring's change, less what the swell's own slope passing by makes of it: at most 1.2 m a metre the car has gone)
      const c = C2.caps[0]; if (c) CD.capPos(c, C2.time, p2);
      const went = c && f && f !== 390 ? p2.distanceTo(p3) : 0; p3.copy(p2);
      for (const [k, v] of now) if (prev.has(k)) { const d = Math.abs(v - prev.get(k)); big = Math.max(big, d); jump = Math.max(jump, d - 1.2 * went); }
      for (let k = 0, q = 0; k < grips.length; k++, q += 3) { const a = grips[k][0], i = grips[k][1]; open = Math.max(open, Math.hypot(a[i] - held[q], a[i + 1] - held[q + 1], a[i + 2] - held[q + 2])); held[q] = a[i]; held[q + 1] = a[i + 1]; held[q + 2] = a[i + 2]; }
      if (f === 0) { const T = trisOf(C2.group, isSwell); r.first = -9; for (let i = 0; i < T.length; i += 9) r.first = Math.max(r.first, standsOut([T[i], T[i + 1], T[i + 2]])); r.first = +r.first.toFixed(3); }
      prev = now;
      if (C2.capMesh.car.count) { C2.capMesh.car.getMatrixAt(0, m4); a1.setFromMatrixColumn(m4, 2); p1.setFromMatrixPosition(m4); if (had) { turn = Math.max(turn, a1.angleTo(ax) * 180 / Math.PI); step = Math.max(step, p1.distanceTo(at0)); } ax.copy(a1); at0.copy(p1); had = true; } else had = false;
    }
    r.time = { grow: +big.toFixed(3), jump: +jump.toFixed(3), turn: +turn.toFixed(1), step: +step.toFixed(3), open: +open.toFixed(3), back,
      after: { caps: C2.caps.length, rings: rings().size, car: C2.capMesh.car.count, riding: h2.riding('n5'), grips: grips.filter(([a, i, x, y, z]) => a[i] !== x || a[i + 1] !== y || a[i + 2] !== z).length } }; }
  // one tube where the plan lays two: each run's length as drawn and as planned, the metres of it that lie along another's
  // line; every trip begins and ends exactly at its stations' metres; the hub's stations' way to one another
  r.own = {}; r.along = 0;
  for (const x of tubes) {
    const plan = P.runs.find((q) => q.id === x.id); r.own[x.id] = [+x.D.len.toFixed(1), +CD.densePath(plan.pts).len.toFixed(1)];
    for (const y of tubes) if (y !== x) { let m = 0; for (let i = 0; i < x.D.n; i++) if (nearest(y.D, [x.D.pts[i * 3], x.D.pts[i * 3 + 1], x.D.pts[i * 3 + 2]])[0] < 0.5) m += 0.5; r.along = Math.max(r.along, m); }
  }
  { let off = 0; const a = new THREE.Vector3(), b = new THREE.Vector3();
    for (const s of P.stations) for (const e of P.stations) if (s !== e) {
      const path = CD.tripPath(net, s.dev, e.dev), z = path.n * 3 - 3; CD.pathAt(net.byRun.get(s.run).D, s.s, a); CD.pathAt(net.byRun.get(e.run).D, e.s, b);
      off = Math.max(off, Math.hypot(path.pts[0] - a.x, path.pts[1] - a.y, path.pts[2] - a.z), Math.hypot(path.pts[z] - b.x, path.pts[z + 1] - b.y, path.pts[z + 2] - b.z));
    }
    r.off = +off.toFixed(4); }
  // where a tube passes from one deck's mesh to the next's a collar holds the seam: of the seams, those with none near
  r.seams = [0, 0];
  for (const x of tubes) for (let k = 1; k < x.pieces.length; k++) { const p = x.pieces[k].pts[0]; r.seams[0]++; if (!net.grips.some((q) => q.run === x.id && q.r < 2 && Math.hypot(q.mid.x - p[0], q.mid.y - p[1], q.mid.z - p[2]) < 0.35)) r.seams[1]++; }
  r.errs = C2.errors;
  // what it made is given back
  let made = 0, freed = 0;
  for (const S of net.swell || []) if (S) { made++; S.g.addEventListener('dispose', () => freed++); }
  C2.dispose(); r.freed = [freed, made];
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
  const b = net.buds.get('grow:frame:1'), M = net.budMesh[2], m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), p4 = new THREE.Vector3(), s4 = new THREE.Vector3();
  const B = CD.budShape(), KB = (B.knot.computeBoundingBox(), B.knot.boundingBox);
  const scaleOf = () => { M.knot.getMatrixAt(b.slot, m4); return new THREE.Vector3().setFromMatrixColumn(m4, 0).length(); };
  const glowOf = () => M.seams.instanceColor.array[b.slot * 3];
  // the knot as drawn: its width (x, z) and height over the floor (its matrix on the shape's box), its top's y
  const drawn = () => { M.knot.getMatrixAt(b.slot, m4); m4.decompose(p4, q4, s4); const wd = Math.min((KB.max.x - KB.min.x) * s4.x, (KB.max.z - KB.min.z) * s4.z);
    return { w: wd, h: KB.max.y * s4.y, top: p4.y + KB.max.y * s4.y, floor: b.y, q: q4.clone() }; };
  const crustQ = () => { M.crust.getMatrixAt(b.slot, m4); m4.decompose(p4, q4, s4); return q4.clone(); };
  const ratio = (d) => +(d.h / d.w).toFixed(3);
  r.dormant = +scaleOf().toFixed(4);
  const d0 = drawn(); r.ratios = [ratio(d0)]; r.glowDormant = glowOf();
  hub.onMsg({ t: 'hollow', kind: 'bud', hive: 'hs', id: 'grow:frame:1', gr: 0.5 });
  frames(30 * 5);
  r.half = +scaleOf().toFixed(4); r.crackHalf = b.crack; r.glowHalf = glowOf(); r.ratios.push(ratio(drawn()));
  const qHalf = crustQ(), kHalf = drawn().q;
  let maxGlowStep = 0, prev = glowOf();
  hub.onMsg({ t: 'hollow', kind: 'bud', hive: 'hs', id: 'grow:frame:1', gr: 0.97 });
  frames(30 * 5, 1 / 30, () => { const g = glowOf(); maxGlowStep = Math.max(maxGlowStep, Math.abs(g - prev)); prev = g; });
  r.full = +scaleOf().toFixed(4); r.crack = +b.crack.toFixed(3); r.glow = +glowOf().toFixed(3); r.ratios.push(ratio(drawn()));
  // nothing opens: the crust keeps its turn (the knot's) whatever the crack; no light of its own inside
  r.crustTurn = +Math.max(qHalf.angleTo(crustQ()), kHalf.angleTo(drawn().q), qHalf.angleTo(kHalf)).toFixed(5);
  r.instancers = M ? Object.keys(M).filter((k) => M[k] && M[k].isInstancedMesh).sort() : null;
  r.knotMat = M.knot.material.name;
  // the seams lie on the knot's surface (within 3 cm of its vertices in the shape): light only along its ridges
  { const kp = B.knot.attributes.position, ki = B.knot.index.array, sp = B.seams.attributes.position, tri = new THREE.Triangle(), v = new THREE.Vector3(), cpt = new THREE.Vector3();
    let worst = 0;
    for (let i = 0; i < sp.count; i++) {
      v.fromBufferAttribute(sp, i);
      let best = Infinity;
      for (let j = 0; j < ki.length; j += 3) { tri.a.fromBufferAttribute(kp, ki[j]); tri.b.fromBufferAttribute(kp, ki[j + 1]); tri.c.fromBufferAttribute(kp, ki[j + 2]); tri.closestPointToPoint(v, cpt); best = Math.min(best, cpt.distanceToSquared(v)); }
      worst = Math.max(worst, Math.sqrt(best));
    }
    r.seamOff = +worst.toFixed(4); }
  // the grown device's anchor appears in the cell: the knot crumbles and sinks into the floor, then is drawn no more
  w.put(25, 75, 60, idOf('hdev_frame'), 0, tileFor('frame'));
  let sunk = null, minTop = Infinity, wasW = drawn().w;
  frames(30 * 6, 1 / 30, (i) => { const g = glowOf(); maxGlowStep = Math.max(maxGlowStep, Math.abs(g - prev)); prev = g;
    const d = drawn(); if (b.sink > 0.4 && b.sink < 0.9 && !sunk) sunk = { sink: +b.sink.toFixed(2), w: +(d.w / wasW).toFixed(3), ratio: ratio(d) }; if (b.sink >= 0.95 && b.sink < 1) minTop = Math.min(minTop, d.top - d.floor); });
  r.sinking = sunk; r.sunkTop = Number.isFinite(minTop) ? +minTop.toFixed(3) : null;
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
    // she comes into the world mid-leg (her snapshot's id is her npc id): her walker is let go - she is drawn once
    game.entities.map.set('n9', { id: 'n9', pos: [8.5, 75, 20], last: { type: 'npc' } });
    frames(3);
    r.liveLetGo = { walkers: C.walkers.has('n9'), drawn: C.walkCrowd ? C.walkCrowd.mesh.count : -1 };
    game.entities.map.delete('n9');
    frames(3);
    r.backWalking = C.walkers.has('n9');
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
  // a machine's wave through its deck: out from its place at its speed, on that deck alone, its strength within the light
  // rule, gone at the deck's far corner; a second one lets the first fade; a kind's own call gives the place in its own frame
  {
    const P = net.P, cx = (P.ext[0] + P.ext[2]) / 2, cz = (P.ext[1] + P.ext[3]) / 2, y2 = P.decks.find((q) => q.id === 2).y0 + 2, dv = net.coreDv[2], W = r.wave = {};
    let pk = dv.uWaveI, step = 0, top = 0, others = 0;
    const watch = () => { step = Math.max(step, Math.abs(dv.uWaveI - pk)); pk = dv.uWaveI; top = Math.max(top, pk); for (const d of [1, 3]) others = Math.max(others, net.coreDv[d].uWaveI); };
    W.none = [C.wave(2, P.ext[0] - 60, y2, cz), C.wave(2, NaN, y2, cz), C.wave(2, cx, undefined, cz)];
    W.took = C.wave(null, cx, y2, cz, 4);
    frames(45, 1 / 30, watch);
    W.after15 = +dv.uWave.w.toFixed(2); W.at = [dv.uWave.x, dv.uWave.y, dv.uWave.z].map((v, i) => +(v - [cx, y2, cz][i]).toFixed(3)); W.k = +dv.uWaveI.toFixed(2);
    const dev = { ox: cx + 5, oy: y2, oz: cz, cos: 0, sin: 1 };                       // (a machine turned a quarter: its x is the world's -z)
    W.kind = D.wave(dev, [2, 0.5, 0], 99);
    frames(3, 1 / 30, watch); W.fading = +dv.uWaveI.toFixed(2);
    frames(30, 1 / 30, watch); W.at2 = [dv.uWave.x - cx, dv.uWave.y - y2, dv.uWave.z - cz].map((v) => +v.toFixed(2)); W.fast = +dv.uWave.w.toFixed(2);
    frames(30 * 60, 1 / 30, watch);
    W.end = [+dv.uWave.w.toFixed(1), dv.uWaveI]; W.step = +step.toFixed(3); W.top = +top.toFixed(2); W.others = others;
    W.badly = [D.wave(dev, null), D.wave(dev, ['x', 0, 0])];
  }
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
  const calls = { fillRect: 0, strokeRect: 0, arc: 0, text: [], at: [] };
  const g = new Proxy({}, { get: (t, k) => {
    if (k === 'createRadialGradient') return () => ({ addColorStop() {} });
    if (k === 'measureText') return (s) => ({ width: String(s).length * 6 });
    if (k === 'fillText') return (s, x, y) => { calls.text.push(String(s)); calls.at.push([String(s), x, y]); };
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
  // a stair tower serving the run up and the run down from one footprint (as the generator's do): one label for it, its
  // two lines one over the other - and no label written over another
  {
    const PT = DK.cleanPlan(planMsg({ hive: 'hm', portals: [{ id: 'stair12', box: [60, 75, 10, 66, 89, 20], a: 1, b: 2 }, { id: 'stair23', box: [60, 64, 10, 66, 78, 20], a: 2, b: 3 }],
      halls: planMsg().halls.concat([{ id: 'stair23', name: 'The West Stair', deck: 2, kind: 'stair', box: [60, 64, 10, 66, 78, 20] }]) }));
    const M2 = Object.create(MapWindow.prototype);
    Object.assign(M2, { game: { hollow: { plans: new Map([['hm', PT]]) }, hives: [{ id: 'hm', visited: true }], player: { pos: [0, 0, 0] } }, scale: 1.5, cx: 40, cz: 40, creative: true, deckSel: 2, places: [],
      deckEl: btn(), deckBtns: [btn(), btn(), btn(), btn()], canvas: M.canvas, _hives: () => [] });
    calls.at.length = 0;
    M2._drawDecks(g, toX, toY, 800, 600);
    const st = calls.at.filter((a) => a[0].includes(' to '));
    const key = (a) => Math.round(a[1]) + ',' + Math.round(a[2]);
    r.towerLabels = { texts: st.map((a) => a[0]), points: st.map(key), distinct: new Set(st.map(key)).size, xs: new Set(st.map((a) => Math.round(a[1]))).size };
    // every label a box of its text (6 px a letter here): none on another - the deck's title among them - on a small real
    // hive's second deck (hive_gen2 seed 16846, choir, rotation 3: a stair tower 14 cells from the hive's edge) at four
    // scales, with two towers side by side, and with a crowd of them
    const lay = (P, sc) => {
      const M3 = Object.assign(Object.create(MapWindow.prototype), { _deckHive: () => P, _deckOf: () => 2, scale: sc, deckEl: null, deckBtns: null }), mx = (P.ext[0] + P.ext[2]) / 2, mz = (P.ext[1] + P.ext[3]) / 2;
      calls.at.length = 0;
      M3._drawDecks(g, (x) => (x - mx) * sc + 400, (z) => (z - mz) * sc + 300, 800, 600);
      const B = calls.at.map(([s, x, y]) => [s, x - s.length * 3, y - 8, x + s.length * 3, y + 2]);
      let on = 0; for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) if (B[i][1] < B[j][3] && B[i][3] > B[j][1] && B[i][2] < B[j][4] && B[i][4] > B[j][2]) on++;
      return { on, titles: B.filter((b) => b[0].includes('deck 2')).length, up: B.filter((b) => b[0] === 'up to The Fold').length, down: B.filter((b) => b[0] === 'down to The Engine Deck').length };
    };
    const small = DK.cleanPlan(Object.assign({}, REAL, { hive: 'hm3', ext: [1951, 2951, 2043, 3048], runs: [], halls: [], stations: [], portals: [
      { id: 'stair_d1d2_w', box: [2004, 47, 3010, 2015, 61, 3016], a: 1, b: 2 }, { id: 'stair_d1d2_se', box: [2018, 47, 2965, 2029, 61, 2971], a: 1, b: 2 },
      { id: 'stair_d2d3_w', box: [2004, 36, 3010, 2015, 50, 3016], a: 2, b: 3 }, { id: 'stair_d2d3_se', box: [2018, 36, 2965, 2029, 50, 2971], a: 2, b: 3 }] }));
    r.edgeLabels = [0.9, 1, 1.1, 1.3].map((sc) => lay(small, sc));
    const row = (n, dx) => DK.cleanPlan(planMsg({ hive: 'hm4', halls: [], portals: Array.from({ length: n }, (_, i) => [{ id: 'u' + i, box: [8 + i * dx, 75, 40, 12 + i * dx, 89, 48], a: 1, b: 2 }, { id: 'd' + i, box: [8 + i * dx, 64, 40, 12 + i * dx, 78, 48], a: 2, b: 3 }]).flat() }));
    r.nearLabels = lay(row(2, 9), 1.5); r.crowdLabels = lay(row(9, 7), 1.5);
  }
  return r;
});

// ---------------------------------------------------------------- 7. junk plans
out.junk = G(() => {
  const r = {};
  const bad = [null, 7, 'x', { kind: 'plan' }, { kind: 'plan', hive: 'j', ext: 'x', surf: 1 }, { kind: 'plan', hive: 'j', gen: 1, ext: [0, 0, 1, 1], surf: 1 },
    { kind: 'plan', hive: 'j2', ext: [0, 0, 10, 10], surf: NaN }];
  r.rejected = bad.map((m) => DK.cleanPlan(m) === null);
  const big = planMsg({ hive: 'j3', halls: Array.from({ length: 5000 }, (_, i) => ({ id: 'h' + i, deck: 2, kind: 'hall', box: [0, 75, 0, 1, 76, 1] })),
    runs: [{ id: 'r', type: 'haem', pts: [[5, 80, 5], ['a', 1, 2], [NaN, 0, 0], [6, 81, 6]] }, { id: 'r2', type: 'zzz', pts: 'x' }], decks: [{ id: 9, y0: 1, y1: 2 }, { id: 2, y0: 'x' }, { id: 1, y0: 90, y1: 80 }],
    wells: [{ id: 'w', box: [1, 2, 3] }], buds: [{ id: 'b', a: [1, 'x', 3] }, { id: 'b2', a: [1, 82, 3], gr: 9 }], stations: [{ dev: 5 }, { dev: 'd', run: 'r', s: -3 }] });
  const P = DK.cleanPlan(big);
  r.bounded = P ? { halls: P.halls.length, runs: P.runs.map((x) => x.id + ':' + x.pts.length), decks: P.decks.map((d) => [d.id, d.y0, d.y1]), wells: P.wells.length, buds: P.buds.map((b) => b.gr), stations: P.stations.map((s) => s.s) } : null;
  // wild numbers (CLIENT 0.2 #5: no value may stall the frame): a run point 1e6 m off, a box a million wide, a run of 512
  // points zigzagging across the hive, an extent a billion wide - points dropped, boxes clipped, runs cut, plans refused
  const zig = Array.from({ length: 512 }, (_, i) => [i % 2 ? 0 : 80, 80, i % 2 ? 0 : 80]);
  const wild = DK.cleanPlan(planMsg({ hive: 'j4', runs: [{ id: 'far', type: 'haem', pts: [[5, 80, 5], [1e6, 80, 5], [6, 80, 6]] }, { id: 'zig', type: 'haem', pts: zig },
      { id: 'gone', type: 'haem', pts: [[1e5, 80, 0], [-1e5, 80, 0]] }],
    halls: [{ id: 'huge', name: 'Huge', deck: 2, kind: 'hall', box: [-1e6, 75, -1e6, 1e6, 80, 1e6] }], buds: [{ id: 'bfar', a: [1e6, 75, 0] }],
    tanks: [{ id: 'twide', kind: 'haem', deck: 2, box: [0, 75, 0, 60, 76, 60] }] }));
  const lenOf = (x) => { let L = 0; for (let i = 1; i < x.pts.length; i++) L += Math.hypot(x.pts[i][0] - x.pts[i - 1][0], x.pts[i][1] - x.pts[i - 1][1], x.pts[i][2] - x.pts[i - 1][2]); return L; };
  r.wild = wild ? { runs: wild.runs.map((x) => x.id + ':' + x.pts.length + ':' + Math.round(lenOf(x))), dense: Math.max(...wild.runs.map((x) => CD.densePath(x.pts).n)),
    huge: wild.halls.find((h) => h.id === 'huge').box, buds: wild.buds.length, tanks: wild.tanks.length } : null;
  r.wideExt = DK.cleanPlan(planMsg({ hive: 'j5', ext: [0, 0, 1e9, 1e9] })) === null;
  r.farDecks = DK.cleanPlan(planMsg({ hive: 'j6', decks: [{ id: 1, y0: 86, y1: 96 }, { id: 2, y0: -4000, y1: -3990 }, { id: 3, y0: 3000, y1: 3010 }] })).decks.map((d) => d.id);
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
  // (well on its way, its swell out and something that grips the tube opening with it)
  { const c = C.caps[C.caps.length - 1], held = () => (c.net.grips || []).filter((g) => g.on).length; c.t0 -= 5; c.amp = 1; for (let k = 0; k < 120 && !held(); k++) { c.t0 -= 0.05; C.update(0, cam); } r.grips = held(); }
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
"""


def registry():
    from sentient.world import blocks as B
    return {"blocks": B.client_registry()}


NEW_FILES = ["web/js/hollow/decks.js", "web/js/hollow/conduits.js"]
SURF = 100


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    try:
        data = registry()
    except Exception as e:
        check(False, "the server's registry loads (%r)" % (e,))
        return 1
    tmp = tempfile.mkdtemp(prefix="hollow_decks_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        target = "file://" + os.path.join(tmp, "three_plain.mjs").replace("\\", "/")
        for sub in [""] + sorted(d for d in os.listdir(os.path.join(ROOT, "web", "js")) if os.path.isdir(os.path.join(ROOT, "web", "js", d))):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            src = os.path.join(ROOT, "web", "js", sub)
            for name in os.listdir(src):
                if not name.endswith(".js"):
                    continue
                with open(os.path.join(src, name), "r", encoding="utf-8") as f:
                    txt = f.read().replace("from 'three'", "from '%s'" % target)
                with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                    f.write(txt)
        with open(os.path.join(tmp, "three_plain.mjs"), "w", encoding="utf-8") as f:
            f.write("export * from '%s';\n" % three)
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "data.json"), "w") as f:
            json.dump(data, f)
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS.replace("/*NODE_PACE*/", NODE_PACE))
        url = "file://" + tmp.replace("\\", "/")
        r = subprocess.run([node, "--expose-gc", "--no-concurrent-recompilation", os.path.join(tmp, "run.mjs"), url], capture_output=True, text=True, timeout=240, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the decks ran in Node (%s)" % (r.stderr.strip()[-2500:] or r.stdout.strip()[-2500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    judge(res)
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.1fs" % (time.time() - t0))
    return 1 if FAILS else 0


def bad(section, res):
    if not isinstance(res, dict) or res.get("err"):
        check(False, "%s ran (%s)" % (section, (res or {}).get("err", res) if isinstance(res, dict) else res))
        return True
    return False


def judge(res):
    # 1. deck culling
    c = res["cull"]
    if not bad("deck culling", c):
        everything = lambda d: all(v is True for v in d.values())
        check(everything(c["noPlan"]), "nothing culled without a plan (%s)" % c["noPlan"])
        check(c["planKept"], "the plan message is read and kept per hive")
        d2 = c["deck2"]
        check(d2["d2"] and not d2["d1"] and not d2["d3"] and not d2["surf"] and not d2["col"] and d2["far"] and c["cam2"]["deck"] == 2,
              "from deck 2 the other decks' devices are hidden, its own shown, a device of no planned hive never (%s, %s)" % (d2, c["cam2"]))
        check(c["batches2"] == [False, False, True, False, True], "a deck's batches drawn only when the deck is seen; -1 (no plan) always (%s)" % c["batches2"])
        la = c["landing"]
        check(la["col"] and la["d2"] and not la["d3"] and not la["d1"] and "column:true" in (c["wells"] or []),
              "the column's devices seen from a landing (a deck-3 device in the column shown, the deck's others not; %s %s)" % (la, c["wells"]))
        po = c["portal"]
        check(po["d1"] and po["d2"] and not po["d3"] and c["camP"]["see"][1] == 1 and c["camP"]["see"][2] == 1,
              "a stair run shows both its decks (%s %s)" % (po, c["camP"]))
        su = c["surface"]
        check(su["surf"] and not su["d1"] and not su["d2"] and not su["d3"] and su["far"], "the surface shows only the surface (%s)" % su)
        check(everything(c["overseer"]), "nothing culled under the overseer camera (%s)" % c["overseer"])
        check(c["after"]["d2"] and not c["after"]["d1"], "the culling back after the overseer's view (%s)" % c["after"])
        hd = c["hides"]
        check(hd["d1"] and not hd["d2"] and hd["d3"] and hd["surf"] and not hd["outside"],
              "people hidden through hub.hides on the decks the camera does not see, never outside a planned hive (%s)" % hd)
        check(c["ent1"] == {"visible": False, "hid": True} and c["ent2"] == {"visible": True, "hid": False},
              "entities.js draws nobody on a hidden deck and shows her again once seen (%s, %s)" % (c["ent1"], c["ent2"]))
        check(c["entAdmin"] == {"visible": False, "hid": False}, "under the overseer camera the cutaway keeps its say over who shows (%s)" % c["entAdmin"])
    # 1b. stairs, wells, the trachea's ways
    s = res["stairs"]
    if not bad("stairs and wells", s):
        want = lambda c: c[1] == int(c[0][2]) and c[2] == "".join("1" if k == int(c[0][2]) else "0" for k in range(4)) \
            and c[3] == int(c[0][0]) and c[4] == "".join("1" if k == int(c[0][0]) else "0" for k in range(4))
        check(all(want(c) for c in s["synClimbs"]),
              "up a stair run and out onto the deck above, standing or crouched, the camera is on that deck (and back down on the one below; %s)" % s["synClimbs"])
        check(s["slab"] == [2, 2, 1, 1, 2], "only the slab between two decks keeps the deck the camera came from (%s)" % s["slab"])
        check(len(s["realClimbs"]) == 6 and all(want(c) for c in s["realClimbs"]),
              "the same on a real plan's stair runs (decks 2 > 1 and 3 > 2, both eye heights: %s)" % s["realClimbs"])
        check(s["fall"] == [0, 0, 1, 1], "a camera that falls from the surface is on the top deck once under its ceiling (at y 73.6, 69.5, 68, 60: %s)" % s["fall"])
        su, gr, sp = s["surfaceAway"], s["grate"], s["spire"]
        check(su["deck"] == 0 and not su["drover"] and not su["wells"], "on the surface away from the shafts nothing below is drawn (%s)" % su)
        check(gr["deck"] == 0 and "light" in gr["wells"] and gr["drover"] and gr["droverWell"] == "light" and gr["deck1Batches"],
              "on the surface at the Paddock's grate the Drover's Ring (a kind that spans the light-shaft, anchored 7 m off it) is drawn (%s)" % gr)
        check(not gr["plain"] and not gr["deck2"] and not gr["wide"],
              "a device of no span with the same anchor, model and middle, a span device on a deck the shaft does not list, one 9 m off its footprint: not drawn (%s)" % gr)
        ne, co = s["near"], s["court"]
        check(ne["wells"] == ["light"] and ne["drover"], "5.5 m from the grate, on the courtyard, the shaft is still seen down (%s)" % ne)
        check(co["deck"] == 0 and co["wells"] == [] and co["batches"] == [False] * 3 and not co["organ"],
              "in the middle of the courtyard, on the solid ground over the Vital Column, nothing of the decks is drawn (%s)" % co)
        check(s["late"] == [False, True, False], "a span device's well is found again when its tile's geometry or its facing changes (%s)" % s["late"])
        check(not gr["walker"] and gr["beyond"], "a woman walking 3 m from the shaft's foot is seen down it, one 9 m off is not (%s)" % gr)
        check("spire" in sp["wells"] and sp["ignition"] and sp["ignitionWell"] == "spire" and not sp["drover"],
              "at the spire shaft's top the Spark Gallery (its spire up the shaft) is drawn, the Drover's Ring is not (%s)" % sp)
        rs, rr = s["routesSyn"], s["routesReal"]
        check(rs["ok"] == rs["all"] == 12, "every pair of the synthetic plan's stations is joined, two branches ending on one point of the Spine (%s)" % rs)
        check(rr["ok"] == rr["all"] == 56 and rr["maxMs"] < 60 * rr["slow"],
              "every pair of a real plan's 8 stations is joined: the Intake's and the Works' branches meet the Spine at one point (each trip's least time of three; %s)" % rr)
    # 2. conduits
    k = res["conduits"]
    if not bad("conduits", k):
        check(k["built"] and not k["buildErr"], "the synthetic plan's network builds (%s)" % k["buildErr"])
        check(all(n <= 4 for n in k["draws"]) and all(n >= 3 for n in k["draws"][1:]),
              "every deck's sheaths and veins in at most 4 draws (cartilage, flesh, chitin, the vein; %s - %s)" % (k["draws"], k["names"]))
        check(k["shafts"] >= 2, "the line shaft turns in straight stretches (%d meshes)" % k["shafts"])
        stp = k.get("steps") or {}
        check(stp.get("n", 0) >= 60 and stp.get("median", 9) <= 2 * stp.get("slow", 1) and stp.get("p90", 99) <= 6 * stp.get("slow", 1),
              "the network is built in small steps - a stretch's sheath, its vein, a merge's share each a step - none of them long (each step's least of three builds: %s ms)" % stp)
        check(k["vis2"] == [False, False, True, False] and k["visLanding"][1:] == [True, True, True],
              "the conduits of a deck shown with the deck (deck 2 alone; the three from a landing, down the column: %s %s)" % (k["vis2"], k["visLanding"]))
        cp = k.get("cap") or {}
        check(k["capMade"] and cp.get("mono") and abs(cp.get("sEnd", -1) - cp.get("len", -2)) < 1e-6 and cp.get("sStart", 1) == 0 and cp.get("dur") == 10,
              "a capsule's place is monotone along its path and arrives at dur (%s)" % cp)
        check(cp.get("endToStation", 9) < 0.6 and cp.get("startToStation", 9) < 0.6, "it leaves one station and ends at the other along the trachea runs (%s)" % cp)
        check(max(cp.get("velEnds", [1, 1])) < 1e-4, "an ease in and out: it starts and stops at rest (%s)" % cp.get("velEnds"))
        check(k.get("capDrawn") == 1, "the car and its bulge drawn while it rides, on a deck seen (%s)" % k.get("capDrawn"))
        tr, cl = k.get("trachR") or {}, k.get("clearance") or {}
        check(tr.get("min", 0) >= 0.7 and tr.get("max", 0) <= 1.0 and tr.get("wide", 0) > 0 and tr.get("narrow", 0) > 0,
              "the trachea two blocks wide (1.0) where the plan's rooms give it room, never under 0.7 (stretches %s; room in the column %s, in rock %s, in a hall %s)" % (tr, cl.get("column"), cl.get("rock"), cl.get("hall")))
        car = k.get("car") or {}
        check(car.get("scale") == [1, 1, 1] and abs(car.get("dims", [0, 0, 0])[2] - 2.3) < 0.05, "the car in transit at its one size (2.3 m, as docked: %s)" % car)
        check(car.get("mat") == "hollow-matte-swell" and car.get("glow") == [0, 0], "the swell the tube's cartilage made matte, nothing on it or the car lit (%s)" % car)
        check(car.get("swells") == [car.get("deck")] and car.get("among") and car.get("light"),
              "the swell one skin among its own deck's tubes, lit as they are: that deck's light and power, not the camera's (%s)" % car)
        check(k.get("reroute", {}).get("jump", 9) < 0.05 and k["reroute"]["dur"] == 8, "a reroute moves it on from where it is (%s)" % k.get("reroute"))
        check(k["riding"] and not k.get("ridingAfter", True), "a captive riding is hidden while it rides, shown again after (%s, %s)" % (k["riding"], k.get("ridingAfter")))
        check(k["clamp"] == [4, 25], "a trip's length clamped to 4..25 s (%s)" % k["clamp"])
        check(k["junkCaps"] == 0, "junk capsule effects make no capsule (%d)" % k["junkCaps"])
        check(k["sparks"]["max"] <= 32 and k["sparks"]["any"] > 0, "sparks never more than 32 a deck however fast they come (%s)" % k["sparks"])
    # 2b. the swallow
    q = res["swallow"]
    if not bad("the swallow", q):
        rides = [("up the Spine to the Fold", q["goods"]), ("from the surface lock", q["lock"]), ("through the Spine's joins", q["joins"][0]), ("between the hub's two stations", q["joins"][1])]
        for name, o in rides:
            check(o["held"] > 0 and o["shows"] == 0, "%s the car never shows through the swell: %d places held of %d, its %d outermost points at each (%s)" % (name, o["held"], o["n"], q["points"], o))
            check(o["ends"] >= o["n"] and o["out"] == 0, "%s the swell's ends are inside the tube everywhere: no rim stands out of it (%s)" % (name, o))
        check(q["goods"]["held"] >= 0.8 * q["goods"]["n"], "the tube's wall takes the whole car in on at least 8 places of 10 up the Spine (%s of %s)" % (q["goods"]["held"], q["goods"]["n"]))
        tm = q["time"]
        check(q["first"] is not None and -9 < q["first"] < 0, "the swell grows out of the wall: in the trip's first frame it is all still inside the tube (its nearest point %s m from standing out)" % q["first"])
        check(tm["jump"] <= 0.03 and tm["grow"] <= 0.15 and tm["open"] <= 0.12 and tm["turn"] <= 6 and tm["step"] <= 0.25,
              "frame by frame no ring of it jumps - its size changes only as the swell's slope goes by - nor what grips the tube, and the car never snaps round a bend (at most %s m, %s m more than the slope makes, %s m, %s degrees, %s m a frame)" % (tm["grow"], tm["jump"], tm["open"], tm["turn"], tm["step"]))
        gp = q.get("grips") or {}
        check(gp.get("of", 0) > 300 and gp.get("points", 0) > 1000 and gp.get("covered") == 0 and gp.get("opens", 0) > 0.1,
              "what grips the tube - collars, clamps, tendons - opens with it: none of it that is seen at rest is covered by the swell up the Spine (%s)" % gp)
        bk = tm["back"] or {}
        check(bk.get("same", 0) >= 0.7 * bk.get("of", 99) and bk.get("most", 9) <= 0.03, "turned back at half way, the wall round it stays as it was (%s)" % bk)
        check(tm["after"] == {"caps": 0, "rings": 0, "car": 0, "riding": False, "grips": 0}, "after the trip nothing of it is left, and every point that opened is exactly where it stood (%s)" % tm["after"])
        ow = q["own"]
        check(ow["branch_hub_blood"][0] < ow["branch_hub_blood"][1] - 4 and ow["branch_hub_works"][0] < ow["branch_hub_works"][1] - 15 and ow["spine"][0] == ow["spine"][1]
              and ow["branch_recovery"][0] == ow["branch_recovery"][1] and q["along"] <= 2.5,
              "a branch the plan lays along another run's line ends where it comes to it: one tube, never two in one place (metres drawn and planned: %s; at most %s m along another)" % (ow, q["along"]))
        check(q["joins"][1]["len"] < 40 and q["off"] < 0.002, "trips turn at the join, not at the branch's far end (the hub's two stations %s m apart by tube), and begin and end exactly at their stations (%s m off)" % (q["joins"][1]["len"], q["off"]))
        check(q["seams"][0] >= 2 and q["seams"][1] == 0, "a collar holds every seam where a tube passes from deck to deck (seams, bare ones: %s)" % q["seams"])
        check(not q["errs"] and q["freed"][0] == q["freed"][1] > 0, "nothing failed, and what it made is given back (%s, %s)" % (q["errs"], q["freed"]))
    # 3. tanks, buds
    t = res["tanks"]
    if not bad("tanks", t):
        check(t["unknown"] == [0.75, 0.75], "a tank waits at three quarters until the levels name its stock (%s)" % t["unknown"])
        check(abs(t["after"][0] - 0.2) < 0.01 and abs(t["after"][1] - 0.9) < 0.01 and abs(t["uLevel"] - (0.04 + 0.92 * 0.9)) < 0.01,
              "tanks follow the levels message (cistern water 0.2, haem 0.9: %s, uLevel %s)" % (t["after"], t["uLevel"]))
        check(abs(t["rise"]["level"] - 0.8) < 0.01 and t["rise"]["mono"] and t["rise"]["maxStep"] <= 0.08 / 30 + 1e-6,
              "a level change eased: monotone, at most 0.08 a second (%s)" % t["rise"])
        check(abs(t["junk"] - 0.8) < 0.01, "junk levels change nothing (%s)" % t["junk"])
        check(t["shaftTurns"] is not None and t["shaftTurns"] != 0, "the line shafts turn with the line's torque (%s)" % t["shaftTurns"])
    b = res["buds"]
    if not bad("buds", b):
        check(0 < b["dormant"] < b["half"] < b["full"], "a bud thickens with its progress (dormant %s, half %s, near done %s)" % (b["dormant"], b["half"], b["full"]))
        check(all(0 < x <= 0.45 for x in b["ratios"]), "the knot is wider than tall at every stage - its height under half its width (dormant, half, near done: %s)" % b["ratios"])
        check(b["crackHalf"] == 0 and b["glowDormant"] == 0 and b["glowHalf"] == 0 and b["crack"] > 0.5 and b["glow"] > 0,
              "light shows along its ridges only near the end (none dormant or half grown; %s %s)" % (b["crack"], b["glow"]))
        check(b["seamOff"] <= 0.03 and b["instancers"] == ["crust", "knot", "seams"],
              "that light is only the seams on its ridges (within %s of the knot's surface: no glow inside it, no pool; instancers %s)" % (b["seamOff"], b["instancers"]))
        check(b["knotMat"] == "hollow-matte-knot", "the knot is matte: horn without the chitin's oily sheen (%s)" % b["knotMat"])
        check(b["crustTurn"] < 1e-4, "nothing opens: the crust keeps the knot's own turn whatever the crack (%s rad)" % b["crustTurn"])
        sk = b.get("sinking") or {}
        check(sk.get("w", 0) > 1 and sk.get("ratio", 1) < b["ratios"][-1] and b.get("sunkTop") is not None and b["sunkTop"] <= 0.01,
              "when its device stands up the knot crumbles - slumping wider and lower - and sinks into the floor (%s, its top %s m over the floor)" % (sk, b.get("sunkTop")))
        check(b["gone"]["flag"] and b["gone"]["scale"] < 1e-3 and b["gone"]["glow"] < 1e-3, "then it is drawn no more (%s)" % b["gone"])
        check(b["maxGlowStep"] <= 0.04 + 1e-6, "its glow eased within the light rule (%s a frame)" % b["maxGlowStep"])
        check(b["otherGr"] == 0, "junk bud messages change nothing (%s)" % b["otherGr"])
    m = res["moves"]
    if not bad("pending moves", m):
        check(m["made"] and not m["junkWalker"], "a pending move's woman walks as a crowd figure; a junk entry draws nobody")
        check(m.get("clear") and m.get("pathLen", 0) > m.get("straight", 99), "she walks the deck's floor round the wall, never through it (path %s m, straight %s m)" % (m.get("pathLen"), m.get("straight")))
        h = m.get("half") or {}
        check(h.get("toPath", 9) < 0.05 and h.get("drawn", 0) > 0 and h.get("block", -1) >= 0, "at the server's clock she is where her leg says, drawn (%s)" % h)
        check(m.get("hiddenBlock") == -1 and m.get("backBlock", -1) >= 0, "her figure let go while her deck is hidden, taken again when seen (%s %s)" % (m.get("hiddenBlock"), m.get("backBlock")))
        check(m.get("liveLetGo", {}).get("walkers") is False and m.get("backWalking") is True,
              "a woman who comes into the world mid-leg is drawn by her own model only - her walker let go, taken again if she leaves it (%s, %s)" % (m.get("liveLetGo"), m.get("backWalking")))
        check(m.get("after", {}).get("walkers", 1) == 0, "let go once her leg is walked (%s)" % m.get("after"))
    lv = res["live"]
    if not bad("the living hall", lv):
        check(lv["off"] == 0 and lv["on"] == 1, "the living hall off far from a hive, on near it (%s, %s)" % (lv["off"], lv["on"]))
        check(lv["box"] == [0, 0, 81, 81] and lv["y"][0] == 63 and lv["y"][1] == SURF - 2 and lv["y"][2] == 85.5 and lv["y"][3] == 74.5,
              "its box and heights from the plan (%s %s)" % (lv["box"], lv["y"]))
        check(lv["pw"] == [0.2, 1, 0.9] and lv["maxStep"] <= 0.02 + 1e-6, "each deck's power from the levels, every value moved at most 0.02 a frame (%s, %s)" % (lv["pw"], lv["maxStep"]))
        check(lv["layers"] == [31, 32, 33, 34, 35, 36, 37, -1], "the hive's atlas layers handed to the terrain (%s)" % lv["layers"])
        check(lv["frag"], "the terrain shader carries the living-hall uniforms")
        fr = lv["front"]
        check(fr["peak"] > 0.5 and fr["maxFront"] > 1 and fr["maxInnerStep"] <= 0.2 + 1e-6 and fr["maxIStep"] <= 0.05 + 1e-6,
              "a beat sends a front out along the veins; its strength and the veins' within the light rule (%s)" % fr)
        wv = lv["wave"]
        check(wv["took"] is True and wv["none"] == [False] * 3 and wv["at"] == [0, 0, 0] and 5.6 <= wv["after15"] <= 6.1 and wv["k"] == 1 and wv["others"] == 0,
              "a machine's wave runs out through its deck's veins from where it stands, on that deck alone (%s)" % {k: wv[k] for k in ("took", "none", "at", "after15", "k", "others")})
        check(wv["kind"] is True and 0.3 <= wv["fading"] <= 0.5 and wv["at2"] == [5, 0.5, -2] and 4 <= wv["fast"] <= 5.1 and wv["badly"] == [False, False],
              "... a kind sends one from a place of its own frame; the last fades first, none is faster than an eye can follow (%s)"
              % {k: wv[k] for k in ("kind", "fading", "at2", "fast", "badly")})
        check(wv["end"] == [-1000, 0] and wv["step"] <= 0.2001 and wv["top"] == 1, "... and is gone at the deck's far end, never moved by more than 0.2 a frame (%s)" % {k: wv[k] for k in ("end", "step", "top")})
        check(lv["sheenLow"]["min"] == 0 and lv["sheenBack"] == 1 and lv["maxSheenStep"] <= 0.05 + 1e-6,
              "the cheap level while frames stay slow and back after, only through stepSheen (%s, %s, max %s)" % (lv["sheenLow"], lv["sheenBack"], lv["maxSheenStep"]))
        check(lv["tone"] == 0.4, "the factory's grade kept through stepTone (a poisoned value repaired: %s)" % lv["tone"])
        check(lv["pick"] == {"max": 7, "pos": [1, 2, 3]} and lv["pickNull"] is None, "hub.pickDevice(ray, 7) forwards to the device manager (%s)" % lv["pick"])
    mp = res["map"]
    if not bad("the map layer", mp):
        L = mp["layers"]
        check(L[1]["halls"] == ["hall1"] and sorted(L[2]["halls"]) == ["hall2", "landing2"] and L[3]["halls"] == ["hall3"] and L[0]["halls"] == [],
              "the per-deck layer: each deck's halls only (%s)" % [x["halls"] for x in L])
        check(L[1]["stairs"] == ["stair12>2", "ramp>0"] and L[2]["stairs"] == ["stair12>1"] and L[3]["stairs"] == [] and L[0]["stairs"] == ["ramp>1"],
              "the stair runs on the decks they join, with the deck each leads to (%s)" % [x["stairs"] for x in L])
        check(all("column" in L[d]["wells"] for d in (1, 2, 3)) and "light" in L[1]["wells"] and "column" not in L[0]["wells"],
              "the Vital Column on every deck, the light-shaft on the Fold (%s)" % [x["wells"] for x in L])
        check(L[2]["plaques"] >= 2 and "stair12@2>1:-1,0" in mp["junctions"] and "hall1@1:1,0" in mp["junctions"],
              "plaques where passages meet named rooms, a stair's naming the deck it leads to (%s)" % mp["junctions"])
        check(mp["markerY"] == [86, 75, 64, None], "a deck's marker height is its feet (%s)" % mp["markerY"])
        d = mp["draw"]
        check(d["hive"] == "hs" and d["fills"] >= 4 and "The Sanguine Works - deck 2" in d["title"] and any("up to The Fold" in s for s in d["stairText"])
              and d["on"] == [False, False, True, False] and not d["hidden"],
              "the map draws the chosen deck of a visited hive: halls, stairs (with where they lead), the deck's name, its button lit (%s)" % d)
        check(mp["unvisited"] is None, "a hive never entered shows no decks (it is your map)")
        mk = mp["marker"]
        check(mk["sent"] and mk["sent"].get("y") == 75 and mk["kept"]["y"] == 75 and mp["markerDeck"] == 2,
              "a right-click on a shown deck sets the marker on that deck, its height sent and kept, the marker naming its deck (%s, deck %s)" % (mk, mp["markerDeck"]))
        check(mp["markerOut"] is not None and "y" not in mp["markerOut"], "outside the hive a marker carries no height (%s)" % mp["markerOut"])
        tl = mp.get("towerLabels") or {}
        check(sorted(tl.get("texts", [])) == ["down to The Engine Deck", "up to The Fold"] and tl.get("distinct") == 2 and tl.get("xs") == 1,
              "a stair tower serving two runs from one footprint gets one label: its two lines one over the other, never written on each other (%s)" % tl)
        ed, nl, cr = mp.get("edgeLabels") or [], mp.get("nearLabels") or {}, mp.get("crowdLabels") or {}
        check(len(ed) == 4 and all(e == {"on": 0, "titles": 1, "up": 2, "down": 2} for e in ed),
              "a stair by the hive's edge: its label keeps out of the deck's own title, and both towers are labelled at every scale (%s)" % ed)
        check(nl == {"on": 0, "titles": 1, "up": 2, "down": 2}, "two stair towers side by side are both labelled, the second's label put where there is room (%s)" % nl)
        check(cr.get("on") == 0 and 3 <= cr.get("up", 0) < 9 and cr.get("up") == cr.get("down"), "nine towers in a row 96 px long, each label 144 px wide: three of them find room - over, under, beside - and none is written over another (%s)" % cr)
    j = res["junk"]
    if not bad("junk", j):
        check(all(j["rejected"]), "junk plans are refused (%s)" % j["rejected"])
        bo = j["bounded"] or {}
        check(bo.get("halls") == 512 and bo.get("runs") == ["r:2"] and bo.get("decks") == [[1, 80, 90]] and bo.get("wells") == 0 and bo.get("buds") == [1]
              and bo.get("stations") == [0], "a plan's lists bounded, its numbers finite, its boxes sorted (%s)" % bo)
        wi = j.get("wild") or {}
        runs = dict((s.split(":")[0], s.split(":")[1:]) for s in wi.get("runs", []))
        check(runs.get("far") == ["2", "1"] and "gone" not in runs and int(runs.get("zig", ["0", "9999"])[1]) <= 600 and wi.get("dense", 99999) <= 1300,
              "a wild run point is dropped, a run wholly outside the hive dropped, a zigzag cut at 600 m: no run of more than ~1200 dense points (%s)" % wi)
        check(wi.get("huge") == [-48, 75, -48, 128, 80, 128] and wi.get("buds") == 0 and wi.get("tanks") == 0 and j.get("wideExt"),
              "a box a million wide is clipped to the hive's room, a bud far off dropped, a tank's bay 60 wide refused, an extent a billion wide refused (%s, %s)" % (wi, j.get("wideExt")))
        check(j["farDecks"] == [1], "a deck far off its surface - 4 km down, 3 km up - is refused (%s)" % j["farDecks"])
        check(not j["errs"] and not j["nan"], "junk never throws or makes NaN anywhere in the hub (%s)" % j["errs"][:5])
    hp = res["heap"]
    if not bad("heap", hp):
        check(hp["perCall"] is not None and hp["perCall"] < 4, "the culling's frame makes nothing: its update, visible, hides and deckSeen (%s bytes a round)" % hp["perCall"])
    hl = res["heapLive"]
    if not bad("heapLive", hl):
        check(hl["caps"] == 1 and hl["capsAfter"] == 1 and hl["walkers"] == 1, "the living hall's frame measured with a capsule in flight and a woman walking (%s)" % hl)
        # (it makes no object, array or typed array; what V8 may still box of a number stays well inside CLIENT 0.4's budget
        # of 256 bytes a frame for all the device visuals: about 1 byte a round is what it measures)
        check(hl["noMoves"] is not None and hl["noMoves"] <= 96 and hl["moves"] is not None and hl["moves"] <= 96,
              "the living hall's frame makes nothing but what V8 may box, within CLIENT 0.4's budget: the network, the levels, sparks, "
              "a capsule (%s bytes a round), a pending move walking (%s; at most 96 of the 256)" % (hl["noMoves"], hl["moves"]))
    check(not res.get("errsFinal"), "no part of the hub failed (%s)" % res.get("errsFinal"))
    # the words
    words()


def words():
    from test_hollow import FORBIDDEN
    from test_hollow_lines import SEXUAL
    prefix = re.compile(r"\b(?:%s)\w*" % "|".join(re.escape(w) for w in sorted(FORBIDDEN, key=len, reverse=True)), re.I)
    whole = re.compile(r"\b(?:%s)\b" % "|".join(re.escape(w) for w in sorted(SEXUAL, key=len, reverse=True)), re.I)
    hits = []
    for rel in NEW_FILES:
        with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as f:
            txt = f.read()
        for rx in (prefix, whole, re.compile(r"\bcaul\b|\bwomb|\bgestat|\bhatch(?:ing|es)?\b|\bembryo|\bfoetus|\bfetus", re.I)):
            for mm in rx.finditer(txt):
                hits.append("%s: %s" % (rel, txt[max(0, mm.start() - 30):mm.end() + 20].replace("\n", " ")))
    check(not hits, "the new files pass the word scans and never reach for gestation (%s)" % hits[:5])


if __name__ == "__main__":
    sys.exit(main())

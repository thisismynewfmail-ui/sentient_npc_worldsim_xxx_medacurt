// Scenes of the Ways' movers and loading arms (web/js/hollow/ways_movers.js, ways_arms.js): a stand-in hall as plan data, and
// where to look at it from. Imported by the Ways' gallery (scenes(), ride()); run by itself it draws them:
//
//   NODE_PATH=... node tools/ways_scenes_movers.mjs --out <dir outside the repository> [--port 8863] [--only name,name]
//        [--size 960x640] [--overlay <dir of kind_*.js / pose_*.js>]
//
// writes one picture a view, a film strip a machine (an arm taking what it made and hanging it on the slot that passes),
// report.json (draws, triangles, script ms, browser errors). Exit 1 on a browser error, 2 on a refused path.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

export const FLOOR = 40;
const HIVE = 'g1', X1 = 40, Z1 = 22, Y1 = 53;
const MACHINES = [['orrery', 5, 'haem'], ['loom', 13, 'plates'], ['spinneret', 21, 'clotsilk'], ['palate', 29, 'gel']];
// the hall: four machines in a row facing the rail (as high over them and as far before them as in a real Sanguine Hall), a raised belt on the back wall, small throats, a bucket rope, two screws
export function scenes() {
  const y = FLOOR, rail = y + 9.3, zr = 8.4;
  const ways = [
    { id: 'd2.hall.rail', m: 'rack', deck: 2, decks: [2], loop: true, pts: [[2, rail, 2.5, 1.5], [37, rail, 2.5, 1.5], [37, rail, zr, 1.5], [2, rail, zr, 1.5]], pitch: 2, rock: [],
      mix: [['haem', 5], ['gel', 3], ['clotsilk', 2], ['plates', 2], ['food', 2], ['salt', 1]], k: 0.9, st: [] },
    { id: 'd2.hall.belt', m: 'belt', deck: 2, decks: [2], loop: false, pts: [[-2, y + 3, 20.9, 0], [38.6, y + 3, 20.9, 0.8], [38.6, y + 3, 4, 0]], pitch: 1.6, rock: [[0, 2]], mix: [['plates', 3], ['gems', 2], ['clotsilk', 2]], k: 0.7, st: [] },
    { id: 'd2.hall.rope', m: 'rope', deck: 2, decks: [2], loop: true, pts: [[4, y + 11, 12, 2], [35, y + 11, 12, 2], [35, y + 11, 17, 2], [4, y + 11, 17, 2]], pitch: 2.6, rock: [], mix: [['salt', 1]], k: 0.8,
      st: [{ id: 'l', s: 6, dev: null, do: 'load', res: ['salt'], p: null }, { id: 'd', s: 24, dev: null, do: 'drop', res: ['salt'], p: null }] },
    { id: 'd2.hall.screw.a', m: 'auger', deck: 2, decks: [2], loop: false, pts: [[36.2, y + 0.3, 18.4, 0], [36.2, y + 8.6, 18.4, 0]], pitch: 0.7, rock: [], mix: [['salt', 1]], k: 0.35, st: [] },
    { id: 'd2.hall.screw.b', m: 'auger', deck: 2, decks: [2], loop: false, pts: [[37.4, y + 0.3, 16.6, 0], [37.4, y + 8.6, 16.6, 0]], pitch: 0.7, rock: [], mix: [['resin', 1]], k: 0.35, st: [] },
    { id: 'd2.hall.post', m: 'post', deck: 2, decks: [2], loop: false, pts: [[0.6, y + 3.4, 2, 0], [0.6, y + 3.4, 20.5, 0.5], [20, y + 3.9, 21.2, 0]], pitch: 7, rock: [], mix: [['serum', 1], ['lumen', 1], ['designs', 1]], k: 6, st: [] },
  ];
  const devs = MACHINES.map(([kind, x], i) => ({ kind, dev: HIVE + ':' + kind + ':' + i, pos: [x, y, 13], f: 0 }));
  // (each machine's station: on the rail's near side, a metre to the side its product comes out)
  const at = (x) => { const L = 35 + 5.9 + 35 + 5.9 - 6 * (2 - Math.PI / 2); return ((37 - 1.5 - x) + (35 - 3) + (5.9 - 3) + 1.5 * Math.PI) % L; };
  MACHINES.forEach(([kind, x, res], i) => {
    const sx = x + 0.5 + (kind === 'orrery' || kind === 'palate' ? 1.2 : kind === 'spinneret' ? -1.2 : 0);
    ways[0].st.push({ id: 'st' + i, s: at(sx), dev: kind + ':' + i, do: 'both', res: [res], p: [sx, rail, zr], stand: null, arm: kind === 'spinneret' ? 'hook' : 'claw' });
  });
  const plan = { t: 'hollow', kind: 'plan', hive: HIVE, gen: 2, rot: 0, surf: 90, ext: [-4, -4, X1 + 4, Z1 + 4], decks: [{ id: 2, y0: FLOOR, y1: Y1 }], wells: [], portals: [], stations: [], tanks: [], buds: [],
    halls: [{ id: 'coil', name: 'Coil Hall', deck: 2, kind: 'hall', box: [0, FLOOR, 0, X1 - 1, Y1 - 1, Z1 - 1] }],
    runs: [{ id: 'r1', type: 'haem', deck: 2, decks: [2], r: 0.12, pts: [[1, y + 4.6, 21.5], [20, y + 4.6, 21.5], [39, y + 4.6, 21.5]] }, { id: 'r2', type: 'water', deck: 2, decks: [2], r: 0.12, pts: [[1, y + 5.4, 21.5], [39, y + 5.4, 21.5]] }], ways };
  const live = { t: 'hollow', kind: 'ways', hive: HIVE, q: { haem: 14, gel: 12, clotsilk: 12, plates: 13, food: 13, salt: 16, resin: 14, gems: 14, serum: 15, lumen: 15, designs: 12 }, ride: [],
    w: { 'd2.hall.rail': [0, 0.9, 0.9, 1, 'run'], 'd2.hall.belt': [0, 0.7, 0.7, 1, 'run'], 'd2.hall.rope': [0, 0.8, 0.8, 1, 'run'], 'd2.hall.screw.a': [0, 0.3, 0.3, 1, 'run'], 'd2.hall.screw.b': [0, 0.3, 0.3, 1, 'run'], 'd2.hall.post': [0, 6, 6, 1, 'run'] } };
  const levels = { t: 'hollow', kind: 'levels', hive: HIVE, pw: [1, 1, 1], tq: 0.8, sap: 0.7, water: 0.7, pneuma: 0.8, haem: 0.8, gel: 0.6, serum: 0.6, resin: 0.6 };
  const V = (name, from, to, o = {}) => Object.assign({ name, from, to, fov: 50 }, o);
  const views = [
    V('hall', [2, y + 3.2, 1.2], [26, y + 4.2, 16], { fov: 66 }), V('rope_far', [2.2, y + 1.7, 20], [30, y + 9, 13], { fov: 62 }), V('rope_near', [16, y + 8.2, 9.4], [22, y + 10.2, 12.6]),
    V('rope_tip', [22.5, y + 8.5, 15], [27.8, y + 10.1, 12]), V('screws_near', [34, y + 1.7, 15.2], [36.9, y + 2.6, 17.9]), V('screws_far', [22, y + 1.7, 11], [37, y + 5, 18]),
    V('belt_near', [15.4, y + 3.9, 18.7], [18.4, y + 2.9, 20.9]), V('belt_under', [24, y + 1.7, 17.6], [28, y + 3.2, 20.9]), V('post_near', [2.4, y + 3.1, 8.2], [0.6, y + 3.4, 9.8]), V('arm_close', [9.4, y + 4.6, 8.4], [6.9, y + 5.4, 10], { fov: 60 }), V('hand_close', [8.5, y + 3.1, 9.4], [6.6, y + 3.7, 10.8], { fov: 45 }), V('arm_high', [11, y + 6.4, 5.6], [6.8, y + 6.6, 9.4], { fov: 60 }), V('hatch', [2.6, y + 3.7, 18.4], [0.1, y + 3.1, 20.9]), V('pack', [4.9, y + 1.9, 7.6], [3.3, y + 1.2, 5.5], { fov: 40 }), V('pump', [6.4, y + 4.4, 19.8], [8.2, y + 5, 21.5]),
  ];
  const strips = MACHINES.map(([kind, x, res], i) => {
    const side = kind === 'palate' || kind === 'orrery' ? 1 : kind === 'spinneret' ? -1 : 0;
    return { name: 'arm_' + kind, st: i, res, from: [x + 0.5 + (side || 1) * 6.6, y + 3.2, 7.4], to: [x + 0.5 + side * 0.2, y + 4.7, 11], fov: 72 };
  });
  return { hive: HIVE, floor: FLOOR, plan, live, levels, devs, views, strips, room: [X1, Y1, Z1] };
}
// the live message with a machine's goods named onto slot k of the rail
export function ride(S, k, res) { return Object.assign({}, S.live, { ride: [['d2.hall.rail', k, res, 1]] }); }

// ============================================================================================== in the page
async function pageSetup({ S, data, w, h }) {
  const THREE = await import('three');
  const HUB = await import('/js/hollow/index.js'), BX = await import('/js/hollow/biomech.js');
  const { setReg } = await import('/js/reg.js');
  const icons = await import('/js/icons.js');
  icons.installIcons();
  setReg({ clothes: data.clothes, items: data.items, blocks: data.blocks });
  const H = 128, chunks = new Map(), reg = { blocks: data.blocks, items: data.items, clothes: data.clothes };
  const idOf = (n) => Math.max(0, reg.blocks.findIndex((b) => b && b.name === n)), idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const chunkAt = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); let c = chunks.get(k); if (!c) { c = { cx: x >> 4, cz: z >> 4, key: k, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {}, meshes: [], dirty: false }; chunks.set(k, c); } return c; };
  const C3 = () => new THREE.Color();
  const shared = { uDaylight: { value: 0.12 }, uMinLight: { value: 0.12 }, uFogNear: { value: 60 }, uFogFar: { value: 110 }, uHaze: { value: 0.002 }, uCut: { value: 9999 }, uAmbColor: { value: C3().setRGB(0.06, 0.08, 0.1) },
    uSunColor: { value: C3().setRGB(0.02, 0.02, 0.03) }, uSunDir: { value: new THREE.Vector3(0.3, 0.8, -0.3).normalize() }, uFogColor: { value: C3().setRGB(0.015, 0.02, 0.02) }, uFogSun: { value: C3() }, uHazeDir: { value: new THREE.Vector3(0, 1, 0) } };
  const world = { chunks, listeners: [], loading: new Set(), materials: { shared }, chunk: (x, z) => chunks.get(x + ',' + z), get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c && y >= 0 && y < H ? c.ids[idx(x, y, z)] : -1; },
    getMeta() { return 0; }, getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; }, lightAt() { return [0, 14]; }, setCenter() {}, update() {} };
  const deckId = idOf('hollow_deck'), [X1, Y1, Z1] = S.room;
  for (let x = -1; x <= X1; x++) for (let z = -1; z <= Z1; z++) for (let y = S.floor - 1; y <= Y1; y++) if (x < 0 || z < 0 || x === X1 || z === Z1 || y === S.floor - 1 || y === Y1) { const c = chunkAt(x, z); c.ids[idx(x, y, z)] = deckId; }
  S.devs.forEach((d, i) => { const c = chunkAt(d.pos[0], d.pos[2]), k = idx(...d.pos); c.ids[k] = idOf('hdev_' + d.kind); c.tiles[String(k)] = { type: 'hdev', kind: d.kind, dev: d.dev, v: 1, f: d.f, occ: ['p' + i], lk: [data.looks[i % data.looks.length]], pw: 0.9, st: { on: 1, tray: 3, run: 1 }, cfg: {} }; });
  const canvas = document.getElementById('g'), renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setPixelRatio(1); renderer.setSize(w, h, false); renderer.info.autoReset = false;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, w / h, 0.05, 400);
  scene.background = new THREE.Color(0.008, 0.012, 0.012);
  scene.add(new THREE.AmbientLight(0xbfe8d0, 1.5));
  const lamp = new THREE.DirectionalLight(0xcff5dd, 0.55); lamp.position.set(3, 8, -4); scene.add(lamp);
  const wall = new THREE.MeshLambertMaterial({ color: 0x3a3532, side: THREE.BackSide }), floorM = new THREE.MeshLambertMaterial({ color: 0x1b1f1d });
  const room = new THREE.Mesh(new THREE.BoxGeometry(X1, Y1 - S.floor, Z1), wall); room.position.set(X1 / 2, (S.floor + Y1) / 2, Z1 / 2); scene.add(room);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(X1, Z1).rotateX(-Math.PI / 2), floorM); fl.position.set(X1 / 2, S.floor + 0.004, Z1 / 2); scene.add(fl);
  const game = { scene, camera: cam, renderer, world, reg, entities: { map: new Map(), apps: new Map(), rt: 0, kick() { return false; } }, admin: { cutAt: () => Infinity, camOn: false }, ui: { find: () => null, notify() {}, isOpen: () => false },
    player: { pos: [0, 0, 0], id: 'gallery' }, link: { send() {} }, audio: null, settings: { graphics: {}, gameplay: {}, controls: { keys: {} } }, env: { daylight: 0.12, clock: { tod: 0.5 } }, hives: [], on() { return () => {}; }, openWin() { return null; } };
  const hub = new HUB.Hollow(game); game.hollow = hub;
  for (const c of chunks.values()) { hub.devices.onChunk(c); hub._chunkTiles(c); }
  cam.position.set(...S.views[0].from);
  hub.onMsg(S.plan); hub.onMsg(S.levels); hub.onMsg(S.live);
  if (hub.conduits) hub.conduits.buildNow();
  const M = hub.movers || hub.ways, G = window.__M = { errors: [], hub, M };
  if (hub.movers) hub.movers.buildNow();
  // a plain stand-in for the rail and its racks (the Ways' own part draws them in the game), so that the arms have something to hang on
  let racks = null, frame = null;
  if (hub.movers) {
    const W = hub.movers.hives.get(S.hive).by.get('d2.hall.rail'), Bn = hub.movers.m;
    for (const k of [-0.14, 0.14]) { const m = new THREE.Mesh(BX.sweep(hub.movers._line(W, 0, W.len, 0.5, k, 0.05), 0.05, { radial: 5, segs: 3, maxSegs: 320, q: 1 }), Bn.bone); m.userData.dv = hub.movers.lit; m.onBeforeRender = hub.movers.ribs.mesh.onBeforeRender; scene.add(m); }
    const parts = [];
    for (const x of [-0.42, 0.42]) for (const z of [-0.3, 0.3]) parts.push(BX.sweep([[0, 0, 0], [x * 0.7, -0.5, z * 0.7], [x, -0.8, z], [x, -1.9, z]], 0.02, { radial: 4, nseg: 6, q: 1 }));
    for (const y of [-1.05, -1.48, -1.9]) parts.push(new THREE.BoxGeometry(0.9, 0.03, 0.64).translate(0, y, 0));
    const N = W.slots; racks = new THREE.InstancedMesh(BX.mergeX(parts), Bn.chitin, N); racks.userData.dv = hub.movers.lit; racks.onBeforeRender = hub.movers.ribs.mesh.onBeforeRender; racks.frustumCulled = false; scene.add(racks);
    const gm = hub.movers.flasks.mesh; frame = new THREE.InstancedMesh(gm.geometry, gm.material, N * 6); frame.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * 18), 3); frame.userData.dv = hub.movers.gdv; frame.onBeforeRender = gm.onBeforeRender; frame.frustumCulled = false; scene.add(frame);
    const MV = await import('/js/hollow/ways_movers.js'), Mx = new THREE.Matrix4(), Q = new Float64Array(8), qz = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), sc = new THREE.Vector3(), col = new THREE.Color();
    G.racks = () => {
      let n = 0, c = 0;
      for (let k = 0; k < N; k++) {
        const own = W.ride[k] && !W.hold[k];
        if (W.gap[k] && !own) continue;
        Q[0] = (k * W.pitch + W.L[6]) % W.len; MV.pathAtQ(W.path, Q);
        const a = Math.atan2(-Q[6], Q[4]); qz.setFromAxisAngle(up, a);
        racks.setMatrixAt(n++, Mx.compose(P.set(Q[1], Q[2], Q[3]), qz, one));
        const g = MV.GOODS[own ? W.rideName[k] : W.name[k]] || MV.GOODS.crate, m = own ? 2 : 4 + (k % 3);
        for (let j = 0; j < m; j++) { const x = ((j % 3) - 1) * 0.27, y = j < 3 ? -1.1 : -1.55; P.set(Q[1] + Math.cos(a) * x, Q[2] + y, Q[3] - Math.sin(a) * x); frame.setMatrixAt(c, Mx.compose(P, qz, sc.set(g.w, g.h, g.w))); col.setRGB(...g.c); col.convertLinearToSRGB && 0; frame.setColorAt(c++, col); }
      }
      racks.count = n; frame.count = c; racks.instanceMatrix.needsUpdate = true; frame.instanceMatrix.needsUpdate = true; frame.instanceColor.needsUpdate = true;
    };
  } else G.racks = () => {};
  G.look = (v) => { cam.fov = v.fov || 50; cam.updateProjectionMatrix(); cam.position.set(...v.from); cam.lookAt(...v.to); cam.updateMatrixWorld(); };
  // a plain wooden woman, walking with a full back-rack: what the chores' body gives the movers is only her chest's joint
  if (hub.movers) {
    const px = 1.66 / 32, body = new THREE.Group(), cloth = new THREE.MeshLambertMaterial({ color: 0x2b2f3a }), skin = new THREE.MeshLambertMaterial({ color: 0x9a7a66 }), hair = new THREE.MeshLambertMaterial({ color: 0x1a1412 });
    const box = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); body.add(b); return b; };
    for (const k of [-1, 1]) { box(3.4, 12, 3.6, k * 1.9, 6, k * 1.2, cloth); box(2.8, 11, 3, k * 5.1, 17.5, 0, cloth); }
    box(7.6, 11.4, 4, 0, 17.7, 0, cloth); box(7, 7, 7, 0, 27, 0, skin); box(7.4, 5, 7.4, 0, 28.4, 0.5, hair);
    const chest = new THREE.Object3D(); chest.position.set(0, 12, 0); body.add(chest);
    body.scale.setScalar(px); body.position.set(3.2, S.floor, 5.4); body.rotation.y = 0.5; body.updateMatrixWorld(true); scene.add(body);
    game.entities.map.set('drone', { pos: [3.2, S.floor, 5.4], last: { type: 'npc', tend: { k: 'orrery', j: 'haul' } }, model: { s: px, j: { chest }, B: { chestH: 11, chestD: 4 }, _co: { n: 0 } } });
  }
  G.ms = [];
  G.step = (n, dt = 1 / 30) => { for (let i = 0; i < n; i++) { hub.update(dt, cam); } };
  G.draw = () => { G.racks(); renderer.info.reset(); renderer.render(scene, cam); };
  G.png = () => canvas.toDataURL('image/png');
  // what the movers alone cost in the view as it stands
  G.cost = () => {
    const V = hub.movers; if (!V) return null;
    const vis = []; scene.children.forEach((o) => { vis.push(o.visible); o.visible = o === V.group || !!o.isLight; });
    renderer.info.reset(); renderer.render(scene, cam); const r = { draws: renderer.info.render.calls, tris: renderer.info.render.triangles };
    scene.children.forEach((o, i) => { o.visible = vis[i]; });
    const t = []; for (let i = 0; i < 240; i++) { const a = performance.now(); V.update(1 / 60, cam); t.push(performance.now() - a); } t.sort((a, b) => a - b);
    return Object.assign(r, { ms50: +t[120].toFixed(3), ms95: +t[228].toFixed(3), errors: V.errors, arms: V.stats.arms, n: V.pools.map((p) => p.mesh.count) });
  };
  G.arm = (i) => { const h = hub.movers.hives.get(S.hive), A = h.arms.find((a) => a.st.id === 'st' + i); return A && A.arm ? { a: A.arm.a, leg: A.arm.leg, jobs: A.arm.jobs.length, got: !!A.arm.got, off: A.arm.n[7], G: A.st.s } : { none: true, dev: !!(A && A.dev) }; };
  G.pick = (i) => { const h = hub.movers.hives.get(S.hive), A = h.arms.find((a) => a.st.id === 'st' + i), W = A.W; let best = -1, bd = 1e9; for (let k = 0; k < W.slots; k++) { const o = ((A.st.s - k * W.pitch - W.L[6]) % W.len + W.len) % W.len; if (o > 2.6 && o < bd) { bd = o; best = k; } } return best; };
  for (const v of S.views.concat(S.strips)) { G.look(v); G.step(60); }
  G.programs = renderer.info.programs.length;
  return { kinds: S.devs.map((d) => !!hub.deviceAt(...d.pos)), arms: S.strips.map((s, i) => (hub.movers ? G.arm(i) : null)) };
}

const PY = String.raw`
import json, random, sys
sys.path.insert(0, sys.argv[1])
from sentient.world import blocks as B
from sentient.items import clothing as C
from sentient.items import items as I
from sentient.life.npc import make_npc, NPC
from sentient.hollow import devices as D
rng = random.Random(7)
looks = [D.look_of_app(NPC(make_npc(rng, "g%d" % i, None, None, culture=c, sex="f", age=a, wealth_tier=2)).appearance()) for i, (c, a) in enumerate([("neo", 24), ("elder", 31), ("hearth", 37), ("neo", 42)])]
print(json.dumps({"blocks": B.client_registry(), "clothes": C.client_templates(), "items": I.client_registry(), "looks": looks}))
`;
async function main() {
  const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
  const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), out = typeof args.out === 'string' ? path.resolve(args.out) : null;
  const inside = (p) => { let d = p; while (!fs.existsSync(d)) d = path.dirname(d); for (d = fs.realpathSync(d); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) return true; return false; };
  if (!out || inside(out)) { process.stderr.write('ways_scenes_movers: refused: give --out a directory outside the repository\n'); process.exit(2); }
  fs.mkdirSync(out, { recursive: true });
  const [w, h] = String(args.size || '960x640').split('x').map(Number), only = typeof args.only === 'string' ? new Set(args.only.split(',')) : null, over = typeof args.overlay === 'string' ? path.resolve(args.overlay) : null;
  const r = spawnSync('python3', ['-B', '-c', PY, ROOT], { cwd: ROOT, encoding: 'utf8', maxBuffer: 256 << 20, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  if (r.status !== 0) throw new Error(r.stderr);
  const data = JSON.parse(r.stdout), web = path.join(ROOT, 'web'), T = { '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json', '.svg': 'image/svg+xml' };
  const PAGE = '<!DOCTYPE html><html><head><meta charset="utf-8"><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script></head><body style="margin:0;background:#000"><canvas id="g"></canvas></body></html>';
  const srv = http.createServer((q, s) => {
    const u = decodeURIComponent(new URL(q.url, 'http://x').pathname);
    if (u === '/') { s.writeHead(200, { 'content-type': 'text/html' }); s.end(PAGE); return; }
    if (u === '/favicon.ico') { s.writeHead(204); s.end(); return; }
    let f = path.normalize(path.join(web, u));
    if (over && /\/(kind|pose)_\w+\.js$/.test(u) && fs.existsSync(path.join(over, path.basename(u)))) f = path.join(over, path.basename(u));
    else if (!f.startsWith(web) || !fs.existsSync(f)) { s.writeHead(404); s.end(); return; }
    s.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(s);
  });
  await new Promise((ok, bad) => { srv.once('error', bad); srv.listen(+(args.port || 8863), '127.0.0.1', ok); });
  const { chromium } = createRequire(import.meta.url)('playwright');
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] });
  const errors = [], report = { views: {}, strips: {} };
  try {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    page.on('console', (m) => { if (/GL Driver Message|KHR_parallel_shader_compile/.test(m.text())) return; if (m.type() === 'error' || m.type() === 'warning') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push('pageerror: ' + String((e && e.stack) || e).slice(0, 600)));
    await page.goto('http://127.0.0.1:' + (args.port || 8863) + '/');
    const S = scenes();
    report.setup = await page.evaluate(pageSetup, { S, data, w, h });
    const save = (n, png) => { const f = path.join(out, n + '.png'); fs.writeFileSync(f, Buffer.from(png.split(',')[1], 'base64')); console.log(f); };
    for (const v of S.views) {
      if (only && !only.has(v.name)) continue;
      const o = await page.evaluate((x) => { const G = window.__M; G.look(x); G.step(40); G.draw(); const png = G.png(); return { png, cost: G.cost() }; }, v);
      save(v.name, o.png); report.views[v.name] = o.cost;
    }
    for (const v of S.strips) {
      if (only && !only.has(v.name)) continue;
      // the machine has made a piece: the server names it onto a slot a few metres short of the station; eight looks at the move
      const k = await page.evaluate(([x, S1]) => { const G = window.__M; G.look(x); const A = G.hub.movers.hives.get(S1.hive).arms.find((a) => a.st.id === 'st' + x.st); for (let i = 0; i < 40; i++) { A.feed = 99; G.step(10); if (A.arm && A.arm.leg < 0 && !A.arm.jobs.length) break; } const k = G.pick(x.st); G.hub.onMsg(Object.assign({}, S1.live, { w: {}, ride: [['d2.hall.rail', k, x.res, 1]] })); for (let i = 0; i < 200 && !(A.arm && A.arm.leg >= 0); i++) G.step(1); return k; }, [v, S]);
      const cells = [];
      for (let i = 0; i < 9; i++) cells.push(await page.evaluate((i) => { const G = window.__M; G.step(i ? 14 : 5); G.draw(); return { png: G.png(), a: i }; }, i));
      const state = await page.evaluate((i) => window.__M.arm(i), v.st);
      report.strips[v.name] = { k, state };
      const png = await page.evaluate(async ([list, w, h]) => {
        const c = document.createElement('canvas'); c.width = w * 3 / 2; c.height = h * 3 / 2; const x = c.getContext('2d');
        for (let i = 0; i < list.length; i++) { const im = new Image(); im.src = list[i]; await im.decode(); x.drawImage(im, (i % 3) * w / 2, Math.floor(i / 3) * h / 2, w / 2, h / 2); }
        return c.toDataURL('image/png');
      }, [cells.map((c) => c.png), w, h]);
      save(v.name + '_strip', png); save(v.name, cells[4].png);
    }
  } finally { await browser.close(); srv.close(); }
  report.errors = errors;
  fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify(report));
  if (errors.length) process.exit(1);
}
if (process.argv[1] && fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url))) main().catch((e) => { process.stderr.write(String((e && e.stack) || e) + '\n'); process.exit(3); });

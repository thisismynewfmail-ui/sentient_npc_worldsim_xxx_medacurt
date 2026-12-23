// mood_bench.mjs: the moods' volume built over a real hive without a picture: how long a slice takes, what a frame costs and leaves behind, and the decks
// seen from above in their light:  WEB=<web> node --expose-gc --import ./gl/three_hook.mjs mood_bench.mjs <world.bin> <data.json> <out prefix> x,y,z [v1]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { polyfill, readPlace } from './client.mjs';
import { writePng } from './gl/png.mjs';
polyfill(64, 64); globalThis.self = { postMessage() {} }; globalThis.Worker = class { postMessage() {} terminate() {} };
const mod = (p) => import(pathToFileURL(path.join(process.env.WEB, 'js', p)).href), THREE = await import('three');
const { World } = await mod('world.js'), { Mood } = await mod('hollow/mood.js'), { Decks } = await mod('hollow/decks.js'), { buildBlockTextures } = await mod('textures.js'), { Emitter } = await mod('util.js');
const [, , place, dataF, out, at] = process.argv, data = JSON.parse(fs.readFileSync(dataF, 'utf8')), P = at.split(',').map(Number);
(await mod('shapes.js')).setup(data.registry.blocks);
const game = new Emitter(); Object.assign(game, { reg: data.registry, hives: data.hives || [], settings: { graphics: {} }, link: { send() {}, on() {} } });
const world = game.world = new World(game); world.viewDist = 7; world.init(data.registry, buildBlockTextures(data.registry.blocks, []), new THREE.Scene()); world._schedule = () => {};
for (const [k, p] of readPlace(place)) { const [a, b] = k.split(',').map(Number); if (Math.hypot(a * 16 - P[0], b * 16 - P[2]) < 140) world._ingest(a, b, p.buffer.slice(p.byteOffset, p.byteOffset + p.length)); }
const hub = { conduits: null, devices: null }; hub.decks = new Decks(game, hub); if (data.plan) hub.decks.onPlan(data.plan);
const M = new Mood(game, hub), cam = { position: new THREE.Vector3(...P) }, ms = [];
const c0 = process.cpuUsage().user;
for (let i = 0; i < 2000; i++) { const a = performance.now(); M.update(1 / 60, cam); ms.push(performance.now() - a); if (M.vol && M.on >= 1) break; }
if (!M.vol) { console.log('no volume', M._fails); process.exit(1); }
console.log("cpu of the build", ((process.cpuUsage().user - c0) / 1000).toFixed(0) + " ms");
const v = M.vol, bs = ms.filter((x) => x > 0.5).sort((a, b) => a - b);
console.log('volume', v.w, v.h, v.d, (v.data.length / 1e6).toFixed(2) + ' MB', 'frames of building', bs.length, 'sum', bs.reduce((a, b) => a + b, 0).toFixed(0) + ' ms', 'median', bs[bs.length >> 1].toFixed(2), 'longest', bs[bs.length - 1].toFixed(2), 'unseen chunks', v.unseen);
for (let i = 0; i < 40000; i++) { cam.position.x = P[0] + Math.sin(i * 0.01); M.update(1 / 60, cam); }
globalThis.gc && gc(); const h0 = process.memoryUsage().heapUsed, t0 = performance.now();
for (let i = 0; i < 4000; i++) { cam.position.x = P[0] + Math.sin(i * 0.01); M.update(1 / 60, cam); }
const t1 = performance.now(), h1 = process.memoryUsage().heapUsed; console.log('a frame', ((t1 - t0) / 4000 * 1000).toFixed(1) + ' us', 'left behind', ((h1 - h0) / 4000).toFixed(1) + ' bytes');
// the decks from above: the fill and a little of the lamps
v.f.filter((y, i, a) => a.indexOf(y) === i).forEach((y0, q) => {
  const K = 6, W = v.w * K, H = v.d * K, img = new Uint8Array(W * H * 4).fill(255), y = y0 + 1 - v.o[1], N = v.w * v.h * v.d * 4;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const c = ((i / K) | 0) + v.w * (y + v.h * ((j / K) | 0)), id = world.get(v.o[0] + ((i / K) | 0), v.o[1] + y, v.o[2] + ((j / K) | 0)), op = id > 0 && data.registry.blocks[id].opaque, o = (j * W + i) * 4;
    for (let e = 0; e < 3; e++) img[o + e] = op ? 14 : Math.min(255, v.data[N + c * 4 + e] * 1.1 + v.data[c * 4 + e] * 0.55); }
  writePng(`${out}_${q + 1}.png`, W, H, img);
});
process.exit(0);

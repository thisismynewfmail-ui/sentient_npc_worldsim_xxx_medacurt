// uplight.mjs: how much of each hall's light something hanging in the air gets, by its height over the floor, and how dark the vault behind it is
//   WEB=<web> node --import ./gl/three_hook.mjs uplight.mjs <world.bin> <data.json> x,y,z [rack light 0..1]     (the light is moodLight's, on a face turned sideways; the vault: the block over it, facing down)
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { polyfill, readPlace } from './client.mjs';
polyfill(64, 64); globalThis.self = { postMessage() {} }; globalThis.Worker = class { postMessage() {} terminate() {} };
const mod = (p) => import(pathToFileURL(path.join(process.env.WEB, 'js', p)).href), THREE = await import('three');
const { World } = await mod('world.js'), { Mood, MOODS } = await mod('hollow/mood.js'), { Decks } = await mod('hollow/decks.js'), { buildBlockTextures } = await mod('textures.js'), { Emitter } = await mod('util.js'), { T } = await mod('shapes.js');
const [, , place, dataF, at, rack] = process.argv, data = JSON.parse(fs.readFileSync(dataF, 'utf8')), P = at.split(',').map(Number), own = +(rack || 0);
(await mod('shapes.js')).setup(data.registry.blocks);
const game = new Emitter(); Object.assign(game, { reg: data.registry, hives: data.hives || [], settings: { graphics: {} }, link: { send() {}, on() {} } });
const w = game.world = new World(game); w.viewDist = 7; w.init(data.registry, buildBlockTextures(data.registry.blocks, []), new THREE.Scene()); w._schedule = () => {};
for (const [k, p] of readPlace(place)) { const [a, b] = k.split(',').map(Number); if (Math.hypot(a * 16 - P[0], b * 16 - P[2]) < 140) w._ingest(a, b, p.buffer.slice(p.byteOffset, p.byteOffset + p.length)); }
const hub = { conduits: null, devices: null }; hub.decks = new Decks(game, hub); hub.decks.onPlan(data.plan);
const M = new Mood(game, hub), cam = { position: new THREE.Vector3(...P) };
for (let i = 0; i < 3000 && !(M.vol && M.on >= 1); i++) M.update(1 / 60, cam);
const plan = hub.decks.planAt(P[0], P[2], 30), ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const lum = (c) => c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722;
// (air: a thing hanging there, drawn by bmat.js: with moodUp; a block of the vault: without)
function light(x, y, z, ny, floor, least, air) {
  const s = M.at(x, y, z); if (!s) return null;
  const blk = Math.max(least, w.lightAt(x, y, z)[1] / 15), h = y - floor, fx = M._fx(x, y, z), top = Math.max(s[0], s[1], s[2]), near = 0.35 * ss(0.5, 0.82, blk);
  let k = blk ** 4 * 5.5; if (fx === 5) k *= (0.34 + 0.9 * Math.exp(-Math.max(0, h - 1.8) * 0.42)) * (1.25 - 0.6 * Math.abs(ny));
  const hi = 1 - 0.7 * ss(2.4, 8, h), f = 1.9 * hi * (0.7 + 0.3 * ny), o = [0, 1, 2].map((i) => (s[i] + (top - s[i]) * near) * k + s[4 + i] * f);
  if (air && HAS_UP) { const g = fx === 5 ? 0.34 + 0.9 * Math.exp(-Math.max(0, h - 1.8) * 0.42) : 1, u = g * (fx === 1 ? 0.48 : 0.36) * ss(1.9, 3.1, h) * (fx === 8 ? 1 - ss(13, 18, h) : 1 - ss(10, 13, h)) * (0.8 - 0.6 * ny); for (let i = 0; i < 3; i++) o[i] += (s[i] * 0.6 + top * 0.4) * u; }
  return lum(o);
}
const HAS_UP = (await mod('hollow/mood.js')).MOOD_GLSL.includes('vec3 moodUp(');
const med = (a, q = 0.5) => (a.length ? a.sort((p, r) => p - r)[Math.min(a.length - 1, Math.floor(a.length * q))] : NaN), f3 = (v) => (Number.isNaN(v) ? '   - ' : v.toFixed(3));
const HS = [1.3, 2.8, 4.5, 6.5, 8.5];
console.log('hall                 vault | ' + HS.map((h) => 'at ' + h + ' m: median, darkest tenth').join(' | ') + ' | vault: median');
for (const h of plan.halls) {
  if (h.deck < 1 || /alcove|corridor|shaft/.test(h.kind)) continue;
  const b = h.box, at2 = HS.map(() => []), vault = [], tall = [], floor = plan.byDeck[h.deck].y0;
  for (let x = b[0]; x <= b[3]; x++) for (let z = b[2]; z <= b[5]; z++) {
    if (h.kind === 'throat') { const r = Math.hypot(x + 0.5 - M.vol.c[0], z + 0.5 - M.vol.c[1]); if (r < 26 || r > 30) continue; }
    const op = (y) => { const i = w.get(x, y, z); return i >= 0 && !T.opaque[i]; };
    let y0 = b[1]; while (y0 < b[4] && !op(y0)) y0++;
    let top = y0; while (top <= b[4] + 3 && op(top)) top++;
    const H = top - y0; if (H < 3) continue;
    tall.push(H); { const v = light(x + 0.5, top - 0.5, z + 0.5, -1, floor, 0); if (v !== null) vault.push(v); }
    HS.forEach((q, i) => { if (q < H - 0.2) { const v = light(x + 0.5, y0 + q, z + 0.5, 0, floor, q > 3 ? own : 0, q > 3); if (v !== null) at2[i].push(v); } });
  }
  if (!tall.length) continue;
  console.log(h.id.padEnd(20), String(med(tall, 0.9)).padStart(4), ' |', at2.map((a) => f3(med(a)) + ' ' + f3(med(a, 0.1))).join(' | '), '|', f3(med(vault)));
}
process.exit(0);

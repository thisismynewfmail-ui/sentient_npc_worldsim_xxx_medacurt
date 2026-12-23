// column.mjs <world.bin> <data.json> x,z [y0 y1]: the blocks of one column of a dumped place, top down
import fs from 'node:fs';
import { readPlace } from './client.mjs';
const [, , place, dataF, at, y0, y1] = process.argv, d = JSON.parse(fs.readFileSync(dataF, 'utf8')), [x, z] = at.split(',').map(Number);
const { polyfill } = await import('./client.mjs'); polyfill(8, 8); globalThis.self = { postMessage() {} }; globalThis.Worker = class { postMessage() {} terminate() {} };
const { pathToFileURL } = await import('node:url'), path = await import('node:path'), mod = (p) => import(pathToFileURL(path.join(process.env.WEB, 'js', p)).href), THREE = await import('three');
(await mod('shapes.js')).setup(d.registry.blocks);
const { World } = await mod('world.js'), { buildBlockTextures } = await mod('textures.js'), { Emitter } = await mod('util.js'), game = new Emitter(); Object.assign(game, { reg: d.registry, hives: [], settings: { graphics: {} }, link: { send() {}, on() {} } });
const w = game.world = new World(game); w.viewDist = 7; w.init(d.registry, buildBlockTextures(d.registry.blocks, []), new THREE.Scene()); w._schedule = () => {};
for (const [k, p] of readPlace(place)) { const [a, b] = k.split(',').map(Number); if (a === x >> 4 && b === z >> 4) w._ingest(a, b, p.buffer.slice(p.byteOffset, p.byteOffset + p.length)); }
let run = null; const out = [];
for (let y = +(y1 || 100); y >= +(y0 || 40); y--) { const n = d.registry.blocks[w.get(x, y, z)]?.name; if (n !== run) { out.push(y + ' ' + n); run = n; } }
console.log(out.join(' | ')); process.exit(0);

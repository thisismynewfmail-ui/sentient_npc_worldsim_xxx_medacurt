// scan.mjs <world.bin> <data.json> x0,y0,z0,x1,y1,z1 [x|z]: a dumped place's blocks in a box, one section per step along the axis (x: slices of x, seen along it), a letter a block
import fs from 'node:fs';
import { readPlace, polyfill } from './client.mjs';
const [, , place, dataF, box, ax] = process.argv, d = JSON.parse(fs.readFileSync(dataF, 'utf8')), b = box.split(',').map(Number);
polyfill(8, 8); globalThis.self = { postMessage() {} }; globalThis.Worker = class { postMessage() {} terminate() {} };
const { pathToFileURL } = await import('node:url'), path = await import('node:path'), mod = (p) => import(pathToFileURL(path.join(process.env.WEB, 'js', p)).href), THREE = await import('three');
(await mod('shapes.js')).setup(d.registry.blocks);
const { World } = await mod('world.js'), { buildBlockTextures } = await mod('textures.js'), { Emitter } = await mod('util.js'), game = new Emitter(); Object.assign(game, { reg: d.registry, hives: [], settings: { graphics: {} }, link: { send() {}, on() {} } });
const w = game.world = new World(game); w.viewDist = 7; w.init(d.registry, buildBlockTextures(d.registry.blocks, []), new THREE.Scene()); w._schedule = () => {};
for (const [k, p] of readPlace(place)) { const [a, c] = k.split(',').map(Number); if (a >= b[0] >> 4 && a <= b[3] >> 4 && c >= b[2] >> 4 && c <= b[5] >> 4) w._ingest(a, c, p.buffer.slice(p.byteOffset, p.byteOffset + p.length)); }
const key = {}, names = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'; let n = 0;
const L = (x, y, z) => { const q = d.registry.blocks[w.get(x, y, z)]?.name || '?'; if (q === 'air') return '.'; if (!(q in key)) key[q] = names[n++] || '*'; return key[q]; };
const s = ax === 'x' ? [b[0], b[3]] : [b[2], b[5]];
for (let i = s[0]; i <= s[1]; i++) { console.log((ax === 'x' ? 'x ' : 'z ') + i); for (let y = b[4]; y >= b[1]; y--) { let r = ''; if (ax === 'x') for (let z = b[2]; z <= b[5]; z++) r += L(i, y, z); else for (let x = b[0]; x <= b[3]; x++) r += L(x, y, i); console.log(String(y).padStart(3), r); } }
console.log(JSON.stringify(key)); process.exit(0);

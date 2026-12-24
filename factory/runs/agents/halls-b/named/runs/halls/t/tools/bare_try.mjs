// bare_try.mjs <repo's tests folder> <web folder> <data folder> [halls] [map]: the "no bare room" measure alone, with and without the architecture
import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [tests, web, data, halls, map] = process.argv.slice(2), J = await import(pathToFileURL(path.join(tests, 'hollow_halls_judge.mjs')).href), B = await import(pathToFileURL(path.join(tests, 'hollow_halls_bare.mjs')).href);
const S = J.stage(web), at = (f) => import(S.url + '/js/' + f);
globalThis.window = globalThis.window || { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
const M = { THREE: await import(S.url + '/three_plain.mjs') }; M.shapes = await at('shapes.js'); M.world = await at('world.js'); M.hub = await at('hollow/index.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js'); M.bmat = await at('hollow/bmat.js');
try { M.halls = await at('hollow/halls.js'); } catch { M.halls = null; }
const D = J.load(data), K = new J.Keep(M, D), things = new Set([1, 2, 6, 7, 8, 9, 13]);
const airy = (m) => !!(m.userData && m.userData.air) || /(^|[:_ -])(haze|corona|mist|dust|beam|air|glowSoft)([:_ -]|$)/.test(m.name || '');
const want = halls && halls !== 'all' ? new Set(halls.split(',')) : null;
let t = performance.now(); const before = B.bareRooms(K, D, [], { things, airy, halls: want, map: !!map }), t0 = performance.now() - t;
let after = {}, t1 = 0, n = 0;
if (M.halls) {
  const game = J.makeGame(M, D), { hub, part } = J.makePart(M, game); hub.onMsg(D.meta.plan);
  const cam = game.camera, P = hub.decks.list[0]; if (want && part.only !== undefined) part.only = want;
  const near = P.halls.filter((h) => !want || want.has(h.id)), aim = (h) => { cam.position.set((h.box[0] + h.box[3] + 1) / 2, h.box[1] + 1.62, (h.box[2] + h.box[5] + 1) / 2); cam.lookAt(cam.position.x + 5, cam.position.y, cam.position.z); cam.updateMatrixWorld(true); };
  aim(near[0]); for (let i = 0; i < 8; i++) { hub.decks.update(cam); part.update(1 / 60, cam); await new Promise((r) => setTimeout(r, 15)); }
  for (const h of near) { aim(h); hub.decks.update(cam); part.buildNow(); part.update(1 / 60, cam); }
  const meshes = J.meshesOf(part.group); t = performance.now(); after = B.bareRooms(K, D, meshes, { things, airy, halls: want, map: !!map }); t1 = performance.now() - t; n = meshes.length;
}
console.log(`before ${Math.round(t0)} ms, after ${Math.round(t1)} ms (${n} meshes), ${Object.keys(before).length} rooms`);
const p = (v) => String(Math.round(v * 100)).padStart(3);
for (const [id, b] of Object.entries(before).sort((x, y) => ((after[y[0]] || y[1]).all - (after[x[0]] || x[1]).all))) { const a = after[id] || b; console.log(`${id.padEnd(22)} ${b.kind.padEnd(9)} before ${p(b.all)} = w ${p(b.wall)} f ${p(b.floor)} c ${p(b.ceiling)} | after ${p(a.all)} = w ${p(a.wall)} f ${p(a.floor)} c ${p(a.ceiling)} | worst ${p(a.worst)} ${a.from} ${a.at}`); if (map) for (const m of a.maps) console.log(m.join('\n')); }
S.done();

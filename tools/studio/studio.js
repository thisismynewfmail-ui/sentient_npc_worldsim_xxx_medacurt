// The studio's page (tools/studio/shoot.mjs): a scene of chunks written by Python (scene.py) drawn with the game's own world -
// its mesher, its shaders, its sky and light - and nothing else of the game, so a building or a set of furniture can be looked
// at a few seconds after it was changed.
import * as THREE from 'three';
import { World } from '/web/js/world.js';
import { Environment } from '/web/js/env.js';
import { setup, T } from '/web/js/shapes.js';
import { buildBlockTextures } from '/web/js/textures.js';
import { CreatureModel } from '/web/js/models.js';

const canvas = document.getElementById('c');
let renderer = null, scene, camera, world, env, game;

async function load(url) {
  const reg = await (await fetch('/reg.json')).json();
  setup(reg.blocks);
  const gl = canvas.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true });
  renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(60, 1, 0.05, 1200);
  game = { reg, renderer, settings: { graphics: { sun_shadows: true, clouds: true } }, player: { pos: [0, 70, 0] }, emit() {}, camera, scene };
  world = game.world = new World(game);
  world.viewDist = 40;
  world.init(reg, buildBlockTextures(reg.blocks, reg.stations), scene);
  world._load = async () => {};
  env = game.env = new Environment(game);
  env.init(scene, camera); env.skyLift = 44;      // (the sky of the taller worlds)
  const buf = await (await fetch(url)).arrayBuffer(), dv = new DataView(buf);
  const n = dv.getUint32(0, true);
  let o = 4;
  for (let i = 0; i < n; i++) { const l = dv.getUint32(o, true); world._ingest(0, 0, buf.slice(o + 4, o + 4 + l)); o += 4 + l; }
  let sx = 0, sz = 0;
  for (const c of world.chunks.values()) { sx += c.cx; sz += c.cz; }
  world.center = [Math.round(sx / n), Math.round(sz / n)];
  await settle();
  return { chunks: n, blocks: T.n, faces: [...world.chunks.values()].reduce((a, c) => a + (c.faces || 0), 0) };
}
// until every chunk that can be meshed is
async function settle() {
  for (let i = 0; i < 1200; i++) {
    world._schedule();
    let left = 0;
    for (const c of world.chunks.values()) if (c.meshing || (c.dirty && world._neighboursReady(c))) left++;
    if (!left) return;
    await new Promise((r) => setTimeout(r, 25));
  }
}
// animals in a picture: s.beasts [{sp, at: [x, y, z], yaw, anim, speed, air, sex, size, id, t (seconds it has been at it), light}]
let herd = [];
function animals(list) {
  for (const m of herd) { scene.remove(m.group); m.dispose(); }
  herd = (list || []).flatMap((b, i) => {
    try { return [animal(b, i)]; } catch (e) { console.error(b.sp, String(e.stack || e).split('\n').slice(0, 5).join(' | ')); return []; }
  });
}
function animal(b, i) {
    const d = game.reg.species[b.sp]; if (!d) throw new Error('no such animal: ' + b.sp);
    const q = { sp: b.sp, model: d.model, w: d.w, h: d.h, coat: b.coat || d.color, size: b.size || 1, sex: b.sex || (i % 2 ? 'f' : 'm'), id: b.id || 'c' + (i * 7 + 3), anim: b.anim || 'idle', speed: b.speed || 0, air: b.air, hostile: b.hostile, dead: b.dead, kn: b.kn };
    const m = new CreatureModel(q); m.t = i * 1.7;
    for (let k = 0; k < (b.t || 1.2) * 20; k++) m.update(0.05, q, {});
    if (m.setLight) m.setLight(b.light ?? 1);
    m.group.position.set(...b.at); m.group.rotation.y = b.yaw || 0; scene.add(m.group); return m;
}
// s: { eye, look, fov, tod (0..1: 0.5 noon), w, h, season, cloud, rain, snow (depth 0..), wet, under (the eye is under water), temp, night lamps..., cut }
async function shot(s) {
  const w = s.w || 1280, h = s.h || 720;
  renderer.setPixelRatio(1);
  renderer.setSize(w, h, false);
  canvas.style.width = w + 'px'; canvas.style.height = h + 'px';
  camera.aspect = w / h; camera.fov = s.fov || 60; camera.updateProjectionMatrix();
  camera.position.set(...s.eye); camera.lookAt(...s.look); camera.updateMatrixWorld();
  world.viewDist = s.view || 40;
  game.settings.graphics.sun_shadows = s.shadows !== false;
  game.player.pos = s.look;
  env.setClock({ tod: s.tod ?? 0.42, scale: 1, paused: true, season: s.season || 'summer', season_p: 0.4 });
  const v = Array(16).fill(s.snow || 0);
  env.weather = null;
  env.setWeather({ cloud: s.cloud ?? 0.35, kind: s.falling || 'none', precip: s.falling ? 0.8 : 0, speed: 3, wind: [1, 0.3], fog: s.fog || 0, storm: s.storm || 0, temp: 14, snow: s.snow || 0, wet: s.wet || 0,
    snowf: { x0: 0, z0: 0, G: 16, cell: 4096, v, gen: 3 } });
  for (const c of world.chunks.values()) if (c.nearMeshes) for (const m of c.nearMeshes) m.visible = (s.far ? false : true) !== m.userData.lod;
  animals(s.beasts);
  game.underwater = !!s.under; env.sea = null; if (s.temp !== undefined) env.weather.temp = s.temp;
  env.time = s.time ?? 3.3; if (env.air) env.air.fresh = true, env.air.t = 0; if (s.live) for (let i = 0; i < s.live * 20; i++) env.update(0.05, camera.position);
  env.update(0.016, camera.position); env.shadows.t = 0; env.update(0.016, camera.position);
  world.materials.shared.uCut.value = s.cut ?? 9999;
  for (let i = 0; i < 2; i++) { env.sun.lookAt(camera.position); renderer.render(scene, camera); }
  return renderer.info.render.triangles;
}
window.STUDIO = { load, shot, settle, get world() { return world; }, get game() { return game; } };
window.READY = true;

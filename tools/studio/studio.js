// The studio's page (tools/studio/shoot.mjs): a scene of chunks written by Python (scene.py) drawn with the game's own world -
// its mesher, its shaders, its sky and light - and nothing else of the game, so a building or a set of furniture can be looked
// at a few seconds after it was changed.
import * as THREE from 'three';
import { World } from '/web/js/world.js';
import { Environment } from '/web/js/env.js';
import { setup, T } from '/web/js/shapes.js';
import { buildBlockTextures } from '/web/js/textures.js';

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
// s: { eye, look, fov, tod (0..1: 0.5 noon), w, h, season, cloud, rain, snow (depth 0..), wet, night lamps..., cut }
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
  env.time = s.time ?? 3.3;
  env.update(0.016, camera.position); env.shadows.t = 0; env.update(0.016, camera.position);
  world.materials.shared.uCut.value = s.cut ?? 9999;
  for (let i = 0; i < 2; i++) { env.sun.lookAt(camera.position); renderer.render(scene, camera); }
  return renderer.info.render.triangles;
}
window.STUDIO = { load, shot, settle, get world() { return world; }, get game() { return game; } };
window.READY = true;

// Pictures of the Hollow's harrow-ship, its tethers and its effects (web/js/hollow/ufo.js, tether.js, fx.js), drawn by
// the real modules in headless Chromium on a small stage of their own (a flat world, the terrain's haze, day or night
// light like env.js's) with real people from the server's generator:
//
//   node tools/hollow_ufo_gallery.mjs [--out <dir>] [--port 8829] [--only ship_day,fx]
//
// Sheets (one PNG each): ship_day (cruising near, from below, from above, hovering with the beam lifting someone),
// ship_far (300 m and 700 m away in the haze, by day and by night), ship_night, ship_landed (landed with its legs out,
// unloading down its ramp, coming down), tethers (taut, slack, slung; a harvest frame's feed tubes; crown cables to a
// loom's desk and to a dynamo's axle; a memory loom's needles; a tether at night), devices (the frame's tubes from the front
// and the side, the loom's cables, the needles - larger) and fx (every effect at its peak); --only debug draws the frame's
// tubes with the person left out (to see where they run).
// Starts the server on its own port for the client's files and registry; prints any browser errors.
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');   // the preinstalled Playwright (found via NODE_PATH)

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return a;
}, []));
const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname));
const port = +(args.port || 8829);
const SCRATCH = '/tmp/claude-0/s/700943689241/scratchpad';
const out = path.resolve(args.out || (fs.existsSync(SCRATCH) ? path.join(SCRATCH, 'shots', 'ufo') : path.join(ROOT, '.shots', 'ufo')));
fs.mkdirSync(out, { recursive: true });
const data = fs.mkdtempSync(path.join(os.tmpdir(), 'hollow-gallery-'));
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// grown-ups from the server's own generator, in their everyday clothes
const PY = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.life.npc import make_npc, NPC
rng = random.Random(11)
out = []
for i, (sex, age, cult) in enumerate([("f", 27, "neo"), ("m", 36, "neo"), ("f", 34, "elder"), ("f", 23, "neo")]):
    d = make_npc(rng, "g%d" % i, None, None, culture=cult, sex=sex, age=age, wealth_tier=2)
    n = NPC(d)
    n.outfit = d["wardrobe"]["casual"]
    out.append(n.appearance())
print(json.dumps(out))
`;

const SHEETS = {
  ship_day: { cols: 2, w: 960, h: 600, shots: ['cruise_near', 'cruise_below', 'cruise_top', 'beam_day'] },
  ship_far: { cols: 2, w: 960, h: 600, shots: ['far300_day', 'far700_day', 'far300_night', 'far700_night'] },
  ship_night: { cols: 2, w: 960, h: 600, shots: ['cruise_night', 'beam_night', 'landed_night', 'unload_night'] },
  ship_landed: { cols: 2, w: 960, h: 600, shots: ['landed_day', 'unload_day', 'descend_day', 'landed_low'] },
  tethers: { cols: 4, w: 480, h: 540, shots: ['tether_taut', 'tether_slack', 'tether_sling', 'tether_night', 'frame_tubes', 'crown_loom', 'crown_wheel', 'memory_needles'] },
  devices: { cols: 2, w: 960, h: 600, shots: ['frame_tubes', 'frame_side', 'crown_loom', 'memory_needles'] },
  debug: { cols: 2, w: 960, h: 600, shots: ['frame_xray', 'frame_xray_front'] },
  fx: { cols: 4, w: 480, h: 400, shots: ['fx_strip', 'fx_shed', 'fx_mask', 'fx_gem', 'fx_stun', 'fx_mark', 'fx_crack', 'fx_pulse', 'fx_land', 'fx_chord', 'fx_beam_on', 'fx_screech'] },
};

// ------------------------------------------------------------------------------------------------ in the page
const HARNESS = String.raw`
const THREE = await import('three');
const reg = window.__HGDATA.reg, people = window.__HGDATA.people;
(await import('/js/models.js')).initModels(reg);
const SH = await import('/js/shapes.js');
SH.setup(reg.blocks);
const { HumanModel, PERSON_LIGHT } = await import('/js/person.js');
const { UfoView } = await import('/js/hollow/ufo.js');
const { Tethers } = await import('/js/hollow/tether.js');
const { HollowFx, radialTex } = await import('/js/hollow/fx.js');
document.body.innerHTML = '';
document.body.style.margin = '0';
document.body.style.background = '#222';
const canvas = document.createElement('canvas');
canvas.width = 1920; canvas.height = 1200;
canvas.style.cssText = 'position:fixed;left:0;top:0;width:1920px;height:1200px';
document.body.appendChild(canvas);
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setScissorTest(true);
const note = document.createElement('div');
note.style.cssText = 'position:fixed;left:0;top:0;width:1920px;height:1200px;font:13px monospace;color:#fff;pointer-events:none;text-shadow:0 0 3px #000';
document.body.appendChild(note);
const G = 60;                                        // the ground's height
const stoneId = Math.max(1, reg.blocks.findIndex((b) => b && b.name === 'stone'));
const checker = (() => {
  const d = new Uint8Array(4 * 4 * 4);
  for (let i = 0; i < 16; i++) { const c = ((i % 4) + Math.floor(i / 4)) % 2 ? 255 : 228; d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = c; d[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, 4, 4); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(500, 500); t.magFilter = THREE.NearestFilter; t.needsUpdate = true;
  return t;
})();

// a stage: the sky's colour and the haze (as env.js sets them), the scene lights, the ground, a mock game and the hub's parts
function stage(o = {}) {
  const night = !!o.night;
  const sky = night ? [0.04, 0.05, 0.09] : [0.7, 0.79, 0.88];
  const scene = new THREE.Scene();
  scene.background = new THREE.Color().setRGB(sky[0], sky[1], sky[2], THREE.SRGBColorSpace);
  const U = { uFogColor: { value: new THREE.Color(sky[0], sky[1], sky[2]) }, uFogSun: { value: new THREE.Color(night ? 0 : 0.08, night ? 0 : 0.05, night ? 0 : 0.02) },
    uHazeDir: { value: new THREE.Vector3(0.4, 0.5, 0.3).normalize() }, uHaze: { value: o.haze ?? 0.0016 }, uFogNear: { value: 260 }, uFogFar: { value: 520 },
    uSunDir: { value: new THREE.Vector3(0.45, 0.75, 0.35).normalize() } };
  const day = night ? 0 : 1;
  const amb = new THREE.AmbientLight(night ? 0xb8c4ff : 0xfffaf0, 0.5 + day * 0.45);
  const hemi = new THREE.HemisphereLight(0xdde8ff, 0x6a5a48, 0.15 + day * 0.35);
  const sun = new THREE.DirectionalLight(night ? 0x9fb0ff : 0xfff2dd, night ? 0.12 : 1.0);
  sun.position.copy(U.uSunDir.value).multiplyScalar(100);
  scene.add(amb, hemi, sun, sun.target);
  PERSON_LIGHT.uDirect.value = night ? 0.08 : 0.75;
  PERSON_LIGHT.uSunDir.value.copy(U.uSunDir.value);
  PERSON_LIGHT.uAmbColor.value.setRGB(night ? 0.45 : 0.78, night ? 0.5 : 0.84, night ? 0.75 : 0.95);
  const groundMat = new THREE.MeshLambertMaterial({ color: night ? 0x3d4a3a : 0x6f8f55, map: checker });
  groundMat.onBeforeCompile = (sh) => {
    sh.uniforms.uHzColor = U.uFogColor; sh.uniforms.uHzHaze = U.uHaze; sh.uniforms.uNear = U.uFogNear; sh.uniforms.uFar = U.uFogFar;
    sh.vertexShader = 'varying vec3 vHzView;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n\tvHzView = mvPosition.xyz;');
    sh.fragmentShader = 'uniform vec3 uHzColor;\nuniform float uHzHaze, uNear, uFar;\nvarying vec3 vHzView;\n' + sh.fragmentShader.replace('#include <fog_fragment>',
      '{ float d = length(vHzView); float hz = max((1.0 - exp(-d * uHzHaze)) * 0.88, smoothstep(uNear, uFar, d)); gl_FragColor.rgb = mix(gl_FragColor.rgb, uHzColor, hz); }');
  };
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), groundMat);
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = G;
  scene.add(ground);
  // a few stones for scale (and to see the haze on)
  const stoneMat = new THREE.MeshLambertMaterial({ color: night ? 0x3a3a3a : 0x8a8a84 });
  for (let i = 0; i < 40; i++) {
    const a = i * 2.39996, r = 30 + (i * 37) % 700;
    const b = new THREE.Mesh(new THREE.BoxGeometry(3 + (i % 3) * 2, 3 + (i % 5) * 3, 3 + (i % 4) * 2), stoneMat);
    b.position.set(Math.cos(a) * r, G + b.geometry.parameters.height / 2, Math.sin(a) * r);
    scene.add(b);
  }
  const world = { get: (x, y, z) => (y < G ? stoneId : 0), getMeta: () => 0, getTile: (x, y, z) => (o.tiles && o.tiles[x + ',' + y + ',' + z]) || null,
    lightAt: () => [15, 0], materials: { shared: U } };
  const ents = { map: new Map() };
  const cam = new THREE.PerspectiveCamera(o.fov || 60, 1.6, 0.05, 1200);
  const game = { scene, camera: cam, world, entities: ents, audio: null, admin: null, env: { daylight: day }, renderer, reg };
  const hub = {};
  hub.ufos = new UfoView(game, hub);
  hub.tethers = new Tethers(game, hub);
  hub.fx = new HollowFx(game, hub);
  return { scene, game, hub, cam, U, ents, world, night, t: 0 };
}
function person(S, id, app, p, yaw, snap = {}) {
  const model = new HumanModel(app);
  const obj = new THREE.Group();
  obj.add(model.group);
  S.scene.add(obj);
  const e = { id, type: 'npc', obj, model, pos: p.slice(), yaw, last: Object.assign({ id, type: 'npc', anim: 'idle', p: p.slice(), yaw }, snap), dist: 8 };
  S.ents.map.set(id, e);
  return e;
}
function ship(S, id, p, yaw, snap) {
  const obj = new THREE.Group();
  S.scene.add(obj);
  const s = Object.assign({ id, type: 'ufo', p: p.slice(), yaw, st: 'cruise', beam: 0, bt: null, lights: 1 }, snap);
  const model = S.hub.ufos.makeModel(s);
  obj.add(model.group);
  const e = { id, type: 'ufo', obj, model, pos: p.slice(), yaw, last: s };
  S.ents.map.set(id, e);
  return e;
}
// one frame of the game for everything on the stage (entities first, then the hub, as game.js has it)
function frame(S, dt, move) {
  S.t += dt;
  if (move) move(S.t);
  for (const e of S.ents.map.values()) {
    e.obj.position.set(e.pos[0], e.pos[1], e.pos[2]);
    e.obj.rotation.y = e.yaw;
    e.dist = S.cam.position.distanceTo(e.obj.position);
    if (e.type === 'ufo') { e.last.p = e.pos.slice(); e.model.update(dt, e.last, {}); continue; }
    e.model.setLight(S.night ? 0.14 : 1.0, 0);
    e.model.update(dt, Object.assign({}, e.last, { speed: 0, yaw: e.yaw }), { worldPos: e.obj.position.clone(), far: false, ground: () => 0 });
  }
  S.scene.updateMatrixWorld(true);
  S.hub.ufos.update(dt, S.cam);
  S.hub.tethers.update(dt, S.cam);
  S.hub.fx.update(dt, S.cam);
}
function run(S, secs, move) { const n = Math.round(secs * 60); for (let i = 0; i < n; i++) frame(S, 1 / 60, move); }
function look(S, from, at) { S.cam.position.set(from[0], from[1], from[2]); S.cam.lookAt(at[0], at[1], at[2]); S.cam.updateMatrixWorld(); }
function free(S) {
  S.hub.fx.dispose(); S.hub.tethers.dispose(); S.hub.ufos.dispose();
  for (const e of S.ents.map.values()) { if (e.model && e.model.dispose) e.model.dispose(); }
  S.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => m.dispose()); });
}
function standIn(S, geo, color, p, opts = {}) {
  const m = new THREE.Mesh(geo, new THREE.MeshPhongMaterial(Object.assign({ color, specular: 0x334433, shininess: 30 }, opts)));
  m.position.set(p[0], p[1], p[2]);
  S.scene.add(m);
  return m;
}

const SHOTS = {
  // ---------------------------------------------------------------- the ship
  cruise_near(S) {
    const e = ship(S, 'u1', [0, G + 40, 0], 0.5, { st: 'cruise' });
    run(S, 2.0, (t) => { e.pos[0] = -Math.sin(0.5) * 14 * t; e.pos[2] = -Math.cos(0.5) * 14 * t; });
    const p = e.pos;
    look(S, [p[0] + 13, p[1] - 3.5, p[2] + 11], [p[0], p[1] + 0.3, p[2]]);
    run(S, 1 / 60, (t) => { e.pos[0] = -Math.sin(0.5) * 14 * t; e.pos[2] = -Math.cos(0.5) * 14 * t; });
  },
  cruise_below(S) {
    const e = ship(S, 'u1', [0, G + 14, 0], 0.2, { st: 'hover' });
    run(S, 1.5);
    look(S, [6, G + 1.7, 7], [0, G + 13.5, 0]);
    run(S, 1 / 60);
  },
  cruise_top(S) {
    const e = ship(S, 'u1', [0, G + 30, 0], 2.4, { st: 'hover' });
    run(S, 1.5);
    look(S, [9, G + 38, 9], [0, G + 30.3, 0]);
    run(S, 1 / 60);
  },
  beam_day(S) { beamShot(S); },
  beam_night(S) { beamShot(S); },
  cruise_night(S) {
    const e = ship(S, 'u1', [0, G + 30, 0], 0.9, { st: 'cruise' });
    run(S, 1.5, (t) => { e.pos[2] = -14 * t; });
    const p = e.pos;
    look(S, [p[0] + 16, p[1] - 6, p[2] + 14], [p[0], p[1], p[2]]);
    run(S, 1 / 60, (t) => { e.pos[2] = -14 * t; });
  },
  far300_day(S) { farShot(S, 300); },
  far700_day(S) { farShot(S, 700); },
  far300_night(S) { farShot(S, 300); },
  far700_night(S) { farShot(S, 700); },
  landed_day(S) { landShot(S, 'landed', [14, G + 4, 12]); },
  unload_day(S) { landShot(S, 'unload', [6, G + 3, -14]); },
  descend_day(S) {
    const e = ship(S, 'u1', [0, G + 9, 0], 0.3, { st: 'descend' });
    run(S, 1.2, (t) => { e.pos[1] = G + 9 - t * 2; });
    look(S, [15, G + 3, 12], [0, G + 5, 0]);
    run(S, 1 / 60, (t) => { e.pos[1] = G + 9 - t * 2; });
  },
  landed_low(S) {
    // set down 1.2 m too low by the server: the hull stands up on its legs anyway
    ship(S, 'u1', [0, G + 1.25, 0], 0.8, { st: 'landed' });
    run(S, 3);
    look(S, [-9, G + 1.4, 11], [0, G + 2, 0]);
    run(S, 1 / 60);
  },
  landed_night(S) { landShot(S, 'landed', [14, G + 4, 12]); },
  unload_night(S) { landShot(S, 'unload', [6, G + 3, -14]); },
  // ---------------------------------------------------------------- tethers
  tether_taut(S) { tetherShot(S, 3.5, 3.0, 0); },
  tether_slack(S) { tetherShot(S, 1.7, 3.0, 0); },
  tether_sling(S) { tetherShot(S, 2.6, 3.0, 1); },
  tether_night(S) { tetherShot(S, 2.4, 3.0, 0); },
  frame_tubes(S) { frameShot(S, [2.3, G + 1.7, 2.8]); },
  frame_side(S) { frameShot(S, [2.6, G + 1.4, 0.6]); },
  frame_xray(S) { frameShot(S, [2.6, G + 1.4, 0.6]); for (const e of S.ents.map.values()) if (e.model) e.model.group.visible = false; },
  frame_xray_front(S) { frameShot(S, [0.5, G + 1.5, 3.2]); for (const e of S.ents.map.values()) if (e.model) e.model.group.visible = false; },
  crown_loom(S) {
    const A = [0, G, 0], f = 2;
    person(S, 'c1', people[2], [0.5, G + 0.625, 0.5], Math.PI, { sit: true, anim: 'type', crown: [1, 0.8], hold: { k: 'loom', m: 'work', at: A, f } });
    standIn(S, new THREE.BoxGeometry(1.0, 0.85, 0.9), 0x2b2a26, [0.5, G + 0.425, 1.5]);
    standIn(S, new THREE.BoxGeometry(0.16, 0.16, 0.16), 0x101414, [0.5, G + 0.95, 1.5]);
    standIn(S, new THREE.BoxGeometry(0.5, 0.6, 0.5), 0x3b3a35, [0.5, G + 0.3, 0.5]);
    run(S, 2.5);
    look(S, [2.6, G + 1.9, 2.2], [0.5, G + 1.1, 0.9]);
    run(S, 1 / 60);
  },
  crown_wheel(S) {
    const A = [0, G + 3, 0], f = 0;
    person(S, 'c1', people[3], [0.5, G, 0.5], 0, { crown: [1, 0.2], hold: { k: 'wheel', m: 'walk', at: A, f, sp: 1 } });
    const ax = standIn(S, new THREE.CylinderGeometry(0.22, 0.22, 3, 8), 0x22262a, [0.5, G + 3.5, 0.5]);
    ax.rotation.z = Math.PI / 2;
    run(S, 2.5);
    look(S, [3.2, G + 2.1, 3.0], [0.5, G + 2.2, 0.5]);
    run(S, 1 / 60);
  },
  memory_needles(S) {
    const A = [0, G, 0], f = 2;
    // (seated low: the memory loom's own pose, reclined with the head back, is person.js's)
    person(S, 'c1', people[0], [0.5, G + 0.18, 0.5], Math.PI, { sit: true, hold: { k: 'memory', m: 'relive', at: A, f } });
    const ring = standIn(S, new THREE.TorusGeometry(0.3, 0.025, 6, 32), 0xbfe8ff, [0.5, G + 1.62, 0.5 - 0.05], { emissive: 0x335566 });
    ring.rotation.x = Math.PI / 2;
    standIn(S, new THREE.BoxGeometry(0.6, 0.5, 0.6), 0xd8d2c0, [0.5, G + 0.25, 0.5]);
    run(S, 2.5);
    look(S, [1.4, G + 2.0, 1.75], [0.5, G + 1.35, 0.5]);
    run(S, 1 / 60);
  },
  // ---------------------------------------------------------------- effects, each at its peak
  fx_strip(S) { fxShot(S, { kind: 'hollow_strip', id: 'c1' }, 0.55, true); },
  fx_shed(S) {
    person(S, 'm1', people[1], [0, G, 0], 0.4);
    run(S, 0.5);
    S.hub.fx.onFx({ kind: 'hollow_shed', id: 'm1', pos: [0, G, 0] });
    run(S, 0.3);
    look(S, [1.4, G + 1.7, -2.4], [0, G + 1.4, 0]);
    run(S, 1 / 60);
  },
  fx_mask(S) {
    person(S, 'm1', people[1], [0, G, 0], 0.4);
    run(S, 0.5);
    S.hub.fx.onFx({ kind: 'hollow_mask', id: 'm1' });
    run(S, 0.6);
    look(S, [0.6, G + 1.65, -1.3], [0, G + 1.55, 0]);
    run(S, 1 / 60);
  },
  fx_gem(S) {
    S.hub.fx.onFx({ kind: 'hollow_gem', pos: [0, G + 0.9, 0], k: 'gem:emerald' });
    run(S, 0.22);
    look(S, [1.2, G + 1.3, 1.8], [0, G + 1.0, 0]);
    run(S, 1 / 60);
  },
  fx_stun(S) { fxShot(S, { kind: 'hollow_stun', id: 'c1', by: 'a1' }, 0.12, true); },
  fx_mark(S) {
    const e = person(S, 'c1', people[0], [0, G, 0], 0);
    run(S, 0.5);
    S.hub.fx.onFx({ kind: 'hollow_mark', id: 'c1' });
    run(S, 1.0);
    look(S, [-1.7, G + 1.25, -0.9], [-0.25, G + 0.85, 0]);
    run(S, 1 / 60);
  },
  fx_crack(S) {
    standIn(S, new THREE.BoxGeometry(0.9, 1.6, 0.9), 0x8a6a3a, [0, G + 0.8, 0], { transparent: true, opacity: 0.85 });
    S.hub.fx.onFx({ kind: 'hollow_crack', pos: [0, G + 1.2, 0.45] });
    run(S, 0.14);
    look(S, [1.5, G + 1.6, 2.4], [0, G + 1.1, 0]);
    run(S, 1 / 60);
  },
  fx_pulse(S) {
    person(S, 'c1', people[2], [0, G, 0], 0.3, { crown: [1, 1] });
    run(S, 0.5);
    S.hub.fx.onFx({ kind: 'hollow_pulse', id: 'c1' });
    run(S, 0.35);
    look(S, [1.0, G + 2.1, -1.6], [0, G + 1.7, 0]);
    run(S, 1 / 60);
  },
  fx_land(S) {
    ship(S, 'u1', [0, G + 2.45, 0], 0.3, { st: 'landed' });
    run(S, 1.0);
    S.hub.ufos.onFx({ kind: 'hollow_land', ufo: 'u1', pos: [0, G, 0] });
    S.hub.fx.onFx({ kind: 'hollow_land', ufo: 'u1', pos: [0, G, 0] });
    run(S, 0.45);
    look(S, [16, G + 5, 15], [0, G + 1.5, 0]);
    run(S, 1 / 60);
  },
  fx_chord(S) {
    standIn(S, new THREE.BoxGeometry(2.0, 5, 0.6), 0xcfc8b6, [0, G + 2.5, -0.6]);
    S.hub.fx.onFx({ kind: 'hollow_chord', pos: [0, G, 0], n: 4, broken: 1 });
    run(S, 0.6);
    look(S, [3, G + 2.2, 5.5], [0, G + 1.6, 0]);
    run(S, 1 / 60);
  },
  fx_beam_on(S) {
    const c = person(S, 'c1', people[3], [0, G + 0.6, 0], 0.6, { hold: { k: 'beam', m: 'struggle' } });
    const e = ship(S, 'u1', [0, G + 14, 0], 0.3, { st: 'beam', beam: 0, bt: 'c1' });
    run(S, 0.5);
    S.hub.ufos.onFx({ kind: 'hollow_beam', ufo: 'u1', id: 'c1', on: 1 });
    S.hub.fx.onFx({ kind: 'hollow_beam', ufo: 'u1', id: 'c1', on: 1 });
    run(S, 0.5, (t) => { e.last.beam = Math.min(1, (t - 0.5) * 1.2); });
    look(S, [14, G + 4, 12], [0, G + 7, 0]);
    run(S, 1 / 60, (t) => { e.last.beam = Math.min(1, (t - 0.5) * 1.2); });
  },
  fx_screech(S) {
    person(S, 'a1', people[1], [0, G, 0], 0.4, { al: 1 });
    S.hub.fx.onFx({ kind: 'hollow_screech', id: 'a1', pos: [0, G, 0] });
    run(S, 0.3);
    look(S, [1.6, G + 1.6, -2.6], [0, G + 1.2, 0]);
    run(S, 1 / 60);
  },
};
function frameShot(S, from) {
  const A = [0, G, 0], f = 2;
  S.game.world.getTile = () => ({ type: 'hdev', kind: 'frame', st: { flow: 0.8, on: true } });
  person(S, 'c1', people[0], [0.5, G + 0.0625, 0.5], Math.PI, { hold: { k: 'frame', m: 'endure', at: A, f } });
  standIn(S, new THREE.SphereGeometry(0.34, 16, 12), 0x5a1820, [0.5, G + 2.55, 0.5 - 0.1], { transparent: true, opacity: 0.8, shininess: 90, specular: 0xffffff });
  for (const x of [-0.6, 0.6]) standIn(S, new THREE.BoxGeometry(0.1, 2.6, 0.1), 0x15181a, [0.5 + x, G + 1.3, 0.25]);
  run(S, 2.5);
  look(S, from, [0.5, G + 1.5, 0.5]);
  run(S, 1 / 60);
}
function beamShot(S) {
  const c = person(S, 'c1', people[3], [0, G, 0], 0.6, { hold: { k: 'beam', m: 'limp' } });
  const e = ship(S, 'u1', [0, G + 14, 0], 0.3, { st: 'beam', beam: 1, bt: 'c1' });
  run(S, 2.2, (t) => { c.pos[1] = G + Math.min(4.5, t * 1.8); c.yaw = 0.6 + t * 0.4; });
  look(S, [15, G + 3.5, 13], [0, G + 7, 0]);
  run(S, 1 / 60, (t) => { c.pos[1] = G + Math.min(4.5, t * 1.8); c.yaw = 0.6 + t * 0.4; });
}
function farShot(S, d) {
  ship(S, 'u1', [0, G + 55, -d], 0.2, { st: 'cruise' });
  run(S, 1.0);
  look(S, [0, G + 2, 0], [0, G + 55 * 0.85, -d]);
  S.cam.fov = 60; S.cam.updateProjectionMatrix();
  run(S, 1 / 60);
}
function landShot(S, st, from) {
  ship(S, 'u1', [0, G + 2.45, 0], 0.3, { st });
  run(S, 2.5);
  look(S, from, [0, G + 2, 0]);
  run(S, 1 / 60);
}
function tetherShot(S, gap, len, sling) {
  const a = person(S, 'a1', people[1], [0, G, 0], -Math.PI / 2, { al: 1 });
  const c = person(S, 'c1', people[0], [gap, G + (sling ? 0.45 : 0), 0.2], -Math.PI / 2, { lead: ['a1', len, sling], hold: sling ? { k: 'sling', m: 'limp' } : null });
  run(S, 2.5, (t) => { a.pos[2] = Math.sin(t * 1.3) * 0.15; });
  look(S, [gap * 0.5 + 0.3, G + 1.6, 4.2], [gap * 0.5, G + 1.15, 0]);
  run(S, 1 / 60, (t) => { a.pos[2] = Math.sin(t * 1.3) * 0.15; });
}
function fxShot(S, fx, peak, alien) {
  person(S, 'c1', people[0], [0, G, 0], 0.2);
  if (alien) person(S, 'a1', people[1], [0.95, G, -0.55], -2.0, { al: 1 });
  run(S, 0.5);
  S.hub.fx.onFx(fx);
  run(S, peak);
  look(S, [1.6, G + 1.6, 2.6], [0.3, G + 1.1, 0]);
  run(S, 1 / 60);
}

window.__HG = {
  sheet(names, cols, w, h) {
    note.innerHTML = '';
    const rows = Math.ceil(names.length / cols);
    renderer.setScissor(0, 0, 1920, 1200); renderer.setViewport(0, 0, 1920, 1200);
    renderer.setClearColor(0x222222, 1); renderer.clear();
    const info = [];
    names.forEach((name, i) => {
      const night = /night/.test(name);
      const S = stage({ night, fov: /far/.test(name) ? 60 : 55 });
      S.cam.aspect = w / h; S.cam.updateProjectionMatrix();
      try {
        SHOTS[name](S);
        const x = (i % cols) * w, y = 1200 - (Math.floor(i / cols) + 1) * h;
        renderer.setViewport(x, y, w, h); renderer.setScissor(x, y, w, h);
        renderer.render(S.scene, S.cam);
        const lab = document.createElement('div');
        lab.style.cssText = 'position:absolute;left:' + (x + 6) + 'px;top:' + (Math.floor(i / cols) * h + 4) + 'px';
        lab.textContent = name;
        note.appendChild(lab);
        info.push([name, renderer.info.render.calls, renderer.info.render.triangles]);
      } catch (err) { info.push([name, 'ERROR ' + err.message + ' ' + (err.stack || '').split('\n').slice(0, 3).join(' | ')]); }
      free(S);
    });
    return { info, w: cols * w, h: rows * h };
  },
};
window.__HGREADY = true;
`;

async function main() {
  const r = spawnSync('python3', ['-c', PY], { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 << 20, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  if (r.status !== 0) throw new Error('could not make the people:\n' + r.stderr);
  const people = JSON.parse(r.stdout);
  const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'],
    env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  let log = '';
  srv.stdout.on('data', (d) => { log += d; });
  srv.stderr.on('data', (d) => { log += d; });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  let up = false;
  for (let i = 0; i < 150 && !up; i++) { try { await (await fetch(base + '/api/state')).json(); up = true; } catch (e) { await sleep(200); } }
  if (!up) throw new Error('the server did not start:\n' + log.slice(-3000));
  const reg = await (await fetch(base + '/api/registry')).json();
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1200 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });
  await page.evaluate((d) => { window.__HGDATA = d; }, { reg, people });
  await page.addScriptTag({ type: 'module', content: HARNESS });
  await page.waitForFunction(() => window.__HGREADY || null, null, { timeout: 60000 });
  const only = args.only ? String(args.only).split(',') : null;
  let failed = 0;
  for (const [name, sh] of Object.entries(SHEETS)) {
    if (!only && name === 'debug') continue;                 // (the ropes without the people: --only debug)
    const shots = only ? (only.includes(name) ? sh.shots : sh.shots.filter((s) => only.includes(s))) : sh.shots;
    if (!shots.length) continue;
    const res = await page.evaluate(({ shots, cols, w, h }) => window.__HG.sheet(shots, cols, w, h), { shots, cols: sh.cols, w: sh.w, h: sh.h });
    await sleep(200);
    const file = path.join(out, name + '.png');
    await page.screenshot({ path: file, clip: { x: 0, y: 0, width: res.w, height: res.h } });
    console.log(file);
    for (const i of res.info) { console.log('   ', i.join('  ')); if (String(i[1]).startsWith('ERROR')) failed++; }
  }
  console.log(errors.length ? 'browser messages:\n  ' + [...new Set(errors)].slice(0, 30).join('\n  ') : 'no browser errors');
  await browser.close();
  stop();
  fs.rmSync(data, { recursive: true, force: true });
  process.exit(failed || errors.some((e) => !e.startsWith('warning')) ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });

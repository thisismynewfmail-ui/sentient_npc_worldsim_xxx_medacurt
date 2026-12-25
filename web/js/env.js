// Environment: sky dome, sun, moon, stars, blocky clouds, rain and snow, lightning, haze and fog, ambient particles
// and lamp glow, and the uniforms that make the voxel world follow time of day, season and weather (light, snow
// cover and wet ground from the server's weather, cloud shadows).
import { PERSON_LIGHT } from './person.js';
import * as THREE from 'three';
import { clamp, lerp, rng } from './util.js';
import { inLiquid } from './physics.js';
import { Clouds } from './clouds.js';
import { CloudMap } from './cloudfield.js';
import { Particles } from './particles.js';
import { Glow } from './glow.js';
import { SunShadows } from './shadows.js';
import { SKY_GLSL, skyUniforms } from './skyshade.js';
import { BIOME_ID } from './biomes.js';

const SEASON_GRASS = { spring: [0.96, 1.04, 0.88], summer: [1.0, 1.0, 0.86], autumn: [1.2, 0.97, 0.62], winter: [0.92, 0.9, 0.84] };
const SEASON_LEAF = { spring: [0.95, 1.1, 0.9], summer: [0.92, 1.0, 0.88], autumn: [1.55, 0.92, 0.42], winter: [0.82, 0.8, 0.74] };
const smoothstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// sky colours: overhead and at the horizon, by day, at golden hour and by night
const C = (r, g, b) => new THREE.Color(r, g, b);
const DAY_TOP = C(0.2, 0.42, 0.84), DAY_HOR = C(0.62, 0.78, 0.95);
const DUSK_TOP = C(0.26, 0.3, 0.58), DUSK_HOR = C(1.0, 0.56, 0.3), DUSK_BAND = C(1.0, 0.5, 0.24);
const NIGHT_TOP = C(0.012, 0.02, 0.06), NIGHT_HOR = C(0.04, 0.055, 0.11);
const GREY = C(0.56, 0.59, 0.64), STORM_GREY = C(0.3, 0.32, 0.36);
// the air of a country: [the colour it gives the horizon by day, the zenith, how strongly; how thick it is; ash in it (particles.js); what it does to the light]
const AIR = {
  wasteland: [[0.5, 0.34, 0.25], [0.3, 0.25, 0.27], 0.82, 0.0085, 1, [1.0, 0.8, 0.66]], volcanic: [[0.46, 0.33, 0.3], [0.3, 0.28, 0.33], 0.6, 0.0055, 0.6, [1.0, 0.86, 0.76]],
  desert: [[0.93, 0.8, 0.6], [0.32, 0.5, 0.8], 0.34, 0.0014, 0, [1.0, 0.97, 0.9]], badlands: [[0.92, 0.72, 0.55], [0.32, 0.46, 0.78], 0.32, 0.001, 0, [1.0, 0.95, 0.88]], savanna: [[0.9, 0.82, 0.66], [0.3, 0.5, 0.82], 0.24, 0.0006, 0, [1.0, 0.98, 0.93]],
  jungle: [[0.64, 0.82, 0.74], [0.22, 0.46, 0.72], 0.36, 0.0032, 0, [0.95, 1.0, 0.93]], swamp: [[0.56, 0.63, 0.5], [0.34, 0.45, 0.52], 0.5, 0.0062, 0, [0.93, 0.97, 0.86]], bamboo_forest: [[0.7, 0.84, 0.74], [0.24, 0.48, 0.74], 0.28, 0.0024, 0, [0.96, 1.0, 0.94]],
  dark_forest: [[0.5, 0.58, 0.6], [0.24, 0.36, 0.56], 0.34, 0.0028, 0, [0.92, 0.96, 0.98]], giant_taiga: [[0.6, 0.7, 0.72], [0.24, 0.42, 0.68], 0.26, 0.0022, 0, [0.95, 0.98, 1.0]], cherry_grove: [[0.92, 0.8, 0.88], [0.34, 0.48, 0.84], 0.26, 0.0008, 0, [1.0, 0.97, 0.98]],
  autumn_forest: [[0.88, 0.8, 0.7], [0.28, 0.46, 0.8], 0.22, 0.0012, 0, [1.0, 0.97, 0.92]], tundra: [[0.8, 0.88, 0.96], [0.36, 0.56, 0.86], 0.3, 0.0012, 0, [0.96, 0.98, 1.0]], snowy_taiga: [[0.78, 0.86, 0.94], [0.34, 0.54, 0.84], 0.28, 0.0014, 0, [0.96, 0.98, 1.0]], snowy_peaks: [[0.78, 0.88, 0.98], [0.18, 0.4, 0.84], 0.3, 0.0004, 0, [0.98, 0.99, 1.0]],
};

const SKY_VERT = `varying vec3 vDir; void main(){ vDir = normalize(position); vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.0); gl_Position = p.xyww; }`;
const SKY_FRAG = `${SKY_GLSL}
uniform vec3 uMoonDir;
uniform float uFlash, uNight;
varying vec3 vDir;
void main(){
  vec3 d = normalize(vDir);
  vec3 c = skyColor(d);
  // the sun's bright core, a soft halo round the moon, lightning
  c += uSunGlow * pow(max(0.0, dot(d, uSunDir)), 320.0) * 0.7;
  float m = max(0.0, dot(d, uMoonDir));
  c += vec3(0.45, 0.52, 0.7) * pow(m, 48.0) * 0.22 * uNight * (1.0 - uOvercast);
  c += vec3(0.6, 0.65, 0.8) * uFlash;
  gl_FragColor = vec4(c, 1.0);
}`;
// stars: twinkling points that fade toward the horizon and in the afterglow round the sun
const STAR_VERT = `attribute float aSize; attribute vec3 aCol; attribute float aPhase; uniform float uTime; uniform vec3 uSunDir;
varying vec3 vCol; varying float vTw; varying float vY; varying float vSun;
void main(){ vCol = aCol; vTw = 0.7 + 0.3 * sin(uTime * (1.3 + fract(aPhase * 7.1) * 2.0) + aPhase * 40.0);
  vec3 wd = normalize(mat3(modelMatrix) * position); vY = wd.y; vSun = dot(wd, uSunDir);
  vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position = p.xyww; gl_PointSize = aSize; }`;
const STAR_FRAG = `uniform float uOpacity; varying vec3 vCol; varying float vTw; varying float vY; varying float vSun;
void main(){ vec2 q = abs(gl_PointCoord - 0.5) * 2.0; float a = max(0.0, 1.0 - max(q.x, q.y) * 0.85);
  gl_FragColor = vec4(vCol * vTw, a * uOpacity * smoothstep(0.02, 0.22, vY) * (1.0 - smoothstep(0.35, 0.9, vSun))); }`;

export class Environment {
  constructor(game) {
    this.game = game;
    this.clock = null;
    this.weather = null;
    this.daylight = 1;
    this.target = { light: 1, cloud: 0.3, rain: 0, snow: 0, wind: 0.3, windDir: [1, 0], fog: 0, storm: 0, temp: 15, depth: 0, wet: 0 };
    this.cur = { cloud: 0.3, rain: 0, snow: 0, wind: 0.3, fog: 0, storm: 0, snowCover: 0, wet: 0, depth: 0 };
    this.flash = 0;
    this.flashK = 1;            // how much of a flash reaches the ground (a flash inside the clouds less)
    this.flashPos = [0, 0];
    this.time = 0;
    this.season = 'spring';
    this.seasonP = 0.5;
    // the server's regional snow depth round the player (4 x 4 weather cells), eased toward each update
    this.snowWin = null;
    this.snowField = new Float32Array(16);
    this.snowTarget = new Float32Array(16);
    this.gen = 2;
    // reused every frame (no allocation in update)
    this._v = { sun: new THREE.Vector3(), top: new THREE.Color(), hor: new THREE.Color(), fog: new THREE.Color(), tmp: new THREE.Color(),
      sunTint: new THREE.Color(), skyTint: new THREE.Color(), moon: new THREE.Vector3(), lightDir: new THREE.Vector3(),
      cAmb: new THREE.Color(), cSun: new THREE.Color(), cAlb: new THREE.Color(), haze: new THREE.Color(), air: new THREE.Color(), at: new THREE.Vector3() };
    this.skyLift = 0;
    this._cw = { cover: 0.4, thick: 16, base: 156, scale: 4.5, lift: 10, albedo: null, amb: null, sun: null, sunDir: null, rim: 0, rimCol: C(1.0, 0.56, 0.3),
      wind: [1, 0], speed: 2, flash: 0, flashPos: [0, 0], high: 0 };
    this._pe = { wind: [1, 0], windSpeed: 1, wind01: 0.3, daylight: 1, night: 0, season: 'spring', temp: 15, raining: 0, density: 1 };
  }

  init(scene, camera) {
    this.scene = scene;
    this.camera = camera;
    // ---- sky dome (its colour function and uniforms are shared with the clouds)
    this.skyU = skyUniforms();
    this.skyU.uDuskCol.value.copy(DUSK_BAND);
    const skyGeo = new THREE.SphereGeometry(900, 48, 24);
    this.skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: Object.assign(this.skyU, { uMoonDir: { value: new THREE.Vector3() }, uFlash: { value: 0 }, uNight: { value: 0 } }),
      vertexShader: SKY_VERT, fragmentShader: SKY_FRAG,
    });
    this.sky = new THREE.Mesh(skyGeo, this.skyMat);
    this.sky.renderOrder = 9;             // (the last of what is solid: it lies as far off as there is, so only what nothing stands before is worked out)
    this.sky.frustumCulled = false;
    scene.add(this.sky);
    // ---- sun and moon (blocky squares, like everything else), with soft halos
    const sunTex = this._discTex('#fff4c8', '#ffd27a', true), moonTex = this._discTex('#e8eef8', '#9aa6b8', false);
    this.sun = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), new THREE.MeshBasicMaterial({ map: sunTex, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }));
    this.moon = new THREE.Mesh(new THREE.PlaneGeometry(46, 46), new THREE.MeshBasicMaterial({ map: moonTex, transparent: true, depthWrite: false, fog: false }));
    for (const m of [this.sun, this.moon]) {
      // (as far off as the sky: a mountain on the horizon stands before them)
      m.material.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  gl_Position.z = gl_Position.w * 0.9999999;'); };
      m.renderOrder = -9; m.frustumCulled = false; scene.add(m);
    }
    // ---- stars: a few thousand points of different sizes and tints that twinkle
    const r = rng('stars');
    const pts = [], sizes = [], cols = [], phases = [];
    for (let i = 0; i < 2600; i++) {
      const u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      if (u < -0.05) continue;
      pts.push(s * Math.cos(th) * 850, u * 850, s * Math.sin(th) * 850);
      const big = r();
      sizes.push(big > 0.985 ? 3.2 : big > 0.9 ? 2.2 : 1.4);
      const tint = r();
      cols.push(tint < 0.15 ? 1.0 : tint > 0.85 ? 0.8 : 0.95, tint > 0.85 ? 0.88 : 0.95, tint < 0.15 ? 0.78 : 1.0);
      phases.push(r());
    }
    const sg = new THREE.BufferGeometry();
    sg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    sg.setAttribute('aSize', new THREE.Float32BufferAttribute(sizes, 1));
    sg.setAttribute('aCol', new THREE.Float32BufferAttribute(cols, 3));
    sg.setAttribute('aPhase', new THREE.Float32BufferAttribute(phases, 1));
    this.starMat = new THREE.ShaderMaterial({ uniforms: { uOpacity: { value: 0 }, uTime: { value: 0 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) } },
      vertexShader: STAR_VERT, fragmentShader: STAR_FRAG,
      transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending });
    this.stars = new THREE.Points(sg, this.starMat);
    this.stars.renderOrder = -9;
    this.stars.frustumCulled = false;
    scene.add(this.stars);
    // ---- clouds (their field is shared with the world shader for cloud shadows)
    const sh = this.game.world.materials.shared;
    this.clouds = new Clouds(scene, { uCloudOff: sh.uCloudOff, uCloudCell: sh.uCloudCell, uCloudCover: sh.uCloudCover, uCloudScale: sh.uCloudScale,
      uCloudEvo: sh.uCloudEvo, uCloudBase: sh.uCloudBase, uCloudShadow: sh.uCloudShadow, uCloudMap: sh.uCloudMap, uCloudWin: sh.uCloudWin }, this.skyU);
    this.cloudMap = new CloudMap(this.game.renderer, sh);        // (their field, worked out once a picture for everything under them)
    const cw = this._cw, v = this._v;
    cw.albedo = v.cAlb; cw.amb = v.cAmb; cw.sun = v.cSun; cw.sunDir = v.lightDir;
    // ---- lights used by entities (Lambert materials)
    this.ambient = new THREE.AmbientLight(0xffffff, 0.6);
    this.sunLight = new THREE.DirectionalLight(0xffffff, 0.8);
    this.hemi = new THREE.HemisphereLight(0xdde8ff, 0x6a5a48, 0.35);
    scene.add(this.ambient, this.sunLight, this.sunLight.target, this.hemi);
    // ---- precipitation, ambient particles, lamp glow
    this._initRain();
    this.particles = new Particles(this.game, scene);
    this.glow = new Glow(this.game, scene);
    this.shadows = new SunShadows(this.game);
    // ---- lightning bolt
    this.boltMat = new THREE.LineBasicMaterial({ color: 0xe8f0ff, transparent: true, opacity: 0 });
    this.bolt = new THREE.Line(new THREE.BufferGeometry(), this.boltMat);
    this.bolt.frustumCulled = false;
    this.bolt.userData.keepInShots = true;
    scene.add(this.bolt);
  }

  _discTex(c1, c2, glow) {
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const g = c.getContext('2d');
    if (glow) {
      const gr = g.createRadialGradient(32, 32, 4, 32, 32, 32);
      gr.addColorStop(0, 'rgba(255,250,220,1)'); gr.addColorStop(0.35, 'rgba(255,220,140,0.9)'); gr.addColorStop(1, 'rgba(255,200,100,0)');
      g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
      g.fillStyle = c1; g.fillRect(20, 20, 24, 24);
    } else {
      const gr = g.createRadialGradient(32, 32, 14, 32, 32, 32);
      gr.addColorStop(0, 'rgba(200,215,255,0.35)'); gr.addColorStop(1, 'rgba(200,215,255,0)');
      g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
      g.fillStyle = c1; g.fillRect(18, 18, 28, 28);
      g.fillStyle = c2; g.fillRect(23, 23, 5, 5); g.fillRect(33, 30, 7, 7); g.fillRect(24, 37, 4, 4);
    }
    const t = new THREE.CanvasTexture(c);
    t.magFilter = THREE.NearestFilter;
    return t;
  }

  _initRain() {
    const N = 3200;
    this.rainN = N;
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(N * 2 * 3);
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.rainMat = new THREE.LineBasicMaterial({ color: 0xaac4e8, transparent: true, opacity: 0.5, depthWrite: false });
    this.rain = new THREE.LineSegments(g, this.rainMat);
    this.rain.frustumCulled = false;
    this.rain.userData.keepInShots = true;
    this.scene.add(this.rain);
    this.drops = new Float32Array(N * 4); // x, y, z, speed
    const sg = new THREE.BufferGeometry();
    const sp = new Float32Array(N * 3);
    sg.setAttribute('position', new THREE.BufferAttribute(sp, 3));
    const flake = document.createElement('canvas'); flake.width = flake.height = 8;
    const fg = flake.getContext('2d'); fg.fillStyle = '#fff'; fg.fillRect(2, 2, 4, 4); fg.fillStyle = 'rgba(255,255,255,0.5)'; fg.fillRect(1, 3, 6, 2); fg.fillRect(3, 1, 2, 6);
    this.snowMat = new THREE.PointsMaterial({ map: new THREE.CanvasTexture(flake), size: 0.16, transparent: true, depthWrite: false, opacity: 0.9 });
    this.snow = new THREE.Points(sg, this.snowMat);
    this.snow.frustumCulled = false;
    this.scene.add(this.snow);
    this.flakes = new Float32Array(N * 4);
    this.precipReady = false;
  }

  setClock(c) {
    this.clock = c;
    if (c.season) this.season = c.season;
    if (c.season_p !== undefined) this.seasonP = c.season_p;
    this.clockAt = performance.now();
  }

  setWeather(w) {
    const first = !this.weather;
    this.weather = w;
    if (!w) return;
    const t = this.target;
    t.cloud = clamp(w.cloud ?? 0.3);
    const falling = w.kind && w.kind !== 'none';
    const p = falling ? clamp((w.precip ?? 0) * 1.2) : 0;
    t.rain = w.kind === 'rain' ? p : w.kind === 'sleet' ? p * 0.6 : 0;
    t.snow = w.kind === 'snow' ? p * (w.blizzard ? 1.4 : 1) : w.kind === 'sleet' ? p * 0.4 : 0;
    t.wind = clamp((w.speed ?? 3) / 14, 0, 1.5);
    const wv = Array.isArray(w.wind) ? w.wind : [1, 0];
    const len = Math.hypot(wv[0], wv[1]) || 1;
    t.windDir = [wv[0] / len, wv[1] / len];
    t.fog = clamp(w.fog ?? 0);
    t.storm = clamp(w.storm ?? 0);
    t.temp = w.temp ?? 12;
    t.blizzard = !!w.blizzard;
    // what lies on the ground: snow depth and wetness from the server's weather
    if (w.snow !== undefined) t.depth = w.snow;
    if (w.wet !== undefined) t.wet = w.wet;
    const f = w.snowf;
    if (f && Array.isArray(f.v) && f.v.length === 16) {
      const moved = !this.snowWin || this.snowWin.x0 !== f.x0 || this.snowWin.z0 !== f.z0;
      this.snowWin = { x0: f.x0, z0: f.z0, G: f.G || 16, cell: f.cell || 128 };
      for (let i = 0; i < 16; i++) { this.snowTarget[i] = f.v[i]; if (moved) this.snowField[i] = f.v[i]; }
      if (f.gen) this.gen = f.gen;
    }
    if (first) this.settle();          // joining a world: its weather is there at once, not eased in from clear
  }

  // jump the eased weather (sky, clouds, rain, snow cover, wet ground) straight to what the server last sent
  settle() {
    const c = this.cur, t = this.target;
    for (const key of ['cloud', 'rain', 'snow', 'wind', 'fog', 'storm', 'depth', 'wet']) c[key] = t[key];
    c.snowCover = clamp(c.depth);
    this.snowField.set(this.snowTarget);
  }

  lightning(m, sheet) {
    this.flash = sheet ? 0.6 : 1.0;
    this.flashK = sheet ? 0.3 : 1.0;
    const p = this.game.player ? this.game.player.pos : [0, 70, 0];
    const x = m && m.x !== undefined ? m.x : p[0] + (Math.random() - 0.5) * 200;
    const z = m && m.z !== undefined ? m.z : p[2] + (Math.random() - 0.5) * 200;
    this.flashPos[0] = x; this.flashPos[1] = z;
    if (sheet) return;          // a flash inside the clouds, no bolt
    const gy = Math.max(1, this.game.world.rainHeight(Math.floor(x), Math.floor(z)) || 60);
    const pts = [];
    let cx = x, cz = z;
    const top = this.clouds ? this.clouds.u.uCloudBase.value : 150;
    for (let y = top; y > gy; y -= 6) { pts.push(new THREE.Vector3(cx, y, cz)); cx += (Math.random() - 0.5) * 6; cz += (Math.random() - 0.5) * 6; }
    pts.push(new THREE.Vector3(x, gy, z));
    this.bolt.geometry.dispose();
    this.bolt.geometry = new THREE.BufferGeometry().setFromPoints(pts);
    this.boltMat.opacity = 1;
    const dist = Math.hypot(x - p[0], z - p[2]);
    this.game.audio && this.game.audio.thunder(dist);
  }

  // the air of the country round the eye: looked at now and then, eased over as one walks from one into the next
  _air(dt, cam) {
    const a = this.air || (this.air = { hor: new THREE.Color(), top: new THREE.Color(), lit: new THREE.Color(1, 1, 1), k: 0, haze: 0, ash: 0, t: 0, want: null, fresh: true }); a.t -= dt;
    if (a.t <= 0) {
      a.t = 0.5; const w = this.game.world, W = { hor: [0, 0, 0], top: [0, 0, 0], lit: [0, 0, 0], k: 0, haze: 0, ash: 0 }; let n = 0, sk = 0;
      for (let i = 0; i < 17; i++) {
        const r = i ? 14 + (i % 4) * 13 : 0, q = i * 2.39996, x = Math.floor(cam.x + Math.cos(q) * r), z = Math.floor(cam.z + Math.sin(q) * r), c = w.chunk && w.chunk(x >> 4, z >> 4); if (!c || !c.biomes) continue;
        n++; const A = this._airOf(c.biomes[((x & 15) << 4) | (z & 15)]); if (!A) { for (let j = 0; j < 3; j++) W.lit[j] += 1; continue; } sk += A[2]; for (let j = 0; j < 3; j++) { W.hor[j] += A[0][j] * A[2]; W.top[j] += A[1][j] * A[2]; W.lit[j] += A[5][j]; } W.k += A[2]; W.haze += A[3]; W.ash += A[4];
      }
      if (n) { if (sk > 0) for (let j = 0; j < 3; j++) { W.hor[j] /= sk; W.top[j] /= sk; } else { W.hor = a.hor.toArray(); W.top = a.top.toArray(); } for (let j = 0; j < 3; j++) W.lit[j] /= n; W.k /= n; W.haze /= n; W.ash /= n; a.want = W; }
    }
    if (!a.want) return a;
    const f = a.fresh ? 1 : 1 - Math.exp(-dt * 0.45), W = a.want; a.fresh = false;
    if (a.k < 0.02) { a.hor.fromArray(W.hor); a.top.fromArray(W.top); } else { a.hor.lerp(this._v.tmp.fromArray(W.hor), f); a.top.lerp(this._v.tmp.fromArray(W.top), f); }
    a.lit.lerp(this._v.tmp.fromArray(W.lit), f); a.k = lerp(a.k, W.k, f); a.haze = lerp(a.haze, W.haze, f); a.ash = lerp(a.ash, W.ash, f); return a;
  }
  // the water the eye is in (null: none): where its surface is, how deep under it one is, how warm it is there
  _sea(cam) {
    if (!this.game.underwater) return (this.sea = null);
    const w = this.game.world, x = Math.floor(cam.x), z = Math.floor(cam.z); let y = Math.floor(cam.y);
    while (y < cam.y + 60 && inLiquid(w, x, y + 1, z)) y++;
    const temp = (this.weather && this.weather.temp !== undefined) ? this.weather.temp : 14, warm = smoothstep(8, 24, temp), o = this.sea;
    return (this.sea = { top: y + 0.9, deep: Math.max(0, y + 0.9 - cam.y), warm: o ? o.warm + (warm - o.warm) * 0.05 : warm });
  }

  _airOf(id) { if (!this._airT) { this._airT = []; for (const k in AIR) if (BIOME_ID[k] !== undefined) this._airT[BIOME_ID[k]] = AIR[k]; } return this._airT[id]; }

  // ------------------------------------------------------------------ per frame
  update(dt, camPos) {
    this.time += dt;
    const c = this.cur, t = this.target, v = this._v;
    const gs = (this.game.settings && this.game.settings.graphics) || {};
    const k = 1 - Math.exp(-dt * 0.5);
    for (const key of ['cloud', 'rain', 'snow', 'wind', 'fog', 'storm']) c[key] = lerp(c[key], t[key], k);
    // snow and wet ground follow the server (eased so nothing jumps)
    const ks = 1 - Math.exp(-dt * 0.8);
    c.depth = lerp(c.depth, t.depth, ks);
    c.wet = lerp(c.wet, t.wet, ks);
    c.snowCover = clamp(c.depth);
    for (let i = 0; i < 16; i++) this.snowField[i] = lerp(this.snowField[i], this.snowTarget[i], ks);
    // time of day, extrapolated between server updates
    let tod = 0.3, bright = false;
    if (this.clock) {
      const scale = this.clock.paused ? 0 : (this.clock.scale || 1);
      tod = (this.clock.tod + (performance.now() - this.clockAt) / 1000 * scale / 1200) % 1;
      bright = this.clock.bright_night;
    }
    this.tod = tod;
    const ang = (tod - 0.25) * Math.PI * 2;
    const sunY = Math.sin(ang), sunX = Math.cos(ang);
    const sunDir = v.sun.set(sunX, sunY, 0.25).normalize();
    v.moon.copy(sunDir).negate();
    let day = clamp((sunY + 0.12) / 0.4);
    if (bright) day = Math.max(day, 0.78);
    const precip = c.rain + c.snow;
    // how closed the cloud deck is overhead: a full deck takes the direct sun away
    const deckK = smoothstep(0.72, 0.97, c.cloud);
    const overcast = clamp(Math.max(c.cloud * 0.35, deckK * 0.46) + c.storm * 0.35 + c.rain * 0.15 + c.snow * 0.1);
    this.daylight = day * (1 - overcast);
    const night = clamp(1 - day * 1.6);
    // golden hour: strongest with the sun just above the horizon, gone by mid-morning
    const dusk = clamp(1 - Math.abs(sunY + 0.02) / 0.3) * (sunY > -0.18 ? 1 : 0);
    // ---- sky colours: blue by day, warm at golden hour, deep blue at night, grey under a deck of cloud
    const greyK = clamp(smoothstep(0.45, 0.95, c.cloud) * 0.85 + c.storm * 0.4 + precip * 0.35);
    const grey = v.tmp.copy(GREY).lerp(STORM_GREY, c.storm).multiplyScalar(day * 0.85 + 0.05);
    const top = v.top.copy(NIGHT_TOP).lerp(DAY_TOP, day).lerp(DUSK_TOP, dusk * 0.45 * (1 - greyK)).lerp(grey, greyK);
    const hor = v.hor.copy(NIGHT_HOR).lerp(DAY_HOR, day).lerp(DUSK_HOR, dusk * 0.7 * (1 - greyK));
    hor.lerp(grey.multiplyScalar(1.12), greyK);
    // ... and what the country does to it (at night it is only a darker dark - but the blight glows a little, from below)
    const air = this._air(dt, camPos), ak = air.k * (gs.fog === false ? 0.6 : 1) * (1 - greyK * 0.45), dim = day * 0.92 + 0.05;
    top.lerp(v.tmp.copy(air.top).multiplyScalar(dim), ak * 0.8); hor.lerp(v.tmp.copy(air.hor).multiplyScalar(dim).add(v.air.setRGB(0.05, 0.016, 0.006).multiplyScalar(air.ash * (1 - day))), ak);
    // over a town the night is never quite black: its lamps light the air above it from below, and the underside of the clouds
    const lit = this.glow && this.glow.town, gt = v.town || (v.town = { k: 0, c: new THREE.Color(1, 0.8, 0.6) });
    if (lit) { const kt = 1 - Math.exp(-dt * 0.7); gt.k = lerp(gt.k, lit.k, kt); gt.c.lerp(v.tmp.setRGB(...lit.col), kt); }
    const gn = gt.k * night * (gs.glow === false ? 0 : 1);
    if (gn > 0.01) { hor.add(v.tmp.copy(gt.c).multiplyScalar(gn * (0.075 + 0.085 * deckK))); top.add(v.tmp.copy(gt.c).multiplyScalar(gn * (0.008 + 0.06 * deckK))); }
    // the haze is the colour of the horizon, paler in fog (darker in a storm); the sky's horizon is the same colour, so
    // the faded edge of the world, the sky and far clouds meet without a seam
    const fogCol = v.fog.copy(hor).lerp(v.tmp.setRGB(0.76, 0.79, 0.83).multiplyScalar((day * 0.9 + 0.1) * (1 - c.storm * 0.5) * (1 - clamp(precip) * 0.15)), c.fog * 0.6);
    // under water: clear and green-blue in the warm seas, dark and close in the cold; the light falls off with the depth
    const sea = this._sea(camPos);
    if (sea) fogCol.setRGB(0.03, 0.115, 0.18).lerp(v.tmp.setRGB(0.035, 0.31, 0.37), sea.warm).multiplyScalar((0.1 + 0.95 * this.daylight) * Math.exp(-Math.max(0, sea.deep - 2) * 0.05));
    // in the hall of a reclamation plant the air is a thing by itself: brown, and lit from below (android/plant/view.js)
    const hall = !sea && this.game.androids && this.game.androids.air; if (hall && hall.k > 0) fogCol.lerp(hall.col, hall.k);
    const su = this.skyMat.uniforms;
    su.uTop.value.copy(top);
    su.uHorizon.value.copy(fogCol);
    su.uBottom.value.copy(fogCol).multiplyScalar(0.97);
    su.uSunDir.value.copy(sunDir);
    su.uMoonDir.value.copy(v.moon);
    su.uSunGlow.value.setRGB(1.0, 0.8, 0.52).multiplyScalar(clamp(sunY + 0.3) * (1 - overcast) * (1 + dusk * 0.6));
    su.uFlash.value = this.flash * this.flashK;
    su.uDusk.value = dusk;
    su.uNight.value = night;
    su.uOvercast.value = Math.max(overcast, greyK);
    const wu = this.game.world.materials.shared;
    if (wu.uSkySun) { for (const n of ['uTop', 'uHorizon', 'uBottom', 'uSunGlow', 'uDuskCol']) wu[n].value.copy(su[n].value); wu.uDusk.value = dusk; wu.uOvercast.value = su.uOvercast.value; wu.uSkySun.value.copy(sunDir); }
    this.sky.position.copy(camPos);
    this.stars.position.copy(camPos);
    this.stars.rotation.x = ang * 0.5;
    this.starMat.uniforms.uOpacity.value = clamp(1 - day * 1.6) * (1 - c.cloud * 0.85);
    this.starMat.uniforms.uTime.value = this.time;
    this.starMat.uniforms.uSunDir.value.copy(sunDir);
    this.sun.position.set(camPos.x + sunDir.x * 800, camPos.y + sunDir.y * 800, camPos.z + sunDir.z * 800);
    this.sun.lookAt(camPos);
    this.sun.material.opacity = clamp(1 - overcast * 1.4);
    this.moon.position.set(camPos.x - sunDir.x * 800, camPos.y - sunDir.y * 800, camPos.z - sunDir.z * 800);
    this.moon.lookAt(camPos);
    this.moon.material.opacity = clamp(1 - c.cloud) * 0.95;
    // ---- world shader uniforms
    const sh = this.game.world.materials.shared;
    sh.uDaylight.value = 0.12 + this.daylight * 0.98;
    sh.uSkyColor.value.setRGB(1, 1, 1).lerp(v.tmp.setRGB(1.0, 0.82, 0.68), dusk * 0.5).lerp(v.tmp.setRGB(0.55, 0.6, 0.85), clamp(1 - day));
    sh.uMinLight.value = bright ? 0.32 : 0.035;
    // how many windows are lit, seen from afar: from dusk, most of them in the evening, few after midnight, some again before dawn
    const hour = tod * 24, late = hour > 12 ? smoothstep(21.5, 24, hour) : 1 - smoothstep(4.5, 6.5, hour) * 0.4;
    if (sh.uHour) sh.uHour.value = hour;
    sh.uWindowLit.value = clamp(1 - day * 1.9 + overcast * 0.3) * (0.68 - 0.5 * late);
    sh.uFogColor.value.copy(fogCol);
    // haze: gentle with distance, thick in fog, heavier in rain and snow; warm toward a low sun
    const fogOn = gs.fog !== false;
    const vd = this.game.world.viewDist * 16;
    let far = vd * (1 - c.fog * 0.45) * (1 - c.snow * 0.3) * (1 - c.rain * 0.12);
    let near = far * 0.74;
    let haze = 0.0016 + c.fog * 0.022 + c.rain * 0.004 + c.snow * 0.009 + overcast * 0.0012 + air.haze;
    if (!fogOn) { haze = 0; far = vd * 1.02; near = vd * 0.9; }
    if (sh.uFarOn.value > 0.5) { far = vd * 0.95; near = vd * 0.76; }          // (the horizon goes on from there: far/index.js; the weather is in the haze alone)
    if (sea) { near = 3; far = lerp(24, 52, sea.warm); haze = lerp(0.07, 0.034, sea.warm); }
    if (hall && hall.k > 0 && fogOn) { if (sh.uFarOn.value <= 0.5) { near = lerp(near, hall.near, hall.k); far = lerp(far, hall.far, hall.k); } haze = lerp(haze, hall.haze, hall.k); }
    sh.uUnder.value.set(sea ? sea.top : -1e4, sea ? 1 : 0);
    sh.uFogNear.value = near;
    sh.uFogFar.value = far;
    sh.uHaze.value = haze;
    sh.uFogSun.value.setRGB(0.55, 0.36, 0.16).multiplyScalar((0.25 + dusk * 0.9) * clamp(sunY + 0.15) * (1 - overcast) * (fogOn ? 1 : 0));
    sh.uHazeDir.value.copy(sunDir);
    sh.uSunDir.value.copy(sunDir.y > 0 ? sunDir : v.moon);
    this.particles.setFog(fogCol, near, far, haze);
    this.glow.setFog(near, far, haze);
    // sun (or moon) and sky light, shared by the world and every person so they are lit as one scene:
    // warm direct sun with cool sky fill by day, golden and strong low over the horizon, soft and flat under cloud,
    // blue moonlight at night
    const up = sunDir.y > 0;
    const direct = up ? clamp((sunY + 0.04) / 0.2) * clamp(1 - overcast * 1.5) * (1 - deckK * 0.85) : clamp(-sunY * 3) * 0.4 * clamp(1 - c.cloud * 1.2);
    const sunTint = up ? v.sunTint.setRGB(1.0, 0.95, 0.86).lerp(v.tmp.setRGB(1.0, 0.6, 0.32), dusk * 0.9) : v.sunTint.setRGB(0.68, 0.76, 1.0);
    const skyTint = v.skyTint.setRGB(0.58, 0.66, 1.0).lerp(v.tmp.setRGB(0.86, 0.91, 1.0), day).lerp(v.tmp.setRGB(0.95, 0.82, 0.86), dusk * 0.45)
      .lerp(v.tmp.setRGB(0.9, 0.92, 0.95), overcast * 0.8);
    sunTint.multiply(air.lit); skyTint.multiply(air.lit);
    const ambI = 0.5 + overcast * 0.28 + (bright ? 0.2 : 0) - dusk * 0.06 * (1 - overcast), sunI = 0.6 * direct * (1 + 0.3 * dusk);
    sh.uAmbColor.value.copy(skyTint).multiplyScalar(ambI);
    sh.uSunColor.value.copy(sunTint).multiplyScalar(sunI);
    PERSON_LIGHT.uSunDir.value.copy(sh.uSunDir.value);
    PERSON_LIGHT.uSunColor.value.copy(sunTint);
    PERSON_LIGHT.uAmbColor.value.copy(skyTint);
    PERSON_LIGHT.uDirect.value = direct;
    sh.uTime.value = this.time;
    sh.uWind.value = c.wind + c.storm * 0.6;
    sh.uWindDir.value.set(t.windDir[0], t.windDir[1]);
    // snow cover and wet ground (the server's regional depth, eased) and biome colours
    sh.uSnow.value = c.snowCover;
    sh.uWet.value = c.wet;
    if (sh.uDrops) sh.uDrops.value = c.rain;
    sh.uSnowField.value.set(this.snowField);
    let smax = 0;
    for (let i = 0; i < 16; i++) if (this.snowField[i] > smax) smax = this.snowField[i];
    sh.uSnowMax.value = smax;
    if (this.snowWin) sh.uSnowWin.value.set(this.snowWin.x0, this.snowWin.z0, this.snowWin.G, this.snowWin.cell);
    sh.uAltSnowY.value = this.gen === 1 ? 86 : this.gen >= 4 ? 118 : 96;
    sh.uGroundFx.value = gs.ground_fx === false ? 0 : 1;
    sh.uTintOn.value = gs.biome_colors === false ? 0 : 1;
    sh.uFlash.value = this.flash * this.flashK;
    const sp = this.seasonP;
    const seasons = ['spring', 'summer', 'autumn', 'winter'];
    const si = seasons.indexOf(this.season);
    const nxt = seasons[(si + 1) % 4];
    const blend = clamp((sp - 0.75) / 0.25);   // the last quarter of a season fades into the next
    const gA = SEASON_GRASS[this.season] || SEASON_GRASS.summer, gB = SEASON_GRASS[nxt] || gA;
    const lA = SEASON_LEAF[this.season] || SEASON_LEAF.summer, lB = SEASON_LEAF[nxt] || lA;
    sh.uGrass.value.setRGB(lerp(gA[0], gB[0], blend), lerp(gA[1], gB[1], blend), lerp(gA[2], gB[2], blend));
    sh.uLeaf.value.setRGB(lerp(lA[0], lB[0], blend), lerp(lA[1], lB[1], blend), lerp(lA[2], lB[2], blend));
    // scene lights for entities
    this.ambient.intensity = 0.5 + this.daylight * 0.45 + (bright ? 0.25 : 0);
    this.ambient.color.copy(top).lerp(v.tmp.setRGB(1, 0.98, 0.95), 0.88);
    this.hemi.intensity = 0.15 + this.daylight * 0.35;
    this.sunLight.intensity = Math.max(0, sunY) * (1 - overcast) * 1.1;
    this.sunLight.position.set(camPos.x + sunDir.x * 50, camPos.y + Math.abs(sunDir.y) * 50, camPos.z + sunDir.z * 50);
    this.sunLight.target.position.copy(camPos);
    // lightning fades; storms make their own - bolts now and then, and flashes inside the clouds more often
    this.flash = Math.max(0, this.flash - dt * 2.5);
    this.boltMat.opacity = Math.max(0, this.boltMat.opacity - dt * 3);
    if (c.storm > 0.5 && Math.random() < dt * 0.04 * c.storm) this.lightning(null);
    else if (c.storm > 0.3 && Math.random() < dt * 0.16 * c.storm) this.lightning(null, true);
    // ---- clouds
    const cloudsOn = gs.clouds !== false;
    this.clouds.visible = cloudsOn;
    this._clouds(dt, camPos, day, overcast, dusk, night, sunDir, sunTint, skyTint, direct, precip);
    sh.uCloudShadow.value = cloudsOn && gs.cloud_shadows !== false ? 0.55 * clamp((sunY - 0.02) / 0.15) * (1 - smoothstep(0.82, 1.02, sh.uCloudCover.value)) : 0;
    this.cloudMap.update(camPos, sh.uSunDir.value, cloudsOn);
    // ---- rain and snow, ambient particles, lamp glow; the wind and rain heard, muffled under a roof
    this._precip(dt, camPos);
    const audio = this.game.audio;
    if (audio && audio.updateAmbience) audio.updateAmbience(this, this.game.world.rainHeight(Math.floor(camPos.x), Math.floor(camPos.z)) > camPos.y + 0.5);
    const pe = this._pe;
    pe.wind[0] = t.windDir[0]; pe.wind[1] = t.windDir[1];
    pe.windSpeed = 0.6 + c.wind * 4 + c.storm * 3;
    pe.wind01 = clamp(c.wind + c.storm * 0.5);
    pe.daylight = 0.12 + this.daylight * 0.9;
    pe.night = night;
    pe.season = this.season;
    pe.temp = t.temp;
    pe.raining = precip;
    pe.density = 1; pe.blight = air.ash;
    this.particles.update(dt, camPos, pe);
    const pp = this.game.player && this.game.player.pos;
    this.shadows.update(dt, sunDir, pp && !(this.game.admin && this.game.admin.camOn) ? v.at.set(pp[0], pp[1], pp[2]) : camPos);
    this.glow.update(dt, camPos, clamp(1 - this.daylight * 1.25 + overcast * 0.2));
  }

  _clouds(dt, camPos, day, overcast, dusk, night, sunDir, sunTint, skyTint, direct, precip) {
    const c = this.cur, t = this.target, w = this._cw, v = this._v;
    // coverage, thickness, height and darkness by the weather: scattered heaps when fair, a grey deck when
    // overcast, a low soft ceiling in rain and snow, thick dark cloud in a storm
    const cover = clamp(0.3 + c.cloud * 0.74 + c.storm * 0.2 + precip * 0.22, 0, 1.06);
    const deck = smoothstep(0.72, 1.0, cover);
    w.cover = cover;
    w.scale = lerp(4.6, 7.5, deck);
    w.thick = lerp(18, 10, deck) + c.storm * 30 + precip * 5;
    w.base = 160 + this.skyLift - c.storm * 30 - clamp(precip) * 16 - deck * 6;      // (over the towers and the mountains of a taller world)
    w.lift = 14 * (1 - deck);
    const g = lerp(1.0, 0.74, deck) * (1 - clamp(precip) * 0.24) * (1 - c.storm * 0.55);
    w.albedo.setRGB(g, g, g * 1.02);
    // light on the clouds: the sun (golden when low) or the moon, and the sky
    const up = sunDir.y > -0.05;
    w.sunDir.copy(up ? sunDir : v.moon);
    if (up) w.sun.copy(sunTint).multiplyScalar(0.72 * clamp((sunDir.y + 0.08) / 0.25) * (1 - overcast * 0.7));
    else w.sun.setRGB(0.1, 0.12, 0.18).multiplyScalar(1 - c.cloud * 0.6);
    w.amb.copy(skyTint).multiplyScalar(0.2 + day * 0.78).lerp(v.tmp.setRGB(0.05, 0.06, 0.1), night * 0.6);
    w.rim = dusk * (1 - overcast * 0.85) * 0.85;
    w.wind[0] = t.windDir[0]; w.wind[1] = t.windDir[1];
    w.speed = 1.6 + c.wind * 6 + c.storm * 5;
    w.flash = this.flash;
    w.flashPos[0] = this.flashPos[0]; w.flashPos[1] = this.flashPos[1];
    w.high = clamp(1 - deck * 1.4 - c.storm) * clamp(0.3 + c.cloud);
    this.clouds.update(dt, camPos, w);
  }

  _precip(dt, camPos) {
    const c = this.cur, t = this.target;
    const world = this.game.world;
    const R = 22;
    const wx = t.windDir[0] * (c.wind * 6 + c.storm * 6), wz = t.windDir[1] * (c.wind * 6 + c.storm * 6);
    const rainN = Math.floor(this.rainN * clamp(c.rain * 1.3));
    const snowN = Math.floor(this.rainN * clamp(c.snow * 1.3));
    const enabled = this.game.settings ? this.game.settings.graphics.weather_particles !== false : true;
    // drops and flakes fall until they reach the highest block that keeps rain off (world.rainHeight: roofs, leaves,
    // water) - never into a building or under a roof - and start again round the camera above it
    // (none of it falling, and none left from before: nothing to work out, nothing to send to the graphics card, nothing to draw)
    const rain = rainN > 0 && enabled, snow = snowN > 0 && enabled; this.rain.visible = rain || !this.rainGone; this.snow.visible = snow || !this.snowGone;      // (once at the very start all the same: then the graphics card knows how, and the first flake is no jolt)
    const rp = this.rain.geometry.attributes.position.array;
    const d = this.drops;
    if (rain || !this.rainGone) for (let i = 0; i < this.rainN; i++) {
      let x = d[i * 4], y = d[i * 4 + 1], z = d[i * 4 + 2];
      if (i >= rainN || !enabled) { rp.fill(0, i * 6, i * 6 + 6); continue; }
      const speed = d[i * 4 + 3] || 18;
      y -= speed * dt; x += wx * dt; z += wz * dt;
      const ground = world.rainHeight(Math.floor(x), Math.floor(z));
      if (y < ground || y < camPos.y - 14 || Math.abs(x - camPos.x) > R || Math.abs(z - camPos.z) > R || !this.precipReady) {
        x = camPos.x + (Math.random() * 2 - 1) * R; z = camPos.z + (Math.random() * 2 - 1) * R;
        y = camPos.y + 10 + Math.random() * 14;
        d[i * 4 + 3] = 16 + Math.random() * 6;
        if (world.rainHeight(Math.floor(x), Math.floor(z)) > y) y = -999;
      }
      d[i * 4] = x; d[i * 4 + 1] = y; d[i * 4 + 2] = z;
      const len = 0.45;
      rp[i * 6] = x; rp[i * 6 + 1] = y; rp[i * 6 + 2] = z;
      rp[i * 6 + 3] = x - wx * 0.02; rp[i * 6 + 4] = y + len; rp[i * 6 + 5] = z - wz * 0.02;
    }
    if (rain || !this.rainGone) this.rain.geometry.attributes.position.needsUpdate = true;
    this.rainGone = !rain;
    this.rainMat.opacity = 0.25 + this.daylight * 0.3;
    // snow
    const sp = this.snow.geometry.attributes.position.array;
    const f = this.flakes;
    if (snow || !this.snowGone) for (let i = 0; i < this.rainN; i++) {
      let x = f[i * 4], y = f[i * 4 + 1], z = f[i * 4 + 2];
      if (i >= snowN || !enabled) { sp[i * 3 + 1] = -9999; continue; }
      y -= (1.2 + (i % 7) * 0.12) * dt * (1 + c.storm);
      x += (wx * 0.8 + Math.sin(this.time * 1.3 + i) * 0.6) * dt;
      z += (wz * 0.8 + Math.cos(this.time * 1.1 + i * 0.7) * 0.6) * dt;
      const ground = world.rainHeight(Math.floor(x), Math.floor(z));
      if (y < ground || y < camPos.y - 12 || Math.abs(x - camPos.x) > R || Math.abs(z - camPos.z) > R || !this.precipReady) {
        x = camPos.x + (Math.random() * 2 - 1) * R; z = camPos.z + (Math.random() * 2 - 1) * R;
        y = camPos.y + 6 + Math.random() * 14;
        if (world.rainHeight(Math.floor(x), Math.floor(z)) > y) y = -9999;
      }
      f[i * 4] = x; f[i * 4 + 1] = y; f[i * 4 + 2] = z;
      sp[i * 3] = x; sp[i * 3 + 1] = y; sp[i * 3 + 2] = z;
    }
    if (snow || !this.snowGone) this.snow.geometry.attributes.position.needsUpdate = true;
    this.snowGone = !snow;
    this.snowMat.opacity = 0.55 + this.daylight * 0.4;
    this.precipReady = true;
  }

  describe() {
    const w = this.weather;
    return w ? (w.label || w.kind || '') : '';
  }
}

// Glow: a soft additive halo round every lamp near the camera - lanterns, hanging and paper lanterns, rune lamps,
// neon, LED panels, lamp blocks and posts, torches, campfires and braziers - so they read as glowing at dusk and
// at night (and indoors, where it is dim, by day as well).  Lamps come from the mesher's emitter lists (emitters.js),
// nearest first; the halos are camera-facing quads in one InstancedBufferGeometry, pulled a little toward the
// camera so a lamp's own faces don't cut them, flickering for flames.  Settings > Graphics "Lamp glow".
// The nearest lamps and signs under the open sky are given to the shader of the world as well (uGlint): when the
// streets are wet they lie mirrored in them, drawn out toward the eye (world.js).
import * as THREE from 'three';
import { EK, EMIT_STRIDE, kindOf, lookOf, faceOf } from './emitters.js';
import { paletteFor, hex } from './kit/palette.js';

const MAX = 360;
const RANGE = 72;
const GLINTS = 10, GLINT_R = 44;

// where a piece's glass is (in sixteenths of its cell, its front to the north), and how large its halo.  Some peoples hang theirs
// otherwise, or have glass of another colour than their lamps indoors
const PLACE = {
  street_light: [8, 10.6, 8, 2.3], floor_lamp: [8, 24, 8, 1.8], table_lamp: [8, 8, 8, 1.5], sconce: [8, 9, 12, 1.5], pendant: [8, 7, 8, 1.7], chandelier: [8, 7, 8, 2.4],
  candles: [8, 6, 8, 1.0], candle_stand: [8, 18, 8, 1.2], ceiling_light: [8, 13.6, 8, 1.9], fire_bowl: [8, 13, 8, 2.2], fire_barrel: [8, 14, 8, 2.2], camp_tripod: [8, 4, 8, 2.2],
  fireside: [8, 4, 7, 2.2], string_lights: [8, 9, 15, 1.3], neon_tube: [8, 8, 14, 1.7], blade_sign: [8, 8, 7, 2.0], fascia_sign: [8, 8, 11, 2.0], lantern_eave: [8, 7, 8, 1.6],
  specimen_tube: [8, 16, 8, 1.7], reclaimer: [8, 12, 4, 1.8], nerve_coil: [8, 16, 8, 1.8], turntable: [8, 16, 8, 1.8], beacon_lens: [8, 8, 8, 3.4], cranium_lamp: [8, 8, 8, 1.4], lamp_bulb: [8, 8, 8, 1.6],
};
const LAMP_AT = { meridian: [8, 13.6, -1.6, 2.3], neo: [8, 7.6, 8, 2.4], works: [8, 9, -1, 2.0] };
const LAMP_GLASS = { neo: '#ff8456', meridian: '#eaf0ff', works: '#ff9a50' };
const FIRE = /^(candles|candle_stand|fire_bowl|fire_barrel|camp_tripod|fireside)$/, SIGN = /^(neon_tube|blade_sign|fascia_sign|string_lights|lantern_eave)$/;
const bright = (c) => { c = hex(c).map((v) => v / 255); const m = Math.max(...c) || 1; return c.map((v) => Math.min(1, (v / m) * 0.85 + 0.15)); };    // the hue at full brightness, a little paler

const VERT = /* glsl */`
in vec3 iPos;
in vec4 iColor;
in vec3 iInfo;
uniform float uTime;
uniform float uDark;
uniform float uFogNear;
uniform float uFogFar;
uniform float uHaze;
out vec2 vQ;
out vec3 vColor;
out float vA;
void main() {
  vec4 mv = viewMatrix * vec4(iPos, 1.0);
  // pulled toward the camera so the lamp's own faces don't cut the halo
  vec3 toCam = normalize(-mv.xyz);
  mv.xyz += toCam * iInfo.y;
  float flick = iInfo.z > 0.5 ? 0.86 + 0.08 * sin(uTime * 11.0 + iColor.a * 7.0) + 0.06 * sin(uTime * 23.0 + iColor.a * 3.0) : 1.0;
  // in fog and mist the light spreads into a wider, softer halo, and far lamps fade into the haze like the world
  float size = iInfo.x * (0.92 + 0.08 * flick) * (1.0 + min(uHaze * 16.0, 0.5));
  float dist = length(mv.xyz);
  float fog = max((1.0 - exp(-dist * uHaze)) * 0.88, smoothstep(uFogNear, uFogFar, dist));
  mv.xy += position.xy * size;
  gl_Position = projectionMatrix * mv;
  vQ = position.xy * 2.0;
  vColor = iColor.rgb;
  // indoors (iColor.a carries how open to the sky the lamp is, 0..1, in its fraction) lamps glow by day too
  float open = fract(iColor.a);
  vA = mix(max(uDark, 0.55), uDark, open) * flick * (1.0 - fog * 0.92);
}`;
const FRAG = /* glsl */`
precision highp float;
uniform float uStrength;
in vec2 vQ;
in vec3 vColor;
in float vA;
out vec4 fragColor;
void main() {
  float r = length(vQ);
  if (r > 1.0) discard;
  float core = pow(1.0 - r, 3.0);
  float halo = pow(1.0 - r, 1.4) * 0.35;
  fragColor = vec4(vColor * (core + halo) * vA * uStrength, 1.0);
}`;

export class Glow {
  constructor(game, scene) {
    this.game = game;
    const quad = new THREE.PlaneGeometry(1, 1);
    const g = new THREE.InstancedBufferGeometry();
    g.index = quad.index;
    g.setAttribute('position', quad.getAttribute('position'));
    this.pos = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3), 3);
    this.color = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4);
    this.info = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3), 3);
    g.setAttribute('iPos', this.pos);
    g.setAttribute('iColor', this.color);
    g.setAttribute('iInfo', this.info);
    g.instanceCount = 0;
    this.geo = g;
    this.mat = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: { uTime: { value: 0 }, uDark: { value: 1 }, uStrength: { value: 0.9 }, uFogNear: { value: 60 }, uFogFar: { value: 110 },
        uHaze: { value: 0.002 } },
    });
    this.mesh = new THREE.Mesh(g, this.mat);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 13;
    scene.add(this.mesh);
    this.version = -1;
    this.center = '';
    this.t = 0;
    this.time = 0;
    this.cand = [];
    // per block: halo colour, size, how far it is pulled toward the camera, flame flicker
    const reg = game.reg.blocks;
    this.reg = reg; this.kitLook = new Map();
    this.glints = [];
    this.look = reg.map((b) => {
      if (!(b.light >= 9)) return null;
      if (b.kit) return { kit: b };
      const c = b.color || [255, 220, 160];
      let col = [c[0] / 255, c[1] / 255, c[2] / 255];
      const m = Math.max(col[0], col[1], col[2]) || 1;
      col = col.map((v) => Math.min(1, (v / m) * 0.85 + 0.15));           // the hue at full brightness, a little paler
      const n = b.name;
      const fire = /torch|campfire|brazier|candle|fireplace|lantern/.test(n);
      if (fire && !/paper/.test(n)) col = [1.0, 0.7, 0.38];
      if (/^lava/.test(n)) return null;
      const cube = b.shape === 'cube' || b.shape === 'station';
      let size = cube ? 2.3 : 1.7;
      if (/torch|candle/.test(n)) size = 1.15;
      if (/campfire|brazier/.test(n)) size = 2.4;
      if (/led_panel|lamp_block|neon/.test(n)) size = 2.6;
      if (/crystal|mushroom|lichen/.test(n)) size = 1.2;
      return { col, size, push: cube ? 0.62 : 0.3, fire: fire ? 1 : 0, strength: /crystal|mushroom|lichen|waypoint/.test(n) ? 0.5 : 1 };
    });
  }

  // a lamp or a lit sign of the kit: its colour, and where in its cell it shines
  _kit(b, word) {
    const key = b.id * 4096 + (word >> 4);
    let L = this.kitLook.get(key);
    if (L) return L;
    const v = lookOf(word), f = faceOf(word), P = paletteFor(b.vt || 'style', v), st = P.style, q = P.m;
    const at = (b.kit === 'street_light' && LAMP_AT[st]) || PLACE[b.kit] || [8, 8, 8, 1.6], fire = FIRE.test(b.kit);
    const c = b.vt === 'color' ? q.dye[1] : b.vt === 'mat' ? q.mat[1] : fire ? '#ffb060' : (b.kit === 'street_light' || b.kit === 'lantern_eave') && LAMP_GLASS[st] || P.b.glow || '#ffd488';
    const [x, y, z] = at, [rx, rz] = [[x, z], [16 - z, x], [16 - x, 16 - z], [z, 16 - x]][f];
    L = { col: bright(c), size: at[3], push: 0.45, fire: fire ? 1 : 0, strength: SIGN.test(b.kit) ? 0.8 : 1, at: [rx / 16, y / 16, rz / 16] };
    this.kitLook.set(key, L);
    return L;
  }

  _gather(cam) {
    const w = this.game.world;
    const ccx = Math.floor(cam.x) >> 4, ccz = Math.floor(cam.z) >> 4;
    const R = Math.ceil(RANGE / 16);
    const cand = [];
    for (let dx = -R; dx <= R; dx++) for (let dz = -R; dz <= R; dz++) {
      const c = w.chunk(ccx + dx, ccz + dz);
      if (!c || !c.emit) continue;
      const e = c.emit;
      for (let i = 0; i < e.length; i += EMIT_STRIDE) {
        const k = kindOf(e[i + 3]);
        if (k !== EK.glow && k !== EK.campfire && k !== EK.brazier) continue;
        let L = this.look[e[i + 4]];
        if (!L) continue;
        if (L.kit) L = this._kit(L.kit, e[i + 3]);
        const at = L.at || [0.5, k === EK.glow ? 0.5 : 0.45, 0.5], x = c.cx * 16 + e[i] + at[0], y = e[i + 1] + at[1], z = c.cz * 16 + e[i + 2] + at[2];
        const d2 = (x - cam.x) ** 2 + (y - cam.y) ** 2 + (z - cam.z) ** 2;
        if (d2 > RANGE * RANGE) continue;
        const sky = w.lightAt(x, y, z)[0] / 15;
        cand.push({ x, y, z, d2, L, open: sky * sky, seed: (e[i] * 7 + e[i + 2] * 13 + e[i + 1]) % 97 });
      }
    }
    cand.sort((a, b) => a.d2 - b.d2);
    this.cand = cand.slice(0, MAX);
    // what can lie mirrored in a wet street: what stands under the open sky, a sign of several boxes as one
    const G = [];
    for (const q of cand) {
      if (q.open < 0.2 || q.d2 > GLINT_R * GLINT_R || q.L.strength < 0.6) continue;
      const o = G.find((r) => Math.abs(r.x - q.x) < 0.7 && Math.abs(r.z - q.z) < 0.7 && q.y < r.y1 + 1.6 && q.y > r.y0 - 1.6);
      if (o) { o.y0 = Math.min(o.y0, q.y); o.y1 = Math.max(o.y1, q.y); o.n++; o.y = (o.y0 + o.y1) / 2; continue; }
      if (G.length < 48) G.push({ x: q.x, y: q.y, z: q.z, y0: q.y, y1: q.y, n: 1, L: q.L });
    }
    this.glints = G;
    // ... and what all the lamps of a town throw up into the night (env.js: its sky)
    const c = [0, 0, 0]; let k = 0;
    for (const q of this.cand) if (q.open > 0.1) { k += q.L.strength; for (let i = 0; i < 3; i++) c[i] += q.L.col[i] * q.L.strength; }
    this.town = { k: Math.min(1, k / 130), col: k ? c.map((v) => v / k) : [1, 0.8, 0.6] };
  }

  // the lamps the wet ground mirrors now: the nearest before the camera, and none at all in the dry or by day
  _glint(cam, dark) {
    const sh = this.game.world.materials.shared, gs = (this.game.settings && this.game.settings.graphics) || {};
    if (!sh.uGlint) return;
    let n = 0;
    if (gs.ground_fx !== false && sh.uWet.value > 0.04 && dark > 0.1 && this.glints.length) {
      const c = this.game.camera, d = this._dir || (this._dir = new THREE.Vector3(0, 0, -1));
      if (c) c.getWorldDirection(d);
      const near = this.glints.map((q) => { const x = q.x - cam.x, z = q.z - cam.z, r = Math.hypot(x, z), ahead = (x * d.x + z * d.z) / (r + 0.01); return [ahead < -0.3 && r > 5 ? 1e9 : r * (1.5 - 0.5 * ahead), q]; })
        .filter((q) => q[0] < GLINT_R * 1.4).sort((a, b) => a[0] - b[0]).slice(0, GLINTS);
      for (const [r, q] of near) {
        sh.uGlint.value[n].set(q.x, q.y, q.z, q.L.strength * dark * Math.min(1.6, 0.8 + 0.2 * q.n) * Math.min(1, Math.max(0, (GLINT_R * 1.4 - r) / 14)));
        sh.uGlintC.value[n].set(...q.L.col, (q.y1 - q.y0) / 2 || 0); n++;
      }
    }
    sh.uGlintN.value = n;
  }

  setFog(near, far, haze) {
    const u = this.mat.uniforms;
    u.uFogNear.value = near; u.uFogFar.value = far; u.uHaze.value = haze;
  }

  // dark: 0 in broad daylight .. 1 at night
  update(dt, cam, dark) {
    this.time += dt;
    const gs = (this.game.settings && this.game.settings.graphics) || {};
    const on = gs.glow !== false;
    this.mesh.visible = on;
    if (!on) return;
    const w = this.game.world;
    const key = (Math.floor(cam.x) >> 3) + ',' + (Math.floor(cam.y) >> 3) + ',' + (Math.floor(cam.z) >> 3);
    this.t -= dt;
    if ((w.emitVersion !== this.version || key !== this.center) && this.t <= 0) {
      this.version = w.emitVersion;
      this.center = key;
      this.t = 0.35;
      this._gather(cam);
      const pos = this.pos.array, col = this.color.array, info = this.info.array;
      let n = 0;
      for (const c of this.cand) {
        const L = c.L;
        pos[n * 3] = c.x; pos[n * 3 + 1] = c.y; pos[n * 3 + 2] = c.z;
        col[n * 4] = L.col[0] * L.strength; col[n * 4 + 1] = L.col[1] * L.strength; col[n * 4 + 2] = L.col[2] * L.strength;
        col[n * 4 + 3] = c.seed + Math.min(0.999, c.open);
        info[n * 3] = L.size; info[n * 3 + 1] = L.push; info[n * 3 + 2] = L.fire;
        n++;
      }
      this.geo.instanceCount = n;
      this.pos.needsUpdate = true; this.color.needsUpdate = true; this.info.needsUpdate = true;
    }
    this.mat.uniforms.uTime.value = this.time;
    this.mat.uniforms.uDark.value = dark;
    this._glint(cam, dark);
  }
}

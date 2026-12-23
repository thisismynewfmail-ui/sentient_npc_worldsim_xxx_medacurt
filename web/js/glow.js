// Glow: a soft additive halo round every lamp near the camera - lanterns, hanging and paper lanterns, rune lamps,
// neon, LED panels, lamp blocks and posts, torches, campfires and braziers - so they read as glowing at dusk and
// at night (and indoors, where it is dim, by day as well).  Lamps come from the mesher's emitter lists (emitters.js),
// nearest first; the halos are camera-facing quads in one InstancedBufferGeometry, pulled a little toward the
// camera so a lamp's own faces don't cut them, flickering for flames.  Settings > Graphics "Lamp glow".
//
// A hive's lamps are set flush in its floors, vaults and walls: a camera-facing halo there sinks half into the face it
// shines from and is cut off along a straight line. So each of them gets two quads: a soft pool lying on that face, no
// wider than the face runs on, and a halo standing off it that fades out toward the face's plane; both in the colour of
// the hall they light (hollow/mood.js), failing with its power.
import * as THREE from 'three';
import { EK, EMIT_STRIDE } from './emitters.js';
import { T, visualBoxes } from './shapes.js';
import { moodUniforms } from './hollow/mood.js';

const MAX = 520;                      // quads in all; the ordinary lamps have one each, a hive's lamp two or more
const PLAIN = 360;
const RANGE = 72;
const FACES = [[0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]];

const VERT = /* glsl */`
in vec3 iPos;
in vec4 iColor;
in vec3 iInfo;
in vec4 iFace;                       // a hive's lamp: the face it shines from, 1 its halo, 2 its pool (0: any other lamp)
uniform vec4 uMoodA, uMoodY, uMoodP;
uniform float uTime;
uniform float uDark;
uniform float uFogNear;
uniform float uFogFar;
uniform float uHaze;
out vec2 vQ;
out vec3 vColor;
out float vA;
out float vH;
void main() {
  vH = 1.0;
  if (iFace.w > 0.5) {
    vec3 n = iFace.xyz;
    vec4 mv;
    if (iFace.w > 1.5) {
      vec3 a = abs(n.y) > 0.5 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0);
      mv = viewMatrix * vec4(iPos + (a * position.x + cross(n, a) * position.y) * iInfo.x, 1.0);
    } else {
      mv = viewMatrix * vec4(iPos, 1.0);
      mv.xyz += normalize(-mv.xyz) * iInfo.y;
      mv.xy += position.xy * iInfo.x;
      if (iInfo.z > 0.0) vH = dot(mat3(viewMatrix) * n, mv.xyz - (viewMatrix * vec4(iPos - n * iInfo.z, 1.0)).xyz);
    }
    gl_Position = projectionMatrix * mv;
    vQ = position.xy * 2.0;
    vColor = iColor.rgb;
    float pw = iPos.y >= uMoodY.x ? uMoodP.x : (iPos.y >= uMoodY.y ? uMoodP.y : uMoodP.z);
    vA = mix(0.8, uDark, fract(iColor.a)) * mix(0.16, 1.0, smoothstep(0.05, 0.6, pw)) * (1.0 - 0.95 * uMoodP.w) * exp(-length(mv.xyz) * uMoodA.w * 0.04 * uMoodY.w);
    return;
  }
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
in float vH;
out vec4 fragColor;
void main() {
  float r = length(vQ);
  if (r > 1.0) discard;
  float core = pow(1.0 - r, 3.0);
  float halo = pow(1.0 - r, 1.4) * 0.35;
  fragColor = vec4(vColor * (core + halo) * vA * uStrength * smoothstep(0.0, 0.5, vH), 1.0);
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
    this.face = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4);
    g.setAttribute('iFace', this.face);
    g.instanceCount = 0;
    this.geo = g;
    this.mat = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: { uTime: { value: 0 }, uDark: { value: 1 }, uStrength: { value: 0.9 }, uFogNear: { value: 60 }, uFogFar: { value: 110 },
        uHaze: { value: 0.002 }, uMoodA: moodUniforms().uMoodA, uMoodY: moodUniforms().uMoodY, uMoodP: moodUniforms().uMoodP },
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
    this.look = reg.map((b) => {
      if (!(b.light >= 9)) return null;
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
      // (a hive's landing field: a hundred lamps side by side, each only a breath of light)
      return { col, size, push: cube ? 0.62 : 0.3, fire: fire ? 1 : 0, strength: /crystal|mushroom|lichen|waypoint/.test(n) ? 0.5 : n === 'hollow_pad' ? 0.12 : 1, flush: /^hollow_(lamp|vein)$/.test(n), vine: b.shape === 'vine', hive: /^hollow_/.test(n) };
    });
  }

  _gather(cam) {
    const w = this.game.world;
    const ccx = Math.floor(cam.x) >> 4, ccz = Math.floor(cam.z) >> 4;
    const R = Math.ceil(RANGE / 16);
    const cand = [], hub = this.game.hollow, decks = hub && hub.decks, mood = hub && hub.mood;
    for (let dx = -R; dx <= R; dx++) for (let dz = -R; dz <= R; dz++) {
      const c = w.chunk(ccx + dx, ccz + dz);
      if (!c || !c.emit) continue;
      const e = c.emit;
      for (let i = 0; i < e.length; i += EMIT_STRIDE) {
        const k = e[i + 3];
        if (k !== EK.glow && k !== EK.campfire && k !== EK.brazier) continue;
        const L = this.look[e[i + 4]];
        if (!L) continue;
        const x = c.cx * 16 + e[i] + 0.5, y = e[i + 1] + (k === EK.glow ? 0.5 : 0.45), z = c.cz * 16 + e[i + 2] + 0.5;
        const d2 = (x - cam.x) ** 2 + (y - cam.y) ** 2 + (z - cam.z) ** 2;
        if (d2 > RANGE * RANGE) continue;
        if (L.flush) {
          if (decks && decks.hides && decks.hides(x, y, z)) continue;
          if (!L.vine) { this._flush(cand, w, mood, L, x, y, z, d2, null); continue; }
          // (a vein on a wall: the light of the wall's face behind it)
          const B = visualBoxes(e[i + 4], w.getMeta(Math.floor(x), Math.floor(y), Math.floor(z)), null), b = B && B[0];
          if (b) { const a = b[0] + b[3] - 1, q = b[2] + b[5] - 1, nx = Math.abs(a) > Math.abs(q) ? -Math.sign(a) : 0, nz = nx ? 0 : -Math.sign(q); if (nx || nz) this._flush(cand, w, mood, L, x - nx, y, z - nz, d2, [nx, 0, nz]); }
          continue;
        }
        const sky = w.lightAt(x, y, z)[0] / 15;
        cand.push({ x, y, z, d2, L, open: sky * sky, seed: (e[i] * 7 + e[i + 2] * 13 + e[i + 1]) % 97, col: L.hive && mood ? this._hue(mood.at(x, y, z)) : null });
      }
    }
    cand.sort((a, b) => a.d2 - b.d2);
    let n = 0;
    this.cand = cand.filter((c) => c.face || n++ < PLAIN).slice(0, MAX);
  }
  // a hall's colour as its lamps' halos have it, a little paler (null outside one)
  _hue(S) {
    if (!S) return null;
    const m = Math.max(S[0], S[1], S[2], 1e-3);
    return [(S[0] / m) * 0.88 + 0.12, (S[1] / m) * 0.88 + 0.12, (S[2] / m) * 0.88 + 0.12];
  }
  // a lamp set flush in a hive's wall, vault or floor: for each of its open faces (or the one given) a pool lying on it, as
  // wide as the face runs on round it (1.5 to 5 m across), and one halo
  _flush(cand, w, mood, L, x, y, z, d2, only) {
    const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), solid = (i, j, k) => T.opaque[Math.max(0, w.get(i, j, k))] === 1;
    let n = 0, sx = 0, sy = 0, sz = 0, sky = 0;
    const seed = (X * 7 + Z * 13 + Y) % 97, out = [];
    for (const [a, b, c] of FACES) {
      if (only ? a !== only[0] || b !== only[1] || c !== only[2] : solid(X + a, Y + b, Z + c)) continue;
      n++; sx += a; sy += b; sz += c;
      sky = Math.max(sky, w.lightAt(X + a, Y + b, Z + c)[0] / 15);
      const ux = a ? 0 : 1, uy = a ? 1 : 0, vy = c ? 1 : 0, vz = c ? 0 : 1;        // two axes along the face
      let r = 0;
      for (let q = 1; q <= 2 && r === q - 1; q++) {
        let ok = true;
        for (let i = -q; i <= q && ok; i += q) for (let k = -q; k <= q && ok; k += q) {
          const dx = i * ux, dy = i * uy + k * vy, dz = k * vz;
          ok = solid(X + dx, Y + dy, Z + dz) && !solid(X + dx + a, Y + dy + b, Z + dz + c);
        }
        if (ok) r = q;
      }
      out.push([a, b, c, r === 2 ? 5 : r === 1 ? 3 : 1.5]);
    }
    if (!n) return;
    const col = (mood && this._hue(mood.at(x + sx * 0.8, y + sy * 0.8, z + sz * 0.8))) || L.col;
    const open = sky * sky, l = Math.hypot(sx, sy, sz);
    for (const f of out) cand.push({ x: x + f[0] * 0.515, y: y + f[1] * 0.515, z: z + f[2] * 0.515, d2, L, open, seed, col, k: (f[1] > 0 ? 0.6 : 0.45) * (only ? 0.75 : 1), face: [f[0], f[1], f[2], 2], info: [f[3], 0, 0] });
    if (l > 0.5) { sx /= l; sy /= l; sz /= l; }
    cand.push({ x: x + sx * 0.8, y: y + sy * 0.8, z: z + sz * 0.8, d2, L, open, seed, col, k: only ? 0.4 : 0.5, face: [sx, sy, sz, 1], info: [only ? 1.5 : 1.9, 0.1, n === 1 ? 0.3 : 0] });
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
    const hub = this.game.hollow, md = hub && hub.mood, D = hub && hub.decks;
    // (a hive's lamps are gathered for the decks and wells that are seen: again when those change)
    let seen = 0;
    if (D && D.cur && D.see) {
      for (let i = 0; i < 4; i++) if (D.see[i]) seen |= 1 << i;
      const L = D.cur.wells;
      for (let i = 0; i < L.length && i < 24; i++) if (L[i].seen) seen |= 16 << i;
    }
    const key = (Math.floor(cam.x) >> 3) + ',' + (Math.floor(cam.y) >> 3) + ',' + (Math.floor(cam.z) >> 3) + (md && md.on > 0 ? md.key + '/' + seen : '');
    this.t -= dt;
    if ((w.emitVersion !== this.version || key !== this.center) && this.t <= 0) {
      this.version = w.emitVersion;
      this.center = key;
      this.t = 0.35;
      this._gather(cam);
      const pos = this.pos.array, col = this.color.array, info = this.info.array, face = this.face.array;
      let n = 0;
      for (const c of this.cand) {
        const L = c.L, F = c.face, C = c.col || L.col, k = L.strength * (c.k || 1);
        pos[n * 3] = c.x; pos[n * 3 + 1] = c.y; pos[n * 3 + 2] = c.z;
        col[n * 4] = C[0] * k; col[n * 4 + 1] = C[1] * k; col[n * 4 + 2] = C[2] * k;
        col[n * 4 + 3] = c.seed + Math.min(0.999, c.open);
        if (c.info) { info[n * 3] = c.info[0]; info[n * 3 + 1] = c.info[1]; info[n * 3 + 2] = c.info[2]; } else { info[n * 3] = L.size; info[n * 3 + 1] = L.push; info[n * 3 + 2] = L.fire; }
        for (let i = 0; i < 4; i++) face[n * 4 + i] = F ? F[i] : 0;
        n++;
      }
      this.geo.instanceCount = n;
      this.pos.needsUpdate = true; this.color.needsUpdate = true; this.info.needsUpdate = true; this.face.needsUpdate = true;
    }
    this.mat.uniforms.uTime.value = this.time;
    this.mat.uniforms.uDark.value = dark;
  }
}

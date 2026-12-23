// The Hollow's effects and sounds (docs/hollow.md "Effects"): every 'hollow_*' fx the server sends, drawn where it
// happens and heard as loud as it is near - a shimmer over a body and sparks drawn off her toward the alien whose touch
// took her things (hollow_strip), a Mask's grown face sloughing away in dark flakes and a green burst (hollow_shed), a
// faint ripple over a new face (hollow_mask), a gem's flash and sparkle (hollow_gem), the beam's sweep (hollow_beam),
// the neural lash's arc (hollow_stun), the hive mark burning into a hand (hollow_mark), the Choir Organ's chord and its
// dissonance (hollow_chord), an alien's screech (hollow_screech), a geode cracking off (hollow_crack), a crown's pulse
// (hollow_pulse) and a harrow-ship touching down (hollow_land).
//
// The factory's effects (CLIENT 8.1-8.4; integration 3.5): the generic ones drawn here - a line vented (hollow_vent: a
// puff of vapour coloured by what it carried, dry), a machine jammed (hollow_jam: a grinding stop, a puff of dust), a
// device grown out of its husk (hollow_grow: the chitin husk cracking and falling away - audit A5: a chitin burl), a
// governor overloaded (hollow_overload: sparks and smoke, no flash), a flask or vial taken (hollow_flask: a glint of
// glass) - and the sound of every one of them, the device-bound ones too (a kind's onFx draws those: the arc, the peal,
// the haze, the startle bell, the bobbin, the heart, the lung's strike, the scream, the sighting, the missing vial), a
// capsule's rush and the stations' irises (hollow_capsule: the conduits draw the trip), a noisy hold's rising whine at
// the device (hollow_hold_noise). On a deck the camera cannot see (the hub's hides) nothing is drawn and it is heard 9 dB
// quieter a deck boundary. And the factory's two landmarks, heard on every deck of the nearest v2 hive within 220 m,
// independent of the devices' nearest three: the Heart's beat (one beat a beat of its tile's bpm; silent when it stops:
// its absence is the alarm) and the Lung's breath (one persistent graph following its phase; silent while it is held),
// each halved a deck boundary.
//
// Light rule (display.js's): nothing strobes. Flashes rise and fall once, eased, over at least 0.45 s; pulses are at
// most 2 Hz and +/-22 %; no brightness is ever picked at random per frame.
//
// Also the small kit the ship (ufo.js) and the tethers (tether.js) share: the camera drawn, the terrain's haze on
// their own materials, soft textures made without a canvas, the ground under a point, and a once-only guard for sounds
// two parts could both play.
import * as THREE from 'three';
import { clamp } from '../util.js';
import { T, topHeight } from '../shapes.js';
import { landmarkGain, deckGain } from '../audio.js';

export const TAU = Math.PI * 2;
export const GREEN = 0x5dff8a;
export const ease = (x) => { const t = clamp(x); return t * t * (3 - 2 * t); };
const bump = (k) => Math.sin(Math.PI * clamp(k));                      // up and down once: a flash, never a strobe

// ------------------------------------------------------------------------------------------------------ the kit
// the camera being drawn (the overseer's while F6 shows it)
export function camOf(game) {
  const a = game && game.admin;
  return a && a.camOn && a.camera ? a.camera : (game && game.camera) || null;
}

// The terrain's haze (world.js): its colour toward the horizon, its warm glow toward the sun, its density and the
// loaded world's edge fog - the very uniform objects the chunks are drawn with, so whatever env.js sets reaches these
// too. (Stand-ins with world.js's defaults when there is no world, as in a test.)
let _hzLocal = null;
export function hazeU(game) {
  const sh = game && game.world && game.world.materials && game.world.materials.shared;
  if (sh && sh.uHaze && sh.uFogColor && sh.uFogSun && sh.uHazeDir) return sh;
  if (!_hzLocal) {
    _hzLocal = { uFogColor: { value: new THREE.Color(0.6, 0.7, 0.8) }, uFogSun: { value: new THREE.Color(0, 0, 0) }, uHazeDir: { value: new THREE.Vector3(0, 1, 0) },
      uHaze: { value: 0.0016 }, uFogNear: { value: 60 }, uFogFar: { value: 110 } };
  }
  return _hzLocal;
}
// how much haze lies between the camera and something d metres away (0..0.88), as the terrain shader has it
export function hazeAt(U, d) { return (1 - Math.exp(-Math.max(0, d) * (U.uHaze.value || 0))) * 0.88; }

const HZ_PARS = 'uniform vec3 uHzColor;\nuniform vec3 uHzSun;\nuniform vec3 uHzDir;\nuniform float uHzHaze;\nuniform float uHzMin;\nvarying vec3 vHzView;\n';
const HZ_CORE = `
	float hzD = length( vHzView );
	vec3 hzV = normalize( transpose( mat3( viewMatrix ) ) * vHzView );
	float hz = max( ( 1.0 - exp( - hzD * uHzHaze ) ) * 0.88, uHzMin );`;
// A built-in material (Basic, Phong...) fading into the haze like the land: mixed toward the haze colour (a surface), or
// dimmed by it (additive light: it fades, it never turns the colour of the fog). uMin {value}: a floor for the fog -
// the loaded world's edge fog, for something standing on the ground. The colour is mixed after the colour-space
// conversion, as the terrain (which writes its colour as it is) does.
export function hazed(mat, U, uMin = null, add = false) {
  const um = uMin || { value: 0 };
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uHzColor = U.uFogColor; sh.uniforms.uHzSun = U.uFogSun; sh.uniforms.uHzDir = U.uHazeDir; sh.uniforms.uHzHaze = U.uHaze;
    sh.uniforms.uHzMin = um;
    sh.vertexShader = 'varying vec3 vHzView;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n\tvHzView = mvPosition.xyz;');
    sh.fragmentShader = HZ_PARS + sh.fragmentShader.replace('#include <fog_fragment>', '{' + HZ_CORE + (add
      ? '\n\tgl_FragColor.rgb *= 1.0 - hz;\n}'
      : '\n\tvec3 hzC = uHzColor + uHzSun * pow( max( 0.0, dot( hzV, uHzDir ) ), 5.0 );\n\tgl_FragColor.rgb = mix( gl_FragColor.rgb, hzC, hz );\n}'));
  };
  mat.customProgramCacheKey = () => 'hollow-haze-1-' + (add ? 'a' : 'm');
  mat.userData.uHzMin = um;
  return mat;
}

// soft textures computed, not painted (no canvas needed): white, the alpha a profile of the distance from the centre
export function radialTex(size, fn) {
  const d = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const r = Math.hypot(((x + 0.5) / size) * 2 - 1, ((y + 0.5) / size) * 2 - 1);
      const i = (y * size + x) * 4;
      d[i] = d[i + 1] = d[i + 2] = 255;
      d[i + 3] = Math.round(clamp(fn(r)) * 255);
    }
  }
  const t = new THREE.DataTexture(d, size, size, THREE.RGBAFormat);
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  return t;
}

// the top of the ground under (x, z) below height y (the first block with a top, a liquid's surface) - null when that
// column isn't loaded or nothing is within depth
export function groundBelow(world, x, y, z, depth = 48) {
  if (!world || !world.get || !Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) return null;
  const bx = Math.floor(x), bz = Math.floor(z);
  let yy = Math.min(Math.floor(y), 160);
  const end = Math.max(0, yy - depth);
  for (; yy >= end; yy--) {
    const id = world.get(bx, yy, bz);
    if (id < 0) return null;
    if (!id) continue;
    if (!T.solid) return yy + 1;                       // (no block tables: anything there is ground)
    if (T.liquid && T.liquid[id]) return yy + 0.9;
    let top = null;
    try { top = topHeight(id, world.getMeta ? world.getMeta(bx, yy, bz) : 0); } catch (e) { top = null; }
    if (top !== null && top > 0) return yy + top;
  }
  return null;
}

// a sound two parts might both play for the same moment (the beam's sweep: its fx and the ship seeing it open) plays once
export function claimOnce(hub, key, sec = 2.5) {
  const now = performance.now() / 1000;
  if (!hub) return true;
  const m = hub._once || (hub._once = new Map());
  const t = m.get(key);
  if (t !== undefined && now - t < sec) return false;
  m.set(key, now);
  if (m.size > 64) for (const [k, v] of m) if (now - v > 10) m.delete(k);
  return true;
}

// pixels per metre at one metre from the camera (a point's size on screen: size * this / depth)
export function pxScale(game, cam) {
  const r = game && game.renderer;
  let h = 0;
  try { if (r && r.getDrawingBufferSize) h = r.getDrawingBufferSize(_v2).y; } catch (e) { h = 0; }
  if (!h) h = (typeof window !== 'undefined' && window.innerHeight) || 720;
  const fov = cam && Number.isFinite(cam.fov) ? cam.fov : 70;
  return h / (2 * Math.tan((fov * Math.PI) / 360));
}
const _v2 = new THREE.Vector2();

// shaders shared by the parts
export const NOISE_GLSL = /* glsl */`
float hHash(vec2 p) {
  uint h = uint(int(floor(p.x))) * 374761393u + uint(int(floor(p.y))) * 668265263u;
  h = (h ^ (h >> 13u)) * 1274126177u;
  h ^= h >> 16u;
  return float(h & 0xffffffu) / 16777216.0;
}
float hNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hHash(i), hHash(i + vec2(1.0, 0.0)), u.x), mix(hHash(i + vec2(0.0, 1.0)), hHash(i + vec2(1.0, 1.0)), u.x), u.y);
}`;
// a column of light (a cylinder or cone, uv.y 0 at its foot .. 1 at its top): drifting noise, a fresnel rim, scan bands,
// ripples running up it (uRipple), fading at both ends and into the haze. Drawn twice: the back faces, then the front.
export const COLUMN_VERT = /* glsl */`
out vec3 vWorld;
out vec3 vNormal;
out float vY;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vWorld = w.xyz;
  vNormal = normalize(mat3(modelMatrix) * normal);
  vY = uv.y;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
export const COLUMN_FRAG = /* glsl */`
precision highp float;
uniform float uTime, uIntensity, uRipple, uScan, uHeight, uSide, uHzHaze, uFadeTop, uFadeBot, uDrift;
uniform vec3 uColor;
in vec3 vWorld;
in vec3 vNormal;
in float vY;
out vec4 fragColor;
${NOISE_GLSL}
void main() {
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(normalize(vNormal), V)), 2.0);
  vec2 q = vec2((vWorld.x + vWorld.z) * 1.6, vWorld.y * 1.6 - uTime * uDrift);
  float n = hNoise(q) * 0.6 + hNoise(q * 2.7 + 3.1) * 0.4;
  float scan = uScan * smoothstep(0.9, 1.0, fract(vY * uHeight * 2.0 - uTime * 0.6));
  float r1 = vY - fract(uTime * 0.45), r2 = vY - fract(uTime * 0.45 + 0.5);
  float rip = uRipple * (exp(-r1 * r1 * 64.0) + exp(-r2 * r2 * 64.0));
  float ends = smoothstep(0.0, max(uFadeBot, 1e-3), vY) * smoothstep(1.0, 1.0 - max(uFadeTop, 1e-3), vY);
  float a = ((0.06 + 0.12 * n) + fres * (0.3 + 0.4 * n) + scan * 0.2 + rip * 0.55) * ends;
  a *= uIntensity * (uSide < 0.5 ? 0.55 : 1.0);
  a *= 1.0 - (1.0 - exp(-length(vWorld - cameraPosition) * uHzHaze)) * 0.88;
  fragColor = vec4(uColor * a * 1.5, a);
}`;
export function columnUniforms(U, color) {
  return { uTime: { value: 0 }, uIntensity: { value: 1 }, uRipple: { value: 0 }, uScan: { value: 0 }, uHeight: { value: 2 }, uFadeTop: { value: 0.15 },
    uFadeBot: { value: 0.06 }, uDrift: { value: 0.9 }, uHzHaze: U.uHaze, uColor: { value: new THREE.Color(color) } };
}
// the back pass and the front pass of a column (the uniforms shared: one write updates both)
export function columnMats(u) {
  return [THREE.BackSide, THREE.FrontSide].map((side, i) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: COLUMN_VERT,
    fragmentShader: COLUMN_FRAG, uniforms: Object.assign({}, u, { uSide: { value: i } }), transparent: true, depthWrite: false,
    blending: THREE.AdditiveBlending, side, toneMapped: false, fog: false }));
}
// glowing points: a size in metres (never under uMinPx pixels - a far light still reads, dimmer), soft round, additive
export const GLOWPT_VERT = /* glsl */`
in vec3 aCol;
in float aSize;
uniform float uScale, uMinPx, uHzHaze;
out vec3 vCol;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  float px = aSize * uScale / max(-mv.z, 0.05);
  gl_PointSize = clamp(px, uMinPx, 256.0);
  // a light far off: never smaller than uMinPx, and brighter as it shrinks (a lamp seen from afar is a bright point)
  float far = uMinPx > 0.0 ? clamp((uMinPx * 2.0 - px) / (uMinPx * 1.5), 0.0, 1.0) : 0.0;
  vCol = aCol * (1.0 + 1.6 * far) * (1.0 - (1.0 - exp(-length(mv.xyz) * uHzHaze)) * 0.88);
}`;
export const GLOWPT_FRAG = /* glsl */`
precision highp float;
in vec3 vCol;
out vec4 fragColor;
void main() {
  vec2 c = gl_PointCoord * 2.0 - 1.0;
  float r2 = dot(c, c);
  if (r2 > 1.0) discard;
  float a = exp(-r2 * 3.2) * (1.0 - r2);
  fragColor = vec4(vCol, a);
}`;
export function glowPoints(n, U, minPx = 0) {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(n * 3), col = new Float32Array(n * 3), size = new Float32Array(n);
  for (let i = 0; i < n; i++) pos[i * 3 + 1] = -1e4;
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute('aCol', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute('aSize', new THREE.BufferAttribute(size, 1).setUsage(THREE.DynamicDrawUsage));
  const mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: GLOWPT_VERT, fragmentShader: GLOWPT_FRAG,
    uniforms: { uScale: { value: 800 }, uMinPx: { value: minPx }, uHzHaze: U.uHaze }, transparent: true, depthWrite: false,
    blending: THREE.AdditiveBlending, toneMapped: false, fog: false });
  const pts = new THREE.Points(geo, mat);
  pts.frustumCulled = false;
  pts.renderOrder = 17;
  return { pts, geo, mat, pos, col, size };
}

// soft particles (dust, smoke, dark flakes): blended, not added - they can darken; lit by the day
const SOFT_VERT = /* glsl */`
in vec4 aCol;
in float aSize;
in float aRot;
in float aShape;
uniform float uScale, uHzHaze, uLight;
uniform vec3 uHzColor;
out vec4 vCol;
out float vRot;
out float vShape;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = clamp(aSize * uScale / max(-mv.z, 0.05), 0.0, 384.0);
  float hz = (1.0 - exp(-length(mv.xyz) * uHzHaze)) * 0.88;
  vCol = vec4(mix(aCol.rgb * uLight, uHzColor, hz), aCol.a);
  vRot = aRot;
  vShape = aShape;
}`;
const SOFT_FRAG = /* glsl */`
precision highp float;
in vec4 vCol;
in float vRot;
in float vShape;
out vec4 fragColor;
void main() {
  vec2 c = gl_PointCoord * 2.0 - 1.0;
  float a;
  if (vShape > 0.5) {                                   // a flake: a ragged shard turning as it falls
    float cs = cos(vRot), sn = sin(vRot);
    vec2 r = vec2(c.x * cs - c.y * sn, c.x * sn + c.y * cs);
    a = step(abs(r.x) * 1.25 + abs(r.y) * 0.7 + 0.1 * sin(r.x * 9.0 + vRot * 3.0), 0.82);
  } else {
    float r2 = dot(c, c);
    a = smoothstep(1.0, 0.0, r2) * 0.8;
  }
  a *= vCol.a;
  if (a < 0.01) discard;
  fragColor = vec4(vCol.rgb, a);
}`;

// ------------------------------------------------------------------------------------------------------ the effects
const SPARKS = 360;
const SOFT = 240;
const HEAR = { hollow_strip: 40, hollow_shed: 45, hollow_mask: 14, hollow_gem: 36, hollow_beam: 150, hollow_stun: 45, hollow_mark: 18,
  hollow_chord: 90, hollow_screech: 140, hollow_crack: 45, hollow_pulse: 30, hollow_land: 120,
  // the factory's (CLIENT 8.2's HEAR column; the overload's bang and a noisy hold's 32 m as CONTROLS has them)
  hollow_arc: 80, hollow_peal: 120, hollow_haze: 30, hollow_startle: 30, hollow_capsule: 40, hollow_bobbin: 16, hollow_flask: 16, hollow_heart: 200,
  hollow_strike: 60, hollow_scream: 90, hollow_seen: 20, hollow_missing: 25, hollow_vent: 40, hollow_jam: 40, hollow_grow: 30, hollow_overload: 60,
  hollow_hold_noise: 32 };
// a vented line's vapour by what it carried (sap amber, pneuma clear, heat ember, air pale; else a haze): rgb, alpha
const VENT = { sap: [0.86, 0.62, 0.24, 0.5], pneuma: [0.8, 0.85, 0.9, 0.28], heat: [0.95, 0.5, 0.24, 0.42], air: [0.9, 0.92, 0.94, 0.26] };
const VENT_HAZE = [0.62, 0.62, 0.68, 0.38];
// a flask's glint by what it holds (haem, bloom, ichor, serum)
const FLASK = { haem: 0xb03040, bloom: 0xc8d870, ichor: 0x60e090, serum: 0xf0dc90 };
// a noisy hold's whine: how long it rises (the hold's seconds: CONTROLS 3.6's governor push 3 s, its housing 1 s)
const WHINE_S = { ov_push: 3, ov_open: 1 };
const LM_R = 220;               // the landmarks: heard from the nearest v2 hive within this (CLIENT 8.4)
const WAY_R = 16;                // the racks overhead: the nearest line is heard within this
const LM_PICK = 0.5;            // ... the nearest Heart and Lung looked for again this often (s)
const HO_BPM = 40;              // a Heart in a handover idles on its own slow beat (CLIENT 6.20: ho)
const EASE_K = 1.3;             // a Lung eased breathes this much slower (CLIENT 6.12: ease)
// gems by the words in their item key: a colour and the chime's pitch
const GEMS = [['diamond', 0xe8fbff, 1.26], ['emerald', 0x3dff8a, 0.94], ['sapphire', 0x4a86ff, 0.89], ['ruby', 0xff3355, 0.84],
  ['amethyst', 0xb36bff, 1.12], ['topaz', 0xffc94a, 1.06], ['garnet', 0xd0284a, 0.8], ['citrine', 0xffd84a, 1.02], ['opal', 0xd8f4ff, 1.18],
  ['jade', 0x6fd89a, 0.92], ['quartz', 0xf2f0ff, 1.0], ['lumen', 0x9dffc0, 1.1]];
function gemLook(k) {
  const s = String(k || '').toLowerCase();
  for (const g of GEMS) if (s.includes(g[0])) return g;
  return ['?', 0xeaf6ff, 1.0];
}
// the factory's effects (CLIENT 8.2, integration 3.5): fx.js draws the generic ones and sounds every one
const FACTORY = new Set(['hollow_arc', 'hollow_peal', 'hollow_haze', 'hollow_startle', 'hollow_capsule', 'hollow_bobbin', 'hollow_flask', 'hollow_heart',
  'hollow_strike', 'hollow_scream', 'hollow_seen', 'hollow_missing', 'hollow_vent', 'hollow_jam', 'hollow_grow', 'hollow_overload', 'hollow_hold_noise']);

export class HollowFx {
  constructor(game, hub) {
    this.game = game;
    this.hub = hub;
    this.fx = [];
    this.time = 0;
    this.S = null;
    this._errs = new Map();
    this.disposed = false;
    this.group = new THREE.Group();
    this.group.name = 'hollow-fx';
    if (game && game.scene) game.scene.add(this.group);
    this._v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    // the landmarks (CLIENT 8.4): the nearest Heart and Lung, the beat's phase, the breath's graph and phase
    this.lm = { heart: null, lung: null, pickT: 0, ph: 0, stopped: 0, breath: null, bph: 0, lv: -1, lk: null };
    this.wy = { hum: null, t: 0, tick: 0, n: 0, gap: 0 };                                // (the racks overhead: _ways)
  }

  // the shared pieces, made with the first effect
  _shared() {
    if (this.S) return this.S;
    const U = hazeU(this.game);
    const S = this.S = { U };
    S.sphere = new THREE.SphereGeometry(1, 12, 8);
    S.ring = new THREE.TorusGeometry(1, 0.03, 5, 40);
    S.ring.rotateX(Math.PI / 2);
    S.col = new THREE.CylinderGeometry(1, 1, 1, 32, 1, true);
    S.col.translate(0, 0.5, 0);
    S.dot = radialTex(32, (r) => Math.exp(-r * r * 3.5) * (1 - r));
    S.line = radialTex(32, (r) => Math.exp(-r * r * 6));
    // sparks (additive) and soft particles (blended): pools of their own, one draw each
    const sp = glowPoints(SPARKS, U, 0);
    S.sp = Object.assign(sp, { vel: new Float32Array(SPARKS * 3), life: new Float32Array(SPARKS), max: new Float32Array(SPARKS),
      rgb: new Float32Array(SPARKS * 3), grav: new Float32Array(SPARKS), drag: new Float32Array(SPARKS), sz: new Float32Array(SPARKS), next: 0, live: 0 });
    this.group.add(sp.pts);
    const geo = new THREE.BufferGeometry();
    const pos = new Float32Array(SOFT * 3), col = new Float32Array(SOFT * 4), size = new Float32Array(SOFT), rot = new Float32Array(SOFT), shape = new Float32Array(SOFT);
    for (let i = 0; i < SOFT; i++) pos[i * 3 + 1] = -1e4;
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('aCol', new THREE.BufferAttribute(col, 4).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('aSize', new THREE.BufferAttribute(size, 1).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('aRot', new THREE.BufferAttribute(rot, 1).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('aShape', new THREE.BufferAttribute(shape, 1).setUsage(THREE.DynamicDrawUsage));
    const mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: SOFT_VERT, fragmentShader: SOFT_FRAG,
      uniforms: { uScale: { value: 800 }, uHzHaze: U.uHaze, uHzColor: U.uFogColor, uLight: { value: 1 } }, transparent: true, depthWrite: false,
      blending: THREE.NormalBlending, toneMapped: false, fog: false });
    const pts = new THREE.Points(geo, mat);
    pts.frustumCulled = false;
    pts.renderOrder = 16;
    this.group.add(pts);
    S.soft = { pts, geo, mat, pos, col, size, rot, shape, vel: new Float32Array(SOFT * 3), life: new Float32Array(SOFT), max: new Float32Array(SOFT),
      rgba: new Float32Array(SOFT * 4), grav: new Float32Array(SOFT), drag: new Float32Array(SOFT), s0: new Float32Array(SOFT), s1: new Float32Array(SOFT),
      spin: new Float32Array(SOFT), next: 0, live: 0 };
    return S;
  }

  // ------------------------------------------------------------------------------------- where things are
  _ent(id) { const E = this.game.entities; return id != null && E && E.map ? E.map.get(id) || null : null; }
  _model(e) { return e && e.model && e.model.j && e.model.B ? e.model : null; }
  // a joint's point (skin pixels in the joint's frame) in the world, the body posed as drawn this frame
  _joint(e, name, x, y, z, out) {
    const m = this._model(e);
    const j = m && m.j[name];
    if (!j) return null;
    e.obj && e.obj.updateMatrixWorld(true);
    return j.localToWorld(out.set(x, y, z));
  }
  _headPt(e, out) {
    const p = this._joint(e, 'head', 0, 4, -1, out);
    if (p) return p;
    const at = e && e.pos;
    return at ? out.set(at[0], at[1] + 1.55, at[2]) : null;
  }
  _chestPt(e, out) {
    const m = this._model(e);
    if (m) { const p = this._joint(e, 'chest', 0, m.B.chestH * 0.5, 0, out); if (p) return p; }
    const at = e && e.pos;
    return at ? out.set(at[0], at[1] + 1.2, at[2]) : null;
  }
  _handPt(e, out) {
    const m = this._model(e);
    if (m && m.gripPoint) { try { if (m.gripPoint(out)) return out; } catch (err) { /* fall back */ } }
    if (m && m.j.gripR) { e.obj && e.obj.updateMatrixWorld(true); return m.j.gripR.getWorldPosition(out); }
    return this._chestPt(e, out);
  }
  _crownPt(e, out) {
    const m = this._model(e);
    if (m && m.crownPoint) { try { if (m.crownPoint(out)) return out; } catch (err) { /* fall back */ } }
    return this._joint(e, 'head', 0, 8.6, 0.4, out) || (e && e.pos ? out.set(e.pos[0], e.pos[1] + 1.8, e.pos[2]) : null);
  }
  _vec(p, out) { return Array.isArray(p) && p.length >= 3 && p.every(Number.isFinite) ? out.set(p[0], p[1], p[2]) : null; }
  _dist(p) {
    const cam = camOf(this.game);
    return cam && p ? cam.position.distanceTo(p) : 0;
  }
  _loud(kind, d) { return clamp(1 - d / (HEAR[kind] || 40), 0.04, 1); }
  // above the overseer's cutaway (F6) nothing is drawn, as the people there are not
  _cut(y) { const a = this.game.admin; return !!(a && a.cutAt && Number.isFinite(y) && y >= a.cutAt() + 0.5); }

  // ------------------------------------------------------------------------------------- the effects
  onFx(m) {
    if (this.disposed || !m || typeof m.kind !== 'string') return;
    try { this._onFx(m); } catch (err) { this._fail('fx ' + m.kind, err); }
  }

  _onFx(m) {
    this._shared();
    const k = m.kind, au = this.game.audio, snd = !!(au && au.ctx);
    const e = this._ent(m.id);
    const at = this._vec(m.pos, new THREE.Vector3()) || (e && e.pos ? new THREE.Vector3(e.pos[0], e.pos[1], e.pos[2]) : null);
    const d = at ? this._dist(at) : 0;
    let loud = this._loud(k, d);
    // on a deck the camera cannot see (the hub's deck culling): heard 9 dB quieter a deck boundary, not drawn
    const hid = at && k !== 'hollow_beam' && k !== 'hollow_land' ? this._hidden(at) : 0;
    if (hid) loud *= deckGain(hid);
    // far off (or cut away, or on a hidden deck), heard but not drawn
    if ((at && (d > (k === 'hollow_land' ? 260 : 120) || this._cut(at.y) || hid)) && k !== 'hollow_beam') {
      this._sound(k, m, loud, d);
      return;
    }
    if (FACTORY.has(k)) { this._factory(k, m, at, loud, snd, au); return; }
    if (k === 'hollow_strip') {
      // a shimmer over her and sparks pulled from her hands, hips and chest toward whoever touched her
      if (!at) return;
      this._add({ kind: 'column', id: m.id, at: at.clone(), dur: 1.4, color: 0x9dffc0, h: (e && this._model(e) && e.model.dims && e.model.dims.H) || 1.7 });
      const by = this._toucher(e, at);
      this._add({ kind: 'emit', id: m.id, at: at.clone(), by: by ? by.id : null, dur: 0.9, rate: 130, color: 0xb8ffd0, what: 'strip' });
      if (snd && au.hollowStrip) au.hollowStrip(loud);
    } else if (k === 'hollow_shed') {
      // the grown face tears away: dark flakes falling, a green burst from the head
      const head = (e && this._headPt(e, new THREE.Vector3())) || (at ? at.clone().add(new THREE.Vector3(0, 1.55, 0)) : null);
      if (!head) return;
      this._flakes(head, 46);
      this._sparks(head, 42, GREEN, 2.3, 0.6, null, 1, 1.5);
      this._add({ kind: 'flash', at: head, dur: 0.5, r: 0.32, color: GREEN });
      if (snd && au.hollowShed) au.hollowShed(loud);
    } else if (k === 'hollow_mask') {
      if (!e) return;
      this._add({ kind: 'ripple', id: m.id, dur: 1.3, delay: 0, color: GREEN });
      this._add({ kind: 'ripple', id: m.id, dur: 1.3, delay: 0.3, color: GREEN });
      if (snd && au.hollowMask) au.hollowMask(this._loud(k, this._dist(this._headPt(e, new THREE.Vector3()))));
    } else if (k === 'hollow_gem') {
      if (!at) return;
      const [, col, pitch] = gemLook(m.k);
      this._add({ kind: 'flash', at: at.clone(), dur: 0.5, r: 0.26, color: col });
      this._sparks(at, 26, col, 1.7, 0.7, [0, 1.2, 0], 0.9, 2.5);
      this._sparks(at, 8, 0xffffff, 0.5, 1.3, [0, 1, 0], 0.6, -0.4, 0.05);
      if (snd && au.hollowGem) au.hollowGem(loud, pitch);
    } else if (k === 'hollow_gulp') {
      // a belt's intake takes a thing: the dry clicks of its blades (devices.js draws it: the iris, the thing going down)
      if (snd && au.hollowIris) au.hollowIris(loud * 0.5);
    } else if (k === 'hollow_beam') {
      // the sweep (once, whether this or the ship's own eyes saw the beam open first: ufo.js)
      const ship = this.hub && this.hub.ufos && this.hub.ufos.find ? this.hub.ufos.find(m.ufo) : null;
      const sp = ship ? ship.worldPos(new THREE.Vector3()) : at;
      const ld = this._loud(k, sp ? this._dist(sp) : d);
      if (snd && au.hollowSweep && claimOnce(this.hub, 'sweep:' + m.ufo + ':' + (m.on ? 1 : 0))) au.hollowSweep(ld, !!m.on);
    } else if (k === 'hollow_stun') {
      // the lash: an arc from the alien's hand to her, sparks where it strikes
      if (!e) return;
      const by = this._ent(m.by);
      this._add({ kind: 'arc', id: m.id, by: m.by, dur: 0.5, color: 0x9dffb8, from: by ? null : (at ? at.clone().add(new THREE.Vector3(0.8, 1.3, 0)) : null) });
      const hit = this._chestPt(e, new THREE.Vector3());
      if (hit) { this._sparks(hit, 16, GREEN, 2.0, 0.35, null, 1, 2); this._add({ kind: 'flash', at: hit.clone(), dur: 0.45, r: 0.16, color: 0xc8ffd8 }); }
      if (snd && au.hollowStun) au.hollowStun(loud);
    } else if (k === 'hollow_mark') {
      if (!e) return;
      this._add({ kind: 'mark', id: m.id, dur: 2.6, color: GREEN });
      if (snd && au.hollowMark) au.hollowMark(loud);
    } else if (k === 'hollow_chord') {
      const n = Number.isFinite(m.n) ? m.n : 3;
      if (snd && au.hollowChord) au.hollowChord(loud, n, !!m.broken);
      if (m.broken && at) this._add({ kind: 'shock', at: at.clone().add(new THREE.Vector3(0, 1.2, 0)), dur: 1.6, r0: 0.4, r1: 5, color: 0xd88cff, alpha: 0.3, vertical: true });
    } else if (k === 'hollow_screech') {
      if (snd && au.hollowScreech) au.hollowScreech(loud, Math.min(0.5, d / 343));
    } else if (k === 'hollow_crack') {
      if (!at) return;
      this._sparks(at, 34, 0xbfe8ff, 2.8, 0.8, [0, 1.4, 0], 1.1, 7, 0.1);
      this._sparks(at, 14, 0xd8b8ff, 2.2, 0.75, [0, 1.6, 0], 1.0, 7, 0.09);
      this._dust(at, 10, 0.4, 0.9, 1.3, [0.42, 0.4, 0.38]);
      this._add({ kind: 'flash', at: at.clone(), dur: 0.45, r: 0.13, color: 0xa8dcff });
      if (snd && au.hollowCrack) au.hollowCrack(loud);
    } else if (k === 'hollow_pulse') {
      if (!e) return;
      this._add({ kind: 'crown', id: m.id, dur: 0.8, color: GREEN });
      if (snd && au.hollowPulse) au.hollowPulse(loud);
    } else if (k === 'hollow_land') {
      const ship = this.hub && this.hub.ufos && this.hub.ufos.find ? this.hub.ufos.find(m.ufo) : null;
      let p = at;
      if (!p && ship) p = ship.worldPos(new THREE.Vector3());
      if (!p) return;
      const gy = groundBelow(this.game.world, p.x, p.y + 0.5, p.z, 12);
      const g = new THREE.Vector3(p.x, gy !== null ? gy : p.y, p.z);
      this._add({ kind: 'shock', at: g.clone().add(new THREE.Vector3(0, 0.08, 0)), dur: 1.1, r0: 2.5, r1: 11, color: 0xc8ffe0, alpha: 0.55 });
      this._dust(g, 80, 3.6, 1.8, 2.2, [0.55, 0.5, 0.42], true, 0.24);
      if (snd && au.hollowLand) au.hollowLand(this._loud(k, this._dist(g)));
    }
  }

  // only the sound of an effect too far off (or cut away) to be seen
  _sound(k, m, loud, d) {
    const au = this.game.audio;
    if (!au || !au.ctx) return;
    if (FACTORY.has(k)) { this._factorySound(k, m, loud, au); return; }
    const f = { hollow_strip: 'hollowStrip', hollow_shed: 'hollowShed', hollow_mask: 'hollowMask', hollow_stun: 'hollowStun', hollow_mark: 'hollowMark',
      hollow_crack: 'hollowCrack', hollow_pulse: 'hollowPulse', hollow_land: 'hollowLand' }[k];
    if (k === 'hollow_gem' && au.hollowGem) au.hollowGem(loud, gemLook(m.k)[2]);
    else if (k === 'hollow_chord' && au.hollowChord) au.hollowChord(loud, Number.isFinite(m.n) ? m.n : 3, !!m.broken);
    else if (k === 'hollow_screech' && au.hollowScreech) au.hollowScreech(loud, Math.min(0.5, d / 343));
    else if (f && au[f]) au[f](loud);
  }

  // ------------------------------------------------------------------------------------- the factory's effects
  // the deck boundaries between the camera and a point it cannot see (0: it is seen, or no plan says otherwise)
  _hidden(p) {
    const h = this.hub;
    if (!h || typeof h.hides !== 'function') return 0;
    let hid = false;
    try { hid = !!h.hides(p.x, p.y, p.z); } catch (err) { hid = false; }
    if (!hid) return 0;
    let n = 1;
    try { n = typeof h.deckSteps === 'function' ? Math.max(1, Math.round(+h.deckSteps(p.x, p.y, p.z) || 1)) : 1; } catch (err) { n = 1; }
    return Math.min(3, n);
  }
  // a device's place by its id (a capsule's stations: from, to) - its middle as the manager knows it, or null
  _devAt(id, out) {
    const D = this.hub && this.hub.devices;
    if (id === null || id === undefined || !D || !D.devs || typeof D.devs.values !== 'function') return null;
    const key = String(id);
    for (const dv of D.devs.values()) {
      if (!dv || dv.id !== key) continue;
      if (dv.mid && Number.isFinite(dv.mid.x)) return out.copy(dv.mid);
      if (Array.isArray(dv.pos)) return out.set(dv.pos[0] + 0.5, dv.pos[1] + 0.5, dv.pos[2] + 0.5);
    }
    return null;
  }
  // how loud a player has set the carillon that rings (its cosmetic `peal`, 0..1; 0.7 is as made): the nearest one within
  // 12 m of the strike
  _pealVol(p) {
    const D = this.hub && this.hub.devices;
    if (!Array.isArray(p) || !D || !D.devs || typeof D.devs.values !== 'function') return 1;
    let bd = 12, v = 1;
    for (const dv of D.devs.values()) {
      if (!dv || dv.kind !== 'carillon' || !Array.isArray(dv.pos)) continue;
      const d = Math.hypot(dv.pos[0] + 0.5 - p[0], dv.pos[1] - p[1], dv.pos[2] + 0.5 - p[2]), c = dv.cfg ? dv.cfg.peal : null;
      if (d < bd) { bd = d; v = typeof c === 'number' && c - c === 0 ? clamp(c) / 0.7 : 1; }
    }
    return v;
  }
  // a factory effect near enough to be seen: what fx.js draws of it, and its sound
  _factory(k, m, at, loud, snd, au) {
    if (k === 'hollow_vent' && at) {
      // a puff of vapour from the vented line, coloured by what it carried (dry: it rises, spreads and is gone); heat
      // throws a few embers up with it
      const c = VENT[m.k] || VENT_HAZE;
      this._puff(at, 26, c, c[3], 1.0);
      if (m.k === 'heat') this._sparks(at, 10, 0xff9a48, 0.9, 1.1, [0, 1, 0], 0.7, -0.5, 0.035, 1.2);
    } else if (k === 'hollow_jam' && at) {
      // the grinding stop: a puff of bone dust low round the works, sparks off the teeth
      this._dust(at, 16, 0.35, 0.8, 1.6, [0.44, 0.4, 0.36], true, 0.4, 0.12, 0.7);
      this._sparks(at, 14, 0xffb868, 2.2, 0.35, [0, 0.6, 0], 1.0, 4, 0.04);
    } else if (k === 'hollow_grow' && at) {
      // the husk cracking open and falling away from the grown device: shards of chitin thrown off and tumbling down, a
      // few crystalline glints, a ring of dust where they land (audit A5: a chitin burl or a crystalline husk, nothing else)
      const c = this._v[0].set(at.x, at.y + 0.5, at.z);
      this._shards(c, 34, 0.45);
      this._sparks(c, 12, 0xd8ffe8, 1.2, 0.8, [0, 0.8, 0], 1.0, 2, 0.04);
      this._dust(at, 10, 0.6, 0.6, 1.8, [0.36, 0.34, 0.32], true, 0.35, 0.15, 0.8);
    } else if (k === 'hollow_overload' && at) {
      // the governor gives: sparks bursting off the housing and sputtering after, smoke curling up - no flash
      this._sparks(at, 44, 0xffe2a8, 3.0, 0.7, null, 1, 5, 0.05);
      this._sparks(at, 16, 0xc8e4ff, 2.4, 0.5, [0, 1, 0], 1, 4, 0.04);
      this._add({ kind: 'sputter', at: at.clone(), dur: 1.2, rate: 38, color: 0xffd090 });
      this._puff(at, 14, [0.2, 0.2, 0.22], 0.5, 0.7);
    } else if (k === 'hollow_flask' && at) {
      // a flask or vial lifted away: a glint of glass, drifting up and gone
      this._sparks(at, 6, FLASK[m.k] || 0xe8f4f0, 0.35, 0.6, [0, 1, 0], 0.5, -0.4, 0.03, 2.5);
    }
    if (snd) this._factorySound(k, m, loud, au);
  }
  // the sound of a factory effect (once: a kind's onFx draws, never sounds)
  _factorySound(k, m, loud, au) {
    if (!au || !au.ctx) return;
    const call = (fn, ...a) => { if (typeof au[fn] === 'function') au[fn](loud, ...a); };
    switch (k) {
      case 'hollow_arc': call('hollowArc'); break;
      case 'hollow_peal': {
        // the striker's sequence: a strike every 0.45 s (at most 12)
        const seq = Array.isArray(m.seq) ? m.seq : [0], v = loud * this._pealVol(m.pos);
        let n = 0;
        for (const tb of seq) { if (n >= 12) break; if (typeof au.hollowPeal === 'function') au.hollowPeal(v, Number.isFinite(+tb) ? +tb : 0, n * 0.45); n++; }
        break;
      }
      case 'hollow_haze': if (m.on !== 0 && m.on !== false) call('hollowExhale'); break;     // (on: 0, the haze gone: no breath)
      case 'hollow_startle': call('hollowBell', 0.8); break;
      case 'hollow_bobbin': call('hollowClink', true); break;
      case 'hollow_flask': call('hollowGlass'); break;
      case 'hollow_heart':
        if (m.what === 'stop') { call('hollowSink'); this.lm.stopped = 1.5; }
        else if (m.what === 'shock') call('hollowBeat', 1.6);
        else if (m.what === 'restart') { this.lm.stopped = 0; call('hollowBeat', 1); }
        break;
      case 'hollow_strike': call('hollowGasp'); break;
      case 'hollow_scream': call('hollowShriek'); break;
      case 'hollow_seen': call('hollowChime', 1.4); break;
      case 'hollow_missing': call('hollowChime', 0.7); break;
      case 'hollow_vent': call('hollowHiss', 1.5); break;
      case 'hollow_jam': call('hollowGrind'); break;
      case 'hollow_grow': call('hollowCreak'); break;
      case 'hollow_overload': call('hollowShriek'); call('hollowCrackle'); break;
      case 'hollow_hold_noise': {
        const nz = Number.isFinite(+m.noise) ? clamp(+m.noise) : 0.5;
        if (typeof au.hollowWhine === 'function') au.hollowWhine(loud * (0.4 + 0.6 * nz), WHINE_S[m.a] || 2);
        break;
      }
      case 'hollow_capsule': {
        // the rush as it leaves its station, the station's iris; the far station's iris as it arrives (dur on)
        const dur = Number.isFinite(+m.dur) ? clamp(+m.dur, 4, 25) : 8, v = this._v[3];
        const a = m.from !== null && m.from !== undefined ? this._devAt(m.from, v) : null;
        if (a) {
          const la = this._loud(k, this._dist(a)) * deckGain(this._hidden(a));
          if (typeof au.hollowWhoosh === 'function') au.hollowWhoosh(la, dur);
          if (typeof au.hollowIris === 'function') au.hollowIris(la);
        }
        const b = this._devAt(m.to, v);
        if (b) {
          const lb = this._loud(k, this._dist(b)) * deckGain(this._hidden(b));
          if (typeof au.hollowIris === 'function') au.hollowIris(lb, dur);
        }
        break;
      }
      default: break;
    }
  }

  // ------------------------------------------------------------------------------------- the landmarks (CLIENT 8.4)
  // The Heart and the Lung of the nearest v2 hive within 220 m, heard on every deck (two graphs at most, beside the
  // devices' nearest three): the nearest device record of each kind looked for twice a second (the manager keeps a
  // record of every device it was told of, its visuals built or not); the Heart a beat a beat of its tile's bpm (40..140)
  // at 0.9 x (1 - d / 90), the Lung's breath following its tile's phase (ph at the push, per seconds a breath) at 0.5 x
  // (1 - d / 60) - d the distance to the column's axis (the horizontal, and the height beyond 18 m), each halved a deck
  // boundary between it and the camera. A stopped Heart is silent (its absence is the alarm); a held breath too. A Heart in
  // a handover (ho) idles at 40 bpm, an eased Lung (ease) breathes x1.3 slower - what is heard is what the device shows.
  // lm.ph is the beat's phase (0 at a beat: a Heart's kind may draw its contraction from it, so the eye and the ear agree).
  // A kind that sounds its own landmark (KIND.sound.landmark: devices.js's two landmark slots) is let do so while the
  // manager sounds that device - fx.js keeps its phase and stays quiet for it, one beat and one breath, never two - and
  // fx.js's goes on the moment the manager lets it go (out of its radius, its visuals gone): heard on every deck.
  _landmarks(dt, cam) {
    const L = this.lm, au = this.game.audio;
    if (!au || !au.ctx || !cam) { this._lmQuiet(); return; }
    L.pickT -= dt;
    if (L.pickT <= 0) {
      L.pickT = LM_PICK;
      L.heart = null; L.lung = null;
      const D = this.hub && this.hub.devices;
      if (D && D.devs && typeof D.devs.values === 'function') {
        let hd = LM_R, ld = LM_R;
        const p = cam.position;
        for (const dv of D.devs.values()) {
          if (!dv || (dv.kind !== 'inmost' && dv.kind !== 'lung') || !Array.isArray(dv.pos)) continue;
          const dd = Math.hypot(dv.pos[0] + 0.5 - p.x, dv.pos[1] + 0.5 - p.y, dv.pos[2] + 0.5 - p.z);
          if (dv.kind === 'inmost' && dd < hd) { hd = dd; L.heart = dv; }
          else if (dv.kind === 'lung' && dd < ld) { ld = dd; L.lung = dv; }
        }
      }
    }
    // the Heart
    const H = L.heart, hs = H && H.st && typeof H.st === 'object' ? H.st : null;
    L.stopped = L.stopped > 0 ? L.stopped - dt : 0;
    if (H && hs && !hs.stop && !(L.stopped > 0) && H.pw !== 0) {
      const bpm = hs.ho ? HO_BPM : Number.isFinite(+hs.bpm) && +hs.bpm > 0 ? clamp(+hs.bpm, 40, 140) : 60;
      L.ph += dt * bpm / 60;
      if (L.ph >= 1) {
        L.ph -= Math.floor(L.ph);
        const g = this._devSounds(H) ? 0 : landmarkGain(0.9, this._axisDist(H, cam), 90, this._deckOf(H));
        if (g > 0.002 && typeof au.hollowBeat === 'function') au.hollowBeat(g, Number.isFinite(+hs.fl) ? 0.7 + 0.6 * clamp(+hs.fl) : 1);
      }
    } else L.ph = 0;
    // the Lung
    const U = L.lung, us = U && U.st && typeof U.st === 'object' ? U.st : null;
    const gl = U && us && !us.still && U.pw !== 0 ? landmarkGain(0.5, this._axisDist(U, cam), 60, this._deckOf(U)) : 0;
    if (gl > 0.002) {
      const per = (Number.isFinite(+us.per) && +us.per > 0 ? clamp(+us.per, 4, 20) : 9) * (us.ease ? EASE_K : 1);
      if (L.lv !== U.v || L.lk !== U.key) { L.lv = U.v; L.lk = U.key; L.bph = Number.isFinite(+us.ph) ? clamp(+us.ph) : 0; }
      else L.bph = (L.bph + dt / per) % 1;
      if (!L.breath && typeof au.hollowBreath === 'function') L.breath = au.hollowBreath(0);
      // (its kind breathing it itself: the graph kept, silent, its phase going on - no graph made and freed at the edge)
      if (L.breath) L.breath.set(this._devSounds(U) ? 0 : gl, L.bph);
    } else if (L.breath) { L.breath.stop(); L.breath = null; }
  }
  // whether devices.js sounds this device as a landmark itself right now: its kind says sound.landmark, and the manager has
  // it among the devices it sounds (devices.js _sounds: _loudA[0.._loudN), its nearest three and its two landmarks - near
  // enough, its visuals built and seen). Read in place: nothing made
  _devSounds(dv) {
    const D = this.hub && this.hub.devices, K = dv && dv.K, so = K && K.sound;
    if (!D || !so || typeof so !== 'object' || !so.landmark) return false;
    const A = D._loudA, n = D._loudN;
    if (!Array.isArray(A) || !(n > 0)) return false;
    for (let i = 0; i < n && i < A.length; i++) if (A[i] === dv) return true;
    return false;
  }
  // the racks overhead (ways.js: `ear` is the nearest line - [metres, m/s, x, y, z, slots gone by, the nearest rack, its bend]): one
  // lasting graph, a rumble and a hum that follow the line's speed; a click as each trolley passes a joint, a thin squeal in a
  // bend; a lurch (`jolt`) heard once: a start and a halt creak, a jam grinds. Within WAY_R, -9 dB a deck boundary
  _ways(dt) {
    const w = this.wy, W = this.hub && this.hub.ways, au = this.game.audio, e = W && W.ear;
    if (!e || !au || !au.ctx || !au.master) { if (W && W.jolt) W.jolt.length = 0; this._wayQuiet(); return; }
    w.gap -= dt; w.t -= dt;
    if (w.t > 0 && !W.jolt.length) return;
    w.t = 0.08;
    const d = e[0], v = Math.abs(e[1]);
    let near = d < WAY_R ? 1 - d / WAY_R : 0;
    if (near > 0) near = near * near * deckGain(this.hub.deckSteps ? this.hub.deckSteps(e[2], e[3], e[4]) : 0);
    for (const j of W.jolt.splice(0, 8)) if (near > 0.02 && w.gap <= 0) {
      w.gap = 0.6;
      if (j.st === 'jam') { au.hollowGrind(near * 1.4); au.hollowCreak(near * 1.2); }
      else { au.hollowCreak(near * (Math.abs(j.to) < 0.05 ? 1 : 0.7)); if (Math.abs(j.to) > Math.abs(j.from)) au.hollowRatchet(near); }
    }
    const loud = near * Math.min(1, v / 0.9);
    if (loud > 0.004 && !w.hum) w.hum = this._wayHum(au);
    if (w.hum) {
      const g = w.hum, t = au.ctx.currentTime, k = au.vol && au.vol.effects >= 0 ? au.vol.effects : 1;
      g.gain.gain.setTargetAtTime(Math.min(0.09, loud * 0.09) * k, t, 0.25);
      g.osc.frequency.setTargetAtTime(38 + 16 * Math.min(1.5, v), t, 0.3);
      g.lp.frequency.setTargetAtTime(110 + 170 * Math.min(1.5, v), t, 0.3);
      w.idle = loud > 0.004 ? 0 : (w.idle || 0) + 0.08;
      if (w.idle > 4) this._wayQuiet();
    }
    const n = Math.floor(e[5]);
    if (n !== w.n) {
      w.n = n;
      if (loud > 0.05 && w.gap <= 0) { w.gap = 0.3; au.hollowClink(loud * 0.35); if (e[7] > 0.3 && (n & 1)) au._tone(1650 + 40 * (n % 5), 0.35, 0.006 * loud, 'sine', 0.92); }
    }
  }
  // the rumble's graph: looped noise under a low-pass and a low triangle, both through one gain
  _wayHum(au) {
    const c = au.ctx, src = c.createBufferSource(), lp = c.createBiquadFilter(), osc = c.createOscillator(), og = c.createGain(), gain = c.createGain();
    src.buffer = au.noise; src.loop = true; lp.type = 'lowpass'; lp.frequency.value = 160; lp.Q.value = 1.2;
    osc.type = 'triangle'; osc.frequency.value = 44; og.gain.value = 0.35; gain.gain.value = 0;
    src.connect(lp); lp.connect(gain); osc.connect(og); og.connect(gain); gain.connect(au.master);
    src.start(); osc.start();
    return { src, lp, osc, og, gain, c };
  }
  _wayQuiet() {
    const g = this.wy && this.wy.hum;
    if (!g) return;
    this.wy.hum = null; this.wy.idle = 0;
    try { g.gain.gain.setTargetAtTime(0, g.c.currentTime, 0.1); } catch (e) { /* closed */ }
    setTimeout(() => { for (const n of [g.src, g.osc]) { try { n.stop(); } catch (e) { /* stopped */ } } for (const n of [g.src, g.lp, g.osc, g.og, g.gain]) { try { n.disconnect(); } catch (e) { /* gone */ } } }, 700);
  }
  _lmQuiet() { const L = this.lm; if (L.breath) { L.breath.stop(); L.breath = null; } L.heart = null; L.lung = null; L.pickT = 0; }
  // the distance to a landmark's axis (the column through it): across, and up or down beyond 18 m
  _axisDist(dv, cam) {
    const p = cam.position, x = dv.pos[0] + 0.5, y = dv.pos[1] + 0.5, z = dv.pos[2] + 0.5;
    return Math.hypot(Math.hypot(x - p.x, z - p.z), Math.max(0, Math.abs(y - p.y) - 18));
  }
  // the deck boundaries between a device and the camera (the hub's plan; 0 without one)
  _deckOf(dv) {
    const h = this.hub;
    if (!h || typeof h.deckSteps !== 'function') return 0;
    try { return Math.max(0, Math.min(3, Math.round(+h.deckSteps(dv.pos[0] + 0.5, dv.pos[1] + 0.5, dv.pos[2] + 0.5) || 0))); } catch (err) { return 0; }
  }

  // the alien nearest her (within 4 m) whose touch this was - or nobody
  _toucher(e, at) {
    const E = this.game.entities;
    if (!E || !E.map) return null;
    let best = null, bd = 4;
    for (const o of E.map.values()) {
      if (!o || o === e || !o.pos || !o.last || !(o.last.al || (o.last.app && o.last.app.alien))) continue;
      const dd = Math.hypot(o.pos[0] - at.x, o.pos[1] - at.y, o.pos[2] - at.z);
      if (dd < bd) { bd = dd; best = o; }
    }
    return best;
  }

  _add(f) {
    const S = this.S;
    f.t = -(f.delay || 0);
    f.objs = [];
    f.mats = [];
    const own = (m) => { f.mats.push(m); return m; };
    const add = (o) => { o.frustumCulled = false; this.group.add(o); f.objs.push(o); return o; };
    const col = new THREE.Color(f.color || GREEN);
    if (f.kind === 'flash') {
      f.mat = own(new THREE.SpriteMaterial({ map: S.dot, color: col, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
      f.mesh = add(new THREE.Sprite(f.mat));
      f.mesh.position.copy(f.at);
      f.mesh.scale.setScalar(0.01);
      f.mesh.renderOrder = 18;
    } else if (f.kind === 'shock') {
      f.mat = own(hazed(new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }), S.U, null, true));
      f.mesh = add(new THREE.Mesh(S.ring, f.mat));
      f.mesh.position.copy(f.at);
      if (f.vertical) f.mesh.rotation.x = Math.PI / 2;
    } else if (f.kind === 'column') {
      f.u = columnUniforms(S.U, col);
      f.u.uScan.value = 1;
      f.u.uFadeTop.value = 0.25;
      f.u.uDrift.value = 1.6;
      f.mesh = new THREE.Group();
      for (const [i, mt] of columnMats(f.u).entries()) { own(mt); const ms = new THREE.Mesh(S.col, mt); ms.renderOrder = 14 + i; ms.frustumCulled = false; f.mesh.add(ms); }
      add(f.mesh);
    } else if (f.kind === 'ripple') {
      f.mat = own(new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false, side: THREE.DoubleSide }));
      f.mesh = add(new THREE.Mesh(S.ring, f.mat));
      f.mesh.visible = false;
    } else if (f.kind === 'arc') {
      const N = 14;
      f.n = N;
      f.seed = Math.random() * 100;
      f.geo = new THREE.BufferGeometry();
      f.pos = new Float32Array(N * 2 * 3);
      const uv = new Float32Array(N * 2 * 2), idx = [];
      for (let i = 0; i < N; i++) { uv[i * 4] = i / (N - 1); uv[i * 4 + 1] = 0; uv[i * 4 + 2] = i / (N - 1); uv[i * 4 + 3] = 1; }
      for (let i = 0; i < N - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
      f.geo.setAttribute('position', new THREE.BufferAttribute(f.pos, 3).setUsage(THREE.DynamicDrawUsage));
      f.geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
      f.geo.setIndex(idx);
      f.mat = own(new THREE.MeshBasicMaterial({ map: this._lineTex(), color: col, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
        toneMapped: false, fog: false, side: THREE.DoubleSide }));
      f.mesh = add(new THREE.Mesh(f.geo, f.mat));
      f.mesh.renderOrder = 18;
    } else if (f.kind === 'mark' || f.kind === 'crown') {
      f.mat = own(new THREE.SpriteMaterial({ map: S.dot, color: col, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
      f.mesh = add(new THREE.Sprite(f.mat));
      f.mesh.scale.setScalar(f.kind === 'mark' ? 0.09 : 0.3);
      f.mesh.visible = false;
      if (f.kind === 'crown') {
        f.mat2 = own(new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
        f.ring = add(new THREE.Mesh(S.ring, f.mat2));
        f.ring.visible = false;
      }
      f.smokeT = 0;
    }
    this.fx.push(f);
    return f;
  }
  // the arc's line: bright down its middle, fading to its edges (made once)
  _lineTex() {
    const S = this.S;
    if (!S.lineX) {
      const d = new Uint8Array(4 * 32);
      for (let i = 0; i < 32; i++) { const v = Math.abs((i + 0.5) / 32 * 2 - 1); d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = 255; d[i * 4 + 3] = Math.round(255 * Math.exp(-v * v * 7)); }
      S.lineX = new THREE.DataTexture(d, 1, 32, THREE.RGBAFormat);
      S.lineX.magFilter = S.lineX.minFilter = THREE.LinearFilter;
      S.lineX.needsUpdate = true;
    }
    return S.lineX;
  }

  update(dt, camera) {
    if (this.disposed) return;
    try { this._landmarks(Math.min(0.25, Math.max(0, dt || 0)), camera || camOf(this.game)); } catch (err) { this._fail('landmarks', err); }
    try { this._ways(Math.min(0.25, Math.max(0, dt || 0))); } catch (err) { this._fail('ways', err); }
    if (!this.S) return;
    this.time += dt;
    const cam = camera || camOf(this.game);
    const S = this.S;
    const sc = pxScale(this.game, cam);
    S.sp.mat.uniforms.uScale.value = sc;
    S.soft.mat.uniforms.uScale.value = sc;
    const env = this.game.env;
    S.soft.mat.uniforms.uLight.value = env && Number.isFinite(env.daylight) ? 0.18 + 0.82 * clamp(env.daylight) : 1;
    for (const f of [...this.fx]) {
      try { this._step(f, dt, cam); } catch (err) { this._fail('fx ' + f.kind, err); this._end(f); continue; }
      if (f.t >= f.dur) this._end(f);
    }
    try { this._updateSparks(dt); } catch (err) { this._fail('sparks', err); }
    try { this._updateSoft(dt); } catch (err) { this._fail('soft', err); }
  }

  _step(f, dt, cam) {
    f.t += dt;
    if (f.t < 0) return;
    const k = clamp(f.t / f.dur), v = this._v;
    // (the cutaway: hidden while what it is on is above it)
    const ref = f.id != null ? this._ent(f.id) : null;
    const ry = ref && ref.pos ? ref.pos[1] : (f.at ? f.at.y : NaN);
    const hide = this._cut(ry);
    for (const o of f.objs) if (hide) o.visible = false; else if (f.kind !== 'ripple' && f.kind !== 'mark' && f.kind !== 'crown' && f.kind !== 'arc') o.visible = true;
    if (hide) return;
    const fade = (p) => 1 - hazeAt(this.S.U, cam ? cam.position.distanceTo(p) : 0);
    if (f.kind === 'flash') {
      const b = bump(k);
      f.mesh.scale.setScalar(Math.max(0.01, f.r * 3 * (0.4 + 0.6 * Math.sqrt(k))));
      f.mat.opacity = 0.9 * b * fade(f.at);
    } else if (f.kind === 'shock') {
      f.mesh.scale.setScalar(f.r0 + (f.r1 - f.r0) * ease(k));
      f.mat.opacity = (f.alpha || 0.6) * (1 - k) * Math.min(1, k * 6);
    } else if (f.kind === 'column') {
      // over the body (following it), rising into place, fading out
      const e = this._ent(f.id);
      if (e && e.pos) f.at.set(e.pos[0], e.pos[1], e.pos[2]);
      const h = f.h + 0.35;
      f.mesh.position.copy(f.at);
      f.mesh.scale.set(0.5, Math.max(0.05, h * ease(f.t / 0.35)), 0.5);
      f.u.uTime.value = this.time;
      f.u.uHeight.value = h;
      f.u.uIntensity.value = 0.95 * Math.min(1, f.t / 0.25) * (1 - ease((k - 0.6) / 0.4));
    } else if (f.kind === 'emit') {
      // sparks pulled out of her at the joints where things were carried, streaming to the alien
      const e = this._ent(f.id), by = this._ent(f.by);
      if (!e) return;
      const m = this._model(e);
      const target = by ? this._chestPt(by, v[1]) : null;
      f.acc = (f.acc || 0) + dt * f.rate * (1 - k);
      while (f.acc >= 1) {
        f.acc -= 1;
        let p = null;
        if (m) {
          const B = m.B, r = Math.random();
          if (r < 0.3) p = this._joint(e, 'elbowL', 0, -B.lowerArm + 1, 0, v[0]);
          else if (r < 0.6) p = this._joint(e, 'elbowR', 0, -B.lowerArm + 1, 0, v[0]);
          else if (r < 0.85) p = this._joint(e, 'hips', (Math.random() - 0.5) * B.hipsW, B.hipsH * 0.5, (Math.random() - 0.5) * B.hipsD, v[0]);
          else p = this._joint(e, 'chest', (Math.random() - 0.5) * B.chestW, B.chestH * 0.5, -B.chestD * 0.5, v[0]);
        }
        if (!p) p = v[0].set(e.pos[0] + (Math.random() - 0.5) * 0.5, e.pos[1] + 0.6 + Math.random(), e.pos[2] + (Math.random() - 0.5) * 0.5);
        let dir = [0, 1, 0];
        if (target) { const dd = v[2].subVectors(target, p); const l = dd.length() || 1; dir = [dd.x / l, dd.y / l, dd.z / l]; }
        const sp = target ? Math.min(4.5, 1.4 + p.distanceTo(target) * 1.4) : 1.2;
        this._sparks(p, 1, f.color, sp, target ? Math.min(0.9, p.distanceTo(target) / sp) : 0.6, dir, 0.18, target ? 0 : -0.5, 0.05, target ? 0.2 : 2.2);
      }
    } else if (f.kind === 'ripple') {
      // a ring spreading over the face (the head's own frame: it turns with her)
      const e = this._ent(f.id), m = this._model(e);
      if (!m) { f.mesh.visible = false; return; }
      e.obj.updateMatrixWorld(true);
      const head = m.j.head;
      head.localToWorld(v[0].set(0, 4, -4.3));
      head.getWorldQuaternion(f.mesh.quaternion);
      f.mesh.quaternion.multiply(_qFace);
      f.mesh.position.copy(v[0]);
      const r = 0.05 + 0.24 * ease(k);
      f.mesh.scale.set(r, r, r);
      f.mesh.visible = true;
      f.mat.opacity = 0.45 * bump(k) * fade(v[0]);
    } else if (f.kind === 'sputter') {
      // sparks still spitting off a broken governor, fewer and fewer
      f.acc = (f.acc || 0) + dt * f.rate * (1 - k) * (1 - k);
      while (f.acc >= 1) { f.acc -= 1; this._sparks(f.at, 1, f.color, 1.8, 0.4, [0, 0.4, 0], 1.1, 5, 0.035); }
    } else if (f.kind === 'arc') {
      this._arc(f, k, cam);
    } else if (f.kind === 'mark') {
      // the mark burning in on the back of her left hand: a glow that comes up, holds and dims, smoke curling off it
      const e = this._ent(f.id), m = this._model(e);
      const p = m ? this._joint(e, 'elbowL', -(m.B.armW / 2 + 0.15), -m.B.lowerArm + 1.2, 0, v[0]) : null;
      if (!p) { f.mesh.visible = false; return; }
      f.mesh.visible = true;
      f.mesh.position.copy(p);
      const b = Math.min(1, f.t / 0.35) * (1 - ease((k - 0.55) / 0.45));
      f.mat.opacity = 0.95 * b * fade(p);
      f.mesh.scale.setScalar(0.09 + 0.07 * b);
      f.smokeT -= dt;
      if (k < 0.75 && f.smokeT <= 0) {
        f.smokeT = 0.09;
        this._dust(p, 1, 0.01, 0.05, 1.3, [0.6, 0.6, 0.6], false, 0.3, 0.015, 0.09);
        if (Math.random() < 0.4) this._sparks(p, 1, 0xc8ffd0, 0.5, 0.35, [0, 1, 0], 0.8, 0.5, 0.03);
      }
    } else if (f.kind === 'crown') {
      // a green pulse at her crown and a ring of it spreading round her head
      const e = this._ent(f.id);
      const p = e ? this._crownPt(e, v[0]) : null;
      if (!p) { f.mesh.visible = false; f.ring.visible = false; return; }
      const b = bump(k);
      f.mesh.visible = f.ring.visible = true;
      f.mesh.position.copy(p);
      f.mat.opacity = 0.8 * b * fade(p);
      f.ring.position.copy(p).y -= 0.12;
      f.ring.scale.setScalar(0.12 + 0.4 * ease(k));
      f.mat2.opacity = 0.6 * (1 - k) * Math.min(1, k * 5) * fade(p);
    }
  }

  // the lash's arc: a ribbon facing the camera from the hand to her chest, its wander smooth (moving noise, not
  // jumping), bright then fading out
  _arc(f, k, cam) {
    const v = this._v;
    const e = this._ent(f.id), by = this._ent(f.by);
    const b = e ? this._chestPt(e, v[1]) : null;
    const a = by ? this._handPt(by, v[0]) : f.from;
    if (!a || !b || !cam) { f.mesh.visible = false; return; }
    f.mesh.visible = true;
    const N = f.n, pos = f.pos, t = this.time * 7 + f.seed;
    const dir = v[2].subVectors(b, a);
    const len = dir.length() || 1;
    const side = v[3].copy(dir).cross(_tmpV.subVectors(cam.position, a)).normalize();
    const up = _tmpV2.copy(side).cross(dir).normalize();
    const w = 0.035 + 0.03 * (1 - k);
    for (let i = 0; i < N; i++) {
      const s = i / (N - 1), env = Math.sin(Math.PI * s);
      const j1 = (Math.sin(t * 1.3 + s * 11.0) + Math.sin(t * 0.7 + s * 23.0 + 1.7) * 0.5) * 0.11 * len * env;
      const j2 = (Math.cos(t * 1.1 + s * 13.0 + 0.4) + Math.sin(t * 0.9 + s * 19.0) * 0.5) * 0.08 * len * env;
      const px = a.x + dir.x * s + side.x * j1 + up.x * j2, py = a.y + dir.y * s + side.y * j1 + up.y * j2, pz = a.z + dir.z * s + side.z * j1 + up.z * j2;
      pos[i * 6] = px - side.x * w; pos[i * 6 + 1] = py - side.y * w; pos[i * 6 + 2] = pz - side.z * w;
      pos[i * 6 + 3] = px + side.x * w; pos[i * 6 + 4] = py + side.y * w; pos[i * 6 + 5] = pz + side.z * w;
    }
    f.geo.attributes.position.needsUpdate = true;
    f.mat.opacity = 0.95 * Math.min(1, f.t / 0.08) * (1 - ease(k));          // (rising at most 0.2 a frame)
  }

  _end(f) {
    const i = this.fx.indexOf(f);
    if (i >= 0) this.fx.splice(i, 1);
    for (const o of f.objs || []) this.group.remove(o);
    for (const m of f.mats || []) m.dispose();
    if (f.geo) f.geo.dispose();
    f.objs = [];
    f.mats = [];
  }

  // ------------------------------------------------------------------------------------- the pools
  // n sparks at p (the colour burning white at its heart), speed, life; dir: a bias [x,y,z] with a spread; grav: their
  // fall (negative: they drift up); size in metres
  _sparks(p, n, color, speed = 1.5, life = 0.4, dir = null, spread = 1, grav = 3, size = 0.07, drag = 2.2) {
    const S = this.S.sp, c = new THREE.Color(color);
    for (let q = 0; q < n; q++) {
      const i = S.next;
      S.next = (S.next + 1) % SPARKS;
      S.pos[i * 3] = p.x; S.pos[i * 3 + 1] = p.y; S.pos[i * 3 + 2] = p.z;
      let vx = Math.random() * 2 - 1, vy = Math.random() * 1.6 - 0.3, vz = Math.random() * 2 - 1;
      if (dir) { vx = dir[0] + vx * spread; vy = dir[1] + vy * spread; vz = dir[2] + vz * spread; }
      const l = Math.hypot(vx, vy, vz) || 1, sp = speed * (0.55 + Math.random() * 0.75);
      S.vel[i * 3] = vx / l * sp; S.vel[i * 3 + 1] = vy / l * sp; S.vel[i * 3 + 2] = vz / l * sp;
      S.max[i] = S.life[i] = life * (0.6 + Math.random() * 0.8);
      S.grav[i] = grav;
      S.drag[i] = drag;
      S.sz[i] = size * (0.7 + Math.random() * 0.6);
      const wh = 0.25 + Math.random() * 0.5;
      S.rgb[i * 3] = c.r + (1 - c.r) * wh; S.rgb[i * 3 + 1] = c.g + (1 - c.g) * wh; S.rgb[i * 3 + 2] = c.b + (1 - c.b) * wh;
    }
    S.live = Math.max(S.live, 1);
  }

  _updateSparks(dt) {
    const S = this.S.sp;
    if (!S.live) return;
    let any = 0;
    for (let i = 0; i < SPARKS; i++) {
      if (S.life[i] <= 0) continue;
      S.life[i] -= dt;
      if (S.life[i] <= 0) { S.col[i * 3] = S.col[i * 3 + 1] = S.col[i * 3 + 2] = 0; S.pos[i * 3 + 1] = -1e4; S.size[i] = 0; continue; }
      any++;
      S.vel[i * 3 + 1] -= S.grav[i] * dt;
      const dr = Math.exp(-S.drag[i] * dt);
      S.vel[i * 3] *= dr; S.vel[i * 3 + 2] *= dr;
      S.pos[i * 3] += S.vel[i * 3] * dt; S.pos[i * 3 + 1] += S.vel[i * 3 + 1] * dt; S.pos[i * 3 + 2] += S.vel[i * 3 + 2] * dt;
      const k = S.life[i] / S.max[i];
      S.col[i * 3] = S.rgb[i * 3] * k; S.col[i * 3 + 1] = S.rgb[i * 3 + 1] * k; S.col[i * 3 + 2] = S.rgb[i * 3 + 2] * k;
      S.size[i] = S.sz[i];
    }
    S.live = any;
    S.geo.attributes.position.needsUpdate = true;
    S.geo.attributes.aCol.needsUpdate = true;
    S.geo.attributes.aSize.needsUpdate = true;
  }

  // dark flakes of a shed face: falling, fluttering, turning
  _flakes(p, n) {
    const S = this.S.soft;
    for (let q = 0; q < n; q++) {
      const i = this._softSlot();
      S.pos[i * 3] = p.x + (Math.random() - 0.5) * 0.18; S.pos[i * 3 + 1] = p.y + (Math.random() - 0.5) * 0.2; S.pos[i * 3 + 2] = p.z + (Math.random() - 0.5) * 0.18;
      const a = Math.random() * TAU, sp = 0.6 + Math.random() * 1.4;
      S.vel[i * 3] = Math.cos(a) * sp; S.vel[i * 3 + 1] = 0.4 + Math.random() * 1.2; S.vel[i * 3 + 2] = Math.sin(a) * sp;
      S.max[i] = S.life[i] = 1.4 + Math.random() * 1.2;
      S.grav[i] = 2.6; S.drag[i] = 2.4;
      const dk = 0.05 + Math.random() * 0.06;
      S.rgba[i * 4] = dk * 1.1; S.rgba[i * 4 + 1] = dk; S.rgba[i * 4 + 2] = dk * 0.95; S.rgba[i * 4 + 3] = 0.95;
      S.s0[i] = S.s1[i] = 0.05 + Math.random() * 0.06;
      S.shape[i] = 1;
      S.rot[i] = Math.random() * TAU;
      S.spin[i] = (Math.random() - 0.5) * 9;
    }
    S.live = Math.max(S.live, 1);
  }

  // dust (or smoke): soft puffs growing as they spread; ring: thrown outward along the ground from a circle of radius r
  _dust(p, n, r, speed, life, rgb, ring = false, alpha = 0.55, s0 = null, s1 = null) {
    const S = this.S.soft;
    for (let q = 0; q < n; q++) {
      const i = this._softSlot();
      const a = ring ? (q / n) * TAU + Math.random() * 0.2 : Math.random() * TAU, rr = ring ? r * (0.9 + Math.random() * 0.2) : Math.random() * r;
      S.pos[i * 3] = p.x + Math.cos(a) * rr; S.pos[i * 3 + 1] = p.y + (ring ? 0.15 + Math.random() * 0.3 : Math.random() * 0.1); S.pos[i * 3 + 2] = p.z + Math.sin(a) * rr;
      const sp = speed * (0.6 + Math.random() * 0.8);
      S.vel[i * 3] = Math.cos(a) * sp * (ring ? 1 : 0.4); S.vel[i * 3 + 1] = ring ? 0.2 + Math.random() * 0.5 : 0.3 + Math.random() * 0.4; S.vel[i * 3 + 2] = Math.sin(a) * sp * (ring ? 1 : 0.4);
      S.max[i] = S.life[i] = life * (0.7 + Math.random() * 0.6);
      S.grav[i] = -0.15; S.drag[i] = ring ? 1.6 : 1.2;
      const t = 0.9 + Math.random() * 0.2;
      S.rgba[i * 4] = rgb[0] * t; S.rgba[i * 4 + 1] = rgb[1] * t; S.rgba[i * 4 + 2] = rgb[2] * t; S.rgba[i * 4 + 3] = alpha;
      S.s0[i] = s0 ?? (ring ? 0.6 : 0.12); S.s1[i] = (s1 ?? (ring ? 2.2 : 0.45)) * (0.8 + Math.random() * 0.4);
      S.shape[i] = 0;
      S.rot[i] = 0;
      S.spin[i] = 0;
    }
    S.live = Math.max(S.live, 1);
  }

  // a puff of vapour (or smoke) out of a vent: rising, spreading, thinning away (rgb, its alpha, how hard it jets)
  _puff(p, n, rgb, alpha = 0.45, jet = 1) {
    const S = this.S.soft;
    for (let q = 0; q < n; q++) {
      const i = this._softSlot();
      const a = Math.random() * TAU, r = Math.random() * 0.12;
      S.pos[i * 3] = p.x + Math.cos(a) * r; S.pos[i * 3 + 1] = p.y + Math.random() * 0.1; S.pos[i * 3 + 2] = p.z + Math.sin(a) * r;
      const sp = (0.3 + Math.random() * 0.7) * jet;
      S.vel[i * 3] = Math.cos(a) * sp * 0.6; S.vel[i * 3 + 1] = (0.6 + Math.random() * 0.9) * jet; S.vel[i * 3 + 2] = Math.sin(a) * sp * 0.6;
      S.max[i] = S.life[i] = 1.4 + Math.random() * 1.1;
      S.grav[i] = -0.25; S.drag[i] = 1.4;
      const t = 0.9 + Math.random() * 0.2;
      S.rgba[i * 4] = rgb[0] * t; S.rgba[i * 4 + 1] = rgb[1] * t; S.rgba[i * 4 + 2] = rgb[2] * t; S.rgba[i * 4 + 3] = alpha;
      S.s0[i] = 0.12; S.s1[i] = 0.7 + Math.random() * 0.5;
      S.shape[i] = 0; S.rot[i] = 0; S.spin[i] = 0;
    }
    S.live = Math.max(S.live, 1);
  }
  // shards of a cracked husk: dark chitin plates thrown off a sphere of radius r, tumbling as they fall
  _shards(p, n, r) {
    const S = this.S.soft;
    for (let q = 0; q < n; q++) {
      const i = this._softSlot();
      const a = Math.random() * TAU, el = Math.random() * 1.2 - 0.2, ce = Math.cos(el);
      S.pos[i * 3] = p.x + Math.cos(a) * ce * r; S.pos[i * 3 + 1] = p.y + Math.sin(el) * r; S.pos[i * 3 + 2] = p.z + Math.sin(a) * ce * r;
      const sp = 0.7 + Math.random() * 1.3;
      S.vel[i * 3] = Math.cos(a) * ce * sp; S.vel[i * 3 + 1] = 0.5 + Math.random() * 1.0; S.vel[i * 3 + 2] = Math.sin(a) * ce * sp;
      S.max[i] = S.life[i] = 1.2 + Math.random() * 1.0;
      S.grav[i] = 3.2; S.drag[i] = 1.6;
      const dk = 0.08 + Math.random() * 0.07;
      S.rgba[i * 4] = dk; S.rgba[i * 4 + 1] = dk * 1.05; S.rgba[i * 4 + 2] = dk * 0.95; S.rgba[i * 4 + 3] = 0.95;
      S.s0[i] = S.s1[i] = 0.06 + Math.random() * 0.09;
      S.shape[i] = 1; S.rot[i] = Math.random() * TAU; S.spin[i] = (Math.random() - 0.5) * 8;
    }
    S.live = Math.max(S.live, 1);
  }

  _softSlot() { const S = this.S.soft, i = S.next; S.next = (S.next + 1) % SOFT; return i; }

  _updateSoft(dt) {
    const S = this.S.soft;
    if (!S.live) return;
    let any = 0;
    for (let i = 0; i < SOFT; i++) {
      if (S.life[i] <= 0) continue;
      S.life[i] -= dt;
      if (S.life[i] <= 0) { S.col[i * 4 + 3] = 0; S.pos[i * 3 + 1] = -1e4; S.size[i] = 0; continue; }
      any++;
      S.vel[i * 3 + 1] -= S.grav[i] * dt;
      const dr = Math.exp(-S.drag[i] * dt);
      S.vel[i * 3] *= dr; S.vel[i * 3 + 2] *= dr;
      if (S.shape[i] > 0.5) S.vel[i * 3 + 1] = Math.max(S.vel[i * 3 + 1], -1.1 - 0.4 * Math.sin(S.rot[i]));     // a flake flutters down
      else S.vel[i * 3 + 1] *= dr;
      S.pos[i * 3] += S.vel[i * 3] * dt; S.pos[i * 3 + 1] += S.vel[i * 3 + 1] * dt; S.pos[i * 3 + 2] += S.vel[i * 3 + 2] * dt;
      S.rot[i] += S.spin[i] * dt;
      const k = 1 - S.life[i] / S.max[i];
      S.size[i] = S.s0[i] + (S.s1[i] - S.s0[i]) * Math.sqrt(k);
      const a = S.rgba[i * 4 + 3] * Math.min(1, k * 8) * (1 - k * k);
      S.col[i * 4] = S.rgba[i * 4]; S.col[i * 4 + 1] = S.rgba[i * 4 + 1]; S.col[i * 4 + 2] = S.rgba[i * 4 + 2]; S.col[i * 4 + 3] = a;
    }
    S.live = any;
    for (const k of ['position', 'aCol', 'aSize', 'aRot']) S.geo.attributes[k].needsUpdate = true;
  }

  // ------------------------------------------------------------------------------------- the end
  _fail(where, err) {
    const key = where + ' ' + (err && err.message);
    const n = (this._errs.get(key) || 0) + 1;
    this._errs.set(key, n);
    if (n === 1 && this._errs.size <= 40) console.warn('hollow fx: ' + where + ' failed', err);
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    this._lmQuiet();
    this._wayQuiet();
    for (const f of [...this.fx]) this._end(f);
    if (this.group.parent) this.group.parent.remove(this.group);
    this.group.clear();
    const S = this.S;
    this.S = null;
    if (!S) return;
    for (const g of [S.sphere, S.ring, S.col, S.sp.geo, S.soft.geo]) g.dispose();
    for (const m of [S.sp.mat, S.soft.mat]) m.dispose();
    for (const t of [S.dot, S.line, S.lineX]) if (t) t.dispose();
  }
}

const _qFace = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2);   // the (flat) ring turned to lie on the face
const _tmpV = new THREE.Vector3();
const _tmpV2 = new THREE.Vector3();

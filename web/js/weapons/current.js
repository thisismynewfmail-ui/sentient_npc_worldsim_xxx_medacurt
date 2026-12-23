// The current a Display Stand runs through whoever it holds, drawn and heard (sentient/sim/voltage.py is the current, volt.js the
// body under it): the Shock Stick's own - its colours, its beads of light over an aura of deep blue, its crackle - on another scale.
//
//   charging   a ring of it climbs the column to the wrists (or sinks to the ankles) it will go in at, light runs down their
//              tethers, faster and faster, tongues of it lick round the cuffs, and a whine goes up that anybody learns to dread
//   the jolt   down the tethers and in at the cuffs: thick strands along the limbs and through the trunk to the cuffs it goes out
//              at, small ones crawling all over the skin, streamers feeling for the wall of the column and splitting where they
//              touch it, bolts from the toes to the plate that spread over it; the bones stand in it, white, through a flesh gone
//              blue, and the heart between them; sparks that fall, bounce and go out; smoke from the skin under the cuffs
//   after      ticks of it that run over them by themselves for some seconds, steam, sweat and spit thrown off, drips on the
//              plate; a heart that stumbles, red behind the ribs, or stands still - until the field has charged and shocks it back
//
// One bead renderer for all of that: every strand is beads of light in one buffer (a line is a pixel wide whatever the screen),
// drawn twice, first the aura over the scene, then the light added to it. They are struck anew thirty times a second.
//
// The stand's light rule holds (display.js): thin strands and small sparks may jump, but how bright the whole of it is - the column,
// the plate, the body, its bones, the glow at the cuffs - only ever swells and fades, never more than twice a second.
import * as THREE from 'three';
import { skinAt } from './reactions.js';
import { NEXT } from './impact.js';
import { U } from '../skin.js';
import { shadedMaterial } from '../person.js';

const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (x) => { const t = clamp(x); return t * t * (3 - 2 * t); };
const rnd = (a = 0, b = 1) => a + Math.random() * (b - a);
const toward = (a, b, rate, dt) => a + (b - a) * (1 - Math.exp(-dt * rate));

const MAX = 4600;              // beads
const SPARKS = 150;            // ... of them, at most, for sparks (three each)
const NEAR = 20;               // metres: the bones, the hair, the fine strands
const HEARD = 34;

// ------------------------------------------------------------------------------------------------- the beads
// aK: how large (metres), how bright, and of what: 0 the current, 1 a spark burning out (white, orange, red), 2 blood-red
const VERT = /* glsl */`
in vec3 aK;
uniform float uScale, uAura;
out float vA;
out float vH;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = clamp(aK.x * (uAura > 0.5 ? 2.7 : 1.0) * uScale / max(0.05, -mv.z), 0.0, 90.0);
  vA = aK.y;
  vH = aK.z;
}`;
const FRAG = /* glsl */`
precision highp float;
uniform float uAura, uAlpha;
in float vA;
in float vH;
out vec4 fragColor;
void main() {
  float r = length(gl_PointCoord - 0.5) * 2.0;
  if (r > 1.0) discard;
  float k = r < 0.35 ? mix(1.0, 0.45, r / 0.35) : 0.45 * (1.0 - (r - 0.35) / 0.65);
  vec3 hot = vH < 1.0 ? mix(vec3(0.90, 0.97, 1.0), vec3(1.0, 0.74, 0.34), vH) : mix(vec3(1.0, 0.74, 0.34), vec3(1.0, 0.16, 0.12), vH - 1.0);
  vec3 deep = vH < 1.0 ? mix(vec3(0.11, 0.42, 1.0), vec3(1.0, 0.32, 0.02), vH) : mix(vec3(1.0, 0.32, 0.02), vec3(0.62, 0.0, 0.04), vH - 1.0);
  fragColor = uAura > 0.5 ? vec4(deep, k * 0.72 * vA * uAlpha) : vec4(hot, k * vA * uAlpha);
}`;

// ------------------------------------------------------------------------------------------------- the bones
// drawn over the flesh they are in but behind everything that is before it: their depth is pulled a hand's breadth nearer
const BONE_VERT = /* glsl */`
uniform float uPull;
out vec3 vN;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  vec4 q = projectionMatrix * vec4(mv.xyz * (1.0 - uPull / max(0.3, length(mv.xyz))), 1.0);
  gl_Position.z = q.z / q.w * gl_Position.w;
  vN = normalize(normalMatrix * normal);
}`;
const BONE_FRAG = /* glsl */`
precision highp float;
uniform vec3 uColor;
uniform float uA;
in vec3 vN;
out vec4 fragColor;
void main() { fragColor = vec4(uColor * (0.62 + 0.38 * abs(vN.z) + 0.12 * vN.y), uA); }`;
// ... and the flesh over them: the body's own shapes and its own colours, in two tones of the current's blue
const FLESH_VERT = /* glsl */`
out vec2 vUv;
out vec3 vN;
void main() {
  vUv = uv;
  vN = normalize(normalMatrix * normal);
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  vec4 q = projectionMatrix * vec4(mv.xyz * (1.0 - 0.006 / max(0.3, length(mv.xyz))), 1.0);
  gl_Position.z = q.z / q.w * gl_Position.w;
}`;
const FLESH_FRAG = /* glsl */`
precision highp float;
uniform sampler2D uMap;
uniform float uA;
in vec2 vUv;
in vec3 vN;
out vec4 fragColor;
void main() {
  vec4 t = texture(uMap, vUv);
  if (t.a < 0.5) discard;
  float g = sqrt(dot(t.rgb, vec3(0.3, 0.55, 0.15))) * (0.72 + 0.28 * abs(vN.z));
  float rim = pow(1.0 - abs(vN.z), 2.0);
  fragColor = vec4(mix(vec3(0.01, 0.05, 0.24), vec3(0.10, 0.36, 0.95), g * 0.75) + vec3(0.10, 0.28, 0.5) * rim, uA);
}`;

// boxes [x, y, z, w, h, d] (skin px, in the joint's frame) made one geometry
function boxes(list) {
  const p = [], n = [], ix = [];
  const N = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
  for (const [x, y, z, w, h, d] of list) for (const [a, b, c] of N) {
    const u = [b || c ? 1 : 0, a ? 1 : 0, 0], v = [0, c ? 1 : 0, a || b ? 1 : 0], at = p.length / 3;
    for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      p.push(x + (a + u[0] * s + v[0] * t) * w / 2, y + (b + u[1] * s + v[1] * t) * h / 2, z + (c + u[2] * s + v[2] * t) * d / 2);
      n.push(a, b, c);
    }
    if (a + c - b > 0) ix.push(at, at + 1, at + 2, at, at + 2, at + 3); else ix.push(at, at + 2, at + 1, at, at + 3, at + 2);      // (each seen from outside)
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3));
  g.setIndex(ix);
  return g;
}

function skeleton(B) {
  const cw = B.chestW, ch = B.chestH, cd = B.chestD, hw = B.hipsW, hh = B.hipsH, hd = B.hipsD, hz = B.hipsZ || 0, S = {};
  S.head = [[0, 6.3, 0.2, 5.6, 2.0, 6.0], [0, 4.4, 2.3, 4.8, 2.6, 2.0], [-2.35, 4.6, 0.2, 0.8, 1.8, 3.4], [2.35, 4.6, 0.2, 0.8, 1.8, 3.4], [0, 5.05, -2.5, 5.3, 0.6, 0.9],
    [-2.2, 3.3, -2.3, 1.1, 1.3, 1.1], [2.2, 3.3, -2.3, 1.1, 1.3, 1.1], [0, 3.9, -2.7, 0.7, 1.7, 0.6], [0, 2.35, -2.5, 3.2, 0.6, 1.0],
    [-1.95, 1.7, -0.7, 0.5, 2.0, 1.6], [1.95, 1.7, -0.7, 0.5, 2.0, 1.6], [0, 0.75, -2.2, 3.4, 0.6, 1.0]];
  for (let i = 0; i < 5; i++) { S.head.push([-1.2 + i * 0.6, 1.88, -2.75, 0.42, 0.42, 0.3], [-1.2 + i * 0.6, 1.28, -2.72, 0.42, 0.42, 0.3]); }
  const C = S.chest = [[0, ch * 0.52, -cd * 0.36, 0.6, ch * 0.62, 0.3], [0, ch + 0.15, 0.5, 0.9, 0.42, 0.9], [0, ch - 0.55, 0.6, 0.9, 0.42, 0.9]];
  for (const s of [-1, 1]) {
    C.push([s * cw * 0.24, ch - 0.45, -cd * 0.26, cw * 0.38, 0.34, 0.34], [s * cw * 0.27, ch * 0.68, cd * 0.36, 1.35, 2.0, 0.24]);
    for (let i = 0; i < 5; i++) {
      const y = ch * (0.84 - i * 0.155), w = cw * (0.30 + 0.04 * Math.min(i, 3)), k = i > 3 ? 0.7 : 1;
      C.push([s * w * 0.62, y - 0.34, -cd * 0.35, w * 0.86 * k, 0.27, 0.27], [s * w * 1.12, y - 0.12, -0.05, 0.27, 0.27, cd * 0.62], [s * w * 0.6, y + 0.12, cd * 0.33, w, 0.27, 0.27]);
    }
  }
  for (let i = 0; i < 5; i++) C.push([0, ch * (0.78 - i * 0.18), cd * 0.3, 0.95, 0.62, 0.85]);
  S.spine = [[0, B.waistH * 0.78, B.waistD * 0.22, 1.0, 0.62, 0.9], [0, B.waistH * 0.3, B.waistD * 0.22, 1.0, 0.62, 0.9]];
  S.hips = [[0, hh * 0.9, hz + hd * 0.2, 1.0, 0.6, 0.9], [0, hh * 0.52, hz + hd * 0.24, 1.3, 1.7, 0.6], [0, hh * 0.18, hz - hd * 0.22, hw * 0.3, 0.45, 0.5]];
  for (const s of [-1, 1]) S.hips.push([s * hw * 0.25, hh * 0.66, hz, hw * 0.26, 1.35, hd * 0.44], [s * hw * 0.24, hh * 0.28, hz - hd * 0.06, 0.6, 1.2, hd * 0.34]);
  const up = B.upperArm - 1.5, lo = B.lowerArm, th = B.thighLen, sh = B.shinLen;
  for (const [n, s] of [['L', -1], ['R', 1]]) {
    S['shoulder' + n] = [[0, 0.7, 0, 1.0, 0.9, 1.0], [0, (0.3 - up + 0.6) / 2, 0, 0.6, up - 0.6 + 0.3, 0.6], [0, -up + 0.35, 0, 1.05, 0.6, 0.75]];
    const f = S['elbow' + n] = [[-0.34, -lo * 0.36, 0, 0.36, lo * 0.62, 0.4], [0.34, -lo * 0.36, 0, 0.36, lo * 0.62, 0.4], [0, -lo * 0.71, 0, 1.15, 0.45, 0.6], [-s * 0.85, -lo * 0.82, -0.2, 0.26, 0.9, 0.3]];
    for (let i = 0; i < 4; i++) f.push([-0.6 + i * 0.4, -lo * 0.82, 0, 0.24, 0.72, 0.28], [-0.6 + i * 0.4, -lo * 0.965, 0, 0.2, 0.62, 0.24]);
    S['hip' + n] = [[-s * 0.4, -0.05, 0, 1.2, 0.9, 0.9], [0, -th * 0.48, 0, 0.76, th * 0.86, 0.76], [0, -th + 0.35, 0, 1.4, 0.75, 1.0]];
    const g = S['knee' + n] = [[0, 0, -B.shinD * 0.34, 0.8, 0.8, 0.3], [0, -0.35, 0, 1.35, 0.5, 0.95], [-s * 0.16, -sh * 0.47, -0.12, 0.66, sh * 0.78, 0.66], [s * 0.6, -sh * 0.47, 0.18, 0.3, sh * 0.76, 0.3], [0, -sh + 0.75, 0.3, 1.2, 0.6, 1.4]];
    for (let i = 0; i < 4; i++) g.push([-0.54 + i * 0.36, -sh + 0.35, -0.7, 0.24, 0.34, 1.0]);
  }
  return S;
}

// which bones the current stands in on its way: cuff by cuff (left wrist, right wrist, left ankle, right ankle, waist)
const LIMB = [['elbowL', 'shoulderL', 'chest'], ['elbowR', 'shoulderR', 'chest'], ['kneeL', 'hipL', 'hips'], ['kneeR', 'hipR', 'hips'], ['spine', 'hips']];

class Bones {
  constructor(M) {
    this.M = M; this.j = M.j;
    this.mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: BONE_VERT, fragmentShader: BONE_FRAG, transparent: true, depthWrite: false, toneMapped: false, fog: false,
      uniforms: { uPull: { value: 0.3 }, uColor: { value: new THREE.Color().setRGB(0.93, 0.98, 1, THREE.LinearSRGBColorSpace) }, uA: { value: 0 } } });
    const skin = (map) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: FLESH_VERT, fragmentShader: FLESH_FRAG, transparent: true, depthWrite: false, toneMapped: false, fog: false,
      uniforms: { uMap: { value: map }, uA: { value: 0 } } });
    this.flesh = [skin(M.mat && M.mat.map), skin(M.faceMat && M.faceMat.map)];
    this.parts = [];
    const S = skeleton(M.B);
    for (const k in S) {
      const o = M.j[k];
      if (!o) continue;
      const b = new THREE.Mesh(boxes(S[k]), this.mat), w = { a: 0, w: 0, b, f: null };
      b.renderOrder = 6; b.frustumCulled = false;
      b.onBeforeRender = () => { this.mat.uniforms.uA.value = w.a; this.mat.uniformsNeedUpdate = true; };
      o.add(b);
      const src = M.meshes && M.meshes[k];
      if (src) {
        const f = w.f = new THREE.Mesh(src.geometry, Array.isArray(src.material) ? this.flesh : this.flesh[0]);
        f.renderOrder = 5; f.frustumCulled = false;
        f.onBeforeRender = (r, s, c, g, mat) => { mat.uniforms.uA.value = w.a * 0.8; mat.uniformsNeedUpdate = true; };
        o.add(f);
      }
      w.k = k;
      this.parts.push(w);
    }
    // (and a skirt over them)
    for (const s of M.skirts || []) {
      const w = { a: 0, w: 0, b: null, k: 'hips', f: new THREE.Mesh(s.geo, this.flesh[0]) };
      w.f.renderOrder = 5; w.f.frustumCulled = false;
      w.f.onBeforeRender = (r, c, m, g, mat) => { mat.uniforms.uA.value = w.a * 0.55; mat.uniformsNeedUpdate = true; };
      (s.mesh.parent || M.j.hips).add(w.f);
      this.parts.push(w);
    }
    // the heart: a little left of the middle, behind the breastbone
    this.heartM = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: BONE_VERT, fragmentShader: BONE_FRAG, transparent: true, depthWrite: false, toneMapped: false, fog: false,
      uniforms: { uPull: { value: 0.32 }, uColor: { value: new THREE.Color().setRGB(1, 0.13, 0.16, THREE.LinearSRGBColorSpace) }, uA: { value: 0 } } });
    this.heart = new THREE.Mesh(boxes([[-0.35, 0.55, 0, 0.9, 0.8, 0.9], [0.5, 0.5, 0, 0.8, 0.7, 0.9], [0.05, -0.05, -0.05, 1.7, 0.7, 1.1], [-0.05, -0.65, -0.1, 1.15, 0.6, 0.95], [-0.2, -1.1, -0.15, 0.6, 0.5, 0.7], [0.1, 1.1, 0.1, 0.45, 0.5, 0.45]]), this.heartM);
    this.heart.position.set(-0.75, M.B.chestH * 0.56, -M.B.chestD * 0.12);
    this.heart.renderOrder = 7; this.heart.frustumCulled = false; this.heart.visible = false;
    M.j.chest.add(this.heart);
    this.show(0);
  }

  // which of them it goes through (more of it there), and how much of it there is to see (0..1)
  way(a, z) {
    const on = new Set(['spine']);
    for (const c of a.concat(z)) for (const k of LIMB[c] || []) on.add(k);
    for (const w of this.parts) w.w = on.has(w.k) ? 1 : w.k === 'head' ? 0.8 : 0.42;
  }
  show(k) {
    for (const w of this.parts) {
      w.a = k * w.w;
      if (w.b) w.b.visible = w.a > 0.02;
      if (w.f) w.f.visible = w.a > 0.02;
    }
  }
  beat(k, size) { this.heart.visible = k > 0.02; this.heartM.uniforms.uA.value = k; this.heart.scale.setScalar(size); }

  dispose() {
    for (const w of this.parts) { if (w.b) { w.b.geometry.dispose(); w.b.removeFromParent(); } if (w.f) w.f.removeFromParent(); }
    this.heart.geometry.dispose(); this.heart.removeFromParent();
    this.mat.dispose(); this.heartM.dispose();
    for (const f of this.flesh) f.dispose();
    this.parts = [];
  }
}

// ------------------------------------------------------------------------------------------------- hair on end
// what is too short to hang stands up by itself: tufts all over the scalp, in the colour of their hair
class Tufts {
  constructor(M) {
    this.j = M.j;
    this.M = M;
    this.g = new THREE.Group();
    this.g.name = 'hair on end';
    const c = new THREE.Color(M.app && M.app.hair ? M.app.hair : '#3a2a1a');
    this.mat = shadedMaterial({ color: c });
    this.geo = new THREE.BoxGeometry(0.42, 1, 0.42);
    this.geo.translate(0, 0.5, 0);
    this.list = [];
    let q = ((M.app && M.app.seed) || 7) >>> 0;
    const r = () => { q = (Math.imul(q, 1664525) + 1013904223) >>> 0; return q / 4294967296; };
    const up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3();
    for (let i = 0; i < 26; i++) {
      const m = new THREE.Mesh(this.geo, this.mat), top = i < 15;
      let x = (r() * 2 - 1) * 3.7, y = 8, z = (r() * 2 - 1) * 3.7;
      if (!top) { const s = Math.floor(r() * 3); y = 5 + r() * 2.6; if (s === 0) x = -4.2; else if (s === 1) x = 4.2; else z = 4.2; }
      m.position.set(x, y, z);
      d.set(x * 0.16, top ? 1.2 : 0.55, z * 0.16).normalize();
      m.quaternion.setFromUnitVectors(up, d);
      m.scale.y = 0.001;
      this.g.add(m);
      this.list.push([m, 1.3 + r() * 2.4, r() * TAU]);
    }
    M.j.head.add(this.g);
  }
  step(t, k) {
    this.g.visible = k > 0.06;
    if (!this.g.visible) return;
    const l = this.M.mat && this.M.mat.userData.uLight;
    if (l) this.mat.userData.uLight.value = l.value;
    for (const [m, len, ph] of this.list) m.scale.y = Math.max(0.001, len * k * (0.86 + 0.14 * Math.sin(t * 31 + ph)));
  }
  dispose() { this.g.removeFromParent(); this.geo.dispose(); this.mat.dispose(); }
}
// (somebody with hair on their head: the top of the outer layer is painted)
function hairy(M) {
  try {
    const c = M.skin && M.skin.canvas, a = c && c.getContext('2d').getImageData(40 * U, 0, 8 * U, 8 * U).data;
    let n = 0;
    if (a) for (let i = 3; i < a.length; i += 4) if (a[i] > 128) n++;
    return !!a && n > a.length / 8 && !(M.skin.info && M.skin.info.hat);
  } catch (e) { return false; }
}

// ------------------------------------------------------------------------------------------------- the current
const S_ = { j: '', p: new THREE.Vector3(), n: new THREE.Vector3() };
const _w = new THREE.Vector3(), _m3 = new THREE.Matrix3();
const K = new Float32Array(17 * 3);
// where it runs, from a cuff to the trunk: [part, how far down it]; the trunk's own places are in _path()
const CHAIN = [
  [['l_forearm', 0.9], ['l_forearm', 0.15], ['l_upper_arm', 0.8], ['l_upper_arm', 0.08]], [['r_forearm', 0.9], ['r_forearm', 0.15], ['r_upper_arm', 0.8], ['r_upper_arm', 0.08]],
  [['l_shin', 0.95], ['l_shin', 0.12], ['l_thigh', 0.85], ['l_thigh', 0.1]], [['r_shin', 0.95], ['r_shin', 0.12], ['r_thigh', 0.85], ['r_thigh', 0.1]], []];
// where the light that has nowhere to go leaves them
const TIPS = [['head', 0.02], ['l_hand', 0.9], ['r_hand', 0.9], ['l_forearm', 0.02], ['r_forearm', 0.02], ['l_upper_arm', 0.05], ['r_upper_arm', 0.05], ['l_shin', 0.05], ['r_shin', 0.05], ['l_foot', 0.8], ['r_foot', 0.8], ['head', 0.05], ['l_hand', 0.5], ['r_hand', 0.5]];
const ALLP = Object.keys(NEXT);

export class Current {
  constructor(D, st) {
    this.D = D; this.st = st; this.game = D.game;
    const geo = this.geo = new THREE.BufferGeometry();
    this.P = new Float32Array(MAX * 3); this.A = new Float32Array(MAX * 3);
    geo.setAttribute('position', new THREE.BufferAttribute(this.P, 3).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('aK', new THREE.BufferAttribute(this.A, 3).setUsage(THREE.DynamicDrawUsage));
    geo.setDrawRange(0, 0);
    const u = this.u = { uScale: { value: 400 }, uAlpha: { value: 1 } };
    this.mats = [1, 0].map((aura) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...u, uAura: { value: aura } },
      transparent: true, depthWrite: false, blending: aura ? THREE.NormalBlending : THREE.AdditiveBlending, toneMapped: false, fog: false }));
    this.pts = this.mats.map((m, i) => {
      const p = new THREE.Points(geo, m);
      p.frustumCulled = false; p.renderOrder = 18 + i; p.visible = false;
      return p;
    });
    const size = new THREE.Vector2();
    this.pts[0].onBeforeRender = (r) => { const t = r.getRenderTarget(); u.uScale.value = (t ? t.height : r.getDrawingBufferSize(size).y) * 0.5; };
    st.vis.grp.add(...this.pts);
    // the glow at each cuff
    this.glowM = [0, 1, 2, 3, 4].map(() => new THREE.SpriteMaterial({ map: D.S.dotTex, color: 0x5fb4ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
    this.glows = this.glowM.map((m) => { const s = new THREE.Sprite(m); s.visible = false; s.renderOrder = 17; st.vis.grp.add(s); return s; });
    // what drips off them, on the plate
    this.poolM = new THREE.MeshBasicMaterial({ color: 0x1c2126, transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    this.poolG = new THREE.CircleGeometry(1, 14); this.poolG.rotateX(-Math.PI / 2);
    this.pool = new THREE.Mesh(this.poolG, this.poolM); this.pool.position.set(0.06, 0.002, -0.05); this.pool.visible = false; this.pool.renderOrder = 11;
    st.vis.grp.add(this.pool);
    this.t = 0; this.n = 0; this.q = 1; this.strike = 0; this.sAcc = 0;
    this.J = null; this.ch = null; this.K = { on: 0, light: 0, cuff: [0, 0, 0, 0, 0], bone: 0, heart: 0, wet: 0 };
    this.crawl = []; this.stream = []; this.bolt = [];
    this.sp = []; this.after = 0; this.smokeT = 0; this.dripT = 0; this.steam = 0;
    this.beatT = 0; this.beatA = 9; this.nextBeat = 0.4;
    this.bones = null; this.tufts = null; this.seen = 0; this.hairy = null;
    this.loud = 0; this.err = 0;
  }

  // ---- what the server says of it (display.js onFx). late: how long it has been running already
  charge(m, dist) {
    this.ch = { t: 0, s: Math.max(0.05, Number(m.s) || 0.3), p: clamp(Number(m.p) || 0.5), a: Array.isArray(m.a) ? m.a : [0], sd: m.sd | 0 };
    this._whine(this.ch.s, this.ch.p, dist, 1);
  }
  heart(m, dist) { this._whine(Math.max(0.5, Number(m.s) || 3), 1, dist, 0.6); }

  jolt(m, dist, late = 0, M = null) {
    if (M) this.M = M;
    const p = clamp(Number(m.p) || 0.5), a = Array.isArray(m.a) && m.a.length ? m.a : [0], z = Array.isArray(m.z) && m.z.length ? m.z : [1];
    const d = clamp(Number(m.d) || 0.5, 0.05, 4), c = clamp(Number(m.c) || 0.4, 0.05, 4);
    const ways = a.length > 1 && z.length > 1 ? [[a[0], z[1]], [a[1], z[0]]] : [[a[0], z[0]]];
    this.J = { t: Math.max(0, late), d, c, p, a, z, ways, sd: m.sd | 0, out: !!m.out, back: !!m.back, k: Number(m.k) || 0, stop: !!m.stop, u: [], uT: 0 };
    this.ch = null;
    this.after = Math.max(this.after, 1.6 + 3 * this.J.k + 1.5 * p);
    if (this.bones) this.bones.way(a, z);
    if (late < 0.15 && dist < HEARD) { this.fresh = true; this._zap(this.J, dist); }
  }

  // ---- each frame. o: {e, m, el, cuffs, anch: where each tether is made fast, colH, rr: the rings' radius, dist, fogK, out}
  step(dt, o) {
    const k = this.K, m = this.M = o.m;
    this.t += dt; this.n = 0;
    this.sAcc += dt;
    if (this.sAcc > 0.033) { this.sAcc = 0; this.strike = (this.strike + 1) | 0; }
    const el = o.el || null;
    // (somebody who comes along in the middle of one)
    if (el && el.j && !this.J && el.q !== this.seen) this.jolt({ a: el.j[0], z: el.j[1], p: el.j[2], d: el.j[4], c: el.j[5], sd: el.j[6], k: el.k }, o.dist, el.j[3]);
    if (el && el.q !== undefined) this.seen = el.q;
    const G = this.g = o;
    this.sc = m ? m.s : 0.055;                                         // metres to a skin pixel
    this.thin = clamp(o.dist / 9, 1, 3.4);                             // (farther off: fewer beads)
    let on = 0;
    if (this.ch) { this.ch.t += dt; if (this.ch.t > this.ch.s + 0.4) this.ch = null; }
    const J = this.J;
    if (J) {
      J.t += dt;
      on = smooth(J.t / 0.03) * (1 - smooth((J.t - J.d) / 0.09));
      if (J.t > J.d + J.c + 0.3) this.J = null;
    }
    k.on = on;
    if (m && o.cuffs) {
      if (this.ch) this._charging(dt, this.ch);
      if (J && on > 0.01) this._running(dt, J, on);
      this._ticks(dt, on, el);
      this._sparks(dt);
      this._leavings(dt, on, el);
    }
    // the light of it, eased: on the body (light(), below), at the cuffs, in the bones
    const p = J ? J.p : 0;
    k.light = toward(k.light, on * (0.35 + 0.65 * p), on > k.light ? 11 : 4, dt);
    const swell = 0.88 + 0.12 * Math.sin(this.t * TAU * 1.9);
    for (let i = 0; i < 5; i++) {
      const inn = J && J.a.includes(i), out = J && J.z.includes(i);
      const want = Math.max(on * (inn ? 1 : out ? 0.8 : 0.16) * (0.4 + 0.6 * p), this.ch && this.ch.a.includes(i) ? 0.45 * smooth(this.ch.t / this.ch.s) : 0);
      const c = k.cuff[i] = toward(k.cuff[i], want, want > k.cuff[i] ? 12 : 5, dt), g = this.glows[i];
      g.visible = c > 0.02 && !!o.cuffs;
      if (!g.visible) continue;
      this._loc(o.cuffs[i].pos, g.position);
      g.scale.setScalar((0.24 + 0.42 * c) * (o.cuffs[i].r / 0.13 + 1) * 0.5);
      this.glowM[i].opacity = clamp(c * 0.85 * swell * o.fogK);
    }
    this._inside(dt, o, el, on, p, swell);
    this._voices(dt, o, el);
    this.u.uAlpha.value = clamp(o.fogK);
    const vis = this.n > 0;
    for (const q of this.pts) q.visible = vis;
    if (vis) {
      this.geo.setDrawRange(0, this.n);
      for (const a of ['position', 'aK']) { const b = this.geo.attributes[a]; b.clearUpdateRanges(); b.addUpdateRange(0, this.n * 3); b.needsUpdate = true; }
    }
    this.fresh = false;
  }

  // is there anything left to draw or to hear? (display.js lets go of it when there is not)
  get idle() { return !this.J && !this.ch && this.after <= 0 && !this.sp.length && this.K.light < 0.01 && this.K.bone < 0.01; }
  // is it charging, or running?
  get busy() { return !!(this.J || this.ch); }
  // how much light it throws on the body (0..1)
  get light() { return this.K.light; }

  // ------------------------------------------------------------------ strands
  _seed(s) { this.q = (Math.imul((s | 0) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(this.strike + 11, 0x27d4eb2f)) >>> 0; this._r(); }
  _r() { this.q = (Math.imul(this.q, 1664525) + 1013904223) >>> 0; return this.q / 4294967296; }
  _loc(w, out) { const g = this.st.vis.grp.position; return out.set(w.x - g.x, w.y - g.y, w.z - g.z); }

  _bead(x, y, z, size, a, h = 0) {
    if (this.n >= MAX) return;
    const i = this.n++ * 3, P = this.P, A = this.A;
    P[i] = x; P[i + 1] = y; P[i + 2] = z; A[i] = size; A[i + 1] = a; A[i + 2] = h;
  }

  // one strand from a to b: broken in the middle again and again (as lightning is), a bead every so often along it.
  // jag: how far it strays, against its length; n: which way is out (it strays that way rather than into the flesh)
  _strand(a, b, jag, size, alpha, { segs = 8, n = null, upto = 1, h = 0, taper = 0 } = {}) {
    const L = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
    if (!(L > 1e-4)) return;
    K[0] = a.x; K[1] = a.y; K[2] = a.z;
    K[segs * 3] = b.x; K[segs * 3 + 1] = b.y; K[segs * 3 + 2] = b.z;
    let amp = jag * L;
    for (let st = segs >> 1; st >= 1; st >>= 1) {
      for (let i = st; i < segs; i += 2 * st) {
        const o = (n ? this._r() * 0.8 + 0.1 : 0) * amp;
        for (let c = 0; c < 3; c++) K[i * 3 + c] = (K[(i - st) * 3 + c] + K[(i + st) * 3 + c]) / 2 + (this._r() - 0.5) * 2 * amp * (n ? 0.7 : 1);
        if (n) { K[i * 3] += n.x * o; K[i * 3 + 1] += n.y * o; K[i * 3 + 2] += n.z * o; }
      }
      amp *= 0.52;
    }
    const gap = size * 0.3 * this.thin, end = upto * segs;
    for (let i = 0; i < segs && i < end; i++) {
      const x = K[i * 3], y = K[i * 3 + 1], z = K[i * 3 + 2], dx = K[i * 3 + 3] - x, dy = K[i * 3 + 4] - y, dz = K[i * 3 + 5] - z;
      const c = Math.max(1, Math.ceil(Math.hypot(dx, dy, dz) / gap));
      for (let k = 0; k < c; k++) {
        const f = k / c;
        if (i + f > end) return;
        this._bead(x + dx * f, y + dy * f, z + dz * f, size * (taper ? 1 - taper * (i + f) / segs : 1), alpha, h);
      }
    }
  }

  // a place on their skin, that far off it, and which way is out there (in the plate's frame)
  _skin(part, f, u, v, by, out, n) {
    const m = this.g.m, S = skinAt(m.B, part, f, clamp(u), clamp(v), S_), o = m.j[S.j];
    if (!o) return null;
    n.copy(S.n).applyMatrix3(_m3.setFromMatrix4(o.matrixWorld)).normalize();
    // (under a skirt it runs over the cloth, not beneath it)
    if (m.skirts && m.skirts.length && (S.j[0] === 'h' || S.j[0] === 'k') && S.j !== 'hips' && S.j !== 'head') {
      const p = m.skirts[0].p, B = m.B, k = (p.topY - S.p.y + (S.j[0] === 'k' ? B.thighLen : 0)) / p.len;
      if (k < 1) by += Math.max(0, f < 2 ? lerp(p.d0, p.d1, k) / 2 - B.legD / 2 : lerp(p.w0, p.w1, k) / 2 - B.legX - B.legW / 2) * m.s;
    }
    _w.copy(S.p).applyMatrix4(o.matrixWorld).addScaledVector(n, by);
    return this._loc(_w, out);
  }

  // the way from cuff a to cuff z over the skin: k 0 in front, 1 behind, 2 along the outside
  _path(a, z, k, w) {
    const out = [], back = k === 1, tr = (part, u, v) => out.push([back ? (part === 'pelvis' ? 'buttocks' : 'back') : part, back ? 1 : 0, back ? 1 - u : u, back ? (part === 'chest' ? v * 0.6 : part === 'abdomen' ? 0.85 : v) : v]);
    const limb = (c, rev) => { const l = CHAIN[c].map(([q, v]) => [q, k === 2 ? (c % 2 ? 3 : 2) : back ? 1 : 0, 0.5 + 0.28 * (w[out.length % 7] - 0.5) * 2, v]); out.push(...(rev ? l.reverse() : l)); };
    const side = (c) => (c % 2 ? 0.14 : 0.86), arm = (c) => c < 2, w0 = 0.16 * (w[3] - 0.5);
    limb(a, false);
    if (arm(a)) tr('chest', side(a), 0.2); else if (a < 4) tr('pelvis', side(a) * 0.6 + 0.2, 0.5); else tr('abdomen', 0.5 + w0, 0.6);
    if (arm(a) && arm(z)) tr('chest', 0.5 + w0, 0.35 + 0.3 * w[4]);
    else if (arm(a) !== arm(z) && z !== 4 && a !== 4) { const up = () => tr('chest', 0.5 + w0, 0.55 + 0.2 * w[4]), dn = () => tr('abdomen', 0.5 - w0, 0.5); if (arm(a)) { up(); dn(); } else { dn(); up(); } }
    else if (!arm(a) && !arm(z)) tr('pelvis', 0.5 + w0, 0.25);
    if (arm(z)) tr('chest', side(z), 0.2); else if (z < 4) tr('pelvis', side(z) * 0.6 + 0.2, 0.5); else tr('abdomen', 0.5 + w0, 0.6);
    limb(z, true);
    return out;
  }

  // ------------------------------------------------------------------ it charges
  _charging(dt, c) {
    const f = clamp(c.t / c.s), g = this.g, top = c.a[0] < 2, A = this._a || (this._a = new THREE.Vector3()), B = this._b || (this._b = new THREE.Vector3());
    // a ring of it, climbing to the wrists or sinking to the ankles it will go in at
    const y0 = top ? 0.05 : g.colH - 0.06, y1 = top ? g.colH - 0.06 : 0.05, y = lerp(y0, y1, Math.pow(f, 1.6)), R = g.rr * (1 - 0.02 * f), N = Math.round(150 / this.thin), al = 0.25 + 0.6 * f;
    this._seed(c.sd);
    let j = 0, jy = 0;
    for (let i = 0; i < N; i++) {
      if (i % 5 === 0) { j = (this._r() - 0.5) * 0.05 * (0.4 + f); jy = (this._r() - 0.5) * 0.1 * (0.4 + f); }
      const th = i / N * TAU + this.t * 2.2;
      this._bead(Math.cos(th) * (R + j), y + jy, Math.sin(th) * (R + j), 0.03 + 0.02 * f * c.p, al * (0.5 + 0.5 * Math.sin(th * 3 + this.t * 5)), 0);
    }
    for (const i of c.a) {
      if (i > 3 || !g.anch) continue;
      const a = g.anch[i], b = this._loc(g.cuffs[i].pos, B);
      // light running down the tether, faster and closer together
      const run = 3 + Math.round(5 * f * (0.5 + c.p));
      for (let k = 0; k < run; k++) {
        const x = (k / run + c.t * (1.5 + 4.5 * f * f)) % 1;
        A.lerpVectors(a, b, x);
        for (let q = 0; q < 4; q++) this._bead(A.x + (b.x - a.x) * q * -0.012, A.y + (b.y - a.y) * q * -0.012, A.z + (b.z - a.z) * q * -0.012, 0.05 - q * 0.009, (0.9 - q * 0.2) * (0.4 + 0.6 * f), 0);
      }
      // tongues of it round the cuff
      this._corona(i, 0.25 + 0.6 * f, c.sd + i * 7);
    }
  }

  // round a cuff: a ragged ring of it, and tongues that lick out
  _corona(i, k, sd) {
    const c = this.g.cuffs[i], q = c.quat, r = c.r + 0.02, X = this._x || (this._x = new THREE.Vector3()), Z = this._z || (this._z = new THREE.Vector3()), Y = this._y || (this._y = new THREE.Vector3());
    const o = this._loc(c.pos, this._o || (this._o = new THREE.Vector3())), a = this._a, b = this._b;
    X.set(1, 0, 0).applyQuaternion(q); Z.set(0, 0, 1).applyQuaternion(q); Y.set(0, 1, 0).applyQuaternion(q);
    this._seed(sd);
    const N = Math.round(22 / this.thin) + 4;
    for (let n = 0; n < N; n++) {
      const th = this._r() * TAU, R = r + this._r() * 0.03, y = (this._r() - 0.5) * 0.07;
      this._bead(o.x + (X.x * Math.cos(th) + Z.x * Math.sin(th)) * R + Y.x * y, o.y + (X.y * Math.cos(th) + Z.y * Math.sin(th)) * R + Y.y * y, o.z + (X.z * Math.cos(th) + Z.z * Math.sin(th)) * R + Y.z * y, 0.03 + 0.02 * k, k, 0);
    }
    for (let n = 0; n < 2 + 4 * k; n++) {
      const th = this._r() * TAU, R2 = r + (0.05 + 0.15 * this._r()) * (0.4 + k), y = (this._r() - 0.5) * 0.3 * k, y2 = y + (this._r() - 0.5) * 0.2, t2 = th + (this._r() - 0.5) * 1.2;
      a.set(o.x + (X.x * Math.cos(th) + Z.x * Math.sin(th)) * r, o.y + (X.y * Math.cos(th) + Z.y * Math.sin(th)) * r, o.z + (X.z * Math.cos(th) + Z.z * Math.sin(th)) * r);
      b.set(o.x + (X.x * Math.cos(t2) + Z.x * Math.sin(t2)) * R2 + Y.x * y2, o.y + (X.y * Math.cos(t2) + Z.y * Math.sin(t2)) * R2 + Y.y * y2, o.z + (X.z * Math.cos(t2) + Z.z * Math.sin(t2)) * R2 + Y.z * y2);
      this._strand(a, b, 0.16, 0.022 + 0.012 * k, k * 0.9, { segs: 4, taper: 0.5 });
    }
  }

  // ------------------------------------------------------------------ it runs through them
  _running(dt, J, on) {
    const g = this.g, p = J.p, a = this._a || (this._a = new THREE.Vector3()), b = this._b || (this._b = new THREE.Vector3()), n = this._n || (this._n = new THREE.Vector3()), n2 = this._n2 || (this._n2 = new THREE.Vector3());
    const near = g.dist < NEAR, reach = smooth(J.t / 0.07) * 1.02, fat = (0.036 + 0.026 * p) * (J.back ? 1.25 : 1), off = 0.022;
    // (where exactly it runs wanders over the skin)
    J.uT -= dt;
    if (J.uT <= 0) { J.uT = 0.1; J.u = J.ways.map(() => [0, 1, 2].map(() => [0, 0, 0, 0, 0, 0, 0].map(() => Math.random()))); }
    // the tethers: in, and out again
    for (const [list, thick] of [[J.a, 1], [J.z, 0.75]]) for (const i of list) {
      if (i > 3 || !g.anch) continue;
      this._loc(g.cuffs[i].pos, b);
      this._seed(J.sd + i * 31);
      for (let k = 0; k < (near ? 3 : 1); k++) this._strand(g.anch[i], b, k ? 0.09 : 0.05, fat * thick * (k ? 0.6 : 1.15), on * (k ? 0.75 : 1), { segs: 8 });
      this._corona(i, (0.55 + 0.45 * p) * on, J.sd + i * 7);
    }
    if (J.a.includes(4) || J.z.includes(4)) this._corona(4, (0.5 + 0.4 * p) * on, J.sd + 5);
    // the thick of it, along the limbs and over the trunk
    J.ways.forEach(([ca, cz], w) => {
      for (let k = 0; k < (near ? 3 : 2); k++) {
        const L = this._path(ca, cz, k, J.u[w][k]), m = L.length - 1;
        this._seed(J.sd + 101 * w + 13 * k);
        const upto = reach * m, size = fat * (k === 2 ? 0.62 : 1);
        let ok = this._skin(...L[0], off, a, n);
        for (let i = 0; i < m && i < upto && ok; i++) {
          ok = this._skin(...L[i + 1], off, b, n2);
          if (!ok) break;
          n.add(n2).normalize();
          this._strand(a, b, 0.12, size, on * (k === 2 ? 0.8 : 1), { segs: 4, n, upto: clamp(upto - i) });
          if (near && k < 2) this._strand(a, b, 0.24, size * 0.45, on * 0.7, { segs: 8, n, upto: clamp(upto - i) });
          a.copy(b); n.copy(n2);
        }
      }
    });
    // small ones, all over them
    const want = near ? Math.round(6 + 12 * p) : 4;
    while (this.crawl.length < want) this.crawl.push(this._crawler(J));
    // into the wall of the column: they feel their way along it, and split where they touch it
    const ws = Math.round((near ? 3 : 1.5) + 7 * p);
    while (this.stream.length < ws) { const t = TIPS[Math.floor(Math.random() * TIPS.length)]; this.stream.push({ q: [t[0], Math.floor(rnd(0, 4)), Math.random(), t[1]], t: 0, d: rnd(0.12, 0.42), th: null, y: rnd(-0.35, 0.45), w: rnd(-1.6, 1.6), s: (Math.random() * 1e6) | 0 }); }
    for (let i = this.stream.length - 1; i >= 0; i--) {
      const s = this.stream[i];
      s.t += dt;
      if (s.t > s.d) { this.stream.splice(i, 1); continue; }
      if (!this._skin(...s.q, 0.01, a, n)) continue;
      if (s.th === null) { s.th = Math.atan2(a.z, a.x) + rnd(-0.5, 0.5); s.y = clamp(a.y + s.y, 0.1, g.colH - 0.1); }
      s.th += s.w * dt; s.y = clamp(s.y + s.w * 0.25 * dt, 0.08, g.colH - 0.08);
      const R = g.rr * 0.985, k = on * smooth(s.t / 0.04) * (1 - smooth((s.t - s.d + 0.08) / 0.08)) * (0.5 + 0.5 * p);
      b.set(Math.cos(s.th) * R, s.y, Math.sin(s.th) * R);
      this._seed(s.s);
      this._strand(a, b, 0.13, 0.026 + 0.014 * p, k * 0.9, { segs: 8, taper: 0.25 });
      for (let f = 0; f < 3; f++) {
        const th = s.th + (this._r() - 0.5) * 0.7, y = clamp(s.y + (this._r() - 0.5) * 0.4, 0.04, g.colH - 0.03);
        a.set(Math.cos(th) * R, y, Math.sin(th) * R);
        this._strand(b, a, 0.18, 0.018, k * 0.8, { segs: 4, taper: 0.6 });
      }
    }
    // from the toes to the plate, and out over it
    const feet = Math.round(1 + 2.4 * p) + (J.z.some((c) => c === 2 || c === 3) ? 1 : 0);
    while (this.bolt.length < feet) { const s = Math.random() < 0.5 ? 'l_foot' : 'r_foot'; this.bolt.push({ part: s, t: 0, d: rnd(0.1, 0.3), x: rnd(-0.34, 0.34), z: rnd(-0.34, 0.34), s: (Math.random() * 1e6) | 0 }); }
    for (let i = this.bolt.length - 1; i >= 0; i--) {
      const s = this.bolt[i];
      s.t += dt;
      if (s.t > s.d) { this.bolt.splice(i, 1); continue; }
      if (!this._skin(s.part, Math.floor(i % 4), 0.5, 1, 0.006, a, n)) continue;
      const k = on * smooth(s.t / 0.03) * (1 - smooth((s.t - s.d + 0.06) / 0.06)) * (0.55 + 0.45 * p);
      b.set(a.x * 0.7 + s.x, 0.012, a.z * 0.7 + s.z);
      this._seed(s.s);
      this._strand(a, b, 0.11, fat * 0.85, k, { segs: 8 });
      this._strand(a, b, 0.2, fat * 0.4, k * 0.7, { segs: 8 });
      for (let f = 0; f < 4; f++) {
        const th = this._r() * TAU, R = 0.1 + this._r() * 0.26;
        a.set(b.x + Math.cos(th) * R, 0.012, b.z + Math.sin(th) * R);
        this._strand(b, a, 0.2, 0.017, k * 0.85, { segs: 4, taper: 0.7 });
      }
      if (near && Math.random() < dt * 14 * p) this._throw(b, 1, 1.3, 0.5);
    }
    // sparks: at once where it goes in, then on as long as it runs
    const rate = this.fresh ? 16 + 22 * p : 0;
    for (const i of J.a.concat(J.z)) {
      const c = this._loc(g.cuffs[i].pos, a);
      const num = rate / (J.a.length + J.z.length) + (Math.random() < dt * (10 + 26 * p) ? 1 : 0);
      if (num >= 1) this._throw(c, Math.round(num), 1.5 + p, 0.75);
    }
  }

  // one of the small ones: a stretch of skin, and on from there
  _crawler(J) {
    const s = J ? (Math.random() < 0.6 ? J.a : J.z) : [Math.floor(Math.random() * 4)], c = s[Math.floor(Math.random() * s.length)];
    const part = Math.random() < 0.45 ? (CHAIN[c][0] || ['abdomen'])[0] : ALLP[Math.floor(Math.random() * ALLP.length)];
    return { a: [part, Math.floor(rnd(0, 4)), Math.random(), Math.random()], b: null, left: 0, at: -1, hops: 2 + Math.floor(rnd(0, 5)), s: (Math.random() * 1e6) | 0 };
  }
  _crawl(on, size) {
    const a = this._a, b = this._b, n = this._n, n2 = this._n2;
    for (let i = this.crawl.length - 1; i >= 0; i--) {
      const c = this.crawl[i];
      if (c.at !== this.strike) {
        c.at = this.strike;
        if (c.left-- <= 0) {
          if (c.hops-- <= 0) { this.crawl.splice(i, 1); continue; }
          if (c.b) c.a = c.b;
          const nx = NEXT[c.a[0]] || ['chest'], part = Math.random() < 0.5 ? nx[Math.floor(Math.random() * nx.length)] : c.a[0];
          c.b = [part, Math.random() < 0.7 ? c.a[1] : Math.floor(rnd(0, 4)), Math.random(), Math.random()];
          c.left = 1 + Math.floor(rnd(0, 3));
        }
      }
      if (!c.b || !this._skin(...c.a, 0.014, a, n) || !this._skin(...c.b, 0.014, b, n2)) continue;
      n.add(n2).normalize();
      this._seed(c.s + c.hops);
      this._strand(a, b, 0.2, size, on, { segs: 4, n });
      if (this._r() < 0.4) { a.copy(b).addScaledVector(n2, 0.05 + 0.09 * this._r()); a.x += (this._r() - 0.5) * 0.08; a.y += (this._r() - 0.5) * 0.08; this._strand(b, a, 0.2, size * 0.6, on * 0.8, { segs: 4, taper: 0.7 }); }
    }
  }

  // ------------------------------------------------------------------ what goes on after it has let go
  _ticks(dt, on, el) {
    const a = this._a || (this._a = new THREE.Vector3()); this._b = this._b || new THREE.Vector3(); this._n = this._n || new THREE.Vector3(); this._n2 = this._n2 || new THREE.Vector3(); void a;
    if (on > 0.05) { this._crawl(on * 0.9, 0.024 + 0.014 * (this.J ? this.J.p : 0.5)); return; }
    this.stream.length = 0; this.bolt.length = 0;
    this.after = Math.max(0, this.after - dt);
    if (this.after > 0 && Math.random() < dt * Math.min(9, 1.2 + 3 * this.after) && this.crawl.length < 5) this.crawl.push(this._crawler(null));
    if (this.crawl.length) {
      this._crawl(0.85, 0.02);
      if (this._tickT === undefined || this.t > this._tickT) { this._tickT = this.t + rnd(0.08, 0.4); this._snap(0.35); }
    }
    void el;
  }

  _throw(at, n, speed, life) {
    for (let k = 0; k < n && this.sp.length < SPARKS; k++) {
      const th = Math.random() * TAU, out = rnd(0.2, 1) * speed;
      this.sp.push({ x: at.x, y: at.y, z: at.z, vx: Math.cos(th) * out, vy: rnd(-0.2, 1.5) * speed * 0.8, vz: Math.sin(th) * out, t: 0, d: life * rnd(0.6, 1.5), s: rnd(0.014, 0.028) });
    }
  }
  _sparks(dt) {
    for (let i = this.sp.length - 1; i >= 0; i--) {
      const s = this.sp[i];
      s.t += dt;
      if (s.t > s.d) { this.sp.splice(i, 1); continue; }
      s.vy -= 6.5 * dt;
      const dr = Math.exp(-0.9 * dt);
      s.vx *= dr; s.vz *= dr;
      s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt;
      const floor = Math.hypot(s.x, s.z) < 0.66 ? 0.008 : -0.18;
      if (s.y < floor && s.vy < 0) { s.y = floor; s.vy *= -0.42; s.vx *= 0.7; s.vz *= 0.7; if (s.vy < 0.25) s.vy = 0; }
      const f = s.t / s.d, h = clamp(f * 1.7, 0, 1.7), al = (1 - f * f) * 0.95;
      for (let q = 0; q < 3; q++) this._bead(s.x - s.vx * 0.011 * q, s.y - s.vy * 0.011 * q, s.z - s.vz * 0.011 * q, s.s * (1 - q * 0.22), al * (1 - q * 0.3), h);
    }
  }

  // smoke from under the cuffs and out of the hair, steam, sweat and spit thrown off them, drips on the plate
  _leavings(dt, on, el) {
    const ars = this.game.arsenal, g = this.g, J = this.J, near = g.dist < NEAR;
    const wet = el && el.w ? el.w : 0;
    this.K.wet = toward(this.K.wet, wet, wet > this.K.wet ? 0.9 : 0.3, dt);
    this.pool.visible = this.K.wet > 0.03;
    if (this.pool.visible) { const r = (0.1 + 0.27 * Math.sqrt(this.K.wet)); this.pool.scale.set(r * 1.15, 1, r * 0.9); this.poolM.opacity = clamp(0.5 * Math.min(1, this.K.wet * 3) * g.fogK); }
    if (!ars || !near || ars.fx.length > 300) return;
    const W = this._w || (this._w = new THREE.Vector3()), at = (i) => g.cuffs[i].pos.toArray();
    const burnt = (el && el.c) || [0, 0, 0, 0, 0], hot = J ? J.p : 0;
    this.smokeT -= dt;
    if (this.smokeT <= 0) {
      const list = J && J.t > 0.12 ? J.a.concat(J.z) : [];
      this.smokeT = list.length ? 0.16 / (0.4 + hot) : 0.7;
      const i = list.length ? list[Math.floor(Math.random() * list.length)] : this.after > 0 ? burnt.findIndex((c) => c > 0.3 && Math.random() < 0.5) : -1;
      if (i >= 0 && g.cuffs[i]) ars.smoke(at(i), { n: 1, size: 0.06 + 0.05 * hot + 0.05 * (burnt[i] || 0), life: 0.75, grow: 2.2 });
      if (this.after > 0 && el && el.r > 0.25 && Math.random() < el.r) { g.m.j.head.localToWorld(W.set(rnd(-2, 2), 8.4, rnd(-2, 2))); ars.smoke(W.toArray(), { n: 1, size: 0.06, life: 0.8, grow: 2 }); }
    }
    if (this.fresh && J) {
      const n = Math.round(3 + 8 * (el && el.s ? el.s : 0.2));
      for (const [part, k] of [['head', 0.6], ['chest', 0.4]]) if (this._skin(part, 0, Math.random(), 0.3, 0.02, this._a, this._n)) { W.copy(this._a).add(this.st.vis.grp.position); ars.debris(W.toArray(), { n: Math.max(1, Math.round(n * k)), color: 0xd6e8f4, size: 0.013, dir: [this._n.x, 0.5, this._n.z], push: 1.3, speed: 1.2, life: 0.7 }); }
      this.steam = 0.6 + 1.2 * hot;
    }
    if (this.steam > 0 && !on) {
      this.steam -= dt;
      if (Math.random() < dt * 5 && this._skin(Math.random() < 0.5 ? 'chest' : 'head', Math.floor(rnd(0, 4)), Math.random(), 0.1, 0.03, this._a, this._n)) { W.copy(this._a).add(this.st.vis.grp.position); ars.smoke(W.toArray(), { n: 1, size: 0.1, life: 0.6, grow: 2, color: 0xe6eef6, rise: 0.3 }); }
    }
    this.dripT -= dt;
    if (this.dripT <= 0) {
      this.dripT = rnd(0.25, 0.9);
      if (wet > 0.2 && Math.random() < wet) { const s = Math.random() < 0.5 ? 'l_foot' : 'r_foot'; if (this._skin(s, 0, 0.5, 1, 0, this._a, this._n)) ars.debris(W.copy(this._a).add(this.st.vis.grp.position).toArray(), { n: 1, color: 0x9fa58a, size: 0.018, speed: 0.05, life: 0.9 }); }
      if (el && (el.n || el.m) && ars.gore() && this._skin('head', 0, 0.5, 0.97, 0.01, this._a, this._n)) ars.debris(W.copy(this._a).add(this.st.vis.grp.position).toArray(), { n: 1, color: 0x7a0a0a, size: 0.02, speed: 0.12, life: 1.0 });
      else if (el && el.z && this._skin('head', 0, 0.5, 0.9, 0.01, this._a, this._n)) ars.debris(W.copy(this._a).add(this.st.vis.grp.position).toArray(), { n: 2, color: 0xeef2ee, size: 0.016, speed: 0.2, life: 0.8 });
    }
  }

  // ------------------------------------------------------------------ inside them
  _inside(dt, o, el, on, p, swell) {
    const k = this.K, m = o.m, near = !!m && o.dist < NEAR && !!m.meshes;
    const want = near ? on * smooth((p - 0.2) / 0.6) : 0;
    k.bone = toward(k.bone, want, want > k.bone ? 9 : 5, dt);
    const v = m && m.volt;
    if (this.bones && (!near || this.bones.M !== m || this.bones.j !== m.j)) { this.bones.dispose(); this.bones = null; }
    if (this.tufts && (!near || this.tufts.M !== m || this.tufts.j !== m.j)) { this.tufts.dispose(); this.tufts = null; }
    const sick = el && el.h ? 1 : 0;
    if (near && !this.bones && (k.bone > 0.01 || sick)) { this.bones = new Bones(m); this.bones.way(this.J ? this.J.a : [0], this.J ? this.J.z : [1]); }
    if (this.bones) {
      this.bones.show(k.bone * 0.95 * swell * o.fogK);
      // the heart: seen with the bones, and on its own when something is wrong with it
      k.heart = toward(k.heart, el && el.h === 2 ? 0.55 : sick ? 0.75 : 0, 4, dt);
      this.beatA += dt;
      const b = this.beatA, pump = b < 0.1 ? Math.sin(b / 0.1 * Math.PI) : b > 0.16 && b < 0.28 ? 0.6 * Math.sin((b - 0.16) / 0.12 * Math.PI) : 0;
      const quiver = sick && el.h !== 2 ? Math.sin(this.t * TAU * 5.3) * 0.035 + Math.sin(this.t * TAU * 7.9) * 0.025 : 0;
      this.bones.beat(clamp(Math.max(k.bone, k.heart) * o.fogK), 1 + 0.2 * pump + quiver + (on > 0.3 ? 0.12 : 0));
    }
    const hk = v ? v.hairK : 0;
    if (near && hk > 0.08 && !this.tufts) { if (this.hairy === null || this.hairOf !== m) { this.hairy = hairy(m); this.hairOf = m; } if (this.hairy) this.tufts = new Tufts(m); }
    if (this.tufts) this.tufts.step(this.t, hk);
  }

  // ------------------------------------------------------------------ what is heard of it
  _au() { const au = this.game.audio; return au && au.ensure && au.vol && au.ensure() && au.ctx ? au : null; }
  _L(dist) { return clamp(1 - dist / HEARD); }

  // the field charging: a whine that climbs, ticks that come closer together
  _whine(s, p, dist, k) {
    const L = this._L(dist) * k, au = L > 0.02 ? this._au() : null;
    if (!au) return;
    const c = au.ctx, t = c.currentTime + 0.005, g = c.createGain(), pk = 0.05 * L * (0.5 + 0.5 * p) * au.vol.effects;
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(0.0002, pk), t + s * 0.85); g.gain.linearRampToValueAtTime(0, t + s + 0.03);
    g.connect(au.master);
    for (const [type, f0, f1, q] of [['triangle', 210, 1500 + 1300 * p, 1], ['sawtooth', 105, 760 + 640 * p, 0.35], ['sine', 420, 3100 + 2400 * p, 0.5]]) {
      const o = c.createOscillator(), og = c.createGain();
      o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + s);
      og.gain.value = q; o.connect(og); og.connect(g); o.start(t); o.stop(t + s + 0.06);
    }
    for (let x = 0.02, gap = s * 0.2; x < s; x += gap, gap = Math.max(0.018, gap * 0.8)) au._burst(3000 + 2500 * x / s, 0.01, 0.12 * L * (0.3 + x / s), 5, 'bandpass', x);
  }

  // a tick of it on the skin
  _snap(k) {
    const d = this.g ? this.g.dist : 99, L = this._L(d) * clamp(1 - d / 14), au = L > 0.05 ? this._au() : null;
    if (au) for (let i = 0; i < 2; i++) au._burst(3000 + Math.random() * 4000, 0.012, k * L * rnd(0.3, 0.8), 4, 'bandpass', i * rnd(0.02, 0.05));
  }

  // the jolt: the crack of it, the mains howling through them as long as it runs, a crackle over that - and them
  _zap(J, dist) {
    const L = this._L(dist), au = L > 0.02 ? this._au() : null;
    if (!au) return;
    const ars = this.game.arsenal, d = J.d, p = J.p, c = au.ctx, t = c.currentTime + 0.004;
    if (ars && ars.sound) ars.sound('shock_hit', dist * 1.6 + 4);
    au._burst(820, 0.07, (0.5 + 0.5 * p) * L, 0.8, 'lowpass'); au._tone(64, 0.2, (0.4 + 0.5 * p) * L, 'sine', 0.5); au._burst(5200, 0.05, 0.35 * L, 0.8, 'highpass');
    const g = c.createGain(), pk = 0.17 * L * (0.45 + 0.7 * p) * au.vol.effects, end = t + d;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(pk, t + 0.015); g.gain.setValueAtTime(pk, Math.max(t + 0.02, end - 0.02)); g.gain.linearRampToValueAtTime(0, end + 0.07);
    const lfo = c.createOscillator(), lg = c.createGain();
    lfo.frequency.value = 7.3; lg.gain.value = 0.3; const am = c.createGain(); am.gain.value = 0.8; lfo.connect(lg); lg.connect(am.gain); lfo.start(t); lfo.stop(end + 0.1);
    am.connect(g); g.connect(au.master);
    for (const [type, f, q, ft, fq] of [['sawtooth', 50, 1, 'lowpass', 420], ['square', 100, 0.55, 'bandpass', 900], ['sawtooth', 150, 0.5, 'bandpass', 2100], ['sawtooth', 100.7, 0.4, 'highpass', 2600]]) {
      const o = c.createOscillator(), og = c.createGain(), fl = c.createBiquadFilter();
      o.type = type; o.frequency.value = f; og.gain.value = q; fl.type = ft; fl.frequency.value = fq; fl.Q.value = 0.9;
      o.connect(fl); fl.connect(og); og.connect(am); o.start(t); o.stop(end + 0.1);
    }
    const n = Math.min(44, Math.round(d * (14 + 22 * p)));
    for (let i = 0; i < n; i++) au._burst(1700 + Math.random() * 5600, rnd(0.008, 0.024), rnd(0.12, 0.5) * L * (0.4 + 0.6 * p), 4, 'bandpass', 0.05 + d * (i + Math.random()) / n);
    au._burst(5400, 0.5, 0.1 * L * p, 0.7, 'highpass', d);                        // (the skin under the cuffs)
    this._cry(au, J, L);
  }

  // them: through the teeth, out loud, or not a sound - the breath is locked in as well - until it lets go
  _cry(au, J, L) {
    const m = this.M;
    if (!m || !m.voice || !(au.vol.voices > 0)) return;
    const V = m.voice(), f0 = V.f * rnd(0.94, 1.06), k = L * au.vol.voices, d = J.d, tired = clamp(J.k * 0.7);
    const say = (f, dur, g, o) => { au._voice(f, dur, g * k, { formant: 1000, q: 4, attack: 0.01, ...o }); au._voice(f * 1.006, dur, g * k * 0.55, { formant: 2300, q: 6, attack: 0.01, ...o, type: 'square' }); };
    if (J.out) { au._voice(f0 * 0.7, Math.min(0.5, d), 0.05 * k, { formant: 420, q: 3, attack: 0.02, slide: 0.8, vib: 90, vibHz: 14 }); return; }
    const kind = J.back ? 2 : (m.volt && m.volt.J ? m.volt.J.face : 0), n = Math.min(24, Math.round(d / 0.074));
    if (kind === 2) { say(f0 * 1.9, 0.09, 0.09); for (let i = 1; i < n; i += 2) au._burst(700 + Math.random() * 300, 0.018, 0.07 * k, 3, 'bandpass', i * 0.074); }                         // (choked off)
    else for (let i = 0; i < n; i++) say(f0 * (kind ? 1.75 + 0.7 * J.p : 1.15) * rnd(0.93, 1.1) * (1 - 0.15 * tired), 0.078, (kind ? 0.1 : 0.075) * (1 - 0.35 * tired * i / n), { delay: i * 0.074, ...(kind ? null : { formant: 520, q: 3 }) });
    // it lets go: the breath torn in, or the scream that was held back
    if (kind === 2 || J.back) au._sweep(420, 1900, J.back ? 0.95 : 0.5, 0.13 * k, 1.1, 'bandpass', d + 0.05);
    if (!J.back) say(f0 * (1.7 - 0.5 * tired), 0.45 + 0.4 * J.p, 0.095, { slide: 0.52, delay: d + (kind === 2 ? 0.5 : 0.04), vib: 65, vibHz: 9, attack: 0.03 });
  }

  // their breath, their teeth, their heart: for whoever stands near enough
  _voices(dt, o, el) {
    const m = o.m, v = m && m.volt;
    if (!v) return;
    const said = v.said.splice(0), d = o.dist, L = this._L(d) * clamp(1 - d / 15), au = L > 0.03 ? this._au() : null;
    // the heart keeps its own time: faster with what has piled up in them, out of step when it stumbles, not at all when it stands still
    const h = el ? el.h || 0 : 0;
    this.beatT += dt;
    if (h !== 2 && this.beatT > this.nextBeat) {
      this.beatT = 0; this.beatA = 0;
      const hr = 88 + 80 * clamp((el && el.k) || 0) + 20 * ((el && el.d) || 0);
      this.nextBeat = 60 / hr * (h === 1 ? rnd(0.45, 2.1) : rnd(0.97, 1.03));
      const n = clamp(1 - d / 5.5) * clamp(0.25 + ((el && el.k) || 0) + (h ? 0.5 : 0) + ((el && el.d) || 0) * 0.4);
      if (au && n > 0.05 && el) { au._tone(56, 0.09, 0.3 * n, 'sine', 0.7); au._tone(47, 0.1, 0.2 * n, 'sine', 0.7, 0.15); }
    }
    if (!au) return;
    const V = m.voice(), k = L * au.vol.voices;
    for (const [w, a] of said) {
      if (w === 'in') au._sweep(480, 1450, 0.32, 0.05 * k * a, 1.2, 'bandpass');
      else if (w === 'out') { if (Math.random() < 0.6) au._voice(V.f * rnd(0.85, 1.15), 0.3, 0.035 * k * a, { formant: 560, q: 3, slide: 0.7, vib: 40, vibHz: 8 }); else au._sweep(1200, 420, 0.3, 0.04 * k * a, 1, 'bandpass'); }
      else if (w === 'sob') { au._voice(V.f * rnd(1.25, 1.5), 0.12, 0.04 * k * (0.5 + a), { formant: 760, q: 4, slide: 0.86, attack: 0.03 }); au._sweep(900, 1700, 0.12, 0.03 * k, 1.2, 'bandpass', 0.1); }
      else if (w === 'heave') { au._voice(V.f * rnd(0.8, 0.95), 0.5, 0.05 * k * a, { formant: 430, q: 3, slide: 1.15, vib: 50, vibHz: 11, attack: 0.05 }); for (let i = 0; i < 5; i++) au._burst(2100 + Math.random() * 900, 0.016, 0.1 * L * a, 4, 'bandpass', 0.05 + i * rnd(0.05, 0.11)); }
      else if (w === 'call') au._voice(V.f * rnd(1.7, 2.0), 0.55, 0.08 * k * a, { formant: 1050, q: 4, slide: 0.8, vib: 40, vibHz: 7, attack: 0.05 });
      else if (w === 'jerk') { au._voice(V.f * rnd(1.1, 1.5), 0.1, 0.055 * k * a, { formant: 700, q: 3, slide: 0.7, attack: 0.01 }); au._burst(2300, 0.02, 0.1 * L * a, 3, 'bandpass'); }
      else if (w === 'beat') { au._voice(V.f * 0.75, 0.12, 0.05 * k * a, { formant: 420, q: 3, slide: 0.8, attack: 0.01 }); au._burst(2700, 0.018, 0.16 * L * a, 3, 'bandpass', 0.02); au._burst(420, 0.05, 0.16 * L * a, 1, 'lowpass'); }
    }
    // teeth
    if (el && (el.t > 0.35 || el.d > 0.5) && d < 7 && Math.random() < dt * 5) for (let i = 0; i < 4; i++) au._burst(3300 + Math.random() * 500, 0.007, 0.05 * k, 5, 'bandpass', i * 0.085);
  }

  dispose() {
    const g = this.st.vis && this.st.vis.grp;
    for (const p of this.pts) p.removeFromParent();
    for (const s of this.glows) s.removeFromParent();
    this.pool.removeFromParent(); void g;
    this.geo.dispose(); this.poolG.dispose(); this.poolM.dispose();
    for (const m of this.mats.concat(this.glowM)) m.dispose();
    if (this.bones) { this.bones.dispose(); this.bones = null; }
    if (this.tufts) { this.tufts.dispose(); this.tufts = null; }
  }
}

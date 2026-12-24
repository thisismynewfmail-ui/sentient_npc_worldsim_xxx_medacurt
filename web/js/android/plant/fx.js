// Fire, metal that runs, sparks, steam and the light in dirty air: everything in a plant that is not a solid thing.  Each is one draw, moved by
// its shader, so a hall can be full of it.  Shared by the great machines (plant/) and the small ones (forge.js).
//
//   bath(r)            a round of metal seen from above: crust and what is under the crust;  .set(k) how hot
//   stream()           metal falling from one point to another: .run(a, b, t, on, off) - it takes time to get there and time to stop
//   sparks(n)          a fountain that is kept up while it is on: .at(p), .k 0..1
//   steam(n, hex)      a jet of it: .at(p, dir), .k
//   embers(box, n)     what drifts about in the air of the hall
//   cone(h, r0, r1)    a lamp's light in the haze;  halo(r)  a glow round something hot
import * as THREE from 'three';

const NOISE = /* glsl */`
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0.0, w = 0.5; for (int i = 0; i < 4; i++) { a += vn(p) * w; p = p * 2.03 + 17.1; w *= 0.5; } return a; }
vec3 hotc(float k) { vec3 c = mix(vec3(0.05, 0.012, 0.006), vec3(0.62, 0.07, 0.012), smoothstep(0.0, 0.32, k)); c = mix(c, vec3(1.0, 0.38, 0.05), smoothstep(0.26, 0.6, k)); return mix(c, vec3(1.0, 0.9, 0.58), smoothstep(0.62, 1.0, k)); }`;
export const TIME = { value: 0 };

export function bathMat(o = {}) {
  const u = { uTime: TIME, uHot: { value: o.hot ?? 0.7 }, uScale: { value: o.scale ?? 1.4 }, uFlow: { value: new THREE.Vector2(...(o.flow || [0.05, 0.03])) }, uSwirl: { value: o.swirl ?? 0 } };
  const m = new THREE.ShaderMaterial({ uniforms: u, side: THREE.DoubleSide, vertexShader: 'varying vec3 vP; void main() { vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec3 vP; uniform float uTime, uHot, uScale, uSwirl; uniform vec2 uFlow; ${NOISE}
void main() { vec2 q = vP.xz; float a = uSwirl * uTime * 0.4 * (1.0 - smoothstep(0.0, 2.6, length(q))); q = mat2(cos(a), -sin(a), sin(a), cos(a)) * q; vec2 p = q * uScale; p = floor(p * 18.0) / 18.0; float n = fbm(p + uFlow * uTime), v = fbm(p * 2.2 - uFlow * uTime * 1.7 + n * 1.6); float crack = 1.0 - smoothstep(0.0, 0.16, abs(v - 0.47)); float k = clamp(uHot * (0.42 + 0.5 * n + 0.62 * crack) - (1.0 - uHot) * 0.35, 0.0, 1.0); gl_FragColor = vec4(hotc(k) * (0.92 + 0.2 * uHot), 1.0);
#include <colorspace_fragment>
}` });
  m.userData = u; return m;
}
export function bath(r, o = {}) { const g = new THREE.CircleGeometry(r, o.seg || 26); g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, bathMat(o)); m.set = (k) => { m.material.userData.uHot.value = k; }; m.free = () => { g.dispose(); m.material.dispose(); }; return m; }

// ------------------------------------------------------------------------------------------------- metal falling
export function stream(o = {}) {
  const rings = 26, seg = 9, g = new THREE.CylinderGeometry(1, 1, 1, seg, rings, true); g.translate(0, 0.5, 0);
  const u = { uTime: TIME, uA: { value: new THREE.Vector3() }, uB: { value: new THREE.Vector3(0, -1, 0) }, uR: { value: o.r ?? 0.16 }, uFrom: { value: 0 }, uTo: { value: 0 }, uV: { value: new THREE.Vector3() }, uHot: { value: 1 } };
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, side: THREE.DoubleSide,
    vertexShader: `uniform vec3 uA, uB, uV; uniform float uR, uFrom, uTo, uTime; varying float vT, vN, vOut; varying vec2 vQ;
void main() { float t = mix(uFrom, uTo, position.y); vT = t; vec3 d = uB - uA; vec3 c = uA + uV * t * (1.0 - t) + vec3(d.x * t, d.y * (0.35 * t + 0.65 * t * t), d.z * t);
  float r = uR * (1.15 - 0.5 * t) * (0.86 + 0.2 * sin(t * 23.0 - uTime * 17.0) + 0.12 * sin(position.x * 5.0 + t * 41.0 - uTime * 29.0)) * smoothstep(0.0, 0.05, position.y + 0.02) * (0.5 + 0.5 * smoothstep(1.0, 0.94, position.y));
  c += vec3(sin(uTime * 11.0 + t * 9.0), 0.0, cos(uTime * 13.0 + t * 8.0)) * uR * 0.18 * t; vQ = vec2(atan(position.x, position.z), t); vec4 wp = modelMatrix * vec4(c + vec3(position.x, 0.0, position.z) * r, 1.0); vec3 n = normalize(vec3(position.x, 0.0, position.z)); vN = abs(dot(n, normalize(cameraPosition - wp.xyz))); vOut = uTo - uFrom; gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `varying float vT, vN, vOut; varying vec2 vQ; uniform float uTime, uHot; ${NOISE}
void main() { if (vOut < 0.004) discard; float n = fbm(vec2(vQ.x * 1.7, vQ.y * 6.0 - uTime * 3.4)); float k = clamp((0.52 + 0.55 * vN + 0.4 * (n - 0.5)) * uHot, 0.0, 1.0); gl_FragColor = vec4(hotc(k) * 1.1, 1.0);
#include <colorspace_fragment>
}` })); m.frustumCulled = false; m.visible = false; m.userData.u = u;
  // t: seconds since it was let go;  on, off: when it began and when it was stopped (Infinity while it runs);  fall: how long it takes to get there
  m.run = (a, b, t, off, fall = 0.55, v = null) => { u.uA.value.copy(a); u.uB.value.copy(b); if (v) u.uV.value.copy(v); u.uTo.value = Math.min(1, t / fall); u.uFrom.value = off < t ? Math.min(1, (t - off) / fall) : 0; m.visible = t > 0 && u.uFrom.value < 0.999; return m.visible && u.uTo.value >= 1; };
  m.free = () => { g.dispose(); m.material.dispose(); }; return m;
}

// ------------------------------------------------------------------------------------------------- points: sparks, steam, embers
function points(n, vs, fs, uniforms, o = {}) {
  const g = new THREE.BufferGeometry(), s = new Float32Array(n * 4), p = new Float32Array(n * 3); for (let i = 0; i < n * 4; i++) s[i] = Math.random(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('seed', new THREE.BufferAttribute(s, 4));
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: { uTime: TIME, uPx: { value: 700 }, ...uniforms }, vertexShader: 'attribute vec4 seed; uniform float uTime, uPx; ' + vs, fragmentShader: fs, transparent: true, depthWrite: false, blending: o.add ? THREE.AdditiveBlending : THREE.NormalBlending })); m.frustumCulled = false; m.renderOrder = o.order || 5; m.free = () => { g.dispose(); m.material.dispose(); }; return m;
}
export function sparks(n = 60, o = {}) {
  const u = { uK: { value: 0 }, uP: { value: new THREE.Vector3() }, uD: { value: new THREE.Vector3(0, 1, 0) }, uSpread: { value: o.spread ?? 1.6 }, uSpeed: { value: o.speed ?? 3.2 }, uLife: { value: o.life ?? 0.7 }, uCol: { value: new THREE.Color(o.color ?? 0xffb054) }, uSize: { value: o.size ?? 0.045 }, uFloor: { value: -1e4 }, uT0: { value: 0 } };
  const m = points(n, `uniform vec3 uP, uD; uniform float uK, uSpread, uSpeed, uLife, uSize, uFloor; varying float vA;
void main() { float life = uLife * (0.5 + seed.x * 0.9), t = fract(uTime / life + seed.y) * life, on = step(seed.z, uK); vec3 v = uD * uSpeed * (0.5 + seed.w * 0.8) + (vec3(fract(seed.x * 17.3 + floor(uTime / life + seed.y) * 0.37), fract(seed.y * 23.1 + floor(uTime / life + seed.y) * 0.53), fract(seed.z * 31.7 + floor(uTime / life + seed.y) * 0.71)) - 0.5) * 2.0 * uSpread;
  vec3 p = uP + v * t + vec3(0.0, -4.9, 0.0) * t * t; if (p.y < uFloor) p.y = uFloor + 0.02; vA = on * (1.0 - t / life); vec4 q = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * q; gl_PointSize = on * max(1.0, uSize * uPx / max(0.2, -q.z)) * (0.6 + 0.4 * vA); }`,
    'uniform vec3 uCol; varying float vA; void main() { if (vA <= 0.01) discard; vec2 c = abs(gl_PointCoord - 0.5); if (max(c.x, c.y) > 0.5) discard; gl_FragColor = vec4(mix(uCol, vec3(1.0, 0.95, 0.8), vA * vA), min(1.0, vA * 1.6));\n#include <colorspace_fragment>\n}', u, { add: true });
  Object.defineProperty(m, 'k', { get: () => u.uK.value, set: (v) => { u.uK.value = v; m.visible = v > 0.01; } }); m.visible = false; m.at = (p, d) => { u.uP.value.copy(p); if (d) u.uD.value.copy(d); return m; }; m.u = u; return m;
}
export function steam(n = 22, hex = 0xcfc6ba, o = {}) {
  const u = { uK: { value: 0 }, uP: { value: new THREE.Vector3() }, uD: { value: new THREE.Vector3(0, 1, 0) }, uSpeed: { value: o.speed ?? 1.1 }, uLife: { value: o.life ?? 1.9 }, uCol: { value: new THREE.Color(hex) }, uSize: { value: o.size ?? 0.34 }, uSpread: { value: o.spread ?? 0.28 }, uRise: { value: o.rise ?? 0.5 }, uLit: { value: 1 }, uMax: { value: o.alpha ?? 0.42 } };
  const m = points(n, `uniform vec3 uP, uD; uniform float uK, uSpeed, uLife, uSize, uSpread, uRise; varying float vA, vR;
void main() { float t = fract(uTime / uLife + seed.y), on = step(seed.z, uK), a = t * uLife; vec3 p = uP + uD * uSpeed * a * (1.0 - 0.36 * t) + (seed.xyw - 0.5) * 2.0 * uSpread * (0.2 + a) + vec3(0.0, uRise * a * a * 0.4, 0.0); vA = on * smoothstep(0.0, 0.12, t) * (1.0 - t) * (1.0 - t); vR = seed.x * 6.28 + a * (seed.w - 0.5) * 1.4; vec4 q = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * q; gl_PointSize = min(220.0, on * uSize * (0.35 + 1.9 * t) * uPx / max(0.3, -q.z)); }`,
    `uniform vec3 uCol; uniform float uLit, uMax; varying float vA, vR; ${NOISE}
void main() { if (vA < 0.005) discard; vec2 c = gl_PointCoord - 0.5; c = mat2(cos(vR), -sin(vR), sin(vR), cos(vR)) * c; vec2 g = floor(c * 12.0 + 0.5) / 12.0; float r = length(g) * 2.0, a = smoothstep(1.0, 0.25, r + 0.55 * (vn(g * 5.0 + vR) - 0.5)); if (a < 0.02) discard; gl_FragColor = vec4(uCol * uLit * (0.8 + 0.3 * vn(g * 7.0 + 3.0)), a * vA * uMax * 2.2);
#include <colorspace_fragment>
}`, u, { order: 6 });
  Object.defineProperty(m, 'k', { get: () => u.uK.value, set: (v) => { u.uK.value = v; m.visible = v > 0.01; } }); m.visible = false; m.at = (p, d) => { u.uP.value.copy(p); if (d) u.uD.value.copy(d); return m; }; m.u = u; return m;
}
export function embers(a, b, n = 150) {
  const u = { uA: { value: new THREE.Vector3(...a) }, uB: { value: new THREE.Vector3(...b) }, uK: { value: 1 } };
  const m = points(n, `uniform vec3 uA, uB; uniform float uK; varying float vA;
void main() { float t = fract(uTime * (0.025 + seed.x * 0.05) + seed.y); vec3 p = mix(uA, uB, vec3(seed.x, t, seed.z)); p.x += sin(uTime * (0.3 + seed.w) + seed.y * 40.0) * 0.8; p.z += cos(uTime * (0.24 + seed.x * 0.5) + seed.z * 40.0) * 0.8; vA = uK * smoothstep(0.0, 0.1, t) * smoothstep(1.0, 0.6, t) * (0.45 + 0.55 * sin(uTime * (2.0 + seed.w * 5.0) + seed.x * 30.0)); vec4 q = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * q; gl_PointSize = max(1.0, 0.026 * uPx / max(0.3, -q.z)); }`,
    'varying float vA; void main() { if (vA < 0.03) discard; gl_FragColor = vec4(1.0, 0.5, 0.16, vA);\n#include <colorspace_fragment>\n}', u, { add: true, order: 4 }); m.u = u; return m;
}

// ------------------------------------------------------------------------------------------------- light in the air
let coneTex = null;
export function cone(h, r0, r1, hex = 0xffa850, k = 0.2) {
  const g = new THREE.CylinderGeometry(r0, r1, h, 20, 1, true); g.translate(0, -h / 2, 0); const u = { uCol: { value: new THREE.Color(hex) }, uK: { value: k }, uH: { value: h }, uTime: TIME };
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying float vY; varying float vE; varying vec3 vP; void main() { vY = -position.y; vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vec3 n = normalize(mat3(modelMatrix) * normal); vE = abs(dot(n, normalize(cameraPosition - w.xyz))); gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `varying float vY, vE; varying vec3 vP; uniform vec3 uCol; uniform float uK, uH, uTime; ${NOISE} void main() { float t = vY / uH, a = uK * pow(1.0 - t, 1.5) * vE * vE * (0.7 + 0.6 * vn(vP.xz * 0.9 + vec2(vP.y * 0.5 - uTime * 0.12, uTime * 0.07))); gl_FragColor = vec4(uCol * a, a);\n}` })); m.renderOrder = 7; m.u = u; m.free = () => { g.dispose(); m.material.dispose(); }; return m;
}
export function halo(r, hex = 0xff7a20, k = 0.5) {
  if (!coneTex) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); coneTex = new THREE.CanvasTexture(c); }
  // (turned to the eye; and set forward of what it goes round, or the floor under it would cut it in two)
  const g = new THREE.PlaneGeometry(2, 2), u = { uMap: { value: coneTex }, uCol: { value: new THREE.Color(hex) }, uK: { value: k }, uR: { value: r } };
  const s = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'uniform float uR; varying vec2 vQ; void main() { vQ = uv; vec4 c = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0); c.xy += position.xy * uR; gl_Position = projectionMatrix * c; vec4 n = projectionMatrix * vec4(c.xy, min(c.z + uR * 0.9, -0.12), 1.0); gl_Position.z = n.z / n.w * gl_Position.w; }', fragmentShader: 'uniform sampler2D uMap; uniform vec3 uCol; uniform float uK; varying vec2 vQ; void main() { gl_FragColor = vec4(uCol, texture2D(uMap, vQ).a * uK);\n#include <colorspace_fragment>\n}' }));
  s.frustumCulled = false; s.renderOrder = 7; s.set = (v) => { u.uK.value = v; s.visible = v > 0.01; }; s.free = () => { g.dispose(); s.material.dispose(); }; return s;
}

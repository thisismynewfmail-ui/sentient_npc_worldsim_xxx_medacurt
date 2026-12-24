// Fire, metal that runs, sparks, steam and the light in dirty air: everything in a plant that is not a solid thing.  Each is one draw, moved by
// its shader, so a hall can be full of it.  Shared by the great machines (plant/) and the small ones (forge.js).
//
//   bath(r)            a round of metal seen from above: crust and what is under the crust;  .set(k) how hot
//   stream()           metal falling from one point to another: .run(a, b, t, on, off) - it takes time to get there and time to stop
//   sparks(n)          a fountain that is kept up while it is on: .at(p), .k 0..1
//   steam(n, hex)      a jet of it: .at(p, dir), .k
//   flame(n, o)        fire on something: .at(p), .k 0..1, .wind(v)      embers(box, n)     what drifts about in the air of the hall
//   cone(h, r0, r1)    a lamp's light in the haze;  halo(r)  a glow round something hot
//   beams(L, k, col)   the cones of many lamps in one draw, glares(L, k, col) what one sees of them oneself;  shafts(L, floor)  the sun through a roof: .set(dir, colour, k)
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
// o: {r: how wide its foot is, h: how high it stands, size: of a tongue of it, life}
export function flame(n = 40, o = {}) {
  const u = { uK: { value: 0 }, uP: { value: new THREE.Vector3() }, uW: { value: new THREE.Vector3() }, uR: { value: o.r ?? 0.4 }, uH: { value: o.h ?? 1.2 }, uLife: { value: o.life ?? 0.75 }, uSize: { value: o.size ?? 0.42 } };
  const m = points(n, `uniform vec3 uP, uW; uniform float uK, uR, uH, uLife, uSize; varying float vT, vR, vA;
void main() { float L = uLife * (0.55 + seed.x * 0.75), q0 = uTime / L + seed.y, t = fract(q0), c = floor(q0), on = step(seed.z, uK), a = fract(seed.x * 13.7 + c * 0.377) * 6.2832, r = sqrt(fract(seed.y * 19.3 + c * 0.613)) * uR;
  vec3 p = uP + vec3(sin(a), 0.0, cos(a)) * r * (1.0 - 0.75 * t); p.y += uH * t * (0.5 + 0.7 * seed.w); float s = 0.13 * uH * t; p.x += sin(uTime * (3.0 + seed.w * 3.0) + p.y * 2.6 + seed.x * 9.0) * s; p.z += cos(uTime * (2.6 + seed.x * 3.0) + p.y * 2.9 + seed.w * 9.0) * s; p += uW * t * t;
  vT = t; vR = seed.x * 6.28 + t * (seed.w - 0.5) * 3.0; vA = on * smoothstep(0.0, 0.07, t) * (1.0 - t * t); vec4 q = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * q; gl_PointSize = min(260.0, on * uSize * (0.75 + 1.0 * t * (1.1 - t)) * uPx / max(0.3, -q.z)); }`,
    `varying float vT, vR, vA; uniform float uTime; ${NOISE}
void main() { if (vA < 0.01) discard; vec2 c = gl_PointCoord - 0.5; c = mat2(cos(vR), -sin(vR), sin(vR), cos(vR)) * c; vec2 g = floor(c * 11.0 + 0.5) / 11.0; float r = length(g) * 2.0, b = r + 0.7 * (vn(g * 4.0 + vR * 3.0 + vec2(0.0, uTime * 1.7)) - 0.5) + 0.35 * vT; if (b > 0.9) discard; float k = clamp(1.02 - 0.7 * vT - 0.55 * b, 0.0, 1.0); gl_FragColor = vec4(hotc(0.3 + 0.7 * k), vA * (0.3 + 0.5 * k));
#include <colorspace_fragment>
}`, u, { add: true, order: 6 });
  Object.defineProperty(m, 'k', { get: () => u.uK.value, set: (v) => { u.uK.value = v; m.visible = v > 0.01; } }); m.visible = false; m.at = (p) => { u.uP.value.copy(p); return m; }; m.wind = (x, y, z) => { u.uW.value.set(x, y, z); return m; }; m.u = u; return m;
}
export function embers(a, b, n = 150) {
  const u = { uA: { value: new THREE.Vector3(...a) }, uB: { value: new THREE.Vector3(...b) }, uK: { value: 1 } };
  const m = points(n, `uniform vec3 uA, uB; uniform float uK; varying float vA;
void main() { float t = fract(uTime * (0.025 + seed.x * 0.05) + seed.y); vec3 p = mix(uA, uB, vec3(seed.x, t, seed.z)); p.x += sin(uTime * (0.3 + seed.w) + seed.y * 40.0) * 0.8; p.z += cos(uTime * (0.24 + seed.x * 0.5) + seed.z * 40.0) * 0.8; vA = uK * smoothstep(0.0, 0.1, t) * smoothstep(1.0, 0.6, t) * (0.45 + 0.55 * sin(uTime * (2.0 + seed.w * 5.0) + seed.x * 30.0)); vec4 q = viewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * q; gl_PointSize = max(1.0, 0.026 * uPx / max(0.3, -q.z)); }`,
    'varying float vA; void main() { if (vA < 0.03) discard; gl_FragColor = vec4(1.0, 0.5, 0.16, vA);\n#include <colorspace_fragment>\n}', u, { add: true, order: 4 }); m.u = u; return m;
}

// ------------------------------------------------------------------------------------------------- light in the air
let coneTex = null;
const round = () => { if (!coneTex) { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.5)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); coneTex = new THREE.CanvasTexture(c); } return coneTex; };
// L: [{p, h, r0, r1, k}];  k: how bright each of them is just now (an array that is changed where it stands), 32 at the most
export function beams(L, k, col) {
  const seg = 22, P = [], N = [], A = [], I = []; L.forEach((q, i) => { const o = P.length / 3; for (let j = 0; j <= seg; j++) { const a = j / seg * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); for (const [t, r] of [[0, q.r0], [1, q.r1]]) { P.push(q.p[0] + c * r, q.p[1] - q.h * t, q.p[2] + s * r); N.push(c, 0, s); A.push(t, i, q.k ?? 1); } } for (let j = 0; j < seg; j++) { const b = o + j * 2; I.push(b, b + 1, b + 2, b + 2, b + 1, b + 3); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aL', new THREE.Float32BufferAttribute(A, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { uL: { value: k }, uCol: { value: col }, uTime: TIME }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute vec3 aL; uniform float uL[' + k.length + ']; varying float vT, vK, vE; varying vec3 vP; void main() { vT = aL.x; vK = uL[int(aL.y + 0.5)] * aL.z; vP = position; vE = abs(dot(normal, normalize(cameraPosition - position))); gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying float vT, vK, vE; varying vec3 vP; uniform vec3 uCol; uniform float uTime; ${NOISE} void main() { if (vK < 0.01) discard; float a = 0.34 * vK * (0.16 + 0.84 * pow(1.0 - vT, 1.7)) * smoothstep(1.0, 0.86, vT) * vE * vE * (0.5 + 0.9 * vn(vP.xz * 0.8 + vec2(vP.y * 0.45 - uTime * 0.14, uTime * 0.06))); gl_FragColor = vec4(uCol * a, a);\n}` }));
  m.frustumCulled = false; m.renderOrder = 7; m.free = () => { g.dispose(); m.material.dispose(); }; return m;
}
export function glares(L, k, col) {
  const P = [], C = [], A = [], I = []; L.forEach((q, i) => { const o = i * 4; for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(...q.p); C.push(x, y); A.push(q.r, i); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 2)); g.setAttribute('aL', new THREE.Float32BufferAttribute(A, 2)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { uL: { value: k }, uCol: { value: col }, uMap: { value: round() } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    // (seen from below: from above there is the back of the lamp.  Set a little forward, or its own dish would cut it in two)
    vertexShader: 'attribute vec2 aC, aL; uniform float uL[' + k.length + ']; varying vec2 vQ; varying float vK; void main() { vec3 e = normalize(cameraPosition - position); vK = uL[int(aL.y + 0.5)] * smoothstep(0.42, -0.1, e.y); vQ = aC; vec4 c = viewMatrix * vec4(position, 1.0); c.xy += aC * aL.x; gl_Position = projectionMatrix * c; vec4 n = projectionMatrix * vec4(c.xy, min(c.z + 0.6, -0.12), 1.0); gl_Position.z = n.z / n.w * gl_Position.w; }',
    fragmentShader: 'varying vec2 vQ; varying float vK; uniform sampler2D uMap; uniform vec3 uCol; void main() { if (vK < 0.01) discard; float r = length(vQ), a = texture2D(uMap, vQ * 0.5 + 0.5).a; gl_FragColor = vec4(mix(uCol, vec3(1.0, 0.95, 0.84), smoothstep(0.22, 0.04, r)) * a * vK * (0.55 + 1.2 * smoothstep(0.2, 0.0, r)), a * vK);\n}' }));
  m.frustumCulled = false; m.renderOrder = 8; m.free = () => { g.dispose(); m.material.dispose(); }; return m;
}
// L: [[a, b, k]], a and b where the glass begins and ends;  floor: how far down it goes
export function shafts(L, floor) {
  const P = [], A = [], I = []; L.forEach(([a, b, k], i) => { const o = i * 4; for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { P.push(...(u ? b : a)); A.push(u, v, k, i * 7.3); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aL', new THREE.Float32BufferAttribute(A, 4)); g.setIndex(I); const u = { uD: { value: new THREE.Vector3(0, -1, 0) }, uCol: { value: new THREE.Color(1, 0.8, 0.5) }, uK: { value: 0 }, uF: { value: floor }, uTime: TIME };
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute vec4 aL; uniform vec3 uD; uniform float uF; varying vec4 vL; varying vec3 vP; void main() { vL = aL; vec3 p = position + uD * ((position.y - uF) / max(0.2, -uD.y)) * aL.y; vP = p; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0); }',
    fragmentShader: `varying vec4 vL; varying vec3 vP; uniform vec3 uCol; uniform float uK, uTime; ${NOISE} void main() { float e = smoothstep(0.0, 0.16, vL.x) * smoothstep(1.0, 0.84, vL.x), d = 0.45 + 0.9 * vn(vec2(vL.x * 9.0 + vL.w, vL.w)), s = 0.6 + 0.8 * vn(vP.xz * 0.7 + vec2(vP.y * 0.6 + uTime * 0.1, -uTime * 0.07)); float a = uK * vL.z * e * d * s * pow(1.0 - vL.y, 0.8) * smoothstep(0.0, 0.05, vL.y); gl_FragColor = vec4(uCol * a, a);\n}` }));
  m.frustumCulled = false; m.renderOrder = 7; m.visible = false; m.set = (sun, col, k) => { u.uD.value.set(-sun.x, Math.min(-0.62, -sun.y), -sun.z).normalize(); u.uCol.value.set(col).multiplyScalar(1.3); u.uCol.value.r += 0.12; u.uK.value = k; m.visible = k > 0.008; }; m.free = () => { g.dispose(); m.material.dispose(); }; return m;
}
export function cone(h, r0, r1, hex = 0xffa850, k = 0.2) {
  const g = new THREE.CylinderGeometry(r0, r1, h, 20, 1, true); g.translate(0, -h / 2, 0); const u = { uCol: { value: new THREE.Color(hex) }, uK: { value: k }, uH: { value: h }, uTime: TIME };
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying float vY; varying float vE; varying vec3 vP; void main() { vY = -position.y; vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vec3 n = normalize(mat3(modelMatrix) * normal); vE = abs(dot(n, normalize(cameraPosition - w.xyz))); gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `varying float vY, vE; varying vec3 vP; uniform vec3 uCol; uniform float uK, uH, uTime; ${NOISE} void main() { float t = vY / uH, a = uK * pow(1.0 - t, 1.5) * vE * vE * (0.7 + 0.6 * vn(vP.xz * 0.9 + vec2(vP.y * 0.5 - uTime * 0.12, uTime * 0.07))); gl_FragColor = vec4(uCol * a, a);\n}` })); m.renderOrder = 7; m.u = u; m.free = () => { g.dispose(); m.material.dispose(); }; return m;
}
export function halo(r, hex = 0xff7a20, k = 0.5) {
  // (turned to the eye; and set forward of what it goes round, or the floor under it would cut it in two)
  const g = new THREE.PlaneGeometry(2, 2), u = { uMap: { value: round() }, uCol: { value: new THREE.Color(hex) }, uK: { value: k }, uR: { value: r } };
  const s = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'uniform float uR; varying vec2 vQ; void main() { vQ = uv; vec4 c = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0); c.xy += position.xy * uR; gl_Position = projectionMatrix * c; vec4 n = projectionMatrix * vec4(c.xy, min(c.z + uR * 0.9, -0.12), 1.0); gl_Position.z = n.z / n.w * gl_Position.w; }', fragmentShader: 'uniform sampler2D uMap; uniform vec3 uCol; uniform float uK; varying vec2 vQ; void main() { gl_FragColor = vec4(uCol, texture2D(uMap, vQ).a * uK);\n#include <colorspace_fragment>\n}' }));
  s.frustumCulled = false; s.renderOrder = 7; s.set = (v) => { u.uK.value = v; s.visible = v > 0.01; }; s.free = () => { g.dispose(); s.material.dispose(); }; return s;
}

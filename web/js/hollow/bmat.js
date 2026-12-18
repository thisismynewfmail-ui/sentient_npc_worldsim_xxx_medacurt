// The Hollow devices' shaders, materials and canvas pictures (CLIENT 2 and 12.1 C0a). One set of materials serves every
// device: GLSL3 ShaderMaterials lit as the terrain's blocks are (the sky's light with the sun, and the hive's green lumen
// nodes, failing with its power), fogged and hazed like it, and cut by the F6 cutaway per fragment. A material's
// per-device values (the light where the device stands, its glow, the face to leave open...) are written just before each
// draw by APPLY from the mesh's userData.dv, the material's own defaults (userData.per) standing for whatever a device
// leaves out. devices.js makes the shared uniforms (makeUniforms) and writes them every frame, and makes the pictures
// (deviceTextures) and the materials (makeMaterials) once.
import * as THREE from 'three';
import { TAU, HIVE_GLOW } from './anchors.js';
import { rawCol, hexCol, seeded } from './biomech.js';

// ------------------------------------------------------------------------------------------------- shaders
export const GL_COMMON = /* glsl */`
uniform float uTime, uDaylight, uMinLight, uFogNear, uFogFar, uHaze, uCut;
uniform vec3 uAmbColor, uSunColor, uSunDir, uFogColor;
float cHash(vec2 p) {
  uint h = uint(int(p.x)) * 374761393u + uint(int(p.y)) * 668265263u;
  h = (h ^ (h >> 13u)) * 1274126177u;
  h ^= h >> 16u;
  return float(h & 0xffffffu) / 16777216.0;
}
float cNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(cHash(i), cHash(i + vec2(1.0, 0.0)), u.x), mix(cHash(i + vec2(0.0, 1.0)), cHash(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fogAmt(float d) { return max((1.0 - exp(-d * uHaze)) * 0.88, smoothstep(uFogNear, uFogFar, d)); }
// the light on a surface, as the terrain's blocks are lit: the sky's (with the sun) and the lamps' - which in a hive are its
// green lumen nodes, failing with its power (ll: sky 0..1, block light 0..1, power 0..1)
vec3 worldLight(vec3 N, vec3 ll) {
  float skyF = pow(ll.x, 1.7), blkF = pow(ll.y, 1.5);
  float ndl = max(0.0, dot(N, uSunDir));
  vec3 outdoor = uAmbColor * (0.7 + 0.3 * N.y) + uSunColor * ndl;
  vec3 hive = vec3(0.62, 0.95, 0.72) * (0.45 + 0.55 * ll.z);
  vec3 light = outdoor * skyF * uDaylight + hive * blkF * (1.0 - 0.45 * skyF * uDaylight);
  light += vec3(uMinLight) * (0.35 + 0.65 * ll.x);
  float direct = clamp(skyF * uDaylight * 1.2, 0.0, 1.0);
  return light * mix(0.78 + 0.22 * N.y, 1.0, direct * 0.85);
}`;
export const VERT = /* glsl */`
out vec3 vWorld;
out vec3 vN;
out vec2 vUv;
out vec3 vObj;
out vec3 vCol;
void main() {
  vec4 p = vec4(position, 1.0);
  vec3 n = normal;
  vObj = position;
#ifdef USE_INSTANCING
  p = instanceMatrix * p;
  n = mat3(instanceMatrix) * n;
#endif
#ifdef USE_INSTANCING_COLOR
  vCol = instanceColor;
#else
  vCol = vec3(1.0);
#endif
  vec4 w = modelMatrix * p;
  vWorld = w.xyz;
  vN = normalize(mat3(modelMatrix) * n);
  vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
export const FRAG_IN = /* glsl */`
precision highp float;
in vec3 vWorld;
in vec3 vN;
in vec2 vUv;
in vec3 vObj;
in vec3 vCol;
out vec4 fragColor;
${GL_COMMON}`;
// surfaces lit like the world: chitin (glossy black plates, a dim seam of light in each groove), bone, flesh, black metal,
// wet sinew (twisted strands), a throat (rings closing inward), amber resin
export const LIT_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uBase, uLL, uGlowC;
uniform float uPat, uRib, uGloss, uGlowI;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  vec3 base = uBase * vCol;
  float n = cNoise(vWorld.xz * 9.0 + vWorld.y * 7.0) * 0.6 + cNoise(vec2(vWorld.z, vWorld.y) * 23.0 + 1.3) * 0.4;
  float t = fract(vUv.y * uRib);
  float plate = smoothstep(0.0, 0.2, t) * smoothstep(1.0, 0.8, t);     // 1 on a rib, 0 in the groove between
  float sh = 1.0, seam = 0.0, gloss = uGloss;
  if (uPat < 0.5) {                                                  // chitin
    sh = 0.5 + 0.5 * plate;
    base *= 0.8 + 0.4 * n;
    seam = (1.0 - smoothstep(0.0, 0.05, min(t, 1.0 - t))) * smoothstep(0.42, 0.62, n);
    gloss *= 0.35 + 0.65 * plate;
  } else if (uPat < 1.5) {                                           // bone: fine ribs, pores, yellowing in the grooves
    sh = 0.72 + 0.28 * plate;
    base = mix(base * vec3(0.86, 0.8, 0.62), base, plate);
    base *= 1.0 - 0.35 * smoothstep(0.72, 0.8, cNoise(vWorld.xz * 61.0 + vWorld.y * 47.0));
    base *= 0.9 + 0.2 * n;
  } else if (uPat < 2.5) {                                           // flesh: raised veins, wet
    float v1 = 1.0 - abs(cNoise(vec2(vWorld.x + vWorld.z, vWorld.y) * 6.0) * 2.0 - 1.0);
    float v2 = 1.0 - abs(cNoise(vec2(vWorld.z - vWorld.x, vWorld.y) * 11.0 + 5.0) * 2.0 - 1.0);
    float vein = pow(max(v1, v2 * 0.9), 7.0);
    base = mix(base * (0.8 + 0.3 * n), base * vec3(1.5, 0.6, 0.75), vein);
    sh = 0.85 + 0.15 * vein;
  } else if (uPat < 3.5) {                                           // black metal: plates and scratches
    vec2 g = fract(vUv * 5.0);
    float edge = min(min(g.x, 1.0 - g.x), min(g.y, 1.0 - g.y));
    sh = 0.75 + 0.25 * smoothstep(0.0, 0.06, edge);
    base *= 0.85 + 0.3 * n;
    seam = (1.0 - smoothstep(0.0, 0.025, edge)) * 0.35 * smoothstep(0.5, 0.7, n);
  } else if (uPat < 4.5) {                                           // sinew: twisted glistening strands
    float s = fract(vUv.y * uRib + vUv.x * 5.0);
    float strand = smoothstep(0.0, 0.25, s) * smoothstep(1.0, 0.7, s);
    sh = 0.55 + 0.45 * strand;
    base *= 0.85 + 0.3 * n;
  } else if (uPat < 5.5) {                                           // a throat: rings closing inward, dark at its heart
    float r = length(vUv - 0.5) * 2.0;
    float ring = 0.5 + 0.5 * sin(r * 30.0 + uTime * 1.4);
    sh = (0.35 + 0.65 * ring) * smoothstep(0.0, 0.85, r);
  } else {                                                           // amber resin: ribbed, glowing a little of itself
    sh = 0.7 + 0.3 * plate;
    base *= 0.85 + 0.3 * n;
  }
  vec3 light = worldLight(N, uLL);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 34.0) * gloss;
  float rim = pow(1.0 - max(0.0, dot(N, V)), 3.0) * gloss * 0.3;
  vec3 col = base * sh * light + (spec + rim) * (light * 0.9 + vec3(0.03, 0.04, 0.035));
  if (uPat > 5.5) col += base * 0.16 * (0.5 + 0.5 * uLL.z);
  col += uGlowC * (seam * uGlowI + pow(1.0 - max(0.0, dot(N, V)), 4.0) * 0.1 * pow(uLL.y, 1.5) * (0.3 + 0.7 * uLL.z));
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// light that adds itself (additive): flat, or a soft disc on a quad (uSoft)
export const GLOW_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uColor;
uniform float uI, uSoft;
void main() {
  if (vWorld.y > uCut) discard;
  float k = uI;
  if (uSoft > 0.5) { float r = length(vUv - 0.5) * 2.0; k *= pow(clamp(1.0 - r, 0.0, 1.0), 1.7); }
  k *= 1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92;
  fragColor = vec4(uColor * vCol * k, 1.0);
}`;
// glass: lids, the bell, the vat - smoky, a fresnel sheen, a glint; mist drifting inside (world space: no seams)
export const GLASS_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uTint, uMistC;
uniform float uAlpha, uMist, uSide;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.5);
  vec3 light = worldLight(N, uLL);
  vec2 q = vec2(vWorld.x * 2.4 + vWorld.y * 1.3 + uTime * 0.12, vWorld.z * 2.4 - vWorld.y * 0.9 - uTime * 0.08);
  float n = cNoise(q) * 0.55 + cNoise(q * 2.2 + 4.1) * 0.45;
  float mist = uMist * smoothstep(0.28, 0.78, n);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 60.0);
  vec3 col = uTint * (0.3 + light * 0.8) + vec3(0.55, 0.72, 0.64) * fres * (0.1 + light * 0.6) + spec * (0.12 + light);
  col = mix(col, uMistC * (0.55 + 0.45 * light), clamp(mist, 0.0, 1.0));
  float a = clamp(uAlpha + fres * 0.38 + mist * 0.55 + spec * 0.4, 0.0, 0.97) * (uSide < 0.5 ? 0.6 : 1.0);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// a membrane: translucent, veined, lit from within (the chrysalis, the gland's skin, the throat sac, pods, the husk)
export const MEMB_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uTint, uVeinC, uInnerC;
uniform float uAlpha, uVein, uInner, uSide, uSeed;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.0);
  vec3 p = vObj * 3.0 + uSeed;
  float v1 = 1.0 - abs(cNoise(vec2(p.x + p.z, p.y) * 2.3) * 2.0 - 1.0);
  float v2 = 1.0 - abs(cNoise(vec2(p.z - p.x, p.y) * 4.1 + 7.0) * 2.0 - 1.0);
  float vein = pow(max(v1, v2 * 0.85), 9.0);
  float n = cNoise(vec2(p.x * 3.0 + p.y, p.z * 3.0 - p.y) + uSeed);
  vec3 light = worldLight(N, uLL);
  vec3 col = uTint * (light * 0.9 + 0.05) * (0.8 + 0.4 * n);
  col += uInnerC * uInner * (1.0 - fres * 0.75);
  col = mix(col, uVeinC * (0.35 + 0.65 * uVein) + uVeinC * light * 0.3, vein * 0.85);
  float a = clamp(uAlpha * (0.6 + 0.4 * fres) + vein * 0.2, 0.0, 0.98) * (uSide < 0.5 ? 0.7 : 1.0);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// the Lumen Gland's fluid: blood swirling, gold plasma separating upward (faster while it draws), glowing of itself
export const GLAND_FRAG = /* glsl */`${FRAG_IN}
uniform float uFlow, uI;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 p = normalize(vObj);
  float ang = atan(p.z, p.x);
  float sp = 0.22 + 0.8 * uFlow;
  float sw = cNoise(vec2(ang * 2.5 + uTime * sp + p.y * 2.0, p.y * 3.0 - uTime * 0.15)) * 0.6
           + cNoise(vec2(ang * 5.0 - uTime * sp * 1.3, p.y * 6.0 + 2.0)) * 0.4;
  float sep = smoothstep(-0.05, 0.45, p.y + (sw - 0.5) * 0.9);
  vec3 blood = vec3(0.4, 0.015, 0.04) * (0.5 + 1.0 * sw);
  vec3 gold = vec3(1.0, 0.8, 0.32) * (0.8 + 0.7 * sw);
  vec3 col = mix(blood, gold, sep * (0.3 + 0.7 * uFlow)) * uI;
  col *= 1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.9;
  fragColor = vec4(col, 0.72);
}`;
// amber resin round a cocoon's occupant: an opening for her face (uFace), mineral veins creeping with the growth
export const RESIN_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uHole, uVeinC;
uniform vec4 uFace;
uniform float uGrow, uSide, uSeed, uI;
void main() {
  if (vWorld.y > uCut) discard;
  float lip = 0.0;
  if (uFace.w > 0.5) {
    vec3 dd = (vWorld - uFace.xyz) / uHole;
    float e = dot(dd, dd);
    if (e < 1.0) discard;
    lip = 1.0 - smoothstep(1.0, 1.7, e);
  }
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.2);
  vec3 p = vObj * 2.6 + uSeed;
  float n = cNoise(vec2(p.x + p.z, p.y) * 3.0) * 0.6 + cNoise(vec2(p.z - p.x, p.y) * 7.0 + 3.0) * 0.4;
  float v = 1.0 - abs(cNoise(vec2(p.x * 1.7 + p.z, p.y * 1.3 - uTime * 0.02)) * 2.0 - 1.0);
  float vein = pow(v, 10.0) * smoothstep(0.0, 1.0, uGrow * 1.4 - (vObj.y - 0.1) * 0.35);
  vec3 light = worldLight(N, uLL);
  vec3 amber = vec3(0.86, 0.5, 0.13) * (0.7 + 0.45 * n);
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 50.0);
  vec3 col = amber * (light * 0.85 + 0.14 * uI) + spec * (0.1 + light * 0.8) + vec3(1.0, 0.75, 0.35) * fres * 0.12 * uI;
  col = mix(col, uVeinC * (0.5 + 0.5 * uI), vein * 0.8);
  col = mix(col, amber * 0.28 * (light + 0.1), lip * 0.7);
  float a = clamp(0.78 + fres * 0.2 + vein * 0.2 + lip * 0.2, 0.0, 0.98) * (uSide < 0.5 ? 0.75 : 1.0);
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, a);
}`;
// crystals and gems: flat facets, lit, glowing a little of themselves
export const CRYST_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uColor;
uniform float uI;
void main() {
  if (vWorld.y > uCut) discard;
  vec3 N = normalize(cross(dFdx(vWorld), dFdy(vWorld)));
  vec3 V = normalize(cameraPosition - vWorld);
  if (dot(N, V) < 0.0) N = -N;
  vec3 c = uColor * vCol;
  vec3 light = worldLight(N, uLL);
  float facet = 0.5 + 0.5 * abs(dot(N, normalize(vec3(0.45, 0.8, 0.3))));
  vec3 L = normalize(vec3(0.3, 1.0, 0.25));
  float spec = pow(max(0.0, dot(N, normalize(L + V))), 24.0);
  vec3 col = c * (0.15 + 0.85 * light) * facet + c * 0.45 * uI + spec * (0.2 + light) * 0.8;
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// a belt's tread: chitin slats carried the way the belt goes (uScroll), a dim chevron of light on every other slat
export const TREAD_FRAG = /* glsl */`${FRAG_IN}
uniform vec3 uLL, uGlowC;
uniform float uGlowI, uScroll;
void main() {
  if (vWorld.y > uCut) discard;
  float s = (vUv.y - uScroll) * 4.0;
  float f = fract(s);
  float slat = smoothstep(0.0, 0.1, f) * smoothstep(1.0, 0.8, f);
  float side = smoothstep(0.0, 0.08, vUv.x) * smoothstep(1.0, 0.92, vUv.x);
  float n = cNoise(vec2(vUv.x * 13.0, floor(s) * 3.7));
  vec3 base = mix(vec3(0.02, 0.024, 0.022), vec3(0.075, 0.09, 0.08) * (0.8 + 0.4 * n), slat) * mix(0.45, 1.0, side);
  vec3 light = worldLight(vec3(0.0, 1.0, 0.0), uLL);
  vec3 V = normalize(cameraPosition - vWorld);
  float spec = pow(max(0.0, dot(vec3(0.0, 1.0, 0.0), normalize(normalize(vec3(0.3, 1.0, 0.25)) + V))), 30.0) * slat;
  float cx = abs(vUv.x - 0.5);
  float ch = fract(vUv.y - uScroll);
  float chev = (1.0 - smoothstep(0.012, 0.03, abs(ch - 0.62 + cx * 0.9))) * (1.0 - smoothstep(0.17, 0.19, cx));
  vec3 col = base * light + spec * (light * 0.8 + 0.02) + uGlowC * chev * uGlowI;
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, 1.0);
}`;
// a drawing of light: memory panes (a cell of the picture atlas), the dais's glyph rings
export const TEX_FRAG = /* glsl */`${FRAG_IN}
uniform sampler2D uTex;
uniform vec4 uCell;
uniform vec3 uColor;
uniform float uI, uPane;
void main() {
  if (vWorld.y > uCut) discard;
  float a = texture(uTex, uCell.xy + vUv * uCell.zw).a;
  float edge = uPane * smoothstep(0.0, 0.12, vUv.x) * smoothstep(1.0, 0.88, vUv.x) * smoothstep(0.0, 0.12, vUv.y) * smoothstep(1.0, 0.88, vUv.y);
  float k = (a * 0.95 + 0.16 * edge) * uI * (1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92);
  fragColor = vec4(uColor * k, 1.0);
}`;
// soft points of light (the memory cloud, the vine's drops): colour and size per point
export const PTS_VERT = /* glsl */`
in vec3 color;
in float size;
uniform float uSize, uPx;
out vec3 vC;
out vec3 vWorld;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vWorld = w.xyz;
  vec4 mv = viewMatrix * w;
  vC = color;
  gl_PointSize = max(1.0, uSize * size * uPx / max(0.1, -mv.z));
  gl_Position = projectionMatrix * mv;
}`;
export const PTS_FRAG = /* glsl */`
precision highp float;
in vec3 vC;
in vec3 vWorld;
out vec4 fragColor;
uniform float uFogNear, uFogFar, uHaze, uCut, uI;
uniform vec3 uColor;
float fogAmt(float d) { return max((1.0 - exp(-d * uHaze)) * 0.88, smoothstep(uFogNear, uFogFar, d)); }
void main() {
  if (vWorld.y > uCut) discard;
  float r = length(gl_PointCoord - 0.5) * 2.0;
  float k = pow(clamp(1.0 - r, 0.0, 1.0), 1.5) * uI * (1.0 - fogAmt(length(vWorld - cameraPosition)) * 0.92);
  fragColor = vec4(uColor * vC * k, 1.0);
}`;

// Before each draw: the per-device values of a shared material (the light where it stands, the glow, the face to leave
// open...) from the mesh's `userData.dv`, the material's defaults for whatever it leaves out
export function APPLY(renderer, scene, camera, geometry, material) {
  const u = material.uniforms, per = material.userData && material.userData.per;
  if (!u || !per) return;
  const d = this.userData.dv;
  for (const k in per) { const t = u[k]; if (t) t.value = d && d[k] !== undefined ? d[k] : per[k]; }
  material.uniformsNeedUpdate = true;
}

// ------------------------------------------------------------------------------------------------- the materials
// the uniforms every device material shares (GL_COMMON's, and uPx for the size of points): devices.js writes them each
// frame from the terrain's own
export function makeUniforms() {
  return { uTime: { value: 0 }, uDaylight: { value: 1 }, uMinLight: { value: 0.05 }, uFogNear: { value: 60 }, uFogFar: { value: 110 },
    uHaze: { value: 0.002 }, uCut: { value: 9999 }, uAmbColor: { value: rawCol(0.5, 0.55, 0.62) }, uSunColor: { value: rawCol(0.6, 0.57, 0.52) },
    uSunDir: { value: new THREE.Vector3(0.3, 0.9, 0.2).normalize() }, uFogColor: { value: rawCol(0.6, 0.7, 0.8) }, uPx: { value: 500 } };
}

// a material of one of the shaders: the shared uniforms, the fixed ones (o.fixed) and the per-device ones with their
// defaults (per: APPLY writes each mesh's own over them before it is drawn)
export function shaderMaterial(U, frag, per, o = {}) {
  const uniforms = Object.assign({}, U, o.fixed || {});
  for (const k in per) uniforms[k] = { value: per[k] };
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: o.vert || VERT, fragmentShader: frag, uniforms,
    transparent: !!o.transparent, depthWrite: o.depthWrite !== undefined ? o.depthWrite : !o.transparent, blending: o.blending || THREE.NormalBlending,
    side: o.side !== undefined ? o.side : THREE.FrontSide });
  m.userData.per = per;
  return m;
}

// every device material by name (U: makeUniforms; tex: deviceTextures)
export function makeMaterials(U, tex) {
  const m = {};
  const mk = (frag, per, o = {}) => shaderMaterial(U, frag, per, o);
  const ll = () => new THREE.Vector3(1, 0, 1);
  const lit = (base, pat, rib, gloss, side = THREE.FrontSide) => mk(LIT_FRAG, { uLL: ll(), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0 },
    { fixed: { uBase: { value: rawCol(...base) }, uPat: { value: pat }, uRib: { value: rib }, uGloss: { value: gloss } }, side });
  m.chitin = lit([0.06, 0.07, 0.065], 0, 9, 1.0, THREE.DoubleSide);
  m.bone = lit([0.8, 0.76, 0.66], 1, 20, 0.15, THREE.DoubleSide);
  m.flesh = lit([0.38, 0.12, 0.17], 2, 6, 0.55, THREE.DoubleSide);
  m.metal = lit([0.085, 0.095, 0.1], 3, 4, 0.6);
  m.sinew = lit([0.27, 0.29, 0.25], 4, 7, 1.2, THREE.DoubleSide);
  m.throat = lit([0.32, 0.1, 0.13], 5, 1, 0.6);
  m.resin = lit([0.5, 0.3, 0.09], 6, 9, 0.7);
  const add = { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false };
  m.glow = mk(GLOW_FRAG, { uColor: hexCol(HIVE_GLOW), uI: 0 }, Object.assign({ fixed: { uSoft: { value: 0 } }, side: THREE.DoubleSide }, add));
  m.glowSoft = mk(GLOW_FRAG, { uColor: hexCol(HIVE_GLOW), uI: 0 }, Object.assign({ fixed: { uSoft: { value: 1 } }, side: THREE.DoubleSide }, add));
  const glassPer = () => ({ uLL: ll(), uTint: rawCol(0.05, 0.15, 0.1), uAlpha: 0.2, uMistC: rawCol(1, 0.6, 0.2), uMist: 0 });
  m.glassB = mk(GLASS_FRAG, glassPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.BackSide });
  m.glassF = mk(GLASS_FRAG, glassPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.FrontSide });
  const membPer = () => ({ uLL: ll(), uTint: rawCol(0.5, 0.5, 0.45), uAlpha: 0.6, uVeinC: rawCol(0.5, 0.1, 0.1), uVein: 0.5, uInnerC: rawCol(1, 1, 1), uInner: 0, uSeed: 0 });
  m.membB = mk(MEMB_FRAG, membPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.BackSide });
  m.membF = mk(MEMB_FRAG, membPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.FrontSide });
  m.gland = mk(GLAND_FRAG, { uFlow: 0, uI: 1 }, { transparent: true });
  const resinPer = () => ({ uLL: ll(), uFace: new THREE.Vector4(0, 0, 0, 0), uHole: new THREE.Vector3(0.12, 0.16, 0.12), uGrow: 0, uSeed: 0, uI: 1,
    uVeinC: rawCol(0.8, 1, 0.85) });
  m.resinB = mk(RESIN_FRAG, resinPer(), { fixed: { uSide: { value: 0 } }, transparent: true, side: THREE.BackSide });
  m.resinF = mk(RESIN_FRAG, resinPer(), { fixed: { uSide: { value: 1 } }, transparent: true, side: THREE.FrontSide });
  m.cryst = mk(CRYST_FRAG, { uLL: ll(), uColor: rawCol(1, 1, 1), uI: 0.6 });
  m.tread = mk(TREAD_FRAG, { uLL: ll(), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0, uScroll: 0 }, { side: THREE.FrontSide });
  m.tex = mk(TEX_FRAG, { uTex: tex.panes, uCell: new THREE.Vector4(0, 0, 1, 1), uColor: hexCol(HIVE_GLOW), uI: 0, uPane: 0 },
    Object.assign({ side: THREE.DoubleSide }, add));
  m.pts = mk(PTS_FRAG, { uColor: rawCol(1, 1, 1), uI: 0, uSize: 0.05 }, Object.assign({ vert: PTS_VERT }, add));
  return m;
}

// ------------------------------------------------------------------------------------------------- canvas pictures
const hasDoc = () => typeof document !== 'undefined' && !!document.createElement;
function canvasTex(w, h, draw) {
  if (!hasDoc()) return null;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext && c.getContext('2d');
  if (!g) return null;
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
// what a memory loom draws out of her, one 64-pixel cell each (white strokes: the material tints them)
// (its cells in the order of PANES, anchors.js)
function paneAtlas() {
  return canvasTex(512, 64, (g) => {
    g.strokeStyle = '#fff'; g.fillStyle = '#fff'; g.lineCap = 'round'; g.lineJoin = 'round';
    const cell = (i, fn) => { g.save(); g.translate(i * 64, 0); g.beginPath(); fn(); g.restore(); };
    cell(0, () => {                                           // a town's roofs
      g.lineWidth = 3;
      for (const [x, w, h] of [[6, 16, 14], [20, 20, 20], [38, 18, 12], [48, 12, 18]]) {
        g.moveTo(x, 52); g.lineTo(x, 52 - h); g.lineTo(x + w / 2, 52 - h - 9); g.lineTo(x + w, 52 - h); g.lineTo(x + w, 52);
      }
      g.moveTo(4, 52); g.lineTo(60, 52); g.stroke();
      g.fillRect(27, 40, 5, 6); g.fillRect(42, 44, 4, 5);
    });
    cell(1, () => {                                           // a face
      g.lineWidth = 3; g.ellipse(32, 31, 15, 19, 0, 0, TAU); g.stroke();
      g.beginPath(); g.arc(26, 28, 2.4, 0, TAU); g.arc(38, 28, 2.4, 0, TAU); g.fill();
      g.beginPath(); g.lineWidth = 2.5; g.moveTo(26, 40); g.quadraticCurveTo(32, 43, 38, 40); g.stroke();
      g.beginPath(); g.moveTo(17, 22); g.quadraticCurveTo(32, 5, 47, 22); g.stroke();
    });
    cell(2, () => {                                           // a road running away to the hills
      g.lineWidth = 3; g.moveTo(14, 60); g.lineTo(30, 22); g.moveTo(50, 60); g.lineTo(34, 22); g.stroke();
      g.beginPath(); g.lineWidth = 2; for (let y = 54; y > 26; y -= 9) { g.moveTo(32, y); g.lineTo(32, y - 4); } g.stroke();
      g.beginPath(); g.lineWidth = 2.5; g.moveTo(2, 24); g.quadraticCurveTo(16, 10, 30, 22); g.quadraticCurveTo(46, 8, 62, 22); g.stroke();
    });
    cell(3, () => {                                           // a folded map with a route
      g.lineWidth = 3; g.moveTo(6, 14); g.lineTo(22, 8); g.lineTo(42, 14); g.lineTo(58, 8); g.lineTo(58, 52); g.lineTo(42, 58);
      g.lineTo(22, 52); g.lineTo(6, 58); g.closePath(); g.moveTo(22, 8); g.lineTo(22, 52); g.moveTo(42, 14); g.lineTo(42, 58); g.stroke();
      g.beginPath(); g.lineWidth = 2; g.setLineDash([3, 4]); g.moveTo(12, 46); g.quadraticCurveTo(28, 20, 50, 30); g.stroke(); g.setLineDash([]);
      g.beginPath(); g.arc(50, 30, 3, 0, TAU); g.fill();
    });
    cell(4, () => {                                           // a house: home
      g.lineWidth = 3; g.moveTo(12, 56); g.lineTo(12, 30); g.lineTo(32, 12); g.lineTo(52, 30); g.lineTo(52, 56); g.closePath(); g.stroke();
      g.beginPath(); g.rect(27, 40, 10, 16); g.rect(17, 34, 7, 7); g.rect(40, 34, 7, 7); g.stroke();
      g.beginPath(); g.moveTo(42, 20); g.lineTo(42, 12); g.lineTo(47, 12); g.lineTo(47, 25); g.stroke();
    });
    cell(5, () => {                                           // two faces side by side: kin, friends
      g.lineWidth = 2.5; g.ellipse(22, 30, 10, 13, 0, 0, TAU); g.moveTo(52, 32); g.ellipse(42, 32, 10, 13, 0, 0, TAU); g.stroke();
      g.beginPath(); for (const [x, y] of [[19, 28], [25, 28], [39, 30], [45, 30]]) { g.moveTo(x + 1.6, y); g.arc(x, y, 1.6, 0, TAU); } g.fill();
    });
    cell(6, () => {                                           // a river under hills
      g.lineWidth = 3; g.moveTo(2, 40); g.bezierCurveTo(16, 30, 26, 50, 40, 40); g.bezierCurveTo(50, 33, 56, 44, 62, 40);
      g.moveTo(2, 50); g.bezierCurveTo(16, 40, 26, 60, 40, 50); g.bezierCurveTo(50, 43, 56, 54, 62, 50); g.stroke();
      g.beginPath(); g.lineWidth = 2.5; g.moveTo(4, 26); g.lineTo(18, 12); g.lineTo(30, 24); g.lineTo(42, 10); g.lineTo(60, 26); g.stroke();
    });
    cell(7, () => {                                           // a blur: something she will not give up
      for (let k = 0; k < 4; k++) { g.beginPath(); g.globalAlpha = 0.25 + k * 0.12; g.lineWidth = 6 - k; g.arc(32, 32, 20 - k * 5, k, k + 4.2); g.stroke(); }
      g.globalAlpha = 1;
    });
  });
}
// the dais's glyphs: angular marks, no letters (deterministic)
function glyphStrip() {
  return canvasTex(1024, 64, (g) => {
    const r = seeded(7731);
    g.strokeStyle = '#fff'; g.lineWidth = 3.2; g.lineCap = 'square';
    for (let i = 0; i < 24; i++) {
      const x0 = i * 42.6 + 8;
      g.beginPath();
      let x = x0 + r() * 22, y = 10 + r() * 12;
      g.moveTo(x, y);
      for (let k = 0; k < 4; k++) { x = x0 + r() * 26; y = 8 + r() * 46; if (r() < 0.3) g.moveTo(x, y); else g.lineTo(x, y); }
      g.stroke();
      g.beginPath(); g.arc(x0 + 13, 32, 3 + r() * 3, 0, TAU * (0.4 + r() * 0.6)); g.stroke();
    }
    g.globalAlpha = 0.6; g.lineWidth = 2; g.beginPath(); g.moveTo(0, 4); g.lineTo(1024, 4); g.moveTo(0, 60); g.lineTo(1024, 60); g.stroke();
  });
}
// the pictures the materials draw (null without a page, as in Node: nothing depends on them): the memory panes, and the
// dais's glyphs (a strip wrapped round its band)
export function deviceTextures() {
  const panes = paneAtlas(), glyphs = glyphStrip();
  if (glyphs) glyphs.wrapS = THREE.RepeatWrapping;
  return { panes, glyphs };
}

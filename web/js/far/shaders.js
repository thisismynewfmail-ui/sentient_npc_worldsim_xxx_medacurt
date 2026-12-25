// How the horizon is drawn: its ground, its water, its trees and houses.  The light, the seasons, the snow and the haze are the
// same sums as in the world's own shader (world.js), from the same uniforms, so where the two meet there is nothing to see: the
// world's edge dissolves (world.js, uFarOn), and the same pattern of pixels lets this through.
import { CLOUD_GLSL } from '../cloudfield.js';
import { SKY_GLSL } from '../skyshade.js';

// the pattern both sides of the edge share, and how thick the air is over a distance (world.js includes this too)
export const EDGE_GLSL = /* glsl */`
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
// highlights as film takes them: above two thirds they are drawn together toward white, and never cut off (sunlit snow keeps its drifts)
vec3 film(vec3 c) { return min(c, 0.68) + 0.32 * (1.0 - exp(-max(c - 0.68, 0.0) / 0.32)); }
// fallen snow is not one white: wind-laid drifts, a soft unevenness, a grain
// fallen snow: low drifts and the ripples the wind left on them, brighter where they lean toward the sun and blue with the sky in the hollows
float snowH(vec2 q) { return sin(q.x * 0.43 + sin(q.y * 0.31) * 1.7) * sin(q.y * 0.39 + sin(q.x * 0.27) * 1.9) + 0.2 * sin(q.x * 1.5 + q.y * 1.05 + sin(q.y * 0.6 - q.x * 0.21) * 1.6); }
vec3 snowTone(vec2 p, vec3 sun, float fine) {
  vec2 q = floor(p * 16.0) / 16.0, s = sun.xz / max(0.3, length(sun.xz)) * (sun.y < 0.0 ? -0.6 : 0.6);
  float k = (snowH(q) - snowH(q + s)) * 1.5 + 0.16 * snowH(q) + 0.16 * (fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453) - 0.5);
  return mix(vec3(0.6, 0.685, 0.84), vec3(0.89, 0.905, 0.925), clamp(0.58 + k * 0.85 * fine, 0.0, 1.0));
}
float hazeOf(float d, float k) { float q = d * k; return (1.0 - exp(-q)) * mix(0.88, 1.0, smoothstep(1.2, 3.6, q)); }
`;

const HEAD = /* glsl */`
precision highp float;
precision highp int;
uniform float uDaylight, uMinLight, uFlash, uWet, uTime, uHaze, uFogNear, uFogFar, uFarEnd, uLevel, uAltSnowY, uGroundFx, uTintOn, uWindowLit;
uniform vec3 uSunDir, uSunColor, uAmbColor, uFogColor, uFogSun, uHazeDir, uGrass, uLeaf;
uniform float uSnowField[16];
uniform vec4 uSnowWin;
uniform sampler2D uMask;
${EDGE_GLSL}
${SKY_GLSL.replace(/uSunDir/g, 'uSkySun')}
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), u.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), u.x), u.y); }
// not where the world itself is drawn (R: that chunk is there), nor where a finer tile lies (G: 1 the finest, 0.5 the next)
float cover(vec3 P) {
  vec2 d = P.xz - cameraPosition.xz;
  float hd = length(d);
  if (max(abs(d.x), abs(d.y)) < 1000.0) {
    vec2 m = texture(uMask, (floor(P.xz / 16.0) + 0.5) / 128.0).rg;
    if (uLevel > 1.5 ? m.g > 0.25 : uLevel > 0.5 && m.g > 0.75) discard;
    if (m.r > 0.5 && smoothstep(uFogNear, uFogFar, hd) <= ign(gl_FragCoord.xy)) discard;
  }
  return hd;
}
vec3 lit(vec3 alb, vec3 N, float cloud) {
  vec3 outdoor = uAmbColor * (0.7 + 0.3 * N.y) + uSunColor * max(0.0, dot(N, uSunDir)) * cloud;
  vec3 light = outdoor * uDaylight + vec3(uMinLight) + vec3(0.85, 0.9, 1.0) * uFlash;
  float fixedShade = N.y > 0.5 ? 1.0 : 0.8 * N.x * N.x + 0.9 * N.z * N.z;
  return alb * light * mix(fixedShade, 1.0, clamp(uDaylight * 1.2, 0.0, 1.0) * 0.85);
}
uint h32(int x, int z, uint s) { uint h = uint(x) * 374761393u + uint(z) * 668265263u + s * 2246822519u; h = (h ^ (h >> 13u)) * 1274126177u; return h ^ (h >> 16u); }
float u01(uint h) { return float(h & 0xffffffu) / 16777216.0; }
float snowThreshold(ivec2 c) {
  int gx = int(floor(float(c.x) / 8.0)), gz = int(floor(float(c.y) / 8.0));
  float fx = float(c.x - gx * 8) / 8.0, fz = float(c.y - gz * 8) / 8.0, u = fx * fx * (3.0 - 2.0 * fx), v = fz * fz * (3.0 - 2.0 * fz);
  float a = u01(h32(gx, gz, 1u)), b = u01(h32(gx + 1, gz, 1u)), cc = u01(h32(gx, gz + 1, 1u)), d = u01(h32(gx + 1, gz + 1, 1u)), ab = a + (b - a) * u, cd = cc + (d - cc) * u;
  return 0.15 + 0.7 * (ab + (cd - ab) * v) + 0.15 * u01(h32(c.x, c.y, 2u));
}
float snowDepth(vec2 p) {
  float G = uSnowWin.z, fx = clamp(p.x / uSnowWin.w - 0.5, 0.0, G - 1.001), fz = clamp(p.y / uSnowWin.w - 0.5, 0.0, G - 1.001), ix = floor(fx), iz = floor(fz), tx = fx - ix, tz = fz - iz;
  int lx = int(clamp(ix - uSnowWin.x, 0.0, 2.0)), lz = int(clamp(iz - uSnowWin.y, 0.0, 2.0));
  return mix(mix(uSnowField[lz * 4 + lx], uSnowField[lz * 4 + lx + 1], tx), mix(uSnowField[lz * 4 + lx + 4], uSnowField[lz * 4 + lx + 5], tx), tz);
}
// how much of a top the snow covers: factor: how snowy this land is, lasting: snow that never melts there; fine: 1 where a block
// can still be told from the next
float snowOn(vec3 P, float factor, float lasting, float fine) {
  if (uGroundFx < 0.5) return 0.0;
  float d = max(snowDepth(P.xz) * factor * (1.0 + clamp((P.y - 81.0) / 30.0, 0.0, 1.0) * 0.5), lasting * 1.2);
  if (d < 0.1) return 0.0;
  float t = snowThreshold(ivec2(floor(P.xz)));
  return mix(smoothstep(0.1, 0.95, d), smoothstep(t - 0.05, t + 0.05, d), fine);
}
vec4 finish(vec3 col, vec3 P, float hd) {
  col = mix(vec3(dot(col, vec3(0.299, 0.587, 0.114))), col, 1.07);
  vec3 v = P - cameraPosition; float d = length(v); v /= d;
  float fog = max(hazeOf(d, uHaze), smoothstep(uFarEnd * 0.7, uFarEnd, hd));
  // (the haze takes the colour of the sky behind it: a far ridge melts into it)
  vec3 c = mix(uFogColor + uFogSun * pow(max(0.0, dot(v, uHazeDir)), 5.0), skyColor(normalize(vec3(v.x, max(v.y, 0.0), v.z))), smoothstep(120.0, 700.0, d));
  return vec4(mix(col, c, fog), 1.0);
}
`;

const VHEAD = /* glsl */`
uniform vec3 uSunDir;
out vec3 vWorld;
out float vCloud;
${CLOUD_GLSL}
`;

// ---- the ground.  Real ground here is steps of whole blocks: from afar one sees of a slope both the tops of its steps and their
// fronts, the more of the fronts the steeper it is and the lower one stands
export const LAND_VERT = /* glsl */`
in vec2 aGrad;
in vec4 aTop, aSide, aMisc;
out vec2 vGrad;
out vec4 vTop, vSide, vMisc;
${VHEAD}
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz; vGrad = aGrad; vTop = aTop; vSide = aSide; vMisc = aMisc;
  vCloud = cloudLit(wp.xyz, uSunDir);
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
export const LAND_FRAG = /* glsl */`
${HEAD}
in vec3 vWorld;
in float vCloud;
in vec2 vGrad;
in vec4 vTop, vSide, vMisc;
out vec4 fragColor;
void main() {
  float hd = cover(vWorld);
  vec3 E = normalize(cameraPosition - vWorld);
  float g = length(vGrad), px = max(length(dFdx(vWorld.xz)), length(dFdy(vWorld.xz)));
  vec2 nh = g > 0.0001 ? -vGrad / g : vec2(0.0, 1.0);
  float a = max(E.y, 0.0), s = min(g, 4.0) * max(dot(E.xz, nh), 0.0), w = s / max(a + s, 0.0001);
  // (as long as one step can be told from the next, they are drawn as steps; then as their mean)
  float py = max(fwidth(vWorld.y), 0.0001), steps = clamp(1.6 - py * 2.4, 0.0, 1.0);
  w = mix(w, 1.0 - smoothstep(w - py, w + py, fract(vWorld.y - 0.001)), steps * step(0.02, w));
  float fine = clamp(1.5 - px, 0.0, 1.0), mid = clamp(1.5 - px * 0.25, 0.0, 1.0);
  vec3 top = vTop.rgb, side = vSide.rgb;
  float grass = step(0.9, vMisc.w), wood = step(0.4, vMisc.w) * (1.0 - grass);
  if (uTintOn > 0.5) top *= mix(vec3(1.0), wood > 0.5 ? uLeaf / vec3(0.92, 1.0, 0.88) : uGrass / vec3(1.0, 1.0, 0.86), vTop.a);
  if (grass > 0.5) {
    float dry = smoothstep(0.35, 0.85, vnoise(vWorld.xz * 0.018 + 17.0)), lush = smoothstep(0.45, 0.9, vnoise(vWorld.xz * 0.031 - 5.0));
    top *= mix(vec3(1.0), vec3(1.14, 1.02, 0.7), dry * 0.75) * mix(vec3(1.0), vec3(0.84, 0.92, 0.86), lush * 0.6) * (0.93 + 0.14 * vnoise(vWorld.xz * 0.11));
  }
  vec2 cell = floor(vWorld.xz);
  top *= 1.0 - grass * mix(0.09, 0.5 * step(0.82, h2(cell + 3.0)), fine);                 // (tufts of grass, and their shade)
  top *= 1.0 + (h2(cell) - 0.5) * 0.17 * fine + (h2(floor(vWorld.xz / 4.0) + 7.0) - 0.5) * (0.1 + 0.22 * wood) * mid + (vnoise(vWorld.xz / 21.0) - 0.5) * (0.1 + 0.16 * wood);
  side *= 1.0 + (h2(vec2(floor(vWorld.y), dot(cell, vec2(1.0, 57.0)))) - 0.5) * 0.2 * fine;
  float sn = vMisc.z > 0.5 ? 0.0 : snowOn(vWorld, vSide.a * 2.0, max(vMisc.x, vMisc.y * step(uAltSnowY, vWorld.y)), fine);
  vec3 white = snowTone(vWorld.xz, uSunDir, fine);
  top = mix(top, white, sn * mix(0.97, 0.7, wood)); side = mix(side, white, sn * 0.16);
  float wet = uWet * (1.0 - sn) * uGroundFx;
  vec3 col = mix(lit(top, vec3(0.0, 1.0, 0.0), vCloud), lit(side, vec3(nh.x, 0.0, nh.y), vCloud), w) * 0.94 * (1.0 - 0.26 * wet);
  if (vMisc.z > 0.5) col = max(col, vTop.rgb * 0.92);
  fragColor = finish(film(col), vWorld, hd);
}`;

// ---- water: the sea, one plane to the end of sight, and what lies higher up
export const WATER_VERT = /* glsl */`
in vec4 aCol;
out vec3 vCol;
${VHEAD}
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz; vCol = aCol.rgb; vCloud = 1.0;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
export const WATER_FRAG = /* glsl */`
${HEAD}
${CLOUD_GLSL}
in vec3 vWorld;
in float vCloud;
in vec3 vCol;
out vec4 fragColor;
void main() {
  float hd = cover(vWorld);
  vec3 E = normalize(cameraPosition - vWorld);
  float px = max(length(dFdx(vWorld.xz)), length(dFdy(vWorld.xz))), near = clamp(1.4 - px * 0.35, 0.0, 1.0), cl = cloudLit(vWorld, uSunDir);
  vec2 q = vWorld.xz * 0.21, r = vWorld.xz * 0.047;
  vec2 n = (vec2(vnoise(q + uTime * 0.22), vnoise(q.yx - uTime * 0.19)) - 0.5) * 0.09 * near + (vec2(vnoise(r - uTime * 0.05), vnoise(r.yx + uTime * 0.06)) - 0.5) * 0.05;
  vec3 N = normalize(vec3(n.x, 1.0, n.y)), R = reflect(-E, N); R.y = abs(R.y);
  vec3 base = lit(vCol * 0.86, vec3(0.0, 1.0, 0.0), cl);
  float F = 0.05 + 0.72 * pow(1.0 - clamp(dot(E, N), 0.0, 1.0), 4.0);
  vec3 col = mix(base, skyColor(normalize(R)), F);
  col += uSunColor * uDaylight * cl * (pow(max(0.0, dot(R, uSunDir)), 260.0) * 2.2 + pow(max(0.0, dot(R, uSunDir)), 24.0) * 0.16);
  fragColor = finish(col, vWorld, hd);
}`;

// ---- trees and houses: boxes
// (position and normal: the sides toward +x, up and +z; aBack: the same corners on the sides across from them.  Whichever of the two the eye is on that side of)
export const BOX_VERT = /* glsl */`
in vec3 iPos, iDim, aBack;
in vec4 iTop, iSide;
flat out vec4 vTop, vSide;
flat out vec3 vN;
out vec2 vF;
out float vFoot;
${VHEAD}
void main() {
  bool back = dot(cameraPosition - (modelMatrix * vec4(iPos + 0.5 * iDim, 1.0)).xyz, normal) < 0.0 && normal.y < 0.5;
  vec3 at = back ? aBack : position, n = back ? -normal : normal;
  vec4 wp = modelMatrix * vec4(iPos + at * iDim, 1.0);
  vWorld = wp.xyz; vTop = iTop; vSide = iSide; vN = n;
  vF = vec2(abs(n.x) > 0.5 ? wp.z : wp.x, wp.y);
  vFoot = at.y;
  vCloud = cloudLit(wp.xyz, uSunDir);
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;
export const BOX_FRAG = /* glsl */`
${HEAD}
in vec3 vWorld;
in float vCloud;
flat in vec4 vTop, vSide;
flat in vec3 vN;
in vec2 vF;
in float vFoot;
out vec4 fragColor;
void main() {
  float hd = cover(vWorld - vN * 0.02);
  bool up = vN.y > 0.5;
  float ta = floor(vTop.a * 255.0 + 0.5), sa = floor(vSide.a * 255.0 + 0.5);
  bool leaf = ta > 127.5, glow = sa > 127.5;
  vec2 f = up ? vWorld.xz : vF;
  float px = max(length(dFdx(f)), length(dFdy(f))), fine = clamp(1.5 - px, 0.0, 1.0);
  vec3 alb = up ? vTop.rgb : vSide.rgb;
  float r = h2(floor(f) + floor(dot(vWorld, vN)) * 3.7);
  vec3 emit = vec3(0.0);
  if (leaf) {
    if (uTintOn > 0.5) alb *= mix(vec3(1.0), uLeaf / vec3(0.92, 1.0, 0.88), (ta - 128.0) / 127.0);
    alb *= (0.97 + (r - 0.5) * 0.36 * fine) * (up ? 1.0 : 0.66 + 0.26 * vFoot);           // (darker below, where the leaves shade each other)
  } else {
    float share = ta / 8.0 / 15.0;
    alb *= 1.0 + (r - 0.5) * 0.12 * fine;
    if (!up && share > 0.05) {
      // windows: one to three blocks of wall and one to a storey, wider where more of the wall is glass
      vec2 c = vec2(vF.x / 3.0, (vF.y - 1.0) / 4.0), id = floor(c), u = fract(c);
      float full = smoothstep(0.35, 0.75, share), k = clamp(1.6 - px * 0.7, 0.0, 1.0);
      vec2 lo = mix(vec2(0.3, 0.2), vec2(0.06, 0.1), full), hi = mix(vec2(0.7, 0.72), vec2(0.94, 0.92), full);
      float in_ = step(lo.x, u.x) * step(u.x, hi.x) * step(lo.y, u.y) * step(u.y, hi.y), area = (hi.x - lo.x) * (hi.y - lo.y) * mix(0.8, 1.0, full);
      float has = step(h2(id + 31.0), share * 2.4), q = mix(area * min(1.0, share * 2.4), in_ * has, k);
      vec3 E = normalize(cameraPosition - vWorld);
      alb = mix(alb, mix(vec3(0.1, 0.13, 0.17), uFogColor * 0.5, 0.35 + 0.4 * pow(1.0 - abs(dot(E, vN)), 3.0)), q * 0.86);
      float l = fract(h2(id + floor(vWorld.x * vN.x + vWorld.z * vN.z) * 1.7) * 7.31), on = mix(uWindowLit, step(l, uWindowLit), k);
      emit = mix(vec3(1.0, 0.72, 0.36), vec3(0.95, 0.85, 0.66), fract(l * 37.0)) * q * on * 1.05;
    }
  }
  if (up) alb = mix(alb, snowTone(vWorld.xz, uSunDir, fine), snowOn(vWorld - vec3(0.0, 1.0, 0.0), mod(sa, 128.0) / 64.0, 0.0, fine) * 0.95);
  vec3 col = film(lit(alb, vN, vCloud) * 0.94);
  if (glow) col = max(col, vSide.rgb * 1.05);
  col = max(col, emit);
  fragColor = finish(col, vWorld, hd);
}`;

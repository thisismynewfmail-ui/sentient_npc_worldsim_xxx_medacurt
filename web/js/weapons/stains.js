// Blood on the ground and on the walls, where the server has it fall (sentient/sim/stains.py; the message 'stains').
//
// What a stain looks like is worked out here from its number, its size and its heading: the same numbers, the same stain, in
// every browser and after every reload.  It is made of the world's own texels (32 to the block, on the grid of the blocks'
// textures), laid on whatever is really there - down a step, over a carpet, cut off at a wall - and everything within 16 x 16
// blocks is one mesh.  That is drawn twice: once to darken and redden what is under it, so that it lies in the very light and
// shadow the ground lies in, and shows on snow as it does on earth; and once more, close by, for the colour of the blood itself
// and the shine on it while it is wet.  It dries, goes brown and in the end wears off in the shader: nothing is built anew for it.
import * as THREE from 'three';
import { T, visualBoxes } from '../shapes.js';

export const N = 32;                                                       // texels to a metre
export const DROPS = 0, POOL = 1, SPRAY = 2, WALL = 3, FOOT = 4, SMEAR = 5;
export const LIFE = [700, 1500, 900, 1600, 420, 900];                      // how long each kind of it is there (s): as sim/stains.py has it
export const THIN = 0.34, SOME = 0.64, THICK = 1;                          // how much of it there is on a texel
const CELL = 16, FAR = 72, SHINE = 22;                                     // (m: a mesh covers so much; drawn, and shining, up to so far)
const ALWAYS = -1e6, KEY = 2097152, TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;

// chance that is always the same for the same number
export const seeded = (n) => {
  let s = (n * 2654435761 + 1013904223) >>> 0;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
};

// ------------------------------------------------------------------------------------------------- the shape of it
// The texels of a stain: [across, along, how much, when it is there (s after it fell)], on the ground x and z, on a wall along
// it and up.  s: {id, k, u, v, r, a, ml} (u, v: where; r, a: how big and which way, as the server has them: Stain.row)
export function splat(s) {
  const out = new Map(), rnd = seeded(s.id), du = -Math.sin(s.a), dv = -Math.cos(s.a);
  const put = (gx, gy, tone, on) => {
    const k = gx * KEY + gy, was = out.get(k);
    if (!was) out.set(k, [gx, gy, tone, on]);
    else { if (tone > was[2]) was[2] = tone; if (on < was[3]) was[3] = on; }
  };
  // one drop, R texels from its middle to its edge, drawn out `long` texels in the direction (eu, ev) and thinner that way
  const drop = (u, v, R, tone, on = 0, eu = 0, ev = 0, long = 0) => {
    const x = u * N, y = v * N, ex = eu * long, ey = ev * long, L = long * long;
    put(Math.floor(x), Math.floor(y), tone, on);
    const x0 = Math.floor(Math.min(x, x + ex) - R), x1 = Math.floor(Math.max(x, x + ex) + R), y0 = Math.floor(Math.min(y, y + ey) - R), y1 = Math.floor(Math.max(y, y + ey) + R);
    for (let gx = x0; gx <= x1; gx++) for (let gy = y0; gy <= y1; gy++) {
      const px = gx + 0.5 - x, py = gy + 0.5 - y, f = L ? clamp((px * ex + py * ey) / L) : 0;
      if (Math.hypot(px - ex * f, py - ey * f) < R * (1 - 0.55 * f)) put(gx, gy, tone, on);
    }
  };
  // a puddle: its edge goes in and out, always at the same places however wide it runs
  const pool = (u, v, r, amp, on = 0, turn = 0) => {
    const w = [0.15, 0.12, 0.085, 0.06, 0.045].map((a) => [a * amp * (0.6 + 0.8 * rnd()), rnd() * TAU]), c = Math.cos(turn), q = Math.sin(turn);
    const edge = (t) => { let f = 1; for (let i = 0; i < 5; i++) f += w[i][0] * Math.sin((i + 1) * t + w[i][1]); return f; };
    const R = r * N, x = u * N, y = v * N, B = Math.ceil(R * 1.55) + 1;
    put(Math.floor(x), Math.floor(y), SOME, on);
    for (let gx = Math.floor(x) - B; gx <= x + B; gx++) for (let gy = Math.floor(y) - B; gy <= y + B; gy++) {
      const px = gx + 0.5 - x, py = gy + 0.5 - y, a = (px * c + py * q) / 1.1, b = (py * c - px * q) * 1.1, e = Math.hypot(a, b) / (R * edge(Math.atan2(b, a)));
      if (e < 1) put(gx, gy, e < 1 - 2.6 / (R + 2.2) ? THICK : R > 3 && e > 1 - 0.7 / R ? THIN : SOME, on);
    }
    return edge;
  };
  const about = () => rnd() + rnd() + rnd() - 1.5;                         // (mostly in the middle)
  if (s.k === POOL) {
    const edge = pool(s.u, s.v, s.r, 1, 0, s.a);
    // (what has dripped beside it, until it runs that far)
    for (let i = 0; i < 26; i++) {
      const t = rnd() * TAU, d = 0.05 + 1.1 * Math.pow(rnd(), 1.4), R = 0.4 + 0.8 * rnd() * rnd(), e = s.r * edge(t - s.a);
      if (d > e && d < e * 1.45 + 0.07) drop(s.u + Math.cos(t) * d, s.v + Math.sin(t) * d, R, SOME);
    }
  } else if (s.k === DROPS) {
    const n = Math.round(clamp((1.6 + s.ml * 0.8) * clamp(s.r / 1.1, 0.5, 2.6), 2, 15)), each = s.ml / n;
    for (let i = 0; i < n; i++) {
      const at = (i + rnd()) / n * s.r, off = about() * 0.17, m = each * (0.35 + 1.3 * rnd()), R = 0.45 + 0.68 * Math.sqrt(m);
      const u = s.u + du * at + dv * off, v = s.v + dv * at - du * off;
      drop(u, v, R, R > 1.35 ? THICK : SOME, 0, du, dv, R > 0.9 ? rnd() * 1.6 : 0);
      if (rnd() < 0.3) drop(u + (rnd() - 0.5) * 0.16, v + (rnd() - 0.5) * 0.16, 0.4, THIN);
    }
  } else if (s.k === SPRAY) {
    const n = Math.round(clamp(9 + s.ml * 1.5, 9, 58)), big = Math.pow(clamp(s.ml / 24, 0.1, 1.4), 0.35);
    for (let i = 0; i < n; i++) {
      const f = 0.06 + 0.94 * Math.pow(rnd(), 1.15), q = s.a + about() * (0.62 - 0.22 * f), d = f * s.r, eu = -Math.sin(q), ev = -Math.cos(q);
      const R = 0.42 + 1.5 * big * Math.pow(rnd(), 2.6) * (1 - 0.45 * f), long = rnd() * (0.6 + 4.2 * f) * (R > 0.8 ? 1 : 0.6);
      drop(s.u + eu * d, s.v + ev * d, R, R > 1.15 ? THICK : rnd() < 0.72 ? SOME : THIN, 0.05 + 0.13 * d, eu, ev, long);
    }
  } else if (s.k === WALL) {
    // where it hit, what flew about it - more of it upward - and what runs down from there
    const r = s.r, core = r * 0.42, start = [];
    pool(s.u, s.v, core, 1.7, 0.02);
    const n = Math.round(clamp(8 + s.ml * 0.7, 8, 44));
    for (let i = 0; i < n; i++) {
      const t = rnd() * TAU, d = core * 0.8 + (r * 1.15 - core * 0.8) * Math.pow(rnd(), 0.8), R = 0.42 + 1.25 * Math.pow(rnd(), 2.4) * (1.1 - d / (r * 1.4));
      const eu = Math.cos(t), ev = Math.sin(t), up = ev > 0 ? 1.1 : 0.75, u = s.u + eu * d, v = s.v + ev * d * up;
      drop(u, v, R, R > 1.1 ? THICK : SOME, 0.03, eu, ev * up, rnd() * 3.4 * (d / r));
      if (R > 1.05) start.push([u, v, 0.5]);
    }
    const runs = Math.round(clamp(1.5 + s.ml / 8, 2, 8));
    for (let i = 0; i < runs; i++) {
      const [u, v, w] = i % 3 === 2 && start.length ? start[i % start.length] : [s.u + about() * core * 1.1, s.v - core * 0.35, 1];
      const L = Math.round(N * r * w * (0.5 + 2.1 * rnd())), x = Math.floor(u * N), y = Math.floor(v * N), T0 = 0.35 + rnd(), last = 2.5 + 7 * rnd();
      let g = x;
      for (let j = 0; j < L; j++) {
        if (rnd() < 0.05) g += rnd() < 0.5 ? -1 : 1;
        // (quick to begin with, then slower and slower)
        const on = Math.round((T0 + last * Math.pow(j / L, 1.7)) * 4) / 4;
        put(g, y - j, j < L * 0.55 ? THICK : SOME, on);
        if (j > L - 3 && L > 7) put(g + 1, y - j, THICK, on);
      }
    }
  } else if (s.k === FOOT) {
    // a sole and a heel, fainter with every step
    const f = clamp(s.r), x = s.u * N, y = s.v * N;
    for (let gx = Math.floor(x) - 6; gx <= x + 6; gx++) for (let gy = Math.floor(y) - 6; gy <= y + 6; gy++) {
      const px = (gx + 0.5 - x) / N, py = (gy + 0.5 - y) / N, l = px * du + py * dv, w = px * dv - py * du, q = rnd();
      const sole = Math.hypot(w / 0.054, (l - 0.05) / 0.088), heel = Math.hypot(w / 0.043, (l + 0.095) / 0.043);
      if (Math.min(sole, heel) < 1 && q < 0.35 + 0.65 * f) put(gx, gy, f > 0.7 ? SOME : THIN, 0);
    }
  } else if (s.k === SMEAR) {
    // drawn along the ground: streaks of it, side by side
    const wide = Math.round(N * (0.09 + 0.09 * clamp(s.ml / 12))), L = Math.round(s.r * N), cut = [];
    for (let j = -wide; j <= wide; j++) { const e = Math.abs(j) / (wide + 1); cut.push([rnd() * (0.05 + 0.4 * e), 1 - rnd() * (0.05 + 0.4 * e), rnd() < 0.5 - 0.35 * e ? THICK : rnd() < 0.75 - 0.4 * e ? SOME : THIN, rnd() < 0.1 + 0.4 * e, rnd() * 9]); }
    for (let i = 0; i <= L; i++) for (let j = -wide; j <= wide; j++) {
      const f = i / (L || 1), [a, b, tone, gap, o] = cut[j + wide];
      if (f < a || f > b || gap && Math.sin(f * 17 + o) > 0.1) continue;
      const sway = Math.sin(f * 5 + o * 0.05 + s.id) * 0.02;
      put(Math.floor((s.u + du * i / N + dv * (j / N + sway)) * N), Math.floor((s.v + dv * i / N - du * (j / N + sway)) * N), tone, 0);
    }
  }
  return [...out.values()];
}

// Texels that are alike (how much, when, how high they lie), in as few rectangles as comes easily: [u0, v0, u1, v1, how much, when, height]
export function rects(cells) {
  cells.sort((a, b) => a[1] - b[1] || a[0] - b[0]);
  const out = [], open = new Map();
  for (let i = 0; i < cells.length;) {
    const c = cells[i];
    let j = i + 1;
    while (j < cells.length && cells[j][1] === c[1] && cells[j][0] === c[0] + (j - i) && cells[j][2] === c[2] && cells[j][3] === c[3] && cells[j][4] === c[4]) j++;
    const x1 = c[0] + (j - i), k = c[0] + ',' + x1 + ',' + c[2] + ',' + c[3] + ',' + c[4], o = open.get(k);
    if (o && o[3] === c[1]) o[3]++;
    else { const r = [c[0], c[1], x1, c[1] + 1, c[2], c[3], c[4]]; out.push(r); open.set(k, r); }
    i = j;
  }
  return out;
}

// ------------------------------------------------------------------------------------------------- what it lies on
// The tops one sees in a column, about the height y: [[x0, z0, x1, z1, bottom, top], ...], or null (not loaded) or false (water)
function column(world, i, k, y, lo, hi) {
  const out = [], feet = Math.floor(y + 0.02);
  for (let j = Math.floor(y + lo - 0.001) - 1; j <= Math.floor(y + hi); j++) {
    const id = world.get(i, j, k);
    if (id < 0) return null;
    if (!id) continue;
    if (T.liquid[id]) { if (j >= feet) return false; continue; }
    const meta = world.getMeta(i, j, k), nb = T.fenceLike[id] ? (dx, dz) => Math.max(0, world.get(i + dx, j, k + dz)) : null;
    for (const b of visualBoxes(id, meta, nb) || []) out.push([b[0], b[2], b[3], b[5], j + b[1], j + b[4]]);
  }
  return out;
}
// ... and the one a texel of it lies on: the nearest to where it fell that nothing stands on
function topOf(col, fx, fz, y, lo, hi) {
  let best = null, off = 1e9;
  for (const b of col) {
    if (fx < b[0] || fx > b[2] || fz < b[1] || fz > b[3]) continue;
    const top = b[5], d = Math.abs(top - y);
    if (top < y + lo || top > y + hi || d >= off) continue;
    if (col.some((o) => o !== b && fx >= o[0] && fx <= o[2] && fz >= o[1] && fz <= o[3] && o[4] <= top + 0.001 && o[5] > top + 0.001)) continue;
    best = top; off = d;
  }
  return best;
}

// The rectangles of a stain as they lie in the world: {list: rects, side: 0 the ground, 1..4 a wall facing +x -x +z -z, holes: true
// where the world there is not loaded yet}
export function lay(s, world) {
  const cells = splat(s), got = [];
  let holes = false;
  if (s.k === WALL) {
    const f = s.a | 0, ax = f < 2, wall = Math.round(ax ? s.x : s.z), back = f % 2 ? wall : wall - 1, front = f % 2 ? wall - 1 : wall, seen = new Map();
    const there = (h, y) => {
      const k = h + ',' + y;
      let v = seen.get(k);
      if (v === undefined) {
        const b = ax ? world.get(back, y, h) : world.get(h, y, back), o = ax ? world.get(front, y, h) : world.get(h, y, front);
        if (b < 0 || o < 0) holes = true;
        v = b > 0 && T.solid[b] === 1 && T.shape[b] === 'cube' && !(o > 0 && (T.liquid[o] || T.solid[o] && T.shape[o] === 'cube'));
        seen.set(k, v);
      }
      return v;
    };
    for (const c of cells) if (there(Math.floor((c[0] + 0.5) / N), Math.floor((c[1] + 0.5) / N))) got.push([c[0], c[1], c[2], c[3], wall]);
    return { list: rects(got), side: f + 1, holes };
  }
  // (what flew or fell lies on whatever it met, a step up or down; what ran or was trodden stays on the one floor)
  const [lo, hi] = s.k === DROPS || s.k === SPRAY ? [-1.06, 0.56] : [-0.08, 0.08], cols = new Map();
  for (const c of cells) {
    const x = (c[0] + 0.5) / N, z = (c[1] + 0.5) / N, i = Math.floor(x), k = Math.floor(z), key = i * KEY + k;
    let col = cols.get(key);
    if (col === undefined) { cols.set(key, col = column(world, i, k, s.y, lo, hi)); if (col === null) holes = true; }
    if (!col) continue;
    const top = topOf(col, x - i, z - k, s.y, lo, hi);
    if (top !== null) got.push([c[0], c[1], c[2], c[3], top]);
  }
  return { list: rects(got), side: 0, holes };
}

// ------------------------------------------------------------------------------------------------- how it is drawn
const VERT = /* glsl */`
precision highp float;
in vec4 aR;
in vec4 aH;
in vec4 aT;
out vec2 vG;
out vec3 vWorld;
out float vDist;
flat out vec4 vH;
flat out vec4 vT;
void main() {
  // the corners of a rectangle of texels, on the ground or on a wall, a hair in front of it
  vec2 g = mix(aR.xy, aR.zw, position.xy), q = g / 32.0;
  float side = aH.y, up = 0.006;
  vec3 p = side < 0.5 ? vec3(q.x, aH.x + up, q.y) : side < 2.5 ? vec3(aH.x + (side < 1.5 ? up : -up), q.y, q.x) : vec3(q.x, q.y, aH.x + (side < 3.5 ? up : -up));
  vec4 wp = modelMatrix * vec4(p, 1.0), mv = viewMatrix * wp;
  gl_Position = projectionMatrix * mv;
  vWorld = wp.xyz; vDist = length(mv.xyz); vG = g; vH = aH; vT = aT;
}`;
const FRAG = /* glsl */`
precision highp float;
precision highp int;
uniform float uNow, uCut, uHaze, uFogNear, uFogFar, uDaylight, uMinLight;
uniform vec3 uSunDir, uSunColor, uAmbColor, uTorchColor, uSkyColor;
uniform float uLife[6];
uniform vec3 uWetC[4], uDryC[4], uOwn[4];
in vec2 vG;
in vec3 vWorld;
in float vDist;
flat in vec4 vH;
flat in vec4 vT;
out vec4 fragColor;
float grain(vec2 p, uint s) {
  uint h = uint(int(p.x) + 4096) * 374761393u + uint(int(p.y) + 4096) * 668265263u + s * 2246822519u;
  h = (h ^ (h >> 13u)) * 1274126177u;
  h ^= h >> 16u;
  return float(h & 0xffffffu) / 16777216.0;
}
void main() {
  if (vWorld.y > uCut + 0.02 || uNow < vH.z) discard;
  int code = int(vT.y + 0.5), c = code & 3, k = code >> 2;
  vec2 g = floor(vG);
  float age = max(0.0, uNow - vT.x), n = grain(g, 7u), tone = vH.w;
  // it wears off (or is scrubbed at) a grain at a time, the thin of it first
  float gone = max(smoothstep(0.5, 1.0, age / uLife[k]), vT.z);
  if (gone > 0.01 && grain(g, 11u) < gone * (1.25 - 0.35 * tone)) discard;
  float dry = smoothstep(20.0, 150.0 + 90.0 * tone, age), thick = tone * (1.0 - 0.35 * gone);
  float fog = max((1.0 - exp(-vDist * uHaze)) * 0.88, smoothstep(uFogNear, uFogFar, vDist));
#ifdef SHINE
  float sky = pow(floor(vT.w / 16.0) / 15.0, 1.7), lamp = pow(mod(vT.w, 16.0) / 15.0, 1.5), s = vH.y;
  vec3 up = s < 0.5 ? vec3(0.0, 1.0, 0.0) : s < 2.5 ? vec3(s < 1.5 ? 1.0 : -1.0, 0.0, 0.0) : vec3(0.0, 0.0, s < 3.5 ? 1.0 : -1.0);
  vec3 eye = normalize(cameraPosition - vWorld);
  float sun = max(0.0, dot(up, uSunDir)), day = sky * uDaylight, wet = 1.0 - smoothstep(8.0, 60.0 + 60.0 * tone, age);
  vec3 light = (uAmbColor + uSunColor * sun) * day + uTorchColor * lamp + vec3(uMinLight);
  vec3 col = light * uOwn[c] * thick * mix(1.0, 0.4, dry) * (0.8 + 0.4 * n);
  // the sky (or the lamp) in it while it is wet, and where there is enough of it to be a surface
  float low = pow(1.0 - max(0.0, dot(up, eye)), 4.0), spot = pow(max(0.0, dot(up, normalize(eye + uSunDir))), 260.0) * step(0.62, n);
  col += (uSkyColor * day * (0.012 + 0.4 * low) + uSunColor * spot * day * 0.55 + uTorchColor * lamp * (0.015 + 0.28 * low)) * wet * smoothstep(0.5, 1.0, tone) * (0.7 + 0.6 * n);
  fragColor = vec4(col * (1.0 - fog) * (1.0 - smoothstep(${(SHINE - 6).toFixed(1)}, ${SHINE.toFixed(1)}, vDist)), 1.0);
#else
  vec3 col = mix(uWetC[c], uDryC[c], dry) * (0.86 + 0.28 * n);
  fragColor = vec4(mix(mix(vec3(1.0), col, min(1.0, thick * (0.94 - 0.14 * dry))), vec3(1.0), fog), 1.0);
#endif
}`;
const COLOURS = {                                                          // red; the dark stuff in things long dead; the green of bugs; an android's coolant
  wet: [[0.5, 0.035, 0.045], [0.33, 0.11, 0.085], [0.46, 0.58, 0.13], [0.12, 0.34, 0.4]],
  dry: [[0.4, 0.17, 0.125], [0.3, 0.18, 0.135], [0.4, 0.42, 0.19], [0.3, 0.38, 0.4]],
  own: [[0.085, 0.002, 0.005], [0.03, 0.01, 0.007], [0.045, 0.075, 0.006], [0.004, 0.026, 0.034]],
};
const FROM = ['uCut', 'uHaze', 'uFogNear', 'uFogFar', 'uDaylight', 'uMinLight', 'uSunDir', 'uSunColor', 'uAmbColor', 'uTorchColor', 'uSkyColor'];

function materials(shared) {
  const u = { uNow: { value: 0 }, uLife: { value: LIFE } }, v3 = (l) => l.map((c) => new THREE.Vector3(...c));
  for (const k of FROM) u[k] = shared[k];
  u.uWetC = { value: v3(COLOURS.wet) }; u.uDryC = { value: v3(COLOURS.dry) }; u.uOwn = { value: v3(COLOURS.own) };
  const mk = (defines, src, dst) => new THREE.ShaderMaterial({
    glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, uniforms: u, defines, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: src, blendDst: dst, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2,
  });
  return { u, under: mk({}, THREE.ZeroFactor, THREE.SrcColorFactor), shine: mk({ SHINE: 1 }, THREE.OneFactor, THREE.OneFactor) };
}

// ------------------------------------------------------------------------------------------------- all of it
export class Stains {
  constructor(ars, sound = null) {
    this.ars = ars; this.sound = sound;
    this.items = new Map();                                                // id -> stain
    this.cells = new Map();                                                // 'i,k' -> {key, i, k, ids, dirty, mesh, shine}
    this.group = new THREE.Group(); this.group.name = 'stains';
    this.world = null; this.mat = null; this.base = 0; this.t = 0; this.now = 0; this.at = 0; this.turn = 0;
    this._edit = (x, y, z) => this._changed(x, y, z);
  }

  get size() { return this.items.size; }

  // the materials of a world's stains, made before there are any (shaders.js: their programs are compiled while the world is opened)
  ready(w) { if (!this.mat && w && w.materials && w.materials.shared) this.warm = materials(w.materials.shared); return this.warm ? [this.warm.under, this.warm.shine] : []; }

  // {all | add: [[id, kind, x, y, z, r, a, t, colour, whose, washed, ml], ...], del: [id, ...], now}
  on(m) {
    if (m.all) { this.clear(); this.base = Math.floor(m.now || 0); }
    if (Number.isFinite(m.now)) { this.now = m.now; this.at = performance.now(); }
    for (const id of m.del || []) this._drop(id);
    for (const q of m.all || m.add || []) this._take(q, m.all ? ALWAYS : (m.now || 0) - this.base);
  }

  _take(q, on) {
    const [id, k, x, y, z, r, a, t, c, by, w, ml] = q, old = this.items.get(id);
    const s = { id, k, x, y, z, r, a, t: t - this.base, c, by, w: w || 0, ml: ml || 0, on: old ? old.on : on, u: x, v: z, laid: null, dirty: true, holes: false };
    if (k === WALL) { s.u = a < 2 ? z : x; s.v = y; }
    if (old) {
      // (only washed, or wetted again: it lies as it did)
      if (old.laid && old.r === r && old.k === k && old.x === x && old.z === z) { s.laid = old.laid; s.dirty = false; s.holes = old.holes; }
    }
    const key = Math.floor(x / CELL) + ',' + Math.floor(z / CELL);
    let cell = this.cells.get(key);
    if (!cell) this.cells.set(key, cell = { key, i: Math.floor(x / CELL), k: Math.floor(z / CELL), ids: new Set(), dirty: true, mesh: null, shine: null, lit: 0 });
    s.cell = cell; cell.ids.add(id); cell.dirty = true;
    this.items.set(id, s);
  }

  _drop(id) {
    const s = this.items.get(id);
    if (!s) return;
    this.items.delete(id); s.cell.ids.delete(id); s.cell.dirty = true;
  }

  clear() {
    for (const c of this.cells.values()) this._free(c);
    this.cells.clear(); this.items.clear();
  }

  _free(c) {
    for (const m of [c.mesh, c.shine]) if (m && m.parent) m.parent.remove(m);
    if (c.mesh) c.mesh.geometry.dispose();
    c.mesh = c.shine = null;
  }

  dispose() { this.clear(); this._leave(); if (this.group.parent) this.group.parent.remove(this.group); }
  _leave() {
    if (this.world && this.world.listeners) { const i = this.world.listeners.indexOf(this._edit); if (i >= 0) this.world.listeners.splice(i, 1); }
    if (this.mat) { this.mat.under.dispose(); this.mat.shine.dispose(); }
    this.world = this.mat = null;
  }

  // a block has changed: whatever lies about there is laid anew
  _changed(x, y, z) {
    if (!this.items.size) return;
    for (let i = -1; i <= 1; i++) for (let k = -1; k <= 1; k++) {
      const c = this.cells.get((Math.floor(x / CELL) + i) + ',' + (Math.floor(z / CELL) + k));
      if (!c) continue;
      for (const id of c.ids) { const s = this.items.get(id); if (Math.abs(s.x - x - 0.5) < 4.2 && Math.abs(s.z - z - 0.5) < 4.2 && Math.abs(s.y - y) < 4) { s.dirty = true; c.dirty = true; } }
    }
  }

  // the world's own clock, as far as this browser knows it
  _clock() {
    const E = this.ars.game.env, c = E && E.clock, ms = performance.now();
    if (c && Number.isFinite(c.t)) { const run = c.paused ? 0 : (c.scale || 1); return Math.max(c.t + (ms - E.clockAt) / 1000 * run, this.now); }
    return this.now + (ms - this.at) / 1000;
  }

  update(dt) {
    const g = this.ars.game, w = g && g.world;
    if (!w || !w.materials || !w.materials.shared || !w.get) return;
    if (w !== this.world || !this.mat) { this._leave(); this.world = w; this.mat = materials(w.materials.shared); if (w.listeners) w.listeners.push(this._edit); for (const c of this.cells.values()) { this._free(c); c.dirty = true; } }
    if (!this.group.parent) this.ars.group.parent ? this.ars.group.parent.add(this.group) : this.ars.group.add(this.group);
    if (!this.items.size && this.cells.size) this.clear();
    this.group.visible = this.ars.gore() && this.items.size > 0;
    if (!this.group.visible) return;
    this.mat.u.uNow.value = this._clock() - this.base;
    this.t += dt;
    const p = g.player && g.player.pos || [0, 0, 0], start = performance.now();
    const near = [];
    for (const [key, c] of this.cells) {
      if (!c.ids.size) { this._free(c); this.cells.delete(key); continue; }
      const d = Math.hypot(Math.max(0, Math.abs((c.i + 0.5) * CELL - p[0]) - CELL / 2), Math.max(0, Math.abs((c.k + 0.5) * CELL - p[2]) - CELL / 2));
      if (c.mesh) { c.mesh.visible = d < FAR; c.shine.visible = d < SHINE; }
      if (d < FAR && c.dirty && this.t - (c.made || -9) > 0.12) near.push([d, c]);
    }
    near.sort((a, b) => a[0] - b[0]);
    for (const [, c] of near) { this._build(c); if (performance.now() - start > 3) break; }
    // what lay beyond the loaded world, and lamps that have been lit or put out since: seen to, a mesh at a time
    if (this.t > (this.again || 0)) {
      this.again = this.t + 1;
      const all = [...this.cells.values()], c = all[this.turn++ % all.length];
      if (c && !c.dirty) for (const id of c.ids) { const s = this.items.get(id); if (s.holes || this.t - c.made > 12) { c.dirty = true; if (s.holes) s.dirty = true; } }
    }
  }

  _build(c) {
    const w = this.world, rows = [], x0 = c.i * CELL, z0 = c.k * CELL, gx = x0 * N, gz = z0 * N;
    c.dirty = false; c.made = this.t;
    let lo = 1e9, hi = -1e9;
    for (const id of c.ids) {
      const s = this.items.get(id);
      if (s.dirty || !s.laid) { const L = lay(s, w); s.laid = L; s.holes = L.holes; s.dirty = false; }
      const { list, side } = s.laid, code = s.c + 4 * s.k, du = side === 1 || side === 2 ? gz : gx, dv = side ? 0 : gz, dh = side === 0 ? 0 : side < 3 ? x0 : z0;
      if (!list.length) continue;
      const out = side === 1 || side === 3 ? 0.4 : -0.4, l = side === 0 ? w.lightAt(s.x, s.y + 0.4, s.z) : side < 3 ? w.lightAt(s.x + out, s.y, s.z) : w.lightAt(s.x, s.y, s.z + out), lit = l[0] * 16 + l[1];
      for (const q of list) {
        const h = side === 0 ? q[6] : 0, a = side ? q[1] / N : h;
        if (a < lo) lo = a; if (side ? q[3] / N > hi : h > hi) hi = side ? q[3] / N : h;
        rows.push(q[0] - du, q[1] - dv, q[2] - du, q[3] - dv, q[6] - dh, side, q[5] > 0 && s.on > ALWAYS ? s.on + q[5] : s.on, q[4], s.t, code, s.w, lit);
      }
    }
    this._free(c);
    if (!rows.length) return;
    const n = rows.length / 12, R = new Float32Array(n * 4), H = new Float32Array(n * 4), A = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) for (let j = 0; j < 4; j++) { R[i * 4 + j] = rows[i * 12 + j]; H[i * 4 + j] = rows[i * 12 + 4 + j]; A[i * 4 + j] = rows[i * 12 + 8 + j]; }
    const geo = new THREE.InstancedBufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0]), 3));
    geo.setIndex([0, 1, 2, 0, 2, 3]);
    geo.setAttribute('aR', new THREE.InstancedBufferAttribute(R, 4)); geo.setAttribute('aH', new THREE.InstancedBufferAttribute(H, 4)); geo.setAttribute('aT', new THREE.InstancedBufferAttribute(A, 4));
    geo.instanceCount = n;
    geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(CELL / 2, (lo + hi) / 2, CELL / 2), Math.hypot(CELL * 0.71 + 3, (hi - lo) / 2 + 0.1));
    c.mesh = new THREE.Mesh(geo, this.mat.under); c.shine = new THREE.Mesh(geo, this.mat.shine);
    for (const [m, o] of [[c.mesh, -4], [c.shine, -3]]) { m.position.set(x0, 0, z0); m.renderOrder = o; m.matrixAutoUpdate = false; m.updateMatrix(); this.group.add(m); }
  }

  // somebody at it with a brush (sentient/ai/traces.py Scrub): what comes off it is water, and what is in the water
  scrub(m) {
    const p = m.p, d = p ? this.ars._distTo(p) : 99;
    if (d > 30) return;
    if (this.sound) this.sound(this.ars.game.audio, 'scrub', d, { k: 1 });
    if (d > 16 || !this.ars.gore()) return;
    const tint = [['#c98f8c', '#8a3b38'], ['#8d7f76', '#55443c'], ['#b6bf8e', '#7f8a4a'], ['#8fb4b8', '#355a62']][m.c || 0], wall = m.s === WALL;
    for (const [n, color] of [[2, tint[0]], [1 + Math.round(2 * (m.k ?? 1)), tint[1]]]) {
      this.ars.debris([p[0] + (Math.random() - 0.5) * 0.3, p[1] + 0.05, p[2] + (Math.random() - 0.5) * 0.3], { n, color, size: 0.02, dir: [0, wall ? 0 : 0.8, 0], push: 0.5, speed: 0.45, life: 0.45 });
    }
  }
}

// The Hollow devices' geometry kit (CLIENT 1 and 12.1 C0a): pure helpers that make a device's parts in metres, in the
// kind's own frame - boxes, cylinders, spheres, tori, lathes and tubes, their texture coordinates in metres (the rib
// patterns keep one pitch on every part), placed by xf and merged into one geometry per part and material - and the small
// value helpers the kinds share: numbers read safely, a glow moved toward its target by at most a step, colours as the
// device shaders take them, a seeded random source and a string hash (a device looks the same in every browser).
// Nothing here makes a scene object or reads the world.
import * as THREE from 'three';
import { clamp } from '../util.js';
import { TAU, HIVE_GLOW } from './anchors.js';

// ------------------------------------------------------------------------------------------------- values and colours
// world up (read only: what spans and turns are measured from)
export const UP = new THREE.Vector3(0, 1, 0);
// a number from a tile or a state (d when it is not a finite one), and the same clamped to 0..1
export const num = (v, d = 0) => (typeof v === 'number' && Number.isFinite(v) ? v : d);
export const c01 = (v, d = 0) => clamp(num(v, d));
const HEX = /^#[0-9a-fA-F]{6}$/;
// a value moved toward its target by at most `max` (a glow never jumps)
export const toward = (cur, want, max) => (Math.abs(want - cur) <= max ? want : cur + Math.sign(want - cur) * max);

// '#rrggbb' as written straight to the screen (these shaders draw sRGB values, like the terrain's)
export function setHex(col, hex, fb = HIVE_GLOW) {
  const s = typeof hex === 'string' && HEX.test(hex) ? hex : fb;
  col.setRGB(parseInt(s.slice(1, 3), 16) / 255, parseInt(s.slice(3, 5), 16) / 255, parseInt(s.slice(5, 7), 16) / 255, THREE.LinearSRGBColorSpace);
  return col;
}
export const rawCol = (r, g, b) => new THREE.Color().setRGB(r, g, b, THREE.LinearSRGBColorSpace);
export const hexCol = (hex) => setHex(new THREE.Color(), hex);
// a small seeded random source (a device looks the same in every browser)
export function seeded(seed) {
  let a = (seed | 0) ^ 0x9e3779b9;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export function hashKey(s) { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return h >>> 0; }

// ------------------------------------------------------------------------------------------------- geometry kit (metres)
export const V3 = (p) => new THREE.Vector3(p[0], p[1], p[2]);
export function xf(g, pos = [0, 0, 0], rot = [0, 0, 0], scl = [1, 1, 1]) {
  g.applyMatrix4(new THREE.Matrix4().compose(V3(pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(rot[0], rot[1], rot[2])), V3(scl)));
  return g;
}
// texture coordinates in metres (the rib patterns keep one pitch on every part)
export function uvm(g, su, sv) {
  const a = g.attributes.uv;
  if (a) for (let i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * su, a.getY(i) * sv);
  return g;
}
export function box(w, h, d, pos, rot) {
  const g = new THREE.BoxGeometry(w, h, d), a = g.attributes.uv;
  const sz = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];                 // +x -x +y -y +z -z
  for (let i = 0; i < a.count; i++) { const f = sz[Math.floor(i / 4)] || [1, 1]; a.setXY(i, a.getX(i) * f[0], a.getY(i) * f[1]); }
  return xf(g, pos, rot);
}
export const cyl = (rt, rb, h, seg, pos, rot, open = false, ts = 0, tl = TAU) =>
  xf(uvm(new THREE.CylinderGeometry(rt, rb, h, seg, 1, open, ts, tl), TAU * Math.max(rt, rb), h), pos, rot);
export const sph = (r, pos, scl, ws = 12, hs = 9) => xf(uvm(new THREE.SphereGeometry(r, ws, hs), TAU * r, Math.PI * r), pos, [0, 0, 0], scl);
export const torus = (r, t, pos, rot, rs = 6, ts = 24, arc = TAU) => xf(uvm(new THREE.TorusGeometry(r, t, rs, ts, arc), r * arc, TAU * t), pos, rot);
export function lathe(profile, seg = 20) {
  const pts = profile.map((p) => new THREE.Vector2(p[0], p[1]));
  let len = 0, rmax = 0;
  for (let i = 1; i < pts.length; i++) len += pts[i].distanceTo(pts[i - 1]);
  for (const p of pts) rmax = Math.max(rmax, p.x);
  return uvm(new THREE.LatheGeometry(pts, seg), TAU * rmax, len);
}
// a tube along a smooth path: r0 -> r1 (or r(t)), knuckles every `knot` metres (bone), caps to close the ends
export function tube(pts, r0, r1 = r0, o = {}) {
  const curve = new THREE.CatmullRomCurve3(pts.map(V3), false, 'centripetal');
  const len = curve.getLength();
  const segs = o.segs || Math.max(4, Math.min(64, Math.round(len * 12)));
  const radial = o.radial || 7;
  const fr = curve.computeFrenetFrames(segs, false);
  const P = new THREE.Vector3();
  const pos = [], nor = [], uv = [], idx = [];
  const rOf = (t) => {
    let r = typeof r0 === 'function' ? r0(t) : r0 + (r1 - r0) * t;
    if (o.knot) r *= 1 + 0.16 * Math.pow(Math.max(0, Math.cos(t * len / o.knot * TAU)), 10);
    return r;
  };
  const rr = typeof r0 === 'function' ? r0(0.5) : Math.max(r0, r1);
  for (let i = 0; i <= segs; i++) {
    const t = i / segs, r = rOf(t), N = fr.normals[i], B = fr.binormals[i];
    curve.getPointAt(t, P);
    for (let j = 0; j <= radial; j++) {
      const a = j / radial * TAU, ca = Math.cos(a), sa = Math.sin(a);
      const nx = ca * N.x + sa * B.x, ny = ca * N.y + sa * B.y, nz = ca * N.z + sa * B.z;
      pos.push(P.x + nx * r, P.y + ny * r, P.z + nz * r);
      nor.push(nx, ny, nz);
      uv.push(j / radial * TAU * rr, t * len);
    }
  }
  for (let i = 0; i < segs; i++) for (let j = 0; j < radial; j++) {
    const a = i * (radial + 1) + j, b = a + radial + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1);
  }
  if (o.cap) {
    for (const [i, s] of [[0, -1], [segs, 1]]) {
      const T = fr.tangents[i], c = pos.length / 3;
      curve.getPointAt(i / segs, P);
      pos.push(P.x, P.y, P.z); nor.push(T.x * s, T.y * s, T.z * s); uv.push(0, 0);
      const r = rOf(i / segs), N = fr.normals[i], B = fr.binormals[i];
      for (let j = 0; j <= radial; j++) {
        const a = j / radial * TAU, ca = Math.cos(a), sa = Math.sin(a);
        pos.push(P.x + (ca * N.x + sa * B.x) * r, P.y + (ca * N.y + sa * B.y) * r, P.z + (ca * N.z + sa * B.z) * r);
        nor.push(T.x * s, T.y * s, T.z * s); uv.push(ca * r, sa * r);
      }
      for (let j = 0; j < radial; j++) { if (s > 0) idx.push(c, c + 1 + j, c + 2 + j); else idx.push(c, c + 2 + j, c + 1 + j); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}
// one geometry from many (position, normal, uv; the parts disposed)
export function merge(list) {
  list = list.filter(Boolean);
  let nv = 0, ni = 0;
  for (const g of list) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2);
  const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let vo = 0, io = 0;
  for (const g of list) {
    const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
    pos.set(p.array, vo * 3);
    if (n) nor.set(n.array, vo * 3);
    if (u) uv.set(u.array, vo * 2);
    if (g.index) { const a = g.index.array; for (let i = 0; i < a.length; i++) idx[io + i] = a[i] + vo; io += a.length; }
    else { for (let i = 0; i < p.count; i++) idx[io + i] = vo + i; io += p.count; }
    vo += p.count;
    g.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeBoundingSphere();
  return g;
}
// a mirrored pair (x -> -x): ribs on both sides
export const pair = (fn) => [fn(1), fn(-1)];
// a point on an upright ellipsoid (polar angle from the top, azimuth from +x toward +z)
export const ell = (c, r, pol, az) => [c[0] + r[0] * Math.sin(pol) * Math.cos(az), c[1] + r[1] * Math.cos(pol), c[2] + r[2] * Math.sin(pol) * Math.sin(az)];

// ================================================================================================= the part library
// (CLIENT 1) One vocabulary for every kind, so the factory's machines share geometry, materials and programs. Every
// generator is pure (no scene object, no randomness but seeded(seed)) and returns a BufferGeometry - or a small object of
// them for parts that move or draw apart - in metres, in the kind's own frame (origin the anchor cell's floor centre, -z
// the way it faces, +x its right), uv in metres (u round a section, v along a part: the lit shaders draw ribs at uRib a
// metre of v), and where an animated shader needs them up to four float attributes:
//   aT  the place along the part's main axis, 0..1 (metres where a generator says so: cables, conduits)
//   aW  how much the vertex moves in a deformation: 1 on a free membrane, 0 at a seam, a pinch or a root
//   aR  across a tube's section, -1 inner .. +1 outer (the fluid's bands); the radial fraction of a sac
//   aK  a whole number: a rib's, a vertebra's, a plate's or a strand's index (per-piece phases, rigid skinning)
// o.q is the quality (1 near; a kind's far part asks 0.45): counts become max(least, round(n * q)). mergeX joins parts
// that carry custom attributes (merge, above, keeps only position, normal and uv).

const clampI = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const qn = (n, q, least = 3) => Math.max(least, Math.round(n * (q === undefined ? 1 : q)));
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const ATTRS = ['aT', 'aW', 'aR', 'aK'];
// flat arrays a generator fills, made into one indexed geometry
function acc(...extra) { const a = { pos: [], nor: [], uv: [], idx: [] }; for (const k of extra) a[k] = []; return a; }
function toGeo(a, compact = false) {
  if (compact) {                                            // keep only the vertices some triangle uses
    const n0 = a.pos.length / 3, map = new Int32Array(n0).fill(-1), b = { pos: [], nor: [], uv: [], idx: [] };
    for (const k of ATTRS) if (a[k] && a[k].length === n0) b[k] = [];
    for (const v of a.idx) if (map[v] < 0) {
      map[v] = b.pos.length / 3;
      b.pos.push(a.pos[v * 3], a.pos[v * 3 + 1], a.pos[v * 3 + 2]); b.nor.push(a.nor[v * 3], a.nor[v * 3 + 1], a.nor[v * 3 + 2]); b.uv.push(a.uv[v * 2], a.uv[v * 2 + 1]);
      for (const k of ATTRS) if (b[k]) b[k].push(a[k][v]);
    }
    b.idx = a.idx.map((v) => map[v]);
    a = b;
  }
  const g = new THREE.BufferGeometry(), nv = a.pos.length / 3;
  g.setAttribute('position', new THREE.Float32BufferAttribute(a.pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(a.nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(a.uv, 2));
  for (const k of ATTRS) if (a[k] && a[k].length === nv) g.setAttribute(k, new THREE.Float32BufferAttribute(a[k], 1));
  g.setIndex(new THREE.BufferAttribute(nv > 65535 ? new Uint32Array(a.idx) : new Uint16Array(a.idx), 1));
  g.computeBoundingSphere();
  return g;
}
// a grid of (rows x (cols + 1)) vertices already pushed from `base`: two triangles a quad (the sweep's winding)
function gridIdx(a, base, rows, cols) {
  for (let i = 0; i + 1 < rows; i++) for (let j = 0; j < cols; j++) {
    const v = base + i * (cols + 1) + j, w = v + cols + 1;
    a.idx.push(v, v + 1, w, w, v + 1, w + 1);
  }
}
// every vertex of a geometry given a custom attribute's constant value (when it has none)
export function withAttr(g, name, value) {
  const n = g.attributes.position.count;
  if (!g.attributes[name]) g.setAttribute(name, new THREE.Float32BufferAttribute(new Float32Array(n).fill(value), 1));
  return g;
}
// one geometry from many, keeping each of aT aW aR aK that any of them has (0 where one lacks it); the parts disposed
export function mergeX(list) {
  list = list.filter(Boolean);
  let nv = 0, ni = 0;
  const has = ATTRS.filter((k) => list.some((g) => g.attributes[k]));
  for (const g of list) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2);
  const ex = has.map(() => new Float32Array(nv));
  const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let vo = 0, io = 0;
  for (const g of list) {
    const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
    pos.set(p.array, vo * 3);
    if (n) nor.set(n.array, vo * 3);
    if (u) uv.set(u.array, vo * 2);
    has.forEach((k, i) => { if (g.attributes[k]) ex[i].set(g.attributes[k].array, vo); });
    if (g.index) { const a = g.index.array; for (let i = 0; i < a.length; i++) idx[io + i] = a[i] + vo; io += a.length; }
    else { for (let i = 0; i < p.count; i++) idx[io + i] = vo + i; io += p.count; }
    vo += p.count;
    g.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  has.forEach((k, i) => g.setAttribute(k, new THREE.BufferAttribute(ex[i], 1)));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeBoundingSphere();
  return g;
}

// ------------------------------------------------------------------------------------------------- paths and profiles
// an arc round `axis` ('x', 'y' or 'z') through c, radius r, from angle a0 to a1 (n + 1 points; angle 0 on +x for 'y'
// and 'z', +y for 'x')
export function pathArc(c, r, a0, a1, n = 16, axis = 'y') {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const a = a0 + (a1 - a0) * i / n, ca = Math.cos(a) * r, sa = Math.sin(a) * r;
    out.push(axis === 'y' ? [c[0] + ca, c[1], c[2] + sa] : axis === 'z' ? [c[0] + ca, c[1] + sa, c[2]] : [c[0], c[1] + ca, c[2] + sa]);
  }
  return out;
}
// a helix rising h about the vertical through c
export function pathHelix(c, r, h, turns = 1, n = 32) {
  const out = [];
  for (let i = 0; i <= n; i++) { const t = i / n, a = t * turns * TAU; out.push([c[0] + Math.cos(a) * r, c[1] + t * h, c[2] + Math.sin(a) * r]); }
  return out;
}
// a hanging line from a to b, sagging `sag` metres at its middle (a parabola: a catenary's look at these spans)
export function pathCatenary(a, b, sag = 0.2, n = 12) {
  const out = [];
  for (let i = 0; i <= n; i++) { const t = i / n; out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t), a[2] + (b[2] - a[2]) * t]); }
  return out;
}
// n points on a level circle of radius r at height y (angle 0 on +x, turning toward +z)
export function ringPoints(n, r, y = 0) { const out = []; for (let i = 0; i < n; i++) { const a = i / n * TAU; out.push([Math.cos(a) * r, y, Math.sin(a) * r]); } return out; }
// section profiles for sweep (functions of the angle round the section): flattened to an ellipse, or ridged lengthwise
export const FLAT = (k) => (a) => [Math.cos(a), k * Math.sin(a)];
export function RIBBED(n, amp) {
  const f = (a) => { const m = 1 + amp * (Math.pow(0.5 + 0.5 * Math.cos(n * a), 3) - 0.3); return [Math.cos(a) * m, Math.sin(a) * m]; };
  f.least = n * 4;
  return f;
}
// n copies of a part, each turned about y by i/n of a turn (fn(i, angle) makes the part at angle 0)
export function around(n, fn) { const out = []; for (let i = 0; i < n; i++) { const a = i / n * TAU; const g = fn(i, a); if (g) out.push(g.rotateY(-a)); } return out; }

// ------------------------------------------------------------------------------------------------- frames and the sweep
// points and rotation-minimising frames along a smooth path at the arc-length fractions ts: the first normal is `up`
// made square to the first tangent, then carried along by the turn between successive tangents (parallel transport -
// never Frenet frames, which flip where a path changes its bend); a closed path's leftover twist is spread along it so
// its last frame meets its first. o: closed, up, roll (turns every frame about its tangent), curve (a prebuilt one)
// a closed path's points without the last one when it repeats the first (pathArc of a whole turn ends where it began)
function openClosed(path, closed) {
  if (!closed || path.length < 3) return path;
  const a = path[0], b = path[path.length - 1];
  return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 1e-6 ? path.slice(0, -1) : path;
}
export function frames(path, ts, o = {}) {
  path = openClosed(path, o.closed);
  const curve = o.curve || new THREE.CatmullRomCurve3(path.map(V3), !!o.closed, 'centripetal');
  const len = Math.max(1e-6, curve.getLength());
  const P = [], T = [], N = [], B = [];
  for (const t of ts) { const u = clamp(t); P.push(curve.getPointAt(u)); T.push(curve.getTangentAt(u).normalize()); }
  const up = V3(o.up || [0, 1, 0]);
  const n0 = up.clone().addScaledVector(T[0], -up.dot(T[0]));
  if (n0.lengthSq() < 1e-8) n0.set(Math.abs(T[0].z) < 0.9 ? 0 : 1, 0, Math.abs(T[0].z) < 0.9 ? 1 : 0).addScaledVector(T[0], -(Math.abs(T[0].z) < 0.9 ? T[0].z : T[0].x));
  N.push(n0.normalize());
  const ax = new THREE.Vector3(), qq = new THREE.Quaternion();
  for (let i = 1; i < ts.length; i++) {
    const a = T[i - 1], b = T[i], n = N[i - 1].clone();
    ax.crossVectors(a, b);
    const s = ax.length();
    if (s > 1e-9) n.applyQuaternion(qq.setFromAxisAngle(ax.multiplyScalar(1 / s), Math.atan2(s, a.dot(b))));
    N.push(n.addScaledVector(b, -n.dot(b)).normalize());
  }
  if (o.closed && ts.length > 2) {
    const last = N[N.length - 1], ang = Math.atan2(new THREE.Vector3().crossVectors(last, N[0]).dot(T[0]), last.dot(N[0]));
    for (let i = 1; i < N.length; i++) N[i].applyAxisAngle(T[i], ang * ts[i]);
  }
  for (let i = 0; i < ts.length; i++) {
    if (o.roll) N[i].applyAxisAngle(T[i], o.roll);
    B.push(new THREE.Vector3().crossVectors(T[i], N[i]));
  }
  return { P, T, N, B, len, curve };
}
// The sweep (CLIENT 1.1): a tube along a smooth path, radius r (a number, or r(t) with t 0..1 along its length).
// o: segs (per metre, 12; 4..96 in all unless nseg, or ts: the fractions to put rings at), radial (7), cap (close both
// ends), closed (a ring), twist (radians a metre), profile (FLAT(k), RIBBED(n, a), a function of the angle, or an array of
// [x, y] points round the section), knot (a knuckle every `knot` metres), up, roll, aT ('frac' | 'metres'), aW ((t, f)
// => weight; 1 on the sides, 0 on caps), aR (true: the section's x, -1..1), aK (a constant). Normals lean with the
// radius's change along the path, so cones and bulbs light right. Vertices: (rings) x (radial + 1), + caps.
export function sweep(path, r, o = {}) {
  const q = o.q === undefined ? 1 : o.q;
  path = openClosed(path, o.closed);
  const curve = new THREE.CatmullRomCurve3(path.map(V3), !!o.closed, 'centripetal');
  const len = Math.max(1e-6, curve.getLength());
  let ts = o.ts;
  if (!ts) {
    const nseg = o.nseg ? Math.max(1, Math.round(o.nseg)) : clampI(Math.round(len * (o.segs || 12) * q), 4, o.maxSegs || 96);
    ts = [];
    for (let i = 0; i <= nseg; i++) ts.push(i / nseg);
  }
  const F = frames(path, ts, { closed: o.closed, up: o.up, roll: o.roll, curve });
  const prof = o.profile, arr = Array.isArray(prof) ? prof : null;
  const radial = arr ? arr.length : Math.max(qn(o.radial || 7, q, 3), typeof prof === 'function' && prof.least ? qn(prof.least, q, 3) : 0);
  const sec = [];
  for (let j = 0; j <= radial; j++) {
    const a = j / radial * TAU;
    let p, p0, p1;
    if (arr) { p = arr[j % radial]; p0 = arr[(j - 1 + radial) % radial]; p1 = arr[(j + 1) % radial]; }
    else if (prof) { p = prof(a); p0 = prof(a - 1e-3); p1 = prof(a + 1e-3); }
    else { p = [Math.cos(a), Math.sin(a)]; p0 = p1 = null; }
    let nx = p[0], ny = p[1];
    if (p0) { const tx = p1[0] - p0[0], ty = p1[1] - p0[1], l = Math.hypot(tx, ty) || 1; nx = ty / l; ny = -tx / l; }
    sec.push([p[0], p[1], nx, ny]);
  }
  const rr = typeof r === 'function' ? r : () => r;
  const rOf = (t) => { let v = rr(t); if (o.knot) v *= 1 + 0.16 * Math.pow(Math.max(0, Math.cos(t * len / o.knot * TAU)), 10); return v; };
  const meanR = Math.max(1e-4, (rOf(0) + rOf(0.25) + rOf(0.5) + rOf(0.75) + rOf(1)) / 5);
  const a = acc('aT', 'aW', 'aK', ...(o.aR ? ['aR'] : []));
  const k = o.aK || 0, metres = o.aT === 'metres', V = new THREE.Vector3(), Nn = new THREE.Vector3();
  for (let i = 0; i < ts.length; i++) {
    const t = ts[i], s = t * len, P = F.P[i], T = F.T[i], N = F.N[i], B = F.B[i], rad = rOf(t);
    const t0 = Math.max(0, t - 2e-3), t1 = Math.min(1, t + 2e-3), dr = (rOf(t1) - rOf(t0)) / Math.max(1e-6, (t1 - t0) * len);
    const tw = (o.twist || 0) * s, ct = Math.cos(tw), st = Math.sin(tw);
    for (let j = 0; j <= radial; j++) {
      const c = sec[j], px = c[0] * ct - c[1] * st, py = c[0] * st + c[1] * ct, nx = c[2] * ct - c[3] * st, ny = c[2] * st + c[3] * ct;
      V.copy(P).addScaledVector(N, px * rad).addScaledVector(B, py * rad);
      Nn.copy(N).multiplyScalar(nx).addScaledVector(B, ny).addScaledVector(T, -dr * (px * nx + py * ny)).normalize();
      a.pos.push(V.x, V.y, V.z); a.nor.push(Nn.x, Nn.y, Nn.z); a.uv.push(j / radial * TAU * meanR, s);
      a.aT.push(metres ? s : t); a.aW.push(o.aW ? o.aW(t, j / radial) : 1); a.aK.push(k);
      if (o.aR) a.aR.push(px);
    }
  }
  gridIdx(a, 0, ts.length, radial);
  if (o.cap && !o.closed) {
    for (const [i, sg] of [[0, -1], [ts.length - 1, 1]]) {
      const P = F.P[i], T = F.T[i], N = F.N[i], B = F.B[i], rad = rOf(ts[i]), c0 = a.pos.length / 3, tw = (o.twist || 0) * ts[i] * len;
      a.pos.push(P.x, P.y, P.z); a.nor.push(T.x * sg, T.y * sg, T.z * sg); a.uv.push(0, 0);
      a.aT.push(metres ? ts[i] * len : ts[i]); a.aW.push(0); a.aK.push(k); if (o.aR) a.aR.push(0);
      for (let j = 0; j <= radial; j++) {
        const c = sec[j], px = c[0] * Math.cos(tw) - c[1] * Math.sin(tw), py = c[0] * Math.sin(tw) + c[1] * Math.cos(tw);
        V.copy(P).addScaledVector(N, px * rad).addScaledVector(B, py * rad);
        a.pos.push(V.x, V.y, V.z); a.nor.push(T.x * sg, T.y * sg, T.z * sg); a.uv.push(px * rad, py * rad);
        a.aT.push(metres ? ts[i] * len : ts[i]); a.aW.push(0); a.aK.push(k); if (o.aR) a.aR.push(px);
      }
      for (let j = 0; j < radial; j++) { if (sg > 0) a.idx.push(c0, c0 + 1 + j, c0 + 2 + j); else a.idx.push(c0, c0 + 2 + j, c0 + 1 + j); }
    }
  }
  return toGeo(a);
}
// a lathe (a profile [[r, y], ...] turned round y) with smooth normals from the profile itself (a repeated point makes a
// crease), uv in metres (u round, v along the profile), aT the height fraction (o.aT 'arc': along the profile), aW (f)
// => weight along the profile (default 1); o.seg (20), o.arc (a full turn), o.a0 (where the turn starts)
export function latheX(profile, o = {}) {
  const q = o.q === undefined ? 1 : o.q, seg = qn(o.seg || 20, q, 4), arc = o.arc || TAU, a0 = o.a0 || 0, m = profile.length;
  let ymin = Infinity, ymax = -Infinity, rmax = 0;
  const arcl = [0];
  for (let i = 0; i < m; i++) { ymin = Math.min(ymin, profile[i][1]); ymax = Math.max(ymax, profile[i][1]); rmax = Math.max(rmax, profile[i][0]); }
  for (let i = 1; i < m; i++) arcl.push(arcl[i - 1] + Math.hypot(profile[i][0] - profile[i - 1][0], profile[i][1] - profile[i - 1][1]));
  const total = arcl[m - 1] || 1, a = acc('aT', 'aW', 'aK');
  for (let i = 0; i < m; i++) {
    const p = profile[i];
    let pp = i > 0 ? profile[i - 1] : null, pn = i + 1 < m ? profile[i + 1] : null;
    if (pp && pp[0] === p[0] && pp[1] === p[1]) pp = null;
    if (pn && pn[0] === p[0] && pn[1] === p[1]) pn = null;
    const ta = pp || p, tb = pn || p;
    let tr = tb[0] - ta[0], ty = tb[1] - ta[1];
    const l = Math.hypot(tr, ty) || 1; tr /= l; ty /= l;
    const nr = ty, ny = -tr, f = arcl[i] / total;
    for (let j = 0; j <= seg; j++) {
      const ang = a0 + j / seg * arc, sn = Math.sin(ang), cs = Math.cos(ang);
      a.pos.push(p[0] * sn, p[1], p[0] * cs); a.nor.push(nr * sn, ny, nr * cs); a.uv.push(j / seg * arc * rmax, arcl[i]);
      a.aT.push(o.aT === 'arc' ? f : (p[1] - ymin) / Math.max(1e-6, ymax - ymin)); a.aW.push(o.aW ? o.aW(f, i) : 1); a.aK.push(o.aK || 0);
    }
  }
  gridIdx(a, 0, m, seg);
  return toGeo(a);
}

// ------------------------------------------------------------------------------------------------- the generators (CLIENT 1.2)
// a trachea or a ribbed hose: rings of cartilage (r * (1 + ribAmp * cos^ribSharp) at `ribs` a metre, a whole number of
// them so a ring closes each end), aW 0 on the rings and 1 between (a breath bulges the soft walls, never the rings)
export function ribTube(path, r, o = {}) {
  const q = o.q === undefined ? 1 : o.q, ribs = o.ribs || 6, amp = o.ribAmp === undefined ? 0.14 : o.ribAmp, sharp = o.ribSharp || 8;
  const len = new THREE.CatmullRomCurve3(openClosed(path, o.closed).map(V3), !!o.closed, 'centripetal').getLength();
  const nr = Math.max(1, Math.round(len * ribs)), per = Math.max(2, Math.round(4 * q));
  const ring = (t) => Math.pow(Math.max(0, Math.cos(TAU * t * nr)), sharp);
  const base = typeof r === 'function' ? r : () => r;
  return sweep(path, (t) => base(t) * (1 + amp * ring(t)), Object.assign({}, o, { nseg: o.nseg || nr * per, ts: undefined, aW: o.aW || ((t) => 1 - ring(t)) }));
}
// one vertebra standing on +y: a waisted body, the neural ring behind it (the foramen along y), the spinous process
// reaching back (+z) and down, two transverse processes to the sides; aK 0
export function vertebra(o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = o.r || 0.09, h = o.h || 0.07, proc = o.proc || 0.12, trans = o.trans || 0.1;
  const body = latheX([[0, -h / 2], [r * 0.82, -h / 2], [r * 0.97, -h * 0.4], [r * 0.84, 0], [r * 0.97, h * 0.4], [r * 0.82, h / 2], [0, h / 2]], { seg: 12, q });
  const ringR = r * 0.52, tubeR = r * 0.15, cz = r * 0.86 + ringR;
  const ring = sweep(pathArc([0, 0, cz], ringR, 0, TAU, 12), tubeR, { closed: true, radial: 5, nseg: qn(12, q, 6), q });
  const spine = sweep([[0, h * 0.1, cz + ringR * 0.8], [0, -h * 0.3, cz + ringR + proc * 0.55], [0, -h * 0.85, cz + ringR + proc]], (t) => r * (0.24 - 0.13 * t), { radial: 5, nseg: qn(4, q, 2), cap: true, q });
  const sides = [-1, 1].map((sx) => sweep([[sx * r * 0.62, h * 0.05, r * 0.72], [sx * (r + trans * 0.55), h * 0.12, r * 0.82], [sx * (r + trans), h * 0.02, r * 0.95]],
    (t) => r * (0.2 - 0.07 * t + 0.06 * Math.exp(-(((t - 1) / 0.15) ** 2))), { radial: 5, nseg: qn(4, q, 2), cap: true, q }));
  return mergeX([body, ring, spine, ...sides].map((g) => withAttr(withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0)));
}
// vertebrae along a path, each turned to the path's frame (its +y the path's way, its back - +z - toward o.back's side),
// scaled by scale(t), aK its index; aT its place along the path
export function vertebralArch(path, o = {}) {
  const q = o.q === undefined ? 1 : o.q, pitch = o.pitch || 0.16, scale = o.scale || (() => 1);
  const len = new THREE.CatmullRomCurve3(path.map(V3), false, 'centripetal').getLength();
  // spaced by their own size (a spine tapering toward its end stays stacked), stretched to end where the path ends
  const st = [0];
  while (st.length < 400) { const last = st[st.length - 1], nx = last + pitch * Math.max(0.05, scale(Math.min(1, last / len))); if (nx > len + pitch * 0.3) break; st.push(nx); }
  const n = st.length, ts = st.map((v) => (n === 1 ? 0.5 : v / st[n - 1]));
  const F = frames(path, ts, { up: o.back || [0, 0, 1], roll: o.roll || 0 });
  const sMid = Math.max(0.05, scale(0.5)), r = (o.vert && o.vert.r) || 0.09;
  const proto = vertebra(Object.assign({ q, r, h: Math.min(r * 1.4, Math.max(r * 0.45, 0.62 * pitch / sMid)), proc: r * 1.5, trans: r * 1.25 }, o.vert || {}));
  const list = [], m = new THREE.Matrix4(), S = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    const g = proto.clone(), s = scale(ts[i]);
    // columns: x = N x T (its side), y = T (along), z = N (its back)
    const X = new THREE.Vector3().crossVectors(F.T[i], F.N[i]);
    m.makeBasis(X, F.T[i], F.N[i]).scale(S.set(s, s, s)).setPosition(F.P[i]);
    g.applyMatrix4(m);
    g.attributes.aK.array.fill(i); g.attributes.aT.array.fill(ts[i]);
    list.push(g);
  }
  proto.dispose();
  return mergeX(list);
}
// a ribcage: n pairs of ribs swept from a spine round an elliptical section w x d, each leaving a front gap of `open`
// radians and flaring outward toward its tip; barrel-shaped (the middle ribs widest), each sloping down toward the front;
// axis 'z' lays it on its back (the spine along z on the floor's side, the ribs rising round a trough or over a bed).
// Bone: one geometry (ribs aK = rib index, the spine's vertebrae after them)
export function ribCage(o = {}) {
  const q = o.q === undefined ? 1 : o.q, h = o.h || 1.8, w = o.w || 1.0, d = o.d || 0.8, n = o.n || 6;
  const open = o.open === undefined ? 0.9 : o.open, r0 = o.r0 || 0.045, r1 = o.r1 || 0.014, flare = o.flare === undefined ? 0.25 : o.flare;
  const rnd = seeded(o.seed || 1), list = [], m = Math.max(5, qn(10, q, 5));
  for (let i = 0; i < n; i++) {
    const u = (i + 0.5) / n, y = 0.06 * h + u * h * 0.88, barrel = 0.66 + 0.34 * Math.sin(Math.PI * Math.min(1, u * 1.15));
    // each rib rises a little out of the spine, then sweeps down and forward (a rib falls over a rib's spacing or more
    // on its way round: seen from the side the ribs are slanting lines, from the front chevrons - never a coil)
    const wi = w / 2 * barrel, di = d / 2 * (0.8 + 0.2 * barrel), end = Math.PI - open / 2, drop = h / n * (1.05 + 0.3 * rnd());
    for (const sx of [-1, 1]) {
      const pts = [];
      for (let k = 0; k <= m; k++) {
        const f = k / m, ph = 0.1 + f * (end - 0.1), fl = 1 + flare * sstep(0.62, 1, f) * (f * f);
        pts.push([sx * Math.sin(ph) * wi * fl, y + drop * 0.18 * Math.sin(Math.min(1, f * 2.5) * Math.PI) - drop * Math.pow(f, 1.6), Math.cos(ph) * di * fl]);
      }
      pts.unshift([0, y + 0.01, di + 0.02]);
      list.push(sweep(pts, (t) => r0 + (r1 - r0) * Math.pow(t, 0.8), { profile: FLAT(0.58), radial: 6, segs: 10, cap: true, aK: i, q, up: [0, 1, 0] }));
    }
  }
  if (o.sternum) list.push(sweep([[0, 0.1 * h, -d / 2 * 0.86], [0, 0.55 * h, -d / 2 * 0.95], [0, 0.92 * h, -d / 2 * 0.8]], r0 * 0.8, { profile: FLAT(0.4), radial: 6, cap: true, q, aK: n }));
  if (o.spine !== false) {
    const sp = vertebralArch([[0, 0, d / 2 + 0.02], [0, h / 2, d / 2 + 0.05], [0, h, d / 2 + 0.02]], { pitch: Math.max(0.1, r0 * 3.4), scale: () => r0 / 0.045 * 0.9, q, back: [0, 0, 1] });
    const k = sp.attributes.aK.array;
    for (let i = 0; i < k.length; i++) k[i] += n + 1;
    list.push(sp);
  }
  const g = mergeX(list.map((x) => withAttr(withAttr(withAttr(x, 'aT', 0), 'aW', 0), 'aR', 0)));
  if (o.axis === 'z') g.rotateX(Math.PI / 2).translate(0, d / 2 + 0.06, -h / 2);
  return g;
}
// a membrane sac: an ellipsoid with lobes [[polar, azimuth, amp, width], ...] and pinches [[height fraction, depth], ...];
// aT the height fraction (0 bottom), aW 1 free and 0 at a pinch or the top stalk, aR the distance from the axis over the
// widest radius. With o.veins > 0 it returns {sac, veins}: thin tubes wandering over it (seeded), for a lit overlay
export function sac(o = {}) {
  const q = o.q === undefined ? 1 : o.q, R0 = o.r && o.r.length >= 3 ? o.r : [0.3, 0.4, 0.3], c = o.c || [0, 0, 0], lobes = o.lobes || [], pinch = o.pinch || [];
  const R = [0, 1, 2].map((k) => Math.max(0, num(R0[k], 0.3)));          // (a zero or junk size: a point, never NaN)
  const seg = qn(o.seg || 20, q, 6), ring = qn(o.ring || 14, q, 5), stalk = o.stalk === undefined ? 0.12 : o.stalk;
  const mod = (pol, az) => {
    let m = 1;
    for (const L of lobes) {
      const cd = Math.cos(pol) * Math.cos(L[0]) + Math.sin(pol) * Math.sin(L[0]) * Math.cos(az - L[1]);
      m += L[2] * Math.exp(-((Math.acos(clamp(cd, -1, 1)) / (L[3] || 0.5)) ** 2));
    }
    const hf = 1 - pol / Math.PI;
    for (const P of pinch) m -= P[1] * Math.exp(-(((hf - P[0]) / 0.07) ** 2));
    return Math.max(0.05, m);
  };
  const sq = o.sq || [1, 1], spw = (v, e) => (e === 1 ? v : Math.sign(v) * Math.pow(Math.abs(v), e));
  const at = (pol, az, out) => {
    const k = mod(pol, az), sp = spw(Math.sin(pol), sq[1]);
    out.set(c[0] + R[0] * sp * spw(Math.cos(az), sq[0]) * k, c[1] + R[1] * spw(Math.cos(pol), sq[1]) * k, c[2] + R[2] * sp * spw(Math.sin(az), sq[0]) * k);
    return out;
  };
  const a = acc('aT', 'aW', 'aR', 'aK'), p = new THREE.Vector3(), pa = new THREE.Vector3(), pb = new THREE.Vector3(), pc = new THREE.Vector3(), pd = new THREE.Vector3(), n = new THREE.Vector3();
  const rmax = Math.max(R[0], R[2], 1e-6), perim = TAU * (R[0] + R[2]) / 2;
  for (let i = 0; i <= ring; i++) {
    const pol = i / ring * Math.PI, hf = 1 - pol / Math.PI;
    let w = stalk > 0 ? sstep(0, stalk, pol / Math.PI) : 1;
    for (const P of pinch) w *= 1 - 0.95 * Math.exp(-(((hf - P[0]) / 0.06) ** 2));
    for (let j = 0; j <= seg; j++) {
      const az = j / seg * TAU, e = 1e-3, pe = clamp(pol, 2e-3, Math.PI - 2e-3);
      at(pol, az, p);
      at(pe + e, az, pa); at(pe - e, az, pb); at(pe, az + e, pc); at(pe, az - e, pd);
      n.crossVectors(pc.sub(pd), pa.sub(pb)).normalize();
      if (n.lengthSq() < 0.5 || n.x * (p.x - c[0]) + n.y * (p.y - c[1]) + n.z * (p.z - c[2]) < 0) n.set(p.x - c[0], p.y - c[1], p.z - c[2]).normalize();
      a.pos.push(p.x, p.y, p.z); a.nor.push(n.x, n.y, n.z); a.uv.push(j / seg * perim, (Math.PI - pol) * R[1]);
      a.aT.push(hf); a.aW.push(w); a.aR.push(Math.hypot(p.x - c[0], p.z - c[2]) / rmax); a.aK.push(0);
    }
  }
  gridIdx(a, 0, ring + 1, seg);
  const g = toGeo(a);
  if (!(o.veins > 0)) return g;
  const rnd = seeded((o.seed || 7) * 31 + 5), list = [], vr = o.veinR || Math.max(0.006, rmax * 0.035);
  for (let v = 0; v < o.veins; v++) {
    let pol = 0.25 + rnd() * 1.2, az = rnd() * TAU, da = (rnd() - 0.5) * 0.5;
    const pts = [], steps = 7 + Math.floor(rnd() * 5);
    for (let s = 0; s <= steps; s++) {
      at(pol, az, p); n.set(p.x - c[0], p.y - c[1], p.z - c[2]).normalize();
      pts.push([p.x + n.x * vr * 0.4, p.y + n.y * vr * 0.4, p.z + n.z * vr * 0.4]);
      pol = Math.min(Math.PI - 0.2, pol + 0.13 + rnd() * 0.12); da += (rnd() - 0.5) * 0.35; az += da * 0.4;
    }
    list.push(sweep(pts, (t) => vr * (1.15 - 0.75 * t), { radial: 4, segs: 14, cap: true, aK: v, q }));
  }
  return { sac: g, veins: mergeX(list) };
}
// a piston: {body (a ribbed cylinder from y 0 to len, collared), rod (y 0 .. stroke + 0.1: a moving group lifts it), gasket
// (a soft ring where the rod goes in, at the body's top)}
export function piston(o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = o.r || 0.12, len = o.len || 0.6, stroke = o.stroke === undefined ? 0.3 : o.stroke;
  const parts = [ribTube([[0, 0, 0], [0, len, 0]], r, { ribs: 9, ribAmp: 0.06, radial: 12, q, cap: true })];
  if (o.collar !== false) {
    parts.push(latheX([[0, -0.02], [r * 1.45, -0.02], [r * 1.5, 0.03], [r * 1.2, 0.06], [r, 0.07]], { seg: 16, q }));
    parts.push(latheX([[r, len - 0.03], [r * 1.3, len - 0.02], [r * 1.32, len + 0.02], [r * 0.55, len + 0.04], [r * 0.45, len + 0.03]], { seg: 16, q }));
  }
  const body = mergeX(parts.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0)));
  const rod = sweep([[0, 0, 0], [0, stroke + 0.1, 0]], r * 0.36, { radial: 10, nseg: 2, cap: true, q });
  const gasket = o.gasket === false ? null : sweep(pathArc([0, len + 0.035, 0], r * 0.5, 0, TAU, 16), r * 0.16, { closed: true, radial: 6, nseg: qn(16, q, 8), q });
  return { body, rod, gasket };
}
// a bellows: an accordion of `folds` soft folds (radius between r0 and r1) from y 0 to h; aT the height fraction, aW 1 on
// the folds' outer crests (squash it by scaling its group; BREATHE ripples it)
export function bellowsGeo(o = {}) {
  const q = o.q === undefined ? 1 : o.q, r0 = o.r0 || 0.3, r1 = o.r1 || 0.42, h = o.h || 0.6, folds = o.folds || 7, per = Math.max(3, qn(4, q, 3));
  const prof = [[0, 0], [r0 * 0.9, 0]];
  for (let i = 0; i <= folds * per; i++) { const f = i / (folds * per), ph = f * folds * TAU; prof.push([r0 + (r1 - r0) * (0.5 - 0.5 * Math.cos(ph)), f * h]); }
  prof.push([r0 * 0.9, h], [0, h]);
  return latheX(prof, { seg: o.seg || 22, q, aW: (f) => sstep(0.04, 0.12, f) * (1 - sstep(0.88, 0.96, f)) });
}
// a glass vessel from a profile [[r, y], ...] (bottom to top, open at the top): {glass, fluid (the same, inset by the wall
// and closed: aT its height fraction - the fluid shader keeps what is under its level), cap (a ring at the neck, or null)}
export function vessel(o = {}) {
  const q = o.q === undefined ? 1 : o.q, wall = o.wall === undefined ? 0.012 : o.wall, seg = o.seg || 20;
  const prof = o.profile || [[0, 0], [0.05, 0.002], [0.075, 0.03], [0.08, 0.2], [0.065, 0.26], [0.03, 0.3], [0.026, 0.345]];
  const glass = latheX(prof[0][0] > 0 ? [[0, prof[0][1]], ...prof] : prof, { seg, q });
  const top = Math.max(prof[Math.min(1, prof.length - 1)][1], prof[prof.length - 1][1] - Math.max(0, num(o.neck, 0)));   // (a neck deeper than the vessel keeps its bottom)
  const inner = prof.filter((p) => p[1] <= top).map((p) => [Math.max(0, p[0] - wall), p[1] + (p[1] === prof[0][1] ? wall : 0)]);
  if (inner[0][0] > 0) inner.unshift([0, inner[0][1]]);
  inner.push([inner[inner.length - 1][0], inner[inner.length - 1][1]], [0, inner[inner.length - 1][1]]);
  const fluid = latheX(inner, { seg, q });
  let cap = null;
  if (o.cap !== null) {
    const tr = prof[prof.length - 1][0], ty = prof[prof.length - 1][1];
    cap = latheX([[tr * 0.92, ty - 0.03], [tr * 1.25, ty - 0.025], [tr * 1.4, ty + 0.005], [tr * 1.25, ty + 0.03], [tr * 0.92, ty + 0.035]], { seg: Math.max(8, seg - 4), q });
  }
  return { glass, fluid, cap };
}
// a ring of glass tube round y (radius R, tube r): aT the angle round it (0..1), aR the cosine of the section's angle
// measured outward (-1 the inner side, +1 the outer) - the fluid's two bands part across it
export function ringTube(R, r, o = {}) {
  const q = o.q === undefined ? 1 : o.q, seg = qn(o.seg || 48, q, 8), radial = qn(o.radial || 10, q, 4), arc = o.arc || TAU, a = acc('aT', 'aW', 'aR', 'aK');
  for (let i = 0; i <= seg; i++) {
    const u = i / seg * arc, cu = Math.cos(u), su = Math.sin(u);
    for (let j = 0; j <= radial; j++) {
      const v = j / radial * TAU, cv = Math.cos(v), sv = Math.sin(v);
      a.pos.push((R + r * cv) * cu, r * sv, (R + r * cv) * su); a.nor.push(cv * cu, sv, cv * su);
      a.uv.push(i / seg * arc * R, j / radial * TAU * r); a.aT.push(i / seg); a.aW.push(1); a.aR.push(cv); a.aK.push(0);
    }
  }
  gridIdx(a, 0, seg + 1, radial);
  return toGeo(a);
}
// a gland: {bulb (a lumpy sac, aW 1 on it, 0 at its stalk), duct (a ribbed tube from its top along o.duct)}
export function gland(o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = o.r || 0.22, rnd = seeded(o.seed || 3), lobes = [];
  for (let i = 0; i < (o.lobes === undefined ? 5 : o.lobes); i++) lobes.push([0.6 + rnd() * 1.9, rnd() * TAU, 0.12 + rnd() * 0.16, 0.35 + rnd() * 0.3]);
  const bulb = sac({ r: [r, r * 1.12, r], c: [0, r * 1.1, 0], lobes, pinch: [[0.93, 0.35]], stalk: 0.14, seg: 22, ring: 16, q });
  const duct = o.duct || [[0, r * 2.2, 0], [0.02, r * 2.2 + 0.18, 0.04], [0.08, r * 2.2 + 0.4, 0.1]];
  return { bulb, duct: ribTube(duct, Math.max(0.012, r * 0.14), { ribs: 14, ribAmp: 0.2, radial: 6, q }) };
}
// one tapering tendril on +y (instance it and bend it by the matrix, or sway it: aW grows to the tip)
export function tendril(o = {}) {
  const q = o.q === undefined ? 1 : o.q, len = o.len || 1, r0 = o.r0 || 0.03, r1 = o.r1 || 0.006;
  return sweep([[0, 0, 0], [0, len * 0.5, 0], [0, len, 0]], (t) => r0 + (r1 - r0) * t, { nseg: qn(o.seg || 8, q, 3), radial: o.radial || 5, cap: true, aW: (t) => t, q });
}
// static tendrils from one root out to many tips, each curling (a seeded sideways swing and a twist toward its end);
// aK each tendril's index, aT along, aW to the tip
export function tendrilBundle(root, tips, o = {}) {
  const q = o.q === undefined ? 1 : o.q, r0 = o.r0 || 0.02, r1 = o.r1 || 0.004, curl = o.curl === undefined ? 0.25 : o.curl, rnd = seeded(o.seed || 11), list = [];
  tips.forEach((tip, i) => {
    const d = [tip[0] - root[0], tip[1] - root[1], tip[2] - root[2]], L = Math.hypot(d[0], d[1], d[2]) || 1;
    const side = [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5], pts = [];
    for (let k = 0; k <= 5; k++) {
      const f = k / 5, sw = Math.sin(f * Math.PI) * curl * L, tw = Math.sin(f * TAU * 0.75 + i) * curl * L * 0.3 * f;
      pts.push([root[0] + d[0] * f + side[0] * sw + tw, root[1] + d[1] * f + side[1] * sw, root[2] + d[2] * f + side[2] * sw - tw]);
    }
    list.push(sweep(pts, (t) => r0 + (r1 - r0) * Math.pow(t, 0.7), { segs: 14, radial: 5, cap: true, aK: i, aW: (t) => t, q }));
  });
  return mergeX(list);
}
// overlapping chitin plates (scales) along a path, each a curved slab - domed across, lifting toward its end so the next
// one's root tucks under it; o: n, w (width), len, overlap (0..1 of a plate's length shared), curl, th (thickness), up;
// aK the plate's index, aT its place along the path
export function plates(path, o = {}) {
  const q = o.q === undefined ? 1 : o.q, w = o.w || 0.18, len = o.len || 0.24, curl = o.curl === undefined ? 0.3 : o.curl, th = o.th || 0.018;
  path = openClosed(path, o.closed);
  const curve = new THREE.CatmullRomCurve3(path.map(V3), !!o.closed, 'centripetal'), L = curve.getLength();
  const n = o.n || Math.max(1, Math.round(L / (len * (1 - (o.overlap === undefined ? 0.35 : o.overlap))))), ts = [];
  for (let i = 0; i < n; i++) ts.push(o.closed ? i / n : (n === 1 ? 0 : i / (n - 1)) * Math.max(0, 1 - len / L * 0.5));
  const F = frames(path, ts, { closed: o.closed, up: o.up, curve }), list = [], nu = qn(3, q, 2), nv = qn(3, q, 2);
  const m = new THREE.Matrix4();
  for (let i = 0; i < n; i++) {
    const a = acc('aT', 'aW', 'aK');
    const surf = (u, v, top) => {
      const x = (u - 0.5) * w * (1 - 0.35 * v * v), z = v * len;
      const y = curl * len * 0.35 * v * v + Math.cos((u - 0.5) * Math.PI) * w * 0.12 * (1 - 0.5 * v) - (top ? 0 : th);
      return [x, y, z];
    };
    for (const top of [1, 0]) {
      const base = a.pos.length / 3;
      for (let iv = 0; iv <= nv; iv++) for (let iu = 0; iu <= nu; iu++) {
        const u = iu / nu, v = iv / nv, p = surf(u, v, top), pu = surf(u + 0.01, v, top), pv = surf(u, v + 0.01, top);
        const tu = [pu[0] - p[0], pu[1] - p[1], pu[2] - p[2]], tv = [pv[0] - p[0], pv[1] - p[1], pv[2] - p[2]];
        let nx = tv[1] * tu[2] - tv[2] * tu[1], ny = tv[2] * tu[0] - tv[0] * tu[2], nz = tv[0] * tu[1] - tv[1] * tu[0];
        const l = Math.hypot(nx, ny, nz) || 1, sg = top ? 1 : -1;
        nx = nx / l * sg; ny = ny / l * sg; nz = nz / l * sg;
        a.pos.push(...p); a.nor.push(nx, ny, nz); a.uv.push(u * w, v * len); a.aT.push(ts[i]); a.aW.push(v); a.aK.push(i);
      }
      for (let iv = 0; iv < nv; iv++) for (let iu = 0; iu < nu; iu++) {
        const v0 = base + iv * (nu + 1) + iu, v1 = v0 + nu + 1;
        if (top) a.idx.push(v0, v1, v0 + 1, v0 + 1, v1, v1 + 1); else a.idx.push(v0, v0 + 1, v1, v0 + 1, v1 + 1, v1);
      }
    }
    // the rim: round the edge from the top sheet to the bottom one
    const per = [];
    for (let iu = 0; iu <= nu; iu++) per.push([iu, 0]);
    for (let iv = 1; iv <= nv; iv++) per.push([nu, iv]);
    for (let iu = nu - 1; iu >= 0; iu--) per.push([iu, nv]);
    for (let iv = nv - 1; iv >= 1; iv--) per.push([0, iv]);
    const rb = a.pos.length / 3;
    per.forEach(([iu, iv], k) => {
      const u = iu / nu, v = iv / nv, pt = surf(u, v, 1), pb = surf(u, v, 0);
      const out = [iu === 0 ? -1 : iu === nu ? 1 : 0, 0, iv === 0 ? -1 : iv === nv ? 1 : 0], l = Math.hypot(out[0], out[2]) || 1;
      for (const p of [pt, pb]) { a.pos.push(...p); a.nor.push(out[0] / l, 0, out[2] / l); a.uv.push(k / per.length * 2 * (w + len), p === pt ? 0 : th); a.aT.push(ts[i]); a.aW.push(v); a.aK.push(i); }
    });
    for (let k = 0; k < per.length; k++) { const v0 = rb + k * 2, v1 = rb + ((k + 1) % per.length) * 2; a.idx.push(v0, v1, v0 + 1, v1, v1 + 1, v0 + 1); }
    const g = toGeo(a), X = F.B[i].clone().negate();                  // (x = N x T: a turn, never a mirror)
    m.makeBasis(X, F.N[i], F.T[i]).setPosition(F.P[i]);
    list.push(g.applyMatrix4(m));
  }
  return mergeX(list);
}
// a long bone from a to b: radius r swelling to r * ends in rounded heads at both ends, `knobs` small seeded bumps along
// the shaft and the faint bow of a real bone; aT along it
export function spar(a, b, o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = o.r || 0.035, ends = o.ends || 1.7, rnd = seeded(o.seed || 5);
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(d[0], d[1], d[2]) || 1e-3;
  const side = Math.abs(d[1]) / L < 0.9 ? [0, 1, 0] : [1, 0, 0], bow = (o.bow === undefined ? 0.025 : o.bow) * L * (rnd() < 0.5 ? -1 : 1);
  const mid = [a[0] + d[0] / 2 + side[0] * bow, a[1] + d[1] / 2 + side[1] * bow, a[2] + d[2] / 2 + side[2] * bow];
  const R = r * ends, e = Math.min(0.45, R / L), knobs = [];
  for (let i = 0; i < (o.knobs === undefined ? 2 : o.knobs); i++) knobs.push([0.2 + rnd() * 0.6, 0.12 + rnd() * 0.12]);
  const rad = (t) => {
    const head = (x) => (x < e ? R * Math.sqrt(Math.max(0, 1 - ((e - x) / e) ** 2)) : 0);
    const neck = r + (R - r) * (Math.exp(-((t / (e * 2.2)) ** 2)) + Math.exp(-(((1 - t) / (e * 2.2)) ** 2)));
    let v = t < e ? head(t) : t > 1 - e ? head(1 - t) : neck;
    if (t >= e && t <= 1 - e) for (const k of knobs) v += r * k[1] * Math.exp(-(((t - k[0]) / 0.03) ** 2));
    return Math.max(v, 1e-4);
  };
  const ts = [0, e * 0.12, e * 0.35, e * 0.65, e];
  const mids = qn(o.segs || 10, q, 3);
  for (let i = 1; i < mids; i++) ts.push(e + (1 - 2 * e) * i / mids);
  ts.push(1 - e, 1 - e * 0.65, 1 - e * 0.35, 1 - e * 0.12, 1);
  return sweep([a, mid, b], rad, { ts, radial: o.radial || 7, q, aK: o.aK || 0 });
}
// a nerve cable: `strands` strands braided round the path (one turn every `pitch` metres), aT in metres along it; with
// o.sheath > 0 it returns {strands, sheath} - a translucent sleeve that much wider than the braid
export function cable(path, o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = o.r || 0.03, n = o.strands || 4, pitch = o.pitch || 0.18;
  path = openClosed(path, o.closed);
  const base = new THREE.CatmullRomCurve3(path.map(V3), !!o.closed, 'centripetal'), L = base.getLength();
  const ns = clampI(Math.round(L / pitch * qn(10, q, 5)), 8, 600), ts = [];
  for (let i = 0; i <= ns; i++) ts.push(i / ns);
  const F = frames(path, ts, { curve: base, up: o.up }), list = [], off = r * (n > 1 ? 0.64 : 0), sr = r * (n > 1 ? 0.36 : 1);
  for (let k = 0; k < n; k++) {
    const pts = ts.map((t, i) => {
      const a = k / n * TAU + t * L / pitch * TAU, P = F.P[i];
      return [P.x + (F.N[i].x * Math.cos(a) + F.B[i].x * Math.sin(a)) * off, P.y + (F.N[i].y * Math.cos(a) + F.B[i].y * Math.sin(a)) * off, P.z + (F.N[i].z * Math.cos(a) + F.B[i].z * Math.sin(a)) * off];
    });
    list.push(sweep(pts, sr, { nseg: ns, radial: o.radial || 5, aT: 'metres', aK: k, cap: true, q }));
  }
  const strands = mergeX(list);
  if (!(o.sheath > 0)) return strands;
  return { strands, sheath: sweep(path, r * (1 + o.sheath), { closed: o.closed, segs: 8, radial: 10, aT: 'metres', q, maxSegs: 400 }) };
}
// a band for glyphs: an open cylinder of radius R and height h round y (or, flat, a ring on the floor from R - h/2 to
// R + h/2), u counting glyph cells round it (0..cells) and v 0..1 across; aT the angle fraction
export function glyphBand(R, h, o = {}) {
  const q = o.q === undefined ? 1 : o.q, seg = qn(o.seg || 64, q, 12), cells = o.cells || 24, a = acc('aT', 'aW', 'aK');
  for (let i = 0; i <= seg; i++) {
    const f = i / seg, ang = f * TAU, c = Math.cos(ang), s = Math.sin(ang);
    for (let j = 0; j <= 1; j++) {
      if (o.flat) { const rr = R - h / 2 + j * h; a.pos.push(c * rr, 0, s * rr); a.nor.push(0, 1, 0); }
      else { a.pos.push(c * R, (j - 0.5) * h, s * R); a.nor.push(c, 0, s); }
      a.uv.push(f * cells, j); a.aT.push(f); a.aW.push(0); a.aK.push(0);
    }
  }
  for (let i = 0; i < seg; i++) { const v = i * 2; if (o.flat) a.idx.push(v, v + 2, v + 1, v + 2, v + 3, v + 1); else a.idx.push(v, v + 1, v + 2, v + 2, v + 1, v + 3); }
  return toGeo(a);
}
// a lumen lamp: {bulb (a glass teardrop), core (its glowing heart), cage (bone ribs gripping it from a collar)}; with
// o.stalk > 0 the cage's collar rises on a stalk that long
export function lamp(o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = o.r || 0.09, nc = o.cage === undefined ? 6 : o.cage, stalk = o.stalk || 0;
  const bulb = latheX([[0, -r * 1.05], [r * 0.45, -r * 0.92], [r * 0.85, -r * 0.5], [r, 0], [r * 0.86, r * 0.55], [r * 0.5, r * 0.95], [r * 0.32, r * 1.15]], { seg: 18, q });
  const core = sac({ r: [r * 0.42, r * 0.52, r * 0.42], seg: 12, ring: 8, q, stalk: 0 });
  const parts = [latheX([[r * 0.28, r * 1.05], [r * 0.5, r * 1.1], [r * 0.52, r * 1.3], [r * 0.3, r * 1.36]], { seg: 14, q })];
  for (let i = 0; i < nc; i++) {
    const a = i / nc * TAU, cx = Math.cos(a), cz = Math.sin(a);
    parts.push(sweep([[cx * r * 0.48, r * 1.2, cz * r * 0.48], [cx * r * 1.12, r * 0.45, cz * r * 1.12], [cx * r * 1.1, -r * 0.4, cz * r * 1.1], [cx * r * 0.3, -r * 1.12, cz * r * 0.3]],
      (t) => r * (0.11 - 0.06 * t), { radial: 5, segs: Math.max(8, 30 * r), cap: true, aK: i, q }));
  }
  if (stalk > 0) parts.push(spar([0, r * 1.3, 0], [0, r * 1.3 + stalk, 0], { r: r * 0.16, ends: 1.5, knobs: 1, q }));
  return { bulb, core, cage: mergeX(parts.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0))) };
}
// The Throatways' transit car (audit A4; errata 5.3, 6.31): a carrier in the trachea - an opaque ribbed chitin hull,
// round in section so its hatch can slide round it, blunt at both ends with a thick sealing ring near each (a pneumatic
// carrier's), two bone runners under it for the cradle, and inside a ribbed floor and a low padded seat where she sits
// upright, her knees up. No seam splits and nothing of it is clear. It is sized from the people it carries (person.js's
// figures, measured): the tallest captive (1.85 m) sitting upright reaches 1.30 m above the seat, 1.46 m with a top bun,
// her hanging arms 0.45 m to each side - the cabin keeps 3 cm round every captive of 1.50 - 1.85 m (the test seats them).
// Frame: along z, the nose at -z; x 0 and y dims.axis[1] its axis; y 0 its belly line (the runners and ribs dip 3 cm
// under it). Returns {shell (the hull, its right side (+x) open where the hatch closes), hatch (the panel over the
// opening, built round the car's axis: put it at dims.axis and turn its rotation.z from 0 to dims.slide to open - it
// slides up round the hull over the roof), pad (the seat's cushions), frame (bone: the opening's frame, the hatch's two
// rails, the floor, the runners, the seat's tray and struts), dims {R (the cabin's radius), len, axis, seat ([x, y, z,
// yaw]: her origin, facing -z), floor (the floor's top), opening {z: [z0, z1], y: [y0, y1]}, slide, passR (the farthest
// any part reaches from the axis, the hatch slid open too: what a tube or an iris must clear)}}
export const CAR = Object.freeze({ R: 0.85, len: 2.3, seatZ: 0.12, hatchZ: [-0.52, 0.48], hatchA: 0.98, floorHalf: 0.33 });
export function capsule(o = {}) {
  const q = o.q === undefined ? 1 : o.q;
  const R = num(o.r, CAR.R) >= 0.5 ? num(o.r, CAR.R) : CAR.R, len = Math.max(1.4, num(o.len, CAR.len)), L = len / 2, ay = R;
  const hz0 = clamp(num(o.hatch && o.hatch[0], CAR.hatchZ[0]), -L * 0.7, 0), hz1 = clamp(num(o.hatch && o.hatch[1], CAR.hatchZ[1]), 0.1, L * 0.7);
  const ha = clamp(num(o.hatchA, CAR.hatchA), 0.4, 1.3), slide = 2 * ha + 0.12, sz = clamp(num(o.seatZ, CAR.seatZ), hz0 + 0.2, hz1 - 0.1);
  const fy = R - Math.sqrt(R * R - CAR.floorHalf * CAR.floorHalf) + 0.012;              // the floor's top: 0.66 m wide
  const pitch = 0.26, seal = L - 0.4;
  // the radius along z: a blunt carrier (a superellipse of power 4), its chitin bands every `pitch`, the two seals
  const prof = (z) => { const e = Math.min(1, Math.abs(z) / L); return Math.pow(Math.max(0, 1 - e * e * e * e), 0.25); };
  const band = (z) => 1 + 0.03 * Math.pow(Math.max(0, Math.cos(z / pitch * TAU)), 6) + 0.075 * Math.exp(-(((Math.abs(z) - seal) / 0.05) ** 2));
  const rad = (z) => R * prof(z) * band(z);
  // rings along z (the bands sampled 3.5 a pitch, the domes closing in finer steps, the opening's ends exact) and angles
  // round it from -PI (the left side, the seam) to PI, the opening's edges at +/-ha exact; no sliver beside an exact one
  const near = (arr, v, d) => arr.some((u) => Math.abs(u - v) < d);
  const Z = [hz0, hz1];
  const nb = qn(Math.round(len * 0.86 / pitch * 3.5), q, 10);
  for (let i = 0; i <= nb; i++) { const z = -L * 0.86 + 1.72 * L * i / nb; if (!near(Z, z, 0.025)) Z.push(z); }
  for (const e of q >= 0.7 ? [0.9, 0.94, 0.97, 0.99, 1] : [0.92, 0.97, 1]) { Z.push(-L * e); Z.push(L * e); }
  Z.sort((a, b) => a - b);
  const radial = qn(28, q, 12), Ang = [-ha, ha];
  for (let j = 0; j <= radial; j++) { const a = -Math.PI + TAU * j / radial; if (!near(Ang, a, 0.05)) Ang.push(a); }
  Ang.sort((a, b) => a - b);
  const nA = Ang.length;
  const surf = (scale, oy) => {                       // the hull's grid at `scale` times its radius, its axis at y = oy
    const a = acc('aT', 'aW', 'aK');
    for (const z of Z) {
      const r = rad(z) * scale, dr = (rad(Math.min(L, z + 1e-3)) - rad(Math.max(-L, z - 1e-3))) * scale / 2e-3;
      for (const ang of Ang) {
        const c = Math.cos(ang), s = Math.sin(ang), nl = Math.hypot(1, dr) || 1;
        a.pos.push(c * r, oy + s * r, z); a.nor.push(c / nl, s / nl, -dr / nl);
        a.uv.push((ang + Math.PI) * R, z + L); a.aT.push((z + L) / len); a.aW.push(0); a.aK.push(0);
      }
    }
    return a;
  };
  const sh = surf(1, ay), hp = surf(1.025, 0);
  for (let i = 0; i + 1 < Z.length; i++) for (let j = 0; j + 1 < nA; j++) {
    const zc = (Z[i] + Z[i + 1]) / 2, ac = (Ang[j] + Ang[j + 1]) / 2, v = i * nA + j, w = v + nA;
    (zc > hz0 && zc < hz1 && Math.abs(ac) < ha ? hp : sh).idx.push(v, v + 1, w, w, v + 1, w + 1);
  }
  // a closed loop round the opening at `scale` times the hull's radius about an axis at y = oy
  const loop = (scale, oy, n) => {
    const pts = [];
    for (let k = 0; k < n; k++) {
      const per = k / n * 4, side = Math.floor(per), u = per - side;
      let z, ang;
      if (side === 0) { z = hz0 + (hz1 - hz0) * u; ang = -ha; } else if (side === 1) { z = hz1; ang = -ha + 2 * ha * u; }
      else if (side === 2) { z = hz1 - (hz1 - hz0) * u; ang = ha; } else { z = hz0; ang = ha - 2 * ha * u; }
      const rr = rad(z) * scale;
      pts.push([Math.cos(ang) * rr, oy + Math.sin(ang) * rr, z]);
    }
    return pts;
  };
  const nl = qn(32, q, 12);
  const shell = toGeo(sh, true);
  const hatch = mergeX([toGeo(hp, true), sweep(loop(1.03, 0, nl), 0.014, { closed: true, radial: 4, nseg: qn(36, q, 12), q })].map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0)));
  const frame = [sweep(loop(1.012, ay, nl), 0.024, { closed: true, radial: 5, nseg: qn(40, q, 14), q, profile: FLAT(0.75) })];
  // the hatch's rails: two arcs just past the opening's ends, over the way it slides (round the roof to the far side)
  for (const z of [hz0 - 0.035, hz1 + 0.035]) frame.push(sweep(pathArc([0, ay, z], rad(z) * 1.05, -ha - 0.1, ha + slide + 0.1, qn(20, q, 8), 'z'), 0.016, { radial: 4, nseg: qn(26, q, 10), cap: true, q }));
  // the floor: two stringers along it and ribbed slats across, its top at fy (the hull curves up beside it)
  const fz0 = -0.66, fz1 = 0.6, half = (z) => Math.sqrt(Math.max(0, (R * prof(z)) ** 2 - (ay - fy + 0.012) ** 2)) - 0.012;
  for (const sx of [-1, 1]) frame.push(sweep([[sx * 0.18, fy - 0.03, fz0], [sx * 0.18, fy - 0.034, (fz0 + fz1) / 2], [sx * 0.18, fy - 0.03, fz1]], 0.02, { radial: 5, nseg: qn(8, q, 3), cap: true, q, knot: 0.3 }));
  const ns = qn(7, q, 4);
  for (let i = 0; i < ns; i++) {
    const z = fz0 + 0.06 + (fz1 - fz0 - 0.12) * i / (ns - 1), hw = half(z);
    frame.push(sweep([[-hw, fy - 0.007, z], [0, fy - 0.01, z], [hw, fy - 0.007, z]], 0.012, { radial: 4, nseg: qn(4, q, 2), cap: true, q, profile: FLAT(0.55), up: [0, 0, 1], aK: i }));
  }
  // the runners under the belly, for the cradle's arms
  // (a sled's runners: they follow the belly and curl up with it at both ends)
  for (const sx of [-1, 1]) {
    const pts = [];
    for (let i = 0; i <= 8; i++) { const z = -(L - 0.3) + 2 * (L - 0.3) * i / 8; pts.push([sx * 0.26, ay - Math.sqrt(Math.max(0, (R * prof(z)) ** 2 - 0.0676)) - 0.016, z]); }
    frame.push(sweep(pts, (u) => 0.03 * (1 - 0.35 * Math.pow(Math.abs(2 * u - 1), 6)), { radial: 6, nseg: qn(18, q, 6), cap: true, knot: 0.34, q }));
  }
  // the seat, low on the floor (SEAT_DEFS.capsule): she sits upright, her knees up, her feet on the floor
  const seat = seatGeo('capsule', { q, seed: 17 });
  frame.push(seat.frame.translate(0, fy, sz));
  const norm = (g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0);
  const out = { shell, hatch, pad: seat.pad.translate(0, fy, sz), frame: mergeX(frame.map(norm)) };
  // the farthest any part reaches from the axis, the hatch at rest and slid open (round the axis: the same distances)
  let passR = 0;
  for (const [g, oy] of [[out.shell, ay], [out.frame, ay], [out.hatch, 0]]) {
    const p = g.attributes.position.array;
    for (let i = 0; i < p.length; i += 3) passR = Math.max(passR, Math.hypot(p[i], p[i + 1] - oy));
  }
  const sa = Math.sin(ha);
  out.dims = { R, len, axis: [0, ay, 0], seat: [0, fy + SEAT_DEFS.capsule.h, sz, 0], floor: fy, opening: { z: [hz0, hz1], y: [ay - R * sa, ay + R * sa] }, slide, passR: +passR.toFixed(4) };
  return out;
}
// an iris: {blade (one curved blade from the ring toward the middle: instance it `blades` times and turn each to dilate),
// ring (the frame it closes in)}
export function iris(o = {}) {
  const q = o.q === undefined ? 1 : o.q, R = o.R || 0.75, nb = o.blades || 9, th = o.th || 0.03, a = acc('aT', 'aW', 'aK');
  const nu = qn(8, q, 3), span = TAU / nb * 1.9;
  for (const top of [1, 0]) {
    const base = a.pos.length / 3;
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= 2; j++) {
      const f = i / nu, ang = f * span, rr = R * (1 - 0.92 * f) * (0.86 + 0.14 * j / 2) + j / 2 * R * 0.08;
      a.pos.push(Math.cos(ang - f * 0.6) * rr, top ? th / 2 : -th / 2, Math.sin(ang - f * 0.6) * rr); a.nor.push(0, top ? 1 : -1, 0);
      a.uv.push(f * R, j / 2 * R * 0.2); a.aT.push(f); a.aW.push(f); a.aK.push(0);
    }
    for (let i = 0; i < nu; i++) for (let j = 0; j < 2; j++) { const v = base + i * 3 + j, w = v + 3; if (top) a.idx.push(v, w, v + 1, w, w + 1, v + 1); else a.idx.push(v, v + 1, w, w, v + 1, w + 1); }
  }
  const ring = mergeX([sweep(pathArc([0, 0, 0], R * 1.02, 0, TAU, 36), th * 1.6, { closed: true, radial: 6, nseg: qn(48, q, 16), q, profile: FLAT(0.6) }),
    sweep(pathArc([0, 0, 0], R * 1.12, 0, TAU, 36), th * 0.9, { closed: true, radial: 5, nseg: qn(48, q, 16), q })]);
  return { blade: toGeo(a), ring };
}
// The seats of the holding kinds, shaped so the seat's surface is exactly where the pose puts her origin (CLIENT 5.2's
// SEATS: o.h the surface's height, o.back the back's angle from vertical, o.arm [height, x] the rests; the defaults are
// that table's). The seat's middle is the origin's x, z; she faces -z, her back to +z. Returns {frame (bone/chitin),
// pad (the soft cushions), back (when the back tilts - the couch's: its bone, hinged at the hip line, its origin on the
// hinge - or null), backPad (that back's cushion, on the same hinge, for the pad's material - or null), hinge}. The membrane sling is never a seat
// (audit A3: the heart's chamber seats her on a couch). The transit car's seat is low (audit A4, errata 5.3): its surface
// 0.11 m above the car's floor, so she sits upright with her knees up, her feet on the floor.
export const SEAT_DEFS = Object.freeze({
  chair: { h: 0.46, back: 0.08, arm: [0.66, 0.3] }, throne: { h: 0.62, back: 0.06, arm: [0.82, 0.32], tall: 1.6, spine: true },
  stool: { h: 0.48 }, bench: { h: 0.46, len: 1.6 }, seatN: { h: 0.48, back: 0.02, arm: [0.55, 0.34], spine: true },
  couch: { h: 0.55, back: 0.17, arm: [0.7, 0.33], hinge: true }, deep: { h: 0.42, back: 0.45, arm: [0.62, 0.34], tall: 1.2 },
  bed: { h: 0.62, lying: true }, trough: { h: 0.5, lying: true }, board: { h: 0.62, lying: true, raise: 0.35 },
  capsule: { h: 0.11, back: 0.1, tall: 0.62, w: 0.5, d: 0.44, low: true },
});
export function seatGeo(type, o = {}) {
  const def = SEAT_DEFS[type] || SEAT_DEFS.couch, q = o.q === undefined ? 1 : o.q, rnd = seeded(o.seed || 9);
  const h = o.h === undefined ? def.h : o.h, bk = o.back === undefined ? (def.back || 0) : o.back, arm = o.arm || def.arm;
  const W = o.w || def.w || 0.52, D = o.d || def.d || 0.5, frame = [], pad = [], backs = [];
  // a leg: a knuckled bone curving out from under the seat to a splayed foot
  const leg = (x, z, top) => {
    const sx = Math.sign(x) || 1, sz = Math.sign(z) || 1, k = 0.018 + rnd() * 0.012;
    frame.push(sweep([[x * 0.94, top, z * 0.94], [x * 1.0, top * 0.55, z * 1.0], [x * 1.08 + sx * k, top * 0.2, z * 1.08 + sz * k], [x * 1.16 + sx * 0.05, 0.02, z * 1.16 + sz * 0.05]],
      (t) => 0.029 * (1.12 - 0.5 * t) * (1 + 0.3 * Math.exp(-(((t - 0.52) / 0.07) ** 2))), { radial: 7, segs: 12, cap: true, knot: 0.13, q }));
  };
  const cushion = (cx, cy, cz, w, d, t, tilt = 0) => {
    const g = sac({ r: [w / 2, t / 2, d / 2], seg: 16, ring: 10, stalk: 0, sq: [0.3, 0.45], q });
    if (tilt) g.rotateX(tilt);
    pad.push(g.translate(cx, cy, cz));
  };
  if (def.lying) {
    const L = o.len || 1.95, y = h;
    if (type === 'trough') {
      frame.push(ribCage({ h: L, w: 0.72, d: 0.5, n: 8, open: 1.7, r0: 0.04, r1: 0.016, axis: 'z', flare: 0.35, seed: o.seed || 4, q }).translate(0, y - 0.36, 0));
      for (const z of [-L * 0.36, L * 0.36]) { leg(-0.22, z, y - 0.3); leg(0.22, z, y - 0.3); }
      cushion(0, y - 0.03, 0, 0.5, L * 0.92, 0.08);
    } else {
      for (const sx of [-1, 1]) frame.push(spar([sx * W * 0.5, y - 0.05, L / 2], [sx * W * 0.5, y - 0.05, -L / 2], { r: 0.035, ends: 1.4, knobs: 3, seed: 2 + sx, q }));
      const nr = Math.max(4, Math.round(9 * q));
      for (let i = 0; i <= nr; i++) {
        const z = -L / 2 + L * i / nr, lift = def.raise && z > L * 0.15 ? (z - L * 0.15) * def.raise : 0;
        frame.push(sweep([[-W * 0.52, y - 0.05 + lift, z], [0, y - 0.09 + lift, z], [W * 0.52, y - 0.05 + lift, z]], 0.016, { radial: 5, segs: 8, cap: true, q, aK: i }));
      }
      for (const z of [-L * 0.42, L * 0.42]) { leg(-W * 0.46, z, y - 0.06); leg(W * 0.46, z, y - 0.06); }
      cushion(0, y - 0.01, 0, W * 0.9, L * 0.82, 0.07);
      cushion(0, y + 0.04 + (def.raise ? 0.3 : 0), L * 0.4, W * 0.55, 0.22, 0.1);
    }
  } else if (def.low) {
    // a low padded seat standing on the floor (the transit car's): a ribbed bone tray, the cushion on it with its top at
    // h, a padded back on two bone struts and ribs, leaning back by bk; she sits upright on it, her knees up
    const nr = Math.max(2, Math.round(4 * q)), t = Math.max(0.04, h - 0.035), lite = { radial: 5, nseg: qn(4, q, 2), cap: true, q };
    for (let i = 0; i <= nr; i++) { const x = -W / 2 + W * i / nr; frame.push(sweep([[x, 0.03, -D / 2], [x, 0.016, 0], [x, 0.03, D / 2]], 0.013, Object.assign({ aK: i }, lite))); }
    for (const sz of [-1, 1]) frame.push(sweep([[-W / 2 - 0.02, 0.028, sz * D / 2], [0, 0.024, sz * D / 2], [W / 2 + 0.02, 0.028, sz * D / 2]], 0.019, Object.assign({ knot: 0.25 }, lite)));
    cushion(0, 0.035 + t / 2, 0, W * 0.96, D * 0.94, t);
    const tall = o.tall || def.tall, bz = D / 2 - 0.01, y0 = h - 0.02, at = (f, dz = 0) => [y0 + f * tall * Math.cos(bk) - dz * Math.sin(bk), bz + f * tall * Math.sin(bk) + dz * Math.cos(bk)];
    for (const sx of [-1, 1]) { const b = at(0, 0.03), m = at(0.5, 0.045), tp = at(1.02, 0.03); frame.push(sweep([[sx * W * 0.47, 0.03, b[1]], [sx * W * 0.45, m[0], m[1]], [sx * W * 0.42, tp[0], tp[1]]], (u) => 0.022 * (1.15 - 0.3 * u), Object.assign({}, lite, { nseg: qn(8, q, 3), knot: 0.22 }))); }
    const nb = Math.max(2, Math.round(3 * q));
    for (let i = 1; i <= nb; i++) { const p = at(0.1 + 0.88 * i / nb, 0.05); frame.push(sweep([[-W * 0.44, p[0], p[1]], [0, p[0] - 0.012, p[1] + 0.03], [W * 0.44, p[0], p[1]]], 0.012, Object.assign({ aK: i }, lite))); }
    const bp = sac({ r: [W * 0.42, tall * 0.47, 0.05], seg: 16, ring: 10, stalk: 0, sq: [0.35, 0.45], q }).translate(0, tall * 0.5, -0.02);
    pad.push(bp.applyMatrix4(new THREE.Matrix4().makeRotationX(bk)).translate(0, y0, bz));
  } else {
    const legs = type === 'stool' ? 3 : 4, len = type === 'bench' ? (o.len || def.len) : W;
    if (type === 'stool') for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.5; leg(Math.cos(a) * W * 0.36, Math.sin(a) * W * 0.36, h - 0.04); }
    else for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) leg(sx * len * 0.44, sz * D * 0.4, h - 0.04);
    void legs;
    // the seat: a ribbed bone tray, the cushion on it
    const nr = Math.max(3, Math.round((type === 'bench' ? 10 : 5) * q));
    for (let i = 0; i <= nr; i++) { const x = -len / 2 + len * i / nr; frame.push(sweep([[x, h - 0.05, -D / 2], [x, h - 0.07, 0], [x, h - 0.05, D / 2]], 0.014, { radial: 5, segs: 8, cap: true, q, aK: i })); }
    for (const sz of [-1, 1]) frame.push(spar([-len / 2 - 0.02, h - 0.05, sz * D / 2], [len / 2 + 0.02, h - 0.05, sz * D / 2], { r: 0.022, ends: 1.5, knobs: 1, q }));
    cushion(0, h - 0.02, 0, len * 0.94, D * 0.92, 0.06);
    if (type === 'bench' && o.stretcher !== false) frame.push(spar([-len / 2, 0.12, -0.55], [len / 2, 0.12, -0.55], { r: 0.026, ends: 1.4, q }));
    if (type !== 'stool' && type !== 'bench') {
      const tall = o.tall || def.tall || 0.75, bz = D / 2 - 0.02, back = [], hingeY = h - 0.04;
      const by = (f) => [0, f * tall * Math.cos(bk), f * tall * Math.sin(bk)];
      for (const sx of [-1, 1]) { const top = by(1); back.push(spar([sx * W * 0.44, 0, 0], [sx * W * (type === 'throne' ? 0.36 : 0.42), top[1], top[2]], { r: 0.03, ends: 1.5, knobs: 2, seed: 5 + sx, q })); }
      const nb = Math.max(3, Math.round((type === 'throne' || type === 'deep' ? 9 : 6) * q));
      for (let i = 1; i <= nb; i++) {
        const f = 0.12 + 0.86 * i / nb, p = by(f), cw = W * 0.44 * (type === 'throne' ? 1 - 0.18 * f : 1), dip = type === 'throne' || type === 'deep' ? 0.06 : 0.035;
        back.push(sweep([[-cw, p[1], p[2]], [0, p[1] - 0.015, p[2] + dip], [cw, p[1], p[2]]], 0.015, { radial: 5, segs: 8, cap: true, q, aK: i }));
      }
      if (def.spine) back.push(vertebralArch([[0, 0.02, 0.05], [0, tall * 0.5, 0.075], [0, tall * 1.04, 0.04]], { pitch: 0.1, scale: (t) => 0.62 - 0.22 * t, q: q * 0.7 }));
      const backPad = sac({ r: [W * 0.4, tall * 0.42, 0.045], seg: 16, ring: 10, stalk: 0, sq: [0.35, 0.45], q }).translate(0, tall * 0.5, -0.03);
      backPad.applyMatrix4(new THREE.Matrix4().makeRotationX(bk));
      const backGeo = mergeX(back.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0)));
      // the couch's back pivots on the hinge, its origin there: its bone and its cushion kept apart (two materials, one
      // pivot); a fixed back joins the frame and the cushions
      if (def.hinge) backs.push(backGeo, backPad);
      else { frame.push(backGeo.translate(0, hingeY, bz)); pad.push(backPad.translate(0, hingeY, bz)); }
      if (arm) for (const sx of [-1, 1]) {
        frame.push(spar([sx * arm[1], arm[0], -D * 0.42], [sx * arm[1], arm[0], D * 0.4], { r: 0.026, ends: 1.6, knobs: 1, q }));
        frame.push(spar([sx * arm[1], h - 0.06, -D * 0.38], [sx * arm[1], arm[0], -D * 0.36], { r: 0.02, ends: 1.4, q }));
      }
    }
  }
  const norm = (g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0);
  return { frame: mergeX(frame.map(norm)), pad: mergeX(pad.map(norm)), back: backs[0] ? norm(backs[0]) : null, backPad: backs[1] ? norm(backs[1]) : null,
    hinge: def.hinge ? [0, h - 0.04, D / 2 - 0.02] : null };
}
// fine threads: camera-agnostic crossed ribbons (two quads a segment, square to each other) along each path; aT along
// it, aW to its end (sway), aK the path's index
export function filaments(paths, o = {}) {
  const q = o.q === undefined ? 1 : o.q, w = o.w || 0.004, list = [];
  paths.forEach((path, pi) => {
    const L = new THREE.CatmullRomCurve3(path.map(V3), false, 'centripetal').getLength(), ns = clampI(Math.round(L * 16 * q), 2, 80), ts = [];
    for (let i = 0; i <= ns; i++) ts.push(i / ns);
    const F = frames(path, ts, { up: o.up }), a = acc('aT', 'aW', 'aK');
    for (const [U, Nr, sg] of [['N', 'B', -1], ['B', 'N', 1]]) {
      const base = a.pos.length / 3;
      for (let i = 0; i <= ns; i++) {
        const P = F.P[i], D = F[U][i], n = F[Nr][i].clone().multiplyScalar(sg), ww = w * (1 - 0.6 * ts[i]);
        for (const s of [-1, 1]) { a.pos.push(P.x + D.x * ww * s, P.y + D.y * ww * s, P.z + D.z * ww * s); a.nor.push(n.x, n.y, n.z); a.uv.push((s + 1) * ww, ts[i] * L); a.aT.push(ts[i]); a.aW.push(ts[i]); a.aK.push(pi); }
      }
      for (let i = 0; i < ns; i++) { const v = base + i * 2; a.idx.push(v, v + 1, v + 2, v + 2, v + 1, v + 3); }
    }
    list.push(toGeo(a));
  });
  return mergeX(list);
}
// a branching coral (recursive seeded sweeps): aT is the growth order 0..1 (the root first, the last twigs at 1 - the
// shader shows what is under uGrow), aK the depth
export function coral(o = {}) {
  const q = o.q === undefined ? 1 : o.q, H = o.h || 0.3, depth = o.depth === undefined ? 4 : o.depth, nb = o.branch || 3, r = o.r || 0.012, rnd = seeded(o.seed || 13), list = [];
  const grow = (p, dir, len, rad, lvl) => {
    const bend = [dir[0] + (rnd() - 0.5) * 0.7, dir[1] + 0.25, dir[2] + (rnd() - 0.5) * 0.7], bl = Math.hypot(...bend);
    const nd = bend.map((v) => v / bl), mid = [p[0] + (dir[0] + nd[0]) * len * 0.25, p[1] + (dir[1] + nd[1]) * len * 0.25, p[2] + (dir[2] + nd[2]) * len * 0.25];
    const end = [p[0] + nd[0] * len, p[1] + nd[1] * len, p[2] + nd[2] * len];
    const t0 = lvl / (depth + 1), t1 = (lvl + 1) / (depth + 1);
    const g = sweep([p, mid, end], (t) => rad * (1 - 0.45 * t), { nseg: qn(4, q, 2), radial: lvl < 2 ? 5 : 4, cap: true, aK: lvl, q });
    const at = g.attributes.aT.array;
    for (let i = 0; i < at.length; i++) at[i] = t0 + (t1 - t0) * at[i];
    list.push(g);
    if (lvl >= depth) return;
    const kids = lvl === 0 ? nb : 1 + Math.floor(rnd() * nb);
    for (let k = 0; k < kids; k++) {
      const a = rnd() * TAU, sp = 0.5 + rnd() * 0.5, kd = [nd[0] + Math.cos(a) * sp, nd[1] * 0.8 + 0.2, nd[2] + Math.sin(a) * sp], kl = Math.hypot(...kd);
      grow(end, kd.map((v) => v / kl), len * (0.62 + rnd() * 0.18), rad * 0.68, lvl + 1);
    }
  };
  grow([0, 0, 0], [0, 1, 0], H * 0.38, r, 0);
  return mergeX(list);
}
// a flaring horn along a path: radius r0 at its start growing toward r1 at the bell (exponentially, `flare`), the bell's
// lip rolled outward; open at the bell (draw it two-sided)
export function horn(path, o = {}) {
  const q = o.q === undefined ? 1 : o.q, r0 = o.r0 || 0.03, r1 = o.r1 || 0.18, fl = o.flare || 3;
  const rad = (t) => r0 + (r1 - r0) * (Math.exp(fl * t) - 1) / (Math.exp(fl) - 1) + (t > 0.94 ? (t - 0.94) * r1 * 0.9 : 0);
  return sweep(path, rad, { segs: o.segs || 18, radial: o.radial || 14, q, aK: o.aK || 0, ts: (() => { const n = qn(22, q, 8), out = []; for (let i = 0; i <= n; i++) out.push(1 - Math.pow(1 - i / n, 1.6)); return out; })() });
}

// ------------------------------------------------------------------------------------------------- flex tubes and ribbons (CLIENT 1.4)
// n tubes of fixed topology in one owned geometry, rewritten in place when the ends move (no allocation after making
// it): set(i, a, b, sag, r, up) lays tube i from a to b sagging `sag` metres along -up (default world down), radius r;
// hide(i) folds it to nothing; commit() marks what changed for upload. aT along each tube (0..1), aK the tube's index.
// devices.js wraps it in one mesh a device (D._flex): needle lines to the inner elbows, the Lung's hoses, cords, threads.
export function flexTubes(n, seg = 10, radial = 6) {
  const ring = radial + 1, per = (seg + 1) * ring, nv = n * per;
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), aT = new Float32Array(nv), aK = new Float32Array(nv);
  const idx = new (nv > 65535 ? Uint32Array : Uint16Array)(n * seg * radial * 6);
  let ii = 0;
  for (let t = 0; t < n; t++) for (let i = 0; i <= seg; i++) for (let j = 0; j <= radial; j++) {
    const v = t * per + i * ring + j;
    aT[v] = i / seg; aK[v] = t; uv[v * 2] = j / radial; uv[v * 2 + 1] = i / seg;
    if (i < seg && j < radial) { const w = v + ring; idx[ii++] = v; idx[ii++] = v + 1; idx[ii++] = w; idx[ii++] = w; idx[ii++] = v + 1; idx[ii++] = w + 1; }
  }
  const g = new THREE.BufferGeometry();
  const P = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage), Nm = new THREE.BufferAttribute(nor, 3).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('position', P); g.setAttribute('normal', Nm); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setAttribute('aT', new THREE.BufferAttribute(aT, 1)); g.setAttribute('aK', new THREE.BufferAttribute(aK, 1));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);           // (moving lines: never culled by a stale sphere)
  // scratch: the points along the tube and their frames (reused by every set)
  const px = new Float32Array(seg + 1), py = new Float32Array(seg + 1), pz = new Float32Array(seg + 1);
  const T = new THREE.Vector3(), N = new THREE.Vector3(), B = new THREE.Vector3(), Tp = new THREE.Vector3(), ax = new THREE.Vector3(), qq = new THREE.Quaternion(), U0 = new THREE.Vector3();
  const cs = new Float32Array(ring), sn = new Float32Array(ring);
  for (let j = 0; j <= radial; j++) { cs[j] = Math.cos(j / radial * TAU); sn[j] = Math.sin(j / radial * TAU); }
  let dirty = false;
  const flex = {
    geometry: g, n, seg, radial,
    set(i, a, b, sag = 0.1, r = 0.012, up = null) {
      if (i < 0 || i >= n) return;
      const ux = up ? up.x : 0, uy = up ? up.y : 1, uz = up ? up.z : 0;
      for (let k = 0; k <= seg; k++) {
        const t = k / seg, s = 4 * sag * t * (1 - t);
        px[k] = a.x + (b.x - a.x) * t - ux * s; py[k] = a.y + (b.y - a.y) * t - uy * s; pz[k] = a.z + (b.z - a.z) * t - uz * s;
      }
      const o3 = i * per * 3;
      for (let k = 0; k <= seg; k++) {
        const k0 = k > 0 ? k - 1 : 0, k1 = k < seg ? k + 1 : seg;
        T.set(px[k1] - px[k0], py[k1] - py[k0], pz[k1] - pz[k0]);
        if (T.lengthSq() < 1e-12) T.set(0, 1, 0); else T.normalize();
        if (k === 0) {
          U0.set(ux, uy, uz); if (U0.lengthSq() < 1e-9) U0.set(0, 1, 0);
          N.copy(U0).addScaledVector(T, -U0.dot(T));
          if (N.lengthSq() < 1e-8) N.set(1, 0, 0).addScaledVector(T, -T.x);
          N.normalize();
        } else {
          ax.crossVectors(Tp, T);
          const sl = ax.length();
          if (sl > 1e-9) N.applyQuaternion(qq.setFromAxisAngle(ax.multiplyScalar(1 / sl), Math.atan2(sl, Tp.dot(T))));
          N.addScaledVector(T, -N.dot(T)).normalize();
        }
        B.crossVectors(T, N);
        Tp.copy(T);
        for (let j = 0; j <= radial; j++) {
          const nx = N.x * cs[j] + B.x * sn[j], ny = N.y * cs[j] + B.y * sn[j], nz = N.z * cs[j] + B.z * sn[j], v = o3 + (k * ring + j) * 3;
          pos[v] = px[k] + nx * r; pos[v + 1] = py[k] + ny * r; pos[v + 2] = pz[k] + nz * r;
          nor[v] = nx; nor[v + 1] = ny; nor[v + 2] = nz;
        }
      }
      dirty = true;
    },
    hide(i) { if (i < 0 || i >= n) return; pos.fill(0, i * per * 3, (i + 1) * per * 3); dirty = true; },
    commit() { if (!dirty) return; P.needsUpdate = true; Nm.needsUpdate = true; dirty = false; },
  };
  for (let i = 0; i < n; i++) flex.hide(i);
  dirty = false;
  return flex;
}
// n camera-facing ribbons of `seg` segments in one owned geometry (two vertices a point, widened square to the line and
// the view in JS): set(i, pts, width, k, cam) - pts a reused Float32Array of (seg + 1) * 3 numbers, k the ribbon's
// strength written into its colour (an additive channel, watched by the light rule), cam the camera's position; hide(i);
// commit(). The Spark's bolt and fingertip sparks, the Galvanic pile's crawling arcs, a Ganglion's scream.
export function ribbonStrips(n, seg = 12) {
  const per = (seg + 1) * 2, nv = n * per;
  const pos = new Float32Array(nv * 3), col = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), aT = new Float32Array(nv), aK = new Float32Array(nv);
  const idx = new (nv > 65535 ? Uint32Array : Uint16Array)(n * seg * 6);
  let ii = 0;
  for (let t = 0; t < n; t++) for (let i = 0; i <= seg; i++) for (let s = 0; s < 2; s++) {
    const v = t * per + i * 2 + s;
    aT[v] = i / seg; aK[v] = t; uv[v * 2] = s; uv[v * 2 + 1] = i / seg; nor[v * 3 + 1] = 1;
    if (i < seg && s === 0) { idx[ii++] = v; idx[ii++] = v + 1; idx[ii++] = v + 2; idx[ii++] = v + 2; idx[ii++] = v + 1; idx[ii++] = v + 3; }
  }
  const g = new THREE.BufferGeometry();
  const P = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage), C = new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('position', P); g.setAttribute('color', C); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setAttribute('aT', new THREE.BufferAttribute(aT, 1)); g.setAttribute('aK', new THREE.BufferAttribute(aK, 1));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  let dirty = false;
  const rib = {
    geometry: g, n, seg, color: col,
    set(i, pts, width, k, cam) {
      if (i < 0 || i >= n) return;
      const o = i * per;
      for (let p = 0; p <= seg; p++) {
        const p0 = Math.max(0, p - 1) * 3, p1 = Math.min(seg, p + 1) * 3, x = pts[p * 3], y = pts[p * 3 + 1], z = pts[p * 3 + 2];
        let tx = pts[p1] - pts[p0], ty = pts[p1 + 1] - pts[p0 + 1], tz = pts[p1 + 2] - pts[p0 + 2];
        const vx = cam ? cam.x - x : 0, vy = cam ? cam.y - y : 1, vz = cam ? cam.z - z : 0;
        let sx = ty * vz - tz * vy, sy = tz * vx - tx * vz, sz = tx * vy - ty * vx, l = Math.hypot(sx, sy, sz);
        if (!(l > 1e-9)) {                         // no camera on an upright ribbon, or seen along its length: across x (or z)
          const tl = Math.hypot(tx, ty, tz);
          if (!(tl > 1e-9)) { sx = 1; sy = 0; sz = 0; } else if (Math.abs(tx) < 0.9 * tl) { sx = 0; sy = tz; sz = -ty; } else { sx = ty; sy = -tx; sz = 0; }
          l = Math.hypot(sx, sy, sz) || 1;
        }
        const ww = width * 0.5 * (p === 0 || p === seg ? 0.35 : 1);
        sx = sx / l * ww; sy = sy / l * ww; sz = sz / l * ww; void tx;
        for (let s = 0; s < 2; s++) {
          const v = (o + p * 2 + s) * 3, sg = s ? 1 : -1;
          pos[v] = x + sx * sg; pos[v + 1] = y + sy * sg; pos[v + 2] = z + sz * sg;
          col[v] = k; col[v + 1] = k; col[v + 2] = k;
        }
      }
      dirty = true;
    },
    hide(i) { if (i < 0 || i >= n) return; pos.fill(0, i * per * 3, (i + 1) * per * 3); col.fill(0, i * per * 3, (i + 1) * per * 3); dirty = true; },
    commit() { if (!dirty) return; P.needsUpdate = true; C.needsUpdate = true; dirty = false; },
  };
  return rib;
}

// ------------------------------------------------------------------------------------------------- assemblies (CLIENT 1.5)
// the matrix that lays a unit part standing on +y (0..1) from a to b, `w` wide (no allocation: out is the caller's)
const _sa = new THREE.Vector3(), _sb = new THREE.Vector3(), _sq = new THREE.Quaternion(), _ss = new THREE.Vector3();
export function spanMatrix(a, b, w, out) {
  _sa.subVectors(b, a);
  const L = _sa.length();
  if (L < 1e-9) _sq.identity(); else _sq.setFromUnitVectors(UP, _sb.copy(_sa).multiplyScalar(1 / L));
  return out.compose(a, _sq, _ss.set(w, Math.max(L, 1e-6), w));
}
// two-bone reach: the elbow of a two-segment limb (lengths l1, l2) from `root` toward `target`, bent toward `pole` (a
// direction), written into outElbow (and the reached end into outEnd); returns how much of the way it reached (1 = all)
const _ka = new THREE.Vector3(), _kb = new THREE.Vector3();
export function ik2(root, target, l1, l2, pole, outElbow, outEnd = null) {
  _ka.subVectors(target, root);
  let d = _ka.length();
  if (d < 1e-6) { _ka.set(0, 1, 0); d = 1e-6; } else _ka.multiplyScalar(1 / d);
  const dc = Math.min((l1 + l2) * 0.999, Math.max(Math.abs(l1 - l2) * 1.001 + 1e-6, d));
  const x = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  _kb.copy(pole).addScaledVector(_ka, -pole.dot(_ka));
  if (_kb.lengthSq() < 1e-10) _kb.set(Math.abs(_ka.x) < 0.9 ? 1 : 0, Math.abs(_ka.x) < 0.9 ? 0 : 1, 0).addScaledVector(_ka, -(Math.abs(_ka.x) < 0.9 ? _ka.x : _ka.y));
  _kb.normalize();
  outElbow.copy(root).addScaledVector(_ka, x).addScaledVector(_kb, h);
  if (outEnd) outEnd.copy(root).addScaledVector(_ka, dc);
  return Math.min(1, dc / d);
}
// an arm of bone: {seg (one unit bone standing on +y, 0..1 - instance it nSeg times with spanMatrix between the joints
// ik2 finds), knuckle (a joint's ball), lens (each segment's length, summing to len)}
export function armChain(nSeg = 2, len = 1, o = {}) {
  const q = o.q === undefined ? 1 : o.q, lens = new Float32Array(nSeg);
  for (let i = 0; i < nSeg; i++) lens[i] = len / nSeg * (1 - 0.12 * (i - (nSeg - 1) / 2) / Math.max(1, nSeg - 1));
  return { seg: spar([0, 0, 0], [0, 1, 0], { r: o.r || 0.05, ends: 1.5, knobs: 1, bow: 0.015, q }), knuckle: sac({ r: [0.07, 0.07, 0.07], seg: 10, ring: 7, stalk: 0, q }), lens };
}
// n seats of one type side by side along x, `pitch` apart (centred on the origin): {frame (bone), pad (every cushion)};
// a hinged back is laid at its rest angle, its bone in frame and its cushion in pad
export function seatRow(type, n, pitch, o = {}) {
  const frame = [], pad = [];
  for (let i = 0; i < n; i++) {
    const s = seatGeo(type, Object.assign({}, o, { seed: (o.seed || 1) + i })), x = (i - (n - 1) / 2) * pitch;
    frame.push(s.frame.translate(x, 0, 0)); pad.push(s.pad.translate(x, 0, 0));
    if (s.back) frame.push(s.back.translate(x, s.hinge[1], s.hinge[2]));
    if (s.backPad) pad.push(s.backPad.translate(x, s.hinge[1], s.hinge[2]));
  }
  return { frame: mergeX(frame), pad: mergeX(pad) };
}
// a ribbed arch over a way (a door, a hull, a canopy): `depth` deep along z, `span` across x, `rise` high - ribs curving
// up from the floor on both sides to meet under a spine of vertebrae along the top (the keystone); bone, aK the rib
export function ribArch(span, rise, depth, o = {}) {
  const q = o.q === undefined ? 1 : o.q, n = o.n || Math.max(2, Math.round(depth / 0.32) + 1), r0 = o.r0 || 0.06, r1 = o.r1 || 0.035, list = [];
  for (let i = 0; i < n; i++) {
    const z = -depth / 2 + depth * (n === 1 ? 0.5 : i / (n - 1)), pts = [];
    for (let k = 0; k <= 12; k++) { const a = Math.PI * k / 12; pts.push([-Math.cos(a) * span / 2 * (1 + 0.06 * Math.sin(a)), Math.pow(Math.sin(a), 0.8) * rise, z]); }
    list.push(sweep(pts, (t) => r1 + (r0 - r1) * Math.abs(1 - 2 * t), { profile: FLAT(0.7), radial: 6, segs: 10, cap: true, aK: i, q, up: [0, 0, 1] }));
  }
  const keystone = vertebralArch([[0, rise + 0.02, -depth / 2 - 0.08], [0, rise + 0.05, 0], [0, rise + 0.02, depth / 2 + 0.08]], { pitch: 0.2, scale: () => r0 / 0.06 * 0.72, back: [0, 1, 0], q });
  const kk = keystone.attributes.aK.array;
  for (let i = 0; i < kk.length; i++) kk[i] += n;
  list.push(keystone);
  for (const sx of [-1, 1]) list.push(spar([sx * span / 2, 0.04, -depth / 2 - 0.05], [sx * span / 2, 0.04, depth / 2 + 0.05], { r: r0 * 0.7, ends: 1.4, knobs: 3, q, seed: 3 + sx }));
  return mergeX(list.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aR', 0)));
}

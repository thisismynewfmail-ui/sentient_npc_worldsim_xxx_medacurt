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
// one geometry from many (position, normal, uv - and a pad's tissue, aP, where any part has it: 0 on the others, so a pad
// stays hide and tendon whatever it is merged with; the parts disposed)
export function merge(list) {
  list = list.filter(Boolean);
  let nv = 0, ni = 0;
  for (const g of list) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2);
  const tis = list.some((g) => g.attributes.aP) ? new Float32Array(nv) : null;
  const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let vo = 0, io = 0;
  for (const g of list) {
    const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
    pos.set(p.array, vo * 3);
    if (n) nor.set(n.array, vo * 3);
    if (u) uv.set(u.array, vo * 2);
    if (tis && g.attributes.aP) tis.set(g.attributes.aP.array, vo);
    if (g.index) { const a = g.index.array; for (let i = 0; i < a.length; i++) idx[io + i] = a[i] + vo; io += a.length; }
    else { for (let i = 0; i < p.count; i++) idx[io + i] = vo + i; io += p.count; }
    vo += p.count;
    g.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  if (tis) g.setAttribute('aP', new THREE.BufferAttribute(tis, 1));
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
// and on what the hive seats or lays a captive on, one more, read by every lit material:
//   aP  a pad's own tissue: a TISSUE's code + how taut it is there (0 .. 0.99); 0, or none: no pad
// o.q is the quality (1 near; a kind's far part asks 0.45): counts become max(least, round(n * q)). mergeX joins parts
// that carry custom attributes (merge, above, keeps only position, normal, uv and aP).

const clampI = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const qn = (n, q, least = 3) => Math.max(least, Math.round(n * (q === undefined ? 1 : q)));
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const ATTRS = ['aT', 'aW', 'aR', 'aK', 'aP'];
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
// one geometry from many, keeping each of aT aW aR aK aP that any of them has (0 where one lacks it); the parts disposed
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
// reaching back (+z) and down, two transverse processes to the sides; aK 0. (WP-10b: the default is vertebraX's - rims,
// a bladed spinous process, tubercles, articular processes; o.style 'v1' makes WP-10's)
export function vertebra(o = {}) {
  if (o.style !== 'v1') return vertebraX(o);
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
// scaled by scale(t), aK its index; aT its place along the path. o.vert: options for each vertebra (vertebra's); o.style
// 'v1' (WP-10b): WP-10's vertebrae (the same as vert: {style: 'v1'})
export function vertebralArch(path, o = {}) {
  const q = o.q === undefined ? 1 : o.q, pitch = o.pitch || 0.16, scale = o.scale || (() => 1);
  const len = new THREE.CatmullRomCurve3(path.map(V3), false, 'centripetal').getLength();
  // spaced by their own size (a spine tapering toward its end stays stacked), stretched to end where the path ends
  const st = [0];
  while (st.length < 400) { const last = st[st.length - 1], nx = last + pitch * Math.max(0.05, scale(Math.min(1, last / len))); if (nx > len + pitch * 0.3) break; st.push(nx); }
  const n = st.length, ts = st.map((v) => (n === 1 ? 0.5 : v / st[n - 1]));
  const F = frames(path, ts, { up: o.back || [0, 0, 1], roll: o.roll || 0 });
  const sMid = Math.max(0.05, scale(0.5)), r = (o.vert && o.vert.r) || 0.09;
  const proto = vertebra(Object.assign({ q, r, h: Math.min(r * 1.4, Math.max(r * 0.45, 0.62 * pitch / sMid)), proc: r * 1.5, trans: r * 1.25 }, o.style === 'v1' ? { style: 'v1' } : {}, o.vert || {}));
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
// Bone: one geometry (ribs aK = rib index, the spine's vertebrae after them). WP-10b: each rib is a ribBand - broad, flat,
// twisting, keeled, its head knobbed at the spine - on a spine of the new vertebrae, no heavier than WP-10's cage at
// either quality (a band's rings follow its shape, not its length). o.style 'tube' (or 'v1') makes WP-10's cage exactly:
// round-sectioned ribs on WP-10's vertebrae; o.vert: options for the spine's vertebrae (vertebra's)
export function ribCage(o = {}) {
  const q = o.q === undefined ? 1 : o.q, h = pos(o.h, 1.8), w = pos(o.w, 1.0), d = pos(o.d, 0.8), n = Math.min(64, pos(o.n, 6)), v1 = o.style === 'tube' || o.style === 'v1';
  const open = num(o.open, 0.9), r0 = pos(o.r0, 0.045), r1 = pos(o.r1, 0.014), flare = num(o.flare, 0.25);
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
      if (!v1) list.push(ribBand(pts, r0 * 1.75, { k: 0.3, head: 1.0, tip: Math.max(0.2, r1 / r0 * 0.8), keel: 0.3, keelSide: sx, up: [0, 1, 0], aK: i, q, segs: 8, radial: 8, twist: 0.45 * sx }));
      else list.push(sweep(pts, (t) => r0 + (r1 - r0) * Math.pow(t, 0.8), { profile: FLAT(0.58), radial: 6, segs: 10, cap: true, aK: i, q, up: [0, 1, 0] }));
    }
  }
  if (o.sternum) list.push(sweep([[0, 0.1 * h, -d / 2 * 0.86], [0, 0.55 * h, -d / 2 * 0.95], [0, 0.92 * h, -d / 2 * 0.8]], r0 * 0.8, { profile: FLAT(0.4), radial: 6, cap: true, q, aK: n }));
  if (o.spine !== false) {
    const vert = Object.assign(v1 ? { style: 'v1' } : {}, o.vert || {});
    const sp = vertebralArch([[0, 0, d / 2 + 0.02], [0, h / 2, d / 2 + 0.05], [0, h, d / 2 + 0.02]], { pitch: Math.max(0.1, r0 * 3.4), scale: () => r0 / 0.045 * 0.9, q, back: [0, 0, 1], vert });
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
// (a soft ring where the rod goes in, at the body's top)}. (WP-10's plain machine: the factory's kinds use spinePiston)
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
// the folds' outer crests (squash it by scaling its group; BREATHE ripples it). (The factory's kinds use ribBellows)
export function bellowsGeo(o = {}) {
  const q = o.q === undefined ? 1 : o.q, r0 = o.r0 || 0.3, r1 = o.r1 || 0.42, h = o.h || 0.6, folds = o.folds || 7, per = Math.max(3, qn(4, q, 3));
  const prof = [[0, 0], [r0 * 0.9, 0]];
  for (let i = 0; i <= folds * per; i++) { const f = i / (folds * per), ph = f * folds * TAU; prof.push([r0 + (r1 - r0) * (0.5 - 0.5 * Math.cos(ph)), f * h]); }
  prof.push([r0 * 0.9, h], [0, h]);
  return latheX(prof, { seg: o.seg || 22, q, aW: (f) => sstep(0.04, 0.12, f) * (1 - sstep(0.88, 0.96, f)) });
}
// a glass vessel from a profile [[r, y], ...] (bottom to top, open at the top): {glass, fluid (the same, inset by the wall
// and closed: aT its height fraction - the fluid shader keeps what is under its level), cap (a ring at the neck, or null)}.
// (A plain bottle: the factory's kinds use flask, or give vessel a lobed profile and grow it into bone)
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
// the shaft and the faint bow of a real bone; aT along it. (A plain tube of bone: the factory's kinds use longBone)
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
// carrier's), two bone runners under it for the cradle, and inside a ribbed floor and a low seat, hide on ribs, where she
// sits upright, her knees up. No seam splits and nothing of it is clear. It is sized from the people it carries (person.js's
// figures, measured): the tallest captive (1.85 m) sitting upright reaches 1.30 m above the seat, 1.46 m with a top bun,
// her hanging arms 0.45 m to each side - the cabin keeps 3 cm round every captive of 1.50 - 1.85 m (the test seats them).
// Frame: along z, the nose at -z; x 0 and y dims.axis[1] its axis; y 0 its belly line (the runners and ribs dip 3 cm
// under it). Returns {shell (the hull, its right side (+x) open where the hatch closes), hatch (the panel over the
// opening, built round the car's axis: put it at dims.axis and turn its rotation.z from 0 to dims.slide to open - it
// slides up round the hull over the roof), pad (the seat's hides), frame (bone: the opening's frame, the hatch's two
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
// ring (the frame it closes in)}; o.style 'scale' (WP-10b): irisScales' overlapping chitin scales in a knuckled ring
export function iris(o = {}) {
  if (o.style === 'scale') return irisScales(o);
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
// ------------------------------------------------------------------------------------------------- the pads
// What the hive seats or lays a captive on it has grown: a hide - a veined membrane - drawn taut over rigid ribs, its
// edges curving in from rib to rib and bound in tendon, tendons strained across it. Never a cushion, a quilt or a pillow;
// and never a sling: it lies flat over its ribs or falls away at its sides and closes round nobody (audit A3). A pad
// carries its own tissue in aP, so the lit shader draws its hide as hide and its tendon as tendon (bmat.js PADS: matte,
// in dark bone, amber and ichor) in whatever lit material its machine gives it, and through every merge (a far part may
// join it to the bone). aP is the tissue's code here + how taut it is (0 .. 0.99; the codes stand half a step inside the
// two numbers the shader tells a tissue by, so a pixel at an edge never takes one for another): a hide is taut where it
// crosses a rib, the rib showing through it, and slack between two. The ribs are the machine's bone, drawn with it; a pad
// that gives under her carries its own, of horn (ribsUnder's `horn`), dark, worn pale where the hide lies on it.
export const TISSUE = Object.freeze({ hide: 2.5, tendon: 4.5, horn: 6.5 });
// a hide over `ribs`: lines of points, each a rib's axis from one side of the pad to the other, all the same way, in
// their order along the pad (two at least; draw the ribs themselves with ribsUnder). o: r (the ribs' radius under it: a
// number, or (k) => m), out (the way the pad faces), cover (the share of each rib it reaches over: a number, or (f) =>
// share, f 0..1 along the pad), across (its columns, as shares of its half width from -1 to 1: more of them for ribs
// moulded to who lies on it - ribsUnder's rings are the same), under ((x, z) => the height no part of the hide itself
// rises over), sag (how deep it sinks between two ribs, as a share of their distance, or (x, z) => share), scallop (how far
// its edges curve in between two ribs, as a share of its half width), wrap ([first, last]: true rolls it over that rib and
// ends it underneath), straps (tendons strained along it: places across it, -1 .. 1, or [place at the first rib, at the
// last]), tie ([the rail along its first side, the one along its other]: lines of points as the ribs' first and last
// points run; ligaments hold the hide's edge to them in the windows between the ribs), seed, q. It lies HIDE over a rib
// (a little more where it bends down steeply past one, so that no rib comes through it), a tendon TENDON over that. aT
// along the pad, aW how free the hide is (0 on a rib), aK the span's index
export const HIDE = 0.0015, TENDON = 0.006;
const ROLL = 1.18;                                       // the radius, in ribs', of a hide's few rows rolled round an end rib (their chords clear it)
// the columns of a hide across its ribs (shares of its half width): o.across, or four near and three far
const columnsOf = (o, hero) => {
  const w = Array.isArray(o.across) ? o.across.slice(0, 64).map((x) => clamp(num(x, 0), -1, 1)).sort((a, b) => a - b) : [];
  return w.length > 1 && w[0] < w[w.length - 1] ? w : hero ? [-1, -0.45, 0.45, 1] : [-1, 0, 1];
};
// how far down its sinking a hide is at the fraction f from one rib to the next (0 on both, 1 between), and its slope: a
// skin strained over ribs, hollow between them and ridged where one stands under it (never the other way: that is a quilt)
const belly = (f) => 1 - Math.abs(2 * f - 1) ** 1.7, bellySlope = (f) => 3.4 * Math.sign(1 - 2 * f) * Math.abs(1 - 2 * f) ** 0.7;
export function hide(ribs, o = {}) {
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), rnd = seeded(num(o.seed, 7)), out = V3(fin3(o.out, [0, 1, 0]));
  if (out.lengthSq() < 1e-8) out.set(0, 1, 0);
  out.normalize();
  const lines = (Array.isArray(ribs) ? ribs : []).slice(0, 64).map(solidPath);
  while (lines.length < 2) lines.push([[0, 0, lines.length * 1e-3], [1e-3, 0, lines.length * 1e-3]]);
  const C = lines.map((l) => new THREE.CatmullRomCurve3(l.map(V3), false, 'centripetal')), n = C.length, len = C.map((c) => c.getLength());
  const rOf = (k) => (typeof o.r === 'function' ? pos(o.r(k), 0.012) : pos(o.r, 0.012)) + HIDE;
  const half = (k) => 0.5 * clamp(num(typeof o.cover === 'function' ? o.cover(k / (n - 1)) : o.cover, 0.78), 0.05, 1);
  const sagAt = typeof o.sag === 'function' ? o.sag : null, sagK = sagAt ? 0.13 : clamp(num(o.sag, 0.13), 0, 0.5), under = typeof o.under === 'function' ? o.under : null;
  const scK = clamp(num(o.scallop, 0.2), 0, 0.7), wrap = Array.isArray(o.wrap) ? o.wrap : [false, false];
  const P = new THREE.Vector3(), N = new THREE.Vector3(), D = new THREE.Vector3(), P2 = new THREE.Vector3(), N2 = new THREE.Vector3(), D2 = new THREE.Vector3(), Q = new THREE.Vector3(), mid = new THREE.Vector3();
  const t1 = new THREE.Vector3(), t2 = new THREE.Vector3(), t3 = new THREE.Vector3(), a = acc('aT', 'aW', 'aK', 'aP');
  // each span between two ribs: how deep it sinks, how far each edge curves in, and where the hide leaves the one rib and
  // meets the next (fractions of the way)
  const span = [];
  for (let k = 0; k + 1 < n; k++) {
    const pitch = Math.max(1e-6, C[k].getPointAt(0.5, t1).distanceTo(C[k + 1].getPointAt(0.5, t2))), leave = (r) => clamp(1.15 * r / pitch, 0.05, 0.3);
    span.push([0.85 + 0.3 * rnd(), scK * (0.65 + 0.7 * rnd()), scK * (0.65 + 0.7 * rnd()), leave(rOf(k)), 1 - leave(rOf(k + 1))]);
  }
  const put = (p, nn, u, v, t, w, k, tissue, taut) => {
    nn.normalize();
    a.pos.push(p.x, p.y, p.z); a.nor.push(nn.x, nn.y, nn.z); a.uv.push(u, v); a.aT.push(clamp(t)); a.aW.push(clamp(w)); a.aK.push(k); a.aP.push(tissue + 0.99 * clamp(taut));
  };
  // the grid of (rows x cols) vertices from `base`, every triangle wound with its own vertices' normals
  const weave = (base, rows, cols) => {
    const at = (arr, v, to) => to.set(arr[v * 3], arr[v * 3 + 1], arr[v * 3 + 2]);
    const tri = (i, j, k) => {
      at(a.pos, i, t3); at(a.pos, j, t1).sub(t3); at(a.pos, k, t2).sub(t3); t1.cross(t2);
      const up = t1.dot(t2.set(a.nor[i * 3] + a.nor[j * 3] + a.nor[k * 3], a.nor[i * 3 + 1] + a.nor[j * 3 + 1] + a.nor[k * 3 + 1], a.nor[i * 3 + 2] + a.nor[j * 3 + 2] + a.nor[k * 3 + 2]));
      if (up >= 0) a.idx.push(i, j, k); else a.idx.push(i, k, j);
    };
    for (let i = 0; i + 1 < rows; i++) for (let j = 0; j + 1 < cols; j++) { const v = base + i * cols + j, w = v + cols; tri(v, v + 1, w); tri(w, v + 1, w + 1); }
  };
  // rib k at the fraction t of its length: its axis there (p), the way the pad faces (nn), the way on along the pad (d)
  const rib = (k, t, p, nn, d) => {
    C[Math.min(n - 1, k + 1)].getPointAt(t, d).sub(C[Math.max(0, k - 1)].getPointAt(t, t1));
    C[k].getPointAt(Math.min(1, t + 0.03), t2).sub(C[k].getPointAt(Math.max(0, t - 0.03), t1));
    nn.crossVectors(d, t2);
    if (nn.lengthSq() < 1e-18) nn.copy(out); else nn.normalize();
    if (nn.dot(out) < 0) nn.negate();
    d.addScaledVector(nn, -d.dot(nn));
    if (d.lengthSq() < 1e-18) d.crossVectors(nn, t2);
    d.normalize();
    C[k].getPointAt(t, p);
  };
  // the rows along the pad: [rib, the fraction on to the next, the angle rolled past an end rib, which end]
  const W = columnsOf(o, hero), nc = W.length, roll = hero ? [1.15, 2.3] : [1.5], rows = [];
  if (wrap[0]) for (let i = roll.length - 1; i >= 0; i--) rows.push([0, 0, roll[i], -1]);
  const first = rows.length;                                             // (rib k's own row: first + k * per)
  for (let k = 0; k + 1 < n; k++) for (const f of hero ? [0, span[k][3], 0.5, span[k][4]] : [0, 0.5]) rows.push([k, f, 0, 0]);
  const per = hero ? 4 : 2;
  rows.push([n - 1, 0, 0, 0]);
  if (wrap[1]) for (const ang of roll) rows.push([n - 1, 0, ang, 1]);
  rows.forEach(([k, f, ang, end]) => {
    const b = belly(f), sp = span[Math.min(k, n - 2)], h = half(k) + (half(Math.min(n - 1, k + 1)) - half(k)) * f;
    for (const w of W) {
      // (its edge curves in, the columns inside it less and less: they stay in line over the ribs)
      const sc = w < 0 ? sp[1] : sp[2], t = 0.5 + w * h * (1 - (end ? 0.08 * ang : sc * b) * Math.abs(w) ** Math.min(2, 1 / Math.max(0.1, sc) - 1)), give = 1 - 0.4 * w ** 4;
      rib(k, t, P, N, D);
      if (end) {                                                        // rolled over the end rib, away from the pad and under it
        N.multiplyScalar(Math.cos(ang)).addScaledVector(D, end * Math.sin(ang));
        P.addScaledVector(N, rOf(k) * ROLL);
      } else {
        P.addScaledVector(N, rOf(k));
        if (f > 0) {
          rib(k + 1, t, P2, N2, D2);
          P2.addScaledVector(N2, rOf(k + 1));
          D.subVectors(P2, P);
          const pitch = Math.max(1e-6, D.length());
          P.addScaledVector(D, f); N.lerp(N2, f).normalize();
          const deep = sp[0] * (sagAt ? clamp(num(sagAt(P.x, P.z), 0.13), 0, 0.5) : sagK);
          P.addScaledVector(N, -deep * pitch * b * give);
          N.addScaledVector(D, deep * bellySlope(f) * give / pitch).normalize();
        }
        if (under) P.y = Math.min(P.y, num(under(P.x, P.z), P.y) - 0.003 * b);
      }
      a.pos.push(P.x, P.y, P.z); a.nor.push(N.x, N.y, N.z);             // (u across from the middle, v along: both in metres)
      a.uv.push((t - 0.5) * len[k], 0); a.aT.push(0); a.aW.push(clamp(b * (1 - w * w))); a.aK.push(Math.min(k, n - 2)); a.aP.push(TISSUE.hide + 0.99 * clamp(end ? 0.8 : (1 - b * give) ** 2));
    }
  });
  // over each rib the hide stands off as far as it must for its straight way down to the next row, on either side, to touch
  // the rib and not cut it (the tangent from that row's point to the rib's round), and where the rib bends, for its way
  // from column to column (a mitre)
  const off = [];
  for (let k = 0; k < n; k++) {
    const i = first + k * per, r = rOf(k), rc = r;
    off.push(r);
    for (let j = 0; j < nc; j++) {
      const v = (i * nc + j) * 3;
      rib(k, 0.5 + W[j] * half(k), P, N, D);
      let R = r;
      for (const e of [-1, 1]) {
        if (i + e < 0 || i + e >= rows.length) continue;
        t1.fromArray(a.pos, v + e * nc * 3).sub(P);
        const y = t1.dot(N), x = Math.abs(t1.dot(D)), rho = Math.hypot(x, y);
        if (rho > rc) R = Math.max(R, rc / Math.max(0.55, Math.cos(Math.max(0, Math.atan2(x, y) - Math.acos(rc / rho)))));
      }
      for (const e of [-1, 1]) {
        if (j + e < 0 || j + e >= nc) continue;
        const lean = N.dot(C[k].getPointAt(0.5 + W[j + e] * half(k), t1).sub(P).normalize());
        R = Math.max(R, rc / Math.max(0.55, Math.sqrt(Math.max(0, 1 - lean * lean))));
      }
      if (under) R = Math.min(R, r + 0.0004);
      off[k] = Math.max(off[k], R);
      P.addScaledVector(N, R);
      if (under) P.y = Math.min(P.y, num(under(P.x, P.z), P.y));
      P.toArray(a.pos, v);
    }
  }
  // how far along it each row is (the way its two edges' middle goes): v and aT
  const along = [];
  let v = 0, base = 0;
  for (let i = 0; i < rows.length; i++) {
    mid.fromArray(a.pos, i * nc * 3).add(t1.fromArray(a.pos, (i * nc + nc - 1) * 3)).multiplyScalar(0.5);
    if (i > 0) v += mid.distanceTo(Q);
    Q.copy(mid); along.push(v);
  }
  const L = Math.max(1e-6, v);
  for (let i = 0; i < rows.length; i++) for (let j = 0; j < nc; j++) { const x = i * nc + j; a.uv[x * 2 + 1] = along[i]; a.aT[x] = along[i] / L; }
  weave(0, rows.length, nc);
  if (hero) {
    // the rim: a tendon bound into each edge, from rib to rib
    const edge = (i, s) => (i * nc + (s ? nc - 1 : 0)) * 3;
    for (let s = 0; s < 2; s++) {
      base = a.pos.length / 3;
      for (let i = 0; i < rows.length; i++) {
        const E = P2.fromArray(a.pos, edge(i, s)), En = N2.fromArray(a.nor, edge(i, s)), taut = 1 - belly(rows[i][1]) * 0.8;
        D.fromArray(a.pos, edge(i, s) + (s ? -3 : 3)).sub(E).negate(); D.addScaledVector(En, -D.dot(En)).normalize();
        put(P.copy(E).addScaledVector(D, -0.006).addScaledVector(En, 0.001), N.copy(En), 0, along[i], along[i] / L, 0, 0, TISSUE.tendon, taut);
        put(P.copy(E).addScaledVector(D, 0.005).addScaledVector(En, -0.004), N.copy(D).addScaledVector(En, 0.25), 0.011, along[i], along[i] / L, 0, 0, TISSUE.tendon, taut * 0.6);
      }
      weave(base, rows.length, 2);
    }
    // the tendons strained along it, from rib to rib over the sinking hide: narrow between two ribs, spread on each
    for (const st of Array.isArray(o.straps) ? o.straps : []) {
      const w0 = num(Array.isArray(st) ? st[0] : st, 0), w1 = num(Array.isArray(st) ? st[1] : st, w0), hw = 0.0085 * (0.9 + 0.3 * rnd());
      const list = [], place = [];
      for (let k = 0; k < n; k++) place.push(0.5 + clamp(w0 + (w1 - w0) * k / (n - 1) + 0.07 * (rnd() - 0.5), -0.94, 0.94) * half(k));
      if (wrap[0]) list.push([0, 0, roll[1], -1], [0, 0, roll[0], -1]);
      for (let k = 0; k < n; k++) { list.push([k, 0, 0, 0]); if (k + 1 < n) list.push([k, 0.5, 0, 0]); }
      if (wrap[1]) list.push([n - 1, 0, roll[0], 1], [n - 1, 0, roll[1], 1]);
      base = a.pos.length / 3; v = 0;
      list.forEach(([k, f, ang, end], i) => {
        const t = place[k];
        rib(k, t, P, N, D);
        C[k].getPointAt(Math.min(1, t + 0.02), t2).sub(C[k].getPointAt(Math.max(0, t - 0.02), t1)).normalize(); D2.copy(t2);
        if (end) N.multiplyScalar(Math.cos(ang)).addScaledVector(D, end * Math.sin(ang));
        P.addScaledVector(N, (end ? rOf(k) * ROLL : off[k]) + 0.0005);
        if (f > 0) {                                                    // (halfway: drawn straight, sinking a little toward the hide)
          rib(k + 1, place[k + 1], P2, N2, t3);
          P2.addScaledVector(N2, off[k + 1] + 0.0005);
          const pitch = P.distanceTo(P2);
          P.lerp(P2, 0.5); N.add(N2).normalize(); P.addScaledVector(N, -sagK * 0.25 * pitch);
        }
        if (under) P.y = Math.min(P.y, num(under(P.x, P.z), P.y) + 0.0005);
        if (i > 0) v += P.distanceTo(Q);
        Q.copy(P);
        const wd = hw * (f > 0 ? 0.5 : end ? 0.8 : 1), up = f > 0 ? 0.6 : 1;
        for (const e of [-1, 0, 1]) put(P2.copy(P).addScaledVector(D2, e * wd).addScaledVector(N, e ? 0 : (TENDON - 0.0005) * up), N2.copy(N).addScaledVector(D2, e * 0.9), e * hw + 0.02, v, (k + f) / (n - 1), 0, 0, TISSUE.tendon, (f > 0 ? 0.35 : 1) - (e ? 0.3 : 0));
      });
      weave(base, list.length, 3);
    }
    // the ligaments: in each window between two ribs, from the hollow of the hide's edge to the rail beside it
    const tie = Array.isArray(o.tie) ? o.tie : [];
    for (let s = 0; s < 2; s++) if (Array.isArray(tie[s])) {
      const rail = new THREE.CatmullRomCurve3(solidPath(tie[s]).map(V3), false, 'centripetal');
      for (let k = 0; k + 1 < n; k++) {
        const E = Q.fromArray(a.pos, edge(first + k * per + 2, s)), x = (k + 0.5 + 0.3 * (rnd() - 0.5)) / (n - 1);
        rail.getPointAt(clamp(x), P2);
        D.subVectors(P2, E); const l = D.length(); if (l < 1e-4) continue;
        N.copy(out).addScaledVector(D, -out.dot(D) / (l * l)); if (N.lengthSq() < 1e-8) N.copy(out); N.normalize();
        D2.crossVectors(D, N).normalize();
        base = a.pos.length / 3;
        for (const [at, wd] of [[E, 0.0065], [P2, 0.003]]) for (const e of [-1, 1]) put(P.copy(at).addScaledVector(D2, e * wd), N2.copy(N), 0.01 + e * 0.008, at === E ? 0 : l, k / (n - 1), 0, k, TISSUE.tendon, at === E ? 0.7 : 0.4);
        weave(base, 2, 2);
      }
    }
  }
  return toGeo(a);
}
// the rigid ribs under a hide: each line of `ribs` as a rib of bone thickest where the hide lies on it, its ends drawn
// out to claws (so they hook over the rail they lie on), its rings where the hide's own columns cross it (so the hide
// never cuts into it), each turning a little about itself on its way across, as a rib does (and so no long face of one is
// ever edge-on to the eye all along it: a line of stray pixels through the hide, where a renderer's samples are coarse).
// o: r (the radius under the hide, 0.012), cover and across (as hide's), tip (the share of r left at their ends, 0.2),
// radial (their sides, 5), twist (rad end to end, 0.4), horn (true: of horn - TISSUE.horn - for a pad that gives), up (as
// hide's out), q
export function ribsUnder(ribs, o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = pos(o.r, 0.012), tip = clamp(num(o.tip, 0.2), 0.02, 1), n = Array.isArray(ribs) ? ribs.length : 0, list = [];
  const W = isHero(q) || o.across ? columnsOf(o, isHero(q)) : [];
  for (let k = 0; k < n; k++) {
    const h = 0.5 * clamp(num(typeof o.cover === 'function' ? o.cover(n > 1 ? k / (n - 1) : 0) : o.cover, 0.78), 0.05, 0.96);
    const ts = W.length ? [0].concat(W.map((w) => 0.5 + w * h), 1) : [0, 0.5, 1], line = solidPath(ribs[k]);
    const g = sweep(line, (t) => r * (Math.abs(t - 0.5) <= h ? 1 : 1 - (1 - tip) * (Math.abs(t - 0.5) - h) / Math.max(1e-6, 0.5 - h)), { ts, radial: clampI(num(o.radial, 5), 3, 12), q, up: Array.isArray(o.up) ? fin3(o.up, [0, 1, 0]) : undefined, aK: k, twist: num(o.twist, 0.4) * (k % 2 ? -1 : 1) / Math.max(1e-3, pathLength(line)) });
    if (o.horn) {
      const t = g.attributes.aT.array, p = new Float32Array(t.length);
      for (let i = 0; i < p.length; i++) p[i] = TISSUE.horn + 0.99 * clamp(0.95 - 0.8 * (2 * t[i] - 1) ** 4);
      g.setAttribute('aP', new THREE.BufferAttribute(p, 1));
    }
    list.push(g);
  }
  return list;
}
// The seats of the holding kinds, shaped so the seat's surface is exactly where the pose puts her origin (CLIENT 5.2's
// SEATS: o.h the surface's height, o.back the back's angle from vertical, o.arm [height, x] the rests; the defaults are
// that table's). The seat's middle is the origin's x, z; she faces -z, her back to +z. Returns {frame (bone: the rails and
// the ribs the hides are stretched over), pad (the hides and their tendons: their own tissue in aP), back (when the back
// tilts - the couch's: its bone, hinged at the hip line, its origin on the hinge - or null), backPad (that back's hide, on
// the same hinge - or null), hinge}. The membrane sling is never a seat
// (audit A3: the heart's chamber seats her on a couch). The transit car's seat is low (audit A4, errata 5.3): its surface
// 0.11 m above the car's floor, so she sits upright with her knees up, her feet on the floor. o.style 'v1' (WP-10b): WP-10's
// frames exactly (its vertebrae in the spined backs, its round ribs in the trough, its slats and its rounded pads - those
// too in the hide's own tissue; the art pass's are the default).
export const SEAT_DEFS = Object.freeze({
  chair: { h: 0.46, back: 0.08, arm: [0.66, 0.3] }, throne: { h: 0.62, back: 0.06, arm: [0.82, 0.32], tall: 1.6, spine: true },
  stool: { h: 0.48 }, bench: { h: 0.46, len: 1.6 }, seatN: { h: 0.48, back: 0.02, arm: [0.55, 0.34], spine: true },
  couch: { h: 0.55, back: 0.17, arm: [0.7, 0.33], hinge: true }, deep: { h: 0.42, back: 0.45, arm: [0.62, 0.34], tall: 1.2 },
  bed: { h: 0.62, lying: true }, trough: { h: 0.5, lying: true }, board: { h: 0.62, lying: true, raise: 0.35 },
  capsule: { h: 0.11, back: 0.1, tall: 0.62, w: 0.5, d: 0.44, low: true },
});
// a rib's axis from its left half (points from its left end to its middle, x <= 0), mirrored to the right
const ribLine = (half) => half.concat(half.slice(0, -1).reverse().map((p) => [-p[0], p[1], p[2]]));
export function seatGeo(type, o = {}) {
  const def = SEAT_DEFS[type] || SEAT_DEFS.couch, q = o.q === undefined ? 1 : o.q, rnd = seeded(o.seed || 9), v1 = o.style === 'v1' || o.style === 'tube';
  const h = num(o.h, def.h), bk = num(o.back, def.back || 0), arm = Array.isArray(o.arm) && o.arm.length > 1 ? [num(o.arm[0], 0.6), num(o.arm[1], 0.3)] : def.arm;
  const W = pos(o.w, def.w || 0.52), D = pos(o.d, def.d || 0.5), frame = [], pad = [], backs = [];
  // a leg: a knuckled bone curving out from under the seat to a splayed foot
  // (at: where it grows from - by default its own top, hidden under WP-10's pads; under a hide the frame's corner, its end
  // narrow enough to hide in the bone there)
  const leg = (x, z, top, at = null) => {
    const sx = Math.sign(x) || 1, sz = Math.sign(z) || 1, k = 0.018 + rnd() * 0.012;
    frame.push(sweep([at || [x * 0.94, top, z * 0.94], [x * 1.0, top * 0.55, z * 1.0], [x * 1.08 + sx * k, top * 0.2, z * 1.08 + sz * k], [x * 1.16 + sx * 0.05, 0.02, z * 1.16 + sz * 0.05]],
      (t) => 0.029 * (1.12 - 0.5 * t) * (1 + 0.3 * Math.exp(-(((t - 0.52) / 0.07) ** 2))) * (at ? 0.55 + 0.45 * sstep(0, 0.16, t) : 1), { radial: v1 ? 7 : 6, segs: 12, cap: true, knot: 0.13, q }));
  };
  // WP-10's rounded pads (style 'v1' only), in the hide's tissue
  const cushion = (cx, cy, cz, w, d, t, tilt = 0) => {
    const g = withAttr(sac({ r: [w / 2, t / 2, d / 2], seg: 16, ring: 10, stalk: 0, sq: [0.3, 0.45], q }), 'aP', TISSUE.hide + 0.4);
    if (tilt) g.rotateX(tilt);
    pad.push(g.translate(cx, cy, cz));
  };
  // a hide over `ribs` (their bone into `bone`), rolled over the rails before and behind them (o: hide's; rails: [the one
  // before, the one behind], each {at: its axis, r} - a seat's front and back spars - or none: rolled over the end ribs)
  const jit = seeded((o.seed || 9) + 77), RIB = 0.0095, LAY = RIB + HIDE;     // (LAY: how far under the surface a rib's axis lies)
  const stretch = (ribs, ho, rails = null, bone = frame, soft = pad) => {
    const r = ho.r || RIB, lines = rails ? [rails[0].at].concat(ribs, [rails[1].at]) : ribs, n = ribs.length;
    const cover = rails && typeof ho.cover === 'function' ? (f) => ho.cover((f * (n - 1) + 1) / (n + 1)) : ho.cover;    // (its share along the ribs alone)
    for (const g of ribsUnder(ribs, { r, cover, up: ho.out, radial: def.low ? 4 : 5, q })) bone.push(g);
    soft.push(hide(lines, Object.assign({ wrap: [true, true], seed: (o.seed || 9) + 31, q }, ho, { r: rails ? (k) => (k === 0 ? rails[0].r : k === lines.length - 1 ? rails[1].r : r) : r })));
  };
  // how a seat's rib lies across a tray: its middle a little under the surface, its ends claws hooked over the side rails
  // (hx out from the middle), swept `sw` toward the knees like a rib's
  // (grown, not cut to a gauge: rib i of n stands up to a sixth of its `gap` off its place and a little askew - the first
  // and the last less, beside the rails)
  const free = (i, n) => (i > 0 && i < n - 1 ? 1 : 0.3), uneven = (gap, i, n) => 0.33 * gap * (jit() - 0.5) * free(i, n);
  const askew = (line, i, n, along = 2, over = 0) => { const k = 0.11 * (jit() - 0.5) * free(i, n); return line.map((p) => { const c = p.slice(); c[along] += k * p[over]; return c; }); };
  const seatRib = (hx, z, sw, y = h) => ribLine([[-hx - 0.02, y - 0.085, z - sw], [-hx - 0.003, y - 0.028, z - sw * 0.8], [-hx * 0.6, y - LAY, z - sw * 0.3], [0, y - LAY, z]]);
  if (def.lying) {
    const L = pos(o.len, 1.95), y = h;
    if (type === 'trough') {
      // (the cage a ring here and there lighter: the ribs its hide lies on cost what that saves)
      frame.push(ribCage({ h: L, w: 0.72, d: 0.5, n: 8, open: 1.7, r0: 0.04, r1: 0.016, axis: 'z', flare: 0.35, seed: o.seed || 4, q: v1 ? q : q * 0.92, style: v1 ? 'tube' : undefined }).translate(0, y - 0.36, 0));
      for (const z of [-L * 0.36, L * 0.36]) { leg(-0.22, z, y - 0.3); leg(0.22, z, y - 0.3); }
      if (v1) cushion(0, y - 0.03, 0, 0.5, L * 0.92, 0.08);
      else {
        // its own flat ribs across the cage, their ends hooked on the cage's (a firm bed: the hide is no sling)
        const ribs = [], n = 8;
        for (let i = 0; i < n; i++) { const z = -L * 0.44 + L * 0.88 * i / (n - 1) + uneven(L * 0.88 / (n - 1), i, n); ribs.push(askew(ribLine([[-0.335, y - 0.035, z - 0.03], [-0.3, y - LAY - 0.002, z - 0.024], [-0.17, y - LAY, z - 0.01], [0, y - LAY - 0.001, z]]), i, n)); }
        // (narrower at the cage's narrow ends; far off its ribs are under it, their claws less than a pixel: not drawn)
        stretch(ribs, { cover: (f) => 0.74 - 0.14 * (2 * f - 1) ** 2, sag: 0.09, straps: [-0.5, 0.5] }, null, isHero(q) ? frame : []);
      }
    } else {
      const ry = y - (v1 ? 0.05 : 0.056);                 // (its side rails: under the ribs that hook over them)
      for (const sx of [-1, 1]) frame.push(spar([sx * W * 0.5, ry, L / 2], [sx * W * 0.5, ry, -L / 2], Object.assign({ r: 0.035, ends: 1.4, knobs: 3, seed: 2 + sx, q }, v1 ? {} : { r: 0.03, ends: 1.6, bow: 0.002, segs: 7 })));
      const lift = (z) => (def.raise && z > L * 0.15 ? (z - L * 0.15) * def.raise : 0);
      if (v1) {
        const nr = Math.max(4, Math.round(9 * q));
        for (let i = 0; i <= nr; i++) {
          const z = -L / 2 + L * i / nr, up = lift(z);
          frame.push(sweep([[-W * 0.52, y - 0.05 + up, z], [0, y - 0.09 + up, z], [W * 0.52, y - 0.05 + up, z]], 0.016, { radial: 5, segs: 8, cap: true, q, aK: i }));
        }
      }
      for (const z of [-L * 0.42, L * 0.42]) for (const sx of [-1, 1]) leg(sx * W * 0.46, z, y - 0.06, v1 ? null : [sx * W * 0.5, ry, z * 0.97]);
      if (v1) {
        cushion(0, y - 0.01, 0, W * 0.9, L * 0.82, 0.07);
        cushion(0, y + 0.04 + (def.raise ? 0.3 : 0), L * 0.4, W * 0.55, 0.22, 0.1);
      } else {
        // ribs across the side spars, hooked over them (under a raised head they stand up out of the spars like a chest's);
        // near the head they rise to a neck rest of bone under the hide - no pillow
        const ribs = [], n = 12, hx = W / 2 + 0.03, zn = L * 0.385;
        for (let i = 0; i < n; i++) {
          const z = -L * 0.44 + L * 0.9 * i / (n - 1) + uneven(L * 0.9 / (n - 1), i, n), up = lift(z) + 0.05 * Math.exp(-(((z - zn) / 0.07) ** 2));
          ribs.push(askew(ribLine([[-hx - 0.022, y - 0.1, z - 0.03], [-hx - 0.006, y - 0.045 + up * 0.3, z - 0.026], [-W * 0.46, y - LAY - 0.001 + up * 0.85, z - 0.018], [0, y - LAY + up, z]]), i, n));
        }
        stretch(ribs, { cover: 0.75, sag: 0.11, straps: [[-0.55, -0.45], [0.55, 0.45]] });
      }
    }
  } else if (def.low) {
    // a low seat standing on the floor (the transit car's): a ribbed bone tray, arched ribs over it with their hide's
    // top at h, a back on two bone struts and ribs, leaning back by bk; she sits upright on it, her knees up
    const nr = Math.max(2, Math.round(4 * q)), t = Math.max(0.04, h - 0.035), lite = { radial: 5, nseg: qn(v1 ? 4 : 3, q, 2), cap: true, q };
    for (let i = 0; i <= nr; i++) { const x = -W / 2 + W * i / nr; if (v1 || i === 0 || i === nr) frame.push(sweep([[x, 0.03, -D / 2], [x, 0.016, 0], [x, 0.03, D / 2]], 0.013, Object.assign({ aK: i }, lite))); }
    const yb = v1 ? 0.024 : 0.034;                     // (the hide rolled round them stays off the floor)
    for (const sz of [-1, 1]) frame.push(sweep([[-W / 2 - 0.02, yb + 0.004, sz * D / 2], [0, yb, sz * D / 2], [W / 2 + 0.02, yb + 0.004, sz * D / 2]], v1 ? 0.019 : 0.017, Object.assign(v1 ? { knot: 0.25 } : {}, lite)));
    const tall = pos(o.tall, def.tall), bz = D / 2 - 0.01, y0 = h - 0.02, at = (f, dz = 0) => [y0 + f * tall * Math.cos(bk) - dz * Math.sin(bk), bz + f * tall * Math.sin(bk) + dz * Math.cos(bk)];
    for (const sx of [-1, 1]) { const b = at(0, 0.03), m = at(0.5, 0.045), tp = at(1.02, 0.03); frame.push(sweep([[sx * W * 0.47, 0.03, b[1]], [sx * W * 0.45, m[0], m[1]], [sx * W * 0.42, tp[0], tp[1]]], (u) => 0.022 * (1.15 - 0.3 * u), Object.assign({}, lite, { nseg: qn(v1 ? 8 : 6, q, 3), knot: 0.22 }))); }
    if (v1) {
      cushion(0, 0.035 + t / 2, 0, W * 0.96, D * 0.94, t);
      const nb = Math.max(2, Math.round(3 * q));
      for (let i = 1; i <= nb; i++) { const p = at(0.1 + 0.88 * i / nb, 0.05); frame.push(sweep([[-W * 0.44, p[0], p[1]], [0, p[0] - 0.012, p[1] + 0.03], [W * 0.44, p[0], p[1]]], 0.012, Object.assign({ aK: i }, lite))); }
      const bp = withAttr(sac({ r: [W * 0.42, tall * 0.47, 0.05], seg: 16, ring: 10, stalk: 0, sq: [0.35, 0.45], q }), 'aP', TISSUE.hide + 0.4).translate(0, tall * 0.5, -0.02);
      pad.push(bp.applyMatrix4(new THREE.Matrix4().makeRotationX(bk)).translate(0, y0, bz));
    } else {
      const ribs = [], hx = W / 2, side = (z) => ({ at: [[-hx, yb + 0.003, z], [0, yb, z], [hx, yb + 0.003, z]], r: 0.0195 });
      for (let i = 0; i < 4; i++) { const z = -D * 0.34 + D * 0.68 * i / 3 + uneven(D * 0.68 / 3, i, 4); ribs.push(askew(ribLine([[-hx - 0.012, 0.022, z - 0.014], [-hx + 0.006, Math.max(0.03, h - 0.05), z - 0.011], [-hx * 0.62, h - LAY - 0.001, z - 0.004], [0, h - LAY - 0.002, z]]), i, 4)); }
      stretch(ribs, { cover: 0.78, sag: 0.1, straps: [-0.48, 0.48] }, [side(-D / 2), side(D / 2)]);
      const bribs = [], nb = 5, on = (x, f, dd, d) => { const p = at(f + dd / tall, -d); return [x, p[0], p[1]]; };
      for (let i = 0; i < nb; i++) {
        const f = 0.11 + 0.85 * i / (nb - 1) + uneven(0.85 / (nb - 1), i, nb), xs = W * (0.47 - 0.05 * f);
        bribs.push(ribLine([on(-xs - 0.026, f, -0.04, -0.036), on(-xs - 0.002, f, -0.018, -0.002), on(-xs * 0.58, f, -0.004, 0.036), on(0, f, 0, 0.044)]));
      }
      stretch(bribs, { cover: 0.76, sag: 0.1, out: [0, Math.sin(bk), -Math.cos(bk)], straps: [[-0.55, -0.4], [0.55, 0.4]], seed: (o.seed || 9) + 57 });
    }
  } else {
    const legs = type === 'stool' ? 3 : 4, len = type === 'bench' ? pos(o.len, def.len) : W;
    if (type === 'stool') for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.5; leg(Math.cos(a) * W * 0.36, Math.sin(a) * W * 0.36, h - 0.04); }
    else for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) leg(sx * len * 0.44, sz * D * 0.4, h - 0.04, v1 ? null : [sx * len * (type === 'bench' ? 0.44 : 0.48), h - 0.05, sz * D * 0.5]);
    void legs;
    // the seat's tray: two rails along the sides and two spars across, front and back (style 'v1': a tray of ribs)
    const nr = Math.max(3, Math.round((type === 'bench' ? 10 : 5) * q));
    for (let i = 0; i <= nr; i++) { const x = -len / 2 + len * i / nr; if (v1 || i === 0 || i === nr) frame.push(sweep([[x, h - 0.05, -D / 2], [x, h - 0.07, 0], [x, h - 0.05, D / 2]], 0.014, { radial: 5, segs: 8, cap: true, q, aK: i })); }
    for (const sz of [-1, 1]) frame.push(spar([-len / 2 - 0.02, h - 0.05, sz * D / 2], [len / 2 + 0.02, h - 0.05, sz * D / 2], Object.assign({ r: 0.022, ends: 1.5, knobs: 1, q }, v1 ? {} : { r: 0.018, ends: 1.7, bow: 0, knobs: 0, segs: 5, radial: 6 })));
    if (v1) cushion(0, h - 0.02, 0, len * 0.94, D * 0.92, 0.06);
    else if (type === 'bench') {
      // a bench's ribs lie the short way, hooked over its two long spars, the hide along it from end to end
      const n = 9, ribs = [], end = (sx) => ({ at: [[sx * len / 2, h - 0.05, -D / 2], [sx * len / 2, h - 0.062, 0], [sx * len / 2, h - 0.05, D / 2]], r: 0.0165 });
      for (let i = 0; i < n; i++) {
        const x = -len / 2 + len * (i + 1) / (n + 1) + uneven(len / (n + 1), i, n), hz = D / 2;
        const side = [[x - 0.012, h - 0.088, -hz - 0.03], [x - 0.01, h - 0.022, -hz - 0.004], [x - 0.004, h - LAY, -hz * 0.6], [x, h - LAY, 0]];
        ribs.push(askew(side.concat(side.slice(0, -1).reverse().map((p) => [p[0], p[1], -p[2]])), i, n, 0, 2));
      }
      stretch(ribs, { cover: 0.76, sag: 0.1, straps: [-0.5, 0.5] }, [end(-1), end(1)]);
    } else {
      const n = 5, ribs = [], rail = (sz) => ({ at: [[-len / 2, h - 0.05, sz * D / 2], [0, h - 0.05, sz * D / 2], [len / 2, h - 0.05, sz * D / 2]], r: 0.0235 });
      const side = (sx) => [[sx * len / 2, h - 0.045, -D / 2], [sx * len / 2, h - 0.062, 0], [sx * len / 2, h - 0.045, D / 2]];
      for (let i = 0; i < n; i++) ribs.push(askew(seatRib(len / 2, -D / 2 + D * (i + 1.25) / (n + 1) + uneven(D / (n + 1), i, n), 0.05 - 0.004 * i), i, n));
      // (narrower at the back, between the feet of the back's struts)
      stretch(ribs, { cover: (f) => 0.74 - 0.09 * Math.max(0, (f - 0.7) / 0.3), straps: [-0.52, 0.52], tie: [side(-1), side(1)] }, [rail(-1), rail(1)]);
    }
    if (type === 'bench' && o.stretcher !== false) frame.push(spar([-len / 2, 0.12, -0.55], [len / 2, 0.12, -0.55], Object.assign({ r: 0.026, ends: 1.4, q }, v1 ? {} : { segs: 7, radial: 6 })));
    if (type !== 'stool' && type !== 'bench') {
      const tall = pos(o.tall, def.tall || 0.75), bz = D / 2 - 0.02, back = [], hingeY = h - 0.04, soft = [], top = type === 'throne' ? 0.36 : 0.42;
      const cb = Math.cos(bk), sb = Math.sin(bk), by = (f) => [0, f * tall * cb, f * tall * sb];
      const on = (x, e, d) => [x, e * cb + d * sb, e * sb - d * cb];      // a place on the back: x, up along it, out toward her
      for (const sx of [-1, 1]) { const tp = by(1); back.push(spar([sx * W * 0.44, 0, 0], [sx * W * top, tp[1], tp[2]], { r: 0.03, ends: 1.5, knobs: 2, seed: 5 + sx, q })); }
      const slats = v1 ? Math.max(3, Math.round((type === 'throne' || type === 'deep' ? 9 : 6) * q)) : def.spine ? 3 : 0;   // (by default only the few that hold a spine)
      for (let i = 1; i <= slats; i++) {
        const f = v1 ? 0.12 + 0.86 * i / slats : 0.04 + 0.86 * i / slats, p = by(f), cw = W * 0.44 * (type === 'throne' ? 1 - 0.18 * f : 1), dip = type === 'throne' || type === 'deep' ? 0.06 : 0.035;
        back.push(sweep([[-cw, p[1], p[2]], [0, p[1] - 0.015, p[2] + dip], [cw, p[1], p[2]]], 0.015, { radial: 5, segs: 8, cap: true, q, aK: i }));
      }
      if (def.spine) back.push(vertebralArch(v1 ? [[0, 0.02, 0.05], [0, tall * 0.5, 0.075], [0, tall * 1.04, 0.04]] : [on(0, 0.045, -0.1), on(0, tall * 0.5, -0.075), on(0, tall * 1.04, -0.045)], { pitch: v1 ? 0.1 : 0.106, scale: (t) => 0.62 - 0.22 * t, q: q * 0.7, style: v1 ? 'v1' : undefined }));
      if (v1) {
        const g = withAttr(sac({ r: [W * 0.4, tall * 0.42, 0.045], seg: 16, ring: 10, stalk: 0, sq: [0.35, 0.45], q }), 'aP', TISSUE.hide + 0.4).translate(0, tall * 0.5, -0.03);
        soft.push(g.applyMatrix4(new THREE.Matrix4().makeRotationX(bk)));
      } else {
        // the back's ribs, hooked round its two struts and bowed a little toward her, their ends drooping like a chest's;
        // the hide from the small of her back to the top
        const n = clampI(Math.round(3.9 + tall * 3.7), 4, 10), ribs = [];
        for (let i = 0; i < n; i++) {
          const f0 = Math.min(0.13, 0.095 / tall), f = f0 + (0.965 - f0) * i / (n - 1) + uneven((0.965 - f0) / (n - 1), i, n), e = f * tall, xs = W * (0.44 + (top - 0.44) * f), dr = 0.055 - 0.02 * i / (n - 1);
          ribs.push(ribLine([on(-xs - 0.036, e - dr - 0.03, -0.012), on(-xs - 0.004, e - dr, 0.038), on(-xs * 0.56, e - dr * 0.3, 0.052), on(0, e, 0.0555)]));
        }
        const strut = (sx) => [0, 0.5, 1].map((f) => on(sx * W * (0.44 + (top - 0.44) * f), f * tall, 0.02));
        stretch(ribs, { cover: 0.74, out: [0, sb, -cb], straps: [[-0.56, -0.36], [0.56, 0.36]], tie: [strut(-1), strut(1)], seed: (o.seed || 9) + 57 }, null, back, soft);
      }
      const backGeo = mergeX(back.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0))), backPad = mergeX(soft);
      // the couch's back pivots on the hinge, its origin there: its bone and its hide kept apart (two materials, one
      // pivot); a fixed back joins the frame and the pads
      if (def.hinge) backs.push(backGeo, backPad);
      else { frame.push(backGeo.translate(0, hingeY, bz)); pad.push(backPad.translate(0, hingeY, bz)); }
      if (arm) for (const sx of [-1, 1]) {
        frame.push(spar([sx * arm[1], arm[0], -D * 0.42], [sx * arm[1], arm[0], D * 0.4], Object.assign({ r: 0.026, ends: 1.6, knobs: 1, q }, v1 ? {} : { segs: type === 'seatN' ? 6 : 9 })));
        frame.push(spar([sx * arm[1], h - 0.06, -D * 0.38], [sx * arm[1], arm[0], -D * 0.36], Object.assign({ r: 0.02, ends: 1.4, q }, v1 ? {} : { segs: type === 'seatN' ? 5 : 8 })));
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
// n seats of one type side by side along x, `pitch` apart (centred on the origin): {frame (bone), pad (every hide)};
// a hinged back is laid at its rest angle, its bone in frame and its hide in pad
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
// up from the floor on both sides to meet under a spine of vertebrae along the top (the keystone); bone, aK the rib.
// o.style 'band' (WP-10b): band ribs on rooted feet; 'v1': WP-10's arch exactly (its vertebrae in the keystone)
export function ribArch(span, rise, depth, o = {}) {
  const q = o.q === undefined ? 1 : o.q, n = o.n || Math.max(2, Math.round(depth / 0.32) + 1), r0 = o.r0 || 0.06, r1 = o.r1 || 0.035, list = [];
  for (let i = 0; i < n; i++) {
    const z = -depth / 2 + depth * (n === 1 ? 0.5 : i / (n - 1)), pts = [];
    for (let k = 0; k <= 12; k++) { const a = Math.PI * k / 12; pts.push([-Math.cos(a) * span / 2 * (1 + 0.06 * Math.sin(a)), Math.pow(Math.sin(a), 0.8) * rise, z]); }
    if (o.style === 'band') {
      list.push(ribBand(pts, r0 * 1.15, { k: 0.42, keel: 0.3, keelSide: 1, up: [0, 0, 1], aK: i, q, segs: 10, radial: 8, twist: 0, width: (t) => r1 / r0 + (1 - r1 / r0) * Math.abs(1 - 2 * t) ** 1.5 }));
      if (isHero(q)) for (const sx of [-1, 1]) list.push(rootFlare([sx * span / 2, 0, z], [0, 1, 0], r0 * 0.75, { q, seed: 7 + i * 3 + sx, h: r0 * 2.2, roots: 2, seg: 10, nv: 5 }));
    } else list.push(sweep(pts, (t) => r1 + (r0 - r1) * Math.abs(1 - 2 * t), { profile: FLAT(0.7), radial: 6, segs: 10, cap: true, aK: i, q, up: [0, 0, 1] }));
  }
  const keystone = vertebralArch([[0, rise + 0.02, -depth / 2 - 0.08], [0, rise + 0.05, 0], [0, rise + 0.02, depth / 2 + 0.08]], { pitch: 0.2, scale: () => r0 / 0.06 * 0.72, back: [0, 1, 0], q, style: o.style === 'v1' ? 'v1' : undefined });
  const kk = keystone.attributes.aK.array;
  for (let i = 0; i < kk.length; i++) kk[i] += n;
  list.push(keystone);
  for (const sx of [-1, 1]) list.push(spar([sx * span / 2, 0.04, -depth / 2 - 0.05], [sx * span / 2, 0.04, depth / 2 + 0.05], { r: r0 * 0.7, ends: 1.4, knobs: 3, q, seed: 3 + sx }));
  return mergeX(list.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aR', 0)));
}

// ================================================================================================= the forms (WP-10b)
// The art pass's vocabulary over the generators above, so a kind's model reads as one grown organism: bone that is bone
// (condyles, a crest turning along the shaft, its grain running lengthwise), conduits that breathe (cartilage rings, the
// soft wall swelling in segments between vertebral collars, flutes along it, flares where they grow into what they meet),
// junctions that fuse a part into the next (root flares, tendon wraps, bone clamps, knots), vessels held in claws, pistons
// whose rods are stacks of vertebrae in sleeves of ribs, bellows bound by ribs, plates studded with knuckles. Hero detail
// (processes, studs, roots, flutes) only at the near quality (q >= 0.7): the far quality keeps the silhouette, cheaply.
const isHero = (q) => (q === undefined ? 1 : q) >= 0.7;
const wrapA = (a) => Math.atan2(Math.sin(a), Math.cos(a));                    // an angle into -PI..PI
const bumpA = (a, c, w) => { const d = wrapA(a - c) / w; return Math.exp(-d * d); };   // a bump round a section, at c, w wide
const nAttr = (g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0);
// fail-soft inputs (CLIENT 0.2 #5): a size that is not a positive number takes its default; a count is a whole number in
// range; a point is three finite numbers; a path has finite points, and with fewer than two of them, or none apart,
// becomes a stub 1 mm long up +y from its first point - a junk request draws next to nothing, never throws or makes NaN
const pos = (v, d) => (typeof v === 'number' && Number.isFinite(v) && v > 0 ? v : d);
const cnt = (v, d, lo, hi) => clampI(Math.round(typeof v === 'number' && Number.isFinite(v) ? v : d), lo, hi);
const fin3 = (p, d = [0, 0, 0]) => (Array.isArray(p) ? [num(p[0], d[0]), num(p[1], d[1]), num(p[2], d[2])] : d.slice());
function solidPath(path) {
  const P = [];
  if (Array.isArray(path)) for (const p of path) if (Array.isArray(p)) P.push(fin3(p));
  if (!P.length) P.push([0, 0, 0]);
  let L = 0;
  for (let i = 1; i < P.length; i++) L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]);
  return P.length < 2 || L < 1e-6 ? [P[0], [P[0][0], P[0][1] + 1e-3, P[0][2]]] : P;
}
// the length of a smooth path (as the sweep measures it)
export function pathLength(path, closed = false) { return new THREE.CatmullRomCurve3(openClosed(solidPath(path), closed).map(V3), !!closed, 'centripetal').getLength(); }
// A tube whose radius changes round its section as well as along it: rad(t, a, s) is the radius at the length fraction t
// (s the same in metres) and the angle a round the section (0..2PI from the frame's normal toward its binormal). Normals
// come from the surface itself (central differences over the grid), so crests, flutes, heads and pinches light as they
// are shaped. o: ts | nseg | segs (rings a metre, 12), radial (8), minRadial, cap, closed, up, roll, twist (radians a
// metre), aT ('frac' | 'metres'), aW ((t, a) => weight, 1), aK, grain ('along': u runs along the part and v round it -
// the texture turned a quarter; by default u runs round and v along, as the sweep's, which the bio layers are painted
// for: bone's lamellae and fibres run along v)
export function tubeGrid(path, rad, o = {}) {
  const q = o.q === undefined ? 1 : o.q, closed = !!o.closed;
  path = openClosed(solidPath(path), closed);
  const curve = new THREE.CatmullRomCurve3(path.map(V3), closed, 'centripetal'), len = Math.max(1e-6, curve.getLength());
  let ts = o.ts;
  if (!ts) {
    const nseg = o.nseg ? Math.max(1, Math.round(o.nseg)) : clampI(Math.round(len * (o.segs || 12) * q), 4, o.maxSegs || 160);
    ts = [];
    for (let i = 0; i <= nseg; i++) ts.push(i / nseg);
  }
  const F = frames(path, ts, { closed, up: o.up, roll: o.roll, curve });
  const radial = Math.max(3, qn(o.radial || 8, q, o.minRadial || 4)), nr = ts.length, nc = radial + 1, tw = o.twist || 0;
  const P = new Float32Array(nr * nc * 3);
  let rsum = 0, rn = 0;
  for (let i = 0; i < nr; i++) {
    const t = ts[i], s = t * len, C = F.P[i], N = F.N[i], B = F.B[i];
    for (let j = 0; j < nc; j++) {
      const a = (j % radial) / radial * TAU, r = Math.max(0, num(rad(t, a, s), 0)), aa = a + tw * s, c = Math.cos(aa), sn = Math.sin(aa), k = (i * nc + j) * 3;
      P[k] = C.x + (N.x * c + B.x * sn) * r; P[k + 1] = C.y + (N.y * c + B.y * sn) * r; P[k + 2] = C.z + (N.z * c + B.z * sn) * r;
      rsum += r; rn++;
    }
  }
  const meanR = Math.max(1e-4, rsum / Math.max(1, rn)), circ = TAU * meanR, circQ = Math.max(0.05, Math.round(circ / 0.05) * 0.05);
  const a = acc('aT', 'aW', 'aK'), metres = o.aT === 'metres', along = o.grain === 'along', k0 = o.aK || 0;
  const p0 = new THREE.Vector3(), p1 = new THREE.Vector3(), dA = new THREE.Vector3(), dT = new THREE.Vector3(), n = new THREE.Vector3();
  const at = (i, j, out) => { const k = (i * nc + j) * 3; return out.set(P[k], P[k + 1], P[k + 2]); };
  for (let i = 0; i < nr; i++) {
    const t = ts[i], s = t * len, ip = i > 0 ? i - 1 : (closed ? nr - 2 : 0), inx = i < nr - 1 ? i + 1 : (closed ? 1 : nr - 1);
    for (let j = 0; j < nc; j++) {
      const jp = j > 0 ? j - 1 : radial - 1, jn = j < radial ? j + 1 : 1;
      dA.subVectors(at(i, jn, p1), at(i, jp, p0));
      dT.subVectors(at(inx, j, p1), at(ip, j, p0));
      n.crossVectors(dA, dT);
      if (dA.lengthSq() < 1e-12 || n.lengthSq() < 1e-16) {                      // a point (a tip): out from the path, or along it
        n.subVectors(at(i, j, p0), F.P[i]);
        if (n.lengthSq() < 1e-12) n.copy(F.T[i]).multiplyScalar(i === 0 && !closed ? -1 : 1);
      }
      n.normalize();
      at(i, j, p0);
      const f = j / radial, ang = (j % radial) / radial * TAU;
      a.pos.push(p0.x, p0.y, p0.z); a.nor.push(n.x, n.y, n.z);
      if (along) a.uv.push(s, f * circQ); else a.uv.push(f * circ, s);
      a.aT.push(metres ? s : t); a.aW.push(o.aW ? clamp(num(o.aW(t, ang, s), 1)) : 1); a.aK.push(k0);
    }
  }
  gridIdx(a, 0, nr, radial);
  if (o.cap && !closed) {
    for (const [i, sg] of [[0, -1], [nr - 1, 1]]) {
      const C = F.P[i], T = F.T[i], c0 = a.pos.length / 3, s = ts[i] * len;
      a.pos.push(C.x, C.y, C.z); a.nor.push(T.x * sg, T.y * sg, T.z * sg); a.uv.push(0, 0); a.aT.push(metres ? s : ts[i]); a.aW.push(0); a.aK.push(k0);
      for (let j = 0; j < nc; j++) {
        at(i, j, p0);
        a.pos.push(p0.x, p0.y, p0.z); a.nor.push(T.x * sg, T.y * sg, T.z * sg); a.uv.push(p0.x - C.x + p0.z - C.z, p0.y - C.y); a.aT.push(metres ? s : ts[i]); a.aW.push(0); a.aK.push(k0);
      }
      for (let j = 0; j < radial; j++) { if (sg > 0) a.idx.push(c0, c0 + 1 + j, c0 + 2 + j); else a.idx.push(c0, c0 + 2 + j, c0 + 1 + j); }
    }
  }
  return toGeo(a);
}
// a point, tangent and frame at the length fraction t of a path ({P, T, N, B} as THREE vectors)
export function frameAt(path, t, o = {}) { const F = frames(solidPath(path), [clamp(num(t, 0.5))], o); return { P: F.P[0], T: F.T[0], N: F.N[0], B: F.B[0], len: F.len }; }

// A long bone of the Hollow's own (never a human's): a bowed shaft whose section is a rounded triangle with a crest that
// turns along it, swelling at each end into a pair of condyles (the head wide across, a notch between its two knobs),
// tuberosities on the shaft; uv as the sweep's (v along it, the way bone's grain runs in bio_bone). o: r (0.035), ends
// (1.7: the heads over the shaft), crest (0.16), twist (0.7 rad end to end), condyles (0.32), knobs (2), bow (0.025),
// seed, aK, grain (tubeGrid's)
export function longBone(a, b, o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = pos(o.r, 0.035), ends = pos(o.ends, 1.7), rnd = seeded(o.seed || 5);
  a = fin3(a); b = fin3(b);
  if (Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) < 1e-4) b = [a[0], a[1] + 1e-3, a[2]];
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(d[0], d[1], d[2]) || 1e-3;
  const side = Math.abs(d[1]) / L < 0.9 ? [0, 1, 0] : [1, 0, 0], bow = (o.bow === undefined ? 0.025 : o.bow) * L * (rnd() < 0.5 ? -1 : 1);
  const mid = [a[0] + d[0] / 2 + side[0] * bow, a[1] + d[1] / 2 + side[1] * bow, a[2] + d[2] / 2 + side[2] * bow];
  const R = r * ends, e = Math.min(0.42, R * 1.25 / L), crest = o.crest === undefined ? 0.16 : o.crest, twist = o.twist === undefined ? 0.7 : o.twist;
  const cond = o.condyles === undefined ? 0.32 : o.condyles, c0 = rnd() * TAU, knobs = [];
  for (let i = 0; i < (o.knobs === undefined ? 2 : o.knobs); i++) knobs.push([0.22 + rnd() * 0.56, 0.1 + rnd() * 0.14, rnd() * TAU]);
  const rad = (t, ang) => {
    const ac = c0 + twist * t, x = Math.min(t, 1 - t), end = t < 0.5 ? -1 : 1;
    let v;
    if (x < e) { const u = (e - x) / e; v = R * Math.sqrt(Math.max(0, 1 - u * u)) * (0.86 + 0.14 * Math.sqrt(Math.max(0, 1 - u))); }
    else v = r + (R - r) * (Math.exp(-((t / (e * 2.2)) ** 2)) + Math.exp(-(((1 - t) / (e * 2.2)) ** 2)));
    const hw = Math.exp(-((x / (e * 1.5)) ** 2));                              // 1 at the heads, 0 along the shaft
    const ca = ac + Math.PI / 2 + 0.25 * end;
    v *= 1 + hw * cond * Math.cos(2 * (ang - ca)) - hw * 0.12 * bumpA(ang, ca + Math.PI / 2, 0.35) * (x < e ? 1 : 0.4);   // the condyles and the notch between
    v *= 1 + (1 - hw) * (crest * bumpA(ang, ac, 0.42) - 0.05 * Math.cos(3 * (ang - ac)));                                // the crest; a rounded triangle
    for (const k of knobs) v += r * k[1] * Math.exp(-(((t - k[0]) / 0.035) ** 2)) * bumpA(ang, k[2], 0.6);
    return v;
  };
  const ts = [0, e * 0.06, e * 0.2, e * 0.4, e * 0.65, e], mids = qn(o.segs || 9, q, 3);
  for (let i = 1; i < mids; i++) ts.push(e + (1 - 2 * e) * i / mids);
  ts.push(1 - e, 1 - e * 0.65, 1 - e * 0.4, 1 - e * 0.2, 1 - e * 0.06, 1);
  return tubeGrid([a, mid, b], rad, { ts, radial: o.radial || 10, minRadial: 6, q, aK: o.aK || 0, grain: o.grain, aW: () => 0 });
}

// A conduit or hose that reads as grown: cartilage rings (o.ribs a metre), the soft wall between them swelling in segments
// between vertebral collars and pinched where a collar grips it, flutes along it (o.flutes, near only), and flares at
// its ends where it grows into what it meets (o.flare: [start, end], how much wider; over o.flareLen metres). Returns
// {sheath, collars}: the sheath (any lit or membrane material; aT in metres along it, aW 1 on the soft wall and 0 on the
// rings, the pinches and the flares), the collars (bone, or null with o.collarEvery 0): a vertebral ring round the hose
// every o.collarEvery metres, with o.spines processes (near only). r a number or r(t). Seeded (o.seed) and uneven by o.jitter
// (0.35; 0 is regular): the collars' places, each segment's swell and a slow wander of the radius.
export function conduit(path, r, o = {}) {
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q);
  path = solidPath(path);
  const L = Math.max(1e-6, pathLength(path, o.closed)), r0 = Math.max(0, num(r, 0.05)), base = typeof r === 'function' ? (t) => Math.max(0, num(r(t), 0)) : () => r0;
  const ribs = Math.max(0, num(o.ribs, 9)), ribAmp = num(o.ribAmp, 0.2), sharp = pos(o.ribSharp, 10);
  const every = num(o.collarEvery, 0.9), nCol = every > 0 ? Math.min(64, Math.max(1, Math.round(L / every))) : 0;
  const bulge = num(o.bulge, 0.2), pinch = num(o.pinch, 0.22);
  const nfl = hero ? cnt(o.flutes, 7, 0, 16) : 0, flAmp = num(o.fluteAmp, 0.07);
  const fl = Array.isArray(o.flare) ? [num(o.flare[0], 0), num(o.flare[1], 0)] : [0, 0], fLen = pos(o.flareLen, Math.max(0.12, base(0) * 3));
  // grown, not extruded (o.jitter, 0.35; seeded): the collars set unevenly, each segment swelling its own amount, the
  // radius wandering slowly along the run
  const jit = clamp(num(o.jitter, 0.35)), rj = seeded((o.seed || 3) * 7 + 1), sw = [], wp = [rj() * TAU, rj() * TAU];
  const nr = Math.max(1, Math.round(L * ribs)), cs = [];
  for (let k = 0; k < nCol; k++) cs.push(clamp(((k + 0.5) + (rj() - 0.5) * 0.7 * jit) / nCol) * L);
  for (let k = 0; k <= nCol; k++) sw.push(1 + (rj() - 0.5) * 1.2 * jit);
  const half = nCol ? L / nCol / 2 : 1;
  const segK = (s) => { let k = 0; for (const c of cs) if (s > c) k++; return sw[k] || 1; };
  const seg = (s) => { if (!nCol) return 1; let dm = Infinity; for (const c of cs) dm = Math.min(dm, Math.abs(s - c)); return Math.min(1, dm / half); };
  const wander = (s) => 1 + jit * 0.16 * (Math.sin(s * 2.3 + wp[0]) * 0.6 + Math.sin(s * 5.1 + wp[1]) * 0.4);
  const ring = (s) => (ribs > 0 ? Math.pow(Math.max(0, Math.cos(TAU * s / L * nr)), sharp) : 0);
  const flare = (s) => fl[0] * Math.pow(Math.max(0, 1 - s / fLen), 2.4) + fl[1] * Math.pow(Math.max(0, 1 - (L - s) / fLen), 2.4);
  const rad = (t, ang, s) => {
    const g = seg(s), rg = ring(s);
    let v = base(t) * wander(s) * (1 + ribAmp * rg) * (1 + bulge * segK(s) * Math.pow(Math.sin(Math.PI / 2 * g), 1.4) * (1 - 0.6 * rg) - pinch * Math.pow(1 - g, 6));
    if (nfl) v *= 1 + flAmp * (Math.pow(0.5 + 0.5 * Math.cos(nfl * ang), 3) - 0.3) * (1 - rg);
    return v * (1 + flare(s));
  };
  const per = Math.max(2, Math.round(3 * q)), radial = nfl ? Math.max(o.radial || 0, nfl * 3) : (o.radial || 8);
  const sheath = tubeGrid(path, rad, { nseg: Math.max(4, ribs > 0 ? nr * per : Math.round(L * 14 * q)), radial, minRadial: 6, q: nfl ? 1 : q, closed: o.closed, up: o.up, aT: 'metres', aK: o.aK || 0,
    cap: o.cap, grain: o.grain, aW: (t, ang, s) => (1 - ring(s)) * Math.min(1, seg(s) * 3) * (1 - Math.min(1, flare(s) * 3)) });
  let collars = null;
  if (nCol) {
    const list = [];
    cs.forEach((c, k) => { const t = c / L, rr = base(t) * wander(c) * (1 + ribAmp) * (1 - pinch * 0.7); list.push(collarAt(path, t, rr, { q, spines: o.spines, seed: (o.seed || 3) + k * 7, aK: k, closed: o.closed, up: o.up, w: o.collarW })); });
    collars = mergeX(list);
  }
  return { sheath, collars };
}
// A vertebral collar round a tube at the length fraction t of its path (r the tube's radius there): a thick ring of bone,
// flattened along the tube, with a ridge round it and o.spines processes (near only: 3 - a spinous and two transverse -
// angled back along the tube), and knobs where they leave it. aK o.aK. o.w (its width along the tube, r * 0.7)
export function collarAt(path, t, r, o = {}) {
  r = pos(r, 0.05);
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), f = frameAt(path, t, { closed: o.closed, up: o.up }), rnd = seeded(o.seed || 3);
  const w = o.w || r * 0.8, th = Math.max(0.006, r * 0.26), R = r + th * 0.7, nseg = qn(22, q, 8), a0 = o.a0 === undefined ? rnd() * TAU : o.a0;
  const dirA = (a) => { const c = Math.cos(a), s = Math.sin(a); return [f.N.x * c + f.B.x * s, f.N.y * c + f.B.y * s, f.N.z * c + f.B.z * s]; };
  const up = [f.T.x, f.T.y, f.T.z], at = (d, k, back = 0) => [f.P.x + d[0] * k - up[0] * back, f.P.y + d[1] * k - up[1] * back, f.P.z + d[2] * k - up[2] * back];
  // the neural ring: thicker on the body's side (the vertebral body swelling under the hose), a lip round its rims
  const ringPts = [];
  for (let i = 0; i < nseg; i++) { const a = i / nseg * TAU, d = dirA(a), k = R + th * 0.9 * bumpA(a, a0 + Math.PI, 0.9); ringPts.push(at(d, k)); }
  const lip = (u) => [Math.cos(u) * (1 + 0.16 * Math.pow(Math.abs(Math.cos(u)), 8)), (w / th / 2) * Math.sin(u) * (1 - 0.2 * Math.pow(Math.sin(u), 8))];
  const parts = [sweep(ringPts, (u) => th * (1 + 0.55 * bumpA(u * TAU, a0 + Math.PI, 0.8)), { closed: true, profile: hero ? lip : FLAT(w / th / 2), radial: hero ? 10 : 6, nseg, q: 1, up })];
  if (hero) {
    // a spinous process: a blade swept back along the hose; two transverse processes, knobbed at their tips
    const ns = cnt(o.spines, 3, 0, 8);
    for (let k = 0; k < ns; k++) {
      const a = a0 + (k === 0 ? 0 : (k % 2 ? 1 : -1) * (1.75 + 0.25 * rnd())), d = dirA(a), len = r * (k === 0 ? 1.9 : 1.2) * (0.85 + 0.3 * rnd()), back = len * (k === 0 ? 0.85 : 0.35);
      const pts = [at(d, R * 0.92), at(d, R + len * 0.45, back * 0.25), at(d, R + len * 0.85, back * 0.7), at(d, R + len, back)];
      const tip = k === 0 ? (u) => th * (1.5 - 1.42 * Math.pow(u, 0.9)) : (u) => th * (1.05 - 0.55 * u + 0.5 * Math.exp(-(((u - 1) / 0.14) ** 2)));
      parts.push(sweep(pts, tip, { radial: 6, nseg: qn(6, q, 3), cap: true, q, profile: FLAT(k === 0 ? 0.42 : 0.7), up }));
    }
  }
  return mergeX(parts.map((g) => withAttr(nAttr(g), 'aK', o.aK || 0)));
}
// Where a tube grows into a surface: a flared fillet from the tube's radius r (at height o.h over the surface) to
// r * o.spread at its foot, its lip splitting into o.roots roots that crawl out over the surface (near only), tapering,
// seeded. at: the point on the surface under the tube's centre line; n: the surface's normal (the tube leaves along it).
// One geometry for the tube's own material (aW 0: it never breathes). o: h (r * 3), spread (2.2), roots (5), seg (20), nv (9)
export function rootFlare(at, n, r, o = {}) {
  at = fin3(at); n = fin3(n); r = pos(r, 0.05);
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), rnd = seeded(o.seed || 21);
  const h = o.h || r * 3, spread = o.spread || 2.2, R = r * spread, nRoot = hero ? (o.roots === undefined ? 5 : o.roots) : 0, prof = [], nv = qn(o.nv || 9, q, 4);
  for (let i = 0; i <= nv; i++) { const f = i / nv; prof.push([r + (R - r) * Math.pow(f, 2.4), h * (1 - f)]); }
  const parts = [latheX(prof.reverse(), { seg: qn(o.seg || 20, q, 8), q: 1, aK: 0 })];
  for (let k = 0; k < nRoot; k++) {
    // a buttress: rising out of the flare's lip, arching a little, then gripping down onto the surface and tapering out
    const a = (k + 0.3 + rnd() * 0.4) / nRoot * TAU, len = r * (2.6 + rnd() * 2.2), sw = (rnd() - 0.5) * 0.7, pts = [];
    for (let i = 0; i <= 6; i++) {
      const f = i / 6, aa = a + sw * f * f, rr = R * 0.55 + len * f, y = h * 0.42 * Math.pow(1 - f, 1.6) + r * 0.18 * Math.sin(Math.PI * Math.min(1, f * 1.4)) + r * 0.04;
      pts.push([Math.cos(aa) * rr, y, Math.sin(aa) * rr]);
    }
    parts.push(sweep(pts, (u) => r * (0.62 - 0.5 * Math.pow(u, 0.65)) * (1 + 0.22 * Math.exp(-(((u - 0.45) / 0.08) ** 2))), { radial: 6, nseg: qn(9, q, 3), cap: true, q, profile: FLAT(0.6), up: [0, 1, 0] }));
  }
  const g = mergeX(parts.map(nAttr)), dir = new THREE.Vector3(n[0], n[1], n[2]);
  if (dir.lengthSq() < 1e-9) dir.set(0, 1, 0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UP, dir.normalize())).translate(at[0], at[1], at[2]);
  return g;
}
// A tendon bound round a tube: a flat band wound o.turns times round the path between the fractions t0 and t1, over a
// tube of radius r (sinew); aK o.aK
export function tendonWrap(path, t0, t1, r, o = {}) {
  path = solidPath(path); t0 = clamp(num(t0, 0)); t1 = clamp(num(t1, 1)); r = pos(r, 0.05);
  const q = o.q === undefined ? 1 : o.q, turns = Math.min(40, pos(o.turns, 3)), th = pos(o.th, Math.max(0.003, r * 0.1)), w = pos(o.w, r * 0.32);
  const n = qn(Math.round(turns * 12), q, 8), ts = [];
  for (let i = 0; i <= n; i++) ts.push(t0 + (t1 - t0) * i / n);
  const F = frames(path, ts, { closed: o.closed, up: o.up }), pts = [], a0 = o.a0 || 0, rr = r + th * 0.9;
  for (let i = 0; i <= n; i++) { const a = a0 + turns * TAU * i / n, c = Math.cos(a), s = Math.sin(a), P = F.P[i], N = F.N[i], B = F.B[i]; pts.push([P.x + (N.x * c + B.x * s) * rr, P.y + (N.y * c + B.y * s) * rr, P.z + (N.z * c + B.z * s) * rr]); }
  return sweep(pts, w, { profile: FLAT(th / w), radial: 6, nseg: n, cap: true, q: 1, up: [F.T[0].x, F.T[0].y, F.T[0].z], aK: o.aK || 0 });
}
// A clamp of bone round a tube at the length fraction t (r the tube's radius): a thick band, two lugs on its sides with a
// pin through them; o.to: a point it is braced to (a strut of bone from its lug). aK o.aK
export function boneClamp(path, t, r, o = {}) {
  r = pos(r, 0.05);
  const q = o.q === undefined ? 1 : o.q, f = frameAt(path, t, { closed: o.closed, up: o.up }), th = Math.max(0.006, r * 0.24), w = pos(o.w, r * 0.9), R = r + th * 0.8;
  const nseg = qn(18, q, 8), pts = [], up = [f.T.x, f.T.y, f.T.z];
  for (let i = 0; i < nseg; i++) { const a = i / nseg * TAU, c = Math.cos(a), s = Math.sin(a); pts.push([f.P.x + (f.N.x * c + f.B.x * s) * R, f.P.y + (f.N.y * c + f.B.y * s) * R, f.P.z + (f.N.z * c + f.B.z * s) * R]); }
  const parts = [sweep(pts, th, { closed: true, profile: FLAT(w / th / 2), radial: 6, nseg, q: 1, up })];
  for (const sg of [-1, 1]) {
    const dir = [f.B.x * sg, f.B.y * sg, f.B.z * sg], P0 = [f.P.x + dir[0] * R, f.P.y + dir[1] * R, f.P.z + dir[2] * R], P1 = [P0[0] + dir[0] * th * 2.6, P0[1] + dir[1] * th * 2.6, P0[2] + dir[2] * th * 2.6];
    parts.push(sweep([P0, P1], (u) => th * (1.25 - 0.3 * u), { radial: 6, nseg: 2, cap: true, q, profile: FLAT(0.55), up }));
    if (isHero(q)) parts.push(sweep([[P1[0] - up[0] * w * 0.75, P1[1] - up[1] * w * 0.75, P1[2] - up[2] * w * 0.75], [P1[0] + up[0] * w * 0.75, P1[1] + up[1] * w * 0.75, P1[2] + up[2] * w * 0.75]], th * 0.45, { radial: 5, nseg: 1, cap: true, q }));
  }
  if (Array.isArray(o.to)) { const P0 = [f.P.x + f.B.x * (R + th * 2), f.P.y + f.B.y * (R + th * 2), f.P.z + f.B.z * (R + th * 2)]; parts.push(longBone(P0, fin3(o.to, P0), { r: th * 0.9, ends: 1.6, knobs: 1, q, seed: o.seed || 4 })); }
  return mergeX(parts.map((g) => withAttr(nAttr(g), 'aK', o.aK || 0)));
}
// A knot of bone where parts meet (a lumpy growth that fuses them): a sac of radius r with seeded lobes, at `at`
export function boneKnot(at, r, o = {}) {
  at = fin3(at); r = pos(r, 0.05);
  const q = o.q === undefined ? 1 : o.q, rnd = seeded(o.seed || 31), lobes = [];
  for (let i = 0; i < cnt(o.lobes || 6, 6, 1, 16); i++) lobes.push([0.4 + rnd() * 2.3, rnd() * TAU, 0.18 + rnd() * 0.22, 0.4 + rnd() * 0.3]);
  return nAttr(sac({ r: [r * (o.sx || 1), r * (o.sy || 0.85), r * (o.sz || 1)], c: at, lobes, stalk: 0, seg: 14, ring: 9, q }));
}
// A vertebra of the Hollow's (vertebra's default since WP-10b; same frame and options: on +y, its back +z, the foramen
// along y): a waisted body with a lip at each rim (near only), a neural ring taller than it is thick, a long spinous
// process raking back and down to a point as a blade, transverse processes ending in tubercles, and (near, with
// o.artic: spineColumn's) the articular processes over and under the ring that lock a column together. No heavier than
// WP-10's vertebra at any quality (so no spine, cage, arch or seat built of it is). aK 0
function vertebraX(o = {}) {
  const q = o.q === undefined ? 1 : o.q, r = pos(o.r, 0.09), h = pos(o.h, 0.07), proc = pos(o.proc, 0.12), trans = pos(o.trans, 0.1), hero = isHero(q);
  const body = latheX(hero ? [[0, -h / 2], [r * 0.84, -h / 2], [r, -h * 0.42], [r * 0.95, -h * 0.3], [r * 0.8, 0], [r * 0.95, h * 0.3], [r, h * 0.42], [r * 0.84, h / 2], [0, h / 2]]
    : [[0, -h / 2], [r * 0.86, -h / 2], [r, -h * 0.36], [r * 0.8, 0], [r, h * 0.36], [r * 0.86, h / 2], [0, h / 2]], { seg: hero ? 11 : 4, q });
  const ringR = r * 0.5, cz = r * 0.84 + ringR;
  const ring = sweep(pathArc([0, 0, cz], ringR, 0, TAU, 12), r * 0.16, { closed: true, radial: 5, nseg: qn(9, q, 6), q, profile: FLAT(0.62) });
  const spine = sweep([[0, h * 0.2, cz + ringR * 0.75], [0, -h * 0.05, cz + ringR + proc * 0.45], [0, -h * 0.6, cz + ringR + proc * 0.9], [0, -h * 1.25, cz + ringR + proc * 1.12]],
    (t) => r * (0.27 - 0.245 * Math.pow(t, 0.85)), { radial: 5, nseg: qn(4, q, 2), cap: true, q, profile: FLAT(0.42), up: [0, 1, 0] });
  const sides = [-1, 1].map((sx) => sweep([[sx * r * 0.6, h * 0.08, r * 0.74], [sx * (r + trans * 0.5), h * 0.16, r * 0.86], [sx * (r + trans), -h * 0.06, r * 1.02]],
    (t) => r * (0.19 - 0.08 * t + 0.08 * Math.exp(-(((t - 1) / 0.16) ** 2))), { radial: 5, nseg: qn(3, q, 2), cap: true, q, profile: FLAT(0.65) }));
  const parts = [body, ring, spine, ...sides];
  if (hero && o.artic) for (const sy of [-1, 1]) for (const sx of [-1, 1]) parts.push(sweep([[sx * ringR * 0.62, sy * h * 0.18, cz - ringR * 0.25], [sx * ringR * 0.72, sy * h * 0.66, cz - ringR * 0.05]], (t) => r * (0.1 - 0.055 * t), { radial: 3, nseg: 1, cap: true, q }));
  return mergeX(parts.map((g) => withAttr(withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0)));
}
// A spine as a column or a stalk: vertebralArch's vertebrae (same path and options), discs between them (o.discs: their
// radius over the vertebra's body, 0.86) and a ligament down their backs binding the spinous processes:
// {bone, discs (cartilage or flesh; aK the disc's index), ligament (sinew)}
export function spineColumn(path, o = {}) {
  path = solidPath(path);
  const sc0 = typeof o.scale === 'function' ? o.scale : () => 1, scale = (t) => Math.max(0.05, num(sc0(t), 1));
  const q = o.q === undefined ? 1 : o.q, pitch = pos(o.pitch, 0.16), r = pos(o.vert && o.vert.r, 0.09);
  const bone = vertebralArch(path, Object.assign({}, o, { pitch, scale, vert: Object.assign({ artic: true }, o.vert || {}, { r }) }));
  const len = pathLength(path), st = [0];
  while (st.length < 400) { const last = st[st.length - 1], nx = last + pitch * Math.max(0.05, scale(Math.min(1, last / len))); if (nx > len + pitch * 0.3) break; st.push(nx); }
  const n = st.length, ts = st.map((v) => (n === 1 ? 0.5 : v / st[n - 1]));
  const sMid = Math.max(0.05, scale(0.5)), h = Math.min(r * 1.4, Math.max(r * 0.45, 0.62 * pitch / sMid));
  const mids = [];
  for (let i = 0; i + 1 < n; i++) mids.push((ts[i] + ts[i + 1]) / 2);
  const F = mids.length ? frames(path, mids, { up: o.back || [0, 0, 1], roll: o.roll || 0 }) : null, discs = [], m = new THREE.Matrix4(), S = new THREE.Vector3();
  const dr = pos(o.discs, 0.86);
  for (let i = 0; i < mids.length; i++) {
    const s = scale(mids[i]), gap = Math.max(0.004, (st[i + 1] - st[i]) - h * s * 0.92);
    const g = latheX([[0, -gap / 2], [r * dr * 0.92, -gap / 2], [r * dr, 0], [r * dr * 0.92, gap / 2], [0, gap / 2]], { seg: 12, q, aK: i });
    const X = new THREE.Vector3().crossVectors(F.T[i], F.N[i]);
    m.makeBasis(X, F.T[i], F.N[i]).scale(S.set(s, 1, s)).setPosition(F.P[i]);
    discs.push(g.applyMatrix4(m));
  }
  // the ligament: along the backs, through the roots of the spinous processes
  const lig = [], LT = []; for (let i = 0; i <= 24; i++) LT.push(i / 24);
  const FL = frames(path, LT, { up: o.back || [0, 0, 1], roll: o.roll || 0 });
  for (let i = 0; i <= 24; i++) { const s = scale(LT[i]), off = r * (0.84 + 1.0 + 0.2) * s; lig.push([FL.P[i].x + FL.N[i].x * off, FL.P[i].y + FL.N[i].y * off, FL.P[i].z + FL.N[i].z * off]); }
  const ligament = sweep(lig, (t) => r * 0.11 * scale(t), { radial: 5, segs: 10, q, cap: true });
  return { bone, discs: discs.length ? mergeX(discs) : null, ligament };
}
// A rib, or any band of bone that should read as one: a flattened section (its broad face square to o.up's side, thin
// across it), a knob of a head at its start, broadest a third along, tapering to its tip, a keel along its outer face,
// a slight twist; uv as the sweep's (v along it). path as sweep's; w its broadest half-width. o: k (thickness over width, 0.34), head
// (1.3), tip (its width over w at the tip, 0.3), keel (0.25), keelSide (+1 or -1: which face carries it), twist (rad end
// to end, 0.35), up, radial (8; 4 at the far quality: the band's edges and faces), segs (rings a metre, 14) up to maxSegs
// rings in all (24: the band's shape is smooth, so a long rib needs no more rings than a short one), packed toward the
// head near (its knob), aK, width ((t) => its width over w along it, instead of a rib's)
export function ribBand(path, w, o = {}) {
  path = solidPath(path); w = pos(w, 0.04);
  const q = o.q === undefined ? 1 : o.q, k = Math.min(1, pos(o.k, 0.34)), head = Math.max(0, num(o.head, 1.3)), tipW = Math.max(0.01, num(o.tip, 0.3));
  const keel = num(o.keel, 0.25), side = o.keelSide === 1 ? 1 : -1, L = Math.max(1e-3, pathLength(path)), hero = isHero(q);
  const width = typeof o.width === 'function' ? (t) => w * Math.max(0.01, num(o.width(t), 1)) : (t) => w * ((0.66 + 0.34 * Math.sin(Math.PI * Math.min(1, t * 1.5 + 0.1))) * (1 - (1 - tipW) * sstep(0.45, 1, t)) + (head - 0.66) * Math.exp(-((t / 0.045) ** 2)));
  const rad = (t, a) => {
    const kk = k + (1 - k) * Math.exp(-((t / 0.05) ** 2)), c = Math.cos(a), sn = Math.sin(a);
    return width(t) * (1 / Math.sqrt(c * c + (sn / kk) ** 2) + keel * kk * bumpA(a, side * Math.PI / 2, 0.32));
  };
  const nr = clampI(Math.round(Math.min(L * (o.segs || 14), o.maxSegs || 24) * q * (hero ? 1 : 0.8)), hero ? 4 : 3, 160), ts = [];
  for (let i = 0; i <= nr; i++) { const u = i / nr; ts.push(hero ? u - 0.5 * u * Math.pow(1 - u, 4) : u); }   // (near: rings twice as close at the head)
  return tubeGrid(path, rad, { ts, radial: cnt(o.radial, 8, 4, 32), minRadial: hero ? 6 : 4, q, cap: true, up: o.up, twist: num(o.twist, 0.35) / L, grain: o.grain, aK: o.aK || 0, aW: () => 0 });
}
// A vessel that is not a bottle: a lobed, leaning glass body blown long into a tapering neck, standing in a socket of
// bone, gripped by knuckled claws that climb its belly and close on a bone ferrule round the neck, the neck rising into a
// banded chitin sleeve (a valve housing: no dome, no stem, no cross-bar), a ribbed feed tube grown out of the sleeve's top
// and curling down along the body into the socket's roots (an alembic grown into its stand, never a bottle, a lantern or
// a grenade): {glass (one sheet, open at its neck: draw both passes), fluid (inset by the wall and closed; aT its height
// fraction - the fluid shader's level), cap (chitin: the sleeve and its lip), claws (bone: the socket, the claws and the
// ferrule), tubes (cartilage: the feed tubes, or null), dims {h (the sleeve's top), r, top [x, y, z] (the sleeve's top,
// where a hanging flask hangs from), feeds [[x, y, z]...] (where each tube ends)}}.
// o: h (0.5: the glass's height), r (0.13), neck (0.26: its radius over r), lean (0.07 m at the top), lobes (3), lobeAmp
// (0.12), rings (3 faint glass ribs), ringAmp (0.035), twist (1.1 rad: the lobes turn up the body), claws (3), tubes (1;
// 0 none), drop (a number: the tubes fall away that far below the neck instead - to a floor or a manifold), reach (0.45 m:
// how far out a falling tube lands), wall (0.008), fill (0.86), seed
export function flask(o = {}) {
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), rnd = seeded(o.seed || 41);
  const H = pos(o.h, 0.5), R = pos(o.r, 0.13), nk = clamp(num(o.neck, 0.26), 0.08, 1), lean = num(o.lean, 0.07);
  const nl = cnt(o.lobes, 3, 0, 12), la = num(o.lobeAmp, 0.12), nrg = cnt(o.rings, 3, 0, 24), ra = num(o.ringAmp, 0.035);
  const tw = num(o.twist, 1.1), a0 = rnd() * TAU, wall = Math.min(pos(o.wall, 0.008), R * nk * 0.5), sock = H * 0.09, fill = clamp(pos(o.fill, 0.86), 0.05, 0.97);
  // the profile (height fraction, radius over R): a round belly to 0.6, the shoulder, a long neck tapering to the top
  const PR = [[0, 0.0], [0.035, 0.52], [0.12, 0.86], [0.28, 1.0], [0.46, 0.94], [0.6, 0.66], [0.7, nk * 1.45], [0.84, nk * 1.08], [1.0, nk]];
  const prof = (f) => { for (let i = 0; i + 1 < PR.length; i++) if (f <= PR[i + 1][0]) { const u = (f - PR[i][0]) / (PR[i + 1][0] - PR[i][0]), sm = i === 0 ? Math.sqrt(u * (2 - u)) : u * u * (3 - 2 * u); return PR[i][1] + (PR[i + 1][1] - PR[i][1]) * sm; } return PR[PR.length - 1][1]; };
  const ringF = (f) => (f < 0.56 && f > 0.07 ? Math.pow(Math.max(0, Math.cos(TAU * (f - 0.07) * nrg / 0.49)), 6) : 0);
  const bodyR = (f, a) => prof(f) * R * (1 + la * Math.sin(Math.PI * Math.min(1, f / 0.66)) * Math.cos(nl * (a - a0 - tw * f)) + ra * ringF(f));
  const axis = (f) => [lean * f * f * Math.cos(a0), sock + f * H, lean * f * f * Math.sin(a0)];
  const axisPath = (f0, f1) => { const out = []; for (let i = 0; i <= 6; i++) out.push(axis(f0 + (f1 - f0) * i / 6)); return out; };
  const rowsF = (f0, f1, n) => { const out = []; for (let i = 0; i <= n; i++) { const u = i / n; out.push(u * u * (3 - 2 * u) * 0.25 + u * 0.75); } return out.map((u) => f0 + (f1 - f0) * u); };
  // (tubeGrid measures its t along the axis: the lean is gentle, so t is the height fraction to within a percent)
  const nRows = qn(32, q, 12), seg = qn(o.seg || 20, q, 8);
  const glass = tubeGrid(axisPath(0, 1), (t, a) => bodyR(t, a), { ts: rowsF(0, 1, nRows), radial: seg, minRadial: 8, q: 1, up: [1, 0, 0], aW: () => 0 });
  const f0 = Math.min(0.2, wall / H * 1.5), f1 = Math.min(0.97, fill);
  const fluid = tubeGrid(axisPath(f0, f1), (t, a) => Math.max(0, bodyR(f0 + (f1 - f0) * t, a) - wall), { ts: rowsF(0, 1, Math.max(8, Math.round(nRows * 0.8))), radial: seg, minRadial: 8, q: 1, up: [1, 0, 0], cap: true });
  // the socket (a cup of bone, rooted), the claws and the ferrule round the neck
  const parts = [latheX([[R * 0.2, -0.004], [R * 0.86, -0.004], [R * 0.98, sock * 0.4], [R * 0.82, sock * 0.95], [R * 0.6, sock * 1.15], [R * 0.42, sock * 0.95]], { seg: qn(22, q, 8), q: 1 })];
  parts.push(rootFlare([0, 0, 0], [0, 1, 0], R * 0.62, { q, seed: (o.seed || 41) + 3, h: sock * 0.6, spread: 1.45, roots: 4, seg: 16, nv: 4 }));
  const nr = nk * R, fF = 0.76, AF = axis(fF), rF = prof(fF) * R;
  const nc = cnt(o.claws, 3, 0, 8);
  for (let k = 0; k < nc; k++) {
    const ac = a0 + (k + 0.5) / nc * TAU + (rnd() - 0.5) * 0.3, ca = Math.cos(ac), sa = Math.sin(ac), cr = R * 0.1, pts = [];
    const at = (f, rr) => { const A = axis(f); return [A[0] + ca * rr, A[1], A[2] + sa * rr]; };
    pts.push([ca * R * 0.8, sock * 0.75, sa * R * 0.8]);
    for (const f of [0.05, 0.2, 0.38, 0.52, 0.63]) pts.push(at(f, bodyR(f, ac) + cr * 1.1));
    pts.push(at(0.7, prof(0.7) * R + cr * 1.6));
    pts.push(at(fF - 0.015, rF + cr * 1.9));
    parts.push(sweep(pts, (u) => cr * (1.2 - 0.5 * u) * (1 + 0.3 * Math.exp(-(((u - 0.36) / 0.05) ** 2)) + 0.3 * Math.exp(-(((u - 0.68) / 0.05) ** 2))), { radial: 7, segs: 34, cap: true, q, profile: FLAT(0.72), up: [ca, 0, sa] }));
    if (hero) parts.push(nAttr(sac({ r: [cr * 1.25, cr * 1.1, cr * 1.25], c: at(0.38, bodyR(0.38, ac) + cr * 1.5), lobes: [[1.0, ac, 0.3, 0.5], [2.2, ac + 2, 0.25, 0.5]], stalk: 0, seg: 9, ring: 6, q })));
  }
  // the ferrule: a thick band of bone round the neck where the claws close, a lip at its rims, knuckles on it (near)
  const fer = latheX([[rF * 1.0, -0.022], [rF * 1.32, -0.018], [rF * 1.42, -0.004], [rF * 1.3, 0.006], [rF * 1.42, 0.016], [rF * 1.3, 0.028], [rF * 1.02, 0.032]], { seg: qn(18, q, 8), q: 1 }).translate(AF[0], AF[1], AF[2]);
  parts.push(fer);
  if (hero) parts.push(knuckles(pathArc([AF[0], AF[1] + 0.005, AF[2]], rF * 1.42, 0, TAU, 24), { closed: true, r: rF * 0.14, pitch: rF * 0.9, out: [0, 1, 0], q, seed: (o.seed || 41) + 9 }));
  const claws = mergeX(parts.map((g) => withAttr(nAttr(g), 'aR', 0)));
  // the sleeve: chitin bands over the neck's top, tapering up, a flat lip with the bore (a valve housing, cut flat)
  const T1 = axis(1), sl0 = 0.9, sTop = T1[1] + H * 0.045;
  const sleeve = carapace([axis(sl0), axis(0.96), [T1[0], sTop, T1[2]]], (t) => nr * (1.45 - 0.25 * t), { n: 2, flare: 0.24, keel: 0.08, radial: 12, q, up: [1, 0, 0] });
  const lip = latheX([[nr * 0.55, sTop + 0.004], [nr * 1.22, sTop + 0.002], [nr * 1.28, sTop - 0.012], [nr * 1.16, sTop - 0.02]], { seg: qn(16, q, 8), q: 1 }).translate(T1[0], 0, T1[2]);
  // a ring of chitin scales clasping the sleeve's foot, raking up and out (an insect's joint, never a thread)
  const scales = plates(pathArc([AF[0], AF[1] + 0.03, AF[2]], rF * 1.25, 0, TAU, 16), { closed: true, n: hero ? 7 : 5, w: rF * 0.95, len: H * 0.11, curl: -0.3, th: rF * 0.08, q, up: [0, 1, 0] });
  const cap = mergeX([sleeve, lip, scales].map(nAttr));
  let tubes = null;
  const nt = cnt(o.tubes, 1, 0, 6), feeds = [], drop = typeof o.drop === 'number' && Number.isFinite(o.drop) ? o.drop : null;
  if (nt > 0) {
    const tl = [];
    for (let k = 0; k < nt; k++) {
      const a = a0 + 0.9 + k * TAU / nt + (rnd() - 0.5) * 0.4, c = Math.cos(a), sn = Math.sin(a), tr = nr * 0.3;
      const b = [T1[0] + c * nr * 0.3, sTop, T1[2] + sn * nr * 0.3];
      let P;
      if (drop === null) {
        // out of the sleeve's top, over in a short arc, down along the body (clear of its widest lobe) into the socket's roots
        const off = (f, extra) => { const A = axis(f); const rr = R * (1 + la) * prof(Math.min(f, 0.6) < 0.28 ? 0.28 : f) + extra; return [A[0] + c * rr, A[1], A[2] + sn * rr]; };
        const e = [c * R * 1.25, 0.01, sn * R * 1.25];
        P = [b, [b[0] + c * nr * 1.2, sTop + H * 0.07, b[2] + sn * nr * 1.2], off(0.86, tr * 3.2 + nr * 0.6), off(0.6, tr * 3), off(0.28, tr * 2.6), off(0.08, tr * 2.4), e];
        feeds.push(e);
      } else {
        const reach = pos(o.reach, 0.45) * (0.8 + 0.4 * rnd()), yEnd = sTop - drop, e = [b[0] + c * reach, yEnd, b[2] + sn * reach];
        P = [b, [b[0] + c * 0.06, b[1] + 0.03, b[2] + sn * 0.06], [b[0] + c * reach * 0.45, b[1] - (b[1] - yEnd) * 0.25, b[2] + sn * reach * 0.45], [b[0] + c * reach * 0.85, b[1] - (b[1] - yEnd) * 0.75, b[2] + sn * reach * 0.85], e];
        feeds.push(e);
      }
      tl.push(ribTube(P, tr, { ribs: 18, ribAmp: 0.24, radial: 6, q: q * 0.75 }));
    }
    tubes = mergeX(tl);
  }
  return { glass, fluid, cap, claws, tubes, dims: { h: sTop + 0.004, r: R, top: [T1[0], sTop + 0.004, T1[2]], feeds } };
}
// A piston of the Hollow's: a cylinder of overlapping chitin bands (a carapace, lipped, on a stepped foot, a collar at its
// mouth) held by two clamps of bone with lugs and gripped by a few ribs that grow from a spine down its back (+z) and
// curl round it - the bands showing between them - its rod a stack of vertebrae (waisted bodies with rims, transverse
// processes and a spinous blade toward the back: it slides as one group - lift it by its group) entering through a
// gasket of chitin scales, and a ribbed feed hose grown out of its foot along the floor and down into it (+x):
// {body (chitin: the bands, the foot, the collar), sleeve (bone: the spine, the ribs, the clamps, the hose's collars),
// rod (bone: y 0 .. stroke + 0.1), gasket (chitin), feed (cartilage: the hose's sheath, or null with o.feed false)}.
// o as piston's: r (0.12), len (0.6), stroke (0.3); ribs (pairs, 2), bands (one per 8 cm), feed, reach (0.55 m: where
// the hose dives)
export function spinePiston(o = {}) {
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), r = pos(o.r, 0.12), len = Math.max(0.25, pos(o.len, 0.6)), stroke = Math.max(0, num(o.stroke, 0.3));
  const y0 = 0.09, y1 = len - 0.05, nb = cnt(o.bands || Math.max(3, Math.round((y1 - y0) / 0.08)), 3, 2, 40);
  const foot = latheX([[0, 0], [r * 1.55, 0], [r * 1.6, 0.022], [r * 1.36, 0.045], [r * 1.12, 0.068], [r * 1.03, y0 + 0.012]], { seg: 22, q });
  const mouth = latheX([[r * 1.04, y1 - 0.012], [r * 1.22, y1 + 0.004], [r * 1.27, y1 + 0.034], [r * 0.66, y1 + 0.058], [r * 0.5, y1 + 0.05]], { seg: 22, q });
  const bands = carapace([[0, y0, 0], [0, (y0 + y1) / 2, 0], [0, y1, 0]], (t) => r * (1 - 0.05 * Math.sin(Math.PI * t)), { n: nb, flare: 0.13, keel: 0.05, radial: 18, q, up: [0, 0, 1] });
  const body = mergeX([foot, mouth, bands].map(nAttr));
  const sl = [vertebralArch([[0, 0.05, r * 1.5], [0, len / 2, r * 1.6], [0, len - 0.02, r * 1.5]], { pitch: Math.max(0.09, r * 0.95), scale: () => r / 0.09 * 0.62, back: [0, 0, 1], q: q * 0.6 })];
  const nRib = cnt(o.ribs, 2, 0, 8);
  for (let i = 0; i < nRib; i++) {
    const y = y0 + (y1 - y0) * (i + 0.62) / (nRib + 0.24);
    for (const sx of [-1, 1]) {
      const pts = [];
      for (let k = 0; k <= 9; k++) { const f = k / 9, a = Math.PI / 2 + sx * (0.12 + f * (Math.PI - 0.7)), rr = r * (1.2 + 0.32 * Math.pow(1 - f, 4)); pts.push([Math.cos(a) * rr, y + 0.035 * (1 - f) - 0.03 * f * f, Math.sin(a) * rr]); }
      sl.push(ribBand(pts, r * 0.2, { k: 0.42, up: [0, 1, 0], head: 1.3, tip: 0.32, keel: 0.3, keelSide: sx, segs: 36, radial: 7, q, aK: i }));
    }
  }
  const axis = [[0, 0, 0], [0, len, 0]];
  for (const t of [(y0 + 0.04) / len, (y1 - 0.045) / len]) sl.push(boneClamp(axis, t, r * 1.12, { q, up: [0, 0, 1], w: r * 0.5 }));
  let feed = null;
  if (o.feed !== false) {
    const reach = pos(o.reach, 0.55), hr = r * 0.3;
    const c = conduit([[r * 0.8, 0.045, 0], [r * 1.9, 0.06, 0.02], [reach * 0.62, hr * 1.05, 0.06], [reach, -hr * 0.4, 0.1]], hr, { q, collarEvery: 0.28, flare: [0, 0.9], ribs: 14, spines: 2, up: [0, 1, 0], seed: 5 });
    feed = c.sheath;
    if (c.collars) sl.push(c.collars);
  }
  const sleeve = mergeX(sl.map((g) => withAttr(nAttr(g), 'aR', 0)));
  const nv = Math.max(2, Math.round((stroke + 0.1) / (r * 0.62))), hv = (stroke + 0.1) / nv, rl = [];
  for (let i = 0; i < nv; i++) {
    const rr = r * 0.36, b = i * hv;
    rl.push(latheX([[rr * 0.55, b], [rr * 0.9, b + hv * 0.04], [rr * 1.05, b + hv * 0.14], [rr * 0.82, b + hv * 0.5], [rr * 1.05, b + hv * 0.8], [rr * 0.9, b + hv * 0.9], [rr * 0.55, b + hv * 0.94], [rr * 0.62, b + hv]], { seg: 12, q, aK: i }));
    if (!hero) continue;
    for (const sx of [-1, 1]) rl.push(sweep([[sx * rr * 0.85, b + hv * 0.55, 0], [sx * rr * 1.3, b + hv * 0.44, rr * 0.2], [sx * rr * 1.45, b + hv * 0.24, rr * 0.4]], (u) => rr * (0.26 - 0.2 * u), { radial: 4, nseg: 2, cap: true, q, aK: i, profile: FLAT(0.6) }));
    rl.push(sweep([[0, b + hv * 0.62, rr * 0.82], [0, b + hv * 0.4, rr * 1.25], [0, b + hv * 0.12, rr * 1.5]], (u) => rr * (0.3 - 0.25 * u), { radial: 4, nseg: 2, cap: true, q, aK: i, profile: FLAT(0.42), up: [1, 0, 0] }));
  }
  const rod = mergeX(rl.map(nAttr));
  const gasket = plates(pathArc([0, y1 + 0.06, 0], r * 0.5, 0, TAU, 16), { closed: true, n: 9, w: r * 0.36, len: r * 0.46, curl: 0.9, th: r * 0.05, q });
  return { body, sleeve, rod, gasket, feed };
}
// Bellows bound by ribs and strapped: soft pleats of flesh folded like an accordion between two plates of chitin (crisp
// crests and valleys; aT the height fraction, aW 1 on the pleats and less under the straps - BREATHE ripples them,
// scaling the group squashes them), lashed by flat straps of sinew running over the pleats from plate to plate - each
// strap draws the crests in toward their valleys, so the folds swell between the straps like quilting - a rib in each
// valley growing from a spine up its back (+z) and curling round it to the front, knuckles round the plates' rims:
// {pleats (flesh), ribs (bone), caps (chitin), straps (sinew, or null with o.straps 0)}. o: r0 (0.3: the valleys), r1
// (0.42: the crests), h (0.6), folds (7), straps (5, spaced round it clear of the spine: one runs down the front),
// pinch (0.4: how far a strap draws a crest toward its valley)
export function ribBellows(o = {}) {
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), r0 = pos(o.r0, 0.3), r1 = Math.max(r0 + 0.01, pos(o.r1, 0.42)), h = pos(o.h, 0.6), folds = cnt(o.folds || 7, 7, 1, 40), per = Math.max(2, qn(4, q, 2));
  const ns = cnt(o.straps, 5, 0, 16), pinch = clamp(num(o.pinch, 0.4)), sa = [], sw = 0.3;
  for (let k = 0; k < ns; k++) sa.push((k + 0.5) / ns * TAU);                    // (the angle from the back (+z) toward +x)
  const pin = (a) => { let m = 0; for (const c of sa) m = Math.max(m, bumpA(a, c, sw)); return m; };
  const tri = (t) => { const u = t * folds - Math.floor(t * folds); return 1 - Math.abs(2 * u - 1); };
  const rad = (t, a) => r0 + (r1 - r0) * tri(t) * (1 - pinch * pin(a));
  const ts = [];
  for (let k = 0; k < folds; k++) for (let i = 0; i < 2 * per; i++) ts.push((k + i / (2 * per)) / folds);
  ts.push(1);
  const pleats = tubeGrid([[0, 0, 0], [0, h / 2, 0], [0, h, 0]], rad, { ts, radial: qn(40, q, 16), minRadial: 12, q: 1, up: [0, 0, 1],
    aW: (t, a) => sstep(0.03, 0.1, t) * (1 - sstep(0.9, 0.97, t)) * (1 - 0.8 * pin(a)) });
  const rb = [], th = Math.max(0.008, (r1 - r0) * 0.3), sz = r1 + th * 2.2;
  rb.push(vertebralArch([[0, 0.02, sz], [0, h / 2, sz + 0.01], [0, h - 0.02, sz]], { pitch: h / folds / 0.55, scale: () => 0.55, back: [0, 0, 1], q: q * 0.5 }));
  for (let k = 1; k < folds; k++) {
    const y = k / folds * h;
    for (const sx of [-1, 1]) {
      const pts = [];
      for (let i = 0; i <= 10; i++) { const f = i / 10, a = Math.PI / 2 + sx * (0.08 + f * (Math.PI - 0.45)), rr = (f < 0.12 ? sz - (sz - r0 - th * 0.8) * f / 0.12 : r0 + th * 0.8); pts.push([Math.cos(a) * rr, y + 0.02 * Math.sin(Math.PI * f), Math.sin(a) * rr]); }
      rb.push(ribBand(pts, th * 1.5, { k: 0.5, up: [0, 1, 0], head: 1.2, tip: 0.4, keel: 0.25, keelSide: sx, segs: 18, radial: 7, q, aK: k }));
    }
  }
  const ribs = mergeX(rb.map((g) => withAttr(nAttr(g), 'aR', 0)));
  const cp = [latheX([[0, h], [r1 * 1.12, h], [r1 * 1.16, h + 0.025], [r1 * 0.98, h + 0.045], [r0 * 0.6, h + 0.06], [0, h + 0.065]], { seg: 24, q }),
    latheX([[0, -0.065], [r0 * 0.6, -0.06], [r1 * 0.98, -0.045], [r1 * 1.16, -0.025], [r1 * 1.12, 0], [0, 0]], { seg: 24, q })];
  if (hero) for (const [y, up] of [[h + 0.03, 1], [-0.03, -1]]) cp.push(knuckles(pathArc([0, y, 0], r1 * 1.06, 0, TAU, 48), { closed: true, r: (r1 - r0) * 0.16, pitch: r1 * 1.06 * TAU / 12, out: [0, up, 0], q, seg: 6 }));
  const caps = mergeX(cp.map(nAttr));
  let straps = null;
  if (ns > 0) {
    const st = Math.max(0.004, (r1 - r0) * 0.06), w = r1 * 0.085, n = folds * 4, list = [];
    sa.forEach((a, k) => {
      const ca = Math.sin(a), cz = Math.cos(a), pts = [];                        // (round y from +z toward +x: x = sin, z = cos)
      for (let j = 0; j <= n; j++) { const t = j / n, rr = rad(t, a) + st; pts.push([ca * rr, -0.02 + (h + 0.04) * t, cz * rr]); }
      list.push(sweep(pts, w, { profile: FLAT(st / w), radial: 6, nseg: qn(n, q, folds * 2), cap: true, q: 1, up: [cz, 0, -ca], aK: k }));
    });
    straps = mergeX(list.map(nAttr));
  }
  return { pleats, ribs, caps, straps };
}
// A strip of knuckles along a path (a greeble that thickens an edge, a seam or a rim): bony knobs grown out of the surface
// toward o.out's side - never a row of identical pegs: seeded, each a squat waisted lump of its own size (o.jitter, 0.45:
// how much sizes and spacing wander), sunk into the surface to a different depth, leaning a little, some of them fused
// with the next into one long ridge-knot (o.fuse, 0.22: the share fused), the large ones (near only) raking a short
// process back; aK the knob's index. o: r (0.03), pitch (r * 2.3), out ([0, 1, 0]), seg (9), seed
export function knuckles(path, o = {}) {
  path = solidPath(path);
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), r = pos(o.r, 0.03), pitch = Math.max(r * 0.5, pos(o.pitch, r * 2.3)), L = pathLength(path, o.closed);
  const jit = clamp(num(o.jitter, 0.45)), fuse = clamp(num(o.fuse, 0.22)), rnd = seeded(o.seed || 61);
  // the knobs' places: a pitch that wanders, a fused pair taking one long place
  const place = [];
  let s = o.closed ? 0 : pitch * (0.35 + 0.3 * rnd());
  for (let i = 0; s < L - (o.closed ? pitch * 0.5 : pitch * 0.25) && place.length < 400; i++) {
    const fused = rnd() < fuse, big = (i % 2 === 0) !== (rnd() < jit * 0.4);
    const sz = r * (big ? 1 : 0.66) * (1 + (rnd() - 0.5) * jit * 1.1);
    place.push([s / Math.max(1e-6, L), sz, fused, rnd(), rnd()]);
    s += pitch * (fused ? 1.7 : 1) * (1 + (rnd() - 0.5) * jit * 1.2);
  }
  if (!place.length) place.push([0.5, r, false, 0.5, 0.5]);
  const F = frames(path, place.map((p) => (o.closed ? p[0] % 1 : clamp(p[0]))), { up: o.out || [0, 1, 0], closed: o.closed }), list = [], m = new THREE.Matrix4(), Z = new THREE.Vector3();
  for (let i = 0; i < place.length; i++) {
    const [, sz, fused, a, b] = place[i], hh = sz * (0.62 + 0.25 * a);
    // a tubercle: a mound turned about the surface's normal, its foot flaring down into the surface (no seam between),
    // stretched along the path - a fused one into a long ridge-knot; the large ones (near) rake a short process back
    let g = latheX([[sz * 1.2, -sz * 0.35], [sz * 1.02, -sz * 0.05], [sz * 0.86, hh * 0.38], [sz * 0.56, hh * 0.78], [sz * 0.22, hh * 0.97], [0, hh]], { seg: o.seg || 9, q, aK: i });
    if (hero && sz > r * 0.85) g = mergeX([g, sweep([[0, hh * 0.7, 0], [-sz * (0.7 + 0.5 * b), hh * (1.15 + 0.3 * a), 0]], (u) => sz * (0.3 - 0.26 * u), { radial: 4, nseg: 1, cap: true, q, aK: i })]);
    // columns: x along the path, y out of the surface, z across; leaning a little about the path; sunk a little
    Z.crossVectors(F.T[i], F.N[i]);
    m.makeBasis(F.T[i], F.N[i], Z).multiply(new THREE.Matrix4().makeScale(fused ? 2.3 : 1.35, 1, 1)).multiply(new THREE.Matrix4().makeRotationX((a - 0.5) * 0.6 * jit));
    const sink = -sz * (0.05 + 0.25 * b * jit);
    m.setPosition(F.P[i].x + F.N[i].x * sink, F.P[i].y + F.N[i].y * sink, F.P[i].z + F.N[i].z * sink);
    list.push(g.applyMatrix4(m));
  }
  return mergeX(list.map(nAttr));
}
// A plate of chitin (a panel w x h in the xy plane, its face toward +z, its back at z = -th): a raised rim with a bevel,
// seams across it (o.seams [nx, ny]), a low dome, a slab under it: {plate, studs (bone knuckles at its corners and along
// its edges, near only - or null)}. o: th (0.03), bevel (0.04), seams ([2, 1]), dome (0.012)
export function plateX(w, h, o = {}) {
  w = Math.max(1e-3, num(w, 0.6)); h = Math.max(1e-3, num(h, 0.4));
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), th = pos(o.th, 0.03), bev = Math.min(pos(o.bevel, 0.04), Math.min(w, h) * 0.45), dome = num(o.dome, 0.012);
  const sm = Array.isArray(o.seams) ? [cnt(o.seams[0], 2, 0, 16), cnt(o.seams[1], 1, 0, 16)] : [2, 1];
  const nu = qn(Math.max(6, Math.round(w / 0.04)), q, 4), nv = qn(Math.max(6, Math.round(h / 0.04)), q, 4);
  const z = (x, y) => {
    const e = Math.min(x + w / 2, w / 2 - x, y + h / 2, h / 2 - y), u = (x + w / 2) / w, v = (y + h / 2) / h;
    let k = th * (0.25 + 0.75 * sstep(0, bev, e)) + th * 0.25 * Math.exp(-(((e - bev * 1.1) / (bev * 0.3)) ** 2));     // the bevel and a rim ridge inside it
    for (let i = 1; i < sm[0] + 1; i++) k -= th * 0.35 * Math.exp(-((((u - i / (sm[0] + 1)) * w) / 0.006) ** 2));
    for (let i = 1; i < sm[1] + 1; i++) k -= th * 0.35 * Math.exp(-((((v - i / (sm[1] + 1)) * h) / 0.006) ** 2));
    return k + dome * Math.sin(Math.PI * u) * Math.sin(Math.PI * v);
  };
  const a = acc('aT', 'aW', 'aK'), e = 1e-3;
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const x = -w / 2 + w * i / nu, y = -h / 2 + h * j / nv, zz = z(x, y), dx = (z(x + e, y) - z(x - e, y)) / (2 * e), dy = (z(x, y + e) - z(x, y - e)) / (2 * e), l = Math.hypot(dx, dy, 1);
    a.pos.push(x, y, zz); a.nor.push(-dx / l, -dy / l, 1 / l); a.uv.push(x + w / 2, y + h / 2); a.aT.push(0); a.aW.push(0); a.aK.push(0);
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const v0 = j * (nu + 1) + i, v1 = v0 + nu + 1; a.idx.push(v0, v0 + 1, v1, v1, v0 + 1, v1 + 1); }
  const top = toGeo(a);
  const slab = box(w, h, th * 0.25 + 0.002, [0, 0, th * 0.125 - 0.001 - th * 0.12]);
  const plate = mergeX([top, nAttr(slab)].map(nAttr));
  let studs = null;
  if (hero) {
    const sr = Math.min(w, h) * 0.06, list = [];
    for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) list.push(boneKnot([sx * (w / 2 - bev * 0.6), sy * (h / 2 - bev * 0.6), th * 0.6], sr, { seed: 5 + sx * 2 + sy, lobes: 4, sy: 1, sz: 0.7 }));
    list.push(knuckles([[-w / 2 + bev * 1.6, -h / 2 + bev * 0.55, th * 0.7], [w / 2 - bev * 1.6, -h / 2 + bev * 0.55, th * 0.7]], { r: sr * 0.55, out: [0, 0, 1], q }));
    list.push(knuckles([[-w / 2 + bev * 1.6, h / 2 - bev * 0.55, th * 0.7], [w / 2 - bev * 1.6, h / 2 - bev * 0.55, th * 0.7]], { r: sr * 0.55, out: [0, 0, 1], q }));
    studs = mergeX(list.map(nAttr));
  }
  return { plate, studs };
}
// A bundle of cords laid together along a path, turning slowly round each other, bound by tendon wraps every o.bindEvery
// metres and clamped in bone every o.clampEvery metres (o.to(t) -> a point to brace that clamp to, or null): {strands
// (sinew; aT metres along, aK the cord), binds (sinew, or null), clamps (bone, or null)}. o: n (5), r (the bundle's radius,
// 0.07), twist (turns a metre, 0.2), bindEvery (0.6), clampEvery (1.5)
export function cableBundle(path, o = {}) {
  path = solidPath(path);
  const q = o.q === undefined ? 1 : o.q, n = cnt(o.n || 5, 5, 1, 24), Rb = pos(o.r, 0.07), rc = Rb * (n <= 3 ? 0.5 : n <= 5 ? 0.42 : 0.34), off = Rb - rc, tw = num(o.twist, 0.2);
  const L = pathLength(path, o.closed), rnd = seeded(o.seed || 51), ns = clampI(Math.round(L * 12 * q), 6, 300), ts = [];
  for (let i = 0; i <= ns; i++) ts.push(i / ns);
  const F = frames(path, ts, { up: o.up, closed: o.closed }), cl = [];
  for (let k = 0; k < n; k++) {
    const ph = k / n * TAU, rk = rc * (0.8 + 0.4 * rnd()), ok = off * (k === 0 && n > 4 ? 0.1 : 1), pts = [];
    for (let i = 0; i <= ns; i++) { const a = ph + tw * TAU * ts[i] * L, c = Math.cos(a), s = Math.sin(a), P = F.P[i], N = F.N[i], B = F.B[i]; pts.push([P.x + (N.x * c + B.x * s) * ok, P.y + (N.y * c + B.y * s) * ok, P.z + (N.z * c + B.z * s) * ok]); }
    cl.push(sweep(pts, rk, { nseg: ns, radial: 6, aT: 'metres', aK: k, cap: true, q, closed: o.closed }));
  }
  const strands = mergeX(cl), bl = [], kl = [], be = num(o.bindEvery, 0.6), ce = num(o.clampEvery, 1.5);
  if (be > 0) for (let s = be / 2; s < L; s += be) { const t = s / L; bl.push(tendonWrap(path, Math.max(0, t - 0.02 / L * 3), Math.min(1, t + 0.02 / L * 3), Rb, { turns: 2.5, q, a0: rnd() * TAU })); }
  if (ce > 0) for (let s = ce / 2; s < L; s += ce) { const t = s / L; kl.push(boneClamp(path, t, Rb * 1.02, { q, to: o.to ? o.to(t) : null, seed: Math.round(s * 10) })); }
  return { strands, binds: bl.length ? mergeX(bl) : null, clamps: kl.length ? mergeX(kl) : null };
}
// An iris of overlapping chitin scales (iris({style: 'scale'}); the same frame and instancing as iris's): each blade a
// thick curved scale, domed across, a keel down its middle, its leading edge raised so each rides over the next as they
// turn (a camera's aperture, all edges and plates); the ring a heavy bone band with a lip, knuckles round its face (near
// only). {blade, ring}
function irisScales(o = {}) {
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), R = pos(o.R, 0.75), nb = cnt(o.blades || 9, 9, 2, 64), th = pos(o.th, 0.03), a = acc('aT', 'aW', 'aK');
  const nu = qn(10, q, 4), nj = hero ? 6 : 3, span = TAU / nb * 2.1;
  const S = (f, j, top) => {
    const ang = f * span, ww = j / nj, rr = R * (1 - 0.93 * f) * (0.8 + 0.2 * ww) + ww * R * 0.1;
    const y = (top ? th / 2 : -th / 2) + th * (1.6 * Math.sin(Math.PI * ww) * (1 - 0.5 * f) + 0.9 * Math.exp(-(((ww - 0.5) / 0.1) ** 2)) * (1 - f) * (top ? 1 : 0.3) + 2.2 * ww * (1 - 0.6 * f));
    return [Math.cos(ang - f * 0.62) * rr, y, Math.sin(ang - f * 0.62) * rr];
  };
  for (const top of [1, 0]) {
    const base = a.pos.length / 3;
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= nj; j++) {
      const f = i / nu, p = S(f, j, top), pu = S(Math.min(1, f + 0.01), j, top), pm = S(Math.max(0, f - 0.01), j, top), pj = S(f, Math.min(nj, j + 0.05), top), pk = S(f, Math.max(0, j - 0.05), top);
      const du = [pu[0] - pm[0], pu[1] - pm[1], pu[2] - pm[2]], dj = [pj[0] - pk[0], pj[1] - pk[1], pj[2] - pk[2]];
      let nx = du[1] * dj[2] - du[2] * dj[1], ny = du[2] * dj[0] - du[0] * dj[2], nz = du[0] * dj[1] - du[1] * dj[0];
      const l = Math.hypot(nx, ny, nz) || 1, sg = (ny / l > 0 ? 1 : -1) * (top ? 1 : -1);
      a.pos.push(...p); a.nor.push(nx / l * sg, ny / l * sg, nz / l * sg); a.uv.push(f * R, j / nj * R * 0.3); a.aT.push(f); a.aW.push(f); a.aK.push(0);
    }
    for (let i = 0; i < nu; i++) for (let j = 0; j < nj; j++) { const v = base + i * (nj + 1) + j, w = v + nj + 1; if (top) a.idx.push(v, w, v + 1, w, w + 1, v + 1); else a.idx.push(v, v + 1, w, w, v + 1, w + 1); }
  }
  // the scale's edges, top sheet to bottom: round its outline
  const per = [];
  for (let j = 0; j <= nj; j++) per.push([0, j]);
  for (let i = 1; i <= nu; i++) per.push([i, nj]);
  for (let j = nj - 1; j >= 0; j--) per.push([nu, j]);
  for (let i = nu - 1; i >= 1; i--) per.push([i, 0]);
  const rb = a.pos.length / 3;
  per.forEach(([i, j], k) => {
    const pt = S(i / nu, j, 1), pb = S(i / nu, j, 0), [i2, j2] = per[(k + 1) % per.length], [i0, j0] = per[(k - 1 + per.length) % per.length];
    const n1 = S(i2 / nu, j2, 1), n0 = S(i0 / nu, j0, 1), tx = n1[0] - n0[0], tz = n1[2] - n0[2], l = Math.hypot(tx, tz) || 1;
    for (const p of [pt, pb]) { a.pos.push(...p); a.nor.push(tz / l, 0, -tx / l); a.uv.push(k / per.length * R * 2, p === pt ? 0 : th); a.aT.push(i / nu); a.aW.push(i / nu); a.aK.push(0); }
  });
  for (let k = 0; k < per.length; k++) { const v0 = rb + k * 2, v1 = rb + ((k + 1) % per.length) * 2; a.idx.push(v0, v0 + 1, v1, v1, v0 + 1, v1 + 1); }
  const blade = toGeo(a);
  // (the rim's normals may face in or out by the outline's turn: flip the rim's triangles where they disagree)
  { const p = blade.attributes.position, n = blade.attributes.normal, ix = blade.index.array, e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), A = new THREE.Vector3(), B2 = new THREE.Vector3(), C = new THREE.Vector3(), fn = new THREE.Vector3(), vn = new THREE.Vector3();
    for (let t = 0; t < ix.length; t += 3) {
      A.fromBufferAttribute(p, ix[t]); B2.fromBufferAttribute(p, ix[t + 1]); C.fromBufferAttribute(p, ix[t + 2]);
      fn.crossVectors(e1.subVectors(B2, A), e2.subVectors(C, A));
      vn.fromBufferAttribute(n, ix[t]).add(e1.fromBufferAttribute(n, ix[t + 1])).add(e2.fromBufferAttribute(n, ix[t + 2]));
      if (fn.dot(vn) < 0) { const x = ix[t + 1]; ix[t + 1] = ix[t + 2]; ix[t + 2] = x; }
    } }
  const ringL = [sweep(pathArc([0, 0, 0], R * 1.03, 0, TAU, 36), th * 2.1, { closed: true, radial: 8, nseg: qn(42, q, 16), q, profile: (u) => [Math.cos(u) * (1 + 0.2 * Math.pow(Math.max(0, Math.sin(u)), 6)), 0.62 * Math.sin(u)] }),
    sweep(pathArc([0, 0, 0], R * 1.16, 0, TAU, 36), th * 1.1, { closed: true, radial: 6, nseg: qn(42, q, 16), q, profile: FLAT(0.8) })];
  if (hero) ringL.push(knuckles(pathArc([0, th * 1.1, 0], R * 1.1, 0, TAU, 48), { closed: true, r: th * 0.95, pitch: R * 0.21, out: [0, 1, 0], q, seg: 7 }));
  return { blade, ring: mergeX(ringL.map((g) => withAttr(nAttr(g), 'aR', 0))) };
}
// A web of membrane stretched between two paths (between ribs, from a conduit to a wall, across a claw): rows from path a
// to path b, sagging o.sag metres toward o.sagDir ([0, -1, 0]) at its middle, its span scalloped where it is drawn tight
// between o.tie points (o.ties: how many along it, 0); aT along the paths (0..1), aW 1 in the middle of the span and 0 at
// both edges (BREATHE billows it), aR the place across the span (-1 at a .. 1 at b). Draw it with a membrane material
// (both passes) or flesh. o: nu (16), nv (6), flip (its front the other side: by default a web from a toward b, both
// running left to right as seen from above, faces up)
export function webbing(a, b, o = {}) {
  a = solidPath(a); b = solidPath(b);
  const q = o.q === undefined ? 1 : o.q, nu = qn(cnt(o.nu || 16, 16, 1, 256), q, 4), nv = qn(cnt(o.nv || 6, 6, 1, 64), q, 3), sag = num(o.sag, 0.08), sd = fin3(o.sagDir, [0, -1, 0]), ties = cnt(o.ties, 0, 0, 64);
  const ca = new THREE.CatmullRomCurve3(a.map(V3), false, 'centripetal'), cb = new THREE.CatmullRomCurve3(b.map(V3), false, 'centripetal');
  const P = [], A = new THREE.Vector3(), Bp = new THREE.Vector3();
  for (let i = 0; i <= nu; i++) {
    const u = i / nu, row = [], tie = ties > 0 ? Math.pow(Math.abs(Math.sin(Math.PI * u * ties)), 0.7) : 1;
    ca.getPointAt(u, A); cb.getPointAt(u, Bp);
    for (let j = 0; j <= nv; j++) {
      const v = j / nv, k = sag * Math.sin(Math.PI * v) * (0.35 + 0.65 * tie);
      row.push([A.x + (Bp.x - A.x) * v + sd[0] * k, A.y + (Bp.y - A.y) * v + sd[1] * k, A.z + (Bp.z - A.z) * v + sd[2] * k]);
    }
    P.push(row);
  }
  const acc2 = acc('aT', 'aW', 'aR', 'aK'), d1 = new THREE.Vector3(), d2 = new THREE.Vector3(), n = new THREE.Vector3();
  const lenU = ca.getLength();
  for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) {
    const i0 = Math.max(0, i - 1), i1 = Math.min(nu, i + 1), j0 = Math.max(0, j - 1), j1 = Math.min(nv, j + 1);
    d1.set(P[i1][j][0] - P[i0][j][0], P[i1][j][1] - P[i0][j][1], P[i1][j][2] - P[i0][j][2]);
    d2.set(P[i][j1][0] - P[i][j0][0], P[i][j1][1] - P[i][j0][1], P[i][j1][2] - P[i][j0][2]);
    n.crossVectors(d2, d1); if (n.lengthSq() < 1e-14) n.set(0, 1, 0); n.normalize();
    if (o.flip) n.negate();
    const p = P[i][j];
    acc2.pos.push(p[0], p[1], p[2]); acc2.nor.push(n.x, n.y, n.z); acc2.uv.push(i / nu * lenU, j / nv * Math.hypot(P[i][nv][0] - P[i][0][0], P[i][nv][1] - P[i][0][1], P[i][nv][2] - P[i][0][2]));
    acc2.aT.push(i / nu); acc2.aW.push(Math.sin(Math.PI * j / nv)); acc2.aR.push(j / nv * 2 - 1); acc2.aK.push(o.aK || 0);
  }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const v = i * (nv + 1) + j, w = v + nv + 1; if (o.flip) acc2.idx.push(v, w, v + 1, v + 1, w, w + 1); else acc2.idx.push(v, v + 1, w, v + 1, w + 1, w); }
  return toGeo(acc2);
}
// A carapace of chitin bands along a path (an insect's armoured segments, a tail, a housing): o.n bands, each a short
// ring flaring toward its back edge so it rides over the next, a ridge round its lip and a keel down its back (o.keel);
// r a number or r(t). Open at the ends: give it a body or a part to close. aK the band's index, aT along the path
export function carapace(path, r, o = {}) {
  path = solidPath(path);
  const q = o.q === undefined ? 1 : o.q, curve = new THREE.CatmullRomCurve3(path.map(V3), false, 'centripetal'), L = curve.getLength();
  const n = cnt(o.n || Math.max(2, Math.round(L / 0.12)), 2, 1, 96), ov = num(o.overlap, 0.35), r0 = Math.max(0, num(r, 0.1));
  const base = typeof r === 'function' ? (t) => Math.max(0, num(r(t), 0)) : () => r0, flare = num(o.flare, 0.16), keel = num(o.keel, 0.12), list = [], P = new THREE.Vector3();
  for (let k = 0; k < n; k++) {
    const t0 = k / n, t1 = Math.min(1, (k + 1 + ov) / n), nr = qn(7, q, 3), sub = [];
    for (let i = 0; i <= 6; i++) { curve.getPointAt(t0 + (t1 - t0) * i / 6, P); sub.push([P.x, P.y, P.z]); }
    const rad = (u, a) => {
      const t = t0 + (t1 - t0) * u, lip = Math.exp(-(((u - 0.92) / 0.06) ** 2));
      return base(t) * (1 + flare * u * u + 0.05 * lip + keel * bumpA(a, o.keelA === undefined ? 0 : o.keelA, 0.3) * Math.sin(Math.PI * Math.min(1, u * 1.1)));
    };
    list.push(tubeGrid(sub, rad, { nseg: nr, radial: o.radial || 14, minRadial: 8, q, up: o.up, aK: k, aW: () => 0 }));
  }
  return mergeX(list);
}

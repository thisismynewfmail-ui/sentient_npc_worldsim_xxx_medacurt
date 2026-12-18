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

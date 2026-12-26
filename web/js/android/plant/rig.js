// What heavy machinery is put together from: a Rig is a frame of nodes (THREE objects, one inside another) with a shape on each, made with the
// androids' own kit (kit.js) and drawn with their own material (mat.js), so what is worked on and what works on it stand in one light.
//
// Lengths are sixteenths of a block, as in machines.js (U: metres to one).  A station's frame: x to its right, y up from its floor, z into its
// depth; what it works on comes in at the front (-z).
//
//   Rig        node(name, on, at, K => {...}, o)   a joint with a shape of its own;  lamp(...) the same, with a light that can be turned up and down
//              link(a, pa, b, pb, o)               something stretched between two joints: a piston, a rod, a chain
//              hose(a, pa, b, pb, o)               the same, sagging
//              step(dt)                            after the joints have been moved: links and hoses follow
//              bake(group)                         said once, when it has all been made: from then on the whole of it is one draw, and sync() tells it where its joints are
//   Arm        a turntable, two bones and a wrist that find their own way to a point: to(x, y, z), aim(dx, dy, dz), grip(k)
//   Cue        a run's beats by name: when each falls, how far between two of them it is
//   G          shapes that come up again and again: girders, cylinders, flanged pipes, vertebrae, motors, gauges, cages
import * as THREE from 'three';
import { KIND, PAT, Kit, fin, withPat, clamp, lerp, smooth, seeded, TAU } from '../kit.js';
import { androidMaterial } from '../mat.js';
import { renew } from '../../matrices.js';

export const U = 1 / 16;
export { KIND, PAT, Kit, fin, withPat, clamp, lerp, smooth, seeded, TAU };

// ------------------------------------------------------------------------------------------------- what it is made of
const paint = (h, o = {}) => fin(h, { k: KIND.paint, gloss: 0.2, ...o }), metal = (h, o = {}) => fin(h, { k: KIND.chrome, gloss: 0.38, ...o });
export const M = {
  paint, metal,
  rust: paint('#6e4229'), rust2: paint('#54331f'), iron: paint('#3b3834'), iron2: paint('#2b2927'), old: paint('#5d5448'), plate: paint('#5a5046', { pat: [PAT.plate, 0, 0, 0] }), rib: paint('#4a423a', { pat: [PAT.rib, 1.6, 0.5, 0] }),
  yellow: paint('#b98420'), haz: paint('#c0881c', { pat: [PAT.hazard, 4.4, 0, 0] }), red: paint('#8c2a1e'), green: paint('#4d5a42'), blue: paint('#3e4d57'), cream: paint('#a3977c'),
  steel: metal('#8a8f94'), dull: metal('#6a6660', { gloss: 0.26 }), chrome: metal('#b3bac0', { gloss: 0.72 }), brass: metal('#a27b36', { gloss: 0.5 }), copper: metal('#a05a34', { gloss: 0.45 }), black: paint('#1b1a19'), rubber: fin('#1c1b1c', { k: KIND.rubber, gloss: 0.12 }), hose: fin('#241d1a', { k: KIND.rubber, gloss: 0.18, pat: [PAT.rib, 1.1, 0.42, 0] }),
  bone: fin('#a89a80', { k: KIND.poly, gloss: 0.24 }), sinew: fin('#5e2b22', { k: KIND.rubber, gloss: 0.3, pat: [PAT.rib, 0.9, 0.4, 0] }), rivet: (h = '#5d5448') => paint(h, { pat: [PAT.rivet, 3.4, 0, 0] }), mesh: (h = '#4a4640', p = 1.6, open = 0.41) => metal(h, { pat: [PAT.mesh, p, open, 0], gloss: 0.2 }), belt: fin('#211f1f', { k: KIND.rubber, gloss: 0.1, pat: [PAT.belt, 3.2, 0, 0] }),
  glow: (h, g = 1) => fin(h, { glow: g, paint: 0, gloss: 0.2 }), glass: fin('#141c20', { k: KIND.glass, gloss: 0.9 }),
};
export const HOTC = { red: '#ff3a18', amber: '#ffae3c', white: '#ffe7b0', green: '#7dffb0', cyan: '#7fe9ff', deep: '#c42a0c' };

// ------------------------------------------------------------------------------------------------- shapes that come up again
export const G = {
  // a girder standing up: two flanges and a web, plates at its foot and head, rivets
  post(K, x, y, z, h, w = 7, f = M.rust, o = {}) {
    K.box(x, y + h / 2, z - w * 0.42, w, h, w * 0.16, f, { ch: 0.2, f: { front: withPat(f, [PAT.rivet, 4.2, 0, 0]) } }); K.box(x, y + h / 2, z + w * 0.42, w, h, w * 0.16, f, { ch: 0.2, f: { back: withPat(f, [PAT.rivet, 4.2, 0, 0]) } }); K.box(x, y + h / 2, z, w * 0.18, h, w * 0.74, f, { ch: 0 });
    if (o.foot !== false) { K.box(x, y + 0.9, z, w * 1.55, 1.8, w * 1.55, M.iron, { ch: 0.3 }); for (const a of [-1, 1]) for (const b of [-1, 1]) K.rod([x + a * w * 0.6, y + 1.6, z + b * w * 0.6], [x + a * w * 0.6, y + 3, z + b * w * 0.6], 0.55, M.dull); }
    if (o.haz) K.box(x, y + (o.haz === true ? 14 : o.haz), z, w * 1.06, 12, w * 1.04, M.haz, { ch: 0.2 });
  },
  // a girder lying: from a to b (along one axis)
  beam(K, a, b, w = 6, f = M.rust, o = {}) {
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], yaw = Math.atan2(d[0], d[2]), pit = -Math.asin(clamp(d[1] / l, -1, 1));
    K.push(...m, pit, yaw, 0); K.box(0, w * 0.44, 0, w, w * 0.14, l, f, { ch: 0.16 }); K.box(0, -w * 0.44, 0, w, w * 0.14, l, f, { ch: 0.16 }); K.box(0, 0, 0, w * 0.16, w * 0.78, l, withPat(f, [PAT.rivet, 5, 0, 0]), { ch: 0 }); if (o.ribs) for (let i = 1; i < o.ribs; i++) K.box(0, 0, (i / o.ribs - 0.5) * l, w * 0.8, w * 0.74, 0.6, f, { ch: 0 }); K.pop();
  },
  // a lattice: a column of angle iron, crossed
  lattice(K, x, y, z, h, w, f = M.rust, n = 0) {
    const N = n || Math.max(2, Math.round(h / w)); for (const a of [-1, 1]) for (const b of [-1, 1]) K.box(x + a * w / 2, y + h / 2, z + b * w / 2, 1.5, h, 1.5, f, { ch: 0.1 });
    for (let i = 0; i < N; i++) { const y0 = y + h * i / N, y1 = y + h * (i + 1) / N, s = i % 2 ? 1 : -1; for (const b of [-1, 1]) { K.rod([x - s * w / 2, y0, z + b * w / 2], [x + s * w / 2, y1, z + b * w / 2], 0.5, f); K.rod([x + b * w / 2, y0, z - s * w / 2], [x + b * w / 2, y1, z + s * w / 2], 0.5, f); K.box(x, y1, z + b * w / 2, w, 1, 1, f, { ch: 0 }); K.box(x + b * w / 2, y1, z, 1, 1, w, f, { ch: 0 }); } }
  },
  // a hydraulic cylinder that does not move: its barrel from a toward b, its rod the rest of the way
  ram(K, a, b, r = 3, o = {}) {
    const p = (t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)], k = o.k ?? 0.6, f = o.f || M.old; K.rod(a, p(k), r, f, { sides: 8 }); K.rod(p(k - 0.05), p(k + 0.02), r * 1.22, M.iron); K.rod(p(0.02), p(0.09), r * 1.22, M.iron); K.rod(p(k), b, r * 0.5, M.chrome); K.ball(...b, r * 0.8, M.iron); K.ball(...a, r * 0.9, M.iron);
  },
  // a pipe with flanges at its bends
  pipe(K, pts, r = 3, f = M.rust, o = {}) {
    for (let i = 0; i < pts.length - 1; i++) { K.rod(pts[i], pts[i + 1], r, f, { cap: false }); const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2]), q = (t) => pts[i].map((v, k) => lerp(v, pts[i + 1][k], t)), w = Math.min(0.4, r * 0.32 / d); for (const t of [Math.min(0.4, r * 1.3 / d), 1 - Math.min(0.4, r * 1.3 / d)]) K.rod(q(t - w), q(t + w), r * 1.34, M.iron); if (d > r * 14 && o.mid !== false) K.rod(q(0.5 - w), q(0.5 + w), r * 1.34, M.iron); }
    for (let i = 1; i < pts.length - 1; i++) K.ball(...pts[i], r * 1.12, f);
  },
  // a spine: vertebrae threaded on a rod from a to b, a process out of the back of each
  spine(K, a, b, r = 3, n = 0, f = M.bone, o = {}) {
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d), N = n || Math.max(3, Math.round(l / (r * 1.5))), e = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...d).divideScalar(l)));
    K.push(a[0], a[1], a[2], e.x, e.y, e.z); K.rod([0, 0, 0], [0, l, 0], r * 0.42, M.iron2);
    for (let i = 0; i < N; i++) { const y = (i + 0.5) / N * l, t = o.taper ? lerp(1, o.taper, i / N) : 1, q = r * t, hh = l / N; K.lathe([[y + hh * 0.36, q * 0.72], [y + hh * 0.2, q], [y - hh * 0.2, q], [y - hh * 0.36, q * 0.72]], f, { cap: true }); K.box(0, y + hh * 0.02, q * 1.15, q * 0.42, hh * 0.52, q * 1.15, f, { ch: 0.2, t: [0.7, 0.6], tz: q * 0.1 }); for (const s of [-1, 1]) K.box(s * q * 1.1, y, q * 0.24, q * 0.9, hh * 0.32, q * 0.42, f, { ch: 0.16 }); }
    for (const s of [-1, 1]) K.tube([[s * r * 0.55, 0, -r * 0.7], [s * r * 0.8, l * 0.34, -r * 0.95], [s * r * 0.62, l * 0.7, -r * 0.85], [s * r * 0.5, l, -r * 0.6]], r * 0.2, M.sinew, { seg: 4 }); K.pop();
  },
  // a motor: a finned drum, a box of contacts, a shaft
  motor(K, x, y, z, r = 5, l = 12, o = {}) {
    K.push(x, y, z, ...(o.r || [0, 0, Math.PI / 2])); const f = o.f || M.green; K.lathe([[l / 2, r * 0.86], [l / 2 - 1, r], [-l / 2 + 1, r], [-l / 2, r * 0.86]], withPat(f, [PAT.rib, 1.5, 0.6, 0]), { cap: true }); K.lathe([[l / 2 + 1.6, r * 0.5], [l / 2, r * 0.7]], M.iron, { cap: true }); K.rod([0, l / 2, 0], [0, l / 2 + 4, 0], r * 0.2, M.chrome); K.box(0, 0, -r * 1.02, r, l * 0.4, r * 0.4, M.iron, { ch: 0.2 }); for (const s of [-1, 1]) K.box(r * 0.9, s * l * 0.3, 0, r * 0.5, 1.4, r * 1.6, M.iron, { ch: 0.2 }); K.pop();
  },
  gauge(K, x, y, z, r = 2.4, k = 0.6, o = {}) { K.push(x, y, z, ...(o.r || [0, 0, 0])); K.disc(0, 0, 0.3, r * 1.2, M.brass, { th: 0.8 }); K.disc(0, 0, -0.2, r, fin('#d8cfb4', { paint: 0.4 }), { th: 0.3 }); for (let i = 0; i < 9; i++) { const a = -2.2 + i * 0.55; K.box(-Math.sin(a) * r * 0.78, Math.cos(a) * r * 0.78, -0.42, 0.24, r * 0.2, 0.08, i > 6 ? M.red : M.black, { ch: 0, r: [0, 0, a] }); } const a = -2.2 + 4.4 * k; K.box(-Math.sin(a) * r * 0.32, Math.cos(a) * r * 0.32, -0.5, 0.3, r * 0.8, 0.1, M.red, { ch: 0, r: [0, 0, a] }); K.pop(); },
  // wire netting on a frame, w x h, standing
  cage(K, x, y, z, w, h, o = {}) { K.push(x, y, z, ...(o.r || [0, 0, 0])); K.box(0, 0, 0, w, h, 0.2, M.mesh('#544c42', o.p || 2.2), { ch: 0 }); for (const s of [-1, 1]) { K.box(s * w / 2, 0, 0, 0.9, h, 0.9, M.rust2, { ch: 0.1 }); K.box(0, s * h / 2, 0, w, 0.9, 0.9, M.rust2, { ch: 0.1 }); } K.pop(); },
  // a lamp under a wire cage (the glow is put in L)
  lamp(K, L, x, y, z, r = 3, hex = HOTC.amber) { K.lathe([[y + r * 0.9, r * 0.4, r * 0.4, x, z], [y + r * 0.4, r * 1.2, r * 1.2, x, z], [y, r * 1.35, r * 1.35, x, z]], M.iron, { top: true }); L.ball(x, y - r * 0.1, z, [r * 0.7, r * 0.8, r * 0.7], M.glow(hex)); for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.4; K.tube([[x + Math.sin(a) * r * 1.2, y, z + Math.cos(a) * r * 1.2], [x + Math.sin(a) * r * 1.1, y - r * 0.8, z + Math.cos(a) * r * 1.1], [x, y - r * 1.3, z]], 0.18, M.dull, { seg: 4 }); } },
  // a hoop round something hollow: its outside, and its two edges (r0 is the inside of it)
  hoop(K, y0, y1, r, r0, f = M.iron, sides = 16) { K.lathe([[y1, r], [y0, r]], f, { sides }); K.lathe([[y1, r], [y1, r0]], f, { sides }); K.lathe([[y0, r0], [y0, r]], f, { sides }); },
  // something open at both ends, seen from outside and from within: a hopper, a bell, a hood
  funnel(K, rings, f, o = {}) { const w = o.w ?? 0.7; K.lathe(rings, f, { ...o, inv: false }); K.lathe(rings.map(([y, rx, rz = rx, ...q]) => [y, Math.max(0.1, rx - w), Math.max(0.1, rz - w), ...q]), o.in || f, { ...o, inv: true }); const [y, rx, rz = rx, ...q] = rings[0]; K.lathe([[y, rx, rz, ...q], [y, Math.max(0.1, rx - w), Math.max(0.1, rz - w), ...q]], f, { ...o, inv: false }); },
  // cogs: a wheel of n teeth, flat, on the axis it is turned to
  gear(K, r, n = 14, th = 2, f = M.dull, o = {}) { K.push(0, 0, 0, Math.PI / 2, 0, 0); K.lathe([[th / 2, r * 0.9], [-th / 2, r * 0.9]], f, { cap: true, sides: 16 }); K.lathe([[th * 0.75, r * 0.3], [-th * 0.75, r * 0.3]], M.iron, { cap: true }); K.pop(); for (let i = 0; i < n; i++) { const a = i / n * TAU; K.box(Math.sin(a) * r, Math.cos(a) * r, 0, r * 2.6 / n, r * 0.24, th * 0.9, f, { ch: 0.1, r: [0, 0, -a], t: [0.7, 1] }); } if (o.holes !== false) for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; K.disc(Math.sin(a) * r * 0.58, Math.cos(a) * r * 0.58, -th * 0.52, r * 0.15, M.black, { n: 6, th: 0.1 }); } },
  // a housing with something of a skull about it: brow, sockets with lamps in them, a slotted jaw
  skull(K, L, x, y, z, s = 1, o = {}) {
    const f = o.f || M.bone; K.push(x, y, z, ...(o.r || [0, 0, 0]), s); K.lathe([[7, 2.4, 2.8, 0, 1], [5.6, 5, 6, 0, 1], [2, 5.8, 7, 0, 0.6], [-1.4, 5, 5.8, 0, -0.2], [-3.4, 3.6, 4.4, 0, -0.8]], f, { cap: true }); K.box(0, 1.6, -5.9, 8.6, 1.4, 1.6, f, { ch: 0.4, r: [0.25, 0, 0] });
    for (const q of [-1, 1]) { K.disc(q * 2.3, 0, -5.9, [1.6, 1.4], M.black, { th: 0.8 }); L.ball(q * 2.3, 0, -5.9, 0.8, M.glow(o.eye || HOTC.red)); K.box(q * 4.4, -1.9, -3.4, 1.4, 1.8, 3.2, f, { ch: 0.4 }); K.rod([q * 5.4, 0, 1], [q * 6.8, -0.6, 2.6], 1, M.iron); } K.box(0, -2, -6, 1.2, 1.6, 0.8, M.black, { ch: 0.2 });
    for (let i = -3; i <= 3; i++) K.box(i * 1.05, -4.1, -4.9 + Math.abs(i) * 0.3, 0.8, 2.2, 0.8, M.dull, { ch: 0.1 }); K.pop();
  },
  // cables let into a wall, fanned
  loom(K, from, to, n = 5, r = 0.7, o = {}) { const q = seeded(o.seed || 9); for (let i = 0; i < n; i++) { const a = q() * 2 - 1, b = q() * 2 - 1, w = o.w || 5, t = (k, v) => lerp(from[v], to[v], k); K.tube([[from[0] + a * w * 0.4, from[1], from[2] + b * w * 0.4], [t(0.3, 0) + a * w, t(0.4, 1) - (o.sag ?? 6) * (0.6 + q() * 0.6), t(0.3, 2) + b * w], [t(0.75, 0) + b * w * 0.6, t(0.85, 1) - (o.sag ?? 6) * 0.5, t(0.75, 2) + a * w * 0.6], [to[0] + b * 1.2, to[1], to[2] + a * 1.2]], r * (0.7 + q() * 0.6), q() < 0.3 ? M.sinew : q() < 0.5 ? M.hose : M.rubber, { seg: 4 }); } },
  floor(K, w, d, o = {}) { K.box(0, 0.35, 0, w, 0.7, d, o.f || M.plate, { ch: 0.1 }); if (o.haz !== false) for (const s of [-1, 1]) { K.box(0, 0.45, s * (d / 2 - 1.6), w, 0.7, 3, M.haz, { ch: 0.1 }); K.box(s * (w / 2 - 1.6), 0.45, 0, 3, 0.7, d - 6, M.haz, { ch: 0.1 }); } },
  drain(K, x, z, w, d) { K.box(x, 0.8, z, w, 0.5, d, M.black, { ch: 0 }); for (let i = 0; i < w / 2; i++) K.box(x - w / 2 + 1 + i * 2, 1.1, z, 0.9, 0.5, d, M.dull, { ch: 0 }); },
};

// ------------------------------------------------------------------------------------------------- many shapes, one draw
export const NODES = 120;
// parts: [{geo, hose: is it a round of a hose (its corner's place along it and round it by its number)}] -> one geometry, its attributes as small as they go
// (graded: the big faces first, so that from far off only so many of them need be drawn: userData.lod, how many corners at each step away)
export const GRADES = [0.9, 0.24, 0.05];
// D: which node a corner is of, and whether that is a round of a hose - those are drawn from everywhere: how big they are is not in P
function grade(I, P, k = 1, D = null) {
  const C = [[], [], [], []]; for (let i = 0; i < I.length; i += 3) { if (D && D[I[i] * 4 + 1]) { C[0].push(I[i], I[i + 1], I[i + 2]); continue; } const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, s = Math.sqrt(x * x + y * y + z * z) * 0.5 * k; C[s > GRADES[0] ? 0 : s > GRADES[1] ? 1 : s > GRADES[2] ? 2 : 3].push(I[i], I[i + 1], I[i + 2]); }
  let q = 0; const lod = []; for (const L of C) { I.set(L, q); q += L.length; lod.push(q); } return lod;
}
function bakeGeo(parts) {
  let nv = 0, ni = 0; for (const p of parts) { nv += p.geo.attributes.position.count; ni += p.geo.index.count; }
  const P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), U = new Float32Array(nv * 2), C = new Uint8Array(nv * 4), F = new Uint16Array(nv * 4), T = new Float32Array(nv * 4), B = new Int16Array(nv * 4), D = new Uint8Array(nv * 4), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, k = 0;
  parts.forEach((p, id) => {
    const A = p.geo.attributes, n = A.position.count, idx = p.geo.index.array; P.set(A.position.array, v * 3); U.set(A.uv.array, v * 2); T.set(A.aPat.array, v * 4);
    for (let i = 0; i < n; i++) {
      const a = i * 4, b = (v + i) * 4, t = i * 3, no = A.normal.array, co = A.aCol.array, fx = A.aFx.array, pt = A.aPt.array; for (let q = 0; q < 3; q++) { N[b + q] = Math.round(no[t + q] * 127); C[b + q] = Math.round(Math.sqrt(clamp(co[t + q])) * 255); }
      F[b] = Math.round(clamp(fx[a]) * 255); F[b + 1] = Math.round(clamp(fx[a + 1]) * 255); F[b + 2] = Math.round(fx[a + 2]); F[b + 3] = Math.min(65535, Math.floor(fx[a + 3] * 256)); B[b] = Math.round(clamp(pt[a], -3.9, 3.9) * 8192); B[b + 1] = Math.round(Math.min(511, pt[a + 1]) * 64); B[b + 2] = Math.round(Math.min(511, pt[a + 2]) * 64); B[b + 3] = Math.floor(pt[a + 3] * 128); D[b] = id; D[b + 1] = p.hose ? 1 : 0;
      if (p.hose) { const j = Math.floor(i / (p.hose.seg + 1)), an = (i % (p.hose.seg + 1)) / p.hose.seg * TAU, q = (v + i) * 3; P[q] = Math.cos(an); P[q + 1] = j / (p.hose.n - 1); P[q + 2] = Math.sin(an); }
    }
    for (let i = 0; i < idx.length; i++) I[k++] = idx[i] + v; v += n;
  });
  const lod = grade(I, P, 1, D); const g = new THREE.BufferGeometry(), S = (name, a, s, norm = false) => g.setAttribute(name, new THREE.BufferAttribute(a, s, norm)); S('position', P, 3); S('normal', N, 4, true); S('uv', U, 2); S('aCol', C, 4, true); S('aFx', F, 4); S('aPat', T, 4); S('aPt', B, 4); S('aNode', D, 4); g.setIndex(new THREE.BufferAttribute(I, 1)); g.userData.lod = lod; return g;
}
// parts as above; o.lit: each has a light of its own.   put(i, matrix, power | light, how far its belt has run, cut | torch)   hose(i, 16 numbers)
export class Baked {
  // (geos: made before, for another just like it - then nobody frees them here)
  constructor(parts, o = {}) {
    this.meshes = []; this.kept = !!o.keep; const G = o.geos || []; if (!o.geos) for (let i = 0; i < parts.length; i += NODES) G.push(bakeGeo(parts.slice(i, i + NODES))); this.geos = G;
    this.step = 0; for (const g0 of G) { let g = g0; if (this.kept) { g = new THREE.BufferGeometry(); for (const k in g0.attributes) g.setAttribute(k, g0.attributes[k]); g.setIndex(g0.index); g.userData.lod = g0.userData.lod; } const m = new THREE.Mesh(g, androidMaterial({ nodes: NODES, lit: o.lit })); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = o.order || 0; this.meshes.push(m); } this.o = new THREE.Vector3(...(o.at || [0, 0, 0])); for (const m of this.meshes) { m.position.copy(this.o); m.updateMatrix(); }
  }
  add(g) { for (const m of this.meshes) g.add(m); return this; }
  put(i, M, a = 1, b = 0, c = 1e9) { const D = this.meshes[Math.floor(i / NODES)].material.userData.uN.value, k = (i % NODES) * 16, e = M.elements, o = this.o; D[k] = e[0]; D[k + 1] = e[4]; D[k + 2] = e[8]; D[k + 3] = e[12] - o.x; D[k + 4] = e[1]; D[k + 5] = e[5]; D[k + 6] = e[9]; D[k + 7] = e[13] - o.y; D[k + 8] = e[2]; D[k + 9] = e[6]; D[k + 10] = e[10]; D[k + 11] = e[14] - o.z; D[k + 12] = a; D[k + 13] = b; D[k + 14] = c; }
  none(i) { const D = this.meshes[Math.floor(i / NODES)].material.userData.uN.value, k = (i % NODES) * 16; for (let q = 0; q < 12; q++) D[k + q] = 0; }
  curve(i, a, b, c, d, r) { const D = this.meshes[Math.floor(i / NODES)].material.userData.uN.value, k = (i % NODES) * 16, o = this.o; [a, b, c, d].forEach((p, j) => { D[k + j * 4] = p.x - o.x; D[k + j * 4 + 1] = p.y - o.y; D[k + j * 4 + 2] = p.z - o.z; }); D[k + 3] = r; D[k + 7] = 1e9; }
  setLight(l, t) { for (const m of this.meshes) { m.material.userData.uLight.value = l; m.material.userData.uTorch.value = t; } }
  // how far off it is seen from, 0 .. 3: only its bigger faces
  grade(s) { if (s === this.step) return; this.step = s; for (const m of this.meshes) { const L = m.geometry.userData.lod; if (L) m.geometry.setDrawRange(0, s ? Math.max(3, L[3 - s]) : Infinity); } }
  u(name, v) { for (const m of this.meshes) m.material.userData[name].value = v; }
  dispose() { for (const m of this.meshes) { if (!this.kept) m.geometry.dispose(); m.material.dispose(); if (m.parent) m.parent.remove(m); } this.meshes = []; }
}

// ------------------------------------------------------------------------------------------------- the frame
const Va = new THREE.Vector3(), Vb = new THREE.Vector3(), Vc = new THREE.Vector3(), Qa = new THREE.Quaternion(), Qb = new THREE.Quaternion(), Vd = new THREE.Vector3(), NIL = new THREE.BufferGeometry(), UP = new THREE.Vector3(0, 1, 0), DOWN = new THREE.Vector3(0, -1, 0), Mi = new THREE.Matrix4();

export class Rig {
  // o: {wear 0..1, seed, like: {rec, geos} - one that was made before exactly as this is going to be: its shapes are taken over, and none of them is made again}
  constructor(o = {}) {
    this.like = o.like || null; this.rec = this.like ? this.like.rec : []; this.ri = 0;
    this.root = new THREE.Group(); this.in = new THREE.Object3D(); this.in.scale.setScalar(o.k || U); this.root.add(this.in); this.wear = o.wear ?? 0.5; this.seed = o.seed || 7; this.mat = androidMaterial(); this.mats = [this.mat]; this.n = { '': this.in }; this.own = []; this.links = []; this.hoses = []; this.lamps = {}; this.arms = []; this.light = 1; this.torch = 0;
  }
  kit(o = {}) { return new Kit({ wear: o.wear ?? this.wear, seed: o.seed ?? this.seed }); }
  material() { const m = androidMaterial(); this.mats.push(m); m.userData.uLight.value = this.light; m.userData.uTorch.value = this.torch; return m; }
  mesh(K, mat = this.mat) { const g = K.isBufferGeometry ? K : K.build(); if (!g) return null; if (!g.userData.shared) this.own.push(g); const m = new THREE.Mesh(g, mat); return m; }
  // a shape: made - or, when one like this has been made already, only its place among the others
  // (.later, a list: put off.  Its place is there, and what it looks like comes when it is its turn - view.js building: a whole machine at once was a tenth of a second)
  shape(fn, o, mat = this.mat) { if (this.like) return this.rec[this.ri++] ? new THREE.Mesh(NIL, mat) : null; if (this.later) return this._later(fn, o, mat); const K = this.kit(o); fn(K); const m = this.mesh(K, mat); this.rec.push(m ? 1 : 0); return m; }
  _later(fn, o, mat) {
    const m = new THREE.Mesh(NIL, mat), i = this.rec.push(1) - 1;
    this.later.push(() => { const K = this.kit(o); fn(K); const g = K.build(); if (g) { if (!g.userData.shared) this.own.push(g); m.geometry = g; return; } this.rec[i] = 0; const p = m.parent; if (p) { p.remove(m); if (p.userData.mesh === m) delete p.userData.mesh; } }); return m;
  }
  node(name, on, at, fn, o = {}) {
    if (this.baked) this.root.visible = true; const q = new THREE.Object3D(); q.name = name || ''; q.position.set(...at); if (o.r) q.rotation.set(...o.r); if (o.order) q.rotation.order = o.order; (typeof on === 'string' ? this.n[on] || this.in : on || this.in).add(q);
    if (fn) { const m = fn.isBufferGeometry ? this.mesh(fn, o.mat) : this.shape(fn, o, o.mat || this.mat); if (m) { q.add(m); q.userData.mesh = m; } } if (name) this.n[name] = q; return q;
  }
  // a shape with a light of its own: lit(name, 0..1)
  lamp(name, on, at, fn, o = {}) { const m = this.lamps[name] ? this.lamps[name].m : this.material(); if (!this.lamps[name]) this.lamps[name] = { m, k: o.k ?? 1, want: o.k ?? 1 }; m.userData.uPower.value = this.lamps[name].k; return this.node(o.node || null, on, at, fn, { ...o, wear: 0, mat: m }); }
  lit(name, k, now = false) { const l = this.lamps[name]; if (!l) return; l.want = k; if (now) { l.k = k; l.m.userData.uPower.value = k; } }

  // where a point of a joint is, in the rig's own frame
  at(node, p, out = new THREE.Vector3()) { out.set(p[0], p[1], p[2]); let q = typeof node === 'string' ? this.n[node] : node; while (q && q !== this.in) { q.updateMatrix(); out.applyMatrix4(q.matrix); q = q.parent; } return out; }
  // ... and in the world's
  world(node, p, out = new THREE.Vector3()) { return this.at(node, p, out).applyMatrix4(this.in.matrixWorld); }
  // (it stands where it stands: said once)
  place(x, y, z, ry) { this.root.position.set(x, y, z); this.root.rotation.y = ry || 0; this.root.updateMatrixWorld(true); return this; }
  // a point of the world, in the rig's frame
  local(v, out = new THREE.Vector3()) { return this.in.worldToLocal(out.copy(v)); }

  // something stretched between two joints.  o: {kind: 'ram' | 'rod' | 'chain' | 'cable', r, len: how long its barrel is, f}
  link(a, pa, b, pb, o = {}) {
    const r = o.r || 1.6, kind = o.kind || 'ram', L = { a, pa, b, pb, kind, r }, q = L.q = new THREE.Object3D(); this.in.add(q); if (this.baked) this.root.visible = true;
    if (kind === 'ram') { L.len = o.len || 20; q.add(this.shape((K) => { K.rod([0, 0, 0], [0, L.len, 0], r, o.f || M.old); K.rod([0, L.len - r * 1.2, 0], [0, L.len, 0], r * 1.25, M.iron); K.rod([0, 0, 0], [0, r * 1.2, 0], r * 1.25, M.iron); K.ball(0, 0, 0, r * 1.1, M.iron); }, o)); const s = L.s = new THREE.Object3D(); s.add(this.shape((J) => { J.rod([0, 0, 0], [0, -1, 0], r * 0.5, M.chrome); }, { wear: 0.1 })); q.add(s); }
    else if (kind === 'chain') { L.unit = r * 2.6; L.n = o.n || 40; L.mat = this.material(); q.add(this.shape((K) => { for (let i = 0; i < L.n; i++) { const y = -(i + 0.5) * L.unit; K.push(0, y, 0, 0, i % 2 ? Math.PI / 2 : 0, 0); K.ring(0, 0, 0, r * 0.62, r * 0.26, o.f || M.dull, { Rz: r * 1.5, r: [Math.PI / 2, 0, 0], seg: 4 }); K.pop(); } }, o, L.mat)); }
    else q.add(this.shape((K) => { K.rod([0, 0, 0], [0, 1, 0], r, o.f || (kind === 'cable' ? M.black : M.steel)); }, o));
    this.links.push(L); return L;
  }
  hose(a, pa, b, pb, o = {}) { const H = new Hose(this, a, pa, b, pb, o); this.hoses.push(H); if (this.baked) this.root.visible = true; return H; }

  step(dt) {
    for (const k in this.lamps) { const l = this.lamps[k]; if (l.k !== l.want) { l.k += (l.want - l.k) * (1 - Math.exp(-dt * 9)); if (Math.abs(l.k - l.want) < 0.01) l.k = l.want; l.m.userData.uPower.value = l.k; } }
    for (const L of this.links) {
      const A = this.at(L.a, L.pa, Va), B = this.at(L.b, L.pb, Vb), d = Vc.copy(B).sub(A), l = d.length() || 0.001; L.q.position.copy(A); L.q.quaternion.setFromUnitVectors(UP, d.divideScalar(l));
      if (L.kind === 'ram') { const bl = Math.min(L.len, l * 0.96) / L.len; L.q.children[0].scale.y = bl; L.s.position.y = l; L.s.scale.y = Math.max(0.01, l - L.len * bl * 0.92); }
      else if (L.kind === 'chain') { // (it comes down from A: what is not needed is still on the drum)
        L.q.position.copy(B); L.q.quaternion.setFromUnitVectors(DOWN, Vc.copy(A).sub(B).divideScalar(l)); L.mat.userData.uCut.value.set(0, 1, 0, A.applyMatrix4(this.in.matrixWorld).y); }
      else L.q.scale.y = l;
    }
    for (const h of this.hoses) h.step(dt);
  }
  // everything it is made of (that is made of what androids are) in one draw.  Its joints stay what they are; only nobody draws them one by one
  bake(group, keep = false) {
    const L = []; this.root.updateMatrixWorld(true); const lamp = new Map(Object.values(this.lamps).map((l) => [l.m, l])), of = new Map(this.hoses.map((h) => [h.mesh, h])); this.root.traverse((o) => { if (o.isMesh && this.mats.includes(o.material)) L.push(o); }); if (!L.length) return this;
    this.baked = new Baked(this.like ? null : L.map((o) => ({ geo: o.geometry, hose: of.get(o) || null })), { at: this.root.position.toArray(), geos: this.like ? this.like.geos : null, keep: this.like || keep }); if (!this.like && keep) this.made = { rec: this.rec, geos: this.baked.geos }; this.baked.add(group || this.root.parent || this.root); this.parts = L.map((o) => ({ o, lamp: lamp.get(o.material) || null, hose: of.get(o) || null, cut: o.material.userData.uCut.value }));
    for (const o of L) { o.layers.mask = 0; o.geometry = NIL; } for (const g of this.own) g.dispose(); this.own = []; for (const h of this.hoses) { h.geo.dispose(); h.baked = 1; } this.root.updateMatrixWorld = () => {}; this.baked.setLight(this.light, this.torch); this.sync(); this._hush(); return this;
  }
  // (its joints: thousands of them in a great works, and not one that is drawn.  No picture need go through them all to find that out - unless there is something in there after all)
  _hush() { let own = false; this.root.traverse((o) => { if (o !== this.root && (o.isMesh || o.isPoints || o.isLine || o.isSprite || o.isLight) && o.layers.mask) own = true; }); this.root.visible = own; }
  // (every frame it is seen: where its joints are now;  low: what has been put away under this height is not there)
  sync() {
    const B = this.baked; if (!B) return; renew(this.root); const W = this.in.matrixWorld;
    this.parts.forEach((p, i) => { let q = p.o; while (q && q !== this.root && q.visible) q = q.parent; if (q !== this.root || this.low !== undefined && !p.hose && p.o.matrixWorld.elements[13] < this.low) return B.none(i); if (p.hose) { const h = p.hose; B.curve(i, Va.copy(h.A).applyMatrix4(W), Vb.copy(h.p1).applyMatrix4(W), Vc.copy(h.p2).applyMatrix4(W), Vd.copy(h.B).applyMatrix4(W), h.r * W.getMaxScaleOnAxis()); } else B.put(i, p.o.matrixWorld, p.lamp ? p.lamp.k : 1, 0, p.cut.y > 0.5 ? p.cut.w : 1e9); });
  }
  setLight(l, t) { this.light = l; this.torch = t; if (this.baked) return this.baked.setLight(l, t); for (const m of this.mats) { m.userData.uLight.value = l; m.userData.uTorch.value = t; } }
  dispose() { if (this.baked) this.baked.dispose(); for (const g of this.own) g.dispose(); for (const m of this.mats) m.dispose(); for (const h of this.hoses) h.geo.dispose(); if (this.root.parent) this.root.parent.remove(this.root); this.own = []; this.mats = []; }
}

// ------------------------------------------------------------------------------------------------- a hose: a tube of a few rings that hangs between two points and swings a little
class Hose {
  constructor(rig, a, pa, b, pb, o) {
    Object.assign(this, { rig, a, pa, b, pb, sag: o.sag ?? 6, r: o.r || 1, n: o.n || 7, w: new THREE.Vector3(), v: new THREE.Vector3(), lx: 0, da: o.da || null, db: o.db || null }); const seg = this.seg = 5, ghost = !!rig.like, K = rig.kit({ wear: o.wear }), f = o.f || M.hose; if (!ghost) rig.rec.push(1); else rig.ri++;
    // (a tube of its own, so its rings can be moved: seg + 1 points to a ring)
    const base = [], W = Math.max(1, Math.round(TAU * this.r)), H = Math.round((this.n - 1) * (o.step || 6)); if (!ghost) for (let j = 0; j < this.n; j++) for (let k = 0; k <= seg; k++) { const an = k / seg * TAU; base.push(K.vert(Math.cos(an), j, Math.sin(an), Math.cos(an), 0, Math.sin(an), f, (k / seg - 0.5) * W, (j / (this.n - 1) - 0.5) * H, W, H)); }
    if (!ghost) for (let j = 0; j < this.n - 1; j++) for (let k = 0; k < seg; k++) { const p = j * (seg + 1) + k, q = p + 1, s = p + seg + 1, t = s + 1; K.I.push(p, q, s, q, t, s); }
    this.geo = ghost ? NIL : K.build(); this.mesh = new THREE.Mesh(this.geo, o.mat || rig.mat); this.mesh.frustumCulled = false; rig.in.add(this.mesh); this.A = new THREE.Vector3(); this.B = new THREE.Vector3(); this.C = new THREE.Vector3(); this.P = Array.from({ length: this.n }, () => new THREE.Vector3()); this.still = 0; this.p1 = new THREE.Vector3(); this.p2 = new THREE.Vector3();
  }
  step(dt) {
    const { rig, A, B, C, P, n, seg } = this; const ax = A.x, ay = A.y, az = A.z, bx = B.x, by = B.y, bz = B.z; rig.at(this.a, this.pa, A); rig.at(this.b, this.pb, B);
    const mv = Math.abs(A.x - ax) + Math.abs(A.y - ay) + Math.abs(A.z - az) + Math.abs(B.x - bx) + Math.abs(B.y - by) + Math.abs(B.z - bz);
    // the middle of it is a weight on two strings
    const m = Va.copy(A).add(B).multiplyScalar(0.5); m.y -= this.sag; if (!this.on) { C.copy(m); this.on = 1; } const h = Math.min(dt, 0.04); this.v.addScaledVector(Vb.copy(m).sub(C), 60 * h).multiplyScalar(Math.exp(-h * 5)); C.addScaledVector(this.v, h); if (this.baked) { const q = Vb.copy(C).multiplyScalar(2).addScaledVector(A, -0.5).addScaledVector(B, -0.5); this.p1.copy(A).lerp(q, 2 / 3); this.p2.copy(B).lerp(q, 2 / 3); if (this.da) this.p1.add(Va.set(...this.da)); if (this.db) this.p2.add(Va.set(...this.db)); return; }      // (one curve, and the shader puts its rounds on it)
    if (mv < 0.02 && this.v.lengthSq() < 0.01) { if (this.still++ > 3) return; } else this.still = 0;
    for (let i = 0; i < n; i++) { const t = i / (n - 1), u = 1 - t, k = 2 * t * u; P[i].set(A.x * u * u + B.x * t * t + C.x * k * 2 - (A.x + B.x) * 0.5 * k, A.y * u * u + B.y * t * t + C.y * k * 2 - (A.y + B.y) * 0.5 * k, A.z * u * u + B.z * t * t + C.z * k * 2 - (A.z + B.z) * 0.5 * k); if (this.da) P[i].addScaledVector(Va.set(...this.da), u * u * t * 3); if (this.db) P[i].addScaledVector(Va.set(...this.db), t * t * u * 3); }
    const pos = this.geo.attributes.position.array, nor = this.geo.attributes.normal.array; let N = Vb.set(0, 0, 1);
    for (let j = 0; j < n; j++) { const T = Vc.copy(P[Math.min(n - 1, j + 1)]).sub(P[Math.max(0, j - 1)]).normalize(); N.addScaledVector(T, -N.dot(T)); if (N.lengthSq() < 1e-4) N.set(1, 0, 0).addScaledVector(T, -T.x); N.normalize(); const Bx = T.y * N.z - T.z * N.y, By = T.z * N.x - T.x * N.z, Bz = T.x * N.y - T.y * N.x; for (let k = 0; k <= seg; k++) { const a = k / seg * TAU, c = Math.cos(a), s = Math.sin(a), i = (j * (seg + 1) + k) * 3, X = N.x * c + Bx * s, Y = N.y * c + By * s, Z = N.z * c + Bz * s; nor[i] = X; nor[i + 1] = Y; nor[i + 2] = Z; pos[i] = P[j].x + X * this.r; pos[i + 1] = P[j].y + Y * this.r; pos[i + 2] = P[j].z + Z * this.r; } }
    this.geo.attributes.position.needsUpdate = true; this.geo.attributes.normal.needsUpdate = true;
  }
}

// ------------------------------------------------------------------------------------------------- an arm
// It stands (or hangs: o.hang) at `at`, turns, leans, bends, and its tool's tip goes where it is told, pointing the way it is told.
//   o: {L1, L2: its two bones; T: how long the tool is; h: how high its shoulder is off what it stands on; r: how stout; bend: -1 elbow up, 1 elbow down; style: 'bone' | 'crane'; tool: a name of TOOLS; seed}
export class Arm {
  constructor(rig, name, on, at, o = {}) {
    const L1 = this.L1 = o.L1 || 30, L2 = this.L2 = o.L2 || 28, T = this.T = o.T || 10, r = this.r = o.r || 3, h = this.h = o.h ?? 8, hang = o.hang ? -1 : 1; this.rig = rig; this.o = o; const no = { wear: o.wear, seed: o.seed }; this.bend = o.bend ?? -1; this.hang = hang;
    const B = this.B = rig.node(name, on, at, (K) => { K.lathe([[hang * h * 0.4, r * 2.1], [0, r * 2.6]].sort((p, q) => q[0] - p[0]), M.iron, { cap: true }); K.lathe([[hang * h * 0.55, r * 1.5], [hang * h * 0.4, r * 1.7]].sort((p, q) => q[0] - p[0]), M.haz, { cap: true }); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; K.rod([Math.sin(a) * r * 2.2, 0, Math.cos(a) * r * 2.2], [Math.sin(a) * r * 2.2, hang * h * 0.46, Math.cos(a) * r * 2.2], r * 0.18, M.dull); } }, no);
    const Y = this.Y = rig.node(name + '.y', B, [0, 0, 0], (K) => { K.lathe([[hang * h * 0.86, r * 1.3], [hang * h * 0.5, r * 1.5]].sort((p, q) => q[0] - p[0]), M.rust, { cap: true }); for (const s of [-1, 1]) K.box(s * r * 1.35, hang * h * 0.95, 0, r * 0.7, r * 3.2, r * 2.6, M.rust, { ch: r * 0.16 }); K.push(0, hang * h, 0, 0, 0, Math.PI / 2); K.lathe([[r * 1.9, r * 0.7], [-r * 1.9, r * 0.7]], M.chrome, { cap: true }); K.pop(); }, no);
    const seg = (K, L, q, k) => { if (o.style === 'crane') { G.lattice(K, 0, 0, 0, L, q * 1.5, M.rust, Math.round(L / (q * 2.2))); K.rod([0, 0, 0], [0, L, 0], q * 0.3, M.iron2); } else { G.spine(K, [0, q * 0.6, 0], [0, L - q * 0.6, 0], q, 0, k ? M.dull : M.bone, { taper: 0.72 }); K.box(0, L * 0.5, -q * 1.25, q * 0.9, L * 0.62, q * 0.5, M.rust2, { ch: 0.3 }); } K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[q * 1.25, q * 1.05], [-q * 1.25, q * 1.05]], M.iron, { cap: true }); K.pop(); };
    const S = this.S = rig.node(name + '.s', Y, [0, hang * h, 0], (K) => seg(K, L1, r, 0), no), E = this.E = rig.node(name + '.e', S, [0, L1, 0], (K) => seg(K, L2, r * 0.8, 1), no), W = this.W = rig.node(name + '.w', E, [0, L2, 0], (K) => { K.ball(0, 0, 0, r * 0.85, M.iron); K.lathe([[0, r * 0.62], [-T * 0.34, r * 0.72]], M.steel, { cap: true }); }, no);
    this.tool = o.tool ? TOOLS[o.tool](rig, name, W, T, r, o) : null;
    if (o.rams !== false) { rig.link(Y, [0, hang * h * 0.5, r * 2.2], S, [0, L1 * 0.44, r * 1.0], { r: r * 0.36, len: L1 * 0.34, seed: o.seed }); rig.link(S, [0, L1 * 0.36, r * 1.2], E, [0, L2 * 0.3, r * 1.0], { r: r * 0.32, len: L1 * 0.4, seed: o.seed }); }
    this.p = new THREE.Vector3(...(o.rest || [at[0], at[1] + hang * h + (L1 + L2) * 0.5 * hang, at[2] - (L1 + L2) * 0.4])); this.g = this.p.clone(); this.d = new THREE.Vector3(...(o.dir || [0, -1, 0])).normalize(); this.dg = this.d.clone(); this.k = 6; this.gr = this.gw = o.grip0 ?? 0; this.tw = this.twg = 0; this.base = new THREE.Vector3(...at); this.t = o.seed || 0; this.sp = 0; rig.arms.push(this);
    const par = typeof on === 'string' ? rig.n[on] : on; this.par = par && par !== rig.in ? par : null; this.hosed = o.hose !== false ? rig.hose(Y, [r * 1.2, hang * h * 0.4, r * 1.6], E, [r * 0.7, L2 * 0.4, r * 0.9], { r: r * 0.24, sag: L1 * 0.22, f: M.sinew }) : null;
  }
  // it is to be there in so many seconds, and is: whatever it is reaching for may move meanwhile.  tag: which reach this is;  up: how high it swings on the way
  by(x, y, z, left, tag, up = 0) { this.g.set(x, y, z); if (tag !== this.tag || left > this.left + 0.08) { this.tag = tag; this.from = (this.from || new THREE.Vector3()).copy(this.p); this.all = Math.max(0.05, left); } this.left = Math.max(0, left); this.arc = up; this.timed = 1; return this; }
  to(x, y, z, k) { if (x && x.isVector3) { if (y) this.k = y; this.g.copy(x); } else { this.g.set(x, y, z); if (k) this.k = k; } return this; }
  aim(x, y, z) { if (x && x.isVector3) this.dg.copy(x); else this.dg.set(x, y, z); this.dg.normalize(); return this; }
  now() { this.p.copy(this.g); this.d.copy(this.dg); this.gr = this.gw; this.tw = this.twg; return this; }
  grip(k) { this.gw = k; return this; }
  twist(a) { this.twg = a; return this; }
  // where its tip is (the rig's frame)
  tip(out = new THREE.Vector3()) { return out.copy(this.p); }
  far() { return this.p.distanceTo(this.g); }
  step(dt) {
    this.t += dt; const e = 1 - Math.exp(-dt * this.k), ed = 1 - Math.exp(-dt * Math.max(5, this.k)); const ox = this.p.x, oy = this.p.y, oz = this.p.z; if (this.timed) { this.timed = 0; const u = clamp(1 - this.left / this.all), k = smooth(u); this.p.copy(this.from).lerp(this.g, k); this.p.y += Math.sin(u * Math.PI) * this.arc; this.left = Math.max(0, this.left - dt); } else { this.p.lerp(this.g, e); this.tag = null; } this.d.lerp(this.dg, ed).normalize(); this.gr += (this.gw - this.gr) * (1 - Math.exp(-dt * 12)); this.tw += (this.twg - this.tw) * ed; const v = Math.hypot(this.p.x - ox, this.p.y - oy, this.p.z - oz) / Math.max(dt, 1e-3); this.sp += (v - this.sp) * (1 - Math.exp(-dt * 6));
    // the wrist, in the frame of what it stands on; a servo is never quite still
    const jit = Math.min(1, this.sp / 60) * 0.16, W = Va.copy(this.p).addScaledVector(this.d, -this.T); W.x += Math.sin(this.t * 47) * jit; W.y += Math.sin(this.t * 41 + 1) * jit; let D = Vb.copy(this.d); if (this.par) { Mi.identity(); let q = this.par; const L = []; while (q && q !== this.rig.in) { L.unshift(q); q = q.parent; } for (const o of L) { o.updateMatrix(); Mi.multiply(o.matrix); } Mi.invert(); W.applyMatrix4(Mi); D.transformDirection(Mi); }
    const bx = W.x - this.B.position.x, by = W.y - this.B.position.y - this.hang * this.h, bz = W.z - this.B.position.z, r = Math.hypot(bx, bz), yaw = r > 0.4 ? Math.atan2(-bx, -bz) : this.Y.rotation.y, L1 = this.L1, L2 = this.L2, D0 = clamp(Math.hypot(r, by), Math.abs(L1 - L2) + 0.5, L1 + L2 - 0.4), phi = Math.atan2(r, by), a1 = Math.acos(clamp((L1 * L1 + D0 * D0 - L2 * L2) / (2 * L1 * D0), -1, 1)), a2 = Math.acos(clamp((L1 * L1 + L2 * L2 - D0 * D0) / (2 * L1 * L2), -1, 1)), s = this.bend;
    this.Y.rotation.y = yaw; this.S.rotation.x = -(phi + s * a1); this.E.rotation.x = s * (Math.PI - a2);
    // the tool: its own way, whatever the arm does
    Qa.setFromAxisAngle(UP, yaw); Qb.setFromAxisAngle(Va.set(1, 0, 0), this.S.rotation.x + this.E.rotation.x); Qa.multiply(Qb).invert(); Qb.setFromUnitVectors(DOWN, D); this.W.quaternion.copy(Qa).multiply(Qb); if (this.tw) this.W.quaternion.multiply(Qa.setFromAxisAngle(UP, this.tw)); if (this.tool) this.tool.step(dt, this.gr, this);
  }
}

// ------------------------------------------------------------------------------------------------- what is at the end of one
const finger = (rig, W, T, r, a, o = {}) => { const q = rig.node(null, W, [Math.sin(a) * r * 0.7, -T * 0.36, Math.cos(a) * r * 0.7], null, { r: [0, a, 0] }), p = rig.node(null, q, [0, 0, 0], (K) => { K.box(0, -T * 0.16, r * 0.34, r * 0.5, T * 0.4, r * 0.5, o.f || M.dull, { ch: 0.2 }); K.ball(0, 0, r * 0.1, r * 0.34, M.iron); K.ball(0, -T * 0.36, r * 0.46, r * 0.32, M.iron); }), e = rig.node(null, p, [0, -T * 0.36, r * 0.46], (K) => { K.box(0, -T * 0.14, -r * 0.1, r * 0.44, T * 0.36, r * 0.4, o.f || M.dull, { ch: 0.16, t: [1, 1], tz: 0 }); K.box(0, -T * 0.32, -r * 0.42, r * 0.36, r * 0.3, r * 0.6, M.rubber, { ch: 0.1 }); }); return { p, e }; };
export const TOOLS = {
  claw3(rig, name, W, T, r, o) { const F = [0, 1, 2].map((i) => finger(rig, W, T, r, i / 3 * TAU + (o.turn || 0), o)); return { step(dt, g) { for (const f of F) { f.p.rotation.x = lerp(-0.75, 0.12, g); f.e.rotation.x = lerp(0.35, 0.78, g); } } }; },
  claw4(rig, name, W, T, r, o) { const F = [0, 1, 2, 3].map((i) => finger(rig, W, T, r, i / 4 * TAU + 0.785, o)); return { step(dt, g) { for (const f of F) { f.p.rotation.x = lerp(-0.85, 0.1, g); f.e.rotation.x = lerp(0.3, 0.72, g); } } }; },
  jaws(rig, name, W, T, r) { const J = [-1, 1].map((s) => rig.node(null, W, [s * r * 0.5, -T * 0.36, 0], (K) => { K.box(s * r * 0.3, -T * 0.2, 0, r * 0.5, T * 0.5, r * 1.7, M.dull, { ch: 0.2 }); K.box(s * r * 0.02, -T * 0.48, 0, r * 0.44, T * 0.3, r * 1.5, withPat(M.rubber, [PAT.rib, 0.9, 0.5, 0]), { ch: 0.16 }); K.ball(0, 0, 0, r * 0.4, M.iron); })); return { step(dt, g) { J[0].rotation.z = lerp(-0.62, 0.02, g); J[1].rotation.z = lerp(0.62, -0.02, g); } }; },
  hand(rig, name, W, T, r) { // a hand of rods: four fingers and a thumb
    const P = rig.node(null, W, [0, -T * 0.34, 0], (K) => { K.box(0, -T * 0.12, 0, r * 1.7, T * 0.26, r * 0.6, M.dull, { ch: 0.2 }); for (let i = 0; i < 4; i++) K.rod([(i - 1.5) * r * 0.42, 0, 0], [(i - 1.5) * r * 0.42, -T * 0.24, 0], r * 0.13, M.chrome); }), F = [0, 1, 2, 3].map((i) => { const a = rig.node(null, P, [(i - 1.5) * r * 0.42, -T * 0.25, 0], (K) => { K.rod([0, 0, 0], [0, -T * 0.2, 0], r * 0.15, M.bone); K.ball(0, -T * 0.2, 0, r * 0.18, M.iron); }), b = rig.node(null, a, [0, -T * 0.2, 0], (K) => { K.rod([0, 0, 0], [0, -T * 0.2, 0], r * 0.12, M.bone); K.rod([0, -T * 0.2, 0], [0, -T * 0.26, 0], r * 0.13, M.rubber); }); return [a, b]; }), th = rig.node(null, P, [r * 0.9, -T * 0.04, 0], (K) => { K.rod([0, 0, 0], [r * 0.2, -T * 0.22, 0], r * 0.16, M.bone); }); return { step(dt, g, arm) { F.forEach(([a, b], i) => { const w = Math.sin(arm.t * 2.1 + i * 0.9) * 0.05; a.rotation.x = lerp(-0.12, 0.9, g) + w; b.rotation.x = lerp(0.1, 1.25, g) + w; }); th.rotation.z = lerp(0.7, -0.35, g); } }; },
  saw(rig, name, W, T, r) { const q = rig.node(null, W, [0, -T * 0.7, 0], (K) => { G.gear(K, T * 0.34, 22, 0.7, M.chrome, { holes: false }); K.disc(0, 0, -0.6, T * 0.1, M.red, { th: 0.5 }); }); rig.node(null, W, [0, -T * 0.4, 0], (K) => { K.box(0, 0, 1.6, r * 0.7, T * 0.5, r * 0.7, M.yellow, { ch: 0.2 }); K.lathe([[T * 0.02, T * 0.4], [-T * 0.2, T * 0.42]], M.red, { a0: -1.2, a1: 1.2 }); G.motor(K, 0, T * 0.02, 3, r * 0.6, r * 2, { r: [Math.PI / 2, 0, 0], f: M.iron }); }); let v = 0; return { q, step(dt, g) { v += (g * 34 - v) * Math.min(1, dt * 5); q.rotation.z += v * dt; } }; },
  // a socket on a spindle, with a motor behind it and a bar that takes the turn of it
  driver(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.34, 0], (K) => { K.lathe([[T * 0.06, r * 0.8], [-T * 0.02, r * 1.05], [-T * 0.26, r * 1.05], [-T * 0.32, r * 0.7]], M.yellow, { cap: true }); for (let i = 0; i < 5; i++) K.ring(0, -T * 0.04 - i * T * 0.045, 0, r * 1.06, r * 0.1, M.iron); K.rod([r * 1.0, -T * 0.1, 0], [r * 2.3, -T * 0.1, 0], r * 0.2, M.dull); K.rod([r * 2.3, -T * 0.1, 0], [r * 2.3, -T * 0.6, 0], r * 0.16, M.dull); K.ball(r * 2.3, -T * 0.6, 0, r * 0.26, M.rubber); }); const q = rig.node(null, W, [0, -T * 0.68, 0], (K) => { K.lathe([[T * 0.1, r * 0.34], [-T * 0.12, r * 0.34]], M.chrome, { cap: true }); K.lathe([[-T * 0.1, r * 0.62], [-T * 0.32, r * 0.62]], M.steel, { sides: 6 }); K.lathe([[-T * 0.12, r * 0.44], [-T * 0.321, r * 0.44]], M.black, { sides: 6 }); for (let i = 0; i < 3; i++) { const a = i / 3 * TAU; K.box(Math.sin(a) * r * 0.62, -T * 0.2, Math.cos(a) * r * 0.62, r * 0.16, T * 0.12, r * 0.16, M.brass, { ch: 0.04 }); } }); let v = 0; return { q, step(dt, g) { v += (g * 26 - v) * Math.min(1, dt * 6); q.rotation.y += v * dt; q.position.y = -T * 0.68 - (g > 0.5 ? Math.abs(Math.sin(q.rotation.y * 3)) * r * 0.08 : 0); } }; },
  // two blades on one bolt
  snips(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.34, 0], (K) => { K.box(0, -T * 0.08, 0, r * 1.2, T * 0.22, r * 0.9, M.old, { ch: 0.2 }); K.push(0, -T * 0.24, 0, Math.PI / 2, 0, 0); K.lathe([[r * 0.7, r * 0.46], [-r * 0.7, r * 0.46]], M.brass, { cap: true }); K.pop(); }); const B = [-1, 1].map((s) => rig.node(null, W, [0, -T * 0.58, s * r * 0.16], (K) => { K.box(s * r * 0.16, -T * 0.22, 0, r * 0.5, T * 0.5, r * 0.22, M.chrome, { ch: 0.1, b: [0.2, 1] }); K.box(s * r * 0.5, T * 0.1, 0, r * 0.4, T * 0.22, r * 0.3, M.iron, { ch: 0.08, r: [0, 0, s * -0.4] }); })); return { step(dt, g) { B[0].rotation.z = lerp(-0.55, 0.04, g); B[1].rotation.z = lerp(0.55, -0.04, g); } }; },
  // three of them on one drum, and it brings round whichever is wanted (arm.sel: 0 a saw, 1 snips, 2 a driver)
  turret(rig, name, W, T, r, o) {
    const D = rig.node(null, W, [0, -T * 0.34, 0], (K) => { K.push(0, 0, 0, Math.PI / 2, 0, 0); K.lathe([[r * 0.8, r * 1.5], [-r * 0.8, r * 1.5]], M.yellow, { cap: true, sides: 12 }); K.pop(); K.ball(0, 0, 0, r * 0.9, M.iron); }), H = [0, 1, 2].map((i) => rig.node(null, D, [0, 0, 0], null, { r: [0, 0, i / 3 * TAU] })), L = ['saw', 'snips', 'driver'].map((k, i) => TOOLS[k](rig, name + k, H[i], T, r * (k === 'saw' ? 1 : 0.9), o)); let a = 0;
    return { step(dt, g, arm) { const s = arm.sel || 0, d = Math.atan2(Math.sin(-s / 3 * TAU - a), Math.cos(-s / 3 * TAU - a)); a += d * Math.min(1, dt * 6); D.rotation.z = a; L.forEach((q, i) => q.step(dt, i === s ? g : i === 1 ? 0.5 : 0, arm)); } };
  },
  torch(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.36, 0], (K) => { K.lathe([[0, r * 0.5], [-T * 0.34, r * 0.34], [-T * 0.5, r * 0.22]], M.brass, { cap: true }); K.rod([r * 0.6, 0, 0], [r * 0.3, -T * 0.4, 0], r * 0.12, M.copper); }); const f = rig.lamp(name + '.fire', W, [0, -T * 0.86, 0], (K) => { K.lathe([[0, r * 0.16], [-T * 0.1, r * 0.22], [-T * 0.34, 0.05]], M.glow('#9fe0ff')); K.lathe([[0, r * 0.22], [-T * 0.12, r * 0.34], [-T * 0.6, 0.05]], M.glow('#ff9a3c', 0.9)); }, { k: 0 }); return { step(dt, g, arm) { rig.lit(name + '.fire', g, true); f.visible = g > 0.05; f.scale.set(1, g * (0.8 + 0.3 * Math.sin(arm.t * 61)), 1); } }; },
  needle(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.36, 0], (K) => { K.lathe([[0, r * 0.5], [-T * 0.2, r * 0.5], [-T * 0.26, r * 0.2]], M.steel, { cap: true }); K.rod([0, -T * 0.24, 0], [0, -T * 0.64, 0], r * 0.08, M.chrome); K.lathe([[-T * 0.06, r * 0.56], [-T * 0.14, r * 0.56]], M.glass); }); return { step() {} }; },
  spoon(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.36, 0], (K) => { K.rod([0, 0, 0], [0, -T * 0.44, 0], r * 0.13, M.chrome); K.push(0, -T * 0.54, 0); K.lathe([[T * 0.1, 0.05], [T * 0.06, r * 0.34], [-T * 0.02, r * 0.4], [-T * 0.1, r * 0.2]], M.chrome, { a0: -2.0, a1: 2.0 }); K.pop(); }); return { step() {} }; },
  nozzle(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.36, 0], (K) => { K.lathe([[0, r * 0.6], [-T * 0.3, r * 0.5], [-T * 0.36, r * 0.9], [-T * 0.6, r * 1.1]], M.brass); K.lathe([[-T * 0.56, r * 0.9], [-T * 0.58, 0.1]], M.black); }); return { step() {} }; },
  brush(rig, name, W, T, r) { const q = rig.node(null, W, [0, -T * 0.62, 0], (K) => { K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[r * 1.3, r * 1.1], [-r * 1.3, r * 1.1]], fin('#8a7a52', { k: KIND.hair, gloss: 0.1, pat: [PAT.fur, 0, 0, 0] }), { cap: true }); K.rod([0, -r * 1.7, 0], [0, r * 1.7, 0], r * 0.24, M.dull); K.pop(); }); rig.node(null, W, [0, -T * 0.4, 0], (K) => { for (const s of [-1, 1]) K.box(s * r * 1.6, -T * 0.12, 0, r * 0.3, T * 0.36, r * 0.6, M.iron, { ch: 0.1 }); K.box(0, T * 0.05, 0, r * 3.4, r * 0.5, r * 0.8, M.iron, { ch: 0.1 }); }); let v = 0; return { step(dt, g) { v += (g * 26 - v) * Math.min(1, dt * 4); q.rotation.x += v * dt; } }; },
  hook(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.36, 0], (K) => { K.rod([0, 0, 0], [0, -T * 0.16, 0], r * 0.3, M.steel); const P = []; for (let i = 0; i <= 8; i++) { const a = -0.3 + i / 8 * 4.2; P.push([Math.sin(a) * r * 0.8 - 0.1, -T * 0.16 - r * 0.8 + Math.cos(a) * r * 0.8, 0]); } K.tube(P, (t) => r * (0.3 - 0.16 * t), M.steel, { seg: 5 }); }); return { step() {} }; },
  pad(rig, name, W, T, r) { rig.node(null, W, [0, -T * 0.36, 0], (K) => { K.lathe([[0, r * 0.4], [-T * 0.3, r * 0.4]], M.chrome); K.lathe([[-T * 0.3, r * 0.6], [-T * 0.44, r * 1.3], [-T * 0.6, r * 1.5]], M.rubber, { cap: true }); }); return { step() {} }; },
};

// ------------------------------------------------------------------------------------------------- when things happen
export class Cue {
  constructor(run) { this.run = run; this.by = {}; for (const [t, w, a] of run.b || []) (this.by[w] = this.by[w] || []).push([t, a]); this.r = seeded((run.seed || 1) + 11); }
  has(w) { return !!this.by[w]; }
  t(w, i = 0) { const L = this.by[w]; return L && L[i] ? L[i][0] : 1e9; }
  arg(w, i = 0) { const L = this.by[w]; return L && L[i] ? L[i][1] : null; }
  all(w) { return this.by[w] || []; }
  n(w) { return (this.by[w] || []).length; }
  // how far between two moments it is, eased
  k(t, a, b) { return smooth((t - a) / Math.max(0.001, b - a)); }
  // up over a, held, and down again at b
  bump(t, a, b, w = 0.4) { return smooth((t - a + w) / w) * (1 - smooth((t - b) / w)); }
}
// a path of [time, value or [values]] keys, eased between
export function keys(t, L) { if (t <= L[0][0]) return L[0][1]; for (let i = 1; i < L.length; i++) if (t < L[i][0]) { const k = smooth((t - L[i - 1][0]) / Math.max(1e-3, L[i][0] - L[i - 1][0])), a = L[i - 1][1], b = L[i][1]; return Array.isArray(a) ? a.map((v, j) => lerp(v, b[j], k)) : lerp(a, b, k); } return L[L.length - 1][1]; }
export const hash1 = (s) => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) % 99991; return h; };

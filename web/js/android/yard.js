// The yard's offcuts: what the twenty machines of errands.js are put together out of, and what moves them.
//
// Nothing in here was made for what it is used for.  The spines were spines.  The hands were on somebody.  A face makes a good
// plate, being curved both ways already, and there are always faces left over: it is the one part nobody will buy second-hand.
//
//   offcuts(S)            the finishes: old porcelain, silicone gone the colour of tea, wet hose, black iron, somebody's hair
//   femur vertebra spine ribs hand limb mask denture eye ...      pieces, each drawn into a Kit where it is wanted
//   Rig, Leg              joints of its own under a body; a leg of two or three bones with rams across the knee, that is planted
//   flip, sway, ...       a chain that runs (the same thing drawn a few times, a link further on each time, and one of them shown),
//                         a weight on a thread, a twitch
//
// All in skin pixels, -z ahead, x to the unit's right.
import * as THREE from 'three';
import { KIND, PAT, fin, shadeHex, clamp, lerp, smooth, TAU } from './kit.js';

export const PNT = (hex, o = {}) => fin(hex, { k: KIND.paint, gloss: 0.26, ...o }), CLO = (hex, o = {}) => fin(hex, { k: KIND.cloth, gloss: 0.06, ...o }), RUB = (hex, o = {}) => fin(hex, { k: KIND.rubber, gloss: 0.25, ...o }), MET = (hex, o = {}) => fin(hex, { k: KIND.chrome, gloss: 0.46, ...o }),
  GLO = (hex, glow = 1) => fin(hex, { k: KIND.glass, gloss: 0.6, glow }), POR = (hex, o = {}) => fin(hex, { k: KIND.porc, gloss: 0.42, ...o }), HAIR = (hex, o = {}) => fin(hex, { k: KIND.hair, gloss: 0.12, pat: [PAT.strand, 3, 0.6, 0], ...o });
export const VENT = (f, n = 5, w = 0.6) => ({ ...f, pat: [PAT.vent, n, w, 0] }), HAZ = (f, a = 1.6) => ({ ...f, pat: [PAT.hazard, a, 0, 0] }), RIV = (f, a = 1.4) => ({ ...f, pat: [PAT.rivet, a, 0, 0] }), RIB = (f, a = 0.42) => ({ ...f, pat: [PAT.rib, a, 0.6, 0] }), PERF = (f, r = 0, b = 0.8) => ({ ...f, pat: [PAT.perf, r, b, 0] }), BRU = (f) => ({ ...f, pat: [PAT.brush, 1, 0, 0] }), HIDE = (f) => ({ ...f, pat: [PAT.leather, 0, 0, 0] });
export const dim = (f, d) => ({ ...f, sh: (f.sh || 0) + d });

// whose they were: a skin for each part that is still wearing one
const DONORS = [['#c6bdae', 'porc'], ['#a07a63', 'skin'], ['#b99a86', 'skin'], ['#4e3a31', 'skin'], ['#686d71', 'paint'], ['#85682f', 'paint'], ['#2e2f34', 'paint'], ['#754c37', 'skin'], ['#b3a998', 'porc'], ['#4d5954', 'paint'], ['#a98a76', 'skin'], ['#6e3028', 'paint']];
const LOCKS = ['#1d1614', '#33201a', '#553a24', '#74654c', '#4c4642', '#36180f'];

export function offcuts(S) {
  const q = S.f, n = S.n2, own = (i) => { const [hex, k] = DONORS[Math.floor(n(i * 1.31 + 0.7, i * 0.77 + 2.3, 4) * 0.999 * DONORS.length)]; const sm = [PAT.seam, 0, 3.4 + n(i, 5.5, 1) * 1.6, 0.42]; return k === 'porc' ? POR(hex, { pat: sm }) : k === 'skin' ? RUB(hex, { gloss: 0.34, paint: 0.55, pat: sm }) : PNT(hex, { pat: sm }); };
  return { ...q, own, n,
    bone: POR('#c4b591', { gloss: 0.18 }), bone2: POR('#8d8062', { gloss: 0.12 }), porc: POR('#d6cdbf'), porc2: POR('#a99f90', { gloss: 0.3 }), skin: RUB('#b08a72', { gloss: 0.34, paint: 0.5 }), hide: HIDE(RUB('#6b4a3b', { gloss: 0.22 })), pelt: HIDE(RUB('#94705a', { gloss: 0.2 })),
    gut: RIB(RUB('#4b2523', { gloss: 0.72 }), 0.6), gut2: RUB('#6e2c28', { gloss: 0.8 }), hose: RIB(RUB('#1e1f22', { gloss: 0.4 }), 0.5), raw: RUB('#7c211c', { gloss: 0.85 }), gum: RUB('#8a4640', { gloss: 0.7 }), tooth: POR('#cfc39c', { gloss: 0.5 }), gold: MET('#a57d34', { gloss: 0.7 }),
    iron: PNT('#26272b', { gloss: 0.18 }), black: PNT('#131417', { gloss: 0.4 }), steel: MET('#868c92', { gloss: 0.5 }), dull: MET('#4d5257', { gloss: 0.3 }), rust: PNT('#55301f', { gloss: 0.06 }), copper: MET('#8a5636', { gloss: 0.5 }), oil: RUB('#0b0b0d', { gloss: 0.95 }), hole: RUB('#070708', { gloss: 0.02, paint: 0 }),
    bile: GLO('#7f8f34', 0.2), serum: GLO('#8d5a34', 0.16), wash: GLO('#6d4a44', 0.12), cold: GLO('#a9e2d2', 0.8), ember: GLO('#ff5d14', 1), coal: GLO('#8c1f08', 0.6), white: GLO('#fff6dc', 1), eyew: POR('#d8cfae', { gloss: 0.95 }), lock: HAIR(LOCKS[Math.floor(n(3.1, 8.2, 6) * 0.999 * LOCKS.length)]), lock2: HAIR(LOCKS[Math.floor(n(7.7, 1.2, 6) * 0.999 * LOCKS.length)]),
    tape: CLO('#8f8a7c'), sheet: CLO('#a39c8b', { pat: [PAT.weave, 0, 0, 0] }) };
}

// ------------------------------------------------------------------------------------------------- frames to draw in
const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _u = new THREE.Vector3(0, 1, 0), _d = new THREE.Vector3(), _m = new THREE.Matrix4(), _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3();
// up the line from a to b: fn(its length), y going from 0 to that
export function along(K, a, b, fn, roll = 0) {
  _d.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); const l = _d.length() || 1e-3; _q.setFromUnitVectors(_u, _d.divideScalar(l)); _e.setFromQuaternion(_q);
  K.push(a[0], a[1], a[2], _e.x, _e.y, _e.z); if (roll) K.push(0, 0, 0, 0, roll, 0); fn(l); if (roll) K.pop(); K.pop();
}
// at p, y along `up`, z as near as may be to `back`
export function seat(K, p, up, back, fn) {
  _y.set(...up).normalize(); _z.set(...back).addScaledVector(_y, -_y.dot(_z)); if (_z.lengthSq() < 1e-6) _z.set(0, 0, 1).addScaledVector(_y, -_y.z); _z.normalize(); _x.crossVectors(_y, _z); _m.makeBasis(_x, _y, _z); _e.setFromRotationMatrix(_m);
  K.push(p[0], p[1], p[2], _e.x, _e.y, _e.z); fn(); K.pop();
}
const mid = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const walk = (pts, t) => { const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2])); const d = t * L[L.length - 1]; let i = 1; while (i < L.length - 1 && d > L[i]) i++; return [mid(pts[i - 1], pts[i], clamp((d - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]))), i, L[L.length - 1]]; };

// ------------------------------------------------------------------------------------------------- bones
export function femur(K, a, b, r, f, o = {}) {
  along(K, a, b, (l) => {
    const e = Math.min(r * 2.2, l * 0.24);
    K.lathe([[l - e * 0.3, r * 0.95], [l - e, r * 0.72], [l * 0.5, r * 0.56], [e, r * 0.72], [e * 0.3, r * 0.95]], f, { sides: 6, cap: true });
    K.ball(-r * 0.62, r * 0.5, 0, [r * 0.76, r * 0.72, r * 0.95], f, { seg: 6, n: 3 }); K.ball(r * 0.62, r * 0.5, 0, [r * 0.76, r * 0.72, r * 0.95], f, { seg: 6, n: 3 });
    K.ball(r * 0.86, l - r * 0.35, 0, r * 0.84, f, { seg: 6, n: 3 }); K.box(-r * 0.62, l - r * 0.75, 0, r * 0.95, r * 1.3, r * 1.1, f, { ch: r * 0.3 });
    if (o.pin) for (const y of [e * 1.15, l - e * 1.15]) K.lathe([[y + r * 0.2, r * 0.86], [y - r * 0.2, r * 0.86]], o.pin, { sides: 6, cap: true });
  }, o.roll || 0);
}
// one bone of a back: y along it, its spine toward z
export function vertebra(K, s, h, f, d, o = {}) {
  K.box(0, 0, 0, 1.5 * s, h * 0.66, 1.15 * s, f, { ch: 0, b: [0.9, 0.92] }); if (d) K.box(0, h * 0.5, 0, 1.16 * s, h * 0.36, 0.84 * s, d, { ch: 0 });
  K.box(0, -h * 0.12, 1.12 * s, 0.36 * s, h * 0.4, 1.3 * s, f, { ch: 0, r: [0.42, 0, 0] }); if (o.wings !== false) for (const e of [-1, 1]) K.box(e * 1.05 * s, 0, 0.34 * s, 0.95 * s, h * 0.26, 0.34 * s, f, { ch: 0, r: [0, -e * 0.45, e * 0.22] });
}
// a back, along points.  o: {n, up: which way its spines go, d: what is between, f: (i) -> its finish, k: (t) -> how big}
export function spine(K, pts, s, f, o = {}) {
  const all = walk(pts, 1)[2], n = o.n || Math.max(2, Math.round(all / (s * 1.25))), h = all / n;
  for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, [p, j] = walk(pts, t), a = pts[j - 1], b = pts[j], k = s * (o.k ? o.k(t) : 1); seat(K, p, [b[0] - a[0], b[1] - a[1], b[2] - a[2]], o.up || [0, 0, 1], () => vertebra(K, k, h, o.f ? o.f(i) : f, o.d, o)); }
}
// ribs off a back that stands up: from y0 down to y1, w and d half as wide and deep as they are, open in front by `gap` of a turn.  o: {n, r, k: (t) -> size, drop,
// back: [x, z] where the back is, side: only one of them, miss: (i, s) -> gone}
export function ribs(K, y0, y1, w, d, f, o = {}) {
  const n = o.n || 5, r = o.r || 0.3, gap = o.gap ?? 0.12, drop = o.drop ?? 1.2, [bx, bz] = o.back || [0, 0];
  for (let i = 0; i < n; i++) for (const s of o.side ? [o.side] : [-1, 1]) {
    if (o.miss && o.miss(i, s)) continue; const t = n > 1 ? i / (n - 1) : 0.5, y = lerp(y0, y1, t), k = o.k ? o.k(t) : 0.78 + 0.26 * Math.sin(Math.PI * (0.2 + t * 0.72)), P = [], m = o.m || 6;
    for (let j = 0; j <= m; j++) { const a = (j / m) * Math.PI * (1 - gap); P.push([bx + s * Math.sin(a) * w * k, y + Math.sin(a) * 0.3 - drop * (1 - Math.cos(a)) / 2, bz + d * k * (Math.cos(a) - 1)]); }
    K.tube(P, (q) => r * (1.12 - 0.42 * q), typeof f === 'function' ? f(i, s) : f, { planes: 4, flat: [1, 1.5] });
  }
}
// ribs round something that lies along z: hoops from the back over it down to where they stop
export function hoops(K, z0, z1, rx, ry, y, f, o = {}) {
  const n = o.n || 6, r = o.r || 0.28, gap = o.gap ?? 0.16;
  for (let i = 0; i < n; i++) for (const s of [-1, 1]) {
    if (o.miss && o.miss(i, s)) continue; const t = n > 1 ? i / (n - 1) : 0.5, k = o.k ? o.k(t) : 1, z = lerp(z0, z1, t), P = [], m = 6;
    for (let j = 0; j <= m; j++) { const a = (j / m) * Math.PI * (1 - gap); P.push([s * Math.sin(a) * rx * k, y + Math.cos(a) * ry * k, z + (o.rake || 0) * (1 - Math.cos(a)) / 2]); }
    K.tube(P, (q) => r * (1.1 - 0.4 * q), typeof f === 'function' ? f(i, s) : f, { planes: 4, flat: [1.5, 1], up: [0, 0, 1] });
  }
}

// ------------------------------------------------------------------------------------------------- what was on somebody
// a hand, from the wrist down, its palm toward +z.  side: 1 a right one; c: how far closed, 0 flat .. 1 a fist (or one for each finger, the thumb last);
// o: {sp: how far spread, j: its joints, len, miss: [which are gone], cup: a sucker in the palm, bare: no skin on it, F: the kit its
// fingers go in, if they are to close (its joint at the knuckles)}
export function hand(K, Q, side, s, f, c = 0.3, o = {}) {
  const j = o.j || Q.dull, sp = o.sp ?? 0.08, L = [0.9, 1.06, 1, 0.8], C = (i) => (Array.isArray(c) ? c[i] : c), len = o.len || 1, g = o.bare ? Q.steel : f, T = o.F || K, dy = o.F ? 1.4 * s : 0;
  K.lathe([[0.3 * s, 0.4 * s], [-0.18 * s, 0.46 * s]], j, { sides: 6, cap: true });
  if (o.bare) { for (let i = 0; i < 4; i++) K.rod([(i - 1.5) * 0.22 * s, -0.1 * s, 0], [(i - 1.5) * 0.42 * s, -1.5 * s, 0], 0.13 * s, g); K.box(0, -0.42 * s, 0, 1.0 * s, 0.4 * s, 0.4 * s, j, { ch: 0 }); }
  else { K.box(0, -0.82 * s, 0, 1.62 * s, 1.4 * s, 0.6 * s, f, { ch: 0.15 * s, b: [1.04, 0.94], t: [0.72, 1] }); K.box(0, -0.6 * s, -0.31 * s, 0.86 * s, 0.7 * s, 0.1 * s, j, { ch: 0 }); }
  if (o.cup) { K.push(0, -0.85 * s, 0.36 * s, Math.PI / 2, 0, 0); K.lathe([[0.34 * s, 0.78 * s], [0.1 * s, 0.56 * s], [-0.05 * s, 0.3 * s]], Q.rub, { sides: 8 }); K.pop(); }
  for (let i = 0; i < 4; i++) {
    if (o.miss && o.miss.includes(i)) { T.rod([(i - 1.5) * 0.42 * s, dy - 1.4 * s, 0], [(i - 1.5) * 0.42 * s, dy - 1.75 * s, 0], 0.1 * s, Q.steel); continue; }
    const ci = C(i), a = (i - 1.5) * sp; let p = [(i - 1.5) * 0.42 * s, dy - 1.48 * s, 0], g2 = 0;
    for (let k = 0; k < 3; k++) {
      g2 += ci * (k ? 1.3 : 0.9); const l = [0.7, 0.52, 0.42][k] * L[i] * s * len, e = [p[0] + Math.sin(a) * Math.cos(g2) * l, p[1] - Math.cos(g2) * Math.cos(a) * l, p[2] + Math.sin(g2) * l];
      along(T, p, e, (d) => { T.box(0, d * 0.54, 0, (0.38 - k * 0.04) * s, d * 0.82, (0.42 - k * 0.05) * s, g, { ch: 0 }); T.box(0, d * 0.04, 0, 0.27 * s, d * 0.24, 0.3 * s, j, { ch: 0 }); }); p = e;
    }
  }
  if (!(o.miss && o.miss.includes(4))) {
    const ct = C(4), x = -side, th = o.th ?? 0.85; let p = [x * 0.72 * s, -0.55 * s, 0.04 * s], b = th;
    for (let k = 0; k < 2; k++) { const l = [0.72, 0.52][k] * s * len, e = [p[0] + x * Math.sin(b) * Math.cos(ct * 0.9) * l, p[1] - Math.cos(b) * l, p[2] + Math.sin(ct * (0.7 + k * 0.7)) * l]; along(K, p, e, (d) => { K.box(0, d * 0.54, 0, 0.42 * s, d * 0.86, 0.44 * s, g, { ch: 0 }); K.box(0, 0.02 * s, 0, 0.32 * s, d * 0.22, 0.34 * s, j, { ch: 0 }); }); p = e; b *= 0.5; }
  }
}
// a length of arm or leg in its shell, from a down to b: which: 'upper' | 'fore' | 'thigh' | 'shin'.  o: {ball: a ball at a, cut: sawn off at b (1), at a (-1), both (2), hole: S.hole's, band}
const LIMB = { upper: [[0, 0.6], [0.05, 0.94], [0.2, 1.04], [0.52, 0.9], [0.82, 0.8], [0.95, 0.7], [1, 0.5]], fore: [[0, 0.62], [0.07, 0.94], [0.24, 1.08], [0.6, 0.82], [0.9, 0.6], [1, 0.46]], thigh: [[0, 0.7], [0.05, 1.12], [0.2, 1.3], [0.55, 1.08], [0.86, 0.86], [1, 0.6]], shin: [[0, 0.66], [0.09, 0.9], [0.3, 1.12], [0.6, 0.86], [0.9, 0.58], [1, 0.46]] };
export function limb(K, Q, which, a, b, r, f, o = {}) {
  along(K, b, a, (l) => {
    K.lathe(LIMB[which].map(([t, k]) => [l * (1 - t), r * k]), f, { seg: 8, cap: true, hole: o.hole }); if (o.ball) K.ball(0, l + r * 0.12, 0, r * 0.84, o.ball, { seg: 8, n: 4 });
    if (o.band) for (const t of [0.14, 0.8]) { const y = l * (1 - t), k = which === 'thigh' && t < 0.5 ? 1.3 : which === 'fore' && t > 0.5 ? 0.76 : 1.08; K.lathe([[y + r * 0.16, r * k], [y - r * 0.16, r * k]], o.band, { seg: 8, cap: true }); }
    if (o.cut) for (const e of o.cut === 2 ? [1, -1] : [o.cut]) { const y = e > 0 ? 0 : l, d = e > 0 ? -1 : 1; K.lathe(d > 0 ? [[y + r * 0.16, r * 0.62], [y - r * 0.1, r * 0.74]] : [[y + r * 0.1, r * 0.74], [y - r * 0.16, r * 0.62]], Q.gum, { sides: 6, cap: true }); K.rod([0, y, 0], [0, y + d * r * 0.55, 0], r * 0.3, Q.steel); for (let i = 0; i < 3; i++) { const g = i * 2.1 + r; K.tube([[Math.sin(g) * r * 0.36, y, Math.cos(g) * r * 0.36], [Math.sin(g) * r * 0.5, y + d * r * 0.5, Math.cos(g) * r * 0.5], [Math.sin(g) * r * 0.9, y + d * r * (0.8 + i * 0.3), Math.cos(g) * r * 0.8]], r * 0.09, [Q.raw, Q.copper, Q.dk][i], { seg: 4 }); } }
  });
}
// a face, used as a plate: 3.2 across, 4.3 down, looking along -z.  o: {eye: 'hole' | 'shut' | 'sewn' | 'coin' | a finish; mouth: 'shut' | 'open' | 'slot' | 'sewn' | 'none'; lip, r, nail: it is
// screwed on through the brow and the chin}
export function mask(K, Q, x, y, z, s, f, o = {}) {
  const dk = Q.hole, e = o.eye || 'hole', m = o.mouth || 'shut', lip = o.lip || dim(f, -0.5);
  K.push(x, y, z, ...(o.r || [0, 0, 0]), s);
  K.box(0, 0.5, 0, 3.2, 3.2, 0.7, f, { ch: 0.6, b: [0.98, 1] }); K.box(0, -1.45, 0.02, 3.1, 1.5, 0.66, f, { ch: 0.4, b: [0.5, 0.9] });
  K.box(0, 1.02, -0.4, 2.5, 0.34, 0.3, f, { ch: 0 }); K.box(0, -0.06, -0.54, 0.52, 1.24, 0.5, f, { ch: 0, t: [0.5, 0.36], tz: 0.12 }); for (const k of [-1, 1]) K.box(k * 0.98, -0.42, -0.36, 0.8, 0.56, 0.24, f, { ch: 0 });
  for (const k of [-1, 1]) {
    if (e === 'shut') { K.box(k * 0.76, 0.46, -0.38, 0.96, 0.52, 0.16, f, { ch: 0.06 }); K.box(k * 0.76, 0.24, -0.46, 0.96, 0.1, 0.06, dk, { ch: 0 }); }
    else { K.box(k * 0.76, 0.42, -0.36, 1.0, 0.62, 0.08, typeof e === 'object' ? e : dk, { ch: 0 }); if (e === 'sewn') for (let i = 0; i < 3; i++) K.box(k * 0.76 + (i - 1) * 0.32, 0.42, -0.42, 0.08, 0.86, 0.06, Q.steel, { ch: 0, r: [0, 0, 0.12 * (i - 1)] }); else if (e === 'coin') K.disc(k * 0.76, 0.42, -0.46, 0.5, Q.gold, { n: 8, th: 0.12 }); }
  }
  if (m === 'open') { K.box(0, -1.24, -0.36, 1.0, 0.9, 0.08, dk, { ch: 0 }); for (let i = 0; i < 5; i++) K.box((i - 2) * 0.18, -0.92, -0.42, 0.14, 0.2, 0.06, Q.tooth, { ch: 0 }); } else if (m === 'slot') { K.box(0, -1.2, -0.4, 1.7, 0.6, 0.12, Q.gold, { ch: 0 }); K.box(0, -1.2, -0.48, 1.4, 0.22, 0.04, dk, { ch: 0 }); }
  else if (m !== 'none') { K.box(0, -1.14, -0.4, 1.06, 0.3, 0.14, lip, { ch: 0.05 }); K.box(0, -1.16, -0.48, 1.06, 0.07, 0.02, dk, { ch: 0 }); if (m === 'sewn') for (let i = 0; i < 4; i++) K.box((i - 1.5) * 0.28, -1.14, -0.5, 0.07, 0.62, 0.05, Q.steel, { ch: 0, r: [0, 0, 0.2 * (i % 2 ? 1 : -1)] }); }
  if (o.nail !== false) for (const [a, b] of [[-1.18, 1.72], [1.18, 1.72], [0, -1.86]]) K.disc(a, b, -0.4, 0.2, Q.steel, { n: 6, th: 0.14 });
  K.pop();
}
// teeth round an arc of R: up 1 they stand, -1 they hang.  o: {n, a: half the arc, s: how big, k: how long, gap: (i) -> gone, gold: (i) -> gold, Rz, r, bar: what they are set in}
export function denture(K, Q, x, y, z, R, up, o = {}) {
  const n = o.n || 9, a = o.a || 1.1, s = o.s || 0.6, Rz = o.Rz ?? R, P = []; K.push(x, y, z, ...(o.r || [0, 0, 0]));
  for (let i = 0; i <= 6; i++) { const g = lerp(-a, a, i / 6); P.push([Math.sin(g) * R, 0, -Math.cos(g) * Rz]); } K.tube(P, s * 0.5, o.bar || Q.gum, { planes: 4, up: [0, 1, 0] });
  for (let i = 0; i < n; i++) { if (o.gap && o.gap(i)) continue; const g = lerp(-a, a, (i + 0.5) / n), h = s * (o.k || 1) * (0.92 + 0.3 * Math.abs(Math.sin(i * 2.4 + R))), w = Math.min(s * 0.86, 2 * a * R / n * 0.86); K.box(Math.sin(g) * R, up * (h * 0.5 + s * 0.1), -Math.cos(g) * Rz, w, h, s * 0.46, o.gold && o.gold(i) ? Q.gold : Q.tooth, { ch: 0, r: [0, -g, 0], ...(up > 0 ? { t: [0.8, 0.6] } : { b: [0.8, 0.6] }) }); }
  K.pop();
}
// an eye, looking along -z, in a ring or bare
export function eye(K, Q, x, y, z, r, iris, o = {}) {
  K.push(x, y, z, ...(o.r || [0, 0, 0])); K.ball(0, 0, 0, r, Q.eyew, { seg: 8, n: 5 }); K.disc(0, 0, -r * 0.94, r * 0.54, iris, { n: 8, th: r * 0.1 }); K.disc(0, 0, -r * 1.0, r * 0.27, Q.hole, { n: 6, th: r * 0.08 }); K.box(-r * 0.2, r * 0.22, -r * 1.05, r * 0.18, r * 0.18, r * 0.04, Q.white, { ch: 0 });
  if (o.ring) { K.push(0, 0, 0, Math.PI / 2, 0, 0); K.ring(0, -r * 0.24, 0, r * 1.04, r * 0.2, o.ring); K.pop(); } if (o.nerve) K.tube([[0, 0, r * 0.8], [r * 0.2, -r * 0.3, r * 1.8], [0, -r * 0.2, r * 3]], r * 0.22, Q.raw, { seg: 4 }); K.pop();
}
// hair, hanging from a line a..b: locks, each a few boxes long
export function tress(K, a, b, n, len, f, o = {}) { for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, p = mid(a, b, t), l = len * (0.76 + 0.44 * Math.abs(Math.sin(i * 2.7 + len))), w = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / n, d = o.lean || [0, -1, 0], x = Math.sin(i * 1.9) * (o.wild ?? 0.3); K.chain([p, [p[0] + d[0] * l * 0.45 + x, p[1] + d[1] * l * 0.5, p[2] + d[2] * l * 0.45], [p[0] + d[0] * l + x * 0.4, p[1] + d[1] * l, p[2] + d[2] * l]], (u) => [w * (1.12 - u * 0.4), o.th || 0.34], f, { n: o.n || 3, up: o.up }); } }

// ------------------------------------------------------------------------------------------------- what was made for something
// a ram from a to b: its sleeve as far as t of the way
export function ram(K, Q, a, b, r, t = 0.56, o = {}) {
  const m = mid(a, b, t); K.rod(a, m, r, o.f || Q.iron); K.rod(m, b, r * 0.56, o.rod || Q.steel);
  along(K, a, m, (l) => { K.lathe([[l + r * 0.24, r * 1.2], [l - r * 0.34, r * 1.2]], o.cap || Q.dull, { sides: 6, cap: true }); if (o.port !== false) K.box(r * 1.0, l * 0.86, 0, r * 0.7, r * 0.7, r * 0.7, Q.copper, { ch: 0 }); });
}
export function hose(K, Q, pts, r, f, o = {}) { K.tube(pts, r, f || Q.hose, { seg: o.seg || 5, planes: o.planes }); for (const [i, j] of [[0, 1], [pts.length - 1, pts.length - 2]]) { const a = pts[i], b = pts[j], l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1, k = Math.min(0.4, r * 0.9 / l); K.rod(a, mid(a, b, k), r * 1.34, o.cap || Q.dull); } }
// a bundle of n wires along points, each a little out from the rest
export function loom(K, Q, pts, n, r, o = {}) { const F = [Q.raw, Q.dk, Q.copper, Q.dk, Q.gut2, Q.tape]; for (let i = 0; i < n; i++) { const g = i * 2.4, w = r * (0.9 + n * 0.26); K.tube(pts.map((p, j) => { const e = j && j < pts.length - 1 ? 1 : 0.4; return [p[0] + Math.sin(g + j * 0.5) * w * e, p[1] + Math.sin(g * 1.7 + j) * w * 0.5 * e, p[2] + Math.cos(g + j * 0.5) * w * e]; }), r, F[(i + (o.i || 0)) % 6], { seg: 4 }); } }
// a toothed wheel about y
export function gear(K, R, w, n, f, o = {}) { K.lathe([[w / 2, R * 0.86], [-w / 2, R * 0.86]], f, { sides: 10, cap: o.face || f }); for (let i = 0; i < n; i++) { const a = i / n * TAU; K.box(Math.sin(a) * R * 0.94, 0, Math.cos(a) * R * 0.94, R * 0.26, w * 0.96, R * 0.22, f, { ch: 0, r: [0, a, 0] }); } K.lathe([[w * 0.8, R * 0.24], [-w * 0.8, R * 0.24]], o.hub || f, { sides: 6, cap: true }); }
// about x, instead of y
export const sideways = (K, x, y, z, fn) => { K.push(x, y, z, 0, 0, Math.PI / 2); fn(); K.pop(); };
// a round blade about y, its teeth raked the way it goes
export function saw(K, R, n, f, o = {}) { K.lathe([[0.1, R * 0.9], [-0.1, R * 0.9]], f, { sides: 12, cap: true }); for (let i = 0; i < n; i++) { const a = i / n * TAU; K.box(Math.sin(a) * R * 0.95, 0, Math.cos(a) * R * 0.95, R * 0.16, 0.16, R * 0.2, f, { ch: 0, r: [0, a + 0.6, 0] }); } K.lathe([[0.3, R * 0.26], [-0.3, R * 0.26]], o.hub || f, { sides: 6, cap: true }); }
// a hook on its eye, hanging: the eye at the origin, its point toward -z
export function hook(K, s, f) { K.tube([[0, 0, 0], [0, -1.1 * s, 0], [0, -1.8 * s, 0.34 * s], [0, -2.5 * s, 0.1 * s], [0, -2.6 * s, -0.55 * s], [0, -2.0 * s, -0.95 * s]], (t) => (0.2 - 0.12 * Math.max(0, t - 0.6) * 2.2) * s, f, { seg: 4 }); K.ring(0, 0.2 * s, 0, 0.32 * s, 0.1 * s, f, { r: [Math.PI / 2, 0, 0] }); }
// a chain from a to b, each link a flat box with the hole drawn in it
export function links(K, Q, a, b, s, f) { along(K, a, b, (l) => { const n = Math.max(1, Math.round(l / (s * 1.35))), h = l / n; for (let i = 0; i < n; i++) { K.push(0, (i + 0.5) * h, 0, 0, i % 2 ? Math.PI / 2 : 0, 0); K.box(0, 0, 0, s * 0.9, h * 1.26, s * 0.3, f, { ch: 0 }); K.box(0, 0, 0, s * 0.34, h * 0.7, s * 0.34, Q.hole, { ch: 0 }); K.pop(); } }); }
// a cut that has been closed: staples across a line
export function staples(K, pts, n, s, f, o = {}) { for (let i = 0; i < n; i++) { const [p, j] = walk(pts, (i + 0.5) / n), a = pts[j - 1], b = pts[j]; seat(K, p, [b[0] - a[0], b[1] - a[1], b[2] - a[2]], o.out || [0, 0, -1], () => { K.box(0, 0, 0.06, s, s * 0.2, 0.12, f, { ch: 0 }); }); } if (o.seam) K.chain(pts, [s * 0.16, 0.08], o.seam, { n: pts.length * 2, up: o.out }); }
// a tag on a wire, with a number stamped in it (looking along -z)
export function tag(K, Q, x, y, z, s, text, o = {}) { K.push(x, y, z, ...(o.r || [0, 0, 0])); K.rod([0, 1.1 * s, 0], [0, 0.5 * s, 0], 0.05 * s, Q.steel); K.box(0, 0, 0, 1.5 * s, 1.1 * s, 0.1 * s, o.f || Q.tape, { ch: 0 }); K.text(String(text), 0, 0, -0.07 * s, 0.11 * s, Q.hole); K.pop(); }
// a fire, in three tongues about its middle
export function flame(K, x, y, z, s, a, b) { K.lathe([[2.4 * s, 0.03], [1.3 * s, 0.42 * s], [0.4 * s, 0.6 * s], [0, 0.3 * s]].map((r) => [y + r[0], r[1], r[1], x, z]), a, { sides: 6 }); K.lathe([[1.4 * s, 0.03], [0.7 * s, 0.3 * s], [0.1 * s, 0.26 * s]].map((r) => [y + r[0], r[1] * 1.04, r[1] * 1.04, x, z]), b, { sides: 6 }); for (const e of [-1, 1]) K.lathe([[1.6 * s, 0.03], [0.7 * s, 0.26 * s], [0, 0.2 * s]].map((r) => [y + r[0], r[1], r[1], x + e * 0.42 * s, z + e * 0.2 * s]), a, { sides: 4 }); }
// a wheel about x, of iron: a tyre, a rim, n spokes
export function wheel(K, Q, R, w, o = {}) {
  sideways(K, 0, 0, 0, () => { K.ring(0, 0, 0, R - w * 0.3, w * 0.42, o.tyre || Q.rub, { flat: [1.15, 0.8] }); K.ring(0, 0, 0, R - w * 0.85, w * 0.22, o.rim || Q.dull); const n = o.n || 8; for (let i = 0; i < n; i++) { const a = i / n * TAU; K.rod([0, 0, 0], [Math.sin(a) * (R - w * 0.8), 0, Math.cos(a) * (R - w * 0.8)], o.sr || 0.16, o.spoke || o.rim || Q.dull); } K.lathe([[w * 0.7, R * 0.14 + 0.16], [-w * 0.7, R * 0.14 + 0.16]], o.hub || Q.iron, { seg: 8, cap: true }); });
}
// the frame and works inside a body whose plates have gone
export function guts(S, K, Q, x, y, z, w, h, d) { if (!S.open) return; K.box(x, y, z, w, h, d, Q.iron, { ch: 0.14, f: { front: VENT(Q.iron, 5, 0.6), back: VENT(Q.iron, 5, 0.6) } }); K.box(x, y + h * 0.1, z, w * 0.6, h * 0.7, d * 1.04, Q.dull, { ch: 0 }); K.wires(x + w * 0.4, y, z - d * 0.4, S.q <= 2 ? 5 : 3, 2.0); }

// ================================================================================================= what moves
export class Rig {
  constructor(S) { this.S = S; this.list = []; }
  // a joint of its own, hung on 'hips' | 'root' | 'chest' or another of them; gives its kit
  j(name, on = 'hips', x = 0, y = 0, z = 0) { this.list.push({ j: name, on, at: [x, y, z] }); return this.S.J(name); }
  // n drawings of the same thing, each a little further on (fn(K, 0..1)): one of them is shown at a time - see run()
  flip(name, n, on, x, y, z, fn) { for (let i = 0; i < n; i++) fn(this.j(name + i, on, x, y, z), i / n); this[name] = n; return n; }
}
export const run = (J, name, n, u) => { const k = Math.floor((((u % 1) + 1) % 1) * n) % n; for (let i = 0; i < n; i++) J[name + i].visible = i === k; };
export const spinTo = (o, ax, v) => { o.rotation[ax] = v % TAU; };
export const ease = (o, ax, v, k = 0.2) => { o.rotation[ax] = lerp(o.rotation[ax], v, k); };

// a place on the ground (x, y, z of the root), seen from the hips as they are just now: they sink, lean and lurch, the ground does not
const _i = new THREE.Matrix4();
export function floor(J) { const h = J.hips; h.updateMatrix(); const e = _i.copy(h.matrix).invert().elements.slice(); return (x, y, z) => [e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]]; }

// where a foot is in its round: [how far behind its place it is, how high].  C: the ground covered in one round of all the legs; off: where in the
// round this one is; duty: for how much of it it is down
export function tread(gone, C, off, duty, lift, k) {
  const u = (((gone / C + off) % 1) + 1) % 1, s = duty * C;
  if (u < duty) return [(-s / 2 + u * C) * k, 0, 1];
  const w = (u - duty) / (1 - duty);
  return [(s / 2 - smooth(w) * s) * k, Math.sin(Math.PI * w) * lift * k, 0];
}

// A leg: joints n + 'a' (at the hip), 'b' (the knee), 'c' (the ankle) and, with a third bone (o.M, how far it leans: o.lean), 'd' (the toes).
//   o.out   1 the knee goes up and out, -1 back;   o.az   which way out is (none: away from its hip)
//   .ram(d1, z1, d2, z2, x, r)   one across the knee: from d1 down the first bone to d2 down the second, z1 and z2 off their middles
export class Leg {
  constructor(R, n, on, h, A, B, o = {}) { this.n = n; this.h = h; this.A = A; this.B = B; this.o = o; this.R = R; this.r = []; this.a = R.j(n + 'a', on, ...h); this.b = R.j(n + 'b', n + 'a', 0, -A, 0); this.c = R.j(n + 'c', n + 'b', 0, -B, 0); if (o.M) this.d = R.j(n + 'd', n + 'c', 0, -o.M, 0); }
  ram(Q, d1, z1, d2, z2, x = 0, r = 0.4) { const i = this.r.length, L = this.reach(d1, z1, d2, z2), s = this.R.j(this.n + 's' + i, this.n + 'a', x, -d1, z1), t = this.R.j(this.n + 't' + i, this.n + 'b', x, -d2, z2); s.rod([0, 0, 0], [0, -L * 0.56, 0], r, Q.iron); s.lathe([[-L * 0.56 + r * 0.6, r * 1.2], [-L * 0.56, r * 1.2]], Q.dull, { sides: 6, cap: true }); s.ball(0, 0, 0, r * 1.1, Q.steel, { seg: 6, n: 3 }); t.rod([0, 0, 0], [0, -L * 0.72, 0], r * 0.55, Q.steel); t.ball(0, 0, 0, r * 0.9, Q.dull, { seg: 6, n: 3 }); this.r.push([d1, z1, d2, z2]); return this; }
  // (as long as it is with the knee at a right angle)
  reach(d1, z1, d2, z2) { const z = -d2 - z1, y = -this.A + d1 - z2; return Math.hypot(y, z) || 1; }
  set(J, p, o = {}) {
    const { A, B, n, h } = this, q = this.o, out = o.out ?? q.out ?? 1, lean = q.M ? (o.lean ?? q.lean ?? 0.5) : 0; let [x, y, z] = p; const w = q.az ?? Math.atan2(-(x - h[0]), -(z - h[2]));
    if (q.M) { y += Math.cos(lean) * q.M; x += Math.sin(w) * Math.sin(lean) * q.M; z += Math.cos(w) * Math.sin(lean) * q.M; }
    const dx = x - h[0], dz = z - h[2], dn = h[1] - y, r = -(Math.sin(w) * dx + Math.cos(w) * dz), side = Math.cos(w) * dx - Math.sin(w) * dz;
    // (a foot out of the leg's own plane: the whole leg swings over to it)
    const roll = Math.atan2(side, dn), dn2 = Math.hypot(dn, side) * Math.sign(dn || 1), D = clamp(Math.hypot(r, dn2), Math.abs(A - B) + 0.05, A + B - 0.02), f = Math.atan2(r, dn2), a = Math.acos(clamp((A * A + D * D - B * B) / (2 * A * D), -1, 1)), g = Math.acos(clamp((A * A + B * B - D * D) / (2 * A * B), -1, 1)), th = f + out * a, sh = -out * (Math.PI - g);
    const P = J[n + 'a'], K = J[n + 'b'], c = J[n + 'c'], d = J[n + 'd']; if (P.rotation.order !== 'YZX') P.rotation.order = 'YZX'; P.rotation.set(th, w, roll); K.rotation.set(sh, 0, 0); c.rotation.set(-(th + sh) + lean + (o.tip || 0), 0, -roll); if (d) d.rotation.set(-lean + (o.toe || 0), 0, 0);
    for (let i = 0; i < this.r.length; i++) { const [d1, z1, d2, z2] = this.r[i], s1 = Math.sin(sh), c1 = Math.cos(sh), yy = -A - d2 * c1 - z2 * s1 + d1, zz = -d2 * s1 + z2 * c1 - z1, al = Math.atan2(-zz, -yy); J[n + 's' + i].rotation.x = al; J[n + 't' + i].rotation.x = al + Math.PI - sh; }
  }
}

// a weight on a thread, by name: it is left behind when the whole sets off, comes round after a turn, and hangs plumb whatever it is hung from.
// len: how long; o: {d: how soon it settles, tx, tz: how its hook is leaning, k: how much it cares, lim, wind}; -> [x, z], and sets J[key] if there is one
export function sway(J, key, z, len, o = {}) {
  const L = J._sw || (J._sw = {}), s = L[key] || (L[key] = { x: 0, z: 0, vx: 0, vz: 0, p: Object.keys(L).length * 1.7 }), g = 174 / Math.max(2, len), d = o.d ?? 1.4, k = o.k ?? 1, lim = o.lim ?? 1.1, dt = Math.min(z.dt, 0.05), n = Math.max(1, Math.ceil(dt / 0.016)), h = dt / n;
  const ax = (-z.af - z.jolt[1] * 900) / Math.max(3, len) * k, az = (z.v * z.yv + z.jolt[0] * 900) / Math.max(3, len) * k, tx = -(o.tx || 0), tz = -(o.tz || 0), w = (o.wind ?? 0.012) * g;
  for (let i = 0; i < n; i++) { s.vx += (-g * Math.sin(s.x - tx) - d * s.vx + ax + Math.sin(z.t * 1.1 + s.p) * w) * h; s.vz += (-g * Math.sin(s.z - tz) - d * s.vz + az + Math.sin(z.t * 0.8 + s.p * 2.3) * w) * h; s.x = clamp(s.x + s.vx * h, -lim, lim); s.z = clamp(s.z + s.vz * h, -lim, lim); }
  const j = J[key]; if (j && !o.dry) j.rotation.set(s.x, o.y || 0, s.z); return s;
}
export const kickSway = (J, key, x, z) => { const s = J._sw && J._sw[key]; if (s) { s.vx += x; s.vz += z; } };

// something that used to be able to: still, still, and then not (0, mostly; -1..1 for a moment)
export function twitch(t, i, every = 3) { const u = t / every + i * 0.618, k = Math.floor(u), f = u - k, h = Math.abs(Math.sin(k * 91.7 + i * 47.3) * 43758.5) % 1; return h < 0.45 || f > 0.12 ? 0 : Math.sin(f / 0.12 * Math.PI) * (h > 0.72 ? 1 : -1) * (0.4 + h * 0.6); }
export const wave = (t, i, r = 1) => Math.sin(t * r + i * 1.7) * 0.6 + Math.sin(t * r * 1.73 + i * 4.1) * 0.4;

// How the whole of it stands: sunk when it is dark or running low, down on its haunches if it is frightened, up at whoever has angered it, out of
// true for a moment when it is struck; and never quite still.  o: {sink: how far down it can go, x, y, z, p, w, r: what the gait does with it, cower, rise, lean}
export function stance(J, z, o = {}) {
  const off = 1 - z.on, s = o.sink ?? 3, br = Math.sin(z.t * (1.3 + z.fear * 5)) * (o.br ?? 0.14) * z.on, sh = z.fear > 0.3 ? Math.sin(z.t * 41) * 0.09 * z.fear * z.on : 0;
  J.hips.position.set((o.x || 0) + sh, (o.y || 0) + br - off * s - z.low * s * 0.3 * z.on - z.fear * s * (o.cower ?? 0.34) + z.anger * (o.rise ?? 0.5), o.z || 0);
  J.hips.rotation.set((o.p || 0) + z.jolt[1] - clamp(z.af * 0.00035, -0.14, 0.14) * (o.lean ?? 1) + z.fear * 0.05 - off * (o.nose ?? 0.05), o.w || 0, (o.r || 0) + z.jolt[0] + clamp(z.v * z.yv * 0.0011, -0.2, 0.2) * (o.lean ?? 1) + off * (o.list ?? 0.04));
}
// a belt of n flat things that goes round two wheels: fn(where: [y, z], which way it lies), for each, u of a pitch further on
export function belt(z0, z1, y, r, n, u, fn) { const l = Math.abs(z1 - z0), c = Math.PI * r, all = 2 * l + 2 * c; for (let i = 0; i < n; i++) { let d = ((i + u) / n) * all; if (d < l) { fn(y + r, z0 + d, 0); continue; } d -= l; if (d < c) { const a = d / r; fn(y + Math.cos(a) * r, z1 + Math.sin(a) * r, a); continue; } d -= c; if (d < l) { fn(y - r, z1 - d, Math.PI); continue; } d -= l; const a = Math.PI + d / r; fn(y + Math.cos(a) * r, z0 + Math.sin(a) * r, a); } return all / n; }
// one that is standing about, for whoever wants a picture of it (model.js: loose)
export const STILL = { dt: 0.03, t: 1.3, v: 0, gone: 3, k: 0, on: 1, work: 0, act: 'idle', at: 0, turn: 0, yv: 0, af: 0, climb: 0, talk: 0, fear: 0, anger: 0, grief: 0, low: 0, ch: 1, glitch: 0, rattle: 0, jolt: [0, 0], lx: 0, ly: 0, sp: {} };
export { clamp, lerp, smooth, TAU, KIND, PAT, fin, shadeHex };

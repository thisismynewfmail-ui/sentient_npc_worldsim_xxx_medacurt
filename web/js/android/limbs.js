// Arms and legs, for every design of every class (designs.js), each whole in itself: its shoulder ball, its shell and what is
// in it, its hand; its hip, its knee, its shoe.  All are drawn hanging from their socket, in the frame of the joint they turn
// on: `upper` (the shoulder at the origin), `fore` (the elbow), `hand` (the wrist), `fingers` (the knuckles); `thigh`, `shin`
// (the knee) and `foot` (the sole, where the floor is).
//
// The palm faces the body and the thumb goes in front; fingers close toward the palm, about z.
import { Shop, KIND, PAT, fin, shadeHex, mixHex, TAU } from './shop.js';
import { nanArm, nanLeg } from './nandroid.js';

const REACH = { fembot: [5.0, 4.75], basic: [4.9, 4.7], labor: [6.2, 5.9], tracked: [4.6, 4.6] };
const STRIDE = { fembot: [7.2, 7.4], basic: [6.5, 7.0], labor: [7.9, 8.4], tracked: [6.0, 6.0] };
const POLY = { k: KIND.poly, gloss: 0.4 };

const scale = (rings, k) => rings.map((r) => [r[0], r[1] * k, (r[2] ?? r[1]) * k, r[3] || 0, r[4] || 0, r[5] || 0]);
const stretch = (rings, k) => rings.map((r) => [r[0] * k, ...r.slice(1)]);

// ================================================================================================= hands
// one finger or a thumb: jointed, from its knuckle down
function digit(K, x, y, z, len, r, f, o = {}) {
  const n = o.n || 2, seg = o.seg || 6;
  K.push(x, y, z, o.rx || 0, o.ry || 0, o.rz || 0);
  let at = 0;
  for (let i = 0; i < n; i++) {
    const l = len * (n === 3 ? [0.42, 0.32, 0.26][i] : [0.56, 0.44][i]), a = r * (1 - i * 0.14), b = r * (1 - (i + 1) * 0.16);
    K.push(0, at, 0, 0, 0, (o.bend || 0) * i);
    if (o.square) K.box(0, -l / 2, 0, a * 2, l * 0.92, a * 2, f, { ch: a * 0.35, b: [b / a, b / a] });
    else K.lathe([[0.02, a * 0.55], [-l * 0.12, a], [-l * 0.8, b * 1.02], [-l * 0.96, b * 0.7], [-l, i === n - 1 ? 0.02 : b * 0.4]], f, { seg });
    if (i === n - 1 && o.nail) K.ball(o.nail[1] * a * 0.72, -l * 0.7, 0, [a * 0.4, l * 0.2, a * 0.62], o.nail[0], { seg: 5, n: 3 });
    K.pop(); at -= l;
  }
  K.pop();
}

// a hand of five: s its size, f its finish; in S.J('hand') and S.J('fingers'); returns [length, the knuckles' height]
function five(S, s, f, o = {}) {
  const K = S.J('hand'), F = S.J('fingers'), d = S.side || 1, k = 0.78 * s, r = (o.r || 0.15) * s, sq = o.square;
  if (sq) K.box(0, -k * 0.55, 0, 0.62 * s, k * 0.95, 1.16 * s, f, { ch: 0.12 * s });
  else K.lathe([[0.04, 0.2 * s, 0.24 * s], [-k * 0.24, 0.27 * s, 0.4 * s], [-k * 0.7, 0.27 * s, 0.56 * s], [-k * 0.98, 0.21 * s, 0.52 * s], [-k * 1.06, 0.1 * s, 0.42 * s]], f, { seg: 10, sq: 0.25 });
  const L = [1.12, 1.26, 1.16, 0.9], Z = [-0.4, -0.13, 0.13, 0.38], lost = S.q <= 1 ? 2 : S.q === 2 ? 3 : -1, bend = -d * 0.1;
  for (let i = 0; i < 4; i++) {
    if (i === lost || (S.q <= 1 && i === 0)) { F.rod([0, 0, Z[i] * s], [0, -0.35 * s, Z[i] * s], r * 0.5, S.f.bare, { seg: 5 }); continue; }
    digit(F, 0, 0.06 * s, Z[i] * s, L[i] * s * (o.len || 1), r * (i === 3 ? 0.86 : 1), f, { n: o.n || 3, bend, square: sq, nail: o.nail ? [o.nail, d] : null, rx: (i - 1.5) * -0.045 });
  }
  if (o.web && S.q > 2) for (let i = 0; i < 3; i++) F.quad([0, 0, Z[i] * s], [0, 0, Z[i + 1] * s], [0, -0.75 * s, Z[i + 1] * s], [0, -0.75 * s, Z[i] * s], o.web);
  if (S.q > 0 || S.g.hand[1]) digit(K, 0, -k * 0.32, -0.42 * s, 0.98 * s * (o.len || 1), r * 1.12, f, { n: 2, rx: 0.62, bend: -d * 0.12, square: sq, nail: o.nail ? [o.nail, d] : null });
  if (o.back) K.box(d * 0.3 * s, -k * 0.5, 0, 0.12 * s, k * 0.6, 0.7 * s, o.back, { ch: 0.05 });
  return [k + 1.26 * s, k];
}

// what is on the end of an arm.  returns [its length, the knuckles' height]
function hand(S, type, s, f) {
  const K = S.J('hand'), F = S.J('fingers'), d = S.side || 1, q = S.f, v = S.g.hand[0];
  const nail = [null, fin('#c2475a', { ...POLY, gloss: 0.8 }), null, q.a][v];
  switch (type) {
    case 'fine': return five(S, s, f, { nail });
    case 'lace': K.ring(0, -0.02, 0, 0.42 * s, 0.09 * s, q.s2, { Rz: 0.5 * s }); return five(S, s, f, { nail: nail || q.s2 });
    case 'glove': return five(S, s * 1.06, f, { n: 2, r: 0.17 });
    case 'steel': return five(S, s, q.bare, { square: true, r: 0.14 });
    case 'web': return five(S, s, f, { web: fin(shadeHex(S.P.s2 || S.shellHex, 1.2), { k: KIND.glass, gloss: 0.7 }) });
    case 'brass': return five(S, s * 1.05, q.brass, { len: 1.25, r: 0.1 });
    case 'wood': return five(S, s, q.wood, { n: 3 });
    case 'five': return five(S, s * 1.06, S.c === 'labor' ? q.rub : S.c === 'basic' ? q.s2 : f, { square: S.c === 'labor', r: S.c === 'labor' ? 0.2 : 0.16, back: S.c === 'labor' ? q.s2 : null });
    case 'mitt': {
      // a padded grip and a thumb: hands for carrying trays
      K.lathe([[0.02, 0.3 * s, 0.34 * s], [-0.3 * s, 0.42 * s, 0.6 * s], [-0.75 * s, 0.4 * s, 0.62 * s]], f, { seg: 10, sq: 0.3 });
      F.lathe([[0.05, 0.4 * s, 0.62 * s], [-0.45 * s, 0.4 * s, 0.62 * s], [-0.9 * s, 0.3 * s, 0.5 * s], [-1.05 * s, 0.05, 0.1]], f, { seg: 10, sq: 0.3 });
      digit(K, 0, -0.34 * s, -0.5 * s, 0.9 * s, 0.24 * s, f, { rx: 0.55 });
      return [1.8 * s, 0.75 * s];
    }
    case 'block': K.box(0, -0.5 * s, 0, 0.8 * s, 0.9 * s, 1.3 * s, q.s2, { ch: 0.12 }); for (const z of [-0.36, 0.36]) F.box(-d * 0.1, -0.5 * s, z * s, 0.5 * s, 1.0 * s, 0.5 * s, q.rub, { ch: 0.1 }); K.box(0, -0.8 * s, -0.86 * s, 0.4 * s, 1.0 * s, 0.34 * s, q.rub, { ch: 0.08, r: [0.3, 0, 0] }); return [1.95 * s, 0.95 * s];
    case 'three': case 'claw': {
      K.lathe([[0, 0.4 * s], [-0.3 * s, 0.56 * s], [-0.62 * s, 0.5 * s]], q.d, { seg: 8, cap: true });
      const tip = type === 'claw' ? q.bare : q.rub;
      for (let i = 0; i < 3; i++) {
        const a = [0, 2.2, -2.2][i] - Math.PI / 2 * 0, x = Math.sin(a) * 0.4 * s, z = -Math.cos(a) * 0.4 * s, T = i === 0 ? K : F, y = i === 0 ? -0.55 * s : 0;
        T.push(x, y, z, Math.cos(a) * 0.42, 0, Math.sin(a) * 0.42);
        T.box(0, -0.4 * s, 0, 0.26 * s, 0.8 * s, 0.26 * s, q.bare, { ch: 0.04 });
        T.push(0, -0.78 * s, 0, -Math.cos(a) * 0.9, 0, -Math.sin(a) * 0.9); T.box(0, -0.35 * s, 0, 0.26 * s, 0.72 * s, 0.28 * s, tip, { ch: 0.04, b: [0.5, 0.6] }); T.pop();
        T.pop();
      }
      return [1.95 * s, 0.55 * s];
    }
    // ---- a labor robot's: whatever the work was
    case 'hook': {
      K.lathe([[0, 0.5 * s], [-0.5 * s, 0.6 * s], [-0.9 * s, 0.4 * s]], q.d, { seg: 8, cap: true });
      const p = []; for (let i = 0; i <= 10; i++) { const a = -0.3 + i / 10 * 4.3; p.push([0, -1.9 * s - Math.cos(a) * 0.0 + Math.cos(a) * 0.85 * s, -Math.sin(a) * 0.85 * s]); }
      p.unshift([0, -0.8 * s, 0.1]);
      K.tube(p, (t) => 0.26 * s * (1 - t * 0.62), q.bare, { seg: 7 });
      F.ring(0, -0.1 * s, 0, 0.44 * s, 0.1 * s, q.a);
      return [2.8 * s, 0.9 * s];
    }
    case 'clamp':
      K.lathe([[0, 0.55 * s], [-0.6 * s, 0.72 * s], [-0.9 * s, 0.6 * s]], q.s2, { seg: 8, cap: true, flat: true });
      for (const [T, z, y] of [[K, 0.42, -0.8], [F, -0.42, 0]]) { T.push(0, y * s, z * s, -Math.sign(z) * 0.24, 0, 0); T.box(0, -0.65 * s, 0, 0.86 * s, 1.35 * s, 0.32 * s, q.d, { ch: 0.08, b: [0.8, 0.7] }); for (let i = 0; i < 4; i++) T.box(0, -0.3 * s - i * 0.28 * s, -Math.sign(z) * 0.2 * s, 0.7 * s, 0.12 * s, 0.14 * s, q.bare, { ch: 0.02 }); T.pop(); }
      return [2.3 * s, 0.8 * s];
    case 'paddle':
      K.box(0, -0.4 * s, 0, 0.6 * s, 0.8 * s, 0.8 * s, q.d, { ch: 0.12 });
      F.box(0, -0.9 * s, 0, 0.24 * s, 1.9 * s, 1.7 * s, q.bare, { ch: 0.06, b: [1, 0.62] }); K.box(0, -0.7 * s, -0.8 * s, 0.24 * s, 0.9 * s, 0.4 * s, q.bare, { ch: 0.05, r: [0.35, 0, 0] });
      return [2.6 * s, 0.75 * s];
    case 'drill': {
      K.lathe([[0.1, 0.74 * s], [-0.7 * s, 0.86 * s], [-1.0 * s, 0.6 * s]], { ...q.s2, pat: [PAT.rib, 0.5, 0.35, 0] }, { seg: 12, cap: true });
      F.lathe([[0, 0.62 * s], [-0.5 * s, 0.5 * s], [-1.3 * s, 0.3 * s], [-2.0 * s, 0.02]], q.bare, { seg: 10 });
      const h = []; for (let i = 0; i <= 26; i++) { const t = i / 26, a = t * TAU * 3.2, r = (0.62 - t * 0.6) * s; h.push([Math.sin(a) * r, -t * 1.95 * s, Math.cos(a) * r]); }
      F.tube(h, (t) => 0.13 * s * (1 - t * 0.6), q.d, { seg: 4 });
      return [3.1 * s, 1.0 * s];
    }
    case 'torch':
      five(S, s, q.rub, { square: true, r: 0.2 });
      K.rod([0, 0.2, -0.7 * s], [0, -2.1 * s, -0.95 * s], 0.13 * s, q.brass); K.ball(0, -2.15 * s, -0.96 * s, 0.17 * s, fin('#9fe4ff', { k: KIND.glass, glow: 0.9 }), { seg: 6, n: 4 });
      K.tube([[0, 0.3, -0.7 * s], [0.2, 0.9, -1.1 * s], [0, 1.6, -0.5 * s]], 0.12 * s, q.rub, { seg: 5 });
      return [2.6 * s, 0.8 * s];
    case 'rake':
      K.box(0, -0.4 * s, 0, 0.7 * s, 0.8 * s, 0.9 * s, q.d, { ch: 0.12 }); F.box(0, -0.05 * s, 0, 0.4 * s, 0.3 * s, 1.9 * s, q.s2, { ch: 0.06 });
      for (let i = 0; i < 5; i++) { if (S.lost(20 + i)) continue; const z = (i - 2) * 0.42 * s; F.tube([[0, -0.1 * s, z], [0, -1.1 * s, z], [-d * 0.18 * s, -1.6 * s, z], [-d * 0.6 * s, -1.8 * s, z]], (t) => 0.1 * s * (1 - t * 0.5), q.bare, { seg: 5 }); }
      return [2.6 * s, 0.75 * s];
    case 'maul':
      K.box(0, -0.35 * s, 0, 0.9 * s, 0.8 * s, 1.0 * s, q.d, { ch: 0.14 });
      F.box(0, -0.9 * s, 0, 1.35 * s, 1.8 * s, 1.9 * s, q.bare, { ch: 0.22 }); F.box(0, -0.9 * s, -0.97 * s, 0.9 * s, 1.0 * s, 0.1 * s, { ...q.s2, pat: [PAT.hazard, 1.2, 0, 0] }, { ch: 0.02 });
      return [2.6 * s, 0.7 * s];
    case 'pick':
      K.box(0, -0.4 * s, 0, 0.8 * s, 0.9 * s, 0.9 * s, q.d, { ch: 0.12 });
      F.box(0, -0.5 * s, -0.7 * s, 0.4 * s, 0.4 * s, 1.5 * s, q.bare, { ch: 0.06 }); F.push(0, -0.5 * s, -1.5 * s, -0.9, 0, 0); F.lathe([[0, 0.28 * s], [-1.6 * s, 0.03]], q.bare, { seg: 6 }); F.pop();
      F.box(0, -0.7 * s, 0.5 * s, 0.5 * s, 1.0 * s, 0.26 * s, q.bare, { ch: 0.05 });
      return [2.2 * s, 0.8 * s];
    default: return five(S, s, f);
  }
}

// ================================================================================================= arms
export function buildArm(part, side) {
  if (part.c === 'nandroid') return nanArm(new Shop(part, { side }), side);
  const S = new Shop(part, { side }), g = S.g, d = S.d, q = S.f, c = part.c, U0 = REACH[c][0], L0 = REACH[c][1];
  const size = d.size || 1, ln = (1 + g.len * 0.035) * size, gi = 1 + g.girth * 0.07, U = U0 * ln, L = L0 * ln * (d.arm === 'long' ? 1.16 : 1);
  const A = S.J('upper'), F = S.J('fore'), out = { S, U, L, inset: 0, w: 2, d: 2 };
  const up = (r) => scale(stretch(r, ln), gi * size), lo = (r) => scale(stretch(r, L / L0), gi * size);
  let H, prof;
  if (c === 'fembot') {
    ({ H, prof } = femArm(S, A, F, up, lo, U, L, ln, gi)); out.inset = 0.72; out.w = 1.95 * gi; out.d = out.w;
  } else if (c === 'basic') {
    ({ H, prof } = basicArm(S, A, F, up, lo, U, L, gi)); out.inset = 0.95; out.w = 2.2 * gi; out.d = out.w;
  } else if (c === 'labor') {
    ({ H, prof } = laborArm(S, A, F, U, L, gi * size, size)); out.inset = 2.0 * size * gi; out.w = 3.9 * gi * size; out.d = 3.9 * gi * size;
  } else {
    ({ H, prof } = trackArm(S, A, F, U, L, gi)); out.inset = 0.8; out.w = 1.8; out.d = 1.8;
  }
  out.H = H[0]; out.knuckle = H[1]; out.prof = prof;
  return out;
}

// a scroll of metal laid round a limb
function scroll(K, rings, f, r, turns = 1.6, a0 = 0) {
  const n = 22, p = [], y0 = rings[1][0], y1 = rings[rings.length - 2][0];
  for (let i = 0; i <= n; i++) { const t = i / n, y = y0 + (y1 - y0) * t, a = a0 + t * TAU * turns, R = at(rings, y) + r * 0.6; p.push([Math.sin(a) * R, y, -Math.cos(a) * R]); }
  K.tube(p, r, f, { seg: 4 });
}
// the radius of a turned shape at a height
export function at(rings, y) {
  const s = rings[0][0] > rings[rings.length - 1][0] ? rings : [...rings].reverse();
  if (y >= s[0][0]) return s[0][1];
  for (let i = 1; i < s.length; i++) if (y >= s[i][0]) { const t = (y - s[i][0]) / Math.max(1e-6, s[i - 1][0] - s[i][0]); return s[i][1] + (s[i - 1][1] - s[i][1]) * t; }
  return s[s.length - 1][1];
}
// the piece of a turned shape between two heights, a little proud of it
export function band(rings, y0, y1, grow = 0.06, n = 5) {
  const out = []; for (let i = 0; i <= n; i++) { const y = y0 + (y1 - y0) * i / n, r = at(rings, y) + grow; out.push([y, r]); } return out;
}

function femArm(S, A, F, up, lo, U, L, ln, gi) {
  const q = S.f, d = S.d, side = S.side || 1, form = d.arm, seam = S.seams(0, 0, 0.4);
  let u = up([[0.42, 0.5], [0.2, 0.86], [-0.5, 1.0], [-1.6, 0.95], [-3.4, 0.76], [-4.5, 0.66], [-4.75, 0.5]]), f = lo([[-0.2, 0.52], [-0.6, 0.74], [-1.6, 0.85], [-2.8, 0.72], [-4.0, 0.52], [-4.55, 0.42]]);
  let uf = q.s, ff = q.s, hf = q.s, kind = d.hand;
  if (form === 'glove') { ff = q.s2; hf = q.s2; }
  if (form === 'gauntlet') f = lo([[-0.1, 0.6], [-0.4, 1.12], [-1.2, 1.16], [-2.8, 0.92], [-4.1, 0.72], [-4.5, 0.5]]);
  if (form === 'bell') f = lo([[-0.2, 0.5], [-0.6, 0.7], [-1.6, 0.74], [-2.8, 0.7], [-3.7, 0.84], [-4.45, 1.14]]);
  if (form === 'turned') { u = up([[0.4, 0.4], [0.1, 0.9], [-0.5, 0.92], [-1.0, 0.66], [-1.35, 0.8], [-3.0, 0.72], [-3.9, 0.56], [-4.3, 0.7], [-4.7, 0.5]]); f = lo([[-0.2, 0.5], [-0.6, 0.76], [-1.1, 0.62], [-2.4, 0.7], [-3.5, 0.52], [-3.9, 0.62], [-4.5, 0.42]]); }
  if (form === 'glow') { uf = { ...q.s, k: KIND.glass, glow: 0.16 }; ff = uf; hf = uf; }
  A.ball(0, 0, 0, 0.86 * gi, form === 'turned' ? q.wood : q.j, { seg: 14, n: 8 });
  const bone = form === 'turned' ? 0 : 0.3;
  if (form === 'patch') {
    // a stunt double: whatever panel was in the bin that morning
    for (let i = 0; i < 6; i++) { const y = i < 3, a = (i % 3) * TAU / 3 + 0.4, fs = [q.s, q.s2, q.a, q.lite][Math.floor(S.n2(i + 0.5, 0.5, 4) * 3.99)], K = y ? A : F, rs = y ? u : f; if (S.lost(i)) continue; K.lathe(rs, fs, { a0: a + 0.03, a1: a + TAU / 3 - 0.03, seg: 6, hole: S.hole(3, 3, i) }); }
    A.lathe(u.map((r) => [r[0], r[1] * 0.9]), q.d, { seg: 10 }); F.lathe(f.map((r) => [r[0], r[1] * 0.9]), q.d, { seg: 10 });
  } else {
    S.shell(A, u, seam ? { ...uf, pat: seam } : uf, { bone, salt: 1 }); S.shell(F, f, form === 'stitch' ? { ...ff } : ff, { bone: bone && 0.26, salt: 2 });
  }
  F.ball(0, 0, 0, 0.6 * gi, form === 'turned' ? q.wood : q.j, { seg: 12, n: 7 });
  const w = S.q > 1;
  switch (form) {
    case 'sleek': if (w) { A.lathe(band(u, -1.45 * ln, -1.75 * ln, 0.05, 2), q.s2, { seg: 14 }); F.lathe(band(f, -3.7 * ln, -3.95 * ln, 0.05, 2), q.s2, { seg: 14 }); } break;
    case 'bell': F.ring(0, f[5][0], 0, f[5][1], 0.08, q.s2, { n: 20 }); if (w) A.lathe(band(u, 0.1, -0.5 * ln, 0.12, 3), q.s2, { seg: 14 }); break;
    case 'glove': A.lathe(band(u, -3.0 * ln, U * -0.95, 0.07, 4), q.s2, { seg: 14, hole: S.hole(4, 2, 7) }); A.ring(0, -3.0 * ln, 0, at(u, -3.0 * ln) + 0.09, 0.07, q.s2); break;
    case 'lined': case 'glow': if (w) { for (const [K, r] of [[A, u], [F, f]]) { const p = [], y0 = r[2][0], y1 = r[r.length - 2][0]; for (let i = 0; i <= 5; i++) { const y = y0 + (y1 - y0) * i / 5; p.push([side * (at(r, y) + 0.01), y, 0]); } K.tube(p, 0.075, q.g, { seg: 4 }); } } break;
    case 'ring': if (w) { for (const y of [-1.2, -2.1, -3.0]) F.ring(0, y * ln, 0, at(f, y * ln) + 0.05, 0.075, y === -2.1 && S.q < 4 ? q.dk : q.g, { n: 16 }); A.ring(0, -2.6 * ln, 0, at(u, -2.6 * ln) + 0.05, 0.075, q.g, { n: 16 }); } break;
    case 'gauntlet':
      if (!S.lost(1)) A.lathe([[0.85, 0.2], [0.75, 0.9], [0.25, 1.35], [-0.6, 1.45], [-1.1, 1.34]], q.s2, { seg: 14, a0: -2.2, a1: 2.2, hole: S.hole(4, 2, 9) });
      F.ring(0, f[1][0], 0, f[1][1] + 0.03, 0.1, q.s2, { n: 18 }); F.ring(0, -3.9 * ln, 0, at(f, -3.9 * ln) + 0.03, 0.08, q.s2, { n: 16 });
      if (w) { F.push(side * 0.95, -1.4 * ln, 0.35, 0, 0, side * 0.12); F.box(0, 0, 0, 0.14, 2.2, 0.8, q.s2, { ch: 0.05, t: [1, 0.4], tz: 0.7 }); F.pop(); } break;
    case 'filigree': if (w) { scroll(A, u, q.s2, 0.055, 1.3); scroll(F, f, q.s2, 0.05, 1.7, 1); F.ring(0, -4.1 * ln, 0, at(f, -4.1 * ln) + 0.05, 0.1, q.s2, { n: 16 }); } break;
    case 'cuff': F.lathe([[-3.3 * ln, 0.78], [-3.4 * ln, 0.86], [-4.45 * ln, 0.74]], q.a, { seg: 14 }); F.ring(0, -3.32 * ln, 0, 0.82, 0.05, q.s2); A.lathe(band(u, 0.2, -3.0 * ln, 0.08, 5), q.s2, { seg: 14, hole: S.hole(4, 3, 7) }); break;
    case 'fin': if (w) { F.push(side * 0.55, -1.8 * ln, 0.55, 0.12, side * 0.7, 0); F.hexa([[-0.05, -1.3, 0], [0.05, -1.3, 0], [-0.03, 1.2, 0], [0.03, 1.2, 0], [-0.05, -1.5, 0.5], [0.05, -1.5, 0.5], [-0.02, 0.4, 1.5], [0.02, 0.4, 1.5]], q.s2); F.pop(); } break;
    case 'stitch': if (w) { for (const [K, r, a] of [[A, u, 0.9], [F, f, -0.6]]) for (let i = 0; i < 7; i++) { const y = r[2][0] + (r[r.length - 2][0] - r[2][0]) * i / 6, R = at(r, y) + 0.02; K.box(Math.sin(a) * R, y, -Math.cos(a) * R, 0.3, 0.07, 0.07, q.lite, { ch: 0, r: [0, -a, 0] }); } studs(F, f, -0.8 * ln, q.brass, 8); studs(F, f, -3.9 * ln, q.brass, 6); } break;
    case 'rivet': A.lathe([[0.75, 0.2], [0.62, 0.8], [0.1, 1.2], [-0.7, 1.24]], q.s2, { seg: 14, hole: S.hole(4, 2, 9) }); studs(A, [[0.1, 1.2], [-0.7, 1.24]], -0.5, q.a, 9); F.lathe(band(f, -0.7 * ln, -3.9 * ln, 0.08, 5), q.s2, { seg: 14, hole: S.hole(4, 3, 8) }); studs(F, f, -1.0 * ln, q.a, 9, 0.12); studs(F, f, -3.6 * ln, q.a, 7, 0.12); hf = q.s2; break;
    default: break;
  }
  if (S.q > 2 && !['turned', 'filigree', 'patch'].includes(form)) { A.push(side * at(u, -2.3 * ln) * 0.99, -2.35 * ln, 0, 0, -side * Math.PI / 2, 0); S.decal(A, 0, 0, -0.06, 0.9); A.pop(); }
  F.ball(0, -L, 0, 0.38 * gi, form === 'turned' ? q.wood : q.j, { seg: 10, n: 6 });
  return { H: hand(S, kind, 1.0, hf), prof: { u, f } };
}
function studs(K, rings, y, f, n, r = 0.1) { const R = at(rings, y) + 0.02; for (let i = 0; i < n; i++) { const a = i / n * TAU; K.ball(Math.sin(a) * R, y, -Math.cos(a) * R, r, f, { seg: 5, n: 3 }); } }

function basicArm(S, A, F, up, lo, U, L, gi) {
  const q = S.f, d = S.d, side = S.side || 1, form = d.arm;
  let prof, hs = 1.1, hf = q.s;
  const pin = (K, r, w, f = q.d) => { K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[w / 2, r], [-w / 2, r]], f, { seg: 10, cap: true }); K.pop(); for (const s of [-1, 1]) K.disc(s * (w / 2 + 0.03), 0, 0, r * 0.5, q.bare, { r: [0, Math.PI / 2, 0], n: 6, th: 0.08 }); };
  if (form === 'box' || form === 'facet') {
    const w = 1.9 * gi, ch = form === 'facet' ? 0.42 : 0.14, vent = { ...q.s, pat: [PAT.vent, 4, 0.6, 0] };
    pin(A, 0.72, 2.0);
    S.bone(A, -0.4, -U + 0.3, 0.42, { always: S.q < 5 }); S.bone(F, -0.4, -L + 0.2, 0.36, { always: S.q < 5 });
    S.plate(A, 1, 0, -U * 0.47, 0, w, U * 0.72, w, q.s, { ch, b: form === 'facet' ? [0.78, 0.78] : [1, 1], f: { front: form === 'box' ? vent : q.s } });
    if (form === 'box') S.plate(A, 2, side * (w / 2 + 0.05), -U * 0.4, 0, 0.14, U * 0.34, w * 0.62, q.s2, { ch: 0.04, scar: false });
    pin(F, 0.62, w * 0.96);
    S.plate(F, 3, 0, -L * 0.52, 0, w * 0.96, L * 0.74, w * 0.96, form === 'facet' ? q.s2 : q.s, { ch, b: [0.86, 0.86] });
    if (form === 'box' && S.q > 1) { F.box(0, -L * 0.84, 0, w * 0.9, 0.18, w * 0.9, q.s2, { ch: 0.04 }); S.decal(F, 0, -L * 0.45, -w * 0.47, 1.1); }
    prof = { u: [[0.4, w * 0.62], [-U, w * 0.6]], f: [[0, w * 0.6], [-L, w * 0.52]], sq: 0.8 }; hf = q.s2;
  } else if (form === 'pipe') {
    const u = up([[0.2, 0.7], [-0.5, 0.92], [-1.2, 0.92], [-1.3, 0.74], [-4.2, 0.74], [-4.3, 0.92], [-4.7, 0.8]]), f = lo([[-0.1, 0.66], [-0.4, 0.86], [-0.9, 0.86], [-1.0, 0.7], [-3.7, 0.7], [-3.8, 0.88], [-4.5, 0.8]]);
    A.ball(0, 0, 0, 0.95 * gi, q.s2, { seg: 12, n: 7 }); S.shell(A, u, q.s, { seg: 12, bone: 0.34, salt: 1 }); pin(F, 0.6, 1.5); S.shell(F, f, q.s, { seg: 12, bone: 0.3, salt: 2 });
    if (d.rivet || S.q > 2) { studs(A, u, -0.8, q.bare, 8, 0.11); studs(F, f, -0.62, q.bare, 8, 0.11); studs(F, f, -4.1 * L / 4.7, q.bare, 8, 0.11); }
    if (d.band && S.q > 1) A.lathe(band(u, -2.2, -3.0, 0.05, 2), q.a, { seg: 12 });
    prof = { u, f };
  } else if (form === 'turned') {
    const wd = q.wood, u = up([[0.35, 0.4], [0.1, 0.88], [-0.6, 0.9], [-1.1, 0.62], [-1.5, 0.82], [-3.0, 0.72], [-3.9, 0.52], [-4.3, 0.66], [-4.7, 0.48]]), f = lo([[-0.2, 0.46], [-0.6, 0.74], [-1.1, 0.6], [-2.4, 0.68], [-3.5, 0.5], [-3.9, 0.6], [-4.5, 0.4]]);
    const fs = S.p.key === 'dressform' ? wd : q.s;
    A.ball(0, 0, 0, 0.85, q.brass, { seg: 12, n: 7 }); S.shell(A, u, fs, { bone: 0.26, salt: 1 }); F.ball(0, 0, 0, 0.56, q.brass, { seg: 10, n: 6 }); S.shell(F, f, fs, { bone: 0.24, salt: 2 });
    for (const [K, r, y] of [[A, u, -1.1], [F, f, -1.1], [F, f, -3.5]]) K.ring(0, y, 0, at(r, y) + 0.04, 0.08, q.brass, { n: 14 });
    F.ball(0, -L, 0, 0.36, q.brass, { seg: 9, n: 6 });
    prof = { u, f };
  } else if (form === 'strut') {
    // no shell at all: two rods, a jack and the looms
    const r = 0.17;
    pin(A, 0.7, 1.5, q.s2);
    for (const s of [-1, 1]) { A.rod([s * 0.5, -0.2, 0], [s * 0.42, -U + 0.1, 0], r, q.s, { seg: 6 }); F.rod([s * 0.42, -0.1, 0], [s * 0.3, -L + 0.1, 0], r, q.s, { seg: 6 }); }
    for (const y of [-1.1, -2.3, -3.5]) A.box(0, y, 0, 1.15, 0.2, 0.5, q.s2, { ch: 0.05 }); for (const y of [-1.3, -2.8]) F.box(0, y, 0, 0.95, 0.2, 0.44, q.s2, { ch: 0.05 });
    A.rod([0, -0.6, 0.35], [0, -2.6, 0.45], 0.2, q.a, { seg: 7 }); A.rod([0, -2.5, 0.45], [0, -U + 0.2, 0.2], 0.09, q.bare, { seg: 5 });
    pin(F, 0.5, 1.2, q.s2); A.wires(0.2, -1.0, -0.3, 2, 3.2, { spread: 0.3 }); F.tube([[0.2, 0, -0.3], [0.5, -1.4, -0.5], [0.1, -3.0, -0.4], [0, -L, -0.1]], 0.09, fin('#c8a030', { k: KIND.rubber }), { seg: 4 });
    prof = { u: [[0.2, 0.8], [-U, 0.7]], f: [[0, 0.7], [-L, 0.55]] };
  } else {
    // tube, smooth, thin: moulded sleeves on rubber or on nothing you can see
    const k = form === 'thin' ? 0.72 : 1, sm = form === 'smooth';
    const u = up(sm ? [[0.5, 0.5], [0.25, 0.95], [-0.6, 1.02], [-2.6, 0.88], [-4.3, 0.78], [-4.75, 0.56]] : [[0.5, 0.4], [0.3, 0.98], [-0.7, 1.06], [-1.0, 0.92], [-3.6, 0.88], [-3.9, 0.8], [-4.3, 0.8]]).map((r) => [r[0], r[1] * k, r[2] * k]);
    const f = lo(sm ? [[-0.15, 0.6], [-0.5, 0.8], [-1.6, 0.84], [-3.4, 0.66], [-4.5, 0.5]] : [[-0.5, 0.78], [-0.8, 0.9], [-3.2, 0.94], [-4.2, 0.98], [-4.5, 0.8]]).map((r) => [r[0], r[1] * k, r[2] * k]);
    A.ball(0, 0, 0, 0.8 * k, sm ? q.s2 : q.rub, { seg: 12, n: 7 });
    S.shell(A, u, q.s, { bone: 0.32 * k, salt: 1 });
    if (sm) F.ball(0, 0, 0, 0.7 * k, q.s2, { seg: 12, n: 7 }); else F.lathe([[0.7, 0.62 * k], [-0.7, 0.62 * k]], { ...q.rub, pat: [PAT.rib, 0.34, 0.6, 0] }, { seg: 12, disp: (a, t) => 1 + 0.07 * Math.sin(t * 22) });
    S.shell(F, f, form === 'tube' ? q.s2 : q.s, { bone: 0.28 * k, salt: 2 });
    if (!sm && S.q > 1) { F.lathe(band(f, -3.5 * L / 4.7, -4.3 * L / 4.7, 0.05, 2), d.band ? q.a : q.s, { seg: 14 }); if (d.band) A.lathe(band(u, -2.0, -2.9, 0.05, 2), q.s2, { seg: 14 }); }
    if (d.line && S.q > 1) F.ring(0, -3.9 * L / 4.7, 0, at(f, -3.9 * L / 4.7) + 0.03, 0.06, q.g, { n: 16 });
    if (d.seam && S.q > 1) { A.ring(0, -2.4, 0, at(u, -2.4) + 0.005, 0.03, q.ink, { n: 16, seg: 3 }); F.ring(0, -2.2, 0, at(f, -2.2) + 0.005, 0.03, q.ink, { n: 16, seg: 3 }); }
    if (S.q > 2) { A.push(side * at(u, -1.9) * 0.99, -1.9, 0, 0, -side * Math.PI / 2, 0); S.decal(A, 0, 0, -0.06, 1.0); A.pop(); }
    prof = { u, f }; hf = form === 'tube' ? q.s : q.s;
  }
  return { H: hand(S, d.hand, hs, d.hand === 'block' || d.hand === 'mitt' && form === 'pipe' ? q.s2 : hf), prof };
}

function laborArm(S, A, F, U, L, g, size) {
  const q = S.f, d = S.d, side = S.side || 1, form = d.arm;
  const big = form === 'heavy' ? 1.16 : 1, w = 2.75 * g * big, stripe = d.hazard ? { ...q.s2, pat: [PAT.hazard, 2.0, 0, 0] } : q.s2;
  const piston = (K, x, z, y0, y1) => { K.rod([x, y0, z], [x, (y0 + y1) / 2, z], 0.3 * g, q.d, { seg: 8 }); K.rod([x, (y0 + y1) / 2 + 0.1, z], [x, y1, z], 0.15 * g, q.bare, { seg: 6 }); };
  // the shoulder: an axle across, a cover over it
  A.push(0, 0, 0, 0, 0, Math.PI / 2); A.lathe([[1.7 * g, 0.95 * g], [-1.7 * g, 0.95 * g]], q.d, { seg: 12, cap: q.bare }); A.pop();
  F.push(0, 0, 0, 0, 0, Math.PI / 2); F.lathe([[1.35 * g, 0.85 * g], [-1.35 * g, 0.85 * g]], q.d, { seg: 12, cap: q.bare }); F.pop();
  S.bone(A, -0.8, -U + 0.5, 0.66 * g, { always: form !== 'round' || S.q < 5 }); S.bone(F, -0.8, -L + 0.2, 0.58 * g, { always: form !== 'round' || S.q < 5 });
  let hs = 1.7 * g * (form === 'heavy' ? 1.1 : 1), prof = { u: [[0.4, w * 0.6], [-U, w * 0.55]], f: [[0, w * 0.55], [-L, w * 0.5]], sq: 0.7 };
  if (form === 'round') {
    // the astronaut's: swollen, seamless shells with the joint showing between them
    const u = [[1.35, 0.3], [1.2, 1.3], [0.6, 1.85], [-0.6, 2.0], [-2.0, 1.85], [-3.4, 1.55], [-4.6, 1.3], [-5.0, 0.9]].map((r) => [r[0] * U / 6.2, r[1] * g, r[1] * g * 1.04, 0, 0, 0.32]);
    const f = [[-0.3, 0.8], [-0.7, 1.5], [-2.0, 1.75], [-3.6, 1.5], [-4.9, 1.2], [-5.4, 0.85]].map((r) => [r[0] * L / 5.9, r[1] * g, r[1] * g * 1.04, 0, 0, 0.32]);
    if (!S.lost(1)) S.shell(A, u, q.s, { seg: 18, bone: 0, salt: 1 }); if (!S.lost(2)) S.shell(F, f, q.s, { seg: 18, bone: 0, salt: 2 });
    if (S.q > 1) { A.push(side * 1.93 * g, -1.0, 0, 0, -side * Math.PI / 2, 0); if (d.text) A.text(d.text, 0, 0.2, -0.03, 0.15 * g, q.a); A.box(0, -0.9, 0.0, 1.8 * g, 0.12, 0.05, q.a, { ch: 0 }); A.pop(); F.ring(0, f[1][0], 0, f[1][1] * 0.98, 0.09, q.s2, { n: 20 }); }
    prof = { u, f };
  } else if (form === 'pipe' || form === 'long') {
    const u = [[1.3, 0.4], [1.1, 1.35], [0.2, 1.7], [-0.9, 1.7], [-1.0, 1.25], [-4.6, 1.2], [-4.7, 1.5], [-5.5, 1.3]].map((r) => [r[0] * U / 6.2, r[1] * g]), f = [[-0.4, 1.0], [-0.6, 1.45], [-1.4, 1.45], [-1.5, 1.15], [-4.4, 1.12], [-4.5, 1.4], [-5.5, 1.25]].map((r) => [r[0] * L / 5.9, r[1] * g]);
    S.shell(A, u, q.s, { seg: 14, bone: 0, salt: 1 }); S.shell(F, f, form === 'long' ? q.s2 : q.s, { seg: 14, bone: 0, salt: 2 });
    studs(A, u, u[3][0] + 0.35, d.rivet ? q.a : q.bare, 10, 0.17 * g); studs(F, f, f[2][0] + 0.35, d.rivet ? q.a : q.bare, 10, 0.17 * g); studs(F, f, f[6][0] + 0.35, q.bare, 10, 0.15 * g);
    if (d.barnacle) for (let i = 0; i < 9; i++) { const a = S.n2(i, 1, 1) * TAU, y = -0.8 - S.n2(i, 2, 2) * (L - 1.6), R = at(f, y); F.ball(Math.sin(a) * R, y, -Math.cos(a) * R, 0.16 + 0.1 * S.n2(i, 3, 3), fin('#c8c2ae', { k: KIND.porc, gloss: 0.1 }), { seg: 5, n: 3 }); }
    if (S.q > 1) A.lathe(band(u, -2.6, -3.5, 0.05, 2), q.a, { seg: 14 });
    prof = { u, f };
  } else if (form === 'lattice') {
    // girders: daylight through them
    for (const [K, len, hw] of [[A, U, 1.15 * g], [F, L, 0.95 * g]]) {
      const y0 = -0.6, y1 = -len + 0.5, n = 3;
      for (const x of [-1, 1]) for (const z of [-1, 1]) K.box(x * hw, (y0 + y1) / 2, z * hw, 0.34 * g, y0 - y1, 0.34 * g, q.s, { ch: 0.06 });
      for (let i = 0; i <= n; i++) { const y = y0 + (y1 - y0) * i / n; for (const z of [-1, 1]) K.box(0, y, z * hw, hw * 2, 0.28 * g, 0.24 * g, q.s, { ch: 0.05 }); for (const x of [-1, 1]) K.box(x * hw, y, 0, 0.24 * g, 0.28 * g, hw * 2, q.s, { ch: 0.05 }); }
      for (let i = 0; i < n; i++) { if (S.lost(i + (K === A ? 0 : 7))) continue; const a = y0 + (y1 - y0) * i / n, b = y0 + (y1 - y0) * (i + 1) / n, s = i % 2 ? 1 : -1; for (const z of [-1, 1]) K.rod([-s * hw, a, z * hw], [s * hw, b, z * hw], 0.13 * g, q.s2, { seg: 5 }); for (const x of [-1, 1]) K.rod([x * hw, a, -s * hw], [x * hw, b, s * hw], 0.13 * g, q.s2, { seg: 5 }); }
    }
    S.plate(A, 3, side * 0.2, 0.75, 0, 3.3 * g, 0.5, 3.1 * g, q.s, { ch: 0.12 }); if (d.text && S.q > 1) { A.push(side * 1.35 * g, -1.4, 0, 0, -side * Math.PI / 2, 0); A.box(0, 0, 0, 1.7 * g, 1.0, 0.08, q.a, { ch: 0.03 }); A.text(d.text, 0, 0, -0.06, 0.13 * g, q.dk); A.pop(); }
  } else {
    // plate, heavy, shield: folded armour bolted on to a frame
    const ch = 0.34, vent = { ...q.s, pat: [PAT.vent, 5, 0.5, 0] };
    piston(A, side * w * 0.36, w * 0.4, -0.9, -U + 0.6); piston(F, -side * w * 0.3, w * 0.36, -0.7, -L + 0.4);
    // the pauldron: a slab over the axle, sloped to throw off the rain
    S.plate(A, 1, side * 0.5 * g, 0.55 * g, 0, w * 1.24, 2.5 * g * big, w * 1.3, q.s, { ch: 0.5, t: [0.74, 0.8], tx: -side * 0.3 });
    if (S.q > 1 && d.text && form !== 'shield') { A.push(side * (0.5 * g + w * 0.62 + 0.03), 0.3 * g, 0, 0, -side * Math.PI / 2, 0); A.text(d.text, 0, 0, 0, 0.17 * g, q.lite); A.pop(); }
    if (d.hazard) S.plate(A, 6, side * 0.5 * g, -0.86 * g * big, 0, w * 1.26, 0.6 * g, w * 1.32, stripe, { ch: 0.08, scar: false });
    S.plate(A, 2, 0, -U * 0.56, 0, w * 0.86, U * 0.5, w * 0.86, q.s, { ch, f: { front: vent } });
    S.plate(F, 3, 0, -L * 0.5, 0, w * 0.94, L * 0.66, w * 0.98, q.s, { ch: 0.45, b: [0.84, 0.84] });
    S.plate(F, 4, side * w * 0.47, -L * 0.42, 0, 0.4 * g, L * 0.44, w * 0.72, q.s2, { ch: 0.12, scar: false });
    F.box(0, -L * 0.88, 0, w * 0.6, 0.5 * g, w * 0.6, q.d, { ch: 0.1 });
    if (d.scorch && S.q > 0) F.box(0, -L * 0.7, 0, w * 0.86, L * 0.24, w * 0.9, fin('#2a2420', { k: KIND.paint, gloss: 0.05 }), { ch: 0.4 });
    if (form === 'shield' && S.q > 1) {
      // a plate on the forearm to stand behind
      F.push(side * (w * 0.62), -L * 0.45, 0, 0, 0, side * 0.04);
      F.hexa([[-0.18, -3.2, -2.0], [0.18, -3.2, -2.0], [-0.18, 2.6, -2.3], [0.18, 2.6, -2.3], [-0.18, -3.2, 2.0], [0.18, -3.2, 2.0], [-0.18, 2.6, 2.3], [0.18, 2.6, 2.3]].map((p) => [p[0] * g + side * 0.2, p[1] * g, p[2] * g]), q.s, { ch: 0.3 });
      F.push(side * 0.42 * g, 0, 0, 0, -side * Math.PI / 2, 0);
      if (d.laurel) { F.bits(['#.....#', '##...##', '.#.#.#.', '##.#.##', '.#####.', '..###..', '...#...'], 0, 0, 0, 0.36 * g, { '#': q.a }); } else { F.box(0, 1.2 * g, 0, 3.0 * g, 0.5 * g, 0.05, q.a, { ch: 0 }); F.text(d.text || 'GUARD', 0, 0, -0.02, 0.17 * g, q.lite); }
      F.pop(); F.pop();
    }
    if (d.lamps && S.q > 1) { A.push(side * 0.4, 1.9 * g, -0.4); A.lathe([[0, 0.5], [0.5, 0.5]], q.d, { seg: 10, cap: true }); A.disc(0, 0.25, -0.52, 0.36, q.g); A.pop(); }
  }
  const type = d.hand === 'drill' && side < 0 ? 'clamp' : d.hand === 'torch' && side < 0 ? 'five' : d.hand === 'pick' && side < 0 ? 'clamp' : d.hand;
  return { H: hand(S, type, hs / (type === 'five' || type === 'glove' ? 1.05 : 1.12), type === 'glove' ? q.rub : q.s), prof };
}

// a manipulator: what a machine on tracks is given instead of arms
function trackArm(S, A, F, U, L, g) {
  const q = S.f, form = S.d.arm, side = S.side || 1;
  A.ball(0, 0, 0, 0.9, q.d, { seg: 10, n: 6 });
  const u = [[0.2, 0.6], [-0.4, 0.72], [-U + 0.4, 0.62], [-U + 0.1, 0.7]], f = [[-0.2, 0.6], [-0.5, 0.6], [-L + 0.5, 0.5], [-L, 0.56]];
  S.shell(A, u, q.s, { seg: 10, bone: 0.3, salt: 1, sq: 0.6 }); F.push(0, 0, 0, 0, 0, Math.PI / 2); F.lathe([[0.8, 0.62], [-0.8, 0.62]], q.d, { seg: 10, cap: q.bare }); F.pop();
  S.shell(F, f, form === 'white' ? q.s2 : q.s, { seg: 10, bone: 0.26, salt: 2, sq: 0.6 });
  A.rod([0, -0.7, 0.75], [0, -U + 0.6, 0.6], 0.16, q.bare, { seg: 6 });
  const K = S.J('hand'), T = S.J('fingers');
  let H;
  switch (form) {
    case 'broom': K.rod([0, 0.1, 0], [0, -1.0, 0], 0.2, q.wood); T.box(0, -0.15, 0, 0.8, 0.4, 2.8, q.wood, { ch: 0.08 }); for (let i = 0; i < 9; i++) T.box((i % 2 ? 0.12 : -0.12), -0.75, (i - 4) * 0.3, 0.3, 0.95, 0.24, fin(i % 3 ? '#c9a860' : '#b08d48', { k: KIND.hair, gloss: 0.1, pat: [PAT.strand, 3, 0.6, 0] }), { ch: 0, b: [1.3, 1.2] }); H = [2.3, 1.0]; break;
    case 'fork': K.box(0, -0.4, 0, 0.8, 0.8, 1.6, q.d, { ch: 0.1 }); for (const z of [-0.6, 0.6]) T.box(0, -0.9, z, 0.26, 1.8, 0.34, q.bare, { ch: 0.05, b: [0.6, 0.7] }); H = [2.5, 0.8]; break;
    case 'shears': K.box(0, -0.35, 0, 0.6, 0.7, 0.8, q.d, { ch: 0.1 }); K.box(0, -1.4, 0.2, 0.12, 2.0, 0.46, q.bare, { ch: 0.02, b: [1, 0.2], r: [0.1, 0, 0] }); T.box(0, -0.7, -0.2, 0.12, 2.0, 0.46, q.bare, { ch: 0.02, b: [1, 0.2], r: [-0.12, 0, 0] }); H = [2.6, 0.7]; break;
    case 'saw': K.box(0, -0.5, 0, 0.9, 1.0, 0.9, q.s2, { ch: 0.14 }); T.push(0, -0.6, 0, 0, 0, Math.PI / 2); T.lathe([[0.09, 1.25], [-0.09, 1.25]], q.bare, { seg: 18, cap: true, disp: (a) => 1 + 0.08 * (Math.round(a / TAU * 18) % 2) }); T.pop(); H = [2.6, 1.0]; break;
    case 'hook': H = hand(S, 'hook', 1.15, q.s); break;
    case 'hose': K.lathe([[0.1, 0.4], [-0.5, 0.5], [-1.2, 0.26]], q.a, { seg: 10, cap: true }); T.lathe([[0, 0.28], [-0.5, 0.2], [-0.6, 0.3]], q.brass, { seg: 8, cap: true }); A.tube([[0.5, 0.2, 0.7], [0.9, -2, 1.2], [0.6, -U, 1.0]], 0.22, q.rub, { seg: 6 }); F.tube([[0.6, 0, 1.0], [0.8, -2.2, 0.9], [0.2, -L, 0.3]], 0.22, q.rub, { seg: 6 }); H = [1.8, 1.2]; break;
    case 'baton': H = five(S, 1.1, q.rub, { square: true, r: 0.19 }); K.rod([0, -0.75, 0.9], [0, -0.75, -2.6], 0.2, q.dk, { seg: 8 }); K.ring(0, -0.75, -2.0, 0.22, 0.06, q.g, { r: [Math.PI / 2, 0, 0], n: 10 }); break;
    case 'vice': K.box(0, -0.4, 0, 1.0, 0.8, 0.9, q.s2, { ch: 0.1 }); for (const [M, z] of [[K, 0.55], [T, -0.55]]) M.box(0, M === K ? -1.3 : -0.55, z, 1.0, 1.1, 0.4, q.bare, { ch: 0.06 }); K.rod([-0.9, -1.0, 0], [0.9, -1.0, 0], 0.12, q.brass); H = [2.0, 0.75]; break;
    case 'white': H = five(S, 1.15, q.lite, { n: 2, r: 0.18 }); F.lathe([[-L + 0.9, 0.78], [-L + 0.8, 0.86], [-L + 0.05, 0.72]], q.lite, { seg: 12 }); break;
    case 'grip': H = hand(S, 'three', 1.1, q.s); break;
    default: H = hand(S, 'claw', 1.15, q.s); break;
  }
  void side; void g;
  return { H, prof: { u, f, sq: 0.6 } };
}

// ================================================================================================= shoes: in the foot's frame, the floor at y = 0
// along: [z from the heel (+) to the toe (-), half its width, half its height, how high its middle] ...
function shoeBody(K, along, f, o = {}) {
  K.push(0, 0, 0, Math.PI / 2, 0, 0);
  K.lathe(along.map(([z, w, h, y]) => [z, w, h, 0, -y, o.sq ?? 0.35]), f, { seg: 12, ...o });
  return K.pop();
}
const SOLE = (K, f, z0, z1, w0, w1, h = 0.22, y = h / 2) => K.hexa([[-w1, y - h / 2, z1], [w1, y - h / 2, z1], [-w1, y + h / 2, z1], [w1, y + h / 2, z1], [-w0, y - h / 2, z0], [w0, y - h / 2, z0], [-w0, y + h / 2, z0], [w0, y + h / 2, z0]], f, { ch: 0.07 });

// a dressed foot.  s: its size; collar: [height, radius] of the leg coming in; returns nothing
function foot(S, type, s, o = {}) {
  const K = S.J('foot'), q = S.f, f = o.f || q.a, side = S.side || 1, leg = o.leg || 0.6;
  const shoe = (h, toe = 0.42, w = 0.62) => shoeBody(K, [[0.95 * s, 0.2 * s, 0.3 * s, 0.5 * s + h * 0.9], [0.8 * s, 0.5 * s, 0.52 * s, 0.56 * s + h], [0.2 * s, 0.6 * s, 0.52 * s, 0.55 * s + h * 0.8], [-0.7 * s, w * 0.98 * s, 0.4 * s, 0.42 * s + h * 0.35], [-1.7 * s, (w + 0.04) * s, 0.32 * s, 0.34 * s], [-2.4 * s, toe * s, 0.24 * s, 0.27 * s], [-2.75 * s, 0.1 * s, 0.1 * s, 0.2 * s]], f);
  switch (type) {
    case 'heel': case 'pump': {
      const h = (type === 'heel' ? 1.25 : 0.7) * s;
      shoe(h, 0.26, 0.54);
      K.hexa([[-0.12, 0, 0.62], [0.12, 0, 0.62], [-0.34, h + 0.1, 0.35], [0.34, h + 0.1, 0.35], [-0.12, 0, 0.86], [0.12, 0, 0.86], [-0.34, h + 0.1, 0.98], [0.34, h + 0.1, 0.98]].map((p) => [p[0] * s, p[1], p[2] * s]), q.ink, { ch: 0.04 });
      K.lathe([[2.3 * s + h * 0.4, leg], [1.6 * s + h * 0.5, leg * 0.98], [0.9 * s + h, 0.5 * s]], o.skin || q.s, { seg: 12 });
      break;
    }
    case 'wedge': shoe(0.9 * s, 0.34, 0.56); K.hexa([[-0.42, 0, -1.6], [0.42, 0, -1.6], [-0.42, 0.2, -1.6], [0.42, 0.2, -1.6], [-0.46, 0, 0.95], [0.46, 0, 0.95], [-0.46, 1.1, 0.95], [0.46, 1.1, 0.95]].map((p) => [p[0] * s, p[1] * s, p[2] * s]), q.s2, { ch: 0.06 }); K.lathe([[2.5 * s, leg], [1.8 * s, leg * 0.98], [1.5 * s, 0.52 * s]], o.skin || q.s, { seg: 12 }); break;
    case 'boot': case 'gogo': case 'button': {
      const h = type === 'gogo' ? 0.42 * s : 0.3 * s;
      shoe(h, 0.42, 0.64); SOLE(K, q.rub, 0.95 * s, -2.5 * s, 0.52 * s, 0.4 * s, 0.24 * s); K.box(0, 0.24 * s, 0.6 * s, 0.98 * s, 0.48 * s, 0.7 * s, q.rub, { ch: 0.05 });
      K.lathe([[2.6 * s, leg + 0.1], [1.7 * s, leg + 0.05], [0.9 * s, 0.66 * s]], f, { seg: 12 });
      if (type === 'button') for (let i = 0; i < 4; i++) K.ball(side * (leg + 0.06), (1.0 + i * 0.5) * s, -0.3 * s, 0.09, q.lite, { seg: 5, n: 3 });
      break;
    }
    case 'trainer': shoe(0.25 * s, 0.5, 0.68); SOLE(K, q.lite, 1.0 * s, -2.7 * s, 0.6 * s, 0.56 * s, 0.4 * s); K.box(0, 0.8 * s, -1.0 * s, 0.7 * s, 0.1, 1.1 * s, q.lite, { ch: 0, r: [0.32, 0, 0] }); K.lathe([[2.4 * s, leg], [1.3 * s, leg + 0.1], [0.9 * s, 0.64 * s]], q.d, { seg: 12 }); break;
    case 'skate': shoe(0.75 * s, 0.4, 0.6); for (const z of [0.6, -0.4, -1.4]) { K.push(0, 0.32 * s, z * s, 0, 0, Math.PI / 2); K.lathe([[0.18, 0.32 * s], [-0.18, 0.32 * s]], q.a, { seg: 12, cap: q.dk }); K.pop(); } K.box(0, 0.62 * s, -0.4 * s, 0.24, 0.3, 2.6 * s, q.d, { ch: 0.05 }); K.lathe([[2.5 * s, leg], [1.6 * s, leg + 0.05], [1.3 * s, 0.6 * s]], o.skin || q.s, { seg: 12 }); break;
    case 'flipper': shoe(0.1, 0.5, 0.64); K.hexa([[-1.3, 0.02, -4.6], [1.3, 0.02, -4.6], [-1.25, 0.1, -4.6], [1.25, 0.1, -4.6], [-0.5, 0.06, -1.6], [0.5, 0.06, -1.6], [-0.5, 0.36, -1.6], [0.5, 0.36, -1.6]].map((p) => [p[0] * s * 0.8, p[1] * s, p[2] * s * 0.86]), { ...q.s2, pat: [PAT.bands, 0.6, 0.3, 0x204a50] }, { ch: 0.02 }); K.lathe([[2.2 * s, leg], [1.2 * s, leg * 1.02], [0.8 * s, 0.56 * s]], o.skin || q.s, { seg: 12 }); break;
    case 'flat': case 'slipper': case 'mary': case 'oxford': case 'shoe': case 'clog': {
      const clog = type === 'clog', ff = clog ? q.wood : f, h = type === 'oxford' ? 0.24 * s : clog ? 0.3 * s : 0.12 * s;
      shoeBody(K, [[0.95 * s, 0.2 * s, 0.22 * s, 0.42 * s + h], [0.8 * s, 0.5 * s, 0.4 * s, 0.44 * s + h], [0.1 * s, 0.58 * s, 0.4 * s, 0.42 * s + h], [-0.9 * s, 0.66 * s, 0.36 * s, 0.38 * s + h], [-1.9 * s, 0.62 * s, 0.32 * s, 0.34 * s + h * 0.7], [-2.5 * s, 0.4 * s, 0.24 * s, 0.3 * s + h * 0.5], [-2.8 * s, 0.1 * s, 0.1 * s, 0.26 * s]], ff);
      if (type !== 'slipper') { SOLE(K, clog ? q.wood : q.ink, 0.95 * s, -2.55 * s, 0.5 * s, 0.42 * s, 0.2 * s); K.box(0, 0.16 * s, 0.6 * s, 0.94 * s, 0.32 * s, 0.7 * s, clog ? q.wood : q.ink, { ch: 0.04 }); }
      K.lathe([[2.3 * s, leg], [1.3 * s, leg * 0.98], [0.72 * s, 0.5 * s]], o.skin || q.s, { seg: 12 });
      if (type === 'mary') { K.push(0, 1.02 * s, -0.35 * s, -0.5, 0, 0); K.ring(0, 0, 0, 0.56 * s, 0.09 * s, f, { Rz: 0.5 * s }); K.pop(); K.ball(side * 0.58 * s, 0.92 * s, -0.42 * s, 0.1 * s, q.brass, { seg: 5, n: 3 }); }
      if (type === 'oxford' || type === 'shoe') { for (let i = 0; i < 3; i++) K.box(0, (0.92 - i * 0.12) * s + h, (-0.55 - i * 0.32) * s, 0.5 * s, 0.05, 0.08, q.lite, { ch: 0, r: [0.35, 0, 0] }); }
      if (type === 'slipper') K.ball(0, 0.86 * s, -1.5 * s, [0.24 * s, 0.14 * s, 0.24 * s], q.lite, { seg: 6, n: 4 });
      break;
    }
    // a machine's own
    case 'sock': shoeBody(K, [[0.9 * s, 0.2 * s, 0.3 * s, 0.42 * s], [0.7 * s, 0.55 * s, 0.5 * s, 0.5 * s], [-0.3 * s, 0.66 * s, 0.5 * s, 0.5 * s], [-1.6 * s, 0.66 * s, 0.36 * s, 0.36 * s], [-2.4 * s, 0.4 * s, 0.24 * s, 0.26 * s], [-2.6 * s, 0.08, 0.08, 0.2 * s]], o.skin || q.s, { sq: 0.3 }); SOLE(K, q.s2, 0.8 * s, -2.3 * s, 0.5 * s, 0.44 * s, 0.14 * s); K.lathe([[2.2 * s, leg], [1.2 * s, leg], [0.7 * s, 0.6 * s]], o.skin || q.s, { seg: 12 }); break;
    case 'block': K.box(0, 0.5 * s, -0.55 * s, 1.75 * s, 1.0 * s, 3.1 * s, q.s2, { ch: 0.16, t: [0.86, 0.78], tz: 0.25 * s }); K.box(0, 0.1 * s, -0.55 * s, 1.8 * s, 0.2 * s, 3.15 * s, q.rub, { ch: 0.03 }); K.rod([0, 0.9 * s, 0], [0, 2.0 * s, 0], leg * 0.6, q.d); break;
    case 'puck': K.lathe([[0.95 * s, 0.7 * s, 0.7 * s, 0, 0], [0.8 * s, 1.1 * s, 1.35 * s, 0, -0.35 * s], [0.22 * s, 1.18 * s, 1.5 * s, 0, -0.4 * s], [0, 1.1 * s, 1.42 * s, 0, -0.4 * s]], q.s2, { seg: 16, cap: true }); K.lathe([[0.2 * s, 1.2 * s, 1.52 * s, 0, -0.4 * s], [0.0, 1.2 * s, 1.52 * s, 0, -0.4 * s]], q.rub, { seg: 16 }); K.rod([0, 0.8 * s, 0], [0, 2.0 * s, 0], leg * 0.7, q.d); break;
    case 'wood': K.lathe([[2.0 * s, leg], [1.2 * s, 0.5 * s], [0.9 * s, 0.7 * s]], q.wood, { seg: 10 }); shoeBody(K, [[0.8 * s, 0.4 * s, 0.4 * s, 0.4 * s], [0, 0.56 * s, 0.44 * s, 0.44 * s], [-1.6 * s, 0.56 * s, 0.3 * s, 0.3 * s], [-2.4 * s, 0.2 * s, 0.16 * s, 0.18 * s]], q.wood, { cap: true }); break;
    case 'slab': {
      const r = d5(S);
      K.box(0, 0.42 * s, -0.5 * s, 2.5 * s, 0.84 * s, 4.1 * s, q.s, { ch: 0.2, t: [0.9, 0.86], tz: 0.2 * s }); K.box(0, 0.12 * s, -0.5 * s, 2.6 * s, 0.24 * s, 4.2 * s, q.rub, { ch: 0.04 });
      if (r) K.box(0, 1.25 * s, 0.5 * s, 1.5 * s, 0.9 * s, 1.5 * s, q.s2, { ch: 0.16 });
      K.push(0, 1.5 * s, 0.3 * s, 0, 0, Math.PI / 2); K.lathe([[0.95 * s, 0.55 * s], [-0.95 * s, 0.55 * s]], q.d, { seg: 10, cap: q.bare }); K.pop(); K.rod([0, 1.3 * s, 0.3 * s], [0, 2.8 * s, 0], 0.5 * s, q.d); break;
    }
    default: K.box(0, 0.4 * s, -0.5 * s, 1.6 * s, 0.8 * s, 3.0 * s, f, { ch: 0.18 }); break;
  }
}
const d5 = (S) => S.q > 1;

// ================================================================================================= legs
export function buildLeg(part, side) {
  if (part.c === 'nandroid') return nanLeg(new Shop(part, { side }), side);
  const S = new Shop(part, { side }), g = S.g, d = S.d, q = S.f, c = part.c, size = d.size || 1, ln = (1 + g.len * 0.035) * size, gi = (1 + g.girth * 0.07) * size;
  const A = STRIDE[c][0] * ln, B = STRIDE[c][1] * ln, T = S.J('thigh'), N = S.J('shin'), out = { S, A, B, w: 2, shin: 1.6 };
  const up = (r) => scale(stretch(r, ln), gi), lo = (r) => scale(stretch(r, B / STRIDE[c][1]), gi);
  if (c === 'fembot') return femLeg(S, T, N, up, lo, A, B, ln, gi, out);
  if (c === 'labor') return laborLeg(S, T, N, A, B, gi, out);
  return basicLeg(S, T, N, up, lo, A, B, gi, out);
}

function femLeg(S, T, N, up, lo, A, B, ln, gi, out) {
  const q = S.f, d = S.d, side = S.side || 1, form = d.leg, fg = S.g.figure * 0.05;
  let u = up([[0.35, 0.7, 0.8], [0.0, 1.35 + fg, 1.4], [-1.2, 1.6 + fg, 1.62], [-2.8, 1.45, 1.48], [-4.8, 1.12, 1.15], [-6.4, 0.94, 0.98], [-6.95, 0.7, 0.74]]), f = lo([[-0.25, 0.66], [-0.6, 0.92, 0.94], [-1.8, 1.06, 1.12, 0, 0.12], [-3.2, 0.92, 0.98, 0, 0.1], [-4.6, 0.68, 0.7, 0, 0.03], [-5.3, 0.6], [-5.8, 0.56]]);
  let tf = q.s, nf = q.s, shoe = q.s2;
  if (form === 'glow') { tf = { ...q.s, k: KIND.glass, glow: 0.16 }; nf = tf; }
  if (form === 'stocking') { nf = q.s2; }
  if (form === 'turned') { u = up([[0.3, 0.6], [0, 1.3], [-0.9, 1.4], [-1.5, 1.02], [-2.0, 1.3], [-4.4, 1.05], [-5.7, 0.8], [-6.2, 1.0], [-6.9, 0.72]]); f = lo([[-0.2, 0.6], [-0.6, 0.98], [-1.2, 0.8], [-2.6, 1.0], [-4.4, 0.64], [-4.9, 0.8], [-5.8, 0.54]]); }
  if (form === 'boot') { nf = q.s2; shoe = q.s2; f = lo([[-0.25, 0.66], [-0.55, 0.98], [-0.7, 1.12], [-2.0, 1.14, 1.2, 0, 0.1], [-3.8, 0.86], [-5.0, 0.7], [-5.8, 0.68]]); }
  const wood = form === 'turned';
  T.ball(0, 0, 0, 1.15 * gi, wood ? q.wood : q.j, { seg: 14, n: 8 }); N.ball(0, 0, 0, 0.84 * gi, wood ? q.wood : q.j, { seg: 14, n: 8 });
  if (form === 'patch') {
    for (let i = 0; i < 6; i++) { const y = i < 3, a = (i % 3) * TAU / 3 + 0.2, fs = [q.s, q.s2, q.a, q.lite][Math.floor(S.n2(i + 3.5, 0.5, 4) * 3.99)], K = y ? T : N, rs = y ? u : f; if (S.lost(i)) continue; K.lathe(rs, fs, { a0: a + 0.03, a1: a + TAU / 3 - 0.03, seg: 6, hole: S.hole(3, 3, i) }); }
    T.lathe(u.map((r) => [r[0], r[1] * 0.92, r[2] * 0.92, r[3], r[4]]), q.d, { seg: 12 }); N.lathe(f.map((r) => [r[0], r[1] * 0.92, r[2] * 0.92, r[3], r[4]]), q.d, { seg: 12 });
  } else {
    const seam = S.seams(0, 0, 0.4);
    S.shell(T, u, seam ? { ...tf, pat: seam } : tf, { seg: 16, bone: wood ? 0 : 0.42, salt: 1 }); S.shell(N, f, nf, { seg: 16, bone: wood ? 0 : 0.34, salt: 2 });
  }
  const w = S.q > 1;
  switch (form) {
    case 'sleek': if (w) { T.lathe(band(u, -4.6 * ln, -4.95 * ln, 0.05, 2), q.s2, { seg: 16 }); N.lathe([[-0.35, 0.6], [-0.5, 0.98 * gi], [-1.2, 1.1 * gi], [-1.3, 1.02 * gi]], q.s2, { seg: 14, a0: -1.0, a1: 1.0 }); } break;
    case 'greave': if (!S.lost(1)) { N.lathe([[0.6, 0.5, 0.7], [0.4, 0.95, 1.05], [-0.5, 1.2, 1.25], [-2.2, 1.24, 1.32, 0, 0.05], [-4.2, 0.92, 0.95], [-5.4, 0.78, 0.8]].map((r) => [r[0] * ln, r[1] * gi, r[2] * gi, 0, r[4] || 0]), q.s2, { seg: 14, a0: -1.9, a1: 1.9, hole: S.hole(4, 3, 6) }); N.ring(0, -5.3 * ln, 0, 0.78 * gi, 0.08, q.a, { n: 16 }); } if (w) T.lathe(band(u, -0.9 * ln, -2.6 * ln, 0.1, 4), q.s2, { seg: 10, a0: side > 0 ? 0.3 : -2.6, a1: side > 0 ? 2.6 : -0.3, hole: S.hole(4, 3, 9) }); break;
    case 'stocking': T.lathe(band(u, -2.9 * ln, A * -0.96, 0.05, 6).map((r) => [r[0], r[1], r[1] + 0.03]), q.s2, { seg: 16, hole: S.hole(4, 3, 7) }); T.lathe(band(u, -2.5 * ln, -3.0 * ln, 0.08, 2).map((r) => [r[0], r[1], r[1] + 0.03]), { ...q.s2, pat: [PAT.dots, 0.6, 0, 0x5a5058] }, { seg: 16 }); if (w) N.tube(f.slice(1).map((r) => [0, r[0], (r[2] ?? r[1]) + (r[4] || 0) + 0.01]), 0.05, q.a, { seg: 3 }); break;
    case 'lined': case 'glow': if (w) for (const [K, r] of [[T, u], [N, f]]) { const p = [], y0 = r[1][0], y1 = r[r.length - 1][0]; for (let i = 0; i <= 6; i++) { const y = y0 + (y1 - y0) * i / 6; p.push([side * (at(r, y) + 0.015), y, 0.05]); } K.tube(p, 0.085, q.g, { seg: 4 }); } break;
    case 'boot': N.ring(0, f[2][0], 0, f[2][1] + 0.02, 0.1, S.d.leather ? q.a : q.g, { n: 20 }); if (S.d.leather && w) for (let i = 0; i < 6; i++) N.box(0, (-1.2 - i * 0.62) * ln, -at(f, (-1.2 - i * 0.62) * ln) - 0.05, 0.6, 0.08, 0.08, q.lite, { ch: 0, r: [0, 0, i % 2 ? 0.35 : -0.35] }); if (!S.d.leather && w) T.ring(0, -3.0 * ln, 0, at(u, -3.0 * ln) + 0.04, 0.08, q.g, { n: 18 }); break;
    case 'filigree': if (w) { scroll(T, u, q.s2, 0.06, 1.2); scroll(N, f, q.s2, 0.055, 1.8, 1.5); T.ring(0, -2.4 * ln, 0, at(u, -2.4 * ln) + 0.05, 0.1, q.s2, { n: 18 }); } break;
    case 'fin': if (w) { N.push(0, -2.2 * ln, 1.0, -0.1, 0, 0); N.hexa([[-0.05, -1.8, 0], [0.05, -1.8, 0], [-0.03, 1.4, 0], [0.03, 1.4, 0], [-0.04, -2.4, 0.9], [0.04, -2.4, 0.9], [-0.02, 0.2, 1.7], [0.02, 0.2, 1.7]], q.s2); N.pop(); T.lathe(band(u, -0.6 * ln, -3.4 * ln, 0.04, 5).map((r) => [r[0], r[1], r[1] + 0.02]), { ...q.s2, pat: [PAT.scales, 0, 0, 0] }, { seg: 10, a0: side > 0 ? 0.5 : -2.6, a1: side > 0 ? 2.6 : -0.5 }); } break;
    case 'rivet': T.lathe(band(u, -0.2, -3.0 * ln, 0.08, 5).map((r) => [r[0], r[1], r[1] + 0.03]), q.s2, { seg: 16, hole: S.hole(4, 3, 7) }); studs(T, u, -2.8 * ln, q.a, 12, 0.13); N.lathe(band(f, -1.0 * ln, -5.6 * ln, 0.07, 6), q.s2, { seg: 16, hole: S.hole(4, 3, 8) }); studs(N, f, -1.2 * ln, q.a, 10, 0.13); break;
    default: break;
  }
  if (S.q > 2 && !['turned', 'filigree', 'patch', 'fin'].includes(form)) { T.push(side * at(u, -1.6 * ln) * 1.0, -1.6 * ln, 0, 0, -side * Math.PI / 2, 0); S.decal(T, 0, 0, -0.07, 1.3); T.pop(); }
  foot(S, d.foot, 0.94 * gi, { f: d.foot === 'gogo' || form === 'boot' || form === 'stocking' ? q.s2 : form === 'rivet' ? q.s2 : shoe, leg: 0.56 * gi, skin: nf });
  out.w = 3.1 * gi; out.shin = 2.1 * gi; out.prof = { u, f };
  return out;
}

function basicLeg(S, T, N, up, lo, A, B, gi, out) {
  const q = S.f, d = S.d, side = S.side || 1, form = d.leg || 'box', fy = -B + 1.9;
  const pin = (K, r, w) => { K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[w / 2, r], [-w / 2, r]], q.d, { seg: 10, cap: q.bare }); K.pop(); };
  let prof, leg = 0.7;
  if (form === 'box' || form === 'facet') {
    const w = 2.35 * gi, ch = form === 'facet' ? 0.5 : 0.16;
    pin(T, 0.9, 2.0); pin(N, 0.74, w * 0.98); S.bone(T, -0.4, -A + 0.3, 0.5, { always: S.q < 5 }); S.bone(N, -0.4, fy - 0.4, 0.44, { always: S.q < 5 });
    S.plate(T, 1, 0, -A * 0.48, 0, w, A * 0.76, w, q.s, { ch, b: form === 'facet' ? [0.8, 0.84] : [1, 1] }); S.plate(N, 2, 0, (fy - 0.5) / 2 - 0.1, 0, w * 0.98, -fy - 0.9, w * 0.98, form === 'facet' ? q.s2 : q.s, { ch, b: [0.9, 0.9] });
    if (form === 'box') { S.plate(N, 3, 0, -0.9, -w / 2 - 0.08, w * 0.7, 1.1, 0.22, q.s2, { ch: 0.06, scar: false }); if (S.q > 2) S.decal(T, 0, -A * 0.42, -w / 2 - 0.02, 1.3); }
    prof = { u: [[0.3, w * 0.62], [-A, w * 0.6]], f: [[0, w * 0.6], [fy, w * 0.54]], sq: 0.8 }; leg = 0.62;
  } else if (form === 'strut') {
    pin(T, 0.85, 1.8); pin(N, 0.6, 1.5);
    for (const s of [-1, 1]) { T.rod([s * 0.62, -0.2, 0], [s * 0.5, -A + 0.1, 0], 0.2, q.s, { seg: 6 }); N.rod([s * 0.5, -0.1, 0], [s * 0.34, fy - 0.2, 0], 0.18, q.s, { seg: 6 }); }
    for (const t of [0.25, 0.55, 0.82]) { T.box(0, -A * t, 0, 1.4, 0.24, 0.6, q.s2, { ch: 0.05 }); N.box(0, fy * t, 0, 1.1, 0.22, 0.5, q.s2, { ch: 0.05 }); }
    T.rod([0, -0.8, 0.5], [0, -A * 0.55, 0.6], 0.26, q.a, { seg: 8 }); T.rod([0, -A * 0.5, 0.6], [0, -A + 0.3, 0.3], 0.11, q.bare, { seg: 5 }); N.tube([[0.3, 0, -0.4], [0.6, -2.2, -0.6], [0.2, fy, -0.3]], 0.1, fin('#3a6aa8', { k: KIND.rubber }), { seg: 4 });
    prof = { u: [[0.2, 1.0], [-A, 0.85]], f: [[0, 0.85], [fy, 0.7]] }; leg = 0.5;
  } else {
    const pipe = form === 'pipe', sm = form === 'smooth', wd = form === 'turned';
    const u = up(pipe ? [[0.3, 0.9], [-0.5, 1.2], [-1.4, 1.2], [-1.5, 0.95], [-5.4, 0.95], [-5.5, 1.15], [-6.2, 1.0]] : wd ? [[0.3, 0.6], [0, 1.15], [-0.9, 1.2], [-1.5, 0.86], [-2.0, 1.1], [-4.2, 0.92], [-5.2, 0.7], [-5.7, 0.88], [-6.2, 0.62]] : [[0.4, 0.7], [0.1, 1.25], [-1.0, 1.35], [-3.6, 1.16], [-5.7, 1.02], [-6.2, 0.74]]);
    const f = lo(pipe ? [[-0.1, 0.8], [-0.4, 1.12], [-1.2, 1.12], [-1.3, 0.9], [-4.3, 0.88], [-4.4, 1.05], [-5.2, 0.9]] : wd ? [[-0.2, 0.5], [-0.6, 0.86], [-1.2, 0.7], [-2.6, 0.86], [-4.2, 0.56], [-4.6, 0.7], [-5.2, 0.5]] : sm ? [[-0.2, 0.74], [-0.6, 1.0], [-2.0, 1.04], [-4.0, 0.8], [-5.2, 0.66]] : [[-0.6, 0.96], [-0.9, 1.14], [-3.6, 1.2], [-4.8, 1.24], [-5.2, 0.9]]);
    const fs = wd ? (S.p.key === 'dressform' ? q.wood : q.s) : q.s, ff = form === 'tube' ? q.s2 : fs;
    T.ball(0, 0, 0, 1.05 * gi, wd ? q.brass : sm ? q.s2 : pipe ? q.s2 : q.rub, { seg: 12, n: 7 }); S.shell(T, u, fs, { bone: 0.42, salt: 1 });
    if (form === 'tube') N.lathe([[0.9, 0.78 * gi], [-0.9, 0.78 * gi]], { ...q.rub, pat: [PAT.rib, 0.36, 0.6, 0] }, { seg: 12 }); else N.ball(0, 0, 0, 0.78 * gi, wd ? q.brass : q.s2, { seg: 12, n: 7 });
    S.shell(N, f, ff, { bone: 0.36, salt: 2 });
    if (pipe) { studs(T, u, -0.95, q.bare, 9, 0.13); studs(N, f, -0.8, q.bare, 9, 0.13); } if (d.band && S.q > 1) { T.lathe(band(u, -2.6, -3.6, 0.05, 2), q.s2, { seg: 14 }); N.lathe(band(f, -2.0, -3.0, 0.05, 2), d.head === 'cone' ? q.s : q.a, { seg: 14 }); }
    if (d.line && S.q > 1) N.ring(0, -4.4 * gi, 0, at(f, -4.4) + 0.04, 0.07, q.g, { n: 18 }); if (d.seam && S.q > 1) { T.ring(0, -3.0, 0, at(u, -3.0) + 0.005, 0.03, q.ink, { n: 18, seg: 3 }); N.ring(0, -2.6, 0, at(f, -2.6) + 0.005, 0.03, q.ink, { n: 18, seg: 3 }); }
    if (wd) for (const [K, r, y] of [[T, u, -1.5], [T, u, -5.2], [N, f, -1.2], [N, f, -4.2]]) K.ring(0, y, 0, at(r, y) + 0.03, 0.08, q.brass, { n: 14 });
    prof = { u, f }; leg = f[f.length - 1][1] * 0.94;
  }
  foot(S, d.foot || 'block', 1.0 * gi, { f: d.foot === 'shoe' ? (d.pal.a && d.leg === 'tube' ? fin('#2a2422', { k: KIND.paint, gloss: 0.6 }) : q.a) : q.s2, leg, skin: form === 'tube' ? q.s2 : q.s });
  void side; out.w = 2.6 * gi; out.shin = 2.3 * gi; out.prof = prof;
  return out;
}

function laborLeg(S, T, N, A, B, g, out) {
  const q = S.f, d = S.d, side = S.side || 1, form = d.leg, w = 3.0 * g * (form === 'heavy' ? 1.12 : 1), fy = -B + 2.5 * g, vent = { ...q.s, pat: [PAT.vent, 6, 0.4, 0] };
  const axle = (K, r, l) => { K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[l / 2, r], [-l / 2, r]], q.d, { seg: 12, cap: q.bare }); K.pop(); };
  axle(T, 1.15 * g, 2.5 * g); axle(N, 0.95 * g, w * 1.0);
  S.bone(T, -0.7, -A + 0.4, 0.74 * g, { always: form !== 'round' || S.q < 5 }); S.bone(N, -0.6, fy - 0.4, 0.62 * g, { always: form !== 'round' || S.q < 5 });
  let prof = { u: [[0, w * 0.6], [-A, w * 0.55]], f: [[0, w * 0.55], [fy, w * 0.5]], sq: 0.7 };
  if (form === 'round') {
    const u = [[0.9, 0.6], [0.6, 1.5], [-0.8, 1.86], [-3.0, 1.78], [-5.6, 1.5], [-6.8, 1.1]].map((r) => [r[0] * A / 7.9, r[1] * g, r[1] * g * 1.06, 0, 0, 0.35]), f = [[0.3, 0.9], [-0.2, 1.5], [-2.0, 1.72], [-4.4, 1.5], [-5.7, 1.15]].map((r) => [r[0] * B / 8.4, r[1] * g, r[1] * g * 1.08, 0, 0, 0.35]);
    if (!S.lost(1)) S.shell(T, u, q.s, { seg: 18, bone: 0, salt: 1 }); if (!S.lost(2)) S.shell(N, f, q.s, { seg: 18, bone: 0, salt: 2 });
    if (S.q > 1) { for (let i = 0; i < 4; i++) T.box(0, -A * 0.55 - i * 0.26, -at(u, -A * 0.55) * 1.05, 1.0 * g, 0.12, 0.1, q.dk, { ch: 0 }); S.plate(N, 3, 0, -0.1, -1.5 * g, 1.9 * g, 1.6 * g, 0.5 * g, q.s2, { ch: 0.2, scar: false }); }
    prof = { u, f };
  } else if (form === 'pipe') {
    const u = [[0.4, 1.0], [0.1, 1.6], [-1.2, 1.6], [-1.3, 1.25], [-6.0, 1.2], [-6.1, 1.5], [-7.2, 1.3]].map((r) => [r[0] * A / 7.9, r[1] * g]), f = [[-0.5, 1.1], [-0.7, 1.5], [-1.7, 1.5], [-1.8, 1.2], [-4.9, 1.15], [-5.0, 1.42], [-6.0, 1.25]].map((r) => [r[0] * B / 8.4, r[1] * g]);
    S.shell(T, u, q.s, { bone: 0, salt: 1 }); S.shell(N, f, q.s, { bone: 0, salt: 2 }); studs(T, u, u[2][0] + 0.5, d.rivet ? q.a : q.bare, 11, 0.18 * g); studs(N, f, f[2][0] + 0.5, d.rivet ? q.a : q.bare, 11, 0.18 * g); studs(N, f, f[6][0] + 0.4, q.bare, 11, 0.16 * g); prof = { u, f };
  } else if (form === 'lattice') {
    for (const [K, y0, y1, hw] of [[T, -0.6, -A + 0.6, 1.25 * g], [N, -0.6, fy, 1.1 * g]]) {
      for (const x of [-1, 1]) for (const z of [-1, 1]) K.box(x * hw, (y0 + y1) / 2, z * hw, 0.4 * g, y0 - y1, 0.4 * g, q.s, { ch: 0.07 });
      for (let i = 0; i <= 3; i++) { const y = y0 + (y1 - y0) * i / 3; for (const z of [-1, 1]) K.box(0, y, z * hw, hw * 2, 0.32 * g, 0.28 * g, q.s, { ch: 0.05 }); for (const x of [-1, 1]) K.box(x * hw, y, 0, 0.28 * g, 0.32 * g, hw * 2, q.s, { ch: 0.05 }); if (i < 3 && !S.lost(i + (K === T ? 0 : 5))) { const b = y0 + (y1 - y0) * (i + 1) / 3, s = i % 2 ? 1 : -1; for (const z of [-1, 1]) K.rod([-s * hw, y, z * hw], [s * hw, b, z * hw], 0.15 * g, q.s2, { seg: 5 }); for (const x of [-1, 1]) K.rod([x * hw, y, -s * hw], [x * hw, b, s * hw], 0.15 * g, q.s2, { seg: 5 }); } }
    }
  } else {
    const ch = 0.42, blk = form === 'block';
    T.rod([side * w * 0.42, -0.6, w * 0.45], [side * w * 0.4, -A * 0.55, w * 0.5], 0.34 * g, q.d); T.rod([side * w * 0.4, -A * 0.5, w * 0.5], [side * w * 0.3, -A + 0.5, w * 0.36], 0.17 * g, q.bare, { seg: 6 });
    S.plate(T, 1, side * 0.1, -A * 0.5, 0, w, A * 0.74, w * 1.04, q.s, { ch: blk ? 0.2 : ch, f: { front: vent }, b: [0.92, 0.94] });
    S.plate(N, 2, 0, -0.25 * g, -w * 0.5, w * 0.72, 2.0 * g, 0.7 * g, d.hazard ? { ...q.s2, pat: [PAT.hazard, 1.6, 0, 0] } : q.s2, { ch: 0.24, scar: false });       // the knee
    S.plate(N, 3, 0, (fy - 1.0) / 2 - 0.4, 0, w * 0.98, -fy - 1.6, w * 1.08, q.s, { ch: blk ? 0.2 : ch, b: [0.9, 0.9] });
    if (form === 'heavy') S.plate(N, 5, side * w * 0.52, (fy - 1.0) / 2 - 0.4, 0, 0.5 * g, -fy - 3.0, w * 0.8, q.s2, { ch: 0.16, scar: false });
    if (S.q > 1 && d.text && side > 0) T.text(d.text, side * 0.1, -A * 0.28, -w * 0.53 - 0.02, 0.17 * g, q.lite);
  }
  const f = d.foot === 'boot' ? 'slab' : d.foot;
  foot(S, f, (f === 'block' ? 1.45 : 1.06) * g, { leg: 0.7 * g, f: q.s2 });
  if (d.foot === 'boot') S.J('foot').box(0, 1.1 * g, 0.1, 2.3 * g, 1.3 * g, 2.4 * g, q.d, { ch: 0.3 });
  out.w = w * 1.05; out.shin = w; out.prof = prof;
  return out;
}
void mixHex;

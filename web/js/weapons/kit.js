// The solids a weapon is built of (wmodel.js), as Blockbench builds them for weapon_concept_images/: boxes; square bars
// turned on their edge (the concept art's barrels, scopes, rings and muzzle caps are all of these: you see an upper face in
// the light and a lower one in shadow); blocks that taper from one end to the other (stocks, wrists); eight-sided prisms
// (drums, canisters).  Model space: +X the muzzle, +Y up, +Z the side the art shows; the fist's centre at the origin.
//
// solidFaces() turns each into its faces: corners, the texels painted on it, and where it is in the light - so a surface is
// shaded from the top of its own piece to the bottom, whichever way the piece is turned (wtex.js).

export function rng(seed) {
  let s = (seed >>> 0) || 1;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// texels painted per model unit: most of the concept art's pixels are two of these units across (counted in
// weapon_concept_images/: a rifle is some fifty texels from butt to muzzle) - chunky, as Blockbench paints them.  A design
// after a picture whose pixels are bigger or smaller sets its own (Kit.den)
export const TEXEL_DENSITY = 0.5;

// parts that come away or move about: nothing is fixed to them
const LOOSE = new Set(['mag', 'trigger', 'hammer', 'optic', 'bolt', 'blade', 'rod', 'prongs']);
const Q = Math.PI / 4;

export class Kit {
  constructor(spec) {
    this.spec = spec;
    this.boxes = [];
    this.anchors = {};
    this.r = rng((spec.s || 1) ^ 0x5bd1e995);
    this.pt = { ...(spec.pt || {}) };                // (its own copy: a design may settle on another part - a sniper's is a glass)
    this.f = spec.f;
    this.wear = spec.wr || 0;
    this.pat = spec.pat || 'plain';
    this.glow = spec.gl || null;
    this.den = TEXEL_DENSITY;
    this.calm = 1;                                   // how much its surfaces stray (a laboratory's are even: guns.js)
    // how your hands lie on it (hands.js): how far what the right one holds leans back from upright (a grip -0.36, a straight wrist
    // -1.2), and what the left one is on: a fore-end (null: it lies under it), an upright handle 'y', a bar across it 'z', its haft 'x'
    this.rake = null; this.fore = null;
  }
  _add(b, mat, o) {
    Object.assign(b, { mat, den: this.den }, o);
    if (mat === 'g') { b.mat = 'a'; b.st = b.st || 'glow'; }
    this.boxes.push(b);
    return b;
  }
  // a box from its min and max corners; mat: palette ramp (p s d m w a) or 'g' (light);
  // o: {st, name, faces, mat2, rot, piv, tone, even, rivets, long (which way it runs: 'x', 'y', 'z'), calm (how much it strays: 1), marks (dark openings painted on its sides: [where along, where down: 0..1;
  // how wide, how high])}
  box(x0, y0, z0, x1, y1, z1, mat = 'p', o = {}) {
    if (x1 < x0) [x0, x1] = [x1, x0];
    if (y1 < y0) [y0, y1] = [y1, y0];
    if (z1 < z0) [z0, z1] = [z1, z0];
    if (x1 - x0 < 0.2 || y1 - y0 < 0.2 || z1 - z0 < 0.2) return null;
    return this._add({ a: [x0, y0, z0], b: [x1, y1, z1] }, mat, o);
  }
  // a box centred on the z axis (the weapon's mid-plane), from x0..x1, y0..y1, half-depth hz
  c(x0, x1, y0, y1, hz, mat = 'p', o = {}) { return this.box(x0, y0, -hz, x1, y1, hz, mat, o); }
  // a square bar along the barrel's way, turned on its edge: r from its axis to an edge (z: off the mid-plane)
  dia(x0, x1, y, r, mat = 'm', o = {}, z = 0) {
    const h = r * Math.SQRT1_2;
    const b = this.box(x0, y - h, z - h, x1, y + h, z + h, mat, { long: 'x', ...o, rot: [Q, 0, 0], piv: [(x0 + x1) / 2, y, z] });
    if (b) b.dia = r;
    return b;
  }
  // a square plate turned on its corner, flat on the near side (the art's inlaid gems and emblems): r to a corner, t thick
  gem(x, y, z, r, t = 0.8, mat = 'a', o = {}) {
    const h = r * Math.SQRT1_2;
    return this.box(x - h, y - h, z, x + h, y + h, z + t, mat, { ...o, rot: [0, 0, Q], piv: [x, y, z] });
  }
  // a block that tapers: [y0, y1, half-depth] at x0 and at x1
  wedge(x0, x1, A, B, mat = 'p', o = {}) {
    if (x1 < x0) { [x0, x1] = [x1, x0]; [A, B] = [B, A]; }
    const hz = Math.max(A[2], B[2]);
    return this._add({ a: [x0, Math.min(A[0], B[0]), -hz], b: [x1, Math.max(A[1], B[1]), hz], ends: [A, B] }, mat, { long: 'x', ...o });
  }
  // an eight-sided (n) prism about an axis ('x', 'y' or 'z') through c = the other two coordinates, a flat side up; r: from
  // the axis to a flat (r2: at the far end, for a taper)
  prism(axis, a0, a1, c, r, mat = 'm', o = {}, r2 = r, n = 8) {
    if (a1 < a0) { [a0, a1] = [a1, a0]; [r, r2] = [r2, r]; }
    const R = Math.max(r, r2), lo = { x: [a0, c[0] - R, c[1] - R], y: [c[0] - R, a0, c[1] - R], z: [c[0] - R, c[1] - R, a0] }[axis];
    const hi = { x: [a1, c[0] + R, c[1] + R], y: [c[0] + R, a1, c[1] + R], z: [c[0] + R, c[1] + R, a1] }[axis];
    return this._add({ a: lo, b: hi, prism: { axis, c, r, r2, n } }, mat, { long: axis === 'x' ? 'x' : undefined, ...o });
  }
  at(name, x, y, z = 0) { this.anchors[name] = [x, y, z]; }
  // the surface of what is built so far at x along the mid-plane - its top, its underside, its side at height y - so that what
  // is fitted to a weapon sits on it, whatever barrel, receiver or stock it was given (or: where nothing is there).  A bar
  // on its edge counts to a hair short of the edge, so a post on it is seated on it.
  *_solid(x) { for (const b of this.boxes) if ((!b.rot || b.dia) && b.a[0] <= x && b.b[0] >= x && !LOOSE.has(b.name)) yield b; }
  // [its foot, its top, its far side, its near side]: foot and top as they are at the mid-plane (one of a pair of barrels, off to a
  // side, is only as high there as its corner)
  _span(b, x) {
    if (b.dia) { const y = b.piv[1], z = b.piv[2], r = b.dia, h = r - Math.max(0.7, Math.abs(z)); return h > 0 ? [y - h, y + h, z - r, z + r] : [y, y, 9, -9]; }
    if (b.ends) { const t = (x - b.a[0]) / (b.b[0] - b.a[0] || 1), [A, B] = b.ends, m = (i) => A[i] + (B[i] - A[i]) * t; return [m(0), m(1), -m(2), m(2)]; }
    return [b.a[1], b.b[1], b.a[2], b.b[2]];
  }
  // (a hair either side of the mid-plane: two barrels lie either side of it)
  top(x, or = 0) { let v = -Infinity; for (const b of this._solid(x)) { const s = this._span(b, x); if (s[2] <= 0.5 && s[3] >= -0.5) v = Math.max(v, s[1]); } return v > -Infinity ? v : or; }
  bottom(x, or = 0) { let v = Infinity; for (const b of this._solid(x)) { const s = this._span(b, x); if (s[2] <= 0.5 && s[3] >= -0.5) v = Math.min(v, s[0]); } return v < Infinity ? v : or; }
  // (its near side; its far side's the same, but for what hangs on one of them)
  side(x, y, or = 0) {
    let v = -Infinity;
    for (const b of this._solid(x)) {
      if (b.dia) { const h = b.dia - Math.abs(y - b.piv[1]); if (h > 0) v = Math.max(v, b.piv[2] + h); continue; }
      const s = this._span(b, x);
      if (s[0] <= y && s[1] >= y && s[2] < 0 && s[3] > 0) v = Math.max(v, s[3]);
    }
    return v > -Infinity ? v : or;
  }
  // the lowest underside anywhere between two places
  lowest(x0, x1, or = 0) {
    let v = Infinity;
    for (const b of this.boxes) if ((!b.rot || b.dia) && b.a[0] < x1 && b.b[0] > x0 && !LOOSE.has(b.name)) v = Math.min(v, b.dia ? b.piv[1] - b.dia : b.a[1]);
    return v < Infinity ? v : or;
  }
  pick(...a) { return a[Math.floor(this.r() * a.length) % a.length]; }
  has(e) { return (this.pt.x || []).includes(e); }
}

// ------------------------------------------------------------------------------------------------- faces
const FACE_DEF = {
  // name: [axis, sign, u axis, v axis (downward)]
  px: [0, 1, 2, 1], nx: [0, -1, 2, 1], py: [1, 1, 0, 2], ny: [1, -1, 0, 2], pz: [2, 1, 0, 1], nz: [2, -1, 0, 1],
};
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const len = (a) => Math.hypot(a[0], a[1], a[2]);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const mid = (P) => { const c = [0, 0, 0]; for (const p of P) for (let i = 0; i < 3; i++) c[i] += p[i] / P.length; return c; };

// turn a point about a pivot (Euler XYZ, as THREE.Euler)
function turner(rot, piv) {
  if (!rot) return (p) => p;
  const [x, y, z] = rot, a = Math.cos(x), b = Math.sin(x), c = Math.cos(y), d = Math.sin(y), e = Math.cos(z), f = Math.sin(z);
  const M = [c * e, -c * f, d, a * f + b * e * d, a * e - b * f * d, -b * c, b * f - a * e * d, b * e + a * f * d, a * c];
  return (p) => {
    const q = sub(p, piv);
    return [M[0] * q[0] + M[1] * q[1] + M[2] * q[2] + piv[0], M[3] * q[0] + M[4] * q[1] + M[5] * q[2] + piv[1], M[6] * q[0] + M[7] * q[1] + M[8] * q[2] + piv[2]];
  };
}

// the faces of a solid: {box, name (which way it faces, before it is turned), P (its corners: along its top row, then back
// along its bottom), uv (an eight-sided end's only: each corner's place on the painted rectangle, 0..1; and rect, the corners
// of the square round it), N (its normal), w, h (texels), t0, t1 (how high its top and bottom rows are in the piece: 1 the
// top, 0 the bottom), long (which way the piece runs on it)}
export function solidFaces(b) {
  const out = [], den = b.den || TEXEL_DENSITY;
  const turn = turner(b.rot, b.piv || [(b.a[0] + b.b[0]) / 2, (b.a[1] + b.b[1]) / 2, (b.a[2] + b.b[2]) / 2]);
  const push = (name, P, uv, long) => {
    const top = len(sub(P[1], P[0])), bot = uv ? top : len(sub(P[2], P[3]));
    const l = uv ? top : len(sub(P[3], P[0])), r = uv ? top : len(sub(P[2], P[1]));
    out.push({ box: b, name, P: P.map(turn), uv, long,
      w: Math.max(1, Math.round((uv ? uv.size : Math.max(top, bot)) * den)), h: Math.max(1, Math.round((uv ? uv.size : Math.max(l, r)) * den)) });
  };
  if (b.prism) {
    const { axis, c, r, r2, n } = b.prism, k = 1 / Math.cos(Math.PI / n);
    const a0 = b.a[{ x: 0, y: 1, z: 2 }[axis]], a1 = b.b[{ x: 0, y: 1, z: 2 }[axis]];
    const put = (t, u, v) => axis === 'x' ? [t, c[0] + u, c[1] + v] : axis === 'y' ? [c[0] + u, t, c[1] + v] : [c[0] + v, c[1] + u, t];
    const ring = (t, R) => Array.from({ length: n }, (_, i) => { const th = (i + 0.5) / n * Math.PI * 2; return put(t, Math.cos(th) * R * k, Math.sin(th) * R * k); });
    const A = ring(a0, r), B = ring(a1, r2);
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      let [p0, p1, p2, p3] = [A[i], B[i], B[j], A[j]];              // along the axis, then across
      if (axis === 'x') { if (p0[1] < p3[1]) [p0, p1, p2, p3] = [p3, p2, p1, p0]; push('side', [p0, p1, p2, p3], null, 'x'); }
      else if (axis === 'z') { [p0, p1, p2, p3] = [A[i], B[i], B[j], A[j]]; if (p0[1] < p3[1]) [p0, p1, p2, p3] = [p3, p2, p1, p0]; push('side', [p0, p1, p2, p3], null, 'y'); }
      else push('side', [B[i], B[j], A[j], A[i]], null, 'x');
    }
    // the ends: eight-cornered, painted on the square round them
    for (const [t, R, nm] of [[a0, r, 'n' + axis], [a1, r2, 'p' + axis]]) {
      const P = ring(t, R), S = R * k, uv = [];
      for (const p of P) {
        const q = axis === 'x' ? [p[2] - c[1], p[1] - c[0]] : axis === 'y' ? [p[0] - c[0], p[2] - c[1]] : [p[0] - c[0], p[1] - c[1]];
        uv.push([0.5 + q[0] / (2 * S), 0.5 - q[1] / (2 * S)]);
      }
      uv.size = 2 * S;
      push(nm, P, uv, 'x');
      const sq = axis === 'x' ? (q0, q1) => put(t, q1, q0) : axis === 'y' ? (q0, q1) => put(t, q0, q1) : (q0, q1) => put(t, q1, q0);
      out[out.length - 1].rect = [sq(-S, S), sq(S, S), sq(S, -S), sq(-S, -S)].map(turn);
    }
  } else {
    // a box, or a block that tapers: eight corners
    const E = b.ends || [[b.a[1], b.b[1], 0], [b.a[1], b.b[1], 0]];
    const corner = (ix, iy, iz) => [ix ? b.b[0] : b.a[0], E[ix][iy], b.ends ? (iz ? E[ix][2] : -E[ix][2]) : (iz ? b.b[2] : b.a[2])];
    for (const [name, [ax, sign, ua, va]] of Object.entries(FACE_DEF)) {
      // (u runs the other way on the faces seen from the other side, so the texture reads right)
      const flip = name !== 'nx' && name !== 'pz' && (name === 'px' || name === 'nz');
      const P = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([uu, vv]) => {
        const i = [0, 0, 0];
        i[ax] = sign > 0 ? 1 : 0;
        i[ua] = flip ? 1 - uu : uu;
        i[va] = name === 'py' || name === 'ny' ? vv : 1 - vv;
        return corner(i[0], i[1], i[2]);
      });
      push(name, P, null, b.long === 'z' ? (va === 2 ? 'y' : 'x') : b.long ? (b.long === 'x' ? (ua === 0 ? 'x' : 'y') : (va === 1 ? 'y' : 'x')) : ua === 0 ? 'x' : 'y');
    }
  }
  // which way each faces, and how high in the piece it lies
  let lo = Infinity, hi = -Infinity;
  const C = [0, 0, 0];
  let nP = 0;
  for (const f of out) for (const p of f.P) { lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]); for (let i = 0; i < 3; i++) C[i] += p[i]; nP++; }
  for (let i = 0; i < 3; i++) C[i] /= nP;
  const T = (y) => (y - lo) / (hi - lo || 1);
  for (const f of out) {
    const P = f.P;
    let N = cross(sub(P[1], P[0]), sub(P[P.length > 4 ? 3 : 2], P[0]));
    const L = len(N) || 1;
    N = [N[0] / L, N[1] / L, N[2] / L];
    if (dot(N, sub(mid(P), C)) < 0) N = [-N[0], -N[1], -N[2]];
    f.N = N;
    if (f.name === 'side') { const a = N.map(Math.abs), i = a[1] > 0.9 ? 1 : a[2] >= a[0] ? 2 : 0; f.name = (N[i] >= 0 ? 'p' : 'n') + 'xyz'[i]; }
    if (f.uv) { f.t0 = 1; f.t1 = 0; if (Math.abs(N[1]) > 0.8) f.t0 = f.t1 = N[1] > 0 ? 1 : 0; } else { f.t0 = T((P[0][1] + P[1][1]) / 2); f.t1 = T((P[2][1] + P[3][1]) / 2); }
  }
  return out;
}

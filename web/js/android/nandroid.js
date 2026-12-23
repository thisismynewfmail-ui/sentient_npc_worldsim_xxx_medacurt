// The nandroid, whole: porcelain on chrome joints, built the way the best block-world figures are built.
//
// Her measure, in pixels: a head that is a cube of seven on a slender neck; shoulders six and a half wide; a bodice that stands
// out from them in slopes and is drawn in below; a waist of four and a half; hips of eight and a half, fuller behind; long
// legs that leave the hips at their full width, stand a little apart all the way down, and go in to the knee, out for the calf
// and in again to a narrow ankle and a pointed shoe; arms two wide.  Everything is flat planes that take the light whole -
// the curve is in how they are set - and is painted texel by texel (mat.js), the head twice as finely as the rest.
//
// What makes her a nandroid and nobody else is laid over that: the glowing eyes with a seam above each (face.js), the chrome
// showing at the knee, the blue shoes cut low in front, five petals on a band (clothes.js), and hair that was moulded: here
// it is a shell round the head, a pixel to a column, with thick flat locks laid over it, each cut off in steps (hair.js).
//
//   nanHead(S, H)  nanTorso(S)  nanArm(S, side)  nanLeg(S, side)      what heads.js, torso.js and limbs.js ask for
import { Shop, KIND, PAT, fin, shadeHex, mixHex, TAU, lerp, clamp, dense } from './shop.js';
import { buildHair } from './hair.js';

const POLY = { k: KIND.poly, gloss: 0.4 };
// a ring of a body: its half width, how far it reaches in front and behind
export const ring = (y, w, f, b, x = 0) => [y, w, (f + b) / 2, x, (b - f) / 2];
export const lit = (f, d) => ({ ...f, sh: (f.sh || 0) + d });

// ================================================================================================= the head: a cube, and a face cut in it
// where the eyes are set (face.js paints them there): the middle, half as wide and as high as they are; how near its edge a point is (1: on it)
export const EYE = { x: 1.86, y: 4.05, rx: 1.46, ry: 1.62 };
const inEye = (x, y) => Math.pow(Math.pow(Math.abs(Math.abs(x) - EYE.x) / EYE.rx, 2.5) + Math.pow(Math.abs(y - EYE.y) / EYE.ry, 2.5), 1 / 2.5);
// The face is a square plate, modelled as a block world models: in cells a quarter of a pixel wide, each standing at its own height.
// The eyes are stepped sockets with a rim round them and the glass at the bottom; a nose of two cells, cheeks, a lip.
// What it is painted with (face.js, 8 texels to a pixel) is laid straight on to all of it from in front.
const CELL = 0.25, NC = 30, PLATE = 0.34, SOCKET = -0.26;
function features(x, y, gone) {
  const a = Math.abs(x), E = inEye(x, y);
  if (a > 3.5 && (y > 7.5 || y < 0.5)) return null;                                                       // (the corners of the plate are nicked)
  if (E < 1) return gone && Math.sign(x) === gone ? -0.9 : SOCKET;
  if (E < 1.19) return y > EYE.y + 0.9 ? 0.16 : 0.1;
  if (a < 0.25 && y > 2.25 && y < 2.75) return 0.4; if (a < 0.25 && y > 2.75 && y < 3.5) return 0.18; if (a < 0.5 && y > 2.25 && y < 2.5) return 0.12;
  if (a < 0.5 && y > 1.0 && y < 1.25) return 0.08;
  if (Math.abs(a - 2.56) < 0.87 && Math.abs(y - 1.86) < 0.63 && !(Math.abs(a - 2.56) > 0.62 && Math.abs(y - 1.86) > 0.37)) return 0.08;
  return 0;
}
export function plate(K, k, f, ink, gone, height = features) {
  const half = NC * CELL / 2, X = (i) => half - i * CELL, Y = (j) => 4 + half - j * CELL, h = []; for (let j = -1; j <= NC; j++) { const r = []; for (let i = -1; i <= NC; i++) r.push(i < 0 || j < 0 || i >= NC || j >= NC ? -PLATE : height(X(i + 0.5), Y(j + 0.5), gone) ?? -PLATE); h.push(r); }
  const H = (i, j) => h[j + 1][i + 1], Z = (v) => -(4 + PLATE + v) * k, P = (x, y, z) => [x * k, y * k, z], g = { ...f, pat: [PAT.face, 0, 0, 0], glow: 0, paint: 0 }, uv = (x, y) => [0.5 - x / 8, 1 - y / 8];
  // the fronts of the cells, joined along each row where they stand level
  for (let j = 0; j < NC; j++) for (let i = 0; i < NC;) {
    const v = H(i, j); let e = i + 1; while (e < NC && H(e, j) === v) e++;
    if (v > -PLATE) { const a = X(i), b = X(e), t = Y(j), u = Y(j + 1), z = Z(v), d = gone && v < -0.5 ? { ...ink } : g; K.quad(P(a, t, z), P(b, t, z), P(b, u, z), P(a, u, z), d, [...uv(a, t), ...uv(b, t), ...uv(b, u), ...uv(a, u)]); }
    i = e;
  }
  // and the steps between them: what faces up takes the light, what faces down loses it, the inside of a socket is darker still
  const wall = (lo, hi, base) => { const deep = lo < -0.01 && lo > -PLATE + 0.001 || lo < -0.5; return deep ? { ...recolour(f, 0.62), sh: base - 0.12, paint: 0.5 } : { ...f, sh: base, paint: 0.5 }; };
  for (let i = -1; i < NC; i++) for (let j = 0; j < NC;) { const a = H(i, j), b = H(i + 1, j); if (a === b) { j++; continue; } let e = j + 1; while (e < NC && H(i, e) === a && H(i + 1, e) === b) e++; const x = X(i + 1), t = Y(j), u = Y(e), hi = Math.max(a, b), lo = Math.min(a, b), m = wall(lo, hi, -0.12); if (a > b) K.quad(P(x, t, Z(a)), P(x, t, Z(b)), P(x, u, Z(b)), P(x, u, Z(a)), m); else K.quad(P(x, t, Z(a)), P(x, t, Z(b)), P(x, u, Z(b)), P(x, u, Z(a)), m); j = e; }
  for (let j = -1; j < NC; j++) for (let i = 0; i < NC;) { const a = H(i, j), b = H(i, j + 1); if (a === b) { i++; continue; } let e = i + 1; while (e < NC && H(e, j) === a && H(e, j + 1) === b) e++; const y = Y(j + 1), l = X(i), r = X(e), hi = Math.max(a, b), lo = Math.min(a, b); K.quad(P(l, y, Z(a)), P(r, y, Z(a)), P(r, y, Z(b)), P(l, y, Z(b)), wall(lo, hi, a > b ? -0.42 : 0.26)); i = e; }
}
const recolour = (f, m) => ({ ...f, c: f.c.map((v) => v * m) });

export function nanHead(S, H) {
  const K = S.J('head'), g = S.g, q = S.f, d = S.d, k = 0.86 * (1 + g.head * 0.035), e = 4 * k, w = S.q > 1, P = q.s, gone = S.q <= 1 ? (S.seed % 2 ? 1 : -1) : 0, V = (x, y, z) => [x * k, y * k, z * k];
  Object.assign(H, { h: 8 * k, w: e, d: e, k, top: 8 * k, line: 6.4 * k, ear: 3.7 * k, square: 1, neck: 0.8, hat: { y: 7.3 * k, r: e, flat: 1 }, r: () => [e, e] });
  const ink = { ...fin(shadeHex(S.shellHex, 0.2), { k: KIND.porc, gloss: 0.05 }), paint: 0 }, black = { ...ink, c: [0.011, 0.009, 0.014] }, white = fin(mixHex(S.shellHex, '#ffffff', 0.45), { k: KIND.porc, gloss: 0.72 }), B = (x, y, z, a, b, c, f, o) => K.box(x * k, y * k, z * k, a * k, b * k, c * k, f, { ch: 0, ...o });
  // ---- the skull: a cube with its edges broken, darker toward the back of the jaw and under the hair (and, once it is open, what is in it)
  K.shade = (x, y, z) => 0.05 - 0.2 * clamp((z + e) / (2 * e)) - 0.16 * clamp(1 - y / (2.6 * k));
  if (!S.open) B(0, 4, 0, 8, 8, 8, lit(P, -0.02), { ch: 0.3 * k });
  else {
    const n = 3, s = 8 / n, z0 = -3.4, dz = 7.4 / n; let i = 0; B(0, 4, -3.72, 8, 8, 0.56, lit(P, -0.02), { ch: 0.2 * k, f: { back: q.d } });
    for (const side of [-1, 1]) for (let a = 0; a < n; a++) for (let c = 0; c < n; c++) S.plate(K, 40 + i++, side * 3.8 * k, s * (a + 0.5) * k, (z0 + dz * (c + 0.5)) * k, 0.4 * k, s * 0.97 * k, dz * 0.97 * k, lit(P, -0.02), { ch: 0.06, scar: false });
    for (let a = 0; a < n; a++) for (let c = 0; c < n; c++) { S.plate(K, 60 + i++, (-4 + s * (a + 0.5)) * k, s * (c + 0.5) * k, 3.8 * k, s * 0.97 * k, s * 0.97 * k, 0.4 * k, lit(P, -0.04), { ch: 0.06, scar: false }); S.plate(K, 60 + i++, (-4 + s * (a + 0.5)) * k, 7.8 * k, (z0 + dz * (c + 0.5)) * k, s * 0.97 * k, 0.4 * k, dz * 0.97 * k, P, { ch: 0.06, scar: false }); }
    B(0, 3.9, 0.5, 5.0, 5.0, 4.4, q.d, { ch: 0.3 }); B(0, 6.5, 0.3, 4.6, 0.28, 4.2, fin('#2f6a45', { k: KIND.paint, gloss: 0.4 })); B(0.6, 6.9, 0.3, 1.9, 0.5, 1.9, q.brass);
    for (const [x, z, c] of [[-1.4, 1.6, '#c9a24a'], [-1.4, 0.4, '#1c1c20'], [1.7, -0.9, '#1c1c20'], [0.2, 1.7, '#b83a2e']]) B(x, 6.85, z, 0.7, 0.4, 0.5, fin(c, { gloss: 0.4 }));
    for (const s2 of [-1, 1]) { B(s2 * EYE.x, EYE.y, -2.4, 2.3, 2.3, 1.8, q.bare, { ch: 0.2 }); B(s2 * 2.8, 3.4, 1.0, 0.4, 1.0, 2.6, q.brass); B(s2 * 2.4, 1.9, 0.2, 0.36, 2.4, 0.36, q.bare); }
    K.wires(1.4, 5.4 * k, 2.6 * k, 4, 2.2); if (S.q <= 1) K.wires(-1.8, 6.4 * k, 1.4 * k, 4, 2.6);
  }
  K.shade = null;
  // ---- the face: a shadow line all round it, the plate
  B(0, 4, -3.97, 7.74, 7.74, 0.14, ink); plate(K, k, P, ink, gone);
  const fz = -(4 + PLATE);
  for (const s of [-1, 1]) {
    // lashes: straight strokes that really stand out, fanned from the outer corner of the rim
    if (s !== gone || S.seed % 3) { const n = clamp(d.lash ?? 3, 2, 4); for (let i = 0; i < n; i++) { const t = i / (n - 1), a = 0.3 + t * 0.92, c = Math.cos(a), b = Math.sin(a), r = Math.pow(Math.pow(c, 2.5) + Math.pow(b, 2.5), -0.4) * 1.1, x = EYE.x + c * EYE.rx * r, y = EYE.y + b * EYE.ry * r, l = 1.12 - Math.abs(t - 0.5) * 0.36; K.push(s * x * k, y * k, (fz - 0.14) * k, 0, s * 0.24, s * (0.16 + t * 1.0)); K.box(s * l * 0.5 * k, 0, 0, l * k, 0.17 * k, 0.17 * k, black, { ch: 0 }); K.box(s * (l + 0.12) * k, 0.05 * k, 0, 0.3 * k, 0.1 * k, 0.1 * k, black, { ch: 0, r: [0, 0, s * 0.3] }); K.pop(); } }
    // the side of the head: the line of the jaw to its bearing, a panel let in behind the eye, a slot-headed screw at the temple
    const x = 4.0; B(s * (x + 0.02), 1.75, -1.2, 0.05, 0.11, 4.6, ink); B(s * (x + 0.02), 2.35, 1.1, 0.05, 1.3, 0.11, ink);
    B(s * (x + 0.08), 1.75, 1.5, 0.3, 1.25, 1.25, q.j, { ch: 0.24 * k }); B(s * (x + 0.24), 1.75, 1.5, 0.05, 0.7, 0.16, ink, { r: [0.5, 0, 0] });
    B(s * (x + 0.03), 6.1, -2.0, 0.14, 1.2, 1.9, lit(P, 0.06), { ch: 0.05 }); B(s * (x + 0.1), 6.1, -2.0, 0.12, 0.42, 0.42, q.j, { ch: 0.1 * k });
    // the ear: a cup, a ring of chrome, a cap - over the bearing if she has them to show, or just the bearing
    if (S.lost(90 + s)) { B(s * x, 3.9, 0.2, 0.24, 1.6, 1.6, q.d); continue; }
    if (d.ears) {
      B(s * (x + 0.2), 3.9, 0.2, 0.4, 2.5, 2.5, lit(white, -0.1), { ch: 0.36 * k }); B(s * (x + 0.42), 3.9, 0.2, 0.24, 1.8, 1.8, q.j, { ch: 0.32 * k }); B(s * (x + 0.58), 3.9, 0.2, 0.26, 1.3, 1.3, lit(white, 0.16), { ch: 0.26 * k }); B(s * (x + 0.74), 3.9, 0.2, 0.08, 0.5, 0.5, q.j);
      if (d.ears === 2 && w) { const jw = S.p.key === 'susannah' ? fin('#dcb45a', { k: KIND.chrome, gloss: 0.9 }) : fin('#f6f0f2', { k: KIND.porc, gloss: 0.95 }); B(s * (x + 0.46), 2.4, 0.2, 0.12, 0.7, 0.12, q.brass); B(s * (x + 0.46), 1.8, 0.2, 0.7, 0.84, 0.7, jw, { ch: 0.2 * k }); }
    } else { B(s * (x + 0.1), 3.9, 0.2, 0.3, 1.5, 1.5, q.j, { ch: 0.26 * k }); B(s * (x + 0.26), 3.9, 0.2, 0.18, 0.86, 0.86, lit(white, 0.1), { ch: 0.16 * k }); }
  }
  // behind: the plate the works are reached by, its four screws, and the socket she is charged at
  B(0, 4.2, 4.02, 4.0, 3.6, 0.3, lit(P, -0.12), { ch: 0.12 * k }); for (const x of [-1, 1]) for (const y of [-1, 1]) B(x * 1.62, 4.2 + y * 1.42, 4.18, 0.36, 0.36, 0.12, q.j, { ch: 0.06 * k }); B(0, 1.3, 4.04, 1.4, 1.0, 0.3, q.j, { ch: 0.14 * k }); B(0, 1.3, 4.18, 0.8, 0.5, 0.1, ink); void V;
  if (d.specs) specs(K, q.brass, k, w);
  buildHair(S, H, d.hair);
}
// wire spectacles that were never meant to come off: square, like everything here
function specs(K, f, k, both) {
  for (const s of [-1, 1]) {
    if (!both && s > 0) continue; const x = s * 1.9 * k, y = 3.95 * k, z = -4.72 * k, a = 1.72 * k, b = 1.72 * k, t = 0.16 * k;
    for (const [px, py, w, h] of [[x, y + b, a * 2, t], [x, y - b, a * 2, t], [x - a, y, t, b * 2], [x + a, y, t, b * 2]]) K.box(px, py, z, w + t, h, t, f, { ch: 0 });
    K.box(s * 4.3 * k, y + 0.8, -1.7 * k, t, t, 6.0 * k, f, { ch: 0 }); K.box(s * 3.95 * k, y + 0.8, z + 0.05, 0.8 * k, t, t, f, { ch: 0 });
  }
  K.box(0, 4.5 * k, -4.75 * k, 0.5 * k, 0.16 * k, 0.16 * k, f, { ch: 0 });
}

// ================================================================================================= the body
export function nanTorso(S) {
  const g = S.g, q = S.f, d = S.d, k = 1 + g.girth * 0.03, l = 1 + g.len * 0.025, v = g.figure * 0.12, H = [3.8 * l, 1.6 * l, 5.5 * l], w = S.q > 1;
  const R = (y, a, f, b) => ring(y * l, a * k, f * k, b * k), h = 1 + g.figure * 0.03, wa = 1 - g.figure * 0.03;
  const prof = { c: 0.32,
    chest: [R(5.5, 1.5, 1.0, 1.05), R(5.25, 2.6, 1.34, 1.42), R(4.85, 3.04, 1.6, 1.62), R(4.2, 3.2, 2.02, 1.74), R(3.55, 3.25, 2.62, 1.78), R(2.95, 3.22, 3.0 + v, 1.76), R(2.4, 3.1, 2.9 + v, 1.7), R(1.7, 2.86, 2.24, 1.6), R(0.9, 2.55 * wa, 1.74, 1.5), R(-0.02, 2.34 * wa, 1.54, 1.42)],
    spine: [R(1.62, 2.34 * wa, 1.54, 1.42), R(0.85, 2.24 * wa, 1.48, 1.38), R(-0.02, 2.44, 1.55, 1.52)],
    hips: [R(3.82, 2.44, 1.55, 1.52), R(3.2, 2.94 * h, 1.72, 1.92), R(2.4, 3.56 * h, 1.88, 2.44), R(1.5, 4.04 * h, 2.0, 2.8), R(0.6, 4.24 * h, 2.02, 2.86), R(-0.2, 3.9 * h, 1.9, 2.5), R(-0.85, 2.5, 1.5, 1.8), R(-1.25, 1.0, 0.8, 0.9)] };
  const C = S.J('chest'), P = S.J('spine'), I = S.J('hips');
  if (S.open) frame(S, H, l, k);
  C.shade = bodice(l); I.shade = (x, y, z) => 0.1 * clamp(y / 3) - 0.22 * clamp(-y) + (z > 1.4 ? 0.04 : 0);
  const line = { ...q.s, pat: S.seams(0, 0, 0.4) }, put = (K, r, salt) => K.lathe(S.open ? dense(r, 11) : r, line.pat ? line : q.s, { c: prof.c, hole: S.hole(5, 3, salt), bot: salt === 3, top: salt === 1 });
  put(C, prof.chest, 1); put(P, prof.spine, 2); put(I, prof.hips, 3); C.shade = I.shade = null;
  // the arm's socket: a dark cup in the side
  for (const s of [-1, 1]) C.box(s * 3.1 * k, 4.3 * l, 0, 0.5, 1.7, 1.9, q.dk, { ch: 0.4 });
  if (w) {
    // where the castings meet
    for (const [K, y, r] of [[P, H[1] - 0.1, prof.spine[0]], [I, H[0] - 0.12, prof.hips[0]]]) K.lathe([[y + 0.1, r[1] + 0.03, r[2] + 0.03, 0, r[4]], [y - 0.05, r[1] + 0.04, r[2] + 0.04, 0, r[4]]], q.ink, { c: prof.c });
  }
  if (d.cross && w) C.bits(['.##.', '####', '####', '.##.'], -1.4, 4.02 * l, -2.24 * k, 0.24, { '#': q.red }, { r: [-0.74, 0, 0] });
  if (d.flower && w) C.bits(['.#.#.', '#o#o#', '.#.#.'], -1.4, 4.02 * l, -2.24 * k, 0.24, { '#': fin('#6f8fd0', POLY), o: q.brass }, { r: [-0.74, 0, 0] });
  if (d.filigree && w) for (const s of [-1, 1]) for (const [x, y, z, a, b] of [[2.5, 1.5, -2.1, 0.16, 1.8], [2.1, 0.7, -1.7, 0.9, 0.16], [1.9, 2.6, -3.0, 1.3, 0.16]]) C.box(s * x * k, y * l, z * k, a, b, 0.14, q.brass, { ch: 0 });
  if (d.choker) { C.box(0, H[2] + 0.5, 0, 1.9, 0.4, 1.9, fin('#241c2a', { k: KIND.cloth, gloss: 0.3 }), { ch: 0.3 }); C.box(0, H[2] + 0.48, -1.0, 0.44, 0.5, 0.2, q.brass, { ch: 0.1 }); }
  if (d.key) {
    // a clockwork's key, in the small of the back
    C.push(0, 1.4 * l, 1.6 * k); C.box(0, 0, 0.5, 0.36, 0.36, 1.2, q.brass, { ch: 0 }); for (const s of [-1, 1]) { C.box(s * 0.85, 0.4, 1.1, 0.9, 0.26, 0.26, q.brass, { ch: 0 }); C.box(s * 0.85, -0.4, 1.1, 0.9, 0.26, 0.26, q.brass, { ch: 0 }); C.box(s * 1.25, 0, 1.1, 0.26, 1.0, 0.26, q.brass, { ch: 0 }); C.box(s * 0.32, 0, 1.1, 0.4, 1.0, 0.26, q.brass, { ch: 0 }); } C.pop();
  }
  return { hipsH: H[0], waistH: H[1], chestH: H[2], neckH: 0.95, neckR: 0.74 * k, collar: 0.86 * k, chestW: 6.4 * k, chestD: 3.6 * k, waistW: 4.5 * k, waistD: 3.0 * k, hipsW: 7.6, hipsD: 4.4, hipsZ: 0.3, bust: 0.3,
    sh: [3.16 * k, 4.35 * l, 0], hip: [2.24 * k, 0.05], prof };
}
// how the light lies on a bodice: on the slope that faces up; shade under the one that faces down, and in the arm's lee
export const bodice = (l = 1, d = 0) => (x, y, z) => { const t = y / l; return (z < -1.1 ? (t > 2.8 ? 0.16 : t > 2.2 ? 0.02 : -0.26 + 0.14 * clamp((1.6 - t) / 1.6)) : 0.02) + (t > 4.8 ? 0.14 : 0) - (Math.abs(x) > 2.7 && t < 4 ? 0.12 : 0) + d; };

// what is inside her, once she is open: a spine of plates, a cell, two pumps, the looms
function frame(S, H, l, k) {
  const q = S.f, C = S.J('chest'), P = S.J('spine'), I = S.J('hips');
  for (const [K, h] of [[I, H[0]], [P, H[1]], [C, H[2]]]) { K.box(0, h / 2, 0.3, 0.7, h, 0.7, q.d, { ch: 0 }); for (let y = 0.35; y < h; y += 0.8) K.box(0, y, 0.4, 1.6, 0.36, 1.2, q.bare, { ch: 0.06 }); }
  C.box(0, 2.9 * l, -0.7 * k, 3.0 * k, 2.4 * l, 1.8 * k, fin('#3a4048', { k: KIND.paint, gloss: 0.3 }), { ch: 0.14 }); C.box(0, 3.2 * l, -1.68 * k, 1.4, 0.7, 0.16, { ...q.g, glow: S.q > 0 ? 0.8 : 0 }, { ch: 0 });
  for (const s of [-1, 1]) {
    C.box(s * 2.1 * k, 2.8 * l, -0.2, 0.8, 2.2, 0.8, q.brass, { ch: 0.12 }); I.box(s * 1.7, H[0] * 0.3, 0.2, 1.6, 1.3, 1.6, q.bare, { ch: 0.2 });
    C.chain([[s * 2.1 * k, 1.6 * l, -0.4], [s * 1.4, 0.8, -1.0], [s * 0.6, -0.2, -0.6]], [0.28, 0.28], fin(s > 0 ? '#a8392c' : '#3a5fa0', { k: KIND.rubber, gloss: 0.3 })); P.chain([[s * 0.7, H[1], -0.6], [s * 1.05, H[1] * 0.5, -0.8], [s * 0.6, 0, -0.5]], [0.28, 0.28], fin(s > 0 ? '#a8392c' : '#d8b03a', { k: KIND.rubber, gloss: 0.3 }));
  }
}

// ================================================================================================= an arm: slim, a little fuller under the elbow
const U0 = 4.7, L0 = 4.1;
export function nanArm(S, side) {
  const g = S.g, q = S.f, d = S.d, ln = 1 + g.len * 0.03, gi = 1 + g.girth * 0.05, U = U0 * ln, L = L0 * ln, A = S.J('upper'), F = S.J('fore');
  const R = (r) => r.map(([y, w, z]) => [y * ln, w * gi, z * gi]), prof = { c: 0.32, u: R([[-0.45, 0.8, 0.9], [-0.95, 0.97, 1.08], [-2.0, 0.96, 1.06], [-3.2, 0.84, 0.93], [-4.3, 0.73, 0.82]]), f: R([[-0.4, 0.72, 0.8], [-1.0, 0.83, 0.94], [-1.8, 0.82, 0.92], [-2.9, 0.66, 0.73], [-3.8, 0.55, 0.61]]) };
  const gl = d.glove, gf = gl && fin(gl[1], { k: KIND.cloth, gloss: gl[0] === 'lace' ? 0.3 : 0.12, pat: gl[0] === 'work' ? [PAT.leather, 0, 0, 0] : null }), seam = S.seams(0, 0, 0.45);
  // ball joints, where a block has them: chrome at the shoulder, a pin of it at the elbow and the wrist
  A.box(side * 0.04, 0.16, 0, 1.95 * gi, 1.75, 2.15 * gi, q.j, { ch: 0.5 });
  A.shade = F.shade = (x, y, z) => (z < 0 ? 0.05 : -0.06) - (x * side < -0.4 ? 0.1 : 0);
  S.shell(A, prof.u, seam ? { ...q.s, pat: seam } : q.s, { c: prof.c, bone: 0.32, salt: 1, cap: true });
  F.box(0, 0, 0, 1.24 * gi, 0.9, 1.4 * gi, q.j, { ch: 0.3 });
  S.shell(F, prof.f, q.s, { c: prof.c, bone: 0.28, salt: 2, cap: true }); A.shade = F.shade = null;
  // (the one seam a maker leaves: down the back of the forearm)
  if (S.q > 1) { F.box(side * 0.84 * gi, -1.8 * ln, 0.3, 0.05, 1.8, 0.14, q.ink, { ch: 0 }); F.box(side * 0.84 * gi, -0.95 * ln, 0.5, 0.05, 0.14, 0.5, q.ink, { ch: 0 }); }
  if (d.filigree && w1(S)) for (let i = 0; i < 4; i++) { const y = -0.8 - i * 0.75, r = 0.82 * gi; F.box((i % 2 ? 1 : -1) * r * 0.5, y, -r * 1.14, r, 0.15, 0.08, q.brass, { ch: 0 }); F.box(side * r * 1.02, y - 0.3, 0, 0.08, 0.15, r * 1.3, q.brass, { ch: 0 }); }
  F.box(0, -L, 0, 0.92 * gi, 0.6, 1.02 * gi, q.j, { ch: 0.24 });
  if (gl) { F.lathe([[-L * 0.5, 0.96 * gi, 1.04 * gi], [-L * 0.62, 0.86 * gi, 0.94 * gi], [-L * 0.98, 0.66 * gi, 0.72 * gi]], gf, { c: prof.c, cap: true }); F.lathe([[-L * 0.46, 1.05 * gi, 1.14 * gi], [-L * 0.57, 0.98 * gi, 1.07 * gi]], lit(gf, 0.12), { c: prof.c, cap: true }); }
  const nail = gl ? null : [null, fin('#d8707c', { ...POLY, gloss: 0.7 }), null, q.a][g.hand[0]], H = nanHand(S, side, gl ? gf : q.s, nail);
  return { S, U, L, H: H[0], knuckle: H[1], prof, inset: 0.86 * gi, w: 2.0 * gi, d: 2.2 * gi };
}
const w1 = (S) => S.q > 1;

// a hand: a palm, four fingers of three pieces each, a thumb.  The palm faces her side, the thumb goes in front
export function nanHand(S, side, f, nail) {
  const K = S.J('hand'), F = S.J('fingers'), s = side || 1, L = [1.4, 1.58, 1.46, 1.18], lost = S.q <= 1 ? 2 : S.q === 2 ? 3 : -1;
  K.lathe([[-0.16, 0.34, 0.42], [-0.5, 0.36, 0.7], [-1.16, 0.34, 0.8], [-1.3, 0.28, 0.74]], f, { c: 0.3, cap: true });
  for (let i = 0; i < 4; i++) {
    const z = (i - 1.5) * 0.4; if (i === lost || (S.q <= 1 && i === 0)) { F.box(0, -0.2, z, 0.14, 0.4, 0.14, S.f.bare, { ch: 0 }); continue; }
    const g = lit(f, i % 2 ? -0.07 : 0.05), l = L[i]; F.push(0, 0, z, (i - 1.5) * -0.05, 0, 0); F.box(0, -l * 0.21, 0, 0.42, l * 0.42, 0.36, g, { ch: 0.05 });
    F.push(0, -l * 0.42, 0, 0, 0, -s * 0.12); F.box(0, -l * 0.15, 0, 0.38, l * 0.29, 0.33, lit(g, -0.06), { ch: 0.05 }); F.push(0, -l * 0.3, 0, 0, 0, -s * 0.12); F.box(0, -l * 0.13, 0, 0.34, l * 0.27, 0.3, g, { ch: 0.06 }); if (nail) F.box(s * 0.17, -l * 0.16, 0, 0.05, l * 0.15, 0.22, nail, { ch: 0 }); F.pop(); F.pop(); F.pop();
  }
  if (S.q > 0 || S.g.hand[1]) { K.push(0, -0.4, -0.66, 0.56, 0, 0); K.box(0, -0.34, -0.06, 0.42, 0.7, 0.42, f, { ch: 0.06 }); K.push(0, -0.68, -0.05, -0.26, 0, 0); K.box(0, -0.25, 0, 0.37, 0.52, 0.35, lit(f, -0.06), { ch: 0.06 }); K.pop(); K.pop(); }
  return [2.8, 1.28];
}

// ================================================================================================= a leg
// given as what the eye follows: where its inner edge is, its outer, its front and its back (from the body's middle line)
const A0 = 6.4, B0 = 7.0, X0 = 2.24;
export function nanLeg(S, side) {
  const g = S.g, q = S.f, d = S.d, ln = 1 + g.len * 0.03, gi = 1 + g.girth * 0.04, v = g.figure * 0.09, A = A0 * ln, B = B0 * ln, T = S.J('thigh'), N = S.J('shin'), s = side || 1;
  const R = (y, a, b, f, z) => ring(y * ln, (b - a) / 2 * gi, f * gi, z * gi, s * ((a + b) / 2 - X0));
  const prof = { c: 0.34,
    u: [R(1.35, 0.9, 3.7, 1.4, 1.8), R(0.5, 0.42, 4.2 + v, 1.86, 2.5), R(-0.5, 0.46, 4.27 + v, 1.98, 2.42), R(-1.6, 0.72, 4.16 + v, 1.98, 2.12), R(-2.8, 1.02, 3.9 + v * 0.7, 1.88, 1.78), R(-4.0, 1.22, 3.6 + v * 0.4, 1.68, 1.48), R(-5.1, 1.32, 3.36, 1.48, 1.26), R(-5.85, 1.34, 3.28, 1.42, 1.18)],
    f: [R(-0.55, 1.34, 3.26, 1.3, 1.16), R(-1.2, 1.26, 3.34, 1.22, 1.44), R(-2.1, 1.18, 3.42, 1.16, 1.78), R(-3.0, 1.22, 3.38, 1.1, 1.76), R(-4.0, 1.38, 3.18, 1.04, 1.42), R(-5.0, 1.56, 2.96, 0.96, 1.06), R(-5.9, 1.64, 2.86, 0.94, 0.94)] };
  const st = d.stock, sk = st ? fin(st[1], { k: KIND.cloth, gloss: 0.16, pat: st[0] === 'wool' ? [PAT.knit, 0, 0, 0] : null }) : null, up = (x, y, z) => (z < 0 ? 0.07 : -0.07) - (x * s < -0.5 ? 0.12 : 0), lo = (x, y, z) => up(x, y, z) + 0.06 * clamp(1 + y / 3), seam = S.seams(0, 0, 0.4), kx = s * (2.31 - X0) * gi;
  T.shade = (x, y, z) => up(x, y, z) - 0.12 * clamp(-(y + 4) / 2); N.shade = lo;
  S.shell(T, prof.u, seam ? { ...q.s, pat: seam } : q.s, { c: prof.c, bone: 0.5, salt: 1, cap: true });
  // the knee: a block of chrome between two edges of porcelain
  T.shade = N.shade = null;
  N.box(kx, 0.0, -0.06, 1.74 * gi, 1.4, 2.2 * gi, q.j, { ch: 0.42 });
  T.lathe([[-5.8 * ln, 1.0 * gi, 1.33 * gi, kx, -0.12], [-5.95 * ln, 1.0 * gi, 1.33 * gi, kx, -0.12]], q.ink, { c: prof.c, cap: true }); N.lathe([[-0.46 * ln, 1.0 * gi, 1.26 * gi, kx, -0.07], [-0.6 * ln, 1.0 * gi, 1.26 * gi, kx, -0.07]], q.ink, { c: prof.c, cap: true });
  N.shade = lo;
  S.shell(N, prof.f, st && st[0] !== 'sock' ? sk : q.s, { c: prof.c, bone: 0.4, salt: 2, cap: true });
  const over = (y0, y1, e) => dense(prof.f, 18).filter((r) => r[0] <= y0 * ln && r[0] >= y1 * ln).map((r) => [r[0], r[1] + e, r[2] + e, r[3], r[4]]);
  if (st && st[0] === 'sock') { N.lathe(over(-3.4, -6, 0.08), sk, { c: prof.c }); N.lathe(over(-3.2, -3.9, 0.16), lit(sk, 0.1), { c: prof.c, cap: true }); }
  if (st && st[0] === 'seam' && w1(S)) { const r = dense(prof.f, 8); for (let i = 0; i < r.length - 1; i++) { const a = r[i], b = r[i + 1]; N.quad([a[3] + 0.08, a[0], a[2] + a[4] + 0.02], [a[3] - 0.08, a[0], a[2] + a[4] + 0.02], [b[3] - 0.08, b[0], b[2] + b[4] + 0.02], [b[3] + 0.08, b[0], b[2] + b[4] + 0.02].map((x) => x), q.ink); } }
  if (d.filigree && w1(S)) for (let i = 0; i < 3; i++) N.box(kx + (i % 2 ? 0.45 : -0.45) * gi, (-1.4 - i * 0.9) * ln, -1.2 * gi, 1.0, 0.16, 0.1, q.brass, { ch: 0 });
  if (d.flower && w1(S)) for (const [x, y] of [[0.4, -1.4], [-0.35, -2.7]]) N.bits(['.#.', '#o#', '.#.'], kx + x, y * ln, -1.24 * gi, 0.2, { '#': fin('#6f8fd0', POLY), o: q.brass });
  N.shade = null;
  shoe(S, N, S.J('foot'), d.shoe, B, gi, s, q.a, prof.f);
  return { S, A, B, w: 4.0 * gi, shin: 2.2 * gi, prof, shoe: null, reshoe: (n, f, mat, type) => shoe(S, n, f, type || d.shoe, B, gi, s, mat, prof.f, 0.05), point: 0 };
}

// her shoes: the shaft cut to the leg and low in front, the foot on the ankle: narrow, coming to a point, a heel under it.  leg: the
// outline of the shin it goes over; e: over another
export function shoe(S, N, K, type, B, gi, s, f, leg, e = 0) {
  const q = S.f, up = lit(f, 0.14), dn = lit(f, -0.18), wood = type === 'clog', m = wood ? q.wood : f, ink = q.ink, x = leg[leg.length - 1][3] || 0, w = 0.74 * gi + e;
  const F = (z1, z0, a1, a0, b1, b0, w1b, w0, ff, o = {}) => K.hexa([[x - w1b, b1, z1], [x + w1b, b1, z1], [x - w1b, a1, z1], [x + w1b, a1, z1], [x - w0, b0, z0], [x + w0, b0, z0], [x - w0, a0, z0], [x + w0, a0, z0]], ff, { ch: 0.05, ...o });      // (from z1, the toe's side, to z0: tops a, soles b)
  const point = type === 'point' || type === 'ballet', boot = ['button', 'boot', 'gogo', 'skate'].includes(type), heel = type === 'heel' ? 1.2 : type === 'wedge' ? 1.0 : ['flat', 'slipper', 'ballet', 'trainer', 'flipper', 'skate'].includes(type) ? 0.16 : type === 'oxford' || type === 'gogo' ? 0.55 : type === 'boot' ? 0.7 : boot ? 0.55 : wood ? 0.5 : 0.6;
  // the shaft
  const top = -B + (point ? 3.1 : type === 'boot' ? 5.0 : boot ? 4.2 : type === 'trainer' ? 1.9 : 2.3), lip = point ? 1.0 : boot ? 0 : 0.6, cut = (a) => (Math.cos(a) > 0.7 ? -lip : Math.cos(a) > 0 ? -lip * 0.6 : Math.cos(a) > -0.7 ? -lip * 0.16 : 0.16), D = dense(leg, 40), n = 5, rs = [];
  for (let i = 0; i <= n; i++) { const y = lerp(top, -B + 1.2, i / n), r = D.reduce((a, b) => (Math.abs(b[0] - y) < Math.abs(a[0] - y) ? b : a)); rs.push([y, r[1] + 0.07 + e, r[2] + 0.07 + e, r[3], r[4]]); }
  N.lathe(rs, (u, v) => lit(f, 0.05 - v * 0.1), { c: 0.34, disp: (a, t) => [1, cut(a) * (1 - t) ** 2] });
  if (!e && S.q > 1) { const r = rs[0]; N.lathe([[r[0] + 0.05, r[1] + 0.03, r[2] + 0.03, r[3], r[4]], [r[0] - 0.07, r[1] + 0.03, r[2] + 0.03, r[3], r[4]]], point ? lit(f, 0.24) : ink, { c: 0.34, disp: (a) => [1, cut(a)] }); }
  // the foot, from the toe back: its top falls away from the ankle in three slopes, its sole rises to the heel
  const toe = point ? [0.2, 3.5, 0.34] : type === 'heel' || type === 'pump' || type === 'wedge' ? [0.3, 3.2, 0.42] : type === 'boot' ? [0.66, 2.9, 0.8] : type === 'trainer' || type === 'skate' ? [0.7, 3.0, 0.76] : [0.56, 2.9, 0.6], ba = 0.88 * gi + e, tf = { top: wood ? lit(m, 0.12) : up, bottom: dn }, h1 = 0.1 + heel * 0.24;
  F(-toe[1] - e, -2.3, toe[2] + e, 0.8 + e, 0.02, 0, toe[0] * gi + e, ba * 0.86, m, { f: tf }); F(-2.32, -1.2, 0.8 + e, 1.24 + e, 0, 0, ba * 0.86, ba, m, { f: tf }); F(-1.22, -0.35, 1.24 + e, 1.66 + e, 0, h1, ba, ba * 0.92, m, { f: tf }); F(-0.37, 0.98 * gi + e, 1.66 + e, 1.72 + e, h1, heel, ba * 0.92, w, m, { f: tf });
  if (heel > 0.2) K.box(x, heel / 2 - 0.02, 0.56 * gi, type === 'heel' ? 0.56 : w * 1.7, heel + 0.04, type === 'heel' ? 0.56 : 0.86, wood ? m : e ? dn : lit(ink, -0.1), { ch: 0.05, b: type === 'heel' ? [0.66, 0.66] : [0.88, 0.86], tz: 0.08 });
  if (!e) F(-toe[1] * 0.98, -1.2, 0.1, 0.12, -0.02, -0.02, toe[0] * gi + 0.04, ba + 0.02, wood ? dn : ink, { ch: 0 });
  const R0 = rs[0], lite = q.lite;
  if (type === 'wedge') F(-1.6, 1.0 * gi, 0.2, 1.2, 0, 0, ba * 0.92, w * 0.96, lit(q.s2, 0.05), { ch: 0 });
  if (type === 'boot') { K.box(x, 0.14, -0.9, ba * 2.06 + e, 0.28, 4.1, q.rub, { ch: 0 }); N.box(x, -B + 2.2, -w * 1.24 - 0.02, 0.9, 0.24, 0.12, q.brass, { ch: 0 }); N.lathe([[-B + 2.34, w * 1.12, w * 1.2, x], [-B + 2.06, w * 1.12, w * 1.2, x]], ink, { c: 0.34 }); }
  if (type === 'gogo') N.lathe([[top + 0.04, rs[0][1] + 0.06, rs[0][2] + 0.06, rs[0][3], rs[0][4]], [top - 0.3, rs[0][1] + 0.06, rs[0][2] + 0.06, rs[0][3], rs[0][4]]], q.s2, { c: 0.34 });
  if (type === 'trainer' || type === 'skate') { K.box(x, 0.2, -1.0, ba * 2.1 + e, 0.4, 4.3, lite, { ch: 0.05 }); for (const sx of [-1, 1]) K.box(x + sx * (ba + 0.03), 0.9, -0.9, 0.08, 0.3, 1.5, lite, { ch: 0, r: [0.3, 0, 0] }); for (let i = 0; i < 3; i++) K.box(x, 1.42 - i * 0.16, -0.95 - i * 0.38, 0.8, 0.08, 0.16, lite, { ch: 0, r: [-0.38, 0, 0] }); }
  if (type === 'skate') for (const z of [0.7, -0.5, -1.7]) { K.box(x, -0.02, z, 0.5, 0.8, 0.8, q.a, { ch: 0.2 }); K.box(x, -0.02, z, 0.54, 0.24, 0.24, q.bare, { ch: 0 }); }
  if (type === 'flipper') for (let i = 0; i < 3; i++) F(-6.0 + Math.abs(i - 1) * 0.6, -2.4, 0.1, 0.5, 0, 0, 0.42, 0.36, i % 2 ? lit(q.a, -0.05) : q.a, { ch: 0 }), void 0;
  if (type === 'flipper') K.hexa([[-1.7, 0.02, -5.6], [1.7, 0.02, -5.6], [-1.6, 0.14, -5.6], [1.6, 0.14, -5.6], [-0.8, 0.05, -2.4], [0.8, 0.05, -2.4], [-0.8, 0.4, -2.4], [0.8, 0.4, -2.4]].map((p) => [p[0] * gi + x, p[1], p[2]]), f, { ch: 0 });
  if (type === 'ballet') for (const y of [0.35, 1.15, 1.95]) N.lathe(dense(leg, 40).filter((r) => r[0] <= top + y + 0.12 && r[0] >= top + y - 0.14).map((r) => [r[0], r[1] + 0.06, r[2] + 0.06, r[3], r[4]]), lit(f, 0.1), { c: 0.34, disp: (a) => [1, Math.sin(a) * 0.3] });
  if (type === 'mary') { K.box(x, 1.42, -0.95, ba * 2 + 0.12, 0.26, 0.36, dn, { ch: 0, r: [-0.36, 0, 0] }); K.box(x + s * (ba + 0.04), 1.38, -0.95, 0.1, 0.26, 0.26, q.brass, { ch: 0 }); }
  if (type === 'oxford') for (let i = 0; i < 3; i++) K.box(x, 1.44 - i * 0.15, -0.95 - i * 0.36, 0.7, 0.07, 0.12, q.lite, { ch: 0, r: [-0.38, 0, 0] });
  if (boot) for (let i = 0; i < 5; i++) { const y = -B + 1.6 + i * 0.52, r = D.reduce((a, b) => (Math.abs(b[0] - y) < Math.abs(a[0] - y) ? b : a)); N.box(r[3] + s * (r[1] + 0.1 + e), y, -0.3, 0.08, 0.17, 0.17, q.lite, { ch: 0 }); }
  if (type === 'slipper') K.box(x, 0.94, -2.3, 0.5, 0.3, 0.5, q.lite, { ch: 0.1 });
  void R0;
}
void TAU; void lerp; void Shop; void shadeHex;

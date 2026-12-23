// The fembots: the same workshop's figure in another trade's hands.  Where a nandroid is a doll in porcelain, a fembot is a grown
// woman's figure in moulded panels - and you can see how it is done: a dark pleated waist between two shells, caps over the
// shoulders, a bearing at the hip, a neck with the works showing.  Her measure: a head a fifth smaller than a nandroid's on a
// body as tall as a person's, shoulders as wide as she needs, long legs; nothing about her is a toy's.
//
// Every one of them is painted for what she was sold to do, and none like another (designs.js; LOOKS below lays the paint on):
// an air hostess's enamel jacket, a violin's varnish, a stunt double's numbers, a switchboard girl's teal.  The faces are cut
// in cells like a nandroid's (nandroid.js plate) to a person's proportions: a brow, set-in eyes, a nose, cheekbones, a mouth, a jaw.
//
//   femHead(S, H)  femTorso(S)  femArm(S, side)  femLeg(S, side)
import { KIND, PAT, fin, shadeHex, mixHex, clamp, dense, TAU } from './shop.js';
import { packed } from './kit.js';
import { buildHair, bow } from './hair.js';
import { plate, lit, ring, nanHand, shoe, bodice } from './nandroid.js';
import { band } from './limbs.js';
import * as LV from './livery.js';

const POLY = { k: KIND.poly, gloss: 0.4 }, paint = (hex, o = {}) => fin(hex, { k: KIND.paint, gloss: 0.5, ...o }), glow = (f, g = 0.9) => ({ ...f, glow: g });

// ================================================================================================= the head
// the face's cells.  a: from the middle line; y: up from the chin
const SOCK = -0.14;
export const FEYE = { x: 1.66, y: 4.35, rx: 1.12, ry: 0.72 };
function jaw(a, y) { return (y < 0.5 && a > 1.75) || (y < 0.75 && a > 2.25) || (y < 1.25 && a > 2.75) || (y < 2.0 && a > 3.25) || (a > 3.5 && y > 7.5); }
const FACES = {
  // (eyes a person's size, in a person's place)
  person(x, y, gone) {
    const a = Math.abs(x), ex = Math.abs(a - FEYE.x), ey = y - FEYE.y; if (jaw(a, y)) return null;
    if (ex < 1.25 && ey > -0.75 && ey < 0.75 && !(ex > 1.0 && Math.abs(ey) > 0.5)) return gone && Math.sign(x) === gone ? -0.8 : SOCK;
    if (ex < 1.3 && ey >= 0.75 && ey < 1.25) return 0.14; if (ex < 1.0 && ey >= 1.25 && ey < 1.5) return 0.06;            // the brow, over them
    if (a < 0.25 && y > 3.25 && y < 5.0) return 0.16; if (a < 0.25 && y > 2.5 && y < 3.25) return y < 3.0 ? 0.46 : 0.32; if (a < 0.5 && y > 2.5 && y < 2.75) return 0.2;       // the nose
    if (a > 1.5 && a < 3.0 && y > 2.75 && y < 3.5 && !(a < 1.75 && y > 3.25)) return 0.09;                                      // the cheekbone
    if (a < 0.75 && y > 1.5 && y < 1.75) return 0.12; if (a < 0.5 && y > 1.0 && y < 1.5) return 0.16; if (a < 0.75 && y > 1.25 && y < 1.5) return 0.1;                         // lips
    if (a < 0.75 && y > 0.25 && y < 0.75) return 0.1; if (a < 0.25 && y > 1.75 && y < 2.25) return -0.03;
    return 0;
  },
  // two lenses in square housings
  lens(x, y, gone) {
    const a = Math.abs(x), r = Math.max(Math.abs(a - FEYE.x), Math.abs(y - FEYE.y)), cut = Math.abs(a - FEYE.x) + Math.abs(y - FEYE.y); if (jaw(a, y)) return null;
    if (r < 0.75 && cut < 1.25) return gone && Math.sign(x) === gone ? -0.8 : -0.1; if (r < 1.25 && cut < 2.0) return 0.26;
    return FACES.person(x, y > 3.4 && y < 6 && a > 0.3 ? 3.45 : y, 0) ?? null;
  },
  // a band of dark glass standing out from the face
  visor(x, y) { const a = Math.abs(x); if (jaw(a, y)) return null; if (y > 3.5 && y < 5.25) return y < 3.75 && a < 0.5 ? 0.1 : 0.3; if (y >= 5.25 && y < 5.5) return 0.38; return y > 3.2 ? 0 : FACES.person(x, y, 0); },
  // nothing but a plane, with a crease where the brow would be
  blank(x, y) { const a = Math.abs(x); if (jaw(a, y)) return null; return y > 5.25 && y < 5.5 ? 0.05 : 0; },
};
export function femHead(S, H) {
  const K = S.J('head'), g = S.g, q = S.f, d = S.d, k = 0.8 * (1 + g.head * 0.03), e = 4 * k, w = S.q > 1, F = d.face, gone = S.q <= 1 ? (S.seed % 2 ? 1 : -1) : 0, own = d.faceOf ? fin(d.faceOf, { k: q.s.k, gloss: q.s.gloss }) : q.s, back = d.hood ? q.s2 : own;
  const B = (x, y, z, a, b, c, f, o) => K.box(x * k, y * k, z * k, a * k, b * k, c * k, f, { ch: 0, ...o }), ink = { ...fin(shadeHex(S.shellHex, 0.16), { k: KIND.paint, gloss: 0.1 }), paint: 0 };
  Object.assign(H, { h: 8 * k, w: e, d: e, k, top: 8 * k, line: 6.4 * k, ear: 3.9 * k, square: 1, neck: 0.95, hat: { y: 7.3 * k, r: e, flat: 1 }, r: () => [e, e] });
  // ---- the skull: a cube, its lower edges cut back toward the jaw, a crest line, plates at the temples and behind
  K.shade = (x, y, z) => 0.06 - 0.22 * clamp((z + e) / (2 * e)) - 0.2 * clamp(1 - y / (2.4 * k));
  if (!S.open) { B(0, 4.75, 0, 8, 6.5, 8, back, { ch: 0.26 * k }); K.hexa([[-2.7, 0.1, -3.5], [2.7, 0.1, -3.5], [-4, 1.6, -4], [4, 1.6, -4], [-2.9, 0.3, 2.9], [2.9, 0.3, 2.9], [-4, 1.6, 4], [4, 1.6, 4]].map((p) => p.map((v) => v * k)), back, { ch: 0.16 * k }); }
  else {
    const n = 3, s = 8 / n; let i = 0; B(0, 4, -3.7, 8, 8, 0.6, back, { ch: 0.2 * k, f: { back: q.d } });
    for (const side of [-1, 1]) for (let a = 0; a < n; a++) for (let c = 0; c < n; c++) S.plate(K, 40 + i++, side * 3.8 * k, s * (a + 0.5) * k, (-3.4 + 7.4 / n * (c + 0.5)) * k, 0.4 * k, s * 0.97 * k, 7.4 / n * 0.97 * k, back, { ch: 0.06, scar: false });
    for (let a = 0; a < n; a++) for (let c = 0; c < n; c++) { S.plate(K, 60 + i++, (-4 + s * (a + 0.5)) * k, s * (c + 0.5) * k, 3.8 * k, s * 0.97 * k, s * 0.97 * k, 0.4 * k, back, { ch: 0.06, scar: false }); S.plate(K, 60 + i++, (-4 + s * (a + 0.5)) * k, 7.8 * k, (-3.4 + 7.4 / n * (c + 0.5)) * k, s * 0.97 * k, 0.4 * k, 7.4 / n * 0.97 * k, back, { ch: 0.06, scar: false }); }
    B(0, 3.9, 0.5, 5.0, 5.0, 4.4, q.d, { ch: 0.3 }); B(0, 6.5, 0.3, 4.6, 0.28, 4.2, fin('#2f6a45', { k: KIND.paint, gloss: 0.4 })); B(0.6, 6.9, 0.3, 1.9, 0.5, 1.9, q.brass); for (const s2 of [-1, 1]) { B(s2 * FEYE.x, FEYE.y, -2.4, 2.0, 1.8, 1.8, q.bare, { ch: 0.2 }); B(s2 * 2.6, 2.0, 0.2, 0.36, 2.4, 0.36, q.bare); } K.wires(1.4, 5.4 * k, 2.6 * k, 4, 2.2);
  }
  K.shade = null;
  // ---- the face, on the front of it
  const mask = F === 'visor' ? FACES.visor : F === 'dots' ? FACES.blank : F === 'lens' ? FACES.lens : FACES.person;
  K.hexa([[-2.5, 0.12, -4.05], [2.5, 0.12, -4.05], [-3.88, 7.88, -4.05], [3.88, 7.88, -4.05], [-2.5, 0.12, -3.9], [2.5, 0.12, -3.9], [-3.88, 7.88, -3.9], [3.88, 7.88, -3.9]].map((p) => p.map((v) => v * k)), ink, { ch: 0 }); B(0, 4.7, -3.97, 7.74, 6.3, 0.14, ink);
  plate(K, k, F === 'dots' ? { ...own, gloss: 1 } : own, ink, gone, mask);
  if (F === 'lens') for (const s of [-1, 1]) { if (s === gone) continue; for (const [x, y, a, b] of [[0, 1.02, 1.5, 0.2], [0, -1.02, 1.5, 0.2], [1.02, 0, 0.2, 1.5], [-1.02, 0, 0.2, 1.5]]) B(s * FEYE.x + x, FEYE.y + y, -4.66, a, b, 0.14, q.j); }
  // lashes: a line that stands out at the corner of the eye, on those who were given them
  if (F === 'manneq' && w) for (const s of [-1, 1]) { if (s === gone) continue; K.push(s * (FEYE.x + 1.1) * k, (FEYE.y + 0.42) * k, -4.5 * k, 0, s * 0.3, s * 0.42); K.box(s * 0.34 * k, 0, 0, 0.7 * k, 0.12 * k, 0.12 * k, { ...ink, c: [0.011, 0.009, 0.014] }, { ch: 0 }); K.pop(); }
  // ---- the sides: the line of the mask, a bearing for the jaw, whatever she hears with
  const ear = d.ear; for (const s of [-1, 1]) {
    B(s * 4.02, 1.5, -1.0, 0.05, 0.1, 4.6, ink); B(s * 4.02, 4.6, -2.9, 0.05, 6.0, 0.1, ink); B(s * 4.06, 1.9, 1.3, 0.2, 0.9, 0.9, q.j, { ch: 0.16 * k });
    if (S.lost(90 + s)) { B(s * 4, 3.9, 0.3, 0.24, 1.4, 1.4, q.d); continue; }
    if (ear === 'phone' && s < 0) { B(s * 4.3, 3.9, 0.3, 0.6, 2.3, 2.3, q.s2, { ch: 0.24 * k }); B(s * 4.64, 3.9, 0.3, 0.12, 1.4, 1.4, { ...q.d, pat: [PAT.perf, 0.6, 0.3, 0] }); K.chain([[s * 4.4, 3.0, -0.4], [s * 4.5, 1.6, -2.2], [s * 3.4, 1.1, -4.2], [s * 1.9, 1.2, -5.0]].map((p) => p.map((v) => v * k)), [0.16, 0.16], q.bare, { up: [0, 1, 0] }); B(s * 1.7, 1.2, -5.05, 0.6, 0.5, 0.4, q.dk); }
    else if (ear === 'fin') for (let i = 0; i < 3; i++) K.hexa([[0, 0, 0], [0.24, 0, 0], [0, 0.5, 0], [0.24, 0.5, 0], [0.5, 0.5 + i * 0.4, 2.6 - i * 0.3], [0.74, 0.5 + i * 0.4, 2.6 - i * 0.3], [0.5, 1.0 + i * 0.5, 2.6 - i * 0.3], [0.74, 1.0 + i * 0.5, 2.6 - i * 0.3]].map((p) => [s * (4.0 + p[0]) * k, (3.0 + i * 0.9 + p[1]) * k, (p[2] - 0.6) * k]).reduce((a, p, j) => { a[s > 0 ? j : j ^ 1] = p; return a; }, []), i === 1 ? q.a : q.s2, { ch: 0 });
    else if (ear === 'wing') { B(s * 4.2, 3.9, 0.2, 0.4, 1.9, 1.9, q.s2, { ch: 0.2 * k }); for (let i = 0; i < 4; i++) B(s * (4.45 + i * 0.12), 4.4 + i * 0.7, 1.5 + i * 0.25, 0.22, 0.6, 3.4 - i * 0.2, i % 2 ? lit(q.a, -0.1) : q.a, { r: [-0.42, 0, 0] }); }
    else if (ear === 'pearl') { B(s * 4.08, 3.9, 0.3, 0.2, 1.2, 1.2, q.j, { ch: 0.2 * k }); B(s * 4.3, 2.9, 0.2, 0.7, 0.8, 0.7, fin('#f6f0f2', { k: KIND.porc, gloss: 0.95 }), { ch: 0.2 * k }); }
    else if (ear === 'ring') { B(s * 4.08, 3.9, 0.3, 0.2, 1.2, 1.2, q.j, { ch: 0.2 * k }); for (const [y, z, b, c] of [[2.9, 0.3, 0.16, 1.1], [1.8, 0.3, 0.16, 1.1], [2.35, -0.2, 1.1, 0.16], [2.35, 0.8, 1.1, 0.16]]) B(s * 4.3, y, z, 0.16, b, c, q.a); }
    else if (ear !== 'none') { B(s * 4.16, 3.9, 0.3, 0.36, 1.9, 1.9, q.s2, { ch: 0.24 * k }); B(s * 4.38, 3.9, 0.3, 0.14, 1.1, 1.1, q.j, { ch: 0.14 * k }); B(s * 4.47, 3.9, 0.3, 0.08, 0.5, 0.5, glow(q.g, 0.7)); }
    else B(s * 4.06, 3.9, 0.3, 0.16, 1.0, 1.0, q.j, { ch: 0.14 * k });
  }
  B(0, 3.6, 4.02, 3.6, 3.8, 0.26, lit(back, -0.1), { ch: 0.12 * k }); for (let i = 0; i < 4; i++) B(0, 2.4 + i * 0.7, 4.18, 2.4, 0.26, 0.1, q.dk);
  if (w && S.lv && S.lv.brand) LV.logo(K, S, S.lv.logo, 0, 6.6 * k, 4.12 * k, 1.5 * k, { r: [0, Math.PI, 0], on: shadeHex(S.shellHex, 1) });
  buildHair(S, H, d.hair);
}

// ================================================================================================= the body
export function femTorso(S) {
  const g = S.g, q = S.f, d = S.d, k = 1 + g.girth * 0.03, l = 1 + g.len * 0.025, v = g.figure * 0.1, H = [4.0 * l, 1.7 * l, 5.9 * l], w = S.q > 1, L = LOOKS[S.p.key] || {};
  const R = (y, a, f, b) => ring(y * l, a * k, f * k, b * k), h = 1 + g.figure * 0.025, wa = 1 - g.figure * 0.025;
  const prof = { c: 0.28,
    chest: [R(5.9, 1.5, 1.05, 1.1), R(5.62, 2.86, 1.42, 1.5), R(5.15, 3.42, 1.72, 1.76), R(4.4, 3.6, 2.12, 1.88), R(3.7, 3.64, 2.72, 1.9), R(3.05, 3.58, 3.06 + v, 1.86), R(2.45, 3.42, 2.92 + v, 1.8), R(1.7, 3.12, 2.3, 1.72), R(0.8, 2.8 * wa, 1.88, 1.62), R(-0.02, 2.62 * wa, 1.72, 1.56)],
    spine: [R(1.72, 2.4 * wa, 1.56, 1.42), R(0.9, 2.3 * wa, 1.5, 1.36), R(-0.02, 2.46, 1.56, 1.5)],
    hips: [R(4.02, 2.66, 1.72, 1.66), R(3.3, 3.06 * h, 1.84, 2.0), R(2.5, 3.6 * h, 1.98, 2.46), R(1.6, 3.98 * h, 2.06, 2.78), R(0.7, 4.12 * h, 2.06, 2.8), R(-0.1, 3.82 * h, 1.94, 2.46), R(-0.8, 2.5, 1.52, 1.8), R(-1.2, 1.0, 0.8, 0.9)] };
  const C = S.J('chest'), P = S.J('spine'), I = S.J('hips'), D = { S, q, C, P, I, l, k, H, w, prof };
  // the works: a column of plates; and what shows of it between the two shells - pleats of dark rubber, a chrome collar at each end
  for (const [K, hh] of [[I, H[0]], [P, H[1]], [C, H[2]]]) K.box(0, hh / 2, 0.2, 1.2, hh, 1.0, q.d, { ch: 0 });
  for (let i = 0; i < 4; i++) { const y = H[1] * (0.93 - i * 0.24), r = prof.spine[1], e = i % 2 ? -0.1 : 0.06; P.lathe([[y, r[1] + e, r[2] + e, 0, r[4]], [y - H[1] * 0.23, r[1] + e - 0.05, r[2] + e - 0.05, 0, r[4]]], i % 2 ? q.dk : q.rub, { c: 0.28, cap: true }); }
  if (S.open) { C.box(0, 2.9 * l, -0.7 * k, 3.4 * k, 2.6 * l, 2.0 * k, paint('#3a4048'), { ch: 0.14 }); C.box(0, 3.2 * l, -1.78 * k, 1.6, 0.8, 0.16, { ...q.g, glow: S.q > 0 ? 0.8 : 0 }, { ch: 0 }); for (const s of [-1, 1]) { C.box(s * 2.4 * k, 2.8 * l, -0.2, 0.9, 2.4, 0.9, q.brass, { ch: 0.12 }); I.box(s * 1.8, H[0] * 0.3, 0.2, 1.8, 1.4, 1.8, q.bare, { ch: 0.2 }); C.chain([[s * 2.3 * k, 1.6 * l, -0.4], [s * 1.5, 0.8, -1.0], [s * 0.6, -0.2, -0.6]], [0.28, 0.28], fin(s > 0 ? '#a8392c' : '#3a5fa0', { k: KIND.rubber, gloss: 0.3 })); } }
  // the two shells
  C.shade = bodice(l * 1.07); I.shade = (x, y, z) => 0.1 * clamp(y / 3) - 0.22 * clamp(-y) + (z > 1.4 ? 0.04 : 0);
  const base = L.torso === 'glass' ? { ...q.s, k: KIND.glass, glow: 0.16 } : q.s, put = (K, r, salt) => K.lathe(S.open ? dense(r, 11) : r, base, { c: prof.c, hole: S.hole(5, 3, salt), bot: true, top: true });
  put(C, prof.chest, 1); put(I, prof.hips, 3);
  D.over = (K, r, y1, y0, e, f, o = {}) => { const s = dense(r, 22).filter((x) => x[0] <= y1 * l + 1e-3 && x[0] >= y0 * l - 1e-3).map((x) => [x[0], x[1] + e, x[2] + e, x[3], x[4]]); if (s.length > 1) K.lathe(s, f, { c: prof.c, hole: S.hole(5, 3, o.salt || 7), ...o }); };
  D.chest = (y1, y0, e, f, o) => D.over(C, prof.chest, y1, y0, e, f, o); D.hips = (y1, y0, e, f, o) => D.over(I, prof.hips, y1, y0, e, f, o);
  D.front = (r, y, e = 0) => { const s = dense(r, 40).reduce((a, b) => (Math.abs(b[0] - y * l) < Math.abs(a[0] - y * l) ? b : a)); return { y: s[0], z: -(s[2] + e) + (s[4] || 0), w: s[1], b: s[2] + (s[4] || 0) + e }; };
  D.slope = (r, y) => { const a = D.front(r, y + 0.4), b = D.front(r, y - 0.4); return -Math.atan2(a.z - b.z, a.y - b.y); };          // (how a plate on the front lies)
  // a picture on the breast (x to her left), on the back; words
  D.badge = (name, x, y, wd, o = {}) => { const f = D.front(prof.chest, y, o.e ?? 0.1), rx = D.slope(prof.chest, y); LV.logo(C, S, name, x * k, f.y, f.z + Math.max(0, Math.abs(x) - 1.6) * 0.1, wd, { r: [rx, 0, 0], ...o }); };
  D.back = (name, y, wd, o = {}) => { const f = D.front(prof.chest, y, 0.05); LV.logo(C, S, name, 0, f.y, f.b + 0.05, wd, { r: [0, Math.PI, 0], ...o }); };
  D.say = (str, y, hh, hex, o = {}) => { const f = D.front(prof.chest, y, 0.06); C.push(o.x || 0, f.y, o.back ? f.b + 0.04 : f.z, o.back ? 0 : D.slope(prof.chest, y), o.back ? Math.PI : 0, 0); LV.text(C, str, 0, 0, 0, hh, hex); C.pop(); };
  // what every one of them has: a bearing at each hip, sockets for the arms, a spine of plates down the back, screws, vents under the arm
  for (const s of [-1, 1]) {
    C.box(s * 3.46 * k, 4.6 * l, 0, 0.5, 1.9, 2.1, q.dk, { ch: 0.4 }); I.box(s * 4.0 * h * k, 1.2 * l, 0.36, 0.34, 1.7, 1.7, lit(q.s2, 0.04), { ch: 0.24 }); I.box(s * 4.2 * h * k, 1.2 * l, 0.36, 0.14, 0.9, 0.9, q.j, { ch: 0.14 });
    if (w) { for (let i = 0; i < 3; i++) C.box(s * (3.08 - i * 0.12) * k, (2.0 - i * 0.42) * l, 0.2, 0.26, 0.18, 1.4, q.dk, { ch: 0 }); S.screw(C, s * 2.5 * k, 5.3 * l, -1.52 * k, 0.16); }
  }
  for (let i = 0; i < 4; i++) { const y = 1.0 + i * 1.15, b = D.front(prof.chest, y, 0.02).b; C.box(0, y * l, b, 0.9, 0.8, 0.24, i % 2 ? lit(q.s2, -0.06) : q.s2, { ch: 0.06 }); }
  C.shade = I.shade = null;
  if (w && L.paint) L.paint(D); if (S.lv && S.lv.brand && w) { D.badge(S.lv.logo, -1.75, 4.55, 1.5); D.back(S.lv.logo, 3.4, 3.0); }
  else if (w) { if (L.badge !== 0) D.badge(d.logo || 'star', -1.75, 4.55, 1.35); }
  if (w) LV.plate(I, S, 0, 2.9 * l, D.front(prof.hips, 2.9).b + 0.06, 1.1, { r: [0, Math.PI, 0] });
  return { hipsH: H[0], waistH: H[1], chestH: H[2], neckH: 0.85, neckR: 0.8 * k, collar: 0.98 * k, chestW: 7.2 * k, chestD: 3.8 * k, waistW: 4.8 * k, waistD: 3.1 * k, hipsW: 7.8, hipsD: 4.4, hipsZ: 0.3, bust: 0.3,
    sh: [3.5 * k, 4.7 * l, 0], hip: [2.12 * k, 0.05], prof };
}

// ================================================================================================= an arm
const U0 = 5.2, L0 = 4.5;
export function femArm(S, side) {
  const g = S.g, q = S.f, d = S.d, ln = 1 + g.len * 0.03, gi = 1 + g.girth * 0.05, U = U0 * ln, L = L0 * ln, A = S.J('upper'), F = S.J('fore'), s = side || 1, K = LOOKS[S.p.key] || {}, w = S.q > 1;
  const R = (r) => r.map(([y, a, z]) => [y * ln, a * gi, z * gi]), prof = { c: 0.28, u: R([[-0.55, 0.9, 1.0], [-1.1, 1.05, 1.18], [-2.3, 1.02, 1.14], [-3.6, 0.9, 1.0], [-4.75, 0.8, 0.9]]), f: R([[-0.5, 0.8, 0.9], [-1.2, 0.92, 1.05], [-2.1, 0.9, 1.02], [-3.3, 0.74, 0.82], [-4.2, 0.62, 0.7]]) };
  const P = K.arm || {}, uf = P.u ? q[P.u] : q.s, ff = P.f ? q[P.f] : q.s, hf = P.h ? q[P.h] : d.hand === 'steel' ? q.bare : ff, on = { S, q, A, F, s, U, L, ln, gi, prof, w };
  on.ring = (N, r, y1, y0, e, f, o = {}) => { const m = dense(r, 24).filter((x) => x[0] <= y1 * ln + 1e-3 && x[0] >= y0 * ln - 1e-3).map((x) => [x[0], x[1] + e, x[2] + e]); if (m.length > 1) N.lathe(m, f, { c: prof.c, cap: true, ...o }); };
  on.mark = (name, y, wd, o = {}) => { A.push(s * (at2(prof.u, y * ln) + 0.05), y * ln, 0, 0, -s * Math.PI / 2, 0); LV.logo(A, S, name, 0, 0, -0.02, wd, o); A.pop(); };
  // the shoulder: a dark ball in its socket and a cap over it
  A.box(s * 0.02, 0.1, 0, 1.9 * gi, 1.8, 2.1 * gi, q.d, { ch: 0.5 }); if (!S.lost(31)) A.lathe([[1.25, 0.8, 0.9, s * 0.1], [1.0, 1.24, 1.4, s * 0.12], [0.1, 1.36, 1.52, s * 0.12], [-0.7, 1.2, 1.36, s * 0.06]], P.cap ? q[P.cap] : uf, { c: 0.34, top: true, bot: q.dk });
  A.shade = F.shade = (x, y, z) => (z < 0 ? 0.05 : -0.06) - (x * s < -0.4 ? 0.1 : 0);
  S.shell(A, prof.u, uf, { c: prof.c, bone: 0.34, salt: 1, cap: true });
  // the elbow: a pin through two cheeks, dark between
  F.box(0, 0, 0, 1.3 * gi, 1.1, 1.5 * gi, q.dk, { ch: 0.24 }); for (const x of [-1, 1]) F.box(x * 0.72 * gi, 0, 0, 0.2, 0.9, 0.9, q.j, { ch: 0.18 });
  S.shell(F, prof.f, ff, { c: prof.c, bone: 0.3, salt: 2, cap: true }); A.shade = F.shade = null;
  if (w) { F.box(0, -2.2 * ln, 1.0 * gi, 0.5, 1.7, 0.12, lit(q.s2, -0.05), { ch: 0.04 }); for (let i = 0; i < 3; i++) F.box(0, (-1.7 - i * 0.44) * ln, 1.08 * gi, 0.3, 0.2, 0.08, i === 0 ? glow(q.g, 0.8) : q.dk, { ch: 0 }); if (K.arm && K.arm.on) K.arm.on(on); if (S.lv && S.lv.brand) on.mark(S.lv.logo, -2.4, 1.2); }
  F.box(0, -L, 0, 1.0 * gi, 0.6, 1.1 * gi, q.j, { ch: 0.24 });
  const nail = ['glove', 'steel'].includes(d.hand) || P.h ? null : [null, fin('#b8323e', { ...POLY, gloss: 0.8 }), null, q.a][g.hand[0]], H = nanHand(S, side, hf, nail);
  if (d.hand === 'web' && S.q > 2) for (let i = 0; i < 3; i++) S.J('fingers').box(0, -0.5, (i - 1) * 0.42, 0.1, 0.9, 0.3, { ...q.s2, k: KIND.glass, gloss: 0.7 }, { ch: 0 });
  return { S, U, L, H: H[0], knuckle: H[1], prof, inset: 0.92 * gi, w: 2.2 * gi, d: 2.4 * gi };
}
const at2 = (r, y) => { for (let i = 1; i < r.length; i++) if (y >= r[i][0]) { const t = (y - r[i][0]) / (r[i - 1][0] - r[i][0]); return r[i][1] + (r[i - 1][1] - r[i][1]) * t; } return r[r.length - 1][1]; };

// ================================================================================================= a leg
const A0 = 6.9, B0 = 7.2, X0 = 2.12;
export function femLeg(S, side) {
  const g = S.g, q = S.f, d = S.d, ln = 1 + g.len * 0.03, gi = 1 + g.girth * 0.04, v = g.figure * 0.07, A = A0 * ln, B = B0 * ln, T = S.J('thigh'), N = S.J('shin'), s = side || 1, K = LOOKS[S.p.key] || {}, G = K.leg || {}, w = S.q > 1;
  const R = (y, a, b, f, z) => ring(y * ln, (b - a) / 2 * gi, f * gi, z * gi, s * ((a + b) / 2 - X0));
  const prof = { c: 0.3,
    u: [R(1.35, 0.85, 3.6, 1.4, 1.8), R(0.5, 0.42, 4.06 + v, 1.88, 2.44), R(-0.6, 0.46, 4.12 + v, 1.98, 2.36), R(-1.9, 0.68, 3.98 + v, 1.96, 2.08), R(-3.2, 0.92, 3.7 + v * 0.6, 1.84, 1.76), R(-4.6, 1.1, 3.4 + v * 0.3, 1.64, 1.46), R(-5.7, 1.18, 3.18, 1.46, 1.26), R(-6.3, 1.2, 3.12, 1.4, 1.2)],
    f: [R(-0.6, 1.2, 3.1, 1.28, 1.16), R(-1.3, 1.12, 3.18, 1.22, 1.48), R(-2.3, 1.04, 3.26, 1.16, 1.8), R(-3.3, 1.1, 3.2, 1.08, 1.76), R(-4.5, 1.28, 2.98, 1.0, 1.4), R(-5.5, 1.46, 2.76, 0.94, 1.04), R(-6.2, 1.54, 2.66, 0.9, 0.92)] };
  const uf = G.u ? q[G.u] : q.s, ff = G.f ? q[G.f] : q.s, kx = s * (2.16 - X0) * gi, up = (x, y, z) => (z < 0 ? 0.07 : -0.07) - (x * s < -0.5 ? 0.12 : 0);
  T.shade = (x, y, z) => up(x, y, z) - 0.12 * clamp(-(y + 4) / 2); N.shade = (x, y, z) => up(x, y, z) + 0.06 * clamp(1 + y / 3);
  S.shell(T, prof.u, uf, { c: prof.c, bone: 0.5, salt: 1, cap: true }); S.shell(N, prof.f, ff, { c: prof.c, bone: 0.4, salt: 2, cap: true }); T.shade = N.shade = null;
  // the knee: dark works, a chrome pin through it, a cap in front
  N.box(kx, 0, 0, 1.6 * gi, 1.7, 2.0 * gi, q.dk, { ch: 0.36 }); for (const x of [-1, 1]) N.box(kx + x * 0.94 * gi, 0.05, 0, 0.2, 1.1, 1.1, q.j, { ch: 0.22 }); if (!S.lost(33)) N.box(kx, 0.12, -1.24 * gi, 1.35 * gi, 1.5, 0.5, G.knee ? q[G.knee] : lit(q.s2, 0.06), { ch: 0.2 });
  const on = { S, q, T, N, s, A, B, ln, gi, prof, w, kx };
  on.ring = (M, r, y1, y0, e, f, o = {}) => { const m = dense(r, 30).filter((x) => x[0] <= y1 * ln + 1e-3 && x[0] >= y0 * ln - 1e-3).map((x) => [x[0], x[1] + e, x[2] + e, x[3], x[4]]); if (m.length > 1) M.lathe(m, f, { c: prof.c, cap: true, ...o }); };
  on.outer = (M, r, y, fn) => { const m = dense(r, 30).reduce((a, b) => (Math.abs(b[0] - y * ln) < Math.abs(a[0] - y * ln) ? b : a)); M.push(m[3] + s * (m[1] + 0.05), m[0], m[4] || 0, 0, -s * Math.PI / 2, 0); fn(M); M.pop(); };
  if (w) { T.lathe([[-5.6 * ln + 0.06, 1.05 * gi, 1.4 * gi, kx, -0.1], [-5.6 * ln - 0.08, 1.05 * gi, 1.4 * gi, kx, -0.1]], q.ink, { c: prof.c }); if (G.on) G.on(on); }
  shoe(S, N, S.J('foot'), d.foot, B, gi, s, G.shoe ? q[G.shoe] : q.a, prof.f);
  return { S, A, B, w: 3.9 * gi, shin: 2.2 * gi, prof, shoe: null, reshoe: (n, f, mat, type) => shoe(S, n, f, type || d.foot, B, gi, s, mat, prof.f, 0.05), point: 0 };
}

// ================================================================================================= twenty liveries
// what is laid over the shell of each, to say what she is: {paint(torso), arm: {u, f, h, cap: whose finish; on}, leg: {u, f, shoe, knee, on}}
const lapels = (D, f, trim, o = {}) => {              // a jacket: closed in front, its collar and its edge
  if (o.shirt) D.chest(5.86, 3.0, 0.05, o.shirt); D.chest(o.top ?? 5.3, -0.1, 0.08, f, { salt: 5 }); D.hips(4.1, o.hem ?? -0.9, 0.08, f, { salt: 6 }); const { C, k, l, prof, q } = D;
  for (const s of [-1, 1]) { C.chain([[s * 1.2, 5.7], [s * 1.0, 4.9], [s * 0.62, 4.0], [s * 0.2, 3.1]].map(([x, y]) => { const a = D.front(prof.chest, y, 0.14); return [x * k, a.y, a.z]; }), (t) => [0.95 - t * 0.5, 0.16], trim, { up: [0, 0.3, -1] }); }
  if (o.line !== 0) for (const [K, r, y1, y0] of [[C, prof.chest, 3.0, 0], [D.I, prof.hips, 4.0, o.slit ?? 1.6]]) K.chain([y1, (y1 + y0) / 2, y0].map((y) => { const a = D.front(r, y, 0.12); return [0, a.y, a.z]; }), [0.12, 0.06], q.ink, { up: [0, 0, -1] });
};
const buttonsOn = (D, ys, f, x = 0) => { for (const y of ys) { const a = D.front(D.prof.chest, y, 0.2); D.C.box(x * D.k, a.y, a.z, 0.3, 0.3, 0.14, f, { ch: 0.06 }); } };
const belt = (D, f, buckle, y = 3.6, h = 0.7) => { D.hips(y + h / 2, y - h / 2, 0.16, f, { cap: true }); if (buckle) { const a = D.front(D.prof.hips, y, 0.26); D.I.box(0, a.y, a.z, 1.0, h * 1.1, 0.16, buckle, { ch: 0.08 }); D.I.box(0, a.y, a.z - 0.08, 0.5, h * 0.5, 0.1, f, { ch: 0 }); } };
const peplum = (D, f, y1 = 3.4, len = 2.4, flare = 0.9, n = 10) => {              // stiff plates standing out round the hips, a gap between each
  for (let i = 0; i < n; i++) { if (D.S.lost(120 + i)) continue; const a0 = -Math.PI + i * TAU / n + 0.03, a1 = a0 + TAU / n - 0.06, r = dense(D.prof.hips, 22).filter((x) => x[0] <= y1 * D.l && x[0] >= (y1 - len) * D.l); D.I.lathe(r.map((x, j) => [x[0], x[1] + 0.16 + flare * (j / r.length), x[2] + 0.16 + flare * (j / r.length), 0, x[4]]), i % 2 ? lit(f, 0.06) : lit(f, -0.06), { c: D.prof.c, a0, a1 }); }
};
const tape = (o, f, y1, y0, w = 0.34) => { const r = o.prof.u; for (const [N, rs, a, b] of [[o.T || o.A, r, y1, y0]]) { const m = dense(rs, 20).filter((x) => x[0] <= a * o.ln && x[0] >= b * o.ln); for (let i = 0; i < m.length - 1; i++) { const p = m[i], q = m[i + 1], z = (x) => (x[4] || 0); N.quad([(p[3] || 0) + o.s * (p[1] + 0.03), p[0], z(p) + (o.s > 0 ? w : -w)], [(p[3] || 0) + o.s * (p[1] + 0.03), p[0], z(p) - (o.s > 0 ? w : -w)], [(q[3] || 0) + o.s * (q[1] + 0.03), q[0], z(q) - (o.s > 0 ? w : -w)], [(q[3] || 0) + o.s * (q[1] + 0.03), q[0], z(q) + (o.s > 0 ? w : -w)], f, [-w, p[0], w, p[0], w, q[0], -w, q[0]], [w * 2, 6]); } } };
const shinTape = (o, f, y1, y0, w = 0.3) => tape({ ...o, T: o.N || o.F, prof: { u: o.prof.f } }, f, y1, y0, w);

export const LOOKS = {
  // the shop floor at first light: peach enamel over cream, a sun coming up over the hip
  aurora: { paint(D) { const { q } = D; D.chest(5.86, 3.1, 0.06, q.s2); D.chest(3.25, 3.05, 0.1, q.brass, { cap: true }); ['#f6d9a8', '#f2b48a', '#e08a72', '#b8606a'].forEach((h, i) => D.hips(2.9 - i * 0.55, 2.35 - i * 0.55, 0.05 + i * 0.012, paint(h))); D.chest(0.9, 0.0, 0.08, q.a, { cap: true }); belt(D, q.a, q.brass, 3.7, 0.5); }, arm: { f: 's2', h: 's2', cap: 'a', on(o) { o.ring(o.F, o.prof.f, -3.5, -4.2, 0.08, o.q.a); } }, leg: { f: 's2', on(o) { o.ring(o.T, o.prof.u, -4.4, -4.8, 0.06, o.q.a); o.ring(o.N, o.prof.f, -4.4, -4.8, 0.06, o.q.a); } } },
  // a spaceport's hostess: pale blue, a navy yoke, a gold line down each side, a ringed world on her back
  celeste: { paint(D) { const { q } = D; D.chest(5.5, 3.9, 0.07, q.s2); D.chest(3.9, 3.7, 0.1, q.a, { cap: true }); D.hips(4.1, 2.9, 0.06, q.s2); D.hips(2.9, 2.7, 0.09, q.a, { cap: true }); D.back('sun', 2.4, 2.2, { ink: '#3f5fae', ink2: '#f2c14a' }); buttonsOn(D, [2.8, 2.2, 1.6], q.a); }, arm: { cap: 's2', h: 's2', on(o) { o.ring(o.F, o.prof.f, -3.2, -4.25, 0.1, o.q.s2); o.ring(o.F, o.prof.f, -3.2, -3.4, 0.14, o.q.a); } }, leg: { shoe: 's2', on(o) { tape(o, o.q.a, 0.4, -5.4, 0.2); shinTape(o, o.q.a, -0.8, -4.4, 0.18); } } },
  // a window mannequin: ivory, and an evening jacket in black with one red rose on it
  vivienne: { paint(D) { const { q, C, k } = D; lapels(D, q.s2, lit(q.s2, 0.5), { shirt: paint('#efe9de'), top: 5.5 }); const a = D.front(D.prof.chest, 4.6, 0.26); for (const [x, y, w] of [[0, 0, 0.9], [0.14, 0.12, 0.5]]) C.box((1.7 + x) * k, a.y + y, a.z - (w < 0.6 ? 0.12 : 0), w, w, 0.2, w < 0.6 ? lit(q.a, 0.2) : q.a, { ch: 0.14 }); C.box(1.5 * k, a.y - 0.5, a.z, 0.5, 0.2, 0.12, paint('#4a7a3c'), { ch: 0 }); buttonsOn(D, [2.4, 1.6], q.a); belt(D, lit(q.s2, 0.4), q.a, 3.8, 0.4); }, badge: 0, arm: { u: 's2', f: 's2', cap: 's2', h: 's2', on(o) { o.ring(o.F, o.prof.f, -3.7, -4.25, 0.09, o.q.a); } }, leg: { u: 's2', f: 's2', shoe: 'a', on(o) { o.outer(o.T, o.prof.u, -2.4, (N) => { for (let i = 0; i < 3; i++) N.box(0, -i * 0.6, 0, 0.5, 0.12, 0.05, lit(o.q.s2, 0.6), { ch: 0 }); }); } } },
  // a show car: chrome, two-tone turquoise below the line, a coral stripe where the two meet, a hood vent
  chromia: { paint(D) { const { q, C } = D; D.chest(2.6, -0.1, 0.06, q.s2); D.chest(2.85, 2.6, 0.1, q.a, { cap: true }); D.hips(4.1, 1.2, 0.06, q.s2); D.hips(1.4, 1.15, 0.1, q.a, { cap: true }); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const a = D.front(D.prof.chest, 4.9 - i * 0.4, 0.05); C.box(s * 1.6, a.y, a.z, 1.0, 0.14, 0.1, q.dk, { ch: 0 }); } }, arm: { f: 's2', on(o) { o.ring(o.F, o.prof.f, -0.6, -0.9, 0.08, o.q.a); o.mark('flame', -2.4, 1.3, { ink: '#d8542e', ink2: '#f2b53a' }); } }, leg: { f: 's2', shoe: 's2', on(o) { o.ring(o.T, o.prof.u, -4.7, -5.0, 0.07, o.q.a); o.ring(o.N, o.prof.f, -1.0, -1.25, 0.07, o.q.a); } } },
  // bronze, sun-warm: a collar of gold tabs like a temple's, light let into the seams
  solstice: { paint(D) { const { q, C } = D; for (let i = 0; i < 11; i++) { const a = (i - 5) * 0.26, y = 4.75 - Math.cos(a) * 0.55, f = D.front(D.prof.chest, y, 0.1); C.push(Math.sin(a) * f.w * 0.9, f.y + 0.4, f.z * (0.5 + 0.5 * Math.cos(a)), -0.5, -a, 0); C.box(0, 0, 0, 0.7, 1.0, 0.12, i % 2 ? q.a : q.s2, { ch: 0.05, b: [0.6, 1] }); C.pop(); } D.hips(3.9, 3.3, 0.12, q.a, { cap: true }); for (const s of [-1, 1]) C.chain([3.0, 1.8, 0.2].map((y) => { const f = D.front(D.prof.chest, y, 0.05); return [s * (1.0 + y * 0.35), f.y, f.z + 0.02]; }), [0.18, 0.08], glow(q.g), { up: [0, 0, -1] }); }, arm: { cap: 's2', on(o) { o.ring(o.A, o.prof.u, -2.6, -3.0, 0.1, o.q.a); o.ring(o.F, o.prof.f, -3.3, -4.2, 0.09, o.q.a); } }, leg: { shoe: 's2', on(o) { tape(o, glow(o.q.g), -0.2, -4.6, 0.12); o.ring(o.N, o.prof.f, -4.2, -4.9, 0.09, o.q.a); } } },
  // a night bar's: midnight blue, neon let in, a graphic equaliser across the ribs
  vesper: { paint(D) { const { q, C, k } = D; D.chest(5.45, 4.3, 0.06, q.s2); for (let i = 0; i < 9; i++) { const n = 1 + Math.floor(D.S.n2(i * 1.9, 4.2, 9) * 4.4); for (let j = 0; j < 4; j++) { const f = D.front(D.prof.chest, 0.7 + j * 0.34, 0.06); C.box((i - 4) * 0.46 * k, f.y, f.z, 0.34, 0.2, 0.08, j < n ? glow(j > 2 ? { ...q.g, c: fin('#6ae8ff').c } : q.g) : q.dk, { ch: 0 }); } } D.hips(3.9, 3.7, 0.08, glow(q.g), { cap: true }); D.hips(1.0, 0.85, 0.08, glow(q.g), { cap: true }); }, arm: { f: 's2', cap: 's2', h: 's2', on(o) { for (const y of [-1.4, -2.3, -3.2]) o.ring(o.F, o.prof.f, y, y - 0.16, 0.07, y === -2.3 && o.S.q < 4 ? o.q.dk : glow(o.q.g)); } }, leg: { f: 's2', shoe: 's2', on(o) { o.ring(o.T, o.prof.u, -4.2, -4.36, 0.07, glow(o.q.g)); shinTape(o, glow(o.q.g), -0.9, -4.6, 0.1); } } },
  // an escort's plate: steel, a navy tabard, gold where it was worth it
  valkyr: { paint(D) { const { q, C, k } = D; D.chest(5.5, 1.6, 0.14, q.s, { cap: true }); D.chest(5.0, 0.0, 0.2, q.s2, { a0: -0.42, a1: 0.42 }); D.hips(4.0, 0.2, 0.2, q.s2, { a0: -0.4, a1: 0.4 }); for (const y of [1.6, 5.1]) D.chest(y + 0.12, y - 0.12, 0.2, q.a, { cap: true }); peplum(D, q.s, 3.6, 2.2, 0.7, 8); belt(D, lit(q.s2, -0.2), q.a, 3.7, 0.7); D.badge('wings', 0, 3.9, 2.6, { e: 0.26, ink: '#e2cf94', ink2: '#f6ecc8', on: '#2c3a58' }); void C; void k; }, badge: 0, arm: { cap: 'a', h: 's', on(o) { o.ring(o.F, o.prof.f, -0.7, -3.9, 0.14, o.q.s); o.ring(o.F, o.prof.f, -0.7, -1.0, 0.2, o.q.a); o.ring(o.F, o.prof.f, -3.6, -3.9, 0.2, o.q.a); } }, leg: { f: 's', knee: 'a', shoe: 's', on(o) { o.ring(o.N, o.prof.f, -0.9, -5.0, 0.12, o.q.s); o.ring(o.N, o.prof.f, -0.9, -1.2, 0.18, o.q.a); } } },
  // a gallery piece: black, and thin white lines where the panels meet; nothing says who made her but one small ring
  onyx: { paint(D) { const { q, C, I } = D, wl = paint('#e8e4dc'); for (const y of [4.3, 1.9]) D.chest(y + 0.05, y - 0.05, 0.05, wl); D.hips(2.6, 2.5, 0.05, wl); for (const [K, r, y1, y0] of [[C, D.prof.chest, 4.3, 1.9], [I, D.prof.hips, 2.6, 0.2]]) K.chain([y1, (y1 + y0) / 2, y0].map((y) => { const a = D.front(r, y, 0.03); return [0, a.y, a.z]; }), [0.1, 0.05], wl, { up: [0, 0, -1] }); void q; }, arm: { on(o) { const wl = paint('#e8e4dc'); o.ring(o.A, o.prof.u, -3.0, -3.1, 0.05, wl); o.ring(o.F, o.prof.f, -3.4, -3.5, 0.05, wl); } }, leg: { on(o) { const wl = paint('#e8e4dc'); o.ring(o.T, o.prof.u, -3.4, -3.5, 0.05, wl); o.ring(o.N, o.prof.f, -3.9, -4.0, 0.05, wl); } } },
  // the front desk of an insurance office: a teal suit, a cream blouse and a tie, a name on her breast
  rosalind: { paint(D) { const { q, C, k } = D; lapels(D, q.s2, lit(q.s2, 0.24), { shirt: q.lite, top: 5.4 }); const a = D.front(D.prof.chest, 4.4, 0.26); C.box(0, a.y + 0.3, a.z + 0.16, 0.5, 1.3, 0.12, q.a, { ch: 0.04, t: [0.6, 1], r: [D.slope(D.prof.chest, 4.4), 0, 0] }); const b = D.front(D.prof.chest, 4.5, 0.2); C.push(1.8 * k, b.y, b.z, D.slope(D.prof.chest, 4.5), 0, 0); C.box(0, 0, 0, 1.4, 0.5, 0.1, q.lite, { ch: 0.04 }); LV.text(C, 'ROSALIND', 0, 0, -0.07, 0.2, '#2a2c30'); C.pop(); buttonsOn(D, [2.5, 1.8, 1.1], q.a); }, arm: { u: 's2', f: 's2', cap: 's2', h: 's', on(o) { o.ring(o.F, o.prof.f, -3.8, -4.25, 0.12, o.q.lite); } }, leg: { u: 's2', f: 's2', shoe: 'a', knee: 's2', on(o) { o.outer(o.T, o.prof.u, -2.6, (N) => N.box(0, 0, 0, 0.1, 6.0, 0.05, lit(o.q.s2, 0.3), { ch: 0 })); } } },
  // built like what she sings with: varnished maple, f-holes, purfling round the edge, four strings from throat to waist
  isolde: { paint(D) { const { q, C, I, k } = D, wd = fin('#b8733c', { k: KIND.wood, gloss: 0.7, pat: [PAT.grain, 0, 0, 0] }), dk = fin('#4a2412', { k: KIND.wood, gloss: 0.7 }); D.chest(5.3, 0.0, 0.07, wd); D.hips(4.1, 0.6, 0.07, wd); for (const [f, y] of [[D.chest, 5.2], [D.chest, 0.2], [D.hips, 3.8], [D.hips, 0.8]]) f(y + 0.09, y - 0.09, 0.1, dk, { cap: true }); for (const s of [-1, 1]) for (const [x, y, w, h] of [[1.7, 2.1, 0.22, 1.3], [1.45, 2.7, 0.5, 0.26], [1.95, 1.5, 0.5, 0.26]]) { const a = D.front(D.prof.chest, y, 0.1); C.box(s * x * k, a.y, a.z + (x - 1) * 0.1, w, h, 0.08, q.dk, { ch: 0, r: [D.slope(D.prof.chest, y), 0, s * -0.12] }); } for (let i = 0; i < 4; i++) C.chain([5.3, 3.2, 1.6, 0.1].map((y) => { const a = D.front(D.prof.chest, y, 0.22); return [(i - 1.5) * 0.24, a.y, a.z]; }), [0.05, 0.05], q.bare, { up: [0, 0, -1] }); const b = D.front(D.prof.chest, 1.0, 0.2); C.box(0, b.y, b.z, 1.4, 0.36, 0.3, dk, { ch: 0.04 }); void I; }, badge: 0, arm: { on(o) { const dk = fin('#4a2412', { k: KIND.wood, gloss: 0.7 }), wd = fin('#b8733c', { k: KIND.wood, gloss: 0.7, pat: [PAT.grain, 0, 0, 0] }); o.ring(o.A, o.prof.u, -0.8, -4.6, 0.05, wd); o.ring(o.F, o.prof.f, -0.7, -3.4, 0.05, wd); for (const [N, r, y] of [[o.A, o.prof.u, -1.0], [o.A, o.prof.u, -4.3], [o.F, o.prof.f, -0.9], [o.F, o.prof.f, -3.2]]) o.ring(N, r, y, y - 0.2, 0.09, dk); } }, leg: { on(o) { const dk = fin('#4a2412', { k: KIND.wood, gloss: 0.7 }), wd = fin('#b8733c', { k: KIND.wood, gloss: 0.7, pat: [PAT.grain, 0, 0, 0] }); o.ring(o.T, o.prof.u, 0.2, -5.4, 0.05, wd); o.ring(o.N, o.prof.f, -0.9, -4.4, 0.05, wd); for (const [N, r, y] of [[o.T, o.prof.u, -0.2], [o.T, o.prof.u, -5.0], [o.N, o.prof.f, -1.1], [o.N, o.prof.f, -4.1]]) o.ring(N, r, y, y - 0.2, 0.09, dk); } } },
  // a casino's: ivory, gilt, a purple sash, the suits of a pack down one side
  marquise: { paint(D) { const { q, C, k } = D, pu = paint('#6a2a6c'); D.chest(5.5, 4.9, 0.1, q.s2, { cap: true }); C.chain([[2.9, 5.0], [1.2, 3.8], [-0.8, 2.2], [-2.4, 0.4]].map(([x, y]) => { const a = D.front(D.prof.chest, y, 0.16); return [x * k, a.y, a.z + Math.abs(x) * 0.14]; }), [1.1, 0.16], pu, { up: [0, 0.2, -1] }); ['spade', 'heart'].forEach((n, i) => D.badge(n, -1.7, 4.3 - i * 1.5, 0.9, { ink: i ? '#b8262e' : '#26282e' })); peplum(D, q.s, 3.7, 2.8, 1.1, 12); D.hips(3.9, 3.5, 0.14, q.s2, { cap: true }); D.hips(1.0, 0.8, 1.2, q.s2, {}); }, badge: 0, arm: { cap: 's2', on(o) { for (const y of [-1.2, -3.8]) o.ring(o.A, o.prof.u, y, y - 0.2, 0.08, o.q.s2); o.ring(o.F, o.prof.f, -3.2, -4.25, 0.1, o.q.s2); } }, leg: { shoe: 's2', knee: 's2', on(o) { for (const y of [-3.6, -4.8]) o.ring(o.T, o.prof.u, y, y - 0.2, 0.07, o.q.s2); shinTape(o, o.q.s2, -1.0, -4.8, 0.14); } } },
  // an air hostess in enamel: sky blue, white piping, a red scarf, wings on her breast
  peregrine: { paint(D) { const { q, C } = D; lapels(D, q.s2, q.a, { shirt: q.a, top: 5.5 }); const r = paint('#d2403a'), a = D.front(D.prof.chest, 5.2, 0.2); C.box(0, 6.0 * D.l, 0, 2.2, 0.5, 2.1, r, { ch: 0.2 }); C.box(-0.7, a.y, a.z - 0.1, 0.8, 1.1, 0.24, r, { ch: 0.06, r: [-0.5, 0, 0.5] }); C.box(0.1, a.y + 0.2, a.z - 0.2, 0.6, 0.5, 0.3, lit(r, 0.16), { ch: 0.08 }); D.badge('wings', 1.75, 4.5, 1.9, { ink: '#e8c65a', ink2: '#f6ecc8', on: '#5fa8d8' }); D.hips(3.9, 3.6, 0.12, q.a, { cap: true }); buttonsOn(D, [2.6, 1.9, 1.2], q.brass); }, badge: 0, arm: { u: 's2', f: 's2', cap: 's2', h: 'a', on(o) { o.ring(o.F, o.prof.f, -3.6, -4.25, 0.1, o.q.a); o.ring(o.F, o.prof.f, -3.2, -3.35, 0.07, o.q.a); } }, leg: { u: 'a', f: 'a', shoe: 'a', knee: 's2', on(o) { o.ring(o.T, o.prof.u, 1.2, -3.6, 0.1, o.q.s2); o.ring(o.T, o.prof.u, -3.3, -3.6, 0.16, lit(o.q.a, 0)); o.ring(o.N, o.prof.f, -1.0, -1.3, 0.08, o.q.s2); } } },
  // a sportswear counter's: white, lime, charcoal; go-faster stripes, a number, a bolt
  nova: { paint(D) { const { q } = D, c = paint('#2b2e33'); D.chest(2.2, -0.1, 0.06, c); D.hips(4.1, 2.6, 0.06, c); D.chest(2.5, 2.2, 0.09, q.a, { cap: true }); D.hips(2.6, 2.3, 0.09, q.a, { cap: true }); D.badge('bolt', 0, 3.9, 1.6, { ink: '#9be22e' }); D.say('08', 3.2, 1.7, '#2b2e33', { back: 1 }); }, badge: 0, arm: { f: 's', h: 'a', on(o) { const c = paint('#2b2e33'); tape(o, o.q.a, -0.7, -4.6, 0.36); tape(o, c, -0.7, -4.6, 0.14); o.ring(o.F, o.prof.f, -3.4, -4.2, 0.08, c); } }, leg: { shoe: 'a', on(o) { tape(o, o.q.a, 0.2, -5.4, 0.5); tape(o, paint('#2b2e33'), 0.2, -5.4, 0.2); o.ring(o.N, o.prof.f, -2.8, -3.2, 0.07, o.q.a); } } },
  // an aquarium's: scales from the waist, a pale belly, gills at the ribs
  delphine: { paint(D) { const { q, C } = D, sc = { ...q.s2, pat: [PAT.scales, 0, 0, 0] }; D.chest(5.3, 0.0, 0.05, paint('#cfeadb', { gloss: 0.8 }), { a0: -0.52, a1: 0.52 }); D.hips(4.1, -0.4, 0.06, sc); D.hips(4.0, 3.75, 0.12, q.a, { cap: true }); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) C.box(s * 3.2, (3.9 - i * 0.5) * D.l, -1.3, 0.3, 0.16, 1.2, i % 2 ? q.dk : q.s2, { ch: 0, r: [0.3, 0, 0] }); }, arm: { f: 's2', cap: 's2', h: 's', on(o) { o.F.hexa([[0, -0.2, 0.9], [0.14, -0.2, 0.9], [0, -0.6, 2.2], [0.14, -0.6, 2.2], [0, -3.4, 0.8], [0.14, -3.4, 0.8], [0, -2.8, 1.0], [0.14, -2.8, 1.0]].map((p) => [p[0] - 0.07, p[1], p[2]]), o.q.a); } }, leg: { u: 's2', f: 's2', shoe: 's2', on(o) { o.ring(o.T, o.prof.u, 0.4, -5.4, 0.04, { ...o.q.s2, pat: [PAT.scales, 0, 0, 0] }); o.N.box(o.kx, -3.0 * o.ln, 2.2, 0.16, 2.6, 1.0, o.q.a, { ch: 0, r: [0.24, 0, 0] }); } } },
  // a stunt double: racing orange and black, a number, tape over the joins, whatever panel was in the bin that morning
  tempest: { paint(D) { const { q, C, I, S } = D, bk = q.a, ck = LV.checks(paint('#f2efe6'), '#1c1d21', 0.5); D.chest(5.4, 1.4, 0.06, bk, { a0: -Math.PI, a1: -0.05 }); D.chest(1.3, 0.7, 0.09, ck, { cap: true }); D.hips(3.9, 3.3, 0.09, ck, { cap: true }); D.hips(3.2, 0.2, 0.06, bk, { a0: 0.05, a1: Math.PI }); const n = String(1 + S.seed % 98).padStart(2, '0'); D.say(n, 3.8, 1.7, '#f2efe6'); D.say(n, 3.5, 2.4, '#1c1d21', { back: 1 }); for (const [x, y, r] of [[1.9, 2.6, 0.5], [-2.0, 4.6, -0.4]]) { const a = D.front(D.prof.chest, y, 0.14); C.box(x, a.y, a.z + 0.05, 1.5, 0.34, 0.05, paint('#b9bdc2', { gloss: 0.7 }), { ch: 0, r: [0, 0, r] }); } void I; }, badge: 0, arm: { f: 'a', on(o) { const bk = o.q.a; if (o.s > 0) o.ring(o.A, o.prof.u, -0.8, -4.7, 0.05, bk); o.ring(o.A, o.prof.u, -2.2, -2.8, 0.09, LV.checks(paint('#f2efe6'), '#1c1d21', 0.5)); o.F.box(0, -2.0, -1.0, 1.4, 0.3, 0.1, paint('#b9bdc2', { gloss: 0.7 }), { ch: 0, r: [0, 0, 0.4] }); } }, leg: { shoe: 'a', knee: 'a', on(o) { const bk = o.q.a; if (o.s < 0) o.ring(o.T, o.prof.u, 0.3, -5.4, 0.05, bk); else o.ring(o.N, o.prof.f, -0.9, -4.6, 0.05, bk); o.ring(o.T, o.prof.u, -3.4, -4.0, 0.09, LV.checks(paint('#f2efe6'), '#1c1d21', 0.5)); } } },
  // milk glass with light going slowly round in it, held in thin bands
  opaline: { torso: 'glass', paint(D) { const { q } = D, b = fin('#b9c2d6', { k: KIND.chrome, gloss: 0.8 }); for (const y of [5.2, 3.6, 1.8, 0.2]) D.chest(y + 0.1, y - 0.1, 0.06, b, { cap: true }); for (const y of [3.8, 2.2, 0.6]) D.hips(y + 0.1, y - 0.1, 0.06, b, { cap: true }); D.C.box(0, 3.0, 0, 2.0, 3.0, 1.4, glow(q.g, 0.7), { ch: 0.4 }); D.I.box(0, 1.8, 0, 2.4, 2.0, 1.6, glow({ ...q.g, c: fin('#ff9ad8').c }, 0.6), { ch: 0.4 }); }, arm: { cap: 's2', on(o) { const b = fin('#b9c2d6', { k: KIND.chrome, gloss: 0.8 }); for (const y of [-1.2, -4.3]) o.ring(o.A, o.prof.u, y, y - 0.18, 0.06, b); o.ring(o.F, o.prof.f, -2.0, -2.18, 0.06, glow(o.q.g, 0.8)); } }, leg: { shoe: 's2', on(o) { const b = fin('#b9c2d6', { k: KIND.chrome, gloss: 0.8 }); for (const y of [-0.4, -4.9]) o.ring(o.T, o.prof.u, y, y - 0.18, 0.06, b); o.ring(o.N, o.prof.f, -2.6, -2.78, 0.06, glow(o.q.g, 0.8)); } } },
  // a saloon's: saddle leather stitched and stitched again, brass, a horseshoe for a buckle
  sable: { paint(D) { const { q, C, k } = D, lt = fin('#8a5a36', { k: KIND.poly, gloss: 0.35, pat: [PAT.leather, 0, 0, 0] }), st = paint('#e0cfa8', { gloss: 0.1 }); D.chest(4.9, 0.0, 0.08, lt); D.chest(5.0, 4.85, 0.12, q.a, { cap: true }); for (let i = 0; i < 7; i++) { const a = D.front(D.prof.chest, 0.6 + i * 0.6, 0.16); for (const s of [-1, 1]) C.box(s * 0.26, a.y, a.z, 0.5, 0.1, 0.06, st, { ch: 0, r: [0, 0, s * 0.5] }); } belt(D, fin('#2a1a12', { k: KIND.poly, gloss: 0.5, pat: [PAT.leather, 0, 0, 0] }), null, 3.4, 0.9); const b = D.front(D.prof.hips, 3.4, 0.3); LV.logo(D.I, D.S, 'shoe', 0, b.y, b.z, 1.1, { ink: '#dcb45a', ink2: '#5a3a1a', on: '#2a1a12' }); const p = D.front(D.prof.chest, 3.9, 0.16); C.box(-1.9 * k, p.y, p.z, 1.3, 1.1, 0.1, lit(lt, 0.25), { ch: 0, r: [0, 0, 0.12] }); }, badge: 0, arm: { cap: 'a', on(o) { const lt = fin('#8a5a36', { k: KIND.poly, gloss: 0.35, pat: [PAT.leather, 0, 0, 0] }); o.ring(o.F, o.prof.f, -0.8, -3.9, 0.08, lt); for (const y of [-1.0, -3.6]) o.ring(o.F, o.prof.f, y, y - 0.2, 0.12, o.q.a); } }, leg: { shoe: 's2', knee: 'a', on(o) { const lt = fin('#8a5a36', { k: KIND.poly, gloss: 0.35, pat: [PAT.leather, 0, 0, 0] }); o.ring(o.T, o.prof.u, 0.2, -5.3, 0.06, lt, { a0: o.s > 0 ? 0.7 : -2.6, a1: o.s > 0 ? 2.6 : -0.7, cap: false }); o.ring(o.N, o.prof.f, -3.2, -3.5, 0.12, o.q.a); } } },
  // off a factory poster: red lacquer dungarees over a denim shirt, rivets, a spotted scarf at the neck
  juno: { paint(D) { const { q, C } = D, kh = q.s, br = q.brass; D.chest(5.86, -0.1, 0.05, fin('#5f7fa6', { k: KIND.cloth, gloss: 0.1, pat: [PAT.denim, 0, 0, 0] })); D.chest(3.6, -0.1, 0.1, q.s2, { a0: -0.72, a1: 0.72 }); D.hips(4.1, -0.3, 0.1, q.s2); for (const s of [-1, 1]) { const x = 1.7 * s; C.chain([[x, 3.4], [x * 1.05, 4.6], [x * 1.0, 5.5]].map(([a, y]) => { const f = D.front(D.prof.chest, y, 0.16); return [a, f.y, f.z]; }).concat([[x * 0.95, 5.85 * D.l, 0.2], [x * 0.7, 4.0 * D.l, 2.0], [x * 0.4, 1.0, 1.75]]), [0.6, 0.14], q.s2, { up: [0, 0.5, -0.5] }); const a = D.front(D.prof.chest, 3.45, 0.26); C.box(x, a.y, a.z, 0.44, 0.44, 0.14, br, { ch: 0.1 }); } D.badge('gear', 0, 2.8, 1.5, { ink: '#f2e2b8', ink2: '#bb2a2c', on: '#bb2a2c', e: 0.18 }); C.box(0, 5.95 * D.l, 0, 2.3, 0.56, 2.2, { ...paint('#c8352e'), pat: [PAT.dots, 0.8, 0, 0xf4ecdc] }, { ch: 0.2 }); C.box(0.6, 5.5 * D.l, -1.6, 0.8, 0.9, 0.24, { ...paint('#c8352e'), pat: [PAT.dots, 0.8, 0, 0xf4ecdc] }, { ch: 0.05, r: [-0.6, 0, 0.5] }); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const a = D.front(D.prof.hips, 3.2 - i * 0.7, 0.16); D.I.box(s * a.w * 0.72, a.y, a.z + 0.24, 0.18, 0.18, 0.1, br, { ch: 0 }); } void kh; }, badge: 0, arm: { h: 's2', on(o) { o.ring(o.A, o.prof.u, -0.7, -3.4, 0.09, fin('#5f7fa6', { k: KIND.cloth, gloss: 0.1, pat: [PAT.denim, 0, 0, 0] })); o.ring(o.A, o.prof.u, -3.1, -3.7, 0.2, lit(fin('#7f9cc0', { k: KIND.cloth, gloss: 0.1 }), 0)); } }, leg: { u: 's2', f: 's2', shoe: 'a', knee: 's2', on(o) { o.ring(o.N, o.prof.f, -4.6, -5.2, 0.14, lit(o.q.s2, 0.24)); } } },
  // the silver screen's: ivory and silver, a star, two strips of film down her sides
  harlow: { paint(D) { const { q, C } = D, sv = fin('#c3c9d4', { k: KIND.chrome, gloss: 0.8 }), bk = paint('#26282e'); D.chest(4.6, 0.0, 0.07, sv); D.chest(4.75, 4.55, 0.12, q.s2, { cap: true }); D.hips(4.1, 1.4, 0.07, sv); peplum(D, sv, 2.0, 1.8, 1.0, 12); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const a = D.front(D.prof.chest, 4.1 - i * 0.7, 0.1); C.box(s * (a.w - 0.2), a.y, -0.5, 0.3, 0.6, 1.3, i % 2 ? bk : q.s, { ch: 0 }); } D.badge('star', 0, 3.6, 1.5, { ink: '#c8333a', on: '#c3c9d4' }); }, badge: 0, arm: { f: 's2', h: 's2', on(o) { o.ring(o.A, o.prof.u, -3.0, -4.75, 0.08, o.q.s2); o.ring(o.A, o.prof.u, -2.9, -3.1, 0.13, fin('#c3c9d4', { k: KIND.chrome, gloss: 0.8 })); } }, leg: { shoe: 'a', on(o) { shinTape(o, paint('#c8333a'), -0.9, -4.6, 0.12); } } },
  // sold in fifties: grey-rose, mint overalls stencilled on, a number, somebody else's repair
  mirelle: { paint(D) { const { q, S, C } = D, m = q.a, num = String(100 + S.seed % 900); D.chest(4.0, -0.1, 0.06, m, { a0: -0.66, a1: 0.66 }); D.hips(4.1, 0.4, 0.06, m); D.chest(4.15, 3.95, 0.1, q.s2, { a0: -0.66, a1: 0.66 }); D.say('M' + num, 3.3, 0.8, '#3e3436'); LV.barcode(C, S, 0, 3.6 * D.l, D.front(D.prof.chest, 3.6).b + 0.08, 2.2, { r: [0, Math.PI, 0] }); D.say(num, 1.7, 1.2, '#3e3436', { back: 1 }); }, badge: 0, arm: { on(o) { o.ring(o.F, o.prof.f, -3.2, -4.2, 0.07, o.q.a); o.mark('laurel', -2.3, 1.1); } }, leg: { u: 'a', knee: 's2', on(o) { o.ring(o.T, o.prof.u, -3.2, -3.5, 0.06, o.q.s2); o.outer(o.T, o.prof.u, -2.0, (N) => LV.text(N, String(100 + o.S.seed % 900), 0, 0, 0, 0.7, '#3e3436')); } } },
};
void band; void bow; void mixHex; void packed;

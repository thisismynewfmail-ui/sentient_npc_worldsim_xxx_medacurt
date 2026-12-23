// Torsos: what a head is socketed on to and the limbs are socketed into.  Four frames, from the floor of the pelvis up:
// `hips` (the leg sockets at y = 0), `spine`, `chest` (the arm sockets on it) and the neck on top of that, with the one collar
// every head fits (parts.py: every socket is the same socket).  A tracked chassis is a torso too: tracks, a deck, a tool, and
// a post with the same collar on it.
//
// build -> {S, hipsH, waistH, chestH, neckH, the widths and depths person.js and the clothes go by, sh [x, y, z] the arm
// sockets, hip [x, z] the leg sockets, prof {chest, spine, hips}: the outline a garment is cut to}
import { Shop, dense, KIND, PAT, fin, shadeHex, TAU, lerp } from './shop.js';
import { at, band } from './limbs.js';
import { nanTorso } from './nandroid.js';

const VENT = (f, n = 5, w = 0.6) => ({ ...f, pat: [PAT.vent, n, w, 0] });
const POLY = { k: KIND.poly, gloss: 0.4 };

export function buildTorso(part) {
  const S = new Shop(part), c = part.c;
  const o = c === 'nandroid' ? nanTorso(S) : c === 'fembot' ? fembot(S) : c === 'labor' ? labor(S) : c === 'tracked' ? tracked(S) : basic(S);
  o.S = S;
  const K = S.J('chest'), y = o.chestH;
  // the collar: the socket itself, on everybody
  if (!o.noCollar) {
    const r = o.collar || 0.6;
    K.lathe([[y + o.neckH, r * 0.86], [y + o.neckH - 0.1, r], [y + o.neckH - 0.34, r], [y + o.neckH - 0.42, r * 0.8]], S.f.j, { seg: 14, top: S.f.dk });
    K.lathe([[y + o.neckH - 0.3, o.neckR || r * 0.72], [y - 0.35, (o.neckR || r * 0.72) * 1.06]], c === 'nandroid' || c === 'fembot' ? S.f.s : { ...S.f.rub, pat: [PAT.rib, 0.3, 0.6, 0] }, { seg: 14 });
  }
  if (S.q <= 1) { K.wires(0.2, y - 0.2, -(o.chestD / 2) * 0.7, 3, 2.4); S.J('spine').wires(-0.4, o.waistH * 0.5, -(o.waistD / 2) * 0.8, 3, 2.0); }
  return o;
}

// a body turned in three pieces, and what is inside once it is open
function turned(S, prof, H, o = {}) {
  const f = o.f || S.f.s, C = S.J('chest'), P = S.J('spine'), I = S.J('hips'), q = S.f, seg = o.seg || 20;
  if (S.open || o.inside) {
    // the frame: a spine of vertebral plates, a cell, two pumps, the looms
    for (const [K, h] of [[I, H[0]], [P, H[1]], [C, H[2]]]) { K.lathe([[h, 0.42], [0, 0.42]], q.d, { seg: 8 }); for (let y = 0.25; y < h; y += 0.62) K.box(0, y, 0.1, 1.1, 0.24, 0.8, q.bare, { ch: 0.05 }); }
    const w = prof.chest[Math.floor(prof.chest.length / 2)], cw = w[1] * 0.62, cy = H[2] * 0.48;
    C.box(0, cy, -w[2] * 0.3, cw * 1.1, H[2] * 0.42, w[2] * 0.7, fin('#3a4048', { k: KIND.paint, gloss: 0.3 }), { ch: 0.1 }); C.box(0, cy + 0.1, -w[2] * 0.68, cw * 0.6, 0.5, 0.06, { ...q.g, glow: S.q > 0 ? 0.8 : 0 }, { ch: 0.02 });
    for (const s of [-1, 1]) { C.rod([s * cw * 0.92, cy + 0.9, -0.1], [s * cw * 0.92, cy - 0.9, -0.1], 0.3, q.brass, { seg: 8 }); C.tube([[s * cw * 0.92, cy - 0.9, -0.1], [s * cw * 0.6, 0.4, -w[2] * 0.5], [s * 0.3, -0.2, -0.2]], 0.12, fin(s > 0 ? '#a8392c' : '#3a5fa0', { k: KIND.rubber, gloss: 0.3 }), { seg: 5 }); P.tube([[s * 0.4, H[1], -0.4], [s * 0.75, H[1] * 0.5, -0.5], [s * 0.4, 0, -0.35]], 0.12, fin(s > 0 ? '#a8392c' : '#d8b03a', { k: KIND.rubber, gloss: 0.3 }), { seg: 5 }); }
    I.box(0, H[0] * 0.45, 0, 1.7, 0.7, 1.0, q.bare, { ch: 0.12 });
  }
  const n = S.open ? 9 : 0, put = (K, r, salt, extra) => K.lathe(n ? dense(r, n) : r, f, { seg, hole: S.hole(5, 3, salt), ...extra });
  put(C, prof.chest, 1, { disp: o.disp }); put(P, prof.spine, 2); put(I, prof.hips, 3, { disp: o.disp2 });
}

// ================================================================================================= a fembot's
function fembot(S) {
  const g = S.g, q = S.f, d = S.d, k = 1 + g.girth * 0.05, l = 1 + g.len * 0.03, fg = g.figure, H = [3.2 * l, 1.9 * l, 4.4 * l], w = S.q > 1, form = d.torso;
  const R = (y, rx, rz, z = 0) => [y * l, rx * k, rz * k, 0, z], ws = 1 - fg * 0.05, hp = 1 + fg * 0.045;
  const prof = {
    chest: [R(4.42, 0.62, 0.58), R(4.24, 1.3, 0.92), R(3.9, 2.4, 1.2), R(3.4, 2.84, 1.42), R(2.6, 2.74, 1.56, -0.04), R(1.7, 2.38, 1.44, -0.02), R(0.8, 2.02, 1.24), R(-0.02, 1.72 * ws, 1.12)],
    spine: [R(1.92, 1.72 * ws, 1.12), R(1.25, 1.52 * ws, 1.04), R(0.55, 1.6 * ws, 1.08), R(-0.02, 1.92, 1.22)],
    hips: [R(3.22, 1.9, 1.22), R(2.5, 2.46 * hp, 1.5, 0.08), R(1.6, 2.94 * hp, 1.78, 0.2), R(0.7, 3.04 * hp, 1.84, 0.24), R(-0.1, 2.5, 1.6, 0.18), R(-0.6, 1.7, 1.15, 0.08), R(-0.85, 0.5, 0.5)] };
  // the bodice's own shape: one smooth plate that swells at the bust line and is drawn in under it
  const amp = 0.34 + fg * 0.05;
  const disp = (a, t, y) => { const yy = (y / l - 2.75) / 0.95, m = Math.abs(a); if (m > 1.35) return 1; const b = Math.exp(-yy * yy) * Math.exp(-(((m - 0.46) / 0.46) ** 2)); return 1 + amp * b * (0.55 + 0.45 * Math.min(1, Math.cos(a) * 1.4)); };
  const fs = form === 'glow' ? { ...q.s, k: KIND.glass, glow: 0.14 } : form === 'cuirass' ? q.bare : q.s;
  if (form === 'patch') {
    const list = [q.s, q.s2, q.a, q.lite, q.s];
    turned(S, prof, H, { f: q.d, disp });
    const C = S.J('chest'), I = S.J('hips'), P = S.J('spine'), grow = (r, e) => r.map((x) => [x[0], x[1] + e, x[2] + e, x[3], x[4]]);
    for (let i = 0; i < 5; i++) { const a = i * TAU / 5 - 0.6; for (const [K, r, n, D] of [[C, prof.chest, 0, disp], [I, prof.hips, 5, null], [P, prof.spine, 10, null]]) if (!S.lost(i + n)) K.lathe(grow(r, 0.06), list[Math.floor(S.n2(i + n + 0.5, 0.5, 6) * 4.99)], { a0: a + 0.03, a1: a + TAU / 5 - 0.03, seg: 6, disp: D, hole: S.hole(3, 3, i + n) }); }
  } else turned(S, prof, H, { f: fs, disp, inside: form === 'glow' });
  const C = S.J('chest'), P = S.J('spine'), I = S.J('hips');
  const over = (K, r, y0, y1, e, f, o = {}) => { const s = dense(r, 12).filter((x) => x[0] <= y0 * l + 1e-3 && x[0] >= y1 * l - 1e-3).map((x) => [x[0], x[1] + e, x[2] + e, x[3], x[4]]); if (s.length > 1) K.lathe(s, f, { seg: 20, hole: S.hole(5, 3, o.salt || 7), ...o }); };
  for (const s of [-1, 1]) { C.push(s * 2.62 * k, 3.35 * l, 0, 0, 0, -s * Math.PI / 2); C.lathe([[0.25, 0.8], [0, 1.0], [-0.25, 1.02]], form === 'viol' ? q.wood : q.d, { seg: 16 }); C.pop(); }
  const ringAt = (K, r, y, f, rr = 0.09) => { const e = dense(r, 24).reduce((a, b) => (Math.abs(b[0] - y * l) < Math.abs(a[0] - y * l) ? b : a)); K.ring(0, e[0], e[4] || 0, e[1] + 0.02, rr, f, { Rz: e[2] + 0.02, n: 24 }); };
  const front = (y) => { const e = dense(prof.chest, 24).reduce((a, b) => (Math.abs(b[0] - y * l) < Math.abs(a[0] - y * l) ? b : a)); return -(e[2] * disp(0, 0, e[0])) + (e[4] || 0); };
  if (w) switch (form) {
    case 'bodice': ringAt(P, prof.spine, 1.86, q.s2); ringAt(I, prof.hips, 3.1, q.s2); C.tube([[-1.5, 4.0, -0.95], [-0.7, 3.4, front(3.4) - 0.02], [0, 3.05, front(3.05) - 0.03], [0.7, 3.4, front(3.4) - 0.02], [1.5, 4.0, -0.95]].map((p) => [p[0] * k, p[1] * l, p[2]]), 0.07, q.s2, { seg: 5 }); break;
    case 'pearl': ringAt(P, prof.spine, 1.25, q.a, 0.1); C.ball(0, 3.5 * l, front(3.5) + 0.05, 0.2, q.g, { seg: 8, n: 5 }); break;
    case 'corset': over(C, prof.chest, 2.2, -0.1, 0.07, q.s2, { disp }); over(P, prof.spine, 2, -0.1, 0.07, q.s2); over(I, prof.hips, 3.3, 1.9, 0.07, q.s2); for (let i = 0; i < 5; i++) P.box(0, i * 0.4 * l, 1.2 * k, 0.8, 0.06, 0.06, q.lite, { ch: 0, r: [0, 0, i % 2 ? 0.3 : -0.3] }); ringAt(C, prof.chest, 2.2, q.a, 0.06); break;
    case 'lined': for (const s of [-1, 1]) { C.tube([[s * 2.2, 4.0, -0.7], [s * 1.7, 2.8, -1.5], [s * 1.3, 1.4, -1.32], [s * 1.0, 0, -1.02]].map((p) => [p[0] * k, p[1] * l, p[2] * k]), 0.075, q.g, { seg: 5 }); I.tube([[s * 1.1, 3.2, -1.0], [s * 1.8, 2.2, -1.24], [s * 2.5, 1.0, -0.86]].map((p) => [p[0] * k, p[1] * l, p[2] * k]), 0.075, q.g, { seg: 5 }); P.tube([[s * 1.0, 1.9, -0.98], [s * 0.86, 1.1, -0.92], [s * 1.1, 0, -1.02]].map((p) => [p[0] * k, p[1] * l, p[2] * k]), 0.075, q.g, { seg: 5 }); } break;
    case 'cuirass':
      over(C, prof.chest, 4.0, 0.9, 0.14, q.s, { disp, salt: 8 }); C.lathe([[4.75, 0.9], [4.4, 1.05], [4.05, 1.7, 1.25]].map((r) => [r[0] * l, r[1] * k, (r[2] || r[1]) * k]), q.s2, { seg: 18 }); C.bits(['#.....#', '##.#.##', '.#####.', '..###..', '...#...'], 0, 3.25 * l, front(3.25) - 0.2, 0.2, { '#': q.s2 }); ringAt(C, prof.chest, 0.9, q.s2, 0.12);
      for (let i = 0; i < 6; i++) { if (S.lost(i + 20)) continue; const a = (i + 0.5) * TAU / 6; I.push(Math.sin(a) * 2.5 * k, 1.9 * l, -Math.cos(a) * 1.65 * k + 0.15, 0, -a, 0); I.box(0, 0, 0, 2.3 * k, 1.9, 0.16, i % 2 ? q.s : q.s2, { ch: 0.05, r: [-0.16, 0, 0] }); I.pop(); } break;
    case 'desk': over(C, prof.chest, 3.95, -0.1, 0.07, q.s2, { disp, a0: 0.34, a1: TAU - 0.34 }); over(P, prof.spine, 2, -0.1, 0.07, q.s2, { a0: 0.24, a1: TAU - 0.24 }); over(I, prof.hips, 3.3, 1.5, 0.08, q.s2); for (let i = 0; i < 3; i++) C.disc(0, (2.4 - i * 0.75) * l, front(2.4 - i * 0.75) - 0.06, 0.12, q.a); C.box(-1.35 * k, 3.2 * l, -1.9 * k, 0.95, 0.42, 0.06, q.lite, { ch: 0.02, r: [0, 0.35, 0] }); C.text('ROSA', -1.37 * k, 3.2 * l, -1.96 * k, 0.05, q.ink, { r: [0, 0.35, 0] }); break;
    case 'viol': over(P, prof.spine, 2, -0.1, 0.08, q.wood); over(I, prof.hips, 3.3, 1.2, 0.08, q.wood); for (const s of [-1, 1]) C.tube([[s * 0.95, 2.3, -1.66], [s * 0.72, 2.0, -1.62], [s * 0.95, 1.4, -1.5], [s * 0.7, 1.1, -1.4]].map((p) => [p[0] * k, p[1] * l, p[2] * k - 0.12]), 0.09, q.ink, { seg: 5 }); for (let i = 0; i < 4; i++) C.rod([(i - 1.5) * 0.2, 3.7 * l, front(3.7) - 0.05], [(i - 1.5) * 0.16, 0.3 * l, front(1.0) - 0.05], 0.025, q.brass, { seg: 3 }); C.disc(0, 4.15 * l, -0.98 * k, 0.42, { ...q.d, pat: [PAT.perf, 0.4, 0.24, 0] }, { r: [-0.5, 0, 0] }); break;
    case 'filigree': for (const s of [-1, 1]) for (let j = 0; j < 2; j++) { const p = []; for (let i = 0; i <= 16; i++) { const t = i / 16, a = s * (0.15 + t * 1.6 + j * 0.5), y = (3.9 - t * 3.4 - j * 0.25) * l, r = at(prof.chest, y), z = at(prof.chest.map((x) => [x[0], x[2]]), y), n = disp(a, 0, y); p.push([Math.sin(a) * r * n * 1.02, y, -Math.cos(a) * z * n * 1.03]); } C.tube(p, 0.055, q.s2, { seg: 4 }); } ringAt(C, prof.chest, 4.1, q.s2, 0.09); ringAt(P, prof.spine, 1.2, q.s2, 0.12); I.bits(['..#..', '.###.', '#.#.#', '.###.', '..#..'], 0, 2.3 * l, -1.55 * k, 0.2, { '#': q.s2 }); break;
    case 'steward': over(C, prof.chest, 4.05, -0.1, 0.07, q.s2, { disp }); over(P, prof.spine, 2, -0.1, 0.07, q.s2); over(I, prof.hips, 3.3, 1.2, 0.08, q.s2); C.lathe([[4.5, 0.8, 0.76], [4.2, 1.3, 1.0]].map((r) => [r[0] * l, r[1] * k, r[2] * k]), q.a, { seg: 16 }); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) C.disc(s * 0.55 * k, (2.7 - i * 0.8) * l, front(2.7 - i * 0.8) - 0.08, 0.13, q.a); C.bits(['#..#..#', '.#####.', '...#...'], 1.35 * k, 3.35 * l, -1.86 * k, 0.13, { '#': q.brass }, { r: [0, -0.35, 0] }); ringAt(P, prof.spine, 0.6, q.a, 0.13); break;
    case 'scale': over(I, prof.hips, 3.3, -0.5, 0.05, { ...q.s2, pat: [PAT.scales, 0, 0, 0] }); over(P, prof.spine, 1.4, -0.1, 0.05, { ...q.s2, pat: [PAT.scales, 0, 0, 0] }); for (const s of [-1, 1]) for (let i = 0; i < 3; i++) C.box(s * 2.2 * k, (2.0 - i * 0.4) * l, -0.7, 0.7, 0.1, 0.3, q.ink, { ch: 0, r: [0, s * 0.9, 0.1 * s] }); break;
    case 'glow': C.ball(0, 2.6 * l, 0, [0.9, 1.2, 0.6], { ...q.g, glow: 0.7 }, { seg: 10, n: 6 }); P.rod([0, 0, 0], [0, 1.9 * l, 0], 0.4, { ...q.g, glow: 0.6 }); I.ball(0, 1.6 * l, 0.1, [1.0, 0.8, 0.6], { ...q.s2, k: KIND.glass, glow: 0.55 }, { seg: 10, n: 6 }); ringAt(P, prof.spine, 1.2, q.bare, 0.07); break;
    case 'studded': for (const y of [3.9, 0.2]) { const n = 16; for (let i = 0; i < n; i++) { const a = i / n * TAU, r = at(prof.chest, y * l), z = at(prof.chest.map((x) => [x[0], x[2]]), y * l), e = disp(a, 0, y * l); C.ball(Math.sin(a) * r * e, y * l, -Math.cos(a) * z * e, 0.1, q.a, { seg: 5, n: 3 }); } } over(P, prof.spine, 1.7, 1.05, 0.12, q.s2); P.box(0, 1.35 * l, -1.2 * k, 0.8, 0.62, 0.16, q.a, { ch: 0.05 }); C.tube([[0, 4.1, -1.0], [0, 3.0, front(3.0) + 0.0], [0, 1.4, front(1.4)], [0, 0, -1.12]].map((p) => [p[0], p[1] * l, p[2] - 0.02]), 0.05, q.lite, { seg: 4 }); break;
    case 'rivet': over(C, prof.chest, 3.7, -0.1, 0.08, q.s2, { disp }); over(P, prof.spine, 2, -0.1, 0.08, q.s2); over(I, prof.hips, 3.3, 0.4, 0.08, q.s2); for (const [K, r, y, D] of [[C, prof.chest, 3.6, disp], [C, prof.chest, 0.2, null], [I, prof.hips, 0.6, null]]) for (let i = 0; i < 18; i++) { const a = i / 18 * TAU, x = at(r, y * l) + 0.08, z = at(r.map((e) => [e[0], e[2]]), y * l) + 0.08, e = D ? D(a, 0, y * l) : 1; K.ball(Math.sin(a) * x * e, y * l, -Math.cos(a) * z * e + (K === I ? 0.2 : 0), 0.12, q.a, { seg: 5, n: 3 }); } break;
    case 'gown': over(C, prof.chest, 3.35, -0.1, 0.07, { ...q.s2, k: KIND.cloth, gloss: 0.7 }, { disp }); over(P, prof.spine, 2, -0.1, 0.07, { ...q.s2, k: KIND.cloth, gloss: 0.7 }); over(I, prof.hips, 3.3, 0.6, 0.09, { ...q.s2, k: KIND.cloth, gloss: 0.7 }); ringAt(P, prof.spine, 1.2, q.a, 0.1); C.bits(['#.#.#', '.###.', '..#..'], 0, 2.9 * l, front(2.9) - 0.12, 0.14, { '#': q.a }); break;
    case 'plain': if (d.text) C.text(d.text + String(100 + S.seed % 900), 1.2 * k, 3.5 * l, -1.9 * k, 0.07, q.ink, { r: [0, -0.35, 0] }); ringAt(P, prof.spine, 1.2, q.s2, 0.12); break;
    default: break;
  }
  return { hipsH: H[0], waistH: H[1], chestH: H[2], neckH: 1.15, neckR: 0.56 * k, collar: 0.66, chestW: 5.5 * k, chestD: 3.0 * k, waistW: 3.1 * k, waistD: 2.1 * k, hipsW: 6.0 * k, hipsD: 3.6 * k, hipsZ: 0.2, bust: 0.7,
    sh: [2.74 * k, 3.35 * l, 0], hip: [1.52 * k, 0.12], prof, disp };
}

// ================================================================================================= a basic's
function basic(S) {
  const g = S.g, q = S.f, d = S.d, form = d.torso, k = 1 + g.girth * 0.05, l = 1 + g.len * 0.03, H = [2.6 * l, 1.6 * l, 6.0 * l], w = S.q > 1;
  const C = S.J('chest'), P = S.J('spine'), I = S.J('hips');
  let out = { hipsH: H[0], waistH: H[1], chestH: H[2], neckH: 0.7, collar: 0.86, neckR: 0.6, chestW: 7.4 * k, chestD: 4.4 * k, waistW: 4.0 * k, waistD: 3.0 * k, hipsW: 5.4 * k, hipsD: 3.6 * k, hipsZ: 0, bust: 0, hip: [1.42 * k, 0] };
  const bellows = (r = 1.7, rz = 1.3) => P.lathe([[H[1] + 0.2, r * k, rz * k], [-0.2, r * k, rz * k]], { ...q.rub, pat: [PAT.rib, 0.42, 0.62, 0] }, { seg: 14 });
  const boxy = ['cabinet', 'keys', 'radio', 'arcade', 'filing', 'box', 'screen'].includes(form);
  if (boxy) {
    const W = out.chestW * (form === 'arcade' ? 0.92 : 1), D = out.chestD, y = H[2] / 2 + 0.05, sf = form === 'cabinet' ? VENT(q.s, 9, 0.7) : q.s, hh = H[2] * 0.98;
    if (S.open) { C.box(0, y, 0, W * 0.8, hh * 0.86, D * 0.7, q.d, { ch: 0.1 }); for (let i = 0; i < 4; i++) C.box((i - 1.5) * W * 0.17, y, -D * 0.34, 0.12, hh * 0.7, 0.9, fin('#2f6a45', { k: KIND.paint, gloss: 0.3 }), { ch: 0 }); C.wires(0.6, y, -D * 0.42, 4, 2.2); }
    if (S.q > 0) {
      const skip = []; for (const [i, n] of ['right', 'left', 'back', 'top'].entries()) if (S.lost(40 + i)) skip.push(n); if (S.q <= 1 && S.lost(45)) skip.push('front');
      C.box(0, y, 0, W, hh, D, q.s, { ch: form === 'radio' ? 0.5 : 0.2, f: { right: sf, left: sf }, skip, t: form === 'arcade' ? [1, 0.7] : [1, 1], tz: form === 'arcade' ? 0.55 : 0 });
    } else C.box(0, y, 0, W * 0.86, hh * 0.9, D * 0.8, q.d, { ch: 0.2 });
    bellows(1.8, 1.3); I.box(0, H[0] * 0.52, 0, out.hipsW, H[0] * 0.92, out.hipsD, q.s2, { ch: 0.26, b: [0.8, 0.86] });
    const z = -D / 2 - 0.02, F = (x, yy, ww, h2, f, o = {}) => C.box(x, yy, z - (o.d || 0.1) / 2, ww, h2, o.d || 0.1, f, { ch: o.ch ?? 0.03, ...o });
    if (w) switch (form) {
      case 'cabinet':
        for (let i = 0; i < 2; i++) { F(-0.9, 5.0 - i * 1.05, 4.0, 0.8, q.s2); F(-0.9, 5.02 - i * 1.05, 3.4, 0.13, q.dk, { d: 0.16 }); F(0.7, 4.78 - i * 1.05, 0.34, 0.2, { ...q.g, glow: i ? 0.15 : 0.9 }, { d: 0.18 }); }
        F(2.7, 4.6, 0.8, 1.2, q.red, { d: 0.24 }); F(0, 1.6, W * 0.8, 2.2, VENT(q.s, 6, 0.9)); C.text(d.text, 2.6, 5.7, z - 0.08, 0.12, q.ink); break;
      case 'keys': for (let r = 0; r < 4; r++) for (let i = 0; i < 9; i++) if (!S.lost(60 + r * 9 + i)) F(-2.8 + i * 0.7 + r * 0.1, 3.0 - r * 0.62, 0.54, 0.46, i === 0 || i === 8 ? q.a : q.s2, { d: 0.26, ch: 0.06 }); F(0, 0.55, 3.0, 0.4, q.s2, { d: 0.26, ch: 0.06 }); F(0, 4.7, 5.8, 1.3, q.dk, { d: 0.12 }); C.text('READY', 0.8, 4.7, z - 0.16, 0.17, q.g); break;
      case 'radio': C.disc(-1.7, 3.9, z - 0.05, 1.15, { ...q.s2, pat: [PAT.perf, 1.0, 0.34, 0] }); C.disc(1.7, 4.4, z - 0.08, 0.75, q.a, { th: 0.3 }); C.box(1.7, 4.7, z - 0.28, 0.1, 0.6, 0.06, q.ink, { ch: 0 }); for (let i = 0; i < 3; i++) { C.disc(0.9 + i * 0.8, 2.7, z - 0.14, 0.26, q.s2, { th: 0.3 }); } F(0, 1.4, 5.4, 0.9, q.dk); for (let i = 0; i < 14; i++) F(-2.4 + i * 0.37, 1.4, 0.05, i % 4 ? 0.3 : 0.55, q.lite, { d: 0.14, ch: 0 }); F(0.6, 1.4, 0.08, 0.8, { ...q.red, glow: 0.7 }, { d: 0.18, ch: 0 }); for (const [x, yy] of [[-3.2, 0.6], [3.2, 0.6], [-3.2, 5.5], [3.2, 5.5]]) S.screw(C, x, yy, z - 0.06, 0.2); break;
      case 'arcade': F(0, 3.9, 5.2, 2.6, q.dk, { d: 0.14, r: [-0.11, 0, 0] }); for (let i = 0; i < 4; i++) C.box((i - 1.5) * 1.1, 4.0 + (i % 2) * 0.6, z - 0.0 + 0.1, 0.7, 0.08, 0.06, q.g, { ch: 0, r: [-0.11, 0, i * 0.7] }); C.box(0, 1.7, z - 0.55, 5.6, 0.36, 1.3, q.s2, { ch: 0.08, r: [0.2, 0, 0] }); C.rod([-1.6, 1.8, z - 0.6], [-1.6, 2.6, z - 0.75], 0.1, q.bare); C.ball(-1.6, 2.7, z - 0.77, 0.3, q.red, { seg: 8, n: 6 }); for (let i = 0; i < 3; i++) C.disc(0.2 + i * 0.75, 1.98, z - 0.62 - (i % 2) * 0.25, 0.26, [q.a, q.g, q.a][i], { r: [Math.PI / 2 - 0.2, 0, 0] }); F(0, 0.5, 1.6, 0.7, q.s2); F(-0.3, 0.5, 0.1, 0.4, q.dk, { d: 0.16 }); F(0.3, 0.5, 0.1, 0.4, q.dk, { d: 0.16 }); break;
      case 'filing': for (let i = 0; i < 3; i++) { F(0, 5.0 - i * 1.85, 6.2, 1.6, q.s2, { d: 0.22, ch: 0.08 }); F(0, 5.35 - i * 1.85, 1.7, 0.45, q.lite, { d: 0.3 }); F(0, 4.75 - i * 1.85, 1.2, 0.2, q.bare, { d: 0.46 }); } break;
      case 'screen': F(0, 3.2, 6.2, 4.7, q.dk, { d: 0.22, ch: 0.1 }); F(0, 3.2, 5.7, 4.2, { ...q.g, glow: S.q > 2 ? 0.75 : 0.25, c: fin(S.P.s2).c }, { d: 0.26, ch: 0.02 }); C.text('WELCOME', 0, 4.5, z - 0.3, 0.16, { ...q.lite, glow: 0.9 }); C.bits(['.###.', '#.#.#', '#####', '#...#', '.###.'], 0, 3.0, z - 0.3, 0.3, { '#': { ...q.lite, glow: 0.9 } }); F(0, 1.55, 3.0, 0.6, q.a, { d: 0.32, ch: 0.1 }); C.text('HELP', 0, 1.55, z - 0.36, 0.09, q.ink); break;
      default: F(0, 3.6, 4.4, 2.6, q.s2, { d: 0.2, ch: 0.1 }); if (d.band) F(0, 1.35, W * 1.0, 0.7, q.a, { d: 0.12 }); if (d.text) { C.text(d.text, 0, 3.6, z - 0.24, 0.24, q.lite); C.text(d.text, 0, 3.4, D / 2 + 0.05, 0.42, q.lite, { r: [0, Math.PI, 0] }); } break;
    }
    out.prof = { chest: [[H[2], W * 0.54, D * 0.56], [0, W * 0.54, D * 0.56]], spine: [[H[1], 2.6 * k, 1.9 * k], [0, 2.6 * k, 1.9 * k]], hips: [[H[0], 2.9 * k, 2.0 * k], [0, 2.7 * k, 1.9 * k], [-0.4, 1.4 * k, 1.2 * k]], sq: 0.7 };
    out.sh = [W / 2 + 0.02, 4.6 * l, 0];
  } else if (form === 'frame' || form === 'loom') {
    // open to look at: ribs, a drum, the things that turn
    const loom = form === 'loom', W = 5.8 * k;
    for (const s of [-1, 1]) for (const z of [-1.4, 1.4]) C.rod([s * W * 0.42, 0.2, z * k], [s * W * 0.5, 5.6 * l, z * k], 0.24, q.s, { seg: 7 });
    for (const y of [0.3, 2.0, 3.8, 5.5]) { const e = W * (0.42 + y * 0.015); for (const z of [-1.4, 1.4]) C.box(0, y * l, z * k, e * 2, 0.3, 0.3, q.s, { ch: 0.06 }); for (const s of [-1, 1]) C.box(s * e, y * l, 0, 0.3, 0.3, 2.8 * k, q.s, { ch: 0.06 }); }
    if (loom) { for (let i = 0; i < 5; i++) { const x = (i - 2) * 0.95; C.rod([x, 0.6, -0.9], [x, 3.4, -0.9], 0.12, q.brass); C.lathe([[2.9, 0.16], [2.7, 0.4], [1.4, 0.44], [1.1, 0.16]].map((r) => [r[0], r[1], r[1], x, -0.9]), fin(['#b8433a', '#3f6aa8', '#d8b04a', '#4a8a5a', '#8a4a8a'][i], { k: KIND.cloth, pat: [PAT.rib, 0.16, 0.3, 0] }), { seg: 9 }); } S.plate(C, 2, 0, 4.7 * l, -1.6 * k, W * 0.92, 1.6, 0.24, q.s, { ch: 0.1 }); if (w) C.text('CALDER ' + d.text, 0, 4.7 * l, -1.75 * k, 0.11, q.brass); } else { C.push(0, 2.9, 0, 0, 0, Math.PI / 2); C.lathe([[1.7, 1.1], [-1.7, 1.1]], { ...q.a, pat: [PAT.rib, 0.5, 0.4, 0] }, { seg: 14, cap: q.bare }); C.pop(); for (const s of [-1, 1]) { C.rod([s * 1.3, 4.0, -0.8], [s * 1.3, 5.2, -0.8], 0.32, { ...q.g, k: KIND.glass, glow: S.q > 0 ? 0.55 : 0 }); C.lathe([[4.05, 0.42], [3.8, 0.42]].map((r) => [r[0], r[1], r[1], s * 1.3, -0.8]), q.brass, { seg: 9, cap: true }); } C.wires(0, 4.9, -1.2, 5, 4.2, { spread: 1.6 }); S.plate(C, 2, 0, 0.9, -1.55 * k, 3.6, 1.1, 0.14, q.s2, { ch: 0.04 }); if (w) C.text('UNIT ' + d.text, 0, 0.9, -1.66 * k, 0.12, q.ink); }
    C.box(0, 5.8 * l, 0, W * 1.02, 0.4, 3.2 * k, q.s2, { ch: 0.1 }); P.rod([0, -0.2, 0], [0, H[1] + 0.2, 0], 0.7, q.bare); for (const s of [-1, 1]) P.rod([s * 1.2, -0.2, 0.3], [s * 1.2, H[1] + 0.2, 0.3], 0.2, q.a); I.box(0, H[0] * 0.55, 0, 4.4 * k, H[0] * 0.6, 2.6 * k, q.s2, { ch: 0.2 }); I.push(0, 0, 0, 0, 0, Math.PI / 2); I.lathe([[2.1, 0.7], [-2.1, 0.7]], q.d, { seg: 10, cap: q.bare }); I.pop();
    out = { ...out, chestW: W, chestD: 3.4 * k, prof: { chest: [[H[2], W * 0.56, 1.9 * k], [0, W * 0.46, 1.8 * k]], spine: [[H[1], 1.8 * k, 1.4 * k], [0, 1.8 * k, 1.4 * k]], hips: [[H[0], 2.4 * k, 1.5 * k], [0, 2.3 * k, 1.4 * k], [-0.4, 1.2, 1.0]], sq: 0.6 }, sh: [W / 2 + 0.05, 4.8 * l, 0] };
  } else {
    // turned or moulded: barrels, boilers, eggs, dummies
    const T = {
      barrel: [[6.0, 1.2, 1.1], [5.8, 2.5, 1.9], [5.0, 3.3, 2.4], [3.0, 3.5, 2.6], [1.0, 3.1, 2.3], [0, 2.4, 1.8]], boiler: [[6.0, 1.4, 1.2], [5.7, 2.9, 2.2], [5.3, 3.4, 2.5], [0.7, 3.4, 2.5], [0.2, 2.8, 2.1], [0, 2.2, 1.7]],
      fridge: [[6.0, 2.2, 1.4], [5.8, 3.1, 2.0], [5.2, 3.5, 2.3], [0.6, 3.5, 2.3], [0.1, 3.0, 1.9], [0, 2.4, 1.5]], conical: [[6.0, 1.3, 1.1], [5.7, 2.2, 1.7], [3.0, 3.0, 2.2], [0.4, 3.7, 2.7], [0, 3.5, 2.5]],
      smooth: [[6.02, 0.7, 0.66], [5.8, 1.7, 1.2], [5.3, 3.0, 1.6], [4.6, 3.3, 1.84], [3.2, 3.1, 1.86], [1.4, 2.6, 1.62], [0, 2.2, 1.44]], form: [[6.02, 0.66, 0.62], [5.8, 1.7, 1.15], [5.3, 2.9, 1.5], [4.5, 3.1, 1.9], [3.2, 2.9, 1.9], [1.4, 2.4, 1.56], [0, 2.0, 1.36]],
      facet: [[6.0, 1.1, 0.9], [5.6, 3.1, 1.5], [4.6, 3.6, 2.0], [2.4, 3.0, 1.9], [0, 2.2, 1.5]], egg: [[6.0, 1.0, 0.9], [5.6, 2.2, 1.7], [4.4, 3.1, 2.3], [2.4, 3.4, 2.6], [0.8, 3.0, 2.3], [0, 2.3, 1.8]],
      waistcoat: [[6.02, 0.8, 0.76], [5.8, 1.9, 1.3], [5.2, 3.1, 1.7], [4.2, 3.3, 1.95], [2.6, 3.1, 2.0], [1.0, 2.8, 1.8], [0, 2.5, 1.6]] }[form] || [[6, 1, 1], [5.6, 3, 1.8], [0, 2.4, 1.6]];
    const c = T.map((r) => [r[0] * l, r[1] * k, r[2] * k]), sm = ['smooth', 'form', 'waistcoat', 'facet'].includes(form), sq = { fridge: 0.55, facet: 0.4, waistcoat: 0.12 }[form] || 0;
    const wr = c[c.length - 1], prof = { chest: c, spine: sm ? [[H[1], wr[1], wr[2]], [H[1] * 0.5, wr[1] * 0.92, wr[2] * 0.94], [0, wr[1] * 1.04, wr[2] * 1.04]] : [[H[1], 1.9 * k, 1.5 * k], [0, 1.9 * k, 1.5 * k]], hips: sm ? [[H[0], wr[1] * 1.04, wr[2] * 1.04], [H[0] * 0.6, 2.7 * k, 1.72 * k], [H[0] * 0.2, 2.74 * k, 1.76 * k], [-0.3, 1.9 * k, 1.3 * k], [-0.6, 0.6, 0.5]] : [[H[0], 1.8 * k, 1.4 * k], [H[0] * 0.8, 2.6 * k, 1.9 * k], [0.2, 2.6 * k, 1.9 * k], [-0.2, 1.9 * k, 1.4 * k]] };
    if (sm) turned(S, prof, H, { seg: form === 'facet' ? 8 : 20 });
    else {
      if (S.open) { C.lathe([[5.2, 1.2], [0.6, 1.2]], q.d, { seg: 10 }); C.box(0, 3, -0.9, 2.6, 2.6, 1.2, q.bare, { ch: 0.15 }); C.wires(0.4, 3.4, -1.7, 4, 2.4); }
      const cc = S.open ? dense(c, 9) : c; C.lathe(cc, q.s, { seg: 20, sq, hole: S.hole(5, 3, 1) }); bellows(1.9, 1.5); I.lathe(prof.hips, q.s2, { seg: 18, sq: sq * 0.8, bot: true });
    }
    const zf = (y) => -at(c.map((r) => [r[0], r[2]]), y) - 0.03, xf = (y) => at(c, y);
    const rim = (y, f, r = 0.1) => C.ring(0, y, 0, xf(y) + 0.02, r, f, { Rz: -zf(y) + 0.0, n: 26, seg: 5 });
    if (w) switch (form) {
      case 'barrel': for (const s of [-1, 1]) for (let i = 0; i < 4; i++) C.ball(s * 0.8, (4.6 - i * 1.1) * l, zf((4.6 - i * 1.1) * l), 0.24, q.a, { seg: 7, n: 4 }); rim(5.4 * l, q.a); rim(0.8 * l, q.s2, 0.16); C.text(d.text || 'C', 0, 5.1 * l, zf(5.1 * l) - 0.1, 0.16, q.a); break;
      case 'boiler': rim(5.3 * l, q.s2, 0.2); rim(0.7 * l, q.s2, 0.2); for (let i = 0; i < 18; i++) for (const y of [4.9, 1.1]) { const a = i / 18 * TAU; C.ball(Math.sin(a) * 3.42 * k, y * l, -Math.cos(a) * 2.52 * k, 0.13, q.bare, { seg: 5, n: 3 }); } C.disc(0, 2.7 * l, zf(2.7) - 0.05, 1.25, q.s2, { th: 0.3, n: 18 }); for (let i = 0; i < 4; i++) C.box(0, (2.0 + i * 0.45) * l, zf(2.7) - 0.24, 1.6, 0.2, 0.1, { ...q.g, glow: S.q > 0 ? 0.95 : 0 }, { ch: 0 }); C.box(1.1, 2.7 * l, zf(2.7) - 0.26, 0.2, 0.7, 0.2, q.a, { ch: 0.04 }); break;
      case 'fridge': C.box(0, 3.9 * l, zf(3.9) - 0.0, 5.6 * k, 0.12, 0.1, q.ink, { ch: 0 }); C.rod([2.2, 4.4, zf(4.4) - 0.2], [2.2, 5.2, zf(5) - 0.2], 0.13, q.bare); C.rod([2.2, 1.8, zf(2.6) - 0.2], [2.2, 3.5, zf(3) - 0.2], 0.13, q.bare); C.bits(['#..#', '####', '.##.', '####', '#..#'], -1.6, 4.9 * l, zf(4.9) - 0.03, 0.2, { '#': q.a }); C.text(d.text, -1.4, 1.2 * l, zf(1.2) - 0.03, 0.15, q.s2); rim(0.5 * l, q.s2, 0.13); break;
      case 'conical': C.lathe(band(c, 4.2 * l, 3.0 * l, 0.05, 2).map((r) => [r[0], r[1], at(c.map((e) => [e[0], e[2]]), r[0]) + 0.05]), { ...q.s2, gloss: 0.7 }, { seg: 20 }); C.lathe(band(c, 1.9 * l, 0.9 * l, 0.05, 2).map((r) => [r[0], r[1], at(c.map((e) => [e[0], e[2]]), r[0]) + 0.05]), { ...q.s2, gloss: 0.7 }, { seg: 20 }); break;
      case 'form': for (const s of [-1, 1]) C.tube([[s * 1.4, 5.4, -1.2], [s * 1.3, 4.2, -1.75], [s * 1.0, 2.0, -1.62], [s * 0.9, 0, -1.26]].map((p) => [p[0] * k, p[1] * l, p[2] * k]), 0.04, q.ink, { seg: 3 }); C.tube([[0, 5.7, -0.9], [0, 4.4, -1.93], [0, 2, -1.72], [0, 0, -1.4]].map((p) => [p[0], p[1] * l, p[2] * k]), 0.05, q.brass, { seg: 4 }); for (const y of [4.4, 1.2]) C.disc(0, y * l, zf(y * l) - 0.02, 0.26, q.brass, { th: 0.24 }); C.text('9', -1.7, 4.9 * l, -1.55, 0.16, q.ink, { r: [0, 0.5, 0] }); break;
      case 'smooth': if (d.line) { C.ring(0, 4.3 * l, zf(4.3 * l) + 0.02, 0.6, 0.09, q.g, { r: [Math.PI / 2, 0, 0], n: 20 }); } if (d.seam) { rim(3.0 * l, q.ink, 0.03); C.tube([[0, 5.8, -1.2], [0, 4.4, -1.86], [0, 3.0, -1.88]].map((p) => [p[0], p[1] * l, p[2] * k]), 0.03, q.ink, { seg: 3 }); } if (!d.line) S.decal(C, 1.5, 4.7 * l, -1.66 * k, 1.3, { r: [0, -0.42, 0] }); break;
      case 'facet': C.box(0, 4.2 * l, zf(4.2 * l) - 0.02, 2.2, 0.12, 0.08, q.g, { ch: 0 }); for (const s of [-1, 1]) C.box(s * 1.9, 2.6 * l, zf(2.6) + 0.3, 1.0, 1.6, 0.14, VENT(q.a, 4, 0.8), { ch: 0.04, r: [0, -s * 0.5, 0] }); break;
      case 'egg': C.disc(0, 3.2 * l, zf(3.2 * l) - 0.0, 1.35, q.s2, { th: 0.2, n: 20 }); C.text(d.text || 'K', 0, 3.2 * l, zf(3.2 * l) - 0.13, 0.32, q.s); for (const s of [-1, 1]) C.disc(s * 1.5, 1.2 * l, zf(1.2 * l) + 0.2, 0.22, q.a, { r: [0, -s * 0.4, 0] }); break;
      case 'waistcoat': { const v = dense(c, 14).filter((r) => r[0] < 5.4 * l).map((r) => [r[0], r[1] + 0.07, r[2] + 0.07]); C.lathe(v, q.s2, { seg: 20, a0: 0.3, a1: TAU - 0.3, hole: S.hole(5, 3, 4) }); for (let i = 0; i < 4; i++) C.disc(0, (4.2 - i * 0.95) * l, zf((4.2 - i * 0.95) * l) - 0.03, 0.14, q.brass); C.lathe([[6.7, 1.0, 0.95], [6.2, 1.25, 1.1], [5.7, 2.0, 1.35]].map((r) => [r[0] * l, r[1] * k, r[2] * k]), q.brass, { seg: 18 }); C.tube([[-0.4, 3.0, -2.06], [-1.0, 2.5, -2.02], [-1.7, 3.1, -1.8]].map((p) => [p[0] * k, p[1] * l, p[2] * k]), 0.05, q.brass, { seg: 4 }); break; }
      default: break;
    }
    out.chestW = xf(4.6 * l) * 2; out.chestD = -zf(3.4 * l) * 2; out.prof = { ...prof, sq };
    out.sh = [xf(4.7 * l) + (sm ? -0.05 : 0.12), 4.75 * l, 0]; if (form === 'conical') out.sh = [xf(4.9 * l) + 0.35, 4.9 * l, 0];
    if (sm) { out.neckR = 0.66; out.waistW = wr[1] * 2; out.waistD = wr[2] * 2; }
    for (const s of [-1, 1]) { C.push(s * (out.sh[0] - 0.24), out.sh[1], 0, 0, 0, -s * Math.PI / 2); C.lathe([[0.3, 0.86], [0, 1.02], [-0.4, 1.04]], sm ? q.s2 : q.d, { seg: 14 }); C.pop(); }
  }
  return out;
}

// ================================================================================================= a labor robot's
function labor(S) {
  const z0 = S.d.size || 1, g = S.g, q = S.f, d = S.d, form = d.torso, k = (1 + g.girth * 0.05) * z0, l = (1 + g.len * 0.03) * z0, H = [3.4 * l, 1.6 * l, 8.0 * l], w = S.q > 1;
  const C = S.J('chest'), P = S.J('spine'), I = S.J('hips'), big = form === 'heavy' ? 1.12 : 1, W = 10.2 * k * big, D = 5.6 * k * big, y0 = 4.1 * l;
  const F = (x, y, ww, hh, f, o = {}) => C.box(x * k, y * l, (o.z ?? -D / 2) - (o.d || 0.14) / 2, ww * k, hh * l, o.d || 0.14, f, { ch: o.ch ?? 0.05, ...o });
  // the frame, whatever is bolted on to it: a spine as thick as a leg, two pumps, hoses down into the pelvis
  P.lathe([[H[1] + 0.3, 1.5 * k, 1.3 * k], [-0.3, 1.5 * k, 1.3 * k]], { ...q.rub, pat: [PAT.rib, 0.5, 0.6, 0] }, { seg: 14 }); for (const s of [-1, 1]) { P.rod([s * 2.2 * k, -0.4, -0.4], [s * 2.0 * k, H[1] + 0.4, -0.4], 0.42 * k, q.d); P.rod([s * 2.2 * k, -0.2, -0.4], [s * 2.1 * k, H[1] * 0.6, -0.4], 0.24 * k, q.bare); }
  I.push(0, 0.1, 0, 0, 0, Math.PI / 2); I.lathe([[2.6 * k, 1.05 * k], [-2.6 * k, 1.05 * k]], q.d, { seg: 12, cap: q.bare }); I.pop();
  if (S.open) { C.box(0, y0, 0, W * 0.62, 6.0 * l, D * 0.56, q.d, { ch: 0.3 }); for (const s of [-1, 1]) { C.rod([s * 1.7 * k, 1.4 * l, -D * 0.34], [s * 1.7 * k, 6.6 * l, -D * 0.34], 0.6 * k, q.bare, { seg: 9 }); C.tube([[s * 1.7 * k, 1.4 * l, -D * 0.36], [s * 1.0 * k, 0.4 * l, -D * 0.42], [s * 0.6 * k, -0.4 * l, -D * 0.2]], 0.2 * k, q.rub, { seg: 6 }); } C.wires(0.5, 5.0 * l, -D * 0.42, 5, 3.0); }
  const pel = (f, ww = 6.6, h = 0.8) => S.plate(I, 1, 0, H[0] * 0.56, 0, ww * k, H[0] * h, D * 0.8, f, { ch: 0.34, b: [0.66, 0.8] });
  const slab = (i, f, o = {}) => S.plate(C, i, 0, y0 + 0.1 * l, 0, W * (o.w || 1), 7.4 * l * (o.h || 1), D * (o.dp || 1), f, { ch: o.ch ?? 0.6, t: o.t || [0.92, 0.84], b: o.b || [0.82, 0.88], ...o });
  let sh = [W / 2 - 0.1, 5.9 * l, 0], prof = { chest: [[H[2], W * 0.5, D * 0.5], [0, W * 0.44, D * 0.48]], spine: [[H[1], 2.6 * k, 2 * k], [0, 2.6 * k, 2 * k]], hips: [[H[0], 3.3 * k, 2.3 * k], [0, 2.8 * k, 2.1 * k]], sq: 0.6 };
  switch (form) {
    case 'hrp':
      // a pilot's seat with the pilot taken out: a broad yoke, a narrow breastplate, a wide box at the waist
      slab(2, q.s, { w: 0.94, h: 0.86 }); S.plate(C, 3, 0, 4.6 * l, -D / 2 - 0.2, 4.4 * k, 6.2 * l, 0.7, q.s, { ch: 0.3, b: [0.82, 1] });
      if (w) { C.disc(0, 5.9 * l, -D / 2 - 0.58, 0.55 * k, { ...q.s, pat: [PAT.perf, 0.5 * k, 0.26, 0] }); C.disc(0, 4.2 * l, -D / 2 - 0.58, 0.95 * k, { ...q.s, pat: [PAT.perf, 0.85 * k, 0.3, 0] }); }
      S.plate(C, 4, 0, 0.9 * l, -0.2, W * 0.96, 2.9 * l, D * 1.08, q.s, { ch: 0.4, b: [0.95, 0.9] }); if (w) { C.text(d.text, 2.6 * k, 1.3 * l, -D * 0.54 - 0.24, 0.24 * k, q.a); F(0, 1.2, 1.2, 0.36, q.dk, { z: -D * 0.54 - 0.2 }); } pel(q.s, 6.2); break;
    case 'p3': {
      const r = [[8.0, 1.4, 1.2], [7.7, 3.4, 2.1], [6.9, 4.7, 2.7], [5.0, 4.9, 2.9], [2.6, 4.4, 2.8], [0.6, 3.6, 2.4], [0, 2.8, 2.0]].map((e) => [e[0] * l, e[1] * k, e[2] * k, 0, 0, 0.4]);
      const rr = S.open ? dense(r, 9) : r; C.lathe(rr, q.s, { seg: 22, hole: S.hole(5, 3, 2) });
      S.plate(C, 3, 0, 1.0 * l, -0.3, 8.4 * k, 2.2 * l, 5.8 * k, q.s, { ch: 0.5, b: [0.9, 0.9] }); if (w) { C.box(0, 5.0 * l, -2.95 * k, 3.6 * k, 4.2 * l, 0.3, q.s, { ch: 0.12 }); if (d.laurel) { C.bits(['.#...#.', '##...##', '#.#.#.#', '.#.#.#.', '..#.#..'], 0, 5.4 * l, -3.14 * k, 0.34 * k, { '#': q.a }); F(0, 3.0, 3.0, 0.3, q.s2, { z: -3.1 * k }); } else { C.text(d.text, 0, 5.8 * l, -3.13 * k, 0.24 * k, q.a); C.text('PROTO', 0, 4.4 * l, -3.13 * k, 0.12 * k, q.ink); } C.text('SERIAL ' + (100 + S.seed % 900), 0, 1.3 * l, -3.24 * k, 0.1 * k, q.ink); }
      I.lathe([[3.3, 2.6, 2.0], [2.6, 3.2, 2.3], [0.8, 3.1, 2.3], [0, 2.2, 1.7]].map((e) => [e[0] * l, e[1] * k, e[2] * k, 0, 0, 0.4]), q.s, { seg: 20, hole: S.hole(5, 2, 5), bot: true }); sh = [4.75 * k, 5.9 * l, 0]; prof = { ...prof, chest: r }; break;
    }
    case 'boiler': case 'barrel': {
      const r = [[8.0, 1.6, 1.4], [7.6, 3.6, 2.7], [7.0, 4.6, 3.3], [1.4, form === 'barrel' ? 4.3 : 4.6, form === 'barrel' ? 3.0 : 3.3], [0.6, 3.9, 2.8], [0, 2.8, 2.0]].map((e) => [e[0] * l, e[1] * k, e[2] * k]), z = -3.35 * k;
      C.lathe(S.open ? dense(r, 9) : r, q.s, { seg: 20, hole: S.hole(5, 3, 2) }); for (const y of [6.8, 1.6]) C.ring(0, y * l, 0, at(r, y * l) + 0.02, 0.24 * k, q.s2, { Rz: at(r.map((e) => [e[0], e[2]]), y * l) + 0.02, n: 24 });
      if (form === 'boiler' && w) { for (let i = 0; i < 22; i++) for (const y of [6.3, 2.1]) { const a = i / 22 * TAU; C.ball(Math.sin(a) * 4.62 * k, y * l, -Math.cos(a) * 3.32 * k, 0.17 * k, q.bare, { seg: 5, n: 3 }); } C.disc(1.4 * k, 5.0 * l, z - 0.15, 1.15 * k, q.a, { th: 0.5, n: 20 }); C.disc(1.4 * k, 5.0 * l, z - 0.44, 0.94 * k, q.lite, { n: 18, th: 0.06 }); for (let i = 0; i < 7; i++) { const a = -2.2 + i * 0.73; C.box((1.4 - Math.sin(a) * 0.7) * k, (5.0 * l + Math.cos(a) * 0.7 * k), z - 0.5, 0.08, 0.2, 0.03, i > 4 ? q.red : q.dk, { ch: 0, r: [0, 0, a] }); } C.box(1.4 * k, 5.2 * l, z - 0.54, 0.09, 0.9 * k, 0.04, q.red, { ch: 0, r: [0, 0, 0.6] }); C.disc(-1.3 * k, 3.2 * l, z - 0.12, 1.2 * k, q.s2, { th: 0.36, n: 18 }); for (let i = 0; i < 3; i++) C.box(-1.3 * k, (2.7 + i * 0.5) * l, z - 0.34, 1.5 * k, 0.22, 0.1, { ...q.g, glow: S.q > 0 ? 0.95 : 0 }, { ch: 0 }); }
      if (form === 'barrel' && w) { C.lathe(band(r, 5.0 * l, 3.9 * l, 0.06, 2).map((e) => [e[0], e[1], at(r.map((x) => [x[0], x[2]]), e[0]) + 0.06]), q.s2, { seg: 20 }); if (d.text) C.text(d.text, 0, 4.45 * l, z - 0.08, 0.3 * k, q.a); if (d.straw) for (let i = 0; i < 12; i++) { const a = S.n2(i, 1, 1) * TAU; C.rod([Math.sin(a) * 1.6, 7.7 * l, -Math.cos(a) * 1.4], [Math.sin(a) * 3.2, (8.2 + S.n2(i, 2, 2)) * l, -Math.cos(a) * 2.6], 0.06, fin('#dcc06a', { k: KIND.hair })); } }
      pel(q.s2); sh = [4.7 * k, 5.9 * l, 0]; prof = { ...prof, chest: r }; break;
    }
    case 'lattice': {
      const hw = W * 0.42, hd = D * 0.42;
      for (const x of [-1, 1]) for (const z of [-1, 1]) C.box(x * hw, y0, z * hd, 0.6 * k, 7.4 * l, 0.6 * k, q.s, { ch: 0.08 });
      for (const y of [0.6, 4.1, 7.7]) { for (const z of [-1, 1]) C.box(0, y * l, z * hd, hw * 2, 0.6 * l, 0.5 * k, q.s, { ch: 0.08 }); for (const x of [-1, 1]) C.box(x * hw, y * l, 0, 0.5 * k, 0.6 * l, hd * 2, q.s, { ch: 0.08 }); }
      for (const [i, a, b] of [[1, 0.8, 4.0], [2, 4.2, 7.5]]) for (const z of [-1, 1]) { if (!S.lost(i * 3 + z)) C.rod([-hw, a * l, z * hd], [hw, b * l, z * hd], 0.2 * k, q.s2, { seg: 5 }); if (!S.lost(i * 5 + z)) C.rod([hw, a * l, z * hd], [-hw, b * l, z * hd], 0.2 * k, q.s2, { seg: 5 }); }
      C.box(0, 3.6 * l, 0.3, W * 0.42, 5.0 * l, D * 0.5, q.d, { ch: 0.3, f: { front: VENT(q.d, 7, 0.7) } }); C.rod([-1.4 * k, 1.4 * l, -1.6 * k], [-1.4 * k, 5.6 * l, -1.6 * k], 0.5 * k, q.a, { seg: 9 }); if (w) { F(1.5, 6.2, 3.6, 1.6, q.a, { z: -hd - 0.3 }); C.text(d.text, 1.5 * k, 6.2 * l, -hd - 0.52, 0.22 * k, q.dk); } pel(q.s, 6.0); break;
    }
    case 'block': slab(2, q.s, { ch: 0.28, t: [1, 0.96], b: [0.92, 0.94] }); if (w) {
      if (S.p.key === 'mason') { F(0, 5.6, 5.4, 0.9, q.a, { d: 0.3 }); C.push(0, 5.6 * l, -D / 2 - 0.34, 0, 0, Math.PI / 2); C.lathe([[1.9 * k, 0.3 * k], [-1.9 * k, 0.3 * k]], { ...q.g, k: KIND.glass, glow: 0.35 }, { seg: 8, cap: true }); C.pop(); C.box(0.2, 5.6 * l, -D / 2 - 0.62, 0.5, 0.36, 0.1, q.lite, { ch: 0.02 }); for (const x of [-0.6, 0.6]) C.box(x * k, 5.6 * l, -D / 2 - 0.66, 0.07, 0.6, 0.05, q.dk, { ch: 0 }); }
      F(0, 2.6, 7.4, 2.4, VENT(q.s2, 6, 0.9)); if (d.text) C.text(d.text, 3.0 * k, 7.0 * l, -D / 2 - 0.06, 0.28 * k, q.lite); if (d.lamps) for (const x of [-3.4, 3.4]) { C.disc(x * k, 5.4 * l, -D / 2 - 0.25, 0.85 * k, q.bare, { th: 0.5 }); C.disc(x * k, 5.4 * l, -D / 2 - 0.55, 0.66 * k, q.g, { th: 0.08 }); } } pel(q.s2, 7.0); break;
    case 'guard': case 'riot': case 'mil': case 'heavy': {
      const mil = form === 'mil' || form === 'heavy';
      slab(2, q.s, { ch: 0.7, t: [0.96, 0.8], b: [0.72, 0.86] });
      for (const s of [-1, 1]) S.plate(C, 4 + s, s * W * 0.235, 5.7 * l, -D / 2 - 0.25, W * 0.44, 3.3 * l, 0.8, form === 'riot' ? q.s2 : q.s, { ch: 0.32, r: [0.08, s * -0.12, 0] });
      S.plate(C, 7, 0, 2.5 * l, -D / 2 + 0.05, W * 0.52, 3.0 * l, 0.7, q.s2, { ch: 0.24, b: [0.8, 1] });
      S.plate(C, 8, 0, 8.15 * l, 0.2, W * 0.5, 1.3 * l, D * 0.78, q.s2, { ch: 0.36, t: [0.8, 0.8] });
      if (w) { if (form === 'guard') { F(0, 4.0, 8.4, 0.6, q.s2, { z: -D / 2 - 0.62 }); C.bits(['.###.', '#####', '#####', '.###.', '..#..'], 2.5 * k, 6.1 * l, -D / 2 - 0.78, 0.3 * k, { '#': q.a }, { r: [0, -0.12, 0] }); if (d.text) C.text(d.text, -2.4 * k, 6.1 * l, -D / 2 - 0.78, 0.18 * k, q.lite, { r: [0, 0.12, 0] }); }
        if (form === 'riot') { F(0, 4.05, 5.2, 0.8, q.a, { z: -D / 2 - 0.66 }); C.text(d.text || 'RIOT', 0, 4.05 * l, -D / 2 - 0.86, 0.13 * k, q.dk); }
        if (mil) { C.bits(['..#..', '..#..', '#####', '.###.', '.#.#.'], 2.4 * k, 6.0 * l, -D / 2 - 0.78, 0.26 * k, { '#': q.a }, { r: [0, -0.12, 0] }); C.text(d.text, -2.3 * k, 6.0 * l, -D / 2 - 0.78, 0.2 * k, q.a, { r: [0, 0.12, 0] }); for (let i = 0; i < 3; i++) F(-2.4 + i * 2.4, 1.7, 1.7, 1.7, q.s2, { z: -D / 2 - 0.3, d: 0.6, ch: 0.14 }); }
        if (form === 'heavy') for (const s of [-1, 1]) { F(s * 3.1, 3.4, 2.2, 1.9, VENT(q.d, 5, 0.9), { z: -D / 2 - 0.1 }); if (d.hazard) S.plate(C, 12 + s, s * W * 0.235, 7.7 * l, -D / 2 - 0.1, W * 0.44, 0.6 * l, 0.7, { ...q.s2, pat: [PAT.hazard, 1.8, 0, 0] }, { ch: 0.06, scar: false }); } }
      pel(q.s, 6.8); S.plate(I, 2, 0, H[0] * 0.4, -D * 0.42, 2.8 * k, 3.0 * l, 0.6, q.s2, { ch: 0.24, b: [0.7, 1] }); for (const s of [-1, 1]) S.plate(I, 4 + s, s * 3.3 * k, H[0] * 0.42, 0, 0.7, 2.8 * l, D * 0.62, form === 'riot' ? q.s2 : q.s, { ch: 0.2, r: [0, 0, s * 0.1] }); break;
    }
    case 'harness': slab(2, q.s, { ch: 0.7 }); if (w) { for (const s of [-1, 1]) { F(s * 2.6, 4.4, 1.2, 7.0, q.s2, { d: 0.26 }); F(s * 2.6, 4.4, 0.36, 6.8, { ...q.lite, gloss: 0.8 }, { d: 0.34 }); } F(0, 2.4, 9.2, 1.2, q.s2, { d: 0.28 }); F(0, 2.4, 9.0, 0.36, { ...q.lite, gloss: 0.8 }, { d: 0.36 }); F(0, 2.4, 1.6, 1.0, q.bare, { d: 0.44 }); C.text(d.text, 0, 6.3 * l, -D / 2 - 0.06, 0.36 * k, q.a); } pel(q.s2); break;
    case 'apron': slab(2, q.s, { ch: 0.4 }); S.plate(C, 3, 0, 3.6 * l, -D / 2 - 0.15, 6.4 * k, 6.4 * l, 0.3, { ...q.s2, k: KIND.cloth, pat: [PAT.leather, 0, 0, 0], gloss: 0.3 }, { ch: 0.08, b: [1.1, 1] }); S.plate(I, 6, 0, 0.8 * l, -D * 0.48, 7.0 * k, 4.6 * l, 0.26, { ...q.s2, k: KIND.cloth, pat: [PAT.leather, 0, 0, 0], gloss: 0.3 }, { ch: 0.08 }); if (w) { for (const s of [-1, 1]) C.tube([[s * 2.6 * k, 6.7 * l, -D / 2 - 0.2], [s * 2.2 * k, 8.0 * l, -1.2], [s * 1.8 * k, 8.1 * l, 1.2]], 0.2, q.a, { seg: 5 }); C.disc(2.0 * k, 5.4 * l, -D / 2 - 0.36, 0.5 * k, q.a, { th: 0.2 }); } pel(q.s); break;
    default: slab(2, q.s); pel(q.s2); break;
  }
  // on its back
  const pk = d.pack, bz = D / 2 + 0.1;
  if (pk === 'box' || pk === 'tall') { const h = pk === 'tall' ? 9.4 : 7.0; S.plate(C, 30, 0, (pk === 'tall' ? 4.9 : 4.3) * l, bz + 1.5 * k, W * 0.68, h * l, 3.2 * k, q.s2, { ch: 0.5, f: { back: VENT(q.s2, 8, 0.6), right: VENT(q.s2, 5, 0.5), left: VENT(q.s2, 5, 0.5) } }); }
  else if (pk === 'tanks') for (const s of [-1, 1]) { if (S.lost(30 + s)) continue; C.lathe([[7.6, 0.4], [7.3, 1.1], [1.6, 1.15], [1.2, 0.5]].map((r) => [r[0] * l, r[1] * k, r[1] * k, s * 1.5 * k, bz + 1.1 * k]), s > 0 ? q.a : q.s2, { seg: 12, cap: true }); C.rod([s * 1.5 * k, 7.4 * l, bz + 1.1 * k], [s * 1.5 * k, 8.2 * l, bz + 1.1 * k], 0.24, q.bare); }
  else if (pk === 'stack') for (const s of [-1, 1]) { C.rod([s * 2.3 * k, 3.0 * l, bz + 0.5], [s * 2.5 * k, 10.4 * l, bz + 0.9], 0.62 * k, q.d, { seg: 10, cap: q.dk }); C.ring(s * 2.5 * k, 10.3 * l, bz + 0.9, 0.66 * k, 0.12, q.bare); }
  else if (pk === 'radio') { S.plate(C, 30, 0, 4.6 * l, bz + 0.9 * k, 5.0 * k, 5.4 * l, 2.0 * k, q.s2, { ch: 0.24 }); C.rod([2.0 * k, 7.0 * l, bz + 1.0], [2.3 * k, 13.0 * l, bz + 1.6], 0.07, q.dk, { seg: 4 }); }
  else if (pk === 'vents') for (const s of [-1, 1]) { C.push(s * 2.6 * k, 7.0 * l, bz + 0.6 * k, 0.5, 0, 0); C.lathe([[2.4 * k, 1.1 * k], [0, 1.0 * k]], q.d, { seg: 12, top: { ...q.g, glow: 0.35 } }); C.ring(0, 2.4 * k, 0, 1.1 * k, 0.18, q.bare); C.pop(); }
  else if (pk === 'rope') for (let i = 0; i < 4; i++) C.ring(0, (3.0 + i * 0.7) * l, bz + 0.5, 2.0 * k, 0.32 * k, fin('#b79a68', { k: KIND.cloth, pat: [PAT.stripe, 0.7, 0.4, 0x8a7048] }), { r: [Math.PI / 2 - 0.1, 0, 0], n: 18 });
  else if (pk === 'hopper') { S.plate(C, 30, 0, 5.2 * l, bz + 1.5 * k, 6.6 * k, 5.4 * l, 3.0 * k, q.s2, { ch: 0.2, b: [0.6, 0.6], f: { top: q.dk } }); }
  return { hipsH: H[0], waistH: H[1], chestH: H[2], neckH: 0.45 * z0, collar: 1.05 * z0, neckR: 0.9 * z0, chestW: W, chestD: D, waistW: 5.2 * k, waistD: 4.0 * k, hipsW: 6.6 * k, hipsD: D * 0.8, hipsZ: 0, bust: 0, sh, hip: [1.75 * k * big, 0], prof };
}

// ================================================================================================= a chassis on tracks
function tracked(S) {
  const g = S.g, q = S.f, d = S.d, k = 1 + g.girth * 0.05, form = d.form, w = S.q > 1, C = S.J('chest'), I = S.J('hips'), T = S.J('tracks');
  const [W, D, top] = { low: [9.6, 14.5, 6.6], flat: [9.4, 15.0, 5.4], small: [7.4, 11.0, 5.4], tall: [9.6, 12.5, 9.4], round: [10.4, 10.4, 6.8], quad: [14.0, 17.0, 6.0] }[form] || [9.6, 13, 6.6], bw = W * k, post = 11.6;
  // the tracks: a belt round its wheels, lugs out
  const wheel = 1.75, tw = 2.0, belt = (x, z0, z1) => {
    const p = [], n = 9, seg = [];
    for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + i / n * Math.PI; seg.push([wheel - Math.sin(a) * wheel * -1, z0 - Math.cos(a) * wheel]); }
    for (let i = 0; i <= n; i++) { const a = Math.PI / 2 - i / n * Math.PI; seg.push([wheel + Math.sin(a) * wheel, z1 + Math.cos(a) * wheel]); }
    // (as a loop of quads with its own length running along it: the treads scroll with the ground)
    let s = 0; const N = seg.length;
    for (let i = 0; i < N; i++) {
      const a = seg[i], b = seg[(i + 1) % N], l = Math.hypot(a[0] - b[0], a[1] - b[1]); if (l < 1e-4) continue;
      const m = Math.max(1, Math.round(l / 2.4));
      for (let j = 0; j < m; j++) { const t0 = j / m, t1 = (j + 1) / m, y0 = lerp(a[0], b[0], t0), z2 = lerp(a[1], b[1], t0), y1 = lerp(a[0], b[0], t1), z3 = lerp(a[1], b[1], t1); T.quad([x + tw / 2, y0, z2], [x - tw / 2, y0, z2], [x - tw / 2, y1, z3], [x + tw / 2, y1, z3], { ...q.rub, pat: [PAT.belt, 1.3, 0, 0] }, [0, s, tw, s, tw, s + l / m, 0, s + l / m]); s += l / m; }
    }
    void p;
    for (const e of [-1, 1]) { for (let i = 0; i < 4; i++) { const z = lerp(z0, z1, i / 3); T.push(x + e * (tw / 2 - 0.1), wheel, z, 0, 0, Math.PI / 2); T.lathe([[0.12, wheel * 0.84], [-0.12, wheel * 0.84]], i % 3 ? q.d : q.s2, { seg: 12, cap: true }); T.lathe([[0.2, 0.4], [-0.2, 0.4]], q.bare, { seg: 8, cap: true }); T.pop(); } T.box(x + e * (tw / 2 - 0.02), wheel, (z0 + z1) / 2, 0.06, 0.5, z1 - z0, q.d, { ch: 0 }); }
  };
  const tz = D / 2 - wheel;
  if (form === 'quad') for (const s of [-1, 1]) for (const e of [-1, 1]) belt(s * (bw / 2 - 1.1), e > 0 ? 1.6 + wheel : -tz, e > 0 ? tz : -1.6 - wheel); else for (const s of [-1, 1]) belt(s * (bw / 2 + 0.3), -tz, tz);
  // the hull
  const hy = (top + 2.0) / 2, hh = top - 2.0, inner = form === 'quad' ? bw * 0.9 : bw - 1.8, sk = (o) => ({ ch: 0.45, ...o });
  if (S.open) { I.box(0, hy, 0, inner * 0.86, hh * 0.8, D * 0.76, q.d, { ch: 0.2 }); I.box(0, hy + 0.2, -D * 0.2, inner * 0.5, hh * 0.86, D * 0.3, q.bare, { ch: 0.3, f: { front: VENT(q.bare, 6, 0.8) } }); I.wires(1.0, top - 0.6, -D * 0.38, 5, 2.6); }
  if (form === 'round') { if (!S.lost(1)) I.lathe([[top, inner * 0.3], [top - 0.4, inner * 0.5], [top - 2.2, inner * 0.62], [1.4, inner * 0.66]].map((r) => [r[0], r[1], r[1]]), q.s, { seg: 24, top: true, hole: S.hole(6, 2, 1) }); }
  else if (S.q > 0 || true) { const skip = []; for (const [i, n] of ['right', 'left', 'back'].entries()) if (S.lost(50 + i)) skip.push(n); I.box(0, hy, 0, inner, hh, D * 0.94, q.s, sk({ skip, t: form === 'low' ? [0.9, 0.84] : [0.96, 0.94], f: { right: VENT(q.s, 5, 0.4), left: VENT(q.s, 5, 0.4) } })); }
  const zf = -D * 0.47, F = (x, y, ww, h, f, o = {}) => I.box(x, y, zf - (o.d || 0.16) / 2 + (o.dz || 0), ww, h, o.d || 0.16, f, { ch: o.ch ?? 0.04, ...o });
  if (w) { F(0, 3.0, inner * 0.92, 0.7, d.beacon || d.tool === 'plough' ? { ...q.a, pat: [PAT.hazard, 1.6, 0, 0] } : q.s2); for (const s of [-1, 1]) { I.disc(s * inner * 0.36, 4.3, zf - 0.12, 0.5, q.bare, { th: 0.3 }); I.disc(s * inner * 0.36, 4.3, zf - 0.32, 0.38, q.g, { th: 0.06 }); } I.text(String(10 + S.seed % 89), inner * 0.32, top - 0.9, D * 0.47 + 0.05, 0.3, q.lite, { r: [0, Math.PI, 0] }); }
  // what it carries
  const deck = d.deck, Y = top;
  switch (deck) {
    case 'hopper': S.plate(I, 10, 0, Y + 1.5, D * 0.2, inner * 0.82, 3.0, D * 0.46, q.s2, { ch: 0.4, b: [0.9, 0.9], f: { back: { ...q.s2, pat: [PAT.hazard, 2, 0, 0] } } }); break;
    case 'bed': I.box(0, Y + 0.15, 0, bw * 1.06, 0.4, D * 1.02, q.wood, { ch: 0.05 }); for (const s of [-1, 1]) I.box(s * bw * 0.52, Y + 0.9, D * 0.16, 0.3, 1.2, D * 0.66, q.wood, { ch: 0.04 }); I.box(1.6, Y + 1.2, 3.8, 3.2, 1.9, 2.8, fin('#9a7a4a', { k: KIND.wood, pat: [PAT.grain, 0, 0, 0] }), { ch: 0.06, r: [0, 0.2, 0] }); break;
    case 'lamps': for (const x of [-3, -1, 1, 3]) { I.disc(x, Y + 0.8, zf + 0.8, 0.72, q.bare, { th: 0.7 }); I.disc(x, Y + 0.8, zf + 0.4, 0.56, q.g, { th: 0.06 }); } I.box(0, Y + 0.15, zf + 1.1, 8, 0.3, 0.7, q.d, { ch: 0.05 }); break;
    case 'antenna': I.rod([-2.4, Y, 3.4], [-2.4, Y + 7, 4.0], 0.07, q.dk, { seg: 4 }); I.lathe([[Y + 1.4, 1.3], [Y + 0.9, 0.3], [Y, 0.3]].map((r) => [r[0], r[1], r[1], 2.2, 3.2]), q.s2, { seg: 14 }); break;
    case 'basket': I.box(0, Y + 1.3, D * 0.2, inner * 0.8, 2.6, D * 0.44, { ...q.a, pat: [PAT.mesh, 0.8, 0, 0] }, { ch: 0, skip: ['top'] }); I.ball(0, Y + 1.5, D * 0.2, [inner * 0.36, 1.2, D * 0.19], fin('#5f9a3a', { k: KIND.hair, pat: [PAT.fur, 0, 0, 0] }), { seg: 10, n: 5 }); break;
    case 'rails': I.box(0, Y + 0.12, 0, bw * 0.98, 0.3, D, { ...q.s, k: KIND.cloth, gloss: 0.1 }, { ch: 0.05 }); for (const s of [-1, 1]) for (const e of [-1, 1]) I.rod([s * bw * 0.44, Y, e * D * 0.44], [s * bw * 0.4, Y + 5.5, e * D * 0.4], 0.24, q.brass); for (const e of [-1, 1]) I.tube([[-bw * 0.4, Y + 5.5, e * D * 0.4], [-bw * 0.2, Y + 7.0, e * D * 0.36], [bw * 0.2, Y + 7.0, e * D * 0.36], [bw * 0.4, Y + 5.5, e * D * 0.4]], 0.24, q.brass, { seg: 7 }); I.rod([0, Y + 7.0, -D * 0.36], [0, Y + 7.0, D * 0.36], 0.2, q.brass); I.ball(0, Y + 0.6, zf + 0.6, 0.5, q.brass, { seg: 9, n: 5, p1: 1.7 }); break;
    case 'salt': S.plate(I, 10, 0, Y + 1.3, D * 0.2, inner * 0.8, 2.6, D * 0.5, q.s, { ch: 0.3, b: [0.7, 0.8] }); I.box(0, Y + 2.62, D * 0.2, inner * 0.7, 0.2, D * 0.42, fin('#e6e6e8', { k: KIND.rubber }), { ch: 0.05 }); break;
    case 'tank': I.push(0, Y + 1.7, D * 0.12, Math.PI / 2, 0, 0); I.lathe([[4.6, 1.0], [4.1, 1.9], [-3.4, 1.9], [-3.9, 1.0]], q.s2, { seg: 16, cap: true, hole: S.hole(5, 3, 4) }); for (const y of [3, -2.4]) I.ring(0, y, 0, 1.96, 0.13, q.bare); I.pop(); break;
    case 'spine': for (let i = 0; i < 5; i++) S.plate(I, 10 + i, 0, Y + 0.5 - i * 0.05, -2.2 + i * 1.9, 2.4 - i * 0.2, 1.1, 1.5, q.s2, { ch: 0.24, t: [0.5, 0.7], tz: 0.5 }); break;
    case 'chute': I.push(0, Y + 1.4, 3.0, 0.5, 0, 0); I.box(0, 1.2, 0, 3.0, 4.6, 2.4, q.s2, { ch: 0.2, t: [1.2, 1.1], f: { top: q.dk } }); I.pop(); if (w) I.text('NO HANDS', 0, 7.2, zf - 0.06, 0.24, q.a); break;
    case 'vending': S.plate(I, 10, 0, Y + 1.6, 1.4, inner * 0.9, 3.4, D * 0.6, q.s, { ch: 0.2 }); if (w) { I.box(0, Y + 1.8, 1.4 - D * 0.3 - 0.1, inner * 0.7, 2.2, 0.16, { ...q.g, glow: 0.6 }, { ch: 0.02 }); for (let i = 0; i < 5; i++) I.lathe([[Y + 2.7, 0.3], [Y + 1.0, 0.36]].map((r) => [r[0], r[1], r[1], -2.4 + i * 1.2, 1.1 - D * 0.3]), fin(['#c8302c', '#3a6fb0', '#4a9a4a', '#e0b03a', '#8a4a9a'][i], { k: KIND.chrome, gloss: 0.5 }), { seg: 8, cap: true }); } break;
    case 'lightbar': I.box(0, Y + 0.5, 0.6, 6.0, 0.8, 1.1, q.d, { ch: 0.1 }); I.box(-2.0, Y + 0.9, 0.6, 1.7, 0.8, 1.0, { ...q.g, glow: 1 }, { ch: 0.2 }); I.box(2.0, Y + 0.9, 0.6, 1.7, 0.8, 1.0, { ...q.red, k: KIND.glass, glow: 0.9 }, { ch: 0.2 }); if (w) for (const s of [-1, 1]) { I.push(s * (inner / 2 * 0.97), 3.9, 0, 0, -s * Math.PI / 2, 0); I.box(0, 0, 0, D * 0.8, 1.0, 0.1, q.s2, { ch: 0 }); I.text('PATROL', 0, 0, -0.08, 0.2, q.lite); I.pop(); } break;
    case 'mast': for (const s of [-1, 1]) I.box(s * 2.0, Y + 1.6, zf + 1.2, 0.5, 8.0, 0.7, q.s2, { ch: 0.08 }); I.box(0, Y + 5.4, zf + 1.2, 4.4, 0.5, 0.5, q.s2, { ch: 0.08 }); I.rod([0, Y - 3, zf + 1.4], [0, Y + 4.8, zf + 1.4], 0.26, q.bare); break;
    case 'crane': I.push(-1.6, Y, 3.6, -0.5, 0, 0); for (const s of [-1, 1]) I.box(s * 0.6, 4.6, 0, 0.3, 9.4, 0.5, q.s, { ch: 0.06 }); for (let i = 0; i < 6; i++) I.box(0, 0.8 + i * 1.5, 0, 1.3, 0.2, 0.3, q.s, { ch: 0.03, r: [0, 0, i % 2 ? 0.6 : -0.6] }); I.pop(); I.tube([[-1.6, Y + 8.1, -0.8], [-1.6, Y + 4.6, -0.9]], 0.07, q.dk, { seg: 4 }); I.tube([[-1.6, Y + 4.6, -0.9], [-1.6, Y + 3.9, -1.3], [-1.6, Y + 3.5, -0.8], [-1.6, Y + 3.9, -0.5]], 0.14, q.bare, { seg: 5 }); break;
    case 'lockers': S.plate(I, 10, 0, Y + 0.9, 1.4, inner * 0.94, 2.0, D * 0.68, q.s, { ch: 0.16 }); if (w) for (let r = 0; r < 2; r++) for (let i = 0; i < 3; i++) for (const s of [-1, 1]) { I.push(s * (inner * 0.485), 4.2 + r * 2.4, -3 + i * 3.0, 0, -s * Math.PI / 2, 0); I.box(0, 0, 0, 2.7, 2.1, 0.12, r ? q.s2 : q.s, { ch: 0.05 }); I.box(0.9, 0, -0.1, 0.3, 0.5, 0.1, q.bare, { ch: 0.02 }); I.pop(); } break;
    case 'cage': I.box(0, Y + 2.0, D * 0.12, inner * 0.92, 4.0, D * 0.62, { ...q.d, pat: [PAT.mesh, 1.0, 0, 0] }, { ch: 0, skip: ['top', 'bottom'] }); for (let i = 0; i < 9; i++) { const n = S.n2; I.box((n(i, 1, 1) - 0.5) * inner * 0.6, Y + 0.5 + n(i, 2, 2) * 2.4, (n(i, 3, 3) - 0.3) * D * 0.4, 1.2 + n(i, 4, 4), 0.8, 1.6, [q.a, q.bare, q.wood, q.s2, fin('#8a8a90', { k: KIND.paint })][i % 5], { ch: 0.1, r: [n(i, 5, 5) * 2, n(i, 6, 6) * 3, 0.4] }); } break;
    case 'armour': S.plate(I, 10, 0, Y - 0.6, -1.0, inner * 1.12, 1.8, D * 0.9, q.s2, { ch: 0.5, t: [0.7, 0.7] }); break;
    case 'bench': I.box(0, Y + 0.3, 0, bw * 1.1, 0.7, D * 0.96, q.wood, { ch: 0.06 }); I.box(3.4, Y + 1.2, -2.0, 1.6, 1.3, 1.3, q.s2, { ch: 0.12 }); I.rod([2.0, Y + 1.0, -2.0], [5.0, Y + 1.0, -2.0], 0.18, q.bare); I.box(-3.0, Y + 0.9, 2.4, 2.4, 0.5, 0.5, q.bare, { ch: 0.05, r: [0, 0.6, 0] }); I.rod([-1.0, Y + 0.8, 3.4], [1.0, Y + 0.8, 2.6], 0.16, q.red); break;
    case 'platform': I.box(0, Y + 0.5, 0, bw * 1.04, 1.2, D * 1.02, q.s, { ch: 0.2, f: { top: { ...q.s2, pat: [PAT.plate, 0, 0, 0] } } }); if (w) for (const s of [-1, 1]) { for (let i = 0; i < 5; i++) I.rod([s * bw * 0.49, Y + 1, -7 + i * 3.5], [s * bw * 0.49, Y + 2.8, -7 + i * 3.5], 0.1, q.a, { seg: 4 }); I.rod([s * bw * 0.49, Y + 2.8, -7], [s * bw * 0.49, Y + 2.8, 7], 0.1, q.a, { seg: 4 }); } break;
    default: break;
  }
  if (d.beacon === 1) { I.lathe([[Y + (deck === 'hopper' || deck === 'salt' ? 4.4 : 1.4), 0.2], [Y + (deck === 'hopper' || deck === 'salt' ? 4.2 : 1.2), 0.62], [Y + (deck === 'hopper' || deck === 'salt' ? 3.2 : 0.2), 0.66]].map((r) => [r[0], r[1], r[1], 2.8, D * 0.3]), { ...q.g, glow: 1 }, { seg: 10, cap: true }); }
  // what it works with: in front; the brushes and blades turn (model.js spins `spin`)
  const tool = d.tool, zt = -D / 2 - 0.4, spin = [];
  switch (tool) {
    case 'brushes': for (const s of [-1, 1]) { I.rod([s * 2.0, 3.0, zf], [s * 3.6, 2.2, zt - 1.6], 0.36, q.d); const B = S.J('spin' + (s > 0 ? 'R' : 'L')); B.lathe([[1.6, 0.6], [1.1, 1.2]], q.s2, { seg: 12, cap: true }); for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; B.push(Math.sin(a) * 1.3, 0.62, -Math.cos(a) * 1.3, Math.cos(a) * 0.5, 0, Math.sin(a) * 0.5); B.box(0, 0, 0, 0.42, 1.3, 0.42, fin(i % 2 ? '#d9d2b8' : '#8f8a72', { k: KIND.hair, gloss: 0.1 }), { ch: 0, b: [1.5, 1.5] }); B.pop(); } spin.push({ j: 'spin' + (s > 0 ? 'R' : 'L'), at: [s * 3.6, 0.05, zt - 1.6], v: s * 9 }); } break;
    case 'scoop': S.plate(I, 20, 0, 1.6, zt - 1.0, bw * 0.98, 2.8, 0.4, q.s2, { ch: 0.1, r: [0.25, 0, 0] }); S.plate(I, 21, 0, 0.4, zt - 1.9, bw * 0.98, 0.3, 2.4, q.bare, { ch: 0.05 }); for (let i = 0; i < 6; i++) I.box((i - 2.5) * bw * 0.17, 0.35, zt - 3.4, 0.5, 0.3, 1.0, q.bare, { ch: 0.05 }); break;
    case 'camera': I.box(0, Y + 0.7, zf + 1.4, 2.6, 1.4, 1.8, q.s2, { ch: 0.2 }); I.disc(0, Y + 0.7, zf + 0.44, 0.5, q.glass, { th: 0.3 }); I.disc(0, Y + 0.7, zf + 0.26, 0.24, q.g, { th: 0.05 }); break;
    case 'blades': S.plate(I, 20, 0, 0.9, zt - 1.6, bw * 1.05, 1.2, 4.2, q.s2, { ch: 0.4 }); if (w) I.box(0, 0.9, zt - 3.72, bw * 0.8, 0.5, 0.06, q.a, { ch: 0 }); { const B = S.J('spinL'); for (let i = 0; i < 2; i++) B.box(0, 0.3, 0, 5.6, 0.08, 0.6, q.bare, { ch: 0, r: [0, i * Math.PI / 2, 0] }); spin.push({ j: 'spinL', at: [0, 0, zt - 1.6], v: 22 }); } break;
    case 'plough': S.plate(I, 20, 0, 2.0, zt - 1.4, bw * 1.2, 3.8, 0.5, q.s, { ch: 0.12, r: [-0.2, 0.18, 0] }); S.plate(I, 21, 0, 0.35, zt - 1.7, bw * 1.2, 0.5, 0.4, q.bare, { ch: 0.05, r: [0, 0.18, 0] }); for (const s of [-1, 1]) I.rod([s * 2, 2.4, zf], [s * 2, 1.8, zt - 1.0], 0.4, q.d); break;
    case 'squeegee': I.rod([0, 2.4, zf], [0, 0.8, zt - 1.0], 0.36, q.d); I.box(0, 0.55, zt - 1.2, bw * 1.05, 0.9, 0.3, q.rub, { ch: 0.05 }); I.box(0, 1.0, zt - 1.2, bw * 1.05, 0.3, 0.6, q.s2, { ch: 0.05 }); break;
    case 'muzzle': for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 1.15, y = 4.0 + (i % 2) * 0.8; I.disc(x, y, zf - 0.3, 0.5, q.dk, { th: 0.7 }); I.disc(x, y, zf - 0.68, 0.32, q.g, { th: 0.05 }); } S.plate(I, 20, 0, 2.6, zf - 0.6, 4.4, 1.0, 1.6, q.s2, { ch: 0.2, b: [0.8, 0.8] }); break;
    case 'jaws': { I.box(0, 2.2, zt - 0.4, bw * 0.9, 3.4, 1.2, q.s2, { ch: 0.2, f: { front: q.dk } }); for (const e of [0, 1]) { const B = S.J(e ? 'spinR' : 'spinL'); B.push(0, 0, 0, 0, 0, Math.PI / 2); B.lathe([[3.6, 0.6], [-3.6, 0.6]], q.d, { seg: 8, cap: true }); for (let i = 0; i < 18; i++) { const a = i * 2.4, y = -3.4 + i * 0.4; B.box(Math.sin(a) * 0.8, y, Math.cos(a) * 0.8, 0.5, 0.3, 0.5, q.bare, { ch: 0.03, r: [0, a, 0] }); } B.pop(); spin.push({ j: e ? 'spinR' : 'spinL', at: [0, 1.4 + e * 1.7, zt - 1.3], v: e ? -7 : 7, ax: 'x' }); } break; }
    case 'hatch': F(0, 5.6, inner * 0.6, 1.4, q.dk); F(0, 4.9, inner * 0.62, 0.24, q.bare, { d: 0.9 }); if (w) I.text('HOT  COLD', 0, 7.8, zf - 0.08, 0.22, q.s2); break;
    case 'ticket': F(1.2, 4.9, 1.6, 0.5, q.dk); if (w) F(1.2, 4.2, 1.1, 1.3, q.lite, { d: 0.06, dz: -0.1 }); break;
    case 'forks': for (const s of [-1, 1]) { I.box(s * 1.9, 0.7, zt - 2.4, 0.9, 0.3, 5.4, q.bare, { ch: 0.05, b: [1, 1] }); I.box(s * 1.9, 2.2, zf - 0.2, 0.9, 3.2, 0.4, q.bare, { ch: 0.05 }); } break;
    case 'pad': { const B = S.J('spinL'); B.lathe([[0.9, 3.4], [0.1, 3.9]], { ...q.rub, pat: [PAT.fur, 0, 0, 0] }, { seg: 20, cap: true }); B.lathe([[1.4, 1.2], [0.9, 3.2]], q.s2, { seg: 20 }); spin.push({ j: 'spinL', at: [0, 0, zt - 0.4], v: 12 }); break; }
    case 'rake': I.box(0, 1.6, zt - 0.8, bw * 1.0, 0.5, 0.5, q.wood, { ch: 0.06 }); for (let i = 0; i < 9; i++) { if (S.lost(60 + i)) continue; I.tube([[(i - 4) * bw * 0.115, 1.5, zt - 0.9], [(i - 4) * bw * 0.115, 0.7, zt - 1.6], [(i - 4) * bw * 0.115, 0.1, zt - 1.2]], 0.13, q.bare, { seg: 4 }); } break;
    case 'ram': S.plate(I, 20, 0, 4.6, zt - 0.6, bw * 1.16, 8.0, 1.4, q.s, { ch: 0.4, f: { front: { ...q.s, pat: [PAT.rivet, 1.5, 0, 0] } } }); if (w) I.box(0, 1.2, zt - 1.36, bw * 1.0, 0.9, 0.08, { ...q.a, pat: [PAT.hazard, 1.8, 0, 0] }, { ch: 0 }); break;
    case 'drawers': if (w) for (let i = 0; i < 3; i++) { F((i - 1) * 2.7, 4.1, 2.4, 1.3, q.wood, { d: 0.24, ch: 0.06 }); I.ball((i - 1) * 2.7, 4.1, zf - 0.36, 0.2, q.brass, { seg: 6, n: 4 }); } break;
    default: break;
  }
  // the post, and the socket for whoever is to steer
  const px = 0, pz = form === 'tall' || deck === 'bench' ? -1.2 : form === 'small' ? -0.6 : -2.2, top2 = ['tall'].includes(form) ? Math.max(post, Y + (deck === 'vending' ? 3.8 : 2.4)) : post;
  C.lathe([[top2 - Y, 0.75], [0.6, 0.8], [0.0, 1.35], [-0.2, 1.35]].map((r) => [r[0], r[1], r[1]]), q.d, { seg: 12 }); C.lathe([[top2 - Y - 0.4, 0.95], [top2 - Y - 2.2, 0.95]], { ...q.rub, pat: [PAT.rib, 0.42, 0.6, 0] }, { seg: 12 });
  if (S.q <= 3) C.wires(0.5, top2 - Y - 0.6, -0.5, 3, 2.2);
  C.box(0, 1.6, 0, 4.6, 0.8, 1.3, q.s2, { ch: 0.2 });
  return { tracked: true, noCollar: false, hipsH: Y, waistH: 0, chestH: top2 - Y, neckH: 0.5, collar: 0.95, neckR: 0.8, chestW: 4.4, chestD: 3, waistW: 4, waistD: 3, hipsW: bw, hipsD: D, hipsZ: 0, bust: 0,
    sh: [2.5, 1.6, 0], hip: [1.5, 0], post: [px, pz], spin, prof: null, size: [bw, top2 + 0.5, D] };
}
void fin; void shadeHex;

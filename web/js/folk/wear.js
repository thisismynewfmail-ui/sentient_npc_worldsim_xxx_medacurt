// The clothes, in blocks and in layers: each garment is a shell over the very rings the body under it is made of (body.js profiles), so it
// goes in at the waist and out at the hip with whoever wears it, fat or thin, child or old; and what makes a garment the one it is -
// collar flaps, cuffs, a belt with its buckle, a sash and its knot, lapels, pockets, buttons - is a piece of its own that stands off it.
//
//   shell   a garment's cloth over a part of the body, rows r0..r1            hoop   a band right round a part: a belt, a cuff, a sash
//   on      a piece lying on the trunk, before or behind, along its slope     hang   what falls about the legs (skirt.js Drape)
//   tie     what is knotted, with ends on chains that swing (chains.js)       neckRing   what goes round the neck
//
// inner_top, inner_bottom and the hose are painted on the skin (body.js); then, from the inside out, shoes, bottoms, tops, a jacket -
// each on its own cloth, so any of them can come off and what is under it is there. The painter (paint.js cloth) puts the years on them.
//
// CUT: each people makes the same garment its own way (docs/people.md): what it fastens with, how it edges, what it ties round the waist.
import { U } from '../skin.js';
import { Drape } from './skirt.js';
import { footBlocks } from './body.js';
import { deco, shoeDeco, HEMS } from './deco.js';
import { band, faceIter, cloth, ramp, patch, noise, mix, hexToRgb, clamp, lerp, lum, against, trimCol, TRIM } from './paint.js';

export const INK = [33, 31, 37], IVORY = [238, 232, 218], HIDE = [84, 56, 38], BRASS = [208, 164, 76], STEEL = [168, 174, 184], JADE = [64, 170, 128], RUNE = [150, 220, 244], FUR = [216, 204, 182];
const SD = ['L', 'R'], sg = (s) => (s === 'L' ? -1 : 1), GLYPH = ['..X..', '.XXX.', 'X.X.X', '..X..', '.X.X.'];
const FIT = { skin: 0.07, tight: 0.11, slim: 0.14, regular: 0.18, loose: 0.34, wide: 0.42, full: 0.28 };
const ROWS = { crop: 5, waist: 8, hip: 9.9, thigh: 12, knee: 12, shin: 12, ankle: 12, floor: 12 };
export const THIGHS = { hot: 0.3, mini: 0.4, thigh: 0.52, short: 0.6, knee: 1.05, capri: 1.4, shin: 1.5, ankle: 1.86, full: 1.92, floor: 1.98 };      // (a skirt's length, in thighs)
const SHAFT = { ankle: 9.6, mid: 8.7, calf: 7.4, knee: 6.4 };

// ------------------------------------------------------------------------------------------------- the few words it is said in
export const part = (C, w, h, d, r0 = 0) => { const o = C.shelf.get(2 * (w + d), d + h); if (!o) { C.full++; return null; } return { w, h, d, r0, base: o, over: o }; };
const lay = (C, pt, layer, r0, r1, fn) => { if (pt) band(pt, layer, r0 - (pt.r0 || 0), r1 - (pt.r0 || 0), (c) => { c.row = c.sy + (pt.r0 || 0) * U; const k = fn(c); if (k) C.P.set(c.x, c.y, k); }); };
const lid = (C, pt, layer, f, fn) => { if (pt) faceIter(pt, layer, f, (c) => { const k = fn(c); if (k) C.P.set(c.x, c.y, k); }); };
export function shell(C, nm, j, pt, layer, r0, r1, grow, o = {}) {
  if (!pt || r1 <= r0) return; const at = pt.r0 || 0, R = C.prof[nm].span(r0, r1).map((q) => ({ ...q, row: q.r, r: q.r - at }));
  C.S.loft({ j, part: pt, layer, rings: R, ...o, grow: (q, t) => (typeof grow === 'function' ? grow(q.row, t) : grow) });
}
// a strip of cloth or leather for things that go round: one to a colour and height
export function strip(C, h, col, o = {}) {
  h = Math.max(0.5, Math.round(h * U) / U); const key = 'strip' + col.map(Math.round) + h + (o.key || ''); if (C.sw.has(key)) return C.sw.get(key); const r = C.fill(C.rect(8, h), (x, y, w, hh) => (o.fn && o.fn(x, y, w, hh)) || ramp(col, patch(x, y, C.seed + 71, 2, 2) * (o.lively ?? 0.1) + (y === 0 ? 0.1 : y === hh - 1 ? -0.16 : 0)));
  const F = r ? { front: r, back: r, right: [r[0], r[1], 4, r[3]], left: [r[0] + 4, r[1], 4, r[3]], top: [r[0], r[1], 8, 0.5], bottom: [r[0], r[1] + r[3] - 0.5, 8, 0.5] } : C.swatch(col); C.sw.set(key, F); return F;
}
export function hoop(C, nm, j, r0, r1, g, col, o = {}) {
  const R = C.prof[nm].span(r0, r1); C.S.loft({ j, faces: strip(C, Math.abs(R[0].y - R[R.length - 1].y), col, o), rings: R, grow: typeof g === 'function' ? (q, t) => g(q.r, t) : () => g, top: o.top ?? true, bottom: o.bottom ?? true, sh: o.sh, skip: o.skip });
}
// a tile: the six faces of a flat piece, painted in one colour's patches (or by fn(face, x, y, fw, fh) -> a colour, null for none)
export function tile(C, w, h, t, col, o = {}) {
  const r = C.region(w, h, t); if (!r) return C.swatch(col); const s = (C.nt = (C.nt || 0) + 1) * 17 + C.seed;
  return C.paint(r, (f, x, y, fw, fh) => { if (o.fn) { const k = o.fn(f, x, y, fw, fh); if (k !== undefined) return k; } return ramp(col, patch(x, y, s, 2, 2) * (o.lively ?? 0.1) + (f === 'top' ? 0.12 : f === 'bottom' ? -0.34 : y === 0 ? 0.08 : y === fh - 1 ? -0.14 : 0) + (f === 'left' || f === 'right' ? -0.08 : 0)); }).faces;
}
// (the same, cut from a garment's own cloth)
export const patchOf = (C, cp, w, h, t, o = {}) => { const s = (C.nt = (C.nt || 0) + 3) * 5; return tile(C, w, h, t, cp.base, { fn: (f, x, y, fw, fh) => { const e = o.fn && o.fn(f, x, y, fw, fh); if (e !== undefined) return e; const c = cp({ sx: x + s, sy: y + (o.y || 4), fx: x, fw, face: f }); return c ? ramp(c, (o.k || 0) + (y === 0 && f !== 'top' ? 0.08 : 0) - (y === fh - 1 && f !== 'top' ? 0.14 : 0)) : null; } }); };
// a piece on the trunk: x to the image's left, r the row of its middle, g how far off the body; back: behind; it lies along the slope there
export function on(C, x, r, w, h, t, F, o = {}) {
  if (!F) return; const P = C.prof.trunk, q = (v) => P.at(clamp(v, 0, 12)), per = Math.max(0.3, q(r - 0.5).y - q(r + 0.5).y), d = (h / per) * 0.42, a = q(r - d), b = q(r + d), m = q(r), z = (e) => (o.back ? e.b : e.f), dy = Math.max(0.05, a.y - b.y), th = o.flat ? 0 : clamp(Math.atan2(z(a) - z(b), dy), -0.8, 0.8), n = o.back ? 1 : -1, out = (o.g || 0) + t / 2;
  C.S.box('hips', [x, (a.y + b.y) / 2 - n * Math.sin(th) * out + (o.dy || 0), (z(a) + z(b)) / 2 + n * Math.cos(th) * out], [w, h, t], F, { rot: [th, 0, (o.tilt || 0) * 0.01745], W: o.W || m.W, sh: o.sh, taper: o.taper });
}
// on the side of a limb: out 1 its outer side, -1 its inner, 0 before
export function onLimb(C, nm, j, s, r, w, h, t, F, o = {}) {
  if (!F) return; const q = C.prof[nm].at(r), g = (o.g || 0) + t / 2, side = o.side ?? 1; if (side) C.S.box(j, [q.x + sg(s) * side * (q.w / 2 + g), q.y, (q.f + q.b) / 2 + (o.z || 0)], [t, h, w], F, { W: q.W, rot: o.rot, sh: o.sh }); else C.S.box(j, [q.x + (o.x || 0) * sg(s), q.y, (o.back ? q.b : q.f) + (o.back ? g : -g)], [w, h, t], F, { W: q.W, rot: o.rot, sh: o.sh });
}
export function neckRing(C, y, h, g, col, o = {}) {
  const w = C.B.neckW + g * 2, d = C.B.neckW * 0.43 + g, e = o.flare || 0;
  C.S.loft({ j: 'neck', faces: strip(C, h, col, o), rings: [{ r: 0, y: y + h, w: w + e * 2, f: -d - e, b: d + e, W: [['neck', 0.75], ['head', 0.25]] }, { r: 1, y, w, f: -d, b: d, W: [['chest', 0.8], ['neck', 0.2]] }], two: true, skip: o.skip });
}
// knotted at a place on the trunk: the knot, two loops, ends on chains. back: behind
export function tie(C, nm, x, r, col, o = {}) {
  const k = o.k || 1, F = tile(C, 1.2 * k, 1.3 * k, 0.7, col), g = o.g ?? 0.5, m = C.prof.trunk.at(r), z = o.back ? m.b + g : m.f - g, n = o.back ? 1 : -1, s = Math.sign(x) || 1; on(C, x, r, 1.15 * k, 1.25 * k, 0.75, F, { g, back: o.back, tilt: s * 14 });
  const lp = tile(C, 1.9 * k, 1.05 * k, 0.45, ramp(col, 0.05)); if (o.loops !== 0) { on(C, x + s * 1.25 * k, r + 0.28, 1.9 * k, 0.95 * k, 0.45, lp, { g: g + 0.12, back: o.back, tilt: s * 30 * (o.back ? 1 : 1) }); on(C, x - s * 1.1 * k, r + 0.35, 1.3 * k, 0.8 * k, 0.45, lp, { g: g + 0.06, back: o.back, tilt: s * -24 }); }
  const L = (o.len ?? 3.0) * k, W = (m.W[0] && m.W[0][0]) || 'hips', y = m.y - C.S.bones.get(W).at[1] + C.S.bones.get('hips').at[1], e = tile(C, 0.85 * k, 1.6, 0.25, ramp(col, -0.03), { fn: o.fn });
  for (const [i, dx, sp] of [[0, 0.02, 0.12], [1, 0.62, 0.42]]) { const b = C.chain(nm + i, W, [x + s * dx * k, y - 0.35, z + n * 0.35], [L * 0.5, L * (0.5 - i * 0.06)], { stiff: 0.09, drag: 0.09, weight: 0.8, keep: o.back ? ['back', 'legs'] : ['legs'], r: 0.22, dir: [s * sp * 0.6, -1, n * 0.05], side: 0 }); b.forEach((q, j) => { const l = L * (j ? 0.5 - i * 0.06 : 0.5); C.S.box(q, [s * sp * 0.3 * l, -l / 2 + 0.1, 0], [0.8 * k, l + 0.25, 0.24], e, { rot: [0, 0, s * sp * 0.55], sh: j ? 1 : 0.95 }); }); }
}

// ------------------------------------------------------------------------------------------------- what hangs about the legs
// o: row (where it begins), len (in thighs, below the hips' joint), fit, g, cut 'all' | 'front' | 'back' | 'open', gap, paint(c, col, h) -> a colour, cp, w0, w1
export function hang(C, inst, o) {
  const { B } = C, q = C.prof.trunk.at(o.row ?? 7.4), len = q.y + o.len * B.thighLen, H = Math.max(2, Math.round(len)), fit = o.fit || 'regular', g = o.g ?? 0.34, r = C.rect(24, H); if (!r) return null; const cp = o.cp || cloth(inst, { span: [48, H * U], hem: H * U, loose: 0.9, y0: 10, weave: o.weave, pat: o.pat });
  C.fill(r, (x, y, w, h) => { const f = x < 8 ? ['right', x, 8] : x < 24 ? ['front', x - 8, 16] : x < 32 ? ['left', x - 24, 8] : ['back', x - 32, 16], c = { sx: x, sy: y, fx: f[1], fw: f[2], face: f[0] }; let k = cp(c); if (!k) return null; if (o.paint) { const e = o.paint(c, k, h); if (e === null) return null; k = e || k; } return k; });
  const [fl, folds, deep] = { tight: [0.35, 0, 0], straight: [0.9, 0, 0], wrap: [1.1, 3, 0.02], regular: [1.5, 6, 0.035], loose: [1.8, 7, 0.045], flared: [2.7, 8, 0.05], full: [3.7, 10, 0.055], pleated: [2.2, 12, 0.055] }[fit] || [1.5, 6, 0.035], k = clamp(o.len / 1.05, 0.45, 1.3), cut = o.cut || 'all', w = q.w + g * 2, d = q.b - q.f + g * 2, sway = C.B.grow;
  const p = { top: q.y, len, w0: o.w0 || w, d0: d, w1: (o.w1 || Math.max(w, B.hipsW + g * 2)) + fl * k * sway, d1: Math.max(d, B.hipsD + B.rear * 0.6 + g * 2) + fl * k * 0.8 * sway, z: B.rear * 0.4, folds: cut === 'front' || cut === 'back' ? 0 : folds, deep, rect: r, strip: [4, 8], cut, gap: o.gap || 1, tight: fit === 'tight' || cut === 'front' || cut === 'back', square: true, dip: fit === 'full' ? 0.4 : 0, cols: cut === 'front' || cut === 'back' ? 4 : 0 };
  C.skirts.push(new Drape(p, B)); C.pieces.push({ kind: 'skirt', name: 'skirt', len, sd: 4, sw: 8, o: [r[0], r[1]] }); return p;
}

// ------------------------------------------------------------------------------------------------- each people's cut
// flaps, yoke, ... are laid over a garment's own shape where it has nothing of the kind: what a people's tailors do to everything
const CUT = {
  hearth: { top: (s, k) => (['shirt', 'tunic', 'tee'].includes(k) && (!s.neck || ['collar', 'crew', 'laced', 'scoop'].includes(s.neck)) ? { neck: 'flaps', cuffs: 1, yoke: k !== 'tee' } : { cuffs: 1 }), sash: INK, tuck: 1 },
  iron: { top: () => ({ cuffs: 1 }), brace: HIDE, metal: BRASS, tuck: 1 }, sun: { top: () => ({}), sash: [186, 92, 48], metal: BRASS }, frost: { top: () => ({}), fur: [222, 216, 204], belt: HIDE, metal: STEEL, tuck: 1 }, verdant: { top: () => ({}), cord: [120, 96, 56], leaf: [96, 140, 64] },
  aurelian: { top: () => ({ cuffs: 1 }), metal: BRASS, edge: 'gold' }, meridian: { top: () => ({}) }, ashen: { top: () => ({ ragged: 1 }), brace: [70, 60, 50], metal: [120, 108, 92] }, stone: { top: () => ({}), belt: [70, 58, 46], metal: [150, 140, 120], fur: [150, 132, 108], tuck: 1 }, neo: { top: () => ({}), glow: [70, 232, 240] }, elder: { top: () => ({}), metal: BRASS },
};

// (a garment at a time: yield, and the next one may wait for the next frame - model.js)
export function* wear(C) {
  const o = C.o; C.cut = CUT[C.app.cu] || { top: () => ({}) }; C.kid = C.B.grow < 0.6;
  const S = (k) => (o[k] ? C.shapeOf(o[k]) : null), bt = S('outer_bottom'), tp = S('outer_top'), jk = S('jacket');
  C.gown = !!(tp && (['dress', 'robe'].includes(tp.kind) || tp.skirt)); C.shoes = S('feet_outer');
  if (o.outer_bottom && !(C.gown && THIGHS[tp.length] > 1.2 && bt.kind !== 'pants')) { bottom(C, o.outer_bottom, bt); yield 'bottom'; }
  if (o.feet_outer) { shoes(C, o.feet_outer, C.shoes); shoeDeco(C, C.shoes.deco, 0.24); yield 'shoes'; }
  if (o.outer_top) { top(C, o.outer_top, { ...(C.kid ? {} : C.cut.top(tp, tp.kind || 'shirt')), ...tp, ...(C.cut.top(tp, tp.kind || 'shirt').neck && !C.kid ? { neck: C.cut.top(tp, tp.kind || 'shirt').neck } : {}) }, jk); yield 'top'; }
  if (o.jacket) { if (!jk.bare) { jacket(C, o.jacket, jk); yield 'jacket'; } deco(C, jk.deco, { inst: o.jacket, s: jk, cp: cloth(o.jacket, { span: [48, 24] }), slot: 'jacket', g: jk.bare ? 0.36 : jk.kind === 'cloak' ? 0.95 : 0.6, len: 10.2 }); }
}

// ------------------------------------------------------------------------------------------------- the legs
function bottom(C, inst, s) {
  const { B, L } = C, kind = s.kind || 'pants', high = s.hakama ? 6.4 : 7.7, tr = trimCol(s.trim), jeans = (inst.col && s.seams) || /2a4a7a|3a5a8a|1a2a4a|5a7aa0/.test(inst.col || ''), weave = s.fur ? 'fur' : s.mat === 'leather' ? 'leather' : jeans ? 'denim' : s.fit === 'skin' ? 'rib' : inst.pat === 'solid' || !inst.pat ? 'canvas' : 'plain';
  const cp = cloth(inst, { span: [32, 34], hem: 24, weave, loose: s.fit === 'loose' || s.fit === 'wide' ? 1 : 0.4, y0: 8, lively: 0.085 }), g = FIT[s.fit] ?? 0.22, lo = ramp(cp.base, -0.3);
  // round the hips; a waistband, and what holds it
  const seat = part(C, 8, 6, 4, 6); lay(C, seat, 'base', high, 12, (c) => { let k = cp(c); if (!k) return null; const r = c.row, f = c.face === 'front', m = Math.abs(c.fx - 7.5); if (f && m < 0.6 && r > 17) k = ramp(k, -0.14); if (s.seams && f && r > 17 && r < 21 && (c.fx === 3 || c.fx === 12)) k = ramp(k, 0.3); if (c.face === 'back' && s.seams && r > 18 && r < 23 && m > 2 && m < 6 && (r === 19 || m < 2.8 || m > 5.2)) k = ramp(k, 0.2); return k; });
  lid(C, seat, 'base', 'bottom', cp); shell(C, 'trunk', 'hips', seat, 'base', high, 12, (r) => (r < 8.4 ? g * 0.7 : g), { bottom: true });
  if (kind === 'skirt') {
    hoop(C, 'trunk', 'hips', high, high + 0.8, g + 0.12, lo); if (s.hakama) { hoop(C, 'trunk', 'hips', 6.9, 7.3, g + 0.24, lo); hoop(C, 'trunk', 'hips', 7.9, 8.3, g + 0.24, lo); on(C, 0, 7.5, 1.6, 1.3, 0.4, tile(C, 1.6, 1.3, 0.4, lo), { g: g + 0.2 }); }
    const hm = HEMS[s.hem]; hang(C, inst, { row: s.hakama ? 7 : 8.1, len: THIGHS[s.length] ?? 1.05, fit: s.fit === 'wrap' ? 'wrap' : s.fit || 'regular', g: g + 0.06, weave, paint: (c, k, h) => (hm ? hm(c, k, h, cp, C) : tr && c.sy >= h - 3 && c.sy < h - 1 ? tr : s.fit === 'wrap' && c.face === 'front' && Math.abs(c.fx - 11 + c.sy * 0.12) < 0.8 ? ramp(k, -0.3) : s.torn && c.sy > h - 4 && noise(c.sx >> 1, 2, cp.seed) < 0.45 ? null : k) }); deco(C, s.deco, { inst, s, cp, slot: 'bottom', g }); return;
  }
  const len = { full: 11.4, ankle: 10.6, capri: 8.6, knee: 6.4, short: 3.4, hot: 1.9 }[s.length] ?? 11.4, boot = C.shoes && C.shoes.kind === 'boots' ? SHAFT[C.shoes.height] ?? 8.7 : 99, wide = s.fit === 'wide' || s.flare, tuck = len > boot && !(wide || s.fit === 'loose' && !C.cut.tuck) ? boot + 0.5 : len; C.info.pantsLen = len;
  const gr = (r) => { const t = clamp(r / 11), e = (wide ? (s.flare ? Math.max(0, t - 0.5) * 1.1 : t * 0.75) : 0) + g; if (s.gathered && r > len - 1.3) return r > len - 0.4 ? 0.1 : g + 0.34; return [e * (r < 1 ? 0.7 : 1), e, e + (wide ? t * 0.2 : 0)]; };
  for (const sd of SD) {
    const l = sd === 'L' ? L.lleg : L.rleg, out = sd === 'L' ? 'left' : 'right', nm = 'leg' + sd, j = 'hip' + sd;
    lay(C, l, 'over', 0, len, (c) => {
      let k = cp(c); if (!k) return null; const f = c.face === 'front', o = c.face === out, r = c.sy;
      if (s.crease && f && c.fx === 3) k = ramp(k, 0.16); if (s.stripe && o && c.fx > 2 && c.fx < 5) k = cp.c2; if (s.seams && o && c.fx === 4) k = ramp(k, 0.2); if (s.wraps && r >= 12 && (c.sx + r) % 4 === 0) k = ramp(k, -0.3); if (s.gathered && r >= len * U - 3 && c.fx % 2) k = ramp(k, -0.24);
      if (r === 12 && (f || c.face === 'back') && !s.wraps) k = ramp(k, 0.14); else if (r === 13 && f) k = ramp(k, -0.12); if (s.torn && f && r > 9 && r < 14 && noise(c.fx, r, cp.seed + 3) < 0.4) return null; return k;
    });
    shell(C, nm, j, l, 'over', 0, tuck, gr, { ao: (f, q) => (f !== 'front' && f !== 'back' && f !== out && q.row < 7 ? 0.82 : 1) });
    if (tuck === len) { const e = ramp(cp.base, -0.18), r0 = Math.max(0.4, len - (len < 7 ? 0.7 : 0.55)); if (!s.gathered && !s.frayed && s.fit !== 'skin') hoop(C, nm, j, r0, len, (r) => gr(r)[0] + 0.07, tr || e, { lively: 0.06 }); }
    if (s.cargo) { const F = patchOf(C, cp, 2.2, 2.4, 0.5, { fn: (f, x, y) => (y === 1 && f !== 'top' ? ramp(cp.base, -0.36) : undefined) }); onLimb(C, nm, j, sd, 3.9, 2.2, 2.6, 0.55, F, { g }); }
    if (s.patches) onLimb(C, nm, j, sd, 6, 1.9, 1.9, 0.16, tile(C, 2, 2, 0.5, mix(cp.base, [150, 118, 76], 0.6), { fn: (f, x, y, w, h) => (f === 'front' && (x === 0 || y === 0 || x === w - 1 || y === h - 1) && (x + y) % 2 ? [226, 214, 186] : undefined) }), { g: g + 0.02, side: 0 });
    if (s.fur) hoop(C, nm, j, Math.min(tuck, len) - 0.9, Math.min(tuck, len), g + 0.24, FUR, { lively: 0.3 });
  }
  if (kind === 'overalls') {
    const F = patchOf(C, cp, 5, 4.6, 0.3), P = patchOf(C, cp, 2.4, 1.7, 0.3, { k: -0.12 }), St = strip(C, 3, cp.base, { key: 'ov' }); on(C, 0, 4.6, 5.0, 4.7, 0.3, F, { g: 0.42 }); on(C, 0, 4.7, 2.4, 1.6, 0.25, P, { g: 0.72 }); on(C, 0, 6.6, 6.2, 2.2, 0.28, F, { g: 0.36, back: 1 });
    for (const q of [-1, 1]) { on(C, q * 1.9, 1.3, 0.9, 2.6, 0.28, St, { g: 0.46 }); on(C, q * 1.8, 2.8, 0.9, 5.6, 0.28, St, { g: 0.42, back: 1, tilt: q * -6 }); on(C, q * 1.9, 2.55, 0.55, 0.55, 0.2, C.swatch(BRASS, { gloss: 0.6 }), { g: 0.74 }); C.S.box('chest', [q * 1.9, B.chestH + 0.32, 0], [0.9, 0.3, B.chestD * 0.95], St); }
  } else {
    // a belt goes with trousers unless something else will be tied there
    const belted = !(C.o.outer_top && (C.shapeOf(C.o.outer_top).belt || C.shapeOf(C.o.outer_top).obi || C.shapeOf(C.o.outer_top).sash)); hoop(C, 'trunk', 'hips', high, high + 0.75, g + 0.1, lo);
    if (belted && !C.kid && (s.seams || s.crease || s.cargo || C.cut.belt || s.mat === 'leather')) belt(C, high + 0.05, high + 0.85, g + 0.2, C.cut.belt || (lum(cp.base) < 0.25 ? [92, 66, 46] : HIDE));
  }
  deco(C, s.deco, { inst, s, cp, slot: 'bottom', g });
}
export function belt(C, r0, r1, g, col, metal = C.cut.metal || BRASS) {
  hoop(C, 'trunk', 'hips', r0, r1, g, col); const h = 1.1, F = tile(C, 1.3, h, 0.5, metal, { fn: (f, x, y, w, hh) => (f === 'front' && x > 0 && x < w - 1 && y > 0 && y < hh - 1 ? ramp(col, -0.3) : ramp(metal, f === 'top' ? 0.5 : x === 0 ? 0.3 : -0.05)) }); on(C, 0, (r0 + r1) / 2, 1.3, h, 0.36, F, { g: g - 0.02 }); on(C, -1.7, (r0 + r1) / 2, 0.45, 0.95, 0.25, C.swatch(ramp(col, -0.2)), { g: g + 0.02 });
}

// ------------------------------------------------------------------------------------------------- the feet
function shoes(C, inst, s) {
  const { B } = C, kind = s.kind || 'shoes', st = s.style || (kind === 'boots' ? 'boot' : 'plain'), cp = cloth(inst, { span: [18, 18], weave: s.fur ? 'fur' : kind === 'boots' || st === 'oxford' || st === 'loafer' ? 'leather' : 'plain', noHoles: !s.holes && inst.q < 5, lively: 0.07 }), tr = trimCol(s.trim), dark = lum(cp.base) < 0.2;
  const sole = st === 'sneaker' ? [236, 234, 228] : st === 'clog' || st === 'geta' ? [156, 114, 66] : st === 'zori' ? [226, 208, 168] : st === 'oxford' || st === 'heel' ? [34, 28, 27] : dark ? ramp(cp.base, -0.45) : [62, 46, 36], thong = st === 'geta' || st === 'zori', bare = kind === 'sandals' || thong, sh = s.chunky ? 0.85 : st === 'geta' ? 1.2 : st === 'zori' ? 0.45 : st === 'heel' ? 0.3 : 0.4;
  const g = bare ? 0.12 : 0.24, k = footBlocks(B, g, bare ? 0 : 0.2), q = k.q, W = q.w + g * 2, D = q.heel - q.toe + g * 2, zc = (q.heel + q.toe) / 2, So = tile(C, 4, Math.max(0.5, sh), 5, sole, { fn: (f, x, y, w, h) => (f === 'top' ? ramp(sole, -0.1) : undefined) });
  if (kind === 'boots') C.info.boots = SHAFT[s.height] ?? 8.7;
  for (const sd of SD) {
    // the sole, in two so that it bends where the foot does (the teeth of geta under it)
    const split = q.heel - q.ball + g, fr = q.ball - q.toe + g, y = -sh / 2 + 0.05, lift = 0; C.S.box('ankle' + sd, [0, y + lift, q.ball + split / 2], [W + 0.12, sh, split], So, {}); C.S.box('toe' + sd, [0, y + lift, -fr / 2], [W + 0.12, sh, fr], So, {});
    if (st === 'heel') C.S.box('ankle' + sd, [0, -0.62, q.heel - 0.5], [W * 0.5, 1.1, 0.8], C.swatch(ramp(cp.base, -0.2)), { taper: [0.7, 0.7] });
  }
  void D; void zc; const lift = sh - 0.05 + (st === 'heel' ? 0.75 : 0); C.lift = Math.max(C.lift || 0, lift);
  if (thong) { const c2 = Math.abs(lum(cp.base) - lum(cp.c2)) > 0.18 ? cp.c2 : [176, 40, 46], F = C.swatch(c2); for (const sd of SD) for (const e of [-1, 1]) C.S.box('toe' + sd, [e * W * 0.24, q.th + 0.08, -0.5], [0.42, 0.24, 1.7], F, { rot: [0, e * -0.5, 0] }); return; }
  if (kind === 'sandals') { const F = strip(C, 0.8, cp.base, { key: 'snd' }); for (const sd of SD) { C.S.box('toe' + sd, [0, q.th * 0.5, -0.75], [W + 0.1, q.th + 0.24, 0.75], F); C.S.box('ankle' + sd, [0, q.h * 0.55, q.ball + 0.7], [W + 0.1, q.h + 0.3, 0.7], F); hoop(C, 'leg' + sd, 'hip' + sd, 10.4, 10.95, 0.12, cp.base); if (C.app.cu === 'sun' || C.app.cu === 'verdant') { hoop(C, 'leg' + sd, 'hip' + sd, 9.3, 9.75, 0.1, cp.base); hoop(C, 'leg' + sd, 'hip' + sd, 8.2, 8.65, 0.1, cp.base); } } return; }
  // the foot of it
  const low = st === 'flat' || st === 'loafer' || st === 'heel', cap = st === 'sneaker' ? [240, 238, 232] : ramp(cp.base, dark ? 0.16 : -0.12), lace = lum(cp.base) > 0.6 ? [70, 60, 60] : [226, 218, 200];
  const Up = (toe) => patchOf(C, cp, q.w, toe ? q.th : q.h, toe ? 2 : 3, { fn: (f, x, y, w, h) => { if (tr && f !== 'top' && f !== 'bottom' && y === 0) return tr; if (toe && s.tabi && f === 'front' && x === (w >> 1) - 1) return ramp(cp.base, -0.5); if (st === 'sneaker' && !toe && f === 'top' && x > 1 && x < w - 2 && y % 2 === 0) return lace; if (st === 'sneaker' && toe && (f === 'front' || (f !== 'top' && y > h - 3))) return cap; if (st === 'sneaker' && !toe && (f === 'right' || f === 'left') && (x + y) % 4 === 1) return cp.c2; if (st === 'oxford' && toe && f === 'top' && (x + y) % 4 === 0) return ramp(cp.base, 0.34); if (toe && f === 'top' && y === h - 1 && !dark) return ramp(cp.base, 0.2); return undefined; } });
  const Fh = Up(false), Ft = Up(true); for (const sd of SD) { C.S.box('ankle' + sd, k.heel[0], k.heel[1], Fh, { skip: ['bottom'] }); C.S.box('toe' + sd, k.toe[0], k.toe[1], Ft, { skip: ['bottom'] }); if (st === 'loafer' || st === 'flat') C.S.box('toe' + sd, [0, q.th + 0.25, -0.35], [W * 0.62, 0.22, 0.6], C.swatch(st === 'flat' ? cp.c2 : ramp(cp.base, 0.25))); if (st === 'clog') C.S.box('toe' + sd, [0, q.th * 0.6, -1.0], [W + 0.16, q.th, 1.6], Ft); }
  if (low) return;
  // the shaft
  const top = kind === 'boots' ? SHAFT[s.height] ?? 8.7 : s.high ? 9.7 : 10.7, gs = kind === 'boots' ? 0.27 : 0.2, sp = part(C, 4, 12 - Math.floor(top), 4, Math.floor(top)); if (!sp) return;
  lay(C, sp, 'base', top, 12, (c) => { let e = cp(c); if (!e) return null; const f = c.face === 'front'; if (s.laces && f && c.fx > 2 && c.fx < 5) e = c.sy % 2 ? lace : ramp(cp.base, -0.4); if (s.fur && c.row < top * U + 2) e = ramp(FUR, (noise(c.sx, c.sy, 3) - 0.5) * 0.5); if (c.row === Math.round(top * U)) e = ramp(e, 0.14); return e; });
  for (const sd of SD) { shell(C, 'leg' + sd, 'hip' + sd, sp, 'base', top, 11.25, (r) => gs + (r < top + 0.5 ? 0.05 : 0), { top: true }); if (kind === 'boots') hoop(C, 'leg' + sd, 'hip' + sd, top, top + (s.fur || C.cut.fur ? 1.0 : 0.6), gs + (s.fur || C.cut.fur ? 0.3 : 0.07), s.fur || C.cut.fur ? C.cut.fur || FUR : ramp(cp.base, dark ? 0.12 : -0.16), { lively: s.fur ? 0.34 : 0.06 }); if (kind === 'boots' && s.buckles) hoop(C, 'leg' + sd, 'hip' + sd, 10.1, 10.6, gs + 0.12, ramp(cp.base, -0.3)); }
}

// ------------------------------------------------------------------------------------------------- the trunk and the arms
const crossTop = (y) => 10.5 - y * 0.45, crossUnder = (y) => 4.5 + y * 0.55;
function obiColour(cp) { return Math.abs(lum(cp.base) - lum(cp.c2)) > 0.2 ? cp.c2 : lum(cp.base) > 0.5 ? [150, 40, 60] : [214, 176, 72]; }
const EMBLEM = [['..XXXX..', '.X....X.', 'X..XX..X', 'X.X..X.X', 'X.X..X.X', 'X..XX..X', '.X....X.', '..XXXX..'], ['...XX...', '...XX...', 'XXXXXXXX', '.XXXXXX.', '..XXXX..', '.XX..XX.', 'XX....XX', '........'], ['.XX..XX.', 'XXXXXXXX', 'XXXXXXXX', 'XXXXXXXX', '.XXXXXX.', '..XXXX..', '...XX...', '........'], ['.XXXXXX.', 'XXXXXXXX', 'X..XX..X', 'X..XX..X', 'XXXXXXXX', '.XX..XX.', '.XXXXXX.', '.X.X.X..'], ['XXXXXXXX', '........', 'XXXXXXXX', '........', 'XXXXXXXX', '........', 'XXXXXXXX', '........']];

function top(C, inst, s, jk) {
  const { L, B } = C, kind = s.kind || 'shirt', neck = s.neck || 'crew', tr = trimCol(s.trim || (C.cut.edge && !['tee', 'tank'].includes(kind) ? C.cut.edge : null)), loose = ['robe', 'sweater', 'tunic'].includes(kind), gown = ['dress', 'robe'].includes(kind) || !!s.skirt;
  const weave = kind === 'mail' ? 'mail' : s.mat === 'metal' ? 'plate' : kind === 'vest' || kind === 'corset' ? 'leather' : kind === 'sweater' ? 'knit' : kind === 'robe' ? 'silk' : kind === 'tunic' || kind === 'shirt' ? 'linen' : 'plain', cp = cloth(inst, { span: [48, 24], weave, loose: loose ? 1 : 0.4, lively: 0.08, pat: kind === 'sweater' && inst.pat === 'solid' ? 'solid' : undefined }), c2 = cp.c2, hi = ramp(cp.base, 0.42), lo = ramp(cp.base, -0.3);
  const g = s.fit === 'tight' || kind === 'corset' ? 0.13 : kind === 'tee' || kind === 'tank' ? 0.17 : loose ? 0.3 : 0.2, tucked = !gown && !!C.o.outer_bottom && C.shapeOf(C.o.outer_bottom).kind === 'skirt', sashed = !C.kid && !gown && !s.belt && !s.obi && !s.sash && C.cut.sash && ['shirt', 'tunic'].includes(kind) && !(jk && jk.kind === 'apron');
  if (kind === 'harness') {
    // straps and a ring: over whatever is under it
    const F = strip(C, 5, cp.base, { key: 'h' }); for (const q of [-1, 1]) { on(C, q * 1.75, 2.6, 0.75, 5.2, 0.3, F, { g: 0.12, tilt: q * 9 }); on(C, q * 1.6, 2.6, 0.75, 5.2, 0.3, F, { g: 0.12, back: 1, tilt: q * -12 }); C.S.box('chest', [q * 2.1, B.chestH + 0.24, 0], [0.75, 0.28, B.chestD], F); } hoop(C, 'trunk', 'hips', 5.1, 5.8, 0.16, cp.base); on(C, 0, 4.4, 1.0, 1.0, 0.35, C.swatch(C.cut.metal || STEEL, { gloss: 0.6 }), { g: 0.24 }); C.info.topLen = 6; return;
  }
  const len = kind === 'corset' ? 8.6 : s.length ? ROWS[s.length] ?? 9.5 : kind === 'tunic' ? 12 : 9.5, end = sashed ? Math.min(len, 8.2) : tucked && len > 8.6 ? 8.6 : len, off = neck === 'off_shoulder', r0 = kind === 'corset' ? 2.4 : off ? 1.6 : 0, hemT = len * U, lower = s.lower === 'hakama' ? hexToRgb(s.lower_col || '#4a4a52') : null, lcp = lower ? cloth({ ...inst, col: s.lower_col || '#4a4a52', pat: 'solid' }, { span: [48, 24], loose: 1, weave: 'linen' }) : null, collarC = neck === 'sailor' ? (lum(cp.base) > 0.6 ? [34, 46, 96] : c2) : null, under = [240, 238, 230];
  C.info.topLen = len;
  // the cloth: necklines cut from the front; what is only drawn is drawn
  const paint = (c) => {
    const x = c.fx, r = c.sy, f = c.face === 'front', b = c.face === 'back', m = Math.abs(x - 7.5);
    if (f) { if (neck === 'v' && r < 6 - m * 1.1) return null; if ((neck === 'scoop' || neck === 'lace') && r < 4 && m < 5 - r) return null; if (neck === 'laced' && r < 6 - m * 1.6) return null; if (neck === 'torn' && r < 2 + noise(x, 1, cp.seed) * 2 && m < 4.4) return null; if (neck === 'crew' && r < 1 && m < 2.5) return null; if (neck === 'sailor' && r < 7 - m * 1.2) return null; if (neck === 'cross' && r < 6 && x > crossUnder(r) + 0.4 && x < crossTop(r) - 0.4) return kind === 'robe' || kind === 'dress' ? under : null; if (kind === 'tank' && r < 4 && m > 5.6) return null; }
    if ((c.face === 'left' || c.face === 'right') && r < 4 && kind === 'tank') return null;
    let k = cp(c); if (!k) return null; if (s.ragged && inst.q > 2 && r >= hemT - 2 && noise(c.sx >> 1, 7, cp.seed) < 0.4) return null;
    if (lcp && r >= 15) return ramp(lcp(c) || k, (f || b) && x % 3 === 0 ? -0.24 : 0);
    if (r > 7 && r < 16 && (f || b)) k = ramp(k, r < 10 ? -0.1 : -0.07); if (r >= hemT - 1) k = ramp(k, -0.16); if (s.pocket && f && r >= 12 && r < 16 && m < 5) k = ramp(k, r === 12 ? -0.3 : -0.1); if (inst.pat === 'print' && f && r >= 4 && r < 12 && x >= 4 && x < 12) k = EMBLEM[(inst.seed || 0) % 5][r - 4][x - 4] === 'X' ? c2 : k;
    if (kind === 'corset' && f && m < 1) k = r % 2 ? k : c2; if (s.laced && kind !== 'corset' && f && m < 1.6 && r > 6 && r < 15) k = r % 2 ? ramp(k, -0.3) : c2; if (tr && neck === 'v' && f && r < 7.8 - m * 1.1) k = tr; if (tr === TRIM.neon && f && r === 9) k = tr; if (tr && len < 12 && r >= hemT - 2 && r < hemT) k = tr;
    if (kind === 'robe' && neck !== 'cross' && f && m < 1) k = tr || ramp(k, -0.3); if (s.crest && r > 3 && r < 6 && ((f && (x === 3 || x === 4 || x === 11 || x === 12)) || (b && m < 1))) k = [236, 232, 222]; if (s.rune && f && GLYPH[r - 7] && GLYPH[r - 7][x - 5] === 'X') k = RUNE;
    if (b && collarC && r < 11 && m < 6.6) k = r === 9 || (m > 4.6 && m < 5.6) ? under : collarC; if (tr && r < 1 && b) k = tr; return k;
  };
  lay(C, L.body, 'over', r0, len, paint); if (!off && kind !== 'corset') lid(C, L.body, 'over', 'top', (c) => (kind === 'tank' && c.fx > 5 && c.fx < 10 ? null : cp(c))); if (len >= 12) lid(C, L.body, 'over', 'bottom', lcp || cp);
  const gr = (r) => { const e = g + (loose && r > 5 ? 0.12 : 0) + (gown || r < 7.5 ? 0 : (r - 7.5) * (loose ? 0.05 : 0.02)) + (sashed && r > 6 ? 0.04 : 0); return [e, e, e]; }; shell(C, 'trunk', 'hips', L.body, 'over', r0, gown ? 8.4 : end, gr, { top: !off && kind !== 'corset', two: neck === 'v' || neck === 'laced' });
  if (!gown && !sashed && !tucked && len < 12 && kind !== 'mail') hoop(C, 'trunk', 'hips', len - 0.55, len, (r) => gr(r)[0] + 0.07, tr || (kind === 'sweater' ? lo : ramp(cp.base, -0.14)), { lively: 0.06, top: false, bottom: true });
  // the arms
  const sl = s.sleeve || (['tank', 'vest', 'wrap', 'corset'].includes(kind) ? 'none' : 'short'), rows = { none: 0, short: 5.1, puff: 4.1, long: 10.2, rolled: 6.9, wide: 7.4 }[s.rolled ? 'rolled' : sl] ?? 5.1, cuffC = s.cuffs && !tr ? (lum(c2) < 0.3 ? c2 : INK) : tr || ramp(cp.base, kind === 'sweater' ? -0.22 : -0.14);
  if (rows && kind !== 'vest' && kind !== 'wrap') {
    const ga = g + (loose ? 0.05 : 0), up = (r) => ga + (sl === 'puff' ? (r > 0.4 && r < 3.4 ? 0.62 : 0.2) : r > rows - 1.5 ? 0.06 : 0) + (r < 0.2 ? 0.02 : 0);
    for (const sd of SD) {
      const a = sd === 'L' ? L.larm : L.rarm; lay(C, a, 'over', off ? 1.2 : 0, rows, (c) => { let k = cp(c); if (!k) return null; if (s.crest && c.face === 'back' && c.sy > 2 && c.sy < 5 && c.fx > 2 && c.fx < 5) k = [236, 232, 222]; if (sl === 'puff' && c.fx % 2) k = ramp(k, -0.12); if (s.ragged && inst.q > 2 && c.sy >= rows * U - 2 && noise(c.sx >> 1, 9, cp.seed) < 0.4) return null; return k; });
      if (!off) lid(C, a, 'over', 'top', (c) => { const k = cp(c); return k && ramp(k, 0.14); }); shell(C, 'arm' + sd, 'shoulder' + sd, a, 'over', off ? 1.2 : 0, rows, up, { top: !off, two: rows < 7 });
      if (sl === 'wide') bell(C, sd, cp, inst, rows - 0.3, ga, tr); else if (!s.ragged) { const w = s.rolled ? 1.0 : sl === 'long' ? 0.75 : s.cuffs ? 0.85 : 0.5; hoop(C, 'arm' + sd, 'shoulder' + sd, rows - (sl === 'long' ? 0.3 : 0.1), rows - (sl === 'long' ? 0.3 : 0.1) + w, ga + 0.13, s.rolled ? ramp(cp.base, 0.16) : cuffC, { lively: 0.07 }); if (sl === 'long' && s.cuffs) onLimb(C, 'arm' + sd, 'shoulder' + sd, sd, 10.3, 0.4, 0.4, 0.2, C.swatch(C.cut.metal || BRASS, { gloss: 0.6 }), { g: ga + 0.13 }); }
    }
  } else if (kind === 'vest' || kind === 'wrap') for (const sd of SD) hoop(C, 'arm' + sd, 'shoulder' + sd, 0.1, 0.7, g + 0.16, lo, { bottom: true });
  const skirted = C.o.outer_bottom && (C.shapeOf(C.o.outer_bottom).kind === 'skirt'); neckline(C, inst, s, cp, { neck, g, tr, hi, lo, c2, kind, collarC, under, jk: jk && jk.kind !== 'apron' && jk.kind !== 'sash' });
  front(C, inst, s, cp, { neck, g, tr, hi, lo, c2, kind, len, gown, jk });
  // from the waist down
  if (gown) {
    const stole = s.stole ? (lum(cp.base) > 0.6 ? [40, 66, 128] : tr || c2) : null, ap = s.apron, n = THIGHS[s.length] ?? 1.05, gm = HEMS[s.hem];
    hang(C, inst, { row: 7.4, len: n, fit: lower ? 'pleated' : s.skirt || (kind === 'robe' ? 'regular' : 'flared'), g: g + 0.08, weave: lower ? 'linen' : weave, cp: lower ? cloth({ ...inst, col: s.lower_col || '#4a4a52', pat: 'solid' }, { span: [48, 30], hem: 99, loose: 1, weave: 'linen', y0: 10 }) : null, paint: (c, k, h) => { const f = c.face === 'front', m = Math.abs(c.fx - 7.5); if (gm) { const e = gm(c, k, h, cp, C); if (e === null) return null; k = e || k; } if (ap && f && m < 5.2 && c.sy < h * 0.72) return ramp(IVORY, (m > 4.4 || c.sy > h * 0.72 - 2 ? -0.14 : 0) + patch(c.fx, c.sy, 5) * 0.03); if (stole && f && m > 1.6 && m < 4 && c.sy < h - 2) return m > 3.2 && tr ? tr : stole; if (tr && c.sy >= h - 3 && c.sy < h - 1) return tr; if (tr && kind === 'robe' && neck !== 'cross' && f && m < 1) return tr; if (neck === 'cross' && !lower && f && c.fx > 9 && c.fx < 11) return ramp(k, -0.28); return k; } });
  } else if (len >= 12 && !sashed && !skirted) hang(C, inst, { row: 9.4, len: 0.42, fit: 'regular', g: g + 0.14, weave, cut: s.belt || C.cut.belt ? 'all' : 'open', gap: 0.7, paint: (c, k, h) => (tr && c.sy >= h - 3 && c.sy < h - 1 ? tr : k) });
  // round the waist
  if (s.obi) { const ob = obiColour(cp), a = s.obi === 'taiko' ? [5.3, 8.2] : s.obi === 'bow' ? [5.7, 8.0] : [6.4, 7.9]; hoop(C, 'trunk', 'hips', a[0], a[1], g + 0.26, ob); if (s.obi === 'taiko') hoop(C, 'trunk', 'hips', 6.55, 6.95, g + 0.38, [214, 70, 92]); knotBehind(C, s.obi, ob); }
  else if (s.sash) { const e = tr || c2; hoop(C, 'trunk', 'hips', 6.6, 8.1, g + 0.2, e); tie(C, 'sash', -1.9, 7.5, e, { g: g + 0.24, len: 4.2 }); }
  else if (s.belt) belt(C, 6.9, 7.8, g + 0.2, C.cut.belt || HIDE);
  else if (sashed) {
    // the wanderers' knot: a dark sash wound round and tied at the hip, the shirt's tail under it
    const e = s.sash_col ? hexToRgb(s.sash_col) : C.cut.sash; if ((end < len || len >= 8) && !tucked) { const F = patchOf(C, cp, 4.6, 2.5, 0.3, { y: 12, fn: (f, x, y, w, h) => (f === 'front' && y >= h - 1 && (x < 2 || x > 6) ? null : f === 'front' && y >= h - 2 && x < 1 ? null : undefined) }); on(C, 0.1, 9.9, 4.6, 2.5, 0.28, F, { g: 0.26 }); on(C, 0, 9.4, 5.2, 1.7, 0.28, patchOf(C, cp, 5, 1.7, 0.3, { y: 12 }), { g: 0.26, back: 1 }); }
    hoop(C, 'trunk', 'hips', 6.75, 8.45, g + 0.2, e, { lively: 0.2 }); hoop(C, 'trunk', 'hips', 7.0, 7.9, g + 0.3, ramp(e, 0.06), { lively: 0.2 }); tie(C, 'sash', -2.0, 7.9, e, { g: g + 0.24, len: 3.2 });
  }
  if (C.cut.brace && !gown && !jk && !C.kid && !s.deco && ['shirt', 'tee', 'vest', 'tunic', 'sweater', 'tank'].includes(kind) && C.seed % 3) {
    // the workers' harness: a strap from the shoulder to the hip, its buckle, a pouch
    const F = strip(C, 5, C.cut.brace, { key: 'br' }), q = C.seed % 2 ? 1 : -1; on(C, q * 0.55, 2.0, 0.85, 3.4, 0.26, F, { g: g + 0.06, tilt: q * -30 }); on(C, q * -1.3, 5.3, 0.85, 4.6, 0.26, F, { g: g + 0.06, tilt: q * -22 }); on(C, q * -0.2, 3.4, 0.85, 8.2, 0.26, F, { g: g + 0.08, back: 1, tilt: q * 30 }); on(C, q * -0.35, 3.5, 1.1, 1.0, 0.34, C.swatch(C.cut.metal, { gloss: 0.5 }), { g: g + 0.24, tilt: q * -28 });
  }
  // what this people's makers put on it (deco.js) - as far as nothing is worn over it
  if (!jk || ['apron', 'sash'].includes(jk.kind) || jk.bare) deco(C, s.deco, { inst, s, cp, slot: 'top', g, len, gown, jk });
}

// a wide sleeve from the elbow: it opens towards the hand and hangs down behind it
function bell(C, sd, cp, inst, r0, g, tr, k = 1) {
  const p = (C.bells = C.bells || new Map()).get(inst) || part(C, 5, 5, 5, 7); if (!p) return; if (!C.bells.has(inst)) { C.bells.set(inst, p); lay(C, p, 'base', 7, 12, (c) => { const e = cp({ ...c, sy: c.sy + 14 }); return e && (tr && c.sy >= 8 ? tr : c.sy >= 9 ? ramp(e, -0.16) : e); }); }
  shell(C, 'arm' + sd, 'shoulder' + sd, p, 'base', Math.max(7, r0), 11.3, (r) => { const t = clamp((r - 7) / 4.3); return [g + 0.14 + t * 0.75 * k, g + 0.14 + t * 0.35 * k, g + 0.14 + t * 2.0 * k, t * -0.4]; }, { two: true });
}

// what is round the neck, and lies on the breast
function neckline(C, inst, s, cp, { neck, g, tr, hi, lo, c2, kind, collarC, under, jk }) {
  const { B } = C, both = (f) => { f(1); f(-1); }, light = lum(cp.base) > 0.72 ? ramp(cp.base, -0.12) : ramp(cp.base, 0.72);
  switch (neck) {
    case 'flaps': {
      // over a dark collar, two pale flaps from the neck to the breastbone, and where there is a yoke a pale band across the breast
      // in two halves, stepped at its ends, a patch of light on each, a tongue of cloth between
      const dk = lum(c2) < 0.3 ? c2 : INK; neckRing(C, -0.62, 0.86, 0.3, dk); on(C, 0, 0.75, 2.9, 1.5, 0.2, C.swatch(dk, { gloss: 0.03 }), { g: g * 0.8, taper: [0.45, 1] });
      const F = tile(C, 1.35, 2.5, 0.4, ramp(cp.base, 0.34)); both((q) => on(C, q * 1.74, 0.86, 1.35, 2.3, 0.36, F, { g: g + 0.02, tilt: q * -44 })); on(C, 0, 1.0, 5.2, 1.9, 0.3, tile(C, 5, 2, 0.5, ramp(cp.base, 0.24)), { g: g + 0.02, back: 1 });
      if (s.yoke && B.grow > 0.5 && !jk) { const Y = tile(C, 3, 2.0, 0.5, light, { lively: 0.045, fn: (f, x, y, w, h) => (f === 'front' && x > 1 && x < 4 && y > 0 && y < 3 ? ramp(light, 0.3) : undefined) }), e = tile(C, 0.5, 1, 0.5, light, { lively: 0.045 }), k = B.chestW / 5.3; both((q) => { on(C, q * 1.5 * k, 2.85, 3.0 * k, 2.1, 0.5, Y, { g: g + 0.12 }); on(C, q * 3.1 * k, 2.7, 0.42, 0.95, 0.4, e, { g: g + 0.07 }); }); on(C, -0.05, 3.9, 0.62, 1.8, 0.3, tile(C, 0.6, 1.8, 0.5, ramp(cp.base, 0.1)), { g: g + 0.36 }); }
      break;
    }
    case 'collar': case 'sailor': {
      const col = collarC || (s.tie || s.bow ? [244, 242, 236] : ramp(cp.base, lum(cp.base) > 0.7 ? -0.05 : 0.22)), F = tile(C, 2.0, 1.0, 0.4, col); neckRing(C, -0.6, 0.8, 0.26, col); both((q) => on(C, q * 1.2, 0.72, 2.0, 1.0, 0.36, F, { g: g + 0.04, tilt: q * -34 }));
      if (collarC) { const V = tile(C, 3.4, 1.1, 0.3, collarC, { fn: (f, x, y, w, h) => (f === 'front' && y === h - 1 ? under : undefined) }); both((q) => on(C, q * 1.5, 1.7, 3.7, 1.1, 0.28, V, { g: g + 0.03, tilt: q * -47 })); on(C, 0, 2.4, 5.6, 4.0, 0.3, tile(C, 5.5, 4, 0.5, collarC, { fn: (f, x, y, w, h) => (f === 'back' && (y === h - 2 || ((x === 1 || x === w - 2) && y < h - 1)) ? under : undefined) }), { g: g + 0.05, back: 1 }); } break;
    }
    case 'stand': case 'high': neckRing(C, -0.62, neck === 'high' ? 1.05 : 0.85, 0.28, tr || ramp(cp.base, -0.16)); if (neck === 'high') on(C, 0, 0.9, 2.2, 1.0, 0.24, tile(C, 2.2, 1, 0.5, tr || lo), { g: g + 0.02 }); break;
    case 'turtle': neckRing(C, -0.65, 1.0, 0.34, ramp(cp.base, 0.08)); neckRing(C, -0.65, 0.5, 0.46, lo); break;
    case 'fur': neckRing(C, -0.9, 1.2, 0.9, C.cut.fur || FUR, { lively: 0.34, flare: 0.2 }); hoop(C, 'trunk', 'hips', 0, 0.9, 0.5, C.cut.fur || FUR, { lively: 0.34 }); break;
    case 'hood': hoodDown(C, inst, cp, g); break;
    case 'ruffle': neckRing(C, -0.55, 0.85, 0.42, ramp(IVORY, 0.05), { flare: 0.25, fn: (x) => (x % 2 ? ramp(IVORY, -0.16) : undefined) }); for (let i = 0; i < 3; i++) on(C, 0, 1.0 + i * 1.05, 2.1 - i * 0.42, 1.15, 0.5, tile(C, 2, 1.1, 0.5, IVORY, { fn: (f, x, y, w, h) => (f === 'front' && y === h - 1 && x % 2 ? null : f === 'front' && x % 2 ? ramp(IVORY, -0.12) : undefined) }), { g: g + 0.1 + i * 0.07 }); break;
    case 'v': both((q) => on(C, q * 1.2, 1.35, 0.7, 3.4, 0.26, tile(C, 0.7, 3.3, 0.5, tr || ramp(cp.base, 0.18)), { g: g + 0.02, tilt: q * 38 })); break;
    case 'laced': both((q) => on(C, q * 0.85, 1.3, 0.6, 2.9, 0.26, tile(C, 0.6, 2.8, 0.5, ramp(cp.base, 0.18)), { g: g + 0.02, tilt: q * 16 })); for (let i = 0; i < 3; i++) on(C, 0, 1.0 + i * 0.75, 1.5 - i * 0.35, 0.28, 0.2, C.swatch(IVORY), { g: g + 0.2, tilt: i % 2 ? 14 : -14 }); break;
    case 'cross': {
      // the left over the right, always: a band from beside the neck to the other hip, one from the other side that goes under it
      const E = tr || (lum(cp.base) > 0.5 ? ramp(cp.base, -0.3) : ramp(cp.base, 0.24)), F = tile(C, 0.95, 4, 0.5, E); on(C, -1.35, 1.2, 0.95, 2.9, 0.24, F, { g: g + 0.03, tilt: -36 }); on(C, 1.15, 1.7, 0.95, 3.9, 0.28, F, { g: g + 0.08, tilt: 34 }); on(C, -1.35, 4.9, 0.95, 3.6, 0.28, F, { g: g + 0.08, tilt: 28 }); neckRing(C, -0.6, 0.75, 0.24, E, { skip: ['front'] }); break;
    }
    case 'off_shoulder': { const E = lum(cp.base) > 0.7 ? ramp(cp.base, -0.08) : hi, fr = (x, y, w, h) => (y === h - 1 && x % 3 === 0 ? ramp(E, -0.3) : x % 2 ? ramp(E, -0.08) : undefined); hoop(C, 'trunk', 'hips', 1.5, 3.0, g + 0.32, E, { fn: fr, key: 'fr' }); for (const sd of SD) hoop(C, 'arm' + sd, 'shoulder' + sd, 1.3, 3.0, g + 0.4, E, { fn: fr, key: 'fr' }); break; }
    case 'scoop': case 'lace': case 'crew': if (kind !== 'tank' && kind !== 'corset') { if (neck === 'crew') neckRing(C, -0.55, 0.5, 0.3, tr || ramp(cp.base, -0.12)); else on(C, 0, 1.95, 3.2, 0.45, 0.24, tile(C, 3, 0.5, 0.5, ramp(cp.base, 0.2)), { g: g + 0.02 }); } break;
    default: break;
  }
}
export function hoodDown(C, inst, cp, g) {
  // thrown back: a roll about the neck, the bag of it between the shoulders, its strings
  const { B } = C, F = patchOf(C, cp, 5, 2.4, 2, { k: 0.05 }), I = patchOf(C, cp, 3.6, 1.2, 1, { k: -0.45 }); C.S.box('chest', [0, B.chestH - 0.55, B.chestD / 2 + 0.75 + g], [B.chestW * 0.9, 2.5, 1.7], F, { taper: [0.7, 0.6] }); C.S.box('chest', [0, B.chestH + 0.5, B.chestD / 2 + 0.4 + g], [B.chestW * 0.66, 0.5, 1.6], I); for (const q of [1, -1]) { C.S.box('chest', [q * (B.neckW / 2 + 0.75), B.chestH + 0.12, 0.1], [1.0, 0.95, B.chestD + 0.7], F, { rot: [0.12, 0, q * -0.3] }); on(C, q * 0.95, 0.75, 1.9, 0.9, 0.6, F, { g, tilt: q * -30 }); const b = C.chain('string' + (q < 0 ? 'L' : 'R'), 'chest', [q * 0.8, B.chestH - 1.05, -B.chestD / 2 - 0.75 - g], [0.95, 0.85], { stiff: 0.1, drag: 0.1, weight: 0.7, keep: ['back'], r: 0.12, back: false }); b.forEach((n, i) => C.S.box(n, [0, -0.42, 0], [0.22, 0.95, 0.22], C.swatch(i ? ramp(IVORY, -0.1) : IVORY))); }
}
// buttons, a tie, a bow, a waistcoat, pockets, badges, a bib
function front(C, inst, s, cp, { neck, g, tr, c2, kind, len, gown, jk }) {
  const both = (f) => { f(1); f(-1); }, btn = C.swatch(tr || C.cut.metal || against(cp.base, 0.5), { gloss: 0.5 });
  if (s.vest && !jk) {
    const p = part(C, 8, 9, 4), vc = cloth({ ...inst, col: inst.col2 || '#4a3a30', pat: 'solid' }, { span: [48, 18], weave: 'wool', lively: 0.08 }); if (p) { lay(C, p, 'base', 0.4, 8.4, (c) => (c.face === 'front' && Math.abs(c.fx - 7.5) < 3.4 - c.sy * 0.32 ? null : (c.face === 'left' || c.face === 'right') && c.sy < 3 ? null : vc(c))); shell(C, 'trunk', 'hips', p, 'base', 0.4, 8.4, g + 0.14, { two: true }); for (let i = 0; i < 3; i++) on(C, -0.15, 5.2 + i, 0.4, 0.4, 0.18, C.swatch(C.cut.metal || BRASS, { gloss: 0.6 }), { g: g + 0.14 }); both((q) => on(C, q * 2.0, 6.5, 1.3, 0.35, 0.16, C.swatch(ramp(vc.base, -0.3)), { g: g + 0.14 })); }
  } else if (s.buttons && neck !== 'flaps') { const n = len > 8 ? 4 : 3; for (let i = 0; i < n; i++) on(C, 0, 2.2 + i * 1.5, 0.4, 0.4, 0.18, btn, { g: g }); on(C, 0, 4.5, 0.9, 6.6, 0.08, patchOf(C, cp, 0.9, 6, 0.5, { k: 0.1 }), { g: g - 0.02 }); }
  if (s.tie) { const e = c2; on(C, 0, 0.95, 0.85, 0.75, 0.4, tile(C, 0.9, 0.8, 0.5, e), { g: g + 0.2, taper: [0.7, 1] }); on(C, 0, 2.5, 0.95, 2.6, 0.24, tile(C, 1, 2.5, 0.5, e, { fn: (f, x, y) => (f === 'front' && (x + y) % 4 === 0 ? ramp(e, 0.34) : undefined) }), { g: g + 0.1 }); on(C, 0, 4.7, 1.15, 2.0, 0.22, tile(C, 1.1, 2, 0.5, e, { fn: (f, x, y) => (f === 'front' && (x + y) % 4 === 0 ? ramp(e, 0.34) : undefined) }), { g: g + 0.1 }); }
  if (s.bow) { const e = lum(c2) > 0.2 && lum(c2) < 0.85 ? c2 : [204, 56, 78], F = tile(C, 1.5, 1.2, 0.5, e); both((q) => on(C, q * 1.05, 1.3, 1.5, 1.2, 0.42, F, { g: g + 0.14, tilt: q * 14, taper: [1, 1] })); on(C, 0, 1.3, 0.75, 0.8, 0.55, tile(C, 0.7, 0.8, 0.5, ramp(e, -0.12)), { g: g + 0.14 }); both((q) => on(C, q * 0.5, 2.5, 0.6, 1.4, 0.2, F, { g: g + 0.12, tilt: q * 14 })); }
  if (s.apron && gown) { const F = tile(C, 4.4, 3.6, 0.3, IVORY, { lively: 0.04 }); on(C, 0, 4.8, 4.2, 3.6, 0.22, F, { g: g + 0.08 }); both((q) => { on(C, q * 1.9, 1.7, 0.75, 3.0, 0.22, strip(C, 3, IVORY, { key: 'ap' }), { g: g + 0.08 }); C.S.box('chest', [q * 1.9, C.B.chestH + 0.34 + g, 0], [0.75, 0.24, C.B.chestD], C.swatch(IVORY)); }); hoop(C, 'trunk', 'hips', 7.0, 7.8, g + 0.2, IVORY); tie(C, 'apron', 0, 7.4, IVORY, { back: 1, g: g + 0.22, len: 4, k: 1.15 }); }
  if (s.pocket) on(C, 0, 7.0, 3.8, 1.9, 0.3, patchOf(C, cp, 3.8, 1.9, 0.5, { k: -0.06 }), { g: g + 0.04 }); if (s.insignia) on(C, -1.7, 2.4, 0.8, 0.8, 0.2, C.swatch(BRASS, { gloss: 0.6 }), { g: g + 0.02 }); if (s.badge) on(C, -1.7, 3.0, 1.3, 0.8, 0.18, tile(C, 1.3, 0.8, 0.5, [246, 244, 238], { fn: (f, x, y) => (f === 'front' && y === 1 && x > 0 ? [60, 60, 70] : undefined) }), { g: g + 0.02 });
  if (s.clasp) { on(C, 0, 1.8, 0.95, 0.95, 0.3, tile(C, 1, 1, 0.5, BRASS), { g: g + 0.16, tilt: 45 }); on(C, 0, 1.8, 0.6, 0.6, 0.3, C.swatch(JADE, { gloss: 0.8 }), { g: g + 0.34, tilt: 45 }); } if (s.ties) for (let i = 0; i < 2; i++) on(C, 1.7, 5.2 + i * 1.5, 1.2, 0.35, 0.18, C.swatch(ramp(cp.base, -0.34)), { g: g + 0.06, tilt: -18 });
  if (s.stole && !gown) both((q) => on(C, q * 1.6, 4.5, 1.0, 7, 0.2, tile(C, 1, 7, 0.5, tr || c2), { g: g + 0.08 })); else if (s.stole) both((q) => { const e = lum(cp.base) > 0.6 ? [40, 66, 128] : tr || c2; on(C, q * 1.55, 1.8, 1.15, 3.4, 0.24, tile(C, 1.1, 3.4, 0.5, e), { g: g + 0.1 }); on(C, q * 1.45, 5.4, 1.15, 3.8, 0.24, tile(C, 1.1, 3.6, 0.5, e, { fn: (f, x, y) => (f === 'front' && y === 5 ? tr || BRASS : undefined) }), { g: g + 0.1 }); });
  if (s.mat === 'metal') { both((q) => { on(C, q * 1.45, 2.8, 2.7, 3.0, 0.4, tile(C, 2.7, 3, 0.5, STEEL, { fn: (f, x, y) => (f === 'front' && x === 0 ? ramp(STEEL, 0.6) : undefined) }), { g }); for (const sd of SD) hoop(C, 'arm' + sd, 'shoulder' + sd, 0, 1.8, 0.5, STEEL); }); hoop(C, 'trunk', 'hips', 6.4, 7.2, g + 0.2, HIDE); }
}
function knotBehind(C, kind, col) {
  const F = (w, h, t, k = 0) => tile(C, w, h, t, ramp(col, k)); if (C.B.sex === 'f' && kind === 'taiko') { on(C, 0, 6.2, 4.4, 3.8, 1.2, F(4.4, 3.8, 1.2), { g: 0.6, back: 1 }); on(C, 0, 7.0, 4.6, 0.5, 1.4, C.swatch([214, 70, 92]), { g: 0.6, back: 1 }); on(C, 0, 8.6, 2.2, 1.8, 0.5, F(2.2, 1.8, 0.5, -0.1), { g: 0.7, back: 1 }); } else if (C.B.sex === 'f') { for (const q of [1, -1]) { on(C, q * 2.1, 6.3, 3.0, 2.0, 0.7, F(3, 2, 0.7), { g: 0.6, back: 1, tilt: q * 12 }); on(C, q * 0.85, 8.6, 1.3, 3.2, 0.35, F(1.3, 3.2, 0.5, -0.08), { g: 0.7, back: 1, tilt: q * 8 }); } on(C, 0, 6.4, 1.3, 1.5, 1.1, F(1.3, 1.5, 1, -0.12), { g: 0.6, back: 1 }); } else { on(C, 0.6, 7.1, 2.2, 1.1, 0.7, F(2.2, 1.1, 0.7), { g: 0.4, back: 1 }); on(C, 0.2, 7.5, 1.0, 1.2, 0.5, F(1, 1.2, 0.5, -0.12), { g: 0.5, back: 1, tilt: 20 }); }
}

// ------------------------------------------------------------------------------------------------- over it all
function jacket(C, inst, s) {
  const { B } = C, kind = s.kind || 'jacket', st = s.style, tr = trimCol(s.trim === true ? 'gold' : s.trim), both = (f) => { f(1); f(-1); };
  const weave = st === 'biker' || s.mat === 'leather' ? 'leather' : st === 'denim' ? 'denim' : st === 'cardigan' ? 'knit' : st === 'puffer' ? 'puffer' : s.quilted ? 'quilt' : kind === 'coat' || st === 'blazer' || st === 'suit' ? 'wool' : 'canvas', cp = cloth(inst, { span: [48, 24], weave, loose: 0.5, lively: 0.07 }), lo = ramp(cp.base, -0.3), g = 0.56 + (st === 'puffer' ? 0.24 : kind === 'coat' ? 0.06 : 0);
  if (kind === 'sash') { const E = (h) => tile(C, 1.6, h, 0.5, cp.base, { fn: (f, x) => (f === 'front' && (x === 0 || x === 2) ? ramp(cp.base, -0.26) : undefined) }), a = E(3.6), b = E(5); on(C, 1.2, 1.9, 1.6, 4.0, 0.26, a, { g: 0.44, tilt: -30 }); on(C, -1.1, 5.7, 1.6, 4.8, 0.26, b, { g: 0.44, tilt: -28 }); on(C, 0, 3.8, 1.6, 8.6, 0.26, b, { g: 0.44, back: 1, tilt: 32 }); on(C, -2.2, 8.0, 1.5, 1.5, 0.4, C.swatch(BRASS, { gloss: 0.6 }), { g: 0.5, tilt: 45 }); on(C, -2.2, 8.0, 0.85, 0.85, 0.4, C.swatch(s.gem === 'jade' ? JADE : s.gem === 'rune' ? RUNE : [170, 50, 60], { gloss: 0.8 }), { g: 0.72, tilt: 45 }); C.S.box('chest', [2.2, B.chestH + 0.5, 0], [1.6, 0.3, B.chestD + 0.6], C.swatch(cp.base)); return; }
  if (kind === 'apron') {
    const crest = (c, k) => { const r = Math.hypot(c.fx - 7.5, (c.sy - 9) * 1.0); return s.crest && ((r > 2.4 && r < 3.6) || r < 1.3) ? IVORY : k; }; hoop(C, 'trunk', 'hips', 7.2, 8.1, 0.48, ramp(cp.base, -0.14)); hang(C, inst, { row: 7.8, len: s.waist ? 1.35 : 1.0, fit: 'tight', cut: 'front', g: 0.46, weave: 'canvas', paint: (c, k, h) => crest(c, c.sy >= h - 1 ? ramp(k, -0.2) : k) }); tie(C, 'apron', 0, 7.7, ramp(cp.base, -0.06), { back: 1, g: 0.5, len: 3.4 });
    if (!s.waist) { on(C, 0, 4.5, 4.8, 4.6, 0.26, patchOf(C, cp, 4.8, 4.6, 0.3), { g: 0.42 }); on(C, 0.2, 5.6, 2.2, 1.6, 0.24, patchOf(C, cp, 2.2, 1.6, 0.5, { k: -0.12 }), { g: 0.66 }); both((q) => { on(C, q * 1.7, 1.2, 0.6, 2.6, 0.22, strip(C, 2.5, cp.base, { key: 'as' }), { g: 0.42, tilt: q * 10 }); C.S.box('chest', [q * 1.45, B.chestH + 0.46, 0.2], [0.6, 0.24, B.chestD], C.swatch(ramp(cp.base, -0.1))); }); } return;
  }
  if (kind === 'tabard') {
    const E = tr || c2of(cp), W = 4.7, F = patchOf(C, cp, W, 5.4, 0.4, { fn: (f, x, y, w) => (f === 'front' || f === 'back') && (x === 0 || x === w - 1) ? E : s.layered && y === 9 ? E : (s.insignia || s.emblem) && f === 'front' && y > 3 && y < 9 && GLYPH[y - 4] && GLYPH[y - 4][x - Math.round(w / 2) + 3] === 'X' ? (s.emblem === 'rune' ? RUNE : cp.c2) : undefined });
    for (const bk of [0, 1]) { on(C, 0, 2.3, W, 4.0, 0.34, F, { g: 0.44, back: bk }); on(C, 0, 6.2, W, 4.0, 0.32, F, { g: 0.44, back: bk }); hang(C, inst, { row: 8.2, len: 0.86, fit: 'tight', cut: bk ? 'back' : 'front', g: 0.46, paint: (c, k, h) => (Math.abs(c.fx - 7.5) > 6.4 || (c.sy >= h - 3 && c.sy < h - 1) ? E : k) }); } C.S.box('chest', [0, B.chestH + 0.5, 0], [W, 0.34, B.chestD + 0.9], C.swatch(cp.base)); belt(C, 6.9, 7.8, 0.72, HIDE); return;
  }
  if (kind === 'carapace') {
    // The front of somebody's chest (sentient/sim/made.py), taken off along its own seams, beaten a size out, lined, and hung on straps. The lamp in it was theirs.
    // It is still warm in the mornings
    const m = cp.base, sd = inst.seed || 1, D = [40, 36, 40], E = (w, h, t2, k = 0, fn) => tile(C, w, h, t2, ramp(m, k), { lively: 0.13, fn: (f, x, y, a, b) => (fn && fn(f, x, y, a, b)) || (f === 'front' && (x === 0 || y === b - 1) ? ramp(m, k - 0.28) : f === 'front' && y === 0 ? ramp(m, k + 0.3) : undefined) }), cw = B.chestW, cu = C.swatch([176, 104, 66], { gloss: 0.6 }), dk = C.swatch(D, { gloss: 0.3 }), br = C.swatch(BRASS, { gloss: 0.65 }), hot = C.swatch([255, 164, 72], { gloss: 0.98 }), g0 = 0.34;
    hoop(C, 'trunk', 'hips', 1.2, 8.6, 0.24, ramp(HIDE, -0.18), { bottom: true });                                                                                                         // (leather under it, laced at the sides)
    both((q) => { on(C, q * cw * 0.235, 2.75, cw * 0.44, 3.5, 0.95, E(cw * 0.44, 3.4, 1), { g: g0, taper: [0.9, 1], tilt: q * -3 }); on(C, q * cw * 0.27, 1.05, cw * 0.36, 0.9, 0.8, E(cw * 0.36, 0.9, 1, 0.1), { g: g0 + 0.1, tilt: q * 12 }); on(C, q * cw * 0.4, 5.6, cw * 0.15, 3.4, 0.7, E(1, 3.4, 0.6, -0.12), { g: g0 - 0.04, tilt: q * -8 }); });
    on(C, 0, 3.0, 1.15, 4.0, 0.6, dk, { g: g0 + 0.35 }); on(C, 0, 3.2, 0.95, 1.5, 0.5, dk, { g: g0 + 0.72 }); on(C, 0, 3.2, 0.62, 1.15, 0.3, hot, { g: g0 + 1.06 }); both((q) => { on(C, q * 0.62, 3.2, 0.24, 1.7, 0.4, br, { g: g0 + 0.78 }); });       // where the light was
    for (let i = 0; i < 4; i++) { const w2 = cw * (0.66 - i * 0.055); on(C, 0, 5.35 + i * 0.98, w2, 0.86, 0.62, E(w2, 0.9, 0.6, 0.06 - i * 0.05), { g: g0 + 0.24 - i * 0.05 }); both((q) => on(C, q * (w2 / 2 - 0.35), 5.35 + i * 0.98, 0.32, 0.32, 0.2, br, { g: g0 + 0.86 - i * 0.05 })); }       // four lames over the belly, riveted
    // what it was bolted to, at the shoulders: sockets with nothing in them; and over them the straps
    for (const sd2 of SD) { const q = sg(sd2); C.S.box('chest', [q * (cw / 2 + 0.05), B.chestH - 1.25, -0.4], [1.0, 1.9, 1.9], cu, { rot: [0.785, 0, 0] }); C.S.box('chest', [q * (cw / 2 + 0.5), B.chestH - 1.25, -0.4], [0.3, 1.0, 1.0], dk, { rot: [0.785, 0, 0] }); C.S.box('chest', [q * cw * 0.3, B.chestH + 0.42, 0.1], [1.15, 0.34, B.chestD + 1.1], C.swatch(HIDE, { gloss: 0.12 })); on(C, q * cw * 0.3, 0.35, 0.95, 0.75, 0.3, br, { g: g0 + 0.5 }); on(C, q * cw * 0.2, 4.4, 1.0, 9.0, 0.24, C.swatch(HIDE, { gloss: 0.12 }), { g: 0.32, back: true, tilt: q * 24 }); }
    for (let i = 0; i < 5; i++) on(C, 0, 1.6 + i * 1.25, 1.5 - i * 0.08, 0.9, 0.7, tile(C, 1.5, 0.9, 0.7, [206, 192, 158], { lively: 0.14 }), { g: 0.36, back: true });                 // (somebody's spine, down the back of it, to hold it shut)
    neckRing(C, -0.75, 0.9, 0.62, ramp(m, -0.1), { flare: 0.22, skip: ['back'] }); belt(C, 8.2, 9.1, 0.36, HIDE); on(C, cw * 0.3, 1.9, 1.5, 0.6, 0.14, tile(C, 1.5, 0.6, 0.4, IVORY, { fn: (f, x, y) => (f === 'front' && (x + sd) % 2 === 0 ? INK : undefined) }), { g: g0 + 0.96 });   // (a number)
    const W3 = [[176, 48, 48], [48, 80, 160], [208, 168, 48]]; for (let i = 0; i < 3; i++) { const e = C.chain('cw' + i, 'hips', [-1.2 + i * 1.1 + (sd % 3) * 0.3, B.hipH ? B.hipH * 0.55 : 1.6, -B.chestD / 2 - 0.95], [0.9, 0.9, 0.7 + (i % 2) * 0.5], { stiff: 0.05, drag: 0.08, weight: 0.8, keep: ['legs'], r: 0.15 }); e.forEach((n) => C.S.box(n, [0, -0.45, 0], [0.26, 1.0, 0.26], C.swatch(W3[i], { gloss: 0.4 }))); }
    void tr; return;
  }
  if (kind === 'cloak') { cloak(C, inst, s, cp, tr); if (s.hood) hoodDown(C, inst, cp, 0.7); return; }
  // an open front shows what is under it; lapels, a collar that stands behind, pockets with flaps, a hem
  const len = kind === 'coat' ? 12 : kind === 'vest' ? 9 : st === 'biker' || st === 'bomber' ? 9.2 : 10.2, open = !s.zip && st !== 'denim', p = part(C, 8, 12, 4), a = s.sleeveless || kind === 'vest' ? null : part(C, 4, 11, 4), bc = lum(cp.base) < 0.32 ? [222, 218, 206] : [40, 38, 46], gap = (r) => (r < 9 ? 2.9 - r * 0.2 : 1.2);
  lay(C, p, 'base', 0, len, (c) => { const x = c.fx, r = c.sy, m = Math.abs(x - 7.5), f = c.face === 'front', b = c.face === 'back'; if (open && f && m < gap(r) && !(s.belt && r > 13 && r < 17)) return null; if (!open && f && r < 3 - m) return null; let k = cp(c); if (!k) return null; if (s.zip && f && x === 7) k = r % 2 ? [196, 196, 202] : [128, 128, 136]; if (s.collar_band && f && m < gap(r) + 2 && r < 20) k = bc; if (s.crest === 'back' && b) { const d = Math.hypot(x - 7.5, r - 9.5); if ((d > 2.2 && d < 3.5) || d < 1.3) k = [238, 234, 222]; } if (st === 'patrol' && (b || f) && r > 7 && r < 10) k = r === 8 ? [232, 236, 240] : [206, 212, 218]; if (st === 'utility' && r === 11) k = ramp(k, 0.3); if (r >= len * U - 1) k = ramp(k, -0.2); return k; });
  lid(C, p, 'base', 'top', (c) => cp(c)); shell(C, 'trunk', 'hips', p, 'base', 0, kind === 'coat' ? 8.6 : len, (r) => g + (r > 7 ? (r - 7) * 0.03 : 0), { top: true, two: true });
  if (a) { const rows = 10.3; lay(C, a, 'base', 0, rows, (c) => { let k = cp(c); if (!k) return null; if (st === 'patrol' && c.sy > 9 && c.sy < 12) k = [214, 218, 224]; return k; }); lid(C, a, 'base', 'top', (c) => { const k = cp(c); return k && ramp(k, 0.12); }); for (const sd of SD) { const wide = s.sleeve === 'wide'; shell(C, 'arm' + sd, 'shoulder' + sd, a, 'base', 0, wide ? 7.4 : rows, g - 0.08, { top: true }); if (wide) bell(C, sd, cp, inst, 7.2, g, null, 1.15); else hoop(C, 'arm' + sd, 'shoulder' + sd, rows - 1, rows + 0.1, g + 0.04, s.fur ? FUR : st === 'bomber' ? lo : ramp(cp.base, -0.16), { lively: s.fur ? 0.34 : 0.07 }); if ((st === 'suit' || st === 'blazer' || s.buttons) && !wide) onLimb(C, 'arm' + sd, 'shoulder' + sd, sd, 9.6, 0.35, 0.35, 0.14, C.swatch(C.cut.metal || lo, { gloss: 0.5 }), { g: g + 0.02, side: 0, back: 1 }); if (st === 'patrol' || C.app.cu === 'aurelian' || st === 'biker') C.S.box('shoulder' + sd, [sg(sd) * 0.1, 1.95, 0], [B.armW + 0.9, 0.3, B.armD * 0.66], C.swatch(C.app.cu === 'aurelian' ? BRASS : lo, { gloss: 0.3 })); } }
  // the collar
  const cb = s.collar_band ? bc : s.fur ? FUR : st === 'denim' || st === 'biker' ? cp.base : ramp(cp.base, lum(cp.base) > 0.5 ? -0.12 : 0.1);
  if (s.fur) { neckRing(C, -0.85, 1.2, 1.0, FUR, { lively: 0.34, flare: 0.15, skip: ['front'] }); both((q) => on(C, q * 1.5, 1.2, 1.5, 3.2, 0.7, tile(C, 1.5, 3, 0.7, FUR, { lively: 0.34 }), { g, tilt: q * 24 })); } else if (!s.hood) neckRing(C, -0.6, st === 'bomber' ? 0.7 : 0.95, 0.55, st === 'bomber' ? lo : cb, { skip: ['front'], flare: 0.12 });
  if (s.lapels || st === 'biker') { const F = patchOf(C, cp, 1.7, 3.2, 0.4, { k: lum(cp.base) > 0.5 ? -0.14 : 0.14 }), N = patchOf(C, cp, 1.5, 0.9, 0.4, { k: lum(cp.base) > 0.5 ? -0.14 : 0.14 }); both((q) => { on(C, q * 1.75, 2.5, 1.5, 3.6, 0.3, F, { g: g + 0.02, tilt: q * 20, taper: [0.42, 1] }); on(C, q * 2.0, 0.95, 1.7, 0.85, 0.34, N, { g: g + 0.06, tilt: q * -22 }); }); } else if (st === 'denim') { const F = patchOf(C, cp, 1.9, 1, 0.4, { k: 0.08 }); both((q) => on(C, q * 1.25, 0.9, 2.0, 1.0, 0.34, F, { g: g + 0.03, tilt: q * -32 })); }
  if (s.buttons) { const F = C.swatch(C.cut.metal || (lum(cp.base) > 0.4 ? [50, 40, 36] : BRASS), { gloss: 0.5 }), n = kind === 'coat' ? 3 : 2; for (let i = 0; i < n; i++) { on(C, -0.95, 4.9 + i * 1.5, 0.45, 0.45, 0.2, F, { g: g + 0.02 }); if (kind === 'coat') on(C, 0.95 + 0.5, 4.9 + i * 1.5, 0.45, 0.45, 0.2, F, { g: g + 0.02 }); } }
  if (s.pockets || ['denim', 'suit', 'blazer', 'utility', 'patrol', 'biker'].includes(st) || kind === 'coat') { const F = patchOf(C, cp, 1.9, 0.8, 0.4, { k: 0.06 }), D = patchOf(C, cp, 1.9, 1.7, 0.4, { k: -0.05 }); both((q) => { if (s.pockets || st === 'denim' || st === 'utility') { on(C, q * 1.95, 3.6, 1.8, 1.6, 0.3, D, { g: g + 0.02 }); on(C, q * 1.95, 2.9, 1.9, 0.6, 0.3, F, { g: g + 0.14 }); } on(C, q * 2.05, kind === 'coat' ? 9.2 : 7.9, 1.9, 0.7, 0.26, F, { g: g + 0.06 }); }); }
  if (s.belt) belt(C, 6.8, 7.8, g + 0.14, st === 'biker' ? INK : lo); if (st === 'bomber') hoop(C, 'trunk', 'hips', len - 1, len, g + 0.1, lo, { top: false }); else if (kind !== 'coat') hoop(C, 'trunk', 'hips', len - 0.5, len, (r) => g + 0.06 + (r - 7) * 0.03, ramp(cp.base, -0.14), { top: false, skip: open ? ['front'] : null });
  if (s.emblem || s.badge) on(C, -1.8, 2.6, 0.95, 1.0, 0.22, tile(C, 1, 1, 0.5, BRASS, { fn: (f, x, y) => (f === 'front' && x === 1 && y === 1 ? cp.c2 : undefined) }), { g: g + 0.03 }); if (s.insignia) for (const sd of SD) onLimb(C, 'arm' + sd, 'shoulder' + sd, sd, 2.2, 1.0, 1.0, 0.14, C.swatch(BRASS, { gloss: 0.5 }), { g: g - 0.04 }); if (s.ties) { on(C, 0, 4.6, 2.2, 0.35, 0.2, C.swatch(IVORY), { g: g + 0.02 }); on(C, 0, 5.2, 0.5, 1.4, 0.2, C.swatch(IVORY), { g: g + 0.04 }); }
  if (kind === 'coat') hang(C, inst, { row: 7.9, len: THIGHS[s.length] ?? 1.05, fit: 'regular', cut: open ? 'open' : 'all', gap: 0.7, g: g + 0.06, weave, paint: (c, k, h) => (s.fur && c.sy >= h - 3 ? ramp(FUR, (noise(c.sx, c.sy, 3) - 0.5) * 0.5) : c.sy >= h - 1 ? ramp(k, -0.2) : k) });
  if (s.hood) hoodDown(C, inst, cp, g);
}
const c2of = (cp) => (Math.abs(lum(cp.base) - lum(cp.c2)) > 0.12 ? cp.c2 : against(cp.base, 0.4));

// down the back in blocks that widen, on a chain; a mantle of the same over the shoulders
function cloak(C, inst, s, cp, tr) {
  const { B } = C, long = s.length === 'shin' || s.trim || C.app.cu === 'elder', len = (long ? 0.84 : 0.62) * (B.torsoH + B.legLen), n = 4, w0 = B.chestW + 1.2, w1 = B.chestW + 3.6, z = B.chestD / 2 + 0.85, col = s.fur ? FUR : tr || ramp(cp.base, -0.18), H = len / n, reg = C.rect(8, 14), ccp = cloth(inst, { span: [16, 28], hem: 28, weave: s.fur ? 'fur' : 'wool', loose: 1 });
  C.fill(reg, (x, y, w, h) => { const k = ccp({ sx: x, sy: y, fx: x, fw: w, face: 'back' }); return k && (tr && (x === 0 || x === w - 1 || y >= h - 2) ? tr : k); }); const b = C.chain('cape', 'chest', [0, B.chestH - 0.5, z], Array(n).fill(H), { stiff: 0.05, drag: 0.06, weight: 1.1, keep: ['back', 'legs'], r: 0.35, dir: [0, -1, 0.09], side: 0, back: true });
  b.forEach((nm, i) => { const a = lerp(w0, w1, i / n), e = lerp(w0, w1, (i + 1) / n), y0 = reg ? reg[1] + (i * reg[3]) / n : 0, r = [reg[0], y0, 8, reg[3] / n], sd = [reg[0], y0, 0.5, reg[3] / n]; C.S.box(nm, [0, -H / 2 + 0.12, -H * 0.045], [a, H + 0.3, 0.45], { front: r, back: r, left: sd, right: sd, bottom: [reg[0], reg[1] + 13, 8, 0.5], top: [reg[0], reg[1], 8, 0.5] }, { taper: [e / a, 1], rot: [-0.09, 0, 0], sh: 1 - i * 0.02 }); });
  hoop(C, 'trunk', 'hips', 0, 1.5, (r) => 0.62 + r * 0.24, s.fur ? FUR : cp.base, { lively: s.fur ? 0.34 : 0.1 }); for (const sd of SD) hoop(C, 'arm' + sd, 'shoulder' + sd, 0, 1.9, 0.62, s.fur ? FUR : cp.base, { lively: s.fur ? 0.34 : 0.1 }); neckRing(C, -0.7, 0.95, 0.75, col, { lively: s.fur ? 0.34 : 0.1, flare: 0.2 }); on(C, 0, 1.0, 1.0, 1.0, 0.4, C.swatch(C.cut.metal || BRASS, { gloss: 0.6 }), { g: 1.0, tilt: 45 }); if (s.gem) on(C, 0, 1.0, 0.6, 0.6, 0.4, C.swatch(s.gem === 'jade' ? JADE : RUNE, { gloss: 0.8 }), { g: 1.2, tilt: 45 });
}

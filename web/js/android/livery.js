// What is painted on them besides paint: the makers' marks and the shops' - pictures cut in texels - numbers, bars, warnings,
// stripes.  A unit carries its maker's mark (designs.js logo) unless whoever employs it had it repainted: then every part it was
// repainted on says whose it is (sentient/androids/livery.py: the brands; the repaint is in the part's look, "l<logo><pattern>
// <number>", and the order of LOGOS is the order there: tests/test_androids.py holds the two together).
//
// A picture is rows of characters: '#' the ink, 'o' the second ink, 'w' white, 'k' black, '1'-'5' its own colours, '.' nothing.
import { KIND, PAT, fin, shadeHex, mixHex, rgbOf, packed } from './kit.js';

export const LOGOS = {
  bars: ['1111111111', '2222222222', '3333333333', '4444444444', '5555555555'],
  waves: ['....#....', '...###...', '....#....', '.#..#..#.', '#.#.#.#.#', '#.#.#.#.#', '#.#.#.#.#', '.#..#..#.', '....#....'],
  tri: ['....#....', '...#.#...', '...#.#...', '..#...#..', '..#.o.#..', '.#.ooo.#.', '.#.....#.', '#########'],
  clip: ['..####..', '.#....#.', '.#.oo.#.', '.#.oo.#.', '.#.oo.#.', '.#.oo.#.', '.#..o.#.', '..oo..#.', '......#.', '...###..'],
  key: ['..###....', '.#...#...', '.#.o.#...', '.#...#...', '..###....', '...#.....', '...#.....', '...###...', '...#.....', '...##....'],
  flame: ['....#....', '...##....', '..###.#..', '..######.', '.###o###.', '.##ooo##.', '##oowoo##', '##owwwo##', '.#owwwo#.', '..#####..'],
  atom: ['..#...#..', '.#.#.#.#.', '#...#...#', '.#.#.#.#.', '..#.o.#..', '.#.#.#.#.', '#...#...#', '.#.#.#.#.', '..#...#..'],
  road: ['....#....', '...###...', '..##o##..', '.##ooo##.', '##ooooo##', '.###o###.', '..##o##..', '...###...', '....#....'],
  null: ['..####..#', '.#....##.', '#.....##.', '#....#..#', '#...#...#', '#..#....#', '.##.....#', '.##....#.', '#..####..'],
  cloud: ['...###....', '..#####...', '.#######..', '.########.', '##########', '##oooooo##', '.########.'],
  vee: ['#.......#', '##..o..##', '.#.ooo.#.', '.##.o.##.', '..#...#..', '..##.##..', '...#.#...', '...###...', '....#....'],
  pearl: ['..#####..', '.#wwooo#.', '#wwooooo#', '#wooooo##', '#oooooo##', '.#oooo##.', '..#####..', '.........', '##..##..#', '..##..##.'],
  spool: ['#########', '.#######.', '..ooooo..', '..#####..', '..ooooo..', '..#####..', '..ooooo..', '.#######.', '#########'],
  laurel: ['..#...#..', '.##...##.', '##.....##', '#..#o#..#', '##..o..##', '#.#.o.#.#', '##.ooo.##', '.##...##.', '..##.##..', '...###...'],
  recycle: ['....#....', '...###...', '..##.##..', '..#...#..', '#.......#', '##.....##', '###...###', '.##.#.##.', '...###...', '....#....'],
  tag: ['...######', '..#ooooo#', '.#o.oowo#', '#ooowwoo#', '.#oowwwo#', '..#ooooo#', '...######'],
  owl: ['#.......#', '##.....##', '#########', '#wo#.#ow#', '#ww#o#ww#', '####o####', '#########', '.#.#.#.#.', '..#####..'],
  hexh: ['...###...', '.##...##.', '#.o...o.#', '#.o...o.#', '#.ooooo.#', '#.o...o.#', '#.o...o.#', '.##...##.', '...###...'],
  sun: ['....#....', '.#..#..#.', '..#####..', '..#ooo#..', '###ooo###', '..#ooo#..', '..#####..', '.#..#..#.', '....#....'],
  moon: ['...###...', '..##.....', '.##....o.', '.##...ooo', '.##....o.', '.##......', '..##...#.', '...####..'],
  lyre: ['#..o.o..#', '#..o.o..#', '.#.o.o.#.', '.#.o.o.#.', '..##.##..', '..#####..', '...#.#...', '..#####..'],
  wings: ['###.....###', '.####.####.', '..##ooo##..', '...#ooo#...', '....ooo....', '.....o.....'],
  fish: ['..####...#', '.######.##', '##w#######', '##########', '.######.##', '..####...#'],
  mask: ['.#######.', '#########', '#..###..#', '#########', '####.####', '#.......#', '##.....##', '.##...##.', '...###...'],
  cross: ['..###..', '..###..', '#######', '#######', '#######', '..###..', '..###..'],
  gear: ['...##...', '.#.##.#.', '..####..', '###oo###', '###oo###', '..####..', '.#.##.#.', '...##...'],
  clock: ['..#####..', '.#..o..#.', '#...o...#', '#...o...#', '#...ooo.#', '#.......#', '#.......#', '.#.....#.', '..#####..'],
  river: ['#...#..#', '#...#..#', '#...#..#', '#...#..#', '#...#..#', '.#..#..#', '.......#'],
  flower: ['..###..', '.#####.', '##ooo##', '##owo##', '##ooo##', '.#####.', '..###..'],
  anchor: ['...###...', '...#.#...', '...###...', '....#....', '..#####..', '....#....', '#...#...#', '##..#..##', '.#######.', '...###...'],
  beam: ['#########', '#########', '...###...', '...###...', '...###...', '...###...', '#########', '#########'],
  tower: ['#.##.##.#', '#########', '#ooooooo#', '#oo###oo#', '#oo#o#oo#', '.#o###o#.', '.#ooooo#.', '..#ooo#..', '...#o#...', '....#....'],
  star: ['....#....', '....#....', '...###...', '#########', '.#######.', '..#####..', '..#####..', '.##...##.', '#.......#'],
  pick: ['.######..', '##....##.', '#....oo.#', '....oo..#', '...oo....', '..oo.....', '.oo......', 'oo.......'],
  maltese: ['##..#..##', '#########', '.###o###.', '.##ooo##.', '##ooooo##', '.##ooo##.', '.###o###.', '#########', '##..#..##'],
  wheat: ['....#....', '...###...', '.#.###.#.', '.##.#.##.', '..#####..', '.#..#..#.', '.##.#.##.', '..#####..', '....#....', '....#....'],
  ball: ['....o....', '....o....', '....o....', '..#####..', '.#ww####.', '##w######', '#########', '#########', '.#######.', '..#####..'],
  tree: ['....#....', '...###...', '..#####..', '...###...', '..#####..', '.#######.', '..#####..', '#########', '....o....', '....o....'],
  rocket: ['....#....', '...###...', '...#w#...', '...###...', '...###...', '..#####..', '.##.#.##.', '.#..o..#.', '....o....'],
  burger: ['..11111..', '.1w111w1.', '111111111', '222222222', '333333333', '444444444', '111111111', '.1111111.'],
  cup: ['..w..w...', '...w..w..', '#######..', '#######.#', '#######.#', '########.', '#######..', '.#####...', 'ooooooooo'],
  bread: ['.########.', '##########', '#.######.#', '.#oooooo#.', '.#oooooo#.', '.#oooooo#.', '.########.'],
  scissors: ['#.....#', '#.....#', '.#...#.', '..#.#..', '...#...', '..#.#..', '.oo.oo.', 'o..o..o', 'o..o..o', '.oo.oo.'],
  bag: ['..###..', '.#...#.', '#######', '#ooooo#', '#o#.#o#', '#oo#oo#', '#ooooo#', '#######'],
  book: ['.###.###.', '#www#www#', '#w.w#w.w#', '#www#www#', '#w.w#w.w#', '#www#www#', '#########'],
  bed: ['#........', '#........', '#.ww.....', '#.ooooooo', '#########', '#.......#', '#.......#'],
  fork: ['#.#.#..##', '#.#.#..##', '#.#.#..##', '#####..##', '..#....##', '..#....#.', '..#....#.', '..#....#.', '..#....#.'],
  house: ['....#....', '...###...', '..#####..', '.#######.', '#########', '.##...##.', '.##.o.##.', '.##.o.##.'],
  ticket: ['#########', '#ooooooo#', '.o#o#o#o.', '.ooooooo.', '.o#o#o#o.', '#ooooooo#', '#########'],
  parcel: ['#########', '####o####', '####o####', 'ooooooooo', '####o####', '####o####', '#########'],
  paw: ['..#..#..', '.##..##.', '#..##..#', '#.####.#', '.######.', '.######.', '..#..#..'],
  note: ['...#####.', '...#...#.', '...#...#.', '...#...#.', '.###.###.', '####.####', '.##...##.'],
  bolt: ['...###', '..###.', '.###..', '######', '...##.', '..##..', '.##...', '##....'],
  flag: ['#w#w#w#w', 'w#w#w#w#', '#w#w#w#w', 'w#w#w#w#', '#w#w#w#w', 'w#w#w#w#'],
  smile: ['..#####..', '.#ooooo#.', '#oo#o#oo#', '#oo#o#oo#', '#ooooooo#', '#o#ooo#o#', '#oo###oo#', '.#ooooo#.', '..#####..'],
  crown: ['#...#...#', '##.###.##', '#########', '#########', '#o#o#o#o#', '#########'],
  spade: ['....#....', '...###...', '..#####..', '.#######.', '#########', '#########', '.##.#.##.', '....#....', '..#####..'],
  heart: ['.##.##.', '#w#####', '#######', '#######', '.#####.', '..###..', '...#...'],
  film: ['##.##.##.', '#########', '#ooooooo#', '#ooooooo#', '#ooooooo#', '#########', '.##.##.##'],
  wrench: ['.#...#.', '##...##', '##...##', '.#####.', '..###..', '..###..', '..###..', '..###..', '..###..'],
  drop: ['...#...', '..###..', '..###..', '.#####.', '#######', '#w#####', '.#####.', '..###..'],
  snow: ['#..#..#', '.#.#.#.', '..###..', '#######', '..###..', '.#.#.#.', '#..#..#'],
  eye: ['...###...', '.##ooo##.', '#oo#w#oo#', '.##ooo##.', '...###...'],
  phone: ['.#######.', '#########', '##.###.##', '...###...', '..#####..', '.##ooo##.', '.##ooo##.', '.#######.'],
  leaf: ['......##', '...####.', '..#####.', '.##o###.', '.#o####.', '.o####..', 'o.###...'],
  hanger: ['....##...', '...#..#..', '......#..', '.....#...', '....#....', '..##.##..', '##.....##', '#########'],
  shoe: ['.##..##.', '##....##', '#o....o#', '#......#', '#o....o#', '##....##', '.##oo##.', '..####..'],
  bell: ['....#....', '...###...', '..#####..', '..#####..', '.#######.', '#########', '...#o#...'],
  cone: ['...#...', '..###..', '..www..', '.#####.', '.wwwww.', '#######', '#######'],
  ghost: ['..####..', '.######.', '#ww##ww#', '#wo##wo#', '########', '########', '#.#..#.#'],
  bulb: ['..#####..', '.#ooooo#.', '#oowoooo#', '#owooooo#', '#ooooooo#', '.#ooooo#.', '..#####..', '...###...', '...###...'],
  finch: ['...##...', '..#w##..', 'oo#####.', '..######', '..#####.', '...###..', '...#.#..'],
  umbrella: ['....#....', '..#####..', '.#######.', '#########', '#.#.#.#.#', '....#....', '....#....', '..#.#....', '..###....'],
  wheel: ['..#####..', '.#..#..#.', '#.#.#.#.#', '#..###..#', '####o####', '#..###..#', '#.#.#.#.#', '.#..#..#.', '..#####..'],
  skull: ['..#####..', '.#######.', '#..###..#', '#..###..#', '####.####', '.#######.', '..#.#.#..'],
  weight: ['..###..', '..#.#..', '.#####.', '#######', '#w#w#w#', '#######'],
};
export const LOGO_KEYS = Object.keys(LOGOS);
// the pictures that come in their own colours
const OWN = { bars: ['#58a845', '#f2b52c', '#ea6a22', '#cf3038', '#2f86c8'], burger: ['#d98a35', '#5aa03a', '#c83a2a', '#6a3a1e', '#e8c040'] };
const lum = (h) => { const c = rgbOf(h); return (c[0] * 0.3 + c[1] * 0.55 + c[2] * 0.15) / 255; };

// what a part says: {logo, pat, num, brand: whether an employer had it put there}
export function liveryOf(part) {
  const c = part.col && part.col.l, d = part.d;
  if (c) { const v = parseInt(c.slice(1), 16); return { logo: LOGO_KEYS[(v >> 16) % LOGO_KEYS.length], pat: (v >> 12) & 15, num: String(v & 4095).padStart(3, '0'), brand: true }; }
  return { logo: d.logo || 'gear', pat: 0, num: null, brand: false };
}

// ---- the paint shop.  All of them face -z about a point (turned by o.r); w: how wide
// a picture; o: {ink, ink2: hex, plate: a finish behind it, shape: 'round' | 'square', px}
export function logo(K, S, name, x, y, z, w, o = {}) {
  const R = LOGOS[name] || LOGOS.gear, n = Math.max(...R.map((r) => r.length)), px = o.px || w / n, base = o.on || S.shellHex, dark = lum(base) > 0.42, k = o.kind ?? KIND.paint, F = (hex) => fin(hex, { k, gloss: 0.35, paint: 0.5 });
  const ink = o.ink || (dark ? '#26282e' : '#f2ede0'), ink2 = o.ink2 || (S.P.a && Math.abs(lum(S.P.a) - lum(base)) > 0.12 ? S.P.a : dark ? '#c8452e' : '#f0b83a'), own = OWN[name] || [], I = { '#': F(ink), o: F(ink2), w: F('#f4f0e6'), k: F('#1c1d21') }; own.forEach((h, i) => { I[i + 1] = F(h); });
  K.push(x, y, z, ...(o.r || [0, 0, 0]));
  if (o.plate) { const h = R.length * px, m = px * 1.4; K.box(0, 0, 0.05, n * px + m * 2, h + m * 2, 0.12, o.plate, { ch: o.shape === 'round' ? Math.min(n, R.length) * px * 0.32 : 0.05 }); }
  K.bits(R, 0, 0, -0.03, px, I); K.pop();
}
export function text(K, str, x, y, z, h, hex, o = {}) { K.text(str, x, y, z, h / 5, fin(hex, { k: KIND.paint, gloss: 0.3, paint: 0.4 }), o); }
// a maker's plate: who, what, how many volts - too small to read and plainly there
export function plate(K, S, x, y, z, w, o = {}) {
  const f = fin(o.hex || '#c9ccd0', { k: KIND.chrome, gloss: 0.5 }), ink = fin('#2a2c30', { k: KIND.paint, gloss: 0.1, paint: 0 }), h = w * 0.62, r = S.n2; K.push(x, y, z, ...(o.r || [0, 0, 0])); K.box(0, 0, 0, w, h, 0.08, f, { ch: 0.03 });
  for (let i = 0; i < 4; i++) { const l = w * (0.36 + 0.4 * r(i * 1.7, 3.1, 21)); K.box((w * 0.84 - l) / 2, h * (0.3 - i * 0.2), -0.05, l, h * 0.09, 0.02, ink, { ch: 0 }); } K.pop();
}
// bars and their number
export function barcode(K, S, x, y, z, w, o = {}) {
  const k = fin('#1c1d21', { paint: 0, gloss: 0.1 }), n = 19; K.push(x, y, z, ...(o.r || [0, 0, 0])); K.box(0, 0, 0.02, w * 1.1, w * 0.62, 0.05, fin('#f2efe6', { k: KIND.paint, paint: 0.3 }), { ch: 0 });
  let i = 0, e = 0; while (i < n) { const t = 1 + Math.floor(S.n2(e * 1.31, 7.7, 22) * 2.6); if (e % 2 === 0) K.box((n / 2 - i - t / 2) * w / n, w * 0.06, -0.02, t * w / n, w * 0.38, 0.02, k, { ch: 0 }); i += t; e++; } K.text(String(100000 + (S.seed % 899999)), 0, -w * 0.21, -0.03, w * 0.026, k); K.pop();
}
// a warning: a triangle or a diamond with a mark in it
export function warning(K, S, x, y, z, w, mark = '!', o = {}) {
  const y1 = fin('#f2c21e', { k: KIND.paint, gloss: 0.35, paint: 0.4 }), k = fin('#1c1d21', { paint: 0 }); K.push(x, y, z, ...(o.r || [0, 0, 0])); const n = 7, px = w / n;
  K.bits(['...#...', '..#o#..', '..#o#..', '.#ooo#.', '.#ooo#.', '#ooooo#', '#######'], 0, 0, 0, px, { '#': k, o: y1 }); K.text(mark, 0, -px * 0.6, -0.02, px * 0.62, k); K.pop();
}
// stripes of a colour laid round a limb: rings as the limb's, from y0 down, n of them, each t thick and g apart
export function rounds(K, rings, y0, n, t, g, f, bandOf, o = {}) { for (let i = 0; i < n; i++) K.lathe(bandOf(rings, y0 - i * (t + g), y0 - i * (t + g) - t, o.e ?? 0.05, 2), f, { ...o }); }
export const inkOn = (hex, light = '#f2ede0', dark = '#26282e') => (lum(hex) > 0.42 ? dark : light);
export const hazard = (f, w = 2) => ({ ...f, pat: [PAT.hazard, w, 0, 0], paint: 0.6 });
export const checks = (f, hex, n = 1) => ({ ...f, pat: [PAT.checker, n, 0, packed(hex)] });
export const camo = (f, hex) => ({ ...f, pat: [PAT.camo, 2.4, 0, packed(hex)] });
export const chevrons = (f, hex, w = 2) => ({ ...f, pat: [PAT.chevron, w, 0, packed(hex)] });
export const pins = (f, hex, w = 1, d = 0.24) => ({ ...f, pat: [PAT.bands, w, d, packed(hex)] });
// a brand's trim: its second colour, in its pattern (sentient/androids/livery.py: plain, pinstripes, checks, chevrons, hazard, camouflage)
export function trimOf(S, f = S.f.a) {
  const base = S.shellHex, c2 = inkOn(f.hex, '#f2ede0', '#2a2c31'); void base;
  return [f, pins(f, c2, 1, 0.3), checks(f, c2, 0.5), chevrons(f, c2, 1.5), hazard({ ...f, c: fin('#f0b920').c, hex: '#f0b920' }, 1.6), camo(f, shadeHex(f.hex, 0.6))][S.lv.pat] || f;
}
// what a box of a body is marked with: o: {w, d: how wide and deep it is there, y: [the front's spot, the back's], band: where its trim goes round (0:
// nowhere) and how high, spot: [x, y, z, w] room for a picture in front}.  Whoever employs it is on its back in letters a street away can read
export function markBody(S, K, o) {
  if (S.q <= 1) return; const lv = S.lv, d = S.d, num = lv.num || String(100 + S.seed % 900), ink = inkOn(S.shellHex), back = o.d / 2 + (o.db || 0) + 0.04;
  if (o.band) { const [y, h] = o.band, f = trimOf(S, S.f.a); if (o.rings) K.lathe(o.rings(y + h / 2, y - h / 2, 0.06), f, { c: o.c ?? 0.3, seg: 20 }); else K.box(0, y, 0, o.w + 0.14, h, o.d + 0.14, f, { ch: 0, skip: ['top', 'bottom'] }); }
  if (o.back !== 0) { logo(K, S, lv.logo, 0, o.y[1], back, Math.min(o.w * 0.42, 3.4) * (o.k || 1), { r: [0, Math.PI, 0] }); text(K, num, 0, o.y[1] - Math.min(o.w * 0.42, 3.4) * 0.78 * (o.k || 1), back, 0.62 * (o.k || 1), ink, { r: [0, Math.PI, 0] }); plate(K, S, -o.w * 0.3, o.y[1] - 2.2 * (o.k || 1), back, 1.0 * (o.k || 1), { r: [0, Math.PI, 0] }); warning(K, S, o.w * 0.32, o.y[1] - 2.2 * (o.k || 1), back, 0.8 * (o.k || 1), '!', { r: [0, Math.PI, 0] }); }
  if (o.spot) { const [x, y, z, w, rx] = o.spot; logo(K, S, lv.logo, x, y, z, w, { r: [rx || 0, 0, 0], plate: lv.brand || o.plate ? S.f.lite : null, shape: 'round', on: lv.brand || o.plate ? '#f2efe6' : null }); }
}
// how far out a kit's side is about a height (what a mark is stuck to)
export function sideOf(K, y, s, h = 0.7, d = 0.9) { let x = 0; for (let i = 0; i < K.n; i++) if (Math.abs(K.P[i * 3 + 1] - y) < h + 2.2 && Math.abs(K.P[i * 3 + 2]) < d * 1.6) x = Math.max(x, K.P[i * 3] * s); let best = 0; for (let i = 0; i < K.I.length; i += 3) { const a = K.I[i] * 3, b = K.I[i + 1] * 3, c = K.I[i + 2] * 3; if (K.N[a] * s < 0.7) continue; const y0 = Math.min(K.P[a + 1], K.P[b + 1], K.P[c + 1]), y1 = Math.max(K.P[a + 1], K.P[b + 1], K.P[c + 1]), z0 = Math.min(K.P[a + 2], K.P[b + 2], K.P[c + 2]), z1 = Math.max(K.P[a + 2], K.P[b + 2], K.P[c + 2]); if (y0 < y && y1 > y && z0 < 0.1 && z1 > -0.1) best = Math.max(best, (K.P[a] + K.P[b] + K.P[c]) / 3 * s); } return best || x; }
// a limb's: a patch on its outer side, a number, bands of the trim.  o: {side, x: how far out its side is, y, w, num: [y, h], band: (y0, y1, e) -> draws one, bands: [[y0, y1]...]}
export function markLimb(S, K, o) {
  if (S.q <= 1) return; const s = o.side || 1, x = o.x ?? sideOf(K, o.y, s); K.push(s * (x + 0.04), 0, o.z || 0, 0, -s * Math.PI / 2, 0);
  if (o.y !== undefined) logo(K, S, S.lv.logo, 0, o.y, 0, o.w, { plate: S.lv.brand ? S.f.lite : null, shape: 'round', on: S.lv.brand ? '#f2efe6' : null }); if (o.num) text(K, S.lv.num || String(100 + S.seed % 900), 0, o.num[0], -0.01, o.num[1], inkOn(S.shellHex)); K.pop();
}
void mixHex;

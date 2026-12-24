// What grows wild: in the machine blight, in dry country and deep woods, under water, in caves (docs/kit.md; the kinds are at the
// end of sentient/world/kit.py, where they grow is world/wild4.py).  Their variant is a form: which of several they grew into.
import { def, rngOf } from './model.js';
import { enam, lit } from './stuff.js';
import { hose } from './works.js';
import { eye } from './lines.js';

const t = (tex, col, o) => [tex, col, o || {}];
const S = Math.sin, C = Math.cos;
const green = (c, o) => ['m_rough', c, o || {}];             // (a stem, a blade, a succulent: skin, not a sheet of leaves)
const pick = (a, r) => a[Math.floor(r() * a.length) % a.length];
const TIP = enam('#c8783a', 0.5), RUBBER = t('m_rough', '#22211f'), MEAT = t('m_sinew', '#7e3438', { g: 0.4 }), PALE = t('m_membrane', '#b8877a', { g: 0.3 }), OLD = t('m_bone', '#cbbd97', { g: 0.1 });
const form = (k, salt = 0) => rngOf(7919 * (k.v + 1) + salt);
// a leaf standing up from a point: broadest above its foot, drawn out to a tip
function leaf(k, x, y, z, w, h, th, m) {
  const a = w * 0.36, b = w * 0.5, c = th * 0.5, y1 = y + h * 0.42, y2 = y + h, o = { ao: 0.5 };
  for (const q of [-1, 1]) {
    k.quad([[x - a, y, z + q * c], [x + a, y, z + q * c], [x + b, y1, z + q * c], [x - b, y1, z + q * c]], [[2, 16], [8, 16], [9, 9], [1, 9]], [0, 0.1, q], m, o);
    k.quad([[x - b, y1, z + q * c], [x + b, y1, z + q * c], [x, y2, z], [x, y2, z]], [[1, 9], [9, 9], [5, 0], [5, 0]], [0, 0.2, q], m, o);
    k.quad([[x + q * a, y, z - c], [x + q * a, y, z + c], [x + q * b, y1, z + c], [x + q * b, y1, z - c]], [[0, 16], [1, 16], [1, 9], [0, 9]], [q, 0, 0], m, o);
    k.quad([[x + q * b, y1, z - c], [x + q * b, y1, z + c], [x, y2, z], [x, y2, z]], [[0, 9], [1, 9], [0.5, 0], [0.5, 0]], [q, 0.3, 0], m, o);
  }
}
// ... standing out from the middle, tilted out by so many degrees and turned about
function blade(k, a, tilt, w, h, th, m, y = 0) { k.turned('y', a, [8, 0, 8], () => k.turned('x', -tilt, [8, y, 8], () => leaf(k, 8, y, 8, w, h, th, m))); }

// ================================================================================================ the machine blight
def('wire_reed', (k) => { // it was a loom of cables once; it has learned to grow toward the light
  const r = form(k), n = 6 + Math.floor(r() * 4);
  for (let i = 0; i < n; i++) { const a = r() * 6.28, d = 1 + r() * 4, x = 8 + S(a) * d, z = 8 + C(a) * d, h = 9 + r() * 13, l = (r() - 0.5) * 4, q = (r() - 0.5) * 4, m = i % 3 === 0 ? MEAT : i % 3 === 1 ? 'cable' : RUBBER, w = 0.45 + r() * 0.5;
    k.alive(i % 2 ? 'waveX' : 'waveZ', [x, 0, z], () => { k.rod([x, 0, z], [x + l * 0.3, h * 0.45, z + q * 0.3], w, m); k.rod([x + l * 0.3, h * 0.45, z + q * 0.3], [x + l, h, z + q], w * 0.8, m);
      for (let j = 0; j < 3; j++) { const b = j * 2.1 + r(); k.rod([x + l, h - 0.1, z + q], [x + l + S(b) * 1.1, h + 1.4, z + q + C(b) * 1.1], 0.16, TIP, { ao: 0 }); } }); }
  k.prism(8, 0, 8, 4.2, 2.6, 0.7, t('m_rough', '#2c2724'), { n: 8 });
});
def('rib_fern', (k) => { // fronds of rib, a spine to each
  const r = form(k, 3), n = 4 + Math.floor(r() * 3); k.prism(8, 0, 8, 1.8, 1.2, 1.4, MEAT, { n: 7 });
  for (let i = 0; i < n; i++) { const a = (i / n) * 360 + r() * 30, L = 9 + r() * 5; k.turned('y', a, [8, 0, 8], () => k.alive('rockX', [8, 1, 8], () => { let y = 1, z = 8, d = 0.35;
    for (let s = 0; s < 6; s++) { const y1 = y + C(d) * L / 6, z1 = z - S(d) * L / 6; k.rod([8, y, z], [8, y1, z1], 0.85 - s * 0.1, OLD); const w = 3.1 - Math.abs(s - 1.5) * 0.62;
      if (s > 0) for (const q of [-1, 1]) { k.rod([8, y, z], [8 + q * w, y + 1.4, z - 0.9], 0.34, OLD, { ao: 0.3 }); k.rod([8 + q * w, y + 1.4, z - 0.9], [8 + q * w * 1.15, y + 0.2, z - 2], 0.24, OLD, { ao: 0.3 }); } y = y1; z = z1; d += 0.3; } })); }
});
def('lamp_bulb', (k) => { // a lamp on a stalk of gristle, caged in its own ribs.  Nobody lights it
  const r = form(k, 5), h = 8 + r() * 8, x = 8 + (r() - 0.5) * 3, z = 8 + (r() - 0.5) * 3, c = pick(['#ffa63c', '#ff8a2a', '#ffc45a', '#ff6a3a'], r);
  k.prism(8, 0, 8, 2.6, 1.2, 1.6, MEAT, { n: 8 }); hose(k, [[8, 1, 8], [8 + (x - 8) * 1.6, h * 0.5, 8 + (z - 8) * 1.6], [x, h, z]], 1.1, MEAT); k.prism(x, h - 0.6, z, 1.1, 1.8, 1.2, 'chitin', { n: 7 });
  k.alive('breathe', [x, h + 2.6, z], () => { k.prism(x, h + 0.6, z, 1.2, 2.3, 1.5, t('m_membrane', c, { e: 0.95 }), { n: 8, nobase: 1, open: 1, ghost: 1 }); k.prism(x, h + 2.1, z, 2.3, 2.1, 1.6, t('m_membrane', c, { e: 1 }), { n: 8, nobase: 1, open: 1, ghost: 1 }); k.prism(x, h + 3.7, z, 2.1, 0.5, 1.3, t('m_membrane', c, { e: 0.9 }), { n: 8, nobase: 1, ghost: 1 }); });
  for (let i = 0; i < 5; i++) { const a = i * 1.257; k.rod([x + S(a) * 1.7, h + 0.2, z + C(a) * 1.7], [x + S(a) * 2.9, h + 2.8, z + C(a) * 2.9], 0.34, OLD, { ao: 0 }); k.rod([x + S(a) * 2.9, h + 2.8, z + C(a) * 2.9], [x + S(a) * 0.9, h + 5.4, z + C(a) * 0.9], 0.3, OLD, { ao: 0 }); }
});
def('lung_sac', (k) => { // it has nothing to breathe for, and it breathes
  const r = form(k, 7); k.prism(8, 0, 8, 6.2, 5, 0.9, t('m_rough', '#3a2624'), { n: 9 });
  for (const [x, z, s, m] of [[5.4, 7.6, 1, PALE], [10.6, 8.6, 0.88, t('m_membrane', '#9a6a64', { g: 0.3 })]]) k.alive('breathe', [x, 1, z], () => { k.prism(x, 0.6, z, 2.4 * s, 3.7 * s, 2.2 * s, m, { n: 9, nobase: 1, open: 1, ghost: 1 }); k.prism(x, 0.6 + 2.2 * s, z, 3.7 * s, 3.1 * s, 2.2 * s, m, { n: 9, nobase: 1, open: 1, ghost: 1 }); k.prism(x, 0.6 + 4.4 * s, z, 3.1 * s, 0.8 * s, 1.7 * s, m, { n: 9, nobase: 1, ghost: 1 });
    for (let i = 0; i < 4; i++) { const a = i * 1.6 + r(); k.rod([x + S(a) * 3.7 * s, 2.6 * s, z + C(a) * 3.7 * s], [x + S(a + 0.4) * 2.2 * s, 5.7 * s, z + C(a + 0.4) * 2.2 * s], 0.22, 'sinew', { ao: 0 }); } });
  hose(k, [[5.4, 6, 7.6], [7.2, 8.8, 8], [8.4, 9.4, 8.2]], 1, MEAT); hose(k, [[10.6, 5.6, 8.6], [9.4, 8.6, 8.4], [8.4, 9.4, 8.2]], 0.9, MEAT); k.alive('gulp', [8.4, 10, 8.2], () => { for (let i = 0; i < 4; i++) k.prism(8.4, 9 + i * 1.1, 8.2, 0.75, 0.75, 1.1, i % 2 ? 'steel' : MEAT, { n: 7, open: 1, nobase: 1, ghost: 1 }); }); k.prism(8.4, 13.4, 8.2, 0.8, 1.5, 0.8, 'steel', { n: 8, open: 1 });
});
def('watchweed', (k) => { // it turns to you.  All of it, at once
  const r = form(k, 11), n = 3 + Math.floor(r() * 3), iris = pick(['#ffb04a', '#8ad0ff', '#b8e06a', '#ff6a5a'], r); k.prism(8, 0, 8, 3, 1.6, 1.2, MEAT, { n: 8 });
  for (let i = 0; i < n; i++) { const a = (i / n) * 6.28 + r(), d = i ? 2.6 + r() * 1.6 : 0, x = 8 + S(a) * d, z = 8 + C(a) * d, h = 6 + r() * 7 + (i ? 0 : 3), s = 1.7 + r() * 0.8; hose(k, [[8, 0.8, 8], [8 + (x - 8) * 0.8, h * 0.5, 8 + (z - 8) * 0.8], [x, h - s * 0.4, z]], 0.6, MEAT);
    k.prism(x, h - s * 0.5, z, 0.5, s * 0.52, s * 0.3, 'chitin', { n: 7 }); eye(k, x, h + s * 0.1, z - s * 0.3, s, iris, { bare: 1 }); for (const q of [-1, 0, 1]) k.rod([x + q * 0.4 * s, h + 0.5 * s, z], [x + q * 0.75 * s, h + 1.05 * s, z - 0.3 * s], 0.14, OLD, { ao: 0 }); }
});
def('tooth_lily', (k) => { // it opens for the smell of you
  const r = form(k, 13), n = 6, h = 3 + r() * 4, m = t('m_sinew', pick(['#8a2f3a', '#a8485a', '#6a2a4a', '#92502e'], r), { g: 0.35 }); k.prism(8, 0, 8, 1.4, 0.9, h, MEAT, { n: 7 }); for (let i = 0; i < 3; i++) blade(k, i * 120 + 40, 62, 3, 7, 0.4, green('#3d3a2c'), 0.6);
  k.prism(8, h - 0.2, 8, 0.9, 1.7, 1.1, m, { n: 8, open: 1 }); k.prism(8, h + 0.7, 8, 1.5, 1.5, 0.1, t('m_rough', '#1a0808'), { n: 8, nobase: 1 });
  for (let i = 0; i < n; i++) k.turned('y', i * 60, [8, 0, 8], () => k.alive('rockX', [8, h + 0.6, 6.8], () => k.turned('x', -52, [8, h + 0.6, 6.8], () => { leaf(k, 8, h + 0.5, 6.8, 3.2, 6.2, 0.5, m); for (let j = 0; j < 4; j++) for (const q of [-1, 1]) k.rod([8 + q * (1.2 - j * 0.22), h + 1.4 + j * 1.2, 7.1], [8 + q * (0.7 - j * 0.14), h + 1.7 + j * 1.2, 8.1], 0.26, OLD, { ao: 0 }); })));
  for (let i = 0; i < 5; i++) { const a = i * 1.257; k.rod([8 + S(a) * 0.8, h + 0.8, 8 + C(a) * 0.8], [8 + S(a) * 1.1, h + 2.4, 8 + C(a) * 1.1], 0.18, TIP, { ao: 0 }); }
});
def('vein_mat', (k) => { // the ground has a pulse here
  const r = form(k, 17), c = [8, 0.5, 8]; k.alive('beat', [8, 0, 8], () => { k.prism(8, 0, 8, 1.9, 1.1, 0.9, MEAT, { n: 8, ghost: 1 }); });
  const go = (x, z, w) => { const mx = 8 + (x - 8) * 0.5 + (r() - 0.5) * 3, mz = 8 + (z - 8) * 0.5 + (r() - 0.5) * 3; k.alive('beat', [mx, 0, mz], () => { k.rod([c[0], 0.4, c[2]], [mx, 0.5, mz], w, MEAT, { ao: 0 }); k.rod([mx, 0.5, mz], [x, 0.4, z], w * 0.9, MEAT, { ao: 0 }); }); const a = r() * 6.28; k.rod([mx, 0.3, mz], [mx + S(a) * 3, 0.2, mz + C(a) * 3], w * 0.45, t('m_sinew', '#5a2a2e'), { ao: 0 }); };
  if (k.L) go(0, 8, 1); if (k.R) go(16, 8, 1); if (k.F) go(8, 0, 1); if (k.B) go(8, 16, 1); const n = k.L + k.R + k.F + k.B; for (let i = n; i < 4; i++) { const a = r() * 6.28; go(8 + S(a) * 5.6, 8 + C(a) * 5.6, 0.6); }
});
def('hanging_gut', (k) => { // what the roof lets down
  const r = form(k, 19), x = 8 + (r() - 0.5) * 3, z = 8 + (r() - 0.5) * 3; k.alive('gulp', [x, 8, z], () => { for (let i = 0; i < 6; i++) k.prism(x + S(i * 1.3) * 0.5, i * 2.67, z + C(i * 1.3) * 0.5, 1.5, 1.5, 2.67, i % 2 ? MEAT : PALE, { n: 8, open: 1, nobase: 1, ghost: 1 }); });
  if (!k.U) k.prism(x, 14.6, z, 1.6, 3.4, 1.4, MEAT, { n: 9 }); if (!k.D) { k.prism(x, -1.2, z, 0.4, 1.6, 1.4, PALE, { n: 8 }); k.alive('bubble', [x, -1.4, z], () => k.box(x - 0.3, -2, z - 0.3, x + 0.3, -1.3, z + 0.3, lit('#ffa63c', 0.7), { ghost: 1 })); }
  if (r() < 0.6) { const a = r() * 6.28; k.alive('waveX', [x, 14, z], () => hose(k, [[x + S(a) * 1.4, 15, z + C(a) * 1.4], [x + S(a) * 3.6, 9, z + C(a) * 3.6], [x + S(a) * 3, 3, z + C(a) * 3]], 0.4, 'cable')); }
});
def('spore_stack', (k) => { // a chimney with nobody under it
  const r = form(k, 23), h = 20 + r() * 9; let y = 0, w = 5.2; for (let i = 0; i < 6; i++) { const q = h / 6, w1 = w * 0.84; k.prism(8, y, 8, w, w1, q, i % 2 ? 'chitin' : OLD, { n: 9, nobase: 1, open: 1 }); if (i % 2 === 0) k.prism(8, y + q - 0.5, 8, w1 + 0.5, w1 + 0.3, 0.6, 'sinew', { n: 9 }); y += q; w = w1; }
  k.prism(8, h - 0.2, 8, w, w + 1.2, 1, 'chitin', { n: 9, open: 1 }); k.prism(8, h + 0.3, 8, w, w, 0.1, lit('#ff7a2a', 0.8), { n: 9, nobase: 1 }); for (let i = 0; i < 4; i++) k.alive('bubble', [8 + (r() - 0.5) * 2, h + 0.6, 8 + (r() - 0.5) * 2], () => k.box(7.5, h + 0.4, 7.5, 8.5, h + 1.4, 8.5, t('m_rough', '#8a7a5a', { e: 0.2 }), { ghost: 1 }));
  for (let i = 0; i < 3; i++) { const a = i * 2.1 + r(); hose(k, [[8 + S(a) * 6.6, 0, 8 + C(a) * 6.6], [8 + S(a) * 5.6, 4, 8 + C(a) * 5.6], [8 + S(a) * 4, 7.4, 8 + C(a) * 4]], 1, MEAT); }
});

// ================================================================================================ dry country and deep woods
def('agave', (k) => { // a rosette of blades, each with a needle
  const r = form(k, 29), c = green(pick(['#7f9d86', '#8aa58c', '#6f8f72', '#94a878'], r)), n = 11; for (let i = 0; i < n; i++) { const a = i * 137.5, u = i / n; blade(k, a, 74 - u * 58, 2.5 - u * 0.7, 9.4 - u * 1.4, 0.7, c, 0.4); }
  if (k.v % 5 === 0) { k.prism(8, 2, 8, 0.6, 0.45, 26, green('#8a8a4a'), { n: 6 }); for (let i = 0; i < 6; i++) { const a = i * 2.4, y = 19 + i * 1.4; k.rod([8, y, 8], [8 + S(a) * 3.4, y + 1, 8 + C(a) * 3.4], 0.3, green('#8a8a4a')); k.prism(8 + S(a) * 3.4, y + 0.8, 8 + C(a) * 3.4, 0.9, 1.4, 0.9, enam('#d8b83a', 0.2), { n: 6 }); } }
});
def('barrel_cactus', (k) => {
  const r = form(k, 31), g = green(pick(['#5c8a4c', '#4f7d4a', '#6a8f4a'], r)), one = (x, z, s) => { for (const [y, a, b, h] of [[0, 3.2, 4.4, 2.4], [2.4, 4.4, 4.5, 2.6], [5, 4.5, 3.4, 2.4], [7.4, 3.4, 1, 1.2]]) k.prism(x, y * s, z, a * s, b * s, h * s, g, { n: 10, nobase: 1, open: y < 7 });
    for (let i = 0; i < 10; i++) { const a = i * 0.628; for (const y of [1.6, 3.6, 5.6, 7]) { const q = (y < 5 ? 4.6 : y < 6 ? 4.3 : 3.5) * s; k.rod([x + S(a) * q * 0.96, y * s, z + C(a) * q * 0.96], [x + S(a) * (q + 1.3 * s), (y + 0.4) * s, z + C(a) * (q + 1.3 * s)], 0.16, OLD, { ao: 0 }); } }
    if (r() < 0.65) { const c = enam(pick(['#e0507a', '#f0a03a', '#e8d04a', '#d8455a'], r), 0.2); for (let i = 0; i < 6; i++) { const a = i * 1.047; k.rod([x, 8.4 * s, z], [x + S(a) * 1.7 * s, 9.7 * s, z + C(a) * 1.7 * s], 0.7 * s, c, { ao: 0 }); } k.prism(x, 8.5 * s, z, 0.7 * s, 0.6 * s, 0.9 * s, enam('#f4d860', 0.1), { n: 6 }); } };
  one(8, 8, 1); if (k.v % 3 === 0) one(12.8, 11.6, 0.55); if (k.v % 4 === 1) one(3.6, 11.4, 0.45);
});
def('broadleaf', (k) => { // leaves one could sleep under
  const r = form(k, 37), n = 6 + Math.floor(r() * 3), g = pick(['#3f8a4a', '#4a9a52', '#357a44', '#5aa04a'], r); for (let i = 0; i < n; i++) { const a = (i / n) * 360 + r() * 25, h = 7 + r() * 11, o = 4 + r() * 4, s = S(a / 57.3), c = C(a / 57.3), x = 8 + s * o, z = 8 + c * o;
    k.alive(i % 2 ? 'waveX' : 'waveZ', [8, 0, 8], () => { k.rod([8, 0, 8], [8 + s * o * 0.45, h * 0.7, 8 + c * o * 0.45], 0.5, green('#4a6a34')); k.rod([8 + s * o * 0.45, h * 0.7, 8 + c * o * 0.45], [x, h, z], 0.42, green('#4a6a34')); k.turned('y', a, [x, h, z], () => k.turned('x', 24, [x, h, z], () => { const w = 3.6 + r() * 1.6; k.over(x - w, z - 1.4, x + w, z + w * 1.9, h, t('m_leafbig', g, { two: 1 }), [0, 0, 16, 16], { two: 1, ao: 0 }); k.rod([x, h + 0.12, z - 1], [x, h + 0.12, z + w * 1.7], 0.2, green('#8ab86a'), { ao: 0 }); })); }); }
});
def('toadstools', (k) => {
  const r = form(k, 41), kinds = [['#b8322a', '#f0e8d8', 1], ['#9a6a3a', '#d8c4a0', 0], ['#d8c8a0', '#efe6d0', 0], ['#7a4a8a', '#e0d0e4', 1], ['#c87a2a', '#f0dcb0', 1], ['#4a6a7a', '#c8d4d4', 0]], q = kinds[k.v % kinds.length], n = 3 + Math.floor(r() * 4);
  for (let i = 0; i < n; i++) { const a = i * 2.4 + r(), d = i ? 2.2 + r() * 3.2 : 0.4, x = 8 + S(a) * d, z = 8 + C(a) * d, s = (i ? 0.45 : 1) * (0.7 + r() * 0.5), h = 4.6 * s + r() * 2, w = 3.5 * s; k.prism(x, 0, z, 0.95 * s, 0.7 * s, h, enam(q[1], 0.1), { n: 7 }); k.prism(x, h * 0.62, z, 0.8 * s, 1.35 * s, 0.35, enam(q[1], 0.1), { n: 8, open: 1 });
    k.prism(x, h - 0.2, z, w, w * 0.96, 0.6 * s, enam(q[0], 0.35), { n: 10 }); k.prism(x, h - 0.2 + 0.6 * s, z, w * 0.96, w * 0.62, 1.2 * s, enam(q[0], 0.35), { n: 10, nobase: 1, open: 1 }); k.prism(x, h - 0.2 + 1.8 * s, z, w * 0.62, w * 0.16, 0.8 * s, enam(q[0], 0.35), { n: 10, nobase: 1 });
    if (q[2]) for (let j = 0; j < 6; j++) { const b = j * 1.05 + r(), e = w * (0.42 + (j % 2) * 0.32); k.box(x + S(b) * e - 0.4 * s, h + (j % 2 ? 0.7 : 1.5) * s, z + C(b) * e - 0.4 * s, x + S(b) * e + 0.4 * s, h + (j % 2 ? 1.35 : 2.0) * s, z + C(b) * e + 0.4 * s, enam('#f4efe2', 0.1), { ghost: 1 }); } }
});
def('thistle', (k) => {
  const r = form(k, 43), c = pick(['#a04ab0', '#8a4ac0', '#c04a90', '#6a6ac8'], r); for (let i = 0; i < 6; i++) blade(k, i * 60 + r() * 20, 66, 2.6, 7.4, 0.35, green('#6a8a5a'), 0.2);
  for (let i = 0; i < 3; i++) { const a = i * 2.1 + r(), h = 11 + r() * 6 - i * 2, x = 8 + S(a) * (i ? 3 : 0.4), z = 8 + C(a) * (i ? 3 : 0.4); k.alive('waveX', [8, 0, 8], () => { k.rod([8, 0.4, 8], [x, h, z], 0.45, green('#6a8a5a')); k.prism(x, h - 0.4, z, 0.7, 1.3, 1.5, green('#7a8a62'), { n: 8 }); for (let j = 0; j < 7; j++) { const b = j * 0.9; k.rod([x, h + 1, z], [x + S(b) * 1.3, h + 2.7, z + C(b) * 1.3], 0.42, enam(c, 0.1), { ao: 0 }); } }); }
});

// ================================================================================================ under water
def('kelp', (k) => {
  const r = form(k, 47), g = green(pick(['#6f7a2e', '#5f6f2c', '#7d8236'], r)), hi = k.U ? 16 : 13; for (const [x, z] of [[5.6, 7], [10.2, 9.4]]) k.alive('waveX', [x, k.D ? -16 : 0, z], () => { k.rod([x, k.D ? 0 : 0, z], [x + 0.5, hi * 0.5, z], 0.5, g); k.rod([x + 0.5, hi * 0.5, z], [x, hi, z], 0.5, g); for (let i = 0; i < 4; i++) { const y = 1 + i * 3.8 + r(), a = i * 2.4 + r(), L = 5 + r() * 2; if (y > hi) continue; const s = S(a), c = C(a); k.prism(x + s * 0.7, y, z + c * 0.7, 0.45, 0.45, 0.9, g, { n: 6 });
    k.quad([[x, y + 0.4, z], [x + s * L - c * 0.9, y + 2.6, z + c * L + s * 0.9], [x + s * (L + 1.8), y + 1.4, z + c * (L + 1.8)], [x + s * L + c * 0.9, y + 2.2, z + c * L - s * 0.9]], [[0, 0], [4, 8], [8, 16], [12, 8]], [0, 1, 0], [g[0], g[1], { two: 1 }], { two: 1, ao: 0 }); } });
  if (!k.D) k.prism(8, 0, 8, 3.4, 1.6, 0.9, t('m_rough', '#5a5236'), { n: 8 });
});
def('seagrass', (k) => { const r = form(k, 53), g = pick(['#3f8a5a', '#4a9464', '#5a9a50'], r); k.alive('waveZ', [8, 0, 8], () => { for (let i = 0; i < 12; i++) { const a = r() * 6.28, d = r() * 5.6, x = 8 + S(a) * d, z = 8 + C(a) * d, h = 6 + r() * 8, w = 0.5 + r() * 0.3, b = r() * 3.14, dx = S(b) * w, dz = C(b) * w; k.quad([[x - dx, 0, z - dz], [x + dx, 0, z + dz], [x + dx * 0.5 + 0.7, h, z + dz * 0.5], [x - dx * 0.5 + 0.7, h, z - dz * 0.5]], [[0, 16], [2, 16], [2, 0], [0, 0]], [C(b), 0.2, -S(b)], green(g, { two: 1 }), { two: 1, ao: 0 }); } }); });
const REEF = ['#e8607a', '#f0903a', '#b85ad0', '#f0d050', '#e8e4dc', '#4ab8c8', '#e0405a', '#8ad06a'];
def('branch_coral', (k) => {
  const r = form(k, 59), c = enam(REEF[k.v % 8], 0.15), tip = enam('#f6f0e4', 0.1); const grow = (p, a, up, L, w, n) => { const q = [p[0] + S(a) * L * (1 - up), p[1] + L * up, p[2] + C(a) * L * (1 - up)]; k.rod(p, q, w, n ? c : tip, { ao: 0.4 }); if (n) for (let i = 0; i < (n > 2 ? 3 : 2); i++) grow(q, a + (i - 0.7) * 1.5 + (r() - 0.5), 0.5 + r() * 0.35, L * (0.72 + r() * 0.14), w * 0.72, n - 1); };
  k.prism(8, 0, 8, 2.8, 1.6, 1, c, { n: 8 }); for (let i = 0; i < 3; i++) grow([8, 0.6, 8], i * 2.1 + r(), 0.7, 4.4, 1.3, 3);
});
def('fan_coral', (k) => { const r = form(k, 61), c = enam(REEF[(k.v + 3) % 8], 0.15); k.prism(8, 0, 8, 1.8, 1, 1, c, { n: 7 }); k.turned('y', r() * 60 - 30, [8, 0, 8], () => k.alive('waveZ', [8, 0, 8], () => { const n = 9; for (let i = 0; i < n; i++) { const a = -1.15 + i * 2.3 / (n - 1), L = 12.4 - Math.abs(a) * 2.4; k.rod([8, 0.8, 8], [8 + S(a) * L * 0.55, 0.8 + C(a) * L * 0.55, 8], 0.42, c, { ao: 0 }); k.rod([8 + S(a) * L * 0.55, 0.8 + C(a) * L * 0.55, 8], [8 + S(a) * L, 0.8 + C(a) * L, 8], 0.3, c, { ao: 0 }); } for (const q of [0.42, 0.62, 0.82]) for (let i = 0; i < n - 1; i++) { const a = -1.15 + i * 2.3 / (n - 1), b = -1.15 + (i + 1) * 2.3 / (n - 1), L = (12.4 - Math.abs(a) * 2.4) * q, M = (12.4 - Math.abs(b) * 2.4) * q; k.rod([8 + S(a) * L, 0.8 + C(a) * L, 8], [8 + S(b) * M, 0.8 + C(b) * M, 8], 0.24, c, { ao: 0 }); } })); });
def('brain_coral', (k) => { const c = t('m_rough', REEF[(k.v * 3 + 1) % 8]); for (const [y, a, b, h] of [[0, 5.4, 6.2, 2], [2, 6.2, 5.6, 2.2], [4.2, 5.6, 3.8, 1.8], [6, 3.8, 1, 1]]) k.prism(8, y, 8, a, b, h, c, { n: 11, nobase: 1, open: y < 6 }); for (let i = 0; i < 9; i++) { const a = i * 0.7; hose(k, [[8 + S(a) * 6.1, 1.4, 8 + C(a) * 6.1], [8 + S(a + 0.3) * 5.7, 4.2, 8 + C(a + 0.3) * 5.7], [8 + S(a) * 3.6, 6.2, 8 + C(a) * 3.6]], 0.5, t('m_rough', '#6a4a4a')); } });
def('sea_anemone', (k) => { const r = form(k, 67), c = REEF[(k.v * 5 + 2) % 8]; k.prism(8, 0, 8, 3.2, 2.4, 3, enam(c, 0.2), { n: 9 }); k.prism(8, 3, 8, 2.2, 2.6, 0.5, enam('#5a2a3a', 0.2), { n: 9 }); for (let i = 0; i < 16; i++) { const a = i * 0.79, d = 1 + (i % 3) * 0.7, L = 4.4 + r() * 2.4, x = 8 + S(a) * d, z = 8 + C(a) * d; k.alive(i % 2 ? 'waveX' : 'waveZ', [x, 3.2, z], () => { k.rod([x, 3.2, z], [x + S(a) * 1.4, 3.2 + L * 0.6, z + C(a) * 1.4], 0.62, enam(c, 0.25), { ao: 0 }); k.rod([x + S(a) * 1.4, 3.2 + L * 0.6, z + C(a) * 1.4], [x + S(a) * 2.6, 3.2 + L, z + C(a) * 2.6], 0.46, enam('#f4e8e0', 0.3), { ao: 0 }); }); } });
def('giant_clam', (k) => { const sh = t('m_bone', '#c8bda4', { g: 0.1 }); k.box(2, 0, 3, 14, 2.4, 13, sh); for (let i = 0; i < 5; i++) k.box(2.4 + i * 2.4, 2.4, 2.4, 4 + i * 2.4, 3.6, 4, sh, { ghost: 1 }); k.box(2.8, 2.4, 4, 13.2, 3.1, 12.4, t('m_membrane', '#3a6ad0', { e: 0.35, g: 0.5 }), { ghost: 1 }); k.alive('breathe', [8, 3.4, 7], () => k.prism(8, 3, 7.4, 1.1, 0.9, 1.3, enam('#f4f0ea', 1), { n: 9, ghost: 1 }));
  k.turned('x', -34, [8, 3, 12.6], () => k.alive('rockX', [8, 3, 12.6], () => { k.box(2, 3, 2.8, 14, 5.2, 13, sh, { ghost: 1 }); for (let i = 0; i < 5; i++) k.box(2.4 + i * 2.4, 2, 2.2, 4 + i * 2.4, 3.2, 3.4, sh, { ghost: 1 }); for (let i = 0; i < 5; i++) k.box(3 + i * 2.4, 5.2, 3.4, 3.8 + i * 2.4, 5.9, 12.4, sh, { ghost: 1 }); k.box(2.8, 2.6, 4, 13.2, 3, 12.2, t('m_membrane', '#7a4ac8', { e: 0.3, g: 0.5 }), { ghost: 1 }); })); });
def('sea_sponge', (k) => { const r = form(k, 71), c = t('m_rough', pick(['#d8b040', '#c86a3a', '#a86ab0', '#d0c090'], r)); for (let i = 0; i < 5; i++) { const a = i * 1.3 + r(), d = i ? 3 : 0, x = 8 + S(a) * d, z = 8 + C(a) * d, h = 5 + r() * 7; k.prism(x, 0, z, 1.3, 1.8, h, c, { n: 8, open: 1, nobase: 1 }); k.prism(x, h - 0.5, z, 1.4, 1.4, 0.1, t('m_rough', '#4a3418'), { n: 8, nobase: 1 }); } });
def('pond_weed', (k) => { const r = form(k, 73), g = green(pick(['#4f7a3a', '#5a8444', '#3f6a3a'], r)); for (let i = 0; i < 4; i++) { const a = i * 1.6 + r(), x = 8 + S(a) * 3.4, z = 8 + C(a) * 3.4, h = k.U ? 16 : 8 + r() * 7; k.alive('waveX', [x, 0, z], () => { k.rod([x, 0, z], [x, h, z], 0.3, g, { ao: 0 }); for (let y = 1.4; y < h; y += 2.1) for (let j = 0; j < 4; j++) { const b = j * 1.57 + y; k.rod([x, y, z], [x + S(b) * 1.8, y + 0.8, z + C(b) * 1.8], 0.34, g, { ao: 0 }); } }); } });

// ================================================================================================ the shore, and the dark
def('starfish', (k) => { const r = form(k, 79), c = enam(pick(['#d8683a', '#c83a4a', '#d8a84a', '#8a5ab0'], r), 0.1); k.prism(8, 0, 8, 1.7, 1, 0.9, c, { n: 10 }); for (let i = 0; i < 5; i++) { const a = i * 1.257 + r() * 0.2; k.rod([8, 0.4, 8], [8 + S(a) * 2.8, 0.45, 8 + C(a) * 2.8], 1.3, c); k.rod([8 + S(a) * 2.8, 0.45, 8 + C(a) * 2.8], [8 + S(a) * 5, 0.3, 8 + C(a) * 5], 0.75, c); for (let j = 1; j < 5; j++) k.box(8 + S(a) * j - 0.15, 0.95 - j * 0.05, 8 + C(a) * j - 0.15, 8 + S(a) * j + 0.15, 1.2 - j * 0.05, 8 + C(a) * j + 0.15, enam('#f4e8d0', 0.1), { ghost: 1 }); } });
def('beach_shells', (k) => { const r = form(k, 83); for (let i = 0; i < 6; i++) { const x = 2.6 + r() * 10.8, z = 2.6 + r() * 10.8, s = 0.6 + r() * 0.8, c = enam(pick(['#e8dcc8', '#d8b8a0', '#c8a8b0', '#efe8dc', '#b89a80'], r), 0.35); if (i % 3 === 0) { let w = 1.3 * s; for (let j = 0; j < 4; j++) { k.roll('x', x + j * 0.9 * s, x + (j + 1) * 0.9 * s, w * 0.9, z, w, c, { n: 7, r1: w * 0.72 }); w *= 0.72; } } else k.turned('y', r() * 360, [x, 0, z], () => { for (let j = -2; j < 3; j++) k.rod([x, 0.25, z], [x + j * 0.62 * s, 0.42, z + (2.1 - Math.abs(j) * 0.3) * s], 0.62 * s, c, { ao: 0 }); }); } });
def('crystal_cluster', (k) => { const r = form(k, 89), c = pick(['#7ad0ff', '#c08aff', '#8affc0', '#ffb0e0', '#ffd88a', '#a0b8ff'], r); k.prism(8, 0, 8, 5.2, 3.6, 1.1, t('m_rough', '#55565c'), { n: 9 }); for (let i = 0; i < 8; i++) { const a = i * 0.9 + r(), tl = i ? 14 + r() * 32 : 3, h = (i ? 5 : 11) + r() * 5, w = (i ? 0.9 : 1.5) + r() * 0.5; k.turned('y', a * 57.3, [8, 0, 8], () => k.turned('x', -tl, [8, 0.4, 8], () => { k.prism(8, 0.2, 8, w, w * 0.94, h * 0.72, t('m_glass', c, { e: 0.5, g: 1 }), { n: 6, open: 1, nobase: 1 }); k.prism(8, 0.2 + h * 0.72, 8, w * 0.94, 0.02, h * 0.28, t('m_glass', c, { e: 0.75, g: 1 }), { n: 6, nobase: 1 }); })); } });
export { leaf, blade };

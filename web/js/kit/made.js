// What the great works of a metropolis make of people, besides bars and cubes (sentient/androids/plant/stations2.py WARES;  what each of them does:
// sentient/sim/made.py).  None of them is a picture of somebody.  Whoever it was is still in there, and does the one thing that was left them.
import { def, shade, rngOf } from './model.js';
import { OWN, enam, lit, clear, pick, hand } from './stuff.js';
import { eye, face } from './lines.js';

const t = (tex, col, o) => [tex, col, o || {}], S = Math.sin, C = Math.cos;
const SHELL = ['#e6d2c2', '#d8c0a8', '#c49a78', '#9a6a4c', '#6a4634', '#e8e0d4', '#b8c4cc', '#8a8f96'], MEAT = t('m_sinew', '#7a2f2a', { g: 0.5 }), WIRE = [enam('#b03030', 0.3), enam('#3050a0', 0.3), enam('#d0a830', 0.3)], GLAZE = t('m_glaze', '#0f0e12', { g: 1 });
const hose = (k, P, w, m = 'cable') => { for (let i = 1; i < P.length; i++) k.rod(P[i - 1], P[i], w, m); };
const vert = (k, x, y, z, s, m = 'bone') => { k.prism(x, y, z, 1.5 * s, 1.3 * s, 1.5 * s, m, { n: 7 }); for (const a of [-1, 1]) k.rod([x + a * s, y + 0.8 * s, z], [x + a * 2.7 * s, y + 1.1 * s, z + 0.5 * s], 0.5 * s, m, { ao: 0 }); k.rod([x, y + 0.8 * s, z + s], [x, y + 0.4 * s, z + 2.6 * s], 0.5 * s, m, { ao: 0 }); };

// ---- seven voices in seven pipes, over one pair of bellows.  They come in when the hour does
def('throat_organ', (k) => {
  const r = rngOf(91 + k.v * 17); k.box(1.2, 0, 3.4, 14.8, 8.6, 15, 'chitin'); k.box(0.8, 8.4, 3, 15.2, 9.6, 15.4, 'bone'); for (const x of [1.4, 13.4]) k.box(x, 0, 2.6, x + 1.2, 8.4, 3.8, 'bone');
  // the bellows, in and out
  k.alive('breathe', [8, 4.4, 4.2], () => { for (let i = 0; i < 5; i++) k.box(3.2 + (i % 2) * 0.5, 1.6 + i * 1.2, 2.5 - (i % 2) * 0.5, 12.8 - (i % 2) * 0.5, 2.6 + i * 1.2, 4, i % 2 ? MEAT : t('m_leather', '#5a2f24', { g: 0.3 }), { ghost: 1 }); });
  // each its own pipe, its own throat, its own mouth at the top of it
  const n = 7; for (let i = 0; i < n; i++) {
    const x = 2.3 + i * 1.9, h = 12.5 + 9.5 * S(((i + 0.8) / (n + 0.6)) * Math.PI) + (i % 2) * 1.6, w = 0.74 + (1 - i / n) * 0.18, z = 10.6 + (i % 2) * 1.8, c = pick(SHELL, r); k.prism(x, 9.6, z, w * 0.72, w, h - 9.6, i % 3 === 1 ? 'copper' : 'brass', { n: 8 }); k.alive('gulp', [x, 9.6 + (h - 9.6) * 0.45, z - w], () => { for (let q = 0; q < 4; q++) k.prism(x, 10 + (h - 10.4) * (q / 4), z - w * 0.86, 0.34, 0.34, (h - 10.4) / 4, MEAT, { n: 5, open: 1, nobase: 1, ghost: 1 }); });
    k.box(x - 0.95, h, z - 1.1, x + 0.95, h + 1.7, z + 0.7, enam(c, 0.6), { ghost: 1 }); k.alive('jaw', [x, h, z - 0.3], () => { k.box(x - 0.85, h - 1.0, z - 1.2, x + 0.85, h - 0.1, z + 0.4, enam(shade(c, 0.94), 0.6), { ghost: 1 }); for (let q = 0; q < 4; q++) k.box(x - 0.66 + q * 0.36, h - 0.16, z - 1.24, x - 0.4 + q * 0.36, h + 0.12, z - 1.02, 'bone', { ghost: 1 }); }); k.front(x - 0.62, h - 0.02, x + 0.62, h + 0.42, z - 1.12, t('m_rough', '#160605')); k.box(x - 0.66, h + 0.4, z - 1.2, x + 0.66, h + 0.62, z - 1.05, 'bone', { ghost: 1 });
    k.over(x - 0.7, z - 0.8, x + 0.7, z + 0.4, h + 1.72, t('m_rough', '#2a100c')); hose(k, [[x, h + 1.7, z], [x + (8 - x) * 0.3, h + 3.4, 13.6], [8 + (x - 8) * 0.4, 24, 14.8]], 0.26, WIRE[i % 3]);
  }
  // keys: seven, and worn at two of them;  a dial that says which hour is next;  the back it all leans on
  for (let i = 0; i < 7; i++) k.box(3 + i * 1.46, 7.2, 1.6, 4.3 + i * 1.46, 7.9 - (i === 2 || i === 5 ? 0.2 : 0), 3.6, 'bone', { ghost: 1 }); k.box(2.6, 6.4, 1.8, 13.4, 7.2, 3.6, 'chitin'); for (let i = 0; i < 9; i++) vert(k, 8, 9.8 + i * 2.05, 14.4, 0.62); k.front(6.6, 0.8, 9.4, 3.2, 3.3, t('d_dial', OWN));
});

// ---- eight of them in one jar, round a table that is not there.  They know where everybody is.  They do not agree about anything else
def('quorum', (k) => {
  const r = rngOf(33 + k.v * 7); k.prism(8, 0, 8, 6, 5, 2.4, 'cast', { n: 8 }); k.prism(8, 2.4, 8, 5.2, 5.2, 1, 'brass', { n: 12 }); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; k.rod([8 + S(a) * 4.8, 3, 8 + C(a) * 4.8], [8 + S(a) * 6.4, 0.5, 8 + C(a) * 6.4], 0.6, 'bone'); }
  for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283 + 0.2, y = 5 + (i % 2) * 5.4, x = 8 + S(a) * 2.7, z = 8 + C(a) * 2.7, c = ['#c88a84', '#b87a78', '#d09a8a', '#a86a70'][i % 4];
    k.alive('drift', [x, y, z], () => { k.prism(x, y, z, 1.05, 1.55, 1.1, t('m_sinew', c, { g: 0.7 }), { n: 7, ghost: 1 }); k.prism(x, y + 1.1, z, 1.55, 0.8, 1.2, t('m_sinew', shade(c, 1.1), { g: 0.7 }), { n: 7, nobase: 1, ghost: 1 }); for (let q = 0; q < 3; q++) k.rod([x + S(q * 2) * 0.4, y, z + C(q * 2) * 0.4], [x + S(q * 2 + i) * 0.9, y - 2.4, z + C(q * 2 + i) * 0.9], 0.14, WIRE[q], { ao: 0 }); k.alive('flicker', [x, y + 1.2, z], () => k.box(x - 0.35, y + 0.8, z - 0.35, x + 0.35, y + 1.5, z + 0.35, lit(['#ffb04a', '#8ad0ff', '#b8ffb0', '#ff8a6a'][i % 4], 1), { ghost: 1 })); }); }
  k.rod([8, 3.2, 8], [8, 17.4, 8], 0.5, 'copper'); for (let i = 0; i < 4; i++) k.prism(8, 4.6 + i * 3.2, 8, 0.9, 0.9, 0.5, 'brass', { n: 6, ghost: 1 }); k.prism(8, 3.4, 8, 4.7, 4.7, 14, clear('#a8d8c8'), { n: 12, open: 1, nobase: 1, ghost: 1 }); k.prism(8, 3.5, 8, 4.4, 4.4, 11.6, t('m_liquid', '#3a6a58', { g: 0.9, blend: 1 }), { n: 12, nobase: 1, ghost: 1 });
  k.prism(8, 17.4, 8, 5.2, 4.4, 1, 'brass', { n: 12 }); k.prism(8, 18.4, 8, 4.2, 1.4, 1.8, 'cast', { n: 8 }); k.alive('sweepY', [8, 20.2, 8], () => { k.prism(8, 20.2, 8, 0.8, 0.8, 1, 'steel', { n: 6 }); k.box(7.3, 20.6, 4.6, 8.7, 21.8, 8.4, 'brass'); eye(k, 8, 21.2, 4.5, 1.2, pick(['#8ad0ff', '#ffb04a', '#b8ffb0'], r), { bare: 1 }); });
  // eight little trumpets, one each, to say it through
  for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283 + 0.2; k.rod([8 + S(a) * 4.8, 17.8, 8 + C(a) * 4.8], [8 + S(a) * 6, 16.8, 8 + C(a) * 6], 0.36, 'copper'); k.rod([8 + S(a) * 6, 16.8, 8 + C(a) * 6], [8 + S(a) * 7, 16.9, 8 + C(a) * 7], 0.95, 'copper'); }
});

// ---- a fence that has hands.  It knows who hung it.  Everybody else it asks to stay
def('grasp_rail', (k) => {
  const r = rngOf(51 + k.conn * 13 + k.v), z = 8; k.roll('x', 0, 16, 3.2, z, 0.7, 'steel', { n: 6 }); k.roll('x', 0, 16, 8.4, z, 0.55, 'cast', { n: 6 }); if (!k.L) { k.prism(0.9, 0, z, 0.9, 0.7, 15, 'bone', { n: 6 }); k.prism(0.9, 15, z, 1.1, 0.1, 1.6, 'bone', { n: 6 }); } if (!k.R) { k.prism(15.1, 0, z, 0.9, 0.7, 15, 'bone', { n: 6 }); k.prism(15.1, 15, z, 1.1, 0.1, 1.6, 'bone', { n: 6 }); }
  for (let i = 0; i < 4; i++) { const x = 2.3 + i * 3.8, h = 10 + r() * 2.2, c = pick(SHELL, r), m = enam(c, 0.6), sd = i % 2 ? 1 : -1; k.box(x - 1.2, 1.4, z - 1, x + 1.2, 4.6, z + 1, 'cast'); k.rod([x, 4.6, z], [x + 0.2, h - 2.2, z + sd * 0.4], 1.05, m); k.prism(x, 4.4, z, 1.2, 1.1, 0.6, 'copper', { n: 6, ghost: 1 }); hose(k, [[x + 1, 3, z + 1], [x + 1.1, 6, z + 1.1], [x + 0.5, h - 2.4, z + 0.8]], 0.2, WIRE[i % 3]);
    // the hand: it leans out to whoever comes near, and opens
    k.alive('reachUp', [x, h - 2.2, z], () => { const y = h - 2.2, X = x + 0.2, Z = z + sd * 0.4; k.prism(X, y, Z, 0.7, 0.75, 0.6, 'copper', { n: 6, ghost: 1 }); k.box(X - 1.05, y + 0.6, Z - 0.42, X + 1.05, y + 2.5, Z + 0.42, m); for (let q = 0; q < 4; q++) { const fx = X - 0.8 + q * 0.53, l = [1.5, 1.95, 1.85, 1.35][q]; k.rod([fx, y + 2.5, Z], [fx + (q - 1.5) * 0.12, y + 2.5 + l * 0.55, Z - 0.35], 0.4, m, { ao: 0 }); k.rod([fx + (q - 1.5) * 0.12, y + 2.5 + l * 0.55, Z - 0.35], [fx + (q - 1.5) * 0.16, y + 2.5 + l, Z - 1.0], 0.34, m, { ao: 0 }); } k.rod([X + sd * 1.0, y + 1.1, Z], [X + sd * 1.7, y + 2.2, Z - 0.7], 0.44, m, { ao: 0 }); });
  }
});

// ---- a rope of what used to move somebody's fingers.  It still does what it was for: whoever takes hold of it is pulled
def('sinew_hoist', (k) => {
  const y0 = k.D ? 0 : 3.4, y1 = k.U ? 16 : 13.6; for (let i = 0; i < 3; i++) { const P = []; for (let q = 0; q <= 6; q++) { const y = y0 + (y1 - y0) * q / 6, a = i * 2.094 + (y / 16) * 6.283; P.push([8 + S(a) * 0.62, y, 8 + C(a) * 0.62]); } hose(k, P, 0.62, i === 1 ? t('m_sinew', '#a85a4c', { g: 0.6 }) : i ? t('m_sinew', '#c8a08a', { g: 0.5 }) : MEAT); }
  k.alive('gulp', [8, 8, 8], () => { for (let i = 0; i < 4; i++) k.prism(8, y0 + (y1 - y0) * (0.1 + i * 0.22), 8, 0.9, 0.9, 1.1, t('m_sinew', '#8a3a30', { g: 0.6 }), { n: 6, open: 1, nobase: 1, ghost: 1 }); });
  // (what holds it to the ceiling: a hand and its wrist, and it has not let go yet)
  if (!k.U) { k.box(6.2, 14.4, 6.2, 9.8, 16, 9.8, 'cast'); k.prism(8, 12.6, 8, 1.5, 1.2, 1.9, enam('#c8a890', 0.6), { n: 7 }); for (let i = 0; i < 4; i++) { const a = i * 1.4; k.rod([8 + S(a) * 1.2, 13.4, 8 + C(a) * 1.2], [8 + S(a) * 1.0, 11.4, 8 + C(a) * 1.0], 0.44, enam('#c8a890', 0.6), { ao: 0 }); } }
  if (!k.D) { k.alive('reachDown', [8, 3.4, 8], () => { k.prism(8, 2.2, 8, 0.8, 0.9, 1.4, 'copper', { n: 6 }); for (let i = 0; i < 5; i++) { const a = i * 1.257; k.rod([8 + S(a) * 0.5, 2.4, 8 + C(a) * 0.5], [8 + S(a) * 1.4, 0.7, 8 + C(a) * 1.4], 0.3, i % 2 ? MEAT : 'bone', { ao: 0 }); } }); }
});

// ---- two pairs of legs on one shaft, that were told once to walk, and have not been told anything since.  What they walk into is a coil
function legs(k, on) {
  k.box(1.6, 0, 1.4, 14.4, 1.6, 14.6, 'cast'); for (const x of [1.4, 13.2]) { k.box(x, 1.6, 5.4, x + 1.4, 18.6, 10.6, 'bone'); k.roll('x', x - 0.2, x + 1.6, 18, 8, 2.4, 'chitin', { n: 10 }); } k.box(3, 1.6, 2, 13, 3, 14, 'metal'); for (let i = 0; i < 7; i++) k.roll('x', 3.2, 12.8, 3, 2.8 + i * 1.7, 0.6, 'steel', { n: 6 });
  k.move('spinX', [8, 18, 8], () => k.roll('x', 2.8, 13.2, 18, 8, 0.9, 'steel', { n: 8 })); const r = rngOf(67 + k.v);
  for (let i = 0; i < 4; i++) { const x = 4.2 + i * 2.5, ph = i % 2 ? 1 : -1, c = pick(SHELL, r), m = enam(c, 0.6); k.move(i % 2 ? 'armX' : 'rockX', [x, 18, 8], () => { k.prism(x, 16.6, 8, 1.1, 1.2, 1.8, 'copper', { n: 7, ghost: 1 }); k.rod([x, 17, 8], [x, 11, 8 - ph * 2.6], 1.5, m); k.prism(x, 10, 8 - ph * 2.6, 0.9, 0.9, 1.6, 'steel', { n: 6 }); k.rod([x, 10.6, 8 - ph * 2.6], [x, 5, 8 + ph * 0.4], 1.15, enam(shade(c, 0.9), 0.6)); k.box(x - 0.75, 3.7, 8 + ph * 0.4 - 2.6, x + 0.75, 5, 8 + ph * 0.4 + 1, m); }); }
  // the coil over them, and what comes off it
  k.box(2.6, 20.6, 3.6, 13.4, 22, 12.4, 'chitin'); k.prism(8, 22, 8, 3.4, 3.4, 5.2, 'copper', { n: 10 }); for (let i = 0; i < 6; i++) k.prism(8, 22.4 + i * 0.8, 8, 3.55, 3.55, 0.34, i % 2 ? WIRE[0] : 'copper', { n: 10, nobase: 1, ghost: 1 }); k.prism(8, 27.2, 8, 2.2, 1, 1.6, 'bone', { n: 8 }); for (const [x, z, m] of [[4, 5, WIRE[1]], [12, 5, WIRE[0]], [11.6, 11, 'cable']]) hose(k, [[x, 20.8, z], [x * 1.08 - 0.6, 14, z], [x, 2, z + (z < 8 ? -2 : 2)]], 0.5, m); k.front(6.4, 20.8, 9.6, 21.8, 3.56, on ? lit('#8affc0', 1) : t('m_rough', '#1a2a22'), [0, 0, 6, 2]); if (on) k.alive('flicker', [8, 29, 8], () => k.box(7.6, 28.6, 7.6, 8.4, 30, 8.4, lit('#a8e0ff', 1), { ghost: 1 }));
}
def('gait_engine', (k) => legs(k, true)); def('gait_engine_off', (k) => legs(k, false));

// ---- somebody, rolled, and glazed, and hung.  It is very black, and very bright, and the eyes were left alone
def('relief', (k) => {
  const r = rngOf(19 + k.v * 23), g = [GLAZE, t('m_glaze', '#1a0f0e', { g: 1 }), t('m_glaze', '#0c1416', { g: 1 }), t('m_glaze', '#e8e4da', { g: 1 })][k.v % 4], up = (k.v >> 2) % 3; k.box(0.8, 0.4, 15, 15.2, 15.8, 16, 'cast'); k.box(1.4, 1, 14.4, 14.6, 15.2, 15.1, g); for (const [x, y] of [[1.6, 1.2], [13.8, 1.2], [1.6, 14.4], [13.8, 14.4]]) k.prism(x + 0.3, y, 14.3, 0.35, 0.35, 0.5, 'brass', { n: 5 });
  // the chest, the arms, as they were laid
  k.box(5.2, 1, 13.7, 10.8, 7.8, 14.5, g); for (let i = 0; i < 4; i++) k.box(5.6 + i * 0.1, 3 + i * 1.1, 13.45, 10.4 - i * 0.1, 3.4 + i * 1.1, 13.8, g, { ghost: 1 }); for (const s of [-1, 1]) { const P = up === 0 ? [[8 + s * 2.8, 7, 14], [8 + s * 5.2, 9, 14], [8 + s * 4.6, 12.6, 14]] : up === 1 ? [[8 + s * 2.8, 7, 14], [8 + s * 4.6, 4, 14], [8 + s * 1.4, 3.6, 13.4]] : [[8 + s * 2.8, 7, 14], [8 + s * 5.4, 5, 14], [8 + s * (s > 0 ? 5 : 3.4), s > 0 ? 10.8 : 1.8, 14]]; k.rod(P[0], P[1], 1.35, g); k.rod(P[1], P[2], 1.1, g); const [x, y, z] = P[2], d = y > P[1][1] ? 1 : -1; k.box(x - 0.7, Math.min(y, y + d * 1.3), z - 0.35, x + 0.7, Math.max(y, y + d * 1.3), z + 0.35, g); for (let q = 0; q < 4; q++) k.rod([x - 0.55 + q * 0.37, y + d * 1.3, z], [x - 0.75 + q * 0.5, y + d * (2.2 + (q % 2) * 0.3), z + 0.1], 0.28, g, { ao: 0 }); }
  // the face, pressed forward out of it
  k.turned('z', (r() - 0.5) * 24, [8, 10.6, 14], () => { face(k, 8, 10.6, 13.2, 1.1, g, { eyes: 0, gape: k.v % 3 === 1 }); for (const s of [-1, 1]) eye(k, 8 + s * 0.98, 11.3, 13.1, 0.78, pick(['#ffb04a', '#8ad0ff', '#b8e06a', '#e8e4d8'], r)); });
  k.alive('blink', [8, 11.6, 13], () => k.box(6.2, 11.66, 12.86, 9.8, 11.9, 13.1, g, { ghost: 1 })); k.front(6.4, 0.5, 9.6, 1, 14.98, t('d_label', OWN), [0, 0, 16, 5]); void hand;
});

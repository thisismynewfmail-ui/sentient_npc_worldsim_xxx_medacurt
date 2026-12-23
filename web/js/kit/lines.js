// The lines: what a works does to androids - the belts and hooks they come down, what opens them, what is left over - and to
// whatever else is made by the hundred (docs/kit.md; the kinds are in sentient/world/kit.py).  Some of it knows you are there:
// eyes find you, hands lean toward you (anim.js watch, reachDown, reachUp).
import { def, rngOf } from './model.js';
import { OWN, enam, lit, clear, liq, arm, bottle, hand } from './stuff.js';
import { hose, body, load } from './works.js';

const t = (tex, col, o) => [tex, col, o || {}];
const RED = enam('#b03030', 0.3), BLUE = enam('#3050a0', 0.3), YEL = enam('#d0a830', 0.3);
export const SHELLS = ['#d8d4c8', '#c8b098', '#8a8f96', '#e6d2c2', '#9a948a', '#b8c0c4'];
const pick = (a, r) => a[Math.floor(r() * a.length) % a.length];
const shellOf = (k) => ({ meridian: '#e8eaec', neo: '#e6d8d4', ashen: '#a08a70', works: '#b8ac94', elder: '#d8dccc', iron: '#c2b49c' }[k.s] || '#d4cdbf');
const RUBBER = t('m_rough', '#1d1c1e'), DARK = t('m_rough', '#0c0b0c');

// ------------------------------------------------------------------------------------------------ parts of them
// an eye in its socket at (x, y), its front at z: it finds whoever is looking
export function eye(k, x, y, z, s, iris = '#ffb04a', o = {}) {
  if (!o.bare) k.front(x - 0.62 * s, y - 0.45 * s, x + 0.62 * s, y + 0.45 * s, z - 0.02, DARK);
  k.alive('watch', [x, y, z + 0.42 * s], () => {
    k.box(x - 0.4 * s, y - 0.4 * s, z - 0.1 * s, x + 0.4 * s, y + 0.4 * s, z + 0.6 * s, enam('#efe9dc', 0.8), { ghost: 1 });
    k.front(x - 0.24 * s, y - 0.24 * s, x + 0.24 * s, y + 0.24 * s, z - 0.12 * s, lit(iris, o.e ?? 0.85));
    k.front(x - 0.1 * s, y - 0.1 * s, x + 0.1 * s, y + 0.1 * s, z - 0.14 * s, 'black');
  });
}
// a face on its own, its front at z: brow, nose, mouth, two eyes - or the holes for them
export function face(k, cx, cy, z, s, c, o = {}) {
  const m = Array.isArray(c) ? c : enam(c, 0.6);
  k.box(cx - 1.8 * s, cy - 1.7 * s, z, cx + 1.8 * s, cy + 2.3 * s, z + 1.1 * s, m, { ghost: 1 });
  k.box(cx - 1.25 * s, cy - 2.6 * s, z + 0.1 * s, cx + 1.25 * s, cy - 1.7 * s, z + 1 * s, m, { ghost: 1 });
  k.box(cx - 0.28 * s, cy - 0.5 * s, z - 0.4 * s, cx + 0.28 * s, cy + 0.5 * s, z, m, { ghost: 1 });
  k.box(cx - 1.5 * s, cy + 1.3 * s, z - 0.16 * s, cx + 1.5 * s, cy + 1.6 * s, z, m, { ghost: 1 });
  if (o.smile) for (const [a, b] of [[-1, 0.25], [-0.5, 0], [0, -0.05], [0.5, 0], [1, 0.25]]) k.front(cx + (a - 0.28) * s * 0.9, cy + (b - 1.35) * s, cx + (a + 0.28) * s * 0.9, cy + (b - 1.1) * s, z - 0.03, RED);
  else k.front(cx - 0.85 * s, cy - 1.4 * s, cx + 0.85 * s, cy - (o.gape ? 0.8 : 1.15) * s, z - 0.03, DARK);
  for (const q of [-1, 1]) {
    if (o.eyes === 0) k.front(cx + q * 0.85 * s - 0.55 * s, cy + 0.35 * s, cx + q * 0.85 * s + 0.55 * s, cy + 1.15 * s, z - 0.03, DARK);
    else if (o.eyes === 1 && q < 0) k.front(cx + q * 0.85 * s - 0.55 * s, cy + 0.35 * s, cx + q * 0.85 * s + 0.55 * s, cy + 1.15 * s, z - 0.03, DARK);
    else eye(k, cx + q * 0.85 * s, cy + 0.75 * s, z, s, o.iris);
  }
}
// a head, upright on its neck, facing north: its chin at y
export function head(k, x, y, z, s, c, o = {}) {
  const m = enam(c, 0.6);
  k.prism(x, y - 1.2 * s, z + 0.2 * s, 0.8 * s, 0.8 * s, 1.4 * s, 'steel', { n: 6 });
  k.box(x - 1.9 * s, y + 0.9 * s, z - 1.2 * s, x + 1.9 * s, y + 4.9 * s, z + 2 * s, m);
  if (o.lid) { k.box(x - 1.5 * s, y + 4.9 * s, z - 0.8 * s, x + 1.5 * s, y + 5.1 * s, z + 1.6 * s, 'black'); k.over(x - 1.3 * s, z - 0.6 * s, x + 1.3 * s, z + 1.4 * s, y + 5.14 * s, t('d_circuit', OWN)); }
  face(k, x, y + 2.6 * s, z - 1.5 * s, s, c, o);
  for (const q of [-1, 1]) k.roll('x', x + (q < 0 ? -2.2 : 1.9) * s, x + (q < 0 ? -1.9 : 2.2) * s, y + 2.9 * s, z + 0.4 * s, 0.7 * s, 'steel', { n: 6 });
}
// the upper half of one, upright, facing north, cut off at the waist (y).  o.open: its breastplate off; o.arms: 'down', 'out'
export function bust(k, x, y, z, s, c, o = {}) {
  const m = enam(c, 0.6), S = (v) => v * s;
  k.box(x - S(1.7), y, z - S(1), x + S(1.7), y + S(1.3), z + S(1), m);
  k.prism(x, y + S(1.3), z, S(0.9), S(0.9), S(1), 'steel', { n: 6 });
  for (const q of [-1, 1]) k.rod([x + q * S(1.3), y + S(1.2), z], [x + q * S(1.6), y + S(2.5), z], S(0.35), 'steel');
  if (o.open) {
    k.box(x - S(2.8), y + S(2.3), z + S(0.4), x + S(2.8), y + S(7), z + S(1.4), m);
    k.front(x - S(2.4), y + S(2.5), x + S(2.4), y + S(6.8), z + S(0.35), t('d_circuit', OWN), [0, 0, 16, 16]);
    for (const q of [-1, 1]) { k.box(q < 0 ? x - S(2.8) : x + S(2.3), y + S(2.3), z - S(1.2), q < 0 ? x - S(2.3) : x + S(2.8), y + S(7), z + S(0.4), m); for (let i = 0; i < 3; i++) k.rod([x + q * S(2.4), y + S(3.2 + i * 1.2), z - S(1)], [x + q * S(1), y + S(2.9 + i * 1.2), z - S(1.1)], S(0.4), 'steel'); }
    k.alive('beat', [x, y + S(4.6), z], () => { k.prism(x, y + S(3.8), z - S(0.2), S(0.8), S(1), S(1.6), lit(o.core || '#ff5a3a', 0.75), { n: 6 }); });
    hose(k, [[x + S(0.6), y + S(5.2), z], [x + S(1.5), y + S(6), z - S(0.4)], [x + S(0.9), y + S(6.9), z]], S(0.35), RED);
    hose(k, [[x - S(0.5), y + S(4), z], [x - S(1.4), y + S(3), z - S(0.5)], [x - S(0.9), y + S(1), z - S(0.6)]], S(0.35), BLUE);
    hose(k, [[x + S(0.2), y + S(3.9), z], [x + S(0.9), y + S(2.8), z - S(0.8)], [x + S(1.6), y + S(1.6), z - S(1.3)]], S(0.25), YEL);
  } else {
    k.box(x - S(2.8), y + S(2.3), z - S(1.4), x + S(2.8), y + S(7), z + S(1.4), m);
    // the seams of its breastplate: a panel that comes off, and four screws
    for (const [a, b, c1, d] of [[-2, 3, 2, 3.12], [-2, 6.3, 2, 6.42], [-2, 3, -1.88, 6.42], [1.88, 3, 2, 6.42]]) k.front(x + S(a), y + S(b), x + S(c1), y + S(d), z - S(1.43), 'black');
    for (const [a, b] of [[-1.6, 3.4], [1.6, 3.4], [-1.6, 5.9], [1.6, 5.9]]) k.front(x + S(a) - S(0.14), y + S(b) - S(0.14), x + S(a) + S(0.14), y + S(b) + S(0.14), z - S(1.45), 'steel', [0, 0, 1, 1]);
    k.front(x + S(0.2), y + S(5.1), x + S(1.1), y + S(5.5), z - S(1.45), lit(o.lamp || '#7af0a0', 0.8));
  }
  for (const q of [-1, 1]) {
    k.roll('x', q < 0 ? x - S(3.5) : x + S(2.7), q < 0 ? x - S(2.7) : x + S(3.5), y + S(6.2), z, S(0.8), 'steel', { n: 7 });
    const sx = x + q * S(3.5);
    if (o.arms === 'down') { k.box(sx - S(0.7), y + S(3), z - S(0.7), sx + S(0.7), y + S(5.9), z + S(0.7), m); k.box(sx - S(0.45), y + S(2.3), z - S(0.45), sx + S(0.45), y + S(3), z + S(0.45), 'steel'); k.box(sx - S(0.6), y - S(0.6), z - S(0.6), sx + S(0.6), y + S(2.3), z + S(0.6), m); for (let i = 0; i < 3; i++) k.box(sx - S(0.5) + i * S(0.38), y - S(1.6), z - S(0.2), sx - S(0.24) + i * S(0.38), y - S(0.6), z + S(0.1), m, { ghost: 1 }); }
    else if (o.arms === 'stub') { hose(k, [[sx, y + S(6), z], [sx + q * S(0.7), y + S(5), z - S(0.3)]], S(0.3), RED); hose(k, [[sx, y + S(6), z], [sx + q * S(0.4), y + S(4.6), z + S(0.3)]], S(0.3), BLUE); }
  }
  if (o.head !== 0) head(k, x, y + S(8), z, s, c, o);
  else { k.prism(x, y + S(7), z, S(0.9), S(0.8), S(0.7), 'steel', { n: 6 }); hose(k, [[x, y + S(7.6), z], [x + S(0.6), y + S(8.6), z - S(0.3)]], S(0.3), RED); hose(k, [[x, y + S(7.6), z], [x - S(0.7), y + S(8.3), z + S(0.2)]], S(0.3), BLUE); }
}
// a forearm standing up out of something, its fingers spread
function reaching(k, x, y, z, h, c, lean = 0) {
  const m = enam(c, 0.6);
  k.alive('reachUp', [x, y, z], () => {
    k.box(x - 0.55, y - 0.4, z - 0.5, x + 0.55, y + h * 0.62, z + 0.5, m); k.box(x - 0.4, y + h * 0.62, z - 0.35, x + 0.4, y + h * 0.7, z + 0.35, 'steel');
    k.box(x - 0.75, y + h * 0.7, z - 0.35, x + 0.75, y + h * 0.86, z + 0.35, m);
    for (let i = 0; i < 4; i++) k.rod([x - 0.6 + i * 0.4, y + h * 0.86, z], [x - 0.95 + i * 0.63 + lean, y + h, z - 0.25 - (i % 2) * 0.2], 0.28, m);
    k.rod([x + 0.7, y + h * 0.74, z], [x + 1.25, y + h * 0.86, z - 0.3], 0.3, m);
  });
}

// ------------------------------------------------------------------------------------------------ the belt, and what is on it
function cargo(k, v, y) {
  const c = shellOf(k);
  if (v === 1) { k.box(4.8, y, 4.8, 11.2, y + 5.6, 11.2, 'wood'); for (const q of [4.6, 10.4]) k.box(q, y, 4.6, q + 1, y + 5.8, 11.4, t('m_wood', '#5a4228')); k.over(6.4, 6.4, 9.6, 9.6, y + 5.64, t('m_canvas', '#c8b890')); }
  else if (v === 2) { // on its back, its breastplate off
    const m = enam(c, 0.6); k.box(3.6, y, 5, 10.4, y + 2, 11, m); k.box(3.6, y + 2, 5, 4.4, y + 2.6, 11, m); k.box(9.6, y + 2, 5, 10.4, y + 2.6, 11, m); k.over(4.4, 5.4, 9.6, 10.6, y + 2.1, t('d_circuit', OWN));
    k.box(6.2, y + 2, 7, 8, y + 2.9, 9, lit('#ff5a3a', 0.8)); k.roll('x', 1.6, 3.6, y + 1.2, 8, 0.8, 'steel', { n: 6 }); for (const z of [4.4, 11.6]) k.prism(9.6, y + 0.4, z, 0.9, 0.9, 1.4, 'steel', { n: 6 }); k.box(10.4, y + 0.2, 6.4, 12, y + 1.6, 9.6, m);
    hose(k, [[9.6, y + 1.2, 12.2], [11, y + 0.5, 13]], 0.35, RED); hose(k, [[2, y + 1.2, 8], [0.9, y + 0.6, 8.8]], 0.4, BLUE);
  } else if (v === 3) { for (const [x, z] of [[5, 6], [11, 10]]) { k.prism(x, y, z, 1.7, 1.5, 0.6, 'cast', { n: 7 }); head(k, x, y + 0.9, z, 0.78, c, { eyes: x < 8 ? 2 : 0, lid: x > 8 }); } }
  else if (v === 4) { arm(k, 3, y, 6, 9.4, c); k.turned('y', 14, [8, y, 10.6], () => arm(k, 3.6, y, 10.6, 9, '#8a8f96')); }
  else if (v === 5) { for (const [x, z] of [[4.6, 5], [4.6, 9.4], [9.6, 5], [9.6, 9.4]]) { k.box(x, y, z, x + 3.6, y + 1.6, z + 2.6, t('m_rough', '#b8803c')); k.box(x + 0.3, y + 1.6, z + 0.3, x + 3.3, y + 2.3, z + 2.3, t('m_rough', '#d09a54')); } }
  else if (v === 6) { for (const [x, z] of [[4, 5.4], [8, 5.4], [12, 5.4], [6, 10], [10, 10]]) bottle(k, x, y, z, 5, '#5a7a3a'); }
  else if (v === 7) { for (const [x, z, s, m] of [[5, 6, 2, '#5a5652'], [9.4, 5.4, 2.4, '#6a5a4a'], [11.8, 9.6, 1.8, '#4a4a50'], [7.2, 10.2, 2.6, '#7a5a3a'], [4, 10.6, 1.4, '#8a6a42']]) k.prism(x, y, z, s, s * 0.5, s * 1.3, t('m_rough', m), { n: 6 }); }
  else if (v === 8) { for (const [z, m] of [[5.4, 'cloth'], [10.2, 'cloth2']]) { k.roll('x', 3.4, 12.6, y + 2, z, 2, m, { n: 9 }); k.roll('x', 2.8, 13.2, y + 2, z, 0.5, 'wood', { n: 6 }); } }
  else if (v === 9) { for (const [x, z] of [[4.4, 6], [8.6, 10], [11.8, 5.6]]) { k.prism(x, y, z, 1.1, 0.8, 0.5, 'steel', { n: 6 }); hand(k, x, y + 0.4, z, 1, c); } }
  else if (v === 10) { for (const [x, z] of [[4.4, 5.4], [8, 5.4], [11.6, 5.4], [4.4, 10.2], [8, 10.2], [11.6, 10.2]]) { k.prism(x, y, z, 1.4, 1.4, 3, 'steel', { n: 8 }); k.prism(x, y + 0.6, z, 1.46, 1.46, 1.8, 'cloth', { n: 8, open: 1, nobase: 1, ghost: 1 }); } }
  else if (v === 11) { k.prism(6, y, 7.4, 2.4, 1.8, 2, t('m_sinew', '#a03a36', { g: 0.4 }), { n: 7 }); k.prism(10.6, y, 9.4, 2, 1.5, 1.7, t('m_sinew', '#b8605a', { g: 0.4 }), { n: 7 }); k.roll('x', 1.8, 4, y + 1, 7.4, 0.5, 'bone', { n: 5 }); }
  else if (v === 12) { k.box(4.4, y, 4.8, 9.6, y + 1.3, 11.4, 'cloth'); k.box(4.7, y + 1.3, 5, 9.3, y + 2.4, 11, enam('#2f5f8a', 0.2)); k.turned('y', 12, [7, y, 8], () => k.box(4.6, y + 2.4, 5.2, 9.2, y + 3.7, 10.8, enam('#6a2a2a', 0.2))); }
  else if (v === 13) { k.box(4, y, 5, 10, y + 3.6, 11, t('m_canvas', '#a8865a')); k.box(6.7, y, 4.9, 7.3, y + 3.7, 11.1, 'cord'); k.box(3.9, y, 7.7, 10.1, y + 3.7, 8.3, 'cord'); k.box(10.8, y, 6, 13.4, y + 1.6, 9.4, t('m_canvas', '#c8a878')); }
}
def(['belt', 'belt_off'], (k) => { // cargo on slats; its open ends go into a hood, and what it carries comes out of the dark
  const m = body(k), y = 8.9;
  for (const z of [1, 14]) { k.box(0, 6.2, z, 16, 9.6, z + 1, m); k.box(0, 9.6, z - 0.1, 16, 9.9, z + 1.1, 'steel'); }
  k.box(0, 6.6, 2, 16, 8.4, 14, DARK, { skip: 'we' }); k.box(0, 8.4, 2, 16, 8.7, 14, RUBBER, { skip: 'dwe' });
  k.move('crawl', [8, 8.8, 8], () => { for (let i = 0; i < 4; i++) k.box(i * 4 + 0.1, 8.7, 2.2, i * 4 + 0.7, 8.95, 13.8, 'steel', { skip: 'd' }); });
  for (const x of k.L && k.R ? [7] : k.L ? [13] : k.R ? [1] : [1, 13]) { for (const z of [1.4, 13]) k.box(x, 0, z, x + 1.6, 6.2, z + 1.6, m); k.box(x + 0.3, 2.2, 2, x + 1.3, 3.2, 14, m); }
  for (const x of [4, 12]) k.roll('z', 0.6, 1, 7.8, x, 1, 'steel', { n: 7 });
  if (k.L && k.R) k.front(6.6, 7, 9.4, 8.8, 0.95, t('d_hazard', OWN), [0, 0, 8, 4]);
  if (k.v) {
    if (k.on) k.move(k.L ? k.R ? 'convey' : 'conveyOut' : 'conveyIn', [8, y, 8], () => cargo(k, k.v, y)); else cargo(k, k.v, y);
  }
  for (const [open, x0, x1, xs] of [[!k.L, 0, 5, 5], [!k.R, 11, 16, 11]]) {
    if (!open) continue;
    k.box(x0, 9.6, 1, x1, 17, 2, m); k.box(x0, 9.6, 14, x1, 17, 15, m); k.box(x0, 16, 2, x1, 17, 14, m); k.box(xs === 5 ? 0 : 15.6, 9, 2, xs === 5 ? 0.4 : 16, 16, 14, DARK);
    k.alive('waveZ', [xs, 16, 8], () => { for (let i = 0; i < 6; i++) k.box(xs - 0.12, 11.4, 2.1 + i * 2, xs + 0.12, 16, 3.9 + i * 2, RUBBER, { ghost: 1 }); });
    k.box(x0 + 1, 17, 7, x1 - 1, 17.8, 9, lit(k.on ? '#ff8a2a' : '#4a2a1a', k.on ? 1 : 0.1));
  }
});
// ------------------------------------------------------------------------------------------------ the line overhead
function hung(k, v) {
  if (v !== 12) { load(k, v); return; }
  const c = shellOf(k); // by the neck, and not finished
  bust(k, 8, -8.4, 8.6, 1.05, c, { arms: 'down', open: k.c % 2 === 0 || k.s === 'works', eyes: 0, core: '#ff7a3a' });
  hose(k, [[8, -8.4, 8.6], [7, -11, 8.2], [7.6, -13.4, 8.8]], 0.5, 'cable'); hose(k, [[8.8, -8.2, 8.6], [9.6, -10.6, 9], [9.2, -12.4, 9.4]], 0.4, RED); hose(k, [[7.2, -8.2, 8.8], [6.2, -9.8, 9.2]], 0.4, BLUE);
}
def(['hook_line', 'hook_line_off'], (k) => {
  const m = body(k); k.box(0, 15, 5.6, 16, 16, 10.4, m, { skip: 'we' }); k.box(0, 13.4, 7.4, 16, 15, 8.6, 'cast', { skip: 'we' }); k.box(0, 12.9, 6.6, 16, 13.4, 9.4, 'steel', { skip: 'we' });
  for (const x of [2, 13]) k.box(x, 13.6, 5.8, x + 1, 15, 10.2, 'steel');
  k.move('crawl', [8, 12.6, 8], () => { for (let i = 0; i < 4; i++) k.box(i * 4 + 0.6, 12.3, 7.5, i * 4 + 2.8, 12.9, 8.5, 'cast', { ghost: 1 }); });
  const drop = () => { k.roll('z', 7, 9, 12.2, 8, 1.2, 'steel', { n: 7 }); for (let y = 4.6; y < 11.2; y += 1.3) k.box(y % 2.6 < 1.3 ? 7.4 : 7.75, y, y % 2.6 < 1.3 ? 7.75 : 7.4, y % 2.6 < 1.3 ? 8.6 : 8.25, y + 1.1, y % 2.6 < 1.3 ? 8.25 : 8.6, 'steel', { ghost: 1 });
    k.rod([8, 4.8, 8], [8, 3.2, 8], 0.7, 'steel'); k.rod([8, 3.3, 8], [9.2, 2.5, 8], 0.6, 'steel'); k.rod([9.2, 2.5, 8], [9, 3.8, 8], 0.4, 'steel'); if (k.v) hung(k, k.v); };
  if (k.on) k.move(k.L ? k.R ? 'convey' : 'conveyOut' : 'conveyIn', [8, 12, 8], drop); else drop();
  for (const [open, x] of [[!k.L, 0], [!k.R, 15]]) if (open) { k.box(x, 11.6, 4.6, x + 1, 16, 11.4, 'cast'); k.box(x, 12, 5, x + 1, 12.4, 11, t('d_hazard', OWN), { uv: 'fit', ghost: 1 }); }
});
// ------------------------------------------------------------------------------------------------ what opens them
def(['dissector', 'dissector_off'], (k) => { // five arms and a light, over a table
  const m = k.s === 'works' ? 'chitin' : k.s === 'meridian' ? 'white' : 'cast', j = 'steel', b = k.s === 'works' ? 'bone' : m;
  k.prism(8, 13.4, 8, 5, 6.4, 2.6, m, { n: 10 }); k.prism(8, 11.8, 8, 3, 4, 1.6, 'cast', { n: 10 }); k.prism(8, 11.3, 8, 2.2, 2.4, 0.5, lit(k.on ? '#fff4d8' : '#3a3834', k.on ? 1 : 0.1), { n: 8 });
  for (let i = 0; i < 5; i++) { const a = i * 72 + 18; k.turned('y', a, [8, 12, 8], () => {
    k.roll('x', 7, 9, 13, 4, 1.2, j, { n: 7 });
    k.move(i % 2 ? 'armX' : 'armZ', [8, 13, 4], () => {
      k.box(7.3, 12.2, -1.2, 8.7, 13.8, 4, b); k.roll('x', 6.8, 9.2, 12.8, -1.4, 1, j, { n: 6 }); k.box(7.5, 3.6, -2, 8.5, 12.4, -0.9, b); k.roll('x', 7, 9, 3.4, -1.4, 0.8, j, { n: 6 }); hose(k, [[8.9, 12.6, 3], [9.5, 9, -0.6], [8.7, 4, -0.8]], 0.4, i % 2 ? RED : 'cable');
      if (i === 0) { k.box(7.6, 1.4, -1.8, 8.4, 3.2, -1, j); k.alive(k.on ? 'spinXfast' : 'drift', [8, 0.4, -1.4], () => { k.roll('x', 7.8, 8.2, 0.4, -1.4, 2.1, j, { n: 12 }); for (let q = 0; q < 8; q++) k.turned('x', q * 45, [8, 0.4, -1.4], () => k.box(7.85, 2.3, -1.7, 8.15, 2.9, -1.2, j, { ghost: 1 })); }); }
      else if (i === 1) { k.prism(8, 1.4, -1.4, 0.5, 0.9, 1.9, 'cast', { n: 6 }); k.move('spinYfast', [8, 0, -1.4], () => { k.prism(8, -1.8, -1.4, 0.08, 0.45, 3.2, j, { n: 4 }); }); }
      else if (i === 2) for (const [dx, dz] of [[-1, 0], [1, 0], [0, 1]]) { k.rod([8, 3, -1.4], [8 + dx * 1.3, 1.6, -1.4 + dz * 1.3], 0.4, j); k.rod([8 + dx * 1.3, 1.6, -1.4 + dz * 1.3], [8 + dx * 0.4, -0.2, -1.4 + dz * 0.4], 0.35, j); }
      else if (i === 3) { k.box(7.2, 1.2, -2.2, 8.8, 3.2, -0.6, clear('#cfe6ee')); k.box(7.4, 1.4, -2, 8.6, 2.6, -0.8, liq('#c86a2c')); k.rod([8, 1.2, -1.4], [8, -2.4, -1.4], 0.22, j); }
      else { k.roll('z', -2.6, -1, 2.4, 8, 1.1, 'black', { n: 8 }); k.alive('watch', [8, 2.4, -1.8], () => { k.roll('z', -3, -2.6, 2.4, 8, 0.9, clear('#6a9ad0'), { n: 8 }); k.roll('z', -3.06, -2.98, 2.4, 8, 0.35, lit('#ff3a2a', 1), { n: 6 }); }); }
    }); }); }
});
def('opened_shell', (k) => { // on the table, and not switched off
  const L = k.L ? 0 : 0.6, R = k.R ? 16 : 15.4, c = shellOf(k), m = enam(c, 0.6), y = 10.6;
  if (!(k.L && k.R)) k.prism(8, 0, 8, 3.4, 2.4, 1.4, 'cast', { n: 8 }); k.prism(8, 1.4, 8, 1.5, 1.5, 7.6, 'steel', { n: 8 }); k.box(L, 9, 2.6, R, y, 13.4, k.s === 'works' ? 'chitin' : 'steel'); k.box(L, 8, 2, R, 8.6, 2.6, 'steel');
  for (const [x, z] of [[4, 3.4], [12, 11.8], [9, 4]]) k.over(x - 1.6, z - 0.8, x + 1.6, z + 0.8, y + 0.03, t('m_liquid', '#1c0e0c', { g: 0.9 }));
  if (k.L) { // the rest of it: hips, legs, one of them off
    k.box(0, y, 5.6, 2.4, y + 2, 10.4, m); for (const [z, off] of [[6.6, 0], [9.4, 1]]) { k.roll('x', 2.2 + off * 1.6, 3.2 + off * 1.6, y + 1.1, z, 0.8, 'steel', { n: 6 }); k.box(3.2 + off * 1.8, y + 0.2, z - 1, 8 + off * 1.6, y + 2, z + 1, m); k.roll('x', 8 + off * 1.6, 8.8 + off * 1.6, y + 1.1, z, 0.7, 'steel', { n: 6 }); if (!off) { k.box(8.8, y + 0.3, z - 0.8, 13, y + 1.8, z + 0.8, m); k.box(13, y, z - 0.8, 14.2, y + 2.8, z + 0.8, m); } }
    hose(k, [[2.4, y + 1.2, 9.4], [3.4, y + 1.8, 10.2], [4.2, y + 1, 9.6]], 0.35, RED); hose(k, [[9.8, y + 1, 9.4], [11.4, y + 0.4, 10.4], [12.6, y + 0.2, 9.4]], 0.35, BLUE); k.turned('y', -24, [12, y, 11], () => { k.box(10.6, y, 10.2, 14.4, y + 1.4, 11.6, m); });
    return;
  }
  k.box(L, y, 5.8, 1.4, y + 1.6, 10.2, 'white'); // its head on the block, face up, and the face put to one side
  k.box(1.6, y, 6.2, 5, y + 3, 9.8, m); k.box(1.9, y + 3, 6.5, 4.6, y + 3.2, 9.5, 'black'); k.over(2, 6.6, 4.5, 9.4, y + 3.24, t('d_circuit', OWN)); for (const z of [7.2, 8.8]) { k.prism(3.6, y + 3.1, z, 0.5, 0.5, 0.5, enam('#efe9dc', 0.8), { n: 6 }); k.prism(3.6, y + 3.6, z, 0.22, 0.22, 0.08, lit('#ffb04a', 1), { n: 5 }); }
  k.turned('x', -90, [3.4, y + 0.1, 4], () => face(k, 3.4, y + 0.6, 4, 0.8, c, { eyes: 0 }));
  k.roll('x', 5, 5.8, y + 1.4, 8, 0.8, 'steel', { n: 6 }); const E = k.R ? 16 : 13; k.box(5.8, y, 5, E, y + 1, 11, m); for (const z of [5, 10.4]) k.box(5.8, y + 1, z, E - 1, y + 2.6, z + 0.6, m); k.over(6, 5.6, E - 0.6, 10.4, y + 1.06, t('d_circuit', OWN));
  for (let i = 0; i < 4; i++) for (const q of [-1, 1]) k.rod([7 + i * 1.7, y + 2.4, 8 + q * 2.7], [7 + i * 1.7, y + 4.4, 8 + q * 4], 0.45, k.s === 'works' ? 'bone' : 'steel');
  k.alive('beat', [8.6, y + 1.8, 8], () => { k.prism(8.6, y + 1.1, 8, 1.5, 1.1, 1.7, k.s === 'works' ? 'sinew' : t('m_sinew', '#8a2f2c', { g: 0.6 }), { n: 7 }); k.prism(8.6, y + 2.8, 8, 0.5, 0.3, 0.4, lit('#ff5a3a', 0.9), { n: 5 }); });
  k.alive('breathe', [11.6, y + 1.6, 7.4], () => { k.prism(11.6, y + 1.1, 6.9, 1.1, 0.8, 1.2, t('m_sinew', '#6a5a78', { g: 0.5 }), { n: 6 }); k.prism(11.6, y + 1.1, 9.1, 1.1, 0.8, 1.2, t('m_sinew', '#6a5a78', { g: 0.5 }), { n: 6 }); });
  hose(k, [[8.6, y + 2.6, 8], [8, y + 4.6, 6], [8.4, y + 1, 2.8], [8.2, 6, 1.8]], 0.5, RED); hose(k, [[9.4, y + 2.4, 8.4], [10.4, y + 4.2, 10.6], [10, y + 0.8, 13.2], [10.4, 5, 14]], 0.5, BLUE); hose(k, [[5.4, y + 1.6, 8], [5.6, y + 3.4, 10], [5.2, y + 1, 13]], 0.35, YEL);
  k.alive('reachUp', [6.6, y + 0.6, 12.6], () => k.turned('z', -90, [6.6, y + 0.6, 12.6], () => arm(k, 1.6, y - 0.4, 12.6, 5.4, c)));
});
def(['shredder', 'shredder_off'], (k) => { // two drums of teeth, and the last of somebody going down between them
  const L = k.L ? 0 : 0.6, R = k.R ? 16 : 15.4, m = body(k); k.box(L, 0, 0.6, R, 10, 15.4, m, { skip: 'u' }); k.box(L, 9.8, 1.6, R, 10, 14.4, DARK, { only: 'u' });
  for (const [z0, z1] of [[0, 1.6], [14.4, 16]]) k.box(L, 10, z0, R, 15.6, z1, t('d_hazard', OWN)); if (!k.L) k.box(L, 10, 1.6, L + 1.2, 15.6, 14.4, m); if (!k.R) k.box(R - 1.2, 10, 1.6, R, 15.6, 14.4, m);
  for (const [z, how, o] of [[5, 'spinX', 0], [11, 'spinXr', 0.5]]) k.move(how, [8, 11, z], () => { k.roll('x', L + 1.2 * !k.L, R - 1.2 * !k.R, 11, z, 1.7, 'cast', { n: 8 }); for (let i = 0; i < 6; i++) for (let q = 0; q < 4; q++) k.turned('x', q * 90 + i * 34, [8, 11, z], () => k.box(1.8 + i * 2.2 + o, 12.6, z - 0.5, 2.7 + i * 2.2 + o, 14.2, z + 0.6, 'steel', { ghost: 1 })); });
  const c = shellOf(k); k.move('shiver', [6, 12, 8], () => { k.turned('z', 72, [6.6, 12, 8], () => arm(k, 6.6, 11, 8, 8.6, c, { clean: 1 })); k.turned('x', 18, [11, 12, 8], () => head(k, 11, 12.2, 8, 0.72, c, { eyes: 1, gape: 1 })); });
  for (let i = 0; i < 5; i++) k.box(2.4 + i * 2.6, 4, 0.3, 3.6 + i * 2.6, 5, 0.6, t(['m_metal', 'm_enamel'][i % 2], ['#8a8f96', '#c8b098', '#6a5a50'][i % 3])); k.box(3, 1, 0.2, 13, 3.4, 0.7, DARK); k.front(6.4, 6.4, 9.6, 8.4, 0.55, lit(k.on ? '#ff3a2a' : '#4a1a14', k.on ? 1 : 0.1), [0, 0, 2, 1]);
});
def(['nerve_loom', 'nerve_loom_off'], (k) => { // it weaves them their feeling, out of whatever still has any
  const m = k.s === 'works' ? 'chitin' : body(k), b = k.s === 'works' ? 'bone' : 'steel', n = t('m_sinew', '#c87a6a', { g: 0.6 });
  for (const x of [0.4, 14]) k.box(x, 0, 6.6, x + 1.6, 28, 9.4, m); k.box(0.4, 26.4, 6, 15.6, 28.4, 10, m); k.box(0.4, 3, 5.6, 15.6, 5, 10.4, m); k.roll('x', 2, 14, 25, 8, 1.1, b, { n: 8 }); k.move('spinXr', [8, 7, 8], () => k.roll('x', 2, 14, 7, 8, 1.6, n, { n: 7 }));
  for (let i = 0; i < 11; i++) k.alive('gulp', [2.9 + i * 1.02, 16, 8], () => { const x = 2.9 + i * 1.02; for (let q = 0; q < 4; q++) k.box(x - 0.13, 8 + q * 4, 7.86 + (i % 2) * 0.3, x + 0.13, 12 + q * 4, 8.1 + (i % 2) * 0.3, i % 4 === 1 ? lit('#ff9a6a', 0.5) : n, { ghost: 1, skip: 'du' }); });
  k.move('pistonYb', [8, 18, 8], () => { k.box(1.8, 18, 7, 14.2, 18.8, 9, b); for (let i = 0; i < 6; i++) k.box(3 + i * 2, 16.6, 7.6, 3.3 + i * 2, 18, 8.4, b, { ghost: 1 }); });
  k.move('pistonX', [8, 12.6, 7], () => { k.box(5, 11.9, 6.2, 11, 13.3, 7.6, 'wood'); k.box(3.8, 12.2, 6.5, 5, 13, 7.3, b); k.box(11, 12.2, 6.5, 12.2, 13, 7.3, b); });
  k.box(2.4, 8.6, 8.4, 13.6, 11.6, 8.8, n); head(k, 8, 28.6, 8, 0.62, shellOf(k), { eyes: 2, lid: 1 }); for (const q of [-1, 1]) hose(k, [[8 + q * 1.2, 30.8, 8.6], [8 + q * 4, 31, 9], [8 + q * 6.4, 27, 9.6]], 0.4, n);
});
// ------------------------------------------------------------------------------------------------ how they are shown, kept and sorted
def(['turntable', 'turntable_off'], (k) => { // the unit turns.  Its head does not
  const c = shellOf(k), m = enam(c, 0.8), dark = k.s === 'neo' ? lit('#ff4aa0', 0.7) : 'steel'; k.prism(8, 0, 8, 7, 6.6, 2, 'black', { n: 14 }); k.prism(8, 0.7, 8, 7.1, 7.1, 0.4, lit(k.s === 'neo' ? '#ff4ad0' : '#fff2d0', 0.9), { n: 14, open: 1, nobase: 1, ghost: 1 });
  k.move('spinY', [8, 2, 8], () => {
    k.prism(8, 2, 8, 5.8, 5.6, 0.6, 'white', { n: 14 });
    for (const q of [-1, 1]) { k.box(8 + q * 1.35 - 0.95, 2.6, 6.6, 8 + q * 1.35 + 0.95, 3.4, 9.4, m); k.box(8 + q * 1.35 - 0.75, 3.4, 7.3, 8 + q * 1.35 + 0.75, 7.6, 8.9, m); k.box(8 + q * 1.35 - 0.6, 7.6, 7.5, 8 + q * 1.35 + 0.6, 8.4, 8.7, dark); k.box(8 + q * 1.35 - 0.9, 8.4, 7.1, 8 + q * 1.35 + 0.9, 12.6, 8.9, m); }
    k.box(5.7, 12.6, 6.8, 10.3, 14.4, 9.2, m); k.box(6.5, 14.4, 7.1, 9.5, 15.4, 8.9, dark); k.box(5.3, 15.4, 6.6, 10.7, 20.4, 9.4, m); k.front(6.8, 17.6, 9.2, 19, 6.56, t('m_enamel', '#f4f0e6'), [0, 0, 6, 3]);
    for (const q of [-1, 1]) { k.roll('x', q < 0 ? 4.4 : 10.7, q < 0 ? 5.3 : 11.6, 19.6, 8, 0.9, dark, { n: 7 }); k.turned('z', q * 14, [8 + q * 3.4, 19.4, 8], () => { k.box(8 + q * 3.4 - 0.6, 15.6, 7.4, 8 + q * 3.4 + 0.6, 19.2, 8.6, m); k.box(8 + q * 3.4 - 0.4, 15, 7.6, 8 + q * 3.4 + 0.4, 15.6, 8.4, dark); k.box(8 + q * 3.4 - 0.5, 11.6, 7.5, 8 + q * 3.4 + 0.5, 15, 8.5, m); k.box(8 + q * 3.4 - 0.45, 10, 7.7, 8 + q * 3.4 + 0.45, 11.6, 8.3, m); }); }
  });
  k.prism(8, 20.4, 8, 0.8, 0.8, 1.2, 'steel', { n: 6 });
  k.alive('watch', [8, 22, 8], () => { const s = 0.92; k.box(8 - 1.9 * s, 21.4, 6.9, 8 + 1.9 * s, 25.6, 9.9, m); k.box(8 - 2 * s, 24.6, 6.6, 8 + 2 * s, 26.2, 10, enam(k.s === 'neo' ? '#e04c9a' : '#3a2c24', 0.4)); k.box(8 - 2 * s, 21, 9.4, 8 + 2 * s, 25, 10.1, enam(k.s === 'neo' ? '#e04c9a' : '#3a2c24', 0.4));
    k.box(7.7, 23, 6.5, 8.3, 23.8, 6.9, m, { ghost: 1 }); for (const q of [-1, 1]) { k.front(8 + q * 0.85 - 0.5, 23.5, 8 + q * 0.85 + 0.5, 24.2, 6.86, enam('#f8f6f0', 0.8)); k.front(8 + q * 0.85 - 0.22, 23.55, 8 + q * 0.85 + 0.22, 24.1, 6.83, lit('#6ac0ff', 0.9)); }
    for (const [a, b] of [[-0.95, 0.22], [-0.48, 0], [0, -0.06], [0.48, 0], [0.95, 0.22]]) k.front(8 + a - 0.26, 22 + b, 8 + a + 0.26, 22.24 + b, 6.85, enam('#b0303a', 0.3)); });
  k.prism(8, 30.8, 8, 5, 5.6, 1, 'black', { n: 12 }); k.prism(8, 30.5, 8, 4, 4, 0.3, lit(k.on ? '#fff6e0' : '#3a3834', k.on ? 1 : 0.1), { n: 12 }); for (const [x, z] of [[1.6, 13.6], [14.4, 13.6]]) k.prism(x, 1, z, 0.4, 0.4, 30, 'steel', { n: 6 });
});
def('shell_frame', (k) => { // hung up by the wrists to be finished, or to be taken down
  const m = body(k), c = shellOf(k); k.box(1, 0, 4, 15, 1, 13, m); for (const x of [1, 13.6]) k.box(x, 1, 8, x + 1.4, 31, 9.6, m); k.box(1, 30, 7.6, 15, 31.6, 10, m); k.box(2.4, 16, 9.2, 13.6, 17, 10, 'steel');
  bust(k, 8, 11, 8.2, 1.05, c, { open: 1, arms: 'none', head: 0, core: k.s === 'meridian' ? '#5ac8ff' : '#ff5a3a' });
  for (const q of [-1, 1]) { const x = 8 + q * 3.9; k.turned('z', q * 62, [x, 17.4, 8.2], () => { k.box(x - 0.65, 17.4, 7.6, x + 0.65, 20.6, 8.8, enam(c, 0.6)); }); k.rod([x + q * 1.4, 19, 8.2], [8 + q * 5.8, 24, 8.2], 1.1, enam(c, 0.6)); k.box(8 + q * 5.8 - 0.8, 23.6, 7.4, 8 + q * 5.8 + 0.8, 25, 9, 'cast'); for (let i = 0; i < 3; i++) k.rod([8 + q * 5.6 + (i - 1) * 0.4, 25, 8.2], [8 + q * 5.2 + (i - 1) * 0.8, 26.8, 7.8], 0.28, enam(c, 0.6)); }
  k.alive('watch', [8, 20.6, 8.2], () => { const s = 1.02; k.box(8 - 1.9 * s, 20.2, 7, 8 + 1.9 * s, 24.4, 10.2, enam(c, 0.6)); k.box(8 - 1.25 * s, 19.4, 6.8, 8 + 1.25 * s, 20.2, 7.8, enam(c, 0.6)); k.box(7.7, 21.8, 6.4, 8.3, 22.8, 7, enam(c, 0.6), { ghost: 1 }); k.front(7.1, 20.4, 8.9, 20.8, 6.96, DARK); for (const q of [-1, 1]) { k.front(8 + q * 0.95 - 0.55, 22.5, 8 + q * 0.95 + 0.55, 23.4, 6.96, DARK); k.front(8 + q * 0.95 - 0.26, 22.7, 8 + q * 0.95 + 0.26, 23.2, 6.93, lit(k.s === 'meridian' ? '#5ac8ff' : '#ffb04a', 1)); } });
  hose(k, [[8, 24.6, 9.2], [7.2, 27, 9.6], [8, 30, 9]], 0.8, 'cable'); hose(k, [[9, 24, 9.8], [10.4, 26.4, 10], [10, 30, 9]], 0.5, RED);
  for (let i = 0; i < 4; i++) k.alive('gulp', [6.6 + i, 6, 8.4], () => { for (let q = 0; q < 4; q++) k.box(6.4 + i * 1.05, 1 + q * 2.6, 8.2 + (i % 2) * 0.5, 6.9 + i * 1.05, 3.6 + q * 2.6, 8.7 + (i % 2) * 0.5, [RED, 'cable', BLUE, YEL][i], { ghost: 1, skip: 'du' }); });
  k.box(4, 1, 5, 12, 1.4, 12, 'steel'); k.over(4.6, 5.6, 11.4, 11.4, 1.44, t('m_liquid', '#1c0e0c', { g: 0.9 })); k.front(11.4, 27, 13.2, 29.4, 7.9, enam('#e8dcb0', 0.2), [0, 0, 4, 6]);
});
def('face_wall', (k) => { // faces, on pegs, by number.  They have not been told
  k.box(0, 0, 15, 16, 16, 16, body(k)); if (!k.L) k.box(0, 0, 14.6, 0.6, 16, 15, 'steel'); if (!k.R) k.box(15.4, 0, 14.6, 16, 16, 15, 'steel'); const r = rngOf(977 + k.conn * 131 + k.v * 17);
  for (let j = 0; j < 2; j++) { k.box(0, 7.4 + j * 8, 14.4, 16, 7.8 + j * 8, 15, 'steel'); for (let i = 0; i < 3; i++) { const x = 2.8 + i * 5.2, y = 4 + j * 8, q = r();
    k.front(x - 0.8, y - 3.4, x + 0.8, y - 2.8, 14.94, enam('#e8dcb0', 0.2), [0, 0, 3, 1]);
    if (q < 0.14) { k.rod([x, y + 1, 15], [x, y + 1.3, 13.4], 0.4, 'steel'); hose(k, [[x, y + 0.6, 14.6], [x + 0.8, y - 1.2, 14.2], [x - 0.4, y - 2.4, 14]], 0.25, RED); continue; }
    k.turned('z', (r() - 0.5) * 9, [x, y + 3, 14], () => face(k, x, y - 0.1, 13.4, 1.02 + r() * 0.1, pick(SHELLS, r), { eyes: q < 0.26 ? 0 : q < 0.36 ? 1 : 2, smile: r() < 0.22, gape: r() < 0.25, iris: r() < 0.5 ? '#ffb04a' : '#8ad0ff' })); } }
});
def('mouth_wall', (k) => { // jaws on a rack, being taught to say it nicely
  k.box(0, 0, 15, 16, 16, 16, body(k)); const r = rngOf(311 + k.conn * 71);
  for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const x = 4 + i * 8, y = 4 + j * 8, c = enam(pick(SHELLS, r), 0.6);
    k.box(x - 3.2, y - 3.4, 14.2, x + 3.2, y + 3.4, 15, 'cast'); k.box(x - 2.2, y + 0.3, 12.6, x + 2.2, y + 1.9, 14.4, c); for (let q = 0; q < 6; q++) k.box(x - 1.75 + q * 0.6, y - 0.1, 12.55, x - 1.3 + q * 0.6, y + 0.4, 13, 'bone', { ghost: 1 }); k.box(x - 1.8, y - 1, 13.2, x + 1.8, y + 0.3, 14.3, RED);
    k.alive('jaw', [x, y - 1, 13.4], () => { k.box(x - 2, y - 2, 12.7, x + 2, y - 0.7, 14.3, c); for (let q = 0; q < 6; q++) k.box(x - 1.6 + q * 0.55, y - 0.72, 12.65, x - 1.2 + q * 0.55, y - 0.3, 13, 'bone', { ghost: 1 }); });
    k.front(x - 2.6, y + 2.3, x + 0.4, y + 2.9, 14.15, enam('#e8dcb0', 0.2), [0, 0, 6, 1]); k.alive('flicker', [x + 1.8, y + 2.3, 14], () => k.box(x + 1.2, y + 2.3, 14, x + 2.4, y + 2.9, 14.2, lit(j ^ i ? '#7af0a0' : '#ffb04a', 1), { ghost: 1 })); hose(k, [[x + 2.2, y + 1, 14], [x + 3.4, y, 13.6], [x + 2.8, y - 3, 14.6]], 0.3, 'cable'); }
});
def('hide_rack', (k) => { // what goes over them, laced out to dry: arms, a face with nobody behind it
  const c = { meridian: '#e0c4b0', neo: '#d8b8b4', ashen: '#a8805c', works: '#8a6a58' }[k.s] || '#c8a284', s = t('m_leather', c, { g: 0.25 }), w = k.s === 'works' ? 'bone' : 'wood';
  for (const x of [1, 13.8]) k.box(x, 0, 7.4, x + 1.2, 30, 8.6, w); k.box(1, 28.8, 7.4, 15, 30, 8.6, w); k.box(1, 3, 7.4, 15, 4, 8.6, w); for (const x of [1.2, 13.6]) k.box(x, 0, 5, x + 1.2, 1, 11, w);
  k.alive('waveZ', [8, 28, 8], () => { k.box(5, 8, 7.9, 11, 20, 8.1, s, { ghost: 1 }); k.box(5.6, 5.4, 7.9, 7.6, 8, 8.1, s, { ghost: 1 }); k.box(8.4, 5.8, 7.9, 10.4, 8, 8.1, s, { ghost: 1 }); k.box(6.9, 20, 7.9, 9.1, 21.4, 8.1, s, { ghost: 1 }); k.box(5.8, 21.4, 7.9, 10.2, 26.8, 8.1, s, { ghost: 1 });
    for (const q of [-1, 1]) { k.front(8 + q * 1.1 - 0.7, 24, 8 + q * 1.1 + 0.7, 25, 7.86, DARK); k.back(8 + q * 1.1 - 0.7, 24, 8 + q * 1.1 + 0.7, 25, 8.14, DARK); } k.front(6.9, 22.2, 9.1, 23, 7.86, DARK); k.back(6.9, 22.2, 9.1, 23, 8.14, DARK);
    for (const q of [-1, 1]) { k.turned('z', q * 38, [8 + q * 3, 19.4, 8], () => { k.box(8 + q * 3 + (q < 0 ? -5.6 : 0), 18.2, 7.9, 8 + q * 3 + (q < 0 ? 0 : 5.6), 20.2, 8.1, s, { ghost: 1 }); }); } k.front(5, 13.8, 11, 14, 7.87, t('m_sinew', '#6a4434')); });
  for (const [a, b] of [[[5.8, 26.6, 8], [4.4, 29, 8]], [[10.2, 26.6, 8], [11.6, 29, 8]], [[5, 10, 8], [2.1, 10.6, 8]], [[11, 10, 8], [13.9, 10.6, 8]], [[5, 14, 8], [2.1, 14, 8]], [[11, 14, 8], [13.9, 14, 8]], [[6.4, 5.4, 8], [5.4, 3.8, 8]], [[9.6, 5.8, 8], [10.6, 3.8, 8]], [[2.4, 23, 8], [2.1, 24.4, 8]], [[13.6, 23, 8], [13.9, 24.4, 8]]]) k.rod(a, b, 0.22, 'cord');
  k.box(6.6, 0, 6, 9.4, 0.4, 10, 'steel'); k.front(12.2, 25, 13.6, 27, 7.3, enam('#e8dcb0', 0.2), [0, 0, 3, 5]);
});
def('pump_heart', (k) => { // one of them, large, for the whole building
  const m = body(k), h = k.s === 'elder' ? t('m_sinew', '#3a8a80', { g: 0.6 }) : t('m_sinew', '#8a2f2c', { g: 0.6 }), b = k.s === 'works' ? 'bone' : 'steel'; k.prism(8, 0, 8, 6, 5.4, 3, m, { n: 10 }); k.prism(8, 25, 8, 4.6, 5.8, 3, m, { n: 10 });
  for (let i = 0; i < 6; i++) { const a = i * 1.047 + 0.3; k.rod([8 + Math.sin(a) * 5.2, 3, 8 + Math.cos(a) * 5.2], [8 + Math.sin(a) * 5.8, 14, 8 + Math.cos(a) * 5.8], 0.7, b); k.rod([8 + Math.sin(a) * 5.8, 14, 8 + Math.cos(a) * 5.8], [8 + Math.sin(a) * 4.6, 25.4, 8 + Math.cos(a) * 4.6], 0.7, b); }
  k.alive('beat', [8, 13, 8], () => { k.prism(7.4, 7.4, 8, 1.2, 3.9, 5, h, { n: 8 }); k.prism(7.4, 12.4, 8, 3.9, 3.1, 4.4, h, { n: 8, nobase: 1 }); k.prism(10.2, 11, 7, 1.6, 2, 4.6, h, { n: 7 }); k.prism(5.4, 16, 8.6, 1.7, 1.2, 2.4, h, { n: 7 }); for (let i = 0; i < 4; i++) k.rod([5 + i * 1.6, 9 + i, 4.5], [6.4 + i * 1.3, 15.6 - i * 0.6, 4.4], 0.35, i % 2 ? RED : BLUE); k.front(6.4, 11.4, 8.6, 13.4, 4.2, t('d_dial', OWN)); });
  for (const [x, z, q] of [[7, 9, 'sinew'], [9.6, 8, RED], [5.6, 7, BLUE]]) k.alive('gulp', [x, 20, z], () => { for (let i = 0; i < 4; i++) k.prism(x, 16.6 + i * 2.2, z, 0.8, 0.8, 2.2, q, { n: 6, open: 1, nobase: 1, ghost: 1 }); });
  for (const [x, z, q] of [[4, 5, 'cable'], [11.8, 10.6, RED]]) hose(k, [[x, 0.8, z], [x * 1.1 - 0.6, 4, z], [7.4, 8, 8]], 0.8, q); k.box(5, 0.6, 1.4, 11, 5.4, 2.6, m); k.front(5.6, 1.4, 8, 4.4, 1.36, t('d_dial', OWN)); k.front(8.8, 2, 10.4, 3.4, 1.36, lit('#ff5a3a', 1), [0, 0, 2, 1]);
});
def('cable_mass', (k) => { // under the ceiling, and let down a little where people pass
  const r = rngOf(53 + k.conn * 29), z0 = k.F ? 0 : 1.4, z1 = k.B ? 16 : 14.6, x0 = k.L ? 0 : 1.4, x1 = k.R ? 16 : 14.6, q = ['cable', 'cable', RED, 'cable', BLUE, 'steel', YEL, 'cable'];
  for (let i = 0; i < 5; i++) { const z = 2.6 + i * 2.7, d = 12.4 - r() * 2.6, w = 0.8 + r() * 1; hose(k, [[x0, 15, z], [5, d, z + r() * 1.4 - 0.7], [11, d + r() - 0.5, z + r() * 1.4 - 0.7], [x1, 15, z]], w, q[i]); }
  for (let i = 0; i < 4; i++) { const x = 2.8 + i * 3.4, d = 13.4 - r() * 2; hose(k, [[x, 15.4, z0], [x + r() - 0.5, d, 6], [x + r() - 0.5, d, 10], [x, 15.4, z1]], 0.7 + r() * 0.6, q[i + 3]); }
  for (let i = 0; i < 4; i++) { const x = 3 + r() * 10, z = 3 + r() * 10, l = 7 + r() * 9; k.alive('reachDown', [x, 14, z], () => { let p = [x, 14, z]; for (let j = 1; j <= 4; j++) { const n = [x + Math.sin(j * 1.7 + i) * 0.7, 14 - (l * j) / 4, z + Math.cos(j * 1.3 + i) * 0.7]; k.rod(p, n, 0.55 - j * 0.06, q[(i * 2) % 8]); p = n; } if (i % 2) k.box(p[0] - 0.5, p[1] - 0.8, p[2] - 0.5, p[0] + 0.5, p[1], p[2] + 0.5, 'steel'); else k.prism(p[0], p[1] - 1.4, p[2], 0.05, 0.35, 1.4, 'steel', { n: 4 }); }); }
  for (const x of [4, 12]) k.box(x - 0.5, 14, 1.6, x + 0.5, 16, 14.4, 'cast');
});
def('floor_drain', (k) => { // it all goes somewhere
  const L = k.L ? 0 : 1, R = k.R ? 16 : 15, F = k.F ? 0 : 1, B = k.B ? 16 : 15; k.over(L, F, R, B, 0.12, t('m_liquid', '#170b0a', { g: 0.95 })); k.over(4, 6, 9, 10, 0.16, t('m_liquid', '#3a1410', { g: 0.95 }));
  if (!k.L) k.box(0, 0, 0, 1, 0.8, 16, 'cast'); if (!k.R) k.box(15, 0, 0, 16, 0.8, 16, 'cast'); if (!k.F) k.box(0, 0, 0, 16, 0.8, 1, 'cast'); if (!k.B) k.box(0, 0, 15, 16, 0.8, 16, 'cast');
  for (let i = 0; i < 7; i++) k.box(L, 0.3, 1.4 + i * 2.1, R, 0.8, 2.3 + i * 2.1, 'metal', { ghost: 1 }); for (const x of [4.6, 11]) k.box(x, 0.3, F, x + 0.6, 0.75, B, 'metal', { ghost: 1 });
  k.prism(6, 0.8, 11.4, 0.5, 0.35, 0.4, 'steel', { n: 6 }); k.box(9.6, 0.8, 4, 10.8, 1.1, 4.3, 'steel', { ghost: 1 });
});
def('tally_board', (k) => { // in, out, and the difference
  const w = enam('#d8d4c4', 0.2), r = k.rand; k.box(0.6, 1, 14.8, 15.4, 15, 16, body(k)); k.box(1.4, 1.8, 14.6, 14.6, 14.2, 14.9, t('m_rough', '#22262a')); for (const x of [5.6, 10]) k.box(x, 2.2, 14.5, x + 0.2, 13.8, 14.65, w, { ghost: 1 }); k.box(1.8, 11.6, 14.5, 14.2, 11.8, 14.65, w, { ghost: 1 });
  for (let c = 0; c < 3; c++) { k.box(2.2 + c * 4.4, 12.4, 14.5, 4.6 + c * 4.4, 13.2, 14.65, [w, RED, YEL][c], { ghost: 1 }); for (let j = 0; j < 4; j++) { const n = 2 + Math.floor(r() * 4); for (let i = 0; i < Math.min(4, n); i++) k.box(2.1 + c * 4.4 + i * 0.6, 9.2 - j * 2.1, 14.5, 2.32 + c * 4.4 + i * 0.6, 10.8 - j * 2.1, 14.65, w, { ghost: 1 }); if (n > 4) k.turned('z', 58, [3.1 + c * 4.4, 10 - j * 2.1, 14.5], () => k.box(1.6 + c * 4.4, 9.9 - j * 2.1, 14.45, 4.6 + c * 4.4, 10.1 - j * 2.1, 14.6, w, { ghost: 1 })); } }
  k.box(3, 15, 14.6, 13, 16, 15.8, 'black'); for (let i = 0; i < 4; i++) k.front(4 + i * 2.1, 15.2, 5.6 + i * 2.1, 15.8, 14.56, lit('#ff4a2a', 1), [0, 0, 2, 1]); hose(k, [[13.4, 1.6, 14.4], [13.8, -0.6, 14.2], [13.2, -1.6, 14.6]], 0.2, 'cord'); k.box(13, -2.8, 14.3, 13.5, -1.6, 14.7, w);
});
def('hand_crate', (k) => { // packed in straw.  They were asleep
  const b = 'wood'; for (const [x0, z0, x1, z1] of [[1, 1, 15, 2], [1, 14, 15, 15], [1, 2, 2, 14], [14, 2, 15, 14]]) { k.box(x0, 0, z0, x1, 4.6, z1, b); k.box(x0, 5.2, z0, x1, 8.6, z1, b); } for (const x of [1, 14]) for (const z of [1, 14]) k.box(x - 0.2, 0, z - 0.2, x + 1.2, 9, z + 1.2, b);
  k.box(2, 0.6, 2, 14, 7, 14, t('m_straw', '#b89a5a')); for (let i = 0; i < 8; i++) k.rod([3 + i * 1.3, 7, 3 + ((i * 5) % 9)], [2 + i * 1.6, 7.8, 5 + ((i * 7) % 8)], 0.2, t('m_straw', '#d0b46a')); k.front(4.4, 2, 11.6, 4.2, 0.95, enam('#e8dcb0', 0.2), [0, 0, 8, 3]);
  const r = k.rand; for (const [x, z, h] of [[4.4, 4.6, 6], [8.2, 4, 7.4], [11.6, 5.2, 5.4], [5.4, 9, 7], [9.4, 9.6, 6.2], [12, 11.4, 6.8], [4, 12, 5.2]]) reaching(k, x, 6.4, z, h, pick(SHELLS, r), r() * 0.4 - 0.2);
});
def('eye_tray', (k) => { // sorted by colour.  All of them have noticed you
  k.box(2, 0, 3, 14, 0.5, 13, 'steel'); for (const [x0, z0, x1, z1] of [[2, 3, 14, 3.5], [2, 12.5, 14, 13], [2, 3.5, 2.5, 12.5], [13.5, 3.5, 14, 12.5]]) k.box(x0, 0.5, z0, x1, 1.2, z1, 'steel', { ghost: 1 });
  const c = ['#5aa0e0', '#7ac06a', '#c88a3a', '#ff5a3a', '#b0b8c0', '#a070d0'];
  for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) { if (i === 3 && j === 1) { k.prism(4 + i * 2.7, 0.5, 5.2 + j * 2.8, 0.9, 1, 0.3, 'cast', { n: 7 }); continue; } const x = 4 + i * 2.7, z = 5.2 + j * 2.8; k.prism(x, 0.5, z, 0.9, 1.1, 0.5, 'cast', { n: 7 });
    k.alive('watch', [x, 1.7, z], () => { k.box(x - 0.75, 1, z - 0.75, x + 0.75, 2.45, z + 0.75, enam('#efe9dc', 0.9), { ghost: 1 }); k.front(x - 0.45, 1.3, x + 0.45, 2.15, z - 0.78, lit(c[(i + j * 2) % 6], 0.7)); k.front(x - 0.18, 1.52, x + 0.18, 1.92, z - 0.8, 'black'); }); hose(k, [[x, 1.6, z + 0.7], [x + 0.4, 0.9, z + 1.4]], 0.25, RED); }
});


// Seats, tables and what holds things (docs/kit.md; the kinds are listed in sentient/world/kit.py).
import { def, shade, mixc } from './model.js';
import { legs, board, handle, fronts, carcass, pad, backrest, arms } from './forms.js';
import { OWN, enam, mtl, lit, clear, bookrow, bookpile, goods, heap, plate, jar, bottle } from './stuff.js';

const t = (tex, col, o) => [tex, col, o || {}];

// ================================================================================================ seats
def('chair', (k) => {
  if (k.s === 'meridian' && k.c >= 1) { legs(k, 2.6, 2.6, 13.4, 13.4, 0, 7.2); k.box(2.2, 7.2, 2.2, 13.8, 8, 13.6, k.c >= 3 ? 'seat' : 'wood'); backrest(k, 2.4, 13.6, 8.4, 17.5, 12.6); return; }
  if (k.s === 'elder') { legs(k, 2, 2, 14, 14, 0, 7); pad(k, 2.2, 7, 2, 13.8, 8.6, 13.6); backrest(k, 2.4, 13.6, 8, 18, 12.4, 1.2); return; }
  legs(k, 2.2, 2.2, 13.8, 13.8, 0, 6.6);
  k.box(1.9, 6.2, 1.9, 14.1, 7.2, 14.1, 'wood');
  pad(k, 2.4, 7.2, 2.1, 13.6, 8.4, 12.6);
  backrest(k, 2.3, 13.7, 7.4, 16.5 + k.c * 0.7, 12.4);
  if (k.s === 'works') for (const x of [2.4, 12.2]) { k.roll('x', x, x + 1.4, 9.6, 3.6, 1.15, 'steel', { n: 8, ghost: 1 }); k.box(x + 0.3, 8, 3, x + 1.1, 9, 4.2, 'bone'); }
});

def('armchair', (k) => {
  if (k.s === 'ashen') { // a reaper's pan seat on breeze blocks, padded with what there was
    k.box(1.5, 0, 2, 5.5, 3, 14, 'stone'); k.box(10.5, 0, 2, 14.5, 3, 14, 'stone'); k.box(1.5, 3, 1.5, 14.5, 4, 14.5, 'rust');
    const m = t('m_pleat', k.P.b.cloth[k.c]); k.box(1.6, 4, 1.4, 14.4, 5.4, 12.6, 'rust'); for (const x of [1.2, 13.6]) k.box(x, 4.6, 1.4, x + 1.2, 7.4, 12.6, 'rust'); k.box(2.4, 5.4, 1.2, 13.6, 7.2, 12, m); k.box(4.4, 7.2, 2.6, 11.6, 7.7, 10.6, 'cloth2');
    k.turned('x', 14, [8, 6, 12], () => { for (const x of [2.2, 5.4, 8.6, 11.8]) k.box(x, 5, 12.6, x + 1.9, 17.4 - Math.abs(x - 7) * 0.24, 13.4, 'rust'); k.box(1.8, 14, 13.2, 14.2, 15.4, 14, 'steel'); k.box(3, 7, 11.4, 13, 14.2, 12.7, m); for (const x of [4.4, 11]) k.rod([x, 13.6, 11.6], [x, 15.6, 13.8], 0.35, 'cord'); });
    if (k.c < 2) { k.box(9, 7, 4, 12, 7.3, 7, enam('#d8c070', 0)); k.box(4, 7.05, 6, 8, 7.2, 10, 'cloth2', { ghost: 1 }); } return;
  }
  if (k.s === 'works') { // the chair they are put in
    legs(k, 2, 2.4, 14, 14, 0, 6); k.box(1.6, 5.6, 1.6, 14.4, 7, 14.4, 'chitin'); k.box(3, 7, 2.2, 13, 7.8, 12, 'seat'); backrest(k, 2, 14, 7, 21, 12.6, 1.4);
    for (const x of [1, 12.8]) { k.box(x, 10, 1.6, x + 2.2, 11, 12.6, 'bone'); k.box(x + 0.5, 7, 2.6, x + 1.7, 10, 3.8, 'wood2'); for (const z of [3, 9]) k.roll('z', z, z + 1.2, 12, x + 1.1, 1.5, 'steel', { n: 8 }); }
    k.rod([3, 20, 14.2], [1, 6, 15.4], 0.9, 'cable'); k.rod([13, 19, 14.4], [15, 5, 15.4], 0.9, 'cable'); return;
  }
  const open = k.s === 'verdant' || k.s === 'frost' || (k.s === 'hearth' && k.c < 2) || (k.s === 'neo' && k.c < 2);
  const h = 15 + k.c * 0.6;
  if (open) { legs(k, 1.4, 1.8, 14.6, 14.4, 0, 6); k.box(1.2, 5.2, 1.6, 14.8, 6.4, 14.4, 'wood'); pad(k, 2.8, 6.4, 1.6, 13.2, 8.2, 12.6); backrest(k, 2.4, 13.6, 6.8, h, 12.6); arms(k, 0.9, 15.1, 6.4, 11.2, 2, 14); if (k.c >= 1) k.turned('x', -16, [8, 8.2, 12], () => k.box(4, 8.2, 10.6, 12, 13.4, 12, 'pillow', { uv: 'fit' })); return; }
  if (k.s === 'meridian' || k.s === 'neo') { // low, square, on a frame
    legs(k, 1.4, 1.8, 14.6, 14.4, 0, 2.6); k.box(1.2, 2.6, 1.6, 14.8, 4.4, 14.8, k.s === 'neo' ? 'wood2' : 'seat'); pad(k, 3, 4.4, 1.2, 13, 7.6, 12.2, { keep: 1 });
    k.turned('x', 10, [8, 5, 12.4], () => { k.box(3, 5.6, 11.4, 13, 14.6, 14.4, 'seat'); }); arms(k, 0.6, 15.4, 4.4, 10.4, 1.4, 14.8, { solid: 1, w: 2.4 }); if (k.s === 'neo' && k.c >= 3) k.box(1.4, 2.2, 1.4, 14.6, 2.6, 1.7, 'glow'); return;
  }
  legs(k, 1.8, 1.8, 14.2, 14.2, 0, 2.6);
  k.box(1.2, 2.6, 1.8, 14.8, 5, 15, k.c >= 2 ? 'wood' : 'seat'); if (k.c >= 3) k.box(1, 3.2, 1.6, 15, 3.8, 15.2, 'trim', { ghost: 1 });
  pad(k, 3.4, 5, 1.2, 12.6, 8.2, 12.2, { keep: 1 });
  k.turned('x', 9, [8, 5, 12.6], () => { k.box(2.4, 5, 12, 13.6, h, 15, 'seat'); if (k.c >= 2) k.roll('x', 2.2, 13.8, h, 13.4, 1.3, k.c >= 3 ? 'carved' : 'seat', { n: 8 }); if (k.s === 'iron' || k.c === 4) for (const x of [2.2, 12.2]) k.box(x, 9, 10.6, x + 1.6, h - 0.5, 12.4, 'seat'); });
  arms(k, 0.6, 15.4, 5, 11, 1.4, 13.6, { solid: 1, w: 2.8 });
  if (k.c >= 1) k.turned('x', -14, [8, 8, 11.6], () => k.turned('z', 6, [8, 8, 11], () => k.box(4.8, 8.2, 10, 11.2, 13.6, 11.4, 'pillow', { uv: 'fit' })));
});

def('stool', (k) => {
  if (k.s === 'verdant' || (k.s === 'sun' && k.c < 2)) { k.prism(8, 0, 8, 4.2, 3.2, 4, 'wicker', { n: 8 }); k.prism(8, 4, 8, 3.2, 4.6, 3.4, 'wicker', { n: 8, nobase: 1 }); k.prism(8, 7.4, 8, 4.9, 4.7, 0.9, k.c >= 1 ? 'seat' : 'wicker', { n: 8 }); return; }
  if (k.s === 'elder' || k.s === 'stone') { k.prism(8, 0, 8, 4.4, 3.4, 1.4, 'stone', { n: 8 }); k.prism(8, 1.4, 8, 2.6, 2.6, 4.2, 'stone', { n: 8, nobase: 1 }); k.prism(8, 5.6, 8, 3.4, 5, 1.4, 'stone', { n: 8 }); k.prism(8, 7, 8, 4.6, 4.2, 1.2, 'seat', { n: 8 }); if (k.c >= 2) k.prism(8, 3, 8, 2.8, 2.8, 0.8, 'trim', { n: 8 }); return; }
  legs(k, 3.4, 3.4, 12.6, 12.6, 0, 6.8);
  if (k.s === 'aurelian' || k.s === 'iron' || k.c >= 3) { k.box(3, 6.4, 3, 13, 7.2, 13, 'wood'); pad(k, 3.2, 7.2, 3.2, 12.8, 8.6, 12.8); } else k.prism(8, 6.8, 8, 5.3, 5.3, 1.3, k.c >= 1 && k.s !== 'hearth' ? 'seat' : 'top', { n: 8 });
});

def('bar_stool', (k) => {
  if (k.s === 'meridian' || k.s === 'neo' || k.s === 'iron') {
    k.prism(8, 0, 8, 4, 3.4, 0.7, 'metal', { n: 10 }); k.prism(8, 0.7, 8, 0.9, 0.9, 10, k.s === 'iron' ? 'cast' : 'metal', { n: 6 }); k.prism(8, 3.6, 8, 2.9, 2.9, 0.7, 'trim', { n: 8, open: 1, nobase: 1, }); k.rod([5.2, 4, 8], [10.8, 4, 8], 0.6, 'trim'); k.rod([8, 4, 5.2], [8, 4, 10.8], 0.6, 'trim');
    k.prism(8, 10.7, 8, 4, 4.4, 0.7, 'metal', { n: 10 }); k.prism(8, 11.4, 8, 4.4, 4, 1.2, 'seat', { n: 10 }); if (k.s === 'neo' && k.c >= 2) k.prism(8, 10.5, 8, 4.5, 4.5, 0.3, 'glow', { n: 10, ghost: 1 }); return;
  }
  legs(k, 4, 4, 12, 12, 0, 10.8); k.box(4.4, 3.6, 4.2, 11.6, 4.4, 5, 'wood2'); k.box(4.4, 4.6, 11, 11.6, 5.4, 11.8, 'wood2'); k.prism(8, 10.8, 8, 4.4, 4.6, 1, 'top', { n: 8 }); if (k.c >= 2) k.prism(8, 11.8, 8, 4.2, 3.8, 1, 'seat', { n: 8 });
});

def('bench', (k) => {
  const x0 = k.L ? 0 : 0.6, x1 = k.R ? 16 : 15.4;
  const at = (k.L ? '' : 'nw sw ') + (k.R ? '' : 'ne se');
  if (at) legs(k, x0 + 0.6, 4.8, x1 - 0.6, 12.4, 0, 6.8, { at: at.trim() === 'nw sw ne se' ? undefined : at }); else k.box(7, 0, 5.5, 9, 6.8, 11.7, 'wood2');
  board(k, x0, 6.8, 4.2, x1, 8.2, 13, { over: 0.3 });
  if (k.c >= 2 && k.s !== 'stone') k.box(x0 + 0.4, 8.2, 4.8, x1 - 0.4, 8.9, 12.4, 'seat');
});

function sofaBody(k, back, y1) {
  const x0 = 0, x1 = 16, m = 'seat';
  if (k.s === 'ashen') { for (let i = 0; i < 2; i++) k.box(0, i * 1.4, 1 + i * 0.4, 16, i * 1.4 + 1.1, 15, i ? 'plank' : 'wood2'); k.box(0.3, 2.8, 1.2, 15.7, 6.8, 12.4, t('m_stripe', k.P.b.cloth[k.c])); if (back) k.turned('x', 10, [8, 6, 13], () => k.box(0.3, 5, 11.8, 15.7, y1 - 1, 14.2, t('m_stripe', shade(k.P.b.cloth[k.c], 0.9)))); k.turned('y', 12, [5, 7, 8], () => k.box(1, 6.8, 5, 8, 7.4, 11, 'cloth2')); return; }
  const at = (k.L ? '' : 'nw sw ') + (k.R ? '' : 'ne se');
  if (at) legs(k, x0 + (k.L ? 0 : 1.4), 2.2, x1 - (k.R ? 0 : 1.4), 14, 0, 2.6, { at: at.trim(), bare: 1 });
  k.box(x0, 2.6, 1.8, x1, 4.8, 15, k.c >= 2 && k.s !== 'meridian' ? 'wood' : m); if (k.c >= 3) k.box(x0, 3.2, 1.6, x1, 3.8, 1.9, 'trim', { ghost: 1 });
  const a = k.L ? 0.15 : 2.6, b = k.R ? 15.85 : 13.4;
  pad(k, a, 4.8, 1.4, b, 7.8, 12, { keep: 1 });
  if (back) k.turned('x', 9, [8, 5, 12.4], () => { k.box(x0 + (k.L ? 0 : 0.8), 5, 12, x1 - (k.R ? 0 : 0.8), y1, 14.8, m); if (k.c >= 2 && k.s !== 'meridian' && k.s !== 'neo') k.roll('x', x0 + (k.L ? 0 : 0.6), x1 - (k.R ? 0 : 0.6), y1, 13.4, 1.2, k.s === 'aurelian' || k.s === 'sun' ? 'carved' : m, { n: 8 }); if (!k.L && k.c >= 1) k.turned('z', 8, [4, 8, 11], () => k.box(3, 7.6, 10.4, 8, 12.4, 11.9, 'pillow', { uv: 'fit' })); if (!k.R && k.c >= 2) k.box(8.8, 7.6, 10.4, 13.4, 12, 11.9, 'cloth2'); });
}
def('sofa', (k) => { sofaBody(k, true, 14 + k.c * 0.4); if (k.s !== 'ashen') arms(k, 0.2, 15.8, 4.8, 10.6, 1.6, 14.6, { solid: 1, w: 2.6 }); });
def('chaise', (k) => {
  if (k.s === 'neo' || k.s === 'elder' || (k.s === 'verdant' && k.c < 3)) { k.box(0, 0, 2.4, 16, 2, 13.6, 'wood2'); k.box(0, 2, 2, 16, 3.4, 14, 'wood'); k.box(0.3, 3.4, 2.3, 15.7, 6.6, 13.7, 'seat'); if (!k.L) k.roll('z', 3, 13, 8, 2.4, 1.5, 'pillow', { n: 8 }); if (!k.R) k.box(9.5, 6.6, 2.1, 14, 7.1, 13.9, 'cloth2'); return; }
  sofaBody(k, false, 0); if (!k.L) k.turned('z', 24, [2, 6, 8], () => { k.box(0.6, 5, 2, 2.6, 13.4, 13.6, 'seat'); k.roll('z', 1.8, 13.8, 13.4, 1.6, 1.2, k.c >= 2 ? 'carved' : 'seat', { n: 8 }); }); if (!k.L) k.roll('z', 3, 12.6, 9, 4.4, 1.4, 'pillow', { n: 8 }); if (!k.R) k.box(10, 7.7, 1.2, 15, 8.2, 12.4, 'cloth2');
});

def('settle', (k) => {
  const x0 = k.L ? 0 : 0.6, x1 = k.R ? 16 : 15.4;
  k.box(x0, 0, 3.6, x1, 6.8, 14, 'panel', { uv: { n: [0, 0, 16, 16] } }); board(k, x0, 6.8, 3, x1, 8, 14, { plain: 1 });
  if (k.c >= 1) k.box(x0 + 0.5, 8, 3.4, x1 - 0.5, 8.8, 12.4, 'seat');
  k.box(x0, 8, 12.8, x1, 16.6 + k.c * 0.5, 14.4, 'panel', { uv: { n: [0, 0, 16, 16] } }); k.box(x0 - (k.L ? 0 : 0.3), 16.4 + k.c * 0.5, 12.4, x1 + (k.R ? 0 : 0.3), 17.4 + k.c * 0.5, 14.8, k.c >= 3 ? 'trim' : 'wood2');
  if (!k.L) { k.box(x0, 8, 3.4, x0 + 1.4, 11.6, 14, 'wood'); k.box(x0 - 0.2, 11.6, 3, x0 + 1.8, 12.4, 14, 'wood2'); } if (!k.R) { k.box(x1 - 1.4, 8, 3.4, x1, 11.6, 14, 'wood'); k.box(x1 - 1.8, 11.6, 3, x1 + 0.2, 12.4, 14, 'wood2'); }
});

def('throne', (k) => {
  const H = 28 + k.c;
  k.box(0.6, 0, 0.6, 15.4, 1.4, 15.8, 'stone'); k.box(1.2, 1.4, 2, 14.8, 2.4, 15.6, k.c >= 2 ? 'trim' : 'wood2');
  k.box(1.6, 2.4, 2.6, 14.4, 7.4, 14.6, 'carved', { uv: { n: [0, 0, 16, 10] } }); pad(k, 3, 7.4, 2.2, 13, 9.4, 12.8, { keep: 1 });
  k.box(2, 9, 12.8, 14, H - 4, 15, 'wood'); k.front(3.2, 10, 12.8, H - 5, 12.75, 'seat', [0, 0, 16, 24]);
  for (const x of [1.2, 12.8]) { k.box(x, 2.4, 12.4, x + 2, H - 2, 15.4, 'wood2'); k.prism(x + 1, H - 2, 13.9, 1.3, 0.2, 3, 'trim', { n: 6 }); k.box(x - 0.2, 11, 1.8, x + 2.2, 12.4, 13, 'wood'); k.box(x + 0.2, 7.4, 2.4, x + 1.8, 11, 4, 'wood'); k.prism(x + 1, 12.4, 2.6, 1.1, 0.7, 1.4, 'trim', { n: 8 }); }
  if (k.s === 'works' || k.s === 'iron') for (let i = 0; i < 5; i++) { const x = 4 + i * 2; k.turned('z', (2 - i) * 9, [8, H - 6, 14], () => k.box(x - 0.5, H - 4, 13.4, x + 0.5, H + 2 + (i === 2 ? 2.5 : 0), 14.4, k.s === 'works' ? 'bone' : 'trim')); }
  else if (k.s === 'elder') { k.roll('z', 13.4, 14.4, H - 1, 8, 3.2, 'gold', { n: 12 }); k.roll('z', 13.1, 13.4, H - 1, 8, 2.2, 'glow', { n: 12, ghost: 1 }); } else { k.box(4, H - 4, 13, 12, H - 2, 14.8, 'carved'); k.box(5.6, H - 2, 13.2, 10.4, H, 14.6, 'trim'); k.box(7, H, 13.4, 9, H + 2, 14.4, 'trim'); }
  k.front(5.6, H - 9, 10.4, H - 5.4, 12.6, t('d_crest_' + (k.s === 'plain' ? 'hearth' : k.s), OWN));
});

def('rocker', (k) => {
  k.alive('rockX', [8, 0, 8], () => { for (const x of [2.4, 12.2]) { k.rod([x + 0.7, 1.6, 0.6], [x + 0.7, 0.4, 5], 1.2, 'wood2'); k.rod([x + 0.7, 0.4, 5], [x + 0.7, 0.4, 11], 1.2, 'wood2'); k.rod([x + 0.7, 0.4, 11], [x + 0.7, 2, 16], 1.2, 'wood2'); k.box(x, 1, 3, x + 1.4, 10.6, 4.4, 'wood'); k.box(x, 1, 11.4, x + 1.4, 7, 12.8, 'wood'); k.box(x - 0.3, 10.6, 2, x + 1.7, 11.6, 12.6, 'wood'); } k.box(2.4, 6.4, 2.4, 13.6, 7.4, 13, 'wood'); pad(k, 3, 7.4, 2.4, 13, 8.6, 12.2); backrest(k, 2.8, 13.2, 7.4, 18 + k.c * 0.5, 12.2, 1.3, { lean: 9 }); });
});

def('office_chair', (k) => {
  const old = !['meridian', 'neo'].includes(k.s), m = old ? 'wood' : 'black';
  for (let i = 0; i < 5; i++) { const a = i * 1.2566; k.rod([8, 1.8, 8], [8 + Math.sin(a) * 5.2, 1, 8 + Math.cos(a) * 5.2], 1, old ? 'wood2' : 'metal'); k.prism(8 + Math.sin(a) * 5.2, 0, 8 + Math.cos(a) * 5.2, 0.7, 0.7, 1, 'black', { n: 6 }); }
  k.prism(8, 1.6, 8, 0.8, 0.8, 4.8, 'metal', { n: 6 }); k.box(3.2, 6.2, 3, 12.8, 7, 12.8, m); pad(k, 3, 7, 2.6, 13, 8.8, 12.4, { keep: 1 });
  k.box(7.4, 7, 12.4, 8.6, 11, 13.4, 'metal'); k.turned('x', 8, [8, 9, 13], () => { if (old) { for (let i = 0; i < 5; i++) k.box(3.4 + i * 2, 9, 12.6, 4.4 + i * 2, 16, 13.4, 'wood'); k.box(2.8, 15.6, 12.2, 13.2, 17.4, 13.8, 'wood2'); k.box(3, 8.6, 12.3, 13, 9.6, 13.7, 'wood2'); } else { k.box(3.4, 9.4, 12.2, 12.6, 18, 13.8, 'seat'); if (k.c >= 3) k.box(4.6, 18.4, 12.6, 11.4, 21, 13.8, 'seat'); } });
  for (const x of [1.8, 13]) { k.box(x, 11, 4, x + 1.2, 11.8, 11.6, m); k.box(x + 0.3, 7, 9.6, x + 0.9, 11, 10.6, 'metal'); }
});

def('floor_cushion', (k) => { k.box(2.2, 0, 2.2, 13.8, 2.2, 13.8, k.c >= 1 ? 'pattern' : 'cloth', { uv: { u: [0, 0, 16, 16] } }); k.box(3, 2.2, 3, 13, 3, 13, k.c >= 1 ? 'pattern' : 'cloth', { uv: { u: [0, 0, 16, 16] } }); k.box(1.9, 0.9, 1.9, 14.1, 1.4, 14.1, k.c >= 3 ? 'gold' : 'cloth2', { ghost: 1 }); if (k.c >= 2) for (const [x, z] of [[1.8, 1.8], [14.2, 1.8], [1.8, 14.2], [14.2, 14.2]]) k.prism(x, 0, z, 0.8, 0.3, 1.8, k.c >= 3 ? 'gold' : 'cloth2', { n: 5, ghost: 1 }); });

def('booth', (k) => {
  const m = t('m_pleat', k.P.b.cloth[k.c], { g: 0.4 }), L = k.L ? 0 : 0.4, R = k.R ? 16 : 15.6;
  k.box(L, 0, 2.2, R, 5, 15.6, k.s === 'meridian' || k.s === 'neo' ? 'black' : 'panel', { uv: { n: [0, 0, 16, 8] } }); k.box(L, 5, 1, R, 8, 12.8, 'seat'); k.box(L, 7.2, 0.9, R, 7.6, 1.05, 'trim', { ghost: 1 });
  k.turned('x', 6, [8, 8, 12.8], () => { k.box(L, 8, 12, R, 18, 14.4, m); k.box(L, 18, 11.8, R, 19.2, 14.6, k.c >= 2 ? 'trim' : 'wood'); }); k.box(L, 5, 14.2, R, 18.4, 15.9, 'panel', { uv: { s: [0, 0, 16, 16] } });
  if (!k.L) k.box(0, 0, 1, 0.8, 17, 16, 'wood'); if (!k.R) k.box(15.2, 0, 1, 16, 17, 16, 'wood');
});
def('camp_seat', (k) => { for (const x of [3.2, 12]) { k.rod([x + 0.4, 0, 3], [x + 0.4, 7, 13], 0.9, 'wood'); k.rod([x + 0.4, 0, 13], [x + 0.4, 7, 3], 0.9, 'wood'); } k.box(2.8, 6.6, 2.4, 13.2, 7.3, 3.6, 'wood2'); k.box(2.8, 6.6, 12.4, 13.2, 7.3, 13.6, 'wood2'); k.box(3.6, 6.4, 3.4, 12.4, 6.9, 12.6, 'cloth'); });

// ================================================================================================ tables
function tableTop(k, h, o = {}) { // legs where the table ends, the top right across
  const L = k.L ? 0 : 0.4, R = k.R ? 16 : 15.6, F = k.F ? 0 : 0.4, B = k.B ? 16 : 15.6;
  const at = [!k.L && !k.F && 'nw', !k.R && !k.F && 'ne', !k.L && !k.B && 'sw', !k.R && !k.B && 'se'].filter(Boolean).join(' ');
  const all = at === 'nw ne sw se';
  if (at) legs(k, 1.2, 1.2, 14.8, 14.8, 0, h - 1.4 - (o.rail ?? 1.6), { at: all ? undefined : at, w: 1.15 });
  const y = h - 1.4 - (o.rail ?? 1.6);
  if (!o.norail && k.s !== 'meridian' && !(k.s === 'elder' && all)) { // the rail under the top
    if (!k.F) k.box(k.L ? 0 : 1.6, y, 1.4, k.R ? 16 : 14.4, h - 1.4, 2.4, 'wood'); if (!k.B) k.box(k.L ? 0 : 1.6, y, 13.6, k.R ? 16 : 14.4, h - 1.4, 14.6, 'wood'); if (!k.L) k.box(1.4, y, k.F ? 0 : 1.6, 2.4, h - 1.4, k.B ? 16 : 14.4, 'wood'); if (!k.R) k.box(13.6, y, k.F ? 0 : 1.6, 14.6, h - 1.4, k.B ? 16 : 14.4, 'wood');
  }
  board(k, k.L ? 0 : 0.2, h - 1.4, k.F ? 0 : 0.2, k.R ? 16 : 15.8, h, k.B ? 16 : 15.8);
  return [L, R, F, B];
}
def('table', (k) => { tableTop(k, 13); });
def('low_table', (k) => {
  if (k.s === 'neo' || k.s === 'verdant') { const at = (k.L ? '' : 'nw sw ') + (k.R ? '' : 'ne se'); if (at.trim()) legs(k, k.L ? 0 : 1.4, 2.2, k.R ? 16 : 14.6, 13.8, 0, 4.6, { at: at.trim() === 'nw sw ne se' ? undefined : at }); board(k, k.L ? 0 : 0.4, 4.6, 1, k.R ? 16 : 15.6, 6, 15); return; }
  const at = (k.L ? '' : 'nw sw ') + (k.R ? '' : 'ne se'); if (at.trim()) legs(k, k.L ? 0 : 1.2, 2, k.R ? 16 : 14.8, 14, 0, 4.8, { at: at.trim() === 'nw sw ne se' ? undefined : at }); board(k, k.L ? 0 : 0.3, 4.8, 1, k.R ? 16 : 15.7, 6, 15); if (k.c >= 1 && k.s !== 'works') k.box(k.L ? 0 : 2, 1.6, 3, k.R ? 16 : 14, 2.3, 13, 'wood2');
});
def('round_table', (k) => {
  if (k.s === 'meridian' || k.s === 'neo') { k.prism(8, 0, 8, 4.6, 4, 0.7, 'metal', { n: 12 }); k.prism(8, 0.7, 8, 0.9, 0.9, 11, 'metal', { n: 6 }); } else if (k.s === 'ashen') { k.roll('x', 2, 14, 5.4, 8, 5.4, 'rust', { n: 10 }); } else if (k.s === 'works') { for (let i = 0; i < 6; i++) { const a = i * 1.047; k.rod([8 + Math.sin(a) * 5.4, 0, 8 + Math.cos(a) * 5.4], [8 + Math.sin(a) * 1.4, 6, 8 + Math.cos(a) * 1.4], 1.1, 'bone'); k.rod([8 + Math.sin(a) * 1.4, 6, 8 + Math.cos(a) * 1.4], [8 + Math.sin(a) * 5, 11.6, 8 + Math.cos(a) * 5], 0.9, 'bone'); } } else {
    k.prism(8, 1.6, 8, 1.6, 1.2, 4, 'wood', { n: 8 }); k.prism(8, 5.6, 8, 1.2, 2.2, 1.6, 'wood2', { n: 8 }); k.prism(8, 7.2, 8, 1.4, 3, 4.4, 'wood', { n: 8 }); for (const [x, z] of [[1, 0], [-0.5, 0.87], [-0.5, -0.87]]) { k.rod([8, 2.8, 8], [8 + x * 5.4, 0.6, 8 + z * 5.4], 1.4, 'wood'); k.prism(8 + x * 5.4, 0, 8 + z * 5.4, 1, 0.8, 0.9, k.c >= 2 ? 'trim' : 'wood2', { n: 6 }); } }
  k.prism(8, 11.6, 8, 6.9, 7.2, 1.4, k.c >= 3 ? 'stone' : 'top', { n: 12 }); if (k.c >= 2) k.prism(8, 11.3, 8, 7.0, 7.3, 0.6, 'trim', { n: 12, ghost: 1, open: 1 });
});
def('side_table', (k) => { legs(k, 3.6, 3.6, 12.4, 12.4, 0, 8.6); if (k.s !== 'meridian' && k.s !== 'elder' && k.c >= 1) { k.box(3.8, 6, 3.8, 12.2, 8.6, 12.2, 'wood'); k.box(4.6, 6.4, 3.4, 11.4, 8.2, 3.8, 'panel', { uv: 'fit' }); handle(k, 8, 7.3, 3.4); } board(k, 3, 8.6, 3, 13, 10, 13, { over: 0.2 }); });
def('cloth_table', (k) => {
  tableTop(k, 12.7, { norail: 1 });
  const m = k.c >= 3 || k.s === 'aurelian' ? t('m_damask', k.P.b.cloth2[k.c]) : k.s === 'hearth' || k.s === 'verdant' ? t('m_check', k.P.b.cloth[k.c]) : k.s === 'neo' || k.s === 'elder' || k.s === 'sun' ? 'pattern' : t('m_weave', mixc(k.P.b.cloth2[k.c], '#ffffff', 0.3));
  const L = k.L ? 0 : -0.35, R = k.R ? 16 : 16.35, F = k.F ? 0 : -0.35, B = k.B ? 16 : 16.35;
  k.box(L, 12.7, F, R, 13, B, m, { skip: 'd' });
  const d = 5.6 - k.c * 0.2, w = (a) => k.move('none', null, a);
  if (!k.F) w(() => k.box(L, d, F, R, 12.7, F + 0.25, m, { skip: 'u', ghost: 1 })); if (!k.B) k.box(L, d, B - 0.25, R, 12.7, B, m, { skip: 'u', ghost: 1 }); if (!k.L) k.box(L, d, F, L + 0.25, 12.7, B, m, { skip: 'u', ghost: 1 }); if (!k.R) k.box(R - 0.25, d, F, R, 12.7, B, m, { skip: 'u', ghost: 1 });
  if (k.c >= 2) { const q = k.c >= 3 ? 'gold' : 'cloth'; if (!k.F) k.box(L, d - 0.5, F - 0.02, R, d, F + 0.27, q, { ghost: 1 }); if (!k.B) k.box(L, d - 0.5, B - 0.27, R, d, B + 0.02, q, { ghost: 1 }); if (!k.L) k.box(L - 0.02, d - 0.5, F, L + 0.27, d, B, q, { ghost: 1 }); if (!k.R) k.box(R - 0.27, d - 0.5, F, R + 0.02, d, B, q, { ghost: 1 }); }
});
def('parasol_table', (k) => {
  k.prism(8, 0, 8, 4, 3.4, 1, 'cast', { n: 10 }); k.prism(8, 1, 8, 0.8, 0.8, 35, k.s === 'meridian' ? 'metal' : 'wood', { n: 6 }); k.prism(8, 11.8, 8, 6.8, 7, 1.2, k.c >= 2 ? 'stone' : 'top', { n: 12 });
  const a = 'cloth', b = 'cloth2'; for (let i = 0; i < 8; i++) { const p = (j, r, y) => { const g = (j * Math.PI) / 4 + Math.PI / 8; return [8 + Math.sin(g) * r, y, 8 - Math.cos(g) * r]; }; const m = i % 2 ? a : b, mid = (i + 0.5) * Math.PI / 4 + Math.PI / 8; k.face([p(i + 1, 14.5, 31.4), p(i, 14.5, 31.4), p(i, 0.6, 36.8), p(i + 1, 0.6, 36.8)], [[0, 14], [11, 14], [6, 0], [5, 0]], [Math.sin(mid), 2.4, -Math.cos(mid)], m, { two: 1, ao: 0 }); k.face([p(i + 1, 14.5, 29.8), p(i, 14.5, 29.8), p(i, 14.5, 31.4), p(i + 1, 14.5, 31.4)], [[0, 3], [11, 3], [11, 0], [0, 0]], [Math.sin(mid), 0, -Math.cos(mid)], m, { two: 1, ao: 0 }); }
  k.prism(8, 36.4, 8, 0.9, 0.2, 1.6, 'trim', { n: 6 });
});

def('desk', (k) => {
  const L = k.L ? 0 : 0.4, R = k.R ? 16 : 15.6;
  if (k.s === 'meridian' || k.s === 'elder') { const at = (k.L ? '' : 'nw sw ') + (k.R ? '' : 'ne se'); if (at.trim()) legs(k, k.L ? 0 : 1, 2, k.R ? 16 : 15, 14.4, 0, 11.6, { at: at.trim() === 'nw sw ne se' ? undefined : at }); if (!k.R) { k.box(10.4, 3.4, 3, 14.6, 11.4, 14, 'white'); fronts(k, 10.6, 14.4, 3, [[3.6, 6.2, 'drawer', 1], [6.2, 8.8, 'drawer', 1], [8.8, 11.2, 'drawer', 1]]); } } else {
    if (!k.L) { k.box(L + 0.4, 0.6, 2.4, L + 5, 11.6, 14.6, 'wood'); fronts(k, L + 0.6, L + 4.8, 2.4, [[1, 5.4, 'drawer', 1], [5.4, 8.6, 'drawer', 1], [8.6, 11.4, 'drawer', 1]]); } if (!k.R) { k.box(R - 5, 0.6, 2.4, R - 0.4, 11.6, 14.6, 'wood'); fronts(k, R - 4.8, R - 0.6, 2.4, k.c >= 2 ? [[1, 7, 'doors', 1], [7, 11.4, 'drawer', 1]] : [[1, 5.4, 'drawer', 1], [5.4, 8.6, 'drawer', 1], [8.6, 11.4, 'drawer', 1]]); }
    k.box(L, 9.4, 13.4, R, 11.6, 14.4, 'wood2'); k.box(L, 2, 13.8, R, 9.4, 14.2, 'panel', { uv: { s: [0, 0, 16, 16], n: [0, 0, 16, 16] } }); }
  board(k, k.L ? 0 : 0.1, 11.6, 1.2, k.R ? 16 : 15.9, 13, 15); if (k.c >= 2) k.over(k.L ? 0 : 1.6, 2.4, k.R ? 16 : 14.4, 12, 13.03, t('m_leather', k.P.b.cloth[k.c], { g: 0.3 }), [0, 0, 13, 9.6]);
});

function worktop(k, o = {}) {
  const L = 0, R = 16;
  k.box(L, 0, 3, R, 1.6, 15.8, 'wood2'); k.box(L, 1.6, 2, R, 12.6, 16, k.s === 'meridian' ? 'white' : 'wood', { skip: 's' });
  if (!o.bare) fronts(k, 0.2, 15.8, 2, k.s === 'neo' || k.s === 'meridian' ? [[2, 12.4, 'doors', 2]] : k.v % 2 ? [[2, 8.8, 'doors', 2], [8.8, 12.4, 'drawer', 1]] : [[2, 5.4, 'drawer', 1], [5.4, 8.9, 'drawer', 1], [8.9, 12.4, 'drawer', 2]]);
  const m = k.c >= 3 || k.s === 'aurelian' || k.s === 'stone' || k.s === 'meridian' ? 'stone' : k.c === 0 ? 'plank' : 'top';
  k.box(L, 12.6, 1, R, 14, 16, m); if (k.c >= 2) k.box(L, 12.2, 1.5, R, 12.6, 1.9, 'trim', { ghost: 1 });
}
def('counter', (k) => { worktop(k); if (k.c >= 1) k.box(0, 14, 15.4, 16, 17, 16, k.s === 'sun' ? t('m_mosaic', OWN) : 'ceramic', { skip: 's' }); });
def('shop_bar', (k) => {
  const L = k.L ? 0 : 0.2, R = k.R ? 16 : 15.8;
  k.box(L, 0, 3.4, R, 1.8, 14, 'wood2'); k.box(L, 1.8, 3.8, R, 14.4, 13.6, 'wood', { skip: '' });
  if (k.s === 'aurelian' || k.s === 'stone' || k.s === 'elder') { k.box(L, 1.8, 3.2, R, 3.4, 3.8, 'stone'); for (const x of [1.6, 6.9, 12.2]) k.box(x, 3.4, 3.2, x + 2.2, 13, 3.8, 'stone'); k.box(L, 13, 3, R, 14.4, 3.8, k.c >= 2 ? 'trim' : 'stone'); } else if (k.s === 'neo') { for (let i = 0; i < 8; i++) k.box(i * 2 + 0.3, 1.8, 3.4, i * 2 + 1.5, 13.4, 3.8, 'wood2'); if (k.c >= 2) k.box(L, 13.6, 3.1, R, 14, 3.4, 'glow', { ghost: 1 }); } else if (k.s === 'meridian') { k.box(L, 1.8, 3.4, R, 14.4, 3.8, k.c >= 2 ? 'white' : 'panel', { uv: 'fit' }); k.box(L, 2.2, 3.1, R, 2.6, 3.4, 'glow', { ghost: 1 }); } else if (k.s === 'ashen') { k.box(L, 1.8, 3.3, R, 13.6, 3.8, 'tin'); k.box(3, 5, 3.1, 11, 10.5, 3.35, t('d_hazard', OWN), { uv: { n: [0, 0, 16, 11] } }); } else if (k.s === 'works') { for (let i = 0; i < 6; i++) k.box(i * 2.7 + 0.6, 2, 3, i * 2.7 + 1.8, 13.6, 4, 'bone'); } else { for (let i = 0; i < 2; i++) k.box(0.6 + i * 7.6, 2.8, 3.3, 7.4 + i * 7.8, 13.2, 3.8, k.c >= 2 ? 'carved' : 'panel', { uv: 'fit' }); }
  board(k, k.L ? 0 : -0.2, 14.4, 2.2, k.R ? 16 : 16.2, 16, 15, { plain: k.s !== 'sun' && k.c < 3 }); if (k.c >= 2 && (k.s === 'iron' || k.s === 'hearth' || k.s === 'aurelian')) { k.roll('x', 0, 16, 3.4, 1.8, 0.5, 'brass', { n: 6 }); k.box(7.6, 2.8, 1.8, 8.4, 3.6, 3.4, 'brass'); }
});
def('workbench', (k) => {
  const L = k.L ? 0 : 0.6, R = k.R ? 16 : 15.4; const at = (k.L ? '' : 'nw sw ') + (k.R ? '' : 'ne se');
  if (at.trim()) legs(k, k.L ? 0 : 1, 2, k.R ? 16 : 15, 14.4, 0, 12, { at: at.trim() === 'nw sw ne se' ? undefined : at, w: 1.4 }); k.box(L, 3, 3, R, 3.8, 14, 'plank'); k.box(L, 12, 1.2, R, 14, 15, 'plank');
  k.box(L + 1, 3.8, 5, L + 6, 7.4, 11, 'crate' in k.P.m ? 'crate' : 'wood2'); k.box(9, 3.8, 5, 13, 6, 12, 'metal');
  if (!k.L) { k.box(1.4, 14, 1.4, 4.6, 15, 4.4, 'cast'); k.box(1.6, 15, 1.6, 4.4, 17, 2.4, 'cast'); k.box(1.6, 15, 3.4, 4.4, 17, 4.2, 'cast'); k.roll('z', -0.6, 1.6, 15.6, 3, 0.4, 'steel', { n: 6 }); k.box(1.8, 15.3, -0.7, 4.2, 15.9, -0.3, 'steel', { ghost: 1 }); }
  k.turned('y', 28, [10, 14, 8], () => { k.box(7, 14, 7.6, 12.4, 14.6, 8.4, 'wood'); k.box(12.2, 14, 6.6, 13.8, 15.2, 9.4, 'steel'); }); k.box(6, 14, 11.4, 8, 15.4, 13.4, enam('#a83a2c')); k.prism(12.6, 14, 12.8, 0.9, 0.9, 1.4, 'steel', { n: 6 });
});
def('vanity', (k) => {
  legs(k, 1.6, 7, 14.4, 15.4, 0, 7.6); k.box(1.4, 7.4, 6.8, 14.6, 10.8, 15.6, 'wood'); fronts(k, 1.6, 14.4, 6.8, [[7.6, 10.6, 'drawer', 2]]); board(k, 1, 10.8, 6.2, 15, 12, 16, { over: 0.2 });
  k.box(3.4, 12, 14.4, 12.6, 25 + k.c * 0.4, 15.6, k.c >= 3 ? 'trim' : 'wood'); k.front(4.2, 13, 11.8, 24 + k.c * 0.4, 14.36, 'mirror' in k.P.m ? 'mirror' : t('m_mirror', '#c4d6de', { g: 1 })); if (k.c >= 2) for (const x of [1.4, 12.8]) k.turned('y', x < 8 ? 24 : -24, [x < 8 ? 3.4 : 12.6, 12, 14.6], () => { k.box(x, 13.4, 14.2, x + 1.9, 22, 15, 'wood'); });
  bottle(k, 3.4, 12, 11.4, '#c05a8a', '#e6b0c8', 0.7, false); k.prism(6, 12, 9.6, 1.2, 1.2, 0.8, 'ceramic2', { n: 8 }); k.box(10.4, 12, 8.6, 13.2, 12.6, 9.6, 'trim'); k.box(8.2, 12, 11, 10.4, 13.8, 13, 'pillow');
});

// ================================================================================================ storage
def('wardrobe', (k) => { const H = 30.5; const z = carcass(k, 0.6, 0, 4, 15.4, H, 15.9, { tall: 1, crown: 1.4, feet: 2 }); fronts(k, 1, 15, z, [[2.4, 7.6, 'drawer', k.c >= 1 ? 2 : 1], [7.6, H - 1.8, 'doors', 2]]); if (k.c === 0) k.turned('z', 3, [8, H, 8], () => k.box(3, H, 6, 11, H + 2.6, 13, 'cloth')); if (k.s === 'ashen') k.box(2, 12, z - 0.8, 7, 15, z - 0.5, 'tin'); });
def('dresser', (k) => { const z = carcass(k, 0.4, 0, 5, 15.6, 14, 15.9, { crown: 1.2, feet: 1.6 }); fronts(k, 0.8, 15.2, z, [[2, 6, 'drawer', 1], [6, 9.6, 'drawer', 1], [9.6, 12.6, 'drawer', 2]]); if (k.c >= 2) { k.box(2, 14, 7, 14, 14.12, 14, 'cloth2', { ghost: 1 }); } });
def('cabinet', (k) => { const z = carcass(k, 1, 0, 6, 15, 28.5, 15.9, { tall: 1, crown: 1.3, feet: 1.6 }); fronts(k, 1.4, 14.6, z, [[2, 11.4, 'doors', 2], [11.4, 14.6, 'drawer', 2]]);
  k.box(1, 14.8, z - 0.8, 15, 15.6, z, 'wood2'); if (k.c >= 1 && k.s !== 'works') { k.front(1.8, 15.6, 14.2, 27, z - 0.05, t('m_wood', '#2a1e16'), [0, 0, 12, 11]); for (const y of [15.6, 21.2]) { if (y > 16) k.box(1.6, y - 0.5, z - 0.2, 14.4, y, z + 1, 'wood2'); k.at(0, 0, 0, () => { for (const x of [3.4, 6.4, 9.6, 12.6]) { if ((x + y) % 2 < 1) { k.prism(x, y, z - 1.2, 0.8, 1.2, 1.8, 'ceramic', { n: 6 }); } else k.roll('z', z - 0.6, z - 0.2, y + 2, x, 1.9, 'ceramic', { n: 8 }); } }); } fronts(k, 1.4, 14.6, z - 2.2, [[15.6, 27.1, 'glass', 2]]); k.box(1, 15.6, z - 2.4, 1.5, 27.2, z, 'wood'); k.box(14.5, 15.6, z - 2.4, 15, 27.2, z, 'wood'); k.box(1, 26.6, z - 2.6, 15, 27.4, z, 'wood'); } else fronts(k, 1.4, 14.6, z, [[15.6, 27.1, 'doors', 2]]); });
function shelfCase(k, H, rows, fill, o = {}) {
  const L = k.L ? 0 : 0.2, R = k.R ? 16 : 15.8, z0 = o.z0 ?? 7.4, back = o.back || (k.s === 'works' ? 'chitin' : 'wood2');
  k.box(L, 0, 15.2, R, H, 16, back); const w = k.s === 'meridian' ? 0.6 : 1.1;
  if (!k.L) k.box(L, 0, z0, L + w, H, 15.2, k.s === 'works' ? 'bone' : 'wood'); if (!k.R) k.box(R - w, 0, z0, R, H, 15.2, k.s === 'works' ? 'bone' : 'wood'); if (k.L || k.R) { if (k.L) k.box(0, 0, z0, w * 0.5, H, 15.2, 'wood'); if (k.R) k.box(16 - w * 0.5, 0, z0, 16, H, 15.2, 'wood'); }
  const a = k.L ? w * 0.5 : L + w, b = k.R ? 16 - w * 0.5 : R - w, base = 1.6, step = (H - base - 1.2) / rows;
  k.box(a, 0, z0 + 0.4, b, base, 15.2, 'wood2');
  for (let i = 0; i < rows; i++) { const y = base + i * step; if (i) k.box(a, y - 0.8, z0 + 0.2, b, y, 15.2, 'wood'); fill(a + 0.1, b - 0.1, y, z0 + 0.6, 15.1, step - 1.2, i); }
  const e = 0.5; k.box(L - (k.L ? 0 : e), H - 1.2, z0 - e, R + (k.R ? 0 : e), H, 16, k.s === 'aurelian' || k.s === 'stone' ? 'stone' : 'wood'); if (k.c >= 3) k.box(L - (k.L ? 0 : e * 1.3), H - 1.6, z0 - e * 1.3, R + (k.R ? 0 : e * 1.3), H - 1.2, 16, 'trim');
  if (k.s === 'neo' && k.c >= 2) k.box(a, H - 1.5, z0, b, H - 1.2, z0 + 0.4, 'glow', { ghost: 1 });
}
def('bookcase', (k) => { shelfCase(k, 32, 4, (a, b, y, z0, z1, h, i) => { if (k.c === 0 && i === 2) { bookpile(k, 5, y, 11, 2); jar(k, 11, y, 11, '#a8743a', 1); } else if (i === 1 && k.v % 3 === 1 && !k.L) { bookrow(k, a, a + 7.4, y, z0, z1, Math.min(h, 6)); k.prism(a + 10.4, y, 11, 1.2, 2, 3.4, 'ceramic2', { n: 8 }); k.cross(a + 10.4, 11, 4.4, y + 3, y + 6, 'leaf'); } else bookrow(k, a, b, y, z0, z1, Math.min(h, 6.2)); }); });
def('low_bookcase', (k) => { shelfCase(k, 15, 2, (a, b, y, z0, z1, h) => bookrow(k, a, b, y, z0, z1, Math.min(h, 5.4))); });
def('wall_shelf', (k) => { // vt goods: plain fittings
  k.box(0, 7.2, 9.6, 16, 8.2, 16, 'wood'); for (const x of [2, 13]) { k.box(x, 4, 15, x + 1, 7.2, 16, 'wood2'); k.rod([x + 0.5, 4.4, 15.4], [x + 0.5, 7, 10.8], 0.8, 'wood2'); } goods(k, k.v, 0.6, 15.4, 8.2, 10, 15.6, 6);
});
def('wall_cabinet', (k) => { const L = k.L ? 0 : 0.4, R = k.R ? 16 : 15.6; k.box(L, 2, 9.4, R, 15, 16, k.s === 'meridian' ? 'white' : 'wood'); fronts(k, L + 0.3, R - 0.3, 9.4, k.c >= 2 ? [[2.4, 14, 'glass', 2]] : [[2.4, 14, 'doors', 2]]); k.box(L - (k.L ? 0 : 0.4), 14.4, 8.8, R + (k.R ? 0 : 0.4), 15.6, 16, k.c >= 2 ? 'trim' : 'wood2'); });

def('crate', (k) => {
  if (k.s === 'meridian' || k.s === 'neo') { const m = enam(k.s === 'neo' ? '#2a3a4a' : '#c8cdd2', 0.4); k.box(1, 0, 1, 15, 14, 15, m); for (const [x, z] of [[1, 1], [13.4, 1], [1, 13.4], [13.4, 13.4]]) k.box(x - 0.3, 0, z - 0.3, x + 1.9, 14.3, z + 1.9, 'metal'); k.front(4, 4, 12, 10, 0.95, t('d_hazard', OWN), [0, 0, 16, 12]); k.box(5, 11, 0.4, 11, 12, 1, 'black'); return; }
  k.box(1.6, 0.4, 1.6, 14.4, 13.4, 14.4, 'plank'); for (const y of [0, 12.2]) { k.box(1, y, 1, 15, y + 1.8, 1.8, 'wood'); k.box(1, y, 14.2, 15, y + 1.8, 15, 'wood'); k.box(1, y, 1.8, 1.8, y + 1.8, 14.2, 'wood'); k.box(14.2, y, 1.8, 15, y + 1.8, 14.2, 'wood'); }
  for (const [x, z] of [[1, 1], [13.2, 1], [1, 13.2], [13.2, 13.2]]) k.box(x - 0.1, 1.8, z - 0.1, x + 1.9, 12.2, z + 1.9, 'wood'); for (const z of [1.1, 14.3]) k.rod([2.8, 2.4, z + 0.3], [13.2, 11.8, z + 0.3], 1.2, 'wood2'); if (k.c >= 2) k.front(5.4, 5, 10.6, 9.6, 0.92, t('d_crest_' + (k.s === 'plain' ? 'hearth' : k.s), OWN));
});
def('cask', (k) => {
  if (k.s === 'ashen' || k.s === 'meridian') { k.prism(8, 0, 8, 5.6, 5.6, 15, k.s === 'ashen' ? 'rust' : enam('#2f6a9a'), { n: 12, top: 'cast' }); for (const y of [4.6, 9.8, 14.4]) k.prism(8, y, 8, 5.85, 5.85, 0.6, k.s === 'ashen' ? 'cast' : enam('#28587f'), { n: 12, ghost: 1 }); return; }
  k.prism(8, 0, 8, 4.8, 5.9, 4.4, 'plank', { n: 10 }); k.prism(8, 4.4, 8, 5.9, 5.9, 6.2, 'plank', { n: 10, nobase: 1, open: 1 }); k.prism(8, 10.6, 8, 5.9, 4.8, 4.4, 'plank', { n: 10, nobase: 1, open: 1 }); k.prism(8, 14.2, 8, 4.4, 4.4, 0.1, 'top', { n: 10, nobase: 1 }); for (const [y, r] of [[1, 5.15], [4.2, 6.05], [10, 6.05], [13.2, 5.2]]) k.prism(8, y, 8, r, r + (y < 4 ? 0.2 : y > 12 ? -0.2 : 0), 0.9, 'cast', { n: 10, open: 1, nobase: 1, ghost: 1 }); k.roll('z', 0.4, 2.4, 3, 8, 0.6, 'brass', { n: 6 });
});
def('trunk', (k) => {
  k.box(1, 0.6, 4.6, 15, 6.4, 13.8, k.c >= 2 ? t('m_leather', k.P.b.cloth[k.c], { g: 0.3 }) : 'plank'); k.roll('x', 1, 15, 6.4, 9.2, 4.5, k.c >= 2 ? t('m_leather', shade(k.P.b.cloth[k.c], 1.08), { g: 0.3 }) : 'plank', { n: 10 });
  for (const x of [2.4, 12.4]) { k.box(x, 0.4, 4.3, x + 1.2, 6.6, 14, 'trim'); k.roll('x', x, x + 1.2, 6.4, 9.2, 4.75, 'trim', { n: 10, ghost: 1 }); } k.box(0.7, 0, 4.3, 2, 1.4, 14.1, 'metal'); k.box(14, 0, 4.3, 15.3, 1.4, 14.1, 'metal'); k.box(7, 5, 3.9, 9, 7.6, 4.6, 'trim'); k.front(7.7, 5.6, 8.3, 6.6, 3.86, 'black');
});
def('sacks', (k) => { const m = 'sack'; const S = (x, z, r, h) => { k.prism(x, 0, z, r * 0.9, r * 1.08, h * 0.5, m, { n: 7 }); k.prism(x, h * 0.5, z, r * 1.08, r * 0.7, h * 0.4, m, { n: 7, nobase: 1 }); k.prism(x, h * 0.9, z, r * 0.4, r * 0.75, h * 0.16, m, { n: 6, nobase: 1, ghost: 1 }); k.prism(x, h * 0.86, z, r * 0.55, r * 0.5, 0.6, 'cord', { n: 6, ghost: 1 }); }; S(4.8, 5, 3.2, 8); S(11, 6, 3.5, 9.5); S(7.4, 11.4, 3.3, 8.6); if (k.v % 2) k.turned('x', 80, [12, 2, 12], () => S(12.4, 12, 2.4, 6)); });
def('basket', (k) => { k.prism(8, 0, 8, 3.9, 4.9, 7.6, 'wicker', { n: 10, open: 1 }); k.prism(8, 7, 8, 5.2, 5.2, 1, 'wicker', { n: 10, open: 1, nobase: 1 }); k.prism(8, 5.6, 8, 4.4, 4.4, 0.1, k.c >= 1 ? 'cloth2' : 'straw', { n: 10, nobase: 1 }); for (const a of [-1, 1]) k.rod([8 + a * 5, 7.4, 8], [8 + a * 3, 12.6, 8], 0.7, 'wicker'); k.rod([5, 12.6, 8], [11, 12.6, 8], 0.7, 'wicker'); });
def('urn', (k) => { const m = k.s === 'elder' || k.s === 'stone' ? 'stone' : k.c === 0 ? t('m_rough', '#9a5a3a') : 'ceramic'; k.prism(8, 0, 8, 2.6, 5, 5.4, m, { n: 10 }); k.prism(8, 5.4, 8, 5, 4.4, 3, m, { n: 10, nobase: 1, open: 1 }); k.prism(8, 8.4, 8, 4.4, 2.2, 2.8, m, { n: 10, nobase: 1, open: 1 }); k.prism(8, 11.2, 8, 2.2, 3, 1.8, m, { n: 10, nobase: 1 }); k.prism(8, 5.2, 8, 5.12, 5.12, 0.9, k.c >= 2 ? 'trim' : 'ceramic2', { n: 10, open: 1, nobase: 1, ghost: 1 }); if (k.c >= 1) k.prism(8, 13, 8, 2.6, 0.5, 1, 'wood', { n: 8 }); for (const a of [-1, 1]) { k.box(8 + a * 4.2 - 0.5, 8.2, 7.4, 8 + a * 4.2 + 0.5, 11.6, 8.6, m, { ghost: 1 }); k.box(Math.min(8 + a * 2.2, 8 + a * 4.7), 11, 7.4, Math.max(8 + a * 2.2, 8 + a * 4.7), 12, 8.6, m, { ghost: 1 }); } });
def('filing_cabinet', (k) => { const m = k.s === 'meridian' || k.s === 'neo' ? 'white' : k.s === 'ashen' ? 'rust' : enam({ iron: '#4c5a4e', hearth: '#6e6a58' }[k.s] || '#5a6068', 0.3), w = ['aurelian', 'sun', 'verdant', 'elder', 'frost', 'stone'].includes(k.s) ? 'wood' : m; k.box(2, 0, 4, 14, 22, 16, w); for (let i = 0; i < 4; i++) { const y = 0.8 + i * 5.3, out = k.c === 0 && i === 2 ? 3 : 0; k.box(2.6, y, 3.4 - out, 13.4, y + 4.8, 4 + (out ? 4 : 0), w); k.box(6.4, y + 1.2, 2.8 - out, 9.6, y + 1.9, 3.4 - out, 'trim', { ghost: 1 }); k.front(6.2, y + 2.7, 9.8, y + 4.1, 3.36 - out, 'page', [0, 0, 6, 3]); if (out) k.box(3, y + 4, 1.4, 13, y + 5.4, 6, 'page'); } });
def('locker', (k) => { const L = k.L ? 2 : 2, m = k.s === 'ashen' ? 'rust' : k.s === 'works' ? 'chitin' : enam({ meridian: '#7f98ac', neo: '#4a4560', iron: '#5a5248', frost: '#566878' }[k.s] || '#6a7a6a', 0.35); k.box(L, 0, 6, 14, 1.4, 16, 'black'); k.box(L, 1.4, 6, 14, 30, 16, m); k.box(2.5, 1.9, 5.5, 13.5, 29.4, 6, m); for (const y of [23.4, 25, 26.6, 5, 6.6]) k.front(4.6, y, 11.4, y + 0.7, 5.46, 'black'); k.box(11.4, 13, 4.8, 12.4, 16.4, 5.5, 'trim'); k.front(5.6, 19.6, 10.4, 21.6, 5.46, 'page', [0, 0, 6, 2]); if (k.c === 0) k.turned('z', 2, [2.5, 2, 5.5], () => k.box(4, 10, 5.2, 9, 12, 5.5, 'cloth2')); });
def('safe', (k) => { k.box(2, 0, 3.4, 14, 14, 15, 'cast'); k.box(2.7, 1.4, 2.7, 13.3, 13, 3.4, 'metal'); k.roll('z', 1.6, 2.7, 8, 6, 1.9, 'trim', { n: 10, near: t('d_dial', OWN) }); k.move('spinZ', [10.6, 7.6, 2], () => { for (let i = 0; i < 3; i++) k.turned('z', i * 60, [10.6, 7.6, 2], () => k.box(8.6, 7.3, 1.7, 12.6, 7.9, 2.3, 'brass')); }); k.roll('z', 1.9, 2.7, 7.6, 10.6, 0.8, 'brass', { n: 8 }); for (const y of [3, 11]) k.box(1.5, y, 3, 2.6, y + 1.6, 4.4, 'metal'); if (k.c >= 3) k.front(5, 10, 11, 12.4, 2.66, 'gold', [0, 0, 8, 3]); });
def('icebox', (k) => { const m = k.s === 'meridian' || k.s === 'neo' ? (k.c >= 3 ? 'steel' : 'white') : k.s === 'ashen' ? 'rust' : k.s === 'works' ? 'chitin' : null; if (m) { k.box(1.4, 0, 4, 14.6, 1.4, 15.6, 'black'); k.box(1, 1.4, 4, 15, 29, 16, m); k.box(1.2, 1.8, 3, 14.8, 17.6, 4, m); k.box(1.2, 18.1, 3, 14.8, 28.6, 4, m); k.box(2.2, 11, 2.2, 2.9, 16.6, 3, 'metal'); k.box(2.2, 19, 2.2, 2.9, 24, 3, 'metal'); k.box(5, 23, 2.8, 8.2, 26, 3, 'page', { uv: 'fit' }); k.box(9.4, 21.4, 2.8, 12, 24.4, 3, t('pic_' + (k.v % 24), OWN), { uv: 'fit' }); if (k.s === 'neo') k.front(10.6, 25.6, 13.6, 27.6, 2.96, lit('#7af0ff', 0.9)); return; } const z = carcass(k, 1, 0, 4.6, 15, 28.6, 15.9, { tall: 1, feet: 2, crown: 1.2 }); fronts(k, 1.4, 14.6, z, [[2.4, 14, 'doors', 1], [14, 27, 'doors', 1]]); for (const y of [4, 11.6, 16, 24.6]) k.box(1.2, y, z - 0.9, 4.6, y + 0.8, z - 0.5, 'trim', { ghost: 1 }); k.box(2, 28.6, 7, 14, 29.6, 14, 'metal'); });
def('larder', (k) => { shelfCase(k, 30, 4, (a, b, y, z0, z1, h, i) => goods(k, [k.v, 7, k.v, 26][i], a, b, y, z0, z1, h), { z0: 6.6 }); });

def('weapon_rack', (k) => {
  k.box(0.6, 10.8, 14.8, 15.4, 12, 16, 'wood'); k.box(0.6, 3, 14.8, 15.4, 4.2, 16, 'wood');
  const m = k.c >= 2 ? 'steel' : 'cast', g = k.c >= 3 ? 'gold' : 'trim'; const sword = (x) => { k.box(x - 0.35, 1, 14, x + 0.35, 10, 14.5, m); k.box(x - 1.4, 10, 13.8, x + 1.4, 10.8, 14.7, g); k.box(x - 0.35, 10.8, 13.9, x + 0.35, 13.4, 14.6, 'wood2'); k.prism(x, 13.4, 14.25, 0.7, 0.7, 0.9, g, { n: 6 }); };
  if (k.s === 'meridian' || k.s === 'ashen' || k.s === 'iron' || k.s === 'neo') { for (const x of [3, 7.6, 12.2]) { k.box(x - 0.6, 1, 13.6, x + 0.7, 5.6, 14.8, k.s === 'meridian' ? 'black' : 'wood'); k.box(x - 0.45, 5.6, 13.8, x + 0.45, 8.6, 14.7, 'cast'); k.box(x - 0.25, 8.6, 14, x + 0.25, 15, 14.5, 'cast'); } if (k.s === 'neo') k.box(1, 12.2, 14.4, 15, 12.6, 14.8, 'glow', { ghost: 1 }); return; }
  sword(3.2); if (k.s === 'verdant') { k.rod([8, 0.6, 14], [6.6, 4, 14.2], 0.7, 'wood'); k.rod([6.6, 4, 14.2], [6.6, 11, 14.2], 0.7, 'wood'); k.rod([6.6, 11, 14.2], [8, 15, 14], 0.7, 'wood'); k.rod([8, 0.8, 14], [8, 14.8, 14], 0.18, 'white'); } else { k.box(7.6, 0.4, 14, 8.4, 15.4, 14.8, 'wood'); k.box(8.4, 11, 13.9, 11, 15, 14.6, m); k.box(6, 12, 13.9, 7.6, 14, 14.6, m); }
  k.roll('z', 13.6, 14.8, 7.6, 12.6, 2.9, k.c >= 2 ? 'cloth' : 'wood', { n: 8, near: t('d_crest_' + (k.s === 'plain' ? 'hearth' : k.s), OWN) }); k.roll('z', 13.3, 14, 7.6, 12.6, 0.8, g, { n: 8, ghost: 1 });
});
def('tool_rack', (k) => {
  k.box(0.6, 1.4, 15.2, 15.4, 15, 16, 'plank'); k.box(0.4, 15, 14.8, 15.6, 15.8, 16, 'wood2'); const H = 'wood';
  k.box(2, 4, 14.4, 2.8, 12, 15, H); k.box(0.9, 11.6, 14.2, 3.9, 13.4, 15.2, 'steel'); k.box(5, 2.6, 14.5, 6.6, 9.6, 14.8, 'steel'); k.box(4.9, 9.6, 14.3, 6.7, 12.6, 15, H); k.rod([8, 3, 14.6], [9.6, 13, 14.6], 0.7, 'steel'); k.rod([10.4, 3, 14.6], [8.6, 13, 14.6], 0.7, 'steel'); k.box(12, 3, 14.5, 12.7, 10, 15, 'steel'); k.box(11.6, 10, 14.3, 13.1, 13.4, 15.1, enam('#a83a2c')); k.roll('z', 14.2, 15.2, 4.4, 14, 1.4, 'rust', { n: 8 }); k.roll('z', 14.1, 14.3, 4.4, 14, 0.7, 'plank', { n: 8, ghost: 1 });
});
export { shelfCase, worktop, plate, clear, mtl, heap };

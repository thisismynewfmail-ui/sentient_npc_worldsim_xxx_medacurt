// Small things that stand on other things: what is eaten and drunk, what a shop sells, books, plates (docs/kit.md).  Used by the
// pieces that ARE one of these (a dish on a table) and by those that show many (a baker's shelves, a handcart, a larder).
import { shade, mixc, rngOf } from './model.js';
import { tables } from './palette.js';

export const OWN = '#c8c8c8';                 // a texture shown in its own colours (TEXN: 200 is one)
const t = (tex, col, o) => [tex, col, o || {}];
export const enam = (c, g = 0.5) => t('m_enamel', c, { g });
export const glaz = (c, g = 0.6) => t('m_glaze', c, { g });
export const mtl = (c, g = 0.7) => t('m_metal', c, { g });
export const pan = (c) => t('m_wood', c);
export const crust = (c) => t('m_rough', c);
export const clear = (c = '#cfe6ee') => t('m_glass', c, { blend: 1, g: 1 });
export const liq = (c, o = {}) => t('m_liquid', c, { g: 0.8, ...o });
export const lit = (c, e = 1) => t('m_glow', c, { e });

const pick = (a, r) => a[Math.floor(r() * a.length) % a.length];
const HUES = ['#a8392f', '#2f5f8a', '#d2a23c', '#3f7a4c', '#7a3f6a', '#c9c2ae', '#2f3540', '#b5683a', '#4a8a8a', '#8a2a44'];

// ------------------------------------------------------------------------------------------------ crockery
export function plate(k, cx, y, cz, r, m = 'ceramic') { k.prism(cx, y, cz, r * 0.62, r, 0.7, m, { n: 8 }); k.prism(cx, y + 0.7, cz, r * 0.86, r * 0.86, 0.06, m, { n: 8, nobase: 1, ghost: 1, open: 1 }); }
export function bowl(k, cx, y, cz, r, h, m, fill) { k.prism(cx, y, cz, r * 0.55, r, h, m, { n: 8, open: 1 }); if (fill) k.prism(cx, y + h - 0.35, cz, r * 0.93, r * 0.93, 0.05, fill, { n: 8, nobase: 1, ghost: 1 }); }
export function steam(k, cx, y, cz, w = 3) { k.alive('waveX', [cx, y, cz], () => k.cross(cx, cz, w, y, y + 6, t('m_steam', '#ffffff', { blend: 1, two: 1, e: 0.12 }), [0, 0, 16, 16], { ghost: 1 })); }

export const DRINK_COL = { coffee: '#4a2a18', espresso: '#2e180e', latte: '#b98a5c', hot_cocoa: '#6a3a24', tea: '#a85a22', ale: '#d39a34', mead: '#e0b04a', wine: '#6a1428', cider: '#d8a040',
  spirits: '#c07a2c', juice: '#e88a2c', milk_bottle: '#f2efe6', bottled_tea: '#7a9a3a', water_flask: '#a9d3e0' };
export function drink(k, i, cx, y, cz) {
  const row = tables().drinks[i] || ['coffee', 'cup'], [item, shape] = row, c = DRINK_COL[item] || '#4a2a18', hot = ['coffee', 'espresso', 'latte', 'hot_cocoa', 'tea'].includes(item);
  const foam = item === 'latte' ? '#e6d3b4' : item === 'ale' || item === 'cider' ? '#f4ecd6' : item === 'hot_cocoa' ? '#efe2d0' : null;
  if (shape === 'cup') {
    const s = item === 'espresso' ? 0.78 : 1;
    k.prism(cx, y, cz, 1.8, 2.7, 0.45, 'ceramic', { n: 8 });
    k.prism(cx, y + 0.45, cz, 1.05 * s, 1.75 * s, 2.3 * s, 'ceramic', { n: 8, open: 1 });
    k.prism(cx, y + 0.45 + 1.95 * s, cz, 1.6 * s, 1.6 * s, 0.05, liq(foam || c), { n: 8, nobase: 1, ghost: 1 });
    k.box(cx + 1.6 * s, y + 0.9, cz - 0.25, cx + 2.6 * s, y + 0.45 + 1.8 * s, cz + 0.25, 'ceramic', { ghost: 1 });
    k.box(cx - 2.2, y + 0.45, cz - 1.7, cx - 0.2, y + 0.65, cz - 1.35, mtl('#c4c8cc'), { ghost: 1 });
  } else if (shape === 'mug') {
    k.prism(cx, y, cz, 1.7, 1.9, 3.6, 'ceramic', { n: 8, open: 1 });
    k.prism(cx, y + 3.2, cz, 1.75, 1.75, 0.05, liq(foam || c), { n: 8, nobase: 1, ghost: 1 });
    k.box(cx + 1.8, y + 0.8, cz - 0.3, cx + 2.9, y + 1.3, cz + 0.3, 'ceramic', { ghost: 1 }); k.box(cx + 2.4, y + 1.3, cz - 0.3, cx + 2.9, y + 2.7, cz + 0.3, 'ceramic', { ghost: 1 }); k.box(cx + 1.8, y + 2.7, cz - 0.3, cx + 2.9, y + 3.2, cz + 0.3, 'ceramic', { ghost: 1 });
    if (item === 'hot_cocoa') { k.box(cx - 0.9, y + 3.2, cz - 0.4, cx + 0.1, y + 3.9, cz + 0.6, enam('#fbf4ea', 0.1), { ghost: 1 }); }
  } else if (shape === 'tankard') {
    k.prism(cx, y, cz, 2.0, 1.75, 4.6, 'wood', { n: 8, open: 1 }); k.prism(cx, y + 0.7, cz, 2.12, 2.1, 0.55, 'trim', { n: 8, open: 1, nobase: 1, ghost: 1 }); k.prism(cx, y + 3.4, cz, 1.95, 1.92, 0.5, 'trim', { n: 8, open: 1, nobase: 1, ghost: 1 });
    k.prism(cx, y + 4.0, cz, 1.7, 1.9, 1.0, enam(foam || '#f4ecd6', 0.1), { n: 8, nobase: 1, ghost: 1 });
    k.box(cx + 1.8, y + 1, cz - 0.35, cx + 3.2, y + 1.7, cz + 0.35, 'wood2', { ghost: 1 }); k.box(cx + 2.6, y + 1.7, cz - 0.35, cx + 3.2, y + 3.4, cz + 0.35, 'wood2', { ghost: 1 }); k.box(cx + 1.8, y + 3.4, cz - 0.35, cx + 3.2, y + 4, cz + 0.35, 'wood2', { ghost: 1 });
  } else if (shape === 'goblet') {
    k.prism(cx, y, cz, 1.5, 0.5, 0.5, 'trim', { n: 8 }); k.prism(cx, y + 0.5, cz, 0.3, 0.3, 1.8, 'trim', { n: 6 });
    k.prism(cx, y + 2.3, cz, 0.7, 1.6, 2.4, k.c >= 2 ? clear('#e6eef2') : 'trim', { n: 8, open: 1 }); k.prism(cx, y + 2.4, cz, 0.6, 1.35, 1.7, liq(c), { n: 8, ghost: 1 });
  } else if (shape === 'tumbler') {
    k.prism(cx, y, cz, 1.4, 1.6, 2.8, clear('#e6eef2'), { n: 8, open: 1 }); k.prism(cx, y + 0.3, cz, 1.2, 1.35, 1.5, liq(c), { n: 8, ghost: 1 }); k.box(cx - 0.7, y + 1.2, cz - 0.6, cx + 0.4, y + 2.2, cz + 0.4, clear('#f4fbff'), { ghost: 1 });
  } else if (shape === 'glass') {
    k.prism(cx, y, cz, 1.25, 1.6, 4.2, clear('#e6f2f6'), { n: 8, open: 1 }); k.prism(cx, y + 0.3, cz, 1.05, 1.35, 3.1, liq(c, { blend: item === 'water_flask' ? 1 : 0 }), { n: 8, ghost: 1 });
    if (item === 'juice') { k.box(cx + 0.9, y + 3.4, cz - 0.2, cx + 1.4, y + 6, cz + 0.2, enam('#d84a5a'), { ghost: 1 }); }
  } else { bottle(k, cx, y, cz, c, item === 'milk_bottle' ? '#e8f0ee' : '#8ab06a', 1.15); }
  if (hot && k.kind === 'drink') steam(k, cx, y + 2.6, cz, 2.6);
}
export function bottle(k, cx, y, cz, c, glassc = '#7aa06a', s = 1, label = true) {
  k.prism(cx, y, cz, 1.15 * s, 1.15 * s, 3.2 * s, liq(mixc(c, glassc, 0.35)), { n: 6 }); k.prism(cx, y + 3.2 * s, cz, 1.15 * s, 0.45 * s, 1 * s, clear(glassc), { n: 6, nobase: 1, open: 1, ghost: 1 });
  k.prism(cx, y + 4.2 * s, cz, 0.45 * s, 0.45 * s, 1.1 * s, enam(shade(glassc, 0.8)), { n: 6, nobase: 1, ghost: 1 });
  if (label) k.front(cx - 0.66 * s, y + 0.9 * s, cx + 0.66 * s, y + 2.4 * s, cz - 1.19 * s, t('d_label', OWN));
}

// ------------------------------------------------------------------------------------------------ food
export const FOOD_COL = { bread: '#c68a45', rye_bread: '#7a4a28', sweet_roll: '#d49a55', croissant: '#c98c3e', muffin: '#a86a38', apple_pie: '#d2a050', meat_pie: '#b0763a', cake: '#f2dfe0', stew: '#8a4a28',
  mushroom_soup: '#b09a78', porridge: '#d8c8a0', ramen: '#d09040', cheese_wheel: '#e6b840', butter: '#f0dc80', apple: '#c03028', pear: '#a8b040', grapes: '#6a3a80', berries: '#7a2050', melon_slice: '#e05a50',
  baked_potato: '#b08a50', cooked_meat: '#8a4a30', cooked_fish: '#8f9fa6', sausage: '#9a4a34', boiled_egg: '#f0e8d8', onigiri: '#f2f2ec', toast: '#c89050', honey_jar: '#e0a030', canned_beans: '#b04030',
  instant_noodles: '#e0a040', ration: '#7a7a58', ration_paste: '#8a8a80', burnt_toast: '#2a201a' };
export function loaf(k, x, y, z, w, d, h, c) { k.box(x, y, z, x + w, y + h * 0.65, z + d, crust(shade(c, 0.86))); k.box(x + w * 0.07, y + h * 0.65, z + d * 0.12, x + w * 0.93, y + h, z + d * 0.88, crust(c), { ghost: 1 }); for (let i = 1; i < 4; i++) k.box(x + (w * i) / 4 - 0.25, y + h, z + d * 0.2, x + (w * i) / 4 + 0.15, y + h + 0.12, z + d * 0.8, crust(mixc(c, '#f0dcb0', 0.6)), { ghost: 1, skip: 'd' }); }
export function fruitball(k, x, y, z, r, c, stalk = true) { k.prism(x, y, z, r * 0.7, r, r * 0.8, enam(c, 0.45), { n: 6 }); k.prism(x, y + r * 0.8, z, r, r * 0.55, r * 0.75, enam(shade(c, 1.12), 0.45), { n: 6, nobase: 1, ghost: 1 }); if (stalk) k.box(x - 0.12, y + r * 1.5, z - 0.12, x + 0.12, y + r * 1.5 + 0.6, z + 0.12, 'wood2', { ghost: 1 }); }
export function fish(k, x, y, z, len, c, o = {}) { // lying along x, its head to the left
  const h = len * 0.26; k.roll('x', x + len * 0.12, x + len * 0.5, y + h * 0.5, z, h * 0.38, enam(c, 0.7), { n: 6, r1: h * 0.5, off: 0.5 }); k.roll('x', x + len * 0.5, x + len * 0.84, y + h * 0.5, z, h * 0.5, enam(c, 0.7), { n: 6, r1: h * 0.14, off: 0.5 });
  k.roll('x', x, x + len * 0.12, y + h * 0.5, z, h * 0.12, enam(shade(c, 0.8), 0.7), { n: 6, r1: h * 0.38 });
  k.box(x + len * 0.84, y + h * 0.05, z - 0.15, x + len, y + h * 0.95, z + 0.15, enam(shade(c, 0.75)), { ghost: 1 }); if (!o.plain) k.box(x + len * 0.09, y + h * 0.55, z - h * 0.36, x + len * 0.13, y + h * 0.75, z - h * 0.3, enam('#16161a'), { ghost: 1 });
}
export function food(k, i, cx, y, cz) {
  const row = tables().foods[i] || ['bread', 'loaf'], [item, shape] = row, c = FOOD_COL[item] || '#b08040', r = k.rand;
  const metalPlate = k.s === 'meridian' ? 'ceramic' : 'ceramic';
  switch (shape) {
    case 'loaf': k.box(cx - 5, y, cz - 3, cx + 5, y + 0.7, cz + 3, 'wood', { }); loaf(k, cx - 4.2, y + 0.7, cz - 1.7, 6.2, 3.4, 3, c); k.box(cx + 2.4, y + 0.7, cz - 1.6, cx + 2.9, y + 3.4, cz + 1.6, crust(mixc(c, '#f4e4c0', 0.7))); k.turned('z', -62, [cx + 3, y + 0.8, cz], () => k.box(cx + 3, y + 0.8, cz - 1.6, cx + 3.5, y + 3.4, cz + 1.6, crust(mixc(c, '#f4e4c0', 0.7)), { ghost: 1 })); break;
    case 'buns': plate(k, cx, y, cz, 4.4, metalPlate); for (const [dx, dz] of [[-1.7, -1], [1.7, -0.9], [0, 1.7]]) {
      if (item === 'croissant') { k.turned('y', dx * 20, [cx + dx, y, cz + dz], () => { k.roll('x', cx + dx - 1.9, cx + dx - 0.6, y + 1.4, cz + dz, 0.35, crust(shade(c, 0.85)), { n: 6, r1: 0.85, ghost: 1 }); k.roll('x', cx + dx - 0.6, cx + dx + 0.6, y + 1.5, cz + dz, 0.95, crust(c), { n: 6 }); k.roll('x', cx + dx + 0.6, cx + dx + 1.9, y + 1.4, cz + dz, 0.85, crust(shade(c, 0.85)), { n: 6, r1: 0.35, ghost: 1 }); }); }
      else if (item === 'muffin') { k.prism(cx + dx, y + 0.7, cz + dz, 0.95, 1.3, 1.5, t('m_pleat', '#d8c49a'), { n: 8 }); k.prism(cx + dx, y + 2.2, cz + dz, 1.6, 0.9, 1.1, crust(c), { n: 8, ghost: 1 }); k.box(cx + dx - 0.3, y + 3.3, cz + dz - 0.3, cx + dx + 0.3, y + 3.7, cz + dz + 0.3, enam('#5a2a5a'), { ghost: 1 }); }
      else { k.prism(cx + dx, y + 0.7, cz + dz, 1.55, 1.6, 0.9, crust(c), { n: 8 }); k.prism(cx + dx, y + 1.6, cz + dz, 1.5, 0.8, 0.7, enam('#f4e6cc', 0.5), { n: 8, nobase: 1, ghost: 1 }); }
    } break;
    case 'pie': k.prism(cx, y, cz, 3.2, 4.1, 1.7, 'ceramic', { n: 10 }); k.prism(cx, y + 1.7, cz, 4.3, 3.8, 0.7, crust(c), { n: 10, nobase: 1, ghost: 1 }); for (const a of [-1.6, 0, 1.6]) { k.box(cx + a - 0.3, y + 2.4, cz - 2.8, cx + a + 0.3, y + 2.62, cz + 2.8, crust(shade(c, 1.15)), { ghost: 1, skip: 'd' }); k.box(cx - 2.8, y + 2.42, cz + a - 0.3, cx + 2.8, y + 2.6, cz + a + 0.3, crust(shade(c, 1.08)), { ghost: 1, skip: 'd' }); } steam(k, cx, y + 2.6, cz, 3); break;
    case 'cake': k.prism(cx, y, cz, 1.6, 0.6, 1.4, 'ceramic', { n: 8 }); k.prism(cx, y + 1.4, cz, 4.4, 4.6, 0.4, 'ceramic', { n: 10 }); k.prism(cx, y + 1.8, cz, 3.6, 3.6, 1.4, crust('#8a5230'), { n: 10 }); k.prism(cx, y + 3.2, cz, 3.65, 3.65, 0.4, enam('#c43a4c', 0.3), { n: 10, ghost: 1 }); k.prism(cx, y + 3.6, cz, 3.6, 3.5, 1.4, enam(c, 0.25), { n: 10 }); for (let j = 0; j < 6; j++) { const a = j * 1.047; k.box(cx + Math.sin(a) * 2.6 - 0.4, y + 5, cz + Math.cos(a) * 2.6 - 0.4, cx + Math.sin(a) * 2.6 + 0.4, y + 5.7, cz + Math.cos(a) * 2.6 + 0.4, enam('#c8263a'), { ghost: 1, skip: 'd' }); } break;
    case 'bowl': bowl(k, cx, y, cz, 3.4, 2.6, 'ceramic', liq(c)); { const bits = { stew: ['#d8863a', '#6a8a3a', '#6a3420'], mushroom_soup: ['#8a6a48', '#e8dcc4'], porridge: ['#8a2a4a', '#5a3a7a'], ramen: ['#f2e2b0', '#f6f0e2', '#3a5a34', '#c85a4a'], berries: ['#8a1f4a', '#3a2a6a', '#c0304a'] }[item] || ['#c0a060'];
      for (let j = 0; j < 7; j++) { const a = j * 2.4, q = 0.6 + (j % 3) * 0.85; k.box(cx + Math.sin(a) * q - 0.45, y + 2.2, cz + Math.cos(a) * q - 0.45, cx + Math.sin(a) * q + 0.45, y + 2.75 + (j % 2) * 0.3, cz + Math.cos(a) * q + 0.45, enam(bits[j % bits.length], 0.3), { ghost: 1, skip: 'd' }); }
      if (item === 'ramen') { k.rod([cx - 3.4, y + 2.9, cz + 1.2], [cx + 4.6, y + 3.6, cz + 0.4], 0.3, 'wood2'); k.rod([cx - 3.2, y + 2.9, cz + 1.9], [cx + 4.8, y + 3.6, cz + 1.2], 0.3, 'wood2'); } else if (item !== 'berries') k.rod([cx + 0.6, y + 2.2, cz - 0.6], [cx + 4.4, y + 4.2, cz - 1.8], 0.4, mtl('#c4c8cc'));
      if (item !== 'berries') steam(k, cx, y + 2.8, cz, 3); } break;
    case 'cheese': k.box(cx - 5, y, cz - 3.6, cx + 5, y + 0.7, cz + 3.6, 'wood'); k.prism(cx - 1.2, y + 0.7, cz, 3.1, 3.1, 2.1, t('m_wax', '#c8782c', { g: 0.4 }), { n: 10, top: t('m_wax', c) }); k.box(cx + 2.4, y + 0.7, cz - 1.4, cx + 4.4, y + 2.6, cz + 1, t('m_wax', c)); k.box(cx + 2.35, y + 1.6, cz - 0.6, cx + 2.4, y + 2.1, cz, enam('#b98a22'), { ghost: 1 }); break;
    case 'plate': plate(k, cx, y, cz, 4.2, metalPlate); y += 0.72; if (item === 'butter') k.box(cx - 1.8, y, cz - 1, cx + 1.8, y + 1.5, cz + 1, t('m_wax', c)); else if (item === 'melon_slice') for (const a of [-1.5, 0.2, 1.9]) k.turned('z', 24, [cx + a, y, cz], () => { k.box(cx + a - 0.5, y, cz - 2.1, cx + a + 0.5, y + 1.8, cz + 2.1, enam(c, 0.4)); k.box(cx + a - 0.5, y - 0.1, cz - 2.3, cx + a + 0.5, y + 0.35, cz + 2.3, enam('#4a8a44'), { ghost: 1 }); });
      else if (item === 'baked_potato') { k.box(cx - 2.2, y, cz - 1.4, cx + 2.2, y + 1.9, cz + 1.4, crust(c)); k.box(cx - 1.4, y + 1.9, cz - 0.4, cx + 1.4, y + 2.1, cz + 0.4, enam('#f4e8b8'), { ghost: 1 }); } else if (item === 'sausage') for (const a of [-1.4, 0, 1.4]) k.roll('x', cx - 2.4, cx + 2.4, y + 0.6, cz + a, 0.6, enam(c), { n: 6 });
      else if (item === 'boiled_egg') { k.prism(cx, y, cz, 0.8, 1, 0.8, 'ceramic2', { n: 6 }); k.prism(cx, y + 0.8, cz, 1.0, 1.1, 1.0, enam(c, 0.3), { n: 8, ghost: 1 }); k.prism(cx, y + 1.8, cz, 1.1, 0.4, 1.0, enam(c, 0.3), { n: 8, nobase: 1, ghost: 1 }); k.box(cx - 3, y, cz + 1.2, cx - 1.4, y + 0.6, cz + 2.8, crust('#c89050')); }
      else if (item === 'onigiri') for (const [dx, dz] of [[-1.6, 0.6], [1.5, -0.6]]) { k.box(cx + dx - 1.5, y, cz + dz - 0.7, cx + dx + 1.5, y + 1.1, cz + dz + 0.7, crust(c)); k.box(cx + dx - 0.9, y + 1.1, cz + dz - 0.7, cx + dx + 0.9, y + 2, cz + dz + 0.7, crust(c)); k.box(cx + dx - 0.5, y + 2, cz + dz - 0.7, cx + dx + 0.5, y + 2.6, cz + dz + 0.7, crust(c), { ghost: 1 }); k.box(cx + dx - 0.6, y - 0.02, cz + dz - 0.76, cx + dx + 0.6, y + 1.2, cz + dz + 0.76, enam('#1c2a22', 0.2), { ghost: 1 }); }
      else { for (const [a, b] of [[0, 0], [0.5, 0.5]]) k.box(cx - 1.9 + a, y + b * 1.3, cz - 1.8, cx + 1.7 + a, y + b * 1.3 + 0.6, cz + 1.8, crust(c)); if (item === 'toast') k.box(cx - 0.4, y + 1.25, cz - 0.6, cx + 0.8, y + 1.6, cz + 0.6, t('m_wax', '#f0dc80'), { ghost: 1 }); } break;
    case 'fruit': plate(k, cx, y, cz, 3.8, metalPlate); if (item === 'grapes') { for (let j = 0; j < 11; j++) { const a = j * 2.4, q = Math.sqrt(j) * 0.75; k.prism(cx + Math.sin(a) * q, y + 0.7 + (j < 5 ? 0.9 : 0), cz + Math.cos(a) * q, 0.5, 0.55, 0.95, enam(shade(c, 0.85 + r() * 0.4), 0.5), { n: 5, ghost: 1 }); } k.rod([cx, y + 2.4, cz], [cx + 1.6, y + 3.4, cz + 0.6], 0.3, 'wood2'); } else { for (const [dx, dz] of [[-1.3, -0.7], [1.3, -0.5], [0, 1.3]]) fruitball(k, cx + dx, y + 0.7, cz + dz, 1.35, shade(c, 0.9 + r() * 0.25)); fruitball(k, cx, y + 2.6, cz + 0.1, 1.3, c); } break;
    case 'roast': k.prism(cx, y, cz, 3.8, 5, 0.8, 'metal', { n: 8 }); k.box(cx - 2.8, y + 0.8, cz - 1.8, cx + 2.4, y + 3.4, cz + 1.8, crust(c)); k.box(cx - 2.2, y + 3.4, cz - 1.3, cx + 1.8, y + 4.1, cz + 1.3, crust(shade(c, 1.15)), { ghost: 1 }); k.rod([cx + 2.2, y + 2, cz], [cx + 4.4, y + 3, cz], 0.7, 'bone'); for (const [dx, dz, q] of [[-3.6, 1.4, '#d8863a'], [-3.2, -1.8, '#5a8a3a'], [3, 2.1, '#d8863a'], [3.2, -1.9, '#d8c070']]) k.box(cx + dx - 0.6, y + 0.8, cz + dz - 0.5, cx + dx + 0.6, y + 1.7, cz + dz + 0.5, enam(q, 0.2), { ghost: 1 }); steam(k, cx, y + 4, cz, 4); break;
    case 'fish': k.prism(cx, y, cz, 3.6, 4.8, 0.7, 'ceramic', { n: 8 }); fish(k, cx - 4.4, y + 0.7, cz, 8.8, c); k.prism(cx + 2, y + 0.7, cz + 2, 0.9, 0.9, 0.3, enam('#e8d040'), { n: 8, ghost: 1 }); break;
    case 'jar': jar(k, cx, y, cz, c, 1.5); k.rod([cx + 2, y + 0.2, cz], [cx + 4.4, y + 0.4, cz + 2], 0.5, 'wood'); break;
    default: tin(k, cx, y, cz, c, 1.45); k.box(cx + 1.9, y, cz - 1.6, cx + 3.9, y + 0.4, cz - 1.2, mtl('#c4c8cc'), { ghost: 1 });
  }
}
export function jar(k, cx, y, cz, c, s = 1) { k.prism(cx, y, cz, 1.3 * s, 1.3 * s, 2.4 * s, liq(c), { n: 8 }); k.prism(cx, y + 2.4 * s, cz, 1.1 * s, 1.1 * s, 0.5 * s, 'trim', { n: 8, nobase: 1, ghost: 1 }); k.front(cx - 0.7 * s, y + 0.5 * s, cx + 0.7 * s, y + 1.8 * s, cz - 1.34 * s, t('d_label', OWN)); }
export function tin(k, cx, y, cz, c, s = 1) { k.prism(cx, y, cz, 1.2 * s, 1.2 * s, 2.6 * s, enam(c), { n: 8, top: mtl('#c2c6ca') }); k.prism(cx, y + 0.8 * s, cz, 1.23 * s, 1.23 * s, 0.9 * s, enam('#efe8d4', 0.3), { n: 8, nobase: 1, open: 1, ghost: 1 }); }

// ------------------------------------------------------------------------------------------------ books
export function bookrow(k, x0, x1, y, z0, z1, h, o = {}) { // books of many sizes, standing (their spines to the front)
  const r = k.rand; let x = x0;
  const cols = o.cols || (k.s === 'aurelian' ? ['#7a2430', '#2f4a3a', '#3a2a5a', '#8a5a24', '#1f3550', '#5a1f2a'] : k.s === 'meridian' ? ['#d8dade', '#3a5a7a', '#c44a3a', '#2f3338', '#d8a83c', '#5a8a7a'] : k.s === 'works' ? ['#2a2422', '#3a2a28', '#1f2426', '#4a3a30'] : k.s === 'elder' ? ['#2a5a5a', '#8a7a4a', '#d8d0b0', '#3a4a7a'] : HUES);
  while (x < x1 - 0.7) {
    const w = 0.9 + r() * 1.3, hh = h * (0.68 + r() * 0.3), gap = r() < (k.c === 0 ? 0.3 : 0.08);
    if (x + w > x1) break;
    if (gap) { x += 1 + r() * 1.4; continue; }
    const c = pick(cols, r), d = z0 + 0.3 + r() * 0.7;
    if (r() < 0.07 && x + 2.6 < x1) k.turned('z', -13, [x, y, z0], () => k.box(x + 0.2, y, d, x + 0.2 + w, y + hh * 0.95, z1, t('d_spine', c), { uv: { n: [0, 0, 16, 16] }, tex: { u: 'page' }, skip: 'ds', ghost: 1 }));
    else k.box(x, y, d, x + w, y + hh, z1, t('d_spine', c), { uv: { n: [0, 0, 16, 16] }, tex: { u: 'page' }, skip: 'ds', ghost: 1 });
    x += w + 0.08 + (r() < 0.07 ? 1.4 : 0);
  }
  if (!o.noshade) k._solid(x0, y, z0 + 0.8, x1, y + h * 0.8, z1);
}
export function bookpile(k, cx, y, cz, n, o = {}) {
  const r = k.rand, cols = o.cols || HUES;
  for (let i = 0; i < n; i++) { const w = 3 + r() * 1.6, d = 2.1 + r() * 0.8, h = 0.7 + r() * 0.5, c = pick(cols, r); k.turned('y', (r() - 0.5) * 50, [cx, y, cz], () => { k.box(cx - w / 2, y, cz - d / 2, cx + w / 2, y + h, cz + d / 2, t('m_leather', c)); k.box(cx - w / 2 + 0.2, y + 0.16, cz - d / 2 - 0.02, cx + w / 2 + 0.02, y + h - 0.16, cz + d / 2 + 0.02, 'page', { skip: 'du', ghost: 1 }); }); y += h; }
  return y;
}

// ------------------------------------------------------------------------------------------------ goods: what a shelf shows.  [width, fn(k, x, y, z, room, r)]: x its middle, z its middle
const VEG = ['#d8762c', '#6a9a3a', '#e8e0d0', '#b03a50', '#8a5a9a', '#c8a03a'];
const FRUIT = ['#c03028', '#e0a030', '#e07a2c', '#a8b040', '#8a2a5a', '#e8d048'];
const hand = (k, x, y, z, c, s = 1) => { // an android's hand, palm up
  k.box(x - 0.9 * s, y, z - 0.9 * s, x + 0.9 * s, y + 0.7 * s, z + 0.9 * s, enam(c, 0.6)); for (let i = 0; i < 4; i++) k.box(x - 0.9 * s + i * 0.48 * s, y + 0.1 * s, z - 2.1 * s, x - 0.55 * s + i * 0.48 * s, y + 0.55 * s, z - 0.9 * s, enam(shade(c, 0.92), 0.6), { ghost: 1 }); k.box(x + 0.9 * s, y + 0.1 * s, z - 0.7 * s, x + 1.5 * s, y + 0.5 * s, z - 0.25 * s, enam(c, 0.6), { ghost: 1 });
};
export function arm(k, x, y, z, len, c, o = {}) { // an android's arm lying along x, hand to the left
  const s = len / 9;
  if (o.lite) { k.box(x + len * 0.55, y + 0.1 * s, z - 0.9 * s, x + len * 0.94, y + 1.9 * s, z + 0.9 * s, enam(c, 0.6)); k.box(x + len * 0.46, y + 0.3 * s, z - 0.6 * s, x + len * 0.55, y + 1.7 * s, z + 0.6 * s, 'steel', { skip: 'we' }); k.box(x + len * 0.18, y + 0.3 * s, z - 0.7 * s, x + len * 0.46, y + 1.7 * s, z + 0.7 * s, enam(shade(c, 0.93), 0.6)); for (let i = 0; i < 3; i++) k.box(x + (i % 2 ? 0 : 0.4) * s, y + 0.6 * s, z - 0.75 * s + i * 0.52 * s, x + len * 0.18, y + 1 * s, z - 0.4 * s + i * 0.52 * s, enam(c, 0.6), { ghost: 1, skip: 'e' }); k.box(x + len * 0.94, y + 0.6 * s, z - 0.4 * s, x + len, y + 1.4 * s, z + 0.4 * s, 'copper', { ghost: 1, skip: 'w' }); return; } k.roll('x', x + len * 0.55, x + len * 0.92, y + 1 * s, z, 0.85 * s, enam(c, 0.6), { n: 6, r1: 1 * s }); k.prism(x + len * 0.52, y + 0.2 * s, z, 0.75 * s, 0.75 * s, 1.6 * s, 'steel', { n: 6 }); k.roll('x', x + len * 0.2, x + len * 0.5, y + 1 * s, z, 0.6 * s, enam(shade(c, 0.95), 0.6), { n: 6, r1: 0.85 * s }); k.box(x + len * 0.14, y + 0.5 * s, z - 0.7 * s, x + len * 0.2, y + 1.5 * s, z + 0.7 * s, 'steel');
  for (let i = 0; i < 4; i++) k.box(x + (i === 0 || i === 3 ? 0.4 : 0) * s, y + 0.6 * s, z - 0.75 * s + i * 0.4 * s, x + len * 0.14, y + 1 * s, z - 0.45 * s + i * 0.4 * s, enam(c, 0.6), { ghost: 1 });
  k.roll('x', x + len * 0.92, x + len * 0.97, y + 1 * s, z, 0.7 * s, 'copper', { n: 6 }); if (!o.clean) for (const d of [-0.4, 0.1, 0.5]) k.rod([x + len * 0.97, y + 1 * s, z + d * s], [x + len * 1.08, y + (0.4 + d) * s, z + d * 1.8 * s], 0.22 * s, enam(d < 0 ? '#b03030' : d < 0.3 ? '#3050a0' : '#d0b040'));
}
const U = {
  bread: [4.4, (k, x, y, z, q, r) => loaf(k, x - 1.9, y, z - 2.4, 3.8, 4.8, Math.min(q, 2.8), pick(['#c68a45', '#b0743a', '#7a4a28', '#d49a55'], r))],
  vegetables: [2.5, (k, x, y, z, q, r) => { for (const dz of [-2.2, 0.2, 2.4]) { const c = pick(VEG, r), h = 1.3 + r(); if (c === '#d8762c') k.roll('z', z + dz - 1.2, z + dz + 1.2, y + 0.6, x, 0.25, enam(c, 0.2), { n: 5, r1: 0.7, ghost: 1 }); else { k.prism(x + (r() - 0.5) * 0.6, y, z + dz, 0.95, 1.15, h, enam(shade(c, 0.85 + r() * 0.3), 0.2), { n: 6, ghost: 1 }); if (c === '#e8e0d0' || c === '#b03a50') k.box(x - 0.4, y + h, z + dz - 0.4, x + 0.4, y + h + 1, z + dz + 0.4, 'leaf', { ghost: 1 }); } } }],
  fruit: [2.5, (k, x, y, z, q, r) => { const c = pick(FRUIT, r); for (const dz of [-2.3, 0, 2.3]) fruitball(k, x, y, z + dz, 1.12, shade(c, 0.88 + r() * 0.25), false); if (q > 3.4) fruitball(k, x + 0.6, y + 1.6, z - 1, 1.1, shade(c, 1.05), false); }],
  fish: [3.4, (k, x, y, z, q, r) => k.turned('y', 82 + r() * 14, [x, y, z], () => fish(k, x - 3.2, y, z, 6.4, pick(['#8f9fa6', '#c08a7a', '#6a7a88', '#a8a890'], r)))],
  meat: [4.6, (k, x, y, z, q, r) => { if (r() < 0.4) { for (const d of [-1, 0.2, 1.4]) k.roll('z', z - 2.2, z + 2, y + 0.6, x + d, 0.58, enam('#8a3a30', 0.4), { n: 6 }); } else { const c = pick(['#a83a38', '#8a2a2e', '#b8564c'], r); k.box(x - 2, y, z - 1.8, x + 1.8, y + 1.4, z + 1.8, t('m_sinew', c, { g: 0.4 })); k.box(x - 2.1, y + 0.1, z - 1.9, x - 1.6, y + 1.5, z + 1.9, enam('#ecd8c8', 0.4), { ghost: 1 }); k.box(x + 0.6, y + 1.4, z - 0.6, x + 1.4, y + 1.6, z + 0.2, 'bone', { ghost: 1 }); } }],
  cheese: [4.8, (k, x, y, z, q, r) => { const c = pick(['#e6b840', '#f0dc90', '#c8782c', '#d8c8a0'], r); k.prism(x, y, z, 2.1, 2.1, 1.7, t('m_wax', c, { g: 0.3 }), { n: 8 }); if (q > 4 && r() < 0.7) k.prism(x + 0.2, y + 1.7, z, 1.7, 1.7, 1.4, t('m_wax', shade(c, 0.85), { g: 0.3 }), { n: 8 }); }],
  sweets: [3.4, (k, x, y, z, q, r) => { const c = pick(['#e05a8a', '#5ac0d0', '#f0c040', '#8a5ad0', '#e0503a'], r); k.prism(x, y, z, 1.35, 1.35, 2.2, liq(c), { n: 6 }); k.prism(x, y + 2.2, z, 1.4, 0.6, 0.7, clear('#eef6fa'), { n: 6, nobase: 1, ghost: 1 }); k.box(x - 0.4, y + 2.9, z - 0.4, x + 0.4, y + 3.5, z + 0.4, 'trim', { ghost: 1 }); }],
  cans: [2.7, (k, x, y, z, q, r) => { const c = pick(['#b04030', '#3a6a9a', '#d8a83c', '#4a8a4a', '#8a8a80'], r); tin(k, x, y, z - 1.2, c, 0.95); if (q > 5.4) tin(k, x, y + 2.6, z - 1.1, c, 0.95); }],
  bottles: [2.6, (k, x, y, z, q, r) => { const g = pick(['#5a8a4a', '#8a5a2a', '#9ac0c8', '#3a4a6a', '#a83a3a'], r); bottle(k, x, y, z - 1, shade(g, 0.8), g, Math.min(1, q / 5.6)); }],
  jars: [3, (k, x, y, z, q, r) => jar(k, x, y, z - 1, pick(['#c8782c', '#8a2a3a', '#a8b040', '#e0b040', '#5a2a5a'], r), Math.min(1, q / 3.2))],
  cloth: [3.2, (k, x, y, z, q, r) => { const c = pick(HUES, r); k.roll('z', z - 3.2, z + 3, y + 1.3, x, 1.3, t(pick(['m_weave', 'm_stripe', 'm_damask', 'm_velvet'], r), c), { n: 8, near: t('m_wood', '#c8a878') }); if (q > 4.4) k.roll('z', z - 3, z + 3, y + 3.5, x + 0.9, 1.2, t('m_weave', pick(HUES, r)), { n: 8, near: t('m_wood', '#c8a878'), ghost: 1 }); }],
  books: [6, (k, x, y, z, q) => bookrow(k, x - 3, x + 3, y, z - 2.6, z + 3, Math.min(q, 5.6), { noshade: 1 })],
  tools: [2.8, (k, x, y, z, q, r) => { const j = Math.floor(r() * 4); if (j === 0) { k.box(x - 0.35, y, z - 0.4, x + 0.35, y + Math.min(q - 1.2, 4), z + 0.3, 'wood'); k.box(x - 1.2, y + Math.min(q - 1.2, 4), z - 0.6, x + 1.2, y + Math.min(q, 5.2), z + 0.5, 'steel'); } else if (j === 1) { k.box(x - 0.9, y, z - 0.2, x + 0.9, y + 3.8, z + 0.1, 'steel'); k.box(x - 1, y + 3.6, z - 0.4, x + 1, y + 4.8, z + 0.3, 'wood'); } else if (j === 2) { k.box(x - 1.3, y, z - 2, x + 1.3, y + 1.8, z + 2, enam('#a83a2c')); k.box(x - 0.3, y + 1.8, z - 1.2, x + 0.3, y + 2.4, z + 1.2, 'metal', { ghost: 1 }); } else { k.box(x - 0.3, y, z - 0.3, x + 0.3, y + 4.6, z + 0.3, 'steel'); k.prism(x, y, z, 0.7, 0.7, 1.8, 'wood', { n: 6 }); } }],
  pots: [4.2, (k, x, y, z, q, r) => { const m = r() < 0.5 ? 'copper' : r() < 0.5 ? 'cast' : enam(pick(['#c8442c', '#2f5f8a', '#e8e0d0'], r)); k.prism(x, y, z, 1.6, 1.8, 2.1, m, { n: 8 }); k.prism(x, y + 2.1, z, 1.9, 0.6, 0.6, m, { n: 8, nobase: 1, ghost: 1 }); k.box(x - 0.35, y + 2.7, z - 0.35, x + 0.35, y + 3.2, z + 0.35, 'wood2', { ghost: 1 }); k.box(x - 2.6, y + 1.3, z - 0.3, x + 2.6, y + 1.7, z + 0.3, 'metal', { ghost: 1 }); }],
  flowers: [4.4, (k, x, y, z, q, r) => { k.prism(x, y, z, 1.2, 1.7, 2.4, 'metal', { n: 6 }); const c = pick(['#e05a7a', '#f0d040', '#f4f0ea', '#8a5ad0', '#e8743a'], r); k.cross(x, z, 5.6, y + 1.8, y + 1.8 + Math.min(q, 5.4), t('m_flower', c, { two: 1 })); }],
  herbs: [3, (k, x, y, z, q, r) => { if (r() < 0.55) jar(k, x, y, z - 0.8, pick(['#5a7a3a', '#8a8a3a', '#7a5a2a'], r), Math.min(0.9, q / 3.4)); else { k.prism(x, y, z, 0.9, 1.2, 1.3, t('m_glaze', '#b5633f'), { n: 6 }); k.cross(x, z, 3.6, y + 1.2, y + 1.2 + Math.min(q - 1, 3), 'leaf'); } }],
  jewels: [3.6, (k, x, y, z, q, r) => { const c = pick(['#d83a5a', '#3a8ad8', '#4ac07a', '#c05ae0', '#f0f4f8'], r); k.box(x - 1.4, y, z - 1.4, x + 1.4, y + 0.8, z + 1.4, t('m_velvet', pick(['#2a2440', '#4a1a2a', '#1f3a3a'], r))); if (r() < 0.5) { k.prism(x, y + 0.8, z, 0.6, 0.6, 0.35, 'gold', { n: 8 }); k.prism(x, y + 1.15, z, 0.45, 0.05, 0.7, lit(c, 0.35), { n: 5, ghost: 1 }); } else { k.prism(x, y + 0.8, z, 1.1, 1.1, 0.25, 'gold', { n: 10 }); k.prism(x, y + 1.02, z - 1, 0.35, 0.05, 0.6, lit(c, 0.35), { n: 5, ghost: 1 }); } }],
  clocks: [4, (k, x, y, z, q, r) => { const h = Math.min(q - 0.6, 4); k.box(x - 1.6, y, z - 1, x + 1.6, y + h, z + 1.2, r() < 0.5 ? 'wood' : 'gold'); k.box(x - 1, y + h, z - 0.7, x + 1, y + h + 0.6, z + 1, 'wood2', { ghost: 1 }); k.front(x - 1.3, y + h - 2.9, x + 1.3, y + h - 0.3, z - 1.03, t('d_clock', OWN)); }],
  hats: [4.8, (k, x, y, z, q, r) => { const c = pick(['#2a2428', '#6a4a30', '#8a8478', '#5a2430', '#d8c49a', '#2f4a5a'], r); k.prism(x, y, z, 2.2, 2.3, 0.4, t('m_velvet', c), { n: 8 }); k.prism(x, y + 0.4, z, 1.35, r() < 0.4 ? 1.5 : 1.15, Math.min(q - 0.6, 1.7 + r() * 1.6), t('m_velvet', c), { n: 8 }); k.prism(x, y + 0.45, z, 1.42, 1.4, 0.55, t('m_velvet', '#a83a34'), { n: 8, open: 1, nobase: 1, ghost: 1 }); }],
  shoes: [4, (k, x, y, z, q, r) => { const c = pick(['#4a2a1c', '#1f1c20', '#8a5a34', '#7a2430'], r), boot = r() < 0.4 && q > 3.6; for (const d of [-1, 0.9]) { k.box(x + d - 0.65, y, z - 2, x + d + 0.65, y + 1.1, z + 1.4, t('m_leather', c, { g: 0.5 })); k.box(x + d - 0.6, y + 1.1, z - 0.3, x + d + 0.6, y + (boot ? 3.6 : 2), z + 1.4, t('m_leather', c, { g: 0.5 }), { ghost: 1 }); } }],
  toys: [3.6, (k, x, y, z, q, r) => { const j = Math.floor(r() * 4), c = pick(HUES, r); if (j === 0) { k.box(x - 1.2, y, z - 0.9, x + 1.2, y + 1.8, z + 0.9, enam(c)); k.box(x - 0.8, y + 1.8, z - 0.7, x + 0.8, y + 3, z + 0.7, enam(shade(c, 1.2))); k.front(x - 0.6, y + 2.1, x + 0.6, y + 2.7, z - 0.72, lit('#8af0c0', 0.6)); } else if (j === 1) { k.prism(x, y, z, 0.8, 1.3, 1.1, enam(c), { n: 6 }); k.prism(x, y + 1.1, z, 1.3, 0.8, 1.1, enam(shade(c, 1.3)), { n: 6, nobase: 1, ghost: 1 }); } else if (j === 2) { for (const [a, b, d] of [[-0.9, 0, 0], [0.8, 0, 0.4], [-0.1, 1.5, 0.2]]) k.box(x + a - 0.75, y + b, z + d - 0.75, x + a + 0.75, y + b + 1.5, z + d + 0.75, enam(pick(HUES, r))); } else { k.box(x - 1.7, y + 0.6, z - 0.8, x + 1.7, y + 1.5, z + 0.8, enam(c)); k.box(x - 0.8, y + 1.5, z - 0.7, x + 0.8, y + 2.4, z + 0.7, enam(shade(c, 0.8))); for (const d of [-1, 1]) k.roll('z', z - 1, z + 1, y + 0.6, x + d, 0.6, 'black', { n: 6, ghost: 1 }); } }],
  candles: [3, (k, x, y, z, q, r) => { for (const [dx, dz] of [[-0.8, -1], [0.8, -0.4], [0, 1.2]]) { const h = Math.min(q - 1, 1.6 + r() * 2.6); k.prism(x + dx, y, z + dz, 0.55, 0.5, h, t('m_wax', pick(['#f0e6cc', '#c84a3a', '#e8d8a0', '#5a7a9a'], r)), { n: 6 }); k.box(x + dx - 0.08, y + h, z + dz - 0.08, x + dx + 0.08, y + h + 0.4, z + dz + 0.08, 'black', { ghost: 1 }); } }],
  paper: [4.4, (k, x, y, z, q, r) => { if (r() < 0.65) { k.box(x - 1.8, y, z - 2.2, x + 1.8, y + Math.min(q, 0.8 + r() * 2), z + 2.2, 'page'); } else { k.prism(x - 0.9, y, z, 0.8, 0.8, 1.4, clear('#5a6a9a'), { n: 6 }); k.prism(x - 0.9, y + 1.4, z, 0.4, 0.4, 0.5, 'black', { n: 6, ghost: 1 }); k.rod([x + 0.4, y, z], [x + 1.6, y + 3.4, z + 0.8], 0.35, enam('#e8e4d8')); } }],
  guns: [2.4, (k, x, y, z, q) => { const h = Math.min(q, 11); k.box(x - 0.45, y, z - 0.3, x + 0.45, y + h * 0.36, z + 1.1, 'wood'); k.box(x - 0.35, y + h * 0.36, z - 0.1, x + 0.35, y + h * 0.55, z + 0.8, 'cast'); k.box(x - 0.2, y + h * 0.55, z + 0.1, x + 0.2, y + h, z + 0.5, 'cast'); }],
  gears: [4, (k, x, y, z, q, r) => { const R = Math.min(1.8, q / 2 - 0.1); if (r() < 0.6) { k.roll('z', z - 0.5, z + 0.3, y + R, x, R, t('m_metal', pick(['#bf9545', '#99a0a8', '#b7683e'], r), { g: 0.7 }), { n: 8, cap: t('d_gear', pick(['#bf9545', '#99a0a8'], r)) }); } else for (let i = 0; i < 3; i++) k.prism(x, y + i * 0.9, z, 1.6 - i * 0.35, 1.6 - i * 0.35, 0.75, 'steel', { n: 8 }); }],
  spices: [3.2, (k, x, y, z, q, r) => { const c = pick(['#d8762c', '#b0341f', '#d8b03a', '#6a7a34', '#7a4a28', '#e8dcc0'], r); k.box(x - 1.45, y, z - 1.6, x + 1.45, y + 0.9, z + 1.6, 'wood'); k.prism(x, y + 0.9, z, 1.3, 0.1, Math.min(q - 1, 1.5), t('m_rough', c), { n: 6, nobase: 1, ghost: 1 }); }],
  grain: [5, (k, x, y, z, q, r) => { const h = Math.min(q - 0.7, 3.6), c = pick(['#d8b860', '#e6d8a8', '#a8743a'], r); k.prism(x, y, z, 2, 2.2, h, 'sack', { n: 6 }); k.prism(x, y + h, z, 2.5, 2.3, 0.6, 'sack', { n: 6, open: 1, nobase: 1, ghost: 1 }); k.prism(x, y + h + 0.05, z, 2.1, 0.7, 0.7, t('m_rough', c), { n: 6, nobase: 1, ghost: 1 }); }],
  wool: [3, (k, x, y, z, q, r) => { for (const dz of [-1.7, 1.3]) { const c = pick(HUES, r); k.prism(x, y, z + dz, 0.8, 1.35, 1.1, t('m_knit', c), { n: 6 }); k.prism(x, y + 1.1, z + dz, 1.35, 0.8, 1.1, t('m_knit', shade(c, 1.1)), { n: 6, nobase: 1, ghost: 1 }); } }],
  leather: [4.2, (k, x, y, z, q, r) => { const n = Math.min(3, Math.floor(q / 1.1)); for (let i = 0; i < n; i++) k.box(x - 1.8 + r() * 0.3, y + i * 1.05, z - 2.3 + r() * 0.4, x + 1.7 + r() * 0.3, y + i * 1.05 + 0.95, z + 2.2, t('m_leather', pick(['#8a5a34', '#5a3420', '#a8743a', '#2a2224'], r), { g: 0.35 })); }],
  crockery: [4, (k, x, y, z, q, r) => { if (r() < 0.5) { const n = Math.min(4, Math.floor(q)); for (let i = 0; i < n; i++) k.prism(x, y + i * 0.7, z, 1.2, 1.9, 0.6, 'ceramic', { n: 8 }); } else { k.prism(x - 0.9, y, z, 0.8, 1.05, 1.7, 'ceramic', { n: 6, open: 1 }); k.prism(x + 1.1, y, z + 0.4, 0.8, 1.3, 1.9, 'ceramic2', { n: 6 }); } }],
  medicine: [2.4, (k, x, y, z, q, r) => { const c = pick(['#7a4a24', '#3a6a5a', '#e8ece8', '#3a4a8a'], r), h = Math.min(q - 0.8, 1.8 + r() * 1.4); k.box(x - 0.85, y, z - 0.8, x + 0.85, y + h, z + 0.8, enam(c, 0.8)); k.box(x - 0.45, y + h, z - 0.4, x + 0.45, y + h + 0.7, z + 0.4, 'white', { ghost: 1 }); k.front(x - 0.7, y + 0.35, x + 0.7, y + h - 0.35, z - 0.83, t('d_cross', OWN)); }],
  radios: [5, (k, x, y, z, q, r) => { const h = Math.min(q - 0.3, 3); k.box(x - 2.1, y, z - 1.2, x + 2.1, y + h, z + 1.4, r() < 0.5 ? 'wood' : enam(pick(['#c8442c', '#e8e0d0', '#2f5f6a'], r))); k.front(x - 1.9, y + 0.3, x + 0.5, y + h - 0.3, z - 1.22, t('d_grille', OWN)); k.front(x + 0.7, y + h * 0.4, x + 1.9, y + h - 0.3, z - 1.22, lit('#ffd890', 0.5)); }],
  limbs: [4, (k, x, y, z, q, r) => { const c = pick(['#d8d4c8', '#c8b098', '#8a8f96', '#e6d2c2'], r); if (r() < 0.35) hand(k, x, y, z, c, 1.2); else k.turned('y', 86 + r() * 8, [x, y, z], () => arm(k, x - 3.4, y, z, 6.8, c, { lite: 1 })); }],
  scrap: [3.2, (k, x, y, z, q, r) => { for (let i = 0; i < 3; i++) { const a = r() * 90, w = 0.6 + r() * 1.4; k.turned('z', a - 45, [x, y + 0.8, z], () => k.box(x - w, y + 0.2, z - 2 + i * 1.5, x + w, y + 0.6 + r() * 0.8, z - 1 + i * 1.5, pick(['rust', 'steel', 'cast', 'copper'], r), { ghost: 1 })); } k.solids.push([x - 1.4, y, z - 2, x + 1.4, y + 1.2, z + 2]); }],
};
const LAZY = ['bread'];
// goods number g set out between x0 and x1 on a surface at y, z0..z1 deep, with room over them
export function goods(k, g, x0, x1, y, z0, z1, room) {
  const name = tables().goods[g] || LAZY[0], u = U[name] || U.bread, [w, fn] = u, r = k.rand;
  const n = Math.max(1, Math.floor((x1 - x0) / w)), step = (x1 - x0) / n, zc = (z0 + z1) / 2;
  for (let i = 0; i < n; i++) { if (k.c === 0 && n > 2 && r() < 0.25) continue; fn(k, x0 + step * (i + 0.5), y, zc, room, r); }
}
export const goodsName = (g) => tables().goods[g] || 'bread';
export function heap(k, g, x0, x1, y, z0, z1, room) { // a bin's worth: rows of them, one behind the other
  const deep = z1 - z0, rows = Math.max(1, Math.round(deep / 6));
  for (let i = 0; i < rows; i++) goods(k, g, x0, x1, y + (rows > 1 ? (i * 1.1) / rows : 0), z0 + (deep * i) / rows, z0 + (deep * (i + 1)) / rows, room);
}
export { pick, HUES, hand, rngOf };

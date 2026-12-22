// Ammunition and what it is made of, as voxel models in the weapons' own style (wmodel.js boxes, wtex.js paint): a box of
// pistol rounds, rifle rounds on their clip, belted heavies, a tin of scrap slugs, shells, shot, cells, slugs, batteries -
// and casings, primers, bullets, steel slugs, cores, powder.  The same model is the icon in the pack, the thing lying on
// the ground, the thing in a hand - and what the left hand brings to the gun in a reload (viewmodel.js).
import * as THREE from 'three';
import { buildWeapon, defineModel } from './wmodel.js';

const BRASS = ['#4e3210', '#73511a', '#9c7326', '#bf9036', '#dbb052', '#f0d282'];
const COPPER = ['#4c2010', '#74361a', '#9c5026', '#bf6e38', '#db9256', '#f0b680'];
const LEAD = ['#26282e', '#3a3d46', '#535762', '#6e7380', '#8b909c', '#a9aeb8'];
const STEEL = ['#3a3f46', '#565c66', '#767d88', '#979ea8', '#b8bec6', '#dadee2'];
const DARK = ['#0f0e0e', '#1a1817', '#272422', '#363230', '#48433f'];
const CARD = ['#4a3520', '#64492c', '#80603a', '#9c784a', '#b8925e', '#ceac78'];
const LEATHER = ['#26150c', '#3a2212', '#50301a', '#684024', '#805432', '#9a6a44'];
const RUST = ['#22140e', '#3c2114', '#5a3019', '#7a4220', '#9c5a2c', '#b87c50'];
const RED = ['#3c0a08', '#5e100c', '#841a14', '#a82a20', '#c84434', '#de6c58'];
const WOOD = ['#2a180c', '#402613', '#58361c', '#704828', '#8a5c36', '#a47448'];
const KHAKI = ['#352a18', '#4c3d24', '#665234', '#806a46', '#9a845c', '#b49e76'];
const YELLOW = ['#5a4206', '#83620a', '#b08612', '#d4a81e', '#ecc644', '#f8e07e'];
const BONE = ['#4a4030', '#6e614a', '#928266', '#b4a484', '#d0c2a2', '#e8dec6'];
const MOSS = ['#0c1410', '#14211a', '#1e3226', '#2a4635', '#3a5c47', '#50765e'];

const SPECS = {};
const num = (k) => { let h = 17; for (const c of k) h = (h * 31 + c.charCodeAt(0)) & 0x7fffffff; return h; };

// key: the item; pal: its ramps; draw(K): its boxes (upright: +Y up, seen from +Z and a little from the +X end); o.lvl: its
// icon is drawn level whatever its shape
function def(key, pal, draw, o = {}) {
  const a = 'ammo:' + key;
  defineModel(a, draw);
  SPECS[key] = { id: a, a, s: num(key), f: 'ammo', pk: key, pat: 'plain', wr: 0.08, sz: 1, pt: {}, gl: pal.g || null, grip: o.grip || null,
    pal: { p: BRASS, s: COPPER, m: STEEL, d: DARK, w: CARD, a: RED, c: COPPER, b: STEEL, ...pal }, lvl: o.lvl !== false };
}

// a round standing on its base at (x, z): the rim, the case, a shoulder and neck if it has them, the bullet stepped to its nose
function standing(K, x, z, o = {}) {
  const r = o.r || 2, h = o.h || 8, y = o.y || 0, nr = o.nr || r * 0.75, neck = o.neck || 0, bh = o.bh || 4, cm = o.case || 'p', bm = o.bullet || 's';
  K.box(x - r - 0.5, y, z - r - 0.5, x + r + 0.5, y + 1.6, z + r + 0.5, cm, { st: 'metal' });
  K.box(x - r, y + 1.6, z - r, x + r, y + h, z + r, cm, { st: 'metal', long: 'y', faces: o.empty ? { py: 'bore' } : undefined });
  if (o.empty) return;
  if (neck) K.box(x - nr, y + h, z - nr, x + nr, y + h + neck, z + nr, cm, { st: 'metal' });
  const by = y + h + neck, b = o.br || nr;
  K.box(x - b, by, z - b, x + b, by + bh * 0.55, z + b, bm, { st: 'metal' });
  if (o.band) K.box(x - b - 0.2, by + 0.6, z - b - 0.2, x + b + 0.2, by + 2.2, z + b + 0.2, o.band);
  K.box(x - b * 0.62, by + bh * 0.55, z - b * 0.62, x + b * 0.62, by + bh, z + b * 0.62, o.tip || bm, { st: 'metal' });
}
// ... and lying on its side, its nose toward +X, from (x, z)
function lying(K, x, z, o = {}) {
  const r = o.r || 2, h = o.h || 8, y = (o.y || 0) + r + 0.5, nr = o.nr || r * 0.75, neck = o.neck || 0, bh = o.bh || 4, cm = o.case || 'p', bm = o.bullet || 's';
  K.box(x, y - r - 0.5, z - r - 0.5, x + 1.6, y + r + 0.5, z + r + 0.5, cm, { st: 'metal' });
  K.box(x + 1.6, y - r, z - r, x + h, y + r, z + r, cm, { st: 'metal', long: 'x', faces: o.empty ? { px: 'bore' } : undefined });
  if (o.empty) return;
  if (neck) K.box(x + h, y - nr, z - nr, x + h + neck, y + nr, z + nr, cm, { st: 'metal' });
  const bx = x + h + neck, b = o.br || nr;
  K.box(bx, y - b, z - b, bx + bh * 0.55, y + b, z + b, bm, { st: 'metal' });
  K.box(bx + bh * 0.55, y - b * 0.62, z - b * 0.62, bx + bh, y + b * 0.62, z + b * 0.62, o.tip || bm, { st: 'metal' });
}

// ------------------------------------------------------------------------------------------------- ammunition
def('ammo_pistol', {}, (K) => {
  // a pasteboard box torn open, stubby copper-nosed rounds standing in it, two spilled before it
  const P = { r: 2, h: 10, nr: 1.7, br: 1.8, bh: 4.5 };
  K.box(-12, 0, -7, 12, 9, -6, 'w', { st: 'grain' }); K.box(-12, 0, 6, 12, 9, 7, 'w', { st: 'grain' });
  K.box(-13, 0, -7, -12, 9, 7, 'w'); K.box(12, 0, -7, 13, 9, 7, 'w');
  K.box(-12, 0, -6, 12, 1, 6, 'd');
  K.box(-13, 3, 7, 13, 6.5, 7.5, 'a');                                   // the maker's red band
  K.box(-12, 8.7, -7.6, 12, 16, -6.6, 'w', { st: 'grain', rot: [-0.35, 0, 0], piv: [0, 9, -7] });   // the lid, thrown back
  for (const x of [-9, -4.5, 0, 4.5, 9]) for (const z of [-3, 3]) standing(K, x, z, { ...P, y: 1 });
  lying(K, -10, 12, P); lying(K, 4, 13, P);
});
def('ammo_rifle', { a: MOSS }, (K) => {
  // five long bottlenecked rounds side by side on a steel stripper clip, their noses tipped green
  for (let i = 0; i < 5; i++) standing(K, -12 + i * 6, 0, { r: 2.4, h: 19, neck: 3, nr: 1.6, br: 1.6, bh: 9, tip: 'a', y: 1.5 });
  K.box(-15.5, 0, -3.6, 15.5, 1.8, 3.6, 'm', { st: 'metal', long: 'x' });
  K.box(-15.5, 1.8, 2.9, 15.5, 4, 3.8, 'm', { st: 'metal', long: 'x' });
  K.box(-15.5, 1.8, -3.8, 15.5, 4, -2.9, 'm', { st: 'metal', long: 'x' });
});
def('ammo_heavy', { m: ['#15161a', '#22242a', '#32353c', '#454952', '#5c616b'] }, (K) => {
  // three great belted rounds, black-nosed, a red band under the tip, the links of the belt between them
  for (const x of [-10, 0, 10]) standing(K, x, 0, { r: 3.8, h: 25, neck: 3.5, nr: 2.6, br: 2.6, bh: 12, bullet: 'd', band: 'a' });
  for (const y of [6, 15]) K.box(-14.6, y, -4.6, 14.6, y + 3, 4.6, 'm', { st: 'metal', long: 'x' });
});
def('ammo_scrap', { p: RUST, s: LEAD, w: RUST }, (K) => {
  // a rusted food tin of whatever will fit down a barrel: nails, bolts, a hex nut, lumps
  K.box(-8, 0, -8, 8, 15, 8, 'p', { st: 'metal', rust: true });
  K.box(-8.6, 0, -8.6, 8.6, 1.6, 8.6, 'm', { rust: true }); K.box(-8.6, 13.6, -8.6, 8.6, 15.2, 8.6, 'm', { rust: true });
  K.box(-8.4, 5, -8.4, 8.4, 10, 8.4, 'a');                              // what is left of its label
  K.box(-7, 15, -7, 7, 15.8, 7, 'd');
  K.box(-5, 13, -3, -3, 25, -1, 'm', { rot: [0.1, 0, 0.22], piv: [-4, 13, -2] }); K.box(-7, 24, -4, -1, 26, 0, 'm', { rot: [0.1, 0, 0.22], piv: [-4, 13, -2] });
  K.box(2, 13, 0, 4, 23, 2, 's', { rot: [0, 0, -0.26], piv: [3, 13, 1] }); K.box(1, 22, -1, 5, 24, 3, 's', { rot: [0, 0, -0.26], piv: [3, 13, 1] });
  K.box(-2, 15, 2, 3, 19, 6, 'm', { rust: true }); K.box(4, 15, -6, 7, 18, -3, 's');
  K.box(12, 0, 6, 17, 4, 11, 's'); K.box(-15, 0, 8, -10, 2.4, 13, 'm', { faces: { py: 'bore' } });
});
def('shell', { p: RED, s: BRASS }, (K) => {
  // three red shells with brass heads: two standing, their crimps up, one on its side
  const shell = (x, z) => {
    K.box(x - 4.4, 0, z - 4.4, x + 4.4, 1.4, z + 4.4, 's', { st: 'metal' });
    K.box(x - 4, 1.4, z - 4, x + 4, 7, z + 4, 's', { st: 'metal' });
    K.box(x - 3.8, 7, z - 3.8, x + 3.8, 22, z + 3.8, 'p', { st: 'vent', long: 'y' });
    K.box(x - 3, 22, z - 3, x + 3, 23, z + 3, 'p');
  };
  shell(-10, 0); shell(1, -2);
  K.box(-6, 0.4, 7.6, -4.6, 9.2, 16.4, 's', { st: 'metal' }); K.box(-4.6, 0.8, 8, 1, 8.8, 16, 's', { st: 'metal' });
  K.box(1, 1, 8.2, 16, 8.6, 15.8, 'p', { st: 'vent', long: 'x' }); K.box(16, 1.8, 9, 17, 7.8, 15, 'p');
});
def('lead_shot', { p: LEAD, w: LEATHER }, (K) => {
  // a drawstring pouch, open, lead balls heaped in its mouth and rolled out before it
  K.box(-9, 0, -7, 9, 12, 7, 'w', { st: 'wrap' }); K.box(-10, 1, -6, 10, 9, 6, 'w', { st: 'wrap' }); K.box(-7, 12, -5.5, 7, 15, 5.5, 'w');
  K.box(-7.6, 11.4, -6.1, 7.6, 12.8, 6.1, 'a');                          // the drawstring
  for (const [x, z] of [[-4, -2], [0, 1], [4, -1], [-2, 3], [3, 3]]) K.box(x - 2, 14, z - 2, x + 2, 18, z + 2, 'p', { st: 'metal' });
  for (const [x, z] of [[-12, 11], [-5, 13], [3, 11], [10, 13], [14, 8]]) { K.box(x - 2.4, 0.4, z - 2.4, x + 2.4, 4.4, z + 2.4, 'p', { st: 'metal' }); K.box(x - 1.6, 0, z - 1.6, x + 1.6, 4.9, z + 1.6, 'p', { st: 'metal' }); }
});
def('cartridge', { s: LEAD }, (K) => {
  // fat straight-walled rounds with flat lead noses, as the Hearthwood smiths load them; one lying
  const C = { r: 3.2, h: 15, nr: 2.7, br: 2.8, bh: 5 };
  standing(K, -10, 0, C); standing(K, -1, -3, C); standing(K, 8, 0, C); lying(K, -9, 10, C);
});
def('cell_energy', { p: KHAKI, g: '#9a5cff', a: COPPER }, (K) => {
  // a power cell: a khaki housing, the charge alight behind its window, copper contacts, a ribbed cap at each end
  K.box(-9, 2, -6, 9, 25, 6, 'p', { st: 'framed', mat2: 'd', long: 'y' });
  K.box(-5.5, 6, 6, 5.5, 21, 6.8, 'g', { st: 'glow' }); K.box(9, 7, -3.5, 9.8, 20, 3.5, 'g', { st: 'glow' });
  K.box(-10, 0, -7, 10, 3, 7, 'd', { st: 'slots', long: 'x' }); K.box(-10, 24, -7, 10, 27, 7, 'd', { st: 'slots', long: 'x' });
  K.box(-6, 27, -2, -3, 30, 2, 'a', { st: 'metal' }); K.box(3, 27, -2, 6, 30, 2, 'a', { st: 'metal' });
});
def('rail_slug', { g: '#2fd0d8', a: COPPER }, (K) => {
  // a finned steel dart as long as a hand, a live teal ring round its waist
  K.box(-15, 3, -3, 9, 9, 3, 'm', { st: 'metal', long: 'x' });
  K.box(9, 3.8, -2.2, 15, 8.2, 2.2, 'm', { st: 'metal' }); K.box(15, 4.8, -1.2, 20, 7.2, 1.2, 'm', { st: 'metal' });
  K.box(-3, 2.2, -3.8, 1, 9.8, 3.8, 'g', { st: 'glow' }); K.box(-5, 2.5, -3.5, -3, 9.5, 3.5, 'a', { st: 'coil', long: 'x' }); K.box(1, 2.5, -3.5, 3, 9.5, 3.5, 'a', { st: 'coil', long: 'x' });
  for (const s of [1, -1]) { K.box(-18, s > 0 ? 9 : -2, -0.7, -9, s > 0 ? 14 : 3, 0.7, 'd', { st: 'metal' }); K.box(-18, 5.3, s > 0 ? 3 : -8, -9, 6.7, s > 0 ? 8 : -3, 'd', { st: 'metal' }); }
}, { lvl: false });
def('battery_pack', { p: YELLOW, a: YELLOW, s: RED, g: '#7fe8ff' }, (K) => {
  // a shock battery: a hazard-banded brick, two terminals, a charge light, the web strap it hangs by
  K.box(-12, 0, -7, 12, 18, 7, 'd', { st: 'metal', rivets: true });
  K.box(-12.4, 3, -7.4, 12.4, 12, 7.4, 'p', { st: 'hazard', long: 'x' });
  K.box(-11, 18, -6, 11, 19.6, 6, 'd');
  K.box(-8.5, 19.6, -2, -4.5, 23.5, 2, 's', { st: 'metal' }); K.box(4.5, 19.6, -2, 8.5, 23.5, 2, 'm', { st: 'metal' });
  K.box(4, 13.4, 7, 9.5, 16.8, 7.7, 'g', { st: 'lens' }); K.box(-9.5, 14, 7, 1, 16.2, 7.5, 'm');
});
def('lumen_cell', { p: MOSS, g: '#5dff8a', a: ['#123c22', '#1c6236', '#2a8c4c', '#46b868', '#7ee09a'] }, (K) => {
  // the Hollow's: living light in a grown shell, held between two claws of chitin
  K.box(-5, 5, -5, 5, 22, 5, 'g', { st: 'crystal_glow' }); K.box(-3.5, 22, -3.5, 3.5, 25, 3.5, 'g', { st: 'crystal_glow' });
  K.box(-7, 0, -7, 7, 5, 7, 'p', { st: 'chitin' }); K.box(-6, 25, -6, 6, 28, 6, 'p', { st: 'chitin' });
  for (const [x, z] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) K.box(x * 6 - 1.3, 4, z * 6 - 1.3, x * 6 + 1.3, 26, z * 6 + 1.3, 'p', { st: 'chitin' });
  K.box(-8, 1, 7, -5, 4, 9, 'p', { st: 'chitin' }); K.box(5, 1, 7, 8, 4, 9, 'p', { st: 'chitin' });
});

// (not items: the single shell, the single round between finger and thumb as a gun is fed - viewmodel.js)
def('one:shell', { p: RED, s: BRASS }, (K) => {
  K.box(-4.4, 0, -4.4, 4.4, 1.6, 4.4, 's', { st: 'metal' }); K.box(-4, 1.6, -4, 4, 7, 4, 's', { st: 'metal' });
  K.box(-3.8, 7, -3.8, 3.8, 21, 3.8, 'p', { st: 'vent', long: 'y' }); K.box(-3, 21, -3, 3, 22, 3, 'p');
});
def('one:round', { s: LEAD }, (K) => standing(K, 0, 0, { r: 3.2, h: 13, nr: 2.7, br: 2.8, bh: 6 }));
// ... a powder horn, its spout up; and the ramrod, held by its top end
def('one:powder', { w: BONE }, (K) => {
  K.box(-4.5, 0, -4, 3.5, 2, 4, 'p', { st: 'metal' }); K.box(-4, 2, -3.6, 3, 8, 3.6, 'w', { st: 'grain' });
  K.box(-2.8, 8, -2.8, 3.2, 13, 2.8, 'w', { st: 'grain' }); K.box(-1, 13, -2, 3.4, 17, 2, 'w', { st: 'grain' }); K.box(0.6, 17, -1.2, 3.2, 21, 1.2, 'p', { st: 'metal' });
});
def('one:rod', { w: WOOD }, (K) => {
  K.box(-1.4, 0, -1.4, 1.4, 4, 1.4, 'p', { st: 'metal' }); K.box(-0.8, 4, -0.8, 0.8, 42, 0.8, 'w', { st: 'grain', long: 'y' }); K.box(-1.2, 42, -1.2, 1.2, 45, 1.2, 'p', { st: 'metal' });
}, { grip: [0, 41, 0] });

// ------------------------------------------------------------------------------------------------- the makings
def('casing_brass', {}, (K) => {
  // empty brass: open mouths, dark within
  const E = { r: 3, h: 15, empty: true };
  standing(K, -10, -1, E); standing(K, -1, -4, { ...E, h: 19 }); standing(K, 9, -1, { ...E, r: 2.4, h: 12 }); lying(K, -12, 9, E); lying(K, 5, 10, { ...E, r: 2.4, h: 12 });
});
def('primer', { p: COPPER, s: BRASS, w: CARD }, (K) => {
  // a flat tray of little copper cups, each with its anvil, a few tipped out
  K.box(-15, 0, -11, 15, 2.4, 11, 'w', { st: 'grain' }); K.box(-15, 2.4, -11, 15, 5, -9.6, 'w'); K.box(-15, 2.4, 9.6, 15, 5, 11, 'w'); K.box(-15, 2.4, -9.6, -13.6, 5, 9.6, 'w'); K.box(13.6, 2.4, -9.6, 15, 5, 9.6, 'w');
  for (const x of [-9, 0, 9]) for (const z of [-5, 4.5]) { K.box(x - 3.2, 2.4, z - 3.2, x + 3.2, 6.4, z + 3.2, 'p', { st: 'metal' }); K.box(x - 1.4, 6.4, z - 1.4, x + 1.4, 7.2, z + 1.4, 's', { st: 'metal' }); }
  K.box(17, 0, 6, 23, 3.6, 12, 'p', { st: 'metal', faces: { py: 'bore' } });
});
def('bullet_lead', { p: LEAD }, (K) => {
  // bullets before they are seated: copper jackets, bare lead at the nose
  const b = (x, z, r, h) => { K.box(x - r, 0, z - r, x + r, h, z + r, 's', { st: 'metal', long: 'y' }); K.box(x - r * 0.8, h, z - r * 0.8, x + r * 0.8, h + 4, z + r * 0.8, 'p', { st: 'metal' }); K.box(x - r * 0.45, h + 4, z - r * 0.45, x + r * 0.45, h + 6.5, z + r * 0.45, 'p', { st: 'metal' }); };
  b(-9, 0, 3.6, 9); b(1, -3, 3.6, 9); b(10, 1, 3, 12);
  K.box(-8, 0, 7, 2, 7, 14, 's', { st: 'metal', long: 'x' }); K.box(2, 0.7, 7.7, 6, 6.3, 13.3, 'p', { st: 'metal' }); K.box(6, 1.8, 8.8, 8.6, 5.2, 12.2, 'p', { st: 'metal' });
});
def('slug_steel', { p: STEEL }, (K) => {
  // turned steel slugs, stacked: a groove cut round each
  const s = (y, z) => { K.box(-13, y, z, 11, y + 8, z + 8, 'p', { st: 'metal', long: 'x' }); K.box(-5, y - 0.4, z - 0.4, -2.5, y + 8.4, z + 8.4, 'd'); K.box(11, y + 1.2, z + 1.2, 13.5, y + 6.8, z + 6.8, 'p', { st: 'metal' }); };
  s(0, -9.5); s(0, 1.5); s(8.5, -4);
});
def('cell_core', { g: '#9a5cff', a: COPPER, m: STEEL }, (K) => {
  // the heart of an energy cell: a caged violet crystal between copper windings
  K.box(-4, 6, -4, 4, 20, 4, 'g', { st: 'crystal_glow' }); K.box(-2.6, 20, -2.6, 2.6, 23, 2.6, 'g', { st: 'crystal_glow' }); K.box(-2.6, 3.5, -2.6, 2.6, 6, 2.6, 'g', { st: 'crystal_glow' });
  K.box(-8, 0, -8, 8, 3.5, 8, 'a', { st: 'coil', long: 'x' }); K.box(-8, 23, -8, 8, 26.5, 8, 'a', { st: 'coil', long: 'x' });
  for (const [x, z] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) K.box(x * 6.8 - 0.9, 3.5, z * 6.8 - 0.9, x * 6.8 + 0.9, 23, z * 6.8 + 0.9, 'm', { st: 'metal' });
});
def('gunpowder', { w: WOOD, m: ['#17181b', '#26282c', '#383b40', '#4c5056', '#62676e'] }, (K) => {
  // a little powder cask, hooped in iron, its head off: black grains to the brim, some spilled
  K.box(-8, 0, -8, 8, 18, 8, 'w', { st: 'grain', long: 'y' }); K.box(-9, 4, -9, 9, 14, 9, 'w', { st: 'grain', long: 'y' });
  for (const y of [2, 14.5]) K.box(-8.8, y, -8.8, 8.8, y + 2, 8.8, 'm', { st: 'metal' });
  K.box(-7, 18, -7, 7, 19.6, 7, 'd'); K.box(-4.5, 19.6, -4.5, 4, 21.4, 4, 'd');
  K.box(9, 0, 8, 17, 1.8, 15, 'd'); K.box(11, 1.8, 9.5, 15, 3, 13, 'd');
});

// the look of an item of ammunition (a spec wmodel.js builds and wicon.js draws), or null if it isn't one
export function ammoSpec(k) { return SPECS[k] || null; }
export const AMMO_KEYS = Object.keys(SPECS).filter((k) => !k.includes(':'));

// its model for the world or a hand: standing on its middle, its longest side `size`; o.stand: standing on its base; o.material: what
// makes its material (wmat.js weaponMaterial out in the world; the viewmodel's own otherwise)
export function ammoMesh(k, size = 0.3, o = {}) {
  const w = buildWeapon(SPECS[k], o.material ? { material: o.material } : {});
  const bb = w.asset.bbox, ext = bb.max.clone().sub(bb.min), c = bb.max.clone().add(bb.min).multiplyScalar(0.5);
  const sc = size / Math.max(ext.x, ext.y, ext.z);
  if (SPECS[k].grip) c.fromArray(SPECS[k].grip);          // (held by one end, not by its middle)
  w.group.scale.setScalar(sc);
  w.group.position.set(-c.x * sc, (o.stand ? -bb.min.y : -c.y) * sc, -c.z * sc);
  const g = new THREE.Group();
  g.add(w.group);
  g.userData.weapon = w;
  g.userData.free = () => w.dispose();                    // (its geometry is shared and its material its own: freed this way)
  return g;
}

// What each people makes its things of, by class of house (docs/kit.md).  A palette maps the names the models use - wood, trim,
// cloth, top, glow... - to [texture, colour, options]: neutral textures (textures.js m_*) coloured per vertex, so a palette costs
// nothing.  The classes run from destitute (what was thrown away, mended) to noble (gilt, veneer, velvet).
import { mixc, shade, hex, setPalettes } from './model.js';

export const STYLES = ['hearth', 'iron', 'sun', 'frost', 'verdant', 'aurelian', 'meridian', 'ashen', 'stone', 'neo', 'elder', 'works'];

// per people: five colours each (destitute .. noble); wood: the frame, wood2: what is dark, cloth, cloth2, metal, trim (fittings), stone, glow
const BASE = {
  hearth: { wood: ['#7d6748', '#97713f', '#94632f', '#7e4c22', '#5e341a'], wood2: ['#5a4934', '#6a4a28', '#5a3819', '#472914', '#33200f'],
    cloth: ['#8b8064', '#a2583a', '#a93f33', '#8a2a32', '#6e1c2e'], cloth2: ['#9c9274', '#d9c79a', '#dfcfa6', '#d2b365', '#cda042'],
    metal: '#4b4b50', trim: ['#4b4b50', '#4b4b50', '#6a5a3c', '#b58d45', '#d7ab3e'], stone: ['#7b776e', '#8b867b', '#9a9384', '#b3a88f', '#cbbd9e'], glow: '#ffcf86', leaf: '#5f8a3c' },
  iron: { wood: ['#6a5546', '#6b4429', '#583320', '#4a281b', '#3a1e17'], wood2: ['#433830', '#3d2a20', '#311f18', '#281814', '#1d1110'],
    cloth: ['#75695c', '#6e3b30', '#6b2a26', '#5a2024', '#4a161e'], cloth2: ['#8a7f6f', '#b5a37c', '#a88a56', '#b08d48', '#b98f3e'],
    metal: '#36383e', trim: ['#4d4a46', '#5b5349', '#a67c3f', '#bb8f42', '#d0a03e'], stone: ['#6d6a68', '#7b7573', '#857c78', '#8c8680', '#9a938c'], glow: '#ffc06a', leaf: '#4f7348' },
  sun: { wood: ['#97825f', '#a9763f', '#9c5e33', '#7f4426', '#602c1d'], wood2: ['#6b5a40', '#7a5029', '#6a3b20', '#542917', '#3c1c12'],
    cloth: ['#b3a17a', '#c98a35', '#c56a2c', '#b0402c', '#8c2436'], cloth2: ['#c2b594', '#3b8a86', '#2b7a80', '#1f6a78', '#1b5a78'],
    metal: '#7a6038', trim: ['#7a6644', '#a07a3c', '#bd8f3e', '#d2a53d', '#e6b93c'], stone: ['#b79f74', '#cdb283', '#d9bf90', '#e2cfa2', '#efe2c0'], glow: '#ffc65e', leaf: '#7d9440' },
  frost: { wood: ['#6f6557', '#7a624a', '#694f38', '#52392a', '#3e2a22'], wood2: ['#4b443c', '#4f3e30', '#3d2d23', '#2e211b', '#221815'],
    cloth: ['#837b6f', '#7e7364', '#46607a', '#33506c', '#28405e'], cloth2: ['#9a9184', '#c9bfab', '#d8d0bf', '#e4ddcc', '#efe9da'],
    metal: '#4a4f57', trim: ['#4a4f57', '#565c65', '#7b828b', '#a9b0b6', '#cfd5da'], stone: ['#6e7176', '#7a7e84', '#868b92', '#959ba2', '#a9b0b8'], glow: '#ffba6e', leaf: '#56745c' },
  verdant: { wood: ['#8b7a55', '#a58a4e', '#a27f3f', '#8a6431', '#6f4a26'], wood2: ['#5e5136', '#6f5930', '#5f4724', '#4a351b', '#362513'],
    cloth: ['#8f8c66', '#6f8c46', '#558044', '#3f7347', '#2d6648'], cloth2: ['#b3ab84', '#d6c98a', '#e0cc7a', '#d9b25a', '#d59a45'],
    metal: '#5d6b52', trim: ['#7d6f4c', '#96824a', '#a5914a', '#b79a45', '#c9a743'], stone: ['#7a8068', '#86906f', '#8f9c76', '#9aa981', '#aabb8f'], glow: '#d8f08a', leaf: '#4f8f3a' },
  aurelian: { wood: ['#8a7459', '#96693f', '#8a5230', '#703a24', '#56281c'], wood2: ['#5f4d3a', '#5f3f27', '#4f2d1b', '#3f2015', '#2f1611'],
    cloth: ['#9b9076', '#a5463a', '#9c2f34', '#7a2348', '#5a1c5c'], cloth2: ['#b5ac93', '#dccfa8', '#e6d9b2', '#e6cf8a', '#ecc862'],
    metal: '#6b5a3c', trim: ['#7a6a4c', '#a07f45', '#bb9344', '#d6aa42', '#ecc146'], stone: ['#b4a88f', '#cfc4aa', '#dcd3bd', '#e9e3d4', '#f4f0e6'], glow: '#ffd890', leaf: '#5f8648' },
  meridian: { wood: ['#8b8378', '#a99270', '#b89a72', '#8c7054', '#4f3a2c'], wood2: ['#55524e', '#4b4a4c', '#3a3b3f', '#2c2d32', '#1e1f24'],
    cloth: ['#7f8284', '#5f7486', '#4c6a85', '#3d5672', '#2f3f58'], cloth2: ['#a7a9aa', '#c9ced2', '#dadfe3', '#e6e9ec', '#f1f3f5'],
    metal: '#9aa1a8', trim: ['#7b8086', '#9aa1a8', '#b4bbc2', '#cdd3d9', '#dfe4e9'], stone: ['#8d8f91', '#a6a9ab', '#bfc2c4', '#d6d9db', '#eceeef'], glow: '#fff2dc', leaf: '#5c8a58' },
  ashen: { wood: ['#6d6152', '#7a6851', '#7f6749', '#75563a', '#614129'], wood2: ['#453e37', '#4b4138', '#4a3a2c', '#3e2d21', '#2f2119'],
    cloth: ['#6e675b', '#7c6e55', '#8a6a42', '#8a4f38', '#7a3632'], cloth2: ['#85806f', '#9a8f74', '#4d6a68', '#57707e', '#c09a48'],
    metal: '#6b5a4c', trim: ['#7a4d32', '#86573a', '#8f6a44', '#a37a45', '#b98d48'], stone: ['#66615a', '#716b62', '#7b746a', '#857d72', '#8f867a'], glow: '#ff9e4a', leaf: '#7c7a48' },
  stone: { wood: ['#6a5f55', '#66523f', '#56402f', '#432f24', '#33221b'], wood2: ['#45403a', '#41372d', '#342922', '#281f1a', '#1c1613'],
    cloth: ['#7a736a', '#6a4a3a', '#7a3a2c', '#6a2a2a', '#4a2036'], cloth2: ['#8f887c', '#b09a68', '#bd9a4c', '#c8993e', '#d8a838'],
    metal: '#5c5650', trim: ['#6a5a46', '#8c6c3e', '#a57c3c', '#c4943c', '#e0ac38'], stone: ['#6a6a6e', '#73737a', '#5d5e68', '#4c4d58', '#3b3c47'], glow: '#ffb45e', leaf: '#5d7a55' },
  neo: { wood: ['#5e554d', '#4a3a30', '#33272a', '#241c22', '#17131a'], wood2: ['#3a3634', '#2a2426', '#1f1b20', '#17141a', '#0f0d13'],
    cloth: ['#7b7774', '#34506e', '#2b3c66', '#2a2a5a', '#30204e'], cloth2: ['#9b958c', '#d8d2c2', '#c8443c', '#e04c6a', '#e858b0'],
    metal: '#5a5e68', trim: ['#6a6468', '#8a4036', '#b0382e', '#c83a4a', '#e0b04a'], stone: ['#6f7076', '#7c7e86', '#8a8d96', '#6a6d78', '#4a4c58'], glow: '#ff6ad0', leaf: '#5f8f5a' },
  elder: { wood: ['#8c8878', '#9a937c', '#a89c80', '#b5a583', '#c4b48c'], wood2: ['#5a6458', '#4a6a58', '#3a6a56', '#2c6452', '#1f5c4e'],
    cloth: ['#8a9088', '#5f8078', '#3f7476', '#2c5f74', '#244a70'], cloth2: ['#b2b4a6', '#cfccb4', '#ddd6ba', '#e6d9a8', '#ecd48a'],
    metal: '#8a8a78', trim: ['#8a8468', '#a89458', '#c0a34e', '#d6b148', '#ecc244'], stone: ['#9a9c92', '#aeb0a4', '#c0c2b6', '#d4d4c8', '#e8e8dc'], glow: '#aee6ff', leaf: '#5d9a6a' },
  works: { wood: ['#3a3634', '#34312f', '#2c2a2a', '#252424', '#1d1c1e'], wood2: ['#23211f', '#1e1d1c', '#191819', '#141415', '#0f0f11'],
    cloth: ['#5a4440', '#5a3a38', '#5e2f32', '#5a242a', '#4a1a24'], cloth2: ['#8a7f6c', '#9c907a', '#aa9c82', '#b8a98c', '#c8b998'],
    metal: '#4a4c4e', trim: ['#6a5a48', '#7a6a52', '#8f7f64', '#a89774', '#c2ad82'], stone: ['#4a4846', '#444342', '#3c3c3d', '#343538', '#2a2b2f'], glow: '#ff7a3c', leaf: '#5a6244' },
};
// textures of the frame and the cloths, by class, where a people has its own
const OWN = '#c8c8c8';               // (a texture in its own colours: model.js TEXN)
const TEX = {
  wood: ['m_wood_rough', 'm_wood', 'm_wood', 'm_wood', 'm_burl'],
  cloth: ['m_canvas', 'm_weave', 'm_weave', 'm_velvet', 'm_velvet'],
  seat: ['m_canvas', 'm_weave', 'm_quilt', 'm_velvet', 'm_button'],
};
const HAS = {
  verdant: { wood: ['m_bamboo', 'm_bamboo', 'm_wood', 'm_wood', 'm_burl'], seat: ['m_wicker', 'm_wicker', 'm_weave', 'm_quilt', 'm_velvet'] },
  hearth: { seat: ['m_wicker', 'm_wicker', 'm_quilt', 'm_velvet', 'm_button'] },
  frost: { seat: ['m_fur', 'm_fur', 'm_fur', 'm_fur', 'm_fur'], cloth: ['m_canvas', 'm_knit', 'm_knit', 'm_velvet', 'm_velvet'] },
  iron: { seat: ['m_leather', 'm_leather', 'm_button', 'm_button', 'm_button'] },
  meridian: { wood: ['m_wood_rough', 'm_wood', 'm_wood', 'm_wood', 'm_burl'], seat: ['m_canvas', 'm_weave', 'm_weave', 'm_leather', 'm_leather'] },
  neo: { wood: ['m_wood_rough', 'm_wood', 'm_enamel', 'm_enamel', 'm_enamel'], seat: ['m_canvas', 'm_weave', 'm_weave', 'm_leather', 'm_leather'] },
  stone: { seat: ['m_leather', 'm_leather', 'm_fur', 'm_leather', 'm_button'] },
  ashen: { wood: ['m_wood_rough', 'm_wood_rough', 'm_wood_rough', 'm_plank', 'm_wood'], seat: ['m_canvas', 'm_canvas', 'm_leather', 'm_leather', 'm_leather'], cloth: ['m_canvas', 'm_canvas', 'm_canvas', 'm_weave', 'm_leather'] },
  works: { wood: ['m_chitin', 'm_chitin', 'm_chitin', 'm_chitin', 'm_chitin'], seat: ['m_sinew', 'm_sinew', 'm_leather', 'm_leather', 'm_leather'], cloth: ['m_sinew', 'm_sinew', 'm_sinew', 'm_sinew', 'm_sinew'] },
  elder: { wood: ['m_stone', 'm_stone', 'm_stone', 'm_marble', 'm_marble'] },
};

function stylePalette(style, cls) {
  const b = BASE[style], own = HAS[style] || {}, c = cls;
  const tx = (k) => (own[k] || TEX[k])[c];
  const metal = c === 0 ? mixc(b.metal, '#6e4630', 0.55) : c >= 3 ? shade(b.metal, 1.12) : b.metal;
  const rusty = c === 0 || style === 'ashen';
  const gl = c >= 3 ? 0.55 : c === 2 ? 0.3 : 0.12;
  const m = {
    wood: [tx('wood'), b.wood[c], { g: (tx('wood') === 'm_enamel' ? 0.7 : gl * 0.6) }],
    wood2: [tx('wood') === 'm_burl' ? 'm_wood' : tx('wood'), b.wood2[c], { g: gl * 0.6 }],
    top: [tx('wood'), shade(b.wood[c], 1.12), { g: gl * 0.9 }],
    panel: [style === 'works' ? 'm_chitin' : 'm_panel', shade(b.wood[c], 1.04), { g: gl * 0.6 }],
    carved: [c >= 2 ? 'm_carved' : 'm_panel', shade(b.wood[c], 1.06), { g: gl * 0.6 }],
    plank: ['m_plank', b.wood[c], {}],
    metal: [rusty ? 'm_cast' : c >= 2 ? 'm_brushed' : 'm_metal', metal, { g: rusty ? 0.15 : 0.6 }],
    cast: ['m_cast', shade(metal, 0.85), { g: 0.25 }],
    trim: [c >= 3 ? 'm_gilt' : rusty ? 'm_cast' : 'm_metal', b.trim[c], { g: c >= 2 ? 0.8 : 0.3 }],
    cloth: [tx('cloth'), b.cloth[c], {}],
    cloth2: [tx('cloth'), b.cloth2[c], {}],
    seat: [tx('seat'), style === 'frost' ? mixc(b.cloth2[c], '#8a7258', c < 2 ? 0.6 : 0.25) : b.cloth[c], { g: tx('seat') === 'm_button' || tx('seat') === 'm_leather' ? 0.35 : 0 }],
    pillow: [c >= 1 ? 'p_' + style : 'm_canvas', c >= 1 ? OWN : b.cloth2[c], {}],
    pattern: ['p_' + style, c === 0 ? '#8a8478' : OWN, {}],
    rug: ['r_' + style, c === 0 ? '#7c7668' : c === 1 ? '#aca69c' : OWN, {}],
    rugb: ['rb_' + style, c === 0 ? '#7c7668' : c === 1 ? '#aca69c' : OWN, {}],
    stone: [style === 'aurelian' && c >= 2 ? 'm_marble' : c === 0 ? 'm_rough' : 'm_stone', b.stone[c], { g: c >= 3 ? 0.45 : 0.1 }],
    glow: ['m_glow', b.glow, { e: 1 }],
    dim: ['m_glow', shade(b.glow, 0.32), {}],
    glass: ['m_glass', '#cfe6ee', { blend: 1, g: 1 }],
    paper: ['m_paper', '#efe6cf', {}],
    page: ['m_page', '#f2ead6', {}],
    ceramic: ['m_glaze', c === 0 ? '#b8ad98' : { hearth: '#e6d9bd', iron: '#e9e4da', sun: '#4f9aa0', frost: '#b9c6cf', verdant: '#a9bf86', aurelian: '#d08a5a', meridian: '#f2f3f4', ashen: '#a8a294', stone: '#9a8a78', neo: '#39404e', elder: '#9fd0b8', works: '#8a8a84' }[style], { g: 0.6 }],
    ceramic2: ['m_glaze', b.trim[c], { g: 0.6 }],
    leaf: ['m_leaf', b.leaf, {}], leafbig: ['m_leafbig', b.leaf, {}], fern: ['m_fern', b.leaf, {}], grassy: ['m_grassy', b.leaf, {}],
    soil: ['m_rough', '#4a3524', {}],
    wicker: ['m_wicker', shade(b.wood[c], 1.15), {}],
    straw: ['m_straw', '#c8a85a', {}],
    white: ['m_enamel', '#eeeae0', { g: 0.4 }],
    black: ['m_enamel', '#24232a', { g: 0.5 }],
    wax: ['m_wax', '#f0e6cc', {}],
    bone: ['m_bone', '#d8cdb0', { g: 0.15 }], chitin: ['m_chitin', '#25282b', { g: 0.75 }], sinew: ['m_sinew', '#7a3436', { g: 0.3 }], membrane: ['m_membrane', '#a8643c', { blend: 1, g: 0.6 }],
    cable: ['m_cable', '#26262a', { g: 0.2 }], steel: ['m_brushed', '#99a0a8', { g: 0.7 }], rust: ['m_rust', OWN, {}], brass: ['m_metal', '#bf9545', { g: 0.8 }],
    copper: ['m_metal', '#b7683e', { g: 0.8 }], gold: ['m_gilt', '#e4b540', { g: 0.9 }], tin: ['m_corrug', '#9a9ea2', { g: 0.4 }],
    flame: ['m_flame', OWN, { e: 1, two: 1 }], ember: ['m_ember', OWN, { e: 0.9 }],
    water: ['m_liquid', '#5f9ab8', { blend: 1, g: 1 }],
    sack: ['m_canvas', '#b59a6a', {}], cord: ['m_cable', '#a08a5c', {}], canvas: ['m_canvas', '#e6dcc4', {}], mirror: ['m_mirror', '#c4d6de', { g: 1 }], fur: ['m_fur', style === 'frost' ? '#8a8078' : '#8a6644', {}],
    slime: ['m_liquid', '#8fd04a', { e: 0.75, g: 0.6 }],
  };
  return { style, cls: c, m, b };
}

const plainOf = (m) => ({ style: 'plain', cls: 1, m: { ...stylePalette('hearth', 1).m, ...m }, b: BASE.hearth });
const MEMO = new Map();
let TABLES = { mats: [], dyes: [], foods: [], drinks: [], goods: [], pics: [], trades: [], books: [], loads: [] };
export function setTables(t) { if (t) { TABLES = t; MEMO.clear(); } }
export function tables() { return TABLES; }

// what a "mat" is made of here: its texture family (blocks of the world use the same names) as a neutral one of ours
const MATTEX = { ash: ['m_stone', 0.08], wood: ['m_wood', 0.1], enamel: ['m_enamel', 0.45], steel: ['m_metal', 0.6], rust: ['m_cast', 0.1], patina: ['m_cast', 0.25], gilt: ['m_gilt', 0.9],
  polish: ['m_marble', 0.6], pane: ['m_glass', 1], bone: ['m_bone', 0.15], chitin: ['m_chitin', 0.7], sinew: ['m_sinew', 0.3], straw: ['m_straw', 0], glow: ['m_glow', 0] };
export function matSpec(i) {
  const r = TABLES.mats[i];
  if (!r) return ['m_stone', '#c8bfa8', {}];
  const [fam, col] = r[2].split(':');
  const [tx, g] = MATTEX[fam] || MATTEX.ash;
  const o = { g };
  if (fam === 'glow') o.e = 1;
  if (fam === 'pane') o.blend = 1;
  return [r[0] === 'brick' ? 'm_brick' : r[0] === 'marble' ? 'm_marble' : tx, col, o];
}
export function dyeSpec(i, tex = 'm_weave') {
  const d = TABLES.dyes[i];
  const col = d ? d[1] : '#b05040', nm = d ? d[0] : '';
  const pat = nm.endsWith('stripe') ? 'm_stripe' : nm.endsWith('check') ? 'm_check' : nm.endsWith('damask') ? 'm_damask' : nm === 'patched' ? 'm_canvas' : tex;
  return [pat, col, {}];
}

function make(vt, v) {
  if (vt === 'style') return v >= 1 && v <= 60 ? stylePalette(STYLES[Math.floor((v - 1) / 5)], (v - 1) % 5) : plainOf({});
  if (vt === 'mat') { const a = matSpec(v); return plainOf({ mat: a, matd: [a[0], shade(a[1], 0.8), a[2]], matl: [a[0], shade(a[1], 1.12), a[2]], id: v }); }
  if (vt === 'color') { const a = dyeSpec(v), d = dyeSpec(v, 'm_enamel'); return plainOf({ dye: a, dyed: [a[0], shade(a[1], 0.78), a[2]], paint: ['m_enamel', a[1], { g: 0.7 }], flower: ['m_flower', a[1], {}], flat: ['m_weave', a[1], {}], pleat: ['m_pleat', a[1], {}], dyec: d }); }
  return plainOf({});
}
export function paletteFor(vt, v) {
  const key = vt + ':' + v;
  let p = MEMO.get(key);
  if (!p) MEMO.set(key, (p = make(vt, v)));
  return p;
}
setPalettes((vt, v) => paletteFor(vt || 'style', v));
export { hex };

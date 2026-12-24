// Squares, gardens, mills and burial grounds (docs/kit.md; the kinds are near the end of sentient/world/kit.py, what is laid out with
// them is build/arch4/places.py).  Some of these reach far out of their cell: a mill's sails, the beam of a lighthouse.
import { def, shade, mixc, rngOf } from './model.js';
import { hands } from './rooms.js';
import { OWN, enam, mtl, lit, clear, liq, arm, steam } from './stuff.js';

const t = (tex, col, o) => [tex, col, o || {}];
const S = Math.sin, C = Math.cos, TAU = 6.283185;
const pick = (a, r) => a[Math.floor(r() * a.length) % a.length];
const sty = (k) => (k.s === 'plain' ? 'hearth' : k.s);
const BLOOM = ['#e8e4da', '#d8506a', '#e8b83a', '#a86ad0', '#e87a3a', '#6a8ae0', '#f0a0c0', '#c83a30'];

// ================================================================================================ the mill
// the sails turn on their hub, eight blocks and more across, whatever the wind; every people hangs something else on them
const HUB = [8, 8, 7];
const arms = (k, n, off, fn) => { for (let i = 0; i < n; i++) k.turned('z', (i * 360) / n + off, HUB, () => fn(i)); };
function latticeSail(k, L, w, cloth, wood, bare) { // the old kind: a stock, a frame of laths on one side of it, canvas over most of it
  k.box(7.1, 8, 6.3, 8.9, 8 + L, 7.9, wood);
  k.turned('y', 11, [8, 0, 7], () => {
    for (let y = 18; y <= 8 + L; y += 8) k.box(5.6, y - 0.4, 6.7, 9 + w, y + 0.4, 7.3, wood, { ghost: 1 });
    for (const x of [5.4, 9 + w * 0.5, 8.6 + w]) k.box(x, 17.6, 6.6, x + 0.7, 8.4 + L, 7.4, wood, { ghost: 1 });
    if (!bare) k.box(9.2, 18, 6.35, 8.8 + w, 8 + L * 0.96, 6.6, cloth, { ghost: 1 });
  });
}
const SAILS = {
  sun(k) { // a wheel of lateen sails
    const L = 66, a = t('m_canvas', '#efe2c4', { two: 1 }), b = t('m_canvas', k.P.m.cloth[1], { two: 1 });
    arms(k, 8, 0, (i) => { k.box(7.5, 8, 6.6, 8.5, 8 + L, 7.4, 'wood2'); const c = i % 2 ? b : a; k.quad([[8.3, 16, 7], [8.3, 6 + L, 7], [8.3, 6 + L, 7], [30, 17, 4]], [[0, 16], [0, 0], [0, 0], [16, 16]], [0.1, 0, -1], c); });
    for (let i = 0; i < 16; i++) { const p = (i / 16) * TAU, q = ((i + 1) / 16) * TAU; k.rod([8 + S(p) * 40, 8 + C(p) * 40, 7], [8 + S(q) * 40, 8 + C(q) * 40, 7], 0.35, 'cord', { ao: 0 }); }
  },
  iron(k) { // a wind pump's wheel: many blades of sheet steel in two hoops
    const m = k.c >= 2 ? enam('#8a2a24', 0.4) : 'tin';
    arms(k, 18, 0, () => k.turned('y', 28, [8, 0, 7], () => { k.box(4.8, 22, 6.8, 11.2, 56, 7.15, m, { ghost: 1 }); }));
    arms(k, 6, 10, () => k.box(7.6, 8, 6.4, 8.4, 56, 7.2, 'steel'));
    for (const R of [22, 48]) for (let i = 0; i < 18; i++) { const p = (i / 18) * TAU, q = ((i + 1) / 18) * TAU; k.rod([8 + S(p) * R, 8 + C(p) * R, 7.5], [8 + S(q) * R, 8 + C(q) * R, 7.5], 0.6, 'steel', { ao: 0 }); }
  },
  verdant(k) { // leaves, sewn and stiffened with ribs
    arms(k, 6, 0, (i) => { const L = 58 + (i % 2) * 6, m = t('m_leafbig', i % 2 ? '#5a8a3c' : '#7a9a44', { two: 1 }), g = t('m_canvas', i % 2 ? '#6f9446' : '#8aa850', { two: 1 });
      k.rod([8, 8, 7], [8, 8 + L, 7], 1.3, 'wood'); k.turned('y', 14, [8, 0, 7], () => { const y = [16, 30, 48, 8 + L], w = [2, 9.6, 8, 0.4]; for (let j = 0; j < 3; j++) k.quad([[8 - w[j], y[j], 7], [8 + w[j], y[j], 7], [8 + w[j + 1], y[j + 1], 7], [8 - w[j + 1], y[j + 1], 7]], [[0, 16], [16, 16], [16, 0], [0, 0]], [0, 0, -1], j === 1 ? g : m);
        for (let q = 22; q < L; q += 7) k.rod([8, q - 3, 6.8], [8 + (i % 2 ? 1 : -1) * 6.6, q + 2, 6.8], 0.35, 'wood2', { ao: 0 }); }); });
  },
  meridian(k) { turbine(k, enam('#eef1f3', 0.6), null); },
  neo(k) { turbine(k, enam('#24262e', 0.7), 'glow'); },
  elder(k) { // petals of light on a ring
    const g = t('m_glass', '#bfeaf6', { blend: 1, g: 1, e: 0.35, two: 1 });
    arms(k, 8, 0, () => { k.rod([8, 8, 7], [8, 60, 7], 0.9, 'gold'); k.quad([[8, 22, 7], [15, 42, 7], [8, 64, 7], [1, 42, 7]], [[8, 16], [16, 8], [8, 0], [0, 8]], [0, 0, -1], g); });
    for (const R of [30, 46]) for (let i = 0; i < 24; i++) { const p = (i / 24) * TAU, q = ((i + 1) / 24) * TAU; k.rod([8 + S(p) * R, 8 + C(p) * R, 7.2], [8 + S(q) * R, 8 + C(q) * R, 7.2], 0.9, R === 30 ? 'glow' : 'gold', { ao: 0 }); }
  },
  ashen(k) { // whatever caught the wind: doors, a wing, somebody's back plate
    const r = rngOf(77 + k.c); const m = ['rust', 'tin', t('m_plank', '#7a5a3a'), enam('#9a9484', 0.3), 'rust'];
    arms(k, 5, 0, (i) => { const L = 46 + r() * 16, w = 7 + r() * 4; k.box(7.3, 8, 6.4, 8.7, 8 + L, 7.6, 'rust'); k.turned('y', 16 + r() * 10, [8, 0, 7], () => { k.box(8.4, 20 + r() * 8, 6.7, 8.4 + w, 8 + L * 0.98, 7.1, m[i]); k.box(8.2 - w * 0.4, 30, 6.6, 8.2, 24 + L * 0.5, 7, m[(i + 2) % 5]); });
      if (i === 1 || i === 3) k.turned('z', 82, [9, 8 + L * 0.7, 6], () => arm(k, 2, 7 + L * 0.7, 5.6, 9, '#c8bfae')); });
  },
  works(k) { // it was not built.  Six long fingers, and the skin between them
    const w = t('m_membrane', '#a87a70', { two: 1, g: 0.3 });
    arms(k, 6, 0, () => { k.rod([8, 8, 7], [10, 34, 6.2], 1.8, 'bone'); k.rod([10, 34, 6.2], [6, 62, 7.4], 1.2, 'bone'); k.prism(10, 32.6, 6.2, 1.5, 1.5, 2.8, 'bone', { n: 6 }); k.quad([[8.4, 14, 7], [10, 34, 6.4], [27, 26, 8.4], [17, 12, 7.8]], [[0, 16], [0, 0], [16, 0], [16, 16]], [0, 0, -1], w); k.quad([[10, 34, 6.4], [6, 60, 7.4], [22, 44, 8.6], [27, 26, 8.4]], [[0, 16], [0, 0], [16, 0], [16, 16]], [0, 0, -1], w); });
  },
};
function turbine(k, m, glow) {
  k.roll('z', 3, 6, 8, 8, 4.2, m, { n: 12, r1: 5 }); k.roll('z', 1.4, 3, 8, 8, 1.6, m, { n: 12, r1: 4.2 });
  arms(k, 3, 0, () => k.turned('y', 13, [8, 0, 7], () => { const y = [11, 22, 52, 86], a = [2.2, 3.6, 2.6, 0.9], b = [2.2, 4.6, 2.2, 0.7], z = [1.8, 1.3, 0.8, 0.35];
    for (let j = 0; j < 3; j++) for (const q of [-1, 1]) { k.quad([[8 - a[j], y[j], 6.2 + q * z[j]], [8 + b[j], y[j], 6.2 + q * z[j]], [8 + b[j + 1], y[j + 1], 6.2 + q * z[j + 1]], [8 - a[j + 1], y[j + 1], 6.2 + q * z[j + 1]]], [[0, 16], [8, 16], [8, 0], [0, 0]], [0, 0, q], m);
      const e = q < 0 ? a : b; k.quad([[8 + q * e[j], y[j], 6.2 - z[j]], [8 + q * e[j], y[j], 6.2 + z[j]], [8 + q * e[j + 1], y[j + 1], 6.2 + z[j + 1]], [8 + q * e[j + 1], y[j + 1], 6.2 - z[j + 1]]], [[0, 16], [3, 16], [3, 0], [0, 0]], [q, 0, 0], q > 0 && glow ? glow : m); } }));
}
def('mill_sails', (k) => {
  const s = sty(k), c = k.c;
  k.roll('z', 8.4, 16, 8, 8, 2.8, s === 'meridian' || s === 'neo' || s === 'ashen' ? 'steel' : 'wood2', { n: 10 });
  k.alive('sailZ', HUB, () => {
    if (SAILS[s]) SAILS[s](k);
    else { const cloth = t('m_canvas', c === 0 ? '#a89a7c' : s === 'aurelian' ? '#f2ead8' : s === 'frost' ? '#d8d2c4' : s === 'stone' ? '#b7683e' : '#ece0c6'), w = s === 'stone' ? 17 : 14; arms(k, 4, 8, (i) => latticeSail(k, c >= 2 ? 70 : 62, w, cloth, 'wood2', c === 0 && i === 2)); }
    k.roll('z', 3.6, 8.4, 8, 8, 2.4, 'cast', { n: 10 }); k.roll('z', 2.6, 3.6, 8, 8, 1.2, 'trim', { n: 8, r1: 2.2 });
  });
});
def('sheave_wheel', (k) => { // over the shaft: the rope goes down, the wheel goes round
  const m = k.s === 'works' ? 'bone' : k.s === 'ashen' ? 'rust' : 'cast', w = k.s === 'meridian' || k.s === 'neo' ? 'steel' : 'wood2', P = [8, 11, 8];
  for (const x of [2.6, 12.2]) { k.rod([x + 0.6, 0, 1], [x + 0.6, 11, 8], 1.3, w); k.rod([x + 0.6, 0, 15], [x + 0.6, 11, 8], 1.3, w); }
  k.roll('x', 2, 14, 11, 8, 1, 'steel', { n: 8 });
  k.alive('sailX', P, () => { const n = 16; for (let i = 0; i < n; i++) { const p = (i / n) * TAU, q = ((i + 1) / n) * TAU; for (const x of [6.6, 9.4]) k.rod([x, 11 + C(p) * 11.6, 8 + S(p) * 11.6], [x, 11 + C(q) * 11.6, 8 + S(q) * 11.6], 0.9, m, { ao: 0.3 }); k.rod([8, 11 + C(p) * 10.8, 8 + S(p) * 10.8], [8, 11 + C(q) * 10.8, 8 + S(q) * 10.8], 1.9, m, { ao: 0.3 }); } for (let i = 0; i < 6; i++) { const p = (i / 6) * TAU; k.rod([8, 11, 8], [8, 11 + C(p) * 11, 8 + S(p) * 11], 0.8, m); } k.roll('x', 6, 10, 11, 8, 2, m, { n: 10 }); });
  k.rod([8, 11, 19.4], [8, -15, 19.4], 0.4, 'cable'); k.rod([8, 22, 8], [8, -2, -8], 0.35, 'cable');
});

// ================================================================================================ the light on the point
def('beacon_lens', (k) => {
  const s = sty(k), g = t('m_glass', s === 'neo' ? '#ffc0e8' : s === 'elder' ? '#c8f4ff' : '#fff0c4', { blend: 1, g: 1, e: 0.5 }), frame = s === 'works' ? 'bone' : k.c >= 2 ? 'brass' : 'cast';
  k.prism(8, 0, 8, 5.6, 4.4, 1.6, 'cast', { n: 10 }); k.prism(8, 1.6, 8, 2.4, 2.4, 1.2, 'steel', { n: 8 });
  k.prism(8, 4.4, 8, 1.5, 1.9, 5.4, lit(s === 'works' ? '#ff8a4a' : '#fff6dc', 1), { n: 8 });
  k.alive('turnY', [8, 8, 8], () => {
    for (const [y, a, b, h] of [[2.8, 3.4, 5, 2], [4.8, 5, 5.6, 2], [6.8, 5.6, 5.6, 2.6], [9.4, 5.6, 5, 2], [11.4, 5, 3.4, 2]]) { k.prism(8, y, 8, a, b, h, g, { n: 8, open: 1, nobase: 1 }); k.prism(8, y - 0.15, 8, a + 0.25, a + 0.25, 0.3, frame, { n: 8, ghost: 1 }); }
    for (const q of [-1, 1]) { k.roll('z', q < 0 ? 1.7 : 13.5, q < 0 ? 2.5 : 14.3, 8.1, 8, 3, frame, { n: 12, cap: lit('#fff8e4', 1) }); }
    k.prism(8, 13.4, 8, 3.6, 0.6, 1.6, frame, { n: 8 });
  });
  // two beams, which only the night shows
  const b = t('m_beam', s === 'neo' ? '#ff9ad8' : s === 'elder' ? '#aeeaff' : s === 'works' ? '#ff9a5a' : '#fff0c0', { blend: 1, e: 1, two: 1 });
  k.alive('beam', [8, 8, 8], () => { for (const q of [-1, 1]) for (const [ax, a] of [['z', 0], ['z', 60], ['z', 120]]) k.turned(ax, a, [8, 8.1, 8], () => k.quad([[5.6, 8.1, 8 + q * 6], [10.4, 8.1, 8 + q * 6], [46, 8.1, 8 + q * 460], [-30, 8.1, 8 + q * 460]], [[4, 16], [12, 16], [16, 0], [0, 0]], [0, 1, 0], b)); });
});

// ================================================================================================ water
def('fountain_jet', (k) => { // the spout, and what comes out of it (drops: particles.js)
  const s = sty(k), foul = s === 'ashen' || s === 'works', w = t('m_water', foul ? '#8a7a4a' : '#bfe4f2', { blend: 1, g: 1, two: 1 });
  if (s === 'neo' || s === 'meridian') { k.prism(8, 0, 8, 5, 4.4, 1, 'black', { n: 12 }); k.prism(8, 0.9, 8, 4.6, 4.6, 0.4, s === 'neo' ? 'glow' : 'steel', { n: 12, open: 1, nobase: 1 }); k.prism(8, 1, 8, 1.1, 0.8, 3, 'steel', { n: 8 }); }
  else if (foul) { k.prism(8, 0, 8, 2.6, 2, 3, 'rust', { n: 8 }); k.rod([8, 2, 8], [8.6, 7, 8.2], 1.6, 'copper'); k.prism(8.6, 6.6, 8.2, 1.2, 1.7, 1, 'rust', { n: 8, open: 1 }); }
  else if (s === 'elder') { k.prism(8, 0, 8, 3, 0.6, 5, clear('#aeeef8'), { n: 6 }); k.prism(8, 0, 8, 3.8, 3.2, 1.2, 'gold', { n: 6 }); }
  else { k.prism(8, 0, 8, 3.4, 1.7, 2, 'stone', { n: 10 }); k.prism(8, 2, 8, 1.4, 1.2, 2, 'stone', { n: 8 }); k.prism(8, 4, 8, 1.4, 4.2, 1.8, 'stone', { n: 10, open: 1 }); k.prism(8, 5.5, 8, 3.8, 3.8, 0.05, w, { n: 10, nobase: 1 }); k.prism(8, 4.6, 8, 0.7, 0.5, 2.6, k.c >= 2 ? 'trim' : 'cast', { n: 6 }); }
  const H = foul ? 11 : 13 + k.c * 1.6, y0 = foul ? 7 : 6;
  k.alive('flicker', [8, y0, 8], () => { k.prism(8, y0, 8, 0.75, 0.35, H, w, { n: 6, open: 1, nobase: 1 }); k.cross(8, 8, 2.6, y0 + H * 0.45, y0 + H + 1.6, t('m_steam', foul ? '#c8b888' : '#eaf8ff', { blend: 1, two: 1, e: 0.1 }), [0, 0, 16, 16]); });
  const n = foul ? 3 : 8;
  for (let i = 0; i < n; i++) { const a = (i / n) * TAU, R = [0.5, 3, 6, 8], Y = [y0 + H * 0.94, y0 + H * 0.8, y0 + H * 0.42, 0.6]; k.alive('flicker', [8, y0, 8], () => { for (let j = 0; j < 3; j++) k.rod([8 + S(a) * R[j], Y[j], 8 + C(a) * R[j]], [8 + S(a) * R[j + 1], Y[j + 1], 8 + C(a) * R[j + 1]], 0.42 - j * 0.06, w, { ao: 0 }); }); }
});
def('bird_bath', (k) => {
  const m = 'stone', r = k.rand; k.prism(8, 0, 8, 3.4, 2.6, 1.4, m, { n: 8 }); k.prism(8, 1.4, 8, 1.3, 1.1, 8, m, { n: 8 }); k.prism(8, 9.4, 8, 1.6, 4.4, 2.6, m, { n: 10, open: 1 }); k.prism(8, 12, 8, 4.7, 4.7, 0.6, k.c >= 3 ? 'trim' : m, { n: 10, open: 1 }); k.prism(8, 11.6, 8, 4.2, 4.2, 0.05, k.s === 'ashen' || k.s === 'works' ? liq('#6a5a34') : liq('#8ab8c8'), { n: 10, nobase: 1 });
  const c = pick(['#8a5a3a', '#5a6a8a', '#d8a83a', '#a83a30'], r); k.alive('sweepY', [11, 12.6, 8], () => { k.box(10, 13.4, 7.2, 12.6, 15.2, 8.8, enam(c, 0.1)); k.box(12, 14.8, 7.4, 13.4, 16.2, 8.6, enam(shade(c, 1.15), 0.1)); k.box(13.4, 15.2, 7.8, 14.1, 15.6, 8.2, 'gold'); k.box(8.4, 14, 7.5, 10, 14.6, 8.5, enam(shade(c, 0.7), 0.1)); if (k.s === 'works' || k.s === 'ashen') k.box(12.9, 15.5, 7.3, 13.2, 15.8, 7.4, lit('#ff5a3a', 1)); }); k.rod([11, 12.6, 7.8], [11, 13.5, 7.8], 0.2, 'cast'); k.rod([11.5, 12.6, 8.2], [11.5, 13.5, 8.2], 0.2, 'cast');
});
def('sundial', (k) => {
  const m = 'stone', g = k.c >= 2 ? 'brass' : 'cast'; if (k.s === 'neo' || k.s === 'meridian') { k.prism(8, 0, 8, 1.6, 1.2, 12, 'steel', { n: 8 }); } else { k.prism(8, 0, 8, 4.4, 3.8, 1.6, m, { n: 8 }); k.prism(8, 1.6, 8, 2.2, 1.9, 9, m, { n: 8 }); k.prism(8, 10.6, 8, 2, 4.4, 1.4, m, { n: 10 }); }
  k.prism(8, 12, 8, 5, 5, 0.8, m, { n: 12, top: t('d_dial', OWN) }); k.quad([[8, 12.8, 4.4], [8, 12.8, 10.6], [8, 17.6, 10.4], [8, 17.6, 10.4]], [[0, 16], [16, 16], [16, 0], [16, 0]], [1, 0, 0], g, { two: 1 }); k.box(7.8, 12.8, 4.4, 8.2, 13.1, 10.8, g);
});

// ================================================================================================ clocks for a whole town
function dial(k, R) { // a face on a wall, R its radius: rim, dial, the hours, the hands
  const s = sty(k), dark = s === 'neo' || s === 'works', q = R / 21, z = 15 - q * 0.4, rim = s === 'ashen' ? 'rust' : s === 'works' ? 'bone' : k.c >= 3 || s === 'elder' || s === 'aurelian' ? 'gold' : k.c >= 1 ? 'brass' : 'cast';
  k.roll('z', z - q * 0.9, 16, 8, 8, R + 1.8 * q, rim, { n: 24 });
  const face = dark ? t('m_enamel', '#1c1d24', { g: 0.6 }) : t('m_glaze', s === 'ashen' ? '#b8a888' : '#f6eed8', { e: s === 'ashen' ? 0.12 : 0.42, g: 0.3 }), mark = s === 'neo' ? 'glow' : s === 'works' ? lit('#ff7a4a', 1) : 'black';
  k.roll('z', z - q * 1.1, z - q * 0.8, 8, 8, R, face, { n: 24 });
  const f = z - q * 1.14;
  for (let i = 0; i < 12; i++) k.turned('z', i * -30, [8, 8, f], () => { const big = i % 3 === 0; k.box(8 - (big ? 1.15 : 0.6) * q, 8 + R * (big ? 0.7 : 0.78), f - 0.1, 8 + (big ? 1.15 : 0.6) * q, 8 + R * 0.93, f + 0.06, mark, { ghost: 1 }); });
  hands(k, 8, 8, f - 0.12, R * 0.96, s === 'neo' ? 'glow' : s === 'works' ? 'bone' : 'black', false);
  k.roll('z', f - 0.5 - q * 0.3, f - 0.2, 8, 8, 1.7 * q, rim, { n: 10 });
}
def('tower_clock', (k) => dial(k, 21));
def('great_clock', (k) => dial(k, 58));

// ================================================================================================ cloth over the stalls
def('canopy', (k) => { // striped, tilted down to every side that has none beside it; a scalloped edge there
  const far = 40, hgt = (u, v) => { const d = Math.min(k.L ? far : u, k.R ? far : 16 - u, k.F ? far : v, k.B ? far : 16 - v); return -1.4 + 7.4 * Math.min(1, d / 16) ** 0.85; };
  const pale = t('m_canvas', '#f0e8d6', { two: 1 }), dy = [k.P.m.dye[0], k.P.m.dye[1], { two: 1 }];
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const x0 = i * 4, x1 = x0 + 4, z0 = j * 4, z1 = z0 + 4, p = [[x0, hgt(x0, z0), z0], [x1, hgt(x1, z0), z0], [x1, hgt(x1, z1), z1], [x0, hgt(x0, z1), z1]];
    const nx = (p[0][1] + p[3][1] - p[1][1] - p[2][1]) / 8, nz = (p[0][1] + p[1][1] - p[2][1] - p[3][1]) / 8; k.quad(p, [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], [nx, 1, nz], i % 2 ? pale : dy, { ao: 0 }); }
  const y = -1.4; for (let i = 0; i < 4; i++) { const a = i * 4, b = a + 4, m = i % 2 ? pale : dy, d = i % 2 ? 2.6 : 3.4;
    if (!k.F) k.front(a, y - d, b, y + 0.1, 0.1, m, [0, 0, 4, 4], { two: 1 }); if (!k.B) k.back(a, y - d, b, y + 0.1, 15.9, m, [0, 0, 4, 4], { two: 1 }); if (!k.L) k.left(a, y - d, b, y + 0.1, 0.1, m, [0, 0, 4, 4], { two: 1 }); if (!k.R) k.right(a, y - d, b, y + 0.1, 15.9, m, [0, 0, 4, 4], { two: 1 }); }
  if (!k.L && !k.F) k.rod([0.6, -1.6, 0.6], [0.6, -5, 0.6], 0.3, 'cord');
});

// ================================================================================================ what a square keeps for its people
def('stocks', (k) => { // three holes, and the middle one is not for a hand
  const w = k.s === 'ashen' || k.s === 'works' ? 'rust' : k.s === 'neo' || k.s === 'meridian' ? 'steel' : 'wood', d = k.s === 'works' ? 'bone' : 'wood2';
  k.box(0, 0, 4, 16, 1.6, 12, d); for (const x of [0.6, 13.6]) k.box(x, 1.6, 7, x + 1.8, 25, 9, d);
  k.box(0.2, 14.4, 6.8, 15.8, 18, 9.2, w); k.turned('x', k.v % 3 === 1 ? -26 : 0, [8, 18, 9], () => k.box(0.2, 18.1, 6.8, 15.8, 21.6, 9.2, w));
  for (const [x, r] of [[3.4, 1.05], [8, 1.9], [12.6, 1.05]]) for (const [z0, z1] of [[6.68, 6.82], [9.18, 9.32]]) k.roll('z', z0, z1, 18.05, x, r, 'black', { n: 10, ghost: 1 });
  k.box(-0.4, 17.4, 6.2, 1.2, 18.8, 9.8, 'cast'); k.prism(15.2, 16.4, 6.2, 0.9, 0.9, 1.8, 'cast', { n: 6 });
  k.front(5, 21.9, 11, 25.4, 6.9, t('d_notice', OWN), [0, 0, 16, 12]); k.box(4.8, 21.7, 6.95, 11.2, 25.6, 7.3, d);
  if (k.s === 'works' || k.s === 'ashen' || k.s === 'neo') { k.turned('y', 90, [3.4, 18, 8], () => arm(k, -4, 17.1, 8, 7.4, k.s === 'neo' ? '#e4e0da' : '#b8ab94')); k.alive('watch', [8, 18.2, 6.4], () => { k.prism(8, 16.6, 6, 1.4, 1.9, 1.4, enam('#d8d0c0', 0.5), { n: 8 }); k.prism(8, 18, 6, 1.9, 1.2, 2, enam('#d8d0c0', 0.5), { n: 8, nobase: 1 }); for (const q of [-0.7, 0.7]) k.box(8 + q - 0.3, 18, 3.9, 8 + q + 0.3, 18.5, 4.3, lit('#ffb060', 1), { ghost: 1 }); }); }
  else for (const [x, z] of [[4.4, 5.4], [10.4, 5.2], [7.8, 10.6]]) k.prism(x, 1.6, z, 0.9, 0.7, 0.7, enam('#8a9a3a', 0.2), { n: 5 });             // (what people threw)
});
def('swing', (k) => {
  const m = k.s === 'meridian' || k.s === 'neo' ? enam('#d8443a', 0.5) : k.s === 'ashen' ? 'rust' : 'wood', T = 30;
  k.roll('x', k.L ? 0 : 0.4, k.R ? 16 : 15.6, T, 8, 0.8, m, { n: 8 });
  for (const [on, x] of [[!k.L, 1], [!k.R, 15]]) if (on) for (const z of [0.4, 15.6]) k.rod([x, 0, z], [x, T + 0.4, 8], 1.1, m);
  k.alive('rideX', [8, T, 8], () => { for (const x of [3.6, 12.4]) k.rod([x, T, 8], [x, 8.6, 8], 0.3, k.c >= 1 ? 'cast' : 'cord', { ao: 0 }); k.box(3, 7.6, 5.8, 13, 8.6, 10.2, 'wood2'); });
});
def('rune_stone', (k) => { // older than whoever lives here
  const r = k.rand, s = sty(k), m = s === 'elder' ? t('m_stone', '#a8aca0', { g: 0.2 }) : s === 'stone' ? t('m_rough', '#4c4d56', {}) : s === 'ashen' ? 'rust' : s === 'works' ? 'bone' : t('m_rough', '#83878c', {}), g = { elder: '#aef0ff', stone: '#ffb45e', frost: '#9ad8ff', verdant: '#c8f07a', sun: '#ffd070', ashen: '#ff7a3a', works: '#ff6a4a', neo: '#ff6ad0' }[s] || '#bfe8ff';
  const lean = (r() - 0.5) * 5, H = 25 + r() * 6;
  k.turned('z', lean, [8, 0, 8], () => { k.box(2.6, -1, 5, 13.4, 9, 11, m); k.box(3.2, 9, 5.3, 12.9, 19, 10.8, m); k.box(3.9, 19, 5.6, 12.2, H - 3, 10.5, m); k.turned('z', 9, [8, H - 3, 8], () => k.box(4.4, H - 3.4, 5.9, 11.4, H, 10.2, m));
    const mark = lit(g, 1), RUNES = [[[0, 0, 0, 4], [0, 4, 2, 2.6], [0, 2.6, 2, 1.2]], [[0, 0, 0, 4], [2.4, 0, 2.4, 4], [0, 1.2, 2.4, 2.8]], [[1.2, 0, 1.2, 4], [1.2, 4, 0, 2.6], [1.2, 4, 2.4, 2.6]], [[0, 0, 2.4, 4], [2.4, 0, 0, 4]], [[0, 0, 0, 4], [0, 4, 2.2, 3], [2.2, 3, 0, 2], [0, 2, 2.2, 0]], [[1.2, 0, 1.2, 4], [0, 3, 2.4, 1]], [[0, 0, 0, 2.2], [0, 2.2, 2.4, 4], [2.4, 4, 2.4, 1.6]]];
    for (const side of [-1, 1]) for (let i = 0; i < 4; i++) { const y = 2.4 + i * 5.1, z = side < 0 ? [5, 5, 5.3, 5.6][i] - 0.12 : [11, 11, 10.8, 10.5][i] + 0.12, q = RUNES[Math.floor(r() * RUNES.length)], x = 6.8; for (const [a, b, c, d] of q) k.rod([x + a, y + b, z], [x + c, y + d, z], 0.62, mark, { ao: 0 }); } });
  for (const [x, z] of [[3.4, 4], [12.4, 11.6], [11.4, 4.2]]) k.prism(x, 0, z, 1.5, 0.9, 1 + r(), m, { n: 5 });
});
def('scarecrow', (k) => { // its head comes round when you walk by.  It is the wind
  const s = sty(k), r = k.rand, coat = pick(['#4a4238', '#5a3a30', '#3a4450', '#4a4a34'], r), cl = t('m_canvas', coat, { two: 1 }), post = s === 'ashen' || s === 'neo' || s === 'meridian' ? 'steel' : 'wood2';
  k.prism(8, 0, 8, 0.9, 0.8, 26, post, { n: 6 }); k.box(-3, 19.4, 7.4, 19, 20.6, 8.6, post);
  if (s === 'ashen' || s === 'works' || s === 'neo') { // (one that had nothing else left to be)
    k.prism(8, 13, 8, 3, 3.7, 7, enam('#c8c0b0', 0.4), { n: 8 }); k.prism(8, 11.4, 8, 1.4, 2.6, 1.6, 'steel', { n: 8 }); for (let i = 0; i < 5; i++) k.rod([7 + i * 0.6, 12, 7 + (i % 2)], [6 + i, 6.4 - (i % 3), 8 + (i % 2)], 0.35, ['cable', 'copper', enam('#b03030')][i % 3], { ao: 0 }); arm(k, -5, 18.6, 8, 9.6, '#c8c0b0'); k.turned('y', 180, [8, 19, 8], () => arm(k, -5, 18.6, 8, 9.6, '#b8b0a0'));
    k.alive('watch', [8, 23, 8], () => { k.prism(8, 21.4, 8, 1.7, 2.4, 2, enam('#d8d0c2', 0.5), { n: 8 }); k.prism(8, 23.4, 8, 2.4, 1.6, 2.8, enam('#d8d0c2', 0.5), { n: 8, nobase: 1 }); for (const q of [-0.95, 0.95]) k.box(8 + q - 0.42, 23.3, 5.35, 8 + q + 0.42, 24, 5.8, q < 0 ? lit('#8ae0ff', 1) : 'black', { ghost: 1 }); k.box(7.2, 22, 5.6, 8.8, 22.3, 5.9, 'black', { ghost: 1 }); });
  } else {
    k.alive('waveX', [8, 20, 8], () => { k.quad([[4.2, 8, 6.6], [11.8, 8, 6.6], [10.6, 20.4, 7], [5.4, 20.4, 7]], [[0, 16], [12, 16], [11, 0], [1, 0]], [0, 0, -1], cl); k.quad([[4.2, 7.4, 9.4], [11.8, 7.4, 9.4], [10.6, 20.4, 9], [5.4, 20.4, 9]], [[0, 16], [12, 16], [11, 0], [1, 0]], [0, 0, 1], cl); for (const q of [-1, 1]) { const x = 8 + q * 4; k.box(Math.min(x, x + q * 5.6), 18.2, 6.6, Math.max(x, x + q * 5.6), 21, 9.4, cl); } });
    for (const x of [-3, 18]) k.cross(x + 0.5, 8, 4.4, 17.4, 21.6, t('m_straw', '#d0b060', { two: 1 })); k.cross(8, 8, 6, 5.4, 9, t('m_straw', '#c8a850', { two: 1 }));
    k.alive('watch', [8, 23, 8], () => { k.prism(8, 21, 8, 1.6, 2.7, 2, 'sack', { n: 8 }); k.prism(8, 23, 8, 2.7, 1.9, 2.8, 'sack', { n: 8, nobase: 1 }); for (const q of [-1.1, 1.1]) { k.box(8 + q - 0.55, 23.2, 5.1, 8 + q + 0.55, 24.2, 5.5, 'black', { ghost: 1 }); k.box(8 + q - 0.14, 23.5, 5, 8 + q + 0.14, 23.8, 5.1, lit('#e8d8a0', 0.7), { ghost: 1 }); } for (let i = 0; i < 5; i++) k.box(6.4 + i * 0.7, 21.7, 5.3, 6.6 + i * 0.7, 22.6, 5.7, 'black', { ghost: 1 }); k.box(6.2, 22.05, 5.35, 9.8, 22.25, 5.75, 'black', { ghost: 1 }); k.prism(8, 25.6, 8, 4.4, 4.2, 0.5, t('m_straw', '#a8823a'), { n: 10 }); k.prism(8, 26.1, 8, 2.2, 1.6, 2.4, t('m_straw', '#a8823a'), { n: 8 }); });
  }
  if (r() < 0.7) k.alive('sweepY', [15, 21, 8], () => { k.box(13.8, 21.4, 7.2, 16.8, 23.2, 8.8, 'black'); k.box(12.6, 22.8, 7.4, 14.2, 24.3, 8.6, 'black'); k.box(11.4, 23.2, 7.8, 12.6, 23.7, 8.2, 'steel'); k.box(16.8, 21.8, 7.5, 18.6, 22.3, 8.5, 'black'); });
});

// ================================================================================================ gardens
const GREENS = ['#4a7a3a', '#3f6a38', '#5f8a42', '#48704a', '#6a7a3a', '#3a6a50'];
def('hedge', (k) => {
  const c = GREENS[k.v % 6], m = t('m_leaf', c), d = t('m_leaf', shade(c, 0.8)), fl = k.v >= 6 ? BLOOM[(k.v - 6) % 8] : null, r = rngOf(k.v * 31 + k.conn * 7 + 5), a = k.L ? 0 : 0.8, b = k.R ? 16 : 15.2, e = k.F ? 0 : 0.8, f = k.B ? 16 : 15.2;
  k.box(k.L ? 0 : 1.7, 0.4, k.F ? 0 : 1.7, k.R ? 16 : 14.3, 12.4, k.B ? 16 : 14.3, t('m_rough', shade(c, 0.42)), { ghost: 1 });
  k.box(a + (k.L ? 0 : 0.5), 0, e + (k.F ? 0 : 0.5), b - (k.R ? 0 : 0.5), 3, f - (k.B ? 0 : 0.5), d); k.box(a, 3, e, b, 13.4, f, m, { tex: { u: t('m_leaf', shade(c, 1.14)) } });
  for (let i = 0; i < 7; i++) { const x = a + 1 + r() * (b - a - 3), z = e + 1 + r() * (f - e - 3), w = 1.4 + r() * 1.6; k.box(x, 13.4, z, x + w, 13.8 + r() * 0.8, z + w, t('m_leaf', shade(c, 1.02 + r() * 0.2)), { ghost: 1 }); }
  if (fl) for (let i = 0; i < 9; i++) { const on = Math.floor(r() * 5), u = 1.4 + r() * 13, y = 4 + r() * 8.4, w = 0.6 + r() * 0.5, q = enam(shade(fl, 0.9 + r() * 0.2), 0.1); if (on === 0 && !k.F) k.box(u, y, e - 0.35, u + w, y + w, e, q, { ghost: 1 }); else if (on === 1 && !k.B) k.box(u, y, f, u + w, y + w, f + 0.35, q, { ghost: 1 }); else if (on === 2 && !k.L) k.box(a - 0.35, y, u, a, y + w, u + w, q, { ghost: 1 }); else if (on === 3 && !k.R) k.box(b, y, u, b + 0.35, y + w, u + w, q, { ghost: 1 }); else k.box(u, 13.4, u * 0.8 + 1, u + w, 14.2, u * 0.8 + 1 + w, q, { ghost: 1 }); }
});
function ball(k, x, y, z, r, m) { k.prism(x, y + r * 0.32, z, r * 0.7, r * 0.7, r * 1.36, t('m_rough', shade(m[1], 0.45)), { n: 8, ghost: 1 }); for (const [a, b, u, v] of [[0, 0.3, 0.45, 0.86], [0.3, 0.7, 0.86, 1], [0.7, 1.3, 1, 1], [1.3, 1.7, 1, 0.86], [1.7, 2, 0.86, 0.45]]) k.prism(x, y + a * r, z, u * r, v * r, (b - a) * r, m, { n: 10, nobase: a > 0, open: b < 2 }); }
def('topiary', (k) => {
  const i = k.v % 8, c = GREENS[(k.v >> 3) % 6], m = t('m_leaf', c), l = t('m_leaf', shade(c, 1.12)); k.prism(8, 0, 8, 4, 4.8, 4.6, i === 7 ? 'black' : t('m_glaze', '#b8744a', { g: 0.2 }), { n: 10, open: 1 }); k.prism(8, 4.2, 8, 4.4, 4.4, 0.05, t('m_rough', '#4a3524'), { n: 10, nobase: 1 });
  const stem = (y0, y1) => k.prism(8, y0, 8, 0.7, 0.6, y1 - y0, 'wood2', { n: 6 });
  if (i === 0) { stem(4, 14); ball(k, 8, 13, 8, 6.2, m); }
  else if (i === 1) { k.prism(8, 5, 8, 4.2, 0.3, 21, t('m_rough', shade(c, 0.45)), { n: 8, ghost: 1 }); k.prism(8, 5, 8, 5.2, 0.5, 24, m, { n: 10 }); }
  else if (i === 2) { stem(4, 28); for (let j = 0; j < 30; j++) { const a = j * 0.56, R = 3.1 * (1 - j / 38), y = 4.8 + j * 0.78, s = 2.9 * (1 - j / 44); k.box(8 + S(a) * R - s, y, 8 + C(a) * R - s, 8 + S(a) * R + s, y + 1.5, 8 + C(a) * R + s, j % 2 ? m : l, { ghost: 1 }); } }
  else if (i === 3) { stem(4, 26); ball(k, 8, 5, 8, 5, m); ball(k, 8, 15.4, 8, 3.7, l); ball(k, 8, 23.2, 8, 2.4, m); }
  else if (i === 4) { k.prism(8, 4.4, 8, 2.8, 2.1, 20, t('m_rough', shade(c, 0.45)), { n: 4, off: 0, ghost: 1 }); k.prism(8, 4.4, 8, 3.6, 2.8, 20, m, { n: 4, off: 0 }); k.prism(8, 24.4, 8, 2.8, 0.1, 5, l, { n: 4, off: 0 }); }
  else if (i === 5) { ball(k, 8, 5, 9, 4.8, m); ball(k, 8, 12.8, 6.6, 3.2, l); for (const q of [-1.3, 1.3]) k.turned('z', q * -8, [8 + q, 18, 7], () => k.box(7.3 + q, 18, 6.4, 8.7 + q, 25, 7.8, m)); }                                                   // (a hare)
  else if (i === 6) { k.prism(8, 5, 8, 3, 2, 16, t('m_rough', shade(c, 0.45)), { n: 8, ghost: 1 }); k.prism(8, 5, 8, 4, 2.4, 11, m, { n: 8 }); k.prism(8, 16, 8, 3.4, 3.8, 5, m, { n: 8 }); for (const q of [-1, 1]) k.rod([8 + q * 3.6, 20.4, 8], [8 + q * 6.4, 13.4, 6.6], 2.1, m); k.alive('watch', [8, 24, 8], () => ball(k, 8, 21.6, 8, 2.7, l)); }                                      // (a guest)
  else { k.prism(8, 4.6, 8, 2, 3, 8.4, t('m_rough', shade(c, 0.45)), { n: 6, ghost: 1 }); k.prism(8, 4.6, 8, 2.8, 3.9, 9, m, { n: 6 }); for (let j = 0; j < 4; j++) { const x = 4.4 + j * 2.4; k.rod([x, 13, 8], [x + (j - 1.5) * 0.5, 20.6 + (j === 1 || j === 2 ? 3 : 0.6), 7.4], 1.9, j % 2 ? l : m); k.rod([x + (j - 1.5) * 0.5, 20.2 + (j === 1 || j === 2 ? 3 : 0.6), 7.4], [x + (j - 1.5) * 0.8, 23.4 + (j === 1 || j === 2 ? 3 : 0.4), 5.2], 1.6, m); } k.rod([11.6, 9, 8], [15, 14.6, 6.6], 2, l); }      // (a hand, coming up)
});

// ================================================================================================ where they lie
def('coffin', (k) => { // two cells long: a foot and a head
  const s = sty(k), m = s === 'neo' || s === 'meridian' ? enam(s === 'neo' ? '#1c1c22' : '#e8e6e0', 0.7) : s === 'ashen' || s === 'works' ? 'rust' : 'panel', tr = k.c >= 2 ? 'gold' : 'cast', z0 = k.F ? 0 : 1, z1 = k.B ? 16 : 15, solo = !k.F && !k.B, ajar = k.v % 4 === 1;
  const x = (z) => (k.F && !k.B ? 5 - z * 0.12 : !k.F && k.B ? 3.2 - (16 - z) * -0.09 : 4); const a = 4.2, b = 11.8;
  k.box(a, 0, z0, b, 6.6, z1, m, { tex: { u: 'black' } }); k.turned('y', ajar ? 9 : 0, [8, 7, 8], () => { k.box(a - 0.5, 6.7, z0 - (k.F ? 0 : 0.5), b + 0.5, 7.6, z1 + (k.B ? 0 : 0.5), m); k.box(a + 0.7, 7.6, z0 + (k.F ? 0 : 0.8), b - 0.7, 8.5, z1 - (k.B ? 0 : 0.8), m); if (!k.F || solo) { k.box(7.5, 8.5, z0 + 2, 8.5, 8.8, z0 + 9, tr); k.box(5.8, 8.5, z0 + 3.8, 10.2, 8.8, z0 + 4.8, tr); } });
  for (const z of [4, 11]) for (const q of [a - 0.4, b]) k.box(q, 3, z, q + 0.4, 3.8, z + 2.6, tr, { ghost: 1 });
  if (ajar && (s === 'ashen' || s === 'works' || s === 'neo' || s === 'stone' || s === 'hearth')) for (let i = 0; i < 4; i++) k.box(b - 0.2, 6.2, 5 + i * 0.75, b + 1.3, 6.8, 5.5 + i * 0.75, s === 'hearth' || s === 'stone' ? 'bone' : enam('#cfc8bc', 0.6), { ghost: 1 });            // (four fingers on the rim)
  if (x(0) < 0) k.box(0, 0, 0, 1, 1, 1, m);
});
def('niche_wall', (k) => { // ashes, each behind its little door
  const s = sty(k), m = s === 'neo' || s === 'meridian' ? enam(s === 'neo' ? '#2a2b33' : '#dadcdd', 0.5) : s === 'ashen' ? 'rust' : 'stone', L = k.L ? 0 : 0.6, R = k.R ? 16 : 15.4, r = rngOf(k.v * 97 + 3), led = s === 'neo' || s === 'meridian' || s === 'elder';
  k.box(L, 0, 7, R, 16, 16, m); if (!k.U) k.box(L - (k.L ? 0 : 0.6), 14.6, 6, R + (k.R ? 0 : 0.6), 16, 16, m); if (!k.D) k.box(L - (k.L ? 0 : 0.4), 0, 6.2, R + (k.R ? 0 : 0.4), 1.4, 16, m);
  for (const y of [1.8, 8.4]) for (const x of [1.2, 8.6]) { const q = r(); k.box(x, y, 6.6, x + 6.2, y + 5.8, 7.05, k.c >= 2 ? t('m_marble', '#e8e2d6', { g: 0.4 }) : s === 'ashen' ? 'tin' : t('m_stone', '#a8a094')); k.front(x + 1, y + 2.6, x + 5.2, y + 4.8, 6.56, t('d_epitaph', OWN)); if (led) k.box(x + 2.4, y + 0.8, 6.4, x + 3.8, y + 1.4, 6.6, lit(q < 0.12 ? '#ff5a4a' : pick(['#8ad0ff', '#ffd08a', '#b8ffb0'], r), q < 0.75 ? 1 : 0.15), { ghost: 1 }); else { k.prism(x + 3.1, y + 0.3, 5.9, 0.35, 0.35, 1.1, enam('#efe6d0', 0.1), { n: 6 }); if (q < 0.55) k.alive('flicker', [x + 3.1, y + 1.4, 5.9], () => k.prism(x + 3.1, y + 1.4, 5.9, 0.26, 0.03, 0.9, lit('#ffc860', 1), { n: 5 })); } }
});

// ================================================================================================ the mine, the camp
def('rail_track', (k) => {
  const ns = k.F || k.B || !(k.L || k.R), ew = k.L || k.R, m = k.s === 'ashen' ? 'rust' : 'steel', w = 'wood2';
  const one = () => { for (const z of [0.8, 4.9, 9, 13.1]) k.box(1.2, 0, z, 14.8, 0.7, z + 2.1, w); for (const x of [3.2, 11.8]) { k.box(x, 0.7, 0, x + 1, 1.5, 16, m); k.box(x - 0.2, 0.7, 0, x + 1.2, 0.85, 16, m, { ghost: 1 }); } };
  if (ns) one(); if (ew) k.turned('y', 90, [8, 0, 8], one);
});
def('ore_tub', (k) => {
  const m = k.s === 'ashen' || k.c === 0 ? 'rust' : 'cast', r = k.rand, c = ['#4a4a4e', '#a8744a', '#c8a040', '#7a9aa8'][k.v % 4];
  for (const z of [3.4, 12.6]) { k.roll('x', 2, 14, 2.2, z, 0.5, 'steel', { n: 6 }); for (const x of [2, 13]) k.roll('x', x, x + 1, 2.2, z, 2.1, 'steel', { n: 10, cap: t('d_wheel2', OWN) }); }
  k.box(3, 3, 1.6, 13, 4.2, 14.4, m); for (const [x0, z0, x1, z1] of [[1.2, 1, 14.8, 2], [1.2, 14, 14.8, 15], [1.2, 2, 2.2, 14], [13.8, 2, 14.8, 14]]) k.box(x0, 4.2, z0, x1, 12, z1, m); k.box(0.8, 11.4, 0.6, 15.2, 12.3, 1.2, 'steel', { ghost: 1 }); k.box(0.8, 11.4, 14.8, 15.2, 12.3, 15.4, 'steel', { ghost: 1 });
  k.box(2.2, 4.2, 2, 13.8, 10.4, 14, t('m_rough', shade(c, 0.8))); for (let i = 0; i < 12; i++) { const x = 3 + r() * 8.4, z = 2.6 + r() * 9, w = 1.4 + r() * 1.7; k.turned('y', r() * 80, [x, 10, z], () => k.box(x, 10.2, z, x + w, 11.2 + r() * 1.8, z + w, t('m_rough', shade(c, 0.85 + r() * 0.4)), { ghost: 1 })); }
  if (k.s === 'ashen' || k.s === 'works') k.turned('z', 64, [9, 11, 8], () => arm(k, 6, 11, 8, 8, '#c8bca8'));
});
def('departure_board', (k) => {                               // a board of leaves that turn over: a line for every place one can go to
  const s = sty(k), led = s === 'neo' || s === 'meridian' || s === 'elder', m = s === 'ashen' ? 'rust' : led ? enam('#23252c', 0.4) : s === 'hearth' || s === 'verdant' || s === 'frost' ? 'wood' : 'cast', r = rngOf(k.v * 131 + (k.L ? 7 : 0) + (k.R ? 13 : 0) + 5);
  const L = k.L ? 0 : 0.6, R = k.R ? 16 : 15.4, ink = led ? t('d_leaves', s === 'neo' ? '#ffb43c' : s === 'elder' ? '#8af0ff' : '#ffd27a', { e: 0.95 }) : t('d_leaves', '#f4ecd4', { e: 0.3 });
  if (!k.L) { k.box(0.6, 0, 6.8, 2, 13, 9.2, m); k.box(0, 0, 6, 2.6, 1, 10, m); } if (!k.R) { k.box(14, 0, 6.8, 15.4, 13, 9.2, m); k.box(13.4, 0, 6, 16, 1, 10, m); }
  k.box(L, 12, 6.6, R, 31, 9.6, m); k.box(L - (k.L ? 0 : 0.5), 30.4, 6, R + (k.R ? 0 : 0.5), 31.8, 10, k.c >= 2 ? 'trim' : m);
  for (const z of [6.5, 9.66]) { const face = z < 8 ? 'front' : 'back'; k[face](L + (k.L ? 0 : 1), 13, R - (k.R ? 0 : 1), 30, z, 'black', [0, 0, 4, 4]); }
  for (let i = 0; i < 6; i++) { const y = 27.4 - i * 2.7; for (let j = 0; j < 7; j++) { const x = 1.7 + j * 1.86; if (r() < 0.12) continue; const u = Math.floor(r() * 4) * 4, v = Math.floor(r() * 4) * 4, q = () => { k.box(x, y, 6.1, x + 1.6, y + 2.2, 6.5, t('m_enamel', '#16171b', { g: 0.4 }), { ghost: 1 }); k.front(x, y, x + 1.6, y + 2.2, 6.05, ink, [u, v, u + 4, v + 4]); }; if (!led && r() < 0.16) k.alive('flap', [x, y + 2, 6.3], q); else q(); } }
  k.box(L + (k.L ? 0 : 1), 11.2, 6.2, R - (k.R ? 0 : 1), 12, 6.8, lit(led ? '#ff4a3a' : '#ffcf8a', 0.7));
});
def('camp_tripod', (k) => {
  for (let i = 0; i < 3; i++) { const a = (i / 3) * TAU; k.rod([8 + S(a) * 7, 0, 8 + C(a) * 7], [8 - S(a) * 0.6, 25, 8 - C(a) * 0.6], 0.8, 'wood2'); } k.prism(8, 22.4, 8, 0.9, 0.9, 1.6, 'cord', { n: 6 });
  for (let i = 0; i < 7; i++) { const a = (i / 7) * TAU; k.prism(8 + S(a) * 4.6, 0, 8 + C(a) * 4.6, 1.2, 0.8, 1.2, t('m_rough', '#77746e'), { n: 5 }); } for (const a of [0, 60, 120]) k.turned('y', a, [8, 0, 8], () => k.roll('x', 4, 12, 0.9, 8, 0.7, t('m_bark', '#4a3424'), { n: 6 }));
  k.alive('flicker', [8, 1, 8], () => { k.cross(8, 8, 6, 1, 7.4, t('m_flame', OWN, { two: 1, e: 1 })); }); k.prism(8, 0.9, 8, 2.4, 1.4, 0.8, t('m_ember', OWN, { e: 0.9 }), { n: 6 });
  k.rod([8, 23, 8], [8, 13.6, 8], 0.3, 'cast'); k.alive('swingX', [8, 22, 8], () => { k.prism(8, 8, 8, 2.6, 3.6, 2, 'cast', { n: 10 }); k.prism(8, 10, 8, 3.6, 3.2, 2.2, 'cast', { n: 10, nobase: 1, open: 1 }); k.prism(8, 11.6, 8, 3.1, 3.1, 0.05, liq('#8a5a30'), { n: 10, nobase: 1 }); for (const q of [-3.2, 3.2]) k.rod([8 + q, 12, 8], [8, 15.4, 8], 0.3, 'cast'); }); steam(k, 8, 12.4, 8, 5);
});
if (!mtl || !mixc) throw new Error('kit');

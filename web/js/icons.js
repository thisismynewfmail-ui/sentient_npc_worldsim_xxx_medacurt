// Rust & Bloom's interface icons. Every button, meter, tab, notice, weather, season, mode, skill, act and outfit slot of
// the HUD and the windows has one: a small vector picture on a 24 x 24 grid, cut the way the ship's own signs are - straight
// edges, chamfered corners, a line of black round each - in the screens' own colours: mint for what is simply there, red
// for blood and danger, amber for light, heat and money, ice blue for water, cold and glass, violet for the mind, bare
// metal for machinery. They reach the page as CSS classes (installIcons(): `<i class="ri ri-food">`, one background image
// each), so an icon is just an element: crisp at any size, no image files, nothing to load. iconUrl(name) is the same
// picture as a data URL (for an SVG <image>, an <img> or a canvas). Nothing here touches the page until installIcons().
import { h } from './util.js';

const INK = '#00120c';

// gradients: light from above, [highlight, body, shade]
const GRAD = {
  mt: ['#a8ffe8', '#01febd', '#00a07a'],      // mint: the screens' own light
  dm: ['#3bdcb2', '#0c9b78', '#065341'],      // mint, dimmed
  tl: ['#0e7259', '#06473a', '#02241b'],      // a teal field
  am: ['#fff3c4', '#ffb43c', '#b9590e'],      // the amber light
  rd: ['#ff9dac', '#f2224a', '#7e0522'],      // blood red
  cy: ['#ecfeff', '#6bf0f9', '#1c8fb4'],      // ice blue: water, glass, cold
  bl: ['#c0e4ff', '#469fe6', '#174a86'],      // blue
  vi: ['#f1e0ff', '#b880ff', '#582aa0'],      // violet: the mind
  st: ['#f3f5f9', '#a9adbc', '#51545f'],      // bare metal
  dk: ['#73768a', '#383a42', '#16171b'],      // dark metal
  gr: ['#e9ffc8', '#8ff060', '#2c842c'],      // living green
  pk: ['#ffe0ec', '#f27aa8', '#98295e'],      // petal pink
  wh: ['#ffffff', '#dcf5ee', '#8fb5ab'],      // white, bone
  ru: ['#f0b488', '#b5663a', '#57280f'],      // rust
  gh: ['#12876b', '#0b6450', '#063b2f'],      // a silhouette: what goes in an empty slot
  cl: ['#ffffff', '#cfdde6', '#7a8d9c'],      // cloud
  sm: ['#a3afbb', '#5c6875', '#2a323b'],      // storm cloud
  ch: ['#73837a', '#1d2622', '#040605'],      // chitin (the Hollow)
  ag: ['#efffe4', '#62ff95', '#0b6a33'],      // lumen green
  lv: ['#f6efff', '#b69cff', '#56398f'],      // lavender (the hush)
  ar: ['#fff0c0', '#e0962e', '#7a3c08'],      // amber resin
  bn: ['#fffbf2', '#efdfba', '#bea275'],      // bone
};

const r2 = (v) => Math.round(v * 100) / 100;
const paint = (c) => (!c ? 'none' : (c[0] === '#' || c.startsWith('rgb') || c.startsWith('url') || c === 'none') ? c : `url(#${c})`);
const op = (o) => (o === undefined || o === null ? '' : ` opacity="${o}"`);

// ---------------------------------------------------------------------------------------------- drawing words
// P: a filled shape with its line of black; F: a flat fill; L: a line; LO: a line with black round it
const P = (d, g, w = 1.1) => `<path d="${d}" fill="${paint(g)}" fill-rule="evenodd" stroke="${INK}" stroke-width="${w}" stroke-linejoin="miter" stroke-miterlimit="3"/>`;
const F = (d, c, o) => `<path d="${d}" fill="${paint(c)}" fill-rule="evenodd"${op(o)}/>`;
const L = (d, c, w = 1.4, o, dash) => `<path d="${d}" fill="none" stroke="${paint(c)}" stroke-width="${w}" stroke-linejoin="miter" stroke-miterlimit="4"${dash ? ` stroke-dasharray="${dash}"` : ''}${op(o)}/>`;
const LO = (d, c, w = 2) => `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${r2(w + 1.8)}" stroke-linejoin="miter" stroke-miterlimit="4" stroke-linecap="square"/>` + L(d, c, w);
const C = (x, y, r, g, w = 1.1) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${paint(g)}" stroke="${INK}" stroke-width="${w}"/>`;
const CF = (x, y, r, c, o) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${paint(c)}"${op(o)}/>`;
const RING = (x, y, r, c, w = 2) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${INK}" stroke-width="${r2(w + 1.6)}"/><circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${paint(c)}" stroke-width="${w}"/>`;
const R = (x, y, w, hh, rx, g, sw = 1.1) => `<rect x="${x}" y="${y}" width="${w}" height="${hh}" rx="${rx}" fill="${paint(g)}" stroke="${INK}" stroke-width="${sw}"/>`;
const RF = (x, y, w, hh, rx, c, o) => `<rect x="${x}" y="${y}" width="${w}" height="${hh}" rx="${rx}" fill="${paint(c)}"${op(o)}/>`;
const E = (x, y, rx, ry, g, rot = 0, w = 1) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${paint(g)}" stroke="${INK}" stroke-width="${w}"${rot ? ` transform="rotate(${rot} ${x} ${y})"` : ''}/>`;
const HI = (d, w = 1, o = 0.6) => L(d, '#ffffff', w, o);
const T = (tr, body) => `<g transform="${tr}">${body}</g>`;
const FLIP = (body) => T('matrix(-1 0 0 1 24 0)', body);          // ... mirrored
const both = (body) => body + FLIP(body);

// a star: n points, outer and inner radius (ro may be a list, for a jagged burst)
function star(cx, cy, ro, ri, n, rot = -90) {
  const pts = [], ros = Array.isArray(ro) ? ro : [ro];
  for (let i = 0; i < n * 2; i++) {
    const a = (rot + i * 180 / n) * Math.PI / 180, r = i % 2 ? ri : ros[(i / 2) % ros.length];
    pts.push(r2(cx + Math.cos(a) * r) + ' ' + r2(cy + Math.sin(a) * r));
  }
  return 'M' + pts.join('L') + 'Z';
}
// a plate of n sides; the octagon (n 8, rot 22.5) and the hexagon (n 6) most of all
function poly(cx, cy, r, n = 6, rot = -90) {
  const pts = [];
  for (let i = 0; i < n; i++) { const a = (rot + i * 360 / n) * Math.PI / 180; pts.push(r2(cx + Math.cos(a) * r) + ' ' + r2(cy + Math.sin(a) * r)); }
  return 'M' + pts.join('L') + 'Z';
}
const OCT = (cx, cy, r) => poly(cx, cy, r, 8, 22.5);
// a gear wheel: n square teeth
function gear(cx, cy, ro, ri, n, hole = 0) {
  const pts = [], st = Math.PI * 2 / n;
  for (let i = 0; i < n; i++) {
    const a = i * st - Math.PI / 2;
    for (const [r, k] of [[ri, -0.29], [ro, -0.19], [ro, 0.19], [ri, 0.29]]) pts.push(r2(cx + Math.cos(a + k * st) * r) + ' ' + r2(cy + Math.sin(a + k * st) * r));
  }
  return 'M' + pts.join('L') + 'Z' + (hole ? OCT(cx, cy, hole) : '');
}
// a drop cut like a stone: its point at the top; and its left facet
const drop = (x, y, s = 1) => `M${r2(x)} ${r2(y - 9.4 * s)}L${r2(x + 6 * s)} ${r2(y + 0.4 * s)}V${r2(y + 4.4 * s)}L${r2(x + 3 * s)} ${r2(y + 8 * s)}H${r2(x - 3 * s)}L${r2(x - 6 * s)} ${r2(y + 4.4 * s)}V${r2(y + 0.4 * s)}Z`;
const DROP = (x, y, s, g, w = 1.1) => P(drop(x, y, s), g, w) + F(`M${r2(x)} ${r2(y - 7.4 * s)}L${r2(x - 4.6 * s)} ${r2(y + 0.8 * s)}V${r2(y + 3.6 * s)}L${r2(x - 1.4 * s)} ${r2(y + 1.4 * s)}Z`, '#ffffff', 0.34);

const HEART = 'M12 21.2 2.4 11.8V7.2L6.2 3.4h3.6L12 5.6l2.2-2.2h3.6l3.8 3.8v4.6z';
const heart = (x, y, s, g, w = 1.1) => T(`translate(${x} ${y}) scale(${s}) translate(-12 -12)`, P(HEART, g, r2(w / s)) + F('M12 5.6 9.8 3.4H6.2L2.4 7.2l4.8 1.6z', '#ffffff', 0.38) + F('M12 21.2 2.4 11.8l4.8-3 4.8 3.8z', '#000000', 0.14));
const SHIELD = 'M12 1.8 20.4 4.8v8.4L12 22.2 3.6 13.2V4.8z';
const CROSS = (x, y, s) => { const a = r2(1.9 * s), b = r2(5.4 * s); return `M${r2(x - a)} ${r2(y - b)}h${r2(2 * a)}v${r2(b - a)}h${r2(b - a)}v${r2(2 * a)}h${r2(a - b)}v${r2(b - a)}h${r2(-2 * a)}v${r2(a - b)}h${r2(a - b)}v${r2(-2 * a)}h${r2(b - a)}z`; };
const PIN = (x, y, s) => `M${r2(x)} ${r2(y + 10 * s)}L${r2(x - 5.8 * s)} ${r2(y + 0.6 * s)}V${r2(y - 4 * s)}L${r2(x - 2.6 * s)} ${r2(y - 7.4 * s)}H${r2(x + 2.6 * s)}L${r2(x + 5.8 * s)} ${r2(y - 4 * s)}V${r2(y + 0.6 * s)}Z`;
// a head and shoulders; a plate with a sign cut out of it; a screen in its metal
const bust = (x, y, s, g, w = 1.1) => T(`translate(${x} ${y}) scale(${s})`, P('M-2.7-9.6h5.4L5-7.2v4.4L2.4.2h-4.8L-5-2.8v-4.4z', g, r2(w / s)) + P('M-9.2 9.4V5.8L-4.8 2h9.6l4.4 3.8v3.6z', g, r2(w / s)));
const PLATE = (g) => P('M5.4 2.4h13.2l3 3v13.2l-3 3H5.4l-3-3V5.4z', g);
const SCREEN = (x, y, w, hh, c = '#00281e') => R(x, y, w, hh, 0, 'dk') + RF(x + 1.7, y + 1.7, w - 3.4, hh - 3.4, 0, c);
const CRESCENT = (x, y, s) => T(`translate(${x} ${y}) scale(${s}) translate(-12 -12)`, P('M13.4 2.2 8 4.2 4.4 8.6 3.8 14l2.6 5 4.6 2.8 5.2-.2 4.4-2.8-4.6-.6-3.6-2.8-1.6-4.2.4-5z', 'cy', r2(1.1 / s)) + F('M13.4 2.2 8 4.2 4.4 8.6 3.8 14l3.6-1.6 1-5z', '#ffffff', 0.45));

// each icon, by name. Some stand for the same thing under more than one name (what the server says, what a window calls it)
const I = {};

// -- the body: vitals, needs and what is wrong
I.health = heart(12, 12, 1, 'rd');
I.blood = DROP(12, 12.6, 1.06, 'rd');
I.stamina = P('M14.2 1.4 4.4 13.4h5.9L8.4 22.6 19.6 9.9h-6.3z', 'am') + F('M14.2 1.4 4.4 13.4h5.9l1-2.4z', '#ffffff', 0.4);
I.food = P('M4.6 2.2h1.7v5.4h1.2V2.2h1.8v5.4h1.2V2.2h1.7v7.2l-1.9 2.2V22H6.5V11.6L4.6 9.4z', 'mt') + P('M15 2.2l2.4.8 2.2 4.6v6h-1.9V22H15z', 'mt');
I.water = F('M6.2 10.4l2.9-1.2 2.9 1.4 2.9-1.4 2.9 1.2-1.4 9.8H7.6z', 'cy') + LO('M4.6 3h14.8l-2.4 18H7z', '#d9fbff', 1.3) + HI('M8 5.4l1.2 9.4', 1.2, 0.7);
I.energy = P('M2.4 6.6h16.4v10.8H2.4z', 'dk') + P('M18.8 9.6h2.9v4.8h-2.9z', 'st') + RF(4.5, 8.8, 3.4, 6.4, 0, 'mt') + RF(9, 8.8, 3.4, 6.4, 0, 'mt') + RF(13.5, 8.8, 3.4, 6.4, 0, 'dm');
const THERMO = (c) => P('M9.2 3.8 10.8 2h2.4l1.6 1.8v9.5l2.4 2.4v3.6L14 22.4h-4l-3.2-3.1v-3.6l2.4-2.4z', 'st') + F('M11 6h2v8.6l2 1.9v2l-1.8 1.8h-2.4L9 18.5v-2l2-1.9z', c);
I.warmth = THERMO('rd') + L('M17.4 5.6h3.4M17.4 8.9h2.2M17.4 12.2h3.4', '#01febd', 1.5);
I.cold = THERMO('cy') + LO('M19.6 3.6v7.2M16.5 5.4l6.2 3.6M16.5 9l6.2-3.6', '#dffaff', 1.1);
I.hot = THERMO('rd') + P('M19.4 3.2l2.8 4v3l-1.8 2h-2.4l-1.6-2V8l1.8 1.2z', 'am', 0.9);
I.hygiene = P('M9.9 1.6h4.2v4.2h3.7l3.2 4.8H3l3.2-4.8h3.7z', 'mt') + LO('M6.2 13.4v2.4M12 13.4v2.4M17.8 13.4v2.4M9 18.4v2.6M15 18.4v2.6', '#6bf0f9', 1.7);
I.bladder = P('M3.6 2.4h5.8v9.2H3.6z', 'st') + P('M3 11.4h18.4v2.8L17.6 18h-2.4v3.8H7.6V18L3 14.4z', 'wh') + RF(9.4, 9.2, 11.2, 2.2, 0, 'mt');
I.pain = P(star(12, 12, [11, 8], 4.4, 9), 'rd') + F(star(12, 12, 5.4, 2.4, 9, -70), 'am');
I.alcohol = P('M9.7 1.6h4.6v5.8l3.4 3.4v11.6H6.3V10.8l3.4-3.4z', 'am') + F('M6.9 13h10.2v5H6.9z', INK, 0.78) + L('M8.8 15.5h6.4', '#ffd984', 1.2) + F('M9.7 1.6h4.6v2.4H9.7z', INK, 0.55);
I.air = both(P('M2.4 17.6 4.6 8.8l3.6-2.6 1.8 1.4v7l1 3.4-3.2 3.6H4.2l-1.8-1.6z', 'cy')) + LO('M12 1.8v7M12 8.6l-2.6 2.8M12 8.6l2.6 2.8', '#e8fbff', 1.5);
I.bleeding = DROP(8.4, 10.6, 0.88, 'rd') + DROP(17.4, 17, 0.56, 'rd');
I.nausea = LO('M12.4 12.2h1.9V9.3H9.5v5.8h8.1V6.1H6.3v12.2h14.2', '#9be36a', 1.9);
I.wet = DROP(6.6, 7.8, 0.52, 'cy') + DROP(17.4, 8.8, 0.52, 'cy') + DROP(12, 17, 0.6, 'cy');
I.pulse = SCREEN(1.6, 3.8, 20.8, 16.4) + L('M3.6 12.6h4.2l1.7-3.8 2.5 7.6 2.3-9.8 1.7 6h4.4', '#01febd', 1.7);
I.effect = P('M9.4 1.8h5.2v6.6l5.2 9.4v4.4H4.2v-4.4l5.2-9.4z', 'rgba(205,190,255,.28)') + F('M7.6 13.4h8.8l2.4 4.8v3H5.2v-3z', 'vi') + L('M8.2 2.4h7.6', '#e9ddff', 1.8) + CF(10, 17.6, 1, '#ffffff', 0.8) + CF(13.6, 16, 0.8, '#ffffff', 0.7);
I.weapon = P('M1.8 6.4h16.6l1.2-1.6h1.8v1.6h1v5h-8.6l-.9 3.4H9.4l-1.3 6.4H3.2l2-8.8-1.6-1H1.8z', 'st') + RF(11.2, 8, 6.2, 1.7, 0, '#01febd') + L('M9.8 11.6h2.8v1.8', INK, 1);
I.sitting = P('M5.2 2.4h2.9v9.4h10.2v3h-1.4v7h-2.7v-7H8.1v7H5.2z', 'mt');
I.sleep = CRESCENT(9.4, 13.4, 0.84) + LO('M14.6 2.8h4.6l-4.6 5h4.6', '#dffaff', 1.5) + LO('M19 10.6h3l-3 3.4h3', '#dffaff', 1.2);
I.garment = P('M8.2 2.6 2.4 6l2 5 2.5-1v11.6h10.2V10l2.5 1 2-5-5.8-3.4-1.5 2.4H9.7z', 'mt') + L('M12 6v15', INK, 0.9, 0.5);
I.wellbeing = P(SHIELD, 'mt') + F(CROSS(12, 11.2, 1.08), INK);

// -- standing in the world: bounty, god mode, the town, what people call you
const SKULL = (x, y, s, g, w = 1.1) => T(`translate(${x} ${y}) scale(${s})`, P('M-4.6-9h9.2L9-4.8v6.4L6 4.8v4.4H-6V4.8L-9 1.6v-6.4z', g, r2(w / s)) + F('M-6-2.8h4.2v4L-4 2.6-6 1.2zM6-2.8H1.8v4L4 2.6 6 1.2zM0 2.6 1.4 5h-2.8z', INK) + L('M-2.6 6.4v2.8M0 6.4v2.8M2.6 6.4v2.8', INK, 1.1));
I.bounty = P(OCT(12, 12, 11), 'rd') + L(OCT(12, 12, 8.8), '#ffd0d6', 0.8, 0.7) + SKULL(12, 12.2, 0.6, 'wh', 0.8);
I.god = LO('M6.4 3 9 1.6h6L17.6 3 15 4.4H9z', '#ffe9a6', 1) + P('M3.2 18.4 2 8.4l5.2 3.8L12 6l4.8 6.2L22 8.4l-1.2 10z', 'am') + P('M3.6 18.4h16.8v3.4H3.6z', 'am') + F('M12 19l1.4 1.1L12 21.2l-1.4-1.1z', '#f2224a') + F('M7 19l1.2 1.1L7 21.2l-1.2-1.1zM17 19l1.2 1.1-1.2 1.1-1.2-1.1z', '#00a07a');
I.crest = P(SHIELD, 'mt') + F('M7.8 6.4h1.9v1.7h1.4V6.4h1.8v1.7h1.4V6.4h1.9v4l-1.4 1v5.2H9.2v-5.2l-1.4-1z', INK);
I.standing = I.crest;
I.town = P('M1.8 21.8V11.4h4.6V6.8l3.4-3.6 3.4 3.6v6.4h2V8.6h7v13.2z', 'mt') + F('M8.6 8.4H11v2H8.6zM8.6 12.2H11v2H8.6zM17.2 11.2h2.6v1.9h-2.6zM17.2 14.8h2.6v1.9h-2.6zM3.6 14h1.6v1.8H3.6z', '#5a2c04') + F('M8.9 8.7h1.8v1.4H8.9zM17.5 15.1h2v1.3h-2z', '#ffd984') + F('M8.4 17.6h2.8v4.2H8.4z', INK);
const LEAF = (x, y, rot, g = 'gr') => T(`translate(${x} ${y}) rotate(${rot})`, P('M0-3.1 1.7 0 0 3.1-1.7 0z', g, 0.8));
I.laurel = both(LO('M11.4 21.2 6.6 18l-2-5.2.6-5.6', '#2c842c', 1.1) + LEAF(4.6, 7.2, -8) + LEAF(3.8, 11.8, -30) + LEAF(5.4, 16.2, -52) + LEAF(8.8, 19.8, -74)) + P(star(12, 10, 4.8, 2, 5), 'am', 0.9);
I.brand = P(SHIELD, 'rd') + L('M13.4 3 10.4 9l3.4 2.6-2.8 4.4 1.6 4.4', INK, 2) + F('M12 1.8 3.6 4.8v3.4L12 5z', '#ffffff', 0.25);

// -- the three modes, and the overseer's things
I.live = bust(12, 12.2, 1, 'mt') + F('M8.6 5.2h6.8v2.6H8.6z', INK, 0.72) + F('M9.4 5.8h2.6v1H9.4z', '#c9fff0');
I.overseer = P('M1.2 12 7 6h10l5.8 6L17 18H7z', 'tl') + L('M2.4 12 7.5 6.8h9l5.1 5.2-5.1 5.2h-9z', '#01febd', 1.4) + P(OCT(12, 12, 4.6), 'mt') + F(OCT(12, 12, 2), INK) + F('M12.6 9.4h1.9v1.9h-1.9z', '#ffffff') + LO('M12 1.4v2.2M5.4 2.6 6.8 4.6M18.6 2.6l-1.4 2', '#01febd', 1.4);
I.eye = I.overseer;
const CUBE = (x, y, s) => T(`translate(${x} ${y}) scale(${s})`, P('M0-9.6 8.6-4.9 0-.2-8.6-4.9z', 'mt', r2(1.1 / s)) + P('M-8.6-4.9 0-.2v9.8l-8.6-4.7z', 'dm', r2(1.1 / s)) + P('M8.6-4.9 0-.2v9.8l8.6-4.7z', 'tl', r2(1.1 / s)));
I.creative = CUBE(10.8, 13, 0.95) + P(star(19, 5.2, 4.4, 1.3, 4), 'am', 0.9);
I.menu = P('M3.4 4.4h17.2v3.2H3.4zM3.4 10.4h17.2v3.2H3.4zM3.4 16.4h17.2v3.2H3.4z', 'mt');
I.fly = both(P('M11 15.6 2.8 4.2l.4 5.2-2.2-.8 1.8 4.6-1.6-.1 4.2 5.1h3.4z', 'cy')) + P('M12 9.4l2 3.4v5.6l-2 2.4-2-2.4v-5.6z', 'st', 0.9);
I.capsule = T('rotate(-38 12 12)', P('M7.6 6.4H12v11.2H7.6L3 14V10z', 'cy') + P('M12 6.4h4.4L21 10v4l-4.6 3.6H12z', 'st') + bust(8.3, 12.2, 0.3, 'wh', 0.6) + L('M14.6 7v10', INK, 1, 0.6) + RF(16, 10.8, 2.6, 2.4, 0, '#01febd'));
I.stand = F('M7 18V3.4h10V18z', '#01febd', 0.2) + P('M2.4 19.2 6 16.4h12l3.6 2.8L18 22H6z', 'st') + bust(12, 11.6, 0.44, 'wh', 0.7) + LO('M4 7.4 7.6 5.6h8.8L20 7.4l-3.6 1.8H7.6zM4 13.6l3.6-1.8h8.8l3.6 1.8-3.6 1.8H7.6z', '#01febd', 1);
I.drag = P('M6.2 12.4V4.8h2.7V3h2.8V1.8h2.8V3h2.8v2.2h2.5v10.4L16.4 22.2H9.8L2.8 14.4l2-2.2z', 'mt') + L('M8.9 4.8v6.6M11.7 3v8.4M14.5 3v8.4M17.3 5.2v6.6', INK, 1);
I.hand = I.drag;
I.cutaway = P('M2.8 11.4h18.4v10.2H2.8z', 'dm') + RF(4.6, 13, 14.8, 7, 0, '#00281e') + L('M12.6 13v7M4.6 16.6h8', '#01febd', 1.3) + L('M1.8 9.2 12 2.2l10.2 7', '#ffb43c', 2, 1, '3.4 2.2') + bust(16.2, 17, 0.26, 'mt', 0.5);
I.target = LO('M2.8 8.2V2.8h5.4M15.8 2.8h5.4v5.4M21.2 15.8v5.4h-5.4M8.2 21.2H2.8v-5.4', '#01febd', 1.9) + P(OCT(12, 12, 4.4), 'am') + F(OCT(12, 12, 1.8), INK);
I.focus = I.target;
I.locate = LO('M2.8 8.2V2.8h5.4M15.8 2.8h5.4v5.4M21.2 15.8v5.4h-5.4M8.2 21.2H2.8v-5.4', '#01febd', 1.9) + bust(12, 12, 0.6, 'mt', 0.9);
I.bright = P(star(8.8, 15, [9, 7.4], 5.6, 8), 'am') + T('translate(5.4 -4.6)', CRESCENT(12.6, 12.4, 0.56));

// -- windows, and what you do in them
I.inventory = LO('M8.4 7V3.4h7.2V7', '#a9adbc', 1.7) + P('M2 9.2 4.2 7h15.6L22 9.2V19l-2.2 2.2H4.2L2 19z', 'mt') + F('M2.6 12.2h18.8v1.8H2.6z', INK, 0.75) + P('M9.8 10.6h4.4v5h-4.4z', 'am');
I.map = P('M1.8 4.8 8.4 2.4l7.2 2.2 6.6-2.2v16.8l-6.6 2.4-7.2-2.2-6.6 2.2z', 'mt') + F('M3.4 6l4.6-1.7v13.3l-4.6 1.6zM9 4.3l6 1.8v13.4l-6-1.8zM16 6.1l4.6-1.6v13.3L16 19.4z', '#00281e') + L('M3.4 9.6H8M5.6 9.6v8.6M9 8.4h3.6v4.8H15M12.6 13.2v5.4M16 10h4.6M18.2 10v4.4h-2.2', '#0fd6a4', 1.2) + P(OCT(18.4, 15.8, 1.9), 'rd', 0.8);
I.journal = P('M4.2 3.8 5.8 2.2h13.4v18l-1.6 1.6H4.2z', 'st') + RF(6.4, 4.6, 10.6, 10.2, 0, '#00402f') + L('M7.8 7h7.8M7.8 9.6h7.8M7.8 12.2h4.8', '#01febd', 1.3) + RF(6.4, 17, 4.4, 2.4, 0, '#ffb43c') + RF(12.6, 17, 4.4, 2.4, 0, '#01febd');
I.log = I.journal;
I.book = P('M12 6.2 8.8 4H1.8v15h7L12 21.2z', 'mt') + P('M12 6.2 15.2 4h7v15h-7L12 21.2z', 'dm') + L('M4 8h4.6M4 11.2h4.6M4 14.4h4.6M15.4 8H20M15.4 11.2H20M15.4 14.4H20', INK, 1.1, 0.7);
I.read = I.book;
// a ribbon cut from the amber light and the mint: a place kept in your address book
I.bookmark = P('M6 1.8h12v20.4L12 17l-6 5.2z', 'mt') + F('M6.6 5h10.8v3H6.6z', '#ffb43c') + F('M6.6 5h10.8v.8H6.6z', '#fff3c4');
// the address book: tabs down its edge, a map pin on its cover
I.addressbook = P('M4 2.2h13.6l1.8 1.8v17.8H4z', 'dm') + P('M4 2.2h3v19.6H4z', 'mt', 0.9) + RF(19.8, 5, 2, 3.4, 0, '#ffb43c') + RF(19.8, 10, 2, 3.4, 0, '#01febd') + RF(19.8, 15, 2, 3.4, 0, '#6bf0f9') + P(PIN(13, 10.6, 0.74), 'am', 0.9) + CF(13, 8.8, 1.3, INK);
I.party = bust(16.4, 10.4, 0.78, 'dm') + bust(8.8, 12.6, 0.92, 'mt');
I.people = I.party;
I.market = SCREEN(1.6, 3, 20.8, 18) + F('M5 14h2v4H5zM9 12.6h2v5.4H9z', '#f2224a') + F('M13 11h2v7h-2zM17 8.6h2V18h-2z', '#0c9b78') + L('M4.4 13.4l4.6-4 3.4 2 6-5.2', '#ffb43c', 1.6) + F('M20 4.8v4.4L16 5z', '#ffb43c');
I.stock = I.market;
I.exchange = I.market;
I.settings = P(gear(12, 12, 10.8, 8, 8), 'st') + P(OCT(12, 12, 4.4), 'dk') + F(OCT(12, 12, 2.2), '#01febd');
I.gear = I.settings;
I.system = I.settings;
I.gears = P(gear(9, 9.2, 8, 5.8, 8), 'st') + P(OCT(9, 9.2, 2.9), 'dk', 0.9) + P(gear(17.2, 17, 6, 4.4, 7), 'mt') + P(OCT(17.2, 17, 2), 'dk', 0.9);
I.pause = P('M5.4 3.6h4.8v16.8H5.4zM13.8 3.6h4.8v16.8h-4.8z', 'mt');
I.play = P('M6 2.8 20.6 12 6 21.2z', 'mt');
I.resume = I.play;
I.fast = P('M2.4 4.6 11.8 12l-9.4 7.4zM12.2 4.6 21.6 12l-9.4 7.4z', 'mt');
I.faster = P('M1 6.2 8.2 12 1 17.8zM8.4 6.2l7.2 5.8-7.2 5.8zM15.8 6.2 23 12l-7.2 5.8z', 'am');
I.fastest = P('M.8 6.6 7.2 12 .8 17.4zM7.4 6.6l6.4 5.4-6.4 5.4zM14 6.6l6.4 5.4-6.4 5.4zM20.6 6.6H23v10.8h-2.4z', 'am');
// a data disk: kept
I.save = P('M2.6 2.6h15.8l3 3v15.8H2.6z', 'mt') + P('M6.8 2.6h9v6.6h-9z', 'st', 0.9) + RF(12.4, 3.8, 2, 4, 0, INK) + F('M5.4 12.4h13.2v9H5.4z', INK, 0.82) + L('M7.4 15h9.2M7.4 18h6', '#01febd', 1.3);
I.seal = I.save;
I.door = P('M2.8 1.8h12.4v20.4H2.8z', 'dk') + P('M4.6 3.6l7.8 1.8v15L4.6 22z', 'mt') + RF(9.8, 12, 1.4, 2.6, 0, INK) + LO('M15.2 12h6M18 8.4l3.6 3.6-3.6 3.6', '#ffb43c', 1.9);
I.help = PLATE('mt') + L('M8 9.6V7.8l2-2h4l2 2v2.4l-4 2.8v1.8', INK, 2.6) + RF(10.6, 16.4, 2.8, 2.8, 0, INK);
I.camera = P('M7.6 6.4 9.2 3.8h5.6l1.6 2.6H22v13.4H2V6.4z', 'st') + P(OCT(12, 13, 5), 'dk') + F(OCT(12, 13, 3.2), 'cy') + RF(17.6, 8.4, 2.6, 1.8, 0, '#ffb43c');
I.screenshot = I.camera;
I.chat = P('M2 3.2h20v13H11.4L6 21.4v-5.2H2z', 'mt') + RF(6, 8.4, 2.7, 2.7, 0, INK) + RF(10.7, 8.4, 2.7, 2.7, 0, INK) + RF(15.4, 8.4, 2.7, 2.7, 0, INK);
I.talk = I.chat;
I.npc = I.chat;
const LENS = LO('M15.4 15.4l5.4 5.4', '#a9adbc', 3) + P(OCT(9.8, 9.8, 7.8), 'mt') + F(OCT(9.8, 9.8, 5.4), '#013429') + F('M6.2 9.6 8 6.6l3.4-1-3.8 5.6z', '#6bf0f9', 0.6);
I.inspect = LENS;
I.zoom_in = LENS + L('M6.4 9.8h6.8M9.8 6.4v6.8', '#ffffff', 1.9);
I.zoom_out = LENS + L('M6.4 9.8h6.8', '#ffffff', 1.9);
I.thoughts = P('M7.4 4.6 9.8 2h5.4l2.4 2.2h2.6l2 2.4v4.6l-2.4 2.8H4.4L1.8 11.4V7.2l2.2-2.6z', 'cy') + P('M6 16h3.6v3H6z', 'cy', 0.9) + P('M3 20.2h2.4v2.2H3z', 'cy', 0.8);
const WRENCH = P('M9.2 1.6v4.8L12 8.4l2.8-2V1.6l3 2.8v5.4L14.6 12v10.4H9.4V12L6.2 9.8V4.4z', 'st');
const HAMMER = P('M10.6 8.4h2.8v14h-2.8z', 'ru') + P('M5.4 2.2h11l2.4 2.8v3.6H5.4z', 'mt');
I.craft = T('rotate(42 12 12) translate(0 .2)', WRENCH) + T('rotate(-42 12 12) translate(0 .2)', HAMMER);
I.station = P('M2 6.4h20v3.8H2z', 'mt') + P('M3.6 10.2h3.6v11.2H3.6zM16.8 10.2h3.6v11.2h-3.6z', 'dm') + P('M7.2 13.4h9.6v2.6H7.2z', 'dm', 0.9) + P('M9.4 2h5.2v4.4H9.4z', 'am', 0.9);
I.sort = LO('M7.6 20.4V4.6M3.8 8.4l3.8-3.8 3.8 3.8M16.4 3.6v15.8M12.6 15.6l3.8 3.8 3.8-3.8', '#01febd', 1.9);
// the key that folds a window away: everything drawn in to the middle
I.close = LO('M12 2v7.6M12 22v-7.6M2 12h7.6M22 12h-7.6M9.6 7.2 12 9.8l2.4-2.6M9.6 16.8l2.4-2.6 2.4 2.6M7.2 9.6 9.8 12l-2.6 2.4M16.8 9.6 14.2 12l2.6 2.4', '#eef2f7', 1.3)
  + LO('M5 5l2.2 2.2M19 5l-2.2 2.2M5 19l2.2-2.2M19 19l-2.2-2.2', '#eef2f7', 1.2);
I.x = LO('M5.8 5.8l12.4 12.4M18.2 5.8 5.8 18.2', '#ff6d83', 2.6);
// round and back to where it began
I.reset = LO('M6.8 7.4A7.4 7.4 0 1 0 14 5.4', '#01febd', 2.3) + P('M15.2 1.2v8.6L8.4 5.4z', 'mt') + F(OCT(12.6, 12.8, 1.9), '#ffb43c');
I.back = P('M9.4 3.8v4.4h6.4l5.4 5v7h-4.8v-5l-2.6-2.4H9.4V17L2 10.4z', 'mt');
I.scales = LO('M12 3v16.4M4.4 6.6h15.2', '#a9adbc', 1.9) + both(P('M4.4 7 1 14.4l1.8 2.4H6l1.8-2.4z', 'mt') + F('M4.4 9.4 2.8 13.6H6z', INK, 0.7)) + P('M7 19h10v2.8H7z', 'st') + P('M10.4 1.4h3.2v3h-3.2z', 'am', 0.9);
I.law = I.scales;
I.trade = P('M1.6 8 8 2.4v3.4h12.4v4.4H8v3.4z', 'mt') + P('M22.4 16 16 10.4v3.4H3.6v4.4H16v3.4z', 'am');
const CURRENCY = (x, y, s, c = INK, w = 1.9) => T(`translate(${x} ${y}) scale(${s})`, `<circle r="3" fill="none" stroke="${c}" stroke-width="${w}"/>` + L('M-4.9-4.9l2.6 2.6M4.9-4.9 2.3-2.3M-4.9 4.9l2.6-2.6M4.9 4.9 2.3 2.3', c, w));
I.coin = P(OCT(12, 12, 11), 'am') + L(OCT(12, 12, 8.6), '#7a3a06', 0.9, 0.75) + CURRENCY(12, 12, 1);
I.money = I.coin;
I.wallet = P('M4.6 6.4 16 2.6l1.6 3.8z', 'am') + P('M2 6.4h18.4v15H2z', 'dm') + P('M13.4 11h9v5.6h-9L11.8 15v-2.4z', 'mt') + RF(14.2, 12.6, 2.6, 2.4, 0, INK);
// the purse on the monitor: a steel canister, its coins behind the glass
I.purse = P('M7.4 1.6h9.2v2.6l2.2 1.9v14.3l-1.9 2H7.1l-1.9-2V6.1l2.2-1.9z', 'st') + F('M7.6 7.6h8.8v11.2H7.6z', INK) + F('M8.6 16h6.8v1.9H8.6zM8.6 13.4h6.8v1.9H8.6zM8.6 10.8h6.8v1.9H8.6z', '#ffb43c') + F('M8.6 16h6.8v.6H8.6zM8.6 13.4h6.8v.6H8.6zM8.6 10.8h6.8v.6H8.6z', '#fff3c4')
  + RF(8.8, 2.6, 6.4, 1.2, 0, '#01febd') + HI('M6.4 7v12.6', 1, 0.7);
I.gift = P('M3.6 10.8h16.8v11H3.6z', 'mt') + P('M2.4 6.8h19.2v4H2.4z', 'mt') + F('M10.4 7.2h3.2v14.2h-3.2z', '#ffb43c') + P('M12 6.8 6.4 1.8 5 5.4zM12 6.8l5.6-5L19 5.4z', 'am');
I.heal = LO('M8.4 6V3h7.2v3', '#a9adbc', 1.6) + P('M2.2 6h19.6v15H2.2z', 'wh') + F(CROSS(12, 13.5, 1.05), 'rd');
I.portal = L(OCT(12, 12, 10), INK, 3.6) + L(OCT(12, 12, 10), 'vi', 2) + L(OCT(12, 12, 6.2), INK, 3) + L(OCT(12, 12, 6.2), 'vi', 1.7) + F(star(12, 12, 4.4, 1.3, 4), '#ffffff');
I.teleport = I.portal;
I.paw = P('M12 10.6 18 15.8v4.4l-2.6 1.6L12 20.4l-3.4 1.4L6 20.2v-4.4z', 'mt') + P('M4.4 7.6 6.8 10v2.8L4.4 14.6 2 12.2V9.4zM19.6 7.6 22 9.4v2.8l-2.4 2.4-2.4-1.8V10zM9 2l2.2 2.4v3L9 9.6 6.8 7.2v-3zM15 2l2.2 2.2v3L15 9.6l-2.2-2.2v-3z', 'mt', 1);
I.animal = I.paw;
I.creature = I.paw;
I.spark = P(star(12, 12, 11, 3.2, 4), 'am') + F(star(12, 12, 6, 1.6, 4), '#ffffff', 0.75) + P(star(19.6, 4.4, 2.8, 0.9, 4), 'am', 0.7);
I.event = I.spark;
I.bolt = P('M14.6 1.4 4.8 13.4h5.9L8.8 22.6 20 9.9h-6.3z', 'cy') + F('M14.6 1.4 4.8 13.4h5.9l1-2.4z', '#ffffff', 0.55);
const HOUSE = (x, y, s, g = 'mt') => T(`translate(${x} ${y}) scale(${s})`, P('M0-9.8 10.4-.4H7.4v9.8H-7.4V-.4h-3z', g, r2(1.1 / s)) + F('M-2.2 2.6h4.4v6.6h-4.4z', '#5a2c04') + F('M-1.5 3.4h3v5.8h-3z', '#ffb43c'));
I.home = HOUSE(12, 12, 1);
I.house = I.home;
I.realty = HOUSE(10.4, 12.6, 0.92) + P(OCT(18, 6.4, 5.2), 'am') + CURRENCY(18, 6.4, 0.52, INK, 2.2);
I.skull = SKULL(12, 12, 1.08, 'wh');
I.death = I.skull;
I.sprout = P('M3.6 22 6.6 18.4h10.8l3 3.6z', 'ru') + LO('M12 19V9', '#8ff060', 1.9) + P('M12 13.6 4.6 12.4 1.8 6.4l6.8 1.2z', 'gr') + P('M12 11 13.8 5 20.4 1.8l-.8 6.6z', 'gr');
I.birth = I.sprout;
I.globe = P(poly(12, 12, 10.8, 12, 15), 'tl') + F('M5.6 7.2l3.6-2.4 2.4 2-1.4 2.8 2 2.4-1.8 4.4-2.6-1.6-1-3.2-2-1zM14.4 5.6l4 2 1.4 4.2-2.6 5-2-.6.4-3.2-2.2-2.4z', 'mt') + L('M12 1.8v20.4M1.8 12h20.4', '#01febd', 0.8, 0.35);
I.world = I.globe;
I.newworld = I.globe + P(OCT(18.2, 18.2, 5.4), 'am') + L('M18.2 15.2v6M15.2 18.2h6', INK, 2);
I.badge = P(star(12, 12, 11, 6.2, 6), 'am') + P(OCT(12, 12, 4), 'dk', 0.9) + F(OCT(12, 12, 1.9), '#ffd984');
I.crate = P('M2.4 4.6 4.6 2.4h14.8l2.2 2.2v14.8l-2.2 2.2H4.6l-2.2-2.2z', 'st') + P('M5.6 5.6h12.8v12.8H5.6z', 'tl', 0.9) + L('M6 6l12 12M18 6 6 18', '#01febd', 1.9);
I.item = I.crate;
I.container = P('M2 9.4 4.6 3.6h14.8L22 9.4z', 'mt') + P('M2 9.4h20v11.2H2z', 'dm') + P('M9.6 7.8h4.8v5.4H9.6z', 'am') + RF(11.2, 9.6, 1.6, 2.2, 0, INK);
I.chest = I.container;
I.bowl = P('M1.8 11h20.4l-3 6.8-3.6 3.6H8.4l-3.6-3.6z', 'mt') + LO('M8 8.6V6.4L9.4 5 8 3.4M12 8.6V5.4L13.4 4 12 2.2M16 8.6V6.4L17.4 5 16 3.4', '#ffd984', 1.3);
I.eat = I.bowl;
I.wheat = LO('M12 22.4V8', '#ffb43c', 1.5) + P('M12 1.2l2.3 3.6L12 8.4 9.7 4.8z', 'am', 0.9) + both(P('M11.4 11.2 6.8 9.4 5.2 5.8l4.8 1.6z', 'am', 0.9) + P('M11.4 15.8 6.8 14 5.2 10.4l4.8 1.6z', 'am', 0.9) + P('M11.4 20.4 6.8 18.6 5.2 15l4.8 1.6z', 'am', 0.9));
I.farm = I.wheat;
I.star = P(star(12, 12.8, 11.2, 4.8, 5), 'am') + F('M12 1.6 14.8 9 12 12.8 9.2 9z', '#ffffff', 0.4);
I.skill = I.star;
I.fav = I.star;
I.medal = P('M6.6 1.6h4.2l2.4 7.2H9zM17.4 1.6h-4.2l-2.4 7.2H15z', 'rd') + P(OCT(12, 15, 7.4), 'am') + F(star(12, 15, 4.4, 1.9, 5), '#7a3a06');
I.warn = P('M12 1.8 23 21.6H1z', 'am') + F('M10.6 8.2h2.8l-.5 7h-1.8z', INK) + RF(10.7, 16.6, 2.6, 2.6, 0, INK);
I.info = PLATE('cy') + RF(10.5, 5.4, 3, 3, 0, INK) + F('M9 10h4.5v7H15v2H9v-2h1.6v-5H9z', INK);
I.info_ = I.info;
I.news = P('M5.4 2.8H21v16.4l-2 2H4.4l-2.6-2.4V8.6h3.6z', 'mt') + L('M5.4 8.6v10', INK, 1) + F('M8 5.6h10.4v3.6H8z', INK, 0.82) + L('M8 12h4.4M8 14.6h4.4M8 17.2h4.4M14.4 17.2h4', INK, 1.2) + RF(14.2, 11.2, 4.2, 4, 0, '#ffb43c');
I.damage = heart(12, 12, 1, 'rd') + L('M13.8 4.4 10 9.8l3.6 2.6-3.2 4 1.8 4.4', INK, 2.2);
I.heartbreak = I.damage;
I.combat = I.weapon;
I.body = I.pulse;
I.compass = P(OCT(12, 12, 11), 'st') + F(OCT(12, 12, 8.4), '#00281e') + F('M12 4.4 15 12H9z', '#f2224a') + F('M12 19.6 9 12h6z', '#dcf5ee') + F(OCT(12, 12, 1.6), INK);
I.travel = I.compass;
I.discovery = I.compass;
I.expedition = I.compass;
I.key = P(OCT(7.4, 8.6, 6.4), 'am') + F(OCT(7.4, 8.6, 2.6), INK) + P('M11 10.4l10.4 10.2-2 1.8-2.2-2.2-1.8 1.8-2-2 1.8-1.8L8.8 12.4z', 'am');
I.mouse = P('M8 1.8h8l3 3.4v13L15.6 22H8.4L5 18.2v-13z', 'st') + L('M5.4 10.4h13.2M12 2v8.4', INK, 1.2) + P('M10.6 4.6h2.8v4.2h-2.8z', 'am', 0.9);
I.controls = P('M1.6 6.4h20.8v12H1.6z', 'st') + F('M3.6 8.4h2.4v2.4H3.6zM7.2 8.4h2.4v2.4H7.2zM10.8 8.4h2.4v2.4h-2.4zM14.4 8.4h2.4v2.4h-2.4zM18 8.4h2.4v2.4H18zM3.6 12h2.4v2.4H3.6zM18 12h2.4v2.4H18z', INK) + RF(7.2, 12, 9.6, 4.2, 0, '#01febd');
I.monitor = SCREEN(1.8, 2.6, 20.4, 14.6) + F('M4 14.8l4.2-5 3 2.6 3.6-4.4 5 6.8z', '#0c9b78') + F('M15.8 5h2.6v2.6h-2.6z', '#ffb43c') + P('M8 17.2h8v2.2h2v2.4H6v-2.4h2z', 'st');
I.graphics = I.monitor;
I.dice = P('M4.6 2.4h14.8l2.2 2.2v14.8l-2.2 2.2H4.6l-2.2-2.2V4.6z', 'wh') + F('M5.8 5.8h3.4v3.4H5.8zM14.8 5.8h3.4v3.4h-3.4zM5.8 14.8h3.4v3.4H5.8zM14.8 14.8h3.4v3.4h-3.4z', INK) + RF(10.3, 10.3, 3.4, 3.4, 0, '#f2224a');
I.gameplay = I.dice;
I.mirror = P('M10.4 17h3.2v5.4h-3.2z', 'st') + P('M8.6 1.4h6.8l4 4.6v7.4L15.4 18H8.6l-4-4.6V6z', 'st') + F('M9.6 3.8h4.8l2.6 3v5.8l-2.6 3H9.6l-2.6-3V6.8z', 'cy') + F('M9.6 3.8 7 6.8v5.8l6.4-8.8z', '#ffffff', 0.55);
I.appearance = I.mirror;
I.speaker = P('M2 8.4h4.6L12 3.6v16.8l-5.4-4.8H2z', 'mt') + LO('M15 8.2l2 3.8-2 3.8M18.6 5.4l3 6.6-3 6.6', '#01febd', 1.7);
I.audio = I.speaker;
I.chip = LO('M7.6 1.8v3M12 1.8v3M16.4 1.8v3M7.6 19.2v3M12 19.2v3M16.4 19.2v3M1.8 7.6h3M1.8 12h3M1.8 16.4h3M19.2 7.6h3M19.2 12h3M19.2 16.4h3', '#a9adbc', 1.5) + P('M4.4 6.2 6.2 4.4h13.4v13.4l-1.8 1.8H4.4z', 'dk') + P(OCT(12, 12, 4.4), 'mt') + F(OCT(12, 12, 1.8), INK);
I.ai = I.chip;
I.scroll = P('M4.4 1.8h10.8l4.4 4.6v15.8H4.4z', 'mt') + P('M15.2 1.8l4.4 4.6h-4.4z', 'wh', 0.9) + L('M7.4 9.4h9.2M7.4 12.6h9.2M7.4 15.8h9.2M7.4 6.2h4.4M7.4 19h5.6', INK, 1.3);
I.chronicle = I.scroll;
I.recipes = P('M2 3.4h20v17.2H2z', 'tl') + L('M2 7.7h20M2 12h20M2 16.3h20M6 3.4v17.2M11 3.4v17.2M16 3.4v17.2', '#01febd', 0.6, 0.3) + L('M7 17V9.4L12 6l5 3.4V17zM7 13h10M12 6v11', '#01febd', 1.5) + F('M16 16h6v4.6h-6z', '#01febd');
I.quill = T('rotate(45 12 12)', P('M9.4 1.4h5.2v3.4H9.4z', 'am') + P('M9.4 4.8h5.2v11.4L12 22.6l-2.6-6.4z', 'mt') + F('M11 19.8 12 22.6l1-2.8z', INK) + L('M12 5.4v10.4', INK, 0.9, 0.5));
I.write = I.quill;
I.brain = both(P('M11.4 3.4 8.8 2.2 5.8 3.6 4.6 6.4 2.4 8.6l.6 3.2-1 2.8 2 3 1.2 2.6 3 1.6 3.2-1z', 'vi') + L('M11.4 8 8.6 7M4.6 9.8l3 .8 1.4 2.4M11.4 14.4l-3 1.2-1 2.6M5 14.6l2.4 1', INK, 1.1, 0.75));
I.mind = I.brain;
I.hearts = heart(15.8, 15.2, 0.62, 'pk') + heart(8.8, 9.4, 0.74, 'rd');
I.relationships = I.hearts;
I.figure = P('M10 1.6h4l1.6 2v2.6L14 8.2h-4L8.4 6.2V3.6z', 'mt') + P('M7 9h10l2.4 2.4 1.2 7-2.4.6-1.4-5.2-.4 8.8h-3.2L12 17.4l-1.2 5.2H7.6l-.4-8.8L5.8 19l-2.4-.6 1.2-7z', 'mt') + L('M9.4 11.4h5.2M9.8 13.8h4.4', INK, 1);
I.anatomy = I.figure;
I.marker = P(star(12, 12, [11, 6.8], 3.4, 8), 'am') + P(OCT(12, 12, 2.6), 'dk', 0.8) + F(OCT(12, 12, 1.2), '#fff3c4');
I.pin = P(PIN(12, 11.4, 1.1), 'rd') + P(OCT(12, 9, 2.7), 'wh', 0.9) + F('M6.4 7.2 9.4 3.6l1.8.2-3.6 5z', '#ffffff', 0.35);
I.realm = LO('M4.8 22V2', '#a9adbc', 1.7) + P('M5.8 2.8h15.4l-3.4 5 3.4 5H5.8z', 'mt') + F(star(11.4, 7.8, 3, 1.2, 5), INK);
I.road = P('M8.8 2.4h6.4l7 19.2H1.8z', 'dk') + L('M12 4.2v3M12 9.8v3.6M12 16.4v4.4', '#ffb43c', 1.9) + L('M9.2 3.2 3 20.8M14.8 3.2 21 20.8', '#01febd', 0.9, 0.7);
I.routes = I.road;
I.ruin = P('M2.4 19h19.2v3H2.4z', 'st') + P('M4 19V6.4L6 5l2 1.8V19zM10 19V3h4v5.6l-1.4 1.6 1.4 1.6V19zM16.4 19v-7.4l1.8-1.4 1.8 1.4V19z', 'st') + L('M5.4 9v9M11.4 5v13M18.2 13v5', INK, 0.9, 0.5);
I.sites = I.ruin;
I.settlements = HOUSE(6.8, 15, 0.62, 'dm') + HOUSE(15.4, 12.8, 0.84, 'mt');
I.chev_down = LO('M4.8 8.4 12 15.6l7.2-7.2', '#01febd', 2.8);
I.chev_up = LO('M4.8 15.6 12 8.4l7.2 7.2', '#01febd', 2.8);
I.chev_left = LO('M15.6 4.8 8.4 12l7.2 7.2', '#01febd', 2.8);
I.chev_right = LO('M8.4 4.8 15.6 12l-7.2 7.2', '#01febd', 2.8);
I.plus = PLATE('mt') + L('M12 5.6v12.8M5.6 12h12.8', INK, 3);
I.minus = PLATE('mt') + L('M5.6 12h12.8', INK, 3);
I.check = PLATE('mt') + L('M6 12.2l4.2 4.2L18 7.8', INK, 2.9);
I.bricks = P('M1.8 3.6h20.4v16.8H1.8z', 'ru') + L('M1.8 9.2h20.4M1.8 14.8h20.4M9 3.6v5.6M16.4 3.6v5.6M5.4 9.2v5.6M12.8 9.2v5.6M19.4 9.2v5.6M9 14.8v5.6M16.4 14.8v5.6', INK, 1.2);
I.lantern = LO('M8.6 5.2V2.6h6.8v2.6', '#a9adbc', 1.5) + P('M6.4 5.2h11.2v3H6.4zM5.6 19h12.8v3H5.6z', 'st') + P('M7.4 8.2h9.2V19H7.4z', 'am') + F('M12 9.6l2.2 4-.6 3.2h-3.2l-.6-3.2z', '#ffffff') + L('M9.4 8.2V19M14.6 8.2V19', INK, 0.8, 0.5);
I.folder = P('M1.8 4.2h7.6l2.2 2.8h10.6v13.4H1.8z', 'dm') + P('M1.8 10h20.4l-1.8 10.4H1.8z', 'mt');
I.load = I.folder;
I.trash = P('M4.6 7.4h14.8l-1.4 14.4H6z', 'rd') + P('M2.8 4h18.4v3.4H2.8zM8.8 1.6h6.4V4H8.8z', 'rd') + L('M9 10.4l.6 8.4M12 10.4v8.4M15 10.4l-.6 8.4', INK, 1.3);
I.power = LO('M6.8 5.4 3.8 9.4v5.4l3.6 5h9.2l3.6-5V9.4l-3-4', '#ff4a62', 2.3) + LO('M12 1.8v9.4', '#ff4a62', 2.6);
I.quit = I.power;
I.clock = P(OCT(12, 12, 11), 'st') + F(OCT(12, 12, 8.6), '#00281e') + L('M12 6.2V12l4 2.6', '#01febd', 1.9) + L('M12 3.8v1.4M12 18.8v1.4M3.8 12h1.4M18.8 12h1.4', '#ffb43c', 1.3);
I.hourglass = P('M4.4 1.6h15.2v3H4.4zM4.4 19.4h15.2v3H4.4z', 'st') + P('M6.4 4.6h11.2v3.2L13.4 12l4.2 4.2v3.2H6.4v-3.2l4.2-4.2-4.2-4.2z', 'rgba(107,240,249,.3)') + F('M8.4 7.6h7.2L12 11.4zM7.6 18.8v-1.6l4.4-2.6 4.4 2.6v1.6z', '#ffb43c') + L('M12 11v4', '#ffb43c', 1);
I.lock = LO('M7.6 10.4V6.2L9.8 3.6h4.4l2.2 2.6v4.2', '#d5d9e2', 2) + P('M3.6 10.2h16.8v11.6H3.6z', 'am') + F('M12 13l1.9 1.6-1 1.6.5 3.2h-2.8l.5-3.2-1-1.6z', INK);
I.unlock = LO('M7.6 10.4V5.2l2.2-2.6h4.4l2.2 2.6v1.4', '#d5d9e2', 2) + P('M3.6 10.2h16.8v11.6H3.6z', 'mt') + F('M12 13l1.9 1.6-1 1.6.5 3.2h-2.8l.5-3.2-1-1.6z', INK);
I.shop = P('M3.8 10.4h16.4v11.4H3.8z', 'dm') + P('M4.4 2.4h15.2l2.8 7.2-2.4 2.2-2.6-2.2-2.6 2.2-2.8-2.2-2.8 2.2-2.6-2.2L4 11.8 1.6 9.6z', 'mt') + F('M6.8 3.2h2.6L8 9H5zM14.6 3.2h2.6L19 9h-3z', INK, 0.55) + RF(6, 14, 5, 4.8, 0, '#ffb43c') + RF(13.4, 14, 4.2, 7.4, 0, INK);
I.sign = P('M10.6 13.6h2.8v8.8h-2.8z', 'ru') + P('M2 3h20v11.6H2z', 'mt') + F('M4 5h16v7.6H4z', INK, 0.82) + L('M6 7.4h12M6 10.2h8', '#01febd', 1.5);
I.wanted = I.bounty;
I.dna = L('M6 2.4 18 9.6v4.8L6 21.6M18 2.4 6 9.6v4.8l12 7.2', INK, 4) + L('M18 2.4 6 9.6v4.8l12 7.2', 'cy', 2.2) + L('M6 2.4 18 9.6v4.8L6 21.6', 'mt', 2.2) + L('M8 4.6h8M8.4 12h7.2M8 19.4h8', '#ffb43c', 1.3);
// the game's own mark: a bloom of mint in a wheel of rust
const PETAL = (rot, g) => T(`rotate(${rot} 12 12)`, P('M12 10.6 9.4 7.8 10 4.8 12 3.4l2 1.4.6 3z', g, 0.8));
I.emblem = P(gear(12, 12, 11.7, 9.9, 12), 'ru', 1) + P(OCT(12, 12, 9), 'dk', 0.9) + [0, 72, 144, 216, 288].map((a) => PETAL(a, 'mt')).join('') + P(OCT(12, 12, 2.7), 'am', 0.8);

// -- what you say to people, and do to them
const SAYS = (body, g = 'mt') => P('M2 2.4h20v14.2H11.4L6 21.8v-5.2H2z', g) + body;
I.praise = SAYS(F(star(12, 9.8, 5.2, 2.2, 5), INK));
I.insult = SAYS(L('M7.6 5.4l8.8 8M16.4 5.4l-8.8 8', INK, 2.6), 'rd');
I.flirt = SAYS(F('M12 14.6 6.6 9.2V6.8l2-2h1.8L12 6.4l1.6-1.6h1.8l2 2v2.4z', INK), 'pk');
I.sorry = SAYS(L('M7 12.8c1.4-2 3-3 5-3s3.6 1 5 3', INK, 2) + RF(7.6, 5.4, 2.4, 2.4, 0, INK) + RF(14, 5.4, 2.4, 2.4, 0, INK), 'cy');
I.explain = SAYS(L('M6 6.6h12M6 9.6h12M6 12.6h7', INK, 1.7));
I.calm = SAYS(L('M7 4.8l5 3.8 5-3.8M7 9.4l5 3.8 5-3.8', INK, 2.1));
I.yield = LO('M5 22V2', '#a9adbc', 1.7) + P('M6 2.8l5.4 1.6L20.6 3v9.4l-9.2 1.6L6 12.4z', 'wh') + L('M8.4 7.4l3 .8 6.6-1.2', '#8fb5ab', 1.2);
const FIST = (g) => P('M5 7.4 7.2 5h11l2.4 2.4v7.4L17.4 18H9.2L5 13.6z', g) + L('M8.6 5.4v5M12 5.4v5M15.4 5.4v5M5.4 10.4h10l1.6 2.2', INK, 1.2) + P('M8.6 18h8.8v4H8.6z', 'dk');
I.threat = FIST('rd') + LO('M2.2 4.2l2 1.8M12 1v2M21.8 4.2l-2 1.8', '#ffb43c', 1.4);
I.fist = FIST('mt');
I.push = bust(16, 11.4, 0.82, 'mt') + LO('M2 12h6.4M5.6 8.6 9 12l-3.4 3.4', '#ff6d83', 1.9);
I.follow = bust(8, 11.4, 0.82, 'mt') + LO('M15 12h6.4M18.6 8.6 22 12l-3.4 3.4', '#ffb43c', 1.9);
I.leave = bust(16, 11.4, 0.82, 'dm') + LO('M9 12H2.6M5.4 8.6 2 12l3.4 3.4', '#ff6d83', 1.9);
I.hug = bust(8, 12.4, 0.82, 'mt') + bust(16, 12.4, 0.82, 'dm') + heart(12, 4.6, 0.34, 'rd', 0.8);
I.contract = P('M4 1.8h12.4l3.6 3.6v16.8H4z', 'wh') + L('M7 7.4h7.4M7 10.6h10M7 13.8h10', '#065341', 1.4) + P(OCT(15.4, 18, 3.2), 'rd', 0.9) + L('M6.6 18.6l1.6-1.6 1.2 1.6 1.6-1.6', '#065341', 1.1);
I.tag = P('M10.6 2.2h11.2v11.2L12.2 22.4 1.8 11.8z', 'am') + F(OCT(17.4, 6.6, 1.9), INK) + T('rotate(-45 10.4 13)', L('M6.6 13h7.6M7.6 10h5.6M7.6 16h5.6', INK, 1.2, 0.8));
I.phone = P('M1.8 8.6 4.8 4.4h14.4l3 4.2v3.6h-5.4V9.4H7.2v2.8H1.8z', 'st') + P('M6.6 10.4h10.8l3 11.2H3.6z', 'mt') + F('M8.6 13h1.9v1.7H8.6zM11.1 13H13v1.7h-1.9zM13.6 13h1.9v1.7h-1.9zM8 15.8h2v1.7H8zM11 15.8h2v1.7h-2zM14 15.8h2v1.7h-2zM7.4 18.6h2.2v1.7H7.4zM10.9 18.6h2.2v1.7h-2.2zM14.4 18.6h2.2v1.7h-2.2z', INK);
I.collar = L('M4.4 8.4 8 5.4h8l3.6 3v5.2l-3.6 3H8l-3.6-3z', INK, 5) + L('M4.4 8.4 8 5.4h8l3.6 3v5.2l-3.6 3H8l-3.6-3z', 'st', 3) + P('M10 15h4v4.6h-4z', 'am');

// -- the skills
const BLADE = P('M12 .8 14 3.4v11h-4v-11z', 'wh') + P('M7.4 14.4h9.2v2.4H7.4z', 'am') + P('M10.6 16.8h2.8v4.4h-2.8z', 'ru') + P('M10 21h4v2h-4z', 'am', 0.9) + L('M12 3v10.6', INK, 0.8, 0.45);
I.sword = T('rotate(45 12 12)', BLADE);
I.knife = T('rotate(45 12 12)', P('M10.2 1.2l3.8 4.2v8.8h-3.8z', 'wh') + P('M8.8 14.2h6.4v2H8.8z', 'am') + P('M9.8 16.2h4v6.4h-4z', 'ru'));
I.bow = LO('M7 2.6c6 1.4 9.8 5 9.8 9.4S13 20 7 21.4', '#b5663a', 2.2) + L('M7 2.6V21.4', '#dcf5ee', 1.1) + LO('M2.4 12h17', '#a9adbc', 1.5) + P('M18 8.8 23 12l-5 3.2z', 'am', 0.9) + F('M2 10l3 2-3 2z', '#f2224a');
I.stealth = P('M12 1.8 19 6v7.4L16 21H8L5 13.4V6z', 'dk') + F('M12 5.4l4.6 2.8v4L14 17h-4l-2.6-4.8v-4z', '#000') + F('M8.4 9.6l2.8 1.2-.6 1.4-2.2-.6zM15.6 9.6l-2.8 1.2.6 1.4 2.2-.6z', '#01febd');
I.anvil = P('M1.6 6.6h20.8l-3 4.2h-4v3.4l3 3.6v3H5.6v-3l3-3.6v-3.4H6.8z', 'st') + L('M4 8.4h15.6', '#ffffff', 1, 0.6) + LO('M8 3.6 9.6 5M12 2v2.6M16 3.6 14.4 5', '#ffb43c', 1.3);
I.pan = P('M12.8 10.6H23v2.8H12.8z', 'dk') + P(OCT(8.2, 12, 7.2), 'st') + F(OCT(8.2, 12, 5), INK) + P('M5.2 11.4 7.4 9l3.4.8.8 2.8-2.4 2.4-3.4-.8z', 'wh', 0.8) + RF(7.4, 11, 2.2, 2, 0, '#ffb43c');
I.music = P('M8.4 3.4 20.6 1.4v14l-2.2 2.4h-3.2l-1.6-1.8.6-2 2-1.2h1.4V7.6l-6.4 1.2v9.8L9 21.2H5.6l-1.8-2 .8-2.2 2-1.2h1.8z', 'mt');
I.pick = T('rotate(45 12 12)', P('M10.6 5h2.8v17.4h-2.8z', 'ru') + P('M1.4 9.4 5 4.8 10 2.4h4l5 2.4 3.6 4.6-5.4-1.8L12 7 6.8 7.6z', 'wh'));
I.axe = T('rotate(40 12 12)', P('M10.8 2h2.8v20.4h-2.8z', 'ru') + P('M13.6 3h2.6l5.2-1.6v10.8L16.2 10.6h-2.6z', 'st'));
I.fish = P('M1.6 12 7 6.6h6.6l4 3.4 4.6-3.8v11.6L17.6 14l-4 3.4H7z', 'cy') + RF(5.8, 9.8, 2, 2, 0, INK) + L('M11.4 8v8', INK, 1, 0.6);
I.campfire = P('M12 1.4l5.8 8.4v4.4l-3 3.4H9.2l-3-3.4v-4l2.6 1.6z', 'am') + F('M12 7.4l2.8 4.2v2.2l-1.6 2h-2.4l-1.6-2v-2z', '#ffffff', 0.85) + P('M2.4 18l1.2-1.6 9.6 3.4-1 2.4zM21.6 18l-1.2-1.6-9.6 3.4 1 2.4z', 'ru');

// -- how people feel: a plate with a face
const FACE = (g, eyes, mouth) => P('M6.4 2h11.2L22 6.4v11.2L17.6 22H6.4L2 17.6V6.4z', g) + eyes + mouth;
const EY = { dot: RF(6.8, 8, 2.8, 3.2, 0, INK) + RF(14.4, 8, 2.8, 3.2, 0, INK), up: L('M6 10.6 8.2 8l2.2 2.6M13.6 10.6 15.8 8l2.2 2.6', INK, 1.8), down: L('M6 8.6l2.2 2.4 2.2-2.4M13.6 8.6l2.2 2.4 2.2-2.4', INK, 1.8),
  mad: F('M5.6 6.6l5 3v2H6.8zM18.4 6.6l-5 3v2h3.8z', INK), sad: F('M10.4 6.8l-5 3v2h4zM13.6 6.8l5 3v2h-4z', INK), wide: P(OCT(8.2, 9.4, 2.7), '#ffffff', 1.3) + RF(7.4, 8.6, 1.6, 1.6, 0, INK) + P(OCT(15.8, 9.4, 2.7), '#ffffff', 1.3) + RF(15, 8.6, 1.6, 1.6, 0, INK),
  flat: RF(5.8, 9, 4.6, 1.8, 0, INK) + RF(13.6, 9, 4.6, 1.8, 0, INK), side: RF(8, 8, 2.8, 3, 0, INK) + RF(15.6, 8, 2.8, 3, 0, INK), love: F('M8.2 12 5.6 9.4V7.8l1-1h.8l.8.8.8-.8h.8l1 1v1.6zM15.8 12l-2.6-2.6V7.8l1-1h.8l.8.8.8-.8h.8l1 1v1.6z', '#b0103a') };
const MO = { smile: L('M7 14.6l2.4 2.8h5.2l2.4-2.8', INK, 1.9), grin: F('M6.6 14h10.8l-2.8 4.4H9.4z', INK), frown: L('M7 17.8l2.4-2.6h5.2l2.4 2.6', INK, 1.9), flat: L('M7.6 16.4h8.8', INK, 1.9), o: F(OCT(12, 16.4, 2.4), INK), teeth: F('M6.6 14.4h10.8v3.8H6.6z', INK) + L('M9.4 14.4v3.8M12 14.4v3.8M14.6 14.4v3.8', '#ffffff', 0.7, 0.7),
  wave: L('M6.4 16.8l2-1.6 2.4 1.6 2.4-1.6 2.4 1.6 2-1.6', INK, 1.7), smirk: L('M8 16.8h5.4l3.2-2.4', INK, 1.9) };
const TEAR = F('M8.2 12.6l1.6 3v1.2l-.8.8H7.4l-.8-.8v-1.2z', '#2a7fd0');
const BLUSH = RF(4.6, 12.4, 3, 1.6, 0, '#f2224a', 0.7) + RF(16.4, 12.4, 3, 1.6, 0, '#f2224a', 0.7);
I.em_joy = FACE('am', EY.up, MO.grin); I.em_sadness = FACE('bl', EY.sad, MO.frown); I.em_anger = FACE('rd', EY.mad, MO.teeth); I.em_fear = FACE('vi', EY.wide, MO.wave); I.em_disgust = FACE('gr', EY.flat, MO.wave);
I.em_surprise = FACE('cy', EY.wide, MO.o); I.em_shame = FACE('pk', EY.down, MO.frown); I.em_embarrassment = FACE('pk', EY.side, MO.wave + BLUSH); I.em_affection = FACE('pk', EY.love, MO.smile); I.em_trust = FACE('mt', EY.dot, MO.smile);
I.em_boredom = FACE('st', EY.flat, MO.flat); I.em_curiosity = FACE('cy', EY.dot + L('M14 5.4h4.4', INK, 1.3), MO.smirk); I.em_pride = FACE('am', EY.up, MO.smirk); I.em_guilt = FACE('bl', EY.down, MO.flat); I.em_jealousy = FACE('gr', EY.side, MO.frown);
I.em_loneliness = FACE('bl', EY.dot, MO.frown); I.em_contentment = FACE('mt', EY.up, MO.smile); I.em_discomfort = FACE('ru', EY.flat, MO.frown); I.em_attraction = FACE('rd', EY.love, MO.smirk); I.em_anxiety = FACE('vi', EY.sad, MO.wave);
I.em_grief = FACE('bl', EY.sad + TEAR, MO.frown); I.em_gratitude = FACE('mt', EY.up + BLUSH, MO.smile); I.em_hope = FACE('am', EY.dot, MO.smile); I.em_calm = FACE('mt', EY.dot, MO.flat);

// -- the HUD's own: the signs on the bars (black, on their light), the test tube, and the three devices of the kit
const MARK = (d) => `<path d="${d}" fill="${INK}" stroke="#7dffe0" stroke-opacity=".28" stroke-width=".9"/>`;
I.mark_cross = MARK('M8.6 2.4h6.8v6.2h6.2v6.8h-6.2v6.2H8.6v-6.2H2.4V8.6h6.2z');
I.mark_drop = MARK('M12 1.6 19 12.4v5L15.4 22H8.6L5 17.4v-5z').replace('#7dffe0', '#ff9dac');
I.mark_bolt = MARK('M14.6 1.4 3.8 13.6h6.4L8.2 22.6 20.6 9.8h-7z').replace('#7dffe0', '#fff3c4');
I.tube = P('M7.4 1.4h9.2v2.6h-1.2v14.4L13.6 22h-3.2l-1.8-3.6V4H7.4z', 'st') + F('M9.8 4.6h4.4v13.4l-1.4 2.6h-1.6l-1.4-2.6z', 'rgba(236,250,255,.72)') + F('M9.8 10.4h4.4V18l-1.4 2.6h-1.6L9.8 18z', 'mt') + F('M9.8 10.4h4.4v1.1H9.8z', '#d8fff4') + HI('M10.7 5v12.4', 1, 0.75) + RF(12.2, 13.4, 1.1, 1.1, 0, '#d8fff4') + RF(11.4, 16, 0.9, 0.9, 0, '#d8fff4');
// (a log reader, a disc in it; a handset with a caller on its screen; you, in your suit)
I.pda = T('rotate(-16 12 12)', P('M5.4 2.4h12.4l2 2v15.2l-2 2H5.4z', 'bl') + P('M7.2 4.4h10.4v9H7.2z', 'dk', 0.8) + F('M8.2 5.4h8.4v7H8.2z', 'cy') + L('M9.4 7.2h6M9.4 9h6M9.4 10.8h3.6', '#0a3a5c', 1) + RF(13.4, 15.2, 4.4, 1.8, 0, '#f2224a') + RF(13.4, 18, 4.4, 1.4, 0, '#0a2340'))
  + P(OCT(7, 17.4, 5), 'am', 0.9) + F(OCT(7, 17.4, 1.7), '#5a2c04') + F('M3.2 16 6 13.2h2.2L4 17.6z', '#ffffff', 0.5);
I.comm = LO('M7.4 4.4V1.4', '#a9adbc', 1.4) + P('M5.8 3.6h10.8l2.2 2.2v14.6l-1.8 2H7.4l-1.6-1.8z', 'st') + P('M7.6 5.6h8.2v9H7.6z', 'dk', 0.8) + F('M8.4 6.4h6.6v7.4H8.4z', '#0d3f78') + T('translate(11.7 10.3) scale(.34)', F('M-2.7-9.6h5.4L5-7.2v4.4L2.4.2h-4.8L-5-2.8v-4.4zM-9 10V5.8L-4.8 2h9.6L9 5.8V10z', '#8fd4ff'))
  + F('M7.8 16.2h2v1.5h-2zM10.7 16.2h2v1.5h-2zM13.6 16.2h2v1.5h-2zM7.8 18.6h2v1.5h-2zM10.7 18.6h2v1.5h-2z', INK) + RF(13.6, 18.6, 2, 1.5, 0, '#01febd') + RF(17.6, 8, 0.9, 5, 0, '#01febd');
I.suit = P('M9.4 1.2h5.2l2 2.2v3.8l-2.2 2.4H9.6L7.4 7.2V3.4z', 'st') + F('M8.8 4h6.4v2.4l-1 1H9.8l-1-1z', '#0d3f38') + F('M9.4 4.4h3v.9h-3z', '#7dffe0') + P('M3 10.8 7.6 9.4h8.8l4.6 1.4 1.4 8.4-3 .8-1.6-4.6-.6 7.4H6.8l-.6-7.4L4.6 20l-3-.8z', 'st')
// the androids: a head with its two lamps, an arm off one, a cube with somebody in it, bars, a cell, a works, what goes round
I.android = LO('M12 5V1.8', '#a9adbc', 1.5) + P('M10.4.6h3.2v2.6h-3.2z', 'am', 0.8) + P('M6.2 4.8h11.6l2.8 2.8v9.2l-3 4.6H6.4l-3-4.6V7.6z', 'st') + P('M1.4 9.4h2.4v5.2H1.4zM20.2 9.4h2.4v5.2h-2.4z', 'dk', 0.9) + F('M6 8.6h12v4.8H6z', '#062019') + F('M7.2 9.6h3.2v2.8H7.2zM13.6 9.6h3.2v2.8h-3.2z', '#01febd') + F('M7.2 9.6h1.3v1.1H7.2zM13.6 9.6h1.3v1.1h-1.3z', '#eafff8') + L('M8.4 16.2h7.2M9.4 18.4h5.2', INK, 1.1) + HI('M6.8 6.2h10.4', 0.9, 0.5);
I.limb = P('M2 3.4 5.4 1.2l4.2 1 1.2 3.4-1.6 3.2-3.8.8L2.2 7.2z', 'dk') + CF(6.3, 5.5, 1.5, '#01febd') + P('M8.4 8.4l3-2.4 6.2 7.2-3.4 3z', 'st') + L('M10.4 8.2l5.4 6.4', '#ffffff', 0.9, 0.5) + P(OCT(16.2, 15, 2.9), 'dk', 0.9) + CF(16.2, 15, 1.05, '#ffb43c') + P('M17.6 16.8l4.6-1 .6 2-3 1.2 3 1.4-.8 1.8-4-.8-1 1.6-1.8-.8.4-3.6z', 'st', 0.9);
I.cube = P('M12 1.4 21.6 6.2v11.2L12 22.6 2.4 17.4V6.2z', 'st') + F('M12 11.2 21 6.6v10.5L12 22z', '#000', 0.34) + F('M12 11.2 3 6.6v10.5L12 22z', '#000', 0.14) + L('M2.6 6.4 12 11.2l9.4-4.8M12 11.2v11', INK, 1) + L('M4.6 9.8l5.2 2.8M5 15l4.4-1M14.2 12.8l5.6-1.6M14.4 18l4.8-3.6M7.4 5.6l4.6-1 4 2', '#51545f', 1) + F('M5.4 11.9l2.6 1.3v2.3l-2.6-1.3z', '#01febd') + HI('M4.2 6 12 2.4', 0.9, 0.7);
I.metal = P('M6.6 3.4h7.2l2.6 5.8H4z', 'st') + P('M2.6 12h8.2l2 7.6H.8z', 'st') + P('M13.6 12h7.8l2 7.6H12.6z', 'st') + F('M7.2 4.3h6l.8 1.7H6.5zM3.2 12.9h7l.5 1.7H2.8zM14 12.9h6.8l.5 1.7h-7.7z', '#ffffff', 0.6) + F('M4 9.2h12.4v1.2H4zM.8 19.6h12v1.3H.8zM12.6 19.6h10.8v1.3H12.6z', '#26282e');
I.cell = P('M9 1.2h6v2.6H9z', 'st', 0.9) + P('M6.4 3.6h11.2l1.6 1.6v15.6L17.6 22.6H6.4l-1.6-1.8V5.2z', 'dk') + F('M7 6h10v14H7z', '#02241b') + F('M7.8 15.8h8.4v3.2H7.8zM7.8 11.6h8.4v3.2H7.8z', '#01febd') + F('M7.8 7.4h8.4v3.2H7.8z', '#0c5d47') + HI('M6.4 5.6v14.6', 1, 0.45);
I.factory = P('M2 21.6V11l5.4 3.4V11l5.4 3.4V11l3.2 2V3.4h4.8l1.2 18.2z', 'st') + F('M4.2 16.6h2.6v2.6H4.2zM9 16.6h2.6v2.6H9zM13.8 16.6h2.6v2.6h-2.6z', '#ffb43c') + F('M16.7 5h3.5l.1 1.6h-3.6z', '#f2224a') + F('M16.4.8h2.2v1.5h-2.2zM19.2 0h2.8v1.5h-2.8z', '#8c90a1') + HI('M2.9 12.5l4 2.5', 0.8, 0.5);
I.recycle = [0, 120, 240].map((a) => T(`rotate(${a} 12 12.6)`, LO('M7.7 8.7 10.5 3.9h3l2.3 3.8', 'mt', 2.5) + P('M13.2 9.2l5 .2.5-5.2z', 'mt', 0.9))).join('');
  + F('M8.2 11h7.6l-.8 4.4H9z', '#51545f') + L('M9.4 12.2h5.2M9.8 13.8h4.4', '#01febd', 1) + L('M8 17h8M8.4 19.4h7.2', INK, 0.9, 0.55) + L('M4 13.4l1.8.6M20 13.4l-1.8.6', INK, 0.9, 0.6);

// -- what goes in an empty outfit slot: its shape, sunk in the dark
const GH = (d) => `<path d="${d}" fill="url(#gh)" fill-rule="evenodd"/>`, GL = (d, w = 1) => L(d, '#12a37f', w, 0.65);
I.eq_hat = GH('M6 14.4V9.6L9 5.4h6l3 4.2v4.8l4 1.2v2.8H2v-2.8z') + GL('M6.4 13h11.2M9.4 6.4l-1.8 3.4');
I.eq_face = GH('M7 2.4h10l3 3.8v7.4L16.2 21H7.8L4 13.6V6.2zM6.8 8.4v3.2l3.6.8 1-1.8-1-2.2zM17.2 8.4l-3.6 0-1 2.2 1 1.8 3.6-.8z') + GL('M9.4 16h5.2M10.4 18h3.2');
I.eq_jacket = GH('M8.4 2.6 2.2 6.2 1 17.6l3.6.6L6 11.6v10h12v-10l1.4 6.6 3.6-.6-1.2-11.4-6.2-3.6L12 7z') + GL('M12 7v14.4M8.4 2.8l1.8 6.4 1.8-2.4 1.8 2.4 1.8-6.4M8 15.6h2.4M13.6 15.6H16');
I.eq_inner_top = GH('M8 2.8h1.8c.4 2.6 1.2 3.8 2.2 3.8s1.8-1.2 2.2-3.8H16v5l2.4 3.4v9.4H5.6v-9.4L8 7.8z') + GL('M6.4 19h11.2');
I.eq_outer_top = GH('M8.2 2.8 2.2 6.4l2 5.2 2.4-1v10.8h10.8V10.6l2.4 1 2-5.2-6-3.6L14 5.4h-4z') + GL('M7.4 19.4h9.2M10 5.6l2 1.6 2-1.6');
I.eq_inner_bottom = GH('M3 7h18v3.8l-5.4 6.6h-1.8L12 15.2l-1.8 2.2H8.4L3 10.8z') + GL('M3.4 9h17.2');
I.eq_outer_bottom = GH('M6 2.4h12l1.6 19.2h-5.2L12 9.6 9.6 21.6H4.4z') + GL('M6.2 5h11.6M12 5v4');
I.eq_feet_inner = GH('M9 2h7v11.4l3 3v3.2l-1.8 2h-6l-5-5.6 2.8-3z') + GL('M9.4 4.8h6.2M9.4 7.2h6.2');
I.eq_feet_outer = GH('M4.6 5h7.2v7.2l3.4 2.2 5.4 1.2 1.2 2v2.8H4.6z') + GL('M4.8 18h16.8M12 11.6l-2.4.8M13.6 13.2l-2 1.2');

// -- the Hollow (docs/hollow.md): black chitin, pale bone, amber resin and lumen green
I.hive = P('M12 1.8 20.6 6.8v10.4L12 22.2 3.4 17.2V6.8z', 'ch') + L('M6 8.6c1.6-1.4 3.6-2.2 6-2.2s4.4.8 6 2.2M6 15.4c1.6 1.4 3.6 2.2 6 2.2s4.4-.8 6-2.2', '#62ff95', 0.9, 0.55)
  + P('M4.6 12C7 8.8 9.4 7.4 12 7.4s5 1.4 7.4 4.6C17 15.2 14.6 16.6 12 16.6S7 15.2 4.6 12z', 'ag', 1.1) + E(12, 12, 1.3, 3.6, INK, 0, 0.6) + CF(12, 10.4, 0.6, '#ffffff', 0.8);
I.ufo = F('M8.6 14.2h6.8l3.6 7.6H5z', 'ag', 0.4) + P('M7.2 10.8c0-3.2 2.1-5.6 4.8-5.6s4.8 2.4 4.8 5.6', 'ag', 1.1) + HI('M9.2 8.6c.5-1 1.3-1.6 2.2-1.8', 0.9, 0.8)
  + E(12, 11.6, 9.8, 3.3, 'ch', 0, 1.2) + L('M3.6 11.2c2.4.9 5.2 1.3 8.4 1.3s6-.4 8.4-1.3', '#9fb5a8', 0.7, 0.7)
  + CF(6.2, 12.4, 0.95, '#b4ffcc') + CF(12, 13.3, 0.95, '#b4ffcc') + CF(17.8, 12.4, 0.95, '#b4ffcc');
I.crown = P('M3.4 18.6 4.2 9.4l2.4 3.8L8 6.4l2.2 5.6L12 3.2l1.8 8.8L16 6.4l1.4 6.8 2.4-3.8.8 9.2c-2.6 1-5.4 1.5-8.6 1.5s-6-.5-8.6-1.5z', 'ch', 1.2)
  + L('M4.4 16.4c2.4.8 4.9 1.2 7.6 1.2s5.2-.4 7.6-1.2', '#62ff95', 1.1) + C(12, 15.9, 1.5, 'ag', 0.9)
  + CF(12, 3.4, 0.9, '#b4ffcc') + CF(8, 6.6, 0.8, '#b4ffcc') + CF(16, 6.6, 0.8, '#b4ffcc') + CF(4.3, 9.6, 0.7, '#b4ffcc') + CF(19.7, 9.6, 0.7, '#b4ffcc');
I.tether = RING(8.4, 8.4, 5, 'ch', 2.4) + L('M3.4 8.4a5 5 0 0 1 10 0', '#62ff95', 0.8, 0.95)
  + E(13.8, 13.9, 1.6, 1.1, 'ch', 45, 0.9) + E(15.9, 16, 1.6, 1.1, 'ch', 45, 0.9) + E(18, 18.1, 1.6, 1.1, 'ch', 45, 0.9)
  + LO('M19.4 19.6c1.6.6 2.2 2.2 1.2 3.2-.8.8-2.2.6-2.6-.4', 'ch', 1.3);
I.pod = R(5, 17, 2.4, 4, 0.8, 'bn', 0.9) + R(16.6, 17, 2.4, 4, 0.8, 'bn', 0.9)
  + P('M5.6 6.6h12.8c2.3 0 4.2 2.4 4.2 5.4s-1.9 5.4-4.2 5.4H5.6c-2.3 0-4.2-2.4-4.2-5.4s1.9-5.4 4.2-5.4z', 'ch', 1.2)
  + P('M6.4 8.6h11.2c1.4 0 2.6 1.5 2.6 3.4s-1.2 3.4-2.6 3.4H6.4c-1.4 0-2.6-1.5-2.6-3.4s1.2-3.4 2.6-3.4z', 'ag', 0.9)
  + F('M3.9 13.2c2-.8 3.6.6 5.6 0s3.4-1 5.4-.2 3.4.4 5.2.2c-.3 1.2-1.3 2.2-2.5 2.2H6.4c-1.2 0-2.2-.9-2.5-2.2z', '#ffcf73', 0.6)
  + L('M9 8.6v6.8M15 8.6v6.8', INK, 0.9) + HI('M6.4 10.2h2', 0.9, 0.8) + HI('M10.4 10.2h3', 0.9, 0.6);
I.gland = L('M9.6 16.2c-1.4 1.6-2.2 3.4-2.4 5.6M14.4 16.2c1.4 1.6 2.2 3.4 2.4 5.6', INK, 3.2) + L('M9.6 16.2c-1.4 1.6-2.2 3.4-2.4 5.6M14.4 16.2c1.4 1.6 2.2 3.4 2.4 5.6', '#d94a5c', 1.5)
  + F('M12 2.4c4.2 0 7.2 3.4 7.2 7.6 0 3.6-2.4 6.6-5.4 7.2h-3.6c-3-.6-5.4-3.6-5.4-7.2 0-4.2 3-7.6 7.2-7.6z', '#e66a7c', 0.5)
  + L('M12 2.4c4.2 0 7.2 3.4 7.2 7.6 0 3.6-2.4 6.6-5.4 7.2h-3.6c-3-.6-5.4-3.6-5.4-7.2 0-4.2 3-7.6 7.2-7.6z', INK, 1.2)
  + L('M7.6 8.6c1.4-2.2 4-3 6.2-1.8M8.4 13.4c1.8 1.2 4.6 1.2 6.6-.4', '#ffb0b8', 0.9, 0.85)
  + P('M12 7.6l2.6 2.8-2.6 3.6-2.6-3.6z', 'am', 0.9) + HI('M7.4 6.2c.6-1 1.4-1.8 2.4-2.2', 1, 0.8);
// the Lithic Cocoon, with nobody in it: a crown of chitin spurs on a spine of bone, rising out of the notch of the back-shell
// (amber resin on its roots; at each side a tower with a seam of light up its lip and a chitin horn sweeping out of it); the four
// bands that hold a woman before it - round the shins, low on the hips, a claw for each upper arm - and two of its crystals.
// Nothing in it closes round anyone.
I.cocoon = P('M12 7.4 6.6 5 7 4l3.3.4L8.6 1.4l1-.6 1.8 2.5L11.4.4h1.2v2.9L14.4.8l1 .6-1.7 3L17 4l.4 1z', '#8ea398', 0.7)
  + P('M11.2 6.6' + 'l-.6.5v1l.6.6'.repeat(5) + 'h1.6' + 'l.6-.6v-1l-.6-.5'.repeat(5) + 'z', 'bn', 0.75)
  + P('M3.5 9.8C3.5 6.6 2.7 3.7.8 1.1c2.5 1.4 4 3.4 4.8 5.9zM20.5 9.8c0-3.2.8-6.1 2.7-8.7-2.5 1.4-4 3.4-4.8 5.9z', '#8ea398', 0.8)
  + P('M1.8 22.2c1.9-.9 3.2-2.4 3.2-4.8 0-2.6-1.4-3.6-1.4-6.6 0-2.3.5-4.2 1.7-6 1.7 2.8 2.8 6 3.2 9.9h7c.4-3.9 1.5-7.1 3.2-9.9 1.2 1.8 1.7 3.7 1.7 6'
    + ' 0 3-1.4 4-1.4 6.6 0 2.4 1.3 3.9 3.2 4.8-2 .4-3.8 0-5.2-1-.6.9-1.4 1.4-2.6 1.5.2-.7.1-1.2-.2-1.7H9.8c-.3.5-.4 1-.2 1.7-1.2-.1-2-.6-2.6-1.5-1.4 1-3.2 1.4-5.2 1z', 'ar', 1.2)
  + L('M5 7.2c-.5 1.6-.4 3-.2 4.4.3 1.8 1.2 2.8 1.2 5.2M19 7.2c.5 1.6.4 3 .2 4.4-.3 1.8-1.2 2.8-1.2 5.2', '#62ff95', 0.5, 0.85)
  + P('M3 8.5c3-.9 6.2.3 5.7 4.5-.9-2.1-2.9-2.8-5.5-2.5zM21 8.5c-3-.9-6.2.3-5.7 4.5.9-2.1 2.9-2.8 5.5-2.5z', '#ffc766', 0.8)
  + ((bands) => L(bands, INK, 2) + L(bands, '#ffc766', 0.95))('M4.6 14.4c2.6 1 12.2 1 14.8 0M4.7 18.7c2.6.9 12 .9 14.6 0')
  + P('M19.8 13.2l1.9-1.8 1.2 2.2-1.6 1.6z', 'ag', 0.8) + P('M4.2 17.4 2.1 16.3l-.5 2.2 1.9.9z', 'cy', 0.8);
I.organ = R(2.6, 10.6, 3, 9.8, 1.3, 'bn', 1) + R(6.6, 6.8, 3, 13.6, 1.3, 'bn', 1) + R(10.5, 3, 3, 17.4, 1.3, 'bn', 1) + R(14.4, 6.8, 3, 13.6, 1.3, 'bn', 1) + R(18.4, 10.6, 3, 9.8, 1.3, 'bn', 1)
  + RF(3.2, 12.6, 1.8, 1, 0.5, '#62ff95') + RF(7.2, 8.8, 1.8, 1, 0.5, '#62ff95') + RF(11.1, 5, 1.8, 1, 0.5, '#62ff95') + RF(15, 8.8, 1.8, 1, 0.5, '#62ff95') + RF(19, 12.6, 1.8, 1, 0.5, '#62ff95')
  + R(1.8, 19.6, 20.4, 2.6, 1, 'ch', 1);
I.wheel = RING(12, 12, 8.4, 'ch', 2.4) + L('M15 12H19.6M13.5 14.6l2.3 3.98M10.5 14.6l-2.3 3.98M9 12H4.4M10.5 9.4 8.2 5.42M13.5 9.4l2.3-3.98', INK, 2.4)
  + L('M15 12H19.6M13.5 14.6l2.3 3.98M10.5 14.6l-2.3 3.98M9 12H4.4M10.5 9.4 8.2 5.42M13.5 9.4l2.3-3.98', '#5f7a69', 1.1)
  + C(12, 12, 2.7, 'ag', 1) + L('M19.4 1.8l.4 2.4-1.8-.2 1.2 2.6', '#b4ffcc', 1, 0.95) + L('M3.4 18.6l2-.6-.2 1.8 2.4-.8', '#b4ffcc', 1, 0.95);
I.maw = F('M7.2 21.4v-9.6c0-3 2.2-5.4 4.8-5.4s4.8 2.4 4.8 5.4v9.6z', '#d8ffe4', 0.55)
  + P('M3.6 21.4V11.6C3.6 6.4 7.4 2.8 12 2.8s8.4 3.6 8.4 8.8v9.8h-3.6v-9.6c0-3-2.2-5.4-4.8-5.4S7.2 8.8 7.2 11.8v9.6z', 'bn', 1.2)
  + P('M7.2 11.05 9 10.73 7.8 9.35zM8.82 8.09 10.4 9.03 10.38 7.19zM11.1 7 12 8.6 12.9 7zM13.62 7.19 13.6 9.03 15.18 8.09zM16.2 9.35 15 10.73 16.8 11.05z', 'bn', 0.6)
  + L('M5.4 12.4v7M18.6 12.4v7', '#8a7f68', 0.8) + L('M12 13v6.6', '#62ff95', 1.2, 0.8);
I.bell = L('M2.6 9.2c-.9 1.8-.9 3.8 0 5.6M21.4 9.2c.9 1.8.9 3.8 0 5.6', '#62ff95', 1.1)
  + P('M12 2.8c2.6 0 4.4 2.2 4.6 5.4l.6 7.6c.2 1.8 1.2 3 2.4 3.8H4.4c1.2-.8 2.2-2 2.4-3.8l.6-7.6c.2-3.2 2-5.4 4.6-5.4z', 'ch', 1.2)
  + F('M12 7c1.2 0 2 1.2 2.1 2.8l.4 6.4H9.5l.4-6.4C10 8.2 10.8 7 12 7z', '#62ff95', 0.3) + HI('M9.4 6.4c.3-1.2 1-2 1.8-2.4', 1, 0.7)
  + R(4.6, 19.4, 14.8, 2, 1, 'bn', 1);
I.cradle = L('M12 1.4v5', INK, 2.8) + L('M12 1.4v5', '#a08a96', 1.3)
  + P('M12 5.6c3.4 0 5.6 3.4 5.6 8s-2.6 8.6-5.6 8.6-5.6-4-5.6-8.6 2.2-8 5.6-8z', 'lv', 1.2)
  + F('M12 9.6c1.8 0 2.8 1.8 2.8 4.2s-1.2 4.4-2.8 4.4-2.8-2-2.8-4.4 1-4.2 2.8-4.2z', '#f6efff', 0.55)
  + L('M7.4 11.6c3 .8 6.2.8 9.2 0M7 15.6c3.2.9 6.8.9 10 0', '#56398f', 0.8, 0.7);
I.memory = LO('M5.2 8.2 3.4 6M8.2 6 7.2 3.4M12 5.2V2.4M15.8 6l1-2.6M18.8 8.2l1.8-2.2', '#c8d6de', 1)
  + P('M2.6 14.4c2.4-3.4 5.6-5.2 9.4-5.2s7 1.8 9.4 5.2c-2.4 3.4-5.6 5.2-9.4 5.2s-7-1.8-9.4-5.2z', 'bn', 1.2)
  + C(12, 14.4, 3.4, 'ag', 1) + CF(12, 14.4, 1.4, INK) + CF(13, 13.4, 0.7, '#ffffff', 0.9);
I.vine = LO('M12 1.4c-1.8 3 1.6 5 0 8.2s1.4 5 .2 8.4', '#4e8a42', 1.7)
  + E(8, 9.6, 1.9, 2.6, 'bn', 0, 0.9) + E(16, 13.2, 1.9, 2.6, 'bn', 0, 0.9) + E(8.8, 16.6, 1.7, 2.3, 'bn', 0, 0.9)
  + L('M8 12.8v1.4M16 16.4v1.4', '#bfe6a8', 1) + P('M4.6 20h14.8c-.6 1.7-2.2 2.6-4 2.6H8.6c-1.8 0-3.4-.9-4-2.6z', 'ch', 1);
I.sigil = C(12, 12, 9.6, 'ch', 1.2) + RING(12, 12, 6.2, 'ag', 1.2) + E(12, 12, 1.4, 3.8, 'ag', 0, 0.8)
  + LO('M12 2.4v3.2M3.7 16.8l2.8-1.6M20.3 16.8l-2.8-1.6', '#62ff95', 1.2);
I.gem = P('M7 4h10l4 5-9 12L3 9z', 'ag', 1.2) + L('M3 9h18M7 4l2.4 5L12 21 14.6 9 17 4M9.4 9 12 4l2.6 5', INK, 0.7, 0.6) + HI('M6.4 7.4 8 5.2', 1, 0.8);

// -- weather and the sky
const CLOUD = 'M6.2 17.6 2.4 14.6v-3.8l2.8-2.6h1.6l1.6-3.4L11.6 3h3.6l3 2.4.8 2.8 2.6 2v4.2l-3.2 3.2z';
const cloud = (dx = 0, dy = 0, s = 1, g = 'cl') => T(`translate(${dx} ${dy}) translate(12 11) scale(${s}) translate(-12 -11)`, P(CLOUD, g, r2(1.1 / s)) + F('M8.4 4.8 11.6 3h3.6l.8.6-4.6 1.6-1.6 4-3 .2z', '#ffffff', g === 'sm' ? 0.25 : 0.7));
const SUN = (x, y, r, rays = 8) => {
  let s = '';
  for (let k = 0; k < rays; k++) {
    const a = (k + (rays === 8 ? 0 : 0.5)) * Math.PI * 2 / rays;
    s += `M${r2(x + Math.cos(a) * (r + 2.2))} ${r2(y + Math.sin(a) * (r + 2.2))}L${r2(x + Math.cos(a) * (r + 5))} ${r2(y + Math.sin(a) * (r + 5))}`;
  }
  return LO(s, '#ffb43c', 1.8) + P(OCT(x, y, r), 'am') + F(OCT(x, y, r * 0.55), '#ffffff', 0.55);
};
const RAIN = (n, x0, step, len = 3.6, col = '#6bf0f9') => {
  let d = '';
  for (let k = 0; k < n; k++) d += `M${r2(x0 + k * step)} ${k % 2 ? 17.6 : 16.4}l-1.7 ${len}`;
  return LO(d, col, 1.5);
};
const FLAKES = (pts) => LO(pts.map(([x, y, r]) => `M${r2(x - r)} ${y}h${r2(2 * r)}M${r2(x - r / 2)} ${r2(y - r * 0.87)}l${r2(r)} ${r2(r * 1.73)}M${r2(x + r / 2)} ${r2(y - r * 0.87)}l${r2(-r)} ${r2(r * 1.73)}`).join(''), '#ffffff', 1.1);
const STARLET = (x, y, r) => P(star(x, y, r, r * 0.32, 4), 'wh', 0.7);
I.sun = SUN(12, 12, 5.4);
I.clear = I.sun;
I.moon = CRESCENT(10.8, 12.6, 1) + STARLET(18.6, 5.2, 3) + STARLET(20, 14, 2.1);
I.cloud_sun = T('translate(5.6 -4.8) scale(.92)', SUN(12, 12, 4.8)) + cloud(-1.6, 3.4, 0.84);
I.cloud_moon = CRESCENT(15.6, 8, 0.7) + STARLET(21.4, 12.8, 1.8) + cloud(-1.8, 4, 0.8);
I.cloud = cloud(0, 1.4, 1);
I.overcast = cloud(-3, 3, 0.78, 'sm') + cloud(1.8, 0, 0.9);
I.rain = cloud(0, -2.6, 0.94) + RAIN(4, 8.4, 3.4);
I.heavy_rain = cloud(0, -3, 0.96, 'sm') + RAIN(6, 6, 2.8, 4.4, '#469fe6');
I.storm = cloud(0, -3, 0.96, 'sm') + P('M14.2 11.8 8.8 17.8h3l-1.4 5 6-7h-3.2l1.8-4z', 'am', 0.9) + RAIN(2, 6.4, 12.2, 3.8);
I.thunderstorm = I.storm;
I.snow = cloud(0, -2.6, 0.94) + FLAKES([[6.6, 18.4, 2.5], [12.2, 20.6, 2.5], [17.6, 18.4, 2.5]]);
I.snowfall = I.snow;
I.heavy_snow = cloud(0, -3, 0.96, 'sm') + FLAKES([[5, 17.8, 2.2], [9.8, 20.8, 2.3], [14.4, 17.8, 2.2], [19.2, 20.8, 2.3]]);
I.blizzard = cloud(0, -3.2, 0.92, 'sm') + FLAKES([[6.4, 20.4, 2.2], [17.2, 19.4, 2.2]]) + LO('M2 16.6h7.4M10 21.8h6M12.6 16h9.4', '#dce6ee', 1.3);
I.sleet = cloud(0, -2.6, 0.94) + RAIN(2, 7.2, 10.4) + FLAKES([[11.8, 20, 2.4]]);
I.fog = cloud(0, -3, 0.86) + LO('M2.4 16.4h12.4M17.4 16.4h4.4M4.6 20.6h4.2M11.4 20.6h9', '#cfdde6', 1.6);
I.cloudy = I.cloud_sun;
I.wind = LO('M2.2 8h11.6l2.2-2.2-1.6-2.6h-2.6M2.2 12.4h16.4l2.8 2.2-1.8 3.2h-2.8M2.2 16.8h8.6l2 2-1.6 2.6H9', '#cfeef0', 1.8);
// -- the seasons
I.spring = [0, 72, 144, 216, 288].map((a) => T(`rotate(${a} 12 12.4)`, P('M12 11 8 6.8l1-4 3-1.6 3 1.6 1 4z', 'pk', 0.9))).join('') + P(OCT(12, 12.4, 3), 'am', 0.9);
I.summer = SUN(12, 12, 5.8, 12);
I.autumn = LO('M12 22.8V9', '#b5663a', 1.6) + P('M12 1.2l2 4 3.4-1.6-.4 4 4.8.2-2.6 3.6 1.8 2.2-4.2 1 .6 3-3.4-1.2L12 19.4l-2-3-3.4 1.2.6-3-4.2-1 1.8-2.2L2.2 7.8 7 7.6l-.4-4L10 5.2z', 'am') + L('M12 6v13M12 13.4 7.6 9.8M12 13.4l4.4-3.6', '#7a3a06', 1.1);
I.winter = LO('M12 1.8v20.4M3.2 6.9l17.6 10.2M3.2 17.1 20.8 6.9', '#dffaff', 1.8) + LO('M9 3.4l3 2.8 3-2.8M9 20.6l3-2.8 3 2.8M2.6 10.6l4-1.2-1-4.2M21.4 13.4l-4 1.2 1 4.2M2.6 13.4l4 1.2-1 4.2M21.4 10.6l-4-1.2 1-4.2', '#6bf0f9', 1.3) + P(OCT(12, 12, 2.2), 'wh', 0.8);

// ---------------------------------------------------------------------------------------------- serving them
const GRAD_DEF = (k) => {
  const [a, b, c] = GRAD[k];
  return `<linearGradient id="${k}" x1=".35" y1="0" x2=".65" y2="1"><stop offset="0" stop-color="${a}"/><stop offset=".4" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>`;
};

export const ICON_NAMES = Object.keys(I);

// the whole SVG document of an icon (or null for a name that is not one)
export function iconSvg(name) {
  const body = I[name];
  if (body === undefined) return null;
  const used = new Set();
  body.replace(/url\(#([a-z]+)\)/g, (m, k) => { used.add(k); return m; });
  const defs = [...used].filter((k) => GRAD[k]).map(GRAD_DEF).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">${defs ? '<defs>' + defs + '</defs>' : ''}${body}</svg>`;
}

const urls = new Map();
export function iconUrl(name) {
  if (!urls.has(name)) {
    const s = iconSvg(name) || iconSvg('info');
    urls.set(name, 'data:image/svg+xml,' + encodeURIComponent(s));
  }
  return urls.get(name);
}

// the stylesheet: .ri (an icon's box) and .ri-<name> (its picture) for every icon. Once per page.
export function installIcons() {
  if (typeof document === 'undefined' || document.getElementById('rb-icons')) return;
  const css = ['.ri{display:inline-block;width:1.3em;height:1.3em;flex:none;vertical-align:-.3em;background:no-repeat center/contain;}'];
  for (const n of ICON_NAMES) css.push(`.ri-${n}{background-image:url("${iconUrl(n)}");}`);
  const st = document.createElement('style');
  st.id = 'rb-icons';
  st.textContent = css.join('\n');
  document.head.appendChild(st);
}

// an icon element: <i class="ri ri-name"> (a name that is not an icon shows the plain plate of 'info' - and says so,
// once, so a mistyped name never goes unnoticed)
const unknown = new Set();
export function icon(name, cls = '') {
  let n = name;
  if (I[name] === undefined) {
    n = 'info';
    if (!unknown.has(name)) { unknown.add(name); console.error('icons.js: no icon called ' + JSON.stringify(name)); }
  }
  return h('i', { class: 'ri ri-' + n + (cls ? ' ' + cls : ''), 'aria-hidden': 'true' });
}
export const hasIcon = (name) => I[name] !== undefined;

// which icon goes with what the server says: a notice's kind, the weather, the season, a skill, a feeling, a need
export const KIND_ICON = {
  damage: 'damage', combat: 'combat', body: 'body', money: 'coin', npc: 'chat', news: 'news', system: 'gear', town: 'town', warn: 'warn',
  info: 'info', world: 'globe', craft: 'craft', farm: 'wheat', item: 'crate', eat: 'bowl', skill: 'star', animal: 'paw', death: 'skull',
  birth: 'sprout', law: 'scales', gift: 'gift', discovery: 'compass', travel: 'compass', privacy: 'eye', creative: 'creative', hollow: 'hive',
};
export function kindIcon(kind) { return KIND_ICON[kind] || (hasIcon(kind) ? kind : 'info'); }

export function weatherIcon(label, night) {
  const l = String(label || '').toLowerCase();
  if (l.includes('blizzard')) return 'blizzard';
  if (l.includes('heavy snow')) return 'heavy_snow';
  if (l.includes('snow')) return 'snow';
  if (l.includes('sleet')) return 'sleet';
  if (l.includes('thunder') || l.includes('storm')) return 'storm';
  if (l.includes('heavy rain')) return 'heavy_rain';
  if (l.includes('rain')) return 'rain';
  if (l.includes('fog')) return 'fog';
  if (l.includes('overcast')) return 'overcast';
  if (l.includes('cloud')) return night ? 'cloud_moon' : 'cloud_sun';
  return night ? 'moon' : 'sun';
}
export const SEASON_ICON = ['spring', 'summer', 'autumn', 'winter'];

// your skills (sim/player.py SKILLS)
const SKILL_ICON = { melee: 'sword', knife: 'knife', firearm: 'weapon', bow: 'bow', unarmed: 'fist', stealth: 'stealth', speech: 'chat', trade: 'trade', crafting: 'craft', smithing: 'anvil', cooking: 'pan',
  farming: 'wheat', medicine: 'heal', music: 'music', building: 'bricks', mining: 'pick', woodcutting: 'axe', fishing: 'fish', alchemy: 'effect', animal_handling: 'paw', survival: 'campfire', energy: 'bolt' };
export const skillIcon = (k) => SKILL_ICON[k] || 'star';
// a feeling (life/mind.py EMOTIONS); a need of the mind or the body, an outfit slot
export const emotionIcon = (k) => (hasIcon('em_' + k) ? 'em_' + k : 'em_calm');
const NEED_ICON = { hunger: 'food', thirst: 'water', energy: 'energy', sleep: 'sleep', fatigue: 'energy', bladder: 'bladder', hygiene: 'hygiene', warmth: 'warmth', temp: 'warmth', social: 'party', fun: 'dice', comfort: 'sitting', safety: 'lock',
  purpose: 'target', affection: 'hearts', spirituality: 'laurel', beauty: 'spring', privacy: 'eye', autonomy: 'fly', money: 'coin' };
export const needIcon = (k) => NEED_ICON[k] || 'pulse';
export const slotIcon = (k) => (hasIcon('eq_' + k) ? 'eq_' + k : 'eq_outer_top');

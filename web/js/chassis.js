// The metal the HUD is built into: gunmetal chassis, drawn as SVG - chamfered and notched plates whose every edge is lit
// by the way it faces (light from above, a little from the left), cap bands along the top and the bottom, wells sunk into
// them and keys standing out of them, and the amber light that glows on a raised tab. Pure strings: nothing here touches
// the page, so a chassis is one innerHTML at its own fixed size, crisp at any scale the HUD is shown at (ui.js --hs).
//
// The windows' frames are the same metal in CSS (style.css .panel): they stretch with what is in them.

const r1 = (v) => Math.round(v * 10) / 10;
const hex = (n) => n.toString(16).padStart(2, '0');
const lerpHex = (a, b, t) => {
  const p = (s, i) => parseInt(s.slice(1 + i * 2, 3 + i * 2), 16);
  return '#' + [0, 1, 2].map((i) => hex(Math.round(p(a, i) + (p(b, i) - p(a, i)) * t))).join('');
};

// an edge's colour from how much it faces the light (-1 .. 1)
const LIT = '#b4b8c6', MID = '#4e515b', DARK = '#08090b';
function edgeCol(k, amt = 1) { return k >= 0 ? lerpHex(MID, LIT, Math.min(1, k * amt)) : lerpHex(MID, DARK, Math.min(1, -k * 1.35)); }

// is a ring of points clockwise on the screen (y down)?
function clockwise(pts) {
  let a = 0;
  for (let i = 0; i < pts.length; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % pts.length]; a += (x1 - x0) * (y1 + y0); }
  return a < 0;
}

const pathOf = (pts) => 'M' + pts.map(([x, y]) => r1(x) + ' ' + r1(y)).join('L') + 'Z';

// the ring's edges as thin lines just inside it, each lit by its own facing; sunk: a well (the light the other way round)
export function bevel(pts, w = 1.4, { sunk = false, amt = 1, o = 1 } = {}) {
  const cw = clockwise(pts), out = [];
  for (let i = 0; i < pts.length; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % pts.length];
    const dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy);
    if (l < 0.01) continue;
    // the way out of the ring, and how much light falls on an edge facing that way
    let nx = dy / l, ny = -dx / l;
    if (!cw) { nx = -nx; ny = -ny; }
    let k = -ny * 0.94 - nx * 0.34;
    if (sunk) k = -k * 0.8;
    const hx = -nx * w / 2, hy = -ny * w / 2;
    out.push(`<path d="M${r1(x0 + hx)} ${r1(y0 + hy)}L${r1(x1 + hx)} ${r1(y1 + hy)}" stroke="${edgeCol(k, amt)}" stroke-width="${w}" stroke-linecap="square"${o < 1 ? ` opacity="${o}"` : ''}/>`);
  }
  return `<g fill="none">${out.join('')}</g>`;
}

// a plate: the ring filled with metal, a dark line round it, its edges lit
export function plate(pts, fill = 'url(#chBody)', w = 1.4, o = {}) {
  return `<path d="${pathOf(pts)}" fill="${fill}" stroke="#050607" stroke-width="2" stroke-linejoin="round"/>` + bevel(pts, w, o);
}

const rect = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];

// a well sunk into the metal: black (or fill) with its rim lit from below
export function well(x, y, w, h, fill = '#000') {
  return `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>` + bevel(rect(x - 1.2, y - 1.2, w + 2.4, h + 2.4), 1.2, { sunk: true, amt: 0.62 });
}

// a key standing out of the metal: a face with four broad bevels, mitred at the corners (the ?, MAP and test tube keys)
export function key(x, y, w, h, b = 5) {
  const q = (d, c) => `<path d="${d}" fill="${c}"/>`;
  const X = x + w, Y = y + h;
  return `<rect x="${x - 1}" y="${y - 1}" width="${w + 2}" height="${h + 2}" fill="#08090b"/>`
    + q(`M${x} ${y}H${X}L${X - b} ${y + b}H${x + b}Z`, 'url(#chKeyTop)')
    + q(`M${x} ${y}L${x + b} ${y + b}V${Y - b}L${x} ${Y}Z`, '#33353c')
    + q(`M${X} ${y}L${X - b} ${y + b}V${Y - b}L${X} ${Y}Z`, '#17181c')
    + q(`M${x} ${Y}L${x + b} ${Y - b}H${X - b}L${X} ${Y}Z`, '#0f1013')
    + `<rect x="${x + b}" y="${y + b}" width="${w - 2 * b}" height="${h - 2 * b}" fill="url(#chKeyFace)"/>`;
}

// the amber light in a raised tab: white hot in the middle, gone at its ends
export function amber(x, y, w, h = 6) {
  const cx = x + w / 2, cy = y + h / 2;
  return `<g class="amb"><ellipse cx="${r1(cx)}" cy="${r1(cy)}" rx="${r1(w * 0.52)}" ry="${r1(h * 1.7)}" fill="url(#chAmbHalo)"/>`
    + `<rect x="${x}" y="${r1(cy - h * 0.24)}" width="${w}" height="${r1(h * 0.5)}" fill="url(#chAmb)"/>`
    + `<ellipse cx="${r1(cx)}" cy="${r1(cy)}" rx="${r1(w * 0.36)}" ry="${r1(h * 0.42)}" fill="url(#chAmbCore)"/></g>`;
}

// what every chassis is painted with
export const DEFS = `<defs>
<linearGradient id="chBody" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b3d45"/><stop offset=".18" stop-color="#2e3036"/><stop offset=".8" stop-color="#25272c"/><stop offset="1" stop-color="#1d1e22"/></linearGradient>
<linearGradient id="chCap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4c4f59"/><stop offset="1" stop-color="#2c2e34"/></linearGradient>
<linearGradient id="chFoot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b2d32"/><stop offset="1" stop-color="#1a1b1f"/></linearGradient>
<linearGradient id="chPlate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7d8092"/><stop offset=".4" stop-color="#5b5e6b"/><stop offset="1" stop-color="#3a3c43"/></linearGradient>
<linearGradient id="chKeyTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a8da0"/><stop offset="1" stop-color="#5a5d6b"/></linearGradient>
<linearGradient id="chKeyFace" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#303238"/><stop offset="1" stop-color="#232529"/></linearGradient>
<linearGradient id="chAmb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7a3a08" stop-opacity="0"/><stop offset=".12" stop-color="#944a0f"/><stop offset=".34" stop-color="#e08a22"/><stop offset=".5" stop-color="#ffe9ad"/><stop offset=".66" stop-color="#e08a22"/><stop offset=".88" stop-color="#944a0f"/><stop offset="1" stop-color="#7a3a08" stop-opacity="0"/></linearGradient>
<radialGradient id="chAmbHalo"><stop offset="0" stop-color="#ffb347" stop-opacity=".62"/><stop offset=".45" stop-color="#cf771b" stop-opacity=".3"/><stop offset="1" stop-color="#cf771b" stop-opacity="0"/></radialGradient>
<radialGradient id="chAmbCore"><stop offset="0" stop-color="#fffdf2"/><stop offset=".5" stop-color="#ffe09a" stop-opacity=".85"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
</defs>`;

// a chassis: the svg round what is drawn in it
export const svg = (w, h, body) => `<svg class="ch-svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true">${DEFS}${body}</svg>`;

// a bar along the bottom of the screen: a cap band over a body over a foot band, corners cut, a notch in the caps, a raised
// tab with the amber light at one end. side: the end the tab stands at ('r' | 'l'); tab: its width; notch: [from, to]
export function barChassis(w, h, { side = 'r', tab = 150, notch = [92, 154], cap = 28, foot = 14 } = {}) {
  const T = 17, m = (x) => (side === 'r' ? x : w - x);                    // (T: the top of the cap band; mirrored for the other end)
  const c = 12, b = h - foot, x0 = 3, x1 = w - 3, ti = x1 - tab;
  const ring = (pts) => (side === 'r' ? pts : pts.map(([x, y]) => [m(x), y]).reverse());
  const top = ring([[x0, cap], [x0, T + c - 2], [x0 + c, T], [notch[0], T], [notch[0], T + 7], [notch[1], T + 7], [notch[1], T], [ti - 15, T], [ti, 3],
    [x1 - c, 3], [x1, 3 + c], [x1, cap]]);
  const body = ring([[x0, cap], [x1, cap], [x1, b], [x0, b]]);
  const base = ring([[x0, b], [x1, b], [x1 - c, h - 2], [notch[1], h - 2], [notch[1], h - 9], [notch[0], h - 9], [notch[0], h - 2], [x0 + c, h - 2]]);
  const ax = side === 'r' ? ti + 4 : w - (x1 - 10), aw = tab - 14;
  return plate(top, 'url(#chCap)') + plate(base, 'url(#chFoot)', 1.2) + plate(body, 'url(#chBody)', 1.2, { amt: 0.55 })
    + `<path d="${pathOf(ring([[ti + 6, 15], [ti + 14, 9], [x1 - 22, 9], [x1 - 14, 15]]))}" fill="#15161a" opacity=".7"/>` + amber(ax, 10.5, aw, 6);
}

// ---------------------------------------------------------------------------------------------- the HUD's four pieces
// (each says where its wells and keys are, so that ui.js lays what goes in them exactly there: [x, y, w, h])

// bottom left, the bio monitor: three bars and their figures, the test tube, ? and MAP, your purse, the three modes
export const VITALS = { w: 500, h: 112, bars: [[15, 31, 172, 19], [15, 55, 172, 19], [15, 79, 172, 17]], nums: [[194, 31, 44, 19], [194, 55, 44, 19], [194, 79, 44, 17]],
  bio: [247, 30, 52, 67], help: [303, 30, 50, 32], map: [303, 65, 50, 32], purse: [361, 31, 64, 65], modes: [[431, 31, 58, 19], [431, 54, 58, 19], [431, 77, 58, 19]] };
export function vitalsChassis() {
  const V = VITALS, W = (r, f) => well(r[0], r[1], r[2], r[3], f);
  return svg(V.w, V.h, barChassis(V.w, V.h, { side: 'r', tab: 146 }) + W(V.bars[0], '#014432') + W(V.bars[1], '#4f0113') + W(V.bars[2], '#4a2a05')
    + V.nums.map((r) => W(r)).join('') + key(...V.bio) + key(...V.help, 4) + key(...V.map, 4) + W(V.purse, '#121315') + V.modes.map((r) => W(r, '#0b0c0e')).join(''));
}

// bottom right, what you carry: the log, the people with you, your pack; and what is in your hand on a black screen
export const KIT = { w: 372, h: 112, wells: [[14, 31, 54, 65], [73, 31, 54, 65], [132, 31, 54, 65]], screen: [194, 31, 164, 65] };
export function kitChassis() {
  const K = KIT;
  return svg(K.w, K.h, barChassis(K.w, K.h, { side: 'l', tab: 134, notch: [66, 128] }) + K.wells.map((r) => well(...r, '#1d1e22')).join('') + well(...K.screen));
}

// the middle of the lower edge: nine cells in a rail
export const RAIL = { w: 494, h: 78, cell: 50, x: 13, y: 16 };
export function railChassis() {
  const { w, h, cell, x, y } = RAIL, n = 9, W = n * cell + (n - 1) * 2;
  const top = [[3, y - 4], [3, 9], [10, 2], [96, 2], [96, 7], [w - 96, 7], [w - 96, 2], [w - 10, 2], [w - 3, 9], [w - 3, y - 4]];
  const body = [[3, y - 4], [w - 3, y - 4], [w - 3, h - 8], [w - 10, h - 2], [10, h - 2], [3, h - 8]];
  let lines = '';
  for (let i = 1; i < n; i++) lines += `<rect x="${x + i * (cell + 2) - 2}" y="${y}" width="2" height="${cell}" fill="url(#chPlate)"/>`;
  return svg(w, h, plate(top, 'url(#chCap)') + plate(body, 'url(#chBody)', 1.2, { amt: 0.55 }) + well(x, y, W, cell) + lines);
}

// hanging from the top: the time, the compass, the weather
export const TOP = { w: 688, h: 54, clock: [14, 5, 172, 32], compass: [202, 6, 284, 28], wx: [502, 5, 172, 32] };
export function topChassis() {
  const { w, h } = TOP;
  const back = [[4, -6], [w - 4, -6], [w - 4, 32], [w - 16, 44], [w - 184, 44], [w - 194, h - 2], [194, h - 2], [184, 44], [16, 44], [4, 32]];
  return svg(w, h, plate(back, 'url(#chBody)', 1.4) + well(...TOP.clock, '#020504') + well(...TOP.compass, '#020504') + well(...TOP.wx, '#020504'));
}

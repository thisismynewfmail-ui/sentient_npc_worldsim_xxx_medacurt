// The world map's pictures, drawn on a canvas the way a ship's deck plan is marked: every kind of settlement as a dark plate
// of eight sides ringed in its realm's colour, a sign of light cut in it; the sites of the lost age as violet diamonds;
// names on plates of ice blue; roads as conductors by what they are made of, rivers by their width; your journey in amber,
// you a red arrow and the way you face, your marker, a pin, people and animals, parties of explorers, a compass rose, a
// grid and a scale. The map key (map.js) draws its entries with these very functions, so the key always shows exactly
// what the map does.
import { drawStar } from './beacon.js';

const INK = '#00100c';
const TEAL = '#35bdb2';             // a plate's rim where no realm gives it a colour
const LIGHT = '#a8fff0';            // the signs cut in the plates
const AMBER = '#ffb84a';
const FONT = 'Electrolize, "Saira Semi Condensed", sans-serif', WIDE = 'Michroma, Electrolize, sans-serif';

// ------------------------------------------------------------------------------------------------ the kinds
export const TOWN_KINDS = [['metropolis', 'Metropolis'], ['city', 'City'], ['town', 'Town'], ['village', 'Village'], ['hamlet', 'Hamlet'],
  ['fortress', 'Fortress'], ['monastery', 'Monastery'], ['mining', 'Mining town'], ['fishing', 'Fishing town'], ['farm', 'Farm town'],
  ['industrial', 'Industrial town'], ['camp', 'Camp'], ['ruins', 'Ruins']];
export const SITE_KINDS = [['ancient_vault', 'Sealed vault'], ['overgrown_temple', 'Overgrown temple'], ['ziggurat', 'Ziggurat'],
  ['mountain_gate', 'Mountain gate'], ['stone_circle', 'Stone circle'], ['dragon_shrine', 'Dragon shrine']];
export const ROAD_KINDS = [['asphalt', 'Highway'], ['cobble_road', 'Cobbled road'], ['gravel', 'Gravel road'], ['path', 'Dirt track']];
export const LIFE_KINDS = [['npc', 'Person nearby'], ['party', 'Companion'], ['animal', 'Animal'], ['hostile', 'Hostile creature']];
export const EXP_KINDS = [['expedition', 'Expedition'], ['work', 'Work party'], ['outing', 'Outing']];
export const EXP_STATES = [['travelling', '#7dd6f3', 'Travelling'], ['returning', '#01febd', 'Returning home'], ['camping', '#ff8c3a', 'Camping'],
  ['resting', '#a9adbc', 'Resting'], ['exploring', '#c08cff', 'Exploring'], ['working', '#ffb84a', 'Working']];
export const EXP_COL = Object.fromEntries(EXP_STATES.map(([k, c]) => [k, c]));

const TOWN_R = { metropolis: 11.5, city: 10.5, town: 9.5, industrial: 9.5, fortress: 9.5, village: 8.5, monastery: 8.5, mining: 8.5,
  fishing: 8.5, farm: 8.5, ruins: 8.5, hamlet: 7.5, camp: 7.5 };
export const townRadius = (type) => TOWN_R[type] || 8.5;

// ------------------------------------------------------------------------------------------------ small helpers
function disc(g, x, y, r, fill) { g.fillStyle = fill; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
const OCT = (r) => Array.from({ length: 8 }, (_, i) => { const a = Math.PI / 8 + i * Math.PI / 4; return [Math.cos(a) * r, Math.sin(a) * r]; });       // eight sides about (0, 0)
function poly(g, pts, fill, stroke, lw) {
  g.beginPath();
  pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  g.closePath();
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); }
}
function line(g, pts, col, lw) {
  g.beginPath();
  pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke();
}
// a gabled house on the ground line y = 0 of a glyph's box: walls, a roof, a dark door
function gable(g, x, base, w, hh, c, door = true) {
  poly(g, [[x - w / 2, base], [x - w / 2, base - hh], [x, base - hh - w * 0.55], [x + w / 2, base - hh], [x + w / 2, base]], c);
  if (door) { g.fillStyle = 'rgba(0,16,12,.85)'; g.fillRect(x - w * 0.14, base - hh * 0.62, w * 0.28, hh * 0.62); }
}

// ------------------------------------------------------------------------------------------------ settlements
// each pictogram on a 20 x 20 box about (0, 0), in the colour c
const TOWN_GLYPH = {
  metropolis(g, c) {
    g.fillStyle = c;
    g.fillRect(-7.4, -1.6, 4.2, 9); g.fillRect(-2.5, -6, 5, 13); g.fillRect(3.4, -3.6, 4, 10.6);
    poly(g, [[-2.5, -6], [0, -9.4], [2.5, -6]], c);
    g.fillStyle = 'rgba(0,16,12,.85)';
    for (let k = 0; k < 4; k++) { g.fillRect(-1.5, -4 + k * 2.6, 1, 1.3); g.fillRect(0.5, -4 + k * 2.6, 1, 1.3); }
    for (let k = 0; k < 3; k++) { g.fillRect(-6.2, 0.4 + k * 2.2, 1.6, 1); g.fillRect(4.6, -1.6 + k * 2.6, 1.6, 1.1); }
  },
  city(g, c) {
    g.fillStyle = c;
    g.beginPath(); g.arc(0, -0.6, 4.6, Math.PI, 0); g.fill();
    g.fillRect(-5.2, -0.8, 10.4, 7.8);
    g.fillRect(-8.2, -3.6, 2.8, 10.6); g.fillRect(5.4, -3.6, 2.8, 10.6);
    poly(g, [[-8.2, -3.6], [-6.8, -7.2], [-5.4, -3.6]], c); poly(g, [[5.4, -3.6], [6.8, -7.2], [8.2, -3.6]], c);
    g.fillRect(-0.5, -8.4, 1, 3.4);
    g.fillStyle = 'rgba(0,16,12,.85)';
    g.beginPath(); g.arc(0, 7, 1.8, Math.PI, 0); g.fill(); g.fillRect(-1.8, 5.2, 3.6, 1.8);
    g.fillRect(-3.8, 1.2, 1.2, 1.8); g.fillRect(2.6, 1.2, 1.2, 1.8);
  },
  town(g, c) { gable(g, -4.8, 7, 5.6, 4.6, c); gable(g, 4.8, 7, 5.6, 4.6, c); gable(g, 0, 4.8, 6.4, 5.6, c); },
  village(g, c) { gable(g, -3.6, 7, 6.4, 5, c); gable(g, 4.2, 7, 5.2, 4, c); },
  hamlet(g, c) {
    g.fillStyle = c; g.fillRect(2, -5.6, 1.8, 4);
    gable(g, 0, 7, 9, 6.4, c);
    g.fillStyle = 'rgba(168,255,240,.55)'; disc(g, 3.6, -7.4, 1.5, 'rgba(168,255,240,.55)'); disc(g, 5.4, -9, 1.1, 'rgba(168,255,240,.4)');
  },
  fortress(g, c) {
    g.fillStyle = c;
    g.fillRect(-6.6, -3.4, 13.2, 10.4);
    for (let k = 0; k < 4; k++) g.fillRect(-6.6 + k * 3.6, -6, 2.4, 2.8);
    g.fillStyle = 'rgba(0,16,12,.88)';
    g.beginPath(); g.arc(0, 2.6, 2.4, Math.PI, 0); g.lineTo(2.4, 7); g.lineTo(-2.4, 7); g.closePath(); g.fill();
    g.fillRect(-4.6, -1.6, 1.2, 2.2); g.fillRect(3.4, -1.6, 1.2, 2.2);
  },
  monastery(g, c) {
    gable(g, -2.6, 7, 8.6, 5.4, c);
    g.fillStyle = c; g.fillRect(3.2, -4.4, 4, 11.4);
    poly(g, [[2.8, -4.4], [5.2, -7.4], [7.6, -4.4]], c);
    g.fillRect(4.7, -10, 1, 3.2); g.fillRect(3.9, -9.1, 2.6, 0.9);
    g.fillStyle = 'rgba(0,16,12,.85)'; g.beginPath(); g.arc(5.2, -1.4, 1.1, Math.PI, 0); g.fill(); g.fillRect(4.1, -1.4, 2.2, 1.2);
  },
  mining(g, c) {
    line(g, [[-6.4, 7], [5.6, -5]], c, 1.9);                           // the pick's haft
    g.beginPath(); g.moveTo(1.6, -8.4); g.quadraticCurveTo(6.8, -7.6, 8.4, -2.4); g.lineTo(7.2, -2.2); g.quadraticCurveTo(5.8, -6, 2, -6.8); g.closePath();
    g.fillStyle = c; g.fill();
    line(g, [[6.4, 7], [-3.6, -3]], c, 1.9);                           // the shovel
    poly(g, [[-3.2, -2.4], [-6.6, -6], [-5.6, -8.6], [-2.2, -6.4], [-1.4, -4.2]], c);
    disc(g, 0, 7.2, 1.2, c);
  },
  fishing(g, c) {
    g.fillStyle = c;
    g.beginPath(); g.ellipse(-1.2, -1, 6, 3.8, 0, 0, Math.PI * 2); g.fill();
    poly(g, [[3.8, -1], [8.4, -4.6], [8.4, 2.6]], c);
    disc(g, -4.4, -2, 0.9, 'rgba(0,16,12,.9)');
    line(g, [[-1.8, -4.4], [-1.8, 2.4]], 'rgba(0,16,12,.5)', 0.8);
    g.beginPath(); g.moveTo(-8.4, 6.2);
    for (let k = 0; k < 4; k++) g.quadraticCurveTo(-6.4 + k * 4.2, 4.2, -4.3 + k * 4.2, 6.2);
    g.strokeStyle = c; g.lineWidth = 1.5; g.lineCap = 'round'; g.stroke();
  },
  farm(g, c) {
    for (const [dx, rot] of [[-3.2, -0.38], [0, 0], [3.2, 0.38]]) {
      g.save(); g.translate(dx * 0.6, 4); g.rotate(rot);
      line(g, [[0, 3.4], [0, -9.4]], c, 1.3);
      g.fillStyle = c;
      for (let k = 0; k < 3; k++) {
        g.beginPath(); g.ellipse(-1.2, -4.4 - k * 2.2, 0.9, 1.7, -0.5, 0, Math.PI * 2); g.fill();
        g.beginPath(); g.ellipse(1.2, -4.4 - k * 2.2, 0.9, 1.7, 0.5, 0, Math.PI * 2); g.fill();
      }
      g.restore();
    }
    g.fillStyle = 'rgba(0,16,12,.85)'; g.fillRect(-2.6, 4.4, 5.2, 1.4);
  },
  industrial(g, c) {
    g.fillStyle = c;
    g.fillRect(-8, -0.4, 13, 7.4);
    for (let k = 0; k < 3; k++) poly(g, [[-8 + k * 4.4, -0.4], [-8 + k * 4.4, -4.4], [-3.6 + k * 4.4, -0.4]], c);
    g.fillRect(5.6, -7.6, 2.6, 14.6);
    disc(g, 7, -9.4, 1.4, 'rgba(168,255,240,.55)'); disc(g, 5, -10.4, 1, 'rgba(168,255,240,.4)');
    g.fillStyle = 'rgba(0,16,12,.85)';
    for (let k = 0; k < 3; k++) g.fillRect(-6.6 + k * 4.2, 2, 2, 2.2);
  },
  camp(g, c) {
    poly(g, [[-8, 7], [0, -6.6], [8, 7]], c);
    poly(g, [[-1.6, 7], [0, 2], [1.6, 7]], 'rgba(0,16,12,.88)');
    line(g, [[0, -6.6], [0, -9.6]], c, 1);
    poly(g, [[0, -9.6], [3.2, -8.6], [0, -7.6]], '#ff8c3a');
  },
  ruins(g, c) {
    g.fillStyle = c;
    g.fillRect(-8, 5.4, 16, 2);
    poly(g, [[-6.6, 5.4], [-6.6, -3.4], [-5.2, -4.8], [-4.2, -3], [-4.2, 5.4]], c);
    poly(g, [[-1.2, 5.4], [-1.2, -7.4], [1.4, -7.4], [1.4, -2.4], [0.4, -1.2], [1.4, 0.2], [1.4, 5.4]], c);
    poly(g, [[4.2, 5.4], [4.2, 0.6], [5.4, -0.8], [6.8, 0.8], [6.8, 5.4]], c);
    g.fillRect(-2.6, -8.6, 5.4, 1.4);
  },
};

export const TOWN_GLYPHS = Object.keys(TOWN_GLYPH);       // (the kinds with a pictogram of their own: tests/test_hud.py)

// a settlement's plate. opts: ring (its realm's colour), state ('ruined', 'hidden'), k (size factor), r (radius)
export function drawTown(g, type, x, y, opts = {}) {
  const R = (opts.r || townRadius(type)) * (opts.k || 1) * 1.05;
  const ruined = opts.state === 'ruined', hidden = opts.state === 'hidden';
  const ring = ruined ? '#6b6e7d' : hidden ? '#6bf0f9' : (opts.ring || TEAL);
  g.save();
  g.translate(x, y);
  g.save(); g.translate(0.8, 1.6); poly(g, OCT(R + 2), 'rgba(0,0,0,.5)'); g.restore();        // its shadow on the land
  poly(g, OCT(R + 1.9), INK);
  poly(g, OCT(R + 0.9), ring);
  const sheen = g.createLinearGradient(0, -R, 0, R);              // a rim of metal: light above, dark below
  sheen.addColorStop(0, 'rgba(255,255,255,.5)'); sheen.addColorStop(0.5, 'rgba(255,255,255,0)'); sheen.addColorStop(1, 'rgba(0,0,0,.4)');
  poly(g, OCT(R + 0.9), sheen);
  const face = g.createLinearGradient(0, -R, 0, R);
  face.addColorStop(0, ruined ? '#2b2d33' : hidden ? '#0d3c48' : '#00503f'); face.addColorStop(1, ruined ? '#101114' : hidden ? '#031a22' : '#001f18');
  poly(g, OCT(R - 1.2), face);
  g.save();
  g.scale((R - 1.3) / 10.6, (R - 1.3) / 10.6);
  (TOWN_GLYPH[type] || TOWN_GLYPH.town)(g, ruined ? '#a9adbc' : hidden ? '#c9fbff' : LIGHT);
  g.restore();
  if (ruined) line(g, [[-R * 0.55, -R * 0.75], [-R * 0.1, -R * 0.15], [-R * 0.4, R * 0.15], [R * 0.2, R * 0.8]], 'rgba(0,0,0,.9)', 1.3);
  if (hidden) { g.setLineDash([3, 2.4]); g.strokeStyle = '#6bf0f9'; g.lineWidth = 1.4; g.beginPath(); OCT(R + 4.4).forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.stroke(); g.setLineDash([]); }
  g.restore();
}

// a town you have been to: the amber light burning round it at four corners - the waystone you can travel back to
export function drawWaystone(g, x, y, R) {
  const glow = g.createRadialGradient(x, y, R * 0.6, x, y, R + 10);
  glow.addColorStop(0, 'rgba(255,176,70,.42)'); glow.addColorStop(1, 'rgba(255,176,70,0)');
  disc(g, x, y, R + 10, glow);
  const ringAt = (w, col) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); OCT(R + 4.2).forEach((p, i) => (i ? g.lineTo(x + p[0], y + p[1]) : g.moveTo(x + p[0], y + p[1]))); g.closePath(); g.stroke(); };
  ringAt(3.6, INK); ringAt(1.7, AMBER);
  for (let k = 0; k < 4; k++) {
    const a = k * Math.PI / 2 - Math.PI / 4;
    const c = Math.cos(a), s = Math.sin(a);
    poly(g, [[x + c * (R + 2.6), y + s * (R + 2.6)], [x + c * (R + 7.8) - s * 2, y + s * (R + 7.8) + c * 2], [x + c * (R + 7.8) + s * 2, y + s * (R + 7.8) - c * 2]], '#ffd984', INK, 0.9);
  }
}

// the marks round whatever is chosen for the travel panel: four corners, drawing in and out - as round what you look at
export function drawSelection(g, x, y, r, t) {
  const q = r + 2 + Math.sin(t * 4) * 1.6, l = Math.max(5, r * 0.55);
  g.save();
  for (const [w, col] of [[4.4, 'rgba(0,10,8,.9)'], [2, '#7dd6f3']]) {
    g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'butt'; g.lineJoin = 'miter';
    g.beginPath();
    for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { g.moveTo(x + sx * (q - l), y + sy * q); g.lineTo(x + sx * q, y + sy * q); g.lineTo(x + sx * q, y + sy * (q - l)); }
    g.stroke();
  }
  g.restore();
}

// the map key's preview: every place of the kind under the mouse in the key glows - an ice-blue halo and a bright ring
// breathing round it (pulse 0..1)
export function drawHalo(g, x, y, r, pulse) {
  g.save();
  const R = r + 4 + pulse * 3;
  const grad = g.createRadialGradient(x, y, r * 0.4, x, y, R + 8);
  grad.addColorStop(0, 'rgba(125,214,243,0)');
  grad.addColorStop(0.55, 'rgba(107,220,249,' + (0.26 + pulse * 0.2).toFixed(3) + ')');
  grad.addColorStop(1, 'rgba(83,155,172,0)');
  g.fillStyle = grad; g.beginPath(); g.arc(x, y, R + 8, 0, Math.PI * 2); g.fill();
  g.strokeStyle = 'rgba(0,10,8,.8)'; g.lineWidth = 3.4; g.beginPath(); g.arc(x, y, R, 0, Math.PI * 2); g.stroke();
  g.strokeStyle = 'rgba(200,250,255,' + (0.65 + pulse * 0.35).toFixed(3) + ')'; g.lineWidth = 1.8; g.beginPath(); g.arc(x, y, R, 0, Math.PI * 2); g.stroke();
  g.restore();
}

// ... and every road of the kind (or every river) glows along its length
export function drawLineGlow(g, lines, toX, toY, width, pulse) {
  if (!lines.length) return;
  g.save();
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (const [w, a] of [[width + 10, 0.12 + pulse * 0.1], [width + 4, 0.3 + pulse * 0.2]]) {
    g.strokeStyle = 'rgba(125,224,249,' + a.toFixed(3) + ')';
    g.lineWidth = w;
    g.beginPath();
    for (const pts of lines) {
      if (!pts || pts.length < 2) continue;
      g.moveTo(toX(pts[0][0]), toY(pts[0][1]));
      for (let i = 1; i < pts.length; i++) g.lineTo(toX(pts[i][0]), toY(pts[i][1]));
    }
    g.stroke();
  }
  g.restore();
}

// a place in your address book: a little ribbon of mint under an amber band, pinned at the top right of its picture
export function drawBookmarkTab(g, x, y, k = 1) {
  g.save();
  g.translate(x, y); g.scale(k, k);
  g.beginPath(); g.moveTo(-3.2, -5.2); g.lineTo(3.2, -5.2); g.lineTo(3.2, 5.2); g.lineTo(0, 2.6); g.lineTo(-3.2, 5.2); g.closePath();
  g.fillStyle = '#01febd'; g.fill();
  g.strokeStyle = INK; g.lineWidth = 1.3; g.lineJoin = 'round'; g.stroke();
  g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(-2.1, -3, 1.1, 5);
  g.fillStyle = AMBER; g.fillRect(-3.2, -5.2, 6.4, 2);
  g.strokeStyle = INK; g.lineWidth = 0.8; g.strokeRect(-3.2, -5.2, 6.4, 2);
  g.restore();
}

// a spot kept in your address book (the marker, saved): an amber stud in the ground, its ribbon beside it
export function drawSpot(g, x, y) {
  g.save();
  g.fillStyle = 'rgba(0,10,8,.55)'; g.beginPath(); g.ellipse(x, y + 1.5, 5, 2.2, 0, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.arc(x, y, 3.6, 0, Math.PI * 2);
  g.fillStyle = AMBER; g.fill(); g.strokeStyle = INK; g.lineWidth = 1.3; g.stroke();
  g.fillStyle = 'rgba(255,255,255,.6)'; g.beginPath(); g.arc(x - 1.1, y - 1.1, 1, 0, Math.PI * 2); g.fill();
  g.restore();
  drawBookmarkTab(g, x + 6, y - 7, 0.95);
}

// the length of a road or a river (blocks, which are metres)
export function lineLength(pts) {
  let d = 0;
  for (let i = 1; i < (pts || []).length; i++) d += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  return d;
}

// ------------------------------------------------------------------------------------------------ sites of the lost age
const SITE_GLYPH = {
  ziggurat(g, c) { g.fillStyle = c; g.fillRect(-5, 2, 10, 2.6); g.fillRect(-3.5, -0.6, 7, 2.6); g.fillRect(-2, -3.2, 4, 2.6); },
  stone_circle(g, c) { g.fillStyle = c; for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; g.fillRect(Math.cos(a) * 4.4 - 0.9, Math.sin(a) * 4.4 - 1.2, 1.8, 2.4); } disc(g, 0, 0, 0.9, c); },
  ancient_vault(g, c) {
    g.strokeStyle = c; g.lineWidth = 1.3; g.strokeRect(-4.4, -4, 8.8, 8);
    g.fillStyle = c; g.beginPath(); g.arc(0, 1.6, 2.2, Math.PI, 0); g.lineTo(2.2, 4); g.lineTo(-2.2, 4); g.closePath(); g.fill();
  },
  overgrown_temple(g, c) {
    poly(g, [[-5.6, -1], [0, -5.2], [5.6, -1]], c);
    g.fillStyle = c; g.fillRect(-4, 0, 1.6, 4.6); g.fillRect(-0.8, 0, 1.6, 4.6); g.fillRect(2.4, 0, 1.6, 4.6);
    disc(g, -4.6, -1.6, 1.2, '#7fd66a'); disc(g, 4.4, 3.4, 1.1, '#7fd66a');
  },
  mountain_gate(g, c) {
    g.strokeStyle = c; g.lineWidth = 1.4; g.lineCap = 'square';
    g.beginPath(); g.moveTo(-5, 4.6); g.lineTo(-5, -3); g.lineTo(5, -3); g.lineTo(5, 4.6); g.moveTo(-6.2, -4.6); g.lineTo(6.2, -4.6);
    g.moveTo(-2, 4.6); g.lineTo(-2, 0); g.lineTo(2, 0); g.lineTo(2, 4.6); g.stroke();
  },
  dragon_shrine(g, c) {
    g.fillStyle = c; g.beginPath(); g.moveTo(0, -5.6); g.quadraticCurveTo(5.2, 0, 0, 5.2); g.quadraticCurveTo(-5.2, 0, 0, -5.6); g.fill();
    disc(g, 0, 1, 1.7, '#ff8c3a');
  },
  other(g, c) { poly(g, [[0, -5], [5, 0], [0, 5], [-5, 0]], c); },
};

export const SITE_GLYPHS = Object.keys(SITE_GLYPH).filter((k) => k !== 'other');

export function drawSite(g, kind, x, y, sel) {
  const S = 9.6;
  const dia = (r) => [[0, -r], [r, 0], [0, r], [-r, 0]];
  g.save();
  g.translate(x, y);
  g.save(); g.translate(0.8, 1.4); poly(g, dia(S + 2.2), 'rgba(0,0,0,.45)'); g.restore();
  poly(g, dia(S + 1.8), INK);
  poly(g, dia(S + 0.7), sel ? '#7dd6f3' : '#a47be0');
  const sheen = g.createLinearGradient(0, -S, 0, S);
  sheen.addColorStop(0, 'rgba(255,255,255,.4)'); sheen.addColorStop(0.5, 'rgba(255,255,255,0)'); sheen.addColorStop(1, 'rgba(0,0,0,.4)');
  poly(g, dia(S + 0.7), sheen);
  const face = g.createRadialGradient(-2, -3, 1, 0, 0, S);
  face.addColorStop(0, '#3a2a5c'); face.addColorStop(1, '#120a22');            // the lost age: violet, and dark
  poly(g, dia(S - 1.5), face);
  g.save(); g.scale(0.92, 0.92);
  (SITE_GLYPH[kind] || SITE_GLYPH.other)(g, '#ffd984');
  g.restore();
  g.restore();
}

// ------------------------------------------------------------------------------------------------ roads and rivers
const ROAD_W = { asphalt: 3.5, cobble_road: 3.5, gravel: 2.5, path: 2.5 };
// a road's layers, bottom first, for a surface bw pixels wide: [colour, width, dash?]
function roadLayers(mat, bw, zoomed) {
  if (mat === 'asphalt') {
    return [['rgba(0,10,8,.95)', bw + 3], ['#2f8f9e', bw + 1.4], ['#06262c', Math.max(0.8, bw * 0.62)],
      zoomed ? ['#c9fbff', Math.max(0.8, bw * 0.18), [7, 6]] : ['#9ff2fa', Math.max(0.7, bw * 0.22)]].filter(Boolean);
  }
  if (mat === 'cobble_road') {
    return [['rgba(0,10,8,.9)', bw + 2.4], ['#17806f', bw + 0.9], ['#3fd6bd', Math.max(0.8, bw * 0.46)],
      zoomed ? ['rgba(0,40,32,.85)', Math.max(0.6, bw * 0.3), [1.4, 2.6]] : null].filter(Boolean);
  }
  if (mat === 'gravel') return [['rgba(0,10,8,.8)', bw + 1.8], ['#8c90a1', Math.max(0.9, bw * 0.72)]];
  return [['rgba(0,10,8,.6)', Math.max(1.6, bw * 0.6) + 1.5], ['#a27a4c', Math.max(1, bw * 0.6), [4, 3]]];
}
const traceAll = (g, lines, toX, toY) => {
  g.beginPath();
  for (const pts of lines) pts.forEach((p, i) => (i ? g.lineTo(toX(p[0]), toY(p[1])) : g.moveTo(toX(p[0]), toY(p[1]))));
};
// lines: arrays of [x, z] in world blocks (toX/toY to the screen) - all of one material at once, layer by layer, so
// where roads meet the casings lie under the surfaces and the crossing reads as one
export function strokeRoads(g, lines, mat, scale, toX, toY) {
  if (!lines.length) return;
  const bw = Math.min(14, Math.max(1, (ROAD_W[mat] || 2.5) * scale));
  g.save();
  g.lineCap = 'round'; g.lineJoin = 'round';
  for (const [col, w, dash] of roadLayers(mat, bw, scale > 0.42)) {
    g.setLineDash(dash || []);
    traceAll(g, lines, toX, toY);
    g.strokeStyle = col; g.lineWidth = w; g.stroke();
  }
  g.restore();
}
export function drawRoads(g, roads, scale, toX, toY) {
  const by = { path: [], gravel: [], cobble_road: [], asphalt: [] };
  for (const r of roads || []) (by[r.mat] || by.path).push(r.pts);
  for (const mat of ['path', 'gravel', 'cobble_road', 'asphalt']) strokeRoads(g, by[mat], mat, scale, toX, toY);
}
export function drawRivers(g, rivers, scale, toX, toY) {
  g.save();
  g.lineCap = 'round'; g.lineJoin = 'round';
  const width = (r) => Math.min(40, Math.max(1.2, (r.w || 3) * scale));
  for (const r of rivers || []) { traceAll(g, [r.pts], toX, toY); g.strokeStyle = 'rgba(0,12,18,.9)'; g.lineWidth = width(r) + 2; g.stroke(); }
  for (const r of rivers || []) { traceAll(g, [r.pts], toX, toY); g.strokeStyle = '#1d7fa3'; g.lineWidth = width(r); g.stroke(); }
  for (const r of rivers || []) {
    const w = width(r);
    if (w < 3) continue;
    traceAll(g, [r.pts], toX, toY); g.strokeStyle = 'rgba(120,220,249,.5)'; g.lineWidth = w * 0.34; g.stroke();
  }
  g.restore();
}

// your journey: a dark casing and a dashed amber line (red when the way is refused); the dashes march along it
export function drawRoute(g, pts, toX, toY, ok, t = 0) {
  if (!pts || pts.length < 2) return;
  g.save();
  g.lineCap = 'round'; g.lineJoin = 'round';
  traceAll(g, [pts], toX, toY); g.strokeStyle = 'rgba(0,0,0,.7)'; g.lineWidth = 5.4; g.stroke();
  g.setLineDash([7, 5]); g.lineDashOffset = -t * 16;
  traceAll(g, [pts], toX, toY); g.strokeStyle = ok ? '#ffc04a' : '#ff3a5a'; g.lineWidth = 2.6; g.stroke();
  g.restore();
}

// ------------------------------------------------------------------------------------------------ you, marks, life
// you: an arrow the way you face, and the cone of what you see
export function drawPlayer(g, x, y, yaw, fov = Math.PI / 2) {
  g.save();
  g.translate(x, y);
  g.rotate(-yaw);
  const cone = g.createRadialGradient(0, 0, 2, 0, 0, 52);
  cone.addColorStop(0, 'rgba(1,254,189,.42)'); cone.addColorStop(1, 'rgba(1,254,189,0)');
  g.fillStyle = cone; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 52, -Math.PI / 2 - fov / 2, -Math.PI / 2 + fov / 2); g.closePath(); g.fill();
  disc(g, 0, 0, 13, 'rgba(255,60,90,.22)');
  poly(g, [[0, -11.5], [7.6, 8], [0, 3.6], [-7.6, 8]], INK, INK, 3.4);
  const body = g.createLinearGradient(0, -11, 0, 8);
  body.addColorStop(0, '#ff8a9c'); body.addColorStop(1, '#e2143a');
  poly(g, [[0, -11.5], [7.6, 8], [0, 3.6], [-7.6, 8]], body);
  poly(g, [[0, -11.5], [0, 3.6], [-7.6, 8]], 'rgba(90,0,22,.42)');
  g.strokeStyle = '#ffd9d0'; g.lineWidth = 1.1; g.lineJoin = 'miter'; g.beginPath(); g.moveTo(0, -11.5); g.lineTo(7.6, 8); g.lineTo(0, 3.6); g.lineTo(-7.6, 8); g.closePath(); g.stroke();
  g.restore();
}

// a pin: a house or a lot shown from its window ("Map")
export function drawPin(g, x, y) {
  g.save();
  g.translate(x, y);
  g.fillStyle = 'rgba(0,0,0,.4)'; g.beginPath(); g.ellipse(0, 0.6, 4, 1.6, 0, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-2.6, -4.6, -6.6, -8.4, -6.6, -12.6); g.arc(0, -12.6, 6.6, Math.PI, 0); g.bezierCurveTo(6.6, -8.4, 2.6, -4.6, 0, 0); g.closePath();
  const gr = g.createLinearGradient(-6, -19, 6, -4);
  gr.addColorStop(0, '#ff9a8a'); gr.addColorStop(0.55, '#e2333c'); gr.addColorStop(1, '#7a0f18');
  g.fillStyle = gr; g.fill(); g.strokeStyle = INK; g.lineWidth = 1.4; g.stroke();
  disc(g, 0, -12.6, 2.6, '#fff4e0');
  g.restore();
}

// your marker: a compass-star of amber on a pin, a ring breathing round the spot
export function drawMarkerPin(g, x, y, pulse = 0.5) {
  g.strokeStyle = `rgba(255,140,58,${0.35 + 0.35 * (1 - pulse)})`; g.lineWidth = 2;
  g.beginPath(); g.arc(x, y, 6 + pulse * 9, 0, Math.PI * 2); g.stroke();
  g.fillStyle = 'rgba(0,0,0,0.45)'; g.beginPath(); g.ellipse(x, y + 1, 4, 2, 0, 0, Math.PI * 2); g.fill();
  line(g, [[x, y], [x, y - 9]], INK, 3);
  line(g, [[x, y], [x, y - 9]], AMBER, 1.4);
  drawStar(g, x, y - 13, 10 + pulse * 0.9);
}

// people and animals near you
export function drawDot(g, kind, x, y) {
  if (kind === 'hostile') { poly(g, [[x, y - 4.4], [x + 4.4, y], [x, y + 4.4], [x - 4.4, y]], '#ff3a5a', INK, 1.3); return; }
  if (kind === 'animal') { g.fillStyle = '#e8a13c'; g.strokeStyle = INK; g.lineWidth = 1.2; g.beginPath(); g.arc(x, y, 2.8, 0, Math.PI * 2); g.fill(); g.stroke(); return; }
  const col = kind === 'party' ? '#7dd6f3' : '#01febd';
  g.fillStyle = col; g.strokeStyle = INK; g.lineWidth = 1.3;
  g.beginPath(); g.arc(x, y, kind === 'party' ? 3.6 : 3.1, 0, Math.PI * 2); g.fill(); g.stroke();
  if (kind === 'party') { g.strokeStyle = 'rgba(125,214,243,.65)'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, 6, 0, Math.PI * 2); g.stroke(); }
}

// a party of explorers away from home: a compass diamond for an expedition, a square for a work party, a ring for an
// outing; coloured by what they are doing (a little fire while they camp); opts: hot, pulse, dir (the way they go)
export function drawExplorer(g, kind, state, x, y, opts = {}) {
  const col = EXP_COL[state] || AMBER;
  const pulse = opts.pulse ?? 0.5;
  const moving = state === 'travelling' || state === 'returning';
  g.fillStyle = col; g.globalAlpha = (moving ? 0.16 + 0.14 * pulse : 0.14) + (opts.hot ? 0.15 : 0);
  g.beginPath(); g.arc(x, y, 11 + (moving ? pulse * 2 : 0), 0, Math.PI * 2); g.fill();
  g.globalAlpha = 1;
  if (opts.dir && moving) {
    const ax = x + opts.dir[0] * 15, ay = y + opts.dir[1] * 15;
    line(g, [[x + opts.dir[0] * 8, y + opts.dir[1] * 8], [ax, ay]], col, 2);
    const a = Math.atan2(opts.dir[1], opts.dir[0]);
    poly(g, [[ax + Math.cos(a) * 4, ay + Math.sin(a) * 4], [ax + Math.cos(a + 2.4) * 4, ay + Math.sin(a + 2.4) * 4], [ax + Math.cos(a - 2.4) * 4, ay + Math.sin(a - 2.4) * 4]], col);
  }
  g.fillStyle = '#04120f'; g.strokeStyle = col; g.lineWidth = opts.hot ? 2.4 : 1.8;
  g.beginPath();
  if (kind === 'work') g.rect(x - 6, y - 6, 12, 12);
  else if (kind === 'outing') g.arc(x, y, 6.5, 0, Math.PI * 2);
  else { g.moveTo(x, y - 8); g.lineTo(x + 7, y); g.lineTo(x, y + 8); g.lineTo(x - 7, y); g.closePath(); }
  g.fill(); g.stroke();
  if (state === 'camping') {
    poly(g, [[x, y - 4.5 - pulse], [x + 3, y + 3], [x - 3, y + 3]], '#ff8c3a');
    poly(g, [[x, y - 1.5 - pulse * 0.6], [x + 1.6, y + 3], [x - 1.6, y + 3]], '#ffe08a');
  } else disc(g, x, y, 2.2, col);
}

// ------------------------------------------------------------------------------------------------ the Hollow
// An alien hive (docs/hollow.md): always on your map, drawn on the live layer (it breathes slowly - callers pass pulse
// from a period of seconds, and no light swings more than about a fifth either way: never a strobe); a harrow-ship
// moving over the land like a party of explorers.
export const HIVE_R = 10.5;
const HGREEN = '#5dff8a';
const hex = (r) => Array.from({ length: 6 }, (_, i) => { const a = Math.PI / 6 + i * Math.PI / 3; return [Math.cos(a) * r, Math.sin(a) * r]; });
// a hive: a ribbed black carapace hexagon round a slit-pupilled eye of green light, a green glow breathing round it;
// opts: k (size), pulse 0..1, sel (lit rim), visited (a dashed green ring: you have been inside), dead (its light gone out)
export function drawHive(g, x, y, opts = {}) {
  const R = HIVE_R * (opts.k || 1), p = opts.pulse ?? 0.5, dead = !!opts.dead;
  g.save();
  g.translate(x, y);
  if (!dead) {
    const glow = g.createRadialGradient(0, 0, R * 0.3, 0, 0, R + 9 + p * 4);
    glow.addColorStop(0, `rgba(93,255,138,${(0.28 + p * 0.16).toFixed(3)})`); glow.addColorStop(1, 'rgba(93,255,138,0)');
    disc(g, 0, 0, R + 9 + p * 4, glow);
  }
  g.save(); g.translate(0.8, 1.5); poly(g, hex(R + 2), 'rgba(0,0,0,.5)'); g.restore();
  poly(g, hex(R + 1.6), INK);
  poly(g, hex(R + 0.6), opts.sel ? '#d9ffe4' : dead ? '#4a4f4c' : '#2f4a3a');
  const face = g.createRadialGradient(-R * 0.3, -R * 0.4, R * 0.1, 0, 0, R);
  face.addColorStop(0, '#1d2b24'); face.addColorStop(1, '#0a0f0c');
  poly(g, hex(R - 1.2), face);
  g.strokeStyle = dead ? 'rgba(150,160,155,.35)' : `rgba(93,255,138,${(0.4 + p * 0.2).toFixed(3)})`; g.lineWidth = 0.9;            // the ribs
  for (const s of [-1, 1]) { g.beginPath(); g.ellipse(0, s * R * 0.55, R * 0.6, R * 0.18, 0, 0, Math.PI * 2); g.stroke(); }
  g.beginPath(); g.moveTo(-R * 0.72, 0); g.quadraticCurveTo(0, -R * 0.62, R * 0.72, 0); g.quadraticCurveTo(0, R * 0.62, -R * 0.72, 0); g.closePath();
  g.fillStyle = dead ? '#6d746f' : HGREEN; g.fill(); g.strokeStyle = INK; g.lineWidth = 1.1; g.stroke();                       // the eye
  g.fillStyle = INK; g.beginPath(); g.ellipse(0, 0, R * 0.12, R * 0.34, 0, 0, Math.PI * 2); g.fill();                         // its slit
  if (!dead) disc(g, R * 0.16, -R * 0.14, R * 0.07, 'rgba(255,255,255,.8)');
  if (opts.visited) { g.setLineDash([2.5, 2]); g.strokeStyle = dead ? '#9aa39d' : HGREEN; g.lineWidth = 1.3; g.beginPath(); g.arc(0, 0, R + 4.4, 0, Math.PI * 2); g.stroke(); g.setLineDash([]); }
  g.restore();
}
// a harrow-ship: a dark ribbed saucer under a green dome, its ring of lights going round (each fading in and out as it
// passes behind), its shadow on the land falling further off the higher it flies, its beam when it is down;
// opts: k (size), pulse 0..1, t (seconds), beam, alt 0..1, hot (hovered), dir [dx, dz] (a faint wake behind it)
export function drawUfo(g, x, y, opts = {}) {
  const p = opts.pulse ?? 0.5, t = opts.t || 0, alt = clamp01(opts.alt ?? 1);
  g.save();
  g.translate(x, y); g.scale(opts.k || 1, opts.k || 1);
  if (opts.dir && (opts.dir[0] || opts.dir[1])) {
    const l = Math.hypot(opts.dir[0], opts.dir[1]) || 1, dx = -opts.dir[0] / l, dy = -opts.dir[1] / l;
    const wake = g.createLinearGradient(0, 0, dx * 22, dy * 22);
    wake.addColorStop(0, 'rgba(93,255,138,.32)'); wake.addColorStop(1, 'rgba(93,255,138,0)');
    g.strokeStyle = wake; g.lineWidth = 4; g.lineCap = 'round'; g.beginPath(); g.moveTo(dx * 6, dy * 6); g.lineTo(dx * 22, dy * 22); g.stroke();
  }
  g.fillStyle = `rgba(0,0,0,${(0.25 + 0.2 * (1 - alt)).toFixed(3)})`; g.beginPath(); g.ellipse(2 + alt * 4, 4 + alt * 6, 8, 3, 0, 0, Math.PI * 2); g.fill();
  const halo = g.createRadialGradient(0, 0, 3, 0, 0, 14);                      // (a dark ship on dark land: a faint glow round it)
  halo.addColorStop(0, `rgba(93,255,138,${(0.2 + 0.05 * p).toFixed(3)})`); halo.addColorStop(1, 'rgba(93,255,138,0)');
  disc(g, 0, 0, 14, halo);
  if (opts.beam) {                                                              // the beam: a cone of green light, its pool on the ground
    const b = g.createLinearGradient(0, 1, 0, 17);
    b.addColorStop(0, `rgba(160,255,190,${(0.72 + 0.12 * p).toFixed(3)})`); b.addColorStop(1, 'rgba(120,255,160,0.08)');
    poly(g, [[-3.2, 1.5], [3.2, 1.5], [8.4, 16.5], [-8.4, 16.5]], b);
    g.fillStyle = `rgba(150,255,185,${(0.4 + 0.08 * p).toFixed(3)})`; g.beginPath(); g.ellipse(0, 16.5, 8.4, 2.6, 0, 0, Math.PI * 2); g.fill();
    g.strokeStyle = 'rgba(220,255,232,.55)'; g.lineWidth = 0.8; g.beginPath(); g.moveTo(0, 2); g.lineTo(0, 15.5); g.stroke();
  }
  const hull = g.createLinearGradient(0, -3.6, 0, 3.6);
  hull.addColorStop(0, '#93ad9f'); hull.addColorStop(0.42, '#2c3b33'); hull.addColorStop(1, '#070b09');
  g.beginPath(); g.ellipse(0, 0, 10, 3.6, 0, 0, Math.PI * 2); g.fillStyle = hull; g.fill(); g.strokeStyle = INK; g.lineWidth = opts.hot ? 2 : 1.3; g.stroke();
  g.strokeStyle = 'rgba(160,190,175,.35)'; g.lineWidth = 0.7;                                                                   // its ribs
  for (const rx of [4.2, 7.2]) { g.beginPath(); g.ellipse(0, 0.2, rx, rx * 0.34, 0, 0, Math.PI); g.stroke(); }
  g.beginPath(); g.ellipse(0, -1.6, 4.6, 3.4, 0, Math.PI, 0); g.closePath();
  g.fillStyle = 'rgba(120,255,165,.62)'; g.fill(); g.strokeStyle = INK; g.lineWidth = 1; g.stroke();
  disc(g, -1.4, -3, 0.9, 'rgba(255,255,255,.55)');
  for (let i = 0; i < 6; i++) {
    const a = t * 1.6 + (i * Math.PI) / 3, front = Math.sin(a);
    if (front < -0.35) continue;
    disc(g, Math.cos(a) * 7.6, front * 2.3 + 0.7, 1.05, `rgba(150,255,185,${((0.5 + 0.25 * p) * clamp01((front + 0.35) / 0.6)).toFixed(3)})`);
  }
  if (opts.hot) { g.strokeStyle = 'rgba(217,255,228,.9)'; g.lineWidth = 1.2; g.beginPath(); g.ellipse(0, 0, 12.5, 5.6, 0, 0, Math.PI * 2); g.stroke(); }
  g.restore();
}
function clamp01(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
// the map key's preview for hives (and harrow-ships): drawHalo's breathing ring in lumen green
export function drawHiveHalo(g, x, y, r, pulse) {
  g.save();
  const R = r + 4 + pulse * 3;
  const grad = g.createRadialGradient(x, y, r * 0.4, x, y, R + 8);
  grad.addColorStop(0, 'rgba(93,255,138,0)');
  grad.addColorStop(0.55, 'rgba(93,255,138,' + (0.22 + pulse * 0.12).toFixed(3) + ')');
  grad.addColorStop(1, 'rgba(60,210,110,0)');
  g.fillStyle = grad; g.beginPath(); g.arc(x, y, R + 8, 0, Math.PI * 2); g.fill();
  g.strokeStyle = 'rgba(6,12,8,.8)'; g.lineWidth = 3.4; g.beginPath(); g.arc(x, y, R, 0, Math.PI * 2); g.stroke();
  g.strokeStyle = 'rgba(190,255,210,' + (0.7 + pulse * 0.25).toFixed(3) + ')'; g.lineWidth = 1.8; g.beginPath(); g.arc(x, y, R, 0, Math.PI * 2); g.stroke();
  g.restore();
}

// ------------------------------------------------------------------------------------------------ the frame
// a name on the map, with a dark halo so it reads on any land
export const mapFont = (px, wide) => `${px}px ${wide ? WIDE : FONT}`;
export function drawLabel(g, text, x, y, opts = {}) {
  g.save();
  g.font = opts.font || mapFont(12);
  g.textAlign = opts.align || 'center';
  g.lineJoin = 'round';
  g.lineWidth = opts.halo || 3.4;
  g.strokeStyle = 'rgba(0,10,8,.9)';
  g.strokeText(text, x, y);
  g.fillStyle = opts.color || '#8df5e2';
  g.fillText(text, x, y);
  g.restore();
}

// ... or on a plate of ice blue, dark letters on it, as the rooms of a deck are named: its lower edge at y, centred on x.
// tone: 'ice' (the usual), 'amber' (where you have been), 'dark' (a plate gone out), 'violet', 'green', 'red'
const TONES = { ice: ['#6fe6da', '#238984', '#c9fff7', '#001c18'], amber: ['#ffe0a0', '#d8892a', '#fff6dc', '#2a1300'], dark: ['#4a4c55', '#2b2d33', '#8c90a1', '#d3dbe2'],
  violet: ['#d9c0ff', '#7a4fc0', '#f1e6ff', '#170a2e'], green: ['#b4ffcc', '#2f9a5a', '#e4ffec', '#03200f'], red: ['#ffb3c0', '#c01c40', '#ffe3e8', '#22000a'] };
export function drawPlate(g, text, x, y, opts = {}) {
  const [hi, lo, rim, ink] = TONES[opts.tone] || TONES.ice, px = opts.size || 11, t = String(text).toUpperCase();
  g.save();
  g.font = mapFont(px);
  const w = Math.ceil(((g.measureText(t) || {}).width || t.length * px * 0.6)) + 11, h = px + 6, x0 = Math.round(x - w / 2), y0 = Math.round(y - h);
  g.fillStyle = 'rgba(0,10,8,.9)'; g.fillRect(x0 - 1.5, y0 - 1.5, w + 3, h + 3);
  const f = g.createLinearGradient(0, y0, 0, y0 + h);
  f.addColorStop(0, hi); f.addColorStop(1, lo);
  g.fillStyle = f; g.fillRect(x0, y0, w, h);
  g.fillStyle = rim; g.fillRect(x0, y0, w, 1); g.fillRect(x0, y0, 1, h);
  g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(t, x0 + w / 2, y0 + h / 2 + 0.6);
  g.lineWidth = 0.35; g.strokeStyle = ink; g.lineJoin = 'round'; g.strokeText(t, x0 + w / 2, y0 + h / 2 + 0.6);
  g.restore();
  return w;
}

// a compass rose: north is up on the map
export function drawCompassRose(g, x, y, R) {
  g.save();
  g.translate(x, y);
  poly(g, OCT(R + 5), 'rgba(0,16,14,.82)', '#35bdb2', 1.2);
  g.strokeStyle = 'rgba(53,189,178,.5)'; g.lineWidth = 1; g.beginPath(); g.arc(0, 0, R * 0.62, 0, Math.PI * 2); g.stroke();
  for (let k = 0; k < 8; k++) {
    const a = k * Math.PI / 4 - Math.PI / 2, long = k % 2 === 0, r = long ? R : R * 0.55, w = long ? R * 0.2 : R * 0.13;
    const tip = [Math.cos(a) * r, Math.sin(a) * r], l = [Math.cos(a - Math.PI / 2) * w, Math.sin(a - Math.PI / 2) * w];
    poly(g, [[0, 0], [l[0], l[1]], tip], long ? '#d3dbe2' : '#5fd6c8');
    poly(g, [[0, 0], [-l[0], -l[1]], tip], long ? '#6b6e7d' : '#1c716c');
  }
  poly(g, [[0, -R], [R * 0.2, 0], [0, 0]], '#ff5a72');
  poly(g, [[0, -R], [-R * 0.2, 0], [0, 0]], '#c01c40');
  disc(g, 0, 0, R * 0.14, INK);
  drawLabel(g, 'N', 0, -R - 8, { font: mapFont(11, true), color: '#7ff3e4', halo: 3 });
  g.restore();
}

// a faint grid, a line every so many blocks (so lines are 110-260 px apart)
export function drawGrid(g, w, hh, cx, cz, scale, size) {
  let step = 64;
  while (step * scale < 110 && step < 16384) step *= 2;
  g.save();
  g.strokeStyle = 'rgba(80,230,210,.07)'; g.lineWidth = 1;
  g.beginPath();
  const x0 = Math.max(0, Math.floor((cx - w / 2 / scale) / step) * step), x1 = Math.min(size, cx + w / 2 / scale);
  const z0 = Math.max(0, Math.floor((cz - hh / 2 / scale) / step) * step), z1 = Math.min(size, cz + hh / 2 / scale);
  for (let x = x0; x <= x1; x += step) { const sx = Math.round(w / 2 + (x - cx) * scale) + 0.5; g.moveTo(sx, 0); g.lineTo(sx, hh); }
  for (let z = z0; z <= z1; z += step) { const sy = Math.round(hh / 2 + (z - cz) * scale) + 0.5; g.moveTo(0, sy); g.lineTo(w, sy); }
  g.stroke();
  g.restore();
}

export function fmtDist(m) { return m >= 1000 ? (m / 1000) + ' km' : m + ' m'; }

// a scale: alternating segments of a round length, about 90-200 px on screen, centred on cx
export function drawScaleBar(g, cx, y, scale) {
  const nice = [5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000, 20000, 50000];
  let m = nice[0];
  for (const v of nice) { m = v; if (v * scale >= 90) break; }
  const px = m * scale, x0 = cx - px / 2, segs = 4;
  g.save();
  g.save();
  g.font = mapFont(11);
  const tail = g.measureText(fmtDist(m)).width / 2 + 10;
  g.restore();
  g.fillStyle = 'rgba(0,16,14,.82)';
  g.fillRect(x0 - 14, y - 20, px + 14 + tail, 32);
  g.strokeStyle = 'rgba(53,189,178,.7)'; g.lineWidth = 1; g.strokeRect(Math.round(x0 - 14) + 0.5, Math.round(y - 20) + 0.5, Math.round(px + 14 + tail), 32);
  for (let k = 0; k < segs; k++) {
    g.fillStyle = k % 2 ? '#04302a' : '#7ff3e4';
    g.fillRect(x0 + k * px / segs, y, px / segs, 4);
  }
  g.strokeStyle = '#7ff3e4'; g.lineWidth = 1; g.strokeRect(x0 + 0.5, y + 0.5, px - 1, 3);
  drawLabel(g, '0', x0, y - 5, { font: mapFont(11), color: '#5fd6c8', halo: 2.6 });
  drawLabel(g, fmtDist(m), x0 + px, y - 5, { font: mapFont(11), color: '#c9fff7', halo: 2.6 });
  drawLabel(g, fmtDist(m / 2), x0 + px / 2, y - 5, { font: mapFont(11), color: '#5fd6c8', halo: 2.6 });
  g.restore();
  return m;
}

// ------------------------------------------------------------------------------------------------ the key's pictures
// a key entry's picture: drawn into a small canvas (css w x hh) at the screen's pixel ratio
export function keyCanvas(w, hh, draw) {
  const c = document.createElement('canvas');
  const pr = Math.min(3, (typeof window !== 'undefined' && window.devicePixelRatio) || 1);
  c.width = Math.round(w * pr); c.height = Math.round(hh * pr);
  c.style.width = w + 'px'; c.style.height = hh + 'px';
  const g = c.getContext('2d');
  g.scale(pr, pr);
  try { draw(g, w, hh); } catch (e) { /* a picture that can't be drawn leaves the box empty */ }
  return c;
}
// a short stretch of road, river or route for the key: a gentle S from left to right
export function keySegment(w, hh) {
  const pts = [];
  for (let k = 0; k <= 12; k++) { const t = k / 12; pts.push([3 + t * (w - 6), hh / 2 + Math.sin(t * Math.PI * 2) * hh * 0.18]); }
  return pts;
}

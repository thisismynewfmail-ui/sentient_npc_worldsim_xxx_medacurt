// kind_mindseye.js - the Mind's-Eye Lathe: one spine. It roots in the floor behind a leaning slab of pale clouded resin, climbs
// behind it, bows over its head and closes on its rim with three fingers; four pairs of ribs come round from it and hold the
// slab's sides. Below, the same spine runs forward along the floor, passes under her seat and rises behind her back: its ribs
// are the slats she leans on, two more bring the rests to her forearms, and it forks beside her head into the horns whose
// whiskers lie at her temples.
//
// WHAT EACH PART SHOWS: the lines cut into the slab - st.des (the drawing's progress) of st.kind (the machine it is a plan of);
// they stay in the stone when the light goes out of them; the light in lines, stone and seams - is the slab fed (st.on and the
// deck's power), dimmed in a rest (st.rest); the two long filaments from the horns to the slab - where the line is being drawn
// now, astray on a line drawn false (hold.fl); the whiskers at her temples - down on her skin, in a rest too, until a hand
// lifts them (hold.wh 0); the three finds set in the slab, a glyph beside each - the lock's order (st.clue.frags), the glyphs
// those of the panel's three keys; the shelf - st.tools; the tray at the slab's foot - st.tray, the finished slate that waits there.
import * as THREE from 'three';
import { c01, rawCol, setHex, seeded, hashKey, mergeX, withAttr, sweep, pathArc, sac, vertebralArch, ribBand, longBone, boneKnot, rootFlare,
  tendonWrap, carapace } from './biomech.js';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { glyphWord } from './panel_math.js';
import { REST, FOOT, RECLINE } from './pose_mindseye.js';

// ---- the plan of the body, in metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const SLAB = [0, 1.36, -1.45], TILT = -0.14, SW = 0.7, SH = 1.1;             // the pane's middle, its lean, its half sizes
const STEM = [[0, -0.02, -1.76], [0, 0.42, -1.92], [0, 1.1, -1.98], [0, 1.9, -1.99], [0, 2.44, -1.93], [0, 2.7, -1.76]];
const KEEL = [[0, 0.16, -1.8], [0, 0.09, -1.3], [0, 0.075, -0.7], [0, 0.05, -0.1], [0, 0.02, 0.12], [0, 0.03, 0.28], [0, 0.13, 0.48], [0, 0.34, 0.62]];
const BACK = [[0, 0.34, 0.62], [0, 0.62, 0.74], [0, 0.92, 0.9], [0, 1.18, 1.1], [0, 1.38, 1.22]];      // (the same spine, behind her)
const SEAT = [0, 0.55, 0.1];                                                    // her place: pose_mindseye.js reckons from it
const RESTX = REST.x, RESTY = SEAT[1] + REST.y - 0.1;                           // the rests' tops, a forearm's half depth under her elbows
const HORN = [0.37, 1.52, 0.3];                                               // a horn's tip, where its whiskers root (x mirrored)
const SHELF = [0.95, 1.0, -0.5], BAY = 0.28;                                   // (its near end is kept free, BAY from its middle: where a hand or the rail's arm lays the next tool)
const FAN = 5, PENS = 2, SHELF_N = 4;
const FRAG_AT = [[-0.45, 0.78], [0.49, 0.44], [-0.5, -0.92]];                  // the three finds in the slab (slab frame)
export const HUE = '#cfe4d8', SLATE = '#e0f0ff';                                 // the Looks this machine is born with (dev_mindseye.py's own)
const inSlab = (u, v, d = 0) => {                                             // a point of the pane, in the device's frame
  const c = Math.cos(TILT), s = Math.sin(TILT);
  return [SLAB[0] + u, SLAB[1] + v * c - d * s, SLAB[2] + v * s + d * c];
};
// the pane's outline: grown, not cut - a tall leaf with an uneven edge. a: 0 at its right, turning up
const edge = (a) => {
  const c = Math.cos(a), s = Math.sin(a), k = 1 + 0.018 * Math.sin(a * 5 + 0.7) + 0.012 * Math.sin(a * 9 + 2);
  const e = 0.42, x = Math.sign(c) * Math.pow(Math.abs(c), e), y = Math.sign(s) * Math.pow(Math.abs(s), e);
  return [SW * x * k * (1 - 0.1 * y), SH * y * k];
};

// ---------------------------------------------------------------------------------------- the drawing: a plan in strokes
// A plan of the machine st.kind names, as fine lines cut into the slab: every machine of the Hollow its own figure (its shape as
// it is known at thirty metres), its numbers seeded by its name, with the ground line, the measures and the small marks of a
// working drawing. In the slab's frame, metres, y from the ground line up; drawn from the bottom (her side) up.
// d: line(pts, w), both (and mirrored), curve, curve2, arc(cx, cy, rx, ry, a0, a1, w, n), ring, spine(y0, y1, x, n), k() 0.9..1.1
const B = 0.013, H = 0.008, T = 0.005;                                         // (the outline, bold enough to read across the hall; a part; a hair line)
const fork = (d, y, s = 1) => { d.both([[0.02, y], [0.07, y + 0.1 * s], [0.17, y + 0.15 * s], [0.13, y + 0.27 * s]], H); d.line([[0, y], [0, y + 0.18 * s]], H); };   // (a crown of open claws)
const seatSide = (d, x = 0) => { d.line([[x - 0.02, 0], [x, 0.34], [x - 0.22, 0.38], [x - 0.26, 0.04]], B); d.curve([[x, 0.34], [x + 0.1, 0.6], [x + 0.2, 0.92]], B); for (let i = 0; i < 5; i++) d.line([[x + 0.03 + i * 0.035, 0.42 + i * 0.095], [x + 0.1 + i * 0.034, 0.4 + i * 0.095]], T); };
const trough = (d, y, w, n = 7) => { d.curve2([[w, y + 0.1], [w * 0.9, y - 0.02], [w * 0.5, y - 0.08], [0, y - 0.09]], B, 8); for (let i = 0; i < n; i++) { const x = -w * 0.8 + 1.6 * w * i / (n - 1); d.line([[x, y + 0.08], [x * 0.9, y - 0.06]], T); } };
const wheel = (d, cx, cy, r, n) => { d.arc(cx, cy, r, r, 0, TAU, B, 36); d.arc(cx, cy, r * 0.84, r * 0.84, 0, TAU, T, 30); d.arc(cx, cy, r * 0.18, r * 0.18, 0, TAU, H, 12); for (let i = 0; i < n; i++) { const a = i / n * TAU; d.curve([[cx + Math.cos(a) * r * 0.18, cy + Math.sin(a) * r * 0.18], [cx + Math.cos(a + 0.2) * r * 0.5, cy + Math.sin(a + 0.2) * r * 0.5], [cx + Math.cos(a) * r * 0.84, cy + Math.sin(a) * r * 0.84]], H, 5); } };
const cage = (d, w, y, h, n) => { d.spine(y, y + h, 0, 9); for (let i = 0; i < n; i++) { const f = Math.sin((i + 1) / (n + 1) * Math.PI), v = y + 0.06 + i * (h - 0.1) / n; d.curve2([[0.04, v + 0.08], [w * (0.6 + 0.3 * f), v + 0.1], [w * (0.72 + 0.28 * f), v - 0.02], [w * 0.5, v - 0.08]], H, 8); } };
const roots = (d, w = 0.3) => { for (const x of [0.12, 0.6, 1]) d.curve2([[0.05, 0.22], [w * x * 0.6, 0.1], [w * x, 0]], H, 6); };
const sheath = (d, w, y, h) => { d.both([[0.1, 0], [0.12, y]], B); d.curve2([[0.12, y], [w, y + h * 0.3], [w * 0.92, y + h * 0.8], [w * 0.7, y + h]], B, 10); for (let i = 1; i < 6; i++) d.curve([[-w * 0.9, y + h * i / 6], [0, y + h * i / 6 - 0.05], [w * 0.9, y + h * i / 6]], T, 6); };   // (open at its top)
const FIGURE = {
  berth: (d) => { for (let i = 0; i < 4; i++) trough(d, 0.24 + i * 0.32, 0.42 - 0.03 * (i % 2)); d.both([[0.46, 0], [0.46, 1.4]], B); fork(d, 1.36, 0.6); },
  frame: (d) => { cage(d, 0.42, 0.1, 1.2, 7); d.both([[0.1, 0], [0.05, 0.12]], B); fork(d, 1.28, 0.8); },
  cocoon: (d) => { sheath(d, 0.3, 0.2, 1.0); roots(d); for (let i = 0; i < 4; i++) d.curve2([[0.22, 1.2], [0.3 + i * 0.05, 1.34], [0.36 + i * 0.04, 1.48 - i * 0.06]], T, 6); },
  loom: (d) => { d.both([[0.24, 0], [0.2, 0.42]], B); d.line([[-0.27, 0.42], [0.27, 0.42]], B); d.both([[0.27, 0.42], [0.36, 0.8], [0.32, 1.16], [0.12, 1.3], [0, 1.3]], B); for (let i = 0; i < 5; i++) d.both([[0.31 + 0.012 * i, 0.56 + i * 0.13], [0.42, 0.62 + i * 0.13]], H); d.both([[0.12, 1.3], [0.16, 1.46], [0.08, 1.52]], H); for (let i = -4; i <= 4; i++) d.line([[i * 0.052, 0.46], [i * 0.05, 1.28 - 0.008 * i * i]], T); d.spine(0.46, 1.3, 0, 9); },
  memory: (d) => { seatSide(d, 0.06); d.curve([[0.28, 0.9], [0.34, 1.24], [0.1, 1.44], [-0.04, 1.3]], H); for (let i = 0; i < 3; i++) d.arc(-0.02, 1.14, 0.28 - i * 0.07, 0.09 - i * 0.022, 0.5, TAU - 0.5, i ? T : B, 22); for (let i = 0; i < 9; i++) d.line([[-0.24 + i * 0.055, 1.08], [-0.24 + i * 0.055, 0.98]], T); },
  cradle: (d) => { d.curve([[0.05, 1.5], [0.1, 1.34], [0, 1.24]], B, 8); d.curve([[0, 1.24], [-0.34, 1.0], [-0.36, 0.6], [-0.1, 0.36], [0.24, 0.44]], B, 16); for (let i = 0; i < 6; i++) d.curve([[-0.3 + i * 0.05, 0.98 - i * 0.1], [-0.04 + i * 0.03, 0.9 - i * 0.09], [0.24, 0.94 - i * 0.08]], H, 7); roots(d, 0.4); },
  organ: (d) => { for (let i = 0; i < 6; i++) { const x = 0.09 + i * 0.075, h = 0.6 + 0.8 * Math.abs(Math.cos(i * 0.5)); d.both([[x - 0.026, 0.12], [x - 0.026, h], [x, h - 0.05], [x + 0.026, h], [x + 0.026, 0.12]], H); d.both([[x - 0.02, 0.24], [x + 0.02, 0.28]], T); } d.line([[-0.52, 0.12], [0.52, 0.12]], B); d.spine(0.12, 1.3, 0, 12); },
  dynamo: (d) => { wheel(d, 0, 0.62, 0.42, 10); d.both([[0.36, 0], [0.05, 0.58]], B); fork(d, 1.08); },
  maw: (d) => { d.curve2([[0.05, 0.1], [0.4, 0.2], [0.46, 0.56], [0.3, 0.68]], B, 14); d.curve2([[0.04, 1.3], [0.38, 1.2], [0.44, 0.92], [0.32, 0.8]], B, 14); for (let i = 0; i < 6; i++) { const x = 0.03 + i * 0.048; d.both([[x, 0.4 + i * 0.05], [x + 0.022, 0.52 + i * 0.04], [x + 0.044, 0.4 + i * 0.05]], H); d.both([[x, 1.08 - i * 0.05], [x + 0.022, 0.96 - i * 0.04], [x + 0.044, 1.08 - i * 0.05]], H); } d.spine(1.3, 1.5, 0, 4); },
  echo: (d) => { d.curve2([[0.44, 0.42], [0.36, 0.56], [0.28, 0.92], [0.14, 1.16], [0.03, 1.2]], B, 14); d.line([[-0.44, 0.42], [0.44, 0.42]], H); for (let i = 1; i < 5; i++) d.curve([[-0.42 + i * 0.05, 0.42 + i * 0.13], [0, 0.38 + i * 0.13], [0.42 - i * 0.05, 0.42 + i * 0.13]], T, 7); d.both([[0.26, 0], [0.26, 0.12], [0, 0.12]], B); fork(d, 1.2); },
  vine: (d) => { d.curve([[0.02, 0], [-0.12, 0.4], [0.1, 0.8], [-0.04, 1.42]], B, 16); d.curve([[0.09, 0], [0, 0.4], [0.18, 0.8], [0.02, 1.42]], T, 16); for (let i = 0; i < 7; i++) { const s = i % 2 ? 1 : -1, y = 0.24 + i * 0.16, l = (0.46 - i * 0.03) * d.k(); d.curve([[0, y], [s * l * 0.6, y + 0.14], [s * l, y + 0.02], [s * (l - 0.06), y - 0.08]], H, 8); d.line([[s * l * 0.5, y + 0.12], [s * (l * 0.5 + 0.02), y + 0.19]], T); } roots(d); },
  skinvat: (d) => { d.both([[0.34, 0.12], [0.36, 1.06]], B); d.line([[-0.42, 0.12], [0.42, 0.12]], B); d.line([[-0.42, 1.06], [0.42, 1.06]], B); for (let i = 1; i < 6; i++) d.arc(0, 0.12 + i * 0.16, 0.34, 0.035, Math.PI, TAU, T, 10); d.line([[-0.2, 1.3], [0.2, 1.3], [0.14, 0.4], [0, 0.34], [-0.14, 0.4], [-0.2, 1.3]], H); d.both([[0.16, 1.3], [0.16, 1.46]], H); },
  rest: (d) => { d.both([[0.42, 0], [0.42, 0.9]], B); d.curve2([[0.42, 0.9], [0.28, 1.24], [0, 1.44]], B, 10); seatSide(d, 0.04); for (let i = 0; i < 4; i++) d.curve2([[0.4, 0.94 + i * 0.05], [0.24, 1.18 + i * 0.05], [0, 1.32 + i * 0.03]], T, 6); },
  nexus: (d) => { for (let i = 0; i < 3; i++) d.line([[-0.5 + i * 0.1, i * 0.08], [-0.5 + i * 0.1, 0.08 + i * 0.08], [0.5 - i * 0.1, 0.08 + i * 0.08], [0.5 - i * 0.1, i * 0.08]], H); d.arc(0, 0.92, 0.4, 0.13, 0, TAU, B, 30); d.arc(0, 0.92, 0.32, 0.09, 0, TAU, T, 26); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; d.line([[0.36 * Math.cos(a), 0.92 + 0.11 * Math.sin(a)], [0.36 * Math.cos(a), 0.99 + 0.11 * Math.sin(a)]], H); } d.spine(0.26, 1.4, 0, 10); },
  arbour: (d) => { d.curve2([[0.46, 0], [0.5, 0.7], [0.3, 1.2], [0, 1.42]], B, 14); trough(d, 0.36, 0.34, 6); d.both([[0.2, 0], [0.24, 0.3]], H); for (let i = -2; i <= 2; i++) d.line([[i * 0.1, 1.34 - 0.05 * i * i], [i * 0.13, 1.0], [i * 0.075, 0.74], [i * 0.08, 0.58]], H); },
  bellows: (d) => { d.line([[-0.5, 0.2], [0.5, 0.2]], B); for (let i = 0; i < 8; i++) { const x = -0.44 + i * 0.125, h = 0.34 + 0.2 * Math.sin((i + 0.5) / 8 * Math.PI); d.curve([[x - 0.06, 0.2], [x - 0.04, 0.2 + h], [x + 0.04, 0.2 + h], [x + 0.06, 0.2]], i % 2 ? H : B, 8); } d.both([[0.4, 0], [0.4, 0.2]], B); for (const x of [0.3, 0.42]) { d.line([[x, 0.62], [x, 0.94], [x - 0.04, 1.0], [x + 0.04, 1.0], [x, 0.94]], H); } d.spine(0.7, 1.3, -0.44, 6); },
  bloom: (d) => { roots(d, 0.52); trough(d, 0.34, 0.44); for (let i = 0; i < 5; i++) { const x = -0.36 + i * 0.18, y = 0.62 + 0.13 * ((i * 2) % 5); d.line([[x, 0.42], [x, y]], T); d.line([[x - 0.05, y + 0.14], [x - 0.06, y], [x + 0.06, y], [x + 0.05, y + 0.14]], H); for (const a of [-0.5, 0, 0.5]) d.line([[x, y + 0.02], [x + a * 0.09, y + 0.16], [x + a * 0.13, y + 0.2]], T); } },
  carillon: (d) => { d.arc(0, 1.3, 0.46, 0.08, 0, TAU, B, 26); for (let i = 0; i < 9; i++) { const x = -0.42 + i * 0.105, y = 1.27 - 0.35 - 0.085 * i; d.line([[x, 1.24], [x - 0.022, 1.2], [x - 0.022, y], [x + 0.022, y], [x + 0.022, 1.2], [x, 1.24]], H); } d.spine(0, 1.2, 0.5, 9); },
  carousel: (d) => { d.line([[-0.52, 0.1], [0.52, 0.1], [0.48, 0.2], [-0.48, 0.2], [-0.52, 0.1]], B); d.spine(0.2, 1.4, 0, 12); for (let i = 0; i < 3; i++) d.both([[0.03, 1.3 - i * 0.12], [0.18 + i * 0.12, 1.2 - i * 0.08], [0.14 + i * 0.13, 0.5], [0.18 + i * 0.13, 0.36]], H); for (let i = 0; i < 9; i++) d.line([[-0.4 + i * 0.1, 0.1], [-0.38 + i * 0.095, 0.2]], T); },
  censer: (d) => { for (const s of [-0.34, -0.13, 0.13, 0.34]) for (let i = 0; i < 5; i++) d.line([[s * (0.3 + 0.14 * i) - 0.012, 1.48 - i * 0.12], [s * (0.3 + 0.14 * i) + 0.012, 1.4 - i * 0.12]], H); d.both([[0, 0.94], [0.4, 0.86], [0.46, 0.62], [0.22, 0.2], [0, 0.12]], B); for (let i = 0; i < 6; i++) { const y = 0.78 - i * 0.1, w = 0.42 - 0.055 * i; d.line([[-w, y], [w, y]], H); d.line([[-w * 0.96, y - 0.035], [w * 0.96, y - 0.035]], T); } },
  consoler: (d) => { d.line([[-0.5, 0.3], [0.5, 0.3]], B); d.both([[0.44, 0], [0.42, 0.3]], B); d.line([[-0.02, 0.3], [-0.1, 0.82], [-0.02, 1.12], [0.12, 1.36], [0.24, 1.18], [0.42, 1.04], [0.47, 0.7], [0.44, 0.3]], B); d.curve([[0.04, 1.12], [0.1, 0.96], [0.24, 0.98]], H, 6); for (let i = 0; i < 5; i++) d.curve([[0.04 - i * 0.02, 0.96 - i * 0.13], [0.2, 0.84 - i * 0.12], [0.42, 0.96 - i * 0.13]], T, 7); d.curve([[0, 0.62], [-0.2, 0.52], [-0.34, 0.36]], B, 7); },
  drover: (d) => { d.line([[-0.1, 1.4], [0.1, 1.4], [0.06, 1.26], [-0.06, 1.26], [-0.1, 1.4]], B); for (let i = 0; i < 3; i++) d.both([[0.04, 1.3], [0.2 + i * 0.13, 1.14 - i * 0.04], [0.16 + i * 0.14, 0.6], [0.2 + i * 0.14, 0.24], [0.17 + i * 0.14, 0.2]], i === 1 ? H : B); d.spine(1.4, 1.54, 0, 3); },
  galley: (d) => { d.curve2([[0, 0.98], [0.3, 0.92], [0.5, 0.6]], B, 12); d.line([[-0.5, 0.6], [0.5, 0.6]], H); for (let i = 1; i < 8; i++) { const x = -0.5 + i * 0.125; d.line([[x * 0.95, 0.6], [x * 0.9, 0.95 - x * x * 1.1]], H); } for (let i = 0; i < 4; i++) d.both([[0.06 + i * 0.12, 0.6], [0.14 + i * 0.12, 0.3], [0.17 + i * 0.12, 0.12], [0.12 + i * 0.12, 0.14]], H); d.spine(0.98, 1.3, 0, 5); },
  galvanic: (d) => { for (let i = 0; i < 4; i++) { const x = -0.4 + i * 0.22; d.curve([[x - 0.1, 0.08], [x - 0.08, 0.34], [x, 0.44], [x + 0.08, 0.34], [x + 0.1, 0.08]], B, 9); d.line([[x, 0.42], [x, 0.1]], T); d.line([[x - 0.09, 0.2], [x + 0.09, 0.2]], T); } d.curve([[-0.46, 0.56], [-0.2, 0.5], [0.1, 0.58], [0.4, 0.5]], H, 14); for (let i = 0; i < 9; i++) d.line([[0.34, 0.08 + i * 0.12], [0.52, 0.08 + i * 0.12]], i % 2 ? H : B); d.line([[0.32, 1.1], [0.2, 1.02], [0.24, 0.94], [0.06, 0.86], [0.1, 0.76], [-0.1, 0.66]], T); },
  ganglion: (d) => { for (let i = 0; i < 12; i++) { const a = i / 12 * TAU + 0.2 * d.k(), r = 0.2 + 0.05 * (i % 3); d.curve([[Math.cos(a) * 0.52, 0.76 + Math.sin(a) * 0.64], [Math.cos(a + 0.2) * 0.34, 0.76 + Math.sin(a + 0.2) * 0.36], [Math.cos(a + 0.9) * r, 0.76 + Math.sin(a + 0.9) * r], [Math.cos(a + 2) * r * 0.6, 0.76 + Math.sin(a + 2) * r * 0.6]], i % 3 ? H : B, 10); } },
  ignition: (d) => { d.both([[0.26, 0], [0.17, 0.3], [0.12, 0.62], [0.2, 0.8], [0.15, 0.92]], B); for (let i = 0; i < 5; i++) d.line([[-0.2 + i * 0.022, 0.06 + i * 0.12], [0.18 - i * 0.018, 0.14 + i * 0.12]], H);
    d.both([[0, 0.76], [0.13, 0.86], [0.13, 1.02], [0, 1.12]], H); d.both([[0.13, 0.86], [0, 0.95], [0, 1.12]], T); d.both([[0.13, 1.02], [0, 0.95]], T);
    d.both([[0.3, 0], [0.42, 0.34], [0.55, 0.5], [0.47, 0.92], [0.4, 0.96], [0.12, 1.36], [0.17, 1.17]], B); d.both([[0.55, 0.5], [0.585, 0.68]], H); d.both([[0.47, 0.92], [0.55, 1.08]], H);
    d.both([[0.2, 0.3], [0.33, 0.52], [0.27, 0.72], [0.19, 0.8]], H); d.both([[0.33, 0.52], [0.4, 0.62]], T); for (let i = 0; i < 3; i++) d.both([[0.5 - i * 0.012, 0.6 + i * 0.1], [0.45 - i * 0.012, 0.58 + i * 0.1]], T); },     // (a twisted stem split at the top, a cut stone in it, the four horns jointed like legs and shut over it: no knob on a shaft, LESSONS 38a)
  inmost: (d) => { d.curve([[-0.3, 0.12], [-0.48, 0.5], [-0.42, 1.0], [-0.1, 1.24], [0.3, 1.16], [0.48, 0.74], [0.36, 0.2]], B, 22); for (let i = 0; i < 4; i++) { d.curve([[-0.44 + i * 0.1, 0.4 - i * 0.07], [0, 0.72 - i * 0.12], [0.44 - i * 0.03, 1.0 - i * 0.2]], H, 9); d.curve([[-0.42 + i * 0.05, 1.0 - i * 0.18], [0.02, 0.8 - i * 0.12], [0.46 - i * 0.05, 0.62 - i * 0.13]], T, 9); } d.both([[0.2, 1.2], [0.24, 1.46]], B); roots(d, 0.5); },
  lattice: (d) => { for (let i = 0; i < 3; i++) { const x = 0.16 + i * 0.15; d.both([[x, 0], [x + 0.04, 0.42], [x * 0.94, 0.9], [x * 0.42, 1.46], [x * 0.7, 0.96], [x - 0.07, 0.42]], i ? H : B); } d.arc(0, 0.72, 0.17, 0.17, 0, TAU, H, 20); for (let i = -2; i <= 2; i++) d.curve([[-0.16, 0.72 + i * 0.055], [0, 0.69 + i * 0.055], [0.16, 0.72 + i * 0.055]], T, 5); },
  lavage: (d) => { for (let i = 0; i < 5; i++) { const w = 0.5 - i * 0.075, h = 1.4 - i * 0.17, y = i * 0.045; d.both([[w, y], [w * 1.02, h * 0.5], [w * 0.8, h * 0.8], [w * 0.2, h * 0.9], [0, h]], i ? H : B); d.both([[w * 1.02, h * 0.5], [w * 1.1, h * 0.58]], T); } for (let i = 0; i < 6; i++) d.line([[-0.34 + i * 0.025, i * 0.034], [0.34 - i * 0.025, i * 0.034]], T); },
  lexicon: (d) => { d.both([[0.07, 1.52], [0.06, 0.2]], B); for (let i = 0; i < 9; i++) d.line([[-0.065, 1.42 - i * 0.13], [0.065, 1.42 - i * 0.13]], T); for (let i = 0; i < 5; i++) { const s = i % 2 ? 1 : -1, y = 0.24 + i * 0.22; d.curve([[s * 0.06, y], [s * 0.3, y + 0.03], [s * 0.42, y + 0.17]], B, 7); d.curve([[s * 0.06, y - 0.05], [s * 0.36, y - 0.04], [s * 0.54, y + 0.13]], H, 7); d.line([[s * 0.42, y + 0.17], [s * 0.54, y + 0.13]], H); } },
  lung: (d) => { d.spine(0, 1.5, 0, 14); d.curve2([[0.05, 1.24], [0.36, 1.3], [0.46, 0.9], [0.38, 0.44], [0.08, 0.36]], B, 14); for (let i = 0; i < 5; i++) d.curve2([[0.06, 1.12 - i * 0.05], [0.22, 1.0 - i * 0.1], [0.4 - i * 0.02, 1.06 - i * 0.14]], T, 7); for (let i = 0; i < 4; i++) d.both([[0.1 + i * 0.12, 0.3], [0.12 + i * 0.13, 1.36]], H); d.line([[-0.52, 0.3], [0.52, 0.3]], H); },
  mimic: (d) => { d.line([[-0.3, 0], [-0.36, 0.9], [-0.06, 1.52], [0.22, 0.96], [0.2, 0], [-0.3, 0]], B); d.line([[-0.24, 0.06], [-0.29, 0.88], [-0.06, 1.38], [0.16, 0.94], [0.14, 0.06]], T); for (let i = 0; i < 7; i++) d.curve([[-0.24 + i * 0.06, 1.0], [-0.22 + i * 0.055, 0.6], [-0.25 + i * 0.06, 0.2]], T, 5); d.line([[0.3, 0.1], [0.3, 0.8], [0.5, 0.8], [0.5, 0.1], [0.3, 0.1]], H); for (let i = 1; i < 6; i++) d.line([[0.3, 0.1 + i * 0.116], [0.5, 0.1 + i * 0.116]], T); },
  mindseye: (d) => { seatSide(d, 0.34); d.line([[-0.5, 0.1], [-0.4, 1.3], [-0.3, 1.29], [-0.4, 0.09], [-0.5, 0.1]], B); d.curve([[-0.46, 0], [-0.6, 0.6], [-0.52, 1.36], [-0.34, 1.42], [-0.3, 1.26]], H, 14); for (let i = 0; i < 5; i++) d.curve([[0.5, 0.98], [0.1, 1.06 - i * 0.06], [-0.34, 1.12 - i * 0.18]], T, 9); },
  mirrorhands: (d) => { d.line([[0.06, 0.34], [0.5, 0.34]], B); d.both([[0.46, 0], [0.44, 0.34]], H); for (const y of [0.72, 0.9]) { d.line([[0.24, y - 0.05], [-0.44, y - 0.09], [-0.5, y], [-0.44, y + 0.07], [0.24, y + 0.05], [0.24, y - 0.05]], B); for (let i = 0; i < 9; i++) d.line([[0.16 - i * 0.075, y + 0.045], [0.12 - i * 0.075, y - 0.06]], T); } wheel(d, -0.14, 1.3, 0.16, 6); d.both([[0.02, 1.14], [0.2, 0.98]], T); d.line([[-0.46, 0], [-0.4, 0.62]], B); },
  murmur: (d) => { d.curve([[0.24, 0], [0.3, 0.7], [0.24, 1.2], [-0.02, 1.42], [-0.24, 1.24], [-0.22, 1.02]], B, 20); d.curve([[0.36, 0], [0.42, 0.7], [0.36, 1.28], [0, 1.54], [-0.36, 1.3], [-0.38, 1.0]], B, 20); d.line([[-0.38, 1.0], [-0.22, 1.02]], H); for (let i = 0; i < 9; i++) d.line([[0.25 + 0.005 * i, 0.08 + i * 0.12], [0.38, 0.1 + i * 0.12]], H); seatSide(d, -0.2); },
  orchard: (d) => { d.spine(0, 1.1, 0, 8); d.curve2([[0.04, 1.1], [0.2, 1.42], [0.5, 1.2]], B, 9); for (let i = 0; i < 3; i++) d.curve2([[0.03, 1.02 + i * 0.03], [0.14 + i * 0.09, 1.26 - i * 0.01], [0.16 + i * 0.13, 1.12]], H, 6); for (let i = 0; i < 3; i++) { const x = 0.2 + i * 0.14, y = 0.98 - i * 0.07; for (const s of [-1, 1]) { d.line([[s * x, y + 0.16], [s * x, y + 0.06]], T); d.line([[s * x - 0.035, y + 0.05], [s * x - 0.045, y - 0.03], [s * x, y - 0.08], [s * x + 0.045, y - 0.03], [s * x + 0.035, y + 0.05], [s * x - 0.035, y + 0.05]], H); d.line([[s * x, y + 0.05], [s * x, y - 0.07]], T); } } for (const s of [0.24, 0.42]) d.both([[s - 0.08, 0.16], [s + 0.05, 0.14], [s + 0.12, 0.34]], H); roots(d, 0.24); },   // (its fruit: keeled and cornered)
  orrery: (d) => { for (let i = 0; i < 3; i++) { const r = 0.48 - i * 0.11, t = [0.35, -0.55, 0.9][i], p = []; for (let j = 0; j <= 32; j++) { const a = j / 32 * TAU, x = r * Math.cos(a), y = r * 0.42 * Math.sin(a); p.push([x * Math.cos(t) - y * Math.sin(t), 0.94 + x * Math.sin(t) + y * Math.cos(t)]); } d.line(p, i ? H : B); for (let j = 0; j < 8; j++) { const q = p[j * 4]; d.line([[q[0] * 0.94, 0.94 + (q[1] - 0.94) * 0.94], [q[0] * 1.06, 0.94 + (q[1] - 0.94) * 1.06]], H); } } trough(d, 0.24, 0.3, 5); d.both([[0.2, 0], [0.22, 0.18]], H); },
  palate: (d) => { d.both([[0.44, 0], [0.4, 0.8]], B); for (let i = 0; i < 4; i++) { const y = 0.52 + i * 0.2, s = i % 2 ? 1 : -1; d.curve([[-0.42 * s, y], [0, y + 0.02], [0.4 * s, y + 0.04], [0.48 * s, y + 0.13], [0.38 * s, y + 0.2]], B, 11); d.curve([[-0.42 * s, y - 0.09], [0, y - 0.07], [0.42 * s, y - 0.05]], H, 7); for (let j = 0; j < 7; j++) d.line([[-0.36 + j * 0.12, y + 0.02], [-0.35 + j * 0.12, y - 0.08]], T); } d.curve([[0.3, 0.44], [0.1, 0.3], [-0.06, 0.36]], B, 7); },
  shelfward: (d) => { for (let j = 0; j < 3; j++) for (let i = 0; i < 4 - (j % 2); i++) { const x = -0.38 + i * 0.25 + (j % 2) * 0.125, y = 0.06 + j * 0.44, w = 0.1 + 0.012 * ((i * 3 + j) % 3); d.line([[x - w, y], [x - w, y + 0.22], [x, y + 0.4], [x + w, y + 0.22], [x + w, y]], j ? H : B); for (let q = -1; q <= 1; q++) d.line([[x + q * w * 0.5, y], [x + q * w * 0.5, y + 0.28 - 0.06 * Math.abs(q)]], T); } },
  somnarium: (d) => { d.line([[-0.52, 1.3], [0.52, 1.3]], B); for (let i = 0; i < 22; i++) { const x = -0.5 + i * 0.0476; d.line([[x, 1.3], [x + 0.008, 1.3 - 0.4 - 0.12 * Math.sin(i * 0.57) ** 2]], T); } for (let i = 0; i < 4; i++) { const x = -0.39 + i * 0.26; d.line([[x - 0.1, 0], [x - 0.1, 0.24], [x + 0.1, 0.24], [x + 0.1, 0]], B); d.line([[x - 0.09, 0.3], [x + 0.09, 0.3]], H); } d.both([[0.52, 1.3], [0.5, 0]], H); },
  spinneret: (d) => { wheel(d, -0.08, 0.7, 0.42, 12); d.both([[0.2, 0], [0.04, 0.6]], B); for (let i = 0; i < 6; i++) { const y = 0.3 + i * 0.16; d.line([[0.42, y], [0.54, y]], H); d.line([[0.45, y - 0.03], [0.45, y + 0.03]], H); d.line([[-0.08 + 0.42 * Math.cos(0.3 * i - 0.8), 0.7 + 0.42 * Math.sin(0.3 * i - 0.8)], [0.42, y]], T); } },
  stepmill: (d) => { d.arc(0, 0.44, 0.52, 0.26, 0, TAU, B, 34); d.arc(0, 0.44, 0.46, 0.2, 0, TAU, T, 30); for (let i = 0; i < 20; i++) { const a = i / 20 * TAU; d.line([[0.46 * Math.cos(a), 0.44 + 0.2 * Math.sin(a)], [0.52 * Math.cos(a), 0.44 + 0.26 * Math.sin(a)]], H); } d.line([[-0.52, 1.06], [0.52, 1.06]], B); for (let i = 0; i < 6; i++) d.line([[-0.45 + i * 0.18, 0.7], [-0.45 + i * 0.18, 1.2]], H); },
  tally: (d) => { d.both([[0.4, 0.06], [0.4, 1.36]], B); for (let j = 0; j < 7; j++) { const y = 0.1 + j * 0.2; d.arc(0, y, 0.4, 0.045, Math.PI, TAU, j % 6 ? H : B, 9); for (let i = 0; i < 8; i++) { const x = 0.38 * Math.sin((i - 3.5) * 0.36); if (j < 6) d.line([[x, y + 0.02], [x, y + 0.11]], H); } } d.arc(0, 1.36, 0.4, 0.045, 0, TAU, H, 14); },
  thorn: (d) => { d.curve([[-0.04, 0], [0.08, 0.4], [-0.08, 0.8], [0.03, 1.46]], B, 14); d.curve([[0.08, 0], [0.16, 0.4], [-0.01, 0.8], [0.03, 1.46]], B, 14); for (let i = 0; i < 10; i++) { const s = i % 2 ? 1 : -1, y = 0.12 + i * 0.125; d.line([[s * 0.06, y], [s * 0.16, y + 0.05]], H); } for (let i = 0; i < 4; i++) { const s = i % 2 ? 1 : -1, y = 0.5 + i * 0.24; d.line([[s * 0.03, y], [s * 0.42, y + 0.16], [s * 0.5, y - 0.02], [s * 0.36, y - 0.08], [s * 0.03, y]], H); for (let j = 1; j < 3; j++) d.line([[s * 0.03, y], [s * (0.5 - j * 0.05), y + 0.12 - j * 0.07]], T); } roots(d, 0.4); },
  throatway: (d) => { for (let i = 0; i < 3; i++) d.arc(0, 0.76, 0.52 - i * 0.07, 0.52 - i * 0.07, 0, TAU, i ? H : B, 34); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; d.curve([[0.38 * Math.cos(a), 0.76 + 0.38 * Math.sin(a)], [0.24 * Math.cos(a + 0.5), 0.76 + 0.24 * Math.sin(a + 0.5)], [0.06 * Math.cos(a + 1.2), 0.76 + 0.06 * Math.sin(a + 1.2)]], H, 6); } d.both([[0.3, 0], [0.36, 0.36]], B); },
  vigil: (d) => { d.both([[0.22, 0.1], [0.22, 1.36]], B); d.line([[-0.28, 0], [-0.28, 0.1], [0.28, 0.1], [0.28, 0]], B); d.line([[-0.28, 1.46], [-0.28, 1.36], [0.28, 1.36], [0.28, 1.46]], B); d.line([[-0.09, 0.14], [-0.08, 0.6], [-0.13, 0.9], [-0.05, 1.02], [0.05, 1.02], [0.13, 0.9], [0.08, 0.6], [0.09, 0.14]], H); d.line([[-0.05, 1.08], [-0.05, 1.2], [0.05, 1.2], [0.05, 1.08], [-0.05, 1.08]], H); for (let i = 0; i < 9; i++) d.both([[0.22, 0.2 + i * 0.13], [0.12, 0.26 + i * 0.13]], T); },
  yoke: (d) => { d.both([[0.16, 0], [0.02, 0.82]], B); d.line([[-0.52, 0.68], [0, 0.88], [0.52, 1.08], [0.5, 1.16], [0, 0.98], [-0.52, 0.76], [-0.52, 0.68]], B); for (let i = 0; i < 5; i++) { d.line([[-0.46, 0.66 - i * 0.1], [-0.45, 0.6 - i * 0.1]], H); d.line([[0.46, 1.02 - i * 0.12], [0.47, 0.95 - i * 0.12]], H); } fork(d, 0.98); d.line([[-0.56, 0], [-0.56, 0.12], [-0.34, 0.12], [-0.34, 0]], H); },
};
export const figureOf = (kind) => (Object.prototype.hasOwnProperty.call(FIGURE, kind) ? FIGURE[kind] : null);     // (null: a machine this browser has no figure of; it draws the Lathe's own)
const SEGS = 300;                                                              // (the longest plan is 261 line pieces)
export function planOf(kind) {
  const key = typeof kind === 'string' && kind ? kind : 'x', rnd = seeded(hashKey(key) % 99991 + 3), out = [], y0 = -0.72;
  const line = (pts, w = 0.006) => out.push({ pts: pts.map((p) => [p[0], p[1] + y0]), w });
  const mir = (pts) => pts.map((p) => [-p[0], p[1]]), both = (pts, w) => { line(pts, w); line(mir(pts), w); };
  const arc = (cx, cy, rx, ry, a0, a1, w = 0.006, n = 26) => { const p = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]); } line(p, w); };
  const curve = (pts, w, n = 14) => {                                           // (a uniform spline through the points)
    const p = [], m = pts.length - 1, at = (i) => pts[i < 0 ? 0 : i > m ? m : i];
    for (let i = 0; i <= n; i++) {
      const t = i / n * m, j = Math.min(m - 1, Math.floor(t)), u = t - j, a = at(j - 1), b = at(j), c = at(j + 1), e = at(j + 2), q = [0, 0];
      for (let k = 0; k < 2; k++) q[k] = 0.5 * (2 * b[k] + (c[k] - a[k]) * u + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * u * u + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * u * u * u);
      p.push(q);
    }
    line(p, w);
  };
  const curve2 = (pts, w, n) => { curve(pts, w, n); curve(mir(pts), w, n); };
  const spine = (a, b, x = 0, n = 11) => { for (let i = 0; i < n; i++) { const e = (b - a) / n, y = a + e * i, r = 0.05 - 0.02 * i / n; line([[x - r, y], [x - r * 0.7, y + e * 0.7], [x + r * 0.7, y + e * 0.7], [x + r, y], [x - r, y]], T); } };
  // the ground, its hatching, the measure under it
  line([[-0.56, 0], [0.56, 0]], 0.009);
  for (let i = 0; i < 14; i++) { const x = -0.54 + i * 0.08; line([[x, 0], [x - 0.035, -0.05]], 0.004); }
  line([[-0.34, -0.12], [0.46, -0.12]], 0.004); line([[0.46, -0.15], [0.46, -0.09]], 0.004); line([[-0.34, -0.15], [-0.34, -0.09]], 0.004);
  (figureOf(key) || FIGURE.mindseye)({ line, both, arc, curve, curve2, spine, k: () => 0.9 + 0.2 * rnd() });
  // the marks: a column of small signs, a height measure; seeded, no two plans alike
  line([[0.6, 0], [0.6, 1.2]], 0.004); line([[0.575, 1.2], [0.625, 1.2]], 0.004);
  for (let i = 0; i < 7; i++) {
    const s = i % 2 ? 1 : -1, y = 0.14 + i * 0.16, x = s * (0.585 - 0.02 * rnd());
    for (let j = 0; j < 3; j++) { const gx = x - s * 0.02 * j, a = rnd(); line(a < 0.4 ? [[gx, y], [gx + 0.012, y - 0.026], [gx - 0.01, y - 0.03]] : a < 0.7 ? [[gx - 0.01, y - 0.004], [gx + 0.01, y - 0.028]] : [[gx, y - 0.002], [gx, y - 0.03], [gx + 0.012, y - 0.018]], 0.004); }
  }
  return out;
}
// the drawing's buffer: quads flat on the pane, rewritten only when another machine is drawn. `at`: where the line is after
// i pieces (the filaments' tips follow it)
const PLANS = new Map();                                                       // (kind -> its plan, laid out once: a hive has some fifty kinds)
function laid(kind) {
  let L = PLANS.get(kind);
  if (L) return L;
  const pos = new Float32Array(SEGS * 12), at = new Float32Array((SEGS + 1) * 2);
  let n = 0;
  for (const s of planOf(kind)) for (let i = 0; i + 1 < s.pts.length && n < SEGS; i++, n++) {
    const a = s.pts[i], b = s.pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * s.w / 2, ny = dx / l * s.w / 2, ex = dx / l * s.w * 0.3, ey = dy / l * s.w * 0.3, o = n * 12;
    pos[o] = a[0] + nx - ex; pos[o + 1] = a[1] + ny - ey; pos[o + 3] = a[0] - nx - ex; pos[o + 4] = a[1] - ny - ey;
    pos[o + 6] = b[0] + nx + ex; pos[o + 7] = b[1] + ny + ey; pos[o + 9] = b[0] - nx + ex; pos[o + 10] = b[1] - ny + ey;
    at[n * 2] = a[0]; at[n * 2 + 1] = a[1]; at[n * 2 + 2] = b[0]; at[n * 2 + 3] = b[1];
  }
  L = { pos, at, n };
  if (PLANS.size > 80) PLANS.clear();
  PLANS.set(kind, L);
  return L;
}
function drawing() {
  const pos = new Float32Array(SEGS * 12), nor = new Float32Array(SEGS * 12), uv = new Float32Array(SEGS * 8), idx = new Uint16Array(SEGS * 6), at = new Float32Array((SEGS + 1) * 2);
  for (let i = 0; i < SEGS; i++) { const v = i * 4, j = i * 6; idx[j] = v; idx[j + 1] = v + 1; idx[j + 2] = v + 2; idx[j + 3] = v + 2; idx[j + 4] = v + 1; idx[j + 5] = v + 3; }
  for (let i = 0; i < SEGS * 4; i++) { nor[i * 3 + 2] = 1; uv[i * 2] = i & 1; uv[i * 2 + 1] = (i >> 1) & 1; }
  const g = new THREE.BufferGeometry(), P = new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('position', P); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.setDrawRange(0, 0);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1.4);
  const d = { geo: g, at, n: 0, kind: null, write(kind) {
    const L = laid(kind);
    d.kind = kind; pos.set(L.pos); at.set(L.at); d.n = L.n; P.needsUpdate = true;
  } };
  return d;
}

// ---------------------------------------------------------------------------------------- the shelf's tools
// six plain shapes stand for everything the hands bring (a stolen tool of iron and wood): by the item's name
const TOOL = [[/hoe|rake|scythe|sickle/, 0], [/pick|axe/, 1], [/shovel|spade/, 2], [/hammer|mallet|maul/, 3], [/shear|scissor|tong|plier/, 4]];
const TOOL_IS = new Map();
function toolOf(key) {
  let i = TOOL_IS.get(key);
  if (i === undefined) { const t = TOOL.find((x) => x[0].test(String(key))); i = t ? t[1] : 5; if (TOOL_IS.size < 400) TOOL_IS.set(key, i); }
  return i;
}
function toolShapes() {
  const st = (a, b, r, r1 = r) => sweep([a, b], (t) => r + (r1 - r) * t, { radial: 6, nseg: 3, cap: true, q: 1 }), flat = (pts, r, k = 0.3) => sweep(pts, r, { radial: 6, nseg: 6, cap: true, q: 1, profile: (a) => [Math.cos(a), k * Math.sin(a)] });
  const haft = () => st([0, 0, 0], [0, 0.4, 0.02], 0.013, 0.011);
  return [[haft(), flat([[0, 0.39, 0.02], [0.05, 0.41, 0.02], [0.11, 0.36, 0.02]], (t) => 0.014 + 0.02 * t)],
    [haft(), flat([[-0.15, 0.34, 0.02], [0, 0.41, 0.02], [0.15, 0.34, 0.02]], (t) => 0.006 + 0.018 * Math.sin(Math.PI * t))],
    [haft(), flat([[0, 0.38, 0.02], [0, 0.46, 0.03], [0, 0.55, 0.02]], (t) => 0.012 + 0.045 * Math.sin(Math.PI * (0.2 + 0.7 * t)), 0.2)],
    [haft(), st([-0.07, 0.39, 0.02], [0.07, 0.39, 0.02], 0.028)],
    [flat([[-0.05, 0, 0], [0.03, 0.2, 0], [-0.02, 0.4, 0]], 0.011, 0.5), flat([[0.05, 0, 0], [-0.03, 0.2, 0.01], [0.02, 0.4, 0.01]], 0.011, 0.5)],
    [sweep(pathArc([0, 0.09, 0], 0.075, 0, TAU, 20, 'z'), 0.014, { closed: true, radial: 5, nseg: 16, q: 1 }), st([-0.06, 0.09, 0], [0.06, 0.09, 0], 0.006), st([0, 0.03, 0], [0, 0.19, 0], 0.005)],
  ].map((l) => mergeX(l.map((g) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0))));
}
const joined = (list) => { const out = new Float32Array(list.reduce((n, a) => n + a.length, 0)); let o = 0; for (const a of list) { out.set(a, o); o += a.length; } return out; };
// (every tool lies ready in every place of the shelf, once per page: a new list only picks which index runs are drawn)
let PLACES = null;
function toolPlaces() {
  if (PLACES) return PLACES;
  const shapes = toolShapes(), pos = [], nor = [], uv = [], runs = []; let base = 0;
  for (let i = 0; i < SHELF_N; i++) {
    const row = [], a = 0.34 + 0.05 * (i % 2), z0 = SHELF[2] - 0.27 + i * 0.11;                                                                            // (each leans outward on the shelf's back, edge on to her)
    const M = new THREE.Matrix4().makeRotationZ(-a).multiply(new THREE.Matrix4().makeScale(1, 1, 0.75)).multiply(new THREE.Matrix4().makeRotationY(Math.PI / 2)).setPosition(SHELF[0] - 0.12, SHELF[1] + 0.045, z0);
    for (const s of shapes) {
      const g = s.clone().applyMatrix4(M);
      pos.push(g.attributes.position.array); nor.push(g.attributes.normal.array); uv.push(g.attributes.uv.array);
      row.push(Uint16Array.from(g.index.array, (k) => k + base)); base += g.attributes.position.count; g.dispose();
    }
    runs.push(row);
  }
  for (const s of shapes) s.dispose();
  return PLACES = { pos: joined(pos), nor: joined(nor), uv: joined(uv), runs, most: runs.reduce((n, row) => n + Math.max(...row.map((r) => r.length)), 0) };
}
function toolRack() {
  const T = toolPlaces(), g = new THREE.BufferGeometry(), idx = new Uint16Array(T.most), has = [null, null, null, null];
  g.setAttribute('position', new THREE.BufferAttribute(T.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(T.nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(T.uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.setDrawRange(0, 0); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(SHELF[0], SHELF[1] + 0.2, SHELF[2]), 0.6);
  // (a payload brings the list anew each time: drawn again only when another tool lies there)
  return { geo: g, has, n: 0, set(list) {
    let ni = 0;
    for (let i = 0; i < SHELF_N; i++) has[i] = i < list.length ? list[i] : null;
    for (let i = 0; i < SHELF_N && has[i] !== null; i++) { const run = T.runs[i][toolOf(has[i])]; idx.set(run, ni); ni += run.length; }
    g.index.needsUpdate = true; g.setDrawRange(0, ni); this.n = ni;
  } };
}

// ---------------------------------------------------------------------------------------- shapes the shaders move
function paneGeo(q) {
  const na = q < 1 ? 20 : 36, pos = [], nor = [], uv = [], aT = [], aW = [], aK = [], idx = [];
  for (let s = 0; s < 2; s++) {
    const base = pos.length / 3, sd = s ? -1 : 1, R = q < 1 ? [0, 1] : s ? [0, 0.85, 1] : [0, 1 / 3, 2 / 3, 1], nr = R.length - 1;
    for (let j = 0; j <= nr; j++) for (let i = 0; i <= na; i++) {
      const [x, y] = edge(i / na * TAU), r = R[j], th = 0.028 * Math.sqrt(Math.max(0, 1 - r ** 6)) + 0.006 * Math.sin(x * 9 * r + 2) * Math.cos(y * 6 * r) * (1 - r);
      pos.push(x * r, y * r, sd * th); const e = r ** 5; nor.push(x / SW * e, y / SH * e, sd * (1 - 0.7 * e)); uv.push(x * r, y * r); aT.push(0); aW.push(1 - r); aK.push(0);
    }
    for (let j = 0; j < nr; j++) for (let i = 0; i < na; i++) { const v = base + j * (na + 1) + i, w = v + na + 1; if (s) { if (j) idx.push(v, v + 1, w); idx.push(w, v + 1, w + 1); } else { if (j) idx.push(v, w, v + 1); idx.push(w, w + 1, v + 1); } }      // (a fan about the middle)
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('aT', new THREE.Float32BufferAttribute(aT, 1)); g.setAttribute('aW', new THREE.Float32BufferAttribute(aW, 1)); g.setAttribute('aK', new THREE.Float32BufferAttribute(aK, 1));
  g.setIndex(idx); g.normalizeNormals();
  return g;
}
// A FINISHED SLATE: the slab's own leaf again, a hand's breadth of it, a machine's bones scored into its face. It is of the slab's
// stone, so it is drawn with the pane: its corners are written into the pane's geometry only while it moves
const SL = [0.12, 0.15, 0.011], LEAN = -0.55, YAW = 0.42;                      // (half sizes; how it leans in the tray, in the slab's frame)
const S0 = [0.44, -0.7, 0], S1 = [0.56, -0.86, 0.15];                         // (its middle: inside the stone, where it parts from it; in the tray)
const inTray = (x, y, z) => {                                                   // a point of the slate where it lies, in the device's frame
  const c = Math.cos(LEAN), s = Math.sin(LEAN), cb = Math.cos(YAW), sb = Math.sin(YAW), h = z * c + y * s;
  return inSlab(S1[0] + x * cb + h * sb, S1[1] + y * c - z * s, S1[2] + h * cb - x * sb);
};
let SLATE_G = null;
function slateGeo() {
  if (SLATE_G) return SLATE_G;
  const n = 10, pos = [], nor = [], idx = [], at = (i, k, z, m) => { const [x, y] = edge((i + 0.5) / n * TAU), a = x / SW, b = y / SH, l = Math.hypot(a * (1 - Math.abs(m)), b * (1 - Math.abs(m)), m) || 1; pos.push(a * SL[0] * k, b * SL[1] * k, z); nor.push(a * (1 - Math.abs(m)) / l, b * (1 - Math.abs(m)) / l, m / l); };
  for (let i = 0; i < n; i++) at(i, 0.9, SL[2], 0.9);
  for (let i = 0; i < n; i++) at(i, 1, 0, 0);
  for (let i = 0; i < n; i++) at(i, 0.9, -SL[2], -0.9);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; idx.push(n + i, n + j, i, i, n + j, j, 2 * n + i, 2 * n + j, n + i, n + i, 2 * n + j, n + j); if (i > 1) idx.push(0, i - 1, i, 2 * n, 2 * n + i, 2 * n + i - 1); }
  const cut = (x0, y0, x1, y1, w) => {                                          // (a stroke scored in: its upper flank in the dark, its lower one in the light)
    const l = Math.hypot(x1 - x0, y1 - y0) * (x1 < x0 ? -1 : 1), nx = -(y1 - y0) / l, ny = (x1 - x0) / l;
    for (const s of [1, -1]) {
      const b = pos.length / 3;
      for (const [x, y] of [[x0, y0], [x1, y1]]) { pos.push(x, y, SL[2] + 0.003, x + s * nx * w, y + s * ny * w, SL[2] + 0.001); for (let k = 0; k < 2; k++) nor.push(0, s > 0 ? -0.995 : 0.8, s > 0 ? 0.1 : 0.6); }
      if ((s > 0) === (l > 0)) idx.push(b, b + 3, b + 1, b, b + 2, b + 3); else idx.push(b, b + 1, b + 3, b, b + 3, b + 2);
    }
  };
  cut(-0.085, -0.075, 0.085, -0.075, 0.009); cut(-0.001, -0.075, 0.001, 0.11, 0.009);
  for (let i = 0; i < 3; i++) for (const s of SIDE) cut(0, 0.095 - i * 0.055, s * (0.08 - i * 0.008), 0.05 - i * 0.055, 0.007);
  return SLATE_G = { pos: Float32Array.from(pos), nor: Float32Array.from(nor), idx, n: pos.length / 3 };
}
function paneAndSlate(pane) {
  const T = slateGeo(), a = pane.attributes, n0 = a.position.count, g = new THREE.BufferGeometry(), add = (name, w, tail) => { const out = new Float32Array((n0 + T.n) * w); out.set(a[name].array); if (tail) out.set(tail, n0 * w); const A = new THREE.BufferAttribute(out, w); g.setAttribute(name, A); return A; };
  const uv = new Float32Array(T.n * 2); for (let i = 0; i < T.n; i++) { uv[i * 2] = T.pos[i * 3]; uv[i * 2 + 1] = T.pos[i * 3 + 1]; }
  const P = add('position', 3).setUsage(THREE.DynamicDrawUsage), N = add('normal', 3).setUsage(THREE.DynamicDrawUsage);
  add('uv', 2, uv); add('aT', 1); add('aW', 1); add('aK', 1);
  g.setIndex(Array.from(pane.index.array).concat(T.idx.map((i) => i + n0)));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1.5);
  return { geo: g, P, N, from: n0, n: T.n, at: 0.0, fresh: true };
}
// where it is, by one number: 0 none, up to 1 it comes out of the stone and settles in the tray, 1 it lies, up to 2 it is lifted off
function putSlate(L, at) {
  const T = SLATE_G, P = L.P.array, N = L.N.array, w = at > 1 ? at - 1 : 0, q = at < 1 ? at : 1, out = Math.min(1, q / 0.55), o = out * out * (3 - 2 * out), d = Math.max(0, (q - 0.3) / 0.7), u = d * d * (3 - 2 * d);
  const k = at <= 0 ? 0 : w > 0.6 ? (1 - w) * 2.5 : 1, x0 = S0[0] + (S1[0] - S0[0]) * u, y0 = S0[1] + (S1[1] - S0[1]) * u + 0.42 * w * w, z0 = S1[2] * (0.7 * o + 0.3 * u) + 0.12 * w * w;
  const a = LEAN * u * (1 - w), b = YAW * u, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
  for (let i = 0, j = L.from * 3; i < T.n * 3; i += 3, j += 3) {
    let x = T.pos[i] * k, y = T.pos[i + 1] * k, z = T.pos[i + 2] * k, h = z * ca + y * sa;
    P[j] = x0 + x * cb + h * sb; P[j + 1] = y0 + y * ca - z * sa; P[j + 2] = z0 + h * cb - x * sb;
    x = T.nor[i]; y = T.nor[i + 1]; z = T.nor[i + 2]; h = z * ca + y * sa;
    N[j] = x * cb + h * sb; N[j + 1] = y * ca - z * sa; N[j + 2] = h * cb - x * sb;
  }
  L.P.needsUpdate = true; L.N.needsUpdate = true;
}
function shapes(g) {
  if (g.meyePane) return;
  g.meyePane = paneGeo(1); g.meyePaneFar = paneGeo(0.4);
  g.meyeSign = new THREE.PlaneGeometry(0.105, 0.14);
}
// the three finds she draws from, each of another machine, set in the slab in a dark bed: a jaw's broken corner, a rib with its
// socket, a vertebra (i: which). {bed, bone} in the slab's frame
function find(i, q) {
  const [x, y] = FRAG_AT[i], sd = x < 0 ? -1 : 1, px = x + sd * 0.055, bed = [], bone = [], rib = (pts, w, o) => bone.push(ribBand(pts, w, Object.assign({ q, segs: 40, tip: 0.2, up: [0, 0, 1] }, o)));
  bed.push(sweep([[x - 0.15, y, 0.026], [x, y + 0.004, 0.03], [x + 0.15, y, 0.026]], (t) => 0.1 * Math.pow(Math.max(0.02, Math.sin(Math.PI * (0.04 + 0.92 * t))), 0.5), { radial: 7, nseg: 5, cap: true, q: 1, up: [0, 1, 0], profile: (a) => [Math.cos(a), 0.12 * Math.sin(a)] }));
  if (i === 0) { rib([[px - 0.055, y + 0.05, 0.05], [px - 0.045, y - 0.03, 0.055], [px + 0.02, y - 0.055, 0.05], [px + 0.06, y - 0.04, 0.045]], 0.018); for (let k = 0; k < 4; k++) rib([[px - 0.028 + k * 0.024, y - 0.036, 0.055], [px - 0.02 + k * 0.024, y + 0.008 - k * 0.005, 0.06]], 0.009, { tip: 0.05 }); }
  else if (i === 1) { rib(pathArc([px, y, 0.05], 0.058, 0.5, 4.4, 10, 'z'), 0.015); for (let k = 0; k < 3; k++) rib([[px + 0.012 * Math.cos(k * 1.3 + 1), y + 0.012 * Math.sin(k * 1.3 + 1), 0.055], [px + 0.05 * Math.cos(k * 1.3 + 1), y + 0.05 * Math.sin(k * 1.3 + 1), 0.05]], 0.009); }
  else { bone.push(boneKnot([px, y - 0.008, 0.045], 0.028, { q: 0.4, seed: 8, sz: 0.6 })); for (const s of [-1, 1]) { rib([[px + s * 0.015, y, 0.05], [px + s * 0.045, y + 0.022, 0.055], [px + s * 0.066, y - 0.012, 0.045]], 0.012); rib([[px + s * 0.012, y - 0.02, 0.05], [px + s * 0.026, y - 0.062, 0.048]], 0.01, { tip: 0.05 }); } rib([[px, y + 0.01, 0.055], [px + 0.006, y + 0.068, 0.05]], 0.013, { tip: 0.05 }); }
  return { bed, bone };
}
const inPane = (g) => g.rotateX(TILT).translate(SLAB[0], SLAB[1], SLAB[2]);
// the glyphs of the panel's three keys (widgets.js orderGlyphs('frags', 3), worked out here: a model imports no panel)
export function findGlyphs(lock = 'frags', n = 3) {
  const out = []; for (let i = 0; i < n; i++) out.push(glyphWord('order:' + lock + ':' + i)[0]);
  return new Set(out).size === n ? out : out.map((x, i) => GLYPH_NUM0 + ((i + 1) % 6));
}

const SIDE = [-1, 1];
// frame()'s parts, functions of their own that hand their numbers on in v.s (small enough for the engine to keep them unboxed)
function looks(dev, v) {
  const c = v.cfgWas = dev.cfg;
  setHex(v.hue, c && HEX7.test(c.lk_hue) ? c.lk_hue : HUE); setHex(v.light, c && HEX7.test(c.slate) ? c.slate : SLATE);
}
// a payload: read once, when it comes
function take(dev, v) {
  const st = v.stWas = dev.st, s = v.s, kind = st.kind || 0, smear = st.smear ? 1 : 0, o = st.clue ? st.clue.frags : null;
  s.on = st.on !== false && st.on !== 0 ? 1 : 0; s.rest = c01(st.rest === true ? 1 : st.rest) + 0.0001; s.want = c01(st.des) + 0.0001;
  if (v.draw.kind === null) { v.kind = kind; v.draw.write(kind); s.des = s.want; }                    // (first seen: what is there is there)
  else if (kind !== v.draw.kind || (smear && !v.smear) || s.want < s.des - 0.2) { v.kind = kind; if (s.fade > 0.999) s.fade = 0.998; }
  v.smear = smear; s.tray = st.tray >= 1 ? 1 : 0;
  for (let i = 0; i < 3; i++) v.order[i] = Array.isArray(o) && i < o.length && o[i] >= 0 && o[i] < 3 ? o[i] : -1;
  const list = Array.isArray(st.tools) ? st.tools : NONE, has = v.rack.has;
  for (let i = 0; i < SHELF_N; i++) if ((i < list.length ? list[i] : null) !== has[i]) { v.rack.set(list); break; }
}
function again(v) { v.s.fade = 1.001; v.s.des = 0.001; v.draw.write(v.kind); }
function sag(P, K, a) { P.y = -0.1 * a; K.y = 1 - 0.08 * a; K.x = 1 + 0.05 * a; }
// 1. the drawing: the lines come as st.des rises; another machine or a smear: what was there runs and fades (2 s), then the new one
function drawn(v, f) {
  // (every line of it runs in every frame: a change of state then costs the engine no new compilation)
  const s = v.s, run = s.fade < 0.999 ? 1 : 0;
  s.fade -= f.dt * 0.5 * run;
  if (s.fade <= 0) again(v);
  const fade = s.fadeK = s.fade + 0.0001;
  s.des += (s.want - s.des) * (1 - Math.exp(-f.dt * 1.1)) * (1 - run);
  const n = v.draw.n, shown = (s.des * n * Math.min(1, fade) + 0.5) | 0, P = v.lines.position, K = v.lines.scale;   // (rubbed away from the last line back)
  s.lines = shown > n ? n : shown;
  v.draw.geo.drawRange.count = s.lines * 6;
  sag(P, K, 1 - Math.min(1, fade));
}
// 2. the lights: all through glowStep, dimmed at rest, out (stone, seams and lines) when the slab is not fed
function lights(dev, v, f) {
  const s = v.s, sm = dev.sm, dt = f.dt;
  sm.on += (s.on - sm.on) * (1 - Math.exp(-dt * 1.4));
  s.dim += ((1 - 0.8 * s.rest) * sm.on * dev.pwK - s.dim) * (1 - Math.exp(-dt * 1.5));
  pulseStep(dev, 0.3, f);
  const k = s.k = s.dim * dev.glowK * (0.94 + 0.06 * Math.sin(dev.ph)), lc = v.lines.instanceColor.array;
  s.lk += glowStep(0.05 + 0.95 * Math.min(1.3, k) - s.lk);
  lc[3] = lc[4] = lc[5] = s.lk; v.lines.instanceColor.needsUpdate = true;     // (dead, the lines stay: dark cuts in the stone)
  v.lineDv.uI += glowStep(1.9 * k * Math.min(1, s.fadeK) - v.lineDv.uI);
  v.paneDv.uInner += glowStep((0.07 + 0.2 * s.des) * k - v.paneDv.uInner);
  v.gdv.uI += glowStep(0.8 * k - v.gdv.uI);
}
// 3. the finds' glyphs: lit in the lock's order, one after another, then a pause (each at rest at a third)
function signs(v, f) {
  const s = v.s;
  s.clock = (s.clock + f.dt) % 5.4;
  const at = (s.clock / 0.9) | 0, lit = at < 3 && s.clock - at * 0.9 < 0.6 ? v.order[at] : -1, col = v.signs.instanceColor.array;
  for (let i = 0; i < 3; i++) col[i * 3 + 1] += glowStep((i === lit ? 1.4 : 0.4) - col[i * 3 + 1]);
  v.signs.instanceColor.needsUpdate = true; v.signDv.uI += glowStep(s.k - v.signDv.uI);
}
// 4. the finished slate: true to st.tray, never there or gone at once. What is under way ends its way first
function slate(v, f) {
  const L = v.slate, s = v.s, a = L.at;
  if (L.fresh) { L.fresh = false; L.at = s.tray; putSlate(L, L.at); return; }                            // (first seen: it simply lies there)
  if (a === s.tray) return;
  if (a < 1) { L.at = Math.min(1, a + f.dt / 1.5); if (L.at === 1) s.knock = 1; } else { L.at = a + f.dt / 1.0; if (L.at >= 2) L.at = 0; }
  putSlate(L, L.at);
}
function pens(D, dev, v, f) {
  const s = v.s, dt = f.dt, e = f.occ[0], h = e && e.hold ? e.hold : null, n = v.draw.n;
    // 5. where the line is now, and the two filaments there: they scratch back and forth over its last hand's breadth. Drawing
    // false, one strays off it and comes back
    const m = D._model(e), work = m && s.on && dev.pwK > 0.05 && s.rest < 0.6 && s.fadeK > 1 && s.des < 0.994 && (!h || h.wh !== 0) ? 1 : 0;
    s.scratch += (work - s.scratch) * (1 - Math.exp(-dt * 2));
    s.tick += dt * 0.55; if (s.tick > 1) s.tick -= 1;
    s.bend += ((h && h.fl ? work : 0) - s.bend) * (1 - Math.exp(-dt * 1.5));
    const T = v.pt;
    for (let i = 0; i < PENS; i++) {
      const p = v.pen[i], back = Math.floor((i ? 1 - s.tick : s.tick) * 9);
      let j = s.lines - back - i * 3; if (j < 0) j = 0; if (j > n) j = n;
      const wx = s.scratch > 0.05 ? v.draw.at[j * 2] : (i ? 0.3 : -0.3), wy = s.scratch > 0.05 ? v.draw.at[j * 2 + 1] : -0.95, ea = 1 - Math.exp(-dt * 7);
      p.x += (wx + (i ? s.bend * 0.09 * Math.sin(f.t * 1.7) : 0) - p.x) * ea; p.y += (wy + (i ? s.bend * 0.06 * Math.sin(f.t * 1.3 + 1) : 0) - p.y) * ea;
      const c = Math.cos(TILT), sn = Math.sin(TILT), t0 = T[0];
      t0.x = SLAB[0] + p.x; t0.y = SLAB[1] + p.y * c - 0.045 * sn; t0.z = SLAB[2] + p.y * sn + 0.045 * c;
      D._toWorld(dev, t0); D._toWorld(dev, T[1].copy(v.horn[i]));
      v.wh.set(FAN * 2 + i, T[1], t0, 0.13, 0.007);
    }
}
function whiskers(D, dev, v, f) {
  const s = v.s, T = v.pt, e = f.occ[0], h = e && e.hold ? e.hold : null, m = D._model(e), dt = f.dt;
    // 6. the whiskers: on her skin at the temples, in a rest too; lifted by a hand (hold.wh 0) they curl back to the horns
    const down = m && (!h || h.wh !== 0) ? 1 : 0;
    s.lift += (1 - down - s.lift) * (1 - Math.exp(-dt * 2.5));
    for (let i = 0; i < 2; i++) {
      const sd = i ? 1 : -1, root = D._toWorld(dev, T[2].copy(v.horn[i]));
      for (let j = 0; j < FAN; j++) {
        const tip = T[3], a = (j - 2) * 0.5, o = T[4];
        o.x = sd * (HORN[0] - 0.05 - 0.012 * j); o.y = HORN[1] - 0.05 - 0.03 * j; o.z = HORN[2] - 0.05 + 0.02 * a + 0.006 * Math.sin(f.t * 1.1 + j + i * 2);
        D._toWorld(dev, o);
        if (m) { tip.x = sd * 4.35; tip.y = 4.5 + a * 0.85; tip.z = -1.2 - Math.abs(a) * 0.5; m.j.head.localToWorld(tip); } else tip.copy(o);
        tip.x += (o.x - tip.x) * s.lift; tip.y += (o.y - tip.y) * s.lift; tip.z += (o.z - tip.z) * s.lift;
        v.wh.set(i * FAN + j, root, tip, -0.06, 0.0042);
      }
    }
    v.wh.commit();
    if (m) D._raise(m, 0.22 + 0.3 * s.k * s.des);
}
// the seat's, the rests' and the back's hide: a dry pad, its hide's middle at c, half sizes r, leaned by a about x
const pad = (c, r, a, q, y = 0) => sac({ r, seg: 14, ring: 8, stalk: 0, sq: [0.35, 0.45], q }).rotateX(a).rotateY(y).translate(c[0], c[1], c[2]);
const SHOWN = ['iron_hoe', 'iron_shovel', 'iron_pickaxe', 'compass'];
const KIND = {
  tier: 'standard', at: [0, 1.3, -0.7], far: true, ownGlow: true,
  seats: [seat(SEAT[0], SEAT[1], SEAT[2])], pose: 'mindseye',
  standin: { on: 'engaged', off: 'doze', mix: [['endure', 0.2]] },
  demo: { st: { on: 1, des: 0.84, rest: 0, smear: 0, tools: SHOWN, kind: 'orchard', tray: 0, clue: { frags: [1, 0, 2] } },
    st2: { on: 1, des: 1, rest: 0, smear: 0, tools: SHOWN, kind: 'orchard', tray: 1, clue: { frags: [2, 1, 0] } }, occ: 1, hold: { wh: 1, rs: 0 } },
  reads: ['on', 'des', 'rest', 'smear', 'tools', 'kind', 'tray'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.4, 4.7, 0.14, 1.75, 2.6], detail: [0.4, 0.95, -0.75, 2.5, 1.95, 0.12], cam: [4.4, 1.9, -0.12],
  beacons: [[0, 1.4, -1.45, 1.6, 'glow', (d) => c01(d.sm.on) * d.pwK * d.glowK * (0.35 + 0.65 * c01(d.st.des))]],
  pick: [[-0.85, 0, -2.15, 0.85, 2.95, -1.1], [-0.55, 0, -0.6, 0.55, 1.6, 1.35], [0.7, 0, -0.9, 1.2, 1.4, -0.05]],
  // (the unit stands behind her right shoulder, a step from the shelf's free bay: the slate is worked in there, and the root woken there)
  service: { apply: ['tap', [SHELF[0], SHELF[1] + 0.05, SHELF[2] + BAY], 'design_slate'], tools: ['lift', [SHELF[0], SHELF[1], SHELF[2] + BAY]], collect: ['lift', [0.55, 0.62, -1.17], 'design_slate'], restart: ['probe', [SHELF[0], SHELF[1] + 0.05, SHELF[2] + BAY], 'wand'] },
  out: [0.56, 0.54, -1.18], in: [SHELF[0], SHELF[1] + 0.05, SHELF[2] + BAY],           // (for the loading arm: the finished slate where it lies, the shelf's free bay)
  sound: { r: 12, fn: 'mindseye' },

  parts(q) {
    const far = q < 1, Q = far ? 0.4 : 0.6, bone = [], chitin = [], sinew = far ? chitin : [], glow = [];
    // THE SPINE. Bare vertebrae strung on a dark cord: up behind the slab and over its head; along the floor; up behind her back
    if (far) bone.push(sweep(STEM, (t) => 0.12 - 0.06 * t, { radial: 5, segs: 5, q: 1 }), sweep(KEEL.concat(BACK.slice(1)), (t) => 0.08 - 0.02 * t, { radial: 4, segs: 3, q: 1 }));
    else {
      bone.push(vertebralArch([[0, 0.34, -1.89]].concat(STEM.slice(1)), { q: 0.3, pitch: 0.425, scale: (t) => 1.35 - 0.65 * t, vert: { r: 0.09, h: 0.2, proc: 0.145, trans: 0.1 }, back: [0, 0, -1] }),
        vertebralArch(KEEL, { q: 0.3, pitch: 0.42, scale: (t) => 0.9 - 0.62 * Math.exp(-(((t - 0.72) / 0.14) ** 2)), vert: { r: 0.075, h: 0.19, proc: 0.07, trans: 0.08 }, back: [0, 1, 0.2] }),
        vertebralArch(BACK, { q: 0.3, pitch: 0.235, scale: (t) => 1.05 - 0.35 * t, vert: { r: 0.07, h: 0.14, proc: 0.12, trans: 0.08 }, back: [0, -0.4, 1] }),
        rootFlare([0, 0, -1.76], [0, 1, 0], 0.13, { q: 0.75, nv: 6, seg: 14, seed: 5, roots: 4, spread: 2.4, h: 0.32 }));
      chitin.push(sweep(STEM, (t) => 0.085 - 0.04 * t, { radial: 6, segs: 4, q: 1 }), sweep(KEEL.concat(BACK.slice(1)), 0.036, { radial: 5, nseg: 14, q: 1 }));
      // the stem's armour: keeled plates laid one over the next up its lower back, no two the same breadth
      for (let i = 0; i < 6; i++) { const y = 0.42 + i * 0.27, z = -2.05 - 0.05 * Math.sin(y * 1.6), w = 0.23 - 0.018 * i + 0.02 * (i % 2);
        chitin.push(ribBand([[-w, y - 0.07, z + 0.15], [-w * 0.62, y + 0.01, z + 0.02], [0, y + 0.05, z - 0.045], [w * 0.62, y + 0.01, z + 0.02], [w, y - 0.07, z + 0.15]], 0.1, { q: 0.7, segs: 10, k: 0.13, keel: 0.7, twist: 0, up: [0, 1, 0], keelSide: 1, width: (t) => 0.12 + 0.88 * Math.pow(Math.sin(Math.PI * t), 0.7) })); }
    }
    // the stem's end: a knot, and three fingers that close over the slab's head
    const crown = STEM[5]; bone.push(boneKnot([crown[0], crown[1] + 0.01, crown[2]], 0.085, { q: far ? 0.3 : 0.5, seed: 17, sx: 1.25 }));
    for (const [x, w, v] of [[-0.24, 0.036, 0.95], [0.03, 0.044, 0.9], [0.27, 0.034, 0.97]]) bone.push(ribBand([[x * 0.25, crown[1], crown[2]], [x * 0.7, crown[1] + 0.09 - Math.abs(x) * 0.2, crown[2] + 0.1], inSlab(x, 1.17, 0.06), inSlab(x * 1.04, v, 0.045)], w, { q: Q, segs: 14, tip: 0.12, keel: 0.4, up: [1, 0, 0] }));
    // the ribs that hold the slab: from the stem out and round to its edge, each tip a finger over the rim
    for (let i = 0; i < 4; i++) for (const s of SIDE) {
      const v = [-0.78, -0.26, 0.26, 0.62][i], ey = v * SH / 1.1, wx = SW * (1 - 0.1 * v) * (s < 0 ? 1 : 0.985);
      const root = [s * 0.05, [0.62, 1.18, 1.74, 2.2][i], [-1.95, -1.99, -2.02, -2.0][i]], a = inSlab(s * (wx + 0.05), ey + 0.05, -0.12), b = inSlab(s * (wx + 0.055), ey, 0.01), c = inSlab(s * (wx - 0.09), ey - 0.05, 0.06);
      bone.push(ribBand([root, [s * wx * 0.62, (root[1] + a[1]) / 2 + 0.05, Math.min(root[2], a[2]) - 0.07], a, b, c], 0.046 - 0.004 * i, { q: Q, segs: far ? 5 : 9, tip: 0.25, keelSide: s, up: [0, 1, 0], aK: i }));
      if (!far) { chitin.push(boneKnot(root, 0.075, { q: 0.22, seed: 20 + i * 2 + s })); if (i === 2 && s > 0) sinew.push(tendonWrap([a, b, c], 0.05, 0.6, 0.036, { q: 0.4, turns: 1.6, a0: i })); }
    }
    // the rim: a dark lip grown round the slab, thin at its head, knuckled at its foot
    const rim = []; for (let i = 0; i < 40; i++) { const [x, y] = edge(i / 40 * TAU); rim.push(inSlab(x, y)); }
    chitin.push(sweep(rim, (t) => 0.026 + 0.022 * Math.max(0, -Math.sin(t * TAU)) + 0.008 * Math.sin(t * TAU * 7) ** 2, { closed: true, radial: far ? 4 : 6, nseg: far ? 24 : 30, q: 1 }));
    // the slab's feet: two bones to the keel; the tray, at her right: a dark bed grown out of the slab's lip, leaning as the slate will lie
    // in it, and two claws that hold the slate's lower edge
    for (const s of SIDE) bone.push(longBone([s * 0.05, 0.12, -1.5], inSlab(s * 0.45, -SH + 0.02), { q: far ? 0.3 : 0.45, r: 0.032, knobs: 1, seed: 9 + s }));
    const X1 = inTray(1, 0, 0), X0 = inTray(0, 0, 0);
    chitin.push(sweep([inTray(0, -0.185, -0.028), inTray(0, 0, -0.034), inTray(0, 0.185, -0.028)], (t) => 0.155 * Math.pow(Math.max(0.02, Math.sin(Math.PI * (0.03 + 0.94 * t))), 0.32), { q: 1, radial: far ? 6 : 8, nseg: far ? 3 : 7, cap: true, up: [X1[0] - X0[0], X1[1] - X0[1], X1[2] - X0[2]], profile: (a) => [Math.cos(a), 0.11 * Math.sin(a)] }));
    if (!far) for (const x of [-0.055, 0.062]) bone.push(ribBand([inTray(x, -0.1, -0.05), inTray(x * 1.05, -0.185, -0.03), inTray(x * 1.05, -0.19, 0.02), inTray(x * 0.95, -0.115, 0.034)], 0.02, { q: 0.4, segs: 10, tip: 0.1, up: [X1[0] - X0[0], X1[1] - X0[1], X1[2] - X0[2]], twist: 0 }));
    if (!far) bone.push(ribBand([[0.05, 0.1, -1.3], [0.4, 0.2, -1.2], inTray(0, -0.1, -0.05)], 0.026, { q: 0.6 }));
    // the finds in the slab
    if (!far) for (let i = 0; i < 3; i++) { const f = find(i, 0.2); chitin.push(...f.bed.map(inPane)); bone.push(...f.bone.map(inPane)); }

    // HER PLACE, grown up out of the floor's spine: a stalk under the seat on four roots; the seat a pan of hide in three ribs
    // (all of it stands within the fall of a long skirt: its cloth hangs behind the seat, z 0.2 at the hide and 0.1 at the floor, and the spine goes under the hem)
    chitin.push(rootFlare([0, 0, -0.17], [0, 1, 0], 0.074, { q: far ? 0.4 : 0.7, nv: 6, seg: 12, seed: 14, roots: 4, spread: 2.1, h: 0.26 }), carapace([[0, 0.1, -0.17], [0, 0.3, -0.1], [0, 0.465, 0.05]], (t) => 0.082 + 0.035 * t * t, { n: far ? 2 : 5, keel: 0.25, q: far ? 0.3 : 0.45 }));
    // (where the spine turns up behind her it grips the floor)
    if (!far) for (const s of SIDE) bone.push(ribBand([[s * 0.02, 0.17, 0.5], [s * 0.12, 0.2, 0.56], [s * 0.24, 0.12, 0.6], [s * 0.3, 0, 0.57]], 0.034, { q: 0.6, segs: 14, tip: 0.12, keel: 0.4, up: [0, 0, 1] }), ribBand([[s * 0.02, 0.2, 0.54], [s * 0.08, 0.24, 0.66], [s * 0.14, 0.12, 0.8], [s * 0.15, 0, 0.84]], 0.028, { q: 0.5, segs: 14, tip: 0.12, keel: 0.4, up: [1, 0, 0] }));
    sinew.push(pad([0, SEAT[1] - 0.026, 0.06], [0.215, 0.034, 0.12], 0, far ? 0.4 : 0.8));
    for (const [z, w, d] of far ? [[0.06, 0.22, 0.06]] : [[-0.035, 0.2, 0.04], [0.05, 0.228, 0.06], [0.135, 0.205, 0.045]]) bone.push(ribBand([[-w, SEAT[1] - 0.012, z], [-w * 0.72, SEAT[1] - 0.055, z + 0.01], [0, SEAT[1] - 0.06 - d, z + 0.02], [w * 0.72, SEAT[1] - 0.055, z + 0.01], [w, SEAT[1] - 0.012, z]], 0.028, { q: far ? 0.4 : 0.75, segs: 16, tip: 0.5, head: 0.9, up: [0, 0, 1], twist: 0 }));
    // her back: ribs of the same spine come round and carry a pad to the height of her shoulder blades, no farther (her hair and her head are free above it)
    const back = (y) => SEAT[2] + 0.145 + Math.tan(RECLINE) * (y - SEAT[1] - 0.05), at = (y) => { let i = 0; while (i < BACK.length - 2 && BACK[i + 1][1] < y) i++; const a = BACK[i], b = BACK[i + 1], u = (y - a[1]) / (b[1] - a[1]); return a[2] + (b[2] - a[2]) * u; };
    sinew.push(pad([0, 0.8, back(0.8) + 0.1], [0.15, 0.1, 0.026], RECLINE + 0.04, far ? 0.4 : 0.8));
    for (const [y, w] of far ? [[0.78, 0.18]] : [[0.7, 0.17], [0.79, 0.19], [0.88, 0.16]]) for (const s of SIDE) bone.push(ribBand([[0, y + 0.02, at(y) - 0.02], [s * w * 0.8, y + 0.03, at(y) - 0.03], [s * w * 1.12, y + 0.01, back(y) + 0.15], [s * w * 0.75, y - 0.02, back(y) + 0.09]], 0.024, { q: far ? 0.4 : 0.6, segs: 16, tip: 0.3, up: [0, 1, 0] }));
    // the rests: two ribs from the small of that spine, out round her elbows and forward; the hide on them lies under her forearms
    for (const s of SIDE) {
      bone.push(ribBand([[s * 0.02, 0.6, 0.74], [s * 0.3, 0.62, 0.8], [s * 0.56, 0.7, 0.62], [s * 0.585, RESTY - 0.05, 0.3], [s * 0.54, RESTY - 0.05, 0.02], [s * 0.49, RESTY - 0.085, -0.17], [s * 0.475, RESTY - 0.16, -0.23]], 0.042, { q: Q, segs: 13, tip: 0.3, keelSide: s, up: [0, 1, 0] }));
      sinew.push(pad([s * (RESTX + 0.014), RESTY - 0.028, 0.01], [0.08, 0.024, 0.155], 0, far ? 0.4 : 0.8, -s * 0.12));
      if (far) continue;
      for (const [z, x] of [[-0.06, 0.52], [0.1, 0.57]]) bone.push(ribBand([[s * x, RESTY - 0.055, z], [s * (x - 0.07), RESTY - 0.075, z], [s * (x - 0.17), RESTY - 0.058, z]], 0.017, { q: 0.5, tip: 0.3, up: [0, 0, 1] }));
      // a soft clasp over each forearm: three flat fingers of hide grown out of the rest's outer rib, over the top, their tips resting inside (open there: nothing stands between her arm and her side)
      for (const [z, u] of [[0.085, 0.94], [0.13, 1], [0.175, 0.96]]) sinew.push(ribBand([[s * 0.57, RESTY - 0.06, z], [s * 0.6, RESTY + 0.1, z], [s * 0.545, RESTY + 0.24 * u, z], [s * 0.42, RESTY + 0.292 * u, z], [s * 0.325, RESTY + 0.27 * u, z]], 0.021, { q: 0.6, segs: 14, k: 0.4, keel: 0.3, tip: 0.5, head: 1.1, twist: 0, up: [0, 0, 1], keelSide: s }));
    }
    // her feet: two ribs across, square to her shins, on two arms from the stalk
    const c5 = 0.588, s8 = 0.809, fy = SEAT[1] + FOOT.y, fz = SEAT[2] + FOOT.z;
    for (const [u, w] of far ? [[0, 0.17]] : [[-0.07, 0.13], [0.038, 0.09]]) { const y = fy + u * c5 - 0.034 * s8, z = fz - u * s8 - 0.034 * c5; bone.push(ribBand([[-w, y + 0.006, z + 0.006], [-w * 0.5, y, z], [0, y - 0.004, z - 0.004], [w * 0.5, y, z], [w, y + 0.006, z + 0.006]], 0.018, { q: far ? 0.4 : 0.7, segs: 16, up: [0, s8, c5], tip: 0.6, head: 0.9, twist: 0 })); }
    for (const s of SIDE) chitin.push(sweep([[s * 0.03, 0.12, -0.06], [s * 0.09, 0.14, -0.2], [s * 0.11, 0.27, fz + 0.02], [s * 0.08, fy - 0.08, fz + 0.03], [s * 0.08, fy - 0.045, fz + 0.012]], (t) => 0.04 - 0.02 * t, { radial: far ? 4 : 5, segs: far ? 5 : 8, cap: true, q: 1, knot: 0.15 }));
    // the head's end of the spine forks: a knot, a crescent of hide well behind her hair, and the two horns that reach round to her temples
    const K = BACK[4]; bone.push(boneKnot([0, K[1] + 0.02, K[2]], 0.075, { q: far ? 0.3 : 0.45, seed: 23, sx: 1.3 }));
    if (!far) { sinew.push(ribBand([[-0.27, 1.2, 1.1], [-0.16, 1.21, 1.13], [0, 1.2, 1.14], [0.16, 1.21, 1.13], [0.27, 1.2, 1.1]], 0.075, { q: 0.7, k: 0.22, keel: 0, twist: 0, segs: 14, up: [0, 0.86, 0.5], width: (t) => 0.3 + 0.7 * Math.sin(Math.PI * t) }));
      for (const s of SIDE) bone.push(ribBand([[0, 1.24, 1.16], [s * 0.18, 1.25, 1.18], [s * 0.3, 1.21, 1.08]], 0.026, { q: 0.5, tip: 0.3, up: [0, 1, 0] })); }
    for (const s of SIDE) {
      const path = [[s * 0.03, K[1], K[2]], [s * 0.3, K[1] + 0.12, K[2] + 0.02], [s * 0.53, K[1] + 0.21, 0.9], [s * 0.53, HORN[1] + 0.06, 0.52], [s * HORN[0], HORN[1], HORN[2]]];
      bone.push(sweep(path, (t) => 0.044 - 0.03 * t, { q: Q, radial: 7, segs: 11, cap: true, knot: 0.25 }));
      if (!far) { chitin.push(boneKnot([s * HORN[0], HORN[1], HORN[2]], 0.026, { q: 0.4, seed: 40 + s })); sinew.push(tendonWrap(path, 0.03, 0.2, 0.042, { q: 0.3, turns: 2 }));
        for (let i = 0; i < 2; i++) { const z = 0.94 - i * 0.26; bone.push(ribBand([[s * 0.525, 1.585, z], [s * 0.6, 1.66, z + 0.04], [s * 0.62, 1.73, z + 0.12]], 0.02, { q: 0.4, tip: 0.05, up: [0, 0, 1] })); } }
    }
    // the shelf: a bone out of the keel, a dished plate with a low back
    bone.push(longBone([0.04, 0.1, -0.5], [0.62, 0.42, -0.5], { q: far ? 0.3 : 0.45, r: 0.034, seed: 3 }), longBone([0.62, 0.42, -0.5], [SHELF[0], SHELF[1] - 0.04, SHELF[2]], { q: far ? 0.3 : 0.45, r: 0.03, seed: 4, knobs: 1 }));
    if (!far) bone.push(boneKnot([0.62, 0.42, -0.5], 0.052, { q: 0.45, seed: 6 }));
    chitin.push(sweep([[SHELF[0], SHELF[1], SHELF[2] - 0.3], [SHELF[0], SHELF[1] - 0.012, SHELF[2]], [SHELF[0], SHELF[1], SHELF[2] + 0.4]], (t) => 0.15 + 0.03 * Math.sin(Math.PI * t), { q: Q, radial: 8, segs: 10, cap: true, up: [0, 1, 0], profile: (a) => [0.16 * Math.sin(a), Math.cos(a)] }));
    if (!far) for (let i = 0; i < 5; i++) { const z = SHELF[2] - 0.26 + i * 0.13; bone.push(ribBand([[SHELF[0] + 0.05, SHELF[1], z], [SHELF[0] + 0.16, SHELF[1] + 0.08, z], [SHELF[0] + 0.14, SHELF[1] + 0.24, z]], 0.02, { q: 0.4, segs: 8, up: [0, 0, 1] })); }
    // the seams: light along the rim's lip, in the spine's joints on the floor and on the horns (it goes out when the slab is not fed;
    // none on the stem: it would shine through the resin, over the drawing)
    if (!far) for (const s of SIDE) glow.push(sweep([-0.95, -0.45, 0.05, 0.6, 1.1].map((a) => { const [x, y] = edge(a); return inSlab(s * (x + 0.006), y, 0.034); }), 0.006, { radial: 3, segs: 4, q: 1 }), sweep(KEEL.slice(1).map((p) => [s * 0.07, p[1] + 0.012, p[2]]), 0.005, { radial: 3, segs: 4, q: 1 }),
      sweep([[s * 0.3, K[1] + 0.155, K[2] + 0.02], [s * 0.545, K[1] + 0.245, 0.9], [s * 0.55, HORN[1] + 0.085, 0.52], [s * HORN[0], HORN[1] + 0.014, HORN[2] - 0.005]], 0.004, { radial: 3, segs: 6, q: 1 }));
    return { base: far ? { bone, chitin } : { bone, chitin, sinew, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.slab = new THREE.Group(); v.slab.position.set(SLAB[0], SLAB[1], SLAB[2]); v.slab.rotation.x = TILT; v.grp.add(v.slab);
    const slabNear = D._nearGroup(v, v.slab);
    // the Looks: the seams' hue and the slab's light, each the machine's own until the player's cfg names another
    v.hue = rawCol(1, 1, 1); setHex(v.hue, HUE); v.light = rawCol(1, 1, 1); setHex(v.light, SLATE); v.cfgWas = null;
    v.gdv.uColor = v.hue; v.gdv.uI = 0;
    // the slab: pale clouded resin, nearly stone, lit from within by what is drawn on it
    v.paneDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.62, 0.66, 0.6), uAlpha: 1.6, uVeinC: rawCol(0.34, 0.4, 0.36), uVein: 0.3, uInnerC: v.light, uInner: 0, uSeed: dev.seed % 13 });
    v.slate = paneAndSlate(S.g.meyePane); D._own && D._own.push(v.slate.geo);
    const pane = D._mesh(v.slate.geo, S.m.membF, v.paneDv, v.slab);
    pane.renderOrder = 8; D._farGeo(v, pane, S.g.meyePaneFar);
    // the drawing: cut into the stone (a dark groove), and the light that stands in the cut (the same strokes, a hair above it)
    v.draw = drawing(); D._own && D._own.push(v.draw.geo);
    v.lineDv = { uLL: dev.u.uLL, uColor: v.light, uI: 0 };
    v.lines = D._inst(v.draw.geo, S.m.cryst, v.lineDv, 2, v.slab, true); v.lines.renderOrder = 11; v.lines.position.z = 0.036;
    const m4 = new THREE.Matrix4();
    v.lines.setMatrixAt(0, m4.makeTranslation(0.0055, -0.006, 0)); v.lines.setMatrixAt(1, m4.makeTranslation(0, 0, 0.004)); v.lines.instanceMatrix.needsUpdate = true;
    v.lines.instanceColor.array.set([0.02, 0.035, 0.03, 0.08, 0.09, 0.09]); v.lines.instanceColor.needsUpdate = true;
    // a glyph in each find's bed, the panel's own three: the lock's order is read off them
    v.signDv = { uColor: v.light, uI: 0 };
    v.signs = D._inst(S.g.meyeSign, S.m.glyph, v.signDv, 3, slabNear, true); v.signs.renderOrder = 12;
    const tok = findGlyphs();
    for (let i = 0; i < 3; i++) { v.signs.setMatrixAt(i, m4.makeTranslation(FRAG_AT[i][0] + (FRAG_AT[i][0] < 0 ? 0.065 : -0.065), FRAG_AT[i][1], 0.052)); v.signs.instanceColor.array[i * 3] = tok[i] / 255; v.signs.instanceColor.array[i * 3 + 1] = 0.4; }
    v.signs.instanceMatrix.needsUpdate = true;
    // the shelf's tools
    v.rack = toolRack(); D._own && D._own.push(v.rack.geo);
    v.toolMesh = D._mesh(v.rack.geo, S.m.metal, dev.u, near);
    // the whiskers: two fans of threads from the horns to her temples, and a long filament from each horn to the slab, its tip
    // where the line is being drawn (world space, near only)
    v.wh = D._flex(FAN * 2 + PENS, 6, 3, S.m.cart, dev.u, v.att);
    v.pt = []; for (let i = 0; i < 7; i++) v.pt.push(new THREE.Vector3());
    v.horn = SIDE.map((s) => new THREE.Vector3(s * HORN[0], HORN[1], HORN[2]));
    v.pen = [new THREE.Vector3(-0.2, -0.7, 0.05), new THREE.Vector3(0.2, -0.7, 0.05)];
    v.s = { des: 0.001, lift: 0.501, fade: 1.001, dim: 0.501, clock: 0.001, scratch: 0.001, tick: 0.001, bend: 0.001, rest: 0.001, k: 0.001, lk: 0.051, fadeK: 1.0011, on: 1, lines: 0, want: 0.001, tray: 0, knock: 0 };
    v.smear = 0; v.kind = 0; v.order = [-1, -1, -1]; v.stWas = null;
  },

  frame(D, dev, v, f) {
    if (v.stWas !== dev.st) take(dev, v);
    if (v.cfgWas !== dev.cfg) looks(dev, v);
    drawn(v, f); lights(dev, v, f);
    if (!f.full) return;
    signs(v, f); slate(v, f);
    pens(D, dev, v, f); whiskers(D, dev, v, f);
  },
};
const HEX7 = /^#[0-9a-f]{6}$/i;
const NONE = [];
export default KIND;

// ---- its voice: the slab's hum, and a dry scratching while a line creeps (2 to 4 strokes a second)
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 58 + dev.seed % 7; o2.type = 'triangle'; o2.frequency.value = 87.6 + dev.seed % 7; lp.type = 'lowpass'; lp.frequency.value = 220;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, next: 0, n: 0, nodes: [o, o2, lp, gain] };
  }
  const s = v ? v.s : null, S = dev.snd;
  S.gain.gain.setTargetAtTime(0.035 * k * (s ? s.dim : 0), c.currentTime, 0.4);
  if (s && s.knock) { s.knock = 0; const e = au.vol.effects; if (e > 0.01) au._burst(380, 0.09, 0.09 * k / e, 2); }          // (the slate comes to rest in its tray)
  if (s && s.scratch > 0.3 && f.t >= S.next) {
    S.n++; S.next = f.t + 0.27 + 0.2 * Math.abs(Math.sin(S.n * 2.3));
    const e = au.vol.effects;
    if (e > 0.01) au._burst(2600 + 500 * Math.sin(S.n * 1.7), 0.06, 0.04 * k * c01(dev.cfg && dev.cfg.scratch !== undefined ? dev.cfg.scratch : 0.5) / e, 4);
  }
}

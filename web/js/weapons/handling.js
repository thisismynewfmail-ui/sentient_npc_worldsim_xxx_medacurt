// What else people do with a weapon in their hands (third person): look it over, try its action, find its balance, sight along
// it, spin it on a finger, wipe it down, slap a club into the other palm, make a prod spit, crack a whip at the ground, clear
// a jam, show it to somebody, hold it out for them to take - or turn it over and over, look down the wrong end of it and
// shrug, when it is nothing they have ever seen the like of.  Which, and when, and why, is the server's (ai/handling.py: who
// they are, what they know of it, what has just happened); it sends the name, how far in they are and how long it takes.
//
// An act is a string of holds (holds.js), each at its moment (0..1 of the whole), the arms and the back easing from one to the
// next; what moves on the weapon meanwhile (R: reload.js's own names - rack, out, turn, open, drop), what is in the other hand
// (prop), what a thong does (lash), and what is heard or seen of it, at which moments (ev).
import * as THREE from 'three';
import { hold, clearHold, copyHold, mixHold, newHold, BODY, BOW, NOD, LOOK, COCK, SHR, TW, EYES, FEET, LX, LZ, RX, RZ, DROP } from './holds.js';
import { Strike } from './strikes.js';

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const bump = (u, a, b) => (u <= a || u >= b ? 0 : Math.sin((u - a) / (b - a) * Math.PI));
const TAU = Math.PI * 2;

// a key: {h: a hold by name to begin with, F, D, U, roll, spin, air, at, ay, L, Lp, pR, pL, b: {...}}
const E = 1;                                     // (the eyes on it)
const SEE = { eyes: E, nod: 0.02 };

// ---- acts written once for each sort of weapon that has them.  k: [[moment, key], ...]; more(u, o, C, A): what moves
// besides; R(u, r): the moving parts; ev: [[moment, sound, the anchor it comes from], ...]
const guns = (over) => ({
  // brought up, the action drawn and let go, a look inside
  check: { long: { k: [[0, { h: 'low' }], [0.16, { F: [3.6, 0.4, -5.2], D: [-0.42, 0.34, -0.84], roll: 0.55, L: 1.8, b: { eyes: E, tw: -0.12 } }], [0.72, { F: [3.6, 0.8, -5.0], D: [-0.42, 0.4, -0.82], roll: 0.7, L: 1.8, b: { eyes: E, cock: 0.12 } }], [0.9, { h: 'low' }], [1, { h: 'low' }]],
      R: (u, r) => { r.rack = smooth((u - 0.2) / 0.1) * (1 - smooth((u - 0.62) / 0.05)); }, ev: [[0.24, 'bolt'], [0.64, 'mag_in']] },
    pistol: { k: [[0, { h: 'low' }], [0.18, { F: [1.8, 1.6, -5.0], D: [-0.5, 0.42, -0.76], roll: 0.5, L: 2.6, b: { eyes: E } }], [0.74, { F: [1.8, 2.0, -4.9], D: [-0.56, 0.46, -0.7], roll: 0.75, L: 2.4, b: { eyes: E, cock: 0.12 } }], [0.92, { h: 'low' }], [1, { h: 'low' }]],
      R: (u, r) => { r.rack = smooth((u - 0.22) / 0.1) * (1 - smooth((u - 0.6) / 0.05)); }, ev: [[0.26, 'bolt'], [0.62, 'mag_in']] } },
  // a revolver's cylinder out, spun, snapped home
  spin: { pistol: { k: [[0, { h: 'low' }], [0.14, { F: [2.2, 1.6, -5.0], D: [-0.42, 0.5, -0.76], roll: 0.4, L: 1.6, b: { eyes: E } }], [0.7, { F: [2.2, 1.8, -4.9], D: [-0.42, 0.55, -0.72], roll: 0.5, L: 1.6, b: { eyes: E, cock: 0.1 } }], [0.8, { F: [3.2, 1.2, -5.0], D: [-0.2, 0.3, -0.93], roll: -0.35, b: { eyes: E } }], [1, { h: 'low' }]],
    R: (u, r) => { r.out = smooth((u - 0.14) / 0.08) * (1 - smooth((u - 0.72) / 0.05)); r.turn = smooth((u - 0.26) / 0.42) * TAU * 3; }, ev: [[0.17, 'mag_out'], [0.28, 'ratchet'], [0.76, 'snap']] } },
  // a double gun broken open and looked down
  breach: { long: { k: [[0, { h: 'low' }], [0.16, { F: [3.8, -0.4, -4.8], D: [-0.3, -0.25, -0.92], L: 'fore', b: { eyes: E, tw: -0.1 } }], [0.72, { F: [3.8, -0.2, -4.8], D: [-0.32, -0.15, -0.93], L: 'fore', b: { eyes: E, cock: 0.1, bow: 0.1 } }], [0.86, { F: [3.6, 0.6, -4.6], D: [-0.35, 0.2, -0.9], L: 'fore', b: { eyes: E } }], [1, { h: 'low' }]],
    R: (u, r) => { r.open = smooth((u - 0.16) / 0.12) * (1 - smooth((u - 0.74) / 0.05)); }, ev: [[0.18, 'bolt'], [0.78, 'snap']] } },
  // to the shoulder, along it, a slow sweep from one side to the other, down again
  sight: { long: { k: [[0, { h: 'low' }], [0.14, { h: 'aim', b: { tw: -0.55, look: 0.12 } }], [0.4, { h: 'aim', b: { tw: -0.22, look: 0.05 } }], [0.72, { h: 'aim', b: { tw: -0.86, look: 0.05 } }], [0.84, { h: 'aim', b: { tw: -0.6 } }], [1, { h: 'low' }]], ahead: 1 },
    pistol: { k: [[0, { h: 'low' }], [0.16, { h: 'aim', b: { tw: 0, cock: 0.12 } }], [0.42, { h: 'aim', b: { tw: 0.32, cock: 0.12 } }], [0.72, { h: 'aim', b: { tw: -0.34, cock: 0.12 } }], [0.84, { h: 'aim' }], [1, { h: 'low' }]], ahead: 1 } },
  // held up before them and turned to the light, one side and then the other
  admire: { long: { k: [[0, { h: 'low' }], [0.12, { F: [2.8, 1.2, -5.8], D: [-0.94, 0.22, -0.26], L: 'fore', b: SEE }], [0.36, { F: [2.8, 1.8, -6.0], D: [-0.93, 0.26, -0.24], roll: -0.85, L: 'fore', b: { eyes: E, cock: 0.16 } }], [0.62, { F: [2.8, 1.6, -5.8], D: [-0.93, 0.24, -0.26], roll: 0.95, L: 'fore', b: { eyes: E, cock: -0.14 } }], [0.82, { F: [3.2, 1.4, -5.6], D: [-0.72, 0.62, -0.3], L: 'fore', b: { eyes: E, nod: -0.05 } }], [1, { h: 'low' }]] },
    pistol: { k: [[0, { h: 'low' }], [0.14, { F: [2.2, 2.6, -6.0], D: [-0.93, 0.28, -0.22], b: SEE }], [0.38, { F: [2.2, 3.0, -6.2], D: [-0.9, 0.36, -0.22], roll: -0.9, b: { eyes: E, cock: 0.16 } }], [0.62, { F: [2.2, 2.8, -6.0], D: [-0.9, 0.3, -0.26], roll: 0.95, b: { eyes: E, cock: -0.14 } }], [0.84, { F: [3.2, 3.4, -5.8], D: [-0.5, 0.86, -0.1], b: { eyes: E } }], [1, { h: 'low' }]] } },
  // what is this?  Round it goes, upside down; shaken by the ear; stood on its nose to see what is under the butt, a hand at
  // the chin - or a small one held by the wrong part of it and looked down; a scratch of the head, a shrug
  puzzle: { long: { k: [[0, { h: 'low' }], [0.1, { F: [3.0, 0.4, -5.2], D: [-0.92, 0.1, -0.36], L: 'fore', b: SEE }], [0.23, { F: [2.8, 0.6, -5.4], D: [-0.93, 0.12, -0.32], roll: 2.7, L: 'fore', b: { eyes: E, cock: 0.3 } }], [0.32, { F: [2.6, 0.4, -5.4], D: [-0.9, 0.05, -0.42], roll: 0.4, L: 'fore', b: { eyes: E, cock: -0.25 } }],
      [0.43, { F: [6.2, 1.8, -3.6], D: [-0.22, 0.95, -0.22], L: null, b: { cock: 0.3, look: -0.2 } }], [0.53, { F: [6.2, 1.8, -3.6], D: [-0.22, 0.95, -0.22], L: null, b: { cock: 0.3, look: -0.2 } }],
      [0.65, { F: [3.6, 1.4, -6.2], D: [-0.34, -0.82, -0.46], roll: 0.3, L: 'at', Lp: [-0.9, 5.4, -6.2], pL: [-0.7, -1, -0.2], b: { eyes: 0.35, look: -0.3, nod: 0.2, cock: 0.2 } }], [0.75, { F: [3.6, 1.6, -6.2], D: [-0.34, -0.82, -0.46], roll: -0.4, L: 'at', Lp: [-0.9, 5.4, -6.2], pL: [-0.7, -1, -0.2], b: { eyes: 0.35, look: -0.3, nod: 0.24, cock: -0.2 } }],
      [0.83, { F: [4.2, -1.8, -4.4], D: [-0.5, -0.4, -0.77], L: 'at', Lp: [-2.6, 11.2, -1.4], pL: [-1, 0.4, 0.1], b: { eyes: 0.8, cock: -0.18 } }], [0.93, { F: [4.6, -2.2, -4.2], D: [-0.5, -0.4, -0.77], L: 'at', Lp: [-7.2, -0.8, -4.0], pL: [-0.6, -1, 0.4], b: { shr: 1, cock: 0.22 } }], [1, { h: 'low' }]],
      more: (u, o) => { if (u > 0.42 && u < 0.54) o.F.y += Math.sin(u * 420) * 0.5 * bump(u, 0.42, 0.54); if (u > 0.79 && u < 0.89) { o.Lp.x += Math.sin(u * 300) * 0.5; o.Lp.y += Math.cos(u * 300) * 0.3; } }, ev: [[0.45, 'rattle'], [0.49, 'rattle'], [0.71, 'thump']] },
    pistol: { k: [[0, { h: 'low' }], [0.1, { F: [2.2, 1.6, -5.2], D: [-0.88, 0.2, -0.42], b: SEE }], [0.24, { F: [2.0, 1.8, -5.3], D: [-0.9, 0.2, -0.36], roll: 2.8, L: 2.4, b: { eyes: E, cock: 0.3 } }], [0.36, { F: [1.8, 1.8, -5.6], D: [-0.8, 0.2, -0.56], roll: 0.4, L: 2.4, b: { eyes: E, cock: -0.24 } }],
      [0.47, { F: [2.2, -2.2, -6.2], D: [-0.14, 0.95, 0.2], at: 3, ay: 0.8, roll: 0.1, b: { eyes: E, nod: 0.3, bow: 0.14, cock: 0.14 } }], [0.58, { F: [2.2, -1.9, -6.2], D: [-0.12, 0.95, 0.24], at: 3, ay: 0.8, roll: -0.4, b: { eyes: E, nod: 0.34, bow: 0.16, cock: -0.16 } }], [0.67, { F: [6.6, 6.0, -3.0], D: [-0.2, 0.95, -0.25], b: { cock: 0.3, look: -0.25 } }], [0.76, { F: [6.6, 6.0, -3.0], D: [-0.2, 0.95, -0.25], b: { cock: 0.3, look: -0.25 } }],
      [0.83, { F: [5.4, -2.2, -4.2], D: [-0.2, -0.5, -0.84], L: 'at', Lp: [-2.6, 11.2, -1.4], pL: [-1, 0.4, 0.1], b: { eyes: 0.8, cock: -0.18 } }], [0.93, { F: [6.4, -0.6, -4.4], D: [-0.2, 0.2, -0.96], L: 'at', Lp: [-7.2, -0.6, -4.2], pL: [-0.6, -1, 0.4], b: { shr: 1, cock: 0.22 } }], [1, { h: 'low' }]],
      more: (u, o) => { if (u > 0.65 && u < 0.77) o.F.y += Math.sin(u * 420) * 0.45 * bump(u, 0.65, 0.77); if (u > 0.79 && u < 0.89) { o.Lp.x += Math.sin(u * 300) * 0.5; o.Lp.y += Math.cos(u * 300) * 0.3; } }, ev: [[0.69, 'rattle'], [0.73, 'rattle']] },
    heavy: { k: [[0, { h: 'hang' }], [0.2, { h: 'hang', roll: 0.35, b: { eyes: E, cock: 0.25, bow: 0.12 } }], [0.45, { h: 'hang', roll: -0.35, b: { eyes: E, cock: -0.25, bow: 0.12 } }], [0.7, { h: 'hang', b: { eyes: 0.4, bow: -0.2, sd: 0.1 } }], [0.86, { h: 'hang', b: { shr: 1, cock: 0.2 } }], [1, { h: 'hang' }]] } },
  // a rag along it, up and back
  polish: { long: { k: [[0, { h: 'low' }], [0.08, { F: [4.0, -1.0, -4.7], D: [-0.95, 0.24, -0.2], L: 2, b: { eyes: 0.9, bow: 0.04 } }], [0.5, { F: [4.0, -0.8, -4.7], D: [-0.95, 0.26, -0.18], roll: 0.5, L: 2, b: { eyes: 0.9, bow: 0.04 } }], [0.92, { F: [4.0, -1.0, -4.7], D: [-0.95, 0.24, -0.2], roll: -0.4, L: 2, b: { eyes: 0.9, bow: 0.04 } }], [1, { h: 'low' }]],
      more: (u, o, C) => { if (u > 0.1 && u < 0.92) { o.L = Math.min(C.M.f * 0.75, 3.4 + (C.M.f * 0.22) * (1 + Math.sin(u * 62))); } }, prop: (u) => (u > 0.07 && u < 0.94 ? 'cloth' : null), ev: [[0.2, 'wipe'], [0.4, 'wipe'], [0.6, 'wipe'], [0.8, 'wipe']] },
    pistol: { k: [[0, { h: 'low' }], [0.08, { F: [2.4, 0.4, -4.9], D: [-0.9, 0.36, -0.25], L: 2.4, b: { eyes: 0.95 } }], [0.5, { F: [2.4, 0.6, -4.9], D: [-0.9, 0.36, -0.25], roll: 0.6, L: 2.4, b: { eyes: 0.95 } }], [0.92, { F: [2.4, 0.4, -4.9], D: [-0.9, 0.36, -0.25], roll: -0.5, L: 2.4, b: { eyes: 0.95 } }], [1, { h: 'low' }]],
      more: (u, o, C) => { if (u > 0.1 && u < 0.92) o.L = 1.6 + (C.M.f * 0.3) * (1 + Math.sin(u * 62)); }, prop: (u) => (u > 0.07 && u < 0.94 ? 'cloth' : null), ev: [[0.2, 'wipe'], [0.4, 'wipe'], [0.6, 'wipe'], [0.8, 'wipe']] },
    heavy: { k: [[0, { h: 'hang' }], [1, { h: 'hang' }]] } },
  // laid across both palms, for somebody to see
  show: { long: { k: [[0, { h: 'low' }], [0.18, { F: [3.0, 0.4, -7.2], D: [-0.97, 0.12, -0.2], roll: 0.35, L: 'fore', b: { bow: 0.08, cock: 0.08 } }], [0.5, { F: [3.0, 0.8, -7.4], D: [-0.97, 0.12, -0.2], roll: -0.35, L: 'fore', b: { bow: 0.08, cock: -0.06 } }], [0.84, { F: [3.0, 0.6, -7.2], D: [-0.97, 0.14, -0.2], roll: 0.25, L: 'fore', b: { bow: 0.06, eyes: 0.5 } }], [1, { h: 'low' }]] },
    pistol: { k: [[0, { h: 'low' }], [0.18, { F: [1.6, 0.6, -7.0], D: [-0.95, 0.12, -0.3], roll: 0.5, L: 'at', Lp: [-0.9, -0.4, -6.8], b: { bow: 0.08, cock: 0.08 } }], [0.5, { F: [1.6, 1.0, -7.2], D: [-0.95, 0.14, -0.28], roll: -0.5, L: 'at', Lp: [-0.9, 0, -7.0], b: { bow: 0.08, cock: -0.06 } }], [0.84, { F: [1.6, 0.8, -7.0], D: [-0.95, 0.12, -0.3], roll: 0.4, L: 'at', Lp: [-0.9, -0.4, -6.8], b: { bow: 0.06, eyes: 0.5 } }], [1, { h: 'low' }]] },
    heavy: { k: [[0, { h: 'hang' }], [0.4, { h: 'hang', roll: 0.3, b: { bow: -0.14 } }], [1, { h: 'hang' }]] } },
  // held out for them to take: the muzzle up, or the grip first
  give: { long: { k: [[0, { h: 'low' }], [0.3, { F: [1.4, 1.2, -8.0], D: [-0.16, 0.97, 0.12], at: 3.6, ay: 0.9, L: null, b: { bow: 0.12, tw: 0.25 } }], [0.8, { F: [1.4, 1.4, -8.3], D: [-0.16, 0.97, 0.12], at: 3.6, ay: 0.9, L: null, b: { bow: 0.14, tw: 0.28 } }], [1, { h: 'low' }]] },
    pistol: { k: [[0, { h: 'low' }], [0.3, { F: [2.2, 1.4, -8.0], D: [0.12, 0.1, 0.98], at: 3.4, ay: 1.6, L: null, b: { bow: 0.12, tw: 0.25 } }], [0.8, { F: [2.2, 1.6, -8.3], D: [0.12, 0.1, 0.98], at: 3.4, ay: 1.6, L: null, b: { bow: 0.14, tw: 0.28 } }], [1, { h: 'low' }]] },
    heavy: { k: [[0, { h: 'hang' }], [0.4, { h: 'hang', b: { bow: 0.2 } }], [1, { h: 'hang' }]] } },
  // stuck: tipped over, the action wrenched back and back again, a slap from below
  jam: { long: { k: [[0, { h: 'low' }], [0.1, { F: [3.8, 0.2, -4.8], D: [-0.32, 0.18, -0.93], roll: 0.85, L: 1.8, b: { eyes: E, tw: -0.2 } }], [0.62, { F: [3.8, 0.4, -4.8], D: [-0.32, 0.22, -0.92], roll: 0.95, L: 1.8, b: { eyes: E, tw: -0.2 } }], [0.72, { F: [3.8, 0.2, -4.8], D: [-0.3, 0.24, -0.92], roll: 0.2, L: 'at', Lp: [1.6, -4.2, -5.2], b: { eyes: E } }], [0.8, { F: [3.8, 0.9, -4.8], D: [-0.3, 0.3, -0.9], roll: 0.2, L: 'at', Lp: [1.7, -1.9, -5.6], b: { eyes: E } }], [1, { h: 'low' }]],
      R: (u, r) => { r.rack = Math.max(bump(u, 0.12, 0.26), bump(u, 0.3, 0.44), bump(u, 0.46, 0.62), bump(u, 0.84, 0.94)); }, more: (u, o) => { const k = Math.max(bump(u, 0.12, 0.26), bump(u, 0.3, 0.44), bump(u, 0.46, 0.62)); o.F.x += Math.sin(u * 190) * 0.18 * k; o.F.z += k * 0.5; }, ev: [[0.16, 'jam'], [0.34, 'jam'], [0.5, 'bolt'], [0.79, 'mag_in'], [0.88, 'bolt']] },
    pistol: { k: [[0, { h: 'low' }], [0.1, { F: [2.2, 1.0, -4.9], D: [-0.42, 0.3, -0.86], roll: 0.8, L: 2.4, b: { eyes: E } }], [0.62, { F: [2.2, 1.2, -4.9], D: [-0.42, 0.34, -0.84], roll: 0.95, L: 2.4, b: { eyes: E } }], [0.72, { F: [2.6, 1.2, -4.9], D: [-0.3, 0.35, -0.89], L: 'at', Lp: [1.6, -3.4, -4.4], b: { eyes: E } }], [0.8, { F: [2.6, 1.8, -4.9], D: [-0.3, 0.4, -0.87], L: 'at', Lp: [2.2, -0.9, -4.7], b: { eyes: E } }], [1, { h: 'low' }]],
      R: (u, r) => { r.rack = Math.max(bump(u, 0.12, 0.26), bump(u, 0.3, 0.44), bump(u, 0.46, 0.62), bump(u, 0.84, 0.94)); }, more: (u, o) => { const k = Math.max(bump(u, 0.12, 0.26), bump(u, 0.3, 0.44), bump(u, 0.46, 0.62)); o.F.x += Math.sin(u * 190) * 0.18 * k; o.F.z += k * 0.5; }, ev: [[0.16, 'jam'], [0.34, 'jam'], [0.5, 'bolt'], [0.79, 'mag_in'], [0.88, 'bolt']] },
    heavy: { k: [[0, { h: 'hang' }], [0.3, { h: 'hang', roll: 0.3, b: { eyes: E, bow: 0.12 } }], [0.7, { h: 'hang', roll: -0.1, b: { eyes: E, bow: 0.12 } }], [1, { h: 'hang' }]], more: (u, o) => { o.F.y += Math.sin(u * 90) * 0.35 * bump(u, 0.2, 0.8); }, ev: [[0.3, 'jam'], [0.6, 'jam'], [0.85, 'bolt']] } },
  // it clicks: nothing in it.  They look at it as if it had let them down
  dry: { long: { k: [[0, { h: 'aim' }], [0.12, { h: 'aim', b: { bow: 0.14 } }], [0.4, { F: [3.8, 0.0, -5.0], D: [-0.4, 0.05, -0.92], roll: 0.5, L: 'fore', b: { eyes: E } }], [0.8, { F: [3.8, 0.2, -5.0], D: [-0.4, 0.1, -0.9], roll: 0.7, L: 'fore', b: { eyes: E, cock: 0.12 } }], [1, { h: 'low' }]], ev: [[0.05, 'dry'], [0.2, 'dry']] },
    pistol: { k: [[0, { h: 'aim' }], [0.12, { h: 'aim' }], [0.4, { F: [2.4, 1.6, -5.4], D: [-0.45, 0.2, -0.87], roll: 0.6, b: { eyes: E } }], [0.8, { F: [2.4, 1.6, -5.4], D: [-0.45, 0.24, -0.85], roll: 0.8, b: { eyes: E, cock: 0.12 } }], [1, { h: 'low' }]], ev: [[0.05, 'dry'], [0.2, 'dry']] },
    heavy: { k: [[0, { h: 'aim' }], [0.5, { h: 'hang', b: { eyes: E } }], [1, { h: 'hang' }]], ev: [[0.05, 'dry'], [0.2, 'dry']] } },
  // worked, loudly, with it already on somebody: there will not be a second warning
  rack: { long: { k: [[0, { h: 'aim' }], [1, { h: 'aim' }]], R: (u, r) => { r.rack = bump(u, 0.15, 0.7); }, more: (u, o) => { const k = bump(u, 0.1, 0.75); o.F.y += k * 0.8; o.D.y += k * 0.16; o.D.normalize(); if (typeof o.L !== 'number') o.F.z += k * 0.3; }, ev: [[0.18, 'pump']] },
    pistol: { k: [[0, { h: 'aim' }], [0.3, { h: 'aim', L: 2.6 }], [0.7, { h: 'aim', L: 0.8 }], [1, { h: 'aim' }]], R: (u, r) => { r.rack = bump(u, 0.3, 0.75); }, ev: [[0.34, 'bolt'], [0.7, 'mag_in']] },
    heavy: { k: [[0, { h: 'aim' }], [1, { h: 'aim' }]], spool: (u) => bump(u, 0, 1), ev: [[0.02, 'spinup']] } },
  // held up over the head: it is over, or they want it seen
  aloft: { long: { k: [[0, { h: 'low' }], [0.25, { F: [6.4, 12.2, -1.6], D: [-0.2, 0.95, -0.2], at: 1.5, L: null, b: { nod: -0.16, bow: -0.08 } }], [0.8, { F: [6.4, 12.4, -1.4], D: [-0.2, 0.95, -0.2], at: 1.5, L: null, b: { nod: -0.18, bow: -0.08 } }], [1, { h: 'low' }]], more: (u, o) => { o.F.y += Math.sin(u * 26) * 0.7 * bump(u, 0.2, 0.85); } },
    pistol: { k: [[0, { h: 'low' }], [0.25, { F: [6.6, 12.6, -1.6], D: [0, 0.98, -0.15], b: { nod: -0.16, bow: -0.08 } }], [0.8, { F: [6.6, 12.8, -1.4], D: [0, 0.98, -0.15], b: { nod: -0.18, bow: -0.08 } }], [1, { h: 'low' }]], more: (u, o) => { o.F.y += Math.sin(u * 26) * 0.6 * bump(u, 0.2, 0.85); } },
    heavy: { k: [[0, { h: 'hang' }], [0.3, { h: 'aim', D: [0, 0.6, -0.8], b: { bow: -0.2 } }], [0.8, { h: 'aim', D: [0, 0.65, -0.76], b: { bow: -0.2 } }], [1, { h: 'hang' }]], more: (u, o, C) => { if (C.k < 1) { const q = Math.min(1, 3 * bump(u, 0.02, 0.98)); o.D.y -= 0.5 * q; o.D.normalize(); o.F.z -= 0.6 * q; o.F.y += 0.8 * q; } } } },
  // round and round on a finger, and still in the hand when it stops
  twirl: { pistol: { k: [[0, { h: 'low' }], [0.12, { F: [5.6, -0.6, -4.8], D: [-0.05, 0.05, -1], b: { eyes: 0.3 } }], [0.72, { F: [5.6, 0.2, -4.8], D: [-0.05, 0.05, -1], spin: TAU * 3, b: { eyes: 0.2, cock: 0.1 } }], [0.86, { F: [5.8, 2.6, -4.4], D: [-0.05, 0.75, -0.66], spin: TAU * 3, b: { nod: -0.05 } }], [1, { h: 'low', spin: TAU * 3 }]], ev: [[0.2, 'whirl'], [0.38, 'whirl'], [0.56, 'whirl'], [0.74, 'snap']] } },
  // the smoke blown off the end of it
  blow: { pistol: { k: [[0, { h: 'low' }], [0.3, { F: [1.8, 2.2, -5.6], D: [-0.22, 0.96, 0.12], b: { nod: 0.12, bow: 0.04 } }], [0.75, { F: [1.8, 2.4, -5.4], D: [-0.22, 0.96, 0.12], b: { nod: 0.14, bow: 0.04 } }], [1, { h: 'low' }]], ev: [[0.45, 'puff', 'muzzle']] } },
  ...over,
});

const blades = {
  // its weight in the hand
  heft: { any: { k: [[0, { h: 'side' }], [0.18, { F: [5.4, -1.8, -4.8], D: [-0.35, 0.28, -0.9], b: SEE }], [0.82, { F: [5.4, -1.6, -4.9], D: [-0.35, 0.34, -0.87], b: { eyes: E, cock: 0.1 } }], [1, { h: 'side' }]], more: (u, o) => { const k = bump(u, 0.16, 0.86), q = Math.sin(u * 34); o.F.y += q * 0.7 * k; o.D.y += q * 0.12 * k; o.D.normalize(); } } },
  // the edge of it, along the thumb
  edge: { any: { k: [[0, { h: 'side' }], [0.16, { F: [4.6, 1.0, -5.0], D: [-0.94, 0.26, -0.22], U: [0, 0.5, 0.85], L: 1.8, b: { eyes: E, cock: 0.1 } }], [0.84, { F: [4.6, 1.2, -5.0], D: [-0.94, 0.28, -0.2], U: [0, 0.5, 0.85], L: 3, b: { eyes: E, cock: 0.16 } }], [1, { h: 'side' }]], more: (u, o, C) => { if (u > 0.14 && u < 0.86) o.L = 2 + smooth((u - 0.2) / 0.6) * Math.max(1, C.M.f * 0.86 - 2.4); }, ev: [[0.62, 'ring']] } },
  // held up before the face and turned
  admire: { any: { k: [[0, { h: 'side' }], [0.16, { F: [2.6, 0.2, -5.6], D: [-0.12, 0.98, -0.12], b: { eyes: E, nod: -0.1 } }], [0.4, { F: [2.6, 0.6, -5.8], D: [-0.12, 0.98, -0.12], roll: 1.4, b: { eyes: 0.8, nod: -0.15, cock: 0.14 } }], [0.62, { F: [2.8, 0.6, -5.8], D: [-0.3, 0.94, -0.15], roll: -0.3, b: { eyes: 0.8, nod: -0.15, cock: -0.14 } }], [0.84, { F: [4.6, 0.2, -5.4], D: [-0.7, 0.6, -0.38], b: SEE }], [1, { h: 'side' }]], ev: [[0.42, 'ring']] } },
  // a turn of the wrist, and another: showing off, or only for the feel of it
  flourish: { any: { k: [[0, { h: 'side' }], [0.14, { F: [6.6, 0.2, -4.6], D: [-0.1, 0.3, -0.95], b: { tw: 0.1 } }], [0.5, { F: [6.0, 0.8, -5.0], D: [-0.1, 0.3, -0.95], spin: -TAU, b: { tw: 0.15 } }], [0.8, { F: [6.6, 1.2, -4.6], D: [-0.1, 0.3, -0.95], spin: -TAU * 2, b: { tw: 0.05 } }], [1, { h: 'side', spin: -TAU * 2 }]], ev: [[0.24, 'whirl'], [0.44, 'whirl'], [0.62, 'whirl']] } },
  // up into the air, over, and caught
  toss: { any: { k: [[0, { h: 'side' }], [0.2, { F: [6.8, -1.8, -5.0], D: [0.05, 0.35, -0.94], b: { eyes: 0.6 } }], [0.32, { F: [6.8, 0.2, -5.2], D: [0.05, 0.35, -0.94], b: { eyes: 0.8 } }], [0.74, { F: [6.8, -0.6, -5.2], D: [0.05, 0.35, -0.94], spin: TAU * 2, b: { eyes: 0.8 } }], [0.82, { F: [6.8, -1.8, -5.0], D: [0.05, 0.3, -0.95], spin: TAU * 2, b: { eyes: 0.4 } }], [1, { h: 'side', spin: TAU * 2 }]],
    more: (u, o) => { if (u > 0.32 && u < 0.74) { const q = (u - 0.32) / 0.42; o.air = 4 * q * (1 - q) * 8.5; o.spin = q * TAU * 2; } }, ev: [[0.33, 'whirl'], [0.75, 'smack']] } },
  // wiped clean
  wipe: { any: { k: [[0, { h: 'side' }], [0.14, { F: [4.6, -0.6, -4.8], D: [-0.93, 0.24, -0.28], L: 1.6, b: { eyes: 0.9 } }], [0.86, { F: [4.6, -0.4, -4.8], D: [-0.93, 0.24, -0.28], roll: 1.5, L: 1.6, b: { eyes: 0.9 } }], [1, { h: 'side' }]], more: (u, o, C) => { if (u > 0.14 && u < 0.88) { const q = ((u - 0.14) / 0.74 * 3) % 1; o.L = 1.8 + (q < 0.7 ? smooth(q / 0.7) : 1 - smooth((q - 0.7) / 0.3)) * (C.M.f * 0.84 - 1.8); } }, prop: (u) => (u > 0.12 && u < 0.92 ? 'cloth' : null), ev: [[0.16, 'wipe'], [0.42, 'wipe'], [0.66, 'wipe']] } },
  // levelled at somebody: you
  point: { any: { k: [[0, { h: 'guard' }], [0.25, { F: [6.4, 3.4, -8.4], aim: 1, b: { tw: 0.28, bow: 0.08 } }], [0.85, { F: [6.4, 3.6, -8.4], aim: 1, b: { tw: 0.3, bow: 0.1 } }], [1, { h: 'guard' }]], more: (u, o) => { o.F.y += Math.sin(u * 21) * 0.4 * bump(u, 0.3, 0.8); } } },
  // slapped into the other palm, and again
  palm: { any: { k: [[0, { h: 'side' }], [0.12, { F: [3.7, -1.4, -4.9], D: [-0.97, 0.16, -0.2], L: 'at', Lp: [-3.6, -1.6, -5.2] }], [0.92, { F: [3.7, -1.4, -4.9], D: [-0.97, 0.16, -0.2], L: 'at', Lp: [-3.6, -1.6, -5.2] }], [1, { h: 'side' }]],
    more: (u, o, C, A) => { if (u < 0.12 || u > 0.92) return; const q = (u - 0.12) / 0.8 * A.beats % 1, k = q < 0.72 ? smooth(q / 0.6) : 1 - (q - 0.72) / 0.28; o.D.y += k * 0.75; o.D.normalize(); o.Lp.y -= q > 0.98 ? 0.3 : 0; }, beats: 4, beat: 'smack' } },
  // laid across both hands; its handle toward them
  show: { any: { k: [[0, { h: 'side' }], [0.18, { F: [3.6, 0.2, -7.0], D: [-0.96, 0.12, -0.24], L: 4.6, b: { bow: 0.08, cock: 0.08 } }], [0.5, { F: [3.6, 0.6, -7.2], D: [-0.96, 0.14, -0.24], roll: 1.0, L: 4.6, b: { bow: 0.08, cock: -0.06 } }], [0.84, { F: [3.6, 0.4, -7.0], D: [-0.96, 0.12, -0.24], L: 4.6, b: { bow: 0.06, eyes: 0.5 } }], [1, { h: 'side' }]] } },
  give: { any: { k: [[0, { h: 'side' }], [0.3, { F: [2.4, 1.0, -8.0], D: [0.3, -0.25, 0.92], at: 3.4, b: { bow: 0.12, tw: 0.25 } }], [0.8, { F: [2.4, 1.2, -8.3], D: [0.3, -0.25, 0.92], at: 3.4, b: { bow: 0.14, tw: 0.28 } }], [1, { h: 'side' }]] } },
  aloft: { any: { k: [[0, { h: 'side' }], [0.25, { F: [6.4, 12.2, -1.6], D: [-0.12, 0.98, -0.12], b: { nod: -0.16, bow: -0.08 } }], [0.8, { F: [6.4, 12.5, -1.4], D: [-0.12, 0.98, -0.12], b: { nod: -0.18, bow: -0.08 } }], [1, { h: 'side' }]], more: (u, o) => { o.F.y += Math.sin(u * 26) * 0.7 * bump(u, 0.2, 0.85); } } },
  puzzle: { any: { k: [[0, { h: 'side' }], [0.15, { F: [4.0, 0.6, -5.4], D: [-0.9, 0.3, -0.3], L: 4, b: SEE }], [0.4, { F: [4.0, 0.8, -5.4], D: [-0.9, 0.3, -0.3], roll: 2.6, L: 4, b: { eyes: E, cock: 0.3 } }], [0.62, { F: [3.6, 1.0, -5.4], D: [-0.9, 0.2, -0.38], roll: 0.2, L: 4, b: { eyes: E, cock: -0.26 } }], [0.82, { F: [5.6, -1.4, -4.6], D: [-0.3, 0.3, -0.9], L: 'at', Lp: [-7.2, -0.8, -4.0], pL: [-0.6, -1, 0.4], b: { shr: 1, cock: 0.2 } }], [1, { h: 'side' }]] } },
};
const spear = {
  // its butt struck on the ground, three times: stand back
  stamp: { any: { k: [[0, { h: 'stand' }], [1, { h: 'stand' }]], more: (u, o, C, A) => { const q = u * A.beats % 1; o.F.y += (q < 0.6 ? smooth(q / 0.5) : 1 - smooth((q - 0.6) / 0.16)) * 2.6; }, beats: 3, beat: 'thump', off: 0.76 } },
  // turned end over end before them, hand to hand
  twirl: { any: { k: [[0, { h: 'stand' }], [0.14, { F: [2.4, 0.4, -6.0], D: [0.1, 0.99, 0], at: 1, L: 3.6, b: { bow: 0.02 } }], [0.74, { F: [2.4, 0.6, -6.2], D: [0.1, 0.99, 0], at: 1, spin: -TAU * 2, L: null, b: { bow: 0.02 } }], [0.88, { h: 'stand', spin: -TAU * 2 }], [1, { h: 'stand', spin: -TAU * 2 }]], ev: [[0.2, 'whirl'], [0.36, 'whirl'], [0.52, 'whirl'], [0.68, 'whirl'], [0.9, 'thump']] } },
  edge: { any: { k: [[0, { h: 'stand' }], [0.2, { F: [4.4, -0.6, -5.2], D: [-0.7, 0.66, -0.3], at: 3, L: 8, b: { eyes: E, nod: -0.2 } }], [0.82, { F: [4.4, -0.6, -5.2], D: [-0.7, 0.66, -0.3], at: 3, L: 9, roll: 0.7, b: { eyes: E, nod: -0.2, cock: 0.14 } }], [1, { h: 'stand' }]] } },
  heft: { any: { k: [[0, { h: 'stand' }], [0.2, { F: [6.4, 4.8, -1.6], D: [-0.04, 0.05, -1], at: 1.5, b: { eyes: 0.4 } }], [0.82, { F: [6.4, 5.0, -1.4], D: [-0.04, 0.05, -1], at: 1.5, b: { eyes: 0.4, cock: 0.1 } }], [1, { h: 'stand' }]], more: (u, o) => { o.F.y += Math.sin(u * 34) * 0.7 * bump(u, 0.16, 0.86); } } },
  point: { any: { k: [[0, { h: 'guard' }], [1, { h: 'guard' }]], more: (u, o) => { o.F.z -= bump(u % 0.5, 0.05, 0.4) * 1.6; } } },
};
const whip = {
  // out over the ground and cracked, for the sound of it
  crack: { any: { k: [[0, { h: 'side' }], [0.34, { F: [7.8, 9.8, 2.4], D: [0.2, 0.5, 0.84], b: { tw: -0.4, bow: -0.08 } }], [0.5, { F: [5.6, 1.2, -6.8], D: [-0.05, -0.5, -0.86], b: { tw: 0.25, bow: 0.2 } }], [0.78, { F: [5.8, -1.4, -5.4], D: [-0.05, -0.62, -0.78], b: { tw: 0.15, bow: 0.12 } }], [1, { h: 'side' }]], lash: (u) => clamp(u * 1.15), ev: [[0.46, 'whip'], [0.56, 'lashdust']] } },
  // the thong run through the other hand
  coil: { any: { k: [[0, { h: 'side' }], [0.16, { F: [3.6, -0.6, -5.2], D: [-0.5, 0.4, -0.76], L: 'at', Lp: [-1.4, -2.4, -5.4], b: { eyes: 0.8 } }], [0.86, { F: [3.6, -0.4, -5.2], D: [-0.5, 0.4, -0.76], L: 'at', Lp: [-1.4, -2.0, -5.4], b: { eyes: 0.8 } }], [1, { h: 'side' }]], more: (u, o) => { const q = Math.sin(u * 30) * bump(u, 0.12, 0.9); o.Lp.y += q * 1.6; o.Lp.x += Math.cos(u * 30) * 1.0 * bump(u, 0.12, 0.9); } } },
};
const prod = {
  // held up, and let off: blue light on their face
  crackle: { any: { k: [[0, { h: 'side' }], [0.2, { F: [4.6, 0.8, -5.6], D: [-0.45, 0.8, -0.4], b: { eyes: E, nod: -0.08 } }], [0.8, { F: [4.6, 1.0, -5.6], D: [-0.45, 0.82, -0.36], b: { eyes: E, nod: -0.08, cock: 0.12 } }], [1, { h: 'side' }]], eye: 9, more: (u, o) => { const k = bump(u, 0.28, 0.42) + bump(u, 0.52, 0.74); o.F.x += Math.sin(u * 400) * 0.08 * k; }, ev: [[0.3, 'spit', 'prongA'], [0.54, 'spit', 'prongA'], [0.63, 'spit', 'prongA']] } },
  // jumps out of their skin when it does
  startle: { any: { k: [[0, { h: 'side' }], [0.22, { F: [4.4, 0.4, -5.6], D: [-0.6, 0.6, -0.52], L: 6, b: { eyes: E, cock: 0.2 } }], [0.42, { F: [4.4, 0.6, -5.6], D: [-0.6, 0.62, -0.5], L: 6, b: { eyes: E, cock: -0.16 } }], [0.47, { F: [8.0, 1.0, -7.4], D: [0.1, 0.4, -0.9], L: 'at', Lp: [-5.4, 5.6, -5.4], b: { bow: -0.3, look: 0.4, shr: 1, nod: -0.1 } }], [0.72, { F: [8.0, 0.4, -7.2], D: [0.1, 0.3, -0.95], L: 'at', Lp: [-3.4, 3.2, -4.6], b: { bow: -0.18, shr: 0.6 } }], [1, { h: 'side' }]], eye: 9, ev: [[0.45, 'spit', 'prongA']] } },
  // tapped against the palm - not that end of it - and pointed
  point: { any: { k: [[0, { h: 'guard' }], [0.25, { F: [6.4, 2.6, -8.2], aim: 1, b: { tw: 0.3, bow: 0.1 } }], [0.85, { F: [6.4, 2.8, -8.2], aim: 1, b: { tw: 0.3, bow: 0.12 } }], [1, { h: 'guard' }]], ev: [[0.42, 'spit', 'prongA'], [0.66, 'spit', 'prongA']] } },
};
const GUNS = guns({});

const pick = (T, name, kind) => { const a = T[name]; return a ? a.any || a[kind] || null : null; };
// the act of that name for a weapon of that kind, or the nearest thing there is to it
export function actFor(name, kind) {
  if (kind === 'long' || kind === 'pistol' || kind === 'pistol2' || kind === 'heavy') {
    const k2 = kind === 'pistol2' ? 'long' : kind;
    return pick(GUNS, name, k2) || pick(GUNS, name, 'pistol') && null || pick(GUNS, 'check', k2) || pick(GUNS, 'puzzle', k2);
  }
  return (kind === 'spear' && pick(spear, name)) || (kind === 'whip' && pick(whip, name)) || (kind === 'prod' && pick(prod, name)) || pick(blades, name) || blades.heft.any;
}
// every act there is for that kind (tests; the pose sheets)
export function actsOf(kind) {
  if (kind === 'long' || kind === 'pistol' || kind === 'pistol2' || kind === 'heavy') return Object.keys(GUNS).filter((n) => pick(GUNS, n, kind === 'pistol2' ? 'long' : kind));
  const o = new Set([...Object.keys(blades), 'practice']);
  if (kind === 'spear') for (const n of Object.keys(spear)) o.add(n); if (kind === 'whip') { for (const n of Object.keys(whip)) o.add(n); for (const n of ['edge', 'toss', 'flourish', 'palm', 'wipe']) o.delete(n); } if (kind === 'prod') for (const n of Object.keys(prod)) o.add(n);
  return [...o];
}

// a few blows at nobody
const PRACTICE = { knife: ['stab', 'cut', 'hook'], sword: ['cut', 'back', 'over'], great: ['side', 'back', 'two'], chop: ['cut', 'back', 'over'], club: ['over', 'cut', 'back'], axe: ['two', 'side'], spear: ['thrust', 'thrust', 'high'], whip: ['crackside', 'crack'], prod: ['jab', 'lunge'] };

const _H = [newHold(), newHold()];
export class Act {
  // name; dur (s); kind (holds.js); spec; v: a number of its own (0..1), sent with it
  constructor(name, dur, kind, spec, v, seed) {
    this.name = name; this.dur = Math.max(0.2, dur || 1.5); this.kind = kind; this.t = 0; this.v = v || 0; this.server = false;
    this.practice = name === 'practice' && PRACTICE[kind] ? PRACTICE[kind] : null;
    this.P = this.practice ? { k: [] } : actFor(name, kind); this.R = this.P.R ? {} : null; this.eye = this.P.eye; this.prop = undefined; this.lash = null; this.beats = this.P.beats || 1; this.spool = 0;
    if (this.P.prop) this.prop = null;
    this.S = null; this.si = -1; void spec; void seed;
  }
  step(dt, say, arms) {
    const u0 = this.t / this.dur; this.t += dt; const u = this.t / this.dur, P = this.P;
    if (P.ev) for (const [at, k, a] of P.ev) if (u0 < at && u >= at) say(k, a);
    if (P.beat) for (let i = 1; i <= this.beats; i++) { const at = P.k.length > 2 ? 0.12 + 0.8 * i / this.beats : (i - 1 + (P.off || 0.99)) / this.beats; if (u0 < at && u >= at) say(P.beat); }
    if (P.R) P.R(clamp(u), this.R);
    if (P.prop) this.prop = P.prop(clamp(u));
    this.lash = P.lash ? P.lash(clamp(u)) : null;
    if (this.practice) this._practice(dt, say, arms);
  }
  // (each is a blow like any other, from however they are standing; after it they go back on guard: npcweapon.js _which)
  _practice(dt, say, arms) {
    const L = this.practice, each = (this.dur - 0.36) / L.length, i = Math.min(L.length - 1, Math.floor((this.t - 0.36) / each));
    if (i < 0) return;                                                                      // (on guard first)
    if (i !== this.si) { this.si = i; this.S = new Strike(L[i], each * 0.42, this.kind); this.S.from = arms._asHold(newHold()); }
    const S = this.S; if (S.done) { this.lash = null; return; } S.step(dt);
    if (S.go < 0 && S.t >= S.tw) { S.strike(false); say(this.kind === 'whip' ? 'whip' : this.kind === 'prod' ? 'swing' : 'swing'); }
    this.lash = S.P.whip ? S.phase() : null;
  }
  // where everything is, into o
  at(o, C, arms) {
    const u = clamp(this.t / this.dur), P = this.P;
    if (this.practice) {
      const S = this.S;
      return S && !S.done ? S.at(o, S.from, arms.at, C) : hold(o, this.kind, 'guard', { ...C, aim: null });
    }
    const Ks = P.k; let i = 0;
    while (i < Ks.length - 2 && u > Ks[i + 1][0]) i++;
    const a = Ks[i], b = Ks[i + 1];
    this._key(_H[0], a[1], C, P); this._key(_H[1], b[1], C, P);
    mixHold(_H[0], _H[1], smooth((u - a[0]) / Math.max(1e-3, b[0] - a[0])), o);
    if (P.more) P.more(u, o, C, this);
    if (o.b[FEET] < 0.01 && !C.move) { o.b[FEET] = 0.6; o.b[LX] = -2.3; o.b[LZ] = -0.5; o.b[RX] = 2.4; o.b[RZ] = 0.6; o.b[DROP] = 0.1; }
    if (C.move) o.b[FEET] = 0;
    void arms;
    return o;
  }
  _key(o, q, C, P) {
    if (q.h) { hold(o, this.kind, q.h, P.ahead ? { ...C, aim: this._ahead(C, q) } : C); if (q.h === 'aim' && P.ahead) o.L = o.L; } else { clearHold(o); o.pR.set(1, -0.8, 0.3); o.pL.set(-1, -0.8, 0.2); }
    if (q.F) { o.w = 1; o.lv = 1; o.F.set(q.F[0], q.F[1], q.F[2] - (q.F[2] < -3 ? (C.cD - 4) / 2 + C.bu * 0.55 : 0)); }
    if (q.D) o.D.set(q.D[0], q.D[1], q.D[2]).normalize();
    if (q.aim) { if (C.aim) o.D.copy(C.aim).sub(o.F).normalize(); else o.D.set(-0.25, 0.05, -0.97).normalize(); }
    if (q.U) o.U.set(q.U[0], q.U[1], q.U[2]);
    if (q.roll !== undefined) o.roll = q.roll; if (q.spin !== undefined) o.spin = q.spin; if (q.air !== undefined) o.air = q.air; if (q.at !== undefined) o.at = q.at; if (q.ay !== undefined) o.ay = q.ay;
    if (q.L !== undefined) o.L = q.L === 'fore' && !(this.kind === 'long' || this.kind === 'pistol2' || this.kind === 'pistol' || this.kind === 'heavy') ? 4 : q.L;
    if (q.Lp) o.Lp.set(q.Lp[0], q.Lp[1], q.Lp[2] - (q.Lp[2] < -3 ? C.bu * 0.55 : 0));
    if (q.pR) o.pR.set(q.pR[0], q.pR[1], q.pR[2]); if (q.pL) o.pL.set(q.pL[0], q.pL[1], q.pL[2]);
    if (q.b) for (const k in q.b) o.b[BODY[k]] = q.b[k];
    return o;
  }
  // straight ahead of them, however the shoulders are turned (the shoulders turn it from side to side)
  _ahead(C, q) { const t = 0.55 * (this.kind === 'long' ? -1 : 0); void q; return (this._a || (this._a = new THREE.Vector3())).set(Math.sin(t) * 60 * 1, C.cH - 1.6, -Math.cos(t) * 60); }
}
void BOW; void NOD; void LOOK; void COCK; void SHR; void TW; void EYES;

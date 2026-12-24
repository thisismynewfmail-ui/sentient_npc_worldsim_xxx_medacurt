// Blows as people strike them (third person): each kind of weapon has several, and each is a wind-up, the way in to the very
// place it lands on whoever is struck, and what the weapon does then - a blade goes on through, a club bounces off, a point
// stops at the skin and is drawn back out, an axe sticks and is wrenched free - with the whole body in it: the step in, the
// turn of the shoulders, the head following it.  One that misses goes on past, and takes them with it.
//
//   cut      right to left and down          back     the backhand: left to right
//   over     straight down over the head      rise     up from low on the right
//   low      at the legs                      stab     the point driven in at the height it is wanted
//   hook     a stab round the side            ice      a stab down from overhead, the point below the fist
//   two      an axe or a long sword: down with both arms        side    ... round into the ribs
//   thrust   a spear in both hands            high     ... in one, over the shoulder
//   jab      a prod or a baton: in and out again fast            lunge   ... from as far as they can reach
//   crack    a whip, over the shoulder        crackside, cracklow   ... round the side, at the legs
//   (two, side, low, with a gun nobody there can work: held by the barrel, the stock coming round)
//   butt     its stock in the face        maul    a pistol brought down like a stone        ram    a heavy gun's muzzle, driven in
//   and with nothing in the hands: punch, cross, swing, upper, shove, kick
//   for what is in the way, or whoever is out of reach: pound, the side of the fist on a door, a wall; throw, a stone, overarm
//   (poundL, throwL: with the left, the right having something in it)
//
// A blow is told to them twice (index.js): its wind-up as it starts (npc_wind: sim/npcs.py), and that it lands, where.
import * as THREE from 'three';
import { around } from './ik.js';
import { TW, BOW, LX, LZ, RX, RZ, DROP, FEET, IN, RY, SHR, clearHold, copyHold, mixHold, newHold, turn, BODY } from './holds.js';

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const V = (v, a) => v.set(a[0], a[1], a[2]);
const turned = (b) => { const o = { ...b }; for (const k of ['tw', 'pw', 'sd']) if (o[k]) o[k] = -o[k]; return o; };      // (how the body goes with it, the other way about)

// w: the wind-up {F, D, U, L, Lp, b}; go: how it meets them - 'edge' (the blade laid across the place, `lead` which way it
// is travelling), 'point' (driven along its own length), 'fist'; on: how far along the weapon it strikes with (0..1 of its
// length: a club, an axe, with its head); then: 'through' | 'bounce' (anything blunt) | 'pull' | 'stick'; e: where it goes on
// to; hit, after, back: seconds to land, to follow through, to come back on guard; step: how far they go in with it (px), and
// as much more as they turn out to be short of it; left: it is the left hand's; cross: the other foot goes in with it (as in a
// throw), elb: which way the elbow of the arm that is drawn back points
const S = {
  cut: { w: { F: [9.4, 5.6, 2.2], D: [0.62, 0.5, 0.6], b: { tw: -0.62, pw: -0.28, bow: -0.02, sd: 0.05, nod: -0.02 } }, go: 'edge', lead: [-0.8, -0.5, 0], on: 0.72, then: 'through',
    e: { F: [-3.4, -1.2, -5.4], D: [-0.9, -0.28, -0.32], b: { tw: 0.62, pw: 0.25, bow: 0.24, sd: -0.06 } }, hit: 0.1, after: 0.16, back: 0.34, step: 3.2 },
  back: { via: { F: [1.8, 4.6, -7.4], D: [-0.12, 0.92, -0.38] }, w: { F: [-3.8, 4.2, -5.0], D: [-0.72, 0.52, 0.45], b: { tw: 0.66, pw: 0.25, bow: 0.05, sd: -0.05 } }, go: 'edge', lead: [0.9, -0.3, 0], on: 0.72, then: 'through',
    e: { F: [9.2, 0.6, -2.6], D: [0.93, -0.1, -0.34], b: { tw: -0.45, pw: -0.2, bow: 0.12, sd: 0.06 } }, hit: 0.1, after: 0.16, back: 0.34, step: 2.8 },
  over: { mid: [0.1, 0.95, -0.28], w: { F: [6.3, 11.0, 1.0], D: [0.02, 0.5, 0.86], b: { tw: -0.28, pw: -0.1, bow: -0.16, nod: -0.12, shr: 0.4 } }, go: 'edge', lead: [0, -1, 0], on: 0.76, then: 'through',
    e: { F: [1.6, -2.6, -5.4], D: [-0.18, -0.78, -0.6], b: { tw: 0.3, pw: 0.12, bow: 0.46, nod: 0.05 } }, hit: 0.11, after: 0.15, back: 0.4, step: 3.4 },
  rise: { mid: [0.42, -0.3, -0.85], w: { F: [7.4, -4.0, 1.6], D: [0.34, -0.72, 0.6], b: { tw: -0.5, pw: -0.2, bow: 0.24, sd: 0.14, drop: 1.4 } }, go: 'edge', lead: [-0.6, 0.8, 0], on: 0.72, then: 'through',
    e: { F: [-1.6, 6.0, -5.6], D: [-0.6, 0.74, -0.3], b: { tw: 0.5, pw: 0.2, bow: -0.06 } }, hit: 0.1, after: 0.17, back: 0.36, step: 2.8 },
  low: { w: { F: [8.8, 1.4, 1.8], D: [0.7, 0.05, 0.7], b: { tw: -0.6, pw: -0.25, bow: 0.3, sd: 0.1, drop: 2.6, nod: 0.05 } }, go: 'edge', lead: [-1, -0.2, 0], on: 0.78, then: 'through',
    e: { F: [-3.2, -4.0, -4.6], D: [-0.9, -0.3, -0.3], b: { tw: 0.55, pw: 0.22, bow: 0.55, drop: 2.8 } }, hit: 0.11, after: 0.17, back: 0.4, step: 3.4 },
  stab: { w: { F: [7.6, -2.2, 2.6], D: [-0.22, 0.12, -0.97], b: { tw: -0.55, pw: -0.22, bow: 0.12 } }, go: 'point', on: 1, then: 'pull', e: { F: [6.6, -1.2, -1.0], D: [-0.2, 0.1, -0.97], b: { tw: -0.1, bow: 0.1 } }, hit: 0.085, after: 0.13, back: 0.26, step: 3.8,
    h: { tw: 0.55, pw: 0.24, bow: 0.3 } },
  hook: { w: { F: [9.2, -1.4, 0.8], D: [0.35, 0.15, -0.92], b: { tw: -0.6, pw: -0.25, bow: 0.14, sd: 0.1 } }, go: 'point', on: 1, from: [5.5, -0.5, 0], then: 'pull', e: { F: [7.4, -1.0, -2.0], D: [-0.3, 0.1, -0.95], b: { tw: -0.05, bow: 0.12 } }, hit: 0.1, after: 0.13, back: 0.28, step: 3.0,
    h: { tw: 0.5, pw: 0.2, bow: 0.26 } },
  ice: { w: { F: [6.4, 10.6, 0.4], D: [0.05, 0.2, -0.98], U: [0, 1, 0.2], b: { tw: -0.3, pw: -0.12, bow: -0.14, nod: -0.1 } }, go: 'point', on: 1, from: [0.5, 7.5, 1.5], then: 'pull', e: { F: [5.4, 5.4, -4.2], D: [0, -0.5, -0.86], b: { tw: 0, bow: 0.1 } }, hit: 0.11, after: 0.14, back: 0.34, step: 3.2,
    h: { tw: 0.35, pw: 0.14, bow: 0.42 } },
  two: { w: { F: [1.0, 9.2, -5.3], D: [0.14, 0.95, 0.28], L: 'butt', b: { tw: -0.16, bow: -0.2, nod: -0.14, shr: 0.5 } }, go: 'edge', lead: [0, -1, 0], on: 0.86, then: 'stick', L: 'butt',
    e: { F: [1.8, -3.0, -5.2], D: [-0.05, -0.62, -0.78], L: 'butt', b: { tw: 0.1, bow: 0.52, drop: 1.6 } }, hit: 0.12, after: 0.2, back: 0.42, step: 3.2, cx: 1.4 },
  side: { w: { F: [2.7, 2.4, -4.0], D: [0.72, 0.42, 0.55], L: 'butt', b: { tw: -0.8, pw: -0.35, bow: 0.02, sd: 0.05 } }, go: 'edge', lead: [-1, -0.1, 0], on: 0.86, then: 'stick', L: 'butt',
    e: { F: [-0.6, -0.8, -5.4], D: [-0.9, -0.16, -0.4], L: 'butt', b: { tw: 0.6, pw: 0.25, bow: 0.26 } }, hit: 0.12, after: 0.2, back: 0.42, step: 3.0, cx: 1.4 },
  thrust: { from: [1.7, -4.6, 0.6], w: { F: [6.6, -0.6, 4.2], D: [-0.42, 0.06, -0.9], at: -3.6, L: 4.2, b: { tw: -0.95, pw: -0.42, bow: 0.08 } }, go: 'point', on: 1, at: -3.6, L: 3.4, then: 'pull',
    e: { F: [6.0, -0.8, 0.8], D: [-0.42, 0.04, -0.9], at: -3.6, L: 4.4, b: { tw: -0.62, pw: -0.3, bow: 0.12 } }, hit: 0.1, after: 0.16, back: 0.3, step: 4.4, h: { tw: -0.2, pw: -0.05, bow: 0.34 } },
  high: { w: { F: [7.4, 8.6, 3.4], D: [-0.06, -0.14, -0.99], at: 1, b: { tw: -0.6, pw: -0.25, bow: -0.12, nod: -0.05 } }, go: 'point', on: 1, at: 1, from: [1.2, 5.6, 0], then: 'pull',
    e: { F: [7.0, 6.4, -1.4], D: [-0.04, -0.2, -0.98], at: 1, b: { tw: -0.2, bow: 0.06 } }, hit: 0.11, after: 0.16, back: 0.36, step: 4.0, h: { tw: 0.42, pw: 0.18, bow: 0.34 } },
  jab: { w: { F: [7.6, 0.2, 0.8], D: [-0.12, 0.05, -0.99], b: { tw: -0.12, bow: 0.06, pw: -0.05 } }, go: 'point', on: 1, then: 'pull', e: { F: [6.2, 0.2, -3.4], D: [-0.12, 0.06, -0.99], b: { tw: 0.2, bow: 0.12 } }, hit: 0.075, after: 0.16, back: 0.24, step: 3.4,
    h: { tw: 0.6, pw: 0.28, bow: 0.3 } },
  lunge: { w: { F: [7.8, 0.6, 2.4], D: [-0.14, 0.02, -0.99], b: { tw: -0.4, pw: -0.15, bow: 0.02, drop: 0.8 } }, go: 'point', on: 1, then: 'pull', e: { F: [6.0, 0.4, -4.0], D: [-0.1, 0.04, -0.99], b: { tw: 0.35, bow: 0.2, drop: 1.6 } }, hit: 0.11, after: 0.2, back: 0.36, step: 6.4,
    h: { tw: 0.72, pw: 0.34, bow: 0.42, drop: 2.4 } },
  crack: { w: { F: [7.6, 10.2, 2.6], D: [0.1, 0.45, 0.89], b: { tw: -0.5, pw: -0.2, bow: -0.14, nod: -0.05 } }, go: 'reach', to: [4.4, 3.6, -7.2], D: [-0.08, -0.12, -0.99], then: 'through',
    e: { F: [2.4, -1.4, -5.6], D: [-0.3, -0.6, -0.74], b: { tw: 0.42, pw: 0.16, bow: 0.28 } }, hit: 0.15, after: 0.2, back: 0.42, step: 2.4, whip: 1 },
  crackside: { w: { F: [10.6, 3.6, 2.4], D: [0.8, 0.3, 0.52], b: { tw: -0.7, pw: -0.28, bow: 0, sd: 0.08 } }, go: 'reach', to: [2.6, 2.2, -7.8], D: [-0.35, 0, -0.94], then: 'through',
    e: { F: [-3.6, 0.6, -5.2], D: [-0.95, -0.1, -0.3], b: { tw: 0.62, pw: 0.25, bow: 0.14 } }, hit: 0.15, after: 0.2, back: 0.42, step: 2.2, whip: 1 },
  cracklow: { w: { F: [9.8, 6.0, 2.6], D: [0.6, 0.5, 0.62], b: { tw: -0.6, pw: -0.25, bow: 0.1, sd: 0.1, drop: 1.2 } }, go: 'reach', to: [3.0, -1.8, -7.2], D: [-0.2, -0.5, -0.84], then: 'through',
    e: { F: [-2.8, -2.8, -4.8], D: [-0.85, -0.42, -0.3], b: { tw: 0.55, pw: 0.22, bow: 0.4, drop: 2.0 } }, hit: 0.15, after: 0.2, back: 0.44, step: 2.4, whip: 1 },
  butt: { w: { F: [7.8, 0.6, 1.2], D: [0.04, 0.42, 0.9], b: { tw: -0.45, pw: -0.18, bow: 0.05 } }, go: 'butt', then: 'bounce', e: { F: [7.4, 2.6, -2.6], D: [0.04, 0.34, 0.94], b: { tw: 0.15, bow: 0.12 } }, hit: 0.1, after: 0.16, back: 0.4, step: 3.4,
    h: { tw: 0.5, pw: 0.22, bow: 0.22 } },
  // (a thing hung from its handles: its muzzle driven into them)
  ram: { w: { F: [4.0, -2.2, -2.4], D: [-0.03, 0.02, -1], L: 'fore', b: { tw: -0.2, bow: -0.08, drop: 0.8 } }, go: 'point', L: 'fore', from: [-2.4, -7.4, 0.5], on: 1, then: 'bounce', e: { F: [4.0, -2.4, -4.2], D: [-0.03, -0.05, -1], L: 'fore', b: { tw: 0, bow: 0.02, drop: 0.8 } }, hit: 0.13, after: 0.2, back: 0.42, step: 4.8,
    h: { tw: 0.12, bow: 0.16, drop: 1.2 } },
  maul: { w: { F: [6.3, 9.8, 0.4], D: [0.1, 0.62, 0.78], b: { tw: -0.35, pw: -0.15, bow: -0.14, nod: -0.1 } }, go: 'edge', lead: [0, -1, 0], on: 0.55, then: 'bounce', e: { F: [3.4, 3.4, -5.6], D: [-0.05, 0.3, -0.95], b: { tw: 0.15, bow: 0.2 } }, hit: 0.11, after: 0.16, back: 0.4, step: 3.2,
    h: { tw: 0.35, pw: 0.15, bow: 0.36 } },
  // ---- bare hands (left: the left fist)
  punch: { left: 1, w: { P: [-3.0, 1.2, -3.0], b: { tw: 0.12, bow: 0.1 } }, go: 'fist', then: 'pull', e: { P: [-3.4, 2.4, -4.6], b: { tw: 0.05, bow: 0.1 } }, hit: 0.07, after: 0.1, back: 0.2, step: 2.6, h: { tw: -0.42, pw: -0.16, bow: 0.22 } },
  cross: { w: { P: [6.0, 0.8, -1.2], b: { tw: -0.5, pw: -0.2, bow: 0.06 } }, go: 'fist', then: 'pull', e: { P: [4.2, 2.0, -4.0], b: { tw: 0.1, bow: 0.1 } }, hit: 0.085, after: 0.12, back: 0.24, step: 3.6, h: { tw: 0.62, pw: 0.28, bow: 0.3 } },
  swing: { w: { P: [9.4, 2.6, 1.4], b: { tw: -0.72, pw: -0.3, bow: 0.02, sd: 0.08 } }, go: 'fist', from: [6, 0.4, 0.5], then: 'through', e: { P: [-3.0, 1.6, -5.2], b: { tw: 0.75, pw: 0.3, bow: 0.22 } }, hit: 0.1, after: 0.15, back: 0.3, step: 3.0, h: { tw: 0.4, pw: 0.2, bow: 0.24 } },
  upper: { w: { P: [5.6, -4.2, -0.6], b: { tw: -0.45, pw: -0.18, bow: 0.3, sd: 0.12, drop: 2.0 } }, go: 'fist', from: [0.6, -5.5, 1.5], then: 'through', e: { P: [2.6, 7.4, -5.2], b: { tw: 0.45, pw: 0.2, bow: -0.12 } }, hit: 0.1, after: 0.14, back: 0.3, step: 3.0, h: { tw: 0.35, pw: 0.16, bow: 0.04 } },
  shove: { both: 1, w: { P: [3.4, 1.6, -2.2], b: { tw: 0, bow: 0.02, drop: 0.6 } }, go: 'fist', then: 'pull', e: { P: [3.6, 1.4, -4.4], b: { bow: 0.14 } }, hit: 0.09, after: 0.16, back: 0.26, step: 4.2, h: { bow: 0.4 } },
  kick: { foot: 1, w: { P: [4.6, 1.2, -3.6], b: { tw: -0.1, bow: 0.06, ry: 5.0, rz: 0.4, rx: 2.4, lx: -1.6, lz: 0.2, drop: 0.6 } }, go: 'foot', then: 'pull', e: { P: [4.6, 1.0, -3.8], b: { bow: 0.06, ry: 3.0, rz: -2.0, rx: 2.4, lx: -1.6, lz: 0.2, drop: 0.5 } }, hit: 0.1, after: 0.16, back: 0.3, step: 1.6, h: { bow: -0.26, tw: 0.2 } },
  // (at what lies on the ground - somebody's weapon, sent out of their reach: the leg back, and through along the floor)
  boot: { foot: 1, low: 1, w: { P: [4.6, 1.2, -3.6], b: { tw: 0.16, bow: 0.12, sd: -0.06, nod: 0.3, ry: 2.4, rz: 4.8, rx: 2.4, lx: -1.5, lz: -0.6, drop: 0.5 } }, go: 'foot', then: 'through', e: { P: [4.6, 1.0, -3.8], b: { tw: -0.2, bow: -0.04, sd: -0.04, nod: 0.16, ry: 3.4, rz: -9.6, rx: 1.4, lx: -1.5, lz: -0.2, drop: 0.2 } }, hit: 0.1, after: 0.2, back: 0.34, step: 1.4, h: { tw: -0.05, bow: 0.1, nod: 0.3 } },
  // (the fist up beside the head, and the side of it brought down on a door)
  pound: { cross: 1, w: { P: [5.6, 8.8, -1.4], b: { tw: -0.34, pw: -0.1, bow: -0.08, shr: 0.25 } }, go: 'fist', then: 'bounce', e: { P: [5.2, 7.0, -4.4], b: { tw: -0.12, bow: 0.02 } }, hit: 0.08, after: 0.11, back: 0.24, step: 1.0, h: { tw: 0.24, pw: 0.08, bow: 0.16 } },
  // (overarm: the hand back behind the head, the other foot out; it leaves the hand up in front of them, and the arm goes on down across)
  throw: { cross: 1, w: { P: [7.6, 6.6, 4.4], elb: [1, 0.15, 0.5], b: { tw: -0.8, pw: -0.34, bow: -0.16, sd: 0.1, nod: 0.02 } }, go: 'fist', then: 'through', e: { P: [-1.4, -1.4, -5.8], b: { tw: 0.75, pw: 0.3, bow: 0.44, sd: -0.05 } }, hit: 0.1, after: 0.2, back: 0.38, step: 3.8, h: { tw: 0.3, pw: 0.14, bow: 0.12 } },
};
for (const k of ['pound', 'throw']) {
  const m = (q) => ({ ...q, P: [-q.P[0], q.P[1], q.P[2]], elb: q.elb && [-q.elb[0], q.elb[1], q.elb[2]], b: turned(q.b) });
  S[k + 'L'] = { ...S[k], left: 1, w: m(S[k].w), e: m(S[k].e), h: turned(S[k].h) };
}
export const STRIKES = S;
// ... the same with what takes both hands
const TWO = {
  low: { w: { F: [3.4, 0.8, -3.6], D: [0.78, -0.12, 0.6], L: 'butt', b: { tw: -0.85, pw: -0.36, bow: 0.28, sd: 0.08, drop: 2.4, nod: 0.05 } }, go: 'edge', lead: [-1, -0.2, 0], on: 0.86, then: 'through', L: 'butt',
    e: { F: [-1.0, -2.6, -4.8], D: [-0.9, -0.28, -0.34], L: 'butt', b: { tw: 0.6, pw: 0.25, bow: 0.5, drop: 2.6 } }, hit: 0.12, after: 0.18, back: 0.42, step: 3.2, cx: 1.6 },
  back: { w: { F: [-1.4, 3.0, -5.0], D: [-0.72, 0.5, 0.48], L: 'butt', b: { tw: 0.7, pw: 0.28, bow: 0.05, sd: -0.05 } }, go: 'edge', lead: [0.9, -0.3, 0], on: 0.8, then: 'through', L: 'butt',
    e: { F: [3.6, 0.2, -4.8], D: [0.92, -0.12, -0.36], L: 'butt', b: { tw: -0.6, pw: -0.26, bow: 0.14, sd: 0.06 } }, hit: 0.11, after: 0.17, back: 0.38, step: 2.8, cx: 0.6 },
};

// which blows each kind of weapon has, and at what height each is good for ([name, high, middle, low]: head and neck; the
// trunk and the arms; the legs)
const OF = {
  knife: [['stab', 0.4, 3, 0.8], ['hook', 0.5, 2, 0.6], ['ice', 2.4, 1.2, 0], ['cut', 1.6, 1.2, 0.4], ['back', 1, 0.8, 0.2]],
  sword: [['cut', 2, 3, 0.4], ['back', 1.4, 2, 0.4], ['over', 3, 1.4, 0], ['stab', 0.4, 1.8, 0.2], ['rise', 0.6, 1.2, 0.6], ['low', 0, 0, 4]],
  great: [['two', 3, 2, 0.3], ['side', 1, 3, 0.6], ['back', 0.8, 1.2, 0.3], ['low', 0, 0, 4], ['stab', 0.3, 1.2, 0.2]],
  chop: [['over', 3, 1.6, 0], ['cut', 2, 3, 0.4], ['back', 1.2, 1.6, 0.3], ['low', 0, 0, 4]],
  club: [['over', 3.2, 1.6, 0], ['cut', 2, 3, 0.4], ['back', 1.4, 1.8, 0.3], ['low', 0, 0, 4], ['rise', 0.6, 0.6, 0.4]],
  baton: [['over', 1.6, 1.4, 0], ['cut', 1.6, 3, 0.6], ['back', 1.2, 2, 0.6], ['low', 0, 0, 4], ['jab', 0.4, 2, 0.2]],
  axe: [['two', 3, 2.4, 0.2], ['side', 1.2, 3, 0.8], ['low', 0, 0, 2]],
  spear: [['thrust', 1, 4, 2], ['high', 2.4, 1.2, 0]],
  whip: [['crack', 2, 2.4, 0.4], ['crackside', 1.6, 3, 0.6], ['cracklow', 0, 0.2, 4]],
  prod: [['jab', 1.4, 3, 1.2], ['lunge', 0.6, 2, 1.2], ['stab', 0.4, 1, 0.6]],
  long: [['two', 3, 2, 0.3], ['side', 2, 3, 0.6], ['low', 0, 0, 3]], pistol: [['maul', 3, 2, 0.5]], pistol2: [['butt', 2, 2, 0], ['maul', 2, 1, 0.5]], heavy: [['ram', 1, 3, 1]],
  none: [['punch', 2.4, 2, 0], ['cross', 2.4, 2.4, 0], ['swing', 2.4, 1, 0], ['upper', 1.4, 1, 0], ['shove', 0, 0.8, 0], ['kick', 0, 0.15, 4]],
};
const BAND = (part) => (!part ? 1 : part === 'head' || part === 'neck' ? 0 : /thigh|shin|foot|leg/.test(part) ? 2 : 1);
export function strikeFor(kind, a, part, rnd = Math.random) {
  const L = OF[a === 'baton' ? 'baton' : kind] || OF.club, b = BAND(part) + 1;
  let t = 0; for (const e of L) t += e[b];
  let r = rnd() * (t || 1);
  for (const e of L) { r -= e[b]; if (r <= 0) return e[0]; }
  return L[0][0];
}

// every blow that kind of weapon has; is it any good at that height ('head' | 'trunk' | 'legs')
export const strikesOf = (kind, a) => (OF[a === 'baton' ? 'baton' : kind] || OF.club).map((e) => e[0]);
export const strikeSuits = (kind, a, name, part) => (OF[a === 'baton' ? 'baton' : kind] || OF.club).some((e) => e[0] === name && e[BAND(part) + 1] >= 0.2);

// (what is unarmed about it: the fists, the feet)
export const BARE = new Set(['punch', 'cross', 'swing', 'upper', 'shove', 'kick', 'boot', 'pound', 'poundL', 'throw', 'throwL']);

// ---------------------------------------------------------------------------------------------- one of them, in time
const _S = new THREE.Vector3(), _d = new THREE.Vector3(), _p = new THREE.Vector3(), _l = new THREE.Vector3(), _T = new THREE.Vector3(), _M = new THREE.Vector3();
const H0 = newHold(), H1 = newHold(), H2 = newHold(), HV = newHold(), HA = newHold(), HB = newHold();
// where a gun is held to be swung by its barrel, d being how far off whoever it is for is: the hand along it (the other goes
// nearer the muzzle) - as far down it as that allows, for what sticks out behind the hands comes round into whoever swings it
const revAt = (M, d) => { const hi = Math.max(2.4, M.f - 3.3); return clamp(M.b + (d - 4.6) / 0.93, Math.min(hi, M.b + 10.4), hi); };

const _SR = new THREE.Vector3(), _SL = new THREE.Vector3();
// from one hold to another, the fists going round their own shoulders
function mix(a, b, u, o) {
  const F = _p.copy(a.F), L = a.L === 'at' && b.L === 'at' ? _d.copy(a.Lp) : null, Fb = _S.copy(b.F), Lb = L ? _l.copy(b.Lp) : null;
  mixHold(a, b, u, o);
  around(_SR, F, Fb, u, 1, o.F); if (L) around(_SL, L, Lb, u, -1, o.Lp);
  return o;
}

export class Strike {
  // name; wind: how long the wind-up takes (s); auto: it lands that long from now, of itself (whether it hits anybody is told
  // as it does: hit is null until then), rather than when strike() says
  constructor(name, wind, kind, auto = false) {
    this.name = name; this.P = PAIR.has(kind) && TWO[name] || S[name] || S.cut; this.t = 0; this.auto = auto; this.tw = Math.max(0.05, auto ? wind - this.P.hit + 0.03 : wind); this.go = -1;
    // (a boot or a shove from somebody with a weapon in their hands: those stay on it)
    this.limb = BARE.has(name) && kind !== 'none'; this.bare = BARE.has(name) && !this.limb;
    this.hit = auto ? null : true; this.parry = false; this.from = null; this.done = false; this.extra = 0; this.room = 99; this.dt = 1 / 60; this.free = 0;
    // (what it strikes with, and what comes of it: a stick does not go on through anybody)
    const edge = this.P.go === 'edge'; this.on = !edge ? this.P.on || 1 : kind === 'club' ? 0.92 : kind === 'axe' ? 1 : this.P.on;
    // (a long gun swung by its barrel)
    this.rev = edge && (kind === 'long' || kind === 'pistol2' || kind === 'pistol' && name !== 'maul') && name !== 'maul';
    this.then = edge && (kind === 'club' || this.rev) ? 'bounce' : this.P.then; this.kind = kind;
  }
  // it is on its way (hit: it lands)
  strike(hit) { if (this.go >= 0) return; this.go = 0; this.hit = hit; }
  // how long from now until it is there
  until() { const P = this.P; return this.go < 0 ? P.hit + Math.max(0, this.tw * 0.8 - this.t) : Math.max(0, P.hit - this.go); }
  // where in it they are, 0..1 of the whole (a whip's thong follows it: wmodel.js poseLash)
  phase() {
    const P = this.P;
    if (this.go < 0) return Math.min(0.3, this.t / this.tw * 0.3);
    if (this.go < P.hit) return 0.3 + this.go / P.hit * 0.36;
    return Math.min(1, 0.66 + (this.go - P.hit) / (P.after + P.back) * 0.34);
  }
  step(dt) {
    const P = this.P; this.t += dt; this.dt = dt;
    if (this.auto && this.go < 0 && this.t >= this.tw) this.go = 0;
    if (this.go >= 0) {
      // (there, and nobody has said yet what came of it: for a moment it is held there)
      if (this.hit === null) { if (this.go + dt > P.hit && (this.wait = (this.wait || 0) + dt) < 0.14) { this.go = P.hit - 1e-4; return; } if (this.wait >= 0.14) this.hit = false; }
      this.go += dt; const over = this.go - P.hit - P.after;
      if (this.bare) { this.free = clamp(over / P.back); this.done = over >= P.back; } else this.done = over >= 0;      // (bare hands go back to whatever the arms were doing)
    } else if (this.t > this.tw + 1.1) { this.free = this.bare ? clamp((this.t - this.tw - 1.1) / 0.3) : 0; this.done = !this.bare || this.free >= 1; }      // (it never came)
  }
  // write into o where everything is, T being the place it lands (the chest's frame), C the holder's measures (holds.js),
  // from: the hold it began from
  at(o, from, T, C) {
    const P = this.P, lb = this.limb ? (this.P.both ? (PAIR.has(this.kind) ? 2 : 1) : P.left ? 1 : 3) : 0;
    _SR.set(C.sx, C.sy, 0); _SL.set(-C.sx, C.sy, 0);
    if (this.rev && this.rv === undefined) this.rv = revAt(C.M, T.distanceTo(_SR));
    pose(H0, P.w, from, P, C, this.rv, lb);
    if (this.go < 0) {                                                                    // drawing it back - and there it waits, quivering
      const u = smooth(this.t / this.tw), q = Math.max(0, this.t - this.tw);
      if (P.via && this.kind !== 'none' && !lb) { copyHold(HV, H0); V(HV.F, P.via.F); V(HV.D, P.via.D).normalize(); mix(from, HV, u, HA); mix(HV, H0, u, HB); mix(HA, HB, u, o); }      // (round in front of them, not through their own head)
      else mix(from, H0, u, o);
      if (q > 0) { o.F.x += Math.sin(q * 41) * 0.05; o.F.y += Math.sin(q * 37 + 1) * 0.06; }
      return o;
    }
    // (short of it, they go in further; on top of them, they give a little ground)
    const short = Math.min(this._land(H1, from, T, C), this.room);
    if (this.go < P.hit && !this.free) this.extra = clamp(this.extra + short * (1 - Math.exp(-this.dt * 34)), -2.5 - P.step * 0.62, 6.5 + (C.k < 1 ? 8.9 - C.R : 0));
    H1.b[IN] += this.extra; H1.b[(P.cross ? !P.left : P.L !== undefined || P.left) ? LZ : RZ] -= this.extra * 0.9;
    if (this.go < P.hit) {                                                                // in: slow to start, then all at once
      const u = this.go / P.hit, k = u * u * (1.7 - 0.7 * u);
      const back = 1 - smooth(this.t0 === undefined ? (this.t0 = Math.min(1, this.t / this.tw)) : this.t0);
      if (back > 0.02) { mix(H0, from, back, H2); copyHold(H0, H2); }                  // (caught before it was drawn right back)
      mix(H0, H1, k, o); if (P.mid && !lb) this._by(o, k);
      if (P.go === 'edge') { _d.set(P.lead[0], P.lead[1], P.lead[2]).multiplyScalar(-Math.sin(u * Math.PI) * 1.6); o.F.add(_d); o.F.z -= Math.sin(u * Math.PI) * 1.2; }
      return o;
    }
    // it has landed - or gone by
    const u = clamp((this.go - P.hit) / P.after), then = this.parry ? 'bounce' : this.hit ? this.then : P.go === 'edge' || P.go === 'reach' ? 'through' : 'past';
    pose(H2, P.e, from, P, C, this.rv, lb);
    if (then === 'through') { const k = 1 - (1 - u) * (1 - u); mix(H1, H2, k, o); if (!this.hit) { o.b[BOW] += 0.14 * Math.sin(u * Math.PI); o.b[IN] += 1.4 * Math.sin(u * Math.PI * 0.5); } }
    else if (then === 'bounce') {
      // (off a wall it comes back the way it went: there is nowhere on for it to go)
      const k = Math.sin(Math.min(1, u * 1.15) * Math.PI / 2), own = P.then === 'bounce' && !(this.wall && P.go === 'edge'); mix(H1, own ? H2 : H0, own ? k : k * 0.5, o); if (P.mid && !own && !lb) this._by(o, 1 - k * 0.5); } else if (then === 'stick') {
      // it bites, stays, is worked loose and comes away
      const k = smooth((u - 0.45) / 0.55); mix(H1, from, k * 0.75, o); if (C.k < 1 && this.P.cx !== undefined) { const q = Math.sin(k * Math.PI); o.F.y -= q * 2.2; o.F.z -= q * 1.6; o.F.x += q; }      // (short arms: down before them, not up against them)
       if (u < 0.5) { o.F.x += Math.sin(u * 40) * 0.12; o.b[BOW] += 0.05; }
    } else if (then === 'pull') { const k = smooth((u - 0.22) / 0.78); mix(H1, H2, k, o); } else {
      // (a thrust that met nothing: on past, off their balance)
      const k = smooth((u - 0.4) / 0.6); mix(H1, H2, k, o); o.F.z -= Math.sin(u * Math.PI) * 1.4; o.b[BOW] += Math.sin(u * Math.PI) * 0.16; o.b[IN] += Math.sin(u * Math.PI) * 1.6;
    }
    return o;
  }

  // the way round for what comes at them end for end: by way of the side it is swung on, not through whoever swings it
  _by(o, u) {
    V(_M, this.P.mid).normalize(); if (this.rev) _M.negate();
    turn(H0.D, _M, u, _T); turn(_M, H1.D, u, _l); turn(_T, _l, u, o.D);
  }
  // where the place will be, in the chest's frame, once they are in with the blow: as much nearer as they have still to go,
  // and round to the side the shoulders have still to turn from (o: how they stand as it lands; C.b: how they stand now)
  _there(o, T, C) {
    const b = C.b; if (!b) return T;
    const fw = C.fw === undefined ? 1 : C.fw, go = (o.b[IN] + this.extra - b[IN]) * fw, dn = (o.b[DROP] - b[DROP]) * fw, t0 = b[TW], t1 = o.b[TW], w1 = o.b[BOW], w = w1 - b[BOW];
    let c = Math.cos(t0), s = Math.sin(t0), x = T.x * c + T.z * s, z = T.z * c - T.x * s, y = T.y;      // (as it is now, squared up to them)
    c = Math.cos(w); s = Math.sin(w); [y, z] = [y * c - z * s, y * s + z * c];
    c = Math.cos(w1); s = Math.sin(w1); y += dn * c - go * s; z += dn * s + go * c;
    c = Math.cos(t1); s = Math.sin(t1);
    return _T.set(x * c - z * s, y, x * s + z * c);
  }

  // as it lands; returns how far short of it they are (px; less than nothing: too near)
  _land(o, from, T, C) {
    const P = this.P, M = C.M;
    copyHold(o, from); o.track = 0; o.w = 1; o.lv = 1; o.at = P.at === undefined ? 0 : P.at; o.L = P.L === undefined ? 'at' : P.L === 'butt' ? Math.max(-2.7, M.b + 0.7) : P.L; if (o.L === 'at') { o.Lp.set(-4.8, 0.4, -2.4); o.pL.set(-1, -0.5, 0.6); }
    o.pR.set(1, -0.7, 0.4); o.b.fill(0); o.roll = 0; o.spin = 0; o.air = 0;
    const b = P.h || { tw: (P.w.b.tw || 0) * 0.35 + (P.e.b.tw || 0) * 0.65, pw: (P.w.b.pw || 0) * 0.35 + (P.e.b.pw || 0) * 0.65, bow: ((P.w.b.bow || 0) + (P.e.b.bow || 0)) * 0.5, sd: 0, drop: ((P.w.b.drop || 0) + (P.e.b.drop || 0)) * 0.5 };
    for (const k in b) o.b[BODY[k]] = b[k];
    stepIn(o, P, 1);
    if (P.go === 'reach') { V(o.F, P.to); V(o.D, P.D).normalize(); o.U.set(0, 1, 0); return 0; }
    // how high it is, however they are bent.  A fist, a point or what is in both hands at a head: tall for it, the shoulder lifted, not stooped; at
    // the legs, at somebody on the ground: down there with it
    const y0 = C.y0 === undefined ? T.y : C.y0, two = P.cx !== undefined, up = P.go === 'fist' || two || P.go === 'point' && !(P.from && P.from[1] > 4) ? clamp((y0 - 6.5) / 3) : 0, deep = clamp((-7 - y0) / 9, 0, 1.3);
    if (up) { o.b[BOW] *= 1 - 0.85 * up; o.b[DROP] *= 1 - 0.8 * up; o.b[SHR] = 0.9 * up; }
    if (deep && !P.low) { o.b[BOW] += 0.42 * deep; o.b[DROP] += 3.4 * deep; }
    T = this._there(o, T, C);
    // (their faces do not meet over it: how much further in they could go)
    const w1 = o.b[BOW], nr = C.k < 1 ? 2.2 + (8.9 - C.R) * 0.5 : 0; this.room = y0 < -8 || !C.b ? 99 : nr + 2.2 * Math.cos(w1) - (Math.max(y0, 10.7) - y0) * Math.sin(w1) - T.z - 10.2;
    // from the shoulder it is struck with to the place
    const s = P.left ? -1 : 1;
    _S.set(s * C.sx, C.sy, 0);
    const to = _p.copy(T), R = C.R * 0.965;
    if (P.go === 'fist' || P.go === 'foot') {
      // the knuckles at the skin
      _d.copy(to).sub(_S); const d = _d.length() || 1, k = Math.min(R, Math.max(R * 0.45, d - 1.9)) / d, off = d - 1.9 > R ? d - 1.9 - R : Math.min(0, d - 1.9 - R * 0.45);
      _d.multiplyScalar(k).add(_S);
      if (this.limb && P.both) {
        if (PAIR.has(this.kind)) { cross(o, C, 1); o.F.y = clamp(to.y - 0.6, -2, 5.5); o.F.z = Math.max(to.z + 1.4, -Math.sqrt(Math.max(9, R * R - 1.5 - (o.F.y - C.sy) * (o.F.y - C.sy)))); return clamp(-to.z - 1.4 + o.F.z, -2, 4); }
        o.F.copy(from.F); o.D.copy(from.D); o.U.copy(from.U); o.L = 'at'; o.Lp.copy(_d); o.Lp.x = Math.min(o.Lp.x, -0.6); return off;
      }
      if (this.limb && P.left) { o.F.copy(from.F); o.D.copy(from.D); o.U.copy(from.U); o.L = 'at'; o.Lp.copy(_d); o.pL.set(-1, -0.7, 0.3); return off; }
      if (P.go === 'foot') { if (this.limb) { o.L = from.L; o.Lp.copy(from.Lp); } else { V(o.Lp, [-4.4, 1.6, -3.4]); o.F.set(4.8, 0.8, -3.4); o.L = 'at'; } o.b[RY] = clamp(C.hipH + to.y, 1.5, 11); o.b[RX] = clamp(to.x * 0.7, 0.4, 3); o.b[RZ] = -Math.min(10.5, Math.max(5, -to.z - 1.5)); o.b[LX] = -1.6; o.b[LZ] = 0.4; o.b[FEET] = 1;
        if (P.low) { o.b[RY] = 0.3; o.b[RZ] = -clamp(-to.z - 3.0, 3.4, 8.6); o.b[LZ] = -0.6; return clamp(-to.z - 9.6, -1.4, 2); }
        return clamp(-to.z - 11.5, -2, 3); }
      if (P.both) { o.F.copy(_d); o.F.x = 2.8; o.L = 'at'; o.Lp.copy(_d); o.Lp.x = -2.8; } else if (P.left) { o.L = 'at'; o.Lp.copy(_d); o.F.set(4.0, 2.4, -4.4); } else { o.F.copy(_d); o.L = 'at'; o.Lp.set(-3.6, 2.6, -4.4); }
      return off;
    }
    if (P.go === 'butt') {
      // the stock's end driven into it: the gun runs back from there over their shoulder
      o.D.set(0.1, 0.2, 0.97).normalize(); o.U.set(0, 1, 0);
      o.F.copy(to).addScaledVector(o.D, -M.sx + 0.3);
      _d.copy(o.F).sub(_S); const d = _d.length(); if (d > R) o.F.copy(_S).addScaledVector(_d, R / d);
      clear(o.F, C);
      return Math.max(0, d - R) + Math.min(0, -o.F.z - (C.k < 1 ? 3 : 5));
    }
    const rv = this.rv || 0, len = this.rev ? (rv - M.b) * 0.93 : Math.max(1.5, M.tx * this.on) - (o.at || 0);
    if (this.rev) { o.at = rv; if (o.L !== 'at') o.L = Math.min(M.f - 0.5, rv + 2.7); }
    // (an axe lands its edge, not its haft: that stands off by so much)
    const bit = this.kind === 'axe' && P.lead ? Math.abs(M.ty) : 0;
    if (P.go === 'edge') {
      // the fist on the way there, the weapon laid on it from the side it comes from
      _d.copy(to).sub(_S); const d = _d.length() || 1, lo = R * 0.55, off = d - len * 0.94;
      const k = Math.min(R, Math.max(lo, off));
      o.F.copy(_S).addScaledVector(_d, k / d).addScaledVector(V(_d, P.lead), -1.1);
      let by = off > R - 0.8 ? off - R + 0.8 : Math.min(0, off - lo);
      if (two) {
        // (both hands well out before them, no higher than the chin: how far in they go sees to the rest)
        o.F.x = o.F.x * 0.35 + P.cx * 0.65; o.F.y = Math.min(o.F.y, C.sy + 2.8);
        const x = o.F.x - s * C.sx, y = o.F.y - C.sy; o.F.z = -Math.min(o.F.y > 2.5 ? 7.4 : 6.4, Math.sqrt(Math.max(9, R * R - x * x - y * y)));
      }
      clear(o.F, C);
      o.D.copy(to).sub(o.F); if (two) by = -o.D.z - Math.sqrt(Math.max(4, len * len + bit * bit - o.D.x * o.D.x - o.D.y * o.D.y));
      o.D.normalize();
      // (its edge the way it is going)
      V(o.U, P.lead);
      if (bit) { const c = len / Math.hypot(len, bit), n = bit / Math.hypot(len, bit); o.U.addScaledVector(o.D, -o.U.dot(o.D)).normalize(); _d.copy(o.D); o.D.multiplyScalar(c).addScaledVector(o.U, -n); o.U.multiplyScalar(c).addScaledVector(_d, n); }
      o.U.negate(); if (Math.abs(o.U.dot(o.D)) > 0.95) o.U.set(0, 1, 0);
      if (this.rev) o.D.negate();
      return by;
    }
    // a point: along a line that ends there (a heavy gun's muzzle lies above its handles, or hangs below them)
    if (P.L === 'fore') to.y -= M.my * 0.9;
    if (P.from) { _S.add(V(_d, P.from)); if (P.L === 'fore') _S.y += clamp((to.y - 1) * 0.3, 0, 2.6); } else _S.set(s * C.sx * 0.72, Math.min(C.sy, C.sy * 0.4 + to.y * 0.4), -1);
    o.D.copy(to).sub(_S).normalize(); o.F.copy(to).addScaledVector(o.D, -len);
    clear(o.F, C);
    _S.set(s * C.sx, C.sy, 0); _d.copy(o.F).sub(_S); const d = _d.length();
    if (d > R) o.F.copy(_S).addScaledVector(_d, R / d);
    o.D.copy(to).sub(o.F).normalize(); o.U.set(0, 1, 0);
    // (what is carried by a handle on top of it is pushed up into a face with the palm on its side: the handle would be in their own)
    if (P.L === 'fore' && M.fy > 4 && y0 > 1) { o.L = 'at'; o.Lp.copy(o.F).addScaledVector(o.D, 4); o.Lp.x -= 3.4; o.Lp.y += 1.4; o.pL.set(-1, -0.7, 0.2); }
    return Math.max(0, d - R) * 1.15 + Math.min(0, -to.z - len * -o.D.z - (P.L === undefined ? 4.6 : P.L === 'fore' ? 6.4 : 5.4));
  }
}

// a fist does not go into its owner's own trunk
function clear(F, C) {
  const hx = C.cW / 2 + 1.4, hz = C.cD / 2 + 1.6 + C.bu * 0.5;
  if (Math.abs(F.x) < hx && F.z > -hz && F.z < 2 && F.y < C.cH + 1) { if (hx - Math.abs(F.x) < hz + F.z) F.x = Math.sign(F.x || 1) * hx; else F.z = -hz; }
}
// how far in: the pelvis goes, the leading foot with it, the other left where it stood
function stepIn(o, P, k) {
  const b = o.b, st = P.step * k;
  b[IN] = st * 0.62; b[FEET] = 1; b[DROP] = (b[DROP] || 0) + 0.7 + st * 0.22;
  b[LX] = -2.4; b[LZ] = 2.2; b[RX] = 2.3; b[RZ] = -1.8 - st;
  if (P.cross ? !P.left : P.two || P.L !== undefined || P.left) { b[LX] = -2.4; b[LZ] = -1.8 - st; b[RX] = 2.7; b[RZ] = 2.4; }
}
// what is held in both hands, held out across them (to shove somebody off with), so far out
const PAIR = new Set(['long', 'heavy', 'spear', 'axe', 'great']);
function cross(o, C, k) {
  o.F.set(4.6, 1.4, -C.cD / 2 - 2.6 - k * 4.2 - C.bu * 0.5); o.D.set(-0.95, 0.24, -0.12).normalize(); o.U.set(0.2, 1, 0); o.at = 0;
  o.L = C.M && C.M.f > 5 ? (C.long ? 'fore' : Math.min(C.M.f - 1, 7)) : 'at'; if (o.L === 'at') o.Lp.set(-4, 1.6, -C.cD / 2 - 3 - k * 4);
}
// a wind-up or an ending as a hold: what it does not say is as it was.  limb: of a blow that is not the weapon's - 1 the other
// hand's, 2 both hands' on the weapon, 3 a boot's
function pose(o, q, from, P, C, rev, limb = 0) {
  if (limb) {
    copyHold(o, from); o.w = 1; o.lv = 1; o.track = 0; o.roll = 0; o.spin = 0; o.air = 0; o.b.fill(0);
    if (limb === 2) cross(o, C, q === P.w ? 0 : 0.6); else if (limb === 1) { o.L = 'at'; V(o.Lp, q.P); if (!P.left) o.Lp.x = -Math.abs(o.Lp.x); if (q.elb) V(o.pL, q.elb); else o.pL.set(-1, -1, 0.2); }
  } else if (q.P) {                                                                              // (bare hands)
    clearHold(o); o.F.set(4.0, 2.2, -4.6); o.L = 'at'; o.Lp.set(-3.6, 2.6, -4.8); o.pR.set(1, -1, 0.2); o.pL.set(-1, -1, 0.2);
    if (P.left) V(o.Lp, q.P); else if (!P.foot) V(o.F, q.P);
    if (q.elb) V(P.left ? o.pL : o.pR, q.elb);
    if (P.both) { o.F.x = Math.abs(o.F.x); V(o.Lp, q.P); o.Lp.x = -Math.abs(o.Lp.x); }
  } else {
    copyHold(o, from); o.w = 1; o.lv = 1; o.track = 0; o.roll = 0; o.spin = 0; o.air = 0; o.b.fill(0);
    V(o.F, q.F); V(o.D, q.D).normalize(); if (q.U) V(o.U, q.U); else if (Math.abs(o.D.y) > 0.9) o.U.set(0, 0, 1); else o.U.set(0, 1, 0);
    o.at = q.at || 0; o.L = q.L === undefined ? 'at' : q.L === 'butt' ? Math.max(-2.7, C.M.b + 0.7) : q.L; o.pR.set(1, -0.7, 0.3);
    if (o.L === 'at') { o.Lp.set(-4.4, 0.8, -3.2); o.pL.set(-1, -0.7, 0.3); }
    if (rev !== undefined) { o.D.negate(); o.at = rev; if (o.L !== 'at') o.L = Math.min(C.M.f - 0.5, o.at + 2.7); }
  }
  for (const k in q.b) o.b[BODY[k]] = q.b[k];
  stepIn(o, P, q === P.w ? -0.15 : 0.75);
  if (q.b.lx !== undefined) for (const k of ['lx', 'lz', 'rx', 'rz']) o.b[BODY[k]] = q.b[k];
  if (q.b.drop !== undefined) o.b[DROP] = q.b.drop + 0.6;
  return o;
}

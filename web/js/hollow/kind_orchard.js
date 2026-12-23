// kind_orchard.js - the Replenishment Orchard: one tree of twisted vertebrae. Its roots are the six couches, its boughs the
// umbrella over them, its fruit the lamps they lie under: amber, ribbed, sepalled, each with a drip glass below and a line
// down into a left forearm. Every half minute the trunk swallows a mouthful of broth and lifts it to the crown.
//
// One more root runs out between the last couch and the first, under scutes, and comes up beside the hive's stand: the cup a
// Drone pours into, its valve, the rack of flasks and the salt that has crusted there. The hive's own supply comes up through
// the floor on another side, in a hoop of bone: three lines bound together, the broth's the thick one; a swallow is seen
// coming in there, running to the trunk and climbing it.
//
// WHAT EACH PART SHOWS: the fruit's size and light - st.fr; the drops in a glass - st.dr[k]; a fruit, and the line under it,
// gone red - bit k of st.tx; a line out of her arm, hooked over the rest's claw - bit k of st.ln; the seam of embers under the
// couches - st.warm; the swell coming in and climbing the trunk - st.up; a second one from the root - somebody poured (st.po).
import * as THREE from 'three';
import { c01, rawCol, mergeX, sweep, latheX, pathArc, boneKnot, tendonWrap, webbing, ribBand, spineColumn,
  frameAt, RIBBED, FLAT } from './biomech.js';
import { TAU } from './anchors.js';
import { ringSeats, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body: metres, y up from the floor, the trunk at the middle. Couch k stands on the ring at F0 + k / 6
const N = 6, R = 2.1, SEAT_Y = 0.68, F0 = 7 * Math.PI / 6;      // (dev_orchard.RING, SEAT_Y: the server lays her down there)
const TRUNK = [[0, -0.05, 0], [0.13, 0.7, 0.07], [0.22, 1.55, 0.1], [0.1, 2.4, 0.13], [-0.13, 3.15, 0.04], [-0.12, 3.85, -0.09]];
const SEATS = ringSeats(N, R, SEAT_Y, F0);
// no two boughs, fruit or roots alike: [reach, height of the crown, drop of the tip, the fruit's height, its size]
const GROW = [[1.0, 4.45, 3.5, 2.72, 1.0], [0.86, 4.2, 3.55, 2.5, 0.93], [1.1, 4.6, 3.35, 2.84, 1.08], [0.92, 4.3, 3.62, 2.58, 0.96],
  [1.06, 4.5, 3.4, 2.66, 1.05], [0.82, 4.16, 3.5, 2.46, 0.9]];
const FX = -0.74, FZ = -0.8;                                   // a fruit in its couch's frame: over her left knee's outside
const FRUIT_R = 0.215, FRUIT_H = 0.4, GLASS_H = 0.17, GLASS_DROP = 0.5;       // the drip glass hangs this far under the stalk's end
const LIFT = SEAT_Y - 0.55;                                     // (the couch is drawn for a seat at 0.55 and stands on its stem)
const REST = [-0.34, 0.885 + LIFT, -0.12];                      // the left armrest's top, where her forearm lies
const HANG = [-0.362, 0.885, -0.45];                              // the claw that ends it: a line out of her arm (or of an empty couch) is hooked over it
// the hive's stand is at (0, 4.0) in every hall: the root's cup and its valve an arm in front of it
const CUP = [0.05, 0.92, 3.22];
const TAP = [0.3, 0.98, 3.3];
const TILT = 0.52, HINGE = [0, 0.5, 0.2], BACK = 0.86;          // the couch's back (pose_orchard.js: recline)

// a point of couch k's frame (x to her right, z to her back) in the device's
const at = (k, x, y, z) => { const s = SEATS[k], c = Math.cos(s[3]), n = Math.sin(s[3]); return [s[0] + x * c + z * n, y, s[2] - x * n + z * c]; };
const place = (k, g) => g.applyMatrix4(new THREE.Matrix4().makeRotationY(SEATS[k][3]).setPosition(SEATS[k][0], LIFT, SEATS[k][2]));
const onBack = (u, x, d) => [x, HINGE[1] + u * BACK * Math.cos(TILT) + d * Math.sin(TILT), HINGE[2] + u * BACK * Math.sin(TILT) - d * Math.cos(TILT)];
const TOP = TRUNK[TRUNK.length - 1];

const BOUGH = GROW.map(([reach, h, tip], k) => {
  const P = (r, x, y) => at(k, x, y, r - R), bend = k % 2 ? 0.16 : -0.12;
  return [[TOP[0] * 1.0, TOP[1] - 0.25 + 0.05 * k, TOP[2]], P(0.42 * reach, bend * 0.4, h - 0.22), P(1.15 * reach, bend, h), P(2.05 * reach, bend * 0.6, h - 0.22), P(2.8 * reach, 0, tip + 0.12), P(3.05 * reach, 0, tip - 0.2)];
});
const STALK = GROW.map((g, k) => {
  const top = frameAt(BOUGH[k], 0.36).P, end = at(k, FX, g[3], FZ);
  return [[top.x, top.y, top.z], [top.x * 0.75 + end[0] * 0.25, top.y - 0.35, top.z * 0.75 + end[2] * 0.25], [end[0], end[1] + 0.42, end[2]], end];
});

// (a root's section: low, with four furrows of unlike depth, so that no broad face mirrors the hall)
const KNURL = (a) => { const m = 1 - 0.3 * Math.pow(Math.abs(Math.sin(2 * a + 0.35 * Math.sin(a))), 0.8); return [m * Math.cos(a), 0.78 * m * Math.sin(a)]; };
// (the trunk's foot: seven round roots pressed together, a sharp furrow between each two, no two as thick)
const PLEAT = (a) => { const m = (0.72 + 0.42 * Math.abs(Math.cos(3.5 * a))) * (1 + 0.07 * Math.sin(2 * a + 1)); return [m * Math.cos(a), m * Math.sin(a)]; };
const SHIN = (a) => { const m = 1 + 0.27 * Math.cos(3 * a); return [m * Math.cos(a), m * Math.sin(a)]; };      // (a toe's: three sharp crests)
const ROOT = GROW.map((_, k) => { const w = k % 2 ? 0.2 : -0.16; return [[0, 0.3, 0], at(k, w * 0.5, 0.17, -1.75), at(k, w, 0.1, -1.05), at(k, w * 0.3, 0.2, -0.45), at(k, 0, 0.36, -0.2), at(k, 0, 0.51, -0.12)]; });
// the feed root: from the trunk's foot out along the floor between two couches, up into the cup
const FEED = [[0, 0.3, 0.4], [0.1, 0.13, 1.0], [-0.08, 0.1, 1.7], [0.1, 0.1, 2.4], [0.02, 0.2, 2.95], [0.07, 0.5, 3.2], [CUP[0], CUP[1] - 0.09, CUP[2]]];

// the hive's main, in the gap between the last couch and the one before it (at 30 degrees round from the axis): out of the
// floor in a hoop of bone, down along it, up against the root's flank; FOOT: how far along the whole vessel the trunk begins
const GAP = Math.PI / 6, pol = (r, y, d = 0) => [Math.cos(GAP + d) * r, y, Math.sin(GAP + d) * r];
const MAIN = [pol(2.82, -0.1), pol(2.8, 0.13), pol(2.66, 0.27), pol(2.38, 0.21, 0.02), pol(2.02, 0.11, 0.05), pol(1.62, 0.1, -0.02), pol(1.26, 0.14, 0.0)];
const FOOT = 0.27;
// what comes in beside the broth's own line: two leaner ones, water and salt, laid against it, and the claws that hold all three
function supply(far, bone, chitin, sinew) {
  for (const [s, out] of [[-1, chitin], [1, sinew]]) {
    const off = (p, r, y, d) => pol(Math.hypot(p[0], p[2]) + r, p[1] + y, Math.atan2(p[2], p[0]) - GAP + d);
    const L = [off(MAIN[0], 0.03, 0, s * 0.045), off(MAIN[1], 0.05, 0.02, s * 0.045), off(MAIN[2], 0.03, s * 0.05, s * 0.05), off(MAIN[3], 0, 0.02, s * 0.055), off(MAIN[4], 0, -0.03, s * 0.07), off(MAIN[5], 0, -0.03, s * 0.09), off(MAIN[6], -0.1, 0.02, s * 0.13), pol(0.86, 0.2, s * 0.24)];
    out.push(sweep(L, (t) => 0.04 * (1 + (far ? 0 : 0.2 * Math.sin(t * 74 + s))), { radial: far ? 3 : 5, nseg: far ? 6 : 24, q: 1 }));
  }
  if (far) return;
  // the hole it comes up by: a lip of bone with claws bent in over the lines, unlike in length, and two hoops along the floor
  const rim = pol(2.81, 0);
  for (let i = 0; i < 6; i++) {
    const a = i / 6 * TAU + 0.3, c = Math.cos(a), n = Math.sin(a), h = 0.16 + 0.07 * (i * 5 % 3), P = (d, y) => [rim[0] + c * d, y, rim[2] + n * d];
    bone.push(ribBand([P(0.3, -0.03), P(0.25, 0.06), P(0.19, h * 0.75), P(0.115, h + 0.02)], 0.062, { q: 0.45, tip: 0.12, head: 1.1, segs: 16, radial: 5, up: [c, 0.4, n], keelSide: 1 }));
  }
  for (const [m, y] of [[4, 0.11], [5, 0.1]]) {
    const p = MAIN[m], r = Math.hypot(p[0], p[2]), e = m * 0.02;
    bone.push(ribBand([pol(r, -0.03, -0.17), pol(r - 0.03, y + 0.06, -0.1), pol(r + e, y + 0.13, 0.01), pol(r - 0.03, y + 0.05, 0.12), pol(r + 0.05, -0.03, 0.19)], 0.045, { q: 0.45, tip: 0.3, segs: 14, radial: 5, up: [0, 1, 0], keelSide: 1 }));
  }
}

// one couch in its own frame, grown out of its root: a shell of chitin plates on ribs, a sinew pad, two rests, a foot rail
function couch(k, q, far, bone, chitin, sinew) {
  const B = [], C = [], S = [];
  // (in two parts, for the cloth she wears: the pan under her thighs ends where a skirt falls behind them, the back stands
  // behind that on roots of its own; the ribs at her sides hold the two together)
  const wide = (t) => 0.235 * (0.72 + 0.4 * Math.sin(Math.PI * Math.min(1, t * 1.15)));
  C.push(sweep([[0, 0.35, -0.63], [0, 0.385, -0.42], [0, 0.41, -0.15], [0, 0.42, -0.01]], (t) => wide(t * 0.45) * (1 - 0.35 * Math.pow(t, 8)), { radial: far ? 6 : 9, nseg: far ? 3 : 4, cap: true, q: 1, profile: FLAT(0.17), up: [1, 0, 0] }),
    sweep([onBack(0.1, 0, -0.17), onBack(0.3, 0, -0.14), onBack(0.62, 0, -0.15), onBack(0.98, 0, -0.31)], (t) => wide(0.45 + 0.55 * t) * (1 - 0.88 * Math.pow(t, 5)), { radial: far ? 6 : 9, nseg: far ? 3 : 6, cap: true, q: 1, profile: FLAT(0.17), up: [1, 0, 0] }));
  S.push(sweep([[0, 0.45, -0.36], [0, 0.475, -0.12], [0, 0.472, 0.02]], (t) => 0.2 * (1 - 0.12 * Math.pow(t, 6)) * (1 + (far ? 0 : 0.045 * Math.sin(t * 14))), { radial: far ? 5 : 8, nseg: far ? 2 : 5, cap: true, q: 1, profile: FLAT(0.2), up: [1, 0, 0] }),
    sweep([onBack(0.17, 0, -0.007), onBack(0.36, 0, -0.022), onBack(0.6, 0, -0.15)], (t) => 0.215 * (0.98 - 0.12 * t * t) * (1 + (far ? 0 : 0.045 * Math.sin(t * 16))), { radial: far ? 5 : 8, nseg: far ? 2 : 5, cap: true, q: 1, profile: FLAT(0.2), up: [1, 0, 0] }));
  for (const s of [-1, 1]) {
    // the ribs that hold it: from the knot behind the seat out, up beside the back, in at the head
    B.push(ribBand([[s * 0.05, 0.36, 0.36], [s * 0.3, 0.25, 0.27], [s * 0.5, 0.36, 0.2], [s * 0.52, 0.6, 0.42], [s * 0.5, 0.84, 0.6], [s * 0.22, 1.1, 0.8]], 0.034, { q: far ? 0.3 : 0.5, segs: 6, radial: far ? 4 : 5, keelSide: s, tip: 0.4, up: [s, 0, 0] }));
    // the armrest: a rib that comes down over its end like a claw, on a post, its top wrapped where the wrist lies
    const y = REST[1] - LIFT - 0.075, arm = [[s * 0.47, 0.64, 0.42], [s * 0.5, y - 0.06, 0.2], [s * 0.42, y - 0.005, -0.08], [s * 0.365, y + 0.01, -0.3], [s * 0.35, y - 0.01, -0.4], [s * 0.345, y - 0.075, -0.46]];
    B.push(sweep(arm, (t) => 0.03 * (1 + 0.25 * Math.sin(t * 13 + k)) * (1 - 0.92 * Math.pow(t, 4)), { radial: far ? 4 : 6, nseg: far ? 4 : 9, cap: true, q: 1 }), sweep([[s * 0.46, 0.48, 0.2], [s * 0.452, (y + 0.46) / 2, 0.1], [s * 0.43, y - 0.02, -0.02]], (t) => 0.019 * (1 + 0.95 * Math.pow(Math.abs(2 * t - 1), 3)), { radial: far ? 3 : 5, nseg: far ? 2 : 6, cap: true, q: 1 }));
    S.push(sweep([[s * 0.4, y + 0.002, 0.03], [s * 0.38, y + 0.02, -0.1], [s * 0.362, y + 0.016, -0.28]], (t) => 0.04 * (0.8 + 0.3 * Math.sin(Math.PI * t)), { radial: far ? 4 : 6, nseg: far ? 2 : 4, cap: true, q: 1, profile: FLAT(0.45), up: [1, 0, 0] }));
  }
  // the foot rail, and the two struts it grows on
  B.push(sweep([[-0.26, 0.452, -0.686], [0, 0.453, -0.682], [0.26, 0.452, -0.686]], 0.024, { radial: far ? 3 : 5, nseg: far ? 2 : 6, cap: true, q: 1 }));
  if (!far) for (const u of [0.3, 0.62, 0.92]) B.push(sweep([onBack(u, -0.3, -0.1 - 0.1 * u * u), onBack(u, 0, -0.22 - 0.1 * u * u), onBack(u, 0.3, -0.1 - 0.1 * u * u)], (t) => 0.014 + 0.014 * Math.sin(Math.PI * t), { radial: 4, nseg: 5, cap: true, q: 1 }));
  for (const [from, to] of [[B, bone], [C, chitin], [S, sinew]]) to.push(place(k, mergeX(from)));
}

// what a couch stands on: its root comes up behind the seat as a knot of bone and lets itself down again on four knuckled
// roots, each thinner to its end, which goes into the floor; two cords of sinew brace them. No two feet alike.
function foot(k, far, bone, sinew) {
  const n = far ? 3 : 4, z0 = 0.37 + 0.03 * (k % 3), top = LIFT + 0.42, w = k % 2 ? 1 : -1;
  for (let i = 0; i < n; i++) {
    const a = (i + 0.24 * Math.sin(k * 3.1 + i * 2.3)) / n * TAU + 0.5 + k * 0.7, c = Math.cos(a), s = Math.sin(a), l = 0.35 + 0.1 * Math.abs(Math.sin(k * 1.7 + i * 2.9)), b = a + w * 0.45;
    const P = (d, h, e = a) => at(k, Math.cos(e) * d, h, z0 + Math.sin(e) * d), knee = 0.3 + 0.04 * ((k + i) % 3);
    // (out over a knee, down to an ankle, and the toe under the floor: it carries, it does not lean)
    bone.push(sweep([P(0.035, top), P(0.12, knee + 0.1), P(0.2, knee - 0.03), P(l * 0.72, 0.13, (a + b) / 2), P(l * 0.95, 0.04, b), P(l * 1.12, -0.05, b)],
      (t) => (0.074 - 0.058 * t) * (1 + 0.34 * Math.exp(-(((t - 0.36) / 0.09) ** 2)) + 0.4 * Math.exp(-(((t - 0.68) / 0.07) ** 2))),
      { radial: far ? 3 : 6, nseg: far ? 3 : 8, q: 1, profile: far ? FLAT(1) : SHIN, twist: w * 2.2, roll: i }));
    if (!far && i < 2) sinew.push(sweep([P(0.05, top - 0.05, a + 0.8), P(0.15, 0.24, a + 0.7), P(l * 0.7, 0.1, (a + b) / 2)], (t) => 0.017 - 0.008 * t, { radial: 4, nseg: 4, q: 1 }));
  }
  bone.push(boneKnot(at(k, 0, top - 0.03, z0), 0.13, { q: 0.3, seed: k + 11, sy: 0.75 }));
}

// the rack by the cup: three flasks in a crook of bone, the salt crusted at the root's foot
const FLASKS = [[-0.2, 0.62, 3.16], [-0.33, 0.6, 3.2], [-0.46, 0.55, 3.23]];
function feeding(far, bone, chitin, sinew) {
  chitin.push(sweep(FEED, (t) => (0.15 - 0.09 * t) * (1 + (far ? 0 : 0.14 * Math.sin(t * 58))), { radial: far ? 4 : 8, nseg: far ? 6 : 19, cap: true, q: 1, profile: RIBBED(2, 0.35), twist: 2.4 }));
  // the scutes that roof it: pairs of pointed plates, each over the next one's root, leaning now left, now right
  for (let i = 0; i < (far ? 3 : 7); i++) {
    const t = far ? 0.12 + i * 0.24 : 0.1 + i * 0.104, F = frameAt(FEED, t), G = frameAt(FEED, Math.min(0.9, t + 0.17)), s = i % 2 ? 1 : -1, h = 0.15 - 0.075 * t, w = 0.13 - 0.05 * t;
    chitin.push(ribBand([[F.P.x + s * 0.02, F.P.y + h * 0.7, F.P.z], [(F.P.x + G.P.x) / 2 + s * 0.05, (F.P.y + G.P.y) / 2 + h + 0.05, (F.P.z + G.P.z) / 2], [G.P.x + s * 0.1, G.P.y + h + 0.09 + 0.02 * (i % 3), G.P.z]], w, { q: far ? 0.3 : 0.5, tip: 0.1, head: 0.9, segs: 9, radial: 6, up: [s * 0.35, 1, 0], keelSide: 1, twist: 0.2 * s }));
  }
  // toes of the root, gripping the floor round the cup's foot
  if (!far) for (let i = 0; i < 4; i++) { const a = 0.5 + i * 1.75, c = Math.cos(a), n = Math.sin(a); chitin.push(ribBand([[0.05, 0.3, 3.1], [0.05 + c * 0.14, 0.17, 3.1 + n * 0.12], [0.05 + c * (0.27 + 0.05 * (i % 2)), 0.02, 3.1 + n * 0.26]], 0.05, { q: 0.4, tip: 0.12, segs: 10, radial: 5, up: [0, 1, 0] })); }
  // the cup: a bone funnel held in two hooked ribs, and beside it the valve: a knuckle with a hooked key
  bone.push(latheX([[0.03, -0.1], [0.06, -0.06], [0.13, 0.02], [0.165, 0.045], [0.15, 0.05], [0.11, 0.015], [0.04, -0.05], [0, -0.055]], { seg: 14, q: far ? 0.4 : 1 }).translate(...CUP));
  if (far) return;
  for (const s of [-1, 1]) bone.push(ribBand([[CUP[0], 0.42, CUP[2] - 0.03], [CUP[0] + s * 0.15, 0.6, CUP[2] - 0.02], [CUP[0] + s * 0.2, 0.86, CUP[2] - 0.05], [CUP[0] + s * 0.13, 1.02, CUP[2] - 0.13]], 0.028, { q: 0.4, tip: 0.12, segs: 9, radial: 5, up: [s, 0, 0] }));
  // (the valve: a tapering spur out of the root into a ribbed collar, three hooked keys round it, no two of a length)
  bone.push(ribBand([[0.08, 0.5, 3.21], [0.2, 0.62, 3.25], [0.29, 0.8, 3.29], TAP], 0.036, { q: 0.45, tip: 0.55, segs: 12, radial: 5, up: [0, 0, 1], keelSide: 1 }),
    latheX([[0, -0.03], [0.03, -0.025], [0.042, -0.008], [0.032, 0], [0.042, 0.01], [0.028, 0.026], [0, 0.03]], { seg: 9, q: 1 }).rotateX(0.5).translate(...TAP));
  for (let i = 0; i < 3; i++) { const a = 0.4 + i * TAU / 3, c = Math.cos(a), n = Math.sin(a), l = 0.09 + 0.02 * i, P = (d, h) => [TAP[0] + c * d, TAP[1] + n * d * 0.88 + h * 0.4, TAP[2] + n * d * -0.4 + h]; bone.push(ribBand([P(0.02, 0), P(l * 0.7, 0.015), P(l, 0.04), P(l * 0.85, 0.075)], 0.015, { q: 0.4, tip: 0.1, segs: 30, radial: 4, up: [0, 0, 1] })); }
  sinew.push(tendonWrap(FEED, 0.88, 0.95, 0.075, { q: 0.4, turns: 1.6 }));
  // the rack: two crooks out of the root, the flasks sitting in them, a cord across their necks
  for (const y of [0, 0.11]) bone.push(ribBand([[0.0, 0.5 + y, 3.17], [-0.18, 0.6 + y, 3.22 + y], [-0.36, 0.57 + y, 3.27 + y], [-0.56, 0.52 + y, 3.24], [-0.6, 0.62 + y, 3.17]], 0.03, { q: 0.45, tip: 0.12, segs: 12, radial: 5, up: [0, 0, 1] }));
  for (const [x, y, z] of FLASKS) {
    // (a flask: a waisted gourd in a net of three cords, broth to its waist, stopped with a spur of bone, no two turned alike)
    const o = x * 9, P = (d, h, a) => [x + Math.cos(a) * d, y + h, z + Math.sin(a) * d];
    for (let i = 0; i < 3; i++) { const a = o + i * TAU / 3; sinew.push(sweep([P(0.012, -0.012, a), P(0.05, 0.03, a + 0.2), P(0.043, 0.085, a + 0.6), P(0.04, 0.125, a + 0.9), P(0.017, 0.165, a + 1.2)], (t) => 0.0075 - 0.003 * t, { radial: 3, nseg: 6, q: 1 })); }
    bone.push(ribBand([P(0, 0.155, 0), P(0.004, 0.185, o), P(0.02, 0.212, o), P(0.045, 0.214, o)], 0.022, { q: 0.4, tip: 0.1, head: 1.0, segs: 30, radial: 5, up: [Math.cos(o), 0.2, Math.sin(o)] }));
  }
  // the salt: a crust of blunt cubes grown over one another up the root's flank, none like its neighbour
  for (let i = 0; i < 8; i++) { const a = i * 2.4, d = 0.022 * Math.sqrt(i + 1) * 1.7, x = 0.17 + Math.cos(a) * d, z = 3.16 + Math.sin(a) * d * 1.3, e = 0.034 + 0.012 * (i * 5 % 4), h = 0.1 - d * 0.7;
    bone.push(sweep([[x, 0.0, z], [x - 0.012, h + e * 0.6, z + 0.01 * (i % 3 - 1)]], () => e, { radial: 4, nseg: 1, cap: true, q: 1, roll: i * 0.7 })); }
}

// ---- shapes a shader animates, or drawn many times over: made once for the kind, under D.S.g
function shapes(g) {
  if (g.orchFruit) return;
  // a pod: flat shoulders, five uneven ribs that turn as they go down, drawn out below into a furrowed point
  const pod = (t) => (0.3 + 0.7 * Math.pow(Math.sin(Math.PI * Math.min(0.5, 0.1 + t * 1.5)), 1.2)) * (1 - 0.9 * Math.pow(Math.max(0, (t - 0.3) / 0.7), 1.7));
  const ribs = (a) => { const m = 1 - 0.2 * Math.pow(0.5 + 0.5 * Math.cos(5 * a), 3) + 0.07 * Math.cos(2 * a + 0.8) + 0.04 * Math.cos(3 * a); return [m * Math.cos(a), m * Math.sin(a)]; };
  const body = (rad, seg) => sweep([0, 1, 2, 3].map((i) => [0.05 * Math.sin(i), -i / 3, 0]), pod, { radial: rad, nseg: seg, cap: true, q: 1, profile: ribs, twist: 0.7 });
  g.orchFruit = body(15, 6); g.orchFruitFar = body(10, 4);
  // the amber settled in its lower half: what shines. The fruit's own skin again, a hair outside it, its light strongest at
  // the point and gone at the shoulder (glowSoft fades from the middle of its uv)
  const silt = g.orchSilt = g.orchFruit.clone(), sp = silt.attributes.position, su = silt.attributes.uv, ix = [];
  for (let i = 0; i < sp.count; i++) { su.setXY(i, 0.5, 0.5 + 0.5 * Math.min(1, (1 + sp.getY(i)) / 0.7)); sp.setX(i, sp.getX(i) * 1.03); sp.setZ(i, sp.getZ(i) * 1.03); }
  for (let i = 0, q = silt.index.array; i < q.length; i += 3) if (sp.getY(q[i]) + sp.getY(q[i + 1]) + sp.getY(q[i + 2]) < -1.0) ix.push(q[i], q[i + 1], q[i + 2]);
  silt.setIndex(ix);
  // the webs between the boughs, their free rim drawn far in between the tips, as skin dries on a frame
  const webs = (nu, nv, ties) => mergeX(BOUGH.map((b, k) => {
    const w = webbing(b, BOUGH[(k + 1) % N], { nu, nv, sag: 0.2, sagDir: [0, -1, 0], ties, aK: k }), p = w.attributes.position, T = w.attributes.aT, A = w.attributes.aR;
    for (let i = 0; i < p.count; i++) {
      const u = Math.pow(T.getX(i), 3), m = 1 - A.getX(i) ** 2, d = 1 - (0.34 + 0.05 * (k % 3)) * m * u;
      p.setXYZ(i, p.getX(i) * d, p.getY(i) + 0.42 * m * u, p.getZ(i) * d);
    }
    w.computeVertexNormals();
    return w;
  }));
  g.orchWeb = webs(14, 4, 4); g.orchWebFar = webs(7, 2, 0);
  // the hive's main: up through the floor between two couches, along it and round the root's flank, up the column to the
  // crown: one soft wall from end to end, so that a swallow is seen coming in, and going up. With it the broth in the flasks
  // on the rack (the same amber; it has no wall to swell)
  const up = MAIN.slice();
  for (let i = 0; i <= 14; i++) { const t = i / 14, F = frameAt(TRUNK, 0.05 + 0.93 * t), a = 0.55 + 5.55 * Math.pow(t, 1.5), y = F.P.y, r = Math.max(0.27 - 0.1 * t, 0.23 + 0.93 * Math.pow(Math.max(0, 1 - y / 1.35), 1.25)); up.push([F.P.x + Math.cos(a) * r, y, F.P.z + Math.sin(a) * r]); }
  const wall = sweep(up, (t) => (0.074 - 0.032 * t) * (1 + 0.2 * Math.sin(t * 109)), { radial: 7, nseg: 52, cap: true, q: 1, aW: (t) => Math.min(1, t * 16, (1 - t) * 12) });
  g.orchGullet = mergeX([wall, ...FLASKS.map((p) => latheX([[0, 0.092], [0.031, 0.092], [0.043, 0.04], [0.018, 0.006]], { seg: 6, q: 1, aW: () => 0 }).translate(...p))]);
  // the glasses: six drip chambers; the embers: a seam along the back of each couch's root
  const pane = (k) => { const p = at(k, FX, GROW[k][3] - GLASS_DROP, FZ); return latheX([[0.012, 0], [0.03, -0.02], [0.034, -GLASS_H * 0.5], [0.028, -GLASS_H + 0.02], [0.01, -GLASS_H]], { seg: 10, q: 1 }).translate(...p); };
  g.orchGlass = mergeX([...GROW.map((_, k) => pane(k)), ...FLASKS.map((p) => latheX([[0.013, 0.17], [0.016, 0.15], [0.038, 0.125], [0.034, 0.088], [0.048, 0.04], [0.022, 0]], { seg: 7, q: 1 }).translate(...p))]);
  g.orchEmber = mergeX(GROW.map((_, k) => sweep(ROOT[k].slice(1, 4).map((p, i) => [p[0], p[1] + [0.155, 0.14, 0.15][i], p[2]]), (t) => 0.021 * Math.sin(Math.PI * (0.06 + 0.88 * t)), { radial: 4, nseg: 14, cap: true, q: 1, profile: FLAT(0.6) })));
  g.orchCuff = sweep(pathArc([0, 0, 0], 1, 0, TAU, 12), 0.13, { closed: true, radial: 4, nseg: 12, q: 1, profile: (a) => [0.8 * Math.cos(a), 2.2 * Math.sin(a)] });
}

const RED = rawCol(0.5, 0.03, 0.05);
// the Looks: the light in the fruit and the trunk's veins (dev_orchard's Cos: the same defaults), read when they change
const LOOK = { fruit: '#f28f29', veins: 0.5 };
const HEX = /^#[0-9a-f]{6}$/i;
function looks(dev, v) {
  const c = dev.cfg || LOOK;
  if (c.fruit !== v.cf) { v.cf = c.fruit; const n = parseInt((typeof c.fruit === 'string' && HEX.test(c.fruit) ? c.fruit : LOOK.fruit).slice(1), 16); v.want[0] = (n >> 16) / 255; v.want[1] = (n >> 8 & 255) / 255; v.want[2] = (n & 255) / 255; }
  if (c.veins !== v.cv) { v.cv = c.veins; v.want[3] = Number.isFinite(c.veins) ? c01(c.veins) : LOOK.veins; }
}

// ---- the frame's three loops, each a function of its own (small enough for the optimiser to keep every number unboxed; the
// frame's time and eased values reach them in v.s)
function fruits(dev, v, f) {
  const s = v.s, dr = dev.st.dr, tx = dev.st.tx | 0, slow = 1 - Math.exp(-s.dt * 0.5), quick = 1 - Math.exp(-s.dt * 1.5);
  const fm = v.fruit.instanceMatrix.array, fc = v.fruit.instanceColor.array, lm = v.light.instanceMatrix.array, lc = v.light.instanceColor.array;
  const tn = v.tint, rot = v.rot;
  // the fruit: swelling and sagging with the broth in them; the one that gives blood goes dark red
  for (let k = 0; k < N; k++) {
    let d = Array.isArray(dr) ? dr[k] : 0;
    if (!(d > 0)) d = 0; else if (d > 1) d = 1;
    v.dr[k] += (d - v.dr[k]) * quick;
    v.red[k] += ((tx >> k & 1) - v.red[k]) * slow;
    const size = GROW[k][4] * (0.62 + 0.38 * s.fr) * (1 + 0.012 * Math.sin(dev.ph + k * 1.7)), tall = FRUIT_H * (0.78 + 0.22 * s.fr);
    const o = k * 16, c = k * 3, w = FRUIT_R * size;           // (written straight into the instances: a vector's own fields box what they are given)
    for (let j = 0; j < 3; j++) { fm[o + j] = rot[k * 9 + j] * w; fm[o + 4 + j] = rot[k * 9 + 3 + j] * tall; fm[o + 8 + j] = rot[k * 9 + 6 + j] * w; }
    // the broth over the sediment: greyer and darker than the light under it
    const u = v.red[k], R0 = tn[0] + (RED.r - tn[0]) * u, G0 = tn[1] + (RED.g - tn[1]) * u, B0 = tn[2] + (RED.b - tn[2]) * u, m = 0.16 * (R0 + G0 + B0) * (1 - u);
    fc[c] = 0.62 * R0 + m; fc[c + 1] = 0.62 * G0 + m; fc[c + 2] = 0.62 * B0 + m;
    if (f.full) {
      for (let j = 0; j < 11; j++) lm[o + j] = fm[o + j];
      const e = 0.6 + 0.5 * v.dr[k];
      lc[c] = R0 * e; lc[c + 1] = G0 * e; lc[c + 2] = B0 * e;
    }
  }
  v.fruit.instanceMatrix.needsUpdate = v.fruit.instanceColor.needsUpdate = true;
}
function drops(v) {
  const s = v.s, dt = s.dt, tn = v.tint;
  // the drops: each gathers under its cap and lets go, the oftener the wider her valve; a valve shut, the one that is falling
  // falls to the end and the next only gathers, and hangs
  const P = v.drops.geometry.attributes.position, C = v.drops.geometry.attributes.color, pa = P.array, ca = C.array;
  for (let k = 0; k < N; k++) {
    const d = v.dr[k], p = v.pt[k], was = v.ph[k];
    if (d > 0.02) v.ph[k] = (was + dt * (0.3 + 0.9 * d)) % 1;
    else if (was > 0.7) v.ph[k] = was + dt * 0.8 < 1 ? was + dt * 0.8 : 0;
    else if (was < 0.6) v.ph[k] = was + dt * 0.06;
    if (v.ph[k] < was) v.fell++;
    const u = v.ph[k], fall = u > 0.7 ? (u - 0.7) / 0.3 : 0, top = p.y - GLASS_DROP - 0.016, lit = d < 0.1 ? 0.25 + 7.5 * d : 1;
    const u1 = v.red[k], cr = 1.05 * (tn[0] + (0.86 - tn[0]) * u1), cg = 1.25 * (tn[1] + (0.06 - tn[1]) * u1), cb = 1.6 * (tn[2] + (0.05 - tn[2]) * u1);
    for (let i = 0; i < 2; i++) {                             // (the drop, and the little pool it lands in)
      const o = (k * 2 + i) * 3, a = i ? 0.45 * lit : lit * (u > 0.7 ? 1 : 0.35 + 0.65 * u / 0.7);
      pa[o] = p.x; pa[o + 1] = i ? top - GLASS_H + 0.035 : top - fall * fall * (GLASS_H - 0.05); pa[o + 2] = p.z;
      ca[o] = cr * a; ca[o + 1] = cg * a; ca[o + 2] = cb * a;
    }
    const o = (N * 2 + k) * 3, a = (0.1 + 0.16 * s.fr) * (0.6 + 0.4 * d);
    pa[o] = p.x; pa[o + 1] = p.y - 0.18; pa[o + 2] = p.z; ca[o] = cr * a; ca[o + 1] = cg * a; ca[o + 2] = cb * a;
  }
  P.needsUpdate = true; C.needsUpdate = true;
}
// the red in the lines: each a whole line's tube, the rings outside t0..t1 drawn in to its two ends (no rare branch and no
// number handed on: either would make numbers every frame)
function reds(v, tx) {
  const F = v.reds, seg = F.seg, pos = F.pos, w = F.ring * 3, step = v.s.dt * 0.3;
  for (let k = 0; k < N; k++) {
    const on = tx >> k & 1, o = k * F.per * 3, n1 = Math.min(1, v.r1[k] + on * step), n0 = (v.r0[k] + step) * (1 - on), alive = n0 < n1 ? 1 : 0;
    v.r0[k] = n0 * alive; v.r1[k] = n1 * alive;
    const u0 = v.r0[k] * seg, u1 = v.r1[k] * seg, i0 = Math.min(seg - 1, u0 | 0), i1 = Math.min(seg - 1, u1 | 0), f0 = u0 - i0, f1 = u1 - i1;
    for (let c = 0; c < w; c++) {
      const A = pos[o + i0 * w + c] * (1 - f0) + pos[o + i0 * w + w + c] * f0, B = pos[o + i1 * w + c] * (1 - f1) + pos[o + i1 * w + w + c] * f1;
      for (let i = 0; i <= seg; i++) { const q = o + i * w + c, V = pos[q]; pos[q] = i < u0 ? A : i > u1 ? B : V; }
    }
  }
}
function lines(D, dev, v, f) {
  // the lines, each to its own forearm; one drawn out of her arm (st.ln), or an empty couch's, hangs on the rest's claw; and
  // the red of a unit going down one, from the glass to her arm, the last of it following
  const cm = v.cuffs.instanceMatrix.array, ln = dev.st.ln | 0, quick = 1 - Math.exp(-v.s.dt * 2.2);
  for (let k = 0; k < N; k++) {
    const m = D._model(f.occ[k]), a = D._toWorld(dev, v.a.copy(v.tap[k])), h = D._toWorld(dev, v.h.copy(v.rest[k]));
    if (m) {
      const c = D._cuffPoints(m, v);
      v.out[k] += ((ln >> k & 1) - v.out[k]) * quick;
      m.j.elbowL.localToWorld(v.b.copy(v.vein));
      const u = v.out[k], b = v.b; b.x += (h.x - b.x) * u; b.y += (h.y - b.y) * u; b.z += (h.z - b.z) * u;   // (written out: a number handed to lerp here is boxed)
      for (let i = 0; i < 2; i++) {
        const e = v.m4.compose(c[i].pos, c[i].quat, v.one).elements, o = (k * 2 + i) * 16, r = c[i].r * 0.98;
        for (let j = 0; j < 12; j++) cm[o + j] = e[j] * r;
        for (let j = 12; j < 16; j++) cm[o + j] = e[j];
      }
    } else {
      v.out[k] = 1; v.b.copy(h);
      for (let j = 0; j < 32; j++) cm[k * 32 + j] = 0;
    }
    v.lines.set(k, a, v.b, 0.16, 0.0085);
    v.reds.set(k, a, v.b, 0.16, 0.0115);
  }
  reds(v, dev.st.tx | 0);
  v.lines.commit(); v.reds.commit(); v.cuffs.instanceMatrix.needsUpdate = true;
}

const KIND = {
  tier: 'hero', at: [0, 1.9, 0], far: true, batch: true,
  seats: SEATS, pose: 'orchard',
  origin: [0, SEAT_Y, 0],                                       // (what the tile's g.ax names: the middle of six bodies, at their height)
  standin: { on: 'doze', off: 'doze', mix: [['talk', 0.25], ['watch', 0.15], ['endure', 0.1]] },
  demo: { st: { dr: [0.7, 0.7, 0.35, 0.7, 0.9, 0.7], fr: 0.7, tx: 1, warm: 0.4, ln: 0, up: 1, po: 0 }, st2: { dr: [0.7, 0, 0.35, 0.7, 0.9, 0.7], fr: 0.2, tx: 1, warm: 1, ln: 2, up: 0, po: 0 }, occ: 6 },
  reads: ['dr', 'fr', 'tx', 'warm', 'ln', 'up', 'po'],
  budget: { draws: 14, drawsFar: 4, tris: 30000 },
  view: [2.6, 9.0, 0.06, 0.55, 1.9], detail: [-0.95, 1.5, 1.0, 2.9, 0.5, 0.05], cam: [9.5, 3.2, -0.12],
  beacons: GROW.map((g, k) => { const p = at(k, FX, g[3] - 0.18, FZ); return [p[0], p[1], p[2], 0.55, '#e8a040', (d) => (0.25 + 0.6 * c01(d.st.fr)) * d.glowK]; }),
  pick: [[-0.5, 0, -0.5, 0.5, 4.2, 0.5], [-0.62, 0, 2.9, 0.45, 1.15, 3.45], ...SEATS.map((s) => [s[0] - 0.5, 0, s[2] - 0.5, s[0] + 0.5, 1.25, s[2] + 0.5])],
  // (for the loading arms: gel and salt go into the cup from above; the full flasks hang in the rack)
  in: [CUP[0], CUP[1] + 0.1, CUP[2]], out: [FLASKS[1][0], FLASKS[1][1] + 0.1, FLASKS[1][2]],
  // (everything is done at the root's cup, by the stand; whoever only brings, fetches or looks after a woman has no point here
  // and keeps the hands off: the hub has such a unit watch)
  service: { carry: ['pour', CUP, 'canister'], inspect: ['probe', TAP, 'wand'], repair: ['tend', TAP], service: ['tend', TAP], unjam: ['tend', TAP], restart: ['tend', TAP] },
  sound: { r: 16, fn: 'orchard' },
  lod: { crowd: 20 },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], qb = far ? 0.3 : 0.7;
    // the trunk: twisted vertebrae on a dark cord, a ligament down its back
    const scale = (t) => 2.1 - 1.0 * t;
    if (far) bone.push(sweep(TRUNK, (t) => 0.33 - 0.16 * t, { radial: 6, nseg: 10, knot: 0.6, q: 1 }));
    else {
      const sp = spineColumn(TRUNK, { q: 0.5, pitch: 0.215, scale, roll: 0.9, vert: { r: 0.12, h: 0.12, proc: 0.15, trans: 0.12, artic: false }, back: [0, 0, 1] });
      bone.push(sp.bone); chitin.push(sp.discs); sinew.push(sp.ligament);
    }
    bone.push(boneKnot([TOP[0], TOP[1] - 0.05, TOP[2]], 0.24, { q: far ? 0.3 : 0.9, seed: 3, sy: 0.9 }));
    // the root mass: one dark furrowed body the trunk rises out of
    chitin.push(sweep([[0, -0.07, 0], [0.01, 0.3, 0.005], [0.04, 0.6, 0.02], [0.13, 0.95, 0.06], [0.2, 1.35, 0.09]], (t) => 0.2 + 0.88 * Math.pow(1 - t, 1.25), { radial: far ? 9 : 28, nseg: far ? 4 : 9, q: 1, profile: PLEAT, twist: 1.1 }));
    for (let k = 0; k < N; k++) {
      const [, , , fy, size] = GROW[k];
      // its root: along the floor from the trunk, up into the couch's underside
      const root = ROOT[k];
      chitin.push(sweep(root, (t) => (0.19 - 0.09 * Math.sin(Math.PI * Math.min(1, t * 1.05))) * (1 - 0.62 * Math.pow(t, 6)) * (1 + (far ? 0 : 0.08 * Math.sin(t * 40 + k))), { radial: far ? 4 : 8, nseg: far ? 4 : 10, cap: true, q: 1, profile: far ? FLAT(0.75) : KNURL }));
      couch(k, q, far, bone, chitin, sinew);
      foot(k, far, bone, sinew);
      // its bough, bound to the crown; its stalk, with the fruit's sepals and the cap of the glass
      bone.push(ribBand(BOUGH[k], 0.125, { q: far ? 0.3 : 0.6, segs: far ? 2 : 5, tip: 0.12, up: [0, 1, 0], keelSide: 1 }));
      if (!far) sinew.push(tendonWrap(BOUGH[k], 0.05, 0.14, 0.09, { q: 0.4, turns: 1.4, a0: k * 2 }));
      chitin.push(sweep(STALK[k], (t) => 0.034 - 0.012 * t + 0.03 * Math.exp(-((t / 0.06) ** 2)) + 0.02 * Math.exp(-(((t - 1) / 0.05) ** 2)), { radial: far ? 3 : 5, nseg: far ? 4 : 8, cap: true, q: 1 }));
      const e = at(k, FX, fy, FZ), r = FRUIT_R * size;
      // (six sepals over its shoulders: three curl out at their tips, three run on round it as sinews and carry the glass)
      for (let i = 0; i < (far ? 3 : 6); i++) {
        const a = (i + 0.5) / (far ? 3 : 6) * TAU, p = (rr, y) => [e[0] + Math.cos(a) * rr * r, e[1] + y, e[2] + Math.sin(a) * rr * r];
        if (!far && i % 2) { sinew.push(sweep([p(0.08, 0.035), p(0.8, 0.005), p(1.22, -0.14), p(0.98, -0.3), p(0.16, -GLASS_DROP + 0.04), p(0.1, -GLASS_DROP)], (t) => 0.016 - 0.009 * t, { radial: 4, nseg: 7, q: 1 })); continue; }
        bone.push(sweep([p(0.08, 0.035), p(0.72, 0.005), p(1.06, -0.12), p(1.02, -0.23 - 0.02 * (i % 3)), p(1.2, -0.3)], (t) => 0.034 * (1.05 - 0.92 * t) * (0.7 + 0.5 * Math.sin(Math.PI * Math.min(1, t * 1.6))) + 0.003, { radial: far ? 3 : 4, nseg: far ? 3 : 5, cap: true, q: 1, profile: FLAT(0.5), up: [Math.cos(a), 0.3, Math.sin(a)] }));
      }
      if (!far) {
        const g0 = [e[0], fy - GLASS_DROP, e[2]];
        chitin.push(latheX([[0, 0.05], [0.02, 0.045], [0.038, 0.01], [0.036, -0.012], [0, -0.012]], { seg: 7, q: 1 }).translate(...g0),
          latheX([[0, 0.012], [0.034, 0.01], [0.026, -0.03], [0.008, -0.06], [0, -0.06]], { seg: 7, q: 1 }).translate(g0[0], g0[1] - GLASS_H, g0[2]));
        for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + k; bone.push(sweep([[g0[0] + Math.cos(a) * 0.03, g0[1] + 0.03, g0[2] + Math.sin(a) * 0.03], [g0[0] + Math.cos(a) * 0.056, g0[1] - GLASS_H * 0.5, g0[2] + Math.sin(a) * 0.056], [g0[0] + Math.cos(a) * 0.024, g0[1] - GLASS_H - 0.02, g0[2] + Math.sin(a) * 0.024]], 0.006, { radial: 3, nseg: 3, cap: true, q: 1 })); }
      }
    }
    feeding(far, bone, chitin, sinew);
    supply(far, bone, chitin, sinew);
    return { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the umbrella: membrane between the boughs, lit from under by the fruit
    v.web = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.2, 0.15, 0.1), uAlpha: 0.72, uVeinC: rawCol(0.5, 0.26, 0.1), uVein: 0.6, uInnerC: rawCol(0.75, 0.42, 0.14), uInner: 0.01, uSeed: dev.seed % 13, uPh: 0.01, uAmp: 0.012, uK: 1.5 });
    const web = D._mesh(S.g.orchWeb, S.m.mv('membF', 'BREATHE'), v.web, v.grp); web.renderOrder = 8;
    D._farGeo(v, web, S.g.orchWebFar);
    D._mesh(S.g.orchWeb, S.m.mv('membB', 'BREATHE'), v.web, near).renderOrder = 7;
    // the fruit: resin, and the light in it (its own colour: a unit of blood turns one red)
    v.fruitDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.01, uFloorY: -1e4 };
    v.fruit = D._inst(S.g.orchFruit, S.m.resin, v.fruitDv, N, v.grp, true); D._farGeo(v, v.fruit, S.g.orchFruitFar);
    v.lit = { uColor: rawCol(1, 1, 1), uI: 0.01 };
    v.light = D._inst(S.g.orchSilt, S.m.glowSoft, v.lit, N, near, true); v.light.renderOrder = 10;
    // the vessel up the trunk, the glasses, the embers, the drops
    v.gulp = { uLL: dev.u.uLL, uGlowC: rawCol(0.95, 0.56, 0.16), uGlowI: 0.01, uFloorY: -1e4, uBT: -0.5, uBT2: -1, uBA: 0.05, uBW: 0.05 };
    D._mesh(S.g.orchGullet, S.m.mv('resin', 'PERI'), v.gulp, near);
    D._mesh(S.g.orchGlass, S.m.glassF, { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.13, 0.07), uAlpha: 0.3 }, near).renderOrder = 9;
    v.seam = { uColor: rawCol(1, 0.34, 0.08), uI: 0.01 };
    D._mesh(S.g.orchEmber, S.m.glow, v.seam, near).renderOrder = 10;
    v.dropDv = { uColor: rawCol(1, 1, 1), uI: 0.01, uSize: 0.045 };
    v.drops = D._points(N * 3, v.dropDv, near, dev.seed);          // (a drop, its pool, and the fruit's halo)
    { const z = v.drops.geometry.attributes.size; for (let i = 0; i < N * 3; i++) z.array[i] = i < N * 2 ? 1 : 26; z.needsUpdate = true; }
    // the lines (world space) and the soft cuffs
    v.lines = D._flex(N, 12, 5, S.m.resin, dev.u, v.att);
    v.redDv = { uLL: dev.u.uLL, uGlowC: rawCol(0.75, 0.02, 0.04), uGlowI: 0.01, uFloorY: -1e4 };
    v.reds = D._flex(N, 10, 5, S.m.flesh, v.redDv, v.att);
    v.cuffs = D._inst(S.g.orchCuff, S.m.sinew, dev.u, N * 2, v.att);
    v.pt = GROW.map((g, k) => { const p = at(k, FX, g[3], FZ); return new THREE.Vector3(p[0], p[1], p[2]); });
    v.rest = GROW.map((_, k) => { const p = at(k, ...HANG); return new THREE.Vector3(p[0], p[1], p[2]); });
    v.tap = v.pt.map((p) => new THREE.Vector3(p.x, p.y - GLASS_DROP - GLASS_H - 0.05, p.z));
    v.vein = new THREE.Vector3(0, -2.7, -2.1);              // (the left forearm's upper face, in the elbow's frame)
    v.a = new THREE.Vector3(); v.h = new THREE.Vector3(); v.b = new THREE.Vector3(); v.one = new THREE.Vector3(1, 1, 1); v.m4 = new THREE.Matrix4();
    for (let k = 0; k < N; k++) for (const i of [v.fruit, v.light]) i.setMatrixAt(k, v.m4.makeTranslation(v.pt[k].x, v.pt[k].y, v.pt[k].z));
    // no two hang alike: each turned and leaning its own way (columns of a rotation)
    v.rot = new Float64Array(N * 9);
    for (let k = 0; k < N; k++) { const e = v.m4.makeRotationFromEuler(new THREE.Euler(0.09 * Math.sin(k * 2.3), k * 1.9, 0.1 * Math.cos(k * 1.7))).elements; for (let c = 0; c < 3; c++) for (let j = 0; j < 3; j++) v.rot[k * 9 + c * 3 + j] = e[c * 4 + j]; }
    v.want = new Float64Array(4); v.cf = v.cv = null; looks(dev, v); v.tint = Float64Array.from(v.want);
    v.s = { dt: 0.01, fr: 0.5, warm: 0.3, gulp: 0.01, run: 0.01, pour: 2.01 };
    v.dr = new Float32Array(N); v.red = new Float32Array(N); v.ph = new Float32Array(N); v.out = new Float64Array(N); v.r0 = new Float64Array(N); v.r1 = new Float64Array(N); v.po = -1; v.fell = 0; v.swal = new Float32Array(1);
    for (let k = 0; k < N; k++) v.ph[k] = (k * 0.37) % 1;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = s.dt = f.dt, slow = 1 - Math.exp(-dt * 0.5);
    pulseStep(dev, 0.12, f);
    let fr = st.fr, wm = st.warm;                               // (written out: a number handed to a helper here is boxed)
    if (!(fr > 0)) fr = 0; else if (fr > 1) fr = 1;
    if (!(wm > 0)) wm = 0; else if (wm > 1) wm = 1;
    s.fr += (fr - s.fr) * slow;
    s.warm += (wm - s.warm) * slow;
    // (dev.pwK and dev.glowK never fall under a quarter: what has no power stands still and goes nearly dark)
    const live = st.on === false ? 0 : dev.pw >= 0.2 ? 1 : dev.pw > 0 ? dev.pw * 5 : 0, glow = (0.25 + 0.75 * live) * dev.glowK;
    looks(dev, v);
    for (let i = 0; i < 4; i++) v.tint[i] += (v.want[i] - v.tint[i]) * slow;
    fruits(dev, v, f);
    v.fruitDv.uGlowI += glowStep((0.1 + 0.25 * s.fr) * glow - v.fruitDv.uGlowI);
    v.web.uPh = dev.ph; v.web.uInner += glowStep((0.06 + 0.3 * s.fr) * glow - v.web.uInner);
    v.web.uVein = 0.1 + v.tint[3]; v.web.uInnerC.setRGB(0.8 * v.tint[0], 0.75 * v.tint[1], 0.85 * v.tint[2]);
    v.gulp.uGlowC.setRGB(v.tint[0], v.tint[1], v.tint[2]); v.gulp.uGlowI += glowStep(0.9 * v.tint[3] * glow - v.gulp.uGlowI);
    // the swallow: once in half a minute while the trunk lifts, twelve seconds from the hole in the floor to the crown
    s.run += ((st.up > 0 ? 1 : 0) * live - s.run) * slow;
    const g = s.gulp + dt / 30 * Math.min(1, s.run * 4), w = Math.floor(g);      // (no rare branch: one would throw the frame out of the optimiser)
    s.gulp = g - w; v.swal[0] += w;
    v.gulp.uBT = s.gulp * 2.5 * 1.1 - 0.05; v.gulp.uBA = 0.055 * Math.max(s.run, s.pour < 1.2 ? 1 : 0);
    // and one of its own for what somebody pours into the root (st.po counts them)
    const po = st.po | 0;
    if (po !== v.po) { if (v.po >= 0) { s.pour = FOOT - 0.05; v.swal[0]++; } v.po = po; }
    if (s.pour < 1.2) s.pour += dt / 9;
    v.gulp.uBT2 = s.pour < 1.2 ? s.pour : -1;
    if (!f.full) return;
    v.light.instanceMatrix.needsUpdate = v.light.instanceColor.needsUpdate = true;
    v.lit.uI += glowStep((0.35 + 0.6 * s.fr) * glow - v.lit.uI);
    v.seam.uI += glowStep((0.15 + 0.85 * s.warm) * glow - v.seam.uI);
    v.dropDv.uI += glowStep(0.9 * glow - v.dropDv.uI);
    v.redDv.uGlowI += glowStep(0.5 * glow - v.redDv.uGlowI);
    drops(v);
    lines(D, dev, v, f);
  },
};
export default KIND;

// its voice: a low slow breath, a wet swallow when a mouthful starts up the trunk, the drops
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 52 + dev.seed % 4; lp.type = 'lowpass'; lp.frequency.value = 220;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain], fell: v ? v.fell : 0, swal: v ? v.swal[0] : 0 };
  }
  dev.snd.gain.gain.setTargetAtTime(0.03 * k * (0.7 + 0.3 * Math.sin(dev.ph)), c.currentTime, 0.4);
  const e = au.vol.effects;
  if (!v || e <= 0.01) return;
  if (v.fell !== dev.snd.fell) { dev.snd.fell = v.fell; au._burst(1500 + (v.fell % 6) * 140, 0.025, 0.02 * k / e, 12); }
  if (v.swal[0] !== dev.snd.swal) { dev.snd.swal = v.swal[0]; au._burst(120, 0.7, 0.09 * k / e, 2); }
}

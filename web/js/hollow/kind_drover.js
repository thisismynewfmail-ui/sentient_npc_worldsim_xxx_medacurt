// kind_drover.js - the Drover's Ring: a harvestman of bone hanging in the only daylight below ground, holding six women by the
// wrist. Three spines come down out of the vault round the light shaft and meet in a socket; a ball turns in it like a shoulder;
// six bent legs swing from the ball, their knees higher than the hub; from each tip a soft cord goes down to a padded cuff on a
// walking woman's sleeve. Two kerbs of worn chitin keep the track; who sits, sits on the inner one, facing the light.
//
// WHAT EACH PART SHOWS: the legs' turning - st.w, st.a; their knees' small flex - the walkers' steps; a leg swung up - its woman
// sits (st.sat), it has let go of the ball; a cord's sag - how hard it draws; the padded bar let down - st.sup; the leg that
// jerks back - st.slip; the threads of light down the legs and round the desk - the drive (the arms' colour; amber: jammed; an ember:
// locked; out: no power); the twisted shaft and the lap wheel - they turn with the ball; the pawl - down when locked or jammed; the two
// wings over the hub - the shutters (st.louvre); the webs' breath - it is driven; the shaft of light and its motes - the real sky.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, pathArc, pathCatenary, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone, spineColumn, carapace,
  plateX, plates, sac, knuckles, boneClamp } from './biomech.js';
import { TAU } from './anchors.js';
import { timingGlow } from './panel_math.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, metres; the origin is the floor under the hub, y up; the console stands at local z +6.5
export const R = 4.0, SIT_R = 3.2, SEAT_H = 0.31;  // the track's middle, the inner kerb and its top (dev_drover.py, pose_drover.js)
const HUB = 7.0, ROOT = 0.42;                      // the ball's middle; how far out of it a leg is rooted
const KNEE_Y = 1.25, KNEE_Z = -1.85, TIP_DY = -3.75, TIP_DZ = -1.30, KNEE = [0, KNEE_Y, KNEE_Z], TIP = [0, TIP_DY, TIP_DZ];      // a leg's knee from its root, its tip from the knee (tip at r 3.57, y 4.5: over her right side, so that the cord never crosses a bowed head)
const LIMB = 3.62, OUT = -0.43, AHEAD = 0.16, LEAD = 0.085;      // the third limb: its length, how far out of the tip its bar hangs (over the track's middle), its lean before the tip; how far (rad) a leg goes before its woman
const BAR_PX = 17.6;                               // the padded bar's height, in her own skin pixels: under her forearms, whoever she is
const SPINES = [0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3];
const DRIVE = SPINES[0] + Math.PI, WINGS = [DRIVE - 1.35, DRIVE + 1.35], PAWL_A = SPINES[0] + 1.05, LAP = [-1.09, 0.93, 6.5];     // bearings: the drive's shaft, the shutters' two wings, the ratchet's pawl; the lap wheel on the desk's side
const AMBER = '#ffb347', GREEN = '#9fe8b0', DAY = '#fff6e0';
const STEP = 0.75;                                 // strides a metre (the panel's Hz)

const spine = (a) => [[2.35, 10.0], [2.15, 9.4], [1.45, 8.95], [0.8, 8.5], [0.5, 7.92]].map(([r, y], i) => [Math.sin(a + i * 0.09) * r, y, -Math.cos(a + i * 0.09) * r]);
const ring = (r, y, n = 48, a0 = 0, a1 = TAU) => pathArc([0, y, 0], r, a0, a1, n);
const key = (g, k) => { const n = g.attributes.position.count, a = g.attributes.aK; if (a) a.array.fill(k); else g.setAttribute('aK', new THREE.BufferAttribute(new Float32Array(n).fill(k), 1)); return g; };

// ---- what moves: one skinned body of 24 pieces - 3 to a leg (thigh, shank, third limb), the ball, the lap wheel, the ratchet's pawl,
// the two wings that shut the light shaft, and the shaft that brings the hall's torque down to the ball. Each is modelled about
// its own joint, a leg lying in the plane x = 0 toward -z (the way it goes is +x)
const BALL = 18, WHEEL = 19, PAWL = 20, WING = 21, SHAFT = 23;
const DL = Math.hypot(1.3, 2.9);
function small(bone, chitin) {
  const B = (g, k) => bone.push(key(g, k)), C = (g, k) => chitin.push(key(g, k)), up = [0, 1, 0];
  // the lap wheel: a ring of bone with six teeth, one for each arm that goes by, on three bent spokes
  B(sweep(Array.from({ length: 16 }, (_, i) => [0, 0.15 * Math.cos(i / 16 * TAU), 0.15 * Math.sin(i / 16 * TAU)]), 0.02, { closed: true, radial: 4, nseg: 16, q: 1 }), WHEEL);
  for (let i = 0; i < 6; i++) {
    const a = i / 6 * TAU, c = Math.cos(a), d = Math.sin(a), e = Math.cos(a + 0.35), f = Math.sin(a + 0.35);
    B(sweep([[0, 0.14 * c, 0.14 * d], [0, 0.18 * c, 0.18 * d], [0, 0.205 * e, 0.205 * f]], (t) => 0.02 - 0.015 * t, { radial: 3, nseg: 2, q: 1 }), WHEEL);
    if (i % 2) B(sweep([[0, 0.02 * c, 0.02 * d], [0.02, 0.08 * e, 0.08 * f], [0, 0.145 * c, 0.145 * d]], 0.012, { radial: 3, nseg: 3, q: 1 }), WHEEL);
  }
  C(sweep([[-0.05, 0, 0], [0.13, 0, 0]], 0.03, { radial: 6, nseg: 1, cap: true, q: 1 }), WHEEL);
  // the pawl: a hook as long as a forearm; dropped, it bites into the ball between two legs
  B(sweep([[0, 0, 0], [0, -0.3, -0.24], [0, -0.78, -0.22], [0, -1.08, 0.12], [0, -1.02, 0.34]], (t) => 0.09 * (1 - 0.8 * t) + 0.02, { radial: 6, nseg: 9, cap: true, q: 1, profile: (a) => [Math.cos(a), 1.5 * Math.sin(a)] }), PAWL);
  B(boneKnot([0, 0, 0], 0.13, { q: 0.45, seed: 91 }), PAWL);
  // the wings that shut the shaft: three scales riding over each other on four fingers of bone, hinged at the shaft's side
  for (let k = 0; k < 2; k++) {
    C(plates([[0, 0.03, 0], [0, 0.05, 0.6], [0, 0, 1.2]], { n: 3, w: 2.1, len: 0.62, curl: 0.35, th: 0.02, q: 0.7, up }), WING + k);
    for (const x of [-0.8, -0.27, 0.27, 0.8]) B(sweep([[x * 0.8, 0, -0.08], [x, -0.05, 0.55], [x * 0.9, -0.02, 1.1 + 0.12 * Math.cos(x * 1.6)], [x * 0.84, -0.12, 1.32]], (t) => 0.036 - 0.028 * t, { radial: 4, nseg: 4, q: 1 }), WING + k);
  }
  // the drive: a twisted shaft that comes down beside the spines and ends in a pinion of knuckles on the ball's crown
  C(sweep([[0, 0, 0], [0, DL * 0.5, 0], [0, DL, 0]], 0.062, { radial: 6, nseg: 16, twist: 5, q: 1, profile: (a) => { const m = 1 + 0.28 * Math.cos(3 * a); return [m * Math.cos(a), m * Math.sin(a)]; } }), SHAFT);
  B(latheX([[0.03, -0.16], [0.13, -0.12], [0.16, -0.02], [0.12, 0.08], [0.065, 0.14]], { seg: 9, q: 1 }), SHAFT);
  for (let i = 0; i < 7; i++) { const a = i / 7 * TAU, c = Math.cos(a), d = Math.sin(a); B(sweep([[c * 0.13, 0.05, d * 0.13], [c * 0.22, -0.02, d * 0.22], [c * 0.2, -0.14, d * 0.2]], (t) => 0.045 - 0.025 * t, { radial: 4, nseg: 2, cap: true, q: 1 }), SHAFT); }
  for (const h of [0.34, 0.72]) B(latheX([[0.06, -0.05], [0.12, -0.03], [0.13, 0.03], [0.06, 0.06]], { seg: 8, q: 1 }).translate(0, DL * h, 0), SHAFT);
}
export function legs(q) {
  const far = q < 0.7, bone = [], chitin = [];
  for (let i = 0; i < 6; i++) {
    const T = i * 3, S = T + 1, L = T + 2, s = 10 + i * 7, B = (g, k) => bone.push(key(g, k)), C = (g, k) => chitin.push(key(g, k));
    const th = [[0, 0, 0], [0.02, 0.55, -0.62], [0, 1.06, -1.28], KNEE], sh = [[0, 0, 0], [-0.03, -0.55, -0.5], [0.02, -1.75, -0.95], [0, -2.95, -1.22], TIP];
    if (far) {
      B(sweep(th, (t) => 0.14 - 0.05 * t, { radial: 5, nseg: 4, q: 1 }), T); B(boneKnot(KNEE, 0.2, { q: 0.35, seed: s }), T);
      C(sweep(sh, (t) => 0.105 - 0.075 * t, { radial: 5, nseg: 6, q: 1 }), S);
      B(sweep([[0, 0, 0], [0, -LIMB, OUT]], 0.03, { radial: 3, nseg: 1, q: 1 }), L);
      continue;
    }
    // the thigh: a bone, crested, its muscle a dark sheath under it, bound at both ends
    B(longBone(th[0], th[3], { q: 0.45, r: 0.085, ends: 1.65, crest: 0.3, bow: 0.035, seed: s }), T);
    C(carapace([[0, 0.12, -0.05], [0, 0.72, -0.74], [0, 1.24, -1.5]], (t) => 0.125 - 0.035 * t, { q: 0.4, n: 3, flare: 0.24, keel: 0.3, radial: 11 }), T);
    C(tendonWrap(th, 0.8, 0.9, 0.1, { q: 0.4, turns: 1.4, a0: i }), T);
    // the knee: a knot in a cup of scale, a spur behind it
    B(boneKnot(KNEE, 0.17, { q: 0.6, seed: s + 1 }), T);
    B(ribBand([KNEE, [0, KNEE[1] + 0.3, KNEE[2] - 0.06], [0, KNEE[1] + 0.52, KNEE[2] + 0.16]], 0.05, { q: 0.5, tip: 0.2 }), T);
    // the shank: ribbed chitin that thins all the way to the tip, a keel of bone let into its back
    C(sweep(sh, (t) => (0.108 - 0.074 * t) * (1 + 0.16 * Math.pow(Math.abs(Math.sin(t * Math.PI * 8)), 0.5)), { radial: 6, nseg: 19, cap: true, q: 1 }), S);
    B(ribBand([[0, 0.06, -0.12], [-0.02, -0.52, -0.62], [0.02, -1.74, -1.05], [0, -3.1, -1.3], TIP], 0.05, { q: 0.45, tip: 0.3, keel: 0.5 }), S);
    for (let k = 0; k < 3; k++) {                  // short hooked spines down the shank's outer side, no two alike
      const t = 0.24 + k * 0.24, y = -3.4 * t, z = -0.27 - 1.06 * Math.pow(t, 0.6);
      B(ribBand([[0, y, z], [0, y - 0.03, z - 0.16 - 0.03 * (k % 2)], [0, y - 0.2, z - 0.2]], 0.022, { q: 0.4, tip: 0.1 }), S);
    }
    // the foot: a knuckle the cord is lashed to, a long claw hooking out and down over it, a short one against it
    B(boneKnot(TIP, 0.062, { q: 0.4, seed: s + 3, sy: 1.3 }), S);
    B(ribBand([[0, TIP_DY + 0.1, TIP_DZ + 0.03], [0, TIP_DY + 0.04, TIP_DZ - 0.13], [0, TIP_DY - 0.16, TIP_DZ - 0.2], [0.01, TIP_DY - 0.38, TIP_DZ - 0.1]], 0.042, { q: 0.5, tip: 0.1, k: 0.6 }), S);
    B(ribBand([[0, TIP_DY + 0.06, TIP_DZ], [0, TIP_DY - 0.02, TIP_DZ + 0.1], [0, TIP_DY - 0.15, TIP_DZ + 0.09]], 0.03, { q: 0.4, tip: 0.12, k: 0.6 }), S);
    C(sweep(Array.from({ length: 6 }, (_, k) => [0.05 * Math.cos(k / 6 * TAU), TIP_DY + 0.14 + 0.012 * (k % 2), TIP_DZ + 0.03 + 0.05 * Math.sin(k / 6 * TAU)]), 0.017, { closed: true, radial: 3, nseg: 6, q: 1 }), S);
    // the third limb, a feeler folded up along the shank; let down it hangs before her and a little out: a wishbone, open before her
    // face, and the padded bar across its ends
    C(sweep([[0, 0, 0], [0.03, -0.75, OUT * 0.35], [0, -1.6, OUT]], (t) => 0.032 - 0.004 * t, { radial: 5, nseg: 4, cap: true, q: 1 }), L);
    B(boneKnot([0, -1.6, OUT], 0.06, { q: 0.4, seed: s + 4 }), L);
    for (const z of [-0.47, 0.47]) {
      B(sweep([[0, -1.6, OUT], [0.03, -1.8, OUT + z * 0.75], [0.05, -2.6, OUT + z * 1.12], [0, -LIMB + 0.02, OUT + z]], (t) => 0.028 - 0.007 * t + 0.036 * Math.exp(-(((1 - t) / 0.05) ** 2)), { radial: 5, ts: [0, 0.14, 0.32, 0.6, 0.85, 0.95, 1], cap: true, q: 1 }), L);
    }
    C(sweep([[0, -LIMB, OUT - 0.45], [-0.03, -LIMB - 0.01, OUT], [0, -LIMB, OUT + 0.45]], (t) => 0.054 - 0.014 * Math.pow(2 * t - 1, 4), { radial: 7, nseg: 6, cap: true, q: 1 }), L);
  }
  // the ball: a shoulder's head of dark scale, caged in ribs that run from its crown to its foot; a hood over the root of each
  // leg; and a long spine hanging from it to a point
  (far ? bone : chitin).push(key(sac({ r: [0.47, 0.43, 0.47], c: [0, 0, 0], stalk: 0, lobes: [[1.6, 0.4, 0.06, 0.4], [1.4, 2.6, 0.06, 0.5], [1.7, 4.4, 0.06, 0.4]], seg: 12, ring: 8, q: far ? 0.5 : 1 }), BALL));
  for (let i = 0; i < 12 && !far; i++) {
    const a = (i + 0.5) / 12 * TAU, s = Math.sin(a), c = -Math.cos(a), o = i % 2 ? 0.47 : 0.52;
    bone.push(key(ribBand([[s * 0.16, 0.44, c * 0.16], [s * o * 0.94, 0.2, c * o * 0.94], [s * o, -0.08, c * o], [s * 0.36, -0.35, c * 0.36], [s * 0.06, -0.5, c * 0.06]], 0.085, { q: 0.4, tip: 0.35 }), BALL));
  }
  for (let i = 0; i < 6 && !far; i++) {
    const a = i / 6 * TAU, s = Math.sin(a), c = -Math.cos(a);
    chitin.push(key(sweep([[s * 0.36, 0.24, c * 0.36], [s * 0.55, 0.15, c * 0.55], [s * 0.7, -0.03, c * 0.7]], (t) => 0.15 - 0.07 * t, { radial: 6, nseg: 3, cap: true, q: 1 }), BALL));
  }
  const tail = [[0, -0.36, 0], [0.05, -0.85, 0.03], [-0.04, -1.4, 0.02], [0, -2.1, 0]];
  bone.push(key(far ? sweep(tail, (t) => 0.13 - 0.12 * t, { radial: 4, nseg: 4, q: 1 }) : spineColumn(tail, { q: 0.45, pitch: 0.36, scale: (t) => 1.15 - 0.95 * t, vert: { r: 0.1, proc: 0.2, trans: 0.12 } }).bone, BALL));
  if (!far) small(bone, chitin);
  return { bone: mergeX(bone), chitin: mergeX(chitin) };
}

// the console's eye: a ring of bone over the desk, facing who stands there. A thread of light in it breathes with the shutters'
// catch (dimmest the moment to press: st.clue.shutter); two beads stand where the pad under a cuff seats true (st.clue.cuff)
const EYE = [-0.5, 1.38, 6.2];
const DESK = [-0.5, 1.0, 6.5], slope = (x, z, h) => [DESK[0] + x, DESK[1] + h - z * 0.26, DESK[2] + z];        // (a point on the desk's top, which leans to who stands there)
const INLAY = [[-0.4, 0.24], [-0.41, 0], [-0.36, -0.22], [-0.2, -0.27], [0, -0.28], [0.2, -0.27], [0.36, -0.22], [0.41, 0], [0.4, 0.24]].map(([x, z]) => slope(x, z, 0.052));
const GATE = 4.72, OPEN = 0.24, CELLS = [-1, 1].map((d) => [d * GATE * Math.sin(OPEN) * 1.2, 0.2, GATE * Math.cos(OPEN) + 0.15]);
const clueRing = (r) => Array.from({ length: 20 }, (_, i) => [EYE[0] + r * Math.sin(i / 20 * TAU), EYE[1] + r * Math.cos(i / 20 * TAU), EYE[2] + 0.028]);

// the cuff, modelled for a sleeve of 4 skin pixels at 1/18 m a pixel: a slim padded band, square as a sleeve is, its corners round, its
// two edges rolled, laced down the outer side; a tongue of hide that the cord is spliced to
function cuff() {
  const g = latheX([[0.118, -0.062], [0.136, -0.066], [0.145, -0.044], [0.138, 0], [0.145, 0.044], [0.136, 0.066], [0.118, 0.062]].slice(1), { seg: 12 }), P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), r = Math.hypot(x, z) || 1, c = Math.abs(x) / r, d = Math.abs(z) / r, k = Math.pow(c ** 5 + d ** 5, -0.2) * 0.97; P.setX(i, x * k); P.setZ(i, z * k); }
  g.computeVertexNormals();
  const lace = [];
  for (const d of [-1, 1]) lace.push(sweep([-0.045, -0.015, 0.015, 0.045].map((y, i) => [0.147, y, (i % 2 ? 0.032 : -0.032) * d]), 0.006, { radial: 3, nseg: 3, q: 1 }));
  return mergeX([g, ...lace, sweep([[0, -0.03, -0.135], [0, 0.02, -0.165], [0, 0.07, -0.18]], (t) => 0.026 - 0.012 * t, { radial: 3, nseg: 2, cap: true, q: 1 })]);
}

function shapes(g) {
  if (g.drovLegs) return;
  const n = legs(1), f = legs(0.45);
  g.drovLegs = n.bone; g.drovLegsC = n.chitin; g.drovLegsF = f.bone; g.drovLegsCF = f.chitin;
  // a thread of light down each side of a shank: the arms' own colour, to be read across the hall
  g.drovSeam = mergeX([-1, 1].map((d) => sweep([[0.09 * d, -0.1, -0.13], [0.092 * d - 0.03, -0.55, -0.5], [0.075 * d + 0.02, -1.75, -0.95], [0.055 * d, -2.95, -1.22], [0.03 * d, TIP_DY + 0.05, TIP_DZ]], (t) => 0.016 - 0.007 * t, { radial: 3, nseg: 5, q: 1 })));
  g.drovWeb = mergeX([0, 1, 2].map((i) => webbing(spine(SPINES[i]), spine(SPINES[(i + 1) % 3]), { q: 0.7, nu: 8, nv: 4, sag: 0.3, sagDir: [0, 1, 0], ties: 4, aK: i })));
  // the shaft of light: two crossed sheets and the pool it makes on the floor
  // (each sheet is as bright at the floor as under the vault, and a little wider)
  const sheet = () => { const s = new THREE.PlaneGeometry(1, 1, 1, 3), P = s.attributes.position, U = s.attributes.uv; for (let i = 0; i < P.count; i++) { const k = P.getY(i) + 0.5; P.setXYZ(i, P.getX(i) * (3.4 - 1.2 * k), 0.05 + 10.4 * k, 0); U.setY(i, 0.5 + 0.12 * (1 - k)); } return s; };
  const a = sheet(), b = sheet().rotateY(Math.PI / 2), c = new THREE.PlaneGeometry(6.2, 6.2).rotateX(-Math.PI / 2);
  c.translate(0, 0.09, 0);
  g.drovLight = mergeX([a, b, c]);
  g.drovCuff = cuff();
  g.drovCatch = sweep(clueRing(0.17), 0.011, { closed: true, radial: 3, nseg: 20, q: 1 });
  g.drovBead = new THREE.OctahedronGeometry(0.024);
  g.drovPin = mergeX([sweep(ring(0.605, 7.21, 30), 0.016, { closed: true, radial: 3, nseg: 24, q: 1 }),
    // the desk's lit inlay, round its back and sides; the lumen cells set in the tusks at the south gate
    sweep(INLAY, 0.013, { radial: 3, nseg: 11, q: 1 }), ...CELLS.map((p) => new THREE.OctahedronGeometry(0.055).scale(1, 1.7, 1).translate(p[0], p[1], p[2])),
    sweep([[0, 6.62, 0], [0.05, 6.15, 0.03], [-0.04, 5.6, 0.02], [0, 4.86, 0]], (t) => 0.03 * (1 - t) + 0.008, { radial: 4, nseg: 7, cap: true, q: 1 })]);
}

// ---- where the arms are: the boom's angle runs on from the last push by its speed, and is drawn toward each new push over a
// second; a slot walks at A + s * 60 degrees, or keeps its place on the kerb (st.rest) while its woman sits
const wrap = (a) => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
const restOf = (dev, s) => { const r = dev.st.rest; return Array.isArray(r) && Number.isFinite(r[s]) ? r[s] : -1; };
const HANG = Math.atan2(AHEAD, LIMB), HANG_C = Math.cos(HANG), WRIST = -3.5, FOLD = Math.PI - 0.34;           // (the cuff's place in the elbow's frame, on her forearm above the hand, her skin pixels)
const DRV = (() => {                               // the drive's frame: its foot on the ball's crown, its axis up to the vault
  const c = Math.cos(DRIVE), d = Math.sin(DRIVE), k = 1.3 / DL, h = 2.9 / DL;
  return { p: [d * 0.62, 7.5, -c * 0.62], x: [c, 0, d], y: [d * k, h, -c * k], z: [-d * h, k, c * h] };
})();
// a cord's sag in steps, boxed once: a computed number handed to a call would be a new object every frame
const SAGS = [null]; for (let i = 0; i <= 64; i++) SAGS.push(0.02 + i * 0.004);

// the nineteen pieces of the skinned body, from its state (apart from frame(), so that both are compiled whole: nothing boxed)
function pieces(v, st) {
  const dt = v.s[DT];
  const s = v.s, B = v.B, R0 = Array.isArray(st.rest) ? st.rest : null, e = 1 - Math.exp(-dt * 2.2), sup = st.sup | 0, flex = 0.05 * Math.min(1, s[W] * 5), sag = 0.2 * s[SAG], bust = s[BUST];
  const be = B[BALL].elements, bc = Math.cos(s[A]), bs = Math.sin(s[A]);
  be[0] = bc; be[1] = 0; be[2] = bs; be[4] = 0; be[5] = 1; be[6] = 0; be[8] = -bs; be[9] = 0; be[10] = bc; be[12] = 0; be[13] = HUB; be[14] = 0;
  for (let i = 0; i < 6; i++) {
    const r = R0 && typeof R0[i] === 'number' && R0[i] >= 0 ? 1 : 0;
    v.sit[i] += (r - v.sit[i]) * e;
    v.bar[i] += (((sup >> i) & 1) * (1 - v.sit[i]) - v.bar[i]) * e;
    v.jv[i] += (-v.jerk[i] * 90 - v.jv[i] * 11) * dt; v.jerk[i] += v.jv[i] * dt;
    const f = s[A] + LEAD + i * TAU / 6 + v.jerk[i], sit = v.sit[i], bar = v.bar[i], un = bar * bar * (3 - 2 * bar), limp = bust * (i === 2 ? 1 : 0.14 + 0.05 * (i % 3));
    // (a leg whose bar is let down stands still in its joints: she leans on it; one without power sags, one of a broken ring hangs)
    const g = Math.sin(s[STP] + i * 2.1) * flex * (1 - un), lift = 0.17 * sit + 0.5 * g - sag * (1 - un) - 0.62 * limp, bend = 0.62 * sit + g + 0.4 * sag - 0.05 * limp;
    // a leg bends in one upright plane, turned by its bearing: the three frames written out (a call would box every number)
    const c = Math.cos(f), d = -Math.sin(f), T = B[i * 3].elements, K = B[i * 3 + 1].elements, H = B[i * 3 + 2].elements;
    let cb = Math.cos(lift), sb = Math.sin(lift);
    T[0] = c; T[1] = 0; T[2] = -d; T[4] = d * sb; T[5] = cb; T[6] = c * sb; T[8] = d * cb; T[9] = -sb; T[10] = c * cb;
    T[12] = -d * ROOT; T[13] = HUB; T[14] = -c * ROOT;
    const ky = HUB + KNEE_Y * cb - KNEE_Z * sb, kz = -ROOT + KNEE_Y * sb + KNEE_Z * cb;
    cb = Math.cos(lift + bend); sb = Math.sin(lift + bend);
    K[0] = c; K[1] = 0; K[2] = -d; K[4] = d * sb; K[5] = cb; K[6] = c * sb; K[8] = d * cb; K[9] = -sb; K[10] = c * cb;
    K[12] = d * kz; K[13] = ky; K[14] = c * kz;
    const ty = ky + TIP_DY * cb - TIP_DZ * sb, tz = kz + TIP_DY * sb + TIP_DZ * cb;
    // (the third limb folded lies up along the shank; let down it hangs plumb, a little before her: +x is the way she goes)
    const long = 1 + un * ((ty - v.high[i]) / (LIMB * HANG_C) - 1), fold = (lift + bend - FOLD) * (1 - un), ch = Math.cos(HANG * un), sh = Math.sin(HANG * un); cb = Math.cos(fold); sb = Math.sin(fold);
    H[0] = ch * c + sh * d * sb; H[1] = sh * cb; H[2] = -ch * d + sh * c * sb;
    // (it reaches as far down as she needs it)
    H[4] = (-sh * c + ch * d * sb) * long; H[5] = ch * cb * long; H[6] = (sh * d + ch * c * sb) * long; H[8] = d * cb; H[9] = -sb; H[10] = c * cb;
    H[12] = d * tz; H[13] = ty; H[14] = c * tz;
  }
  // the lap wheel: a tooth for every arm that goes by the desk
  const w = B[WHEEL].elements, wc = Math.cos(s[A] * 6), ws = Math.sin(s[A] * 6);
  w[5] = wc; w[6] = ws; w[9] = -ws; w[10] = wc; w[12] = LAP[0]; w[13] = LAP[1]; w[14] = LAP[2];
  // the pawl, up and back while the ball may turn; the wings of the shaft, level across it or hanging open
  s[HF] = PAWL_A; s[HR] = 0.86; s[HY] = 7.86; s[HT] = 2.1 * (1 - s[PWL]); hinge(B[PAWL].elements, s);
  s[HR] = 1.42; s[HY] = 9.75; s[HT] = 0.1 + 1.3 * s[LOU];
  s[HF] = WINGS[0]; hinge(B[WING].elements, s); s[HF] = WINGS[1]; hinge(B[WING + 1].elements, s);
  // the drive's shaft turns as the ball does, by the ratio of their teeth
  const m = B[SHAFT].elements, c = Math.cos(s[A] * 7), d = Math.sin(s[A] * 7), X = DRV.x, Y = DRV.y, Z = DRV.z;
  m[0] = X[0] * c + Z[0] * d; m[1] = X[1] * c + Z[1] * d; m[2] = X[2] * c + Z[2] * d; m[4] = Y[0]; m[5] = Y[1]; m[6] = Y[2];
  m[8] = Z[0] * c - X[0] * d; m[9] = Z[1] * c - X[1] * d; m[10] = Z[2] * c - X[2] * d; m[12] = DRV.p[0]; m[13] = DRV.p[1]; m[14] = DRV.p[2];
  if (bust > 0.001) tilt(v, 0.17 * bust);
}

// a frame hinged at bearing HF, HR out and HY up, turned HT about its hinge (its -z outward; a hanging part swings out as HT grows)
function hinge(E, s) {
  const c = Math.cos(s[HF]), d = -Math.sin(s[HF]), cb = Math.cos(s[HT]), sb = Math.sin(s[HT]);
  E[0] = c; E[1] = 0; E[2] = -d; E[4] = d * sb; E[5] = cb; E[6] = c * sb; E[8] = d * cb; E[9] = -sb; E[10] = c * cb;
  E[12] = -d * s[HR]; E[13] = s[HY]; E[14] = -c * s[HR];
}
// the broken ring: the ball has jumped its socket, and everything that hangs on it leans with it
function tilt(v, a) {
  const c = Math.cos(a), d = Math.sin(a);
  for (let i = 0; i <= BALL; i++) {
    const E = v.B[i].elements;
    for (let k = 0; k < 16; k += 4) { const x = E[k], y = E[k + 1] - (k === 12 ? HUB : 0); E[k] = c * x - d * y; E[k + 1] = d * x + c * y + (k === 12 ? HUB - 0.1 * a / 0.17 : 0); }
  }
}
// (a broken machine gets no frame, so its fall is played where it is drawn; mended, its frame takes it up again)
function fall(D, dev, v) {
  const s = v.s;
  if (!dev.gBroken || s[BUST] >= 1) { v.fell = D.time; return; }
  s[DT] = v.fell > 0 ? Math.max(0, D.time - v.fell) : 9; v.fell = D.time;
  s[BUST] = Math.min(1, s[BUST] + s[DT] * (0.25 + 1.6 * s[BUST])); s[W] = 0; s[RUN] = 0;
  pieces(v, dev.st); cords(D, dev, v);
}

function slipped(D, dev, v, n) {
  const first = v.slip < 0;
  v.slip = n;
  if (first) return;
  for (let i = 0; i < 6; i++) { v.jv[i] -= 0.9; if (dev.slots[i] && D.hub && D.hub.kickAt) D.hub.kickAt(dev.pos, i, 'tug'); }
}

// a cord from each tip to the cuff on her sleeve (a crowd figure's: where her hand is); an empty place's cuff hangs open at its
// cord's end; who sits down keeps the cuff on, and the leg goes round without her
function cords(D, dev, v) {
  const run = v.s[RUN];
  for (let i = 0; i < 6; i++) {
    const e = dev.slots[i], held = !!e || !!dev.occ[i], m = D._model(e), px = m ? m.s : 0.056, tip = v.t, H = v.B[i * 3 + 2].elements, up = v.sit[i] > 0.5;
    tip.x = H[12]; tip.y = H[13]; tip.z = H[14];
    if (m) v.high[i] = px * BAR_PX - 0.054;
    if (up || !held) { v.p.x = tip.x; v.p.y = tip.y - 1.1; v.p.z = tip.z; }
    else { const h = v.s[A] + i * TAU / 6 + 0.094; v.p.x = 3.73 * Math.sin(h); v.p.y = 0.86; v.p.z = -3.73 * Math.cos(h); }
    D._toWorld(dev, tip); D._toWorld(dev, v.p);
    const on = m && m.j.elbowR ? m.j.elbowR : null;
    if (on && !up) on.localToWorld(v.p.set(0.6, WRIST + 1.2, -3.1));
    v.cord.set(i, tip, v.p, SAGS[1 + Math.max(0, Math.min(64, Math.round((0.08 + 0.13 * (1 - run) + 0.06 * v.s[SAG] - 0.8 * Math.abs(v.jerk[i])) * (held && !up ? 250 : 0))))], 0.016);
    if (on) { on.localToWorld(v.p.set(0, WRIST, 0)); D._worldQuat(on, v.q); } else v.q.identity();
    v.s3.setScalar(up && !on ? 1e-4 : m ? px / 0.0556 * Math.max(1, m.B.armW / 3.6) : 1); v.M.compose(v.p, v.q, v.s3); v.cuff.setMatrixAt(i, v.M);
  }
  v.cord.commit();
  v.cuff.instanceMatrix.needsUpdate = true;
  for (let i = 0; i < 6; i++) v.seam.setMatrixAt(i, v.B[i * 3 + 1]);
  v.seam.instanceMatrix.needsUpdate = true;
}

function clues(D, dev, v) {
  const c = dev.st.clue, t0 = c && typeof c.shutter === 'number' ? c.shutter : NaN, near = dev.dist < 14;      // (read from the desk; further off nothing is worked out)
  // a pad has its own pattern at every arm: the ring shows the arm that is passing the desk now
  const i = ((Math.round((Math.PI - v.s[A]) * 6 / TAU) % 6) + 6) % 6, a = near && c && Array.isArray(c.cuff) && Array.isArray(c.cuff[i]) ? c.cuff[i] : null, was = v.beadAt;
  if (t0 === t0 && near) {
    const E = D.game && D.game.entities, now = E && typeof E.serverNow === 'function' ? E.serverNow(performance.now() / 1000) : D.time;
    v.catchDv.uI += glowStep(0.75 * timingGlow(now, t0) * v.s[LIT] - v.catchDv.uI);
  } else if (v.catchDv.uI > 0) v.catchDv.uI += glowStep(-v.catchDv.uI);
  const same = !!a && a[0] === was[0] && a[1] === was[1];
  if (a && !same && v.beadDv.uI <= 0) {                         // (new marks are set in the dark)
    for (let k = 0; k < 2; k++) {
      const w = a[k] * TAU, r = k ? 0.105 : 0.17;
      was[k] = a[k]; v.M.makeTranslation(EYE[0] + r * Math.sin(w), EYE[1] + r * Math.cos(w), EYE[2] + 0.045); v.beads.setMatrixAt(k, v.M);
    }
    v.beads.instanceMatrix.needsUpdate = true;
  }
  if (same || v.beadDv.uI > 0) v.beadDv.uI += glowStep((same ? 0.7 * v.s[LIT] : 0) - v.beadDv.uI);
}

// the numbers that change every frame, in one typed array (a field of an object would be a new box each time): the boom's angle
// and speed, what is left to correct, the walkers' step, how amber, the webs' breath, the last push's angle and speed
const A = 0, W = 1, ERR = 2, STP = 3, AMB = 4, BRE = 5, SA = 6, SW = 7, DT = 8, RUN = 9, LIT = 10,
  SAG = 11, PWL = 12, LOU = 13, BUST = 14, HF = 15, HR = 16, HY = 17, HT = 18;       // how far it sags without power, the pawl is down, the shutters stand open, it has fallen; hinge()'s four

const KIND = {
  tier: 'hero',
  at: [0, 3.2, 0],
  far: true,
  origin: [-0.5, HUB, -0.5],                       // g.ax names the hub's own cell; the ring's middle is that cell's corner (LAYOUT 4.7)
  lod: { build: 90, full: 56, any: 100 }, span: 'well',
  seats: [0, 1, 2, 3, 4, 5].map((i) => { const f = i * TAU / 6; return [R * Math.sin(f), 0.03, -R * Math.cos(f), wrap(-f - Math.PI / 2)]; }),
  pose: 'drover', carried: true,
  standin: { on: 'walk', off: 'watch', mix: [['talk', 0.2], ['watch', 0.1]] },
  demo: { st: { a: 0.35, w: 0.22, sup: 4, sat: 0, jam: 0, slip: 0, louvre: 0, rest: [null, null, null, null, null, null], clue: { shutter: 1.24, cuff: [[0.75, 0.2], [0.3, 0.6], [0.55, 0.8], [0.2, 0.45], [0.75, 0.2], [0.4, 0.7]] } },
    st2: { a: 5.236, w: 0.17, sup: 2, sat: 4, jam: 0, slip: 1, louvre: 1, rest: [null, null, 0.62, null, null, null], clue: { shutter: 1.24, cuff: [[0.75, 0.2], [0.3, 0.6], [0.55, 0.8], [0.2, 0.45], [0.75, 0.2], [0.4, 0.7]] } }, occ: 6 },
  reads: ['a', 'w', 'sup', 'sat', 'jam', 'slip', 'louvre', 'rest'],
  budget: { draws: 13, drawsFar: 4, tris: 30000 },
  view: [4.7, 16.5, 0.1, 0.5, 2.5], detail: [0.2, 1.5, -3.8, 3.6, 0.9, 0.12], cam: [13, 3.4, -0.1],
  beacons: [[0, HUB, 0, 1.2, 'glow'], [0, 8.6, 0, 2.5, DAY, (d) => (d.sm.day || 0) * 0.9]],
  pick: [[-0.75, 6.3, -0.75, 0.75, 8.2, 0.75], [-1.0, 0, 6.0, 0.0, 1.3, 7.0]],
  service: { unjam: ['lever', [0.62, 1.25, 5.9]], restart: ['lever', [0.62, 1.25, 5.9]], _: ['tend', [0.62, 1.1, 5.9]] },
  sound: { r: 22, fn: 'drover' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [];
    // the three spines, from their feet in the vault down to the socket
    SPINES.forEach((a, i) => {
      const p = spine(a);
      if (far) bone.push(sweep(p, (t) => 0.17 - 0.05 * t, { radial: 4, nseg: 5, q: 1 }));
      else {
        const s = spineColumn(p, { q: 0.5, pitch: 0.5, scale: (t) => 1.75 - 0.45 * t, vert: { r: 0.12, proc: 0.24, trans: 0.12 }, back: [0, 1, 0] });
        bone.push(s.bone); chitin.push(s.discs);
        chitin.push(sweep(p.map((v) => [v[0] * 0.95, v[1] - 0.09, v[2] * 0.95]), 0.05, { radial: 5, nseg: 9, q: 1 }));
        bone.push(rootFlare([p[0][0], p[0][1] + 0.06, p[0][2]], [0, -1, 0], 0.17, { q: 0.55, seed: 5 + i, spread: 2.4, h: 0.4, roots: 4 }));
      }
    });
    // the socket: a cup over the ball, lips of scale round its rim, a seam between it and the ball
    bone.push(latheX(far ? [[0.02, 8.02], [0.3, 7.98], [0.52, 7.82], [0.68, 7.52], [0.72, 7.24], [0.64, 7.2], [0.58, 7.4], [0.4, 7.62], [0.02, 7.7]]
      : [[0.02, 7.9], [0.36, 7.82], [0.6, 7.5], [0.66, 7.24], [0.6, 7.2], [0.52, 7.42], [0.02, 7.7]], { seg: far ? 10 : 14, q: 1 }));
    if (!far) {
      // (its back is an armoured one: four rings of scute riding over each other, sutured, and six roots of bone that run down from
      // the crown over them and hook in under the lip; a knot where each spine grows in)
      bone.push(carapace([[0, 8.1, 0], [0.02, 7.85, 0], [0, 7.55, 0], [0, 7.26, 0]], (t) => 0.12 + 0.6 * Math.pow(Math.sin(Math.min(1, t * 1.08) * Math.PI / 2), 0.8) + 0.02 * Math.sin(t * 40), { q: 0.6, n: 4, flare: 0.13, keel: 0.1, overlap: 0.3, radial: 20 }));
      for (let i = 0; i < 6; i++) {
        const a = SPINES[0] + (i + 0.5) / 6 * TAU, f = (r, y, d = 0) => [Math.sin(a + d) * r, y, -Math.cos(a + d) * r], k = i % 2 ? 1 : 0.86;
        bone.push(ribBand([f(0.06, 8.12), f(0.38 * k, 8.07, 0.12), f(0.72, 7.78, 0.05), f(0.86 * k, 7.4, -0.06), f(0.79, 7.08, -0.02), f(0.66, 6.98)], 0.07, { q: 0.5, tip: 0.2, keel: 0.6, k: 0.6, segs: 18 }));
      }
      SPINES.forEach((a, i) => { const p = spine(a)[4]; bone.push(boneKnot([p[0] * 1.04, p[1] + 0.05, p[2] * 1.04], 0.2, { q: 0.6, seed: 61 + i })); });
      chitin.push(plates(ring(0.7, 7.3, 24), { closed: true, n: 12, w: 0.42, len: 0.3, curl: 0.5, q: 0.6, up: [0, 1, 0] }));
      bone.push(knuckles(ring(0.7, 7.2, 24), { closed: true, r: 0.065, pitch: 0.45, q: 0.4, seed: 4 }));
      // the shutters' hinges, a knuckle at each side of the light's way, held off the spines by a strut
      for (const a of WINGS) { const c = -Math.cos(a), d = Math.sin(a); bone.push(longBone([1.42 * d - 0.9 * c, 9.72, 1.42 * c + 0.9 * d], [1.42 * d + 0.9 * c, 9.72, 1.42 * c - 0.9 * d], { q: 0.45, r: 0.05, seed: 77 }), sweep([[1.42 * d, 9.72, 1.42 * c], [1.75 * d, 10.0, 1.75 * c], [1.8 * d, 10.6, 1.8 * c]], (t) => 0.06 + 0.05 * t, { radial: 5, nseg: 4, q: 1 })); }
      // the pawl's bracket; the drive's upper bearing, where the hall's torque comes in through the vault
      { const c = -Math.cos(PAWL_A), d = Math.sin(PAWL_A); bone.push(sweep([[0.45 * d, 7.96, 0.45 * c], [0.7 * d, 8.02, 0.7 * c], [0.86 * d, 7.86, 0.86 * c]], 0.075, { radial: 5, nseg: 4, cap: true, q: 1 })); }
      { const c = -Math.cos(DRIVE), d = Math.sin(DRIVE); bone.push(rootFlare([1.92 * d, 10.42, 1.92 * c], [0, -1, 0], 0.16, { q: 0.5, seed: 33, h: 0.4, roots: 3 })); }
    }
    // the inner kerb: a low bench of bone under a hide of scale - it is what they sit on. It stands a little outside where they sit, so
    // that a skirt falls before it
    bone.push(sweep(ring(SIT_R + 0.05, 0.11), (t) => 0.13 + 0.012 * Math.sin(t * TAU * 12), { closed: true, radial: far ? 4 : 5, nseg: far ? 20 : 38, q: 1 }));
    chitin.push(sweep(ring(SIT_R + 0.03, 0.232), (t) => 0.082 + 0.005 * Math.sin(t * TAU * 15), { closed: true, radial: far ? 3 : 5, nseg: far ? 20 : 38, q: 1 }));
    // the outer kerb: two arcs, open at the gates north and south
    for (const s of [0, Math.PI]) {
      const arc = ring(GATE, 0.04, 26, s - Math.PI / 2 + OPEN, s + Math.PI / 2 - OPEN);
      chitin.push(far ? sweep(arc, 0.12, { radial: 3, nseg: 12, q: 1 }) : carapace(arc, 0.13, { q: 0.45, n: 10, flare: 0.3, keel: 0.2 }));
      // (each arc ends in a tusk that curls up and out beside the gate)
      if (!far) for (const e of [0, arc.length - 1]) {
        const [x, , z] = arc[e], k = 1 / Math.hypot(x, z), d = x > 0 ? -1 : 1;
        bone.push(sweep([[x - d * 0.35, 0.02, z], [x, 0.12, z * 1.01], [x + d * 0.16, 0.42, z * (1 + 0.16 * k)], [x + d * 0.1, 0.8, z * (1 + 0.42 * k)], [x - d * 0.06, 1.02, z * (1 + 0.8 * k)]], (t) => 0.15 * Math.pow(1 - t, 0.7) * (1 + 0.1 * Math.sin(t * 40)) + 0.006, { radial: 5, nseg: 9, cap: true, q: 1 }));
      }
    }
    if (!far) {
      // the track: plates worn hollow by walking; the floor inside the kerb: ribs running in to a boss under the light
      for (let i = 0; i < 18; i++) {
        const a = i / 18 * TAU;
        chitin.push(plateX(1.34, 1.02, { q: 0.22, th: 0.02, bevel: 0.05, dome: -0.012, seams: [1, 0] }).plate.rotateX(-Math.PI / 2).rotateZ(((i * 7) % 5 - 2) * 0.011).rotateX(((i * 3) % 5 - 2) * 0.007).rotateY((i % 3 - 1) * 0.02).translate(0, 0.004, -R).rotateY(-a));
      }
      // (they wind the way the round goes, each out of a knuckle in the kerb's foot; where feet rest they run sunk in the floor, then
      // rise and go into the boss together, thick and thin)
      for (let i = 0; i < 21; i++) {
        const a = i / 21 * TAU, thick = [1, 0.62, 0.8][i % 3], k = 0.075 + 0.03 * Math.sin(i * 2.4), p = [[3.24, 0.03], [3.02, -0.024], [2.42, 0.002], [1.4, k], [0.42, 0.06]].map(([r, y], n) => { const t = n / 4, w = a + (0.75 + 0.2 * (i % 2)) * t * t; return [Math.sin(w) * r, y, -Math.cos(w) * r]; });
        bone.push(ribBand(p, 0.085 * thick, { q: 0.45, up: [0, 1, 0], maxSegs: 20, k: 0.26, width: (t) => 0.72 + 0.45 * Math.sin(Math.PI * Math.min(1, Math.max(0, t - 0.1) / 0.8)) }));
      }
      for (let i = 0; i < 21; i++) { const a = i / 21 * TAU, k = 0.8 + 0.3 * ((i * 5) % 7) / 6; bone.push(latheX([[0.12 * k, -0.02], [0.08 * k, 0.05], [0.03 * k, 0.09 * k]], { seg: 6, q: 1 }).translate(Math.sin(a) * (SIT_R - 0.02), 0, -Math.cos(a) * (SIT_R - 0.02))); }
      bone.push(boneKnot([0, 0.02, 0], 0.56, { q: 0.75, seed: 71, sy: 0.3 }));
      // ---- the console, one growth with the ring: a foot of roots, a waist of armour, a desk of bone that leans to who stands there
      const [cx, cy, cz] = DESK;
      bone.push(rootFlare([cx, 0, cz], [0, 1, 0], 0.17, { q: 0.7, seed: 43, h: 0.42, roots: 5 }));
      chitin.push(carapace([[cx, 0.2, cz], [cx + 0.02, 0.5, cz - 0.02], [cx, 0.78, cz], [cx, 0.96, cz]], (t) => 0.2 - 0.09 * Math.sin(t * 2.6) + 0.2 * Math.pow(t, 3), { q: 0.55, n: 5, flare: 0.2, keel: 0.2 }));
      for (const [x, z] of [[-0.34, 0.2], [0.34, 0.2], [-0.33, -0.2], [0.33, -0.2]]) bone.push(ribBand([[cx + x * 0.45, 0.24, cz + z * 0.5], [cx + x * 0.62, 0.6, cz + z * 0.8], [cx + x * 1.06, 0.86 - z * 0.2, cz + z * 1.02], slope(x, z * 1.05, 0.01)], 0.05, { q: 0.45, tip: 0.5 }));      // (its fingers hold the desk)
      chitin.push(plateX(0.84, 0.56, { q: 0.3, th: 0.035, bevel: 0.05, dome: -0.012, seams: [2, 1] }).plate.rotateX(-Math.PI / 2 + 0.255).translate(cx, cy, cz));
      bone.push(sweep([[-0.42, 0.28], [-0.45, 0], [-0.41, -0.25], [-0.2, -0.31], [0, -0.32], [0.2, -0.31], [0.41, -0.25], [0.45, 0], [0.42, 0.28], [0.2, 0.32], [0, 0.33], [-0.2, 0.32]].map(([x, z]) => slope(x, z, 0.02)), (t) => 0.036 + 0.006 * Math.sin(t * TAU * 9), { closed: true, radial: 5, nseg: 26, q: 1 }));
      // the eye grows from the desk's back edge on two horns; the lap wheel's bracket is on its left side
      for (const d of [-1, 1]) bone.push(ribBand([slope(0.27 * d, -0.31, 0), [cx + 0.27 * d, 1.22, cz - 0.33], [cx + 0.19 * d, 1.36, EYE[2] - 0.01], [cx + 0.13 * d, 1.5, EYE[2] - 0.01]], 0.042, { q: 0.5, tip: 0.35, k: 0.6 }));
      bone.push(sweep(clueRing(0.17).map((p) => [p[0], p[1], EYE[2]]), 0.028, { closed: true, radial: 5, nseg: 16, q: 1 }));
      bone.push(sweep([[cx - 0.4, 0.95, cz], [cx - 0.5, 0.9, cz], [LAP[0] + 0.02, LAP[1], cz]], 0.034, { radial: 5, nseg: 3, cap: true, q: 1 }));
      // a post with a spine's back, and the tendon that runs from it to the ratchet; the clutch pin through it, a ring to pull it by
      const post = [[0.42, 0, 6.0], [0.5, 0.75, 5.98], [0.42, 1.7, 5.9], [0.22, 2.6, 5.55], [0.02, 3.1, 4.95]];
      bone.push(rootFlare([0.42, 0, 6.0], [0, 1, 0], 0.1, { q: 0.6, seed: 41, h: 0.28 }), spineColumn(post, { q: 0.45, pitch: 0.7, scale: (t) => 1.6 - 0.5 * t, vert: { r: 0.085, proc: 0.14 } }).bone);
      chitin.push(sweep(post, (t) => 0.06 - 0.025 * t, { radial: 6, nseg: 10, q: 1 }), sweep(pathCatenary([0.02, 3.1, 4.95], [0.2, 7.5, 0.66], 0.55, 10), 0.026, { radial: 4, nseg: 14, q: 1 }));
      bone.push(boneClamp(post, 0.36, 0.075, { q: 0.5 }), sweep([[0.36, 1.25, 5.92], [0.72, 1.23, 5.98]], (t) => 0.024 - 0.008 * t, { radial: 5, nseg: 2, cap: true, q: 1 }), sweep(Array.from({ length: 10 }, (_, i) => [0.77 + 0.055 * Math.cos(i / 10 * TAU), 1.225 + 0.055 * Math.sin(i / 10 * TAU), 5.99]), 0.013, { closed: true, radial: 4, nseg: 10, q: 1 }));
      // what binds them: three sinews from the desk's waist to the post, two roots along the floor into the tusks
      for (const [y, z, h] of [[0.95, 6.33, 1.5], [0.72, 6.4, 1.0], [0.4, 6.42, 0.62]]) chitin.push(sweep([[-0.36 + y * 0.2, y, z], [0.1, (y + h) / 2 - 0.09, z * 0.5 + 3.02], [0.46, h, 5.95]], (t) => 0.013 + 0.03 * (2 * t - 1) ** 6, { radial: 3, nseg: 5, q: 1 }));
      for (const [a, b, c] of [[[0.5, 0.05, 5.95], [0.98, 0.04, 5.5], [1.12, 0.09, 4.72]], [[-0.72, 0.05, 6.3], [-1.2, 0.03, 5.6], [-1.13, 0.09, 4.72]]]) bone.push(ribBand([a, b, c], 0.055, { q: 0.5, tip: 0.8, k: 0.75, up: [0, 1, 0] }));
      // the lumen cells' sockets, three claws each, in the tusks at the gate
      for (const [x, y, z] of CELLS) for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.5, c = Math.cos(a), d = Math.sin(a); bone.push(sweep([[x + 0.05 * c, 0, z + 0.05 * d], [x + 0.09 * c, y - 0.06, z + 0.09 * d], [x + 0.045 * c, y + 0.07, z + 0.045 * d]], (t) => 0.026 - 0.017 * t, { radial: 4, nseg: 4, q: 1 })); }
    }
    return { base: { bone, chitin } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.B = []; for (let i = 0; i < 24; i++) v.B.push(new THREE.Matrix4());
    v.legDv = { uLL: dev.u.uLL, uGlowC: setHex(new THREE.Color(), GREEN), uGlowI: 0, uBones: v.B };
    v.boneDv = { uLL: dev.u.uLL, uGlowC: v.legDv.uGlowC, uGlowI: 0, uBones: v.B };
    const b = D._mesh(S.g.drovLegs, S.m.mv('bone', 'SKIN'), v.boneDv, v.grp), c = D._mesh(S.g.drovLegsC, S.m.mv('chitin', 'SKIN'), v.legDv, v.grp);
    b.frustumCulled = c.frustumCulled = false;
    D._farGeo(v, b, S.g.drovLegsF); D._farGeo(v, c, S.g.drovLegsCF);
    // the pin: the lit seam in the socket and a wick of light inside the hanging spine - what the drive says of itself
    v.pinDv = { uColor: v.legDv.uGlowC, uI: 0 };
    D._mesh(S.g.drovPin, S.m.glow, v.pinDv, near).renderOrder = 10;
    v.seamDv = { uColor: v.legDv.uGlowC, uI: 0 };
    v.seam = D._inst(S.g.drovSeam, S.m.glow, v.seamDv, 6, near); v.seam.renderOrder = 10;
    // the clues of the desk's two locks
    v.catchDv = { uColor: v.legDv.uGlowC, uI: 0 }; v.beadDv = { uColor: setHex(new THREE.Color(), DAY), uI: 0 };
    D._mesh(S.g.drovCatch, S.m.glow, v.catchDv, near).renderOrder = 10;
    v.beads = D._inst(S.g.drovBead, S.m.glow, v.beadDv, 2, near); v.beads.renderOrder = 10; v.beadAt = [NaN, NaN];
    // the webs between the spines
    v.web = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.24, 0.2, 0.15), uAlpha: 0.5, uVeinC: rawCol(0.45, 0.16, 0.1), uVein: 0.75, uInnerC: rawCol(1, 0.93, 0.78), uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0.001, uK: 1.5 });
    D._mesh(S.g.drovWeb, S.m.mv('membF', 'BREATHE'), v.web, near).renderOrder = 9;
    // the light and its motes
    v.lightDv = { uColor: setHex(new THREE.Color(), DAY), uI: 0 };
    v.light = D._mesh(S.g.drovLight, S.m.glowSoft, v.lightDv, near); v.light.renderOrder = 11;
    v.moteDv = { uColor: setHex(new THREE.Color(), DAY), uI: 0, uSize: 0.035 };
    v.motes = D._points(48, v.moteDv, near, dev.seed); v.motes.position.set(0, 4.2, 0); v.moteS = { on: 1 };
    // the cords, and a cuff over each right sleeve
    v.cord = D._flex(6, 10, 4, S.m.sinew, dev.u, v.att);
    v.cuff = D._inst(S.g.drovCuff, S.m.bone, dev.u, 6, v.att); v.cuff.renderOrder = 0;
    for (const k of ['sit', 'bar', 'jerk', 'jv']) v[k] = new Float64Array(6);
    dev.sm.day = 0.001;
    v.high = new Float64Array(6).fill(0.056 * BAR_PX - 0.054);
    v.s = new Float64Array(19); v.s[SA] = NaN; v.slip = -1;
    v.M = new THREE.Matrix4(); v.p = new THREE.Vector3(); v.t = new THREE.Vector3(); v.q = new THREE.Quaternion(); v.s3 = new THREE.Vector3(1, 1, 1);
    v.gC = [setHex(new THREE.Color(), GREEN), setHex(new THREE.Color(), AMBER)]; v.hex = ''; v.quarter = 0; v.heard = 0;
    const st = dev.st; v.s[A] = Number.isFinite(st.a) ? st.a + 0 : 0.001; v.s[W] = Number.isFinite(st.w) ? st.w + 0 : 0.001;
    for (let i = 0; i < 6; i++) if (restOf(dev, i) >= 0) v.sit[i] = 0.999;
    v.s[LOU] = c01(st.louvre) + 0; v.s[PWL] = st.on === false || c01(st.jam) > 0 ? 1 : 0; v.fell = 0;
    const draw = b.onBeforeRender;
    b.onBeforeRender = function (...a) { fall(D, dev, v); draw.apply(this, a); };
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, jam = c01(st.jam);
    // 1. the boom: a new push is taken up over a second; between pushes the angle runs on
    const a = Number.isFinite(st.a) ? st.a : 0, w = Number.isFinite(st.w) ? st.w : 0;
    if (a !== s[SA] || w !== s[SW]) { s[SA] = a; s[SW] = w; s[ERR] = wrap(a - s[A]); }
    const pwr = c01(dev.pw * 5), live = st.on !== false ? pwr : 0;                    // (without power the hub runs down before the hive says so)
    s[W] += ((live > 0 ? w : 0) - s[W]) * (1 - Math.exp(-dt * 3));
    const fix = s[ERR] * Math.min(1, dt * 3);
    s[ERR] -= fix; s[A] = (s[A] + s[W] * dt + fix + TAU) % TAU;           // (no rare branches here: each first visit would throw the compiled frame away)
    s[STP] = (s[STP] + s[W] * R * STEP * TAU * dt) % TAU;
    // 2. a slip: the ball gives in its socket, so every leg falls back a few degrees together and swings in again
    if ((st.slip | 0) !== v.slip) slipped(D, dev, v, st.slip | 0);
    // 3. the pieces
    const ease = 1 - Math.exp(-dt * 1.6);
    s[SAG] += (1 - pwr - s[SAG]) * ease; s[LOU] += (c01(st.louvre) - s[LOU]) * ease; s[BUST] -= s[BUST] * ease;
    s[PWL] += ((st.on === false && pwr > 0 || jam > 0 ? 1 : 0) - s[PWL]) * (1 - Math.exp(-dt * 5));        // (it drops when the ratchet is locked, and it is what has jammed)
    s[DT] = dt; pieces(v, st);
    // 4. the light: the hive's own (its colour from the Looks), amber while jammed; the webs breathe while it is driven
    const run = Math.min(1, s[W] * 6), hex = dev.cfg && dev.cfg.arms ? dev.cfg.arms : GREEN;
    if (hex !== v.hex) { v.hex = hex; setHex(v.gC[0], hex); }
    s[AMB] += (jam - s[AMB]) * (1 - Math.exp(-dt * 1.5));
    const G = v.legDv.uGlowC, g0 = v.gC[0], g1 = v.gC[1], am = s[AMB];
    G.r = g0.r + (g1.r - g0.r) * am; G.g = g0.g + (g1.g - g0.g) * am; G.b = g0.b + (g1.b - g0.b) * am;
    // (locked or stopped the light sinks to an ember; without power it goes out)
    const lit = (0.03 + pwr * (jam > 0 ? 0.97 : st.on !== false ? 0.97 : 0.22)) * dev.glowK;       // (a jam burns amber as long as there is power)
    s[LIT] = lit;
    v.legDv.uGlowI += glowStep((0.12 + 0.38 * run + 0.6 * jam) * lit - v.legDv.uGlowI);
    v.pinDv.uI += glowStep((0.18 + 0.28 * run + 0.3 * jam) * lit - v.pinDv.uI);
    v.seamDv.uI += glowStep((0.25 + 0.5 * run + 0.6 * jam) * lit - v.seamDv.uI);
    v.boneDv.uGlowI += glowStep((0.05 + 0.1 * run) * lit - v.boneDv.uGlowI);
    pulseStep(dev, 0.2, f);
    s[BRE] += ((0.012 + 0.035 * run) * (1 - jam) - s[BRE]) * (1 - Math.exp(-dt));
    v.web.uPh = dev.ph; v.web.uAmp = s[BRE];
    // 5. the sky
    const day = c01((D.U.uDaylight.value - 0.12) * 1.3), hz = dev.cfg && Number.isFinite(dev.cfg.haze) ? c01(dev.cfg.haze) : 0.4;
    dev.sm.day = day;
    v.web.uInner += glowStep(0.35 * day - v.web.uInner);
    // (the wings let a third more of it by, and what falls through spreads wider)
    v.lightDv.uI += glowStep(day * (0.16 + 0.3 * hz) * (0.5 + 0.5 * s[LOU]) * dev.look.hazeK - v.lightDv.uI);
    const wide = 0.62 + 0.38 * s[LOU], S3 = v.light.scale; if (S3.x !== wide) { S3.x = wide; S3.z = wide; }
    v.moteDv.uI += glowStep((day > 0.3 ? 0.85 * day : 0) * Math.min(1.4, dev.look.sparksK) - v.moteDv.uI);
    if (!f.full) return;
    clues(D, dev, v);
    v.moteS.on = 0.4 + 0.6 * run;
    D._stepCloud(v.motes, f, 0.95, 4.0, v.moteS);
    v.quarter = Math.floor(s[A] / TAU * 4) | 0;
    // 6. the cords: from each tip to her sleeve; nobody there: a short end hangs
    s[RUN] = run; cords(D, dev, v);
  },

  // where a slot's woman is this frame (world), from the floor: on the track under her arm, or on the kerb where she sat down
  slotFrame(D, dev, slot, out) {
    const v = dev.vis, L = v && v.sit ? v : null, st = dev.st;
    const f = L ? v.s[A] + slot * TAU / 6 : (Number.isFinite(st.a) ? st.a : 0) + slot * TAU / 6, r0 = restOf(dev, slot), k = L ? L.sit[slot] : r0 >= 0 ? 1 : 0;
    const e = k * k * (3 - 2 * k), g = r0 >= 0 ? f + wrap(r0 - f) * Math.min(1, k * 6) : f, r = R + (SIT_R - R) * e;
    out.p.x = r * Math.sin(g); out.p.y = 0.03; out.p.z = -r * Math.cos(g);
    D._toWorld(dev, out.p);
    out.yaw = wrap(dev.yaw - g - Math.PI / 2 - Math.PI / 2 * e);
    return out;
  },

  // the daylight that comes down the shaft lights the machine from its middle; at night only the pin's own faint light does
  lamp(D, dev, o) {
    const day = dev.sm.day || 0;
    o.x = dev.ox; o.y = dev.oy + 5.6; o.z = dev.oz;
    o.want = 0.2 * dev.vis.s[LIT] + (0.35 + 0.2 * dev.vis.s[LOU]) * day; o.col = day > 0.12 ? dev.vis.lightDv.uColor : dev.vis.legDv.uGlowC;
  },

  hx(D, dev, v, s, out, f) {
    if (!v.sit) return;
    out.sat = v.sit[s]; out.sup = v.bar[s];
    out.sp = v.sit[s] > 0.5 ? 0.001 : v.s[W] * R;
  },

  onFx(D, dev, v, m) {
    if (v && m.kind === 'hollow_jam') for (let i = 0; i < 6; i++) v.jv[i] -= 0.8;
  },
};
export default KIND;

// its voice: a low groan of bone at every quarter turn, the cords' faint whistle while it goes
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter(), wg = c.createGain(), w = c.createOscillator();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 27 + dev.seed % 4; lp.type = 'lowpass'; lp.frequency.value = 110;
    wg.gain.value = 0; w.type = 'sine'; w.frequency.value = 610 + dev.seed % 40;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); w.connect(wg); wg.connect(au.master); o.start(); w.start();
    dev.snd = { gain, wg, nodes: [o, lp, gain, w, wg] };
  }
  const run = v ? Math.min(1, v.s[W] * 5) : 0;
  dev.snd.gain.gain.setTargetAtTime(0.045 * k * run, c.currentTime, 0.4);
  dev.snd.wg.gain.setTargetAtTime(0.0025 * k * run * (0.6 + 0.4 * Math.sin(f.t * 0.7)), c.currentTime, 0.3);
  if (v && v.quarter !== v.heard) { v.heard = v.quarter; const e = au.vol.effects; if (e > 0.01) au._burst(170, 0.35, 0.09 * k / e, 5); }
}

// kind_bloom.js - the Root Bloom: one root comes up through the floor at the bed's foot and splits. One limb runs forward under
// the bed, its ribs opening upward (the trough she lies in) and its end splayed into claws round the place for her head; the other
// climbs past her feet and leans back over her as a crook of vertebrae, five bone hooks under it, a flask of living glass on
// each. Where the two limbs part hangs the separator: a sac that turns. One seat, tier 'standard'.
//
// WHAT EACH PART SHOWS: a flask's size and the coral in it - st.fl (how much bloom is set; a cut one is a small bud and swells
// again; ripe, it sinks on its hook and sheds a lit splinter now and then); the one grey, drooping coral - st.wth; the separator's
// turning - st.sep, backward while her blood runs home; the two lines - st.ln (0 out: they hang from the rim, dark; 1 in; 2 running
// home) and the blood moving in them - st.col; the thorn on the rim - st.tn (1 up: a tonic waits; 2 it has just been given);
// the flasks that were cut down and stand in the rack past her feet, true in number, each carried there from its hook by a sinew
// of the arch, and lifted off one by one - st.tray;
// the ichor in the cup on the other side and in the lit seam a ringed feeder carries it up to - st.dry (1: both go dim);
// the pad under her head - her own head: it bears it, turns with it, and runs on the keel to where she is tall enough to need it;
// the frost on the glass - st.chill; the lit seam - does it work; her knees (the pose's `ach`) - st.mob.
//
// She lies head toward the facing (-z), feet toward +z, over the anchor's cell and the foot bar's: the blocks' own place (hive2/deck2.py).
// What of the machine is near her stands clear of every body from 1.50 to 1.92 m (measured: the devkit's check_fit.py).
import * as THREE from 'three';
import { setHex, rawCol, mergeX, sweep, sac, ribBand, longBone, vertebralArch, rootFlare, boneKnot, pathArc, tendonWrap,
  webbing, ribTube, tubeGrid } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

const c01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);  // (a missing or junk value: 0)

// ---- the plan of the body, in metres (x to her left as she lies, y up, z toward her feet)
const SEAT_Y = 0.5, SEAT_Z = 0.845;                 // her place (dev_bloom.Bloom.body_at at 1.67 m)
const ARCH = [[0, 0.04, 1.5], [0, 0.55, 1.59], [0, 1.2, 1.56], [0, 1.95, 1.33], [0, 2.46, 0.86], [0, 2.6, 0.3], [0, 2.46, -0.25], [0, 2.16, -0.6]];
const SEP = [0, 1.14, 1.2], SEP_R = 0.15;          // the separator, over her feet
const N = 5, FH = 0.46, FR = 0.15, SAG = 0.16;     // a ripe flask's height and belly; how far it stretches when it is ripe
// the five flasks: where each one's neck leaves its hook (none in line: they hang where the canopy lets them)
const HANG = [[-0.29, 1.98, 0.98], [0.3, 2.06, 0.66], [-0.31, 2.14, 0.3], [0.29, 2.03, -0.04], [-0.22, 1.96, -0.42]];
// the trough's ribs, foot to head: [z, how high they stand]
const TROUGH = [[1.32, 1.06], [1.1, 0.93], [0.87, 0.8], [0.64, 0.7], [0.4, 0.68], [0.16, 0.76], [-0.08, 0.88], [-0.32, 1.0]];
const THORN = [0.722, 0.5, 0.352];                 // the thorn's root: on the fifth rib, beside her upper arm
const REST = [-0.72, 0.68, 1.045];                 // where a line's tip hangs when it is out of her: over a rib of the rim (mirrored)

// past her feet, one each side of the root: the rack the cut flasks stand in (its middle, at their feet's height), and the cup the hive's ichor stands in
const RACK = [0.47, 0.9, 1.61], CUP = [-0.46, 0.84, 1.57], CUP_H = 0.17, NRACK = 3, RACKED = 0.78;
const SLOT = [0, 1, 2].map((i) => [RACK[0] + 0.152 * Math.cos(i * TAU / 3 + 0.5 * Math.PI), RACK[2] + 0.152 * Math.sin(i * TAU / 3 + 0.5 * Math.PI)]);
const HEAD_S = 0.0522, KEEL_Y = 0.07, PAD0 = [-1, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0.27, -0.13];  // her head's size at 1.67 m (a skin's pixel); the keel's back;
//   the pad's axes and place when nobody lies here

const CURVE = new THREE.CatmullRomCurve3(ARCH.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const on = (t, dx = 0, dy = 0, dz = 0) => { const p = CURVE.getPointAt(t); return [p.x + dx, p.y + dy, p.z + dz]; };
// the arch's length fraction over a z of its level part (for the hooks' roots)
const overZ = (z) => { let b = 0.5, d = 9; for (let t = 0.42; t <= 1; t += 0.01) { const e = Math.abs(CURVE.getPointAt(t).z - z); if (e < d) { d = e; b = t; } } return b; };
const HOOKS = HANG.map((h) => { const a = on(overZ(h[2])); return [a, [h[0] * 0.55, a[1] + 0.02, (a[2] + h[2]) / 2], [h[0] * 1.02, (a[1] + h[1]) / 2 + 0.1, h[2]], [h[0], h[1] + 0.02, h[2]]]; });
// the canopy's short ribs, three pairs, no two alike: they carry the web over her
const RIBS = [];
for (const [t, out, drop] of [[0.5, 0.52, 0.3], [0.66, 0.6, 0.24], [0.83, 0.54, 0.34]]) {
  for (const s of [-1, 1]) { const a = on(t), k = s < 0 ? 1 : 0.93; RIBS.push([a, [s * out * 0.5 * k, a[1] + 0.05, a[2] - 0.03], [s * out * k, a[1] - drop * 0.35, a[2] - 0.06], [s * out * 1.12 * k, a[1] - drop, a[2] - 0.04]]); }
}

// ---- the flask: a neck, two swollen bellies and the waist between them, three lobes winding down it (from its neck at y 0 down
// to its foot at -FH). [height fraction from the neck, radius over FR]
const PROFILE = [[0, 0.25], [0.12, 0.21], [0.24, 0.23], [0.34, 0.56], [0.43, 0.76], [0.52, 0.62], [0.64, 0.92], [0.78, 1.0], [0.91, 0.7], [1, 0.05]];
const belly = (t) => { let i = 0; while (i < PROFILE.length - 2 && t > PROFILE[i + 1][0]) i++; const u = (t - PROFILE[i][0]) / (PROFILE[i + 1][0] - PROFILE[i][0]); return PROFILE[i][1] + (PROFILE[i + 1][1] - PROFILE[i][1]) * u * u * (3 - 2 * u); };
// the coral: fronds, five to a flask, each a small crystal thicket one unit high; each comes up at its own time as the flask fills
const FRONDS = 5, SPLINTER = N * FRONDS, CUT = SPLINTER + 1, BODIES = CUT + NRACK, ALL = BODIES + N;
// [its share of the flask's height, its lean outward, how far from the middle of the floor]
const FROND = [[0.74, 0, 0], [0.54, 0.2, 0.026], [0.6, 0.17, 0.028], [0.42, 0.27, 0.03], [0.48, 0.23, 0.026]];
function frond() {
  const list = [], limb = (a, b, r0, r1) => list.push(sweep([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.02, (a[2] + b[2]) / 2], b], (t) => r0 + (r1 - r0) * t, { radial: 3, nseg: 1, q: 1 }));
  limb([0, 0, 0], [0.02, 0.44, 0.01], 0.085, 0.06);
  for (let i = 0; i < 3; i++) {
    const a = i / 3 * TAU + 0.5, c = Math.cos(a), sn = Math.sin(a), y = 0.3 + i * 0.07, tip = [c * 0.25, y + 0.33, sn * 0.25];
    limb([0.012, y, 0.006], tip, 0.062, 0.042);
    for (const d of [-0.7, 0.6]) limb([tip[0] * 0.92, tip[1] - 0.03, tip[2] * 0.92], [Math.cos(a + d) * 0.3, tip[1] + 0.26 - 0.05 * i, Math.sin(a + d) * 0.3], 0.044, 0.004);
  }
  return mergeX(list);
}
// ---- shapes with animated channels or instances: made once for the kind (never through parts(), which keeps no channel)
function shapes(g) {
  if (g.bloomWeb) return;
  // (both faces in one draw: it is seen from over it and from her place)
  g.bloomWeb = mergeX([0, 1, 2, 3, 4, 5, 6, 7].map((i) => webbing(RIBS[i >> 1], RIBS[(i >> 1) + 2], { q: 1, nu: 8, nv: 3, sag: 0.07, sagDir: [0, -1, 0], ties: 2, flip: i % 2 === 1, aK: i })));
  g.bloomFlask = tubeGrid([[0, 0, 0], [0.004, -FH * 0.5, 0.006], [0, -FH, 0]], (t, a) => belly(t) * FR * (1 + 0.17 * Math.sin(Math.PI * Math.min(1, t * 1.1)) * Math.cos(3 * a - 4.2 * t)),
    { ts: [0, 0.12, 0.22, 0.32, 0.42, 0.53, 0.65, 0.78, 0.91, 1], radial: 10, q: 1, up: [1, 0, 0] });
  g.bloomFrond = frond();
  g.bloomFrondFar = sweep([[0, 0, 0], [0, 0.5, 0], [0, 1, 0]], (t) => 0.06 + 0.3 * Math.sin(Math.PI * t), { radial: 4, nseg: 3, q: 1 });
  g.bloomSac = sac({ r: [SEP_R, SEP_R * 1.15, SEP_R], q: 0.7, lobes: [[1.5, 0.4, 0.24, 0.5], [1.7, 2.5, 0.2, 0.45], [1.45, 4.5, 0.26, 0.5]], pinch: [[0.82, 0.3]], stalk: 0 });
  // the pad: five bolsters of dark sinew across, in the frame of her head (x across, y to her crown, z behind it: her skull at z 0)
  const pad = [];
  for (let i = 0; i < 5; i++) { const y = -0.13 + i * 0.082, w = 0.27 + 0.03 * Math.sin(Math.PI * (i + 0.5) / 5); pad.push(sweep([[-w, y, -0.035], [-w * 0.76, y, 0.034], [0, y + 0.006, 0.042], [w * 0.76, y, 0.034], [w, y, -0.035]], (t) => 0.014 + 0.022 * Math.sin(Math.PI * t), { radial: 5, nseg: 5, q: 1, aK: 0 })); }
  pad.push(sweep([[0, -0.15, 0.06], [0, 0.03, 0.078], [0, 0.22, 0.06]], (t) => 0.022 + 0.03 * Math.sin(Math.PI * t), { radial: 5, nseg: 4, q: 1 }));
  // what bears it: a knuckled neck one unit high, wide where it rides the keel
  pad.push(sweep([[0, 0, 0], [0, 0.5, 0], [0, 1, 0]], (t) => 0.05 - 0.018 * t + 0.045 * Math.exp(-((t / 0.2) ** 2)) + 0.012 * Math.sin(t * 18), { radial: 5, nseg: 7, q: 1, aK: 1 }));
  pad.push(ribBand([[0, 0, 0], [0.02, 0.11, 0], [0.005, 0.22, 0], [-0.07, 0.31, 0]], 0.036, { q: 0.8, tip: 0.08, keelSide: 1, up: [0, 0, 1], aK: 2 }));
  // the sinew that carries a cut flask: one unit long, from the arch (0) to the knot that has it by the neck (1)
  pad.push(sweep([[0, 0, 0], [0, 0.5, 0], [0, 1, 0]], (t) => 0.02 - 0.008 * t + 0.034 * Math.exp(-(((t - 0.96) / 0.06) ** 2)), { radial: 4, nseg: 6, q: 1, aK: 3 }));
  g.bloomMoves = mergeX(pad);
}
// one instance out of Q: at (x, y, z), leaning l toward azimuth a, wide w and high h (numbers in a scratch array, not as
// arguments: those would each be a new object a frame)
const Q = new Float64Array(7);
function lay(M, i) {
  const x = Q[0], y = Q[1], z = Q[2], a = Q[3], l = Q[4], w = Q[5], h = Q[6];
  const c = Math.cos(a), sn = Math.sin(a), cl = Math.cos(l), sl = Math.sin(l), k = i * 16;
  M[k] = w * c; M[k + 1] = 0; M[k + 2] = -w * sn; M[k + 3] = 0;
  M[k + 4] = h * sn * sl; M[k + 5] = h * cl; M[k + 6] = h * c * sl; M[k + 7] = 0;
  M[k + 8] = w * sn * cl; M[k + 9] = -w * sl; M[k + 10] = w * c * cl; M[k + 11] = 0;
  M[k + 12] = x; M[k + 13] = y; M[k + 14] = z; M[k + 15] = 1;
}
const W = new Float64Array(18), T = new Float64Array(3), HOOK_OF = { i: 0 };    // (scratch of `way`: seldom called, so nothing is passed that V8 would box)
const ELBOW = ['elbowL', 'elbowR'];

const KIND = {
  tier: 'standard',
  at: [0, 1.2, 0.45],
  far: true,
  batch: true,
  ownGlow: true,
  seats: [seat(0, SEAT_Y, SEAT_Z)], pose: 'bloom',
  standin: { on: 'endure', off: 'doze', night: 'doze', mix: [['watch', 0.2], ['despair', 0.1]] },
  crown: { at: [0, 2.2, -0.45], n: 1, slack: 1.05 },
  demo: { st: { mob: 1, col: 1, fl: [1, 1, 0.5, 0.2, 0], sep: 1, chill: 0, wth: -1, ln: 1, tn: 0, tray: 2, dry: 0 }, st2: { mob: 1, col: 0.6, fl: [1, 0.9, 1, 0.7, 0.4], sep: 0.7, chill: 0, wth: 3, ln: 1, tn: 1, tray: 3, dry: 1 }, occ: 1 },
  reads: ['on', 'mob', 'col', 'fl', 'sep', 'chill', 'wth', 'ln', 'tn', 'tray', 'dry'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.35, 4.1, 0.16, 0.75, 2.5], detail: [0, 1.75, 0.35, 1.9, 0.9, 0.05], cam: [4.4, 1.9, -0.1],
  beacons: [[0, 1.9, 0.3, 1.4, 'bloom']],
  pick: [[-0.76, 0, -0.62, 0.76, 1.0, 1.6], [-0.5, 1.4, -0.6, 0.5, 2.7, 1.7]],
  // where a unit's hands go: the nearest flask over the head end, and the two outer claws beside the head's hollow. Never a point on her
  // the loading arm's two points, from above (devkit LESSONS 138): cut flasks out of the rack, ichor into the cup; both past her feet
  out: [RACK[0], RACK[1], RACK[2]], in: [CUP[0], CUP[1] + CUP_H, CUP[2]],
  service: { cut: ['reach_up', [-0.22, 1.64, -0.48], 'flask'], tonic: ['tend', [0.6, 0.46, -0.6]], grow: ['tend', [-0.6, 0.46, -0.6]],
    restart: ['tap', [-0.6, 0.46, -0.6], null], _: ['tend', [0.6, 0.46, -0.6]] },
  sound: { r: 14 },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], glow = [], qb = far ? q : 0.75;
    // the arch: vertebrae shoulder to shoulder on a dark cord, out of a root that grips the floor, its end split into two claws
    if (far) bone.push(sweep(ARCH, (t) => 0.13 - 0.07 * t, { radial: 5, segs: 10, knot: 0.4, q: 1 }));
    else {
      bone.push(vertebralArch(ARCH, { q: 0.42, pitch: 0.255, scale: (t) => 1.25 - 0.6 * t, vert: { r: 0.098, h: 0.2, proc: 0.08, trans: 0.085 }, back: [0, 0, 1] }));
      chitin.push(sweep(ARCH, (t) => 0.09 - 0.045 * t, { radial: 5, segs: 5 }));
    }
    bone.push(rootFlare([0, 0, 1.48], [0, 1, 0], 0.13, { q: far ? q : 0.55, seed: 5, spread: 2.4, h: 0.32 }));
    for (const s of [-1, 1]) bone.push(ribBand([on(0.95), on(1, s * 0.05), on(1, s * 0.13, -0.16, -0.1), on(1, s * 0.09, -0.3, -0.06)], 0.045, { q: far ? 0.4 : 0.6, tip: 0.1, keelSide: s, up: [0, 0, 1] }));
    // the trough: a knuckled keel out of the root, and ribs that stand up out of it on both sides, clear of her arms
    chitin.push(sweep([[0, 0.2, 1.46], [0, 0.1, 1.2], [0, 0.08, 0.5], [0, 0.085, -0.5]], (t) => 0.075 - 0.02 * t - 0.05 * c01((t - 0.86) / 0.14), { radial: far ? 4 : 5, segs: far ? 4 : 10, q: 1, knot: 0.19 }));
    TROUGH.forEach(([z, h], i) => {
      if (far && i % 2) return;
      for (const s of [-1, 1]) {
        const top = h * (s < 0 ? 1 : 0.95), y2 = 0.42 + (top - 0.42) * 0.5;
        bone.push(ribBand([[0, 0.09, z], [s * 0.3, 0.075, z], [s * 0.57, 0.17, z - 0.01], [s * 0.69, 0.42, z - 0.02], [s * 0.725, y2, z - 0.05], [s * (0.735 + 0.03 * (i % 3)), top, z - 0.11]], far ? 0.055 : 0.045, { q: far ? 0.4 : 0.62, segs: 12, tip: 0.12, k: 0.4, keelSide: s, up: [0, 0, 1], twist: 0.2 * s, aK: i }));
      }
    });
    // the keel's end, splayed: two long claws beside the hollow for her head, three short ones under it
    for (const s of [-1, 1]) bone.push(ribBand([[0, 0.085, -0.3], [s * 0.3, 0.085, -0.44], [s * 0.53, 0.2, -0.56], [s * 0.61, 0.46, -0.61], [s * 0.56, 0.72, -0.64]], 0.05, { q: far ? 0.4 : 0.62, tip: 0.1, k: 0.4, keelSide: s, up: [0, 0, 1] }));
    if (!far) for (const x of [-0.24, 0.02, 0.27]) bone.push(ribBand([[x * 0.2, 0.085, -0.3], [x * 0.7, 0.075, -0.48], [x, 0.13, -0.67]], 0.036, { q: 0.55, tip: 0.1, keelSide: 1, up: [0, 1, 0] }));
    // (the pad under her head moves with it: build. Far off, a still one stands for it)
    if (far) chitin.push(sac({ r: [0.27, 0.05, 0.22], seg: 8, ring: 5, stalk: 0, q: 1 }).translate(0, 0.2, -0.13));
    // the rack for the cut flasks: a basket of dark sinew on an arm of the foot bar's bone, three claws round it
    if (far) chitin.push(sac({ r: [0.28, 0.035, 0.26], seg: 8, ring: 5, stalk: 0, q: 1 }).translate(RACK[0], RACK[1] - 0.034, RACK[2]));
    else {
      chitin.push(sweep(pathArc([RACK[0], RACK[1] + 0.012, RACK[2]], 0.268, 0, TAU, 12), 0.02, { closed: true, radial: 4, nseg: 11, q: 1, knot: 0.153 }));
      for (let i = 0; i < 6; i++) { const a = (i % 3) * TAU / 6 + 0.26, d = i < 3 ? 0.085 : -0.085, w = 0.25, c = Math.cos(a), sn = Math.sin(a), at = (u, y) => [RACK[0] + c * u - sn * d, RACK[1] + y, RACK[2] + sn * u + c * d]; chitin.push(sweep([at(-w, 0.012), at(0, -0.022 - 0.004 * (i % 3)), at(w, 0.012)], 0.012, { radial: 3, nseg: 3, q: 1 })); }
    }
    bone.push(ribBand([[0.26, 0.68, 1.46], [0.33, 0.78, 1.5], [0.46, 0.83, 1.6], [0.6, 0.845, 1.68]], 0.045, { q: far ? 0.4 : 0.55, tip: 0.3, keelSide: -1, up: [0, 0, 1] }));
    for (let i = 0; i < 3; i++) { const a = i * TAU / 3 - 0.5 * Math.PI, c = Math.cos(a), sn = Math.sin(a), R = (r, y) => [RACK[0] + c * r, RACK[1] + y, RACK[2] + sn * r]; bone.push(ribBand([R(0.1, -0.06), R(0.27, -0.03), R(0.315, 0.07), R(0.27, 0.2)], 0.028, { q: far ? 0.3 : 0.5, tip: 0.1, up: [0, 1, 0] })); }
    // the ichor's cup on the other side, and the feeder that drinks from it into the arch
    chitin.push(sweep([[CUP[0], CUP[1] - 0.03, CUP[2]], [CUP[0], CUP[1] + 0.09, CUP[2]], [CUP[0], CUP[1] + CUP_H + 0.02, CUP[2]]], (t) => 0.03 + 0.108 * Math.sqrt(t) + 0.008 * Math.sin(t * 25), { radial: far ? 5 : 9, nseg: far ? 2 : 6, q: 1 }));
    bone.push(ribBand([[-0.26, 0.68, 1.46], [-0.33, 0.75, 1.5], [-0.46, 0.8, 1.58], [-0.6, 0.87, 1.63], [-0.63, 1.0, 1.62]], 0.045, { q: far ? 0.4 : 0.55, tip: 0.12, keelSide: -1, up: [0, 0, 1] }));
    if (!far) for (const a of [0.6, 2.4]) { const c = Math.cos(a), sn = Math.sin(a); bone.push(ribBand([[CUP[0], CUP[1] - 0.045, CUP[2]], [CUP[0] + c * 0.1, CUP[1] + 0.01, CUP[2] + sn * 0.1], [CUP[0] + c * 0.155, CUP[1] + 0.13, CUP[2] + sn * 0.155], [CUP[0] + c * 0.13, CUP[1] + 0.25, CUP[2] + sn * 0.13]], 0.024, { q: 0.5, tip: 0.1, up: [0, 1, 0] })); }
    chitin.push(ribTube([[CUP[0], CUP[1] - 0.02, CUP[2]], [-0.4, 0.72, 1.63], [-0.22, 0.68, 1.69], on(0.16, -0.1, 0, 0.03), on(0.25, -0.05, 0, -0.07)], 0.022, { ribs: far ? 2 : 12, ribAmp: 0.45, radial: far ? 3 : 5, q: 0.5 }));
    // her bed: eight bolsters of dark sinew across, on a slab that pairs of short ribs hold up from the keel
    for (let i = 0; i < (far ? 0 : 7); i++) { const z = 0.345 + i * 0.089; chitin.push(sweep([[-0.35, 0.385, z - 0.01], [-0.26, 0.42, z], [0, 0.42, z + 0.008], [0.26, 0.42, z], [0.35, 0.385, z - 0.01]], (t) => 0.02 + 0.016 * Math.sin(Math.PI * t), { radial: 5, nseg: 5, q: 1 })); }
    chitin.push(sac({ r: [0.32, 0.05, 0.33], seg: 14, ring: 7, stalk: 0, sq: [0.5, 0.6], q: far ? 0.4 : 0.8 }).translate(0, 0.385, 0.615));
    for (const z of far ? [0.58] : [0.33, 0.6, 0.86]) for (const s of [-1, 1]) bone.push(ribBand([[0, 0.1, z], [s * 0.13, 0.2, z], [s * 0.27, 0.37, z - 0.03]], 0.04, { q: far ? 0.3 : 0.5, tip: 0.3, keelSide: s, up: [0, 0, 1] }));
    // the foot bar: four ridges between two bones; every woman's soles come to it (dev_bloom.body_at)
    for (let i = 0; i < 4; i++) { if (far && i % 2) continue; const y = 0.53 + i * 0.07; chitin.push(sweep([[-0.31, y + 0.02, 1.43], [-0.22, y, 1.381], [0, y - 0.01, 1.376], [0.22, y, 1.381], [0.31, y + 0.02, 1.43]], 0.03, { radial: far ? 3 : 5, segs: 8, q: 1, knot: 0.155 })); }
    for (const s of [-1, 1]) bone.push(longBone([s * 0.1, 0.13, 1.42], [s * 0.3, 0.83, 1.47], { q: far ? 0.3 : 0.5, r: 0.034, seed: 3 + s }));
    for (const [z, s] of [[-0.3, 6], [0.55, 7]]) bone.push(rootFlare([0, 0, z], [0, 1, 0], 0.06, { q: far ? 0.3 : 0.4, seed: s, spread: 2.6, h: 0.12, roots: 4 }));
    // the canopy's ribs, a knot where each pair leaves the arch
    RIBS.forEach((r, i) => bone.push(ribBand(r, 0.032, { q: far ? q : 0.62, segs: 8, tip: 0.12, keelSide: i % 2 ? 1 : -1, up: [0, 1, 0], aK: i })));
    if (!far) for (const t of [0.5, 0.66, 0.83]) bone.push(boneKnot(on(t, 0, -0.02), 0.075, { q: 0.35, seed: 20 + t * 10, sx: 1.25 }));
    // five hooks, tendon-bound to the arch; each grips a neck of glass: a knuckled collar and three claws closing round it
    HOOKS.forEach((h, i) => {
      bone.push(sweep(h, (t) => 0.026 - 0.01 * t, { radial: 4, segs: 8, q: far ? 0.5 : 0.8, knot: 0.14 }));
      const p = HANG[i];
      if (!far) chitin.push(sweep(pathArc([p[0], p[1] - 0.035, p[2]], 0.052, 0, TAU, 10), 0.016, { closed: true, radial: 4, nseg: 6, q: 1, knot: 0.09 }));
      for (let c = 0; c < 3; c++) {
        const a = c / 3 * TAU + i * 0.9, at = (rad, y) => [p[0] + Math.cos(a) * rad, p[1] + y, p[2] + Math.sin(a) * rad];
        bone.push(sweep([at(0.004, 0.05), at(0.058, 0.03), at(0.072, -0.05), at(0.047, -0.115)], (t) => 0.018 - 0.016 * t, { radial: 4, nseg: far ? 2 : 3, q: 1 }));
      }
      if (!far) chitin.push(tendonWrap(h, 0.02, 0.2, 0.027, { q: 0.2, turns: 0.9, a0: i }));
    });
    // the separator's yoke, and the ringed feeder from it up the arch to the flasks
    const top = [SEP[0], SEP[1] + SEP_R * 1.15 + 0.04, SEP[2]];
    bone.push(longBone(on(0.36), top, { q: far ? q : 0.5, r: 0.026, seed: 2 }), boneKnot(top, 0.045, { q: far ? q : 0.35, seed: 9 }));
    chitin.push(ribTube([on(0.2, 0.07, 0, -0.08), on(0.34, 0.13, 0, -0.08), on(0.48, 0.12, 0, -0.04), on(0.64, 0.1, -0.05), on(0.8, 0.05, -0.05)], 0.024, { ribs: far ? 2 : 9, ribAmp: 0.45, radial: far ? 3 : 5, q: far ? 0.5 : 0.5 }));
    // the feed's lit seam, along the cord's belly from the root to the last hook
    glow.push(sweep([0.12, 0.3, 0.45, 0.6, 0.75, 0.93].map((t) => { const p = CURVE.getPointAt(t), g = CURVE.getTangentAt(t), r = 0.128 - 0.062 * t; return [0, p.y - Math.abs(g.z) * r, p.z - Math.abs(g.y) * r]; }), 0.007, { radial: 3, segs: far ? 6 : 10, q: 1 }));
    // the ichor's light in the cup, ring in ring
    for (const [r, y] of far ? [[0.08, 0.1]] : [[0.095, 0.125], [0.05, 0.12]]) glow.push(sweep(pathArc([CUP[0], CUP[1] + y, CUP[2]], r, 0, TAU, 10), 0.011, { closed: true, radial: 3, nseg: 6, q: 1 }));
    return { base: { bone, chitin, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.2, 0.15), uAlpha: 0.6, uVeinC: rawCol(0.4, 0.16, 0.1), uVein: 0.7, uInnerC: dev.u.uGlowC, uInner: 0.001, uSeed: dev.seed % 13, uPh: 0.001, uAmp: 0.001, uK: 1.5 });
    D._mesh(S.g.bloomWeb, S.m.mv('membF', 'BREATHE'), v.webDv, near).renderOrder = 8;
    // the coral: every frond of the five flasks, the falling splinter, and (far) one body a flask, in one draw
    v.coralC = new THREE.Color(); v.coralHex = '';
    v.coralDv = { uLL: dev.u.uLL, uColor: v.coralC, uI: 0.01 };
    v.coral = D._inst(S.g.bloomFrond, S.m.cryst, v.coralDv, ALL, v.grp, true);
    v.coral.instanceMatrix.array.fill(0);
    D._farGeo(v, v.coral, S.g.bloomFrondFar);
    // the glass: living, veined red in a green skin, lit from within by what it holds
    v.glassC = new THREE.Color(); v.glassHex = '';
    v.glassDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.1, 0.24, 0.13), uAlpha: 0.34, uVeinC: rawCol(0.5, 0.07, 0.08), uVein: 0.75, uInnerC: v.glassC, uInner: 0.001, uSeed: dev.seed % 11 }, true);
    v.glass = D._inst(S.g.bloomFlask, S.m.membF, v.glassDv, N + NRACK, near, true);
    v.glass.renderOrder = 9;
    // the separator on its yoke
    v.rotor = new THREE.Group(); v.rotor.position.set(SEP[0], SEP[1], SEP[2]); near.add(v.rotor);
    v.sacDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.3, 0.05, 0.05), uAlpha: 0.8, uVeinC: rawCol(0.6, 0.06, 0.05), uVein: 0.9, uInnerC: rawCol(0.9, 0.2, 0.12), uInner: 0.001, uSeed: dev.seed % 7 });
    D._mesh(S.g.bloomSac, S.m.membF, v.sacDv, v.rotor).renderOrder = 8;
    // what moves stiffly, in one draw: the pad that bears her head (bone 0), the neck it stands on (1), the thorn on the rim (2: up only
    // while a tonic waits), the sinew that carries a cut flask (3)
    const skin = S.m.mv('chitin', 'SKIN');
    v.moveDv = Object.assign({}, dev.u, { uBones: [0, 1, 2, 3].map(() => new THREE.Matrix4()) });
    while (v.moveDv.uBones.length < 24) v.moveDv.uBones.push(v.moveDv.uBones[3]);
    D._mesh(S.g.bloomMoves, skin, v.moveDv, near).frustumCulled = false;
    v.pad = v.moveDv.uBones[0].elements; v.neck = v.moveDv.uBones[1].elements; v.thorn = v.moveDv.uBones[2].elements; v.sinew = v.moveDv.uBones[3].elements; v.sinew.fill(0); v.sinew[15] = 1;
    v.src = new Int8Array(NRACK).fill(-1); v.off = -1; v.offT = 0.01; v.busy = -1; v.last = 0; v.grip = 0.01; v.neckAt = new Float64Array(3);
    v.held = 0; v.neck[13] = KEEL_Y; v.frame = new Float64Array(12);
    for (let i = 0; i < 12; i++) v.pad[i + ((i / 3) | 0)] = PAD0[i];
    v.skull = new THREE.Vector3(0, 4.3, 4.6);         // (the middle of the back of her head, in her skin's pixels)
    // the two lines: world space, laid each frame between her inner elbows (or their rest on the rim) and the separator
    const b = FLUIDS.blood;
    v.b0 = rawCol(...b[0]); v.b1 = rawCol(0.62, 0.03, 0.05);
    v.lineDv = { uLL: dev.u.uLL, uC0: v.b0.clone(), uC1: v.b1.clone(), uC2: rawCol(...b[2]), uLevel: 1, uSep: 0, uFlow: 0, uBub: 0.01, uI: 0, uMode: 1, uSeed: dev.seed % 5, uAlpha: 0.92 };
    v.lines = D._flex(2, 12, 5, S.m.fluid, v.lineDv, v.att);
    v.crook = new THREE.Vector3(0, -0.5, -2.1); v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.r = new THREE.Vector3();
    v.port = [new THREE.Vector3(0.09, SEP[1] - 0.08, SEP[2] - 0.05), new THREE.Vector3(-0.09, SEP[1] - 0.08, SEP[2] - 0.05)];
    v.rest = [new THREE.Vector3(-REST[0], REST[1], REST[2]), new THREE.Vector3(REST[0], REST[1], REST[2])];
    v.s = { mob: 0.01, col: 0.01, sep: 0.01, chill: 0.01, turn: 0.01, breath: 0.01, weep: 0.01 + (dev.seed % 60) / 10.1, way: 0.99, ln: 0.01, tn: 0.01, jab: 0.01, run: 0.01, live: 0.01, lit: 0.01, tide: 0.01, ich: 0.99 };
    v.fl = new Float32Array(N).fill(-1); v.sag = new Float32Array(N); v.wth = new Float32Array(N); v.rack = new Float32Array(NRACK).fill(-1); v.which = 0; v.ripe = 0; v.full = 0.01; v.tn = 0;
    v.dirty = true; v.wait = 0.01;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt;
    // (dev.pwK and dev.glowK never fall under a quarter: a motor goes by `run`, a light by `lit`)
    const live = st.on !== false && st.on !== 0 ? c01(dev.pw * 5) : 0, run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;
    s.run = run; s.live = live; s.lit = lit;
    KIND.eases(st, s, f);
    const cfg = dev.cfg;
    if (cfg && cfg.coral !== v.coralHex) { v.coralHex = cfg.coral; setHex(v.coralC, cfg.coral, '#f0ece0'); v.dirty = true; }
    if (cfg && cfg.flask !== v.glassHex) { v.glassHex = cfg.flask; setHex(v.glassC, cfg.flask, '#9fe0a0'); v.dirty = true; }
    KIND.flasks(v, st, f);
    KIND.racks(v, st, f);
    KIND.hangs(v, f);
    v.coral.count = f.full ? BODIES : ALL;
    KIND.lights(v, s);
    if (!f.full) return;
    // the web breathes, slow; the separator turns and throbs
    pulseStep(dev, 0.16, f);
    s.breath += (0.003 + 0.013 * run - s.breath) * (1 - Math.exp(-dt * 1.5));
    v.webDv.uPh = dev.ph; v.webDv.uAmp = s.breath;
    KIND.glass(v, s);
    KIND.spins(v, f);
    KIND.thorns(dev, v, f);
    KIND.sinews(v);
    KIND.sheds(v, f);
    KIND.tubes(D, dev, v, f);
    KIND.bears(D, dev, v, f);
  },

  // (frame's parts, apart: small enough for the engine to fold the numbers in, so a frame leaves no garbage)
  lights(v, s) {
    const frost = s.chill, lit = s.lit;
    v.gdv.uI += glowStep((0.45 + 0.4 * s.col) * s.ich * lit * (1 - 0.88 * frost) * (s.live > 0 ? 1 : 0.6) - v.gdv.uI);
    v.coralDv.uI += glowStep(1.5 * lit * (1 - 0.85 * frost) - v.coralDv.uI);
  },
  glass(v, s) {
    // lit by what is in it, or frosted
    const frost = s.chill, lit = s.lit;
    v.webDv.uInner += glowStep(0.3 * lit * (1 - 0.7 * frost) - v.webDv.uInner);
    v.glassDv.uAlpha = (0.42 + 0.42 * frost) * v.glassDv.aK;
    v.glassDv.uInner += glowStep((0.24 + 0.4 * v.full) * lit * (1 - frost) - v.glassDv.uInner);
    v.glassDv.uTint.r = v.glassC.r * (0.3 + 0.5 * frost) + 0.2 * frost; v.glassDv.uTint.g = v.glassC.g * (0.45 + 0.4 * frost) + 0.1 * frost; v.glassDv.uTint.b = v.glassC.b * (0.34 + 0.5 * frost) + 0.22 * frost;
    v.sacDv.uInner += glowStep(0.5 * s.sep * lit - v.sacDv.uInner);
  },
  eases(st, s, f) {
    const dt = f.dt, run = s.run;
    s.mob += (c01(st.mob) - s.mob) * (1 - Math.exp(-dt * 0.6));
    s.col += (c01(st.col) * run - s.col) * (1 - Math.exp(-dt * 1.2));
    // (her blood runs home by itself: the sac turns back with it whether there is power or not)
    s.sep += (c01(st.sep) * (st.ln === 2 ? 1 : run) - s.sep) * (1 - Math.exp(-dt * 0.9));
    s.way += ((st.ln === 2 ? -1 : 1) - s.way) * (1 - Math.exp(-dt * 1.4));
    s.chill += (c01(st.chill) - s.chill) * (1 - Math.exp(-dt * 0.8));
    s.ln += ((st.ln > 0 ? 1 : 0) - s.ln) * (1 - Math.exp(-dt * 2.2));
    s.ich += ((st.dry > 0 ? 0.2 : 1) - s.ich) * (1 - Math.exp(-dt * 0.5));
    s.tn += ((st.tn === 1 ? 1 : 0) - s.tn) * (1 - Math.exp(-dt * 2.5));
  },
  // the cut flasks in the rack: a sinew takes one off its hook by the neck, carries it along under the arch and down onto the rack;
  // one that comes from nowhere this machine saw is let down onto it, one fewer is lifted off - never at a blink
  racks(v, st, f) {
    const n = st.tray > 0 ? st.tray : 0;
    if (v.offT > 0) { v.offT -= f.dt; if (v.offT <= 0) v.off = -1; }
    if (v.busy < 0 && v.grip > 0) v.grip = Math.max(0, v.grip - f.dt * 1.5);
    for (let i = 0; i < NRACK; i++) {
      const want = i + 0.5 < n || v.src[i] >= 0 ? 1 : 0, was = v.rack[i];
      if (was === want) continue;
      if (was === 0 && v.off >= 0 && v.busy >= 0) continue;                             // (the sinew has another one: this one waits)
      v.dirty = true;
      if (was === 0 && v.off >= 0 && v.busy < 0) { v.src[i] = v.off; v.off = -1; v.busy = v.last = i; v.grip = 0; }
      if (v.src[i] >= 0) {
        if (v.grip < 1) { v.grip = Math.min(1, v.grip + f.dt * 1.5); continue; }       // (first it reaches for the neck)
        v.rack[i] = Math.min(1, was + f.dt * 0.17);
        if (v.rack[i] === 1) { v.src[i] = -1; v.busy = -1; }
        continue;
      }
      v.rack[i] = was < 0 ? want : want > was ? Math.min(1, was + f.dt * 0.9) : Math.max(0, was - f.dt * 0.9);
    }
  },
  // where a flask on its way from its hook to its place in the rack has its neck, into T: between the two rows of flasks, past the
  // separator, round the arch and down (a smooth curve through seven points)
  way(i, e) {
    const H = HANG[HOOK_OF.i], S = SLOT[i], sz = RACKED * (0.96 + 0.03 * i);
    const z1 = Math.min(H[2] + 0.12, 0.8);
    W[0] = H[0]; W[1] = H[1]; W[2] = H[2]; W[3] = 0; W[4] = 1.98; W[5] = z1; W[6] = 0.04; W[7] = 1.98; W[8] = 0.88;
    W[9] = 0.42; W[10] = 1.96; W[11] = 1.24; W[12] = S[0]; W[13] = 1.84; W[14] = S[1]; W[15] = S[0]; W[16] = RACK[1] + FH * sz; W[17] = S[1];
    const g = e * e * (3 - 2 * e) * 5, k = g >= 5 ? 4 : Math.floor(g), u = g - k;
    for (let c = 0; c < 3; c++) {
      const b = W[k * 3 + c], d = W[k * 3 + 3 + c], a = k > 0 ? W[k * 3 - 3 + c] : b, q = k < 4 ? W[k * 3 + 6 + c] : d;
      T[c] = b + 0.5 * u * (d - a + u * (2 * a - 5 * b + 4 * d - q + u * (3 * (b - d) + q - a)));
    }
  },
  // the sinew: out of the arch's belly to the neck it holds; its work done it draws back in
  sinews(v) {
    const M = v.sinew, i = v.last, k = v.grip > 0.02 ? v.grip : 0;
    if (k === 0) { if (M[5] !== 0) { M.fill(0); M[15] = 1; } return; }
    if (v.src[i] >= 0) { HOOK_OF.i = v.src[i]; KIND.way(i, v.rack[i]); v.neckAt[0] = T[0]; v.neckAt[1] = T[1]; v.neckAt[2] = T[2]; }
    const z = v.neckAt[2] < 1.05 ? v.neckAt[2] : 1.05, h = (z - 0.3) / 0.65, y = 2.56 - 0.28 * h * h;
    const dx = v.neckAt[0] * k, dy = (v.neckAt[1] - y) * k, dz = (v.neckAt[2] - z) * k, l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1, m = Math.sqrt(dx * dx + dy * dy) || 1;
    M[0] = -dy / m; M[1] = dx / m; M[2] = 0; M[4] = dx; M[5] = dy; M[6] = dz;
    M[8] = dx * dz / (m * l); M[9] = dy * dz / (m * l); M[10] = -m / l; M[12] = 0; M[13] = y; M[14] = z;
  },
  flasks(v, st, f) {
    // each flask eased toward what the server says; the instances laid anew only while something moves
    const dt = f.dt, fl = st.fl;
    let ripe = 0, sum = 0;
    for (let i = 0; i < N; i++) {
      const want = fl && fl.length > i ? c01(fl[i]) : 0, was = v.fl[i], d = want - was;
      // (cut: only the bud is left on its hook, and the ripe one is the sinew's - racks - or, taken, somebody's; frosted, it dies where it hangs)
      if (was > 0.9 && want < 0.1 && !(st.chill > 0)) { v.off = i; v.offT = 8; }
      const k = was < 0 || (was > 0.9 && want < 0.1 && !(st.chill > 0)) ? 1 : 1 - Math.exp(-dt * 0.7);
      if (d > 0.002 || d < -0.002) { v.fl[i] += d * k; v.dirty = true; }
      const sg = want >= 0.95 ? 1 : 0, e = sg - v.sag[i];
      if (e > 0.004 || e < -0.004) { v.sag[i] += e * (k === 1 ? 1 : 1 - Math.exp(-dt * 0.9)); v.dirty = true; }
      const gone = st.wth === i || st.chill > 0 ? 1 : 0, wd = gone - v.wth[i];
      if (wd > 0.004 || wd < -0.004) { v.wth[i] += wd * (1 - Math.exp(-dt * 0.8)); v.dirty = true; }
      if (want >= 0.95) ripe++;
      sum += v.fl[i];
    }
    v.ripe = ripe; v.full = sum / N;
  },
  hangs(v, f) {
    v.wait -= f.dt;
    if (v.dirty && (v.wait <= 0 || v.busy >= 0)) { v.dirty = false; v.wait = 0.05; KIND.hang(v); }
  },
  // the five flasks as they are now: a bud of two fifths of its size when empty; its fronds come up one after another; withered
  // they turn grey, sink and splay
  hang(v) {
    const G = v.glass.instanceMatrix.array, M = v.coral.instanceMatrix.array, C = v.coral.instanceColor.array;
    for (let i = 0; i < N; i++) {
      const H = HANG[i], g = v.fl[i], size = (0.42 + 0.58 * g) * (0.94 + 0.03 * ((i * 3) % 4)), tall = size * (1 + SAG * v.sag[i]), w = v.wth[i], foot = H[1] - FH * tall + 0.016 * size;
      Q[0] = H[0]; Q[1] = H[1]; Q[2] = H[2]; Q[3] = i * 1.3; Q[4] = 0; Q[5] = size; Q[6] = tall; lay(G, i);
      for (let k = 0; k < FRONDS; k++) {
        const F = FROND[k], up = c01((g - 0.02 - 0.15 * k) / 0.38), a = k * 1.62 + i * 1.1, h = F[0] * FH * size * up * (1 - 0.35 * w), j = i * FRONDS + k;
        Q[0] = H[0] + Math.sin(a) * F[2] * size; Q[1] = foot; Q[2] = H[2] + Math.cos(a) * F[2] * size; Q[3] = a; Q[4] = F[1] + 0.35 * w * (k ? 1 : 0.6); Q[5] = F[0] * FH * size * up * 0.66; Q[6] = h; lay(M, j);
        C[j * 3] = 1 - 0.7 * w; C[j * 3 + 1] = 1 - 0.69 * w; C[j * 3 + 2] = 1 - 0.66 * w;
      }
      const b = BODIES + i, m = 0.12 + 0.88 * g * (1 - 0.7 * w);                  // (far: its body in one shape, the greener the emptier)
      Q[0] = H[0]; Q[1] = H[1] - FH * tall; Q[2] = H[2]; Q[3] = 0; Q[4] = 0; Q[5] = FR * size * 3; Q[6] = FH * tall; lay(M, b);
      C[b * 3] = m + (1 - m) * v.glassC.r * 0.25; C[b * 3 + 1] = m + (1 - m) * v.glassC.g * 0.35; C[b * 3 + 2] = m + (1 - m) * v.glassC.b * 0.28;
    }
    for (let i = 0; i < NRACK; i++) {
      const e = v.rack[i] > 0 ? v.rack[i] : 0, u = 1 - e, j = CUT + i;
      if (v.src[i] >= 0) {
        HOOK_OF.i = v.src[i]; KIND.way(i, e);
        const sz = 1 - (1 - RACKED * (0.96 + 0.03 * i)) * e;
        Q[0] = T[0]; Q[1] = T[1]; Q[2] = T[2]; Q[3] = 0.7 + i * 2.1; Q[4] = 0; Q[5] = sz; Q[6] = sz; lay(G, N + i);
        Q[1] = T[1] - FH * sz + 0.012; Q[5] = 0.36 * sz; Q[6] = 0.33 * sz; lay(M, j);
        continue;
      }
      const sz = RACKED * (0.96 + 0.03 * i) * Math.min(1, e * 3), y = RACK[1] + 0.5 * u * u;
      Q[0] = SLOT[i][0]; Q[1] = y + FH * sz; Q[2] = SLOT[i][1]; Q[3] = 0.7 + i * 2.1; Q[4] = 0; Q[5] = sz; Q[6] = sz; lay(G, N + i);
      Q[1] = y + 0.012; Q[5] = 0.36 * sz; Q[6] = 0.33 * sz; lay(M, j);
    }
    v.glass.instanceMatrix.needsUpdate = true; v.coral.instanceMatrix.needsUpdate = true; v.coral.instanceColor.needsUpdate = true;
  },
  spins(v, f) {
    const s = v.s, dt = f.dt;
    s.turn += 4 * s.sep * s.way * dt;
    if (s.turn > TAU) s.turn -= TAU; else if (s.turn < 0) s.turn += TAU;
    v.rotor.rotation.y = s.turn;
    const th = 1 + 0.04 * s.sep * Math.sin(f.t * TAU);
    const c = v.rotor.scale; c.x = c.z = th; c.y = 1 / th;
  },
  thorns(dev, v, f) {
    // it rises out of the rim when a tonic waits; when it is given it dips once toward her sleeve and sinks away
    const s = v.s, tn = dev.st.tn;
    if (tn === 2 && v.tn === 1) s.jab = 1;
    if (tn !== v.tn) v.tn = tn;
    if (s.jab > 0) { s.jab -= f.dt * 1.6; if (s.jab < 0) s.jab = 0; }
    const up = s.jab > 0.3 ? 1 : s.tn;
    const M = v.thorn, w = up > 0.03 ? 0.6 + 0.4 * up : 0, h = up > 0.03 ? up : 0, dip = Math.sin(Math.PI * s.jab), a = 0.35 * dip;
    M[0] = Math.cos(a) * w; M[1] = Math.sin(a) * w; M[4] = -Math.sin(a) * h; M[5] = Math.cos(a) * h; M[10] = w;
    M[12] = THORN[0] - 0.1 * dip; M[13] = THORN[1]; M[14] = THORN[2];
  },
  sheds(v, f) {
    // a ripe flask sheds a lit splinter of its coral, one every six seconds, each ripe one in its turn
    const s = v.s;
    s.weep += f.dt;
    if (s.weep > 6) { s.weep -= 6; v.which = (v.which + 1) % N; }
    let w = v.which, g = 0;
    while (g < N && !(v.sag[w] > 0.5)) { w = (w + 1) % N; g++; }
    const M = v.coral.instanceMatrix.array, k = SPLINTER * 16;
    if (v.ripe > 0 && g < N && s.weep < 1.4) {
      const u = s.weep < 0.7 ? 0 : s.weep - 0.7, z = s.weep < 0.7 ? s.weep / 0.7 * 0.045 : 0.045;
      M[k] = z * 0.7; M[k + 5] = -z; M[k + 10] = z * 0.7; M[k + 12] = HANG[w][0]; M[k + 13] = HANG[w][1] - FH * (1 + SAG) - 0.6 * u * u; M[k + 14] = HANG[w][2]; M[k + 15] = 1;
      v.coral.instanceMatrix.needsUpdate = true;
    } else if (M[k] !== 0) { M[k] = 0; M[k + 5] = 0; M[k + 10] = 0; v.coral.instanceMatrix.needsUpdate = true; }
  },
  bears(D, dev, v, f) {
    // the pad lies against the back of her skull and turns with it; with nobody here it goes back to wait in the middle. Its frame is
    // written straight into its matrix (three's quaternions would leave garbage): three axes and a place, each eased to where it belongs
    const m = D._model(f.occ[0]), P = v.pad, T = v.frame, r = v.r;
    let near = 0;
    if (m) {
      const E = m.j.head.matrixWorld.elements, c = dev.cos, sn = dev.sin;
      for (let i = 0; i < 9; i += 3) {
        const j = i / 3 * 4, x = E[j] / HEAD_S, z = E[j + 2] / HEAD_S;                       // (its length: as wide as her head asks)
        T[i] = x * c - z * sn; T[i + 1] = E[j + 1] / HEAD_S; T[i + 2] = x * sn + z * c;
      }
      r.copy(v.skull); m.j.head.localToWorld(r); D._toLocal(dev, r, r);
      T[9] = r.x; T[10] = r.y; T[11] = r.z;
      near = 1;
    } else for (let i = 0; i < 12; i++) T[i] = PAD0[i];
    if (!near || v.held < 1) { v.held = near ? v.held + f.dt * 1.5 : 0; if (v.held > 1) v.held = 1; }
    const k = v.held >= 1 ? 1 : 1 - Math.exp(-f.dt * (near ? 9 : 2));
    for (let i = 0; i < 12; i++) { const j = i + ((i / 3) | 0); P[j] += (T[i] - P[j]) * k; }
    // (the neck: from the keel to the pad's back)
    const N1 = v.neck, y = P[13] + P[9] * 0.075;
    N1[12] = P[12] + P[8] * 0.075; N1[14] = P[14] + P[10] * 0.075; N1[5] = y > KEEL_Y + 0.02 ? y - KEEL_Y : 0.02;
  },
  tubes(D, dev, v, f) {
    // the lines, by st.ln: in, one goes from her left elbow to the separator and the other from it to her right one; running
    // home, both go to her; out, their tips hang at the rim, dark
    const s = v.s, L = v.lineDv, m = s.ln > 0.02 ? D._model(f.occ[0]) : null, T = v.lines, home = dev.st.ln === 2, k0 = 0.22 + 0.78 * s.ln;
    L.uC0.r = v.b0.r * k0; L.uC0.g = v.b0.g * k0; L.uC0.b = v.b0.b * k0; L.uC1.r = v.b1.r * k0; L.uC1.g = v.b1.g * k0; L.uC1.b = v.b1.b * k0;
    const go = home ? 0.8 : s.col;
    // (the shader draws the blood at the game's clock x uFlow: the way it has come is summed up here, so a change of speed never makes it jump)
    s.tide += 0.3 * go * f.dt;
    const clock = f.t % 3600;
    L.uFlow = clock > 0.01 ? s.tide / clock : 0; L.uBub = go > 0.03 ? 0.2 + 0.6 * go : 0;
    for (let k = 0; k < 2; k++) {
      const p = D._toWorld(dev, v.b.copy(v.port[k])), r = D._toWorld(dev, v.r.copy(v.rest[k]));
      if (m) { m.j[ELBOW[k]].localToWorld(v.a.copy(v.crook)); const w = s.ln; r.x += (v.a.x - r.x) * w; r.y += (v.a.y - r.y) * w; r.z += (v.a.z - r.z) * w; }
      if (k === 0 && !home) T.set(k, r, p, 0.1, 0.008); else T.set(k, p, r, 0.1, 0.008);
    }
    T.commit();
  },

  hx(D, dev, v, s, out) { out.ach = v.s.mob; },
};
export default KIND;

// ---- its voice: the separator's hum, rising as it turns, and now and then a creak of glass from the flasks
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o2.type = 'triangle'; o.frequency.value = 200; o2.frequency.value = 100; lp.type = 'lowpass'; lp.frequency.value = 420;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, lp, gain], o, o2, next: 0 };
  }
  const sep = v ? v.s.sep : 0, n = dev.snd, t = c.currentTime;
  n.gain.gain.setTargetAtTime(0.035 * k * sep, t, 0.3);
  n.o.frequency.setTargetAtTime(200 + 120 * sep, t, 0.4); n.o2.frequency.setTargetAtTime(100 + 60 * sep, t, 0.4);
  if (v && f.t > n.next) { n.next = f.t + 5 + (dev.seed % 40) / 10; const e = au.vol.effects; if (e > 0.01 && sep > 0.1) au._burst(2600 + (dev.seed % 7) * 90, 0.09, 0.02 * k / e, 14); }
}

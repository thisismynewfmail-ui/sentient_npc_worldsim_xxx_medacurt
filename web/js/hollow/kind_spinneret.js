// kind_spinneret.js - the Clot Spinneret (WP-D4.2; docs/hollow-kinds/spinneret.md): a spinning wheel grown out of one spine.
// The spine rises behind her right shoulder to the hub of a great leaning wheel over her head; its neck bends the other way
// into a comb of eight spindles and ends in a jointed gland that hangs over a trough. The spars are at her hands.
//
// WHAT EACH PART SHOWS: the wheel, its rod and rocker, the two great spindles it drives - the draw (st.sp): one motion, and it
// winds down when it stops; the silk on the spindles - the bobbins being wound (st.bob); on the six pegs - the rack (st.rk);
// the thread, two plies out of the trough and one over the wheel's rim to the spindles - its tension (st.ten), its tangle
// (st.snarl), a glint that runs with the draw; the gland - its drip (st.drip);
// sealed (st.seal) its five claws clench over the core and every light of it goes out, the clue too; the spars - lowered or not
// (st.rest); the two lines - on their rails, black in her arms, red with her blood, which runs out of the left arm and into the right (st.ln); the mark on the comb's shoulder - the
// lock's clue (st.clue.seal). Looks: cfg.sheen the colour of the silk, cfg.gland the gland's light.
import * as THREE from 'three';
import { c01, rawCol, hexCol, setHex, mergeX, withAttr, sweep, latheX, rootFlare, boneKnot, webbing, ribBand, longBone,
  vertebralArch, conduit, carapace, plateX } from './biomech.js';
import { setWord } from './bmat.js';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { glyphWord } from './panel_math.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { GRIP } from './pose_spinneret.js';

// ---- the plan of the body (metres; x to her right, y up, z to her back; she faces -z). She takes |x| < 0.65, y < 2.05,
// z < 0.47 with the longest hair (devkit check_pose); the cell before her stays free for a wright and for a visitor
const HUB = [0.5, 2.9, 0.2], R = 0.92, TILT = 0.17, YAW = 0.12, SLOTS = 11;     // the wheel: its middle, its radius, how it leans
const SPINE = [[0.5, -0.02, 0.47], [0.57, 0.62, 0.49], [0.56, 1.35, 0.5], [0.44, 2.05, 0.45], [0.47, 2.6, 0.36], [HUB[0], HUB[1], HUB[2] + 0.1]];
const NECK = [[0.46, 1.98, 0.46], [0.2, 2.2, 0.48], [-0.2, 2.3, 0.44], [-0.56, 2.3, 0.28], [-0.72, 2.24, 0.16]];
const COMB = [[-0.66, 2.28, 0.2], [-0.82, 2.2, 0.1], [-1.0, 2.02, 0.03], [-1.11, 1.8, -0.01], [-1.15, 1.58, -0.05]];
const BEAK = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(0.12, 0, 0.1)).setPosition(-1.16, 1.5, -0.09), THORN = [-1.122, 1.132, -0.134];     // (the gland's frame, its point)
const TROUGH = [[-1.32, 0.93, -0.13], [-1.12, 0.905, -0.16], [-0.92, 0.915, -0.16], [-0.76, 0.96, -0.14]], TR = 0.085;
const LIP = [-0.78, 0.985, -0.14], GUIDE = [-0.8, 1.56, -0.06];                  // where the thread leaves the trough, and the hook it runs over
const PIVOT = [1.04, 0.4, 0.14], CRANK = 0.26, ROD = 2.53, ROCKER = 0.36;          // the rod from the wheel to its rocker
const TEETH = 8, SPIN_L = 0.56, PEG_L = 0.3, PEGS = 6, SPIN_RAD = 8,      // (the band: SPIN_RAD : 1.5, 16 turns of a spindle to 3 of the wheel)
  FLYER = 0.18, MARK = [-0.93, 2.02, -0.1];
const LOCK = 'seal', TOGGLES = 3;
const SHEEN = '#f0b8a0';
// the moving pieces, two draws (SKIN): of bone, and of black chitin; what each number turns. The wheel, its rod and its
// rocker are of both (0..2 are the same matrices in both)
const B_WHEEL = 0, B_ROD = 1, B_ROCK = 2, B_SPAR = 3, B_PALP = 5, PALPS = 3, B_CUFF = 8, B_CLAW = 10, CLAWS = 5, B_BOB = 15, B_ROLL = 23;     // (15..22: the bobbins' flanges on their teeth; 23: the one rolling over)
const C_SPIN = 3;
// the tubes of silk (one draw): the two plies, the thread up to the wheel, round its rim, down to each spindle, the drop, the
// tangle's loops, the glints, the windings on the teeth, the rolling one
const T_PLY = 0, T_RISE = 2, T_WRAP = 3, T_DOWN = 4, T_DROP = 6, T_KNOT = 7, KNOTS = 3, T_GLINT = 10, GLINTS = 3, T_WIND = 13, T_ROLL = T_WIND + TEETH, TUBES = T_ROLL + 1;

const V = (p) => new THREE.Vector3(p[0], p[1], p[2]);
const combAt = (() => { const c = new THREE.CatmullRomCurve3(COMB.map(V), false, 'centripetal'); return (t) => { const p = c.getPointAt(t); return [p.x, p.y, p.z]; }; })();
// a tooth's foot and direction: the two live spindles stand apart, one where the neck becomes the comb and one on its shoulder;
// the six pegs of the rack fan out of the jaw below them
const TOOTH = [{ p: V([-0.56, 2.3, 0.28]), d: V([-0.3, 1, -0.12]).normalize() }, { p: V(combAt(0.33)), d: V([-0.74, 0.76, -0.2]).normalize() }];
for (let i = 2; i < TEETH; i++) {
  const a = 2.28 + 0.15 * (i - 2) + (i % 3 === 1 ? 0.03 : 0);
  TOOTH.push({ p: V(combAt(0.46 + 0.1 * (i - 2))), d: V([Math.cos(a), Math.sin(a), -0.2 - 0.05 * (i % 2)]).normalize() });
}
const keyed = (g, k) => { withAttr(g, 'aK', k).attributes.aK.array.fill(k); return g; };

// the wheel, in its own plane (x, y; its axle z): eleven overlapping felloes of lacquer like claws (a ratchet's edge, never a
// hoop), each with an edge of bone that ends in a point over the next; ten curved spokes - the eleventh is gone, one is
// splinted -; torn webs in three gaps; the hub
function wheelGeo(q) {
  const far = q < 0.7, bone = [], dark = [], at = (r, a, z = 0) => [Math.cos(a) * r, Math.sin(a) * r, z];
  for (let i = 0; i < SLOTS; i++) {
    const a = i / SLOTS * TAU, w = 1.3 * TAU / SLOTS, dr = 0.012 * Math.sin(i * 2.3), pts = [], edge = [];
    for (let k = 0; k <= 5; k++) {
      const u = k / 5, rr = R * (0.905 + 0.075 * Math.pow(u, 1.6)) + dr, z = 0.018 * (u - 0.5) * (i % 2 ? 1 : 1.4);
      pts.push(at(rr, a + w * u, z)); edge.push(at(rr + 0.036 + 0.02 * u, a + w * (0.02 + 1.08 * u), z));
    }
    dark.push(ribBand(pts, 0.05 + 0.006 * (i % 3), { q: far ? q : 0.5, k: 0.62, head: 1.12, tip: 0.42, keel: 0.35, twist: 0.1, segs: 9, radial: 6, up: [0, 0, 1] }));
    bone.push(ribBand(edge, 0.019, { q: far ? q : 0.5, k: 0.7, head: 0.8, tip: 0.2, keel: 0, twist: 0, segs: 9, radial: 4, up: [0, 0, 1] }));
    if (i === 6) continue;                                                       // (the lost spoke)
    const bend = 0.2 + 0.05 * Math.sin(i * 1.7), sp = [at(0.05, a + 0.1, -0.01), at(0.34, a + 0.1 + bend, 0.02), at(0.66, a + 0.08 + bend, 0.012), at(R * 0.92, a + 0.14, 0)];
    dark.push(ribBand(sp, 0.03, { q: 0.45, k: 0.55, head: 1.5, tip: 0.75, segs: far ? 11 : 9, radial: 6, up: [0, 0, 1], keelSide: i % 2 ? 1 : -1 }));
    if (!far && i === 2) bone.push(ribBand([at(0.24, a + 0.33, -0.03), at(0.5, a + 0.37, -0.035), at(0.74, a + 0.31, -0.02)], 0.02, { q: 0.5, k: 0.6, head: 0.3, tip: 0.2, segs: 14, radial: 6, up: [0, 0, 1] }));
    if (!far && i === 2) {                                           // (bound with one cord, five times round)
      const pts = [], m = a + 0.1 + bend;
      for (let k = 0; k <= 15; k++) { const w = k / 3 * TAU, c = 0.045 * Math.cos(w), p = at(0.36 + 0.2 * k / 15, m + 0.03, 0.045 * Math.sin(w)); pts.push([p[0] - Math.sin(m) * c, p[1] + Math.cos(m) * c, p[2]]); }
      dark.push(sweep(pts, 0.01, { q: 0.5, radial: 3, nseg: 15 }));
    }
  }
  if (!far) for (const [i, r0, r1] of [[1, 0.24, 0.72], [4, 0.3, 0.62], [8, 0.42, 0.8]]) {
    const step = TAU / SLOTS, a = i * step + 0.26, b = a + step, m = (a + b) / 2;
    dark.push(webbing([at(r0, a), at((r0 + r1) / 2, a + 0.03), at(r1, a)], [at(r0 + 0.03, b), at((r0 + r1) / 2 + 0.05, b + 0.03), at(r1 - 0.06, b)], { nu: 5, nv: 4, sag: -0.13, sagDir: [Math.cos(m), Math.sin(m), 0] }));
  }
  bone.push(latheX([[0, -0.15], [0.035, -0.145], [0.055, -0.1], [0.11, -0.06], [0.135, 0], [0.1, 0.05], [0.06, 0.09], [0.05, 0.14], [0, 0.15]], { q, seg: 8 }).rotateX(Math.PI / 2));
  // the crank's pin, before the wheel
  bone.push(longBone([CRANK * 0.55, 0, -0.05], [CRANK, 0, -0.11], { q: far ? 0.4 : 0.5, r: 0.02, seed: 8 }));
  for (const g of bone) keyed(g, B_WHEEL);
  for (const g of dark) keyed(g, B_WHEEL);
  return { bone, dark };
}
// the moving pieces, keyed: {bone, dark}, one geometry each
export function pieces(q) {
  const far = q < 0.7, { bone, dark } = wheelGeo(q);
  // the rod: a long flat splint of lacquer, keeled, that hooks round the crank's pin with one bone claw and round the rocker's
  // with another; the rocker: a horn on the bearing, forked where the rod's lower claw sits in it
  const claw = (y, d, k) => ribBand([[0, y - d * 0.09, 0], [0.05 * k, y - d * 0.015, -0.012], [0.03 * k, y + d * 0.06, -0.02], [-0.03 * k, y + d * 0.05, -0.012], [-0.055 * k, y - d * 0.02, 0]], 0.022, { q: far ? 0.45 : 0.5, k: 0.6, head: 1.3, tip: 0.15, segs: 16, radial: 6, up: [0, 0, 1] });
  dark.push(keyed(ribBand([[0, 0.05, 0], [0.018, ROD * 0.3, 0.008], [-0.012, ROD * 0.7, -0.008], [0, ROD - 0.05, 0]], 0.04, { q: far ? 0.45 : 0.5, k: 0.5, head: 0.9, tip: 0.8, keel: 0.6, twist: 0.25, segs: 10, radial: 8, up: [0, 0, 1], width: (t) => 0.72 + 0.4 * Math.sin(Math.PI * t) }), B_ROD));
  bone.push(keyed(claw(ROD, 1, 1), B_ROD), keyed(claw(0, -1, -1), B_ROD));
  dark.push(keyed(ribBand([[0, -0.05, 0.03], [0.02, ROCKER * 0.45, 0.035], [0.035, ROCKER * 0.85, 0.03], [0.02, ROCKER + 0.09, 0.03]], 0.07, { q: far ? 0.45 : 0.6, k: 0.5, head: 1.15, tip: 0.18, keel: 0.5, segs: 14, radial: 8, up: [0, 0, 1] }), B_ROCK));
  bone.push(keyed(ribBand([[0, ROCKER * 0.6, 0.02], [-0.045, ROCKER * 0.9, 0.0], [-0.03, ROCKER + 0.06, -0.03]], 0.034, { q: far ? 0.45 : 0.6, head: 1.1, tip: 0.18, segs: 14, radial: 6, up: [0, 0, 1] }), B_ROCK));
  // the two live spindles: a needle of chitin half a metre long, its whorl, and a flyer of two hooked arms round the bobbin
  for (let i = 0; i < 2; i++) {
    const L = SPIN_L, F = FLYER, g = [latheX([[0, -0.02], [0.03, -0.01], [0.072, 0.03], [0.075, 0.05], [0.03, 0.075], [0.019, 0.12], [0.017, 0.4], [0.008, L], [0, L + 0.01]], { q, seg: 8 })];
    for (const s of [0, Math.PI]) g.push(ribBand([[0.03, 0.055, 0], [F * 0.8, 0.07, 0], [F, 0.17, 0], [F * 0.93, 0.32, 0.015], [F * 0.55, 0.43, 0.03], [F * 0.16, 0.4, 0.02]], 0.021, { q: far ? 0.45 : 0.5, k: 0.5, segs: 22, radial: 6, tip: 0.3, keel: 0.4, up: [0, 0, 1] }).rotateY(s + i));
    dark.push(...g.map((x) => keyed(x, C_SPIN + i)));
  }
  // the spars: a tusk from each rail, passing low under her forearm (she is of any height: hers rests well over it) and rising
  // before it, so that its point stands up into the palm that closes on it; a spur turned down and out below the hand
  for (const s of [-1, 1]) {
    const b = [s * GRIP.x, GRIP.y, GRIP.z];
    const g = [ribBand([[s * 0.53, b[1] - 0.36, 0.3], [s * 0.55, b[1] - 0.33, 0.12], [s * 0.525, b[1] - 0.27, -0.08], [s * 0.49, b[1] - 0.17, -0.2], [b[0], b[1] - 0.045, b[2] - 0.03]], 0.036, { q: far ? 0.45 : 0.6, k: 0.62, head: 1.35, tip: 0.36, keel: 0.4, twist: 0, segs: 18, radial: 8, up: [1, 0, 0] }),
      ribBand([[s * 0.515, b[1] - 0.25, -0.11], [s * 0.53, b[1] - 0.25, -0.2], [s * 0.55, b[1] - 0.31, -0.27]], 0.024, { q: far ? 0.45 : 0.5, k: 0.6, head: 1.2, tip: 0.12, segs: 18, radial: 6, up: [1, 0, 0] })];
    for (const x of g) bone.push(keyed(x, B_SPAR + (s > 0 ? 1 : 0)));
  }
  // the gland's five horn claws (in the gland's own frame, unequal): they clench on it when it is sealed
  for (let k = 0; k < CLAWS; k++) {
    if (far && k % 2) continue;
    const a = clawA(k), l = [1, 0.86, 1.05, 0.72, 0.94][k], at = (r, y, d = 0) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r];
    bone.push(keyed(ribBand([at(0.07, 0.05), at(0.15, -0.01, 0.1), at(0.165, -0.13 * l, 0.22), at(0.1, -0.26 * l, 0.3), at(0.02, -0.37 * l, 0.3)], 0.045, { q: far ? q : 0.6, segs: 24, k: 0.4, tip: 0.12, head: 1.2, keel: 0.4, up: [Math.cos(a), 0, Math.sin(a)] }), B_CLAW + k));
  }
  if (!far) {
    for (let i = 0; i < PALPS; i++) bone.push(keyed(ribBand([[0, 0, 0], [0.012, 0.05, 0.03], [0, 0.11, 0.028], [0, 0.145, -0.004]], 0.012, { q: 0.5, segs: 50, radial: 6, tip: 0.2 }).rotateY(i * TAU / PALPS + 0.5), B_PALP + i));   // three hooked palps draw the strand off
    // an open band of bone for each wrist: squared to the arm it goes round (unit half-breadths, x and z; frame() gives it the arm's own),
    // a hook round its outer side and under it, open toward her - her arm may hang close to her hip -, and a short spur turned out from her
    const sq = (t) => { const c = Math.cos(t), n = Math.sin(t), m = Math.pow(Math.pow(Math.abs(c), 5) + Math.pow(Math.abs(n), 5), -0.2); return [c * m * 1.06, 0, n * m * 1.06]; };
    for (let s = 0; s < 2; s++) {
      const o = s ? 1 : -1, pts = []; for (let i = 0; i <= 12; i++) { const p = sq(-0.9 + 2.7 * i / 12); p[0] *= o; pts.push(p); }
      bone.push(keyed(sweep(pts, 0.075, { q: 1, radial: 4, nseg: 14, cap: true, profile: (a) => [3.4 * Math.cos(a), Math.sin(a)], up: [0, 1, 0] }), B_CUFF + s),
        keyed(ribBand([[o * 0.3, 0.1, 1.02], [o * 0.62, -0.1, 1.3], [o * 0.95, -0.6, 1.42]], 0.2, { q: 0.45, k: 0.5, head: 1.2, tip: 0.15, radial: 6, segs: 4, up: [1, 0, 0] }), B_CUFF + s));
    }
  }
  // the bobbins' flanges (unit radius, squeezed to it in metres: their normals are made for that); the silk on them is a tube
  const K = 1 / (BOB_R * BOB_R);
  for (let i = 0; i <= (far ? TEETH - 1 : TEETH); i++) {
    const g = latheX(far ? [[1, 0], [1, 0.012], [0.4, 0.03], [0.4, 0.12], [1, 0.14]] : [[0.25, 0], [1.1, 0.002], [0.9, 0.018], [0.3, 0.02], [0.3, 0.13], [0.9, 0.132], [1.1, 0.148], [0.25, 0.15]], { seg: 6, q: 1 }), n = g.attributes.normal.array;
    for (let k = 0; k < n.length; k += 3) { n[k] *= K; n[k + 2] *= K; }
    bone.push(keyed(g, B_BOB + i));
  }
  return { bone: mergeX(bone), dark: mergeX(dark) };
}
// a scute's breadth from its root to its point, a slab's: thin at the root (a rib band begins as a ball as thick as it is broad)
const SCUTE = (t) => (0.78 + 0.27 * Math.sin(Math.PI * Math.min(0.5, t * 1.4)) - 0.98 * Math.pow(t, 2.2)) * (1 - 0.85 * Math.exp(-((t / 0.09) ** 2))), SLAB = (t) => 1 - 0.88 * Math.exp(-((t / 0.08) ** 2)) - 0.1 * t;
const BOB_R = 0.062, clawA = (k) => k / CLAWS * TAU + 0.35;
function shapes(g) {
  if (g.spinBone) return;
  const n = pieces(1), f = pieces(0.45);
  g.spinBone = n.bone; g.spinDark = n.dark; g.spinBoneFar = f.bone; g.spinDarkFar = f.dark;
}

// scratch for the frame: written into, never made
const M1 = new THREE.Matrix4(), Q1 = new THREE.Quaternion(), P1 = new THREE.Vector3(), S1 = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
const POLE = new THREE.Vector3(1, -0.4, 0), PIV = V(PIVOT), JOINT = new THREE.Vector3(), PIN = new THREE.Vector3(), W1 = new THREE.Vector3();
const TILTED = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(-TILT, YAW, 0.0)).setPosition(HUB[0], HUB[1], HUB[2]);
// where the thread runs onto the wheel's rim and leaves it (at rest: the wheel turns under it and draws it on), and how it bows out between
const rim = (a) => new THREE.Vector3(Math.cos(a) * R * 0.95, Math.sin(a) * R * 0.95, -0.05).applyMatrix4(TILTED);
const RIM_ON = rim(3.36), RIM_OFF = rim(2.86), RIM_BOW = RIM_ON.clone().add(RIM_OFF).multiplyScalar(0.5).sub(rim(3.11));
const LIP_V = V(LIP), GUIDE_V = V(GUIDE), THORN_V = V(THORN), ELBOW = ['elbowL', 'elbowR'];
// a claw of the gland turns on its root: the gland's frame x the root's place, and back; its axis
const HINGE = [], HINGE_INV = [], HINGE_AX = [];
for (let k = 0; k < CLAWS; k++) {
  const a = clawA(k), x = Math.cos(a) * 0.09, z = Math.sin(a) * 0.09;
  HINGE.push(new THREE.Matrix4().multiplyMatrices(BEAK, new THREE.Matrix4().makeTranslation(x, 0.04, z))); HINGE_INV.push(new THREE.Matrix4().makeTranslation(-x, -0.04, -z)); HINGE_AX.push(new THREE.Vector3(Math.sin(a), 0, -Math.cos(a)));
}
// a tube's radius by the millimetre: a computed number handed to a function is made anew every time, one out of this list is not
const MM = [null]; for (let i = 1; i <= 100; i++) MM.push(i * 0.001);
// a rigid piece whose +y runs from a to b (no stretch)
function along(D, M, a, b) {
  D._spanM(M, a, b, 1);
  const e = M.elements, l = 1 / (Math.sqrt(e[4] * e[4] + e[5] * e[5] + e[6] * e[6]) || 1);
  e[4] *= l; e[5] *= l; e[6] *= l; e[12] = a.x; e[13] = a.y; e[14] = a.z;
}

// what the server says, eased (the parts of a frame are functions of their own: V8 compiles each whole, and nothing is boxed)
function easing(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, live = st.on !== false && st.on !== 0 ? c01(dev.pw * 5) : 0, run = live * dev.pwK, seal = st.seal ? 1 : 0, snarl = st.snarl ? 1 : 0;
  // 1. the state, eased: a wheel this heavy starts slowly and winds down; a tangle bites it
  s.sp += (c01(st.sp) * run - s.sp) * (1 - Math.exp(-dt * (snarl ? 3 : 0.9)));
  s.bob += (c01(st.bob) - s.bob) * (1 - Math.exp(-dt * 1.2));
  s.ten += (c01(st.ten) - s.ten) * (1 - Math.exp(-dt * 2.2));
  s.rest += ((st.rest ? 1 : 0) - s.rest) * (1 - Math.exp(-dt * 1.6));
  s.seal += (seal - s.seal) * (1 - Math.exp(-dt * 1.5));
  s.snarl += (snarl - s.snarl) * (1 - Math.exp(-dt * 2.5));
  s.drip += (c01(st.drip) * run * (1 - seal) - s.drip) * (1 - Math.exp(-dt * 1.5));
  s.shake *= Math.exp(-dt * 4);
  pulseStep(dev, 0.16, f);
  s.breath = Math.sin(dev.ph); s.live = s.sp > 0.015 ? 1 : s.sp / 0.015;
  s.lit = (0.25 + 0.75 * live) * dev.glowK * (1 - s.seal);                       // (sealed, every light of it goes out)
  const ln = st.ln === undefined ? 2 : st.ln | 0;                                // the lines: on their rails, in her arms, filled
  s.line += ((ln > 0 ? 1 : 0) - s.line) * (1 - Math.exp(-dt * 1.4)); s.full += ((ln > 1 ? 1 : 0) - s.full) * (1 - Math.exp(-dt * 0.8));
}
const LIVE_R = 0.085;                                                            // (a live bobbin's flanges, metres)
// what turns: the wheel with its rod and rocker, the spindles with what is wound on them
function turning(D, dev, v, f) {
  const s = v.s, dt = f.dt, B = v.bones;
  // 2. the wheel, its rod and its rocker: one chain
  s.wheel += s.sp * 1.5 * dt; if (s.wheel > TAU) s.wheel -= TAU;
  const wa = s.wheel + 0.03 * s.shake * Math.sin(f.t * 40);
  let e1 = M1.identity().elements; e1[0] = e1[5] = Math.cos(wa); e1[1] = Math.sin(wa); e1[4] = -e1[1];
  B[B_WHEEL].copy(TILTED).multiply(M1);
  PIN.set(CRANK, 0, -0.11).applyMatrix4(B[B_WHEEL]);
  D._ik(PIV, PIN, ROCKER, ROD, POLE, JOINT);
  along(D, B[B_ROCK], PIV, JOINT); along(D, B[B_ROD], JOINT, PIN);
  // 3. the two live spindles: the band from the wheel's rim drives them, one against the other; what is wound on them
  s.spin += s.sp * SPIN_RAD * dt; if (s.spin > TAU * 64) s.spin -= TAU * 64;
  for (let i = 0; i < 2; i++) {
    const sa = i ? -s.spin : s.spin;
    e1 = M1.identity().elements; e1[0] = e1[10] = Math.cos(sa); e1[8] = Math.sin(sa); e1[2] = -e1[8];
    v.bonesD[C_SPIN + i].copy(v.foot[i]).multiply(M1);
    const M = B[B_BOB + i], e = v.foot[i].elements;
    M.copy(v.bonesD[C_SPIN + i]); S1.set(LIVE_R, 1.4, LIVE_R); M.scale(S1); M.elements[12] += e[4] * 0.115; M.elements[13] += e[5] * 0.115; M.elements[14] += e[6] * 0.115;
  }
}
// the rack, the spars, the machine's own light
function racking(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, B = v.bones;
  // 4. the rack: a full bobbin on each peg the hive has not fetched; the newest rolls over from the spindles
  const rk = st.rk | 0;
  s.roll -= dt / 1.5; if (s.roll < 0.01) s.roll = 0.01;
  for (let i = 0; i < PEGS; i++) {
    const on = i < rk - (s.roll > 0.02 ? 1 : 0) ? 1 : 0;
    v.rk[i] += (on - v.rk[i]) * (1 - Math.exp(-dt * 7));
    const whole = v.rk[i] > 0.4 ? 1 : v.rk[i] * 2.5, k = BOB_R * whole * (0.94 + 0.06 * Math.sin(i * 5.1)), up = 0.07 + 0.16 * (1 - v.rk[i]), M = B[B_BOB + 2 + i];   // (set down on its peg, lifted off it)
    M.copy(v.foot[2 + i]); S1.set(k, 0.95 * whole + 0.001, k); M.scale(S1);
    const e = v.foot[2 + i].elements; M.elements[12] += e[4] * up; M.elements[13] += e[5] * up; M.elements[14] += e[6] * up;
  }
  if (s.roll > 0.02 && f.full) {
    const k = 1 - s.roll, to = 2 + (rk > 0 ? (rk > PEGS ? PEGS : rk) - 1 : 0), e = k * k * (3 - 2 * k), M = B[B_ROLL];
    P1.copy(TOOTH[0].p).addScaledVector(TOOTH[0].d, 0.075); W1.copy(TOOTH[to].p).addScaledVector(TOOTH[to].d, 0.07); P1.lerp(W1, e);
    const arc = 0.3 * Math.sin(Math.PI * e); P1.x -= 0.5 * arc; P1.y += arc; P1.z -= 0.35 * arc;
    Q1.setFromUnitVectors(UP, W1.copy(TOOTH[0].d).lerp(TOOTH[to].d, e).normalize()); S1.set(BOB_R, 0.95, BOB_R); M.compose(P1, Q1, S1); v.roll.copy(P1); v.rollD.copy(UP).applyQuaternion(Q1); s.rolling = 1;
  } else { B[B_ROLL].makeScale(0, 0, 0); s.rolling = 0; }
  // 5. the spars slide on their rails; the palps draw the strand off, one after another
  const drop = s.at = -GRIP.drop * s.rest + 0.004 * s.breath;
  B[B_SPAR].elements[13] = drop; B[B_SPAR + 1].elements[13] = drop;
  // 6. the lights (at most 0.2 a frame): the gland and the trough; dark when it is sealed
  const cg = dev.cfg.gland, gk = 0.4 + 1.2 * (cg >= 0 && cg <= 1 ? cg : 0.5);
  v.gdv.uI += glowStep((0.12 + 0.5 * s.sp + 0.08 * (0.5 + 0.5 * s.breath)) * gk * s.lit - v.gdv.uI);
  // 7. the gland's claws: they work a little as it drips, and clench over the core when it is sealed
  for (let k = 0; k < CLAWS; k++) {
    const a = -0.07 + 0.07 * s.drip * Math.sin(dev.ph + k * 1.26) + (0.36 + 0.03 * (k % 2)) * s.seal;
    const x = HINGE_AX[k].x, z = HINGE_AX[k].z, c = Math.cos(a), n = Math.sin(a), t = 1 - c, e = M1.identity().elements;      // (about a level axis)
    e[0] = t * x * x + c; e[1] = n * z; e[2] = t * x * z; e[4] = -n * z; e[5] = c; e[6] = n * x; e[8] = t * x * z; e[9] = -n * x; e[10] = t * z * z + c;
    B[B_CLAW + k].multiplyMatrices(HINGE[k], M1).multiply(HINGE_INV[k]);
  }
}
// near only: the palps, the thread, the drip
function spinning(D, dev, v, f) {
  const s = v.s, dt = f.dt, B = v.bones;
  s.palp += (0.6 + 4.4 * s.sp) * s.live * dt; if (s.palp > TAU * 64) s.palp -= TAU * 64;
  for (let i = 0; i < PALPS; i++) {
    const a = (0.12 + 0.1 * Math.sin(s.palp + i * 2.09)) * (i % 2 ? 1 : -1), M = B[B_PALP + i], e = M.elements;
    e[0] = e[5] = Math.cos(a); e[1] = Math.sin(a); e[4] = -e[1]; M.elements[12] = v.palp[i].x; M.elements[13] = v.palp[i].y + 0.02 * Math.sin(s.palp + i * 2.09); M.elements[14] = v.palp[i].z;
  }
  const cg = dev.cfg.gland, gk = 0.4 + 1.2 * (cg >= 0 && cg <= 1 ? cg : 0.5);
  // 8. the silk: the thread taut or sagging; its glints run with the draw; a tangle sits on the hook in loops
  const cs = dev.cfg.sheen;
  if (typeof cs === 'string' && cs !== v.sheenHex) { v.sheenHex = cs; setHex(v.sheen, cs, SHEEN); }
  s.runs += (0.12 + 0.5 * s.sp) * s.live * dt; if (s.runs > 1) s.runs -= 1;
  winding(v); tangling(v); dripping(v, f);
  v.thread.commit();
  v.threadDv.uI += glowStep((0.1 + 0.55 * s.sp + 0.12 * gk * s.sp) * s.lit - v.threadDv.uI);
}
// a point on tooth F, k metres up it (written out: nothing is made)
const up = (o, F, k) => { const p = F.p, d = F.d; o.x = p.x + d.x * k; o.y = p.y + d.y * k; o.z = p.z + d.z * k; };
// what is wound on the teeth, and the thread that feeds it
function winding(v) {
  const s = v.s, T = v.thread, sag = 0.12 * (1 - s.ten) + 0.3 * s.snarl, a = v.a, b = v.b;
  for (let i = 0; i < 2; i++) {
    const F = TOOTH[i], r = 0.028 + 0.05 * s.bob * (i ? 0.8 : 1), at = 0.215 + 0.075 * Math.sin(s.spin * 0.17 + i * 2);
    up(a, F, 0.14); up(b, F, 0.3); T.set(T_WIND + i, a, b, 0, MM[Math.round(r * 1000)]);
    up(v.bobAt[i], F, at); v.bobAt[i].z -= r;
  }
  // two plies leave the trough and whirl round each other up to the hook; one thread goes on from it, over the wheel's rim, to the
  // spindles (how far it hangs is in the vector: a number handed over is made anew)
  const c = Math.cos(s.spin * 0.5), n = Math.sin(s.spin * 0.5);
  v.up.set(0.45 * sag + 0.02 * c, 0.36 * sag, 0.12 * sag + 0.02 * n); T.set(T_PLY, LIP_V, GUIDE_V, 1, 0.0055, v.up); glint(v, 0, LIP_V, GUIDE_V);
  v.up.set(0.45 * sag - 0.02 * c, 0.36 * sag, 0.12 * sag - 0.02 * n); T.set(T_PLY + 1, LIP_V, GUIDE_V, 1, 0.0055, v.up);
  v.up.set(0.6 * sag, 0.5 * sag, 0.3 * sag); T.set(T_RISE, GUIDE_V, RIM_ON, 1, 0.0075, v.up); glint(v, 1, GUIDE_V, RIM_ON);
  T.set(T_WRAP, RIM_ON, RIM_OFF, 1, 0.0075, RIM_BOW);
  v.up.set(0.3 * sag, 0.5 * sag, 0.1 * sag); T.set(T_DOWN, RIM_OFF, v.bobAt[0], 1, 0.0065, v.up); T.set(T_DOWN + 1, RIM_OFF, v.bobAt[1], 1, 0.0065, v.up); glint(v, 2, RIM_OFF, v.bobAt[1]);
  // the silk on the rack, and on the bobbin that rolls over to it
  for (let i = 0; i < PEGS; i++) {
    const F = TOOTH[2 + i], k = v.rk[i] > 0.4 ? 1 : v.rk[i] * 2.5, at = 0.088 + 0.16 * (1 - v.rk[i]);
    if (k < 0.05) { T.hide(T_WIND + 2 + i); continue; }
    up(a, F, at); up(b, F, at + 0.108 * k); T.set(T_WIND + 2 + i, a, b, 0, MM[1 + Math.round(55 * k)]);
  }
  if (s.rolling) { a.copy(v.roll).addScaledVector(v.rollD, 0.018); b.copy(v.roll).addScaledVector(v.rollD, 0.125); T.set(T_ROLL, a, b, 0, 0.056); } else T.hide(T_ROLL);
}
// a tangle: loops of it at the hook
function tangling(v) {
  const s = v.s, T = v.thread, a = v.a, b = v.b, c = v.c;
  for (let i = 0; i < KNOTS; i++) {
    if (s.snarl < 0.05) { T.hide(T_KNOT + i); continue; }
    const h = i * 1.9, l = 0.05 * s.snarl;
    a.set(GUIDE[0] + l * Math.cos(h), GUIDE[1] - 0.03 + 0.7 * l * Math.sin(h * 1.7), GUIDE[2] - 0.02 + 0.6 * l * Math.sin(h));
    b.set(GUIDE[0] - l * Math.cos(h * 1.3), GUIDE[1] - 0.05 - 0.8 * l * Math.sin(h), GUIDE[2] - 0.02 - 0.6 * l * Math.sin(h * 2.1));
    c.set(l * Math.sin(h * 2.3), l * Math.cos(h * 1.1), l * Math.cos(h * 2.9));
    T.set(T_KNOT + i, a, b, 1, 0.005, c);
  }
}
function dripping(v, f) {
  const s = v.s, T = v.thread, a = v.a, b = v.b, dt = f.dt;
  // the drip: a drop leaves the thorn, falls, is gone in the trough (the faster it draws, the oftener)
  const was = s.drop;
  if (s.drip > 0.02) s.drop += dt * (0.25 + 0.95 * s.drip);
  if (s.drop >= 1) s.drop -= 1;
  if (s.drop < was && s.drip > 0.02) v.drops++;
  const fall = s.drop > 0.72 ? (s.drop - 0.72) / 0.28 : 0, y = THORN_V.y - 0.012 - 0.17 * fall * fall, len = fall > 0 ? 0.012 + 0.03 * fall : 0.004 + 0.016 * s.drop;
  if (s.drip > 0.02) { a.set(THORN_V.x, y, THORN_V.z); b.set(THORN_V.x, y - len, THORN_V.z); T.set(T_DROP, a, b, 0, 0.0055); } else T.hide(T_DROP);
}
// a short thick place that runs along the thread as it is drawn (v.up: how the thread hangs there)
function glint(v, i, from, to) {
  const s = v.s, T = v.thread;
  if (s.sp < 0.02) { T.hide(T_GLINT + i); return; }
  const g = v.ga, h = v.gb, t = (s.runs + i * 0.37) % 1, t2 = t > 0.95 ? 1 : t + 0.05;
  const u = v.up, k = 4 * t * (1 - t), k2 = 4 * t2 * (1 - t2), dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z;
  g.x = from.x + dx * t - u.x * k; g.y = from.y + dy * t - u.y * k; g.z = from.z + dz * t - u.z * k;
  h.x = from.x + dx * t2 - u.x * k2; h.y = from.y + dy * t2 - u.y * k2; h.z = from.z + dz * t2 - u.z * k2;
  T.set(T_GLINT + i, g, h, 0, 0.0115);
}
// near only: the lock's clue
function marking(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  // 9. the lock's clue on the comb's shoulder: its three marks in the order that seals the gland, 0.8 s each, 1.6 s dark;
  //    a sealed gland pulses no more
  const clue = st.clue && !st.seal ? st.clue[LOCK] : null, n = Array.isArray(clue) ? Math.min(TOGGLES, clue.length) : 0;
  s.clock = n ? (s.clock + dt) % (n * 0.8 + 1.6) : 0.01;
  const i = Math.floor(s.clock / 0.8), lit = i < n && s.clock - i * 0.8 > 0.08 && s.clock - i * 0.8 < 0.68;
  if (i < n && v.clue.uI < 0.02) { const mark = v.marks[clue[i]] | 0; if (v.word[0] !== mark) { v.word[0] = mark; setWord(v.clue, v.word); } }
  v.clue.uI += glowStep((lit && v.word[0] === v.marks[clue[i]] ? 1.4 * s.lit : 0) - v.clue.uI);
}
// near only: what holds her. 10. an open band at each wrist, and the two lines from their rails to the inner elbows. Nobody there:
// the bands lie under the spars' points, the lines are drawn back onto the rails
function holding(D, dev, v, f) {
  const s = v.s, m = D._model(f.occ[0]);
  if (m) D._raise(m, 0.5);                                                    // (the silk's light on her face)
  arm(D, dev, v, m, 0); arm(D, dev, v, m, 1);
  v.blood.commit();
  // the hoses: dark and dull when they have been rinsed, red through and through when her blood stands in them
  const h = v.bloodDv.uColor, w = s.full; h.r = 0.05 + 0.37 * w; h.g = 0.036 - 0.018 * w; h.b = 0.036 - 0.012 * w;
  v.bloodDv.uI += glowStep((m ? 0.05 + (0.35 + 0.35 * s.sp) * s.full * s.line : 0.05) * (0.4 + 0.6 * dev.glowK) - v.bloodDv.uI);
}
function arm(D, dev, v, m, k) {
  const s = v.s, a = v.a, b = v.b, drop = s.at, sd = k ? 1 : -1, M = v.bones[B_CUFF + k], e = M.elements;
  b.x = sd * RAIL[0]; b.y = RAIL[1] + drop; b.z = RAIL[2]; D._toWorld(dev, b);
  if (!m) {
    P1.x = sd * (GRIP.x + 0.012); P1.y = GRIP.y + drop - 0.13; P1.z = GRIP.z - 0.005; S1.set(0.06, 0.06, 0.06); M.compose(P1, v.flat, S1);
    v.blood.hide(k); v.blood.hide(k + 2); v.blood.hide(k + 4);
    return;
  }
  // the forearm's own frame, brought into the device's; along it to the wrist, the band a little wider than the sleeve
  // (a joint's units are her skin's pixels: written out, so that nothing is made)
  const j = m.j[ELBOW[k]], y = 1.1 - m.B.lowerArm, wx = m.B.armW / 2 + 0.42, wz = m.B.armD / 2 + 0.42;
  M.multiplyMatrices(v.inv, j.matrixWorld);
  e[12] += e[4] * y; e[13] += e[5] * y; e[14] += e[6] * y;
  for (let i = 0; i < 3; i++) { e[i] *= wx; e[4 + i] *= wx; e[8 + i] *= wz; }
  if (s.line < 0.02) { v.blood.hide(k); v.blood.hide(k + 2); v.blood.hide(k + 4); return; }
  // the line: from the crook of the elbow, on the sleeve, over the arm's outer edge (a, c), and from there down to its rail (c, b) -
  // never through the arm, however she turns it; drawn back, its end runs home along the same way
  const aw = m.B.armW, ad = m.B.armD, c = v.c, home = 1 - s.line, q = j.matrixWorld.elements;
  a.x = sd * 0.4; a.y = -ad * 0.5 - 1.1; a.z = -ad * 0.5 - 0.1; a.applyMatrix4(j.matrixWorld);
  c.x = sd * (aw * 0.5 + 0.35); c.y = -ad * 0.5 - 0.9; c.z = 0; c.applyMatrix4(j.matrixWorld);
  const u = home < 0.5 ? home * 2 : 1, o = 1 - u, bx = -sd * 0.24 * aw, bz = 0.32 * ad;      // (round the edge: along the forearm's own x and -z)
  v.up.x = q[0] * bx + q[8] * bz; v.up.y = q[1] * bx + q[9] * bz; v.up.z = q[2] * bx + q[10] * bz;
  if (o > 0.02) {                                                                // (what is left of the curve from u on; written out: a number handed over is made anew)
    const w = 4 * u * o, oo = o * o, up = v.up;
    a.x += (c.x - a.x) * u - up.x * w; a.y += (c.y - a.y) * u - up.y * w; a.z += (c.z - a.z) * u - up.z * w;
    up.x *= oo; up.y *= oo; up.z *= oo;
    v.blood.set(k, a, c, 1, 0.008, v.up);
  } else v.blood.hide(k);
  if (home > 0.5) { const w = home * 2 - 1; c.x += (b.x - c.x) * w; c.y += (b.y - c.y) * w; c.z += (b.z - c.z) * w; }
  v.up.x = -q[0] * sd * 0.7 * s.line; v.up.y = -q[1] * sd * 0.7 * s.line; v.up.z = -q[2] * sd * 0.7 * s.line;
  v.blood.set(k + 2, c, b, 1, 0.008, v.up);
  // what runs in it: a thick place, out of her left arm to the trough and back into her right one, as fast as it draws
  if (s.sp < 0.02 || s.full < 0.5 || home > 0.02) { v.blood.hide(k + 4); return; }
  const t = k ? 0.92 * (1 - s.runs) : 0.92 * s.runs, t2 = t + 0.08, w = 4 * t * (1 - t), w2 = 4 * t2 * (1 - t2), g = v.ga, h = v.gb, up = v.up;
  g.x = c.x + (b.x - c.x) * t - up.x * w; g.y = c.y + (b.y - c.y) * t - up.y * w; g.z = c.z + (b.z - c.z) * t - up.z * w;
  h.x = c.x + (b.x - c.x) * t2 - up.x * w2; h.y = c.y + (b.y - c.y) * t2 - up.y * w2; h.z = c.z + (b.z - c.z) * t2 - up.z * w2;
  v.blood.set(k + 4, g, h, 0, 0.0125);
}
const RAIL = [0.53, 0.8, 0.28];                                                  // (where a line leaves its rail, over the spar's root)

const KIND = {
  tier: 'standard', at: [0, 1.6, 0.1], far: true, batch: true, ownGlow: true,
  seats: [seat(0, 0.085, 0)], pose: 'spinneret',
  standin: { on: 'endure', off: 'watch', mix: [['talk', 0.2], ['sag', 0.1]] },
  demo: { st: { sp: 0.6, bob: 0.4, drip: 0.6, ten: 0.75, seal: false, snarl: false, rk: 2, rest: false, ln: 2, clue: { seal: [1, 2, 0] } },
    st2: { sp: 1, bob: 0.9, drip: 1, ten: 0.35, seal: false, snarl: true, rk: 6, rest: true, ln: 2, clue: { seal: [1, 2, 0] } }, occ: 1 },
  reads: ['on', 'sp', 'bob', 'drip', 'ten', 'seal', 'snarl', 'rk', 'rest', 'ln', 'clue'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.95, 5.6, 0.06, 0.4, 2.5], detail: [-0.78, 1.45, -0.1, 1.9, 0.5, 0.08], cam: [4.6, 1.9, -0.1],
  beacons: [[LIP[0] - 0.2, 1.05, -0.2, 0.55, 'silk', (d) => c01(d.st.sp) * 0.8 * d.glowK], [MARK[0], MARK[1], MARK[2], 0.35, 'glow']],
  out: [-1.56, 1.8, -0.1],                                                        // (off the points of the rack's pegs, clear of the spindle over them: a bobbin is drawn off outward; what it eats comes by the feed, never by hand)
  pick: [[-1.42, 0.8, -0.3, -0.6, 2.6, 0.3], [-0.6, 0, -0.35, 0.65, 2.0, 0.5], [0.3, 1.9, -0.1, 1.45, 3.85, 0.4], [0.65, 0, -0.1, 1.45, 0.9, 0.5]],
  // a unit's hands: at the gland's point (the tangle's end hangs beside it), at the trough's lip, at the rack, at the rocker -
  // all on the machine, none within reach of her body
  service: { unjam: ['probe', [-1.04, 1.2, -0.22], 'wand'], collect: ['reach_up', [-1.2, 1.9, -0.12]], restart: ['lever', [1.04, 0.62, 0.02]],
    regrow: ['probe', [-1.04, 1.2, -0.22], 'wand'], repair: ['probe', [-1.02, 0.98, -0.24], 'wand'], service: ['probe', [-1.02, 0.98, -0.24], 'wand'] },   // (any other job: watched)
  sound: { r: 16, fn: 'spinneret' },

  parts(q) {
    const far = q < 0.7, qb = far ? q : 0.5, bone = [], chitin = [], sinew = far ? chitin : [], glow = [];
    // ---- the spine and its neck, the roots, the hub's knot
    if (far) {
      bone.push(sweep(SPINE, (t) => 0.1 - 0.03 * t, { radial: 5, segs: 6, knot: 0.3, q: 1 }), sweep(NECK, 0.062, { radial: 5, segs: 6, knot: 0.25, q: 1 }));
    } else {
      bone.push(vertebralArch(SPINE, { q: 0.5, pitch: 0.42, scale: (t) => 1.15 - 0.35 * t, vert: { r: 0.09, h: 0.29, proc: 0.15, trans: 0.09 }, back: [0.75, 0, 0.6] }));
      bone.push(vertebralArch(NECK, { q: 0.5, pitch: 0.6, scale: (t) => 0.86 - 0.2 * t, vert: { r: 0.085, h: 0.42, proc: 0.17, trans: 0.07 }, back: [0, 1, 0.2] }));
      chitin.push(sweep(SPINE, (t) => 0.056 - 0.018 * t, { radial: 6, segs: 6 }), sweep(NECK, 0.034, { radial: 5, segs: 6 }));          // the dark cord they ride on
    }
    bone.push(rootFlare([0.5, 0, 0.47], [0, 1, 0], 0.085, { q: far ? q : 0.6, seed: 14, spread: 1.7, h: 0.2, roots: 4 }), boneKnot([0.45, 2.02, 0.45], 0.12, { q: qb, seed: 9, sx: 1.2 }), boneKnot([HUB[0], HUB[1] - 0.02, HUB[2] + 0.13], 0.11, { q: qb, seed: 3 }));
    // ---- the board at her back: a keel of lacquer, and out of it seven pairs of pointed scutes raking out and up from its keel, each riding over
    //      the pair above, so that its edges are a saw's. Their smooth faces are toward her, a hand from her hair: every ridge and thorn of it stands
    //      out behind. Five short ribs of the spine grip it
    chitin.push(ribBand([[0.02, 0.02, 0.45], [0.02, 0.5, 0.44], [0.02, 1.1, 0.44], [0.02, 1.78, 0.55]], 0.1, { q: far ? 0.45 : 0.7, k: 0.1, keel: 0, twist: 0, segs: 5, radial: 6, up: [1, 0, 0], width: SLAB }));
    for (let i = 0; i < 7; i++) {
      if (far && i % 2) continue;
      const y = 1.66 - 0.235 * i, z = 0.49 - 0.014 * i + 0.014 * Math.max(0, i - 3) + [0.055, 0.045, 0.015, 0, 0, 0, 0][i], l = [1.16, 1.2, 1.06, 1, 0.92, 0.84, 0.74][i];
      for (const sd of [-1, 1]) {
        const k = l * (sd > 0 ? 1 : 0.95 + 0.04 * (i % 3)), up = i === 0 ? 1.12 : 1;
        chitin.push(ribBand([[0, y - 0.08, z - 0.03], [sd * 0.13 * k, y + 0.05 * up, z - 0.032], [sd * 0.27 * k, y + 0.2 * up, z - 0.012], [sd * 0.36 * k, y + 0.37 * up, z + 0.015]], 0.125 * (i === 0 ? 1.2 : 1), { q: far ? 0.45 : 0.72, k: 0.13, head: 1, keel: 0.7, keelSide: -sd, twist: 0, segs: 10, radial: 8, up: [0, 1, 0],
          width: SCUTE }));
      }
      // the ridge down its back: a thorn of bone over every pair
      if (!far) bone.push(ribBand([[0.02, y - 0.06, z + 0.01], [0.02, y - 0.01, z + 0.09], [0.02, y + 0.07, z + 0.15 - 0.008 * i]], 0.03, { q: 0.45, k: 0.5, head: 1.2, tip: 0.1, segs: 14, radial: 6, up: [1, 0, 0] }));
    }
    [[0.5, 0.29, -1], [0.72, 0.33, 1], [1.0, 0.35, -1], [1.24, 0.36, 1], [1.5, 0.4, -1]].forEach(([y, x, s], i) => {
      if (far && i % 2) return;
      const from = [0.52 - 0.03 * i, y + 0.02, 0.53];
      const pts = s < 0 ? [from, [0.1, y + 0.07, 0.58], [-x + 0.06, y + 0.05, 0.56], [-x - 0.06, y, 0.5], [-x - 0.05, y - 0.04, 0.44]] : [from, [x + 0.12, y + 0.05, 0.5], [x + 0.08, y + 0.02, 0.46], [x + 0.03, y - 0.02, 0.44]];
      bone.push(ribBand(pts, 0.032, { q: far ? q : 0.6, segs: 16, tip: 0.35, up: [0, 1, 0] }));
    });
    // ---- under her feet the board's scutes run on down and out over the floor, over the anchor's block: five pairs, flat, points
    //      forward and out, each over the next; roots come over their edge from behind; the rails the spars slide on
const slab = plateX(1.1, 1.12, { q: 0.3, th: 0.024, bevel: 0.09, seams: [0, 0], dome: 0 });
    if (slab.studs) slab.studs.dispose();
    chitin.push(slab.plate.rotateX(-Math.PI / 2).translate(0, 0.047, 0));
    for (let i = 0; i < 5; i++) {
      if (far && i % 2) continue;
      const z = 0.33 - 0.185 * i, k = [0.9, 1.04, 1.08, 0.98, 0.8][i], y = 0.077 - 0.002 * i;
      for (const sd of [-1, 1]) chitin.push(ribBand([[0, y, z + 0.1], [sd * 0.18 * k, y + 0.002, z + 0.02], [sd * 0.4 * k, y - 0.004, z - 0.1], [sd * 0.64 * k, 0.035, z - 0.25]], 0.13, { q: far ? 0.45 : 0.6, k: 0.11, head: 1, keel: 0.25, keelSide: sd > 0 ? 1 : -1, twist: 0, segs: 10, radial: 7, up: [0, 0, 1],
        width: SCUTE }));
    }
    for (const s of [-1, 1]) {
      if (!far) for (const [a, l] of [[0.44, 0.5]]) bone.push(ribBand([[s * a, 0.05, 0.5], [s * (a + 0.05), 0.045, 0.5 - l * 0.5], [s * (a + 0.02), 0.03, 0.5 - l], [s * (a + 0.09), 0.012, 0.42 - l]], 0.026, { q: 0.45, k: 0.7, head: 1.3, tip: 0.15, segs: 12, radial: 6, up: [0, 1, 0] }));
      const rail = [[s * 0.38, 0.32, 0.5], [s * 0.52, 0.44, 0.4], [s * 0.555, 0.62, 0.35], [s * 0.54, 0.82, 0.365], [s * 0.42, 0.98, 0.5]];
      bone.push(ribBand(rail, 0.03, { q: far ? q : 0.6, segs: 16, tip: 0.8, head: 1, up: [1, 0, 0] }));
    }
    // ---- the comb: a jawbone bent out of the neck, eight sockets, six pegs (the other two turn: build's)
    bone.push(ribBand([[-0.58, 2.3, 0.26], ...COMB], 0.074, { q: far ? q : 0.7, k: 0.6, head: 1.2, tip: 0.75, keel: 0.4, segs: 14, radial: 9, up: [0, 0, 1] }));
    chitin.push(carapace([[-0.58, 2.21, 0.27], [-0.76, 2.09, 0.17], [-0.91, 1.92, 0.11], [-1.01, 1.74, 0.06], [-1.11, 1.53, -0.02]], (t) => (0.072 + 0.022 * Math.sin(t * Math.PI)) * (1 - 0.6 * t * t * t), { q: far ? 0.45 : 0.6, n: far ? 3 : 4, radial: far ? 7 : 10, keel: 0.2, flare: 0.22 }));
    TOOTH.forEach((T, i) => {
      if (i > 1) { const e = T.p.clone().addScaledVector(T.d, PEG_L), m = T.p.clone().addScaledVector(T.d, 0.12); chitin.push(sweep([T.p.toArray(), m.toArray(), e.toArray()], (t) => 0.018 * (1 - 0.75 * t) + 0.034 * Math.exp(-((t / 0.11) ** 2)), { radial: far ? 3 : 5, ts: far ? [0, 0.2, 1] : [0, 0.08, 0.18, 0.5, 1] })); }
    });
    // ---- the gland: a dark core, the thorn at its foot the drip leaves by; five horn claws close round it (they move: build's),
    //      its light shows only between them
    chitin.push(latheX([[0, 0.02], [0.1, 0.0], [0.125, -0.05], [0.118, -0.12], [0.085, -0.2], [0.045, -0.28], [0.012, -0.345], [0, -0.35]], { seg: 6, q: 1 }).applyMatrix4(BEAK));
    // (one coil of light round it, two turns and a bit, from its collar down to its thorn, running on behind the claws)
    if (!far) {
      const coil = [], prof = (y) => (y > -0.12 ? 0.125 + (y + 0.05) * 0.1 : y > -0.2 ? 0.118 + (y + 0.12) * 0.41 : 0.085 + (y + 0.2) * 0.5) + 0.004;
      for (let k = 0; k <= 26; k++) { const u = k / 26, y = -0.045 - 0.235 * u, a = 0.9 + 2.2 * TAU * u; coil.push([Math.cos(a) * prof(y), y, Math.sin(a) * prof(y)]); }
      glow.push(sweep(coil, (t) => 0.003 + 0.011 * Math.sqrt(Math.sin(Math.PI * Math.min(1, 0.02 + t))), { radial: 3, nseg: 26 }).applyMatrix4(BEAK));
    }
    // ---- the trough: a split long bone, the silk lying in it (the work's light), carried by the feed that fills it
    const U = []; for (let k = 0; k <= 5; k++) { const a = Math.PI * (0.45 + 1.1 * k / 5); U.push([Math.cos(a), Math.sin(a)]); }
    for (let k = 5; k >= 0; k--) { const a = Math.PI * (0.45 + 1.1 * k / 5); U.push([Math.cos(a) * 0.74 + 0.02, Math.sin(a) * 0.74]); }
    bone.push(sweep(TROUGH, (t) => TR * (0.72 + 0.32 * Math.sin(Math.PI * (0.12 + 0.76 * t))), { profile: U, segs: far ? 8 : 10, q, cap: true, up: [0, 1, 0] }));
    const pool = TROUGH.map((p) => [p[0], p[1] - 0.012, p[2]]);
    glow.push(sweep(pool, (t) => TR * 0.6 * Math.sin(Math.PI * (0.08 + 0.84 * t)), { profile: (a) => [0.12 * Math.cos(a), Math.sin(a)], radial: 6, segs: 12, q, up: [0, 1, 0], cap: true }));
    const feed = [[0.42, 0.1, 0.54], [0.0, 0.16, 0.56], [-0.5, 0.2, 0.42], [-0.98, 0.34, 0.2], [-1.16, 0.62, -0.04], [-1.08, 0.84, -0.15]];
    const f1 = conduit(feed, 0.055, { q: far ? 0.3 : 0.4, collarEvery: far ? 9 : 1.1, ribs: far ? 2 : 6, flare: [0.8, 0.9], seed: 7, spines: 2 });
    chitin.push(f1.sheath); bone.push(f1.collars);
    // its foot on the floor, a strut to the trough's inner end; the hook that guides the thread
    bone.push(rootFlare([-0.86, 0, 0.26], [0, 1, 0], 0.055, { q: qb, seed: 12, spread: 2.4, h: 0.22, roots: 3 }), longBone([-0.86, 0.14, 0.26], [-0.86, 0.86, -0.06], { q: far ? q : 0.5, r: 0.032, seed: 7 }), boneKnot([-0.86, 0.86, -0.08], 0.055, { q: qb, seed: 15 }));
    const hook = [[-0.86, 0.88, -0.04], [-0.72, 1.12, 0.1], [-0.7, 1.4, 0.09], [-0.76, 1.565, -0.01], [-0.825, 1.55, -0.07]];
    bone.push(ribBand(hook, 0.026, { q: far ? q : 0.7, segs: 20, tip: 0.35, up: [1, 0, 0] }));
    // the two lines' housings: from each rail back into the machine - her left arm's to the trough, her right arm's round to the feed
    for (const [path, sd] of [[[[-0.54, 0.78, 0.38], [-0.66, 0.8, 0.32], [-0.78, 0.76, 0.18], [-0.86, 0.72, 0.02]], 4], [[[0.54, 0.78, 0.38], [0.68, 0.68, 0.38], [0.68, 0.44, 0.42], [0.52, 0.22, 0.5]], 9]]) {
      const c = conduit(path, 0.03, { q: far ? 0.3 : 0.4, collarEvery: 9, ribs: far ? 3 : 11, flare: [0.5, 0.8], seed: sd, spines: 1 });
      chitin.push(c.sheath); if (!far) bone.push(c.collars); else c.collars.dispose();
    }
    // ---- what drives it: a low crouched thing on the floor at her right, all plates: a dark core, and over its ridge five pairs of
    //      pointed scutes raking down its flanks like the board's; tendon in its joints, the rocker's bearing on top
    const mass = [[0.6, 0.08, 0.38], [0.78, 0.2, 0.3], [0.94, 0.25, 0.21], [1.06, 0.25, 0.15], [1.18, 0.14, 0.11], [1.22, 0.02, 0.09]];
    chitin.push(sweep(mass, (t) => 0.07 + 0.075 * Math.sin(Math.PI * Math.min(1, 0.1 + t * 0.85)), { radial: far ? 4 : 7, segs: far ? 4 : 8 }));
    for (let i = 0; i < 5; i++) {
      if (far && i % 2) continue;
      const x = 0.7 + 0.125 * i, z = 0.335 - 0.054 * i, y = [0.27, 0.36, 0.41, 0.4, 0.33][i], w = [0.14, 0.185, 0.21, 0.2, 0.15][i];
      for (const sd of [-1, 1]) {
        const at = (o, dy, b) => [x + 0.39 * sd * o * w - 0.92 * b, y + dy, z + 0.92 * sd * o * w + 0.39 * b];
        chitin.push(ribBand([at(-0.1, 0.0, -0.03), at(0.5, -0.02, -0.01), at(1.02, -0.13, 0.02), at(1.28, -0.31, 0.075)], 0.105, { q: far ? 0.45 : 0.72, k: 0.16, head: 1, keel: 0.7, keelSide: 1, twist: 0, segs: 10, radial: 8, up: [0.92, 0.1, -0.39],
          width: SCUTE }));
      }
    }
    bone.push(boneKnot([PIVOT[0], PIVOT[1], PIVOT[2] + 0.03], 0.085, { q: qb, seed: 22 }), rootFlare([1.2, 0, 0.1], [0, 1, 0], 0.09, { q: qb, seed: 31, spread: 2.0, h: 0.14 }));
    for (const [x, y, z, l] of [[0.72, 0.29, 0.33, 0.13], [0.86, 0.37, 0.27, 0.17], [0.99, 0.41, 0.21, 0.13]]) bone.push(ribBand([[x + 0.03, y - 0.05, z], [x, y + l * 0.5, z + 0.01], [x - 0.07, y + l, z + 0.04]], 0.042, { q: far ? 0.45 : 0.5, k: 0.6, tip: 0.1, segs: 12, radial: 6, up: [0.39, 0, 0.92] }));   // (its ridge's thorns)
    for (const [a, b] of [[[0.6, 0.3, 0.42], [1.12, 0.42, 0.2]], [[0.62, 0.62, 0.45], [1.1, 0.47, 0.18]]]) sinew.push(sweep([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.05, (a[2] + b[2]) / 2], b], (t) => 0.016 + 0.018 * Math.sin(Math.PI * t), { q, radial: 6, segs: 11 }));
    // the band from the wheel's rim to the two live spindles, and a tendon stay from the neck to the hub
    if (!far) {
      for (const [i, an] of [[0, 3.55], [1, 3.32]]) { const T = TOOTH[i].p.clone().addScaledVector(TOOTH[i].d, 0.04), E = new THREE.Vector3(Math.cos(an) * R * 0.95, Math.sin(an) * R * 0.95, 0.03).applyMatrix4(TILTED); sinew.push(sweep([E.toArray(), E.clone().lerp(T, 0.5).toArray(), T.toArray()], 0.008, { radial: 4, segs: 4 })); }
      sinew.push(sweep([[-0.18, 2.36, 0.44], [0.14, 2.62, 0.42], [0.44, 2.86, 0.34]], (t) => 0.014 + 0.008 * Math.sin(Math.PI * t), { radial: 5, segs: 12 }));
      // the scute the clue's mark stands on
      const sc = plateX(0.19, 0.19, { q: 0.4, th: 0.03, bevel: 0.05, seams: [0, 0], dome: 0.01 }); if (sc.studs) sc.studs.dispose();
      chitin.push(sc.plate.rotateY(Math.PI).rotateZ(0.5).translate(MARK[0], MARK[1], MARK[2] + 0.04));
    }
    return far ? { base: { bone, chitin } } : { base: { bone, chitin, sinew, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    const mats = (n) => { const a = []; for (let i = 0; i < n; i++) a.push(new THREE.Matrix4()); return a; };
    v.bones = mats(24); v.bonesD = mats(24);                                       // (a shader's matrices are 24, used or not)
    for (let i = 0; i < 3; i++) v.bonesD[i] = v.bones[i];                            // (the wheel, its rod, its rocker: one motion in both draws)
    v.boneDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: v.bones };
    v.darkDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: v.bonesD };
    for (const [n, m, dv] of [['spinBone', 'bone', v.boneDv], ['spinDark', 'chitin', v.darkDv]]) {
      const o = D._mesh(S.g[n], S.m.mv(m, 'SKIN'), dv, v.grp);
      o.frustumCulled = false; D._farGeo(v, o, S.g[n + 'Far']);
    }
    // where the turning things stand, once: each spindle's frame, each tooth's
    v.foot = TOOTH.map((T) => new THREE.Matrix4().compose(T.p, new THREE.Quaternion().setFromUnitVectors(UP, T.d), new THREE.Vector3(1, 1, 1)));
    v.palp = [0, 1, 2].map((i) => new THREE.Vector3(LIP[0] - 0.05 + 0.03 * Math.cos(i * TAU / PALPS), LIP[1] - 0.07, LIP[2] + 0.03 * Math.sin(i * TAU / PALPS)));
    // the silk (one draw, T_*): lit like any thread, and with a sheen of its own that comes up with the draw
    v.sheen = hexCol(SHEEN); v.sheenHex = SHEEN;
    v.threadDv = { uLL: dev.u.uLL, uColor: v.sheen, uI: 0.001 };
    v.thread = D._flex(TUBES, 6, 5, S.m.cryst, v.threadDv, near);
    v.bloodDv = { uLL: dev.u.uLL, uColor: rawCol(0.05, 0.036, 0.036), uI: 0.05 };       // (the two lines, two tubes each, and what runs in them)
    v.blood = D._flex(6, 5, 3, S.m.cryst, v.bloodDv, v.att);
    v.gdv.uColor = hexCol('#f2b48e');                                            // (the silk's own light: the gland, the trough)
    v.clue = { uColor: dev.u.uGlowC, uI: 0.001, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.clue, v.word);
    v.marks = []; for (let i = 0; i < TOGGLES; i++) v.marks.push(glyphWord('order:' + LOCK + ':' + i)[0]);
    if (new Set(v.marks).size < TOGGLES) v.marks = v.marks.map((x, i) => GLYPH_NUM0 + (i + 1) % 6);
    const face = D._mesh(S.g.quad, S.m.glyph, v.clue, near);
    face.position.set(MARK[0], MARK[1], MARK[2] - 0.012); face.rotation.set(0, Math.PI, 0); face.scale.setScalar(0.17);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.up = new THREE.Vector3(); v.ga = new THREE.Vector3(); v.gb = new THREE.Vector3(); v.roll = new THREE.Vector3(); v.rollD = new THREE.Vector3();
    v.bobAt = [new THREE.Vector3(), new THREE.Vector3()];
    v.s = { sp: 0.01, wheel: 0.41, spin: 0.01, bob: 0.01, ten: 0.5, rest: 0.01, seal: 0.01, snarl: 0.01, drip: 0.01, drop: 0.01, roll: 0.01, palp: 0.01, clock: 0.01, shake: 0.01, at: 0.01, breath: 0.01, live: 0.01, lit: 0.01, line: 0.01, full: 0.01, runs: 0.01, rolling: 0 };
    v.rk = [0.01, 0.01, 0.01, 0.01, 0.01, 0.01];
    v.inv = new THREE.Matrix4().makeRotationY(dev.yaw).setPosition(dev.ox, dev.oy, dev.oz).invert(); v.flat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2);
    v.drops = 0; v.heard = 0;
    for (let s = 0; s < 2; s++) v.bones[B_CUFF + s].makeScale(0, 0, 0);
  },

  frame(D, dev, v, f) {
    easing(D, dev, v, f); turning(D, dev, v, f); racking(D, dev, v, f);
    if (f.full) { spinning(D, dev, v, f); holding(D, dev, v, f); marking(D, dev, v, f); }
  },
  // what her pose needs of the machine: how far down the spars are now
  hx(D, dev, v, slot, out) { out.sd = v && v.s ? v.s.rest : dev.st.rest ? 1 : 0; },
  onFx(D, dev, v, m) {
    if (!v || !v.s) return;
    if (m.kind === 'hollow_bobbin') { v.s.roll = 1; v.s.bob = 0.01; } else if (m.kind === 'hollow_jam') v.s.shake = 1;
  },
};
export default KIND;

// its voice: the whirr of two spindles (louder and higher with the draw), the plink of the gland's drop in the trough
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    // two saws a hair apart, only their buzz let through a narrow band; a slow swell once a turn of the wheel
    const o1 = c.createOscillator(), o2 = c.createOscillator(), bp = c.createBiquadFilter(), trem = c.createGain(), lfo = c.createOscillator(), depth = c.createGain(), gain = c.createGain();
    o1.type = 'sawtooth'; o1.frequency.value = 63 + dev.seed % 4; o2.type = 'sawtooth'; o2.frequency.value = 64.3 + dev.seed % 4;
    bp.type = 'bandpass'; bp.frequency.value = 400; bp.Q.value = 3.2; trem.gain.value = 0.8; lfo.type = 'triangle'; lfo.frequency.value = 0.8; depth.gain.value = 0.18; gain.gain.value = 0;
    o1.connect(bp); o2.connect(bp); bp.connect(trem); lfo.connect(depth); depth.connect(trem.gain); trem.connect(gain); gain.connect(au.master);
    o1.start(); o2.start(); lfo.start();
    dev.snd = { gain, bp, lfo, o1, o2, nodes: [o1, o2, lfo, depth, bp, trem, gain] };
  }
  const sp = v && v.s ? v.s.sp : 0, S = dev.snd, t = c.currentTime;
  S.gain.gain.setTargetAtTime(0.05 * k * Math.min(1, sp * 2.5), t, 0.3);
  S.bp.frequency.setTargetAtTime(400 + 300 * sp, t, 0.4);
  S.o1.frequency.setTargetAtTime((52 + 26 * sp) + dev.seed % 4, t, 0.5); S.o2.frequency.setTargetAtTime((53.3 + 26.6 * sp) + dev.seed % 4, t, 0.5);
  S.lfo.frequency.setTargetAtTime(0.4 + 0.9 * sp, t, 0.4);
  if (v && v.drops !== v.heard) { v.heard = v.drops; const e = au.vol.effects; if (e > 0.01) au._tone(1500 + 220 * (v.drops % 3), 0.09, 0.022 * k / e, 'sine', 0.82); }
}

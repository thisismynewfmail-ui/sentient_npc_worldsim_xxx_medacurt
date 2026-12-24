// kind_orrery.js - the Haem Orrery (plan WP-D4.1; docs/hollow-kinds/orrery.md): three crossing rings of dark glass turn
// over a reclined woman. One spine grows out of the floor behind the couch, climbs behind her head and bends forward over
// her like a neck; the hub hangs from its tip, a caged glass bowl. The rings run through bone bearings on an arm of the
// spine; the inner one is carried by the hub's lit spokes. The spine's foot sends out two long ribs that are her arm rests,
// and a third round her left, the counterweight's lever; the seat stands on a root of its own, in a cradle of ribs (it
// stands clear of her skirts: they fall round it). On her right a calyx of bone holds the sealed flasks,
// and behind it a cup of bone takes the salt.
//
// WHAT EACH PART SHOWS: the rings' turning - st.sp (dark cells part from the clear at speed: uSep); the bowl - st.bowl; the
// couch's back - st.tilt; the lap ribs - is somebody held; the two lines - st.ln: at her elbows or hanging, and which way
// the blood in them and in the glass over her head runs; the flasks - st.fl; the counterweight slipped, its lever down, the rings hung crooked and drained
// - st.cw; the lights at the three petal catches - the lock's clue (st.clue.catches), left to right.
import * as THREE from 'three';
import { c01, rawCol, setHex, sweep, pathArc, rootFlare, boneKnot, ribBand, longBone, vertebralArch, flask, seatGeo,
  ringTube, tendonWrap, carapace, latheX, withAttr, mergeX } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';

// ---- the plan, in metres from the anchor cell's floor middle: x to her right, y up, z to her back (she faces -z)
const SEAT = [0, 0.55, 0.15];                      // the couch (poses.SEATS.couch)
const HINGE = [0, 0.51, 0.398], BACK0 = 0.17;       // the back's pivot and its lean as built
const C = [0, 2.48, -0.1];                         // the hub: the three rings' common middle, a hand's breadth and more over the tallest woman's head
// the rings: radius, tilt about z (their low sides lie out beyond her arms: no ring crosses her), speed. Each passes x = 0
// only level with the hub, behind her and in front of her: there the bearings hold them
const RINGS = [[0.7, 0.34, 0.5], [0.9, -0.77, -1.1], [1.1, 0.85, 1.8]];
const SPINE = [[0, -0.02, 1.26], [0, 0.42, 1.4], [0, 1.1, 1.49], [0, 1.95, 1.48], [0, 2.76, 1.22], [0, 3.28, 0.64], [0, 3.3, 0.12], [0, 2.96, -0.1]];
const RACK = [0.84, 0.98, -0.14], FL = 3;          // the calyx of the flasks (the Drone takes them from beside her feet)
const REST = [[0.05, 0.3, 1.36], [0.3, 0.27, 1.16], [0.52, 0.36, 0.78], [0.5, 0.55, 0.46], [0.447, 0.641, 0.26], [0.44, 0.65, 0.08], [0.455, 0.632, -0.08], [0.485, 0.6, -0.23]];
const BAND = [0.485, 0.6, -0.23], BAND_H = 0.205;    // the lap ribs' roots at the arm rests' ends; their clear height as built
const LEVER = [[0, 0, 0], [-0.44, -0.05, -0.2], [-0.86, 0.0, -0.82], [-0.92, 0.07, -1.4], [-0.78, 0.12, -1.86], [-0.64, 0.17, -1.93]];
const PIVOT = [0, 1.0, 1.46], WEIGHT = [0, 1.42, 1.6], DROP = 0.24;       // the lever's root on the spine; the weight; how far the lever falls, rad
const PORT = [0.45, 0.59, 0.12];                  // where the two lines leave the arm rests
const LINE_UP = [[0.465, 0.56, 0.14], [0.53, 0.4, 0.5], [0.3, 0.42, 1.12], [0.08, 1.0, 1.4]];
// the glass that carries her blood on from there: from her two channels' ends on the spine over her head into the bowl's foot,
// and from the hub back along the bearings' arm to the chute, what the rings have kept
const RISE = [0.08, 1.0, 1.4], BOWL_IN = [0.05, C[1] - 0.15, -0.03], KEPT = [[0.03, C[1] + 0.1, -0.08], [0.07, C[1] + 0.12, 1.2]];
const FEED = [0.93, 0.86, 0.84];                  // the brine port: a cup of bone on her right, behind the calyx, salt lying in it
const STEM = [0, 0.14, -0.19];                      // where the footrest's shank leaves the couch's root

const FOOT = [0, 0.5, -0.46], LAP_Y = 0.85;        // the footrest as it waits: a middling woman's soles; and the height of her lap

const SP = new THREE.CatmullRomCurve3(SPINE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const on = (t, dx = 0, dy = 0, dz = 0) => { const p = SP.getPointAt(t); return [p.x + dx, p.y + dy, p.z + dz]; };

// shapes made once for the kind (their shader channels must survive: never in parts())
function shapes(g) {
  if (g.orrRing) return;
  g.orrRing = ringTube(1, 0.04, { seg: 42, radial: 7 });
  g.orrRingFar = ringTube(1, 0.045, { q: 0.45, seg: 40, radial: 8 });
  const f = flask({ q: 0.5, h: 0.34, r: 0.15, claws: 0, tubes: 0, lean: 0, seed: 7 }), ff = flask({ q: 0.4, h: 0.34, r: 0.15, claws: 0, tubes: 0, lean: 0, seed: 7 });
  const s = flask({ q: 0.3, h: 0.26, r: 0.052, neck: 0.42, claws: 0, tubes: 0, lean: 0, seed: 5 });
  g.orrBowl = f.fluid; g.orrBowlFar = ff.fluid; g.orrVial = s.fluid;
  for (const p of [f, ff, s]) for (const k of ['glass', 'cap', 'claws']) p[k].dispose();
  g.orrNeedle = sweep([[0, 0, 0], [0.33, 0.02, 0], [0.7, 0.012, 0], [1, 0, 0]], (t) => 0.011 * (1 - 0.55 * t), { radial: 4, segs: 4, cap: true });
  g.orrLimbs = limbs();
}

// the parts of bone that move, one draw (SKIN: aK says which bone carries a piece): 0 the footrest, 1 its shank, 2 and 3 the
// lap's two ribs, 4 the counterweight, 5 its lever. Each stands in its own frame, its joint at the origin
const FOOT_B = 0, SHANK = 1, LAP = 2, WGT = 4, LEV = 5;
function limbs() {
  const out = [], add = (k, ...L) => { for (const g of L) { const n = g.attributes.position.count; g.setAttribute('aK', new THREE.Float32BufferAttribute(new Float32Array(n).fill(k), 1)); out.push(withAttr(withAttr(g, 'aT', 0), 'aW', 0)); } };
  // the footrest: a keel across, a fan of ribs under each sole
  add(FOOT_B, ribBand([[-0.14, -0.036, 0.03], [-0.08, -0.032, 0.005], [0, -0.05, 0], [0.08, -0.032, 0.005], [0.14, -0.036, 0.03]], 0.034, { q: 0.5, segs: 30, radial: 6, head: 0, width: (t) => 0.3 + 0.7 * Math.sin(Math.PI * t), up: [0, 0, 1] }), boneKnot([0, -0.071, 0.024], 0.034, { q: 0.4, seed: 71 }));
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) add(FOOT_B, ribBand([[s * 0.012, -0.062, 0.02 * (i - 1)], [s * (0.05 + 0.02 * i), -0.036, 0.05 * (i - 1)], [s * (0.1 + 0.014 * i), -0.011, 0.075 * (i - 1)], [s * (0.14 + 0.012 * i), -0.002, 0.1 * (i - 1)]], 0.015, { q: 0.45, segs: 26, radial: 5, tip: 0.15 }));
  // its shank, a metre long in its own frame (drawn out to her soles): knuckled, bowed under
  add(SHANK, sweep([[0, 0, 0.02], [0, -0.05, -0.3], [0, -0.06, -0.7], [0, 0, -1]], (t) => 0.034 - 0.012 * t + 0.012 * Math.exp(-(((t - 0.55) / 0.08) ** 2)), { radial: 6, nseg: 9, knot: 0.3, q: 1 }));
  // the lap's ribs: from an arm rest's end over her lap past its middle, a talon beside each: the two sides mesh like fingers
  for (let i = 0; i < 2; i++) add(LAP + i,
    ribBand([[0, 0, 0], [0.004, 0.1, 0], [-0.05, 0.19, 0], [-0.19, 0.226, 0], [-0.35, 0.222, 0.004], [-0.47, 0.205, 0.012]], 0.042, { q: 0.8, segs: 26, radial: 8, tip: 0.16, up: [0, 0, 1] }),
    ribBand([[-0.03, 0.17, 0.0], [-0.1, 0.222, -0.045], [-0.24, 0.232, -0.085], [-0.4, 0.21, -0.092]], 0.02, { q: 0.6, segs: 26, radial: 6, tip: 0.15, up: [0, 0, 1] }));
  // the counterweight: a heavy vertebra ridden by two knuckles, on the spine's back
  add(WGT, boneKnot([0, 0, 0.05], 0.11, { q: 0.6, seed: 41, sx: 1.3 }), boneKnot([0, -0.12, 0.03], 0.075, { q: 0.5, seed: 43, sx: 1.2 }),
    ribBand([[-0.02, 0.05, 0.12], [-0.12, 0.05, 0.04], [-0.115, 0.03, -0.1], [-0.05, 0.02, -0.16]], 0.03, { q: 0.5, segs: 30, radial: 6, tip: 0.2 }), ribBand([[0.02, 0.05, 0.12], [0.12, 0.05, 0.04], [0.115, 0.03, -0.1], [0.05, 0.02, -0.16]], 0.03, { q: 0.5, segs: 30, radial: 6, tip: 0.2 }),
    ribBand([[0, -0.1, 0.06], [0.01, -0.24, 0.09], [0, -0.36, 0.04], [0, -0.42, -0.02]], 0.035, { q: 0.5, segs: 26, radial: 6, tip: 0.12 }));
  // its lever: one long rib round her left side, hooked at its end, bound where a hand takes it
  add(LEV, sweep(LEVER, (t) => (0.05 - 0.036 * t * t) * (1 + 0.12 * Math.sin(t * 21)) * (t > 0.9 ? 1 - 9 * (t - 0.9) : 1), { radial: 6, segs: 10, knot: 0.31, q: 1 }), boneKnot([-0.01, 0, 0], 0.075, { q: 0.5, seed: 12 }), tendonWrap(LEVER, 0.8, 0.92, 0.024, { q: 0.45, turns: 3 }),
    ribBand([[-0.88, 0.02, -1.0], [-0.98, 0.11, -1.1], [-1.0, 0.22, -1.3], [-0.95, 0.3, -1.45]], 0.026, { q: 0.5, segs: 24, radial: 5, tip: 0.12 }), ribBand([[-0.7, 0.0, -0.5], [-0.84, 0.08, -0.6], [-0.9, 0.2, -0.78], [-0.88, 0.29, -0.92]], 0.03, { q: 0.5, segs: 24, radial: 5, tip: 0.12 }));
  return mergeX(out);
}
// a moving piece's matrix, written in place. turnX: T(K0..2) Rx(K3) S(1, 1, K7); turnZ: T(K0..2) Rz(K3), its x and z turned
// about (K4 -1: the other side's), S(1, K7, 1)
function turnX(M) {
  const m = M.elements, c = Math.cos(K[3]), n = Math.sin(K[3]);
  m[0] = 1; m[1] = m[2] = 0; m[4] = 0; m[5] = c; m[6] = n; m[8] = 0; m[9] = -n * K[7]; m[10] = c * K[7]; m[12] = K[0]; m[13] = K[1]; m[14] = K[2];
}
function turnZ(M) {
  const m = M.elements, c = Math.cos(K[3]), n = Math.sin(K[3]);
  m[0] = c * K[4]; m[1] = n * K[4]; m[2] = 0; m[4] = -n * K[7]; m[5] = c * K[7]; m[6] = 0; m[8] = m[9] = 0; m[10] = K[4]; m[12] = K[0]; m[13] = K[1]; m[14] = K[2];
}

// one instance's matrix, written in place: T(K0..2) Rz(K3) Ry(K4) T(K5, 0, K6) S(K7, K8, K8).  (The numbers go through K:
// a computed number handed to a function is boxed, and a frame allocates nothing.)
const K = new Float64Array(9);
function put(mesh, i) {
  const m = mesh.instanceMatrix.array, o = i * 16, cz = Math.cos(K[3]), sz = Math.sin(K[3]), cy = Math.cos(K[4]), sy = Math.sin(K[4]), a = K[7], b = K[8];
  m[o] = cz * cy * a; m[o + 1] = sz * cy * a; m[o + 2] = -sy * a; m[o + 3] = 0;
  m[o + 4] = -sz * b; m[o + 5] = cz * b; m[o + 6] = 0; m[o + 7] = 0;
  m[o + 8] = cz * sy * b; m[o + 9] = sz * sy * b; m[o + 10] = cy * b; m[o + 11] = 0;
  m[o + 12] = K[0] + cz * (cy * K[5] + sy * K[6]); m[o + 13] = K[1] + sz * (cy * K[5] + sy * K[6]); m[o + 14] = K[2] - sy * K[5] + cy * K[6]; m[o + 15] = 1;
}
const CROOK = [0.36, 0.1, -0.34];                  // how far a shifted counterweight lets each ring hang from its plane, rad: 21, 6 and 19 degrees
// the lines' ends as vectors made once: their ports, where they hang when nobody is there
const PORTS = [-1, 1].map((s) => new THREE.Vector3(s * PORT[0], PORT[1], PORT[2] + 0.02));
const LOOPS = [-1, 1].map((s) => new THREE.Vector3(s * (PORT[0] + 0.05), PORT[1] - 0.2, PORT[2] - 0.13));
// the inner crook of the elbow e: 0.6 px up, 2.1 px in front of its joint
function crook(e, b) {
  const m = e.matrixWorld.elements;
  b.x = m[4] * 0.6 - m[8] * 2.1 + m[12]; b.y = m[5] * 0.6 - m[9] * 2.1 + m[13]; b.z = m[6] * 0.6 - m[10] * 2.1 + m[14];
}
const RISES = [[-RISE[0], RISE[1], RISE[2]], RISE, [-BOWL_IN[0], BOWL_IN[1], BOWL_IN[2]], BOWL_IN, KEPT[0], KEPT[1]].map((p) => new THREE.Vector3(...p));
const NEEDLES = 6, BEADS = 4, GLOWS = NEEDLES + BEADS + FL;

const KIND = {
  tier: 'standard', at: [0, 1.5, 0.2], far: true, batch: true,
  seats: [seat(SEAT[0], SEAT[1], SEAT[2])], pose: 'orrery',
  standin: { on: 'endure', off: 'doze', mix: [['watch', 0.2], ['sag', 0.15]] },
  crown: { at: [0, 2.92, 0.2], n: 1, slack: 1.05 },
  demo: { st: { sp: 0.9, bowl: 0.85, tilt: 1, cw: 0, fl: 2, ln: 2, clue: { catches: [1, 0, 2] } }, st2: { sp: 0, bowl: 0, tilt: 0.4, cw: 1, fl: 1, ln: 1, clue: { catches: [1, 0, 2] } }, occ: 1 },
  reads: ['sp', 'bowl', 'tilt', 'cw', 'fl', 'ln'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.6, 6.0, 0.1, 0.5, 2.4], detail: [0.1, 1.5, 0.1, 2.2, 0.6, 0.12], cam: [5.2, 2.1, -0.12],
  beacons: [[C[0], C[1], C[2], 1.2, 'blood', (d) => c01(0.25 + 0.75 * d.st.sp) * (d.pw > 0.2 ? 1 : 0.25 + 3.75 * d.pw) * d.glowK]],
  pick: [[-0.55, 0, -0.8, 0.55, 1.2, 1.0], [0.58, 0, -0.4, 1.1, 1.5, 0.3], [-1.02, 0.75, -0.5, -0.7, 1.35, 0.7], [-0.3, 0, 1.0, 0.3, 3.3, 1.7], [-0.4, 2.1, -0.5, 0.4, 3.3, 1.0]],
  // (the machine's own points only: any other job, and whatever guides her in or out, is watched - never a hand to her. All
  // of them within an arm of the unit's stand at her feet: the lever's end on her left, down when it must be pushed home)
  service: { rebalance: ['lever', [-0.76, 1.1, -0.42]], unjam: ['lever', [-0.76, 0.74, -0.36]], restart: ['lever', [-0.76, 1.1, -0.42]],
    collect: ['lift', [0.79, 1.14, -0.3], 'haem_flask'], flask: ['lift', [0.79, 1.14, -0.3], 'haem_flask'] },
  // where a loading arm lifts a full flask off (the calyx's middle, open above) and where it sets salt down (the brine cup)
  out: [RACK[0], RACK[1] + 0.14, RACK[2]], in: [FEED[0], FEED[1] + 0.02, FEED[2]],
  sound: { r: 16, fn: 'orrery' },

  parts(q) {
    const far = q < 0.7, qb = far ? 0.4 : 0.6, bone = [], chitin = [];
    // the spine: vertebrae on a dark cord, thick at the root, thin at the hub it carries
    if (far) bone.push(sweep(SPINE, (t) => 0.125 - 0.07 * t, { radial: 5, segs: 12, knot: 0.35, q: 1 }));
    else {
      bone.push(vertebralArch(SPINE, { q: 0.36, pitch: 0.29, scale: (t) => 1.3 - 0.7 * t, vert: { r: 0.09, h: 0.12, proc: 0.13, trans: 0.09, artic: false }, back: [0, 0, 1] }));
      chitin.push(sweep(SPINE, (t) => 0.082 - 0.05 * t, { radial: 6, segs: 8 }));
    }
    bone.push(rootFlare([0, 0, 1.26], [0, 1, 0], 0.12, { q: far ? 0.4 : 0.6, seed: 11, spread: 2.5, h: 0.34 }));
    // the couch: a root of its own out of the deck, a cradle of ribs that carries the pad
    const couch = seatGeo('couch', { q: far ? 0.3 : 0.4, seed: 4, w: 0.46, d: 0.3, tall: 0.5 });
    couch.frame.dispose(); couch.back.dispose();
    chitin.push(couch.pad.translate(0, -0.026, 0.05));
    bone.push(rootFlare([0, 0, 0], [0, 1, 0], 0.07, { q: far ? 0.4 : 0.7, seg: 12, nv: 7, seed: 23, spread: 1.45, h: 0.2, roots: 3 }).rotateY(Math.PI / 6).scale(0.8, 1, 0.55).translate(0, 0, -0.21),
      sweep([[0, 0.05, -0.21], [0, 0.2, -0.14], [0, 0.33, -0.02], [0, 0.42, 0.06], [0, 0.45, 0.2]], (t) => 0.07 - 0.036 * t, { radial: far ? 5 : 7, segs: far ? 8 : 16, knot: 0.16, cap: true, q: 1 }));
    for (let i = 0; i < 4; i++) for (const s of [-1, 1]) {
      const z = -0.055 + 0.085 * i, y = 0.4 + 0.012 * i;
      bone.push(ribBand([[s * 0.01, y - 0.03, 0.03 + z * 0.4], [s * 0.1, y - 0.015, z * 0.9], [s * 0.195, y + 0.025, z], [s * 0.226, y + 0.066, z - 0.012]], 0.028, { q: far ? 0.4 : 0.5, segs: 26, radial: 6, tip: 0.22, up: [0, 0, 1] }));
    }
    // her arm rests: two long ribs from the spine's foot, round and up beside her, a knuckle at each end for the lap's ribs
    for (const s of [-1, 1]) {
      const P = REST.map((p) => [s * p[0], p[1], p[2]]);
      bone.push(sweep(P, (t) => 0.05 - 0.028 * Math.min(1, t * 1.5), { radial: far ? 5 : 6, segs: far ? 6 : 9, knot: 0.24, cap: true, q: 1 }), boneKnot([s * BAND[0], BAND[1], BAND[2]], 0.043, { q: qb * 0.8, seed: 33 + s }));
      if (!far) chitin.push(tendonWrap(P, 0.3, 0.42, 0.034, { q: 0.4, turns: 2.2 }));
    }
    // the back's neck: from the spine to the hinge
    bone.push(longBone(on(0.09), [0, 0.49, 0.55], { q: qb, r: 0.05, knobs: 1, seed: 9 }), boneKnot([0, 0.505, 0.53], 0.055, { q: qb, seed: 19 }));
    // the bearings' arm: one long bone forward from the spine over her head, a clamp on it where each ring passes
    const armA = [0, C[1] + 0.13, 1.33], armB = [0, C[1] + 0.15, 0.54];
    bone.push(longBone(armA, armB, { q: qb, r: 0.034, knobs: 1, seed: 3 }));
    for (let i = 0; i < 3; i++) {
      const z = C[2] + RINGS[i][0];
      bone.push(boneKnot([0, C[1] + 0.145, z], 0.05, { q: qb * 0.8, seed: 30 + i }));
      if (!far) for (const s of [-1, 1]) bone.push(ribBand([[s * 0.02, C[1] + 0.13, z], [s * 0.055, C[1] + 0.06, z + s * 0.012], [s * 0.04, C[1] - 0.045, z + s * 0.02], [0, C[1] - 0.062, z + s * 0.012]], 0.021, { q: 0.45, segs: 36, radial: 5, tip: 0.5, keel: 0, up: [0, 0, 1] }));
    }
    // the hub: the neck's knot, a cage of claws round the bowl
    const cage = flask({ q: far ? 0.3 : 0.38, h: 0.34, r: 0.15, claws: far ? 3 : 4, tubes: 0, lean: 0, seed: 7 });
    cage.glass.dispose(); cage.fluid.dispose();
    const HB = [C[0], C[1] - 0.17, C[2]];
    bone.push(cage.claws.translate(...HB)); chitin.push(cage.cap.translate(...HB));
    bone.push(sweep([[0, 2.98, -0.1], [0.012, 2.8, -0.1], [0, C[1] + 0.2, C[2]]], (t) => 0.032 - 0.012 * t, { radial: 6, segs: 6, q: qb, knot: 0.3 }));
    if (far) bone.push(boneKnot([WEIGHT[0], WEIGHT[1], WEIGHT[2] + 0.05], 0.11, { q: 0.3, seed: 41, sx: 1.3 }), sweep(LEVER.map((p) => [p[0] + PIVOT[0], p[1] + PIVOT[1], p[2] + PIVOT[2]]), (t) => 0.05 - 0.03 * t, { radial: 5, segs: 5, q: 1 }));
    // the couch's two channels: from the arm ports back under the arms and up the spine
    for (const s of [-1, 1]) {
      chitin.push(sweep(LINE_UP.map((p) => [s * p[0], p[1], p[2]]), (t) => (0.03 - 0.006 * t) * (1 + 0.16 * Math.sin(t * 50)), { radial: 6, segs: far ? 5 : 11, q: 1 }));
      bone.push(boneKnot([s * (PORT[0] - 0.004), PORT[1] - 0.008, PORT[2] + 0.02], 0.034, { q: qb * 0.8, seed: 50 + s }));
    }
    // the chute: chitin bands from the spine's shoulder down behind the calyx (above it the air is free for whoever lifts a flask); the calyx: a stalk and five petals round the flasks
    const chute = [on(0.6, 0.04), [0.52, 2.55, 1.05], [0.89, 2.1, 0.66], [RACK[0] + 0.05, 1.68, 0.33], [RACK[0] + 0.01, 1.5, 0.12]];
    if (far) chitin.push(sweep(chute, 0.042, { radial: 5, segs: 6, q: 1 }));
    else chitin.push(carapace(chute, (t) => 0.036 + 0.02 * t, { n: 9, q: 0.45, radial: 8, flare: 0.22 }));
    bone.push(sweep(pathArc([0, 0, 0], 0.062, 0, TAU, 14), 0.012, { closed: true, radial: 5, segs: 14, q: far ? 0.5 : 1, knot: 0.3 }).rotateX(0.85).translate(RACK[0] + 0.01, 1.5, 0.118), boneKnot(on(0.6, 0.05), 0.075, { q: qb * 0.7, seed: 61 }));
    const stalk = [[0.1, 0.03, 1.24], [0.55, 0.1, 0.92], [0.84, 0.42, 0.28], [RACK[0], RACK[1] - 0.04, RACK[2]]];
    bone.push(sweep(stalk, (t) => 0.06 - 0.022 * t + 0.03 * Math.exp(-(((t - 1) / 0.1) ** 2)), { radial: far ? 5 : 7, segs: far ? 6 : 11, knot: 0.3, q: 1 }));
    if (!far) chitin.push(tendonWrap(stalk, 0.55, 0.72, 0.05, { q: 0.45, turns: 2.4 }));
    for (let k = 0; k < 5; k++) {
      const a = k / 5 * TAU + 0.3, c = Math.cos(a), s = Math.sin(a), at = (r, y) => [RACK[0] + c * r, RACK[1] + y, RACK[2] + s * r];
      bone.push(ribBand([at(0.03, -0.05), at(0.135, 0.0), at(0.175, 0.13), at(0.15, 0.27), at(0.19, 0.36)], 0.055, { q: far ? 0.4 : 0.55, segs: 20, radial: 6, tip: 0.18, up: [c, 0.2, s] }));
    }
    // the brine port: a stem off the stalk's root, a cup of bone with a crust of salt in it, three claws round its lip
    const stem = [[0.5, 0.09, 0.95], [0.74, 0.22, 0.9], [0.9, 0.5, 0.86], [FEED[0], FEED[1] - 0.1, FEED[2]]];
    bone.push(sweep(stem, (t) => 0.036 - 0.01 * t + 0.02 * Math.exp(-(((t - 1) / 0.12) ** 2)), { radial: 5, segs: far ? 4 : 5, knot: 0.3, q: 1 }),
      latheX([[0.03, -0.12], [0.088, -0.07], [0.122, 0.0], [0.128, 0.035], [0.108, 0.03], [0.1, 0.0], [0, 0.022]], { seg: far ? 6 : 8 }).translate(...FEED));
    if (!far) for (let k = 0; k < 3; k++) {
      const a = k / 3 * TAU + 0.5, c = Math.cos(a), n = Math.sin(a), at = (d, y) => [FEED[0] + c * d, FEED[1] + y, FEED[2] + n * d];
      bone.push(ribBand([at(0.03, -0.12), at(0.12, -0.05), at(0.15, 0.04), at(0.125, 0.11)], 0.03, { q: 0.4, segs: 12, radial: 4, tip: 0.2, up: [c, 0.2, n] }));
    }
    // the back leans by its hinge: one material (its bone dark with age), so that it is one draw
    // a lyre of two ribs hooked in at the top, rungs between them, the pad on their front
    const lean = new THREE.Matrix4().makeRotationX(BACK0), back = [], qk = far ? 0.35 : 0.5;
    for (const s of [-1, 1]) back.push(ribBand([[s * 0.012, 0.06, 0.092], [s * 0.1, 0.075, 0.085], [s * 0.198, 0.2, 0.048], [s * 0.19, 0.4, 0.035], [s * 0.12, 0.53, 0.06], [s * 0.03, 0.55, 0.11]], 0.036, { q: qk, segs: 24, radial: 6, tip: 0.2, up: [0, 0, 1] }));
    for (let i = 0; i < 4; i++) back.push(ribBand([[-0.185, 0.14 + 0.1 * i, 0.035], [0, 0.125 + 0.1 * i, 0.075], [0.185, 0.14 + 0.1 * i, 0.035]], 0.024, { q: qk, segs: 24, radial: 5, head: 0, width: (t) => 0.55 + 0.45 * Math.sin(Math.PI * t), up: [0, 1, 0] }));
    back.push(sweep([[0, 0.05, 0.098], [0, 0.17, 0.088], [0, 0.35, 0.085], [0, 0.52, 0.07]], (t) => 0.034 - 0.014 * t, { radial: 5, segs: far ? 6 : 14, knot: 0.09, cap: true, q: 1 }));
    for (const g of back) g.applyMatrix4(lean);
    back.push(couch.backPad.scale(0.94, 0.84, 0.9).translate(0, 0.08, 0.034));
    if (far) {                                              // (far: laid into the body at its middle lean)
      const m = new THREE.Matrix4().makeRotationX(0.25).setPosition(...HINGE);
      chitin.push(...back.map((g) => g.applyMatrix4(m)));
      return { base: { bone, chitin } };
    }
    return { base: { bone, chitin }, back: { chitin: back } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.back = new THREE.Group(); v.back.position.set(HINGE[0], HINGE[1], HINGE[2]); near.add(v.back);
    D._static(dev, v, 'back', v.back);
    // the bone that moves: footrest, lap ribs, counterweight and lever (their six matrices are this device's own)
    v.B = []; for (let i = 0; i < 24; i++) v.B.push(new THREE.Matrix4());
    v.limbDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.001, uBones: v.B };
    v.limbs = D._mesh(S.g.orrLimbs, S.m.mv('bone', 'SKIN'), v.limbDv, near); v.limbs.frustumCulled = false;
    const fl = (n, mode, extra) => { const w = FLUIDS[n]; return Object.assign({ uLL: dev.u.uLL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 0.001, uSep: 0.001, uFlow: 0.001, uBub: 0.15, uI: 0, uMode: mode, uSeed: dev.seed % 7, uAlpha: 0.9 }, extra); };
    // the rings: one geometry three times, its shader parts the cells to the outside
    v.ringDv = fl('blood', 1, { uC0: rawCol(0.3, 0.012, 0.03), uAlpha: 0.86 });
    v.rings = D._inst(S.g.orrRing, S.m.fluid, v.ringDv, 3, v.grp);
    D._farGeo(v, v.rings, S.g.orrRingFar);
    // the bowl
    v.bowlDv = fl('blood', 0);
    v.bowl = D._mesh(S.g.orrBowl, S.m.fluid, v.bowlDv, v.grp);
    v.bowl.position.set(C[0], C[1] - 0.17, C[2]);
    D._farGeo(v, v.bowl, S.g.orrBowlFar);
    // the sealed flasks in the calyx, the newest one falling into its place
    v.vialDv = fl('haem', 0, { uLevel: 0.97, uBub: 0.001 });
    v.vials = D._inst(S.g.orrVial, S.m.fluid, v.vialDv, FL, near);
    // the spokes, the beads that ride the two outer rings, the three catches' lights: one draw, each its own brightness
    v.glowDv = { uColor: dev.u.uGlowC, uI: 1 };
    v.glows = D._inst(S.g.orrNeedle, S.m.glow, v.glowDv, GLOWS, near, true);
    // the two lines, port to elbow (closed all the way: nothing is ever seen to leave them), her blood running in them; then the
    // glass that carries it over her head to the bowl, and what is kept to the chute
    v.lineDv = fl('blood', 1, { uAlpha: 0.9, uBub: 0.6 });
    v.lines = D._flex(5, 10, 5, S.m.fluid, v.lineDv, v.att);
    v.b = new THREE.Vector3(); v.pa = D._toWorld(dev, PORTS[0].clone()); v.pb = D._toWorld(dev, PORTS[1].clone()); v.la = D._toWorld(dev, LOOPS[0].clone()); v.lb = D._toWorld(dev, LOOPS[1].clone()); v.hang = false;
    v.way = -1; v.ro = RISES.map((p) => D._toWorld(dev, p.clone()));
    v.turn = new Float64Array(6); v.lit = new Float32Array(FL); v.gone = new Float64Array(FL).fill(1.001); v.foot = new Float64Array([FOOT[1], FOOT[2], LAP_Y]);
    v.s = { sp: 0.001, bowl: 0.001, rc: 0.351, crook: 0.001, band: 0.001, drop: 1.001, fl: -1, clock: 0.001, spoke: 0.001, full: 1.001, ln: 0.001, run: 0.001, live: 0.001 };
    v.fy = FOOT[1] - 0.043; v.fz = FOOT[2] - 0.042;
    v.tint = null; v.tintC = new THREE.Color();
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, cw = st.cw ? 1 : 0, held = f.occ[0] ? 1 : 0;
    // (a dead deck or a stopped machine: every motor stands, every light sinks to a quarter; pwK and glowK alone never do)
    // (written out: a number handed to a call is a new heap number, every frame)
    let live = st.on !== false ? dev.pw * 5 : 0;
    live = live > 1 ? 1 : live > 0 ? live : 0;
    const run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;
    // 1. the machine, eased: heavy rings, a slow bowl
    s.sp += (c01(st.sp) * run - s.sp) * (1 - Math.exp(-dt * (cw ? 1.6 : 0.7)));
    s.bowl += (c01(st.bowl) - s.bowl) * (1 - Math.exp(-dt * 0.9));
    // (never past 0.5: there person.js takes her for lying, and a skirt no longer lies over her lap and knees)
    s.rc += (0.17 + 0.3 * c01(st.tilt) - s.rc) * (1 - Math.exp(-dt * 0.75));
    s.crook += (cw - s.crook) * (1 - Math.exp(-dt * 2.2));
    s.band += (held - s.band) * (1 - Math.exp(-dt * 2.5));
    v.back.rotation.x = s.rc - BACK0 + 0.12;            // (a hand's breadth behind her: her hair lies there, and a head thrown back in fright)
    // 2. the rings: each in its own plane, through its bearing; the counterweight off its mark, the outer one hangs crooked
    const w = s.sp < 0.01 ? 0 : (0.3 + 0.7 * s.sp) * Math.min(1, s.sp * 6 - 0.06);
    for (let i = 0; i < 3; i++) {
      const R = RINGS[i];
      v.turn[i] = (v.turn[i] + R[2] * w * dt) % TAU;
      K[0] = C[0]; K[1] = C[1]; K[2] = C[2]; K[3] = R[1] + CROOK[i] * s.crook; K[4] = v.turn[i]; K[5] = K[6] = 0; K[7] = K[8] = R[0];
      put(v.rings, i);
    }
    v.rings.instanceMatrix.needsUpdate = true;
    if (dev.cfg.ring !== v.tint) { v.tint = dev.cfg.ring; setHex(v.tintC, typeof v.tint === 'string' ? v.tint : '#2f7a52', '#2f7a52'); v.ringDv.uC2.copy(v.tintC); v.ringDv.uC1.setRGB(0.62, 0.44, 0.13).lerp(v.tintC, 0.4); }
    const sep = c01((s.sp - 0.2) / 0.6);
    v.ringDv.uSep = sep * sep * (3 - 2 * sep);
    // (off its mark the machine has let its blood go: the glass stands pale and empty)
    s.full += (1.001 - cw - s.full) * (1 - Math.exp(-dt * 1.3));
    const fu = s.full, dc = v.ringDv.uC0;
    dc.r = 0.16 + 0.14 * fu; dc.g = 0.2 - 0.188 * fu; dc.b = 0.17 - 0.14 * fu; v.ringDv.uAlpha = 0.3 + 0.56 * fu;
    // (the shader multiplies uFlow by its clock: a phase is added up here and handed over as phase / clock, so the cells never
    // jump when the rings change speed and lie still when they stand)
    const clk = Math.max(1, f.t % 3600);
    v.turn[3] += (0.02 * live + 0.5 * s.sp) * dt; v.turn[4] += (0.05 * live + 0.4 * s.sp) * dt;
    v.ringDv.uFlow = v.turn[3] / clk; v.ringDv.uBub = 0.15 * live * fu;
    v.ringDv.uI += glowStep(0.3 * lit * s.sp - v.ringDv.uI);
    v.bowlDv.uLevel = 0.02 + 0.93 * s.bowl; v.bowlDv.uFlow = v.turn[4] / clk; v.bowlDv.uBub = 0.15 * live; v.bowlDv.uSep = 0.25 * v.ringDv.uSep;
    v.bowlDv.uI += glowStep(0.16 * lit * s.bowl - v.bowlDv.uI);
    v.bowl.visible = s.bowl > 0.01;
    if (!f.full) return;
    // 3. the spokes carry the inner ring; the beads ride the outer two
    const cfgK = typeof dev.cfg.spoke === 'number' ? c01(dev.cfg.spoke) : 0.6, amp = 1.6 * cfgK * lit * (0.25 + 0.75 * s.sp);
    s.spoke += glowStep(amp - s.spoke);
    const col = v.glows.instanceColor.array;
    for (let i = 0; i < NEEDLES + BEADS; i++) {
      const rim = i >= NEEDLES, r = rim ? 1 + (i - NEEDLES >> 1) : 0, R = RINGS[r];
      K[0] = C[0]; K[1] = C[1]; K[2] = C[2]; K[3] = R[1] + CROOK[r] * s.crook;
      if (rim) { K[4] = v.turn[r] + (i & 1) * Math.PI + Math.PI / 2; K[5] = -0.13; K[6] = R[0] - 0.05; K[7] = 0.26; K[8] = 0.9; }
      else { K[4] = v.turn[0] + i / NEEDLES * TAU; K[5] = 0.15; K[6] = 0; K[7] = R[0] - 0.17; K[8] = 0.7; }
      put(v.glows, i);
      col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = s.spoke;
    }
    // 4. the catches' lights: the lock's clue, left to right, 0.8 s each and a dark pause (never a flicker)
    const clue = st.clue ? st.clue.catches : null, n = Array.isArray(clue) ? Math.min(FL, clue.length) : 0;
    s.clock = n ? (s.clock + dt) % (n * 0.8 + 1.8) : 0.001;
    const step = Math.floor(s.clock / 0.8), ph = s.clock - step * 0.8;
    for (let i = 0; i < FL; i++) {
      const want = step < n && clue[step] === i && ph > 0.08 && ph < 0.66 ? 1.7 * lit : 0.12 * lit;
      v.lit[i] += glowStep(want - v.lit[i]);
      const j = NEEDLES + BEADS + i;
      K[0] = RACK[0] - 0.09 + 0.09 * i; K[1] = RACK[1] - 0.015; K[2] = RACK[2] - 0.19; K[3] = Math.PI / 2; K[4] = K[5] = K[6] = 0; K[7] = 0.065; K[8] = 0.9;
      put(v.glows, j);
      col[j * 3] = col[j * 3 + 1] = col[j * 3 + 2] = v.lit[i];
    }
    v.glows.instanceMatrix.needsUpdate = true; v.glows.instanceColor.needsUpdate = true;
    // 5. the flasks, as many as stand there: a new one slides out of the chute's mouth and drops between the petals; one that is
    // taken is lifted up and out, away from her (several go one after the other), and nothing pops in or out
    const have = Math.max(0, Math.min(FL, Math.floor(typeof st.fl === 'number' ? st.fl : 0)));
    if (s.fl >= 0 && have > s.fl) s.drop = 0.001;
    if (have < s.fl) for (let i = have; i < s.fl; i++) v.gone[i] = 0.4 * (i + 1 - s.fl);
    s.fl = have; s.drop = Math.min(1.001, s.drop + dt / 0.8);
    for (let i = 0; i < FL; i++) {
      const a = i * TAU / 3 + 0.5;
      K[0] = RACK[0] - 0.01 + 0.07 * Math.cos(a); K[1] = RACK[1]; K[2] = RACK[2] + 0.07 * Math.sin(a); K[7] = 1;
      if (i >= have) {
        const g = v.gone[i] = Math.min(1.001, v.gone[i] + dt / 0.6), e = g > 0 ? g * g * (3 - 2 * g) : 0;
        K[0] += 0.28 * e * e; K[1] += 0.46 * e; K[7] = g < 0.7 ? 1 : g < 1 ? (1 - g) / 0.3 + 0.0001 : 0.0001;
      } else if (i === have - 1 && s.drop < 1) {
        const w = 1 - s.drop * s.drop;
        K[1] += 0.4 * w; K[2] += w > 0.6 ? 0.55 * (w - 0.6) : 0;
      }
      K[3] = 0.06 * (i - 1); K[4] = i * 2.1; K[5] = K[6] = 0; K[8] = K[7];
      put(v.vials, i);
    }
    v.vials.instanceMatrix.needsUpdate = true;
    v.vialDv.uI += glowStep(0.22 * lit - v.vialDv.uI);
    v.limbDv.uGlowI = dev.u.uGlowI;                     // (the seams of the moving bone glow as the body's do)
    const m = D._model(f.occ[0]);
    this._limbs(dev, v, m, f);
    // 9. the two lines
    s.live = live; this._lines(D, dev, v, f, m);
  },

  // the bone that moves (a part of its own: in one with the lights above, the engine boxes every number again)
  _limbs(dev, v, m, f) {
    const s = v.s, dt = f.dt, F = v.foot, B = v.B;
    // 6. the lap's ribs: shut over her lap, as high as it is, or standing open beside the couch
    if (m) this._lap(m, dev, F);
    for (let i = 0; i < 2; i++) {
      K[0] = i ? -BAND[0] : BAND[0]; K[1] = BAND[1]; K[2] = BAND[2] + (i ? -0.052 : 0.052);
      K[3] = (i ? 1.35 : -1.35) * (1 - s.band); K[4] = i ? -1 : 1; K[7] = (F[2] - BAND[1]) / BAND_H;
      turnZ(B[LAP + i]);
    }
    // 7. the counterweight slid down the spine and its lever fallen, or both at their marks
    K[0] = WEIGHT[0]; K[1] = WEIGHT[1] - 0.46 * s.crook; K[2] = WEIGHT[2] - 0.03 * s.crook; K[3] = 0.35 * s.crook; K[7] = 1; turnX(B[WGT]);
    K[0] = PIVOT[0]; K[1] = PIVOT[1]; K[2] = PIVOT[2]; K[3] = -DROP * s.crook; turnX(B[LEV]);
    // 8. the footrest under her soles, whoever she is, on its shank
    v.fy += (F[0] - 0.043 - v.fy) * (1 - Math.exp(-dt * 5)); v.fz += (F[1] - 0.042 - v.fz) * (1 - Math.exp(-dt * 5));
    K[0] = 0; K[1] = v.fy; K[2] = v.fz; K[3] = Math.PI / 2 - 0.6; K[7] = 1; turnX(B[FOOT_B]);
    const uy = v.fy - 0.06 - STEM[1], uz = v.fz - 0.045 - STEM[2];
    K[0] = STEM[0]; K[1] = STEM[1]; K[2] = STEM[2]; K[3] = Math.atan2(uy, -uz); K[7] = Math.sqrt(uy * uy + uz * uz); turnX(B[SHANK]);
  },

  // her soles (F0 y, F1 z) and the top of her lap (F2), read off her joints
  _lap(m, dev, F) {
    if (m.j.ankleL && m.j.ankleR) {
      const p = m.j.ankleL.matrixWorld.elements, q = m.j.ankleR.matrixWorld.elements;
      const y = (p[13] + q[13]) / 2 - dev.oy, z = ((p[12] + q[12]) / 2 - dev.ox) * dev.sin + ((p[14] + q[14]) / 2 - dev.oz) * dev.cos;
      if (Math.abs(y - FOOT[1]) < 0.3 && Math.abs(z - FOOT[2]) < 0.4) { F[0] = y; F[1] = z; }             // (else she is still being laid down)
    }
    if (m.j.kneeL && m.j.kneeR) {
      const y = (m.j.kneeL.matrixWorld.elements[13] + m.j.kneeR.matrixWorld.elements[13]) / 2 - dev.oy + 3 * m.s + 0.03;
      if (y > 0.74 && y < 1.02) F[2] = y;
    }
  },

  // The lines, port to the crook of each arm, as st.ln says (0 out of her, 1 in and still, 2 drawing, 3 running home): out of
  // her their tips sink to where they hang and the tubes go dark. Drawing, her blood runs up out of her right arm and what is
  // given back down into her left; running home it runs down both.
  _lines(D, dev, v, f, m) {
    const st = dev.st, s = v.s, dt = f.dt, L = v.lines, dv = v.lineDv, ln = typeof st.ln === 'number' ? st.ln : 2, inn = m && ln > 0 ? 1 : 0;
    s.ln += (inn - s.ln) * (1 - Math.exp(-dt * 2.2));
    s.run += ((ln === 2 ? s.live : ln === 3 ? 1 : 0) - s.run) * (1 - Math.exp(-dt * 2.5));
    v.turn[5] += 0.22 * s.run * dt;
    dv.uFlow = v.turn[5] / Math.max(1, f.t % 3600);
    const k = s.ln, a = dv.uC0, b = dv.uC1;
    a.r = 0.07 + 0.3 * k; a.g = 0.06 - 0.045 * k; a.b = 0.055 - 0.02 * k; b.r = 0.1 + 0.52 * k; b.g = 0.09 - 0.02 * k; b.b = 0.08 - 0.015 * k; dv.uBub = 0.05 + 0.75 * k * s.run;
    // (the glass over her head: out of her right arm up to the bowl and down into her left, or down into both; what is kept runs
    // on to the chute only while she is drawn, and that tube falls thin when the bowl goes home)
    const way = ln === 3 ? 1 : 0;
    if (way !== v.way) {
      const o = v.ro; v.way = way; v.hang = false;
      L.set(2, o[2], o[0], -0.4, 0.014); if (way) L.set(3, o[3], o[1], -0.4, 0.014); else L.set(3, o[1], o[3], -0.4, 0.014);
      if (way) L.set(4, o[4], o[5], -0.13, 0.005); else L.set(4, o[4], o[5], -0.13, 0.013);
    }
    if (!m && k < 0.004) {
      if (!v.hang) { L.set(0, v.pa, v.la, 0.12, 0.0095); L.set(1, v.pb, v.lb, 0.12, 0.0095); L.commit(); v.hang = true; }
      return;
    }
    v.hang = false;
    if (m) crook(m.j.elbowL, v.b); else v.b.copy(v.la);
    v.b.lerpVectors(v.la, v.b, s.ln); L.set(0, v.pa, v.b, 0.07, 0.0095);
    if (m) crook(m.j.elbowR, v.b); else v.b.copy(v.lb);
    v.b.lerpVectors(v.lb, v.b, s.ln); if (ln === 3) L.set(1, v.pb, v.b, 0.07, 0.0095); else L.set(1, v.b, v.pb, 0.07, 0.0095);
    L.commit();
  },

  // what her pose reads: the couch's lean; her eyes on the outer ring's bead; how full the bowl is
  hx(D, dev, v, s, out, f) {
    if (s && s.dead) return;
    const z = v.s, a = v.turn[2];
    out.rc = z.rc;
    const g = out.gz || (out.gz = [0, 0]);
    g[0] = z.sp > 0.02 ? 0.6 * Math.sin(a) : 0; g[1] = 0.35;
    out.drn = z.bowl;
  },
};
export default KIND;

// its voice: the hum of glass (two sines a little apart, rising with the rings) over a slow liquid swirl
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), a = c.createOscillator(), b = c.createOscillator(), ga = c.createGain(), n = c.createBiquadFilter(), sw = c.createOscillator(), gs = c.createGain();
    gain.gain.value = 0; a.type = 'sine'; b.type = 'sine'; a.frequency.value = 196; b.frequency.value = 198.4; ga.gain.value = 0.5;
    sw.type = 'triangle'; sw.frequency.value = 52; n.type = 'lowpass'; n.frequency.value = 130; gs.gain.value = 0.8;
    a.connect(ga); b.connect(ga); ga.connect(gain); sw.connect(n); n.connect(gs); gs.connect(gain); gain.connect(au.master);
    a.start(); b.start(); sw.start();
    dev.snd = { gain, a, b, sw, nodes: [a, b, sw, ga, n, gs, gain] };
  }
  const sp = v ? v.s.sp : 0, t = c.currentTime;
  dev.snd.gain.gain.setTargetAtTime(0.045 * k * sp, t, 0.3);
  dev.snd.a.frequency.setTargetAtTime(150 + 62 * sp, t, 0.5);
  dev.snd.b.frequency.setTargetAtTime(151.7 + 63 * sp, t, 0.5);
  dev.snd.sw.frequency.setTargetAtTime(44 + 10 * sp + 3 * Math.sin((f ? f.t : 0) * 0.9), t, 0.3);
}

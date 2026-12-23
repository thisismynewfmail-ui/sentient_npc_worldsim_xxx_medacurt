// kind_orrery.js - the Haem Orrery (plan WP-D4.1; docs/hollow-kinds/orrery.md): three crossing rings of dark glass turn
// over a reclined woman. One spine grows out of the floor behind the couch, climbs behind her head and bends forward over
// her like a neck; the hub hangs from its tip, a caged glass bowl. The rings run through bone bearings on an arm of the
// spine; the inner one is carried by the hub's lit spokes. On her right a calyx of bone holds the sealed flasks.
//
// WHAT EACH PART SHOWS: the rings' turning - st.sp (dark cells part from the clear at speed: uSep); the bowl - st.bowl; the
// couch's back - st.tilt; the bands - is somebody held; the two lines - her circuit; the flasks - st.fl; the outer ring hung
// crooked - st.cw; the lights at the three petal catches - the lock's clue (st.clue.catches), left to right.
import * as THREE from 'three';
import { c01, rawCol, setHex, sweep, pathArc, rootFlare, boneKnot, ribBand, longBone, vertebralArch, conduit, flask, seatGeo,
  ringTube, tendonWrap, carapace } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';

// ---- the plan, in metres from the anchor cell's floor middle: x to her right, y up, z to her back (she faces -z)
const SEAT = [0, 0.55, 0.15];                      // the couch (poses.SEATS.couch)
const HINGE = [0, 0.51, 0.38], BACK0 = 0.17;       // the back's pivot and its lean as built
const C = [0, 2.22, -0.1];                         // the hub: the three rings' common middle, clear of the tallest woman's head
// the rings: radius, tilt about z (their low sides lie out beyond her arms: no ring crosses her), speed. Each passes x = 0
// only level with the hub, behind her and in front of her: there the bearings hold them
const RINGS = [[0.7, 0.34, 0.5], [0.9, -0.82, -1.1], [1.1, 0.88, 1.8]];
const SPINE = [[0, -0.02, 1.26], [0, 0.42, 1.4], [0, 1.1, 1.49], [0, 1.9, 1.47], [0, 2.6, 1.2], [0, 3.1, 0.62], [0, 3.1, 0.12], [0, 2.76, -0.1]];
const RACK = [0.86, 0.98, 0.02], FL = 3;           // the calyx of the flasks (the Drone takes them from her right)
const BAND = [0.342, 0.628, -0.2];                  // the lap bands' roots, left and right of the couch
const PORT = [0.47, 0.56, 0.1];                   // where the two lines leave the couch's arms
const LINE_UP = [[0.46, 0.5, 0.12], [0.45, 0.36, 0.5], [0.26, 0.5, 1.1], [0.08, 1.0, 1.4]];

const FOOT = [0, 0.5, -0.6];                       // the footrest as it waits: a middling woman's soles

const SP = new THREE.CatmullRomCurve3(SPINE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const on = (t, dx = 0, dy = 0, dz = 0) => { const p = SP.getPointAt(t); return [p.x + dx, p.y + dy, p.z + dz]; };

// shapes made once for the kind (their shader channels must survive: never in parts())
function shapes(g) {
  if (g.orrRing) return;
  g.orrRing = ringTube(1, 0.04, { seg: 50, radial: 7 });
  g.orrRingFar = ringTube(1, 0.045, { q: 0.45, seg: 40, radial: 8 });
  const f = flask({ q: 0.5, h: 0.34, r: 0.15, claws: 0, tubes: 0, lean: 0, seed: 7 }), ff = flask({ q: 0.4, h: 0.34, r: 0.15, claws: 0, tubes: 0, lean: 0, seed: 7 });
  const s = flask({ q: 0.3, h: 0.26, r: 0.052, neck: 0.42, claws: 0, tubes: 0, lean: 0, seed: 5 });
  g.orrBowl = f.fluid; g.orrBowlFar = ff.fluid; g.orrVial = s.fluid;
  for (const p of [f, ff, s]) for (const k of ['glass', 'cap', 'claws']) p[k].dispose();
  g.orrNeedle = sweep([[0, 0, 0], [0.33, 0.02, 0], [0.7, 0.012, 0], [1, 0, 0]], (t) => 0.011 * (1 - 0.55 * t), { radial: 5, segs: 6, cap: true });
  // half a lap band: a curved rib from the couch's side to the middle over her lap, its root at the origin
  g.orrBand = ribBand([[0, 0, 0], [-0.005, 0.15, 0], [-0.08, 0.265, -0.005], [-0.21, 0.305, -0.01], [-0.32, 0.3, -0.01]], 0.045, { q: 0.8, segs: 26, radial: 8, tip: 0.6, up: [0, 0, 1] });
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
const CROOK = [0, 0.05, -0.14];                    // how far a shifted counterweight lets each ring hang from its plane, rad
// the lines' ends as vectors made once: their ports, where they hang when nobody is there
const PORTS = [-1, 1].map((s) => new THREE.Vector3(s * PORT[0], PORT[1], PORT[2] + 0.02));
const LOOPS = [-1, 1].map((s) => new THREE.Vector3(s * (PORT[0] + 0.02), PORT[1] - 0.12, PORT[2] - 0.2));
// the inner crook of the elbow e: 0.6 px up, 2.1 px in front of its joint
function crook(e, b) {
  const m = e.matrixWorld.elements;
  b.x = m[4] * 0.6 - m[8] * 2.1 + m[12]; b.y = m[5] * 0.6 - m[9] * 2.1 + m[13]; b.z = m[6] * 0.6 - m[10] * 2.1 + m[14];
}
const NEEDLES = 6, BEADS = 4, GLOWS = NEEDLES + BEADS + FL;

const KIND = {
  tier: 'standard', at: [0, 1.5, 0.2], far: true, batch: true,
  seats: [seat(SEAT[0], SEAT[1], SEAT[2])], pose: 'orrery',
  standin: { on: 'endure', off: 'doze', mix: [['watch', 0.2], ['sag', 0.15]] },
  crown: { at: [0, 2.72, 0.2], n: 1, slack: 1.05 },
  demo: { st: { sp: 0.9, bowl: 0.85, tilt: 1, cw: 0, fl: 2, clue: { catches: [1, 0, 2] } }, st2: { sp: 0, bowl: 0, tilt: 0.4, cw: 1, fl: 1, clue: { catches: [1, 0, 2] } }, occ: 1 },
  reads: ['sp', 'bowl', 'tilt', 'cw', 'fl'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.45, 5.7, 0.1, 0.5, 2.4], detail: [0.1, 1.5, 0.1, 2.2, 0.6, 0.12], cam: [5.2, 2.1, -0.12],
  beacons: [[C[0], C[1], C[2], 1.2, 'blood', (d) => c01(0.25 + 0.75 * d.st.sp) * (d.pw > 0.2 ? 1 : 0.25 + 3.75 * d.pw) * d.glowK]],
  pick: [[-0.55, 0, -0.8, 0.55, 1.2, 1.0], [0.6, 0, -0.25, 1.1, 1.5, 0.35], [-0.3, 0, 1.0, 0.3, 3.1, 1.7], [-0.4, 1.9, -0.5, 0.4, 3.1, 1.0]],
  // (the machine's own points only: any other job, and whatever guides her in or out, is watched - never a hand to her)
  service: { rebalance: ['lever', [-0.42, 1.3, 1.34]], unjam: ['lever', [-0.42, 1.3, 1.34]], restart: ['tap', [-0.62, 0.95, 1.0]],
    collect: ['lift', [0.94, 1.12, 0.02], 'haem_flask'], flask: ['lift', [0.94, 1.12, 0.02], 'haem_flask'] },
  sound: { r: 16, fn: 'orrery' },

  parts(q) {
    const far = q < 0.7, qb = far ? 0.4 : 0.6, bone = [], chitin = [];
    // the spine: vertebrae on a dark cord, thick at the root, thin at the hub it carries
    if (far) bone.push(sweep(SPINE, (t) => 0.125 - 0.07 * t, { radial: 5, segs: 12, knot: 0.35, q: 1 }));
    else {
      bone.push(vertebralArch(SPINE, { q: 0.36, pitch: 0.27, scale: (t) => 1.3 - 0.7 * t, vert: { r: 0.09, h: 0.12, proc: 0.13, trans: 0.09, artic: false }, back: [0, 0, 1] }));
      chitin.push(sweep(SPINE, (t) => 0.082 - 0.05 * t, { radial: 6, segs: 14 }));
    }
    bone.push(rootFlare([0, 0, 1.26], [0, 1, 0], 0.12, { q: far ? 0.4 : 0.6, seed: 11, spread: 2.5, h: 0.34 }));
    // the couch: its legs' roots run back into the spine's foot
    const couch = seatGeo('couch', { q: far ? 0.3 : 0.4, seed: 4, w: 0.46, arm: [0.648, 0.37], tall: 0.52 });
    bone.push(couch.frame.translate(0, 0, SEAT[2])); chitin.push(couch.pad.translate(0, -0.026, SEAT[2]));
    bone.push(longBone(on(0.09), [0, 0.45, 0.36], { q: qb, r: 0.05, knobs: 1, seed: 9 }));
    // the bearings' arm: one long bone forward from the spine over her head, a clamp on it where each ring passes
    const armA = [0, C[1] + 0.13, 1.4], armB = [0, C[1] + 0.15, 0.54];
    bone.push(longBone(armA, armB, { q: qb, r: 0.034, knobs: 1, seed: 3 }));
    for (let i = 0; i < 3; i++) {
      const z = C[2] + RINGS[i][0];
      bone.push(boneKnot([0, C[1] + 0.145, z], 0.05, { q: qb * 0.8, seed: 30 + i }));
      if (!far) for (const s of [-1, 1]) bone.push(ribBand([[s * 0.02, C[1] + 0.13, z], [s * 0.055, C[1] + 0.06, z + s * 0.012], [s * 0.04, C[1] - 0.045, z + s * 0.02], [0, C[1] - 0.062, z + s * 0.012]], 0.021, { q: 0.45, segs: 36, radial: 5, tip: 0.5, keel: 0, up: [0, 0, 1] }));
    }
    // the hub: the neck's knot, a cage of claws round the bowl
    const cage = flask({ q: far ? 0.3 : 0.45, h: 0.34, r: 0.15, claws: far ? 3 : 4, tubes: 0, lean: 0, seed: 7 });
    cage.glass.dispose(); cage.fluid.dispose();
    const HB = [C[0], C[1] - 0.17, C[2]];
    bone.push(cage.claws.translate(...HB)); chitin.push(cage.cap.translate(...HB));
    bone.push(sweep([[0, 2.78, -0.1], [0.012, 2.6, -0.1], [0, C[1] + 0.2, C[2]]], (t) => 0.032 - 0.012 * t, { radial: 6, segs: 6, q: qb, knot: 0.3 }));
    // the counterweight: a heavy double knuckle on the spine's back, bound with tendon, its lever to her left
    bone.push(boneKnot([0, 1.36, 1.64], 0.1, { q: qb, seed: 41, sx: 1.35 }), longBone([-0.05, 1.36, 1.6], [-0.42, 1.3, 1.34], { q: qb, r: 0.02, knobs: 1, seed: 12 }));
    // the couch's two channels: from the arm ports back under the arms and up the spine
    for (const s of [-1, 1]) {
      const hose = conduit(LINE_UP.map((p) => [s * p[0], p[1], p[2]]), 0.028, { q: far ? 0.25 : 0.32, collarEvery: far ? 9 : 0.5, flare: [1.2, 0.6], seed: 15 + s });
      chitin.push(hose.sheath); if (hose.collars) bone.push(hose.collars);
      bone.push(boneKnot([s * PORT[0], PORT[1] - 0.03, PORT[2] + 0.02], 0.036, { q: qb * 0.8, seed: 50 + s }));
    }
    // the chute: chitin bands from the spine's shoulder down to the calyx; the calyx: a stalk and five petals round the flasks
    const chute = [on(0.6, 0.04), [0.5, 2.45, 1.0], [0.84, 1.98, 0.5], [RACK[0] + 0.01, 1.5, 0.08], [RACK[0], 1.41, 0.03]];
    if (far) chitin.push(sweep(chute, 0.042, { radial: 5, segs: 6, q: 1 }));
    else chitin.push(carapace(chute, (t) => 0.036 + 0.02 * t, { n: 9, q: 0.45, radial: 8, flare: 0.22 }));
    bone.push(sweep(pathArc([RACK[0], 1.415, 0.032], 0.062, 0, TAU, 14), 0.012, { closed: true, radial: 5, segs: 14, q: far ? 0.5 : 1, knot: 0.3 }), boneKnot(on(0.6, 0.05), 0.075, { q: qb * 0.7, seed: 61 }));
    const stalk = [[0.1, 0.03, 1.24], [0.55, 0.1, 0.92], [0.84, 0.42, 0.28], [RACK[0], RACK[1] - 0.04, RACK[2]]];
    bone.push(sweep(stalk, (t) => 0.06 - 0.022 * t + 0.03 * Math.exp(-(((t - 1) / 0.1) ** 2)), { radial: far ? 5 : 7, segs: far ? 6 : 16, knot: 0.3, q: 1 }));
    if (!far) chitin.push(tendonWrap(stalk, 0.55, 0.72, 0.05, { q: 0.5, turns: 3 }));
    for (let k = 0; k < 5; k++) {
      const a = k / 5 * TAU + 0.3, c = Math.cos(a), s = Math.sin(a), at = (r, y) => [RACK[0] + c * r, RACK[1] + y, RACK[2] + s * r];
      bone.push(ribBand([at(0.03, -0.05), at(0.135, 0.0), at(0.175, 0.13), at(0.15, 0.27), at(0.19, 0.36)], 0.055, { q: far ? 0.4 : 0.55, segs: 20, radial: 6, tip: 0.18, up: [c, 0.2, s] }));
    }
    // the footrest's rails, out from under the couch; the rest itself rides them to where her soles are (frame)
    for (const s of [-1, 1]) bone.push(sweep([[s * 0.15, 0.44, 0.02], [s * 0.17, 0.4, -0.26], [s * 0.17, 0.34, -0.5], [s * 0.15, 0.4, -0.8]], (t) => 0.024 - 0.008 * t, { radial: 5, segs: far ? 5 : 9, knot: 0.25, cap: true, q: 1 }));
    // the back leans by its hinge: one material (its bone dark with age), so that it is one draw
    const back = [couch.back, couch.backPad];
    if (far) {                                              // (far: laid into the body at its middle lean)
      const m = new THREE.Matrix4().makeRotationX(0.25).setPosition(...HINGE);
      chitin.push(...back.map((g) => g.applyMatrix4(m)));
      return { base: { bone, chitin } };
    }
    const foot = [ribBand([[-0.24, -0.02, 0.02], [-0.1, -0.028, 0], [0.1, -0.028, 0], [0.24, -0.02, 0.02]], 0.075, { q: 0.6, segs: 20, radial: 7, tip: 1, head: 1, keel: 0.1, up: [0, 0, 1] })];
    for (const s of [-1, 1]) foot.push(ribBand([[s * 0.16, -0.03, 0.02], [s * 0.17, -0.09, 0.03], [s * 0.16, -0.14, 0.09]], 0.026, { q: 0.5, segs: 30, radial: 6, tip: 0.8 }));
    return { base: { bone, chitin }, back: { chitin: back }, foot: { bone: foot } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.back = new THREE.Group(); v.back.position.set(HINGE[0], HINGE[1], HINGE[2]); near.add(v.back);
    D._static(dev, v, 'back', v.back);
    v.foot = new THREE.Group(); v.foot.position.set(FOOT[0], FOOT[1], FOOT[2]); v.foot.rotation.x = Math.PI / 2 - 0.6; near.add(v.foot);
    D._static(dev, v, 'foot', v.foot);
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
    // the lap bands' halves
    v.bands = D._inst(S.g.orrBand, S.m.bone, dev.u, 2, near);
    // the two lines, port to elbow (closed all the way: nothing is ever seen to leave them)
    v.lines = D._flex(2, 10, 5, S.m.flesh, dev.u, v.att);
    v.b = new THREE.Vector3(); v.pa = D._toWorld(dev, PORTS[0].clone()); v.pb = D._toWorld(dev, PORTS[1].clone()); v.hang = false;
    v.turn = new Float64Array(5); v.lit = new Float32Array(FL);
    v.s = { sp: 0.001, bowl: 0.001, rc: 0.351, crook: 0.001, band: 0.001, drop: 1.001, fl: -1, clock: 0.001, spoke: 0.001 };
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
    s.rc += (0.17 + 0.44 * c01(st.tilt) - s.rc) * (1 - Math.exp(-dt * 0.75));
    s.crook += (cw - s.crook) * (1 - Math.exp(-dt * 2.2));
    s.band += (held - s.band) * (1 - Math.exp(-dt * 2.5));
    v.back.rotation.x = s.rc - BACK0 + 0.08;            // (two fingers' width behind her)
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
    // (the shader multiplies uFlow by its clock: a phase is added up here and handed over as phase / clock, so the cells never
    // jump when the rings change speed and lie still when they stand)
    const clk = Math.max(1, f.t % 3600);
    v.turn[3] += (0.02 * live + 0.5 * s.sp) * dt; v.turn[4] += (0.05 * live + 0.4 * s.sp) * dt;
    v.ringDv.uFlow = v.turn[3] / clk; v.ringDv.uBub = 0.15 * live;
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
    // 5. the flasks: a new one comes down the chute
    const have = Math.max(0, Math.min(FL, Math.floor(typeof st.fl === 'number' ? st.fl : 0)));
    if (s.fl >= 0 && have > s.fl) s.drop = 0.001;
    s.fl = have; s.drop = Math.min(1.001, s.drop + dt / 0.8);
    for (let i = 0; i < FL; i++) {
      const fall = i === have - 1 && s.drop < 1 ? 0.5 * (1 - s.drop * s.drop) : 0, a = i * TAU / 3 + 0.5;
      K[0] = RACK[0] - 0.01 + 0.07 * Math.cos(a); K[1] = RACK[1] + fall; K[2] = RACK[2] + 0.07 * Math.sin(a);
      K[3] = 0.06 * (i - 1); K[4] = i * 2.1; K[5] = K[6] = 0; K[7] = K[8] = i < have ? 1 : 0.0001;
      put(v.vials, i);
    }
    v.vials.instanceMatrix.needsUpdate = true;
    v.vialDv.uI += glowStep(0.22 * lit - v.vialDv.uI);
    // 6. the bands: shut over her lap, or standing open at the couch's sides
    for (let i = 0; i < 2; i++) {
      K[0] = i ? -BAND[0] : BAND[0]; K[1] = BAND[1]; K[2] = BAND[2] + (i ? 0.03 : -0.03);
      K[3] = (i ? 1.35 : -1.35) * (1 - s.band); K[4] = i ? Math.PI : 0; K[5] = K[6] = 0; K[7] = K[8] = 1;
      put(v.bands, i);
    }
    v.bands.instanceMatrix.needsUpdate = true;
    // 7. the two lines: port to the crook of each arm; nobody there: they hang in a loop from their ports (laid once)
    const m = D._model(f.occ[0]), L = v.lines;
    if (m) {
      crook(m.j.elbowL, v.b); L.set(0, v.pa, v.b, 0.07, 0.0075);
      crook(m.j.elbowR, v.b); L.set(1, v.pb, v.b, 0.07, 0.0075);
      L.commit(); v.hang = false;
    } else if (!v.hang) {
      for (let k = 0; k < 2; k++) L.set(k, k ? v.pb : v.pa, D._toWorld(dev, v.b.copy(LOOPS[k])), 0.12, 0.0075);
      L.commit(); v.hang = true;
    }
    // 8. the footrest under her soles, whoever she is
    let fy = FOOT[1], fz = FOOT[2];
    if (m && m.j.ankleL && m.j.ankleR) {
      const p = m.j.ankleL.matrixWorld.elements, q = m.j.ankleR.matrixWorld.elements;
      const y = (p[13] + q[13]) / 2 - dev.oy, z = ((p[12] + q[12]) / 2 - dev.ox) * dev.sin + ((p[14] + q[14]) / 2 - dev.oz) * dev.cos;
      if (Math.abs(y - FOOT[1]) < 0.3 && Math.abs(z - FOOT[2]) < 0.4) { fy = y; fz = z; }                 // (else she is still being laid down)
    }
    const kf = 1 - Math.exp(-dt * 5), pf = v.foot.position;
    pf.y += (fy - 0.043 - pf.y) * kf; pf.z += (fz - 0.042 - pf.z) * kf;
  },

  // a flask let go (the glint and the sound are fx.js's): the newest one falls into its petals
  onFx(D, dev, v, m) { if (m.kind === 'hollow_flask' && v.s.drop >= 1) v.s.drop = 0.001; },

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

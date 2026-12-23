// kind_spinneret.js - the Clot Spinneret (WP-D4.2; docs/hollow-kinds/spinneret.md): a spinning wheel grown out of one spine.
// The spine rises behind her right shoulder to the hub of a great leaning wheel over her head; its neck bends the other way
// into a comb of eight spindles and ends in a jointed gland that hangs over a trough. The spars are at her hands.
//
// WHAT EACH PART SHOWS: the wheel, its rod and rocker - the draw (st.sp), and they wind down when it stops; the two near
// spindles - (6 + 2 sp) rad/s, opposite senses; the bobbins on them - the bobbin being wound (st.bob); the six other teeth -
// the rack (st.rk); the thread - its tension (st.ten), its tangle (st.snarl); the gland - its drip (st.drip), sealed: dark
// (st.seal); the spars - lowered or not (st.rest); the two lines - blood in them while it draws; the mark on the
// comb's shoulder - the lock's clue (st.clue.seal). Looks: cfg.sheen the thread's colour, cfg.gland the gland's light.
import * as THREE from 'three';
import { c01, rawCol, hexCol, setHex, mergeX, withAttr, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone,
  vertebralArch, conduit, collarAt, carapace, plateX } from './biomech.js';
import { setWord } from './bmat.js';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { glyphWord } from './panel_math.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { GRIP } from './pose_spinneret.js';

// ---- the plan of the body (metres; x to her right, y up, z to her back; she faces -z). She takes |x| < 0.65, y < 2.05,
// z < 0.47 with the longest hair (devkit check_pose); the cell before her stays free for a wright and for a visitor
const HUB = [0.5, 2.9, 0.2], R = 0.92, TILT = 0.17, YAW = 0.12, SLOTS = 11;     // the wheel: its middle, its radius, how it leans
const SPINE = [[0.4, -0.02, 0.36], [0.55, 0.62, 0.44], [0.56, 1.35, 0.47], [0.44, 2.05, 0.45], [0.47, 2.6, 0.36], [HUB[0], HUB[1], HUB[2] + 0.1]];
const NECK = [[0.46, 1.98, 0.46], [0.2, 2.2, 0.48], [-0.2, 2.3, 0.44], [-0.56, 2.3, 0.28], [-0.72, 2.24, 0.16]];
const COMB = [[-0.66, 2.28, 0.2], [-0.82, 2.2, 0.1], [-1.0, 2.02, 0.03], [-1.11, 1.8, -0.01], [-1.15, 1.58, -0.05]];
const BEAK = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(0.12, 0, 0.1)).setPosition(-1.16, 1.5, -0.09), THORN = [-1.122, 1.132, -0.134];     // (the gland's frame, its point)
const TROUGH = [[-1.32, 0.93, -0.13], [-1.12, 0.905, -0.16], [-0.92, 0.915, -0.16], [-0.76, 0.96, -0.14]], TR = 0.085;
const LIP = [-0.78, 0.985, -0.14], GUIDE = [-0.8, 1.56, -0.06];                  // where the thread leaves the trough, and the hook it runs over
const PIVOT = [1.16, 0.4, 0.14], CRANK = 0.26, ROD = 2.53, ROCKER = 0.36;          // the rod from the wheel to its rocker
const TEETH = 8, SPIN_L = 0.31, PEGS = 6, MARK = [-0.93, 2.02, -0.1];
const LOCK = 'seal', TOGGLES = 3;
const SHEEN = '#f0b8a0';
// the moving pieces (SKIN: one draw): what each number turns
const B_WHEEL = 0, B_ROD = 1, B_ROCK = 2, B_SPIN = 3, B_SPAR = 5, B_PALP = 7, B_CUFF = 11, B_BOB = 13, B_ROLL = 21;     // (13..20: the bobbins on their teeth; 21: the one rolling over)

const V = (p) => new THREE.Vector3(p[0], p[1], p[2]);
const combAt = (() => { const c = new THREE.CatmullRomCurve3(COMB.map(V), false, 'centripetal'); return (t) => { const p = c.getPointAt(t); return [p.x, p.y, p.z]; }; })();
// a tooth's foot and direction: they fan out of the comb's back, the nearer ones more upright
const TOOTH = [];
for (let i = 0; i < TEETH; i++) {
  const t = 0.05 + 0.115 * i, p = combAt(t), a = 1.62 + 0.185 * i + (i % 3 === 1 ? 0.03 : 0), d = new THREE.Vector3(Math.cos(a), Math.sin(a), -0.24 - 0.05 * (i % 2)).normalize();
  TOOTH.push({ p: V(p), d });
}
const keyed = (g, k) => { withAttr(g, 'aK', k).attributes.aK.array.fill(k); return g; };

// the wheel, in its own plane (x, y; its axle z): eleven overlapping felloes like claws (a ratchet's edge, never a hoop),
// ten curved spokes - the eleventh is gone, one is splinted -, the hub
function wheelGeo(q) {
  const far = q < 0.7, out = [], at = (r, a, z = 0) => [Math.cos(a) * r, Math.sin(a) * r, z];
  for (let i = 0; i < SLOTS; i++) {
    const a = i / SLOTS * TAU, w = 1.3 * TAU / SLOTS, dr = 0.012 * Math.sin(i * 2.3), pts = [];
    for (let k = 0; k <= 5; k++) { const u = k / 5; pts.push(at(R * (0.905 + 0.075 * Math.pow(u, 1.6)) + dr, a + w * u, 0.018 * (u - 0.5) * (i % 2 ? 1 : 1.4))); }
    out.push(ribBand(pts, 0.05 + 0.006 * (i % 3), { q: far ? q : 0.5, k: 0.62, head: 1.12, tip: 0.42, keel: 0.35, twist: 0.1, segs: 14, radial: 8, up: [0, 0, 1] }));
    if (i === 6) continue;                                                       // (the lost spoke)
    const bend = 0.2 + 0.05 * Math.sin(i * 1.7), sp = [at(0.05, a + 0.1, -0.01), at(0.34, a + 0.1 + bend, 0.02), at(0.66, a + 0.08 + bend, 0.012), at(R * 0.92, a + 0.14, 0)];
    out.push(ribBand(sp, 0.03, { q: 0.45, k: 0.55, head: 1.5, tip: 0.75, segs: far ? 12 : 14, radial: 7, up: [0, 0, 1], keelSide: i % 2 ? 1 : -1 }));
    if (!far && i === 2) for (const t of [0.36, 0.66]) out.push(tendonWrap(sp, t, t + 0.12, 0.03, { q: 0.6, turns: 3 }));
    if (!far && i === 2) out.push(ribBand([at(0.24, a + 0.33, -0.03), at(0.5, a + 0.37, -0.035), at(0.74, a + 0.31, -0.02)], 0.018, { q: 0.5, k: 0.6, head: 0.3, tip: 0.2, segs: 14, radial: 6, up: [0, 0, 1] }));
  }
  out.push(latheX([[0, -0.15], [0.035, -0.145], [0.055, -0.1], [0.11, -0.06], [0.135, 0], [0.1, 0.05], [0.06, 0.09], [0.05, 0.14], [0, 0.15]], { q, seg: 12 }).rotateX(Math.PI / 2));
  // the crank's pin, before the wheel
  out.push(longBone([CRANK * 0.55, 0, -0.05], [CRANK, 0, -0.11], { q: far ? 0.4 : 0.6, r: 0.02, seed: 8 }));
  return mergeX(out.map((g) => keyed(g, B_WHEEL)));
}
// the moving bone, keyed by piece
function bones(q) {
  const far = q < 0.7, out = [wheelGeo(q)];
  // the rod: a long flat splint, keeled, that hooks round the crank's pin with one claw and round the rocker's with another;
  // the rocker: a horn on the bearing, forked where the rod's lower claw sits in it
  const claw = (y, d, k) => ribBand([[0, y - d * 0.09, 0], [0.05 * k, y - d * 0.015, -0.012], [0.03 * k, y + d * 0.06, -0.02], [-0.03 * k, y + d * 0.05, -0.012], [-0.055 * k, y - d * 0.02, 0]], 0.022, { q: far ? 0.45 : 0.6, k: 0.6, head: 1.3, tip: 0.15, segs: 18, radial: 6, up: [0, 0, 1] });
  out.push(keyed(ribBand([[0, 0.05, 0], [0.018, ROD * 0.3, 0.008], [-0.012, ROD * 0.7, -0.008], [0, ROD - 0.05, 0]], 0.036, { q: far ? 0.45 : 0.5, k: 0.5, head: 0.9, tip: 0.8, keel: 0.6, twist: 0.25, segs: 14, radial: 8, up: [0, 0, 1], width: (t) => 0.72 + 0.4 * Math.sin(Math.PI * t) }), B_ROD));
  out.push(keyed(claw(ROD, 1, 1), B_ROD), keyed(claw(0, -1, -1), B_ROD));
  out.push(keyed(ribBand([[0, -0.05, 0.03], [0.02, ROCKER * 0.45, 0.035], [0.035, ROCKER * 0.85, 0.03], [0.02, ROCKER + 0.09, 0.03]], 0.066, { q: far ? 0.45 : 0.6, k: 0.5, head: 1.15, tip: 0.18, keel: 0.5, segs: 14, radial: 8, up: [0, 0, 1] }), B_ROCK));
  out.push(keyed(ribBand([[0, ROCKER * 0.6, 0.02], [-0.045, ROCKER * 0.9, 0.0], [-0.03, ROCKER + 0.06, -0.03]], 0.034, { q: far ? 0.45 : 0.6, head: 1.1, tip: 0.18, segs: 14, radial: 6, up: [0, 0, 1] }), B_ROCK));
  for (let i = 0; i < 2; i++) {                                                  // the two live spindles: a needle, a whorl, two flyer hooks
    const L = SPIN_L, g = [latheX([[0, -0.02], [0.02, -0.01], [0.05, 0.03], [0.052, 0.045], [0.02, 0.065], [0.012, 0.1], [0.011, 0.24], [0.005, L], [0, L + 0.01]], { q, seg: 8 })];
    if (!far) for (const s of [0, Math.PI]) g.push(ribBand([[0.02, 0.06, 0], [0.09, 0.075, 0], [0.098, 0.16, 0], [0.086, 0.25, 0.012], [0.055, 0.285, 0.02]], 0.011, { q: 0.6, segs: 24, radial: 4, tip: 0.4, up: [0, 0, 1] }).rotateY(s + i));
    out.push(...g.map((x) => keyed(x, B_SPIN + i)));
  }
  for (const s of [-1, 1]) {                                                     // the spars: from their rails out to where her hands close on them, a claw turned down before each
    const a = [s * 0.4, GRIP.y + 0.05, 0.3], b = [s * GRIP.x, GRIP.y, GRIP.z + 0.03];
    const g = [ribBand([a, [s * 0.425, GRIP.y + 0.05, 0.08], b, [s * (GRIP.x + 0.012), GRIP.y - 0.045, GRIP.z - 0.075]], 0.04, { q: far ? 0.45 : 0.6, k: 0.6, head: 1.25, tip: 0.12, keel: 0.4, segs: 14, radial: 8, up: [0, 1, 0] })];
    out.push(...g.map((x) => keyed(x, B_SPAR + (s > 0 ? 1 : 0))));
  }
  if (!far) {
    for (let i = 0; i < 4; i++) out.push(keyed(ribBand([[0, 0, 0], [0.012, 0.05, 0.03], [0, 0.11, 0.028], [0, 0.145, -0.004]], 0.012, { q: 0.5, segs: 50, radial: 6, tip: 0.2 }).rotateY(i * TAU / 4 + 0.5), B_PALP + i));   // four hooked palps draw the strand off
    // an open band of bone for each wrist (unit radius round y; the manager's own cuff points say where)
    for (let s = 0; s < 2; s++) {
      const c = sweep(pathArc([0, 0, 0], 1.06, Math.PI * 0.62, Math.PI * 2.38, 14), 0.085, { q: 1, radial: 4, nseg: 9, cap: true, profile: (a) => [3.6 * Math.cos(a), Math.sin(a)], up: [0, 1, 0] });
      out.push(keyed(c, B_CUFF + s));
    }
  }
  return mergeX(out.concat(bobbins(q)));
}
// the silk: the bobbins (keyed by tooth, and the rolling one) go with the moving bone; two torn veils between the spokes
// are a membrane of their own (aW: they belly as the wheel turns)
function bobbins(q) {
  const far = q < 0.7, out = [], K = 1 / (0.065 * 0.065);
  // (a spool: two thin flanges, the winding straight-sided between them. It is drawn squeezed to its radius in metres, so
  // its normals are made for that)
  for (let i = 0; i <= (far ? TEETH - 1 : TEETH); i++) {
    const g = latheX(far ? [[1, 0], [1, 0.012], [0.78, 0.02], [0.78, 0.13], [1, 0.15]] : [[0.2, 0], [1.1, 0.002], [0.78, 0.02], [0.84, 0.075], [0.78, 0.13], [1.1, 0.148], [0.2, 0.15]], { seg: far ? 6 : 8, q: 1 }), n = g.attributes.normal.array;
    for (let k = 0; k < n.length; k += 3) { n[k] *= K; n[k + 2] *= K; }
    out.push(keyed(g, B_BOB + i));
  }
  return out;
}
function veils() {
  const at = (r, a, z = 0) => [Math.cos(a) * r, Math.sin(a) * r, z], step = TAU / SLOTS;
  return mergeX([[1, 0.2, 0.7], [4, 0.26, 0.6], [8, 0.38, 0.8]].map(([i, r0, r1]) => {
    const a = i * step + 0.26, b = a + step, m = (a + b) / 2;
    return webbing([at(r0, a), at((r0 + r1) / 2, a + 0.03), at(r1, a)], [at(r0 + 0.03, b), at((r0 + r1) / 2 + 0.05, b + 0.03), at(r1 - 0.06, b)], { nu: 6, nv: 5, sag: -0.1, sagDir: [Math.cos(m), Math.sin(m), 0], aK: i });
  }));
}
function shapes(g) {
  if (g.spinBone) return;
  g.spinBone = bones(1); g.spinBoneFar = bones(0.45);
  g.spinVeil = veils();
}

// scratch for the frame: written into, never made
const M1 = new THREE.Matrix4(), Q1 = new THREE.Quaternion(), P1 = new THREE.Vector3(), S1 = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
const POLE = new THREE.Vector3(1, -0.4, 0), PIV = V(PIVOT), JOINT = new THREE.Vector3(), PIN = new THREE.Vector3(), W1 = new THREE.Vector3();
const TILTED = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(-TILT, YAW, 0.0)).setPosition(HUB[0], HUB[1], HUB[2]);
const LIP_V = V(LIP), GUIDE_V = V(GUIDE), THORN_V = V(THORN), ELBOW = ['elbowL', 'elbowR'];
// a rigid piece whose +y runs from a to b (no stretch)
function along(D, M, a, b) {
  D._spanM(M, a, b, 1);
  const e = M.elements, l = 1 / (Math.sqrt(e[4] * e[4] + e[5] * e[5] + e[6] * e[6]) || 1);
  e[4] *= l; e[5] *= l; e[6] *= l; e[12] = a.x; e[13] = a.y; e[14] = a.z;
}

// what the server says, eased (the parts of a frame are functions of their own: V8 compiles each whole, and nothing is boxed)
function easing(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, run = st.on !== false && st.on !== 0 ? dev.pwK : 0, seal = st.seal ? 1 : 0, snarl = st.snarl ? 1 : 0;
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
}
// what turns: the wheel with its rod and rocker, the spindles with what is wound on them
function turning(D, dev, v, f) {
  const s = v.s, dt = f.dt, B = v.bones;
  // 2. the wheel, its rod and its rocker: one chain
  s.wheel += s.sp * 1.5 * dt; if (s.wheel > TAU) s.wheel -= TAU;
  const wa = s.wheel + 0.03 * s.shake * Math.sin(f.t * 40);
  let e1 = M1.identity().elements; e1[0] = e1[5] = Math.cos(wa); e1[1] = Math.sin(wa); e1[4] = -e1[1];
  B[B_WHEEL].copy(TILTED).multiply(M1);
  v.veil.matrix.copy(B[B_WHEEL]); v.veil.matrixWorldNeedsUpdate = true;
  v.veilDv.uPh = dev.ph; v.veilDv.uAmp = 0.012 + 0.02 * s.sp; v.veilDv.uInner += glowStep(0.3 * s.sp * dev.glowK - v.veilDv.uInner);
  PIN.set(CRANK, 0, -0.11).applyMatrix4(B[B_WHEEL]);
  D._ik(PIV, PIN, ROCKER, ROD, POLE, JOINT);
  along(D, B[B_ROCK], PIV, JOINT); along(D, B[B_ROD], JOINT, PIN);
  // 3. the two live spindles, against each other, and what is wound on them
  s.spin += (6 + 2 * s.sp) * s.live * dt; if (s.spin > TAU * 64) s.spin -= TAU * 64;
  for (let i = 0; i < 2; i++) {
    const sa = i ? -s.spin * 1.13 : s.spin;
    e1 = M1.identity().elements; e1[0] = e1[10] = Math.cos(sa); e1[8] = Math.sin(sa); e1[2] = -e1[8];
    B[B_SPIN + i].copy(v.foot[i]).multiply(M1);
    const r = 0.018 + 0.056 * s.bob * (i ? 0.72 : 1);
    const M = B[B_BOB + i], e = v.foot[i].elements;
    M.copy(B[B_SPIN + i]); S1.set(r, 0.95, r); M.scale(S1); M.elements[12] += e[4] * 0.075; M.elements[13] += e[5] * 0.075; M.elements[14] += e[6] * 0.075;
    v.bobAt[i].copy(TOOTH[i].p).addScaledVector(TOOTH[i].d, 0.15 + 0.045 * Math.sin(s.spin * 0.21 + i * 2)); v.bobAt[i].z -= r;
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
    const k = 0.07 * v.rk[i] * (0.94 + 0.06 * Math.sin(i * 5.1)), M = B[B_BOB + 2 + i];
    M.copy(v.foot[2 + i]); S1.set(k, 0.95 * v.rk[i] + 0.001, k); M.scale(S1);
    const e = v.foot[2 + i].elements; M.elements[12] += e[4] * 0.07; M.elements[13] += e[5] * 0.07; M.elements[14] += e[6] * 0.07;
  }
  if (s.roll > 0.02 && f.full) {
    const k = 1 - s.roll, to = 2 + (rk > 0 ? (rk > PEGS ? PEGS : rk) - 1 : 0), e = k * k * (3 - 2 * k), M = B[B_ROLL];
    P1.copy(TOOTH[0].p).addScaledVector(TOOTH[0].d, 0.075); W1.copy(TOOTH[to].p).addScaledVector(TOOTH[to].d, 0.07); P1.lerp(W1, e);
    const arc = 0.3 * Math.sin(Math.PI * e); P1.x -= 0.5 * arc; P1.y += arc; P1.z -= 0.35 * arc;
    Q1.setFromUnitVectors(UP, W1.copy(TOOTH[0].d).lerp(TOOTH[to].d, e).normalize()); S1.set(0.07, 0.95, 0.07); M.compose(P1, Q1, S1);
  } else B[B_ROLL].makeScale(0, 0, 0);
  // 5. the spars slide on their rails; the palps draw the strand off, one after another
  const drop = s.at = -GRIP.drop * s.rest + 0.004 * s.breath;
  B[B_SPAR].elements[13] = drop; B[B_SPAR + 1].elements[13] = drop;
  // 6. the lights (at most 0.2 a frame): the gland and the trough; dark when it is sealed
  const cg = dev.cfg.gland, gk = 0.4 + 1.2 * (cg >= 0 && cg <= 1 ? cg : 0.5);
  v.gdv.uI += glowStep((0.12 + 0.5 * s.sp + 0.08 * (0.5 + 0.5 * s.breath)) * gk * dev.glowK * (1 - 0.85 * s.seal) - v.gdv.uI);
}
// near only: the palps, the thread, the drip
function spinning(D, dev, v, f) {
  const s = v.s, dt = f.dt, B = v.bones;
  s.palp += (0.6 + 4.4 * s.sp) * s.live * dt; if (s.palp > TAU * 64) s.palp -= TAU * 64;
  for (let i = 0; i < 4; i++) {
    const a = (0.12 + 0.1 * Math.sin(s.palp + i * 1.57)) * (i % 2 ? 1 : -1), M = B[B_PALP + i], e = M.elements;
    e[0] = e[5] = Math.cos(a); e[1] = Math.sin(a); e[4] = -e[1]; M.elements[12] = v.palp[i].x; M.elements[13] = v.palp[i].y + 0.02 * Math.sin(s.palp + i * 1.57); M.elements[14] = v.palp[i].z;
  }
  const cg = dev.cfg.gland, gk = 0.4 + 1.2 * (cg >= 0 && cg <= 1 ? cg : 0.5);
  // 7. the thread: taut or sagging; its glint runs with the draw; a tangle sits on the hook in loops
  const cs = dev.cfg.sheen;
  if (typeof cs === 'string' && cs !== v.sheenHex) { v.sheenHex = cs; setHex(v.sheen, cs, SHEEN); }
  const T = v.thread, sag = 0.12 * (1 - s.ten) + 0.3 * s.snarl, a = v.a, b = v.b, c = v.c;
  v.up.set(0.45 * sag, 0.36 * sag, 0.12 * sag);                                 // (how far it hangs is in the vector: a number handed over is made anew)
  T.set(0, LIP_V, GUIDE_V, 1, 0.0042, v.up);
  v.up.set(0.7 * sag, 0.56 * sag, 0.2 * sag);
  T.set(1, GUIDE_V, v.bobAt[0], 1, 0.0036, v.up); T.set(2, GUIDE_V, v.bobAt[1], 0.8, 0.0036, v.up);
  for (let i = 0; i < 4; i++) {
    if (s.snarl < 0.05) { T.hide(4 + i); continue; }
    const h = i * 1.9, l = 0.05 * s.snarl;
    a.set(GUIDE[0] + l * Math.cos(h), GUIDE[1] - 0.03 + 0.7 * l * Math.sin(h * 1.7), GUIDE[2] - 0.02 + 0.6 * l * Math.sin(h));
    b.set(GUIDE[0] - l * Math.cos(h * 1.3), GUIDE[1] - 0.05 - 0.8 * l * Math.sin(h), GUIDE[2] - 0.02 - 0.6 * l * Math.sin(h * 2.1));
    c.set(l * Math.sin(h * 2.3), l * Math.cos(h * 1.1), l * Math.cos(h * 2.9));
    T.set(4 + i, a, b, 1, 0.004, c);
  }
  // the drip: a drop leaves the thorn, falls, is gone in the trough (the faster it draws, the oftener)
  const was = s.drop;
  if (s.drip > 0.02) s.drop += dt * (0.25 + 0.95 * s.drip);
  if (s.drop >= 1) s.drop -= 1;
  if (s.drop < was && s.drip > 0.02) v.drops++;
  const fall = s.drop > 0.72 ? (s.drop - 0.72) / 0.28 : 0, y = THORN_V.y - 0.012 - 0.17 * fall * fall, len = fall > 0 ? 0.012 + 0.03 * fall : 0.004 + 0.016 * s.drop;
  if (s.drip > 0.02) { a.set(THORN_V.x, y, THORN_V.z); b.set(THORN_V.x, y - len, THORN_V.z); T.set(3, a, b, 0, 0.0055); } else T.hide(3);
  T.commit();
  v.threadDv.uSpeed = 0.25 + 1.2 * s.sp;
  v.threadDv.uI += glowStep((0.34 + 0.42 * s.sp) * dev.glowK * (0.75 + 0.5 * gk * 0.5) - v.threadDv.uI);
}
// near only: the lock's clue
function marking(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  // 8. the lock's clue on the comb's shoulder: its three marks in the order that seals the gland, 0.8 s each, 1.6 s dark
  const clue = st.clue ? st.clue[LOCK] : null, n = Array.isArray(clue) ? Math.min(TOGGLES, clue.length) : 0;
  s.clock = n ? (s.clock + dt) % (n * 0.8 + 1.6) : 0.01;
  const i = Math.floor(s.clock / 0.8), lit = i < n && s.clock - i * 0.8 > 0.08 && s.clock - i * 0.8 < 0.68;
  if (i < n && v.clue.uI < 0.02) { const mark = v.marks[clue[i]] | 0; if (v.word[0] !== mark) { v.word[0] = mark; setWord(v.clue, v.word); } }
  v.clue.uI += glowStep((lit && v.word[0] === v.marks[clue[i]] ? 1.4 * dev.glowK : 0) - v.clue.uI);
}
// near only: what holds her
function holding(D, dev, v, f) {
  const s = v.s, B = v.bones, a = v.a, b = v.b;
  const drop = s.at;
  // 9. what holds her: an open band at each wrist, and the two lines from the inner elbows to the rails. Nobody there: the
  //    bands lie on the spars' knobs, the lines hang to them, empty
  const m = D._model(f.occ[0]);
  if (m) D._raise(m, 0.5);                                                    // (the silk's light on her face)
  for (let k = 0; k < 2; k++) {
    const sd = k ? 1 : -1, M = B[B_CUFF + k], e = M.elements;
    if (m) {
      // the forearm's own frame, brought into the device's; along it to the wrist, the band a little wider than the sleeve
      // (a joint's units are her skin's pixels: written out, so that nothing is made)
      const j = m.j[ELBOW[k]], y = 1.6 - m.B.lowerArm, w = (m.B.armW > m.B.armD ? m.B.armW : m.B.armD) / 2 + 0.45;
      M.multiplyMatrices(v.inv, j.matrixWorld);
      e[12] += e[4] * y; e[13] += e[5] * y; e[14] += e[6] * y;
      for (let i = 0; i < 11; i++) e[i] *= w;
      a.set(-sd * 0.4, 0.4, -m.B.armD * 0.5 - 0.25).applyMatrix4(j.matrixWorld);
    } else {
      P1.set(sd * (GRIP.x - 0.002), GRIP.y + drop + 0.02, GRIP.z + 0.13); S1.set(0.055, 0.055, 0.055); M.compose(P1, v.flat, S1);
      D._toWorld(dev, a.set(sd * 0.41, GRIP.y + drop + 0.03, 0.06));
    }
    D._toWorld(dev, b.set(sd * 0.41, GRIP.y + drop + 0.06, 0.27));
    v.blood.set(k, a, b, 0.07, 0.0065);
  }
  v.blood.commit();
  v.bloodDv.uSpeed = 0.1 + 0.8 * s.sp;
  v.bloodDv.uI += glowStep((m ? 0.28 + 0.4 * s.sp : 0.05) * (0.4 + 0.6 * dev.glowK) - v.bloodDv.uI);
}

const KIND = {
  tier: 'standard', at: [0, 1.6, 0.1], far: true, batch: true, ownGlow: true,
  seats: [seat(0, 0.06, 0)], pose: 'spinneret',
  standin: { on: 'endure', off: 'watch', mix: [['talk', 0.2], ['sag', 0.1]] },
  demo: { st: { sp: 0.6, bob: 0.4, drip: 0.6, ten: 0.75, seal: false, snarl: false, rk: 2, rest: false, clue: { seal: [1, 2, 0] } },
    st2: { sp: 1, bob: 0.9, drip: 1, ten: 0.35, seal: false, snarl: true, rk: 6, rest: true, clue: { seal: [1, 2, 0] } }, occ: 1 },
  reads: ['on', 'sp', 'bob', 'drip', 'ten', 'seal', 'snarl', 'rk', 'rest', 'clue'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.95, 5.6, 0.06, 0.4, 2.5], detail: [-0.78, 1.45, -0.1, 1.9, 0.5, 0.08], cam: [4.6, 1.9, -0.1],
  beacons: [[LIP[0] - 0.2, 1.05, -0.2, 0.55, 'silk', (d) => c01(d.st.sp) * 0.8 * d.glowK], [MARK[0], MARK[1], MARK[2], 0.35, 'glow']],
  pick: [[-1.42, 0.8, -0.3, -0.6, 2.6, 0.3], [-0.6, 0, -0.35, 0.65, 2.0, 0.5], [0.3, 1.9, -0.1, 1.45, 3.85, 0.4], [0.65, 0, -0.1, 1.45, 0.9, 0.5]],
  // a unit's hands: at the trough's lip, at the gland, at the rack, at the rocker - all on the machine, none within reach of her body
  service: { unjam: ['probe', [-1.02, 0.98, -0.24], 'wand'], collect: ['reach_up', [-1.2, 1.9, -0.12]], restart: ['lever', [1.16, 0.62, 0.02]],
    regrow: ['probe', [-1.02, 0.98, -0.24], 'wand'], repair: ['probe', [-1.02, 0.98, -0.24], 'wand'], service: ['probe', [-1.02, 0.98, -0.24], 'wand'] },   // (any other job: watched)
  sound: { r: 16, fn: 'spinneret' },

  parts(q) {
    const far = q < 0.7, qb = far ? q : 0.5, bone = [], chitin = [], sinew = far ? chitin : [], glow = [];
    // ---- the spine and its neck, the roots, the hub's knot
    if (far) {
      bone.push(sweep(SPINE, (t) => 0.1 - 0.03 * t, { radial: 5, segs: 6, knot: 0.3, q: 1 }), sweep(NECK, 0.062, { radial: 5, segs: 6, knot: 0.25, q: 1 }));
    } else {
      bone.push(vertebralArch(SPINE, { q: 0.5, pitch: 0.35, scale: (t) => 1.15 - 0.35 * t, vert: { r: 0.09, h: 0.25, proc: 0.15, trans: 0.09 }, back: [0.75, 0, 0.6] }));
      bone.push(vertebralArch(NECK, { q: 0.5, pitch: 0.5, scale: (t) => 0.86 - 0.2 * t, vert: { r: 0.085, h: 0.36, proc: 0.17, trans: 0.07 }, back: [0, 1, 0.2] }));
      chitin.push(sweep(SPINE, (t) => 0.056 - 0.018 * t, { radial: 6, segs: 6 }), sweep(NECK, 0.034, { radial: 5, segs: 6 }));          // the dark cord they ride on
    }
    bone.push(rootFlare([0.4, 0, 0.36], [0, 1, 0], 0.1, { q: far ? q : 0.72, seed: 14, spread: 2.2, h: 0.3, roots: 4 }), boneKnot([0.45, 2.02, 0.45], 0.12, { q: qb, seed: 9, sx: 1.2 }), boneKnot([HUB[0], HUB[1] - 0.02, HUB[2] + 0.13], 0.11, { q: qb, seed: 3 }));
    // ---- the board at her back: a flat slab, and over it seven pairs of pointed scutes raking out and up from its keel, each riding over
    //      the pair above, so that its edges are a saw's; five short ribs of the spine grip it
    chitin.push(ribBand([[0.02, 0.14, 0.415], [0.02, 0.9, 0.455], [0.02, 1.5, 0.488], [0.02, 1.84, 0.49]], 0.25, { q: far ? 0.45 : 0.7, k: 0.1, head: 1, tip: 0.9, keel: 0, twist: 0, segs: 5, radial: 6, up: [1, 0, 0] }));
    for (let i = 0; i < 7; i++) {
      if (far && i % 2) continue;
      const y = 1.66 - 0.235 * i, z = 0.468 - 0.011 * i, l = [1.16, 1.2, 1.06, 1, 0.92, 0.84, 0.74][i];
      for (const sd of [-1, 1]) {
        const k = l * (sd > 0 ? 1 : 0.95 + 0.04 * (i % 3)), up = i === 0 ? 1.12 : 1;
        chitin.push(ribBand([[0, y - 0.08, z - 0.03], [sd * 0.13 * k, y + 0.05 * up, z - 0.032], [sd * 0.27 * k, y + 0.2 * up, z - 0.012], [sd * 0.36 * k, y + 0.37 * up, z + 0.015]], 0.125 * (i === 0 ? 1.2 : 1), { q: far ? 0.45 : 0.72, k: 0.13, head: 1, keel: 0.7, keelSide: sd, twist: 0, segs: 12, radial: 8, up: [0, 1, 0],
          width: (t) => 0.75 + 0.3 * Math.sin(Math.PI * Math.min(0.5, t * 1.4)) - 0.98 * Math.pow(t, 2.2) }));
      }
    }
    [[0.5, 0.29, -1], [0.72, 0.33, 1], [1.0, 0.35, -1], [1.24, 0.36, 1], [1.5, 0.4, -1]].forEach(([y, x, s], i) => {
      if (far && i % 2) return;
      const from = [0.52 - 0.03 * i, y + 0.02, 0.47];
      const pts = s < 0 ? [from, [0.1, y + 0.07, 0.5], [-x + 0.06, y + 0.05, 0.485], [-x - 0.05, y, 0.41], [-x + 0.02, y - 0.04, 0.35]] : [from, [x + 0.12, y + 0.05, 0.44], [x + 0.04, y + 0.02, 0.38], [x - 0.05, y - 0.02, 0.35]];
      bone.push(ribBand(pts, 0.032, { q: far ? q : 0.6, segs: 16, tip: 0.35, up: [0, 1, 0] }));
    });
    // ---- a low tread under her feet, grown over the anchor's block; the rails the spars slide on
    const tread = plateX(1.06, 1.04, { q: far ? 0.3 : 0.5, th: 0.03, bevel: 0.09, seams: [0, 3], dome: 0.0 });
    if (tread.studs) tread.studs.dispose();
    chitin.push(tread.plate.rotateX(-Math.PI / 2).translate(0, 0.036, 0));
    for (const s of [-1, 1]) {
      const rail = [[s * 0.36, 0.62, 0.41], [s * 0.4, 0.78, 0.33], [s * 0.41, 1.02, 0.325], [s * 0.38, 1.18, 0.39]];
      bone.push(ribBand(rail, 0.03, { q: far ? q : 0.6, segs: 16, tip: 0.8, head: 1, up: [1, 0, 0] }));
    }
    // ---- the comb: a jawbone bent out of the neck, eight sockets, six pegs (the other two turn: build's)
    bone.push(ribBand([[-0.58, 2.3, 0.26], ...COMB], 0.074, { q: far ? q : 0.7, k: 0.6, head: 1.2, tip: 0.75, keel: 0.4, segs: 14, radial: 9, up: [0, 0, 1] }));
    chitin.push(carapace([[-0.58, 2.21, 0.27], [-0.76, 2.09, 0.17], [-0.91, 1.92, 0.11], [-1.01, 1.74, 0.06], [-1.11, 1.53, -0.02]], (t) => (0.072 + 0.022 * Math.sin(t * Math.PI)) * (1 - 0.6 * t * t * t), { q: far ? 0.45 : 0.6, n: far ? 3 : 5, radial: 10, keel: 0.2, flare: 0.22 }));
    TOOTH.forEach((T, i) => {
      if (i > 1) { const e = T.p.clone().addScaledVector(T.d, SPIN_L), m = T.p.clone().addScaledVector(T.d, 0.12); bone.push(sweep([T.p.toArray(), m.toArray(), e.toArray()], (t) => 0.018 * (1 - 0.75 * t) + 0.034 * Math.exp(-((t / 0.11) ** 2)), { radial: far ? 3 : 6, ts: far ? [0, 0.2, 1] : [0, 0.08, 0.18, 0.5, 1] })); }
    });
    // ---- the gland: the comb's last joints close round a dark core like a beak of five horn claws, unequal, their points
    //      meeting in the thorn the drip leaves by; its light shows only between them
    chitin.push(latheX([[0, 0.02], [0.1, 0.0], [0.125, -0.05], [0.118, -0.12], [0.085, -0.2], [0.045, -0.28], [0.012, -0.345], [0, -0.35]], { seg: 6, q: 1 }).applyMatrix4(BEAK));
    for (let k = 0; k < 5; k++) {
      const a = k / 5 * TAU + 0.35, l = [1, 0.86, 1.05, 0.72, 0.94][k], at = (r, y, d = 0) => [Math.cos(a + d) * r, y, Math.sin(a + d) * r];
      if (far && k % 2) continue;
      bone.push(ribBand([at(0.07, 0.05), at(0.15, -0.01, 0.1), at(0.165, -0.13 * l, 0.22), at(0.1, -0.26 * l, 0.3), at(0.02, -0.37 * l, 0.3)], 0.042, { q: far ? q : 0.6, segs: 24, k: 0.4, tip: 0.12, head: 1.2, keel: 0.4, up: [Math.cos(a), 0, Math.sin(a)] }).applyMatrix4(BEAK));
    }
    // (three short rungs of light between two claws, never a slit)
    if (!far) for (let k = 0; k < 5; k++) for (let n = 0; n < 3; n++) {
      const a = (k + 0.5) / 5 * TAU + 0.4 + 0.07 * n, r = [0.126, 0.116, 0.088][n] + 0.004, y = -0.065 - 0.062 * n - 0.01 * (k % 2), w = [0.31, 0.29, 0.25][n];
      glow.push(sweep([[Math.cos(a - w) * r, y - 0.012, Math.sin(a - w) * r], [Math.cos(a) * r * 1.03, y + 0.006, Math.sin(a) * r * 1.03], [Math.cos(a + w) * r, y - 0.012, Math.sin(a + w) * r]], (t) => 0.004 + 0.007 * Math.sin(Math.PI * t), { radial: 3, nseg: 3 }).applyMatrix4(BEAK));
    }
    // ---- the trough: a split long bone, the silk lying in it (the work's light), carried by the feed that fills it
    const U = []; for (let k = 0; k <= 5; k++) { const a = Math.PI * (0.45 + 1.1 * k / 5); U.push([Math.cos(a), Math.sin(a)]); }
    for (let k = 5; k >= 0; k--) { const a = Math.PI * (0.45 + 1.1 * k / 5); U.push([Math.cos(a) * 0.74 + 0.02, Math.sin(a) * 0.74]); }
    bone.push(sweep(TROUGH, (t) => TR * (0.72 + 0.32 * Math.sin(Math.PI * (0.12 + 0.76 * t))), { profile: U, segs: far ? 8 : 10, q, cap: true, up: [0, 1, 0] }));
    const pool = TROUGH.map((p) => [p[0], p[1] - 0.012, p[2]]);
    glow.push(sweep(pool, (t) => TR * 0.6 * Math.sin(Math.PI * (0.08 + 0.84 * t)), { profile: (a) => [0.12 * Math.cos(a), Math.sin(a)], radial: 6, segs: 12, q, up: [0, 1, 0], cap: true }));
    const feed = [[0.36, 0.1, 0.4], [0.0, 0.16, 0.47], [-0.5, 0.2, 0.42], [-0.98, 0.34, 0.2], [-1.16, 0.62, -0.04], [-1.08, 0.84, -0.15]];
    const f1 = conduit(feed, 0.055, { q: far ? 0.3 : 0.4, collarEvery: far ? 9 : 0.62, ribs: 6, flare: [0.8, 0.9], seed: 7, spines: 2 });
    chitin.push(f1.sheath); bone.push(f1.collars);
    // its foot on the floor, a strut to the trough's inner end; the hook that guides the thread
    bone.push(rootFlare([-0.86, 0, 0.26], [0, 1, 0], 0.055, { q: qb, seed: 12, spread: 2.4, h: 0.22, roots: 3 }), longBone([-0.86, 0.14, 0.26], [-0.86, 0.86, -0.06], { q: far ? q : 0.5, r: 0.032, seed: 7 }), boneKnot([-0.86, 0.86, -0.08], 0.055, { q: qb, seed: 15 }));
    const hook = [[-0.86, 0.88, -0.04], [-0.72, 1.12, 0.1], [-0.7, 1.4, 0.09], [-0.76, 1.565, -0.01], [-0.825, 1.55, -0.07]];
    bone.push(ribBand(hook, 0.026, { q: far ? q : 0.7, segs: 20, tip: 0.35, up: [1, 0, 0] }));
    // the two lines' housings: from each rail back into the machine - her left arm's to the trough, her right arm's round to the feed
    for (const [path, sd] of [[[[-0.4, 1.0, 0.34], [-0.56, 0.98, 0.3], [-0.72, 0.8, 0.16], [-0.86, 0.72, 0.02]], 4], [[[0.41, 1.0, 0.36], [0.6, 0.86, 0.36], [0.62, 0.5, 0.38], [0.42, 0.22, 0.4]], 9]]) {
      const c = conduit(path, 0.03, { q: far ? 0.3 : 0.4, collarEvery: 9, ribs: 11, flare: [0.5, 0.8], seed: sd, spines: 1 });
      chitin.push(c.sheath); if (!far) bone.push(c.collars); else c.collars.dispose();
    }
    // ---- what drives it: a low crouched thing on the floor at her right, all plates: a dark core, and over its ridge five pairs of
    //      pointed scutes raking down its flanks like the board's; tendon in its joints, the rocker's bearing on top
    const mass = [[0.6, 0.08, 0.38], [0.78, 0.2, 0.3], [0.98, 0.25, 0.21], [1.13, 0.25, 0.15], [1.2, 0.14, 0.11], [1.22, 0.02, 0.09]];
    chitin.push(sweep(mass, (t) => 0.07 + 0.075 * Math.sin(Math.PI * Math.min(1, 0.1 + t * 0.85)), { radial: far ? 5 : 7, segs: far ? 5 : 8 }));
    for (let i = 0; i < 5; i++) {
      if (far && i % 2) continue;
      const x = 0.7 + 0.125 * i, z = 0.335 - 0.054 * i, y = [0.27, 0.36, 0.41, 0.4, 0.33][i], w = [0.14, 0.185, 0.21, 0.2, 0.15][i];
      for (const sd of [-1, 1]) {
        const at = (o, dy, b) => [x + 0.39 * sd * o * w - 0.92 * b, y + dy, z + 0.92 * sd * o * w + 0.39 * b];
        chitin.push(ribBand([at(-0.1, 0.0, -0.03), at(0.5, -0.02, -0.01), at(1.02, -0.13, 0.02), at(1.28, -0.31, 0.075)], 0.105, { q: far ? 0.45 : 0.72, k: 0.16, head: 1, keel: 0.7, keelSide: 1, twist: 0, segs: 10, radial: 8, up: [0.92, 0.1, -0.39],
          width: (t) => 0.8 + 0.25 * Math.sin(Math.PI * Math.min(0.5, t * 1.4)) - 0.98 * Math.pow(t, 2.2) }));
      }
    }
    bone.push(boneKnot([PIVOT[0], PIVOT[1], PIVOT[2] + 0.03], 0.085, { q: qb, seed: 22 }), rootFlare([1.2, 0, 0.1], [0, 1, 0], 0.09, { q: qb, seed: 31, spread: 2.0, h: 0.14 }));
    for (const [x, y, z, l] of [[0.72, 0.29, 0.33, 0.13], [0.86, 0.37, 0.27, 0.17], [0.99, 0.41, 0.21, 0.13]]) bone.push(ribBand([[x + 0.03, y - 0.05, z], [x, y + l * 0.5, z + 0.01], [x - 0.07, y + l, z + 0.04]], 0.042, { q: far ? 0.45 : 0.5, k: 0.6, tip: 0.1, segs: 12, radial: 6, up: [0.39, 0, 0.92] }));   // (its ridge's thorns)
    for (const [a, b] of [[[0.6, 0.3, 0.42], [1.12, 0.42, 0.2]], [[0.62, 0.62, 0.45], [1.1, 0.47, 0.18]]]) sinew.push(sweep([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.05, (a[2] + b[2]) / 2], b], (t) => 0.016 + 0.018 * Math.sin(Math.PI * t), { q, radial: 6, segs: 14 }));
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
    v.bones = mats(24);
    v.boneDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: v.bones };
    const mb = D._mesh(S.g.spinBone, S.m.mv('bone', 'SKIN'), v.boneDv, v.grp);
    mb.frustumCulled = false; D._farGeo(v, mb, S.g.spinBoneFar);
    v.veilDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.62, 0.42, 0.36), uAlpha: 0.5, uVeinC: rawCol(0.8, 0.5, 0.42), uVein: 0.5, uInnerC: hexCol('#f2b48e'), uInner: 0.001, uSeed: dev.seed % 13, uPh: 0.001, uAmp: 0.001, uK: 1.5 });
    v.veil = D._mesh(S.g.spinVeil, S.m.mv('membF', 'BREATHE'), v.veilDv, near);
    v.veil.matrixAutoUpdate = false; v.veil.renderOrder = 9;
    // where the turning things stand, once: each spindle's frame, each tooth's
    v.foot = TOOTH.map((T) => new THREE.Matrix4().compose(T.p, new THREE.Quaternion().setFromUnitVectors(UP, T.d), new THREE.Vector3(1, 1, 1)));
    v.palp = [0, 1, 2, 3].map((i) => new THREE.Vector3(LIP[0] - 0.05 + 0.03 * Math.cos(i * TAU / 4), LIP[1] - 0.07, LIP[2] + 0.03 * Math.sin(i * TAU / 4)));
    // the thread and the drip (one draw): 0 trough -> hook, 1, 2 hook -> the two bobbins, 3 the drop, 4..7 the tangle's loops
    v.sheen = hexCol(SHEEN); v.sheenHex = SHEEN;
    v.threadDv = { uColor: v.sheen, uI: 0.001, uSpeed: 0.6, uSpacing: 1, uWidth: 0.16, uAmp: 0.45, uFront: -1e3, uFrontW: 0.4, uInner: 0 };
    v.thread = D._flex(8, 7, 3, S.m.vein, v.threadDv, near);
    v.bloodDv = { uColor: rawCol(0.62, 0.05, 0.07), uI: 0.001, uSpeed: 0.5, uSpacing: 0.5, uWidth: 0.2, uAmp: 0.45, uFront: -1e3, uFrontW: 0.4, uInner: 0 };
    v.blood = D._flex(2, 8, 4, S.m.vein, v.bloodDv, v.att);
    v.gdv.uColor = hexCol('#f2b48e');                                            // (the silk's own light: the gland, the trough)
    v.clue = { uColor: dev.u.uGlowC, uI: 0.001, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.clue, v.word);
    v.marks = []; for (let i = 0; i < TOGGLES; i++) v.marks.push(glyphWord('order:' + LOCK + ':' + i)[0]);
    if (new Set(v.marks).size < TOGGLES) v.marks = v.marks.map((x, i) => GLYPH_NUM0 + (i + 1) % 6);
    const face = D._mesh(S.g.quad, S.m.glyph, v.clue, near);
    face.position.set(MARK[0], MARK[1], MARK[2] - 0.012); face.rotation.set(0, Math.PI, 0); face.scale.setScalar(0.17);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.up = new THREE.Vector3(); v.q = new THREE.Quaternion();
    v.bobAt = [new THREE.Vector3(), new THREE.Vector3()];
    v.s = { sp: 0.01, wheel: 0.41, spin: 0.01, bob: 0.01, ten: 0.5, rest: 0.01, seal: 0.01, snarl: 0.01, drip: 0.01, drop: 0.01, roll: 0.01, palp: 0.01, clock: 0.01, shake: 0.01, at: 0.01, breath: 0.01, live: 0.01 };
    v.rk = [0.01, 0.01, 0.01, 0.01, 0.01, 0.01];
    v.inv = new THREE.Matrix4().makeRotationY(dev.yaw).setPosition(dev.ox, dev.oy, dev.oz).invert(); v.flat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2);
    v.drops = 0; v.heard = 0;
    for (let s = 0; s < 2; s++) v.bones[B_CUFF + s].makeScale(0, 0, 0);
  },

  frame(D, dev, v, f) {
    easing(D, dev, v, f); turning(D, dev, v, f); racking(D, dev, v, f);
    if (f.full) { spinning(D, dev, v, f); marking(D, dev, v, f); holding(D, dev, v, f); }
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

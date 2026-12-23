// kind_consoler.js - the Consoler: the hive measured that fear spoils its product, and grew somebody. A bench of bone two
// seats wide, rooted in the wall; at its left end a figure of warm cloudy resin has set over a spine, with nothing where a
// face would be. One long arm of its own bone comes out of the resin and holds a hand of over-long fingers over the back
// of hers, never on it. Seven glass reeds stand in its throat and hum. One seat, tier 'standard', in an alcove two cells high.
//
// WHAT EACH PART SHOWS: the reeds' light - st.hum (steadier and brighter when the voice is a kept one: st.vc); a violet
// flush in throat and head - somebody has spoken through it (st.ph moved on); the arm - st.hand (over hers, or lifted away);
// the head - is somebody beside it, and does she turn away; the breath and the creeping veins - its power; the stops on
// the three long reeds and the sign cut in the collar - the two locks' clues (st.clue); the cord and its cuff - her.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, FLAT, pathArc, pathCatenary, rootFlare, boneKnot, tendonWrap, webbing, ribBand,
  plates } from './biomech.js';
import { setWord } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, in metres: x to her right, y up from the anchor cell's floor, z toward the wall (she faces -z)
// The alcove (hive2/spots.py): free x -1.5..0.5, z -1.5..0.5, y 0..3; the anchor's stool (0.625 high) is inside the bench.
const SEAT = 0.64, SX = -0.1, SZ = -0.12;           // where she sits (dev_consoler.py body_at has the same numbers)
const EX = -1.0, EZ = 0.1;                         // the figure's own place on the bench
const SHOULDER = [-0.79, 1.47, 0.03];              // its near shoulder: the arm is solved from here
const L1 = 0.44, L2 = 0.45, PALM = 0.13;            // upper arm, forearm, palm
const PH = [0.115, 0.09, 0.07], TH = [0.08, 0.065];  // a finger's three lengths; the thumb's two
const NECK = [EX + 0.05, 1.62, -0.02];             // the head turns about this
const COLLAR = [EX + 0.03, 1.4, 0.03];             // the throat collar's middle
const HOME = [SX - 0.2, SEAT + 0.27, SZ - 0.3];    // where her left wrist rests (pose_consoler.js REST on a middling woman)
const CORD = [0.38, SEAT + 0.03, -0.02];           // the cord's root on the bench, at her right
const SPINE = [[EX, SEAT - 0.06, 0.2], [EX - 0.02, 0.9, 0.12], [EX, 1.18, 0.14], [EX + 0.02, 1.4, 0.09], [EX + 0.05, 1.64, 0]];
const REEDS = 7, STOPS = 3, GLOWS = REEDS + STOPS + 1;   // instances: the reeds, the stops, the seam under the bench
const LONG = [1, 3, 5];                            // the reeds that carry the stops, in the panel's order
const B_UP = 1, B_FORE = 2, B_PALM = 3, B_FING = 4, B_THUMB = 19, B_HEAD = 21, B_CUFF = 22, B_CORD = 23;
const CORD_L = 0.4, CORD_SAG = 0.12;               // the cord as it is made (its piece is stretched to where her wrist is)

const TILT = new THREE.Matrix4().makeTranslation(-COLLAR[0], -COLLAR[1], -COLLAR[2]).premultiply(new THREE.Matrix4().makeRotationX(-0.16)).premultiply(new THREE.Matrix4().makeTranslation(COLLAR[0], COLLAR[1], COLLAR[2]));
const PLATE_Y = 1.315, PLATE_Z = -0.165;              // the plate under the collar with its sign

const reedX = (i) => EX + 0.04 + (i - 3) * 0.031, reedZ = (i) => -0.135 + Math.abs(i - 3) * 0.014;
const reedL = (i) => 0.17 + (i % 2 ? 0.075 : 0) - Math.abs(i - 3) * 0.012, REED_Y = 1.405;

// ---- shapes a shader animates keep their channels (aT, aW, aK): made once for the kind, under our own names in D.S.g
const key = (g, k) => { const n = g.attributes.position.count; g.setAttribute('aK', new THREE.BufferAttribute(new Float32Array(n).fill(k), 1)); return g; };
// a small bone from a to b, thin in the shaft and swollen at both heads (about 40 triangles: there are a great many of them)
const ENDS = [0, 0.1, 0.5, 0.9, 1];
const bonelet = (a, b, r, o = {}) => sweep([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], b], (t) => r * (0.78 + 0.85 * Math.pow(Math.abs(2 * t - 1), 5)) * (t < 0.01 || t > 0.99 ? 0.62 : 1), { radial: o.radial || 5, ts: ENDS, cap: true });
// ... and one of the arm's, lying along y about its own middle, its true size (its matrix only turns and moves it)
const piece = (L, r, k, o) => key(bonelet([0, -L / 2, 0], [0, L / 2, 0], r, o), k);
// a spine in few triangles: bodies and discs along a path, a pair of blunt processes to each
function spine(path, n, r, taper, w) {
  const out = [sweep(path, (t) => r * (1 - taper * t) * (0.78 + 0.22 * Math.cos(t * n * TAU)), { radial: 6, nseg: n * 2, cap: true })];
  const c = new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
  for (let i = 0; i < n; i++) for (const sx of [-1, 1]) {
    const t = i / (n - 0.6), p = c.getPointAt(Math.min(1, t)), k = (1 - taper * t) * (1 + 0.15 * Math.sin(i * 2.1 + sx));
    out.push(sweep([[p.x + sx * r * 0.5 * k, p.y, p.z], [p.x + sx * w * k, p.y + 0.014, p.z + 0.012]], (u) => r * 0.42 * k * (1 - 0.6 * u), { radial: 3, nseg: 1, cap: true }));
  }
  return out;
}
// a rope of knobs (the bench's rim, the back's spine): r swells and thins along it
const knobs = (path, r, n, o) => sweep(path, (t) => r * (0.7 + 0.3 * Math.abs(Math.cos(t * n * Math.PI)) + 0.13 * Math.sin(t * 23)), Object.assign({ radial: 5, nseg: n * 2 }, o));
function torsoGeo(q, seg) {
  // candle wax that has run: a skirt over the bench, a waist, sloping shoulders, a long throat. Nothing is modelled on it.
  const g = latheX([[0.34, 0], [0.3, 0.035], [0.22, 0.11], [0.185, 0.26], [0.195, 0.44], [0.235, 0.62], [0.258, 0.73], [0.232, 0.8], [0.15, 0.855], [0.086, 0.91], [0.062, 0.98], [0.056, 1.06]],
    { q, seg, aW: (f) => Math.sin(Math.PI * Math.min(1, f * 1.15)) });
  g.scale(1.12, 1, 0.74);
  const p = g.attributes.position;                 // (it leans toward her, a little more the higher; one shoulder is lower)
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) + 0.05 * y * y); p.setY(i, y - 0.05 * p.getX(i) * c01(y * 1.4) + SEAT - 0.02); p.setZ(i, p.getZ(i) - 0.09 * c01(y - 0.55)); }
  g.computeVertexNormals();
  return g.translate(EX, 0, EZ);
}
function headGeo(q, seg) {
  // no skull and no face: a hood of resin drawn far out behind, its front one smooth slope
  const g = latheX([[0.05, -0.03], [0.07, 0.02], [0.102, 0.08], [0.118, 0.15], [0.114, 0.22], [0.09, 0.285], [0.048, 0.325], [0, 0.338]], { q, seg, aW: () => 0.4 });
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i), z = p.getZ(i), k = c01((y - 0.03) * 4.5);
    p.setX(i, p.getX(i) * (0.9 - 0.12 * k * c01(z * 9)));
    p.setZ(i, z > 0 ? z * (1 + 1.55 * k) : z * (1 - 0.18 * k) - 0.018 * k);
    p.setY(i, y - (z > 0 ? 0.5 * z * k : 0));
  }
  g.computeVertexNormals();
  return g;
}
function shapes(g) {
  if (g.conTorso) return;
  g.conTorso = torsoGeo(1, 22);
  g.conHead = headGeo(1, 18);
  g.conFar = mergeX([torsoGeo(0.5, 16), headGeo(0.5, 14).translate(NECK[0], NECK[1], NECK[2])]);
  g.conReed = sweep([[0, 0, 0], [0, 0.5, 0], [0, 1, 0]], (t) => 1 - 0.35 * t, { radial: 5, nseg: 1, cap: true });
  const b = [];
  // inside the resin (0: it does not move): the spine that was there first, and ribs that never closed
  for (const g of spine(SPINE, 10, 0.05, 0.4, 0.1)) b.push(key(g, 0));
  for (let i = 0; i < 4; i++) for (const s of [-1, 1]) {
    const y = 0.96 + i * 0.115, w = 0.125 + i * 0.016 + (s > 0 ? 0.01 : 0);
    b.push(key(ribBand([[EX, y + 0.03, 0.12], [EX + s * w, y + 0.02, 0.07], [EX + s * w * 0.92, y - 0.03, -0.045], [EX + s * w * 0.4, y - 0.055, -0.08]], 0.013, { q: 0.45, segs: 12, tip: 0.3 }), 0));
  }
  // the shoulder's knot, breaking out of the resin
  b.push(key(boneKnot(SHOULDER, 0.062, { q: 0.45, seed: 14 }), 0));
  // the near arm
  b.push(piece(L1, 0.031, B_UP, { radial: 7 }), key(tendonWrap([[0, -L1 / 2, 0], [0, L1 / 2, 0]], 0.12, 0.42, 0.027, { q: 0.4, turns: 2.4 }), B_UP));
  b.push(piece(L2, 0.023, B_FORE, { radial: 6 }), key(boneKnot([0, -L2 / 2, 0], 0.043, { q: 0.4, seed: 5 }), B_FORE));
  b.push(key(sweep([[0.026, -L2 / 2 + 0.03, 0.01], [0.036, 0, 0.016], [0.02, L2 / 2 - 0.02, 0.008]], 0.0095, { radial: 5, nseg: 5, cap: true }), B_FORE));
  // the palm: a plate of small bones, the wrist's knot
  for (let i = 0; i < 5; i++) b.push(key(bonelet([(i - 2) * 0.012, -PALM / 2, 0], [(i - 2) * 0.031, PALM / 2 - Math.abs(i - 2) * 0.008, 0.004], 0.0095), B_PALM));
  b.push(key(boneKnot([0, -PALM / 2, 0], 0.032, { q: 0.4, seed: 7 }), B_PALM));
  for (let f = 0; f < 5; f++) for (let j = 0; j < 3; j++) b.push(piece(PH[j] * (1 - 0.05 * Math.abs(f - 2)), 0.0112 - 0.0022 * j, B_FING + f * 3 + j));
  for (let j = 0; j < 2; j++) b.push(piece(TH[j], 0.0112 - 0.0022 * j, B_THUMB + j));
  // the column in its head; the cuff (made at radius 1); the cord
  for (let i = 0; i < 5; i++) { const t = i / 4, z = 0.02 + 0.22 * t, y = 0.33 - 0.16 * t * t; b.push(key(sweep([[0, y - 0.03, z], [0, y + 0.035, z + 0.025], [0, y + 0.045 - 0.02 * t, z + 0.075]], (u) => 0.017 * (1 - 0.8 * u) * (1 - 0.3 * t), { radial: 4, nseg: 3, cap: true }), B_HEAD)); }
  // bands of bone that hold the hood from behind, and stop short of the front: there was nothing there to frame
  for (let i = 0; i < 3; i++) for (const sx of [-1, 1]) {
    const z = 0.04 + i * 0.085, w = 0.108 - i * 0.012;
    b.push(key(sweep([[0, 0.315 - i * 0.05, z], [sx * w * 0.8, 0.27 - i * 0.045, z - 0.01], [sx * w, 0.17 - i * 0.03, z - 0.02], [sx * w * (0.8 - 0.1 * i), 0.07 - i * 0.01, z - 0.045 + 0.01 * sx]], (u) => 0.0105 * (1 - 0.55 * u), { radial: 4, nseg: 5, cap: true }), B_HEAD));
  }
  for (const g of spine([[0, -0.02, 0.01], [0, 0.13, 0.03], [0, 0.21, 0.13], [0, 0.16, 0.27]], 6, 0.032, 0.5, 0.06)) b.push(key(g, B_HEAD));
  b.push(key(sweep(pathArc([0, 0, 0], 1, 0, TAU, 14), 0.1, { closed: true, radial: 4, nseg: 14 }), B_CUFF), key(boneKnot([1.05, 0, 0], 0.24, { q: 0.4, seed: 3 }), B_CUFF));
  b.push(key(sweep(pathCatenary([0, 0, 0], [CORD_L, 0, 0], CORD_SAG, 10), 0.0075, { radial: 4, nseg: 10 }).scale(1 / CORD_L, 1 / CORD_SAG, 1), B_CORD));
  g.conBones = mergeX(b);
}

// ---- what a frame works with (made once for the module; a device's own eased values are in v.s)
const T = new THREE.Vector3(), W = new THREE.Vector3(), K = new THREE.Vector3(), E = new THREE.Vector3(), A = new THREE.Vector3(), P0 = new THREE.Vector3(), P1 = new THREE.Vector3();
const UPV = new THREE.Vector3(), DIR = new THREE.Vector3(), SID = new THREE.Vector3(), POLE = new THREE.Vector3(-0.1, -1, -0.45), SHO = new THREE.Vector3(SHOULDER[0], SHOULDER[1], SHOULDER[2]);
const VIOLET = rawCol(0.62, 0.34, 1.0), AMBER = '#ffbf70', COL = new THREE.Color(), MX = new THREE.Matrix4();
const AWAY = new Set(['struggle', 'resist', 'defiant']);
// a piece laid from a to b, turned so that its +z looks along UPV: it is never stretched
function lay(M, a, b) {
  const te = M.elements;
  DIR.subVectors(b, a); DIR.multiplyScalar(1 / (DIR.length() || 1));
  SID.crossVectors(DIR, UPV); SID.multiplyScalar(1 / (SID.length() || 1));
  te[0] = SID.x; te[1] = SID.y; te[2] = SID.z; te[4] = DIR.x; te[5] = DIR.y; te[6] = DIR.z;
  te[8] = SID.y * DIR.z - SID.z * DIR.y; te[9] = SID.z * DIR.x - SID.x * DIR.z; te[10] = SID.x * DIR.y - SID.y * DIR.x;
  te[12] = (a.x + b.x) * 0.5; te[13] = (a.y + b.y) * 0.5; te[14] = (a.z + b.z) * 0.5;
}

// ---- the parts of a frame (each small: what they pass on is left in fields and scratch vectors, so nothing is made)
function state(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  s.hum += (c01(st.hum) - s.hum) * (1 - Math.exp(-dt * 1.5));
  s.vc += ((st.vc ? 0.999 : 0.001) - s.vc) * (1 - Math.exp(-dt * 1.2));       // (fractions: whole numbers here are boxed each frame)
  if (st.ph !== v.ph) { v.ph = st.ph; s.said = 1; }
  s.said = Math.max(0, s.said - dt * 0.28); s.say += glowStep(s.said - s.say);
  s.tick = (s.tick + dt * 1.2 * TAU * (0.4 + 0.6 * s.hum)) % TAU;
}
function resin(dev, v, f) {
  const cf = dev.cfg, s = v.s, dt = f.dt, pw = dev.pwK, glow = dev.glowK;
  // 1. the resin: breath, blood, veins that creep while there is power to feed them
  const hex = typeof cf.inner === 'string' ? cf.inner : AMBER;
  if (v.hex !== hex) { v.hex = hex; setHex(v.amber, hex, AMBER); }
  const clouds = Number.isFinite(cf.clouds) ? cf.clouds : 0.5, veins = Number.isFinite(cf.veins) ? cf.veins : 0.6, bd = v.bodyDv, hd = v.headDv;
  s.creep += dt * 0.012 * pw * (0.5 + s.hum);
  bd.uPh = hd.uPh = dev.ph; bd.uAmp = 0.0022 + 0.006 * pw; hd.uAmp = 0.001;
  bd.uSeed = hd.uSeed = dev.seed % 13 + s.creep % 40;
  bd.uAlpha = (0.34 + 0.44 * clouds) * bd.aK; hd.uAlpha = (0.38 + 0.44 * clouds) * hd.aK;
  bd.uVein = hd.uVein = veins;
  const lit = (0.3 + 0.42 * s.hum) * glow;
  bd.uInner += glowStep(lit - bd.uInner); hd.uInner += glowStep(lit * (1 + 0.5 * s.vc) + 0.12 * s.say * glow - hd.uInner);
}
// one instance's colour a step nearer COL (the light rule holds for each of them)
function paint(v, i) {
  const a = v.reeds.instanceColor.array, k = i * 3;
  a[k] += glowStep(COL.r - a[k]); a[k + 1] += glowStep(COL.g - a[k + 1]); a[k + 2] += glowStep(COL.b - a[k + 2]);
}
function reeds(dev, v, f) {
  const st = dev.st, s = v.s, glow = dev.glowK;
  // 2. the reeds: each with its own place in the hum; steadier and brighter in a voice she knows
  v.glowDv.uI += glowStep(glow - v.glowDv.uI);
  for (let i = 0; i < REEDS; i++) {
    const wave = 0.5 + 0.5 * Math.sin(s.tick - i * 0.9);
    const k = 0.15 + (0.5 + 0.3 * s.vc) * s.hum * (0.45 + 0.4 * s.vc + (0.55 - 0.4 * s.vc) * wave) + 0.25 * s.say, t = 0.85 * Math.min(1, s.say * 2), am = v.amber;
    COL.r = (am.r + (VIOLET.r - am.r) * t) * k; COL.g = (am.g + (VIOLET.g - am.g) * t) * k; COL.b = (am.b + (VIOLET.b - am.b) * t) * k;
    paint(v, i);
  }
  const cl = st.clue, stops = cl && Array.isArray(cl.reeds) ? cl.reeds : null;
  for (let i = 0; i < STOPS; i++) {
    const y = stops ? c01(stops[i]) : -1;
    if (y !== v.m0[i]) {
      v.m0[i] = y; const r = LONG[i];
      if (y < 0) MX.makeScale(0, 0, 0); else MX.makeScale(0.0165, 0.013, 0.0165).setPosition(reedX(r), REED_Y + 0.015 + y * (reedL(r) - 0.04), reedZ(r));
      v.reeds.setMatrixAt(REEDS + i, MX); v.reeds.instanceMatrix.needsUpdate = true;
    }
    COL.copy(v.amber).multiplyScalar(0.8); paint(v, REEDS + i);
  }
  COL.copy(dev.u.uGlowC).multiplyScalar(0.5); paint(v, GLOWS - 1);
  v.reeds.instanceColor.needsUpdate = true;
}
function sign(dev, v) {
  const cl = dev.st.clue, glow = dev.glowK;
  // 3. the sign of the collar's order (the panel's three rings make the same composite)
  const sg = cl && Array.isArray(cl.collar) ? cl.collar : null, tok = sg ? (sg[0] | 0) * 36 + (sg[1] | 0) * 6 + (sg[2] | 0) : -1;
  if (tok >= 0 && tok !== v.word[0]) { v.word[0] = tok; setWord(v.sign, v.word); }
  v.sign.uI += glowStep((tok >= 0 ? 0.9 * glow : 0) - v.sign.uI);
}
// the head's turn, as a matrix written in place: Ry(turn) Rx(-bow) Rz(-tilt) about its pivot
function turnHead(v, s) {
  const g = v.head, te = g.matrix.elements, a = -s.bow, b = s.turn, c = -0.1 - 0.08 * s.near;
  const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c);
  te[0] = cb * cc + sb * sa * sc; te[1] = ca * sc; te[2] = -sb * cc + cb * sa * sc;
  te[4] = -cb * sc + sb * sa * cc; te[5] = ca * cc; te[6] = sb * sc + cb * sa * cc;
  te[8] = sb * ca; te[9] = -sa; te[10] = cb * ca;
  g.matrixWorldNeedsUpdate = true;
  v.bones[B_HEAD].copy(g.matrix);
}
// a wrist farther off than the arm is long: hand and wrist both drawn back along the line to the shoulder
function reach(w, k) {
  const dx = w.x - SHOULDER[0], dy = w.y - SHOULDER[1], dz = w.z - SHOULDER[2], d = Math.sqrt(dx * dx + dy * dy + dz * dz), o = d - (L1 + L2) * 0.985;
  if (o <= 0) return;
  const c = o / d;
  w.x -= dx * c; w.y -= dy * c; w.z -= dz * c; k.x -= dx * c; k.y -= dy * c; k.z -= dz * c;
}
function arm(D, dev, v, f, m) {
  const st = dev.st, s = v.s, dt = f.dt, pw = dev.pwK;
  // 4. her, or the place where she will be (a figure of the crowd sits as the middling woman does)
  const e = f.occ[0], held = !!(m || (dev.occ && dev.occ[0])), mode = e && e.last && e.last.hold ? e.last.hold.m : null, off = m !== null && AWAY.has(mode);
  s.near += ((held ? 1 : 0) - s.near) * (1 - Math.exp(-dt * 1.2));
  const want = st.hand ? 1 : 0;
  s.h += (want - s.h) * (1 - Math.exp(-dt * (want ? 0.9 : 2.6)));     // (it leaves her quickly, and comes back slowly)
  T.x = HOME[0]; T.y = HOME[1]; T.z = HOME[2];
  if (m) {
    const B = m.B;
    v.w.x = 0; v.w.y = 1.2 - B.lowerArm; v.w.z = -0.6; m.j.elbowL.localToWorld(v.w); D._toLocal(dev, v.w, A);
    T.lerp(A, s.h);
    s.half += ((Math.max(B.armW, B.armD) * 0.5 + 0.25) * m.s - s.half) * (1 - Math.exp(-dt * 6));
  } else if (!held) { T.x -= 0.16; T.y = SEAT + 0.02; }    // (nobody there: the hand waits on the bench, palm down)
  v.at.lerp(T, 1 - Math.exp(-dt * (4 + 14 * s.h)));
  // 5. the head: to her over some seconds; lower when she has turned from it
  const to = held ? -0.6 : 0.12 * Math.sin(f.t * 0.11 + dev.seed), dy = to - s.turn, st0 = 0.16 * dt;
  s.turn += dy > st0 ? st0 : dy < -st0 ? -st0 : dy;
  s.bow += ((off ? 0.3 : held ? 0.14 : 0.2) - s.bow) * (1 - Math.exp(-dt * 0.8));
  turnHead(v, s);
  if (m) D._raise(m, 0.2 + 0.25 * dev.glowK);             // (its light falls on her)
  // 6. the arm: shoulder, elbow, wrist, and five fingers and a thumb, held a finger's width over the back of her hand: it
  // follows her and never closes; lifted, it draws back to its own side and waits in the air
  const up = 1 - s.h, live = pw * Math.sin(f.t * 5.3 + dev.seed) * 0.004 * up, y0 = v.at.y + (held ? s.half : 0.0) + 0.045 + 0.17 * up * s.near + live, br = 0.004 * pw * Math.sin(dev.ph);
  K.x = v.at.x - 0.03 - 0.4 * up; K.y = y0 + 0.006 + 0.03 * up; K.z = v.at.z - 0.03;
  W.x = K.x - PALM * 0.55; W.y = y0 + 0.02 + 0.045 * up; W.z = K.z + PALM * 0.8;
  DIR.subVectors(W, K); W.copy(K).addScaledVector(DIR, PALM / DIR.length());
  reach(W, K);
  SHO.x = SHOULDER[0]; SHO.y = SHOULDER[1] + br; SHO.z = SHOULDER[2];
  D._ik(SHO, W, L1, L2, POLE, E);
  UPV.x = 0; UPV.y = 1; UPV.z = 0;
  lay(v.bones[B_UP], SHO, E); lay(v.bones[B_FORE], E, W); lay(v.bones[B_PALM], W, K);
  for (let i = 0; i < 5; i++) {
    const sp = (i - 2) * (0.17 + 0.07 * up), o = (i - 2) * 0.031, w = 0.05 * Math.sin(f.t * 0.7 + i * 1.3) * pw * (0.25 + up);
    const hx = 0.3 * Math.cos(sp) + 0.95 * Math.sin(sp), hz = -0.95 * Math.cos(sp) + 0.3 * Math.sin(sp);
    P0.x = K.x + 0.95 * o; P0.y = K.y; P0.z = K.z + 0.3 * o;
    const k = 1 - 0.05 * Math.abs(i - 2);
    let c = 0.02 - 0.2 * up + w;
    for (let j = 0; j < 3; j++) {
      const L = PH[j] * k, ch = Math.cos(c) * L;
      P1.x = P0.x + hx * ch; P1.y = P0.y - Math.sin(c) * L; P1.z = P0.z + hz * ch;
      lay(v.bones[B_FING + i * 3 + j], P0, P1);
      P0.copy(P1); c += (j ? 0.62 : 0.3) - 0.12 * up + w;
    }
  }
  P0.copy(W).lerp(K, 0.3); P0.z += 0.03; P1.x = P0.x + 0.07; P1.y = P0.y - 0.012; P1.z = P0.z + 0.02; lay(v.bones[B_THUMB], P0, P1);
  P0.copy(P1); P1.x = P0.x + 0.06; P1.y = P0.y - 0.024; P1.z = P0.z + 0.006; lay(v.bones[B_THUMB + 1], P0, P1);
}
function cuff(D, dev, v, m) {
  const s = v.s;
  // 7. the cuff, loose on her right wrist, and its slack cord; it lies on the bench when nobody wears it
  if (m) {
    const B = m.B, j = m.j.elbowR;
    s.cr = (Math.max(B.armW, B.armD) * 0.5 * 1.22 + 0.35) * m.s;
    v.w.x = 0; v.w.y = 1.9 - B.lowerArm; v.w.z = 0; j.localToWorld(v.w); D._toLocal(dev, v.w, v.cuff);
    v.w.x = 0; v.w.y = 2.9 - B.lowerArm; v.w.z = 0; j.localToWorld(v.w); D._toLocal(dev, v.w, v.arm); v.arm.sub(v.cuff);
    UPV.x = 0; UPV.y = 0; UPV.z = -1;
  } else if (dev.occ && dev.occ[0]) { s.cr = 0.13; v.cuff.x = SX + 0.23; v.cuff.y = SEAT + 0.25; v.cuff.z = SZ - 0.24; v.arm.x = 0.25; v.arm.y = 0.5; v.arm.z = 0.8; UPV.x = 0; UPV.y = 0; UPV.z = -1; }
  else { s.cr = 0.09; v.cuff.x = 0.2; v.cuff.y = SEAT + 0.012; v.cuff.z = -0.12; v.arm.x = 0.06; v.arm.y = 1; v.arm.z = 0.02; UPV.x = 0; UPV.y = 0; UPV.z = -1; }
  P0.copy(v.cuff).addScaledVector(v.arm, 0.5); P1.copy(v.cuff).addScaledVector(v.arm, -0.5);
  const M = v.bones[B_CUFF]; lay(M, P1, P0);
  const te = M.elements; for (let i = 0; i < 11; i++) te[i] *= s.cr;
  P0.x = v.cuff.x + s.cr * 0.95; P0.y = v.cuff.y - 0.02; P0.z = v.cuff.z;   // (the cuff's lug, on the bench's side)
  A.x = CORD[0]; A.y = CORD[1]; A.z = CORD[2];
  const tc = v.bones[B_CORD].elements, dx = A.x - P0.x, dq = A.z - P0.z, dl = Math.sqrt(dx * dx + dq * dq) || 1;
  tc[0] = dx; tc[1] = A.y - P0.y; tc[2] = dq; tc[5] = 0.1; tc[8] = -dq / dl; tc[10] = dx / dl;
  tc[12] = P0.x; tc[13] = P0.y; tc[14] = P0.z;
}

const KIND = {
  tier: 'standard', at: [-0.5, 1.05, 0], far: true, batch: true,
  seats: [seat(SX, SEAT, SZ, 0)], pose: 'consoler',
  standin: { on: 'endure', off: 'watch', mix: [['calm', 0.2], ['despair', 0.15], ['defiant', 0.1]] },
  demo: { st: { hum: 0.55, vc: 0, hand: 1, ph: 0, clue: { reeds: [0.3, 0.8, 0.55], collar: [2, 4, 1] } }, st2: { hum: 0.95, vc: 1, hand: 0, ph: 1, clue: { reeds: [0.3, 0.8, 0.55], collar: [2, 4, 1] } }, occ: 1 },
  reads: ['hum', 'vc', 'hand', 'ph'],
  budget: { draws: 7, drawsFar: 4, tris: 8000 },
  view: [1.1, 3.5, 0.1, -0.35, 2.6], detail: [-0.5, 1.25, -0.1, 1.7, -0.2, 0.12], cam: [3.8, 1.7, -0.14],
  beacons: [[EX, 1.25, 0, 0.8, '#ffb060', (d) => (0.35 + 0.5 * c01(d.st.hum)) * d.glowK]],
  pick: [[-1.45, 0, -0.5, 0.45, 0.64, 0.48], [-1.4, 0.6, -0.35, -0.66, 2.0, 0.48]],
  service: { clear: ['probe', [EX, 1.45, -0.2], 'wand'], attune: ['probe', [EX - 0.02, 1.36, -0.2], 'wand'], _: ['probe', [EX, 1.4, -0.2], 'wand'] },
  sound: { r: 10, fn: 'consoler' },

  // ---- the static body: the bench and its ribbed back, the lip of the alcove, the far arm, the collar
  parts(q) {
    const far = q < 0.7, n = far ? q : 0.6, bone = [], chitin = [], S0 = SEAT;
    // the seat: one slab of dark lacquer over the root's stump, lipped with bone; a step of ribs for her feet
    chitin.push(sweep([[-1.42, S0 - 0.05, 0.06], [-0.9, S0 - 0.062, 0.05], [-0.35, S0 - 0.045, 0.05], [0.42, S0 - 0.055, 0.06]], 0.345, { profile: FLAT(0.14), radial: far ? 6 : 10, nseg: far ? 3 : 8, up: [0, 0, 1], cap: true }));
    bone.push(knobs([[-1.41, S0 - 0.03, -0.28], [-0.9, S0 - 0.045, -0.3], [-0.3, S0 - 0.03, -0.29], [0.42, S0 - 0.045, -0.285]], 0.029, far ? 4 : 17, far ? { radial: 4 } : {}));
    bone.push(knobs([[-0.52, 0.02, -0.12], [-0.42, 0.1, -0.42], [-0.1, 0.14, -0.53], [0.22, 0.1, -0.42], [0.36, 0.02, -0.12]], 0.034, far ? 3 : 10, far ? { radial: 4 } : {}));
    // its legs: ribs out of the wall's foot, bent under the seat's edge, no two alike; those before her carry the step
    [-1.35, -1.08, -0.76, -0.42, 0.08, 0.36].forEach((x, i) => {
      if (far && i % 2) return;
      const k = [0, 0.05, -0.03, 0.02, -0.04, 0.03][i];
      bone.push(ribBand([[x + k, 0.0, 0.38], [x + k * 0.4, 0.16, 0.02], [x, 0.36, -0.2 + k], [x, S0 - 0.05, -0.26]], 0.05, { q: n, segs: 10, tip: 0.6 }));
    });
    // the skirt between them: hide drawn tight from rib to rib, so nothing of the stump shows
    chitin.push(webbing([[-1.4, S0 - 0.06, -0.2], [-0.5, S0 - 0.07, -0.215], [0.4, S0 - 0.06, -0.2]], [[-1.38, 0.02, 0.24], [-0.5, 0.02, 0.2], [0.38, 0.02, 0.24]], { q: n, nu: 10, nv: 3, sag: 0.05, sagDir: [0, 0, 1], ties: 5 }));
    // the stump she is over (the anchor's stool is in it): hide on two bent ribs, the step grown out of its foot
    const stump = (y, k) => [[-0.35 * k, y, 0.3], [-0.35 * k, y, -0.32 * k], [0, y, -0.345 * k], [0.35 * k, y, -0.32 * k], [0.35 * k, y, 0.3]];
    chitin.push(webbing(stump(S0 - 0.06, 1), stump(-0.02, 1.1), { q: n, nu: 14, nv: 2, sag: 0, ties: 7 }));
    if (!far) for (const x of [-0.3, 0.3]) bone.push(ribBand([[x * 1.12, 0.0, -0.36], [x * 1.1, 0.22, -0.345], [x, 0.44, -0.35], [x * 0.7, S0 - 0.05, -0.3]], 0.04, { q: n, segs: 9, tip: 0.6 }));
    // the back: ribs standing up the wall behind them both, bowed forward at the top, bound by one long spine
    const tops = [];
    [-1.38, -1.22, -0.74, -0.52, -0.3, -0.06, 0.16, 0.38].forEach((x, i) => {
      const h = 1.56 + 0.12 * Math.sin(i * 2.3), dx = 0.035 * Math.sin(i * 1.7), top = [x + dx, h, 0.36];
      tops.push(top);
      if (far && i % 2) return;
      bone.push(ribBand([[x, S0 - 0.04, 0.34], [x + dx * 0.4, 1.0, 0.42], [x + dx, h - 0.14, 0.42], top], 0.034, { q: n, segs: 9, tip: 0.55, keelSide: i % 2 ? 1 : -1 }));
    });
    chitin.push(webbing([[-1.42, S0 - 0.04, 0.42], [-0.5, S0 - 0.04, 0.43], [0.44, S0 - 0.04, 0.42]], [[-1.42, 1.5, 0.43], [-0.5, 1.6, 0.44], [0.44, 1.46, 0.43]], { q: n, nu: 12, nv: 3, sag: 0.02, sagDir: [0, 0, 1], ties: 5 }));
    bone.push(knobs(tops, 0.03, far ? 3 : 13, far ? { radial: 4 } : {}));
    // the hood: one arch of overlapping plates that leans out over them, rooted on both sides of the bench, higher over it
    const lip = [[-1.4, 0.03, 0.34], [-1.41, 0.85, 0.26], [-1.4, 1.55, 0.04], [-1.22, 2.02, -0.16], [-0.78, 2.2, -0.24], [-0.24, 2.1, -0.18], [0.24, 1.78, -0.06], [0.4, 1.3, 0.12], [0.41, 0.7, 0.28], [0.4, 0.03, 0.34]];
    chitin.push(plates(lip, { q: n, n: far ? 7 : 15, w: 0.2, len: far ? 0.8 : 0.5, overlap: 0.4, curl: 0.45, th: 0.018, up: [0, 0, -1] }));
    bone.push(sweep(lip.map((p) => [p[0] * 0.98 - 0.01, p[1] * 0.98, p[2] + 0.05]), far ? 0.024 : (t) => 0.024 + 0.008 * Math.cos(t * 60), { radial: far ? 3 : 4, nseg: far ? 8 : 28 }));
    // where the figure grew: the bench risen round its skirt in roots
    bone.push(rootFlare([EX, S0 - 0.03, EZ], [0, 1, 0], 0.25, { q: far ? q : 0.55, h: 0.06, spread: 1.25, roots: 6, seed: 6 }));
    // its far arm: bone, let down the wall side, the hand closed over the bench's edge
    const sh = [-1.23, 1.42, 0.05], el = [-1.4, 1.03, -0.1], wr = [-1.29, S0 + 0.08, -0.24];
    bone.push(bonelet(sh, el, 0.03, { radial: far ? 4 : 7 }), bonelet(el, wr, 0.024, { radial: far ? 4 : 6 }), boneKnot(el, 0.045, { q: 0.4, seed: 19 }));
    if (!far) bone.push(boneKnot(sh, 0.055, { q: 0.4, seed: 20 }));
    if (!far) for (let i = 0; i < 5; i++) { const x = wr[0] - 0.06 + i * 0.034; bone.push(sweep([[wr[0] + (i - 2) * 0.01, wr[1], wr[2]], [x, S0 + 0.02, -0.325], [x + 0.004, S0 - 0.05, -0.345], [x + 0.008, S0 - 0.13 + 0.012 * (i % 2), -0.32]], (t) => 0.0115 - 0.005 * t + 0.003 * Math.pow(Math.abs(Math.cos(t * TAU * 0.75)), 6), { radial: 3, nseg: 5, cap: true })); }
    // the throat collar, two rings that turn on each other, and the plate its sign is cut in
    for (let i = 0; i < (far ? 1 : 2); i++) bone.push(sweep(pathArc([COLLAR[0], COLLAR[1] - 0.012 + i * 0.03, COLLAR[2]], 0.135 - i * 0.02, 0, TAU, 16), 0.0125, { closed: true, radial: far ? 3 : 4, nseg: far ? 8 : 16, q: 1 }).applyMatrix4(TILT));
    if (!far) {
      chitin.push(latheX([[0, 0.012], [0.05, 0.009], [0.06, -0.004], [0.05, -0.014], [0, -0.016]], { seg: 10 }).rotateX(-Math.PI / 2).translate(COLLAR[0], PLATE_Y, PLATE_Z));
      bone.push(boneKnot(CORD, 0.036, { q: 0.4, seed: 22 }));                 // (the cord's root, at her right hand's side)
    }
    return { base: { bone, chitin } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the resin: a clouded membrane lit from within by its own amber blood
    const own = (u) => D._memb(v, Object.assign({ uLL: dev.u.uLL, uTint: rawCol(0.72, 0.4, 0.13), uAlpha: 0.6, uVeinC: rawCol(0.46, 0.13, 0.04), uVein: 0.6, uInnerC: v.amber, uInner: 0.01, uSeed: dev.seed % 13 + 0.01, uPh: 0.01, uAmp: 0.01, uK: 1.2 }, u), true);
    v.amber = rawCol(1, 0.75, 0.44);
    v.bodyDv = own({}); v.headDv = own({});
    const mat = S.m.mv('membF', 'BREATHE'), body = D._mesh(S.g.conTorso, mat, v.bodyDv, v.grp);
    body.renderOrder = 8;
    D._farGeo(v, body, S.g.conFar);
    v.head = new THREE.Group(); v.head.position.set(NECK[0], NECK[1], NECK[2]); v.head.updateMatrix(); v.head.matrixAutoUpdate = false; near.add(v.head);
    D._mesh(S.g.conHead, mat, v.headDv, v.head).renderOrder = 8;
    // every bone that moves, in one draw
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.boneDv = Object.assign({}, dev.u, { uBones: v.bones });
    const sk = D._mesh(S.g.conBones, S.m.mv('bone', 'SKIN'), v.boneDv, near);
    sk.frustumCulled = false;
    // the throat's reeds, the stops on them and the seam of light under the bench: one draw
    v.glowDv = { uColor: rawCol(1, 1, 1), uI: 0.01 };
    v.reeds = D._inst(S.g.conReed, S.m.glow, v.glowDv, GLOWS, v.grp, true);
    v.reeds.renderOrder = 10; v.reeds.instanceColor.array.fill(0.01);
    for (let i = 0; i < REEDS; i++) v.reeds.setMatrixAt(i, MX.makeScale(0.0085, reedL(i), 0.0085).setPosition(reedX(i), REED_Y, reedZ(i)));
    for (let i = 0; i < STOPS; i++) v.reeds.setMatrixAt(REEDS + i, MX.makeScale(0, 0, 0));
    v.reeds.setMatrixAt(GLOWS - 1, MX.makeRotationZ(-Math.PI / 2).scale(A.set(0.007, 1.7, 0.007)).setPosition(-1.36, SEAT - 0.115, -0.255));
    // the sign in the collar: one of the hive's composites, steady
    v.sign = { uColor: dev.u.uGlowC, uI: 0.01, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.sign, v.word);
    const face = D._mesh(S.g.quad, S.m.glyph, v.sign, near);
    face.position.set(COLLAR[0], PLATE_Y, PLATE_Z - 0.0145); face.rotation.set(0, Math.PI, 0); face.scale.setScalar(0.085); face.renderOrder = 11;
    v.w = new THREE.Vector3(); v.at = new THREE.Vector3(HOME[0], HOME[1], HOME[2]); v.cuff = new THREE.Vector3(0.2, SEAT + 0.01, -0.1); v.arm = new THREE.Vector3(0.001, 1, 0.001);
    v.s = { h: 0.99, turn: 0.01, bow: 0.01, near: 0.01, hum: 0.11, vc: 0.01, say: 0.001, said: 0.001, half: 0.09, cr: 0.09, creep: 0.01, tick: 0.01 };
    v.ph = dev.st.ph; v.hex = ''; v.m0 = [-1, -1, -1];
  },

  frame(D, dev, v, f) {
    pulseStep(dev, 0.2, f);                                 // (its breath: twelve a minute, whoever is beside it)
    state(dev, v, f);
    resin(dev, v, f);
    reeds(dev, v, f);
    v.boneDv.uGlowI += glowStep(dev.u.uGlowI - v.boneDv.uGlowI);
    if (!f.full) return;
    sign(dev, v);
    const m = D._model(f.occ[0]);
    arm(D, dev, v, f, m);
    cuff(D, dev, v, m);
  },

  // her pose's extras: how far its hand lies on hers
  hx(D, dev, v, s, out) { out.hd = dev.st.hand ? 1 : 0; },
};
export default KIND;

// ---- its voice: a soft reed chord round a held note, through one vowel (600 Hz); a kept voice sings lower or higher as she
// did (the device's own seed stands for whose it is) and leans on the note
export function sound(D, dev, au, k, f) {
  const c = au.ctx, st = dev.st;
  if (!dev.snd) {
    const gain = c.createGain(), form = c.createBiquadFilter(), a = c.createOscillator(), b = c.createOscillator(), lfo = c.createOscillator(), dep = c.createGain();
    gain.gain.value = 0; form.type = 'bandpass'; form.frequency.value = 600; form.Q.value = 2.2;
    a.type = 'triangle'; b.type = 'sawtooth'; a.frequency.value = 147; b.frequency.value = 147.7; lfo.frequency.value = 0.2; dep.gain.value = 1.4;
    lfo.connect(dep); dep.connect(a.frequency); a.connect(form); b.connect(form); form.connect(gain); gain.connect(au.master);
    a.start(); b.start(); lfo.start();
    dev.snd = { gain, a, b, nodes: [a, b, lfo, dep, form, gain], note: 0 };
  }
  const n = dev.snd, vol = Number.isFinite(dev.cfg.hum) ? dev.cfg.hum : 0.6, base = st.vc ? (dev.seed % 3 === 0 ? 131 : dev.seed % 3 === 1 ? 165 : 196) : 147;
  if (n.note !== base) { n.note = base; n.a.frequency.setTargetAtTime(base, c.currentTime, 0.8); n.b.frequency.setTargetAtTime(base * (st.vc ? 1.5 : 1.0048), c.currentTime, 0.8); }
  n.gain.gain.setTargetAtTime(0.05 * k * vol * c01(st.hum), c.currentTime, 0.4);
}

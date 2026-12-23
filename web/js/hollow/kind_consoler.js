// kind_consoler.js - the Consoler: the hive measured that fear spoils its product, and grew somebody. A low beetle of plates
// crouches along the wall; out of its back a figure of warm cloudy resin has set over a spine, with nothing where a face would
// be. That one spine runs on: up the wall, over the place beside it as a hood of ribs and hide, and down to the floor at her
// right. One long arm of bone holds a hand of over-long fingers over the back of hers, never on it. Seven glass reeds stand in
// its throat and hum. One seat, tier 'standard', in an alcove two cells wide and three high.
//
// WHAT EACH PART SHOWS: the reeds' light - st.hum (steadier and brighter when the voice is a kept one: st.vc); a violet
// flush in throat and head - somebody has spoken through it (st.ph moved on); the arm - st.hand (over hers, or lifted away);
// the head - is somebody beside it, and does she turn away; the breath, the ember and the creeping veins - it runs; stopped or
// without power: everything still, the arm sunk to the bench; jammed (st.jam): still, the hand stuck in the air, one reed
// left burning; the nerve that runs from its back along the long spine and into the floor - the calm it makes, on its way into
// the deck (st.calm: a light goes down it as fast as the hive's ledger counts, and none when nothing is made); an eighth reed,
// paler, grown at the side of the throat - a kept voice's (st.reed; lit while it sings, st.vc); the stops on the three long reeds and the sign cut in the collar - the two locks' clues (st.clue); the cord
// and its cuff - her.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, FLAT, pathArc, pathCatenary, rootFlare, boneKnot, tendonWrap, webbing, ribBand,
  carapace, spineColumn, seatGeo } from './biomech.js';
import { setWord } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, in metres: x to her right, y up from the anchor cell's floor, z toward the wall (she faces -z)
// The alcove (hive2/spots.py): free x -1.5..0.5, z -1.5..0.5, y 0..3; the anchor's block (0.625 high) is inside the plinth. Her
// seat stands so high that a long skirt (0.19 under the seat) and her soles (0.22..0.29 under it) are over the block.
const SEAT = 0.9, SX = -0.1, SZ = -0.12;           // where she sits (dev_consoler.py body_at has the same numbers)
const EX = -1.08, EZ = 0.1, EY = 0.86;              // the figure's own place, on the beetle's back
const DY = EY - 0.64;                              // (its own heights are written over a base of 0.64)
const SHOULDER = [-0.87, 1.47 + DY, 0.0];          // its near shoulder: the arm is solved from here
const L1 = 0.5, L2 = 0.5, PALM = 0.13;              // upper arm, forearm, palm: longer than anybody's
const PH = [0.115, 0.09, 0.07], TH = [0.08, 0.065];  // a finger's three lengths; the thumb's two
const NECK = [EX + 0.05, 1.62 + DY, -0.02];        // the head turns about this
const COLLAR = [EX + 0.03, 1.4 + DY, 0.03];        // the throat collar's middle
const HOME = [SX - 0.2, SEAT + 0.29, SZ - 0.3];    // where the back of her left hand is, for the figures of the crowd
const CORD = [0.458, SEAT + 0.185, -0.325];          // the cord's root: the hook at her right
const SPINE = [[EX, EY - 0.1, 0.2], [EX - 0.02, 0.9 + DY, 0.12], [EX, 1.18 + DY, 0.14], [EX + 0.02, 1.4 + DY, 0.09], [EX + 0.05, 1.64 + DY, 0]];
// the hive's side of the same spine: out of the floor at her right, over them both, and down into the figure's back
const LONG_SPINE = [[0.42, -0.04, 0.38], [0.45, 0.6, 0.39], [0.44, 1.5, 0.39], [0.4, 2.15, 0.38], [0.14, 2.6, 0.36], [-0.34, 2.74, 0.34], [-0.86, 2.6, 0.35], [-1.2, 2.24, 0.38], [-1.29, 1.7, 0.4], [-1.2, 1.2, 0.38], [EX, EY - 0.04, 0.28]];
const LS = new THREE.CatmullRomCurve3(LONG_SPINE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
// the nerve: out of the figure's nape, along the inner side of that spine over them both, and into the floor beside its root
const NERVE = [[EX + 0.03, 1.3 + DY, 0.2], [-1.17, 1.72, 0.29]];
for (const t of [0.8, 0.71, 0.62, 0.53, 0.44, 0.35, 0.26, 0.17, 0.09]) { const p = LS.getPointAt(t), dx = -0.42 - p.x, dy = 1.35 - p.y, l = Math.hypot(dx, dy); NERVE.push([p.x + 0.075 * dx / l, p.y + 0.075 * dy / l, p.z - 0.065]); }
NERVE.push([0.4, 0.14, 0.27], [0.4, -0.03, 0.22]);
const NERVE_L = new THREE.CatmullRomCurve3(NERVE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal').getLength();
// where the hood's ribs end, from her right over her to its far side: over her head by a hand at the least (a tall woman's: 2.28)
const TIPS = [[0.475, 1.05, 0.26], [0.485, 1.55, 0.2], [0.47, 2.08, 0.06], [0.3, 2.5, -0.16], [-0.16, 2.66, -0.36], [-0.68, 2.62, -0.42], [-1.14, 2.42, -0.24], [-1.4, 1.95, 0.02], [-1.46, 1.3, 0.16]];
const TC = new THREE.CatmullRomCurve3(TIPS.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
// the beetle: its plated body from the wall's end to the plinth she sits over, and how thick it is along itself
const BODY = [[-1.49, 0.38, 0.12], [-1.28, 0.44, 0.08], [-1.02, 0.44, 0.06], [-0.74, 0.35, 0.05], [-0.42, 0.28, 0.04]];
const BR = (t) => 0.27 + 0.145 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.16 + 0.86 * t)), 1.4) - 0.015 * t;
const BC = new THREE.CatmullRomCurve3(BODY.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const REEDS = 7, STOPS = 3, KEPT = REEDS + STOPS, GLOWS = KEPT + 2;   // instances: the reeds, the stops, the kept reed, the ember in the hood
const LONG = [1, 3, 5];                            // the reeds that carry the stops, in the panel's order
const B_UP = 1, B_FORE = 2, B_PALM = 3, B_FING = 4, B_THUMB = 19, B_HEAD = 21, B_CUFF = 22, B_CORD = 23;
const CORD_L = 0.4, CORD_SAG = 0.12;               // the cord as it is made (its piece is stretched to where her wrist is)

const TILT = new THREE.Matrix4().makeTranslation(-COLLAR[0], -COLLAR[1], -COLLAR[2]).premultiply(new THREE.Matrix4().makeRotationX(-0.16)).premultiply(new THREE.Matrix4().makeTranslation(COLLAR[0], COLLAR[1], COLLAR[2]));
const PLATE_Y = 1.315 + DY, PLATE_Z = -0.165;              // the plate under the collar with its sign

const reedX = (i) => EX + 0.04 + (i - 3) * 0.031, reedZ = (i) => -0.135 + Math.abs(i - 3) * 0.014;
const KX = EX + 0.145, KZ = -0.085, KL = 0.3;      // the kept reed: at the collar's rim on her side, clear of the seven and their stops
const reedL = (i) => 0.17 + (i % 2 ? 0.075 : 0) - Math.abs(i - 3) * 0.012, REED_Y = 1.405 + DY;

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
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) + 0.05 * y * y); p.setY(i, y - 0.05 * p.getX(i) * c01(y * 1.4) + EY - 0.02); p.setZ(i, p.getZ(i) - 0.09 * c01(y - 0.55)); }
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
// the cuff: a band of a sleeve's own section (a rounded square, 1 in both half widths), round y
function cuffPath() { const L = []; for (let i = 0; i < 20; i++) { const a = i / 20 * TAU, c = Math.cos(a), s = Math.sin(a), k = Math.pow(Math.pow(Math.abs(c), 6) + Math.pow(Math.abs(s), 6), -1 / 6); L.push([c * k, 0, s * k]); } return L; }
function shapes(g) {
  if (g.conTorso) return;
  g.conTorso = torsoGeo(1, 22);
  g.conHead = headGeo(1, 18);
  g.conFar = mergeX([torsoGeo(0.5, 16), headGeo(0.5, 14).translate(NECK[0], NECK[1], NECK[2])]);
  g.conReed = sweep([[0, 0, 0], [0, 0.5, 0], [0, 1, 0]], (t) => 1 - 0.35 * t, { radial: 5, nseg: 1, cap: true });
  // a cord of nerve with a knot in it every hand's breadth (aT in metres: the light that goes down it is a place on it)
  g.conNerve = sweep(NERVE, (t) => (t < 0.02 || t > 0.98 ? 0.012 : 0.017) + 0.013 * Math.pow(Math.abs(Math.cos(t * 9 * Math.PI)), 8), { radial: 4, nseg: 27, aT: 'metres' });
  const b = [];
  // inside the resin (0: it does not move): the spine that was there first, and ribs that never closed
  for (const g of spine(SPINE, 10, 0.05, 0.4, 0.1)) b.push(key(g, 0));
  for (let i = 0; i < 5; i++) for (const s of [-1, 1]) {
    const y = 0.9 + DY + i * 0.108, w = 0.118 + i * 0.017 + (s > 0 ? 0.01 : 0), L = [];
    for (let k = 0; k <= 6; k++) { const a = (0.04 + (0.8 - 0.07 * ((i + (s > 0 ? 1 : 0)) % 3)) * k / 6) * Math.PI; L.push([EX + 0.012 * i + s * w * Math.sin(a), y + 0.04 - 0.1 * k / 6 - 0.03 * Math.sin(a), 0.025 + 0.105 * Math.cos(a)]); }
    b.push(key(ribBand(L, 0.0165 - 0.001 * i, { q: 0.5, segs: 24, tip: 0.25, twist: 0.2 }), 0));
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
  b.push(key(sweep(cuffPath(), 0.085, { closed: true, radial: 4, nseg: 20 }), B_CUFF));
  b.push(key(sweep(pathCatenary([0, 0, 0], [CORD_L, 0, 0], CORD_SAG, 10), (t) => 0.0075 + 0.008 * Math.exp(-t * 22) + 0.004 * Math.exp((t - 1) * 30), { radial: 4, nseg: 10 }).scale(1 / CORD_L, 1 / CORD_SAG, 1), B_CORD));
  g.conBones = mergeX(b);
}

// ---- what a frame works with (made once for the module; a device's own eased values are in v.s)
const W = new THREE.Vector3(), K = new THREE.Vector3(), E = new THREE.Vector3(), A = new THREE.Vector3(), P0 = new THREE.Vector3(), P1 = new THREE.Vector3();
const AX = new THREE.Vector3(), NO = new THREE.Vector3(), SD = new THREE.Vector3(), PD = new THREE.Vector3(), QD = new THREE.Vector3();
const UPV = new THREE.Vector3(), DIR = new THREE.Vector3(), SID = new THREE.Vector3(), SHO = new THREE.Vector3(SHOULDER[0], SHOULDER[1], SHOULDER[2]);
const POLE = new THREE.Vector3(0.001, 0.001, 0.001);                            // where its elbow points (place): out before it while it reaches, down at its side else
// the hand's three places: over the back of hers (where that is, frame by frame), in the air between them, sunk on the plates
const HER = { ax: new THREE.Vector3(0.18, -0.62, -0.76), no: new THREE.Vector3(0.1, 0.76, -0.64) };
const AIR = { k: new THREE.Vector3(-0.65, SEAT + 0.55, -0.56), pd: new THREE.Vector3(0.6, 0.12, -0.79), no: new THREE.Vector3(-0.05, 0.99, 0.12) };
const BED = { k: new THREE.Vector3(-0.665, 0.725, -0.25), pd: new THREE.Vector3(0.05, -0.42, -0.9), no: new THREE.Vector3(0.1, 0.9, -0.42) };
const SLANT = 1.22, HOVER = 0.034;                  // its hand lies this much across hers, from the side it sits on (rad), and this far over it (m, the bones' middle)
const VIOLET = rawCol(0.4, 0.1, 1.0), AMBER = '#ffbf70', EMBER = rawCol(1.0, 0.43, 0.12), PALE = rawCol(0.62, 0.86, 1.0), COL = new THREE.Color(), MX = new THREE.Matrix4();
const AWAY = new Set(['struggle', 'resist', 'defiant']);
// a piece laid from a to b, turned so that its +z looks along UPV: it is never stretched
function lay(M, a, b) {
  const te = M.elements;
  DIR.subVectors(b, a); unit(DIR);
  SID.crossVectors(DIR, UPV); unit(SID);
  te[0] = SID.x; te[1] = SID.y; te[2] = SID.z; te[4] = DIR.x; te[5] = DIR.y; te[6] = DIR.z;
  te[8] = SID.y * DIR.z - SID.z * DIR.y; te[9] = SID.z * DIR.x - SID.x * DIR.z; te[10] = SID.x * DIR.y - SID.y * DIR.x;
  te[12] = (a.x + b.x) * 0.5; te[13] = (a.y + b.y) * 0.5; te[14] = (a.z + b.z) * 0.5;
}

// ---- the parts of a frame (each small: what they pass on is left in fields and scratch vectors, so nothing is made)
function state(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  // does it run at all: stopped, jammed or without power it is still (dev.pwK never falls below a quarter)
  s.jam += ((st.jam === true ? 0.999 : 0.001) - s.jam) * (1 - Math.exp(-dt * 6));
  s.live = st.on !== false && st.jam !== true ? c01(dev.pw * 5) : 0.001;
  s.run += (s.live * dev.pwK - s.run) * (1 - Math.exp(-dt * 1.6));
  s.hum += (c01(st.hum) * s.live - s.hum) * (1 - Math.exp(-dt * 1.5));
  s.vc += ((st.vc ? 0.999 : 0.001) - s.vc) * (1 - Math.exp(-dt * 1.2));       // (fractions: whole numbers here are boxed each frame)
  if (st.ph !== v.ph) { v.ph = st.ph; s.said = 1; }
  s.said = Math.max(0, s.said - dt * 0.28); s.say += glowStep(s.said - s.say);
  // the calm it makes goes down its nerve: one light after another, as fast as it is made; made none, the light fades where it is
  s.flow += (c01(st.calm) * s.live - s.flow) * (1 - Math.exp(-dt * 1.4));
  s.way = (s.way + dt * 0.24 * s.flow) % 1;
  const nv = v.nerveDv;
  nv.uFront = -0.5 + s.way * (NERVE_L + 1);
  nv.uI += glowStep((0.05 + 0.13 * s.live) * dev.glowK - nv.uI); nv.uInner += glowStep(0.95 * c01(s.flow * 6) * dev.glowK - nv.uInner);
  s.tick = (s.tick + dt * 1.2 * TAU * (0.4 + 0.6 * s.hum) * s.run) % TAU;
}
function resin(dev, v, f) {
  const cf = dev.cfg, s = v.s, dt = f.dt, glow = dev.glowK * (0.35 + 0.65 * s.live);
  // 1. the resin: breath, blood, veins that creep while there is power to feed them
  const hex = typeof cf.inner === 'string' ? cf.inner : AMBER;
  if (v.hex !== hex) { v.hex = hex; setHex(v.amber, hex, AMBER); }
  const clouds = Number.isFinite(cf.clouds) ? cf.clouds : 0.5, veins = Number.isFinite(cf.veins) ? cf.veins : 0.6, bd = v.bodyDv, hd = v.headDv;
  s.creep += dt * 0.012 * s.run * (0.5 + s.hum);
  bd.uPh = hd.uPh = dev.ph; bd.uAmp = 0.0022 + 0.006 * s.run; hd.uAmp = 0.001;
  bd.uSeed = hd.uSeed = dev.seed % 13 + s.creep % 40;
  bd.uAlpha = (0.34 + 0.44 * clouds) * bd.aK; hd.uAlpha = (0.38 + 0.44 * clouds) * hd.aK;
  bd.uVein = hd.uVein = veins;
  const lit = (0.3 + 0.42 * s.hum) * glow;
  bd.uInner += glowStep(lit - bd.uInner); hd.uInner += glowStep(lit * (1 + 0.5 * s.vc) + 0.12 * s.say * glow - hd.uInner);
}
// one instance's light a step nearer COL at the strength GAIN (in an array: a number handed on is boxed each frame): the strength is in the colours, for the light rule holds for what is
// seen, and two numbers stepping in one frame would step further together. (Their common uI stays 1; the framework's hand
// alone lowers it, on a broken machine.)
const GAIN = new Float64Array(1);
function paint(v, i) {
  const a = v.reeds.instanceColor.array, k = i * 3, I = GAIN[0];
  a[k] += glowStep(COL.r * I - a[k]); a[k + 1] += glowStep(COL.g * I - a[k + 1]); a[k + 2] += glowStep(COL.b * I - a[k + 2]);
}
function reeds(dev, v, f) {
  const st = dev.st, s = v.s, am = v.amber, t = Math.min(1, s.say * 2.2), top = 1.2 - 0.62 * t;
  // 2. the reeds: each with its own place in the hum; steadier and brighter in a voice she knows; violet, all of them, when
  // somebody speaks through it (deep, not bright: a bright one reads white). Jammed, one burns on where the note stuck
  GAIN[0] = dev.glowK * (0.12 + 0.88 * Math.max(s.live, s.jam));
  for (let i = 0; i < REEDS; i++) {
    const wave = 0.5 + 0.5 * Math.sin(s.tick - i * 0.9);
    let k = 0.12 * s.live + (0.5 + 0.3 * s.vc) * s.hum * (0.45 + 0.4 * s.vc + (0.55 - 0.4 * s.vc) * wave) + 0.4 * s.say;
    if (k > top) k = top;
    if (i === 5) k += 0.7 * s.jam;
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
    COL.r = 0.1; COL.g = 0.078; COL.b = 0.05; paint(v, REEDS + i);       // (beads of dark bone: they stand out against a lit reed)
  }
  // the ember where a face would be: it breathes with the body
  const e = (0.34 + 0.2 * s.hum + 0.1 * Math.sin(dev.ph)) * s.live;
  COL.r = EMBER.r * e; COL.g = EMBER.g * e; COL.b = EMBER.b * e; paint(v, GLOWS - 1);
  v.reeds.instanceColor.needsUpdate = true;
}
// the kept reed: it grows out of the rim when the hive draws one for her, and is gone at a pull; its light is not the machine's
// (its matrix is written where it lies: a number handed to a function each frame is boxed)
function kept(dev, v, f) {
  const s = v.s, am = v.amber, t = Math.min(1, s.say * 2.2), top = 1.2 - 0.62 * t, kr = dev.st.reed ? 0.999 : 0.001;
  s.reed += (kr - s.reed) * (1 - Math.exp(-f.dt * (kr > s.reed ? 1.1 : 9)));
  const M = v.reeds.instanceMatrix, a = M.array, o = KEPT * 16, w = 0.0115 * Math.min(1, s.reed * 5), h = KL * s.reed;
  if (Math.abs(a[o + 5] - h) > 1e-4) { a[o] = a[o + 10] = w; a[o + 5] = h; M.needsUpdate = true; }
  let k = 0.14 * s.live + 0.95 * s.vc * s.hum * (0.8 + 0.2 * Math.sin(s.tick)) + 0.4 * s.say; if (k > top) k = top;
  COL.r = (PALE.r + (VIOLET.r - PALE.r) * t) * k; COL.g = (PALE.g + (VIOLET.g - PALE.g) * t) * k; COL.b = (PALE.b + (VIOLET.b - PALE.b) * t) * k; paint(v, KEPT);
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
// numbers of the arm's frame, in a typed array (a number handed from one function to another is a new heap number): how far it
// is lifted, how far it is over her place, how far it has sunk, its way about, its hover, a finger's bend
const NR = new Float64Array(8), UP_ = 0, BY = 1, SUNK = 2, AIRY = 3, BEND = 4, NEED = 5, COS = Math.cos(SLANT), SIN = Math.sin(SLANT);
const ease = (i, x) => { NR[i] = x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x); };
const unit = (a) => { const l = Math.sqrt(a.x * a.x + a.y * a.y + a.z * a.z); if (l > 1e-9) { a.x /= l; a.y /= l; a.z /= l; } };
// v.w, a point of her forearm in the elbow's own frame (person.js: it hangs along -y, its upper face is -z), in the device's
function onArm(D, dev, v, j, out) { j.localToWorld(v.w); D._toLocal(dev, v.w, out); }
// her left forearm as she holds it now: its direction (AX), the upmost way out of it (NO, square to AX), and over the back of her
// hand, clear of the sleeve however the arm is rolled, the point the hand is held to (A). Everything of the hand is laid out in
// that plane, HOVER over it: level across her lap, sloping with her arm.
function hers(D, dev, v, m) {
  const B = m.B, j = m.j.elbowL;
  v.w.x = 0; v.w.y = 0; v.w.z = 0; onArm(D, dev, v, j, P0); v.w.x = 0; v.w.y = -B.lowerArm; v.w.z = 0; onArm(D, dev, v, j, P1); v.w.x = 0; v.w.y = 0; v.w.z = -1; onArm(D, dev, v, j, SD); v.w.x = 0; v.w.y = 1.5 - B.lowerArm; v.w.z = 0; onArm(D, dev, v, j, A);
  AX.subVectors(P1, P0); unit(AX); SD.sub(P0); unit(SD);
  NO.x = -AX.x * AX.y; NO.y = 1 - AX.y * AX.y; NO.z = -AX.z * AX.y;
  if (NO.y > 0.0225) unit(NO); else NO.copy(SD);
  const c = Math.abs(NO.x * SD.x + NO.y * SD.y + NO.z * SD.z), q = Math.sqrt(Math.max(0, 1 - c * c));
  const e = ((B.armD * 0.5 + 0.3) * c + (B.armW * 0.5 + 0.3) * q) * m.s; A.x += e * NO.x; A.y += e * NO.y; A.z += e * NO.z;
}
// what of her comes up under the hand: her right arm (it lies in her lap, where the long fingers end), when a noise makes her
// start. NR[NEED]: how much higher the hand must be, over AX, NO, A, to pass a thumb's width over it
function under(D, dev, v, m) {
  const B = m.B, j = m.j.elbowR, r = (Math.max(B.armW, B.armD) * 0.5 + 0.3) * m.s;
  SD.crossVectors(AX, NO); NR[NEED] = 0;
  for (let i = 0; i < 4; i++) {
    v.w.x = 0; v.w.y = -B.lowerArm * (0.25 + 0.25 * i); v.w.z = 0; onArm(D, dev, v, j, P0); P0.sub(A);
    const a = P0.x * AX.x + P0.y * AX.y + P0.z * AX.z, b = P0.x * SD.x + P0.y * SD.y + P0.z * SD.z, n = P0.x * NO.x + P0.y * NO.y + P0.z * NO.z;
    const u = a * COS + b * SIN, q = Math.abs(b * COS - a * SIN) - r;         // (along its fingers, and aside of them)
    const w = c01((0.44 - u) * 12) * c01((0.14 - q) * 12), t = (n + r + 0.03 - HOVER) * w;
    if (t > NR[NEED]) NR[NEED] = t;
  }
  if (NR[NEED] > 0.2) NR[NEED] = 0.2;
}
function arm(D, dev, v, f, m) {
  const st = dev.st, s = v.s, dt = f.dt;
  // 4. her, or the place where she will be (a figure of the crowd sits as the middling woman does)
  const e = f.occ[0], held = !!(m || (dev.occ && dev.occ[0])), mode = e && e.last && e.last.hold ? e.last.hold.m : null, off = m !== null && AWAY.has(mode);
  s.near += ((held ? 0.999 : 0.001) - s.near) * (1 - Math.exp(-dt * 1.2 * (0.02 + s.live)));
  const want = st.hand && held && s.live > 0.05 ? 1 : 0;
  s.h += (want - s.h) * (1 - Math.exp(-dt * (want ? 0.9 * s.run : 4.5)));   // (it leaves her quickly, and comes back slowly)
  // ... and with nobody there, or no life in it, the hand sinks on the plates between them - not before it is off her
  const down = s.jam > 0.5 ? s.dn : held && s.live > 0.05 ? 0.001 : 0.999;
  if (s.h < 0.1 || down < s.dn) s.dn += (down - s.dn) * (1 - Math.exp(-dt * 1.1));
  // 5. the head: to her over some seconds; lower when she has turned from it; it does not move without power
  const to = held ? -0.6 : 0.12 * Math.sin(f.t * 0.11 + dev.seed), dy = to - s.turn, st0 = 0.16 * dt * s.live;
  s.turn += dy > st0 ? st0 : dy < -st0 ? -st0 : dy;
  s.bow += ((s.live < 0.05 && s.jam < 0.5 ? 0.42 : off ? 0.3 : held ? 0.14 : 0.2) - s.bow) * (1 - Math.exp(-dt * 0.8));
  turnHead(v, s);
  if (m) D._raise(m, 0.2 + 0.25 * dev.glowK * s.live);             // (its light falls on her)
  // 6. where the hand is: over the back of hers, laid along her own forearm, so that no bone of it can touch her however she
  // sits; it rises and comes down square to her arm, and only high over it does it go aside
  if (m) hers(D, dev, v, m); else { AX.copy(HER.ax); NO.copy(HER.no); A.x = HOME[0]; A.y = HOME[1]; A.z = HOME[2]; }
  // ... and once it leaves her it follows her arm no more: straight up from where she was, however she pulls away under it
  s.lk = want ? (s.h < 0.03 ? 0.999 : Math.min(0.999, s.lk + dt * 1.5)) : s.h < 0.03 ? 0.999 : 0.001;
  if (want || s.h < 0.03) {
    const k = s.lk, x = v.hAx, n = v.hNo, a = v.hA;
    x.x += (AX.x - x.x) * k; x.y += (AX.y - x.y) * k; x.z += (AX.z - x.z) * k; unit(x);
    n.x += (NO.x - n.x) * k; n.y += (NO.y - n.y) * k; n.z += (NO.z - n.z) * k; unit(n);
    a.x += (A.x - a.x) * k; a.y += (A.y - a.y) * k; a.z += (A.z - a.z) * k;
  }
  else if (m) {                                                    // (but a start throws her arm up: it goes up before it)
    const n = v.hNo, a = v.hA, d = (A.x - a.x) * n.x + (A.y - a.y) * n.y + (A.z - a.z) * n.z;
    if (d > 0) { a.x += d * n.x; a.y += d * n.y; a.z += d * n.z; s.hi = Math.min(0.2, s.hi + d); }
  }
  AX.copy(v.hAx); NO.copy(v.hNo); A.copy(v.hA);
  if (m && s.h > 0.03) under(D, dev, v, m); else NR[NEED] = 0;
  s.hi += (NR[NEED] - s.hi) * (1 - Math.exp(-dt * (NR[NEED] > s.hi ? 40 : 3)));
  NR[UP_] = 1 - s.h; ease(BY, s.h * 2.2); ease(SUNK, s.dn); NR[SUNK] *= 1 - NR[BY]; NR[AIRY] = 1 - NR[SUNK];
  place(dev, s, f);
  // 7. the arm: shoulder, elbow, wrist, and five fingers and a thumb, held a finger's width over the back of her hand
  SHO.x = SHOULDER[0]; SHO.y = SHOULDER[1] + 0.004 * s.run * Math.sin(dev.ph); SHO.z = SHOULDER[2];
  D._ik(SHO, W, L1, L2, POLE, E);
  UPV.x = 0; UPV.y = 1; UPV.z = 0; if (NR[SUNK] > 0.3) { UPV.y = 0; UPV.z = 1; }
  lay(v.bones[B_UP], SHO, E); lay(v.bones[B_FORE], E, W);
  UPV.copy(NO); lay(v.bones[B_PALM], W, K);
  for (let i = 0; i < 5; i++) finger(v, s, f, i);
  P0.x = W.x + (K.x - W.x) * 0.3 - 0.03 * QD.x; P0.y = W.y + (K.y - W.y) * 0.3 - 0.03 * QD.y; P0.z = W.z + (K.z - W.z) * 0.3 - 0.03 * QD.z;
  A.copy(P0).addScaledVector(QD, -0.066).addScaledVector(PD, 0.04).addScaledVector(NO, 0.004); lay(v.bones[B_THUMB], P0, A);
  P0.copy(A); A.addScaledVector(QD, -0.03).addScaledVector(PD, 0.056).addScaledVector(NO, 0.002); lay(v.bones[B_THUMB + 1], P0, A);
}
// the palm between its three places: K the knuckles, W the wrist, PD the way it points, NO its back, QD across it
function place(dev, s, f) {
  const up = NR[UP_], by = NR[BY], no = 1 - by, a = no * NR[AIRY], b = no * NR[SUNK], live = s.run * NR[AIRY] * (Math.sin(f.t * 5.3 + dev.seed) * 0.004 * up + 0.012 * Math.sin(dev.ph * 0.5));
  SD.crossVectors(AX, NO);                                             // (across her arm, inward: to her right)
  const h = HOVER + 0.02 * up + 0.3 * up * up + s.hi;
  K.x = (A.x - 0.025 * SD.x + h * NO.x) * by + AIR.k.x * a + BED.k.x * b;
  K.y = (A.y - 0.025 * SD.y + h * NO.y) * by + AIR.k.y * a + BED.k.y * b + (live + s.hi) * no;
  K.z = (A.z - 0.025 * SD.z + h * NO.z) * by + AIR.k.z * a + BED.k.z * b;
  PD.x = (AX.x * COS + SD.x * SIN) * by + AIR.pd.x * a + BED.pd.x * b;
  PD.y = (AX.y * COS + SD.y * SIN) * by + AIR.pd.y * a + BED.pd.y * b;
  PD.z = (AX.z * COS + SD.z * SIN) * by + AIR.pd.z * a + BED.pd.z * b; unit(PD);
  NO.x = NO.x * by + AIR.no.x * a + BED.no.x * b; NO.y = NO.y * by + AIR.no.y * a + BED.no.y * b; NO.z = NO.z * by + AIR.no.z * a + BED.no.z * b;
  POLE.x = -0.12 - 0.38 * by; POLE.y = -1 + 0.55 * by; POLE.z = -0.12 - 0.63 * by;
  const d = NO.x * PD.x + NO.y * PD.y + NO.z * PD.z; NO.x -= d * PD.x; NO.y -= d * PD.y; NO.z -= d * PD.z; unit(NO);
  QD.crossVectors(PD, NO);
  const l = 0.012 + 0.02 * NR[AIRY] * no;
  W.x = K.x - PALM * PD.x + l * NO.x; W.y = K.y - PALM * PD.y + l * NO.y; W.z = K.z - PALM * PD.z + l * NO.z;
  reach(W, K);
}
function finger(v, s, f, i) {
  const wide = NR[UP_] * NR[AIRY], sunk = NR[SUNK], sp = (i - 2) * (0.15 + 0.1 * wide), o = (i - 2) * 0.03, w = 0.05 * Math.sin(f.t * 0.7 + i * 1.3) * s.run * wide, k = 1 - 0.05 * Math.abs(i - 2);
  const cs = Math.cos(sp), sn = Math.sin(sp), curl = 0.3 + 0.7 * (wide > 0.55 * sunk ? wide : 0.55 * sunk);
  AX.x = PD.x * cs + QD.x * sn; AX.y = PD.y * cs + QD.y * sn; AX.z = PD.z * cs + QD.z * sn;
  P0.x = K.x + o * QD.x; P0.y = K.y + o * QD.y; P0.z = K.z + o * QD.z;
  NR[BEND] = -0.24 - 0.02 * wide + 0.36 * sunk + w;                      // (over her hand they arch away from it: they would close if they bent)
  for (let j = 0; j < 3; j++) {
    const L = PH[j] * k, c = Math.cos(NR[BEND]) * L, n = -Math.sin(NR[BEND]) * L;
    A.x = P0.x + AX.x * c + NO.x * n; A.y = P0.y + AX.y * c + NO.y * n; A.z = P0.z + AX.z * c + NO.z * n;
    lay(v.bones[B_FING + i * 3 + j], P0, A);
    P0.copy(A); NR[BEND] += (j ? 0.5 : 0.26) * curl + w;
  }
}
function cuff(D, dev, v, m) {
  const s = v.s;
  // 8. the cuff: a loose flat band of her right sleeve's own section, a hand above the wrist, and its slack cord to the hook at
  // her right; it lies on the seat when nobody wears it
  if (m) {
    const B = m.B, j = m.j.elbowR;
    s.cx = (B.armW * 0.5 + 0.25) * m.s + 0.012; s.cz = (B.armD * 0.5 + 0.25) * m.s + 0.012;
    v.w.x = 0; v.w.y = 2.4 - B.lowerArm; v.w.z = 0; onArm(D, dev, v, j, v.cuff); v.w.x = 0; v.w.y = 3.4 - B.lowerArm; v.w.z = 0; onArm(D, dev, v, j, v.arm); v.w.x = 0; v.w.y = 2.4 - B.lowerArm; v.w.z = 1; onArm(D, dev, v, j, UPV);
    v.arm.sub(v.cuff); UPV.sub(v.cuff);
  } else if (dev.occ && dev.occ[0]) { s.cx = s.cz = 0.105; v.cuff.x = SX + 0.23; v.cuff.y = SEAT + 0.3; v.cuff.z = SZ - 0.22; v.arm.x = 0.25; v.arm.y = 0.5; v.arm.z = 0.8; UPV.x = 0; UPV.y = 0; UPV.z = -1; }
  else { s.cx = s.cz = 0.085; v.cuff.x = SX + 0.14; v.cuff.y = SEAT + 0.012; v.cuff.z = SZ - 0.02; v.arm.x = 0.06; v.arm.y = 1; v.arm.z = 0.02; UPV.x = 0; UPV.y = 0; UPV.z = 1; }
  P0.copy(v.cuff).addScaledVector(v.arm, 0.5); P1.copy(v.cuff).addScaledVector(v.arm, -0.5);
  const M = v.bones[B_CUFF]; lay(M, P1, P0);
  const te = M.elements, cy = (s.cx + s.cz) * 0.5;
  te[0] *= s.cx; te[1] *= s.cx; te[2] *= s.cx; te[4] *= cy; te[5] *= cy; te[6] *= cy; te[8] *= s.cz; te[9] *= s.cz; te[10] *= s.cz;
  // the cord is knotted to the band on its outer side, down toward the hook, however her arm is rolled: where that way leaves
  // the band's own section
  const ux = te[0] * 0.94 - te[1] * 0.34, uz = te[8] * 0.94 - te[9] * 0.34, a = ux / (s.cx * s.cx), b = uz / (s.cz * s.cz), g = Math.max(Math.abs(a), Math.abs(b), 1e-6) * 0.97;
  P0.x = te[12] + (te[0] * a + te[8] * b) / g; P0.y = te[13] + (te[1] * a + te[9] * b) / g; P0.z = te[14] + (te[2] * a + te[10] * b) / g;
  A.x = CORD[0]; A.y = CORD[1]; A.z = CORD[2];
  const tc = v.bones[B_CORD].elements, dx = A.x - P0.x, dq = A.z - P0.z, dl = Math.sqrt(dx * dx + dq * dq) || 1;
  tc[0] = dx; tc[1] = A.y - P0.y; tc[2] = dq; tc[5] = 0.045; tc[8] = -dq / dl; tc[10] = dx / dl;
  tc[12] = P0.x; tc[13] = P0.y; tc[14] = P0.z;
}

const KIND = {
  tier: 'standard', at: [-0.5, 1.3, 0], far: true, batch: true,
  seats: [seat(SX, SEAT, SZ, 0)], pose: 'consoler',
  standin: { on: 'endure', off: 'watch', mix: [['calm', 0.2], ['despair', 0.15], ['defiant', 0.1]] },
  demo: { st: { hum: 0.55, vc: 0, hand: 1, ph: 0, calm: 1, reed: 0, clue: { reeds: [0.3, 0.8, 0.55], collar: [2, 4, 1] } }, st2: { hum: 0.95, vc: 1, hand: 0, ph: 1, calm: 1, reed: 1, clue: { reeds: [0.3, 0.8, 0.55], collar: [2, 4, 1] } }, occ: 1 },
  reads: ['hum', 'vc', 'hand', 'ph', 'jam', 'calm', 'reed', 'on', 'clue'],
  // (no `in` and no `out`: calm has no weight, and a voice-reed rides no rail - it is not in logistics.RIDES, the machine grows it)
  budget: { draws: 7, drawsFar: 4, tris: 13900 },
  view: [1.3, 4.3, 0.1, -0.35, 2.9], detail: [-0.5, 1.5, -0.1, 1.8, -0.2, 0.12], cam: [4.4, 1.7, -0.14],
  beacons: [[EX, 1.25 + DY, 0, 0.8, '#ffb060', (d) => (d.st.on !== false && d.st.jam !== true ? c01(d.pw * 5) : 0.1) * (0.35 + 0.5 * c01(d.st.hum)) * d.glowK]],
  pick: [[-1.48, 0, -0.42, 0.46, 0.86, 0.48], [-1.45, 0.8, -0.35, -0.72, 2.3, 0.48]],
  service: { clear: ['probe', [EX, 1.45 + DY, -0.2], 'wand'], attune: ['tap', [EX - 0.02, 1.36 + DY, -0.2], null], _: ['tend', [EX + 0.1, EY + 0.12, -0.3]] },
  sound: { r: 10, fn: 'consoler' },

  // ---- the static body: the beetle and the plinth, her saddle and its step, the long spine and its hood, the far arm, the collar
  parts(q) {
    const far = q < 0.7, n = far ? q : 0.6, bone = [], chitin = [], sinew = [], P = new THREE.Vector3(), Q = new THREE.Vector3();
    const at = (c, t) => { c.getPointAt(t, P); return [P.x, P.y, P.z]; };
    // a point on the beetle's skin: at the length t, a radians from its ridge round toward its front, d metres over it
    const skin = (t, a, d) => { BC.getPointAt(t, P); const R = BR(t) * 1.1 + d; return [P.x, P.y + R * Math.cos(a), P.z - R * Math.sin(a)]; };
    // the beetle: bands of armour over a dark body, seven ribs that grip it from its ridge to the floor, no two alike
    chitin.push(carapace(BODY, BR, { n: far ? 5 : 8, keel: 0.1, flare: 0.13, radial: 16, up: [0, 1, 0], q: far ? 0.4 : 0.6 }), sweep(BODY, (t) => BR(t) * 0.95, { radial: far ? 7 : 11, nseg: 4, cap: true }));
    [[0.06, 1.7, 0.026], [0.2, 2.1, 0.03], [0.34, 1.2, 0.024], [0.5, 2.0, 0.03], [0.68, 1.55, 0.026]].forEach((r, i) => {
      if (far && i % 2) return;
      const L = []; for (let k = 0; k <= 6; k++) { const u = k / 6; L.push(skin(r[0] + 0.03 * Math.sin(u * 2.6 + i), (i === 1 || i === 2 ? 0.62 : 0.1) + r[1] * u, 0.012 - 0.012 * u * u)); }
      bone.push(ribBand(L, r[2], { q: far ? 0.4 : 0.7, segs: 16, tip: 0.22, twist: 0.1, up: [1, 0, 0] }));
    });
    // the plinth: the same armour, stacked, closed over the anchor's block; it is rooted on every side
    const sq = (a) => { const c = Math.cos(a), t = Math.sin(a), k = Math.pow(Math.pow(Math.abs(c), 5) + Math.pow(Math.abs(t), 5), -1 / 5); return [c * k, t * k]; };
    const nb = far ? 2 : 5, ts = []; for (let i = 0; i < nb; i++) ts.push(i / nb, (i + 0.86) / nb); ts.push(1);
    const stack = sweep([[0, -0.02, 0], [0, 0.3, 0], [0, 0.63, 0]], (t) => { const u = (t * nb) % 1; return 0.352 + 0.03 * (1 - t) + (t > 0.999 ? -0.008 : 0.022 * (1 - u) * (t < 0.999 ? 1 : 0)); }, { profile: sq, radial: far ? 12 : 28, ts, up: [0, 0, 1], cap: true });
    { const g = stack.attributes.position; for (let i = 0; i < g.count; i++) { const x = g.getX(i), y = g.getY(i), z = g.getZ(i), a = Math.atan2(z, x); if (y > 0.01 && y < 0.6) g.setY(i, y - 0.075 * Math.pow(Math.abs(Math.cos(2 * a)), 2) * (1 - 0.6 * y)); } }
    chitin.push(stack);
    if (!far) for (const [x, k, h] of [[-0.25, 0.04, 0.54], [0.02, -0.03, 0.4], [0.3, 0.02, 0.56]]) bone.push(ribBand([[x + k, 0.0, -0.405], [x + k * 0.6, 0.12, -0.398], [x, h * 0.6, -0.385], [x - k * 0.5, h, -0.372]], 0.025, { q: 0.6, segs: 14, tip: 0.2, head: 1.1 }));
    // her saddle: a hide pan on the plinth's own neck, gripped by four ribs; a long skirt falls round it, clear of everything
    const pan = seatGeo('stool', { h: SEAT, q: far ? 0.3 : 0.6 }); pan.frame.dispose();
    sinew.push(pan.pad.scale(1, 1, 0.76).translate(SX, 0, SZ + 0.022));
    if (far) chitin.push(sweep([[SX, 0.6, SZ + 0.04], [SX, SEAT - 0.05, SZ + 0.02]], 0.12, { radial: 5, nseg: 1 }));
    else chitin.push(carapace([[SX, 0.63, SZ + 0.04], [SX, 0.7, SZ + 0.03], [SX, SEAT - 0.045, SZ + 0.02]], (t) => 0.165 - 0.04 * Math.sin(Math.PI * t), { n: 3, keel: 0, flare: 0.1, radial: 12, q: 0.5 }));
    for (const [z, w, d] of [[-0.12, 0.2, 0.03], [-0.02, 0.24, 0.045], [0.09, 0.23, 0.04], [0.17, 0.18, 0.02]]) if (!far || w > 0.22) bone.push(ribBand([[SX - w, SEAT - 0.045, SZ + z], [SX - w * 0.6, SEAT - 0.06 - d, SZ + z + 0.01], [SX, SEAT - 0.075 - d, SZ + z + 0.02], [SX + w * 0.6, SEAT - 0.06 - d, SZ + z + 0.01], [SX + w, SEAT - 0.045, SZ + z]], 0.02, { q: far ? 0.4 : 0.6, up: [0, 0, 1], tip: 0.7, head: 1.0 }));
    // the step her soles are on: four ribs across, grown out of the plinth on two bent arms
    const SY = SEAT - 0.259;
    for (const [z, w] of [[-0.46, 0.17], [-0.53, 0.235], [-0.6, 0.245], [-0.67, 0.2]]) bone.push(ribBand([[SX - w, SY - 0.045, SZ + 0.12 + z + 0.02], [SX - w * 0.6, SY - 0.014, SZ + 0.12 + z + 0.004], [SX, SY - 0.011, SZ + 0.12 + z], [SX + w * 0.6, SY - 0.014, SZ + 0.12 + z + 0.004], [SX + w, SY - 0.045, SZ + 0.12 + z + 0.02]], 0.03, { q: far ? 0.4 : 0.7, up: [0, 1, 0], tip: 0.75, head: 1.0 }));
    for (const x of [-1, 1]) chitin.push(sweep([[SX + x * 0.17, 0.2, -0.3], [SX + x * 0.2, 0.36, -0.46], [SX + x * 0.16, SY - 0.07, -0.55], [SX + x * 0.13, SY - 0.045, -0.66]], (t) => 0.06 - 0.04 * t, { radial: far ? 4 : 8, nseg: far ? 3 : 8, cap: true }));
    // the hook at her right that holds the cord: a rib out of the plinth's flank
    bone.push(ribBand([[0.33, 0.3, -0.26], [0.42, 0.5, -0.33], [0.475, 0.8, -0.36], [0.482, SEAT + 0.16, -0.36], [0.462, SEAT + 0.205, -0.328], [0.432, SEAT + 0.165, -0.292]], 0.034, { q: far ? 0.4 : 0.7, segs: 20, tip: 0.12, up: [0, 0, 1] }));
    if (!far) { chitin.push(rootFlare([0.33, 0.28, -0.27], [0.55, 0.25, -0.75], 0.05, { q: 0.4, h: 0.12, spread: 1.7, roots: 3, seed: 4 })); }
    // the long spine: one backbone from the floor at her right, over them both, into the figure's own
    if (far) bone.push(sweep(LONG_SPINE, 0.055, { radial: 5, nseg: 14, cap: true }));
    else {
      const sp = spineColumn(LONG_SPINE, { q: 0.3, pitch: 0.31, scale: (t) => 1.25 - 0.35 * t + 0.1 * Math.sin(t * 9), vert: { r: 0.052, h: 0.17, proc: 0.028, trans: 0.06 }, back: [0, 0.2, 1], discs: 0, seed: 4 });
      bone.push(sp.bone); sinew.push(sp.ligament, sweep(LONG_SPINE, (t) => 0.04 - 0.012 * t, { radial: 4, nseg: 16, cap: true }));
      // the sheath of its nerve: a sinew wound about it, and the two roots it goes into the floor by
      const nf = new THREE.CatmullRomCurve3(NERVE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal'), wound = [];
      for (let k = 0; k <= 30; k++) { const u = k / 30, a = u * 11 * TAU / 3; nf.getPointAt(u, P); wound.push([P.x + 0.024 * Math.cos(a), P.y + 0.024 * Math.sin(a) * 0.8, P.z + 0.024 * Math.sin(a)]); }
      sinew.push(sweep(wound, (t) => 0.0105 + 0.004 * Math.sin(t * 31), { radial: 3, nseg: 30 }));
      for (const [x, z, k] of [[0.3, 0.12, 1], [0.47, 0.06, 0.8]]) sinew.push(sweep([[0.4, 0.17, 0.27], [0.4 + (x - 0.4) * 0.4, 0.05, 0.2], [x, 0.012, z]], (t) => 0.026 * k * (1 - 0.75 * t), { radial: 4, nseg: 4, cap: true }));
    }
    chitin.push(rootFlare([0.42, 0, 0.38], [0, 1, 0], 0.075, { q: far ? q : 0.4, h: 0.22, spread: 1.9, roots: 4, seed: 11 }));
    // the back between its two sides: hide sagging toward the wall, and ribs of the figure's side that lie along it: long ones
    // behind her back, short ones where her head is (a calm dark plate, no bone near her face)
    const lo = [], hi = []; for (let k = 0; k <= 8; k++) { const u = k / 8; lo.push(at(LS, 0.09 + 0.39 * u)); hi.push(at(LS, 0.965 - 0.44 * u)); }
    const back = (flip) => webbing(lo, hi, { q: n, nu: 14, nv: 8, sag: 0.07, sagDir: [0, 0, 1], ties: 0, flip });
    chitin.push(back(false)); if (!far) chitin.push(back(true));
    [[1.0, 0.41, 0.03], [1.17, 0.4, 0.027], [1.35, 0.4, 0.025], [1.54, -0.36, 0.03], [1.76, -0.62, 0.027], [1.98, -0.68, 0.025], [2.2, -0.62, 0.022]].forEach(([y, x1, w], i) => {
      if (far && i % 2) return;
      const x0 = -1.25 + 0.03 * Math.sin(i * 2), L = []; for (let k = 0; k <= 7; k++) { const u = k / 7, x = x0 + (x1 - x0) * u; L.push([x, y + 0.05 * Math.sin(Math.PI * u) - 0.07 * u + 0.02 * Math.sin(i * 3), 0.345 + 0.066 * Math.sin(Math.PI * c01((0.44 - x) / 1.7))]); }
      bone.push(ribBand(L, w, { q: n, segs: 12, tip: x1 > 0 ? 0.5 : 0.1, up: [0, 1, 0], keelSide: -1 }));
    });
    // the hood: ribs from the spine out over them, hide sagging between, their claws free of its edge
    const HR = [[0.2, 0.07], [0.3, 0.21], [0.385, 0.34], [0.46, 0.455], [0.535, 0.56], [0.61, 0.67], [0.69, 0.785], [0.79, 0.93]];
    const sa = [], sb = []; for (let k = 0; k <= 10; k++) { const u = k / 10; sa.push(at(LS, 0.17 + 0.65 * u)); sb.push(at(TC, 0.02 + 0.95 * u)); }
    const hood = (flip) => webbing(sa, sb, { q: n, nu: 20, nv: 5, sag: 0.06, sagDir: [0, 0.9, 0.4], ties: 0, flip });
    sinew.push(hood(false)); if (!far) sinew.push(hood(true));
    sinew.push(sweep(sb, (t) => 0.017 + 0.006 * Math.cos(t * 41), { radial: far ? 3 : 5, nseg: far ? 8 : 30, cap: true }));
    HR.forEach(([a, b], i) => {
      if (far && i % 2) return;
      const p = at(LS, a), t = at(TC, b); LS.getPointAt(a, P); Q.set(t[0] + 0.42, t[1] - 1.5, 0).normalize();      // (outward, from the middle of the hood)
      const o = -0.035 + 0.01 * Math.sin(i * 2.3), L = []; for (let k = 0; k <= 5; k++) { const u = k / 5, h = o * Math.sin(Math.PI * u); L.push([p[0] + (t[0] - p[0]) * u + Q.x * h, p[1] + (t[1] - p[1]) * u + Q.y * h, p[2] + (t[2] - p[2]) * u]); }
      L.push([t[0] + 0.02 * Q.x, t[1] - 0.045, t[2] - 0.06]);
      bone.push(ribBand(L, 0.036, { q: far ? 0.4 : 0.5, segs: 14, tip: 0.1, up: [1, 0.3, 0], aK: i }));
    });
    // tendons from the collar and the shoulders to the hood that carries them
    for (const [a, b, k] of [[[EX - 0.02, 1.38 + DY, 0.16], 0.72, 0.016], [[EX + 0.12, 1.36 + DY, 0.14], 0.66, 0.013], [[-1.26, 1.44 + DY, 0.08], 0.8, 0.014], [[-1.0, 1.2 + DY, 0.2], 0.9, 0.012]]) {
      if (far) break;
      const t = at(LS, b); sinew.push(sweep([a, [(a[0] + t[0]) / 2, (a[1] + t[1]) / 2 - 0.05, (a[2] + t[2]) / 2 - 0.02], t], (u) => k * (1.5 - 1.1 * Math.sin(Math.PI * u)), { radial: 5, nseg: 7, q: 1 }));
    }
    // where the figure grew: the beetle's back risen round its skirt in roots
    bone.push(rootFlare([EX, EY - 0.05, EZ], [0, 1, 0], 0.25, { q: far ? q : 0.45, h: 0.08, spread: 1.25, roots: 7, seed: 6 }));
    // its far arm: bone, let down the wall side, the hand closed over the armour's edge
    const sh = [-1.31, 1.42 + DY, 0.05], el = [-1.43, 1.0 + DY, -0.12], wr = [-1.34, EY + 0.04, -0.2];
    bone.push(bonelet(sh, el, 0.03, { radial: far ? 4 : 7 }), bonelet(el, wr, 0.024, { radial: far ? 4 : 6 }), boneKnot(el, 0.045, { q: 0.4, seed: 19 }));
    if (!far) bone.push(boneKnot(sh, 0.055, { q: 0.4, seed: 20 }), boneKnot(wr, 0.034, { q: 0.4, seed: 9 }));
    if (!far) for (let i = 0; i < 5; i++) { const x = wr[0] - 0.06 + i * 0.036; bone.push(sweep([[wr[0] + (i - 2) * 0.01, wr[1], wr[2]], [x, EY - 0.035, -0.3], [x + 0.004, EY - 0.13, -0.37], [x + 0.008, EY - 0.22 + 0.012 * (i % 2), -0.385]], (t) => 0.0125 - 0.006 * t + 0.003 * Math.pow(Math.abs(Math.cos(t * TAU * 0.75)), 6), { radial: 4, nseg: 6, cap: true })); }
    // the throat collar, two rings that turn on each other, and the plate its sign is cut in
    for (let i = 0; i < (far ? 1 : 2); i++) bone.push(sweep(pathArc([COLLAR[0], COLLAR[1] - 0.012 + i * 0.03, COLLAR[2]], 0.135 - i * 0.02, 0, TAU, 16), 0.0125, { closed: true, radial: far ? 3 : 5, nseg: far ? 8 : 20, q: 1 }).applyMatrix4(TILT));
    if (!far) chitin.push(latheX([[0, 0.012], [0.05, 0.009], [0.06, -0.004], [0.05, -0.014], [0, -0.016]], { seg: 10 }).rotateX(-Math.PI / 2).translate(COLLAR[0], PLATE_Y, PLATE_Z));
    return far ? { base: { bone: bone.concat(sinew), chitin } } : { base: { bone, chitin, sinew } };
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
    // the nerve the calm goes down
    v.nerveDv = { uColor: v.amber, uI: 0.01, uSpeed: 0, uAmp: 0, uFront: -0.5, uFrontW: 0.4, uInner: 0.01 };
    D._mesh(S.g.conNerve, S.m.vein, v.nerveDv, near);
    // the throat's reeds, the stops on them, the kept reed and the ember in the head: one draw
    v.glowDv = { uColor: rawCol(1, 1, 1), uI: 1 };
    v.reeds = D._inst(S.g.conReed, S.m.glow, v.glowDv, GLOWS, v.grp, true);
    v.reeds.renderOrder = 10; v.reeds.instanceColor.array.fill(0.01);
    for (let i = 0; i < REEDS; i++) v.reeds.setMatrixAt(i, MX.makeScale(0.0085, reedL(i), 0.0085).setPosition(reedX(i), REED_Y, reedZ(i)));
    for (let i = 0; i < STOPS; i++) v.reeds.setMatrixAt(REEDS + i, MX.makeScale(0, 0, 0));
    v.reeds.setMatrixAt(KEPT, MX.makeScale(1e-4, 1e-4, 1e-4).setPosition(KX, REED_Y - 0.02, KZ));
    v.reeds.setMatrixAt(GLOWS - 1, MX.makeScale(0.017, 0.07, 0.013).setPosition(NECK[0] + 0.012, NECK[1] + 0.115, NECK[2] - 0.035));
    // the sign in the collar: one of the hive's composites, steady
    v.sign = { uColor: dev.u.uGlowC, uI: 0.01, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.sign, v.word);
    const face = D._mesh(S.g.quad, S.m.glyph, v.sign, near);
    face.position.set(COLLAR[0], PLATE_Y, PLATE_Z - 0.0145); face.rotation.set(0, Math.PI, 0); face.scale.setScalar(0.085); face.renderOrder = 11;
    v.w = new THREE.Vector3(); v.cuff = new THREE.Vector3(0.2, SEAT + 0.01, -0.1); v.arm = new THREE.Vector3(0.001, 1, 0.001);
    v.s = { h: 0.01, dn: 0.01, turn: 0.01, bow: 0.01, near: 0.01, hum: 0.11, vc: 0.01, say: 0.001, said: 0.001, cx: 0.09, cz: 0.09, creep: 0.01, tick: 0.01, live: 0.9, run: 0.5, jam: 0.01, lk: 0.999, hi: 0.001, flow: 0.01, way: 0.01, reed: 0.01 };
    v.hAx = HER.ax.clone(); v.hNo = HER.no.clone(); v.hA = new THREE.Vector3(HOME[0], HOME[1], HOME[2]);   // (her arm as the hand last had it)
    v.ph = dev.st.ph; v.hex = ''; v.m0 = [-1, -1, -1];
  },

  frame(D, dev, v, f) {
    state(dev, v, f);
    pulseStep(dev, 0.2 * c01(v.s.run * 4), f);              // (its breath: twelve a minute, whoever is beside it; none without power)
    resin(dev, v, f);
    reeds(dev, v, f); kept(dev, v, f);
    v.boneDv.uGlowI += glowStep(dev.u.uGlowI - v.boneDv.uGlowI);
    if (!f.full) return;
    sign(dev, v);
    const m = D._model(f.occ[0]);
    arm(D, dev, v, f, m);
    cuff(D, dev, v, m);
  },

  // her pose's extras: is its hand over hers. She gets her arm back the moment it is clear of it (a third of a second), not before
  hx(D, dev, v, s, out, f) { out.hd = dev.st.hand || (f.full && v.s.h > 0.2) ? 1 : 0; },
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

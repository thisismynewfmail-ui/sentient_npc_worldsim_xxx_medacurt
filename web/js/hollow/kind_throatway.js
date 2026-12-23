// kind_throatway.js - the Throatway Station: the mouth of a tube that joins the hive's decks. A ring of vertebrae stands
// up out of the floor round an iris of chitin scales; behind it a ribbed gullet turns down into the hive. Fingers of bone
// reach forward out of the ring and hold a blunt black car by its back; its flank slides up over its own roof, and inside is
// one low seat. A pillar of long bones on the hatch's side carries the switchboard and three valve wheels.
//
// WHAT EACH PART SHOWS: the car - is there one here (it is squeezed through the iris when the tube takes or brings one); its
// hatch - shut on somebody, open for the next (st.dock); how far the iris stands open - st.ir (it draws wide three seconds
// before an arrival); the crates in the car - goods (st.who 2); the glyphs over the ring - the order of the wheels (st.clue.wheels),
// dark while the station is locked; the ring's groove and the breath from its seam - the pressure (st.pn), a bleed (st.bleed).
//
// The car is opaque and nothing burns inside the tube. The numbers of CLIENT 6.31 and CONTROLS 4.3.9 (the switchboard at her
// left, wheels at 1.1 m) are moved to where the generator leaves room: most docks are niches two cells wide and one deep, free
// only on the hatch's side (docs/hollow-kinds/throatway.md has the table), so everything a hand needs is on that side, the
// ring stands just before the back wall, and what lies behind it may vanish into the wall. The Hub's blood gate is free on the
// other side: the 'm' variant is the same machine, mirrored.
import * as THREE from 'three';
import { c01, box, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, ribBand, longBone, vertebralArch, webbing, ribTube,
  capsule, iris } from './biomech.js';
import { setWord } from './bmat.js';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { glyphWord } from './panel_math.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);                  // (junk -> 0; for the frame: no number is boxed)

// ---- the plan, in metres: x to her right (the hatch's side), y up from the anchor cell's floor, z toward her back
const CAR_LEN = 1.9, CAR_Z = 0.13, CAR_Y = 0.219;      // its floor's middle; the seat's cushion gives a centimetre under the place the server holds her at (0.42)
const AXIS = CAR_Y + 0.85;                             // the tube's axis, the iris's middle
const RING_Z = 0.4, RING_R = 0.965;                    // the iris: the car's greatest reach is 0.925, its hatch slid over the roof too
const HATCH = [-0.62, 0.46], HATCH_A = 0.98;           // the opening along the car and round it (either side of +x)
const SLIDE = 2 * HATCH_A + 0.12;                      // how far round the hatch slides, over the roof
const NOSE = CAR_Z - CAR_LEN / 2;                      // where the car's nose is at rest
const BLADES = 9;
const PILLAR = 1.19;                                   // the pillar's middle
const BOARD = [PILLAR, 1.42, 0.22];                    // the switchboard's face
const WHEELS = [[PILLAR - 0.15, 0.98], [PILLAR + 0.13, 0.9], [PILLAR - 0.04, 0.72]], WHEEL_Z = 0.17;
const WORD_Y = AXIS + RING_R * 1.16 + 0.17, WORD_Z = RING_Z - 0.1;    // the glyphs over the ring

const at = (r, a, z) => [Math.cos(a) * r, AXIS + Math.sin(a) * r, z];
// the ribs that cage the car from behind: [angle round the axis at the root, at the tip, how far forward, thickness]; none over
// the opening (it reaches 0.98 either side of 0), all outside the hatch's way (0.925)
const RIBS = [[1.22, 1.12, 0.62, 0.05], [1.6, 1.5, 1.02, 0.062], [2.06, 2.0, 1.12, 0.066], [2.54, 2.56, 1.06, 0.062], [3.04, 3.16, 0.98, 0.058], [3.56, 3.74, 0.86, 0.052], [-1.2, -1.12, 0.6, 0.05]];
const ribPath = ([a, b, len]) => {
  const p = [];
  for (let i = 0; i <= 5; i++) { const u = i / 5, w = a + (b - a) * u; p.push(at(RING_R * 1.17 + 0.09 * Math.sin(Math.PI * Math.min(1, u * 1.25)) - 0.13 * u * u, w, RING_Z + 0.06 - len * Math.sin(u * 1.5) / Math.sin(1.5))); }
  return p;
};

// a geometry mirrored left to right, its faces still facing out
function mirror(g) {
  g.scale(-1, 1, 1);
  const n = g.attributes.normal, ix = g.index;
  if (n) for (let i = 0; i < n.count; i++) n.setX(i, -Math.abs(n.getX(i)) * Math.sign(n.getX(i) || 1));
  if (ix) { const a = ix.array; for (let i = 0; i + 2 < a.length; i += 3) { const t = a[i + 1]; a[i + 1] = a[i + 2]; a[i + 2] = t; } }
  return g;
}

function shapes(g) {
  if (g.throatwayBlade) return;
  g.throatwayBlade = iris({ style: 'scale', R: RING_R, blades: BLADES, th: 0.026, q: 0.6 }).blade;
}

// the scales laid for an opening k (0 shut .. 1 drawn into the ring): each turns about its root and draws in. Written into the
// instances' own array: nothing is made
function layBlades(m, k) {
  const e = m.instanceMatrix.array, s = 1 - 0.93 * Math.pow(k, 1.6), turn = 0.62 * k;
  for (let i = 0; i < BLADES; i++) {
    const a = i * TAU / BLADES, o = i * 16, c = Math.cos(a), sn = Math.sin(a), c2 = Math.cos(a + turn) * s, s2 = Math.sin(a + turn) * s;
    e[o] = c2; e[o + 1] = 0; e[o + 2] = s2; e[o + 3] = 0;
    e[o + 4] = 0; e[o + 5] = 1; e[o + 6] = 0; e[o + 7] = 0;
    e[o + 8] = -s2; e[o + 9] = 0; e[o + 10] = c2; e[o + 11] = 0;
    e[o + 12] = (c - c2) * RING_R; e[o + 13] = 0; e[o + 14] = (sn - s2) * RING_R; e[o + 15] = 1;
  }
  m.instanceMatrix.needsUpdate = true;
}

const KIND = {
  tier: 'standard', at: [0, 1.1, 0], far: true, batch: true, ownGlow: true,
  seats: [seat(0, 0.42, 0.22)], pose: 'throatway',
  standin: { on: 'despair', off: 'despair', night: 'doze', mix: [['panic', 0.1], ['endure', 0.3]] },
  demo: { st: { dock: 2, ir: 0.25, pn: 0.8, lock: 0, bleed: 0, who: 1, clue: { wheels: [2, 0, 1] } }, st2: { dock: 1, ir: 0.25, pn: 0.8, lock: 0, bleed: 0, who: 1, clue: { wheels: [2, 0, 1] } }, occ: 1 },
  reads: ['dock', 'ir', 'pn', 'lock', 'bleed', 'who', 'clue'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.1, 4.3, 0.14, 0.62, -0.9], detail: [0.55, 1.0, -0.05, 2.3, 1.2, 0.12], cam: [4.5, 1.8, -0.15],
  beacons: [[0, WORD_Y, WORD_Z, 0.8, 'glow']],
  pick: [[-0.98, 0, -0.86, 0.98, 2.2, 0.5], [0.98, 0, -0.1, 1.5, 1.75, 0.5]],
  // (every point is before the ring and within reach of the station's stand, whichever side the generator put it)
  service: { meet: ['valve', [0.42, 1.2, -0.72]], free_capsule: ['lever', [0.3, 0.9, -0.8]], unjam: ['lever', [0.42, 0.9, -0.76]],
    goods: ['lift', [0.42, 0.8, -0.74], 'crate'], restart: ['valve', [0.38, 1.3, -0.74]] },
  // (the mirrored station: its boxes and points mirrored with it)
  layoutOf: (dev) => (dev.g && dev.g.var === 'hub_blood' ? MIRRORED : null),
  sound: { r: 18, fn: 'throatway' },
  variant: (dev) => (dev.g && dev.g.var === 'hub_blood' ? 'm' : ''),

  // what her pose needs of the machine: how far the hatch stands open, and on which side of her it is
  hx(D, dev, v, s, out) { out.hat = v.s.hat; out.mx = v.mx; },

  parts(q, variant) {
    const far = q < 0.7, qb = far ? 0.3 : 0.6, bone = [], chitin = [], glow = [];
    const toRing = (g) => g.rotateX(-Math.PI / 2).translate(0, AXIS, RING_Z);          // (an iris is made lying: its up is out, toward -z)
    // ---- the ring: the iris's frame in a wreath of vertebrae, standing on two flared roots
    const f = iris({ style: 'scale', R: RING_R, blades: BLADES, th: 0.032, q: far ? 0.3 : 0.45 });
    f.blade.dispose();
    bone.push(toRing(f.ring));
    const wreath = pathArc([0, AXIS, RING_Z + 0.09], RING_R * 1.13, -Math.PI / 2 + 0.5, Math.PI * 1.5 - 0.5, 30, 'z');
    if (far) bone.push(sweep(wreath, 0.1, { radial: 5, nseg: 26, knot: 0.4, q: 1 }));
    else {
      bone.push(vertebralArch(wreath, { q: 0.36, pitch: 0.61, vert: { r: 0.125, h: 0.15, proc: 0.26, trans: 0.12, artic: false }, back: [0, 0, 1] }));
      chitin.push(sweep(wreath, 0.1, { radial: 6, nseg: 22 }));
    }
    for (const s of [-1, 1]) {
      const a = at(RING_R * 1.13, -Math.PI / 2 + s * 0.55, RING_Z + 0.09), foot = [s * 0.72, 0, RING_Z + 0.02];
      bone.push(longBone(a, [foot[0], 0.1, foot[2]], { q: qb, r: 0.055, seed: 6 + s }), rootFlare(foot, [0, 1, 0], 0.07, { q: far ? q : 0.7, seed: 11 + s, spread: 2.1, h: 0.2, roots: 2 }));
    }
    // ---- the gullet: ribbed, swelling behind the ring, then a neck that turns down into the floor
    const throat = [[0, AXIS, RING_Z + 0.02], [0, AXIS, 0.85], [0, AXIS - 0.02, 1.25], [0, AXIS - 0.24, 1.52], [0, 0.42, 1.6], [0, -0.06, 1.6]];
    const bore = (t) => 1.03 - 0.03 * t - 0.62 * Math.pow(c01((t - 0.36) / 0.4), 1.5) * (1 - 0.12 * c01((t - 0.76) / 0.24));
    chitin.push(far ? sweep(throat, bore, { radial: 9, nseg: 12, q: 1 }) : ribTube(throat, bore, { q: 0.5, ribs: 4, ribAmp: 0.055, ribSharp: 4, radial: 22 }));
    // (two cords ride along it)
    if (!far) for (const s of [-1, 1]) chitin.push(sweep([at(1.1, Math.PI / 2 + s * 0.9, RING_Z + 0.12), at(1.12, Math.PI / 2 + s * 0.75, 0.9), at(0.9, Math.PI / 2 + s * 0.6, 1.4), [s * 0.34, 0.5, 1.6], [s * 0.4, 0, 1.68]], 0.04, { radial: 5, nseg: 14, knot: 0.3, q: 1 }));
    // ---- the ribs: a chest grown round the car, each rooted between two vertebrae of the wreath; dark webs hold them near the root
    const cage = RIBS.map(ribPath);
    RIBS.forEach((r, i) => {
      bone.push(sweep(cage[i], (t) => r[3] * (0.8 + 0.55 * Math.exp(-((t / 0.07) ** 2)) + 0.2 * Math.sin(Math.PI * Math.min(1, t * 1.3)) - 0.72 * t * t * t), { radial: far ? 4 : 7, nseg: far ? 5 : 11, cap: true, q: 1, knot: far ? 0 : 0.25, up: [Math.cos(r[0]), Math.sin(r[0]), 0], profile: (u) => [Math.cos(u) * (1 + 0.35 * Math.pow(Math.max(0, Math.cos(u)), 5)), 0.72 * Math.sin(u)], aK: i }));
      if (!far) chitin.push(tendonWrap(cage[i], 0.04, 0.12, r[3] * 0.9, { q: 0.4, turns: 1.5, a0: i }));
    });
    if (!far) for (let i = 1; i < 5; i++) chitin.push(webbing(cage[i].slice(0, 4), cage[i + 1].slice(0, 4), { q: 0.7, nu: 9, nv: 4, sag: 0.12, sagDir: [Math.cos(RIBS[i][0] + 0.25) * -0.45, Math.sin(RIBS[i][0] + 0.25) * -0.45, 0.9], ties: 2 }));
    // ---- the cradle: two rails under the runners on three knuckled sleepers; the car's weight is seen to rest on something
    for (const s of [-1, 1]) bone.push(sweep([[s * 0.26, 0.2, -0.78], [s * 0.26, 0.15, -0.62], [s * 0.26, 0.15, 0], [s * 0.26, 0.17, RING_Z]], (t) => 0.036 - 0.012 * Math.pow(Math.abs(2 * t - 1), 5), { radial: 5, nseg: far ? 5 : 12, cap: true, knot: far ? 0 : 0.3, q: 1 }));
    // (and a dark tongue under them, over the anchor block)
    chitin.push(sweep([[0, 0.02, -0.66], [0, 0.045, -0.5], [0, 0.045, 0], [0, 0.04, 0.6]], (t) => 0.55 - 0.1 * Math.pow(Math.abs(2 * t - 1), 6), { radial: 8, nseg: far ? 3 : 7, cap: true, q: 1, profile: (u) => [Math.sign(Math.cos(u)) * Math.pow(Math.abs(Math.cos(u)), 0.4), 0.075 * Math.sign(Math.sin(u)) * Math.pow(Math.abs(Math.sin(u)), 0.5)], up: [1, 0, 0] }));
    for (const z of far ? [-0.35] : [-0.56, -0.18, 0.2]) bone.push(ribBand([[-0.5, 0.0, z], [-0.27, 0.11, z], [0, 0.07, z], [0.27, 0.11, z], [0.5, 0.0, z]], 0.045, { q: far ? 0.3 : 0.6, segs: 12, tip: 1, head: 1, keel: 0, up: [0, 1, 0] }));
    // ---- the pillar: two long bones out of one root, knuckled, the switchboard's plate and the wheels' yoke between them
    const root = [PILLAR + 0.02, 0, RING_Z - 0.04], crown = [PILLAR + 0.05, 1.72, RING_Z - 0.02], knee = [PILLAR + 0.1, 0.62, RING_Z - 0.02];
    bone.push(rootFlare(root, [0, 1, 0], 0.075, { q: far ? q : 0.7, seed: 31, spread: 1.9, h: 0.26, roots: 4 }), longBone([root[0], 0.12, root[2]], knee, { q: qb, r: 0.048, seed: 8 }),
      longBone(knee, crown, { q: qb, r: 0.042, seed: 12 }), boneKnot(knee, 0.075, { q: far ? 0.3 : 0.6, seed: 3 }), boneKnot(crown, 0.066, { q: far ? 0.3 : 0.6, seed: 4 }),
      ribBand([crown, [PILLAR - 0.12, 1.86, RING_Z], at(RING_R * 1.14, 0.62, RING_Z + 0.06)], 0.034, { q: far ? 0.35 : 0.6, tip: 0.8, up: [0, 0, 1] }));
    // the board: a dished plate in a rim of bone (its lines are the panel's), leaned back to a standing eye
    const plate = (g) => g.rotateX(-Math.PI / 2 + 0.16).translate(...BOARD);
    chitin.push(plate(latheX([[0, 0.004], [0.14, 0.002], [0.185, 0.02], [0.2, 0.0], [0.17, -0.05], [0, -0.07]], { q: far ? 0.4 : 0.8, seg: 18 }).scale(0.95, 1, 1.2)));
    bone.push(plate(sweep(pathArc([0, 0.018, 0], 0.196, 0, TAU, 24), 0.018, { closed: true, radial: 5, nseg: far ? 10 : 30, knot: far ? 0 : 0.4, q: 1 }).scale(0.95, 1, 1.2)));
    // (the map on it: the four mouths of the tube and the way between them)
    if (!far) for (const m of [[[-0.1, 0.03, 0.12], [-0.03, 0.03, 0.05], [0.02, 0.03, 0.0], [0.0, 0.03, -0.14]], [[0.02, 0.03, 0], [0.08, 0.03, 0.04], [0.11, 0.03, 0.11]], [[-0.03, 0.03, 0.05], [-0.1, 0.03, 0.0], [-0.12, 0.03, -0.07]]]) glow.push(plate(sweep(m, (t) => 0.003 + 0.004 * (t > 0.9 ? 1 : 0), { radial: 3, nseg: 5, q: 1 })));
    // the wheels: three valves, each on its stem from the pillar
    WHEELS.forEach(([x, y], i) => {
      const r = 0.085 - 0.008 * i;
      bone.push(sweep(pathArc([x, y, WHEEL_Z], r, 0, TAU, 18, 'z'), 0.014, { closed: true, radial: far ? 3 : 4, nseg: far ? 8 : 15, q: 1 }));
      if (far) return;
      bone.push(sweep([[x, y, WHEEL_Z - 0.02], [x + 0.01, y + 0.01, WHEEL_Z + 0.1], [knee[0] - 0.02, y + 0.03, knee[2]]], 0.018, { radial: 5, nseg: 7, knot: 0.4, cap: true, q: 1 }));
      for (let k = 0; k < 3; k++) { const a = k / 3 * TAU + i; bone.push(ribBand([[x, y, WHEEL_Z], [x + Math.cos(a + 0.25) * r * 0.6, y + Math.sin(a + 0.25) * r * 0.6, WHEEL_Z - 0.008], [x + Math.cos(a) * r, y + Math.sin(a) * r, WHEEL_Z]], 0.011, { q: 0.4, segs: 8, keel: 0, up: [0, 0, 1], tip: 0.7 })); }
    });
    // three hoses from the wheels' stems down into the root and to the ring's flank
    if (!far) for (let i = 0; i < 3; i++) chitin.push(sweep([[WHEELS[i][0], WHEELS[i][1], RING_Z - 0.1], [PILLAR - 0.12 + 0.13 * i, 0.5, RING_Z - 0.12 + 0.03 * i], [PILLAR - 0.16 + 0.12 * i, 0.22, RING_Z - 0.1], [PILLAR - 0.24 + 0.17 * i, 0, RING_Z - 0.06]], 0.021, { radial: 5, nseg: 8, knot: 0.25, q: 1 }));
    // ---- the brow over the ring that carries the wheels' order: a crest of bone round a dark strip
    const brow = [[-0.42, WORD_Y - 0.1, WORD_Z + 0.06], [-0.27, WORD_Y + 0.1, WORD_Z], [0, WORD_Y + 0.15, WORD_Z - 0.02], [0.27, WORD_Y + 0.1, WORD_Z], [0.42, WORD_Y - 0.1, WORD_Z + 0.06]];
    bone.push(ribBand(brow, 0.036, { q: far ? 0.35 : 0.7, segs: 16, tip: 1, head: 1, up: [0, 0, 1] }));
    chitin.push(sweep([[-0.33, WORD_Y, WORD_Z + 0.055], [0, WORD_Y + 0.02, WORD_Z + 0.045], [0.33, WORD_Y, WORD_Z + 0.055]], 0.1, { radial: 8, nseg: far ? 3 : 8, cap: true, q: 1, profile: (u) => [0.34 * Math.cos(u), Math.sin(u)], up: [0, 1, 0] }));
    if (!far) for (const s of [-1, 1]) bone.push(boneKnot([s * 0.42, WORD_Y - 0.1, WORD_Z + 0.07], 0.055, { q: 0.5, seed: 50 + s }));
    // the pressure's groove: a thread of the hive's light in the ring's outer lip
    if (!far) glow.push(sweep(pathArc([0, AXIS, RING_Z - 0.052], RING_R * 1.09, 0.72, TAU - 0.95, 40, 'z'), 0.0045, { radial: 3, nseg: 44, q: 1 }));
    // (and a slit between every two vertebrae of the wreath)
    if (!far) for (let i = 0; i < 11; i++) { const a = -0.62 + i / 10 * (Math.PI + 1.24); glow.push(sweep([at(RING_R * 1.18, a, RING_Z - 0.02), at(RING_R * 1.24, a + 0.03, RING_Z + 0.05), at(RING_R * 1.24, a + 0.05, RING_Z + 0.14)], 0.0065, { radial: 3, nseg: 2, q: 1 })); }

    // ---- the car (its own parts: it moves). A blunt carrier, its hull one piece with a muzzle of ribs
    const c = capsule({ q: far ? 0.35 : 0.55, len: CAR_LEN, hatch: HATCH, hatchA: HATCH_A, seatZ: 0.2 });
    const shell = [c.shell, c.pad], frame = [c.frame];
    if (!far) {
      // the muzzle: nine tapering ridges that turn as they close on a puckered boss (the hull there is capsule()'s superellipse:
      // r = R (1 - e^4)^(1/4)), and two dark lips between
      const L = CAR_LEN / 2, on = (a, e, o) => { const r = 0.85 * Math.pow(1 - e * e * e * e, 0.25) + o * (1 - e * 0.5); return [Math.cos(a) * r, 0.85 + Math.sin(a) * r, -L * e - o * 0.7]; };
      const face = (a, r, o) => [Math.cos(a) * r, 0.85 + Math.sin(a) * r, -L * Math.pow(1 - Math.pow(r / 0.85, 4), 0.25) - o];
      for (let i = 0; i < 9; i++) {
        const a = Math.PI / 2 + i / 9 * TAU, t = 0.42;
        frame.push(sweep([on(a - t * 1.1, 0.7, -0.02), on(a - t, 0.82, 0.014), face(a - t * 0.7, 0.66, 0.02), face(a - t * 0.3, 0.42, 0.03), face(a + 0.2, 0.17, 0.045)], (u) => 0.012 + 0.05 * Math.sin(Math.PI * Math.min(1, 0.12 + u * 0.88)) * (1 - 0.35 * u), { radial: 5, nseg: 7, cap: true, q: 1, knot: 0.35, profile: (u) => [0.8 * Math.cos(u), Math.sin(u)] }));
      }
      for (const [r, th] of [[0.56, 0.03], [0.3, 0.034]]) shell.push(sweep(pathArc([0, 0.85, -L * Math.pow(1 - Math.pow(r / 0.85, 4), 0.25)], r, 0, TAU, 24, 'z'), th, { closed: true, radial: 4, nseg: 22, q: 1 }));
      frame.push(latheX([[0, -0.012], [0.045, 0.02], [0.09, 0.03], [0.12, 0.012], [0.13, -0.03]], { seg: 11, q: 1 }).rotateX(-Math.PI / 2).translate(0, 0.85, -L - 0.012));
    }
    // the handle the Keepers take, on the hull before the opening
    const hatch = [c.hatch];
    if (!far) for (const z of [-0.3, 0.02, 0.32]) hatch.push(ribBand(pathArc([0, 0, z], 0.885, -HATCH_A * 0.8, HATCH_A * 0.8, 10, 'z'), 0.02, { q: 0.5, segs: 10, tip: 0.8, head: 1, up: [0, 0, 1] }));
    // ---- the goods that ride instead of her: three ribbed crates lashed on the seat's place
    const crate = (x, y, z, w, h, d, r) => mergeX([box(w, h, d), ...[-0.3, 0, 0.3].map((u) => box(w + 0.02, 0.025, d + 0.02).translate(0, u * h, 0))].map((g) => (g.index ? g : g))).rotateY(r).translate(x, y, z);
    const out = { base: { bone, chitin, glow }, car: { chitin: shell, bone: far ? [] : frame }, hatch: { chitin: hatch } };
    if (!far) out.goods = { resin: [crate(0.02, 0.52, 0.22, 0.46, 0.3, 0.4, 0.1), crate(0.05, 0.47, -0.26, 0.38, 0.22, 0.36, -0.16), crate(-0.01, 0.78, 0.18, 0.36, 0.2, 0.32, 0.3)] };
    else { for (const g of frame) g.dispose(); }
    if (variant === 'm') for (const p in out) for (const m in out[p]) out[p][m].forEach(mirror);
    return out;
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.mx = dev.kv === 'throatway:m' ? -1 : 1;
    // the car: its origin on the tube's axis at its nose, so that the throat squeezes it toward its nose
    v.car = new THREE.Group(); v.car.position.set(0, AXIS, NOSE); v.grp.add(v.car);
    v.hull = new THREE.Group(); v.hull.position.set(0, -0.85, CAR_LEN / 2); v.car.add(v.hull);
    D._static(dev, v, 'car', v.hull);
    v.hatch = new THREE.Group(); v.hatch.position.set(0, 0, CAR_LEN / 2); v.car.add(v.hatch);
    D._static(dev, v, 'hatch', v.hatch);
    v.goods = new THREE.Group(); v.goods.position.set(0, -AXIS, -NOSE); v.car.add(v.goods);
    D._static(dev, v, 'goods', v.goods);
    // the iris
    v.irisG = new THREE.Group(); v.irisG.position.set(0, AXIS, RING_Z); v.irisG.rotation.x = -Math.PI / 2; near.add(v.irisG);
    v.blades = D._inst(S.g.throatwayBlade, S.m.chitin, dev.u, BLADES, v.irisG);
    // the order of the wheels: three glyphs, steady (a clue must read)
    v.word = [0, 0, 0]; v.clue = { uColor: dev.u.uGlowC, uI: 0, uCells: 3, uTw: 0 };
    v.marks = []; for (let i = 0; i < 3; i++) v.marks.push(glyphWord('order:wheels:' + i)[0]);
    if (new Set(v.marks).size < 3) v.marks = v.marks.map((x, i) => GLYPH_NUM0 + i + 1);
    setWord(v.clue, v.word);
    v.sign = D._mesh(S.g.quad, S.m.glyph, v.clue, near);
    v.sign.position.set(0, WORD_Y, WORD_Z - 0.012); v.sign.rotation.set(-0.06, Math.PI, 0, 'YXZ'); v.sign.scale.set(0.45, 0.15, 1);
    // the breath from the ring's seam: seen when it bleeds and when an arrival is aired
    v.breathDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.breath = D._mesh(S.g.quad, S.m.haze, v.breathDv, near);
    v.breath.position.set(v.mx * 0.7, 0.5, RING_Z - 0.4); v.breath.rotation.set(0, Math.PI, 0); v.breath.scale.set(0.9, 0.8, 1); v.breath.renderOrder = 10; v.breath.visible = false;
    // eased values (made as fractions). at: 0.0 the car stands here .. 1 swallowed; hat: the hatch, open 1; ir: the iris
    v.s = { at: 0.0001, hat: 0.999, ir: 0.96, laid: -1.5, away: 0.001, shake: 0.001, gulp: 0.001, puff: 0.001 };
    v.dock = -1; v.who = 0; v.code = -1; v.first = true; v.heard = 0; v.cue = 0;
  },

  frame(D, dev, v, f) {
    // live: 0 stopped or without power - what the station does of itself goes by `run`, its lights by `lit`. (The car goes by
    // the tube's breath, not by the deck's power: where the server says it is.) Values are stored in branches, never chosen
    const st = dev.st, s = v.s, dt = f.dt, dock = st.dock | 0, who = st.who | 0, irq = k01(st.ir), pn = k01(st.pn);
    const live = st.on !== false ? k01(dev.pw * 5) : 0, run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK, bled = st.bleed ? 1 : 0;
    // 1. is a car here? The tube took one: the cradle is bare till its fellow comes up (6 s); one is on its way here: bare till
    //    the iris draws wide for it
    if (v.dock > 0 && dock === 0 && who !== 1 && v.who === 1) { s.away = 6.001; v.cue = 1; }
    if (dock > 0) s.away = 0.001; else if (s.away > 0.001) { s.away -= dt; if (s.away < 0.001) s.away = 0.001; }
    v.dock = dock; v.who = who;
    const coming = dock === 0 && who === 1, here = coming ? irq > 0.98 : s.away <= 0.001;
    if (v.first) { if (here) s.at = 0.001; else s.at = 0.999; v.first = false; }
    // the hatch: shut on her, open for the next; a car only moves with its hatch shut
    if (!here || s.at > 0.03 || dock === 1) s.hat -= s.hat * (1 - Math.exp(-dt * 1.5)); else s.hat += (1 - s.hat) * (1 - Math.exp(-dt * 2.2));
    if (here) { s.at -= dt * 0.6; if (s.at < 0.0001) s.at = 0.0001; }
    else if (s.hat < 0.06) { s.at += dt * 0.85; if (s.at > 0.9999) s.at = 0.9999; }
    // 2. the car in the throat: the ring clenches it as it goes (its nose the fixed end), and it shudders under a bleed
    const k = s.at * s.at * (3 - 2 * s.at);
    v.car.position.z = NOSE + (RING_Z + 0.16 - NOSE) * k; v.car.position.x = v.mx * bled * run * 0.006 * Math.sin(f.t * 23);
    v.car.scale.x = 1 - 0.24 * k; v.car.scale.y = 1 - 0.24 * k; v.car.scale.z = 1 - 0.46 * k;
    v.car.visible = s.at < 0.985;
    v.hatch.rotation.z = v.mx * SLIDE * s.hat;
    v.goods.visible = who === 2 && s.at < 0.5;
    // 3. the groove's light: the pressure
    pulseStep(dev, 0.3, f);
    v.gdv.uI += glowStep((0.12 + 0.75 * pn) * (0.86 + 0.14 * live * Math.sin(dev.ph)) * (1 - 0.5 * bled) * lit - v.gdv.uI);
    if (!f.full) return;
    // 4. the iris: wide round a car, else as the station holds it; it breathes a little
    if (s.at < 0.93) s.ir += (1 - s.ir) * (1 - Math.exp(-dt * 6));
    else s.ir += (irq * 0.92 + 0.02 * run * Math.sin(dev.ph) - s.ir) * (1 - Math.exp(-dt * 2.2));
    if (Math.abs(s.ir - s.laid) > 0.002) { s.laid = s.ir; layBlades(v.blades, s.ir); }
    // 5. the order of the wheels, dark while the station is locked; the glyphs change in the dark
    const w = st.clue ? st.clue.wheels : null, code = Array.isArray(w) && w.length > 2 ? (w[0] | 0) * 100 + (w[1] | 0) * 10 + (w[2] | 0) : -1;
    if (v.code !== code && code >= 0 && v.clue.uI < 0.02) {
      v.code = code; for (let i = 0; i < 3; i++) v.word[i] = v.marks[Math.abs(w[i] | 0) % 3];
      setWord(v.clue, v.word);
    }
    v.clue.uI += glowStep((code >= 0 && v.code === code && !st.lock ? 1.35 : 0) * lit - v.clue.uI);
    // 6. the breath
    if (bled) s.puff += (0.55 - s.puff) * (1 - Math.exp(-dt * 2));
    else if (coming ? irq > 0.98 : dock === 1 && irq > 0.7) s.puff += (0.42 - s.puff) * (1 - Math.exp(-dt * 2));
    else s.puff -= s.puff * (1 - Math.exp(-dt * 2));
    v.breathDv.uI += glowStep(s.puff * (0.7 + 0.3 * live * Math.sin(dev.ph * 2)) * lit - v.breathDv.uI);
    v.breath.visible = v.breathDv.uI > 0.01 && who !== 2;
    v.breath.scale.x = 0.7 + 0.5 * s.puff; v.breath.position.y = 0.45 + 0.05 * run * Math.sin(dev.ph);
  },
};
const MIRRORED = {
  pick: KIND.pick.map((b) => [-b[3], b[1], b[2], -b[0], b[4], b[5]]),
  service: Object.fromEntries(Object.entries(KIND.service).map(([k, r]) => [k, [r[0], [-r[1][0], r[1][1], r[1][2]], ...r.slice(2)]])),
};
export default KIND;

// its voice: the tube's draught, low and wide, that falls with the pressure and rises as a car goes by; the hatch's rails
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 36 + dev.seed % 4; o2.type = 'triangle'; o2.frequency.value = 54.5 + dev.seed % 3;
    lp.type = 'lowpass'; lp.frequency.value = 130;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, lp, nodes: [o, o2, lp, gain] };
  }
  const s = v ? v.s : null, go = s ? (s.at > 0.02 && s.at < 0.98 ? 1 : 0) : 0, pn = k01(dev.st.pn);
  dev.snd.gain.gain.setTargetAtTime((0.02 + 0.03 * pn + 0.05 * go) * k, c.currentTime, 0.3);
  dev.snd.lp.frequency.setTargetAtTime(110 + 160 * go + 40 * pn, c.currentTime, 0.2);
  if (!s) return;
  const e = au.vol.effects;
  // a click a rib as the hatch slides
  const rib = Math.floor(s.hat * 7);
  if (rib !== v.heard) { v.heard = rib; if (e > 0.01) au._burst(520, 0.05, 0.05 * k / e, 5); }
  if (v.cue) { v.cue = 0; if (e > 0.01) au._burst(90, 0.5, 0.16 * k / e, 1.2); }
}

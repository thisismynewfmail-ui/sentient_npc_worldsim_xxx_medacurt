// kind_carillon.js - the Calling Carillon: one spine climbs out of a black root bulb in the middle of the Bell-Well, bends
// once and opens over the visitor's head into a crown of ribs. The ribs grip a ring of vertebrae; from the ring hang sixteen
// bone tubes, each longer than the last, so that their mouths wind down round the spine like a stair. A knuckled arm walks
// round the spine under the crown and strikes them; what it strikes is pinned on the drum at the spine's foot, and a bundle
// of tendons carries the drum's pull up the back of the spine to the arm.
//
// What moves is what is so: the drum creeps while the deck has power and turns a sixteenth at each stroke; a stroke runs up
// the tendon as light, the arm goes to the tube that rings, the tube swings and the glyph on it burns and fades; muffled
// tubes are bound in dark sinew and stay dark; a wedge stands in the arm's collar and the arm shakes against it; a
// scrambled drum has thrown its pins.
//
// Device frame, metres: y up from the anchor's floor, +z toward the stand; the ring's middle is at (0, 6, -0.5) (tile.g.c).
import * as THREE from 'three';
import { sweep, latheX, spineColumn, ribBand, boneKnot, tendonWrap, webbing, glyphBand, mergeX, withAttr,
  pathArc, seeded, rawCol, c01, FLAT } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// the tubes, the ring's radius and height, the well's middle. The ring is an oval: the galleries' rails stand 2 m from that
// middle on either hand but only 1.5 m before and behind it (hive2/deck1.py: the open middle), and nothing here may touch them
const N = 16, RING = 1.64, OVAL = 0.76, YR = 6.0, CZ = -0.5;
const TOP = 5.66;                                                // where a tube's head hangs (its pivot is the ring)
const DRUM = [0, 1.36, 0.08], DRUM_R = 0.2, DRUM_L = 1.12;       // the score-drum's axle (along x)
const HUB_Y = 5.36, L1 = 0.74, L2 = 0.7, HUB_R = 0.2;            // the striker's collar on the spine; its two bones
const STRIKE = 0.45, LEAD = 0.14;                                // fx.js sounds a stroke every 0.45 s; the hammer falls this much after
const B_DRUM = 16, B_LOOSE = 17, B_ARM = 18, B_FORE = 19, B_HAND = 20, B_WEDGE = 21, BONES = 24;
const TRUNK = [[0, 0.5, -0.86], [0.12, 1.2, -1.02], [0.26, 2.1, -0.98], [0.14, 3.2, -0.66], [-0.12, 4.3, -0.42], [-0.05, 5.3, -0.46], [0, 6.2, -0.5], [0.02, 6.86, -0.5]];

// tube i: its angle round the ring (0: the stand's side), its length, its bore
const ANG = [], LEN = [], RAD = [];
{ const r = seeded(16); for (let i = 0; i < N; i++) { ANG.push(i / N * TAU + 0.1); LEN.push(1.35 + 2.55 * (i / 15) + (r() - 0.5) * 0.07); RAD.push(0.062 + 0.022 * (i / 15) + (r() - 0.5) * 0.008); } }
const onRing = (a, r, y) => [Math.sin(a) * r, y, CZ + Math.cos(a) * r * OVAL];
const hoop = (r, y) => pathArc([0, y, 0], r, 0, TAU, 28).map((p) => [p[0], y, CZ + p[2] * OVAL]);
const TX = [], TZ = [], TA = [];                                  // where each tube hangs, and its true angle from the middle
for (let i = 0; i < N; i++) { const p = onRing(ANG[i], RING, 0); TX.push(p[0]); TZ.push(p[2]); TA.push(Math.atan2(p[0], p[2] - CZ)); }
const key = (g, k) => { withAttr(g, 'aK', k).attributes.aK.array.fill(k); return g; };      // (every vertex of a piece moves with piece k)

// one bone tube, hung at its place: a long bone hollowed out - two-knuckled head where the tendons hold it, a waist, a shaft
// fluted in three that turns as it goes down, a flared mouth cut aslant; the bore goes up into the dark
function bell(i, q) {
  const L = LEN[i], r = RAD[i], rnd = seeded(40 + i), far = q < 0.7, w = 0.36 + rnd() * 0.3;
  const prof = far ? [[0, 0.04], [r * 1.5, -0.06], [r * 0.85, -L * w], [r * 1.5, -L]]
    : [[0, 0.05], [r * 1.58, -0.05], [r * 1.3, -0.16], [r * 0.98, -0.32], [r * 0.78, -L * w], [r * 0.96, -L + 0.4], [r * 1.16, -L + 0.14], [r * 1.6, -L], [r * 1.05, -L + 0.03], [r * 0.7, -L + 0.3]];
  const g = latheX(prof, { seg: far ? 5 : 9, q: 1 }), p = g.attributes.position, bow = (rnd() - 0.5) * 0.09, ba = rnd() * TAU, cut = 0.7 + rnd() * 0.7, ca = rnd() * TAU, tw = 1.4 + rnd() * 1.4, a0 = rnd() * TAU;
  for (let v = 0; v < p.count; v++) {
    const y = p.getY(v), t = Math.min(1, Math.max(0, -y / L)), s = Math.sin(Math.PI * t) * bow, an = Math.atan2(p.getX(v), p.getZ(v));
    // (the head is a pair of knuckles, the shaft three-sided)
    const k = far ? 1 : t < 0.12 ? 1 + 0.3 * Math.cos(2 * (an - a0)) : 1 + 0.17 * Math.cos(3 * (an - a0 - t * tw)), x = p.getX(v) * k, z = p.getZ(v) * k;
    p.setXYZ(v, x + Math.cos(ba) * s, y + (t > 0.93 ? cut * (x * Math.cos(ca) + z * Math.sin(ca)) : 0), z + Math.sin(ba) * s);
  }
  if (!far) smoothSeam(g, prof.length, 9);
  return key(g.translate(...onRing(ANG[i], RING, TOP)), i);
}
// a lathe's normals made again after its points were moved, the seam's two columns as one
function smoothSeam(g, rows, seg) {
  g.computeVertexNormals();
  const n = g.attributes.normal;
  for (let i = 0; i < rows; i++) {
    const a = i * (seg + 1), b = a + seg, x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = Math.hypot(x, y, z) || 1;
    n.setXYZ(a, x / l, y / l, z / l); n.setXYZ(b, x / l, y / l, z / l);
  }
  return g;
}

// the pins of the drum: twelve rows of sixteen places, a few standing in each; the ones a scrambled drum has thrown are a piece of
// their own (B_LOOSE). Every fourth row is left bare for the three a hand may shift: those are drawn as the hive has them (st.clue)
function pins(q) {
  const rnd = seeded(77), a = [], b = [];
  for (let row = 0; row < 12; row++) for (let c = 0; c < N; c++) {
    if (row % 4 === 1 || rnd() > 0.29) continue;
    const u = row / 12 * TAU + (rnd() - 0.5) * 0.08, x = (c - 7.5) / N * (DRUM_L * 0.86), h = 0.045 + rnd() * 0.02;
    const g = latheX([[0.012, 0], [0.002, h]], { seg: 3, q: 1 }).translate(0, DRUM_R - 0.004, 0).rotateX(u).translate(x, DRUM[1], DRUM[2]);
    (rnd() < 0.4 ? b : a).push(g);
  }
  return [key(mergeX(a), B_DRUM), key(mergeX(b), B_LOOSE)];
}

// what is jointed: made once for every Carillon, under names of our own in D.S.g (the skins and the bands keep their channels)
function shapes(g) {
  if (g.carBone) return;
  const skin = (q) => {
    const far = q < 0.7, bone = [], dark = [];
    for (let i = 0; i < N; i++) {
      bone.push(bell(i, q));
      if (!far) dark.push(key(latheX([[0, 0], [RAD[i] * 0.74, 0.002]], { seg: 7, q: 1 }).translate(...onRing(ANG[i], RING, TOP - LEN[i] + 0.2)), i));
    }
    // the drum: a black barrel between two toothed discs of bone, its pins
    dark.push(key(latheX([[DRUM_R * 0.96, -DRUM_L / 2], [DRUM_R, -DRUM_L * 0.3], [DRUM_R * 0.97, 0], [DRUM_R, DRUM_L * 0.3], [DRUM_R * 0.96, DRUM_L / 2]], { seg: far ? 8 : 18, q: 1 })
      .rotateZ(Math.PI / 2).translate(...DRUM), B_DRUM));
    for (const s of [-1, 1]) {
      bone.push(key(latheX([[0.03, -0.05], [DRUM_R * 0.8, -0.045], [DRUM_R * 1.18, -0.018], [DRUM_R * 1.18, 0.018], [DRUM_R * 0.8, 0.045], [0.03, 0.05]], { seg: far ? 8 : 14, q: 1 })
        .rotateZ(Math.PI / 2).translate(s * DRUM_L / 2, DRUM[1], DRUM[2]), B_DRUM));
      if (far) continue;
      for (let k = 0; k < 6; k++) bone.push(key(ribBand([[0, 0.05, 0], [0, 0.17, 0.045], [0, 0.285, -0.01]], 0.022, { q: 0.4, tip: 0.35, up: [1, 0, 0] })
        .rotateX(k / 6 * TAU + s * 0.12).translate(s * (DRUM_L / 2 + 0.055), DRUM[1], DRUM[2]), B_DRUM));
    }
    if (!far) bone.push(...pins(q));
    // the striker: two lacquered bones along +x from their joints, the knuckles, the hand - a bone crescent in three claws
    const seg = (L, r, k) => key(sweep([[0, 0, 0], [L * 0.5, 0.03, 0.012], [L, 0, 0]], (t) => r * (1.25 - 0.55 * Math.sin(Math.PI * Math.min(1, t * 1.15)) - 0.12 * t), { radial: far ? 5 : 8, nseg: far ? 3 : 8, cap: true, q: 1, profile: FLAT(0.72) }), k);
    dark.push(seg(L1, 0.1, B_ARM), seg(L2, 0.078, B_FORE));
    bone.push(key(boneKnot([0, 0, 0], 0.125, { q: 0.45, seed: 3 }), B_ARM), key(boneKnot([0, 0, 0], 0.1, { q: 0.45, seed: 5 }), B_FORE), // (the hammer: a crescent of bone set across the arm's end, a beak above and one below; its bow strikes)
      key(sweep([[-0.02, 0.29, 0], [0.12, 0.13, 0], [0.165, -0.01, 0], [0.11, -0.16, 0], [-0.05, -0.31, 0]], (t) => 0.004 + 0.084 * Math.pow(Math.sin(Math.PI * t), 0.8), { radial: far ? 4 : 6, nseg: far ? 4 : 8, cap: true, q: 1, profile: FLAT(0.6) }), B_HAND));
    if (!far) {
      for (let k = 0; k < 3; k++) dark.push(key(ribBand([[-0.02, 0, 0], [0.06, 0.1, 0], [0.17, 0.115, 0], [0.24, 0.05, 0]], 0.026, { q: 0.6, tip: 0.3, up: [0, 0, 1] }).rotateX(k / 3 * TAU + 0.4), B_HAND));
      bone.push(key(ribBand([[0.05, 0.07, 0], [L1 * 0.45, 0.135, 0], [L1 * 0.96, 0.08, 0]], 0.024, { q: 0.6, tip: 0.6, up: [0, 0, 1] }), B_ARM), key(ribBand([[0.05, 0.055, 0], [L2 * 0.45, 0.105, 0], [L2 * 0.94, 0.05, 0]], 0.02, { q: 0.6, tip: 0.5, up: [0, 0, 1] }), B_FORE));
      // the wedge: a splitter of old bone driven between the arm and its collar
      bone.push(key(sweep([[0, 0.2, 0], [0, 0.02, 0], [0, -0.22, 0]], (t) => 0.062 * (1 - 0.86 * t), { radial: 5, nseg: 3, cap: true, q: 1, profile: FLAT(0.45) }), B_WEDGE));
    }
    return [mergeX(bone), mergeX(dark)];
  };
  [g.carBone, g.carDark] = skin(1);
  const f = skin(0.45);
  g.carBoneFar = f[0]; f[1].dispose();
  g.carBand = glyphBand(1, 0.24, { seg: 12, cells: 4 });
  g.carBandFar = glyphBand(1, 0.24, { seg: 5, cells: 4, q: 1 });
  g.carWrap = mergeX([0, 1].map((k) => sweep(helix(k * 2.3, k ? -1 : 1), 0.026, { radial: 3, nseg: 15, cap: true, q: 1 })));
  // (with it the lit seam of the collar, past the end of the pull's run)
  const seam = sweep(pathArc([0, HUB_Y + 0.045, CZ], 0.236, 0, TAU, 16), 0.007, { closed: true, radial: 3, nseg: 16, q: 1 });
  seam.attributes.aT.array.fill(5.6);
  g.carNerve = mergeX([sweep(NERVE, 0.015, { radial: 3, nseg: 26, aT: 'metres', q: 1 }), seam]);
  g.carPin = latheX([[0.024, -0.01], [0.021, 0.05], [0.009, 0.082], [0, 0.085]], { seg: 5, q: 1 });
  g.carWeb = mergeX([[0, 1], [3, 4], [5, 6]].map(([a, b], k) => webbing(CROWN[a].slice(0, 4), CROWN[b].slice(0, 4), { nu: 10, nv: 4, sag: 0.16, ties: 3, aK: k })));
}
// a strip of sinew wound down a tube of radius 1, unit pitch (a muffle: scaled to its tube)
function helix(a0, s) { const out = []; for (let i = 0; i <= 22; i++) { const u = i / 22; out.push([Math.cos(a0 + s * u * 5 * TAU / 2) * 0.092, (0.5 - u) * 0.8, Math.sin(a0 + s * u * 5 * TAU / 2) * 0.092]); } return out; }
// the crown's ribs: seven, no two alike, out of the spine's top, over and down on to the ring, their claws past it
const CROWN = [];
{ const r = seeded(9); for (let k = 0; k < 7; k++) { const a = (k + 0.25 + r() * 0.5) / 7 * TAU, h = 0.12 + r() * 0.3, e = 0.06 + r() * 0.12; CROWN.push([onRing(a, 0.06, 6.62), onRing(a + 0.06, 0.62, 6.92 + h), onRing(a + 0.1, 1.24, 6.72 + h * 0.6), onRing(a + 0.06, RING + e, 6.18), onRing(a, RING - 0.03, 5.84)]); } }
// the pull: from the drum's back up the spine to the arm's collar
const NERVE = [[0.3, 1.5, -0.1], [0.34, 1.62, -0.6], [0.44, 2.2, -0.78], [0.32, 3.2, -0.48], [0.05, 4.3, -0.24], [0.08, 5.0, -0.28], [0.1, HUB_Y, -0.34]];

// ---- a piece's matrix written straight into its bone (no vector, no quaternion made): column by column
// (what they are given comes by this, not as arguments: a fraction handed to a function is a new number each time)
const P = new Float64Array(7);
// a turn of P[1] about the level axis at the angle P[0], through (P[2], the ring's height, P[4])
function swing(M) {
  const e = M.elements, a = P[0], t = P[1], px = P[2], py = YR, pz = P[4], x = Math.sin(a), z = Math.cos(a), c = Math.cos(t), s = Math.sin(t), k = 1 - c;
  e[0] = x * x * k + c; e[1] = z * s; e[2] = x * z * k;
  e[4] = -z * s; e[5] = c; e[6] = x * s;
  e[8] = x * z * k; e[9] = -x * s; e[10] = z * z * k + c;
  e[12] = px - (e[0] * px + e[4] * py + e[8] * pz); e[13] = py - (e[1] * px + e[5] * py + e[9] * pz); e[14] = pz - (e[2] * px + e[6] * py + e[10] * pz);
}
// a piece built along +x: its foot at P[2..4], pointing out along the angle P[0] and up by P[1]
function limb(M) {
  const e = M.elements, a = P[0], b = P[1], x = P[2], y = P[3], z = P[4], sa = Math.sin(a), ca = Math.cos(a), sb = Math.sin(b), cb = Math.cos(b);
  e[0] = cb * sa; e[1] = sb; e[2] = cb * ca; e[4] = -sb * sa; e[5] = cb; e[6] = -sb * ca; e[8] = -ca; e[9] = 0; e[10] = sa;
  e[12] = x; e[13] = y; e[14] = z;
}
// a turn of P[0] about the drum's axle, moved along it by P[1]
function roll(M) {
  const e = M.elements, t = P[0], dx = P[1], c = Math.cos(t), s = Math.sin(t);
  e[0] = 1; e[5] = c; e[6] = s; e[9] = -s; e[10] = c;
  e[12] = dx; e[13] = DRUM[1] - (c * DRUM[1] - s * DRUM[2]); e[14] = DRUM[2] - (s * DRUM[1] + c * DRUM[2]);
}
const smooth = (x) => { const u = x < 0 ? 0 : x > 1 ? 1 : x; return u * u * (3 - 2 * u); };
const near = (d) => d - TAU * Math.round(d / TAU);                 // the short way round

const KIND = {
  tier: 'fixture',
  lod: { any: 110 },
  at: [0, 4.2, CZ],
  low: 0, span: 'well',
  far: true, batch: false,
  seats: [], pose: null,
  demo: { st: { on: 1, wedge: 0, muf: 0, scr: 0, call: 3, clue: { drum: [[1, 1, 1, 1, 0, 0], [1, 1, 1, 0, 1, 0], [0, 0, 1, 1, 0, 1]] } }, st2: { on: 0, wedge: 1, muf: 0b0010100000100100, scr: 1, call: 4, clue: { drum: [[1, 0, 1, 1, 0, 0], [0, 1, 1, 0, 1, 0], [0, 1, 0, 1, 0, 1]] } }, occ: 0 },
  reads: ['on', 'wedge', 'muf', 'scr', 'call', 'clue'],
  budget: { draws: 10, drawsFar: 4, tris: 14000 },
  view: [3.75, 9.8, 0.02, 2.75, 0.5], detail: [0, 1.5, 0, 2.3, 2.7, 0.3], cam: [7.5, 2.2, -0.5],
  beacons: [[0, 4.4, CZ, 1.8, 'glow', (d) => 0.5 * d.glowK]],
  pick: [[-0.9, 0, -1.2, 0.9, 1.85, 0.9], [-1.85, 1.9, -2.0, 1.85, 7.0, 1.0]],
  service: { restart: ['lever', [0.62, 1.3, 0.3]], unjam: ['lever', [0.62, 1.3, 0.3]], tune: ['tap', [-0.3, 1.42, 0.3]], call: ['tap', [0, 1.5, 0.3]], score: ['read', [0, 1.4, 0.32]], _: ['probe', [-0.5, 1.2, 0.36], 'wand'] },
  sound: { r: 26, fn: 'carillon' },
  // (its middle is the peal's, over the anchor: the server's own point when the tile carries it)
  atOf(dev, out) {
    const c = dev.g && dev.g.c;
    if (Array.isArray(c) && c.length >= 3 && Number.isFinite(c[0]) && Number.isFinite(c[1]) && Number.isFinite(c[2])) out.set(dev.pos[0] + c[0], dev.pos[1] + c[1] - 1.8, dev.pos[2] + c[2]);
  },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], rnd = seeded(4);
    // the root bulb: a folded black bell over the anchor (its block, a metre cube, stands inside), its lip on the floor; the
    // spine grows out of its back
    // (in nine folds that run together under the drum)
    const BP = far ? [[1.2, 0], [0.96, 0.26], [0.82, 1.0], [0, 1.1]] : [[1.34, 0], [1.1, 0.09], [0.97, 0.26], [0.89, 0.5], [0.85, 0.78], [0.83, 1.01], [0.58, 1.08], [0, 1.1]], bs = far ? 9 : 36;
    const bulb = latheX(BP, { seg: bs, q: 1 }), bp = bulb.attributes.position;
    for (let i = 0; i < bp.count && !far; i++) {
      const x = bp.getX(i), z = bp.getZ(i), y = bp.getY(i), an = Math.atan2(x, z), k = 1 + 0.15 * Math.cos(an * 9 + 0.4) * (1 - 0.8 * y) + 0.03 * Math.cos(an * 2 + 1);
      bp.setXYZ(i, x * k, y, z * k);
    }
    if (far) chitin.push(bulb);
    else {                                                 // (its skin is sinew, the strands running down it into the roots)
      const uv = bulb.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i) * 0.12, uv.getX(i) * 1.3);
      sinew.push(smoothSeam(bulb, BP.length, bs));
    }
    // seven roots over the floor, three of them forked bones that hold the bulb: thick at the lip, a claw at the end
    for (let k = 0; k < 7; k++) {
      const a = (k + 0.2 + rnd() * 0.6) / 7 * TAU, R = 1.5 + rnd() * 0.42, sw = (rnd() - 0.5) * 0.5, at = (r, y, d = 0) => [Math.sin(a + sw * d) * r, y, Math.cos(a + sw * d) * r];
      const up = k % 2 ? 1 : 0.72 + rnd() * 0.16;
      bone.push(ribBand([at(0.6, 0.72 * up), at(0.84, 0.88 * up), at(0.96, 0.62 * up), at(1.07, 0.28), at(1.26, 0.09, 0.5), at(R, 0.0, 1)], 0.084 + rnd() * 0.03, { q: far ? 0.45 : 0.5, tip: 0.3, up: [0, 1, 0], keelSide: 1 }));
      if (!far) chitin.push(sweep([at(1.04, 0.14, 0.8), at(1.24, 0.07, 1.4), at(R * 0.96, 0.0, 2.3)], (t) => 0.07 * (1 - 0.8 * t), { radial: 4, nseg: 3, q: 1 }));
    }
    // the spine
    if (far) bone.push(sweep(TRUNK, (t) => 0.17 - 0.07 * t, { radial: 5, nseg: 11, knot: 0.4, q: 1 }));
    else {
      // (its lower half, where one stands before it, whole vertebrae; over one's head a body, a pair of wings and a hooked
      // process each, strung on one black cord)
      const col = spineColumn(TRUNK.slice(0, 4), { q: 0.6, pitch: 0.31, scale: (t) => 1.75 - 0.5 * t, vert: { r: 0.125, h: 0.17, proc: 0.2, trans: 0.12, artic: false }, back: [0, 0, -1], discs: 0.8 });
      bone.push(col.bone); if (col.discs) chitin.push(col.discs); sinew.push(col.ligament);
      const up = TRUNK.slice(3), at = new THREE.CatmullRomCurve3(up.map((p) => new THREE.Vector3(...p)));
      chitin.push(sweep(up, (t) => 0.1 - 0.03 * t, { radial: 5, nseg: 9, q: 1 }));
      for (let i = 0; i < 11; i++) {
        const t = (i + 0.55) / 11, k = 1.12 - 0.34 * t, p = at.getPoint(t), d = at.getTangent(t), Q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
        const put = (g) => bone.push(g.applyQuaternion(Q).translate(p.x, p.y, p.z));
        put(latheX([[0.08 * k, -0.1 * k], [0.138 * k, -0.075 * k], [0.1 * k, 0.01], [0.138 * k, 0.09 * k]], { seg: 6, q: 1 }));
        put(sweep([[-0.27 * k, -0.05, -0.1 * k], [-0.12 * k, 0.03, 0.02], [0.12 * k, 0.03, 0.02], [0.25 * k, -0.07, -0.1 * k]], (u) => 0.012 + 0.036 * Math.sin(Math.PI * u), { radial: 3, nseg: 4, q: 1 }));
        put(sweep([[0, 0, -0.08 * k], [0, -0.02, -0.24 * k], [0, -0.16 * k, -0.36 * k]], (u) => 0.042 * (1 - 0.85 * u), { radial: 3, nseg: 2, q: 1 }));
      }
    }
    bone.push(boneKnot([0, 0.62, -0.84], 0.3, { q: far ? 0.45 : 0.75, seed: 12, sx: 1.2 }), boneKnot([0, 6.66, CZ], 0.19, { q: far ? 0.45 : 0.75, seed: 14 }));
    // the crown, the ring of vertebrae it grips, a black hoop under it
    CROWN.forEach((p, k) => {
      bone.push(ribBand(k === 4 ? p.slice(0, 4) : p, 0.058 + (k % 3) * 0.008, { q: far ? 0.45 : 0.62, tip: 0.4, up: [0, 1, 0], keelSide: 1, twist: 0.5, segs: 9, aK: k }));
      if (!far && (k === 1 || k === 4)) sinew.push(tendonWrap(p, 0.7, 0.86, 0.05, { q: 0.45, turns: 2, a0: k }));
    });
    bone.push(sweep(hoop(RING, YR), (t) => 0.052 + 0.012 * Math.sin(t * 5 * TAU) * Math.sin(t * TAU), { closed: true, radial: 4, nseg: far ? 16 : 32, q: 1 }));
    if (!far) {
      // (sixteen vertebrae, one over each gap: a body threaded on the ring, a hooked process out over the well)
      for (let i = 0; i < N; i++) {
        const a = (ANG[i] + ANG[(i + 1) % N] + (i === 15 ? TAU : 0)) / 2 + (rnd() - 0.5) * 0.05, k = 0.85 + rnd() * 0.35;
        bone.push(latheX([[0.108 * k, -0.08 * k], [0.074 * k, 0], [0.108 * k, 0.08 * k]], { seg: 5, q: 1 }).rotateZ(Math.PI / 2).rotateY(Math.atan2(OVAL * Math.sin(a), Math.cos(a))).translate(...onRing(a, RING, YR)));
        const h = 0.13 + rnd() * 0.13;
        bone.push(sweep([onRing(a, RING + 0.05, YR + 0.05), onRing(a, RING + 0.1, YR + 0.06 + h), onRing(a, RING + 0.2, YR + 0.07 + h * 1.1)], (t) => 0.036 * (1 - 0.85 * t), { radial: 3, nseg: 3, q: 1 }));
      }
      chitin.push(sweep(hoop(RING - 0.07, YR - 0.085), 0.036, { closed: true, radial: 3, nseg: 24, q: 1 }));
      // what the tubes hang by: two strands each, crossed, one of the sixteen frayed and bound again
      for (let i = 0; i < N; i++) for (const s of [-1, 1]) {
        const a = ANG[i]; sinew.push(sweep([onRing(a + s * 0.05, RING + 0.02, YR - 0.02), onRing(a - s * 0.012, RING, (YR + TOP) / 2 + 0.03), onRing(a + s * 0.02, RING + s * 0.02, TOP - 0.05)], i === 5 ? 0.022 : 0.014, { radial: 3, nseg: 2, q: 1 }));
      }
    }
    // the drum's cradle: two horns out of the bulb that hold its axle, the score's reading comb behind it, a trough before it
    for (const s of [-1, 1]) {
      const x = s * (DRUM_L / 2 + 0.13);
      bone.push(ribBand([[s * 0.6, 0.74, 0.02], [x + s * 0.21, 0.98, 0.14], [x + s * 0.06, DRUM[1], DRUM[2] + 0.03], [x - s * 0.02, 1.62 + (s > 0 ? 0.06 : 0), -0.02], [x - s * 0.2, 1.74 + (s > 0 ? 0.1 : 0), -0.14]], 0.078, { q: far ? 0.45 : 0.62, tip: 0.3, up: [0, 0, 1], keelSide: s }), boneKnot([x - s * 0.02, DRUM[1], DRUM[2]], 0.08, { q: 0.45, seed: 20 + s }));
    }
    // (the comb's beam: between the horns, a hook at either end)
    bone.push(sweep([[-0.84, 1.52, -0.02], [-0.66, 1.63, -0.15], [0, 1.67, -0.19], [0.62, 1.69, -0.19], [0.82, 1.6, -0.02]], (t) => 0.006 + 0.036 * Math.pow(Math.sin(Math.PI * t), 0.5), { radial: far ? 4 : 6, nseg: far ? 6 : 14, q: 1 }));
    if (!far) {
      for (let c = 0; c < 8; c++) {                       // the comb: eight reeds that feel the pins, their tendons gathered to the spine
        const x = (c - 3.5) * 0.125;
        bone.push(ribBand([[x, 1.66, -0.17], [x, 1.7, -0.02], [x, DRUM[1] + DRUM_R + 0.045, DRUM[2] - 0.01]], 0.018, { q: 0.45, tip: 0.3, up: [1, 0, 0] }));
        sinew.push(sweep([[x, 1.67, -0.18], [x * 0.7, 1.72, -0.4], [0.26 + x * 0.12, 1.84, -0.66]], 0.0085, { radial: 3, nseg: 3, q: 1 }));
      }
      chitin.push(sweep([[-0.86, 1.12, 0.1], [-0.72, 1.06, 0.44], [-0.24, 1.01, 0.68], [0.24, 1.0, 0.69], [0.72, 1.06, 0.44], [0.86, 1.13, 0.1]], (t) => 0.04 + 0.1 * Math.sin(Math.PI * t), { radial: 6, nseg: 10, cap: true, q: 1, profile: FLAT(0.3), up: [0, 1, 0] }));
      for (let c = 0; c < 7; c++) {                       // (claws over its lip, out of the bulb)
        const x = (c - 3) * 0.2 + (rnd() - 0.5) * 0.04, z = 0.8 - 0.55 * x * x;
        bone.push(ribBand([[x * 0.95, 0.76, z - 0.02], [x, 0.94, z + 0.07], [x * 1.02, 1.11, z + 0.03], [x, 1.2 + (c % 2) * 0.05, z - 0.1]], 0.026, { q: 0.4, tip: 0.2, up: [1, 0, 0] }));
      }
      // the pull's sheath: two strands wound about each other, tied to the spine
      for (const k of [0, 1]) sinew.push(sweep(NERVE.map((p, i) => [p[0] + 0.035 * Math.cos(i * 1.9 + k * Math.PI), p[1], p[2] + 0.035 * Math.sin(i * 1.9 + k * Math.PI)]), 0.028, { radial: 3, nseg: 16, q: 1 }));
      for (let i = 2; i < 6; i++) sinew.push(sweep([[NERVE[i][0] + 0.04, NERVE[i][1], NERVE[i][2] + 0.03], [TRUNK[i][0] + 0.13, NERVE[i][1] + 0.05, NERVE[i][2] - 0.06], [NERVE[i][0] - 0.12, NERVE[i][1] + 0.08, NERVE[i][2] - 0.18]], 0.02, { radial: 3, nseg: 3, q: 1 }));
      // the collar the striker walks on
      chitin.push(latheX([[0.12, -0.12], [0.2, -0.1], [0.235, -0.03], [0.235, 0.03], [0.2, 0.1], [0.12, 0.12]], { seg: 14, q: 1 }).translate(0, HUB_Y, CZ));
    }
    return far ? { base: { bone, chitin } } : { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, G = S.g, nr = D._nearGroup(v, v.grp);
    shapes(G);
    const M = [];
    for (let i = 0; i < BONES; i++) M.push(new THREE.Matrix4());
    v.M = M;
    v.skin = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: dev.u.uGlowI, uFloorY: dev.u.uFloorY, uBones: M };
    const tubes = D._mesh(G.carBone, S.m.mv('bone', 'SKIN'), v.skin, v.grp);
    tubes.frustumCulled = false;
    D._farGeo(v, tubes, G.carBoneFar);
    D._mesh(G.carDark, S.m.mv('chitin', 'SKIN'), v.skin, nr).frustumCulled = false;
    // the glyph on each tube, near its mouth: one draw, each its own sign and its own light
    v.bandDv = { uColor: dev.u.uGlowC, uI: 1, uCells: 4, uTw: 0 };
    v.bands = D._inst(G.carBand, S.m.glyph, v.bandDv, N, v.grp, true);
    v.bands.renderOrder = 10;
    D._farGeo(v, v.bands, G.carBandFar);
    // the drum's three rows a hand may shift, as they stand
    v.pins = D._inst(G.carPin, S.m.bone, dev.u, 18, nr);
    v.pins.position.set(...DRUM);
    v.pins.frustumCulled = false;
    v.clue = null; v.pins.count = 0;
    // a muffle's sinew (drawn only when somebody has bound one)
    v.wraps = D._inst(G.carWrap, S.m.sinew, dev.u, N, nr);
    v.wraps.visible = false;
    // the pull that runs up the tendons, and the webs of the crown
    v.pull = { uColor: dev.u.uGlowC, uI: 0.001, uSpeed: 0.12, uSpacing: 2.2, uWidth: 0.4, uAmp: 0.3, uFront: -5.5, uFrontW: 0.4, uInner: 0.001, uTyped: 0 };
    D._mesh(G.carNerve, S.m.vein, v.pull, nr).renderOrder = 10;
    v.web = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.17, 0.15, 0.12), uAlpha: 0.6, uVeinC: rawCol(0.4, 0.15, 0.1), uVein: 0.6, uInnerC: dev.u.uGlowC, uInner: 0.001, uSeed: dev.seed % 11, uPh: 0.001, uAmp: 0.02, uK: 2 });
    D._mesh(G.carWeb, S.m.mv('membF', 'BREATHE'), v.web, nr).renderOrder = 9;
    // what a frame remembers (all fractions: a field first given a whole number is made anew when it gets a fraction)
    v.tau = new Float64Array(N).fill(99); v.lit = new Float64Array(N); v.seq = new Int8Array(12); v.token = new Uint8Array(N);
    const r = seeded((dev.seed || 1) + 5);
    for (let i = 0; i < N; i++) { v.token[i] = Math.floor(r() * 216); v.lit[i] = 0.05; }
    v.s = { drum: r() * 6.28, turn: 0.01, arm: 0.6 + 0.01, from: 0.61, to: 0.61, out: 0.01, hold: 0.01, clock: 99.5, wedge: 0.01, loose: 0.01, front: 9.5, still: 0.01 };
    v.n = 0; v.k = 0; v.rung = -1; v.muf = -1;
    v.m = new THREE.Matrix4();
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, t = f.t, M = v.M, muf = st.muf | 0, held = st.wedge ? 1 : 0;
    const live = dev.pwK * (st.on === false || st.on === 0 || held ? 0 : 1);
    s.wedge += (held - s.wedge) * (1 - Math.exp(-dt * 9));
    s.loose += ((st.scr ? 1 : 0) - s.loose) * (1 - Math.exp(-dt * 2.5));
    pulseStep(dev, 0.16, f);
    // 1. the peal: the arm goes from tube to tube, the drum turns a sixteenth for each
    s.clock += dt;
    s.front += dt * 11;
    while (v.k < v.n && s.clock >= v.k * STRIKE + LEAD) {
      const i = v.seq[v.k];
      v.tau[i] = s.clock - v.k * STRIKE - LEAD;
      s.turn += TAU / 16; s.front = 0.01; s.from = s.arm;
      v.k++;
      if (v.k < v.n) s.to = ANG[v.seq[v.k]];
      else if (v.n) s.to = ANG[v.seq[0]];                                      // (done: back to where this score begins)
      if (f.full) s.out = 1.0;
    }
    const lead = v.k < v.n ? (s.clock - (v.k ? (v.k - 1) * STRIKE + LEAD : 0)) / (v.k ? STRIKE * 0.72 : LEAD * 0.9) : (s.clock - (v.n - 1) * STRIKE - LEAD - 0.5) / 2.6;
    if (v.n) s.arm = s.from + near(s.to - s.from) * smooth(lead);
    const ring = v.k < v.n ? 1 : 0;
    // (the hammer: out as the stroke falls, back at once; at rest it hangs half folded, listening)
    const fall = v.k < v.n ? 1 - Math.min(1, (v.k * STRIKE + LEAD - s.clock) / 0.1) : 0;
    s.out += ((fall > 0 ? 1 : 0.02) - s.out) * (1 - Math.exp(-dt * (fall > 0 ? 34 : 9)));
    s.hold += ((ring ? 1 : 0.01) - s.hold) * (1 - Math.exp(-dt * 3));
    s.turn += live * 0.03 * dt * (1 - ring);
    s.drum += (s.turn - s.drum) * (1 - Math.exp(-dt * 7));
    const strain = s.wedge * dev.pwK * (0.012 * Math.sin(t * 47) + 0.008 * Math.sin(t * 31.3));
    P[0] = s.drum + strain; P[1] = 0; roll(M[B_DRUM]);
    P[0] = s.drum + strain + 0.34 * s.loose; P[1] = 0.05 * s.loose; roll(M[B_LOOSE]);
    // 2. the arm: its foot walks the collar, two bones to the hammer (law of cosines), stopped half-way by a wedge
    const w0 = s.arm + 0.05 * Math.sin(t * 0.31 + dev.seed) * (1 - s.hold) * (1 - s.wedge) + strain * 1.4, wx = Math.sin(w0), wz = Math.cos(w0) * OVAL, a = Math.atan2(wx, wz);
    const breath = 0.02 * Math.sin(dev.ph) * live;
    const reach = RING * Math.sqrt(wx * wx + wz * wz) - 0.62 + 0.34 * s.out * (1 - s.wedge) + 0.12 * s.wedge + breath, hy = 5.2 - 0.18 * (1 - s.out) + breath;
    const dx = reach - HUB_R, dy = hy - HUB_Y, dd = Math.min(L1 + L2 - 0.01, Math.sqrt(dx * dx + dy * dy));
    const base = Math.atan2(dy, dx), u1 = base + Math.acos(Math.min(1, (L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd)));
    const ex = HUB_R + L1 * Math.cos(u1), ey = HUB_Y + L1 * Math.sin(u1), u2 = Math.atan2(hy - ey, reach - ex);
    const sa = Math.sin(a), ca = Math.cos(a);
    P[0] = a; P[1] = u1; P[2] = sa * HUB_R; P[3] = HUB_Y; P[4] = CZ + ca * HUB_R; limb(M[B_ARM]);
    P[1] = u2; P[2] = sa * ex; P[3] = ey; P[4] = CZ + ca * ex; limb(M[B_FORE]);
    P[1] = 0.35 * (1 - s.out) - 0.15; P[2] = sa * reach; P[3] = hy; P[4] = CZ + ca * reach; limb(M[B_HAND]);
    const wk = s.wedge < 0.02 ? 0 : s.wedge, W = M[B_WEDGE].elements;          // (driven in beside the arm's foot)
    P[0] = a + 0.5; P[1] = 0.3; P[2] = Math.sin(a + 0.45) * 0.27; P[3] = HUB_Y + 0.1 + 0.25 * (1 - s.wedge); P[4] = CZ + Math.cos(a + 0.45) * 0.27; limb(M[B_WEDGE]);
    for (let i = 0; i < 11; i++) W[i] *= wk;
    // 3. the tubes: a slow draught through all of them; a struck one swings and shivers and its sign burns down
    const bc = v.bands.instanceColor.array, bm = v.bands.instanceMatrix.array, day = dev.glowK * (0.42 + 0.12 * live);
    let nw = 0;
    for (let i = 0; i < N; i++) {
      const tau = v.tau[i] += dt, L = LEN[i], hz = 3.13 / Math.sqrt(L + 0.34), off = muf >> i & 1;
      let th = 0.010 * Math.sin(t * 0.63 + i * 0.55 + dev.seed) * (0.55 + 0.45 * Math.sin(t * 0.11 + i));
      if (tau < 6) th += (0.075 / (0.6 + 0.4 * L)) * (off ? 0.4 : 1) * Math.exp(-0.75 * tau) * Math.sin(hz * tau);
      if (tau < 0.5) th += 0.0016 / L * Math.sin(tau * 113) * (1 - tau * 2);
      P[0] = TA[i]; P[1] = th; P[2] = TX[i]; P[4] = TZ[i]; swing(M[i]);
      // its light: a stroke, then two seconds of dusk (the light rule: at most 0.2 a frame either way)
      const want = off ? 0 : Math.min(1, day + (tau < 5 ? dev.glowK * 1.1 * Math.exp(-1.5 * Math.max(0, tau - 0.12)) : 0));
      v.lit[i] += glowStep(want - v.lit[i]);
      bc[i * 3] = v.token[i] / 255; bc[i * 3 + 1] = v.lit[i]; bc[i * 3 + 2] = 1;
      // the band rides on the tube, a hand's breadth over its mouth
      const e = M[i].elements, r = RAD[i] * 1.03 + 0.004, bx = TX[i], by = TOP - L + 0.36, bz = TZ[i], o = i * 16;
      for (let c = 0; c < 3; c++) { const k = c === 1 ? 1 : r; bm[o + c * 4] = e[c * 4] * k; bm[o + c * 4 + 1] = e[c * 4 + 1] * k; bm[o + c * 4 + 2] = e[c * 4 + 2] * k; }
      bm[o + 12] = e[0] * bx + e[4] * by + e[8] * bz + e[12]; bm[o + 13] = e[1] * bx + e[5] * by + e[9] * bz + e[13]; bm[o + 14] = e[2] * bx + e[6] * by + e[10] * bz + e[14];
      bm[o + 15] = 1;
      if (off && f.full) {
        const w = v.wraps.instanceMatrix.array, wy = TOP - L * 0.62, k = RAD[i] * 13.6, o = nw++ * 16;
        for (let c = 0; c < 3; c++) { const kk = c === 1 ? 0.75 + L * 0.2 : k; w[o + c * 4] = e[c * 4] * kk; w[o + c * 4 + 1] = e[c * 4 + 1] * kk; w[o + c * 4 + 2] = e[c * 4 + 2] * kk; }
        w[o + 12] = e[0] * bx + e[4] * wy + e[8] * bz + e[12]; w[o + 13] = e[1] * bx + e[5] * wy + e[9] * bz + e[13]; w[o + 14] = e[2] * bx + e[6] * wy + e[10] * bz + e[14]; w[o + 15] = 1;
      }
    }
    v.bands.instanceMatrix.needsUpdate = true; v.bands.instanceColor.needsUpdate = true;
    if (!f.full) return;
    v.pins.rotation.x = s.drum + strain;
    if (v.clue !== st.clue) this.score(v, st.clue);
    v.wraps.visible = muf !== 0;
    if (muf) { v.wraps.count = nw; v.wraps.instanceMatrix.needsUpdate = true; }
    // 4. the pull: each stroke runs up the tendons; between peals a dim creep
    v.pull.uFront = s.front;
    v.pull.uInner += glowStep((s.front < 6 ? 0.9 * dev.glowK : 0) - v.pull.uInner);
    v.pull.uI += glowStep((0.12 + 0.3 * live + 0.3 * s.hold) * dev.glowK - v.pull.uI);
    v.web.uPh = dev.ph; v.web.uAmp = 0.01 + 0.02 * live;
    v.web.uInner += glowStep((0.3 + 0.45 * s.hold) * dev.glowK - v.web.uInner);
  },

  // the drum's rows set out as the hive pinned them (the clue the panel's lock shows: three rows of six)
  score(v, clue) {
    v.clue = clue;
    const rows = clue && Array.isArray(clue.drum) ? clue.drum : [], a = v.pins.instanceMatrix.array;
    let n = 0;
    for (let i = 0; i < 3; i++) for (let j = 0; j < 6; j++) {
      if (!(Array.isArray(rows[i]) ? rows[i][j] : rows[i * 6 + j])) continue;
      const u = (i * 4 + 1) / 12 * TAU, c = Math.cos(u), q = Math.sin(u), o = n++ * 16;      // (its foot on the drum, its point out)
      a.fill(0, o, o + 16);
      a[o] = 1; a[o + 5] = c; a[o + 6] = q; a[o + 9] = -q; a[o + 10] = c; a[o + 12] = (j - 2.5) / 6 * DRUM_L * 0.86; a[o + 13] = c * DRUM_R * 0.97; a[o + 14] = q * DRUM_R * 0.97; a[o + 15] = 1;
    }
    v.pins.count = n; v.pins.visible = n > 0; v.pins.instanceMatrix.needsUpdate = true;
  },

  // the peal (fx.js has sounded it): the strokes the arm is to go through
  onFx(D, dev, v, m) {
    if (!v || m.kind !== 'hollow_peal' || !Array.isArray(m.seq)) return;
    let n = 0;
    for (let k = 0; k < m.seq.length && n < 12; k++) { const i = Number(m.seq[k]); if (Number.isInteger(i) && i >= 0 && i < N) v.seq[n++] = i; }
    if (!n || dev.st.wedge) return;
    v.n = n; v.k = 0; v.s.clock = 0.001; v.s.from = v.s.arm; v.s.to = ANG[v.seq[0]];
  },
};
export default KIND;

// its voice: the draught in sixteen bores, and what the tubes keep of a peal after the strokes are gone (louder or softer by its
// own `peal` cosmetic: what you alone hear)
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), hum = c.createGain(), o1 = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; hum.gain.value = 0; lp.type = 'lowpass'; lp.frequency.value = 420;
    o1.type = 'triangle'; o1.frequency.value = 98 + dev.seed % 5; o2.type = 'sine'; o2.frequency.value = (98 + dev.seed % 5) * 1.498;
    o1.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o1.start(); o2.start();
    dev.snd = { gain, nodes: [o1, o2, lp, hum, gain] };
  }
  let w = 0;
  if (v) for (let i = 0; i < N; i++) if (v.tau[i] < 8) w += Math.exp(-0.5 * v.tau[i]);
  const p = dev.cfg && Number.isFinite(dev.cfg.peal) ? c01(dev.cfg.peal) : 0.7;
  dev.snd.gain.gain.setTargetAtTime(k * (0.008 + 0.05 * p * Math.min(1, w * 0.4)), c.currentTime, 0.3);
}

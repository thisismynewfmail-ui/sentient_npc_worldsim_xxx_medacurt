// kind_carillon.js - the Calling Carillon: one spine climbs out of a mound of black scutes in the middle of the Bell-Well,
// bends once and opens over the visitor's head into a crown of ribs. The ribs grip a ring of vertebrae; from the ring hang
// sixteen bone tubes, each longer than the last, so that their mouths wind down round the spine like a stair. A jointed arm
// walks round the spine under the crown and strikes them with a ridged horn it holds in four fingers; what it strikes is
// pinned on the drum at the spine's foot, and a bundle of tendons carries the drum's pull up the spine to the arm.
//
// What moves is what is so: the drum creeps while the deck has power and turns a sixteenth at each stroke; the pull runs up
// the tendons as light and is at the arm when the hammer falls; the tube that rings swings, and the light on it burns and
// fades; muffled tubes are bound in dark sinew and stay dark. A caught spindle: a pawl of bone stands in the disc's teeth
// and the drum rocks against it. A wedge: a splinter driven in between the drum and its horn, the pull's light dammed over
// it, and up there the arm shut in the middle of its swing against a tube it has pushed out of line. A scrambled drum has
// thrown its pins, some stand askew and some lie in the trough, and its three rows are as the hand left them. The alarm's
// stillness: the drum stands, the arm folds against the spine, the draught in the tubes dies down.
//
// Device frame, metres: y up from the anchor's floor, +z toward the stand; the ring's middle is at (0, 6, -0.5) (tile.g.c).
import * as THREE from 'three';
import { sweep, latheX, boneKnot, rootFlare, webbing, glyphBand, mergeX, withAttr, pathArc, frames, seeded, rawCol, c01, FLAT } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// the tubes, the ring's radius and height, the well's middle. The ring is an oval: the galleries' rails stand 2 m from that
// middle on either hand but only 1.5 m before and behind it (hive2/deck1.py: the open middle), and nothing here may touch them
const N = 16, RING = 1.64, OVAL = 0.76, YR = 6.0, CZ = -0.5;
const TOP = 5.66;                                                // where a tube's head hangs (its pivot is the ring)
const DRUM = [0, 1.36, 0.08], DRUM_R = 0.2, DRUM_L = 1.12;       // the score-drum's axle (along x)
const HUB_Y = 5.36, L1 = 0.74, L2 = 0.7, HUB_R = 0.2;            // the striker's collar on the spine; its two bones
const STRIKE = 0.45, LEAD = 0.14;                                // fx.js sounds a stroke every 0.45 s; the hammer falls this much after
const RUN = 0.62;                                                // how long the pull's light takes from the drum to the collar
const B_DRUM = 16, B_ARM = 17, B_FORE = 18, B_HAND = 19, B_WEDGE = 20, B_CATCH = 21, BONES = 24;
const HINGE = [1.70, -0.02];                                     // the pawl's hinge on the left horn (y, z)
const LOOSE = 16, OWN = 18;                                      // the pins that come out when it is scrambled; the three rows a hand may shift
const BANDS = N + 7 + 9;                                        // a sign on each tube, the spine's lumens, what a stroke lights besides
// a sign's upper and lower strokes (panel_math's GLYPHS): the pair of short marks is left out, over a ring on a round of bone it is two eyes
const SIGNS = [0, 1, 2, 4, 5];
const TRUNK = [[0, 0.5, -0.86], [0.12, 1.2, -1.02], [0.26, 2.1, -0.98], [0.14, 3.2, -0.66], [-0.12, 4.3, -0.42], [-0.05, 5.3, -0.46], [0, 6.2, -0.5], [0.02, 6.86, -0.5]];

// tube i: its angle round the ring (0: the stand's side), its length, its bore
const ANG = [], LEN = [], RAD = [];
{ const r = seeded(16); for (let i = 0; i < N; i++) { ANG.push(i / N * TAU + 0.1); LEN.push(1.35 + 2.55 * (i / 15) + (r() - 0.5) * 0.07); RAD.push(0.062 + 0.022 * (i / 15) + (r() - 0.5) * 0.008); } }
const SPLINT = 14, MENDED = 1;                                   // the tube that cracked and was splinted; the one whose middle was grown again in black
const onRing = (a, r, y) => [Math.sin(a) * r, y, CZ + Math.cos(a) * r * OVAL];
const hoop = (r, y) => pathArc([0, y, 0], r, 0, TAU, 28).map((p) => [p[0], y, CZ + p[2] * OVAL]);
const TX = [], TZ = [], TA = [];                                  // where each tube hangs, and its true angle from the middle
for (let i = 0; i < N; i++) { const p = onRing(ANG[i], RING, 0); TX.push(p[0]); TZ.push(p[2]); TA.push(Math.atan2(p[0], p[2] - CZ)); }
const SHARD = [[1, 0], [0.25, 0.42], [-0.8, 0.3], [-0.8, -0.3], [0.25, -0.42]];      // (a rib's section: a keel and a flat back)
const key = (g, k) => { withAttr(g, 'aK', k).attributes.aK.array.fill(k); return g; };      // (every vertex of a piece moves with piece k)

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
// (a lathe's pole is a fan drawn with half its triangles flat: those are not kept)
function trim(g) {
  const p = g.attributes.position, ix = g.index.array, out = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (let i = 0; i < ix.length; i += 3) { a.fromBufferAttribute(p, ix[i]); b.fromBufferAttribute(p, ix[i + 1]).sub(a); c.fromBufferAttribute(p, ix[i + 2]).sub(a); if (b.cross(c).lengthSq() > 1e-16) out.push(ix[i], ix[i + 1], ix[i + 2]); }
  g.setIndex(out);
  return g;
}
const condyle = (r, h) => latheX([[r * 0.8, -h * 0.6], [r, h * 0.1], [r * 0.6, h * 0.8], [0, h]], { seg: 5, q: 1 });

// one bone tube, hung at its place: a long bone hollowed out - two condyles where the tendons grip it, a neck, a shaft that swells
// at each of its old joints and wastes between them (no two tubes have them at the same heights), a flared mouth broken aslant,
// the bore dark inside. Black ferrules where it cracked: one tube splinted, one with its middle grown again
const NODES = [];
{ const r = seeded(61); for (let i = 0; i < N; i++) { const m = 2 + Math.floor(LEN[i] * 0.4 + r() * 0.8), a = []; for (let k = 0; k < m; k++) a.push(-0.34 - (LEN[i] - 0.95) * (k + 0.35 + r() * 0.5) / m); NODES.push(a); } }
function bell(i, q) {
  const L = LEN[i], r = RAD[i], rnd = seeded(40 + i), far = q < 0.7, prof = [], seg = far ? 5 : 6;
  if (far) prof.push([0, 0.05], [r * 1.7, -0.05], [r * 0.8, -0.24], [r * 1.1, NODES[i][0]], [r * 0.85, -L * 0.7], [r * 1.6, -L]);
  else {
    prof.push([r * 0.9, -0.03], [r * 0.74, -0.2]);
    for (const y of NODES[i]) prof.push([r * 0.78, y + 0.1], [r * (1.2 + rnd() * 0.2), y]);
    prof.push([r * 0.8, -L + 0.4], [r * 1.1, -L + 0.12], [r * 1.62, -L], [r * 0.94, -L + 0.05]);
  }
  const g = latheX(prof, { seg, q: 1 }), p = g.attributes.position, bow = (rnd() - 0.5) * 0.11, ba = rnd() * TAU, cut = 0.35 + rnd() * 0.65, ca = rnd() * TAU, tw = 1.6 + rnd() * 2, a0 = rnd() * TAU;
  const lean = (y, out) => { const s = Math.sin(Math.PI * Math.min(1, Math.max(0, -y / L))) * bow; out[0] = Math.cos(ba) * s; out[1] = Math.sin(ba) * s; return out; }, o = [0, 0];
  for (let v = 0; v < p.count; v++) {
    const y = p.getY(v), an = Math.atan2(p.getX(v), p.getZ(v)), k = far ? 1 : 1 + 0.16 * Math.cos(2 * (an - a0 + y * tw)), x = p.getX(v) * k, z = p.getZ(v) * k;
    lean(y, o);
    p.setXYZ(v, x + o[0], y + (y < -L + 0.1 ? cut * (x * Math.cos(ca) + z * Math.sin(ca)) : 0), z + o[1]);
  }
  smoothSeam(g, prof.length, seg);
  const bone = [g], dark = [], at = (h, y) => { lean(y, o); return h.translate(o[0], y, o[1]); };
  if (!far) {
    for (const s of [-1, 1]) bone.push(condyle(r * (0.98 + 0.12 * s), 0.075).rotateZ(s * 0.35).translate(s * r * 0.66, 0.0 + 0.012 * s, 0).rotateY(ANG[i] + 0.5 + rnd() * 0.5));     // (the condyles, the tendon between them)
    dark.push(new THREE.CircleGeometry(r * 1.02, 6).rotateX(Math.PI / 2).translate(0, -L + 0.13, 0));
    const cuff = (y, k, h) => dark.push(at(latheX([[r * k * 0.9, -h], [r * k * 1.1, -h * 0.5], [r * k * 1.12, h * 0.5], [r * k * 0.9, h]], { seg: 6, q: 1 }), y));
    if (i === SPLINT) {
      const y = NODES[i][1] - 0.32;
      for (const s of [0, 1, 2]) { const a = s / 3 * TAU + 0.5, d = r * 1.12; bone.push(at(sweep([[Math.sin(a) * d, 0.36, Math.cos(a) * d], [Math.sin(a + 0.1) * d * 1.16, 0.02, Math.cos(a + 0.1) * d * 1.16], [Math.sin(a) * d, -0.34, Math.cos(a) * d]], (t) => 0.004 + 0.022 * Math.sin(Math.PI * t), { radial: 3, nseg: 4, q: 1 }), y)); }
      cuff(y + 0.2, 1.42, 0.05); cuff(y - 0.19, 1.42, 0.05);
    } else if (i === MENDED) dark.push(at(latheX([[r * 0.9, 0.26], [r * 1.3, 0.2], [r * 1.02, 0.11], [r * 1.26, 0.02], [r, -0.07], [r * 1.24, -0.16], [r * 0.9, -0.22]], { seg: 7, q: 1 }), -L * 0.46));
    else if (i % 3 === 0) cuff(NODES[i][0] - 0.09 - rnd() * 0.05, 1.05, 0.04);
  }
  const put = (l) => l.map((h) => key(h.translate(...onRing(ANG[i], RING, TOP)), i));
  return { bone: put(bone), dark: put(dark) };
}

// the pins of the drum: twelve rows of sixteen places, a few standing in each. Every fourth row is left bare for the three a hand may
// shift (drawn as they stand); the sixteen that come out when somebody scrambles it are drawn one by one: PINS (their place on the
// barrel, how they stand askew, where they lie) over the empty sockets they leave
const PINS = [], FIXED = [];
{ const r = seeded(77);
  for (let row = 0; row < 12; row++) for (let c = 0; c < N; c++) {
    if (row % 4 === 1 || r() > 0.29) continue;
    const p = { u: row / 12 * TAU + (r() - 0.5) * 0.08, x: (c - 7.5) / N * (DRUM_L * 0.86) };
    (r() < 0.45 && PINS.length < LOOSE ? PINS : FIXED).push(p);
  }
  for (let i = 0; i < PINS.length; i++) {
    const p = PINS[i], lies = i % 3 === 1;                         // (a third of them lie in the trough: x, y, z, their turn about y; the rest lean)
    p.lies = lies; p.a = (r() < 0.5 ? -1 : 1) * (0.5 + r() * 0.65); p.b = (r() - 0.5) * 1.5; p.up = 0.004 + r() * 0.022;
    const lx = (r() - 0.5) * 0.9; p.l = [lx, 1.135 + r() * 0.012, 0.62 - 0.36 * lx * lx + (r() - 0.5) * 0.09, r() * TAU];
  } }
function pins() {
  const bone = FIXED.map((p) => latheX([[0.013, 0], [0.002, 0.052]], { seg: 3, q: 1 }).translate(0, DRUM_R - 0.004, 0).rotateX(p.u).translate(p.x, DRUM[1], DRUM[2]));
  for (const p of PINS) bone.push(latheX([[0.027, -0.003], [0.013, 0.009]], { seg: 4, q: 1 }).translate(0, DRUM_R, 0).rotateX(p.u).translate(p.x, DRUM[1], DRUM[2]));     // (its socket's rim)
  return key(mergeX(bone), B_DRUM);
}

// what is jointed: made once for every Carillon, under names of our own in D.S.g (the skins and the bands keep their channels)
function shapes(g) {
  if (g.carBone) return;
  const skin = (q) => {
    const far = q < 0.7, bone = [], dark = [];
    for (let i = 0; i < N; i++) { const b = bell(i, q); bone.push(...b.bone); dark.push(...b.dark); }
    // the drum: a black barrel, banded, between two toothed discs of bone, its pins
    if (!far) dark.push(key(latheX([[DRUM_R * 0.94, -DRUM_L / 2], [DRUM_R, -0.4], [DRUM_R, -0.2], [DRUM_R * 0.94, -0.18], [DRUM_R, -0.16], [DRUM_R, 0.4], [DRUM_R * 0.94, DRUM_L / 2]], { seg: 12, q: 1 })
      .rotateZ(Math.PI / 2).translate(...DRUM), B_DRUM));
    for (const s of [-1, 1]) {
      bone.push(key(latheX([[0.03, -0.05], [DRUM_R * 0.8, -0.045], [DRUM_R * 1.18, -0.018], [DRUM_R * 1.18, 0.018], [DRUM_R * 0.8, 0.045], [0.03, 0.05]], { seg: far ? 7 : 12, q: 1 })
        .rotateZ(Math.PI / 2).translate(s * DRUM_L / 2, DRUM[1], DRUM[2]), B_DRUM));
      if (!far) for (let k = 0; k < 6; k++) bone.push(key(sweep([[0, 0.2, -0.02], [0, 0.262, 0.022], [0, 0.285, -0.03]], (t) => 0.042 * (1 - 0.8 * t), { radial: 3, nseg: 2, q: 1 })     // (its teeth lean one way: a ratchet's)
        .rotateX(k / 6 * TAU + s * 0.12).translate(s * DRUM_L / 2, DRUM[1], DRUM[2]), B_DRUM));
    }
    if (!far) bone.push(pins());
    // the striker: two black bones along +x from their joints, a ridge of bone down each, knots at the joints, and the wrist's: from it
    // four fingers of three joints close round the hammer, an old horn ringed all its length, a beak above and one below; its bow strikes
    const seg = (L, r, k) => key(sweep([[0, 0, 0], [L * 0.5, 0.03, 0.012], [L, 0, 0]], (t) => r * (1.25 - 0.55 * Math.sin(Math.PI * Math.min(1, t * 1.15)) - 0.2 * t), { radial: far ? 4 : 6, nseg: far ? 3 : 7, q: 1, profile: FLAT(0.72) }), k);
    (far ? bone : dark).push(seg(L1, 0.1, B_ARM), seg(L2, 0.078, B_FORE));
    const horn = [[-0.05, 0.36, 0], [0.09, 0.22, 0], [0.155, 0.08, 0], [0.165, -0.03, 0], [0.12, -0.17, 0], [-0.03, -0.33, 0]];
    const h = sweep(horn, (t) => (0.006 + 0.07 * Math.pow(Math.sin(Math.PI * Math.min(1, t * 1.04)), 0.75)) * (far ? 1 : 1 + 0.13 * Math.cos(t * 7 * TAU)), { radial: far ? 4 : 5, nseg: far ? 4 : 14, q: 1, profile: FLAT(0.8) });
    h.computeVertexNormals(); bone.push(key(h, B_HAND));
    if (!far) {
      const knuckle = (t) => 0.027 * (1 - 0.62 * t) * (1 + 0.42 * Math.exp(-(((t - 0.02) / 0.09) ** 2)) + 0.45 * Math.exp(-(((t - 0.4) / 0.08) ** 2)) + 0.5 * Math.exp(-(((t - 0.72) / 0.07) ** 2)));
      for (const [y, s, k] of [[0.12, 1, 1], [0.0, -1, 1.06], [-0.11, 1, 0.98], [0.17, -1, 0.92]])
        dark.push(key(sweep([[-0.07, y * 0.3, s * 0.03], [0.0, y * 0.95, s * 0.115 * k], [0.12, y * 1.05, s * 0.128 * k], [0.215, y * 1.1, s * 0.075 * k], [0.245, y * 1.12 - 0.01, -s * 0.012]], knuckle, { radial: 4, ts: [0, 0.12, 0.26, 0.4, 0.56, 0.72, 1], q: 1 }), B_HAND));
      bone.push(key(boneKnot([0, 0, 0], 0.12, { q: 0.45, seed: 3 }), B_ARM), key(boneKnot([0, 0, 0], 0.098, { q: 0.45, seed: 5 }), B_FORE), key(boneKnot([-0.035, 0.0, 0], 0.085, { q: 0.45, seed: 8 }), B_HAND),
        key(rib([[0.05, 0.07, 0], [L1 * 0.45, 0.135, 0], [L1 * 0.96, 0.08, 0]], 0.03, 5, 0.6, [0, 0, 1]), B_ARM), key(rib([[0.05, 0.055, 0], [L2 * 0.45, 0.105, 0], [L2 * 0.94, 0.05, 0]], 0.025, 5, 0.5, [0, 0, 1]), B_FORE));
      // the wedge: a long splinter of old bone, its head bruised, driven from the stand's side between the barrel and the right horn
      bone.push(key(sweep([[0.62, 1.93, 0.46], [0.5, 1.74, 0.36], [0.38, 1.53, 0.24], [0.3, 1.38, 0.16]], (t) => 0.1 * (1 - 0.74 * t) * (t < 0.12 ? 1.18 : 1), { radial: 5, nseg: 5, cap: true, q: 1, profile: FLAT(0.5), twist: 0.5 }), B_WEDGE));
      // the pawl of the left disc: a hooked finger of bone on the horn, its beak over the teeth
      bone.push(key(sweep([[-0.6, HINGE[0] + 0.02, HINGE[1] - 0.1], [-0.6, HINGE[0], HINGE[1]], [-0.585, HINGE[0] + 0.02, HINGE[1] + 0.14], [-0.57, 1.64, 0.17], [-0.565, 1.555, 0.125]], (t) => 0.056 * (1 - 0.68 * t) * (1 + 0.4 * Math.exp(-(((t - 0.22) / 0.1) ** 2))), { radial: 4, nseg: 7, cap: true, q: 1, profile: FLAT(0.7) }), B_CATCH));
    }
    return [trim(mergeX(bone)), dark.length ? trim(mergeX(dark)) : null];
  };
  [g.carBone, g.carDark] = skin(1);
  g.carBoneFar = skin(0.45)[0];
  g.carBand = glyphBand(1, 0.24, { seg: 12, cells: 4 });
  g.carWrap = muffle();
  // (with it the lit seam of the collar, where the pull's run ends)
  const run = sweep(NERVE, 0.015, { radial: 3, nseg: 20, aT: 'metres', q: 1 }), seam = sweep(pathArc([0, HUB_Y + 0.045, CZ], 0.236, 0, TAU, 14), 0.007, { closed: true, radial: 3, nseg: 14, q: 1 });
  seam.attributes.aT.array.fill(PULL);
  g.carNerve = mergeX([run, seam]);
  g.carPin = latheX([[0.022, -0.01], [0.019, 0.05], [0.003, 0.084]], { seg: 3, q: 1 });
  g.carWeb = mergeX([[0, 1], [3, 4], [5, 6]].map(([a, b], k) => web(CROWN[a], CROWN[b], k)));
}
// a muffle: one flat sinew wound tight round a tube of radius 1, a little over three turns lapped edge to edge down a unit's height
function muffle() {
  const n = 17, g = new THREE.PlaneGeometry(1, 1, 2, n), p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i <= n; i++) for (let j = 0; j < 3; j++) {
    const a = i / n * 3.3 * TAU, r = j === 1 ? 1.5 + 0.1 * Math.sin(i * 2.4) : j ? 1.02 : 1.24, end = Math.min(1, 0.35 + Math.min(i, n - i) * 0.5);
    p.setXYZ(i * 3 + j, Math.sin(a) * (1 + (r - 1) * end), 0.42 - i / n * 0.84 + (1 - j) * 0.135 * end, Math.cos(a) * (1 + (r - 1) * end)); uv.setXY(i * 3 + j, i * 0.05, j * 0.06);
  }
  g.computeVertexNormals();
  const m = g.attributes.normal;
  for (let i = 0; i < m.count; i++) { const l = Math.hypot(m.getX(i), 0.3 * m.getY(i), m.getZ(i)) || 1; m.setXYZ(i, m.getX(i) / l, 0.3 * m.getY(i) / l, m.getZ(i) / l); }      // (dry: no shine along its upper edge)
  return g;
}
// the crown's ribs: seven, no two alike, out of the spine's top, over and down on to the ring, their claws past it (the fifth broke off
// short and is tied down to the ring)
const CROWN = [];
{ const r = seeded(9); for (let k = 0; k < 7; k++) { const a = (k + 0.25 + r() * 0.5) / 7 * TAU, h = 0.12 + r() * 0.3, e = 0.06 + r() * 0.12; CROWN.push([onRing(a, 0.06, 6.62), onRing(a + 0.06, 0.62, 6.92 + h), onRing(a + 0.1, 1.24, 6.72 + h * 0.6), onRing(a + 0.06, RING + e, 6.18), onRing(a, RING - 0.03, 5.84)]); } }
// a web between two of them: it runs out along both to a hem drawn up in two scallops, the point between them tied down to the ring
// (TIE: where)
const TIE = [];
function webAt(a, b) {
  const A = new THREE.CatmullRomCurve3(a.slice(0, 4).map((p) => new THREE.Vector3(...p)), false, 'centripetal'), B = new THREE.CatmullRomCurve3(b.slice(0, 4).map((p) => new THREE.Vector3(...p)), false, 'centripetal');
  return (u, v, out) => {
    const hem = 0.97 - 0.34 * Math.pow(Math.abs(Math.sin(TAU * v)), 0.8) - 0.1 * Math.sin(Math.PI * v), t = u * hem, p = A.getPointAt(t);
    return out.copy(p).lerp(B.getPointAt(t), v).add(new THREE.Vector3(0, -0.2 * Math.sin(Math.PI * v) * (0.3 + 0.7 * Math.sin(Math.PI * Math.min(1, t * 1.1))), 0));
  };
}
function web(a, b, k) {
  const nu = 4, nv = 8, g = webbing(a.slice(0, 4), b.slice(0, 4), { nu, nv, aK: k }), p = g.attributes.position, at = webAt(a, b), V = new THREE.Vector3();
  for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { at(i / nu, j / nv, V); p.setXYZ(i * (nv + 1) + j, V.x, V.y, V.z); }
  g.computeVertexNormals();
  return g;
}
for (const [a, b] of [[0, 1], [3, 4], [5, 6]]) { const V = webAt(CROWN[a], CROWN[b])(1, 0.5, new THREE.Vector3()), an = Math.atan2(V.x, (V.z - CZ) / OVAL); TIE.push([[V.x, V.y, V.z], onRing(an, RING, YR + 0.03)]); }
// the pull: from the drum's back up the spine to the arm's collar
const NERVE = [[0.3, 1.5, -0.1], [0.34, 1.62, -0.6], [0.44, 2.2, -0.78], [0.32, 3.2, -0.48], [0.05, 4.3, -0.24], [0.08, 5.0, -0.28], [0.1, HUB_Y, -0.34]];
const PULL = new THREE.CatmullRomCurve3(NERVE.map((p) => new THREE.Vector3(...p)), false, 'centripetal').getLength(), DAM = 0.34;     // (its length; how far the light gets past a wedge)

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
// a turn of P[0] about the level line along x at the height P[3], the depth P[4]
function hinge(M) {
  const e = M.elements, t = P[0], y = P[3], z = P[4], c = Math.cos(t), s = Math.sin(t);
  e[0] = 1; e[5] = c; e[6] = s; e[9] = -s; e[10] = c;
  e[12] = 0; e[13] = y - (c * y - s * z); e[14] = z - (s * y + c * z);
}

// the spine's lumens: where a dim sign burns round it (and round the ring), near and far: its contour by night
const LUMENS = [];
{ const at = new THREE.CatmullRomCurve3(TRUNK.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), Y = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < 5; i++) { const t = 0.2 + i * 0.13; LUMENS.push(new THREE.Matrix4().compose(at.getPointAt(t), new THREE.Quaternion().setFromUnitVectors(Y, at.getTangentAt(t)), new THREE.Vector3(0.23 - 0.08 * t, 0.6, 0.23 - 0.08 * t))); }
  for (let i = 0; i < 2; i++) { const a = ANG[i * 8 + 1] - 0.19, p = onRing(a, RING, YR); LUMENS.push(new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromUnitVectors(Y, new THREE.Vector3(Math.cos(a), 0, -Math.sin(a) * OVAL).normalize()), new THREE.Vector3(0.09, 0.45, 0.09))); } }

// a rib of bone: flattened, a knob at its head, a keel, tapering to its tip (tip: its width there); four-sided, for there are many
function rib(path, w, nseg, tip, up) {
  return sweep(path, (t) => w * (1.25 * Math.exp(-((t / 0.07) ** 2)) * 0.5 + (0.72 + 0.28 * Math.sin(Math.PI * Math.min(1, t * 1.4))) * (1 - (1 - tip) * smooth((t - 0.4) / 0.6))), { radial: 5, nseg, q: 1, profile: SHARD, up });
}
// one vertebra of the spine, at a point of it: a waisted body, its wings swept back and down to hooks, a long process down its back
function vertebra(k, h, lower) {
  const l = [latheX([[0.07 * k, -h], [0.134 * k, -h * 0.8], [0.1 * k, 0], [0.138 * k, h * 0.84], [0.07 * k, h]], { seg: lower ? 7 : 6, q: 1 }),
    sweep([[-0.31 * k, -0.13 * k, -0.15 * k], [-0.25 * k, -0.01, -0.09 * k], [-0.1 * k, 0.03, 0.0], [0.1 * k, 0.03, 0.0], [0.24 * k, 0.0, -0.09 * k], [0.29 * k, -0.15 * k, -0.15 * k]], (t) => k * (0.003 + 0.043 * Math.pow(Math.sin(Math.PI * t), 0.7)), { radial: lower ? 4 : 3, nseg: lower ? 8 : 6, q: 1, profile: FLAT(0.62) }),
    sweep([[0, 0.02, -0.07 * k], [0, 0.02, -0.21 * k], [0, -0.07 * k, -0.34 * k], [0, -0.23 * k, -0.39 * k]], (t) => k * 0.052 * (1 - 0.94 * Math.pow(t, 1.2)), { radial: lower ? 4 : 3, nseg: lower ? 4 : 3, q: 1, profile: FLAT(1.5) })];
  return l;
}

// the root: a mound of black scutes over the anchor (its block, a metre cube, stands inside), steepest behind, where the spine comes out
// of it. ROOT(angle, height 0..1): the hull's skin; every scute, root and tendon on it is written with it
const HULL = [[1.24, 0], [1.02, 0.2], [0.92, 0.52], [0.84, 0.84], [0.66, 1.05], [0.3, 1.13]];
// (from afar the hull is alone at the shoulder, without the upper scutes: there it is wide enough itself for the block's corners)
const HULL_FAR = [[1.24, 0], [1.02, 0.2], [0.94, 0.52], [0.93, 0.84], [0.88, 1.06], [0.3, 1.14]];
function root(a, f, out = 0, H = HULL) {
  const u = Math.min(HULL.length - 1.001, Math.max(0, f * (HULL.length - 1))), i = Math.floor(u), k = u - i, r = H[i][0] + (H[i + 1][0] - H[i][0]) * k + out, back = 0.5 - 0.5 * Math.cos(a), w = 1 + (0.05 * Math.cos(3 * a + 0.8) + 0.03 * Math.cos(5 * a)) * (1 - f);
  return [Math.sin(a) * r * w, (H[i][1] + (H[i + 1][1] - H[i][1]) * k) * (1 + 0.1 * back * f) + out * 0.35, Math.cos(a) * r * w - 0.16 * f * f];
}
// one scute: a shield over the hull from f1 (its upper edge, tucked under the row above) to f0 (its point, standing off), a keel down it
function scute(a, half, f1, f0, lift, far) {
  const nu = far ? 2 : 4, nv = far ? 2 : 3, g = new THREE.PlaneGeometry(1, 1, nu, nv), p = g.attributes.position;
  for (let i = 0; i <= nv; i++) for (let j = 0; j <= nu; j++) {
    const t = i / nv, s = j / nu * 2 - 1, wide = t < 0.55 ? 1 : Math.sqrt(Math.max(0, 1 - Math.pow((t - 0.55) / 0.47, 2))), f = f1 + (f0 - f1) * t + 0.05 * s * s * t;
    const q = root(a + s * half * (0.12 + 0.88 * wide), Math.max(0, f), 0.012 + lift * Math.pow(t, 1.6) * (1 - 0.45 * s * s) + 0.055 * (1 - Math.abs(s)) * Math.sin(Math.PI * Math.min(1, t * 0.9 + 0.1)));
    p.setXYZ(i * (nu + 1) + j, q[0], q[1], q[2]);
  }
  // (dry and dull: a plate this broad would throw one white sheet of light up at the stand, so its light is turned to its flanks, ridge by ridge)
  g.computeVertexNormals();
  return dull(g, (i) => ((i % (nu + 1)) % 2 ? 0.3 : -0.3), f1 > 1 ? 0.12 : 0.45);
}
function dull(g, tilt, up = 0.45) {
  const n = g.attributes.normal, p = g.attributes.position;
  for (let i = 0; i < n.count; i++) {
    const a = Math.atan2(p.getX(i), p.getZ(i)) + tilt(i), x = n.getX(i) + 0.25 * Math.sin(a), y = n.getY(i) * up, z = n.getZ(i) + 0.25 * Math.cos(a), l = Math.hypot(x, y, z) || 1;
    n.setXYZ(i, x / l, y / l, z / l);
  }
  return g;
}

const KIND = {
  tier: 'fixture',
  lod: { any: 84 },
  at: [0, 4.2, CZ],
  low: 0, span: 'well',
  far: true, batch: false,
  seats: [], pose: null,
  demo: { st: { wedge: 0, muf: 0, scr: 0, call: 3, still: 0, clue: { drum: [[1, 1, 1, 1, 0, 0], [1, 1, 1, 0, 1, 0], [0, 0, 1, 1, 0, 1]] } },
    st2: { wedge: 1, muf: 0b0100000100000111, scr: 1 + 2 * 0b101100011010010101, call: 4, still: 0, clue: { drum: [[1, 1, 1, 1, 0, 0], [1, 1, 1, 0, 1, 0], [0, 0, 1, 1, 0, 1]] } }, occ: 0 },
  reads: ['on', 'wedge', 'muf', 'scr', 'call', 'still', 'clue'],
  budget: { draws: 10, drawsFar: 4, tris: 14000 },
  view: [3.75, 9.8, 0.02, 2.75, 0.5], detail: [0.1, 3.4, 0, 6.4, 2.6, 0.1], cam: [7.5, 2.2, -0.5],
  beacons: [[0, 4.4, CZ, 1.8, 'glow', (d) => 0.5 * d.glowK], [0, 6.1, CZ, 2.4, 'glow', (d) => 0.35 * d.glowK], [0.2, 2.2, -0.9, 0.9, 'glow', (d) => 0.5 * d.glowK]],
  pick: [[-0.9, 0, -1.2, 0.9, 1.85, 0.9], [-1.85, 1.9, -2.0, 1.85, 7.0, 1.0]],
  service: { restart: ['lever', [0.62, 1.3, 0.3]], unjam: ['lever', [0.42, 1.5, 0.42]], tune: ['tap', [-0.3, 1.42, 0.3]], call: ['tap', [0, 1.5, 0.3]], score: ['read', [0, 1.4, 0.32]], _: ['tend', [-0.5, 1.2, 0.36]] },
  sound: { r: 26, fn: 'carillon' },
  // (its middle is the peal's, over the anchor: the server's own point when the tile carries it)
  atOf(dev, out) {
    const c = dev.g && dev.g.c;
    if (Array.isArray(c) && c.length >= 3 && Number.isFinite(c[0]) && Number.isFinite(c[1]) && Number.isFinite(c[2])) out.set(dev.pos[0] + c[0], dev.pos[1] + c[1] - 1.8, dev.pos[2] + c[2]);
  },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], rnd = seeded(4);
    // the root: the hull, three rows of scutes lapped over it from the top down, roots between them
    const seg = far ? 8 : 10, hull = latheX(HULL.concat([[0, 1.14]]), { seg, q: 1 }), hp = hull.attributes.position;
    for (let i = 0; i < hp.count; i++) { const f = Math.floor(i / (seg + 1)) / (HULL.length - 1), a = (i % (seg + 1)) / seg * TAU; if (f <= 1) { const p = root(a, f, 0, far ? HULL_FAR : HULL); hp.setXYZ(i, p[0], p[1], p[2]); } else hp.setXYZ(i, 0, 1.2, -0.2); }
    chitin.push(trim(dull(smoothSeam(hull, HULL.length + 1, seg), (i) => (i % 2 ? 0.25 : -0.25), 0.15)));
    for (const [n, f1, f0, lift, a0] of far ? [[7, 0.8, 0.12, 0.12, 0.2]] : [[7, 1.02, 0.55, 0.075, 0.1], [8, 0.72, 0.26, 0.085, 0.42], [9, 0.42, 0.02, 0.1, 0.1]])
      for (let k = 0; k < n; k++) chitin.push(scute(a0 + (k + (rnd() - 0.5) * 0.22) / n * TAU, Math.PI / n * (1.18 + rnd() * 0.2), f1, f0 + (rnd() - 0.5) * 0.08, lift * (0.8 + rnd() * 0.5), far));
    // seven roots over the floor: four black, three old bones that hold the mound, each a claw at its end
    for (let k = 0; k < 7; k++) {
      const a = (k + 0.2 + rnd() * 0.6) / 7 * TAU, R = 1.52 + rnd() * 0.42, sw = (rnd() - 0.5) * 0.5, at = (r, y, d = 0) => [Math.sin(a + sw * d) * r, y, Math.cos(a + sw * d) * r];
      const p = [root(a, 0.8, -0.2), root(a, 0.56, 0.09), root(a, 0.22, 0.09), at(1.3, 0.09, 0.5), at(R, 0.0, 1)];
      if (k % 2) bone.push(rib(p, 0.11 + rnd() * 0.03, far ? 5 : 8, 0.12, [0, 1, 0]));
      else chitin.push(dull(sweep(p, (t) => 0.1 * (1 - 0.88 * t * t) * (1 + 0.14 * Math.cos(t * 7 * TAU)), { radial: 4, nseg: far ? 5 : 9, q: 1 }), () => 0, 0.4));
      if (!far && !(k % 2)) chitin.push(sweep([at(1.16, 0.14, 0.4), at(1.34, 0.08, 1.4), at(R * 0.98, 0.0, 2.5)], (t) => 0.062 * (1 - 0.9 * t), { radial: 3, nseg: 3, q: 1 }));
    }
    // the spine: a black cord, a vertebra every hand's breadth, the great ones low where one stands before them
    chitin.push(sweep(TRUNK, (t) => 0.12 - 0.062 * t, { radial: 5, nseg: far ? 9 : 10, q: 1 }));
    const col = new THREE.CatmullRomCurve3(TRUNK.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), len = col.getLength(), nv = far ? 9 : 14, ts = [];
    for (let i = 0; i < nv; i++) { const u = (i + 0.9) / (nv + 0.9); ts.push(u * (1.12 - 0.12 * u)); }
    const Fr = frames(TRUNK, ts, { up: [0, 0, 1] }), basis = new THREE.Matrix4();
    for (let i = 0; i < nv; i++) {
      const t = ts[i], k = 1.75 - 1.02 * Math.pow(t, 0.75), h = Math.min(0.13, 0.36 * len / nv * (1.1 - 0.35 * t));
      basis.makeBasis(new THREE.Vector3().crossVectors(Fr.T[i], Fr.N[i]), Fr.T[i], Fr.N[i]).setPosition(Fr.P[i]);
      for (const g of far ? [sweep([[0, -h * 1.6, 0], [0, 0, 0], [0, h * 1.6, 0]], (u) => k * (0.09 + 0.08 * Math.sin(Math.PI * u)), { radial: 4, nseg: 2, q: 1 })] : vertebra(k, h, i < 5)) bone.push(g.applyMatrix4(basis));
    }
    if (!far) {
      // where it grows out of the mound: a flare gripping the scutes; three tendons from it over the top to the drum's cradle
      const foot = rootFlare([TRUNK[0][0], 0.72, -0.9], [0.1, 1, -0.12], 0.125, { q: 0.7, seg: 9, nv: 4, roots: 3, h: 0.4, spread: 2.6, seed: 9 });
      chitin.push(dull(foot, () => 0, 0.35));
      for (const x of [-0.5, 0.02, 0.46]) sinew.push(sweep([[x * 0.2, 1.05, -0.86], [x * 0.7, 1.24, -0.5], [x * 1.05, 1.2, -0.14], [x * 1.2, 1.08, 0.2]], (t) => 0.04 * (1 - 0.3 * Math.sin(Math.PI * t)), { radial: 3, nseg: 5, q: 1 }));
    }
    bone.push(trim(boneKnot([0, 6.66, CZ], 0.19, { q: 0.45, seed: 14 })));
    // the crown, the ring of vertebrae it grips, a black hoop under it
    CROWN.forEach((p, k) => {
      bone.push(rib(k === 4 ? p.slice(0, 4) : p, 0.07 + (k % 3) * 0.01, far ? 6 : 7, 0.3, [0, 1, 0]));
      if (!far && k === 4) sinew.push(sweep([p[3], [p[3][0] * 1.01, 6.1, p[3][2]], [p[4][0] * 0.99, 5.99, p[4][2]]], 0.024, { radial: 4, nseg: 3, q: 1 }));     // (the short one's lashing)
    });
    if (!far) for (const [a, b] of TIE) sinew.push(sweep([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.03, (a[2] + b[2]) / 2], b], (t) => 0.007 + 0.008 * t, { radial: 3, nseg: 3, q: 1 }));
    bone.push(sweep(hoop(RING, YR), (t) => 0.052 + 0.012 * Math.sin(t * 5 * TAU) * Math.sin(t * TAU), { closed: true, radial: 4, nseg: far ? 16 : 22, q: 1 }));
    if (!far) {
      // (sixteen vertebrae, one over each gap: a body threaded on the ring, a hooked process out over the well)
      for (let i = 0; i < N; i++) {
        const a = (ANG[i] + ANG[(i + 1) % N] + (i === 15 ? TAU : 0)) / 2 + (rnd() - 0.5) * 0.05, k = 0.85 + rnd() * 0.35;
        bone.push(latheX([[0.108 * k, -0.08 * k], [0.074 * k, 0], [0.108 * k, 0.08 * k]], { seg: 5, q: 1 }).rotateZ(Math.PI / 2).rotateY(Math.atan2(OVAL * Math.sin(a), Math.cos(a))).translate(...onRing(a, RING, YR)));
        const h = 0.13 + rnd() * 0.13;
        bone.push(sweep([onRing(a, RING + 0.05, YR + 0.05), onRing(a, RING + 0.1, YR + 0.06 + h), onRing(a, RING + 0.2, YR + 0.07 + h * 1.1)], (t) => 0.036 * (1 - 0.94 * t), { radial: 3, nseg: 2, q: 1 }));
      }
    }
    chitin.push(sweep(hoop(RING - 0.07, YR - 0.085), 0.036, { closed: true, radial: 3, nseg: far ? 16 : 20, q: 1 }));
    // what the tubes hang by: two strands each, crossed (from afar one), one of the sixteen frayed and bound again
    for (let i = 0; i < N; i++) for (const s of far ? [1] : [-1, 1]) {
      const a = ANG[i]; (far ? chitin : sinew).push(sweep([onRing(a + s * 0.05, RING + 0.02, YR - 0.02), onRing(a - s * 0.012, RING, (YR + TOP) / 2 + 0.03), onRing(a + s * 0.02, RING + s * 0.02, TOP - 0.05)], far ? 0.022 : i === 5 ? 0.022 : 0.014, { radial: 3, nseg: far || s < 0 ? 1 : 2, q: 1 }));
    }
    // the drum's cradle: two horns out of the mound that hold its axle, the score's reading comb behind it, a trough before it
    for (const s of [-1, 1]) {
      const x = s * (DRUM_L / 2 + 0.13);
      bone.push(rib([[s * 0.6, 0.74, 0.02], [x + s * 0.21, 0.98, 0.14], [x + s * 0.06, DRUM[1], DRUM[2] + 0.03], [x - s * 0.02, 1.62 + (s > 0 ? 0.06 : 0), -0.02], [x - s * 0.2, 1.74 + (s > 0 ? 0.1 : 0), -0.14]], 0.1, far ? 5 : 8, 0.25, [0, 0, 1]), trim(boneKnot([x - s * 0.02, DRUM[1], DRUM[2]], 0.08, { q: 0.45, seed: 20 + s })));
    }
    if (far) chitin.push(latheX([[DRUM_R, -DRUM_L / 2], [DRUM_R, DRUM_L / 2]], { seg: 7, q: 1 }).rotateZ(Math.PI / 2).translate(...DRUM));
    // (the comb's beam: between the horns, a hook at either end)
    bone.push(sweep([[-0.84, 1.52, -0.02], [-0.66, 1.63, -0.15], [0, 1.67, -0.19], [0.62, 1.69, -0.19], [0.82, 1.6, -0.02]], (t) => 0.006 + 0.036 * Math.pow(Math.sin(Math.PI * t), 0.5), { radial: 4, nseg: far ? 6 : 11, q: 1 }));
    if (!far) {
      for (let c = 0; c < 8; c++) {                       // the comb: eight reeds that feel the pins, their tendons gathered to the spine
        const x = (c - 3.5) * 0.125;
        bone.push(sweep([[x, 1.66, -0.17], [x, 1.7, -0.02], [x, DRUM[1] + DRUM_R + 0.045, DRUM[2] - 0.01]], (t) => 0.02 * (1 - 0.7 * t), { radial: 3, nseg: 3, q: 1 }));
        if (c % 2) sinew.push(sweep([[x, 1.67, -0.18], [x * 0.7, 1.72, -0.4], [0.26 + x * 0.12, 1.84, -0.66]], 0.0085, { radial: 3, nseg: 2, q: 1 }));
      }
      chitin.push(dull(sweep([[-0.86, 1.12, 0.1], [-0.72, 1.06, 0.44], [-0.24, 1.01, 0.68], [0.24, 1.0, 0.69], [0.72, 1.06, 0.44], [0.86, 1.13, 0.1]], (t) => 0.04 + 0.1 * Math.sin(Math.PI * t), { radial: 5, nseg: 9, cap: true, q: 1, profile: FLAT(0.3), up: [0, 1, 0] }), (i) => (i % 2 ? 0.5 : -0.5), 0.2));
      for (let c = 0; c < 7; c++) {                       // (claws over its lip, out of the mound)
        const x = (c - 3) * 0.2 + (rnd() - 0.5) * 0.04, z = 0.8 - 0.55 * x * x;
        bone.push(sweep([[x * 0.95, 0.72, z - 0.04], [x, 0.94, z + 0.07], [x * 1.02, 1.11, z + 0.03], [x, 1.2 + (c % 2) * 0.05, z - 0.1]], (t) => 0.034 * (1 - 0.86 * t * t), { radial: 3, nseg: 4, q: 1 }));
      }
      // the pull's sheath: two strands wound about each other, tied to the spine
      for (const k of [0, 1]) sinew.push(sweep(NERVE.map((p, i) => [p[0] + 0.035 * Math.cos(i * 1.9 + k * Math.PI), p[1], p[2] + 0.035 * Math.sin(i * 1.9 + k * Math.PI)]), 0.028, { radial: 3, nseg: 8, q: 1 }));
      for (let i = 2; i < 6; i++) sinew.push(sweep([[NERVE[i][0] + 0.04, NERVE[i][1], NERVE[i][2] + 0.03], [TRUNK[i][0] + 0.13, NERVE[i][1] + 0.05, NERVE[i][2] - 0.06], [NERVE[i][0] - 0.12, NERVE[i][1] + 0.08, NERVE[i][2] - 0.18]], 0.02, { radial: 3, nseg: 2, q: 1 }));
      // the collar the striker walks on: a great black joint grown round the spine, closed on it above and below, three struts of bone
      // up from it to the vertebra over it
      chitin.push(latheX([[0.06, -0.24], [0.15, -0.12], [0.205, -0.085], [0.24, -0.03], [0.24, 0.03], [0.205, 0.085], [0.14, 0.12], [0.05, 0.25]], { seg: 8, q: 1 }).translate(-0.03, HUB_Y, CZ + 0.02));
      for (let k = 0; k < 3; k++) { const a = k / 3 * TAU + 0.6, s = Math.sin(a), c = Math.cos(a); bone.push(sweep([[s * 0.2, HUB_Y + 0.08, CZ + c * 0.2], [s * 0.21, HUB_Y + 0.2, CZ + c * 0.21], [s * 0.08, HUB_Y + 0.4, CZ + c * 0.08]], (t) => 0.034 * (1 - 0.4 * Math.sin(Math.PI * t)), { radial: 4, nseg: 4, q: 1 })); }
    }
    return far ? { base: { bone, chitin } } : { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, G = S.g, nr = D._nearGroup(v, v.grp);
    shapes(G);
    const M = [];
    for (let i = 0; i < BONES; i++) { const m = new THREE.Matrix4(); m.elements.fill(0.5); M.push(m.identity()); }                // (a list of fractions from the start)
    v.M = M;
    v.skin = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: dev.u.uGlowI, uFloorY: dev.u.uFloorY, uBones: M };
    const tubes = D._mesh(G.carBone, S.m.mv('bone', 'SKIN'), v.skin, v.grp);
    tubes.frustumCulled = false;
    D._farGeo(v, tubes, G.carBoneFar);
    D._mesh(G.carDark, S.m.mv('chitin', 'SKIN'), v.skin, nr).frustumCulled = false;
    // the signs, one draw: on each tube near its mouth, round the spine and the ring, and what a stroke lights besides, up its tube
    v.bandDv = { uColor: dev.u.uGlowC, uI: 1, uCells: 4, uTw: 0 };
    v.bands = D._inst(G.carBand, S.m.glyph, v.bandDv, BANDS, v.grp, true);
    v.bands.renderOrder = 10;
    // the drum's pins that come out, and the three rows a hand may shift, as they stand
    v.pins = D._inst(G.carPin, S.m.bone, dev.u, LOOSE + OWN, nr);
    v.pins.frustumCulled = false;
    v.own = new Float64Array(OWN * 2);
    // a muffle's sinew (drawn only when somebody has bound one)
    v.wraps = D._inst(G.carWrap, S.m.sinew, dev.u, N, nr);
    v.wraps.visible = false;
    // the pull that runs up the tendons, and the webs of the crown
    v.pull = { uColor: dev.u.uGlowC, uI: 0.001, uSpeed: 0.12, uSpacing: 2.2, uWidth: 0.4, uAmp: 0.3, uFront: -5.5, uFrontW: 0.4, uInner: 0.001, uTyped: 0 };
    D._mesh(G.carNerve, S.m.vein, v.pull, nr).renderOrder = 10;
    v.web = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.17, 0.15, 0.12), uAlpha: 0.6, uVeinC: rawCol(0.4, 0.15, 0.1), uVein: 0.6, uInnerC: dev.u.uGlowC, uInner: 0.001, uSeed: dev.seed % 11, uPh: 0.001, uAmp: 0.02, uK: 2 });
    D._mesh(G.carWeb, S.m.mv('membF', 'BREATHE'), v.web, nr).renderOrder = 9;
    // what a frame remembers (all fractions: a field first given a whole number is made anew when it gets a fraction)
    v.tau = new Float64Array(N).fill(99); v.lit = new Float64Array(N); v.run = new Float64Array(N); v.seq = new Int8Array(12);
    const r = seeded((dev.seed || 1) + 5), bm = v.bands.instanceMatrix.array, bc = v.bands.instanceColor.array;
    for (let i = 0; i < N; i++) v.lit[i] = 0.01;
    v.slot = new Int8Array(N).fill(-1); v.owner = new Int8Array(9).fill(-1);
    for (let i = 0; i < BANDS; i++) { bc[i * 3] = (SIGNS[Math.floor(r() * 5)] * 36 + Math.floor(r() * 6) * 6 + SIGNS[Math.floor(r() * 5)]) / 255; bc[i * 3 + 1] = 0; bc[i * 3 + 2] = 1; }        // (each its own sign, for good: SIGNS)
    for (let i = 0; i < 7; i++) LUMENS[i].toArray(bm, (N + i) * 16);
    const st = dev.st || {};
    v.s = { drum: r() * 6.28, turn: 0.01, arm: 0.6 + 0.01, from: 0.61, to: 0.61, out: 0.01, hold: 0.01, clock: 99.5, wedge: st.wedge ? 0.99 : 0.01, loose: st.scr ? 0.99 : 0.01, grip: st.still === 1 ? 0.99 : 0.01, calm: st.still === 2 ? 0.99 : 0.01, dim: 0.01, air: 0.99, live: 0.01, strain: 0.001, dr: 0.01, w0: 0.61 };
    // (every one of them is written once more: the compiler takes what was written once for a constant, and makes the frame anew the first
    // time somebody touches the machine)
    for (const k in v.s) { const x = v.s[k]; v.s[k] = x + 0.0001; v.s[k] = x; }
    v.n = 1; v.k = 1; v.bead = 0; v.rows = 1; v.scr = -2; v.clue = null;
    v.n = 0; v.k = 0; v.bead = -1; v.rows = 0; v.scr = -1; v.clue = undefined;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, t = f.t, M = v.M, muf = st.muf | 0, held = st.wedge ? 1 : 0, caught = st.still === 1 ? 1 : 0;
    if ((held || caught) && v.k < v.n) { v.n = v.k; s.to = s.arm; s.from = s.arm; }                        // (a peal stops where it is stopped)
    const hush = st.still === 2 && v.k >= v.n ? 1 : 0, off = st.on === false || st.on === 0 ? 1 : 0;               // (the round of stillness first)
    const stirs = off && !held || !(dev.pw > 0) ? 0 : 1;                                    // (the hive's breath is the draught in the tubes: none, and they hang still)
    const live = (off || held || caught || hush || !stirs ? 0 : 1) * dev.pwK;
    s.live = live;
    s.wedge += (held - s.wedge) * (1 - Math.exp(-dt * 9));
    s.grip += ((caught && !held ? 1 : 0) - s.grip) * (1 - Math.exp(-dt * 14));
    s.air += ((stirs ? 1 : 0) - s.air) * (1 - Math.exp(-dt * 0.9));
    s.calm += (hush - s.calm) * (1 - Math.exp(-dt * 0.9));
    s.loose += ((st.scr ? 1 : 0) - s.loose) * (1 - Math.exp(-dt * 2.5));
    pulseStep(dev, 0.16, f);
    // 1. the peal (what the parts of a frame hand each other goes by v.s, and `f` whole: a fraction handed over is a new number each time):
    // the arm goes from tube to tube, the drum turns a sixteenth for each
    s.clock += dt;
    while (v.k < v.n && s.clock >= v.k * STRIKE + LEAD) {
      const i = v.seq[v.k];
      v.tau[i] = s.clock - v.k * STRIKE - LEAD;
      s.turn += TAU / 16; s.from = s.arm;
      v.k++;
      if (v.k < v.n) s.to = ANG[v.seq[v.k]];
      else if (v.n) s.to = ANG[v.seq[0]];                                      // (done: back to where this score begins)
      if (f.full) s.out = 1.0;
    }
    const lead = v.k < v.n ? (s.clock - (v.k ? (v.k - 1) * STRIKE + LEAD : 0)) / (v.k ? STRIKE * 0.72 : LEAD * 0.9) : (s.clock - (v.n - 1) * STRIKE - LEAD - 0.5) / 2.6;
    if (v.n && !held) s.arm = s.from + near(s.to - s.from) * smooth(lead);
    const ring = v.k < v.n ? 1 : 0;
    // (the hammer: out as the stroke falls, back at once; at rest it hangs half folded, listening)
    const fall = v.k < v.n ? 1 - Math.min(1, (v.k * STRIKE + LEAD - s.clock) / 0.1) : 0;
    s.out += ((fall > 0 ? 1 : 0.02) - s.out) * (1 - Math.exp(-dt * (fall > 0 ? 34 : 9)));
    s.hold += ((ring ? 1 : 0.01) - s.hold) * (1 - Math.exp(-dt * 3));
    s.turn += live * 0.03 * dt * (1 - ring);
    s.drum += (s.turn - s.drum) * (1 - Math.exp(-dt * 7));
    // (what holds it: a wedge, and all of it shivers; the pawl, and the barrel leans into it, slips back a tooth's play and leans again)
    const strain = s.wedge * stirs * dev.pwK * (0.012 * Math.sin(t * 47) + 0.008 * Math.sin(t * 31.3));
    const lean = s.grip * stirs * dev.pwK * (0.075 * smooth(t * 0.62 - Math.floor(t * 0.62)) * (1 - smooth((t * 0.62 - Math.floor(t * 0.62) - 0.86) / 0.14)) + 0.006 * Math.sin(t * 38)), dr = s.drum + strain + lean;
    s.strain = strain; s.dr = dr;
    P[0] = dr; P[1] = 0; roll(M[B_DRUM]);
    P[0] = -0.62 * (1 - s.grip) + lean * 0.35; P[3] = HINGE[0]; P[4] = HINGE[1]; hinge(M[B_CATCH]);
    const wk = (s.wedge < 0.02 ? 0 : 1) * s.wedge, W = M[B_WEDGE].elements;          // (driven in from the stand's side)
    W[0] = W[5] = W[10] = wk; W[12] = 0.37 * (1 - wk) + 0.12 * (1 - wk); W[13] = 1.5 * (1 - wk) + 0.36 * (1 - wk) + strain * 0.5; W[14] = 0.3 * (1 - wk) + 0.4 * (1 - wk);
    this.arm(dev, v, f);
    this.tubes(dev, v, f, muf, stirs);
    if (!f.full) return;
    if (v.clue !== st.clue || v.scr !== st.scr) this.score(v, st);
    this.stand(v);
    this.pull(dev, v, f, held);
  },

  arm(dev, v, f) {
    const s = v.s, t = f.t, M = v.M, live = s.live, strain = s.strain;
    // 2. the arm: its foot walks the collar, two bones to the hammer (law of cosines). A wedge below shuts it in the middle of its swing: the
    // elbow thrown up, the hammer askew and hard against a tube; the alarm's stillness folds it against the spine
    const wz0 = ANG[Math.round(s.arm / TAU * N) & 15];
    const w0 = s.arm + near(wz0 - s.arm) * s.wedge + 0.05 * Math.sin(t * 0.31 + dev.seed) * (1 - s.hold) * (1 - s.wedge) * (1 - s.calm) * s.air + strain * 0.8, wx = Math.sin(w0), wz = Math.cos(w0) * OVAL, a = Math.atan2(wx, wz);
    const breath = 0.02 * Math.sin(dev.ph) * live, free = 1 - s.calm, rr = RING * Math.sqrt(wx * wx + wz * wz);
    const reach = (rr - 0.62 + 0.36 * s.out * (1 - s.wedge) + 0.38 * s.wedge + breath) * free + 0.36 * s.calm, hy = (5.2 - 0.18 * (1 - s.out) - 0.3 * s.wedge + breath) * free + 4.82 * s.calm;
    const dx = reach - HUB_R, dy = hy - HUB_Y, dd = Math.max(0.06, Math.min(L1 + L2 - 0.01, Math.sqrt(dx * dx + dy * dy)));
    const base = Math.atan2(dy, dx), u1 = base + Math.acos(Math.max(-1, Math.min(1, (L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd))));
    const ex = HUB_R + L1 * Math.cos(u1), ey = HUB_Y + L1 * Math.sin(u1), u2 = Math.atan2(hy - ey, reach - ex);
    const sa = Math.sin(a), ca = Math.cos(a);
    P[0] = a; P[1] = u1; P[2] = sa * HUB_R; P[3] = HUB_Y; P[4] = CZ + ca * HUB_R; limb(M[B_ARM]);
    P[1] = u2; P[2] = sa * ex; P[3] = ey; P[4] = CZ + ca * ex; limb(M[B_FORE]);
    P[1] = 0.35 * (1 - s.out) - 0.15 - 0.75 * s.wedge - 1.1 * s.calm; P[2] = sa * reach; P[3] = hy; P[4] = CZ + ca * reach; limb(M[B_HAND]);
    s.w0 = w0;
  },

  tubes(dev, v, f, muf, stirs) {
    const s = v.s, dt = f.dt, t = f.t, M = v.M, live = s.live, w0 = s.w0, free = 1 - s.calm;
    // 3. the tubes: a slow draught through all of them; a struck one swings and shivers and its light burns down
    const bc = v.bands.instanceColor.array, bm = v.bands.instanceMatrix.array, day = dev.glowK * (0.13 + 0.03 * live), jam = Math.round(w0 / TAU * N) & 15;
    let nw = 0, nb = N + 7;
    for (let i = 0; i < N; i++) {
      const tau = v.tau[i] += dt, L = LEN[i], hz = 3.13 / Math.sqrt(L + 0.34), off = muf >> i & 1;
      let th = 0.010 * free * s.air * Math.sin(t * 0.63 + i * 0.55 + dev.seed) * (0.55 + 0.45 * Math.sin(t * 0.11 + i));
      if (tau < 6) th += (0.075 / (0.6 + 0.4 * L)) * (off ? 0.4 : 1) * Math.exp(-0.75 * tau) * Math.sin(hz * tau);
      if (tau < 0.5) th += 0.0016 / L * Math.sin(tau * 113) * (1 - tau * 2);
      if (i === jam) th -= s.wedge * 0.085;                                     // (the one the arm is shut against, out of line)
      P[0] = TA[i]; P[1] = th; P[2] = TX[i]; P[4] = TZ[i]; swing(M[i]);
      // its light: a stroke, then two seconds of dusk (the light rule: at most 0.2 a frame either way)
      const stroke = off || tau > 5 ? 0 : dev.glowK * Math.exp(-1.35 * Math.max(0, tau - 0.12));
      v.lit[i] += glowStep((off ? 0 : Math.min(1, day + 1.1 * stroke)) - v.lit[i]);
      v.run[i] += glowStep((stroke < 0.02 ? 0 : 0.8 * stroke) - v.run[i]);
      const e = M[i].elements, bx = TX[i], bz = TZ[i];
      bc[i * 3 + 1] = v.lit[i];
      Q[0] = RAD[i] * 1.18 + 0.004; Q[1] = 1; Q[2] = bx; Q[3] = TOP - L + 0.36; Q[4] = bz; band(bm, i, e);       // (a hand's breadth over its mouth)
      let k = v.slot[i];                                                        // (a taller sign up its shaft, while the stroke is in it: one of nine, its own till it is dark)
      if (k < 0 && v.run[i] > 0.004) for (let c = 0; c < 9 && k < 0; c++) if (v.owner[c] < 0) { v.owner[c] = i; v.slot[i] = k = c; }
      if (k >= 0) {
        bc[(N + 7 + k) * 3 + 1] = v.run[i];
        if (v.run[i] > 0.004) { Q[0] = RAD[i] * 1.22 + 0.006; Q[1] = 2.1; Q[3] = TOP - L + 0.8; band(bm, N + 7 + k, e); if (N + 7 + k >= nb) nb = N + 8 + k; }
        else { v.owner[k] = -1; v.slot[i] = -1; bc[(N + 7 + k) * 3 + 1] = 0; }
      }
      if (off && f.full) { Q[0] = RAD[i] * 1.3; Q[1] = 0.5 + L * 0.17; Q[2] = bx; Q[3] = TOP - L * 0.56; Q[4] = bz; band(v.wraps.instanceMatrix.array, nw++, e); }
    }
    // (the spine's lumens: they breathe with the drum's creep, and rise a little while a peal is on)
    const vein = dev.glowK * ((f.full ? 0.46 : 0.8) + 0.07 * live * (1 + Math.sin(dev.ph)) + 0.12 * s.hold);
    s.dim += glowStep(vein - s.dim);
    for (let i = N; i < N + 7; i++) bc[i * 3 + 1] = s.dim;
    v.bandDv.uI += 0.18 * glowStep((stirs ? 1 : 0.3) - v.bandDv.uI);      // (slowly: it multiplies signs that are stepping too)
    v.bands.count = nb;
    v.bands.instanceMatrix.needsUpdate = true; v.bands.instanceColor.needsUpdate = true;
    if (!f.full) return;
    v.wraps.visible = nw > 0;
    if (nw) { v.wraps.count = nw; v.wraps.instanceMatrix.needsUpdate = true; }
  },

  pull(dev, v, f, held) {
    const s = v.s, t = f.t, live = s.live;
    // 4. the pull: a light leaves the drum before the hammer falls and is at the collar as it does, for every second stroke (the light rule: past
    // no point more than twice a second), put out before the next is sent; over a wedge it stands dammed at the drum
    const pull = v.pull, c = s.clock - LEAD - STRIKE + RUN, j = Math.floor(c / (2 * STRIKE)), u = (c - j * 2 * STRIKE) / RUN;
    const want = held ? -2 : j >= 0 && 1 + 2 * j < v.n && u < 1.06 ? j : -1;
    if (want !== -1 && want !== v.bead && pull.uInner < 0.02) v.bead = want;
    if (want === -1 && pull.uInner < 0.02) v.bead = -1;
    const on = want !== -1 && want === v.bead;
    if (v.bead === -2) pull.uFront = DAM + 0.03 * Math.sin(t * 1.3);
    else if (on) pull.uFront = Math.max(0.02, u * PULL);
    pull.uInner += glowStep((on ? (held ? 0.75 : 0.9) * dev.glowK : 0.001) - pull.uInner);
    pull.uI += glowStep((0.1 + 0.26 * live + 0.3 * s.hold) * dev.glowK * (1 - 0.8 * s.wedge) - pull.uI);
    v.web.uPh = dev.ph; v.web.uAmp = 0.01 + 0.02 * live;
    v.web.uInner += glowStep((0.06 + 0.16 * s.air + 0.45 * s.hold) * dev.glowK - v.web.uInner);
  },

  // the drum's three rows as they stand: while it is scrambled as the hand left them (st.scr: 1 + twice their eighteen places, the
  // first the lowest; none known: empty), else as the hive pinned them (the clue the panel's lock shows)
  score(v, st) {
    v.clue = st.clue; v.scr = st.scr;
    const scr = st.scr | 0, rows = st.clue && Array.isArray(st.clue.drum) ? st.clue.drum : [];
    let n = 0;
    for (let i = 0; i < 3; i++) for (let j = 0; j < 6; j++) {
      if (!(scr ? scr >> (1 + i * 6 + j) & 1 : Array.isArray(rows[i]) ? rows[i][j] : rows[i * 6 + j])) continue;
      v.own[n * 2] = (i * 4 + 1) / 12 * TAU; v.own[n * 2 + 1] = (j - 2.5) / 6 * DRUM_L * 0.86; n++;
    }
    v.rows = n;
  },
  // every loose pin where it is: turning with the barrel (s.dr), and s.loose of the way to where the hand that scrambled it left it
  stand(v) {
    const m = v.pins.instanceMatrix.array, dr = v.s.dr, w = smooth(v.s.loose);
    let o = 0;
    for (let i = 0; i < v.rows; i++, o += 16) {
      const u = v.own[i * 2] + dr, c = Math.cos(u), q = Math.sin(u);
      Q[0] = v.own[i * 2 + 1]; Q[1] = DRUM[1] + c * DRUM_R * 0.97; Q[2] = DRUM[2] + q * DRUM_R * 0.97; Q[3] = 0; Q[4] = c; Q[5] = q; Q[6] = 1; Q[7] = 1; pin(m, o);
    }
    for (let i = 0; i < PINS.length; i++, o += 16) {
      const p = PINS[i], u = p.u + dr, c = Math.cos(u), q = Math.sin(u), y0 = DRUM[1] + c * DRUM_R * 0.97, z0 = DRUM[2] + q * DRUM_R * 0.97;
      if (p.lies) {                                                          // (out of its socket, over the lip, down into the trough)
        const h = 0.16 * Math.sin(Math.PI * w), ax = Math.cos(p.l[3]), az = Math.sin(p.l[3]);
        Q[0] = p.x + (p.l[0] - p.x) * w; Q[1] = y0 + (p.l[1] - y0) * w + h; Q[2] = z0 + (p.l[2] - z0) * w; Q[3] = ax * w; Q[4] = c * (1 - w) + 0.12 * w; Q[5] = q * (1 - w) + az * w; Q[6] = 1;
      } else {
        const d = p.a * w, e = p.b * w, uu = u + e;
        Q[0] = p.x; Q[1] = y0 + c * p.up * w * 2; Q[2] = z0 + q * p.up * w * 2; Q[3] = Math.sin(d); Q[4] = Math.cos(d) * Math.cos(uu); Q[5] = Math.cos(d) * Math.sin(uu); Q[6] = 1 + 0.25 * w;
      }
      Q[7] = 0.8; pin(m, o);
    }
    v.pins.count = o / 16; v.pins.instanceMatrix.needsUpdate = true;
  },

  // the peal (fx.js has sounded it): the strokes the arm is to go through
  onFx(D, dev, v, m) {
    if (!v || m.kind !== 'hollow_peal' || !Array.isArray(m.seq)) return;
    let n = 0;
    for (let k = 0; k < m.seq.length && n < 12; k++) { const i = Number(m.seq[k]); if (Number.isInteger(i) && i >= 0 && i < N) v.seq[n++] = i; }
    if (!n || dev.st.wedge || dev.st.still === 1) return;
    v.n = n; v.k = 0; v.bead = -1; v.s.clock = 0.001; v.s.from = v.s.arm; v.s.to = ANG[v.seq[0]];
  },
};
export default KIND;

// a ring round a tube's shaft, moved with the tube: Q its radius, its height, where on the tube at rest (x, y, z)
const Q = new Float64Array(9);
function band(m, n, e) {
  const r = Q[0], h = Q[1], x = Q[2], y = Q[3], z = Q[4], o = n * 16;
  m[o] = e[0] * r; m[o + 1] = e[1] * r; m[o + 2] = e[2] * r; m[o + 3] = 0;
  m[o + 4] = e[4] * h; m[o + 5] = e[5] * h; m[o + 6] = e[6] * h; m[o + 7] = 0;
  m[o + 8] = e[8] * r; m[o + 9] = e[9] * r; m[o + 10] = e[10] * r; m[o + 11] = 0;
  m[o + 12] = e[0] * x + e[4] * y + e[8] * z + e[12]; m[o + 13] = e[1] * x + e[5] * y + e[9] * z + e[13]; m[o + 14] = e[2] * x + e[6] * y + e[10] * z + e[14]; m[o + 15] = 1;
}
// a pin: Q its foot (x, y, z), the way it points, its length, its girth
function pin(m, o) {
  const dx = Q[3], dy = Q[4], dz = Q[5], h = Q[6], r = Q[7], l = 1 / Math.sqrt(dx * dx + dy * dy + dz * dz), a = dx * l, b = dy * l, c = dz * l;
  const n = Math.sqrt(a * a + b * b), sx = n < 0.05 ? 1 : b / n, sy = n < 0.05 ? 0 : -a / n;                                  // (a side square to it)
  m[o] = sx * r; m[o + 1] = sy * r; m[o + 2] = 0; m[o + 3] = 0;
  m[o + 4] = a * h; m[o + 5] = b * h; m[o + 6] = c * h; m[o + 7] = 0;
  m[o + 8] = sy * c * r; m[o + 9] = -sx * c * r; m[o + 10] = (sx * b - sy * a) * r; m[o + 11] = 0;
  m[o + 12] = Q[0]; m[o + 13] = Q[1]; m[o + 14] = Q[2]; m[o + 15] = 1;
}

// its voice: the draught in sixteen bores, and what the tubes keep of a peal after the strokes are gone (louder or softer by its
// own `peal` cosmetic: what you alone hear)
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o1 = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; lp.type = 'lowpass'; lp.frequency.value = 420;
    o1.type = 'triangle'; o1.frequency.value = 98 + dev.seed % 5; o2.type = 'sine'; o2.frequency.value = (98 + dev.seed % 5) * 1.498;
    o1.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o1.start(); o2.start();
    dev.snd = { gain, nodes: [o1, o2, lp, gain] };
  }
  let w = 0;
  if (v) for (let i = 0; i < N; i++) if (v.tau[i] < 8) w += Math.exp(-0.5 * v.tau[i]);
  const p = dev.cfg && Number.isFinite(dev.cfg.peal) ? c01(dev.cfg.peal) : 0.7;
  dev.snd.gain.gain.setTargetAtTime(k * (0.008 * (v ? 1 - 0.8 * v.s.calm : 1) + 0.05 * p * Math.min(1, w * 0.4)), c.currentTime, 0.3);
}

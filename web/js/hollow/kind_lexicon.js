// kind_lexicon.js - the Lexicon Well: the listening hook. One spine grows out of a root behind the seat, climbs over her head
// and bends down to hold a hopper of black plates; the seat is a scuted saddle on a tail of the same root; a second, small
// spine rises before her and carries a tray. Things from the Vault Hall drop one by one down the throat in the hook into the
// hopper; three tendrils take one at a time and set it on the tray; an ear of cartilage on a coiled root, off to her left,
// listens to what she calls it; then the tray tips and one of five ringed throats, fanned at five heights, takes the thing.
//
// WHAT EACH PART SHOWS: the parcels in the hopper - st.q less the one on the tray; the thing on the tray - st.it, the very
// thing; the tray's tilt, the open lid and the lit plaque - st.rt (0 food, 1 tools, 2 medicine, 3 coins, 4 valuables; -1 not
// yet); the tray stuck halfway - st.jam; the plaques' glyphs one place on - st.swap; the plaques lit in turn - st.clue (the
// lock's order); the ear's bearing and its light - does it ask (st.on, power, her hold's `ask`), does she speak; its greying
// - st.salt; the thread along the hook - does the Well run.
import * as THREE from 'three';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { rawCol, setHex, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, conduit, carapace, spineColumn, horn, box, seatGeo } from './biomech.js';
import { glyphWord } from './panel_math.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { SEAT_Y, SEAT_Z, PLATE } from './pose_lexicon.js';
import { makeItemMesh } from '../itemmesh.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z to her back (she faces -z)
const SPINE = [[0.12, -0.02, 0.74], [0.1, 0.45, 0.8], [0.03, 1.05, 0.72], [-0.06, 1.7, 0.56], [-0.17, 2.35, 0.46], [-0.27, 2.9, 0.22], [-0.3, 3.12, -0.24],
  [-0.28, 3.0, -0.72], [-0.2, 2.74, -1.0]];
const THROAT = [[0, 3.56, 0], [0, 3.34, -0.14], [0, 3.15, -0.52], [0, 3.0, -0.9], [0, 2.82, -1.06]];     // (the hall's own chute ends at y 3.5)
const HOP = [0, 2.0, -1.06];                       // the hopper's mouth
const TRAY = [0, 1.06, -1.09], TRAY_W = 0.42, TRAY_D = 0.3, TRAY_REST = 0.2;     // (tilted a little toward her)
const STEM = [[0.06, -0.02, -1.14], [0.12, 0.3, -1.02], [0.05, 0.7, -1.16], [0, 1.0, -1.1]];
// the five throats, left to right as she sees them: mouth, its radius (no two at one height)
const GUL = [[-0.62, 1.05, -1.16, 0.1], [-0.36, 0.88, -1.38, 0.125], [-0.02, 0.72, -1.48, 0.13], [0.34, 0.94, -1.4, 0.115], [0.62, 1.16, -1.14, 0.1]];
const EAR = [-0.84, 0.94, 0.06];                   // where the ear turns
const EAR_PATH = [EAR, [-0.96, 1.26, -0.12], [-0.97, 1.54, -0.32], [-0.86, 1.68, -0.45], [-0.7, 1.71, -0.52]];
// the ear's fan: the bearing of each of its seven spokes about the horn's axis, and its length (no two alike)
const FAN = [[0.15, 0.26], [1.0, 0.205], [1.8, 0.24], [2.75, 0.18], [3.7, 0.215], [4.5, 0.19], [5.4, 0.25]];
const LOCK = 'plaques';                            // the order lock whose toggles wear the same glyphs (dev_lexicon.py)
const Q_MAX = 9, NT = 3, NS = 4;                   // parcels drawn; tendrils, and pieces in each
// the skinned pieces: 0..11 the tendrils, 12 the tray, 13 the ear, 14..18 the lids, 19, 20 the cuffs
const B_TRAY = NT * NS, B_EAR = B_TRAY + 1, B_LID = B_EAR + 1, B_CUFF = B_LID + GUL.length;

// a gullet's axis: from its mouth up and toward the tray
const AX = GUL.map(([x, y, z]) => new THREE.Vector3(0 - x * 0.75, 0.95, -0.8 - z).normalize());
const lidHinge = GUL.map((g, i) => {               // the far side of the mouth, and the axis the lid turns about
  const n = AX[i], out = new THREE.Vector3(g[0], 0, g[2] + 0.9).normalize(), t = new THREE.Vector3().crossVectors(n, out).normalize(), o = new THREE.Vector3().crossVectors(t, n).normalize();
  return { p: new THREE.Vector3(g[0], g[1], g[2]).addScaledVector(o, g[3] * 0.98).addScaledVector(n, 0.012), t };
});

// the brow of each throat: a tablet that hangs outside the rim, toward whoever stands before the Well, and its frame
const BROW = GUL.map((g, i) => {
  const d = new THREE.Vector3(g[0] * 0.5, 0, g[2] + 0.45).normalize(), n = d.clone().addScaledVector(AX[i], 0.3).normalize();
  const x = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), n).normalize(), y = new THREE.Vector3().crossVectors(n, x);
  const p = new THREE.Vector3(g[0], g[1], g[2]).addScaledVector(d, g[3] * 1.08 + 0.045).addScaledVector(AX[i], -0.05);
  return { p, n, m: new THREE.Matrix4().makeBasis(x, y, n) };
});

// parcels in the hopper: where each lies (x, y, z, turn, size)
const PARCEL = [[-0.05, 2.36, -1.07, 0.3, 0.8], [0.05, 2.43, -1.02, 1.2, 0.95], [-0.09, 2.5, -1.00, 2.0, 1.0], [0.08, 2.53, -1.12, 0.8, 1.05], [-0.04, 2.59, -1.14, 2.7, 0.9],
  [0.0, 2.63, -0.97, 0.1, 1.1], [0.12, 2.65, -1.00, 1.6, 0.85], [-0.13, 2.67, -1.09, 2.3, 1.0], [0.04, 2.73, -1.09, 1.0, 0.95]];
const parcel = () => mergeX([box(0.13, 0.085, 0.1, [0, 0, 0]), box(0.136, 0.091, 0.018, [0, 0, 0.012]), box(0.02, 0.091, 0.106, [-0.02, 0, 0]), box(0.05, 0.03, 0.02, [-0.02, 0.055, 0.012], [0.2, 0.5, 0.3])]);

// ---- shapes that keep their channels (aT, aW, aK), made once for the kind
const key = (g, k) => { const n = g.attributes.position.count, a = new Float32Array(n).fill(k); g.setAttribute('aK', new THREE.BufferAttribute(a, 1)); return g; };
function trayGeo(q) {
  const w = TRAY_W, d = TRAY_D;
  return mergeX([box(w, 0.018, d, [0, 0, 0]), ...[-1, 1].map((s) => ribBand([[s * w / 2, 0.012, d / 2], [s * (w / 2 + 0.014), 0.03, 0], [s * w / 2, 0.012, -d / 2]], 0.02, { q, tip: 0.8, up: [1, 0, 0] })),
    ribBand([[-w / 2, 0.008, d / 2], [0, 0.026, d / 2 + 0.02], [w / 2, 0.008, d / 2]], 0.017, { q, tip: 0.8, up: [0, 0, 1] }), ...[-0.32, 0, 0.32].map((x) => box(0.012, 0.012, d * 0.9, [x * w, 0.012, 0]))]);
}
// the ear: a long horn that opens into a fan of seven spokes, webbed between them, its rim notched where a spoke stands out,
// two ridges round its floor
function earGeo(q) {
  const at = (k, f) => earAt(FAN[k % 7][0], FAN[k % 7][1] * f, 0.05 * f * f), n = FAN.length, list = [horn(EAR_PATH, { q, r0: 0.045, r1: 0.085, flare: 2, radial: 8, segs: 13 })];
  for (let k = 0; k < n; k++) {
    const line = (j) => [at(j, 0.3), at(j, 0.62), at(j, 0.9)];
    list.push(ribBand([at(k, 0.28), at(k, 0.65), at(k, 1.04)], 0.016, { q: q * 0.6, segs: 26, tip: 0.2, up: ear3(EAR_D) }), webbing(line(k), line((k + 1) % n), { nu: 6, nv: 4, q, sag: 0.022, sagDir: ear3(EAR_D).map((x) => -x) }));
  }
  if (q > 0.7) for (const f of [0.5, 0.74]) { const ring = []; for (let k = 0; k < n; k++) { const a = at(k, f + (k % 2) * 0.05), b = at(k + 1, f + ((k + 1) % 2) * 0.05); ring.push(a, a.map((x, i) => (x + b[i]) / 2 - EAR_D.getComponent(i) * 0.012)); } list.push(sweep(ring, 0.009, { closed: true, radial: 4, segs: 14 })); }
  return mergeX(list);
}
// a cuff: a low strap over the wrist whose two ends grow out of the edges of the small plate under it (that plate toward +x;
// girth 1: her forearm is a box of 1 each way)
function cuffGeo() {
  const path = [];
  for (let i = 0; i <= 16; i++) { const a = 0.8 + i / 16 * (TAU - 1.6), r = 1.04 / Math.pow(Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))), 0.9); path.push([Math.cos(a) * r, 0, Math.sin(a) * r]); }
  const strap = sweep(path, 0.42, { radial: 6, nseg: 14, cap: true, up: [0, 1, 0], profile: (a) => [Math.cos(a), 0.17 * Math.sin(a)] });
  const plate = [box(0.12, 1.5, 1.7, [1.1, 0, 0]), box(0.16, 0.9, 0.5, [1.12, 0, 0.92]), box(0.16, 0.9, 0.5, [1.12, 0, -0.92])];
  return mergeX([strap, ...plate, ...[-0.55, 0, 0.55].map((y) => box(0.05, 0.12, 1.5, [1.02, y, 0]))]);
}
// a point of the ear's fan: r off the horn's axis at the bearing a, f metres out of its mouth; the axis itself; a ring round it
const EAR_C = new THREE.CatmullRomCurve3(EAR_PATH.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
const EAR_D = EAR_C.getTangentAt(1), EAR_U = new THREE.Vector3(0, 1, 0).addScaledVector(EAR_D, -EAR_D.y).normalize(), EAR_W = new THREE.Vector3().crossVectors(EAR_D, EAR_U);
const ear3 = (p) => [p.x, p.y, p.z];
function earAt(a, r, f) { return ear3(EAR_C.getPointAt(1).addScaledVector(EAR_U, Math.cos(a) * r).addScaledVector(EAR_W, Math.sin(a) * r).addScaledVector(EAR_D, f)); }
function earRing(f, r, n = 14) { const out = []; for (let i = 0; i < n; i++) { const a = i / n * TAU; out.push(earAt(a, r * (1 + 0.1 * Math.sin(a * 2 + 0.6)), f)); } return out; }
function shapes(g) {
  if (g.lexSkin) return;
  const list = [];
  for (let i = 0; i < NT; i++) for (let s = 0; s < NS; s++) {
    const r0 = 1 - s * 0.2, r1 = 1 - (s + 1) * 0.2;                              // (a unit piece, y -0.5..0.5: _spanM gives its length and girth)
    list.push(key(sweep([[0, -0.52, 0], [0, 0, 0], [0, 0.52, 0]], (t) => (r0 + (r1 - r0) * t) * (1 + 0.32 * Math.exp(-(((t - 0.06) / 0.07) ** 2))), { radial: 5, nseg: 4, cap: true }), i * NS + s));
  }
  list.push(key(trayGeo(1), B_TRAY), key(earGeo(1), B_EAR));
  GUL.forEach((gu, i) => {                                                           // a lid: five pointed scales meeting in a low peak, lying from its hinge (0) inward (-z)
    const L = latheX([[0, 0.34], [0.55, 0.2], [1.02, 0.02], [1.06, -0.05], [0, -0.02]], { seg: 5, q: 1 });
    list.push(key(mergeX([L, box(0.5, 0.16, 0.22, [0, 0, 1.02])]).scale(gu[3], gu[3] * 0.8, gu[3]).translate(0, 0, -gu[3]), B_LID + i));
  });
  for (let s = 0; s < 2; s++) list.push(key(cuffGeo(), B_CUFF + s));
  g.lexSkin = mergeX(list);
  g.lexParcel = parcel();
  // the ear's light: two uneven rings on the floor of the fan and a small one in the horn's mouth
  g.lexEar = mergeX([[0.02, 0.105, 0.0055], [0.006, 0.066, 0.0045], [-0.02, 0.045, 0.004]].map(([f, r, w]) => sweep(earRing(f, r), w, { closed: true, radial: 4, segs: 14 })));
  // the life in it: a thread of light on the hook's inner side, from her shoulders to the hopper, thick and thin, and a ring
  // at the hopper's foot where the thing comes out
  const seam = [];
  for (let i = 0; i <= 14; i++) { const a = spineAt(0.26 + 0.68 * i / 14), b = spineAt(0.28 + 0.68 * i / 14), l = Math.hypot(b.y - a.y, b.z - a.z) || 1, k = 0.13 - 0.055 * i / 14; seam.push([a.x + 0.05, a.y + (b.z - a.z) / l * k, a.z - (b.y - a.y) / l * k]); }
  g.lexThread = mergeX([sweep(seam, (t) => 0.0125 + 0.006 * Math.sin(t * 19), { radial: 4, segs: 9 }), sweep(pathArc([0, 2.045, HOP[2]], 0.088, 0, TAU, 12), 0.008, { closed: true, radial: 4, segs: 12 })]);
  const p = [0, 1, 2].map((i) => new THREE.PlaneGeometry(1, 1).translate(0, 0, (i - 1) * 0.022));
  g.lexThing = mergeX(p); g.lexCube = new THREE.BoxGeometry(0.6, 0.6, 0.6);
}

// ---- the thing on the tray: the game's own picture of it (itemmesh.js), its material kept for the last 16 kinds of thing
const THINGS = new Map();
const HORN = '#ffe2ac', HEX = /^#[0-9a-f]{6}$/i;                                     // the horn's glow as its look declares it
const look = (x, d) => (typeof x === 'number' && x >= 0 && x <= 1 ? x : d);
function thingOf(k) {
  let t = THINGS.get(k);
  if (t) { THINGS.delete(k); THINGS.set(k, t); return t; }
  t = { mat: null, cube: false };
  try {
    const m = makeItemMesh({ k }, 1).children[0], map = m && m.material && m.material.map;
    if (map) { t.cube = m.geometry.type === 'BoxGeometry'; t.mat = new THREE.MeshBasicMaterial({ map, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide, forceSinglePass: true }); }
    if (m) { m.geometry.dispose(); m.material.dispose(); }
  } catch (err) { t.mat = null; }                                                     // (no picture of it: a parcel lies there)
  THINGS.set(k, t);
  if (THINGS.size > 16) { const [k0, t0] = THINGS.entries().next().value; THINGS.delete(k0); if (t0.mat) t0.mat.dispose(); }
  return t;
}

// ---- scratch of frame(): nothing is made there
const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion();
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1), ONE = new THREE.Vector3(1, 1, 1), SC = new THREE.Vector3(1, 1, 1);
const EAR_BACK = new THREE.Matrix4().makeTranslation(-EAR[0], -EAR[1], -EAR[2]);
const M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4();
const ROOTS = [new THREE.Vector3(-0.085, 2.06, -1.02), new THREE.Vector3(0.085, 2.07, -1.03), new THREE.Vector3(0.01, 2.06, -1.15)];
const OFF = [new THREE.Vector3(-0.1, 0.05, 0.02), new THREE.Vector3(0.11, 0.06, 0.0), new THREE.Vector3(0.01, 0.09, -0.08)];
const HANG = [new THREE.Vector3(-0.17, 1.74, -1.0), new THREE.Vector3(0.2, 1.66, -1.09), new THREE.Vector3(0.03, 1.78, -1.26)];
const BULGE = [new THREE.Vector3(-0.2, 0.02, 0.06), new THREE.Vector3(0.22, 0, 0.02), new THREE.Vector3(0.05, 0.03, -0.24)];
const TRAY_V = new THREE.Vector3(...TRAY), EAR_V = new THREE.Vector3(...EAR), HOP_V = new THREE.Vector3(...HOP);
const GUL_V = GUL.map((g) => new THREE.Vector3(g[0], g[1], g[2]));
const HANDS = new THREE.Vector3(0.5, 1.3, -1.42);  // where a Drone holds its load out to the tendrils
const RIM = lidHinge[4].p.clone().addScaledVector(AX[4], 0.01), NECK = new THREE.Vector3(...GUL[4]).addScaledVector(AX[4], -0.2);     // the outer throat: its lid's hinge, its neck
const TILT = GUL.map((g) => { const x = g[0], z = g[2] - TRAY[2], l = Math.hypot(x, z) || 1; return [z / l, x / l]; });   // the way the tray tips for each throat
const PLATES = [-1, 1].map((s) => new THREE.Vector3(s * PLATE.x, SEAT_Y + PLATE.y - 0.06, SEAT_Z + PLATE.z + 0.06));
// (a turn about one axis written in place: a computed number passed to three's setters is a new heap number)
const aim = new Float64Array(1);
const turnX = (q) => { const a = aim[0] * 0.5; q.x = Math.sin(a); q.y = 0; q.z = 0; q.w = Math.cos(a); };
const turnY = (q) => { const a = aim[0] * 0.5; q.x = 0; q.y = Math.sin(a); q.z = 0; q.w = Math.cos(a); };
const turnZ = (q) => { const a = aim[0] * 0.5; q.x = 0; q.y = 0; q.z = Math.sin(a); q.w = Math.cos(a); };
// (a glow moved toward aim[0], at most 0.2 a frame - the light rule, glowStep's - and written here: a step returned is a number too)
const glowTo = (dv) => { const d = aim[0] - dv.uI; dv.uI += d > 0.2 ? 0.2 : d < -0.2 ? -0.2 : d; };
const FALL = 0.5, DROPS = 8;                       // a parcel's way down the throat: its time (s), the points it passes
const scaleTo = (v) => { const a = aim[0]; v.x = a; v.y = a; v.z = a; };

const KIND = {
  tier: 'standard', at: [0, 1.5, -0.2], far: true, batch: true,
  seats: [seat(0, SEAT_Y, SEAT_Z)], pose: 'lexicon',
  standin: { on: 'speak', off: 'watch', night: 'doze', mix: [['silence', 0.2], ['talk', 0.2]] },
  demo: { st: { on: 1, it: 'iron_knife', rt: -1, q: 6, salt: 0 }, st2: { on: 1, it: 'bread', rt: 3, q: 2, salt: 0 }, occ: 1 },
  reads: ['on', 'it', 'rt', 'q', 'salt', 'swap', 'jam'],
  budget: { draws: 9, drawsFar: 3, tris: 14000 },
  view: [1.62, 5.7, 0.06, 0.62, 2.4], detail: [0, 1.15, -0.95, 1.7, 0.75, 0.3], cam: [4.6, 1.9, -0.12],
  beacons: [[TRAY[0], TRAY[1] + 0.35, TRAY[2], 0.7, 'glow'], [-0.7, 1.71, -0.52, 0.4, 'glow']],
  pick: [[-1, 0, -1.7, 0.86, 1.3, 0.95], [-0.95, 1.3, -1.3, 0.5, 3.4, 0.8]],
  // a unit's hands, always on the machine and before her knees: a load held out to the tendrils; the outer throat's lid, its neck
  service: { carry: ['carry', [HANDS.x, HANDS.y, HANDS.z], 'crate'], unjam: ['tend', [RIM.x, RIM.y, RIM.z]], restart: ['tend', [RIM.x, RIM.y, RIM.z]], repair: ['tend', [RIM.x, RIM.y, RIM.z]], service: ['tend', [NECK.x, NECK.y, NECK.z]] },
  // the loading arms': what is named leaves over the lip of the outer throat; a load comes where the Drones hold theirs (both
  // open from above, out before her knees)
  out: [GUL[4][0] + 0.02, GUL[4][1] + 0.08, GUL[4][2] - 0.06], in: [HANDS.x, HANDS.y, HANDS.z],
  sound: { r: 13, fn: 'lexicon' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = far ? bone : [], qb = far ? q : 0.55;          // (far off sinew and bone are one)
    // a scute: a pointed leaf of chitin from its root to its tip, keeled, broad across `up`
    const scute = (path, w, up, k = 0.2) => chitin.push(ribBand(path, w, { q: far ? 0.45 : 0.7, k, keel: 0.8, up, segs: 22, maxSegs: 9, radial: 8, twist: 0, width: (t) => (0.45 + 1.1 * t - 1.0 * t * t * t) * (t > 0.7 ? 1 - ((t - 0.7) / 0.3) ** 1.6 * 0.93 : 1) }));
    // the hook: one spine, from the root over her head to the hopper
    if (far) bone.push(sweep(SPINE, (t) => 0.125 - 0.06 * t, { radial: 5, segs: 5, knot: 0.35, q: 1 }));
    else {
      const sp = spineColumn(SPINE, { q: 0.3, pitch: 0.33, scale: (t) => 1.25 - 0.62 * t, vert: { r: 0.092, h: 0.12, proc: 0.12, trans: 0.07 }, back: [0, 0, 1] });
      bone.push(sp.bone); chitin.push(sp.discs); sinew.push(sp.ligament);
    }
    chitin.push(rootFlare([0.12, 0, 0.74], [0, 1, 0], 0.13, { q: qb, seed: 6, spread: 2.4, h: 0.34, roots: 7 }));
    // two roots run round the seat to the small spine before her: one body
    for (const s of [-1, 1]) chitin.push(sweep([[0.12 + s * 0.14, 0.08, 0.7], [s * 0.6, 0.05, 0.35], [s * 0.64, 0.045, -0.35], [s * 0.4, 0.05, -0.92], [0.06 + s * 0.05, 0.1, -1.12]], (t) => 0.055 - 0.02 * Math.sin(Math.PI * t), { q: qb, radial: 6, segs: 6, knot: 0.25 }));
    // the seat: a banded tail out of the great root, risen under her; pointed scutes round its head, a ribbed hide on it. It
    // is narrow and open beside and below: a skirt hangs free of it
    chitin.push(carapace([[0.1, 0.13, 0.68], [0.05, 0.12, 0.36], [0.01, 0.13, 0.08], [0, 0.23, -0.14], [0, 0.49, -0.26]], (t) => 0.135 - 0.03 * Math.sin(Math.PI * t), { n: far ? 4 : 8, q: far ? 0.3 : 0.45, keel: 0.35, flare: 0.22, up: [0, 1, 0] }));
    [[-2.75, 0.3], [-1.95, 0.22], [-1.1, 0.24], [-0.3, 0.32], [0.65, 0.2], [2.35, 0.25]].forEach(([a, dy]) => {
      const c = Math.cos(a), z = Math.sin(a);
      scute([[c * 0.165, 0.535, -0.262 + z * 0.15], [c * 0.185, 0.45, -0.262 + z * 0.165], [c * 0.14, 0.53 - dy, -0.25 + z * 0.13]], 0.085, [-z, 0, c]);
    });
    const chair = seatGeo('stool', { q: far ? 0.3 : 0.55, h: SEAT_Y - 0.01 });
    sinew.push(chair.pad.scale(0.78, 1, 0.76).translate(0, 0, SEAT_Z + 0.022)); chair.frame.dispose();
    if (!far) for (const [z, w] of [[-0.12, 0.17], [-0.03, 0.195], [0.06, 0.2], [0.15, 0.175]]) bone.push(sweep([[-w, 0.505, SEAT_Z + z], [-w * 0.6, 0.548, SEAT_Z + z], [w * 0.6, 0.548, SEAT_Z + z], [w, 0.505, SEAT_Z + z]], 0.012, { q: 1, radial: 4, nseg: 5, cap: true }));
    for (const s of [-1, 1]) chitin.push(sweep([[s * 0.05, 0.26, -0.16], [s * 0.2, 0.17, -0.24], [s * 0.38, 0.06, -0.3], [s * 0.64, 0.03, -0.3 + s * 0.05]], (t) => 0.05 - 0.018 * t, { q: qb, radial: 6, segs: 9, knot: 0.17 }));
    // a rail for her feet, and a thin rung behind it, a little higher, for short legs
    bone.push(sweep([[-0.63, 0.05, -0.5], [-0.36, 0.27, -0.66], [0, 0.294, -0.69], [0.36, 0.27, -0.66], [0.63, 0.05, -0.5]], 0.026, { q: qb, radial: 6, segs: 9, knot: 0.2 }));
    if (!far) sinew.push(sweep([[-0.37, 0.265, -0.65], [-0.17, 0.319, -0.47], [0.17, 0.319, -0.47], [0.37, 0.265, -0.65]], 0.013, { q: 1, radial: 4, nseg: 7 }));
    // her back: seven unequal scutes, one over the next like a pangolin's, off the spine and down toward the small of her back
    for (const [x, y, z, h, w, l] of [[0.0, 0.94, 0.05, 0.4, 0.17, 0.02], [-0.045, 1.2, 0.13, 0.42, 0.2, -0.03], [0.05, 1.45, 0.21, 0.4, 0.175, 0.03], [-0.035, 1.69, 0.29, 0.38, 0.14, -0.02], [0.02, 1.92, 0.34, 0.36, 0.105, -0.06], [-0.24, 1.14, 0.17, 0.36, 0.095, 0.07], [0.25, 1.24, 0.19, 0.44, 0.105, -0.08]])
      scute([[x + l, y + h, z + 0.2], [x + l * 0.5, y + h * 0.55, z + 0.055], [x, y, z]], w, [1, 0, 0], 0.3);
    const ribs = [];
    [[0.24, 1.12, 0.35, 0.2], [0.315, 1.44, 0.4, 0.2], [0.395, 1.78, 0.32, 0.27]].forEach(([t, y, x, z], i) => {
      for (const s of [-1, 1]) {
        const a = spineAt(t), w = s < 0 && i === 2 ? 0.62 : 1;                         // (one is short: broken, and bound)
        const path = [[a.x + s * 0.03, a.y, a.z - 0.03], [s * x * 0.72 * w, y + 0.05, 0.5], [s * x * w, y - 0.03, z + 0.13], [s * x * 0.88 * w, y - 0.1, z + 0.02]];
        ribs.push(path); bone.push(ribBand(path, 0.03 - i * 0.003, { q: qb, segs: 11, tip: 0.3, keelSide: s, up: [0, 1, 0] }));
      }
    });
    if (!far) {
      sinew.push(tendonWrap(ribs[4], 0.5, 0.95, 0.028, { q: 0.45, turns: 3 }), webbing(ribs[1], ribs[3], { q: 0.6, sag: 0.05, ties: 2 }), webbing(ribs[0], ribs[2], { q: 0.6, sag: 0.03, ties: 1 }), webbing(ribs[3], ribs[5], { q: 0.6, sag: 0.04, ties: 1 }));
      for (const t of [0.24, 0.395]) { const a = spineAt(t); sinew.push(boneKnot([a.x, a.y, a.z - 0.02], 0.08, { q: 0.5, seed: 11 + (t * 100 | 0) })); }
    }
    // the throat in the hook's crook, from the hall's chute to the hopper, and the bone that grips it
    const th = conduit(THROAT, 0.145, { q: far ? 0.3 : 0.45, ribs: 6, collarEvery: far ? 9 : 0.42, flare: [0.35, 0.3], seed: 8, flutes: 0 });
    chitin.push(th.sheath); if (!far) sinew.push(th.collars); else th.collars.dispose();
    for (const [t, u] of [[0.62, 0.2], [0.76, 0.52], [0.9, 0.86]]) {
      const a = spineAt(t), b = throatAt(u);
      bone.push(ribBand([[a.x, a.y, a.z], [(a.x + b.x) / 2 - 0.03, Math.max(a.y, b.y) + 0.13, (a.z + b.z) / 2], [b.x + 0.13, b.y + 0.06, b.z], [b.x + 0.12, b.y - 0.1, b.z + 0.03]], 0.028, { q: qb, segs: 12, tip: 0.35, up: [0, 0, 1] }));
    }
    // the hopper: black plates below, seven bars above (what waits is seen between them), five pointed scales at its mouth
    const at = (r, y, a) => [Math.cos(a) * r, y, HOP[2] + Math.sin(a) * r];
    chitin.push(latheX([[0.105, 2.02], [0.135, 2.05], [0.15, 2.16], [0.225, 2.3], [0.235, 2.36], [0.215, 2.36], [0.2, 2.31], [0.13, 2.17], [0.1, 2.05]], { seg: 7, q: 1 }).translate(0, 0, HOP[2]));
    bone.push(sweep(pathArc([0, 2.8, HOP[2]], 0.285, 0, TAU, 14), 0.024, { closed: true, q: qb, radial: 6, segs: 10, knot: 0.12 }));
    for (let i = 0; i < 7; i++) {
      const a = (i + 0.5) / 7 * TAU, k = i === 4 ? 0.55 : 1;                            // (one bar gnawed short)
      sinew.push(ribBand([at(0.285, 2.82, a), at(0.295, 2.6, a + 0.08), at(0.232, 2.34 + (1 - k) * 0.3, a + 0.12), ...(k < 1 ? [] : [at(0.165, 2.17, a + 0.1)])], 0.02, { q: qb, segs: 9, tip: 0.4, up: [0, 1, 0] }));
    }
    if (!far) for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + 0.2; chitin.push(ribBand([at(0.13, 2.1, a), at(0.135, 2.02, a), at(0.1, 1.95 - (i % 2) * 0.025, a)], 0.036, { q: 0.55, tip: 0.12, up: [Math.cos(a), 0, Math.sin(a)] })); }
    // the small spine and what it carries: the brackets under her plates
    if (far) bone.push(sweep(STEM, 0.05, { q: 1, radial: 5, segs: 6 }));
    else { const st = spineColumn(STEM, { q: 0.3, pitch: 0.31, scale: (t) => 0.92 - 0.3 * t, vert: { r: 0.088, h: 0.15, proc: 0.08, trans: 0.06 }, back: [0, 0, -1] }); bone.push(st.bone); chitin.push(st.discs); st.ligament.dispose(); }
    sinew.push(rootFlare([0.06, 0, -1.14], [0, 1, 0], 0.085, { q: qb, seed: 14, spread: 2.2, h: 0.2, roots: 6 }));
    for (const s of [-1, 1]) {
      const y = SEAT_Y + PLATE.y - 0.215, z = SEAT_Z + PLATE.z;
      sinew.push(ribBand([[s * 0.05, 0.99, -1.09], [s * 0.27, 0.95, -1.0], [s * 0.4, 0.9, -0.86], [s * PLATE.x, y - 0.015, z + 0.03]], 0.028, { q: qb, segs: 14, tip: 0.8, up: [0, 1, 0] }));
    }
    // the five throats: five-cornered gullets on their own stalks out of one root, ringed with cartilage, a keel down the back
    // of each, and at the rim a brow that carries its glyph
    GUL.forEach(([x, y, z, r], i) => {
      const n = AX[i], path = [[0.06 + x * 0.25, 0.02, -1.14 + (z + 1.3) * 0.25], [x * 0.72, 0.22, z * 0.98], [x * 1.02 - n.x * 0.24, y - 0.34, z - n.z * 0.3], [x - n.x * 0.1, y - n.y * 0.1, z - n.z * 0.1], [x, y, z]];
      const rad = (t) => 0.045 + (r * 0.96 - 0.045) * (Math.exp(4.6 * t) - 1) / (Math.exp(4.6) - 1);
      chitin.push(horn(path, { q: far ? 0.5 : 0.8, r0: 0.045, r1: r * 0.96, flare: 4.6, radial: 5, segs: 9 }));
      const u = lidHinge[i].t, w = new THREE.Vector3().crossVectors(u, n), rim = [], b = BROW[i];
      for (let k = 0; k < 10; k++) { const a = k / 10 * TAU, c = r * (k % 2 ? 0.93 : 1.08); rim.push([x + (u.x * Math.cos(a) + w.x * Math.sin(a)) * c, y + (u.y * Math.cos(a) + w.y * Math.sin(a)) * c, z + (u.z * Math.cos(a) + w.z * Math.sin(a)) * c]); }
      bone.push(sweep(rim, 0.013, { closed: true, q: far ? 0.5 : 0.8, radial: 5, segs: 12 }));
      chitin.push(latheX([[0, 0], [0.084, 0], [0.09, -0.012], [0.06, -0.03], [0, -0.034]], { seg: 5, q: 1 }).rotateX(Math.PI / 2).applyMatrix4(b.m).translate(b.p.x, b.p.y, b.p.z));
      if (far) return;
      sinew.push(latheX([[0.08, 0.002], [0.09, 0.011], [0.103, 0.0], [0.09, -0.024]], { seg: 5, q: 1 }).rotateX(Math.PI / 2).applyMatrix4(b.m).translate(b.p.x, b.p.y, b.p.z));
      const C5 = new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), back = [];
      for (let k = 0; k < 5; k++) {
        const t = 0.3 + k * 0.135 + 0.02 * ((i * 3 + k * 2) % 3), c = C5.getPointAt(t), d = C5.getTangentAt(t), m = new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d)), rr = rad(t);
        sinew.push(latheX([[rr * 0.96, -0.026], [rr + 0.014, 0.002], [rr * 0.98, 0.024]], { seg: 6, q: 1 }).applyMatrix4(m).translate(c.x, c.y, c.z));
      }
      for (let k = 0; k <= 4; k++) { const t = 0.34 + k * 0.155, c = C5.getPointAt(t), k2 = rad(t) + 0.012; back.push([c.x + b.n.x * k2, c.y + b.n.y * k2, c.z + b.n.z * k2]); }
      back.push([b.p.x - b.n.x * 0.03, b.p.y - 0.05, b.p.z - b.n.z * 0.03]);
      bone.push(ribBand(back, 0.015, { q: 0.5, segs: 13, tip: 1.2, head: 0.5, k: 0.6, up: [b.n.z, 0, -b.n.x] }));
    });
    // the ear's root: a limb from the great root, coiled on itself like a snail's shell where the ear turns
    sinew.push(sweep([[0, 0.24, 0.76], [-0.42, 0.14, 0.72], [-0.8, 0.3, 0.52], [-0.94, 0.52, 0.3]], (t) => 0.06 - 0.01 * t, { q: qb, radial: 7, segs: 9, knot: 0.22 }));
    const coil = [];
    for (let k = 0; k <= 26; k++) { const a = k / 26 * TAU * 2.35, r = 0.3 * Math.exp(-a * 0.125); coil.push([EAR[0] - 0.09 + a * 0.008, EAR[1] - 0.13 - Math.cos(a * 1 - 0.45) * r * 0.95, EAR[2] + 0.03 + Math.cos(a - 0.45 - Math.PI / 2) * -r]); }
    bone.push(sweep(coil, (t) => (0.066 - 0.046 * t) * (1 + (far ? 0 : 0.1 * Math.cos(t * 92))), { q: far ? q : 0.8, radial: 7, segs: far ? 10 : 15, cap: true }));
    if (far) {                                                                          // (what moves near stands still far off)
      bone.push(earGeo(0.45), trayGeo(0.45).rotateX(TRAY_REST).translate(...TRAY));
      return { base: { bone, chitin } };
    }
    return { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    const bones = [];
    for (let i = 0; i < 24; i++) bones.push(new THREE.Matrix4());
    v.bones = bones;
    v.skinDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uFloorY: -1e4, uBones: bones };
    v.skin = D._mesh(S.g.lexSkin, S.m.mv('cart', 'SKIN'), v.skinDv, near);
    v.skin.frustumCulled = false;
    v.parcels = D._inst(S.g.lexParcel, S.m.sinew, dev.u, Q_MAX + 1, near);             // (the last: on the tray, a thing without a picture)
    v.parcels.count = 0;
    v.fall = new Float64Array(Q_MAX); v.next = -1;                                     // (what lay there when it was built has fallen already)
    v.threadDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.thread = D._mesh(S.g.lexThread, S.m.glow, v.threadDv, v.grp); v.thread.renderOrder = 9;
    v.earDv = { uColor: setHex(new THREE.Color(), HORN), uI: 0 };
    v.earC = setHex(new THREE.Color(), HORN); v.horn = HORN; v.ash = rawCol(0.62, 0.66, 0.7);
    v.ear = D._mesh(S.g.lexEar, S.m.glow, v.earDv, near); v.ear.matrixAutoUpdate = false; v.ear.renderOrder = 10;
    // the five plaques: the lock's own five glyphs on the brow of each throat
    v.plaqueDv = { uColor: v.earDv.uColor, uI: 0, uCells: 1, uTw: 0 };
    v.plaques = D._inst(S.g.quad, S.m.glyph, v.plaqueDv, GUL.length, near, true);
    v.plaques.renderOrder = 10;
    v.lit = new Float32Array(GUL.length);
    const marks = GUL.map((g, i) => glyphWord('order:' + LOCK + ':' + i)[0]);
    v.toks = new Set(marks).size < GUL.length ? marks.map((x, i) => GLYPH_NUM0 + (i + 1) % 6) : marks; v.sw = 0;
    BROW.forEach((b, i) => {
      v.plaques.setMatrixAt(i, M1.copy(b.m).scale(SC.setScalar(0.135)).setPosition(A.copy(b.p).addScaledVector(b.n, 0.007)));
      v.plaques.instanceColor.setXYZ(i, (v.toks[i] + 0.01) / 255, 0, 0);
    });
    v.plaques.instanceMatrix.needsUpdate = true;
    v.thing = new THREE.Mesh(S.g.lexThing, S.m.glow); v.thing.visible = false; v.thing.matrixAutoUpdate = false; near.add(v.thing);
    v.has = ''; v.pic = null; v.cr = new Float64Array([0.05]); v.said = 0; v.thump = 0; v.clat = 0;
    v.tips = HANG.map((p) => p.clone()); v.wr = PLATES.map((p) => p.clone()); v.wq = [new THREE.Quaternion(), new THREE.Quaternion()];
    v.s = { bring: 1.01, tip: 0.01, slide: 0.01, ask: 0.01, talk: 0.01, limp: 0.01, reach: 0.01, grey: 0.01, hold: 0.01, phase: 0.01, settle: 0.01, stuck: 0.01, clock: 0.01 };
    v.lid = new Float32Array(GUL.length); v.rt = -1;
  },

  frame(D, dev, v, f) {
    const st = dev.st, cf = dev.cfg, s = v.s, dt = f.dt, live = st.on === false ? 0 : dev.pw >= 0.2 ? 1 : dev.pw > 0 ? dev.pw * 5 : 0, run = live * dev.pwK, glow = live * dev.glowK, jam = !!st.jam, rt = Number.isInteger(st.rt) && st.rt >= 0 && st.rt < GUL.length ? st.rt : -1;
    pulseStep(dev, 0.12, f);
    s.phase += dt; if (s.phase > 1000) s.phase -= 1000;
    // ---- who sits here, and does she speak
    const e = f.occ[0], h = e && e.last ? e.last.hold : null, m = h ? h.m : '';
    const speaks = h && (m === 'answer' || m === 'lie' || m === 'talk' || m === 'speak' || m === 'hoarse') && run > 0.2 ? (m === 'hoarse' ? 0.4 : 1) : 0;
    const k2 = 1 - Math.exp(-dt * 2), k5 = 1 - Math.exp(-dt * 5);
    const asks = h && h.ask === 0 ? 0 : 1;                                              // (0: it rests her voice, or eases her)
    s.talk += (speaks * asks * (0.75 + 0.25 * Math.sin(s.phase * 5.1)) - s.talk) * k5;
    s.ask += ((h && m !== 'doze' ? asks : 0.35) * run - s.ask) * k2;
    s.limp += ((run > 0.15 ? 0 : 1) - s.limp) * k2;
    s.grey += ((st.salt ? 1 : 0) - s.grey) * k2;
    // ---- the light in the ear: it brightens as she speaks, and goes to ash when its record is salted
    if (cf.horn !== v.horn) { v.horn = cf.horn; setHex(v.earC, HEX.test(cf.horn) ? cf.horn : HORN); }
    const uc = v.earDv.uColor, ec = v.earC, as = v.ash, gc = dev.u.uGlowC;
    uc.r = ((ec.r * 0.7 + gc.r * 0.3) * (1 - s.grey)) + as.r * s.grey; uc.g = ((ec.g * 0.7 + gc.g * 0.3) * (1 - s.grey)) + as.g * s.grey; uc.b = ((ec.b * 0.7 + gc.b * 0.3) * (1 - s.grey)) + as.b * s.grey;
    aim[0] = (0.03 + 0.25 * s.ask + 0.62 * s.talk) * glow; glowTo(v.earDv);
    aim[0] = 0.85 * run * dev.glowK * (0.88 + 0.12 * Math.sin(s.phase * 1.7)); glowTo(v.threadDv);
    if (!f.full) return;
    // ---- the tray's timetable: brought down (1.5 s), named, tipped (0.8 s), gone down its throat (0.6 s)
    const it = typeof st.it === 'string' ? st.it : '';
    if ((it !== v.has && (s.slide <= 0.02 || s.slide >= 1 || v.rt < 0)) || (it && v.rt >= 0 && s.slide >= 1 && rt < 0)) {      // (the second: another of the same)
      v.has = it; v.rt = -1; s.slide = 0.01;
      if (it) { const t = thingOf(it); v.pic = t; s.bring = 0.01; if (t.mat) { v.thing.material = t.mat; v.thing.geometry = t.cube ? D.S.g.lexCube : D.S.g.lexThing; } } else v.pic = null;
    }
    if (s.bring < 1.01) s.bring = Math.min(1.01, s.bring + dt * run / 1.5);
    if (rt >= 0 && v.rt < 0 && it === v.has && v.has && s.bring >= 1) { v.rt = rt; v.clat++; }
    // (wedged: it stands halfway, whatever the hive's switch says, the thing askew on it)
    s.stuck += ((jam ? 1 : 0) - s.stuck) * k5;
    s.tip += ((jam ? 0.5 : v.rt >= 0 && s.slide < 1 ? 1 : 0) - s.tip) * (1 - Math.exp(-dt * 4.5 * (jam ? 1 : live)));
    if (v.rt >= 0 && s.slide < 1 && !jam) { if (s.tip > 0.8) s.slide = Math.min(1, s.slide + dt * live / 0.6); }
    // ---- the hopper: what waits (the thing on the tray is not among it). A load drops down the throat one by one and the
    // hopper shudders; when the tendrils take the lowest, the others settle
    const q = Math.max(0, Math.min(Q_MAX, st.q | 0)), n = Math.max(0, q - (it ? 1 : 0)), fall = v.fall;
    if (v.next !== n) {
      if (v.next >= 0 && n > v.next) { for (let i = v.next; i < n; i++) fall[i] = FALL * (i - v.next + 1); if (n > v.next + 2) { v.thump++; s.hold = 1; } }
      else if (n === v.next - 1) { s.settle = 1; for (let i = 0; i < n; i++) fall[i] = fall[i + 1]; }
      v.next = n;
    }
    s.hold *= Math.exp(-dt * 3); s.settle *= Math.exp(-dt * 5);
    const shake = s.hold * 0.016 * Math.sin(s.phase * 37);
    const bones = v.bones;
    // the tray
    const ti = v.rt >= 0 ? TILT[v.rt] : TILT[2], a = s.tip * 0.44;
    aim[0] = TRAY_REST * (1 - s.tip) + ti[0] * a; turnX(Q); aim[0] = -ti[1] * a; turnZ(Q2); Q.multiply(Q2);
    bones[B_TRAY].compose(TRAY_V, Q, ONE);
    // the thing: in the tendrils' grip, on the tray, down the throat
    const br = s.bring < 1 ? s.bring : 1, b = br * br * (3 - 2 * br), sl = s.slide;
    P.x = TRAY[0]; P.y = TRAY[1] + 0.09 + (1 - b) * (HOP[1] - TRAY[1] - 0.12); P.z = TRAY[2] + 0.01;
    let size = 0.26 * (0.7 + 0.3 * b);
    if (v.rt >= 0 && sl > 0.02) { const g = GUL_V[v.rt], k = sl * sl * (3 - 2 * sl); P.x += (g.x - P.x) * k; P.y += (g.y - P.y) * k + 0.1 * Math.sin(Math.PI * k); P.z += (g.z - P.z) * k; size *= 1 - 0.7 * k; }
    const shown = !!v.has && sl < 1;
    aim[0] = -0.85; turnX(Q2); Q.multiply(Q2); aim[0] = 0.7 * s.stuck; turnZ(Q2); Q.multiply(Q2); P.x += 0.05 * s.stuck;
    v.thing.visible = shown && !!(v.pic && v.pic.mat);
    if (v.thing.visible) {
      const l = dev.light, day = Math.max(l[0], l[1]), lum = Math.min(1, 0.3 + 0.6 * day + 0.25 * dev.glowK);
      v.pic.mat.color.r = lum; v.pic.mat.color.g = lum; v.pic.mat.color.b = lum * 0.94;
      aim[0] = size; scaleTo(SC); v.thing.matrix.compose(P, Q, SC); v.thing.matrixWorldNeedsUpdate = true;      // (its own matrix: setting a quaternion makes numbers)
    }
    // the parcels in the hopper (and one on the tray for a thing with no picture)
    const plain = shown && !(v.pic && v.pic.mat);
    for (let i = 0; i < n; i++) {
      const p = PARCEL[i], p1 = PARCEL[i + 1 < Q_MAX ? i + 1 : i], k = s.settle > 0.01 ? s.settle : 0;
      A.x = p[0] + (p1[0] - p[0]) * k + shake; A.y = p[1] + (p1[1] - p[1]) * k + shake * 0.5; A.z = p[2] + (p1[2] - p[2]) * k;
      aim[0] = p[3] + (p1[3] - p[3]) * k + shake * 6; turnY(Q2); aim[0] = p[4];
      if (fall[i] > 0) {
        fall[i] -= dt;
        const u = fall[i] >= FALL ? 0 : fall[i] > 0 ? 1 - fall[i] / FALL : 1, w = u * u * DROPS, j = Math.min(DROPS - 1, Math.floor(w)), g = w - j, a0 = DROP[j], a1 = j + 1 < DROPS ? DROP[j + 1] : A;
        A.x = a0.x + (a1.x - a0.x) * g; A.y = a0.y + (a1.y - a0.y) * g; A.z = a0.z + (a1.z - a0.z) * g;
        if (u === 0) aim[0] = 0.001;
      }
      scaleTo(SC); v.parcels.setMatrixAt(i, M1.compose(A, Q2, SC));
    }
    if (plain) { aim[0] = size * 4; scaleTo(SC); v.parcels.setMatrixAt(n, M1.compose(P, Q, SC)); }
    v.parcels.count = n + (plain ? 1 : 0); v.parcels.instanceMatrix.needsUpdate = true;
    // the tendrils: down with the thing, back up to hang and stir; out to a Drone's load; slack without power
    const carry = f.tend && f.tend.model && f.tend.model.chore ? 1 : 0;
    s.reach += (carry - s.reach) * k2;
    const sway = look(cf.sway, 0.4) * 2.5 * run;
    const grip = v.has && s.bring < 1 ? 1 : 0;
    for (let i = 0; i < NT; i++) {
      const r0 = ROOTS[i], h0 = HANG[i], tp = v.tips[i], w = s.phase * (0.5 + i * 0.13) + i * 2.1;
      let wx = h0.x + 0.05 * Math.sin(w) * sway, wy = h0.y + 0.05 * Math.sin(w * 0.7) * sway - s.limp * 0.24, wz = h0.z + 0.04 * Math.cos(w * 0.8) * sway;
      if (grip) { wx = P.x + OFF[i].x; wy = P.y + OFF[i].y; wz = P.z + OFF[i].z; }
      if (s.hold > 0.02) { wx += shake * (i - 1) * 2.5; wy += shake * 2; }
      wx += (HANDS.x + OFF[i].x - wx) * s.reach; wy += (HANDS.y + 0.12 - wy) * s.reach; wz += (HANDS.z + OFF[i].z - wz) * s.reach;
      const kt = 1 - Math.exp(-dt * (grip ? 9 : 2.6 - i * 0.3));
      tp.x += (wx - tp.x) * kt; tp.y += (wy - tp.y) * kt; tp.z += (wz - tp.z) * kt;
      const bu = BULGE[i], kb = 1 - 0.75 * s.limp, cx = (r0.x + tp.x) * 0.5 + bu.x * kb, cy = (r0.y + tp.y) * 0.5 + bu.y, cz = (r0.z + tp.z) * 0.5 + bu.z * kb;
      A.copy(r0);
      for (let j = 1; j <= NS; j++) {
        const u = j / NS, c0 = (1 - u) * (1 - u), c1 = 2 * (1 - u) * u, c2 = u * u;
        B.x = c0 * r0.x + c1 * cx + c2 * tp.x; B.y = c0 * r0.y + c1 * cy + c2 * tp.y; B.z = c0 * r0.z + c1 * cz + c2 * tp.z;
        D._spanM(bones[i * NS + j - 1], A, B, 0.021);
        A.copy(B);
      }
    }
    // the ear: up and toward her while it asks, a little nearer as she speaks; when it asks nothing it turns its fan away and sinks
    const nod = 0.025 * Math.sin(s.phase * 0.9) * s.ask - 0.07 * s.talk;
    aim[0] = 0.16 * (1 - s.ask); turnZ(Q); aim[0] = 0.95 * (1 - s.ask) - nod; turnY(Q2); Q.multiply(Q2);
    M2.compose(EAR_V, Q, ONE);
    bones[B_EAR].multiplyMatrices(M2, EAR_BACK);
    v.ear.matrix.copy(bones[B_EAR]); v.ear.matrixWorldNeedsUpdate = true;
    // the lock's order, shown on the plaques: 0.8 s each, then 1.6 s dark; held back while one takes a thing or they are swapped
    const col = v.plaques.instanceColor, clue = st.clue && st.clue[LOCK], sw = st.swap ? 1 : 0, busy = (v.rt >= 0 && sl < 1) || sw || v.sw !== sw;
    let told = -1, dark = v.sw !== sw;
    if (Array.isArray(clue) && clue.length && !busy && run > 0.2) {
      s.clock += dt; if (s.clock >= clue.length * 0.8 + 1.6) s.clock = 0;
      const j = Math.floor(s.clock / 0.8); if (j < clue.length && s.clock - j * 0.8 < 0.6) told = clue[j] | 0; else told = GUL.length;
    } else s.clock = 0;
    // swapped, every glyph hangs one throat on: they go dark, change, and light again
    if (dark && v.plaqueDv.uI < 0.02) { v.sw = sw; for (let i = 0; i < GUL.length; i++) col.array[i * 3] = (v.toks[(i + sw) % GUL.length] + 0.01) / 255; dark = false; }
    aim[0] = dark || (cf.glyphs === false && told < 0) ? 0 : 1.2 * glow; glowTo(v.plaqueDv);
    // the lids and their plaques
    for (let i = 0; i < GUL.length; i++) {
      const on = v.rt === i && (s.tip > 0.25 || sl > 0.02) && sl < 1 ? jam ? 0.4 : 1 : 0, H0 = lidHinge[i];
      v.lid[i] += (on - v.lid[i]) * (1 - Math.exp(-dt * (on ? 9 : 4)));
      A.copy(AX[i]); B.copy(H0.t); C.crossVectors(B, A);                                // (x the hinge, y out of the mouth, z outward from the mouth)
      M2.makeBasis(B, A, C); Q.setFromRotationMatrix(M2);
      aim[0] = 1.75 * v.lid[i]; turnX(Q2); Q.multiply(Q2);
      bones[B_LID + i].compose(H0.p, Q, ONE);
      v.lit[i] += glowStep((told >= 0 ? (told === i ? 1 : cf.glyphs === false ? 0 : 0.14) : cf.glyphs === false ? 0 : v.rt === i && sl < 1 ? 1 : 0.4) - v.lit[i]);
      col.array[i * 3 + 1] = v.lit[i];
    }
    col.needsUpdate = true;
    // the cuffs: round her wrists, open at the top; with nobody there they lie on their plates
    const mo = D._model(e), pts = mo ? D._cuffPoints(mo, v) : null;
    for (let i = 0; i < 2; i++) {
      if (pts) { const c = pts[i]; D._toLocal(dev, c.pos, v.wr[i]); Q.copy(c.quat); aim[0] = -dev.yaw; turnY(Q2); v.wq[i].copy(Q2).multiply(Q); v.cr[0] = c.r - 0.007; }
      else { v.wr[i].copy(PLATES[i]); aim[0] = Math.PI / 2; turnX(v.wq[i]); v.cr[0] = 0.05; }
      Q.copy(v.wq[i]); aim[0] = -Math.PI / 2; turnY(Q2); Q.multiply(Q2);
      aim[0] = v.cr[0]; scaleTo(SC); bones[B_CUFF + i].compose(v.wr[i], Q, SC);
    }
    if (mo && dev.pwK > 0.3) { if (s.talk > 0.5) D._raise(mo, 0.3); else D._raise(mo, 0.2); }      // (two constants: a computed one is a heap number)
  },

  hx(D, dev, v, i, out) { out.ear = v.s.ask; },
  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_jam') v.s.hold = 1; },
};
export default KIND;

const SP_C = new THREE.CatmullRomCurve3(SPINE.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), TH_C = new THREE.CatmullRomCurve3(THROAT.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
function spineAt(t) { return SP_C.getPointAt(t); }
function throatAt(t) { return TH_C.getPointAt(t); }
const DROP = []; for (let i = 0; i < DROPS; i++) DROP.push(throatAt(i / (DROPS - 1)));                 // the way a parcel falls

// ---- its voice: a breath drawn through the horn while she speaks; a clatter when a thing goes down; a thump for a load
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'triangle'; o.frequency.value = 92 + dev.seed % 7; o2.type = 'sine'; o2.frequency.value = 138.5 + dev.seed % 5; lp.type = 'lowpass'; lp.frequency.value = 320;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, lp, gain] };
    if (v) { v.said = v.clat; v.fell = v.thump; }
  }
  dev.snd.gain.gain.setTargetAtTime(v ? (0.012 + 0.05 * v.s.talk) * k * 2 * look(dev.cfg.volume, 0.5) * (v.s.ask > 0.1 ? 1 : 0) : 0, c.currentTime, 0.2);
  if (!v) return;
  const fx = au.vol.effects;
  if (fx > 0.01 && v.said !== v.clat) au._burst(1300, 0.09, 0.09 * k / fx, 4);
  if (fx > 0.01 && v.fell !== v.thump) au._burst(140, 0.22, 0.16 * k / fx, 1.4);
  v.said = v.clat; v.fell = v.thump;
}

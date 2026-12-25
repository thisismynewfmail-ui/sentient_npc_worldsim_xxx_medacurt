// kind_bellows.js - the Ichor Bellows (Uloura-Seth, "the breathing sleeves"; docs/hollow-kinds/bellows.md): one long-bodied
// thing lying on its back under a woman. Its vertebrae creep out of the floor at the foot, run the length of the bed and rear
// up behind her head, where the column splits into claws round the topmost of five blown flasks. Its ribs stand open on both
// sides like the legs of a caterpillar - arched over her feet, splayed low beside her arms, rearing at her head. Its two
// halves of pleated hide, slung between the rails and laced over the gap in the middle, are the bed; the hide ends at her
// shoulders, and her head lies over an open cradle of ribs. Its bladder heaves on the spine under her, and four pleated
// hoses climb from it over the rails into the sleeves: veined membrane on bone hoops, over her clothes, one round each arm and
// two round both her lower legs together.  Where cloth hides her calves nothing goes under it and nothing goes round it: the
// two leg sleeves hang over the rails like shed skins, and those on her arms begin where the cloth ends.
//
// The pump that drives it all stands behind her head: two great bellows under one rocking beam, their wind led along the spine
// into the bladder. One stroke, one wave through the sleeves, one large drop up the threads and one down the vein.
//
// WHAT EACH PART SHOWS: the pump's strokes and the wave in the sleeves - st.wv (its rate) and st.pr (how far it presses); the bladder - full while
// the pump holds her blood, flat when it has gone back; the crown - st.fl, five flasks filled one after another; one flask
// split open, run dry, a thread falling from it to the floor - st.punct; five jagged stumps - st.back; the beads on the
// threads - ichor drawn now: up from her arm to the flasks, and out of the crest down the vein into the floor, to the hive's
// bank, at the pump's own pace, and standing still when it stands; sleeves lying slack on the hide - nobody in it.
//
// The rings (pleats, hoops, the bladder, the roll under her knees, the pump) are one shape drawn twice: 24 pleats of
// membrane, 62 of bone, a matrix each.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, FLAT, rootFlare, tendonWrap, ribBand, webbing } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { Figure, parseLook, JOINTS as FIGURE } from './standins.js';

// ---- the plan, metres: x to her right, y up, z toward her head (she lies with her head at +z, her feet at -z; her LEFT is
// -x). The anchor cell is the head's; the bed runs from z 0.7 to -1.5. Where she can be, at 1.50 to 1.92 m in any build and
// any mode (tests/kinds/bellows.py proves it clear): her head and hair |x| < 0.43, y > 0.28, z -0.2..0.49; her arms in their
// sleeves |x| < 0.74 over y 0.62, z -0.9..0.05.
const HIPS = [0, 0.62, -0.812];                              // a woman of 1.70 m (the server's body_at says it for every height)
const SPINE = [[0.03, -0.02, -1.45], [0.02, 0.1, -1.24], [-0.02, 0.12, -0.7], [0.02, 0.11, -0.2], [0, 0.12, 0.25], [0, 0.17, 0.5], [0, 0.36, 0.63]];
const CREST = [[0, 0.36, 0.63], [-0.025, 0.62, 0.69], [-0.02, 0.92, 0.7], [0.015, 1.16, 0.655]];        // (it splits here)
const FOOT = [[0.03, 0.06, -1.43], [0.02, 0.12, -1.24], [0, 0.14, -1.08]];
const PORT = [-0.6, 0.8, 0.2];                               // the port on the last rib of her left side: her line goes in here ...
const NODE = [0.02, 0.63, 0.625];                            // ... round behind her head to the knot on the crest the threads fan from
// five flasks: [x, foot, z, radius, height], no two alike; filled in this order. All of them behind or over her head
const FLASK = [[-0.18, 0.97, 0.59, 0.076, 0.29], [0.2, 0.92, 0.595, 0.08, 0.27], [-0.37, 0.8, 0.575, 0.064, 0.25], [0.385, 0.72, 0.57, 0.06, 0.29], [0.03, 1.21, 0.555, 0.07, 0.27]];
const CRACKED = 0;                                           // the one that splits when the tank is holed: the first to fill
// the ribs: z at the root, side, height of the tip, how far out, the lean of the tip along the bed, its kind: 0 upright
// (beside her feet, clear of the widest hem), 1 low and splayed (her arms lie beside it), 2 rearing (beside her head), 3 broken off short and splinted
const RIBS = [[-1.36, -1, 0.74, 0.53, -0.1, 0], [-1.33, 1, 0.86, 0.55, -0.13, 0], [-1.02, -1, 0.95, 0.56, -0.17, 0], [-1.07, 1, 0.66, 0.54, -0.1, 3],
  [-0.66, -1, 0.72, 0.9, 0.1, 1], [-0.72, 1, 0.8, 0.88, -0.06, 1], [-0.24, -1, 0.82, 0.87, 0.07, 1], [-0.32, 1, 0.7, 0.9, 0.12, 1],
  [0.13, -1, 1.02, 0.61, 0.17, 2], [0.09, 1, 1.24, 0.6, 0.26, 2]];
const RAIL = 0.585;                                          // the rails' place: the hide hangs from them
const LIMBS = 4, SEG = 6, BLAD = 5, HOSE = 2, ROLL = 5, FOLD = 4;
const N_MEMB = LIMBS * SEG, N_HOSE = LIMBS * (SEG + 1) + BLAD, N_ROLL = N_HOSE + LIMBS * HOSE, N_PUMP = N_ROLL + ROLL, N_RING = N_PUMP + 2 * (FOLD + 4);       // pleats of membrane; hoops, the bladder, the hoses' last pleats, the roll, the pump
// THE PUMP: two great pleated bellows standing on the roots at both sides of the crest, under bone lids, hung on one beam that
// rocks across the crest: as one is pressed flat the other draws, a stroke of each to a wave. Behind her head, clear of it (z > 0.49)
const PUMP = Float64Array.of(0.54, 0.665, 0.17), FOOTING = 0.07, STAND = 0.4, STROKE = 0.085, BEAM = [0.655, 0.775];      // [x, z, radius], the pleats' foot and height, the lid's travel, the beam's [y, z]
const REST = [                                               // the sleeves slack on the empty bed: [from, to, radius], wrist to shoulder, then the two wide ones, ankle to knee
  [[-0.35, 0.675, -0.62], [-0.32, 0.67, -0.14], 0.1], [[0.34, 0.675, -0.68], [0.36, 0.67, -0.19], 0.1],
  [[-0.02, 0.665, -1.38], [0.01, 0.68, -1.22], 0.25], [[0.015, 0.7, -1.19], [0, 0.77, -1.05], 0.26]].map((r) => [new THREE.Vector3(...r[0]), new THREE.Vector3(...r[1]), r[2]]);
// ... and where the leg sleeves hang while cloth lies over her calves: over the rail by their hoses, down its outer side
const HANG = [[[-0.7, 0.55, -1.17], [-0.71, 0.2, -1.2]], [[0.69, 0.55, -1.225], [0.71, 0.2, -1.24]]].map((r) => r.map((p) => new THREE.Vector3(...p)));
const HANG_R = 0.08;
const RADII = Float64Array.from(REST, (r) => r[2]);          // (plain doubles: a number read out of REST is a boxed one)
const JOINTS = ['elbowL', 'elbowR'], UPPER = ['shoulderL', 'shoulderR'];
// where each hose comes over its rail, beside the pleat it feeds; the hose under the bed runs to here from the bladder
const CLAMP = [[-0.63, 0.57, -0.44], [0.63, 0.57, -0.52], [-0.6, 0.57, -1.17], [0.6, 0.57, -1.2]].map((p) => new THREE.Vector3(...p));
const BZ = -1.2, BP = 0.145, BY = 0.3;                       // the bladder: its first pleat, their pitch, its height

// a flask's outline, foot to lip: a broad low belly drawn into a long neck
const PROFILE = [[0.4, 0], [0.9, 0.12], [1, 0.27], [0.8, 0.48], [0.44, 0.72], [0.27, 1]];
const radiusAt = (h) => { for (let n = 1; n < PROFILE.length; n++) if (h <= PROFILE[n][1]) { const a = PROFILE[n - 1], b = PROFILE[n], u = (h - a[1]) / (b[1] - a[1]); return a[0] + (b[0] - a[0]) * u; } return 0.27; };
// cut: null whole, or (angle, column) -> the height the glass is broken off at
function blown(f, k, seg, a, b, i, cut = null) {
  const pts = [[0, a * f[4]], ...PROFILE.filter((p) => p[1] >= a && p[1] <= b).map((p) => [p[0] * f[3] * k, p[1] * f[4]]), ...(b < 1 ? [[0, b * f[4]]] : [])];
  const g = latheX(pts, { seg, q: 1 }), P = g.attributes.position;
  for (let n = 0; n < P.count; n++) {                        // (no glass is blown round: three lobes turning up it, and a lean of its own)
    let x = P.getX(n), y = P.getY(n), z = P.getZ(n), h = y / f[4];
    const an = Math.atan2(x, z), top = cut ? cut(an, Math.round((an / TAU + 1) * seg) % seg) : 1;
    if (h > top) { const r = f[3] * k * radiusAt(top); x = Math.sin(an) * r; z = Math.cos(an) * r; h = top; y = h * f[4]; }
    const m = 1 + 0.13 * Math.cos(3 * an + h * 2.2 + i) * (1 - h * 0.7);
    P.setXYZ(n, x * m - Math.sign(f[0]) * 0.05 * h * h, y, z * m + 0.03 * h * h);
  }
  return g.translate(f[0], f[1], f[2]);
}
const STUMP = [0.3, 0.52, 0.22, 0.44, 0.2, 0.36, 0.58, 0.26];
// the crack: a wedge out of the side she cannot see but you can, down into the belly, its edge jagged
const crack = (a, c) => { const d = Math.abs(Math.atan2(Math.sin(a - 2.5), Math.cos(a - 2.5))); return Math.min(1, 0.2 + d * 0.42 + 0.12 * (c % 2)); };

function shapes(g) {
  if (g.belRing) return;
  // the ring everything that presses is made of: a swelling band, unit radius, unit height, standing on y
  g.belRing = latheX([[0.85, -0.5], [1.05, 0], [0.85, 0.5]], { seg: 8, q: 1 });
  const glass = (cut) => mergeX(FLASK.map((f, i) => blown(f, 1, 7, 0, 1, i, cut(i))));
  g.belGlass = glass(() => null);
  g.belCrack = glass((i) => (i === CRACKED ? crack : null));
  g.belStumps = glass((i) => (a, c) => STUMP[(c * 3 + i * 5) % 8]);
  // the five fluids in one shape: flask i reads its height as i + 0..1, so one level (0..5) fills them one after another
  const fluids = (seg, k) => mergeX(FLASK.map((f, i) => {
    const m = blown(f, k, seg, 0.05, 0.72, i), t = m.attributes.aT;
    for (let j = 0; j < t.count; j++) t.array[j] += i;
    return m;
  }));
  g.belHide = mergeX(body(false).dark); g.belHideFar = mergeX(body(true).dark);
  g.belFluid = fluids(7, 0.88); g.belFluidFar = fluids(4, 1.05);
}

// one ring laid between a and b: Q[0] its radius, Q[1] how much of the way it is long (0: a hoop at a, square to the way from
// a to b), Q[2] how round it stands (1; less: slack, flattened from above); its matrix is written straight into the
// instances (numbers handed over in Q: a call makes nothing)
const Q = new Float64Array(3);
function ring(M, n, a, b) {
  const r = Q[0], len = Q[1];
  let x = b.x - a.x, y = b.y - a.y, z = b.z - a.z;
  const L = Math.sqrt(x * x + y * y + z * z) || 1, o = n * 16, H = len > 0 ? L * len : 0.024;
  x /= L; y /= L; z /= L;
  // a frame round the axis: any side vector square to it
  let sx = Math.abs(y) < 0.9 ? -z : 0, sy = Math.abs(y) < 0.9 ? 0 : z, sz = Math.abs(y) < 0.9 ? x : -y;
  const q = 1 / (Math.sqrt(sx * sx + sy * sy + sz * sz) || 1), f = r * Q[2]; sx *= q; sy *= q; sz *= q;
  const tx = sy * z - sz * y, ty = sz * x - sx * z, tz = sx * y - sy * x;
  M[o] = sx * r; M[o + 1] = sy * r; M[o + 2] = sz * r; M[o + 3] = 0;
  M[o + 4] = x * H; M[o + 5] = y * H; M[o + 6] = z * H; M[o + 7] = 0;
  M[o + 8] = tx * f; M[o + 9] = ty * f; M[o + 10] = tz * f; M[o + 11] = 0;
  M[o + 12] = len > 0 ? (a.x + b.x) / 2 : a.x; M[o + 13] = len > 0 ? (a.y + b.y) / 2 : a.y; M[o + 14] = len > 0 ? (a.z + b.z) / 2 : a.z; M[o + 15] = 1;
}

// ---- the parts
// vertebrae along a path, each a waisted body with a keeled process down its back and a pair of short ones to the sides, set
// by hand: the column is seen at the foot and at the crest only, and every one of them is on show there
function vertebrae(path, n, r0, r1, spike) {
  const c = new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), out = [], T = new THREE.Vector3(), P = new THREE.Vector3(), m = new THREE.Matrix4(), X = new THREE.Vector3(), Z = new THREE.Vector3();
  const L = c.getLength() / n;
  for (let i = 0; i < n; i++) {
    const t = (i + 0.5) / n, r = r0 + (r1 - r0) * t, h = L * 0.56, big = 1 + 0.16 * Math.sin(i * 2.4 + 1);
    c.getPointAt(t, P); c.getTangentAt(t, T);
    X.set(1, 0, 0).addScaledVector(T, -T.x).normalize(); Z.crossVectors(X, T);
    m.makeBasis(X, T, Z).setPosition(P);
    const parts = [latheX([[r * 0.7, -h], [r * 1.1, -h * 0.45], [r * 1.1, h * 0.45], [r * 0.7, h]], { seg: 5, q: 1 }),
      sweep([[0, 0, r * 0.6], [0, h * 0.2, r + spike * 0.5 * big], [0, -h * 0.5, r + spike * big]], (s) => r * (0.5 - 0.42 * s), { radial: 3, nseg: 2, q: 1, profile: FLAT(0.45), up: [0, 1, 0], cap: true })];
    for (const s of [-1, 1]) parts.push(sweep([[s * r * 0.6, 0, r * 0.2], [s * r * 1.9 * big, h * 0.3, r * 0.35]], (u) => r * (0.4 - 0.28 * u), { radial: 3, nseg: 1, q: 1, cap: true }));
    for (const g of parts) out.push(g.applyMatrix4(m));
  }
  return out;
}

// half of the bed: a hide of cross pleats from the lacing in the middle (x 0.1) to its rail, sagging between the pleats and
// toward the middle, worn hollow where shoulders and sleeves have lain, a little lower from her hips down (a hem lies ON it), thin at every edge; at her shoulders it ends in a horn along the rail, clear of her head
const PLEATS = 11;
function hide(s, nu, nv) {
  const pos = [], uv = [], idx = [], W = nv + 1;
  const put = (u, v, low) => {
    const z1 = -0.22 + 0.2 * v * v, z = -1.47 + (z1 + 1.47) * u, pl = Math.abs(((u * PLEATS) % 1) * 2 - 1), edge = Math.min(1, 6 * Math.min(u, 1 - u)) * Math.sin(Math.PI * Math.min(1, 0.15 + v * 0.85));
    const x = 0.1 + 0.012 * pl + (RAIL - 0.115 - 0.05 * (1 - pl)) * v, give = Math.min(1, Math.max(0, (z + 0.56) / 0.26));
    const top = 0.603 - (0.045 + 0.024 * Math.min(1, Math.max(0, (-0.85 - z) * 6))) * Math.min(1, Math.max(0, (-0.4 - z) * 6)) + 0.012 * pl - 0.03 * (1 - Math.min(1, v * 3)) - (v > 0.99 ? 0.045 : 0) - 0.085 * give * give * (3 - 2 * give) * Math.sin(Math.PI * Math.min(0.85, 0.35 + v * 0.65));
    pos.push(s * x, low ? top - 0.012 - 0.055 * edge : top, z); uv.push(v * 0.5, u * 1.3);
  };
  for (const low of [false, true]) for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) put(i / nu, j / nv, low);
  // (the underside is one plain sheet from edge to edge)
  const quad = (a, b, c, d, f) => { if (f) idx.push(a, b, c, b, d, c); else idx.push(a, c, b, b, c, d); }, B = (nu + 1) * W, up = s > 0;
  for (let i = 0; i < nu; i++) {
    for (let j = 0; j < nv; j++) { const a = i * W + j; quad(a, a + 1, a + W, a + W + 1, !up); }
    quad(B + i * W, B + i * W + nv, B + (i + 1) * W, B + (i + 1) * W + nv, up);
    quad(i * W, (i + 1) * W, B + i * W, B + (i + 1) * W, !up); quad(i * W + nv, (i + 1) * W + nv, B + i * W + nv, B + (i + 1) * W + nv, up);
  }
  quad(0, nv, B, B + nv, up); quad(nu * W, nu * W + nv, B + nu * W, B + nu * W + nv, !up);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// a rib's path from the spine round under the bed and up, by its kind
function ribPath(r) {
  const [z, s, h, w, lean, kind] = r;
  if (kind === 1) return [[s * 0.03, 0.13, z], [s * 0.4, 0.17, z - 0.02], [s * 0.63, 0.4, z], [s * w * 0.93, 0.5, z + lean * 0.4], [s * w, h, z + lean]];
  if (kind === 2) return [[s * 0.03, 0.14, z], [s * 0.4, 0.16, z + 0.02], [s * 0.6, 0.42, z + 0.02], [s * (w + 0.03), 0.75, z + 0.05], [s * (w - 0.09), h, z + lean]];
  return [[s * 0.03, 0.12, z], [s * w * 0.66, 0.15, z - 0.03], [s * w * 1.1, 0.42, z - 0.02], [s * w * 1.12, h * 0.8, z + lean * 0.4], [s * w * (kind === 3 ? 1.05 : 1), h, z + lean]];
}
// the vein from the crest to the floor: a sagging line, laid the way D._flex lays a thread, so the one lies along the other
const VEIN = [[0.05, 0.6, 0.72], [0.17, -0.02, 0.9]], VEIN_UP = [-0.5, -0.1, -0.86], VEIN_SAG = 0.085;
const veinAt = (t) => VEIN[0].map((a, i) => a + (VEIN[1][i] - a) * t - VEIN_UP[i] * 4 * VEIN_SAG * t * (1 - t));
const collar = (p, r, h, dir) => { const g = latheX([[r * 0.8, -h], [r * 1.35, 0], [r * 0.8, h]], { seg: 5, q: 1 }); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...dir).normalize())); return g.translate(p[0], p[1], p[2]); };

// everything that stands still, bone and dark
function body(far) {
  const bone = [], dark = [];
  // the spine under her, knuckled; the vertebrae where it is seen: at the foot and up the crest
  if (far) {
    // from afar three things only: a dark mass, one pale line round it - up from the foot, along both rails, up the crest, thick
    // enough for a pixel at 30 m - and the light of the flasks. The spine under the bed belongs to the dark
    dark.push(sweep(SPINE, () => 0.08, { radial: 4, nseg: 6, q: 1 }));
    bone.push(sweep([[0, 0, 0.6], ...CREST, [0.03, 1.5, 0.6]], (t) => 0.085 - 0.05 * t, { radial: 5, nseg: 8, q: 1, cap: true }));
  } else bone.push(sweep(SPINE, (t) => (0.066 - 0.022 * t) * (0.85 + 0.3 * Math.pow(Math.abs(Math.cos(t * 8 * Math.PI)), 3)), { radial: 5, nseg: 16, q: 1, cap: true }));
  if (!far) bone.push(...vertebrae(FOOT, 3, 0.07, 0.058, 0.07), ...vertebrae(CREST, 5, 0.052, 0.034, 0.085));
  // where the column splits: four uneven claws, broad and keeled, round the topmost flask
  const top = FLASK[4];
  for (const [a, h, out, w] of [[2.5, 1.5, 1.5, 0.03], [3.75, 1.44, 1.45, 0.027], [0.75, 1.36, 1.3, 0.024], [5.4, 1.4, 1.35, 0.025]]) {
    const c = Math.sin(a), d = Math.cos(a), r = top[3] * out;
    bone.push(ribBand([[0.012, 1.08, 0.675], [top[0] + c * r * 0.5, 1.165, top[2] - d * r * 0.5 + 0.03], [top[0] + c * r, 1.28, top[2] - d * r], [top[0] + c * r * 0.62, h, top[2] - d * r * 0.62 + 0.01]], w, { q: 0.45, segs: 8, tip: 0.12, k: 0.4, up: [c, 0, -d] }));
  }
  // the bed: two halves of pleated hide, laced over the gap; the roll under her knees (near, it is rings: it swells to the height of her knees)
  for (const s of [-1, 1]) dark.push(hide(s, far ? 6 : PLEATS * 2, far ? 1 : 3));
  if (!far) for (let i = 0; i < 7; i++) { const z = -1.36 + i * 0.176, k = i % 2 ? 0.05 : -0.05; dark.push(sweep([[-0.13, 0.57, z - k], [0, 0.45, z], [0.13, 0.57, z + k]], 0.011, { radial: 3, nseg: 2, q: 1 })); }
  if (far) for (const x of [-1, 1]) dark.push(sweep([[x * PUMP[0], 0, PUMP[1]], [x * PUMP[0], 0.55, PUMP[1]]], () => 0.18, { radial: 4, nseg: 1, q: 1, cap: true }));
  if (far) dark.push(sweep([[-0.36, 0.6, -1.0], [0.36, 0.6, -1.0]], () => 0.06, { radial: 4, nseg: 1, q: 1, cap: true }));
  // the ribs; the broken one splinted; webs of hide in two of the gaps
  RIBS.forEach((r, i) => {
    const p = ribPath(r), s = r[1];
    if (far) { if (i < 2 || i > 7) bone.push(sweep(p.slice(2), (t) => 0.05 - 0.035 * t, { radial: 4, nseg: 3, q: 1, cap: true })); return; }       // (the four at the corners)
    bone.push(ribBand(p, 0.058 + 0.007 * Math.sin(i * 1.9), { q: 0.6, segs: 8, tip: r[5] === 3 ? 0.75 : 0.14, k: 0.42, twist: 0.8, keelSide: s, up: [0, 0, 1] }));
    if (r[5] === 3) {
      dark.push(tendonWrap(p, 0.6, 0.86, 0.052, { q: 0.45, turns: 1 }));
      for (const k of [-1, 1]) bone.push(ribBand([[s * 0.61, 0.36, r[0] + k * 0.055], [s * 0.63, 0.55, r[0] - 0.03 + k * 0.06], [s * 0.6, 0.76 - k * 0.04, r[0] - 0.08 + k * 0.05]], 0.017, { q: 0.45, segs: 8, tip: 0.5 }));
    }
  });
  const span = (i, j, hi) => {
    const cut = (r) => { const p = ribPath(r); return [p[1], [p[2][0] * 0.9, 0.3, p[2][2]], [p[2][0], hi, p[2][2]]]; };
    const g = webbing(cut(RIBS[i]), cut(RIBS[j]), { q: 1, nu: 4, nv: 4, sag: 0.03, sagDir: [0, -1, 0], ties: 0 }), P = g.attributes.position, T = g.attributes.aT, R = g.attributes.aR;
    // (skin between two ribs: both its free edges draw in between them, the upper one deeper)
    for (let n = 0; n < P.count; n++) { const m = 1 - R.getX(n) ** 2, t = T.getX(n); P.setY(n, P.getY(n) + m * (t > 0.5 ? -0.3 * (t - 0.5) : 0.16 * (0.5 - t))); }
    g.computeVertexNormals(); dark.push(g);
  };
  if (!far) { span(0, 2, 0.47); span(7, 9, 0.5); }
  // the rails: a pale cord of bone down each side, rib to rib, dipping between them; the hide hangs from it
  for (const s of [-1, 1]) {
    const z = RIBS.filter((r) => r[1] === s).map((r) => r[0]), pts = [[s * 0.4, 0.5, -1.5]];
    z.forEach((a, i) => { pts.push([s * RAIL, 0.565, a]); if (!far && i + 1 < z.length) pts.push([s * RAIL, 0.54, (a + z[i + 1]) / 2]); });
    pts.push([s * 0.6, 0.5, 0.3], [s * 0.36, 0.42, 0.55], [s * 0.05, 0.4, 0.655]);
    bone.push(sweep(pts, (t) => (far ? 0.05 : 0.02) * (0.55 + 0.45 * Math.min(1, 10 * Math.min(t, 1 - t))), { radial: 4, nseg: far ? 8 : 13, q: 1, cap: true }));
  }
  // the open cradle under her head: three ribs like the fingers of a hand, a hide slung low between them
  const cup = (z, w, h) => [[-w, h, z + 0.03], [-w * 0.86, 0.31, z], [-0.2, 0.215, z], [0.2, 0.215, z], [w * 0.86, 0.31, z], [w, h * 0.92, z + 0.02]];
  if (!far) for (const [z, w, h] of [[-0.05, 0.52, 0.5], [0.2, 0.5, 0.56], [0.42, 0.47, 0.52]]) bone.push(ribBand(cup(z, w, h), 0.026, { q: 0.45, segs: 9, tip: 0.3, head: 0.4, k: 0.45, up: [0, 0, 1], width: (t) => 0.35 + 0.65 * Math.sin(Math.PI * Math.min(0.97, Math.max(0.03, t))) }));
  dark.push(webbing(cup(-0.05, 0.42, 0.42), cup(0.42, 0.4, 0.42), { q: 1, nu: far ? 3 : 6, nv: far ? 1 : 3, sag: 0.02 }));
  // the crown: each flask on a finger of bone, in a dark cup; a cap on the neck, a cord from it into the crest
  FLASK.forEach((f, i) => {
    const s = Math.sign(f[0]), y = f[1];
    if (i < 4 && !far) bone.push(ribBand([[0, y - 0.24 + 0.03 * i, 0.69], [f[0] * 0.5, y - 0.15, 0.69], [f[0] * 1.02, y - 0.075, f[2] + 0.06], [f[0] + s * f[3] * 1.25, y + 0.05, f[2] + 0.02], [f[0] + s * f[3] * 1.05, y + f[4] * (0.7 - 0.06 * i), f[2] + 0.015]], 0.025, { q: 0.45, segs: 12, tip: 0.14, up: [0, 0, 1] }));
    if (far) return;
    dark.push(latheX([[0, -0.04], [f[3] * 0.7, -0.015], [f[3] * 0.98, 0.035]], { seg: 7, q: 1 }).translate(f[0], y, f[2]));
    const nx = f[0] - s * 0.05, nz = f[2] + 0.03, ny = y + f[4];
    if (i < 4) dark.push(collar([nx, ny - 0.012, nz], f[3] * 0.36, 0.024, [-s * 0.25, 1, 0.12]));
    if (i < 4) dark.push(sweep([[nx, ny, nz], [nx * 0.75, ny + 0.05, nz + 0.06], [0.1 * s, ny - 0.02, 0.69]], (t) => 0.015 - 0.005 * Math.sin(t * Math.PI), { radial: 3, nseg: 4, q: 1 }));
  });
  // rooted: the foot, and a wide splay of roots under the crest
  if (!far) bone.push(rootFlare([0.03, 0, -1.43], [0, 1, 0], 0.085, { q: 0.45, seed: 5, spread: 2.1, h: 0.16, roots: 6 }), rootFlare([0, 0, 0.53], [0, 1, 0], 0.1, { q: 0.45, seed: 9, spread: 1.9, h: 0.24 }));
  // (six toes, each its own length, out of the flare and down into the floor)
  if (!far) for (const [a, l, y] of [[0.5, 0.62, 0.1], [1.45, 0.5, 0.13], [2.6, 0.36, 0.09], [3.55, 0.4, 0.12], [4.75, 0.56, 0.1], [5.8, 0.68, 0.13]]) { const c = Math.sin(a), d = Math.cos(a), at = (f, h, w) => [(c + d * w) * l * f, h, 0.53 + (-d + c * w) * l * f]; bone.push(sweep([at(0.08, 0.2, 0), at(0.4, y, 0.12), at(0.75, y * 0.6, -0.08), at(1, -0.02, 0.1)], (u) => 0.055 * (1 - 0.75 * u), { radial: 4, nseg: 3, q: 1, profile: FLAT(0.7), up: [0, 1, 0] })); }
  if (!far) {
    // the port on her left side's last rib; from it, round behind her head, the vein into the knot the threads fan from
    dark.push(collar(PORT, 0.022, 0.034, [0.3, 1, 0]), sweep([PORT, [-0.63, 0.66, 0.34], [-0.48, 0.7, 0.53], [-0.2, 0.66, 0.64], NODE], 0.013, { radial: 4, nseg: 7, q: 1 }), collar(NODE, 0.034, 0.045, [0, 1, 0.2]));
    // the vein that takes the ichor away: from the crest over the rail and down into the floor, a cord of light on its back (threads(), the eighth)
    dark.push(sweep([0, 0.2, 0.4, 0.6, 0.8, 1].map(veinAt), (t) => 0.02 + 0.03 * Math.pow(t, 5), { radial: 5, nseg: 7, q: 1 }), collar([VEIN[1][0], 0.004, VEIN[1][2]], 0.085, 0.022, [0, 1, 0]));
    // the drip: a thin reed out of the topmost flask's neck, bent like a stalk, ending well over her mouth
    dark.push(sweep([[-0.02, 1.455, 0.58], [0, 1.525, 0.55], [0.07, 1.5, 0.42], [0.1, 1.37, 0.27], [0.09, 1.25, 0.2]], (t) => 0.02 - 0.014 * Math.min(1, t * 2.5), { radial: 4, nseg: 8, q: 1, cap: true }));
    // the pump: a dished foot under each bellows, and its wind trunk along the floor into the bladder, which feeds the sleeves; the knuckle the beam rocks on
    for (const s of [-1, 1]) dark.push(latheX([[PUMP[2] * 0.6, -0.05], [PUMP[2] * 1.02, 0.02]], { seg: 7, q: 1 }).translate(s * PUMP[0], FOOTING, PUMP[1]),
      sweep([[s * PUMP[0], 0.09, PUMP[1] - 0.06], [s * 0.42, 0.15, 0.36], [s * 0.14, 0.2, -0.1], [s * 0.03, BY, BZ + BLAD * BP + 0.02]], (t) => (0.05 - 0.016 * t) * (1 + 0.16 * Math.cos(t * 3 * TAU)), { radial: 4, nseg: 6, q: 1 }));
    bone.push(sweep([[0, BEAM[0] - 0.09, 0.69], [0, BEAM[0] - 0.02, BEAM[1] - 0.02], [0, BEAM[0] + 0.05, BEAM[1] + 0.035]], (t) => 0.042 - 0.026 * t, { radial: 4, nseg: 3, q: 1, cap: true }));
    // the bladder's two ends, closed and bound to the spine; its four hoses out to the rails, each in its clamp
    for (const [z, s] of [[BZ, -1], [BZ + BLAD * BP, 1]]) dark.push(latheX([[0.09, 0], [0.06, 0.05], [0, 0.075]], { seg: 6, q: 1 }).rotateX(s * Math.PI / 2).translate(0.01, BY, z), sweep([[0.01, BY, z + s * 0.05], [0.01, 0.22, z + s * 0.09], [0.0, 0.12, z + s * 0.07]], (t) => 0.026 + 0.012 * t, { radial: 5, nseg: 3, q: 1 }));
    CLAMP.forEach((c, i) => {
      const s = Math.sign(c.x), z0 = i < 2 ? BZ + BP * 4.2 : BZ + BP * 0.8;
      dark.push(sweep([[s * 0.06, BY, z0], [s * 0.3, 0.27, (z0 + c.z) / 2], [s * 0.56, 0.36, c.z], [c.x, c.y, c.z]], (t) => 0.024 * (1 + 0.22 * Math.cos(t * 3 * TAU)), { radial: 4, nseg: 6, q: 1 }), collar([c.x, c.y - 0.01, c.z], 0.031, 0.022, [s * 0.2, 1, 0]));
    });
  }
  return { bone, dark };
}

const KIND = {
  tier: 'row', at: [0, 0.7, -0.45], far: true, batch: true, ownGlow: true, lod: { crowd: 20, full: 24 },               // (past 24 m the far body: made for the eye at 30 m)
  seats: [seat(HIPS[0], HIPS[1], HIPS[2], Math.PI)], pose: 'bellows',
  standin: { on: 'doze', off: 'doze', night: 'doze', mix: [['endure', 0.25], ['watch', 0.15]] },
  demo: { st: { wv: 1, pr: 1, fl: 0.56, punct: 0, back: 0 }, st2: { wv: 0.5, pr: 0.6, fl: 0.92, punct: 1, back: 0 }, occ: 1 },
  reads: ['wv', 'pr', 'fl', 'punct', 'back'],
  budget: { draws: 7, drawsFar: 3, tris: 8000 },
  view: [0.7, 3.3, 0.32, 0.75, 2.5], detail: [0.1, 0.95, 0.15, 1.45, 0.9, 0.3], cam: [4, 1.7, -0.2],
  beacons: [[0, 1.1, 0.55, 0.9, 'ichor', (d) => (d.st.back ? 0.05 : 0.3 + 0.7 * c01(d.st.fl)) * d.glowK]],
  pick: [[-0.75, 0, -1.55, 0.75, 0.95, 0.3], [-0.5, 0, 0.3, 0.5, 1.6, 0.8], [-0.74, 0, 0.48, 0.74, 0.76, 0.86]],
  // hands: on the crest from behind it, on the foot of the spine; never over her
  service: { collect: ['lift', [0.05, 1.2, 0.72], 'ichor_vial'], restart: ['crank', [0.5, 0.42, -1.45]], _: ['tend', [0.5, 0.5, -1.42]] },
  // where a full flask is lifted off: behind the crest, clear of her. (No `in`: water and power come by main, not by hand. The
  // ichor itself leaves by the vein; `tray` stays empty, for the flasks are counted in the hive's bank)
  out: [0.05, 1.2, 0.72],
  sound: { r: 14, fn: 'bellows' },

  // (the dark parts - hide, cords, hoses, cups - are no static body: they are drawn dry and black with the sleeves' own
  // colour, which the static materials have not got. From afar too: a bed alone draws from afar only the materials it has near)
  parts(q) { return { base: { bone: body(q < 0.7).bone } }; },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.rings = D._inst(S.g.belRing, S.m.bone, dev.u, N_RING, near, true);
    v.hide = D._inst(S.g.belHide, S.m.bone, dev.u, 1, v.grp, true); v.hide.setMatrixAt(0, new THREE.Matrix4()); D._farGeo(v, v.hide, S.g.belHideFar);
    v.skin = { uLL: dev.u.uLL, uTint: rawCol(0.2, 0.165, 0.21), uAlpha: 0.93, uVeinC: rawCol(0.5, 0.4, 0.38), uVein: 0.75, uInnerC: rawCol(0.3, 0.6, 0.45), uInner: 0.001, uSeed: dev.seed % 5 };
    v.memb = D._inst(S.g.belRing, S.m.membF, D._memb(v, v.skin), N_MEMB, near, true); v.memb.renderOrder = 7;
    const w = FLUIDS.ichor;
    v.fluid = { uLL: dev.u.uLL, uC0: rawCol(w[0][0] * 0.8, w[0][1], w[0][2]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 0.01, uFlow: 0.01, uBub: 0.15, uI: 0.01, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.9 };
    // (its own copy: the holed flask's level is written into its aT while the others go on reading the one level)
    v.juice = S.g.belFluid.clone(); if (D._own) D._own.push(v.juice);
    const fm = D._mesh(v.juice, S.m.fluid, v.fluid, v.grp); fm.renderOrder = 8;
    D._farGeo(v, fm, S.g.belFluidFar);                       // (the crown is the bed's one light: it stays when the bed is far)
    // (its own vertices: the flasks are laid one after another, all of one size. Never by what aT says: a flask's lip reads i + 1)
    const t = v.juice.attributes.aT.array, per = t.length / FLASK.length, n0 = CRACKED * per, n1 = n0 + per;
    v.hole = { n0, n1, f: Float32Array.from(t.subarray(n0, n1), (x) => x - CRACKED), on: false };
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.13, 0.1), uAlpha: 0.26 };
    v.glass = D._mesh(S.g.belGlass, S.m.glassF, v.glassDv, near); v.glass.renderOrder = 9;
    v.crown = [S.g.belGlass, S.g.belCrack, S.g.belStumps];
    // eight hair-fine threads: her line, one up to each flask, what runs out of the cracked one (or out of all five), and the
    // cord on the vein that takes it all away. Their beads move by aT (flow(): each thread has its own metres and its own pace)
    v.vein = { uColor: dev.u.uGlowC, uI: 0.01, uSpeed: 0, uSpacing: GAP, uWidth: 0.05, uAmp: 0.01, uFront: 0, uFrontW: 0.055, uInner: 0.01, uTyped: 0 };
    v.thread = D._flex(8, 5, 3, S.m.vein, v.vein, near);
    v.thread.set(7, new THREE.Vector3(...veinAt(0)).addScaledVector(OFF, 0.018), new THREE.Vector3(...veinAt(1)).addScaledVector(OFF, 0.018), VEIN_SAG, 0.0075, new THREE.Vector3(...VEIN_UP));
    v.end = FLASK.map((f) => new THREE.Vector3(f[0] * 0.98, f[1] + f[4] * 0.1, f[2] + f[3] * 0.9));
    v.fall = FLASK.map((f) => new THREE.Vector3(f[0] * 0.86, 0.02, f[2] + 0.06));
    v.port = new THREE.Vector3(...PORT); v.node = new THREE.Vector3(...NODE); v.elbow = new THREE.Vector3(); v.hang = new THREE.Vector3(PORT[0] - 0.05, PORT[1] - 0.42, PORT[2] - 0.04); v.tip = v.hang.clone(); v.hung = false; v.laid = -1; v.leaks = null;
    v.leak = new THREE.Vector3(FLASK[CRACKED][0] + 0.05, FLASK[CRACKED][1] + 0.05, FLASK[CRACKED][2] - 0.07); v.drain = new THREE.Vector3(FLASK[CRACKED][0] + 0.02, 0.02, 0.54);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.q = new THREE.Vector3(); v.w = new THREE.Vector3(1, 0.4, 0);
    v.pts = Array.from({ length: SEG + 1 }, () => new THREE.Vector3());
    v.fit = new Float64Array(3); v.of = null; v.lk = null; v.shroud = false; v.up = new Float64Array(2);
    v.at = new Float64Array(3); v.rx = new Float64Array(SEG + 1); v.ry = new Float64Array(SEG + 1); v.e = new THREE.Vector3();
    v.into = REST.map(() => new THREE.Vector3()); v.doll = null;
    v.s = { wv: 0.01, pr: 0.01, fl: 0.01, crack: 0.01, bl: 0.01, on: 0.01, lit: 0.9, kick: 0.01, spill: 0.01, t: 0.01, wide: 0.0022, bead: 0.4, dt: 0.01, go: 0.01, tilt: 0.01, fall: 0.01, run: 0.01 };
    if (dev.st.back) v.s.spill = 0;
    v.soot = rawCol(0.085, 0.07, 0.08); v.pale = rawCol(0.8, 0.8, 0.78); v.cfg = null; v.was = !!dev.st.back; v.st = null; v.n = 0;
    v.beat = { dt: 0.01 };
    v.is = { wv: 0.01, pr: 0.01, fl: 0.01, punct: 0.01, back: 0.01, on: 0.99, run: 0.01, far: 1.01 };
  },

  frame(D, dev, v, f) {
    const ho = f.occ[0] && f.occ[0].last ? f.occ[0].last.hold : null;
    read(dev, v);
    pump(dev, v, f, ho || NOHOLD); crown(dev, v);
    tint(dev, v);
    if (!f.full) return;
    v.glass.geometry = v.crown[v.is.back ? 2 : v.is.punct ? 1 : 0];
    holed(v);
    const m = D._model(f.occ[0]);
    clothed(dev, v, m); const w = m || (dev.occ && dev.occ[0] ? standin(D, dev, v) : null); sleeves(D, dev, v, w); hoses(v); bladder(dev, v); roll(D, dev, v, w); strokes(dev, v);
    v.rings.instanceMatrix.needsUpdate = true; v.memb.instanceMatrix.needsUpdate = true;
    threads(D, dev, v, m, ho); flow(dev, v);
  },

  // a flask lifted, or the crown burst, or the pump seized: it goes through the whole animal, and dies away in a second
  onFx(D, dev, v, m) {
    if (!v || !v.s || !m) return;
    if (m.kind === 'hollow_jam') v.s.kick = 1;
    else if (m.kind === 'hollow_flask') v.s.kick = Math.max(v.s.kick, 0.45);
  },

  // her arms give with the press (pose_bellows.js reads both)
  hx(D, dev, v, s, out) { out.pr = v.s.pr; out.wp = dev.ph; out.drn = v.s.fl; },
};
// frame()'s parts, each a function of its own that takes no number (V8 boxes one it hands to a call it does not inline,
// and one long frame() has no room left to inline anything)
// what the hive's state says, as plain numbers, read when it changes (every state is a new object of any shape; the two functions
// below run each frame, see only this one, and have no branch a rare moment would be the first to take)
function read(dev, v) {
  if (v.st === dev.st && (v.n = (v.n + 1) & 31) !== 0) return;
  const st = dev.st, i = v.is, s = v.s, back = !!st.back;
  v.st = st; i.wv = c01(st.wv); i.pr = c01(st.pr); i.fl = c01(st.fl); i.punct = st.punct ? 1 : 0; i.back = back ? 1 : 0;
  i.on = st.on !== false && st.on !== 0 ? 1 : 0; i.run = i.wv > 0 ? i.on : 0;                // (no `on` yet: never stopped)
  if (back !== v.was) { v.was = back; s.spill = back ? 1 : 0; if (back) s.kick = 1; }        // the moment the crown bursts
}

const NOHOLD = { bl: null }, k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);     // (biomech's c01 makes garbage in a frame)
function pump(dev, v, f, ho) {
  const st = v.is, s = v.s, dt = f.dt, own = Number.isFinite(ho.bl) ? 1 : 0, e1 = 1 - Math.exp(-dt * 1.5), go = st.on * k01(dev.pw * 5) * dev.pwK, any = Math.min(1, go * 100);
  s.dt = dt; st.far = 1 + 1.6 * k01((dev.dist - 10) / 18);
  s.wv += (st.wv * go - s.wv) * e1; s.pr += (st.pr * go - s.pr) * e1;
  s.on += (Math.min(1, st.run) * go - s.on) * e1; s.lit += (0.25 + 0.75 * any - s.lit) * e1;
  // the bladder: her hold says how full it stands; with nobody near it follows the pump (fills in 50 s, empties in 20)
  s.bl += Math.max(-dt * 0.05, Math.min(dt * 0.02, own * k01(ho.bl) + (1 - own) * st.pr * any - s.bl));
  v.beat.dt = dt * any * s.on * (0.4 + 0.6 * s.wv); pulseStep(dev, 0.25, v.beat);       // (one clock for the pump, the sleeves and the drops: it stands when the pump stands; a slower wave is a slower clock: a rate handed over is a number boxed)
}

// the crown: five flasks one after another; a holed one runs dry in 20 s, and mended it fills with the rest; a burst crown is
// dark.  The beads in the threads run at the pump's pace and stand where they are when it stands (flow())
function crown(dev, v) {
  const st = v.is, s = v.s, dt = s.dt, F = v.fluid, V = v.vein, whole = 1 - st.back, g = dev.glowK * s.lit;
  s.fl += (st.fl - s.fl) * (1 - Math.exp(-dt * 0.8));
  s.crack += Math.max(-dt * 0.1, Math.min(dt * 0.05, st.punct - s.crack));
  s.spill = Math.max(0, s.spill - dt * 0.14); s.kick = Math.max(0, s.kick - dt * 0.8);
  s.t = (s.t + dt) % 1e4;
  const run = Math.max(s.on, s.spill);
  F.uLevel = 5 * s.fl * whole;
  // (from afar the flasks are a few pixels of the bed: they burn brighter there, so that it still reads as a bed with a crown)
  F.uI += glowStep(whole * (0.5 + 0.08 * s.on * Math.sin(dev.ph)) * st.far * g - F.uI);
  V.uI += glowStep((0.05 + 0.5 * s.run) * g - V.uI);
  s.run = Math.max(run, 0.5 * st.punct);
  V.uInner += glowStep((0.12 + 0.75 * s.run) * g - V.uInner);
  V.uAmp = s.bead * (0.3 + 0.7 * s.run);
  v.skin.uInner += glowStep(0.05 * s.on * dev.glowK - v.skin.uInner);
}

// the holed flask's own level: its aT is written so that it reads full, falling, empty, whatever the crown's level is
function holed(v) {
  if (!(v.s.crack > 0) && !v.hole.on) return;
  const h = v.hole, t = v.juice.attributes.aT, L = v.fluid.uLevel, own = Math.min(1, Math.max(0, L - CRACKED)) * (1 - v.s.crack) - (v.s.crack > 0.99 ? 0.1 : 0);
  h.on = v.s.crack > 0;
  for (let i = h.n0; i < h.n1; i++) t.array[i] = h.on ? L + h.f[i - h.n0] - own : CRACKED + h.f[i - h.n0];
  t.needsUpdate = true;
}

// what she wears, as far as the machine must know it: how far down her calves the longest cloth from her waist reaches (0 at the
// knee, 1 at the ankle), and how high above her hips it begins (her model's own pixels). Read when somebody else lies here
const FREE = 0.3;                                            // more of the calf hidden than this: no sleeve on it
function clothed(dev, v, m) {
  if (m) {
    if (v.of === m.skirts && v.of) return;
    const F = v.fit; v.of = m.skirts; F[0] = -1; F[1] = -1e3;
    for (const k of m.skirts || []) { F[0] = Math.max(F[0], (k.p.len - k.p.topY - m.B.thighLen) / m.B.shinLen); F[1] = Math.max(F[1], k.p.topY); }
    v.shroud = F[0] > FREE;
  } else if (v.of || v.lk !== dev.lk) {                      // (a figure of the crowd: her look says it, BK 2 = to the ankle)
    v.of = null; v.lk = dev.lk; const w = dev.lk && dev.lk[0]; v.shroud = typeof w === 'string' && w.split(':')[7] === '2'; v.fit[0] = -1; v.fit[1] = -1e3;
  }
}

// a woman of the crowd lies here (a figure of standins.js, no model of her own): the same figure, posed once as the crowd poses her,
// lends the sleeves and the roll her joints, by the names a model has. Laid again when she is another or lies elsewhere
const DOLL_HOLD = { k: 'bellows', m: 'endure', sg: 0, sa: 0, ey: NaN, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
const JOINT_AT = Object.fromEntries(FIGURE.map((n, i) => [n, i]));
let FIG = null;
class Joint { constructor() { this.m = new THREE.Matrix4(); } localToWorld(q) { return q.applyMatrix4(this.m); } }
function standin(D, dev, v) {
  const S = v.doll || (v.doll = { j: { shoulderL: new Joint(), shoulderR: new Joint(), elbowL: new Joint(), elbowR: new Joint(), kneeL: new Joint(), kneeR: new Joint() }, B: null, s: 1, lk: null, g: null });
  if (S.B && S.lk === dev.lk && S.g === dev.g) return S;
  const F = FIG || (FIG = new Figure()), w = dev.lk && dev.lk[0], yaw = D.seatOf(dev, 0, v.q);
  F.reset(parseLook(typeof w === 'string' ? w : null, dev.key + '#0'), 0);
  F.world.makeRotationY(yaw).setPosition(v.q); F.pose(DOLL_HOLD, 0);
  for (const k in S.j) S.j[k].m.copy(F.J[JOINT_AT[k]]);
  S.B = F.M.B; S.s = F.M.s; S.lk = dev.lk; S.g = dev.g;
  return S;
}

// where her arm's way stands at v.at metres of her own size from the elbow (less: down the forearm; more: up the upper arm), round the
// bend by halves; into v.q
function along(D, dev, v, jl, ju, up) {
  const d = v.at[0], q = v.q, e = v.e, G = 2.2;
  q.x = 0; q.y = Math.min(d, 0.3 * G); q.z = 0; jl.localToWorld(q);
  if (d > -G) { const c = d > G ? 1 : (d + G) / (2 * G); e.x = 0; e.y = -up + Math.max(d, -0.3 * G); e.z = 0; ju.localToWorld(e); q.lerp(e, c * c * (3 - 2 * c)); }
  D._toLocal(dev, q, q);
}

// both her shins at v.at of their length below the knee: the middle between them into v.q, how wide and how high the two are together into v.at
function shins(D, dev, v, m) {
  const A = v.at, q = v.q, e = v.e, B = m.B, y = -B.shinLen * A[0];
  q.x = 0; q.y = y; q.z = 0; m.j.kneeL.localToWorld(q); D._toLocal(dev, q, q);
  e.x = 0; e.y = y; e.z = 0; m.j.kneeR.localToWorld(e); D._toLocal(dev, e, e);
  A[1] = Math.abs(e.x - q.x) / 2 + B.shinW / 2 * m.s; A[2] = Math.abs(e.y - q.y) / 2 + B.shinD / 2 * m.s;
  q.lerp(e, 0.5);
}

// the four sleeves: one round each arm, wrist to shoulder; two round both her lower legs together (they lie side by side: nothing
// goes between them), the one at her ankles, the other below her knees
function sleeves(D, dev, v, m) {
  const s = v.s, M = v.rings.instanceMatrix.array, W = v.memb.instanceMatrix.array, P = v.pts, sh = s.kick * s.kick * 0.012 * Math.sin(s.t * 47);
  const F = v.fit, A = v.at, X = v.rx, Y = v.ry, some = !!m;
  let n = 0, k = 0, wz = 1e3;
  if (m && F[1] > -1e3) { v.q.x = 0; v.q.y = F[1]; v.q.z = 0; m.j.hips.localToWorld(v.q); D._toLocal(dev, v.q, v.q); wz = v.q.z; }       // (the cloth's upper edge, along the bed)
  for (let l = 0; l < LIMBS; l++) {
    const arm = l < 2, off = !arm && some && v.shroud, way = off ? HANG[l - 2] : REST[l], fit = !!m && !off, B = fit ? m.B : null;
    let r = off ? HANG_R : RADII[l], jl = null, ju = null, from = 0, to = 0;
    if (fit && arm) {
      jl = m.j[JOINTS[l]]; ju = m.j[UPPER[l]]; r = (B.armW * 0.775 + 0.25) * m.s;
      from = -0.8 * B.lowerArm; to = 0.47 * B.upperArm;
      // (from the wrist, or from where the cloth over her hips ends: looked for up the arm, a slanting hoop's foot counted in)
      if (wz < 1e3) for (let i = 0; i < 12; i++) {
        A[0] = from; along(D, dev, v, jl, ju, B.upperArm); v.a.copy(v.q); A[0] = from + 1; along(D, dev, v, jl, ju, B.upperArm);
        const c = Math.min(1, Math.abs(v.q.z - v.a.z) / m.s);
        if (v.a.z - 1.2 * r * Math.sqrt(1 - c * c) - 0.03 > wz || from > to - 2.2) break;
        from += 0.7;
      }
    } else if (fit) {                                          // (from the ankles to just short of the knees, or of the hem if one reaches there)
      const hi = F[0] > -0.15 ? Math.max(0.26, F[0] + 0.24) : 0.25, cut = (0.86 + hi) / 2;
      from = l === 2 ? 0.86 : cut - 0.02; to = l === 2 ? cut + 0.02 : hi;
    }
    for (let i = 0; i <= SEG; i++) {
      const u = i / SEG, p = P[i];
      if (!fit) { const a = way[0], b = way[1]; p.x = a.x + (b.x - a.x) * u + (off ? (l & 1 ? 0.1 : -0.1) * u * (1 - u) : 0); p.y = a.y + (b.y - a.y) * u; p.z = a.z + (b.z - a.z) * u; X[i] = r; Y[i] = off || arm ? 0.44 : 0.36; }
      else {
        A[0] = from + (to - from) * u;
        if (arm) { along(D, dev, v, jl, ju, B.upperArm); X[i] = r; Y[i] = (B.armD * (wz < 1e3 ? 0.98 : 0.86) + 0.25) * m.s / r; v.q.x += (l & 1 ? 1 : -1) * (wz < 1e3 ? 0.021 : 0.012 * u); }       // (narrow toward her side, and a little out from it)
        else { shins(D, dev, v, m); X[i] = A[1] * 1.56 + 0.015; Y[i] = (A[2] * 1.95 + 0.012) / X[i]; }
        p.copy(v.q);
      }
      p.x += sh * ((i & 1) * 2 - 1); p.y += sh;
    }
    const lim = off ? 0.25 : 1;                                // (over the rail the wave only stirs it)
    for (let i = 0; i <= SEG; i++) {
      // the wave: a squeeze that climbs the limb, each sleeve a quarter behind the last
      const w = Math.sin(dev.ph - i * 0.75 - l * 1.571), g = w > 0 ? w * w : 0, a = X[i] * (1.07 - 0.07 * s.pr * g * lim) * (1 + (arm ? 0.012 : 0) * i);
      Q[2] = Y[i];
      if (i < SEG) { Q[0] = a * (1.05 + 0.02 * ((i * 7 + l * 3) % 3)); Q[1] = 1.26; ring(W, k++, P[i], P[i + 1]); }
      // a hoop stands square to the way past it (the one before it to the one after it)
      v.b.copy(P[i < SEG ? i + 1 : SEG]).sub(P[i > 0 ? i - 1 : 0]).add(P[i]);
      Q[0] = a * (i === 0 || i === SEG ? 1.02 : 1.05); Q[1] = 0; ring(M, n++, P[i], v.b);
    }
    // its hose: from the clamp on the rail into the second pleat's outer side
    const h = v.into[l]; h.x = (P[1].x + P[2].x) / 2 + (l & 1 ? 0.9 : -0.9) * X[1]; h.y = (P[1].y + P[2].y) / 2 - 0.3 * X[1] * Y[1]; h.z = (P[1].z + P[2].z) / 2;
  }
}

// the hoses' last two pleats each, from the clamp on the rail into the sleeve, bowing outward
function hoses(v) {
  const M = v.rings.instanceMatrix.array, a = v.a, b = v.b;
  let n = N_HOSE;
  Q[0] = 0.028; Q[1] = 1.12; Q[2] = 1;
  for (let l = 0; l < LIMBS; l++) {
    const c = CLAMP[l], h = v.into[l], s = l & 1 ? 1 : -1;
    a.x = c.x; a.y = c.y; a.z = c.z;
    for (let i = 1; i <= HOSE; i++) {
      const u = i / HOSE, bow = u * (1 - u) * 0.3;
      b.x = c.x + (h.x - c.x) * u + bow * s; b.y = c.y + (h.y - c.y) * u + bow * 0.5; b.z = c.z + (h.z - c.z) * u;
      ring(M, n++, a, b); a.x = b.x; a.y = b.y; a.z = b.z;
    }
  }
}

// the roll under her knees: six pleats across the bed, swollen until they carry her; where cloth lies between her and the bed it
// sinks away into the hide. v.up: its height and its place along the bed
function roll(D, dev, v, m) {
  const M = v.rings.instanceMatrix.array, a = v.a, b = v.b, U = v.up;
  U[0] = 0.69; U[1] = -1.0;
  if (m && m.j.kneeL) {
    const hem = v.fit[0] > -0.3;                             // (a hem at her knee: it carries her calf, just past the cloth)
    a.x = 0; a.y = hem ? -2.9 : -0.8; a.z = (hem ? m.B.shinD : m.B.legD) / 2 + 0.2; m.j.kneeL.localToWorld(a); D._toLocal(dev, a, a);
    U[0] = v.fit[0] > 0.1 ? 0.55 : a.y; U[1] = a.z;
  }
  const h = Math.max(0.012, (U[0] - 0.555) / 2);
  a.y = b.y = Math.min(0.555 + h, U[0] - h); a.z = b.z = U[1];
  for (let i = 0; i < ROLL; i++) {
    const w = 1 - 0.06 * ((i * 3) % 4), e = i === 0 || i === ROLL - 1 ? 0.8 : 1;
    a.x = (i / ROLL - 0.5) * 0.7; b.x = ((i + 1) / ROLL - 0.5) * 0.7;
    Q[0] = 0.07 * w * e; Q[1] = 1.08; Q[2] = h * 0.95 / (0.07 * w); ring(M, N_ROLL + i, a, b);
  }
}

function bladder(dev, v) {
  const s = v.s, M = v.rings.instanceMatrix.array;
  let n = LIMBS * (SEG + 1);
  Q[2] = 1;
  // the bladder: pleats lying along the spine, heaving a beat behind the arms
  for (let i = 0; i < BLAD; i++) {
    const w = 0.5 + 0.5 * Math.sin(dev.ph - 2.2 + i * 0.35), fat = (0.085 + 0.065 * s.bl * (0.85 + 0.15 * w)) * (0.8 + 0.2 * Math.sin((i + 0.5) / BLAD * Math.PI));
    v.a.set(0.01, BY, BZ + i * BP); v.b.set(0.01, BY, BZ + (i + 1) * BP);
    Q[0] = fat; Q[1] = 1.06; ring(M, n++, v.a, v.b);
  }
}

// the pump's stroke: the beam rocks, one bellows is pressed flat and swells at its folds while the other is drawn up tall; it takes its
// height from the press and its time from the wave. At rest both hang level on the beam
function strokes(dev, v) {
  const s = v.s, M = v.rings.instanceMatrix.array, a = v.a, b = v.b, R = PUMP[2];
  let n = N_PUMP;
  s.tilt = STROKE * Math.min(1, s.pr) * Math.sin(dev.ph) + s.kick * s.kick * 0.014 * Math.sin(s.t * 47);
  for (let e = -1; e < 2; e += 2) {
    const x = e * PUMP[0], up = s.tilt * e, tall = STAND + up, top = FOOTING + tall, h = tall / FOLD;
    Q[2] = 1; a.x = b.x = x; a.z = b.z = PUMP[1];
    for (let i = 0; i < FOLD; i++) {
      a.y = FOOTING + h * i; b.y = a.y + h;
      Q[0] = R * (1 - 0.05 * i - 0.55 * up); Q[1] = 1.04; ring(M, n++, a, b);
    }
    // its lid, closed by a flat yoke of bone sunk into the rim
    a.y = top - 0.02; b.y = top + 0.04; Q[0] = R * 0.93; Q[1] = 1; ring(M, n++, a, b);
    a.y = b.y = top + 0.035; a.x = x - 0.12; b.x = x + 0.12; Q[0] = 0.134; Q[1] = 1; Q[2] = 0.32; ring(M, n++, a, b);
    // that half of the beam: out from the crest, over a knee and down into the yoke (no end of it stands free)
    a.x = 0; a.y = BEAM[0]; a.z = BEAM[1]; b.x = x * 0.62; b.y = BEAM[0] + 0.05 + up * 0.62; b.z = BEAM[1] - 0.01; Q[0] = 0.024; Q[1] = 1.02; Q[2] = 1.6; ring(M, n++, a, b);
    a.x = b.x; a.y = b.y; a.z = b.z; b.x = x * 1.01; b.y = top + 0.03; b.z = PUMP[1]; Q[0] = 0.029; Q[1] = 1.16; Q[2] = 1.3; ring(M, n++, a, b);
  }
}

// the Looks' own colours: the sleeve, the bone, the light of the drops
function tint(dev, v) {
  if (v.cfg === dev.cfg) return;
  const R = v.rings, C = v.skin.uTint;
  v.cfg = dev.cfg;
  setHex(v.soot, dev.cfg.sleeve, '#2a2430'); setHex(v.pale, dev.cfg.bone, '#c9bfa4');
  C.copy(v.soot).multiplyScalar(1.35); v.soot.multiplyScalar(1.15); v.pale.multiplyScalar(1.2);
  v.s.bead = 0.1 + 0.5 * c01(dev.cfg.bead, 0.7);
  for (let i = 0; i < N_RING; i++) {
    const k = i - N_PUMP, c = i < LIMBS * (SEG + 1) || (k >= 0 && k % (FOLD + 4) >= FOLD) ? v.pale : v.soot, g = 0.86 + 0.14 * ((i * 5) % 4) / 3;
    R.instanceColor.array[i * 3] = c.r * g; R.instanceColor.array[i * 3 + 1] = c.g * g; R.instanceColor.array[i * 3 + 2] = c.b * g;
  }
  R.instanceColor.needsUpdate = true;
  v.hide.setColorAt(0, v.soot); v.hide.instanceColor.needsUpdate = true;
}

// the beads: every thread's aT is its own way in metres less how far its beads have run, so each runs at its own pace and stands
// where it is when that pace is nothing (small ones every GAP; at 0 a large bright drop, one on each thread at a time:
// at full pace one about every breath): up from her and down the vein with the pump, out of split or burst glass by itself
const GAP = 0.24, WAY = GAP * 5, OFF = new THREE.Vector3(0.5, 0.1, 0.86);
const LONG = Float64Array.of(0.85, 0.75, 0.7, 0.55, 0.55, 0.95, 1.05, 0.85);
function flow(dev, v) {
  const s = v.s, T = v.thread.geometry.attributes.aT, A = T.array, n = v.thread.n, seg = v.thread.seg, ring = v.thread.radial + 1, st = v.is;
  s.go = WAY * ((dev.ph / TAU) % 1);                         // (one stroke of the pump, one large drop, on every thread and down the vein)
  s.fall = (s.fall + 0.36 * Math.max(s.spill > 0 ? 1 : 0, st.punct) * s.dt) % WAY;
  for (let k = 0, o = 0; k < n; k++) {
    const x = k === 6 || (st.back > 0 && k > 0 && k < 6) ? s.fall : s.go, L = LONG[k];
    for (let i = 0; i <= seg; i++) for (let j = 0; j < ring; j++) A[o++] = L * i / seg - x + 0.1;
  }
  T.needsUpdate = true;
}

function threads(D, dev, v, m, ho) {
  // the threads: up to the flasks from the knot on the crest; out of a burst crown to the floor, thinning until it has run
  // out; out of the cracked flask while the tank is holed; and her line, from the inside of her left elbow to the port at
  // her left side
  const T = v.thread, s = v.s, state = v.was ? (s.spill > 0 ? 2 : 3) : 1, leak = state === 1 && v.is.punct > 0;
  if (v.leaks !== leak) { v.leaks = leak; if (leak) T.set(6, v.leak, v.drain, 0, 0.0028); else T.hide(6); }       // (it hangs still: laid once)
  if (v.laid !== state || state === 2) {
    v.laid = state; s.wide = 0.0034 * Math.sqrt(s.spill);
    for (let i = 0; i < 5; i++) { if (state === 1) T.set(i + 1, v.node, v.end[i], 0.03, 0.0024); else if (state === 2) T.set(i + 1, v.end[i], v.fall[i], 0, s.wide); else T.hide(i + 1); }
  }
  // (out of her arm, or with nobody there, it hangs from the port: it is drawn back to that place, not gone from one frame to the next)
  if (m && m.j.elbowL && !(ho && ho.ln === 0)) {
    v.elbow.x = -0.6; v.elbow.y = 0.3; v.elbow.z = -m.B.armD * 0.5 - 0.6; m.j.elbowL.localToWorld(v.elbow); D._toLocal(dev, v.elbow, v.elbow);
    if (v.tip.x === v.hang.x) v.tip.copy(v.elbow); else v.tip.lerp(v.elbow, 0.12);
    if (v.tip.distanceToSquared(v.elbow) < 0.0009) v.tip.copy(v.elbow);
    v.w.x = 2.5; v.w.y = -1;                                // (it arches up and outward, clear of her upper arm)
    T.set(0, v.tip, v.port, 0.075, 0.0026, v.w);
  } else if (v.tip.x !== v.hang.x || !v.hung) {
    v.tip.lerp(v.hang, 0.06); v.hung = v.tip.distanceToSquared(v.hang) < 0.0004; if (v.hung) v.tip.copy(v.hang);
    T.set(0, v.tip, v.port, 0.03, 0.0026, v.w);
  }
  T.commit();
}

export default KIND;

// ---- its voice: a reedy wheeze that swells with each wave (two reeds a little apart through one narrow mouth), the
// bladder's low murmur between the waves, and a breath of air as a wave lets go
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), bp = c.createBiquadFilter(), low = c.createOscillator(), lg = c.createGain(), r1 = c.createOscillator(), r2 = c.createOscillator();
    gain.gain.value = 0; lg.gain.value = 0;
    r1.type = 'sawtooth'; r2.type = 'sawtooth'; r1.frequency.value = 71 + dev.seed % 7; r2.frequency.value = 73.7 + dev.seed % 7;
    bp.type = 'bandpass'; bp.frequency.value = 420; bp.Q.value = 2.2; low.type = 'sine'; low.frequency.value = 38 + dev.seed % 6;
    r1.connect(bp); r2.connect(bp); bp.connect(gain); low.connect(lg); gain.connect(au.master); lg.connect(au.master);
    r1.start(); r2.start(); low.start();
    dev.snd = { gain, lg, bp, up: false, nodes: [r1, r2, low, bp, gain, lg] };
  }
  const S = dev.snd, on = v ? v.s.on * v.s.pr : 0, w = 0.5 + 0.5 * Math.sin(dev.ph), t = c.currentTime;
  const hush = dev.cfg && Number.isFinite(dev.cfg.wheeze) ? c01(dev.cfg.wheeze) / 0.6 : 1;
  S.gain.gain.setTargetAtTime(0.028 * k * on * hush * (0.1 + 0.9 * w * w), t, 0.2);
  S.bp.frequency.setTargetAtTime(280 + 260 * w, t, 0.25);
  S.lg.gain.setTargetAtTime(0.03 * k * on * (1 - w), t, 0.3);
  const up = w > 0.7;
  if (S.up && !up && on > 0.2) { const e = au.vol.effects; if (e > 0.01) au._burst(900, 0.7, 0.03 * k * hush / e, 0.7); }
  S.up = up;
}

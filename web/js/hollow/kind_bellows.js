// kind_bellows.js - the Ichor Bellows (Uloura-Seth, "the breathing sleeves"; docs/hollow-kinds/bellows.md): one long-bodied
// thing lying on its back under a woman. Its knuckled spine creeps out of the floor at the foot, runs the length of the bed
// and rears up behind her head into a crest that holds five blown flasks; its ribs stand up open on both sides like the legs
// of a caterpillar; its back is the bed - black pleats; its bladder heaves between spine and bed; its four sleeves are the
// same black pleats on bone hoops, laid over her arms and her lower legs, over her clothes.
//
// WHAT EACH PART SHOWS: the wave in the sleeves - st.wv (its rate) and st.pr (how far it presses); the bladder - full while
// the pump holds her blood, flat when it has gone back; the crown - st.fl, five flasks filled one after another; a cracked
// flask - st.punct; no flasks at all - st.back; the beads on the threads - ichor drawn now.
//
// Every pressing part (24 pleats, 28 hoops, the bladder) is one ring shape drawn once, a matrix each: one breath in one draw.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, FLAT, rootFlare, boneKnot, tendonWrap, ribBand } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan, metres: x to one side, y up, z toward her head (she lies with her head at +z, her feet at -z). The anchor
// cell is the head's; the bed runs from z 0.5 to -1.5.
const HIPS = [0, 0.62, -0.79];                               // a woman of 1.67 m (the server's body_at says it for every height)
const SPINE = [[0.03, -0.02, -1.42], [0.01, 0.09, -1.2], [-0.02, 0.12, -0.7], [0.02, 0.11, -0.2], [0, 0.15, 0.24], [0, 0.42, 0.5],
  [-0.02, 0.86, 0.57], [0.02, 1.24, 0.55], [0.03, 1.5, 0.44], [0, 1.6, 0.3]];
const PORT = [0.535, 0.82, 0.245];                           // the port on the last rib of her left side: her line in, five threads out
// five flasks: [x, foot, z, radius, height], no two alike; filled in this order
const FLASK = [[-0.17, 1.0, 0.45, 0.076, 0.3], [0.19, 0.94, 0.46, 0.084, 0.27], [-0.36, 0.84, 0.4, 0.066, 0.25], [0.37, 0.78, 0.38, 0.062, 0.29], [0.05, 1.24, 0.42, 0.07, 0.26]];
// the ribs: [z, side, tip height, reach]; the third on one side is short, splinted
const RIBS = [];
for (const [z, h, w] of [[-1.26, 0.74, 0.5], [-0.93, 0.9, 0.56], [-0.55, 0.98, 0.585], [-0.18, 1.08, 0.58], [0.17, 1.24, 0.5]]) {
  for (const s of [-1, 1]) RIBS.push([z + s * 0.035, s, h * (s > 0 ? 1 : 0.95), w, s < 0 && z === -0.56]);
}
const LIMBS = 4, SEG = 6, BLAD = 6;
const N_RING = LIMBS * (SEG + SEG + 1) + BLAD * 2 + 1;       // pleats, hoops, the bladder
const REST = [                                               // the sleeves open on the empty bed: [from, to, radius], wrist to shoulder, ankle to knee
  [[-0.365, 0.8, -0.56], [-0.3, 0.775, -0.08], 0.105], [[0.365, 0.8, -0.56], [0.3, 0.775, -0.08], 0.105],
  [[-0.11, 0.79, -1.27], [-0.11, 0.86, -1.0], 0.1], [[0.11, 0.79, -1.27], [0.11, 0.86, -1.0], 0.1]].map((r) => [new THREE.Vector3(...r[0]), new THREE.Vector3(...r[1]), r[2]]);
const RADII = Float64Array.from(REST, (r) => r[2]);          // (plain doubles: a number read out of REST is a boxed one)
const JOINTS = ['elbowL', 'elbowR', 'kneeL', 'kneeR'], UPPER = ['shoulderL', 'shoulderR'];

// a flask's outline, foot to lip: a broad low belly drawn into a long neck, two rings pressed into the glass
const PROFILE = [[0.4, 0], [0.88, 0.1], [1, 0.26], [0.86, 0.44], [0.6, 0.62], [0.36, 0.8], [0.26, 1]];
function blown(f, k, seg, a, b, i) {
  const pts = [[0, a * f[4]], ...PROFILE.filter((p) => p[1] >= a && p[1] <= b).map((p) => [p[0] * f[3] * k, p[1] * f[4]]), ...(b < 1 ? [[0, b * f[4]]] : [])];
  const g = latheX(pts, { seg, q: 1 }), P = g.attributes.position;
  for (let n = 0; n < P.count; n++) {                        // (no glass is blown round: three lobes turning up it, and a lean of its own)
    const x = P.getX(n), y = P.getY(n), z = P.getZ(n), h = y / f[4], m = 1 + 0.13 * Math.cos(3 * Math.atan2(x, z) + h * 2.2 + i) * (1 - h * 0.7);
    P.setXYZ(n, x * m - Math.sign(f[0]) * 0.05 * h * h, y, z * m + 0.03 * h * h);
  }
  return g.translate(f[0], f[1], f[2]);
}

function shapes(g) {
  if (g.belRing) return;
  // the ring everything that presses is made of: a rounded band, unit radius, unit height, standing on y
  g.belRing = latheX([[0.84, -0.5], [1, -0.2], [1, 0.2], [0.84, 0.5]], { seg: 9, q: 1 });
  g.belGlass = mergeX(FLASK.map((f, i) => blown(f, 1, 9, 0, 1, i)));
  // the five fluids in one shape: flask i reads its height as i + 0..1, so one level (0..5) fills them one after another
  const fluids = (seg) => mergeX(FLASK.map((f, i) => {
    const m = blown(f, 0.86, seg, 0.05, 0.7, i), t = m.attributes.aT;
    for (let j = 0; j < t.count; j++) t.array[j] += i;
    return m;
  }));
  g.belFluid = fluids(7); g.belFluidFar = fluids(4);
}

// one ring laid between a and b: Q[0] its radius, Q[1] how much of the way it is long (0: a hoop at a); its matrix is
// written straight into the instances (numbers handed over in Q: a call makes nothing)
const Q = new Float64Array(2);
function ring(M, n, a, b) {
  const r = Q[0], len = Q[1];
  let x = b.x - a.x, y = b.y - a.y, z = b.z - a.z;
  const L = Math.sqrt(x * x + y * y + z * z) || 1, o = n * 16, H = len > 0 ? L * len : 0.016;
  x /= L; y /= L; z /= L;
  // a frame round the axis: any side vector square to it
  let sx = Math.abs(y) < 0.9 ? -z : 0, sy = Math.abs(y) < 0.9 ? 0 : z, sz = Math.abs(y) < 0.9 ? x : -y;
  const q = 1 / (Math.sqrt(sx * sx + sy * sy + sz * sz) || 1); sx *= q; sy *= q; sz *= q;
  const tx = sy * z - sz * y, ty = sz * x - sx * z, tz = sx * y - sy * x;
  M[o] = sx * r; M[o + 1] = sy * r; M[o + 2] = sz * r; M[o + 3] = 0;
  M[o + 4] = x * H; M[o + 5] = y * H; M[o + 6] = z * H; M[o + 7] = 0;
  M[o + 8] = tx * r; M[o + 9] = ty * r; M[o + 10] = tz * r; M[o + 11] = 0;
  M[o + 12] = len > 0 ? (a.x + b.x) / 2 : a.x; M[o + 13] = len > 0 ? (a.y + b.y) / 2 : a.y; M[o + 14] = len > 0 ? (a.z + b.z) / 2 : a.z; M[o + 15] = 1;
}

const KIND = {
  tier: 'row', at: [0, 0.7, -0.45], far: true, batch: true, lod: { crowd: 20 },
  seats: [seat(HIPS[0], HIPS[1], HIPS[2], Math.PI)], pose: 'bellows',
  standin: { on: 'doze', off: 'doze', night: 'doze', mix: [['endure', 0.25], ['watch', 0.15]] },
  demo: { st: { wv: 1, pr: 1, fl: 0.56, punct: 0, back: 0 }, st2: { wv: 0.5, pr: 0.6, fl: 0.92, punct: 1, back: 0 }, occ: 1 },
  reads: ['wv', 'pr', 'fl', 'punct', 'back'],
  budget: { draws: 6, drawsFar: 3, tris: 8000 },
  view: [0.7, 3.3, 0.32, 0.75, 2.5], detail: [0.1, 0.95, 0.1, 1.35, 0.9, 0.3], cam: [4, 1.7, -0.2],
  beacons: [[0, 1.12, 0.45, 0.8, 'ichor', (d) => (d.st.back ? 0.05 : 0.2 + 0.8 * c01(d.st.fl)) * d.glowK]],
  pick: [[-0.6, 0, -1.5, 0.6, 0.95, 0.3], [-0.45, 0, 0.3, 0.45, 1.65, 0.65]],
  // hands: on the crest from behind it, on the foot of the spine; never over her
  service: { collect: ['lift', [0.05, 1.3, 0.62], 'ichor_vial'], restart: ['crank', [0.5, 0.42, -1.4]], _: ['probe', [0.5, 0.5, -1.36], 'wand'] },
  sound: { r: 14, fn: 'bellows' },

  parts(q) {
    const far = q < 0.7, k = far ? 0.45 : 0.6, bone = [], chitin = [], sinew = far ? chitin : [];
    // the spine: one knuckled column, thick under her, thin where it rears
    bone.push(sweep(SPINE, (t) => (0.075 - 0.04 * t) * (far ? 1 : 1 + 0.3 * Math.pow(Math.abs(Math.cos(t * 21 * Math.PI)), 5)), { radial: far ? 5 : 7, nseg: far ? 12 : 42, q: 1, cap: true }));
    // the bed: its black pleated back, scalloped at the edges, and the roll under her knees
    const N = 11;
    chitin.push(sweep([[0, 0.565, -1.46], [0, 0.575, -0.9], [0, 0.572, -0.3], [0, 0.575, 0.2], [0, 0.6, 0.43]], (t) => (0.475 - 0.07 * Math.pow(2 * t - 1, 4)) * (0.91 + 0.09 * Math.sqrt(Math.abs(Math.sin(t * N * Math.PI)))),
      { radial: 8, nseg: far ? 6 : N * 3, q: far ? 0.7 : 1, up: [1, 0, 0], profile: FLAT(0.1), cap: true }));
    chitin.push(sweep([[-0.34, 0.66, -1.05], [0, 0.675, -1.05], [0.34, 0.66, -1.05]], (t) => 0.05 + 0.018 * Math.sin(t * Math.PI), { radial: 7, nseg: far ? 2 : 5, q: 1, cap: true }));
    // the ribs: out of the spine, round under the bed and up, open
    RIBS.forEach((r, i) => {
      const [z, s, h, w, short] = r, top = short ? 0.74 : h, path = [[s * 0.02, 0.12, z], [s * w * 0.62, 0.16, z - 0.04], [s * w * 1.0, 0.42, z - 0.03], [s * w * 1.09, top * 0.76, z + 0.04], [s * w * 0.9, top, z + 0.16]];
      bone.push(ribBand(path, 0.066 - 0.0012 * i, { q: k, segs: far ? 6 : 10, tip: 0.22, k: 0.42, twist: 0.9, keelSide: s, up: [0, 0, 1] }));
      if (short) sinew.push(tendonWrap(path, 0.62, 0.88, 0.058, { q: far ? 0.45 : 0.5, turns: 2.5 }));
    });
    // the rails: a cord each side, rib to rib, sagging, and the crest's claws with their dark cups
    for (const s of [-1, 1]) {
      const pts = [];
      for (let i = s < 0 ? 0 : 1; i < RIBS.length; i += 2) { const r = RIBS[i]; pts.push([s * r[3] * 1.0, 0.54, r[0]]); if (i + 2 < RIBS.length) pts.push([s * r[3] * 1.0, 0.505, r[0] + 0.17]); }
      sinew.push(sweep(pts, 0.017, { radial: 4, nseg: far ? 4 : 14, q: 1 }));
    }
    FLASK.forEach((f, i) => {
      const s = Math.sign(f[0]) || 1, y = f[1];
      bone.push(ribBand([[0, y - 0.2 + 0.04 * i, 0.56], [f[0] * 0.55, y - 0.15, 0.56], [f[0] * 0.98, y - 0.07, f[2] + 0.05], [f[0] + s * f[3] * 0.98, y + 0.05, f[2] + 0.02], [f[0] + s * f[3] * 0.8, y + f[4] * 0.62, f[2] + 0.02]], 0.022, { q: k, segs: far ? 5 : 9, tip: 0.3, up: [0, 0, 1] }));
      if (!far) chitin.push(latheX([[0, -0.03], [f[3] * 0.62, -0.012], [f[3] * 0.9, 0.028]], { seg: 8, q: 1 }).translate(f[0], y, f[2]),
        sweep([[f[0] - s * 0.045, y + 0.93 * f[4], f[2] + 0.028], [f[0] * 0.8 - s * 0.03, y + 1.13 * f[4], f[2] + 0.05], [f[0] * 0.35, y + 1.2 * f[4], 0.52], [0, y + 1.05 * f[4], 0.55]], (t) => 0.026 - 0.008 * Math.sin(t * Math.PI), { radial: 5, nseg: 7, q: 1, knot: 0.05 }));
    });
    // rooted at the foot and under the crest; the vein that carries the ichor off into the floor; the drip's thin reed
    bone.push(rootFlare([0.03, 0, -1.4], [0, 1, 0], 0.085, { q: 0.45, seed: 5, spread: 2.1, h: 0.16, roots: 6 }), boneKnot([0, 1.6, 0.3], 0.04, { q: 0.45, seed: 8 }));
    if (!far) {
      chitin.push(latheX([[0, -0.045], [0.032, -0.02], [0.03, 0.02], [0, 0.05]], { seg: 5, q: 1 }).translate(...PORT));
      chitin.push(sweep([[0, 0.9, 0.58], [0.12, 0.6, 0.64], [0.2, 0.25, 0.56], [0.24, -0.02, 0.44]], (t) => 0.024 + 0.02 * Math.pow(t, 6), { radial: 5, nseg: 14, q: 1, knot: 0.09 }));
      sinew.push(sweep([[0.02, 1.52, 0.42], [0.17, 1.47, 0.3], [0.2, 1.3, 0.2], [0.14, 1.17, 0.13]], (t) => 0.011 - 0.005 * t, { radial: 4, nseg: 7, q: 1 }));
    }
    return { base: far ? { bone, metal: chitin } : { bone, metal: chitin.concat(sinew) } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.rings = D._inst(S.g.belRing, S.m.bone, dev.u, N_RING, near, true);
    const w = FLUIDS.ichor;
    v.fluid = { uLL: dev.u.uLL, uC0: rawCol(w[0][0] * 0.8, w[0][1], w[0][2]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 0, uFlow: 0.01, uBub: 0.15, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.86 };
    const fm = D._mesh(S.g.belFluid, S.m.fluid, v.fluid, v.grp); fm.renderOrder = 8;
    D._farGeo(v, fm, S.g.belFluidFar);                       // (the crown is the bed's one light: it stays when the bed is far)
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.13, 0.1), uAlpha: 0.26 };
    v.glass = D._mesh(S.g.belGlass, S.m.glassF, v.glassDv, near); v.glass.renderOrder = 9;
    // six hair-fine threads: her line, and one up to each flask
    v.vein = { uColor: dev.u.uGlowC, uI: 0, uSpeed: 1.2, uSpacing: 0.8, uWidth: 0.07, uAmp: 0.45, uFront: -1e3, uFrontW: 0.4, uInner: 0, uTyped: 0 };
    v.thread = D._flex(6, 6, 3, S.m.vein, v.vein, near);
    v.end = FLASK.map((f) => new THREE.Vector3(f[0] * 0.98, f[1] + f[4] * 0.12, f[2] + f[3]));
    v.port = new THREE.Vector3(...PORT); v.elbow = new THREE.Vector3(); v.laid = 0;
    v.p = new THREE.Vector3(); v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.d = new THREE.Vector3();
    v.s = { wv: 0.01, pr: 0.01, fl: 0.01, crack: 0.01, bl: 0.01, on: 0.01 };
    v.dark = rawCol(0.085, 0.07, 0.08); v.light = rawCol(0.8, 0.8, 0.78); v.cfg = null;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, e1 = 1 - Math.exp(-dt * 1.5);
    s.wv += (c01(st.wv) * dev.pwK - s.wv) * e1; s.pr += (c01(st.pr) * dev.pwK - s.pr) * e1;
    s.on += ((st.wv > 0 ? dev.pwK : 0) - s.on) * e1;
    // the bladder: her hold says how full it stands; with nobody near it follows the pump (fills in 50 s, empties in 20)
    const ho = f.occ[0] && f.occ[0].last ? f.occ[0].last.hold : null, full = c01(ho && Number.isFinite(ho.bl) ? ho.bl : st.pr), gap = full - s.bl, most = dt * (gap > 0 ? 0.02 : 0.05);
    s.bl += gap > most ? most : gap < -most ? -most : gap;
    s.fl += (c01(st.fl) - s.fl) * (1 - Math.exp(-dt * 0.8));
    s.crack += ((st.punct ? 1 : 0) - s.crack) * Math.min(1, dt * 0.15);                                                     // (runs out over about 20 s)
    pulseStep(dev, 0.25 * (0.4 + 0.6 * s.wv), f);
    // the crown: five flasks one after another; a holed one has let its share go, a burst crown is dark
    v.fluid.uLevel = st.back ? 0 : 5 * s.fl * (1 - 0.35 * s.crack);
    v.fluid.uI += glowStep((st.back ? 0 : 0.34 + 0.06 * Math.sin(dev.ph)) * dev.glowK - v.fluid.uI);
    v.glass.visible = !st.back;
    v.vein.uI += glowStep((0.04 + 0.5 * s.on) * dev.glowK - v.vein.uI);
    v.vein.uSpeed = 1.2 * (s.on > 0.3 ? 1 : 0);
    if (!f.full) return;
    const m = D._model(f.occ[0]);
    sleeves(D, dev, v, m); bladder(dev, v);
    v.rings.instanceMatrix.needsUpdate = true;
    if (v.cfg !== dev.cfg) tint(dev, v);
    threads(D, dev, v, m, ho);
  },

  // her arms give with the press (pose_bellows.js reads both)
  hx(D, dev, v, s, out) { out.pr = v.s.pr; out.wp = dev.ph; out.drn = v.s.fl; },
};
// frame()'s parts, each a function of its own that takes no number (V8 boxes one it hands to a call it does not inline,
// and one long frame() has no room left to inline anything)
function sleeves(D, dev, v, m) {
  const s = v.s, M = v.rings.instanceMatrix.array;
  let n = 0;
  for (let l = 0; l < LIMBS; l++) {
    const arm = l < 2;
    let r = RADII[l], jl = null, ju = null, len = 0, up = 0;
    if (m) {
      const B = m.B; jl = m.j[JOINTS[l]]; ju = arm ? m.j[UPPER[l]] : null;
      r = ((arm ? Math.max(B.armW, B.armD) : Math.max(B.shinW, B.shinD)) / 2 + 0.9) * m.s;
      len = arm ? B.lowerArm : B.shinLen; up = arm ? B.upperArm : 0;
    }
    for (let i = 0; i <= SEG; i++) {
      // the two ends of pleat i (i == SEG: the last hoop alone), wrist to shoulder or ankle to knee
      for (let h = 0; h < 2; h++) {
        const u = Math.min(1, (i + h) / SEG), p = h ? v.b : v.a;
        if (!m || !jl) { const A = REST[l][0], B = REST[l][1]; p.x = A.x + (B.x - A.x) * u; p.y = A.y + (B.y - A.y) * u; p.z = A.z + (B.z - A.z) * u; }
        else {
          if (!arm) { p.x = 0; p.y = -len * (0.86 - 0.72 * u); p.z = 0; jl.localToWorld(p); }
          else if (u < 0.5 || !ju) { p.x = 0; p.y = -len * (0.8 - 1.5 * u); p.z = 0; jl.localToWorld(p); }
          else { p.x = 0; p.y = -up * (0.92 - 1.3 * (u - 0.5)); p.z = 0; ju.localToWorld(p); }
          D._toLocal(dev, p, p);
        }
      }
      // the wave: a squeeze that climbs the limb, each sleeve a quarter behind the last
      const w = Math.sin(dev.ph - i * 0.75 - l * 1.571), k = w > 0 ? w * w : 0, a = r * (1.05 - 0.1 * s.pr * k), taper = arm ? 1 + 0.05 * i : 1 + 0.04 * i;
      if (i < SEG) { Q[0] = a * taper * (1.06 + 0.02 * ((i * 7 + l * 3) % 3)); Q[1] = 0.98; ring(M, n++, v.a, v.b); }
      if (i === SEG) v.b.copy(v.a).addScaledVector(v.d, 0.02);
      Q[0] = a * taper * 1.02; Q[1] = 0; ring(M, n++, v.a, v.b);
    }
  }
}

function bladder(dev, v) {
  const s = v.s, M = v.rings.instanceMatrix.array;
  let n = LIMBS * (2 * SEG + 1);
  // the bladder: the same pleats lying along the spine, heaving a beat behind the arms
  for (let i = 0; i <= BLAD; i++) {
    const w = 0.5 + 0.5 * Math.sin(dev.ph - 2.2 + i * 0.35), end = i === 0 || i === BLAD ? 0.55 : 1, fat = (0.09 + 0.07 * s.bl * (0.85 + 0.15 * w)) * (0.8 + 0.2 * Math.sin((i + 0.5) / BLAD * Math.PI));
    v.a.set(0.01, 0.35, -1.12 + i * 0.16); v.b.set(0.01, 0.35, -1.12 + (i + 1) * 0.16);
    if (i < BLAD) { Q[0] = fat; Q[1] = 0.96; ring(M, n++, v.a, v.b); }
    Q[0] = (0.07 + 0.045 * s.bl) * end; Q[1] = 0; ring(M, n++, v.a, v.b);
  }
}

// the Looks' own colours: the sleeve, the bone, the light of the drops
function tint(dev, v) {
  const R = v.rings;
  v.cfg = dev.cfg;
  setHex(v.dark, dev.cfg.sleeve, '#2a2430'); setHex(v.light, dev.cfg.bone, '#c9bfa4');
  v.dark.multiplyScalar(1.15); v.light.multiplyScalar(1.2);
  v.vein.uAmp = 0.1 + 0.5 * c01(dev.cfg.bead, 0.7);
  for (let i = 0, k = 0; i < N_RING; i++) {
    // pleat, hoop, pleat, hoop ... and a hoop alone at the end of each sleeve and of the bladder
    const per = i < LIMBS * (2 * SEG + 1) ? 2 * SEG + 1 : 2 * BLAD + 1; k = i < LIMBS * (2 * SEG + 1) ? i % per : i - LIMBS * (2 * SEG + 1);
    const c = k % 2 === 0 && k < per - 1 ? v.dark : v.light, g = 0.86 + 0.14 * ((i * 5) % 4) / 3;
    R.instanceColor.array[i * 3] = c.r * g; R.instanceColor.array[i * 3 + 1] = c.g * g; R.instanceColor.array[i * 3 + 2] = c.b * g;
  }
  R.instanceColor.needsUpdate = true;
}

function threads(D, dev, v, m, ho) {
  // the threads: to the flasks once; her line where her elbow is
  const T = v.thread;
  if (!v.laid) { v.laid = 1; for (let i = 0; i < 5; i++) T.set(i + 1, v.port, v.end[i], 0.05, 0.0022); }
  if (m && m.j.elbowL && !(ho && ho.ln === 0)) {
    v.elbow.x = 0; v.elbow.y = 0.3; v.elbow.z = -m.B.armD * 0.5 - 0.6; m.j.elbowL.localToWorld(v.elbow); D._toLocal(dev, v.elbow, v.elbow);
    T.set(0, v.elbow, v.port, 0.04, 0.0026);
  } else T.hide(0);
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

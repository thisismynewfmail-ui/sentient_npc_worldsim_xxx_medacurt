// kind_arbour.js - the Mending Arbour: a ribcage lying on its back, grown into an alcove, tied to one long bone, the
// sloped board. The spine comes up out of the floor behind her head, runs along over her and thins toward her feet; four pairs
// of ribs come down from it, each rooted in the floor and tied to the board by a strut; five three-jointed fingers of bone
// hang from knuckles along the spine on their tendons; a cage of six rings closes round one hurt limb and fills with amber.
//
// WHAT EACH PART SHOWS: the fingers - st.fing (folded up, hovering, at work) and st.lim (which limb); the cage - st.lim and
// st.cg (its rings open or closed); the amber in it - the last of st.cg (the resin poured and hard) and st.knit (its light);
// the two lit rings on the limb - st.clue.set (where the player's two rings must stand to guide the setting); the sap in two
// ribs - the deck's power; the tendons - the fingers' pull.
//
// The machine stands in the middle of its alcove, one cell in FRONT of its anchor (layout.md 8.5: the anchor is under the
// board's head, the healer's cell beside the middle): everything here lies round z = -1.
import * as THREE from 'three';
import { UP, c01, hexCol, mergeX, sweep, FLAT, pathArc, rootFlare, boneKnot, tendonWrap, ribBand, vertebralArch, latheX,
} from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { SLOPE } from './pose_arbour.js';

const LIE = [0, 0.66, -0.65], STAND = [0.82, 0.05, -1];   // where she lies, where the healer stands (as Arbour.body_at)
const boardY = (z) => LIE[1] - 0.075 + (z - LIE[2]) * Math.tan(SLOPE);      // the board's top under her
const SPINE = [[0, -0.02, 0.36], [0, 0.55, 0.42], [0, 1.2, 0.42], [0, 1.85, 0.28], [0, 2.24, -0.12], [0, 2.36, -0.75], [0, 2.3, -1.4], [0, 2.1, -2.0], [0, 1.88, -2.36]];
const CURVE = new THREE.CatmullRomCurve3(SPINE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
// the spine's height over z along the arbour (its upper run), by its own curve
function top(z) { let lo = 0.45, hi = 1; for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (CURVE.getPointAt(m).z > z) lo = m; else hi = m; } return CURVE.getPointAt(lo).y; }

const RIB_Z = [-0.06, -0.58, -1.5, -2.1], RIBS = [];         // (the wide gap between the second and the third is the healer's)
RIB_Z.forEach((z, i) => {
  const y = top(z), w = [0.8, 0.86, 0.84, 0.72][i], back = [0.08, 0.04, -0.05, -0.1][i];
  for (const s of [-1, 1]) {
    const k = s < 0 ? 1 : 0.97;
    RIBS.push({ s, z, path: [[s * 0.05, y, z], [s * w * 0.52, y + 0.03, z + back * 0.4], [s * w * 0.95 * k, y - 0.42, z + back], [s * w * 1.04 * k, y * 0.52, z + back * 0.8],
      [s * w * 0.98 * k, 0.42, z + back * 0.3], [s * w * 0.93 * k, 0, z]] });
  }
});
const SAP = [2, 5];                                         // the two ribs that carry the sap
const N = 5, LEN = [0.62, 0.52, 0.34];                      // the fingers and their three bones
const L0 = LEN[0], L1 = LEN[1];
const ROOT = [[-0.1, -0.35], [0.11, -0.72], [-0.12, -1.08], [0.1, -1.44], [-0.09, -1.82]].map(([x, z]) => new THREE.Vector3(x, top(z) - 0.13, z));
// the limb's two ends while nobody's own joints can be read (a stand-in's place): elbows and wrists, knees and ankles
const LIMB = [null, [[-0.27, 0.7, -0.66], [-0.32, 0.66, -0.92]], [[0.27, 0.7, -0.66], [0.32, 0.66, -0.92]], [[-0.08, 0.56, -1.36], [-0.08, 0.49, -1.72]], [[0.08, 0.56, -1.36], [0.08, 0.49, -1.72]]];
const JOINT = ['', 'elbowL', 'elbowR', 'kneeL', 'kneeR'];
const REST = [0, 2.02, -1.0];                               // the cage with no limb to hold: drawn up under the spine

const wide = (t) => 0.35 - 0.06 * Math.sin(Math.PI * t) - 0.1 * t * t;      // the board's half width along it
const board = (q) => {                                       // one long paddle, waisted, thicker at its head
  const pts = []; for (let i = 0; i <= 6; i++) { const z = 0.24 - 2.44 * i / 6; pts.push([0, boardY(z) - 0.055, z]); }
  return sweep(pts, (t) => wide(t) * (t < 0.03 || t > 0.97 ? 0.8 : 1), { profile: FLAT(0.15), radial: 12, segs: 7, cap: true, up: [1, 0, 0], q });
};
// one finger bone: a waisted shaft between two knuckled heads (its last one ends in a blunt pad, never a point: these
// hands set bones). A long bone of biomech.js costs twice as much, and there are fifteen
const phalanx = (L, r, last, k, near) => sweep([[0, 0, 0], [0.012, L * 0.5, 0.008], [0, L, 0]], (t) => r * (0.72 + 0.75 * Math.exp(-(((t - 0.07) / 0.09) ** 2)) + (last ? 0.7 : 0.5) * Math.exp(-(((t - 0.94) / 0.08) ** 2))) * (t < 0.01 || t > 0.99 ? 0.6 : 1),
  { radial: near ? 5 : 4, cap: true, aK: k, ts: near ? [0, 0.05, 0.14, 0.26, 0.76, 0.93, 1] : [0, 0.1, 0.5, 1] });
const fingers = (near) => { const out = []; for (let k = 0; k < N * 3; k++) out.push(phalanx(LEN[k % 3], [0.036, 0.029, 0.022][k % 3], k % 3 === 2, k, near)); return mergeX(out); };
function shapes(g) {
  if (g.arbFing) return;
  g.arbFing = fingers(true); g.arbFingFar = fingers(false);
  // the cage: six rings of rib on two keels, one metre long along +y (scaled to the limb), its rings 0.112 m round it
  const rings = [];
  for (let i = 0; i < 6; i++) rings.push(sweep(pathArc([0, 0.06 + i * 0.176, 0], 0.112 + 0.006 * (i % 2), 0.72 + (i % 2) * 0.1, TAU - 0.82 + (i % 2) * 0.1, 18), (t) => 0.009 + 0.005 * Math.sin(Math.PI * t), { radial: 4, nseg: 14, cap: true, profile: FLAT(1.1) }));
  for (const a of [Math.PI * 0.72, Math.PI * 1.36]) rings.push(sweep([[Math.cos(a) * 0.118, 0.02, Math.sin(a) * 0.118], [Math.cos(a) * 0.13, 0.5, Math.sin(a) * 0.13], [Math.cos(a) * 0.118, 0.98, Math.sin(a) * 0.118]], 0.012, { radial: 4, segs: 6, cap: true, knot: 0.17 }));
  g.arbCage = mergeX(rings);
  // the amber: a lobed sleeve inside the rings
  const prof = []; for (let i = 0; i <= 10; i++) { const t = i / 10; prof.push([0.104 * (1 - 0.35 * Math.exp(-((t / 0.05) ** 2)) - 0.35 * Math.exp(-(((1 - t) / 0.05) ** 2))) + 0.007 * Math.cos(t * TAU * 5.7), t]); }
  g.arbAmber = latheX(prof.reverse(), { seg: 12 });
  g.arbMark = sweep(pathArc([0, 0, 0], 0.127, 0.7, TAU - 0.7, 20), 0.0045, { cap: true, radial: 3, nseg: 20 });
}

const KIND = {
  tier: 'standard', at: [0, 1.1, -1], far: true, batch: false,
  seats: [seat(LIE[0], LIE[1], LIE[2], Math.PI), seat(STAND[0], STAND[1], STAND[2], Math.PI / 2)], pose: ['arbour', 'healer'],
  origin: LIE.map((v, i) => (v + STAND[i]) / 2),           // (the server's tile places the model by the middle of its places: g.ax)
  standin: { on: 'endure', off: 'doze', night: 'doze', mix: [['sag', 0.2]] },
  demo: { st: { lim: 3, knit: 0.45, cg: 1, fing: 0.25, clue: { set: [0.4, 0.7] } }, st2: { lim: 1, knit: 0, cg: 0.5, fing: 1, clue: { set: [0.3, 0.75] } }, occ: 2 },
  reads: ['lim', 'knit', 'cg', 'fing'],
  budget: { draws: 9, drawsFar: 3, tris: 10000 },
  view: [1.2, 6.4, 0.16, 0.35, -0.75], detail: [0, 0.8, -1.2, 1.55, -0.45, 0.62], cam: [4.8, 1.9, -0.15],
  beacons: [[0, 1.05, -1.0, 0.9, '#ffb04a', (d) => (0.25 + 0.75 * c01(d.st.knit)) * d.glowK], [0, 2.3, -1.4, 0.5, 'glow']],
  pick: [[-0.9, 0, -2.4, 0.9, 1.0, 0.45], [-0.5, 1.7, -2.3, 0.5, 2.5, 0.45]],
  service: { resin: ['pour', [0.8, 1.55, -1.5], 'canister'], carry: ['lift', [0.78, 0.92, -1.92], 'clot_silk'], _: ['probe', [0.78, 1.05, -1.62], 'wand'] },
  sound: { r: 12, fn: 'arbour' },

  parts(q) {
    const far = q < 0.7, qb = far ? 0.4 : 0.7, bone = [], chitin = [], glow = [], vein = [];
    if (far) bone.push(sweep(SPINE, (t) => 0.13 - 0.05 * t, { radial: 5, segs: 6, knot: 0.35 }));
    else {
      bone.push(vertebralArch(SPINE, { q: 0.5, pitch: 0.38, scale: (t) => 1.15 - 0.5 * t, vert: { r: 0.09, h: 0.17, proc: 0.15, trans: 0.09, artic: false }, back: [0, 1, 0.3] }));
      chitin.push(sweep(SPINE, (t) => 0.08 - 0.035 * t, { radial: 6, nseg: 14 }));
    }
    bone.push(rootFlare([0, 0, 0.36], [0, 1, 0], 0.12, { q: qb, seed: 4, spread: 2.2, h: 0.3, seg: 11, nv: 4, roots: 4 }), boneKnot([0, 1.88, -2.38], 0.055, { q: qb * 0.7, seed: 8, sz: 1.5 }));
    RIBS.forEach((r, i) => {
      bone.push(ribBand(r.path, 0.046, { q: far ? 0.45 : 0.7, segs: far ? 5 : 6, tip: 0.8, keelSide: r.s, up: [0, 0, 1] }));
      // its foot in the floor, and its cartilage to the board: nothing of the arbour stands by itself
      const y = boardY(r.z) - 0.05, e = r.path[3];
      bone.push(sweep([[e[0] * 0.99, y + 0.16, r.z], [r.s * 0.6, y - 0.03, r.z], [r.s * 0.12, y - 0.02, r.z]], (t) => 0.034 - 0.012 * Math.sin(Math.PI * t), { radial: far ? 4 : 5, nseg: far ? 4 : 6 }));
      if (!far) {
        bone.push(rootFlare([r.path[5][0], 0, r.z], [0, 1, 0], 0.03, { q: i % 6 < 2 ? 0.7 : 0.4, seed: 11 + i, h: 0.13, roots: 2, seg: 8, nv: 3 }));
        if (i % 4 === 1) chitin.push(tendonWrap(r.path, 0.015, 0.06, 0.044, { q: 0.5, turns: 1.6, a0: i }));
      }
    });
    bone.push(board(far ? 0.5 : 1));
    if (!far) {
      // ribs of its own under her: low rounded ridges across the board, and a rim of knuckles
      for (let i = 0; i < 6; i++) { const z = 0.05 - i * 0.36, w = 0.74 * wide((0.24 - z) / 2.44); chitin.push(sweep([[-w * 0.92, boardY(z) - 0.065, z], [-w * 0.6, boardY(z) - 0.022, z + 0.01], [0, boardY(z) - 0.008, z + 0.02], [w * 0.6, boardY(z) - 0.022, z + 0.01], [w * 0.92, boardY(z) - 0.065, z]], 0.014, { radial: 4, segs: 9, cap: true })); }
      // the knuckles the fingers hang from
      for (const p of ROOT) bone.push(boneKnot([p.x, p.y + 0.02, p.z], 0.07, { q: 0.35, seed: 60 + (p.z * -10 | 0), sx: 1.1 }));
      // the rack at its foot: a hooked bone with two splints, both ends of each drawn to a claw
      bone.push(sweep([[0.735, 1.16, -2.18], [0.84, 0.97, -2.04], [0.8, 0.88, -1.84], [0.66, 0.89, -1.79], [0.58, 0.95, -1.82]], (t) => 0.024 * Math.min(1, (1.04 - t) * 3), { radial: 6, nseg: 12, cap: true, profile: FLAT(0.6) }));
      for (let i = 0; i < 2; i++) bone.push(sweep([[0.63 + i * 0.05, 0.89, -1.72], [0.66 + i * 0.05, 0.92, -1.76], [0.72 + i * 0.05, 0.945, -1.9], [0.72 + i * 0.05, 0.925, -2.06], [0.73 + i * 0.05, 0.88, -2.12]], (t) => 0.015 * Math.min(1, t * 5 + 0.12, (1 - t) * 5 + 0.12), { radial: 5, nseg: 10, cap: true, profile: FLAT(0.5) }));
      // the place the healer stands on, and the two feeds that come out of the floor to the sap ribs
      chitin.push(latheX([[0.27, 0], [0.26, 0.035], [0.2, 0.05], [0, 0.045]], { seg: 14 }).translate(0.84, 0, -1));
      for (const i of SAP) {
        const p = RIBS[i].path, s = RIBS[i].s, h = sweep([[s * 0.2, -0.05, RIBS[i].z - 0.14], [s * 0.26, 0.1, RIBS[i].z - 0.13], [s * 0.5, 0.13, RIBS[i].z - 0.1], [s * 0.72, 0.2, RIBS[i].z], [p[4][0] * 0.97, p[4][1], p[4][2]]], (t) => 0.034 + 0.02 * Math.exp(-((t / 0.12) ** 2)) + 0.006 * Math.cos(t * 40), { radial: 6, nseg: 10 });
        chitin.push(h);
        vein.push(sweep(p.slice(0, 5).map((a) => [a[0] * 0.93 - s * 0.02, a[1] - 0.045, a[2]]), 0.014, { radial: 5, nseg: 14, aT: 'metres' }));
      }
      // two seams of light: along the board's edge and under the spine
      for (const s of [-1, 1]) glow.push(sweep([0, 1, 2, 3, 4, 5].map((i) => { const z = 0.18 - i * 0.43; return [s * wide((0.24 - z) / 2.44) * 0.9, boardY(z) - 0.026, z]; }), 0.005, { radial: 3, nseg: 8 }));
      glow.push(sweep([0, 1, 2, 3, 4].map((i) => { const z = -0.2 - i * 0.44; return [0, top(z) - 0.1, z]; }), 0.006, { radial: 3, nseg: 8 }));
    }
    return far ? { base: { bone, chitin } } : { base: { bone, chitin, glow }, sap: { vein } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the five fingers: fifteen bones moved in one draw
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.fingDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.2, uBones: v.bones };
    const fm = D._mesh(S.g.arbFing, S.m.mv('bone', 'SKIN'), v.fingDv, v.grp);
    fm.frustumCulled = false; D._farGeo(v, fm, S.g.arbFingFar);
    // the sap in two ribs
    v.sapDv = { uColor: hexCol('#ffbf50'), uI: 0, uSpeed: 0.12, uSpacing: 0.5, uWidth: 0.2, uAmp: 0.35 };
    D._static(dev, v, 'sap', near);
    for (const st of v.statics) if (st.part === 'sap') st.mesh.userData.dv = v.sapDv;
    // the cage, its amber, the two rings of light on the limb
    v.cage = new THREE.Group(); near.add(v.cage);
    D._mesh(S.g.arbCage, S.m.bone, dev.u, v.cage);
    v.amber = new THREE.Group(); v.cage.add(v.amber);
    v.amberDv = { uLL: dev.u.uLL, uI: 0, uGrow: 0, uSeed: dev.seed % 11, uVeinC: hexCol('#ffbf50') };
    D._mesh(S.g.arbAmber, S.m.resinF, v.amberDv, v.amber).renderOrder = 9;
    v.markDv = { uColor: hexCol('#ffe6a8'), uI: 0 };
    v.marks = D._inst(S.g.arbMark, S.m.glow, v.markDv, 2, v.cage); v.marks.renderOrder = 10;
    v.tendons = D._flex(N, 6, 4, S.m.sinew, dev.u, v.att);
    const V = () => new THREE.Vector3(0.5, 0.5, 0.5);
    v.a = V(); v.b = V(); v.ax = V(); v.mid = V(); v.side = V(); v.t = V(); v.w = V(); v.e = V(); v.p = V(); v.m4 = new THREE.Matrix4();
    v.tip = []; for (let i = 0; i < N; i++) v.tip.push(new THREE.Vector3(ROOT[i].x * 3, ROOT[i].y - 0.75, ROOT[i].z));
    v.A = new THREE.Vector3(...REST); v.B = new THREE.Vector3(REST[0], REST[1], REST[2] - 0.26);
    v.s = { fing: 0.01, cg: 0.26, knit: 0.01, fill: 0.01, hold: 0.01, pull: 0.01, creak: 0.5 };
    v.T = new Float64Array(11);
    v.marks.setMatrixAt(0, v.m4); v.marks.setMatrixAt(1, v.m4);
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, t = f.t, run = dev.pwK, k1 = 1 - Math.exp(-dt * 1.6), lim = Math.min(4, Math.max(0, st.lim | 0));
    s.fing += (c01(st.fing) * run - s.fing) * k1;
    s.cg += (c01(st.cg) - s.cg) * k1;
    s.knit += (c01(st.knit) - s.knit) * k1;
    s.fill += (Math.min(1, Math.max(0, (c01(st.cg) - 0.72) / 0.18)) - s.fill) * (1 - Math.exp(-dt * 0.7));
    s.hold += ((lim ? 1 : 0) - s.hold) * k1;
    pulseStep(dev, 0.3, f);
    const wave = 0.5 + 0.5 * Math.sin(dev.ph);
    v.sapDv.uI += glowStep(0.75 * run - v.sapDv.uI); v.sapDv.uSpeed = 0.05 + 0.14 * run;
    const look = dev.cfg && typeof dev.cfg.resin === 'string' ? dev.cfg.resin : '#ffbf50';
    if (look !== v.resin) { v.resin = look; if (/^#[0-9a-f]{6}$/i.test(look)) { v.sapDv.uColor = hexCol(look); v.amberDv.uVeinC = hexCol(look); } }   // (the Looks' resin glow)
    // 1. the limb: from her own joints when she is near, else where a woman's limb lies
    const m = lim && f.full ? D._model(first(f.occ, 0)) : null;
    if (m && m.j[JOINT[lim]]) {
      const j = m.j[JOINT[lim]], L = lim < 3 ? m.B.lowerArm : m.B.shinLen;
      v.p.x = v.p.z = 0; v.p.y = -L * 0.12; j.localToWorld(v.p); D._toLocal(dev, v.p, v.a);
      v.p.x = v.p.z = 0; v.p.y = -L * 0.88; j.localToWorld(v.p); D._toLocal(dev, v.p, v.b);
    } else if (lim) { const P = LIMB[lim]; v.a.set(P[0][0], P[0][1], P[0][2]); v.b.set(P[1][0], P[1][1], P[1][2]); }
    else { v.a.set(REST[0], REST[1], REST[2]); v.b.set(REST[0], REST[1], REST[2] - 0.26); }
    const A = v.A, B = v.B, X = v.ax;
    A.x += (v.a.x - A.x) * k1; A.y += (v.a.y - A.y) * k1; A.z += (v.a.z - A.z) * k1; B.x += (v.b.x - B.x) * k1; B.y += (v.b.y - B.y) * k1; B.z += (v.b.z - B.z) * k1;
    X.x = B.x - A.x; X.y = B.y - A.y; X.z = B.z - A.z;
    const len = Math.max(0.05, Math.sqrt(X.x * X.x + X.y * X.y + X.z * X.z)); X.x /= len; X.y /= len; X.z /= len;
    v.mid.addVectors(v.A, v.B).multiplyScalar(0.5);
    v.side.crossVectors(v.ax, UP).normalize();
    // 2. the fingers: folded up under the spine, hovering over the splint while it knits, busy round the limb at work; with
    //    a healer there they are slower and two of them wait over her hands
    const heal = first(f.occ, 1) !== null, e = s.fing, amp = 0.004 + 0.016 * e, hz = heal ? 0.15 : 0.3, out = lim === 1 || lim === 3 ? -1 : 1;
    const busy = s.hold * smooth((e - 0.35) / 0.5), one = s.hold * smooth((e - 0.05) / 0.15);
    s.pull += (e - s.pull) * k1;
    const T = v.T;
    T[0] = t; T[1] = lim > 2 ? 1.42 : 1.2; T[2] = len; T[3] = e; T[4] = amp; T[5] = TAU * hz; T[6] = out; T[7] = busy; T[8] = one; T[9] = wave; T[10] = 1 - Math.exp(-dt * 5);
    for (let i = 0; i < N; i++) finger(D, dev, v, i, heal, f.full);
    if (!f.full) return;
    v.tendons.commit();
    cage(dev, v, lim);
  },

  hx(D, dev, v, s, out) { out.lim = dev.st.lim | 0; out.u = c01(dev.st.knit) / 0.8; },
  onFx() {},
};
// (frame()'s parts, each its own function with its numbers in v.T and its arithmetic written out: a computed number handed
// to a helper that is not inlined is boxed, and there are five fingers a frame)
function finger(D, dev, v, i, heal, full) {
  const T = v.T, R = ROOT[i], sg = R.x < 0 ? -1 : 1, al = (i - 2) / 2, w = i === 2 ? T[8] : T[7], a1 = T[5] * T[0] + i * 1.9 + dev.seed % 7;
  const an = T[6] * (0.12 + 0.3 * (i % 2) + 0.35 * Math.abs(al)), r = 0.03 + 0.118 * T[1] + (heal && (i === 1 || i === 3) ? 0.12 : 0), ca = Math.cos(an), sa = Math.sin(an) * (v.side.x < 0 ? -1 : 1);
  // at work: the pad on the cage's top, moving in a small figure of eight (while the bone knits one finger keeps a pad on
  // the cage, the rest are folded away); folded: hanging in a loose hook beside her, not over her. Between the two it goes
  // over her in a high arc, never along her
  const dx = v.side.x * sa, dy = ca + v.side.y * sa, dz = v.side.z * sa, l = al * T[2] * 0.42 + T[4] * Math.sin(a1), c = T[4] * 0.6 * Math.sin(2 * a1), W = 1 - w;
  const x = (v.mid.x + v.ax.x * l + dx * r + v.side.x * c) * w + (R.x + sg * (0.5 + 0.02 * i)) * W, y = (v.mid.y + v.ax.y * l + dy * r + v.side.y * c) * w + (R.y - 0.62 + 0.09 * (i % 3) + 0.012 * T[9]) * W + 1.6 * w * W;
  const z = (v.mid.z + v.ax.z * l + dz * r + v.side.z * c) * w + (R.z + 0.16 * (i % 2 ? 1 : -1)) * W, tip = v.tip[i], k = T[10];
  tip.x += (x - tip.x) * k; tip.y += (y - tip.y) * k; tip.z += (z - tip.z) * k;
  // the wrist over the pad, then the two long bones to it, their elbow out and up
  const hx = dx * 0.35 * w + sg * 0.6 * W, hy = (0.9 + dy * 0.35) * w + 0.8 * W, hz = dz * 0.35 * w, h = LEN[2] / Math.sqrt(hx * hx + hy * hy + hz * hz);
  v.w.x = tip.x + hx * h; v.w.y = tip.y + hy * h; v.w.z = tip.z + hz * h;
  reach(R, v.w, i, v.e, v.p);
  bone(v, i * 3, R, v.e); bone(v, i * 3 + 1, v.e, v.p); bone(v, i * 3 + 2, v.p, tip);
  if (!full) return;
  v.a.x = R.x * 0.3; v.a.y = R.y + 0.05; v.a.z = R.z + 0.12;
  v.b.x = v.e.x * 0.75 + v.p.x * 0.25; v.b.y = v.e.y * 0.75 + v.p.y * 0.25; v.b.z = v.e.z * 0.75 + v.p.z * 0.25;
  const a = D._toWorld(dev, v.a), b = D._toWorld(dev, v.b);        // (its tendon, taut at work)
  if (v.s.pull > 0.5) v.tendons.set(i, a, b, 0.005, 0.008); else v.tendons.set(i, a, b, 0.04, 0.008);
}
function cage(dev, v, lim) {
  const s = v.s, st = dev.st, len = v.T[2], g = (1 + 0.75 * (1 - s.cg)) * v.T[1], c = v.cage, S = c.scale;
  // 3. the cage (its open side toward her, so her other leg lies free): closed round the limb by st.cg, open and drawn up
  // when it holds nothing; the amber fills it from one end
  c.position.copy(v.A); c.quaternion.setFromUnitVectors(UP, v.ax); if (lim === 2 || lim === 4) c.quaternion.multiply(HALF); S.x = S.z = g; S.y = len;
  const fill = s.fill * s.hold;
  v.amber.visible = fill > 0.02; v.amber.scale.y = fill > 0.02 ? fill : 0.02;
  v.amberDv.uGrow = s.knit; v.amberDv.uI += glowStep((0.35 + 1.2 * s.knit * (0.75 + 0.25 * v.T[9])) * dev.glowK - v.amberDv.uI);
  // 4. the clue of the setting: two rings of light where the bone wants to be held
  const C = st.clue ? st.clue.set : null, lit = Array.isArray(C) && lim > 0 && c01(st.fing) > 0.9;
  if (lit) for (let i = 0; i < 2; i++) { v.marks.instanceMatrix.array[i * 16 + 13] = c01(C[i]); v.marks.instanceMatrix.needsUpdate = true; }
  v.markDv.uI += glowStep((lit ? 0.9 * dev.glowK : 0) - v.markDv.uI);
  v.marks.visible = v.markDv.uI > 0.01;
}
const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const HALF = new THREE.Quaternion(0, 1, 0, 0);
// biomech.js's ik2 for one finger, written out: two bones from the root a toward b, the elbow bent out (sg) and up
function reach(a, b, i, elbow, end) {
  const sg = a.x < 0 ? -1 : 1, al = (i - 2) / 2;
  let x = b.x - a.x, y = b.y - a.y, z = b.z - a.z;
  const d = Math.max(1e-4, Math.sqrt(x * x + y * y + z * z)), c = Math.min((L0 + L1) * 0.999, Math.max(L0 - L1 + 0.001, d));
  x /= d; y /= d; z /= d;
  const u = (L0 * L0 - L1 * L1 + c * c) / (2 * c), h = Math.sqrt(Math.max(0, L0 * L0 - u * u)), k = sg * x + 0.35 * y + 0.35 * al * z;
  const px = sg - k * x, py = 0.35 - k * y, pz = 0.35 * al - k * z, n = h / Math.max(1e-4, Math.sqrt(px * px + py * py + pz * pz));
  elbow.x = a.x + x * u + px * n; elbow.y = a.y + y * u + py * n; elbow.z = a.z + z * u + pz * n;
  end.x = a.x + x * c; end.y = a.y + y * c; end.z = a.z + z * c;
}
// a phalanx from a toward b, at its own length: turned and placed, never stretched (its +y along the bone, its side level)
function bone(v, k, a, b) {
  const E = v.bones[k].elements, dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, l = 1 / Math.max(1e-5, Math.sqrt(dx * dx + dy * dy + dz * dz)), x = dx * l, y = dy * l, z = dz * l;
  const m = Math.sqrt(x * x + y * y), up = m > 1e-3, sx = up ? y / m : 1, sy = up ? -x / m : 0;     // (side = (y, -x, 0): level across)
  E[0] = sx; E[1] = sy; E[2] = 0; E[4] = x; E[5] = y; E[6] = z; E[8] = sy * z; E[9] = -sx * z; E[10] = sx * y - sy * x; E[12] = a.x; E[13] = a.y; E[14] = a.z;
}
function first(occ, slot) {
  for (let i = 0; i < occ.length; i++) { const h = occ[i].last && occ[i].last.hold; if (h && (h.s | 0) === slot) return occ[i]; }
  return null;
}
export default KIND;

// its voice: a warm low hum in the bone while it is fed, and now and then a tendon's creak, oftener at work
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'triangle'; o.frequency.value = 58 + dev.seed % 6; lp.type = 'lowpass'; lp.frequency.value = 220;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain] };
  }
  const e = v ? v.s.fing : 0;
  dev.snd.gain.gain.setTargetAtTime(0.03 * k * (0.4 + 0.6 * dev.pwK), c.currentTime, 0.3);
  if (!v) return;
  v.s.creak -= f.dt * (0.12 + 0.5 * e);
  if (v.s.creak <= 0) { v.s.creak = 0.7 + (dev.seed * 7 + Math.floor(f.t)) % 5 * 0.2; const g = au.vol.effects; if (g > 0.01 && e > 0.05) au._burst(e > 0.6 ? 420 : 900, 0.07, 0.035 * k / g, 6); }
}

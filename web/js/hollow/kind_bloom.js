// kind_bloom.js - the Root Bloom: one root comes up through the floor at the bed's foot and splits. One limb runs forward under
// the bed, its ribs opening upward (the trough she lies in); the other climbs past her feet and leans back over her as a crook
// of fused vertebrae, five bone hooks under it, five flasks of living glass on the hooks. Where the two limbs part hangs the
// separator: a sac that turns. One seat, tier 'standard'.
//
// WHAT EACH PART SHOWS: a flask's coral - st.fl (how much bloom is set in it; ripe, the flask sinks on its neck and weeps a light);
// the separator's turning - st.sep; the blood in the two lines - st.col; the frost on the glass, the coral still - st.chill;
// the one grey coral - st.wth; her knees (the pose's `ach`) - st.mob.
//
// She lies head toward the facing (-z), feet toward +z, over the anchor's cell and the foot bar's: the blocks' own place (hive2/deck2.py).
import * as THREE from 'three';
import { c01, setHex, rawCol, mergeX, sweep, sac, ribCage, ribBand, longBone, vertebralArch, rootFlare, boneKnot, pathArc, tendonWrap,
  webbing, conduit, flask, coral } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, in metres (x to her right, y up, z toward her feet)
const SEAT_Y = 0.5, SEAT_Z = 0.845;                // her place (dev_bloom.Bloom.body_at at 1.67 m)
const MID = 0.48, LEN = 1.86;                      // the trough's middle and length
const ARCH = [[0, 0.04, 1.44], [0, 0.55, 1.52], [0, 1.2, 1.5], [0, 1.95, 1.3], [0, 2.46, 0.86], [0, 2.6, 0.3], [0, 2.46, -0.25], [0, 2.16, -0.6]];
const SEP = [0, 1.12, 1.2], SEP_R = 0.15;          // the separator, over her feet
const N = 5, FH = 0.4, FR = 0.13, SAG = 0.08;
// the five flasks: where each one's neck leaves its hook (none in line: they hang where the canopy lets them)
const HANG = [[-0.27, 1.98, 0.98], [0.29, 2.06, 0.66], [-0.3, 2.14, 0.3], [0.27, 2.03, -0.04], [-0.2, 1.94, -0.4]];

const CURVE = new THREE.CatmullRomCurve3(ARCH.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const on = (t, dx = 0, dy = 0, dz = 0) => { const p = CURVE.getPointAt(t); return [p.x + dx, p.y + dy, p.z + dz]; };
// the arch's length fraction over a z of its level part (for the hooks' roots)
const overZ = (z) => { let b = 0.5, d = 9; for (let t = 0.42; t <= 1; t += 0.01) { const e = Math.abs(CURVE.getPointAt(t).z - z); if (e < d) { d = e; b = t; } } return b; };
const HOOKS = HANG.map((h) => { const a = on(overZ(h[2])); return [a, [h[0] * 0.55, a[1] + 0.02, (a[2] + h[2]) / 2], [h[0] * 1.02, (a[1] + h[1]) / 2 + 0.1, h[2]], [h[0], h[1] + 0.02, h[2]]]; });
// the canopy's short ribs, three pairs, no two alike: they carry the web over her
const RIBS = [];
for (const [t, out, drop] of [[0.5, 0.52, 0.3], [0.66, 0.6, 0.24], [0.83, 0.54, 0.34]]) {
  for (const s of [-1, 1]) { const a = on(t), k = s < 0 ? 1 : 0.93; RIBS.push([a, [s * out * 0.5 * k, a[1] + 0.05, a[2] - 0.03], [s * out * k, a[1] - drop * 0.35, a[2] - 0.06], [s * out * 1.12 * k, a[1] - drop, a[2] - 0.04]]); }
}

// ---- shapes with animated channels: made once for the kind (never through parts(), which keeps no channel)
function shapes(g) {
  if (g.bloomWeb) return;
  // (both faces in one draw: it is seen from over it and from her place)
  g.bloomWeb = mergeX([0, 1, 2, 3, 4, 5, 6, 7].map((i) => webbing(RIBS[i >> 1], RIBS[(i >> 1) + 2], { q: 1, nu: 8, nv: 3, sag: 0.07, sagDir: [0, -1, 0], ties: 2, flip: i % 2 === 1, aK: i >> 1 })));
  const glasses = [], corals = [], corF = [];
  for (let i = 0; i < N; i++) {
    const h = HANG[i];
    for (const [q, G, C] of [[0.42, glasses, corals], [0.3, null, corF]]) {
      const f = flask({ q, h: FH, r: FR * (0.94 + 0.05 * ((i * 3) % 4)), claws: 0, tubes: 0, lean: 0, seed: 20 + i });
      for (const k of ['fluid', 'cap', 'claws']) if (f[k]) f[k].dispose();
      f.glass.computeBoundingBox();
      const gy = f.glass.boundingBox, foot = h[1] + 0.025 - (gy.max.y - gy.min.y);
      if (!G) f.glass.dispose();
      else G.push(f.glass.rotateY(i * 1.3).translate(h[0], foot - gy.min.y, h[2]));
      FOOT[i] = h[1] - foot - 0.015;
      // its coral stands on the glass's floor: aT is the order it grows in, aK the flask's number
      // (a thicket, not a stem: several corals from one floor, leaning apart, thin as frost)
      const far = q < 0.4, bush = [], m = far ? 3 : 4;
      for (let k = 0; k < m; k++) {
        const a = k / m * TAU + i, lean = k ? 0.5 : 0, tall = k ? 0.68 + 0.09 * ((k * 2 + i) % 3) : 1;
        const b = coral({ q: 0.3, h: 0.25, depth: far || k === 3 ? 2 : 3, branch: 2, r: 0.0135 * (k ? 0.85 : 1.1), seed: 31 + i * 7 + k * 3 });
        b.rotateX(lean * Math.cos(a)).rotateZ(-lean * Math.sin(a)).scale(1, tall, 1).translate(0.016 * Math.sin(a), 0, 0.016 * Math.cos(a));
        bush.push(b);
      }
      const c = mergeX(bush);
      c.computeBoundingBox();
      const b = c.boundingBox, sy = 0.24 / Math.max(0.05, b.max.y - b.min.y), sx = 0.092 / Math.max(0.03, b.max.x, -b.min.x, b.max.z, -b.min.z);
      c.scale(sx, sy, sx).translate(h[0], foot + 0.015 - b.min.y * sy, h[2]);
      c.attributes.aK.array.fill(i);
      C.push(c);
    }
  }
  // which vertex belongs to which flask, for the sag (the glass's own aK is not it)
  glasses.forEach((x, i) => x.attributes.aK.array.fill(i));
  g.bloomGlass = mergeX(glasses); g.bloomCoral = mergeX(corals); g.bloomCoralFar = mergeX(corF);
  g.bloomSac = sac({ r: [SEP_R, SEP_R * 1.15, SEP_R], q: 0.8, lobes: [[1.5, 0.4, 0.24, 0.5], [1.7, 2.5, 0.2, 0.45], [1.45, 4.5, 0.26, 0.5]], pinch: [[0.82, 0.3]], stalk: 0 });
  g.bloomBead = sac({ r: [0.011, 0.016, 0.011], seg: 8, ring: 6, stalk: 0 });
}
// a device's own copy of a merged shape (whole: freeing a device frees its buffers, which no other may share)
function own(geo) {
  const g = geo.clone();
  g.attributes.position.setUsage(THREE.DynamicDrawUsage); if (g.index) g.index.setUsage(THREE.DynamicDrawUsage);
  return g;
}
const FOOT = new Float32Array(N);                // how far under its hook each flask's floor lies (shapes)
const ELBOW = ['elbowL', 'elbowR'];

const KIND = {
  tier: 'standard',
  at: [0, 1.2, 0.45],
  far: true,
  batch: true,
  seats: [seat(0, SEAT_Y, SEAT_Z)], pose: 'bloom',
  standin: { on: 'endure', off: 'doze', night: 'doze', mix: [['watch', 0.2], ['despair', 0.1]] },
  crown: { at: [0, 2.2, -0.45], n: 1, slack: 1.05 },
  demo: { st: { on: 1, mob: 1, col: 1, fl: [1, 1, 0.5, 0.2, 0], sep: 1, chill: 0, wth: -1 }, st2: { on: 1, mob: 1, col: 0.6, fl: [1, 0.9, 1, 0.7, 0.4], sep: 0.7, chill: 0, wth: 3 }, occ: 1 },
  reads: ['on', 'mob', 'col', 'fl', 'sep', 'chill', 'wth'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.35, 4.1, 0.16, 0.75, 2.5], detail: [0, 1.75, 0.35, 1.9, 0.9, 0.05], cam: [4.4, 1.9, -0.1],
  beacons: [[0, 1.9, 0.3, 1.4, 'bloom']],
  pick: [[-0.7, 0, -0.55, 0.7, 0.95, 1.6], [-0.5, 1.5, -0.6, 0.5, 2.7, 1.6]],
  // where a unit's hands go: the nearest hook over the head end, and the needle's port on the rim. Never a point on her
  service: { cut: ['reach_up', [-0.2, 1.62, -0.46], 'flask'], tonic: ['probe', [0.34, 0.86, -0.52], 'wand'], 
    grow: ['probe', [-0.3, 0.8, -0.55], 'wand'], restart: ['tap', [-0.3, 0.8, -0.55], null] },
  sound: { r: 14 },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], glow = [], qb = far ? q : 0.75;
    // the arch: vertebrae on a dark cord, out of a root that grips the floor, down to a knot
    if (far) bone.push(sweep(ARCH, (t) => 0.13 - 0.07 * t, { radial: 5, segs: 10, knot: 0.4, q: 1 }));
    else {
      bone.push(vertebralArch(ARCH, { q: 0.42, pitch: 0.36, scale: (t) => 1.25 - 0.6 * t, vert: { r: 0.095, h: 0.14, proc: 0.09, trans: 0.09 }, back: [0, 0, 1] }));
      chitin.push(sweep(ARCH, (t) => 0.1 - 0.05 * t, { radial: 6, segs: 12 }));
    }
    bone.push(rootFlare([0, 0, 1.42], [0, 1, 0], 0.13, { q: qb, seed: 5, spread: 2.4, h: 0.32 }), boneKnot(on(0.985), 0.06, { q: qb, seed: 8 }));
    // the trough: ribs opening upward from a keel, the keel fused into the root and standing on two buttresses
    if (!far) bone.push(ribCage({ h: LEN, w: 1.26, d: 0.7, n: 8, open: 2.0, r0: 0.045, r1: 0.016, axis: 'z', flare: 0.3, seed: 4, q: 0.38 }).translate(0, 0.04, MID));
    else {
      bone.push(sweep([[0, 0.2, MID - LEN / 2], [0, 0.17, MID], [0, 0.2, MID + LEN / 2]], 0.06, { radial: 5, segs: 6, q: 1, knot: 0.23 }));
      for (let i = 0; i < 6; i++) for (const s of [-1, 1]) {
        const z = MID + (i - 2.5) * LEN / 6.4, k = 0.72 + 0.28 * Math.sin(Math.PI * (i + 0.5) / 6);
        bone.push(sweep([[0, 0.19, z], [s * 0.38 * k, 0.27, z], [s * 0.6 * k, 0.5, z - 0.05], [s * 0.69 * k, 0.72, z - 0.12]], (t) => 0.045 - 0.028 * t, { radial: 4, segs: 5, q: 1 }));
      }
    }
    bone.push(longBone([0, 0.2, 1.3], [0, 0.42, 1.48], { q: qb, r: 0.055, seed: 3 }), boneKnot([0, 0.2, 1.34], 0.1, { q: qb, seed: 12, sx: 1.2 }));
    // (the keel's free end: a ridged prow that curls up past the headrest)
    bone.push(sweep([[0, 0.19, MID - LEN / 2 + 0.16], [0, 0.17, MID - LEN / 2], [0, 0.27, MID - LEN / 2 - 0.13], [0, 0.46, MID - LEN / 2 - 0.15], [0, 0.6, MID - LEN / 2 - 0.09]], (t) => (0.095 - 0.078 * t) * (1 + 0.14 * Math.cos(t * 7 * TAU)), { radial: far ? 5 : 7, segs: far ? 8 : 14, q: 1, cap: true }));
    for (const [z, s] of [[-0.3, 6], [0.55, 7]]) bone.push(rootFlare([0, 0, z], [0, 1, 0], 0.07, { q: far ? 0.3 : 0.4, seed: s, spread: 2.6, h: 0.22, roots: 4 }));
    chitin.push(sac({ r: [0.33, 0.055, LEN * 0.48], seg: 16, ring: 9, stalk: 0, sq: [0.35, 0.5], q: far ? 0.4 : 0.8 }).translate(0, SEAT_Y - 0.055, MID));
    chitin.push(sac({ r: [0.2, 0.045, 0.13], seg: 12, ring: 8, stalk: 0, sq: [0.4, 0.5], q: far ? 0.4 : 0.8 }).translate(0, SEAT_Y + 0.01, SEAT_Z - 1.06));
    // sinew straps across the pad, between the ribs
    for (let i = 0; !far && i < 7; i++) { const z = MID - 0.72 + i * 0.24; bone.push(sweep([[-0.35, SEAT_Y - 0.07, z], [-0.27, SEAT_Y - 0.008, z], [0.27, SEAT_Y - 0.008, z + 0.02], [0.35, SEAT_Y - 0.07, z + 0.02]], 0.011, { radial: 4, segs: 5, q: 1 })); }
    // the canopy's ribs, a knot where each pair leaves the arch
    RIBS.forEach((r, i) => bone.push(ribBand(r, 0.03, { q: far ? q : 0.65, segs: 10, tip: 0.35, keelSide: i % 2 ? 1 : -1, up: [0, 1, 0], aK: i })));
    if (!far) for (const t of [0.5, 0.66, 0.83]) bone.push(boneKnot(on(t, 0, -0.02), 0.075, { q: 0.35, seed: 20 + t * 10, sx: 1.25 }));
    // five hooks, tendon-bound to the arch; each holds a neck of glass in a ring of bone
    HOOKS.forEach((h, i) => {
      bone.push(sweep(h, (t) => 0.026 - 0.01 * t, { radial: 5, segs: 8, q: far ? 0.5 : 0.8, knot: 0.14 }));
      const p = HANG[i];
      for (let c = 0; c < 3; c++) {
        const a = c / 3 * TAU + i * 0.9, at = (rad, y) => [p[0] + Math.cos(a) * rad, p[1] + y, p[2] + Math.sin(a) * rad];
        bone.push(sweep([at(0.004, 0.05), at(0.062, 0.03), at(0.075, -0.07), at(0.05, -0.135)], (t) => 0.017 - 0.013 * t, { radial: 4, segs: far ? 3 : 6, q: 1, cap: true }));
      }
      glow.push(sweep(pathArc([p[0], p[1] + 0.012, p[2]], 0.04, 0, TAU, 10), 0.0028, { closed: true, radial: 3, segs: far ? 6 : 12, q: 1 }));
      if (!far) chitin.push(tendonWrap(h, 0.02, 0.2, 0.027, { q: 0.2, turns: 1.3, a0: i }));
    });
    // the separator's yoke, and the feeder from it up the arch to the flasks
    const top = [SEP[0], SEP[1] + SEP_R * 1.15 + 0.04, SEP[2]];
    bone.push(longBone(on(0.36), top, { q: qb, r: 0.026, seed: 2 }), boneKnot(top, 0.045, { q: qb, seed: 9 }));
    const hose = conduit([on(0.2, 0.05, 0, -0.06), on(0.34, 0.13, 0, -0.08), on(0.48, 0.12, 0, -0.04), on(0.64, 0.1, -0.05), on(0.8, 0.07, -0.05)], 0.028, { q: 0.3, collarEvery: far ? 9 : 1.1, flare: [1, 0.6], seed: 3 });
    chitin.push(hose.sheath); bone.push(hose.collars);
    // the feed's lit seam, along the cord's belly from the root to the last hook
    glow.push(sweep([0.12, 0.3, 0.45, 0.6, 0.75, 0.93].map((t) => { const p = CURVE.getPointAt(t), g = CURVE.getTangentAt(t); return [0, p.y - Math.abs(g.z) * 0.085, p.z - Math.abs(g.y) * 0.085]; }), 0.007, { radial: 3, segs: far ? 10 : 24, q: 1 }));
    return { base: { bone, chitin, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.2, 0.15), uAlpha: 0.6, uVeinC: rawCol(0.4, 0.16, 0.1), uVein: 0.7, uInnerC: dev.u.uGlowC, uInner: 0.001, uSeed: dev.seed % 13, uPh: 0.001, uAmp: 0.001, uK: 1.5 });
    D._mesh(S.g.bloomWeb, S.m.mv('membF', 'BREATHE'), v.webDv, near).renderOrder = 8;
    // the coral of all five in one draw: its own aT is moved by how far each flask has grown (see grown)
    v.cg = own(S.g.bloomCoral); v.cf = own(S.g.bloomCoralFar); v.gg = own(S.g.bloomGlass);
    v.own.push(v.cg, v.cf, v.gg);
    v.src = [S.g.bloomCoral, S.g.bloomCoralFar, S.g.bloomGlass];
    v.coralC = new THREE.Color(); v.coralHex = '';
    v.coralDv = { uLL: dev.u.uLL, uColor: v.coralC, uI: 0.01 };
    const cm = D._mesh(v.cg, S.m.cryst, v.coralDv, v.grp);
    D._farGeo(v, cm, v.cf);
    v.glassC = new THREE.Color(); v.glassHex = '';
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.13, 0.08), uAlpha: 0.2, uMistC: rawCol(0.6, 0.85, 0.6), uMist: 0.01, uEtch: 0.35 };
    const gm = D._mesh(v.gg, S.m.glassF, v.glassDv, near);
    gm.renderOrder = 9;
    // the separator on its yoke
    v.rotor = new THREE.Group(); v.rotor.position.set(SEP[0], SEP[1], SEP[2]); near.add(v.rotor);
    v.sacDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.3, 0.05, 0.05), uAlpha: 0.8, uVeinC: rawCol(0.6, 0.06, 0.05), uVein: 0.9, uInnerC: rawCol(0.9, 0.2, 0.12), uInner: 0.001, uSeed: dev.seed % 7 });
    D._mesh(S.g.bloomSac, S.m.membF, v.sacDv, v.rotor).renderOrder = 8;
    // the two lines: world space, laid each frame from her inner elbows
    const b = FLUIDS.blood;
    v.lineDv = { uLL: dev.u.uLL, uC0: rawCol(...b[0]), uC1: rawCol(0.62, 0.03, 0.05), uC2: rawCol(...b[2]), uLevel: 1, uSep: 0, uFlow: 0.01, uBub: 0.4, uI: 0, uMode: 1, uSeed: dev.seed % 5, uAlpha: 0.92 };
    v.lines = D._flex(2, 12, 5, S.m.fluid, v.lineDv, v.att);
    v.crook = new THREE.Vector3(0, -0.5, -2.1); v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.port = [new THREE.Vector3(0.09, SEP[1] - 0.08, SEP[2] - 0.05), new THREE.Vector3(-0.09, SEP[1] - 0.08, SEP[2] - 0.05)];
    // the light a ripe flask weeps
    v.beadDv = { uColor: dev.u.uGlowC, uI: 0.001 };
    v.bead = D._mesh(S.g.bloomBead, S.m.glow, v.beadDv, near); v.bead.visible = false;
    v.s = { mob: 0.01, col: 0.01, sep: 0.01, chill: 0.01, turn: 0.01, breath: 0.01, weep: 0.01 + (dev.seed % 60) / 10.1, ripe: 0.01 };
    v.fl = new Float32Array(N).fill(-1); v.sag = new Float32Array(N); v.wth = new Float32Array(N); v.which = 0; v.ripe = 0;
    v.dirty = true; v.wait = 0.01; v.stale = false; v.last = true;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, run = st.on ? dev.pwK : 0;
    KIND.eases(dev, st, s, f);
    const cfg = dev.cfg;
    if (cfg && cfg.coral !== v.coralHex) { v.coralHex = cfg.coral; setHex(v.coralC, cfg.coral, '#f0ece0'); }
    if (cfg && cfg.flask !== v.glassHex) { v.glassHex = cfg.flask; setHex(v.glassC, cfg.flask, '#9fe0a0'); v.glassDv.uTint.copy(v.glassC).multiplyScalar(0.3); v.glassDv.uMistC.copy(v.glassC); }
    KIND.flasks(v, st, f);
    v.coralDv.uI += glowStep(1.35 * dev.glowK * (1 - 0.8 * s.chill) * (0.4 + 0.6 * run) - v.coralDv.uI);
    const mist = 0.04 + 0.76 * s.chill;
    v.glassDv.uMist += glowStep(mist - v.glassDv.uMist);
    // 2. the web breathes, slow; the separator turns and throbs
    pulseStep(dev, 0.16, f);
    s.breath += (0.004 + 0.012 * run - s.breath) * (1 - Math.exp(-dt * 1.5));
    v.webDv.uPh = dev.ph; v.webDv.uAmp = s.breath;
    v.webDv.uInner += glowStep(0.3 * dev.glowK * (st.on ? 1 : 0.3) - v.webDv.uInner);
    KIND.spins(v, f);
    v.sacDv.uInner += glowStep(0.5 * s.sep * dev.glowK - v.sacDv.uInner);
    if (!f.full) return;
    KIND.weeps(dev, v, f);
    KIND.tubes(D, dev, v, f);
  },

  // (frame's parts, apart: small enough for the engine to fold the numbers in, so a frame leaves no garbage)
  flasks(v, st, f) {
    const dt = f.dt;
    // 1. the flasks: each eased toward what the server says; the shapes rewritten only while something moves
    const fl = st.fl;
    let ripe = 0;
    for (let i = 0; i < N; i++) {
      const want = fl && fl.length > i ? c01(fl[i]) : 0, k = v.fl[i] < 0 ? 1 : 1 - Math.exp(-dt * 0.7), d = want - v.fl[i];
      if (d > 0.002 || d < -0.002) { v.fl[i] += d * k; v.dirty = true; }
      const sg = want >= 0.95 ? SAG : 0, e = sg - v.sag[i];
      if (e > 0.0005 || e < -0.0005) { v.sag[i] += e * (1 - Math.exp(-dt * 0.9)); v.dirty = true; }
      const wd = (st.wth === i ? 1 : 0) - v.wth[i];
      if (wd > 0.004 || wd < -0.004) { v.wth[i] += wd * (1 - Math.exp(-dt * 0.8)); v.dirty = true; }
      if (want >= 0.95) ripe++;
    }
    v.wait -= dt;
    if (v.dirty && v.wait <= 0) { v.dirty = false; v.wait = 0.12; v.stale = true; KIND.grown(v, f.full ? 0 : 1); if (f.full) KIND.sunk(v); v.last = f.full; }
    else if (v.stale && v.last !== f.full) { v.stale = false; v.last = f.full; KIND.grown(v, f.full ? 0 : 1); if (f.full) KIND.sunk(v); }
    v.ripe = ripe;
  },
  eases(dev, st, s, f) {
    const dt = f.dt, run = st.on ? dev.pwK : 0;
    s.mob += (c01(st.mob) - s.mob) * (1 - Math.exp(-dt * 0.6));
    s.col += (c01(st.col) * run - s.col) * (1 - Math.exp(-dt * 1.2));
    s.sep += (c01(st.sep) * run - s.sep) * (1 - Math.exp(-dt * 0.9));
    s.chill += (c01(st.chill) - s.chill) * (1 - Math.exp(-dt * 0.8));
  },
  spins(v, f) {
    const s = v.s, dt = f.dt;
    s.turn += 4 * s.sep * dt;
    if (s.turn > TAU) s.turn -= TAU;
    v.rotor.rotation.y = s.turn;
    const th = 1 + 0.04 * s.sep * Math.sin(f.t * TAU);
    v.rotor.scale.set(th, 1 / th, th);
  },
  weeps(dev, v, f) {
    const s = v.s, dt = f.dt;
    // 3. a ripe flask lets a light bead fall, one every six seconds, each ripe one in its turn
    s.weep += dt;
    if (s.weep > 6) { s.weep -= 6; v.which = (v.which + 1) % N; }
    let w = v.which, g = 0;
    while (g < N && !(v.sag[w] > 0.04)) { w = (w + 1) % N; g++; }
    const lit = v.ripe > 0 && g < N && s.weep < 1.5;
    v.beadDv.uI += glowStep((lit && s.weep < 1.1 ? 0.9 * dev.glowK : 0) - v.beadDv.uI);
    v.bead.visible = lit;
    if (lit) { const u = s.weep < 0.7 ? 0 : s.weep - 0.7; v.bead.position.set(HANG[w][0], HANG[w][1] - FOOT[w] - 0.03 - v.sag[w] - 0.6 * u * u, HANG[w][2]); v.bead.scale.setScalar(s.weep < 0.7 ? 0.35 + s.weep * 0.93 : 1); }
  },
  tubes(D, dev, v, f) {
    const s = v.s;
    // 4. the lines: from her inner elbows down past her feet to the separator; empty bed: they hang from it
    const m = D._model(f.occ[0]), T = v.lines;
    v.lineDv.uFlow = 0.01 + 0.35 * s.col; v.lineDv.uBub = 0.2 + 0.6 * s.col;
    for (let k = 0; k < 2; k++) {
      const p = D._toWorld(dev, v.b.copy(v.port[k]));
      if (m && s.mob > 0.02) { m.j[ELBOW[k]].localToWorld(v.a.copy(v.crook)); T.set(k, v.a, p, 0.1, 0.007); } else T.hide(k);
    }
    T.commit();
  },

  // each flask's coral up to its own growth (aT is the order a coral grows in: the triangles past fl are left out of the
  // draw), its size with it; withered it droops: the higher the branch, the farther down and out
  grown(v, far) {
    const g = far ? v.cf : v.cg, src = v.src[far], T = src.attributes.aT.array, K = src.attributes.aK.array, P = g.attributes.position.array, P0 = src.attributes.position.array;
    const I = g.index.array, I0 = src.index.array;
    let n = 0;
    for (let i = 0; i < I0.length; i += 3) {
      const a = I0[i], fl = v.fl[K[a] | 0] + 0.02;
      if (fl < 0.05 || T[a] > fl || T[I0[i + 1]] > fl || T[I0[i + 2]] > fl) continue;
      I[n] = a; I[n + 1] = I0[i + 1]; I[n + 2] = I0[i + 2]; n += 3;
    }
    g.setDrawRange(0, n);
    for (let i = 0; i < K.length; i++) {
      const k = K[i] | 0, H = HANG[k], y0 = H[1] - FOOT[k], h = P0[i * 3 + 1] - y0, w = v.wth[k] * 0.45, sc = 0.7 + 0.3 * v.fl[k];
      P[i * 3] = H[0] + (P0[i * 3] - H[0]) * sc * (1 + 0.2 * w);
      P[i * 3 + 1] = y0 + h * sc * (1 - w) - v.sag[k];
      P[i * 3 + 2] = H[2] + (P0[i * 3 + 2] - H[2]) * sc * (1 + 0.2 * w);
    }
    g.index.needsUpdate = true; g.attributes.position.needsUpdate = true;
  },
  // the ripe ones sunk on their necks (the neck stays in its ring: only what hangs under it moves, the glass drawing out)
  sunk(v) {
    const src = v.src[2], P = v.gg.attributes.position.array, P0 = src.attributes.position.array, K = src.attributes.aK.array;
    for (let i = 0; i < K.length; i++) { const k = K[i] | 0, d = c01((HANG[k][1] - P0[i * 3 + 1]) / 0.1); P[i * 3 + 1] = P0[i * 3 + 1] - v.sag[k] * d; }
    v.gg.attributes.position.needsUpdate = true;
  },

  hx(D, dev, v, s, out) { out.ach = v.s.mob; },
};
export default KIND;

// ---- its voice: the separator's hum, rising as it turns, and now and then a creak of glass from the flasks
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o2.type = 'triangle'; o.frequency.value = 200; o2.frequency.value = 100; lp.type = 'lowpass'; lp.frequency.value = 420;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, lp, gain], o, o2, next: 0 };
  }
  const sep = v ? v.s.sep : 0, n = dev.snd, t = c.currentTime;
  n.gain.gain.setTargetAtTime(0.035 * k * sep, t, 0.3);
  n.o.frequency.setTargetAtTime(200 + 120 * sep, t, 0.4); n.o2.frequency.setTargetAtTime(100 + 60 * sep, t, 0.4);
  if (v && f.t > n.next) { n.next = f.t + 5 + (dev.seed % 40) / 10; const e = au.vol.effects; if (e > 0.01 && sep > 0.1) au._burst(2600 + (dev.seed % 7) * 90, 0.09, 0.02 * k / e, 14); }
}

// kind_mirrorhands.js - Mirror Hands (docs/hollow-kinds/mirrorhands.md): a machine that listens to hands. One spine comes out of
// the floor under her stool, runs along the floor beneath her feet and rises before her into the yoke of a reel; two pairs of
// horns stand out of it and carry two long glass sleeves slung in tendon; from the sleeves' far ends the threads run onto the
// reel. A tail curls out of the root behind her to a cradle and a crank: there a finished spool comes out, and there a Wright
// takes it. One seat, tier 'standard'.
//
// WHAT EACH PART SHOWS: the sleeves lie round her real forearms and follow them; the filaments light with the speed of her hands
// (only the thread that moves is lit) and break up when she works false (hold.fd); the reel turns while she is copied and
// thickens with st.rec; st.scr greys it and its last turns hang loose; st.rest (or no power, or her hands spent) draws the
// sleeves back and slackens every tendon; the cradle holds the finished spool (hold.sp).
import * as THREE from 'three';
import { c01, setHex, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone, spineColumn, carapace,
  conduit, collarAt, seatGeo, filaments, knuckles, rawCol } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { HOME } from './pose_mirrorhands.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const SEAT_Y = 0.48, SEAT_Z = 0.1;
const SPINE = [[0.02, 0.36, 0.2], [0.03, 0.14, 0.14], [0.02, 0.075, -0.12], [-0.03, 0.08, -0.46], [-0.02, 0.17, -0.8], [0.03, 0.46, -1.04], [0.02, 0.78, -1.2]];
const REEL = [0, 0.99, -1.2], REEL_W = 0.2, REEL_R = 0.17;                       // the drum's middle, its half width, its flanges
const HX = HOME.x, HY = SEAT_Y + HOME.y, HZ = SEAT_Z + HOME.z;                    // her hands at home (pose_mirrorhands.js), the device's frame
const NECK = 0.5;                                                                 // from her grip to the sleeve's far neck
const CUP = [-0.98, 0.93, 0.42];                                                  // the cradle at the tail's end: on the Wright's side
const TAIL = [[-0.03, 0.12, 0.2], [-0.34, 0.09, 0.4], [-0.74, 0.12, 0.5], [-1.02, 0.42, 0.5], [-1.0, 0.72, 0.43], [CUP[0], CUP[1] - 0.09, CUP[2]]];
const CRANK = [CUP[0], CUP[1] + 0.07, CUP[2] + 0.12];

// the horns: four ribs out of the spine, up outside the sleeves, bending in over them; no two alike. Tips carry the tendons
const horn = (s, x0, y0, z, w, top, lean) => [[s * 0.03, y0, z + 0.02], [s * w * 0.66, y0 + 0.02, z + 0.03], [s * w, y0 + 0.34, z + lean * 0.3], [s * (w - 0.02), 0.94, z + lean * 0.7], [s * x0, top, z + lean]];
const HORNS = [horn(-1, 0.36, 0.1, -0.56, 0.58, 1.26, -0.06), horn(1, 0.38, 0.1, -0.58, 0.56, 1.2, -0.04), horn(-1, 0.3, 0.24, -0.92, 0.5, 1.3, -0.1), horn(1, 0.32, 0.24, -0.9, 0.51, 1.36, -0.12)];

const move = (g, p) => g.translate(p[0], p[1], p[2]);
// a wheel about x: a knuckled rim, seven swellings and none alike, on five crooked spokes, one of them broken short
function claws(r, q, seed) {
  const at = (a, k) => [0, Math.cos(a) * r * k, Math.sin(a) * r * k];
  const list = [sweep(pathArc([0, 0, 0], r, 0, TAU, 21, 'x'), (t) => 0.013 + 0.012 * Math.pow(Math.abs(Math.sin(t * Math.PI * 7)), 3) * (1 + 0.4 * Math.sin(t * 17 + seed)), { closed: true, radial: 5, nseg: 28 })];
  for (let i = 0; i < 5; i++) {
    const a = (i + 0.2 * Math.sin(i * 2.6)) / 5 * TAU, end = i === 3 ? 0.62 : 1;
    list.push(sweep([at(a, 0.12), at(a + 0.32, 0.55 * end), at(a + 0.14, 0.98 * end)], (u) => 0.017 - 0.009 * u, { radial: 4, nseg: 4, cap: end < 1 }));
  }
  return list;
}

// ---- shapes that move, or whose shaders need their channels: made once for the kind, kept in D.S.g
// A sleeve in its own frame: her grip at the origin, -z along her forearm to its far neck, its mouth behind her wrist.
// a turn about x and a scale (sx along it, ry and rz across), written into an instance's sixteen numbers: no call, no new number
const P = { x: 0, y: 0, z: 0, a: 0, sx: 1, ry: 1, rz: 1 };
function spinAt(arr, i) {
  const o = i * 16, c = Math.cos(P.a), s = Math.sin(P.a);
  arr[o] = P.sx; arr[o + 1] = 0; arr[o + 2] = 0; arr[o + 3] = 0;
  arr[o + 4] = 0; arr[o + 5] = c * P.ry; arr[o + 6] = s * P.ry; arr[o + 7] = 0;
  arr[o + 8] = 0; arr[o + 9] = -s * P.rz; arr[o + 10] = c * P.rz; arr[o + 11] = 0;
  arr[o + 12] = P.x; arr[o + 13] = P.y; arr[o + 14] = P.z; arr[o + 15] = 1;
}
function shapes(g) {
  if (g.mhGlass) return;
  const turn = (x) => x.rotateX(-Math.PI / 2).translate(0, 0, 0.19);
  const wall = [[0.142, 0], [0.128, 0.03], [0.122, 0.12], [0.124, 0.24], [0.112, 0.38], [0.086, 0.5], [0.052, 0.6], [0.036, 0.69]];
  g.mhGlass = turn(latheX(wall, { seg: 22, q: 1 }));
  g.mhGlassFar = mergeX([0, 2 * HX].map((x) => turn(latheX(wall, { seg: 9, q: 0.5 })).translate(x, 0, 0)));      // (far, both sleeves are one draw, laid from the left one)
  // the bone on it: the mouth's ring with claws laid back along the glass, a waist ring, the socket the thread leaves by
  const bone = [sweep(pathArc([0, 0, 0.19], 0.143, 0, TAU, 20, 'z'), 0.0125, { closed: true, radial: 6, segs: 26 })];
  for (let i = 0; i < 7; i++) {
    const a = (i + 0.2) / 7 * TAU, L = 0.2 + 0.14 * Math.abs(Math.sin(i * 1.9 + 0.6)), c = Math.cos(a), s = Math.sin(a);
    bone.push(ribBand([[c * 0.147, s * 0.147, 0.185], [c * 0.134, s * 0.134, 0.08], [c * 0.13, s * 0.13, 0.19 - L]], 0.017, { q: 0.6, up: [c, s, 0], tip: 0.2, segs: 24, maxSegs: 5, radial: 5 }));
  }
  bone.push(sweep(pathArc([0, 0, -0.2], 0.115, 0, TAU, 16, 'z'), (t) => 0.009 + 0.004 * Math.sin(t * TAU * 3), { closed: true, radial: 5, segs: 24 }));
  const neck = [[0, 0, -0.42], [0, 0, -0.5], [0, 0, -0.56]];
  bone.push(collarAt(neck, 0.5, 0.036, { q: 0.7, seed: 4 }), turn(latheX([[0.05, 0.62], [0.058, 0.655], [0.045, 0.7], [0.03, 0.735], [0.014, 0.75]], { seg: 10, q: 1 })));
  for (let i = 0; i < 4; i++) {
    const a = (i + 0.5) / 4 * TAU, c = Math.cos(a), s = Math.sin(a);
    bone.push(ribBand([[c * 0.05, s * 0.05, -0.47], [c * 0.084, s * 0.084, -0.33], [c * 0.118, s * 0.118, -0.2]], 0.011, { q: 0.6, up: [c, s, 0], tip: 0.5, segs: 18, maxSegs: 5, radial: 4 }));
  }
  g.mhCuff = mergeX(bone);
  // 24 filaments: rooted in the mouth's ring, standing off her sleeve along her forearm and hand, drawn together into the neck
  const threads = (n, q) => {
    const paths = [];
    for (let i = 0; i < n; i++) {
      const a = (i + 0.3 * Math.sin(i * 2.7)) / n * TAU, c = Math.cos(a), s = Math.sin(a), k = 1 + 0.06 * Math.sin(i * 4.1), b = a + 0.5, tw = 0.7 + 0.2 * Math.sin(i * 1.3);
      paths.push([[c * 0.124, s * 0.124, 0.16], [c * 0.109 * k, s * 0.109 * k, 0.03], [c * 0.102 * k, s * 0.102 * k, -0.1], [Math.cos(b) * 0.07 * tw, Math.sin(b) * 0.07 * tw, -0.27], [Math.cos(b + 0.4) * 0.018, Math.sin(b + 0.4) * 0.018, -0.5]]);
    }
    return filaments(paths, { q, w: q < 0.5 ? 0.007 : 0.0026 });
  };
  g.mhThread = threads(24, 0.62);
  g.mhThreadFar = threads(9, 0.3);
  g.mhWheel = mergeX(claws(REEL_R, 0.75, 1));
  // a winding: a soft barrel with a wandering cross-lay, about x, of unit radius and unit half width
  const lay = [];
  for (let i = 0; i <= 9; i++) { const u = i / 9 * 2 - 1; lay.push([(1 - 0.16 * u * u * u * u) * (1 + 0.035 * Math.sin(i * 2.4)), u]); }
  g.mhWind = latheX([[0, -1], ...lay, [0, 1]], { seg: 14, q: 1 }).rotateZ(Math.PI / 2);
}

const ELBOW = ['elbowL', 'elbowR'], SIDE = [-1, 1];
const TIP = HORNS.map((p) => new THREE.Vector3(p[4][0], p[4][1], p[4][2]));
const FWD = new THREE.Vector3(0, 0, -1), ONE = new THREE.Vector3(1, 1, 1);

const KIND = {
  tier: 'standard', at: [0, 0.9, -0.4], far: true, batch: true,
  seats: [seat(0, SEAT_Y, SEAT_Z)], pose: 'mirrorhands',
  standin: { on: 'work', off: 'watch', night: 'work', mix: [['sag', 0.2], ['watch', 0.15]] },
  demo: { st: { sk: 0, rec: 0.62, scr: 0, rest: 0 }, st2: { sk: 3, rec: 0.3, scr: 1, rest: 1 }, occ: 1 },
  reads: ['sk', 'rec', 'scr', 'rest'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.0, 3.5, 0.2, 0.75, 2.5], detail: [0, 0.98, -0.62, 1.5, 0.95, 0.35], cam: [4.2, 1.7, -0.15],
  beacons: [[0, 1.0, -0.6, 0.8, 'glow']],
  pick: [[-0.65, 0, -1.45, 0.65, 1.4, -0.4], [-0.35, 0, -0.4, 0.35, 0.5, 0.4], [-1.15, 0, 0.2, -0.75, 1.15, 0.65]],
  // where a unit's hands go: all on the tail's cradle, on the side it stands (never past her)
  service: { install: ['crank', [CRANK[0] - 0.02, CRANK[1] + 0.03, CRANK[2] + 0.05], 'hand_spool'], collect: ['lift', [CUP[0], CUP[1] + 0.06, CUP[2]]],
    repair: ['thread', [CUP[0], 0.8, CUP[2] + 0.06]], _: ['probe', [CUP[0], 0.86, CUP[2] + 0.06], 'wand'] },
  sound: { r: 10, fn: 'mirrorhands' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], g = far ? q : 0.7;
    // the spine: her stool's root, the keel under her feet, the neck of the yoke
    if (far) bone.push(sweep(SPINE, 0.075, { radial: 5, segs: 7, knot: 0.3, q: 1 }));
    else {
      const sp = spineColumn(SPINE, { q: 0.6, pitch: 0.21, scale: (t) => 1.05 - 0.3 * t, seed: 5, vert: { r: 0.08, h: 0.12, proc: 0.075, trans: 0.06 }, back: [0, 1, 0] });
      bone.push(sp.bone); if (sp.discs) chitin.push(sp.discs); if (sp.ligament) chitin.push(sp.ligament);
    }
    // the dark mass: a mantle of plates round the root (it swallows the anchor's block) and another up the yoke's neck
    chitin.push(carapace([[0, 0.0, 0.1], [0, 0.2, 0.11], [0, 0.42, 0.1]], (t) => 0.23 - 0.07 * t, { n: far ? 3 : 4, q: far ? 0.3 : 0.5, keel: 0.2 }));
    chitin.push(carapace([[0.02, 0.02, -1.0], [0.05, 0.34, -1.08], [0.02, 0.68, -1.19], [0, 0.86, -1.21]], (t) => 0.21 - 0.12 * t, { n: far ? 4 : 7, q: far ? 0.3 : 0.5, keel: 0.3 }));
    bone.push(rootFlare([0, 0, 0.1], [0, 1, 0], 0.2, { q: g, seed: 5, spread: 1.45, h: 0.2, roots: 5 }));
    chitin.push(rootFlare([0.03, 0, -1.02], [0, 1, 0], 0.18, { q: g, seed: 11, spread: 1.35, h: 0.26, roots: 5 }));
    // the seat (the library's), its pad in hide, not in flesh
    const chair = seatGeo('stool', { q: far ? 0.3 : 0.55 });
    bone.push(move(chair.frame, [0, 0, SEAT_Z])); chitin.push(move(chair.pad, [0, 0, SEAT_Z]));
    // a rail under her feet, grown across the keel
    bone.push(ribBand([[-0.3, 0.16, -0.33], [0, 0.185, -0.36], [0.31, 0.15, -0.34]], 0.036, { q: g, head: 1, tip: 0.8, up: [0, 0, 1] }), boneKnot([-0.02, 0.13, -0.36], 0.062, { q: g, seed: 3 }));
    // the horns, bound where they leave the spine; webs between the two of each side; one is splinted
    HORNS.forEach((p, i) => {
      bone.push(ribBand(p, 0.044, { q: far ? q : 0.8, segs: 14, tip: 0.3, up: [0, 0, 1], keelSide: i % 2 ? 1 : -1 }));
      if (!far) chitin.push(tendonWrap(p, 0.03, 0.13, 0.042, { q: 0.55, turns: 2, a0: i }));
    });
    if (!far) chitin.push(tendonWrap(HORNS[1], 0.55, 0.68, 0.036, { q: 0.55, turns: 3, a0: 2 }));
    bone.push(boneKnot([-0.02, 0.12, -0.56], 0.085, { q: g, seed: 9 }), boneKnot([0.0, 0.25, -0.9], 0.09, { q: g, seed: 12 }));
    for (const s of [0, 1]) chitin.push(webbing(HORNS[s].slice(0, 4), HORNS[s + 2].slice(0, 4), { q: far ? 0.4 : 1, nu: 10, nv: 4, sag: 0.05, sagDir: [s ? -1 : 1, 0, 0], ties: 3, flip: s === 1 }));
    // the yoke: two arms from the neck to the reel's bearings, and the axle
    const nk = [0.02, 0.8, -1.2];
    for (const s of [-1, 1]) {
      const b = [s * (REEL_W + 0.09), REEL[1], REEL[2]];
      bone.push(longBone(nk, b, { q: g, r: 0.03, seed: 6 + s, bow: 0.05 }), boneKnot(b, 0.045, { q: g, seed: 15 + s }));
    }
    bone.push(boneKnot(nk, 0.075, { q: g, seed: 21 }));
    chitin.push(sweep([[-REEL_W - 0.09, REEL[1], REEL[2]], [REEL_W + 0.09, REEL[1], REEL[2]]], 0.024, { radial: 6, segs: 4, nseg: 2 }));
    // the tail: the thread's duct out of the root to the cradle, three claws that hold a spool, the crank's post
    const duct = conduit(TAIL, (t) => 0.056 - 0.018 * t, { q: far ? 0.3 : 0.6, collarEvery: far ? 9 : 0.3, flare: [1.5, 1.2], seed: 8 });
    chitin.push(duct.sheath); if (duct.collars) bone.push(duct.collars);
    bone.push(boneKnot([CUP[0], CUP[1] - 0.1, CUP[2]], 0.066, { q: g, seed: 31 }));
    for (let i = 0; i < 3; i++) {
      const a = i / 3 * TAU + 0.5, c = Math.cos(a), s = Math.sin(a);
      bone.push(ribBand([[CUP[0] + c * 0.03, CUP[1] - 0.1, CUP[2] + s * 0.03], [CUP[0] + c * 0.1, CUP[1] - 0.05, CUP[2] + s * 0.08], [CUP[0] + c * 0.095, CUP[1] + 0.05 + 0.02 * i, CUP[2] + s * 0.075]], 0.02, { q: far ? q : 0.6, up: [c, 0, s], tip: 0.35, segs: 24, maxSegs: 6 }));
    }
    bone.push(longBone([CUP[0], CUP[1] - 0.1, CUP[2] + 0.03], [CRANK[0], CRANK[1], CRANK[2] - 0.02], { q: g, r: 0.02, seed: 40 }));
    bone.push(rootFlare([-0.72, 0, 0.5], [0, 1, 0], 0.07, { q: g, seed: 17, spread: 2, h: 0.12, roots: 4 }));
    // one thickened edge: knuckles along the yoke's neck, not a row of pegs
    if (!far) bone.push(knuckles([[0.1, 0.3, -1.22], [0.12, 0.52, -1.3], [0.08, 0.74, -1.31]], { r: 0.026, jitter: 0.5, fuse: 0.3, seed: 6, out: [0.2, 0.2, -1], seg: 6 }));
    if (far) {                                              // (far, the reel and the sleeves' bone stand still in the body)
      for (const s of [-1, 1]) bone.push(sweep(pathArc([s * REEL_W, REEL[1], REEL[2]], REEL_R, 0, TAU, 12, 'x'), 0.022, { q: 1, closed: true, radial: 4, nseg: 12 }),
        sweep(pathArc([s * HX, HY, HZ + 0.19], 0.143, 0, TAU, 12, 'z'), 0.014, { q: 1, closed: true, radial: 4, nseg: 12 }));
      chitin.push(sweep([[-REEL_W, REEL[1], REEL[2]], [REEL_W, REEL[1], REEL[2]]], 0.11, { radial: 8, nseg: 1 }));
    }
    return { base: { bone, chitin } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the two sleeves: a glass each (their matrices are written each frame), the bone on both and the filaments in both one draw each
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.06, 0.085, 0.1), uAlpha: 0.13 };
    v.glass = [0, 1].map((i) => { const m = D._mesh(S.g.mhGlass, S.m.glassF, v.glassDv, i ? near : v.grp); m.renderOrder = 9; m.matrixAutoUpdate = false; m.frustumCulled = false; if (!i) D._farGeo(v, m, S.g.mhGlassFar); return m; });
    v.cuff = D._inst(S.g.mhCuff, S.m.bone, dev.u, 2, near);
    v.col = new THREE.Color(); setHex(v.col, '#c0f0ff'); v.hex = '';
    v.thrDv = { uColor: v.col, uI: 0 };
    v.thr = D._inst(S.g.mhThread, S.m.filament, v.thrDv, 2, v.grp, true);
    v.thr.renderOrder = 8; v.lit = [0.01, 0.01]; v.thr.instanceColor.array.fill(0.01);
    D._farGeo(v, v.thr, S.g.mhThreadFar);
    // the reel: two claw wheels and the crank's, one draw; what is wound on it and the spool in the cradle, another
    v.wheel = D._inst(S.g.mhWheel, S.m.bone, dev.u, 3, near);
    v.wind = D._inst(S.g.mhWind, S.m.cart, dev.u, 2, near);
    // what is strung (world space, near only): 0, 1 the threads to the reel; 2-5 the sleeves' tendons to the horns; 6, 7 loose turns
    v.cord = D._flex(8, 9, 5, S.m.sinew, dev.u, v.att);
    v.taut = new THREE.Vector3(0, 1, 0); v.hang = new THREE.Vector3(0, 0.01, 0);
    v.p = [new THREE.Vector3(-HX, HY, HZ), new THREE.Vector3(HX, HY, HZ)];        // each sleeve's place and way, eased, device frame
    v.d = [new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, 0, -1)];
    v.h0 = [new THREE.Vector3(), new THREE.Vector3()]; v.h1 = new THREE.Vector3(); v.wp = new THREE.Vector3(); v.wd = new THREE.Vector3();
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.up = new THREE.Vector3(); v.q = new THREE.Quaternion(); v.M = new THREE.Matrix4();
    v.grip = new THREE.Vector3(0, -4.9, -0.3);
    v.s = { act: 0.01, hold: 0.01, rec: 0.01, scr: 0.01, turn: 0.01, crank: 0.01, mv0: 0.01, mv1: 0.01, spin: 0.01, cup: 0.01, clk: 0.01 };
    v.busy = false; v.seen = false; v.note = 0; v.heard = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, e = f.occ[0], h = e && e.last ? e.last.hold : null, pw = dev.pwK;
    const some = !!(dev.occ && dev.occ[0]) || !!e;
    if (dev.cfg.sleeve !== v.hex) { v.hex = dev.cfg.sleeve; setHex(v.col, v.hex, '#c0f0ff'); }
    // 1. is she being copied? (her own record says so when she is here: her hands may be spent, or she out cold)
    v.busy = some && !st.rest && !st.fault && pw > 0.12 && !(h && h.wk === 0);
    const act = v.busy ? 1 : 0, fd = h && Number.isFinite(h.fd) ? h.fd : 1;
    s.act += (act - s.act) * (1 - Math.exp(-dt * 2.5));
    s.hold += (act - s.hold) * (1 - Math.exp(-dt * 3.5));
    s.rec += (c01(st.rec) - s.rec) * (1 - Math.exp(-dt * 1.5));
    s.scr += (c01(st.scr) - s.scr) * (1 - Math.exp(-dt * 1.2));
    s.spin += (s.act * pw * (0.35 + 0.65 * fd) - s.spin) * (1 - Math.exp(-dt * 1.4));
    s.turn = (s.turn + s.spin * 1.5 * dt) % TAU;
    s.clk = (s.clk + dt) % 1000;
    if (h && h.sp !== undefined) s.cup += ((h.sp ? 1 : 0) - s.cup) * (1 - Math.exp(-dt * 2));
    pulseStep(dev, 0.12, f);
    // 2. the sleeves: round her forearms where they are (near), at her hands' home (far), or drawn back and tipped up, waiting
    const m = f.full && e ? D._model(e) : null, breath = 0.006 * Math.sin(dev.ph);
    for (let i = 0; i < 2; i++) {
      const sd = SIDE[i], p = v.p[i], d = v.d[i], wp = v.wp, wd = v.wd;
      wp.x = sd * HX; wp.y = HY; wp.z = HZ; wd.x = 0; wd.y = 0; wd.z = -1;
      let speed = 0.55 + 0.35 * Math.sin(s.clk * (2.1 + i * 0.37));
      if (m && v.busy) {
        const el = m.j[ELBOW[i]], a = el.localToWorld(v.a.copy(v.grip)), b = el.localToWorld(v.b.set(0, -0.6, 0));
        // (world to the device's frame, written out)
        const ax = a.x - dev.ox, az = a.z - dev.oz, bx = b.x - dev.ox, bz = b.z - dev.oz;
        wp.x = ax * dev.cos - az * dev.sin; wp.y = a.y - dev.oy; wp.z = ax * dev.sin + az * dev.cos;
        wd.x = wp.x - (bx * dev.cos - bz * dev.sin); wd.y = wp.y - (b.y - dev.oy); wd.z = wp.z - (bx * dev.sin + bz * dev.cos);
        const L = Math.sqrt(wd.x * wd.x + wd.y * wd.y + wd.z * wd.z) || 1;
        wd.x /= L; wd.y /= L; wd.z /= L;
        // how fast this hand moves: that is what lights its threads
        const o = v.h0[i];
        if (v.seen && dt > 0) { const x = wp.x - o.x, y = wp.y - o.y, z = wp.z - o.z; speed = Math.min(1, Math.sqrt(x * x + y * y + z * z) / dt * 3.2); }
        o.copy(wp);
      }
      // (parked: 0.2 back along the rail and a hand's breadth up, the far end tipped over the reel)
      const k = s.hold;
      const px = sd * (HX + 0.02), py = HY + 0.1 + breath, pz = HZ - 0.2;
      p.x = px + (wp.x - px) * k; p.y = py + (wp.y - py) * k; p.z = pz + (wp.z - pz) * k;
      d.x = wd.x * k; d.y = 0.32 * (1 - k) + wd.y * k; d.z = -0.95 * (1 - k) + wd.z * k;
      const L = Math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z) || 1; d.x /= L; d.y /= L; d.z /= L;
      v.M.compose(p, v.q.setFromUnitVectors(FWD, d), ONE);
      v.glass[i].matrix.copy(v.M); v.glass[i].matrixWorldNeedsUpdate = true;
      v.thr.setMatrixAt(i, v.M);
      if (f.full) v.cuff.setMatrixAt(i, v.M);
      if (i === 0) s.mv0 += (speed - s.mv0) * (1 - Math.exp(-dt * 5)); else s.mv1 += (speed - s.mv1) * (1 - Math.exp(-dt * 5));
      // the threads' light: her hand's speed; false work breaks it up; asleep, a slow feeling-about
      const mv = i === 0 ? s.mv0 : s.mv1, fray = 1 - (1 - fd) * (0.5 + 0.5 * Math.sin(s.clk * 4.3 + i * 2 + Math.sin(s.clk * 1.7) * 3));
      const want = s.act * (0.28 + 0.72 * mv) * fray + (1 - s.act) * (0.12 + 0.05 * Math.sin(dev.ph + i * 1.4)), arr = v.thr.instanceColor.array;
      const nx = arr[i * 3] + glowStep(want - arr[i * 3]);
      arr[i * 3] = nx; arr[i * 3 + 1] = nx; arr[i * 3 + 2] = nx;
    }
    v.seen = !!(m && v.busy);
    v.thr.instanceMatrix.needsUpdate = true; v.thr.instanceColor.needsUpdate = true;
    v.thrDv.uI += glowStep(1.05 * dev.glowK - v.thrDv.uI);
    if (!f.full) return;
    v.cuff.instanceMatrix.needsUpdate = true;
    if (m) D._raise(m, 0.2 * dev.pwK);                                    // (what light there is comes off the threads: on her hands and face)
    // 3. the reel, and the crank when a unit works it
    const ch = f.tend && f.tend.model ? f.tend.model.chore : null;
    if (ch && ch.style === 'crank') s.crank = (s.crank + dt * 2.6) % TAU;
    const wa = v.wheel.instanceMatrix.array, na = v.wind.instanceMatrix.array, r = 0.036 + 0.092 * s.rec;
    P.a = -s.turn; P.sx = 1; P.ry = 1; P.rz = 1; P.y = REEL[1]; P.z = REEL[2];
    P.x = -REEL_W; spinAt(wa, 0); P.x = REEL_W; spinAt(wa, 1);
    P.x = 0; P.sx = REEL_W * (0.95 - 0.1 * s.scr); P.ry = r * (1 + 0.1 * s.scr); P.rz = r * (1 - 0.14 * s.scr); spinAt(na, 0);
    P.x = CRANK[0]; P.y = CRANK[1]; P.z = CRANK[2]; P.a = s.crank; P.sx = 0.55; P.ry = 0.55; P.rz = 0.55; spinAt(wa, 2);
    const c = s.cup > 0.001 ? s.cup : 0.001;
    P.x = CUP[0]; P.y = CUP[1]; P.z = CUP[2]; P.a = 0.4; P.sx = 0.075 * c; P.ry = 0.055 * c; P.rz = 0.055 * c; spinAt(na, 1);
    v.wheel.instanceMatrix.needsUpdate = true;
    v.wind.instanceMatrix.needsUpdate = true;
    // 4. what is strung: taut while it takes, slack when it lets be
    const T = v.cord, slack = 1 - s.act, up = v.up;
    up.x = 0; up.y = 0.12 + 0.7 * slack; up.z = 0;
    for (let i = 0; i < 2; i++) {
      const p = v.p[i], d = v.d[i], a = v.a, b = v.b;
      a.x = p.x + d.x * (NECK + 0.05); a.y = p.y + d.y * (NECK + 0.05); a.z = p.z + d.z * (NECK + 0.05);
      b.x = SIDE[i] * 0.07; b.y = REEL[1] + r * 0.92; b.z = REEL[2] + 0.02;
      D._toWorld(dev, a); D._toWorld(dev, b);
      T.set(i, a, b, 0.05, 0.0055, up);
      // its two tendons: the mouth's ring to the front horn, the waist to the back one
      for (let j = 0; j < 2; j++) {
        const at = j ? -0.24 : 0.13;
        a.x = p.x - d.x * at + SIDE[i] * 0.06; a.y = p.y - d.y * at + 0.115; a.z = p.z - d.z * at;
        b.copy(TIP[j * 2 + i]);
        D._toWorld(dev, a); D._toWorld(dev, b);
        T.set(2 + i * 2 + j, a, b, 0.045, 0.0095, up);
      }
    }
    if (s.scr > 0.03) {
      for (let i = 0; i < 2; i++) {
        const a = v.a, b = v.b;
        a.x = -0.11 + i * 0.15; a.y = REEL[1] - r * 0.5; a.z = REEL[2] - r * 0.8; b.x = -0.02 + i * 0.13; b.y = REEL[1] - r * 0.6; b.z = REEL[2] - r * 0.75;
        D._toWorld(dev, a); D._toWorld(dev, b);
        v.hang.y = s.scr; T.set(6 + i, a, b, 0.2, 0.0045, v.hang);
      }
    } else { T.hide(6); T.hide(7); }
    T.commit();
  },

  // her pose's extras: whose trade her hands make (-1: let be). hold.fd (how true) is the server's own
  hx(D, dev, v, s, out) { out.sk = v.busy ? dev.st.sk | 0 : -1; },
};
export default KIND;

// ---- its voice: two glassy tones a third apart that rise and fall with her two hands; a dry tick as the reel passes a claw
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), lp = c.createBiquadFilter(), g0 = c.createGain(), g1 = c.createGain(), o0 = c.createOscillator(), o1 = c.createOscillator();
    gain.gain.value = 0; g0.gain.value = 0; g1.gain.value = 0;
    o0.type = 'sine'; o1.type = 'sine'; o0.frequency.value = 392 + dev.seed % 11; o1.frequency.value = 494 + dev.seed % 7;
    lp.type = 'lowpass'; lp.frequency.value = 1400;
    o0.connect(g0); o1.connect(g1); g0.connect(lp); g1.connect(lp); lp.connect(gain); gain.connect(au.master); o0.start(); o1.start();
    dev.snd = { gain, g0, g1, nodes: [o0, o1, g0, g1, lp, gain] };
  }
  const t = c.currentTime, s = v ? v.s : null, act = s ? s.act : 0;
  dev.snd.gain.gain.setTargetAtTime(0.03 * k, t, 0.3);
  dev.snd.g0.gain.setTargetAtTime(act * (s ? s.mv0 : 0), t, 0.12);
  dev.snd.g1.gain.setTargetAtTime(act * (s ? s.mv1 : 0) * 0.8, t, 0.12);
  if (v) { v.note = Math.floor(s.turn * 7 / TAU); if (v.note !== v.heard) { v.heard = v.note; const e = au.vol.effects; if (e > 0.01) au._burst(2600, 0.02, 0.025 * k / e, 10); } }
}

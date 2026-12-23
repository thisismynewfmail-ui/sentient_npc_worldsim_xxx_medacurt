// kind_orchard.js - the Replenishment Orchard: one tree of twisted vertebrae. Its roots are the six couches, its boughs the
// umbrella over them, its fruit the lamps they lie under: amber, ribbed, sepalled, each with a drip glass below and a line
// down into a left forearm. Every half minute the trunk swallows a mouthful of broth and lifts it to the crown.
//
// WHAT EACH PART SHOWS: the fruit's size and light - st.fr; the drops in a glass - st.dr[k]; a fruit gone red - bit k of
// st.tx; the seam of embers under the couches - st.warm; the swell climbing the trunk - it is fed (power, somebody here).
import * as THREE from 'three';
import { c01, rawCol, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone, spineColumn, conduit,
  frameAt, RIBBED, FLAT } from './biomech.js';
import { TAU } from './anchors.js';
import { ringSeats, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body: metres, y up from the floor, the trunk at the middle. Couch k stands on the ring at F0 + k / 6
const N = 6, R = 2.1, SEAT_Y = 0.68, F0 = 7 * Math.PI / 6;      // (dev_orchard.RING, SEAT_Y: the server lays her down there)
const TRUNK = [[0, -0.05, 0], [0.13, 0.7, 0.07], [0.22, 1.55, 0.1], [0.1, 2.4, 0.13], [-0.13, 3.15, 0.04], [-0.12, 3.85, -0.09]];
const SEATS = ringSeats(N, R, SEAT_Y, F0);
// no two boughs, fruit or roots alike: [reach, height of the crown, drop of the tip, the fruit's height, its size]
const GROW = [[1.0, 4.45, 3.5, 2.72, 1.0], [0.86, 4.2, 3.55, 2.5, 0.93], [1.1, 4.6, 3.35, 2.84, 1.08], [0.92, 4.3, 3.62, 2.58, 0.96],
  [1.06, 4.5, 3.4, 2.66, 1.05], [0.82, 4.16, 3.5, 2.46, 0.9]];
const FX = -0.74, FZ = -0.8;                                   // a fruit in its couch's frame: over her left knee's outside
const FRUIT_R = 0.235, FRUIT_H = 0.36, GLASS_H = 0.17, GLASS_DROP = 0.5;       // the drip glass hangs this far under the stalk's end
const LIFT = SEAT_Y - 0.55;                                     // (the couch is drawn for a seat at 0.55 and stands on its burl)
const REST = [-0.34, 0.885 + LIFT, -0.12];                      // the left armrest's top, where her forearm lies
const CUP = [0.05, 0.8, 0.95];                                  // the root's cup, by the hive's stand (between the last couch and the first)
// the blocks the hive sets under us, where they lie: a socket 0.625 high under each couch, the anchor's chair under the first
const CELLS = [[-1, 2], [-3, 0], [-1, -2], [1, -2], [3, 0], [1, 2]];
const TAP = [CUP[0], 1.05, CUP[2] - 0.2];                       // (over it: where a Wright's wand reads the root)
const TILT = 0.52, HINGE = [0, 0.5, 0.2], BACK = 0.86;          // the couch's back (pose_orchard.js: recline)

// a point of couch k's frame (x to her right, z to her back) in the device's
const at = (k, x, y, z) => { const s = SEATS[k], c = Math.cos(s[3]), n = Math.sin(s[3]); return [s[0] + x * c + z * n, y, s[2] - x * n + z * c]; };
const place = (k, g) => g.applyMatrix4(new THREE.Matrix4().makeRotationY(SEATS[k][3]).setPosition(SEATS[k][0], LIFT, SEATS[k][2]));
const onBack = (u, x, d) => [x, HINGE[1] + u * BACK * Math.cos(TILT) + d * Math.sin(TILT), HINGE[2] + u * BACK * Math.sin(TILT) - d * Math.cos(TILT)];
const TOP = TRUNK[TRUNK.length - 1];

const BOUGH = GROW.map(([reach, h, tip], k) => {
  const P = (r, x, y) => at(k, x, y, r - R), bend = k % 2 ? 0.16 : -0.12;
  return [[TOP[0] * 1.0, TOP[1] - 0.25 + 0.05 * k, TOP[2]], P(0.42 * reach, bend * 0.4, h - 0.22), P(1.15 * reach, bend, h), P(2.05 * reach, bend * 0.6, h - 0.22), P(2.8 * reach, 0, tip + 0.12), P(3.05 * reach, 0, tip - 0.2)];
});
const STALK = GROW.map((g, k) => {
  const top = frameAt(BOUGH[k], 0.36).P, end = at(k, FX, g[3], FZ);
  return [[top.x, top.y, top.z], [top.x * 0.75 + end[0] * 0.25, top.y - 0.35, top.z * 0.75 + end[2] * 0.25], [end[0], end[1] + 0.42, end[2]], end];
});

const ROOT = GROW.map((_, k) => { const w = k % 2 ? 0.2 : -0.16; return [[0, 0.3, 0], at(k, w * 0.5, 0.17, -1.75), at(k, w, 0.1, -1.05), at(k, w * 0.3, 0.2, -0.45), at(k, 0, 0.42, -0.02), [CELLS[k][0], 0.5, CELLS[k][1]]]; });

// one couch in its own frame, grown out of its root: a shell of chitin plates on ribs, a sinew pad, two rests, a foot rail
function couch(k, q, far, bone, chitin, sinew) {
  const B = [], C = [], S = [], qb = 0.3;
  const line = [[0, 0.4, -0.76], [0, 0.4, -0.45], [0, 0.42, -0.05], [0, 0.425, 0.17], onBack(0.26, 0, -0.13), onBack(0.62, 0, -0.15), onBack(0.98, 0, -0.31)];
  C.push(sweep(line, (t) => 0.3 * (0.72 + 0.4 * Math.sin(Math.PI * Math.min(1, t * 1.15))) , { radial: far ? 6 : 9, nseg: far ? 5 : 13, cap: true, q: 1, profile: FLAT(0.17), up: [1, 0, 0] }));
  S.push(sweep([[0, 0.45, -0.36], [0, 0.475, -0.05], [0, 0.48, 0.13], onBack(0.18, 0, 0.008), onBack(0.36, 0, -0.01), onBack(0.6, 0, -0.14)],
    (t) => 0.215 * (0.86 + 0.2 * Math.sin(Math.PI * t)) * (1 + (far ? 0 : 0.045 * Math.sin(t * 30))), { radial: far ? 5 : 8, nseg: far ? 4 : 16, cap: true, q: 1, profile: FLAT(0.2), up: [1, 0, 0] }));
  for (const s of [-1, 1]) {
    // the ribs that hold it: from under the seat out, up beside the back, in at the head
    B.push(ribBand([[s * 0.05, 0.3, 0.1], [s * 0.27, 0.36, 0.0], [s * 0.42, 0.52, 0.24], [s * 0.43, 0.86, 0.5], [s * 0.22, 1.1, 0.78]], 0.034, { q: far ? 0.3 : 0.5, segs: 6, radial: far ? 4 : 5, keelSide: s, tip: 0.4, up: [s, 0, 0] }));
    // the armrest: a rib that comes down over its end like a claw, on a post, its top wrapped where the wrist lies
    const y = REST[1] - LIFT - 0.075, arm = [[s * 0.4, 0.66, 0.42], [s * 0.45, y - 0.05, 0.2], [s * 0.4, y, -0.08], [s * 0.365, y + 0.01, -0.3], [s * 0.35, y - 0.01, -0.4], [s * 0.345, y - 0.075, -0.46]];
    B.push(sweep(arm, (t) => 0.03 * (1 + 0.25 * Math.sin(t * 13 + k)) * (1 - 0.92 * Math.pow(t, 4)), { radial: far ? 4 : 6, nseg: far ? 4 : 11, cap: true, q: 1 }), longBone([s * 0.41, 0.5, 0.2], [s * 0.4, y - 0.02, -0.02], { q: qb, r: 0.022, knobs: 1, seed: k + 5 }));
    S.push(sweep([[s * 0.385, y + 0.002, 0.03], [s * 0.365, y + 0.02, -0.1], [s * 0.35, y + 0.016, -0.28]], (t) => 0.05 * (0.8 + 0.3 * Math.sin(Math.PI * t)), { radial: far ? 4 : 6, nseg: far ? 2 : 4, cap: true, q: 1, profile: FLAT(0.45), up: [1, 0, 0] }));
  }
  // the foot rail, and the two struts it grows on
  B.push(sweep([[-0.26, 0.45, -0.64], [0, 0.455, -0.68], [0.26, 0.45, -0.64]], 0.024, { radial: far ? 3 : 5, nseg: far ? 2 : 6, cap: true, q: 1 }));
  if (!far) for (const u of [0.3, 0.62, 0.92]) B.push(sweep([onBack(u, -0.3, -0.1 - 0.1 * u * u), onBack(u, 0, -0.22 - 0.1 * u * u), onBack(u, 0.3, -0.1 - 0.1 * u * u)], (t) => 0.014 + 0.014 * Math.sin(Math.PI * t), { radial: 5, nseg: 6, cap: true, q: 1 }));
  for (const [from, to] of [[B, bone], [C, chitin], [S, sinew]]) to.push(place(k, mergeX(from)));
}

// ---- shapes a shader animates, or drawn many times over: made once for the kind, under D.S.g
function shapes(g) {
  if (g.orchFruit) return;
  const body = (rad, seg) => sweep([[0, 0, 0], [0, -0.33, 0], [0, -0.66, 0], [0, -1, 0]], (t) => 0.2 + 0.8 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.06 + 0.86 * Math.pow(t, 0.85))), 0.75),
    { radial: rad, nseg: seg, cap: true, q: 1, profile: RIBBED(6, 0.34) });
  g.orchFruit = body(18, 6); g.orchFruitFar = body(12, 4);
  // the webs between the boughs, their free rim drawn far in between the tips, as skin dries on a frame
  const webs = (nu, nv, ties) => mergeX(BOUGH.map((b, k) => {
    const w = webbing(b, BOUGH[(k + 1) % N], { nu, nv, sag: 0.2, sagDir: [0, -1, 0], ties, aK: k }), p = w.attributes.position, T = w.attributes.aT, A = w.attributes.aR;
    for (let i = 0; i < p.count; i++) {
      const u = Math.pow(T.getX(i), 3), m = 1 - A.getX(i) ** 2, d = 1 - (0.34 + 0.05 * (k % 3)) * m * u;
      p.setXYZ(i, p.getX(i) * d, p.getY(i) + 0.42 * m * u, p.getZ(i) * d);
    }
    w.computeVertexNormals();
    return w;
  }));
  g.orchWeb = webs(14, 4, 4); g.orchWebFar = webs(7, 2, 0);
  // the vessel up the trunk: from the cup's root round the column to the crown, a smooth soft wall that a swallow can fill
  const up = [];
  for (let i = 0; i <= 14; i++) { const t = i / 14, F = frameAt(TRUNK, 0.05 + 0.93 * t), a = 1.5 + 4.6 * t * t, y = F.P.y, r = Math.max(0.27 - 0.1 * t, 0.23 + 0.93 * Math.pow(Math.max(0, 1 - y / 1.35), 1.25)); up.push([F.P.x + Math.cos(a) * r, y, F.P.z + Math.sin(a) * r]); }
  g.orchGullet = sweep(up, (t) => (0.062 - 0.02 * t) * (1 + 0.14 * Math.sin(t * 118)), { radial: 7, nseg: 38, cap: true, q: 1, aW: (t) => Math.min(1, t * 12, (1 - t) * 12) });
  // the glasses: six drip chambers; the embers: a seam along the back of each couch's root
  const pane = (k) => { const p = at(k, FX, GROW[k][3] - GLASS_DROP, FZ); return latheX([[0.012, 0], [0.03, -0.02], [0.034, -GLASS_H * 0.5], [0.028, -GLASS_H + 0.02], [0.01, -GLASS_H]], { seg: 10, q: 1 }).translate(...p); };
  g.orchGlass = mergeX(GROW.map((_, k) => pane(k)));
  g.orchEmber = mergeX(GROW.map((_, k) => sweep(ROOT[k].slice(1, 4).map((p, i) => [p[0], p[1] + [0.155, 0.14, 0.15][i], p[2]]), (t) => 0.021 * Math.sin(Math.PI * (0.06 + 0.88 * t)), { radial: 4, nseg: 14, cap: true, q: 1, profile: FLAT(0.6) })));
  g.orchCuff = sweep(pathArc([0, 0, 0], 1, 0, TAU, 12), 0.13, { closed: true, radial: 5, nseg: 12, q: 1, profile: (a) => [0.8 * Math.cos(a), 2.2 * Math.sin(a)] });
}

const AMBER = rawCol(0.95, 0.56, 0.16), RED = rawCol(0.5, 0.03, 0.05), DROP_A = rawCol(1, 0.72, 0.3), DROP_R = rawCol(0.9, 0.08, 0.08);

// ---- the frame's three loops, each a function of its own (small enough for the optimiser to keep every number unboxed; the
// frame's time and eased values reach them in v.s)
function fruits(dev, v, f) {
  const s = v.s, dr = dev.st.dr, tx = dev.st.tx | 0, slow = 1 - Math.exp(-s.dt * 0.5), quick = 1 - Math.exp(-s.dt * 1.5);
  const fm = v.fruit.instanceMatrix.array, fc = v.fruit.instanceColor.array, lm = v.light.instanceMatrix.array, lc = v.light.instanceColor.array;
  v.busy = 0;
  // the fruit: swelling and sagging with the broth in them; the one that gives blood goes dark red
  for (let k = 0; k < N; k++) {
    let d = Array.isArray(dr) ? dr[k] : 0;
    if (!(d > 0)) d = 0; else { v.busy = 1; if (d > 1) d = 1; }
    v.dr[k] += (d - v.dr[k]) * quick;
    v.red[k] += ((tx >> k & 1) - v.red[k]) * slow;
    const size = GROW[k][4] * (0.62 + 0.38 * s.fr) * (1 + 0.012 * Math.sin(dev.ph + k * 1.7)), tall = FRUIT_H * (0.78 + 0.22 * s.fr);
    const o = k * 16, c = k * 3;                              // (written straight into the instances: a vector's own fields box what they are given)
    fm[o] = fm[o + 10] = FRUIT_R * size; fm[o + 5] = tall;
    const u = v.red[k];
    fc[c] = 1.15 * (AMBER.r + (RED.r - AMBER.r) * u); fc[c + 1] = 1.15 * (AMBER.g + (RED.g - AMBER.g) * u); fc[c + 2] = 1.15 * (AMBER.b + (RED.b - AMBER.b) * u);
    if (f.full) {
      lm[o] = lm[o + 10] = FRUIT_R * size * 1.035; lm[o + 5] = tall * 1.025;
      const e = 0.55 + 0.45 * v.dr[k];
      lc[c] = fc[c] * e; lc[c + 1] = fc[c + 1] * e; lc[c + 2] = fc[c + 2] * e;
    }
  }
  v.fruit.instanceMatrix.needsUpdate = v.fruit.instanceColor.needsUpdate = true;
}
function drops(v) {
  const s = v.s, dt = s.dt;
  // the drops: each gathers under its cap and lets go, the oftener the wider her valve
  const P = v.drops.geometry.attributes.position, C = v.drops.geometry.attributes.color, pa = P.array, ca = C.array;
  for (let k = 0; k < N; k++) {
    const d = v.dr[k], p = v.pt[k], was = v.ph[k];
    if (d > 0.02) v.ph[k] = (was + dt * (0.3 + 0.9 * d)) % 1;
    if (v.ph[k] < was) v.fell++;
    const u = v.ph[k], fall = u > 0.7 ? (u - 0.7) / 0.3 : 0, top = p.y - GLASS_DROP - 0.016, lit = d > 0.02 ? 1 : 0.25;
    const cr = DROP_A.r + (DROP_R.r - DROP_A.r) * v.red[k], cg = DROP_A.g + (DROP_R.g - DROP_A.g) * v.red[k], cb = DROP_A.b + (DROP_R.b - DROP_A.b) * v.red[k];
    for (let i = 0; i < 2; i++) {                             // (the drop, and the little pool it lands in)
      const o = (k * 2 + i) * 3, a = i ? 0.45 * lit : lit * (u > 0.7 ? 1 : 0.35 + 0.65 * u / 0.7);
      pa[o] = p.x; pa[o + 1] = i ? top - GLASS_H + 0.035 : top - fall * fall * (GLASS_H - 0.05); pa[o + 2] = p.z;
      ca[o] = cr * a; ca[o + 1] = cg * a; ca[o + 2] = cb * a;
    }
    const o = (N * 2 + k) * 3, a = (0.1 + 0.16 * s.fr) * (0.6 + 0.4 * d);
    pa[o] = p.x; pa[o + 1] = p.y - 0.18; pa[o + 2] = p.z; ca[o] = cr * a; ca[o + 1] = cg * a; ca[o + 2] = cb * a;
  }
  P.needsUpdate = true; C.needsUpdate = true;
}
function lines(D, dev, v, f) {
  // the lines, each to its own forearm (an empty couch's lies over the rest); the cuffs at her wrists
  const cm = v.cuffs.instanceMatrix.array;
  for (let k = 0; k < N; k++) {
    const m = D._model(f.occ[k]), a = D._toWorld(dev, v.a.copy(v.tap[k]));
    if (m) {
      const c = D._cuffPoints(m, v);
      m.j.elbowL.localToWorld(v.b.copy(v.vein));
      v.lines.set(k, a, v.b, 0.16, 0.0085);
      for (let i = 0; i < 2; i++) {
        const e = v.m4.compose(c[i].pos, c[i].quat, v.one).elements, o = (k * 2 + i) * 16, r = c[i].r * 0.98;
        for (let j = 0; j < 12; j++) cm[o + j] = e[j] * r;
        for (let j = 12; j < 16; j++) cm[o + j] = e[j];
      }
    } else {
      v.lines.set(k, a, D._toWorld(dev, v.b.copy(v.rest[k])), 0.2, 0.0085);
      for (let j = 0; j < 32; j++) cm[k * 32 + j] = 0;
    }
  }
  v.lines.commit(); v.cuffs.instanceMatrix.needsUpdate = true;
}

const KIND = {
  tier: 'hero', at: [0, 1.9, 0], far: true, batch: true,
  seats: SEATS, pose: 'orchard',
  origin: [0, SEAT_Y, 0],                                       // (what the tile's g.ax names: the middle of six bodies, at their height)
  standin: { on: 'doze', off: 'doze', mix: [['talk', 0.25], ['watch', 0.15], ['endure', 0.1]] },
  demo: { st: { dr: [0.7, 0.7, 0.35, 0.7, 0.9, 0.7], fr: 0.7, tx: 0, warm: 0.4 }, st2: { dr: [0.7, 0, 0.35, 0.7, 0.9, 0.7], fr: 0.2, tx: 8, warm: 1 }, occ: 6 },
  reads: ['dr', 'fr', 'tx', 'warm'],
  budget: { draws: 14, drawsFar: 4, tris: 30000 },
  view: [2.6, 9.0, 0.06, 0.55, 1.9], detail: [-0.95, 1.5, 1.0, 2.9, 0.5, 0.05], cam: [9.5, 3.2, -0.12],
  beacons: GROW.map((g, k) => { const p = at(k, FX, g[3] - 0.18, FZ); return [p[0], p[1], p[2], 0.55, '#e8a040', (d) => (0.25 + 0.6 * c01(d.st.fr)) * d.glowK]; }),
  pick: [[-0.5, 0, -0.5, 0.5, 4.2, 0.5], ...SEATS.map((s) => [s[0] - 0.5, 0, s[2] - 0.5, s[0] + 0.5, 1.25, s[2] + 0.5])],
  // (everything is done at the root's cup, by the stand; whoever only brings, fetches or looks after a woman has no point here
  // and keeps the hands off: the hub has such a unit watch)
  service: { carry: ['pour', CUP, 'canister'], inspect: ['probe', TAP, 'wand'], repair: ['probe', TAP, 'wand'], service: ['probe', TAP, 'wand'], unjam: ['probe', TAP, 'wand'], restart: ['probe', TAP, 'wand'] },
  sound: { r: 16, fn: 'orchard' },
  lod: { crowd: 20 },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], qb = far ? 0.3 : 0.7;
    // the trunk: twisted vertebrae on a dark cord, a ligament down its back
    const scale = (t) => 2.1 - 1.0 * t;
    if (far) bone.push(sweep(TRUNK, (t) => 0.33 - 0.16 * t, { radial: 6, nseg: 10, knot: 0.6, q: 1 }));
    else {
      const sp = spineColumn(TRUNK, { q: 0.5, pitch: 0.215, scale, roll: 0.9, vert: { r: 0.12, h: 0.12, proc: 0.15, trans: 0.12, artic: false }, back: [0, 0, 1] });
      bone.push(sp.bone); chitin.push(sp.discs); sinew.push(sp.ligament);
    }
    bone.push(boneKnot([TOP[0], TOP[1] - 0.05, TOP[2]], 0.24, { q: far ? 0.3 : 0.9, seed: 3, sy: 0.9 }));
    // the root mass: one dark furrowed body the trunk rises out of (it covers the anchor block)
    chitin.push(sweep([[0, 0, 0], [0.01, 0.3, 0.005], [0.04, 0.6, 0.02], [0.13, 0.95, 0.06], [0.2, 1.35, 0.09]], (t) => 0.2 + 0.88 * Math.pow(1 - t, 1.25), { radial: far ? 9 : 28, nseg: far ? 4 : 9, q: 1, profile: RIBBED(7, 0.16) }));
    for (let k = 0; k < N; k++) {
      const [, , , fy, size] = GROW[k];
      // its root: along the floor from the trunk, up into the couch's underside
      const root = ROOT[k];
      chitin.push(sweep(root, (t) => (0.19 - 0.09 * Math.sin(Math.PI * Math.min(1, t * 1.05))) * (1 - 0.3 * Math.pow(t, 6)) * (1 + (far ? 0 : 0.08 * Math.sin(t * 40 + k))), { radial: far ? 4 : 6, nseg: far ? 4 : 14, cap: true, q: 1, profile: FLAT(0.75) }));
      couch(k, q, far, bone, chitin, sinew);
      // the burl it stands on: the root thickened round the block under it (square in the plan, as the block is)
      const [bx, bz] = CELLS[k], u = k ? 1 : 1.3, tall = k ? 0.64 : 0.56;
      const knee = k % 3 === 1;                                // (two couches lie well inside their block: there the root comes up in a thorn behind them)
      chitin.push(sweep([[bx, 0, bz], [bx, tall * 0.5, bz], [bx, tall, bz], ...(knee ? [[bx * 0.93, tall + 0.12, bz], [bx * 0.84, tall + 0.36, bz]] : [])],
        (t) => { const s = knee ? Math.min(1, t / 0.6) : t, over = knee ? Math.max(0, (t - 0.6) / 0.4) : 0; return u * (0.4 - 0.02 * s + 0.03 * Math.sin(s * 9 + k) + 0.17 * Math.pow(1 - s, 3)) * (1 - 0.94 * Math.pow(over, 0.6)); }, { radial: far ? 4 : 8, nseg: far ? 1 : 4, cap: true, q: 1, up: [0, 0, 1],
        profile: (a) => { const c = Math.cos(a), s = Math.sin(a), m = Math.pow(c ** 6 + s ** 6, -1 / 6); return [c * m, s * m]; } }));
      // its bough, bound to the crown; its stalk, with the fruit's sepals and the cap of the glass
      bone.push(ribBand(BOUGH[k], 0.125, { q: far ? 0.3 : 0.6, segs: far ? 2 : 5, tip: 0.12, up: [0, 1, 0], keelSide: 1 }));
      if (!far) sinew.push(tendonWrap(BOUGH[k], 0.05, 0.14, 0.09, { q: 0.4, turns: 1.4, a0: k * 2 }));
      chitin.push(sweep(STALK[k], (t) => 0.034 - 0.012 * t + 0.03 * Math.exp(-((t / 0.06) ** 2)) + 0.02 * Math.exp(-(((t - 1) / 0.05) ** 2)), { radial: far ? 3 : 5, nseg: far ? 4 : 10, cap: true, q: 1 }));
      const e = at(k, FX, fy, FZ), r = FRUIT_R * size;
      for (let i = 0; i < (far ? 3 : 6); i++) {                 // (six sepals, one over each furrow, curling out at their tips)
        const a = (i + 0.5) / (far ? 3 : 6) * TAU, p = (rr, y) => [e[0] + Math.cos(a) * rr * r, e[1] + y, e[2] + Math.sin(a) * rr * r];
        bone.push(sweep([p(0.08, 0.035), p(0.72, 0.005), p(1.06, -0.12), p(1.02, -0.23 - 0.02 * (i % 3)), p(1.2, -0.3)], (t) => 0.034 * (1.05 - 0.92 * t) * (0.7 + 0.5 * Math.sin(Math.PI * Math.min(1, t * 1.6))) + 0.003, { radial: far ? 3 : 5, nseg: far ? 3 : 5, cap: true, q: 1, profile: FLAT(0.5), up: [Math.cos(a), 0.3, Math.sin(a)] }));
      }
      if (!far) {
        const g0 = [e[0], fy - GLASS_DROP, e[2]];
        chitin.push(latheX([[0, 0.05], [0.02, 0.045], [0.038, 0.01], [0.036, -0.012], [0, -0.012]], { seg: 9, q: 1 }).translate(...g0),
          latheX([[0, 0.012], [0.034, 0.01], [0.026, -0.03], [0.008, -0.06], [0, -0.06]], { seg: 9, q: 1 }).translate(g0[0], g0[1] - GLASS_H, g0[2]));
        for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + k; bone.push(sweep([[g0[0] + Math.cos(a) * 0.03, g0[1] + 0.03, g0[2] + Math.sin(a) * 0.03], [g0[0] + Math.cos(a) * 0.056, g0[1] - GLASS_H * 0.5, g0[2] + Math.sin(a) * 0.056], [g0[0] + Math.cos(a) * 0.024, g0[1] - GLASS_H - 0.02, g0[2] + Math.sin(a) * 0.024]], 0.006, { radial: 3, nseg: 4, cap: true, q: 1 })); }
      }
    }
    // the first couch grew against a buttress of the root: a blade of chitin with a bone crest, round behind her right side
    const fin = [[-0.26, 0.68, 2.46], [-0.7, 0.71, 2.47], [-1.05, 0.72, 2.47], [-1.45, 0.71, 2.47], [-1.72, 0.56, 2.45]];
    chitin.push(sweep(fin, (t) => 0.34 * (1 - 0.35 * Math.pow(Math.abs(2 * t - 0.95), 3)), { radial: far ? 5 : 8, nseg: far ? 3 : 9, cap: true, q: 1, profile: FLAT(0.42), up: [0, 1, 0] }));
    // the root's cup, where a Drone (or a stranger) pours: a bone funnel on a hose into the trunk
    const neck = [[CUP[0], CUP[1] - 0.08, CUP[2]], [CUP[0] * 1.4, 0.5, CUP[2] * 1.03], [CUP[0], 0.3, CUP[2] * 0.85], [0, 0.36, CUP[2] * 0.4]];
    const hose = conduit(neck, 0.055, { q: far ? 0.3 : 0.55, collarEvery: far ? 9 : 0.3, flare: [1, 1.5], seed: 7 });
    chitin.push(hose.sheath); if (hose.collars) bone.push(hose.collars);
    bone.push(latheX([[0.03, -0.1], [0.06, -0.06], [0.13, 0.02], [0.165, 0.045], [0.15, 0.05], [0.11, 0.015], [0.04, -0.05], [0, -0.055]], { seg: 14, q: far ? 0.4 : 1 }).translate(...CUP));
    return { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the umbrella: membrane between the boughs, lit from under by the fruit
    v.web = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.2, 0.15, 0.1), uAlpha: 0.72, uVeinC: rawCol(0.5, 0.26, 0.1), uVein: 0.6, uInnerC: rawCol(0.75, 0.42, 0.14), uInner: 0.01, uSeed: dev.seed % 13, uPh: 0.01, uAmp: 0.012, uK: 1.5 });
    const web = D._mesh(S.g.orchWeb, S.m.mv('membF', 'BREATHE'), v.web, v.grp); web.renderOrder = 8;
    D._farGeo(v, web, S.g.orchWebFar);
    D._mesh(S.g.orchWeb, S.m.mv('membB', 'BREATHE'), v.web, near).renderOrder = 7;
    // the fruit: resin, and the light in it (its own colour: a unit of blood turns one red)
    v.fruitDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.01, uFloorY: -1e4 };
    v.fruit = D._inst(S.g.orchFruit, S.m.resin, v.fruitDv, N, v.grp, true); D._farGeo(v, v.fruit, S.g.orchFruitFar);
    v.lit = { uColor: rawCol(1, 1, 1), uI: 0.01 };
    v.light = D._inst(S.g.orchFruit, S.m.glow, v.lit, N, near, true); v.light.renderOrder = 10;
    // the vessel up the trunk, the glasses, the embers, the drops
    v.gulp = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.01, uFloorY: -1e4, uBT: -0.5, uBT2: -1, uBA: 0.05, uBW: 0.05 };
    D._mesh(S.g.orchGullet, S.m.mv('resin', 'PERI'), v.gulp, near);
    D._mesh(S.g.orchGlass, S.m.glassF, { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.13, 0.07), uAlpha: 0.3 }, near).renderOrder = 9;
    v.seam = { uColor: rawCol(1, 0.34, 0.08), uI: 0.01 };
    D._mesh(S.g.orchEmber, S.m.glow, v.seam, near).renderOrder = 10;
    v.dropDv = { uColor: rawCol(1, 1, 1), uI: 0.01, uSize: 0.045 };
    v.drops = D._points(N * 3, v.dropDv, near, dev.seed);          // (a drop, its pool, and the fruit's halo)
    { const z = v.drops.geometry.attributes.size; for (let i = 0; i < N * 3; i++) z.array[i] = i < N * 2 ? 1 : 26; z.needsUpdate = true; }
    // the lines (world space) and the soft cuffs
    v.lines = D._flex(N, 12, 5, S.m.resin, dev.u, v.att);
    v.cuffs = D._inst(S.g.orchCuff, S.m.sinew, dev.u, N * 2, v.att);
    v.pt = GROW.map((g, k) => { const p = at(k, FX, g[3], FZ); return new THREE.Vector3(p[0], p[1], p[2]); });
    v.rest = GROW.map((_, k) => { const p = at(k, ...REST); return new THREE.Vector3(p[0], p[1], p[2]); });
    v.tap = v.pt.map((p) => new THREE.Vector3(p.x, p.y - GLASS_DROP - GLASS_H - 0.05, p.z));
    v.vein = new THREE.Vector3(0, -2.7, -2.1);              // (the left forearm's upper face, in the elbow's frame)
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.one = new THREE.Vector3(1, 1, 1); v.m4 = new THREE.Matrix4();
    for (let k = 0; k < N; k++) for (const i of [v.fruit, v.light]) i.setMatrixAt(k, v.m4.makeTranslation(v.pt[k].x, v.pt[k].y, v.pt[k].z));
    v.s = { dt: 0.01, fr: 0.5, warm: 0.3, gulp: 0.01, run: 0.01, web: 0.01 };
    v.dr = new Float32Array(N); v.red = new Float32Array(N); v.ph = new Float32Array(N); v.busy = 0; v.fell = 0; v.swal = new Float32Array(1);
    for (let k = 0; k < N; k++) v.ph[k] = (k * 0.37) % 1;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = s.dt = f.dt, slow = 1 - Math.exp(-dt * 0.5);
    pulseStep(dev, 0.12, f);
    let fr = st.fr, wm = st.warm;                               // (written out: a number handed to a helper here is boxed)
    if (!(fr > 0)) fr = 0; else if (fr > 1) fr = 1;
    if (!(wm > 0)) wm = 0; else if (wm > 1) wm = 1;
    s.fr += (fr - s.fr) * slow;
    s.warm += (wm - s.warm) * slow;
    fruits(dev, v, f);
    v.fruitDv.uGlowI += glowStep((0.15 + 0.4 * s.fr) * dev.glowK - v.fruitDv.uGlowI);
    v.web.uPh = dev.ph; v.web.uInner += glowStep((0.06 + 0.3 * s.fr) * dev.glowK - v.web.uInner);
    // the swallow: once in half a minute, twelve seconds from the floor to the crown
    s.run += (v.busy * dev.pwK - s.run) * slow;
    const g = s.gulp + dt / 30 * Math.min(1, s.run * 4), w = Math.floor(g);      // (no rare branch: one would throw the frame out of the optimiser)
    s.gulp = g - w; v.swal[0] += w;
    v.gulp.uBT = s.gulp * 2.5 * 1.1 - 0.05; v.gulp.uBA = 0.055 * s.run;
    if (!f.full) return;
    v.light.instanceMatrix.needsUpdate = v.light.instanceColor.needsUpdate = true;
    v.lit.uI += glowStep((0.2 + 0.5 * s.fr) * dev.glowK - v.lit.uI);
    v.seam.uI += glowStep((0.15 + 0.85 * s.warm) * dev.glowK - v.seam.uI);
    v.dropDv.uI += glowStep(0.9 * dev.glowK - v.dropDv.uI);
    drops(v);
    lines(D, dev, v, f);
  },
};
export default KIND;

// its voice: a low slow breath, a wet swallow when a mouthful starts up the trunk, the drops
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 52 + dev.seed % 4; lp.type = 'lowpass'; lp.frequency.value = 220;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain], fell: v ? v.fell : 0, swal: v ? v.swal[0] : 0 };
  }
  dev.snd.gain.gain.setTargetAtTime(0.03 * k * (0.7 + 0.3 * Math.sin(dev.ph)), c.currentTime, 0.4);
  const e = au.vol.effects;
  if (!v || e <= 0.01) return;
  if (v.fell !== dev.snd.fell) { dev.snd.fell = v.fell; au._burst(1500 + (v.fell % 6) * 140, 0.025, 0.02 * k / e, 12); }
  if (v.swal[0] !== dev.snd.swal) { dev.snd.swal = v.swal[0]; au._burst(120, 0.7, 0.09 * k / e, 2); }
}

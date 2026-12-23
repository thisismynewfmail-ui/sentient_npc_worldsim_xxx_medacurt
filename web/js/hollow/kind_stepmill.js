// kind_stepmill.js - the Endless Stair: a drum of paddle-steps grown into the floor, turned by six women who climb it and
// never rise. One spine carries it all: out of the axle's block it curls up like a tail and runs the whole length overhead;
// seven ribs hang from it over the drum and root behind the climbers, a web of chitin between rib and strut makes each stall;
// under it the line shaft turns in bone clamps, driven off the drum by two wheels of bone teeth, and leaves for the column.
// A paddle's lip comes over the drum, sinks to the floor's height under her foot and goes on down into the pit.
//
// WHAT EACH PART SHOWS: a segment's turning - its woman climbs (st.w; a stopped stall's bit of st.stall holds it still); the
// wheels and the shaft - st.w; the lit lips - who climbs, and how fast; the wedge between the wheels - st.jam; the inlay of a
// stall - somebody stands in it. Nothing here is a lamp for the room.
//
// Two frames. The ROW's: x along the row as the climbers see it (0: the stall beside the axle's block), z = 0 under their
// feet, -z toward the drum. The DEVICE's (the anchor's cell, -z its facing, down the axle): row (x, y, z) -> (1 + z, y, -1 - x),
// so the places stand where the server puts them (hive2/deck3.py `sc`; tile.g.sc wins over `seats`).
import * as THREE from 'three';
import { c01, num, setHex, merge, mergeX, cyl, torus, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone,
  vertebralArch, carapace, knuckles, boneClamp, plateX, RIBBED, FLAT } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep } from './kinds_common.js';
import { RAIL, DRUM } from './pose_stepmill.js';

const N = 6, FEET = 0.0625;
// the drum (DRUM, shared with her pose, which sets her feet on these very steps): its axle under the floor, its lips on R; a step is
// 2 PI R / PADS = 0.161 m along the drum and rises 0.14 m, a low stair's; its lip lies under the ball of her foot
const { ay: AY, az: AZ, r: R, pads: PADS } = DRUM, CORE = 1.61, PITCH = TAU / PADS, KR = R / 1.814;
const TH0 = Math.asin((FEET - AY) / R), ARC0 = TH0 - PITCH, ARC1 = Math.PI - 0.32;      // (the angle of the step underfoot; what shows over the floor)
const PACE = 0.25, W_HIVE = 0.9;                       // m/s of climbing at the hive's st.w (dev_stepmill.py RISE_MS, W_HIVE)
// the wheels of teeth at the axle's end, one pitch of tooth for all three: the drum's own ring, the idler, the shaft's
const GX = -0.82, RING = 1.811, RT = 44, IDL = [1.61, -2.042], IR = 0.534, IT = 13, SH = [2.468, -2.115], SR = 0.328, ST = 8;
const SHAFT_X = 6.6, EASE = 0.08;

const M_ROW = new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(1, 0, -1);
const at = (th, r) => [AY + Math.sin(th) * r, AZ + Math.cos(th) * r];          // a point of the drum (y, z), th from her side over the top

// a rib over partition k: rooted behind the stalls, over the climbers, its tip in the floor beyond the drum
const ribPath = (x, k) => { const b = 0.05 * Math.sin(k * 2.3); return [[x, -0.05, 0.48], [x, 0.75, 0.56 + b * 0.5], [x, 1.65, 0.5], [x, 2.42, 0.1 + b], [x, 2.85, -0.75], [x, 2.86, -1.75],
  [x, 2.35, -2.7], [x, 1.25, -3.14 + b * 0.6], [x, -0.05, -3.2]]; };
const strutPath = (x) => [[x, 0.0, 0.2], [x, 0.5, 0.0], [x, 1.04, -0.36], [x, 1.42, -0.78], [x, 1.95, -1.12], [x, 2.88, -1.15]];
const SPINE = [[6.36, 2.6, -1.93], [6.42, 2.8, -1.55], [6.1, 2.95, -1.22], [5, 3.0, -1.14], [2.5, 3.06, -1.14], [0, 3.0, -1.14], [-0.8, 2.92, -1.12], [-1.4, 2.45, -1.04], [-1.62, 1.75, -0.98], [-1.5, 1.2, -0.98], [-1.2, 0.95, -0.98]];

// a wheel of bone about the x axis at the origin: hub, spokes, rim, n teeth on radius r (a0: where the first stands)
function toothed(r, n, w, q, spokes, a0 = 0) {
  const out = [torus(r - 0.075, 0.04, [0, 0, 0], [0, Math.PI / 2, 0], q < 0.7 ? 4 : 6, Math.max(12, n * 2)), boneKnot([0, 0, 0], 0.1, { q: 0.5, seed: n, sx: 1.25 })];
  for (let i = 0; i < n; i++) out.push(tooth(r, w).rotateX(-(a0 + i / n * TAU)));
  for (let i = 0; i < spokes; i++) {
    const a = i / spokes * TAU, p = (rr, d) => [0, Math.sin(a + d) * rr, Math.cos(a + d) * rr];
    out.push(ribBand([p(0.05, 0), p(r * 0.45, 0.22), p(r - 0.08, 0.1)], 0.045, { q: 0.6, radial: 6, segs: 10, tip: 0.7, up: [1, 0, 0] }));
  }
  return merge(out);
}
// one tooth: a blunt molar on the rim at angle 0 (+z)
const tooth = (r, w) => cyl(0.03, 0.058, 0.13, 5, [0, 0, r - 0.01], [Math.PI / 2, 0, 0]).scale(w / 0.1, 1, 1);

// where the first tooth of the idler and of the shaft's wheel stands, so that every tooth meets a gap (cA, cB: the two lines of centres)
const cA = Math.atan2(IDL[0] - AY, IDL[1] - AZ), cB = Math.atan2(SH[0] - IDL[0], SH[1] - IDL[1]);
const A_IDL = cA + Math.PI + ((cA - ARC0) * RT / TAU + 0.5) * TAU / IT, A_SH = cB + Math.PI + ((cB - A_IDL) * IT / TAU + 0.5) * TAU / ST;

// ---- the drum's shapes, one segment about its axle (instanced six times; made once for all stairs)
function shapes(g) {
  if (g.stepPad) return;
  const pads = [], lips = [], light = [], pads0 = [];
  const top = [[0, 0], [0, -0.2], [-0.045, -0.2], [-0.035, 0]];
  const n = Math.ceil((ARC1 - ARC0) / PITCH) + 1;
  for (let i = 0; i < n; i++) {
    const th = ARC0 + i * PITCH;
    // built as the step underfoot (level, its lip on R), then turned to its place; worn hollow in the middle by feet
    const y = Math.sin(TH0) * R, z = Math.cos(TH0) * R, put = (s) => s.rotateX(-(th - TH0));
    const path = [[-0.445, y + 0.012, z], [0, y - 0.012, z + 0.004], [0.445, y + 0.012, z]];
    pads.push(put(sweep(path, 1, { profile: top, nseg: 2, up: [0, 1, 0] })));
    lips.push(put(sweep(path.map((p) => [p[0], p[1] - 0.018, p[2] + 0.006]), (t) => 0.019 - 0.005 * Math.sin(t * Math.PI), { radial: 3, nseg: 2 })));
    light.push(put(sweep(path.map((p) => [p[0] * 0.92, p[1], p[2] - 0.045]), 0.009, { radial: 3, nseg: 2 })));    // (a lit groove behind the lip: it shows from both sides of the drum)
    if (i % 3 === 0) pads0.push(put(sweep([path[0], path[2]], 1, { profile: [[0.01, 0.01], [0, -0.2], [-0.06, 0]], nseg: 1, up: [0, 1, 0] })));
  }
  const core = (seg) => cyl(CORE, CORE, 0.92, seg, [0, 0, 0], [0, 0, Math.PI / 2], true, 0.2, Math.PI - 0.4);
  pads.push(core(16)); pads0.push(core(6));
  const rim = pathArc([0, 0, 0], CORE + 0.05, 0.2, Math.PI - 0.2, 16, 'y').map((p) => [0, p[2], p[0]]);     // (an arc about x)
  for (const s of [-1, 1]) lips.push(sweep(rim.map((p) => [s * 0.452, p[1], p[2]]), 0.034, { radial: 4, nseg: 8 }));
  g.stepPad = merge(pads); g.stepPadFar = merge(pads0); g.stepLip = merge(lips); g.stepLight = merge(light);
  // the ring's teeth over the floor (turned by less than a tooth, as the drum by less than a step)
  const ring = [], m = Math.ceil((ARC1 - ARC0) / (TAU / RT)) + 1;
  for (let i = 0; i < m; i++) ring.push(tooth(RING, 0.14).rotateX(-(ARC0 + i * TAU / RT)));
  ring.push(sweep(pathArc([0, 0, 0], RING - 0.08, 0.2, Math.PI - 0.2, 20, 'y').map((p) => [0, p[2], p[0]]), 0.055, { radial: 6, nseg: 16 }));
  g.stepRing = merge(ring);
  g.stepIdler = toothed(IR, IT, 0.13, 1, 5, A_IDL);
  // the line shaft: fluted and twisted, so its turning shows, with its wheel of teeth and a knuckle at every clamp
  const L = SHAFT_X - GX;
  const sh = [toothed(SR, ST, 0.13, 1, 0, A_SH), sweep([[0, 0, 0], [L / 2, 0, 0], [L, 0, 0]], 0.062, { profile: RIBBED(3, 0.5), radial: 9, nseg: 32, twist: 2.4, cap: true })];
  sh.push(boneKnot([L - 0.02, 0, 0], 0.105, { q: 0.55, seed: 61 }));                  // (its far end: a joint for the shaft in the column)
  for (const x of [1.4, 2.9, 4.6]) sh.push(torus(0.07, 0.026, [x - GX, 0, 0], [0, Math.PI / 2, 0], 5, 10));
  g.stepShaft = merge(sh);
  // the wedge: a broken claw of bone driven between the two wheels
  // the inlay of the rail: a thread of light along its near side, a stall each
  g.stepInlay = merge([0, 1, 2, 3, 4, 5].map((i) => sweep([[i - 0.42, 0, 0], [i, 0.052, 0.012], [i + 0.42, 0, 0]], 0.006, { radial: 3, nseg: 3 }).translate(0, FEET + RAIL.y + 0.012, RAIL.z - 0.075)));
  g.stepWedge = merge([ribBand([[0, -0.12, 0], [0, 0.12, 0.02], [0, 0.32, 0.09], [0, 0.44, 0.2]], 0.062, { q: 0.6, radial: 6, segs: 8, tip: 0.35, up: [1, 0, 0] }), cyl(0.012, 0.075, 0.3, 5, [0, -0.16, 0], [Math.PI, 0, 0.1])]);
}

const FAR_SIDE = { unjam: ['tap', [-2.14, 1.25, -2.5], null], restart: ['tap', [-2.14, 1.25, -2.5], null], _: ['probe', [-2.14, 1.0, -2.5], 'wand'] };

const KIND = {
  tier: 'hero', far: true, ownGlow: true,
  at: [0.2, 1.2, -3.5], low: 0,                     // (what is under 0 stands in the floor's blocks)
  origin: [1, FEET, -3.5],                          // (tile.g.ax: the middle of the six places)
  seats: [0, 1, 2, 3, 4, 5].map((i) => [1, FEET, -6 + i, Math.PI / 2]), pose: 'stepmill',
  standin: { on: 'walk', off: 'sag', night: 'walk', mix: [['resist', 0.1], ['slump', 0.15]] },
  crown: { at: [0.45, 2.5, 0], follow: 'z', n: 1, slack: 1.08 },
  demo: { st: { w: 0.9, jam: 0, stall: 0, n: 6 }, st2: { w: 0.7, jam: 0, stall: 4, n: 6 }, occ: 6 },
  reads: ['w', 'jam', 'stall', 'n'],
  budget: { draws: 12, drawsFar: 4, tris: 30000 },
  view: [1.4, 10.5, 0.2, -2.55, 2.55], detail: [0.55, 1.0, -1.6, 3.1, -1.75, 0.3], cam: [10, 3, -0.15],
  beacons: [[0.2, 1.6, -3.5, 1.5, 'glow', (d) => (0.35 + 0.65 * (d.vis && d.vis.s ? d.vis.s[4] : 0)) * d.glowK]],
  pick: [[-2.5, 0, -7, 1.7, 3.1, 0.6]],
  service: { unjam: ['lever', [1.72, 1.18, -2.72]], restart: ['lever', [1.72, 1.18, -2.72]], _: ['probe', [1.6, 0.85, -2.6], 'wand'] },     // (the brake, below)
  // the second drum of a labour hive has its stand on the drum's far side: there the Wright works at a rib's foot, whose tendon is the brake's
  layoutOf(dev) { return dev.g && dev.g.var === 1 ? { service: FAR_SIDE } : null; },
  sound: { r: 26 },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], glow = [];
    // the spine: up out of the axle's block, along over the ribs, thinning to the shaft's end
    if (far) bone.push(sweep(SPINE, 0.12, { radial: 5, nseg: 14 }));
    else {
      bone.push(vertebralArch(SPINE, { q: 0.5, pitch: 0.4, scale: (t) => 0.8 + 0.42 * Math.sin(Math.PI * Math.min(1, t * 1.15)), vert: { r: 0.09, h: 0.16, proc: 0.2, trans: 0.1, artic: true }, back: [0, 1, 0.15] }));
      chitin.push(sweep(SPINE, 0.075, { radial: 5, nseg: 24 }));
      bone.push(rootFlare([-1.2, 1.0, -0.98], [0, 1, 0], 0.12, { q: 0.5, seed: 4, spread: 2.6, h: 0.22 }));
    }
    // the ribs, their struts, and the web between them: the stalls' walls (a slight belly, so that they are grown and not cut)
    for (let k = 0; k <= N; k++) {
      const x = k - 0.5, rib = ribPath(x, k), st = strutPath(x);
      bone.push(ribBand(rib, k === 0 || k === N ? 0.12 : 0.095, { q: far ? 0.45 : 0.75, maxSegs: 24, radial: 8, tip: 0.55, keelSide: k % 2 ? 1 : -1, up: [1, 0, 0], aK: k }));
      if (!far) {
        bone.push(ribBand(st, 0.04, { q: 0.7, maxSegs: 11, radial: 6, tip: 0.6, up: [1, 0, 0] }), boneKnot([x, 0.02, 0.48], 0.125, { q: 0.45, seed: 30 + k, sy: 0.7 }));
        bone.push(boneKnot([x, 2.9, -1.16], 0.12, { q: 0.5, seed: 50 + k, sx: 0.8 }));
        sinew.push(tendonWrap(rib, 0.33, 0.37, 0.075, { q: 0.35, turns: 1.6, a0: k }));
      }
      const a = rib.slice(0, 5), b = st.slice(0, 5);
      for (const flip of far ? [false] : [false, true]) chitin.push(webbing(a, b, { q: far ? 0.45 : 1, nu: 12, nv: 4, sag: 0.04 * (k % 2 ? 1 : -1), sagDir: [1, 0, 0], ties: 4, flip }));
      if (far) chitin.push(webbing(a, b, { q: 0.45, nu: 8, nv: 3, sag: 0, ties: 0, flip: true }));
      if (!far) glow.push(sweep(st.slice(0, 5).map((p) => [p[0], p[1] + 0.05, p[2] + 0.045]), 0.007, { radial: 3, nseg: 6 }));
    }
    // the drum's two cheeks: domed shells over its open ends, rayed with bone
    for (const s of [-1, 1]) {
      const X = s < 0 ? -0.56 : 5.56;
      const dome = latheX([[0, 0.16], [0.67, 0.14], [1.3, 0.09], [1.63, 0.03], [1.785, -0.03]], { q: far ? 0.45 : 1, seg: 18, arc: Math.PI - 0.5, a0: 0.25 });
      // (turned from +y to the row's -x or +x; the arc from her side over the top)
      dome.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(s, 0, 0), new THREE.Vector3(0, 0, 1)).setPosition(X, AY, AZ));
      if (s > 0) { const ix = dome.index; for (let i = 0; i < ix.count; i += 3) { const t = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, t); } }
      chitin.push(dome);
      if (far) continue;
      for (let i = 0; i < 7; i++) {
        const th = 0.6 + i * 0.323, p = (r, o) => { const c = at(th + (r - 1) * 0.12, r); return [X + s * o, c[0], c[1]]; };
        bone.push(ribBand([p(0.96, 0.14), p(1.3, 0.115), p(1.58, 0.06), p(1.8, 0.0)], 0.05, { q: 0.5, radial: 6, segs: 8, tip: 0.45, up: [s, 0, 0] }));
      }
      const rim = []; for (let i = 0; i <= 12; i++) { const c = at(0.52 + i * (Math.PI - 1.04) / 12, 1.789); rim.push([X + s * 0.01, c[0], c[1]]); }
      bone.push(sweep(rim, 0.05, { radial: 6, nseg: 18, knot: 0.3 }));
    }
    // the lips of the pit: a low ridge of plates before their feet's heels and beyond the drum
    for (const [z, sd] of [[0.43, 3], [-3.235, 8]]) {
      chitin.push(sweep([[-0.7, 0, z], [1, 0.01, z + 0.02], [2.5, 0, z - 0.02], [4, 0.01, z + 0.02], [5.7, 0, z]], 0.075, { q: far ? 0.4 : 1, radial: 6, segs: 4, profile: FLAT(1.5) }));
      if (!far) bone.push(knuckles([[-0.6, 0.05, z], [2.5, 0.055, z], [5.6, 0.05, z]], { q: 0.6, r: 0.045, pitch: 0.36, seed: sd }));
    }
    // the rail at their hands: a long bone a stall, a knot at each strut; the loops hang from it where the pose holds them
    const ry = FEET + RAIL.y, rz = RAIL.z;
    if (far) bone.push(sweep([[-0.5, ry, rz], [5.5, ry, rz]], 0.035, { radial: 4, nseg: 1 }));
    for (let i = 0; i < N && !far; i++) {
      bone.push(sweep([[i - 0.5, ry - 0.03, rz - 0.05], [i - 0.24, ry + 0.012, rz - 0.022], [i, ry + 0.03, rz - 0.035], [i + 0.24, ry + 0.012, rz - 0.022], [i + 0.5, ry - 0.03, rz - 0.05]],
        (t) => 0.02 + 0.02 * Math.pow(Math.abs(2 * t - 1), 5) + 0.007 * Math.cos((t - 0.5) * 4 * TAU), { radial: 6, nseg: 14 }));
      for (const s of [-1, 1]) sinew.push(torus(0.05, 0.013, [i + s * RAIL.x, ry - 0.005, rz], [0, Math.PI / 2, 0], 3, 9), cyl(0.034, 0.034, 0.05, 6, [i + s * RAIL.x, ry + 0.02, rz - 0.02], [0, 0, Math.PI / 2]));
      // what the crown's cable comes out of: a stalk off the spine over her, ending in a bud
      sinew.push(sweep([[i, 2.96, -1.14], [i, 2.92, -0.86], [i, 2.72, -0.62], [i, 2.55, -0.55]], (t) => 0.042 - 0.014 * t, { radial: 6, nseg: 9 }));
      bone.push(boneKnot([i, 2.52, -0.55], 0.055, { q: 0.5, seed: 70 + i }));
      glow.push(torus(0.05, 0.008, [i, 2.485, -0.55], [Math.PI / 2, 0, 0], 3, 8));
    }
    // the brake: a long bone behind the stalls, where the Wright's place is, its tendon up the rib to the shaft
    if (!far) {
      bone.push(longBone([1.54, 0.3, 0.56], [1.72, 1.2, 0.72], { q: 0.62, r: 0.034, seed: 41 }), boneKnot([1.52, 0.28, 0.54], 0.085, { q: 0.55, seed: 42 }),
        ribBand([[1.7, 1.12, 0.71], [1.74, 1.24, 0.76], [1.68, 1.33, 0.7], [1.58, 1.33, 0.6]], 0.05, { q: 0.6, radial: 6, segs: 7, tip: 0.3 }));
      sinew.push(sweep([[1.6, 0.62, 0.63], [1.56, 1.6, 0.6], [1.54, 2.5, 0.12], [1.52, 2.72, -0.9], [1.52, SH[0], SH[1]]], 0.017, { radial: 4, nseg: 14 }));
    }
    if (!far) for (const x of [-0.5, 5.5]) bone.push(boneKnot([x, ry - 0.03, rz - 0.05], 0.06, { q: 0.45, seed: 90 }));      // (the rail's two ends)
    // the axle's end: two claws out of the spine's tail hold the wheels; bone grips the block they stand on
    if (!far) {
      const X = GX - 0.27;
      bone.push(ribBand([[X - 0.1, 0.95, -1.5], [X, 1.36, -1.8], [X + 0.02, IDL[0], IDL[1]], [X, 2.05, -2.18], [X, SH[0], SH[1]], [X - 0.02, 2.85, -1.6], [X - 0.05, 2.92, -1.14]], 0.075, { q: 0.8, radial: 8, tip: 0.8, up: [1, 0, 0] }));
      bone.push(boneKnot([X, IDL[0], IDL[1]], 0.1, { q: 0.6, seed: 5 }), boneKnot([X, SH[0], SH[1]], 0.1, { q: 0.6, seed: 6 }));
      bone.push(cyl(0.045, 0.045, 0.4, 8, [GX - 0.12, IDL[0], IDL[1]], [0, 0, Math.PI / 2]));
      for (const [cx, cz] of [[-1.52, -0.48], [-1.52, -1.52]]) bone.push(ribBand([[cx, 0, cz * 1.04 + 0.04], [cx * 1.02, 0.55, cz], [cx * 0.98, 0.96, cz], [cx * 0.8 - 0.2, 1.03, cz * 0.8 - 0.2]], 0.07, { q: 0.6, radial: 6, tip: 0.4 }));
      // the axle's block, and the lower socket block beside it, plated on the sides that show
      for (const [x, y, z, ry0, h] of [[-1.5, 0.5, -1, -Math.PI / 2, 0.84], [-1, 0.5, -0.5, 0, 0.84], [-1, 0.8, -1.5, Math.PI, 0.3], [-1.5, 0.31, -2, -Math.PI / 2, 0.56], [-1, 0.31, -2.5, Math.PI, 0.56]]) {
        const p = plateX(0.86, h, { q: 0.45, th: 0.035, bevel: 0.07, seams: [1, 2], dome: 0.04 });
        if (p.studs) p.studs.dispose();
        chitin.push(p.plate.rotateY(ry0).translate(x, y, z));
      }
      chitin.push(carapace([[-1.22, 0.6, -1.5], [-1.24, 0.72, -1.95], [-1.22, 0.62, -2.5]], 0.27, { q: 0.6, n: 4 }));
      chitin.push(carapace([[-1.1, 1.0, -1.0], [-1.12, 1.14, -1.25], [-1.12, 1.2, -1.6]], 0.17, { q: 0.6, n: 4 }));
      // the shaft's clamps, hung from the ribs
      for (const x of [1.5, 4.5]) bone.push(boneClamp([[x - 0.3, SH[0], SH[1]], [x + 0.3, SH[0], SH[1]]], 0.5, 0.085, { q: 0.45, to: [x, 2.84, -1.8] }));
    }
    const base = { bone, chitin, glow };
    if (!far) base.sinew = sinew;
    if (far) { bone.push(sweep([[GX, SH[0], SH[1]], [SHAFT_X, SH[0], SH[1]]], 0.065, { radial: 4, nseg: 1 })); delete base.glow; }
    for (const k in base) base[k] = [(k === 'glow' ? merge : mergeX)(base[k]).applyMatrix4(M_ROW)];
    return { base };
  },

  build(D, dev, v) {
    const S = D.S, g = S.g;
    shapes(g);
    v.row = new THREE.Group(); v.row.position.set(1, 0, -1); v.row.rotation.y = Math.PI / 2; v.grp.add(v.row);
    const near = D._nearGroup(v, v.row);
    v.pads = D._inst(g.stepPad, S.m.chitin, dev.u, N, v.row); D._farGeo(v, v.pads, g.stepPadFar);
    v.lips = D._inst(g.stepLip, S.m.bone, dev.u, N, near);
    v.lightC = setHex(new THREE.Color(), '#a8ffc0'); v.lightHex = '';
    v.lightU = { uColor: v.lightC, uI: 0.99 }; v.lights = D._inst(g.stepLight, S.m.glow, v.lightU, N, near, true);
    v.railC = setHex(new THREE.Color(), '#d8c8a0'); v.railHex = '';
    v.railU = { uColor: v.railC, uI: 0.01 }; v.rail = D._mesh(g.stepInlay, S.m.glow, v.railU, near);
    v.ring = D._mesh(g.stepRing, S.m.bone, dev.u, near); v.ring.position.set(GX, AY, AZ);
    v.idler = D._mesh(g.stepIdler, S.m.bone, dev.u, near); v.idler.position.set(GX, IDL[0], IDL[1]);
    v.shaft = D._mesh(g.stepShaft, S.m.bone, dev.u, near); v.shaft.position.set(GX, SH[0], SH[1]);
    v.wheels = [v.ring, v.idler, v.shaft]; v.turns = new Float64Array(3);
    for (const m of v.wheels) { m.updateMatrix(); m.matrixAutoUpdate = false; }
    v.wedge = D._mesh(g.stepWedge, S.m.bone, dev.u, near); v.wedge.visible = false;
    v.a = new Float64Array(N); v.n = new Float64Array(N); v.w = new Float64Array(N); v.li = new Float64Array(N);
    for (let i = 0; i < N; i++) { v.a[i] = ((dev.seed % 97) * 0.13 + i * 0.37) % 1 * PITCH; v.w[i] = 0.01; }
    v.s = new Float64Array(5);                          // [speed, metres of lip run, wedge, kick, how much of it climbs]
    v.steps = 0; v.heard = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, jam = c01(st.jam), stall = num(st.stall) | 0;
    // live: 1 running, 0 switched off or without power (no `on` in the tile yet: it runs); every motor and light goes by it
    const live = st.on !== false ? c01(dev.pw * 5) : 0, lit = (0.25 + 0.75 * live) * dev.glowK;
    v.gdv.uI += glowStep(0.8 * lit - v.gdv.uI);
    const want = jam > 0.5 ? 0 : num(st.w) * live;
    s[0] += (want - s[0]) * (1 - Math.exp(-dt * (jam > 0.5 ? 2.2 : 1.6)));        // (a wedged drum comes to rest in two seconds: never a jerk)
    s[2] += (jam - s[2]) * (1 - Math.exp(-dt * 6));
    s[3] *= Math.exp(-dt * 3);
    const v0 = PACE / W_HIVE;                                                 // m/s of the lips for a unit of st.w
    s[1] += s[0] * v0 * dt;
    if (s[1] > 1000) s[1] -= 1000;
    if (dev.cfg.drum !== v.lightHex) { v.lightHex = dev.cfg.drum; setHex(v.lightC, v.lightHex, '#a8ffc0'); }
    if (dev.cfg.rail !== v.railHex) { v.railHex = dev.cfg.rail; setHex(v.railC, v.railHex, '#d8c8a0'); }
    // the six segments: slot i stands at x = 5 - i of the row
    const M = D._m, C = D._col, occ = dev.occ;
    const shake = s[3] * 0.012 * Math.sin(f.t * 37);
    let act = 0;
    for (let i = 0; i < N; i++) {
      const on = occ[i] && !((stall >> i) & 1) ? 1 : 0;
      v.w[i] += (on * s[0] - v.w[i]) * (1 - Math.exp(-dt * 3.5));
      const da = v.w[i] * v0 / R * dt;
      v.a[i] += da;
      if (v.a[i] >= PITCH) { v.a[i] -= PITCH; v.n[i] = (v.n[i] + 1) % 2; if (f.full) v.steps++; }
      const go = v.w[i] / W_HIVE;
      act += go;
      // a turn about x written out: the lips come DOWN on her side (the angle from her side over the top shrinks)
      const a = v.a[i] + shake, c = Math.cos(a), sn = Math.sin(a), e = M.elements;
      e[0] = 1; e[1] = 0; e[2] = 0; e[3] = 0; e[4] = 0; e[5] = c; e[6] = sn; e[7] = 0; e[8] = 0; e[9] = -sn; e[10] = c; e[11] = 0;
      e[12] = N - 1 - i; e[13] = AY; e[14] = AZ; e[15] = 1;
      v.pads.setMatrixAt(i, M);
      if (!f.full) continue;
      v.lips.setMatrixAt(i, M); v.lights.setMatrixAt(i, M);
      const L = (occ[i] ? 0.22 + 0.6 * go : 0.08) * lit;
      v.li[i] += glowStep(L - v.li[i]);
      C.r = C.g = C.b = v.li[i];
      v.lights.setColorAt(i, C);
    }
    v.pads.instanceMatrix.needsUpdate = true;
    act /= N;
    s[4] += (act - s[4]) * (1 - Math.exp(-dt * 2));
    if (!f.full) return;
    v.lips.instanceMatrix.needsUpdate = true; v.lights.instanceMatrix.needsUpdate = true; v.lights.instanceColor.needsUpdate = true;
    v.railU.uI += glowStep(0.4 * lit - v.railU.uI);
    v.lightU.uI += glowStep(0.25 + 0.75 * live - v.lightU.uI);
    // the wheels: one speed of tooth for all three, each about its own axle
    const run = s[1], back = s[2] * 0.02 * Math.sin(f.t * 29) * Math.min(1, s[0] * 4);
    v.turns[0] = (run / RING) % (TAU / RT) + back; v.turns[1] = back - (run / IR) % TAU; v.turns[2] = (run / SR) % TAU;
    for (let i = 0; i < 3; i++) {                            // (their matrices written: a rotation's setter boxes its number)
      const a = v.turns[i], e = v.wheels[i].matrix.elements;
      e[5] = e[10] = Math.cos(a); e[6] = Math.sin(a); e[9] = -e[6];
      v.wheels[i].matrixWorldNeedsUpdate = true;
    }
    // the wedge: driven down between ring and idler (it is there while the drum is jammed)
    v.wedge.visible = s[2] > 0.03;
    if (v.wedge.visible) { v.wedge.position.set(GX, 1.296 + 0.25 * (1 - s[2]), -1.528 + 0.436 * (1 - s[2])); v.wedge.rotation.x = 1.05; }
  },

  // her pace, and which step is under which foot: 0..1 as the step her left foot is on sinks from the next one's height to the floor's,
  // 1..2 for her right (EASE: person.js follows a pose about 0.08 s late, so she is told that much ahead)
  hx(D, dev, v, s, out) {
    const go = v && v.w ? PACE * v.w[s] / W_HIVE : 0;
    out.sp = go; out.ph = v && v.w ? v.n[s] + v.a[s] / PITCH + EASE * go / (R * PITCH) : 0;
  },

  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_jam') v.s[3] = 1; },
};
export default KIND;

// its voice: the shaft's rumble under everything, and a paddle's knock as each step sinks past the lip (three a second at most)
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 45; o2.type = 'triangle'; o2.frequency.value = 67.6; lp.type = 'lowpass'; lp.frequency.value = 120;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, lp, gain] };
  }
  const w = v && v.s ? c01(v.s[0] / W_HIVE) : 0;
  dev.snd.gain.gain.setTargetAtTime(0.06 * k * w, c.currentTime, 0.3);
  if (!v || v.steps === v.heard) return;
  if (f.t - (v.clunkT || -1) < 0.34) return;
  v.heard = v.steps; v.clunkT = f.t;
  const e = au.vol.effects;
  if (e > 0.01) au._burst(170 + (v.steps % 5) * 23, 0.09, 0.16 * k * num(dev.cfg.clunk, 0.6) / e, 3);
}

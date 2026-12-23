// kind_drover.js - the Drover's Ring: a harvestman of bone hanging in the only daylight below ground, holding six women by the
// wrist. Three spines come down out of the vault round the light shaft and meet in a socket; a ball turns in it like a shoulder;
// six bent legs swing from the ball, their knees higher than the hub; from each tip a soft cord goes down to a padded cuff on a
// walking woman's sleeve. Two kerbs of worn chitin keep the track; who sits, sits on the inner one, facing the light.
//
// WHAT EACH PART SHOWS: the legs' turning - st.w, st.a; their knees' small flex - the walkers' steps; a leg swung up - its woman
// sits (st.sat), it has let go of the ball; a cord's sag - how hard it draws; the padded bar let down - st.sup; the leg that
// jerks back - st.slip; the grooves' glow - the drive (green: the hive's; amber: jammed; dim: no power or no torque); the
// webs' breath - it is driven; the shaft of light and its motes - the real sky.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, pathArc, pathCatenary, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone, spineColumn, carapace,
  plateX, plates, sac, knuckles, boneClamp } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, metres; the origin is the floor under the hub, y up; the console stands at local z +6.5
export const R = 4.0, SIT_R = 3.2, SEAT_H = 0.34;  // the track's middle, the inner kerb and its top (dev_drover.py, pose_drover.js)
const HUB = 7.0, ROOT = 0.42;                      // the ball's middle; how far out of it a leg is rooted
const KNEE_Y = 1.25, KNEE_Z = -1.85, TIP_DY = -3.75, TIP_DZ = -1.73, KNEE = [0, KNEE_Y, KNEE_Z], TIP = [0, TIP_DY, TIP_DZ];      // a leg's knee from its root, its tip from the knee (tip at r 4.0, y 4.5)
const LIMB = 3.38, AHEAD = 0.42;                   // the third limb: its length, how far before her it hangs
const SPINES = [0.5, 0.5 + TAU / 3, 0.5 + 2 * TAU / 3];
const AMBER = '#ffb347', GREEN = '#9fe8b0', DAY = '#fff6e0';
const STEP = 0.75;                                 // strides a metre (the panel's Hz)

const spine = (a) => [[2.35, 10.0], [2.15, 9.4], [1.45, 8.95], [0.8, 8.5], [0.5, 7.92]].map(([r, y], i) => [Math.sin(a + i * 0.09) * r, y, -Math.cos(a + i * 0.09) * r]);
const ring = (r, y, n = 48, a0 = 0, a1 = TAU) => pathArc([0, y, 0], r, a0, a1, n);
const key = (g, k) => { const n = g.attributes.position.count, a = g.attributes.aK; if (a) a.array.fill(k); else g.setAttribute('aK', new THREE.BufferAttribute(new Float32Array(n).fill(k), 1)); return g; };

// ---- the legs: one skinned body of 19 pieces - 3 to a leg (thigh, shank, third limb) and the ball. Each piece is modelled about
// its own joint, a leg lying in the plane x = 0 toward -z (the way it goes is +x)
const BALL = 18;
export function legs(q) {
  const far = q < 0.7, bone = [], chitin = [];
  for (let i = 0; i < 6; i++) {
    const T = i * 3, S = T + 1, L = T + 2, s = 10 + i * 7, B = (g, k) => bone.push(key(g, k)), C = (g, k) => chitin.push(key(g, k));
    const th = [[0, 0, 0], [0.02, 0.55, -0.62], [0, 1.06, -1.28], KNEE], sh = [[0, 0, 0], [-0.03, -0.55, -0.62], [0.02, -1.75, -1.18], [0, -2.95, -1.55], TIP];
    if (far) {
      B(sweep(th, (t) => 0.14 - 0.05 * t, { radial: 5, nseg: 4, q: 1 }), T); B(boneKnot(KNEE, 0.2, { q: 0.35, seed: s }), T);
      C(sweep(sh, (t) => 0.105 - 0.075 * t, { radial: 5, nseg: 6, q: 1 }), S);
      B(sweep([[0, 0, 0], [0, -LIMB, 0]], 0.03, { radial: 3, nseg: 1, q: 1 }), L);
      continue;
    }
    // the thigh: a bone, crested, its muscle a dark sheath under it, bound at both ends
    B(longBone(th[0], th[3], { q: 0.6, r: 0.085, ends: 1.65, crest: 0.3, bow: 0.035, seed: s }), T);
    C(carapace([[0, 0.12, -0.05], [0, 0.72, -0.74], [0, 1.24, -1.5]], (t) => 0.125 - 0.035 * t, { q: 0.45, n: 4, flare: 0.22, keel: 0.3 }), T);
    C(tendonWrap(th, 0.78, 0.92, 0.1, { q: 0.45, turns: 2, a0: i }), T);
    // the knee: a knot in a cup of scale, a spur behind it
    B(boneKnot(KNEE, 0.17, { q: 0.6, seed: s + 1 }), T);
    B(ribBand([KNEE, [0, KNEE[1] + 0.3, KNEE[2] - 0.06], [0, KNEE[1] + 0.52, KNEE[2] + 0.16]], 0.05, { q: 0.5, tip: 0.2 }), T);
    // the shank: ribbed chitin, a keel of bone let into its back, down to a claw
    C(sweep(sh.slice(0, 4), (t) => (0.108 - 0.052 * t) * (1 + 0.16 * Math.pow(Math.abs(Math.sin(t * Math.PI * 8.5)), 0.5)), { radial: 6, nseg: 26, cap: true, q: 1 }), S);
    B(ribBand([[0, 0.06, -0.12], [-0.02, -0.52, -0.74], [0.02, -1.74, -1.27], [0, -3.0, -1.6], TIP], 0.05, { q: 0.5, tip: 0.25, keel: 0.5 }), S);
    for (let k = 0; k < 4; k++) {                  // short hooked spines down the shank's outer side, no two alike
      const t = 0.2 + k * 0.2, y = -3.4 * t, z = -0.3 - 1.35 * Math.pow(t, 0.6);
      B(ribBand([[0, y, z], [0, y - 0.03, z - 0.16 - 0.03 * (k % 2)], [0, y - 0.2, z - 0.2]], 0.022, { q: 0.4, tip: 0.1 }), S);
    }
    B(boneKnot(TIP, 0.075, { q: 0.45, seed: s + 3 }), S);
    // the third limb, a feeler folded up along the shank; let down it hangs before her and carries the padded bar
    C(sweep([[0, 0, 0], [0.02, -LIMB * 0.5, 0.02], [0, -LIMB, 0]], (t) => 0.034 - 0.012 * t, { radial: 5, nseg: 7, cap: true, q: 1 }), L);
    B(boneKnot([0, -LIMB * 0.5, 0.01], 0.05, { q: 0.4, seed: s + 4 }), L);
    C(sweep([[0, -LIMB, -0.33], [-0.03, -LIMB - 0.01, 0], [0, -LIMB, 0.33]], (t) => 0.052 - 0.014 * Math.pow(2 * t - 1, 4), { radial: 8, nseg: 8, cap: true, q: 1 }), L);
    for (const z of [-0.34, 0.34]) B(boneKnot([0, -LIMB, z], 0.05, { q: 0.4, seed: s + 5 }), L);
  }
  // the ball: a shoulder's head, a plate of scale over the root of each leg, and a long spine hanging from it to a point
  bone.push(key(sac({ r: [0.5, 0.46, 0.5], c: [0, 0, 0], stalk: 0, lobes: [[1.6, 0.4, 0.05, 0.4], [1.4, 2.6, 0.06, 0.5], [1.7, 4.4, 0.05, 0.4]], seg: 16, ring: 11, q: far ? 0.45 : 0.8 }), BALL));
  for (let i = 0; i < 6; i++) {
    const a = i / 6 * TAU, s = Math.sin(a), c = -Math.cos(a);
    if (!far) for (let k = 0; k < 2; k++) chitin.push(key(sweep([[s * 0.34, 0.24 - k * 0.42, c * 0.34], [s * 0.54, 0.12 - k * 0.2, c * 0.54], [s * 0.62, 0.02 - k * 0.04, c * 0.62]], (t) => 0.15 - 0.06 * t, { radial: 6, nseg: 3, cap: true, q: 1 }), BALL));
  }
  const tail = [[0, -0.36, 0], [0.05, -0.85, 0.03], [-0.04, -1.4, 0.02], [0, -2.1, 0]];
  bone.push(key(far ? sweep(tail, (t) => 0.13 - 0.12 * t, { radial: 4, nseg: 4, q: 1 }) : spineColumn(tail, { q: 0.45, pitch: 0.24, scale: (t) => 1.15 - 0.95 * t, vert: { r: 0.1, proc: 0.2, trans: 0.12 } }).bone, BALL));
  const out = { bone: mergeX(bone), chitin: mergeX(chitin) };
  return out;
}

function shapes(g) {
  if (g.drovLegs) return;
  const n = legs(1), f = legs(0.45);
  g.drovLegs = n.bone; g.drovLegsC = n.chitin; g.drovLegsF = f.bone; g.drovLegsCF = f.chitin;
  g.drovWeb = mergeX([0, 1, 2].map((i) => webbing(spine(SPINES[i]), spine(SPINES[(i + 1) % 3]), { q: 0.7, nu: 10, nv: 6, sag: 0.3, sagDir: [0, 1, 0], ties: 4, aK: i })));
  // the shaft of light: two crossed sheets and the pool it makes on the floor
  const a = new THREE.PlaneGeometry(2.6, 12), b = a.clone().rotateY(Math.PI / 2), c = new THREE.PlaneGeometry(5.6, 5.6).rotateX(-Math.PI / 2);
  a.translate(0, 5.4, 0); b.translate(0, 5.4, 0); c.translate(0, 0.07, 0);
  g.drovLight = mergeX([a, b, c]);
  g.drovCuff = mergeX([latheX([[0.052, -0.045], [0.066, -0.035], [0.072, -0.012], [0.064, 0], [0.072, 0.012], [0.066, 0.035], [0.052, 0.045]], { seg: 9 })]);
}

// ---- where the arms are: the boom's angle runs on from the last push by its speed, and is drawn toward each new push over a
// second; a slot walks at A + s * 60 degrees, or keeps its place on the kerb (st.rest) while its woman sits
const wrap = (a) => { a = (a + Math.PI) % TAU; return a < 0 ? a + Math.PI : a - Math.PI; };
const restOf = (dev, s) => { const r = dev.st.rest; return Array.isArray(r) && Number.isFinite(r[s]) ? r[s] : -1; };
const HANG = Math.atan2(AHEAD, LIMB), WRIST = -4.6, FOLD = Math.PI - 0.42;           // (a sleeve's end in the elbow's frame, her skin pixels)
// a cord's sag in steps, boxed once: a computed number handed to a call would be a new object every frame
const SAGS = [null]; for (let i = 0; i <= 64; i++) SAGS.push(0.02 + i * 0.004);

const KIND = {
  tier: 'hero',
  at: [0, 3.2, 0],
  far: true,
  origin: [-0.5, HUB, -0.5],                       // g.ax names the hub's own cell; the ring's middle is that cell's corner (LAYOUT 4.7)
  lod: { build: 90, full: 56, any: 100 }, span: 'well',
  seats: [0, 1, 2, 3, 4, 5].map((i) => { const f = i * TAU / 6; return [R * Math.sin(f), 0.03, -R * Math.cos(f), wrap(-f - Math.PI / 2)]; }),
  pose: 'drover', carried: true,
  standin: { on: 'walk', off: 'watch', mix: [['talk', 0.2], ['watch', 0.1]] },
  demo: { st: { a: 0.35, w: 0.22, sup: 4, sat: 0, jam: 0, slip: 0, rest: [null, null, null, null, null, null] },
    st2: { a: 5.236, w: 0.17, sup: 2, sat: 4, jam: 0, slip: 1, rest: [null, null, 0.62, null, null, null] }, occ: 6 },
  reads: ['a', 'w', 'sup', 'sat', 'jam', 'slip', 'rest'],
  budget: { draws: 11, drawsFar: 4, tris: 30000 },
  view: [4.7, 16.5, 0.1, 0.5, 2.5], detail: [0.2, 1.5, -3.8, 3.6, 0.9, 0.12], cam: [13, 3.4, -0.1],
  beacons: [[0, HUB, 0, 1.2, 'glow'], [0, 8.6, 0, 2.5, DAY, (d) => (d.sm.day || 0) * 0.9]],
  pick: [[-0.75, 6.3, -0.75, 0.75, 8.2, 0.75], [-1.0, 0, 6.0, 0.0, 1.3, 7.0]],
  service: { unjam: ['lever', [0.62, 1.25, 5.9]], restart: ['lever', [0.62, 1.25, 5.9]], _: ['guide', [0.5, 1.1, 5.3]] },
  sound: { r: 22, fn: 'drover' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], glow = [];
    // the three spines, from their feet in the vault down to the socket
    SPINES.forEach((a, i) => {
      const p = spine(a);
      if (far) bone.push(sweep(p, (t) => 0.17 - 0.05 * t, { radial: 4, nseg: 5, q: 1 }));
      else {
        const s = spineColumn(p, { q: 0.5, pitch: 0.38, scale: (t) => 1.6 - 0.4 * t, vert: { r: 0.12, proc: 0.24, trans: 0.12 }, back: [0, 1, 0] });
        bone.push(s.bone); chitin.push(s.discs);
        chitin.push(sweep(p.map((v) => [v[0] * 0.95, v[1] - 0.09, v[2] * 0.95]), 0.05, { radial: 5, nseg: 9, q: 1 }));
        bone.push(rootFlare([p[0][0], p[0][1] + 0.06, p[0][2]], [0, -1, 0], 0.17, { q: 0.75, seed: 5 + i, spread: 2.4, h: 0.4, roots: 4 }));
      }
    });
    // the socket: a cup of bone over the ball, lips of scale round its rim, a seam between it and the ball
    bone.push(latheX([[0.02, 8.02], [0.3, 7.98], [0.52, 7.82], [0.68, 7.52], [0.72, 7.24], [0.64, 7.2], [0.58, 7.4], [0.4, 7.62], [0.02, 7.7]], { seg: far ? 10 : 26, q: 1 }));
    if (!far) {
      chitin.push(plates(ring(0.7, 7.3, 24), { closed: true, n: 14, w: 0.36, len: 0.3, curl: 0.5, q: 0.6, up: [0, 1, 0] }));
      bone.push(knuckles(ring(0.7, 7.2, 24), { closed: true, r: 0.06, pitch: 0.2, q: 0.45, seed: 4 }));
      glow.push(sweep(ring(0.605, 7.21, 30), 0.014, { closed: true, radial: 3, nseg: 30, q: 1 }));
      glow.push(sweep([[0, 6.62, 0], [0.05, 6.15, 0.03], [-0.04, 5.6, 0.02], [0, 4.86, 0]], (t) => 0.03 * (1 - t) + 0.008, { radial: 4, nseg: 7, cap: true, q: 1 }));      // (the pin: a wick of light inside the hanging spine)
    }
    // the inner kerb: a low bench of bone under a hide of scale - it is what they sit on
    bone.push(sweep(ring(SIT_R, 0.13), (t) => 0.17 + 0.012 * Math.sin(t * TAU * 12), { closed: true, radial: far ? 4 : 6, nseg: far ? 20 : 60, q: 1 }));
    chitin.push(sweep(ring(SIT_R, 0.255), (t) => 0.095 + 0.006 * Math.sin(t * TAU * 15), { closed: true, radial: far ? 3 : 6, nseg: far ? 20 : 60, q: 1 }));
    // the outer kerb: two arcs, open at the gates north and south
    for (const s of [0, Math.PI]) {
      const arc = ring(4.72, 0.04, 26, s - Math.PI / 2 + 0.24, s + Math.PI / 2 - 0.24);
      chitin.push(far ? sweep(arc, 0.12, { radial: 3, nseg: 12, q: 1 }) : carapace(arc, 0.13, { q: 0.45, n: 14, flare: 0.3, keel: 0.2 }));
      // (each arc ends in a tusk that curls up and out beside the gate)
      if (!far) for (const e of [0, arc.length - 1]) {
        const [x, , z] = arc[e], k = 1 / Math.hypot(x, z), d = x > 0 ? -1 : 1;
        bone.push(sweep([[x - d * 0.35, 0.02, z], [x, 0.12, z * 1.01], [x + d * 0.16, 0.42, z * (1 + 0.16 * k)], [x + d * 0.1, 0.8, z * (1 + 0.42 * k)], [x - d * 0.06, 1.02, z * (1 + 0.8 * k)]], (t) => 0.15 * Math.pow(1 - t, 0.7) * (1 + 0.1 * Math.sin(t * 40)) + 0.006, { radial: 6, nseg: 13, cap: true, q: 1 }));
      }
    }
    if (!far) {
      // the track: plates worn hollow by walking; the floor inside the kerb: ribs running in to a boss under the light
      for (let i = 0; i < 22; i++) {
        const a = i / 22 * TAU;
        chitin.push(plateX(1.1, 1.02, { q: 0.22, th: 0.02, bevel: 0.05, dome: -0.012, seams: [1, 0] }).plate.rotateX(-Math.PI / 2).rotateY((i % 3 - 1) * 0.02).translate(0, 0.004, -R).rotateY(-a));
      }
      for (let i = 0; i < 21; i++) {               // (they wind the way the round goes, every third a short one)
        const a = i / 21 * TAU, k = 0.05 + 0.025 * Math.sin(i * 2.4), end = i % 3 ? 0.55 : 1.7, p = [];
        for (let n = 0; n < 4; n++) { const t = n / 3, rr = 3.1 + (end - 3.1) * t, w = a + 0.95 * t * t * (i % 3 ? 1 : 0.5); p.push([Math.sin(w) * rr, 0.045 + k * Math.sin(Math.PI * t), -Math.cos(w) * rr]); }
        bone.push(ribBand(p, 0.085, { q: 0.45, tip: 0.3, up: [0, 1, 0] }));
      }
      bone.push(boneKnot([0, 0.02, 0], 0.5, { q: 0.75, seed: 71, sy: 0.24 }));
      // the console's own growth: claws over its shoulders, a post, and the tendon that runs up to the ratchet
      const post = [[0.42, 0, 6.0], [0.5, 0.75, 5.98], [0.42, 1.7, 5.9], [0.22, 2.6, 5.55], [0.02, 3.1, 4.95]];
      bone.push(rootFlare([0.42, 0, 6.0], [0, 1, 0], 0.1, { q: 0.75, seed: 41, h: 0.28 }), spineColumn(post, { q: 0.45, pitch: 0.46, scale: (t) => 1.6 - 0.5 * t, vert: { r: 0.085, proc: 0.14 } }).bone);
      chitin.push(sweep(post, (t) => 0.06 - 0.025 * t, { radial: 6, nseg: 10, q: 1 }));
      for (const x of [-1.02, 0.02]) for (const z of [6.18, 6.82]) bone.push(ribBand([[x, 0, z], [x * 1.04 - 0.01, 0.55, z], [x, 1.0, z], [x < -0.5 ? -0.78 : -0.22, 1.09, z]], 0.06, { q: 0.5, tip: 0.35 }));
      const cable = pathCatenary([0.02, 3.1, 4.95], [0.2, 7.5, 0.66], 0.55, 10);
      chitin.push(sweep(cable, 0.026, { radial: 5, nseg: 16, q: 1 }));
      bone.push(boneClamp(post, 0.42, 0.075, { q: 0.6, to: [0.62, 1.25, 5.9] }), longBone([0.62, 1.32, 5.9], [0.66, 0.86, 5.72], { q: 0.6, r: 0.026, seed: 8 }));      // (the pull rod)
      glow.push(sweep([[-0.86, 1.06, 6.16], [-0.5, 1.09, 6.13], [-0.14, 1.06, 6.16]], 0.012, { radial: 4, nseg: 6, q: 1 }));
    }
    const out = { bone, chitin };
    if (glow.length) out.glow = glow;
    return { base: out };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.B = []; for (let i = 0; i < 24; i++) v.B.push(new THREE.Matrix4());
    v.legDv = { uLL: dev.u.uLL, uGlowC: setHex(new THREE.Color(), GREEN), uGlowI: 0, uBones: v.B };
    v.boneDv = { uLL: dev.u.uLL, uGlowC: v.legDv.uGlowC, uGlowI: 0, uBones: v.B };
    const b = D._mesh(S.g.drovLegs, S.m.mv('bone', 'SKIN'), v.boneDv, v.grp), c = D._mesh(S.g.drovLegsC, S.m.mv('chitin', 'SKIN'), v.legDv, v.grp);
    b.frustumCulled = c.frustumCulled = false;
    D._farGeo(v, b, S.g.drovLegsF); D._farGeo(v, c, S.g.drovLegsCF);
    // the webs between the spines
    v.web = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.24, 0.2, 0.15), uAlpha: 0.5, uVeinC: rawCol(0.45, 0.16, 0.1), uVein: 0.75, uInnerC: rawCol(1, 0.93, 0.78), uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0.001, uK: 1.5 });
    D._mesh(S.g.drovWeb, S.m.mv('membF', 'BREATHE'), v.web, near).renderOrder = 9;
    // the light and its motes
    v.lightDv = { uColor: setHex(new THREE.Color(), DAY), uI: 0 };
    D._mesh(S.g.drovLight, S.m.glowSoft, v.lightDv, near).renderOrder = 11;
    v.moteDv = { uColor: setHex(new THREE.Color(), DAY), uI: 0, uSize: 0.035 };
    v.motes = D._points(48, v.moteDv, near, dev.seed); v.motes.position.set(0, 4.2, 0); v.moteS = { on: 1 };
    // the cords, and a cuff over each right sleeve
    v.cord = D._flex(6, 10, 4, S.m.sinew, dev.u, v.att);
    v.cuff = D._inst(S.g.drovCuff, S.m.chitin, dev.u, 6, v.att); v.cuff.renderOrder = 0;
    v.leg = []; for (let i = 0; i < 6; i++) v.leg.push({ sit: 0.001, bar: 0.001, jerk: 0.001, jv: 0.001, f: 0.001 });
    dev.sm.day = 0.001;
    v.s = { a: 0.001, w: 0.001, err: 0.001, step: 0.001, glow: 0.001, amber: 0.001, breath: 0.001, sa: NaN, sw: NaN, slip: -1.5, creak: 0.001 };
    v.M = new THREE.Matrix4(); v.p = new THREE.Vector3(); v.t = new THREE.Vector3(); v.q = new THREE.Quaternion(); v.one = new THREE.Vector3(1, 1, 1);
    v.gC = [setHex(new THREE.Color(), GREEN), setHex(new THREE.Color(), AMBER)]; v.hex = ''; v.quarter = 0; v.heard = 0;
    const st = dev.st; v.s.a = Number.isFinite(st.a) ? st.a + 0 : 0.001; v.s.w = Number.isFinite(st.w) ? st.w + 0 : 0.001;
    for (let i = 0; i < 6; i++) if (restOf(dev, i) >= 0) v.leg[i].sit = 0.999;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, B = v.B, jam = c01(st.jam);
    // 1. the boom: a new push is taken up over a second; between pushes the angle runs on
    const a = Number.isFinite(st.a) ? st.a : 0, w = Number.isFinite(st.w) ? st.w : 0;
    if (a !== s.sa || w !== s.sw) { s.sa = a; s.sw = w; s.err = wrap(a - s.a); }
    s.w += (w - s.w) * (1 - Math.exp(-dt * 3));
    const fix = s.err * Math.min(1, dt * 3);
    s.err -= fix; s.a += s.w * dt + fix;
    if (s.a > TAU) s.a -= TAU; else if (s.a < 0) s.a += TAU;
    s.step += s.w * R * STEP * TAU * dt; if (s.step > TAU) s.step -= TAU;
    // 2. a slip: the ball gives in its socket, so every leg falls back a few degrees together and swings in again
    const slip = st.slip | 0;
    if (s.slip < -1) s.slip = slip;
    else if (slip !== s.slip) {
      s.slip = slip;
      for (let i = 0; i < 6; i++) { v.leg[i].jv -= 0.9; if (f.occ[i] && D.hub && D.hub.kickAt) D.hub.kickAt(dev.pos, i, 'tug'); }
    }
    // 3. the pieces
    const sup = st.sup | 0, flex = 0.05 * Math.min(1, s.w * 5);
    const be = B[BALL].elements, bc = Math.cos(s.a), bs = Math.sin(s.a);
    be[0] = bc; be[2] = bs; be[8] = -bs; be[10] = bc; be[13] = HUB;
    for (let i = 0; i < 6; i++) {
      const L = v.leg[i], e = 1 - Math.exp(-dt * 2.2);
      L.sit += ((restOf(dev, i) >= 0 ? 1 : 0) - L.sit) * e;
      L.bar += (((sup >> i) & 1 ? 1 : 0) * (1 - L.sit) - L.bar) * e;
      L.jv += (-L.jerk * 90 - L.jv * 11) * dt; L.jerk += L.jv * dt;
      L.f = s.a + i * TAU / 6;
      const g = Math.sin(s.step + i * 2.1), lift = 0.17 * L.sit + flex * 0.5 * g, bend = 0.62 * L.sit + flex * g, un = L.bar * L.bar * (3 - 2 * L.bar);
      // a leg bends in one upright plane, turned by its bearing: the three frames written out (a call would box every number)
      const c = Math.cos(L.f + L.jerk), d = -Math.sin(L.f + L.jerk), T = B[i * 3].elements, K = B[i * 3 + 1].elements, H = B[i * 3 + 2].elements;
      let cb = Math.cos(lift), sb = Math.sin(lift);
      T[0] = c; T[1] = 0; T[2] = -d; T[4] = d * sb; T[5] = cb; T[6] = c * sb; T[8] = d * cb; T[9] = -sb; T[10] = c * cb;
      T[12] = -d * ROOT; T[13] = HUB; T[14] = -c * ROOT;
      const ky = HUB + KNEE_Y * cb - KNEE_Z * sb, kz = -ROOT + KNEE_Y * sb + KNEE_Z * cb;
      cb = Math.cos(lift + bend); sb = Math.sin(lift + bend);
      K[0] = c; K[1] = 0; K[2] = -d; K[4] = d * sb; K[5] = cb; K[6] = c * sb; K[8] = d * cb; K[9] = -sb; K[10] = c * cb;
      K[12] = d * kz; K[13] = ky; K[14] = c * kz;
      const ty = ky + TIP_DY * cb - TIP_DZ * sb, tz = kz + TIP_DY * sb + TIP_DZ * cb;
      // (the third limb folded lies up along the shank; let down it hangs plumb, a little before her: +x is the way she goes)
      const fold = (lift + bend - FOLD) * (1 - un), ch = Math.cos(HANG * un), sh = Math.sin(HANG * un); cb = Math.cos(fold); sb = Math.sin(fold);
      H[0] = ch * c + sh * d * sb; H[1] = sh * cb; H[2] = -ch * d + sh * c * sb;
      H[4] = -sh * c + ch * d * sb; H[5] = ch * cb; H[6] = sh * d + ch * c * sb; H[8] = d * cb; H[9] = -sb; H[10] = c * cb;
      H[12] = d * tz; H[13] = ty; H[14] = c * tz;
    }
    // 4. the light: the hive's own (its colour from the Looks), amber while jammed; the webs breathe while it is driven
    const run = Math.min(1, s.w * 6), hex = dev.cfg && dev.cfg.arms ? dev.cfg.arms : GREEN;
    if (hex !== v.hex) { v.hex = hex; setHex(v.gC[0], hex); }
    s.amber += (jam - s.amber) * (1 - Math.exp(-dt * 1.5));
    const G = v.legDv.uGlowC, g0 = v.gC[0], g1 = v.gC[1], am = s.amber;
    G.r = g0.r + (g1.r - g0.r) * am; G.g = g0.g + (g1.g - g0.g) * am; G.b = g0.b + (g1.b - g0.b) * am;
    v.legDv.uGlowI += glowStep((0.12 + 0.38 * run + 0.25 * jam) * dev.glowK - v.legDv.uGlowI);
    v.boneDv.uGlowI += glowStep((0.05 + 0.1 * run) * dev.glowK - v.boneDv.uGlowI);
    pulseStep(dev, 0.2, f);
    s.breath += ((0.012 + 0.035 * run) * (1 - jam) - s.breath) * (1 - Math.exp(-dt));
    v.web.uPh = dev.ph; v.web.uAmp = s.breath;
    // 5. the sky
    const day = c01((D.U.uDaylight.value - 0.12) * 1.3), hz = dev.cfg && Number.isFinite(dev.cfg.haze) ? c01(dev.cfg.haze) : 0.4;
    dev.sm.day = day;
    v.web.uInner += glowStep(0.35 * day - v.web.uInner);
    v.lightDv.uI += glowStep(day * (0.14 + 0.34 * hz) * dev.look.hazeK - v.lightDv.uI);
    v.moteDv.uI += glowStep((day > 0.3 ? 0.85 * day : 0) * Math.min(1.4, dev.look.sparksK) - v.moteDv.uI);
    if (!f.full) return;
    v.moteS.on = 0.4 + 0.6 * run;
    D._stepCloud(v.motes, f, 0.95, 4.0, v.moteS);
    const qu = Math.floor(s.a / TAU * 4); if (qu !== v.quarter) { v.quarter = qu; s.creak += 1; }
    // 6. the cords: from each tip to her sleeve; nobody there: a short end hangs
    let cuffs = 0;
    for (let i = 0; i < 6; i++) {
      const L = v.leg[i], m = D._model(f.occ[i]), tip = v.t, H = B[i * 3 + 2].elements;
      tip.x = H[12]; tip.y = H[13]; tip.z = H[14];
      D._toWorld(dev, tip);
      if (m && m.j.elbowR && L.sit < 0.5) {
        m.j.elbowR.localToWorld(v.p.set(0, WRIST, 0));
        D._worldQuat(m.j.elbowR, v.q); v.M.compose(v.p, v.q, v.one); v.cuff.setMatrixAt(cuffs++, v.M);
        v.cord.set(i, tip, v.p, SAGS[1 + Math.max(0, Math.min(64, Math.round((0.08 + 0.16 * (1 - run) - 0.8 * Math.abs(L.jerk)) * 250)))], 0.016);
      } else { v.p.copy(tip); v.p.y -= 0.9; v.cord.set(i, tip, v.p, 0.02, 0.016); }
    }
    v.cord.commit();
    v.cuff.count = cuffs; v.cuff.instanceMatrix.needsUpdate = true;
  },

  // where a slot's woman is this frame (world), from the floor: on the track under her arm, or on the kerb where she sat down
  slotFrame(D, dev, slot, out) {
    const v = dev.vis, L = v && v.leg ? v.leg[slot] : null, st = dev.st;
    const f = L ? v.s.a + slot * TAU / 6 : (Number.isFinite(st.a) ? st.a : 0) + slot * TAU / 6, r0 = restOf(dev, slot), k = L ? L.sit : r0 >= 0 ? 1 : 0;
    const e = k * k * (3 - 2 * k), g = r0 >= 0 ? f + wrap(r0 - f) * Math.min(1, k * 6) : f, r = R + (SIT_R - R) * e;
    out.p.x = r * Math.sin(g); out.p.y = 0.03; out.p.z = -r * Math.cos(g);
    D._toWorld(dev, out.p);
    out.yaw = wrap(dev.yaw - g - Math.PI / 2 - Math.PI / 2 * e);
    return out;
  },

  // the daylight that comes down the shaft lights the machine from its middle; at night only the pin's own faint light does
  lamp(D, dev, o) {
    const day = dev.sm.day || 0;
    o.x = dev.ox; o.y = dev.oy + 5.6; o.z = dev.oz;
    o.want = 0.2 * dev.glowK + 0.75 * day; o.col = day > 0.12 ? dev.vis.lightDv.uColor : dev.vis.legDv.uGlowC;
  },

  hx(D, dev, v, s, out, f) {
    const L = v.leg[s];
    if (!L) return;
    out.sat = L.sit; out.sup = L.bar;
    out.sp = L.sit > 0.5 ? 0.001 : v.s.w * R;
  },

  onFx(D, dev, v, m) {
    if (v && m.kind === 'hollow_jam') for (let i = 0; i < 6; i++) v.leg[i].jv -= 0.8;
  },
};
export default KIND;

// its voice: a low groan of bone at every quarter turn, the cords' faint whistle while it goes
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter(), wg = c.createGain(), w = c.createOscillator();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 27 + dev.seed % 4; lp.type = 'lowpass'; lp.frequency.value = 110;
    wg.gain.value = 0; w.type = 'sine'; w.frequency.value = 610 + dev.seed % 40;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); w.connect(wg); wg.connect(au.master); o.start(); w.start();
    dev.snd = { gain, wg, nodes: [o, lp, gain, w, wg] };
  }
  const run = v ? Math.min(1, v.s.w * 5) : 0;
  dev.snd.gain.gain.setTargetAtTime(0.045 * k * run, c.currentTime, 0.4);
  dev.snd.wg.gain.setTargetAtTime(0.0025 * k * run * (0.6 + 0.4 * Math.sin(f.t * 0.7)), c.currentTime, 0.3);
  if (v && v.quarter !== v.heard) { v.heard = v.quarter; const e = au.vol.effects; if (e > 0.01) au._burst(170, 0.35, 0.09 * k / e, 5); }
}

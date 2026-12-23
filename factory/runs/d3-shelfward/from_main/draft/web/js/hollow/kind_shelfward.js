// kind_shelfward.js - the Shelf Ward Tier: a ribcage laid on its side along the wall. Eleven vertebral piers root in the floor and
// send two ribs each over the dark mouths between them; one feed vessel runs through them all under the lintels; at the free end a
// mainspring coils in its housing, wired by a tendon to the sprung floors.
// WHAT EACH PART SHOWS: grilles - st.g (jammed ones lean: st.jam); lintel glyphs - st.clue; the vessel's swelling - st.sp; the coil's
// band - st.w (dark: st.bled); floor lamps - st.lamp and the deck's power.
// DRAFT of the first builder (never built, never seen): run devkit/demo/client/check.mjs on it before anything else. Niches stand 2 m
// apart (the generator), walls between them 1 m wide; everything visible lies in y 0..2 and z > -0.72.
import * as THREE from 'three';
import { c01, sweep, latheX, pathArc, rootFlare, boneKnot, boneClamp, tendonWrap, ribBand, longBone, ribTube, spineColumn, box } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';

const N = 10, PITCH = 2, X0 = -8, FRONT = -0.5, BACK = 1.5, RISE = 1.9;      // m (niche i's middle at X0 + 2 i)
const LIFT_S = 1.5, SWELL_S = 6, SWELL_EVERY = 20;                              // s
const nx = (i) => X0 + i * PITCH;
const VESSEL = [];                                                             // the feed vessel's line, sagging between the piers
for (let i = -1; i <= N; i++) { VESSEL.push([nx(i) + 1, 1.86, -0.56]); if (i < N) VESSEL.push([nx(i) + 2, 1.79, -0.55]); }
const COIL = [nx(N - 1) + 1.0, 0.95, -0.55];                                    // the mainspring's middle

// shapes a shader animates, or drawn many times: made once for all tiers, in D.S.g
function shapes(g) {
  if (g.shelfGrille) return;
  const bars = [];
  for (let k = 0; k < 7; k++) { const x = -0.42 + k * 0.14; bars.push(sweep([[x, 0, 0], [x + 0.004, 0.95, -0.015], [x, 1.9, 0]], (t) => 0.017 + 0.006 * Math.abs(Math.sin(t * 9.4)), { radial: 4, segs: 5 })); }
  for (const y of [0.08, 0.95, 1.8]) bars.push(sweep([[-0.46, y, 0.02], [0, y + 0.02, 0.035], [0.46, y, 0.02]], 0.022, { radial: 4, segs: 4 }));
  g.shelfGrille = bars.length === 1 ? bars[0] : mergeAll(bars);
  g.shelfVessel = ribTube(VESSEL, 0.05, { q: 0.55 });                          // (aT along, aW all round: flesh+PERI swells it)
  g.shelfCoil = coil(1); g.shelfBand = sweep(pathArc([0, 0, 0], 0.34, 0, TAU * 0.82, 26, 'z'), 0.012, { radial: 3, segs: 26 });
}
function mergeAll(list) {                                                      // (positions, normals, uvs only: static bars need no channels)
  const n = list.reduce((s, g) => s + (g.index ? g.toNonIndexed() : g).attributes.position.count, 0), out = new THREE.BufferGeometry();
  for (const [k, w] of [['position', 3], ['normal', 3], ['uv', 2]]) {
    const a = new Float32Array(n * w); let o = 0;
    for (const g of list) { const s = (g.index ? g.toNonIndexed() : g).attributes[k]; a.set(s.array.subarray(0, s.count * w), o); o += s.count * w; }
    out.setAttribute(k, new THREE.BufferAttribute(a, w));
  }
  return out;
}
function coil() {                                                              // a flat spiral spring standing in the wall's plane
  const p = []; for (let i = 0; i <= 60; i++) { const a = i / 60 * TAU * 3.2, r = 0.09 + 0.24 * i / 60; p.push([Math.cos(a) * r, Math.sin(a) * r, 0.02 * Math.sin(a * 2)]); }
  return sweep(p, (t) => 0.026 - 0.008 * t, { radial: 5, segs: 60 });
}

const KIND = {
  tier: 'row', at: [1, 1.0, 0.2], origin: [1, 0.06, 0.5], span: [19.5, 2, 2], far: true, batch: true,
  low: true,                                                                   // TODO the word KIND v2 uses for a low device (client_arch 6.1)
  seats: Array.from({ length: N }, (_, i) => seat(nx(i), 0.06, 0.5)), pose: 'shelfward',
  lod: { build: 72, full: 40, any: 80, crowd: 14 }, budget: { draws: 5, drawsFar: 2, tris: 8000 },
  reads: ['g', 'w', 'sp', 'lamp', 'dq', 'bled', 'jam'],
  standin: { on: 'watch', off: 'watch', night: 'doze', mix: [['despair', 0.12], ['talk', 0.12], ['call', 0.04], ['endure', 0.2], ['listen', 0.1]] },
  demo: { st: { g: 0, w: 0.6, sp: 1, lamp: 0.75, dq: 0.2, bled: 0, jam: 0, clue: { grille: [1, 4, 2] } },
    st2: { g: 0b0000100100, w: 0.1, sp: 0, lamp: 0.25, dq: 0.8, bled: 1, jam: 0b0000000100, clue: { grille: [1, 4, 2] } }, occ: 7 },
  beacons: [[1, 0.15, -0.3, 3.0, '#ff8a3a', (d) => c01(d.st.lamp) * d.glowK], [1, 1.9, -0.5, 2.0, 'glow']],
  view: [1.2, 11, 0.12, 0.35, 2.7], detail: [1, 1.0, -0.4, 2.2, 0.5, 0.05], cam: [6, 1.4, -0.05],
  pick: [[-9, 0, -0.75, 11, 2, 1.5]],
  service: { bowl: ['put', [0, 1.0, -0.8], 'bowl'], water: ['low', [10.4, 0.25, -0.7], 'canister'], crank: ['lever', [0, 1.85, -0.75]], _: ['probe', [1, 1.0, -0.75], 'wand'] },
  sound: { r: 16, fn: 'shelfward' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], flesh = [], sinew = [], glow = [];
    for (let i = 0; i <= N; i++) {                                              // the piers: nine between the mouths, one at each end
      const x = nx(i) - 1, lean = 0.03 * Math.sin(i * 2.3 + 1), foot = [x, -0.02, -0.58], mid = [x + lean, 0.95, -0.6], top = [x + lean * 2, 1.62, -0.58];
      bone.push(far ? sweep([foot, mid, top], (t) => 0.17 - 0.05 * Math.sin(t * Math.PI), { radial: 5, segs: 4 })
        : spineColumn([foot, mid, top], { q: 0.45, r: 0.13 }).bone);
      if (!far) bone.push(rootFlare([x, 0, -0.58], [0, 1, 0], 0.13, { q: 0.45, seed: i, spread: 1.6, h: 0.22 }));
      for (const s of [-1, 1]) {                                                // its two ribs: over the mouth, down into the neighbour's
        if ((i === 0 && s < 0) || (i === N && s > 0)) continue;
        bone.push(ribBand([top, [x + s * 0.32, 1.93, -0.6], [x + s * 0.72, 1.99, -0.61], [x + s, 1.985, -0.61]], 0.055, { q: far ? q : 0.5, segs: 8, tip: 0.3 }));
      }
      if (i < N && !far) bone.push(boneKnot([nx(i), 1.985, -0.61], 0.055, { q: 0.5, seed: 40 + i }));
      if (!far) chitin.push(box(0.92, 1.9, 0.03, [nx(Math.min(i, N - 1)), 1.0, BACK - 0.02]));                 // the back wall's dark plate
    }
    for (let i = 0; i < N; i++) {                                               // the sprung floors, wired to the spring
      const x = nx(i);
      flesh.push(box(0.9, 0.05, 1.85, [x, 0.035, 0.5]));
      if (!far) for (let k = 0; k < 6; k++) flesh.push(sweep([[x - 0.42, 0.065, -0.25 + k * 0.32], [x, 0.082, -0.23 + k * 0.32], [x + 0.42, 0.065, -0.25 + k * 0.32]], 0.022, { radial: 4, segs: 3 }));   // ribbed quilting
      glow.push(sweep(pathArc([x, 0.075, -0.36], 0.1, 0, TAU, 10), 0.016, { closed: true, radial: 3, segs: 10 }));                            // the lamp under her lip
    }
    sinew.push(sweep([[nx(0) - 0.9, 0.05, -0.66], [nx(4), 0.045, -0.68], [COIL[0], 0.1, -0.66], [COIL[0], COIL[1] - 0.3, COIL[2] - 0.08]], 0.022, { radial: 4, segs: far ? 10 : 24 }));
    if (!far) for (let i = 0; i <= N; i += 2) bone.push(boneClamp(VESSEL, (i * 2 + 0.01) / (VESSEL.length - 1), 0.06, { q: 0.45, seed: i }));
    chitin.push(latheX([[0.4, -0.06], [0.44, 0], [0.4, 0.06], [0.33, 0.05], [0.33, -0.05]], { q: far ? 0.4 : 0.7, seg: 16 }).rotateX(Math.PI / 2).translate(COIL[0], COIL[1], COIL[2]));   // the spring's housing
    if (!far) { bone.push(longBone([COIL[0], COIL[1] + 0.42, COIL[2]], [COIL[0] - 0.05, 1.8, -0.58], { q: 0.5, r: 0.035, seed: 3 })); sinew.push(tendonWrap([[COIL[0], 0.3, -0.62], [COIL[0], 0.6, -0.6]], 0.1, 0.9, 0.05, { q: 0.5, turns: 2 })); }
    return { base: { bone, chitin, flesh, sinew, glow } };
  },

  build(D, dev, v) {
    const S = D.S; shapes(S.g);
    v.grilles = D._inst(S.g.shelfGrille, S.m.chitin, dev.u, N, v.grp);
    v.glyphs = D._inst(S.g.quad, S.m.glyph, v.glyphDv = { uColor: dev.u.uGlowC, uI: 0, uCells: 1, uTw: 0 }, N * 3, D._nearGroup(v, v.grp), true);
    v.vessel = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBT: -1, uBT2: -1, uBA: 0.03, uBW: 0.012 };
    D._mesh(S.g.shelfVessel, S.m.mv('flesh', 'PERI'), v.vessel, v.grp);
    v.coil = D._mesh(S.g.shelfCoil, S.m.chitin, dev.u, v.grp); v.coil.position.set(COIL[0], COIL[1], COIL[2]);
    v.bandDv = { uColor: dev.u.uGlowC, uI: 0 }; v.band = D._mesh(S.g.shelfBand, S.m.glow, v.bandDv, v.grp); v.band.position.set(COIL[0], COIL[1], COIL[2] - 0.07);
    v.up = new Float32Array(N); v.lx = new Float32Array(N); v.M = new THREE.Matrix4(); v.g0 = null; v.t = 0.01; v.w = 0.11;
    // TODO the thirty lintel glyphs' matrices (three over each mouth at [x, 1.72, -0.66]) and colours (red = token / 255) from st.clue.grille
  },

  frame(D, dev, v, f) {
    const st = dev.st, dt = f.dt, M = v.M.elements;
    if (dev.g !== v.g0) {                                                       // slot -> local x, once per tile: the east wall counts from the other end
      v.g0 = dev.g; const sc = dev.g && dev.g.sc;
      for (let s = 0; s < N; s++) v.lx[s] = nx(s);                              // TODO: with sc, the slot's world offset turned back by dev.yaw
      if (sc && sc.length === N) { const c = Math.cos(dev.yaw), n = Math.sin(dev.yaw), ax = dev.g.ax || sc[4]; for (let s = 0; s < N; s++) v.lx[s] = 1 + (sc[s][0] - ax[0]) * c - (sc[s][2] - ax[2]) * n; }
    }
    const g = st.bled && dev.pwK < 0.05 ? 1023 : st.g | 0, jam = st.jam | 0;
    for (let s = 0; s < N; s++) {
      const want = g >> s & 1; v.up[s] += Math.max(-dt / LIFT_S, Math.min(dt / LIFT_S, want - v.up[s]));
      const lean = jam >> s & 1 ? 0.07 : 0, y = 0.05 + RISE * v.up[s];
      M[0] = Math.cos(lean); M[1] = Math.sin(lean); M[2] = 0; M[3] = 0; M[4] = -Math.sin(lean); M[5] = Math.cos(lean); M[6] = 0; M[7] = 0;
      M[8] = 0; M[9] = 0; M[10] = 1; M[11] = 0; M[12] = v.lx[s]; M[13] = y; M[14] = FRONT - 0.03; M[15] = 1;
      v.grilles.setMatrixAt(s, v.M);
    }
    v.grilles.instanceMatrix.needsUpdate = true;                                // TODO only while one moves
    v.t += dt; if (v.t > SWELL_EVERY) v.t -= SWELL_EVERY;
    v.vessel.uBT = st.sp && v.t < SWELL_S ? v.t / SWELL_S : -1;
    v.w += (c01(st.w) - v.w) * (1 - Math.exp(-dt * 0.8));
    v.coil.scale.setScalar(st.bled ? 1.12 : 1.0 - 0.1 * v.w);                   // wound it draws in, let go it sags open
    v.band.scale.set(1, 1, 1); v.band.rotation.z = -Math.PI * 0.4;              // TODO draw range = w (geometry.setDrawRange) instead of a whole band
    v.bandDv.uI += Math.max(-0.2, Math.min(0.2, (st.bled ? 0 : 0.25 + 0.75 * v.w) * dev.glowK - v.bandDv.uI));
    v.gdv.uI += Math.max(-0.2, Math.min(0.2, (0.25 + 0.5 * c01(st.lamp)) * dev.glowK * (1 + 0.1 * Math.sin(f.t * 0.94 + dev.ph)) - v.gdv.uI));      // 0.15 Hz
  },
  ownGlow: true,
  checks: () => [[KIND.seats.length === N, 'shelfward: ten places']],
};
export default KIND;

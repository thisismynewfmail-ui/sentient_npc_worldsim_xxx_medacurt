// The Shelf Ward (docs/hollow-kinds/shelfward.md; WP-D3.3, CLIENT 6.3): one tier of the ward, twenty metres of it, one animal lying
// along the wall: a rib cage on its side. Eleven spines root in the floor and close their ribs on the frames of the ten niches
// the hall has cut in its stone (LAYOUT 4.8: two metres apart, a metre wide, two high, two deep), every one a pointed
// arch, black, tied at its tip in a knot of bone; a feed tendon crawls along under the catwalk above and a slow bulge
// travels in it. In the middle of the tier one pier is hollow, and the mainspring lies open in it like a snail in its shell.
//
// WHAT EACH PART SHOWS: a grille's bars - st.g, its lean - st.jam; the spring's ribs drawn in or splayed, the beads lit round
// it - st.w, st.bled; the embers under the lip and high in each niche - st.lamp; the beads that fall in a niche - st.sp; the
// tremble of the shut bars - st.dq; the glyph over each niche - st.clue; the ratchet's twitch - how many of
// them walk. No part is there that shows nothing or holds nothing.
import * as THREE from 'three';
import { c01, sweep, box, mergeX, webbing, boneKnot, tendonWrap, pathArc } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep, rowSeats } from './kinds_common.js';

const N = 10, PITCH = 2, X0 = -9, FACE = -0.5;               // niches along x about the tier's middle; the wall's face
const FLOOR = 0.08;                                          // the sprung floor's top (the server's body_at stands her on it)
const TOP = 1.95;                                            // the catwalk of the tier above lies on this one's head: nothing is higher
const nx = (i) => X0 + i * PITCH;
// each arch its own height and lean, each pier its own bend: [the tip under TOP, the tip's side step, the springing's height]
const ARCH = [[0.13, 0.05, 1.0], [0.05, -0.07, 1.16], [0.16, 0.04, 0.94], [0.04, 0.08, 1.2], [0.1, -0.05, 1.05], [0.08, 0.05, 1.08], [0.03, -0.08, 1.22], [0.17, 0.03, 0.92],
  [0.06, 0.07, 1.12], [0.14, -0.05, 0.98]];
const tip = (i) => [nx(i) + ARCH[i][1], TOP - ARCH[i][0], FACE - 0.16];
const px = (j) => X0 - 1 + j * PITCH;                        // pier j (0..10) stands between niche j - 1 and niche j
const bend = (j) => 0.05 * Math.sin(j * 2.3 + 1);
const MID = 5;                                               // the hollow pier
const pier = (j) => [[px(j) + bend(j) * 0.5, 0, FACE - 0.1], [px(j) + bend(j), 0.55, FACE - 0.15], [px(j) - bend(j) * 0.6, 1.15, FACE - 0.13], [px(j) - bend(j), 1.7, FACE - 0.13]];
// the frame of a mouth, one side of it: black, from the lip up its edge and over to the tip
function frame(j, i) {
  const s = i < j ? -1 : 1, x = nx(i), h = ARCH[i][2], T = tip(i);
  return [[x - s * 0.53, 0, FACE - 0.05], [x - s * 0.5, 0.55, FACE - 0.1], [x - s * 0.52, h, FACE - 0.13], [x - s * 0.36, h + 0.5 * (T[1] - h), FACE - 0.15], T];
}
// where the ribs of pier j leave its spine and how far down the frame each one closes: [at the spine, on the frame]
const RIBS = [[0.6, 0.2], [0.98, 0.6], [1.34, 0.98], [1.72, 1.36]];
function rib(j, i, k) {
  const s = i < j ? -1 : 1, x = px(j), [y0, y1] = RIBS[k], w = 0.03 * ((i * 3 + j + k) % 3);
  const h = ARCH[i][2], T = tip(i), over = Math.max(0, (y1 - h) / (T[1] - h)), xe = nx(i) - s * (0.51 - 0.4 * over * over);
  return [[x + s * 0.03, y0, FACE - 0.17], [x + s * 0.2, y0 + 0.07 + w, FACE - 0.3], [(x + xe) / 2 + s * 0.17, y0 - 0.06 + w, FACE - 0.31], [xe, y1 + w, FACE - 0.15]];
}
const BAR_Z = FACE + 0.06, RISE = 1.86;                      // the grille's plane, a hand behind the wall's face
const BAR_X = [-0.44, -0.265, -0.1, 0.1, 0.265, 0.44];        // (wide enough in the middle for a face, at the sides for a hand)
const HUB = [0, 1.02, FACE - 0.2], SPRING = 14, BEADS = 12;   // the mainspring's shell, on the hollow pier
const NG = N, SLITS = BEADS + N * 2, ND = SLITS + N * 2;   // (beads: round the shell, falling in the niches, the slits of light)

function shapes(g) {
  if (g.shwGrille) return;
  // a grille: six thin black ribs, pointed at the head, bound by two slack crossing ribs - bars, and nothing that shuts out a face
  const grille = (far) => {
    const out = [];
    for (let b = 0; b < 6; b++) {
      const x = BAR_X[b], top = 1.84 - Math.abs(b - 2.5) * 0.09;
      out.push(sweep([[x, 0, 0], [x * 1.04, 0.62, -0.02], [x * 0.98, 1.24, -0.02], [x * 0.9, top, 0]], (t) => 0.019 + 0.013 * Math.sin(t * Math.PI * 4 + b) ** 2, { radial: 3, nseg: far ? 1 : 3 }));
    }
    for (const y of far ? [0.7] : [0.42, 1.06]) out.push(sweep([[-0.44, y + 0.1, -0.02], [0, y - 0.06, -0.045], [0.44, y + 0.1, -0.02]], 0.02, { radial: 3, nseg: far ? 2 : 3 }));
    return mergeX(out);
  };
  g.shwGrille = grille(false); g.shwGrilleFar = grille(true);
  g.shwSpring = sweep([[0, 0, 0], [0.12, 0.4, -0.1], [0.05, 0.75, -0.1], [-0.18, 1, 0]], (t) => 0.13 * (1 - 0.75 * t) + 0.02, { radial: 4, nseg: 4 });   // (one rib of the mainspring, a metre long)
  g.shwBead = new THREE.OctahedronGeometry(0.02, 0).scale(1, 1.5, 0.7);
  // the feed tendon: over the tips and down to the piers; its bulge is the shader's (aT in fractions of its length)
  const path = [[-10, TOP - 0.2, FACE - 0.12]];
  for (let i = 0; i < N; i++) { const T = tip(i); path.push([T[0], TOP - 0.03, FACE - 0.1], [nx(i) + 1, TOP - 0.13 - 0.03 * (i % 3), FACE - 0.17]); }
  g.shwFeed = sweep(path, (t) => 0.032 + 0.008 * Math.sin(t * 190), { radial: 4, nseg: 38 });
}

// one instance's matrix from IN: x, y, z, the turn about z, and three scales (numbers in a typed array: nothing boxed in a frame)
const IN = new Float64Array(7);
function put(arr, i) {
  const o = i * 16, c = Math.cos(IN[3]), n = Math.sin(IN[3]);
  arr[o] = c * IN[4]; arr[o + 1] = n * IN[4]; arr[o + 2] = 0; arr[o + 3] = 0;
  arr[o + 4] = -n * IN[5]; arr[o + 5] = c * IN[5]; arr[o + 6] = 0; arr[o + 7] = 0;
  arr[o + 8] = 0; arr[o + 9] = 0; arr[o + 10] = IN[6]; arr[o + 11] = 0;
  arr[o + 12] = IN[0]; arr[o + 13] = IN[1]; arr[o + 14] = IN[2]; arr[o + 15] = 1;
}

const KIND = {
  tier: 'row', deck: 1, at: [0, 1, FACE], low: 0, batch: true, far: true,
  lod: { build: 72, full: 40, any: 80, crowd: 14 },
  seats: rowSeats(N, PITCH, FLOOR, 0.4, 0, X0), origin: [0, FLOOR, 0.4], pose: 'shelfward',
  standin: { on: 'watch', off: 'watch', night: 'doze', mix: [['despair', 0.12], ['talk', 0.12], ['call', 0.04], ['endure', 0.2], ['hum', 0.1]] },
  demo: { st: { g: 0, w: 0.7, sp: 3, lamp: 0.5, dq: 0.15, bled: 0, jam: 0, clue: { grille: [4, 3, 2] } },
    st2: { g: 36, w: 0, sp: 0, lamp: 0.9, dq: 0.8, bled: 1, jam: 4, clue: { grille: [0, 3, 4] } }, occ: 10 },
  reads: ['g', 'w', 'sp', 'lamp', 'dq', 'bled', 'jam', 'clue'],
  budget: { draws: 7, drawsFar: 4, tris: 8000 },
  view: [1.0, 6.4, 0.1, 0.42, -0.5], detail: [0, 1.25, -0.6, 2.2, 0.35, 0.05], cam: [5, 1.7, -0.08],
  beacons: [[-7, 0.35, FACE - 0.2, 0.55, 'glow'], [-2, 0.35, FACE - 0.2, 0.55, 'glow'], [3, 0.35, FACE - 0.2, 0.55, 'glow'], [8, 0.35, FACE - 0.2, 0.55, 'glow']],
  pick: [[-10, 0, FACE - 0.3, 10, TOP, FACE + 0.1]],
  // hands go to the hollow pier beside the anchor's niche: the shell's crank, the feed's cock over it, the chute at its foot
  service: { water: ['pour', [0, 1.4, FACE - 0.22], 'canister'], bowl: ['low', [0, 0.4, FACE - 0.18]], crank: ['crank', [0, 1.02, FACE - 0.3]], _: ['probe', [0, 1.2, FACE - 0.24], 'wand'] },
  sound: { r: 16 }, ownGlow: true,

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], glow = [];
    for (let j = 0; j <= N; j++) {
      const P = pier(j);
      // the pier: a spine seen from behind, its vertebrae flared, rooted in the floor (the hollow one is the mainspring's, below)
      if (j !== MID) bone.push(sweep(P, (t) => (far ? 0.12 - 0.04 * Math.sin(t * Math.PI) : (0.1 + 0.09 * Math.exp(-t * 9) + 0.02 * t) * (Math.round(t * 12) % 2 ? 0.64 : 1.1)), { radial: 4, nseg: far ? 3 : 12 }));
      for (const i of [j - 1, j]) {
        if (i < 0 || i >= N) continue;
        chitin.push(sweep(frame(j, i), (t) => 0.055 - 0.018 * t + (far ? 0 : 0.012 * (Math.round(t * 5) % 2)), { radial: far ? 3 : 4, nseg: far ? 3 : 5 }));
        // its ribs, hooked forward and closed on the frame; round the mainspring's shell only the lowest and the highest
        for (let k = 0; k < RIBS.length; k++) {
          if (j === MID && (k === 1 || k === 2) || far && k % 2) continue;
          bone.push(sweep(rib(j, i, k), (t) => (0.05 + 0.006 * ((i + k) % 3)) * (1 - 0.78 * t * t), { radial: 3, nseg: far ? 2 : 4 }));
        }
        if (far) continue;
        // dark hide from the spine to the jamb: it closes the metre of wall between two mouths
        chitin.push(webbing(P, frame(j, i).slice(0, 4), { q: 0.5, nu: 2, nv: 2, sag: 0.06, sagDir: [0, 0, 1], flip: i >= j }));
      }
    }
    for (let i = 0; i < N; i++) {
      const x = nx(i), T = tip(i);
      if (!far) { bone.push(sweep([[T[0] - 0.13, T[1] - 0.05, T[2]], [T[0], T[1] + 0.01, T[2] - 0.01], [T[0] + 0.13, T[1] - 0.05, T[2]]], (t) => 0.035 + 0.05 * Math.sin(t * Math.PI), { radial: 5, nseg: 3 })); chitin.push(box(0.21, 0.21, 0.03, [T[0], T[1] - 0.05, T[2] - 0.085], [0, 0, 0.785])); }
      // the sprung floor: a treadle of two plates over the springs
      for (let k = 0; k < (far ? 1 : 2); k++) chitin.push(box(0.9, 0.05, far ? 1.9 : 0.94, [x, FLOOR - 0.025 - 0.006 * k, far ? 0.5 : 0.04 + 0.97 * k]));
      if (far) glow.push(box(0.62, 0.014, 0.014, [x, 0.085, FACE - 0.105]));
    }
    // the long lip along the floor, thick, uneven
    const lip = []; for (let i = 0; i <= N; i++) lip.push([-10 + i * PITCH, 0.02 + 0.012 * (i % 3), FACE - 0.05 - 0.03 * (i % 2)]);
    chitin.push(sweep(lip, (t) => 0.07 + 0.012 * Math.sin(t * 61), { radial: 4, nseg: far ? 10 : 20 }));
    if (!far) chitin.push(tendonWrap(pier(3), 0.42, 0.56, 0.12, { q: 0.5, turns: 2.2 }));                                  // (one pier broken once, and bound)
    // the hollow pier: a rim, uneven, grown out of the wall; a stalk of bone below it and above
    bone.push(sweep(pathArc([HUB[0], HUB[1], HUB[2] + 0.05], 0.33, 0, TAU, 14, 'z'), (t) => 0.036 + 0.016 * Math.sin(t * TAU * 2 + 0.6), { closed: true, radial: 4, nseg: far ? 9 : 16 }));
    chitin.push(box(0.44, 0.44, 0.05, [HUB[0], HUB[1], HUB[2] + 0.1], [0, 0, 0.6]));
    if (!far) bone.push(boneKnot([HUB[0], HUB[1], HUB[2] - 0.03], 0.08, { q: 0.4, seed: 31 }));
    bone.push(sweep([[0, 0, FACE - 0.1], [0.05, 0.35, FACE - 0.13], [-0.02, 0.74, HUB[2] + 0.05]], (t) => (0.16 - 0.06 * t) * (far || Math.round(t * 7) % 2 === 0 ? 1.04 : 0.7), { radial: 5, nseg: far ? 1 : 7 }),
      sweep([[0.02, 1.3, HUB[2] + 0.05], [-0.04, 1.6, FACE - 0.14], [0, 1.84, FACE - 0.13]], (t) => (0.1 - 0.02 * t) * (far || Math.round(t * 5) % 2 === 0 ? 1.04 : 0.7), { radial: 5, nseg: far ? 1 : 5 }));
    return { base: far ? { bone, chitin, glow } : { bone, chitin } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.bars = D._inst(S.g.shwGrille, S.m.chitin, dev.u, N, v.grp);
    D._farGeo(v, v.bars, S.g.shwGrilleFar);
    v.spring = D._inst(S.g.shwSpring, S.m.bone, dev.u, SPRING, near);
    v.glyph = D._inst(S.g.quad, S.m.glyph, v.glyphDv = { uColor: dev.u.uGlowC, uI: 0.001, uCells: 1, uTw: 0 }, NG, near, true);
    v.beads = D._inst(S.g.shwBead, S.m.glow, v.beadDv = { uColor: dev.u.uGlowC, uI: 0.001 }, ND, near, true);
    v.feedDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.35, uBT: 0.001, uBT2: -1.001, uBA: 0.05, uBW: 0.012 };
    D._mesh(S.g.shwFeed, S.m.mv('flesh', 'PERI'), v.feedDv, near);
    const Mx = new THREE.Matrix4(), Q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI, 0)), P = new THREE.Vector3(), Z = new THREE.Vector3(0.19, 0.19, 0.19);
    for (let i = 0; i < NG; i++) { const T = tip(i); v.glyph.setMatrixAt(i, Mx.compose(P.set(T[0], T[1] - 0.05, T[2] - 0.104), Q, Z)); }
    v.glyph.instanceMatrix.needsUpdate = true;
    v.open = new Float64Array(N); v.drip = new Float64Array(N * 2); v.lit = new Float64Array(BEADS);
    v.s = { lamp: 0.501, w: 0.501, sag: 0.001, dq: 0.101, sp: 0.001, last: -1.5, clue: 1, ev: 0.501, tick: 0.001, heard: 0, walk: 0.001, turn: 0.001 };
    v.map = new Int8Array(N).fill(-1); v.tok = new Int16Array(N); v.clue0 = 0; v.g0 = null;
    for (let k = 0; k < N * 2; k++) v.drip[k] = (k * 0.37) % 1;
    v.first = true; v.shook = false;
  },

  frame(D, dev, v, f) {
    // which model niche is which of the server's places (the west wall's tier runs one way, the east wall's the other)
    if (v.g0 !== dev.g || v.first) { v.g0 = dev.g; places(dev, v); }
    lights(dev, v, f);
    grilles(dev, v, f);
    if (!f.full) return;
    mainspring(dev, v, f);
    glyphs(dev, v, f);
    beads(dev, v, f);
    feed(dev, v, f);
  },
  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_jam') v.s.dq = 0.9; },
};
export default KIND;

// the token of each place's glyph: three tumblers (upper, middle, lower mark), or a list of such a list a place
function words(v, cl) {
  for (let i = 0; i < N; i++) {
    const w = Array.isArray(cl) ? (Array.isArray(cl[0]) ? cl[i] : cl) : null, ok = Array.isArray(w) && w.length >= 3;
    const t = ok ? (w[0] | 0) * 36 + (w[1] | 0) * 6 + (w[2] | 0) : 0;
    v.tok[i] = t < 0 || t > 215 ? 0 : t;
  }
  v.s.clue = 1;
}
// where the server's place s stands in the model: its cell turned back by the device's facing, about the tier's middle
function places(dev, v) {
  const sc = dev.g && dev.g.sc, c = Math.cos(dev.yaw), n = Math.sin(dev.yaw), have = Array.isArray(sc) && sc.length >= N;
  let mid = 0;
  if (have) for (let i = 0; i < N; i++) mid += (sc[i][0] * c - sc[i][2] * n) / N;
  for (let i = 0; i < N; i++) {
    const k = have ? Math.round((sc[i][0] * c - sc[i][2] * n - mid - X0) / PITCH) : i;
    v.map[i] = k < 0 ? 0 : k >= N ? N - 1 : k;
  }
}

// its voice: a low draught through ten throats, and the ratchet under the floor, a click a step
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'triangle'; o.frequency.value = 52 + dev.seed % 7; lp.type = 'lowpass'; lp.frequency.value = 140;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain] };
  }
  const s = v ? v.s : null;
  dev.snd.gain.gain.setTargetAtTime(s ? 0.035 * k * (0.5 + s.dq) : 0, c.currentTime, 0.3);
  if (s && Math.floor(s.tick) !== s.heard) { s.heard = Math.floor(s.tick); const e = au.vol.effects; if (e > 0.01) au._burst(1300, 0.02, 0.035 * k / e, 7); }
}

// ---- the moving parts, one after another (each small, so that nothing in them is boxed)
function lights(dev, v, f) {
  const st = dev.st;
  // 1. the lights: the embers breathe at 0.15 Hz, no step over the light rule
  pulseStep(dev, 0.15, f);
  const lamp = c01(st.lamp), glow = (0.25 + 0.5 * lamp) * (0.9 + 0.1 * Math.sin(dev.ph)) * dev.glowK;
  v.gdv.uI += glowStep(glow - v.gdv.uI);
}
function grilles(dev, v, f) {
  const st = dev.st, s = v.s, dt = Math.min(f.dt, 0.05);
  // 2. the grilles: up on sap in a second and a half, down on their weight; a shut one trembles with what the tier feels
  s.dq += (c01(st.dq) - s.dq) * (1 - Math.exp(-dt * 1.2));
  const up = st.g | 0, jam = st.jam | 0;
  let moved = v.first;
  for (let i = 0; i < N; i++) {
    const bit = 1 << i, want = (up & bit) || (jam & bit) ? ((jam & bit) ? 0.7 : 1) : 0, o = v.open[i];
    if (o !== want) { const d = dt / 1.5; v.open[i] = want > o ? Math.min(want, o + d) : Math.max(want, o - d * 1.6); moved = true; }
  }
  const shake = f.full && s.dq > 0.25;
  if (moved || shake || v.shook) {
    const A = v.bars.instanceMatrix.array;
    for (let i = 0; i < N; i++) {
      const o = v.open[i], e = o * o * (3 - 2 * o);
      IN[0] = nx(v.map[i]) + (shake && o === 0 ? (s.dq - 0.25) * 0.012 * Math.sin(f.t * 21 + i * 2.4) : 0);
      IN[1] = FLOOR + RISE * e; IN[2] = BAR_Z; IN[3] = (jam & 1 << i) ? 0.07 * c01(o * 1.6) : 0;
      IN[4] = 1; IN[5] = Math.max(0.03, 1 - e * 0.97); IN[6] = 1;                  // (an open grille folds up into the stone over the niche)
      put(A, i);
    }
    v.shook = shake; v.bars.instanceMatrix.needsUpdate = true;
  }
  v.first = false;
}
function mainspring(dev, v, f) {
  const st = dev.st, s = v.s, dt = Math.min(f.dt, 0.05), bled = st.bled ? 1 : 0;
  // 3. the mainspring: wound, its ribs are drawn in and lie round like a shell; spent, they stand out loose; bled, they sag
  s.w += (c01(st.w) - s.w) * (1 - Math.exp(-dt * 0.9));
  s.sag += (bled - s.sag) * (1 - Math.exp(-dt * 1.4));
  // every step on the sprung floors goes into the ratchet: the more of them walk, the faster it ticks round and eases back
  let feet = 0;
  for (let i = 0; i < N; i++) { const e = dev.slots[i], m = e && e.last && e.last.hold ? e.last.hold.m : null; if (m === 'walk' || m === 'work') feet++; }
  s.walk += (feet / N - s.walk) * (1 - Math.exp(-dt * 1.5));
  s.turn = (s.turn + dt * (0.35 + 6 * s.walk) * (1 - bled)) % 1000;
  const u0 = s.turn - Math.floor(s.turn), click = (u0 < 0.12 ? u0 / 0.12 : Math.exp(-(u0 - 0.12) * 5)) * 0.09 * Math.min(1, s.walk * 6);
  if (click > 0.001 || Math.abs(s.w - s.last) > 0.002 || Math.abs(bled - s.sag) > 0.004) {
    s.last = s.w + 0;
    const A = v.spring.instanceMatrix.array;
    for (let k = 0; k < SPRING; k++) {
      const u = k / SPRING, a = u * TAU + s.w * 2.4 + click, r = 0.07 + 0.05 * u;
      IN[0] = HUB[0] + Math.cos(a) * r; IN[1] = HUB[1] + Math.sin(a) * r - s.sag * 0.05 * (1 + Math.sin(a)); IN[2] = HUB[2] - 0.01 - 0.02 * (k % 2);
      IN[3] = a - Math.PI / 2 + 0.3 + 0.95 * s.w - 0.6 * s.sag; IN[4] = IN[5] = IN[6] = 0.24 - 0.05 * s.w + 0.05 * (k % 3) / 3;
      put(A, k);
    }
    v.spring.instanceMatrix.needsUpdate = true;
  }
}
function glyphs(dev, v, f) {
  const st = dev.st, s = v.s;
  // 5. the glyph over every niche, the word of its key bar (one word for the tier, or one a place); a new one comes up out of the dark
  const cl = st.clue ? st.clue.grille : null;
  if (v.clue0 !== cl) { v.clue0 = cl; words(v, cl); }
  if (s.clue && v.glyphDv.uI < 0.03) {
    const a = v.glyph.instanceColor.array;
    let done = 1;
    for (let i = 0; i < NG; i++) {
      const o = v.map[i] * 3, to = v.tok[i] / 255, d = to - a[o];
      if (d > 0.2) { a[o] += 0.2; done = 0; } else if (d < -0.2) { a[o] -= 0.2; done = 0; } else a[o] = to;
      if (a[o + 1] < 0.9) { a[o + 1] += 0.2; done = 0; }
    }
    v.glyph.instanceColor.needsUpdate = true;
    if (done) s.clue = 0;
  }
  v.glyphDv.uI += glowStep((s.clue ? 0 : 0.85 * dev.glowK) - v.glyphDv.uI);
}
function beads(dev, v, f) {
  const st = dev.st, s = v.s, dt = Math.min(f.dt, 0.05);
  // 6. the beads: one lit round the shell for each twelfth of the wind; drops fall in the niches while the spouts run
  const col = v.beads.instanceColor.array, BA = v.beads.instanceMatrix.array;
  v.beadDv.uI += glowStep(0.9 * dev.glowK - v.beadDv.uI);
  for (let k = 0; k < BEADS; k++) {
    const a = Math.PI / 2 - (k + 0.5) / BEADS * TAU, want = s.w * BEADS > k + 0.3 ? 1 : 0.06;
    v.lit[k] += (want - v.lit[k]) * (1 - Math.exp(-dt * 2));
    IN[0] = HUB[0] + Math.cos(a) * 0.27; IN[1] = HUB[1] + Math.sin(a) * 0.27; IN[2] = HUB[2] + 0.02; IN[3] = a - Math.PI / 2; IN[4] = IN[5] = IN[6] = 0.8;
    put(BA, k);
    col[k * 3] = col[k * 3 + 1] = col[k * 3 + 2] = v.lit[k];
  }
  // the slit of light under each lip, and an ember high in each niche (one is out): the floor lamps, as warm as they are set
  s.lamp += (c01(st.lamp) - s.lamp) * (1 - Math.exp(-dt * 1.5));
  const warm = (0.3 + 0.7 * s.lamp) * (0.88 + 0.12 * Math.sin(dev.ph));
  for (let i = 0; i < N; i++) {
    let o = SLITS + i;
    IN[0] = nx(i); IN[1] = 0.085; IN[2] = FACE - 0.11; IN[3] = 0; IN[4] = 16; IN[5] = 0.3; IN[6] = 0.6; put(BA, o);
    o *= 3; col[o] = col[o + 1] = col[o + 2] = warm;
    o = SLITS + N + i;
    IN[0] = nx(i) + (i % 2 ? 0.37 : -0.37); IN[1] = 1.6; IN[2] = FACE + 0.2; IN[3] = 0.3; IN[4] = 1.2; IN[5] = 1.9; IN[6] = 1; put(BA, o);
    o *= 3; col[o] = col[o + 1] = col[o + 2] = i === 3 ? 0 : warm;
  }
  s.sp += ((st.sp ? 1 : 0) - s.sp) * (1 - Math.exp(-dt * 1.5));
  for (let k = 0; k < N * 2; k++) {
    v.drip[k] += dt * (0.42 + 0.07 * (k % 5)); if (v.drip[k] > 1) v.drip[k] -= 1;
    const u = v.drip[k], i = k >> 1, e = Math.min(1, u * 8, (1 - u) * 6);
    IN[0] = nx(i) + 0.38; IN[1] = 1.5 - 1.05 * u * u; IN[2] = FACE + 0.3; IN[3] = 0; IN[4] = IN[5] = IN[6] = 0.55 * s.sp + 0.001;
    put(BA, BEADS + k);
    const o = (BEADS + k) * 3; col[o] = col[o + 1] = col[o + 2] = 0.45 * e * s.sp;
  }
  v.beads.instanceMatrix.needsUpdate = true; v.beads.instanceColor.needsUpdate = true;
}
function feed(dev, v, f) {
  const s = v.s, dt = Math.min(f.dt, 0.05), run = dev.pwK, bled = dev.st.bled ? 1 : 0;
  // 7. the feed: every twenty seconds a bulge goes the length of the tier (it stands still while the spouts are dry)
  s.ev = (s.ev + dt / 20 * run * s.sp) % 1.1;
  v.feedDv.uBT = s.ev - 0.04; v.feedDv.uGlowI += glowStep(dev.u.uGlowI - v.feedDv.uGlowI);
  // the ratchet clicks as fast as the tier walks (its voice, below)
  s.tick = s.turn + 0;
}

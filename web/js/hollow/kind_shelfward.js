// The Shelf Ward (docs/hollow-kinds/shelfward.md; WP-D3.3, CLIENT 6.3): one tier of the ward, twenty metres of it, one animal lying
// along the wall: a rib cage on its side. Eleven spines root in the floor and close their ribs on the frames of the ten niches
// the hall has cut in its stone (LAYOUT 4.8: two metres apart, a metre wide, two high, two deep), every one a pointed
// arch, black, tied at its tip in a knot of bone; a feed tendon crawls along under the catwalk above and a slow bulge
// travels in it. In the middle of the tier one pier is hollow, and the mainspring lies open in it like a snail in its shell.
//
// WHAT EACH PART SHOWS: a grille's bars - st.g (drawn up like claws into the knot over the arch, and gone), half drawn and
// leaning - st.jam; the spring's ribs drawn in or splayed, the beads lit round it - st.w, st.bled; the embers under the lip and
// high in each niche, in the player's hue - st.lamp; the drops from a niche's spout to its basin - st.sp; the tremble of the
// shut bars - st.dq; the glyphs over each niche - st.clue; the ratchet's twitch - how many of them walk. And where their steps
// go: a heel under each lip dips as she treads, the push rods along the lip carry it in, from both ends, to the root of the
// hollow pier and the spring in it (out again when they lie still on purpose; not at all when it is full or bled). An empty
// niche looks empty: a folded blanket on its boards, no tag on its jamb. No part is there
// that shows nothing or holds nothing. Without power the lamps and the feed are dead; the spring is theirs and goes on.
import * as THREE from 'three';
import { c01, setHex, sweep, box, mergeX, webbing, boneKnot, pathArc, frameAt, lathe } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep, rowSeats } from './kinds_common.js';

const N = 10, PITCH = 2, X0 = -9, FACE = -0.5;               // niches along x about the tier's middle; the wall's face
const FLOOR = 0.08;                                          // the sprung floor's top (the server's body_at stands her on it)
const TOP = 1.95;                                            // the catwalk of the tier above lies on this one's head: nothing is higher, tips and knots and all
const nx = (i) => X0 + i * PITCH;
// each arch its own height and lean, each pier its own bend: [the tip under TOP, the tip's side step, the springing's height]
const ARCH = [[0.15, 0.05, 1.04], [0.11, -0.07, 1.12], [0.17, 0.04, 1.0], [0.11, 0.08, 1.14], [0.13, -0.05, 1.06], [0.12, 0.05, 1.08], [0.11, -0.08, 1.14], [0.18, 0.03, 1.0],
  [0.11, 0.07, 1.1], [0.16, -0.05, 1.02]];
const tip = (i) => [nx(i) + ARCH[i][1], TOP - ARCH[i][0], FACE - 0.16];
const px = (j) => X0 - 1 + j * PITCH;                        // pier j (0..10) stands between niche j - 1 and niche j
const bend = (j) => 0.05 * Math.sin(j * 2.3 + 1);
const MID = 5;                                               // the hollow pier
const pier = (j) => [[px(j) + bend(j) * 0.5, 0, FACE - 0.1], [px(j) + bend(j), 0.55, FACE - 0.15], [px(j) - bend(j) * 0.6, 1.15, FACE - 0.13], [px(j) - bend(j), 1.72, FACE - 0.13]];
// the frame of a mouth, one side of it: black, from the lip up its edge and over to the tip
function frame(j, i) {
  const s = i < j ? -1 : 1, x = nx(i), h = ARCH[i][2], T = tip(i);
  return [[x - s * 0.53, 0, FACE - 0.05], [x - s * 0.5, 0.55, FACE - 0.1], [x - s * 0.52, h, FACE - 0.13], [x - s * 0.36, h + 0.5 * (T[1] - h), FACE - 0.15], T];
}
// where the ribs of pier j leave its spine and how far up the frame each one closes: [at the spine, on the frame]
const RIBS = [[0.6, 0.2], [0.98, 0.6], [1.34, 0.98], [1.7, 1.36]];
// the point of a frame at a height (its curve halved until it is found): a rib ends in the frame, never beside it
function onFrame(F, y) { let a = 0, b = 1; for (let k = 0; k < 9; k++) { const m = (a + b) / 2; if (frameAt(F, m).P.y < y) a = m; else b = m; } const P = frameAt(F, a).P; return [P.x, P.y, P.z]; }
function rib(j, i, k) {
  const s = i < j ? -1 : 1, x = px(j), [y0, y1] = RIBS[k], w = 0.03 * ((i * 3 + j + k) % 3), E = onFrame(frame(j, i), y1 + w);
  return [[x + s * 0.02, y0, FACE - 0.16], [x + s * 0.16, y0 + 0.06 + w, FACE - 0.28], [x + s * 0.33, y0 + 0.02 + w, FACE - 0.32], [E[0] + s * -0.05, (y0 + E[1]) / 2 - 0.02, FACE - 0.27], E];
}
export const BAR_Z = FACE;                                   // the grille's plane: the wall's face
export const BAR_X = [-0.365, -0.12, 0.12, 0.365];           // (a face's width in the middle, a hand's and an arm's beside it)
const HANG = 0.04, REACH = 1.72;                             // a grille hangs this far under its arch's tip; its middle bars' length to the lip
const HUB = [0, 1.02, FACE - 0.2], SPRING = 12, BEADS = 12;   // the mainspring's shell, on the hollow pier
const EMBER = '#ffb36b';                                     // the lamps' own hue (the panel's default)
const NG = N, ND = BEADS + N, NL = N * 3;                    // (beads: round the shell, falling in the niches; lamps: a slit, an ember and its light on the back wall a niche)
const RODS = 9, RUN = 9.85, NP = RODS * 2 + N * 4;           // (push rods a side and the way they go; the scutes: rods, heels, tags, blankets)
// the water: a spout from the tendon round the arch's shoulder, a basin on the jamb under it, a hand's reach inside the bars
export const SPOUT = [0.41, 1.5, FACE + 0.2], BASIN = [0.42, 0.6, FACE + 0.2];

// a flat plate, w by d (metres): lying, or standing with its face to the hall
function slab(w, d, at, up) { const g = new THREE.PlaneGeometry(w, d), a = g.attributes.uv; for (let i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * w, a.getY(i) * d); return (up ? g.rotateY(Math.PI) : g.rotateX(-Math.PI / 2)).translate(at[0], at[1], at[2]); }
function shapes(g) {
  if (g.shwGrille) return;
  // a grille: four black ribs trimmed to the arch, bound by two slack crossing ribs - bars, nothing that shuts out a face, and nothing across the height her hands close at.
  // Its origin is its head: it is drawn up from there
  const grille = (far) => {
    const out = [];
    for (const x of BAR_X) {
      const top = Math.abs(x) > 0.2 ? -0.36 : -0.05, z = -0.02;
      out.push(sweep([[x * 1.03, -REACH, z], [x, -1.1, z], [x, -0.62, z], [x * 0.98, top, z - 0.1]], (t) => 0.021 + 0.012 * Math.sin(t * Math.PI * 4 + x * 9) ** 2, { radial: 3, nseg: far ? 1 : 3 }));
    }
    for (const y of far ? [-1.1] : [-1.42, -1.02]) out.push(sweep([[-0.45, y + 0.1, -0.02], [0, y - 0.06, -0.05], [0.45, y + 0.1, -0.02]], 0.02, { radial: 3, nseg: 2 }));
    return mergeX(out);
  };
  g.shwGrille = grille(false); g.shwGrilleFar = grille(true);
  g.shwSpring = sweep([[0, 0, 0], [0.12, 0.4, -0.1], [0.05, 0.75, -0.1], [-0.18, 1, 0]], (t) => 0.13 * (1 - 0.75 * t) + 0.02, { radial: 4, nseg: 3 });   // (one rib of the mainspring, a metre long)
  // one small scute of bone, its foot open: a push rod, a treadle's heel, a tag, a folded blanket
  const sc = box(1, 1, 1, [0, 0.5, 0]), a = sc.attributes.position, ix = [];
  for (let i = 0; i < a.count; i++) if (a.getY(i) > 0.5) a.setXYZ(i, a.getX(i) * 0.88, 1, a.getZ(i) * 0.66);
  for (let i = 0; i < sc.index.count; i += 3) if (a.getY(sc.index.getX(i)) + a.getY(sc.index.getX(i + 1)) + a.getY(sc.index.getX(i + 2)) > 0.5) ix.push(sc.index.getX(i), sc.index.getX(i + 1), sc.index.getX(i + 2));
  sc.setIndex(ix); sc.computeVertexNormals(); g.shwScute = sc;
  g.shwBead = new THREE.OctahedronGeometry(0.02, 0).scale(1, 1.5, 0.7);
  // the feed tendon: over the tips and down to the piers; its bulge is the shader's (aT in fractions of its length)
  const path = [[-10, TOP - 0.2, FACE - 0.12]];
  for (let i = 0; i < N; i++) { const T = tip(i); path.push([T[0], TOP - 0.03, FACE - 0.1], [nx(i) + 1, TOP - 0.13 - 0.03 * (i % 3), FACE - 0.17]); }
  g.shwFeed = sweep(path, (t) => 0.032 + 0.008 * Math.sin(t * 190), { radial: 3, nseg: 34 });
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

const DEMO = (k) => Array.from({ length: N }, (_, i) => [(i * k + 4) % 6, (i + 3) % 6, (i * 5 + k) % 6]);     // (a lock a niche: glyphs of its own)
const KIND = {
  tier: 'row', deck: 1, at: [0, 1, FACE], low: 0, batch: true, far: true,
  lod: { build: 72, full: 40, any: 80, crowd: 14 },
  seats: rowSeats(N, PITCH, FLOOR, 0.4, 0, X0), origin: [0, FLOOR, 0.4], pose: 'shelfward',
  standin: { on: 'watch', off: 'watch', night: 'doze', mix: [['despair', 0.12], ['talk', 0.12], ['call', 0.04], ['endure', 0.2], ['hum', 0.1]] },
  demo: { st: { g: 0, w: 0.7, sp: 3, lamp: 0.5, dq: 0.15, bled: 0, jam: 0, clue: { grille: DEMO(3) } },
    st2: { g: 48, w: 0, sp: 0, lamp: 0.9, dq: 0.8, bled: 1, jam: 16, clue: { grille: DEMO(7) } }, occ: 10 },
  reads: ['g', 'w', 'sp', 'lamp', 'dq', 'bled', 'jam', 'clue'],
  budget: { draws: 7, drawsFar: 4, tris: 8000 },
  view: [1.0, 6.4, 0.1, 0.42, -0.5], detail: [0, 1.25, -0.6, 2.2, 0.35, 0.05], cam: [5, 1.7, -0.08],
  beacons: [[-7, 0.35, FACE - 0.2, 0.55, 'glow'], [-2, 0.35, FACE - 0.2, 0.55, 'glow'], [3, 0.35, FACE - 0.2, 0.55, 'glow'], [8, 0.35, FACE - 0.2, 0.55, 'glow']],
  layoutOf: (dev) => ({ beacons: KIND.beacons.map((b) => [b[0], b[1], b[2], b[3], hueOf(dev)]) }),      // (seen from afar in this tier's own lamplight)
  pick: [[-10, 0, FACE - 0.3, 10, TOP, FACE + 0.1]],
  // hands go to the hollow pier beside the anchor's niche: the shell's crank and housing, the feed's cock over it, the chute at
  // its foot. No catch-all: whoever puts a woman in, takes her out or makes the round is guided and watched, never reached for
  service: { water: ['pour', [0, 1.4, FACE - 0.42], 'canister'], bowl: ['low', [0, 0.4, FACE - 0.18]], crank: ['crank', [0, 1.02, FACE - 0.3]], service: ['tap', [0, 1.2, FACE - 0.26]] },
  in: [0, 1.4, FACE - 0.42],                                 // (for the loading arm: food and medicine, at the feed's cock; what the tier makes is wind, and stays in it)
  sound: { r: 16 }, ownGlow: true,

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [];
    for (let j = 0; j <= N; j++) {
      const P = pier(j);
      // the pier: a spine seen from behind, its vertebrae flared, rooted in the floor (the hollow one is the mainspring's, below)
      if (j !== MID) bone.push(sweep(P, (t) => (far ? 0.12 - 0.04 * Math.sin(t * Math.PI) : (0.1 + 0.09 * Math.exp(-t * 9) + 0.02 * t) * (Math.round(t * 10) % 2 ? 0.64 : 1.1)), { radial: 4, nseg: far ? 3 : 10 }));
      for (const i of [j - 1, j]) {
        if (i < 0 || i >= N) continue;
        chitin.push(sweep(frame(j, i), (t) => 0.055 - 0.018 * t + (far ? 0 : 0.012 * (Math.round(t * 5) % 2)), { radial: 3, nseg: far ? 3 : 6 }));
        // its ribs, hooked forward and closed on the frame; round the mainspring's shell only the lowest and the highest
        for (let k = 0; k < RIBS.length; k++) {
          if (j === MID && (k === 1 || k === 2) || far && k % 2) continue;
          bone.push(sweep(rib(j, i, k), (t) => (0.05 + 0.006 * ((i + k) % 3)) * (1 - 0.66 * t * t), { radial: 3, nseg: far ? 2 : k ? 5 : 4 }));
        }
        if (far) continue;
        // dark hide from the spine to the jamb, filled out between its ties: it closes the metre of wall between two mouths
        chitin.push(webbing(P, frame(j, i).slice(0, 4), { q: 0.5, nu: 2, nv: 2, sag: j === MID ? 0.03 : 0.09, ties: 2, sagDir: [0, 0, j === MID ? 1 : -1], flip: i >= j }));
      }
    }
    for (let i = 0; i < N; i++) {
      const x = nx(i), T = tip(i);
      if (!far) { bone.push(sweep([[T[0] - 0.13, T[1] - 0.05, T[2]], [T[0], T[1] + 0.01, T[2] - 0.01], [T[0] + 0.13, T[1] - 0.05, T[2]]], (t) => 0.035 + 0.05 * Math.sin(t * Math.PI), { radial: 4, nseg: 3 })); chitin.push(slab(0.27, 0.27, [0, 0, 0], true).rotateZ(0.785).translate(T[0], T[1] - 0.09, T[2] - 0.1)); }
      // the sprung floor: a treadle of two plates over the springs (their tops and their front edge: nothing else is ever seen)
      for (let k = 0; k < (far ? 1 : 2); k++) { const d = far ? 1.96 : 0.97, z = FACE + 0.02 + 0.99 * k, y = FLOOR - 0.006 * k; chitin.push(slab(0.92, d, [x, y, z + d / 2])); if (!k) chitin.push(slab(0.92, 0.06, [x, y - 0.03, z], true)); }
      if (far) continue;
      // her water: a bone spout off the tendon, over the arch's shoulder and in; a dry dish of bone grown out of the jamb under it
      bone.push(sweep([[x + 0.6, TOP - 0.12, FACE - 0.15], [x + 0.49, 1.72, FACE - 0.05], [x + 0.45, 1.6, FACE + 0.14], [x + SPOUT[0], SPOUT[1], SPOUT[2]]], (t) => 0.034 - 0.02 * t, { radial: 3, nseg: 4 }),
        lathe([[0.012, -0.07], [0.082, 0], [0.07, 0.008], [0, -0.03]], 5).translate(x + BASIN[0], BASIN[1], BASIN[2]),
        sweep([[x + 0.5, BASIN[1] - 0.2, FACE + 0.08], [x + 0.47, BASIN[1] - 0.12, FACE + 0.16], [x + BASIN[0], BASIN[1] - 0.045, BASIN[2]]], (t) => 0.045 - 0.02 * t, { radial: 3, nseg: 1 }));
    }
    // the long lip along the floor, thick, uneven
    const lip = []; for (let i = 0; i <= N; i++) lip.push([-10 + i * PITCH, 0.02 + 0.012 * (i % 3), FACE - 0.05 - 0.03 * (i % 2)]);
    chitin.push(sweep(lip, (t) => 0.07 + 0.012 * Math.sin(t * 61), { radial: 3, nseg: far ? 10 : 20 }));
    // the hollow pier: a rim, uneven, grown out of the wall; a stalk of bone below it and above
    bone.push(sweep(pathArc([HUB[0], HUB[1], HUB[2] + 0.05], 0.33, 0, TAU, 14, 'z'), (t) => 0.036 + 0.016 * Math.sin(t * TAU * 2 + 0.6), { closed: true, radial: 4, nseg: far ? 9 : 16 }));
    chitin.push(box(0.44, 0.44, 0.05, [HUB[0], HUB[1], HUB[2] + 0.1], [0, 0, 0.6]));
    // (its axle; and where the spine grows into the rim, above and below: a knot over each joint, no stub laid on a ring)
    if (!far) bone.push(boneKnot([HUB[0], HUB[1], HUB[2] - 0.03], 0.08, { q: 0.4, seed: 31 }), boneKnot([0, 1.37, HUB[2] + 0.03], 0.13, { q: 0.4, seed: 12, sy: 0.7, sz: 0.7 }), boneKnot([0, 0.68, HUB[2] + 0.03], 0.14, { q: 0.4, seed: 17, sy: 0.7, sz: 0.7 }));
    bone.push(sweep([[0, 0, FACE - 0.1], [0.05, 0.35, FACE - 0.13], [-0.02, 0.74, HUB[2] + 0.05]], (t) => (0.16 - 0.06 * t) * (far || Math.round(t * 7) % 2 === 0 ? 1.04 : 0.7), { radial: 5, nseg: far ? 1 : 7 }),
      sweep([[0, 1.34, HUB[2] + 0.06], [-0.04, 1.6, FACE - 0.14], [0, 1.84, FACE - 0.13]], (t) => (0.09 + 0.07 * Math.exp(-t * 9)) * (far || Math.round(t * 5) % 2 === 0 ? 1.04 : 0.7), { radial: 5, nseg: far ? 1 : 5 }));
    return { base: { bone, chitin } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.bars = D._inst(S.g.shwGrille, S.m.chitin, dev.u, N, v.grp);
    D._farGeo(v, v.bars, S.g.shwGrilleFar);
    v.spring = D._inst(S.g.shwSpring, S.m.bone, dev.u, SPRING, near);
    v.glyph = D._inst(S.g.quad, S.m.glyph, v.glyphDv = { uColor: dev.u.uGlowC, uI: 0.001, uCells: 1, uTw: 0 }, NG, near, true);
    // the floor lamps have the player's hue, apart from the hive's own light in the glyphs and the wind's beads
    v.lampDv = { uColor: lampHue(dev, 9).col, uI: 0.001 };
    v.lamps = D._inst(S.g.quad, S.m.glowSoft, v.lampDv, NL, v.grp, true);
    for (let i = 0; i < N; i++) {
      const L = v.lamps.instanceMatrix.array, C = v.lamps.instanceColor.array;
      IN[0] = nx(i); IN[1] = 0.14; IN[2] = FACE - 0.2; IN[3] = 0; IN[4] = 0.95; IN[5] = 0.2; IN[6] = 1; put(L, i);
      IN[0] = nx(i) - 0.4; IN[1] = 1.52; IN[2] = FACE + 0.2; IN[4] = 0.95; IN[5] = 1.1; put(L, N + i);                               // (by her face; one of the ten is out)
      IN[0] = nx(i) - 0.05; IN[1] = 1.0; IN[2] = FACE + 1.94; IN[4] = 2.6; IN[5] = 3.2; put(L, N * 2 + i);                          // (its light on the stone behind her: she stands out against it)
      const k = (N + i) * 3, b = (N * 2 + i) * 3;
      C[k] = C[k + 1] = C[k + 2] = i === 3 ? 0 : 0.8; C[b] = C[b + 1] = C[b + 2] = i === 3 ? 0.12 : 0.6;
    }
    v.beads = D._inst(S.g.shwBead, S.m.glow, v.beadDv = { uColor: dev.u.uGlowC, uI: 0.001 }, ND, near, true);
    v.feedDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.35, uBT: 0.001, uBT2: -1.001, uBA: 0.05, uBW: 0.012 };
    D._mesh(S.g.shwFeed, S.m.mv('flesh', 'PERI'), v.feedDv, near);
    const Mx = new THREE.Matrix4(), Q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI, 0)), P = new THREE.Vector3(), Z = new THREE.Vector3(0.19, 0.19, 0.19);
    for (let i = 0; i < NG; i++) { const T = tip(i); v.glyph.setMatrixAt(i, Mx.compose(P.set(T[0], T[1] - 0.09, T[2] - 0.104), Q, Z)); }
    v.glyph.instanceMatrix.needsUpdate = true;
    v.scutes = D._inst(S.g.shwScute, S.m.bone, dev.u, NP, near);
    v.here = new Float64Array(N).fill(-1); v.dip = new Float64Array(N);
    v.open = new Float64Array(N); v.drip = new Float64Array(N); v.lit = new Float64Array(BEADS);
    v.s = { lamp: 0.501, w: 0.501, sag: 0.001, dq: 0.101, sp: 0.001, last: -1.5, clue: 1, ev: 0.501, tick: 0.001, heard: 0, live: 0.501, walk: 0.001, turn: 0.001, drive: 0.001, run: 0.001 };
    v.map = new Int8Array(N).fill(-1); v.tok = new Int16Array(N); v.clue0 = 0; v.g0 = null;
    for (let k = 0; k < N; k++) v.drip[k] = (k * 0.37) % 1;
    v.first = true; v.shook = false;
  },

  frame(D, dev, v, f) {
    // which model niche is which of the server's places (the west wall's tier runs one way, the east wall's the other)
    if (v.g0 !== dev.g || v.first) { v.g0 = dev.g; places(dev, v); }
    lights(dev, v, f);
    grilles(dev, v, f);
    if (!f.full) return;
    mainspring(dev, v, f);
    drive(dev, v, f);
    glyphs(dev, v, f);
    beads(dev, v, f);
    feed(dev, v, f);
  },
};
export default KIND;

// the lamps' hue (cfg.hue): what the Looks say, and its colour now, eased toward that by at most `step` a channel a frame
// (the light rule); the beacons keep the lamps' own colour
const hueOf = (dev) => { const c = dev.cfg ? dev.cfg.hue : null; return typeof c === 'string' && /^#[0-9a-fA-F]{6}$/.test(c) ? c : EMBER; };
function lampHue(dev, step) {
  const H = dev.shwHue || (dev.shwHue = { col: new THREE.Color(1, 1, 1), to: new THREE.Color(1, 1, 1), src: '-' }), c = dev.cfg ? dev.cfg.hue : null, A = H.col, B = H.to;
  if (c !== H.src) { H.src = c; setHex(B, c, EMBER); }
  if (A.r !== B.r || A.g !== B.g || A.b !== B.b) {
    let d = B.r - A.r; A.r += d > step ? step : d < -step ? -step : d;
    d = B.g - A.g; A.g += d > step ? step : d < -step ? -step : d;
    d = B.b - A.b; A.b += d > step ? step : d < -step ? -step : d;
  }
  const b = dev.bcol;
  if (b && b !== KIND._bcol) for (let i = 0; i < b.length; i++) b[i] = A;
  return H;
}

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

// its voice: a low draught through ten throats, the ratchet under the floor, a click a step; a grille's rattle and the sap's
// hiss when one goes up or down or sticks; and, when the tier is beside itself, knuckles on bone, once or twice a second
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis, st = dev.st;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'triangle'; o.frequency.value = 52 + dev.seed % 7; lp.type = 'lowpass'; lp.frequency.value = 140;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain], g: st.g | 0, jam: st.jam | 0, tap: 0 };
  }
  const s = v ? v.s : null, S = dev.snd, e = au.vol.effects, L = e > 0.01 ? k / e : 0;
  S.gain.gain.setTargetAtTime(s ? 0.035 * k * (0.5 + s.dq) : 0, c.currentTime, 0.3);
  if (s && Math.floor(s.tick) !== s.heard) { s.heard = Math.floor(s.tick); if (L) au._burst(1300, 0.02, 0.035 * L, 7); }
  const g = st.g | 0, jam = st.jam | 0;
  if (g !== S.g || jam !== S.jam) {
    const up = (g & ~S.g) !== 0, stuck = (jam & ~S.jam) !== 0;
    S.g = g; S.jam = jam;
    if (L) {
      au._burst(5200, stuck ? 0.25 : 0.9, 0.05 * L, 0.8, 'highpass');                                     // the sap
      for (let i = 0; i < (stuck ? 3 : 6); i++) au._burst((up ? 900 + i * 130 : 1650 - i * 130) + 90 * (i % 2), 0.045, 0.07 * L, 6, 'bandpass', 0.05 + i * (stuck ? 0.05 : 0.16));
      if (!up || stuck) au._tone(95, 0.12, 0.09 * L, 'triangle', 0.7, stuck ? 0.2 : 1.0);                    // its weight on the lip
    }
  }
  if (s && s.dq > 0.6 && c.currentTime >= S.tap) {
    S.tap = c.currentTime + 1 - 0.5 * Math.min(1, (s.dq - 0.6) / 0.4) * (0.6 + 0.4 * Math.sin(c.currentTime * 7));
    if (L) { au._tone(310 + 60 * Math.sin(c.currentTime * 3.1), 0.05, 0.06 * L, 'triangle', 0.6); au._burst(700, 0.03, 0.05 * L, 3); }
  }
}

// ---- the moving parts, one after another (each small, so that nothing in them is boxed)
function lights(dev, v, f) {
  // 1. the lamps: the slit under each lip and an ember in each niche, as warm as they are set, in the player's hue; they breathe
  // at 0.15 Hz, no step over the light rule, and go out with the power
  pulseStep(dev, 0.15, f);
  const s = v.s, st = dev.st, lamp = c01(st.lamp), live = st.on === false ? 0 : c01(dev.pw * 5);       // (switched off, or its power gone: 0)
  s.live += (live - s.live) * (1 - Math.exp(-Math.min(f.dt, 0.05) * 3));
  if (live === 0 && s.live < 0.004) s.live = 0;
  lampHue(dev, 0.1);
  v.lampDv.uI += glowStep(0.95 * (lamp > 0 ? 0.35 + 0.65 * lamp : 0.06) * s.live * (0.88 + 0.12 * Math.sin(dev.ph)) * dev.glowK - v.lampDv.uI);
}
function grilles(dev, v, f) {
  const st = dev.st, s = v.s, dt = Math.min(f.dt, 0.05);
  // 2. the grilles: drawn up on sap in a second and a half, down on their weight; a stuck one stays half drawn, askew; a shut
  // one trembles with what the tier feels
  s.dq += (c01(st.dq) - s.dq) * (1 - Math.exp(-dt * 1.2));
  const up = st.g | 0, jam = st.jam | 0;
  let moved = v.first;
  for (let i = 0; i < N; i++) {
    const bit = 1 << i, want = (up & bit) || (jam & bit) ? ((jam & bit) ? 0.5 : 1) : 0, o = v.open[i];
    if (o !== want) { const d = dt / 1.5; v.open[i] = want > o ? Math.min(want, o + d) : Math.max(want, o - d * 1.6); moved = true; }
  }
  const shake = f.full && s.dq > 0.25 && s.live > 0.5;
  if (moved || shake || v.shook) {
    const A = v.bars.instanceMatrix.array;
    for (let i = 0; i < N; i++) {
      // drawn up like claws: from its head, its ribs closing as the arch does, into the knot over the glyph - and there it is gone
      const o = v.open[i], m = v.map[i], len = 1 - o * o * (3 - 2 * o), k = len < 0.05 ? 0 : 1, T = TOP - ARCH[m][0];
      IN[0] = nx(m) + ARCH[m][1] * 0.5 * (1 - len) + (shake && o === 0 ? (s.dq - 0.25) * 0.012 * Math.sin(f.t * 21 + i * 2.4) : 0);
      IN[1] = T - HANG; IN[2] = BAR_Z; IN[3] = (jam & 1 << i) ? 0.13 * c01(o * 2) : 0;
      IN[4] = (0.3 + 0.7 * len) * k; IN[5] = len * k * (T - HANG - FLOOR + 0.03) / REACH; IN[6] = k;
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
  s.turn = (s.turn + dt * 6 * s.walk * (1 - bled)) % 1000;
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
// what a woman's way of being in her niche gives the spring, against one on her feet (dev_shelfward.tread, in the page's words)
const gives = (m) => (m === 'walk' || m === 'work' || m === 'call' || m === 'talk' || m === 'hum' ? 1 : m === 'endure' ? -1.5 : m === 'doze' || m === 'despair' ? 0.25 : 0);
function drive(dev, v, f) {
  // 4. where their steps go: heel, push rods, spring. The rods go in a step at a time, and stand while the spring takes no more
  const s = v.s, A = v.scutes.instanceMatrix.array, dt = Math.min(f.dt, 0.05), ease = 1 - Math.exp(-dt * 1.6);
  let net = 0;
  for (let i = 0; i < N; i++) {
    const e = dev.slots[i], m = e && e.last && e.last.hold ? e.last.hold.m : null, in1 = e || dev.occ && dev.occ[i] ? 1 : 0, x = nx(v.map[i]);
    net += gives(m) / N;
    v.here[i] = v.here[i] < 0 ? in1 : in1 > v.here[i] ? Math.min(1, v.here[i] + dt * 0.8) : Math.max(in1, v.here[i] - dt * 0.8);
    v.dip[i] += ((m === 'walk' || m === 'work' ? 0.3 + 0.7 * Math.max(0, Math.sin(f.t * 5.2 + i * 1.9)) : 0.3 * in1) - v.dip[i]) * (1 - Math.exp(-dt * 14));
    const h = v.here[i];
    // the heel of her treadle, on the rods
    IN[0] = x; IN[1] = 0.075 - 0.035 * v.dip[i]; IN[2] = FACE - 0.165; IN[3] = 0.05 * v.dip[i]; IN[4] = 0.3; IN[5] = 0.06; IN[6] = 0.12; put(A, RODS * 2 + i);
    // the tag on her jamb: drawn up into the frame when nobody is there
    IN[0] = x - 0.535; IN[1] = 1.2 + 0.13 * (1 - h); IN[2] = FACE - 0.2; IN[3] = 0.07 * ((i * 3) % 4 - 1.5); IN[4] = h > 0 ? 0.085 : 0; IN[5] = 0.13 * h; IN[6] = h > 0 ? 0.03 : 0; put(A, RODS * 2 + N + i);
    // the blanket, folded at the back of the boards; she has it about her, or the wall has it, while she is there
    IN[0] = x + 0.12; IN[1] = FLOOR; IN[2] = FACE + 1.55 + 0.75 * h; IN[3] = 0; IN[4] = h < 1 ? 0.56 : 0; IN[5] = h < 1 ? 0.13 : 0; IN[6] = h < 1 ? 0.44 : 0; put(A, RODS * 2 + N * 2 + i);
    IN[0] = x + 0.1; IN[1] = FLOOR + 0.12; IN[3] = 0.04; IN[4] *= 0.86; IN[5] *= 0.75; IN[6] *= 0.84; put(A, RODS * 2 + N * 3 + i);
  }
  if (net > 0 && (dev.st.bled || c01(dev.st.w) > 0.95)) net = 0;
  s.drive += (net - s.drive) * ease;
  s.run = (s.run + dt * 0.2 * s.drive + RUN) % RUN;                                         // (metres in: one whole way round)
  const q = s.run / RUN * 90, b = Math.floor(q), c = q - b, in0 = (b + (c < 0.35 ? c / 0.35 : 1)) * RUN / 90;
  for (let k = 0; k < RODS * 2; k++) {
    const side = k & 1 ? 1 : -1, d = ((k >> 1) * RUN / RODS + in0) % RUN, e = Math.min(1, d * 3, (RUN - d) * 3);
    IN[0] = side * (10 - d); IN[1] = 0.025; IN[2] = FACE - 0.18; IN[3] = 0; IN[4] = 0.7 * e; IN[5] = 0.08 * e; IN[6] = 0.09 * e; put(A, k);
  }
  v.scutes.instanceMatrix.needsUpdate = true;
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
  v.glyphDv.uI += glowStep((s.clue ? 0 : 0.85 * dev.glowK * (0.5 + 0.5 * s.live)) - v.glyphDv.uI);
}
function beads(dev, v, f) {
  const st = dev.st, s = v.s, dt = Math.min(f.dt, 0.05);
  // 6. the beads: one lit round the shell for each twelfth of the wind; drops fall in the niches while the spouts run
  const col = v.beads.instanceColor.array, BA = v.beads.instanceMatrix.array;
  v.beadDv.uI += glowStep(0.9 * dev.glowK * (0.5 + 0.5 * s.live) - v.beadDv.uI);
  for (let k = 0; k < BEADS; k++) {
    const a = Math.PI / 2 - (k + 0.5) / BEADS * TAU, want = s.w * BEADS > k + 0.3 ? 1 : 0.06;
    v.lit[k] += (want - v.lit[k]) * (1 - Math.exp(-dt * 2));
    IN[0] = HUB[0] + Math.cos(a) * 0.27; IN[1] = HUB[1] + Math.sin(a) * 0.27; IN[2] = HUB[2] + 0.02; IN[3] = a - Math.PI / 2; IN[4] = IN[5] = IN[6] = 0.8;
    put(BA, k);
    col[k * 3] = col[k * 3 + 1] = col[k * 3 + 2] = v.lit[k];
  }
  if (st.sp || s.sp > 0.01) for (let k = 0; k < N; k++) { v.drip[k] += dt * (0.42 + 0.07 * (k % 5)) * s.live; if (v.drip[k] > 1) v.drip[k] -= 1; }
  s.sp += ((st.sp ? s.live : 0) - s.sp) * (1 - Math.exp(-dt * 1.5));
  for (let k = 0; k < N; k++) {
    const u = v.drip[k], i = k, e = Math.min(1, u * 8, (1 - u) * 6);
    IN[0] = nx(i) + SPOUT[0]; IN[1] = SPOUT[1] - (SPOUT[1] - BASIN[1]) * u * u; IN[2] = SPOUT[2]; IN[3] = 0; IN[4] = IN[5] = IN[6] = s.sp > 0.01 ? 0.55 * s.sp : 0;
    put(BA, BEADS + k);
    const o = (BEADS + k) * 3; col[o] = col[o + 1] = col[o + 2] = 0.45 * e * s.sp;
  }
  v.beads.instanceMatrix.needsUpdate = true; v.beads.instanceColor.needsUpdate = true;
}
function feed(dev, v, f) {
  const s = v.s, dt = Math.min(f.dt, 0.05), run = dev.pwK * s.live;
  // 7. the feed: every twenty seconds a bulge goes the length of the tier (it stands still while the spouts are dry)
  s.ev = (s.ev + dt / 20 * run * s.sp) % 1.1;
  v.feedDv.uBT = s.ev - 0.04; v.feedDv.uGlowI += glowStep(dev.u.uGlowI * (0.3 + 0.7 * s.live) - v.feedDv.uGlowI);
  // the ratchet clicks as fast as the tier walks (its voice, below)
  s.tick = s.turn + 0;
}

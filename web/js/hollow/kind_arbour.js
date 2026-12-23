// kind_arbour.js - the Mending Arbour: half a ribcage grown out of an alcove's wall, bent over a board of its own breastbone.
// One spine roots beside her head, climbs the wall and arches over the length of her to a hooked end; six deep ribs come down
// from it on her left, turn in under her and hold the board; on her right, where the healer stands, they are broken short.
// From the spine hang five three-jointed fingers of bone; between them they bring down a cage of two shells that closes round
// one hurt limb and fills with amber.
//
// WHAT EACH PART SHOWS: the fingers - st.fing (folded up, one resting, all at work) and st.lim (which limb); the cage - st.lim
// and st.cg (its shells swung open or shut); its three bands - st.tie (drawn over the cage, or hanging from the board's rim);
// the amber - the last of st.cg (the resin poured and hard) and st.knit (its light); a white wrap - st.silk (the limb last
// bound); two lit rings - st.clue.set (where the player's rings must stand to guide the setting); the vein from the gland on
// the foot rib up to the cage - the deck's power; the bar under the healer's hands and its two cords - her pull on the splint.
//
// The rock of the alcove's back wall stands half a cell behind the anchor: everything lies before it, round z = -1.
import * as THREE from 'three';
import { hexCol, mergeX, sweep, FLAT, rootFlare, boneKnot, tendonWrap, ribBand, frameAt, latheX, carapace, webbing, tubeGrid } from './biomech.js';
import { TAU, HIVE_GLOW } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { SLOPE, GRIP } from './pose_arbour.js';

const LIE = [0, 0.66, -0.95], STAND = [0.95, 0.05, -1.05];  // where she lies, where the healer stands (as Arbour.body_at)
// (written out here so that it is inlined: a returned number is boxed when it is not)
const k01 = (x) => (typeof x === 'number' && x > 0 ? (x < 1 ? x : 1) : 0);
const lerp = (a, b, k) => a + (b - a) * k;
// a smooth value through [[z, v], ...] (z falling: from her head to her feet)
const along = (K) => (z) => { let i = 0; while (i < K.length - 2 && z < K[i + 1][0]) i++; const k = Math.min(1, Math.max(0, (z - K[i][0]) / (K[i + 1][0] - K[i][0]))); return lerp(K[i][1], K[i + 1][1], k * k * (3 - 2 * k)); };

// the board's top along its middle (a hollow for her back, her shoulders' and her heels' own heights), and how far its edges
// curl up beside her, to where her arms lie
const boardY = along([[-0.3, 0.705], [-0.55, 0.702], [-0.7, 0.678], [-0.84, 0.645], [-1.0, 0.605], [-1.1, 0.575], [-1.4, 0.511], [-1.72, 0.46], [-1.9, 0.44]]), CURL = along([[-0.32, 0.02], [-0.5, 0.055], [-0.74, 0.05], [-0.95, 0.012], [-1.12, 0], [-1.9, 0]]);
const SPINE = [[-0.76, -0.04, 0.3], [-0.84, 0.6, 0.34], [-0.82, 1.3, 0.34], [-0.62, 1.98, 0.2], [-0.3, 2.44, -0.14], [-0.1, 2.62, -0.7], [-0.06, 2.58, -1.3], [-0.12, 2.38, -1.82], [-0.2, 2.06, -2.2], [-0.17, 1.8, -2.24], [-0.1, 1.7, -2.12]];
const BACK = [[-0.12, 0, 0.03], [-0.12, 0, 0.03], [-0.12, 0.02, 0.03], [-0.09, 0.08, 0.05], [-0.04, 0.12, 0.05], [0, 0.13, 0], [0, 0.125, -0.02], [0, 0.1, -0.05], [-0.01, 0.03, -0.09], [0, -0.03, -0.07], [0, -0.03, 0.02]];
const RIDGE = SPINE.map((p, i) => p.map((v, k) => v + BACK[i][k]));
const CURVE = new THREE.CatmullRomCurve3(SPINE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
// the spine over a depth z (its upper run, from her head to the hook): [x, y]
function over(z) { let lo = 0.42, hi = 0.86; for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (CURVE.getPointAt(m).z > z) lo = m; else hi = m; } const p = CURVE.getPointAt(lo); return [p.x, p.y]; }

// the ribs on her left, from the spine out, down, and in under the board: [z at the spine, z at the board, how wide, the side's height]
const DEEP = [[-0.12, -0.42, 0.98, 1.36], [-0.5, -0.64, 1.1, 1.3], [-0.92, -0.93, 1.16, 1.22], [-1.27, -1.17, 1.1, 1.26], [-1.66, -1.42, 0.98, 1.16], [-1.95, -1.62, 0.8, 1.2]]
  .map(([z, zb, w, h]) => { const [x, y] = over(z), m = (z + zb) / 2; return [[x - 0.05, y, z], [x - w * 0.42, y + 0.02, z], [-w * 0.9, (y + h) / 2 + 0.12, z], [-w, h, m], [-w * 0.93, 0.78, m], [-w * 0.66, 0.5, zb], [-0.3, boardY(zb) - 0.13, zb], [-0.04, boardY(zb) - 0.12, zb]]; });
// ... broken short on her right, over the healer's head
const STUB = [[-0.36, 0.62, 2.28], [-0.8, 0.78, 2.3], [-1.22, 0.72, 2.24], [-1.62, 0.5, 2.12]].map(([z, w, yt]) => { const [x, y] = over(z); return [[x + 0.04, y, z], [x + w * 0.45, y + 0.05, z + 0.02], [x + w * 0.85, y - 0.05, z + 0.03], [x + w, yt, z + 0.02]]; });
// the pillar at her right hand's head end, and the foot rib that carries the resin's gland and the rack
const PILLAR = [[0.74, -0.03, 0.28], [0.8, 0.7, 0.33], [0.76, 1.4, 0.33], [0.55, 2.02, 0.2], [0.12, 2.42, -0.1], [-0.2, 2.5, -0.28]];
const FOOT = [[-0.17, 2.1, -2.14], [0.16, 2.12, -2.2], [0.5, 1.84, -2.25], [0.6, 1.3, -2.23], [0.55, 0.8, -2.12], [0.36, 0.46, -1.92], [0.06, 0.36, -1.7]];

const HALFW = along([[-0.3, 0.3], [-0.48, 0.47], [-0.8, 0.54], [-1.08, 0.42], [-1.4, 0.3], [-1.66, 0.24], [-1.84, 0.1]]);
const N = 5, LEN = [0.66, 0.56, 0.34], L0 = LEN[0], L1 = LEN[1];      // the fingers and their three bones
const ROOT = [-0.42, -0.8, -1.14, -1.48, -1.8].map((z, i) => { const [x, y] = over(z); return new THREE.Vector3(x + (i % 2 ? 0.05 : -0.05), y - 0.19 + 0.05 * (i === 4 ? 1 : 0), z); });
// a limb while nobody's own joints can be read (a stand-in's): where the cage begins, where it ends
const LIMB = [null, [[-0.365, 0.885, -0.51], [-0.43, 0.876, -0.69]], [[0.365, 0.885, -0.51], [0.43, 0.876, -0.69]], [[-0.12, 0.935, -1.13], [-0.12, 0.893, -1.35]], [[0.12, 0.935, -1.13], [0.12, 0.893, -1.35]]];
const JOINT = ['', 'elbowL', 'elbowR', 'kneeL', 'kneeR'];
const REST = [[-0.24, 1.98, -1.0], [-0.24, 1.93, -1.24]];    // the cage with no limb to hold: open, drawn up under the spine

// the cage's section: a square with round shoulders, as her limbs are (a: from its top round to one side; h: its half)
const HB = 0.125, LB = 0.24;                                 // (built for this half and this length; scaled a little to her limb)
const sq = (a, h) => { const s = Math.sin(a), c = Math.cos(a); return [h * Math.sign(s) * Math.abs(s) ** 0.38, h * Math.sign(c) * Math.abs(c) ** 0.38]; };
const HINGE = HB * 1.1;
const SKIN = { shell: N * 3, bar: N * 3 + 2, wrap: N * 3 + 3, prop: N * 3 + 4, rack: N * 3 + 5, held: N * 3 + 7 };
// the rack: a peg of bone with the rolls of clot-silk on it, and the hook below where the splints lie; the way a finger brings one
const PEG = [0.66, 1.14, -2.18], PITCH = 0.066, HOOK = [0.6, 0.975, -2.0], WAY = [-0.25, 1.9, -1.6], SPLINT = 0.27;
// one finger bone: a waisted shaft between two knuckled heads (the last ends in a blunt pad: these hands set bones)
const phalanx = (L, r, last, k, near) => sweep([[0, 0, 0], [0.016, L * 0.5, 0.01], [0, L, 0]], (t) => r * (0.66 + 0.85 * Math.exp(-(((t - 0.07) / 0.09) ** 2)) + (last ? 0.62 : 0.55) * Math.exp(-(((t - 0.94) / 0.08) ** 2))) * (t < 0.01 || t > 0.99 ? 0.6 : 1),
  { radial: near ? 5 : 4, cap: true, aK: k, profile: FLAT(0.82), ts: near ? [0, 0.05, 0.14, 0.26, 0.76, 0.93, 1] : [0, 0.1, 0.5, 1] });
function shell(sg, k, near) {
  const out = [], P = (a, y, d = 0) => { const p = sq(a, HB + d); return [sg * p[0], y, p[1]]; };
  const ys = near ? [0.012, 0.066, 0.118, 0.178, 0.228] : [0.02, 0.12, 0.22];
  ys.forEach((y, i) => {
    const a1 = 1.86 - 0.14 * ((i * 2 + (sg > 0 ? 1 : 0)) % 3), pts = []; for (let j = 0; j <= 6; j++) pts.push(P(0.03 + (a1 - 0.03) * j / 6, y + 0.006 * Math.sin(j * 1.1 + i), 0.004 * (i % 2)));
    out.push(sweep(pts, (t) => 0.0125 * (1.15 - 0.6 * t + 0.35 * Math.exp(-((t / 0.1) ** 2))), { radial: near ? 5 : 3, nseg: near ? 8 : 4, cap: true, profile: FLAT(0.5), up: [0, 1, 0], aK: k }));
  });
  // the hinge's half along its top, and the keel that ties the ribs down her limb's side
  out.push(sweep([[sg * 0.012, -0.012, HINGE + 0.012], [sg * 0.016, 0.12, HINGE + 0.026], [sg * 0.012, LB + 0.012, HINGE + 0.012]], 0.013, { radial: 5, nseg: near ? 7 : 2, cap: true, knot: 0.055, aK: k }));
  out.push(sweep([P(1.35, 0.0, 0.008), P(1.5, 0.12, 0.014), P(1.3, LB, 0.008)], (t) => 0.007 + 0.006 * Math.sin(Math.PI * t), { radial: 4, nseg: near ? 5 : 2, cap: true, aK: k }));
  return mergeX(out);
}
function moving(near) {
  const out = [];
  for (let k = 0; k < N * 3; k++) out.push(phalanx(LEN[k % 3], [0.036, 0.029, 0.021][k % 3], k % 3 === 2, k, near));
  out.push(shell(1, SKIN.shell, near), shell(-1, SKIN.shell + 1, near));
  // the healer's bar, 1 long between her two hands, its ends drawn out and turned up to the cords
  out.push(sweep([[-0.05, -0.2, -0.03], [-0.014, -0.17, -0.01], [0, -0.05, -0.002], [0, 0.5, -0.006], [0, 1.05, -0.002], [-0.014, 1.17, -0.01], [-0.05, 1.2, -0.03]].map(([x, y, z]) => [x, y, z]), (t) => 0.017 + 0.008 * Math.cos(t * TAU * 3) * Math.sin(Math.PI * t) - 0.008 * Math.abs(2 * t - 1) ** 6, { radial: near ? 6 : 4, nseg: near ? 20 : 6, cap: true, aK: SKIN.bar }));
  // clot-silk round a limb: a flat band wound three times round a limb of half HB
  const w = [], nw = near ? 26 : 9; for (let i = 0; i <= nw; i++) { const a = i / nw * TAU * 3.25, p = sq(a, HB); w.push([p[0], 0.115 * i / nw, p[1]]); }
  out.push(sweep(w, 0.021, { radial: 4, nseg: near ? 26 : 9, cap: true, profile: FLAT(0.16), up: [0, 1, 0], aK: SKIN.wrap }));
  // the prop under a raised limb: a forked bone 1 high, its fork the cradle
  out.push(sweep([[0, 0, 0], [0.02, 0.5, 0], [0, 0.9, 0]], (t) => 0.034 - 0.014 * Math.sin(Math.PI * t), { radial: near ? 6 : 4, nseg: near ? 5 : 2, aK: SKIN.prop }),
    sweep([[-0.085, 0.99, 0], [-0.055, 0.945, 0], [0, 0.93, 0], [0.055, 0.945, 0], [0.085, 0.99, 0]], (t) => 0.021 * Math.sin(Math.PI * (0.16 + 0.68 * t)), { radial: 5, nseg: near ? 7 : 3, cap: true, aK: SKIN.prop }));
  // the splints, each its own: two on the hook, one in a finger's hold or on the limb (along z from 0)
  for (let i = 0; i < 3; i++) out.push(sweep([[-0.012, 0.008, -SPLINT / 2], [0, 0, 0], [-0.012, 0.008, SPLINT / 2]], (t) => 0.016 * Math.min(1, t * 5 + 0.2, (1 - t) * 5 + 0.2), { radial: 4, nseg: near ? 5 : 2, cap: true, profile: FLAT(0.42), aK: SKIN.rack + i }));
  return mergeX(out);
}
function shapes(g) {
  if (g.arbMove) return;
  g.arbMove = moving(true); g.arbMoveFar = moving(false);
  // the amber: a sleeve inside the shells, lobed where it ran between the ribs
  const prof = []; for (let j = 0; j < 16; j++) prof.push(sq(-j / 16 * TAU, 1));     // (this way round its outside faces out)
  g.arbAmber = sweep([[0, 0.004, 0], [0, LB * 0.5, 0], [0, LB - 0.004, 0]], (t) => 0.112 + 0.0035 * Math.cos(t * TAU * 4.5) - 0.004 * Math.abs(2 * t - 1) ** 12, { profile: prof, nseg: 12, up: [0, 0, 1] });
  // a roll of clot-silk, wound on nothing, its axis along the peg
  const wind = []; for (let i = 0; i <= 15; i++) { const a = i / 15 * TAU * 2.4, r = 0.026 + 0.018 * i / 15; wind.push([0, r * Math.cos(a), r * Math.sin(a)]); }
  g.arbRoll = sweep(wind, 0.026, { radial: 4, nseg: 9, cap: true, profile: FLAT(0.3), up: [1, 0, 0] });
  const ring = []; for (let i = 0; i < 24; i++) { const p = sq(i / 24 * TAU, HB + 0.02); ring.push([p[0], 0, p[1]]); }
  g.arbMark = sweep(ring, 0.0075, { closed: true, radial: 4, nseg: 28, up: [0, 1, 0] });
}

const KIND = {
  tier: 'standard', at: [0, 1.1, -1], far: true, batch: false,
  seats: [seat(LIE[0], LIE[1], LIE[2], Math.PI), seat(STAND[0], STAND[1], STAND[2], Math.PI / 2)], pose: ['arbour', 'healer'],
  origin: LIE.map((v, i) => (v + STAND[i]) / 2),           // (the server's tile places the model by the middle of its places: g.ax)
  standin: { on: 'endure', off: 'doze', night: 'doze', mix: [['sag', 0.2]] },
  demo: { st: { lim: 3, knit: 0.45, cg: 1, fing: 0.25, tie: 1, silk: 2, roll: 3, spl: 1 }, st2: { lim: 3, knit: 0, cg: 0.5, fing: 1, tie: 0, silk: 2, roll: 3, spl: 2, clue: { set: [[0.3, 0.75], [0.5, 0.5]] } }, occ: 2 },
  reads: ['lim', 'knit', 'cg', 'fing', 'tie', 'silk', 'roll', 'spl'],
  in: [0.9, 1.2, -2.15],                                   // (where silk, splints and resin come in: the rack at the foot rib)
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.3, 5.2, 0.16, 0.12, 0.95], detail: [0.12, 1.0, -0.95, 1.7, 0.12, 0.6], cam: [4.8, 1.9, -0.15],
  beacons: [[0, 1.0, -1.1, 0.9, '#ffb04a', (d) => (0.25 + 0.75 * k01(d.st.knit)) * d.glowK], [-0.05, 2.35, -1.2, 0.4, 'glow']],
  pick: [[-0.6, 0.3, -1.85, 0.6, 1.1, 0.2], [-0.5, 1.75, -2.35, 0.5, 2.75, 0.4], [-1.15, 0.4, -2.0, -0.75, 2.4, 0.4]],
  service: { resin: ['pour', [0.6, 1.5, -2.2], 'canister'], carry: ['lift', [0.82, 1.16, -2.17], 'clot_silk'], splint: ['lift', [0.62, 1.02, -2.06], null], _: ['tend', [0.57, 1.2, -2.2]] },
  sound: { r: 12, fn: 'arbour' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], cart = [], vein = [], hue = (n, f) => (far ? f : n);
    // the spine: a dark segmented back, the vertebrae standing out of its ridge in one pale line
    chitin.push(carapace(SPINE, (t) => 0.17 - 0.115 * t ** 1.4, { n: hue(14, 8), q: hue(0.55, 0.4), keel: 0.16, flare: 0.2, up: [-1, 0.2, 0.2] }));
    if (far) bone.push(sweep(RIDGE, (t) => 0.075 - 0.04 * t, { radial: 4, nseg: 14, knot: 0.3 }));
    else {
      bone.push(sweep(RIDGE, (t) => 0.056 - 0.03 * t, { radial: 5, nseg: 46, knot: 0.17, cap: true }));
      for (let i = 0; i < 24; i++) {                       // the vertebrae's spines, raked back toward the root, each a little its own way
        const t = 0.04 + i * 0.0385, F = frameAt(RIDGE, t, { up: [-1, 0.6, 0.2] }), k = (1.15 - 0.75 * t) * (0.85 + 0.3 * ((i * 7) % 5) / 4), at = (n, b, a) => [0, 1, 2].map((c) => F.P.getComponent(c) + (F.N.getComponent(c) * n + F.B.getComponent(c) * b + F.T.getComponent(c) * a) * k);
        bone.push(sweep([at(0.02, 0, 0), at(0.09, 0, -0.035), at(0.15, 0, -0.1)], (u) => 0.03 * k * (1.05 - u), { radial: 4, nseg: 2, profile: FLAT(0.45), up: [F.T.x, F.T.y, F.T.z] }));
        if (i % 2) for (const b of [-1, 1]) bone.push(sweep([at(0, b * 0.03, 0), at(-0.02, b * 0.11, -0.03)], (u) => 0.024 * k * (1.1 - 0.7 * u), { radial: 3, nseg: 1, cap: true }));
      }
    }
    chitin.push(rootFlare([-0.76, 0, 0.26], [0, 1, 0], 0.17, { q: hue(0.75, 0.4), seed: 4, spread: 1.9, h: 0.36, seg: 14, nv: 5, roots: 5 }));
    bone.push(sweep([[-0.15, 1.76, -2.2], [-0.09, 1.69, -2.1], [-0.05, 1.7, -1.97], [-0.06, 1.8, -1.9]], (t) => 0.048 * (1.02 - t), { radial: hue(6, 4), nseg: hue(7, 3), cap: true, profile: FLAT(0.8) }));
    // the ribs: deep on her left, every one down and in under the board
    DEEP.forEach((p, i) => (i % 2 ? sinew : bone).push(ribBand(p, [0.05, 0.058, 0.064, 0.056, 0.05, 0.042][i], { q: hue(0.7, 0.4), segs: 5, radial: 7, tip: 0.62, keel: 0.35, keelSide: -1, twist: 0.18, up: [0, 0, 1], aK: i })));
    STUB.forEach((p, i) => (i % 2 ? bone : chitin).push(ribBand(p, [0.046, 0.054, 0.05, 0.042][i], { q: hue(0.7, 0.4), segs: 7, tip: 0.35, keel: 0.35, up: [0, 0, 1], aK: 7 + i })));
    chitin.push(sweep(PILLAR, (t) => 0.095 - 0.045 * t + 0.02 * Math.exp(-((t / 0.08) ** 2)), { radial: hue(9, 5), nseg: hue(20, 9), profile: FLAT(0.74), knot: 0.24 }), rootFlare([0.74, 0, 0.26], [0, 1, 0], 0.1, { q: hue(0.7, 0.35), seed: 9, spread: 2, h: 0.24, seg: 10, nv: 4, roots: 4 }));
    chitin.push(ribBand(FOOT, 0.06, { q: hue(0.7, 0.4), segs: 5, tip: 0.7, keel: 0.35, up: [0, 0, 1], aK: 12 }));
    // the web between her left ribs, drawn tight and torn short of the board
    for (const i of far ? [1, 3] : [0, 1, 2, 3]) { const cut = i === 2 ? 5 : 6; chitin.push(webbing(DEEP[i].slice(1, cut), DEEP[i + 1].slice(1, cut), { q: 1, nu: hue(12, 5), nv: hue(4, 2), sag: 0.09, sagDir: [0.9, 0.2, 0], ties: 3 })); }
    // the board: her weight on a hide drawn over the breastbone, the breastbone a dark hull the ribs grow into
    const Z = (t) => -0.3 - 1.56 * t, hull = []; for (let i = 0; i <= 8; i++) { const z = Z(i / 8); hull.push([-0.01, boardY(z) - 0.088 - 0.03 * (i / 8) ** 3, z]); }
    chitin.push(tubeGrid(hull, (t, a) => { const w = HALFW(Z(t)) * (t < 0.01 ? 0.72 : 1), d = Math.sin(a) > 0 ? 0.075 : 0.05; return 1 / (Math.abs(Math.cos(a) / w) ** 3 + Math.abs(Math.sin(a) / d) ** 3) ** (1 / 3); }, { nseg: hue(16, 7), radial: hue(18, 10), minRadial: 8, cap: true, up: [1, 0, 0] }));
    const edge = (s, k, up = 1, n = 9) => { const o = []; for (let i = 0; i <= n; i++) { const z = Z(0.02 + 0.93 * i / n); o.push([s * HALFW(z) * k, boardY(z) - 0.008 + CURL(z) * up, z]); } return o; };
    bone.push(webbing(edge(-1, 0.56, 0), edge(1, 0.56, 0), { q: 1, nu: hue(18, 8), nv: hue(3, 3), sag: 0.012, sagDir: [0, -1, 0], ties: 7 }));
    for (const s of [-1, 1]) bone.push(webbing(s < 0 ? edge(-1, 0.98) : edge(1, 0.56, 0), s < 0 ? edge(-1, 0.56, 0) : edge(1, 0.98), { q: 1, nu: hue(14, 6), nv: hue(2, 3), sag: 0.02, sagDir: [0, -1, 0], ties: 7 }));
    chitin.push(rootFlare([0.02, 0, -0.62], [0, 1, 0], 0.13, { q: hue(0.75, 0.4), seed: 14, spread: 2.3, h: 0.6, seg: 12, nv: 6, roots: 5 }));
    // its last piece runs out to a hooked foot in the floor
    chitin.push(ribBand([[0, boardY(-1.7) - 0.09, -1.7], [-0.02, 0.36, -1.98], [-0.05, 0.16, -2.18], [-0.04, -0.03, -2.2]], 0.06, { q: hue(0.7, 0.4), tip: 0.55, segs: 10, up: [1, 0, 0] }));
    if (!far) {
      // six pale bars of cartilage across the breastbone, proud of the hide at its two edges only
      for (let i = 0; i < 6; i++) { const z = -0.46 - i * 0.2 + 0.02 * (i % 3), w = HALFW(z) * 1.01, y = boardY(z), u = CURL(z); cart.push(ribBand([[-w, y - 0.04 + u, z], [-w * 0.93, y - 0.004 + u, z - 0.01], [-w * 0.55, y - 0.02, z - 0.015], [0, y - 0.03, z - 0.02], [w * 0.55, y - 0.02, z - 0.015], [w * 0.93, y - 0.004 + u, z - 0.01], [w, y - 0.04 + u, z]], 0.02, { q: 0.62, segs: 12, tip: 0.8, head: 1, up: [0, 0, 1], keel: 0.1 })); }
      // under her head nothing solid: a net of cartilage between two horns of the board
      const h = (s) => [[s * 0.2, 0.64, -0.4], [s * 0.3, 0.585, -0.24], [s * 0.31, 0.575, 0.0], [s * 0.24, 0.59, 0.2]];
      for (const s of [-1, 1]) cart.push(sweep(h(s), (t) => 0.026 - 0.015 * t, { radial: 6, nseg: 9, cap: true }));
      cart.push(sweep([[-0.29, 0.512, -1.41], [-0.16, 0.532, -1.44], [0.16, 0.532, -1.44], [0.29, 0.512, -1.41]], 0.026, { radial: 6, nseg: 6 }));      // (where her heels lie)
      cart.push(webbing(h(-1).slice(1), h(1).slice(1), { q: 1, nu: 8, nv: 6, sag: 0.03, ties: 4 }));
      // the rim on the healer's side: a rail, and the two claws her bar lies in when there is nothing to hold
      bone.push(sweep([[0.36, 0.72, -0.36], [0.55, 0.735, -0.52], [0.625, 0.74, -0.8], [0.625, 0.735, -1.1], [0.6, 0.72, -1.4], [0.42, 0.6, -1.64], [0.2, 0.46, -1.76]], (t) => 0.02 + 0.006 * Math.sin(t * 19) - 0.008 * (2 * t - 1) ** 4, { radial: 6, nseg: 20, cap: true }));
      for (const [x, z] of [[0.62, -0.74], [0.61, -1.36]]) bone.push(sweep([[x - 0.03, 0.7, z], [x + 0.045, 0.73, z], [x + 0.07, 0.785, z], [x + 0.05, 0.835, z]], (t) => 0.022 - 0.014 * t, { radial: 5, nseg: 7, cap: true }));
      for (const [z, w] of [[-0.62, 0.5], [-0.95, 0.5], [-1.28, 0.38]]) cart.push(sweep([[0.622, 0.725, z], [w, boardY(z) - 0.1, z + 0.01], [w * 0.4, boardY(z) - 0.13, z]], (t) => 0.021 + 0.012 * t, { radial: 5, nseg: 5 }));
      // the knuckles the fingers hang from; a broken rib bound; knots where rib, pillar and foot meet the spine
      // each finger hangs from a spur of the spine: a ridged blade that dives out of it and comes to a claw beside the joint
      ROOT.forEach((p, i) => { const w = i % 2 ? 1 : -1; bone.push(sweep([[p.x - w * 0.03, p.y + 0.2, p.z + 0.09], [p.x, p.y + 0.1, p.z + 0.03], [p.x + w * 0.005, p.y, p.z - 0.005], [p.x + w * 0.05, p.y - 0.09, p.z - 0.06]], (t) => 0.056 * (1 - 0.86 * t * t) * (1 + 0.16 * Math.cos(t * 17)), { radial: 5, nseg: 4, cap: true, profile: FLAT(0.6), up: [1, 0, 0] })); });
      bone.push(boneKnot([-0.16, 2.46, -0.24], 0.1, { q: 0.5, seed: 8, sx: 1.3 }), boneKnot([-0.13, 2.08, -2.13], 0.075, { q: 0.4, seed: 18 }));
      sinew.push(tendonWrap(DEEP[3], 0.36, 0.5, 0.05, { q: 0.55, turns: 3.4 }), tendonWrap(STUB[1], 0.78, 0.97, 0.034, { q: 0.5, turns: 3 }));
      // the resin's gland on the foot rib, in its claws, its vein up the rib and along under the spine to where the cage comes down
      chitin.push(carapace([[0.57, 1.31, -2.2], [0.62, 1.4, -2.19], [0.625, 1.52, -2.19], [0.56, 1.64, -2.22]], (t) => 0.03 + 0.062 * Math.sin(Math.PI * (0.12 + 0.8 * t)), { n: 4, q: 0.6, keel: 0.1, flare: 0.3 }));
      vein.push(sweep([[0.6, 1.3, -2.15], [0.66, 1.42, -2.11], [0.665, 1.54, -2.12], [0.57, 1.72, -2.18], [0.44, 1.9, -2.19], [0.15, 2.06, -2.13], [-0.1, 1.98, -2.02], [-0.11, 2.22, -1.74], [-0.06, 2.42, -1.3], [-0.08, 2.46, -1.12]], (t) => 0.0115 - 0.005 * t, { radial: 4, nseg: 26, aT: 'metres' }));
      vein.push(sweep(DEEP[2].slice(0, 6).map((p) => [p[0] * 0.95 + 0.01, p[1] - 0.05, p[2] + 0.03]), 0.006, { radial: 3, nseg: 16, aT: 'metres' }));
      // the rack below it: a hooked bone where the splints lie
      bone.push(sweep([[0.56, 1.0, -2.17], [0.66, 0.94, -2.12], [0.68, 0.93, -1.98], [0.62, 0.95, -1.88], [0.57, 1.0, -1.88]], (t) => 0.02 * Math.min(1, (1.06 - t) * 3), { radial: 5, nseg: 11, cap: true }));
      bone.push(sweep([[0.55, 1.1, -2.21], [0.64, 1.125, -2.19], [0.8, 1.142, -2.17], [0.94, 1.16, -2.15], [0.965, 1.215, -2.15]], (t) => 0.02 - 0.013 * t, { radial: 5, nseg: 9, cap: true }));   // (the peg)
      // the root the whole of it stands on, grown over the block it came from
      chitin.push(latheX([[0.87, -0.03], [0.74, 0.075], [0.4, 0.1], [0, 0.12]], { seg: 10 }));
      // the healer's step, grown out of the board's root
      chitin.push(latheX([[0.27, -0.02], [0.26, 0.03], [0.21, 0.048], [0, 0.044]], { seg: 16 }).translate(STAND[0], 0, STAND[2]), sweep([[0.14, 0.1, -0.68], [0.36, 0.045, -0.82], [0.56, 0.02, -0.98], [0.8, 0.01, -1.04]], (t) => 0.05 - 0.02 * t, { radial: 5, nseg: 7, profile: FLAT(0.6) }));
    }
    return far ? { base: { bone, chitin, sinew } } : { base: { bone, chitin, sinew, cart }, sap: { vein } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.moveDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.06, uBones: v.bones };
    const fm = D._mesh(S.g.arbMove, S.m.mv('bone', 'SKIN'), v.moveDv, v.grp);
    fm.frustumCulled = false; D._farGeo(v, fm, S.g.arbMoveFar);
    v.sapDv = { uColor: hexCol('#ffb04a'), uI: 0, uSpeed: 0.12, uSpacing: 0.5, uWidth: 0.2, uAmp: 0.35 };
    D._static(dev, v, 'sap', near);
    for (const st of v.statics) if (st.part === 'sap') st.mesh.userData.dv = v.sapDv;
    v.cage = new THREE.Group(); v.cage.matrixAutoUpdate = false; near.add(v.cage);
    v.amber = new THREE.Group(); v.cage.add(v.amber);
    v.amberDv = { uLL: dev.u.uLL, uI: 0.01, uGrow: 0.01, uSeed: dev.seed % 11, uVeinC: hexCol('#ffb04a') };
    D._mesh(S.g.arbAmber, S.m.resinF, v.amberDv, v.amber).renderOrder = 9;
    v.markDv = { uColor: hexCol('#ffe6a8'), uI: 0.001 };
    v.marks = D._inst(S.g.arbMark, S.m.glow, v.markDv, 2, v.cage); v.marks.renderOrder = 10;
    v.rolls = D._inst(S.g.arbRoll, S.m.bone, dev.u, 5, near); v.rolls.instanceMatrix.array.fill(0);
    v.cords = D._flex(CORDS, 6, 4, S.m.sinew, dev.u, v.att);
    const V = () => new THREE.Vector3(0.5, 0.5, 0.5);
    v.a = V(); v.b = V(); v.c = V(); v.w = V(); v.e = V(); v.p = V(); v.gl = V(); v.gr = V();
    v.tip = ROOT.map((r) => new THREE.Vector3(r.x - 0.5, r.y - 0.8, r.z));
    v.G = Float64Array.from([0.61, 0.97, -0.81, 0.61, 0.97, -1.29]);
    v.F = new Float64Array(48);                              // frames of a place on a limb: [X, Y, Z, origin, half, length]; the cage's at 0, the wrap's at 16
    // (it comes into view as the hive has it: a cage long closed is closed, not on its way down)
    const t = dev.st || {}, e = 0.01, L = Math.min(4, Math.max(0, t.lim | 0)), B = Math.min(4, Math.max(0, t.silk | 0)), cg = k01(t.cg);
    v.s = { fing: e + 0.98 * k01(t.fing), cg: e + 0.98 * cg, knit: e + 0.98 * k01(t.knit), fill: cg > 0.9 ? 0.99 : e, hold: L ? 0.99 : e, tie: t.tie ? 0.99 : e, wrap: B ? 0.99 : e, creak: 0.5, pass: 0.001, bead: 0.001 };
    v.at = L; v.on = B;
    // the rack: its pieces there (0..1 each: four rolls, two splints), what a finger is bringing (1 a roll, 2 a splint)
    const n0 = Math.min(4, Math.max(0, t.roll | 0)), n1 = Math.min(2, Math.max(0, t.spl | 0));
    v.R = new Float64Array(6); for (let i = 0; i < 6; i++) v.R[i] = (i < 4 ? i < n0 : i - 4 < n1) ? 0.99 : 0.001;
    v.n0 = n0; v.n1 = n1; v.sk = B; v.f0 = k01(t.fing); v.item = 0; v.kept = 0;
    v.T = new Float64Array(24);
    const m4 = new THREE.Matrix4(); v.marks.setMatrixAt(0, m4); v.marks.setMatrixAt(1, m4);
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, live = st.on !== false ? k01(dev.pw * 5) : 0, run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;
    const k1 = 1 - Math.exp(-dt * 1.6), lim = Math.min(4, Math.max(0, st.lim | 0)), silk = Math.min(4, Math.max(0, st.silk | 0));
    s.fing += (k01(st.fing) * run - s.fing) * k1;
    s.cg += (k01(st.cg) - s.cg) * k1;
    s.knit += (k01(st.knit) - s.knit) * k1;
    s.fill += (Math.min(1, Math.max(0, (k01(st.cg) - 0.72) / 0.18)) - s.fill) * (1 - Math.exp(-dt * 0.7));
    s.tie += ((st.tie ? 1 : 0) - s.tie) * k1;
    // the cage goes from limb to limb by way of its rest: up, open, across, down
    const go = v.at === lim && lim > 0 ? 1 : 0, st1 = dt * 0.7;
    s.hold += Math.max(-st1, Math.min(st1, go - s.hold));
    if (v.at !== lim && s.hold <= 0.02) v.at = lim;
    const wr = v.on === silk && silk > 0 && !(v.item === 1 && s.pass < 0.85) ? 1 : 0;            // (the wrap: laid on, or gone, in a second and a half)
    s.wrap += Math.max(-st1, Math.min(st1, wr - s.wrap));
    if (v.on !== silk && s.wrap <= 0.02) v.on = silk;
    pulseStep(dev, 0.3, f);
    const T = v.T; T[9] = 0.5 + 0.5 * Math.sin(dev.ph);
    // (the vein: brighter and quicker while the resin runs to the cage.  Its way is summed up, so a change of pace never jumps)
    const pour = 4 * s.fill * (1 - s.fill), glow = (0.6 + 0.9 * pour) * run - v.sapDv.uI;
    v.sapDv.uI += glow > 0.2 ? 0.2 : glow < -0.2 ? -0.2 : glow;
    s.bead = (s.bead + (0.02 + 0.16 * run + 0.3 * run * pour) * dt) % 0.5; v.sapDv.uSpeed = s.bead / Math.max(0.01, f.t % 3600);
    const look = dev.cfg && typeof dev.cfg.resin === 'string' ? dev.cfg.resin : '#ffb04a';
    if (look !== v.resin) { v.resin = look; if (/^#[0-9a-f]{6}$/i.test(look)) { v.sapDv.uColor = hexCol(look); v.amberDv.uVeinC = hexCol(look); } v.hue = ''; }   // (the Looks' resin glow)
    // (one light in all of it: its seams burn the resin's colour too, until the player's Looks give them another)
    if (v.hue !== dev.look.hue) { v.hue = dev.look.hue; if (v.hue === HIVE_GLOW) { const c = v.sapDv.uColor, g = dev.u.uGlowC; g.r = c.r; g.g = c.g; g.b = c.b; } }
    const her = f.full ? D._model(first(f.occ, 0)) : null, h1 = first(f.occ, 1), heal = f.full ? D._model(h1) : null;
    T[0] = f.t; T[2] = 1 - Math.exp(-dt * 5); T[3] = s.fing; T[5] = TAU * (h1 ? 0.15 : 0.3); T[6] = lit; T[8] = dt;
    if (go || !v.at) place(D, dev, v, her, v.at, 0);         // (leaving a limb it stands still while she draws the limb out)
    place(D, dev, v, her, v.on, 16);
    cloth(D, dev, v, her, v.at, 0, 19); cloth(D, dev, v, her, v.on, 16, 21);
    T[1] = h1 ? 1 : 0;
    cage(v); T[7] = run; stores(v, st, lim, silk); grips(D, dev, v, heal, lim);
    for (let i = 0; i < N; i++) finger(D, dev, v, i, f.full);
    if (!f.full) return;
    cords(D, dev, v); v.cords.commit();
    lights(dev, v);
  },

  hx(D, dev, v, s, out) { out.lim = dev.st.lim | 0; out.u = k01(dev.st.knit) / 0.8; },
  onFx() {},
};
// ---- frame()'s parts, each its own function with its numbers in v.T and v.F and its arithmetic written out: a computed
// number handed to a helper that is not inlined is boxed, and nothing here may allocate
const CORDS = N + 2 + 3 + 1;                                // the fingers' tendons, the healer's two cords, three bands, the resin's thread

// the frame of the cage (or of the wrap) on limb L, into v.F from o: +y down the limb, +z away from the board, her own joint's
function place(D, dev, v, m, L, o) {
  const F = v.F, p = v.p, a = v.a, b = v.b, c = v.c, j = m && L ? m.j[JOINT[L]] : null;
  let half = L > 2 ? 0.112 : 0.123;
  c.x = 0; c.y = 1; c.z = 0;
  if (j) {
    const B = m.B, len = L < 3 ? B.lowerArm : B.shinLen, w = L < 3 ? Math.max(B.armW, B.armD) : B.shinW, t0 = L < 3 ? 0.17 : 0.22, t1 = L < 3 ? 0.74 : 0.8;
    half = w * m.s * 0.5 + 0.018;
    p.x = 0; p.y = -len * t0; p.z = 0; j.localToWorld(p); D._toLocal(dev, p, a);
    p.x = 0; p.y = -len * t1; p.z = 0; j.localToWorld(p); D._toLocal(dev, p, b);
    p.x = 0; p.y = -len * t0; p.z = -1; j.localToWorld(p); D._toLocal(dev, p, c);
    c.x -= a.x; c.y -= a.y; c.z -= a.z;
  } else if (L) { const P = LIMB[L]; a.x = P[0][0]; a.y = P[0][1]; a.z = P[0][2]; b.x = P[1][0]; b.y = P[1][1]; b.z = P[1][2]; }
  else { a.x = REST[0][0]; a.y = REST[0][1]; a.z = REST[0][2]; b.x = REST[1][0]; b.y = REST[1][1]; b.z = REST[1][2]; }
  let yx = b.x - a.x, yy = b.y - a.y, yz = b.z - a.z;
  const len = Math.max(0.05, Math.sqrt(yx * yx + yy * yy + yz * yz)); yx /= len; yy /= len; yz /= len;
  const d = c.x * yx + c.y * yy + c.z * yz; let zx = c.x - d * yx, zy = c.y - d * yy, zz = c.z - d * yz;
  const l = 1 / Math.max(1e-5, Math.sqrt(zx * zx + zy * zy + zz * zz)); zx *= l; zy *= l; zz *= l;
  F[o] = yy * zz - yz * zy; F[o + 1] = yz * zx - yx * zz; F[o + 2] = yx * zy - yy * zx;
  F[o + 3] = yx; F[o + 4] = yy; F[o + 5] = yz; F[o + 6] = zx; F[o + 7] = zy; F[o + 8] = zz;
  F[o + 9] = a.x; F[o + 10] = a.y; F[o + 11] = a.z; F[o + 12] = half; F[o + 13] = len;
}
// a long skirt over the limb of frame o: how far its front lies above the limb's middle into v.T[t], 1 into v.T[t + 1] (else 0, 0)
function cloth(D, dev, v, m, L, o, t) {
  const F = v.F, T = v.T, p = v.p, S = m && L > 2 ? m.skirts : null;
  T[t] = 0; T[t + 1] = 0;
  if (S) for (let k = 0; k < S.length; k++) {
    const sk = S[k], q = ((sk.segs - 1) * 8 + 2) * 12;      // (its last ring's front, from the knees to the hem)
    let ya = 0, za = 0, yb = 0, zb = 0;
    for (let e = 0; e < 2; e++) {
      p.x = 0; p.y = sk.pos[q + e * 9 + 1]; p.z = sk.pos[q + e * 9 + 2]; sk.mesh.localToWorld(p); D._toLocal(dev, p, p);
      const x = p.x - F[o + 9], y = p.y - F[o + 10], z = p.z - F[o + 11], u = F[o + 3] * x + F[o + 4] * y + F[o + 5] * z, w = F[o + 6] * x + F[o + 7] * y + F[o + 8] * z;
      if (e) { yb = u; zb = w; } else { ya = u; za = w; }
    }
    if (yb < 0.02 || yb - ya < 0.05) continue;             // (its hem is above the place)
    const g = (zb - za) / (yb - ya), z0 = za - ya * g, z1 = z0 + F[o + 13] * g, hi = z0 > z1 ? z0 : z1;
    if (hi > T[t]) T[t] = hi;
    T[t + 1] = 1;
  }
}
// the cage at its place (held up under the spine by 1 - hold), its two shells swung by st.cg, the prop under it, the wrap
function cage(v) {
  const F = v.F, s = v.s, T = v.T, h = s.hold * s.hold * (3 - 2 * s.hold), lift = 1 - h;
  const ox = F[9] + (REST[0][0] - F[9]) * lift * lift, oy = F[10] + (REST[0][1] - F[10]) * lift + 0.5 * h * lift, oz = F[11] + (REST[0][2] - F[11]) * lift;
  const kx = (F[12] + 0.022) / HB, ky = F[13] / LB, g = Math.min(1, Math.max(0, (s.cg - 0.2) / 0.68)), shut = g * g * (3 - 2 * g) * h, zh = HINGE, inner = v.at === 1 || v.at === 3 ? 0 : 1;
  // over a long skirt it cannot go round the limb: it closes flat upon the cloth above it, a saddle of amber and bone
  const kz = kx * (1 - 0.68 * h * T[20]), on = h * T[20] * (T[19] + 0.12 * kz + 0.014);
  T[10] = ox + F[6] * on; T[11] = oy + F[7] * on; T[12] = oz + F[8] * on; T[13] = kx; T[14] = ky; T[15] = kz;
  for (let i = 0; i < 2; i++) {
    const E = v.bones[SKIN.shell + i].elements, ang = (i === inner ? 0.16 : 1.3) * (1 - shut), c = Math.cos(ang), q = i ? Math.sin(ang) : -Math.sin(ang);
    for (let r = 0; r < 3; r++) {
      E[r] = kx * c * F[r] - kz * q * F[6 + r]; E[4 + r] = ky * F[3 + r]; E[8 + r] = kx * q * F[r] + kz * c * F[6 + r];
      E[12 + r] = T[10 + r] + zh * (kz * (1 - c) * F[6 + r] - kx * q * F[r]);
    }
  }
  const M = v.cage.matrix.elements;
  for (let r = 0; r < 3; r++) { M[r] = kx * F[r]; M[4 + r] = ky * F[3 + r]; M[8 + r] = kz * F[6 + r]; M[12 + r] = T[10 + r]; }
  v.cage.matrixWorldNeedsUpdate = true;
  // the prop: from the board (sunk in it while there is nothing to carry) to the limb's underside, near the cage's far end
  const P = v.bones[SKIN.prop].elements, u = F[13] * 0.8, px = F[9] + F[3] * u - F[6] * F[12], py = F[10] + F[4] * u - F[7] * F[12], pz = F[11] + F[5] * u - F[8] * F[12];
  const by = 0.63 + (pz + 0.95) * (pz < -0.95 ? 0.24 : 0), up = Math.max(0.02, (py - by) * h * h * h - 0.012);
  P[0] = 1; P[5] = v.at && !T[20] ? up : 0.02; P[10] = 1; P[12] = v.at ? px + (v.at === 3 ? -0.02 : v.at === 4 ? 0.02 : 0) : 0; P[13] = v.at && !T[20] ? by : 0.45; P[14] = v.at ? pz : -1.2;
  // the wrap on the limb last bound, above the wrist or the ankle
  const W = v.bones[SKIN.wrap].elements, w = s.wrap * s.wrap * (3 - 2 * s.wrap), kw = w > 0.01 && !T[22] ? (F[28] + 0.004) / HB * 1.02 : 0, y0 = F[29] * 0.32;
  for (let r = 0; r < 3; r++) { W[r] = kw * F[16 + r]; W[4 + r] = (kw ? w : 0) * F[19 + r]; W[8 + r] = kw * F[22 + r]; W[12 + r] = kw ? F[25 + r] + F[19 + r] * y0 : F[25 + r] * 0.1; }
}
// the healer's bar: in her two hands when she is there, else where they would be; with nothing to hold it lies in its claws
function grips(D, dev, v, m, lim) {
  const G = v.G, T = v.T, R = GRIP[lim], k = m ? Math.min(1, T[2] * 2.4) : T[2];
  for (let i = 0; i < 2; i++) {
    const p = i ? v.gr : v.gl, j = m ? m.j[i ? 'gripR' : 'gripL'] : null;
    if (j) { p.x = 0; p.y = 0; p.z = 0; j.localToWorld(p); D._toLocal(dev, p, p); }
    else if (T[1] < 0.5) { p.x = 0.65; p.y = 0.915; p.z = i ? -1.29 : -0.81; }      // (nobody there: it lies on the rim, in its claws)
    else { p.x = STAND[0] + R[i][2]; p.y = STAND[1] + R[i][1]; p.z = STAND[2] - R[i][0]; }
    G[i * 3] += (p.x - G[i * 3]) * k; G[i * 3 + 1] += (p.y - G[i * 3 + 1]) * k; G[i * 3 + 2] += (p.z - G[i * 3 + 2]) * k;
  }
  const E = v.bones[SKIN.bar].elements, x = G[3] - G[0], y = G[4] - G[1], z = G[5] - G[2], l = Math.max(0.05, Math.sqrt(x * x + y * y + z * z)), n = 1 / Math.max(1e-5, Math.sqrt(z * z + y * y));
  // (its side level toward the board, its +y from her left hand to her right)
  E[4] = x; E[5] = y; E[6] = z; E[8] = 0; E[9] = -z * n; E[10] = y * n;
  E[0] = (E[5] * E[10] - E[6] * E[9]) / l; E[1] = (E[6] * E[8] - E[4] * E[10]) / l; E[2] = (E[4] * E[9] - E[5] * E[8]) / l;
  E[12] = G[0]; E[13] = G[1] - (m ? (m.B.armD * 0.5 + 0.7) * m.s : 0.14);      // (under her palms)
  E[14] = G[2];
}
// the rack's true number of pieces.  What the mending takes a finger brings, from the rack to the limb; what a hand takes
// slides off, what a Drone brings slides on
function stores(v, st, lim, silk) {
  const s = v.s, T = v.T, F = v.F, R = v.R, dt = T[8], n0 = Math.min(4, Math.max(0, st.roll | 0)), n1 = Math.min(2, Math.max(0, st.spl | 0)), fg = k01(st.fing);
  if (!v.item) {
    if (n0 < v.n0 && silk > 0 && silk !== v.sk) { v.item = 1; s.pass = 0.001; R[n0] = 0.001; } else if (n1 < v.n1 && lim > 0 && v.f0 > 0.9 && fg < 0.9) { v.item = 2; v.kept = lim; s.pass = 0.001; R[4 + n1] = 0.001; }
  }
  v.n0 = n0; v.n1 = n1; v.sk = silk; v.f0 = fg;
  for (let i = 0; i < 6; i++) { const to = (i < 4 ? i < n0 : i - 4 < n1) ? 0.999 : 0.001, d = to - R[i], q = dt * 1.6; R[i] = d > q ? R[i] + q : d < -q ? R[i] - q : to; }
  if (v.item) {
    // to the piece, up over her feet, down on the limb from her left
    s.pass = Math.min(1, s.pass + dt * T[7] / 2.6);
    const a = Math.min(1, Math.max(0, (s.pass - 0.32) / 0.5)), g = a * a * (3 - 2 * a), g1 = 1 - g, o = v.item === 1 ? 16 : 0, u = F[o + 13] * 0.5, up = F[o + 12] + 0.05 + (o ? T[22] * T[21] : T[20] * T[19]), in_ = lim === 2 ? 0.2 : 0;      // (the limb on the healer's side: held out to her from across her patient, clear of her arms)
    const x0 = v.item === 1 ? PEG[0] + PITCH * n0 : HOOK[0] + 0.045 * n1, y0 = v.item === 1 ? PEG[1] + 0.05 : HOOK[1] + 0.02, z0 = v.item === 1 ? PEG[2] : HOOK[2];
    T[16] = x0 * g1 * g1 + 2 * g * g1 * (WAY[0] - 3 * in_) + g * g * (F[o + 9] + F[o + 3] * u + F[o + 6] * up - in_);
    T[17] = y0 * g1 * g1 + 2 * g * g1 * WAY[1] + g * g * (F[o + 10] + F[o + 4] * u + F[o + 7] * up);
    T[18] = z0 * g1 * g1 + 2 * g * g1 * WAY[2] + g * g * (F[o + 11] + F[o + 5] * u + F[o + 8] * up);
  }
  // the rolls on the peg (a matrix each, turned with none), the fifth in the finger's hold
  const M = v.rolls.instanceMatrix.array, L = v.bones[11].elements, tx = L[12] + L[4] * LEN[2], ty = L[13] + L[5] * LEN[2], tz = L[14] + L[6] * LEN[2],      // (its finger's true end)
    up = v.item && s.pass > 0.3 ? 1 : 0, b0 = Math.min(1, Math.max(0, (s.pass - 0.8) / 0.2)), lay = b0 * b0 * (3 - 2 * b0), at = 1 - lay;      // (lay: from the finger's hold onto the limb)
  const lu = F[29] * 0.5, lz = F[28] + T[22] * (T[21] - F[28] + 0.05), lx = F[25] + F[19] * lu + F[22] * lz, ly = F[26] + F[20] * lu + F[23] * lz, lw = F[27] + F[21] * lu + F[24] * lz;
  for (let i = 0; i < 5; i++) {
    const r = i < 4 ? R[i] : v.item === 1 ? 1 - Math.min(1, Math.max(0, (s.pass - 0.88) / 0.12)) : 0, k = Math.min(1, r * 4), o = i * 16, n = i < 4 ? i : n0, off = i < 4 ? (1 - r) * (0.34 - PITCH * i) : 0, hold = i === 4 && up;
    M[o] = k > 0.02 ? k : 0; M[o + 5] = M[o]; M[o + 10] = M[o]; M[o + 15] = 1;
    M[o + 12] = hold ? tx * at + lx * lay : PEG[0] + PITCH * n + off; M[o + 13] = hold ? (ty - 0.045) * at + ly * lay : PEG[1] - 0.008 + 0.1 * (PITCH * n + off); M[o + 14] = hold ? tz * at + lw * lay : PEG[2] + 0.12 * (PITCH * n + off);
  }
  v.rolls.instanceMatrix.needsUpdate = true;
  // the splints on the hook, and the one brought: along the hook, turned to the limb on its way, under the cage's keel after
  for (let i = 0; i < 2; i++) { const E = v.bones[SKIN.rack + i].elements, r = R[4 + i], k = Math.min(1, r * 4); E[0] = k > 0.02 ? k : 0; E[5] = E[0]; E[10] = E[0]; E[12] = HOOK[0] + 0.045 * i; E[13] = HOOK[1] + 0.12 * (1 - r); E[14] = HOOK[2]; }
  const E = v.bones[SKIN.held].elements, on = v.item === 2, a = Math.min(1, Math.max(0, (s.pass - 0.32) / 0.5)), h = s.hold * s.hold * (3 - 2 * s.hold), k = v.kept && v.kept === v.at ? on ? 1 : h : 0, g = on ? a : 1, l = 1 - g;
  for (let r = 0; r < 3; r++) { E[r] = k * (g * F[r] + (r === 0 ? l : 0)); E[4 + r] = k * (g * F[6 + r] + (r === 1 ? l : 0)); E[8 + r] = -k * g * F[3 + r] + (r === 2 ? k * l : 0); }
  if (k < 0.02 || (on && !up)) { E[12] = HOOK[0] + 0.045 * n1; E[13] = HOOK[1]; E[14] = HOOK[2]; } else {
    const u = F[13] * 0.5, z = T[15] * (HB - 0.009), w = on ? lay : 1, q = 1 - w;
    E[12] = (T[10] + F[3] * u + F[6] * z) * w + tx * q; E[13] = (T[11] + F[4] * u + F[7] * z) * w + (ty - 0.02) * q; E[14] = (T[12] + F[5] * u + F[8] * z) * w + tz * q;
  }
  if (v.kept && k < 0.02) v.kept = 0;
  if (v.item && s.pass >= 1) v.item = 0;
}
function finger(D, dev, v, i, full) {
  const T = v.T, F = v.F, G = v.G, R = ROOT[i], e = T[3], h = v.s.hold, al = (i - 2) / 2, e1 = Math.min(1, Math.max(0, i === 2 ? (e - 0.05) / 0.15 : (e - 0.35) / 0.5)), w = h * e1 * e1 * (3 - 2 * e1), W = 1 - w, amp = 0.004 + 0.014 * e;
  // at work: the pad on the cage from her left side, a small figure of eight, one finger after another; with a healer there
  // two of them only watch, over her two hands. Resting, one keeps a pad on the cage; folded, a loose hook on her left
  const a1 = T[5] * T[0] + i * 1.9 + dev.seed % 7, mx = amp * Math.sin(a1), my = amp * 0.6 * Math.sin(2 * a1), an = 0.22 + 0.5 * Math.abs(al) + 0.18 * (i % 2), ca = Math.cos(an), sa = -Math.sin(an);
  const r = T[13] * HB * 1.2 + 0.045 + (i === 2 && e < 0.5 ? 0.012 * (1 - T[9]) : 0), rz = r - (T[13] - T[15]) * HB, u = F[13] * (0.5 + al * 0.42) + mx, wch = T[1] > 0.5 && (i === 1 || i === 3), tip = v.tip[i], k = T[2];
  let hx = F[0] * sa + F[6] * ca, hy = F[1] * sa + F[7] * ca, hz = F[2] * sa + F[8] * ca;
  let x = T[10] + F[3] * u + F[0] * (sa * r + my) + F[6] * ca * rz, y = T[11] + F[4] * u + F[1] * (sa * r + my) + F[7] * ca * rz, z = T[12] + F[5] * u + F[2] * (sa * r + my) + F[8] * ca * rz;
  if (wch) { const g = i === 1 ? 0 : 3; x = G[g] - 0.26 + my; y = G[g + 1] + 0.1 + mx; z = G[g + 2]; hx = -0.55; hy = 0.83; hz = 0; }
  x = x * w + (R.x - 0.52 - 0.03 * i) * W; y = y * w + (R.y - 0.66 + 0.08 * (i % 3) + 0.014 * T[9]) * W + 0.8 * w * W; z = z * w + (R.z + (i % 2 ? 0.12 : -0.12)) * W;
  if (i === 3 && v.item) { x = T[16]; y = T[17]; z = T[18]; hx = -0.35; hy = 0.93; hz = 0; }      // (it brings something from the rack)
  tip.x += (x - tip.x) * k; tip.y += (y - tip.y) * k; tip.z += (z - tip.z) * k;
  hx = hx * w + 0.35 * W; hy = hy * w + 0.94 * W; hz *= w;
  const q = LEN[2] / Math.max(1e-4, Math.sqrt(hx * hx + hy * hy + hz * hz));
  v.w.x = tip.x + hx * q; v.w.y = tip.y + hy * q; v.w.z = tip.z + hz * q;
  reach(R, v.w, i, v.e, v.p);
  bone(v, i * 3, R, v.e); bone(v, i * 3 + 1, v.e, v.p); bone(v, i * 3 + 2, v.p, tip);
  if (!full) return;
  v.a.x = R.x - 0.03; v.a.y = R.y + 0.09; v.a.z = R.z + 0.13;
  v.b.x = v.e.x * 0.7 + v.p.x * 0.3; v.b.y = v.e.y * 0.7 + v.p.y * 0.3; v.b.z = v.e.z * 0.7 + v.p.z * 0.3;
  const a = D._toWorld(dev, v.a), b = D._toWorld(dev, v.b);        // (its tendon, taut at work)
  if (e > 0.5) v.cords.set(i, a, b, 0.004, 0.0085); else if (e > 0.1) v.cords.set(i, a, b, 0.025, 0.0085); else v.cords.set(i, a, b, 0.07, 0.0085);
}
// the cords that say who holds what: the healer's two from her bar to the cage's ends, the three bands over it, the resin's thread
function cords(D, dev, v) {
  const T = v.T, F = v.F, B = v.bones[SKIN.bar].elements, s = v.s, a = v.a, b = v.b, tz = T[15] * HINGE + 0.03, h = s.hold * s.hold * (3 - 2 * s.hold);
  for (let i = 0; i < 2; i++) {
    const q = i ? 1.19 : -0.19, u = i ? F[13] : 0;
    a.x = B[12] + B[4] * q - 0.03; a.y = B[13] + B[5] * q; a.z = B[14] + B[6] * q;
    b.x = T[10] + F[3] * u + F[6] * tz; b.y = T[11] + F[4] * u + F[7] * tz; b.z = T[12] + F[5] * u + F[8] * tz;
    const held = T[1] > 0.5 && h > 0.5; if (!held) { b.x = 0.615; b.y = 0.72; b.z = i ? -1.42 : -0.62; }      // (nothing held, or nobody holds it: they hang from the bar to the rim)
    const p = D._toWorld(dev, a), q1 = D._toWorld(dev, b);
    if (held && h > 0.9) v.cords.set(N + i, p, q1, 0.003, 0.007); else v.cords.set(N + i, p, q1, 0.05, 0.007);
  }
  // a band: from a hook under the board's rim on the limb's own side, over the cage; loosed it hangs from the hook
  const sg = v.at === 1 || v.at === 3 ? -1 : 1, h1 = Math.min(1, Math.max(0, (h - 0.6) / 0.4)), t = s.tie * s.tie * (3 - 2 * s.tie) * h1 * h1 * (3 - 2 * h1);
  for (let i = 0; i < 3; i++) {
    const u = F[13] * (0.16 + 0.34 * i), z = F[11] + F[5] * u;
    const zz = v.at ? z : -0.9 - 0.2 * i, wd = zz > -0.8 ? 0.53 : zz > -1.1 ? 0.53 + (zz + 0.8) * 0.38 : 0.42 + (zz + 1.1) * 0.4;
    a.x = sg * wd; a.y = zz > -0.9 ? 0.72 : 0.72 + (zz + 0.9) * 0.36; a.z = zz;
    b.x = (T[10] + F[3] * u + F[6] * tz) * t + (sg * (wd + 0.045)) * (1 - t) + sg * t * (1 - t); b.y = (T[11] + F[4] * u + F[7] * tz) * t + (a.y - 0.3 - 0.03 * i) * (1 - t) + t * (1 - t); b.z = (T[12] + F[5] * u + F[8] * tz) * t + (zz + 0.03) * (1 - t);
    v.c.x = a.x - sg * 0.86; v.c.y = a.y - 0.5; v.c.z = a.z;                  // (drawn, it goes round the limb's outer side, not through it)
    const p = D._toWorld(dev, a), q1 = D._toWorld(dev, b), up = D._toWorld(dev, v.c); up.x -= p.x; up.y -= p.y; up.z -= p.z;
    if (t > 0.9) v.cords.set(N + 2 + i, p, q1, 0.13, 0.011, up); else v.cords.set(N + 2 + i, p, q1, 0.02, 0.011);
  }
  a.x = -0.08; a.y = 2.46; a.z = -1.12; const u = F[13] * 0.3;
  b.x = T[10] + F[3] * u + F[6] * tz; b.y = T[11] + F[4] * u + F[7] * tz; b.z = T[12] + F[5] * u + F[8] * tz;
  v.cords.set(CORDS - 1, D._toWorld(dev, a), D._toWorld(dev, b), 0.04, 0.0095);
}
function lights(dev, v) {
  const s = v.s, st = dev.st, fill = s.fill * Math.min(1, Math.max(0, (s.hold - 0.95) / 0.05)), T = v.T;
  v.amber.visible = fill > 0.02; v.amber.scale.y = fill > 0.02 ? fill : 0.02;
  v.amberDv.uGrow = s.knit; v.amberDv.uI += glowStep((1.6 + 1.8 * s.knit * (0.8 + 0.2 * T[9])) * T[6] - v.amberDv.uI);
  // the clue of the setting: two rings of light where the bone wants to be held
  // (st.clue.set: one answer a place, the board's first, each its two rings 0..1)
  const A = st.clue ? st.clue.set : null, C = Array.isArray(A) ? A[0] : null, on = !v.amber.visible && Array.isArray(C) && C[0] >= 0 && C[1] >= 0 && s.hold > 0.9 && k01(st.fing) > 0.9;
  if (on) for (let i = 0; i < 2; i++) { v.marks.instanceMatrix.array[i * 16 + 13] = LB * Math.min(1, Math.max(0, C[i])); v.marks.instanceMatrix.needsUpdate = true; }
  const u = v.markDv.uI, to = on ? 0.9 * T[6] + 0.001 : 0.001, d = to - u;      // (glowStep, written out: two kinds of number in one call are boxed)
  v.markDv.uI = d > 0.2 ? u + 0.2 : d < -0.2 ? u - 0.2 : to;
  v.marks.visible = v.markDv.uI > 0.01;
}
// biomech.js's ik2 for one finger, written out: two bones from the root a toward b, the elbow out to her left and up
function reach(a, b, i, elbow, end) {
  const al = (i - 2) / 2;
  let x = b.x - a.x, y = b.y - a.y, z = b.z - a.z;
  const d = Math.max(1e-4, Math.sqrt(x * x + y * y + z * z)), c = Math.min((L0 + L1) * 0.999, Math.max(L0 - L1 + 0.001, d));
  x /= d; y /= d; z /= d;
  const u = (L0 * L0 - L1 * L1 + c * c) / (2 * c), h = Math.sqrt(Math.max(0, L0 * L0 - u * u)), k = -x + 0.45 * y + 0.35 * al * z;
  const px = -1 - k * x, py = 0.45 - k * y, pz = 0.35 * al - k * z, n = h / Math.max(1e-4, Math.sqrt(px * px + py * py + pz * pz));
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

// kind_ignition.js - the Spark Gallery (deck 1, the flight works; tier 'hero'): three strands of bone wind up out of the floor
// round a dark waisted column, cage a great globe of glass in a crown of horns, and go on, twisting and thinning, up the
// hall's shaft. Round its foot stand four pedestals of stacked resin, a globe before each, a hand of light in every globe.
//
// WHAT EACH PART SHOWS: the shaft that comes up out of the floor, the drums and the belt - st.bs (their pace), st.slip (the
// belt off its drum, slack); a globe's inner light, the hair of whoever stands there and the light that creeps from her
// pedestal through the floor to the column - st.gat, how well she gathers now (nothing for a chain in the cup, a racing or a
// failing heart, a session that is over, a belt that stands); the great globe and the amber insulators up the spire, lit from
// the bottom up - st.ch, the pile; a chain in its cup - a bit of st.gnd; light running down the chains - st.gnd just
// lowered, st.bleed; the bolt - 'hollow_arc': up the inside of the spire, never near anybody.
//
// Two plans (tile.g.var): 'inner', the pedestals 2.83 m out on the diagonals, and 'outer', a large hive's second gallery round
// THE SAME spire: four pedestals 4 m out on the axes, a belt and four horns of its own, and nothing that already stands
// there (the column, the spire, the great globe and the bolt are the inner one's). A belt runs up between two pedestals. tile.g.sp: how high the spire goes (metres over the floor).
import * as THREE from 'three';
import { c01, rawCol, setHex, sweep, latheX, pathArc, tendonWrap, ribBand, conduit, seeded } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep } from './kinds_common.js';
import { GLOBE } from './pose_ignition.js';

const PED_H = 0.64;                                  // her soles (the server's dev_ignition.PED_H; the anchor block's top is at 0.625)
const GG = [0, 4.38, 0], GG_R = 0.5;                 // the great globe
const SP0 = 13;                                      // the spire's height when the tile does not say
const HUE = '#b8d8ff', DISCS = 8, SEG = 8, BSEG = 14;
const BEADS = 3, HALO = 4, CORES = 5 + DISCS + 4 * BEADS + HALO;       // soft lights: the globes, the insulators, the floor's veins, the bolt's air
const BOLT = 3, FORKS = 5, B_COR = BOLT + FORKS, B_RUN = B_COR + 8;     // the bolt's own ribbons, its forks; the corona's, the chains'
const CUP = [0.74, 0.62, -0.3];                      // the ground cup, in a pedestal's frame (at her right hand, out of her way)
// [the first pedestal's bearing, radius, the belt's bearing, how much higher its horns spring, their bearing's offset]
const POLE = { inner: [Math.PI / 4, 2 * Math.SQRT2, Math.PI, 0, 0], outer: [0, 4, 3 * Math.PI / 8, 0.36, 0.16] };
const plan = (variant) => { const m = /^(inner|outer)(\d*)$/.exec(variant || ''); return { p: POLE[m ? m[1] : 'inner'], own: !m || m[1] === 'inner', sp: m && m[2] ? +m[2] : SP0 }; };
const smooth = (t) => t * t * (3 - 2 * t);
const table = (rows) => (x) => { let i = 0; while (i < rows.length - 2 && x > rows[i + 1][0]) i++; const a = rows[i], b = rows[i + 1]; return a[1] + (b[1] - a[1]) * smooth(c01((x - a[0]) / (b[0] - a[0]))); };

// The frame is the ANCHOR's, as the services' points are: the first pedestal of the inner ring stands at the origin and the
// spire's foot at FOOT. tile.g.ax names the spire, so both plans find it; without g the inner ring stands as the hive lays it.
const FOOT = [2, 0, -2];
// where a Wright works, in the spire's frame, a ring each: a crank on a post of its own, within its arm's reach ahead of it as
// it stands where the hive puts it (it faces the ring's first pedestal), its handle turned to it, and clear of the pedestals.
// at: the drum; turn: the bearing its handle points along; root: how it grew there - out of the column (inner) or of a
// pedestal's foot (outer)
const POST = {
  inner: { at: [4.5, 1.08, 0.62], turn: Math.atan2(0.5, -0.62), root: [[0.7, 0.16, 0.02], [1.4, 0.07, 0.06], [2.2, 0.05, 0.3], [3.0, 0.06, 0.72], [3.65, 0.04, 1.02], [4.1, 0.09, 1.08], [4.38, 0.3, 0.94]] },
  outer: { at: [2.42, 1.08, 3.3], turn: Math.atan2(0.58, -0.3), root: [[0.35, 0.16, 4.05], [0.9, 0.06, 4.3], [1.45, 0.05, 4.3], [1.9, 0.08, 4.02], [2.2, 0.3, 3.62]] },
};
// ---- the strands: their distance from the axis, and how far they have wound, by height
const WIDE = table([[0, 1.12], [1.3, 0.74], [2.6, 0.68], [3.7, 0.8], [4.4, 0.74], [5.5, 0.44], [8.5, 0.34], [13, 0.24]]);
const WIND = (y) => 0.62 * y + 0.25 * Math.sin(y * 0.7);
const onStrand = (i, y, out = 0) => { const a = i * TAU / 3 + [0, 0.18, -0.12][i] + WIND(y), r = WIDE(y) + out; return [Math.sin(a) * r, y, -Math.cos(a) * r]; };
function strand(i, y0, y1) {
  const pts = [], n = Math.max(6, Math.round((y1 - y0) * 2.2));
  for (let k = 0; k <= n; k++) pts.push(onStrand(i, y0 + (y1 - y0) * k / n));
  return pts;
}
// ---- the crown: four long horns, one toward each pedestal, and three short ones where the belt is not (all lean a little,
// none like the next); [bearing, how long, how thick]
const HORN = [[0.58, 3.32], [1.02, 3.26], [1.48, 3.6], [1.74, 4.26], [1.66, 5.0], [1.34, 5.62]];
const LONG = [1, 0.93, 1.05, 0.88];
const hornPath = (a, k, up = 0) => HORN.map(([r, y], i) => { const b = a + 0.05 * i, rr = 0.58 + (r - 0.58) * k; return [Math.sin(b) * rr, 3.32 + up + (y - 3.32) * k, -Math.cos(b) * rr]; });
const spurPath = (a, k) => [[0.6, 3.36], [0.92, 3.42], [0.92 + 0.24 * k, 3.42 + 0.3 * k], [0.92 + 0.28 * k, 3.42 + 0.68 * k]].map(([r, y]) => [Math.sin(a) * r, y, -Math.cos(a) * r]);

// (a rib's width that comes to a point at both its ends: nothing of the machine stops in a cut face)
const thorn = (t) => 0.1 + 0.95 * Math.pow(Math.sin(Math.PI * (0.02 + 0.96 * Math.pow(c01(t), 0.75))), 0.8);

// ---- the belt: round two drums (their axles along x), a taut loop or one hanging off the lower drum, two-faced
const DR = 0.2, LO = [0.56, -1.42], UP = [3.14, -1.08], BW = 0.44;       // [y, z] of the drums
function beltGeo(slack) {
  const L = Math.hypot(UP[0] - LO[0], UP[1] - LO[1]), uy = (UP[0] - LO[0]) / L, uz = (UP[1] - LO[1]) / L, pts = [];
  // outward normal of the front run: toward -z
  const ny = uz, nz = -uy, arc = (c, a0, n) => { for (let i = 0; i <= n; i++) { const a = a0 + Math.PI * i / n; pts.push([c[0] + (ny * Math.cos(a) + uy * Math.sin(a)) * DR, c[1] + (nz * Math.cos(a) + uz * Math.sin(a)) * DR]); } };
  const run = (c0, c1, sg, bulge) => { for (let i = 1; i < 14; i++) { const t = i / 14, b = bulge * Math.sin(Math.PI * t) * (1.35 - 0.7 * t); pts.push([c0[0] + (c1[0] - c0[0]) * t + ny * (DR + b) * sg - Math.abs(b) * 0.35, c0[1] + (c1[1] - c0[1]) * t + nz * (DR + b) * sg]); } };
  run(LO, UP, 1, slack ? 0.34 : 0);
  arc(UP, 0, 9);
  run(UP, LO, -1, slack ? 0.1 : 0);
  arc(slack ? [LO[0] - 0.16, LO[1] - 0.06] : LO, Math.PI, 9);
  pts.push(pts[0]);
  const pos = [], uv = [], nor = [], idx = [];
  for (let f = 0; f < 2; f++) {                       // (the outer face, then the inner one a hair inside it)
    let s = 0;
    const base = pos.length / 3;
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      let oy = (b[1] - a[1]) / l, oz = -(b[0] - a[0]) / l;
      if (i) s += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]);
      for (let k = 0; k < 2; k++) { pos.push((k - 0.5) * BW, p[0] - oy * 0.02 * f, p[1] - oz * 0.02 * f); uv.push(k, s); nor.push(0, f ? -oy : oy, f ? -oz : oz); }
      if (i) { const v = base + i * 2; if (f) idx.push(v - 2, v, v - 1, v - 1, v, v + 1); else idx.push(v - 2, v - 1, v, v - 1, v + 1, v); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}
// Everything the belt's power runs through turns: two toothed drums, and a screwed shaft that comes up out of the floor from
// the hive's own and meets the lower drum in a knuckle beside it. (Teeth and thread: a smooth roller does not show it turns.)
const GEAR = [0.44, LO[0], LO[1] - 0.02], DIVE = [0.52, 0.02, -2.56];       // the knuckle and where the shaft goes under, in the belt's frame
const SHAFT_L = Math.hypot(DIVE[0] - GEAR[0], DIVE[1] - GEAR[1], DIVE[2] - GEAR[2]);
function toothed(g, deep, n, from, twist) {        // a lathe's rim worked into n hooked teeth, or a thread
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), l = Math.hypot(x, z);
    if (l < from) continue;
    const u = ((Math.atan2(z, x) + y * twist) * n / TAU % 1 + 1) % 1, k = 1 + deep * (u < 0.7 ? u / 0.7 : (1 - u) / 0.3);
    p.setXYZ(i, x * k, y, z * k);
  }
  g.computeVertexNormals();
  return g;
}
const drum = (q) => toothed(latheX([[0, -0.29], [0.075, -0.29], [0.085, -0.25], [DR + 0.02, -0.245], [DR + 0.03, -0.228], [DR - 0.012, -0.22], [DR - 0.012, 0.22], [DR + 0.03, 0.228], [DR + 0.02, 0.245], [0.085, 0.25], [0.075, 0.29], [0, 0.29]], { seg: 24, q }), 0.24, 8, DR + 0.01, 0).rotateZ(-Math.PI / 2);
function shaftGeo() {
  const rows = [[0, -0.06]];
  for (let i = 0; i <= 15; i++) rows.push([0.052 + 0.016 * Math.sin(i * 1.7) * (i % 3 ? 0.4 : 1), -0.04 + (SHAFT_L + 0.2) * i / 15]);
  return toothed(latheX(rows, { seg: 12, q: 1 }), 0.75, 3, 0.02, 7);
}
function shapes(g) {
  if (g.ignBelt) return;
  g.ignBelt = beltGeo(false); g.ignSlack = beltGeo(true); g.ignDrum = drum(1); g.ignShaft = shaftGeo();
}
// a vein's line from a pedestal through the floor to the column, in the pedestal's frame (the light runs along it)
const veinPath = (k, R) => { const near = R - 1.02, w = [0.16, -0.2, 0.12, -0.14][k], gz = GLOBE.z; return [[0, 0.12, gz - 0.24], [w * 0.4, 0.05, gz - 0.55], [w, 0.045, -near * 0.72], [0, 0.07, -near - 0.06]]; };

const jobsAt = ({ at }) => {
  const p = [FOOT[0] + at[0], at[1], FOOT[2] + at[2]];
  return { unjam: ['crank', p], restart: ['crank', p], spark: ['lever', p], launch: ['tap', p], service: ['tap', p], _: ['tend', p] };
};
// (switched off or without power every light sinks to a quarter, the far ones with the near)
const lively = (d) => 0.25 + 0.75 * (d.st.on === false ? 0 : c01(d.pw * 5));
const OUTER = { service: jobsAt(POST.outer), beacons: [], pick: [[-2.7, 0, -6.7, 6.7, 2.4, 2.7]] };

const KIND = {
  tier: 'hero', at: [FOOT[0], 2.5, FOOT[2]], origin: FOOT, far: true,
  lod: { build: 96, full: 60, any: 110 },
  // (the layout's own order of the four, for a tile without g.sc)
  seats: [[-2, 2], [-2, -2], [2, 2], [2, -2]].map(([x, z]) => seat(x + FOOT[0], PED_H, z + FOOT[2], Math.atan2(x, z))), pose: 'ignition',
  standin: { on: 'endure', off: 'watch', mix: [['watch', 0.2], ['despair', 0.1]] },
  demo: { st: { ch: 0.55, bs: 0.8, gat: 255, gnd: 0, slip: 0, bleed: 0 }, st2: { ch: 0.95, bs: 1, gat: 0b11001110, gnd: 4, slip: 0, bleed: 0 }, occ: 4 },
  reads: ['ch', 'bs', 'gat', 'gnd', 'slip', 'bleed'],
  budget: { draws: 13, drawsFar: 4, tris: 30000 },
  view: [2.6, 8.4, 0.12, 2.2, -0.35], detail: [0.4, 1.75, -0.4, 1.75, -0.1, 0.14], cam: [9, 3, -0.1],
  beacons: [[FOOT[0], GG[1], FOOT[2], 1.5, '#b8e8ff', (d) => (0.2 + 0.8 * c01(d.st.ch)) * d.glowK * lively(d)], [FOOT[0], 7.2, FOOT[2], 0.7, '#b8e8ff', (d) => c01(d.st.ch * 1.6 - 0.3) * d.glowK * lively(d)]],
  pick: [[0.8, 0, -3.2, 3.2, 5.6, -0.3], [-0.7, 0, -4.7, 4.7, 2.4, 0.7]],
  service: jobsAt(POST.inner),
  layoutOf: (dev) => (dev.g && dev.g.var === 'outer' ? OUTER : null),
  sound: { r: 26, fn: 'ignition' },

  // the body, by plan: 'inner13' - which ring, how high
  variant(dev) {
    const g = dev.g || {}, sp = Number.isFinite(g.sp) ? Math.max(6, Math.min(24, Math.round(g.sp))) : SP0;
    return (g.var === 'outer' ? 'outer' : 'inner') + sp;
  },

  parts(q, variant) {
    const far = q < 0.7, { p: [a0, R, beltA, up, off], sp, own } = plan(variant);
    const bone = [], chitin = [], resin = far ? chitin : [], glow = [], glass = [];
    // ---- the column: a dark waisted trunk, ribbed, that opens into the cup of the great globe
    if (own) chitin.push(latheX([[0.98, 0], [0.9, 0.1], [0.72, 0.32], [0.6, 0.62], [0.63, 0.7], [0.53, 0.8], [0.48, 1.2], [0.51, 1.28], [0.45, 1.36], [0.43, 1.8], [0.46, 1.88], [0.42, 1.96], [0.43, 2.4], [0.47, 2.48],
      [0.44, 2.56], [0.5, 2.95], [0.62, 3.22], [0.66, 3.4], [0.6, 3.55], [0.4, 3.66], [0.36, 3.8], [0.44, 3.95], [0.4, 3.99], [0.3, 3.92], [0, 3.86]], { seg: 20, q }));
    // (ribs of bone that hold it, from strand to strand, none level with the next: what the night's light finds)
    if (own && !far) for (const [y, a, l, w] of [[0.72, 0.9, 1.25, 0.05], [1.12, 3.1, 1.4, 0.045], [1.5, 5.2, 1.3, 0.048], [1.92, 1.6, 1.35, 0.04], [2.22, 3.95, 1.25, 0.043], [2.62, 5.9, 1.4, 0.046], [2.9, 2.3, 1.3, 0.05]]) {
      const rad = table([[0.4, 0.72], [0.7, 0.63], [1.2, 0.52], [1.8, 0.47], [2.4, 0.5], [2.95, 0.55], [3.2, 0.64]]), pts = [];
      for (let i = 0; i <= 5; i++) { const u = i / 5, yy = y + 0.2 * Math.sin(Math.PI * u) - 0.14 * u, b = a + l * u, rr = rad(yy) + 0.012 + 0.03 * Math.sin(Math.PI * u); pts.push([Math.sin(b) * rr, yy, -Math.cos(b) * rr]); }
      bone.push(ribBand(pts, w, { q: 0.55, up: [0, 1, 0], width: thorn }));
    }
    // ---- the three strands; the third was broken once: it ends short, bound to its neighbour
    const top = [sp, sp - 0.35, Math.min(sp - 1.5, 8.3)], thick = [0.15, 0.125, 0.105];
    for (let i = 0; i < (own ? 3 : 0); i++) {
      const path = strand(i, -0.3, top[i]), H = top[i] + 0.3;
      bone.push(sweep(path, (t) => thick[i] * (1.25 - 0.85 * Math.pow(t, 0.7)) * (1 + 0.45 * Math.exp(-(((t * H - 0.3) / 0.3) ** 2))), { segs: far ? 3.2 : 5, maxSegs: 90, radial: far ? 5 : 8, knot: far ? 0 : 0.52 - 0.06 * i, profile: (a) => [Math.cos(a), 0.74 * Math.sin(a)], cap: true, q: 1, aK: i }));
      if (!far) {
        for (const [y, n] of [[1.45, 2.2], [5.75, 3]]) { const t = (y + 0.3) / H; chitin.push(tendonWrap(path, t - 0.02, t + 0.02, thick[i] * 0.86, { q: 0.45, turns: n, a0: i })); }
        // (its foot: it comes up from under the floor, and roots of its own leave it and grip)
        const P = onStrand(i, 0.02), up = onStrand(i, 0.5), a = Math.atan2(P[0], -P[2]);
        for (const [d, l, w, h] of [[-0.35, 0.66, 0.085, 0.34], [0.75, 0.52, 0.07, 0.26], [1.9, 0.44, 0.06, 0.2], [-1.45, 0.58, 0.075, 0.3], [2.9, 0.3, 0.05, 0.16]]) {
          const b = a + d + 0.25 * i, sx = Math.sin(b), cz = -Math.cos(b), k = l * (1 - 0.12 * i), t = h / 0.5, x = P[0] + (up[0] - P[0]) * t, z = P[2] + (up[2] - P[2]) * t;
          bone.push(ribBand([[x + sx * 0.06, h, z + cz * 0.06], [P[0] + sx * 0.24, h * 0.42, P[2] + cz * 0.24], [P[0] + sx * k * 0.7 - cz * 0.05, 0.035, P[2] + cz * k * 0.7 + sx * 0.05], [P[0] + sx * k, -0.05, P[2] + cz * k]], w, { q: 0.55, k: 0.7, head: 0.9, tip: 0.2, up: [0, 1, 0] }));
        }
      }
    }
    // (where it broke: three splinters, hooked away from each other)
    if (own) {
      const e = strand(2, top[2] - 0.6, top[2]), a = e[1], b = e[6];
      for (const [x, y, z, w] of [[0.17, 0.3, 0.06, 0.062], [-0.1, 0.44, 0.13, 0.055], [-0.04, 0.2, -0.17, 0.05]]) {
        bone.push(ribBand([a, [b[0] + x * 0.12, b[1] - 0.08, b[2] + z * 0.12], [b[0] + x * 0.6, b[1] + y * 0.5, b[2] + z * 0.6], [b[0] + x * 1.5, b[1] + y, b[2] + z * 1.5]], w, { q: far ? 0.4 : 0.6, tip: 0.1 }));
      }
    }
    // ---- the mast of insulators within them (amber: they light from the bottom up as the pile grows)
    if (own) chitin.push(sweep([[0, 5.02, 0], [0.02, 7, 0.01], [0, sp - 0.2, 0]], (t) => 0.05 - 0.02 * t + 0.05 * Math.exp(-((t * 40) ** 2)), { radial: 5, nseg: 6, q }));
    if (own && !far) {
      // (it stands on the great globe in a hand of bone, and the strands hold it: braces, each at a height of its own)
      for (const [a, e, y] of [[0.2, 1.25, 5.42], [1.35, 0.9, 5.3], [2.7, 1.12, 5.5], [3.9, 0.98, 5.36], [5.1, 1.3, 5.46]]) {
        const on = (p, o) => [Math.sin(a + 0.25 * p) * Math.sin(p) * (GG_R + o), GG[1] + Math.cos(p) * (GG_R + o), -Math.cos(a + 0.25 * p) * Math.sin(p) * (GG_R + o)];
        bone.push(ribBand([[Math.sin(a) * 0.03, y, -Math.cos(a) * 0.03], [Math.sin(a) * 0.07, y - 0.26, -Math.cos(a) * 0.07], on(0.3, 0.05), on(0.7, 0.03), on(e, 0.012)], 0.036, { q: 0.55, k: 0.6, head: 1, tip: 0.12 }));
      }
      for (const [i, y] of [[0, 6.05], [1, 6.3], [2, 5.85], [2, 7.35], [0, 7.7], [1, 8.9], [0, 10.3], [1, 11.4]]) if (y < top[i] - 0.4) {
        const a = onStrand(i, y + 0.22), m = [a[0] * 0.45, y + 0.02, a[2] * 0.45];
        bone.push(ribBand([a, m, [a[0] * 0.1, y - 0.12, a[2] * 0.1]], 0.036, { q: 0.4, k: 0.55, head: 1.5, tip: 0.6 }));
      }
    }
    for (let i = 0; i < (own ? DISCS : 0); i++) {
      const y = discY(i, sp), r = 0.27 - 0.016 * i;
      if (!far || i < 5) resin.push(latheX([[0.04, -0.1], [r * 0.5, -0.07], [r, -0.05], [r * 0.96, 0], [r * 0.6, 0.03], [r * 0.45, 0.08], [0.04, 0.12]], { seg: 12, q }).translate(0, y, 0));
    }
    // ---- the crown of horns: black, their last third bone
    for (let k = 0; k < 4; k++) {
      const h = hornPath(a0 + k * Math.PI / 2 + off + [0.04, -0.07, 0.03, 0.09][k], LONG[k], up);
      chitin.push(sweep(h, (t) => 0.135 * Math.pow(1 - t, 0.75) + 0.018, { segs: far ? 3 : 7, radial: far ? 5 : 8, knot: far ? 0 : 0.34, profile: (a) => [Math.cos(a), 0.78 * Math.sin(a)], cap: true, q: 1 }));
      const tip = tail(h, 0.6);
      bone.push(sweep(tip, (t) => 0.078 * Math.pow(1 - t, 0.8) + 0.008, { segs: far ? 3 : 8, radial: far ? 4 : 7, cap: true, q: 1 }));
      if (!far) for (const [d, y, l] of [[-0.3, 3.0, 0.3], [0.34, 3.12, 0.36], [0.05, 3.62, 0.24]]) {       // (the column grips each horn by its root)
        const a = a0 + k * Math.PI / 2 + off + [0.04, -0.07, 0.03, 0.09][k], b = a + d, m = tail(h, l), P = m[0], o = d < -0.1 ? -1 : d > 0.1 ? 1 : 0, s2 = 0.115 * o;
        bone.push(ribBand([[Math.sin(b) * 0.43, y - 0.1 + up, -Math.cos(b) * 0.43], [Math.sin(b) * 0.72, (y + 3.38) / 2 + up, -Math.cos(b) * 0.72], [P[0] + Math.cos(a) * s2, P[1] + (o ? 0.03 : 0.12), P[2] + Math.sin(a) * s2]], 0.052, { q: 0.55, k: 0.5, width: thorn }));
      }
      if (own && !far && k !== 2) { const a = beltA + Math.PI / 2 * (k === 3 ? 3 : k + 1); chitin.push(sweep(spurPath(a, [1, 0.8, 0, 0.93][k]), (t) => 0.075 * Math.pow(1 - t, 0.8) + 0.008, { segs: 7, radial: 6, cap: true, q: 1 })); }
    }
    // ---- the light in the column: three slits that wind with the strands, a ring under the great globe
    if (own && !far) {
      for (let i = 0; i < 3; i++) {
        const pts = [], y0 = [0.9, 1.4, 1.0][i], y1 = [2.7, 2.9, 2.2][i], rad = table([[0.8, 0.545], [1.2, 0.5], [1.8, 0.455], [2.4, 0.455], [2.95, 0.515]]);
        for (let k = 0; k <= 8; k++) { const y = y0 + (y1 - y0) * k / 8, a = i * TAU / 3 + 1.05 + WIND(y); pts.push([Math.sin(a) * rad(y), y, -Math.cos(a) * rad(y)]); }
        glow.push(sweep(pts, (t) => 0.016 * Math.sin(Math.PI * (0.06 + 0.88 * t)), { segs: 6, radial: 4, q: 1 }));
      }
      glow.push(sweep(pathArc([0, 3.975, 0], 0.415, 0, TAU, 24), 0.009, { closed: true, radial: 4, segs: 9, q: 1 }));
    }
    // ---- the belt's frame: two drums (they turn: build() makes them, only the far body has them here), held out from the
    // column by four arms of bone; the knuckle beside the lower one, and the root the hive's shaft comes up through
    const drive = far ? [drum(0.5).translate(0, LO[0], LO[1]), drum(0.5).translate(0, UP[0], UP[1])] : [], arms = [];
    for (const s of [-1, 1]) {
      arms.push(ribBand([[s * 0.42, 3.3, -0.42], [s * 0.42, 3.4, -0.82], [s * 0.27, UP[0], UP[1]]], 0.06, { q: far ? 0.45 : 0.7, tip: 0.45, keelSide: s }));
      arms.push(ribBand([[s * 0.62, 0.03, -0.72], [s * 0.5, 0.5, -1.02], [s * 0.3, LO[0], LO[1]]], 0.075, { q: far ? 0.45 : 0.7, tip: 0.45, keelSide: s }));
    }
    drive.push(sweep([[0.27, LO[0], LO[1]], [GEAR[0], GEAR[1] + 0.01, GEAR[2] + 0.02], [GEAR[0] + 0.03, GEAR[1] - 0.05, GEAR[2] - 0.16]], (t) => 0.075 + 0.045 * Math.sin(Math.PI * t), { segs: far ? 6 : 24, radial: far ? 5 : 9, cap: true, q: 1 }));
    if (!far) {
      const [x, y, z] = GEAR;
      for (const p of [[[x + 0.34, -0.05, z + 0.1], [x + 0.26, 0.24, z + 0.05], [x + 0.13, y - 0.06, z], [x + 0.02, y + 0.13, z - 0.02]], [[x + 0.02, -0.05, z + 0.34], [x + 0.05, 0.22, z + 0.24], [x + 0.06, y - 0.05, z + 0.11], [x, y + 0.12, z + 0.02]], [[x - 0.13, y + 0.02, z - 0.02], [x - 0.04, y + 0.135, z - 0.03], [x + 0.09, y + 0.08, z - 0.05], [x + 0.13, y - 0.05, z - 0.08]]])
        arms.push(ribBand(p, 0.045, { q: 0.55, k: 0.55, tip: 0.25 }));
      // (the mouth it comes up through: a ribbed rim round a hole in the floor, low where the shaft lies over it, standing up like a
      // cowl behind it, and held down by roots; nothing of it lies on the floor with an end of its own)
      const cowl = (a) => 0.3 + 0.7 * (0.5 + 0.5 * Math.cos(a));                       // its height round about: a 0 behind the shaft
      const mouth = toothed(latheX([[0.47, -0.1], [0.4, 0.04], [0.33, 0.2], [0.29, 0.3], [0.25, 0.28], [0.2, 0.1], [0.11, 0.025], [0, 0.02]], { seg: 20, q: 1 }), 0.13, 7, 0.24, 0), mp = mouth.attributes.position;
      for (let i = 0; i < mp.count; i++) if (mp.getY(i) > 0.03) mp.setY(i, 0.03 + (mp.getY(i) - 0.03) * cowl(Math.atan2(mp.getX(i), -mp.getZ(i))));
      mouth.computeVertexNormals();
      drive.push(mouth.translate(DIVE[0], 0, DIVE[2]));
      for (const [a, l, w] of [[0.25, 0.42, 0.06], [1.2, 0.5, 0.052], [2.15, 0.3, 0.042], [-0.75, 0.33, 0.048], [-1.7, 0.55, 0.058], [-2.4, 0.26, 0.04]]) {      // [round about, reach, width]
        const h = cowl(a), on = (r, y, t = 0) => [DIVE[0] + Math.sin(a + t) * r, y, DIVE[2] - Math.cos(a + t) * r];
        arms.push(ribBand([on(0.24, 0.03 + 0.15 * h), on(0.31, 0.05 + 0.3 * h), on(0.42, 0.04 + 0.13 * h, 0.08), on(0.47 + l * 0.5, 0.035, 0.2), on(0.47 + l, -0.06, 0.16)], w, { q: 0.6, k: 0.65, tip: 0.18, up: [0, 1, 0] }));
      }
    } else arms.push(sweep([GEAR, DIVE], 0.07, { radial: 4, nseg: 1, q: 1 }));
    for (const g of drive) chitin.push(g.rotateY(-beltA));
    for (const g of arms) bone.push(g.rotateY(-beltA));
    // ---- the Wright's post: a root that runs out over the floor and stands up, a drum and a crank on it
    {
      const { at: [x, y, z], turn, root } = own ? POST.inner : POST.outer, bx = -Math.sin(turn), bz = -Math.cos(turn);
      const put = (g) => g.rotateY(turn).translate(x, y, z), last = root[root.length - 1], top = [[x + bx * 0.13, 0.62, z + bz * 0.13], [x + bx * 0.09, y - 0.05, z + bz * 0.09]];
      const way = [...root, ...top];
      bone.push(sweep(way, (t) => (0.115 - 0.065 * Math.pow(t, 0.8)) * (1 + (far ? 0 : 0.13 * Math.sin(t * 23) + 0.09 * Math.sin(t * 61 + 1))), { segs: far ? 2 : 6, radial: far ? 4 : 7, cap: true, q: 1, profile: (a) => [Math.cos(a), 0.8 * Math.sin(a)] }));
      chitin.push(put(latheX([[0, -0.06], [0.06, -0.06], [0.085, -0.03], [0.09, 0.01], [0.05, 0.045], [0, 0.05]], { seg: 10, q: far ? q : 0.7 }).rotateX(Math.PI / 2).translate(0, 0, -0.07)));
      if (!far) {
        // (rootlets that tie it to the floor as it goes; three claws round the drum; a hooked crank)
        for (let i = 0; i < 7; i++) {
          const j = 0.6 + i * (root.length - 2.2) / 6, n = Math.floor(j), f = j - n, P = root[n], Q = root[n + 1], dx = Q[0] - P[0], dz = Q[2] - P[2], l = Math.hypot(dx, dz) || 1, o = i % 2 ? 1 : -1, w = 0.2 + 0.05 * ((i * 5) % 4);
          const x0 = P[0] + dx * f, y0 = P[1] + (Q[1] - P[1]) * f, z0 = P[2] + dz * f, sx = -dz / l * o, sz = dx / l * o;
          bone.push(ribBand([[x0 - sx * 0.03, y0 + 0.05, z0 - sz * 0.03], [x0 + sx * 0.12, y0 + 0.01, z0 + sz * 0.12], [x0 + sx * w + dx / l * 0.13, -0.04, z0 + sz * w + dz / l * 0.13]], 0.04, { q: 0.45, k: 0.6, tip: 0.15 }));
        }
        for (const a of [0.5, 2.7, 4.5]) bone.push(put(ribBand([[Math.sin(a) * 0.04, Math.cos(a) * 0.04 - 0.06, -0.15], [Math.sin(a) * 0.12, Math.cos(a) * 0.12, -0.1], [Math.sin(a) * 0.085, Math.cos(a) * 0.085, 0.0]], 0.028, { q: 0.45, k: 0.5, tip: 0.15 })));
        bone.push(put(ribBand([[0, -0.01, -0.02], [0.05, 0.05, 0.015], [0.1, 0.075, 0.03], [0.115, 0.07, 0.085], [0.085, 0.045, 0.13], [0.045, 0.05, 0.135]], 0.024, { q: 0.75, k: 0.75, head: 1.6, tip: 0.18 })));
        chitin.push(tendonWrap([last, ...top], 0.3, 0.55, 0.06, { q: 0.25, turns: 1.5 }));
        glow.push(put(sweep(pathArc([0, 0, 0], 0.08, 0, TAU, 18), 0.005, { closed: true, radial: 3, nseg: 12, q: 1 }).rotateX(Math.PI / 2).translate(0, 0, -0.045)));
      }
    }
    // ---- the four places
    for (let k = 0; k < 4; k++) {
      const f = a0 + k * Math.PI / 2, B = [], C = [], E = [], G = [], L = [];
      // the pedestal: stacked skirts of resin, as a high line's insulator (it stands over the anchor's block and hides it)
      // (none is like the next: each has settled, its skirts chipped and drooping its own way; only the top is level)
      const H1 = [0, 0.02, -0.015, 0.01][k], old = (g) => (far ? g : worn(g, k));
      C.push(old(latheX([[0.6, 0], [0.61, 0.05], [0.5, 0.1], [0.485, 0.17 + H1], [0.57, 0.21 + H1], [0.57, 0.245 + H1], [0.48, 0.29], [0.47, 0.34]], { seg: 24, q })));
      E.push(old(latheX([[0.452, 0.33], [0.46, 0.38], [0.545, 0.415 + H1], [0.545, 0.44 + H1], [0.46, 0.475], [0.452, 0.52]], { seg: 24, q })));
      if (!far) for (const a of [0.7, 2.15, 3.75, 5.3]) {          // (sinews that hold the stack down, from under its top to the floor)
        const b = a + 0.35 * k, at = (d, rr, y) => [Math.sin(b + d) * rr, y, Math.cos(b + d) * rr];
        B.push(ribBand([at(0, 0.5, 0.575), at(0.05, 0.605, 0.43), at(0.14, 0.62, 0.24), at(0.2, 0.655, 0.06), at(0.24, 0.72, -0.03)], 0.024, { q: 0.5, k: 0.5, tip: 0.7, head: 1.7 }));
      }
      C.push(latheX([[0.44, 0.505], [0.465, 0.55], [0.515, 0.585], [0.515, 0.625], [0.475, 0.637], [0, 0.637]], { seg: 24, q }));
      // the globe's holder: two strands wound out of the floor, a cup, claws round the far side of the glass (never hers)
      const gy = PED_H + GLOBE.y, gz = GLOBE.z;
      for (let i = 0; i < (far ? 1 : 2); i++) {
        const pts = [];
        for (let j = 0; j <= 8; j++) { const t = j / 8, a = i * Math.PI + t * 4.6 + k, r = far ? 0 : 0.075 - 0.03 * t; pts.push([Math.cos(a) * r, 0.02 + (gy - GLOBE.r - 0.09) * t, gz - 0.26 + 0.24 * smooth(t) + Math.sin(a) * r]); }
        B.push(sweep(pts, (t) => (far ? 0.07 : 0.05) * (1.35 - 0.6 * t), { segs: far ? 3 : 9, radial: far ? 4 : 6, q: 1 }));
      }
      C.push(latheX([[0.03, -0.1], [0.075, -0.07], [0.1, 0], [0.13, 0.05], [0.12, 0.06], [0, 0.04]], { seg: 12, q }).translate(0, gy - GLOBE.r - 0.02, gz));
      if (!far) for (const [a, up] of [[-0.75, 0.5], [0.7, 0.62], [0.0, 0.28], [2.3, -0.25], [-2.4, -0.3]]) {
        const at = (e, o) => [Math.sin(a) * Math.cos(e) * (GLOBE.r + o), gy + Math.sin(e) * (GLOBE.r + o), gz - Math.cos(a) * Math.cos(e) * (GLOBE.r + o)];
        B.push(ribBand([at(-1.35, 0.02), at(-0.85, 0.03), at(-0.3 + up * 0.4, 0.028), at(up, 0.014)], 0.022, { q: 0.5, tip: 0.35, up: [0, 1, 0] }));
      }
      L.push(new THREE.SphereGeometry(GLOBE.r, far ? 8 : 16, far ? 6 : 11).translate(0, gy, gz));
      if (!far) {
        // what keeps her there: one loop low round both boots (squared, so the broadest stand in it, and close to the floor, under the longest skirt), on two lugs
        const loop = []; for (let j = 0; j < 20; j++) { const a = j / 20 * TAU; const c = Math.cos(a), s = Math.sin(a), r = (c * c * c * c + s * s * s * s) ** -0.25; loop.push([c * r * 0.325, PED_H + 0.03, s * r * 0.21]); }
        C.push(sweep(loop, 0.017, { closed: true, radial: 5, segs: 14, profile: (a) => [0.55 * Math.cos(a), 1.5 * Math.sin(a)], up: [0, 1, 0], q: 1 }));
        for (const s of [-1, 1]) B.push(ribBand([[s * 0.36, PED_H - 0.06, 0], [s * 0.345, PED_H + 0.01, 0], [s * 0.318, PED_H + 0.045, 0]], 0.026, { q: 0.4, k: 0.5, tip: 0.3 }));
        // the ground cup beside her, and the vein of the floor that takes it home
        // (an open dish in three hooked claws, on a root that bows up out of the floor)
        B.push(ribBand([[CUP[0] + 0.02, -0.02, CUP[2] - 0.1], [CUP[0] + 0.09, CUP[1] * 0.45, CUP[2] - 0.03], [CUP[0], CUP[1] - 0.05, CUP[2]]], 0.052, { q: 0.5, tip: 0.5 }));
        C.push(latheX([[0.02, -0.055], [0.07, -0.03], [0.115, 0.03], [0.104, 0.034], [0.05, -0.01], [0, -0.02]], { seg: 12, q: 0.8 }).translate(...CUP));
        for (let i = 0; i < 3; i++) {
          const x = Math.sin(i * TAU / 3 + 0.5), z = Math.cos(i * TAU / 3 + 0.5), at = (o, y) => [CUP[0] + x * o, CUP[1] + y, CUP[2] + z * o];
          B.push(ribBand([at(0.015, -0.09), at(0.095, -0.045), at(0.135, 0.04), at(0.085, 0.115)], 0.019, { q: 0.4, tip: 0.12 }));
        }
        const w = [0.16, -0.2, 0.12, -0.14][k], run = conduit(veinPath(k, R), 0.05, { q: 0.45, collarEvery: 1.1, flare: [1.3, 1.6], seed: 4 + k });
        C.push(run.sheath); if (run.collars) B.push(run.collars);
        C.push(sweep([[CUP[0], 0.04, CUP[2]], [CUP[0] * 0.75, 0.03, gz - 0.4], [w * 0.5, 0.04, gz - 0.62]], 0.026, { segs: 4, radial: 5, q: 1 }));
        G.push(sweep(pathArc([0, 0.553, 0], 0.468, 0, TAU, 22), 0.0055, { closed: true, radial: 3, nseg: 18, q: 1 }));
      }
      const put = (list, out) => { for (const g of list) out.push(g.rotateY(Math.PI - f).translate(Math.sin(f) * R, 0, -Math.cos(f) * R)); };
      put(B, bone); put(C, chitin); put(E, resin); put(G, glow); put(L, glass);
    }
    if (own) glass.push(new THREE.SphereGeometry(GG_R, far ? 12 : 22, far ? 8 : 15).translate(...GG));
    for (const list of [bone, chitin, glow, glass]) for (const g of list) g.translate(FOOT[0], FOOT[1], FOOT[2]);
    if (!far) for (const g of resin) g.translate(FOOT[0], FOOT[1], FOOT[2]);
    const base = far ? { bone, chitin } : { bone, chitin, resin };
    return { base, glass: { glassF: glass }, seams: { glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp), P = plan(KIND.variant(dev));
    shapes(S.g);
    v.a0 = P.p[0]; v.R = P.p[1]; v.sp = P.sp; v.hub = P.own; v.up = P.p[3]; v.off = P.p[4];
    v.hue = ''; v.col = rawCol(0.72, 0.85, 1);
    // the glass (the great globe's and the four)
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.1, 0.16, 0.2), uAlpha: 0.2 };
    D._mesh(D._kg(dev.kv).glass.glassF, S.m.glassF, v.glassDv, near).renderOrder = 9;
    // the seams of light in the column and the pedestals (their own strength: they sink when the gallery is switched off)
    v.seamDv = { uColor: dev.u.uGlowC, uI: 0.01 };
    D._mesh(D._kg(dev.kv).seams.glow, S.m.glow, v.seamDv, near).renderOrder = 10;
    // the belt, in a frame of its own turned to its side
    v.belt = new THREE.Group(); v.belt.rotation.y = -P.p[2]; v.belt.position.set(FOOT[0], FOOT[1], FOOT[2]); near.add(v.belt);
    v.beltDv = { uLL: dev.u.uLL, uGlowC: v.col, uGlowI: 0, uScroll: 0 };
    v.beltM = D._mesh(S.g.ignBelt, S.m.tread, v.beltDv, v.belt);
    // what turns: the drums about x, the shaft about its own length (their matrices are written by hand: nothing boxed)
    v.dr0 = D._mesh(S.g.ignDrum, S.m.bone, dev.u, v.belt); v.dr1 = D._mesh(S.g.ignDrum, S.m.bone, dev.u, v.belt);
    const axle = new THREE.Group(); axle.position.set(GEAR[0], GEAR[1], GEAR[2]); v.belt.add(axle);
    axle.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(DIVE[0] - GEAR[0], DIVE[1] - GEAR[1], DIVE[2] - GEAR[2]).normalize());
    v.shaft = D._mesh(S.g.ignShaft, S.m.bone, dev.u, axle);
    for (const m of [v.dr0, v.dr1, v.shaft]) m.matrixAutoUpdate = false;
    v.dr0.matrix.setPosition(0, LO[0], LO[1]); v.dr1.matrix.setPosition(0, UP[0], UP[1]);
    // the lights: soft hearts of the four globes (0-3), the great globe (4), the insulators from the bottom up (5...), then
    // the beads of light that run through the floor's veins, then the air round the bolt
    v.coreDv = { uColor: v.col, uI: 0.99 };
    v.core = D._inst(S.g.quad, S.m.glowSoft, v.coreDv, CORES, v.grp, true); v.core.renderOrder = 10;
    v.ck = new Float32Array(CORES); v.cs = new Float32Array(CORES); v.cp = new Float32Array(CORES * 3);
    for (let k = 0; k < 4; k++) { const f = v.a0 + k * Math.PI / 2, r = v.R + GLOBE.z; v.cp[k * 3] = FOOT[0] + Math.sin(f) * r; v.cp[k * 3 + 1] = PED_H + GLOBE.y; v.cp[k * 3 + 2] = FOOT[2] - Math.cos(f) * r; v.cs[k] = 0.62; }
    for (let i = 4; i < CORES; i++) { v.cp[i * 3] = FOOT[0]; v.cp[i * 3 + 2] = FOOT[2]; }
    v.cp[13] = GG[1]; v.cs[4] = P.own ? 3 : 0;
    for (let i = 0; i < DISCS; i++) { v.cp[(5 + i) * 3 + 1] = discY(i, v.sp) + 0.02; v.cs[5 + i] = P.own ? 1.7 - 0.07 * i : 0; }
    for (let i = 0; i < 4 * BEADS; i++) v.cs[5 + DISCS + i] = 0.34;
    for (let i = 0; i < HALO; i++) { const n = CORES - HALO + i; v.cs[n] = P.own ? 2.6 : 0; v.cp[n * 3 + 1] = GG[1] + 0.6 + (P.sp - 1.4 - GG[1]) * (i + 0.5) / HALO; }
    v.vp = [];                                         // (the veins, the device's frame: 17 points each, just over the sheath)
    for (let k = 0; k < 4; k++) {
      const f = v.a0 + k * Math.PI / 2, sn = Math.sin(Math.PI - f), cs = Math.cos(Math.PI - f), c = new THREE.CatmullRomCurve3(veinPath(k, v.R).map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal'), out = new Float32Array(51);
      for (let i = 0; i <= 16; i++) { const p = c.getPointAt(i / 16); out[i * 3] = FOOT[0] + p.x * cs + p.z * sn + Math.sin(f) * v.R; out[i * 3 + 1] = p.y + 0.06; out[i * 3 + 2] = FOOT[2] - p.x * sn + p.z * cs - Math.cos(f) * v.R; }
      v.vp.push(out);
    }
    v.im = v.core.instanceMatrix.array; v.ic = v.core.instanceColor.array;
    for (let i = 0; i < CORES; i++) { v.im[i * 16 + 12] = v.cp[i * 3]; v.im[i * 16 + 13] = v.cp[i * 3 + 1]; v.im[i * 16 + 14] = v.cp[i * 3 + 2]; v.im[i * 16 + 15] = 1; }
    // the living light, in the world: filaments inside the five globes and the hair that lifts (tend); the crown's corona,
    // the bolt, what runs down a chain (bolt). A ribbon's width is its strength: thin is faint
    v.tendDv = { uColor: v.col, uI: 0.01 }; v.tend = D._ribbons(4 * 3 + 5 + 4 * 6, SEG, S.m.glow, v.tendDv, v.att); v.tend.mesh.renderOrder = 11;
    v.boltDv = { uColor: v.col, uI: 0.01 }; v.bolt = D._ribbons(B_RUN + 4, BSEG, S.m.glow, v.boltDv, v.att); v.bolt.mesh.renderOrder = 11;
    v.pts = new Float32Array((BSEG + 1) * 3); v.W = new Float64Array(6); v.W[4] = v.W[5] = 0.35;
    v.to = new Uint8Array(41); v.bo = new Uint8Array(B_RUN + 4);          // (which ribbons are drawn)
    // the four ground chains: from the horns, idle or in their cups
    v.chain = D._flex(4, 12, 5, S.m.bone, dev.u, v.att);
    v.ca = []; v.cb = []; v.cc = [];
    v.hp = [];                                         // (the horns' outer halves, world: where the corona sits)
    for (let k = 0; k < 4; k++) {
      v.ca.push(new THREE.Vector3()); v.cb.push(new THREE.Vector3()); v.cc.push(new THREE.Vector3());
      v.hp.push(new Float32Array((BSEG + 1) * 3));
    }
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.w = new THREE.Vector3(); v.q = new THREE.Quaternion(); v.n = new Int8Array(4).fill(-1);
    v.rt = randTable(dev.seed + 5, 256);
    v.s = new Float64Array(18); v.gt = new Float64Array(4); v.fl = new Float64Array(4); v.vb = new Float64Array(4 * BEADS);
    for (let i = 0; i < 4 * BEADS; i++) v.vb[i] = (i % BEADS + 0.23 * (i / BEADS | 0)) / BEADS;
    v.gb = new Int32Array(1); v.stS = null; v.cfgS = null; v.s[S_HORN] = 1;                         // (see S_CH ...)
    v.fk = new Float64Array(4); v.gd = new Float64Array(4); v.dr = new Float64Array(4); v.gw = new Uint8Array(4); v.gs = new Float64Array(4).fill(-1);
    v.s[S_ARC] = 9; v.s[S_LIVE] = 1; v.s[S_CH] = c01(dev.st.ch);
    v.px = 1e9; v.odd = false; v.hx = 0.5; v.hz = 0.5;
  },

  frame(D, dev, v, f) {
    // (S_ON: 0 switched off or without power - the belt stands and every light sinks to a quarter; glowK and pwK never do that alone)
    const s = v.s, dt = f.dt, G = dev.glowK, sparks = Math.min(1.5, dev.look.sparksK);
    if (dev.st !== v.stS) heed(v, dev.st);
    const gnd = v.gb[0];
    if (v.px !== dev.ox + dev.oz * 977 + dev.yaw) lay(D, dev, v);
    if (dev.cfg !== v.cfgS) looks(v, dev.cfg);
    s[S_ON] = dev.pw * 5;
    if (!(s[S_ON] < 1)) s[S_ON] = 1;
    if (s[S_OFF] > 0) s[S_ON] = 0;
    // (sinks and rises over half a second: with glowK's own steps no light moves more than the rule lets it)
    const dl = 0.25 + 0.75 * s[S_ON] - s[S_LIVE];
    s[S_LIVE] += dl > 0.03 ? 0.03 : dl < -0.03 ? -0.03 : dl;
    const K = G * s[S_LIVE];
    // ---- the state, eased
    s[S_CH] += (s[S_PILE] - s[S_CH]) * (1 - Math.exp(-dt * (s[S_BLEED] > 0 ? 0.8 : 1.6)));
    const run = s[S_PACE] * s[S_ON] * dev.pwK;
    s[S_BS] += (run - s[S_BS]) * (1 - Math.exp(-dt * 1.1));
    s[S_ROLL] = (s[S_ROLL] + s[S_BS] * 1.6 * dt) % 64;
    s[S_TURN] = (s[S_TURN] + s[S_BS] * 1.6 / DR * dt) % TAU;
    turned(v);
    s[S_T] = (s[S_T] + dt) % 3600;
    s[S_PH] = (s[S_PH] + TAU * 0.3 * Math.min(2, dev.look.pulseK) * dt) % TAU;     // (a slow breath, 0.3 a second: far under the pulse limit)
    // ---- the bolt: up in at least eight frames, away in 1.2 s
    s[S_ARC] = Math.min(9, s[S_ARC] + dt);
    const want = s[S_ARC] < 0.42 ? 1 : 0, up = dt * 5 < 0.125 ? dt * 5 : 0.125, dn = dt / 1.2 < 0.125 ? dt / 1.2 : 0.125;
    s[S_AK] += want - s[S_AK] > up ? up : want - s[S_AK] < -dn ? -dn : want - s[S_AK];
    const ak = s[S_AK], ch = s[S_CH], calm = 1 - 0.75 * ak, breath = 0.9 + 0.1 * Math.sin(s[S_PH]);
    // ---- the hearts of light
    v.q.copy(dev.qInv).multiply(f.cam.quaternion);
    for (let k = 0; k < 4; k++) {
      const p = v.n[k], g = gnd >> (p < 0 ? k : p) & 1;
      s[S_H] = 0;                                      // (how well she gathers: nothing with her chain down, or the belt still)
      if (p >= 0 && g === 0 && dev.occ[p] && s[S_ON] > 0) s[S_H] = v.gt[p];
      v.fk[k] += (s[S_H] * (0.35 + 0.65 * ch) - v.fk[k]) * (1 - Math.exp(-dt * (0.8 + 0.8 * g)));
      v.fl[k] += (s[S_H] - v.fl[k]) * (1 - Math.exp(-dt * 1.4));
      v.gd[k] += (g - v.gd[k]) * (1 - Math.exp(-dt * 3.2));
      v.dr[k] = Math.max(0, v.dr[k] - dt / 4, g * (1 - v.gw[k]));
      v.gw[k] = g;
      v.ck[k] += glowStep((0.12 + 0.95 * v.fk[k] * breath) * calm * G - v.ck[k]);
    }
    v.ck[4] += glowStep((0.3 + 0.8 * ch * breath * (1 - 0.6 * ak) + 0.15 * ak) * G - v.ck[4]);
    for (let i = 0; i < DISCS; i++) {
      const lit = c01(ch * (DISCS + 0.5) - i);         // (a charge climbs the mast; the bolt takes them in turn)
      v.ck[5 + i] += glowStep((1.1 * lit * lit * calm + 0.45 * ak * c01(s[S_ARC] * 14 - i)) * G - v.ck[5 + i]);
    }
    veins(v, dev, f);
    air(v, dev);
    // (quads that face the camera, written straight into their arrays: nothing made, nothing boxed)
    const x = v.q.x, y = v.q.y, z = v.q.z, w = v.q.w, im = v.im, ic = v.ic;
    const xx = 1 - 2 * (y * y + z * z), xy = 2 * (x * y + z * w), xz = 2 * (x * z - y * w), yx = 2 * (x * y - z * w), yy = 1 - 2 * (x * x + z * z), yz = 2 * (y * z + x * w);
    const zx = 2 * (x * z + y * w), zy = 2 * (y * z - x * w), zz = 1 - 2 * (x * x + y * y);
    for (let i = 0; i < CORES; i++) {
      const c = v.cs[i] * (i < 4 || i >= 5 + DISCS ? 1 : 1 + 0.2 * ak), o = i * 16, q = i * 3;
      im[o] = xx * c; im[o + 1] = xy * c; im[o + 2] = xz * c; im[o + 4] = yx * c; im[o + 5] = yy * c; im[o + 6] = yz * c; im[o + 8] = zx * c; im[o + 9] = zy * c; im[o + 10] = zz * c;
      ic[q] = ic[q + 1] = ic[q + 2] = v.ck[i];
    }
    // (from where it is, for a broken machine's lights were put down for it; slowly, for each heart has steps of its own on top)
    const dc = s[S_LIVE] - v.coreDv.uI;
    v.coreDv.uI += dc > 0.03 ? 0.03 : dc < -0.03 ? -0.03 : dc;
    v.seamDv.uI += glowStep(0.8 * K - v.seamDv.uI);
    v.core.instanceMatrix.needsUpdate = true; v.core.instanceColor.needsUpdate = true;
    // ---- the belt
    v.beltDv.uScroll = s[S_ROLL];
    v.beltDv.uGlowI += glowStep(0.3 * Math.min(1, s[S_BS] * 1.4) * K - v.beltDv.uGlowI);
    const bg = s[S_SLIP] > 0 ? D.S.g.ignSlack : D.S.g.ignBelt;
    if (v.beltM.geometry !== bg) v.beltM.geometry = bg;
    if (!f.full) return;
    // ---- near: the filaments, the hair, the corona, the bolt, the chains
    v.tendDv.uI += glowStep(0.95 * K - v.tendDv.uI);
    v.boltDv.uI += glowStep((0.6 + 0.3 * ak) * K - v.boltDv.uI);
    v.W[1] = f.cam.position.x; v.W[2] = f.cam.position.y; v.W[3] = f.cam.position.z;
    for (let k = 0; k < 4; k++) {                      // (her globe lights her: every frame, for her own light is set anew each)
      const m = v.n[k] >= 0 ? D._model(f.occ[v.n[k]]) : null, L = LUM[(Math.min(1, v.ck[k] * s[S_LIVE]) * 11.99) | 0];
      if (m && L > m.lightF && m.setLight) m.setLight(L, m.torchF);
    }
    v.odd = !v.odd;                                    // (each half of the living light every other frame; the bolt every one)
    if (v.odd) filaments(D, dev, v, f, sparks);
    if (!v.odd || ak > 0.01) crown(D, dev, v, f, sparks);
    for (let k = 0; k < 4; k++) {
      // (idle, a chain hangs in a loop under its horn; lowered, its end lies in the cup)
      const g = v.gd[k];
      if (Math.abs(g - v.gs[k]) < 0.002) continue;
      v.gs[k] = g;
      const a = v.ca[k], b = v.cb[k], c = v.cc[k];
      v.w.set(b.x + (c.x - b.x) * g, b.y + (c.y - b.y) * g, b.z + (c.z - b.z) * g);
      v.chain.set(k, a, v.w, SAG[(g * 99.99) | 0], 0.015);
    }
    v.chain.commit();
  },

  onFx(D, dev, v, m) {
    if (!v || m.kind !== 'hollow_arc') return;
    v.s[S_ARC] = 0; v.s[S_SEED] = (v.s[S_SEED] + 37) % 251;
  },
};
export default KIND;

// ---- the places of v.s
const S_CH = 0, S_BS = 1, S_ARC = 2, S_AK = 3, S_ROLL = 4, S_T = 5, S_SEED = 6, S_PH = 7, S_LIVE = 8, S_ON = 9,
  S_PILE = 10, S_PACE = 11, S_SLIP = 12, S_BLEED = 13, S_OFF = 14, S_HORN = 15, S_TURN = 16, S_H = 17;      // (what the tile last said)

// the drums and the shaft at their angle, written into their matrices
function turned(v) {
  const s = Math.sin(v.s[S_TURN]), c = Math.cos(v.s[S_TURN]);
  for (let i = 0; i < 2; i++) { const m = i ? v.dr1 : v.dr0, e = m.matrix.elements; e[5] = c; e[6] = s; e[9] = -s; e[10] = c; m.matrixWorldNeedsUpdate = true; }
  const e = v.shaft.matrix.elements;
  e[0] = c; e[2] = -s; e[8] = s; e[10] = c; v.shaft.matrixWorldNeedsUpdate = true;
}
// the air round the bolt: lit as it climbs, and the last of it to go
function air(v, dev) {
  const G = dev.glowK, ak = v.s[S_AK], up = Math.min(1, v.s[S_ARC] * 2.6);
  for (let i = 0; i < HALO; i++) {
    const n = CORES - HALO + i, near = (up - (i + 0.5) / HALO) * 4 + 1;
    v.ck[n] += glowStep(0.34 * ak * Math.max(0, Math.min(1, near)) * G - v.ck[n]);
  }
}
// the light on its way: beads that creep from each pedestal to the column, faster and brighter the better she gathers;
// none where nothing is gathered. A bead is dark at both ends of its way, so it comes and goes without a step
function veins(v, dev, f) {
  const dt = f.dt, G = dev.glowK;
  for (let k = 0; k < 4; k++) {
    const fl = v.fl[k], P = v.vp[k];
    for (let j = 0; j < BEADS; j++) {
      const b = k * BEADS + j, n = 5 + DISCS + b;
      v.vb[b] = (v.vb[b] + dt * 0.3 * fl) % 1;
      const u = v.vb[b] * 16, i = u < 15.99 ? u | 0 : 15, t = u - i, o = i * 3, m = n * 16;
      v.im[m + 12] = P[o] + (P[o + 3] - P[o]) * t; v.im[m + 13] = P[o + 1] + (P[o + 4] - P[o + 1]) * t; v.im[m + 14] = P[o + 2] + (P[o + 5] - P[o + 2]) * t;
      v.ck[n] += glowStep(0.95 * Math.min(1, fl * 1.6) * Math.sin(Math.PI * v.vb[b]) * G - v.ck[n]);
    }
  }
}

// a lathe that has stood here for a hundred years: k its own lean, droop and chips (its rims worn, its top and foot in place)
function worn(g, k) {
  const p = g.attributes.position, n = k * 1.9 + 0.6;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), l = Math.hypot(x, z), a = Math.atan2(z, x), rim = c01((l - 0.49) / 0.06), mid = Math.sin(Math.PI * c01(y / 0.55));
    const c = Math.pow(Math.max(0, Math.sin(a * 2 + n + y * 5)), 14) * 0.16 + Math.pow(Math.max(0, Math.sin(a * 5 + n * 3 - y * 9)), 10) * 0.07, m = 1 - rim * c;
    p.setXYZ(i, x * m + 0.018 * mid * Math.cos(n * 2), y - rim * mid * 0.022 * (1 + Math.sin(a + n * 4)), z * m + 0.018 * mid * Math.sin(n * 2));
  }
  g.computeVertexNormals();
  return g;
}

// a fixed table of random numbers: a strike draws its bends from it, so a frame makes nothing
function randTable(seed, n) { const r = seeded(seed), t = new Float32Array(n); for (let i = 0; i < n; i++) t[i] = r(); return t; }
// the insulators' heights up the mast
function discY(i, sp) { return 5.55 + (sp - 0.8 - 5.55) * Math.pow(i / (DISCS - 1), 1.12); }
// the last part of a path of points, from the fraction t on
function tail(path, t) {
  const c = new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal'), out = [];
  for (let i = 0; i <= 6; i++) { const p = c.getPointAt(t + (1 - t) * i / 6); out.push([p.x, p.y, p.z]); }
  out[6][1] += 0.05;
  return out;
}

// a sine from a table (the living light asks for a thousand a frame)
const SINE = new Float32Array(2048);
for (let i = 0; i < 2048; i++) SINE[i] = Math.sin(i / 2048 * TAU);
const sn_ = (a) => SINE[(a * 325.94932 + 65536) & 2047], cs_ = (a) => SINE[(a * 325.94932 + 66048) & 2047];
// one ribbon of the device's strips, square to its line and to the view (biomech.ribbonStrips lays out the geometry; its own
// set() asks Math.hypot, which boxes its numbers: this one makes nothing). W: [width, the camera's x, y, z, how wide it begins, ends]
function strip(rb, i, P, W) {
  const pos = rb.geometry.attributes.position.array, seg = rb.seg, w = W[0] * 0.5, cx = W[1], cy = W[2], cz = W[3];
  let o = i * (seg + 1) * 6;
  for (let p = 0; p <= seg; p++, o += 6) {
    const q = p * 3, a = p ? q - 3 : q, b = p < seg ? q + 3 : q, x = P[q], y = P[q + 1], z = P[q + 2];
    const tx = P[b] - P[a], ty = P[b + 1] - P[a + 1], tz = P[b + 2] - P[a + 2], vx = cx - x, vy = cy - y, vz = cz - z;
    let sx = ty * vz - tz * vy, sy = tz * vx - tx * vz, sz = tx * vy - ty * vx;
    const l = (p === 0 ? W[4] : p === seg ? W[5] : 1) * w / Math.sqrt(sx * sx + sy * sy + sz * sz + 1e-18);
    sx *= l; sy *= l; sz *= l;
    pos[o] = x - sx; pos[o + 1] = y - sy; pos[o + 2] = z - sz; pos[o + 3] = x + sx; pos[o + 4] = y + sy; pos[o + 5] = z + sz;
  }
}
// ... and one put away (once: `on` remembers)
function none(rb, i, on) {
  if (!on[i]) return;
  on[i] = 0;
  const n = (rb.seg + 1) * 6;
  rb.geometry.attributes.position.array.fill(0, i * n, i * n + n);
}

// the tile's words into the kind's own numbers, once for each tile that comes (the frame reads numbers only: a new tile is a
// new object, and a long function that reads it is slow again after each)
function heed(v, st) {
  const s = v.s;
  v.stS = st;
  s[S_PILE] = c01(st.ch); s[S_SLIP] = st.slip ? 1 : 0; s[S_PACE] = st.slip ? 0 : c01(st.bs);
  const gat = Number.isFinite(st.gat) ? st.gat | 0 : 255;
  for (let i = 0; i < 4; i++) { const g = gat >> 2 * i & 3; v.gt[i] = g ? 0.4 + 0.2 * g : 0; }
  v.gb[0] = st.gnd | 0; s[S_BLEED] = st.bleed ? 1 : 0; s[S_OFF] = st.on === false ? 1 : 0;
}

// its Looks, the same way: the hue of its light, and the panel's 'Horn glow' (0.5 as it is made)
function looks(v, cfg) {
  v.cfgS = cfg;
  if (cfg.corona !== v.hue) { v.hue = cfg.corona; setHex(v.col, v.hue, HUE); }
  v.s[S_HORN] = cfg.horn >= 0 ? Math.min(2, cfg.horn * 2) : 1;
}

// where everything of the world stands (made once, and again when the device's place is told anew)
function lay(D, dev, v) {
  v.px = dev.ox + dev.oz * 977 + dev.yaw;
  const p = v.a, loc = v.b;
  v.n.fill(-1); v.gs.fill(-1);
  D._toWorld(dev, p.set(FOOT[0], FOOT[1], FOOT[2])); v.hx = p.x; v.hz = p.z;                   // (the spire's axis)
  for (let i = 0; i < 4; i++) {
    if (D.seatOf(dev, i, p) === null) continue;
    D._toLocal(dev, p, loc);
    const k = Math.round((Math.atan2(loc.x - FOOT[0], FOOT[2] - loc.z) - v.a0) / (Math.PI / 2));
    v.n[((k % 4) + 4) % 4] = i;
  }
  for (let k = 0; k < 4; k++) {
    const f = v.a0 + k * Math.PI / 2, sn = Math.sin(f), cs = Math.cos(f), R = v.R;
    const h = tail(hornPath(f + v.off + [0.04, -0.07, 0.03, 0.09][k], LONG[k], v.up), 0.42);
    for (let i = 0; i <= BSEG; i++) {
      const u = i / BSEG * 6, j = Math.min(5, Math.floor(u)), t = u - j;
      p.set(FOOT[0] + h[j][0] + (h[j + 1][0] - h[j][0]) * t, h[j][1] + (h[j + 1][1] - h[j][1]) * t, FOOT[2] + h[j][2] + (h[j + 1][2] - h[j][2]) * t);
      D._toWorld(dev, p); v.hp[k][i * 3] = p.x; v.hp[k][i * 3 + 1] = p.y; v.hp[k][i * 3 + 2] = p.z;
    }
    // a pedestal's frame to the device's: x to her right, -z to the spire
    const at = (x, y, z, out) => D._toWorld(dev, out.set(FOOT[0] + sn * (R + z) - cs * x, y, FOOT[2] - cs * (R + z) - sn * x));
    D._toWorld(dev, v.ca[k].set(FOOT[0] + h[0][0], h[0][1] - 0.05, FOOT[2] + h[0][2])); at(0.42, 3.05, 1.72 - R, v.cb[k]); at(CUP[0], CUP[1] + 0.02, CUP[2], v.cc[k]);
  }
}

// the light a globe throws on her, by its strength (in twelfths: numbers made once)
const SAG = [null]; for (let i = 0; i < 100; i++) SAG[i] = 0.62 - 0.5 * i / 99 + 1e-7;     // (how far a chain hangs, the same way)
const LUM = [null, ...Array.from({ length: 13 }, (_, i) => 0.42 + 0.35 * i / 12)].slice(1);
// filaments in a globe: from its heart to the glass, wandering; two of the three in hers end under her palms. Then her hair.
const NEAR_HAND = [[-0.66, 0.33, 0.68], [0.66, 0.33, 0.68], [0.2, -0.3, -0.93]];
function filaments(D, dev, v, f, sparks) {
  const T = v.tend, P = v.pts, W = v.W, t = v.s[S_T], ch = v.s[S_CH], ak = v.s[S_AK];
  let n = 0;
  for (let k = 0; k < 4; k++) {
    const fk = v.fk[k], sn = sn_(v.a0 + k * Math.PI / 2), cs = cs_(v.a0 + k * Math.PI / 2);
    const cx = v.cp[k * 3], cz = v.cp[k * 3 + 2], wx = dev.ox + cx * dev.cos + cz * dev.sin, wy = dev.oy + v.cp[k * 3 + 1], wz = dev.oz - cx * dev.sin + cz * dev.cos;
    for (let j = 0; j < 3; j++, n++) {
      if (fk < 0.03) { none(T, n, v.to); continue; }
      const d = NEAR_HAND[j], ph = t * (0.8 + 0.23 * j) + k * 1.7 + j * 2.1, sw = j === 2 ? 0.9 : 0.12;
      let x = d[0] + sw * sn_(ph), y = d[1] + sw * 0.6 * sn_(ph * 0.73 + 1), z = d[2] + sw * cs_(ph * 0.61);
      const l = GLOBE.r * 0.97 / Math.sqrt(x * x + y * y + z * z); x *= l; y *= l; z *= l;
      // (the pedestal's frame, the device's, the world's)
      const lx = sn * z - cs * x, lz = -cs * z - sn * x, gx = lx * dev.cos + lz * dev.sin, gz = lz * dev.cos - lx * dev.sin;
      for (let i = 0; i <= SEG; i++) {
        const u = i / SEG, b = u * (1 - u) * 0.11, a = i * 3;
        P[a] = wx + gx * u + b * sn_(t * 5.1 + i * 1.9 + n); P[a + 1] = wy + y * u + b * sn_(t * 4.3 + i * 2.3 + n * 2); P[a + 2] = wz + gz * u + b * cs_(t * 4.7 + i * 1.7 + n);
      }
      W[0] = 0.004 + 0.016 * fk * sparks; strip(T, n, P, W); v.to[n] = 1;
    }
  }
  // the great globe's five, always feeling for the horns
  for (let j = 0; j < 5; j++, n++) {
    if (!v.hub) { none(T, n, v.to); continue; }
    const a = j * TAU / 5 + t * 0.21 + 0.5 * sn_(t * 0.37 + j * 2), y = GG_R * (0.75 * sn_(t * 0.31 + j * 1.9)), r = Math.sqrt(Math.max(0.01, GG_R * GG_R * 0.95 - y * y));
    const gx = sn_(a) * r, gz = cs_(a) * r;
    for (let i = 0; i <= SEG; i++) {
      const u = i / SEG, b = u * (1 - u) * 0.3, q = i * 3;
      P[q] = v.hx + gx * u + b * sn_(t * 4.1 + i * 1.7 + j); P[q + 1] = dev.oy + GG[1] + y * u + b * sn_(t * 3.7 + i * 2.1 + j * 2); P[q + 2] = v.hz + gz * u + b * cs_(t * 4.4 + i * 1.5 + j);
    }
    W[0] = (0.008 + 0.03 * ch) * (1 - 0.6 * ak) * Math.min(1, sparks); strip(T, n, P, W); v.to[n] = 1;
  }
  // her hair: six strands lift from her crown, each on its own waver (her own hair is left alone: this is the light on it)
  for (let k = 0; k < 4; k++) {
    const m = v.n[k] >= 0 ? D._model(f.occ[v.n[k]]) : null, up = v.fk[k];
    for (let j = 0; j < 6; j++, n++) {
      if (!m || up < 0.2) { none(T, n, v.to); continue; }
      // (her head's own pixels to the world, straight from its matrix: _model brought it up to date)
      const a = j / 6 * TAU + 0.4 * k, c = cs_(a), s = sn_(a), e = m.j.head.matrixWorld.elements;
      const rx = (6.4 + 1.6 * sn_(t * 0.9 + j * 1.3 + k)) * c, ry = 9 + 4.5 * up, rz = (6.4 + 1.6 * cs_(t * 0.8 + j * 2.1)) * s, px = 4 * c, py = 7.6, pz = 4 * s;
      const ax = e[0] * px + e[4] * py + e[8] * pz + e[12], ay = e[1] * px + e[5] * py + e[9] * pz + e[13], az = e[2] * px + e[6] * py + e[10] * pz + e[14];
      const bx = e[0] * rx + e[4] * ry + e[8] * rz + e[12] - ax, by = e[1] * rx + e[5] * ry + e[9] * rz + e[13] - ay, bz = e[2] * rx + e[6] * ry + e[10] * rz + e[14] - az;
      for (let i = 0; i <= SEG; i++) {
        const u = i / SEG, q = i * 3, wv = u * u * 0.03 * sn_(t * 2.2 + u * 5 + j * 1.7);
        P[q] = ax + bx * Math.sqrt(u) + wv; P[q + 1] = ay + by * u * (0.4 + 0.6 * u); P[q + 2] = az + bz * Math.sqrt(u) + wv;
      }
      W[0] = 0.0045 * c01((up - 0.2) * 3); strip(T, n, P, W); v.to[n] = 1;
    }
  }
  T.geometry.attributes.position.needsUpdate = true;
}

// the corona on the four long horns, the bolt up the inside of the spire, what runs down a lowered chain
function crown(D, dev, v, f, sparks) {
  const B = v.bolt, P = v.pts, W = v.W, t = v.s[S_T], ch = v.s[S_CH], ak = v.s[S_AK], R = v.rt, seed = v.s[S_SEED] | 0;
  const rise = c01(v.s[S_ARC] * 2.6), y0 = GG[1] + 0.4, top = y0 + (v.sp - 0.3 - y0) * rise;
  // (one line of three ribbons end to end, and forks that leave it for the strands. Its bends come from the table, two
  // sizes of them, and slide from one drawing to the next three times a second: it lives, and nothing blinks)
  const ph = v.s[S_T] * 3, fl = Math.floor(ph), mix = smooth(ph - fl), na = (seed + fl * 7) & 255, nb = (na + 7) & 255;
  for (let j = 0; j < BOLT + FORKS; j++) {
    if (ak < 0.01 || !v.hub) { none(B, j, v.bo); continue; }
    const fork = j >= BOLT, f0 = fork ? 0.1 + 0.17 * (j - BOLT) : j / BOLT, len = fork ? 0.1 : 1 / BOLT, h0 = fork ? f0 * 3 * BSEG | 0 : 0;
    if (fork && f0 + len > rise * 1.02) { none(B, j, v.bo); continue; }
    const si = (j - BOLT) % 2, ye = y0 + (v.sp - 0.3 - y0) * (f0 + len), re = WIDE(ye), ae = si * TAU / 3 + (si ? 0.18 : 0) + WIND(ye);
    for (let i = 0; i <= BSEG; i++) {
      const u = i / BSEG, q = i * 3, h = f0 + len * u, n = fork ? h0 : j * BSEG + i;
      const y = fork ? y0 + (v.sp - 0.3 - y0) * h : y0 + (top - y0) * h, wide = (0.24 - 0.1 * h) * Math.min(1, h * 8), fine = 0.075 - 0.02 * h;
      // (the slow wander, a bend in four points; the crackle on it, one a point)
      const w0 = n >> 2, wt = smooth((n & 3) / 4);
      let lx = 0, lz = 0;
      for (let d = 0; d < 2; d++) {
        const o = d ? nb : na, g = d ? mix : 1 - mix, a = R[(o + w0 * 3) & 255] * TAU, b = R[(o + w0 * 3 + 3) & 255] * TAU, c = R[(o + n * 5 + 90 + (fork ? i * 5 + j * 31 : 0)) & 255] * TAU;
        lx += g * (wide * (cs_(a) * (1 - wt) + cs_(b) * wt) + fine * cs_(c)); lz += g * (wide * (sn_(a) * (1 - wt) + sn_(b) * wt) + fine * sn_(c));
      }
      if (fork) { lx = lx * (1 - u) + sn_(ae) * re * u; lz = lz * (1 - u) - cs_(ae) * re * u; }
      P[q] = v.hx + lx * dev.cos + lz * dev.sin; P[q + 1] = dev.oy + y + (fork ? 0.05 * R[(na + i * 3 + j) & 255] : 0); P[q + 2] = v.hz - lx * dev.sin + lz * dev.cos;
    }
    W[0] = (fork ? 0.016 : 0.042 - 0.006 * j) * ak; W[4] = fork || !j ? 0.35 : 1; W[5] = !fork && j < BOLT - 1 ? 1 : 0.2;
    strip(B, j, P, W); v.bo[j] = 1;
  }
  W[4] = W[5] = 0.35;
  const cw = ch * ch * (1 - 0.85 * ak) * Math.min(1, sparks) * v.s[S_HORN];
  for (let j = 0; j < 8; j++) {
    const n = B_COR + j, h = v.hp[j >> 1];
    if (cw < 0.03) { none(B, n, v.bo); continue; }
    for (let i = 0; i <= BSEG; i++) {
      const q = i * 3, a = t * (1.3 + 0.2 * j) + i * 1.1 + j * 2.6, r = 0.035 + 0.075 * (1 - i / BSEG) + 0.02 * sn_(t * 2.7 + i * 2 + j);
      P[q] = h[q] + cs_(a) * r; P[q + 1] = h[q + 1] + 0.03 * sn_(a * 1.3); P[q + 2] = h[q + 2] + sn_(a) * r;
    }
    W[0] = 0.028 * cw * (0.75 + 0.25 * sn_(t * 1.7 + j)); strip(B, n, P, W); v.bo[n] = 1;
  }
  for (let k = 0; k < 4; k++) {
    const w = v.dr[k] * v.gd[k], a = v.ca[k], c = v.cc[k];
    if (w < 0.03) { none(B, B_RUN + k, v.bo); continue; }
    for (let i = 0; i <= BSEG; i++) {
      const u = i / BSEG, q = i * 3, z = 0.03 * sn_(u * Math.PI);
      P[q] = a.x + (c.x - a.x) * u + z * sn_(t * 9 + i * 2.2); P[q + 1] = a.y + (c.y - a.y) * u - 0.48 * u * (1 - u); P[q + 2] = a.z + (c.z - a.z) * u + z * cs_(t * 8 + i * 2.6);
    }
    W[0] = 0.03 * w; strip(B, B_RUN + k, P, W); v.bo[B_RUN + k] = 1;
  }
  B.geometry.attributes.position.needsUpdate = true;
}

// ---- its voice: the belt's hum, rising with its pace and fuller as the pile grows; a dry hiss of corona over it
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sawtooth'; o2.type = 'sine'; o.frequency.value = 46; o2.frequency.value = 92.5; lp.type = 'lowpass'; lp.frequency.value = 180;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, lp, gain], o, o2, lp, next: 0.5 };
  }
  const bs = v ? v.s[S_BS] : 0, ch = v ? v.s[S_CH] : 0, s = dev.snd, t = c.currentTime;
  s.gain.gain.setTargetAtTime(k * (0.035 * bs + 0.02 * ch), t, 0.3);
  s.o.frequency.setTargetAtTime(38 + 26 * bs, t, 0.5); s.o2.frequency.setTargetAtTime(76.8 + 52 * bs, t, 0.5); s.lp.frequency.setTargetAtTime(130 + 260 * ch, t, 0.5);
  s.next -= f.dt;
  if (s.next <= 0) { s.next = 0.7 + 1.3 * dice(v); if (ch > 0.3 && au.vol.effects > 0.01) au._burst(5200, 0.5, 0.012 * k * ch * ch / au.vol.effects, 0.6, 'highpass'); }
}
function dice(v) { return v ? v.rt[(v.s[S_T] * 13 | 0) & 255] : 0.5; }

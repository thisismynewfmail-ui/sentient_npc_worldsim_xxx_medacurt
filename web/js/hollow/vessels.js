// What hangs under the Ways' rails (docs/hollow-kinds/ways.md; design/transport.md 8): the rail's own segments, the trolleys
// and racks, and the vessels of every resource - geometry only, made once a page's hub (ways.js draws all of it, instanced).
//
// A rack's frame: the origin on the rail's line, +z the way it travels, +y up, +x its right. The rack is 0.80 m across, 1.0 m along
// the rail and 1.65 m high, hung 0.4 m under it (transport.md 3.1; the server keeps 0.50 m to each side and 2.15 m under the rail
// clear). A vessel's frame: the middle of its foot, on its shelf.
//
// No program of its own (bmat.js's PROGRAM_FORMS): bone and chitin are the lit materials' BATCH form; a vessel is the cut
// crystals' form with a colour ('cryst', 'instc') - its colour given a VERTEX instead of an instance: three binds a geometry's own
// `instanceColor` before the mesh's - so one draw holds glass, bone claws, stopper and what glows inside. That program lights a
// colour c by 0.45 * uI * c of itself: what should glow is painted over 1, what should not is painted dark.
import * as THREE from 'three';
import { sweep, ribBand, vertebra, box, mergeX, boneKnot, seeded, tubeGrid } from './biomech.js';

const TAU = Math.PI * 2;
export const RACK = Object.freeze({ len: 0.865, half: 0.337, top: -0.447, foot: -2.012, shelf: Object.freeze([-0.95, -1.435, -1.92]) });

// ------------------------------------------------------------------------------------------------- painted geometry
const BONE = [0.34, 0.3, 0.215], HORN = [0.05, 0.052, 0.05], BLACK = [0.02, 0.022, 0.024], GLASS = [0.045, 0.06, 0.06];
const hot = (c, k) => [c[0] * k, c[1] * k, c[2] * k];
// triangles with a colour a vertex, faceted by the shader (no normals kept but a stand-in: the program works them out)
class Paint {
  constructor() { this.p = []; this.c = []; this.i = []; }
  v(x, y, z, c) { this.p.push(x, y, z); this.c.push(c[0], c[1], c[2]); return this.p.length / 3 - 1; }
  // a turned body: rings [[radius, height, colour or (j) => colour], ...] up the axis through (x, z), seg sides, turned a0 + twist a ring
  turn(rings, seg, x = 0, z = 0, a0 = 0, twist = 0, sx = 1, sz = 1) {
    let prev = null;
    rings.forEach((R, i) => {
      const row = [];
      for (let j = 0; j < seg; j++) { const a = a0 + twist * i + j / seg * TAU; row.push(this.v(x + Math.cos(a) * R[0] * sx, R[1], z + Math.sin(a) * R[0] * sz, typeof R[2] === 'function' ? R[2](j) : R[2])); }
      if (prev) for (let j = 0; j < seg; j++) { const k = (j + 1) % seg; this.i.push(prev[j], row[j], prev[k], prev[k], row[j], row[k]); }
      prev = row;
    });
    return this;
  }
  // a block with its upper face drawn in by t (0 a box), turned by yaw
  block(w, h, d, x, y, z, c, t = 0, yaw = 0, top = c) {
    const n = this.p.length / 3, cs = Math.cos(yaw), sn = Math.sin(yaw);
    for (const [u, k, cc] of [[0, 1, c], [h, 1 - t, top]]) for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const X = a * w / 2 * k, Z = b * d / 2 * k; this.v(x + X * cs + Z * sn, y + u, z - X * sn + Z * cs, cc);
    }
    for (const f of [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]) this.i.push(n + f[0], n + f[1], n + f[2], n + f[0], n + f[2], n + f[3]);
    return this;
  }
  // a thin rod along points, r (or r0 -> r1), three-sided
  rod(pts, r0, c, r1 = r0, rad = 3) {
    const g = sweep(pts, (t) => r0 + (r1 - r0) * t, { radial: rad, nseg: Math.max(1, pts.length - 1), q: 1, cap: false });
    const a = g.attributes.position.array, n = this.p.length / 3;
    for (let i = 0; i < a.length; i += 3) this.v(a[i], a[i + 1], a[i + 2], c);
    for (const k of g.index.array) this.i.push(n + k);
    g.dispose();
    return this;
  }
  // a cut stone: a six-sided bipyramid with a flat table
  gem(x, y, z, r, h, c, a = 0, n = 6) { return this.turn([[0.001, y, hot(c, 0.4)], [r, y + h * 0.55, c], [r * 0.6, y + h, hot(c, 1.5)], [0.001, y + h, hot(c, 1.2)]], n, x, z, a); }
  geo() {
    const g = new THREE.BufferGeometry(), n = new Float32Array(this.p.length);
    for (let i = 1; i < n.length; i += 3) n[i] = 1;
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(n, 3));
    g.setAttribute('instanceColor', new THREE.Float32BufferAttribute(this.c, 3));
    g.setIndex(this.i);
    g.computeBoundingSphere();
    return g;
  }
}
// finger-thin claws of bone climbing a vessel's side from its foot and closing over its shoulder
function claws(P, n, r, h, a0, c = BONE) {
  for (let i = 0; i < n; i++) {
    const a = a0 + i / n * TAU, x = Math.cos(a), z = Math.sin(a);
    P.rod([[x * r * 0.7, -0.012, z * r * 0.7], [x * r * 1.12, h * 0.16, z * r * 1.12], [x * r * 1.13, h * 0.62, z * r * 1.13], [x * r * 0.8, h * 0.9, z * r * 0.8]], 0.012, c, 0.004);
  }
}
// a flask: angular shoulders, a waisted neck, a stopper of horn; what is in it wound in two tones (it turns in its claws, so
// nothing settles: ways.js), the glass dark over the fluid
function flaskOf(o) {
  const P = new Paint(), { r, h, lo, hi, seg = 8, fill = 0.84, turns = 1 } = o, rings = [], N = 5, y1 = h * 0.66 * fill;
  const tone = (i) => (j) => { const u = ((j / seg + i / N * turns) % 1 + 1) % 1; return u < 0.34 ? hi : u < 0.5 ? hot(hi, 0.55) : lo; };
  rings.push([0.001, 0, HORN], [r * 0.74, 0, HORN], [r * 0.9, h * 0.05, HORN]);
  for (let i = 0; i <= N; i++) rings.push([r * (0.93 + 0.07 * Math.sin(Math.PI * i / N)), h * 0.055 + (y1 - h * 0.055) * i / N, tone(i)]);
  rings.push([r * 0.97, h * 0.67, GLASS], [r * 0.8, h * 0.76, hot(GLASS, 1.6)], [r * 0.36, h * 0.84, GLASS], [r * 0.32, h * 0.9, HORN], [r * 0.5, h * 0.915, HORN], [r * 0.42, h, HORN], [0.001, h, HORN]);
  P.turn(rings, seg, 0, 0, 0.2);
  claws(P, o.claws || 3, r, h * 0.8, 0.5);
  return P;
}
// a lidded case: ribs over its lid, a clasp, a band that says what is in it
function caseOf(w, h, d, c, band, ribs) {
  const P = new Paint();
  P.block(w, h * 0.66, d, 0, 0, 0, c, -0.06).block(w * 1.1, h * 0.34, d * 1.05, 0, h * 0.66, 0, hot(c, 1.25), 0.3);
  P.block(w * 1.13, h * 0.1, d * 1.08, 0, h * 0.58, 0, band);
  for (let i = 0; i < ribs; i++) { const z = (i / (ribs - 1) - 0.5) * d * 0.8; P.rod([[-w * 0.6, 0, z], [-w * 0.6, h * 0.66, z], [-w * 0.3, h * 1.04, z], [w * 0.3, h * 1.04, z], [w * 0.6, h * 0.66, z], [w * 0.6, 0, z]], 0.01, BONE); }
  for (const s of [-1, 1]) P.block(0.02, h * 0.3, 0.05, s * w * 0.58, h * 0.44, 0, BONE);
  return P;
}

// ------------------------------------------------------------------------------------------------- the vessels
const RED = [0.62, 0.02, 0.035], GOLD = [1.0, 1.2, 0.3];
const make = {
  haem: () => flaskOf({ r: 0.112, h: 0.33, lo: [0.2, 0.004, 0.012], hi: [1.25, 0.05, 0.06], turns: 1.2 }),
  ichor: () => flaskOf({ r: 0.094, h: 0.345, lo: [0.17, 0.3, 0.035], hi: [0.98, 1.2, 0.2], seg: 7, claws: 4, turns: 0.8 }),
  serum: () => {                                                      // a comb of five pale vials between two bars
    const P = new Paint(), v = [1.5, 1.12, 0.66];
    P.block(0.1, 0.022, 0.31, 0, 0, 0, HORN).block(0.085, 0.018, 0.3, 0, 0.15, 0, BONE);
    for (let i = 0; i < 5; i++) { const z = (i - 2) * 0.06; P.turn([[0.018, 0.015, hot(v, 0.5)], [0.025, 0.05, v], [0.025, 0.19 + 0.012 * (i % 2), hot(v, 0.75)], [0.015, 0.22, GLASS], [0.02, 0.235, HORN], [0.012, 0.262, HORN], [0.001, 0.262, HORN]], 5, 0, z, i); }
    for (const s of [-1, 1]) P.rod([[0, 0, s * 0.155], [0, 0.17, s * 0.165], [0, 0.29, s * 0.12]], 0.013, BONE, 0.004);
    return P;
  },
  clotsilk: () => {                                                   // a bobbin: ivory cheeks, thread wound rust over ivory
    const P = new Paint(), a = [0.4, 0.085, 0.025], b = [0.5, 0.39, 0.24], R = [[0.001, 0, BONE], [0.105, 0, b], [0.105, 0.024, b], [0.05, 0.03, BONE]];
    for (let i = 0; i <= 7; i++) R.push([0.062 + 0.034 * Math.sin(Math.PI * i / 7), 0.04 + 0.19 * i / 7, i % 3 === 1 ? b : hot(a, i % 2 ? 1 : 0.65)]);
    R.push([0.05, 0.24, BONE], [0.105, 0.246, b], [0.105, 0.27, b], [0.026, 0.274, HORN], [0.02, 0.33, HORN], [0.001, 0.33, HORN]);
    return P.turn(R, 9, 0, 0, 0, 0.12);
  },
  silk: () => {                                                       // a reel on its side: violet-black thread between spoked cheeks
    const P = new Paint(), v = [0.17, 0.06, 0.34], R = [];
    for (let i = 0; i <= 5; i++) R.push([0.128 - 0.02 * (i % 2), -0.075 + 0.03 * i, i % 2 ? hot(v, 0.45) : hot(v, 1.7)]);
    P.turn(R, 12);
    for (const s of [-1, 1]) {
      P.turn([[0.155, s * 0.08, BONE], [0.155, s * 0.1, BONE], [0.125, s * 0.1, BONE]], 12).turn([[0.045, s * 0.08, HORN], [0.03, s * 0.125, HORN], [0.001, s * 0.125, HORN]], 6);
      for (let k = 0; k < 5; k++) { const a = k / 5 * TAU; P.rod([[Math.cos(a) * 0.03, s * 0.1, Math.sin(a) * 0.03], [Math.cos(a) * 0.14, s * 0.092, Math.sin(a) * 0.14]], 0.011, BONE); }
    }
    for (let i = 0; i < P.p.length; i += 3) { const y = P.p[i + 1]; P.p[i + 1] = P.p[i] + 0.16; P.p[i] = y; }          // (its axle across the rack)
    for (const s of [-1, 1]) P.rod([[s * 0.13, 0, -0.1], [s * 0.115, 0.13, 0], [s * 0.13, 0, 0.1]], 0.013, HORN);
    return P;
  },
  plates: () => {                                                     // seven glossy plates, no two laid quite alike, tied by a tendon
    const P = new Paint(), r = seeded(41);
    for (let i = 0; i < 7; i++) P.block(0.3 - 0.012 * i, 0.026, 0.4 - 0.014 * i, (r() - 0.5) * 0.03, 0.008 + i * 0.036, (r() - 0.5) * 0.03, [0.05, 0.075, 0.066], 0.1, (r() - 0.5) * 0.22, [0.14, 0.19, 0.165]);
    for (const z of [-0.09, 0.1]) P.rod([[-0.165, 0, z], [-0.165, 0.24, z], [0, 0.285, z], [0.165, 0.24, z], [0.165, 0, z]], 0.011, [0.3, 0.2, 0.13]);
    return P;
  },
  lumen: () => {                                                      // a cell of blue-white light in six black ribs
    const P = new Paint(), l = [0.62, 1.25, 2.1];
    P.turn([[0.001, 0, BLACK], [0.082, 0, BLACK], [0.086, 0.045, HORN], [0.058, 0.055, hot(l, 0.6)], [0.064, 0.15, [1.3, 1.95, 2.5]], [0.058, 0.245, hot(l, 0.6)], [0.086, 0.255, HORN], [0.07, 0.3, BLACK], [0.028, 0.305, HORN], [0.026, 0.33, HORN], [0.001, 0.33, HORN]], 6);
    for (let i = 0; i < 6; i++) { const a = (i + 0.5) / 6 * TAU, x = Math.cos(a), z = Math.sin(a); P.rod([[x * 0.082, 0.03, z * 0.082], [x * 0.093, 0.15, z * 0.093], [x * 0.082, 0.27, z * 0.082]], 0.011, BLACK); }
    return P;
  },
  gems: () => {                                                       // a tray of cut stones in their cups
    const P = new Paint(), C = [[0.55, 0.02, 0.07], [0.03, 0.42, 0.2], [0.06, 0.15, 0.75], [0.7, 0.34, 0.03], [0.36, 0.08, 0.6], [0.4, 0.52, 0.58]], r = seeded(9);
    P.block(0.3, 0.05, 0.42, 0, 0, 0, HORN, -0.12);
    for (const s of [-1, 1]) P.block(0.024, 0.075, 0.44, s * 0.165, 0, 0, BONE);
    for (let i = 0; i < 9; i++) { const x = (i % 3 - 1) * 0.095, z = (Math.floor(i / 3) - 1) * 0.128, k = 0.95 + r() * 0.5; P.gem(x, 0.05, z, 0.036 * k, 0.078 * k, C[(i * 5 + (i >> 2)) % 6], r() * 3, 5); }
    P.rod([[-0.16, 0.06, -0.2], [0, 0.24, -0.21], [0.16, 0.06, -0.2]], 0.013, BONE).rod([[-0.16, 0.06, 0.2], [0, 0.24, 0.21], [0.16, 0.06, 0.2]], 0.013, BONE);
    return P;
  },
  geodes: () => {                                                     // split stones in a slatted crate, their hearts open
    const P = new Paint(), rock = [0.13, 0.115, 0.1], hrt = [0.95, 0.5, 1.7];
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) P.block(0.02, 0.035, 0.42, s * 0.16, 0.02 + i * 0.062, 0, BONE);
    for (const s of [-1, 1]) for (const x of [-0.16, 0, 0.16]) P.rod([[x, 0, s * 0.21], [x, 0.21, s * 0.21]], 0.014, BONE);
    P.block(0.32, 0.02, 0.42, 0, 0, 0, HORN);
    [[-0.05, -0.1, 0.105, 0.3], [0.05, 0.09, 0.115, 1.7], [-0.07, 0.13, 0.07, 2.6]].forEach(([x, z, R, a]) => {
      P.turn([[R * 0.5, 0.02, rock], [R, 0.02 + R * 0.6, hot(rock, 1.4)], [R * 0.93, 0.02 + R * 1.25, rock], [R * 0.8, 0.02 + R * 1.4, [0.5, 0.48, 0.5]], [R * 0.55, 0.02 + R * 1.15, hot(hrt, 0.6)], [0.001, 0.02 + R * 0.95, hrt]], 7, x, z, a);
      for (let k = 0; k < 3; k++) { const b = a + k * 2.1; P.gem(x + Math.cos(b) * R * 0.36, 0.02 + R * 1.0, z + Math.sin(b) * R * 0.36, R * 0.15, R * 0.55, hrt, k); }
    });
    return P;
  },
  salt: () => {                                                       // a pressed cone of salt, grooved by its mould, on a dish of horn
    const P = new Paint(), w = [0.72, 0.76, 0.8], R = [];
    P.turn([[0.001, 0, HORN], [0.125, 0.008, HORN], [0.13, 0.03, BONE], [0.108, 0.026, HORN]], 9);
    for (let i = 0; i <= 5; i++) { R.push([0.106 * (1 - i / 6.3), 0.026 + i * 0.05, hot(w, i % 2 ? 0.62 : 0.95)]); if (i < 5) R.push([0.106 * (1 - i / 6.3) - 0.01, 0.06 + i * 0.05, hot(w, 0.5)]); }
    R.push([0.001, 0.3, w]);
    return P.turn(R, 9);
  },
  resin: () => {                                                      // a cast block of amber with something of the forest in it
    const P = new Paint(), a = [0.8, 0.27, 0.025], lit = [1.7, 0.78, 0.12], q = 0.785;
    P.turn([[0.001, 0.01, hot(a, 0.4)], [0.115, 0.01, hot(a, 0.4)], [0.135, 0.05, hot(a, 0.6)], [0.13, 0.13, (j) => (j % 2 ? lit : a)], [0.138, 0.2, a], [0.1, 0.25, (j) => (j % 2 ? a : lit)], [0.001, 0.235, hot(a, 1.2)]], 8, 0, 0, q / 2, 0.05, 0.85, 1);
    P.gem(0.06, 0.1, 0.09, 0.035, 0.06, [0.1, 0.02, 0.005], 1);
    for (const z of [-0.07, 0.07]) P.rod([[-0.112, 0, z], [-0.116, 0.2, z], [0, 0.262, z], [0.116, 0.2, z], [0.112, 0, z]], 0.01, HORN);
    return P;
  },
  gel: () => {                                                        // a milky canister, three hoops, a valve
    const P = new Paint(), m = [0.62, 0.82, 0.7], R = [[0.001, 0, HORN], [0.1, 0, HORN], [0.106, 0.03, HORN]];
    for (let i = 0; i < 3; i++) R.push([0.096, 0.035 + i * 0.075, hot(m, 0.8)], [0.1, 0.07 + i * 0.075, hot(m, 1.15)], [0.096, 0.092 + i * 0.075, hot(m, 0.8)], [0.108, 0.095 + i * 0.075, BONE], [0.108, 0.108 + i * 0.075, BONE]);
    R.push([0.1, 0.27, HORN], [0.05, 0.295, HORN], [0.02, 0.3, HORN], [0.02, 0.325, HORN], [0.001, 0.325, HORN]);
    return P.turn(R, 10).block(0.09, 0.016, 0.02, 0, 0.318, 0, BONE);
  },
  bloom: () => {                                                      // a black flask with one red thread climbing through it
    const P = flaskOf({ r: 0.098, h: 0.34, lo: [0.035, 0.05, 0.045], hi: [0.06, 0.1, 0.075], seg: 7, claws: 3 }), T = [];
    for (let i = 0; i <= 14; i++) { const u = i / 14, a = u * 8.5; T.push([Math.cos(a) * 0.104 * (1 - 0.08 * u), 0.03 + u * 0.19, Math.sin(a) * 0.104 * (1 - 0.08 * u)]); }
    return P.rod(T, 0.008, [2.3, 0.1, 0.14], 0.005);
  },
  designs: () => {                                                    // slates stood in a row, lines of light cut into their faces
    const P = new Paint(), l = [0.5, 1.7, 1.5];
    P.block(0.29, 0.03, 0.4, 0, 0, 0, HORN);
    for (let i = 0; i < 6; i++) {
      const z = (i - 2.5) * 0.066, h = 0.235 + 0.02 * ((i * 7) % 3);
      P.block(0.25, h, 0.02, 0, 0.025, z, [0.075, 0.085, 0.1], 0.03, 0, [0.2, 0.22, 0.25]);
      for (let k = 0; k < 4; k++) P.block(0.15 - 0.03 * ((i + k) % 3), 0.008, 0.026, -0.02 + 0.02 * ((i * 3 + k) % 3), 0.065 + k * 0.042, z, l);
    }
    for (const s of [-1, 1]) P.rod([[s * 0.15, 0, -0.2], [s * 0.15, 0.15, 0], [s * 0.15, 0, 0.2]], 0.014, BONE);
    return P;
  },
  tools: () => {                                                      // an open-topped case of the hive's tools, hafts up
    const P = caseOf(0.24, 0.19, 0.42, [0.085, 0.09, 0.095], [0.5, 0.25, 0.05], 3);
    for (let i = 0; i < 4; i++) { const z = -0.14 + i * 0.09; P.rod([[-0.05, 0.19, z], [0.05, 0.3, z + 0.02]], 0.012, i % 2 ? BONE : HORN).block(0.05, 0.022, 0.028, 0.055, 0.29, z + 0.02, [0.36, 0.38, 0.4]); }
    return P;
  },
  medicine: () => {
    const P = caseOf(0.23, 0.24, 0.36, [0.42, 0.44, 0.4], [0.25, 1.5, 0.75], 4);
    return P;
  },
  food: () => {                                                       // a lidded crock of warm clay, a loop of horn over it
    const P = new Paint(), c = [0.42, 0.2, 0.075];
    P.turn([[0.001, 0, HORN], [0.1, 0, hot(c, 0.6)], [0.145, 0.07, c], [0.145, 0.14, hot(c, 1.25)], [0.115, 0.185, c], [0.125, 0.19, BONE], [0.125, 0.205, BONE], [0.06, 0.24, hot(c, 1.3)], [0.022, 0.245, HORN], [0.026, 0.27, HORN], [0.001, 0.275, HORN]], 9);
    P.rod([[-0.14, 0.13, 0], [-0.1, 0.29, 0], [0.1, 0.29, 0], [0.14, 0.13, 0]], 0.012, HORN);
    return P;
  },
  water: () => {                                                      // a hooped cask
    const P = new Paint(), w = [0.1, 0.36, 0.55];
    P.turn([[0.001, 0, HORN], [0.095, 0, HORN], [0.118, 0.05, BONE], [0.12, 0.066, BONE], [0.116, 0.07, w], [0.13, 0.15, hot(w, 1.7)], [0.116, 0.23, w], [0.12, 0.234, BONE], [0.118, 0.25, BONE], [0.092, 0.3, HORN], [0.001, 0.3, HORN]], 10);
    return P.block(0.03, 0.04, 0.05, 0.12, 0.09, 0, HORN);
  },
  crowns: () => {                                                     // a crown on its peg: a band of bone, its prongs curving in, their tips awake
    const P = new Paint(), g = [0.6, 2.0, 1.1];
    P.turn([[0.001, 0, HORN], [0.09, 0, HORN], [0.05, 0.03, HORN], [0.025, 0.06, HORN], [0.025, 0.14, HORN], [0.085, 0.16, HORN], [0.001, 0.17, HORN]], 8);
    P.turn([[0.118, 0.165, BONE], [0.132, 0.18, BONE], [0.128, 0.205, BONE], [0.112, 0.195, BONE], [0.118, 0.165, BONE]], 14);
    for (let i = 0; i < 9; i++) { const a = i / 9 * TAU, x = Math.cos(a), z = Math.sin(a), h = i % 3 ? 0.265 : 0.325; P.rod([[x * 0.122, 0.195, z * 0.122], [x * 0.14, 0.24, z * 0.14], [x * 0.095, h, z * 0.095]], 0.012, BONE, 0.004).gem(x * 0.095, h - 0.012, z * 0.095, 0.011, 0.024, g); }
    return P;
  },
  hoard: () => {                                                      // what belonged to people, whole and clean, tagged, under an open net
    const P = new Paint(), net = [0.26, 0.22, 0.16];
    P.block(0.32, 0.02, 0.44, 0, 0, 0, HORN);
    [[0.15, 0.03, 0.12, [0.3, 0.07, 0.05]], [0.14, 0.035, 0.115, [0.08, 0.17, 0.3]], [0.12, 0.026, 0.1, [0.33, 0.27, 0.12]]].reduce((y, b, i) => { P.block(b[0], b[1], b[2], -0.06, y, -0.13, b[3], 0, i * 0.2 - 0.15); P.block(b[0] * 0.94, b[1] * 0.6, b[2] * 1.02, -0.055, y + b[1] * 0.2, -0.13, [0.62, 0.57, 0.45], 0, i * 0.2 - 0.15); return y + b[1]; }, 0.02);
    P.block(0.2, 0.13, 0.13, 0.03, 0.02, 0.14, [0.3, 0.16, 0.07], 0.12, 0.2).block(0.205, 0.055, 0.137, 0.03, 0.1, 0.14, [0.4, 0.22, 0.1], 0.18, 0.2).block(0.03, 0.03, 0.01, 0.045, 0.085, 0.208, [0.75, 0.6, 0.25], 0, 0.2);
    P.rod([[-0.06, 0.13, 0.12], [-0.02, 0.24, 0.15], [0.08, 0.22, 0.17], [0.12, 0.12, 0.16]], 0.01, [0.24, 0.12, 0.05]);
    // a fiddle leaned on the books: two bouts, a waist, a neck and its scroll
    const f = [0.55, 0.22, 0.06];
    for (const [x, y, r] of [[0.07, 0.075, 0.058], [0.05, 0.15, 0.046]]) P.turn([[0.001, -0.016, f], [r, -0.016, f], [r, 0.016, hot(f, 0.6)], [0.001, 0.016, hot(f, 1.3)]].map((q) => [q[0], q[1], q[2]]), 8, x, 0);
    const n0 = P.p.length - 2 * 4 * 8 * 3;
    for (let i = n0; i < P.p.length; i += 3) { const b = (i - n0) / 3 < 32 ? 0.075 : 0.15, y = P.p[i + 1], z = P.p[i + 2]; P.p[i + 1] = 0.015 + b + z; P.p[i + 2] = -0.02 + y + (b + z) * -0.12; }
    P.rod([[0.045, 0.19, -0.045], [0.025, 0.3, -0.06]], 0.011, HORN);
    for (const z of [-0.2, -0.07, 0.07, 0.2]) P.rod([[-0.165, 0.01, z], [-0.15, 0.2, z * 0.96], [0, 0.325, z * 0.9], [0.15, 0.2, z * 0.96], [0.165, 0.01, z]], 0.005, net);
    for (const x of [-0.11, 0, 0.11]) P.rod([[x, 0.01, -0.225], [x * 0.96, 0.26, -0.17], [x * 0.9, 0.315, 0], [x * 0.96, 0.26, 0.17], [x, 0.01, 0.225]], 0.005, net);
    return P.rod([[0.166, 0.11, 0.05], [0.172, 0.05, 0.05]], 0.003, net).block(0.006, 0.055, 0.04, 0.172, 0, 0.05, [0.7, 0.66, 0.5]);
  },
  empty: () => {                                                      // the same glass with nothing in it, going back
    const P = new Paint(), g = GLASS;
    P.turn([[0.001, 0, HORN], [0.078, 0, HORN], [0.094, 0.018, g], [0.104, 0.11, hot(g, 1.3)], [0.1, 0.22, g], [0.082, 0.25, hot(g, 1.6)], [0.036, 0.275, g], [0.034, 0.3, HORN], [0.05, 0.305, HORN], [0.045, 0.32, HORN], [0.022, 0.318, BLACK], [0.001, 0.25, BLACK]], 7);
    claws(P, 3, 0.102, 0.26, 0.5, hot(BONE, 0.7));
    return P;
  },
};

// Every load: n the vessels a full rack holds - the server's own table (sentient/hollow/ways.py VESSELS: what `take` and `load_of`
// count by; anything it does not name holds 8), so what is seen is what is there - s how much larger than its shape it is made (a
// rack of six holds larger ones), mid what it is at middle distance (0 a flask, 1 a block, 2 a reel) with its size and mean
// colour, glow the light a full rack gives off [colour, strength], turn how fast its vessels turn in their claws (rad/s), back what
// stands in an unfilled place (dark glass, or nothing), long whether it is longer than wide (it lies across its shelf, or two by two)
const V = (n, s, mid, size, col, glow, k, turn = 0, back = 0) => Object.freeze({ n, s, mid, size: size.map((v) => v * s), col, glow, k, turn, back, long: size[2] > size[0] * 1.3 });
export const VESSELS = Object.freeze({
  haem: V(8, 1.15, 0, [0.112, 0.33, 0.112], [0.52, 0.02, 0.035], [1, 0.07, 0.08], 0.42, 0.35, 1),
  ichor: V(8, 1.15, 0, [0.094, 0.345, 0.094], [0.55, 0.7, 0.11], [0.85, 1, 0.25], 0.6, -0.28, 1),
  serum: V(12, 1.12, 1, [0.1, 0.26, 0.31], [0.85, 0.62, 0.36], [1, 0.76, 0.42], 0.42, 0, 0),
  clotsilk: V(10, 1.15, 2, [0.1, 0.3, 0.1], [0.5, 0.24, 0.13], [0.9, 0.42, 0.2], 0.16),
  silk: V(6, 1.25, 2, [0.14, 0.32, 0.15], [0.17, 0.07, 0.32], [0.5, 0.2, 1], 0.24),
  plates: V(8, 0.93, 1, [0.29, 0.27, 0.39], [0.08, 0.11, 0.095], [0.4, 0.75, 0.6], 0.1),
  lumen: V(6, 1.25, 0, [0.078, 0.33, 0.078], [0.85, 1.45, 2.1], [0.45, 0.78, 1], 1.0),
  gems: V(12, 0.92, 1, [0.32, 0.13, 0.43], [0.42, 0.42, 0.55], [0.8, 0.6, 1], 0.3),
  geodes: V(6, 1.25, 1, [0.32, 0.21, 0.43], [0.27, 0.19, 0.36], [0.75, 0.4, 1], 0.32),
  salt: V(6, 1.25, 2, [0.1, 0.3, 0.1], [0.55, 0.58, 0.61], [0.8, 0.9, 1], 0.18),
  resin: V(8, 1.05, 1, [0.2, 0.25, 0.24], [0.75, 0.3, 0.04], [1, 0.5, 0.1], 0.5),
  gel: V(6, 1.25, 0, [0.104, 0.325, 0.104], [0.45, 0.6, 0.5], [0.6, 1, 0.8], 0.36, 0, 1),
  bloom: V(8, 1.15, 0, [0.098, 0.34, 0.098], [0.2, 0.05, 0.05], [1, 0.12, 0.16], 0.26, 0.22, 1),
  designs: V(10, 1, 1, [0.27, 0.26, 0.4], [0.13, 0.3, 0.29], [0.35, 1, 0.9], 0.34),
  tools: V(6, 1.25, 1, [0.25, 0.22, 0.42], [0.15, 0.13, 0.11], [0.9, 0.55, 0.25], 0.1),
  medicine: V(8, 1.1, 1, [0.24, 0.25, 0.37], [0.36, 0.5, 0.4], [0.4, 1, 0.65], 0.24),
  food: V(6, 1.25, 0, [0.14, 0.27, 0.14], [0.38, 0.19, 0.08], [1, 0.55, 0.25], 0.12),
  water: V(8, 1.15, 0, [0.12, 0.3, 0.12], [0.11, 0.33, 0.48], [0.3, 0.75, 1], 0.24),
  crowns: V(6, 1.25, 2, [0.13, 0.3, 0.13], [0.28, 0.5, 0.34], [0.35, 1, 0.55], 0.26),
  hoard: V(6, 1.25, 1, [0.31, 0.24, 0.43], [0.26, 0.19, 0.12], [1, 0.75, 0.45], 0.1),
  empty: V(8, 1.15, 0, [0.1, 0.32, 0.1], [0.045, 0.055, 0.055], [0.3, 0.42, 0.4], 0.0),
});
export const LOADS = Object.freeze(Object.keys(VESSELS));
export const EMPTY = LOADS.indexOf('empty');
export const loadIndex = (res) => (typeof res === 'string' && Object.prototype.hasOwnProperty.call(VESSELS, res) && res !== 'empty' ? LOADS.indexOf(res) : -1);
export const vesselGeo = (i) => { const s = VESSELS[LOADS[i]].s; return make[LOADS[i]]().geo().scale(s, s, s); };

// where the vessels of load l stand: Float32Array [x, y, z, yaw] a place, the middle shelf filled first, then the lowest. Four on a
// shelf stand two by two, three in a bent row; two stand one behind the other - what is longer than wide lies across the shelf
const SHELVES = Object.freeze({ 6: [2, 2, 2], 8: [3, 3, 2], 10: [4, 3, 3], 12: [4, 4, 4] }), SHELVES_LONG = Object.freeze({ 6: [2, 2, 2], 8: [4, 2, 2], 10: [4, 4, 2], 12: [4, 4, 4] });
export function places(l) {
  const { n, long } = VESSELS[LOADS[l]], r = seeded(n * 31 + (long ? 7 : 0)), out = new Float32Array(n * 4), q = (k) => (r() - 0.5) * k;
  let j = 0;
  (long ? SHELVES_LONG : SHELVES)[n].forEach((c, i) => {
    for (let v = 0; v < c; v++) {
      const side = (v + i) & 1 ? 1 : -1, x = c === 4 ? (v & 1 ? 0.166 : -0.166) : long ? 0 : c === 3 ? side * 0.115 : side * 0.09, z = c === 4 ? (v < 2 ? -0.232 : 0.232) : c === 3 ? (v - 1) * 0.31 : (v - 0.5) * 0.47;
      out[j++] = x + (long ? 0 : q(0.02)); out[j++] = RACK.shelf[[1, 2, 0][i]] + 0.016; out[j++] = z;
      out[j++] = long ? (c === 2 ? Math.PI / 2 : 0) + q(0.05) : q(0.5);
    }
  });
  return out;
}
// the middle distance: a flask, a block, a reel - 1 high, 1 to a side (half for the turned ones), white (a colour an instance)
export function midVessels() {
  const W = [1, 1, 1], D = [0.12, 0.12, 0.12];
  const strip = (P) => { const g = P.geo(); g.deleteAttribute('instanceColor'); return g; };
  return [strip(new Paint().turn([[0.8, 0, D], [1, 0.12, W], [1, 0.66, W], [0.36, 0.84, D], [0.4, 1, D], [0.001, 1, D]], 5)), strip(new Paint().block(1, 1, 1, 0, 0, 0, W, 0.1)),
    strip(new Paint().turn([[1, 0, W], [0.62, 0.1, W], [0.8, 0.5, W], [0.62, 0.9, W], [1, 1, W], [0.001, 1, W]], 6))];
}

// ------------------------------------------------------------------------------------------------- the racks
// the near rack in its two matters. chitin: the trolley (a carapace of three overlapping plates, four hooked legs over the
// beams), which keeps to the rail; bone and gristle: what swings under it - two pairs of sinews, a spine, seven ribs a side
// closing round the load to a keel below, a strut at each end, three shelves
export function rackGeo(low = false) {
  const L = RACK.len / 2, W = RACK.half, q = low ? 0.4 : 0.7, ch = [], bo = [];           // (ch: the trolley, bo: the rack)
  // (a low, keeled back in four lapping plates, narrowing to a wedge at each end; a brow over the lamp)
  const shell = (z0, z1, w, h) => ch.push(tubeGrid([[0, -0.15, z0], [0, -0.15, (z0 + z1) / 2], [0, -0.15, z1]], (t, a) => {
    const c = Math.cos(a), sn = Math.sin(a), g = w * (0.72 + 0.28 * Math.sin(Math.PI * Math.min(1, t * 0.75 + 0.25))) * (1 + 0.1 * Math.exp(-(((t - 0.93) / 0.07) ** 2)));
    return g / Math.pow(Math.pow(Math.abs(sn > 0 ? sn * w / h : sn * w / (h * 0.55)), 1.6) + Math.pow(Math.abs(c), 1.6), 1 / 1.6);
  }, { nseg: 6, radial: 10, q: 1, cap: true, up: [0, 1, 0] }));
  shell(-0.4, -0.12, 0.085, 0.05); shell(-0.2, 0.04, 0.125, 0.085); shell(0.2, -0.04, 0.125, 0.085); shell(0.4, 0.12, 0.085, 0.05);
  for (const sd of [-1, 1]) ch.push(ribBand([[-0.085, -0.135, sd * 0.36], [0, -0.112, sd * 0.43], [0.085, -0.135, sd * 0.36]], 0.022, { q: 0.6, k: 0.5, tip: 0.7, twist: 0, maxSegs: 8, radial: 5, up: [0, 1, 0] }));
  for (const sx of [-1, 1]) for (const z of [-0.23, 0.23]) ch.push(sweep([[sx * 0.09, -0.2, z * 0.8], [sx * 0.255, -0.13, z], [sx * 0.225, 0.075, z * 1.1], [sx * 0.12, 0.085, z * 1.12], [sx * 0.1, 0.045, z * 1.12]], (t) => 0.026 * (1 - 0.72 * t), { radial: 5, nseg: 7, q: 1, cap: true }));
  for (const s of [-1, 1]) {
    bo.push(sweep([[0, -0.24, s * 0.16], [s * 0.02, -0.42, s * 0.25], [0, RACK.top, s * 0.36]], (t) => 0.02 + 0.016 * Math.abs(t - 0.5) * 2, { radial: 5, nseg: 5, q: 1 }));
    bo.push(sweep([[0.02, -0.25, s * 0.13], [-s * 0.02, -0.44, s * 0.3], [-0.02, RACK.top, s * 0.4]], 0.011, { radial: 4, nseg: 4, q: 1 }));
  }
  for (const y of RACK.shelf) {
    for (let i = -2; i <= 2; i++) bo.push(box(0.036, 0.014, L * (1.9 - 0.05 * i * i), [i * W * 0.29, y, 0]));                 // (slats: the load's light falls through)
    for (const z of [-0.66, 0, 0.66]) bo.push(box(W * 1.42, 0.014, 0.03, [0, y - 0.012, z * L]));
    for (const sx of [-1, 1]) bo.push(sweep([[sx * W * 0.7, y + 0.012, -L * 0.98], [sx * W * 0.76, y + 0.02, 0], [sx * W * 0.7, y + 0.012, L * 0.98]], 0.016, { radial: 4, nseg: 4, q: 1 }));
  }
  bo.push(tubeGrid([[0, RACK.top - 0.05, -L - 0.02], [0, RACK.top, -L * 0.4], [0, RACK.top, L * 0.4], [0, RACK.top - 0.05, L + 0.02]], (t, a) => 0.034 * (1 + 0.45 * Math.pow(Math.abs(Math.sin(t * Math.PI * 7)), 6)) * (1 + 0.3 * Math.max(0, Math.sin(a))), { nseg: 28, radial: 6, q: 1, cap: true, up: [0, 1, 0] }));
  bo.push(tubeGrid([[0, RACK.foot + 0.06, -L], [0, RACK.foot, 0], [0, RACK.foot + 0.06, L]], (t) => 0.03 * (0.55 + 0.45 * Math.sin(Math.PI * t)), { nseg: 6, radial: 5, q: 1, cap: true, up: [0, 1, 0] }));
  for (let i = 0; i < 7; i++) {
    const u = i / 6 * 2 - 1, z = u * L, k = 1 - 0.16 * u * u, lean = u * 0.05;
    for (const sx of [-1, 1]) bo.push(ribBand([[sx * 0.02, RACK.top - 0.01 - 0.05 * u * u, z * 0.96], [sx * W * 0.78 * k, RACK.top - 0.13, z], [sx * W * 1.12 * k, -1.18, z + lean], [sx * W * 1.02 * k, -1.7, z + lean], [sx * 0.03, RACK.foot + 0.03 + 0.05 * u * u, z * 0.94]], 0.024, { q, k: 0.42, head: 1.5, tip: 0.6, twist: 0, segs: 20, maxSegs: 19, radial: 6, up: [0, 0, 1] }));
  }
  for (const s of [-1, 1]) {
    bo.push(sweep([[0, RACK.top - 0.05, s * L], [0, -0.95, s * (L + 0.015)], [0, -1.5, s * (L + 0.017)], [0, RACK.foot + 0.06, s * L]], (t) => 0.02 + 0.01 * Math.cos(t * 9), { radial: 5, nseg: 6, q: 1 }));
    bo.push(boneKnot([0, RACK.top, s * 0.38], 0.048, { q: 0.4, seed: 5 + s, lobes: 4 }));
  }
  return { trolley: mergeX(ch), rack: mergeX(bo) };
}
// the same rack at middle distance, in one matter: trolley, sinews, shelves, four ribs a side
export function rackMid() {
  const L = RACK.len / 2 + 0.045, W = RACK.half, g = [box(0.24, 0.14, 0.56, [0, -0.17, 0]), box(0.05, 0.05, L * 2, [0, RACK.top, 0]), box(0.045, 0.045, L * 2, [0, RACK.foot, 0])];
  for (const s of [-1, 1]) g.push(sweep([[0, -0.2, s * 0.16], [0, RACK.top, s * 0.38]], 0.022, { radial: 3, nseg: 1, q: 1 }));
  for (const y of RACK.shelf) g.push(box(W * 1.5, 0.02, L * 1.9, [0, y, 0]));
  for (let i = 0; i < 4; i++) { const z = (i / 3 * 2 - 1) * L; for (const sx of [-1, 1]) g.push(sweep([[0, RACK.top, z], [sx * W * 0.75, RACK.top - 0.12, z], [sx * W * 1.1, -1.18, z], [sx * W * 1.02, -1.7, z], [0, RACK.foot, z]], 0.021, { radial: 3, nseg: 6, q: 1 })); }
  return mergeX(g);
}

// ------------------------------------------------------------------------------------------------- the rail
export const SEG = 0.5;                   // a segment of rail, metres (laid along z about the origin, stretched to fit)
// one segment of the rail, bone: twin beams carried in ribs that spring from a vertebra on its back - a rib cage opened flat
export function railGeo() {
  const g = [], h = SEG / 2;
  for (const sx of [-1, 1]) {
    g.push(tubeGrid([[sx * 0.13, 0, -h], [sx * 0.132, -0.004, 0], [sx * 0.13, 0, h]], (t, a) => 0.036 * (1 + 0.42 * Math.exp(-(((t - 0.5) / 0.11) ** 2)) + 0.13 * Math.exp(-((Math.min(t, 1 - t) / 0.06) ** 2)) + 0.2 * Math.max(0, Math.cos(a))), { ts: [0, 0.12, 0.38, 0.5, 0.62, 0.88, 1], radial: 6, q: 1, up: [0, 1, 0] }));
    g.push(ribBand([[sx * 0.03, 0.24, 0], [sx * 0.13, 0.27, 0.01], [sx * 0.23, 0.17, 0.02], [sx * 0.225, 0.02, 0.01], [sx * 0.15, -0.035, 0]], 0.034, { q: 0.8, k: 0.45, tip: 0.5, twist: 0, maxSegs: 18, radial: 6, up: [0, 0, 1] }));
    g.push(ribBand([[sx * 0.02, 0.22, h * 0.98], [sx * 0.12, 0.225, h * 0.96], [sx * 0.185, 0.13, h * 0.95], [sx * 0.15, 0.02, h * 0.95]], 0.019, { q: 0.7, k: 0.5, tip: 0.4, twist: 0, maxSegs: 13, radial: 5, up: [0, 0, 1] }));
  }
  g.push(vertebra({ r: 0.062, h: 0.17, proc: 0.075, trans: 0.09, q: 0.6 }).rotateX(Math.PI / 2).rotateZ(Math.PI).translate(0, 0.205, 0));
  g.push(sweep([[0, 0.2, -h], [0, 0.205, 0], [0, 0.2, h]], (t) => 0.026 + 0.018 * Math.abs(t - 0.5), { radial: 5, nseg: 4, q: 1 }));
  return mergeX(g);
}
export function railMid() {
  const g = [], h = SEG / 2;
  for (const sx of [-1, 1]) g.push(sweep([[sx * 0.13, 0, -h], [sx * 0.13, 0, h]], 0.04, { radial: 4, nseg: 1, q: 1 }), sweep([[0, 0.24, 0], [sx * 0.23, 0.16, 0], [sx * 0.15, 0, 0]], 0.028, { radial: 3, nseg: 2, q: 1 }));
  g.push(box(0.09, 0.09, SEG, [0, 0.2, 0]));
  return mergeX(g);
}
// A hatch's frame about the rail's line where it meets the wall (+z out of the wall), inside the room kept free for it (1.0 m to
// each side, 2.6 under the rail, 0.85 over it): a mouth 1.44 wide and 2.66 high, square in its shoulders, its rim a rope of black horn, ribs rooted in the wall all round it that arch out and close over the rim, a row of
// vertebrae for a lintel. What the curtain hangs from
export const MOUTH = Object.freeze({ w: 0.72, top: 0.4, foot: -2.26 });
export function hatchGeo() {
  const g = [], { w, top, foot } = MOUTH, c = 0.26, rim = [], r = seeded(23);
  for (const [x, y, a0] of [[w - c, top - c, 0], [-w + c, top - c, 0.25], [-w + c, foot + c, 0.5], [w - c, foot + c, 0.75]]) for (let i = 0; i <= 3; i++) { const a = (a0 + i / 12) * TAU; rim.push([x + Math.cos(a) * c, y + Math.sin(a) * c, 0.07]); }
  g.push(tubeGrid(rim, (t, a, s) => 0.06 * (1 + 0.16 * Math.sin(a * 2 + s * 14)), { closed: true, nseg: 64, radial: 6, q: 1, up: [0, 0, 1] }));
  const rib = (x, y, nx, ny, k) => {
    const j = 0.8 + 0.4 * r(), l = 0.18 * k * j;
    g.push(ribBand([[x + nx * l, y + ny * l, -0.02], [x + nx * l * 0.72, y + ny * l * 0.72, 0.1 * j], [x + nx * 0.06, y + ny * 0.06, 0.2 * j], [x - nx * 0.05, y - ny * 0.05, 0.16], [x - nx * 0.1, y - ny * 0.1, 0.06]], 0.05, { q: 0.6, k: 0.55, head: 1.5, tip: 0.35, twist: 0, maxSegs: 12, radial: 6, up: [ny, -nx, 0] }));
  };
  for (let i = 0; i < 11; i++) for (const sd of [-1, 1]) rib(sd * w, top - c - 0.02 - i * (top - foot - 2 * c) / 10.4, sd, 0, 1);
  for (let i = 0; i < 6; i++) { const x = (i / 5 - 0.5) * 2 * (w - c); rib(x, top, x * 0.5, 0.87, 1.15); rib(x, foot, x * 0.5, -0.87, 0.8); }
  for (const sx of [-1, 1]) { rib(sx * (w - c * 0.35), top - c * 0.35, sx * 0.72, 0.7, 1.1); rib(sx * (w - c * 0.35), foot + c * 0.35, sx * 0.72, -0.7, 0.9); }
  for (let i = 0; i < 5; i++) g.push(vertebra({ r: 0.07, h: 0.2, proc: 0.09, trans: 0.1, q: 0.5 }).rotateZ(Math.PI / 2).translate((i - 2) * 0.22, top + 0.27 - 0.02 * (i - 2) * (i - 2), 0.12));
  return mergeX(g);
}
// A blade of horn from (0, 0, 0) down to (0, -1, 0), one across and one deep, a ridge down each face: a link of the tendon chain,
// a sinew to the vault, a leaf of baleen, a tooth of a hatch - whatever its matrix stretches it to
export function bladeGeo() {
  const R = [[0, 0.8], [0.04, 1], [0.5, 0.96], [0.94, 1], [1, 0.55]], S = [[0.5, 0], [0.24, 0.32], [0, 0.5], [-0.24, 0.32], [-0.5, 0], [-0.24, -0.32], [0, -0.5], [0.24, -0.32]];
  const g = new THREE.BufferGeometry(), p = [], n = [], u = [], ix = [];
  R.forEach(([t, k], i) => S.forEach(([x, z], j) => {
    p.push(x * k, -t, z * k); const l = Math.hypot(x, z) || 1; n.push(x / l, 0, z / l); u.push(j / 8 * 0.5, t);
    if (i) { const a = (i - 1) * 8 + j, b = (i - 1) * 8 + (j + 1) % 8; ix.push(a, b, a + 8, b, b + 8, a + 8); }
  }));
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2));
  g.setIndex(ix); g.computeBoundingSphere();
  return g;
}
// the hoist's wheel, radius 1 to the chain's line, in the xy plane: a rim of bone with hooked teeth, seven bowed spokes, a hub
export function wheelGeo() {
  const g = [], ring = [], T = 20;
  for (let i = 0; i < 28; i++) { const a = i / 28 * TAU; ring.push([Math.cos(a) * 0.86, Math.sin(a) * 0.86, 0]); }
  g.push(sweep(ring, (t) => 0.06 + 0.012 * Math.cos(t * TAU * T), { closed: true, radial: 6, nseg: 40, q: 1, up: [0, 0, 1] }));
  for (let i = 0; i < T; i++) { const a = i / T * TAU, b = a + 0.09; g.push(sweep([[Math.cos(a) * 0.88, Math.sin(a) * 0.88, 0], [Math.cos(a) * 1.02, Math.sin(a) * 1.02, 0], [Math.cos(b) * 1.1, Math.sin(b) * 1.1, 0]], (t) => 0.055 * (1 - 0.72 * t), { radial: 5, nseg: 2, q: 1, cap: true })); }
  for (let i = 0; i < 7; i++) { const a = i / 7 * TAU, b = a + 0.3; g.push(ribBand([[Math.cos(a) * 0.1, Math.sin(a) * 0.1, 0], [Math.cos(b) * 0.48, Math.sin(b) * 0.48, 0.03], [Math.cos(a + 0.12) * 0.86, Math.sin(a + 0.12) * 0.86, 0]], 0.06, { q: 0.6, k: 0.5, tip: 0.8, twist: 0, up: [0, 0, 1], maxSegs: 9 })); }
  g.push(boneKnot([0, 0, 0], 0.17, { q: 0.7, seed: 3, sz: 1.2 }));
  return mergeX(g);
}
// A ring's return wheel, lying flat (about y, radius 1 to the chain's line; made for r 0.55 m): no rail runs round it - the trolleys'
// own hooks close over its rim, so the rim is as deep as the beams are and nothing else comes near the line at their height. A
// crown of teeth stands on it for the chain; eleven ribs spring steeply over the hooks' heads to a hub, tied by a ring of
// sinew; from the hub a spindle goes up into the claw that holds it (ways.js: blades of horn from the vault)
export function returnGeo() {
  const g = [], ring = (R, y) => { const p = []; for (let i = 0; i < 32; i++) { const a = i / 32 * TAU; p.push([Math.cos(a) * R, y, Math.sin(a) * R]); } return p; }, T = 22, N = 11, at = (a, R, y) => [Math.cos(a) * R, y, Math.sin(a) * R];
  g.push(tubeGrid(ring(1, -0.005), (t, a) => { const c = Math.abs(Math.cos(a)), sn = Math.abs(Math.sin(a)); return (1 + 0.1 * Math.cos(t * TAU * T)) / Math.sqrt((c / 0.075) ** 2 + (sn / 0.14) ** 2); }, { closed: true, nseg: 88, radial: 8, q: 1, up: [0, 1, 0] }));
  for (let i = 0; i < T; i++) { const a = i / T * TAU; g.push(sweep([at(a, 1, 0.03), at(a, 1.02, 0.13), at(a, 0.97, 0.23)], (t) => 0.05 * (1 - 0.8 * t), { radial: 5, nseg: 3, q: 1, cap: true })); }
  for (let i = 0; i < N; i++) { const a = (i + 0.5) / N * TAU, b = a + 0.16; g.push(ribBand([at(a, 0.93, 0.03), at(a, 0.87, 0.24), at(a + 0.05, 0.74, 0.4), at(b, 0.42, 0.55), at(b, 0.1, 0.56)], 0.062, { q: 0.7, k: 0.5, head: 1.3, tip: 0.8, twist: 0, up: [0, 1, 0], maxSegs: 14, radial: 6 })); }
  g.push(sweep(ring(0.5, 0.52), (t) => 0.026 + 0.012 * Math.cos(t * TAU * N), { closed: true, radial: 5, nseg: 44, q: 1, up: [0, 1, 0] }));
  g.push(boneKnot([0, 0.58, 0], 0.17, { q: 0.7, seed: 7, sy: 1.1 }), vertebra({ r: 0.1, h: 0.24, proc: 0.12, trans: 0.12, q: 0.7 }).translate(0, 0.78, 0), vertebra({ r: 0.085, h: 0.2, proc: 0.1, trans: 0.1, q: 0.6 }).translate(0, 0.98, 0));
  return mergeX(g);
}

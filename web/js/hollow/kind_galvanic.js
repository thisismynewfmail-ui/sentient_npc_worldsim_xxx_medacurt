// kind_galvanic.js - the Galvanic String (CLIENT 6.23, audit B3 and E3; docs/hollow-kinds/galvanic.md): one spine lying along
// the hall's wall like a scorpion's back, eight pairs of black wing-cases grown from it, a woman seated in front of each pair,
// and in the curl of the tail the pile. A braided cord is slung from shell to shell; between the shells it comes down onto the
// electrocyte columns, each taller than the last: the voltage's staircase.
//
// It ADDS. The voltage is how many cells are closed, the current is what the weakest of them can give, and every light says one
// of the two. No current is ever shown at her, in her or on her: light begins under the lifted shell over her head and at the
// far edge of her plates, and runs away from her. The forearm cushions are sealed and dry: matte hide in a bone tray, no fluid.
//
// WHAT EACH PART SHOWS: the cord's light - st.cur, stopping at the first open cell (st.cells, st.br, st.open) and draining from
// there; a shell's split and the edges of its plates - that cell's quality (st.q); a column's plates - lit while the string is
// whole up to it; the metal plate at a shell's foot - her bypass (st.br); the bob on its rail - it hangs over the weakest cell;
// the knife-switch - st.on; the pile's discs and the arcs on them - st.pile; the membranes - the current, breathing.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, rootFlare, boneKnot, tendonWrap, webbing, ribBand } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, pulseStep } from './kinds_common.js';
import { PLATE, SEAT, STEP } from './pose_galvanic.js';

// ---- the plan, in metres: the origin on the floor in the middle of the eight seats, x to a sitter's right, y up, z toward her
// back. The hive builds it facing either way (its places come in tile.g.sc), so the row runs toward +x (S 1) or -x (S -1).
const N = 8, PITCH = 2, PILE_X = 10, PILE_R = 0.46, PILE_Y = [0.34, 2.3], DISCS = 11, ARCS = 5;
const slotX = (k) => PITCH * k - 7;                 // times S
const colX = (k) => PITCH * k - 6;                  // the column after shell k
const BY = [0.76, 0.5, -0.26];                      // her bypass: this far to one side of her, its height, its depth
const colH = (k) => 1.3 + 0.155 * k;                // the staircase
const plates = (k) => 6 + k;                        // its gaps: one more for every cell that is added
const colY = (k, j) => 0.3 + (colH(k) - 0.42) * j / plates(k);
const CORD_Z = -0.12, RAIL = [3.04, -0.34];         // the cord's depth; the bob's rail (y, z)
const KNIFE = [0, 1.1, -0.36];                      // the knife-switch's hinge, on the middle column: x 0, so one service point suits both
const CORD_N = 110;                                 // the pieces of the cord, and of the light on it
const FUNNEL = [0, 0.86, -0.36], OUT = [PILE_X, 1.02, -0.79];      // where the brine goes in; where a lumen cell lies, at the pile's front (x times S)
const seats8 = (S) => { const out = []; for (let k = 0; k < N; k++) out.push(seat(S * slotX(k), SEAT.h, SEAT.z)); return out; };

const cordPath = (S) => {
  const p = [[S * -8.33, 1.9, 0.76], [S * -8.24, 1.95, 0.56], [S * -7.85, 2.3, 0.1]];
  for (let k = 0; k < N; k++) p.push([S * slotX(k), 2.66 + 0.02 * (k % 3), CORD_Z - 0.04], [S * colX(k), colH(k) + 0.1, CORD_Z]);
  p.push([S * 9.2, 2.72, -0.06], [S * (PILE_X - 0.12), PILE_Y[1] + 0.16, 0], [S * (PILE_X + 0.02), PILE_Y[1] + 0.1, 0.03]);
  return p;
};
const spinePath = (S) => [[S * -8.5, -0.02, 0.66], [S * -8.53, 0.45, 0.69], [S * -8.58, 1, 0.77], [S * -8.2, 2.1, 0.8], [S * -6.4, 2.96, 0.7], [S * -2.2, 3.06, 0.72], [S * 2, 3.2, 0.7], [S * 5.8, 3.36, 0.72],
  [S * 8.3, 3.92, 0.5], [S * 9.9, 4.05, 0.2], [S * 10.6, 3.62, 0.04], [S * 10.42, 3.05, 0], [S * 10.12, 2.72, 0], [S * 10.0, 2.37, 0]];
const STING = [10.45, 3.12, 0];                     // the last knot of the tail: the three claws grow out of it, the sting goes on into the dish
// the tail's thickness along it (t 0..1): one swelling a vertebra, a waist between them, and at the end the sting
const VERT = 34;
const tail = (t) => (t > 0.955 ? 0.012 + 0.1 * Math.pow((1 - t) / 0.045, 0.8) : (0.168 - 0.045 * t) * (0.86 - 0.3 * Math.cos(t * VERT * TAU) + 0.13 * Math.sin(t * VERT * TAU)) + 0.1 * Math.exp(-t * 60));
const TAIL = [[1.55, 0], [0.7, 0.75], [-0.35, 0.9], [-0.9, 0.35], [-0.9, -0.35], [-0.35, -0.9], [0.7, -0.75]];   // its section: a blade along the back

// one wing-case's two edges: beside the keel, and the free rim; the pair stands open, its tips apart, wide at the floor (d: -1 her left, 1 her right; t: how tall this shell grew)
const INNER = [[0.05, 0.03, 0.5], [0.055, 0.9, 0.56], [0.075, 1.7, 0.54], [0.18, 2.22, 0.38], [0.36, 2.6, 0.08], [0.55, 2.88, -0.24]];
const OUTER = [[0.64, 0.03, 0.4], [0.79, 0.72, 0.34], [0.87, 1.45, 0.2], [0.86, 2.06, 0.03], [0.74, 2.5, -0.14], [0.58, 2.91, -0.28]];
const edge = (E, x, d, t, n = E.length) => E.slice(0, n).map((p) => [x + d * p[0], p[1] * (1 + t), p[2]]);
const TALL = [0, 0.035, -0.02, 0.03, 0.01, 0.05, -0.01, 0.045];      // no two shells alike
const MENDED = 5, BROKEN = 2;                                        // one wing-case replaced in pale cartilage, one with its tip gone
const at = (P, t) => { const c = new THREE.CatmullRomCurve3(P.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal').getPointAt(t); return [c.x, c.y, c.z]; };

const SQ = Object.assign((a) => { const c = Math.cos(a), s = Math.sin(a), r = 1 / Math.pow(c * c * c * c * c * c + s * s * s * s * s * s, 1 / 6); return [c * r, s * r]; }, { least: 12 });

// the stalk's outline: six vertebrae, worn, the cup at its head
const STALK = [[0.15, 0], [0.085, 0.05]];
for (let j = 0; j < 5; j++) STALK.push([0.052, 0.09 + j * 0.088], [0.078 - 0.003 * j, 0.115 + j * 0.088], [0.074 - 0.003 * j, 0.145 + j * 0.088]);
STALK.push([0.06, SEAT.h - 0.11], [0.15, SEAT.h - 0.07], [0.175, SEAT.h - 0.045], [0.16, SEAT.h - 0.03]);
const STEP_Y = SEAT.h - STEP - 0.02;                // the middle of the step's thickness
const PADDED = (a) => [0.42 * Math.cos(a), Math.sin(a)];
// where a sleeved forearm lies behind its plate, elbow to wrist (from her seat, her right side; her left is its mirror): the
// middle of the cushion, 2.3 cm under its face - low at the elbow, for the elbows of the small
const REST = [[0.385, 0.238, -0.045], [0.375, 0.255, -0.1], [0.355, 0.288, -0.15], [0.335, 0.308, -0.2]];
const low = (p) => [p[0], p[1] - 0.042, p[2]];       // (the arm runs this far under it)
const FLESHLESS = [[0.5, 0.45], [0.05, 1], [-0.6, 0.3], [-0.6, -0.3], [0.05, -1], [0.5, -0.45]];      // its section: flat above, a keel below
// how thick the arm is along it: a trumpet where it leaves the shell, a knuckle at the bend, broad under the cushion, thin to the plate
const ARM = (u) => 0.03 + 0.045 * Math.exp(-u * 16) + 0.018 * Math.exp(-Math.pow((u - 0.36) / 0.05, 2)) + 0.02 * Math.exp(-Math.pow((u - 0.72) / 0.13, 2));
// three strands laid together: the cord's section
const SLAB = [[0.12, -1], [0.12, 1], [-0.12, 1], [-0.12, -1]];
const BLADE = [[0.3, -1], [0.3, 1], [-0.3, 1], [-0.3, -1]];
const BRAID = (a) => { const r = 0.72 + 0.28 * Math.cos(3 * a); return [r * Math.cos(a), r * Math.sin(a)]; };
// a pile's section: discs with a waist between them (n of them from y0 to y1)
function discs(r, n, y0, y1, waist, o) {
  const p = [], h = (y1 - y0) / n;
  for (let i = 0; i < n; i++) { const y = y0 + i * h, w = r * (1 - 0.02 * i + 0.09 * Math.sin(i * 2.7)); p.push([waist * r, y], [w, y + h * 0.1], [w * 1.02, y + h * 0.6], [waist * r, y + h * 0.68]); }
  return latheX(p, o);
}

const LIGHTS = [];                    // S 1's and S -1's plan of the lights, made once: Float32Array rows [x, y, z, sx, sy, sz, yaw, pitch, u, kind, gain, T]
function lightPlan(S) {
  const i = S > 0 ? 0 : 1;
  if (LIGHTS[i]) return LIGHTS[i];
  const rows = [], C = new THREE.CatmullRomCurve3(cordPath(S).map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal'), L = C.getLength(), n = CORD_N;
  const a = new THREE.Vector3(), b = new THREE.Vector3();
  // (each light is a square tube without ends, its length along its own x: they meet end to end, the cord's in one bent run)
  // kind 0: the cord, lying on it; u: where it is, in seats (a cell at k is passed at u >= k)
  for (let j = 0; j < n; j++) {
    C.getPointAt(j / n, a); C.getPointAt((j + 1) / n, b);
    const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, l = Math.hypot(dx, dy, dz), u = (S * (a.x + b.x) / 2 + 7) / 2;
    // (a hot thread in a soft skin, both on the cord's front)
    for (const [w, g] of [[0.013, 1], [0.034, 0.34]]) rows.push([(a.x + b.x) / 2, (a.y + b.y) / 2 + 0.01, (a.z + b.z) / 2 - 0.056, l, w, w, Math.atan2(-dz, dx), Math.asin(dy / l), u, 0, g, j / n * L]);
  }
  for (let k = 0; k < N; k++) {
    const x = S * slotX(k), t = 1 + TALL[k];
    // kind 1: under the lifted shell, over her head, in the split beside the keel; kind 2: the far edge of each plate
    for (const d of [-1, 1]) {
      const I = edge(INNER, x, d, t - 1);
      for (const [u0, u1] of [[0.62, 0.7], [0.72, 0.85]]) {
        const p = at(I, u0), o = at(I, u1), dx = o[0] - p[0], dy = o[1] - p[1], dz = o[2] - p[2], l = Math.hypot(dx, dy, dz);
        rows.push([(p[0] + o[0]) / 2 + d * 0.012, (p[1] + o[1]) / 2, (p[2] + o[2]) / 2 - 0.028, l, 0.012, 0.02, Math.atan2(-dz, dx), Math.asin(dy / l), k, 1, 0.8, 0]);
      }
      rows.push([x + d * PLATE.x, SEAT.h + PLATE.y - PLATE.under - 0.018, SEAT.z + PLATE.z - 0.132, 0.15, 0.012, 0.012, 0, 0, k, 2, 0.7, 0]);
    }
    // kind 3: between a column's plates
    const m = plates(k);
    for (let j = 0; j < m; j++) rows.push([S * colX(k), (colY(k, j) + colY(k, j + 1)) / 2, CORD_Z, 0.022, 0.15, 0.15, 0.4 * j, Math.PI / 2, k + 0.5, 3, 0.75, j / m]);
  }
  // kind 4: between the pile's discs, from the bottom up
  for (let j = 0; j < DISCS; j++) for (const y of [0, Math.PI / 4]) rows.push([S * PILE_X, PILE_Y[0] + (PILE_Y[1] - PILE_Y[0]) * (j + 0.9) / DISCS, 0, 0.024, PILE_R * 1.36, PILE_R * 1.36, 0.35 * j + y, Math.PI / 2, 9, 4, 0.95, (j + 0.5) / DISCS]);
  // kind 4 again: the lumen cell in the cradle at the pile's front wakes when the pile has enough for one (st.pile 0.25: what a tap takes)
  for (const y of [0, Math.PI / 4]) rows.push([S * OUT[0], OUT[1], OUT[2], 0.17, 0.07, 0.07, y, Math.PI / 2, 9, 4, 1, 0.33]);
  return (LIGHTS[i] = rows.map((r) => Float32Array.from(r)));
}

// shapes with channels a shader reads, and moving parts: made once for all strings (D.S.g; the manager disposes them)
function shapes(g) {
  if (g.galvPlate) return;
  g.galvLight = new THREE.BoxGeometry(1, 1, 1);
  g.galvLight.setIndex(Array.from(g.galvLight.index.array).slice(12)); g.galvLight.clearGroups();      // (without its two ends)
  for (const S of [1, -1]) {
    const webs = [];
    for (let k = 0; k < N; k++) {                    // the membranes: from each column up to the cord on both sides of it
      const x = S * colX(k), h = colH(k);
      for (const d of [-1, 1]) {
        if (k === 7 && d > 0) continue;
        const end = 0.8 + 0.08 * ((k * 3 + d) % 3);
        webs.push(webbing([[x, h + 0.06, CORD_Z], [x + S * d * end * 0.45, h + (2.55 - h) * 0.4, CORD_Z + 0.01], [x + S * d * end, 2.52, CORD_Z]],
          [[x, h * 0.42, CORD_Z + 0.05], [x + S * d * 0.16, h * 0.78, 0.04], [x + S * d * 0.2, h + (2.3 - h) * 0.6, 0.06]], { nu: 9, nv: 4, sag: 0.05, sagDir: [0, 0, 1], ties: 2, flip: d * S > 0, aK: k }));
      }
    }
    g[S > 0 ? 'galvWebs' : 'galvWebsM'] = mergeX(webs);
  }
  // the bypass plate (a slab with folded ends), its long side along x, hinged at its back edge
  g.galvPlate = mergeX([sweep([[-0.15, -0.012, -0.05], [-0.12, 0, -0.05], [0.12, 0, -0.05], [0.15, -0.012, -0.05]], 0.055, { profile: [[0.1, -1], [0.1, 1], [-0.1, 1], [-0.1, -1]], nseg: 6, cap: true })]);
  // the knife: twin blades and a crossbar of bone, standing on their axle
  g.galvKnife = mergeX([...[-1, 1].map((d) => sweep([[d * 0.06, -0.03, 0], [d * 0.06, 0.24, -0.008], [d * 0.05, 0.47, 0.01]], 0.03, { q: 1, profile: BLADE, nseg: 3, cap: true })), sweep([[-0.15, 0.42, -0.02], [0, 0.4, -0.065], [0.15, 0.42, -0.02]], 0.018, { radial: 4, nseg: 4, cap: true }), sweep([[-0.1, 0, 0], [0.1, 0, 0]], 0.022, { radial: 4, nseg: 1, cap: true })]);
  // the bob: a flat arrowhead of bone on a claw, hung from the rail, pointing down
  g.galvBob = mergeX([sweep([[0, 0, 0], [0, -0.16, 0], [0, -0.2, 0], [0, -0.42, 0]], (u) => (u < 0.4 ? 0.014 : u < 0.5 ? 0.12 : 0.004 + 0.232 * (1 - u)), { q: 1, profile: SLAB, nseg: 10, cap: true }), sweep([[0, -0.02, 0.03], [0, 0.045, 0.02], [0, 0.03, -0.035], [0, -0.02, -0.03]], 0.012, { radial: 4, nseg: 6, cap: true })]);
}

const parts = (q, variant) => {
  const S = variant === 'm' ? -1 : 1, far = q < 0.7, bone = [], chitin = [], sinew = [], cart = [], metal = [];
  const spine = spinePath(S), cord = cordPath(S);
  // ---- the spine: rooted outside the first seat, along the wall over the shells, curled over the pile and gripping it
  if (far) bone.push(sweep(spine, (t) => 0.15 - 0.02 * t, { q: 1, radial: 4, nseg: 26, knot: 0.7 }));
  else {
    bone.push(sweep(spine, tail, { q: 1, profile: TAIL, nseg: VERT * 3, up: [0, 0, 1], cap: true }));
    // from every vertebra a hooked process hangs over the shells
    const C = new THREE.CatmullRomCurve3(spine.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
    for (let j = 3; j < 29; j++) {
      const p = C.getPointAt((j + 0.85) / VERT), w = 0.85 + 0.3 * Math.sin(j * 2.4);
      chitin.push(sweep([[p.x, p.y - 0.02, p.z - 0.06], [p.x + S * 0.1, p.y + 0.05, p.z - 0.27 * w], [p.x + S * 0.2, p.y - 0.17 * w, p.z - 0.4 * w]], (u) => 0.042 - 0.037 * u, { q: 1, radial: 3, nseg: 3 }));
    }
    // the cord is bound to the tail where it begins
    sinew.push(tendonWrap(spine, 0.081, 0.0955, 0.138, { q: 0.6, turns: 3, w: 0.03 }));
  }
  bone.push(rootFlare([S * -8.51, 0, 0.67], [0, 1, 0], 0.13, { q: far ? 0.45 : 0.55, seed: 7, spread: 2.6, h: 0.5, roots: 7 }));
  // ---- the pile in the tail's curl: discs of metal and bone, three claws, a dish of bone on top that the cord dips into, a foot of roots
  metal.push(discs(PILE_R, DISCS, PILE_Y[0], PILE_Y[1], 0.6, { seg: far ? 8 : 16, q: 1 }).translate(S * PILE_X, 0, 0));
  bone.push(latheX([[0.0, 2.36], [0.26, 2.38], [0.52, 2.5], [0.56, 2.47], [0.34, 2.32], [0.2, 2.2]], { seg: far ? 7 : 16, q: 1 }).translate(S * PILE_X, 0, 0), rootFlare([S * PILE_X, 0, 0], [0, 1, 0], 0.3, { q: far ? 0.45 : 0.55, seed: 11, spread: 2.9, h: 0.42, roots: 6 }));
  for (let i = 0; i < 3; i++) {
    const a = 0.5 + i * TAU / 3, c = Math.cos(a), s = Math.sin(a), X = S * PILE_X;
    bone.push(ribBand([[S * STING[0], STING[1], 0], [X + S * 0.12 + 0.5 * c, 3.0, 0.5 * s], [X + 0.72 * c, 2.45, 0.72 * s], [X + 0.66 * c, 1.7 - 0.25 * i, 0.66 * s], [X + 0.47 * c, 1.2 - 0.3 * i, 0.47 * s]], 0.09, { q: far ? 0.3 : 0.6, tip: 0.2, keelSide: 1, up: [0, 1, 0] }));
  }
  bone.push(boneKnot([S * STING[0], STING[1], 0], 0.19, { q: far ? 0.3 : 0.6, seed: 12, sy: 1.15 }));
  // ---- the cord: braided, slung from shell to shell, down onto each column between them
  if (far) chitin.push(sweep(cord, 0.05, { q: 1, radial: 3, nseg: 48 }));
  else {
    sinew.push(sweep(cord, 0.052, { q: 1, profile: BRAID, radial: 9, nseg: CORD_N, twist: 6 }));
    sinew.push(sweep([[S * -7.6, 2.5, 0.72], [S * -7.6, RAIL[0] - 0.06, 0.1], [S * -7.3, RAIL[0], RAIL[1]], [S * -3.5, RAIL[0], RAIL[1]], [0, RAIL[0] + 0.01, RAIL[1]], [S * 3.5, RAIL[0], RAIL[1]], [S * 7.3, RAIL[0], RAIL[1]], [S * 7.7, 3.3, 0.02], [S * 7.9, 3.82, 0.5]], 0.013, { radial: 3, nseg: 26 }));
    for (const x of [-3.9, 0.1, 4.1]) cart.push(sweep([[S * x, 3.12 + 0.02 * x, 0.62], [S * x, 3.2, 0.15], [S * x, RAIL[0] + 0.012, RAIL[1]]], 0.014, { q: 1, radial: 3, nseg: 5 }));
  }
  for (let k = 0; k < N; k++) {
    const x = S * slotX(k), t = TALL[k], keel = [[x, 0, 0.54], [x, 0.9, 0.62], [x, 1.75, 0.6], [x, 2.4 * (1 + t), 0.46], [x, 2.95 + 0.04 * k, 0.6]];
    // ---- the shell: a keel out of the floor into the spine, two wing-cases, their rims in bone (the pale line), ribs inside
    chitin.push(sweep(keel, (u) => 0.1 - 0.035 * u, { q: 1, radial: far ? 3 : 5, nseg: far ? 5 : 9 }));
    if (!far) bone.push(boneKnot([x, 2.93 + 0.04 * k, 0.6], 0.11, { q: 0.5, seed: 30 + k, sx: 1.4 }));
    for (const d of [-1, 1]) {
      const gone = k === BROKEN && d > 0 ? 5 : 6, I = edge(INNER, x, d, t, gone), O = edge(OUTER, x, d, t, gone);
      const wing = webbing(I, O, { q: 1, nu: far ? 5 : 11, nv: far ? 2 : 4, sag: 0.13, sagDir: [d * 0.35, 0.1, 1], flip: d > 0 });
      (k === MENDED && d < 0 && !far ? cart : chitin).push(wing);
      bone.push(far ? sweep(O, 0.03, { q: 1, radial: 3, nseg: 6 }) : ribBand(O, 0.045, { q: 0.55, segs: 7, tip: gone < 6 ? 0.8 : 0.16, keel: 0.35, keelSide: d, up: [0, 0, 1] }));
      if (far) continue;
      chitin.push(sweep(I, (u) => 0.026 * (1 - 0.5 * u), { q: 1, radial: 4, nseg: 8 }));
      // down the middle of its back a raised seam where two sheets of it grew together, drawn shut with staples; splinters off its rim
      const back = [0.12, 0.3, 0.48, 0.66, 0.84].map((u) => { const a = at(I, u), b = at(O, u), e = 0.04 * Math.sin(u * 19 + k); return [(a[0] + b[0]) / 2 + d * (0.045 + e), (a[1] + b[1]) / 2 + 0.013, (a[2] + b[2]) / 2 + 0.142]; });
      chitin.push(sweep(back, (u) => 0.02 - 0.012 * u, { q: 1, radial: 3, nseg: 7 }));
      for (let j = 0; j < 5; j++) {
        const u = 0.16 + 0.14 * j + 0.03 * Math.sin(j * 5 + k * 2 + d), p = at(back, u), w = 0.05 + 0.02 * Math.sin(j * 3 + k);
        (k === 4 || k === BROKEN ? metal : bone).push(sweep([[p[0] - w, p[1] + 0.012, p[2] - 0.012], [p[0], p[1], p[2] + 0.022], [p[0] + w, p[1] - 0.012, p[2] - 0.022]], 0.0075, { q: 1, radial: 3, nseg: 2 }));
      }
      for (let j = 0; j < 4; j++) {
        const u = 0.34 + 0.16 * j + 0.05 * Math.sin(j * 7 + k * 3 + d), p = at(O, Math.min(0.95, u)), w = 0.05 + 0.03 * Math.sin(j * 11 + k * 5);
        chitin.push(sweep([[p[0] - d * 0.03, p[1], p[2]], [p[0] + d * w, p[1] - 0.05 - 0.6 * w, p[2] + 0.02]], (t) => 0.03 * (1 - 0.96 * t), { q: 1, radial: 3, nseg: 1 }));
      }
      for (let j = 0; j < 3; j++) {
        const u = [0.3, 0.5, 0.68][j] + 0.02 * ((k + j) % 3), a = at(I, u), b = at(O, u + 0.03), m = [(a[0] + b[0]) / 2 + d * 0.03, (a[1] + b[1]) / 2 + 0.03, (a[2] + b[2]) / 2 + 0.1];
        if (k === 4 && d > 0 && j === 1) continue;                                      // (a rib that never grew back)
        cart.push(sweep([a, m, b], (w) => 0.021 - 0.009 * w, { q: 1, radial: 4, nseg: 3 }));
      }
    }
    if (k === 4 && !far) sinew.push(tendonWrap(edge(OUTER, x, 1, t), 0.42, 0.5, 0.045, { q: 0.5, turns: 4 }));        // (its rim bound where it cracked)
    // ---- her seat: a stalk of fused vertebrae out of the floor, its waist narrow so that a skirt hangs clear all round it, a cup of
    // bone at its head whose pale rim holds the pad; its roots run out flat over the floor, under any hem
    bone.push(latheX(far ? [[0.15, 0], [0.06, 0.12], [0.055, 0.46], [0.15, SEAT.h - 0.05]] : STALK, { seg: far ? 5 : 9, q: 1 }).scale(1, 1, 0.9).translate(x, 0, SEAT.z + 0.04));
    sinew.push(latheX([[0.155, SEAT.h - 0.055], [0.172, SEAT.h - 0.03], [0.15, SEAT.h - 0.012], [0.08, SEAT.h - 0.018], [0, SEAT.h - 0.022]].reverse(), { seg: far ? 7 : 14, q: 1 }).scale(1.12, 1, 0.92).translate(x, 0, SEAT.z + 0.02));
    if (far) continue;
    for (let j = 0; j < 5; j++) {
      const a = 0.4 + j * TAU / 5 + 0.2 * Math.sin(k * 3 + j), c = Math.cos(a), z = Math.sin(a), w = 0.3 + 0.07 * Math.sin(k * 5 + j * 2);
      bone.push(sweep([[x + 0.05 * c, 0.15, SEAT.z + 0.04 + 0.05 * z], [x + 0.13 * c, 0.05, SEAT.z + 0.04 + 0.13 * z], [x + w * c - 0.05 * z, 0.012, SEAT.z + 0.04 + w * z + 0.05 * c]], (u) => 0.04 - 0.033 * u, { q: 1, radial: 4, nseg: 4 }));
    }
    // a step under her feet, on two struts from the stalk's roots
    bone.push(ribBand([[x - 0.25, STEP_Y - 0.02, SEAT.z - 0.36], [x, STEP_Y, SEAT.z - 0.38], [x + 0.25, STEP_Y - 0.02, SEAT.z - 0.36]], 0.075, { q: 0.45, up: [0, 0, 1], k: 0.22, keel: 0, twist: 0, width: () => 1 }));
    for (const d of [-1, 1]) bone.push(sweep([[x + d * 0.05, 0.06, SEAT.z - 0.05], [x + d * 0.13, 0.07, SEAT.z - 0.24], [x + d * 0.18, STEP_Y - 0.02, SEAT.z - 0.37]], 0.022, { q: 1, radial: 4, nseg: 4 }));
    const py = SEAT.h + PLATE.y - PLATE.under, pz = SEAT.z + PLATE.z;
    for (const d of [-1, 1]) {
      const px = x + d * PLATE.x;
      // an arm of bone, knuckled, out of the shell's rim: it comes in low round her, bears the cushion and ends under the plate
      const rim = at(edge(OUTER, x, d, t), 0.36), L = (n) => [x + d * REST[n][0], SEAT.h + REST[n][1], SEAT.z + REST[n][2]];
      bone.push(sweep([[rim[0] + d * 0.01, rim[1], rim[2] + 0.02], [rim[0] - d * 0.05, rim[1] - 0.1, rim[2] - 0.12], [x + d * 0.6, py - 0.17, -0.02], low(L(0)), low(L(2)), low(L(3)), [px, py - 0.045, pz - 0.02]], ARM, { q: 1, nseg: 10, cap: true, profile: FLESHLESS, up: [0, 1, 0] }));
      // the plate, ribbed; behind it the cushion for her sleeve, quilted between the ribs that clasp it: sealed hide, dry
      chitin.push(latheX([[0.05, 0.0], [0.058, -0.01], [0.102, -0.004], [0.11, -0.03], [0.0, -0.05]], { seg: 8, q: 1 }).scale(1, 1, 0.8).rotateX(0.1).translate(px, py, pz - 0.036));
      sinew.push(sweep([0, 1, 2, 3].map(L), (u) => 0.055 * (0.62 + 0.38 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.12 + u * 0.8)), 0.5)) * (1 - 0.13 * Math.pow(Math.cos(TAU * 1.5 * u), 6)), { q: 1, radial: 6, nseg: 6, cap: true, profile: PADDED, up: [0, 1, 0] }));
      {
        const c = L(1);
        bone.push(sweep([[c[0] - d * 0.058, c[1] + 0.012, c[2]], [c[0] - d * 0.05, c[1] - 0.024, c[2]], [c[0] + d * 0.05, c[1] - 0.026, c[2]], [c[0] + d * 0.064, c[1] + 0.022, c[2]]], 0.012, { q: 1, radial: 3, nseg: 5 }));
      }
    }
    // her bypass: a small box at the shell's right foot, its two contacts; the plate itself moves (build)
    metal.push(sweep([[x - S * 0.76, BY[1], BY[2] + 0.08], [x - S * 0.76, BY[1], BY[2] - 0.08]], 0.05, { q: 1, profile: SQ, radial: 8, nseg: 1, cap: true }));
    bone.push(sweep([[x - S * 0.76, BY[1] - 0.03, BY[2] + 0.05], [x - S * 0.78, BY[1] - 0.12, 0.05], [x - S * 0.7, 0.2, 0.38]], 0.022, { q: 1, radial: 4, nseg: 4 }));
    for (const d of [-1, 1]) bone.push(sweep([[x - S * 0.76 + d * 0.085, BY[1] + 0.02, BY[2]], [x - S * 0.76 + d * 0.105, BY[1] + 0.085, BY[2]]], 0.02, { q: 1, radial: 4, nseg: 1, cap: true }));
  }
  // ---- the columns: stacked plates on a stem, each taller than the last
  for (let k = 0; k < N; k++) {
    const x = S * colX(k), h = colH(k), n = plates(k);
    if (far) { metal.push(sweep([[x, 0, CORD_Z], [x, h, CORD_Z]], 0.13, { q: 1, radial: 4, nseg: 1 })); continue; }
    // flat square plates, none quite over the last, in a split stem of two bone blades that fork to hold the cord
    for (let j = 0; j <= n; j++) {
      const y = colY(k, j), a = 0.55 * Math.sin(j * 2.3 + k), c = Math.cos(a), z = Math.sin(a), w = 0.135 * (1 + 0.16 * Math.sin(j * 1.9 + k * 2.1));
      metal.push(sweep([[x - w * c, y, CORD_Z - w * z], [x + w * c, y + (j === 3 ? 0.02 : 0), CORD_Z + w * z]], 0.115, { q: 1, profile: SLAB, nseg: 1, cap: true }));
    }
    for (const d of [-1, 1]) bone.push(sweep([[x + d * 0.2, 0, CORD_Z + 0.09 * d], [x + d * 0.09, 0.2, CORD_Z + 0.04 * d], [x + d * 0.05, 0.5, CORD_Z], [x + d * 0.045, h - 0.12, CORD_Z], [x + d * 0.12, h + 0.02, CORD_Z], [x + d * 0.1, h + 0.2 + 0.05 * d, CORD_Z - 0.03]], (u) => 0.036 - 0.018 * u, { q: 1, radial: 4, nseg: 9, cap: true }));
    chitin.push(sweep([[x, 0.33, CORD_Z], [x - S * 0.06, 0.08, 0.02], [x - S * 0.5, 0.05, 0.2], [x - S * 0.95, 0.2, 0.5]], (u) => 0.055 - 0.015 * u, { q: 1, radial: 5, nseg: 6 }));      // (a root from the shell's foot)
  }
  if (!far) {
    // ---- a clip of bone at every bend of the cord: over each shell, a claw from the keel; over each column, between its two blades
    const ring = (x, y, z, r, tilt) => sweep([0, 1, 2, 3, 4, 5].map((j) => { const a = 0.6 + j * 0.95; return [x + 0.02 * tilt * Math.cos(a), y + r * Math.sin(a), z + r * Math.cos(a)]; }), 0.017, { q: 1, radial: 4, nseg: 6, cap: true });
    for (let k = 0; k < N; k++) {
      const x = S * slotX(k), y = 2.66 + 0.02 * (k % 3), z = CORD_Z - 0.04;
      bone.push(ring(x, y, z, 0.078, 1), sweep([[x, 2.8, 0.56], [x, y + 0.2, 0.2], [x, y + 0.07, z + 0.05]], (u) => 0.03 - 0.014 * u, { q: 1, radial: 4, nseg: 4 }), ring(S * colX(k), colH(k) + 0.1, CORD_Z, 0.074, -1));
    }
    // ---- behind the spine: the feeders to the trunk, slung from vertebra to vertebra, and the strings of insulators they hang by
    for (let j = 0; j < 7; j++) {
      const x0 = -6 + 2 * j, y0 = 2.86 + 0.07 * j, dip = 0.42 + 0.16 * Math.sin(j * 2.3), z = 0.86;
      sinew.push(sweep([[S * x0, y0 - 0.34, z], [S * (x0 + 1), y0 - 0.34 - dip, z + 0.05], [S * (x0 + 2), y0 - 0.27, z]], 0.026, { q: 1, radial: 4, nseg: 7 }));
      if (j % 2) sinew.push(sweep([[S * x0, y0 - 0.3, z + 0.03], [S * (x0 + 0.7), y0 - 0.5 - dip * 1.5, z + 0.07], [S * (x0 + 2), y0 - 0.25, z + 0.03]], 0.014, { q: 1, radial: 3, nseg: 7 }));
      cart.push(discs(0.062, 4, y0 - 0.38, y0 - 0.02, 0.35, { seg: 7, q: 1 }).translate(S * x0, 0, z));
    }
    // ---- the brine: the funnel stands on a bracket of the middle column; its stem goes down into the gutter, which runs behind the seats
    // along the whole row, and from there a vein climbs to the arm under each cushion
    sinew.push(sweep([[S * -7.75, 0.05, 0.36], [S * -4, 0.055, 0.33], [0, 0.06, 0.34], [S * 4, 0.055, 0.33], [S * 7.75, 0.05, 0.36]], 0.05, { q: 1, radial: 5, nseg: 24, cap: true }));
    for (let k = 0; k < N; k++) for (const d of [-1, 1]) {
      const x = S * slotX(k), rim = at(edge(OUTER, x, d, TALL[k]), 0.36);
      sinew.push(sweep([[x + d * 0.5, 0.05, 0.35], [x + d * 0.6, 0.24, 0.3], [rim[0] - d * 0.04, 0.62, rim[2] - 0.02], [rim[0] - d * 0.05, rim[1] - 0.1, rim[2] - 0.08]], (u) => 0.024 - 0.008 * u, { q: 1, radial: 4, nseg: 5 }));
    }
    bone.push(sweep([[0.045, 0.78, CORD_Z], [0.1, 0.74, -0.22], [0.045, 0.72, -0.33]], 0.022, { q: 1, radial: 4, nseg: 4 }), sweep([[-0.045, 0.78, CORD_Z], [-0.1, 0.74, -0.22], [-0.045, 0.72, -0.33]], 0.022, { q: 1, radial: 4, nseg: 4 }));
    // ---- the cradle at the pile's front: two ribs out of its foot hold a lumen cell where it can be lifted off from above
    const X = S * OUT[0];
    for (const d of [-1, 1]) bone.push(sweep([[X + d * 0.2, 0.06, -0.42], [X + d * 0.24, 0.5, -0.74], [X + d * 0.13, 0.84, OUT[2]], [X + d * 0.075, 0.98, OUT[2]], [X + d * 0.085, 1.09, OUT[2]]], (u) => 0.036 - 0.018 * u, { q: 1, radial: 4, nseg: 8, cap: true }));
    bone.push(latheX([[0.04, 0.84], [0.1, 0.89], [0.095, 0.93], [0, 0.9]], { seg: 9, q: 1 }).translate(X, 0, OUT[2]));
    metal.push(latheX([[0, 0.905], [0.052, 0.91], [0.052, 0.94], [0.036, 0.945]], { seg: 8, q: 1 }).translate(X, 0, OUT[2]), latheX([[0.036, 1.095], [0.052, 1.1], [0.052, 1.13], [0, 1.14]], { seg: 8, q: 1 }).translate(X, 0, OUT[2]));
    // ---- the switch, on the middle column: the hinge's bracket, two jaws above it; a funnel for the brine
    bone.push(sweep([[0, 0.9, CORD_Z - 0.1], [0, 1.0, -0.3], [0, KNIFE[1], KNIFE[2] + 0.02]], 0.035, { q: 1, radial: 5, nseg: 5 }), sweep([[0, 1.72, CORD_Z - 0.04], [0, 1.7, -0.26], [0, 1.6, KNIFE[2] + 0.05]], 0.03, { q: 1, radial: 5, nseg: 5, cap: true }));
    for (const d of [-1, 1]) bone.push(sweep([[d * 0.02, 1.64, -0.3], [d * 0.055, 1.56, -0.36], [d * 0.045, 1.47, -0.38]], (u) => 0.018 - 0.008 * u, { q: 1, radial: 4, nseg: 4, cap: true }));
    chitin.push(latheX([[0.13, 0.86], [0.12, 0.84], [0.05, 0.72], [0.035, 0.6]], { seg: 9, q: 1 }).translate(0, 0, FUNNEL[2]), sweep([[0, 0.62, FUNNEL[2]], [0, 0.3, -0.36], [0, 0.06, -0.28], [0, 0.05, 0], [0, 0.06, 0.34]], 0.034, { q: 1, radial: 5, nseg: 9 }));
  }
  const base = far ? { bone, chitin: chitin.concat(sinew, metal) } : { bone, chitin, sinew, cart, metal };
  return { base };
};

const weakest = (q, cells) => { let b = -1, m = 9; for (let k = 0; k < N; k++) if ((cells >> k) & 1 && q[k] < m) { m = q[k]; b = k; } return b; };
const ZERO8 = Object.freeze([0, 0, 0, 0, 0, 0, 0, 0]);

// the lights, one frame: every number it needs is in s (a double handed to a call may be a new object each)
function lightsStep(v, s, q, cells, stop, whole) {
  const dt = s.dt, G = s.G, ph = s.ph, breath = 0.92 + 0.08 * Math.sin(ph), P = v.plan, C = v.lights.instanceColor.array, L = v.lv, col = whole ? 1 : 0;
  for (let i = 0; i < P.length; i++) {
    const r = P[i], u = r[8], kind = r[9];
    let w = 0;
    if (kind === 0) {
      // the light stands dull where it can go no further; past the break it has drained
      if (u < stop) { const x = (r[11] - s.head) / 2.4, d = (x - Math.floor(x) - 0.5) * 2.4; w = whole ? s.run * (0.26 + 0.74 * Math.exp(-d * d / 0.1)) : 0.28; }
    } else if (kind === 4) w = c01(s.pile * 20) * c01((s.pile - r[11]) * DISCS * 0.6 + 0.6) * (0.3 + 0.5 * s.pile + 0.2 * s.crack);
    else {
      const k = Math.floor(u), closed = (cells >> k) & 1;
      if (kind === 3) w = col * (k < stop ? 1 : 0) * s.run * (0.5 + 0.5 * Math.sin(ph * 2 - r[11] * 3 - k * 0.8)) * 0.6 + col * s.run * 0.3;
      else w = closed ? (whole ? 0.25 + 0.75 * c01(q[k]) : 0.1) * (kind === 1 ? s.run : 0.7 * s.run + 0.1) : 0;
    }
    // (drains slowly, rises faster; never more than 0.12 a frame)
    const want = w * r[10] * G * breath, dl = want - L[i], cap = dl > 0 ? 0.12 : -Math.min(0.12, 1.1 * dt + (kind === 0 ? 0.03 : 0));
    L[i] += dl > 0 ? (dl < cap ? dl : cap) : dl > cap ? dl : cap;
    C[i * 3] = L[i]; C[i * 3 + 1] = L[i]; C[i * 3 + 2] = L[i];
  }
  v.lights.instanceColor.needsUpdate = true;
}
// the arcs on the pile: each lives three to five seconds
function arcsStep(v, s, S) {
  const k2 = s.pile * s.G;
  let d = Math.min(0.8, 0.9 * k2 + 0.3 * s.crack) - v.arcDv.uI;
  v.arcDv.uI += d > 0.2 ? 0.2 : d < -0.2 ? -0.2 : d;                       // (glowStep, written out)
  s.arcT += s.dt; if (s.arcT > 1000) s.arcT = 0.01;
  for (let i = 0; i < ARCS; i++) {
    const life = 2.6 + 0.7 * i, n = Math.floor(s.arcT / life + i * 0.37), ph = s.arcT / life + i * 0.37 - n, h1 = Math.abs(Math.sin(n * 12.9 + i * 78.2)) * 43.7 % 1, h2 = Math.abs(Math.sin(n * 39.3 + i * 11.1)) * 91.3 % 1;
    // (it runs up out of a point and is drawn in again after itself)
    const z0 = ph < 0.7 ? 0 : (ph - 0.7) / 0.3, z1 = ph > 0.25 ? 1 : ph * 4;
    if (z1 - z0 < 0.03 || k2 < 0.03) { for (let j = 0; j < 7; j++) v.arc.hide(i * 7 + j); continue; }
    const a0 = h1 * TAU + s.arcT * 0.3 * (i & 1 ? 1 : -1), y0 = PILE_Y[0] + 0.08 + h2 * 1.3;
    for (let j = 0; j <= 7; j++) {
      const z = z0 + (z1 - z0) * j / 7, a = a0 + (i & 1 ? 0.8 : -0.6) * z + 0.13 * Math.sin(z * 34 + n * 3 + s.arcT * 2.3), rad = PILE_R * 1.07 + 0.05 * Math.sin(Math.PI * z) + 0.03 * Math.sin(z * 47 + s.arcT * 3.1), y = y0 + 0.5 * z + 0.05 * Math.sin(z * 39 + n + s.arcT * 2.7);
      const p = j & 1 ? v.b : v.a;
      p.x = S * PILE_X + Math.cos(a) * rad; p.y = y; p.z = Math.sin(a) * rad;
      if (j) v.arc.set(i * 7 + j - 1, j & 1 ? v.a : v.b, p, 0, 0.008);
    }
  }
  v.arc.commit();
}

// the Looks' two colours (cos: cable, arc), carried over a moment, never at once; a cable nobody coloured takes the device's own glow
const HEX = /^#[0-9a-fA-F]{6}$/, CABLE = '#80ffb0', ARC = '#a0ffd0';
function toneStep(col, to, dt) {
  const k = Math.min(0.12, dt * 1.6);
  col.r += (to.r - col.r) * k; col.g += (to.g - col.g) * k; col.b += (to.b - col.b) * k;
}
function looksStep(dev, v, dt) {
  const c = dev.cfg, a = c.cable, b = c.arc;
  if (a !== v.cabWas) { v.cabWas = a; v.cabOwn = typeof a === 'string' && HEX.test(a) && a.toLowerCase() !== CABLE; if (v.cabOwn) setHex(v.cabTo, a); }
  if (b !== v.arcWas) { v.arcWas = b; setHex(v.arcTo, typeof b === 'string' && HEX.test(b) ? b : ARC); }
  toneStep(v.cab, v.cabOwn ? v.cabTo : dev.u.uGlowC, dt); toneStep(v.arcC, v.arcTo, dt);
  v.vein.copy(v.cab).multiplyScalar(0.75);
}

// the switch closed?  (a string that was never stopped carries no such key yet)
const runs = (st) => st.on === undefined || !!st.on;

// which way the row runs in the model's frame: 1 toward +x, -1 toward -x
function runsTo(dev) {
  const c = dev.g && dev.g.sc, a = c && c[0], b = c && c[N - 1];
  return a && b && (b[0] - a[0]) * dev.cos - (b[2] - a[2]) * dev.sin < 0 ? -1 : 1;
}
const place = (S) => ({
  beacons: [[S * PILE_X, 1.5, 0, 1.1, 'glow', (d) => c01(d.st.pile) * d.glowK], [0, 2.6, 0, 0.7, 'glow', (d) => (runs(d.st) && !d.st.open ? 0.7 * c01(d.st.cur) * d.glowK : 0)]],
  pick: [[-8.2, 0, -0.5, 8.2, 3, 0.9], S > 0 ? [9.4, 0, -0.9, 10.6, 2.7, 0.7] : [-10.6, 0, -0.9, -9.4, 2.7, 0.7]],
});
const PLACES = { 1: place(1), [-1]: place(-1) };

const KIND = {
  tier: 'hero', at: [0, 1.5, 0], far: true, origin: [0, SEAT.h, SEAT.z],
  seats: seats8(1), pose: 'galvanic',
  variant: (dev) => (runsTo(dev) < 0 ? 'm' : ''),
  standin: { on: 'endure', off: 'sag', night: 'sag', mix: [['talk', 0.15], ['sag', 0.2]] },
  demo: { st: { on: 1, cur: 0.62, cells: 255, br: 0, open: 0, pile: 0.7, q: [0.8, 0.9, 0.7, 0.6, 0.9, 0.8, 0.7, 0.9] },
    st2: { on: 1, cur: 0, cells: 223 - 4, br: 4, open: 1, pile: 0.3, q: [0.8, 0.9, 0, 0.6, 0.9, 0.8, 0.7, 0.9] }, occ: 8 },
  reads: ['on', 'cur', 'cells', 'br', 'open', 'pile', 'q'],
  budget: { draws: 13, drawsFar: 4, tris: 30000 },
  view: [1.9, 10.5, 0.14, 0.62, -0.5], detail: [1, 1.1, -0.35, 2.3, 0.5, 0.16], cam: [10, 3, -0.15],
  beacons: PLACES[1].beacons, pick: PLACES[1].pick,
  // the pile stands at the row's far end, whichever way the hive ran the row: its light and its outline at that end alone
  layoutOf: (dev) => PLACES[runsTo(dev)],
  // where the units' hands go: the switch root on the middle column (x 0: the same place whichever way the row runs), never at her
  service: { restart: ['lever', [0, 1.5, -0.53]], brine: ['pour', [0, 0.92, -0.5], 'canister'], retune: ['probe', [0, 1.1, -0.5], 'wand'] },
  // where a loading arm sets down salt and water, and where it lifts a lumen cell off (for a row that runs the other way its x is mirrored: outOf)
  in: [FUNNEL[0], FUNNEL[1], FUNNEL[2]], out: [OUT[0], OUT[1], OUT[2]], outOf: (dev) => [runsTo(dev) * OUT[0], OUT[1], OUT[2]],
  sound: { r: 18, fn: 'galvanic' },
  parts,

  build(D, dev, v) {
    const S = D.S, side = dev.kv === 'galvanic' ? 1 : -1, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.side = side;
    v.cab = dev.u.uGlowC.clone(); v.cabTo = v.cab.clone(); v.arcC = setHex(v.cab.clone(), ARC); v.arcTo = v.arcC.clone(); v.vein = v.cab.clone(); v.cabWas = v.arcWas = null; v.cabOwn = false;
    looksStep(dev, v, 0);
    v.cab.copy(v.cabOwn ? v.cabTo : dev.u.uGlowC); v.arcC.copy(v.arcTo); v.vein.copy(v.cab).multiplyScalar(0.75);      // (it is built in its colours)
    // every light that means something is one instance of one draw: its brightness is its colour
    const plan = v.plan = lightPlan(side), n = plan.length;
    v.lights = D._inst(S.g.galvLight, S.m.glow, { uColor: v.cab, uI: 1 }, n, v.grp, true);
    v.lights.renderOrder = 10;
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YZX'), P = new THREE.Vector3(), C = new THREE.Vector3();
    plan.forEach((r, i) => {
      E.set(0, r[6], r[7], 'YZX');
      v.lights.setMatrixAt(i, M.compose(P.set(r[0], r[1], r[2]), Q.setFromEuler(E), C.set(r[3], r[4], r[5])));
    });
    v.lights.instanceMatrix.needsUpdate = true;
    v.lv = new Float32Array(n);
    // the membranes between the columns
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.2, 0.16), uAlpha: 0.62, uVeinC: v.vein, uVein: 0.65, uInnerC: v.cab, uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0, uK: 2.2 });
    D._mesh(S.g[side > 0 ? 'galvWebs' : 'galvWebsM'], S.m.mv('membF', 'BREATHE'), v.webDv, near).renderOrder = 9;
    // the bypass plates, the knife, the bob
    v.plates = D._inst(S.g.galvPlate, S.m.metal, dev.u, N, near);
    v.knife = D._mesh(S.g.galvKnife, S.m.bone, dev.u, near); v.knife.position.set(KNIFE[0], KNIFE[1], KNIFE[2]);
    v.bob = D._mesh(S.g.galvBob, S.m.bone, dev.u, near); v.bob.position.set(0, RAIL[0], RAIL[1]);
    // the arcs on the pile, of seven short lengths each
    v.arcDv = { uColor: v.arcC, uI: 0 };
    v.arc = D._flex(ARCS * 7, 1, 3, S.m.glow, v.arcDv, near);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.m = new THREE.Matrix4(); v.e = new THREE.Euler(); v.qt = new THREE.Quaternion(); v.p = new THREE.Vector3(); v.one = new THREE.Vector3(1, 1, 1);
    v.s = { cur: 0.01, pile: 0.01, run: 0.01, head: 0.01, knife: 0.01, bob: 0.01, bobV: 0.01, swing: 0.01, crack: 0.01, arcT: 0.01, G: 0.01, ph: 0.01, dt: 0.01 };
    v.br = new Float32Array(N).fill(-1);
    v.heard = false;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, S = v.side, q = Array.isArray(st.q) && st.q.length >= N ? st.q : ZERO8;
    const cells = st.cells | 0, br = st.br | 0, on = runs(st) ? 1 : 0, cur = c01(st.cur) * dev.pwK;
    // 1. how far the light gets: to the first cell that is neither closed nor bridged; nowhere with the switch up
    // (nobody in circuit, or the switch up: no light anywhere)
    let stop = N + 3;
    if (!on || !cells) stop = -9;
    else for (let k = 0; k < N; k++) if (!((cells >> k) & 1) && !((br >> k) & 1)) { stop = k; break; }
    const whole = stop > N && !st.open, run = whole ? (0.32 + 0.68 * Math.sqrt(cur)) * c01(cur * 25) : 0.0;
    s.run += (run - s.run) * (1 - Math.exp(-dt * (whole ? 1.1 : 2)));
    s.pile += (c01(st.pile) - s.pile) * (1 - Math.exp(-dt * 0.9));
    s.crack *= Math.exp(-dt * 1.6);
    // 2. the cord's own clock: beads set out at the tail and run to the pile (0.45 to 1.1 past any point in a second)
    s.head += dt * (0.7 + 1.7 * s.run) * (whole ? 1 : 0.15);
    if (s.head > 560) s.head -= 560;
    pulseStep(dev, 0.16, f);
    looksStep(dev, v, dt);
    s.G = dev.glowK; s.ph = dev.ph; s.dt = dt;
    lightsStep(v, s, q, cells, stop, whole);
    if (!f.full) return;
    // 3. the membranes: a slow breath, light from behind with the current
    v.webDv.uPh = dev.ph; v.webDv.uAmp = 0.008 + 0.018 * s.run;
    let d = 0.34 * s.run * s.G - v.webDv.uInner;
    v.webDv.uInner += d > 0.2 ? 0.2 : d < -0.2 ? -0.2 : d;                 // (glowStep, written out)
    // 4. the bypass plates: laid across the contacts (bridged) or standing on their hinge
    let moved = false;
    for (let k = 0; k < N; k++) {
      const want = (br >> k) & 1, was = v.br[k];
      if (was === want) continue;
      v.br[k] = was < 0 ? want : want > was ? Math.min(want, was + dt * 2.2) : Math.max(want, was - dt * 2.2);
      const e = v.br[k];
      v.p.set(S * slotX(k) - S * 0.76, BY[1] + 0.092, BY[2] + 0.05);
      v.e.set(1.75 * (1 - e * e * (3 - 2 * e)), 0, 0); v.qt.setFromEuler(v.e);
      v.plates.setMatrixAt(k, v.m.compose(v.p, v.qt, v.one));
      moved = true;
    }
    if (moved) v.plates.instanceMatrix.needsUpdate = true;
    // 5. the knife: thrown it falls open, closed it arrives with a knock
    const kn = on ? 0 : 1;
    s.knife += (kn - s.knife) * (1 - Math.exp(-dt * (kn ? 9 : 6)));
    v.knife.rotation.x = -1.35 * s.knife - 0.02;
    // 6. the bob: it slides along its rail until it hangs over the weakest cell, and swings when it stops there
    const wk = weakest(q, cells), wx = wk < 0 ? s.bob : S * slotX(wk), dx = wx - s.bob, sp = dx > 0.45 ? 0.45 : dx < -0.45 ? -0.45 : dx;
    s.bobV += (sp - s.bobV) * (1 - Math.exp(-dt * 2.5));
    s.bob += s.bobV * dt;
    s.swing += (-s.bobV * 0.5 - s.swing) * (1 - Math.exp(-dt * 1.4));
    v.bob.position.x = s.bob; v.bob.rotation.z = s.swing + 0.05 * Math.sin(f.t * 1.9) * (0.25 + Math.abs(s.bobV));
    // 7. the arcs crawl over the pile's rims
    arcsStep(v, s, S);
  },

  // her carriage: how far she has slumped (the snapshot's own number wins), whether her palms are up (off) and toward which
  // neighbour she leans (nb: 1 at her right, -1 at her left).  Both are her own as the server knows them: op, to (a seat up the
  // row or down it) in her snapshot; only a stand-in, of whom nobody knows a will, is read off the tile
  hx(D, dev, v, s, out, f) {
    const st = dev.st, Q = Array.isArray(st.q) ? st.q : ZERO8, cells = st.cells | 0, br = st.br | 0, dt = f ? f.dt : 1;
    const e = dev.slots ? dev.slots[s] : null, h = e && e.last ? e.last.hold : null, told = !!h && Number.isFinite(h.op);
    out.drn = c01(1.05 - 1.2 * c01(Q[s]));
    const off = (told ? h.op > 0 : runs(st) && st.open && !((cells >> s) & 1) && !((br >> s) & 1)) ? 1 : 0, was = Number.isFinite(out.off) ? out.off : off;
    out.off = Math.abs(off - was) < 0.004 ? off : was + (off - was) * (1 - Math.exp(-dt * 3.2));
    let to = 0;
    if (told) to = h.to > 0 ? 1 : h.to < 0 ? -1 : 0;
    else {
      const lo = s > 0 && (cells >> (s - 1)) & 1 ? c01(Q[s - 1]) : 2, hi = s < N - 1 && (cells >> (s + 1)) & 1 ? c01(Q[s + 1]) : 2;
      to = lo > 1 && hi > 1 ? 0 : lo <= hi ? -1 : 1;
    }
    const nb = to * (v ? v.side : 1), had = Number.isFinite(out.nb) ? out.nb : nb;
    out.nb = Math.abs(nb - had) < 0.004 ? nb : had + (nb - had) * (1 - Math.exp(-dt * 2.5));
  },
  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_arc') v.s.crack = 1; },
};
export default KIND;

// its voice: the mains hum of the row (50 and 101 Hz) with the current, and at the pile a dry crackle, two a second at the most
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), g2 = c.createGain(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 50; o2.type = 'triangle'; o2.frequency.value = 101; g2.gain.value = 0.6; lp.type = 'lowpass'; lp.frequency.value = 210;
    o.connect(lp); o2.connect(g2); g2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, g2, lp, gain] };
  }
  const run = v ? v.s.run : 0;
  dev.snd.gain.gain.setTargetAtTime(0.045 * k * run, c.currentTime, 0.3);
  if (!v) return;
  const e = au.vol.effects, beat = Math.floor(f.t * 1.7);
  if (e > 0.01 && beat !== dev._beat) { dev._beat = beat; if (Math.sin(beat * 12.9898 + dev.seed) > 0.35 && v.s.pile > 0.08) au._burst(3400, 0.02, 0.03 * k * v.s.pile / e, 6); }
  const up = !runs(dev.st);
  if (e > 0.01 && up !== v.heard) { v.heard = up; au._burst(420, 0.07, 0.09 * k / e, 3); }                 // the knife's clunk
}

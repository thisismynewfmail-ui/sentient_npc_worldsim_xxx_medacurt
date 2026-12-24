// The Reckoning Lattice (WP-D6.1; CLIENT 6.21): a crown of six claws grown out of one root in the vault's floor.  Six ribs run out
// from the root along the floor; each rises behind a woman, is the back of her throne, and goes on over her in three jointed
// lengths to a point that leans in toward the middle, where a ball of script turns with nothing holding it but the six points.
//
// WHAT EACH PART SHOWS: the ball's light - how far the six agree (st.cons); its turning - the sum under way (st.sum), slow when
// the ring rests (st.pause), its shells standing still for a breath when a sum is agreed (st.cnt), and the swell of light that
// then goes out over the floor's script; a thread and its net - whose mind is counting (st.mind); a thread that trembles - a lie
// going round (st.fal 1), and with it a hitch in the middle shell; all six swaying - a number being passed on (8), an inner shell
// running out of step - a false sum let in (2); the hatch on the root - the falsifier's housing open (4), and under it the lock's
// clue (st.clue.rings); six blades folded under the claws' last lengths - swung down round the ball it is the hood (st.on false).
// WHAT IT MAKES: nine slates of bone stand in the root's magazine.  Each sum agreed goes on one: the jaws at the root's edge open,
// the slate rides the rail out between two thrones and stands in the rack by the door until the Cantor has read it (st.slates:
// how many wait there); then they ride home, wiped.  Nine there are and nine stay.
// A NET is a small crown of bone and what hangs it: the crown stands on her hair by its claws, the filaments run from its posts up
// to the bud.  Nothing ends on her.
//
// Frame: the ring's centre (tile.g.ax), y 0 the vault's floor; slot 0 at -z, the rest clockwise seen from above.
import * as THREE from 'three';
import { c01, mergeX, sac, sweep, latheX, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone, vertebralArch, carapace,
  seatGeo, filaments, glyphBand } from './biomech.js';
import { setWord } from './bmat.js';
import { TAU } from './anchors.js';
import { PALM } from './pose_lattice.js';
import { ringSeats, glowStep, pulseStep } from './kinds_common.js';

const N = 6, R = 2.72, SEAT = 0.66;                          // (dev_lattice.RING_R, SEAT_H: the same numbers)
const BALL_Y = 3.08, BALL_R = 0.8;                          // the ball of script
const LOCK = 'rings', HOUSE = [-0.5, 0.5];                  // (the housing's stump stands over the vault's middle socket)
const GOLD = '#ffe0a0', SCRIPT = '#e8c98a';

// ---- one throne in its own frame: the seat's middle at z 0, y from the floor, -z toward the ring's centre
const SPINE = [[0, 0.04, 0.3], [0, 0.42, 0.5], [0, 1.0, 0.5], [0, 1.62, 0.56], [0, 2.1, 0.62]];     // the throne's back
const JOINTS = [[0, 2.1, 0.62], [0, 3.06, 0.34], [0, 3.92, -0.62], [0, 4.24, -1.86]];                 // knuckle, knuckle, knuckle, point
const BUD = [0, 2.52, 0.02];                                // where a net's filaments are gathered, over the crown of her head
const CROWN_R = 0.185, CROWN_H = 0.075;                     // the crown on her hair: its band, its posts (metres)
const UNEVEN = [[0, 0], [0.07, -0.05], [-0.05, 0.06], [0.04, 0.05], [-0.08, -0.02], [0.05, -0.07]]; // no two claws alike: [sideways, up], m

// ---- the slates' way (ring frame): the magazine on the root, the jaws, the rail, the rack by the door
const SLATES = 9, WAY_N = 96;
const WAY = [[0.44, 0.6, -0.55], [0.44, 0.6, -0.1], [0.46, 0.6, 0.36], [0.62, 0.5, 0.86], [0.9, 0.44, 1.55], [1.07, 0.52, 2.25], [1.05, 0.84, 2.76], [1.02, 0.96, 3.0], [1.02, 0.96, 3.62]];
const JAW = [0.46, 0.55, 0.42], RACK = [1.02, 0.96, 3.3];
const WAY_P = new Float32Array(WAY_N * 3);                  // the way in steps of one length
const WAY_L = (() => { const c = new THREE.CatmullRomCurve3(WAY.map((p) => new THREE.Vector3(...p)), false, 'centripetal'); c.arcLengthDivisions = 400;
  for (let i = 0; i < WAY_N; i++) { const q = c.getPointAt(i / (WAY_N - 1)); WAY_P[i * 3] = q.x; WAY_P[i * 3 + 1] = q.y; WAY_P[i * 3 + 2] = q.z; }
  return c.getLength(); })();
// where slate i stands, metres along the way: in the magazine, in the rack (the first out stands furthest out), and the jaws
const S_MAG = (i) => 0.72 - 0.072 * i, S_RACK = (i) => WAY_L - 0.04 - 0.062 * i, S_JAW = 0.98, RIDE = 0.42;
// the hood: a blade hangs from each claw's point, folded back under the claw or down round the ball (rad from straight down)
const BLANK = new THREE.Color(0.4, 0.36, 0.28);
const BLADE = 1.24, FOLDED = 1.33, DOWN = 0.05;

const M4 = new THREE.Matrix4();
function placeOf(k) {                                       // a throne's frame in the ring's
  const f = k * TAU / N;
  return new THREE.Matrix4().makeRotationY(Math.PI - f).setPosition(R * Math.sin(f), 0, -R * Math.cos(f));
}
const PLACES = []; for (let k = 0; k < N; k++) PLACES.push(placeOf(k));
const at = (k, p) => { const v = new THREE.Vector3(p[0], p[1], p[2]).applyMatrix4(PLACES[k]); return [v.x, v.y, v.z]; };
const joint = (k, i) => { const u = UNEVEN[k], j = JOINTS[i], s = i / 3; return [j[0] + u[0] * s * 1.4, j[1] + u[1] * (i ? 1 : 0), j[2]]; };
const BUDS = []; for (let k = 0; k < N; k++) BUDS.push(new THREE.Vector3(...at(k, BUD)));
// where a thread ends: in the kernel, on its near side
const MEETS = BUDS.map((b) => { const v = new THREE.Vector3(b.x, 0, b.z).normalize().multiplyScalar(0.1); v.y = BALL_Y + 0.02; return v; });

// a hoop of script on a ball of radius r: `lats` bands of latitude, each a glyph's height tall, tilted by (rx, rz)
// a turned or swollen body fluted like a gnarled root: every other row of its vertices drawn in (n: half its sides)
function flute(g, n, depth) {
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const k = 1 - depth * (0.5 + 0.5 * Math.cos(n * Math.atan2(p.getZ(i), p.getX(i)))); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); }
  g.computeVertexNormals();
  return g;
}

function shell(r, h, lats, cells, rx, rz, q = 1) {
  const list = lats.map((a) => { const g = glyphBand(r * Math.cos(a), h, { seg: 28, cells: Math.max(6, Math.round(cells * Math.cos(a))), q }); g.translate(0, r * Math.sin(a), 0); return g; });
  const g = mergeX(list);
  g.applyMatrix4(M4.makeRotationFromEuler(new THREE.Euler(rx, 0, rz)));
  return g;
}

// a closed skin over rows of points, each row a ring (the first and the last shut)
function skin(rows) {
  const n = rows[0].length, P = [], U = [], I = [];
  rows.forEach((row, j) => row.forEach((p, i) => { P.push(p[0], p[1], p[2]); U.push(i / n, j / (rows.length - 1)); }));
  for (let j = 0; j + 1 < rows.length; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; I.push(a, b, a + n, b, b + n, a + n); }
  const m = (rows.length - 1) * n;
  for (let i = 1; i + 1 < n; i++) I.push(0, i + 1, i, m, m + i, m + i + 1);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
  g.computeVertexNormals();
  return g;
}
// raised strokes on a face at depth z: [x0, y0, x1, y1] each, a ridge of two slopes
function strokes(list, z) {
  const P = [], U = [];
  for (const [x0, y0, x1, y1] of list) {
    const l = Math.hypot(x1 - x0, y1 - y0), nx = -(y1 - y0) / l * 0.011, ny = (x1 - x0) / l * 0.011, A = [x0 + nx, y0 + ny, z], B = [x1 + nx, y1 + ny, z], C = [x1 - nx, y1 - ny, z], D = [x0 - nx, y0 - ny, z], E = [x0, y0, z + 0.013], G = [x1, y1, z + 0.013];
    for (const p of [A, E, B, B, E, G, E, D, G, G, D, C]) { P.push(...p); U.push(0, 0); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setIndex(P.filter((_, i) => i % 3 === 0).map((_, i) => i)); g.computeVertexNormals();
  return g;
}
// one scute, a unit long, for everything that hinges (hood blades, hatch, jaws): root at 0, +y its point, x its breadth, a keel
// down its +z face, its edges thin
const scuteGeo = () => skin([[0, 0.2, 0.03], [0.16, 0.31, 0.055], [0.42, 0.35, 0.06], [0.7, 0.27, 0.045], [0.9, 0.13, 0.03], [1, 0.02, 0.01]].map(([y, w, h]) =>
  [[-w, y - 0.05, -0.01], [0, y, -h * 0.5], [w, y - 0.05, -0.01], [w * 0.45, y, h * 0.55], [0, y + 0.015, h * 1.5], [-w * 0.45, y, h * 0.55]]));
// a slate: a tablet with its corners struck off, one a little deeper, and four strokes standing up out of the face it turns to the door
const slateGeo = () => mergeX([strokes([[-0.06, 0.2, 0.05, 0.215], [-0.055, 0.16, 0.0, 0.1], [0.055, 0.17, 0.045, 0.06], [-0.06, 0.06, 0.015, 0.045]], 0.011), skin([0.011, -0.011].map((z) => [[-0.07, 0], [0.075, 0], [0.105, 0.035], [0.105, 0.215], [0.07, 0.26], [-0.055, 0.255], [-0.105, 0.2], [-0.105, 0.03]].map(([x, y]) => [x, y, z])))]);

// flat dark polygons facing +z: [[x, y, z], ...] each
function flat(polys) {
  const P = [], U = [], I = [];
  for (const poly of polys) { const o = P.length / 3; for (const p of poly) { P.push(p[0], p[1], p[2]); U.push(0, 0); } for (let i = 1; i + 1 < poly.length; i++) I.push(o, o + i, o + i + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
  return g;
}
// THOSE BEFORE HER.  In the back of every throne, looking out at whoever comes in: the skull of somebody who counted here until
// she had nothing left to count with (a grown woman's, no two set alike), and on a cord under it a tag for each of the others.
// rows of the skull from the chin up: [y, half its breadth, how far forward, how far back], metres
const SKULL = [[-0.175, 0.036, 0.115, -0.07], [-0.13, 0.062, 0.13, -0.02], [-0.09, 0.078, 0.128, 0.02], [-0.05, 0.108, 0.126, 0.06], [-0.008, 0.112, 0.125, 0.11],
  [0.036, 0.12, 0.142, 0.14], [0.09, 0.122, 0.125, 0.15], [0.14, 0.09, 0.08, 0.11], [0.165, 0.03, 0.02, 0.03]];
const skullGeo = () => skin(SKULL.map(([y, w, zf, zb], j) => {
  const row = [[-w * 0.6, y, -zb], [w * 0.6, y, -zb]];
  for (const s of [1, 0.76, 0.45, 0.17, 0, -0.17, -0.45, -0.76, -1]) {
    const dent = j === 4 && Math.abs(s) === 0.45 ? 0.055 : j === 3 && s === 0 ? 0.04 : j === 2 && Math.abs(s) === 0.76 ? 0.02 : 0;
    row.push([s * w, y, zf * Math.sqrt(1 - 0.9 * s * s) - dent]);
  }
  return row;
}));
const orbit = (x, y, z, rx, ry) => [0, 1, 2, 3, 4, 5, 6].map((i) => { const a = i / 7 * TAU + 0.2; return [x + rx * Math.cos(a), y + ry * Math.sin(a), z]; });
const skullDark = () => flat([orbit(-0.05, -0.008, 0.1, 0.029, 0.026), orbit(0.05, -0.008, 0.1, 0.029, 0.026), [[-0.016, -0.066, 0.118], [0.016, -0.066, 0.118], [0, -0.03, 0.118]]]
  .concat([-0.036, -0.018, 0, 0.018, 0.036].map((x) => { const z = 0.1335 - 5 * x * x; return [[x - 0.0025, -0.122, z], [x + 0.0025, -0.122, z], [x + 0.0025, -0.094, z], [x - 0.0025, -0.094, z]]; })));
const BEFORE = [5, 3, 7, 2, 6, 4];                          // the tags at each throne

// ---- shapes a shader reads by aT / aW (merge() drops those), and the light ones: made once for the kind
function shapes(g) {
  if (g.latticeOuter) return;
  g.latticeOuter = shell(BALL_R, 0.21, [-0.95, -0.48, 0, 0.48, 0.95], 26, 0.12, 0);
  g.latticeOuterFar = shell(BALL_R, 0.21, [-0.95, -0.48, 0, 0.48, 0.95], 26, 0.12, 0, 0.45);
  g.latticeMid = shell(BALL_R * 0.76, 0.17, [-0.4, 0.4], 24, 0.9, 0.3);
  g.latticeMidFar = shell(BALL_R * 0.76, 0.17, [-0.4, 0.4], 24, 0.9, 0.3, 0.45);
  g.latticeInner = shell(BALL_R * 0.48, 0.12, [0], 14, -0.5, 0.9);
  g.latticeFloor = mergeX([[1.02, 0.2, 20], [1.42, 0.22, 26], [1.86, 0.26, 32]].map(([r, h, c], i) => { const b = glyphBand(r, h, { flat: true, seg: 40, cells: c }); b.translate(0, 0.022 + i * 0.002, 0); return b; }));
  g.latticeClue = glyphBand(0.2, 0.2, { seg: 16, cells: 4 });
  // a net, one unit tall: twelve filaments from the bud (y 1) down to the six posts of the crown on her hair (y 0), two a post
  const paths = [];
  for (let i = 0; i < 12; i++) {
    const a = (Math.floor(i / 2) + 0.5) / 6 * TAU, a0 = (i + 0.5) / 12 * TAU, s = Math.sin(a), c = Math.cos(a), w = i % 2 ? 0.02 : -0.02;
    paths.push([[0.02 * Math.sin(a0), 1, 0.02 * Math.cos(a0)], [0.05 * s + w * c, 0.62 - 0.05 * (i % 3), 0.05 * c - w * s], [0.13 * s + w * c, 0.22, 0.13 * c - w * s], [CROWN_R * s, 0, CROWN_R * c]]);
  }
  g.latticeNet = filaments(paths, { w: 0.0034, q: 0.33 });
  // the crown: a band of dark bone lying on her hair, six posts the filaments are made fast to, three claws over the hair's
  // edges (none toward her face).  Its frame: y 0 the top of her hair, the posts' tips CROWN_H over it
  const C = [sweep([0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => [(CROWN_R - 0.02) * Math.sin(i * TAU / 10), 0.018, (CROWN_R - 0.02) * Math.cos(i * TAU / 10)]), 0.017, { closed: true, radial: 4, nseg: 12, q: 1 })];
  for (let i = 0; i < 6; i++) { const a = (i + 0.5) / 6 * TAU, x = Math.sin(a), z = Math.cos(a); C.push(sweep([[(CROWN_R - 0.02) * x, 0.02, (CROWN_R - 0.02) * z], [(CROWN_R + 0.012) * x, CROWN_H * 0.6, (CROWN_R + 0.012) * z], [CROWN_R * x, CROWN_H + 0.012, CROWN_R * z]], (t) => 0.013 - 0.009 * t, { radial: 3, nseg: 2, q: 1 })); }
  for (const a of [0, TAU / 4, -TAU / 4]) { const x = Math.sin(a), z = Math.cos(a); C.push(sweep([[(CROWN_R - 0.02) * x, 0.022, (CROWN_R - 0.02) * z], [0.246 * x, 0.02, 0.246 * z], [0.262 * x, -0.06, 0.262 * z]], (t) => 0.017 - 0.012 * t, { radial: 3, nseg: 3, q: 1 })); }
  g.latticeCrown = mergeX(C);
  g.latticeScute = scuteGeo();
  g.latticeSlate = slateGeo();
  // three webs of hide between neighbouring claws, no two the same size; they breathe
  g.latticeWeb = mergeX([[0, 1, 0.96], [2, 3, 0.7], [4, 5, 0.84]].map(([a, b, s], i) => {
    const edge = (k) => [0.12, 0.4, 0.7, 1].map((t) => { const u = t * s, A = joint(k, 0), B = joint(k, 1), C = joint(k, 2);
      const p = u < 0.5 ? [0, 1, 2].map((n) => A[n] + (B[n] - A[n]) * u * 2) : [0, 1, 2].map((n) => B[n] + (C[n] - B[n]) * (u * 2 - 1)); return at(k, p); });
    return webbing(edge(a), edge(b), { nu: 10, nv: 4, sag: 0.5, sagDir: [0, 0.35, 0], ties: 3, aK: i });
  }));
}

// one throne and its claw, in the throne's frame
function throne(k, q, out) {
  const far = q < 0.7, qq = far ? 0.45 : 0.62, { bone, chitin, sinew, glow } = out, J = [0, 1, 2, 3].map((i) => joint(k, i));
  // the rib along the floor, from the root out to the foot of the back
  chitin.push(ribBand([[0, 0.02, -2.3], [0.03 * (k % 2 ? 1 : -1), 0.1, -1.5], [0, 0.09, -0.8], [0, 0.05, 0.28]], 0.15, { q: qq, k: 0.5, tip: 0.9, head: 0.8, segs: 5, up: [0, 1, 0], twist: 0 }));
  if (!far) bone.push(ribBand([[0, 0.13, -2.0], [0.03 * (k % 2 ? 1 : -1), 0.185, -1.45], [0, 0.17, -0.85], [0, 0.1, -0.6]], 0.035, { q: 0.6, segs: 7, tip: 0.5, up: [0, 1, 0], twist: 0 }));
  // the back: vertebrae (one smooth cord far off) on a dark one, flared into the floor
  if (far) bone.push(sweep(SPINE, (t) => 0.1 - 0.035 * t, { radial: 5, segs: 4, knot: 0.5, q: 1 }));
  else {
    bone.push(vertebralArch(SPINE.slice(1), { q: 0.3, pitch: 0.49, scale: (t) => 1.3 - 0.35 * t, vert: { r: 0.075, h: 0.14, proc: 0.14, trans: 0.09 }, back: [0, 0, 1] }));
    chitin.push(sweep(SPINE, 0.06, { radial: 4, segs: 4 }));
  }
  chitin.push(rootFlare([0, 0, 0.34], [0, 1, 0], 0.13, { q: far ? 0.3 : 0.6, seed: 5 + k, spread: 2.1, h: 0.3, roots: 4 }));
  // the seat: a low dark growth gripped by ribs, a neck of it up to the pan (all of it inside a long skirt or under its hem),
  // a scalloped rim of bone, a hide pad
  chitin.push(flute(sac({ r: [0.43, 0.2, 0.41], sq: [0.4, 0.4], seg: far ? 8 : 14, ring: far ? 4 : 5, stalk: 0, q: 1 }), far ? 4 : 7, 0.16).translate(0, 0.16, 0.18));
  chitin.push(sac({ r: [0.26, 0.16, 0.165], sq: [0.4, 0.4], seg: 14, ring: 7, stalk: 0, q: far ? 0.4 : 0.55 }).translate(0, 0.46, 0.05));
  if (!far) for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) { const z = -0.02 + 0.2 * i; bone.push(ribBand([[sx * 0.36, 0.02, z + 0.12], [sx * 0.47, 0.18, z + 0.06], [sx * 0.4, 0.34, z], [sx * 0.24, 0.42 - 0.03 * i, z - 0.02]], 0.042 - 0.004 * i, { q: 0.45, segs: 8, tip: 0.35, keelSide: sx, up: [0, 0, 1] })); }
  const seat = seatGeo('stool', { h: SEAT, w: 0.5, d: 0.5, q: far ? 0.25 : 0.4 });
  sinew.push(seat.pad.scale(1, 1, 0.62).translate(0, 0, -0.005)); seat.frame.dispose();
  if (!far) bone.push(ribBand([[0.235, 0.59, 0.12], [0.26, 0.6, 0.0], [0.18, 0.595, -0.115], [0, 0.59, -0.125], [-0.18, 0.595, -0.115], [-0.26, 0.6, 0.0], [-0.235, 0.59, 0.12]], 0.032, { q: qq, segs: 12, tip: 1, head: 1, twist: 0, up: [0, 1, 0] }));
  // ribs from the back round behind her, open toward the middle; one of the thrones has a short one, bound with tendon
  const ribs = far ? [0.45] : [0.24, 0.5, 0.78];
  ribs.forEach((t, i) => {
    const y = 0.66 + t * 1.5, z = 0.5 + 0.04 * t, w = (0.42 - 0.1 * t) * (1 + 0.05 * UNEVEN[(k + i) % N][0] * 10);
    for (const s of [-1, 1]) {
      const short = k === 4 && i === 1 && s > 0 ? 0.62 : 1, z1 = 0.33 - 0.03 * (i % 2);
      const path = [[s * 0.03, y, z], [s * w * 0.62, y + 0.05, z + 0.02], [s * w * short, y + 0.02, z1 + (1 - short) * 0.3 + 0.08], [s * w * 0.98 * short, y - 0.05, z1 + (1 - short) * 0.3]];
      bone.push(ribBand(path, 0.036 - 0.006 * t, { q: far ? 0.3 : 0.45, segs: 9, tip: 0.3, keelSide: s, up: [0, 1, 0], aK: i }));
      if (short < 1 && !far) sinew.push(tendonWrap(path, 0.55, 0.95, 0.036, { q: 0.5, turns: 3 }));
    }
  });
  // a dark hide behind her head and back: her face reads against it
  chitin.push(ribBand([[0, 0.86, 0.44], [0, 1.4, 0.44], [0, 2.0, 0.54]], 0.25, { q: qq, k: 0.12, segs: 7, tip: 0.55, head: 0.7, keel: 0, twist: 0, up: [1, 0, 0] }));
  // the palm plates on their stalks, the padded bands over her wrists, the rail under her feet
  for (const s of [-1, 1]) {
    const px = s * PALM.x, py = SEAT + PALM.y - 0.16;                          // (a hand is a box: its grip lies so far over what it rests on)
    if (far) continue;
    bone.push(ribBand([[s * 0.4, 0.26, 0.14], [s * 0.6, 0.5, 0.06], [s * 0.66, 0.84, -0.12], [s * 0.54, py - 0.005, PALM.z - 0.02], [px + s * 0.075, py - 0.018, PALM.z - 0.01]], 0.034, { q: 0.5, tip: 0.8, head: 1.5, up: [0, 0, 1], twist: 0, keel: 0.2 }));
    chitin.push(latheX([[0, 0.012], [0.036, 0.01], [0.043, 0.002], [0, -0.004]], { seg: 9 }).applyMatrix4(M4.makeTranslation(px + s * 0.083, py + 0.004, PALM.z)));
    // a padded band over the wrist: from the stalk's crown over and down on the inner side
    const z = PALM.z - 0.02, y = SEAT + PALM.y;
    sinew.push(ribBand([[px + s * 0.14, y - 0.15, z - 0.02], [px + s * 0.145, y + 0.04, z], [px, y + 0.15, z], [px - s * 0.12, y + 0.06, z], [px - s * 0.125, y - 0.03, z]], 0.026, { q: 0.5, k: 0.3, tip: 0.8, head: 1, twist: 0, up: [0, 0, 1], keel: 0 }));
  }
  if (!far) for (const [z, r] of [[-0.31, 0.032], [-0.415, 0.04]]) bone.push(ribBand([[-0.25, 0.363, z], [0, 0.378, z - 0.015], [0.25, 0.363, z]], r, { q: qq, k: 0.6, tip: 0.8, head: 1, twist: 0, up: [0, 1, 0], keel: 0 }));
  if (!far) for (const s of [-1, 1]) bone.push(ribBand([[s * 0.06, 0.1, -0.55], [s * 0.2, 0.22, -0.5], [s * 0.22, 0.355, -0.41], [s * 0.2, 0.35, -0.28]], 0.024, { q: 0.5, k: 0.7, tip: 0.8, up: [0, 0, 1], twist: 0 }));
  // the claw: three lengths, a knuckle where they meet, dark scales over each, a tendon down the inner side
  const rr = [0.095, 0.08, 0.066];
  for (let i = 0; i < 3; i++) {
    const a = J[i], b = J[i + 1];
    if (i < 2) bone.push(longBone(a, b, { q: far ? 0.3 : 0.42, r: rr[i], ends: 1.75, bow: 0.05, crest: 0.24, seed: k * 7 + i }));
    else bone.push(sweep([a, [(a[0] * 2 + b[0]) / 3, a[1] + 0.2, a[2] - 0.52], [(a[0] + b[0] * 2) / 3, b[1] + 0.09, a[2] - 1.08], b], (t) => 0.082 * Math.pow(1 - t, 0.7) + 0.006, { q: far ? 0.5 : 0.8, radial: 7, segs: 8, cap: true }));
    const mid = (t, dy) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + dy, a[2] + (b[2] - a[2]) * t + (i === 2 ? 0 : 0.03)];
    if (i < 2 && far) chitin.push(sweep([mid(0.15, 0.02), mid(0.5, 0.05), mid(0.85, 0.02)], (t) => rr[i] * (1.7 - 0.35 * t), { q: 1, nseg: 3, radial: 5 }));
    else if (i < 2) chitin.push(carapace([mid(0.2, 0.02), mid(0.5, 0.05), mid(0.82, 0.02)], (t) => rr[i] * (1.5 - 0.35 * t), { q: 0.34, n: 3 - i, keel: 0.4, flare: 0.25 }));
    if (!far || i) chitin.push(boneKnot(a, rr[i] * 1.55, { q: far ? 0.3 : 0.4, seed: k * 5 + i, sx: 0.9 }));
    if (!far && i === 1) sinew.push(tendonWrap([mid(0.02, 0), mid(0.18, 0)], 0, 1, rr[i] * 1.2, { q: 0.3, turns: 1.2, a0: k + i }));
  }
  if (!far) {
    sinew.push(sweep([[0, 1.95, 0.5], [J[1][0], J[1][1] - 0.2, J[1][2] - 0.1], [J[2][0], J[2][1] - 0.2, J[2][2] + 0.06], [J[2][0], J[2][1] - 0.02, J[2][2] - 0.7]], 0.016, { radial: 3, segs: 5 }));
    // the feed: a cord up the outer side into the first knuckle
    chitin.push(sweep([[0.16, 0.04, 0.5], [0.2, 0.7, 0.68], [0.21, 1.5, 0.66], [0.17, 1.9, 0.68], [0.03, 2.1, 0.7]], 0.03, { radial: 4, segs: 5, knot: 0.3 }));
    // a seam of light in the first two knuckles
    for (let i = 1; i < 3; i++) glow.push(sweep([[J[i][0] - 0.075, J[i][1] - 0.05, J[i][2] - 0.09], [J[i][0], J[i][1] - 0.08, J[i][2] - 0.1], [J[i][0] + 0.075, J[i][1] - 0.05, J[i][2] - 0.09]], 0.007, { radial: 3, segs: 9, cap: true }));
  }
  if (!far) {
    const u = UNEVEN[k], set = M4.clone().makeRotationFromEuler(new THREE.Euler(0.12 + u[1], u[0] * 2.4, u[1] * 2)).scale(new THREE.Vector3(1.22, 1.22, 1.22)).setPosition(0.4 * u[0], 1.76, 0.8);
    bone.push(skullGeo().applyMatrix4(set)); chitin.push(skullDark().applyMatrix4(set));
    // the cord, from rib to rib across the back, and the tags: a scratch in each where a name was
    const n = BEFORE[k], cord = (t) => [-0.25 + 0.5 * t, 1.42 - 0.24 * t * (1 - t) + 0.06 * u[0] * t, 0.735 + 0.12 * t * (1 - t)];
    sinew.push(sweep([[-0.3, 1.45, 0.52], cord(0), cord(0.5), cord(1), [0.3, 1.45, 0.52]], 0.007, { radial: 3, segs: 7 }));
    for (let i = 0; i < n; i++) {
      const c = cord((i + 1) / (n + 1)), l = 0.1 + 0.018 * ((i * 3 + k) % 4), a = 0.1 * (((i * 5 + k) % 5) - 2), T = new THREE.Matrix4().makeRotationZ(a).setPosition(c[0], c[1], c[2] + 0.008);
      bone.push(skin([0.006, -0.006].map((z) => [[-0.026, -l], [0.026, -l + 0.008], [0.024, 0.008], [-0.022, 0.01]].map(([x, y]) => [x, y, z]))).applyMatrix4(T));
      chitin.push(flat([[[-0.013, -0.03, 0.0075], [-0.009, -0.03, 0.0075], [0.013, -l + 0.02, 0.0075], [0.008, -l + 0.018, 0.0075]], [[0.004, -0.028, 0.0075], [0.008, -0.028, 0.0075], [-0.006, -l * 0.62, 0.0075], [-0.011, -l * 0.62, 0.0075]]]
        .map((q4) => (i % 3 ? q4 : q4.map(([x, y, z]) => [-x, y, z]).reverse()))).applyMatrix4(T));
    }
  }
  // the bud her net hangs from: a dark cap on a bent rib out of the first length
  const jm = [J[0][0] + (J[1][0] - J[0][0]) * 0.72, J[0][1] + (J[1][1] - J[0][1]) * 0.72, J[0][2] + (J[1][2] - J[0][2]) * 0.72];
  if (!far) bone.push(ribBand([jm, [0, 2.82, 0.2], [BUD[0], BUD[1] + 0.07, BUD[2]]], 0.026, { q: far ? 0.3 : 0.5, tip: 0.8, up: [1, 0, 0] }));
  if (!far) chitin.push(latheX([[0, 0.09], [0.035, 0.07], [0.055, 0.02], [0.06, -0.015], [0.03, -0.006], [0, -0.002]], { seg: 10 }).applyMatrix4(M4.makeTranslation(BUD[0], BUD[1], BUD[2])));
}

const HAIR = new THREE.Vector3(0, 8.85, 0.2);               // the crown of her hair in her head joint's frame (skin pixels)

// 1: it runs; 0: hooded, or no power (pwK and glowK never fall under a quarter by themselves)
function liveOf(dev) { return dev.st.on === false || dev.st.on === 0 ? 0 : dev.pw >= 0.2 ? 1 : dev.pw * 5; }
// its lights: a quarter when it is hooded, out when there is no power at all
function litOf(dev, on) { return dev.glowK * (0.25 + 0.75 * on) * (dev.pw < 0.05 ? dev.pw * 20 : 1); }

// the threads and the nets, near only (a function of its own: V8 inlines the small helpers of a short one, and nothing is made)
function threads(D, dev, v, f, mind, fal) {
  const s = v.s, cfg = dev.cfg, dt = f.dt, on = liveOf(dev), rest = dev.st.pause ? 1 : 0;
  const glow = litOf(dev, on) * (rest ? 0.6 : 1);
  const beads = cfg && Number.isFinite(cfg.beads) ? cfg.beads : 0.6, frost = cfg && Number.isFinite(cfg.nets) ? cfg.nets : 0.5;
  v.thDv.uAmp = 0.25 + 0.6 * beads;
  // (the beads' way summed up here: they stand when the ring does, and never jump)
  s.bead = (s.bead + 0.22 * dt * on * (rest ? 0.3 : 1)) % 0.24; v.thDv.uSpeed = s.bead / Math.max(0.01, f.t % 3600);
  v.thDv.uI += glowStep((0.62 * glow) - v.thDv.uI);
  v.thDv.uInner += glowStep(0.25 * glow - v.thDv.uInner);
  v.netDv.uI += glowStep((0.12 + 0.36 * frost) * glow - v.netDv.uI);
  s.tr += ((fal & 1 ? 1 : 0) - s.tr) * (1 - Math.exp(-dt * 2));
  const liar = Math.floor(f.t / 3.7 + dev.seed) % N, k1 = 1 - Math.exp(-dt * 2.2);
  for (let k = 0; k < N; k++) {
    const bit = (mind >> k) & 1, e = dev.slots[k] || null, m = e ? D._model(e) : null, who = m || (dev.occ[k] !== null && dev.occ[k] !== undefined && dev.occ[k] !== false);
    const hold = e && e.last ? e.last.hold : null, down = who && (hold && hold.nt !== undefined ? hold.nt : bit || rest || on < 0.5) ? 1 : 0;
    v.lit[k] += (bit * (rest ? 0.4 : 1) - v.lit[k]) * k1; v.net[k] += (down - v.net[k]) * k1;
    // a thread: taut and thick where a mind is in it, a slack hair where none is; one that lies trembles
    const L = v.lit[k], sway = 0.05 * Math.sin(f.t * 1.3 + k * 1.7) * (fal & 8 ? 1 : 0.25), tr = k === liar || k === (liar + 2) % N ? s.tr : 0;
    v.a.copy(BUDS[k]); v.a.y -= 0.01;
    v.b.copy(MEETS[k]);
    v.b.x += 0.02 * tr * Math.sin(f.t * 23 + k); v.b.y += 0.025 * tr * Math.sin(f.t * 19 + k * 2);
    v.c.x = 0; v.c.z = 0; v.c.y = 0.3 - 0.24 * L + sway + 0.022 * tr * Math.sin(f.t * 27 + k);        // (the sag rides on `up`: a computed number passed is a number made)
    if (L > 0.5) v.th.set(k, v.a, v.b, 1, 0.012, v.c); else v.th.set(k, v.a, v.b, 1, 0.005, v.c);
    // the net: her crown stands on her hair and turns with her head; lifted, or with nobody there, it hangs under the bud
    const d = v.net[k] * (who ? 1 : 0), top = D._toWorld(dev, v.c.copy(BUDS[k])), el = v.m.elements, B = v.rest, o = k * 6;
    if (m) { m.j.head.localToWorld(v.a.copy(HAIR)); D._raise(m, 0.36); }
    else {                                                   // (a figure of the crowd: the top of her hair from her height, tile.lk)
      const lk = dev.lk[k];
      if (typeof lk === 'string' && lk !== v.lk[k]) { v.lk[k] = lk; const h = +lk.split(':')[9]; v.tall[k] = h >= 140 && h <= 200 ? h / 100 : 1.65; }
      v.a.copy(BUDS[k]); v.a.y = 0.706 + 0.671 * v.tall[k]; D._toWorld(dev, v.a);
    }
    // its own axes at rest (the throne's), then hers
    el[0] = B[o] * dev.cos + B[o + 2] * dev.sin; el[1] = 0; el[2] = B[o + 2] * dev.cos - B[o] * dev.sin;
    el[8] = B[o + 3] * dev.cos + B[o + 5] * dev.sin; el[9] = 0; el[10] = B[o + 5] * dev.cos - B[o + 3] * dev.sin;
    if (m) {
      const h = m.j.head.matrixWorld.elements, i0 = d / (Math.sqrt(h[0] * h[0] + h[1] * h[1] + h[2] * h[2]) || 1), i2 = d / (Math.sqrt(h[8] * h[8] + h[9] * h[9] + h[10] * h[10]) || 1), r = 1 - d;
      el[0] = el[0] * r + h[0] * i0; el[1] = h[1] * i0; el[2] = el[2] * r + h[2] * i0;
      el[8] = el[8] * r + h[8] * i2; el[9] = h[9] * i2; el[10] = el[10] * r + h[10] * i2;
    }
    el[4] = el[9] * el[2] - el[10] * el[1]; el[5] = el[10] * el[0] - el[8] * el[2]; el[6] = el[8] * el[1] - el[9] * el[0];
    el[3] = el[7] = el[11] = 0; el[15] = 1;
    el[12] = top.x + (v.a.x - top.x) * d; el[13] = top.y - 0.3 + (v.a.y - top.y + 0.3) * d; el[14] = top.z + (v.a.z - top.z) * d;
    v.crowns.setMatrixAt(k, v.m);
    // the filaments: from the posts' tips up to the bud
    el[12] += el[4] * CROWN_H; el[13] += el[5] * CROWN_H; el[14] += el[6] * CROWN_H;
    el[4] = top.x - el[12]; el[5] = top.y - el[13]; el[6] = top.z - el[14];
    v.nets.setMatrixAt(k, v.m);
  }
  v.crowns.instanceMatrix.needsUpdate = true;
  v.th.commit();
  v.nets.instanceMatrix.needsUpdate = true;
}

// one scute: v.q holds its root (0..2), its breadth's direction (3..5), its length's (6..8), and the three scales (9..11)
function scute(v, i) {
  const q = v.q, el = v.m.elements, w = q[9], l = q[10], t = q[11];
  el[0] = q[3] * w; el[1] = q[4] * w; el[2] = q[5] * w; el[3] = 0;
  el[4] = q[6] * l; el[5] = q[7] * l; el[6] = q[8] * l; el[7] = 0;
  el[8] = (q[4] * q[8] - q[5] * q[7]) * t; el[9] = (q[5] * q[6] - q[3] * q[8]) * t; el[10] = (q[3] * q[7] - q[4] * q[6]) * t; el[11] = 0;
  el[12] = q[0]; el[13] = q[1]; el[14] = q[2]; el[15] = 1;
  v.scutes.setMatrixAt(i, v.m);
}

// what hinges and what rides: the hood's six blades, the hatch, the two jaws; the nine slates
function scutes(dev, v, f, run, fal) {
  const s = v.s, q = v.q, dt = f.dt, out = dev.st.slates | 0;
  // the hood comes down by its own weight and is lifted slowly; without power it stays as it is
  const hood = dev.st.on === false || dev.st.on === 0 ? 1 : 0;
  s.hood += (hood - s.hood) * (1 - Math.exp(-dt * (hood ? 3 : 1.2)));
  const a = FOLDED + (DOWN - FOLDED) * s.hood, sa = Math.sin(a), ca = Math.cos(a);
  for (let k = 0; k < N; k++) {
    const o = k * 6, B = v.rest, T = v.tips;                 // (the claw's own breadth, and outward)
    q[0] = T[k * 3]; q[1] = T[k * 3 + 1]; q[2] = T[k * 3 + 2];
    q[3] = B[o]; q[4] = 0; q[5] = B[o + 2];
    q[6] = B[o + 3] * sa; q[7] = -ca; q[8] = B[o + 5] * sa;
    q[9] = BLADE * (0.4 + 0.95 * s.hood); q[10] = BLADE; q[11] = BLADE;      // (folded it is furled, a third as broad)
    scute(v, k);
  }
  // the hatch over the falsifier's housing, hinged at its outer edge
  s.open += ((fal & 4 ? 1 : 0) - s.open) * (1 - Math.exp(-dt * 5));
  const h = 1.75 * s.open, r2 = Math.SQRT1_2;
  q[0] = HOUSE[0] - 0.27 * r2; q[1] = 0.75; q[2] = HOUSE[1] + 0.27 * r2;
  q[3] = r2; q[4] = 0; q[5] = r2; q[6] = Math.cos(h) * r2; q[7] = Math.sin(h); q[8] = -Math.cos(h) * r2;
  q[9] = 0.78; q[10] = 0.58; q[11] = 0.5;
  scute(v, 6);
  // the slates: each rides to its place at one pace, slowly through the jaws, and none passes another
  let near = 0;
  for (let i = 0; i < SLATES; i++) {
    const want = i < out ? S_RACK(i) : S_MAG(i), P = v.sl;
    if (v.fresh) P[i] = want;
    else if (P[i] !== want) {
      const g = P[i] - S_JAW, by = (g > -0.12 && g < 0.12 ? 0.3 : 1) * RIDE * run * dt;
      if (P[i] < want) P[i] = Math.min(want, P[i] + by); else P[i] = Math.max(want, P[i] - by);
      if (g > -0.22 && g < 0.22) near = 1;
    }
    const u = Math.min(0.99999, Math.max(0, P[i] / WAY_L)) * (WAY_N - 1), j = u | 0, w = u - j, e = j * 3;
    q[0] = WAY_P[e] + (WAY_P[e + 3] - WAY_P[e]) * w; q[1] = 0.012 + WAY_P[e + 1] + (WAY_P[e + 4] - WAY_P[e + 1]) * w; q[2] = WAY_P[e + 2] + (WAY_P[e + 5] - WAY_P[e + 2]) * w;
    const el = v.m.elements, lit = c01((P[i] - S_JAW + 0.1) / 0.2);
    el[0] = 1; el[1] = el[2] = el[3] = el[4] = el[7] = el[8] = el[11] = 0; el[5] = el[10] = 0.9962; el[6] = 0.0872; el[9] = -0.0872; el[15] = 1;      // (leaning a little on the next)
    el[12] = q[0]; el[13] = q[1]; el[14] = q[2];
    v.slates.setMatrixAt(i, v.m);
    // blank it is dull bone; what the jaws press into it glows in the ball's own colour
    v.tint.copy(BLANK).lerp(v.gold, lit); v.slates.setColorAt(i, v.tint);
  }
  v.fresh = false;
  v.slates.instanceMatrix.needsUpdate = true; v.slates.instanceColor.needsUpdate = true;
  v.slDv.uI += glowStep(0.55 * litOf(dev, liveOf(dev)) - v.slDv.uI);
  // the jaws: shut over the way, apart while a slate goes through
  s.jaw += (near - s.jaw) * (1 - Math.exp(-dt * 7 * run));
  const b = 0.85 - 1.15 * s.jaw, sb = Math.sin(b), cb = Math.cos(b);
  for (let k = 0; k < 2; k++) {
    const x = k ? 1 : -1;
    q[0] = JAW[0] + 0.19 * x; q[1] = JAW[1]; q[2] = JAW[2] + 0.02 * x;
    q[3] = cb; q[4] = sb * x; q[5] = 0; q[6] = -sb * x; q[7] = cb; q[8] = 0;
    q[9] = 0.34; q[10] = 0.36; q[11] = 0.5;
    scute(v, 7 + k);
  }
  v.scutes.instanceMatrix.needsUpdate = true;
}

const KIND = {
  ownGlow: true,
  tier: 'hero', at: [0, 2.2, 0], far: true, batch: false,
  origin: [0, SEAT, 0],                                       // (g.ax lies in the seats' middle: y 0 is the floor under it)
  seats: ringSeats(N, R, SEAT, 0), pose: 'lattice',
  standin: { on: 'engaged', off: 'watch', night: 'doze', mix: [['talk', 0.15], ['sag', 0.1]] },
  demo: { st: { sum: 0.55, cons: 0.85, cnt: 3, mind: 63, pause: 0, fal: 0, slates: 3, clue: { rings: [2, 4, 1] } },
    st2: { sum: 0.9, cons: 0.4, cnt: 4, mind: 47, pause: 0, fal: 5, slates: 7, clue: { rings: [2, 4, 1] } }, occ: 6 },
  reads: ['on', 'sum', 'cons', 'cnt', 'mind', 'pause', 'fal', 'slates', 'clue'],
  budget: { draws: 14, drawsFar: 4, tris: 30000 },
  view: [1.9, 9.2, 0.1, 0.5, 2.4], detail: [0, 2.1, -2.3, 2.7, 0.55, 0.04], cam: [10, 2.6, -0.06],
  beacons: [[0, BALL_Y, 0, 1.8, GOLD, (d) => (d.st.on === false ? 0.12 : 0.45 + 0.5 * c01(d.st.cons)) * d.glowK]],
  // where a unit's hands go (the anchor throne is slot 3, its back to the door side): never on a woman, always behind a throne
  // or at the root
  pick: [[-0.95, 0, -0.95, 0.95, 1.1, 0.95], [-0.8, 2.3, -0.8, 0.8, 3.9, 0.8]].concat(ringSeats(N, R + 0.15, 0, 0).map(([x, , z]) => [x - 0.6, 0, z - 0.6, x + 0.6, 2.2, z + 0.6])),
  service: { restart: ['tap', [-0.3, 1.45, 3.5]], relay: ['tend', [-0.2, 1.8, 3.52]], read: ['read', [1.02, 1.15, 3.45], null], _: ['tend', [-0.3, 1.3, 3.5]] },
  // where the finished slates stand and where the blank ones wait
  out: RACK, in: [0.44, 0.7, -0.15],
  sound: { r: 16, fn: 'lattice' },

  parts(q) {
    const far = q < 0.7, out = { bone: [], chitin: [], sinew: [], glow: [] };
    for (let k = 0; k < N; k++) {
      const own = { bone: [], chitin: [], sinew: [], glow: [] };
      throne(k, q, own);
      for (const m in own) for (const g of own[m]) if (g) out[m].push(g.applyMatrix4(PLACES[k]));
    }
    // the root: a low knuckled boss the six ribs grow from, with the falsifier's housing in its crown
    out.chitin.push(flute(latheX([[0.84, 0], [0.7, 0.14], [0.64, 0.36], [0.52, 0.5], [0.3, 0.57], [0.0, 0.59]], { q: 1, seg: far ? 12 : 20 }), far ? 6 : 10, 0.14), flute(latheX([[0.58, 0], [0.48, 0.2], [0.47, 0.6], [0.4, 0.68], [0.24, 0.7], [0.22, 0.735], [0, 0.735]], { q: 1, seg: far ? 8 : 18 }), far ? 4 : 9, 0.3).applyMatrix4(M4.makeTranslation(HOUSE[0], 0, HOUSE[1])));
    for (let k = 0; k < N; k++) { const f = (k + 0.5) * TAU / N; const n = Math.sin(f), c = -Math.cos(f), h = 1 + 0.08 * ((k * 5) % 3); out.bone.push(ribBand([[0.92 * n * h, 0.0, 0.92 * c * h], [0.72 * n, 0.24, 0.72 * c], [0.56 * n, 0.52, 0.56 * c], [0.2 * n, 0.64 * h, 0.2 * c]], 0.06, { q: far ? 0.3 : 0.6, segs: 9, tip: 0.3, up: [c, 0, -n], keelSide: k % 2 ? 1 : -1 })); }
    // ribs that grip the housing, no two alike
    if (!far) for (let i = 0; i < 6; i++) { const a = i * TAU / 6 + 0.3, n = Math.sin(a), c = Math.cos(a), u = 1 + 0.12 * ((i * 2) % 3); out.bone.push(ribBand([[HOUSE[0] + 0.6 * n, 0.03, HOUSE[1] + 0.6 * c], [HOUSE[0] + 0.53 * n, 0.34, HOUSE[1] + 0.53 * c], [HOUSE[0] + 0.47 * n, 0.66 * u, HOUSE[1] + 0.47 * c], [HOUSE[0] + 0.3 * n, 0.745, HOUSE[1] + 0.3 * c]], 0.045, { q: 0.45, segs: 7, tip: 0.3, up: [c, 0, -n], twist: 0 })); }
    // the slates' way: two rails of bone from the root out to the rack by the door, on clawed legs; at its end they hook up
    const side = (x) => WAY.slice(far ? 2 : 0).map((p, i, A) => [p[0] + x, p[1] - (i ? 0.012 : 0.05), p[2]]).concat([[RACK[0] + x * 1.5, 1.09, 3.74]]);
    for (const x of [-0.062, 0.062]) out.bone.push(sweep(side(x), 0.014, { q: 1, radial: far ? 3 : 4, nseg: far ? 6 : 16, cap: true }));
    out.chitin.push(rootFlare([RACK[0], 0, RACK[2]], [0, 1, 0], 0.07, { q: far ? 0.3 : 0.5, seed: 31, spread: 2.4, h: 0.3, roots: 4 }));
    out.bone.push(ribBand([[RACK[0], 0.04, RACK[2]], [RACK[0] + 0.05, 0.5, RACK[2] - 0.05], [RACK[0], 0.93, RACK[2]]], 0.06, { q: far ? 0.3 : 0.5, tip: 0.8, head: 1.1, segs: 6, up: [1, 0, 0] }));
    if (!far) {
      for (const [x, y, z] of [[0.86, 0.43, 1.45], [1.07, 0.5, 2.2]]) for (const s of [-1, 1]) out.bone.push(ribBand([[x + s * 0.03, y - 0.03, z], [x + s * 0.13, y * 0.7, z + 0.02], [x + s * 0.2, 0, z + 0.05]], 0.026, { q: 0.4, segs: 7, tip: 0.35, up: [0, 0, 1], twist: 0 }));
      // the rack's cheeks, that keep nine slates standing, and what grips the magazine to the root
      for (const s of [-1, 1]) out.bone.push(ribBand([[RACK[0] + s * 0.03, 0.8, 3.3], [RACK[0] + s * 0.15, 0.93, 3.22], [RACK[0] + s * 0.165, 1.08, 3.0], [RACK[0] + s * 0.15, 1.12, 2.86]], 0.026, { q: 0.5, segs: 9, tip: 0.3, up: [1, 0, 0], twist: 0 }),
        ribBand([[RACK[0] + s * 0.03, 0.8, 3.3], [RACK[0] + s * 0.15, 0.93, 3.4], [RACK[0] + s * 0.165, 1.08, 3.6], [RACK[0] + s * 0.13, 1.14, 3.72]], 0.026, { q: 0.5, segs: 9, tip: 0.3, up: [1, 0, 0], twist: 0 }),
        ribBand([[0.44 + s * 0.12, 0.44, -0.6], [0.44 + s * 0.17, 0.62, -0.4], [0.44 + s * 0.17, 0.66, 0.05], [0.45 + s * 0.2, 0.5, 0.4]], 0.03, { q: 0.5, segs: 8, tip: 0.8, up: [1, 0, 0], twist: 0 }));
    }
    // the kernel in the middle of the ball, held taut by the six threads
    out.chitin.push(boneKnot([0, BALL_Y, 0], 0.15, { q: far ? 0.3 : 0.7, seed: 77 }));
    const base = { bone: out.bone, chitin: out.chitin, sinew: out.sinew };
    if (!far) base.glow = out.glow;
    if (far) { base.chitin = base.chitin.concat(base.sinew); delete base.sinew; }
    return { base };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.gold = new THREE.Color(GOLD); v.script = new THREE.Color(SCRIPT); v.cfgA = null; v.cfgB = null;
    // the ball: three shells of script, one inside the other
    v.ball = new THREE.Group(); v.ball.position.set(0, BALL_Y, 0); v.grp.add(v.ball);
    const band = (uCells, uSeed) => ({ uColor: v.gold, uI: 0.01, uScroll: 0, uCells, uTw: 0.12, uSeed: dev.seed % 11 + uSeed });
    v.dvA = band(26, 0); v.dvB = band(24, 3); v.dvC = band(14, 5);
    v.shA = D._mesh(S.g.latticeOuter, S.m.glyph, v.dvA, v.ball); D._farGeo(v, v.shA, S.g.latticeOuterFar);
    v.shB = D._mesh(S.g.latticeMid, S.m.glyph, v.dvB, v.ball); D._farGeo(v, v.shB, S.g.latticeMidFar);
    v.inner = new THREE.Group(); v.inner.position.copy(v.ball.position); near.add(v.inner);
    v.shC = D._mesh(S.g.latticeInner, S.m.glyph, v.dvC, v.inner);
    // the floor's script, over which a finished sum swells
    v.dvF = { uColor: v.script, uI: 0.01, uScroll: 0, uCells: 78, uTw: 0.05, uSeed: dev.seed % 13 };
    D._mesh(S.g.latticeFloor, S.m.glyph, v.dvF, near);
    // the housing's clue, under its hatch: one glyph of three zones, the same all round
    v.dvQ = { uColor: v.gold, uI: 0.01, uScroll: 0, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.dvQ, v.word);
    v.clue = D._mesh(S.g.latticeClue, S.m.glyph, v.dvQ, near); v.clue.position.set(HOUSE[0], 0.87, HOUSE[1]);
    // webs between the claws, breathing once in ten seconds
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: new THREE.Color(0.15, 0.115, 0.11), uAlpha: 0.6, uVeinC: new THREE.Color(0.34, 0.12, 0.1), uVein: 0.7, uInnerC: v.gold, uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0.02, uK: 1.5 });
    D._mesh(S.g.latticeWeb, S.m.mv('membF', 'BREATHE'), v.webDv, near).renderOrder = 9;
    // the threads from the buds to the ball, and the nets on their hair (world space, near only)
    v.thDv = { uColor: v.gold, uI: 0.01, uSpeed: 0, uSpacing: 0.24, uWidth: 0.035, uAmp: 0.6, uInner: 0.25 };
    v.th = D._flex(N, 10, 4, S.m.vein, v.thDv, near);
    v.netDv = { uColor: v.gold, uI: 0.01 };
    v.nets = D._inst(S.g.latticeNet, S.m.glow, v.netDv, N, v.att);
    v.crowns = D._inst(S.g.latticeCrown, S.m.chitin, dev.u, N, v.att);
    v.scutes = D._inst(S.g.latticeScute, S.m.chitin, dev.u, 9, near);
    v.slDv = { uLL: dev.u.uLL, uColor: new THREE.Color(1, 1, 1), uI: 0.01 };
    v.slates = D._inst(S.g.latticeSlate, S.m.cryst, v.slDv, SLATES, near, true); v.tint = new THREE.Color();
    v.q = new Float64Array(12); v.sl = new Float32Array(SLATES); v.fresh = true;
    // each throne's own axes in the ring's frame (its breadth, its back), and its claw's point
    v.rest = new Float32Array(N * 6); v.tips = new Float32Array(N * 3);
    for (let k = 0; k < N; k++) { const e = PLACES[k].elements, p = at(k, joint(k, 3)); v.rest.set([e[0], e[1], e[2], e[8], e[9], e[10]], k * 6); v.tips.set([p[0] + 0.1 * e[8], p[1] - 0.045, p[2] + 0.1 * e[10]], k * 3); }
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.m = new THREE.Matrix4();
    v.s = { wA: 0.01, wB: 0.01, halt: 0.01, swell: 0.01, up: 0.01, open: 0.01, on: 0.01, tr: 0.01, gi: 0.11, fn: 0.5, hood: 0.01, jaw: 0.01, shut: 0.01, wC: 0.01, bead: 0.01 };
    v.net = new Float32Array(N).fill(0.01);                 // how far each net is let down (1: on her hair)
    v.lit = new Float32Array(N).fill(0.01);
    v.lk = new Array(N).fill(''); v.tall = new Float64Array(N).fill(1.65);
    v.cnt = -1; v.toneN = 0; v.toned = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, on = liveOf(dev), run = on * dev.pwK, cfg = dev.cfg;
    const mind = st.mind | 0, fal = st.fal | 0, rest = st.pause ? 1 : 0, cons = c01(st.cons), sum = c01(st.sum);
    // the looks of its own
    if (cfg && cfg.sphere !== v.cfgA) { v.cfgA = cfg.sphere; v.gold.set(HEX.test(cfg.sphere) ? cfg.sphere : GOLD); }
    if (cfg && cfg.script !== v.cfgB) { v.cfgB = cfg.script; v.script.set(HEX.test(cfg.script) ? cfg.script : SCRIPT); }
    // a sum agreed: the shells stand still for a breath, and the light goes out over the floor
    const cnt = st.cnt | 0;
    if (v.cnt < 0) v.cnt = cnt;
    if (cnt !== v.cnt) { v.cnt = cnt; s.halt = 2.4; s.up = 0.5; v.toneN++; }
    if (s.up > 0.011) { s.up -= dt; s.swell += (1 - s.swell) * (1 - Math.exp(-dt * 5)); if (s.up < 0.01) s.up = 0.01; } else s.swell *= Math.exp(-dt * 1.6);
    if (s.halt > 0.011) s.halt = Math.max(0.01, s.halt - dt);
    s.on += (run - s.on) * (1 - Math.exp(-dt * 1.4));
    // the turning: heavy, and in both directions
    const busy = mind ? 1 : 0.12, want = s.halt > 0.011 ? 0 : (rest ? 0.1 : 0.3 + 1.2 * sum) * busy * run;
    s.wA += (want - s.wA) * (1 - Math.exp(-dt * (s.halt > 0.011 ? 4 : 1.1)));
    v.shA.rotation.y = (v.shA.rotation.y + s.wA * dt) % TAU;
    // (a lie going round: the middle shell catches and goes on; the three close into one ball for two seconds when they agree)
    const hitch = fal & 1 ? (Math.sin(f.t * 1.9 + dev.seed * 3) > 0.5 ? -0.35 : 1.25) : 1;
    s.wC += (s.wA * 0.72 * hitch - s.wC) * (1 - Math.exp(-dt * 5));
    v.shB.rotation.y = (v.shB.rotation.y - s.wC * dt) % TAU;
    s.shut += ((s.halt > 0.4 ? 1 : 0) - s.shut) * (1 - Math.exp(-dt * 4));
    v.shA.scale.setScalar(1 - 0.17 * s.shut); v.shB.scale.setScalar(1 + 0.08 * s.shut);
    const slip = fal & 2 ? (Math.sin(f.t * 2.3 + dev.seed) > 0.4 ? -0.6 : 1.5) : 1;
    s.wB += (s.wA * 1.4 * slip - s.wB) * (1 - Math.exp(-dt * 3));
    v.shC.scale.setScalar(1 + 0.7 * s.shut);
    v.shC.rotation.y = (v.shC.rotation.y + s.wB * dt) % TAU;
    // the light: agreement
    const glow = litOf(dev, on) * (rest ? 0.6 : 1), I = (0.5 + 0.6 * cons + 0.15 * s.swell) * glow;
    v.dvA.uI += glowStep(I - v.dvA.uI);
    v.gdv.uI += glowStep(0.8 * glow - v.gdv.uI);
    v.dvB.uI += glowStep(0.7 * I - v.dvB.uI);
    pulseStep(dev, 0.1, f);
    if (!f.full) return;
    // (hooded or dark, the seams in its hide go down too. The manager eases the same light: after a gap - broken, far off - it is
    // taken as the manager left it, so that no step adds to another)
    if (D.frameN - s.fn > 1.5) s.gi = dev.u.uGlowI;
    else { const gd = (0.1 + 0.3 * on) * dev.glowK - s.gi; s.gi += gd > 0.18 ? 0.18 : gd < -0.18 ? -0.18 : gd; dev.u.uGlowI = s.gi; }
    s.fn = D.frameN;
    // (while the housing stands open the inner ring of script is out of the ball: it is what turns in the housing)
    v.dvC.uI += glowStep((s.open > 0.03 ? 0 : (0.35 + 0.65 * cons) * glow) - v.dvC.uI); v.shC.visible = v.dvC.uI > 0.02 || s.open <= 0.03;
    v.dvF.uI += glowStep((0.26 + 0.62 * s.swell) * glow - v.dvF.uI);
    v.dvF.uScroll = (v.dvF.uScroll + 0.02 * s.wA * dt) % 1;
    v.webDv.uPh = dev.ph; v.webDv.uAmp = 0.004 + 0.038 * s.on;
    v.webDv.uInner += glowStep(0.22 * glow - v.webDv.uInner);
    // the housing
    scutes(dev, v, f, run, fal);
    v.clue.visible = !v.shC.visible;
    const cl = st.clue ? st.clue[LOCK] : null;
    if (Array.isArray(cl)) { const w = (cl[0] | 0) * 36 + (cl[1] | 0) * 6 + (cl[2] | 0); if (w !== v.word[0]) { v.word[0] = w; setWord(v.dvQ, v.word); } }
    v.dvQ.uI += glowStep((s.open > 0.6 ? 0.9 * Math.max(0.4, glow) : 0) - v.dvQ.uI);
    threads(D, dev, v, f, mind, fal);
  },
};
const HEX = /^#[0-9a-f]{6}$/i;
export default KIND;

// ---- its voice: a whispering of many mouths with no word in it (breaths of noise, a syllable each), and one glassy note when
// the six agree.  Its own two looks: `whisp` and `glass`
const MOUTHS = [640, 980, 1420, 2150, 2900];
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis, cfg = dev.cfg || {};
  if (!dev.snd) {                                             // (under it all a glass drone, hardly there: two notes that beat)
    const gain = c.createGain(), a = c.createOscillator(), b = c.createOscillator();
    gain.gain.value = 0; a.frequency.value = 329.6; b.frequency.value = 330.3; a.connect(gain); b.connect(gain); gain.connect(au.master); a.start(); b.start();
    dev.snd = { gain, nodes: [a, b, gain], due: 0 };
  }
  const st = dev.st, minds = v ? (v.lit[0] + v.lit[1] + v.lit[2] + v.lit[3] + v.lit[4] + v.lit[5]) / N : 0, wh = Number.isFinite(cfg.whisp) ? cfg.whisp : 0.6;
  const quiet = st.pause ? 0.3 : 1, vol = au.vol.effects;
  dev.snd.gain.gain.setTargetAtTime(0.008 * k * minds * quiet, c.currentTime, 0.6);
  // a syllable: a breath of noise through one of five mouths' shapes; never two alike, never a word
  dev.snd.due -= f.dt;
  if (dev.snd.due <= 0 && minds > 0.05) {
    dev.snd.due = 0.09 + 0.26 * Math.random();
    if (vol > 0.01) au._burst(MOUTHS[Math.floor(Math.random() * 5)] * (0.9 + 0.2 * Math.random()), 0.09 + 0.16 * Math.random(), 0.05 * k * wh * (0.4 + 0.6 * minds) * quiet * (st.fal & 8 ? 1.5 : 1) / vol, 5);
  }
  if (v && v.toned !== v.toneN) {
    v.toned = v.toneN;
    const e = au.vol.effects, g = (Number.isFinite(cfg.glass) ? cfg.glass : 0.6) * 0.09 * k;
    if (e > 0.01) { au._tone(1318, 2.2, g / e, 'sine', 0); au._tone(1977, 1.6, 0.4 * g / e, 'sine', 0); }
  }
}

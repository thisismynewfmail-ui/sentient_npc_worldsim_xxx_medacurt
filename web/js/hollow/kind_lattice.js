// The Reckoning Lattice (WP-D6.1; CLIENT 6.21): a crown of six claws grown out of one root in the vault's floor.  Six ribs run out
// from the root along the floor; each rises behind a woman, is the back of her throne, and goes on over her in three jointed
// lengths to a point that leans in toward the middle, where a ball of script turns with nothing holding it but the six points.
//
// WHAT EACH PART SHOWS: the ball's light - how far the six agree (st.cons); its turning - the sum under way (st.sum), slow when
// the ring rests (st.pause), its shells standing still for a breath when a sum is agreed (st.cnt), and the swell of light that
// then goes out over the floor's script; a thread and its net - whose mind is counting (st.mind); a thread that trembles - a lie
// going round (st.fal 1), all six swaying - a number being passed on (8), an inner shell running out of step - a false sum let
// in (2); the lid on the root - the falsifier's housing open (4), and under it the lock's clue (st.clue.rings).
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
const UNEVEN = [[0, 0], [0.07, -0.05], [-0.05, 0.06], [0.04, 0.05], [-0.08, -0.02], [0.05, -0.07]]; // no two claws alike: [sideways, up], m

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
function shell(r, h, lats, cells, rx, rz, q = 1) {
  const list = lats.map((a) => { const g = glyphBand(r * Math.cos(a), h, { seg: 28, cells: Math.max(6, Math.round(cells * Math.cos(a))), q }); g.translate(0, r * Math.sin(a), 0); return g; });
  const g = mergeX(list);
  g.applyMatrix4(M4.makeRotationFromEuler(new THREE.Euler(rx, 0, rz)));
  return g;
}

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
  // a net, one unit tall: twelve filaments from the bud (y 1) down onto the crown of her hair (y 0).  Those toward her face
  // (-z) stop on the crown; the others lie over its edge
  const paths = [];
  for (let i = 0; i < 12; i++) {
    const a = (i + 0.5) / 12 * TAU, s = Math.sin(a), c = Math.cos(a), front = c < -0.5, r = front ? 0.13 : 0.2 + 0.012 * (i % 3);
    paths.push([[0.008 * s, 1, 0.008 * c], [0.035 * s, 0.62 - 0.05 * (i % 3), 0.035 * c], [0.1 * s, 0.2 + 0.04 * (i % 2), 0.1 * c], [r * 0.8 * s, 0.02, r * 0.8 * c], [r * s, front ? 0.01 : -0.07, r * c]]);
  }
  g.latticeNet = filaments(paths, { w: 0.0034, q: 0.45 });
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
    bone.push(vertebralArch(SPINE.slice(1), { q: 0.3, pitch: 0.36, scale: (t) => 1.3 - 0.35 * t, vert: { r: 0.075, h: 0.14, proc: 0.14, trans: 0.09 }, back: [0, 0, 1] }));
    chitin.push(sweep(SPINE, 0.06, { radial: 6, segs: 5 }));
  }
  chitin.push(rootFlare([0, 0, 0.34], [0, 1, 0], 0.13, { q: far ? 0.3 : 0.6, seed: 5 + k, spread: 2.1, h: 0.3, roots: 4 }));
  // the seat: a low dark growth gripped by ribs, a neck of it up to the pan (all of it inside a long skirt or under its hem),
  // a scalloped rim of bone, a hide pad
  chitin.push(sac({ r: [0.42, 0.21, 0.4], sq: [0.4, 0.4], seg: 16, ring: 8, stalk: 0, q: far ? 0.5 : 0.8 }).translate(0, 0.17, 0.18));
  chitin.push(sac({ r: [0.26, 0.16, 0.165], sq: [0.4, 0.4], seg: 14, ring: 7, stalk: 0, q: far ? 0.4 : 0.8 }).translate(0, 0.46, 0.05));
  if (!far) for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) { const z = -0.02 + 0.2 * i; bone.push(ribBand([[sx * 0.36, 0.02, z + 0.12], [sx * 0.47, 0.18, z + 0.06], [sx * 0.4, 0.34, z], [sx * 0.24, 0.42 - 0.03 * i, z - 0.02]], 0.042 - 0.004 * i, { q: 0.55, segs: 9, tip: 0.35, keelSide: sx, up: [0, 0, 1] })); }
  const seat = seatGeo('stool', { h: SEAT, w: 0.5, d: 0.5, q: far ? 0.25 : 0.4 });
  sinew.push(seat.pad.scale(1, 1, 0.7).translate(0, 0, 0.03)); seat.frame.dispose();
  if (!far) bone.push(ribBand([[0.235, 0.59, 0.12], [0.26, 0.6, 0.0], [0.18, 0.595, -0.115], [0, 0.59, -0.125], [-0.18, 0.595, -0.115], [-0.26, 0.6, 0.0], [-0.235, 0.59, 0.12]], 0.032, { q: qq, segs: 12, tip: 1, head: 1, twist: 0, up: [0, 1, 0] }));
  // ribs from the back round behind her, open toward the middle; one of the thrones has a short one, bound with tendon
  const ribs = far ? [0.45] : [0.24, 0.5, 0.78];
  ribs.forEach((t, i) => {
    const y = 0.66 + t * 1.5, z = 0.5 + 0.04 * t, w = (0.42 - 0.1 * t) * (1 + 0.05 * UNEVEN[(k + i) % N][0] * 10);
    for (const s of [-1, 1]) {
      const short = k === 4 && i === 1 && s > 0 ? 0.62 : 1, z1 = 0.33 - 0.03 * (i % 2);
      const path = [[s * 0.03, y, z], [s * w * 0.62, y + 0.05, z + 0.02], [s * w * short, y + 0.02, z1 + (1 - short) * 0.3 + 0.08], [s * w * 0.98 * short, y - 0.05, z1 + (1 - short) * 0.3]];
      bone.push(ribBand(path, 0.036 - 0.006 * t, { q: far ? 0.3 : 0.5, segs: 10, tip: 0.3, keelSide: s, up: [0, 1, 0], aK: i }));
      if (short < 1 && !far) sinew.push(tendonWrap(path, 0.55, 0.95, 0.036, { q: 0.5, turns: 3 }));
    }
  });
  // a dark hide behind her head and back: her face reads against it
  chitin.push(ribBand([[0, 0.86, 0.44], [0, 1.4, 0.44], [0, 2.0, 0.54]], 0.25, { q: qq, k: 0.12, segs: 7, tip: 0.55, head: 0.7, keel: 0, twist: 0, up: [1, 0, 0] }));
  // the palm plates on their stalks, the padded bands over her wrists, the rail under her feet
  for (const s of [-1, 1]) {
    const px = s * PALM.x, py = SEAT + PALM.y - 0.16;                          // (a hand is a box: its grip lies so far over what it rests on)
    if (far) continue;
    bone.push(ribBand([[s * 0.4, 0.26, 0.14], [s * 0.6, 0.5, 0.06], [s * 0.66, 0.84, -0.12], [s * 0.54, py - 0.005, PALM.z - 0.02], [px + s * 0.02, py - 0.018, PALM.z - 0.01]], 0.034, { q: 0.62, tip: 0.8, head: 1.5, up: [0, 0, 1], twist: 0, keel: 0.2 }));
    chitin.push(latheX([[0, 0.012], [0.055, 0.01], [0.075, -0.004], [0.062, -0.022], [0, -0.028]], { seg: 9 }).applyMatrix4(M4.makeTranslation(px, py, PALM.z)));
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
    if (i < 2) bone.push(longBone(a, b, { q: far ? 0.3 : 0.7, r: rr[i], ends: 1.75, bow: 0.05, crest: 0.24, seed: k * 7 + i }));
    else bone.push(sweep([a, [(a[0] * 2 + b[0]) / 3, a[1] + 0.2, a[2] - 0.52], [(a[0] + b[0] * 2) / 3, b[1] + 0.09, a[2] - 1.08], b], (t) => 0.082 * Math.pow(1 - t, 0.7) + 0.006, { q: far ? 0.5 : 0.8, radial: 7, segs: 8, cap: true }));
    const mid = (t, dy) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + dy, a[2] + (b[2] - a[2]) * t + (i === 2 ? 0 : 0.03)];
    if (i < 2 && far) chitin.push(sweep([mid(0.15, 0.02), mid(0.5, 0.05), mid(0.85, 0.02)], (t) => rr[i] * (1.7 - 0.35 * t), { q: 1, nseg: 3, radial: 5 }));
    else if (i < 2) chitin.push(carapace([mid(0.2, 0.02), mid(0.5, 0.05), mid(0.82, 0.02)], (t) => rr[i] * (1.5 - 0.35 * t), { q: 0.4, n: 3 - i, keel: 0.4, flare: 0.25 }));
    if (!far || i) chitin.push(boneKnot(a, rr[i] * 1.55, { q: far ? 0.3 : 0.5, seed: k * 5 + i, sx: 0.9 }));
    if (!far && i) sinew.push(tendonWrap([mid(0.02, 0), mid(0.18, 0)], 0, 1, rr[i] * 1.2, { q: 0.35, turns: 1.5, a0: k + i }));
  }
  if (!far) {
    sinew.push(sweep([[0, 1.95, 0.5], [J[1][0], J[1][1] - 0.2, J[1][2] - 0.1], [J[2][0], J[2][1] - 0.2, J[2][2] + 0.06], [J[2][0], J[2][1] - 0.02, J[2][2] - 0.7]], 0.016, { radial: 4, segs: 6 }));
    // the feed: a cord up the outer side into the first knuckle
    chitin.push(sweep([[0.16, 0.04, 0.5], [0.2, 0.7, 0.68], [0.14, 1.5, 0.72], [0.02, 2.08, 0.72]], 0.03, { radial: 5, segs: 5, knot: 0.3 }));
    // a seam of light in the first two knuckles
    for (let i = 1; i < 3; i++) glow.push(sweep([[J[i][0] - 0.075, J[i][1] - 0.05, J[i][2] - 0.09], [J[i][0], J[i][1] - 0.08, J[i][2] - 0.1], [J[i][0] + 0.075, J[i][1] - 0.05, J[i][2] - 0.09]], 0.007, { radial: 3, segs: 14, cap: true }));
  }
  // the bud her net hangs from: a dark cap on a bent rib out of the first length
  const jm = [J[0][0] + (J[1][0] - J[0][0]) * 0.72, J[0][1] + (J[1][1] - J[0][1]) * 0.72, J[0][2] + (J[1][2] - J[0][2]) * 0.72];
  if (!far) bone.push(ribBand([jm, [0, 2.82, 0.2], [BUD[0], BUD[1] + 0.07, BUD[2]]], 0.026, { q: far ? 0.3 : 0.5, tip: 0.8, up: [1, 0, 0] }));
  if (!far) chitin.push(latheX([[0, 0.09], [0.035, 0.07], [0.055, 0.02], [0.06, -0.015], [0.03, -0.006], [0, -0.002]], { seg: 10 }).applyMatrix4(M4.makeTranslation(BUD[0], BUD[1], BUD[2])));
}

const HAIR = new THREE.Vector3(0, 8.25, 0.2);                // the crown of her hair in her head joint's frame (skin pixels)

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
  v.thDv.uI += glowStep((0.62 * glow) - v.thDv.uI);
  v.thDv.uInner += glowStep(0.25 * glow - v.thDv.uInner);
  v.netDv.uI += glowStep((0.12 + 0.36 * frost) * glow - v.netDv.uI);
  s.tr += ((fal & 1 ? 1 : 0) - s.tr) * (1 - Math.exp(-dt * 2));
  const liar = Math.floor(f.t / 3.7 + dev.seed) % N, k1 = 1 - Math.exp(-dt * 2.2);
  for (let k = 0; k < N; k++) {
    const bit = (mind >> k) & 1, e = f.occ[k] || null, m = e ? D._model(e) : null, who = m || (dev.occ[k] !== null && dev.occ[k] !== undefined && dev.occ[k] !== false);
    const hold = e && e.last ? e.last.hold : null, down = who && (hold && hold.nt !== undefined ? hold.nt : bit || rest || on < 0.5) ? 1 : 0;
    v.lit[k] += (bit * (rest ? 0.4 : 1) - v.lit[k]) * k1; v.net[k] += (down - v.net[k]) * k1;
    // a thread: taut and thick where a mind is in it, a slack hair where none is; one that lies trembles
    const L = v.lit[k], sway = 0.05 * Math.sin(f.t * 1.3 + k * 1.7) * (fal & 8 ? 1 : 0.25), tr = k === liar || k === (liar + 2) % N ? s.tr : 0;
    v.a.copy(BUDS[k]); v.a.y -= 0.01;
    v.b.copy(MEETS[k]);
    v.b.x += 0.02 * tr * Math.sin(f.t * 23 + k); v.b.y += 0.025 * tr * Math.sin(f.t * 19 + k * 2);
    v.c.x = 0; v.c.z = 0; v.c.y = 0.3 - 0.24 * L + sway + 0.022 * tr * Math.sin(f.t * 27 + k);        // (the sag rides on `up`: a computed number passed is a number made)
    if (L > 0.5) v.th.set(k, v.a, v.b, 1, 0.012, v.c); else v.th.set(k, v.a, v.b, 1, 0.005, v.c);
    // the net: from the bud to the crown of her hair wherever her head is; drawn up under the bud when it is lifted
    const top = D._toWorld(dev, v.c.copy(BUDS[k]));
    if (m) { m.j.head.localToWorld(v.a.copy(HAIR)); D._raise(m, 0.36); }
    else { v.a.copy(BUDS[k]); v.a.y = SEAT + 1.17; D._toWorld(dev, v.a); }
    const d = v.net[k] * (who ? 1 : 0.4), y = top.y - 0.12 + (v.a.y - top.y + 0.12) * d;
    const x = top.x + (v.a.x - top.x) * d, z = top.z + (v.a.z - top.z) * d, wide = 0.35 + 0.65 * d, el = v.m.elements;
    el[0] = wide * dev.cos; el[1] = 0; el[2] = -wide * dev.sin; el[3] = 0;
    el[4] = top.x - x; el[5] = top.y - y; el[6] = top.z - z; el[7] = 0;
    el[8] = wide * dev.sin; el[9] = 0; el[10] = wide * dev.cos; el[11] = 0;
    el[12] = x; el[13] = y; el[14] = z; el[15] = 1;
    v.nets.setMatrixAt(k, v.m);
  }
  v.th.commit();
  v.nets.instanceMatrix.needsUpdate = true;
}

const KIND = {
  ownGlow: true,
  tier: 'hero', at: [0, 2.2, 0], far: true, batch: false,
  origin: [0, SEAT, 0],                                       // (g.ax lies in the seats' middle: y 0 is the floor under it)
  seats: ringSeats(N, R, SEAT, 0), pose: 'lattice',
  standin: { on: 'engaged', off: 'watch', night: 'doze', mix: [['talk', 0.15], ['sag', 0.1]] },
  demo: { st: { on: 1, sum: 0.55, cons: 0.85, cnt: 3, mind: 63, pause: 0, fal: 0, clue: { rings: [2, 4, 1] } },
    st2: { on: 1, sum: 0.9, cons: 0.4, cnt: 4, mind: 47, pause: 0, fal: 5, clue: { rings: [2, 4, 1] } }, occ: 6 },
  reads: ['on', 'sum', 'cons', 'cnt', 'mind', 'pause', 'fal', 'clue'],
  budget: { draws: 14, drawsFar: 4, tris: 30000 },
  view: [1.9, 9.2, 0.1, 0.5, 2.4], detail: [0, 2.1, -2.3, 2.7, 0.55, 0.04], cam: [10, 2.6, -0.06],
  beacons: [[0, BALL_Y, 0, 1.8, GOLD, (d) => (d.st.on === false ? 0.12 : 0.45 + 0.5 * c01(d.st.cons)) * d.glowK]],
  // where a unit's hands go (the anchor throne is slot 3, its back to the door side): never on a woman, always behind a throne
  // or at the root
  pick: [[-0.95, 0, -0.95, 0.95, 1.1, 0.95], [-0.8, 2.3, -0.8, 0.8, 3.9, 0.8]].concat(ringSeats(N, R + 0.15, 0, 0).map(([x, , z]) => [x - 0.6, 0, z - 0.6, x + 0.6, 2.2, z + 0.6])),
  service: { restart: ['tap', [-0.3, 1.45, 3.5]], relay: ['tend', [-0.2, 1.8, 3.52]], read: ['read', [-0.55, 1.4, 3.7], null], _: ['tend', [-0.3, 1.3, 3.5]] },
  sound: { r: 16, fn: 'lattice' },

  parts(q) {
    const far = q < 0.7, out = { bone: [], chitin: [], sinew: [], glow: [] };
    for (let k = 0; k < N; k++) {
      const own = { bone: [], chitin: [], sinew: [], glow: [] };
      throne(k, q, own);
      for (const m in own) for (const g of own[m]) if (g) out[m].push(g.applyMatrix4(PLACES[k]));
    }
    // the root: a low knuckled boss the six ribs grow from, with the falsifier's housing in its crown
    out.chitin.push(latheX([[0.78, 0], [0.68, 0.14], [0.62, 0.36], [0.5, 0.5], [0.3, 0.57], [0.0, 0.59]], { q, seg: 15 }), latheX([[0.56, 0], [0.48, 0.2], [0.465, 0.6], [0.4, 0.68], [0.24, 0.7], [0.22, 0.735], [0, 0.735]], { q, seg: 16 }).applyMatrix4(M4.makeTranslation(HOUSE[0], 0, HOUSE[1])));
    for (let k = 0; k < N; k++) { const f = (k + 0.5) * TAU / N; const n = Math.sin(f), c = -Math.cos(f), h = 1 + 0.08 * ((k * 5) % 3); out.bone.push(ribBand([[0.92 * n * h, 0.0, 0.92 * c * h], [0.72 * n, 0.24, 0.72 * c], [0.56 * n, 0.52, 0.56 * c], [0.2 * n, 0.64 * h, 0.2 * c]], 0.06, { q: far ? 0.3 : 0.6, segs: 9, tip: 0.3, up: [c, 0, -n], keelSide: k % 2 ? 1 : -1 })); }
    // the kernel in the middle of the ball, held taut by the six threads
    out.chitin.push(boneKnot([0, BALL_Y, 0], 0.15, { q: far ? 0.3 : 0.7, seed: 77 }));
    const base = { bone: out.bone, chitin: out.chitin, sinew: out.sinew };
    if (!far) base.glow = out.glow;
    if (far) { base.chitin = base.chitin.concat(base.sinew); delete base.sinew; }
    const lid = [latheX([[0, 0.12], [0.1, 0.105], [0.2, 0.06], [0.262, -0.01], [0.24, -0.02], [0, -0.005]], { q, seg: 15 })];
    if (!far) for (let i = 0; i < 5; i++) { const a = i * TAU / 5, s = Math.sin(a), c = Math.cos(a); lid.push(ribBand([[0.03 * s, 0.125, 0.03 * c], [0.15 * s, 0.1, 0.15 * c], [0.27 * s, -0.01, 0.27 * c]], 0.02, { q: 0.5, up: [0, 1, 0], twist: 0 })); }
    return far ? { base } : { base, lid: { chitin: lid } };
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
    // the housing: its lid, and the clue under it - one glyph of three zones, the same all round
    v.lid = new THREE.Group(); v.lid.position.set(HOUSE[0], 0.745, HOUSE[1]); near.add(v.lid);
    D._static(dev, v, 'lid', v.lid);
    v.dvQ = { uColor: v.gold, uI: 0.01, uScroll: 0, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.dvQ, v.word);
    v.clue = D._mesh(S.g.latticeClue, S.m.glyph, v.dvQ, near); v.clue.position.set(HOUSE[0], 0.87, HOUSE[1]);
    // webs between the claws, breathing once in ten seconds
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: new THREE.Color(0.15, 0.115, 0.11), uAlpha: 0.6, uVeinC: new THREE.Color(0.34, 0.12, 0.1), uVein: 0.7, uInnerC: v.gold, uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0.02, uK: 1.5 });
    D._mesh(S.g.latticeWeb, S.m.mv('membF', 'BREATHE'), v.webDv, near).renderOrder = 9;
    // the threads from the buds to the ball, and the nets on their hair (world space, near only)
    v.thDv = { uColor: v.gold, uI: 0.01, uSpeed: 0.22, uSpacing: 0.24, uWidth: 0.035, uAmp: 0.6, uInner: 0.25 };
    v.th = D._flex(N, 10, 4, S.m.vein, v.thDv, near);
    v.netDv = { uColor: v.gold, uI: 0.01 };
    v.nets = D._inst(S.g.latticeNet, S.m.glow, v.netDv, N, v.att);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.m = new THREE.Matrix4();
    v.s = { wA: 0.01, wB: 0.01, halt: 0.01, swell: 0.01, up: 0.01, open: 0.01, on: 0.01, tr: 0.01, gi: 0.11, fn: 0.5 };
    v.net = new Float32Array(N).fill(0.01);                 // how far each net is let down (1: on her hair)
    v.lit = new Float32Array(N).fill(0.01);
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
    if (cnt !== v.cnt) { v.cnt = cnt; s.halt = 1.8; s.up = 0.5; v.toneN++; }
    if (s.up > 0.011) { s.up -= dt; s.swell += (1 - s.swell) * (1 - Math.exp(-dt * 5)); if (s.up < 0.01) s.up = 0.01; } else s.swell *= Math.exp(-dt * 1.6);
    if (s.halt > 0.011) s.halt = Math.max(0.01, s.halt - dt);
    s.on += (run - s.on) * (1 - Math.exp(-dt * 1.4));
    // the turning: heavy, and in both directions
    const busy = mind ? 1 : 0.12, want = s.halt > 0.011 ? 0 : (rest ? 0.1 : 0.3 + 1.2 * sum) * busy * run;
    s.wA += (want - s.wA) * (1 - Math.exp(-dt * (s.halt > 0.011 ? 4 : 1.1)));
    v.shA.rotation.y = (v.shA.rotation.y + s.wA * dt) % TAU;
    v.shB.rotation.y = (v.shB.rotation.y - s.wA * 0.72 * dt) % TAU;
    const slip = fal & 2 ? (Math.sin(f.t * 2.3 + dev.seed) > 0.4 ? -0.6 : 1.5) : 1;
    s.wB += (s.wA * 1.4 * slip - s.wB) * (1 - Math.exp(-dt * 3));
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
    v.dvC.uI += glowStep((0.35 + 0.65 * cons) * glow - v.dvC.uI);
    v.dvF.uI += glowStep((0.26 + 0.62 * s.swell) * glow - v.dvF.uI);
    v.dvF.uScroll = (v.dvF.uScroll + 0.02 * s.wA * dt) % 1;
    v.webDv.uPh = dev.ph; v.webDv.uAmp = 0.004 + 0.038 * s.on;
    v.webDv.uInner += glowStep(0.22 * glow - v.webDv.uInner);
    // the housing
    s.open += ((fal & 4 ? 1 : 0) - s.open) * (1 - Math.exp(-dt * 5));
    if (s.open > 0.002) { v.lid.position.y = 0.745 + 0.29 * s.open; v.lid.rotation.y = 0.7 * s.open; }
    v.clue.visible = s.open > 0.02;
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

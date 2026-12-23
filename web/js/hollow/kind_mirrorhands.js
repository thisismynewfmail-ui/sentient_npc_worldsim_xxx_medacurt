// kind_mirrorhands.js - Mirror Hands (docs/hollow-kinds/mirrorhands.md): a machine that listens to hands. One spine comes out of
// the floor under her stool, runs along the floor beneath her feet and rises before her into the yoke of a reel; two pairs of
// horns stand out of it and carry two long glass sleeves slung in tendon; from the sleeves' far ends the threads run onto the
// reel. A tail curls out of the root behind her to a cradle and a crank: there a finished spool comes out, and there a Wright
// takes it. One seat, tier 'standard'.
//
// WHAT EACH PART SHOWS: the sleeves lie round her real forearms and follow them; the filaments light with the speed of her hands
// (only the thread that moves is lit) and break up when she works false (hold.fd); the reel turns while she is copied and
// thickens with st.rec; st.scr greys it and its last turns hang loose; st.rest (or no power, or her hands spent) draws the
// sleeves back and slackens every tendon; the cradle holds the finished spool (st.sp),
// which is wound into it, turning, when the full reel is cut.
import * as THREE from 'three';
import { setHex, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, spineColumn, carapace,
  conduit, seatGeo, filaments, rawCol } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, pulseStep } from './kinds_common.js';
import { HOME } from './pose_mirrorhands.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const SEAT_Y = 0.64, SEAT_Z = -0.08;                                               // (her shins hang clear before the pad, a long skirt round its waist)
const SPINE = [[0.02, 0.36, 0.2], [0.03, 0.14, 0.14], [0.02, 0.075, -0.12], [-0.03, 0.08, -0.5], [-0.02, 0.18, -0.86], [0.02, 0.24, -1.08], [0.0, 0.26, -1.24]];
const HARP = (s) => [[s * 0.06, 0.2, -1.1], [s * 0.3, 0.36, -1.17], [s * 0.4, 0.68, -1.2], [s * 0.34, 0.96, -1.225], [s * 0.255, 1.165, -1.25]];   // the two ribs that carry the reel
const REEL = [0, 1.12, -1.25], REEL_W = 0.2, REEL_R = 0.165;                       // the drum's middle, its half width, its flanges
const HX = HOME.x, HY = SEAT_Y + HOME.y, HZ = SEAT_Z + HOME.z;                    // her hands at home (pose_mirrorhands.js), the device's frame
const NECK_END = 0.415, WAIST = -0.155;                                             // from her grip to the claws the thread leaves by; the waist ring
const EYE = [[0, 0.172, 0.075], [0, 0.148, WAIST]];                                 // the tendons' eyes, in a sleeve's own frame: on its mouth, on its waist
const CUP = [-0.98, 0.93, 0.42];                                                  // the cradle at the tail's end: on the Wright's side
const TAIL = [[-0.03, 0.12, 0.2], [-0.34, 0.09, 0.4], [-0.74, 0.12, 0.5], [-1.02, 0.42, 0.5], [-1.0, 0.72, 0.43], [CUP[0], CUP[1] - 0.09, CUP[2]]];
const CRANK = [CUP[0] - 0.15, CUP[1], CUP[2]];                                       // on the bobbin's own axle

// the horns: four ribs out of the spine, up outside the sleeves, bending in over them; no two alike. Tips carry the tendons
const horn = (s, x0, y0, z, w, top, lean) => [[s * 0.03, y0, z + 0.02], [s * w * 0.66, y0 + 0.02, z + 0.03], [s * w, y0 + 0.34, z + lean * 0.3], [s * (w - 0.02), 1.06, z + lean * 0.7], [s * x0, top, z + lean], [s * (x0 - 0.055), top + 0.05, z + lean - 0.015], [s * (x0 - 0.13), top + 0.045, z + lean - 0.03]];
const HORNS = [horn(-1, 0.36, 0.1, -0.62, 0.58, 1.42, -0.06), horn(1, 0.38, 0.1, -0.64, 0.56, 1.36, -0.04), horn(-1, 0.3, 0.26, -0.98, 0.5, 1.46, -0.1), horn(1, 0.32, 0.26, -0.96, 0.51, 1.52, -0.12)];

// a flange of the reel, about x: eleven ribs that curl out from the axle like a closing hand of claws, uneven, one broken short,
// held by one thin wandering ring; no rim to hold it by
function claws(r, seed) {
  const at = (a, k, x) => [x, Math.cos(a) * r * k, Math.sin(a) * r * k], n = 11;
  const list = [sweep(pathArc([0, 0, 0], r * 0.8, 0, TAU, 14, 'x'), (t) => 0.0125 + 0.004 * Math.sin(t * TAU * 4 + seed), { closed: true, radial: 3, nseg: 18 })];
  for (let i = 0; i < n; i++) {
    const a = (i + 0.16 * Math.sin(i * 2.6 + seed)) / n * TAU, L = (i === 4 ? 0.7 : 1.02 + 0.13 * Math.sin(i * 1.7 + seed));
    list.push(sweep([at(a, 0.1, 0), at(a + 0.34, 0.5 * L, 0.012), at(a + 0.52, 0.8 * L, 0.004), at(a + 0.5, L, -0.02)], (u) => 0.0155 - 0.0125 * u * u, { radial: 4, nseg: 4 }));
  }
  return list;
}

// a round mantle made to lie over a square block: pushed out toward the four corners, its front drawn in behind her shins
function squared(g) {
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), m = Math.hypot(x, z) || 1, k = Math.min(1.33, m / Math.max(Math.abs(x), Math.abs(z), 1e-6));
    p.setX(i, x * k); p.setZ(i, z * k * (z < 0 ? 0.94 : 1));
  }
  return g;
}

// ---- shapes that move, or whose shaders need their channels: made once for the kind, kept in D.S.g
// A sleeve in its own frame: her grip at the origin, -z along her forearm to its far neck, its mouth behind her wrist.
// a turn about x and a scale (sx along it, ry and rz across), written into an instance's sixteen numbers: no call, no new number
const P = { x: 0.01, y: 0.01, z: 0.01, a: 0.01, sx: 0.99, ry: 0.99, rz: 0.99 };   // (fractions from the start: V8 keeps such fields as doubles)
function spinAt(arr, i) {
  const o = i * 16, c = Math.cos(P.a), s = Math.sin(P.a);
  arr[o] = P.sx; arr[o + 1] = 0; arr[o + 2] = 0; arr[o + 3] = 0;
  arr[o + 4] = 0; arr[o + 5] = c * P.ry; arr[o + 6] = s * P.ry; arr[o + 7] = 0;
  arr[o + 8] = 0; arr[o + 9] = -s * P.rz; arr[o + 10] = c * P.rz; arr[o + 11] = 0;
  arr[o + 12] = P.x; arr[o + 13] = P.y; arr[o + 14] = P.z; arr[o + 15] = 1;
}
// a sleeve's round wall drawn out to the four corners of the arm inside it, round again where only the threads run
function boxed(g) {
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), m = Math.hypot(x, y), a = Math.max(Math.abs(x), Math.abs(y));
    if (a < 1e-6) continue;
    const u = Math.max(0, Math.min(1, (z + 0.3) / 0.2)), k = 1 + (Math.min(1.36, m / a) - 1) * u * u * (3 - 2 * u);
    p.setX(i, x * k); p.setY(i, y * k);
  }
  return g;
}
function shapes(g) {
  if (g.mhGlass) return;
  const turn = (x) => x.rotateX(-Math.PI / 2).translate(0, 0, 0.19);
  // the glass, blown thick: three swollen rings round it, then the long shoulder down to the neck
  const wall = [[0.15, 0.115], [0.139, 0.135]];
  for (const y of [0.165, 0.222, 0.279]) wall.push([0.1365, y - 0.013], [0.146, y], [0.1365, y + 0.013]);
  wall.push([0.124, 0.345], [0.093, 0.41], [0.057, 0.46], [0.036, 0.5]);
  g.mhGlass = boxed(turn(latheX(wall, { seg: 16, q: 1 })));
  // the bone on it: the mouth's ring with claws laid back along the glass, a waist ring, the socket the thread leaves by
  const bone = [sweep(pathArc([0, 0, 0.075], 0.15, 0, TAU, 20, 'z'), 0.0125, { closed: true, radial: 4, nseg: 20 })];
  for (let i = 0; i < 7; i++) {
    const a = (i + 0.2) / 7 * TAU, L = 0.13 + 0.09 * Math.abs(Math.sin(i * 1.9 + 0.6)), c = Math.cos(a), s = Math.sin(a);
    bone.push(ribBand([[c * 0.155, s * 0.155, 0.07], [c * 0.151, s * 0.151, 0.02], [c * 0.148, s * 0.148, 0.075 - L]], 0.017, { q: 0.6, up: [c, s, 0], tip: 0.15, segs: 24, maxSegs: 4, radial: 4 }));
  }
  bone.push(sweep(pathArc([0, 0, WAIST], 0.128, 0, TAU, 16, 'z'), (t) => 0.009 + 0.004 * Math.sin(t * TAU * 3), { closed: true, radial: 4, nseg: 18 }));
  // (the far end: a ringed ferrule that closes to the thread's own width under five hooked claws)
  bone.push(turn(latheX([[0.036, 0.485], [0.05, 0.49], [0.05, 0.503], [0.03, 0.507], [0.03, 0.53], [0.042, 0.533], [0.042, 0.545], [0.024, 0.55], [0.016, 0.58], [0.006, 0.598]], { seg: 7, q: 1 })));
  for (let i = 0; i < 5; i++) {
    const a = (i + 0.3) / 5 * TAU, c = Math.cos(a), s = Math.sin(a);
    bone.push(sweep([[c * 0.04, s * 0.04, -0.345], [c * 0.037, s * 0.037, -0.385], [c * 0.012, s * 0.012, -NECK_END]], (u) => 0.008 - 0.0065 * u, { radial: 3, nseg: 3 }));
  }
  for (let i = 0; i < 4; i++) {
    const a = (i + 0.5) / 4 * TAU, c = Math.cos(a), s = Math.sin(a);
    bone.push(ribBand([[c * 0.05, s * 0.05, -0.305], [c * 0.09, s * 0.09, -0.235], [c * 0.13, s * 0.13, WAIST]], 0.011, { q: 0.6, up: [c, s, 0], tip: 0.5, segs: 18, maxSegs: 3, radial: 4 }));
  }
  // the two eyes its tendons are tied into, grown on the rings
  for (const e of EYE) bone.push(sweep(pathArc(e, 0.017, 0, TAU, 6, 'x'), 0.0065, { closed: true, radial: 3, nseg: 7 }));
  g.mhCuff = boxed(mergeX(bone));
  // 24 filaments: rooted in the mouth's ring, standing off her sleeve along her forearm and hand, drawn together into the neck
  const threads = (n, q) => {
    const paths = [];
    for (let i = 0; i < n; i++) {
      const a = (i + 0.3 * Math.sin(i * 2.7)) / n * TAU, c = Math.cos(a), s = Math.sin(a), k = 1.01 + 0.03 * Math.sin(i * 4.1), b = a + 0.5, tw = 0.7 + 0.2 * Math.sin(i * 1.3);
      paths.push([[c * 0.134, s * 0.134, 0.068], [c * 0.127, s * 0.127, 0.03], [c * 0.126 * k, s * 0.126 * k, -0.09], [Math.cos(b) * 0.08 * tw, Math.sin(b) * 0.08 * tw, -0.2], [Math.cos(b + 0.4) * 0.018, Math.sin(b + 0.4) * 0.018, -0.33]]);
    }
    return boxed(filaments(paths, { q, w: q < 0.4 ? 0.007 : 0.0019 }));
  };
  g.mhThread = threads(24, 0.5);
  g.mhThreadFar = threads(9, 0.3);
  g.mhWheel = mergeX(claws(REEL_R, 1));
  // a winding, about x, of unit radius and unit half width: seven strands of light laid crosswise over a dark bobbin (glow)
  const lay = [];
  for (let i = 0; i < 7; i++) {
    const w = (i + 0.5) / 7 * 2 - 1, b = latheX([[1, -0.032], [1, 0.032]], { seg: 18, q: 1 }), P = b.attributes.position, amp = 0.2 + 0.08 * Math.sin(i * 2.3);
    for (let k = 0; k < P.count; k++) {
      const x = P.getX(k), z = P.getZ(k), a = Math.atan2(z, x), rr = 0.93 + 0.07 * Math.sin(i * 1.9 + a);
      P.setXYZ(k, x * rr, P.getY(k) + Math.max(-0.92, Math.min(0.92, w * 0.86 + amp * Math.sin(2 * a + i * 2.1))), z * rr);
    }
    lay.push(b);
  }
  g.mhWind = mergeX(lay).rotateZ(Math.PI / 2);
  // what it is laid on: a dark body of thread, ridged where the turns cross, of the same unit size (it swells with st.rec)
  g.mhCore = latheX([[0, -1], [0.62, -1], [0.88, -0.9], [0.8, -0.62], [0.92, -0.36], [0.82, -0.08], [0.93, 0.2], [0.81, 0.48], [0.9, 0.82], [0.6, 1], [0, 1]], { seg: 9, q: 1 }).rotateZ(Math.PI / 2);
}

const STEP = 0.19;                                                                  // the light rule's most in a frame (kinds_common.glowStep, written out: a called helper boxes the number it returns)
const ELBOW = ['elbowL', 'elbowR'], SIDE = [-1, 1];
const TIP = HORNS.map((p) => new THREE.Vector3(p[4][0], p[4][1], p[4][2]));
const GREY = new THREE.Color(0.4, 0.42, 0.42);

// 2. the sleeves of the frame below, a function of its own (small enough for V8 to keep every number in a register; its two
// numbers that are not whole come in on records, for the same reason)
function sleeves(dev, v, m, f) {
  const s = v.s, dt = f.dt, breath = 0.006 * Math.sin(dev.ph);
  // (her arm's half width and depth and a finger's breadth, over the wall the threads stand on; her height for the length)
  const B = m ? m.B : null, F = v.fit, ez = 1 - Math.exp(-dt * 6);
  F[0] += ((B ? (B.armW * 0.5 * m.s + 0.012) / 0.124 : 0.95) - F[0]) * ez;
  F[1] += ((B ? (B.armD * 0.5 * m.s + 0.012) / 0.124 : 1.01) - F[1]) * ez;
  F[2] += ((B ? (m.s < 0.056 ? m.s / 0.056 : 1.001) : 1.001) - F[2]) * ez;
  for (let i = 0; i < 2; i++) {
    const sd = SIDE[i], p = v.p[i], d = v.d[i], wp = v.wp, wd = v.wd;
    wp.x = sd * HX; wp.y = HY; wp.z = HZ; wd.x = 0; wd.y = 0; wd.z = -1;
    let rx = 1.5, ry = 0.001, rz = 0.001;
    let speed = 0.55 + 0.35 * Math.sin(s.clk * (2.1 + i * 0.37));
    if (m && v.busy) {
      const el = m.j[ELBOW[i]], a = el.localToWorld(v.a.copy(v.grip)), b = el.localToWorld(v.b.set(0, -0.6, 0));
      // (world to the device's frame, written out)
      const ax = a.x - dev.ox, az = a.z - dev.oz, bx = b.x - dev.ox, bz = b.z - dev.oz;
      wp.x = ax * dev.cos - az * dev.sin; wp.y = a.y - dev.oy; wp.z = ax * dev.sin + az * dev.cos;
      wd.x = wp.x - (bx * dev.cos - bz * dev.sin); wd.y = wp.y - (b.y - dev.oy); wd.z = wp.z - (bx * dev.sin + bz * dev.cos);
      const L = Math.sqrt(wd.x * wd.x + wd.y * wd.y + wd.z * wd.z) || 1;
      wd.x /= L; wd.y /= L; wd.z /= L;
      const w = el.matrixWorld.elements;
      rx = w[0] * dev.cos - w[2] * dev.sin; ry = w[1]; rz = w[0] * dev.sin + w[2] * dev.cos;
      const q = Math.sqrt(rx * rx + ry * ry + rz * rz) || 1; rx /= q; ry /= q; rz /= q;
      // how fast this hand moves: that is what lights its threads
      const o = v.h0[i];
      if (v.seen && dt > 0) { const x = wp.x - o.x, y = wp.y - o.y, z = wp.z - o.z; speed = Math.min(1, Math.sqrt(x * x + y * y + z * z) / dt * 3.2); }
      o.copy(wp);
    }
    // (parked: 0.2 back along the rail and a hand's breadth up, the far end tipped over the reel)
    const k = s.hold;
    const px = sd * (HX + 0.02), py = HY + 0.1 + breath, pz = HZ - 0.2;
    p.x = px + (wp.x - px) * k; p.y = py + (wp.y - py) * k; p.z = pz + (wp.z - pz) * k;
    d.x = wd.x * k; d.y = 0.32 * (1 - k) + wd.y * k; d.z = -0.95 * (1 - k) + wd.z * k;
    const L = Math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z) || 1; d.x /= L; d.y /= L; d.z /= L;
    // its right (hers while it holds her), square to its way; then its up: the matrix, written out
    const X = v.x[i], M = v.M.elements, ex = 1 - Math.exp(-dt * 9);
    X.x += (rx * k + (1 - k) - X.x) * ex; X.y += (ry * k - X.y) * ex; X.z += (rz * k - X.z) * ex;
    const dt0 = X.x * d.x + X.y * d.y + X.z * d.z;
    let ax = X.x - d.x * dt0, ay = X.y - d.y * dt0, az = X.z - d.z * dt0;
    const n = Math.sqrt(ax * ax + ay * ay + az * az) || 1; ax /= n; ay /= n; az /= n;
    M[0] = ax * F[0]; M[1] = ay * F[0]; M[2] = az * F[0]; M[3] = 0;
    M[4] = (ay * d.z - az * d.y) * F[1]; M[5] = (az * d.x - ax * d.z) * F[1]; M[6] = (ax * d.y - ay * d.x) * F[1]; M[7] = 0;
    M[8] = -d.x * F[2]; M[9] = -d.y * F[2]; M[10] = -d.z * F[2]; M[11] = 0;
    M[12] = p.x; M[13] = p.y; M[14] = p.z; M[15] = 1;
    v.glass[i].matrix.copy(v.M); v.glass[i].matrixWorldNeedsUpdate = true;
    v.thr.setMatrixAt(i, v.M);
    if (dev.tierN === 0) v.cuff.setMatrixAt(i, v.M);
    if (i === 0) s.mv0 += (speed - s.mv0) * (1 - Math.exp(-dt * 5)); else s.mv1 += (speed - s.mv1) * (1 - Math.exp(-dt * 5));
    // the threads' light: her hand's speed; false work breaks it up; asleep, a slow feeling-about
    const mv = i === 0 ? s.mv0 : s.mv1, fray = 1 - (1 - s.fd) * (0.5 + 0.5 * Math.sin(s.clk * 4.3 + i * 2 + Math.sin(s.clk * 1.7) * 3));
    const want = s.act * (0.35 + 0.85 * mv) * fray + (1 - s.act) * (0.12 + 0.05 * Math.sin(dev.ph + i * 1.4)), arr = v.thr.instanceColor.array;
    let nx = want - arr[i * 3]; nx = arr[i * 3] + (nx > STEP ? STEP : nx < -STEP ? -STEP : nx);
    arr[i * 3] = nx; arr[i * 3 + 1] = nx; arr[i * 3 + 2] = nx;
  }
}

const KIND = {
  tier: 'standard', at: [0, 0.95, -0.45], far: true, batch: true,
  seats: [seat(0, SEAT_Y, SEAT_Z)], pose: 'mirrorhands',
  out: CUP,                                                                          // (where a finished spool lies: free from above)
  standin: { on: 'work', off: 'watch', night: 'work', mix: [['sag', 0.2], ['watch', 0.15]] },
  demo: { st: { sk: 0, rec: 0.62, scr: 0, rest: 0, sp: 1 }, st2: { sk: 3, rec: 0.3, scr: 1, rest: 1, sp: 0 }, occ: 1 },
  reads: ['sk', 'rec', 'scr', 'rest', 'sp'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [0.95, 3.6, 0.2, 0.75, 2.5], detail: [0, 1.12, -0.68, 1.5, 0.95, 0.35], cam: [4.2, 1.7, -0.15],
  beacons: [[0, 1.15, -0.7, 0.8, 'glow']],
  pick: [[-0.65, 0, -1.45, 0.65, 1.55, -0.45], [-0.36, 0, -0.36, 0.36, 0.64, 0.38], [-1.15, 0, 0.2, -0.75, 1.15, 0.65]],
  // where a unit's hands go: all on the tail's cradle, on the side it stands (never past her)
  service: { install: ['crank', [CRANK[0] - 0.03, CRANK[1] + 0.02, CRANK[2]], 'hand_spool'], collect: ['lift', [CUP[0], CUP[1] + 0.06, CUP[2]]],
    repair: ['thread', [CUP[0], 0.8, CUP[2] + 0.06]], _: ['tend', [CUP[0], 0.86, CUP[2] + 0.06]] },
  sound: { r: 10, fn: 'mirrorhands' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], g = far ? q : 0.7;
    // the spine: her stool's root, the keel under her feet, the hump the harp grows from
    if (far) bone.push(sweep(SPINE, 0.075, { radial: 5, segs: 7, knot: 0.3, q: 1 }));
    else {                                                  // (what is under the mantles is not drawn)
      const sp = spineColumn(SPINE.slice(1, 6), { q: 0.42, pitch: 0.26, scale: (t) => 1.05 - 0.3 * t, seed: 5, vert: { r: 0.08, h: 0.12, proc: 0.075, trans: 0.06 }, back: [0, 1, 0] });
      bone.push(sp.bone); if (sp.discs) chitin.push(sp.discs); if (sp.ligament) chitin.push(sp.ligament);
    }
    // the dark mass: a mantle of plates round the root (it swallows the anchor's block) and another up the yoke's neck
    chitin.push(squared(carapace([[0, 0, 0], [0, 0.18, 0], [0, 0.35, 0]], (t) => 0.36 - 0.07 * t, { n: far ? 2 : 4, q: far ? 0.3 : 0.55, keel: 0 })));
    chitin.push(squared(carapace([[0, 0.29, -0.01], [0, 0.42, -0.02], [0, 0.615, -0.035]], (t) => 0.25 - 0.13 * Math.min(1, t * 1.7) + 0.02 * t, { n: far ? 2 : 4, q: far ? 0.3 : 0.5, keel: 0 })));
    chitin.push(carapace([[0, 0.05, -0.86], [0.02, 0.1, -1.0], [0, 0.1, -1.16], [-0.02, 0.03, -1.36]], (t) => 0.02 + 0.18 * Math.sin(Math.PI * Math.min(0.98, 0.25 + 0.75 * t)), { n: far ? 3 : 6, q: far ? 0.3 : 0.5, keel: 0.4 }));
    // six ribs that come out of the waist itself, over the mantle's shoulder and down to grip the floor, no two alike
    if (!far) for (const [a, h, w] of [[0.62, 0.53, 1], [2.55, 0.5, 1], [-0.12, 0.47, 0.96], [-3.0, 0.54, 1.04], [1.3, 0.5, 0.74], [1.95, 0.55, 0.72]]) {
      const c = Math.cos(a), s = Math.sin(a), at = (k, y) => [c * k * w, y, s * k * w - 0.02];
      bone.push(ribBand([at(0.03, h - 0.03), at(0.12, h - 0.02), at(0.19, h - 0.075), at(0.27, 0.36), at(0.4, 0.265), at(0.49, 0.13), at(0.57, 0.04), at(0.72, 0.012)], 0.044,
        { q: 0.6, segs: 22, tip: 0.12, keel: 0.5, up: [c, 0.6, s], width: (t) => (1.05 - 0.9 * t * t) * (1 + 0.3 * Math.exp(-(((t - 0.5) / 0.06) ** 2)) + 0.22 * Math.exp(-(((t - 0.76) / 0.05) ** 2))) }));
    }
    chitin.push(rootFlare([0.03, 0, -1.05], [0, 1, 0], 0.095, { q: g, seed: 11, spread: 1.7, h: 0.34, roots: 6 }));
    // the cushion (the library's), in hide, not in flesh
    const chair = seatGeo('stool', { q: far ? 0.3 : 0.4, h: 0.645, w: 0.38, d: 0.34 });
    chitin.push(chair.pad.translate(0, 0, -0.035)); chair.frame.dispose();
    // two ribs out of the keel that meet under her feet: what they rest on
    for (const s of [-1, 1]) bone.push(ribBand([[s * 0.02, 0.1, -0.66], [s * 0.05, 0.25, -0.6], [s * 0.08, 0.345, -0.49], [s * 0.17, 0.36, -0.42], [s * 0.3, 0.38, -0.37]], 0.075, { q: far ? q : 0.7, segs: 18, tip: 0.5, up: [0, 1, -0.3] }));
    // the horns, bound where they leave the spine; webs between the two of each side; one is splinted
    HORNS.forEach((p, i) => {
      bone.push(ribBand(p, 0.044, { q: far ? q : 0.8, segs: far ? 10 : 19, maxSegs: 34, tip: 0.12, up: [0, 0, 1], keelSide: i % 2 ? 1 : -1,
        width: far ? undefined : (t) => (1.2 - 0.2 * Math.min(1, t * 9)) * (1 - 0.8 * t * t * t) * (0.8 + 0.55 * Math.pow(Math.max(0, Math.cos(TAU * (t * 7 + i * 0.27))), 6)) }));
      if (!far) chitin.push(tendonWrap(p, 0.03, 0.13, 0.042, { q: 0.4, turns: 1.6, a0: i }));
    });
    if (!far) chitin.push(tendonWrap(HORNS[1], 0.55, 0.68, 0.036, { q: 0.4, turns: 2.6, a0: 2 }));
    bone.push(boneKnot([-0.02, 0.12, -0.63], 0.09, { q: far ? q : 0.5, seed: 9 }), boneKnot([0.0, 0.27, -0.95], 0.09, { q: far ? q : 0.5, seed: 12 }));
    for (const s of [0, 1]) chitin.push(webbing(HORNS[s].slice(0, 4), HORNS[s + 2].slice(0, 4), { q: far ? 0.4 : 1, nu: 10, nv: 4, sag: 0.05, sagDir: [s ? -1 : 1, 0, 0], ties: 3, flip: s === 1 }));
    // the harp: two ribs up and round to the reel's axle, a web between them, the splint and the old break bound
    for (const s of [-1, 1]) bone.push(ribBand(HARP(s), 0.062, { q: far ? q : 0.8, segs: 16, tip: 0.4, up: [0, 0, 1], keelSide: s }));
    chitin.push(webbing(HARP(-1).slice(0, 4), HARP(1).slice(0, 4), { q: far ? 0.4 : 1, nu: 10, nv: 6, sag: 0.07, sagDir: [0, 0, 1], ties: 5 }));
    // ribs grown inward over the web, uneven: one side has four, the other three
    if (!far) for (const [s, y, L, d] of [[-1, 0.4, 0.26, 0.05], [-1, 0.55, 0.3, 0.02], [-1, 0.7, 0.24, -0.03], [-1, 0.83, 0.17, -0.05], [1, 0.46, 0.3, 0.06], [1, 0.63, 0.33, 0.0], [1, 0.79, 0.2, -0.06]]) {
      const x = s * (0.33 + 0.06 * Math.sin((y - 0.35) * 4.4)), z = -1.17 - 0.06 * (y - 0.36);
      bone.push(ribBand([[x, y, z], [x - s * L * 0.45, y + 0.05 + d, z - 0.055], [x - s * L, y - 0.01 + d, z - 0.02]], 0.024, { q: 0.6, segs: 18, tip: 0.15, up: [0, 0, 1], radial: 5, maxSegs: 6 }));
    }
    if (!far) { chitin.push(tendonWrap(HARP(-1), 0.5, 0.6, 0.05, { q: 0.4, turns: 2, a0: 1 }), tendonWrap(HARP(1), 0.34, 0.42, 0.055, { q: 0.4, turns: 1.6, a0: 0 })); }
    chitin.push(sweep([[-REEL_W - 0.065, REEL[1], REEL[2]], [REEL_W + 0.065, REEL[1], REEL[2]]], 0.034, { radial: 6, segs: 4, nseg: 2 }));
    // the tail: the thread's duct out of the root to the cradle, three claws that hold a spool, the crank's post
    const duct = conduit(TAIL, (t) => 0.056 - 0.018 * t, { q: far ? 0.3 : 0.6, collarEvery: far ? 9 : 0.62, flare: [1.5, 1.2], seed: 8 });
    chitin.push(duct.sheath); if (duct.collars) bone.push(duct.collars);
    bone.push(boneKnot([CUP[0], CUP[1] - 0.1, CUP[2]], 0.066, { q: far ? q : 0.5, seed: 31 }));
    for (const s of [-1, 1]) bone.push(ribBand([[CUP[0] + s * 0.02, CUP[1] - 0.11, CUP[2]], [CUP[0] + s * 0.1, CUP[1] - 0.085, CUP[2] + 0.02], [CUP[0] + s * 0.125, CUP[1] - 0.02, CUP[2] + 0.01], [CUP[0] + s * 0.105, CUP[1] + 0.05 + 0.02 * s, CUP[2] - 0.02]], 0.032, { q: far ? q : 0.6, up: [0, 0, 1], tip: 0.3, segs: 24, maxSegs: 7 }));
    chitin.push(sweep([[CRANK[0] - 0.02, CRANK[1], CRANK[2]], [CUP[0] + 0.12, CUP[1], CUP[2]]], 0.013, { radial: 5, nseg: 2, cap: true }));
    bone.push(rootFlare([-0.72, 0, 0.5], [0, 1, 0], 0.07, { q: g, seed: 17, spread: 2, h: 0.12, roots: 3, seg: 11, nv: 6 }));
    if (far) {                                              // (far, the reel and the sleeves' bone stand still in the body)
      for (const s of [-1, 1]) bone.push(sweep(pathArc([s * REEL_W, REEL[1], REEL[2]], REEL_R, 0, TAU, 12, 'x'), 0.022, { q: 1, closed: true, radial: 4, nseg: 12 }),
        sweep(pathArc([s * HX, HY, HZ + 0.09], 0.16, 0, TAU, 12, 'z'), 0.014, { q: 1, closed: true, radial: 4, nseg: 12 }));
      chitin.push(sweep([[-REEL_W, REEL[1], REEL[2]], [REEL_W, REEL[1], REEL[2]]], 0.11, { radial: 8, nseg: 1 }));
    }
    return { base: { bone, chitin } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the two sleeves: a glass each (their matrices are written each frame), the bone on both and the filaments in both one draw each
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.1, 0.15, 0.17), uAlpha: 0.34 };
    v.glass = [0, 1].map(() => { const m = D._mesh(S.g.mhGlass, S.m.glassF, v.glassDv, near); m.renderOrder = 9; m.matrixAutoUpdate = false; m.frustumCulled = false; return m; });
    v.liveDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.21, uGrow: 0 };             // (the moving parts' own veins: they go down when it is stopped)
    v.cuff = D._inst(S.g.mhCuff, S.m.bone, v.liveDv, 2, near);
    v.col = new THREE.Color(); setHex(v.col, '#c0f0ff'); v.hex = '';
    v.thrDv = { uColor: v.col, uI: 0.01 };
    v.thr = D._inst(S.g.mhThread, S.m.filament, v.thrDv, 2, v.grp, true);
    v.thr.renderOrder = 8; v.lit = [0.01, 0.01]; v.thr.instanceColor.array.fill(0.01);
    D._farGeo(v, v.thr, S.g.mhThreadFar);
    // the reel: two claw wheels and the crank's, one draw; what is wound on it and the spool in the cradle, another
    v.wheel = D._inst(S.g.mhWheel, S.m.bone, v.liveDv, 3, near);
    v.reelDv = { uColor: new THREE.Color(0.75, 0.94, 1), uI: 0.01 };
    v.wind = D._inst(S.g.mhWind, S.m.glow, v.reelDv, 2, v.grp, true); v.wind.renderOrder = 7; v.wind.instanceColor.array.fill(0.01);
    v.core = D._inst(S.g.mhCore, S.m.chitin, v.liveDv, 2, near);
    // what is strung (world space, near only): 0, 1 the threads to the reel; 2-5 the sleeves' tendons to the horns; 6, 7 loose
    // turns; 8 the winding's own tail, down the harp into the root and so through the tail to the cradle
    v.cord = D._flex(9, 7, 4, S.m.sinew, v.liveDv, v.att);
    v.taut = new THREE.Vector3(0, 1, 0); v.hang = new THREE.Vector3(0, 0.01, 0); v.hang8 = new THREE.Vector3(0, 0.3, 0);
    v.p = [new THREE.Vector3(-HX, HY, HZ), new THREE.Vector3(HX, HY, HZ)];        // each sleeve's place and way, eased, device frame
    v.d = [new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, 0, -1)];
    v.x = [new THREE.Vector3(1, 0, 0), new THREE.Vector3(1, 0, 0)];               // (each sleeve's own right: it turns with her forearm)
    v.fit = new Float64Array([0.99, 0.99, 0.99]);                                   // (her arms' width, depth and length over the sleeve's own)
    v.h0 = [new THREE.Vector3(), new THREE.Vector3()]; v.h1 = new THREE.Vector3(); v.wp = new THREE.Vector3(); v.wd = new THREE.Vector3();
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.up = new THREE.Vector3(); v.M = new THREE.Matrix4();
    v.grip = new THREE.Vector3(0, -4.9, -0.3);
    v.s = { act: 0.01, hold: 0.01, rec: 0.01, scr: 0.01, turn: 0.01, crank: 0.01, mv0: 0.01, mv1: 0.01, spin: 0.01, cup: 0.01, roll: 0.01, clk: 0.01, live: 0.99, fd: 0.99 };
    v.busy = false; v.seen = false; v.note = 0; v.heard = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, e = f.occ[0], h = e && e.last ? e.last.hold : null, pw = dev.pwK;
    const some = !!(dev.occ && dev.occ[0]) || !!e;
    if (dev.cfg.sleeve !== v.hex) { v.hex = dev.cfg.sleeve; setHex(v.col, v.hex, '#c0f0ff'); }
    // 1. is she being copied? (her own record says so when she is here: her hands may be spent, or she out cold)
    const on = st.on !== false;                                             // (absent: it has never been stopped)
    v.busy = on && some && !st.rest && !st.fault && dev.pw > 0.05 && !(h && h.wk === 0);   // (dev.pwK never comes down to nothing)
    const act = v.busy ? 1 : 0, fd = h && Number.isFinite(h.fd) ? h.fd : 1;
    s.act += (act - s.act) * (1 - Math.exp(-dt * 2.5));
    s.hold += (act - s.hold) * (1 - Math.exp(-dt * 3.5));
    let g = st.rec; g = g > 0 ? (g < 1 ? g : 1) : 0;
    s.rec += (g - s.rec) * (1 - Math.exp(-dt * 1.5));
    s.scr += ((st.scr ? 1 : 0) - s.scr) * (1 - Math.exp(-dt * 1.2));
    const run = on ? (dev.pw > 0.2 ? 1 : dev.pw * 5) : 0;
    s.spin += (s.act * run * pw * (0.35 + 0.65 * fd) - s.spin) * (1 - Math.exp(-dt * 1.4));
    s.turn = (s.turn + s.spin * 1.5 * dt) % TAU;
    if (on) s.clk = (s.clk + dt) % 1000;
    const cup = st.sp ? 1 : 0, cutting = cup > s.cup + 0.02;                    // (a spool is wound into the cradle, turning, and lifted out of it)
    s.cup += (cup - s.cup) * (1 - Math.exp(-dt * (cup > 0 ? 0.9 : 3.1)));
    if (cutting) s.roll = (s.roll + 9 * (cup - s.cup) * dt) % TAU;
    s.live += (run - s.live) * (1 - Math.exp(-dt * 2));
    const lit = (0.25 + 0.75 * s.live) * dev.glowK;
    if (on) pulseStep(dev, 0.12, f);
    g = 0.4 * lit - v.liveDv.uGlowI; v.liveDv.uGlowI += g > STEP ? STEP : g < -STEP ? -STEP : g;
    // 2. the sleeves: round her forearms where they are (near), at her hands' home (far), or drawn back and tipped up, waiting
    const m = f.full && e ? D._model(e) : null;
    s.fd += (fd - s.fd) * (1 - Math.exp(-dt * 3));
    sleeves(dev, v, m, f);
    v.seen = !!(m && v.busy);
    v.thr.instanceMatrix.needsUpdate = true; v.thr.instanceColor.needsUpdate = true;
    g = 1.05 * lit - v.thrDv.uI; v.thrDv.uI += g > STEP ? STEP : g < -STEP ? -STEP : g;
    // 3. what is wound on the reel, and the finished spool in the cradle: light held on a dark bobbin. Spoiled, it sags and greys
    const na = v.wind.instanceMatrix.array, nc = v.wind.instanceColor.array, r = 0.04 + 0.088 * s.rec, c = s.cup > 0.001 ? s.cup : 0.001;
    P.a = -s.turn; P.x = 0; P.y = REEL[1]; P.z = REEL[2]; P.sx = REEL_W * (0.94 - 0.1 * s.scr); P.ry = r * (1 + 0.1 * s.scr); P.rz = r * (1 - 0.14 * s.scr); spinAt(na, 0);
    P.x = CUP[0]; P.y = CUP[1]; P.z = CUP[2]; P.a = 0.4 + s.roll; P.sx = 0.075 * c; P.ry = 0.055 * c; P.rz = 0.055 * c; spinAt(na, 1);
    const ca = v.core.instanceMatrix.array; for (let i = 0; i < 32; i++) ca[i] = na[i];
    v.core.instanceMatrix.needsUpdate = true;
    const gy = 0.85 * s.scr, rc = v.reelDv.uColor, vc = v.col;
    rc.r = vc.r + (GREY.r - vc.r) * gy; rc.g = vc.g + (GREY.g - vc.g) * gy; rc.b = vc.b + (GREY.b - vc.b) * gy;
    g = (0.12 * s.live + 0.88 * lit) * 0.62 - v.reelDv.uI; v.reelDv.uI += g > STEP ? STEP : g < -STEP ? -STEP : g;
    for (let i = 0; i < 2; i++) {
      const want = i ? c * 0.8 : (0.35 + 0.35 * s.act + 0.3 * s.rec) * (1 - 0.6 * s.scr);
      let n = want - nc[i * 3]; n = nc[i * 3] + (n > STEP ? STEP : n < -STEP ? -STEP : n);
      nc[i * 3] = n; nc[i * 3 + 1] = n; nc[i * 3 + 2] = n;
    }
    v.wind.instanceMatrix.needsUpdate = true; v.wind.instanceColor.needsUpdate = true;
    if (!f.full) return;
    v.cuff.instanceMatrix.needsUpdate = true;
    if (m && pw > 0.5) D._raise(m, 0.2);                                    // (what light there is comes off the threads: on her hands and face)
    // the crank, when a unit works it, and the reel's two flanges
    const ch = f.tend && f.tend.model ? f.tend.model.chore : null, wa = v.wheel.instanceMatrix.array;
    if (ch && ch.style === 'crank') s.crank = (s.crank + dt * 2.6) % TAU;
    P.a = -s.turn; P.sx = 1; P.ry = 1; P.rz = 1; P.y = REEL[1]; P.z = REEL[2];
    P.x = -REEL_W; spinAt(wa, 0); P.x = REEL_W; spinAt(wa, 1);
    P.x = CRANK[0]; P.y = CRANK[1]; P.z = CRANK[2]; P.a = s.crank; P.sx = 0.55; P.ry = 0.55; P.rz = 0.55; spinAt(wa, 2);
    v.wheel.instanceMatrix.needsUpdate = true;
    // 4. what is strung: taut while it takes, slack when it lets be
    const T = v.cord, slack = 1 - s.act, up = v.up;
    up.x = 0; up.y = 0.12 + 0.7 * slack; up.z = 0;
    for (let i = 0; i < 2; i++) {
      const p = v.p[i], d = v.d[i], a = v.a, b = v.b;
      const nk = NECK_END * v.fit[2]; a.x = p.x + d.x * nk; a.y = p.y + d.y * nk; a.z = p.z + d.z * nk;
      b.x = SIDE[i] * 0.075 + 0.085 * Math.sin(s.turn + i * 0.6); b.y = REEL[1] + r * 0.92; b.z = REEL[2] + 0.02;
      D._toWorld(dev, a); D._toWorld(dev, b);
      T.set(i, a, b, 0.05, 0.0055, up);
      // its two tendons, from the eye on the mouth to the front horn, from the eye on the waist to the back one
      const M = v.glass[i].matrix.elements;
      for (let j = 0; j < 2; j++) {
        const y = EYE[j][1], z = EYE[j][2];
        a.x = M[4] * y + M[8] * z + M[12]; a.y = M[5] * y + M[9] * z + M[13]; a.z = M[6] * y + M[10] * z + M[14];
        b.copy(TIP[j * 2 + i]);
        D._toWorld(dev, a); D._toWorld(dev, b);
        T.set(2 + i * 2 + j, a, b, 0.03, 0.0095, up);
      }
    }
    const ta = v.a, tb = v.b;
    ta.x = 0.05; ta.y = REEL[1] - r * 0.5; ta.z = REEL[2] - r * 0.8; tb.x = 0.03; tb.y = 0.27; tb.z = -1.13;
    D._toWorld(dev, ta); D._toWorld(dev, tb);
    if (cutting) T.set(8, ta, tb, 0.01, 0.0045, v.hang8); else T.set(8, ta, tb, 0.12, 0.0045, v.hang8);
    if (s.scr > 0.03) {
      for (let i = 0; i < 2; i++) {
        const a = v.a, b = v.b;
        a.x = -0.11 + i * 0.15; a.y = REEL[1] - r * 0.5; a.z = REEL[2] - r * 0.8; b.x = -0.02 + i * 0.13; b.y = REEL[1] - r * 0.6; b.z = REEL[2] - r * 0.75;
        D._toWorld(dev, a); D._toWorld(dev, b);
        v.hang.y = s.scr; T.set(6 + i, a, b, 0.2, 0.0045, v.hang);
      }
    } else { T.hide(6); T.hide(7); }
    T.commit();
  },

  // her pose's extras: whose trade her hands make (-1: let be). hold.fd (how true) is the server's own
  hx(D, dev, v, s, out) { out.sk = v.busy ? dev.st.sk | 0 : -1; },
};
export default KIND;

// ---- its voice: two glassy tones a third apart that rise and fall with her two hands; a dry tick as the reel passes a claw
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), lp = c.createBiquadFilter(), g0 = c.createGain(), g1 = c.createGain(), o0 = c.createOscillator(), o1 = c.createOscillator();
    gain.gain.value = 0; g0.gain.value = 0; g1.gain.value = 0;
    o0.type = 'sine'; o1.type = 'sine'; o0.frequency.value = 392 + dev.seed % 11; o1.frequency.value = 494 + dev.seed % 7;
    lp.type = 'lowpass'; lp.frequency.value = 1400;
    o0.connect(g0); o1.connect(g1); g0.connect(lp); g1.connect(lp); lp.connect(gain); gain.connect(au.master); o0.start(); o1.start();
    dev.snd = { gain, g0, g1, nodes: [o0, o1, g0, g1, lp, gain] };
  }
  const t = c.currentTime, s = v ? v.s : null, act = s ? s.act : 0;
  dev.snd.gain.gain.setTargetAtTime(0.03 * k, t, 0.3);
  dev.snd.g0.gain.setTargetAtTime(act * (s ? s.mv0 : 0), t, 0.12);
  dev.snd.g1.gain.setTargetAtTime(act * (s ? s.mv1 : 0) * 0.8, t, 0.12);
  if (v) { v.note = Math.floor(s.turn * 7 / TAU); if (v.note !== v.heard) { v.heard = v.note; const e = au.vol.effects; if (e > 0.01) au._burst(2600, 0.02, 0.025 * k / e, 10); } }
}

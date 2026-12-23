// kind_thorn.js - the Fever Thorn, Iraeth-Nai: a black twisted thorn tree with a lap (WP-D4.3, CLIENT 6.15).  Its trunk
// stands behind her, leans away from her back and comes over her head again; a ridge of bone winds up it once; four leaf-fans
// of webbed fingers grow from the crown, no two of a size; two claw-boughs of bone hang from its shoulders, a glass thorn at
// the end of each; on her right a limb holds the bole, a glass window full of white coral; on her left a wheel of six vials.
//
// WHAT EACH PART SHOWS: the ember seams of the roots - her temperature (st.tmp); the leaves' beat - st.fan; the boughs - st.dose
// (each new dose brings them down), st.bind (pinned high); the coral's gold - st.fr; the column in the bole - st.press; the wheel -
// st.vi; the three galls on the trunk - st.gall; the line from the root to her elbow - st.line; the glyph on the trunk - the bind
// lock's clue (st.clue.bind).
import * as THREE from 'three';
import { HIVE_GLOW, TAU } from './anchors.js';
import { c01, rawCol, setHex, mergeX, withAttr, sweep, tubeGrid, latheX, frameAt, pathArc, tendonWrap, webbing, ribBand, longBone,
  coral, seatGeo } from './biomech.js';
import { FLUIDS, setWord } from './bmat.js';
import { seat, glowStep } from './kinds_common.js';
import { LEAN } from './pose_thorn.js';

// ---- the plan, metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const SEAT = [0, 0.55, -0.14];                          // (the server's body_at says the same: dev_thorn.SEAT_Y, SEAT_FWD)
const TRUNK = [[0.03, -0.08, 1.06], [-0.05, 0.62, 1.12], [0.05, 1.35, 1.27], [-0.04, 2.1, 1.24], [0.03, 2.75, 1.0], [0, 3.3, 0.62], [0.04, 3.72, 0.2]];
const trunkR = (t) => 0.33 - 0.21 * t + 0.24 * Math.exp(-((t / 0.075) ** 2));
const at = (t) => { const p = frameAt(TRUNK, t).P; return [p.x, p.y, p.z]; };
const BOLE = [0.74, 1.1, 0.72], BOLE_H = 0.68, BOLE_R = 0.145;     // the window: its foot, height and radius
const HUB = [-0.75, 1.24, 0.62], WHEEL_R = 0.13;                   // the vial wheel's axle (it turns about z)
const GALLS = [[0.36, 1.02, 1.02], [0.3, 1.3, 1.14], [0.39, 0.74, 0.96]];
const PIN = [0, 2.86, 0.68];                                       // the bone pin through the knuckle both boughs hang from
const SHOULDER = [[-0.2, 2.66, 0.94], [0.2, 2.62, 0.94]], L1 = 1.02, L2 = 0.98, L3 = 0.3;
const HIGH = [[-0.98, 2.62, -0.16], [0.92, 2.78, -0.3]];           // where the boughs' wrists hang when nothing is wanted
const MARK = [0.02, 2.04, 1.0];                                  // the glyph, over her head, on the trunk's face
const LINE_AT = [-0.46, 0.52, 0.78];                               // the root's mouth her line comes out of
const COLD = [0.5, 0.5, 0.47], GOLD = [1.0, 0.7, 0.24], AMBER = [1.0, 0.52, 0.12], BLACK = [0.1, 0.055, 0.02], CLEAR = [0.34, 0.36, 0.33];
const FRONDS = 12, VIALS = 6, EMBER = '#ff5a1a';

// the four fans: where each stalk leaves the crown, its bend, how far its fingers reach, the ways they point.  One finger of
// the third is broken short and bound
const FANS = [
  { t: 0.86, bend: [-0.62, 3.5, 0.62], tips: [[-1.72, 3.5, 0.92], [-1.9, 3.92, 0.1], [-1.3, 4.2, -0.55]] },
  { t: 0.92, bend: [0.6, 3.72, 0.34], tips: [[1.42, 4.35, 0.42], [1.86, 3.86, -0.16], [1.36, 3.42, -0.78]] },
  { t: 0.8, bend: [0.5, 3.42, 1.22], tips: [[0.5, 4.22, 1.66], [1.14, 3.94, 1.5], [1.42, 3.3, 1.22]] },
  { t: 1.0, bend: [-0.12, 4.05, -0.12], tips: [[-0.72, 4.72, -0.32], [-0.1, 4.86, -0.7], [0.56, 4.6, -0.86]] },
];
const finger = (f, tip, k) => {
  const b = f.bend, m = [b[0] + (tip[0] - b[0]) * 0.5, b[1] + (tip[1] - b[1]) * 0.5 + 0.16, b[2] + (tip[2] - b[2]) * 0.5];
  const e = [tip[0], tip[1] - 0.05, tip[2]], c = k === undefined ? 1 : k;
  return [b, m, c === 1 ? e : [m[0] + (e[0] - m[0]) * c, m[1] + (e[1] - m[1]) * c, m[2] + (e[2] - m[2]) * c]];
};
// the roots: [path, radius at the trunk]; the last two come round the seat and carry the rail under her feet
const ROOTS = [
  [[[-0.12, 0.34, 1.06], [-0.72, 0.36, 1.2], [-1.4, 0.16, 1.06], [-2.12, -0.07, 1.22]], 0.13],
  [[[0.12, 0.36, 1.1], [0.66, 0.3, 1.42], [1.24, 0.2, 1.34], [1.96, -0.07, 1.62]], 0.12],
  [[[-0.1, 0.3, 1.2], [-0.42, 0.26, 1.66], [-1.02, -0.07, 1.98]], 0.1],
  [[[0.1, 0.3, 1.2], [0.24, 0.3, 1.72], [0.82, -0.07, 2.12]], 0.09],
  [[[-0.2, 0.5, 0.98], [-0.6, 0.44, 0.62], [-0.7, 0.36, -0.04], [-0.63, 0.46, -0.68], [-0.66, -0.06, -1.06]], 0.12],
  [[[0.2, 0.46, 0.98], [0.62, 0.38, 0.6], [0.71, 0.38, -0.1], [0.64, 0.47, -0.7], [0.76, -0.06, -1.04]], 0.115],
];
// a root's radius: thick at the trunk, knuckled, thin where it goes into the floor
const rootR = (r) => (t, a) => r * (1 - 0.62 * t) * (1 + 0.16 * Math.cos(3 * a + 5 * t)) * (1 + 0.2 * Math.pow(Math.max(0, Math.cos(t * 19)), 8));
// the seam of light along a root's side: the same path, just proud of its skin
const seam = (path, r, s, q) => sweep(path.map((p, i) => { const t = i / (path.length - 1), k = r * (1 - 0.62 * t) * 1.02; return [p[0] + s[0] * k, p[1] + s[1] * k, p[2] + s[2] * k]; }),
  (t) => 0.019 * (1 - 0.6 * t) * (0.7 + 0.5 * Math.abs(Math.sin(t * 17))), { radial: 3, segs: 5, q, cap: true });

// ---- shapes that move or that a shader reads, made once for the kind (the manager disposes S.g)
// a piece of a moving limb, `L` long, laid by _spanM from joint to joint: its length made 1 about its middle, its normals with it
function piece(g, L, k) {
  const P = g.attributes.position, N = g.attributes.normal;
  for (let i = 0; i < P.count; i++) { P.setY(i, P.getY(i) / L - 0.5); N.setY(i, N.getY(i) / L); }
  return keyed(g, k);
}
// every vertex of a shape keyed to the limb's piece k (withAttr leaves an attribute that is already there)
function keyed(g, k) { withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', k).attributes.aK.array.fill(k); return g; }
// a membrane seen from both sides in one draw (the shader throws away the back of a face): a second copy turned over, which
// breathes the same way (its weight is negative along the turned normal)
function twoSided(g) {
  const b = g.clone(), N = b.attributes.normal.array, W = b.attributes.aW.array, I = b.index.array;
  for (let i = 0; i < N.length; i++) N[i] = -N[i];
  for (let i = 0; i < W.length; i++) W[i] = -W[i];
  for (let i = 0; i < I.length; i += 3) { const t = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = t; }
  return mergeX([g, b]);
}
// a growth of the tree: a limpet of `n` sharp ridges round the middle c, r across and h tall (never a smooth knob)
const ridged = (c, r, h, n, q, sg = 1) => tubeGrid([[c[0], c[1] - h * 0.5 * sg, c[2]], [c[0], c[1], c[2]], [c[0], c[1] + h * 0.5 * sg, c[2]]],
  (t, a) => r * (0.12 + 0.88 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.22 + 0.76 * t)), 0.8)) * (1 + 0.24 * Math.cos(n * a) * (1 - 0.5 * t)), { radial: Math.max(5, Math.round(n * 2 * q)), nseg: q < 0.7 ? 3 : 5, twist: 3, q: 1, cap: true });
function limbs() {
  const out = [];
  for (let s = 0; s < 2; s++) {
    const k = s * 3;
    out.push(piece(longBone([0, 0, 0], [0, L1, 0], { q: 0.5, r: 0.05, ends: 1.25, knobs: 2, bow: 0.05, seed: 3 + s }), L1, k));
    out.push(piece(longBone([0, 0, 0], [0, L2, 0], { q: 0.5, r: 0.038, ends: 1.3, knobs: 2, bow: 0.04, seed: 7 + s }), L2, k + 1));
    // the claw: three hooked fingers closing round the root of the thorn
    for (let i = 0; i < 3; i++) {
      const a = i / 3 * TAU + s, c = Math.cos(a), n = Math.sin(a);
      out.push(piece(ribBand([[c * 0.01, 0, n * 0.01], [c * 0.055, L3 * 0.3, n * 0.055], [c * 0.05, L3 * 0.52, n * 0.05], [c * 0.016, L3 * 0.68, n * 0.016]], 0.016, { q: 0.6, tip: 0.3, keel: 0, up: [0, 0, 1] }), L3, k + 2));
    }
  }
  // the wheel: a ratchet of six hooked spokes on a boss
  out.push(keyed(latheX([[0, -0.05], [0.032, -0.045], [0.045, 0], [0.032, 0.05], [0, 0.055]], { q: 0.6, seg: 9 }).rotateX(Math.PI / 2), 6));
  for (let i = 0; i < VIALS; i++) {
    const a = (i + 0.5) / VIALS * TAU, p = (r, d) => [Math.cos(a + d) * r, Math.sin(a + d) * r, 0];
    out.push(keyed(ribBand([p(0.03, 0), p(0.09, 0.2), p(WHEEL_R, 0.12), p(WHEEL_R + 0.05, -0.2)], 0.014, { q: 0.55, up: [0, 0, 1], tip: 0.4, keel: 0 }), 6));
  }
  out.push(keyed(sweep(pathArc([0, 0, 0], WHEEL_R * 0.72, 0, TAU, 18, 'z'), 0.009, { closed: true, radial: 4, segs: 14 }), 6));
  // the galls: ridged knots, wider than tall, each its own; about their own middles, for the frame to swell
  GALLS.forEach((g, i) => {
    out.push(keyed(ridged([0, 0, 0], 0.1 - 0.014 * i, 0.1, 7 - i, 1), 7 + i));
  });
  out.push(keyed(longBone([-0.34, 0, 0], [0.34, 0, 0], { q: 0.6, r: 0.02, ends: 2, knobs: 1, seed: 5 }), 10));
  return mergeX(out);
}
function shapes(g) {
  if (g.thornFans) return;
  const fans = (q) => {
    const out = [];
    FANS.forEach((f, i) => { for (let k = 0; k < 2; k++) {
      const a = finger(f, f.tips[k], i === 2 && k === 0 ? 0.35 : 1), b = finger(f, f.tips[k + 1]);
      out.push(webbing(a, b, { q, nu: 9, nv: 3, sag: 0.09, sagDir: [0, -1, 0], ties: 3, aK: i * 2 + k }));
    } });
    return twoSided(mergeX(out));
  };
  g.thornFans = fans(1); g.thornFansFar = fans(0.5);
  g.thornLimbs = limbs();
  // the column in the bole (its surface is read against aT), and the spindle the thorns, the vials and the gold are laid with
  const w = [[0, 0], [0.55, 0.01], [0.86, 0.1], [1, 0.32], [0.94, 0.62], [0.7, 0.86], [0.4, 0.97], [0, 1]].map((p) => [p[0] * BOLE_R, p[1] * BOLE_H]);
  g.thornColumn = withAttr(latheX(w, { seg: 14, q: 1 }), 'aR', 0);
  g.thornSpindle = latheX([[0, -0.5], [0.34, -0.44], [0.5, -0.3], [0.44, 0.0], [0.24, 0.3], [0, 0.5]], { seg: 5, q: 1 });
}

// where the gold sits on the coral: twelve twigs up the bole, laid once a device
const TWIG = [];
for (let i = 0; i < FRONDS; i++) {
  const a = i * 2.4, r = 0.03 + 0.045 * ((i * 7) % 5) / 4, y = 0.1 + 0.46 * i / (FRONDS - 1);
  TWIG.push([[Math.cos(a) * r * 0.5, y, Math.sin(a) * r * 0.5], [Math.cos(a) * (r + 0.035), y + 0.1, Math.sin(a) * (r + 0.035)]]);
}
const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const V0 = new THREE.Vector3(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), M0 = new THREE.Matrix4(), PURE = new THREE.Vector3(0, 1, 0);
const TINT = new THREE.Color();

// ---- the frame's parts, near her: small functions that take only objects (nothing they work out is boxed on the way)
function boughs(D, dev, v, f) {
  const st = dev.st, s = v.s, n = v.n, dt = f.dt, live = st.on !== false ? c01(dev.pw * 5) : 0, run = live * dev.pwK;
  // 3. the boughs: high, stirring; a new dose brings them down in ten seconds to the outside of each upper arm, over the
  // sleeve; two seconds; up again in six.  Bound, they hang where the pin holds them
  const dose = st.dose | 0, m = D._model(f.occ[0]);
  if (n.dose < 0 || dose < n.dose) n.dose = dose;
  if (dose > n.dose) { n.dose = dose; if (m) s.down = 0.001; }
  s.bind += ((st.bind ? 1 : 0) - s.bind) * (1 - Math.exp(-dt * 3));
  if (s.down >= 0) {                                                  // (stopped, dark or bound: their tendons draw them home the way they came)
    if (s.down < 10) s.down += run > 0 && !st.bind ? dt * run : -0.5 * dt; else s.down += dt * (0.25 + 0.75 * run);
    if (s.down > 18 || s.down < 0) s.down = -1.01;
  }
  const k = s.down < 0 ? 0 : s.down < 10 ? smooth(s.down / 10) : s.down < 12 ? 1 : 1 - smooth((s.down - 12) / 6);
  const free = run * (1 - s.bind);
  for (let i = 0; i < 2; i++) {
    const sg = i ? 1 : -1, w = v.wrist[i], h = v.high[i], a = v.arm[i];
    if (m && k > 0) {
      const j = i ? m.j.shoulderR : m.j.shoulderL;
      V0.x = sg * (m.B.armW * 0.5 + 0.4); V0.y = -3; V0.z = 0; j.localToWorld(V0); D._toLocal(dev, V0, a);
    }
    const t = f.t * (i ? 0.31 : 0.27) + dev.seed;
    const hx = h.x + Math.sin(t * TAU * 0.5) * 0.05 * free, hy = h.y + Math.sin(t * 2.3 + i) * 0.045 * free + 0.12 * s.bind, hz = h.z + Math.cos(t * 1.9) * 0.05 * free;
    // (the claw's root stops a thorn's length outside her sleeve and a little over it: the glass alone goes on)
    w.x = hx + (a.x + sg * 0.225 - hx) * k; w.y = hy + (a.y + 0.2 - hy) * k + 0.1 * Math.sin(Math.PI * k); w.z = hz + (a.z - 0.02 - hz) * k;
    D._ik(v.shoulder[i], w, L1, L2, v.pole[i], v.elbow[i]);
    const p = v.tip[i], q = 1 - k;
    let dx = -sg * 0.75 * k - sg * 0.28 * q, dy = -0.66 * k - 0.94 * q, dz = 0.06 * k - 0.18 * q;
    const l = L3 / Math.sqrt(dx * dx + dy * dy + dz * dz);
    p.x = w.x + dx * l; p.y = w.y + dy * l; p.z = w.z + dz * l;
    const B = v.limbDv.uBones, o = i * 3;
    D._spanM(B[o], v.shoulder[i], v.elbow[i], 1); D._spanM(B[o + 1], v.elbow[i], w, 1); D._spanM(B[o + 2], w, p, 1);
    // the thorn itself: from inside the claw to its point
    V1.x = w.x + dx * l * 0.42; V1.y = w.y + dy * l * 0.42; V1.z = w.z + dz * l * 0.42;
    D._spanM(M0, V1, p, 0.034); v.gems.setMatrixAt(FRONDS + VIALS + i, M0);
  }
}

function wheel(D, dev, v, f) {
  const st = dev.st, s = v.s, n = v.n, dt = f.dt;
  // 4. the wheel: one tick a vial, a tooth's kick at its end; the vials ride it, black with an amber heart
  const vi = Math.min(VIALS, Math.max(0, st.vi | 0));
  if (vi !== n.vi) { if (n.vi >= 0) v.tick++; n.vi = vi; n.turn = 9; }
  const want = -vi * TAU / VIALS; s.turn += (want - s.turn) * (1 - Math.exp(-dt * 5));
  if (Math.abs(s.turn - n.turn) > 1e-3) {
    n.turn = s.turn;
    const c = Math.cos(s.turn), q = Math.sin(s.turn), e = v.limbDv.uBones[6].elements;
    e[0] = c; e[1] = q; e[4] = -q; e[5] = c; e[12] = HUB[0]; e[13] = HUB[1]; e[14] = HUB[2];
    for (let i = 0; i < VIALS; i++) {
      const a = s.turn + i / VIALS * TAU, x = Math.cos(a), y = Math.sin(a), has = i < vi;
      V0.x = HUB[0] + x * 0.05; V0.y = HUB[1] + y * 0.05; V0.z = HUB[2] - 0.015; V1.x = HUB[0] + x * (has ? 0.2 : 0.052); V1.y = HUB[1] + y * (has ? 0.2 : 0.052); V1.z = V0.z;
      if (has) D._spanM(M0, V0, V1, 0.05); else D._spanM(M0, V0, V1, 0.002);
      v.gems.setMatrixAt(FRONDS + i, M0);
    }
  }
  v.gems.instanceMatrix.needsUpdate = true;
  // 5. the galls, slack when spent; the pin, home when bound
  s.gall += (c01(st.gall) - s.gall) * (1 - Math.exp(-dt * 1.5));
  if (Math.abs(s.gall - n.gall) > 2e-3) {
    n.gall = s.gall;
    for (let i = 0; i < 3; i++) {
      const e = v.limbDv.uBones[7 + i].elements, g = 0.7 + 0.5 * s.gall, y = g * (0.55 + 0.45 * s.gall);
      e[0] = g; e[5] = y; e[10] = g; e[12] = GALLS[i][0]; e[13] = GALLS[i][1]; e[14] = GALLS[i][2];
    }
  }
  if (Math.abs(s.bind - n.pin) > 2e-3) { n.pin = s.bind; const e = v.limbDv.uBones[10].elements; e[12] = PIN[0] - 0.42 * (1 - s.bind); e[13] = PIN[1] + 0.1 * (1 - s.bind); e[14] = PIN[2]; }
}

function bole(D, dev, v, f) {
  const st = dev.st, s = v.s, n = v.n, dt = f.dt, live = st.on !== false ? c01(dev.pw * 5) : 0, run = live * dev.pwK;
  // 6. the press: the column climbs with what the fronds hold and stirs in strokes; the coral goes gold twig by twig
  s.press += ((st.press ? 1 : 0) * run - s.press) * (1 - Math.exp(-dt * 1.2));
  s.fr += (c01(st.fr) - s.fr) * (1 - Math.exp(-dt * 0.9));
  s.stroke += dt * TAU * 0.5 * s.press; if (s.stroke > 6283) s.stroke -= 6283.185307179586;
  v.col.uLevel = 0.12 + 0.72 * Math.max(s.press * (0.9 + 0.04 * Math.sin(s.stroke)), 0.75 * s.fr);
  v.col.uFlow = 0.05 + 0.5 * s.press; v.col.uBub = 0.1 + 0.5 * s.press;
  v.col.uI += glowStep((0.08 + 0.34 * s.press + 0.22 * s.fr) * (0.25 + 0.75 * live) * dev.glowK - v.col.uI);
  v.gem.uI += glowStep((0.25 + 0.4 * s.press + 0.25 * s.fr) * (0.25 + 0.75 * live) * dev.glowK - v.gem.uI);
  if (Math.abs(s.fr - n.gold) > 4e-3 || n.tip !== (s.down >= 12 ? 1 : 0)) {
    n.gold = s.fr; n.tip = s.down >= 12 ? 1 : 0;
    const C = v.gems.instanceColor.array;
    for (let i = 0; i < FRONDS; i++) { const g = c01(s.fr * FRONDS - i), o = i * 3; C[o] = COLD[0] + (GOLD[0] - COLD[0]) * g; C[o + 1] = COLD[1] + (GOLD[1] - COLD[1]) * g; C[o + 2] = COLD[2] + (GOLD[2] - COLD[2]) * g; }
    for (let i = FRONDS; i < FRONDS + VIALS; i++) { const o = i * 3; C[o] = BLACK[0]; C[o + 1] = BLACK[1]; C[o + 2] = BLACK[2]; }
    const T = n.tip ? CLEAR : AMBER;                                // (the drop is spent: clear glass till they are up again)
    for (let i = FRONDS + VIALS; i < FRONDS + VIALS + 2; i++) { const o = i * 3; C[o] = T[0]; C[o + 1] = T[1]; C[o + 2] = T[2]; }
    v.gems.instanceColor.needsUpdate = true;
  }
}

function ties(D, dev, v, f) {
  const st = dev.st, s = v.s, live = st.on !== false ? c01(dev.pw * 5) : 0, m = D._model(f.occ[0]);
  // 7. the glyph: cut and all but dark until the boughs are bound
  const cl = st.clue ? st.clue.bind : null, tok = Array.isArray(cl) && cl.length === 3 ? (cl[0] | 0) * 36 + (cl[1] | 0) * 6 + (cl[2] | 0) : -1;
  if (tok !== v.wordN && v.mark.uI < 0.03) { v.wordN = tok; v.word[0] = tok < 0 ? 222 : tok; setWord(v.mark, v.word); }
  v.mark.uI += glowStep((tok === v.wordN && tok >= 0 ? 0.42 + 0.5 * s.bind : 0) * (0.25 + 0.75 * live) * dev.glowK - v.mark.uI);
  // 8. what lies on her: a tendon over each wrist, and the line
  const T = v.ties;
  if (m) {
    const cu = D._cuffPoints(m, v);
    for (let i = 0; i < 2; i++) {
      // (a hoop of tendon: up from the rest's outer edge, over her sleeve's end, down to its inner edge)
      const c = cu[i], a = v.a, b = v.b, w = v.c;
      w.x = c.pos.x; w.y = c.pos.y; w.z = c.pos.z; D._toLocal(dev, w, w);
      a.x = w.x - c.r - 0.035; b.x = w.x + c.r + 0.035; a.y = b.y = Math.min(0.83, w.y - 0.02); a.z = b.z = w.z;
      v.rise.y = w.y + c.r * 1.35 - a.y; D._toWorld(dev, a); D._toWorld(dev, b);   // (the hoop's height as a vector)
      T.set(i, a, b, -1, 0.011, v.rise);
    }
    if (st.line) { V2.x = 0; V2.y = -m.B.lowerArm * 0.12; V2.z = -m.B.armD * 0.5; m.j.elbowL.localToWorld(V2); v.inner.copy(V2); }
    if (s.tmp > 0.2) D._raise(m, 0.45);
  } else { T.hide(0); T.hide(1); }
  // (drawn out, its tip runs back from her arm into the root's mouth and is gone; put in, it comes the same way)
  s.line += ((m && st.line ? 1 : 0) - s.line) * (1 - Math.exp(-f.dt * 2.2));
  if (s.line > 0.04) {
    const a = v.a, q = s.line > 0.985 ? 1 : s.line;
    a.x = LINE_AT[0]; a.y = LINE_AT[1]; a.z = LINE_AT[2]; D._toWorld(dev, a);
    V2.x = a.x + (v.inner.x - a.x) * q; V2.y = a.y + (v.inner.y - a.y) * q; V2.z = a.z + (v.inner.z - a.z) * q;
    T.set(2, a, V2, 0.1, 0.008);
  } else T.hide(2);
  T.commit();
}

const KIND = {
  tier: 'standard', at: [0, 1.4, 0.4], low: -0.1, far: true, batch: true, ownGlow: true,
  seats: [seat(SEAT[0], SEAT[1], SEAT[2])], pose: 'thorn',
  standin: { on: 'endure', off: 'doze', mix: [['drift', 0.2], ['haze', 0.1]] },
  demo: { st: { tmp: 0.45, fan: 0.5, dose: 1, press: 0, fr: 0.35, vi: 3, bind: 0, gall: 1, line: 1, clue: { bind: [2, 4, 1] } },
    st2: { tmp: 0.87, fan: 1, dose: 2, press: 1, fr: 0.9, vi: 5, bind: 0, gall: 0.3, line: 1, clue: { bind: [2, 4, 1] } }, occ: 1 },
  reads: ['on', 'tmp', 'fan', 'dose', 'press', 'fr', 'vi', 'bind', 'gall', 'line'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [2.35, 7.2, 0.06, 0.62, 2.5], detail: [0.5, 1.35, 0.35, 1.9, 0.75, 0.08], cam: [5, 2, -0.1],
  beacons: [[0, 0.1, 0.8, 2.2, '#ff5a1a', (d) => 0.25 + 0.6 * c01(d.st.tmp)], [0, 3.0, 0.6, 1.6, 'glow']],
  pick: [[-0.8, 0, -0.95, 0.95, 1.5, 1.5], [-0.5, 1.5, 0.3, 0.95, 3.6, 1.6], [-1.9, 3.3, -0.9, 1.9, 4.8, 1.7]],
  service: { refill: ['reach_up', [0.62, 1.94, 0.6], 'canister'], elute: ['tap', [0.9, 1.3, 0.6], 'flask'], collect: ['lift', [-0.8, 1.16, 0.46], 'serum_vial'],
    unjam: ['lever', [0.5, 1.7, 0.75]], _: ['tend', [-0.6, 0.9, 0.7]] },
  sound: { r: 16, fn: 'thorn' },

  parts(q) {
    const far = q < 0.7, h = far ? q : 0.75, chitin = [], bone = [], glow = [];
    // the trunk: five buttresses that wind up it, a knuckle every third of a metre
    chitin.push(tubeGrid(TRUNK, (t, a) => trunkR(t) * (1 + 0.24 * Math.cos(5 * a) - 0.07 * Math.cos(10 * a)) * (1 + 0.09 * Math.pow(Math.max(0, Math.cos(t * 4.7 / 0.33 * Math.PI)), 6)),
      { radial: far ? 10 : 17, segs: far ? 5 : 9, twist: 2.3, q: 1, cap: true }));
    // the ridge: one band of bone winding once round it from the roots to the crown (what the eye keeps at night)
    const wind = [];
    for (let i = 0; i <= 14; i++) {
      const t = 0.03 + 0.95 * i / 14, f = frameAt(TRUNK, t), a = -1.1 + 5.4 * t, r = trunkR(t) * 1.08, c = Math.cos(a), s = Math.sin(a);
      wind.push([f.P.x + (f.N.x * c + f.B.x * s) * r, f.P.y + (f.N.y * c + f.B.y * s) * r, f.P.z + (f.N.z * c + f.B.z * s) * r]);
    }
    bone.push(sweep(wind, (t) => 0.05 * (1 - 0.65 * t) * (0.8 + 0.35 * Math.abs(Math.sin(t * 16))), { radial: far ? 4 : 6, nseg: far ? 12 : 28, cap: true }));
    // the roots, their seams of ember, the fork of the lap
    ROOTS.forEach(([p, r], i) => {
      if (far && (i === 2 || i === 3)) return;
      chitin.push(tubeGrid(p, rootR(r), { radial: far ? 5 : 7, segs: far ? 4 : 6, q: 1, grain: 'along' }));
      glow.push(seam(p, r, i < 4 ? [0, 0.98, i % 2 ? -0.2 : 0.2] : [i === 4 ? -0.75 : 0.75, 0.66, 0], far ? 0.5 : 1));
      if (i >= 4 || !far) glow.push(seam(p, r, i < 4 ? [0.3, 0.6, -0.74] : [i === 4 ? 0.5 : -0.5, 0.86, 0], far ? 0.5 : 1));
    });
    if (!far) { bone.push(tendonWrap(ROOTS[0][0], 0.34, 0.46, 0.105, { turns: 3, q: 0.6 })); }
    // the lap: three thin roots that run under the floor's skin and rise beneath her, the hide pad (no wider than her
    // skirt falls) and her back's pad leaned with her: the library's couch
    const c = seatGeo('couch', { q: far ? 0.3 : 0.6, seed: 5 });
    for (const [x, z, k] of [[-0.17, -0.3, 1], [0.14, -0.14, 0.9], [0.19, -0.42, 0.8]]) {
      chitin.push(sweep([[x * 0.3, 0.02, 0.5], [x * 1.3, 0.03, 0.06], [x * 1.45, 0.2, z * 0.7], [x * 0.9, 0.36, z], [x * 0.7, 0.46, z]], (t) => k * (0.034 + 0.02 * Math.pow(Math.abs(2 * t - 1), 3)), { radial: far ? 3 : 5, nseg: far ? 4 : 8, knot: 0.25, cap: true }));
    }
    chitin.push(c.pad.scale(0.88, 1, 0.8).translate(0, SEAT[1] - 0.575, SEAT[2] - 0.09));
    if (c.backPad) chitin.push(c.backPad.scale(1, 0.72, 1).rotateX(LEAN - 0.1).translate(0, 0.62, SEAT[2] + 0.4));
    c.frame.dispose(); if (c.back) c.back.dispose();
    // the opened ribs that hold her back: out of the trunk, round, and into the lap's rim; three a side, none alike
    for (const [s, y, w, drop] of [[-1, 0.98, 0.04, 0.25], [1, 1.04, 0.036, 0.31], [-1, 1.32, 0.03, 0.16], [1, 1.36, 0.034, 0.2], [-1, 1.62, 0.024, 0.06], [1, 1.58, 0.022, 0.02]]) {
      const t = (y + 0.08) / 4.6, a = at(t);
      bone.push(ribBand([[a[0] + s * 0.18, a[1], a[2] - 0.14], [s * 0.5, y + 0.05, 0.92], [s * 0.6, y - drop * 0.4, 0.6], [s * (y < 1.2 ? 0.52 : 0.5), y - drop, y < 1.2 ? 0.2 : 0.62]], w, { q: h, k: 0.62, tip: 0.5, keelSide: s, up: [0, 1, 0], segs: far ? 6 : 10 }));
    }
    // the rests for her forearms and the rail under her feet, out of the side roots
    for (const s of [-1, 1]) {
      bone.push(ribBand([[s * 0.52, 0.72, 0.22], [s * 0.48, 0.76, -0.06], [s * 0.435, 0.85, -0.32], [s * 0.42, 0.8, -0.45], [s * 0.43, 0.72, -0.5]], 0.05, { q: h, tip: 0.2, keel: 0, up: [0, 1, 0] }));
      chitin.push(sweep([[s * 0.66, 0.36, 0.1], [s * 0.6, 0.58, 0.06], [s * 0.49, 0.725, 0.02]], (t) => 0.05 - 0.018 * t, { radial: far ? 4 : 6, nseg: 4 }));
    }
    chitin.push(longBone([-0.62, 0.43, -0.735], [0.63, 0.435, -0.745], { q: far ? q : 0.6, r: 0.043, ends: 1.4, knobs: 3, bow: 0.01, seed: 6 }));
    // the crown: a knuckled collar of bone the boughs hang from, a stalk and three fingers a fan
    const hub = at(0.665);
    bone.push(tubeGrid(pathArc([hub[0], 2.7, hub[2] + 0.02], 0.215, 0, TAU, 14, 'y'), (t, a) => 0.052 * (1 + 0.45 * Math.pow(Math.abs(Math.sin(t * TAU * 3.5)), 5)) * (1 + 0.2 * Math.cos(3 * a)), { closed: true, radial: far ? 4 : 6, nseg: far ? 9 : 26, q: 1 }));
    bone.push(ridged(at(0.99), 0.13, 0.17, 6, q));
    FANS.forEach((f, i) => {
      const a = at(f.t);
      chitin.push(sweep([a, [(a[0] + f.bend[0]) / 2, (a[1] + f.bend[1]) / 2 + 0.1, (a[2] + f.bend[2]) / 2], f.bend], (t) => 0.1 - 0.045 * t, { radial: far ? 4 : 7, nseg: far ? 3 : 6, knot: 0.2 }));
      if (!far) chitin.push(ridged(f.bend, 0.085, 0.13, 5, 0.8));
      f.tips.forEach((tip, k) => {
        const broken = i === 2 && k === 0, p = finger(f, tip, broken ? 0.35 : 1);
        (k === 1 ? bone : chitin).push(ribBand(p, 0.034 - 0.004 * i, { q: h, tip: 0.12, head: 1.5, segs: far ? 5 : 7, up: [0, 1, 0] }));
        if (broken && !far) bone.push(tendonWrap(p, 0.5, 0.9, 0.024, { turns: 4, q: 0.6 }));
      });
    });
    // short thorns on the trunk's sides, away from her
    if (!far) for (let i = 0; i < 9; i++) {
      const t = 0.34 + 0.055 * i, f = frameAt(TRUNK, t), a = i * 2.2 + 0.4, c1 = Math.cos(a), s1 = Math.sin(a), n = [f.N.x * c1 + f.B.x * s1, f.N.y * c1 + f.B.y * s1, f.N.z * c1 + f.B.z * s1], r = trunkR(t);
      if (n[2] < 0.1) continue;
      chitin.push(sweep([[f.P.x + n[0] * r * 0.8, f.P.y + n[1] * r * 0.8, f.P.z + n[2] * r * 0.8], [f.P.x + n[0] * (r + 0.09), f.P.y + n[1] * (r + 0.09) + 0.01, f.P.z + n[2] * (r + 0.09)], [f.P.x + n[0] * (r + 0.17), f.P.y + 0.07, f.P.z + n[2] * (r + 0.17)]],
        (u) => 0.036 * (1 - 0.95 * u), { radial: 5, nseg: 4 }));
    }
    // her right: the limb that holds the bole, the cage of four claws round it, the white coral inside
    const [bx, by, bz] = BOLE, limb = [[0.22, 0.52, 1.02], [0.6, 0.62, 0.98], [bx + 0.04, 0.86, bz + 0.04], [bx, by + 0.03, bz]], back = [[bx, by + BOLE_H - 0.03, bz], [bx - 0.03, by + BOLE_H + 0.2, bz + 0.12], [0.42, 2.12, 1.14], [0.1, 2.24, 1.22]];
    for (const [p, r] of [[limb, 0.075], [back, 0.052]]) {
      chitin.push(sweep(p, (t) => r * (1 + 0.35 * Math.exp(-((t / 0.12) ** 2)) + 0.3 * Math.exp(-(((1 - t) / 0.12) ** 2))), { radial: far ? 4 : 8, nseg: far ? 6 : 12, knot: far ? 0 : 0.2, q: 1 }));
    }
    bone.push(ridged([bx, by - 0.03, bz], 0.13, 0.12, 7, q, -1), ridged([bx, by + BOLE_H + 0.02, bz], 0.1, 0.12, 6, q));
    for (let i = 0; i < 4; i++) {
      const a = i / 4 * TAU + 0.55, p = (r, y, d = 0) => [bx + Math.cos(a + d) * r, by + y, bz + Math.sin(a + d) * r];
      bone.push(ribBand([p(0.07, -0.03), p(BOLE_R + 0.035, 0.14, 0.1), p(BOLE_R + 0.04, 0.4, 0.3), p(0.1, 0.62 + 0.03 * i, 0.45)], 0.022, { q: h, tip: 0.35, up: [0, 1, 0], segs: far ? 6 : 12 }));
    }
    if (!far) bone.push(coral({ q: 0.4, h: 0.42, r: 0.016, depth: 2, branch: 4, seed: 13 }).translate(bx, by + 0.03, bz));
    else glow.push(sweep([[bx, by + 0.1, bz], [bx, by + 0.55, bz]], 0.05, { radial: 4, nseg: 2 }));
    // her left: the limb of the wheel and its pawl
    chitin.push(sweep([[-0.24, 0.62, 1.04], [-0.66, 0.78, 0.98], [HUB[0] - 0.02, 1.06, 0.84], [HUB[0], HUB[1], HUB[2] + 0.06]], (t) => 0.07 - 0.03 * t, { radial: far ? 4 : 7, nseg: far ? 4 : 9, knot: 0.22 }));
    if (!far) bone.push(ribBand([[HUB[0] - 0.02, 1.0, 0.84], [HUB[0] - 0.16, 1.06, 0.68], [HUB[0] - 0.13, HUB[1] - 0.06, HUB[2]]], 0.016, { q: 0.6, tip: 0.4 }), tendonWrap([[-0.66, 0.78, 0.98], [HUB[0] - 0.02, 1.06, 0.84]], 0.1, 0.7, 0.056, { turns: 3, q: 0.6 }));
    // (48 m off the boughs are part of the crown: always high)
    if (far) for (let s = 0; s < 2; s++) { const sg = s ? 1 : -1, el = [sg * 1.05, 3.05, 0.5]; bone.push(sweep([SHOULDER[s], el, HIGH[s], [HIGH[s][0], HIGH[s][1] - 0.3, HIGH[s][2]]], (t) => 0.05 * (1 - 0.7 * t), { radial: 4, nseg: 7 })); }
    return { base: { chitin, bone, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp), pl = FLUIDS.plasma;
    shapes(S.g);
    v.fanDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.24, 0.12, 0.075), uAlpha: 0.78, uVeinC: rawCol(0.62, 0.2, 0.06), uVein: 0.8, uInnerC: rawCol(1.0, 0.36, 0.1), uInner: 0.05, uSeed: dev.seed % 13, uPh: 0, uAmp: 0.02, uK: 1.3 });
    const fans = D._mesh(S.g.thornFans, S.m.mv('membF', 'BREATHE'), v.fanDv, v.grp);
    fans.renderOrder = 9; D._farGeo(v, fans, S.g.thornFansFar);
    // every bone that moves, in one draw: two boughs of three pieces, the wheel, the galls, the pin
    const bones = []; for (let i = 0; i < 24; i++) bones.push(new THREE.Matrix4());
    v.limbDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uFloorY: dev.u.uFloorY === undefined ? -1e4 : dev.u.uFloorY, uBones: bones };
    D._mesh(S.g.thornLimbs, S.m.mv('bone', 'SKIN'), v.limbDv, near).frustumCulled = false;
    // the column behind the coral, the glass and the gold (thorns, vials, twigs: one draw of spindles)
    v.col = { uLL: dev.u.uLL, uC0: rawCol(...pl[0]), uC1: rawCol(...pl[1]), uC2: rawCol(...pl[2]), uLevel: 0.3, uSep: 0, uFlow: 0.1, uBub: 0.3, uI: 0.1, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.5 };
    const col = D._mesh(S.g.thornColumn, S.m.fluid, v.col, near); col.position.set(BOLE[0], BOLE[1], BOLE[2]); col.renderOrder = 8;
    v.gem = { uLL: dev.u.uLL, uColor: rawCol(1, 1, 1), uI: 0.35 };
    v.gems = D._inst(S.g.thornSpindle, S.m.cryst, v.gem, FRONDS + VIALS + 2, near, true);
    for (let i = 0; i < FRONDS; i++) {
      const [a, b] = TWIG[i];
      D._spanM(M0, V0.set(BOLE[0] + a[0], BOLE[1] + a[1], BOLE[2] + a[2]), V1.set(BOLE[0] + b[0], BOLE[1] + b[1], BOLE[2] + b[2]), 0.036);
      v.gems.setMatrixAt(i, M0); v.gems.setColorAt(i, TINT.setRGB(COLD[0], COLD[1], COLD[2], THREE.LinearSRGBColorSpace));
    }
    v.gems.instanceMatrix.needsUpdate = true;
    // the bind lock's composite glyph, cut in the trunk over her head; it burns while the boughs are bound
    v.mark = { uColor: rawCol(1.0, 0.5, 0.16), uI: 0, uCells: 1, uTw: 0 }; v.word = [0]; setWord(v.mark, v.word); v.wordN = -1;
    const mk = D._mesh(S.g.quad, S.m.glyph, v.mark, near);
    mk.position.set(MARK[0], MARK[1], MARK[2] - 0.06); mk.rotation.set(0, Math.PI, 0, 'YXZ'); mk.scale.setScalar(0.24);
    // world space, near only: two soft tendons over her wrists and the root's line to her left elbow
    v.ties = D._flex(3, 7, 4, S.m.sinew, dev.u, v.att);
    v.shoulder = SHOULDER.map((p) => new THREE.Vector3(...p)); v.high = HIGH.map((p) => new THREE.Vector3(...p));
    v.pole = [new THREE.Vector3(-0.8, 0.7, 0.15), new THREE.Vector3(0.8, 0.62, 0.15)];
    v.wrist = [new THREE.Vector3(...HIGH[0]), new THREE.Vector3(...HIGH[1])]; v.arm = [new THREE.Vector3(-0.42, 1.1, 0.1), new THREE.Vector3(0.42, 1.1, 0.1)];
    v.elbow = [new THREE.Vector3(), new THREE.Vector3()]; v.tip = [new THREE.Vector3(), new THREE.Vector3()];
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.c = new THREE.Vector3(); v.rise = new THREE.Vector3(0, 0.1, 0); v.inner = new THREE.Vector3();
    v.s = { tmp: 0.01, fan: 0.01, ph: 0.01, beat: 0.01, fr: 0.01, press: 0.01, bind: 0.01, gall: 0.99, turn: 0.01, down: -1.01, stroke: 0.01, crack: 0.01, line: 0.01 };
    v.n = { dose: -1, vi: -1, gold: -1, gall: -1, turn: 9, pin: -1, tip: -1 };
    v.hue = null; v.ember = null; v.tick = 0; v.heard = 0; v.leaf = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, n = v.n, dt = f.dt, live = st.on !== false ? c01(dev.pw * 5) : 0, run = live * dev.pwK;
    const lit = (0.25 + 0.75 * live) * dev.glowK, cfg = dev.cfg;
    // 1. her fever, in the roots: a slow swell of light, a sixth up and down
    s.tmp += (c01(st.tmp) - s.tmp) * (1 - Math.exp(-dt * 0.6));
    dev.ph += TAU * 0.4 * dt * live; if (dev.ph > 6283) dev.ph -= 6283.185307179586;
    const pulse = 1 + 0.15 * Math.sin(dev.ph), warm = (0.16 + 0.62 * s.tmp) * pulse * lit;
    // (the one tree in the hive with a fire of its own colour, its cosmetic `ember`, unless the player gave the whole device a hue)
    if (v.hue !== dev.look.hue || v.ember !== cfg.ember) { v.hue = dev.look.hue; v.ember = cfg.ember; setHex(dev.u.uGlowC, v.hue === HIVE_GLOW ? v.ember : v.hue, EMBER); }
    if (v.gdv) v.gdv.uI += glowStep(warm - v.gdv.uI);
    v.fanDv.uInner += glowStep((0.05 + 0.32 * s.tmp) * 2 * c01(cfg.leaf, 0.5) * lit - v.fanDv.uInner);   // (the cosmetic `leaf`)
    // 2. the leaves: a sleeper's breath, or a fan
    s.fan += (c01(st.fan) * run - s.fan) * (1 - Math.exp(-dt * 0.9));
    s.beat += dt * live * TAU * (0.09 + 0.55 * s.fan); if (s.beat > 6283) s.beat -= 6283.185307179586;
    v.fanDv.uPh = s.beat; v.fanDv.uAmp = (0.018 + 0.1 * s.fan) * (0.3 + 0.7 * run);
    if (!f.full) return;
    boughs(D, dev, v, f); wheel(D, dev, v, f); bole(D, dev, v, f); ties(D, dev, v, f);
  },
};
export default KIND;

// ---- its voice: the leaves (a dry rustle at each beat), the crackle of the roots, the press's slow stroke, the wheel's tick
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), hum = c.createOscillator(), hg = c.createGain();
    hum.type = 'sine'; hum.frequency.value = 46 + dev.seed % 4; hg.gain.value = 0; gain.gain.value = 0;
    hum.connect(hg); hg.connect(gain); gain.connect(au.master); hum.start();
    dev.snd = { gain, hg, nodes: [hum, hg, gain] };
  }
  const s = v ? v.s : null, S = dev.snd, t = c.currentTime;
  S.gain.gain.setTargetAtTime(k, t, 0.2);
  S.hg.gain.setTargetAtTime(0.03 + (s ? 0.09 * s.press * (0.5 + 0.5 * Math.sin(s.stroke)) : 0), t, 0.15);
  const e = au.vol.effects;
  if (!s || e <= 0.01) return;
  const beat = Math.floor(s.beat / Math.PI);                            // (a rustle down, a rustle up: louder as they fan harder)
  if (beat !== v.leaf) { v.leaf = beat; if (s.fan > 0.05) au._burst(beat & 1 ? 2400 : 1900, 0.42, 0.055 * s.fan * k / e, 0.7); }
  s.crack -= f.dt * (0.25 + 2.2 * s.tmp) * dev.pwK;                     // the roots tick as they heat and cool
  if (s.crack <= 0) { s.crack = 0.35 + ((f.t * 7.31) % 1) * 1.3; au._burst(900 + ((f.t * 3.7) % 1) * 1500, 0.02, 0.035 * k / e, 6); }
  if (v.tick !== v.heard) { v.heard = v.tick; au._burst(2300, 0.03, 0.07 * k / e, 9); }
}

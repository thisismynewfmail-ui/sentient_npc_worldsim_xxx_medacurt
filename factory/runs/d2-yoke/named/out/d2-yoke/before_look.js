// kind_yoke.js - the Twin Yoke: one dead thing, buried to the brows in the well. Its skull is the pivot; out of the crown a
// neck of vertebrae carries the beam, twelve metres of one spine; at each end a jawbone hangs from two cords and lies across
// a woman's shoulders. The beam's rocking works the skull's own lower jaw, the jaw pumps, and the water comes out of the
// mouth into a trough and round through two throats to three caged cisterns behind the skull.
//
// WHAT EACH PART SHOWS: the beam's swing - st.sr (level: st.lock); its reach - st.bias; the bars - who stands there, and
// how deep she bends (st.car: who carries for both); the jaw and the piston - the pump at work; the water from the mouth -
// that it delivers (none when st.vlv); the cisterns - st.cis; the sockets' light - the deck's power and the Looks.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, tubeGrid, spineColumn, rootFlare, boneKnot, tendonWrap, ribBand, longBone, frameAt,
  knuckles, pathArc } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { BEND } from './pose_yoke.js';                      // (how deep she bends: the bar follows her shoulders)
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan, metres: x east, y up from the anchor cell's floor, z south (the stand and the skull's face are north, -z)
const BY = 2.36;                                   // the beam's axis at the pivot
const END = 6.0;                                   // half the beam: the women stand right under its ends
const HC = [0, 1.08, -0.08], HR = [0.72, 0.74, 0.82];      // the cranium
const ORB = [0.33, 1.13, -0.66];                   // an eye socket's middle (the other mirrored)
const MORE = [[0.17, 1.47, -0.66, 0.1], [0.5, 1.4, -0.42, 0.085]];      // the two smaller pairs: x, y, z, how wide
const HINGE = [0, 0.74, 0.02];                     // the lower jaw's hinge
const MOUTH = [0, 0.6, -1.08], TROUGH = [0, 0.3, -1.22];
const WELL = [0, 0, -0.78];
const CIS = [[-1.18, 0.74, 1.42, 0.27], [0.04, 1.12, 1.98, 0.3], [1.14, 0.8, 1.2, 0.25]];     // x, z, height, radius
const THETA = 0.024;                               // the swing at the hive's bias (rad)
const HANG = 1.3, STAND_SH = 1.2;                  // an empty bar's height; a middling woman's shoulders over the floor
const PX0 = 0.05, HALF0 = 0.27;                    // the bar is drawn for this many metres a skin pixel, and this half width
const mir = (p) => [-p[0], p[1], p[2]];
const dip = (x) => -0.012 * x * x * 0.25;          // the beam droops a little toward its ends

// the cranium: an egg with the face pressed into it - three pairs of sockets, no two alike - and a seam down the crown
function cranium(q) {
  const n = q < 0.7 ? 10 : 18, prof = [];
  for (let i = 0; i <= n; i++) { const a = -1.12 + (i / n) * (Math.PI / 2 + 1.12); prof.push([Math.max(0.001, Math.cos(a)), Math.sin(a)]); }
  const g = latheX(prof, { q: 1, seg: q < 0.7 ? 18 : 32 });
  const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), y = P.getY(i), z = P.getZ(i), front = Math.max(0, -z);
    const plate = Math.max(0, y + 0.1) * (z > -0.75 ? 1 : 0.3);
    let k = 1 + 0.045 * Math.pow(Math.abs(Math.sin(z * 5.2 + 0.4 * Math.abs(x))), 0.45) * plate - 0.03 * plate;      // bands over the crown, each riding the next
    k += 0.075 * Math.exp(-(x * x) / 0.006) * Math.max(0, y);                                // a keel down the middle
    let X = x * HR[0] * k, Y = y * HR[1] * k, Z = z * HR[2] * k * (z > 0 ? 1.06 : 1);
    X *= 1 - 0.16 * front * Math.max(0, 0.3 - y);                                            // narrowing to the cheek
    for (const s of [-1, 1]) {
      const dx = X - s * ORB[0], dy = Y + HC[1] - ORB[1] - s * dx * 0.45, d2 = (dx * dx) / 0.03 + (dy * dy) / 0.016;
      Z += 0.42 * front * Math.exp(-d2 * d2);                                                 // the socket, pressed deep in
      for (const [ox, oy, , w] of MORE) {                                                     // the two smaller pairs, over and beside them
        const ex = X - s * ox, ey = Y + HC[1] - oy, e2 = (ex * ex + ey * ey) / (w * w);
        Z += 2.4 * w * Math.exp(-e2 * e2);
      }
      X += s * 0.08 * Math.exp(-((Z + 0.3) * (Z + 0.3)) / 0.05 - ((dy + 0.24) * (dy + 0.24)) / 0.012);     // the cheekbone
    }
    P.setXYZ(i, X + HC[0], Y + HC[1], Z + HC[2]);
  }
  g.computeVertexNormals();
  return g;
}
// how far forward the bare egg stands at (x, y): what lies on the face is laid on this
const face = (x, y, off = 0.02) => HC[2] - off - HR[2] * Math.sqrt(Math.max(0, 1 - (x / HR[0]) ** 2 - ((y - HC[1]) / HR[1]) ** 2));
// a U of bone: the tooth row's line at height y, half width w, front at z
const uPath = (w, y, back, front) => [[-w, y, back], [-w * 0.94, y, back + (front - back) * 0.45], [-w * 0.6, y - 0.01, front * 0.9 + back * 0.1], [0, y - 0.02, front],
  [w * 0.6, y - 0.01, front * 0.9 + back * 0.1], [w * 0.94, y, back + (front - back) * 0.45], [w, y, back]];

// a cistern's back wall: bands, each flaring over the one above it
function ridged(r, h, n) {
  const L = [[r * 1.04, 0.18]];
  for (let i = 0; i < n; i++) { const y = 0.2 + h * 0.97 * (i / n), d = h * 0.97 / n; L.push([r * 1.14, y + d * 0.1], [r * 1.03, y + d * 0.92]); }
  return L;
}
// a row of teeth along a jaw's line: long thin prongs of uneven length, the middle ones longest, raked back
function teeth(list, line, dir, far, n) {
  const N = far ? Math.ceil(n / 2) : n;
  for (let i = 0; i < N; i++) {
    const t = (i + 0.5) / N, F = frameAt(line, t), l = (0.1 + 0.07 * Math.sin(Math.PI * t)) * (0.75 + 0.5 * ((i * 5) % 4) / 3), P = F.P;
    list.push(ribBand([[P.x, P.y - dir * 0.03, P.z], [P.x * 1.02, P.y + dir * l * 0.55, P.z - 0.02], [P.x * 0.97, P.y + dir * l, P.z + 0.025]], 0.026, { q: 1, tip: 0.12, head: 1.1, radial: far ? 3 : 5, maxSegs: 4, k: 0.7, seed: i }));
  }
}
// the bar across her shoulders: a jawbone worn from behind, its rami forward over the shoulders, a grip at each end.
// Origin: the middle of the line between her shoulder joints; the grips at (+-HALF0, 1.0 px, -5.2 px)
function bar(q) {
  const w = HALF0, gy = 1.0 * PX0, gz = -5.2 * PX0, far = q < 0.7;
  const u = [[-w * 1.02, gy + 0.07, gz - 0.05], [-w * 1.06, 0.13, -0.1], [-w * 1.12, 0.125, 0.06], [-w * 0.6, 0.12, 0.2], [0, 0.125, 0.235], [w * 0.6, 0.12, 0.2],
    [w * 1.12, 0.125, 0.06], [w * 1.06, 0.13, -0.1], [w * 1.02, gy + 0.07, gz - 0.05]];
  const L = [sweep(u, (t) => 0.034 + 0.014 * Math.cos((t - 0.5) * TAU), { q, radial: far ? 5 : 8, segs: far ? 26 : 18, profile: [[1, 0], [0.7, 0.6], [0, 0.72], [-0.7, 0.6], [-1, 0], [-0.7, -0.5], [0, -0.6], [0.7, -0.5]].reverse() })];
  for (const s of [-1, 1]) {
    L.push(longBone([s * w, gy + 0.085, gz], [s * w, gy - 0.075, gz], { q: far ? 0.3 : 0.5, r: 0.0165, seed: 3 + s }));                   // the grip
    L.push(boneKnot([s * w * 1.12, 0.15, 0.03], 0.05, { q: far ? 0.3 : 0.5, seed: 5 + s }));                                             // the lug its cord is tied to
    if (!far) L.push(knuckles([[s * w * 1.0, 0.13, 0.12], [s * w * 0.5, 0.14, 0.21]], { r: 0.022, out: [0, 0.5, 1], q: 0.35, seed: 9 + s }));
  }
  if (!far) L.push(knuckles([[-0.07, 0.145, 0.235], [0.07, 0.145, 0.235]], { r: 0.028, out: [0, 0.6, 1], q: 0.4, seed: 14 }));
  return mergeX(L);
}
function shapes(g) {
  if (g.yokeBar) return;
  g.yokeBar = bar(1);
  // the cisterns' water: one shape, one level (aT the height fraction in each), and the trough's still surface (always wet)
  const column = (q) => {
    const L = CIS.map(([x, z, h, r]) => latheX([[0, 0], [r * 0.72, 0.01], [r * 0.8, h * 0.3], [r * 0.76, h * 0.7], [r * 0.6, h], [0, h]], { q, seg: 14 }).translate(x, 0.2, z));
    const t = latheX([[0, 0], [0.5, 0.001], [0.5, -0.02]], { q, seg: 16 }); t.scale(1, 1, 0.34); t.translate(TROUGH[0], TROUGH[1] - 0.03, TROUGH[2]);
    const a = t.attributes.aT; for (let i = 0; i < a.count; i++) a.setX(i, 0.001);
    L.push(t);
    return mergeX(L);
  };
  g.yokeWater = column(1); g.yokeWaterFar = column(0.45);
  // the water from the mouth: a twisted sheet falling off the front teeth
  g.yokeSpurt = sweep([[0, 0, 0.08], [0, -0.02, -0.02], [0, -0.14, -0.1], [0, -0.32, -0.13]], (t) => 0.1 - 0.035 * t, { q: 1, segs: 26, radial: 10, profile: FLATTISH, aT: 'frac' });
}
// the floor spine's section, [height, across] (its foot at the floor; wide and high enough to close over a socket block: 0.63 square, 0.625 high)
// and where its rings lie: four to a vertebra, one in the pinch between
const VERTEBRA = [[-0.02, -0.54], [0.36, -0.51], [0.65, -0.37], [0.75, -0.12], [0.75, 0.12], [0.65, 0.37], [0.36, 0.51], [-0.02, 0.54]];
const FLOOR_TS = [0.66];
for (let n = 1; n < 6; n++) FLOOR_TS.push(...(n > 1 ? [n - 0.34] : []), n - 0.18, n + 0.18, n + 0.34, n + 0.5);
for (let i = 0; i < FLOOR_TS.length; i++) FLOOR_TS[i] = (FLOOR_TS[i] - 0.66) / 4.84;
const FLOOR_FAR = [0.66, 5.34, 5.5].map((x) => (x - 0.66) / 4.84);
const BLADE = (a) => [0.34 * Math.cos(a), 1.25 * Math.sin(a)];
const TIP_Y = BY + dip(END);
const FLATTISH = (a) => [Math.cos(a) * 1.5, 0.42 * Math.sin(a) * (1 + 0.35 * Math.cos(a * 5))];

const P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), S0 = new THREE.Vector3(), M0 = new THREE.Matrix4();
const UPV = new THREE.Vector3(0, 1, 0), QS = [new THREE.Quaternion().setFromAxisAngle(UPV, -Math.PI / 2), new THREE.Quaternion().setFromAxisAngle(UPV, Math.PI / 2)];
const SH = ['shoulderL', 'shoulderR'];

const KIND = {
  tier: 'hero',
  at: [0, 1.3, 0],
  origin: [0, 0.0625, 0],                                         // (the middle of the two places: what the tile's g.ax names)
  far: true,
  seats: [[-END, 0.0625, 0, -Math.PI / 2], [END, 0.0625, 0, Math.PI / 2]], pose: 'yoke',
  standin: { on: 'work', off: 'watch', night: 'work', mix: [['talk', 0.2], ['sag', 0.1]] },
  demo: { st: { sr: 14, lock: 0, car: 0, cis: 0.6, vlv: 0, bias: 1 }, st2: { sr: 14, lock: 0, car: 1, cis: 0.85, vlv: 0, bias: 1 }, occ: 2 },
  reads: ['sr', 'lock', 'car', 'cis', 'vlv', 'bias'],
  ownGlow: true,
  budget: { draws: 14, drawsFar: 4, tris: 30000 },
  view: [1.3, 9.4, 0.5, 0.42, 2.5], detail: [0, 0.95, -0.5, 2.9, 0.45, 0.14], cam: [10, 3, -0.15],
  beacons: [[0, ORB[1], ORB[2], 0.9, 'glow'], [0, 1.0, 1.0, 1.4, '#80e0c0', (d) => (0.2 + 0.6 * c01(d.st.cis)) * d.glowK]],
  pick: [[-0.85, 0, -1.45, 0.85, 1.95, 0.9], [-1.5, 0, 0.45, 1.5, 2.3, 1.5], [-6.1, 2.0, -0.2, 6.1, 2.6, 0.2]],
  service: { restart: ['probe', [0.72, 0.5, -1.0], 'wand'], _: ['probe', [0.62, 0.42, -1.1], 'wand'] },
  sound: { r: 22, fn: 'yoke' },

  parts(q) {
    const far = q < 0.7, k = far ? 0.45 : 0.8, bone = [], chitin = [], sinew = [], throat = [], glow = [];
    // ---- the skull
    chitin.push(cranium(q));
    for (const s of [-1, 1]) {
      const m = (p) => (s < 0 ? mir(p) : p);
      // the socket: thorns of bone round it, leaning over the dark; a thread of light far down in the cup
      const W = (a, k2, off) => { const x = ORB[0] + Math.cos(a) * 0.19 * k2, y = ORB[1] + Math.sin(a) * 0.135 * k2 + Math.cos(a) * 0.09 * k2; return [s * x, y, face(x, y, off)]; };
      const nT = far ? 4 : 9;
      for (let i = 0; i < nT; i++) {
        const a = (i / nT) * TAU + 0.35, o = 1.5 + 0.28 * ((i * 7) % 3);
        bone.push(ribBand([W(a, o, -0.01), W(a, 1.2, 0.035), W(a, 0.92, 0.05), W(a, 0.68, 0.0)], 0.036, { q: k, tip: 0.12, head: 1.2, radial: far ? 3 : 5, maxSegs: far ? 3 : 5, keelSide: s, seed: i }));
      }
      if (!far) glow.push(sweep(pathArc([s * ORB[0], ORB[1] - 0.01, ORB[2] + 0.2], 0.07, 0, TAU, 16, 'z'), 0.0095, { q, closed: true, radial: 4, segs: 26 }));
      // the smaller sockets: a claw of three thorns closing on each, a thread of light in the cup
      for (const [ox, oy, , w] of MORE) {
        const at = (a, k2, off) => { const x = ox + Math.cos(a) * w * k2, y = oy + Math.sin(a) * w * k2; return [s * x, y, face(x, y, off)]; };
        for (let i = 0; i < (far ? 1 : 3); i++) { const a = 0.5 + i * 2.2 + ox * 3; bone.push(sweep([at(a, 1.9, -0.01), at(a, 1.35, 0.05), at(a, 0.6, 0.015)], (t) => 0.034 * (1 - 0.82 * t), { q: 1, radial: far ? 3 : 4, nseg: far ? 2 : 4 })); }
        if (!far) { const b = at(0, 0, -0.15); glow.push(sweep(pathArc(b, w * 0.36, 2.4 + s + ox * 4, 4.0 + s + ox * 4, 5, 'z'), (t) => 0.013 * Math.sin(Math.PI * (0.08 + 0.84 * t)), { q: 1, radial: 4, nseg: 5 })); }
      }
      // the cheekbone's arch, thrown wide of the skull
      bone.push(ribBand([m([0.3, 0.83, -0.94]), m([0.6, 0.86, -0.72]), m([0.84, 0.87, -0.32]), m([0.72, 0.94, 0.08])], 0.05, { q: k, tip: 0.7, keelSide: -s, twist: 0.9 }));
      if (!far) sinew.push(tendonWrap([m([0.62, 1.4, -0.05]), m([0.72, 1.0, -0.02]), m([0.6, 0.72, 0.02])], 0.02, 0.98, 0.035, { q: 0.5, turns: 2, a0: s }));
      // ribs over the crown toward the nape, sunk in the black
      for (let i = 0; i < (far ? 2 : 4); i++) {
        const z = -0.32 + 0.26 * i, y = 1.76 - 0.1 * i * i * 0.35;
        bone.push(ribBand([m([0.05, y + 0.05, z]), m([0.38, y - 0.09, z + 0.05]), m([0.67, y - 0.42, z + 0.12]), m([0.74, y - 0.75, z + 0.2])], 0.03, { q: k, tip: 0.25, keelSide: s, seed: i, radial: far ? 3 : 5, maxSegs: far ? 4 : 8 }));
      }
      // roots: the skull holds on to the floor, and two long ones run out to where the women stand
      for (const [a, len, r] of [[0.8, 0.5, 0.075], [1.75, 0.9, 0.085], [2.6, 0.6, 0.07]]) {
        const c = s * Math.sin(a), d = -Math.cos(a), at = (q2, y) => [c * q2, y, d * q2];
        bone.push(sweep([at(0.73, 0.78), at(0.79, 0.4), at(0.92, 0.1), at(1.0 + len * 0.3, 0.02), at(1.0 + len * 0.62, -0.01)], (t) => r * (1 - 0.72 * t), { q, radial: far ? 3 : 5, segs: 8, knot: 0.22 }));
      }
      // the spine in the floor, out to her plate: a vertebra over each of the hall's five sockets a side, a rib clasping it
      chitin.push(sweep([[s * 0.66, 0, 0], [s * 5.5, 0, 0]], (t) => { const x = 0.66 + 4.84 * t, e = Math.abs(x - Math.round(x)); return x > 5.4 ? 0.62 : e > 0.42 ? 0.8 : e > 0.25 ? 1 : 1.07; },
        { q: 1, ts: far ? FLOOR_FAR : FLOOR_TS, radial: 8, profile: VERTEBRA, up: [0, 1, 0] }));
      for (let x = 1; x < 6; x++) {
        const a = 0.07 * Math.sin(x * 2.3 + s), b = s * x;
        if (far && !(x % 2)) continue;
        const rib = [[b + a, -0.02, -0.66], [b + a * 0.7, 0.2, -0.58], [b, 0.5, -0.51], [b - a, 0.76, -0.24], [b - a, 0.82, 0.02], [b - a * 0.6, 0.76, 0.24], [b, 0.5, 0.51], [b + a, -0.02, 0.62]];
        bone.push(sweep(rib, (t) => 0.05 + 0.035 * Math.abs(2 * t - 1) + 0.014 * Math.cos(t * 26), { q: 1, radial: far ? 3 : 5, nseg: far ? 4 : 10 }));
        if (!far) bone.push(sweep([[b - a, 0.8, 0], [b + s * 0.08, 0.99 - 0.03 * x, 0], [b + s * 0.24, 1.08 - 0.06 * x, 0]], (t) => 0.07 * (1 - 0.85 * t), { q: 1, radial: 4, nseg: 3 }));
      }
      // the footplate she stands on
      const foot = latheX([[0, 0.06], [0.36, 0.06], [0.43, 0.035], [0.47, 0], [0.47, -0.01]], { q, seg: 20 }).translate(s * END, 0, 0);
      chitin.push(foot);
      if (!far) for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.3, x = s * END + Math.cos(a) * 0.46, z = Math.sin(a) * 0.46; bone.push(boneKnot([x, 0.03, z], 0.045 + 0.012 * (i % 3), { q: 0.35, seed: 30 + i })); }
      if (!far) glow.push(sweep(pathArc([s * END, 0.056, 0], 0.39, 0, TAU, 24), 0.0045, { q, closed: true, radial: 3, segs: 9 }));
    }
    // ---- the muzzle: a wedge of dark plate; struts of bone from the sockets down to the teeth; the nose an open slit
    bone.push(tubeGrid([[0, 1.08, -0.6], [0, 0.98, -0.86], [0, 0.86, -1.05], [0, 0.78, -1.17]], (t, a) => (0.155 + 0.075 * t) * (1 - 0.34 * Math.cos(2 * a)) * (1 - 0.1 * Math.pow(Math.abs(Math.sin(t * 9 + 0.6)), 0.6)) * (t > 0.62 ? Math.sqrt(Math.max(0.03, 1 - ((t - 0.62) / 0.4) ** 2)) : 1), { q: 1, nseg: far ? 6 : 13, radial: far ? 7 : 12, cap: true }));
    for (const s of [-1, 1]) {
      const m = (p) => (s < 0 ? mir(p) : p);
      bone.push(ribBand([m([0.04, 1.36, -0.87]), m([0.11, 1.2, -0.96]), m([0.12, 1.04, -1.1]), m([0.03, 0.9, -1.24])], 0.032, { q: k, tip: 0.5, keelSide: s, radial: far ? 3 : 6, maxSegs: far ? 4 : 8 }));
      for (let i = 0; i < (far ? 1 : 3); i++) bone.push(ribBand([m([0.24 + 0.09 * i, 0.98 - 0.01 * i, -0.99 + 0.12 * i]), m([0.31 + 0.055 * i, 0.86, -1.03 + 0.17 * i]), m([0.29 + 0.045 * i, 0.73, -1.03 + 0.2 * i])], 0.026, { q: k, tip: 0.7, head: 1.4, radial: 5, maxSegs: 5, seed: i, keelSide: -s }));
    }
    chitin.push(ribBand([[0, 1.24, -0.9], [0, 1.12, -1.03], [0, 0.97, -1.18]], 0.085, { q: k, tip: 0.35, head: 0.6, k: 0.25 }));
    const up = uPath(0.37, 0.7, -0.34, -1.16);
    chitin.push(sweep(up, 0.036, { q, radial: far ? 4 : 6, segs: 10 }));
    teeth(bone, up, -1, far, 13);
    // ---- the well under the jaw, and the trough before it
    chitin.push(latheX([[0.93, -0.01], [0.84, 0.05], [0.79, 0.17], [0.82, 0.21], [0.765, 0.34], [0.79, 0.38], [0.75, 0.52], [0.77, 0.56], [0.735, 0.72], [0.72, 0.95]], { q, seg: far ? 14 : 26 }));
    chitin.push(latheX([[0.1, -0.3], [0.11, 0.05], [0.14, 0.1], [0.19, 0.05], [0.24, -0.01]], { q, seg: 16 }).translate(...WELL));
    chitin.push(sweep([[-0.62, 0.3, -1.2], [-0.3, 0.22, -1.24], [0.3, 0.22, -1.24], [0.62, 0.3, -1.2]], 0.13, { q, radial: far ? 6 : 9, segs: 8, cap: true, profile: (a) => [1.05 * Math.cos(a), Math.sin(a) > 0 ? 0.25 * Math.sin(a) : 0.95 * Math.sin(a)] }));
    bone.push(ribBand([[-0.64, 0.33, -1.33], [0, 0.29, -1.39], [0.64, 0.33, -1.33]], 0.03, { q: k, tip: 0.9, head: 1 }), ribBand([[-0.64, 0.33, -1.09], [0, 0.29, -1.06], [0.64, 0.33, -1.09]], 0.024, { q: k, tip: 0.9, head: 1 }));
    for (const s of [-1, 1]) bone.push(longBone([s * 0.42, 0.24, -1.24], [s * 0.5, 0, -1.3], { q: k, r: 0.04, seed: 7 }));
    // ---- the two throats round the skull to the cisterns, and the cages
    CIS.forEach(([x, z, h, r], i) => {
      const s = i === 0 ? -1 : 1, w = i === 1;
      const path = w ? [[-1.18, 0.12, 0.78], [-0.6, 0.12, 1.24], [0.04, 0.16, 1.12]] : [[s * 0.6, 0.27, -1.2], [s * 0.98, 0.2, -0.82], [s * 1.12, 0.13, -0.1], [x, 0.2, z - 0.12]];
      const c = far ? { sheath: sweep(path, w ? 0.06 : 0.085, { q: 1, radial: 5, segs: 6 }) } : { sheath: sweep(path, w ? 0.06 : 0.085, { q: 1, radial: 6, segs: 12, knot: 0.17 }) };
      throat.push(c.sheath);
      // (where a throat meets the trough it is shut in a knot of bone: nothing of flesh lies open)
      if (!far && !w) bone.push(boneKnot(path[0], 0.15, { q: 0.4, seed: 70 + i }), boneKnot(path[1], 0.125, { q: 0.4, seed: 74 + i, sx: 0.6 }));
      chitin.push(latheX([[r * 1.55, -0.01], [r * 1.35, 0.06], [r * 1.12, 0.14], [r * 1.05, 0.2], [r * 0.2, 0.2]], { q, seg: 20 }).translate(x, 0, z));
      // the back of the shell, open to the front: the water shows between the ribs
      const wall = latheX(ridged(r, h, far ? 3 : 6), { q, seg: 16, arc: Math.PI * 1.15, a0: -Math.PI * 0.575 });
      chitin.push(wall.translate(x, 0, z), latheX([[r * 1.0, 0.2 + h * 0.93], [r * 1.12, 0.2 + h], [r * 0.95, 0.2 + h * 1.05], [r * 0.55, 0.2 + h * 1.02], [0.01, 0.2 + h * 1.0]], { q, seg: 16 }).translate(x, 0, z));
      const n = far ? 4 : 5;
      for (let j = 0; j < n; j++) {
        const a = j / n * TAU + 0.2 * i, R = (f) => [x + Math.sin(a) * r * f, 0, z + Math.cos(a) * r * f];
        const P = [[1.5, 0], [1.2, 0.2], [1.17, 0.2 + h * 0.45], [1.12, 0.2 + h * 0.9], [1.34, 0.2 + h * 1.06], [1.1, 0.2 + h * 1.06 + 0.16]].map(([f, y]) => { const v = R(f); v[1] = y; return v; });
        bone.push(ribBand(P, 0.042, { q: k, tip: 0.3, head: 1.4, radial: far ? 3 : 6, maxSegs: far ? 5 : 8, up: [Math.sin(a), 0, Math.cos(a)], seed: j }));
      }
      if (!far) bone.push(sweep(pathArc([x, 0.2 + h * 0.5, z], r * 1.1, 0, TAU, 20), 0.014, { q, closed: true, radial: 5, segs: 14 }));
    });
    // ---- the crest: blades of bone down the middle of the crown, the tallest behind, raked back
    for (let i = 0; i < (far ? 3 : 6); i++) {
      const f = far ? i * 2.4 : i, z = -0.66 + 0.155 * f, y = 1.08 + 0.74 * Math.sqrt(Math.max(0, 1 - ((z + 0.08) / 0.84) ** 2)), h = 0.13 + 0.042 * f - (f === 3 ? 0.06 : 0);
      bone.push(sweep([[0, y - 0.05, z - 0.03], [0, y + h * 0.6, z + 0.04], [0.012 * (i % 2 ? 1 : -1), y + h, z + 0.16]], (t) => 0.075 * (1 - 0.88 * t), { q: 1, radial: far ? 3 : 5, nseg: far ? 2 : 4, up: [1, 0, 0], profile: BLADE }));
    }
    // ---- the neck: vertebrae from the nape to the beam's saddle
    const neck = [[0, 1.55, 0.36], [0, 1.95, 0.27], [0, 2.2, 0.08], [0, BY - 0.02, 0]];
    if (far) bone.push(sweep(neck, 0.13, { q: 1, radial: 5, segs: 7, knot: 0.3 }));
    else {
      const c = spineColumn(neck, { q: 0.5, pitch: 0.2, vert: { r: 0.13, h: 0.1, proc: 0.16, trans: 0.12, artic: true }, back: [0, 0, 1], seed: 4 });
      bone.push(c.bone); throat.push(c.discs); sinew.push(c.ligament);
      for (const s of [-1, 1]) sinew.push(sweep([[s * 0.12, BY - 0.04, -0.02], [s * 0.26, 2.08, -0.06], [s * 0.36, 1.68, -0.16]], (t) => 0.03 + 0.02 * Math.abs(t - 0.5), { q, radial: 6 }));
    }
    bone.push(rootFlare([0, 1.62, 0.33], [0, 1, -0.15], 0.13, { q: far ? 0.4 : 0.55, h: 0.24, spread: 2.2, seed: 6 }));

    // ---- the beam (its own frame: the pivot at the origin)
    const bb = [], bs = [], bg = [], bc = [], line = [];
    for (let i = 0; i <= 12; i++) { const x = -END + i; line.push([x, dip(x), 0]); }
    const thick = (t) => 0.075 + 0.075 * (1 - Math.abs(2 * t - 1)) + 0.02 * Math.max(0, 1 - Math.min(t, 1 - t) * 14);
    bc.push(sweep(line, thick, { q: 1, radial: far ? 5 : 8, segs: far ? 1.5 : 5, knot: far ? 0 : 0.55, cap: true }));
    // the vertebrae ride its top; ribs hang from it in pairs, longest by the skull, all swept back toward the pivot
    for (const s of [-1, 1]) {
      const N = far ? 6 : 10;
      for (let i = 0; i < N; i++) {
        const x = 0.42 + (END - 0.75) * (i + 0.4) / N, t = 0.5 + x / 12, r = thick(t), y = dip(x), L = 0.5 * (1 - x / 7.4);
        bb.push(sweep([[s * x, y + r * 0.8, 0], [s * (x - 0.05), y + r + 0.12 * (1 - x / 9), 0], [s * (x - 0.17), y + r + 0.24 * (1 - x / 9), 0]], (t) => 0.034 * (1 - 0.75 * t), { q: 1, radial: far ? 3 : 4, nseg: far ? 2 : 3 }));
        if (!far || i % 2 === 0) for (const z of [-1, 1]) bb.push(ribBand([[s * x, y + r * 0.7, z * r * 0.6], [s * (x - 0.02), y, z * (r + 0.035)], [s * (x - 0.1), y - r - L * 0.35, z * (r * 0.8 + 0.02)], [s * (x - 0.26), y - r - L * 0.62, z * 0.03]], 0.026, { q: k, tip: 0.2, segs: far ? 6 : 10, radial: far ? 3 : 5, maxSegs: far ? 4 : 5, seed: i, keelSide: z }));
      }
      // beads of light under the beam, one between two ribs: the line of it can be read across the hall
      if (!far) for (let i = 0; i < 8; i++) { const x = 0.75 + i * 0.7, y = dip(x) - thick(0.5 + x / 12); bg.push(sweep([[s * (x - 0.045), y - 0.004, 0], [s * (x + 0.045), y - 0.004, 0]], 0.012, { q: 1, radial: 5, nseg: 2, cap: true })); }
      // the end: a claw of bone that holds the two cords
      const y = dip(END);
      bb.push(boneKnot([s * (END - 0.03), y, 0], 0.115, { q: k, seed: 80 + s }), ribBand([[s * (END - 0.2), y + 0.02, 0], [s * END, y - 0.02, 0.18], [s * END, y - 0.13, 0.34]], 0.04, { q: k, tip: 0.6 }), ribBand([[s * (END - 0.2), y + 0.02, 0], [s * END, y - 0.02, -0.18], [s * END, y - 0.13, -0.34]], 0.04, { q: k, tip: 0.6, keelSide: -1 }));
      // the stay: a cord from the mast over the pivot out along the beam
      bs.push(sweep([[0, 0.5, 0], [s * 1.7, 0.33, 0], [s * 3.9, dip(3.9) + 0.13, 0]], 0.017, { q, radial: far ? 3 : 5, segs: 5 }));
      if (!far) for (const x of [0.34, 5.5]) bs.push(tendonWrap(line, 0.5 + s * x / 12 - 0.012, 0.5 + s * x / 12 + 0.012, thick(0.5 + s * x / 12) + 0.006, { q: 0.4, turns: 1.8 }));
      if (far) { const J = bar(0.45); J.rotateY(s < 0 ? -Math.PI / 2 : Math.PI / 2); J.translate(s * END, STAND_SH - BY + 0.02, 0); bb.push(J); }
    }
    bb.push(boneKnot([0, 0, 0], 0.21, { q: k, seed: 90, sx: 1.4 }), longBone([0, 0.1, 0], [0, 0.56, 0], { q: k, r: 0.042, seed: 91 }), boneKnot([0, 0.52, 0], 0.07, { q: k, seed: 92 }));

    // ---- the lower jaw (its frame: the hinge)
    const jb = [], low = uPath(0.42, 0, 0.06, -0.98).map((p, i) => { const f = 1 - Math.abs(i - 3) / 3; return [p[0], -0.02 - 0.3 * Math.min(1, f * 1.7), p[2]]; });
    if (!far) {
      jb.push(sweep(low, (t) => 0.055 + 0.02 * Math.sin(Math.PI * t), { q, radial: 8, segs: 12, knot: 0.21, profile: (a) => [0.5 * Math.cos(a), 1.15 * Math.sin(a)], up: [0, 1, 0] }));
      teeth(jb, low.slice(1, 6).map((p) => [p[0] * 0.97, p[1] + 0.04, p[2] + 0.02]), 1, false, 10);
      for (const s of [-1, 1]) jb.push(boneKnot([s * 0.42, 0, 0.05], 0.1, { q: 0.7, seed: 46 + s }), ribBand([[s * 0.42, 0.02, 0.02], [s * 0.46, 0.2, -0.1], [s * 0.45, 0.34, -0.16]], 0.05, { q: 0.7, tip: 0.5 }));
    }
    // ---- the piston: a rod of vertebrae out of the well into the throat
    const rod = far ? [] : [sweep([[0, -0.7, 0], [0, 0.72, 0]], 0.06, { q: 1, radial: 6, segs: 24, knot: 0.15, cap: true })];
    const out = { base: { bone, chitin, throat }, beam: { bone: bb, chitin: bc } };
    if (far) { delete out.base.throat; out.base.chitin = chitin.concat(throat); out.beam = { bone: bb.concat(bc, bs) }; }
    else { out.base.sinew = sinew; out.base.glow = glow; out.beam.chitin = bc.concat(bs); out.beam.glow = bg; out.jaw = { bone: jb }; out.rod = { bone: rod }; }
    return out;
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp), w = FLUIDS.water;
    shapes(S.g);
    v.beam = new THREE.Group(); v.beam.position.set(0, BY, 0); v.grp.add(v.beam);
    D._static(dev, v, 'beam', v.beam);
    v.jaw = new THREE.Group(); v.jaw.position.set(HINGE[0], HINGE[1], HINGE[2]); near.add(v.jaw);
    D._static(dev, v, 'jaw', v.jaw);
    v.rod = new THREE.Group(); v.rod.position.set(WELL[0], 0, WELL[2]); near.add(v.rod);
    D._static(dev, v, 'rod', v.rod);
    v.tint = rawCol(...w[1]); v.hex = '';
    v.water = { uLL: dev.u.uLL, uC0: rawCol(...w[0]), uC1: v.tint, uC2: rawCol(...w[2]), uLevel: 0.05, uFlow: 0.1, uBub: 0.1, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.92 };
    D._farGeo(v, D._mesh(S.g.yokeWater, S.m.fluid, v.water, v.grp), S.g.yokeWaterFar);
    v.fallDv = { uLL: dev.u.uLL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 1.1, uFlow: 1, uBub: 0.6, uI: 0, uMode: 0, uSeed: dev.seed % 5, uAlpha: 0.7 };
    v.fall = D._mesh(S.g.yokeSpurt, S.m.fluid, v.fallDv, near); v.fall.position.set(MOUTH[0], MOUTH[1], MOUTH[2]); v.fall.visible = false;
    v.bars = D._inst(S.g.yokeBar, S.m.bone, dev.u, 2, near);
    v.cords = D._flex(4, 7, 5, S.m.sinew, dev.u, near);
    v.s = { ph: 0.01, amp: 0.01, theta: 0.001, u0: 0.51, u1: 0.51, spurt: 0.01, cis: 0.31 };
    v.lay = new Float64Array([HANG, 1, 1, 0, 0, HANG, 1, 1, 0, 0]);
    v.beat = 0; v.heard = 0; v.creak = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, sr = Number.isFinite(st.sr) ? Math.max(0, Math.min(24, st.sr)) : 0;
    // 1. the stroke: a heavy thing starts and stops slowly, and comes level
    const go = !st.lock && sr > 0.2, bias = c01(st.bias);
    s.amp += ((go ? 0.62 + 0.38 * bias : 0) - s.amp) * (1 - Math.exp(-dt * (go ? 0.9 : 1.8)));
    const before = s.ph;
    s.ph += dt * TAU * (go ? sr : 6) / 60;
    if (s.ph > TAU) s.ph -= TAU;
    if ((before < Math.PI && s.ph >= Math.PI) || s.ph < before) v.beat += s.amp > 0.15 ? 1 : 0;      // a down-stroke, one end or the other
    const c = Math.cos(s.ph) * s.amp;
    s.theta = THETA * c * (dev.cfg && Number.isFinite(dev.cfg.sway) ? dev.cfg.sway : 1);
    s.u0 = 0.5 + 0.5 * c - 0.32 * (1 - Math.min(1, s.amp * 1.6)); s.u1 = 0.5 - 0.5 * c - 0.32 * (1 - Math.min(1, s.amp * 1.6));
    v.beam.rotation.z = s.theta;
    // 2. the cisterns
    s.cis += (c01(st.cis) - s.cis) * (1 - Math.exp(-dt * 0.6));
    v.water.uLevel = 0.03 + 0.95 * s.cis; v.water.uFlow = 0.05 + 0.25 * s.amp; v.water.uBub = 0.05 + 0.35 * s.amp * (st.vlv ? 0 : 1);
    v.water.uI += glowStep((0.2 + 0.35 * s.cis) * dev.glowK - v.water.uI);
    const hex = dev.cfg && dev.cfg.cistern;
    if (hex && hex !== v.hex) { v.hex = hex; setHex(v.want || (v.want = new THREE.Color()), hex); }
    if (v.want) { const k = 1 - Math.exp(-dt * 1.2); v.tint.r += (v.want.r - v.tint.r) * k; v.tint.g += (v.want.g - v.tint.g) * k; v.tint.b += (v.want.b - v.tint.b) * k; }
    pulseStep(dev, 0.16, f);
    v.gdv.uI += glowStep((go ? 0.85 : 0.4) * dev.glowK * (0.88 + 0.12 * Math.sin(dev.ph)) - v.gdv.uI);
    if (!f.full) return;
    // 3. the pump: the jaw twice a cycle, the piston with it; a fouled valve lets it work and brings nothing up
    const pump = 0.5 - 0.5 * Math.cos(2 * s.ph);
    v.jaw.rotation.x = 0.03 + 0.2 * pump * s.amp;
    v.rod.position.y = -0.26 + 0.3 * pump * s.amp;
    const want = st.vlv ? 0 : Math.max(0, Math.sin(2 * s.ph)) * s.amp;
    s.spurt += (want - s.spurt) * (1 - Math.exp(-dt * 7));
    v.fall.visible = s.spurt > 0.03;
    const fs = v.fall.scale;
    fs.x = 0.35 + 0.65 * s.spurt; fs.y = 0.4 + 0.6 * Math.min(1, s.spurt * 1.8); fs.z = 0.5 + 0.5 * s.spurt;
    v.fallDv.uI += glowStep(0.25 * s.spurt * dev.glowK - v.fallDv.uI);
    // 4. the bars: on her shoulders, or hanging from the beam's end
    const car = st.car | 0, ease = 1 - Math.exp(-dt * 6);
    for (let i = 0; i < 2; i++) {
      const sd = i ? 1 : -1, e = f.occ[i], m = D._model(e), u = i ? s.u1 : s.u0, held = !!(dev.slots && dev.slots[i]) || !!e;
      const tip = TIP_Y + sd * END * s.theta;
      let hy = tip - 1.02, sx = 1, sy = 1, fx = 0, fz = 0;
      if (m) {
        D._toLocal(dev, m.j[SH[0]].getWorldPosition(P0), P0); D._toLocal(dev, m.j[SH[1]].getWorldPosition(P1), P1);
        hy = (P0.y + P1.y) / 2; fx = (P0.x + P1.x) / 2 - sd * END; fz = (P0.z + P1.z) / 2;
        sx = Math.sqrt((P0.x - P1.x) * (P0.x - P1.x) + (P0.z - P1.z) * (P0.z - P1.z)) / 2 / HALF0; sy = m.s / PX0;
      } else if (held) hy = STAND_SH - 0.76 * (1 - Math.cos(BEND.up + (car > 0 ? (car === i + 1 ? BEND.carry : BEND.rest) : BEND.own) * u));
      const k = m ? Math.min(1, ease * 4) : ease;
      const B = v.lay, o = i * 5;                             // (eased: height, the two scales, where along and across)
      B[o] += (hy - B[o]) * k; B[o + 1] += (sx - B[o + 1]) * ease; B[o + 2] += (sy - B[o + 2]) * ease; B[o + 3] += (fx - B[o + 3]) * k; B[o + 4] += (fz - B[o + 4]) * k;
      P0.x = sd * END + B[o + 3]; P0.y = B[o]; P0.z = B[o + 4]; S0.x = B[o + 1]; S0.y = B[o + 2]; S0.z = B[o + 2];
      M0.compose(P0, QS[i], S0);
      v.bars.setMatrixAt(i, M0);
      for (let j = 0; j < 2; j++) {
        const z = j ? 1 : -1;
        P0.x = sd * END; P0.y = tip - 0.14; P0.z = z * 0.33;
        P1.x = sd * (END + 0.03 * B[o + 2]) + B[o + 3]; P1.y = B[o] + 0.17 * B[o + 2]; P1.z = B[o + 4] + z * HALF0 * 1.12 * B[o + 1];
        v.cords.set(i * 2 + j, P0, P1, 0.014, 0.0125);
      }
    }
    v.bars.instanceMatrix.needsUpdate = true;
    v.cords.commit();
  },

  // what her body needs of the machine: how far her end is down, who carries
  hx(D, dev, v, s, out) {
    out.u = v && v.s ? Math.max(0, Math.min(1, s ? v.s.u1 : v.s.u0)) : 0.5;
    out.car = dev.st.car | 0;
  },
};
export default KIND;

// its voice: the bone's creak at the turn of each stroke, the pump's gulp and the water after it; dry when the valve is foul
export function sound(D, dev, au, k, f) {
  const v = dev.vis, e = au.vol.effects;
  if (!v || !v.s || e <= 0.01 || v.beat === v.heard) return;
  v.heard = v.beat;
  const own = dev.cfg && Number.isFinite(dev.cfg.creak) ? dev.cfg.creak / 0.6 : 1, g = k / e * v.s.amp;
  au._burst(230 + (dev.seed + v.beat * 37) % 90, 0.5, 0.05 * g * own, 9, 'bandpass');
  if (dev.st.vlv) { au._burst(520, 0.18, 0.06 * g, 2, 'bandpass', 0.2); return; }
  au._tone(88, 0.22, 0.09 * g, 'sine', 0.55, 0.12);
  au._burst(900, 0.5, 0.045 * g, 0.8, 'bandpass', 0.3);
}

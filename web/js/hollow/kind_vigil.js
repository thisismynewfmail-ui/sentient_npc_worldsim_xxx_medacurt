// kind_vigil.js - the Vigil Lantern: a spine grows out of the junction's floor behind her, climbs the niche's back and bends over
// as a crested hood, whose scutes grip a crown of lidded eyes. Under it a man-high bell of dark green glass, broad enough for the
// broadest, and a woman standing in it: a net of fine filaments lies over her sleeves and burns with what she feels.
//
// WHAT EACH PART SHOWS: the net, the light behind her, the hood's heart and the pool on the floor - st.lt (6 despair .. 14 hope);
// their wavering - st.fl; the mist's colour - calm, hope or fear; the irises' small steps - the relay is live (st.rel 0); the bead up
// the spine - a report goes (st.rel 0, the fx hollow_seen); the horn lids - st.hood (the player's, or the hive's own blink-rest);
// the scuted sleeve - st.shade; the horn tongue behind her - st.perch; the glass's front - st.open; the ring of beads round the
// crown - the junction's clue (dimmest where the frame is loose); everything still - st.loop.
import * as THREE from 'three';
import { c01, rawCol, setHex, merge, sweep, latheX, pathArc, boneKnot, ribBand } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { timingGlow, PHASE_PERIOD } from './panel_math.js';

// ---- the plan, in metres: x to her right, y up from the anchor cell's floor, z to her back (she faces -z, the corridor)
// her own light on her, in 32nds: the numbers made once, handed on whole (a number worked out for a call is a new heap number)
const GLOW_ON = []; for (let i = 0; i <= 32; i++) GLOW_ON.push(0.35 + 0.55 * i / 32);
GLOW_ON.push(null);
// one breath of the timing clue, from the panel's own curve: laid out once, read by place (a call a frame makes numbers)
const BEAT = new Float32Array(130); for (let i = 0; i < 130; i++) BEAT[i] = timingGlow(i / 128 * PHASE_PERIOD, 0);
// a part turned about its x (0) or y (1), written straight into its quaternion: three.js's angles make numbers at every write
function turn(q, axis, a) { const h = a * 0.5, n = Math.sin(h); if (axis) q._y = n; else q._x = n; q._w = Math.cos(h); }
const FOOT = 0.08, TOP = 2.17, JAMB = 2.35, LENS = 12, EYE_R = 0.55, EYE_Y = 2.2;     // JAMB: where the front ribs stand (0 behind her, PI the front)
const ring = (a, r, y) => [Math.sin(a) * r, y, Math.cos(a) * r];
const sm = (x) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
// the glass's plan: nearly a square with round corners, so that no elbow and no hem of a tall broad woman reaches it; flat at
// the back (the niche's rock is there), a bay at the front, flared at the foot, drawn in to the crown's round at the top
function glassR(a, y) {
  const x = Math.abs(Math.sin(a)) / 0.625, c = Math.cos(a), z = Math.abs(c) / (c < 0 ? 0.61 : 0.505);
  const r = Math.pow(Math.pow(x, 2.6) + Math.pow(z, 2.6), -1 / 2.6) * (1 + 0.035 * (1 - sm((y - 0.1) / 0.45))), k = sm((y - 1.9) / 0.27);
  return r + (0.475 - r) * k;
}
const at = (a, y, d) => ring(a, glassR(a, y) + d, y);                     // a point d metres outside the glass
const RIBS = [0.86, -0.86, JAMB, -JAMB];                                 // two behind her, two framing the way out
const STALK = [[0.02, 0.0, 0.62], [-0.03, 0.55, 0.63], [0.02, 1.2, 0.645], [-0.01, 1.8, 0.64], [0.0, 2.3, 0.59], [0.0, 2.64, 0.4], [0.01, 2.8, 0.13], [0.0, 2.77, -0.12], [0.0, 2.64, -0.3]];
const CURVE = new THREE.CatmullRomCurve3(STALK.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
// the hood: six swollen lobes drawn back toward the spine; u 0 at the crown .. 1 at the top, d metres over it
function hood(a, u, d) {
  const th = u * Math.PI / 2, r = 0.47 * Math.pow(Math.cos(th), 0.85) * (0.95 + (0.1 * Math.abs(Math.sin(3 * a + 0.4)) + 0.02 * Math.sin(5 * a + 2)) * (1 - u)) + d * Math.cos(th);
  return [Math.sin(a) * r, 2.28 + 0.36 * Math.sin(th) + d * Math.sin(th), Math.cos(a) * r + 0.09 * u * u];
}
// a sheet over fn(u, v) -> [x, y, z], nu by nv cells
function sheet(nu, nv, fn) {
  const pos = [], uv = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const q = fn(i / nu, j / nv); pos.push(q[0], q[1], q[2]); uv.push(i / nu, j / nv * nv / nu); }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const k = j * (nu + 1) + i, l = k + nu + 1; idx.push(k, k + 1, l, l, k + 1, l + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals();
  // (a sheet that closes on itself: one normal along its seam)
  const N = g.attributes.normal;
  for (let j = 0; j <= nv; j++) {
    const k = j * (nu + 1), l = k + nu;
    if (Math.hypot(pos[k * 3] - pos[l * 3], pos[k * 3 + 1] - pos[l * 3 + 1], pos[k * 3 + 2] - pos[l * 3 + 2]) > 1e-4) continue;
    const x = N.getX(k) + N.getX(l), y = N.getY(k) + N.getY(l), z = N.getZ(k) + N.getZ(l), m = Math.hypot(x, y, z) || 1;
    N.setXYZ(k, x / m, y / m, z / m); N.setXYZ(l, x / m, y / m, z / m);
  }
  return g;
}
const HINGE = at(JAMB, 1.2, 0.012);                                      // the front swings out into the hall on this rib
const glass = (a0, a1, nu, ys) => sheet(nu, ys.length - 1, (u, v) => at(a0 + (a1 - a0) * u, ys[Math.round(v * (ys.length - 1))], 0));

function shapes(g) {
  if (g.vigilShell) return;
  const ys = [FOOT, 0.45, 1.2, 1.85, 2.03, TOP];
  g.vigilShell = glass(-JAMB, JAMB, 20, ys);
  g.vigilDoor = glass(JAMB, TAU - JAMB, 6, [0.17].concat(ys.slice(1))).translate(-HINGE[0], 0, -HINGE[2]);
  g.vigilFar = glass(0, TAU, 10, [FOOT, 1.85, TOP]);
  const eyes = [];
  for (let i = 0; i < LENS; i++) {                                       // an iris on every eyeball: a low cut stone, lit from within
    const w = i % 3 ? 0.016 : 0.021;
    eyes.push(new THREE.ConeGeometry(w, 0.012, 6, 1, true).rotateX(Math.PI / 2).rotateY(i / LENS * TAU + 0.13).translate(...ring(i / LENS * TAU + 0.13, EYE_R + 0.029, EYE_Y + 0.012 * (i % 2))));
  }
  g.vigilEyes = merge(eyes);
}

// the net: strands in her joints' own frames, in her skin pixels - [joint, from, to, how far it bows out]; per side (s: -1 left)
const ARM = 31, STRANDS = ARM * 2 + 6, SHEETS = 5 + LENS;             // (per arm 31: eleven threads, four ties of three pieces, eight pads; six rise to the hood)
const GLANCE = [0, 0.045, 0.045, -0.02, -0.045, 0.02];                  // (radians: an iris stays between its lids)
const XL = new THREE.Vector3(-1, 0, 0), XR = new THREE.Vector3(1, 0, 0), OUT0 = new THREE.Vector3(), ZERO = new THREE.Vector3();
const NO_UP = new THREE.Vector3(0, 1, 0);
const REST = -0.014, TIE = 0.05, W0 = 0.003, W1 = 0.0024, PAD = 0.0085, ZEROS = 0;                // (constants: a number worked out and passed would be boxed)

const i7 = (u) => Math.round(u * 7) & 1;                                // (every other line of a ribbed panel stands out)

const KIND = {
  tier: 'row', at: [0, 1.1, 0], batch: true, far: true, lod: { full: 40, any: 80, imp: 160 },
  seats: [seat(0, FOOT, 0)], pose: 'vigil',
  standin: { on: 'watch', off: 'doze', night: 'watch', mix: [['endure', 0.3], ['despair', 0.1]] },
  demo: { st: { lt: 11, fl: 0.1, rel: 0, perch: 0, shade: 0, hood: 0, loop: 0, open: 0, gd: 0, clue: { loop: 1.457 } },
    st2: { lt: 14, fl: 0.8, rel: 0, perch: 0, shade: 0, hood: 0, loop: 0, open: 0, gd: 0, clue: { loop: 1.457 } }, occ: 1 },
  reads: ['lt', 'fl', 'rel', 'perch', 'shade', 'hood', 'loop', 'open', 'gd', 'clue'],
  budget: { draws: 7, drawsFar: 2, tris: 7750 },
  view: [1.42, 4.5, 0.05, 0.45, 2.5], detail: [0.1, 1.75, -0.1, 1.9, 0.75, 0.02], cam: [4, 1.7, -0.14],
  beacons: [[0, 1.2, 0, 1.0, '#bfffd2', (d) => c01((d.st.lt - 2) / 12) * (1 - 0.95 * (d.st.shade ? 1 : 0))]],
  pick: [[-0.5, 0, -0.5, 0.5, 2.7, 0.62]],
  // where a unit's hand works, all of it machine, over her head or at the sill: the crown's rim, its lenses, the foot of the
  // stalk's knot, the gland her spout drinks from.  A job without a row (a round, a hand to her) is only watched
  service: { glass: ['scrape', [0.2, 2.13, -0.5], 'scraper'], repair: ['scrape', [0.2, 2.13, -0.5], 'scraper'], stalk: ['thread', [0.2, 2.13, -0.5]],
    service: ['thread', [0.2, 2.13, -0.5]], water: ['low', [0.27, 0.2, -0.665], 'canister'] },
  sound: { r: 10, fn: 'vigil' },
  ownGlow: true,

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], resin = [], glow = [], out3 = (a, up = 0.15) => ring(a, 1, up);
    // ---- the spine: a cord threaded with vertebrae, thick where it leaves the floor, slim over the hood, a horn at its end
    sinew.push(sweep(STALK, (t) => 0.075 - 0.03 * t, { radial: far ? 4 : 6, nseg: far ? 7 : 16, cap: true }));
    const L = CURVE.getLength(), P0 = new THREE.Vector3(), T = new THREE.Vector3(), B = new THREE.Vector3(), X = new THREE.Vector3(), M = new THREE.Matrix4();
    for (let d = 0.2, i = 0; d < L - 0.05; i++) {
      const t = d / L, k = 1.05 - 0.45 * t, step = (far ? 0.42 : 0.158) * (1.12 - 0.35 * t), long = 1 + 0.35 * Math.sin(i * 2.1);
      const body = latheX([[0.058, -0.052], [0.088, -0.034], [0.066, 0.006], [0.086, 0.04], [0.056, 0.054]], { seg: far ? 5 : 6, a0: 0.5 });
      const g = [body, sweep([[0, 0.02, 0.05], [0, -0.01, 0.13], [0, -0.06, 0.13 + 0.09 * long]], (u) => 0.03 * (1 - 0.85 * u), { radial: 3, nseg: 2, cap: false })];
      if (!far) for (const x of [-1, 1]) g.push(sweep([[x * 0.05, 0.015, 0.03], [x * (0.13 + 0.02 * long), 0.0, 0.055]], (u) => 0.024 * (1 - 0.75 * u), { radial: 3, nseg: 1, cap: false }));
      CURVE.getPointAt(t, P0); CURVE.getTangentAt(t, T); B.set(0, T.z, -T.y); if (B.lengthSq() < 1e-6) B.set(0, 0, 1); B.normalize().negate();
      X.crossVectors(T, B).normalize(); B.crossVectors(X, T);
      M.makeBasis(X, T, B).scale(new THREE.Vector3(k, k, k)).setPosition(P0);
      for (const h of g) bone.push(h.applyMatrix4(M));
      d += step;
    }
    bone.push(ribBand([[0, 2.68, -0.25], [0, 2.6, -0.38], [0, 2.47, -0.5], [0.01, 2.35, -0.565]], 0.05, { q: far ? 0.3 : 0.5, segs: 14, tip: 0.12, head: 1.3, k: 0.7, keelSide: 1, twist: 0, up: [0, 0.6, -1] }));
    // the crest: skin stretched from the spine down to the hood, so that the hook is one body with it
    const rim = [];
    for (let i = 0; i <= 6; i++) { const t = 0.66 + 0.32 * i / 6, c = CURVE.getPointAt(t); rim.push(c); }
    for (const x of (far ? [] : [-1, 1])) chitin.push(sheet(6, 2, (u, v) => {
      const c = rim[Math.round(u * 6)], h = hood(x * (0.12 + 2.86 * u), u < 0.5 ? 0.35 + 0.8 * u : 0.75 - 0.45 * (u - 0.5), 0.005);
      return [c.x + (h[0] - c.x) * v + x * 0.045 * (1 - v), c.y + (h[1] - c.y) * v - 0.05 * Math.sin(Math.PI * v), c.z + (h[2] - c.z) * v];
    }));
    // ---- the foot: a gnarled mass the ribs, the roots and the glass grow out of; the floor she stands on, dark and flat
    const nu = far ? 10 : 24, gn = (a, f) => 1 + f * (0.05 * Math.sin(5 * a + 1) + 0.035 * Math.sin(11 * a));
    chitin.push(sheet(nu, far ? 2 : 4, (u, v) => {
      const a = u * TAU, r = glassR(a, 0.1), f = v, y = [0.075, 0.135, 0.105, 0.05, -0.02][far ? [0, 1, 4][Math.round(v * 2)] : Math.round(v * 4)];
      return ring(a, (r - 0.012 + 0.17 * f) * gn(a, f), y * (0.85 + 0.25 * Math.sin(7 * a + 2) * (f > 0 ? 1 : 0)));
    }));
    chitin.push(sheet(far ? 8 : 16, 1, (u, v) => ring(u * TAU, (glassR(u * TAU, 0.1) - 0.005) * v, 0.076)));
    if (!far) for (let i = 0; i < 6; i++) {
      const a = [1.35, -1.3, 1.95, -1.9, 2.86, -2.7][i], r = glassR(a, 0.1), w = 0.35 * (i % 2 ? -1 : 1), l = 0.12 + 0.04 * (i % 3);
      bone.push(sweep([ring(a, r + 0.03, 0.13), ring(a + w * 0.3, r + 0.1, 0.12), ring(a + w * 0.7, r + 0.1 + l * 0.6, 0.055), ring(a + w, r + 0.1 + l, -0.005)], (t) => (0.036 - 0.028 * t) * (1 + 0.18 * Math.sin(t * 17)), { radial: 4, nseg: 4, cap: true }));
    }
    // ---- four ribs carry the glass: rooted in the foot, spread at the crown; skin between them below and above
    RIBS.forEach((a, i) => {
      const s = a < 0 ? -1 : 1, p = [at(a - s * 0.1, 0.0, 0.16), at(a - s * 0.03, 0.17, 0.065), at(a, 0.6, 0.04), at(a + s * 0.02, 1.25, 0.046), at(a, 1.85, 0.05), at(a, 2.08, 0.06), at(a, 2.2, 0.03)];
      bone.push(ribBand(p, i < 2 ? 0.058 : 0.047, { q: far ? 0.3 : 0.5, segs: far ? 2 : 6, radial: 6, tip: 1.2, head: 1.7, twist: 0.3, k: 0.6, keel: 0.4, keelSide: 1, up: out3(a, 0),
        width: (t) => 0.62 + 0.5 * Math.exp(-((t / 0.09) ** 2)) + 0.55 * Math.pow(Math.max(0, (t - 0.78) / 0.22), 1.5) + 0.07 * Math.sin(t * 26 + i) }));
    });
    if (!far) for (const [a0, a1, lo, hi] of [[0.86, JAMB, 0.4, 0.05], [-0.86, -JAMB, 0.33, 0.06], [JAMB, TAU - JAMB, 0.004, 0.02], [0.86, 0.2, 0.75, 0.3], [-0.86, -0.2, 0.62, 0.34]]) {
      const arch = (u) => Math.pow(Math.abs(2 * u - 1), 1.7), rag = (u) => arch(u) + 0.3 * Math.pow(Math.sin(u * 9.42), 2);
      if (lo) chitin.push(sheet(6, 2, (u, v) => at(a0 + (a1 - a0) * u, 0.09 + v * (0.1 + lo * arch(u)), 0.028 + 0.012 * Math.sin(u * 19))));
      (lo > 0.6 ? sinew : chitin).push(sheet(6, 2, (u, v) => at(a0 + (a1 - a0) * u, 2.17 - v * (0.03 + hi * rag(u)), 0.03 + 0.01 * Math.sin(u * 19))));
    }
    // the dark behind her: two panels of ribbed black skin against the glass's back, the spine seen between them
    for (const s of (far ? [] : [-1, 1])) sinew.push(sheet(7, 5, (u, v) => { const a = s * (0.17 + 0.62 * u), y = 0.1 + 2.0 * v; return at(a, y, 0.024 - (i7(u) ? 0.014 : 0) - 0.005 * Math.sin(v * 9 + s)); }));
    // the rest behind her head: a slim black keel standing against the glass
    chitin.push(sweep([[0, 1.2, 0.488], [0, 1.45, 0.482], [0, 1.75, 0.478], [0, 1.95, 0.462]], (t) => 0.01 + 0.012 * Math.sin(Math.PI * t), { radial: far ? 3 : 5, nseg: 4, cap: true }));
    // ---- the hood: amber under dark scutes that grip the crown like fingers; its front left open under the horn
    resin.push(sheet(far ? 8 : 24, far ? 2 : 5, (u, v) => hood(u * TAU, v, 0)));
    const fingers = far ? [0.8, -0.8, 2.3, -2.3] : [0.62, -0.7, 1.42, -1.36, 2.26, -2.2];
    fingers.forEach((a, i) => {
      const p = [hood(a * 0.55, 0.9, 0.03), hood(a * 0.86, 0.68, 0.045), hood(a, 0.42, 0.045), hood(a * 1.03, 0.14, 0.035), ring(a * 1.04, 0.535, 2.265)];
      chitin.push(ribBand(p, 0.105, { q: far ? 0.3 : 0.5, segs: 9, radial: 6, k: 0.32, keel: 0.5, keelSide: 1, twist: 0, up: out3(a, 0.7), width: (t) => (0.55 + 0.6 * Math.sin(Math.PI * Math.min(1, t * 1.25 + 0.05))) * (1 - 0.72 * sm((t - 0.55) / 0.45)) }));
    });
    // the crown: horn, its upper rim a ring of knuckles, twelve eyes set round it under heavy lids
    chitin.push(sheet(far ? 9 : 24, far ? 2 : 4, (u, v) => { const a = u * TAU, k = far ? [0, 2, 4][Math.round(v * 2)] : Math.round(v * 4); return ring(a, [0.43, 0.485, 0.545, 0.545, 0.44][k] + (k > 0 && k < 4 ? 0.008 * Math.cos(a * LENS - 1.56) : 0), [2.14, 2.1, 2.15, 2.25, 2.305][k]); }));
    if (!far) {
      bone.push(sweep(pathArc([0, 2.285, 0], 0.505, 0, TAU, 36), (t) => 0.02 + 0.009 * Math.cos(t * TAU * LENS), { closed: true, radial: 4, nseg: 36, up: [0, 1, 0] }));
      for (let i = 0; i < LENS; i++) {
        const a = i / LENS * TAU + 0.13, w = i % 3 ? 1 : 1.25, y = EYE_Y + 0.012 * (i % 2), put = (g) => g.rotateY(a).translate(...ring(a, EYE_R, y));
        chitin.push(put(new THREE.SphereGeometry(1, 6, 3).scale(0.058 * w, 0.032 * w, 0.026)));
        const lid = (h, z, r) => sweep([[-0.068 * w, 0.004, 0.004], [-0.03 * w, h * w, z], [0.03 * w, h * w, z], [0.068 * w, -0.004, 0.004]], (t) => r * (0.35 + 0.65 * Math.sin(Math.PI * t)), { radial: 3, nseg: 4, cap: false });
        bone.push(put(lid(0.034, 0.026, 0.019))); bone.push(put(lid(-0.032, 0.018, 0.011)));
      }
      // ---- its water: a gland on the sill with a dry valve, a vein round the foot, a spout up the rib and through the glass over her shoulder
      const G = [0.27, 0.115, -0.665];
      resin.push(boneKnot([G[0], G[1] + 0.02, G[2]], 0.05, { q: 0.4, seed: 5 })); bone.push(sweep(pathArc([G[0], G[1] + 0.005, G[2]], 0.052, 0, TAU, 8), 0.016, { closed: true, radial: 3, nseg: 8 }));
      chitin.push(latheX([[0.012, 0], [0.018, 0.03], [0.034, 0.045]], { seg: 6 }).translate(G[0], G[1] + 0.06, G[2]));
      chitin.push(sweep([G, at(2.6, 0.14, 0.15), at(2.1, 0.14, 0.13), at(1.5, 0.14, 0.12), at(1.0, 0.2, 0.1), at(0.98, 0.7, 0.05), at(1.0, 1.4, 0.05), at(0.95, 1.74, 0.03), at(0.9, 1.72, -0.05)], (t) => 0.016 - 0.007 * t, { radial: 4, nseg: 22, cap: true }));
      // the cell in the foot, on the other side of the sill: a dark amber knot in a socket of bone
      resin.push(boneKnot([-0.29, 0.13, -0.66], 0.06, { q: 0.4, seed: 8 })); bone.push(sweep(pathArc([-0.29, 0.12, -0.66], 0.064, 0, TAU, 8), 0.017, { closed: true, radial: 3, nseg: 8 }));
      // the vent's slits before her boots, and the vein of light that climbs the spine
      for (let i = -2; i <= 2; i++) glow.push(sweep([[i * 0.055, 0.082, -0.36 + 0.02 * Math.abs(i)], [i * 0.05, 0.082, -0.27]], 0.005, { radial: 3, nseg: 1 }));
      for (const x of [-1, 1]) glow.push(sweep(STALK.slice(0, 7).map((c, i) => [c[0] + x * 0.07 * (1 - 0.07 * i), c[1], c[2] + 0.02]), 0.005, { radial: 3, nseg: 12 }));
    }
    // ---- what moves
    // the lids over the eyes: petals of horn hung from the crown's rim (the group is drawn down over them)
    const lids = [];
    for (let i = 0; i < 12; i++) {
      const a = i / 12 * TAU + 0.13;
      lids.push(sheet(far ? 2 : 6, far ? 1 : 3, (u, v) => { const b = 2 * u - 1, e = b * b; return ring(a + b * (0.27 - 0.07 * v * v) * 0.7, 0.597 + 0.034 * Math.sin(0.4 + 2.2 * v) + 0.014 * (1 - Math.abs(b)), 0.085 - v * (0.2 - 0.07 * e) - 0.02 * e); }));
    }
    // the shade: bands of scutes, each over the next, let down outside the ribs
    const nb = far ? 5 : 7, shade = sheet(far ? 10 : 22, nb * 2 - 1, (u, v) => {
      const a = u * TAU, j = Math.round(v * (nb * 2 - 1)), b = Math.floor(j / 2), low = j % 2, y = 2.13 - 1.98 * Math.min(1, (b + (low ? 1.12 : 0)) / nb);
      return at(a, y, (low ? 0.125 : 0.092) + 0.012 * Math.cos(a * 11 + b * Math.PI)).map((c, k) => (k === 1 ? (c - 2.13) / 1.98 : c));
    });
    // the perch: a tongue of horn, folded up into the dark behind her; two pins hold it at the spine
    const perch = [ribBand([[0, 0.0, 0.0], [0, 0.015, -0.12], [0, 0.0, -0.27], [0, -0.03, -0.36]], 0.13, { q: 0.5, segs: 16, radial: 6, k: 0.17, keel: 0.5, keelSide: -1, twist: 0, up: [0, 1, 0], width: (t) => 0.45 + 0.6 * sm(t * 1.8) - 0.45 * sm((t - 0.8) / 0.2) })];
    for (const x of [-1, 1]) perch.push(sweep([[x * 0.05, 0, 0.02], [x * 0.075, -0.05, -0.08], [x * 0.06, -0.012, -0.22]], 0.013, { radial: 3, nseg: 4, cap: true }));
    const out = { base: { bone, chitin, sinew, resin, glow }, lids: { chitin: lids }, shade: { chitin: [shade] }, perch: { chitin: perch } };
    if (far) { delete out.perch; delete out.base.glow; }
    return out;
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the glass: a fixed shell and its front, hung on a rib
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.02, 0.12, 0.06), uAlpha: 0.32, uMistC: rawCol(0.69, 1, 0.8), uMist: 0.1 };
    D._mesh(S.g.vigilShell, S.m.glassB, v.glassDv, near).renderOrder = 8;
    v.shell = D._mesh(S.g.vigilShell, S.m.glassF, v.glassDv, v.grp); v.shell.renderOrder = 11;
    D._farGeo(v, v.shell, S.g.vigilFar);
    v.door = D._mesh(S.g.vigilDoor, S.m.glassF, v.glassDv, near); v.door.renderOrder = 11; v.door.position.set(HINGE[0], 0, HINGE[2]);
    // the irises: all twelve glance aside together, each inside its own lids
    v.eyesDv = { uLL: dev.u.uLL, uColor: rawCol(0.5, 0.9, 0.7), uI: 0.2 };
    v.eyes = D._mesh(S.g.vigilEyes, S.m.cryst, v.eyesDv, near);
    v.lids = new THREE.Group(); v.lids.position.set(0, 2.2, 0); v.grp.add(v.lids); D._static(dev, v, 'lids', v.lids);
    v.shade = new THREE.Group(); v.shade.position.set(0, 2.13, 0); v.grp.add(v.shade); D._static(dev, v, 'shade', v.shade);
    v.perch = new THREE.Group(); v.perch.position.set(0, 0.72, 0.44); near.add(v.perch); D._static(dev, v, 'perch', v.perch);
    // her light: soft sheets in one draw - 0 the pool on the floor, 1 the glow behind her, 2 the hood's underside, 3 the bead on
    // the spine, 4 the hood's heart, 5.. a halo on each eye of the crown: the junction's clue
    v.softDv = { uColor: rawCol(1, 1, 1), uI: 1 };
    v.soft = D._inst(S.g.quad, S.m.glowSoft, v.softDv, SHEETS, v.grp, true); v.soft.renderOrder = 7;
    v.bead = []; for (let i = 0; i <= 16; i++) v.bead.push(CURVE.getPointAt(0.05 + 0.93 * i / 16));
    // (the sheets that stay where they are: laid once; the frame moves the bead and the pool's size)
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
    const lay = (i, p, rx, ry, sx, sy) => v.soft.setMatrixAt(i, M.compose(new THREE.Vector3(...p), Q.setFromEuler(E.set(rx, ry, 0)), new THREE.Vector3(sx, sy, 1)));
    lay(0, [0, 0.03, -0.25], -Math.PI / 2, 0, 2.2, 2.2); lay(1, [0, 1.2, 0.46], 0, 0, 1.7, 3.4); lay(2, [0, 2.12, 0], -Math.PI / 2, 0, 1.0, 1.0);
    lay(3, [0, -5, 0], 0, 0, 0.42, 0.42); lay(4, [0, 2.45, -0.1], -0.5, 0, 0.8, 0.5);
    for (let i = 0; i < LENS; i++) { const a = i / LENS * TAU + 0.13; lay(5 + i, ring(a, EYE_R + 0.075, EYE_Y), 0, a, 0.3, 0.24); }
    v.netDv = { uColor: rawCol(0.69, 1, 0.8), uI: 0 };
    v.net = D._flex(STRANDS, 3, 3, S.m.filament, v.netDv, v.att);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.o = new THREE.Vector3(); v.pole = []; v.loc = new Float32Array(STRANDS * 6); v.tag = new Uint8Array(STRANDS * 3); v.of = null;
    for (let i = 0; i < 6; i++) v.pole.push(D._toWorld(dev, new THREE.Vector3((i & 1 ? 1 : -1) * (i < 2 ? 0.25 : i < 4 ? 0.36 : 0.43), 2.13, i < 2 ? 0.32 : i < 4 ? -0.2 : 0.06)));
    // (all begun as fractions)
    v.s = { lt: 0.01, L: 0.01, fl: 0.01, hope: 0.01, fear: 0.01, net: 0.01, pool: 0.01, back: 0.01, roof: 0.01, bead: 0.01, clue: 0.01, heart: 0.01, run: -0.01, wait: 3.5,
      perch: 0.01, shade: 0.01, hood: 0.01, open: 0.01, step: 0.01, turn: 0.01, ripple: 0.01, duck: 0.01, gd: 0.01, scrub: 0.01, k: 0.01, lit: 0.01, on1: 0.01, sh: 0.99, openAt: -0.01, turnAt: -0.01, perchAt: -0.51 };
    v.steps = 0; v.heard = 0; v.rang = 0.01; v.tint = '';
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, e2 = 1 - Math.exp(-dt * 2), still = st.loop ? 1 : 0, shut = st.hood ? 1 : 0;
    // 1. what she feels, eased: the server has smoothed it already
    const held = f.occ[0] || (dev.occ && dev.occ[0]);                          // (nobody in the glass: no light, whatever the tile last said)
    s.lt += ((held && st.lt > 0 ? st.lt : 0) - s.lt) * (1 - Math.exp(-dt * 3));
    s.fl += (c01(st.fl) - s.fl) * e2;
    const k = s.lt > 0.2 ? c01((s.lt - 6) / 8) : 0, lit = c01(s.lt / 6);
    s.hope += (c01((s.lt - 11.3) / 2.5) - s.hope) * e2;
    s.fear += ((s.lt > 7.4 && s.lt < 10.9 ? c01(s.fl * 1.4) : 0) - s.fear) * e2;
    // her light's own unrest: two slow waves, never faster than 1.2 Hz; a looped picture stands still
    const wave = 1 - 0.25 * s.fl * (0.5 + 0.28 * Math.sin(f.t * 4.4 + dev.seed) + 0.22 * Math.sin(f.t * 7.3 + dev.seed * 2));
    const live = st.on !== false ? 1 : 0, on1 = lit * wave * live, sh = 1 - 0.95 * s.shade;
    s.live = live;
    // 2. the parts that move
    s.perch += ((st.perch ? 1 : 0) - s.perch) * (1 - Math.exp(-dt * 3.2));
    s.shade += ((st.shade ? 1 : 0) - s.shade) * (1 - Math.exp(-dt * 2.2));
    s.hood += (shut - s.hood) * (1 - Math.exp(-dt * 2.6));
    s.open += ((st.open ? 1 : 0) - s.open) * (1 - Math.exp(-dt * 1.6));
    if (Math.abs(s.open - s.openAt) > 5e-4) { s.openAt = s.open; turn(v.door.quaternion, 1, -1.8 * s.open); }            // (a turn is written only when it moves)
    v.shade.visible = s.shade > 0.015; v.shade.scale.y = 0.05 + 1.98 * s.shade;
    v.lids.scale.y = 0.18 + 0.82 * s.hood; v.lids.visible = f.full && s.hood > 0.02;       // (a hand long: not seen past 40 m)
    v.eyes.visible = s.hood < 0.9;
    v.door.visible = v.shell.visible = s.shade < 0.97;
    // the irises: a glance aside every three seconds while the hall is watched (st.rel 0: her eyes are open and on duty)
    if (live && !still && !shut && !st.rel && st.lt > 0) s.step += dt;
    if (s.step > 3) { s.step -= 3; v.steps++; }
    s.turn += (GLANCE[v.steps % 6] - s.turn) * (1 - Math.exp(-dt * 9));
    if (Math.abs(s.turn - s.turnAt) > 5e-4) { s.turnAt = s.turn; turn(v.eyes.quaternion, 1, s.turn); }
    // 3. the colours: calm green, gold hope, white fear
    const c = v.netDv.uColor, h = s.hope, w = s.fear;
    c.r = 0.5 + 0.5 * h + 0.35 * w; c.g = 1 - 0.24 * h - 0.05 * w; c.b = 0.6 - 0.32 * h + 0.42 * w;
    const mc = v.glassDv.uMistC; mc.r = c.r * 0.8; mc.g = c.g * 0.8; mc.b = c.b * 0.8;
    const hex = dev.cfg && dev.cfg.glass;
    if (typeof hex === 'string' && hex !== v.tint) { v.tint = hex; setHex(v.glassDv.uTint, hex); v.glassDv.uTint.multiplyScalar(1.6); }
    s.k = k; s.lit = lit; s.on1 = on1; s.sh = sh;
    lights(D, dev, v, f);
    // 5. her eyes and head, for her pose
    s.duck += ((st.rel === 1 ? 1 : 0) - s.duck) * e2;
    s.gd += ((st.gd | 0) - s.gd) * (1 - Math.exp(-dt * 5));
    // 6. the net on her, and the perch under her (near only)
    const m = f.full ? D._model(f.occ[0]) : null, N = v.net;
    let y = 0.72;
    if (m) {
      m.j.hips.localToWorld(v.a.copy(ZERO)); D._toLocal(dev, v.a, v.b); y = v.b.y - 0.13;
      laceNet(m, v, N);
      D._raise(m, GLOW_ON[Math.max(0, Math.min(32, Math.floor(32 * (0.6 + 0.4 * k) * on1 * sh)))]);
    } else if (f.full) for (let i = 0; i < STRANDS; i++) N.hide(i);
    if (f.full) N.commit();
    if (s.perch < 0.2) v.perch.position.y = y;
    if (Math.abs(s.perch - s.perchAt) > 5e-4) { s.perchAt = s.perch; turn(v.perch.quaternion, 0, -1.6 * (1 - s.perch)); }
  },

  hx(D, dev, v, i, out, f) {
    const s = v.s;
    out.perch = s.perch; out.duck = s.duck; out.away = dev.seed & 1 ? 1 : -1; out.ip = s.hope;
    if (!out.gz) out.gz = [0, 0];
    out.gz[0] = -0.8 * s.gd;                                               // (st.gd +1 is HER right: the viewer's left, where a pose's gaze is negative)
  },

  // the lamp the hall's surfaces are lit by (the six nearest)
  lamp(D, dev, out) {
    const v = dev.vis, s = v && v.s;
    out.x = dev.ox - 0.3 * dev.sin; out.y = dev.oy + 1.3; out.z = dev.oz - 0.3 * dev.cos;
    if (s) out.want = 0.9 * (s.lt > 14 ? 1 : s.lt / 14) * (1 - 0.95 * s.shade) * s.live;
    out.col = v ? v.netDv.uColor : null;
  },

  onFx(D, dev, v, m) {
    if (v && m.kind === 'hollow_seen') { v.s.ripple = 1; v.s.run = 0; v.s.wait = 8; }
  },
};

// her strands: from two pads on top of the shoulder three threads fan out over the sleeve's upper edge and run down its outer
// face, crossing at the elbow, to a pad above the cuff; four ties go round the sleeve, front, outer face and back; six threads
// rise to the hood from the pads and from a third one on the edge. Where each begins and ends in its joint's frame is worked out
// once a person (cut); laceNet only carries the numbers into the world: nothing is made, no number passed on. A pad is a thread a
// finger's breadth long and three times as thick.
// How far her arm and what she wears on it come is measured once on her own mesh (sleeve): a net guessed from a pattern's name would run
// through the next tailor's puff or hang beside a bare arm.
const CUTS = 24, _t = new Float32Array(9);                                // (heights the arm is cut at: half a row of twelve each)
// her arm as she wears it, in skin pixels off its joint: out, front, back at every height, and its top. A figure with no skinned
// mesh (person.js's own boxes): the box, in a sleeve
export function sleeve(m, right) {
  const B = m.B, UA = B.upperArm, LA = B.lowerArm, E = { out: new Float32Array(CUTS), front: new Float32Array(CUTS), back: new Float32Array(CUTS), top: 1.75 };
  const sk = m.skeleton, geo = sk && m.body && m.body.geometry;
  E.out.fill(B.armW / 2 + 0.25); E.front.fill((B.armD || B.armW) / 2 + 0.25); E.back.set(E.front);
  if (!geo || !geo.index || !geo.attributes.skinIndex) return E;
  const d = right ? 'R' : 'L', s = right ? 1 : -1, arm = new Set(['shoulder', 'elbow', 'hand'].map((n) => sk.bones.indexOf(m.j[n + d]))), at = sk.boneInverses[sk.bones.indexOf(m.j['shoulder' + d])];
  if (!at || arm.has(-1)) return E;
  const ox = at.elements[12], oy = at.elements[13], oz = at.elements[14], P = geo.attributes.position.array, I = geo.attributes.skinIndex.array, K = geo.attributes.skinWeight.array, ix = geo.index.array, el = 1.5 - UA;
  const on = (v) => { let b = 0; for (let q = 1; q < 4; q++) if (K[v * 4 + q] > K[v * 4 + b]) b = q; return arm.has(I[v * 4 + b]); };
  const got = new Uint8Array(CUTS); let top = -9;
  for (let i = 0; i < ix.length; i += 3) {
    if (!on(ix[i]) || !on(ix[i + 1]) || !on(ix[i + 2])) continue;
    for (let q = 0; q < 9; q++) _t[q] = P[ix[i + (q / 3 | 0)] * 3 + q % 3] + (q % 3 === 0 ? ox : q % 3 === 1 ? oy : oz);
    top = Math.max(top, _t[1], _t[4], _t[7]);
    for (let r = 0; r < CUTS; r++) {
      const u = (r + 0.5) / CUTS * 2, y = u < 1 ? 1.5 - u * UA : el - (u - 1) * LA;
      for (let q = 0; q < 3; q++) {                                       // (where this triangle's edges pass that height)
        const a = q * 3, b = (q + 1) % 3 * 3, ya = _t[a + 1], yb = _t[b + 1];
        if (ya === yb || (ya - y) * (yb - y) > 0) continue;
        const k = (y - ya) / (yb - ya), x = s * (_t[a] + (_t[b] - _t[a]) * k), z = _t[a + 2] + (_t[b + 2] - _t[a + 2]) * k;
        if (!got[r]) { got[r] = 1; E.out[r] = x; E.front[r] = -z; E.back[r] = z; } else { E.out[r] = Math.max(E.out[r], x); E.front[r] = Math.max(E.front[r], -z); E.back[r] = Math.max(E.back[r], z); }
      }
    }
  }
  if (top > -9) E.top = Math.max(1.4, Math.min(2.4, top));
  return E;
}
export function cut(m, v) {
  const B = m.B, UA = B.upperArm, LA = B.lowerArm, P = v.loc, T = v.tag;
  v.of = m.body || B;
  for (let q = 0; q < 2; q++) {
    const E = sleeve(m, q === 1), s = q ? 1 : -1, i0 = q * ARM, n = s * 0.1;
    // (what the cloth reaches at y in the shoulder's frame (0) or the elbow's (1): of the cuts next to it the widest)
    const cutOf = (j, y) => (j ? 0.5 - y / LA * 0.5 : (1.5 - y) / UA * 0.5) * CUTS - 0.5;
    const th = (A, j, y) => { const r = Math.max(0, Math.min(CUTS - 1, Math.round(cutOf(j, y)))); return Math.max(A[Math.max(0, r - 1)], A[r], A[Math.min(CUTS - 1, r + 1)]); };
    const X = (j, y) => s * (th(E.out, j, y) + 0.25), F = (j, y) => th(E.front, j, y) + 0.2, D = (j, y) => th(E.back, j, y) + 0.2;
    let full = 0; for (let r = 0; r < 7; r++) full = Math.max(full, E.out[r]);
    const a0 = -UA * 0.42, puff = full > th(E.out, 0, a0) + 0.25;           // (a puffed sleeve: the threads end on its fullness, not behind it)
    const a1 = puff ? 1.5 - UA * 0.46 : a0, a2 = puff ? 1.5 - UA * 0.4 : -UA * 0.3, b1 = -LA + 1.3, b2 = -LA + 1.6;
    const top = E.top + 0.08, e = s * (Math.max(E.out[0], puff ? full : 0) + 0.14), f0 = E.front[0], k0 = E.back[0];
    const x1 = X(0, a1), x2 = X(0, a2), x3 = X(1, -0.6), x4 = X(1, -0.4), f1 = -F(0, a1) * 0.45, d1 = D(0, a1) * 0.45, f2 = -F(1, -0.6) * 0.5, d2 = D(1, -0.6) * 0.5, c1 = -F(1, b1) * 0.15, c2 = D(1, b2) * 0.35;
    // [joint, from, joint, to, kind]: kind 0 along the sleeve (it stands off a little), 1 taut on the cloth, 2 a pad
    const pad = (j, x, y, z) => [j, x, y, z, j, x + s * 0.12, y - 0.22, z, 2], flat = (x, z) => [0, x - s * 0.13, top, z, 0, x + s * 0.13, top, z, 2];
    const rows = [[0, n, top, -f0 * 0.55, 0, e, top - 0.08, -f0 * 0.72, 1], [0, n, top, -f0 * 0.55, 0, e, top - 0.08, 0, 1], [0, n, top, k0 * 0.55, 0, e, top - 0.08, k0 * 0.72, 1],
      [0, e, top - 0.08, -f0 * 0.72, 0, x1, a1, f1, 0], [0, e, top - 0.08, 0, 0, x2, a2, 0, 0], [0, e, top - 0.08, k0 * 0.72, 0, x1, a1, d1, 0],
      [0, x1, a1, f1, 1, x3, -0.6, d2, 0], [0, x2, a2, 0, 1, x4, -0.4, 0, 0], [0, x1, a1, d1, 1, x3, -0.6, f2, 0],
      [1, x3, -0.6, d2, 1, X(1, b1), b1, c1, 0], [1, x3, -0.6, f2, 1, X(1, b2), b2, c2, 0],
      flat(n, -f0 * 0.55), flat(n, k0 * 0.55), [0, e, top, 0, 0, e + s * 0.08, top - 0.26, 0, 2],
      pad(0, x1, a1, f1), pad(0, x1, a1, d1), pad(1, x4, -0.4, 0), pad(1, X(1, b1), b1, c1), pad(1, X(1, b2), b2, c2)];
    // the ties: from the sleeve's inner edge over its front, round the outer face, over its back to the inner edge again
    for (const [j, y0, y1] of [[0, -UA * 0.46, -UA * 0.42], [0, -UA * 0.66, -UA * 0.7], [1, -LA * 0.3, -LA * 0.35], [1, -LA * 0.61, -LA * 0.57]]) {
      const w = Math.max(th(E.out, j, y0), th(E.out, j, y1)) + 0.06, f = Math.max(th(E.front, j, y0), th(E.front, j, y1)) + 0.06, k = Math.max(th(E.back, j, y0), th(E.back, j, y1)) + 0.06, i = Math.min(w, B.armW / 2 + 0.3), y = (t) => y0 + (y1 - y0) * t;
      rows.push([j, -s * i, y(0), -f, j, s * w, y(0.35), -f, 1], [j, s * w, y(0.35), -f, j, s * w, y(0.65), k, 1], [j, s * w, y(0.65), k, j, -s * i, y(1), k, 1]);
    }
    rows.forEach((r, i) => { P.set([r[1], r[2], r[3], r[5], r[6], r[7]], (i0 + i) * 6); T[(i0 + i) * 3] = r[0]; T[(i0 + i) * 3 + 1] = r[4]; T[(i0 + i) * 3 + 2] = r[8]; });
    P.set([n, top, k0 * 0.55], (ARM * 2 + q) * 6); P.set([n, top, -f0 * 0.55], (ARM * 2 + 2 + q) * 6); P.set([e, top, 0], (ARM * 2 + 4 + q) * 6);
  }
}
function laceNet(m, v, N) {
  if (v.of !== (m.body || m.B)) cut(m, v);                                         // (somebody else, or the same one dressed anew)
  const P = v.loc, T = v.tag, a = v.a, b = v.b;
  for (let i = 0; i < ARM * 2; i++) {
    const right = i >= ARM, sh = right ? m.j.shoulderR : m.j.shoulderL, el = right ? m.j.elbowR : m.j.elbowL, o = i * 6, kind = T[i * 3 + 2];
    if (i === 0 || i === ARM) { sh.localToWorld(OUT0.copy(ZERO)); sh.localToWorld(v.o.copy(right ? XR : XL)); v.o.sub(OUT0).normalize(); }      // (outward from this arm)
    a.fromArray(P, o); b.fromArray(P, o + 3);
    (T[i * 3] ? el : sh).localToWorld(a); (T[i * 3 + 1] ? el : sh).localToWorld(b);
    if (kind === 1) N.set(i, a, b, ZEROS, W0, v.o); else if (kind === 2) N.set(i, a, b, ZEROS, PAD, v.o); else N.set(i, a, b, REST, W0, v.o);
  }
  for (let i = 0; i < 6; i++) {
    a.fromArray(P, (ARM * 2 + i) * 6); (i & 1 ? m.j.shoulderR : m.j.shoulderL).localToWorld(a);
    N.set(ARM * 2 + i, a, v.pole[i], TIE, W1, NO_UP);
  }
}
// the junction's clue: the halos round the crown breathe on the server's time, dimmest where the frame is loose
export function clueStep(D, st, s, f, still) {
  const cl = st.clue && typeof st.clue === 'object' ? st.clue.loop : null;
  if (Number.isFinite(cl)) {
    const P = D.hub && D.hub.panel;
    let u = ((P && P.rtOff !== null && P.rtNow ? P.rtNow() : f.t) - cl) / PHASE_PERIOD;
    u = (u - Math.floor(u)) * 128;
    const n = Math.min(127, Math.floor(u)), g = BEAT[n] + (BEAT[n + 1] - BEAT[n]) * (u - n);
    s.clue += glowStep((still ? 0.3 : 0.04 + 1.8 * (g - 0.56)) * s.live - s.clue);
  } else s.clue += glowStep(-s.clue);
}
// the second half of a frame: her light, its sheets and the bead (its own function: in one the calls to glowStep outgrow
// what V8 inlines, and each then makes a number)
function lights(D, dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, k = s.k, lit = s.lit, on1 = s.on1, sh = s.sh, still = st.loop ? 1 : 0, shut = st.hood ? 1 : 0;
  const c = v.netDv.uColor, e2 = 1 - Math.exp(-dt * 2);
  // 4. the light (every step through glowStep). Hers, the lenses and the relay draw nothing from the grid: they burn on when the
  // hive's power fails (the only light then); the vent's slits and the stalk's veins are the hive's and fail with it
  s.ripple *= Math.exp(-dt * 1.4);
  const work = f.tend && f.tend.model && f.tend.model.chore && f.tend.model.chore.style === 'scrape' ? 1 : 0;
  s.scrub += (work - s.scrub) * (1 - Math.exp(-dt * 0.4));
  v.glassDv.uMist += ((0.05 + 0.2 * k * lit + 0.12 * s.ripple) * (1 - 0.8 * s.scrub) * dev.look.hazeK * (0.4 + 0.6 * lit) - v.glassDv.uMist) * e2;
  v.netDv.uI += glowStep((0.25 + 0.55 * k) * on1 * sh - v.netDv.uI);
  v.gdv.uI += glowStep((0.18 * s.live * dev.glowK + 0.5 * on1) - v.gdv.uI);
  v.eyesDv.uI += glowStep((shut || st.rel > 1 ? 0.03 : st.rel === 1 ? 0.15 : 0.3 + 0.5 * k * lit + 1.1 * s.ripple) * s.live - v.eyesDv.uI);
  s.pool += glowStep((0.5 + 0.9 * k) * on1 * sh - s.pool);
  s.back += glowStep((0.9 + 1.5 * k) * on1 * sh - s.back);
  s.roof += glowStep(((0.6 + 0.9 * k) * on1 + 0.9 * s.ripple * s.live) * sh - s.roof);
  s.heart += glowStep((0.15 + 0.4 * k) * on1 - s.heart);
  pulseStep(dev, s.live ? 0.3 : 0, f);
  // the bead: every eight seconds while the relay sends, at once when a sighting goes
  if (s.run < 0) { if (s.live && !st.rel && !still && !shut && st.lt > 0) { s.wait -= dt; if (s.wait <= 0) { s.wait = 8; s.run = 0; } } } else { s.run += dt / 2.4; if (s.run > 1) s.run = -0.01; }
  s.bead += glowStep((s.run >= 0 ? 0.9 * Math.min(1, s.run * 8, (1 - s.run) * 8) * s.live : 0) - s.bead);
  const arr = v.soft.instanceMatrix.array, i0 = Math.min(15, Math.floor(Math.max(0, s.run) * 16)), fr = Math.max(0, s.run) * 16 - i0, p0 = v.bead[i0], p1 = v.bead[i0 + 1];
  arr[48 + 12] = p0.x + (p1.x - p0.x) * fr; arr[48 + 13] = p0.y + (p1.y - p0.y) * fr; arr[48 + 14] = p0.z + (p1.z - p0.z) * fr - 0.08;
  const size = 2 * (0.6 + k); arr[0] = size; arr[6] = -size;                        // (the pool: laid flat, so its second column is -z)
  clueStep(D, st, s, f, still);
  const col = v.soft.instanceColor.array;
  for (let i = 0; i < SHEETS; i++) {
    const g = i === 0 ? s.pool : i === 1 ? s.back : i === 2 ? s.roof : i === 3 ? s.bead : i === 4 ? s.heart : s.clue, j = i * 3;
    if (i === 4) { col[j] = g; col[j + 1] = g * 0.55; col[j + 2] = g * 0.18; } else { col[j] = c.r * g; col[j + 1] = c.g * g; col[j + 2] = c.b * g; }
  }
  v.soft.instanceMatrix.needsUpdate = true; v.soft.instanceColor.needsUpdate = true;
}
export default KIND;

// ---- its voice: a faint ring of glass when her light rises or falls, a dry click at each glance of the irises
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator();
    gain.gain.value = 0; o.type = 'sine'; o2.type = 'sine'; o.frequency.value = 523 + dev.seed % 40; o2.frequency.value = 1317 + dev.seed % 60;
    o.connect(gain); o2.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, gain] };
  }
  if (!v) return;
  const s = v.s, move = Math.min(1, Math.abs(s.lt - v.rang) * 0.6);
  v.rang += (s.lt - v.rang) * (1 - Math.exp(-f.dt * 0.8));
  dev.snd.gain.gain.setTargetAtTime((0.004 * c01(s.lt / 14) + 0.022 * move) * k, c.currentTime, 0.2);
  if (v.steps !== v.heard) { v.heard = v.steps; const e = au.vol.effects; if (e > 0.01) au._burst(3100, 0.02, 0.035 * k / e, 14); }
}

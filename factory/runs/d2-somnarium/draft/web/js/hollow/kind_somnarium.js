// The Somnarium (docs/hollow-kinds/somnarium.md; WP-D2.2, CLIENT 6.28): four beds under one long low fringe. A single leaning
// spine grows out of the floor behind the beds, bends over the row and carries uneven ribs; from it hang fine glass threads.
// The threads over a bed rise and fall with that sleeper's depth of sleep, one bed after another, and are brightest over the
// deepest. In the middle of the row, on the spine, hangs the hive's shift clock.
//
// WHAT EACH PART SHOWS: the threads over a bed - st.stage of that bed, st.dim and the deck's power; the bands of a bed - is she
// held, is she woken (st.wake lifts them); the clock's hand - st.sh, and cut it hangs dead (it has stopped moving while the
// shift goes on); the seam under the beds - st.warm.
//
// The beds stand two metres apart along the device's left (hive2/deck3.sleep_rock), heads toward +z; the stand cell is behind
// the heads of the first two, so nothing roots there. No thread comes within half a metre of a face.
import * as THREE from 'three';
import { sweep, merge, longBone, ribBand, boneKnot, rootFlare, tendonWrap, spineColumn, filaments, pathArc, seeded, xf } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

const BEDS = 4, PITCH = 2, BED_Y = 0.62, BED_Z = -0.5, HIP_Z = -0.876;       // (HIP_Z: dev_somnarium.body_at, a 1.67 m woman)
const LEN = 2.06, HALF = 0.52;                                             // a bed's length and half its width
const bedX = (i) => -PITCH * i;
// the spine: rooted behind the far beds, up, and over the row to its free end past the first bed
const SPINE = [[-5.0, -0.02, 0.42], [-5.42, 0.7, 0.62], [-5.2, 1.5, 0.52], [-4.2, 2.08, 0.2], [-2.6, 2.3, -0.02], [-1.0, 2.24, -0.12], [0.36, 1.98, -0.22]];
const CURVE = new THREE.CatmullRomCurve3(SPINE.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const at = (t) => { const p = CURVE.getPointAt(t); return [p.x, p.y, p.z]; };
// where the spine passes over x (its upper reach only)
const over = (x) => { let a = 0.42, b = 1; for (let i = 0; i < 24; i++) { const m = (a + b) / 2; if (CURVE.getPointAt(m).x < x) a = m; else b = m; } return (a + b) / 2; };
const CLOCK = [-3.0, 1.72, -0.24], CLOCK_R = 0.3;
const RIBS = [[-5.35, 1.0, 0.06], [-4.55, 1.28, 0.0], [-3.55, 0.86, -0.1], [-2.35, 1.22, 0.05], [-1.35, 0.74, -0.05], [-0.4, 1.12, 0.08]];     // x, reach, drop
const DEPTH = [0.16, 0.45, 1.0, 0.68];                                     // the light over a bed by its sleeper's stage

const FLAT = (k) => [[1, 0], [0.7, k * 0.8], [0, k], [-0.7, k * 0.8], [-1, 0], [-0.7, -k * 0.8], [0, -k], [0.7, -k * 0.8]];

function bed(i, q, bone, chitin, sinew) {
  const x = bedX(i), rnd = seeded(40 + i), z0 = BED_Z + LEN / 2, z1 = BED_Z - LEN / 2, far = q < 0.7;
  // the hide she lies on, dished a little; and a rest for her head
  sinew.push(xf(merge([new THREE.BoxGeometry(HALF * 1.92, 0.07, LEN - 0.06, 1, 1, far ? 1 : 3)]), [x, BED_Y - 0.035, BED_Z]));
  if (!far) sinew.push(sweep([[x - 0.2, BED_Y + 0.015, z0 - 0.2], [x, BED_Y + 0.005, z0 - 0.17], [x + 0.2, BED_Y + 0.015, z0 - 0.2]], 0.05, { radial: 6, segs: 8, cap: true, q }));
  // two rails of bone, no two alike
  for (const s of [-1, 1]) {
    const lift = 0.03 * rnd();
    bone.push(ribBand([[x + s * HALF, BED_Y + 0.1 + lift, z0 + 0.02], [x + s * (HALF + 0.05), BED_Y + 0.02, z0 - 0.5], [x + s * (HALF + 0.02), BED_Y - 0.03, BED_Z - 0.3], [x + s * HALF * 0.86, BED_Y + 0.05 + lift, z1 - 0.02]],
      0.042, { q: 0.3, segs: 5, radial: 6, tip: 0.5, keelSide: s }));
  }
  // the keel under her, rooted in the floor: one mass, not legs
  chitin.push(sweep([[x + 0.03, 0, BED_Z + 0.12], [x, 0.2, BED_Z + 0.06], [x, 0.42, BED_Z], [x, BED_Y - 0.07, BED_Z]], (t) => 0.27 - 0.32 * t + 0.33 * t * t, { radial: far ? 5 : 8, segs: 5, q: 1 }));
  if (far) return;
  for (let k = 0; k < 4; k++) {                                              // ribs from the keel to the rails
    const z = z0 - 0.3 - k * 0.48 - 0.1 * rnd(), s = k % 2 ? 1 : -1;
    for (const d of [s, -s]) bone.push(sweep([[x, 0.36 + 0.06 * rnd(), BED_Z + (z - BED_Z) * 0.35], [x + d * HALF * 0.6, 0.4, z], [x + d * (HALF + 0.02), BED_Y - 0.02, z]], (t) => 0.026 - 0.012 * t, { radial: 3, segs: 3, q: 1 }));
  }
}

// one bed's bands: one over both shins from rail to rail, and a broad claw from each rail laid over the sleeve of her upper
// arm. Nothing crosses her body. (She takes x +-0.49, and 0.31 over the bed: check_pose.py, 1.67 m)
function bands() {
  const o = { profile: FLAT(0.14), radial: 6, segs: 5, q: 1, up: [0, 0, 1], cap: true }, z = HIP_Z + 0.56, zs = HIP_Z - 0.33;
  const claw = (s) => sweep([[s * 0.6, -0.02, z + 0.05], [s * 0.61, 0.24, z + 0.02], [s * 0.5, 0.36, z], [s * 0.36, 0.335, z - 0.01]], (t) => 0.06 - 0.022 * t, o);
  return merge([sweep([[-0.58, -0.02, zs], [-0.42, 0.27, zs], [0, 0.35, zs], [0.42, 0.27, zs], [0.58, -0.02, zs]], 0.055, o), claw(-1), claw(1)]);
}

// one bed's threads, hanging from y 0: a deep fringe, longer at its middle, every thread its own length and lean
function fringe(q) {
  const rnd = seeded(77), n = q < 0.7 ? 14 : 34, paths = [];
  for (let k = 0; k < n; k++) {
    const x = -1 + 2 * (k + 0.2 + 0.6 * rnd()) / n, z = (rnd() - 0.5) * 0.5, L = 0.36 + 0.26 * Math.cos(x * 1.5) + 0.2 * rnd();
    paths.push([[x, 0, z * 0.25], [x + 0.03 * (rnd() - 0.5), -L * 0.45, z * 0.8], [x + 0.08 * (rnd() - 0.5), -L, z]]);
  }
  return filaments(paths, { q: 0.2, w: q < 0.7 ? 0.016 : 0.008 });
}

function shapes(g) {
  if (g.somFringe) return;
  g.somFringe = fringe(1); g.somFringeFar = fringe(0.45); g.somBands = bands();
  g.somHand = merge([ribBand([[0, -0.06, 0], [0.012, 0.1, 0], [0, CLOCK_R * 0.86, 0]], 0.03, { q: 0.5, segs: 10, tip: 0.25, up: [0, 0, 1] }), boneKnot([0, -0.07, 0], 0.045, { q: 0.4, seed: 3 })]);
}

const M = new THREE.Matrix4();
const ROOT = [0, 1, 2, 3].map((i) => at(over(Math.min(0.2, bedX(i)))));

const KIND = {
  tier: 'row', deck: 3, at: [-3, 1.2, -0.4], low: 0, far: true, batch: true, ownGlow: true,
  seats: [0, 1, 2, 3].map((i) => [bedX(i), BED_Y, HIP_Z, Math.PI]), pose: 'somnarium',
  standin: { on: 'doze', off: 'doze', night: 'doze', mix: [['dream', 0.3]] },
  demo: { st: { stage: '2131', dim: 0, warm: 0, sh: 0.35, wake: 0 }, st2: { stage: '2302', dim: 0.4, warm: 1, sh: 0.8, wake: 4 }, occ: 4 },
  reads: ['stage', 'dim', 'warm', 'sh', 'wake'],
  budget: { draws: 7, drawsFar: 2, tris: 8000 }, lod: { crowd: 20 },
  view: [1.2, 6.4, 0.16, 0.5, 2.5], detail: [-3, 1.5, -0.3, 2.4, 0.35, 0.05], cam: [5.4, 1.9, -0.18],
  beacons: [[-3, 1.8, -0.2, 2.2, '#a8c8ff']],
  pick: [[-6.45, 0, -1.55, 0.45, 0.85, 0.55], [-5.7, 0.85, -0.5, 0.45, 2.45, 0.8]],
  service: { wake: ['guide', [-1.0, 1.0, 0.1], 'wand'], restart: ['crank', [-3.0, 1.45, -0.34]], _: ['probe', [-3.0, 1.3, -0.3], 'wand'] },
  sound: { r: 11, fn: 'somnarium' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], glow = [];
    for (let i = 0; i < BEDS; i++) bed(i, q, bone, chitin, sinew);
    if (far) bone.push(sweep(SPINE, (t) => 0.13 - 0.06 * t, { radial: 5, segs: 3, knot: 0.4, q: 1 }));
    else {
      const s = spineColumn(SPINE, { q: 0.3, pitch: 0.62, scale: (t) => 1.25 - 0.6 * t, vert: { r: 0.1, h: 0.25, proc: 0.17, trans: 0.1 }, back: [0, 1, 0] });
      bone.push(s.bone); if (s.discs) chitin.push(s.discs); sinew.push(s.ligament);
    }
    bone.push(rootFlare([-5.0, 0, 0.42], [0, 1, 0], 0.14, { q: 0.3, seed: 8, spread: 2.2, h: 0.32 }));
    // a second hold on the floor, between the middle beds, so that the long reach is carried
    bone.push(longBone([-3.05, 0, 0.42], at(over(-2.95)), { q: far ? 0.3 : 0.5, r: 0.045, ends: 1.8, bow: 0.06, seed: 6 }));
    // the ribs: from the spine forward over the row, each its own length, one short and bound
    RIBS.forEach(([x, reach, drop], i) => {
      const a = at(over(x)), path = [a, [a[0] + 0.05, a[1] + 0.13, a[2] - reach * 0.4], [a[0] - 0.04, a[1] + 0.02 - drop, a[2] - reach * 0.8], [a[0], a[1] - 0.2 - drop, a[2] - reach]];
      bone.push(ribBand(path, 0.045 - 0.004 * (i % 3), { q: far ? 0.3 : 0.4, segs: 5, radial: 6, tip: 0.3, keelSide: i % 2 ? 1 : -1 }));
      if (!far && i % 2 === 0) sinew.push(tendonWrap(path, 0.02, 0.1, 0.045, { q: 0.4, turns: 1.6, a0: i }));
    });
    // the clock: a ring of claw segments of uneven weight, hung from the spine by two tendons; its hours are slits of light
    const [cx, cy, cz] = CLOCK, top = at(over(cx));
    for (let k = 0; k < (far ? 1 : 8); k++) {
      if (far) { bone.push(sweep(pathArc(CLOCK, CLOCK_R, 0, TAU, 12, 'z'), 0.03, { closed: true, radial: 4, nseg: 12, q: 1 })); break; }
      const a0 = k / 8 * TAU + 0.05, a1 = (k + 1) / 8 * TAU - 0.09;
      bone.push(sweep(pathArc(CLOCK, CLOCK_R, a0, a1, 4, 'z'), (t) => 0.036 - 0.018 * t + 0.006 * (k % 3), { radial: 5, nseg: 4, cap: true, q: 1 }));
      const m = (k + 1) / 8 * TAU - 0.02;
      glow.push(sweep([[cx + Math.cos(m) * 0.27, cy + Math.sin(m) * 0.27, cz], [cx + Math.cos(m) * 0.33, cy + Math.sin(m) * 0.33, cz]], 0.006, { radial: 3, nseg: 1, q: 1 }));
    }
    for (const s of [-1, 1]) sinew.push(sweep([[cx + s * 0.2, cy + 0.22, cz], [cx + s * 0.12, (cy + top[1]) / 2 + 0.12, (cz + top[2]) / 2], [top[0] + s * 0.05, top[1], top[2]]], 0.014, { radial: 4, segs: 5, q: 1 }));
    // the warmth: a seam along the underside of each bed's keel side
    for (let i = 0; i < BEDS; i++) glow.push(sweep([[bedX(i) - HALF * 0.8, BED_Y - 0.09, BED_Z + 0.7], [bedX(i) - HALF * 0.86, BED_Y - 0.1, BED_Z - 0.1], [bedX(i) - HALF * 0.8, BED_Y - 0.09, BED_Z - 0.8]], 0.006, { radial: 3, segs: 3, q: 1 }));
    return { base: { bone, chitin, sinew, glow } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.fr = { uColor: dev.u.uGlowC, uI: 0.01, uTime: dev.u.uTime };
    v.fringe = D._inst(S.g.somFringe, S.m.filament, v.fr, BEDS, v.grp, true);
    D._farGeo(v, v.fringe, S.g.somFringeFar);
    v.bands = D._inst(S.g.somBands, S.m.cart, dev.u, BEDS, near);
    for (let i = 0; i < BEDS; i++) {
      v.fringe.setMatrixAt(i, M.makeTranslation(bedX(i), ROOT[i][1] - 0.04, ROOT[i][2])); v.bands.setMatrixAt(i, M.makeTranslation(bedX(i), BED_Y - 0.02, 0));
    }
    v.mat = v.fringe.instanceMatrix.array; v.col = v.fringe.instanceColor.array; v.bmat = v.bands.instanceMatrix.array;
    v.hand = D._mesh(S.g.somHand, S.m.bone, dev.u, near);
    v.hand.position.set(CLOCK[0], CLOCK[1], CLOCK[2] - 0.03);
    v.lit = new Float64Array(BEDS).fill(0.1); v.up = new Float64Array(BEDS); v.nod = new Float64Array(2);      // (nod: the hand's angle, and how dead it hangs)
    v.last = new Float64Array(2); v.last[0] = -1; v.chime = new Float64Array(1);
  },

  frame(D, dev, v, f) {
    const st = dev.st, dt = f.dt, pw = dev.pwK, dim = Math.min(1, Math.max(0, +st.dim || 0)), warm = Math.min(1, Math.max(0, +st.warm || 0));
    pulseStep(dev, 0.1, f);
    const word = typeof st.stage === 'string' ? st.stage : '', wake = st.wake | 0, ez = 1 - Math.exp(-dt * 0.7);
    // the threads: each bed's own depth, its breath a quarter turn behind the bed before it
    for (let i = 0; i < BEDS; i++) {
      const c = word.charCodeAt(i) - 48, some = !!dev.slots[i], want = (some ? DEPTH[c >= 0 && c < 4 ? c : 0] : 0.07) * (1 - 0.7 * dim) * (0.12 + 0.88 * pw);
      v.lit[i] += (want - v.lit[i]) * ez;
      const s = Math.sin(dev.ph - i * TAU / 4), k = v.lit[i] * (1 + 0.15 * s), c3 = i * 3;
      v.col[c3] = k; v.col[c3 + 1] = k; v.col[c3 + 2] = k;
      v.mat[i * 16 + 5] = 0.92 + (0.03 + 0.09 * v.lit[i]) * s;                  // (the length of the threads: they rise and fall)
    }
    v.fringe.instanceMatrix.needsUpdate = true; v.fringe.instanceColor.needsUpdate = true;
    v.fr.uI += glowStep(0.75 * dev.glowK - v.fr.uI);
    if (v.gdv) v.gdv.uI += glowStep((0.22 + 0.5 * warm) * (1 - 0.4 * dim) * dev.glowK - v.gdv.uI);
    if (!f.full) return;
    // the bands: down over a sleeper, swung up and back when she is woken or gone
    for (let i = 0; i < BEDS; i++) {
      const open = !dev.slots[i] || (wake >> i & 1) ? 1 : 0;
      v.up[i] += (open - v.up[i]) * (1 - Math.exp(-dt * 1.6));
      v.bmat[i * 16] = 1 + 0.1 * v.up[i]; v.bmat[i * 16 + 5] = 1 - 0.7 * v.up[i];
      v.bmat[i * 16 + 13] = BED_Y - 0.02 + (dev.slots[i] ? 0.4 * v.up[i] : 0);      // (woken: lifted off her; an empty bed's lie flat along the rails)
    }
    v.bands.instanceMatrix.needsUpdate = true;
    // the clock's hand creeps with the shift, clockwise to one who faces it from the beds' feet
    const sh = Math.min(1, Math.max(0, +st.sh || 0));
    if (sh !== v.last[0]) { v.last[0] = sh; v.last[1] = 0; } else v.last[1] += dt;
    // (a clock that has not moved in most of a minute is dead: its hand drops to where its own weight takes it)
    v.nod[1] += ((v.last[1] > 50 ? 1 : 0) - v.nod[1]) * (1 - Math.exp(-dt * 2.5));
    let d = sh * TAU - v.nod[0]; d -= TAU * Math.round(d / TAU);
    v.nod[0] += d * (1 - Math.exp(-dt * 0.9));
    v.hand.rotation.z = v.nod[0] + v.nod[1] * (Math.PI + 0.12 - v.nod[0]) + 0.006 * pw * (1 - v.nod[1]) * Math.sin(dev.ph * 5);
  },
};
export default KIND;

// Its voice: the breath of the ward, and every half minute or so one thread touches another.
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 58 + dev.seed % 4; lp.type = 'lowpass'; lp.frequency.value = 180;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain] };
  }
  const mur = dev.cfg && Number.isFinite(dev.cfg.murmur) ? dev.cfg.murmur : 0.5;
  dev.snd.gain.gain.setTargetAtTime(0.05 * k * mur * (0.7 + 0.3 * Math.sin(dev.ph)), c.currentTime, 0.4);
  if (!v) return;
  v.chime[0] += f.dt;
  if (v.chime[0] > 21 + (dev.seed % 17)) { v.chime[0] = 0; const e = au.vol.effects; if (e > 0.01) au._burst(3100, 0.05, 0.025 * k * mur / e, 14); }
}

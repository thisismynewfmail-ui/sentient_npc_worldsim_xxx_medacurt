// kind_palate.js - the Palate: a fold of the hive's gut (CLIENT 6.27). One long coil of ringed gut comes up out of the floor,
// stacks itself in three runs behind and over a couch and goes down into the floor again, gripped by five unequal ribs and by
// a spine that rises behind her back, arches over the coils and lets the glass crop down at her right. What goes in on her
// left (the hopper) comes round her as slurry and is offered to her on her right.
//
// WHAT EACH PART SHOWS: the bulges rolling through the gut - it is on and has power; the crop's level and colour - st.bt, the
// batch, from brown to green; gold - st.home; grey, and never gold - st.sour; the bone cup on its arm - st.cup, and how she
// answers it; the pressed portions in the dish - st.gel; the glyph on the crop's collar - the valves' clue (st.clue).
//
// THE CUP'S RULE (audit; CLIENT 11.1 #3): nothing of it comes nearer to her lips than CUP_AIR (0.05 m; the law is 0.04). When
// she refuses it stops 0.25 m away and goes. It goes by itself after four seconds. She takes it, or not.
import * as THREE from 'three';
import { c01, rawCol, mergeX, sweep, latheX, rootFlare, boneKnot, tendonWrap, ribBand, longBone, spineColumn, conduit, flask, seatGeo, withAttr } from './biomech.js';
import { FLUIDS, setWord } from './bmat.js';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { glyphWord } from './panel_math.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { TROUGH, STEP } from './pose_palate.js';

// ---- the plan of the body: metres, x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const SEAT = [0, 0.55, 0.1];                         // the couch (poses.SEATS.couch), as the row and body_at have it
const CROP = [0.96, 1.42, -0.16], CROP_H = 0.46;     // the crop's foot, its glass's height
const HOPPER = [-1.02, 1.1, -0.1];                   // the hopper's throat; its mouth is 0.3 over it
const DISH = [1.08, 0.8, -0.34];                     // where the pressed gel is laid
const SHOULDER = [0.84, 1.36, -0.24], REST = [0.74, 1.16, -0.52];     // the cup arm's root; the cup folded under the tap
const L1 = 0.5, L2 = 0.46, CUP_R = 0.032;
const CUP_AIR = 0.05, CUP_SHY = 0.25, CUP_S = 1.5, CUP_STAY = 4, CUP_WAIT = 9;
const LOCK = 'sour';
const R = 0.335;                                     // the gut's radius

// the gut: right foot, a run behind the couch, the turn at her left, a run back, the turn at her right, over her, down
const GUT = [[2.6, -0.2, 0.98], [2.46, 0.4, 0.74], [1.5, 0.42, 0.62], [0.66, 0.45, 1.16], [-0.66, 0.45, 1.16], [-1.5, 0.42, 0.64], [-2.32, 0.46, 0.6],
  [-2.62, 0.84, 0.6], [-2.3, 1.2, 0.6], [-1.55, 1.2, 0.66], [-0.7, 1.22, 1.42], [0.7, 1.22, 1.42], [1.6, 1.22, 0.68], [2.34, 1.28, 0.6], [2.68, 1.68, 0.58],
  [2.3, 2.08, 0.58], [1.5, 2.2, 0.56], [0.6, 2.44, 0.55], [-0.6, 2.5, 0.55], [-1.6, 2.34, 0.6], [-2.5, 2.16, 0.74], [-3.08, 1.6, 0.94], [-3.14, 0.7, 1.02], [-3.04, -0.2, 1.04]];
// the three shapes of a fold (tile.g.seg): 0 stands higher at her right, 2 higher at her left, 1 level
const lift = (seg) => (seg === 0 ? 0.045 : seg === 2 ? -0.045 : 0);
const gutPath = (seg) => GUT.map(([x, y, z]) => [x, y < 0 ? y : y * (1 + lift(seg) * x), z]);
// the windows, where the wall is thin and the slurry shows: [from, to] along the gut (0..1)
const WINDOWS = [[0.1, 0.145], [0.3, 0.335], [0.545, 0.575], [0.695, 0.74], [0.765, 0.815]];
const LOBE = 44;                                     // the pinches along it
const gutR = (t) => { const c = Math.cos(Math.PI * LOBE * t), n = 1 + 0.05 * Math.sin(t * 57) + 0.03 * Math.sin(t * 131 + 1); return R * n * (0.9 + 0.13 * (1 - c * c * c * c)); };
const inWindow = (t) => { for (const w of WINDOWS) if (t > w[0] - 1e-6 && t < w[1] + 1e-6) return true; return false; };
const steps = (a, b, n) => { const o = []; for (let i = 0; i <= n; i++) o.push(a + (b - a) * i / n); return o; };
const curveOf = (path) => new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');

// the spine: from the floor behind the couch, up between the runs, over the topmost and down to the crop's collar
const SPINE = [[0, -0.03, 0.66], [0.02, 0.5, 0.74], [0, 1.1, 0.96], [-0.02, 1.75, 1.0], [0, 2.45, 1.06], [0.1, 2.96, 0.76], [0.36, 3.02, 0.2], [0.72, 2.72, -0.16], [0.95, 2.36, -0.2]];
// the ribs: x at the floor, how high they reach over the top run, their width; the third is short: it was broken and is bound
const RIBS = [[-2.12, 1, 0.062], [-1.44, 0.96, 0.05], [1.46, 0.97, 0.055], [1.9, 0.58, 0.046], [2.2, 1, 0.06]];
const ribPath = ([x, k]) => {
  const p = [[x * 1.02, -0.02, 0.0], [x * 1.05, 0.45, 0.2], [x * 1.02, 1.2, 0.235], [x * 0.99, 2.05, 0.15], [x * 0.96, 2.66, 0.36], [x * 0.94, 2.72, 0.84]];
  return k < 0.8 ? p.slice(0, 3).concat([[x * 1.0, 1.62, 0.2]]) : p.map((q) => [q[0], q[1] * (q[1] > 1.5 ? k : 1), q[2]]);
};

const at = (g, p) => g.translate(p[0], p[1], p[2]);
const segOf = (dev) => { const s = dev && dev.g ? dev.g.seg : 1; return s === 0 || s === 2 ? s : 1; };
const PIECES = 7;                                    // the skinned draw: two arm bones, the cup, four portions of gel

// ---- shapes whose channels a shader reads (aT, aW, aR, aK): merge() in the manager drops those, so they are made once here
// for all devices of the kind, in D.S.g under this kind's own names (the manager disposes them)
function shapes(g, seg) {
  const key = 'palateGut' + seg;
  if (!g[key]) {
    const path = gutPath(seg), wall = (n, radial) => {
      const out = [];
      let a = 0;
      for (const w of [...WINDOWS, [1, 1]]) { const m = Math.max(2, Math.round((w[0] - a) * n)); out.push(sweep(path, gutR, { ts: steps(a, w[0], m), radial, aR: true })); a = w[1]; }
      return mergeX(out);
    };
    const pane = (k, n, radial) => mergeX(WINDOWS.map((w) => sweep(path, (t) => gutR(t) * k, { ts: steps(w[0] - 0.004, w[1] + 0.004, n), radial, aR: true })));
    g[key] = wall(190, 11); g[key + 'F'] = wall(60, 6);
    g['palateSlurry' + seg] = pane(0.93, 9, 11); g['palateSlurry' + seg + 'F'] = pane(1.0, 3, 6);
  }
  if (g.palateCrop) return;
  const f = flask({ q: 0.6, h: CROP_H, r: 0.15, claws: 0, tubes: 0, seed: 31 }), ff = flask({ q: 0.4, h: CROP_H, r: 0.15, claws: 0, tubes: 0, seed: 31 });
  g.palateCrop = f.fluid; g.palateCropF = ff.fluid; g.palateGlass = f.glass;
  for (const p of [f, ff]) for (const k of ['cap', 'claws']) p[k].dispose();
  ff.glass.dispose();
  // the skinned pieces: 0, 1 the arm's bones (1 long along y, about their middles, radius 1); 2 the cup, its mouth +y, its
  // stem to the wrist; 3..6 the portions, each a pressed ridged block of its own proportions
  const pc = [], key2 = (geo, k) => { const n = geo.attributes.position.count, a = new Float32Array(n).fill(k); geo.setAttribute('aK', new THREE.Float32BufferAttribute(a, 1)); pc.push(geo); };
  for (let k = 0; k < 2; k++) key2(sweep([[0, -0.5, 0], [0.12, -0.2, 0], [0.12, 0.2, 0], [0, 0.5, 0]], (t) => 0.62 + 0.75 * Math.exp(-(((t - 0.02) / 0.06) ** 2)) + 0.6 * Math.exp(-(((t - 0.98) / 0.05) ** 2)), { radial: 7, nseg: 12, cap: true }), k);
  const bowl = latheX([[0, -0.026], [0.014, -0.024], [0.027, -0.01], [CUP_R, 0.012], [CUP_R - 0.004, 0.013], [0.024, -0.004], [0.012, -0.015], [0, -0.017]], { seg: 14 });
  key2(mergeX([bowl, sweep([[0, -0.024, 0], [0.012, -0.05, 0], [0.05, -0.075, 0], [0.1, -0.07, 0]], (t) => 0.0065 + 0.007 * t, { radial: 6, nseg: 8, cap: true })]), 2);
  for (let i = 0; i < 4; i++) {
    const w = 0.052 + 0.008 * (i % 2), h = 0.036 + 0.006 * (i % 3);
    key2(sweep([[0, 0, -0.062], [0, 0, 0.062]], (t) => 1 - 0.12 * Math.abs(Math.cos(t * TAU * 2.5)), { profile: [[w, h * 0.7], [w * 0.8, h], [-w * 0.8, h], [-w, h * 0.7], [-w, -h * 0.4], [w, -h * 0.4]].map((p) => [p[1], p[0]]), nseg: 14, cap: true }), 3 + i);
  }
  for (const x of pc) for (const n of ['aT', 'aW']) withAttr(x, n, 0);
  g.palateArm = mergeX(pc);
}

// numbers and places the frame reads (never made there)
const LIPS = new THREE.Vector3(0, 1, -5.6), NOSE = new THREE.Vector3(0, 1, -9.6);         // her head's joint frame, skin pixels
const LIPS0 = new THREE.Vector3(0.005, SEAT[1] + 0.9, SEAT[2] + 0.02), AHEAD0 = new THREE.Vector3(0, 0.3, -0.95).normalize();
const SHOULDER_V = new THREE.Vector3(...SHOULDER), REST_V = new THREE.Vector3(...REST), POLE = new THREE.Vector3(0.75, -0.35, -0.45), UPV = new THREE.Vector3(0, 1, 0);
const BROWN = [0.3, 0.2, 0.1], GREEN = [0.3, 0.6, 0.24], GOLD = [0.94, 0.75, 0.31], GREY = [0.34, 0.35, 0.34];
const smooth = (x) => { const t = x < 0 ? 0 : x > 1 ? 1 : x; return t * t * (3 - 2 * t); };
function tintTo(c, bt, home, sour, k) {
  for (let i = 0; i < 3; i++) {
    let x = BROWN[i] + (GREEN[i] - BROWN[i]) * bt;
    x += (GOLD[i] - x) * home; x += (GREY[i] - x) * sour; x *= k;
    if (i === 0) c.r = x; else if (i === 1) c.g = x; else c.b = x;
  }
}

const KIND = {
  tier: 'standard', at: [0, 1.4, 0.3], far: true, batch: true,
  variant: (dev) => String(segOf(dev)) + (dev && dev.g && dev.g.chute ? 'c' : ''),
  seats: [seat(SEAT[0], SEAT[1], SEAT[2])], pose: 'palate',
  standin: { on: 'endure', off: 'doze', mix: [['resist', 0.15], ['watch', 0.15]] },
  demo: { st: { bt: 0.35, home: 0, cup: 0, gel: 0.4, sour: 0, clue: { sour: [1, 0, 2] } }, st2: { bt: 0.9, home: 1, cup: 1, gel: 1, sour: 0, clue: { sour: [1, 0, 2] } }, occ: 1 },
  reads: ['bt', 'home', 'cup', 'gel', 'sour', 'clue'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.35, 5.4, 0.1, 0.4, 2.5], detail: [0.55, 1.4, -0.2, 1.9, 0.5, 0.08], cam: [5.4, 1.8, -0.1],
  beacons: [[0, 2.45, 0.3, 1.8, 'slurry'], [CROP[0], CROP[1] + 0.25, CROP[2], 0.5, '#a8e070', (d) => (0.25 + 0.5 * c01(d.st.bt)) * d.glowK]],
  pick: [[-2.9, 0, 0.1, 2.9, 2.85, 1.3], [-1.25, 0, -0.75, 1.25, 1.95, 0.1]],
  // where a chore's hands go: into the hopper's mouth, onto the crop's collar, over the dish. Each > 0.6 m from her
  service: { carry: ['pour', [HOPPER[0], 1.42, -0.24], 'crate'], collect: ['lift', [DISH[0], DISH[1] + 0.06, DISH[2]]], service: ['tap', [CROP[0] + 0.04, 1.86, -0.34]], _: ['probe', [CROP[0] + 0.1, 1.5, -0.36], 'wand'] },
  sound: { r: 18, fn: 'palate' },

  // ---- the still parts: called twice a variant (q 1 near, 0.45 far)
  parts(q, variant) {
    const far = q < 0.7, qb = far ? 0.4 : 0.7, bone = [], chitin = far ? bone : [];
    const seg = +(variant || '1')[0] || 0, path = gutPath(seg), C = curveOf(path);
    // the spine, rooted behind the couch, thinning to the crop's collar
    if (far) bone.push(sweep(SPINE, (t) => 0.115 - 0.06 * t, { radial: 5, segs: 6, knot: 0.42, q: 1 }));
    else { const s = spineColumn(SPINE, { q: 0.45, pitch: 0.21, scale: (t) => 1.12 - 0.62 * t, vert: { r: 0.088, h: 0.12, proc: 0.12, trans: 0.08 }, back: [0, 0, 1], seed: 7 }); bone.push(s.bone); chitin.push(s.discs, s.ligament); }
    bone.push(rootFlare([0, 0, 0.66], [0, 1, 0], 0.1, { q: qb, seed: 5, spread: 2.2, h: 0.26, roots: 4 }));
    // the ribs that hold the coils, each grown out of the floor; the broken one bound with tendon to its neighbour's side
    RIBS.forEach((r, i) => {
      const p = ribPath(r);
      bone.push(ribBand(p, r[2], { q: qb, segs: 8, tip: 0.4, keelSide: 1, up: [1, 0, 0], twist: 0.25, aK: i }), rootFlare([p[0][0], 0, p[0][2]], [0, 1, 0], r[2] * 0.95, { q: qb, seed: 30 + i, spread: 2, h: 0.16, roots: far ? 0 : 3 }));
      if (!far) chitin.push(tendonWrap(p, r[1] < 0.8 ? 0.6 : 0.42, r[1] < 0.8 ? 0.95 : 0.48, r[2] * 0.95, { q: 0.5, turns: r[1] < 0.8 ? 3.2 : 1.6, a0: i }));
    });
    // the gut's own rings of cartilage-bone: a hoop at every few pinches, tilted and uneven; three to a window
    const hoop = (t, k, w) => {
      const p = C.getPointAt(t), d = C.getTangentAt(t), g = latheX([[k, -w], [k + 0.026, -w * 0.5], [k + 0.03, w * 0.4], [k, w]], { seg: far ? 7 : 15, q: 1 });
      return g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UPV, d)).translate(p.x, p.y, p.z);
    };
    for (let i = 1; i < LOBE; i += far ? 6 : 3) { const t = i / LOBE; if (!inWindow(t)) bone.push(hoop(t, gutR(t) * 0.99, 0.03 + 0.012 * ((i * 7) % 3))); }
    for (const w of WINDOWS) for (let i = 0; i < 3; i++) { if (far && i === 1) continue; const t = w[0] + (w[1] - w[0]) * i / 2; bone.push(hoop(t, gutR(t) * 1.0, i === 1 ? 0.016 : 0.034)); }
    for (const e of [0.016, 0.984]) { const p = C.getPointAt(e); chitin.push(rootFlare([p.x, 0, p.z], [0, 1, 0], R * 0.96, { q: qb, seed: 40 + (e > 0.5 ? 1 : 0), spread: 1.5, h: 0.3, roots: far ? 0 : 5 })); }

    // the couch, grown from the spine: the library's seat, its back let down to her lean, a ribbed step under her soles
    const c = seatGeo('couch', { q: far ? 0.25 : 0.5, arm: null }), H = c.hinge, lean = new THREE.Matrix4().makeRotationX(0.35).setPosition(H[0], H[1], H[2] + SEAT[2]);
    bone.push(at(c.frame, [0, 0, SEAT[2]]), c.back.applyMatrix4(lean)); chitin.push(at(c.pad, [0, 0, SEAT[2]]), c.backPad.applyMatrix4(lean));
    if (!far) bone.push(longBone([0, 0.55, 0.42], [0.02, 0.62, 0.74], { q: qb, r: 0.04, knobs: 1, seed: 3 }), longBone([0, 1.0, 0.62], [0, 1.08, 0.9], { q: qb, r: 0.032, knobs: 1, seed: 4 }));
    const fy = SEAT[1] + STEP.y - 0.02, fz = SEAT[2] + STEP.z;
    for (let i = 0; i < (far ? 1 : 3); i++) bone.push(ribBand([[-0.27, fy + 0.02, fz + i * 0.075], [0, fy - 0.004 * i, fz + i * 0.075 - 0.02], [0.27, fy + 0.02, fz + i * 0.075]], 0.024, { q: qb, tip: 0.9, keel: 0, up: [0, 1, 0] }));
    for (const s of [-1, 1]) bone.push(sweep([[s * 0.24, 0.46, -0.1], [s * 0.27, 0.36, -0.3], [s * 0.26, fy - 0.01, fz + 0.06], [s * 0.3, 0.02, fz + 0.12]], (t) => 0.026 - 0.006 * Math.sin(t * Math.PI), { radial: 6, segs: 9, q: far ? 0.5 : 0.8, cap: true }));
    // the troughs under her forearms, on struts out of the couch's flanks, a loose cuff over each wrist
    for (const s of [-1, 1]) {
      const g = [s * TROUGH.x, SEAT[1] + TROUGH.y, SEAT[2] + TROUGH.z - 0.03], run = [[g[0] - s * 0.01, g[1] - 0.05, g[2] - 0.05], [g[0] + s * 0.02, g[1] - 0.052, g[2] + 0.1], [g[0] + s * 0.055, g[1] - 0.04, g[2] + 0.27]];
      const half = []; for (let i = 0; i <= 6; i++) { const a = Math.PI * (1 + i / 6); half.push([Math.cos(a), Math.sin(a)]); } for (let i = 6; i >= 0; i--) { const a = Math.PI * (1 + i / 6); half.push([Math.cos(a) * 0.82, Math.sin(a) * 0.8 + 0.02]); }
      chitin.push(sweep(run.map((p) => [p[0], p[1] + 0.055, p[2]]), (t) => 0.072 + 0.012 * t, { profile: half, nseg: far ? 2 : 7, up: [0, 1, 0], cap: true, q: 1 }));
      bone.push(longBone([s * 0.3, 0.5, SEAT[2] + 0.12], [g[0] + s * 0.05, g[1] - 0.09, g[2] + 0.14], { q: qb, r: 0.024, knobs: 1, seed: 12 + s }));
      if (!far) bone.push(sweep(steps(0, 1, 8).map((u) => { const a = Math.PI * u; return [g[0] + s * 0.012 + Math.cos(a) * 0.075, g[1] + 0.012 + Math.sin(a) * 0.062, g[2] + 0.12]; }), 0.011, { radial: 6, nseg: 10, cap: true, profile: undefined }));
    }

    // her left: the hopper, a square mouth of black plates with a rim of bone, and the pipe into the gut
    const sq = [[1, 1], [-1, 1], [-1, -1], [1, -1]], hy = HOPPER[1];
    chitin.push(sweep([[HOPPER[0], hy, HOPPER[2]], [HOPPER[0], hy + 0.15, HOPPER[2] - 0.04], [HOPPER[0], hy + 0.3, HOPPER[2] - 0.12]], (t) => 0.06 + 0.12 * t * t, { profile: sq, nseg: far ? 2 : 6, up: [0, 0, 1], roll: Math.PI / 4 * 0 }));
    chitin.push(sweep([[HOPPER[0], hy + 0.29, HOPPER[2] - 0.115], [HOPPER[0], hy + 0.1, HOPPER[2] - 0.03]], (t) => 0.172 - 0.1 * t, { profile: sq.slice().reverse(), nseg: 2, up: [0, 0, 1] }));
    { const m = [HOPPER[0], hy + 0.3, HOPPER[2] - 0.12], k = 0.176;
      for (const [a, b] of [[[-k, -k], [k, -k]], [[k, -k], [k, k]], [[k, k], [-k, k]], [[-k, k], [-k, -k]]]) bone.push(longBone([m[0] + a[0], m[1] - a[1] * 0.4, m[2] + a[1]], [m[0] + b[0], m[1] - b[1] * 0.4, m[2] + b[1]], { q: qb, r: 0.018, ends: 1.5, knobs: 1, seed: 50 + a[0] * 10 })); }
    const into = C.getPointAt(0.392), pipe = conduit([[HOPPER[0], hy + 0.02, HOPPER[2]], [HOPPER[0] - 0.03, hy - 0.16, HOPPER[2] + 0.06], [-1.25, hy - 0.2, 0.22], [into.x, into.y - 0.05, into.z - R * 0.8]], 0.062, { q: far ? 0.3 : 0.55, collarEvery: far ? 9 : 0.26, spines: 1, flare: [0.3, 1.1], seed: 9 });
    chitin.push(pipe.sheath); bone.push(pipe.collars);
    bone.push(longBone([-1.42, 0.95, 0.24], [HOPPER[0] - 0.02, hy + 0.02, HOPPER[2] + 0.05], { q: qb, r: 0.03, knobs: 1, seed: 14 }));

    // her right: the crop's collar and claws at the spine's end, the fall from the top run, the arm that carries both the
    // crop and the dish out of the floor
    const f = flask({ q: far ? 0.3 : 0.5, h: CROP_H, r: 0.15, claws: 3, tubes: 0, seed: 31 });
    f.glass.dispose(); f.fluid.dispose(); bone.push(at(f.claws, CROP)); chitin.push(at(f.cap, CROP));
    const top = [CROP[0] + f.dims.top[0], CROP[1] + f.dims.top[1], CROP[2] + f.dims.top[2]], fall = conduit([[0.98, 2.26, 0.34], [1.02, 2.3, 0.02], [top[0] + 0.01, top[1] + 0.12, top[2] + 0.02], top], 0.05, { q: far ? 0.3 : 0.55, collarEvery: far ? 9 : 0.24, spines: 1, flare: [1.2, 0.3], seed: 17 });
    chitin.push(fall.sheath); bone.push(fall.collars, boneKnot([SPINE[8][0], SPINE[8][1] - 0.02, SPINE[8][2]], 0.075, { q: qb, seed: 18, sx: 1.3 }));
    bone.push(sweep([[1.36, -0.02, 0.02], [1.3, 0.4, -0.12], [1.2, 0.72, -0.18], [1.12, 1.08, -0.14], [CROP[0] + 0.02, CROP[1] - 0.02, CROP[2]]], (t) => 0.058 - 0.02 * t, { radial: 8, segs: 9, knot: 0.34, q: far ? 0.5 : 1 }), rootFlare([1.36, 0, 0.02], [0, 1, 0], 0.055, { q: qb, seed: 21, spread: 2.2, h: 0.18, roots: far ? 0 : 4 }));
    if (!far) for (let i = 0; i < 3; i++) { const a = -0.9 + 0.62 * i, y = top[1] - 0.05; bone.push(longBone([top[0] + Math.sin(a) * 0.05, y, top[2] - Math.cos(a) * 0.05], [top[0] + Math.sin(a) * 0.13, y + 0.035 - 0.02 * i, top[2] - Math.cos(a) * 0.13], { q: 0.4, r: 0.009, ends: 2, seed: 60 + i })); }   // (the three valves)
    bone.push(boneKnot(SHOULDER, 0.05, { q: qb, seed: 22 }));
    // the dish: a shallow four-sided tray of bone on that limb
    chitin.push(at(sweep([[0, -0.012, 0], [0, 0.02, 0]], (t) => 0.17 + 0.02 * t, { profile: sq, nseg: 1, cap: true, up: [1, 0, 0] }), [DISH[0], DISH[1] - 0.03, DISH[2]]));
    for (const s of [-1, 1]) bone.push(ribBand([[DISH[0] - 0.2, DISH[1] + 0.012, DISH[2] + s * 0.19], [DISH[0], DISH[1] - 0.006, DISH[2] + s * 0.2], [DISH[0] + 0.2, DISH[1] + 0.016, DISH[2] + s * 0.19]], 0.018, { q: qb, tip: 0.7, up: [0, 1, 0], keel: 0 }));
    bone.push(longBone([1.2, 0.74, -0.18], [DISH[0] + 0.02, DISH[1] - 0.04, DISH[2] + 0.06], { q: qb, r: 0.028, knobs: 1, seed: 23 }));

    // the fold under the chute: a square shaft of plates coming down into the coil at her left (tile.g.chute)
    if ((variant || '').includes('c')) {
      const p = C.getPointAt(0.86), shaft = [[p.x - 0.1, 3.5, p.z + 0.34], [p.x - 0.06, 3.05, p.z + 0.2], [p.x, p.y + 0.1, p.z]];
      chitin.push(sweep(shaft, (t) => 0.3 - 0.08 * t, { profile: sq, nseg: far ? 2 : 7, up: [0, 0, 1] }));
      if (!far) for (const t of [0.18, 0.5, 0.8]) bone.push(ribBand([[p.x - 0.36 + 0.06 * t, 3.5 - 1.1 * t, p.z + 0.06 - 0.24 * t], [p.x - 0.06, 3.46 - 1.1 * t, p.z + 0.02 - 0.22 * t], [p.x + 0.26 - 0.06 * t, 3.5 - 1.1 * t, p.z + 0.06 - 0.24 * t]], 0.03, { q: qb, tip: 0.8, up: [0, 1, 0] }));
    }
    return { base: far ? { bone } : { bone, chitin } };
  },

  // ---- one device's own living parts
  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp), seg = segOf(dev), w = FLUIDS.slurry, LL = dev.u.uLL;
    shapes(S.g, seg);
    // the gut's wall: ringed cartilage stained by what it holds; two bulges roll along it, the slurry's own with them
    v.gut = { uLL: LL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBase: rawCol(0.37, 0.36, 0.27), uBT: 0.2, uBT2: 0.7, uBA: 0.055, uBW: 0.021 };
    D._farGeo(v, D._mesh(S.g['palateGut' + seg], S.m.mv('cart', 'PERI'), v.gut, v.grp), S.g['palateGut' + seg + 'F']);
    v.slurry = { uLL: LL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 1, uSep: 1, uFlow: 0.05, uBub: 0.6, uI: 0, uMode: 2, uSeed: dev.seed % 11, uAlpha: 0.95, uBT: 0.2, uBT2: 0.7, uBA: 0.05, uBW: 0.021 };
    D._farGeo(v, D._mesh(S.g['palateSlurry' + seg], S.m.mv('fluid', 'PERI'), v.slurry, v.grp), S.g['palateSlurry' + seg + 'F']);
    // the crop: the batch in its glass
    v.crop = { uLL: LL, uC0: rawCol(...BROWN), uC1: rawCol(...GREEN), uC2: rawCol(...w[2]), uLevel: 0.4, uSep: 0.8, uFlow: 0.12, uBub: 0.5, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.92 };
    const cm = D._mesh(S.g.palateCrop, S.m.fluid, v.crop, v.grp);
    cm.position.set(CROP[0], CROP[1], CROP[2]);
    D._farGeo(v, cm, S.g.palateCropF);
    const gl = D._mesh(S.g.palateGlass, S.m.glassF, { uLL: LL, uTint: rawCol(0.08, 0.1, 0.07), uAlpha: 0.26, uEtch: 0.5 }, near);
    gl.position.copy(cm.position); gl.renderOrder = 9;
    // the arm, the cup and the portions: one skinned draw
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.arm = { uLL: LL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: v.bones };
    D._mesh(S.g.palateArm, S.m.mv('bone', 'SKIN'), v.arm, near).frustumCulled = false;
    // the clue: one glyph on the crop's collar, steady, turned to a visitor; the toggles' own glyphs (as widgets.js)
    v.clue = { uColor: dev.u.uGlowC, uI: 0, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.clue, v.word);
    v.marks = [];
    const q = D._mesh(S.g.quad, S.m.glyph, v.clue, near);
    q.position.set(CROP[0], CROP[1] + CROP_H + 0.2, CROP[2] - 0.16); q.rotation.set(-0.1, Math.PI, 0, 'YXZ'); q.scale.setScalar(0.13);
    // places and eased values (every number born a fraction)
    v.lips = new THREE.Vector3(); v.dir = new THREE.Vector3(); v.tip = new THREE.Vector3(); v.wrist = new THREE.Vector3(); v.elbow = new THREE.Vector3();
    v.qc = new THREE.Quaternion(); v.one = new THREE.Vector3(1, 1, 1); v.pt = new THREE.Vector3(); v.sc = new THREE.Vector3();
    v.s = { run: 0.01, roll: (seg + 0.01) / 3, bt: 0.35, home: 0.01, sour: 0.01, gel: 0.01, pour: 0.01, clock: 0.01, near: 0.01, t: 99.5, stop: CUP_SHY + 0.001, gap: 9.5 };
    v.passed = 0; v.offered = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, on = st.on === undefined || st.on ? 1 : 0, sour = st.sour ? 1 : 0;
    // 1. the peristalsis: two bulges a path-half apart, one past any point every five seconds when it runs
    const ch = f.tend && f.tend.model ? f.tend.model.chore : null;
    s.pour += ((ch && ch.style === 'pour' && ch.k < 0.75 ? 1 : 0) - s.pour) * (1 - Math.exp(-dt * 3));
    s.run += (on * dev.pwK - s.run) * (1 - Math.exp(-dt * 0.9));
    s.roll += 0.1 * s.run * dt;
    if (s.roll >= 1) { s.roll -= 1; }
    const b1 = s.roll * 1.08 - 0.04, r2 = s.roll >= 0.5 ? s.roll - 0.5 : s.roll + 0.5, b2 = r2 * 1.08 - 0.04;
    v.gut.uBT = b1; v.gut.uBT2 = b2; v.slurry.uBT = b1; v.slurry.uBT2 = b2;
    const half = s.roll >= 0.25 && s.roll < 0.75 ? 1 : 0;                       // (a bulge passes over her each time this turns)
    if (half !== v.half) { v.half = half; v.passed++; }
    v.slurry.uFlow = 0.015 + 0.06 * s.run + 0.05 * s.pour; v.slurry.uBub = 0.25 + 0.5 * s.run + 0.25 * s.pour;
    pulseStep(dev, 0.2, f);
    v.slurry.uI += glowStep(dev.glowK * (0.34 + 0.4 * s.run + 0.07 * Math.sin(dev.ph)) - v.slurry.uI);
    // 2. the batch: its level, and brown to green; gold when it is hers; grey when the valves were turned
    let d = c01(st.bt) - s.bt;
    s.bt += d * (1 - Math.exp(-dt * (d < 0 ? 2.5 : 0.8)));
    s.sour += (sour - s.sour) * (1 - Math.exp(-dt * 0.7));
    s.home += ((st.home && !sour ? 1 : 0) - s.home) * (1 - Math.exp(-dt * 0.7));
    v.crop.uLevel = 0.3 + 0.6 * s.bt;
    tintTo(v.crop.uC0, s.bt, s.home, s.sour, 0.72); tintTo(v.crop.uC1, s.bt, s.home, s.sour, 1.12);
    v.crop.uFlow = 0.03 + 0.12 * s.run;
    v.crop.uI += glowStep(dev.glowK * (0.45 + 0.35 * s.run + 0.35 * s.home - 0.25 * s.sour) - v.crop.uI);
    // 3. the cup: held out while the server says so - toward her lips, stopping short; it goes after four seconds, or when
    // she turns from it, and is held out again after a rest
    s.t += dt; s.gap += dt;
    const e = f.occ[0], hold = e && e.last ? e.last.hold : null, m = hold ? hold.m : null, shy = m !== null && m !== 'resist' && m !== 'struggle' && m !== 'panic' && m !== 'terror' ? 0 : 1;
    if (st.cup && s.t > CUP_STAY + CUP_WAIT) { s.t = 0.001; v.offered++; }
    if (shy && s.t > CUP_S + 0.6 && s.t < CUP_STAY) s.t = CUP_STAY + 0.001;
    const out = st.cup && s.t < CUP_STAY ? 1 : 0;
    d = dt / CUP_S;
    s.near += out ? Math.min(d, 1 - s.near) : -Math.min(d, s.near);
    s.stop += ((shy ? CUP_SHY : CUP_AIR) - s.stop) * (1 - Math.exp(-dt * (shy ? 9 : 2)));
    if (!f.full) return;
    const M = D._model(e), L = v.lips, A = v.dir;
    if (M) {
      M.j.head.localToWorld(D._v[0].copy(LIPS)); M.j.head.localToWorld(D._v[1].copy(NOSE));
      D._toLocal(dev, D._v[0], L); D._toLocal(dev, D._v[1], A); A.sub(L).normalize();
    } else { L.copy(LIPS0); A.copy(AHEAD0); }
    // (from the front and her right, a little below: the arm never crosses her face)
    A.x += 0.45; A.y -= 0.25; A.normalize();
    const k = smooth(s.near), T = v.tip, reach = s.stop + 0.044;                 // (0.044: the cup's farthest point from its middle)
    T.copy(A).multiplyScalar(reach).add(L).lerp(REST_V, 1 - k);
    T.y += 0.05 * Math.sin(Math.PI * k);
    // (whatever her head does meanwhile, the cup keeps its distance)
    const px = T.x - L.x, py = T.y - L.y, pz = T.z - L.z, pd = Math.sqrt(px * px + py * py + pz * pz);
    if (pd < CUP_AIR + 0.044) { T.copy(A).multiplyScalar(CUP_AIR + 0.044).add(L); }
    const W = v.wrist, B = v.bones;
    W.x = T.x + 0.1; W.y = T.y - 0.07; W.z = T.z;
    D._ik(SHOULDER_V, W, L1, L2, POLE, v.elbow);
    D._spanK(B[0], SHOULDER_V, v.elbow, ARM0); D._spanK(B[1], v.elbow, W, ARM1);
    v.qc.identity(); B[2].compose(T, v.qc, v.one);
    // 4. the portions in the dish, laid down one after another
    s.gel += (c01(st.gel) - s.gel) * (1 - Math.exp(-dt * 1.5));
    for (let i = 0; i < 4; i++) {
      const g = smooth(s.gel * 4 - i + 0.02), p = v.pt, sc = v.sc;
      p.x = DISH[0] - 0.078 + 0.155 * (i & 1); p.y = DISH[1] + 0.012; p.z = DISH[2] - 0.075 + 0.15 * (i >> 1);
      sc.x = sc.y = sc.z = g < 0.001 ? 0.001 : g;
      B[3 + i].compose(p, v.qc, sc);
    }
    // 5. the valves' clue: the toggles' glyphs in the order to press, 0.8 s each, then dark (it changes only in the dark)
    const clue = st.clue ? st.clue[LOCK] : null, n = Array.isArray(clue) ? Math.min(8, clue.length) : 0;
    if (v.marks.length !== n) marksFor(v, n);
    s.clock = n ? (s.clock + dt) % (n * 0.8 + 1.6) : 0.01;
    const i = Math.floor(s.clock / 0.8), lit = i < n && s.clock - i * 0.8 > 0.08 && s.clock - i * 0.8 < 0.68;
    if (i < n && v.clue.uI < 0.02) { const mark = v.marks[clue[i]] | 0; if (v.word[0] !== mark) { v.word[0] = mark; setWord(v.clue, v.word); } }
    v.clue.uI += glowStep((lit && v.word[0] === v.marks[clue[i]] ? 1.4 * dev.glowK : 0) - v.clue.uI);
  },

  // what her pose reads: how near the cup has come, and whether it tastes of home
  hx(D, dev, v, slot, out) { out.cup = v.s.near; out.u = v.s.home; },
};
const ARM0 = { r: 0.026 }, ARM1 = { r: 0.02 };
// the toggles' glyphs of this lock, as the panel draws them (made once a lock, when its length is known)
function marksFor(v, n) {
  const a = [];
  for (let i = 0; i < n; i++) a.push(glyphWord('order:' + LOCK + ':' + i)[0]);
  v.marks = new Set(a).size === n ? a : a.map((x, i) => GLYPH_NUM0 + (i + 1) % 6);
}
export default KIND;

// ---- its voice: a low slow gurgle that swells as a bulge comes by, a swallow when one passes over her, the arm's dry click
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 31 + dev.seed % 4; o2.type = 'triangle'; o2.frequency.value = 47.3 + dev.seed % 3;
    lp.type = 'lowpass'; lp.frequency.value = 130; lp.Q.value = 4;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, lp, nodes: [o, o2, lp, gain], passed: v ? v.passed : 0, offered: v ? v.offered : 0 };
  }
  const run = v && v.s ? v.s.run : 0, sw = 0.5 + 0.5 * Math.sin(dev.ph || 0);
  dev.snd.gain.gain.setTargetAtTime(0.05 * k * run * (0.35 + 0.65 * sw), c.currentTime, 0.3);
  dev.snd.lp.frequency.setTargetAtTime(95 + 130 * sw, c.currentTime, 0.3);
  if (!v || !v.s) return;
  const e = au.vol.effects;
  if (v.passed !== dev.snd.passed) { dev.snd.passed = v.passed; if (e > 0.01 && run > 0.2) au._burst(170, 0.35, 0.07 * k / e, 3); }
  if (v.offered !== dev.snd.offered) { dev.snd.offered = v.offered; if (e > 0.01) au._burst(1500, 0.04, 0.05 * k / e, 8); }
}

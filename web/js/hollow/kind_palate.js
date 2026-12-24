// kind_palate.js - the Palate: a fold of the hive's gut (CLIENT 6.27). One long coil of ringed gut comes up out of the floor,
// stacks itself in three runs behind and over a couch and goes down into the floor again, gripped by five unequal ribs and by
// a spine that rises behind her back, arches over the coils and lets the glass crop down at her right. What goes in on her
// left (the hopper) comes round her as slurry and is offered to her on her right.
//
// WHAT EACH PART SHOWS: the bulges rolling through the gut - it is on and has power; the crop's level and colour - st.bt, the
// batch, from brown to green; gold - st.home; grey, and never gold - st.sour; the bone cup on its arm - st.cup, and how she
// answers it; the grey salt cakes in the dish, one for one - st.salt, and the crust of it on the ribs; the pressed portions on
// the small shelf - st.gel, how full the vaults are; one small light that goes from valve to valve on the crop's collar -
// st.clue, the order to turn them in, told by PLACE alone (left to right as a visitor faces it: no sign is drawn).
//
// THE CUP'S RULE (audit; CLIENT 11.1 #3): nothing of it comes nearer to her lips than CUP_AIR (0.05 m; the law is 0.04). When
// she refuses it stops 0.25 m away and goes. It goes by itself after four seconds. She takes it, or not.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, rootFlare, boneKnot, tendonWrap, ribBand, conduit, seatGeo, withAttr, webbing } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { TROUGH, STEP } from './pose_palate.js';

// ---- the plan of the body: metres, x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
const SEAT = [0, 0.55, -0.08];                        // the couch (poses.SEATS.couch's height), as the server's body_at has it: before the block's own back
// the crop: a stomach of glass, from its outlet (over the cup) up to the collar it hangs from
const CROP = [[0.86, 1.41, -0.24], [0.92, 1.47, -0.235], [1.0, 1.62, -0.225], [1.03, 1.82, -0.21], [0.98, 2.0, -0.2], [0.96, 2.08, -0.2]];
const cropR = (t) => (0.038 + 0.142 * Math.exp(-(((t - 0.36) / (t < 0.36 ? 0.2 : 0.27)) ** 2))) * (1 + 0.035 * Math.sin(t * 26));
const COLLAR = [0.96, 2.12, -0.2];
const HOPPER = [-1.02, 1.1, -0.1];                   // the hopper's throat; its mouth is 0.3 over it
const DISH = [1.2, 0.8, -0.52];                      // where the salt is laid, cake by cake
const SHELF = [1.46, 1.06, -0.3];                    // the four portions that tell how full the vaults are
const CAKES = 10;                                    // (a full tray: the row's tray.salt)
const CRUST = [[1.36, 0.42, 0.03], [1.66, 1.12, 0.08], [1.62, 1.88, 0.02], [-1.38, 0.46, 0.03], [-1.67, 1.2, 0.08], [2.5, 1.2, 0.09]];     // (on the ribs' front edges)
const SHOULDER = [0.98, 1.3, -0.24], REST = [0.8, 1.3, -0.3];     // the cup arm's root; the cup folded under the tap
const L1 = 0.42, L2 = 0.4, CUP_R = 0.032;
const CUP_AIR = 0.05, CUP_SHY = 0.25, CUP_S = 1.5, CUP_STAY = 4, CUP_WAIT = 9;
const CUP_OUT = 0.044, CUP_MIN = CUP_AIR + CUP_OUT;   // (the cup's farthest point from its own middle)
const LOCK = 'sour', GUT_GLOW = '#a8e070';             // (the look's own default)
const R = 0.335;                                     // the gut's radius

// the gut: right foot, a run behind the couch, the turn at her left, a run back, the turn at her right, over her, down
const GUT = [[2.6, -0.2, 0.98], [2.46, 0.4, 0.74], [1.5, 0.42, 0.62], [0.66, 0.45, 1.16], [-0.66, 0.45, 1.16], [-1.5, 0.42, 0.64], [-2.32, 0.46, 0.6],
  [-2.62, 0.84, 0.6], [-2.3, 1.2, 0.6], [-1.55, 1.2, 0.66], [-0.7, 1.22, 1.42], [0.7, 1.22, 1.42], [1.6, 1.22, 0.68], [2.34, 1.28, 0.6], [2.68, 1.68, 0.58],
  [2.3, 2.08, 0.58], [1.5, 2.2, 0.56], [0.6, 2.44, 0.55], [-0.6, 2.5, 0.55], [-1.6, 2.34, 0.6], [-2.5, 2.16, 0.74], [-3.08, 1.6, 0.94], [-3.14, 0.7, 1.02], [-3.04, -0.2, 1.04]];
// the three shapes of a fold (tile.g.seg): 0 stands higher at her right, 2 higher at her left, 1 level
const lift = (seg) => (seg === 0 ? 0.045 : seg === 2 ? -0.045 : 0);
const gutPath = (seg) => GUT.map(([x, y, z]) => [x, y < 0 ? y : y * (1 + lift(seg) * x), z]);
// the windows, where the wall is thin and the slurry shows: [from, to] along the gut (0..1)
const LOBE = 26;                                     // the pinches along it: 0.8 m from one to the next
const WINDOWS = [[2, 3], [9, 10], [14, 15], [18, 19], [20, 21]].map((w) => [w[0] / LOBE, w[1] / LOBE]);     // (one lobe each)

const gutR = (t) => { const c = Math.cos(Math.PI * LOBE * t), n = 1 + 0.06 * Math.sin(t * 57) + 0.04 * Math.sin(t * 131 + 1); return R * n * (0.84 + 0.2 * (1 - Math.pow(c * c, 2.5))); };
// its section: two long bands of muscle stand out along it, and between them it falls into shallow folds
const SECTION = (a) => { const k = 1 + 0.035 * Math.cos(6 * a) + 0.075 * Math.pow(Math.max(0, Math.cos(a - 0.9)), 14) + 0.075 * Math.pow(Math.max(0, Math.cos(a - 3.9)), 14); return [Math.cos(a) * k, Math.sin(a) * k]; };
const inWindow = (t) => { for (const w of WINDOWS) if (t > w[0] - 1e-6 && t < w[1] + 1e-6) return true; return false; };
const steps = (a, b, n) => { const o = []; for (let i = 0; i <= n; i++) o.push(a + (b - a) * i / n); return o; };
const curveOf = (path) => new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');

// the spine: from the floor behind the couch, up between the runs, over the topmost and down to the crop's collar
const SPINE = [[0, -0.03, 0.66], [0.02, 0.5, 0.74], [0, 1.1, 0.96], [-0.02, 1.75, 1.0], [0, 2.45, 1.06], [0.1, 2.96, 0.76], [0.36, 3.02, 0.2], [0.72, 2.72, -0.16], [0.95, 2.36, -0.2]];
// the four ribs that grip the coils, spread like a cage broken open in front, their tips sunk into the topmost run; her left outer one is
// short: it cracked once and is bound with tendon
const RIB_IN = [[1.0, -0.02, 0.0], [1.4, 0.5, 0.12], [1.68, 1.25, 0.17], [1.6, 2.0, 0.08], [1.36, 2.66, 0.24], [1.12, 2.5, 0.6]];
const RIB_OUT = [[1.72, -0.02, 0.04], [2.24, 0.5, 0.13], [2.52, 1.25, 0.17], [2.36, 2.0, 0.1], [2.0, 2.52, 0.24], [1.74, 2.34, 0.6]];
const side = (p, s, k = 1) => p.map((q) => [q[0] * s, q[1] * k, q[2]]);
const RIBS = [[side(RIB_IN, 1), 0.085], [side(RIB_IN, -1, 0.99), 0.09], [side(RIB_OUT, 1), 0.075], [side(RIB_OUT, -1).slice(0, 3).concat([[-2.5, 1.72, 0.12]]), 0.07]];

// the vertebrae: a waisted ring, a spinous blade raking up the back, two short transverse knobs; each its own size
function vertebrae(bone) {
  const C = curveOf(SPINE), L = C.getLength(), M = new THREE.Matrix4(), X = new THREE.Vector3(), Z = new THREE.Vector3();
  for (let s = 0.12, i = 0; s < L - 0.06; i++) {
    const t = s / L, k = (1.12 - 0.6 * t) * (1 + 0.07 * Math.sin(i * 2.7)), p = C.getPointAt(t), y = C.getTangentAt(t);
    X.set(1, 0, 0).addScaledVector(y, -y.x).normalize(); Z.crossVectors(X, y);
    M.makeBasis(X, y, Z).setPosition(p);
    const g = [latheX([[0.075 * k, -0.095 * k], [0.12 * k, -0.06 * k], [0.12 * k, 0.05 * k], [0.075 * k, 0.09 * k]], { seg: 7, q: 1 }),
      sweep([[0, 0, 0.08 * k], [0, -0.03 * k, 0.2 * k], [0, -0.15 * k, 0.3 * k]], (u) => (0.042 - 0.026 * u) * k, { radial: 5, nseg: 2, cap: true })];
    for (const e of [-1, 1]) g.push(sweep([[e * 0.07 * k, 0, 0.03 * k], [e * 0.21 * k, -0.05 * k, 0.09 * k]], (u) => (0.052 - 0.034 * u) * k, { radial: 3, nseg: 1, cap: true }));
    for (const x of g) bone.push(x.applyMatrix4(M));
    s += 0.345 * k;
  }
}

// a strut: a short bone, bowed a little, its two ends swollen into the joints they meet
const rod = (a, b, r) => sweep([a, [(a[0] + b[0]) / 2 + r * 0.5, (a[1] + b[1]) / 2 - r * 0.7, (a[2] + b[2]) / 2], b], (t) => r * (0.8 + 0.9 * (2 * t - 1) ** 4), { radial: 6, nseg: 6, cap: true });
const at = (g, p) => g.translate(p[0], p[1], p[2]);
const segOf = (dev) => { const s = dev && dev.g ? dev.g.seg : 1; return s === 0 || s === 2 ? s : 1; };
// the three valves of the crop, root and tip; the first is the one at a visitor's left (her right, +x)
const VALVES = [0, 1, 2].map((i) => { const a = 0.95 - 0.95 * i, y = COLLAR[1] - 0.045; return [[COLLAR[0] + Math.sin(a) * 0.06, y, COLLAR[2] - Math.cos(a) * 0.06], [COLLAR[0] + Math.sin(a) * 0.2, y + 0.045, COLLAR[2] - Math.cos(a) * 0.2]]; });

// the panes are not quite opaque and write no depth: their far walls come first in the draw, the ones toward a visitor last
function farFirst(g, sorted) {
  if (!sorted || !g.index) return g;
  const ix = g.index, z = g.attributes.position, t = [];
  for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i), b = ix.getX(i + 1), c = ix.getX(i + 2); t.push([a, b, c, z.getZ(a) + z.getZ(b) + z.getZ(c)]); }
  t.sort((a, b) => b[3] - a[3]);
  t.forEach((q, i) => { for (let j = 0; j < 3; j++) ix.setX(i * 3 + j, q[j]); });
  return g;
}

// ---- shapes whose channels a shader reads (aT, aW, aR, aK): merge() in the manager drops those, so they are made once here
// for all devices of the kind, in D.S.g under this kind's own names (the manager disposes them)
function shapes(g, seg) {
  const key = 'palateGut' + seg;
  if (!g[key]) {
    const path = gutPath(seg), wall = (n, radial) => {
      const out = [];
      let a = 0;
      for (const w of [...WINDOWS, [1, 1]]) { out.push(sweep(path, gutR, { ts: steps(a, w[0], Math.max(2, Math.round((w[0] - a) * LOBE * n))), radial, profile: radial > 8 ? SECTION : undefined, aR: true })); a = w[1]; }
      return mergeX([...out, ...couchWall(radial < 9)]);
    };
    const pane = (k, n, radial, some = WINDOWS) => farFirst(mergeX(some.map((w) => sweep(path, (t) => gutR(t) * k * (t < w[0] || t > w[1] ? 0.88 : 1), { ts: steps(w[0] - 0.004, w[1] + 0.004, n), radial, aR: true }))), n > 3);
    g[key] = wall(3, 12); g[key + 'F'] = wall(2, 6);
    // near, the windows before and at the hopper hold it raw, the later ones digested: two draws
    g['palateSlurry' + seg] = pane(0.95, 4, 9, WINDOWS.slice(2));
    g['palateRaw' + seg] = pane(0.95, 4, 9, WINDOWS.slice(0, 2));
    g['palateWeb' + seg] = webs(path);
    // (far off, the crop's light is part of the slurry's draw)
    const cf = sweep(CROP, cropR, { radial: 6, nseg: 5, aR: true });
    cf.attributes.aT.array.fill(0.99); cf.attributes.aW.array.fill(0);
    g['palateSlurry' + seg + 'F'] = mergeX([pane(1.0, 3, 6), cf]);
  }
  if (g.palateCrop) return;
  g.palateCrop = sweep(CROP, (t) => cropR(t) * 0.92, { radial: 10, nseg: 12, aR: true, cap: true });
  g.palateGlass = sweep(CROP, cropR, { radial: 10, nseg: 11 });
  // the skinned pieces: 0, 1 the arm's bones (1 long along y, about their middles, radius 1); 2 the cup, its mouth +y, its
  // stem to the wrist; 3..6 the portions, each a pressed ridged block of its own proportions
  const pc = [], key2 = (geo, k) => { const n = geo.attributes.position.count, a = new Float32Array(n).fill(k); geo.setAttribute('aK', new THREE.Float32BufferAttribute(a, 1)); pc.push(geo); };
  for (let k = 0; k < 2; k++) key2(latheX([[0, -0.53], [0.9, -0.5], [1.25, -0.46], [0.8, -0.4], [0.6, -0.15], [0.62, 0.2], [0.85, 0.42], [1.15, 0.47], [0.8, 0.51], [0, 0.53]], { seg: 8 }), k);
  const bowl = latheX([[0, -0.026], [0.014, -0.024], [0.027, -0.01], [CUP_R, 0.012], [CUP_R - 0.004, 0.013], [0.024, -0.004], [0.012, -0.015], [0, -0.017]], { seg: 9 });
  key2(mergeX([bowl, sweep([[0, -0.024, 0], [0.012, -0.05, 0], [0.05, -0.075, 0], [0.1, -0.07, 0]], (t) => 0.0065 + 0.007 * t, { radial: 6, nseg: 8, cap: true })]), 2);
  for (let i = 0; i < 4; i++) {
    const w = 0.052 + 0.008 * (i % 2), h = 0.036 + 0.006 * (i % 3);
    key2(sweep([[0, 0, -0.062], [0, 0, 0.062]], (t) => 1 - 0.12 * Math.abs(Math.cos(t * TAU * 2)), { profile: [[w, h * 0.7], [w * 0.8, h], [-w * 0.8, h], [-w, h * 0.7], [-w, -h * 0.4], [w, -h * 0.4]].map((p) => [p[1], p[0]]), nseg: 8, cap: true }), 3 + i);
  }
  // 7..16 the salt cakes: short crooked prisms, no two turned alike; 17..22 the crust on the ribs, a burr of them
  const salt = (k, x, z, w, h, a) => sweep([[x, 0, z], [x + 0.2 * w, h, z + 0.15 * w]], (t) => w * (1 - 0.3 * t), { profile: steps(0, 4, 4).slice(1).map((j) => [Math.cos(a + j * 1.257), Math.sin(a + j * 1.257)]), nseg: 1, cap: true });
  for (let i = 0; i < CAKES; i++) key2(salt(0, 0, 0, 0.026 + 0.004 * (i % 3), 0.034 + 0.006 * (i % 2), i * 1.7), 7 + i);
  for (let i = 0; i < CRUST.length; i++) key2(mergeX([salt(0, 0, 0, 0.055, 0.07, i), salt(0, 0.05, 0.02, 0.036, 0.05, i + 2), salt(0, -0.045, 0.025, 0.032, 0.045, i + 4)]), 17 + i);
  for (const x of pc) for (const n of ['aT', 'aW']) withAttr(x, n, 0);
  g.palateArm = mergeX(pc);
}

// the couch: a fold of the gut itself, drawn with its wall (aW 0: no bulge rolls through it). A stalk of five twisted cords
// of muscle comes up out of the floor and draws in under the cushion (a long skirt hangs down past it on every side); her
// back is a tongue of the same muscle, grown forward out of the lowest run and up behind her
function couchWall(far) {
  const o = { cap: true, aR: true, aW: () => 0 };
  const cords = (a) => { const k = 1 + 0.17 * Math.cos(5 * a) + 0.05 * Math.cos(2 * a + 1); return [Math.cos(a) * k, Math.sin(a) * k]; };
  const tongue = [[0.5, -0.05], [0.53, 0.0], [0.44, 0.075], [0.22, 0.1], [0, 0.065], [-0.22, 0.1], [-0.44, 0.075], [-0.53, 0.0], [-0.5, -0.05], [-0.22, -0.09], [0, -0.05], [0.22, -0.09]];
  return [sweep([[0.03, -0.03, -0.17], [0, 0.505, -0.186]], (t) => 0.2 + 0.25 * (1 - t) ** 4 + 0.02 * t ** 6, { ...o, up: [0, 0, 1], radial: far ? 5 : 15, profile: far ? undefined : cords, twist: 1.5, nseg: far ? 2 : 6 }),
    sweep([[0, 0.4, 1.0], [0, 0.26, 0.74], [0, 0.36, 0.5], [0, 0.66, 0.41], [0, 0.97, 0.43]], (t) => (0.72 + 0.28 * Math.sin(Math.min(1, t * 1.25) * Math.PI * 0.5)) * (t > 0.85 ? 1 - 3.2 * (t - 0.85) ** 1.5 : 1),
      { ...o, up: [1, 0, 0], profile: far ? tongue.filter((_, k) => k % 3 === 0) : tongue, nseg: far ? 3 : 6 })];
}
// the mesentery: thin sheets hung from run to run, gathered at their ties. (Each sheet twice, once a side: one draw)
function webs(path) {
  const C = curveOf(path), P = new THREE.Vector3(), out = [];
  const edge = (a, b, dy, dz, n = 4) => steps(a, b, n).map((l) => { C.getPointAt(l / LOBE, P); const k = gutR(l / LOBE) * 0.9; return [P.x, P.y + dy * k, P.z + dz * k]; });
  // from the top run down to the one behind her: a sheet at each side, open behind her head; and lower, run to run
  for (const [a, b, up, dn] of WEBS) for (const flip of [false, true]) out.push(webbing(edge(a[0], a[1], -up[0], up[1]), edge(b[0], b[1], dn[0], dn[1]), { nu: 9, nv: 3, ties: 3, sag: 0.09, sagDir: [0, 0, 1], flip }));
  return mergeX(out);
}
const WEBS = [[[15.2, 17.2], [12.6, 10.8], [0.95, 0.3], [0.95, 0.3]], [[21.6, 19.4], [7.3, 9.2], [0.95, 0.3], [0.95, 0.3]], [[13.3, 11.6], [1.0, 2.9], [0.95, 0.3], [0.95, 0.3]], [[7.6, 9.6], [6.4, 4.6], [0.95, 0.3], [0.95, 0.3]]];

// numbers and places the frame reads (never made there)
const LIPS = new THREE.Vector3(0, 1, -5.6), NOSE = new THREE.Vector3(0, 1, -9.6);         // her head's joint frame, skin pixels
const LIPS0 = new THREE.Vector3(0.005, SEAT[1] + 0.9, SEAT[2] + 0.02), AHEAD0 = new THREE.Vector3(0, 0.3, -0.95).normalize();
const SHOULDER_V = new THREE.Vector3(...SHOULDER), REST_V = new THREE.Vector3(...REST), POLE = new THREE.Vector3(0.45, 0.2, -1), UPV = new THREE.Vector3(0, 1, 0);
const BROWN = [0.3, 0.2, 0.1], GREEN = [0.3, 0.6, 0.24], GOLD = [0.94, 0.75, 0.31], GREY = [0.34, 0.35, 0.34];
// a fluid's colour from the eased state (numbers stay in fields: one handed to a helper would be boxed every frame)
const DARK = { k: 0.72 }, PALE = { k: 1.12 };
function tintTo(c, s, tone) {
  let r = BROWN[0] + (GREEN[0] - BROWN[0]) * s.bt, g = BROWN[1] + (GREEN[1] - BROWN[1]) * s.bt, b = BROWN[2] + (GREEN[2] - BROWN[2]) * s.bt;
  r += (GOLD[0] - r) * s.home; g += (GOLD[1] - g) * s.home; b += (GOLD[2] - b) * s.home;
  c.r = (r + (GREY[0] - r) * s.sour) * tone.k; c.g = (g + (GREY[1] - g) * s.sour) * tone.k; c.b = (b + (GREY[2] - b) * s.sour) * tone.k;
}

const KIND = {
  tier: 'standard', at: [0, 1.4, 0.3], far: true, batch: true,
  variant: (dev) => String(segOf(dev)) + (dev && dev.g && dev.g.chute ? 'c' : ''),
  seats: [seat(SEAT[0], SEAT[1], SEAT[2])], pose: 'palate',
  standin: { on: 'endure', off: 'doze', mix: [['resist', 0.15], ['watch', 0.15]] },
  demo: { st: { bt: 0.35, home: 0, cup: 0, gel: 0.4, sour: 0, salt: 3, clue: { sour: [1, 0, 2] } }, st2: { bt: 0.9, home: 1, cup: 1, gel: 1, sour: 0, salt: 10, clue: { sour: [1, 0, 2] } }, occ: 1 },
  reads: ['bt', 'home', 'cup', 'gel', 'sour', 'salt', 'clue'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.35, 5.4, 0.1, 0.4, 2.5], detail: [0.55, 1.4, -0.2, 1.9, 0.5, 0.08], cam: [5.4, 1.8, -0.1],
  beacons: [[0, 2.45, 0.3, 1.8, 'slurry'], [1.06, 1.74, -0.2, 0.5, '#a8e070', (d) => (0.25 + 0.5 * c01(d.st.bt)) * d.glowK]],
  pick: [[-2.9, 0, 0.1, 2.9, 2.85, 1.3], [-1.25, 0, -0.75, 1.25, 1.95, 0.1]],
  // where a loading arm sets food down and lifts the salt off (both free from above, neither past her)
  in: [HOPPER[0], HOPPER[1] + 0.3, HOPPER[2] - 0.12], out: [DISH[0], DISH[1] + 0.03, DISH[2]],
  // where a chore's hands go: into the hopper's mouth, onto the crop's collar, over the dish. Each > 0.6 m from her
  service: { carry: ['pour', [HOPPER[0], 1.44, -0.26], 'crate'], collect: ['lift', [DISH[0], DISH[1] + 0.06, DISH[2]]], service: ['tap', [1.0, 1.96, -0.36]], _: ['tend', [1.14, 1.66, -0.38]] },
  sound: { r: 18, fn: 'palate' },

  // ---- the still parts: called twice a variant (q 1 near, 0.45 far)
  parts(q, variant) {
    const far = q < 0.7, qb = far ? 0.35 : 0.5, bone = [], chitin = far ? bone : [];
    const seg = +(variant || '1')[0] || 0, path = gutPath(seg), C = curveOf(path);
    // the spine, rooted behind the couch, thinning to the crop's collar
    if (far) bone.push(sweep(SPINE, (t) => 0.115 - 0.06 * t, { radial: 5, segs: 6, knot: 0.42, q: 1 }));
    else { chitin.push(sweep(SPINE, (t) => 0.088 - 0.048 * t, { radial: 6, segs: 5 })); vertebrae(bone); }
    bone.push(rootFlare([0, 0, 0.66], [0, 1, 0], 0.1, { q: qb, seed: 5, spread: 2.2, h: 0.26, roots: 4 }));
    // the ribs that hold the coils, each grown out of the floor; the broken one bound with tendon to its neighbour's side
    RIBS.forEach(([p, w], i) => {
      bone.push(ribBand(p, w, { q: far ? 0.4 : 0.85, segs: 5, maxSegs: 11, radial: 6, tip: 0.35, keelSide: -1, keel: 0.4, up: [0, 0, 1], twist: 0.2, aK: i }), rootFlare([p[0][0], -0.02, p[0][2]], [p[1][0] - p[0][0], (p[1][1] - p[0][1]) * 1.25, p[1][2] - p[0][2]], w * 0.62, { q: qb, seed: 30 + i, spread: 2.1, h: 0.2, roots: far ? 0 : 3 }));
      if (!far && i === 3) chitin.push(tendonWrap(p, 0.62, 0.95, w * 0.8, { q: 0.4, turns: 3.4 }));
    });
    // the gut's own rings of cartilage-bone: a hoop at every few pinches, tilted and uneven; three to a window
    const hoop = (t, k, w) => {
      const p = C.getPointAt(t), d = C.getTangentAt(t), g = latheX([[k, -w], [k + 0.032, 0], [k, w]], { seg: far ? 7 : 10, q: 1 });
      return g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UPV, d)).translate(p.x, p.y, p.z);
    };
    // a window's lip: a thick round roll of cartilage, drawn in where the stitches hold it to the wall
    const turn = (g, t) => { const p = C.getPointAt(t), d = C.getTangentAt(t); return g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UPV, d)).translate(p.x, p.y, p.z); };
    const lip = (t) => {
      const k = gutR(t); if (far) return hoop(t, k * 0.985, 0.055);
      const out = WINDOWS.some((w) => Math.abs(w[0] - t) < 1e-6) ? -1 : 1, g = [latheX([[k * 0.93, -0.065], [k + 0.045, -0.045], [k + 0.075, 0], [k + 0.045, 0.045], [k * 0.93, 0.065]], { seg: 8, q: 1 })];
      for (let j = 0; j < 5; j++) { const a = j * 1.257 + t * 9, c = Math.cos(a), d = Math.sin(a), e = 0.05 * (j % 2 ? 1 : -1); g.push(sweep([[c * (k + 0.06), -out * 0.03, d * (k + 0.06)], [c * (k + 0.075) - d * e, out * 0.07, d * (k + 0.075) + c * e], [c * k * 1.0 - d * e * 2, out * 0.17, d * k * 1.0 + c * e * 2]], 0.013, { radial: 3, nseg: 2 })); }
      return turn(mergeX(g), t);
    };
    for (let i = 1; i < LOBE; i += far ? 3 : 1) { const t = i / LOBE, open = inWindow(t); if (open) bone.push(lip(t)); else if (i % 2 && i !== 11) bone.push(hoop(t, gutR(t) * 0.97, 0.026 + 0.01 * ((i * 7) % 3))); }
    if (!far) for (const w of WINDOWS) for (const u of [0.5]) { const t = w[0] + (w[1] - w[0]) * u; bone.push(hoop(t, gutR(t) * 0.97, 0.013)); }
    // the black saddles on its back: plates riding from pinch to pinch over the runs that bear the weight
    const arc = []; for (let i = 0; i <= 5; i++) { const a = -1.25 + 0.5 * i; arc.push([Math.cos(a) * 1.1, Math.sin(a) * 1.1]); } for (let i = 5; i >= 0; i--) { const a = -1.25 + 0.5 * i; arc.push([Math.cos(a) * 0.97, Math.sin(a) * 0.97]); }
    for (const i of [1, 6, 15, 17, 19, 21, 23]) chitin.push(sweep(path, (t) => gutR(t) * (1 + 0.05 * Math.sin((t * LOBE - i) * Math.PI)), { ts: steps((i + 0.06) / LOBE, (i + 1.06) / LOBE, far ? 1 : 3), profile: far ? arc.filter((_, k) => k !== 1 && k !== 4 && k !== 7 && k !== 10) : arc, cap: true, up: i === 15 ? [1, 0, 0] : i === 23 ? [-1, 0.4, 0] : i < 7 ? [0, 0.6, -0.8] : [0, 0.8, -0.6] }));
    for (const e of [0.016, 0.984]) { const p = C.getPointAt(e); chitin.push(rootFlare([p.x, 0, p.z], [0, 1, 0], R * 0.96, { q: qb, seed: 40 + (e > 0.5 ? 1 : 0), spread: 1.35, h: 0.3, roots: far ? 0 : 4 })); }

    // the couch, grown from the spine: the library's seat, its back let down to her lean, a ribbed step under her soles
    // (the block's own seat and back are swallowed by a fold of the gut's own wall: couchWall, drawn with the gut)
    const sq = [[1, 1], [-1, 1], [-1, -1], [1, -1]], oct = [[1, 0.6], [0.6, 1], [-0.6, 1], [-1, 0.6], [-1, -0.6], [-0.6, -1], [0.6, -1], [1, -0.6]];
    const c = far ? null : seatGeo('couch', { q: 0.42, arm: null }), H = c ? c.hinge : [0, 0, 0], lean = new THREE.Matrix4().makeRotationX(0.4).setPosition(H[0], H[1] + 0.06, H[2] + SEAT[2] + 0.045).scale(new THREE.Vector3(1, 0.54, 1));
    // (its legs and tray would stand unseen inside the root; its back ends under her nape, where her head needs the room)
    if (c) { c.frame.dispose(); bone.push(c.back.applyMatrix4(lean)); chitin.push(at(c.pad.scale(1, 1, 0.62), [0, 0, SEAT[2] - 0.1]), c.backPad.applyMatrix4(lean)); }
    // a yoke of bone behind her head, on the spine; two haunches of bone from the tongue's flanks down to the floor
    bone.push(ribBand([[-0.4, 1.2, 0.48], [-0.24, 1.15, 0.64], [0, 1.13, 0.68], [0.24, 1.15, 0.64], [0.4, 1.2, 0.48]], 0.045, { q: qb, segs: 9, radial: 5, tip: 0.5, keel: 0, up: [0, 1, 0] }));
    if (!far) bone.push(rod([0, 1.13, 0.69], [0, 1.18, 0.9], 0.035));
    for (const s of [-1, 1]) bone.push(ribBand([[s * 0.5, 0.6, 0.47], [s * 0.53, 0.36, 0.36], [s * 0.46, 0.16, 0.1], [s * 0.36, 0.0, -0.32]], 0.05, { q: far ? 0.3 : 0.6, segs: 8, radial: 5, tip: 0.2, keel: 0.3, up: [0, 1, 0] }));
    // what her soles rest on: a shallow hollow of ribs that rises toward her toes, short legs and long ones alike
    const treads = far ? [[0.44, -0.6]] : [[0.451, -0.512], [0.4185, -0.588], [0.4185, -0.68], [0.45, -0.76], [0.52, -0.83]];
    for (const [y, z] of treads) bone.push(sweep([[-0.28, y - 0.005, z], [0, y - 0.005, z], [0.28, y - 0.005, z]], 0.021, { radial: 5, nseg: 2, cap: true }));
    chitin.push(sweep([[0, 0.14, -0.26], [0, 0.24, -0.5], [0, 0.31, -0.72], [0, 0.42, -0.86]], (t) => 0.29 - 0.05 * t, { profile: oct.map((p) => [p[0] * 0.14, p[1]]), nseg: far ? 1 : 5, cap: true, up: [0, 1, 0] }));
    // the troughs under her forearms, on struts out of the couch's flanks, a loose cuff over each wrist
    for (const s of [-1, 1]) {
      // (her forearm comes down to it at a slant: the board faces up along the arm; the cuff is a wide hook laid over it from outside)
      const g = [s * TROUGH.x, SEAT[1] + TROUGH.y, SEAT[2] + TROUGH.z], pr = [[0.04, 0.054], [0.045, 0.042], [0, 0.028], [0, -0.028], [0.045, -0.042], [0.04, -0.054], [-0.018, -0.04], [-0.018, 0.04]];
      const bx = g[0] + s * 0.064;     // (a little out from under her hand: a wide skirt hangs between)
      bone.push(sweep([[bx, g[1] - 0.153, g[2] + 0.13], [bx, g[1] - 0.133, g[2]], [bx, g[1] - 0.048, g[2] - 0.13]], (t) => 0.85 + 0.12 * Math.sin(t * Math.PI), { profile: pr, nseg: far ? 1 : 5, up: [0, 1, 0], cap: true }));
      bone.push(rod([s * 0.52, 0.5, 0.47], [bx + s * 0.012, g[1] - 0.145, g[2] + 0.06], 0.03));     // (out past the widest skirt)
      if (!far) chitin.push(sweep(steps(0, 1, 9).map((u) => { const a = -1.4 + 3.35 * u, k = Math.sin(a) * 0.195; return [g[0] + s * (0.045 + Math.cos(a) * 0.195), g[1] + 0.045 + k * 0.72, g[2] + 0.055 - k * 0.69]; }), 0.024, { profile: [[0.35, 1], [-0.35, 1], [-0.35, -1], [0.35, -1]], nseg: 8, cap: true, up: [0, 0.7, 0.7] }));
    }

    // her left: the hopper, a square mouth of black plates with a rim of bone, and the pipe into the gut
    const hy = HOPPER[1];
    chitin.push(sweep([[HOPPER[0], hy, HOPPER[2]], [HOPPER[0], hy + 0.15, HOPPER[2] - 0.04], [HOPPER[0], hy + 0.3, HOPPER[2] - 0.12]], (t) => 0.06 + 0.12 * t * t, { profile: sq, nseg: far ? 2 : 6, up: [0, 0, 1], roll: Math.PI / 4 * 0 }));
    chitin.push(sweep([[HOPPER[0], hy + 0.29, HOPPER[2] - 0.115], [HOPPER[0], hy + 0.1, HOPPER[2] - 0.03]], (t) => 0.172 - 0.1 * t, { profile: sq.slice().reverse(), nseg: 2, up: [0, 0, 1] }));
    { const m = [HOPPER[0], hy + 0.3, HOPPER[2] - 0.12], k = 0.176;
      for (const [a, b] of [[[-k, -k], [k, -k]], [[k, -k], [k, k]], [[k, k], [-k, k]], [[-k, k], [-k, -k]]]) bone.push(sweep([[m[0] + a[0], m[1] - a[1] * 0.4, m[2] + a[1]], [m[0] + b[0], m[1] - b[1] * 0.4, m[2] + b[1]]], (t) => 0.017 + 0.012 * (2 * t - 1) ** 4, { radial: 5, nseg: far ? 1 : 3, cap: true, q: 1 })); }
    const into = C.getPointAt(8.5 / LOBE), pipe = conduit([[HOPPER[0], hy + 0.06, HOPPER[2] - 0.01], [HOPPER[0] - 0.04, hy - 0.12, HOPPER[2] + 0.04], [-1.4, hy - 0.22, 0.06], [into.x + 0.3, into.y - 0.06, into.z - R * 1.05], [into.x + 0.08, into.y, into.z - R * 0.6]], 0.062, { q: 0.3, collarEvery: 0, ribs: 13, flare: [0.3, 1.1], seed: 9 });
    chitin.push(pipe.sheath);
    bone.push(rod([-1.62, 1.0, 0.16], [HOPPER[0] - 0.06, hy + 0.08, HOPPER[2] + 0.05], 0.035));

    // her right: the crop's collar and claws at the spine's end, the fall from the top run, the arm that carries both the
    // crop and the dish out of the floor
    const top = COLLAR, K = curveOf(CROP);
    const fall = conduit([[1.16, 2.3, 0.26], [1.12, 2.4, 0.0], [1.0, 2.34, -0.16], [top[0], top[1] + 0.02, top[2]]], 0.055, { q: 0.3, collarEvery: 0, ribs: 13, flare: [1.2, 0.2], seed: 17 });
    chitin.push(fall.sheath, at(latheX([[0.05, -0.08], [0.085, -0.05], [0.07, -0.015], [0.095, 0.02], [0.075, 0.06], [0.05, 0.075]], { seg: far ? 6 : 12, q: 1 }), top));
    bone.push(boneKnot([SPINE[8][0], SPINE[8][1] - 0.02, SPINE[8][2]], 0.075, { q: qb, seed: 18, sx: 1.3 }));
    { const T = K.getTangentAt(0.02), g = latheX([[0.018, -0.075], [0.03, -0.07], [0.034, -0.03], [0.058, -0.01], [0.05, 0.03], [0.062, 0.05]], { seg: far ? 5 : 10, q: 1 }); chitin.push(at(g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UPV, T)), CROP[0])); }     // (the outlet, over the folded cup)
    // (three claws of unequal reach round the glass, out of the limb behind it: they hold it, they do not cage it)
    for (const [t, a0, a1, w] of [[0.2, -0.7, 2.7, 0.019], [0.42, -0.5, 1.9, 0.024], [0.66, -0.6, 3.3, 0.018]]) {
      const P = K.getPointAt(t), T = K.getTangentAt(t), N = new THREE.Vector3(1, 0, 0).addScaledVector(T, -T.x).normalize(), B = new THREE.Vector3().crossVectors(T, N), rr = cropR(t) + 0.018;
      bone.push(ribBand(steps(0, 1, far ? 3 : 7).map((u) => { const a = a0 + (a1 - a0) * u, c = Math.cos(a) * rr, d = Math.sin(a) * rr, e = 0.05 * (u - 0.4); return [P.x + N.x * c + B.x * d + T.x * e, P.y + N.y * c + B.y * d + T.y * e, P.z + N.z * c + B.z * d + T.z * e]; }), w, { q: far ? 0.3 : 0.6, segs: 12, radial: 5, tip: 0.3, keel: 0, up: [T.x, T.y, T.z] }));
    }
    bone.push(sweep([[1.38, -0.02, 0.06], [1.32, 0.4, -0.1], [1.22, 0.74, -0.16], [1.2, 1.2, -0.08], [1.24, 1.6, -0.06], [1.16, 2.0, -0.08], [1.0, 2.2, -0.14]], (t) => 0.062 - 0.03 * t, { radial: 8, segs: 6, knot: 0.41, q: far ? 0.5 : 1 }), rootFlare([1.38, 0, 0.06], [0, 1, 0], 0.055, { q: qb, seed: 21, spread: 2.2, h: 0.18, roots: far ? 0 : 4 }));
    bone.push(rod([1.2, 1.16, -0.1], SHOULDER, 0.035));
    if (!far) for (const [a, b] of VALVES) bone.push(rod(a, b, 0.016));                        // (the three valves)
    bone.push(boneKnot(SHOULDER, 0.05, { q: qb, seed: 22 }));
    // the dish: a shallow four-sided tray of bone on that limb
    chitin.push(at(sweep([[0, -0.012, 0], [0, 0.02, 0]], (t) => 0.19 + 0.02 * t, { profile: sq, nseg: 1, cap: true, up: [1, 0, 0] }), [DISH[0], DISH[1] - 0.03, DISH[2]]));
    for (const s of [-1, 1]) bone.push(sweep([[DISH[0] - 0.2, DISH[1] + 0.012, DISH[2] + s * 0.19], [DISH[0], DISH[1] - 0.006, DISH[2] + s * 0.2], [DISH[0] + 0.2, DISH[1] + 0.016, DISH[2] + s * 0.19]], 0.016, { radial: 5, nseg: 2, cap: true }));
    bone.push(rod([1.22, 0.74, -0.16], [DISH[0] + 0.01, DISH[1] - 0.04, DISH[2] + 0.12], 0.032));
    // the shelf of the four portions, a hollowed plate on the same limb
    chitin.push(at(sweep([[0, -0.03, 0], [0, -0.004, 0]], (t) => 0.13 + 0.03 * t, { profile: oct, nseg: 1, cap: true, up: [1, 0, 0] }), SHELF)); bone.push(rod([1.21, 0.92, -0.13], [SHELF[0] - 0.02, SHELF[1] - 0.02, SHELF[2]], 0.026));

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
    // the gut's wall: ropes of muscle wound along it; two bulges roll along it, the slurry's own with them
    v.gut = { uLL: LL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBT: 0.2, uBT2: 0.7, uBA: 0.055, uBW: 0.021 };
    D._farGeo(v, D._mesh(S.g['palateGut' + seg], S.m.mv('sinew', 'PERI'), v.gut, v.grp), S.g['palateGut' + seg + 'F']);
    v.slurry = { uLL: LL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 1, uSep: 1.6, uFlow: 0.05, uBub: 0.8, uI: 0, uMode: 2, uSeed: dev.seed % 11, uAlpha: 0.95, uBT: 0.2, uBT2: 0.7, uBA: 0.05, uBW: 0.021 };
    D._farGeo(v, D._mesh(S.g['palateSlurry' + seg], S.m.mv('fluid', 'PERI'), v.slurry, v.grp), S.g['palateSlurry' + seg + 'F']);
    // the crop: the batch in its glass
    v.crop = { uLL: LL, uC0: rawCol(...BROWN), uC1: rawCol(...GREEN), uC2: rawCol(...w[2]), uLevel: 0.4, uSep: 0.8, uFlow: 0.12, uBub: 0.5, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.92 };
    D._mesh(S.g.palateCrop, S.m.fluid, v.crop, near);
    const gl = D._mesh(S.g.palateGlass, S.m.glassF, { uLL: LL, uTint: rawCol(0.08, 0.1, 0.07), uAlpha: 0.26, uEtch: 0.5 }, near);
    gl.renderOrder = 9;
    // the arm, the cup and the portions: one skinned draw
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.arm = { uLL: LL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: v.bones };
    D._mesh(S.g.palateArm, S.m.mv('bone', 'SKIN'), v.arm, near).frustumCulled = false;
    // the raw food, before it is digested: brown and full of pieces
    v.raw = { uLL: LL, uC0: rawCol(0.16, 0.09, 0.045), uC1: rawCol(0.36, 0.21, 0.085), uC2: rawCol(0.78, 0.62, 0.34), uLevel: 1, uSep: 1.6, uFlow: 0, uBub: 1, uI: 0, uMode: 2, uSeed: 3.3 + dev.seed % 5, uAlpha: 0.95, uBT: 0.2, uBT2: 0.7, uBA: 0.05, uBW: 0.021 };
    D._mesh(S.g['palateRaw' + seg], S.m.mv('fluid', 'PERI'), v.raw, near);
    // the mesentery
    v.web = { uLL: LL, uTint: rawCol(0.2, 0.17, 0.12), uAlpha: 0.62, uVeinC: rawCol(0.46, 0.13, 0.09), uVein: 1, uInnerC: dev.u.uGlowC, uInner: 0, uSeed: dev.seed % 9 };
    D._mesh(S.g['palateWeb' + seg], S.m.membF, v.web, near).renderOrder = 8;
    // two small lights in one draw: the one that shows the valves' order, and the warm lamp at the cup
    v.light = { uColor: rawCol(1, 1, 1), uI: 1 };     // (each light's strength is its colour's alone: two ramps at once would add up)
    v.lights = D._inst(S.g.quad, S.m.glowSoft, v.light, 2, near, true);
    v.lights.instanceColor.array.fill(0);
    v.clue = 0.001; v.lamp = 0.001; v.valve = 0; v.hex = ''; v.want = new THREE.Color(); v.col = new THREE.Color(); v.hue = new THREE.Color().copy(dev.u.uGlowC); v.mx = new THREE.Matrix4(); v.qf = new THREE.Quaternion().setFromAxisAngle(UPV, Math.PI);
    // places and eased values (every number born a fraction)
    v.lips = new THREE.Vector3(); v.dir = new THREE.Vector3(); v.tip = new THREE.Vector3(); v.wrist = new THREE.Vector3(); v.elbow = new THREE.Vector3();
    v.qc = new THREE.Quaternion(); v.one = new THREE.Vector3(1, 1, 1); v.pt = new THREE.Vector3(); v.sc = new THREE.Vector3();
    v.s = { run: 0.01, roll: (seg + 0.01) / 3, tide: 0.01, bt: 0.35, home: 0.01, sour: 0.01, gel: 0.01, salt: 0.01, live: 0.01, pour: 0.01, clock: 0.01, near: 0.01, t: 99.5, stop: CUP_SHY + 0.001, gap: 9.5 };
    v.passed = 0; v.offered = 0; v.half = 0;
  },

  // (in five short steps: one long function's helpers are no longer folded into it, and their numbers are boxed every frame)
  frame(D, dev, v, f) {
    roll(dev, v, f); batch(dev, v, f); offer(dev, v, f);
    if (!f.full) return;
    arm(D, dev, v, f); close(v, dev, f);
  },

  // what her pose reads: how near the cup has come, and whether it tastes of home
  hx(D, dev, v, slot, out) { out.cup = v.s.near; out.u = v.s.home; },
};
function close(v, dev, f) { shelf(v, dev, f); dish(v, dev, f); crust(v, dev); lights(dev, v, f); }
function roll(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, on = st.on === undefined || st.on ? 1 : 0;
  // 1. the peristalsis: two bulges a path-half apart, one past any point every five seconds when it runs
  const ch = f.tend && f.tend.model ? f.tend.model.chore : null;
  s.pour += ((ch && ch.style === 'pour' && ch.k < 0.75 ? 1 : 0) - s.pour) * (1 - Math.exp(-dt * 3));
  // without power everything stands where it is, and the lights go down
  const live = on * c01(dev.pw * 5), cf = dev.cfg, coil = cf && cf.coil !== undefined ? c01(+cf.coil) : 1;
  s.live = live; v.lit = (0.25 + 0.75 * live) * dev.glowK;
  s.run += (live * dev.pwK - s.run) * (1 - Math.exp(-dt * 0.9));
  s.roll += 0.1 * s.run * dt;
  if (s.roll >= 1) { s.roll -= 1; }
  const b1 = s.roll * 1.08 - 0.04, r2 = s.roll >= 0.5 ? s.roll - 0.5 : s.roll + 0.5, b2 = r2 * 1.08 - 0.04;
  v.gut.uBT = b1; v.gut.uBT2 = b2; v.slurry.uBT = b1; v.slurry.uBT2 = b2;
  const half = s.roll >= 0.25 && s.roll < 0.75 ? 1 : 0;                       // (a bulge passes over her each time this turns)
  if (half !== v.half) { v.half = half; v.passed++; }
  v.gut.uBA = 0.1 * coil; v.slurry.uBA = 0.09 * coil; v.raw.uBA = 0.09 * coil; v.raw.uBT = b1; v.raw.uBT2 = b2;     // (how much of the swallowing shows: the `coil` look)
  // the slurry takes the colour the gut's glow is set to (the `gut` look)
  const hex = cf && typeof cf.gut === 'string' ? cf.gut : GUT_GLOW;
  if (hex !== v.hex) { v.hex = hex; setHex(v.want, hex, GUT_GLOW); }
  const c1 = v.slurry.uC1, w = v.want;
  c1.r += (w.r * 0.5 - c1.r) * 0.05; c1.g += (w.g * 0.66 - c1.g) * 0.05; c1.b += (w.b * 0.55 - c1.b) * 0.05;
  // (a current is drawn at the clock times its speed: the way it has come is summed here, so it slows and stands without a jump)
  s.tide += 0.055 * s.run * dt;
  v.slurry.uFlow = v.raw.uFlow = v.crop.uFlow = s.tide / Math.max(0.01, f.t % 3600);
  v.slurry.uBub = 0.3 + 0.6 * s.run; v.raw.uBub = 0.5 + 0.5 * s.run + 0.6 * s.pour;
  pulseStep(dev, 0.2, f);
  v.raw.uI += glowStep(v.lit * (0.12 + 0.2 * s.run + 0.25 * s.pour) - v.raw.uI);
  v.slurry.uI += glowStep(v.lit * (0.16 + 0.3 * s.run + 0.06 * Math.sin(dev.ph)) - v.slurry.uI);
}
function batch(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt, sour = st.sour ? 1 : 0;
  // 2. the batch: its level, and brown to green; gold when it is hers; grey when the valves were turned
  const d = c01(st.bt) - s.bt;
  s.bt += d * (1 - Math.exp(-dt * (d < 0 ? 2.5 : 0.8)));
  s.sour += (sour - s.sour) * (1 - Math.exp(-dt * 0.7));
  s.home += ((st.home && !sour ? 1 : 0) - s.home) * (1 - Math.exp(-dt * 0.7));
  v.crop.uLevel = 0.3 + 0.6 * s.bt;
  tintTo(v.crop.uC0, s, DARK); tintTo(v.crop.uC1, s, PALE);
  v.crop.uI += glowStep(v.lit * (0.45 + 0.35 * s.run + 0.35 * s.home - 0.25 * s.sour) - v.crop.uI);
}
function offer(dev, v, f) {
  const st = dev.st, s = v.s, dt = f.dt;
  // 3. the cup: held out while the server says so - toward her lips, stopping short; it goes after four seconds, or when
  // she turns from it, and is held out again after a rest
  if (dev.pw < 0.01) return;                                 // (off, or without power: the arm stays where it is)
  s.t += dt; s.gap += dt;
  const e = f.occ[0], hold = e && e.last ? e.last.hold : null, m = hold ? hold.m : null, shy = m !== null && m !== 'resist' && m !== 'struggle' && m !== 'panic' && m !== 'terror' ? 0 : 1;
  if (st.cup && s.t > CUP_STAY + CUP_WAIT) { s.t = 0.001; v.offered++; }
  if (shy && s.t > CUP_S + 0.6 && s.t < CUP_STAY) s.t = CUP_STAY + 0.001;
  const out = st.cup && s.t < CUP_STAY ? 1 : 0;
  const d = dt / CUP_S;
  s.near += out ? Math.min(d, 1 - s.near) : -Math.min(d, s.near);
  s.stop += ((shy ? CUP_SHY : CUP_AIR) - s.stop) * (1 - Math.exp(-dt * (shy ? 9 : 2)));
}
function arm(D, dev, v, f) {
  const s = v.s, e = f.occ[0];
  const M = D._model(e), L = v.lips, A = v.dir;
  if (M) {
    M.j.head.localToWorld(D._v[0].copy(LIPS)); M.j.head.localToWorld(D._v[1].copy(NOSE));
    D._toLocal(dev, D._v[0], L); D._toLocal(dev, D._v[1], A); A.sub(L);
  } else { L.copy(LIPS0); A.copy(AHEAD0); }
  // (from the front and her right, a little below: the arm never crosses her face)
  let q = 1 / Math.sqrt(A.x * A.x + A.y * A.y + A.z * A.z + 1e-9);          // (in line: a helper's number would be boxed every frame)
  A.x = A.x * q + 0.45; A.y = A.y * q - 0.25; A.z *= q;
  q = 1 / Math.sqrt(A.x * A.x + A.y * A.y + A.z * A.z + 1e-9); A.x *= q; A.y *= q; A.z *= q;
  const k = s.near * s.near * (3 - 2 * s.near), T = v.tip, far = s.stop + CUP_OUT;
  T.x = REST_V.x + (L.x + A.x * far - REST_V.x) * k; T.y = REST_V.y + (L.y + A.y * far - REST_V.y) * k + 0.05 * Math.sin(Math.PI * k); T.z = REST_V.z + (L.z + A.z * far - REST_V.z) * k;
  // (whatever her head does meanwhile, the cup keeps its distance)
  const px = T.x - L.x, py = T.y - L.y, pz = T.z - L.z;
  if (px * px + py * py + pz * pz < CUP_MIN * CUP_MIN) { T.x = L.x + A.x * CUP_MIN; T.y = L.y + A.y * CUP_MIN; T.z = L.z + A.z * CUP_MIN; }
  const W = v.wrist, B = v.bones;
  W.x = T.x + 0.1; W.y = T.y - 0.07; W.z = T.z;
  D._ik(SHOULDER_V, W, L1, L2, POLE, v.elbow);
  D._spanK(B[0], SHOULDER_V, v.elbow, ARM0); D._spanK(B[1], v.elbow, W, ARM1);
  v.qc.identity(); B[2].compose(T, v.qc, v.one);
}
function shelf(v, dev, f) {
  const st = dev.st, s = v.s, dt = f.dt, B = v.bones;
  // 4. the portions on the shelf, laid down one after another
  s.gel += (c01(st.gel) - s.gel) * (1 - Math.exp(-dt * 1.5));
  for (let i = 0; i < 4; i++) {
    let g = s.gel * 4 - i + 0.02;
    g = g < 0 ? 0 : g > 1 ? 1 : g * g * (3 - 2 * g);
    const p = v.pt, sc = v.sc;
    p.x = SHELF[0] - 0.066 + 0.132 * (i & 1); p.y = SHELF[1] + 0.02; p.z = SHELF[2] - 0.066 + 0.132 * (i >> 1);
    sc.x = sc.y = sc.z = g < 0.001 ? 0.001 : 0.8 * g;
    B[3 + i].compose(p, v.qc, sc);
  }
}
function dish(v, dev, f) {
  const st = dev.st, s = v.s, dt = f.dt, B = v.bones;
  // the salt: as many cakes as the tray holds, each let down into its place, lifted off when the tray is emptied
  const n = st.salt > 0 ? (st.salt > CAKES ? CAKES : Math.floor(st.salt)) : 0, step = dt * 1.6;
  s.salt += n > s.salt ? Math.min(step, n - s.salt) : -Math.min(step * 3, s.salt - n);
  for (let i = 0; i < CAKES; i++) {
    let g = s.salt - i;
    g = g < 0 ? 0 : g > 1 ? 1 : g * g * (3 - 2 * g);
    const p = v.pt, sc = v.sc, w = g * 5;
    p.x = DISH[0] - 0.14 + 0.07 * (i % 5); p.y = DISH[1] + 0.2 * (1 - g); p.z = DISH[2] - 0.05 + 0.1 * (i > 4 ? 1 : 0);
    sc.x = sc.y = sc.z = w < 0.001 ? 0.001 : w > 1 ? 1 : w;
    B[7 + i].compose(p, v.qc, sc);
  }
}
function crust(v, dev) {
  const cf = dev.cfg, s = v.s, B = v.bones;
  // and what has crusted on the ribs, more the fuller the tray (the `crust` look hides it)
  const hide = cf && cf.crust !== undefined && !cf.crust;
  for (let i = 0; i < CRUST.length; i++) {
    let g = hide ? 0 : s.salt * 0.6 - i;
    g = g < 0.001 ? 0.001 : g > 1 ? 1 : g;
    const p = v.pt, sc = v.sc, c = CRUST[i];
    p.x = c[0]; p.y = c[1]; p.z = c[2]; sc.x = sc.y = sc.z = g;
    B[17 + i].compose(p, CRUST_Q, sc);
  }
}
const CRUST_Q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);      // (it grows toward a visitor)
const ARM0 = { r: 0.036 }, ARM1 = { r: 0.027 };
function lights(dev, v, f) {
  const s = v.s, dt = f.dt, I = v.lights;
  // 5. the valves' order: a small light over one valve after another, 0.8 s each, then dark (it moves only in the dark)
  const seq = dev.st.clue ? dev.st.clue[LOCK] : null, n = Array.isArray(seq) ? Math.min(8, seq.length) : 0;
  s.clock = n ? (s.clock + dt * s.live) % (n * 0.8 + 1.6) : 0.01;
  const i = Math.floor(s.clock / 0.8), lit = i < n && s.clock - i * 0.8 > 0.08 && s.clock - i * 0.8 < 0.68, at1 = i < n ? seq[i] | 0 : 0;
  if (i < n && at1 >= 0 && at1 < 3 && v.clue < 0.02) v.valve = at1;
  v.clue += glowStep((lit && v.valve === at1 && s.live > 0.1 ? 0.95 * dev.glowK : 0) - v.clue);
  const V = VALVES[v.valve][1], p = v.pt, sc = v.sc, c = v.col;
  p.x = V[0]; p.y = V[1] + 0.005; p.z = V[2] - 0.03; sc.x = sc.y = sc.z = 0.13;
  I.setMatrixAt(0, v.mx.compose(p, v.qf, sc));
  const h = v.hue, w = dev.u.uGlowC;
  h.r += (w.r - h.r) * 0.03; h.g += (w.g - h.g) * 0.03; h.b += (w.b - h.b) * 0.03;
  c.r = h.r * v.clue; c.g = h.g * v.clue; c.b = h.b * v.clue; I.setColorAt(0, c);
  // the cup's lamp: warm, under the rim, brighter while it is held out; it lights what is offered and goes with it
  v.lamp += glowStep(s.live * dev.glowK * (0.3 + 0.35 * s.near) - v.lamp);
  p.x = v.wrist.x; p.y = v.wrist.y + 0.035; p.z = v.wrist.z - 0.035; sc.x = sc.y = sc.z = 0.12;
  I.setMatrixAt(1, v.mx.compose(p, v.qf, sc));
  c.r = v.lamp; c.g = 0.6 * v.lamp; c.b = 0.24 * v.lamp; I.setColorAt(1, c);
  I.instanceMatrix.needsUpdate = true; I.instanceColor.needsUpdate = true;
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

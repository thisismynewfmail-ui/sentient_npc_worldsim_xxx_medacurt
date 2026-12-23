// The Galley (docs/hollow-kinds/galley.md; WP-D1.5, CLIENT 6.25): a hull turned inside out. One great spine rises out of the
// floor at the stern, arches forward over the benches and bows its head to hold a drum; its ribs hang down round two banks of
// four benches, webbed between; a second spine, the keel, lies between the banks and carries the rack and the pumps. Eight
// oars cross the rowers' laps, pivot in oarlocks strung with sinew and end on the rack; the rack's rod turns the crank wheel at the
// stern; the crank cocks the hammer at the bow.
//
// WHAT EACH PART SHOWS: an oar - hers: it goes with her hands, late by her own `lg`, lies along the keel when it is shipped or
// nobody sits there; the rack, the rod and the wheel - st.sr, the crew's one stroke, and st.cpl: the coupling's pin stands
// out, the rod hangs, the wheel is still and the oars drift; the hammer and the skin of the drum - the catch; the pumps -
// squeezed on every pull; the pipes overhead - st.sap, the whole hive's: they fill from the main at the stern toward the bow, and
// past the sap they are empty ribs; the loops on each loom - shut before her hands while the oar is hers, hanging open when it is
// in; the cloth on it - st.wr; the valve on the keel - st.rel, its breath of sap in the air. The chain is drawn as it works: hands, oar, rack, rod, wheel, hammer, drum - hands.
import * as THREE from 'three';
import { c01, rawCol, hexCol, setHex, seeded, mergeX, withAttr, sweep, latheX, pathArc, rootFlare, boneKnot, webbing, ribBand,
  longBone, vertebralArch, collarAt, sac, torus, sph, frameAt } from './biomech.js';
import { FLUIDS } from './bmat.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { OAR, DRIVE } from './pose_galley.js';

// ---- the plan, in metres: x to the right, y up from the floor, -z toward the drum (the rowers face it)
const SEAT_Y = 0.46, BANK = 2, ROWS = [-3, -1, 1, 3];                    // the generator's benches (hive2/deck3.py galley_well)
const GATE_X = BANK - OAR.px, GATE_Y = SEAT_Y + OAR.py;                  // the oarlocks the oars pivot in
const gateZ = (i) => ROWS[i >> 1] + OAR.pz, bankOf = (i) => (i % 2 ? -1 : 1);
const RAIL = GATE_X - OAR.in, RACK_Y = GATE_Y - 0.02;                    // the rack: two rails of bone along the keel
const THROW = OAR.in * Math.sin(OAR.amp);                                // how far the rack slides each way: the crank's radius
const HUB = [0, 0.98, 4.15], WHEEL_R = 0.66, CROSS_Z = 2.95;             // the crank wheel; where the rack takes the rod
const DRUM = [0, 2, -5], DRUM_R = 0.66, HAMMER = [0, 0.92, -4.12], HAMMER_L = 1.16;
const COCK = -0.42, STRIKE = 0.42;                                       // the hammer's lean: back toward the rowers, and on the skin
const PUMPS = [-3.05, -1.35, 0.4, 2.05];
const VALVE = [0.5, 0.92, -2.6];
const LEVER = [2.2, 0.4, 4.6], LEVER_L = 0.56;                           // the coupling's lever: at the stern's side, where the hall's stand is
// the hull's spine: out of the floor at the stern, over the benches, its head bowed over the drum
const HULL = [[0, -0.05, 5.45], [0, 1.15, 5.72], [0, 2.55, 5.25], [0, 3.42, 3.7], [0, 3.72, 1.4], [0, 3.74, -1.3], [0, 3.5, -3.5], [0, 3.12, -4.7], [0, 2.86, -5.12]];
const KEEL = [[0, 0.1, 5.1], [0, 0.26, 3.6], [0, 0.31, 1], [0, 0.31, -2], [0, 0.26, -4.1], [0, 0.06, -5]];
const PLATE = (a) => [Math.cos(a) * 0.55, Math.sin(a) * 8.5];                // a foot plate's section: thin and wide
const curveOf = (P) => new THREE.CatmullRomCurve3(P.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const HULL_C = curveOf(HULL);
const hullAt = (z) => {                                                  // the spine's height over the rowers at z (the part overhead)
  let a = 0.32, b = 1;
  for (let k = 0; k < 22; k++) { const m = (a + b) / 2; if (HULL_C.getPointAt(m).z > z) a = m; else b = m; }
  return HULL_C.getPointAt(a).y;
};
// the great ribs stand between the benches (nobody's shoulder ever meets one), the thin ones over them, higher
const RIB_Z = [-4.05, -2, 0, 2, 4.0];
function ribPath(z, s, k = 1) {
  const y = hullAt(z), end = Math.abs(z) / 4, w = 2.78 - 0.34 * end * end, back = 0.16;
  return [[s * 0.04, y - 0.05, z], [s * w * 0.4, y + 0.12 - 0.1 * end, z + back * 0.4], [s * w * 0.83, y - 0.42, z + back], [s * w, 2.42, z + back * 0.8],
    [s * w * 0.985, 1.75, z + back * 0.3], [s * w * 0.9, 1.14 + 0.1 * end, z - 0.05]].slice(0, k < 1 ? 4 : 6);
}
// the sap main: one, out of the floor at the stern, where it goes to every deck; it parts into two pipes that run forward under
// the spine to the bow. MAIN_T: its share of their length, as the fluid's level counts it (0 the floor, 1 the bow)
const MAIN = [[0, -0.12, 5.06], [0, 0.32, 5.05], [0, 0.78, 5.13]], MAIN_T = 0.1;
const PIPE = (s) => [[0, 0.7, 5.12], [s * 0.13, 1.12, 5.2], [s * 0.3, 1.75, 5.14], [s * 0.45, 2.45, 4.7], [s * 0.56, 3.02, 3.6], [s * 0.6, 3.2, 1.4], [s * 0.6, 3.2, -1.4], [s * 0.5, 3.06, -3.2],
  [s * 0.3, 2.92, -4.3], [s * 0.16, 2.85, -4.95]];

// the bones of the one moving mesh (bmat SKIN: at most 24): 0-7 the oars, then the machine's own
const B_RACK = 8, B_WHEEL = 9, B_ROD = 10, B_HAMMER = 11, B_PIN = 12, B_VALVE = 13, B_LEVER = 14, B_LOOP = 15;      // (15-22: each oar's two loops)
const LEAD = 0.095;                                                        // s: how late her limbs follow a pose (person.js eases them, 12 a second, and reads the frame before)
const LOOP_R = 0.08, LOOP_W = 0.115;                                                                               // (how far it stands off the loom; half its length along it)
const keyed = (g, k) => { withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', k); g.attributes.aK.array.fill(k); return g; };

// ---- the moving bone, each piece about its own pivot
function moving(q) {
  const far = q < 0.7, out = [], put = (k, ...gs) => { for (const g of gs) if (g) out.push(keyed(g, k)); };
  // an oar, its loom out along +x to her hands, its shaft in along -x to the rack: a long bone that flattens to a blade
  for (let i = 0; i < 8; i++) {
    const r = seeded(31 + i * 7), s = bankOf(i), L = OAR.in + OAR.end, k = 0.96 + 0.08 * r();
    const at = (x) => [s * x, 0.012 * Math.sin(x * 4 + i), 0], P = [at(OAR.end), at(0.6), at(0.2), at(-0.25), at(-0.7), at(-OAR.in - 0.03)];
    const bump = (t, c, w) => Math.exp(-(((t - c) / w) ** 2)), butt = 0.02 / L, gate = OAR.end / L, IN_T = (OAR.end - OAR.hand[0]) / L, OUT_T = (OAR.end - OAR.hand[1]) / L;      // (sinew wound where her two hands go)
    put(i, sweep(P, (t) => k * (0.022 + 0.004 * bump(t, butt, 0.02) + 0.02 * bump(t, gate, 0.07) + 0.024 * c01((t - gate) * 2.4) + 0.006 * bump(t, 0.36, 0.015) + (far ? 0 : 0.0035 * Math.sin(t * 330) * (bump(t, IN_T, 0.045) + bump(t, OUT_T, 0.045)))),
      { radial: far ? 5 : 6, nseg: far ? 6 : 20, cap: true, q: 1, knot: far ? undefined : 0.31 }));
    if (!far) {
      // the loops: two straps of sinew an oar, from the loom past the ends of her fingers and back to it - shut before her hands, or hanging open under it
      for (const x of OAR.hand) put(B_LOOP + i, sweep([[-1, 0.02], [-0.93, -0.6], [-0.5, -1], [0.5, -1], [0.93, -0.6], [1, 0.02]].map(([a, b]) => [s * (x + a * LOOP_W), 0, b * LOOP_R]), (t) => 0.02 + 0.012 * Math.sin(Math.PI * t), { radial: 4, nseg: 8, q: 1, up: [0, 1, 0], profile: (b) => [1.35 * Math.cos(b), 0.45 * Math.sin(b)] }));
      put(i, ribBand([at(-0.18), [s * -0.5, 0.07, 0], [s * -0.85, 0.06, 0], at(-OAR.in)], 0.075, { q: 0.6, k: 0.3, up: [0, 0, 1], tip: 0.5, keel: 0.4, segs: 7, radial: 6 }));     // (a crest down the blade)
    }
  }
  // the rack: two rails, a yoke across at every pump, a pin up beside every oar's end
  for (const s of [-1, 1]) {
    put(B_RACK, sweep([[s * RAIL, RACK_Y - 0.05, -3.95], [s * RAIL, RACK_Y - 0.05, -0.4], [s * RAIL, RACK_Y - 0.05, 2.7], [s * 0.05, RACK_Y - 0.03, CROSS_Z]], 0.034, { radial: far ? 4 : 5, nseg: far ? 6 : 16, cap: true, q: 1, knot: far ? undefined : 0.42 }));
    if (!far) for (const z of ROWS) for (const d of [-0.075, 0.075]) put(B_RACK, sweep([[s * RAIL, RACK_Y - 0.06, z + OAR.pz + d], [s * (RAIL + 0.012), RACK_Y + 0.03, z + OAR.pz + d * 0.9], [s * RAIL, RACK_Y + 0.11, z + OAR.pz + d * 0.7]], (t) => 0.021 - 0.009 * t, { radial: 4, nseg: 2, q: 1 }));
  }
  if (!far) for (const z of PUMPS) put(B_RACK, ribBand([[-RAIL, RACK_Y - 0.03, z + 0.2], [-0.16, RACK_Y + 0.09, z + 0.235], [0.16, RACK_Y + 0.09, z + 0.235], [RAIL, RACK_Y - 0.03, z + 0.2]], 0.032, { q: 0.6, up: [0, 1, 0], tip: 1, segs: 9, radial: 5 }));
  if (!far) put(B_RACK, boneKnot([0, RACK_Y - 0.03, CROSS_Z], 0.075, { q: 0.75, seed: 4 }));
  // the crank wheel, about x: a rim of bone, claws for spokes, a heavy lobe opposite the pin
  const rim = pathArc([0, 0, 0], WHEEL_R, 0, TAU, 32, 'x');
  put(B_WHEEL, sweep(rim, (t) => 0.043 * (1 + 0.42 * Math.pow(Math.cos(TAU * 5 * t), 4)), { closed: true, radial: far ? 4 : 6, nseg: far ? 16 : 36, q: 1, profile: (a) => [Math.cos(a), 1.35 * Math.sin(a)] }));
  const spokes = far ? 5 : 7;
  for (let i = 0; i < spokes; i++) {
    const a = i / spokes * TAU, p = (r, d, x) => [x, Math.sin(a + d) * r, Math.cos(a + d) * r];
    put(B_WHEEL, ribBand([p(0.06, 0, 0), p(0.24, 0.28, 0.05), p(0.46, 0.3, 0.04), p(WHEEL_R, 0.1, 0)], 0.036, { q: far ? 0.45 : 0.75, up: [1, 0, 0], tip: 0.5, segs: far ? 6 : 9 }));
  }
  put(B_WHEEL, latheX([[0, -0.17], [0.05, -0.17], [0.075, -0.13], [0.06, -0.08], [0.11, -0.04], [0.12, 0], [0.11, 0.04], [0.06, 0.08], [0.075, 0.13], [0.05, 0.17], [0, 0.17]], { seg: far ? 6 : 12, q: 1 }).rotateZ(Math.PI / 2));
  if (!far) {
    put(B_WHEEL, boneKnot([0, 0, -0.4], 0.17, { q: 0.75, seed: 9, sx: 0.36, sy: 0.95, sz: 1.5 }));
    put(B_WHEEL, sweep([[-0.13, 0, THROW], [0.13, 0, THROW]], 0.032, { radial: 6, nseg: 2, cap: true, q: 1 }));
    for (const x of [-0.12, 0.12]) put(B_WHEEL, sweep([[x, 0, -0.05], [x, 0, THROW * 0.5], [x, 0, THROW + 0.04]], (t) => 0.03 + 0.016 * (2 * t - 1) * (2 * t - 1), { radial: 5, nseg: 4, cap: true, q: 1, profile: (a) => [0.6 * Math.cos(a), 1.3 * Math.sin(a)] }));
  }
  // the rod: from the rack's cross piece (its pivot) to the crank's pin, one metre long along +z (stretched to fit)
  put(B_ROD, longBone([0, 0, 0], [0, 0, 1], { q: far ? 0.45 : 0.75, r: 0.034, ends: 2.1, seed: 11, knobs: 3 }));
  // the hammer: a neck of vertebrae that ends in a beak - a hooked blade toward the skin, a crest swept back, plates down its cheeks
  put(B_HAMMER, far ? sweep([[0, 0, 0], [0, HAMMER_L, 0]], 0.04, { radial: 4, nseg: 3, q: 1 }) : vertebralArch([[0, 0, 0], [0, HAMMER_L * 0.5, 0.05], [0, HAMMER_L - 0.08, 0]], { q: 0.6, pitch: 0.4, scale: (t) => 0.7 - 0.2 * t, back: [0, 0, 1] }));
  if (!far) put(B_HAMMER, sweep([[0, -0.03, 0], [0, HAMMER_L * 0.5, 0.05], [0, HAMMER_L - 0.05, 0]], (t) => 0.052 - 0.016 * t, { radial: 6, nseg: 6, q: 1 }));
  put(B_HAMMER, ribBand([[0, HAMMER_L + 0.13, 0.3], [0, HAMMER_L + 0.1, 0.13], [0, HAMMER_L + 0.05, 0], [0, HAMMER_L - 0.03, -0.12], [0, HAMMER_L - 0.15, -0.17]], 0.115, { q: far ? 0.45 : 0.8, k: 0.55, up: [1, 0, 0], head: 0.35, tip: 0.2, keel: 0.5, segs: 18,
    width: (t) => 0.3 + 0.9 * Math.pow(Math.sin(Math.PI * Math.min(1, t * 0.86 + 0.06)), 1.3) }));
  if (!far) for (const s of [-1, 1]) for (let k = 0; k < 3; k++) put(B_HAMMER, ribBand([[s * 0.02, HAMMER_L + 0.12 - k * 0.07, 0.1 - k * 0.09], [s * 0.13, HAMMER_L + 0.05 - k * 0.08, 0.05 - k * 0.08], [s * (0.1 + 0.02 * k), HAMMER_L - 0.09 - k * 0.05, 0.03 - k * 0.055]], 0.05, { q: 0.6, up: [0, 0, 1], tip: 0.15, segs: 14, radial: 5 }));
  // the coupling's pin: a bone with a ring for a handle, standing in the cross piece
  if (!far) {
    put(B_PIN, sweep([[0, -0.16, 0], [0, 0, 0], [0, 0.19, 0]], (t) => 0.02 + 0.05 * (t - 0.5) * (t - 0.5), { radial: 6, nseg: 6, cap: true, q: 1 }), torus(0.062, 0.014, [0, 0.25, 0], [0, 0, 0], 4, 11));
    // the coupling's lever, about its knuckle: a bone with a hooked head
    put(B_LEVER, sweep([[0, -0.02, 0], [0, 0.3, 0.02], [0, LEVER_L, 0]], (t) => 0.036 - 0.012 * t + 0.02 * Math.exp(-(((t - 0.86) / 0.09) ** 2)), { radial: 6, nseg: 6, q: 1 }), ribBand([[0, LEVER_L - 0.04, 0], [0, LEVER_L + 0.05, 0.03], [0, LEVER_L + 0.05, 0.11]], 0.032, { q: 0.6, up: [1, 0, 0], tip: 0.3, segs: 4, radial: 5 }));
    // the valve's hand wheel, about its own spindle (toward the aisle and up)
    put(B_VALVE, torus(0.12, 0.017, [0, 0, 0], [0, 0, 0], 5, 15), sph(0.034, [0, 0, 0], [1, 1, 1.3], 6, 4));
    for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; put(B_VALVE, sweep([[0, 0, 0], [Math.cos(a + 0.35) * 0.07, Math.sin(a + 0.35) * 0.07, 0.012], [Math.cos(a) * 0.12, Math.sin(a) * 0.12, 0]], (t) => 0.014 - 0.004 * t, { radial: 4, nseg: 2, q: 1 })); }
  }
  return mergeX(out);
}

// a spine: vertebrae grown into one column - each a drum with a waist and two lips, a dark groove between it and the next -
// and off the back of each (proc) a blade raked toward the tail. r(t): how thick; back: which way its back lies
function column(P, n, r, back, proc) {
  const ts = [];
  for (let i = 0; i < n; i++) ts.push((i + 0.04) / n, (i + 0.16) / n, (i + 0.5) / n, (i + 0.84) / n, (i + 0.96) / n);
  const lobe = (t) => { const x = t * n - Math.floor(t * n), e = Math.min(x, 1 - x); return e < 0.06 ? 0.62 : e < 0.3 ? 1.12 : 0.84; };
  const out = [sweep(P, (t) => r(t) * lobe(t), { ts, radial: 7, q: 1, up: back })];
  if (proc > 0) for (let i = 1; i < n; i++) {
    const f = frameAt(P, (i + 0.5) / n, { up: back }), k = r(i / n) / 0.235, at = (d, l) => [f.P.x + f.N.x * d - f.T.x * l, f.P.y + f.N.y * d - f.T.y * l, f.P.z + f.N.z * d - f.T.z * l];
    out.push(sweep([at(0.12 * k, -0.06), at(0.32 * k, 0.05), at((0.12 + proc) * k, 0.3 * k)], (t) => 0.075 * k * (1.05 - t), { radial: 4, nseg: 3, q: 1, up: [f.B.x, f.B.y, f.B.z], profile: (a) => [0.4 * Math.cos(a), 1.5 * Math.sin(a)] }));
  }
  return out;
}
// a hoop of cartilage round a path at t
function hoop(P, t, r, ts) {
  const f = frameAt(P, t), m = new THREE.Matrix4().makeBasis(f.N, f.B, f.T).setPosition(f.P);
  return torus(r, 0.013, [0, 0, 0], [0, 0, 0], 3, ts).applyMatrix4(m);
}

// ---- the shapes whose channels a shader reads (parts() would drop them): made once for the kind, kept in D.S.g
function shapes(g) {
  if (g.galleyMoving) return;
  g.galleyMoving = moving(1); g.galleyMovingFar = moving(0.45);
  // the skin of the hull: webs hung between the great ribs from the spine down past the shoulder
  const webs = [];
  for (let i = 0; i + 1 < RIB_Z.length; i++) for (const s of [-1, 1]) webs.push(webbing(ribPath(RIB_Z[i], s, 0), ribPath(RIB_Z[i + 1], s, 0), { nu: 10, nv: 4, sag: 0.17, sagDir: [0, -1, 0], ties: 3, flip: s > 0, aK: i }));
  g.galleyWeb = mergeX(webs);
  // the drum's skin: a dish drawn tight, its middle free to move
  const skin = latheX([[DRUM_R * 0.97, 0.045], [DRUM_R * 0.88, 0.036], [DRUM_R * 0.7, 0.022], [DRUM_R * 0.45, 0.01], [DRUM_R * 0.2, 0.002], [0, 0.0]], { seg: 24, q: 1 }), P = skin.attributes.position;
  const w = new Float32Array(P.count);
  for (let i = 0; i < P.count; i++) { const r = Math.hypot(P.getX(i), P.getZ(i)) / DRUM_R; w[i] = Math.pow(Math.max(0, 1 - r * r), 1.4); }
  skin.setAttribute('aW', new THREE.BufferAttribute(w, 1));
  g.galleySkin = skin.rotateX(Math.PI / 2);
  // the four pumps and the eight oarlocks' webs: one veined membrane, in the colour the panel gives it (aW: how much a pull moves it)
  const lock = (i) => { const h = sac({ r: [0.095, 0.105, 0.12], c: [bankOf(i) * GATE_X, GATE_Y, gateZ(i)], seg: 10, ring: 6, stalk: 0, lobes: [[1.57, 0.4, 0.14, 0.5], [1.4, 3.3, 0.16, 0.5], [0.5, 1.8, 0.12, 0.5]], q: 0.8 }); h.attributes.aW.array.fill(0.12); return h; };
  g.galleyPumps = mergeX([...Array.from({ length: 8 }, (_, i) => lock(i)), ...PUMPS.map((z, i) => sac({ r: [0.2, 0.27, 0.215], c: [0, RACK_Y + 0.1, z], seg: 14, ring: 9, stalk: 0.14, lobes: [[1.4, 0.6 + i, 0.16, 0.5], [2.0, 3.4 + i, 0.14, 0.6]], pinch: [[0.3, 0.14], [0.5, 0.17], [0.7, 0.13]], q: 0.9 }))]);
  // cloth wound on a loom where her hands go (st.wr)
  g.galleyCloth = sweep([[-0.095, 0, 0], [0, 0, 0], [0.095, 0, 0]], (t) => 0.034 + 0.004 * Math.sin(t * 4.5 * TAU), { radial: 5, nseg: 6, q: 1 });
  // the sap overhead: the main and its two pipes, one draw; aT along them all from the floor to the bow (uLevel: how far the sap has come)
  const along = (h, a, b) => { const T = h.attributes.aT.array; for (let i = 0; i < T.length; i++) T[i] = a + (b - a) * T[i]; return h; };
  const tube = (q, n, radial) => mergeX([along(sweep(MAIN, (t) => 0.105 - 0.02 * t, { nseg: 4, radial: radial + 1, q }), 0, MAIN_T), ...[-1, 1].map((s) => along(sweep(PIPE(s), 0.06, { nseg: n, radial, q, cap: true }), MAIN_T * 0.86, 1))]);
  g.galleySap = tube(1, 30, 6); g.galleySapFar = tube(1, 18, 5);
}

const KIND = {
  tier: 'hero',
  at: [0, 1.6, 0], low: 0,
  far: true, batch: false,
  origin: [0, SEAT_Y, 0],                                                // the tile's origin is on the benches (dev_galley body_at): the floor is this far under it
  seats: Array.from({ length: 8 }, (_, i) => seat(bankOf(i) * BANK, SEAT_Y, ROWS[i >> 1])),
  pose: 'galley', oar: OAR,
  standin: { on: 'work', off: 'slump', night: 'work', mix: [['resist', 0.08], ['slump', 0.1]] },
  crown: { at: [0, 3.46, 0], follow: 'z', n: 1, slack: 1.03 },            // (each crown's cable goes up to the hull's spine over the keel, clear of every oar)
  demo: { st: { on: 1, sr: 24, sap: 0.7, ship: 0, wr: 0, cpl: 1, rel: 0 }, st2: { on: 1, sr: 0, sap: 0.2, ship: 36, wr: 10, cpl: 0, rel: 1 }, occ: 8 },
  reads: ['on', 'sr', 'sap', 'ship', 'wr', 'cpl', 'rel'],
  budget: { draws: 12, drawsFar: 4, tris: 30000 },
  view: [0.9, 11.4, 0.2, 0.62, 2.6], detail: [1.5, 0.95, -1.1, 3.2, -0.55, 0.28], cam: [10.5, 3.6, -0.16],
  beacons: [[0, 3.2, 0, 2.0, '#ffc040', (d) => 0.25 * d.glowK + 0.75 * c01(d.st.sap) * d.glowK], [DRUM[0], DRUM[1], DRUM[2], 0.9, '#ff9a6a', (d) => 0.5 * d.glowK]],
  pick: [[-2.6, 0, -4.2, 2.6, 1.5, 3.7], [-0.75, 0, 3.3, 0.75, 1.8, 5.9], [-0.8, 1.2, -5.5, 0.8, 2.9, -4.7]],
  service: { restart: ['lever', [LEVER[0], LEVER[1] + 0.5, LEVER[2]]], _: ['tend', [LEVER[0], LEVER[1] + 0.35, LEVER[2]]] },     // (both at the hall's stand: a unit does not walk among the oars)
  sound: { r: 24, fn: 'galley' },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], cart = [], glow = [];
    const qb = far ? 0.45 : 0.75, qs = far ? 0.45 : 0.6;
    // ---- the hull's spine and the keel: one animal. Vertebrae on a dark cord; far off, a knuckled tube is the spine
    if (far) {
      bone.push(sweep(HULL, (t) => 0.2 - 0.06 * t, { radial: 5, nseg: 22, q: 1, knot: 0.6 }));
      chitin.push(sweep(KEEL, 0.19, { radial: 5, nseg: 9, q: 1 }));
    } else {
      bone.push(...column(HULL, 24, (t) => 0.235 - 0.115 * t, [0, 0, 1], 0.42));
      bone.push(...column(KEEL, 15, (t) => 0.15 + 0.07 * Math.sin(Math.PI * t), [1, 0, 0], 0));
      // the hull's lines on the floor: a strake down each side, from the root of the stern to the foot of the bow
      for (const s of [-1, 1]) chitin.push(sweep([[s * 0.1, 0.06, 5.3], [s * 0.85, 0.07, 4.5], [s * 1.28, 0.08, 2.6], [s * 1.36, 0.08, -0.5], [s * 1.2, 0.08, -3], [s * 0.62, 0.07, -4.5], [s * 0.06, 0.06, -4.95]], (t) => 0.05 + 0.055 * Math.sin(Math.PI * t), { radial: 5, nseg: 16, q: 1, knot: 0.82 }));
    }
    // light in the seams: down both flanks of the keel, under the rack
    if (!far) for (const s of [-1, 1]) glow.push(sweep([[s * 0.17, 0.25, 4.3], [s * 0.3, 0.2, 2.5], [s * 0.34, 0.19, 0], [s * 0.31, 0.19, -2.4], [s * 0.18, 0.16, -4.2]], (t) => 0.007 + 0.013 * Math.pow(Math.sin(t * 34), 2), { radial: 3, nseg: 26, q: 1 }));
    bone.push(rootFlare([0, 0, 5.47], [0, 1, 0], 0.2, { q: far ? 0.45 : 0.7, seed: 3, spread: 2.2, h: 0.55, roots: 4, seg: 12, nv: 5 }));
    // ---- the great ribs, each knotted to the spine; between them thin ones that end in the air over each bench
    RIB_Z.forEach((z, i) => {
      for (const s of [-1, 1]) {
        const p = ribPath(z, s);
        bone.push(ribBand(p, 0.135, { q: far ? 0.45 : 0.8, k: 0.36, keel: 0.4, keelSide: s, up: [0, 0, 1], tip: 0.16, segs: far ? 4 : 7, aK: i }));
      }
      if (!far) bone.push(boneKnot([0, hullAt(z) - 0.06, z + 0.02], 0.17, { q: 0.6, seed: 40 + i, sx: 1.35, sy: 0.7 }));
    });
    if (!far) for (const z of ROWS) for (const s of [-1, 1]) {
      const y = hullAt(z);
      bone.push(ribBand([[s * 0.05, y, z], [s * 1.0, y + 0.1, z + 0.07], [s * 1.95, y - 0.35, z + 0.1], [s * 2.38, y - 1.15, z]], 0.062, { q: 0.6, up: [0, 0, 1], keelSide: s, tip: 0.2, segs: 6, radial: 5 }));
    }
    // ---- a bench for each, its frame the library's; a root runs to it out of the keel, so that it grew there
    for (let i = 0; i < 8; i++) {
      const s = bankOf(i), z = ROWS[i >> 1], gz = gateZ(i);
      if (far) { chitin.push(sweep([[s * 1.42, SEAT_Y - 0.05, z], [s * 2.58, SEAT_Y - 0.05, z]], 0.13, { radial: 4, nseg: 1, cap: true, q: 1, profile: (a) => [0.4 * Math.cos(a), 1.6 * Math.sin(a)], up: [0, 1, 0] })); } else {
        // (a saddle on a stump of the root, no wider than her hips: a skirt falls past it on every side)
        chitin.push(sac({ r: [0.225, 0.05, 0.17], c: [s * BANK, SEAT_Y - 0.052, z + 0.02], seg: 12, ring: 6, stalk: 0, sq: [0.6, 0.6], q: 0.7 }));
        bone.push(sweep([[s * BANK, SEAT_Y - 0.07, z + 0.03], [s * BANK, 0.27, z + 0.05], [s * (BANK - 0.02), 0.12, z + 0.08], [s * (BANK - 0.05), 0.03, z + 0.1]], (t) => 0.062 + 0.07 * Math.pow(1 - t, 5) + 0.06 * t * t * t, { radial: 6, nseg: 5, q: 1, knot: 0.13 }));
        chitin.push(sweep([[s * 0.12, 0.1, z + 0.34], [s * 0.6, 0.05, z + 0.42], [s * 1.1, 0.05, z + 0.26], [s * 1.6, 0.05, z + 0.16], [s * 2.05, 0.04, z + 0.1], [s * 2.42, 0.0, z - 0.02]], (t) => 0.095 - 0.075 * t, { radial: 5, nseg: 7, q: 1, knot: 0.3 }));
        for (const d of [-1, 1]) bone.push(ribBand([[s * BANK + d * 0.03, 0.16, z + 0.06], [s * BANK + d * 0.13, 0.12, z + 0.0], [s * BANK + d * 0.17, 0.0, z - 0.1]], 0.034, { q: 0.6, up: [0, 1, 0], tip: 0.12, segs: 12, radial: 5 }));
        // (where her feet push: a plate of bone grown up off the floor, falling away from her, so that short legs and long ones both find it)
        bone.push(sweep([[s * BANK, 0.188, z - 0.27], [s * BANK, 0.138, z - 0.39], [s * BANK, 0.066, z - 0.56]], 0.024, { radial: 6, nseg: 2, cap: true, q: 1, up: [0, 1, 0], profile: PLATE }));
      }
      // the oarlock: a claw of bone reaching out of the keel, horns up either side of the oar, a web of sinew strung between (shapes)
      const arm = [[s * 0.12, 0.3, gz + 0.12], [s * 0.55, 0.2, gz + 0.14], [s * 1.05, 0.26, gz + 0.06], [s * GATE_X, GATE_Y - 0.1, gz]];
      bone.push(ribBand(arm, 0.085, { q: far ? 0.45 : 0.6, k: 0.6, up: [0, 0, 1], tip: 0.75, segs: far ? 4 : 10, radial: 6, keelSide: 1 }));
      if (!far) {
        for (const [dz, dx, h] of [[0.115, 0, 0.09], [-0.115, 0, 0.09]]) {
          bone.push(sweep([[s * GATE_X - dx * 0.2, GATE_Y - 0.13, gz + dz * 0.4], [s * GATE_X + dx * 1.15, GATE_Y - 0.06, gz + dz * 1.12], [s * GATE_X + dx, GATE_Y + h, gz + dz]], (t) => 0.028 - 0.022 * t, { radial: 4, nseg: 4, q: 1 }));
        }
        glow.push(sph(0.013, [s * (GATE_X + 0.03), GATE_Y + 0.105, gz + 0.055], [1, 1, 1], 5, 3));                        // (one small light a socket)
      }
    }
    // ---- the drum in the head of the hull: a shell of dark lacquer, a rim of knuckled bone, thongs from rim to shell
    const shell = latheX([[0.0, 0.46], [0.2, 0.45], [0.42, 0.36], [0.6, 0.2], [DRUM_R * 1.04, 0.05], [DRUM_R * 1.02, -0.02], [DRUM_R * 0.94, -0.03]], { seg: 20, q: far ? 0.5 : 1 });
    const toRear = new THREE.Matrix4().makeRotationX(-Math.PI / 2).setPosition(DRUM[0], DRUM[1], DRUM[2]);           // (+y, the shell's depth, turned to -z; its mouth to the rowers)
    chitin.push(shell.applyMatrix4(toRear));
    const rimAt = (r, z) => pathArc([DRUM[0], DRUM[1], DRUM[2] + z], r, 0, TAU, 28, 'z');
    bone.push(sweep(rimAt(DRUM_R, 0.03), far ? 0.052 : (t) => 0.047 + 0.022 * Math.pow(Math.cos(t * TAU * 5), 4), { closed: true, radial: far ? 4 : 6, nseg: far ? 12 : 34, q: 1 }));
    if (!far) {
      // pointed plates over the shell, each root under the next one's edge, from the rim back to the crown
      for (let k = 0; k < 9; k++) {
        const a = (k + 0.5) / 9 * TAU, p = (r, z, t) => [DRUM[0] + Math.cos(t) * r, DRUM[1] + Math.sin(t) * r, DRUM[2] - z];
        chitin.push(ribBand([p(0.7, 0.06, a), p(0.64, 0.22, a + 0.05), p(0.46, 0.39, a + 0.13), p(0.2, 0.5, a + 0.26), p(0.04, 0.6, a + 0.4)], 0.2, { q: 0.6, k: 0.16, keel: 0.9, keelSide: 1, up: p(0.94, 0.3, a + 0.05).map((v, i) => v - DRUM[i]), head: 0.8, tip: 0.1, segs: 9, radial: 6 }));
      }
      for (let k = 0; k < 7; k++) { const a = k / 7 * TAU + 0.1, b = a + 0.16, p = (r, t, z) => [DRUM[0] + Math.cos(t) * r, DRUM[1] + Math.sin(t) * r, DRUM[2] + z]; bone.push(sweep([p(DRUM_R + 0.05, a, 0.03), p(DRUM_R + 0.02, (a + b) / 2, -0.12), p(0.52, b, -0.3)], 0.011, { radial: 4, nseg: 4, q: 1 })); }
      glow.push(sweep(rimAt(DRUM_R * 0.93, 0.066), 0.005, { closed: true, radial: 3, nseg: 26, q: 1 }));
      for (const s of [-1, 1]) {                                                                                       // (jaws of the hull's head: they hold the drum from above, arms of the keel from below)
        bone.push(ribBand([[s * 0.06, 3.02, -4.9], [s * 0.5, 2.92, -5.1], [s * 0.82, 2.4, -5.12], [s * 0.76, 1.95, -5.02]], 0.05, { q: 0.6, up: [0, 0, 1], tip: 0.35, segs: 12, keelSide: s }));
        bone.push(ribBand([[s * 0.1, 0.12, -4.75], [s * 0.42, 0.55, -5.0], [s * 0.6, 1.15, -5.1], [s * 0.44, 1.52, -5.02]], 0.055, { q: 0.6, up: [0, 0, 1], tip: 0.45, segs: 12, keelSide: s }));
      }
      bone.push(rootFlare([0, 0, -4.85], [0, 1, 0], 0.1, { q: 0.7, seed: 12, h: 0.22, roots: 3, seg: 10, nv: 5 }));
      bone.push(boneKnot(HAMMER, 0.085, { q: 0.6, seed: 77, sx: 1.7 }));
      // the hammer's fork out of the keel; the cheeks the wheel turns in
      for (const s of [-1, 1]) {
        bone.push(sweep([[s * 0.17, 0.2, HAMMER[2] + 0.1], [s * 0.15, 0.6, HAMMER[2] + 0.03], [s * 0.1, HAMMER[1] + 0.12, HAMMER[2] - 0.02]], (t) => 0.055 - 0.047 * t, { radial: 6, nseg: 4, cap: true, q: 1 }));
        bone.push(ribBand([[s * 0.13, 0.2, HUB[2] - 0.62], [s * 0.26, 0.42, HUB[2] - 0.3], [s * 0.235, HUB[1], HUB[2]], [s * 0.26, 0.42, HUB[2] + 0.34], [s * 0.16, 0.12, HUB[2] + 0.62]], 0.055, { q: 0.6, up: [1, 0, 0], tip: 0.8, segs: 10, k: 0.5 }));
        bone.push(boneKnot([s * 0.23, HUB[1], HUB[2]], 0.085, { q: 0.6, seed: 70 + s, sx: 0.7 }));
        // the guides the rack slides in
        for (const z of [-3.7, -0.55, 1.35]) bone.push(ribBand([[s * 0.12, 0.42, z], [s * (RAIL + 0.11), 0.56, z], [s * (RAIL + 0.07), RACK_Y + 0.02, z], [s * (RAIL - 0.05), RACK_Y + 0.01, z]], 0.03, { q: 0.6, up: [0, 0, 1], tip: 0.6, segs: 12 }));
      }
      // ---- the pumps' feet and the hoses that lift the sap out of them to the pipes overhead
      PUMPS.forEach((z, i) => {
        chitin.push(sweep([[0, 0.36, z], [0, 0.5, z], [0, RACK_Y - 0.1, z]], (t) => 0.13 - 0.07 * t, { radial: 7, nseg: 3, q: 1 }));
        const s = i % 2 ? -1 : 1, up = [[0, RACK_Y + 0.24, z], [s * 0.05, 1.75, z + 0.1], [s * 0.34, 2.6, z + 0.06], [s * 0.6, 3.12, z]];
        chitin.push(sweep(up, (t) => 0.042 + 0.018 * Math.pow(Math.abs(Math.cos(t * 26)), 6) + 0.085 * Math.pow(1 - t, 9), { radial: 5, nseg: 11, q: 1 }));
        bone.push(boneKnot([s * 0.6, 3.17, z], 0.1, { q: 0.6, seed: 90 + i, sz: 1.5 }));      // (where it grows into the pipe)
        for (const [t, y] of [[0.3, 0.13], [-0.34, 0.05]]) chitin.push(torus(0.19, 0.022, [0, RACK_Y + y, z], [Math.PI / 2 + t, t * 0.6, 0], 3, 10));       // (strapped crosswise with sinew)
      });
      // the pipes' own bones: hoops of cartilage on a dark strap, there whether sap stands in them or not
      cart.push(...[[MAIN, 3, 0.1]].flatMap(([P, n, r]) => Array.from({ length: n }, (_, k) => hoop(P, (k + 0.6) / n, r, 8))));
      for (const s of [-1, 1]) {
        const P = PIPE(s);
        for (let k = 0; k < 21; k++) cart.push(hoop(P, (k + 0.7) / 21.4, 0.062, 6));
        chitin.push(sweep(P.map((p, i) => [p[0] * 1.02, p[1] - (i < 3 ? 0 : 0.062), p[2] + (i < 3 ? 0.066 : 0)]), 0.024, { radial: 3, nseg: 14, q: 1 }));
      }
      bone.push(rootFlare([0, 0, 5.06], [0, 1, 0], 0.1, { q: 0.6, seed: 21, spread: 2.1, h: 0.24, roots: 4, seg: 10, nv: 4 }), boneKnot([0, 0.74, 5.13], 0.13, { q: 0.6, seed: 23, sx: 1.2 }));
      // the skull the spine ends in: it holds the drum, and the pipes run home into it
      bone.push(boneKnot([0, 2.86, -5.02], 0.2, { q: 0.8, seed: 61, sx: 1.7, sy: 0.75, sz: 1.25, lobes: 8 }));
      // the pipes hang from the spine in slings of bone
      for (const s of [-1, 1]) for (const z of [3.0, 0.95, -1.05, -2.95]) {
        const y = z < -2 ? 3.06 : z > 2.5 ? 3.14 : 3.2;
        bone.push(ribBand([[s * 0.08, hullAt(z) - 0.05, z], [s * 0.45, y + 0.2, z], [s * 0.74, y + 0.02, z], [s * 0.6, y - 0.13, z], [s * 0.47, y - 0.02, z]], 0.026, { q: 0.6, up: [0, 0, 1], tip: 0.3, segs: 9, radial: 5 }));
      }
      // the lever's root: out of the stern, along the floor to where a unit stands, up to a knuckle that holds it
      chitin.push(sweep([[0.12, 0.2, 4.8], [0.7, 0.06, 4.95], [1.5, 0.06, 4.9], [2.0, 0.14, 4.72], [LEVER[0], LEVER[1], LEVER[2]]], (t) => 0.095 - 0.045 * t, { radial: 6, nseg: 12, q: 1, knot: 0.23 }));
      bone.push(boneKnot(LEVER, 0.085, { q: 0.6, seed: 51, sx: 1.2 }));
      // the relief valve: a gland of chitin on a stalk out of the keel, its mouth to the aisle
      chitin.push(sweep([[0.14, 0.34, VALVE[2]], [0.34, 0.5, VALVE[2]], [VALVE[0] - 0.04, 0.72, VALVE[2]], [VALVE[0] - 0.02, VALVE[1], VALVE[2]]], (t) => 0.06 + 0.035 * Math.sin(Math.PI * t), { radial: 7, nseg: 11, cap: true, q: 1, knot: 0.16 }));
      bone.push(collarAt([[VALVE[0] - 0.04, 0.7, VALVE[2]], [VALVE[0] - 0.02, VALVE[1] + 0.02, VALVE[2]]], 0.8, 0.075, { q: 0.6, seed: 6 }));
      glow.push(torus(0.05, 0.006, [VALVE[0] + 0.045, VALVE[1] - 0.09, VALVE[2]], [0, Math.PI / 2, 0], 4, 14));
    }
    return { base: far ? { bone, chitin } : { bone, chitin, cart, glow } };
  },

  build(D, dev, v) {
    const S = D.S, g = S.g, near = D._nearGroup(v, v.grp);
    shapes(g);
    // everything that turns or slides, in one draw
    const bones = []; for (let i = 0; i < 24; i++) bones.push(new THREE.Matrix4());
    v.skin = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: dev.u.uGlowI, uBones: bones };
    const mm = D._mesh(g.galleyMoving, S.m.mv('bone', 'SKIN'), v.skin, v.grp);
    mm.frustumCulled = false;
    D._farGeo(v, mm, g.galleyMovingFar);
    // the webs of the hull, breathing with the crew
    v.web = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.15, 0.115, 0.1), uAlpha: 0.62, uVeinC: rawCol(0.4, 0.11, 0.09), uVein: 0.75, uInnerC: rawCol(1, 0.5, 0.18), uInner: 0, uSeed: dev.seed % 11, uPh: 0, uAmp: 0.01, uK: 2.2 });
    D._mesh(g.galleyWeb, S.m.mv('membF', 'BREATHE'), v.web, near).renderOrder = 9;
    // the drum's skin and the pumps
    v.drum = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.62, 0.42, 0.3), uAlpha: 0.94, uVeinC: rawCol(0.5, 0.13, 0.1), uVein: 0.6, uInnerC: hexCol('#ff9a6a'), uInner: 0, uSeed: 3 + dev.seed % 5, uPh: 0, uAmp: 0.01, uK: 0 });
    const dm = D._mesh(g.galleySkin, S.m.mv('membF', 'BREATHE'), v.drum, near);
    dm.position.set(DRUM[0], DRUM[1], DRUM[2] + 0.04); dm.renderOrder = 9;
    v.pump = D._memb(v, { uLL: dev.u.uLL, uTint: hexCol('#7a3a34'), uAlpha: 0.97, uVeinC: rawCol(0.2, 0.04, 0.04), uVein: 0.9, uInnerC: rawCol(1, 0.5, 0.14), uInner: 0, uSeed: 5 + dev.seed % 7, uPh: Math.PI / 2, uAmp: 0.01, uK: 0 });
    D._mesh(g.galleyPumps, S.m.mv('membF', 'BREATHE'), v.pump, near).renderOrder = 9;
    // the cloth on the looms: two an oar, none until somebody winds it
    v.cloth = D._inst(g.galleyCloth, S.m.bone, dev.u, 16, near, true); v.cloth.count = 0; v.cloth.instanceColor.array.forEach((_, i, A) => { A[i] = [0.42, 0.2, 0.15][i % 3]; }); v.cloth.visible = false;
    v.cm = new THREE.Matrix4();
    // the sap overhead
    const w = FLUIDS.sap;
    v.sap = { uLL: dev.u.uLL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 0.5, uSep: 0.9, uFlow: 0.05, uBub: 0.6, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.9 };
    const sm = D._mesh(g.galleySap, S.m.fluid, v.sap, v.grp);
    sm.renderOrder = 8; D._farGeo(v, sm, g.galleySapFar);
    // the valve's breath
    v.haze = { uColor: rawCol(1, 0.55, 0.16), uI: 0 };
    v.puffG = new THREE.Group(); v.puffG.position.set(VALVE[0] + 0.3, VALVE[1] + 0.12, VALVE[2]); near.add(v.puffG);
    v.puff = D._mesh(g.quad, S.m.haze, v.haze, v.puffG); v.puff.renderOrder = 11;
    // eased values, all fractions; the oars' own in plain arrays of numbers
    v.s = { flow: 0.01, hz: 0.01, u: 0.35, cp: 0.99, rel: 0.01, sap: 0.5, hit: 0.01, hum: 0.5, sq: 0.01, dph: 0.01, loose: 0.01, on: 0.5, puff: 0.9 };
    v.a = { ship: new Float64Array(8), fi: new Float64Array(8), li: new Float64Array(8), hf: new Float64Array(8), hl: new Float64Array(8), lag: new Float64Array(8), own: new Float64Array(8), w: new Float64Array(8), hold: new Float64Array(8) };
    const r = seeded(dev.seed + 77);
    for (let i = 0; i < 8; i++) { v.a.own[i] = (r() - 0.5) * 0.05; v.a.w[i] = 0.55 + 0.5 * r(); v.a.ship[i] = 0.5; v.a.lag[i] = v.a.own[i]; }
    v.beat = 0; v.heard = 0; v.shipped = 0; v.first = true; v.cc = ['', '', ''];
    v.tint = [new THREE.Color(), new THREE.Color()];
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, a = v.a, dt = f.dt, cfg = dev.cfg, look = dev.look;
    const cpl = st.cpl === 0 ? 0 : 1, rel = c01(st.rel), live = st.on ? c01(dev.pw * 5) : 0, run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;
    // 1. the stroke: the whole machine has one phase, driven by the crew's strokes a minute; a heavy wheel takes its time
    const want = typeof st.sr === 'number' && st.sr > 0 ? Math.min(1, st.sr / 60) * run * cpl : 0;
    s.hz += (want - s.hz) * (1 - Math.exp(-dt * (cpl ? 0.9 : 5)));
    if (s.hz < 0.002 && want === 0) s.hz = 0;
    s.u += s.hz * dt;
    if (s.u >= 1) { s.u -= 1; v.beat++; s.hit = 1; s.dph = 0; }
    s.cp += (cpl - s.cp) * (1 - Math.exp(-dt * 4));
    s.loose = cpl ? 0 : s.loose + dt;
    const go = s.hz > 0.06 ? 1 : s.hz / 0.06, u = s.u;
    // the crank's angle: the pull takes 0.45 of a stroke, the way back the rest
    const th = Math.PI * (u < DRIVE ? u / DRIVE : 1 + (u - DRIVE) / (1 - DRIVE)), slide = THROW * Math.cos(th), sq = u < DRIVE ? Math.sin(Math.PI * u / DRIVE) : 0;
    // 2. the oars
    const bits = st.ship | 0, k3 = 1 - Math.exp(-dt * 3.2), k1 = 1 - Math.exp(-dt * 1.5), M = v.skin.uBones, swing = 0.11 * Math.exp(-s.loose * 0.12) + 0.012;
    let n = 0, wound = 0;
    const cloth = st.wr | 0;
    for (let i = 0; i < 8; i++) {
      const e = dev.slots[i], there = e !== null || (i < dev.occ.length && !!dev.occ[i]);
      const h = e !== null ? e.last.hold : null, sg = h !== null ? c01(h.sg) : 0;
      if (there) n++;
      const out = !there || ((bits >> i) & 1) ? 1 : 0;
      a.ship[i] = v.first ? out : a.ship[i] + (out - a.ship[i]) * k3;
      const late = h !== null && typeof h.lg === 'number' ? h.lg * 0.01 : a.own[i];
      a.lag[i] += ((late > 0.3 ? 0.3 : late < -0.1 ? -0.1 : late) - a.lag[i]) * k1;
      a.hold[i] += ((h !== null && h.m === 'resist' ? 0.35 : 0) + 0.1 * sg - a.hold[i]) * k1;
      let w = u - a.lag[i] * go; w -= Math.floor(w);
      const back = w < DRIVE ? 0 : (w - DRIVE) / (1 - DRIVE), t = Math.PI * (w < DRIVE ? w / DRIVE : 1 + back);
      // on the rack it goes with the crank; off it, it swings on its flesh and comes to rest
      const free = swing * Math.sin(s.loose * a.w[i] * 2.1 + i * 1.7), fi = OAR.amp * Math.cos(t) * (1 - a.hold[i]) * s.cp + free * (1 - s.cp), z = a.ship[i], ez = z * z * (3 - 2 * z);
      a.fi[i] = fi; a.li[i] = OAR.lift * Math.sin(Math.PI * back) * go * s.cp;
      // (her limbs follow a pose a tenth of a second late: she is told where the oar will be then, so that her hands are on it now)
      let wl = w + s.hz * LEAD; if (wl >= 1) wl -= 1;
      const bl = wl < DRIVE ? 0 : (wl - DRIVE) / (1 - DRIVE);
      a.hf[i] = OAR.amp * Math.cos(Math.PI * (wl < DRIVE ? wl / DRIVE : 1 + bl)) * (1 - a.hold[i]) * s.cp + free * (1 - s.cp); a.hl[i] = OAR.lift * Math.sin(Math.PI * bl) * go * s.cp;
      const y = (fi + (OAR.stow - fi) * ez) * (i % 2 ? -1 : 1), l = (a.li[i] * (1 - ez) + 0.1 * Math.sin(Math.PI * ez) - 0.03 * ez) * (i % 2 ? -1 : 1);
      const cy = Math.cos(y), sy = Math.sin(y), cl = Math.cos(l), sl = Math.sin(l), m = M[i].elements;
      m[0] = cy * cl; m[1] = sl; m[2] = -sy * cl; m[4] = -cy * sl; m[5] = cl; m[6] = sy * sl; m[8] = sy; m[9] = 0; m[10] = cy;
      m[12] = i % 2 ? -GATE_X : GATE_X; m[13] = GATE_Y; m[14] = ROWS[i >> 1] + OAR.pz;
      // its loops, turned about the loom: shut before her hands, or let go and hanging under it
      const o = M[B_LOOP + i].elements, q = -0.5 * Math.PI * (z < 0.4 ? z * 2.5 : 1), cq = Math.cos(q), sq1 = Math.sin(q);
      for (let k = 0; k < 3; k++) { o[k] = m[k]; o[4 + k] = cq * m[4 + k] + sq1 * m[8 + k]; o[8 + k] = cq * m[8 + k] - sq1 * m[4 + k]; o[12 + k] = m[12 + k]; }
      if (f.full && there && ((cloth >> i) & 1)) for (let k = 0; k < 2; k++) {
        const x = OAR.hand[k] * (i % 2 ? -1 : 1), c = v.cm.elements;
        for (let j = 0; j < 12; j++) c[j] = m[j];
        c[12] = m[12] + x * m[0]; c[13] = m[13] + x * m[1]; c[14] = m[14] + x * m[2];
        v.cloth.setMatrixAt(wound++, v.cm);
      }
    }
    v.first = false;
    if (f.full) { v.cloth.count = wound; v.cloth.visible = wound > 0; if (wound > 0) v.cloth.instanceMatrix.needsUpdate = true; }
    // 3. the rack, the rod, the wheel, the pin
    let m = M[B_RACK].elements;
    m[14] = slide;
    m = M[B_WHEEL].elements;
    const ct = Math.cos(th), sn = Math.sin(th);
    m[5] = ct; m[6] = -sn; m[9] = sn; m[10] = ct; m[13] = HUB[1]; m[14] = HUB[2];                                  // (the pin lies on the wheel's +z: at the catch it is aft, and comes over the top)
    const az = CROSS_Z + slide, ay = RACK_Y - 0.03 - 0.4 * (1 - s.cp), bz = HUB[2] + THROW * ct, by = HUB[1] + THROW * sn, dy = by - ay, dz = bz - az, L = Math.sqrt(dy * dy + dz * dz);
    m = M[B_ROD].elements;
    m[5] = dz / L; m[6] = -dy / L; m[9] = dy; m[10] = dz; m[13] = ay; m[14] = az;
    m = M[B_PIN].elements;
    m[13] = RACK_Y + 0.02 + 0.26 * (1 - s.cp); m[14] = CROSS_Z + slide;
    m = M[B_LEVER].elements;                                                                                         // (down toward the rowers while the crank is on its shaft, thrown back when it is off)
    const la = 0.5 - 0.95 * s.cp, lc = Math.cos(la), ls = Math.sin(la);
    m[5] = lc; m[6] = ls; m[9] = -ls; m[10] = lc; m[12] = LEVER[0]; m[13] = LEVER[1]; m[14] = LEVER[2];
    // 4. the hammer: cocked by the way back, let go just before the catch, thrown back by the skin
    const cock = u > 0.93 ? (u - 0.93) / 0.07 : u < 0.14 ? 1 - 0.55 * (u / 0.14) : u < 0.55 ? 0.45 * (1 - (u - 0.14) / 0.41) : 0;
    const hk = u > 0.93 ? cock * cock : cock, ha = COCK + (STRIKE - COCK) * hk, ch = Math.cos(ha), sh = Math.sin(ha);
    m = M[B_HAMMER].elements;
    m[5] = ch; m[6] = -sh; m[9] = sh; m[10] = ch; m[13] = HAMMER[1]; m[14] = HAMMER[2];
    s.hit *= Math.exp(-dt * 3.4); s.dph += dt * 21;
    v.drum.uAmp = 0.075 * s.hit + 0.004; v.drum.uPh = Math.PI / 2 + s.dph;
    v.drum.uInner += glowStep((0.1 + 0.35 * s.hit) * lit * (n > 0 ? 1 : 0.4) - v.drum.uInner);
    // 5. the pumps and the sap
    s.sq += (sq * go - s.sq) * (1 - Math.exp(-dt * 12));
    v.pump.uAmp = 0.014 - 0.06 * s.sq;
    v.pump.uInner += glowStep((0.1 + 0.5 * s.sq) * (0.3 + 0.7 * s.sap) * lit - v.pump.uInner);
    s.sap += (c01(st.sap) - s.sap) * (1 - Math.exp(-dt * 1.2));
    s.rel += (rel - s.rel) * (1 - Math.exp(-dt * 2.5));
    // (the shader multiplies its flow by the clock: the way gone is added up here, so a change of speed never jumps)
    s.flow += dt * (0.02 * live + 0.05 * go * s.cp + 0.12 * s.sq + 0.2 * s.rel * s.sap);
    v.sap.uFlow = s.flow / Math.max(1e-3, D.U.uTime.value);
    v.sap.uLevel = 0.015 + 0.985 * s.sap;                                        // (the length of pipe that has sap in it)
    v.sap.uI += glowStep((0.06 + 0.3 * s.sap + 0.2 * s.sq) * lit - v.sap.uI);
    v.sap.uAlpha = 0.8; v.sap.uBub = 0.3 + 0.7 * (1 - s.sap);
    v.skin.uGlowI += glowStep(dev.u.uGlowI - v.skin.uGlowI);
    if (!f.full) return;
    // 6. near only: the hull's breath, the valve
    pulseStep(dev, 0.22, f);
    v.web.uPh = dev.ph; v.web.uAmp = (0.018 * s.on + 0.03 * s.sq) * (typeof cfg.breath === 'number' ? 0.3 + 1.4 * c01(cfg.breath) : 1);
    v.web.uInner += glowStep(0.12 * s.sap * lit - v.web.uInner);
    s.on += (live - s.on) * (1 - Math.exp(-dt * 1.5));
    s.puff = (s.puff + dt * (0.35 + 0.9 * s.rel)) % 1;
    const turn = s.rel * 5.2, cv = Math.cos(turn), sv = Math.sin(turn);
    m = M[B_VALVE].elements;                                                                                          // (its spindle toward the aisle, +x)
    m[0] = 0; m[1] = sv; m[2] = -cv; m[4] = 0; m[5] = cv; m[6] = sv; m[8] = 1; m[9] = 0; m[10] = 0;
    m[12] = VALVE[0] + 0.1; m[13] = VALVE[1] + 0.02; m[14] = VALVE[2];
    v.puff.visible = s.rel > 0.02;
    v.haze.uI += glowStep(Math.min(0.5, 0.75 * s.rel) * look.hazeK * (0.55 + 0.45 * Math.sin(Math.PI * s.puff)) - v.haze.uI);
    if (v.puff.visible) { v.puff.scale.setScalar(0.45 + 0.9 * s.rel + 0.3 * s.puff); v.puffG.position.x = VALVE[0] + 0.25 + 0.2 * s.puff; D._face(v.puff, v.puffG, f.cam); }
    // 7. what the player painted (the panel's cosmetics)
    if (v.cc[0] !== cfg.drum) { v.cc[0] = cfg.drum; setHex(v.drum.uInnerC, cfg.drum, '#ff9a6a'); }
    if (v.cc[1] !== cfg.sap) { v.cc[1] = cfg.sap; const c = setHex(v.tint[0], cfg.sap, '#ffc040'); v.sap.uC0.copy(c).multiplyScalar(0.82); v.sap.uC1.copy(c); v.haze.uColor.copy(c); v.pump.uInnerC.copy(c); }
    if (v.cc[2] !== cfg.flesh) { v.cc[2] = cfg.flesh; const c = setHex(v.tint[1], cfg.flesh, '#7a3a34'); v.pump.uTint.copy(c); v.web.uVeinC.copy(c); v.drum.uVeinC.copy(c); }
  },

  // her share of it: the oar as it stands now, for her hands (pose_galley.js)
  hx(D, dev, v, s, out) {
    const a = v.a;
    out.fi = a.hf[s]; out.li = a.hl[s]; out.ship = a.ship[s]; out.u = v.s.u;
  },

  onFx(D, dev, v, m) {
    if (!v) return;
    if (m.kind === 'hollow_vent') v.s.rel = Math.max(v.s.rel, 0.6);
  },
};
KIND._shapes = shapes;                                                  // (for whoever weighs them without a scene)
export default KIND;

// ---- its voice. The drum at every catch, the oars creaking in their flesh behind it, the pumps' heave with the pull; under
// it the sap's rush (one node, louder with the pull), and the valve's one long note
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const lp = c.createBiquadFilter(), gain = c.createGain(), o = c.createOscillator(), og = c.createGain(), nodes = [lp, gain, o, og];
    lp.type = 'bandpass'; lp.frequency.value = 320; gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 38 + dev.seed % 4; og.gain.value = 0;
    if (au.noise && c.createBufferSource) { const src = c.createBufferSource(); src.buffer = au.noise; src.loop = true; src.connect(lp); src.start(); nodes.push(src); }
    lp.connect(gain); gain.connect(au.master); o.connect(og); og.connect(au.master); o.start();
    dev.snd = { gain, og, lp, nodes };
  }
  const s = v ? v.s : null, cfg = dev.cfg, boom = typeof cfg.boom === 'number' ? c01(cfg.boom) : 0.7, creak = typeof cfg.creak === 'number' ? c01(cfg.creak) : 0.6;
  const sq = s ? s.sq : 0, rel = s ? s.rel : 0, go = s ? Math.min(1, s.hz * 4) : 0;
  dev.snd.gain.gain.setTargetAtTime(k * (0.012 * go + 0.035 * sq + 0.05 * rel), c.currentTime, 0.09);
  dev.snd.lp.frequency.setTargetAtTime(300 + 260 * sq + 3200 * rel, c.currentTime, 0.12);
  dev.snd.og.gain.setTargetAtTime(k * 0.035 * go, c.currentTime, 0.3);
  if (!v || v.beat === v.heard) return;
  v.heard = v.beat;
  const e = au.vol.effects;
  if (e <= 0.01) return;
  const q = k / e;
  if (boom > 0.01) { au._tone(70, 0.42, 0.19 * q * boom, 'sine', 0.55); au._burst(150, 0.28, 0.085 * q * boom, 1, 'lowpass'); }
  if (creak > 0.01) { au._burst(240, 0.22, 0.05 * q * creak, 7, 'bandpass', 0.16); au._burst(310, 0.17, 0.035 * q * creak, 9, 'bandpass', 0.29); }
  au._burst(130, 0.4, 0.05 * q, 1.2, 'lowpass', 0.32);
}

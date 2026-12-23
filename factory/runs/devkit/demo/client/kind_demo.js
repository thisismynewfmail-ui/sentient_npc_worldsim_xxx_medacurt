// kind_demo.js - the Tide Glass: a water clock grown out of one root. A crook of vertebrae rises behind the seat and bends
// over her head; three pairs of ribs stand out of it with a web between them (the hood, which breathes); its tip carries the
// clock's face; a ribbed hose feeds the glass on her left; a bone limb holds the escapement wheel on her right; the thread
// that drives the wheel runs through her hands; behind the wheel lies what it makes. One seat, tier 'standard'.
//
// WHAT EACH PART SHOWS (a part that shows nothing is not drawn): the water in the glass - st.level; the wheel's turning -
// st.flow, and st.jam locks it; the hood's breath - is it on, has it power; the thread - is there somebody working it; the
// face - the lock's clue (st.clue.seal); the cones of salt in the tray - st.tray, piece by piece; the lights - the deck's
// power and the Looks. Cover the seat with your thumb: water in on the left, a wheel that works, salt set down on the right.
//
// A kind module draws ONE machine. It imports the library and nothing of the manager's (devices.js, index.js: a circle), keeps
// no state of its own at module level that a device changes, and never makes a lamp, a scene object of its own or a timer.
import * as THREE from 'three';
import { rawCol, mergeX, sweep, latheX, around, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone, vertebralArch,
  conduit, flask, seatGeo } from './biomech.js';
import { FLUIDS, setWord } from './bmat.js';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { glyphWord } from './panel_math.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body, in metres: x to her right, y up from the anchor cell's floor, z toward her back (she faces -z)
// The places another part (or the server's sockets) must meet are named constants, once, here.
const TRUNK = [[0, -0.02, 0.64], [0, 0.45, 0.76], [0, 1.05, 0.78], [0, 1.62, 0.62], [0, 2.06, 0.26], [0, 2.2, -0.2], [0, 2.1, -0.56]];
const GLASS = [-0.62, 0.7, -0.34];                 // the glass's foot
const HUB = [0.6, 0.98, -0.4];                     // the wheel's axle (it turns about z)
const WHEEL_R = 0.17, TEETH = 12;
const ELBOW = [0.74, 0.5, 0.1];                    // the knot of the limb that holds the wheel: the salt is cast inside it
const TRAY = [0.87, 0.6, 0.4], PIECES = 6;         // the tray's middle, outside the hood: free above for the rail's loading arm
const FACE = [0, 1.97, -0.68];                     // the clock's face, at a standing visitor's eyes, over her head
const LOCK = 'seal', TOGGLES = 4;                  // the lock whose clue the face shows (CONTROLS 2.10, type 'order')

// a point of the trunk at the length fraction t, moved by d
const CURVE = new THREE.CatmullRomCurve3(TRUNK.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const on = (t, dx = 0, dy = 0, dz = 0) => { const p = CURVE.getPointAt(t); return [p.x + dx, p.y + dy, p.z + dz]; };

// the hood's ribs: six, in three pairs up the trunk, no two alike (h: how far round her they reach)
const RIBS = [];
for (const [t, out, reach, drop] of [[0.27, 0.56, 0.78, 0.1], [0.42, 0.6, 0.74, 0.06], [0.57, 0.5, 0.6, 0.08]]) {
  for (const s of [-1, 1]) {
    const k = s < 0 ? 1 : 0.94, a = on(t, s * 0.05), z = a[2];
    RIBS.push({ s, path: [a, [s * out * 0.62 * k, a[1] + 0.09, z - 0.02], [s * out * k, a[1] + 0.05, z - reach * 0.45], [s * out * 0.93 * k, a[1] - drop, z - reach]] });
  }
}

// ---- shapes a SHADER animates keep their channels (aT, aW, aR, aK): merge() in the manager drops these, so they are not in
// parts() but made once for all devices of the kind, under names of our own in D.S.g (the manager disposes them)
function shapes(g) {
  if (g.demoHood) return;
  const webs = (q) => mergeX([0, 1, 2, 3].map((i) => webbing(RIBS[i].path, RIBS[i + 2].path, { q, nu: 14, nv: 4, sag: 0.05, sagDir: [0, 0, 1], ties: 3, flip: i % 2 === 1, aK: i })));
  const f = flask({ q: 0.6, h: 0.4, r: 0.115, claws: 0, tubes: 0, seed: 12 }), ff = flask({ q: 0.45, h: 0.4, r: 0.115, claws: 0, tubes: 0, seed: 12 });
  g.demoHood = webs(1);
  g.demoSalt = latheX([[0, 0], [0.034, 0.002], [0.037, 0.014], [0.013, 0.062], [0, 0.067]], { q: 1, seg: 7 });      // one cone of salt, its foot at 0
  g.demoGlass = f.glass; g.demoFluid = f.fluid; g.demoFluidFar = ff.fluid;      // (aT: the height fraction the fluid's level is read against)
  for (const p of [f, ff]) for (const k of ['cap', 'claws']) p[k].dispose();    // (what we do not draw)
  ff.glass.dispose();
}

// numbers a frame passes to three's setters are written into these, never made (see frame)
const HAND = ['elbowL', 'elbowR'];
const RIM_V = new THREE.Vector3(HUB[0], HUB[1] + WHEEL_R * 0.8, HUB[2] - 0.03), CAP_V = new THREE.Vector3(GLASS[0], GLASS[1] + 0.45, GLASS[2]);

// ---- NOTHING IS MADE IN A FRAME, not even a number: one that is passed to, or returned from, a call V8 does not inline is a
// new 16-byte object. V8 inlines a very small function always (this clamp), a larger one, or one that calls another, only until
// the caller has used up its share. Measured: with biomech's c01 (it calls num) in this frame, 50 bytes a frame; with this
// clamp, none. (Junk - NaN, null, a word, an object - gives 0, as c01 does.) `run.py` names the function that makes them.
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);
// two pieces of the frame, taken out of it to be read by themselves
// the lock's clue: its toggles' glyphs lit in the order to press, 0.8 s each, then 1.6 s dark; the glyph changes in the dark
function showClue(dev, v, f) {
  const s = v.s, dv = v.clue, c = dev.st.clue ? dev.st.clue[LOCK] : null, n = Array.isArray(c) ? Math.min(TOGGLES, c.length) : 0;
  s.clock = n ? (s.clock + f.dt) % (n * 0.8 + 1.6) : 0.01;
  const i = Math.floor(s.clock / 0.8), at = s.clock - i * 0.8, mark = i < n ? v.marks[c[i]] | 0 : 0;
  if (i < n && dv.uI < 0.02 && v.word[0] !== mark) { v.word[0] = mark; setWord(dv, v.word); }
  dv.uI += glowStep((i < n && v.word[0] === mark && at > 0.08 && at < 0.68 ? 1.5 * dev.glowK : 0) - dv.uI);
}
// the thread: from the wheel's rim through her two hands to the glass's cap; nobody there: it hangs across the seat
function lay(D, dev, v, f) {
  const m = D._model(f.occ[0]), T = v.thread, a = D._toWorld(dev, v.a.copy(RIM_V)), b = D._toWorld(dev, v.b.copy(CAP_V));
  if (m) {
    for (let k = 0; k < 2; k++) m.j[HAND[k]].localToWorld(v.hand[k].copy(v.grip));                              // (a joint's frame: her skin pixels)
    T.set(0, a, v.hand[1], 0.015, 0.0045); T.set(1, v.hand[1], v.hand[0], 0.03, 0.0045); T.set(2, v.hand[0], b, 0.015, 0.0045);
  } else { T.set(0, a, b, 0.22, 0.0045); T.hide(1); T.hide(2); }
  T.commit();
}

// THE TRAY: as many pieces as the server says lie there, and none ever pops in or out. st.tray is the whole number of units in the
// server's dev["tray"], which the browser never sees: work() publishes it (`st["tray"] = int(dev["tray"].get("salt", 0) + 1e-9)`).
// Each piece has one number, v.at[i]: 0 not there, up to 1 on its way, 1 it lies, up to 2 being lifted off. One moves at a time: the
// next one grows INSIDE the elbow's bone (nobody sees it appear), comes out and is set down; taken, the last goes first
function tray(dev, v, f) {                                                                  // (f, not f.dt: a number handed to a call is a new object)
  const at = v.at, dt = f.dt, A = v.salt.instanceMatrix.array, want = Math.floor(k01(dev.st.tray / PIECES) * PIECES + 0.01);
  let i = 0;
  if (v.fresh) { for (; i < PIECES; i++) at[i] = i < want ? 1 : 0; }                       // (first seen: they simply lie there)
  else {
    while (i < PIECES && (at[i] === 0 || at[i] === 1)) i++;                               // one that is under way ends its way first
    if (i === PIECES) { i = 0; while (i < want && at[i] === 1) i++; if (i === want) { i = PIECES - 1; while (i >= want && at[i] === 0) i--; if (i < want) return; } }
    const a = at[i];
    at[i] = a < 1 ? Math.min(1, a + dt / 1.2) : a + dt / 0.9 < 2 ? a + dt / 0.9 : 0;
  }
  for (let n = v.fresh ? 0 : i, end = v.fresh ? PIECES : i + 1; n < end; n++) {
    const a = at[n], u = a < 1 ? a * a * (3 - 2 * a) : 1, w = a > 1 ? a - 1 : 0;
    const k = a < 0.12 ? a * 5 : w > 0.6 ? (1 - w) * 2.5 : 0.6 + 0.4 * u;                  // its size: grown from nothing while still inside the bone; gone in the grip that lifts it
    const c = k * Math.cos(n * 1.3), q = k * Math.sin(n * 1.3), o = n * 16, z = TRAY[2] + (2.5 - n) * 0.08;
    A[o] = c; A[o + 2] = -q; A[o + 5] = k; A[o + 8] = q; A[o + 10] = c; A[o + 15] = 1;
    A[o + 12] = ELBOW[0] + (TRAY[0] - ELBOW[0]) * u;
    A[o + 13] = ELBOW[1] - 0.03 + (TRAY[1] - ELBOW[1] + 0.03) * u + 0.45 * u * (1 - u) + 0.32 * w * w;
    A[o + 14] = ELBOW[2] + (z - ELBOW[2]) * u;
  }
  v.fresh = false;
  v.salt.instanceMatrix.needsUpdate = true;
}

const KIND = {
  // ---- identity (plain data; the server's KindSpec row says the same: seats == slots, pose, st keys)
  tier: 'standard',                                // its budget class and its radii (kinds_common TIER_BUDGET, TIER_LOD)
  at: [0, 1.1, 0],                                 // the device's middle, from the anchor cell's floor middle: distances are to here
  far: true,                                       // parts(0.45) is drawn beyond 48 m
  batch: true,                                     // two or more on a deck share one draw per material (parts().base only)
  seats: [seat(0, 0.48, 0)], pose: 'loom',         // a stool's height (poses.SEATS.stool); an own pose: pose_<key>.js
  standin: { on: 'work', off: 'watch', night: 'doze', mix: [['sag', 0.15]] },
  crown: { at: [0, 2.26, -0.2], n: 1, slack: 1.05 },
  demo: { st: { level: 0.62, flow: 0.6, jam: 0, tray: 4, clue: { seal: [2, 0, 3, 1] } }, st2: { level: 0.9, flow: 1, jam: 0, tray: 6, clue: { seal: [2, 0, 3, 1] } }, occ: 1 },
  reads: ['level', 'flow', 'jam', 'tray'],         // the st keys this file reads: exactly what the server publishes (on, fault, broken, gr, clue are every kind's)
  budget: { draws: 9, drawsFar: 4, tris: 14000 },     // (far: base 2 + wheel + water = 4 when it stands alone, 2 of its own in a batch)
  view: [1.15, 3.9, 0.1, 0.5, 2.4], detail: [0.2, 1.1, -0.3, 1.7, 0.6, 0.1], cam: [4.2, 1.7, -0.12],
  beacons: [[FACE[0], FACE[1], FACE[2], 0.5, 'glow'], [GLASS[0], GLASS[1] + 0.2, GLASS[2], 0.6, '#5fc7cf', (d) => k01(d.st.level) * 0.8 * d.glowK]],
  // where the finished piece lies and where supplies go in: a loading arm of the factory's rail will reach both from above
  // (transport.md 8; nobody reads them yet): 0.5 m free over them, never across her
  out: TRAY, in: [GLASS[0], GLASS[1] + 0.45, GLASS[2]],
  pick: [[-0.75, 0, -0.72, 1.02, 1.5, 0.95], [-0.3, 1.5, -0.8, 0.3, 2.4, 0.8]],
  // where a chore's hands go (the model's frame, metres): [style, the point, prop]. `_` is every other job, those that lead
  // her in and out too: 'tend' leaves each its own gesture and tool; the point is on the wheel's bracket, clear of her
  service: { refill: ['pour', [-0.62, 1.12, -0.42], 'canister'], unjam: ['lever', [0.72, 0.98, -0.5]], collect: ['tend', [TRAY[0], TRAY[1] + 0.07, TRAY[2] - 0.14]], _: ['tend', [0.6, 0.8, -0.44]] },
  sound: { r: 14, fn: 'demo' },

  // ---- the static body. Called twice for the whole kind (never per device): q 1 near, q 0.45 far; pass q on to every
  // generator. Same part and material names in both; what is left out of the far model is not drawn far.
  parts(q) {
    const far = q < 0.7, bone = [], chitin = [];                                                              // (a third list, `glow`: seams of light the manager drives; kind_look.js has one)
    // the trunk: the crook of vertebrae, thinning toward its tip; it GROWS out of the floor (rootFlare) and ends in a knot
    if (far) bone.push(sweep(TRUNK, (t) => 0.13 - 0.07 * t, { radial: 5, segs: 9, knot: 0.4, q: 1 }));     // (48 m off a knuckled tube IS the spine: 100 triangles for 4500)
    else {
      bone.push(vertebralArch(TRUNK, { q: 0.7, pitch: 0.31, scale: (t) => 1.25 - 0.65 * t, vert: { r: 0.1, h: 0.14, proc: 0.15, trans: 0.09, artic: true }, back: [0, 0, 1] }));
      chitin.push(sweep(TRUNK, (t) => 0.095 - 0.048 * t, { radial: 7, segs: 8 }));                          // the dark cord the vertebrae ride on
    }
    bone.push(rootFlare([0, 0, 0.64], [0, 1, 0], 0.115, { q: far ? q : 0.75, seed: 5, spread: 2.3, h: 0.3 }), boneKnot(on(0.985), 0.062, { q: far ? q : 0.75, seed: 8 }));
    // the seat is the library's (its heights are the poses' own: never a home-made one)
    const chair = seatGeo('stool', { q: far ? 0.3 : 0.6 });
    bone.push(chair.frame, longBone(on(0.09, 0, 0, -0.06), [0, 0.42, 0.24], { q: far ? q : 0.75, r: 0.04, knobs: 1, seed: 9 })); chitin.push(chair.pad);   // (braced to the trunk: nothing stands apart)
    // the ribs, each fused to the trunk by a knot, its head bound with tendon
    RIBS.forEach((r, i) => {
      bone.push(ribBand(r.path, 0.034, { q: far ? q : 0.75, segs: 12, tip: 0.35, keelSide: r.s, up: [0, 1, 0], aK: i }));
      if (!far) chitin.push(tendonWrap(r.path, 0.03, 0.1, 0.034, { q: 0.6, turns: 1.8, a0: i }));
    });
    for (let i = 0; i < 3; i++) bone.push(boneKnot(on([0.27, 0.42, 0.57][i], 0, 0, -0.02), 0.085, { q: far ? q : 0.75, seed: 20 + i, sx: 1.25 }));
    // her left: the hose out of the root to the glass, and the glass's claws (the glass and the water are build's: they are clear)
    const hosePath = [on(0.05, -0.05), [-0.4, 0.2, 0.52], [-0.78, 0.28, 0.12], [-0.76, 0.5, -0.24], [GLASS[0], GLASS[1] + 0.02, GLASS[2]]];
    const hose = conduit(hosePath, 0.045, { q: far ? 0.3 : 0.6, collarEvery: far ? 9 : 0.42, flare: [1, 0.6], seed: 3 });
    chitin.push(hose.sheath); bone.push(hose.collars);
    const f = flask({ q: far ? 0.3 : 0.6, h: 0.4, r: 0.115, claws: 3, tubes: far ? 0 : 1, seed: 12 });
    for (const g of [f.glass, f.fluid]) g.dispose();
    bone.push(f.claws.translate(...GLASS), f.cap.translate(...GLASS));        // (its cap in bone: a black one reads as a bottle's)
    if (f.tubes) chitin.push(f.tubes.translate(...GLASS));
    // her right: a limb of two long bones and an elbow, a clamp for the axle
    const qb = far ? q : 0.75;
    bone.push(longBone(on(0.06, 0.05), ELBOW, { q: qb, r: 0.036, seed: 2 }), boneKnot(ELBOW, 0.064, { q: qb, seed: 4 }), longBone(ELBOW, [HUB[0], HUB[1], HUB[2] + 0.07], { q: qb, r: 0.03, seed: 6 }));
    // behind the elbow the tray: a bone that runs back from it and ends in a knot, three ribs across it, open above
    const end = [TRAY[0] + 0.01, TRAY[1] - 0.03, TRAY[2] + 0.27];
    bone.push(longBone(ELBOW, end, { q: far ? 0.3 : 0.6, r: 0.022, knobs: 1, seed: 14 }), boneKnot(end, 0.032, { q: far ? 0.3 : 0.5, seed: 15 }));
    for (const [i, h] of [[-1, 0.055], [0, 0.07], [1, 0.05]]) {
      const z = TRAY[2] + i * 0.17, x = TRAY[0], y = TRAY[1];
      bone.push(ribBand([[x - 0.115, y + h, z + 0.01], [x - 0.07, y, z], [x, y - 0.018, z], [x + 0.075, y + 0.004, z], [x + 0.125, y + h + 0.015, z - 0.012]], 0.021, { q: far ? 0.3 : 0.6, segs: 14, tip: 0.3, up: [0, 0, 1], aK: i }));
    }
    // the clock's face: a dark dish in a ring of bone, held by the crook's tip; the ring's lit groove
    const dish = latheX([[0, 0.012], [0.1, 0.006], [0.125, -0.012], [0.135, -0.035], [0.08, -0.05], [0, -0.055]], { q, seg: 16 }), ring = sweep(pathArc([0, 0.004, 0], 0.13, 0, TAU, 24), 0.014, { q, closed: true, radial: 5, segs: 24 });
    const toFace = new THREE.Matrix4().makeRotationX(-Math.PI / 2 - 0.12).setPosition(...FACE);      // (+y, the dish's inside, turned to -z and a little down)
    chitin.push(dish.applyMatrix4(toFace)); bone.push(ring.applyMatrix4(toFace), ribBand([on(0.99), [0, 2.1, -0.66], [0, FACE[1] + 0.12, FACE[2] + 0.01]], 0.03, { q, tip: 0.6 }));
    // ---- the wheel: a part of its own, because it moves (build puts it in a group; the manager swaps it near and far)
    const wheel = [latheX([[0, -0.05], [0.03, -0.045], [0.045, 0], [0.03, 0.045], [0, 0.05]], { q, seg: 9 }).rotateX(Math.PI / 2)];
    for (let k = 0; k < TEETH; k++) {
      const a = k / TEETH * TAU, at = (r, d) => [Math.cos(a + d) * r, Math.sin(a + d) * r, 0];
      if (far && k % 2) continue;
      wheel.push(ribBand([at(0.03, 0), at(0.09, 0.22), at(WHEEL_R * 0.86, 0.2), at(WHEEL_R, -0.08)], 0.015, { q: far ? q : 0.6, segs: 24, radial: 7, up: [0, 0, 1], tip: 0.35, keel: 0 }));
    }
    wheel.push(sweep(pathArc([0, 0, 0], WHEEL_R * 0.8, 0, TAU, 24, 'z'), 0.009, { q, closed: true, radial: 5, segs: 26 }));
    return { base: { bone, chitin }, wheel: { bone: wheel } };
  },

  // ---- one device's own moving things. The only place that may allocate: meshes, vectors, colours, closures.
  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);           // (what hangs in `near` is hidden in the far tier: no far cost)
    shapes(S.g);
    // the hood: a membrane that breathes. _memb registers it, so the Looks (membrane, vein colour) reach it
    v.hoodDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.2, 0.17, 0.13), uAlpha: 0.66, uVeinC: rawCol(0.45, 0.16, 0.1), uVein: 0.7, uInnerC: dev.u.uGlowC, uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0, uK: 1.5 });
    D._mesh(S.g.demoHood, S.m.mv('membF', 'BREATHE'), v.hoodDv, near).renderOrder = 9;
    // the glass and the water in it, one group at the glass's foot
    v.glass = new THREE.Group(); v.glass.position.set(GLASS[0], GLASS[1], GLASS[2]); v.grp.add(v.glass);
    const w = FLUIDS.water;
    v.water = { uLL: dev.u.uLL, uC0: rawCol(...w[0]), uC1: rawCol(...w[1]), uC2: rawCol(...w[2]), uLevel: 0, uFlow: 0.1, uBub: 0.2, uI: 0, uMode: 0, uSeed: dev.seed % 7, uAlpha: 0.85 };
    const wm = D._mesh(S.g.demoFluid, S.m.fluid, v.water, v.glass);
    D._farGeo(v, wm, S.g.demoFluidFar);                     // (kept in the far tier with a lighter shape)
    v.pane = new THREE.Group(); v.pane.position.copy(v.glass.position); near.add(v.pane);
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.11, 0.1), uAlpha: 0.3 };
    D._mesh(S.g.demoGlass, S.m.glassF, v.glassDv, v.pane).renderOrder = 9;
    // the wheel: its static parts put into a group that turns
    v.wheel = new THREE.Group(); v.wheel.position.set(HUB[0], HUB[1], HUB[2]); v.grp.add(v.wheel);
    D._static(dev, v, 'wheel', v.wheel);
    // the clock's face: ONE glyph (uCells 1), steady (uTw 0: a clue must read), turned to the visitor
    v.clue = { uColor: dev.u.uGlowC, uI: 0, uCells: 1, uTw: 0 };
    v.word = [0]; setWord(v.clue, v.word);                  // (makes its vectors here, once; later calls only write)
    v.marks = []; for (let i = 0; i < TOGGLES; i++) v.marks.push(glyphWord('order:' + LOCK + ':' + i)[0]);      // the panel's own glyphs of this lock's toggles
    if (new Set(v.marks).size < TOGGLES) v.marks = v.marks.map((x, i) => GLYPH_NUM0 + (i + 1) % 6);             // (as widgets.js orderGlyphs)
    const face = D._mesh(S.g.quad, S.m.glyph, v.clue, near);
    face.position.set(FACE[0], FACE[1] - 0.002, FACE[2] - 0.016); face.rotation.set(-0.12, Math.PI, 0, 'YXZ'); face.scale.setScalar(0.15);
    // the thread: v.att is WORLD space and shown only near; three lengths of cord laid by one draw
    v.thread = D._flex(3, 8, 4, S.m.sinew, dev.u, v.att);
    v.hand = [new THREE.Vector3(), new THREE.Vector3()]; v.grip = new THREE.Vector3(0, -5.2, -2.2);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3();
    // what it has made: one draw for all pieces (near only); v.at says where each one is (see tray)
    v.salt = D._inst(S.g.demoSalt, S.m.bone, dev.u, PIECES, near);
    v.at = new Float64Array(PIECES); v.fresh = true;
    // eased values live here, all made as fractions (a field first given a whole number is re-made when it gets a fraction)
    v.s = { level: 0.5, spin: 0.01, turn: 0.01, kick: 0.01, pour: 0.01, tide: 0.01, clock: 0.01, breath: 0.01 };
    v.tooth = 0; v.heard = 0;
  },

  // ---- every frame near, every third frame far (f.dt is the time since the last call); not run while broken or growing.
  // Everything eased toward what the server says; nothing made: no literals of objects or arrays, no closures, no strings.
  frame(D, dev, v, f) {
    // `live`: 1 running, 0 switched off or without power; every motor and every light goes by it. `on` is in the tile only
    // once the machine has been stopped: absent means RUNNING, never `st.on ? ...`. And pwK and glowK have a floor of .25:
    // by themselves the wheel would turn, and the glass shine, with no power at all
    const st = dev.st, s = v.s, dt = f.dt, live = st.on !== false ? k01(dev.pw * 5) : 0, jam = k01(st.jam);
    const run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;
    // 1. the state, eased: a level never jumps, a wheel has weight; a jam stops it at once
    s.level += (k01(st.level) - s.level) * (1 - Math.exp(-dt * 0.8));
    s.spin += (k01(st.flow) * run * (1 - jam) - s.spin) * (1 - Math.exp(-dt * (jam > 0.5 ? 14 : 1.2)));
    s.kick *= Math.exp(-dt * 5);
    s.turn += s.spin * 1.6 * dt;
    if (s.turn > TAU) s.turn -= TAU;
    v.wheel.rotation.z = -s.turn + s.kick * 0.3 + jam * run * 0.012 * Math.sin(f.t * 31);                       // (jammed under power it strains)
    v.tooth = Math.floor(s.turn * TEETH / TAU);
    // 2. the water: the level is the clock; somebody pouring stirs it (f.tend: the unit at work here, its chore's phase k)
    const ch = f.tend && f.tend.model ? f.tend.model.chore : null;
    s.pour += ((ch && ch.style === 'pour' && ch.k < 0.75 ? 1 : 0) - s.pour) * (1 - Math.exp(-dt * 3));
    v.water.uLevel = 0.04 + 0.9 * s.level;
    // its current. The shader draws the swirl at uTime * uFlow, and uTime is the clock of the whole game: an EASED uFlow makes the whole glass boil, every
    // frame another picture. So the speed is summed up here, and what is handed over is the sum divided by that very clock
    s.tide += (0.04 * live + 0.3 * s.spin + 0.5 * s.pour) * dt;
    v.water.uFlow = s.tide / Math.max(0.01, f.t % 3600); v.water.uBub = 0.12 + 0.6 * s.pour;
    v.water.uI += glowStep(0.9 * lit - v.water.uI);                                                        // THE LIGHT RULE: every light through glowStep
    // 3. the breath of the hood: slow, shallow without power; held while jammed
    pulseStep(dev, 0.22, f);
    s.breath += ((0.004 + 0.016 * run) * (1 - 0.8 * jam) - s.breath) * (1 - Math.exp(-dt * 1.5));
    v.hoodDv.uPh = dev.ph; v.hoodDv.uAmp = s.breath;
    v.hoodDv.uInner += glowStep(0.4 * lit - v.hoodDv.uInner);
    if (!f.full) return;                                    // (what follows is drawn near only)
    showClue(dev, v, f);
    lay(D, dev, v, f);
    tray(dev, v, f);
  },

  // ---- an event of the server near this device (fx.js has already sounded it: draw only). v is null while it is not built
  onFx(D, dev, v, m) {
    if (v && m.kind === 'hollow_jam') v.s.kick = 1;
  },
};
export default KIND;

// ---- its voice, called each frame while it is one of the three nearest within sound.r: k = 0..1 (distance, power, the
// player's effects volume, the Looks' hum). Nodes made once into dev.snd, all of them in `nodes`: the manager fades and frees.
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'triangle'; o.frequency.value = 41 + dev.seed % 5; lp.type = 'lowpass'; lp.frequency.value = 160;
    o.connect(lp); lp.connect(gain); gain.connect(au.master); o.start();
    dev.snd = { gain, nodes: [o, lp, gain] };
  }
  const run = v ? v.s.spin : 0;
  dev.snd.gain.gain.setTargetAtTime(0.05 * k * run, c.currentTime, 0.25);
  // the escapement: a tick a tooth. The one-shot helpers multiply by the effects volume themselves: give them k without it
  if (v && v.tooth !== v.heard) { v.heard = v.tooth; const e = au.vol.effects; if (e > 0.01) au._burst(1900, 0.03, 0.05 * k / e, 9); }
}

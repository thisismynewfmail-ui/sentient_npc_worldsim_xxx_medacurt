// The Tally Spindle (docs/hollow-kinds/tally.md; WP-D3.2, CLIENT 6.2): the hive's count, grown like a lyre. A spine climbs
// out of the floor at one corner, bends over and ends in a knot; two long ribs climb out of the other corner to the same
// knot; between them hangs a drum of 240 glass vials on a bone spindle, turned a tooth at a time against a comb of bone.
//
// WHAT EACH PART SHOWS: the vials' lights - the census (st.c: well, in want, hurt, asleep, out of reach; the fewest vials
// change when it does); the drum's turning - it counts (still without power, still and straining when st.tg); the tendons
// bound across it - tangled; the script crawling round it - the Cantor has re-sorted the ledger (st.sort) or a vial has gone
// dark (st.dimv); the lectern's five numerals - the shares again, for one who reads them; the hood's breath - it is alive.
import * as THREE from 'three';
import { c01, rawCol, seeded, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone,
  vertebralArch, glyphBand } from './biomech.js';
import { setWord } from './bmat.js';
import { TAU, GLYPH_NUM0 } from './anchors.js';
import { glowStep, pulseStep } from './kinds_common.js';

// ---- the plan of the body (metres; the visitor stands at -z; the count-room's back wall is at z 1.5)
const CZ = 0.42;                                     // the drum's axle
const COLS = 24, ROWS = 10, N = COLS * ROWS;         // 240 vials
const Y0 = 1.26, DY = 0.25, LEAN = 0.14, LOW = 1.09, HIGH = 3.86;             // the lowest vial, the rows' pitch, how far they lean out
const TOP = [0.02, 4.42, CZ];                         // the upper bearing: spine and ribs meet in it
const TRUNK = [[-1.12, -0.02, 1.02], [-1.32, 0.7, 1.08], [-1.36, 1.7, 1.02], [-1.29, 2.8, 0.92], [-1.04, 3.8, 0.76], [-0.5, 4.42, 0.56], [0.16, 4.56, 0.32], [0.56, 4.4, -0.06], [0.66, 4.08, -0.36]];
const RIB = [[1.12, -0.02, 1.0], [1.36, 1.1, 1.0], [1.32, 2.6, 0.9], [0.92, 3.85, 0.68], [0.1, 4.4, 0.5]];
const LIMB = [[1.06, 0.02, 0.86], [1.3, 0.42, 0.42], [1.24, 1.1, -0.04], [1.17, 2.1, -0.16], [1.2, 3.1, 0.02], [0.94, 3.95, 0.3], [0.16, 4.38, 0.44]];
const DESK = [0, 1.2, -0.62];                        // the lectern's face
const TEETH = 12;
const PITCH = TAU / COLS, SPEED = 0.05;              // one column a tooth; the drum's mean pace, rad a second
const NOTCH = PITCH / SPEED;                         // seconds a tooth (5.2)
const SWARM_S = 6, FADE_S = 2, MISS_S = 9;

// the drum swells like a wound spindle: its radius at a height
const rad = (y) => { const f = (y - LOW) / (HIGH - LOW); return 0.6 + 0.24 * Math.sin(Math.PI * (f < 0 ? 0 : f > 1 ? 1 : f)); };

// the vials' colours by palette: [well, in want, hurt, asleep, out of reach] (linear, as every glow here)
const PAL = {
  hive: [[0.16, 1.0, 0.36], [1.0, 0.5, 0.05], [1.0, 0.05, 0.04], [0.46, 0.2, 1.0], [0.012, 0.02, 0.016]],
  ember: [[1.0, 0.72, 0.36], [1.0, 0.34, 0.03], [0.85, 0.02, 0.06], [0.42, 0.16, 0.62], [0.02, 0.014, 0.01]],
  frost: [[0.3, 0.82, 1.0], [1.0, 0.78, 0.36], [1.0, 0.1, 0.22], [0.36, 0.3, 1.0], [0.012, 0.018, 0.024]],
};

// a vial's place on the drum (its own frame): the rows climb a little from column to column, so the whole is one long thread
const vialAt = (c, r) => { const a = (c + 0.5) * PITCH; return [a, Y0 + (r + c / COLS) * DY]; };

function shapes(g) {
  if (g.tallyGlass) return;
  const V = new THREE.Vector3(), E = new THREE.Euler(), Q = new THREE.Quaternion(), S1 = new THREE.Vector3(1, 1, 1);
  g.tallyM = []; g.tallyM.dispose = () => {};                 // (each vial's matrix; the manager disposes what it finds in S.g)
  const one = latheX([[0.03, -0.085], [0.054, -0.01], [0.022, 0.092]], { q: 1, seg: 4 }), glass = [];
  for (let i = 0; i < N; i++) {
    const [a, y] = vialAt(Math.floor(i / ROWS), i % ROWS);
    const m = new THREE.Matrix4().compose(V.set(Math.sin(a) * rad(y), y, Math.cos(a) * rad(y)), Q.setFromEuler(E.set(LEAN, a, 0, 'YXZ')), S1);
    g.tallyM.push(m); glass.push(one.clone().applyMatrix4(m));
  }
  g.tallyGlass = mergeX(glass); for (const x of glass) x.dispose(); one.dispose();
  // the light in a vial: a hot thread, and two crossed ovals of glow round it (a light has no edge, from any side)
  g.tallyDrop = mergeX([new THREE.ConeGeometry(0.019, 0.075, 3, 1, true).translate(0, 0.02, 0), new THREE.ConeGeometry(0.019, 0.04, 3, 1, true).rotateZ(Math.PI).rotateY(Math.PI).translate(0, -0.0375, 0)]);
  const h1 = new THREE.PlaneGeometry(0.24, 0.34), h2 = new THREE.PlaneGeometry(0.24, 0.34).rotateY(Math.PI / 2);
  g.tallyHalo = mergeX([h1, h2]); h1.dispose(); h2.dispose();
  g.tallyHaloFar = new THREE.PlaneGeometry(0.34, 0.34);
  for (const x of [g.tallyDrop, g.tallyHalo, g.tallyHaloFar]) for (const k of ['aT', 'aW', 'aR', 'aK']) if (!x.attributes[k]) x.setAttribute(k, new THREE.Float32BufferAttribute(new Float32Array(x.attributes.position.count), 1));
  // the script: one ribbon of signs wound ten times up the drum
  const rows = [];
  for (let i = 0; i < 10; i++) {
    const b = glyphBand(1, 0.17, { cells: COLS, seg: 24 }), p = b.attributes.position, u = b.attributes.uv, t = b.attributes.aT;
    for (let j = 0; j < p.count; j++) { const y = p.getY(j) + Y0 + (i + t.getX(j)) * DY, w = rad(y) + 0.12; p.setXYZ(j, p.getX(j) * w, y, p.getZ(j) * w); u.setX(j, u.getX(j) + i * 5); }
    rows.push(b);
  }
  g.tallySwarm = mergeX(rows);
  // the sail between spine and rib, hung down behind the whole drum
  g.tallyHood = webbing(TRUNK.slice(1, 6), RIB.slice(0, 5).map((p, i) => (i ? p : [1.3, 0.62, 1.02])), { q: 1, nu: 13, nv: 8, sag: 0.3, sagDir: [0, -0.1, 1], ties: 5, flip: true });
  // the tendons of a tangle: three turns bound aslant round the drum, over the comb
  const tie = (y, dy, s) => { const pts = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * TAU + s, h = y + dy * Math.sin(a + s) + 0.05 * Math.sin(a * 2), w = rad(h) + 0.1 + 0.025 * Math.sin(a * 3 + s); pts.push([Math.sin(a) * w, h, Math.cos(a) * w]); } return pts; };
  const ties = [[1.75, 0.42, 0.4], [2.45, -0.55, 1.7], [3.05, 0.46, 3.1]].map(([y, dy, s], i) => sweep(tie(y, dy, s), (t) => 0.034 + 0.011 * Math.sin(t * 40 + i), { radial: 4, segs: 6, q: 1 }));
  g.tallyTie = mergeX(ties);
}

const KIND = {
  tier: 'fixture', at: [0, 2.2, CZ], far: true, batch: false, seats: [], pose: null,
  demo: { st: { c: [0.55, 0.2, 0.1, 0.1, 0.05], sort: 0, tg: 0, dimv: 0 }, st2: { c: [0.25, 0.3, 0.2, 0.15, 0.1], sort: 1, tg: 0, dimv: 1 }, occ: 0 },
  reads: ['c', 'sort', 'tg', 'dimv'],
  budget: { draws: 10, drawsFar: 4, tris: 14000 },
  view: [2.25, 7.4, 0.1, -0.5, 2.6], detail: [-0.2, 1.75, -0.2, 2.2, -0.6, 0.12], cam: [7, 2.8, -0.15],
  beacons: [[0, 2.2, CZ, 1.6, 'glow']],
  pick: [[-1.45, 0, -0.9, 1.45, 4.7, 1.4]],
  service: { read: ['read', [0, 1.26, -0.66]], service: ['reach_up', [0.1, 2.1, -0.46], 'hook'], collect: ['lift', [1.2, 1.25, -0.1]], _: ['probe', [0.25, 1.4, -0.46], 'wand'] },
  sound: { r: 14, fn: 'tally' },

  parts(q) {
    const far = q < 0.7, qb = far ? q : 0.7, bone = [], chitin = [];
    // the spine: vertebrae on a dark cord, out of a rooted foot, over the drum and down in a hook
    if (far) bone.push(sweep(TRUNK, (t) => 0.17 - 0.1 * t, { radial: 5, segs: 5, q: 1 }));
    else {
      bone.push(vertebralArch(TRUNK, { q: 0.3, pitch: 0.46, scale: (t) => 1.45 - 0.95 * t, vert: { r: 0.12, h: 0.31, proc: 0.13, trans: 0.06 }, back: [-1, 0.3, 0.5] }));
      chitin.push(sweep(TRUNK, (t) => 0.115 - 0.075 * t, { radial: 5, segs: 3, q: 1 }));
    }
    bone.push(rootFlare([-1.12, 0, 1.02], [0, 1, 0], 0.15, { q: far ? q : 0.55, seed: 5, spread: 2.1, h: 0.36, seg: 10, nv: 5 }), rootFlare([1.1, 0, 0.94], [0, 1, 0], 0.13, { q: far ? q : 0.55, seed: 9, spread: 2.3, h: 0.34, seg: 10, nv: 5 }));
    // the two ribs, and the comb of teeth the vials are turned against
    bone.push(ribBand(RIB, 0.085, { q: qb, segs: 5, tip: 0.5, keelSide: 1, up: [1, 0, 0.2] }), ribBand(LIMB, 0.07, { q: qb, segs: 6, tip: 0.5, keelSide: -1, up: [1, 0, -0.6] }));
    if (!far) {
      const L = new THREE.CatmullRomCurve3(LIMB.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
      for (let i = 0; i < TEETH; i++) {
        const f = i / (TEETH - 1), p = L.getPointAt(0.24 + 0.44 * f), dx = p.x, dz = p.z - CZ, d = Math.hypot(dx, dz), y = p.y - 0.1 - 0.04 * Math.sin(i * 2.1), k = (rad(y) + 0.1 + 0.012 * (i % 3)) / d;
        chitin.push(sweep([[p.x, p.y, p.z], [p.x * 0.5 + dx * k * 0.5, p.y + 0.05, CZ + dz * (0.5 + 0.5 * k)], [dx * k, y, CZ + dz * k]], (t) => 0.034 * (1 - t) + 0.005, { radial: 4, nseg: 3, q: 1 }));
      }
      // ribs reach from the spine round behind the drum, and hold the sail
      for (let i = 0; i < 5; i++) {
        const y = 1.15 + i * 0.62, k = 1 - 0.05 * i, w = 0.05 * Math.sin(i * 1.9);
        bone.push(ribBand([[-1.33 * k, y - 0.1, 1.05 - 0.03 * i], [-1.02 * k, y + 0.06, 1.33], [-0.35, y + 0.02 + w, 1.42 - 0.02 * i], [0.34, y - 0.08 + w, 1.38 - 0.02 * i], [0.7 + w, y - 0.22, 1.24]], 0.05, { q: 0.45, segs: 5, tip: 0.3, keelSide: 1, up: [0, 1, 0.2] }));
      }
      chitin.push(tendonWrap(RIB, 0.86, 0.97, 0.075, { q: 0.4, turns: 3 }), tendonWrap(LIMB, 0.04, 0.12, 0.07, { q: 0.4, turns: 3, a0: 1 }), tendonWrap(TRUNK, 0.66, 0.74, 0.1, { q: 0.4, turns: 3, a0: 2 }));
    }
    // the bearings: a knot above that all three grow into; below, a boss of bone on the anchor block, which it holds in its
    // claws (the block is the game's own cube, a metre high)
    bone.push(boneKnot(TOP, 0.18, { q: far ? q : 0.5, seed: 8, sx: 1.25 }));
    bone.push(latheX([[0.42, 0.98], [0.3, 1.02], [0.17, 1.05], [0.05, 1.14]], { q: 1, seg: far ? 7 : 12 }).translate(0, 0, 0.2));
    for (let i = 0; i < 8; i++) {
      if (far && i % 2) continue;
      const a = (i + 0.5) / 8 * TAU, c = Math.cos(a), z = Math.sin(a), m = 0.57 / Math.max(Math.abs(c), Math.abs(z)), x1 = c * m, z1 = z * m, w = 0.03 * Math.sin(i * 2.3);
      bone.push(ribBand([[c * 0.2, 1.05, 0.12 + z * 0.2], [x1 * 0.9, 1.07, z1 * 0.9], [x1 * 1.03, 0.82 + w, z1 * 1.03], [x1 * 1.08 + w, 0.4, z1 * 1.08], [x1 * 1.16, 0.1, z1 * 1.16], [x1 * 1.42 + w, 0.0, z1 * 1.42]], 0.095, { q: 0.45, segs: 5, tip: 0.22, up: [c, 0.2, z] }));
    }
    // the lectern: a neck out of the boss, a hollowed shell of chitin turned up to a reader's eyes, two ribs under its rim
    bone.push(longBone([0, 0.98, -0.5], [DESK[0], DESK[1] - 0.05, DESK[2] + 0.04], { q: far ? q : 0.4, r: 0.05, segs: 3, seed: 6 }));
    const shell = latheX([[0, 0], [0.2, 0.004], [0.27, 0.02], [0.3, 0.05], [0.28, 0.03], [0, -0.055]], { q: far ? 0.5 : 1, seg: 14 }).scale(1.12, 1, 0.62);
    const tilt = new THREE.Matrix4().makeRotationX(-0.62).setPosition(DESK[0], DESK[1], DESK[2]);
    chitin.push(shell.applyMatrix4(tilt));
    // ---- the drum (turned by the frame; its frame's origin is the axle at the floor)
    const drum = [], spin = [];
    spin.push(far ? sweep([[0, 1.0, 0], [0, 4.38, 0]], 0.08, { radial: 5, nseg: 1, q: 1 }) : longBone([0, 1.0, 0], [0, 4.38, 0], { q: 0.45, r: 0.085, knobs: 5, segs: 12, seed: 11 }));
    for (const [y, r] of [[LOW, 0.05], [HIGH, 0.05]]) {
      drum.push(sweep(pathArc([0, y, 0], rad(y), 0, TAU, 24), (t) => r * (1 + 0.28 * Math.cos(t * TAU * COLS)), { closed: true, radial: 3, nseg: far ? 24 : 48, q: 1 }));
      for (let k = 0; k < (far ? 3 : 4); k++) { const a = k / (far ? 3 : 4) * TAU + y, c = Math.cos(a), s = Math.sin(a); spin.push(ribBand([[c * 0.05, y + (y > 3 ? 0.24 : -0.04), s * 0.05], [c * 0.34, y + 0.09, s * 0.34], [c * (rad(y) - 0.02), y, s * (rad(y) - 0.02)]], 0.034, { q: 0.45, segs: 6, tip: 0.55, up: [0, 1, 0] })); }
    }
    for (let i = 0; i < COLS; i += 2) {
      const a = i * PITCH, pts = [];
      for (let j = 0; j <= 4; j++) { const y = LOW + (HIGH - LOW) * j / 4, w = rad(y) + 0.02 * Math.sin(i * 5.1) * Math.sin(j / 4 * Math.PI), b = a + 0.05 * Math.sin(i * 2.7 + j); pts.push([Math.sin(b) * w, y, Math.cos(b) * w]); }
      drum.push(sweep(pts, far ? 0.018 : (t) => 0.017 + 0.012 * Math.cos(t * Math.PI * 5) ** 2, { radial: 3, nseg: far ? 2 : 10, q: 1 }));
    }
    if (!far) {                                             // the cups the vials stand in, each on its thorn to a stave
      const cup = new THREE.ConeGeometry(0.066, 0.13, 4, 1, true).rotateX(Math.PI).translate(0, -0.1, 0);
      const E = new THREE.Euler(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), O = new THREE.Vector3(1, 1, 1), M = new THREE.Matrix4();
      for (let i = 0; i < N; i++) { const [a, y] = vialAt(Math.floor(i / ROWS), i % ROWS); drum.push(cup.clone().applyMatrix4(M.compose(P.set(Math.sin(a) * rad(y), y, Math.cos(a) * rad(y)), Q.setFromEuler(E.set(LEAN, a, 0, 'YXZ')), O))); }
    }
    if (far) return { base: { bone, chitin }, drum: { bone: [...drum, ...spin] } };
    return { base: { bone, chitin }, drum: { chitin: drum, bone: spin } };
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    v.drum = new THREE.Group(); v.drum.position.set(0, 0, CZ); v.grp.add(v.drum);
    D._static(dev, v, 'drum', v.drum);
    const inDrum = D._nearGroup(v, v.drum);
    // the light in each vial (near), its halo (near and far), and the glass over them
    v.dropDv = { uLL: dev.u.uLL, uColor: rawCol(1, 1, 1), uI: 0 };
    v.drops = D._inst(S.g.tallyDrop, S.m.cryst, v.dropDv, N, inDrum, true);
    v.haloDv = { uColor: rawCol(1, 1, 1), uI: 0 };
    v.halos = D._inst(S.g.tallyHalo, S.m.glowSoft, v.haloDv, N, v.drum, true); v.halos.renderOrder = 10;
    D._farGeo(v, v.halos, S.g.tallyHaloFar);
    v.paneDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.08, 0.07), uAlpha: 0.16 };
    D._mesh(S.g.tallyGlass, S.m.glassF, v.paneDv, inDrum).renderOrder = 9;
    const rnd = seeded(dev.seed || 7);
    for (let i = 0; i < N; i++) { v.drops.setMatrixAt(i, S.g.tallyM[i]); v.halos.setMatrixAt(i, S.g.tallyM[i]); }
    v.drops.instanceMatrix.needsUpdate = v.halos.instanceMatrix.needsUpdate = true;
    // which vial shows what: a seeded order, so the colours stand scattered and only what changed is recoloured
    v.order = new Uint8Array(N); v.cls = new Uint8Array(N).fill(4); v.lum = new Float32Array(N); v.now = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) { v.order[i] = i; v.lum[i] = 0.72 + 0.28 * rnd(); }
    for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)), t = v.order[i]; v.order[i] = v.order[j]; v.order[j] = t; }
    v.want = new Int16Array(5); v.have = new Int16Array(5); v.c = new Float32Array(5).fill(-1);
    v.drops.instanceColor.array.fill(0); v.halos.instanceColor.array.fill(0);
    // the script that winds up the drum, and the lectern's numerals
    v.swarmDv = { uColor: dev.u.uGlowC, uI: 0, uCells: COLS, uTw: 0.12, uScroll: 0, uSeed: dev.seed % 17 };
    v.swarm = D._mesh(S.g.tallySwarm, S.m.glyph, v.swarmDv, near); v.swarm.position.set(0, 0, CZ); v.swarm.renderOrder = 11; v.swarm.visible = false;
    if (!S.g.tallyDesk) { const p = new THREE.PlaneGeometry(0.46, 0.115), u = p.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, u.getX(i) * 5); S.g.tallyDesk = p; }
    v.deskDv = { uColor: dev.u.uGlowC, uI: 0, uCells: 5, uTw: 0 };
    v.word = [GLYPH_NUM0, GLYPH_NUM0, GLYPH_NUM0, GLYPH_NUM0, GLYPH_NUM0]; setWord(v.deskDv, v.word);
    const desk = D._mesh(S.g.tallyDesk, S.m.glyph, v.deskDv, near);
    desk.position.set(DESK[0], DESK[1] + 0.02, DESK[2] - 0.008); desk.rotation.set(-Math.PI / 2 + 0.62, Math.PI, 0, 'YXZ'); desk.renderOrder = 11;
    // the hood, which breathes; the tendons, there only when somebody has tangled the drum
    v.hoodDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.13, 0.1), uAlpha: 0.7, uVeinC: rawCol(0.4, 0.12, 0.08), uVein: 0.75, uInnerC: dev.u.uGlowC, uInner: 0, uSeed: dev.seed % 13, uPh: 0, uAmp: 0, uK: 1.4 });
    D._mesh(S.g.tallyHood, S.m.mv('membF', 'BREATHE'), v.hoodDv, near).renderOrder = 8;
    v.tie = D._mesh(S.g.tallyTie, S.m.sinew, dev.u, near); v.tie.position.set(0, 0, CZ); v.tie.visible = false;
    v.s = { step: 0.01, turn: 0.01, base: 0.01, run: 0.01, kick: 0.01, swarm: 0.01, breath: 0.01, miss: 0.01 };
    v.sort = dev.st.sort; v.dimv = dev.st.dimv; v.tg = !!dev.st.tg; v.out = -1; v.tooth = 0; v.heard = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, tg = !!st.tg, run = tg ? 0 : dev.pwK;
    // 1. the drum: an escapement - it falls from one tooth to the next; tangled, it strains and does not move; freed, it jerks
    if (v.tg && !tg) s.kick = 1;
    v.tg = tg;
    s.run += ((run > 0.12 ? run : 0) - s.run) * (1 - Math.exp(-dt * (tg ? 12 : 1.1)));
    s.step += dt / NOTCH * (s.run > 0.02 ? s.run : 0);
    if (s.step >= 1) { s.step -= Math.floor(s.step); v.tooth++; s.base = (s.base + PITCH) % TAU; }
    const e = c01((s.step - 0.45) / 0.55);
    s.kick *= Math.exp(-dt * 2.6);
    v.drum.rotation.y = s.base + PITCH * (0.12 * s.step + 0.88 * e * e * (3 - 2 * e)) - 0.09 * s.kick * Math.sin(f.t * 9) + (tg ? 0.004 * dev.pwK * Math.sin(f.t * 17) * (0.5 + 0.5 * Math.sin(f.t * 0.9)) : 0);
    v.tie.visible = tg;
    // 2. a vial gone dark, a ledger re-sorted: the script climbs the drum for a while
    if (st.dimv !== v.dimv) { v.dimv = st.dimv; if (s.miss < MISS_S - 3) dark(v); }
    if (st.sort !== v.sort) { v.sort = st.sort; s.swarm = SWARM_S; }
    if (s.swarm > 0) s.swarm -= dt;
    if (s.miss > 0) { s.miss -= dt; if (s.miss <= 0) v.out = -1; }
    // 3. the lights
    share(v, st.c);
    paint(dev, v);
    v.dropDv.uI += glowStep(1.6 * dev.glowK - v.dropDv.uI);
    v.haloDv.uI += glowStep(1.3 * dev.glowK - v.haloDv.uI);
    if (!f.full) return;
    const gl = typeof dev.cfg.glyph === 'number' && dev.cfg.glyph >= 0 && dev.cfg.glyph <= 1 ? dev.cfg.glyph : 0.6;
    v.swarmDv.uI += Math.max(-dt * 0.5, Math.min(dt * 0.8, (s.swarm > 0 ? gl * dev.glowK : 0) - v.swarmDv.uI));
    v.swarmDv.uScroll = (v.swarmDv.uScroll + 0.3 * dt) % COLS;
    v.swarm.visible = v.swarmDv.uI > 0.004;
    // the lectern: the five shares as numerals of 0..5; the numerals change in the dark
    let same = true;
    for (let i = 0; i < 5; i++) if (v.word[i] !== GLYPH_NUM0 + num5(v.c[i])) same = false;
    v.deskDv.uI += glowStep((same ? (0.35 + gl) * dev.glowK : 0) - v.deskDv.uI);
    if (!same && v.deskDv.uI < 0.02) { for (let i = 0; i < 5; i++) v.word[i] = GLYPH_NUM0 + num5(v.c[i]); setWord(v.deskDv, v.word); }
    // 4. the hood breathes, slowly; it holds its breath while the drum is bound
    pulseStep(dev, 0.14, f);
    s.breath += ((0.006 + 0.03 * dev.pwK) * (tg ? 0.15 : 1) - s.breath) * (1 - Math.exp(-dt * 1.5));
    v.hoodDv.uPh = dev.ph; v.hoodDv.uAmp = s.breath;
    v.hoodDv.uInner += glowStep(0.2 * dev.glowK - v.hoodDv.uInner);
  },

  // the server's word that a vial went dark (fx.js has sounded it)
  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_missing') dark(v); },
};
export default KIND;

const num5 = (x) => (x <= 0 ? 0 : Math.min(5, Math.max(1, Math.round(x * 5))));

// one lit vial at the front of the drum goes out before the visitor's eyes, and the script swells
function dark(v) {
  const s = v.s, front = ((Math.PI - v.drum.rotation.y) % TAU + TAU) % TAU, col = Math.floor(front / PITCH) % COLS;
  v.out = -1;
  for (let k = 0; k < ROWS && v.out < 0; k++) { const i = col * ROWS + (4 + (k % 2 ? 1 + (k >> 1) : ROWS - (k >> 1))) % ROWS; if (v.cls[i] !== 4) v.out = i; }
  s.miss = MISS_S; s.swarm = Math.max(s.swarm, SWARM_S);
}

// the shares the server sends laid over the 240 vials: how many of each colour, and the fewest vials changed to get there
function share(v, c) {
  let moved = false;
  for (let k = 0; k < 5; k++) { const x = c01(c ? c[k] : k === 4 ? 1 : 0); if (Math.abs(x - v.c[k]) > 1e-4) { v.c[k] = x; moved = true; } }
  if (!moved) return;
  let sum = 0, tot = 0;
  for (let k = 0; k < 5; k++) sum += v.c[k];
  for (let k = 0; k < 4; k++) { v.want[k] = sum > 0 ? Math.round(v.c[k] / sum * N) : 0; if (tot + v.want[k] > N) v.want[k] = N - tot; tot += v.want[k]; }
  v.want[4] = N - tot;
  v.have.fill(0);
  for (let i = 0; i < N; i++) v.have[v.cls[i]]++;
  let to = 0;
  for (let j = 0; j < N; j++) {
    const i = v.order[j], k = v.cls[i];
    if (v.have[k] <= v.want[k]) continue;
    while (to < 5 && v.have[to] >= v.want[to]) to++;
    if (to > 4) break;
    v.have[k]--; v.have[to]++; v.cls[i] = to;
  }
}

// every vial's colour one frame nearer its own (the light rule: at most 0.2 a frame, less for a vial that dies)
function paint(dev, v) {
  const P = PAL[dev.cfg.palette] || PAL.hive, a = v.drops.instanceColor.array, b = v.halos.instanceColor.array, cur = v.now;
  let any = false;
  for (let i = 0; i < N; i++) {
    const out = i === v.out, T = P[out ? 4 : v.cls[i]], L = v.lum[i], cap = out ? 1 / (FADE_S * 60) : 0.06, dimmed = v.cls[i] === 4 || out;
    for (let k = 0; k < 3; k++) {
      const n = i * 3 + k, d = T[k] * (dimmed ? 1 : L) - cur[n];
      if (d < 0.0005 && d > -0.0005) continue;
      cur[n] += d > cap ? cap : d < -cap ? -cap : d;
      a[n] = cur[n] + 0.02; b[n] = cur[n]; any = true;
    }
  }
  if (any) { v.drops.instanceColor.needsUpdate = true; v.halos.instanceColor.needsUpdate = true; }
}

// a glassy tick a tooth, under it the thin ringing of so much glass
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator();
    gain.gain.value = 0; o.type = 'sine'; o.frequency.value = 1318 + dev.seed % 9; o2.type = 'sine'; o2.frequency.value = 1327 + dev.seed % 7;
    o.connect(gain); o2.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, gain] };
  }
  const run = v ? v.s.run : 0;
  dev.snd.gain.gain.setTargetAtTime(0.0035 * k * run, c.currentTime, 0.4);
  if (v && v.tooth !== v.heard) {
    v.heard = v.tooth;
    const e = au.vol.effects;
    if (e > 0.01) { au._burst(3100 + 260 * (v.tooth % 5), 0.05, 0.07 * k / e, 14); au._burst(620, 0.03, 0.05 * k / e, 5); }
  }
}

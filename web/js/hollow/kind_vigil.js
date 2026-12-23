// kind_vigil.js - the Vigil Lantern: one black vertebral stalk grows out of the junction's floor behind her, climbs the niche's
// back and bends over as a hood of amber resin ringed with small lenses. Under it a man-high cylinder of dark green glass, and a
// woman standing in it: a net of fine filaments lies over her sleeves and shoulders and burns with what she feels.
//
// WHAT EACH PART SHOWS: the net, the light behind her and the pool on the floor - st.lt (6 despair .. 14 hope); their wavering -
// st.fl; the mist's colour - calm, hope or fear; the lens ring's small steps - the relay is live; the bead up the stalk - a
// report goes (st.rel 0, the fx hollow_seen); the lids - st.hood; the sleeve - st.shade; the flap - st.perch; the glass's front -
// st.open; the ring on the stalk's knot - the junction's clue; everything still - st.loop.
import * as THREE from 'three';
import { c01, rawCol, setHex, merge, mergeX, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, ribBand, vertebralArch, webbing } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { timingGlow } from './panel_math.js';

// ---- the plan, in metres: x to her right, y up from the anchor cell's floor, z to her back (she faces -z, the corridor)
// her own light on her, in 32nds: the numbers made once, handed on whole (a number worked out for a call is a new heap number)
const GLOW_ON = []; for (let i = 0; i <= 32; i++) GLOW_ON.push(0.35 + 0.55 * i / 32);
GLOW_ON.push(null);
const R = 0.486, FOOT = 0.08, TOP = 2.17, DOOR = Math.PI / 3;           // the glass: its radius, floor, top, half its door's arc
const STALK = [[0.03, 0.0, 0.52], [-0.02, 0.6, 0.53], [0.02, 1.25, 0.54], [0.0, 1.85, 0.53], [-0.02, 2.4, 0.5], [0.0, 2.78, 0.33], [0.01, 2.9, 0.06], [0.0, 2.78, -0.09], [0.0, 2.56, -0.05]];
const CURVE = new THREE.CatmullRomCurve3(STALK.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const on = (t, dx = 0, dy = 0, dz = 0) => { const p = CURVE.getPointAt(t); return [p.x + dx, p.y + dy, p.z + dz]; };
const KNOT = on(0.665), LENS = 12;
const ring = (a, r, y) => [Math.sin(a) * r, y, Math.cos(a) * r];         // (a 0: behind her, PI: the front)
const RIBS = [0, 0.95, -0.95, 1.9, -1.9];                                // the ribs that carry the glass: none across its front

function shapes(g) {
  if (g.vigilShell) return;
  const wall = [[R - 0.002, FOOT], [R - 0.002, 0.5], [R, 1.15], [R - 0.003, 1.78], [R - 0.05, TOP]];
  g.vigilShell = latheX(wall, { seg: 18, a0: Math.PI + DOOR, arc: TAU - 2 * DOOR });
  g.vigilDoor = latheX(wall, { seg: 9, a0: Math.PI - DOOR, arc: 2 * DOOR });
  g.vigilFar = latheX([wall[0], wall[2], wall[4]], { seg: 10 });
  const eyes = [];
  for (let i = 0; i < LENS; i++) eyes.push(new THREE.IcosahedronGeometry(i % 3 ? 0.03 : 0.042, 0).rotateY(i * 1.3).translate(...ring(i / LENS * TAU + 0.13, 0.512, 2.185 + 0.012 * (i % 2))));
  g.vigilEyes = merge(eyes);
}

// the net: strands in her joints' own frames, in her skin pixels - [joint, from, to, how far it bows out]; per side (s: -1 left)
const STRANDS = 22;
const XL = new THREE.Vector3(-1, 0, 0), XR = new THREE.Vector3(1, 0, 0), OUT0 = new THREE.Vector3(), ZERO = new THREE.Vector3();
const NO_UP = new THREE.Vector3(0, 1, 0);
const REST = -0.016, HOOP = -0.045, TIE = 0.05, W0 = 0.0075, W1 = 0.0045;                // (constants: a number worked out and passed would be boxed)

const KIND = {
  tier: 'row', at: [0, 1.1, 0], batch: true, far: true, lod: { full: 40, any: 80, imp: 160 },
  seats: [seat(0, FOOT, 0)], pose: 'vigil',
  standin: { on: 'watch', off: 'doze', night: 'watch', mix: [['endure', 0.3], ['despair', 0.1]] },
  demo: { st: { lt: 11, fl: 0.1, rel: 0, perch: 0, shade: 0, hood: 0, loop: 0, open: 0, gd: 0, clue: 0 },
    st2: { lt: 14, fl: 0.8, rel: 0, perch: 0, shade: 0, hood: 0, loop: 0, open: 0, gd: 0, clue: 0 }, occ: 1 },
  reads: ['lt', 'fl', 'rel', 'perch', 'shade', 'hood', 'loop', 'open', 'gd', 'clue'],
  budget: { draws: 7, drawsFar: 2, tris: 7750 },
  view: [1.42, 4.5, 0.05, 0.45, 2.5], detail: [0.1, 1.75, -0.1, 1.9, 0.75, 0.02], cam: [4, 1.7, -0.14],
  beacons: [[0, 1.2, 0, 1.0, '#bfffd2', (d) => c01((d.st.lt - 2) / 12) * (1 - 0.95 * (d.st.shade ? 1 : 0))]],
  pick: [[-0.5, 0, -0.5, 0.5, 2.7, 0.62]],
  // where a unit's hand works, all of it machine, over her head or at the sill: the crown's rim, its lenses, the foot of the
  // stalk's knot, the gland her spout drinks from.  A job without a row (a round, a hand to her) is only watched
  service: { glass: ['scrape', [0.2, 2.13, -0.5], 'scraper'], repair: ['scrape', [0.2, 2.13, -0.5], 'scraper'], stalk: ['thread', [0.2, 2.13, -0.5]],
    service: ['thread', [0.2, 2.13, -0.5]], water: ['low', [0.42, 0.2, -0.5], 'canister'] },
  sound: { r: 10, fn: 'vigil' },
  ownGlow: true,

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], resin = [], glow = [], k = far ? 0.4 : 0.55;
    // the stalk: a black cord, vertebrae riding on its back, out of a root and into the hood's crown
    chitin.push(sweep(STALK, (t) => 0.088 - 0.022 * t, { radial: far ? 5 : 8, segs: far ? 3 : 7, knot: 0.12, cap: true }));
    if (!far) bone.push(vertebralArch(STALK, { q: 0.45, pitch: 0.4, scale: (t) => 1 - 0.4 * t, vert: { r: 0.085, h: 0.09, proc: 0.12, trans: 0.09 }, back: [0, 0, 1] }));
    bone.push(rootFlare([0.03, 0, 0.5], [0, 1, 0], 0.1, { q: far ? 0.3 : 0.7, seg: 12, nv: 5, seed: 4, spread: 1.9, h: 0.26, roots: 4 }));
    bone.push(boneKnot(KNOT, 0.1, { q: k, seed: 12, sx: 1.2 }));
    // the base: a swollen ring of bone round her feet, a dark plate with the vent's slits, small roots gripping the floor
    bone.push(latheX([[0.455, 0.072], [0.485, 0.082], [0.515, 0.105], [0.55, 0.07]], { seg: far ? 9 : 20 }));
    chitin.push(latheX([[0.51, 0.1], [0.58, 0.09], [0.66, 0.072], [0.73, 0.066], [0.765, 0]], { seg: far ? 9 : 14 }));
    chitin.push(latheX([[0, 0.078], [0.2, 0.08], [0.465, 0.072]], { seg: far ? 7 : 16 }));
    if (!far) for (let i = 0; i < 7; i++) { const a = (i + 0.6) / 7 * TAU, l = 0.72 + 0.05 * (i % 3); bone.push(sweep([ring(a, 0.49, 0.14), ring(a + 0.12, 0.58, 0.1), ring(a + 0.3, l, 0.075), ring(a + 0.42, l + 0.04, 0.0)], (t) => (0.04 - 0.028 * t) * (1 + 0.15 * Math.sin(t * 20)), { radial: 5, segs: 4, cap: true })); }
    // the ribs that hold the glass, fused into the ring below and the crown above, the middle one on the stalk
    RIBS.forEach((a, i) => {
      const p = [ring(a, 0.512, 0.03), ring(a + 0.03, 0.508, 0.6), ring(a - 0.03, 0.51, 1.3), ring(a, 0.5, 1.9), ring(a * 0.96, 0.45, 2.2)];
      if (i || far) bone.push(ribBand(p, 0.036, { q: far ? 0.3 : 0.5, segs: far ? 3 : 7, tip: 0.6, head: 1.5, twist: 0.5, k: 0.7, keelSide: 1, up: ring(a, 1, 0) }));
      if (!far && i) chitin.push(tendonWrap(p, 0.1, 0.18, 0.03, { q: 0.4, turns: 1.5 }));
    });
    // the back between the ribs: a web of black skin, so that she stands before the dark and not before a wall
    if (!far) for (const s of [-1, 1]) {
      const a = [ring(s * 0.12, 0.505, 0.12), ring(s * 0.1, 0.505, 1.1), ring(s * 0.08, 0.485, 2.1)], b = [ring(s * 0.95, 0.505, 0.12), ring(s * 0.95, 0.505, 1.1), ring(s * 0.93, 0.46, 2.1)];
      chitin.push(webbing(a, b, { q: 0.6, nu: 8, nv: 3, sag: 0.03, sagDir: ring(s * 0.5, 1, 0), ties: 2 }));
    }
    // the rest behind her head: a slim black keel standing inside the glass
    chitin.push(sweep([[0, 1.15, 0.45], [0, 1.4, 0.435], [0, 1.75, 0.435], [0, 1.98, 0.45]], (t) => 0.018 + 0.022 * Math.sin(Math.PI * t), { radial: far ? 4 : 7, segs: 5, cap: true }));
    // the hood: a dome of amber held in a cage of black horn, a thick crown under it with a socket for each lens
    const dome = (r, y0) => { const p = []; for (let i = 0; i <= (far ? 3 : 6); i++) { const a = i / (far ? 3 : 6) * Math.PI / 2; p.push([Math.cos(a) * r, y0 + Math.sin(a) * r * 0.72]); } return p.reverse(); };
    resin.push(latheX(dome(0.44, 2.22), { seg: far ? 8 : 15 }));
    chitin.push(latheX([[0.4, 2.13], [0.46, 2.115], [0.495, 2.16], [0.49, 2.22], [0.43, 2.26]], { seg: far ? 9 : 22 }));
    if (!far) bone.push(sweep(pathArc([0, 2.255, 0], 0.452, 0, TAU, 30), (t) => 0.02 + 0.008 * Math.sin(t * TAU * 9), { closed: true, radial: 3, segs: 22, up: [0, 1, 0] }));
    for (let i = 0; i < (far ? 3 : 7); i++) {
      const a = (i + 0.5) / (far ? 3 : 7) * TAU, p = [ring(a, 0.485, 2.2), ring(a + 0.1, 0.4, 2.42), ring(a + 0.16, 0.2, 2.55), [0, 2.585, 0.0]];
      chitin.push(ribBand(p, 0.032, { q: 0.45, segs: 8, tip: 0.5, head: 1.5, keelSide: 1, up: ring(a, 1, 0.6) }));
    }
    if (!far) {
      for (let i = 0; i < LENS; i++) { const a = i / LENS * TAU + 0.13, w = i % 3 ? 1 : 1.4; chitin.push(latheX([[0.024 * w, 0.0], [0.04 * w, 0.008], [0.044 * w, -0.012], [0.05 * w, -0.05]], { seg: 6 }).rotateX(Math.PI / 2).rotateY(a).translate(...ring(a, 0.505, 2.185 + 0.012 * (i % 2)))); }
      // the water spout: outside the glass at her back, through it over her shoulder; and the cell's bulb in the foot of the ring
      chitin.push(sweep([ring(0.8, 0.52, 0.1), ring(0.78, 0.522, 0.8), ring(0.8, 0.52, 1.52), ring(0.95, 0.45, 1.62)], (t) => 0.014 - 0.006 * t, { radial: 5, segs: 6, cap: true }));
      resin.push(boneKnot([-0.26, 0.09, -0.44], 0.06, { q: 0.4, seed: 5 }));
      bone.push(sweep(pathArc([-0.26, 0.085, -0.44], 0.066, 0, TAU, 10), 0.014, { closed: true, radial: 4, segs: 10 }));
      for (let i = -2; i <= 2; i++) glow.push(sweep([[i * 0.055, 0.084, -0.29 + 0.02 * Math.abs(i)], [i * 0.05, 0.084, -0.2]], 0.006, { radial: 3, segs: 1 }));
      glow.push(sweep(pathArc([0, 0.09, 0], 0.4, 0, TAU, 20), 0.004, { closed: true, radial: 3, segs: 14 }), sweep(pathArc([0, 2.142, 0], 0.4, 0, TAU, 20), 0.004, { closed: true, radial: 3, segs: 14 }));
    }
    // ---- what moves
    // the lids over the lenses: petals of horn hung from the crown (the group is drawn down over them)
    const lids = []; for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; lids.push(ribBand([ring(a, 0.5, 0), ring(a + 0.05, 0.508, -0.07), ring(a + 0.03, 0.47, -0.16)], 0.115, { q: far ? 0.3 : 0.45, segs: 12, tip: 0.5, head: 1, k: 0.12, keelSide: 1, up: ring(a, 1, 0) })); }
    // the shade: a sleeve of dark rings let down over the glass
    const pr = []; for (let i = 0; i <= (far ? 8 : 16); i++) pr.push([0.545 + (i % 2 ? 0.024 : 0), -i / (far ? 8 : 16)]);
    // the perch: a lip of horn on two struts, hinged at the stalk
    const perch = [latheX([[0.0, 0.0], [0.13, 0.012], [0.155, 0.0], [0.13, -0.025], [0, -0.03]], { seg: 12 }).scale(1, 1, 0.75).translate(0, 0, -0.16)];
    for (const s of [-1, 1]) perch.push(sweep([[s * 0.07, 0, 0.03], [s * 0.06, -0.04, -0.06], [s * 0.05, -0.02, -0.16]], 0.014, { radial: 4, segs: 5, cap: true }));
    const out = { base: { bone, chitin, resin, glow }, lids: { chitin: lids }, shade: { chitin: [latheX(pr.reverse(), { seg: far ? 9 : 12 })] }, perch: { chitin: perch } };
    if (far) delete out.perch;
    return out;
  },

  build(D, dev, v) {
    const S = D.S, near = D._nearGroup(v, v.grp);
    shapes(S.g);
    // the glass: a fixed shell and the door that slides round it
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.02, 0.12, 0.06), uAlpha: 0.32, uMistC: rawCol(0.69, 1, 0.8), uMist: 0.1 };
    D._mesh(S.g.vigilShell, S.m.glassB, v.glassDv, near).renderOrder = 8;
    v.shell = D._mesh(S.g.vigilShell, S.m.glassF, v.glassDv, v.grp); v.shell.renderOrder = 11;
    D._farGeo(v, v.shell, S.g.vigilFar);
    v.door = D._mesh(S.g.vigilDoor, S.m.glassF, v.glassDv, near); v.door.renderOrder = 11;
    // the lenses, a ring that turns by small steps
    v.eyesDv = { uLL: dev.u.uLL, uColor: rawCol(0.5, 0.9, 0.7), uI: 0.2 };
    v.eyes = D._mesh(S.g.vigilEyes, S.m.cryst, v.eyesDv, near);
    v.lids = new THREE.Group(); v.lids.position.set(0, 2.2, 0); v.grp.add(v.lids); D._static(dev, v, 'lids', v.lids);
    v.shade = new THREE.Group(); v.shade.position.set(0, 2.13, 0); v.grp.add(v.shade); D._static(dev, v, 'shade', v.shade);
    v.perch = new THREE.Group(); v.perch.position.set(0, 0.72, 0.4); near.add(v.perch); D._static(dev, v, 'perch', v.perch);
    // her light: soft sheets in one draw - 0 the pool on the floor, 1 the glow behind her, 2 the hood's underside, 3 the bead on
    // the stalk, 4 the clue's ring, 5 the hood's heart
    v.softDv = { uColor: rawCol(1, 1, 1), uI: 1 };
    v.soft = D._inst(S.g.quad, S.m.glowSoft, v.softDv, 6, v.grp, true); v.soft.renderOrder = 7;
    v.bead = []; for (let i = 0; i <= 16; i++) v.bead.push(CURVE.getPointAt(0.05 + 0.93 * i / 16));
    // (the sheets that stay where they are: laid once; the frame moves the bead and the pool's size)
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
    const lay = (i, p, rx, ry, sx, sy) => v.soft.setMatrixAt(i, M.compose(new THREE.Vector3(...p), Q.setFromEuler(E.set(rx, ry, 0)), new THREE.Vector3(sx, sy, 1)));
    lay(0, [0, 0.03, -0.25], -Math.PI / 2, 0, 2.2, 2.2); lay(1, [0, 1.25, 0.34], 0, 0, 2.1, 3.7); lay(2, [0, 2.12, 0], -Math.PI / 2, 0, 1.0, 1.0);
    lay(3, [0, -5, 0], 0, 0, 0.42, 0.42); lay(4, [KNOT[0], KNOT[1], KNOT[2] - 0.13], 0, 0, 0.34, 0.34); lay(5, [0, 2.4, -0.2], -0.5, 0, 0.8, 0.5);
    v.netDv = { uColor: rawCol(0.69, 1, 0.8), uI: 0 };
    v.net = D._flex(STRANDS, 5, 3, S.m.filament, v.netDv, v.att);
    v.a = new THREE.Vector3(); v.b = new THREE.Vector3(); v.o = new THREE.Vector3(); v.pole = []; v.loc = new Float32Array(STRANDS * 6); v.tag = new Uint8Array(STRANDS * 3); v.of = null;
    for (let i = 0; i < 4; i++) v.pole.push(D._toWorld(dev, new THREE.Vector3((i & 1 ? 1 : -1) * (i < 2 ? 0.3 : 0.38), 2.13, i < 2 ? 0.22 : -0.12)));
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
    if (Math.abs(s.open - s.openAt) > 5e-4) { s.openAt = s.open; v.door.rotation.y = s.open * 1.9; }            // (a turn is written only when it moves)
    v.shade.visible = s.shade > 0.015; v.shade.scale.y = 0.05 + 1.98 * s.shade;
    v.lids.scale.y = 0.18 + 0.82 * s.hood; v.lids.visible = f.full && s.hood > 0.02;       // (a hand long: not seen past 40 m)
    v.eyes.visible = s.hood < 0.9;
    v.door.visible = v.shell.visible = s.shade < 0.97;
    // the lens ring: four degrees every three seconds while the hall is watched
    if (live && !still && !shut && st.rel !== 2 && st.lt > 0) s.step += dt;
    if (s.step > 3) { s.step -= 3; v.steps++; }
    s.turn += (v.steps * 0.0698 - s.turn) * (1 - Math.exp(-dt * 9));
    if (Math.abs(s.turn - s.turnAt) > 5e-4) { s.turnAt = s.turn; v.eyes.rotation.y = s.turn; }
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
    if (Math.abs(s.perch - s.perchAt) > 5e-4) { s.perchAt = s.perch; v.perch.rotation.x = -1.45 * (1 - s.perch); }
  },

  hx(D, dev, v, i, out, f) {
    const s = v.s;
    out.perch = s.perch; out.duck = s.duck; out.away = dev.seed & 1 ? 1 : -1; out.ip = s.hope;
    if (!out.gz) out.gz = [0, 0];
    out.gz[0] = 0.8 * s.gd;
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

// her strands: along each arm from the collar over the shoulder's cap to the elbow and the wrist, two ties across the upper arm,
// one across the forearm; and four threads from her shoulders up to the hood. Where each begins and ends in its joint's frame is
// worked out once a person (cut); laceNet only carries the numbers into the world: nothing is made, no number passed on
function cut(m, v) {
  const B = m.B, aw = B.armW / 2 + 0.55, ad = (B.armD || B.armW) / 2 + 0.5, UA = B.upperArm, LA = B.lowerArm, P = v.loc, T = v.tag;
  v.of = m;
  for (let q = 0; q < 2; q++) {
    const s = q ? 1 : -1, x = s * aw, y = s * aw * 0.8, i0 = q * 9;
    const rows = [[0, x * 0.2, 1.1, -ad * 0.7, 0, x, -UA * 0.5, -ad * 0.35, 0], [0, x * 0.2, 1.1, ad * 0.7, 0, x, -UA * 0.5, ad * 0.35, 0],
      [0, x, -UA * 0.5, -ad * 0.35, 1, x, -0.6, ad * 0.5, 0], [0, x, -UA * 0.5, ad * 0.35, 1, x, -0.6, -ad * 0.5, 0],
      [0, y, -UA * 0.25, -ad, 0, y, -UA * 0.25, ad, 1], [0, y, -UA * 0.72, -ad, 0, y, -UA * 0.72, ad, 1],
      [1, x, -0.6, ad * 0.5, 1, x, -LA + 1.4, -ad * 0.2, 0], [1, x, -0.6, -ad * 0.5, 1, x, -LA + 1.4, ad * 0.2, 0], [1, y, -LA * 0.5, -ad, 1, y, -LA * 0.5, ad, 1]];
    rows.forEach((r, i) => { P.set([r[1], r[2], r[3], r[5], r[6], r[7]], (i0 + i) * 6); T[(i0 + i) * 3] = r[0]; T[(i0 + i) * 3 + 1] = r[4]; T[(i0 + i) * 3 + 2] = r[8]; });
    for (let r = 0; r < 2; r++) P.set([x * 0.4, 1.0, (r ? -1 : 1) * ad * 0.6], (18 + r * 2 + q) * 6);
  }
}
function laceNet(m, v, N) {
  if (v.of !== m) cut(m, v);
  const P = v.loc, T = v.tag, a = v.a, b = v.b;
  for (let i = 0; i < 18; i++) {
    const right = i > 8, sh = right ? m.j.shoulderR : m.j.shoulderL, el = right ? m.j.elbowR : m.j.elbowL, o = i * 6;
    if (i === 0 || i === 9) { sh.localToWorld(OUT0.copy(ZERO)); sh.localToWorld(v.o.copy(right ? XR : XL)); v.o.sub(OUT0).normalize(); }      // (outward from this arm)
    a.fromArray(P, o); b.fromArray(P, o + 3);
    (T[i * 3] ? el : sh).localToWorld(a); (T[i * 3 + 1] ? el : sh).localToWorld(b);
    if (T[i * 3 + 2]) N.set(i, a, b, HOOP, W0, v.o); else N.set(i, a, b, REST, W0, v.o);
  }
  for (let i = 0; i < 4; i++) {
    a.fromArray(P, (18 + i) * 6); (i & 1 ? m.j.shoulderR : m.j.shoulderL).localToWorld(a);
    N.set(18 + i, a, v.pole[i], TIE, W1, NO_UP);
  }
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
  v.netDv.uI += glowStep((0.25 + 0.55 * k) * 3.4 * on1 * sh - v.netDv.uI);
  v.gdv.uI += glowStep((0.18 * s.live * dev.glowK + 0.5 * on1) - v.gdv.uI);
  v.eyesDv.uI += glowStep((st.rel === 2 || shut ? 0.03 : st.rel === 1 ? 0.15 : 0.3 + 0.5 * k * lit + 1.1 * s.ripple) * s.live - v.eyesDv.uI);
  s.pool += glowStep((0.5 + 0.9 * k) * on1 * sh - s.pool);
  s.back += glowStep((0.9 + 1.5 * k) * on1 * sh - s.back);
  s.roof += glowStep(((0.6 + 0.9 * k) * on1 + 0.9 * s.ripple * s.live) * sh - s.roof);
  s.heart += glowStep((0.15 + 0.4 * k) * on1 - s.heart);
  pulseStep(dev, 0.3 * s.live, f);
  // the bead: every eight seconds while the relay sends, at once when a sighting goes
  if (s.run < 0) { if (s.live && st.rel === 0 && !still && !shut && st.lt > 0) { s.wait -= dt; if (s.wait <= 0) { s.wait = 8; s.run = 0; } } } else { s.run += dt / 2.4; if (s.run > 1) s.run = -0.01; }
  s.bead += glowStep((s.run >= 0 ? 0.9 * Math.min(1, s.run * 8, (1 - s.run) * 8) * s.live : 0) - s.bead);
  const arr = v.soft.instanceMatrix.array, i0 = Math.min(15, Math.floor(Math.max(0, s.run) * 16)), fr = Math.max(0, s.run) * 16 - i0, p0 = v.bead[i0], p1 = v.bead[i0 + 1];
  arr[48 + 12] = p0.x + (p1.x - p0.x) * fr; arr[48 + 13] = p0.y + (p1.y - p0.y) * fr; arr[48 + 14] = p0.z + (p1.z - p0.z) * fr - 0.08;
  const size = 2 * (0.6 + k); arr[0] = size; arr[6] = -size;                        // (the pool: laid flat, so its second column is -z)
  // the junction's clue: the ring breathes on the server's time, dimmest where the frame is loose
  const cl = st.clue && typeof st.clue === 'object' ? st.clue.loop : null;
  if (typeof cl === 'number') {
    const P = D.hub && D.hub.panel, T = P && P.rtOff !== null && P.rtNow ? P.rtNow() : f.t;
    s.clue += glowStep((still ? 0.3 : 0.5 * timingGlow(T, cl)) * s.live - s.clue);
  } else s.clue += glowStep(-s.clue);
  const col = v.soft.instanceColor.array;
  for (let i = 0; i < 6; i++) {
    const g = i === 0 ? s.pool : i === 1 ? s.back : i === 2 ? s.roof : i === 3 ? s.bead : i === 4 ? s.clue : s.heart, j = i * 3;
    if (i === 5) { col[j] = g; col[j + 1] = g * 0.55; col[j + 2] = g * 0.18; } else { col[j] = c.r * g; col[j + 1] = c.g * g; col[j + 2] = c.b * g; }
  }
  v.soft.instanceMatrix.needsUpdate = true; v.soft.instanceColor.needsUpdate = true;
}
export default KIND;

// ---- its voice: a faint ring of glass when her light rises or falls, a dry click at each step of the lenses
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

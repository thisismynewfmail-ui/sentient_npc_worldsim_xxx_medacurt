// kind_murmur.js - the Murmur Conduit: it CARRIES a voice. One woman speaks; three decks hear her through the walls.
//
// One grown thing, seat to wall: a crook of vertebrae rooted at her left climbs, leans over her and holds a pointed hood of
// ribs and membrane by its tip. Behind her a dark plate, gripped by ribs that come round from the crook; under her the
// plinth the seat grew into. Before her, a little to her left and lower than her mouth, the bell of a bone horn: its
// throat runs away to the crook, up it in a ringed pipe, and at the crown parts into three speaking-veins, one a deck.
//
// WHAT EACH PART SHOWS (a part that shows nothing is not drawn): the light running from the bell up the rings into the veins -
// a phrase of hers (st.ph); its colour - whose words they are (st.hope: violet the hive's, gold her own); a dark vein - cut
// (st.cut, a bit a deck); the script crawling along the inside of the hood's lip - what the hive wants said: it moves while
// she reads it, stands when she is silent and pales when she leaves it; the hood - lifted when the player lifts it (hold.cw).
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, FLAT, rootFlare, boneKnot, tendonWrap, boneClamp, webbing, ribBand, longBone,
  spineColumn, conduit, collarAt, cableBundle, horn, knuckles, plateX } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { SEAT, GRIP } from './pose_murmur.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z to her back (she faces -z). The
// alcove: the wall 0.5 m behind her and 0.5 m to her right, an empty cell at her left, 3 m high
const SX = SEAT.x, SY = SEAT.y, SZ = SEAT.z;
const CROOK = [[-1.0, -0.02, 0.06], [-1.1, 0.5, 0.2], [-1.12, 1.15, 0.33], [-1.04, 1.8, 0.33], [-0.84, 2.34, 0.26], [-0.46, 2.62, 0.13], [-0.1, 2.56, 0.0]];
const CROWN = [-1.02, 2.3, 0.2];                                    // where the pipe parts into the three veins
const PIPE = [[-0.2, 1.33, -0.8], [-0.3, 1.27, -0.98], [-0.52, 1.17, -1.1], [-0.82, 1.14, -0.98], [-1.04, 1.24, -0.62], [-1.14, 1.5, -0.24], [-1.2, 1.86, 0.02],
  [-1.16, 2.12, 0.14], CROWN];                                      // the horn from its lip to the crown
const LIP = 0.15, NECK = 0.036, BELL = 0.4;                         // the bell's radius, the neck's; how far of the way the horn flares
const HINGE = { y: 1.44, z: 0.06, x: 0.46 };                        // the hood's ribs spring from here, on both sides of her shoulders
const HOOD_AT = [SX, 2.42, 0.06];                                   // the hood hangs from the crook's tip here (it lifts about this point)
// the hood's ribs: the fan's angle from straight back, its reach, the ogive's point, half-width of the band
const FAN = [[0.16, 0.36, 0.0, 0.02], [0.66, 0.5, 0.03, 0.022], [1.14, 0.68, 0.06, 0.024], [1.6, 0.8, 0.1, 0.027], [2.02, 0.84, 0.15, 0.036]];
const V_TIPS = [[[-1.2, 2.14, 0.32], [-1.36, 1.82, 0.5]], [[-1.14, 2.5, 0.3], [-1.3, 2.62, 0.52]], [[-0.86, 2.56, 0.36], [-0.6, 2.86, 0.52]]];   // deck 1, 2, 3
const VIOLET = '#b69cff', GOLD = '#ffd28a';

const curve = (pts) => new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const CC = curve(CROOK), CP = curve(PIPE), PLEN = CP.getLength();
const at = (c, t) => { const p = c.getPointAt(t); return [p.x, p.y, p.z]; };
const part = (c, a, b, n) => { const out = []; for (let i = 0; i <= n; i++) out.push(at(c, a + (b - a) * i / n)); return out; };
const pipeR = (t) => (t < BELL ? NECK + (LIP - NECK) * Math.pow(1 - t / BELL, 2.6) : NECK + 0.012 * Math.sin((t - BELL) / (1 - BELL) * Math.PI));

// one rib of the hood: from hinge over her to hinge, a pointed arch in its own tilted plane
function hoodRib([ang, h, ogive], k = 1, a0 = 0, a1 = Math.PI, n = 12) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const a = a0 + (a1 - a0) * i / n, s = Math.sin(a), c = Math.cos(a);
    const r = (h * Math.pow(s, 0.8) + ogive * Math.pow(s, 14)) * k;
    out.push([SX - c * HINGE.x * k * (1 + 0.1 * s), HINGE.y + Math.sin(ang) * r, HINGE.z + Math.cos(ang) * r]);
  }
  return out;
}
const local = (g) => g.translate(-HOOD_AT[0], -HOOD_AT[1], -HOOD_AT[2]);

// a lathe turned into a rounded square (the plinth has to cover the anchor's square block)
function squared(profile, o) {
  const g = latheX(profile, o), P = g.attributes.position;
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), z = P.getZ(i), r = Math.hypot(x, z);
    if (r < 1e-5) continue;
    const c = Math.abs(x / r), s = Math.abs(z / r), k = Math.pow(Math.pow(c, 5) + Math.pow(s, 5), -0.2);
    P.setX(i, x * k); P.setZ(i, z * k);
  }
  g.computeVertexNormals();
  return g;
}

// ---- what a shader animates (made once for the kind: D.S.g)
// the light of a voice: the bell's inner throat, a ring in every seam of the pipe, the cores of the veins that are whole;
// aT is the way from the bell in metres, so one front (uFront) runs through all of it. One geometry a set of cut veins
const RINGS = 17;
function voiceGeo(cut) {
  const list = [];
  const throat = sweep(part(CP, 0.012, 0.2, 6), (t) => pipeR(0.012 + 0.188 * t) * 0.93, { radial: 14, segs: 1, ts: [0, 0.12, 0.3, 0.55, 1] });
  const T = throat.attributes.aT; for (let i = 0; i < T.count; i++) T.setX(i, 0.012 + T.getX(i) * 0.188 * PLEN);
  list.push(throat);
  for (let i = 0; i < RINGS; i++) {
    const t = 0.22 + 0.76 * i / (RINGS - 1), d = 0.0042;
    const g = sweep([at(CP, t - d), at(CP, t), at(CP, t + d)], pipeR(t) + 0.0125, { radial: 9, ts: [0, 1] });
    const a = g.attributes.aT; for (let k = 0; k < a.count; k++) a.setX(k, t * PLEN);
    list.push(g);
  }
  for (let d = 0; d < 3; d++) {
    if (cut >> d & 1) continue;
    const path = [CROWN, ...V_TIPS[d]], len = curve(path).getLength();
    const g = sweep(path, 0.021, { radial: 6, nseg: 9 }), a = g.attributes.aT;
    for (let k = 0; k < a.count; k++) a.setX(k, PLEN + a.getX(k) * len);
    list.push(g);
  }
  return mergeX(list);
}
// the script on the inside of the hood's lip: a band of the hive's glyphs, read from below (u counts cells)
const CELLS = 22;
function scriptGeo() {
  const f = FAN[4], g0 = [f[0] - 0.05, f[1], f[2]], g1 = [f[0] - 0.17, f[1], f[2]], a0 = 0.62, a1 = Math.PI - 0.62, n = 30;
  const A = hoodRib(g0, 0.955, a0, a1, n), B = hoodRib(g1, 0.945, a0, a1, n), pos = [], uv = [], nor = [], idx = [];
  for (let i = 0; i <= n; i++) {
    pos.push(...A[i], ...B[i]); uv.push(i / n * CELLS, 1, i / n * CELLS, 0);
    for (let k = 0; k < 2; k++) nor.push(0, -1, 0);
    if (i < n) { const v = i * 2; idx.push(v, v + 1, v + 2, v + 2, v + 1, v + 3); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  return local(g);
}
function shapes(g) {
  if (g.murWeb) return;
  const web = (q) => local(mergeX([0, 1, 2, 3].map((i) => webbing(hoodRib(FAN[i]), hoodRib(FAN[i + 1]), { q, nu: 20, nv: 5, sag: 0.035, sagDir: [0, 0.4, 1], ties: 4, aK: i }))));
  g.murWeb = web(1); g.murWebFar = web(0.45);
  for (let m = 0; m < 8; m++) g['murVoice' + m] = voiceGeo(m);
  g.murScript = scriptGeo();
  g.murCuff = mergeX([sweep([[0, -0.5, 0], [0, 0.5, 0]], (t) => 1 + 0.1 * Math.cos(t * TAU), { radial: 12, ts: [0, 0.2, 0.5, 0.8, 1] }),
    ...[0, 1, 2, 3, 4].map((i) => { const a = 0.4 + i * 1.18, c = Math.cos(a), s = Math.sin(a); return ribBand([[c * 1.06, -0.75, s * 1.06], [c * 1.22, 0, s * 1.22], [c * 1.04, 0.8, s * 1.04]], 0.2, { q: 0.45, segs: 3, tip: 0.5, up: [c, 0, s] }); })]);
}

const KIND = {
  tier: 'standard', at: [0, 1.1, -0.2], far: true, batch: true,
  seats: [seat(SX, SY, SZ)], pose: 'murmur',
  standin: { on: 'speak', off: 'silence', night: 'doze', mix: [['silence', 0.2]] },
  demo: { st: { on: 1, ph: 3, hope: 0.1, cut: 0 }, st2: { on: 1, ph: 9, hope: 0.8, cut: 1 }, occ: 1 },
  reads: ['ph', 'hope', 'cut'],
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.35, 4.3, 0.06, 0.62, 2.5], detail: [-0.35, 1.35, -0.5, 1.75, 0.75, 0.1], cam: [4.2, 1.7, -0.12],
  beacons: [[PIPE[0][0], PIPE[0][1], PIPE[0][2], 0.45, VIOLET, (d) => 0.7 * d.glowK], [CROWN[0], CROWN[1], CROWN[2], 0.55, VIOLET, (d) => 0.5 * d.glowK]],
  pick: [[-1.4, 0, -1.2, 0.5, 2.9, 0.5]],
  // a unit's hands: on the pipe's collar and the crown (her side of the machine is never theirs)
  service: { service: ['probe', [-1.04, 1.24, -0.7], 'wand'], _: ['probe', [-1.04, 1.24, -0.7], 'wand'] },
  sound: { r: 12, fn: 'murmur' },

  parts(q) {
    const far = q < 0.7, m = far ? 0.45 : 0.75, bone = [], chitin = [], sinew = [], hood = [];
    // the crook: vertebrae on a dark cord, thinning to its tip; roots over the floor; a limb of the same root under the seat
    if (far) bone.push(sweep(CROOK, (t) => 0.1 - 0.045 * t, { radial: 5, segs: 7 }));
    else {
      const sp = spineColumn(CROOK, { q: 0.5, pitch: 0.19, scale: (t) => 1.18 - 0.55 * t, vert: { r: 0.082, proc: 0.16, trans: 0.075 }, back: [-0.35, 0, 1], seed: 3 });
      bone.push(sp.bone); chitin.push(sp.discs); if (sp.ligament) sinew.push(sp.ligament);
    }
    chitin.push(rootFlare([-1.0, 0, 0.06], [0, 1, 0], 0.12, { q: m, seed: 11, spread: 2.4, h: 0.36, roots: 6 }));
    chitin.push(sweep([[-1.06, 0.34, 0.14], [-0.8, 0.3, 0.16], [-0.52, 0.36, 0.08], [-0.24, 0.4, 0.02]], (t) => 0.12 + 0.07 * t, { q: m, radial: 8, segs: 9, profile: FLAT(1.3) }));
    // the plinth: bands of carapace over the anchor's block, four ribs at its corners rooted in the floor, the seat's pad
    const prof = [[0.4, 0], [0.385, 0.05], [0.35, 0.09], [0.372, 0.2], [0.348, 0.215], [0.366, 0.33], [0.346, 0.345], [0.362, 0.46], [0.344, 0.475], [0.36, 0.585], [0.375, 0.61], [0.36, 0.626]];
    chitin.push(squared(prof, { seg: far ? 12 : 24, q: 1 }));
    sinew.push(squared([[0.352, 0.618], [0.345, 0.634], [0.3, 0.6385], [0.15, 0.6395], [0, 0.64]], { seg: far ? 8 : 24, q: 1 }));
    for (const [sx, sz, k] of [[-1, -1, 1], [1, -1, 0.93], [1, 1, 1.02], [-1, 1, 0.97]]) {
      const e = 0.322;
      bone.push(ribBand([[sx * (e + 0.13) * k, 0.0, sz * (e + 0.09)], [sx * (e + 0.03), 0.16, sz * (e + 0.03)], [sx * (e + 0.028), 0.42, sz * (e + 0.03)], [sx * e * 0.98, 0.632, sz * e * 0.98]],
        0.036, { q: m, segs: 9, radial: 6, tip: 0.55, up: [sx, 0, sz] }));
    }
    // the rail under her feet, on two short bones out of the plinth
    const ry = SY - 0.3;
    bone.push(longBone([SX - 0.3, ry - 0.012, SZ - 0.44], [SX + 0.3, ry - 0.02, SZ - 0.42], { q: m, r: 0.026, ends: 1.5, seed: 4 }));
    for (const s of [-1, 1]) chitin.push(sweep([[SX + s * 0.18, ry - 0.12, -0.3], [SX + s * 0.2, ry - 0.09, -0.4], [SX + s * 0.21, ry - 0.02, SZ - 0.42]], (t) => 0.036 - 0.012 * t, { q: m, radial: 6, segs: 10 }));
    // the plate at her back, calm and dark, scooped; ribs from the crook grip it, three of three lengths, one mended
    const back = plateX(0.62, 0.86, { q: far ? 0.45 : 0.6, th: 0.03, seams: [0, 3], dome: -0.02 });
    back.plate.rotateY(Math.PI).rotateX(-0.07).translate(SX, 1.5, 0.42); chitin.push(back.plate); if (back.studs) back.studs.dispose();
    const RB = [[0.36, 1.12, 0.37, 0.036], [0.5, 1.44, 0.3, 0.032], [0.64, 1.8, 0.36, 0.034]];
    RB.forEach(([t, y, x, w], i) => {
      const a = at(CC, t), path = [a, [-0.74, (a[1] + y) / 2 + 0.05, 0.45], [SX - 0.1, y + 0.03, 0.475], [SX + x, y - 0.02, 0.43], [SX + x + 0.07, y - 0.08, 0.32]];
      bone.push(ribBand(path, w, { q: m, segs: 9, radial: 6, tip: 0.35, up: [0, 1, 0] }), boneKnot(a, 0.075, { q: far ? 0.3 : 0.5, seed: 30 + i }));
      if (i === 1 && !far) sinew.push(tendonWrap(path, 0.32, 0.42, w * 0.9, { q: 0.5, turns: 3 }));
    });
    // the arms: grown out of the plate's edges, ending under her palms
    for (const s of [-1, 1]) {
      const x = SX + s * GRIP.x, y = SY + GRIP.y - 0.058, z = SZ + GRIP.z;
      const path = [[SX + s * 0.36, y - 0.16, 0.42], [SX + s * 0.43, y - 0.06, 0.26], [SX + s * 0.4, y - 0.03, 0.0], [x + s * 0.02, y, z + 0.06], [x, y - 0.004, z - 0.07]];
      chitin.push(sweep(path, (t) => 0.046 - 0.01 * t, { q: m, radial: 8, segs: 14, profile: FLAT(0.62), cap: true }));
      if (!far) bone.push(knuckles([[x - s * 0.045, y + 0.004, z - 0.09], [x + s * 0.05, y + 0.004, z - 0.09]], { r: 0.017, q: 0.5, seed: 7 + s }));
      bone.push(ribBand([[SX + s * 0.44, y - 0.09, 0.26], [SX + s * 0.4, y - 0.26, 0.1], [SX + s * 0.36, 0.64, -0.12]], 0.024, { q: m, segs: 9, radial: 5, tip: 0.6 }));
    }
    // the horn: bone, its lip knuckled; past the bell a ringed pipe climbing the crook, braced to it, collared at the crown
    bone.push(horn(part(CP, BELL, 0, 12), { r0: NECK, r1: LIP, flare: 2.6, q: far ? 0.45 : 1, radial: 16 }));
    if (!far) bone.push(knuckles(Array.from({ length: 15 }, (_, i) => {
      const F = CP.getTangentAt(0), a = i / 14 * TAU * 0.86 + 1.9, u = new THREE.Vector3(0, 1, 0).cross(F).normalize(), w = F.clone().cross(u), r = LIP * 1.05;
      const p = CP.getPointAt(0.004).addScaledVector(u, Math.cos(a) * r).addScaledVector(w, Math.sin(a) * r); return [p.x, p.y, p.z];
    }), { r: 0.012, q: 0.45, pitch: 0.05, out: [0, 0.3, 1], seed: 5 }));
    const run = part(CP, BELL - 0.02, 1, 12), pipe = conduit(run, 0.047, { q: far ? 0.3 : 0.55, ribs: 7, collarEvery: far ? 9 : 0.5, flare: [0, 0.5], spines: 2, seed: 9 });
    chitin.push(pipe.sheath); if (pipe.collars) bone.push(pipe.collars);
    if (!far) {
      bone.push(boneClamp(PIPE, 0.6, 0.055, { q: 0.45, to: at(CC, 0.42) }), boneClamp(PIPE, 0.8, 0.055, { q: 0.45, to: at(CC, 0.6) }));
      sinew.push(cableBundle([[-1.0, 0.1, 0.0], [-0.98, 0.6, -0.18], [-1.06, 1.05, -0.32], [-1.1, 1.38, -0.4]], { q: 0.45, n: 3, r: 0.03, bindEvery: 0.35, clampEvery: 0 }).strands);
    }
    bone.push(boneKnot(CROWN, 0.1, { q: far ? 0.45 : 0.75, seed: 14 }), boneKnot(at(CC, 0.985), 0.07, { q: far ? 0.45 : 0.6, seed: 17 }));
    // the three veins' cages: collars and two cords round the light, rooted in the wall
    V_TIPS.forEach((tip, d) => {
      const path = [CROWN, ...tip], end = tip[1];
      if (!far) for (let i = 0; i < 4; i++) bone.push(collarAt(path, 0.2 + 0.19 * i, 0.03, { q: 0.45, spines: 2, aK: d, w: 0.02 }));
      for (let k = 0; k < (far ? 1 : 2); k++) sinew.push(sweep(path, 0.008, { q: m, radial: 4, segs: 9 }).translate(0.027 * (k ? 1 : -1), 0.012, -0.016));
      const n = d === 2 ? [0, -0.5, -1] : [0.3, 0, -1];
      chitin.push(rootFlare(end, n, 0.035, { q: far ? 0.3 : 0.5, seed: 40 + d, h: 0.1, spread: 2.6 }));
    });
    // ---- the hood (it lifts: a part of its own): five ribs, no two alike, the front one a lip of bone; the fourth is mended
    FAN.forEach((f, i) => {
      const path = hoodRib(f, 1, 0, Math.PI, far ? 7 : 12);
      hood.push(ribBand(path, f[3], { q: m, segs: far ? 6 : 11, radial: 6, tip: 0.8, head: 1.1, up: [0, Math.sin(f[0] - 1.57), Math.cos(f[0] - 1.57)], aK: i }));
      if (i === 3 && !far) hood.push(boneClamp(path, 0.36, 0.027, { q: 0.45 }));
    });
    for (const s of [-1, 1]) hood.push(boneKnot([SX + s * HINGE.x, HINGE.y, HINGE.z], 0.062, { q: far ? 0.45 : 0.75, seed: 50 + s }));
    // (the keel over the crown: the ribs' points bound together, up to the crook's tip)
    const keel = FAN.map((f) => { const p = hoodRib(f, 1.0, Math.PI / 2, Math.PI / 2 + 0.01, 1)[0]; return [p[0], p[1] + 0.014, p[2]]; });
    hood.push(ribBand([[SX, HINGE.y - 0.02, 0.43], ...keel], 0.028, { q: m, segs: 11, radial: 6, tip: 0.7, up: [1, 0, 0] }), longBone(keel[3], HOOD_AT, { q: far ? 0.3 : 0.6, r: 0.026, seed: 8 }));
    for (const g of hood) local(g);
    return { base: { bone, chitin, sinew }, hood: { bone: hood } };
  },

  build(D, dev, v) {
    const S = D.S;
    shapes(S.g);
    v.hood = new THREE.Group(); v.hood.position.set(HOOD_AT[0], HOOD_AT[1], HOOD_AT[2]); v.grp.add(v.hood);
    D._static(dev, v, 'hood', v.hood);
    v.voiceC = new THREE.Color(); v.warmC = new THREE.Color(); v.col = new THREE.Color();
    setHex(v.voiceC, dev.cfg && dev.cfg.vein, VIOLET); setHex(v.warmC, dev.cfg && dev.cfg.warm, GOLD); v.col.copy(v.voiceC); v.cv = v.cw = null;
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.17, 0.13, 0.17), uAlpha: 0.86, uVeinC: rawCol(0.34, 0.16, 0.34), uVein: 0.7, uInnerC: v.col, uInner: 0, uSeed: dev.seed % 11, uPh: 0, uAmp: 0, uK: 2 });
    const wm = D._mesh(S.g.murWeb, S.m.mv('membF', 'BREATHE'), v.webDv, v.hood);
    wm.renderOrder = 9; D._farGeo(v, wm, S.g.murWebFar);
    const wb = D._mesh(S.g.murWeb, S.m.mv('membB', 'BREATHE'), v.webDv, D._nearGroup(v, v.hood)); wb.renderOrder = 8;
    // the voice's light: which veins are in it goes by the cut bits
    v.lightDv = { uColor: v.col, uI: 0, uSpeed: 0.35, uSpacing: 1.6, uWidth: 0.3, uAmp: 0.25, uFront: -9, uFrontW: 0.32, uInner: 0, uTyped: 0 };
    v.cut = c01(dev.st.cut / 7) * 7 | 0;
    v.light = D._mesh(S.g['murVoice' + v.cut], S.m.vein, v.lightDv, v.grp); v.light.renderOrder = 10;
    v.scriptDv = { uColor: v.col, uI: 0, uScroll: 0, uCells: CELLS, uTw: 0.08, uSeed: dev.seed % 17, uWordN: 0 };
    D._mesh(S.g.murScript, S.m.glyph, v.scriptDv, D._nearGroup(v, v.hood)).renderOrder = 10;
    v.cuffs = D._inst(S.g.murCuff, S.m.chitin, dev.u, 2, v.att);
    v.s = { swell: 0.01, front: -9.01, run: 0.01, warm: 0.01, talk: 0.01, lift: 0.01, script: 0.01, scroll: 0.01, breath: 0.01, vis: 0.99 };
    v.ph = dev.st.ph | 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, cfg = dev.cfg;
    const e = f.occ[0], hold = e && e.last ? e.last.hold : null, there = dev.occ && dev.occ[0] ? 1 : 0;
    const run = there * dev.pwK, hope = c01(st.hope), quiet = hold && (hold.m === 'silence' || hold.rs > 0.5) ? 1 : 0;
    // 1. a phrase: the bell swells (0.3 s) and settles (1.2 s); a front leaves it and runs the rings, the crown, the veins
    const ph = st.ph | 0;
    if (ph !== v.ph) { v.ph = ph; if (there) { s.run = 1.5; if (s.front < -1 || s.front > 2) s.front = -0.35; } }
    if (s.run > 0) s.run -= dt;
    const up = s.run > 1.2 ? 1 : 0;
    s.swell += (up - s.swell) * (1 - Math.exp(-dt * (up ? 9 : 2.6)));
    if (s.front > -1) { s.front += 2.4 * dt; if (s.front > PLEN + 1.6) s.front = -9.01; }
    s.talk += ((there && !quiet ? 0.45 : 0) + 0.55 * s.swell - s.talk) * (1 - Math.exp(-dt * 3));
    // 2. whose words: violet the hive's, gold her own (the player reads it; the hive only hears that there is a voice)
    if (cfg && cfg.vein !== v.cv) { v.cv = cfg.vein; setHex(v.voiceC, v.cv, VIOLET); }
    if (cfg && cfg.warm !== v.cw) { v.cw = cfg.warm; setHex(v.warmC, v.cw, GOLD); }
    s.warm += ((hope >= 0.5 ? 1 : 0.25 * hope) - s.warm) * (1 - Math.exp(-dt * 1.1));
    const c = v.col, a = v.voiceC, b = v.warmC, w = s.warm;
    c.r = a.r + (b.r - a.r) * w; c.g = a.g + (b.g - a.g) * w; c.b = a.b + (b.b - a.b) * w;
    // 3. a vein cut or mended: the light sinks, the vein leaves it or comes back, the light rises
    const cut = (st.cut | 0) & 7;
    s.vis += ((cut === v.cut ? 1 : 0) - s.vis) * (1 - Math.exp(-dt * 7));
    if (cut !== v.cut && s.vis < 0.06) { v.cut = cut; v.light.geometry = D.S.g['murVoice' + cut]; }
    pulseStep(dev, 0.16, f);
    const L = v.lightDv, br = 0.94 + 0.06 * Math.sin(dev.ph);
    L.uI += glowStep((0.16 + 0.3 * s.talk + 0.34 * s.swell) * br * s.vis * dev.glowK * (0.45 + 0.55 * run) - L.uI);
    L.uFront = s.front; L.uInner += glowStep((s.front > -1 ? 0.75 : 0) * s.vis * dev.glowK - L.uInner);
    // 4. the hood breathes with her voice; it stands where the player has put it
    s.breath += (0.004 + 0.008 * run + 0.006 * s.swell - s.breath) * (1 - Math.exp(-dt * 2));
    v.webDv.uPh = dev.ph * 1.5; v.webDv.uAmp = s.breath;
    v.webDv.uInner += glowStep((0.05 + 0.16 * s.talk) * dev.glowK * (0.4 + 0.6 * run) - v.webDv.uInner);
    s.lift += ((hold && hold.cw > 0.5 ? 1 : there ? 0 : 0.35) - s.lift) * (1 - Math.exp(-dt * 1.6));
    v.hood.position.y = HOOD_AT[1] + 0.2 * s.lift + 0.004 * Math.sin(dev.ph);
    v.hood.rotation.x = -0.2 * s.lift; v.hood.rotation.z = 0.012 * Math.sin(dev.ph * 0.5 + 1);
    if (!f.full) return;
    // 5. the script: it moves as she reads, stands when she does not, pales when the words are hers
    s.script += ((there ? (quiet ? 0.18 : 0.62 - 0.4 * w) : 0.1) - s.script) * (1 - Math.exp(-dt * 1.5));
    s.scroll += dt * (there && !quiet ? 0.5 + 1.4 * s.swell : 0) * (1 - 0.8 * w);
    if (s.scroll > CELLS * 16) s.scroll -= CELLS * 16;
    v.scriptDv.uScroll = s.scroll; v.scriptDv.uI += glowStep(s.script * dev.glowK - v.scriptDv.uI);
    // 6. the cuffs, where her wrists are; the throat's light on her face
    const m = D._model(e);
    v.cuffs.visible = !!m;
    if (!m) return;
    D._raise(m, 0.3 + 0.2 * s.talk * dev.glowK);
    const pts = D._cuffPoints(m, v), M = D._m, sc = D._v[5];
    for (let i = 0; i < 2; i++) { const p = pts[i]; sc.x = p.r * 1.04; sc.y = 0.05; sc.z = p.r * 1.04; v.cuffs.setMatrixAt(i, M.compose(p.pos, p.quat, sc)); }
    v.cuffs.instanceMatrix.needsUpdate = true;
  },
};
export default KIND;

// its voice: hers is the server's speech; the device adds a breath in the horn, louder as a phrase goes in
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), bp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'triangle'; o.frequency.value = 87 + dev.seed % 7; o2.type = 'sawtooth'; o2.frequency.value = 87.6 + dev.seed % 7;
    bp.type = 'bandpass'; bp.frequency.value = 340; bp.Q.value = 2.2;
    o.connect(bp); o2.connect(bp); bp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, bp, nodes: [o, o2, bp, gain] };
  }
  const cfg = dev.cfg, hush = cfg && Number.isFinite(cfg.hush) ? cfg.hush : 0.5, talk = v && v.s ? v.s.talk : 0, sw = v && v.s ? v.s.swell : 0;
  dev.snd.gain.gain.setTargetAtTime(0.05 * k * hush * (0.25 + 0.75 * talk), c.currentTime, 0.2);
  dev.snd.bp.frequency.setTargetAtTime(300 + 260 * sw, c.currentTime, 0.15);
}

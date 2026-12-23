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
  spineColumn, conduit, RIBBED } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { SEAT, GRIP } from './pose_murmur.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z to her back (she faces -z). The
// alcove: the wall 0.5 m behind her and 0.5 m to her right, an empty cell at her left, 3 m high
const SX = SEAT.x, SY = SEAT.y, SZ = SEAT.z;
const CROOK = [[-1.0, -0.02, 0.06], [-1.1, 0.5, 0.2], [-1.12, 1.15, 0.33], [-1.04, 1.8, 0.33], [-0.84, 2.34, 0.26], [-0.46, 2.62, 0.13], [-0.1, 2.56, 0.0]];
const CROWN = [-1.02, 2.3, 0.2];                                    // where the pipe parts into the three veins
const PIPE = [[-0.21, 1.35, -0.79], [-0.29, 1.27, -0.93], [-0.46, 1.16, -1.07], [-0.72, 1.09, -1.07], [-0.96, 1.13, -0.86], [-1.1, 1.3, -0.52], [-1.17, 1.58, -0.2],
  [-1.2, 1.88, 0.03], [-1.14, 2.13, 0.15], CROWN];                                      // the horn from its lip to the crown
const LIP = 0.165, NECK = 0.034, BELL = 0.3;                         // the bell's radius, the neck's; how far of the way the horn flares
const HINGE = { y: 1.44, z: 0.06, x: 0.46 };                        // the hood's ribs spring from here, on both sides of her shoulders
const HOOD_AT = [SX, 2.42, 0.06];                                   // the hood hangs from the crook's tip here (it lifts about this point)
// the hood's ribs: the fan's angle from straight back, its reach, the ogive's point, half-width of the band
const FAN = [[0.16, 0.36, 0.0, 0.02], [0.66, 0.5, 0.03, 0.022], [1.14, 0.68, 0.06, 0.024], [1.6, 0.8, 0.1, 0.027], [2.02, 0.84, 0.15, 0.046]];
const V_TIPS = [[[-1.2, 2.14, 0.32], [-1.36, 1.82, 0.5]], [[-1.14, 2.5, 0.3], [-1.3, 2.62, 0.52]], [[-0.86, 2.56, 0.36], [-0.6, 2.86, 0.52]]];   // deck 1, 2, 3
const VIOLET = '#b69cff', GOLD = '#ffd28a';

const curve = (pts) => new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const CC = curve(CROOK), CP = curve(PIPE), PLEN = CP.getLength();
const at = (c, t) => { const p = c.getPointAt(t < 0 ? 0 : t > 1 ? 1 : t); return [p.x, p.y, p.z]; };
const part = (c, a, b, n) => { const out = []; for (let i = 0; i <= n; i++) out.push(at(c, a + (b - a) * i / n)); return out; };
const pipeR = (t) => NECK + (LIP - NECK) * Math.exp(-t * 16) * (1 + 0.1 * Math.exp(-t * 160)) + (t > BELL ? 0.012 * Math.sin((t - BELL) / (1 - BELL) * Math.PI) : 0);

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

// the shell behind her: a pointed scoop, u across (-1..1), t from the plinth to its point behind the hood
const shellAt = (u, t) => {
  const w = 0.37 * Math.pow(Math.max(0, Math.cos(Math.max(0, t - 0.35) / 0.65 * Math.PI / 2)), 0.7) * (0.8 + 0.2 * Math.min(1, t / 0.35)) + 0.012;
  return [SX + u * w, 0.62 + 1.42 * t, 0.455 - 0.1 * u * u * (1 - 0.4 * t) + 0.014 * Math.abs(Math.sin(t * Math.PI * 7 + Math.abs(u) * 1.3)) - 0.1 * t * t];
};
function shell(nu, nv) {
  const pos = [], uv = [], idx = [], g = new THREE.BufferGeometry(), nt = nv * 3;
  for (let j = 0; j <= nt; j++) for (let i = 0; i <= nu; i++) {
    const p = shellAt(i / nu * 2 - 1, j / nt); pos.push(p[0], p[1], p[2]); uv.push(p[0], p[1]);
    if (i < nu && j < nt) { const a = j * (nu + 1) + i, b = a + nu + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

// a point round the pipe at the length fraction t, the angle a round it, r from its middle
const horned = (t, a, r) => {
  const p = CP.getPointAt(t), F = CP.getTangentAt(t), u = new THREE.Vector3(0, 1, 0).cross(F).normalize(), w = F.cross(u);
  p.addScaledVector(u, Math.cos(a) * r).addScaledVector(w, Math.sin(a) * r);
  return [p.x, p.y, p.z];
};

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
// the light of a voice: the bell's inner throat, the groove that winds round it and up the pipe, the cores of the veins that are whole;
// aT is the way from the bell in metres, so one front (uFront) runs through all of it. One geometry a set of cut veins
// (a groove wound round the horn and the pipe, uneven as the turns of a shell, and lying under the pipe's own rings)
function groove() {
  const n = 262, pos = [], nor = [], uv = [], aT = [], idx = [];
  let a = 0.6;
  for (let i = 0; i <= n; i++) {
    const t = 0.012 + 0.978 * Math.pow(i / n, 1.12), r = pipeR(t) + (t < BELL ? 0.0045 : 0.0155);
    const w = (t < BELL ? 0.008 : 0.0105) * (0.55 + 0.45 * Math.sin(i * 0.37)) / PLEN * (i % 37 < 3 ? 0.1 : 1);
    for (const k of [-1, 1]) {
      const p = horned(Math.max(0.001, Math.min(0.999, t + k * w)), a, r), c = at(CP, t);
      pos.push(p[0], p[1], p[2]); nor.push(p[0] - c[0], p[1] - c[1], p[2] - c[2]); uv.push(0, 0); aT.push(t * PLEN);
    }
    if (i < n) { const v = i * 2; idx.push(v, v + 1, v + 2, v + 2, v + 1, v + 3); }
    a += TAU / (t < 0.1 ? 14 : 10);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('aT', new THREE.Float32BufferAttribute(aT, 1)); g.setIndex(idx);
  return g;
}
function voiceGeo(cut) {
  const list = [];
  const throat = sweep(part(CP, 0.012, 0.2, 6), (t) => pipeR(0.012 + 0.188 * t) * 0.93, { radial: 14, segs: 1, ts: [0, 0.12, 0.3, 0.55, 1] });
  const T = throat.attributes.aT; for (let i = 0; i < T.count; i++) T.setX(i, 0.012 + T.getX(i) * 0.188 * PLEN);
  list.push(throat);
  list.push(groove());
  for (let d = 0; d < 3; d++) {
    if (cut >> d & 1) continue;
    const path = [CROWN, ...V_TIPS[d]], len = curve(path).getLength();
    const g = sweep(path, 0.015, { radial: 5, nseg: 9 }), a = g.attributes.aT;
    for (let k = 0; k < a.count; k++) a.setX(k, PLEN + a.getX(k) * len);
    const N = g.attributes.normal, T = new THREE.Vector3(...V_TIPS[d][1]).sub(new THREE.Vector3(...CROWN)).normalize();
    for (let k = 0; k < N.count; k++) N.setXYZ(k, T.x, T.y, T.z);              // (a full core beside the thin groove: its light is held down by facing it away)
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
const webs = (q) => mergeX([0, 1, 2, 3].map((i) => webbing(hoodRib(FAN[i]), hoodRib(FAN[i + 1]), { q, nu: 14, nv: 3, sag: 0.035, sagDir: [0, 0.4, 1], ties: 4, aK: i })));
function shapes(g) {
  if (g.murWeb) return;
  g.murWeb = local(webs(1));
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
  reads: ['ph', 'hope', 'cut'], palette: VIOLET,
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
      const sp = spineColumn(CROOK, { q: 0.5, pitch: 0.185, scale: (t) => 1.18 - 0.55 * t, vert: { r: 0.09, h: 0.115, proc: 0.17, trans: 0.08 }, back: [-0.35, 0, 1], seed: 3 });
      bone.push(sp.bone); sp.discs.dispose(); chitin.push(sweep(CROOK, (t) => 0.07 - 0.038 * t, { radial: 7, segs: 7 })); if (sp.ligament) sinew.push(sp.ligament);
    }
    chitin.push(rootFlare([-1.0, 0, 0.06], [0, 1, 0], 0.12, { q: far ? 0.4 : 0.6, seed: 11, spread: 2.4, h: 0.36, roots: 6 }));
    chitin.push(sweep([[-1.06, 0.34, 0.14], [-0.8, 0.3, 0.16], [-0.52, 0.36, 0.08], [-0.24, 0.4, 0.02]], (t) => 0.12 + 0.07 * t, { q: m, radial: 8, segs: 9, profile: FLAT(1.3) }));
    // the plinth: bands of carapace over the anchor's block, four ribs at its corners rooted in the floor, the seat's pad
    const prof = [[0.42, 0], [0.4, 0.04], [0.352, 0.08], [0.388, 0.19], [0.35, 0.21], [0.384, 0.32], [0.348, 0.34], [0.38, 0.45], [0.348, 0.47], [0.378, 0.58], [0.385, 0.606], [0.36, 0.626]];
    chitin.push(squared(prof, { seg: far ? 16 : 24, q: 1 }));
    const pad = squared([[0.352, 0.618], [0.345, 0.634], [0.3, 0.6385], [0.15, 0.6395], [0, 0.64]], { seg: far ? 8 : 16, q: 1 }), pu = pad.attributes.uv, pp = pad.attributes.position;
    for (let i = 0; i < pu.count; i++) pu.setXY(i, pp.getX(i), pp.getZ(i));       // (its grain runs straight, not round the middle)
    chitin.push(pad);
    // (three long ribs come out of the root and close round it, front and back: the seat is held, not stood on legs)
    const hug = (z, y0, y1, reach, w) => {
      const e = 0.395;
      bone.push(ribBand([[-0.96, y0 - 0.06, 0.08 + z * 0.03], [-0.52, y0, z * 0.36], [-0.26, (y0 * 2 + y1) / 3, z * (e + 0.03)], [0.1, (y0 + y1 * 2) / 3, z * (e + 0.015)], [reach * 0.93, y1, z * (e - 0.05)], [reach, y1 + 0.02, z * 0.2]],
        w, { q: m, segs: 11, radial: 6, tip: 0.25, up: [0, 1, 0] }));
    };
    hug(-1, 0.13, 0.2, 0.44, 0.042); hug(-1, 0.42, 0.53, 0.41, 0.034); hug(1, 0.28, 0.4, 0.43, 0.036);
    // the step under her feet: a scale of the plinth drawn out, its edge bone
    const ry = SY - 0.31, stepX = (k, y, z) => [[SX - 0.33 * k, y - 0.02, z + 0.1], [SX - 0.2 * k, y, z - 0.01], [SX + 0.05, y + 0.004, z - 0.025], [SX + 0.23 * k, y, z], [SX + 0.33 * k, y - 0.03, z + 0.12]];
    chitin.push(webbing(stepX(1, ry - 0.09, -0.36), stepX(1, ry, SZ - 0.5), { q: far ? 0.45 : 0.8, nu: 16, nv: 4, sag: 0.03, sagDir: [0, -1, 0] }));
    bone.push(ribBand(stepX(1, ry, SZ - 0.5), 0.022, { q: m, segs: 12, radial: 6, tip: 0.6, up: [0, 0, 1] }));
    chitin.push(sweep([[SX - 0.05, 0.02, -0.42], [SX - 0.03, 0.12, -0.5], [SX, ry - 0.03, SZ - 0.46]], (t) => 0.06 - 0.03 * t, { q: m, radial: 7, segs: 10 }));
    // the shell at her back, calm and dark, scooped, pointed over her head; ribs from the crook grip it, three of three lengths, one mended
    chitin.push(shell(far ? 6 : 10, far ? 5 : 8));
    for (const sd of [-1, 1]) bone.push(ribBand([0, 0.25, 0.5, 0.75, 1].map((t) => shellAt(sd, t)), 0.02, { q: m, segs: 8, radial: 5, tip: 0.7, up: [sd, 0, 0] }));
    const RB = [[0.36, 1.12, 0.37, 0.036], [0.5, 1.44, 0.3, 0.032], [0.64, 1.8, 0.36, 0.034]];
    RB.forEach(([t, y, x, w], i) => {
      const a = at(CC, t), path = [a, [-0.74, (a[1] + y) / 2 + 0.05, 0.45], [SX - 0.1, y + 0.03, 0.475], [SX + x, y - 0.02, 0.43], [SX + x + 0.07, y - 0.08, 0.32]];
      bone.push(ribBand(path, w, { q: m, segs: 9, radial: 6, tip: 0.35, up: [0, 1, 0] }), boneKnot(a, 0.075, { q: 0.35, seed: 30 + i }));
      if (i === 1 && !far) sinew.push(tendonWrap(path, 0.32, 0.42, w * 0.9, { q: 0.5, turns: 3 }));
    });
    // the arms: grown out of the plate's edges, ending under her palms
    for (const s of [-1, 1]) {
      const x = SX + s * GRIP.x, y = SY + GRIP.y - 0.112, z = SZ + GRIP.z;
      const path = [[SX + s * 0.36, y - 0.16, 0.42], [SX + s * 0.43, y - 0.06, 0.26], [SX + s * 0.4, y - 0.03, 0.0], [x + s * 0.02, y, z + 0.06], [x, y - 0.004, z - 0.07]];
      chitin.push(sweep(path, (t) => 0.046 - 0.01 * t, { q: m, radial: 8, segs: 14, profile: FLAT(0.62), cap: true }));
      bone.push(ribBand([[SX + s * 0.44, y - 0.09, 0.26], [SX + s * 0.4, y - 0.26, 0.1], [SX + s * 0.36, 0.64, -0.12]], 0.024, { q: m, segs: 9, radial: 5, tip: 0.6 }));
    }
    // the horn: bone, its lip knuckled; past the bell a ringed pipe climbing the crook, braced to it, collared at the crown
    bone.push(sweep(part(CP, 0, BELL + 0.02, 14), (t) => pipeR(t * (BELL + 0.02)), { q: far ? 0.6 : 1, radial: far ? 7 : 20, ts: far ? [0, 0.08, 0.25, 0.6, 1] : [0, 0.012, 0.04, 0.08, 0.13, 0.19, 0.27, 0.37, 0.5, 0.64, 0.8, 1], profile: RIBBED(7, 0.055) }));
    // (three ribs run down the pipe and spread over the bell, none as long as the next: the horn is held open)
    for (const [a, reach, w] of [[0.5, 0.012, 0.026], [2.7, 0.05, 0.02], [4.6, 0.03, 0.023]]) {
      const path = [0.4, 0.3, 0.2, 0.12, 0.06, reach].map((t, i) => horned(t, a + 0.9 * (1 - i / 5), t > BELL ? 0.05 : pipeR(t) + 0.009));
      bone.push(ribBand(path, w, { q: m, segs: 14, radial: far ? 4 : 6, tip: 0.5 }));
    }
    const run = part(CP, BELL - 0.02, 1, 12), pipe = conduit(run, 0.047, { q: far ? 0.3 : 0.55, ribs: 7, collarEvery: far ? 9 : 0.5, flare: [0, 0.5], spines: 0, seed: 9 });
    chitin.push(pipe.sheath); if (pipe.collars) bone.push(pipe.collars);
    if (!far) {
      bone.push(boneClamp(PIPE, 0.7, 0.055, { q: 0.45, to: at(CC, 0.5) }));
    }
    // (the root's second limb: it carries the horn's bend)
    const limb = [[-1.02, 0.12, -0.02], [-0.92, 0.42, -0.34], [-0.98, 0.78, -0.72], at(CP, 0.36)];
    chitin.push(sweep(limb, (t) => 0.062 - 0.034 * t, { q: m, radial: 7, segs: 10 }));
    bone.push(ribBand(limb.map((p) => [p[0] - 0.02, p[1], p[2] - 0.045]), 0.026, { q: m, segs: 9, radial: 5, tip: 0.5, up: [0, 0, -1] }));
    bone.push(boneKnot(CROWN, 0.1, { q: far ? 0.45 : 0.6, seed: 14 }), boneKnot(at(CC, 0.985), 0.07, { q: far ? 0.45 : 0.6, seed: 17 }));
    // the three veins' cages: collars and two cords round the light, rooted in the wall
    V_TIPS.forEach((tip, d) => {
      const path = [CROWN, ...tip], end = tip[1];
      if (!far) for (let i = 0; i < 4; i++) { const t = 0.2 + 0.19 * i; bone.push(sweep(part(curve(path), t - 0.02, t + 0.02, 2), (u) => 0.03 + 0.014 * Math.sin(u * Math.PI), { radial: 7, ts: [0, 0.5, 1], q: 1 })); }
      for (let k = 0; k < (far ? 1 : 2); k++) sinew.push(sweep(path, 0.008, { q: m, radial: 4, segs: 9 }).translate(0.027 * (k ? 1 : -1), 0.012, -0.016));
      const n = d === 2 ? [0, -0.5, -1] : [0.3, 0, -1];
      chitin.push(rootFlare(end, n, 0.035, { q: far ? 0.3 : 0.5, seed: 40 + d, h: 0.1, spread: 2.6 }));
    });
    // ---- the hood (it lifts: a part of its own): five ribs, no two alike, the front one a lip of bone; the fourth is mended
    FAN.forEach((f, i) => {
      const path = hoodRib(f, 1, 0, Math.PI, far ? 7 : 12);
      hood.push(ribBand(path, f[3], { q: m, segs: far ? 6 : 8, radial: 6, tip: 0.8, head: 1.1, up: [0, Math.sin(f[0] - 1.57), Math.cos(f[0] - 1.57)], aK: i }));
      if (i === 3 && !far) hood.push(tendonWrap(path, 0.3, 0.4, 0.026, { q: 0.45, turns: 3 }));
    });
    for (const s of [-1, 1]) hood.push(boneKnot([SX + s * HINGE.x, HINGE.y, HINGE.z], 0.048, { q: 0.45, seed: 50 + s }));
    for (const s of [-1, 1]) hood.push(ribBand([[SX + s * HINGE.x, HINGE.y, HINGE.z], [SX + s * 0.43, HINGE.y - 0.07, 0.24], [SX + s * 0.35, HINGE.y - 0.03, 0.38]], 0.022, { q: m, segs: 10, radial: 5, tip: 0.6 }));
    // (the keel over the crown: the ribs' points bound together, up to the crook's tip)
    const keel = FAN.map((f) => { const p = hoodRib(f, 1.0, Math.PI / 2, Math.PI / 2 + 0.01, 1)[0]; return [p[0], p[1] + 0.014, p[2]]; });
    hood.push(ribBand([[SX, HINGE.y - 0.02, 0.43], ...keel], 0.028, { q: m, segs: 11, radial: 6, tip: 0.7, up: [1, 0, 0] }), longBone(keel[3], HOOD_AT, { q: far ? 0.3 : 0.6, r: 0.026, seed: 8 }));
    // (far off the hood does not move and its skin is dark: both go with the static body, so only the light is drawn apart)
    if (far) { bone.push(...hood); chitin.push(webs(0.3)); return { base: { bone, chitin, sinew } }; }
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
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.17, 0.13, 0.17), uAlpha: 0.9, uVeinC: rawCol(0.34, 0.16, 0.34), uVein: 0.7, uInnerC: v.col, uInner: 0, uSeed: dev.seed % 11, uPh: 0, uAmp: 0, uK: 2 });
    const near = D._nearGroup(v, v.hood);
    D._mesh(S.g.murWeb, S.m.mv('membB', 'BREATHE'), v.webDv, near).renderOrder = 8;
    D._mesh(S.g.murWeb, S.m.mv('membF', 'BREATHE'), v.webDv, near).renderOrder = 9;
    // the voice's light: which veins are in it goes by the cut bits
    v.lightDv = { uColor: v.col, uI: 0, uSpeed: 0.35, uSpacing: 1.6, uWidth: 0.3, uAmp: 0.25, uFront: -9, uFrontW: 0.32, uInner: 0, uTyped: 0 };
    v.cut = c01(dev.st.cut / 7) * 7 | 0;
    v.light = D._mesh(S.g['murVoice' + v.cut], S.m.vein, v.lightDv, v.grp); v.light.renderOrder = 10;
    v.scriptDv = { uColor: v.col, uI: 0, uScroll: 0, uCells: CELLS, uTw: 0.08, uSeed: dev.seed % 17, uWordN: 0 };
    D._mesh(S.g.murScript, S.m.glyph, v.scriptDv, near).renderOrder = 10;
    v.cuffs = D._inst(S.g.murCuff, S.m.chitin, dev.u, 2, v.att);
    v.s = { swell: 0.01, front: -9.01, run: 0.01, warm: 0.01, talk: 0.01, lift: 0.01, script: 0.01, scroll: 0.01, breath: 0.01, vis: 0.99 };
    v.ph = dev.st.ph | 0; v.odd = 1;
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
    L.uI += glowStep((1.0 + 1.0 * s.talk + 0.7 * s.swell) * br * s.vis * dev.glowK * (0.4 + 0.6 * run) - L.uI);
    L.uFront = s.front; L.uInner += glowStep((s.front > -1 ? 0.7 : 0) * s.vis * dev.glowK - L.uInner);
    // 4. the hood breathes with her voice; it stands where the player has put it
    s.breath += (0.004 + 0.008 * run + 0.006 * s.swell - s.breath) * (1 - Math.exp(-dt * 2));
    v.webDv.uPh = dev.ph * 1.5; v.webDv.uAmp = s.breath;
    v.webDv.uInner += glowStep((0.4 + 0.75 * s.talk) * dev.glowK * (0.4 + 0.6 * run) - v.webDv.uInner);
    v.webDv.uVein = 0.4 + 0.6 * (cfg && Number.isFinite(cfg.sheen) ? cfg.sheen : 0.5);              // (the Looks' sheen of the cowl)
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
    D._raise(m, quiet ? 0.32 : 0.45);                                      // (constants: a number worked out here is boxed every frame)
    if ((v.odd ^= 1)) return;                                              // (every other frame: her wrists rest)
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

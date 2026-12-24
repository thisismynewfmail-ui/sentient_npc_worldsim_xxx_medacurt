// kind_murmur.js - the Murmur Conduit: it CARRIES a voice. One woman speaks; three decks hear her through the walls.
//
// One grown thing, seat to wall: a crook of vertebrae rooted at her left climbs, leans over her and holds by two tendons a
// broad, shallow sounding shell: nine ribs of bone fanned from one knot behind her neck, thin grey membrane drawn flat between
// them, far wider than high. A limb of the same root runs under her and swells into the banded plinth and the narrow neck she
// sits on; behind her a dark square-shouldered plate, gripped by ribs that come round from the crook. Before her, at her left
// hand and below her mouth, the bell of a bone horn, its mouth turned up to her: its throat runs away to the crook and up it in
// a ringed pipe, through the keeping drum (twelve staves of bone turning round the pipe under a pen), and at the crown parts
// into three speaking-veins, one a deck. What she says goes in at the bell, is kept a while on the drum, and leaves by the wall.
//
// WHAT EACH PART SHOWS (a part that shows nothing is not drawn): the light running from the bell up the rings through the drum
// into the veins, and on from the wall through the deck's own conduits - a phrase of hers (st.ph); how bright it stands - how
// much voice is in the horn now (st.say: none when she is silent, at rest, let be, worn out, asleep, the shell up, the machine
// stopped or without power: an ember); its colour - whose words they are (st.hope: the hive's, or gold, her own); a dark vein -
// cut (st.cut, a bit a deck); the drum - one stave on for each phrase that reaches it, the pen pressed down as it passes; the
// thin lights along the shell's ribs - a voice is caught; the script across the shell - what the hive wants said: it moves while
// she reads it, stands when she does not and pales when she leaves it; the shell - its ribs tip back to the wall one after another
// when the player lifts it (hold.cw); the horn - swung away from her then, drawn back while she rests (hold.rs), leaning a
// little closer when she keeps silent or whispers; the claws at the arms - arched over her wrists, open when nobody sits there.
import * as THREE from 'three';
import { c01, rawCol, setHex, mergeX, sweep, latheX, FLAT, rootFlare, boneKnot, tendonWrap, boneClamp, webbing, ribBand,
  spineColumn, conduit } from './biomech.js';
import { TAU } from './anchors.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { SEAT, GRIP } from './pose_murmur.js';

// ---- the plan of the body, metres: x to her right, y up from the anchor cell's floor, z to her back (she faces -z). The
// alcove: the wall 0.5 m behind the anchor and 0.5 m to its right, one free cell at its left and one before both, 3 m high.
// What she and a long skirt take (06_look 2.5) stays free: under the seat's edge only the neck, 0.3 m to each side
const SX = SEAT.x, SY = SEAT.y, SZ = SEAT.z;
const CROOK = [[-1.0, -0.02, 0.06], [-1.11, 0.5, 0.18], [-1.14, 1.15, 0.3], [-1.08, 1.8, 0.34], [-0.92, 2.36, 0.29], [-0.6, 2.68, 0.2], [-0.32, 2.75, 0.1], [SX, 2.69, 0.0]];
const CROWN = [-1.04, 2.3, 0.2];                                    // where the pipe parts into the three veins
const PIPE = [[-0.53, 1.13, -0.85], [-0.62, 0.99, -0.885], [-0.74, 0.88, -0.93], [-0.9, 0.9, -0.89], [-1.03, 1.05, -0.7], [-1.12, 1.3, -0.42], [-1.18, 1.58, -0.14],
  [-1.2, 1.88, 0.03], [-1.15, 2.12, 0.14], CROWN];                                      // the horn from its lip to the crown
const LIP = 0.16, NECK = 0.034, BELL = 0.3, JOINT = 0.17;            // the bell's radius, the neck's; how far of the way the horn flares; where the bell turns
// the sounding shell: its ribs fan from one knot (SX, HY, HZ) behind her neck: each rib's angle from straight up in the fan's
// plane (rad, < 0 her left), its length, its half-width; TILT how far the plane leans over her, DISH how far the rim curls to her
const HY = 1.74, HZ = 0.385, TILT = 0.44, DISH = 0.16, UP = 0.44;         // (UP: how far it tips back when it is lifted: upright, off the wall)
const FAN = [[-1.5, 0.8, 0.026], [-1.13, 0.77, 0.021], [-0.76, 0.86, 0.024], [-0.38, 0.8, 0.02], [0.01, 0.86, 0.026], [0.38, 0.77, 0.02], [0.75, 0.74, 0.023], [1.12, 0.62, 0.02], [1.48, 0.58, 0.025]];
const NR = FAN.length;
const TIP = CROOK[CROOK.length - 1];
const V_TIPS = [[[-1.2, 2.14, 0.32], [-1.36, 1.82, 0.5]], [[-1.14, 2.5, 0.3], [-1.3, 2.62, 0.52]], [[-0.86, 2.5, 0.36], [-0.62, 2.42, 0.52]]];   // deck 1, 2, 3
const VIOLET = '#b69cff', GOLD = '#ffd28a';
const B_BELL = 9, B_CUFF = 10, B_HANG = 12, B_DRUM = 14, B_PEN = 15;   // the moving pieces (SKIN's keys): 0-8 the shell's ribs, 10 and 11 her left and right claws, 12 and 13 the tendons
const OPEN = 1.15;                                                   // how far a claw stands open, rad

const curve = (pts) => new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
const CC = curve(CROOK), CP = curve(PIPE), PLEN = CP.getLength();
const at = (c, t) => { const p = c.getPointAt(t < 0 ? 0 : t > 1 ? 1 : t); return [p.x, p.y, p.z]; };
const part = (c, a, b, n) => { const out = []; for (let i = 0; i <= n; i++) out.push(at(c, a + (b - a) * i / n)); return out; };
// how much voice is in the horn, for the lights: the server's own word (st.say, quarters), nothing where nobody sits or the machine
// stands still. The far lights have no model to ask (or one whose frame() rests, its last word stale): they show her steady voice,
// the phrases' share evened out, and the model's own swell while it runs
const sayOf = (d) => (!(d.occ && d.occ[0]) || d.st.on === false ? 0 : Number.isFinite(d.st.say) ? k01(d.st.say / 4) : 1);
const talkAt = (say) => (say > 0 ? 0.3 + 0.25 * say : 0);
const talkOf = (d) => (d.vis && d.vis.s && d.tierN < 2 ? d.vis.s.talk : sayOf(d) > 0 ? talkAt(sayOf(d)) + 0.2 : 0);
const alive = (d) => (d.st.on === false ? 0 : 1);
const pipeR = (t) => NECK + (LIP - NECK) * Math.exp(-t * 15) * (1 + 0.12 * Math.exp(-t * 150)) + (t > BELL ? 0.012 * Math.sin((t - BELL) / (1 - BELL) * Math.PI) : 0);
const J = at(CP, JOINT);
// the keeping drum, round the pipe where it climbs: its middle (a length fraction), its half-length, its radius; its frame: y
// along the pipe, x to the front, where the pen stands
const DRUM = 0.665, DH = 0.195, DR = 0.145, STAVES = 12, PEN = [0.265, 0.15, 0];
const drumM = (() => {
  const p = CP.getPointAt(DRUM), y = CP.getTangentAt(DRUM), z = new THREE.Vector3(-0.55, 0, -1).cross(y).normalize(), x = y.clone().cross(z);
  return new THREE.Matrix4().makeBasis(x, y, z).setPosition(p);
})();
// where the voice leaves the machine: the wall end of its own deck's vein (bit 1 of st.cut), and the way there from the lip, m
const WALL = V_TIPS[1][1], TO_WALL = PLEN + curve([CROWN, ...V_TIPS[1]]).getLength(), TO_DRUM = DRUM * PLEN;

// a point of the shell: along rib i (whole, or between two) at the fraction s of its length, `off` metres before its face
const lerpF = (i, k) => { const a = Math.min(NR - 2, Math.floor(i)), f = i - a; return FAN[a][k] + (FAN[a + 1][k] - FAN[a][k]) * f; };
function fanAt(i, s, off = 0) {
  const a = lerpF(i, 0), r = lerpF(i, 1) * s, v = Math.cos(a) * r, w = DISH * s * s + off;
  return [SX + Math.sin(a) * r, HY + v * Math.cos(TILT) - w * Math.sin(TILT), HZ - v * Math.sin(TILT) - w * Math.cos(TILT)];
}
const fanRib = (i, s0 = 0.03, s1 = 1, n = 8, off = 0) => { const out = []; for (let k = 0; k <= n; k++) out.push(fanAt(i, s0 + (s1 - s0) * k / n, off)); return out; };

// the plate behind her: u across (-1..1), t from the plinth to its shoulders under the fan's knot; it stands clear of a skirt
// below, comes to the small of her back and leaves her head room; broadest at the top, where a yoke of bone closes it
const PLATE = 1.12, PROF = [[0.0, 0.3], [0.344, 0.235], [0.61, 0.15], [0.74, 0.05], [0.894, 0.112], [1.12, 0.28]];   // (metres over its foot, z)
const backZ = (h) => { let i = 0; while (i < PROF.length - 2 && h > PROF[i + 1][0]) i++; const a = PROF[i], b = PROF[i + 1], f = Math.max(0, Math.min(1, (h - a[0]) / (b[0] - a[0]))), g = f * f * (3 - 2 * f); return a[1] + (b[1] - a[1]) * g; };
const shellAt = (u, t) => {
  const w = 0.27 + 0.05 * Math.min(1, t / 0.4) - 0.05 * Math.sin(Math.PI * t) + 0.05 * t * t;
  return [SX + u * w, 0.36 + PLATE * t + 0.05 * u * u * t * t, backZ(PLATE * t) + 0.04 * (1 - u * u) * Math.min(1, Math.abs(t - 0.74) * 4) + 0.012 * Math.abs(Math.sin(t * Math.PI * 6 + Math.abs(u) * 1.3))];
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

// a lathe turned into a rounded square, kx and kz its half-widths over the profile's, about (x, z)
function squared(profile, o, x0 = 0, z0 = 0, kx = 1, kz = 1) {
  const g = latheX(profile, o), P = g.attributes.position;
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), z = P.getZ(i), r = Math.hypot(x, z);
    let k = 1;
    if (r > 1e-5) { const c = Math.abs(x / r), s = Math.abs(z / r); k = Math.pow(Math.pow(c, 4) + Math.pow(s, 4), -0.25); }
    P.setX(i, x0 + x * k * kx); P.setZ(i, z0 + z * k * kz);
  }
  g.computeVertexNormals();
  return g;
}

// ---- what moves: rigid pieces of bone in one draw, each keyed to its matrix (aK); far off the same pieces lie in the static body
const key = (g, k) => { const n = g.attributes.position.count, a = new Float32Array(n).fill(k); g.setAttribute('aK', new THREE.BufferAttribute(a, 1)); return g; };
// where a claw is hinged: the outer edge of the arm's end, a little behind her hand
const hinge = (s) => [SX + s * (GRIP.x + 0.2), SY + GRIP.y - 0.12, SZ + GRIP.z + 0.005];
function movers(q) {
  const far = q < 0.7, m = far ? 0.45 : 0.68, out = [];
  // the shell's ribs, no two alike, thick at the knot, the middle one a keel, the third mended
  FAN.forEach((f, i) => {
    const path = fanRib(i, 0.03, 1.02, far ? 4 : 8);
    out.push(key(ribBand(path, f[2], { q: m, segs: far ? 5 : 8, radial: far ? 4 : 5, tip: 0.35, head: 1.5, up: [Math.cos(f[0]), -Math.sin(f[0]) * Math.cos(TILT), Math.sin(f[0]) * Math.sin(TILT)] }), i));
    if (i === 2 && !far) out.push(key(tendonWrap(path, 0.42, 0.56, 0.02, { q: 0.45, turns: 3 }), i));
  });
  // the keeping drum: twelve staves, each worn to its own width, between two rings; its pen on a hinge beside it
  const D = [];
  for (let i = 0; i < STAVES; i++) {
    const a = i / STAVES * TAU, c = Math.cos(a), sn = Math.sin(a), k = 0.022 + 0.006 * Math.abs(Math.sin(i * 2.3));
    const P = [-1, -0.45, 0.35, 1].map((h, j) => { const r = DR * (j === 1 || j === 2 ? 1.12 : 0.95); return [c * r, h * DH, sn * r]; });
    D.push(ribBand(P, k, { q: m, segs: far ? 4 : 12, radial: far ? 4 : 5, tip: 0.8, head: 1, width: (t) => 0.75 + 0.35 * Math.abs(Math.sin(t * 9 + i * 1.7)), up: [-sn, 0, c] }));
  }
  for (const h of [-1, 1]) D.push(sweep([0, 1, 2, 3, 4, 5, 6, 7].map((i) => [Math.cos(i / 8 * TAU) * DR * 0.96, h * DH, Math.sin(i / 8 * TAU) * DR * 0.96]), 0.017, { closed: true, radial: far ? 3 : 6, nseg: far ? 6 : 24, q: 1 }));
  for (const g of D) out.push(key(g.applyMatrix4(drumM), B_DRUM));
  out.push(key(ribBand([PEN, [0.25, 0.175, 0], [0.205, 0.15, 0], [DR * 1.12 + 0.006, 0.05, 0]], 0.028, { q: m, segs: 22, radial: far ? 4 : 6, tip: 0.2, up: [0, 0, 1] }).applyMatrix4(drumM), B_PEN));
  // the bell: grown in uneven ridges, its lip knuckled and chipped, held open by ribs none as long as the next
  const RID = (t) => pipeR(t) * (1 + 0.05 * Math.pow(Math.abs(Math.sin(Math.pow(t / JOINT, 0.7) * 15.5)), 6)), nl = far ? 8 : 20;
  const bell = sweep(part(CP, 0, JOINT + 0.012, 12), (t) => RID(t * (JOINT + 0.012)), { q: 1, radial: nl, ts: far ? [0, 0.12, 0.35, 0.65, 1] : [0, 0.02, 0.07, 0.13, 0.19, 0.27, 0.36, 0.47, 0.6, 0.74, 0.88, 1],
    profile: (a) => { const c = 1 + 0.045 * Math.pow(Math.max(0, Math.cos(a * 7)), 2); return [Math.cos(a) * c, Math.sin(a) * c]; } });
  const P = bell.attributes.position, T0 = CP.getTangentAt(0);
  for (let j = 0; j <= nl; j++) { const d = 0.016 * Math.pow(Math.abs(Math.sin(j % nl * 2.4)), 3) + (j % nl === 5 || j % nl === 6 ? 0.03 : 0); P.setXYZ(j, P.getX(j) + T0.x * d, P.getY(j) + T0.y * d, P.getZ(j) + T0.z * d); }
  out.push(key(bell, B_BELL));
  for (const [a, reach, w] of [[0.5, 0.008, 0.024], [2.6, 0.045, 0.019], [4.5, 0.024, 0.022]]) {
    const path = [0.18, 0.14, 0.1, 0.06, 0.03, reach].map((t, i) => horned(t, a + 0.8 * (1 - i / 5), pipeR(t) * 1.05 + 0.008));
    out.push(key(ribBand(path, w, { q: m, segs: 18, radial: far ? 4 : 6, tip: 0.35 }), B_BELL));
  }
  // the claws that lie over her wrists, two to an arm on one hinge; and the two tendons that hang the shell (a metre long: they are drawn to length)
  for (const s of [-1, 1]) {
    const H = hinge(s);
    for (const [dz, k, w] of [[-0.034, 1, 0.026], [0.04, 0.9, 0.021]]) {
      const c = [[0, 0], [0.036, 0.1], [0.026, 0.24], [-0.06, 0.335], [-0.165, 0.328], [-0.228, 0.275]].map(([x, y]) => [H[0] + s * (x * k + 0.004 + 0.02 * Math.min(1, y * 8)), H[1] + y * (0.5 + 0.5 * k) * 1.07, H[2] + dz]);
      out.push(key(ribBand(c, w, { q: m, segs: 20, radial: 5, tip: 0.12, head: 1.3, up: [0, 0, 1] }), s < 0 ? B_CUFF : B_CUFF + 1));
    }
    if (!far) out.push(key(sweep([[H[0], H[1], H[2] - 0.06], [H[0], H[1], H[2] + 0.07]], 0.017, { radial: 6, nseg: 2, cap: true, q: 1 }), s < 0 ? B_CUFF : B_CUFF + 1));
  }
  return out;
}
const hangers = () => [0, 1].map((k) => key(sweep([[0, 0, 0], [0.004, 0.35, 0.006], [-0.004, 0.7, -0.004], [0, 1, 0]], (t) => 0.019 - 0.008 * Math.sin(Math.PI * t), { radial: 5, segs: 10, q: 1 }), B_HANG + k));

// ---- what a shader animates (made once for the kind: D.S.g)
// the light of a voice; aT is the way from the lip in metres, so one front (uFront) runs through all of it: in the bell's part,
// about the joint it turns on (its inner throat, the groove that winds round it); in the body's, one geometry a set of cut
// veins (the groove up the pipe, uneven as the turns of a shell; the cores of the veins that are whole; the seam in the root)
function groove(t0, t1, n) {
  const pos = [], nor = [], uv = [], aT = [], idx = [];
  let a = 0.6;
  for (let i = 0; i <= n; i++) {
    const t = t0 + (t1 - t0) * Math.pow(i / n, 1.12), r = pipeR(t) + (t < JOINT ? 0.0065 : t < BELL ? 0.012 : 0.0155) + (Math.abs(t - DRUM) * PLEN < DH ? 0.058 : 0);   // (wide inside the drum: it is seen between the staves)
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
const metres = (g, from, len) => { const T = g.attributes.aT; for (let i = 0; i < T.count; i++) T.setX(i, from + T.getX(i) * len); return g; };
function bellLight() {
  // (deep in the throat: the lip and the ridges of the bell's own bone stand before it)
  const T0 = 0.045, throat = metres(sweep(part(CP, T0, JOINT, 5), (t) => pipeR(T0 + (JOINT - T0) * t) * 0.93, { radial: 14, segs: 1, ts: [0, 0.2, 0.55, 1] }), T0 * PLEN, (JOINT - T0) * PLEN);
  return mergeX([throat, groove(0.012, JOINT, 66)]).translate(-J[0], -J[1], -J[2]);
}
const LIMB = [[-1.02, 0.14, -0.02], [-0.95, 0.36, -0.36], [-0.98, 0.66, -0.7], at(CP, 0.34)];           // the root's second limb: it carries the horn's bend
const SEAM = [LIMB[2], LIMB[1], [-0.72, 0.25, -0.38], [-0.5, 0.265, -0.44], [-0.1, 0.265, -0.53], [0.26, 0.265, -0.44], [0.33, 0.265, -0.1]];
// what hangs on the shell's ribs without being bone: each point by the rib (or the two) it lies on, aK a whole or broken number
const strip = (rows, uvs, ts, n = [0, -Math.sin(TILT), -Math.cos(TILT)]) => {
  const pos = [], uv = [], nor = [], aT = [], aK = [], idx = [], g = new THREE.BufferGeometry();
  rows.forEach((run, r) => run.forEach(([a, b, k], i) => {
    if (i < run.length - 1) { const v = aK.length; idx.push(v, v + 1, v + 2, v + 2, v + 1, v + 3); }
    pos.push(...a, ...b); nor.push(...n, ...n); aK.push(k, k); uv.push(uvs ? i / (run.length - 1) * CELLS : 0, 1, uvs ? i / (run.length - 1) * CELLS : 0, 0);
    const t = ts ? ts(r, i / (run.length - 1)) : 0; aT.push(t, t);
  }));
  for (const [k, a, w] of [['position', pos, 3], ['normal', nor, 3], ['uv', uv, 2], ['aT', aT, 1], ['aK', aK, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, w));
  g.setIndex(idx);
  return g;
};
// the script: a band of the hive's glyphs drawn across the shell from rib to rib, over her head (u counts cells)
const CELLS = 22;
const scriptGeo = () => { const run = []; for (let i = 0; i <= 30; i++) { const k = 1.55 + 4.9 * i / 30; run.push([fanAt(k, 0.9, 0.024), fanAt(k, 0.77, 0.022), k]); } return strip([run], true); };
// the thin light down the face of every rib; aT the way from the knot, as if from the lip: it runs out as the bell takes the phrase
const ribLight = () => strip(FAN.map((f, i) => { const run = [], o = f[2] * 0.4 + 0.006, c = Math.cos(f[0]) * 0.008, d = Math.sin(f[0]) * 0.008;
  for (let j = 0; j <= 8; j++) { const p = fanAt(i, 0.1 + 0.86 * j / 8, o), w = 1 - 0.6 * j / 8; run.push([[p[0] - c * w, p[1] + d * w * Math.cos(TILT), p[2] - d * w * Math.sin(TILT)], [p[0] + c * w, p[1] - d * w * Math.cos(TILT), p[2] + d * w * Math.sin(TILT)], i]); }
  return run; }), false, (r, t) => 0.1 + 0.86 * t * FAN[r][1]);
// one geometry for all the light that leaves the bell: each point by what it lies on (aK): -1 the body, -2 -3 -4 a deck's vein,
// 0 to 8 a rib of the shell
function voiceGeo() {
  const list = [key(groove(JOINT + 0.01, 0.99, 180), -1)];
  const seam = sweep(SEAM, (t) => 0.011 - 0.005 * t, { radial: 4, nseg: 22 });
  list.push(key(metres(seam, 0.34 * PLEN, curve(SEAM).getLength()), -1));
  // the drum's own light: a line in every gap between two staves (it moves on by a whole stave: they stand in the gaps again)
  list.push(key(strip([...Array(STAVES).keys()].map((i) => {
    const a = (i + 0.5) / STAVES * TAU, r = DR * 0.9, c = Math.cos(a) * r, d = Math.sin(a) * r, x = -Math.sin(a) * 0.011, z = Math.cos(a) * 0.011;
    return [-0.92, 0, 0.92].map((h) => [[c - x, h * DH, d - z], [c + x, h * DH, d + z], 0]);
  }), false, (r, t) => TO_DRUM + DH * (1.84 * t - 0.92), [1, 0, 0]).applyMatrix4(drumM), -1));
  for (let d = 0; d < 3; d++) {
    const path = [CROWN, ...V_TIPS[d]];
    const g = metres(sweep(path, 0.015, { radial: 5, nseg: 9 }), PLEN, curve(path).getLength());
    const N = g.attributes.normal, T = new THREE.Vector3(...V_TIPS[d][1]).sub(new THREE.Vector3(...CROWN)).normalize();
    for (let k = 0; k < N.count; k++) N.setXYZ(k, T.x, T.y, T.z);              // (a full core beside the thin groove: its light is held down by facing it away)
    list.push(key(g, -2 - d));
  }
  list.push(ribLight());
  return mergeX(list);
}
const webs = (q) => mergeX(FAN.slice(1).map((f, i) => webbing(fanRib(i, 0.07, 0.985), fanRib(i + 1, 0.07, 0.985), { q, nu: 7, nv: 3, sag: 0.014, sagDir: [0, Math.sin(TILT), Math.cos(TILT)], ties: 0, aK: i })));
function shapes(g) {
  if (g.murWeb) return;
  g.murWeb = webs(1);
  g.murVoice = voiceGeo();
  g.murBell = bellLight();
  g.murScript = scriptGeo();
  g.murMove = mergeX([...movers(1), ...hangers()]);
}

// ---- the moving pieces' places (nothing made: the matrices are written number by number)
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);
// the shell: v.fold[i] how far rib i is tipped back (rad); ribs and tendons, then all that hangs on them (v.hung), each point by
// the rib or the two ribs it lies on
function layShell(v) {
  const F = v.fold, B = v.bones;
  for (let i = 0; i < NR; i++) {
    const c = Math.cos(F[i]), s = Math.sin(F[i]), e = B[i].elements;
    e[5] = c; e[6] = s; e[9] = -s; e[10] = c; e[13] = HY - HY * c + HZ * s; e[14] = HZ - HY * s - HZ * c;
  }
  for (let k = 0; k < 2; k++) {                                       // from the crook's tip to the points of two ribs
    const i = k ? 5 : 3, q = v.tips[k], c = Math.cos(F[i]), s = Math.sin(F[i]), y = q[1] - HY, z = q[2] - HZ, e = B[B_HANG + k].elements;
    const dx = q[0] - TIP[0], dy = HY + y * c - z * s - TIP[1], dz = HZ + y * s + z * c - TIP[2], n = 1 / Math.sqrt(dy * dy + dz * dz);
    e[4] = dx; e[5] = dy; e[6] = dz; e[9] = -dz * n; e[10] = dy * n; e[12] = TIP[0]; e[13] = TIP[1]; e[14] = TIP[2];
  }
  for (let h = 0; h < v.hung.length; h++) {
    const H = v.hung[h], P = H.P, N = H.N, P0 = H.P0, N0 = H.N0, K = H.K, n = K.length;
    for (let j = 0; j < n; j++) {
      const k = K[j];
      if (k < 0) continue;
      const i = k < NR - 1 ? k | 0 : NR - 2, d = F[i] + (F[i + 1] - F[i]) * (k - i), c = Math.cos(d), s = Math.sin(d), o = j * 3, y = P0[o + 1] - HY, z = P0[o + 2] - HZ;
      P[o + 1] = HY + y * c - z * s; P[o + 2] = HZ + y * s + z * c;
      N[o + 1] = N0[o + 1] * c - N0[o + 2] * s; N[o + 2] = N0[o + 1] * s + N0[o + 2] * c;
    }
    H.g.attributes.position.needsUpdate = true; H.g.attributes.normal.needsUpdate = true;
  }
}
// one of the kind's shapes with points of its own, for the ribs to carry
function hang(D, v, w, span) {
  const g = new THREE.BufferGeometry(), A = w.attributes, K = new Float32Array(A.aK.count);
  for (const k of Object.keys(A)) g.setAttribute(k, A[k]);
  g.setIndex(w.index);
  for (const k of ['position', 'normal']) g.setAttribute(k, A[k].clone().setUsage(THREE.DynamicDrawUsage));
  for (let i = 0; i < K.length; i++) K[i] = A.aK.array[i] + (span ? (A.aR.array[i] + 1) / 2 : 0);
  D._own.push(g);
  v.hung.push({ g, P: g.attributes.position.array, N: g.attributes.normal.array, P0: A.position.array, N0: A.normal.array, K });
  return g;
}
// a vein that is cut has no light: its points are drawn together in the crown's knot
function layVeins(v, cut) {
  const { P, P0, K, g } = v.voice;
  for (let j = 0; j < K.length; j++) if (K[j] < -1) for (let c = 0; c < 3; c++) P[j * 3 + c] = cut >> (-2 - K[j]) & 1 ? CROWN[c] : P0[j * 3 + c];
  g.attributes.position.needsUpdate = true;
}
// the claws: about their hinge along the forearm, outward
function layClaws(v) {
  const open = v.s.open, rattle = v.s.rattle;                          // (read here: a number handed on is boxed)
  for (let k = 0; k < 2; k++) {
    const sd = k ? 1 : -1, H = v.hinge[k], a = -sd * (OPEN * open + rattle * (k ? 1 : 0.6)), c = Math.cos(a), s = Math.sin(a), e = v.bones[B_CUFF + k].elements;
    e[0] = c; e[1] = s; e[4] = -s; e[5] = c; e[12] = H[0] - H[0] * c + H[1] * s; e[13] = H[1] - H[0] * s - H[1] * c;
  }
}

// the drum about the pipe: on by a stave for every phrase that has come to it; its pen rides clear of it, and bears down while
// one passes (q: the staves told, the staves turned, the pen: numbers in their own array, so nothing is boxed)
function layDrum(v, f) {
  const q = v.drumS, w = v.s.front - TO_DRUM, k = f.dt * 3.5 / (1 + f.dt * 3.5), l = f.dt * 7 / (1 + f.dt * 7);
  q[1] += (q[0] - q[1]) * k;
  q[2] += ((w > -0.5 && w < 0.9 ? 1 : 0) - q[2]) * l;
  const a = q[1] * TAU / STAVES, b = 0.16 * (q[2] - 1), ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), A = v.drum.elements, B = v.pen.elements;
  A[0] = ca; A[2] = -sa; A[8] = sa; A[10] = ca; B[0] = cb; B[1] = sb; B[4] = -sb; B[5] = cb;
  v.bones[B_DRUM].multiplyMatrices(drumM, v.drum).multiply(v.drumB);
  v.bones[B_PEN].multiplyMatrices(drumM, v.pen).multiply(v.penB);
}

const KIND = {
  tier: 'standard', at: [0, 1.1, -0.2], far: true, batch: true,
  seats: [seat(SX, SY, SZ)], pose: 'murmur',
  standin: { on: 'speak', off: 'silence', night: 'doze', mix: [['silence', 0.2]] },
  demo: { st: { ph: 3, hope: 0.1, cut: 0, say: 4 }, st2: { ph: 9, hope: 0.8, cut: 1, say: 4 }, occ: 1 },
  reads: ['ph', 'hope', 'cut', 'say'],                                // (no `palette`: its light is thin lines on pale bone, and by night the bone shows the hall's green)
  budget: { draws: 9, drawsFar: 4, tris: 14000 },
  view: [1.35, 4.3, 0.06, 0.62, 2.5], detail: [-0.35, 1.3, -0.55, 1.75, 0.75, 0.1], cam: [4.2, 1.7, -0.12],
  beacons: [[PIPE[0][0], PIPE[0][1], PIPE[0][2], 0.45, VIOLET, (d) => (0.12 * alive(d) + 0.95 * talkOf(d)) * d.glowK],
    [CROWN[0], CROWN[1], CROWN[2], 0.55, VIOLET, (d) => (0.1 * alive(d) + 0.7 * talkOf(d)) * d.glowK]],
  pick: [[-1.4, 0, -1.2, 0.5, 2.9, 0.5]],
  // a unit's hands: on the horn's bend, the point nearest where it stands (her side of the machine is never theirs)
  service: { service: ['probe', [-0.74, 0.88, -0.98], 'wand'], _: ['tend', [-0.74, 0.88, -0.98]] },
  sound: { r: 12, fn: 'murmur' },

  parts(q) {
    const far = q < 0.7, m = far ? 0.45 : 0.68, bone = [], chitin = [], sinew = [];
    // the crook: vertebrae on a dark cord, thinning to its tip; roots over the floor; a limb of the same root under the seat
    if (far) bone.push(sweep(CROOK, (t) => 0.1 - 0.05 * t, { radial: 5, segs: 7 }));
    else {
      const sp = spineColumn(CROOK, { q: 0.45, pitch: 0.29, scale: (t) => 1.2 - 0.62 * t, vert: { r: 0.084, h: 0.14, proc: 0.17, trans: 0.07 }, back: [-1, 0, 0.3], seed: 3 });
      bone.push(sp.bone); sp.discs.dispose(); chitin.push(sweep(CROOK, (t) => 0.072 - 0.042 * t, { radial: 7, segs: 7 })); if (sp.ligament) sinew.push(sp.ligament);
    }
    bone.push(boneKnot(TIP, 0.052, { q: far ? 0.45 : 0.6, seed: 17 }), ribBand([TIP, [SX, 2.73, -0.1], [SX, 2.66, -0.17], [SX, 2.6, -0.15]], 0.026, { q: m, segs: 16, radial: 5, tip: 0.15 }));
    chitin.push(rootFlare([-1.0, 0, 0.06], [0, 1, 0], 0.12, { q: far ? 0.4 : 0.6, seed: 11, spread: 2.2, h: 0.36, roots: 5 }));
    chitin.push(sweep([[-1.06, 0.32, 0.13], [-0.82, 0.26, 0.1], [-0.52, 0.2, 0.0], [-0.24, 0.2, -0.06]], (t) => 0.1 + 0.05 * t, { q: m, radial: 8, segs: 9, profile: FLAT(1.1) }));
    // the plinth: three bands of carapace over the anchor's block, bone at their edges; out of it the neck she sits on
    const PX = -0.1, PZ = -0.1, prof = [[0.42, 0], [0.4, 0.05], [0.36, 0.09], [0.405, 0.2], [0.41, 0.235], [0.345, 0.265], [0.345, 0.33], [0.32, 0.345], [0.29, 0.38]];
    chitin.push(squared(prof, { seg: far ? 14 : 20, q: 1 }, PX, PZ, 1, 1));
    chitin.push(squared(far ? [[0.36, 0.34], [0.29, 0.48], [0.24, 0.62]] : [[0.36, 0.34], [0.335, 0.4], [0.292, 0.412], [0.302, 0.468], [0.27, 0.482], [0.285, 0.54], [0.243, 0.552], [0.246, 0.614], [0.22, 0.624]], { seg: far ? 10 : 16, q: 1 }, SX, SZ + 0.035, 1, 0.6));
    // (three long ribs come out of the root and close round the bands: the seat is held, not stood on legs)
    const hug = (z, y0, y1, end, w) => {
      const e = 0.42;
      bone.push(ribBand([[-0.98, y0 - 0.04, 0.06 + z * 0.03], [-0.6, y0, PZ + z * 0.36], [-0.32, (y0 * 2 + y1) / 3, PZ + z * (e + 0.015)], [0.04, (y0 + y1 * 2) / 3, PZ + z * (e + 0.01)], [end * 0.93, y1, PZ + z * (e - 0.06)], [end, y1 + 0.01, PZ + z * 0.16]],
        w, { q: m, segs: 9, radial: 6, tip: 0.25, up: [0, 1, 0] }));
    };
    hug(-1, 0.15, 0.2, 0.34, 0.04); hug(-1, 0.32, 0.37, 0.31, 0.03); hug(1, 0.24, 0.36, 0.34, 0.034);
    // the seat: a hide of sinew laced between two bones, over three ribs; nothing of a cushion
    const side = (s, z) => [SX + s * (0.226 + 0.014 * Math.sin((z + 0.15) * 9)), SY - 0.012, SZ + z];
    const zs = [-0.135, -0.05, 0.05, 0.14, 0.205];
    sinew.push(webbing(zs.map((z) => side(-1, z)), zs.map((z) => side(1, z)), { q: 1, nu: far ? 5 : 15, nv: far ? 3 : 6, sag: 0.016, sagDir: [0, -1, 0], ties: 4, flip: true }));
    for (const s of [-1, 1]) bone.push(ribBand([-0.15, -0.05, 0.05, 0.14, 0.215].map((z) => { const p = side(s, z); return [p[0], p[1] - 0.004, p[2]]; }), 0.017, { q: m, segs: 22, radial: 6, tip: 0.6 }));
    if (!far) for (const z of [-0.09, 0.02, 0.13]) bone.push(ribBand([[SX - 0.235, SY - 0.02, SZ + z], [SX, SY - 0.038, SZ + z - 0.02], [SX + 0.235, SY - 0.02, SZ + z + 0.01]], 0.018, { q: m, segs: 10, radial: 5, tip: 0.7 }));
    // the step under her feet, a scale of the plinth drawn out: it falls away forward, for a tall woman's soles lie lower
    const sy = (z) => 0.434 - 0.4 * (-0.44 - z), row = (z, k, dy = 0) => [-1, -0.55, 0, 0.55, 1].map((u) => [SX + u * 0.27 * k, sy(z) + dy - 0.022 * u * u, z + 0.05 * u * u]);
    chitin.push(webbing(row(-0.425, 0.8, -0.05), row(-0.735, 1, -0.006), { q: far ? 0.45 : 0.8, nu: 12, nv: 4, sag: 0.02, sagDir: [0, 1, 0] }));
    chitin.push(webbing(row(-0.735, 1, -0.006), [-1, -0.55, 0, 0.55, 1].map((u) => [SX + u * 0.2, 0.2, -0.5 + 0.05 * u * u]), { q: far ? 0.45 : 0.8, nu: 12, nv: 4, sag: 0.05, sagDir: [0, 0, 1] }));
    [[-0.735, 1.02, 0.021], [-0.64, 0.97, 0.015], [-0.545, 0.9, 0.013]].forEach(([z, k, w], i) => { if (!far || !i) bone.push(ribBand(row(z, k), w, { q: m, segs: 14, radial: 6, tip: 0.6, up: [0, 0, 1] })); });
    // the plate at her back, calm and dark, scooped, square-shouldered; ribs from the crook grip it, three of three lengths, one mended
    chitin.push(shell(far ? 4 : 10, far ? 3 : 6));
    for (const sd of [-1, 1]) bone.push(ribBand([0, 0.2, 0.4, 0.55, 0.7, 0.85, 1].map((t) => shellAt(sd, t)), 0.02, { q: m, segs: 8, radial: 5, tip: 0.9, up: [sd, 0, 0] }));
    bone.push(ribBand([-1.04, -0.6, -0.2, 0.2, 0.6, 1.04].map((u) => shellAt(u, 1)), 0.034, { q: m, segs: 16, radial: 6, tip: 0.8, up: [0, 0, -1] }));
    // the knot all the shell's ribs come from, on a stem out of the yoke and two struts from its ends
    const knot = [SX, HY, HZ], yoke = shellAt(0, 1);
    bone.push(boneKnot(knot, 0.082, { q: far ? 0.45 : 0.7, seed: 51 }), ribBand([yoke, [SX, yoke[1] + 0.05, 0.32], knot], 0.05, { q: m, segs: 16, radial: 6, tip: 0.8, up: [1, 0, 0] }));
    for (const s of [-1, 1]) { const e = shellAt(s * 0.9, 1); bone.push(ribBand([e, [SX + s * 0.2, HY - 0.02, 0.36], [SX + s * 0.05, HY, HZ + 0.02]], 0.022, { q: m, segs: 12, radial: 5, tip: 0.6 })); }
    if (!far) for (const sd of [-1, 1]) sinew.push(sweep([0.06, 0.3, 0.5, 0.72, 0.94].map((t) => { const p = shellAt(sd * (0.7 - 0.1 * t), t); return [p[0], p[1], p[2] + 0.006]; }), 0.015, { q: m, radial: 4, segs: 7 }));
    const RB = [[0.33, 0.9, 0.33, 0.034], [0.47, 1.22, 0.35, 0.03]];
    RB.forEach(([t, y, x, w], i) => {
      const a = at(CC, t), b = Math.min(0.46, backZ(y - 0.36) + 0.075), path = [a, [-0.74, (a[1] + y) / 2 + 0.05, Math.max(b, 0.36)], [SX - 0.12, y + 0.03, b + 0.01], [SX + x - 0.02, y - 0.02, b - 0.04], [SX + x + 0.03, y - 0.07, b - 0.1]];
      bone.push(ribBand(path, w, { q: m, segs: 8, radial: 6, tip: 0.35, up: [0, 1, 0] }), boneKnot(a, 0.075, { q: 0.35, seed: 30 + i }));
      if (i === 1 && !far) sinew.push(tendonWrap(path, 0.32, 0.42, w * 0.9, { q: 0.5, turns: 3 }));
    });
    const arm = at(CC, 0.52);
    bone.push(ribBand([arm, [-0.8, 1.86, 0.44], [-0.45, 1.77, 0.455], [SX, HY, HZ + 0.05]], 0.036, { q: m, segs: 9, radial: 6, tip: 0.8, up: [0, 1, 0] }), boneKnot(arm, 0.075, { q: 0.35, seed: 32 }));
    // the arms: out of the plinth, up outside her knees, over to a scale under each palm with the claws' hinge on its edge
    for (const s of [-1, 1]) {
      const X = (d) => SX + s * d, py = SY + GRIP.y - 0.128, pz = SZ + GRIP.z, H = hinge(s);
      const path = [[X(0.4), 0.17, SZ + 0.0], [X(0.535), 0.35, SZ - 0.1], [X(0.55), 0.64, SZ - 0.22], [X(0.5), py - 0.05, pz + 0.05], [X(0.4), py - 0.022, pz + 0.01]];
      chitin.push(sweep(path, (t) => 0.05 - 0.02 * t, { q: m, radial: 7, segs: 13, profile: FLAT(0.72) }));
      chitin.push(sweep([[X(0.44), py - 0.018, pz + 0.05], [X(GRIP.x + 0.04), py - 0.016, pz + 0.012], [X(GRIP.x - 0.05), py - 0.016, pz - 0.012], [X(GRIP.x - 0.1), py - 0.022, pz - 0.02]], (t) => 0.082 * Math.pow(Math.max(0.05, Math.sin(Math.PI * (0.2 + 0.74 * t))), 0.6), { q: m, radial: 8, segs: 26, profile: FLAT(0.2), up: [0, 0, 1], cap: true }));
      bone.push(ribBand([[X(0.42), 0.2, SZ + 0.05], [X(0.58), 0.4, SZ - 0.06], [X(0.595), 0.66, SZ - 0.18], [X(0.55), py - 0.02, pz + 0.07], H], 0.021, { q: m, segs: 11, radial: 5, tip: 0.5 }));
      if (!far) bone.push(boneKnot([H[0] + s * 0.012, H[1] - 0.012, H[2]], 0.034, { q: 0.4, seed: 60 + s }));
    }
    // the horn's pipe: ringed, climbing the crook, braced to it, collared at the crown; the bone cup the bell turns in
    bone.push(sweep(part(CP, JOINT - 0.004, BELL + 0.02, 6), (t) => (pipeR(JOINT + (BELL + 0.02 - JOINT) * t) + 0.004) * (1 + 0.7 * Math.exp(-t * 14)), { q: far ? 0.6 : 1, radial: far ? 6 : 12, ts: far ? [0, 0.3, 1] : [0, 0.06, 0.16, 0.35, 0.65, 1] }));
    const run = part(CP, BELL - 0.02, 1, 12), pipe = conduit(run, 0.047, { q: far ? 0.3 : 0.5, ribs: 6, collarEvery: far ? 9 : 0.6, flare: [0, 0.5], spines: 0, seed: 9 });
    chitin.push(pipe.sheath); if (pipe.collars) bone.push(pipe.collars);
    if (!far) bone.push(boneClamp(PIPE, 0.8, 0.055, { q: 0.4, to: at(CC, 0.6) }), boneKnot(J, 0.052, { q: 0.45, seed: 23 }));
    // the drum's bed: a dark cheek at each end, both braced to the crook, and the arm that carries the pen
    for (const h of [-1, 1]) {
      chitin.push(latheX([[0.05, h * (DH + 0.075)], [0.085, h * (DH + 0.05)], [DR + 0.003, h * (DH + 0.032)], [DR - 0.007, h * (DH + 0.014)], [0.05, h * (DH + 0.012)]].sort((a, b) => a[1] - b[1]), { seg: far ? 7 : 12, q: 1 }).applyMatrix4(drumM));
      const p = new THREE.Vector3(-0.1, h * (DH + 0.04), 0).applyMatrix4(drumM), c = at(CC, h < 0 ? 0.4 : 0.53);
      bone.push(ribBand([[p.x, p.y, p.z], [(p.x + c[0]) / 2 - 0.04, (p.y + c[1]) / 2, (p.z + c[2]) / 2], c], 0.026, { q: m, segs: 12, radial: 5, tip: 0.8 }));
    }
    bone.push(ribBand([[0.1, -DH - 0.05, 0], [0.2, -DH + 0.01, 0], [0.275, 0, 0], PEN], 0.028, { q: m, segs: 14, radial: 5, tip: 0.8, up: [0, 0, 1] }).applyMatrix4(drumM));
    chitin.push(sweep(LIMB, (t) => 0.062 - 0.03 * t, { q: m, radial: 7, segs: 10 }));
    bone.push(ribBand(LIMB.map((p) => [p[0] - 0.02, p[1], p[2] - 0.045]), 0.026, { q: m, segs: 9, radial: 5, tip: 0.5, up: [0, 0, -1] }));
    bone.push(boneKnot(CROWN, 0.1, { q: far ? 0.45 : 0.6, seed: 14 }));
    if (!far) sinew.push(webbing([LIMB[1], LIMB[2], LIMB[3]], [[-1.07, 0.42, 0.1], [-1.12, 0.8, 0.12], at(CP, 0.5)], { q: 0.8, nu: 10, nv: 3, sag: 0.07, sagDir: [1, 0, 0], ties: 3 }));
    // the three veins' cages: collars and two cords round the light, rooted in the wall
    V_TIPS.forEach((tip, d) => {
      const path = [CROWN, ...tip], end = tip[1];
      if (!far) for (let i = 0; i < 4; i++) { const t = 0.2 + 0.19 * i; bone.push(sweep(part(curve(path), t - 0.02, t + 0.02, 2), (u) => 0.03 + 0.014 * Math.sin(u * Math.PI), { radial: 6, ts: [0, 0.5, 1], q: 1 })); }
      for (let k = 0; k < (far ? 1 : 2); k++) sinew.push(sweep(path, 0.008, { q: m, radial: 4, segs: 8 }).translate(0.027 * (k ? 1 : -1), 0.012, -0.016));
      chitin.push(rootFlare(end, [0.3, 0, -1], 0.035, { q: far ? 0.3 : 0.45, seed: 40 + d, h: 0.1, spread: 2.6 }));
    });
    // (far off nothing of it moves: the shell with its skin, the drum, the bell and the claws go with the static body, so only the light is drawn apart)
    if (far) { for (const g of movers(q)) { g.deleteAttribute('aK'); bone.push(g); } chitin.push(webs(0.3)); }
    return { base: { bone, chitin, sinew } };
  },

  build(D, dev, v) {
    const S = D.S, G = S.g;
    shapes(G);
    v.voiceC = new THREE.Color(); v.hueC = rawCol(0, 0, 0); setHex(v.hueC, VIOLET, VIOLET); v.warmC = new THREE.Color(); v.col = new THREE.Color(); v.colH = new THREE.Color();
    setHex(v.voiceC, dev.cfg && dev.cfg.vein, VIOLET); setHex(v.warmC, dev.cfg && dev.cfg.warm, GOLD); v.col.copy(v.voiceC); v.colH.copy(v.hueC); v.cv = v.cw = null;
    const near = D._nearGroup(v, v.grp);
    // every bone that moves, in one draw
    v.bones = []; for (let i = 0; i < 24; i++) v.bones.push(new THREE.Matrix4());
    v.moveDv = Object.assign({}, dev.u, { uBones: v.bones, uGlowC: v.colH });      // (its seams in the machine's own light, not the hive's)
    D._mesh(G.murMove, S.m.mv('bone', 'SKIN'), v.moveDv, near).frustumCulled = false;
    v.hinge = [hinge(-1), hinge(1)]; v.fold = new Float64Array(NR); v.hung = []; v.tips = [fanAt(3, 0.98), fanAt(5, 0.98)];
    v.drumS = new Float64Array(3); v.drum = new THREE.Matrix4(); v.pen = new THREE.Matrix4().makeTranslation(PEN[0], PEN[1], PEN[2]);
    v.drumB = drumM.clone().invert(); v.penB = new THREE.Matrix4().makeTranslation(-PEN[0], -PEN[1], -PEN[2]).multiply(v.drumB);
    // the shell's skin (its own points: they follow the ribs), grey as old hide; no light of its own but what the ribs' give it
    const own = hang(D, v, G.murWeb, true);
    v.webDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.3, 0.285, 0.25), uAlpha: 0.94, uVeinC: rawCol(0.17, 0.15, 0.13), uVein: 0.4, uInnerC: v.colH, uInner: 0, uSeed: dev.seed % 11, uPh: 0, uAmp: 0, uK: 2 });
    for (const [k, o] of [['membB', 8], ['membF', 9]]) { const h = D._mesh(own, S.m.mv(k, 'BREATHE'), v.webDv, near); h.renderOrder = o; h.frustumCulled = false; }
    // the voice's light: in the bell, which turns, and in the body: which veins are in it goes by the cut bits
    const light = () => ({ uColor: v.col, uI: 0, uSpeed: 0.35, uSpacing: 1.6, uWidth: 0.3, uAmp: 0.25, uFront: -9, uFrontW: 0.32, uInner: 0, uTyped: 0 });
    v.lightDv = light();
    v.cut = c01(dev.st.cut / 7) * 7 | 0;
    { const h = D._mesh(hang(D, v, G.murVoice), S.m.vein, v.lightDv, v.grp); h.renderOrder = 10; h.frustumCulled = false; }
    v.voice = v.hung[v.hung.length - 1]; layVeins(v, v.cut);
    v.bell = new THREE.Group(); v.bell.position.set(J[0], J[1], J[2]); v.bell.rotation.order = 'YXZ'; near.add(v.bell);
    v.bellDv = light(); D._mesh(G.murBell, S.m.vein, v.bellDv, v.bell).renderOrder = 10;
    v.back = new THREE.Matrix4().makeTranslation(-J[0], -J[1], -J[2]);
    v.scriptDv = { uColor: v.colH, uI: 0, uScroll: 0, uCells: CELLS, uTw: 0.08, uSeed: dev.seed % 17, uWordN: 0 };
    { const h = D._mesh(hang(D, v, G.murScript), S.m.glyph, v.scriptDv, near); h.renderOrder = 10; h.frustumCulled = false; }
    v.s = { swell: 0.01, front: -9.01, run: 0.01, warm: 0.01, talk: 0.01, lift: 0.01, laid: -1.01, script: 0.01, scroll: 0.01, breath: 0.01, vis: 0.99, yaw: 0.31, tilt: 0.01, open: 0.99, say: 0.01, live: 0.99, rattle: 0.01, kept: 0, sent: 0 };
    v.ph = dev.st.ph | 0;
    layShell(v); v.s.open = 1; v.s.rattle = 0; layClaws(v); layDrum(v, { dt: 0 });
  },

  // (cut into short pieces, everything handed on through fields of v.s: a number passed along is boxed every frame)
  frame(D, dev, v, f) {
    const s = v.s;
    const e = f.occ[0], hold = e && e.last ? e.last.hold : null, there = dev.occ && dev.occ[0] ? 1 : 0;
    const up = hold && hold.cw > 0.5 ? 1 : 0, rest = hold && hold.rs > 0.5 ? 1 : 0, mute = hold && hold.m === 'silence' ? 1 : 0, low = hold && hold.m === 'sag' ? 1 : 0;
    // how much voice is in the horn: the server's own word (st.say, quarters), nothing where nobody sits or the machine stands
    // still; what her hold shows sooner than the tile is believed at once
    s.say = up || rest || mute ? 0 : sayOf(dev);
    s.live = alive(dev);
    this._voice(D, dev, v, f);
    this._colour(dev, v, f);
    pulseStep(dev, 0.16, f);
    this._light(D, dev, v, f);
    if (!f.full) return;
    this._move(v, f, there, up, rest, mute || low, hold);
    this._script(dev, v, f);
    layDrum(v, f);
    // the throat's light on her face
    const m = D._model(e);
    if (!m) return;
    if (s.say > 0) D._raise(m, 0.45); else D._raise(m, 0.32);              // (constants: a number worked out here is boxed every frame)
  },

  // a phrase: the bell swells (0.3 s) and settles (1.2 s); a front leaves it and runs the rings, the drum, the crown, the veins.
  // Where it passes the drum a stave is written; where it comes to the wall it goes on through the deck's own conduits, once a
  // phrase, while there is voice in the horn and its own deck's vein is whole
  _voice(D, dev, v, f) {
    const s = v.s, dt = f.dt, ph = dev.st.ph | 0;
    if (ph !== v.ph) { v.ph = ph; if (s.say > 0) { s.run = 1.5; if (s.front < -1 || s.front > 2) { s.front = -0.35; s.kept = 0; s.sent = 0; } } }
    if (s.run > 0) s.run -= dt;
    const rise = s.run > 1.2 ? 1 : 0;
    s.swell += (rise - s.swell) * (1 - Math.exp(-dt * (rise ? 9 : 2.6)));
    if (s.front > -1) {
      s.front += 2.4 * dt;
      if (!s.kept && s.front >= TO_DRUM) { s.kept = 1; v.drumS[0] += 1; }
      if (!s.sent && s.front >= TO_WALL) { s.sent = 1; if (s.say > 0 && !(dev.st.cut & 2)) D.wave(dev, WALL, 3, s.say > 0.6 ? 1 : 0.5); }
      if (s.front > PLEN + 1.6) s.front = -9.01;
    }
    s.talk += ((s.say > 0 ? talkAt(s.say) + 0.45 * s.swell : 0) - s.talk) * (1 - Math.exp(-dt * (s.say > 0 ? 3 : 1.6)));
  },

  // whose words: the hive's hue or gold, her own (the player reads it; the hive only hears that there is a voice). The veins'
  // colour is the Looks' `vein`; the lights on the shell's ribs and the script take the Looks' light hue (its default, till a player
  // sets one: the hive's own glow is not this machine's)
  _colour(dev, v, f) {
    const s = v.s, cfg = dev.cfg, hope = k01(dev.st.hope);
    if (cfg && cfg.vein !== v.cv) { v.cv = cfg.vein; setHex(v.voiceC, v.cv, VIOLET); }
    if (cfg && cfg.warm !== v.cw) { v.cw = cfg.warm; setHex(v.warmC, v.cw, GOLD); }
    s.warm += ((hope >= 0.5 ? 1 : 0.25 * hope) - s.warm) * (1 - Math.exp(-f.dt * 1.1));
    const c = v.col, h = v.colH, a = v.voiceC, g = cfg && cfg.lk_hue ? dev.u.uGlowC : v.hueC, b = v.warmC, w = s.warm;
    c.r = a.r + (b.r - a.r) * w; c.g = a.g + (b.g - a.g) * w; c.b = a.b + (b.b - a.b) * w;
    h.r = g.r + (b.r - g.r) * w; h.g = g.g + (b.g - g.g) * w; h.b = g.b + (b.b - g.b) * w;
  },

  // the light: an ember when there is no voice, what is between is the voice's own swell; a vein cut or mended: the light
  // sinks, the vein leaves it or comes back, the light rises. The shell's skin trembles with her voice
  _light(D, dev, v, f) {
    const s = v.s, dt = f.dt, cfg = dev.cfg, cut = (dev.st.cut | 0) & 7, run = s.say > 0 ? dev.pwK : 0;
    s.vis += ((cut === v.cut ? 1 : 0) - s.vis) * (1 - Math.exp(-dt * 7));
    if (cut !== v.cut && s.vis < 0.06) { v.cut = cut; layVeins(v, cut); }
    const L = v.lightDv, M = v.bellDv, k = 0.4 + 0.6 * run, br = (0.94 + 0.06 * Math.sin(dev.ph)) * dev.glowK;
    const lit = (0.13 * s.live + (2.1 * s.talk + 0.8 * s.swell) * k) * br, fr = s.front > -1 && run > 0 ? 0.7 * dev.glowK : 0;
    L.uI += glowStep(lit * s.vis - L.uI); L.uFront = s.front; L.uInner += glowStep(fr * s.vis - L.uInner);
    M.uI += glowStep(lit - M.uI); M.uFront = s.front; M.uInner += glowStep(fr - M.uInner);
    s.breath += (0.004 + 0.008 * run + 0.006 * s.swell - s.breath) * (1 - Math.exp(-dt * 2));
    const W = v.webDv;
    W.uPh = dev.ph * 1.5; W.uAmp = s.breath;
    W.uInner += glowStep(0.07 * s.talk * dev.glowK * k - W.uInner);
    W.uVein = 0.4 + 0.6 * (cfg && Number.isFinite(cfg.sheen) ? cfg.sheen : 0.5);              // (the Looks' veins of the shell)
  },

  // the script: it moves as she reads, stands when she does not, pales when the words are hers
  _script(dev, v, f) {
    const s = v.s, dt = f.dt, w = s.warm, S = v.scriptDv;
    s.script += ((s.say > 0 ? 0.85 - 0.5 * w : 0.1 * s.live) - s.script) * (1 - Math.exp(-dt * 1.5));
    if (s.say > 0) s.scroll += dt * (0.5 + 1.4 * s.swell) * (1 - 0.8 * w) * dev.pwK;
    if (s.scroll > CELLS * 16) s.scroll -= CELLS * 16;
    S.uScroll = s.scroll; S.uI += glowStep(s.script * dev.glowK - S.uI);
  },

  // the machine's own movements: the shell's ribs tip back one after another, the middle one first; the bell turns in its cup; the claws
  _move(v, f, there, up, rest, near, hold) {
    const s = v.s, dt = f.dt, want = up ? 1 : there ? 0 : 0.3, step = dt * 0.55, d = want - s.lift;
    s.lift += d > step ? step : d < -step ? -step : d;
    if (Math.abs(s.lift - s.laid) > 1e-4) {
      s.laid = s.lift;
      for (let i = 0; i < NR; i++) { const x = k01(s.lift * 1.8 - (i < 4 ? 4 - i : i - 4) * 0.2); v.fold[i] = UP * x * x * (3 - 2 * x); }
      layShell(v);
    }
    const yaw = up ? 1.1 : rest ? 0.5 : !there ? 0.3 : near ? -0.13 : 0, k = 1 - Math.exp(-dt * 1.5);
    s.yaw += (yaw - s.yaw) * k; s.tilt += ((up ? -0.25 : rest ? -0.12 : 0) - s.tilt) * k;
    const o = v.bell, z = 1 + 0.02 * s.swell;
    o.rotation.y = s.yaw; o.rotation.x = s.tilt; o.scale.x = z; o.scale.y = z; o.scale.z = z;
    o.updateMatrix(); v.bones[B_BELL].multiplyMatrices(o.matrix, v.back);
    s.open += ((there ? 0 : 1) - s.open) * (1 - Math.exp(-dt * 3));
    s.rattle += ((hold && hold.sg > 0.3 ? 0.05 : 0) - s.rattle) * (1 - Math.exp(-dt * 4));
    layClaws(v);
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

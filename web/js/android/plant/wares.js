// What the great works of a metropolis make of people, and what is on its way to being that (sentient/androids/plant/stations2.py WARES): the shapes of it, as it lies on a
// belt (cargo.js), as a machine puts it together (st2_*.js), and as it stands in somebody's house (fixtures of the same names: ../wares_live.js).
//
//   WARE[name](K, r, o)   drawn into a Kit, in sixteenths, standing on the ground, looking along -z
//   Q                     the finishes that hands and limbs are drawn in (yard.js)
import { KIND, PAT, fin, withPat, lerp, clamp, TAU, M, G, HOTC } from './rig.js';
import { hand, limb, femur } from '../yard.js';

export const SKINS = ['#c6bdae', '#a07a63', '#b99a86', '#4e3a31', '#686d71', '#85682f', '#2e2f34', '#a98a76', '#6e3028', '#4d5954'];
const wood = fin('#6a4a2c', { k: KIND.wood ?? KIND.paint, gloss: 0.08, pat: [PAT.strand ?? 0, 2, 0.5, 0] }), wood2 = fin('#4a3320', { gloss: 0.06 });
export const Q = { dull: M.dull, steel: M.steel, rub: M.rubber, gum: fin('#8a4640', { k: KIND.rubber, gloss: 0.7 }), raw: fin('#7c211c', { k: KIND.rubber, gloss: 0.85 }), copper: M.copper, dk: M.iron2, hole: M.black, gold: M.brass, tooth: fin('#cfc39c', { k: KIND.porc, gloss: 0.5 }) };
export const skin = (hex) => fin(hex, { k: KIND.rubber, gloss: 0.34, paint: 0.55 }), RED = fin('#a8322a', { k: KIND.rubber, gloss: 0.5, pat: [PAT.rib, 0.8, 0.35, 0] }), AMBER = M.glow('#ffb24a'), ENAM = fin('#0d0c10', { k: KIND.glass, gloss: 0.96 });

export const WARE = {
  // what somebody spoke with: a reed in a brass box, a windpipe, two cords still pulling
  vox(K, r) {
    K.box(0, 1.6, 0, 4.4, 3.2, 3.4, M.brass, { ch: 0.4 }); K.box(0, 1.7, -1.8, 3, 1.5, 0.3, M.black, { ch: 0.1 }); for (let i = 0; i < 5; i++) K.box(-1.1 + i * 0.55, 1.7, -2, 0.3, 1.2 - Math.abs(i - 2) * 0.2, 0.2, AMBER, { ch: 0 });
    K.tube([[0, 2.8, 0.6], [0.3, 4.6, 1], [-0.2, 6.6, 1.8], [0.4, 8.4, 2.2]], (t) => 1.1 - 0.2 * t, RED, { seg: 6 }); for (const s of [-1, 1]) K.tube([[s * 1.8, 1.4, 1.4], [s * 2.8, 0.7, 3 + r()], [s * 2 + r(), 0.5, 5 + r() * 2]], 0.34, M.sinew, { seg: 4 });
  },
  // red cord off a leg or an arm, wound
  cord(K, r) { for (let i = 0; i < 6; i++) K.ring(r() * 0.6 - 0.3, 0.9 + i * 0.82, r() * 0.6 - 0.3, 4.4 - i * 0.16, 0.74, RED, { r: [r() * 0.12, 0, r() * 0.12], seg: 5 }); K.box(0, 2.6, 0, 1.2, 5.6, 9.4, M.dull, { ch: 0.2 }); K.tube([[4.2, 5, 0], [6, 4.4, 1.6], [7.4, 1.4, 1.2], [8.6, 0.5, 2.6]], 0.6, RED, { seg: 5 }); },
  // nailed up.  o.t: what it says on it
  crate(K, r, o = {}) {
    const w = 11, h = 9, d = 9; K.box(0, h / 2, 0, w - 1, h - 0.6, d - 1, wood2, { ch: 0 }); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { K.box(0, 1.2 + i * 2.3, s * (d / 2 - 0.2), w, 1.9, 0.5, wood, { ch: 0.08 }); K.box(s * (w / 2 - 0.2), 1.2 + i * 2.3, 0, 0.5, 1.9, d - 0.6, wood, { ch: 0.08 }); }
    for (const a of [-1, 1]) for (const b of [-1, 1]) K.box(a * (w / 2 - 0.4), h / 2, b * (d / 2 - 0.4), 1.4, h, 1.4, wood, { ch: 0.1 }); for (let i = 0; i < 4; i++) K.box(-3.9 + i * 2.6, h + 0.2, 0, 2.3, 0.5, d, wood, { ch: 0.08, r: [0, (r() - 0.5) * 0.03, 0] }); for (const a of [-1, 1]) for (const b of [-1, 1]) K.disc(a * 4.6, h + 0.55, b * 3.6, 0.34, M.steel, { r: [-Math.PI / 2, 0, 0], th: 0.2, n: 6 });
    if (o.t) K.text(o.t, 0, 5.2, -d / 2 - 0.1, 0.34, M.black, {}); K.box(3.8, 2, -d / 2 - 0.05, 1.6, 1.6, 0.1, M.red, { ch: 0 }); for (let i = 0; i < 7; i++) K.rod([(r() - 0.5) * 9, h - 0.1, (r() < 0.5 ? -1 : 1) * d * 0.5], [(r() - 0.5) * 9, h - 1 + r() * 2, (r() < 0.5 ? -1 : 1) * (d * 0.5 + 0.8)], 0.1, fin('#c9b46a', { gloss: 0.05 }));
  },
  // the back of a mask: what it was held on by, and where the wires went
  backing(K, r, w = 7, h = 9) { K.lathe([[h, w * 0.3, 1.2], [h * 0.8, w * 0.46, 1.6], [h * 0.4, w * 0.48, 1.6], [h * 0.12, w * 0.34, 1.3], [0, w * 0.2, 1]], fin('#5a2a24', { k: KIND.rubber, gloss: 0.6 }), { cap: true, sides: 12 }); for (let i = 0; i < 7; i++) { const a = r() * TAU, x = Math.sin(a) * w * 0.34, y = h * 0.5 + Math.cos(a) * h * 0.36; K.tube([[x, y, 1], [x * 1.2, y - 1 - r() * 2, 2.2 + r()], [x * 1.1 + r() - 0.5, y - 3 - r() * 3, 2 + r() * 2]], 0.16, i % 3 ? M.sinew : M.copper, { seg: 4 }); } },
  // ---- finished
  // eight throats over a pair of lungs, and somewhere to put one's hands
  organ(K, r, o = {}) {
    const n = o.n ?? 8; K.box(0, 1, 0, 15, 2, 9, M.iron, { ch: 0.4 }); K.box(0, 5.4, 1.6, 14, 7, 5, wood2, { ch: 0.5 }); for (const s of [-1, 1]) K.box(s * 6.9, 7, 0, 1.4, 12, 8, wood, { ch: 0.3 }); K.box(0, 7, -3, 12.6, 0.8, 3.6, wood, { ch: 0.2 });
    for (let i = 0; i < 10; i++) K.box(-5.4 + i * 1.2, 7.7, -3.4, 1.0, 0.6, 3, fin('#cfc39c', { k: KIND.porc, gloss: 0.5 }), { ch: 0.1 }); for (let i = 0; i < 7; i++) if (i !== 2 && i !== 6) K.box(-4.8 + i * 1.2, 8.1, -2.9, 0.6, 0.6, 2, M.black, { ch: 0.05 });
    for (let i = 0; i < n; i++) { const x = -5.25 + i * 1.5, h = 7 + 5.4 * Math.sin((i + 0.5) / 8 * Math.PI); WARE.pipe(K, x, 9, 2, h, SKINS[(i * 3 + 1) % SKINS.length], r); }
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) K.tube([[s * 0.3, 2.6 + i * 1.3, -1.2], [s * 2.6, 2.4 + i * 1.3, -2.2], [s * 5.2, 2.8 + i * 1.3, -1], [s * 5.6, 3 + i * 1.3, 0.6]], 0.36, M.bone, { seg: 4 });
  },
  // one of them: a throat in brass, with somebody's mouth to it
  pipe(K, x, y, z, h, hex, r) { const f = skin(hex); K.lathe([[y + h, 0.62, 0.62, x, z], [y + 3, 0.7, 0.7, x, z], [y + 1.2, 0.5, 0.5, x, z], [y, 0.34, 0.34, x, z]], M.brass, { sides: 8 }); K.box(x, y + 3.4, z - 0.6, 1.36, 1.9, 0.7, f, { ch: 0.24 }); K.box(x, y + 3.7, z - 0.98, 0.8, 0.26, 0.2, fin('#7a2a28', { k: KIND.rubber, gloss: 0.7 }), { ch: 0.06 }); K.box(x, y + 3.3, z - 0.96, 0.7, 0.3, 0.16, M.black, { ch: 0.04 }); K.box(x, y + 3.02, z - 0.98, 0.74, 0.24, 0.2, fin('#7a2a28', { k: KIND.rubber, gloss: 0.7 }), { ch: 0.06 }); void r; },
  // a jar.  o.n: how many are in it (its lights are drawn by whoever has the lamps)
  quorum(K, r, o = {}) { K.lathe([[2.4, 4.4], [0.6, 5.2], [0, 5.2]], M.brass, { cap: true, sides: 12 }); K.lathe([[17.6, 1.4], [16.8, 3.6], [15.6, 4.6]], M.brass, { cap: true, sides: 12 }); K.lathe([[15.8, 4], [2.2, 4]], fin('#2c4a4a', { k: KIND.glass, gloss: 0.95, glow: 0.05 }), { sides: 12, back: true }); for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.4; K.rod([Math.sin(a) * 4.4, 2, Math.cos(a) * 4.4], [Math.sin(a) * 4.4, 16, Math.cos(a) * 4.4], 0.3, M.brass); } G.gauge(K, 0, 1.6, -5, 1.1, 0.5); K.tube([[1, 17.4, 0], [3, 19.4, 0.6], [6, 17, 1.4], [6.4, 9, 2], [5, 2.4, 1.6]], 0.36, M.hose, { seg: 4 }); void o; },
  // a length of rail with somebody's hands on it
  rail(K, r, o = {}) { const n = o.n ?? 4; for (const y of [2.2, 5.4]) K.rod([-8, y, 0], [8, y, 0], 0.55, M.steel); for (const s of [-1, 1]) K.box(s * 7.6, 3.4, 0, 1.2, 6.8, 1.6, M.iron, { ch: 0.2 }); for (let i = 0; i < n; i++) { const x = -5.4 + i * 3.6, f = skin(SKINS[(i * 5 + 2) % SKINS.length]); K.box(x, 3.6, 0.2, 2.2, 2.2, 1.8, M.dull, { ch: 0.3 }); limb(K, Q, 'fore', [x, 4.6, 0], [x + (r() - 0.5), 10.4, -0.5], 1.05, f, {}); K.push(x + (r() - 0.5) * 0.4, 10.6, -0.5, Math.PI, 0, (r() - 0.5) * 0.3); hand(K, Q, i % 2 ? 1 : -1, 1.25, f, 0.2 + r() * 0.5, {}); K.pop(); } },
  // a rope that pulls, in a coil, with an eye at the end of it
  sinew(K, r) { for (let i = 0; i < 7; i++) { const R = 5.2 - i * 0.12, y = 0.9 + i * 1.02, P = [], S = []; for (let j = 0; j <= 20; j++) { const a = j / 20 * TAU; P.push([Math.sin(a) * R + Math.sin(a * 9) * 0.3, y + Math.cos(a * 9) * 0.3, Math.cos(a) * R + Math.cos(a * 9) * 0.3]); S.push([Math.sin(a) * R - Math.sin(a * 9) * 0.3, y - Math.cos(a * 9) * 0.3, Math.cos(a) * R - Math.cos(a * 9) * 0.3]); } K.tube(P, 0.46, RED, { seg: 4 }); K.tube(S, 0.42, M.sinew, { seg: 4 }); } K.tube([[5, 7.6, 0], [6.4, 7.4, 2], [7, 5, 3.6], [6.6, 2.6, 4.4]], 0.72, RED, { seg: 5 }); K.ring(6.4, 1.5, 4.8, 1.2, 0.4, M.steel, { r: [0, 0, Math.PI / 2], seg: 5 }); for (const a of [0.6, 2.7, 4.8]) K.box(Math.sin(a) * 5.1, 4.4, Math.cos(a) * 5.1, 1.8, 8.2, 1.8, M.black, { ch: 0.3, r: [0, a, 0] }); void r; },
  // six legs to a shaft, in a frame (here they stand still)
  gait(K, r, o = {}) { K.box(0, 0.8, 0, 17, 1.6, 9, M.iron, { ch: 0.4 }); for (const s of [-1, 1]) { K.box(s * 7.8, 7, 0, 1.4, 12.6, 6, M.rust, { ch: 0.3 }); K.box(s * 7.8, 13.4, 0, 2.6, 2.2, 3.4, M.iron, { ch: 0.3 }); } K.rod([-9, 13.4, 0], [9.4, 13.4, 0], 0.8, M.chrome); if (o.legs !== false) for (let i = 0; i < 6; i++) WARE.leg(K, -5.75 + i * 2.3, 13.4, i / 6 * TAU, SKINS[(i * 3 + 2) % SKINS.length]); K.push(10.2, 13.4, 0, 0, Math.PI / 2, 0); G.gear(K, 3.2, 14, 1.2, M.brass); K.pop(); G.motor(K, 5, 3.4, 5.4, 2, 6, { f: M.green }); void r; },
  leg(K, x, y, a, hex) { const f = skin(hex), k = [x, y - 5 * Math.cos(a) * 0.4 - 3.4, -Math.sin(a) * 3.2 - 1.2], e = [x, 2.6 + 1.4 * Math.max(0, Math.sin(a)), Math.sin(a + 0.6) * 3.4]; K.box(x, y, 0, 1.5, 1.9, 1.9, M.dull, { ch: 0.3 }); limb(K, Q, 'thigh', [x, y - 0.6, 0], k, 0.92, f, { ball: M.dull }); limb(K, Q, 'shin', k, e, 0.84, f, { ball: M.dull }); K.box(x, e[1] - 0.7, e[2] - 0.9, 1.3, 0.9, 3, f, { ch: 0.24 }); },
  // straps and studs: what makes a chest something one can put on
  harness(K, r, w = 7, h = 9, d = 3) { for (const s of [-1, 1]) { K.tube([[s * w * 0.34, h * 0.96, -d * 0.3], [s * w * 0.36, h * 1.1, d * 0.5], [s * w * 0.3, h * 0.84, d * 1.0]], 0.5, fin('#3a2418', { k: KIND.cloth, gloss: 0.2, pat: [PAT.leather, 0, 0, 0] }), { seg: 4, flat: [0.4, 1.5] }); K.tube([[s * w * 0.48, h * 0.3, 0], [s * w * 0.54, h * 0.26, d * 0.8], [s * w * 0.2, h * 0.24, d * 1.1]], 0.45, fin('#3a2418', { k: KIND.cloth, gloss: 0.2, pat: [PAT.leather, 0, 0, 0] }), { seg: 4, flat: [0.4, 1.4] }); K.box(s * w * 0.16, h * 0.24, d * 1.1, 1, 1.3, 0.4, M.brass, { ch: 0.1 }); } void r; },
  // what is left of an android when it has been through the rolls: the sheet it is on
  sheet(K, r, w = 15, h = 30) { K.box(0, h / 2, 0.55, w, h, 0.7, withPat(M.dull, [PAT.rivet, 6, 0, 0]), { ch: 0.2 }); for (const s of [-1, 1]) { K.box(s * w / 2, h / 2, 0.4, 0.9, h + 0.8, 1.4, M.brass, { ch: 0.2 }); K.box(0, h / 2 + s * h / 2, 0.4, w + 0.8, 0.9, 1.4, M.brass, { ch: 0.2 }); } for (const a of [-1, 1]) for (const b of [-1, 1]) K.disc(a * (w / 2 - 1.1), h / 2 + b * (h / 2 - 1.1), 0.05, 0.5, M.brass, { n: 6, th: 0.5 }); void r; },
};
export { hand, limb, femur, lerp, clamp, HOTC };

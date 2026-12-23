// The heads the yard machines come with (heads.js calls this for the class; yard_face.js paints what looks out of them).
//
// None of them was built for the work.  It is always the same thing underneath - a skull off the line, or somebody's - and then
// a plate where the face interfered, a hose where the mouth was, a door.  Drawn at the head's own finer grain; the neck is at
// the origin, the face looks along -z.
import { PAT } from './kit.js';
import { offcuts, RIV, RIB, VENT, HIDE, dim, GLO, RUB, POR, CLO, MET, femur, spine, denture, eye, tress, hose, loom, ram, sideways, links, staples, tag, flame, hook, TAU } from './yard.js';
void [femur, spine, eye, HIDE, MET, POR];

export function errandHead(S, H) {
  const K = S.J('head'), Q = offcuts(S), d = S.d, k = 1 + S.g.head * 0.05, w = S.q > 1, scr = { ...Q.glass, pat: [PAT.face, 0, 0, 0], wear: 0 };
  let W = 5.2, h = 6.0, hz = 2.5, hatR = null, hatY = null;
  K.push(0, 0, 0, 0, 0, 0, k);
  const box = (x, y, z, a, b, c, f, o = {}) => K.box(x, y, z, a, b, c, f, { ch: 0.24, ...o }), plate = (i, x, y, z, a, b, c, f, o = {}) => S.plate(K, i, x, y, z, a, b, c, f, { ch: 0.24, ...o }), turn = (R, f, o = {}) => K.lathe(R, f, { seg: 8, ...o });
  // the pane it looks out of: a fifth wider than it is high; and what it is set in
  const pane = (y, a, z) => { const p = a / 2, q = a / 2.4; K.push(0, y, z); K.quad([p, q, 0], [-p, q, 0], [-p, -q, 0], [p, -q, 0], scr, [0, 0, 1, 0, 1, 1, 0, 1]); K.pop(); };
  const rim = (y, a, z, f, t = 0.32, o = {}) => { const b = a / 1.2; for (const s of [-1, 1]) { box(0, y + s * (b / 2 + t / 2), z, a + t * 2, t, o.d || 0.5, f, { ch: 0.06 }); box(s * (a / 2 + t / 2), y, z, t, b, o.d || 0.5, f, { ch: 0.06 }); } if (o.bolts) for (const s of [-1, 1]) for (const e of [-1, 1]) K.disc(s * (a / 2 + t / 2), y + e * (b / 2 + t / 2), z - (o.d || 0.5) / 2 - 0.04, t * 0.42, Q.steel, { n: 6, th: 0.12 }); };
  // (the block of the face itself, behind the pane, in the colour that is painted on it)
  const block = (y, a, z, f, dp = 2.4) => plate(77, 0, y, z + dp / 2 + 0.02, a + 0.06, a / 1.2 + 0.06, dp, f, { ch: 0.12 });
  const core = (y, a, b, c) => { if (!S.open) return; box(0, y, 0.3, a, b, c, Q.iron, { ch: 0.1 }); box(0, y + b * 0.2, 0.3, a * 0.6, b * 0.6, c * 1.05, Q.copper, { ch: 0 }); K.wires(a * 0.3, y, c * 0.4, 4, 1.8); };
  // a skull: its crown, its temples, what is left of the back of it
  const skull = (f, o = {}) => turn([[6.1, 0.8, 1.0], [5.7, 1.9, 2.1], [4.5, 2.44, 2.6], [3.0, 2.36, 2.5], [1.8, 1.8, 2.0], [1.2, 1.0, 1.2]].slice(o.open ? 2 : 0).map((r) => [r[0], r[1] * (o.w || 1), r[2] * (o.d || 1), 0, 0.2]), f, { hole: S.hole(6, 4, o.salt || 1), top: !o.open });
  const jaw = (f, y = 1.0) => { for (const s of [-1, 1]) { K.chain([[s * 2.2, y + 2.0, 0.6], [s * 2.1, y + 0.4, 0.2], [s * 1.2, y - 0.2, -2.2]], [0.8, 0.5], f, { n: 3 }); sideways(K, s * 2.3, y + 2.0, 0.6, () => K.lathe([[0.24, 0.42], [-0.24, 0.42]], Q.steel, { sides: 6, cap: true })); } box(0, y - 0.2, -2.3, 2.0, 0.9, 0.7, f, { ch: 0.2 }); };
  turn([[1.5, 0.66], [0.1, 0.78]], RIB(Q.iron, 0.4)); loom(K, Q, [[0.7, 0.1, 0.5], [1.1, 0.9, 0.9], [0.9, 1.8, 1.0]], 3, 0.12);

  switch (d.head) {
    // china, sawn across above the brow, with a fire in it; two straps to hold it shut
    case 'burnt': {
      block(3.1, 4.5, -2.46, Q.porc); core(3, 2.6, 2.4, 2.8); skull(Q.porc, { open: 1 }); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; if (S.lost(30 + i)) continue; box(Math.sin(a) * 2.3, 4.9 + (i % 3) * 0.2, 0.2 + Math.cos(a) * 2.5, 1.0, 0.6 + (i % 2) * 0.4, 0.3, Q.porc2, { ch: 0, r: [0, a, 0], t: [0.5, 1] }); }
      pane(3.1, 4.5, -2.46); rim(3.1, 4.5, -2.3, Q.porc2, 0.26); for (const y of [1.0, 5.1]) { K.ring(0, y, 0.1, y > 3 ? 2.6 : 1.9, 0.16, Q.iron, { Rz: y > 3 ? 2.9 : 2.2, flat: [0.5, 1.6] }); } sideways(K, 2.6, 3.0, 0.4, () => K.lathe([[0.3, 0.7], [-0.3, 0.7]], Q.iron, { sides: 6, cap: true })); sideways(K, -2.6, 3.0, 0.4, () => K.lathe([[0.3, 0.7], [-0.3, 0.7]], Q.iron, { sides: 6, cap: true }));
      K.lathe([[4.6, 1.6], [4.0, 1.3]].map((r) => [r[0], r[1], r[1], 0, 0.3]), Q.copper, { sides: 6, cap: true }); flame(K, 0, 4.5, 0.3, 1.25, GLO('#ffa43c', 1), GLO('#fff0bc', 1)); h = 6.6; hatY = 5.2; break;
    }
    // a plate, wider than a head, on what is left of one; and she still has her hair, behind it, where nobody thought to take it off
    case 'plate7': {
      core(3, 3.4, 2, 2.4); turn([[5.4, 1.2, 1.4], [4.9, 2.4, 2.2], [3.0, 2.8, 2.4], [1.4, 2.2, 1.8]].map((r) => [r[0], r[1], r[2], 0, 0.8]), Q.skin, { hole: S.hole(5, 3, 1), top: true }); plate(1, 0, 3.2, -1.7, 6.2, 5.0, 1.1, RIV(Q.iron, 1.2), { ch: 0.5 }); pane(3.2, 5.2, -2.3); tress(K, [-1.9, 5.3, 1.4], [1.9, 5.3, 1.4], 7, 4.6, Q.lock, { lean: [0, -1, 0.34], n: 4, up: [0, 0, 1] });
      for (const s of [-1, 1]) { K.push(s * 3.1, 3.8, -1.0, 0, 0, -s * Math.PI / 2); K.lathe([[0.9, 0.4], [0.7, 0.8], [0, 0.9]], Q.dull, { seg: 8, cap: true }); K.pop(); hose(K, Q, [[s * 2.6, 1.6, -1.4], [s * 3.2, 0.3, -0.6], [s * 2.0, -0.6, 0.8]], 0.26, s > 0 ? Q.gut2 : Q.hose); } K.rod([2.7, 6.0, -2.2], [-2.2, 5.5, -2.5], 0.12, Q.steel); box(-0.2, 5.72, -2.62, 4.6, 0.3, 0.12, Q.rub, { ch: 0, r: [0, 0, 0.1] }); K.disc(2.7, 6.0, -2.4, 0.4, Q.dull, { n: 6, th: 0.4 });
      h = 5.8; W = 6.4; break;
    }
    // a hood of rubber, two panes, a trunk
    case 'trunk': {
      const rb = RUB('#2a2c28', { gloss: 0.3 }); core(3, 3, 2, 3); skull(rb, { salt: 2 }); pane(3.5, 4.9, -2.52); rim(3.5, 4.9, -2.36, Q.rub, 0.36, { d: 0.6 }); for (const s of [-1, 0, 1]) K.chain([[s * 1.5, 5.4, -2.2], [s * 1.4, 6.3, 0], [s * 1.0, 4.8, 2.6]], [0.5, 0.2], Q.hide, { n: 5, up: [0, 1, 0] }); K.chain([[-2.6, 3.2, -1.4], [-2.8, 3.0, 0.8], [0, 2.8, 3.0], [2.8, 3.0, 0.8], [2.6, 3.2, -1.4]], [0.6, 0.2], Q.hide, { n: 8 }); box(0, 3.0, 3.0, 1.2, 0.9, 0.3, Q.dull, { ch: 0.1 });
      K.push(0, 1.0, -2.6, -0.5, 0, 0); K.lathe([[0.5, 1.5], [-0.6, 1.7], [-1.2, 1.3]], Q.iron, { seg: 8, cap: true }); K.pop(); hose(K, Q, [[0, 0.4, -3.2], [0.2, -1.8, -4.4], [0.3, -3.9, -3.6], [0.2, -4.8, -0.6]], 0.92, RIB(RUB('#23241f', { gloss: 0.35 }), 0.62)); for (const s of [-1, 1]) { K.push(s * 2.0, 0.9, -2.2, 0.3, 0, -s * 1.1); K.lathe([[1.5, 0.98], [1.2, 1.12], [0, 1.0]], Q.dull, { seg: 8, cap: PERFO(Q) }); K.pop(); } h = 6.2; W = 5.6; break;
    }
    // the crown off, and a funnel let in; a jaw beaten out of a ladle
    case 'funnel': {
      const sk = RUB('#c09a84', { gloss: 0.3, paint: 0.5 }); block(3.0, 4.5, -2.5, sk); core(3, 2.8, 2, 2.8); skull(sk, { open: 1, salt: 3 }); staples(K, [[-2.4, 4.5, -0.6], [0, 4.6, -2.4], [2.4, 4.5, -0.6]], 8, 0.7, Q.steel, { out: [0, 0.2, -1], seam: Q.gut2 }); turn([[8.4, 3.2], [8.1, 3.3], [5.4, 1.5], [4.2, 1.2]].map((r) => [r[0], r[1], r[1], 0, 0.3]), Q.steel); K.lathe([[7.2, 2.5], [6.9, 2.4]].map((r) => [r[0], r[1], r[1], 0, 0.3]), GLO('#7a4420', 0.12), { seg: 8, cap: true }); K.ring(0, 8.3, 0.3, 3.24, 0.16, Q.dull);
      pane(3.0, 4.5, -2.5); K.push(0, 1.3, -2.5, 0.5, 0, 0); K.lathe([[0.5, 1.9, 1.5], [0, 2.1, 1.7], [-1.0, 1.5, 1.2], [-1.4, 0.6, 0.6]], Q.steel, { seg: 8, bot: true }); K.pop(); K.rod([0, 0.5, -3.6], [0, -0.7, -4.5], 0.34, Q.steel, { r2: 0.2 }); for (const s of [-1, 1]) { sideways(K, s * 2.4, 2.2, 0.2, () => K.lathe([[0.4, 0.6], [-0.4, 0.6]], Q.iron, { sides: 6, cap: true })); K.chain([[s * 2.5, 2.2, 0.2], [s * 1.9, 1.3, -2.2]], [0.5, 0.3], Q.dull, { n: 2 }); hose(K, Q, [[s * 1.7, 5.0, 2.0], [s * 2.5, 3.2, 3.0], [s * 1.2, 0.6, 2.2]], 0.32, s > 0 ? Q.gut : Q.hose); } h = 6.0; hatY = 8.4; hatR = 3.0; break;
    }
    // china; a glass tube let into the crown for the capsules; the slot is in the pane
    case 'letterface': {
      const gl = GLO('#66756a', 0.1); block(3.1, 4.6, -2.56, Q.porc); core(3, 2.8, 2.2, 2.8); skull(Q.porc, { salt: 4 }); pane(3.1, 4.6, -2.56); rim(3.1, 4.6, -2.4, Q.porc2, 0.2); K.tube([[0, 5.6, 0.4], [0, 8.0, 0.6], [0, 9.0, 2.2], [0, 8.2, 4.0], [0, 5.0, 4.6], [0, 1.2, 4.0], [0, -0.6, 2.2]], 0.86, gl, { planes: 6 }); for (const [y, z] of [[6.0, 0.4], [7.9, 0.6], [4.9, 4.6], [1.6, 4.1]]) K.ring(0, y, z, 0.92, 0.2, Q.gold); K.push(0, 6.9, 0.5); K.lathe([[0.9, 0.5], [0.7, 0.8], [-0.7, 0.8], [-0.9, 0.5]].map((r) => [r[0], r[1] * 1.12]), Q.dull, { sides: 6, cap: true }); K.pop();
      for (const s of [-1, 1]) { K.push(s * 2.3, 3.2, 0.4, 0, 0, -s * Math.PI / 2); K.lathe([[1.4, 1.0], [0.7, 0.44], [0, 0.6]], Q.gold, { seg: 8 }); K.pop(); } if (w) { tag(K, Q, 2.4, 0.6, -1.6, 0.9, 'DEAD', { r: [0, -0.5, 0.2] }); K.disc(-1.7, 5.3, -2.3, 0.6, Q.raw, { n: 8, th: 0.2, r: [0.4, 0.3, 0] }); } h = 6.2; hatY = 6; break;
    }
    // low, and most of it hinge
    case 'crusher': {
      core(2.6, 4, 1.8, 3); plate(1, 0, 3.4, 0.2, 7.0, 3.6, 5.0, Q.s, { ch: 0.8, t: [0.8, 0.8] }); box(0, 1.0, 0.4, 6.6, 1.4, 4.6, Q.iron, { ch: 0.4 }); pane(2.7, 5.4, -2.5); rim(2.7, 5.4, -2.3, Q.iron, 0.3, { bolts: 1 }); denture(K, Q, 0, 0.6, 0.6, 3.5, 1, { n: 11, a: 1.15, s: 0.72, k: 1.5, Rz: 3.4, gap: (i) => S.lost(40 + i) || i === 4, bar: Q.iron }); for (const s of [-1, 1]) { ram(K, Q, [s * 3.7, 4.4, 1.8], [s * 3.6, 0.9, -0.8], 0.36); sideways(K, s * 3.6, 1.4, 1.8, () => K.lathe([[0.3, 0.9], [-0.3, 0.9]], Q.dull, { sides: 8, cap: true })); }
      K.push(-1.8, 5.2, 1.2, 0.2, 0, 0.14); K.lathe([[2.2, 0.5], [0, 0.6]], Q.rust, { sides: 6 }); K.lathe([[2.3, 0.62], [2.0, 0.62]], Q.iron, { sides: 6 }); K.pop(); K.wires(2.4, 5.0, 1.4, 4, 2.0); h = 5.2; W = 7.2; hz = 2.8; break;
    }
    // a camera, and four eyes that were in people
    case 'turret': {
      core(3.2, 2.4, 2.4, 3); K.push(0, 3.3, 0.2, Math.PI / 2, 0, 0); K.lathe([[2.7, 1.6], [2.3, 2.5], [1.2, 2.8], [-1.6, 2.8], [-2.5, 2.9]], Q.dull, { seg: 8, hole: S.hole(6, 3, 1), top: true }); for (const y of [2.0, 1.2, 0.4]) K.ring(0, y, 0, 2.9, 0.16, Q.iron); K.ring(0, -2.4, 0, 2.9, 0.34, Q.iron); K.pop(); pane(3.3, 5.0, -2.62); for (const s of [-1, 1]) for (const e of [-1, 1]) { const x = s * 3.3, y = 3.3 + e * 1.9; K.rod([s * 2.2, 3.3 + e * 1.2, 0.4], [x, y, -0.8], 0.16, Q.steel); if (!S.lost(20 + s + e * 3)) eye(K, Q, x, y, -1.3, 0.66, [GLO('#7a9a88', 0.2), GLO('#8a6a3a', 0.2), GLO('#6a86a8', 0.2), GLO('#5a4030', 0.2)][(s > 0 ? 1 : 0) + (e > 0 ? 2 : 0)], { ring: Q.iron, nerve: 1 }); }
      hose(K, Q, [[1.2, 1.0, 1.8], [1.8, 2.0, 3.4], [0.8, 4.6, 3.6]], 0.3, Q.gut2); K.box(0, 6.4, 0.6, 1.0, 0.5, 1.8, Q.iron, { ch: 0.1 }); K.disc(0, 6.4, -0.4, 0.3, GLO('#ff3a20', 1), { n: 6, th: 0.1 }); h = 6.2; W = 6; hz = 2.7; break;
    }
    // drawn back with cords from a bell that has been put in the mouth
    case 'bell': {
      const sk = RUB('#b68e78', { gloss: 0.3, paint: 0.5 }); block(3.2, 4.7, -2.56, sk); core(3, 2.8, 2, 2.8); skull(sk, { salt: 5 }); pane(3.2, 4.7, -2.56); K.push(0, 1.9, -2.5, -Math.PI / 2 - 0.34, 0, 0); K.lathe([[2.5, 1.36], [2.1, 1.0], [1.2, 0.66], [0, 0.54]], Q.gold, { seg: 8 }); K.lathe([[1.5, 0.7], [1.4, 0.05]], Q.hole, { seg: 8 }); K.ring(0, 2.5, 0, 1.36, 0.1, Q.gold); K.pop(); for (const s of [-1, 1]) for (const [y, e] of [[4.9, 0.6], [3.2, 0], [1.6, -0.5]]) { K.tube([[s * 2.3, y, -2.3], [s * 3.0, y + e * 0.4, -1.0], [s * 2.6, y + e, 1.8]], 0.09, Q.steel, { seg: 4 }); K.box(s * 2.3, y, -2.5, 0.4, 0.3, 0.2, Q.steel, { ch: 0 }); }
      hose(K, Q, [[-1.4, 0.9, -1.4], [-2.0, -1.0, -1.2], [-1.2, -2.6, 0.2]], 0.62, Q.gut); hose(K, Q, [[1.4, 0.9, -1.4], [2.0, -1.2, -1.0], [1.2, -2.8, 0.2]], 0.62, Q.gut); K.ring(0, 5.0, 0.2, 2.3, 0.18, Q.iron, { Rz: 2.6 }); h = 6.2; break;
    }
    // black lacquer, and crape
    case 'crape': {
      const lac = { ...Q.black, gloss: 0.75 }; block(3.1, 4.6, -2.56, lac); const cr = CLO('#19181c'), cr2 = CLO('#222026'); core(3, 2.8, 2.2, 2.8); skull(lac, { salt: 6 }); pane(3.1, 4.6, -2.56); rim(3.1, 4.6, -2.42, lac, 0.3); K.ring(0, 5.3, 0.2, 2.36, 0.24, Q.gold, { Rz: 2.6 }); for (let i = 0; i < 11; i++) { const a = -Math.PI * 0.66 + i / 10 * Math.PI * 1.32, x = Math.sin(a) * 2.7, z = 0.2 + Math.cos(a) * 2.9; K.chain([[x * 0.86, 5.4, z * 0.9], [x * 1.12, 3.0, z * 1.14], [x * 1.2, 0.2, z * 1.2], [x * 1.1, -2.6 - (i % 3) * 0.7, z * 1.3]], (t) => [1.5 - t * 0.2, 0.12], i % 2 ? cr : cr2, { n: 5, up: [Math.sin(a), 0, Math.cos(a)] }); } if (w) for (let i = 0; i < 7; i++) { const a = -1.2 + i * 0.4; box(Math.sin(a) * 2.5, 5.9, 0.2 - Math.cos(a) * 2.7, 0.7, 0.9, 0.1, Q.gold, { ch: 0, r: [0, -a, 0] }); } h = 6.4; W = 5.6; break;
    }
    // a shield of plate, on a hinge, and hardly anything behind it
    case 'welder': {
      turn([[4.9, 1.2], [4.4, 1.9], [2.2, 1.9], [1.4, 1.2]].map((r) => [r[0], r[1], r[1], 0, 0.8]), VENT(Q.dull, 5, 0.6), { cap: true }); plate(1, 0, 3.3, -1.9, 5.8, 6.4, 0.7, Q.s, { ch: 0.2, b: [0.72, 1] }); for (const s of [-1, 1]) { plate(2 + s, s * 2.9, 3.4, -0.7, 0.5, 5.4, 2.6, Q.s2, { ch: 0.16, r: [0, s * 0.12, 0] }); sideways(K, s * 3.2, 3.9, 0.4, () => { K.lathe([[0.4, 0.8], [-0.4, 0.8]], Q.iron, { sides: 8, cap: true }); K.lathe([[0.6, 0.36], [-0.6, 0.36]], Q.steel, { sides: 6, cap: true }); }); K.chain([[s * 3.2, 3.9, 0.4], [s * 2.0, 5.2, 2.0], [0, 5.4, 2.6]], [0.5, 0.2], Q.dull, { n: 3 }); }
      pane(3.7, 4.9, -2.3); rim(3.7, 4.9, -2.24, Q.iron, 0.2, { d: 0.24 }); K.push(2.3, 6.4, -1.6, 0.1, 0, 0); K.box(0, 0, 0, 1.2, 1.2, 1.4, Q.iron, { ch: 0.16 }); K.disc(0, 0, -0.76, 0.46, Q.g, { n: 8, th: 0.1 }); K.pop(); loom(K, Q, [[2.2, 5.8, -0.8], [1.6, 5.6, 1.2], [0.8, 3.4, 2.8], [0.4, 0.8, 1.2]], 3, 0.13); h = 6.6; W = 6.2; hatY = 6.4; break;
    }
    // a collar of teeth.  Whoever it is, is down there
    case 'mawring': {
      core(3.2, 2.6, 2.6, 2.6); K.push(0, 3.2, 0, Math.PI / 2, 0, 0); K.lathe([[2.8, 2.0], [2.2, 2.9], [-0.6, 3.2], [-2.6, 3.1], [-3.0, 2.8]], RIB(RUB('#3b2320', { gloss: 0.7 }), 1.1), { seg: 8, hole: S.hole(6, 3, 1), top: true }); for (const [y, r] of [[-2.7, 3.2], [0.4, 3.3]]) K.ring(0, y, 0, r, 0.36, Q.dull); K.pop(); pane(3.2, 5.6, -2.7); for (let i = 0; i < 14; i++) { if (S.lost(50 + i)) continue; const a = (i + 0.5) / 14 * TAU, x = Math.sin(a), y = Math.cos(a); K.push(x * 3.0, 3.2 + y * 3.0, -3.1, 0, 0, -a); K.hexa([[-0.3, 0.3, 0.3], [0.3, 0.3, 0.3], [-0.05, -0.9, -0.9], [0.05, -0.9, -0.9], [-0.3, 0.3, 0.8], [0.3, 0.3, 0.8], [-0.05, -0.8, -0.5], [0.05, -0.8, -0.5]], i % 4 === 1 ? Q.steel : Q.tooth, { ch: 0 }); K.pop(); }
      for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.78; K.rod([Math.sin(a) * 3.5, 3.2 + Math.cos(a) * 3.5, -2.4], [Math.sin(a) * 3.4, 3.2 + Math.cos(a) * 3.4, 1.0], 0.3, Q.iron); } hose(K, Q, [[1.8, 1.4, 1.6], [2.6, 0, 2.2], [1.6, -1.4, 2.4]], 0.4, Q.gut2); h = 6.6; W = 6.6; hz = 2.9; break;
    }
    // a wedge, guards, and what has wound itself round them
    case 'wedge': {
      core(3, 3, 2, 3); plate(1, 0, 3.4, 0, 5.4, 4.8, 4.4, Q.s, { ch: 0.5, t: [0.7, 0.8] }); pane(3.5, 4.8, -2.36); rim(3.5, 4.8, -2.2, Q.iron, 0.3, { bolts: 1 }); for (let i = 0; i < 6; i++) { const x = (i - 2.5) * 0.9; K.chain([[x, 1.2, -1.8], [x * 1.1, 0.5, -3.6], [x * 1.2, 0.7, -5.6]], (t) => [0.42 - t * 0.26, 0.3], Q.steel, { n: 3, up: [0, 1, 0] }); } box(0, 1.1, -1.6, 5.8, 0.8, 1.0, Q.iron, { ch: 0.14 }); tress(K, [-2.2, 1.0, -2.6], [1.6, 1.0, -3.0], 5, 3.0, Q.lock2, { wild: 0.7 }); tress(K, [-1.4, 1.0, -3.4], [2.0, 1.1, -2.4], 4, 2.2, CLO('#a8904e'), { wild: 0.9, th: 0.12 });
      K.push(2.4, 5.4, 1.2, 0.1, 0, -0.12); K.lathe([[3.2, 0.5], [0, 0.56]], Q.rust, { sides: 6 }); K.lathe([[3.4, 0.62], [2.9, 0.62]], Q.iron, { sides: 6 }); K.pop(); box(-1.6, 6.0, 0.4, 1.4, 0.7, 2.0, Q.iron, { ch: 0.14 }); h = 6.0; W = 5.8; break;
    }
    // hide, sewn; a bolt through it, and an eye to hang it up by
    case 'sewn': {
      block(3.2, 4.7, -2.74, Q.pelt, 2.8); core(3, 2.8, 2.2, 2.8); skull(Q.pelt, { salt: 7, w: 1.06, d: 1.06 }); turn([[1.6, 2.0, 2.1], [0.4, 2.4, 2.4], [-0.6, 2.9, 2.8]].map((r) => [r[0], r[1], r[2], 0, 0.2]), Q.hide); pane(3.2, 4.7, -2.74); staples(K, [[0, 5.2, -2.7], [0, 6.4, -1.0], [0, 6.3, 1.2], [0, 4.2, 3.0]], 9, 0.8, Q.steel, { out: [0, 1, 0], seam: Q.gut2 }); K.rod([-3.4, 3.2, 0.4], [3.4, 3.2, 0.4], 0.3, Q.steel); for (const s of [-1, 1]) K.push(s * 3.0, 3.2, 0.4, 0, 0, Math.PI / 2).lathe([[0.24, 0.6], [-0.24, 0.6]], Q.iron, { sides: 6, cap: true }).pop(); K.ring(0, 6.9, 0.2, 0.6, 0.2, Q.iron, { r: [Math.PI / 2, 0, 0] });
      K.push(1.2, 3.55, -2.8, -Math.PI / 2, 0, 0); K.lathe([[1.5, 0.74], [1.2, 0.98], [0, 0.9]], Q.iron, { seg: 8 }); K.ring(0, 1.45, 0, 0.8, 0.12, Q.gold); K.pop(); if (w) tag(K, Q, -2.7, 1.9, -0.6, 0.9, 'B 40', { r: [0, 1.0, 0.1] }); h = 6.6; W = 5.6; hatY = 6.4; break;
    }
    // a skin laced into a hoop; the back of the skull is bare
    case 'stretched': {
      core(3, 2.6, 2, 2.6); skull(Q.bone, { salt: 8 }); K.push(0, 3.4, -1.9, Math.PI / 2, 0, 0); K.ring(0, 0, 0, 3.6, 0.24, Q.bone2, { Rz: 3.6 }); K.pop(); pane(3.4, 5.4, -2.5); for (const s of [-1, 1]) { box(s * 2.75, 3.4, -2.36, 0.4, 4.2, 0.3, Q.skin, { ch: 0 }); box(0, 3.4 + s * 2.35, -2.36, 5.0, 0.4, 0.3, Q.skin, { ch: 0 }); } for (let i = 0; i < 16; i++) { const a = (i + 0.5) / 16 * TAU, u = Math.sin(a), v = Math.cos(a), e = 1 / Math.max(Math.abs(u) / 2.8, Math.abs(v) / 2.45); if (S.lost(30 + i)) continue; K.rod([u * e, 3.4 + v * e, -2.4], [u * 3.6, 3.4 + v * 3.6, -1.9], 0.08, Q.gut2); } for (const s of [-1, 1]) K.chain([[s * 2.6, 1.4, -2.0], [s * 2.8, -0.6, -1.4], [s * 2.3, -3.0, -0.6]], (t) => [1.2 - t * 0.5, 0.14], Q.pelt, { n: 4 }); h = 7.0; W = 5.8; hatY = 6.0; break;
    }
    // a door
    case 'coldstore': {
      const en = Q.s; plate(1, 0, 3.4, 0.3, 5.8, 6.4, 4.4, en, { ch: 0.4 }); core(3.2, 3.6, 3, 3); box(0, 3.4, -2.0, 5.4, 6.0, 0.4, Q.rub, { ch: 0.1 }); box(0, 3.4, -2.3, 5.6, 6.2, 0.5, en, { ch: 0.24 }); pane(3.6, 4.9, -2.58); for (const y of [1.4, 5.4]) box(-3.0, y, -1.9, 0.5, 1.2, 1.2, Q.dull, { ch: 0.1 }); box(3.0, 3.2, -2.3, 0.5, 2.4, 0.5, Q.steel, { ch: 0.1 }); box(2.6, 3.2, -2.7, 1.0, 0.6, 0.3, Q.steel, { ch: 0.06 }); for (let i = 0; i < 6; i++) K.rod([-2.2, 1.2 + i * 0.9, 2.8], [2.2, 1.2 + i * 0.9, 2.8], 0.16, Q.copper); for (const s of [-1, 1]) K.rod([s * 2.2, 0.9, 2.8], [s * 2.2, 6.0, 2.8], 0.2, Q.iron); if (w) { K.text('4C', -1.9, 6.0, -2.58, 0.16, Q.hole); } for (let i = 0; i < 5; i++) box((i - 2) * 1.05, 6.62, -1.6 + (i % 2) * 0.8, 0.9, 0.18, 0.8, POR('#dfe8ea'), { ch: 0 }); h = 6.8; W = 6; hatY = 6.6; break;
    }
    // a face, and the irons it is kept in
    case 'irons': {
      const sk = RUB('#b2826c', { gloss: 0.3, paint: 0.5 }); block(3.2, 4.7, -2.56, sk); core(3, 2.8, 2, 2.8); skull(sk, { salt: 9 }); pane(3.2, 4.7, -2.56); tress(K, [-2.0, 5.6, 0.6], [2.0, 5.6, 0.6], 8, 3.6, Q.lock, { lean: [0, -1, 0.3], wild: 0.8, n: 4, up: [0, 0.4, 1] }); const ir = Q.iron; for (const y of [1.1, 4.4]) K.ring(0, y, 0.1, y > 3 ? 2.7 : 2.4, 0.22, ir, { Rz: y > 3 ? 2.95 : 2.7, flat: [0.5, 1.8] }); K.chain([[0, 4.4, -2.9], [0, 6.0, -2.2], [0, 6.7, 0], [0, 5.8, 2.4], [0, 1.2, 2.8]], [0.7, 0.26], ir, { n: 9, up: [0, 1, 0] }); for (const s of [-1, 1]) { K.chain([[s * 2.6, 4.4, -0.8], [s * 2.6, 1.1, -0.6]], [0.6, 0.24], ir, { n: 2, up: [s, 0, 0] }); K.disc(s * 2.4, 4.4, -1.6, 0.3, Q.steel, { n: 6, th: 0.3, r: [0, -s * 0.8, 0] }); } box(2.9, 1.0, 0.6, 0.5, 1.4, 1.2, Q.gold, { ch: 0.12 }); K.ring(2.9, 1.9, 0.6, 0.44, 0.12, Q.steel, { r: [0, 0, Math.PI / 2] }); h = 6.8; W = 5.6; break;
    }
    // what came out of the furnace
    case 'charred': {
      const ch = POR('#262322', { gloss: 0.08 }); block(3.1, 4.6, -2.56, ch, 1.6); core(3, 2.4, 2, 2.4); K.lathe([[4.8, 2.0], [3.6, 2.2], [1.8, 1.5]].map((r) => [r[0], r[1], r[1], 0, 0.3]), GLO('#ff4c10', 0.75), { sides: 6, cap: GLO('#ff8a30', 1) }); turn([[5.9, 1.0, 1.2], [5.6, 1.9, 2.1], [4.4, 2.44, 2.6], [3.0, 2.36, 2.5], [1.8, 1.8, 2.0], [1.2, 1.0, 1.2]].map((r) => [r[0], r[1], r[2], 0, 0.2]), ch, { hole: S.hole(6, 4, 1) || ((u, v) => S.n2(u * 5, v * 4, 7, 5) > 0.7), top: false }); pane(3.1, 4.6, -2.56); rim(3.1, 4.6, -2.42, ch, 0.22); jaw(ch, 0.8); for (let i = 0; i < 7; i++) { const a = i * 0.9; box(Math.sin(a) * 1.9, 5.7 + (i % 3) * 0.3, 0.2 + Math.cos(a) * 1.9, 0.9, 0.9, 0.3, ch, { ch: 0, r: [0.3, a, 0.2] }); } K.ring(0, 1.0, 0, 1.6, 0.24, Q.rust); h = 6.2; break;
    }
    // china; her hair still combed; three pipes in at the crown
    case 'conductor': {
      block(3.1, 4.6, -2.56, Q.porc); core(3, 2.8, 2, 2.8); skull(Q.porc, { salt: 10 }); pane(3.1, 4.6, -2.56); rim(3.1, 4.6, -2.42, Q.porc2, 0.18); if (!S.lost(1)) { box(0, 5.6, 0.2, 4.8, 1.5, 4.9, Q.lock, { ch: 0.6 }); for (const s of [-1, 1]) K.chain([[s * 1.0, 6.1, -2.3], [s * 2.3, 5.2, -2.2], [s * 2.7, 3.4, -1.6], [s * 2.5, 1.6, -1.0]], (t) => [1.5 - t * 0.5, 0.5], Q.lock, { n: 5, up: [s, 0.2, -0.4] }); box(0, 3.4, 2.7, 4.4, 4.2, 0.9, Q.lock, { ch: 0.3 }); }
      for (const [i, x, l] of [[0, -1.3, 4.0], [1, 0, 5.4], [2, 1.3, 3.2]]) { K.push(x, 5.6, 0.9, 0.1, 0, -x * 0.1); K.lathe([[l, 0.5], [0.4, 0.44], [0, 0.6]], i === 1 ? Q.gold : Q.dull, { seg: 8 }); K.box(0, l * 0.62, -0.46, 0.5, 0.26, 0.16, Q.hole, { ch: 0 }); K.lathe([[l + 0.1, 0.6], [l - 0.2, 0.6]], Q.iron, { sides: 6 }); K.pop(); } for (const s of [-1, 1]) hose(K, Q, [[s * 2.4, 3.0, 0.4], [s * 3.2, 1.4, 1.0], [s * 1.6, -1.2, 1.6]], 0.42, Q.gut); h = 6.4; hatY = 6.4; break;
    }
    // cast round it.  There was a rod in the middle to keep it straight
    case 'castblock': {
      const cc = POR('#8a877e', { gloss: 0.03 }), tar = { ...Q.oil }; plate(1, 0, 3.2, 0.2, 5.8, 5.6, 5.0, cc, { ch: 0.5, t: [0.94, 0.94] }); core(3, 3.6, 3, 3); pane(3.1, 5.0, -2.42); for (const [x, z] of [[-1.7, -1.2], [1.6, -1.0], [-1.4, 1.6], [1.8, 1.4]]) { K.rod([x, 5.6, z], [x * 1.05, 7.4 + Math.abs(x) * 0.4 + z * 0.2, z * 1.1], 0.2, Q.rust); } if (!S.lost(2)) { box(0, 6.1, 0.2, 5.2, 0.7, 4.6, tar, { ch: 0.3 }); for (let i = 0; i < 7; i++) { const a = i * 0.94, x = Math.sin(a) * 2.8, z = 0.2 + Math.cos(a) * 2.5, l = 1.0 + (i % 3) * 0.9; box(x, 6.1 - l / 2, z, 0.7, l, 0.5, tar, { ch: 0.14, r: [0, a, 0] }); } } for (const s of [-1, 1]) { sideways(K, s * 2.95, 2.4, 0.6, () => K.lathe([[0.3, 0.7], [-0.3, 0.7]], Q.dull, { sides: 6, cap: true })); } h = 6.4; W = 6; hatY = 6.4; break;
    }
    // bare
    case 'bareskull': default: {
      const st = Q.dull; core(3, 2.6, 2, 3); K.push(0, 0, 0.4, 0, 0, 0); turn([[5.7, 0.8, 1.6], [5.3, 1.7, 2.6], [4.2, 2.1, 3.1], [2.8, 1.9, 2.8], [1.8, 1.4, 1.8]], st, { hole: S.hole(6, 4, 2), top: true }); K.pop(); pane(3.3, 4.6, -2.7); rim(3.3, 4.6, -2.5, Q.iron, 0.22); jaw(Q.iron, 0.9); denture(K, Q, 0, 1.1, -0.6, 1.7, 1, { n: 8, a: 1.0, s: 0.46, Rz: 1.9, bar: Q.iron, gap: (i) => S.lost(60 + i) }); for (let i = 0; i < 9; i++) { const x = (i - 4) * 0.42; K.tube([[x, 4.8 - Math.abs(x) * 0.4, 2.8], [x * 1.5, 4.2, 4.6], [x * 1.8, 2.2 - (i % 3), 6.2 + (i % 2)], [x * 1.5, 0.2 - (i % 3), 7.2]], 0.14, [Q.dk, Q.raw, Q.dk, Q.copper][i % 4], { seg: 4 }); } for (const s of [-1, 1]) ram(K, Q, [s * 2.2, 3.6, 1.4], [s * 1.7, 1.0, -1.2], 0.26); h = 6.0; W = 5; hz = 2.8; break;
    }
  }
  K.pop();
  Object.assign(H, { h: h * k, w: W / 2 * k, k, top: h * k, line: (h - 1) * k, ear: h * 0.55 * k, hat: { y: (hatY ?? h) * k, r: (hatR ?? W * 0.46) * k, flat: 1 }, neck: 0.8 * k, r: () => [W / 2 * k, hz * k] });
}
const PERFO = (Q) => ({ ...Q.dull, pat: [PAT.perf, 0.8, 0.5, 0] });
void [links, hook, RUB, dim];

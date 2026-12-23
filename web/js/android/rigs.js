// What one carries with a head in it (sentient/androids/rigs.py): a lantern, a staff, a pack frame that looks backwards, a horn, a fork
// that listens to the ground, a kite, a reckoner; and a censer, something sewn to a shoulder, a shield with a face on it, a drip on a hook, a
// man-trap, a puppet.  Not one of them is a block: each is a thing with a collar on it, drawn round the head that is in it.
//
//   rigOf(key, seed) -> {parts: {joint: geometry}, at: {joint: [x, y, z]}, neck [x, y, z] where the collar is (pixels, from what it stands on),
//        face [x, y, z] how the head is turned in it, k how large it is let be, h how high the whole of it stands, mid / rad: what a hand may
//        point at, hold: {at, turn, k}: how it is held in one's own hand, step(J, s): what moves}
//
// step's s: {t, dt, on: 0 dark .. 1 awake, rs: {hood, lit, set, sprung, up}: how it stands (hooks.py snapshot), worn: in the hand}
import { Kit, KIND, PAT, fin, lerp, TAU } from './kit.js';

const P = (h, o = {}) => fin(h, { k: KIND.paint, gloss: 0.32, ...o }), C = (h, o = {}) => fin(h, { k: KIND.cloth, gloss: 0.08, ...o }), M = (h, o = {}) => fin(h, { k: KIND.chrome, gloss: 0.5, ...o }), R = (h, o = {}) => fin(h, { k: KIND.rubber, gloss: 0.25, ...o }), G = (h, glow = 1) => fin(h, { k: KIND.glass, gloss: 0.6, glow }), W = (h, o = {}) => fin(h, { k: KIND.wood, gloss: 0.3, pat: [PAT.grain, 0, 0, 0], ...o }), H = (h) => fin(h, { k: KIND.hair, gloss: 0.1, pat: [PAT.strand, 3, 0.6, 0] }), L = (h) => fin(h, { k: KIND.rubber, gloss: 0.3, pat: [PAT.leather, 0, 0, 0] });
const brass = M('#c39a4c', { gloss: 0.72 }), iron = M('#5a5f66', { gloss: 0.35 }), dark = P('#26272c', { gloss: 0.2 }), bone = P('#e6dfcc'), red = P('#b3281f', { gloss: 0.5 });
const collar = (K, x, y, z, r = 1.0) => { K.lathe([[y + 0.1, r * 0.86], [y - 0.1, r], [y - 0.7, r]].map((e) => [e[0], e[1], e[1], x, z]), brass, { seg: 12, top: dark }); };
const stitch = (K, a, b, n, len = 0.9) => { for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, x = lerp(a[0], b[0], t), y = lerp(a[1], b[1], t), z = lerp(a[2], b[2], t); K.rod([x - 0.1, y - len / 2, z - 0.1], [x + 0.1, y + len / 2, z - 0.1], 0.11, H(i % 2 ? '#1c1a1e' : '#3a2a2a'), { seg: 4 }); } };

const RIG = {
  // ---- a ship's lamp: hoops, a hood, a handle; the flame is at the back of the head
  lantern(J) {
    const K = J('base'); K.lathe([[2.2, 5.2], [1.6, 5.8], [0.4, 5.6], [0, 5.0]], brass, { seg: 14, cap: true }); K.ring(0, 2.5, 0, 5.4, 0.3, iron); collar(K, 0, 2.6, 0, 1.0);
    for (let i = 0; i < 6; i++) { const a = (i + 0.5) / 6 * TAU, x = Math.sin(a) * 5.5, z = Math.cos(a) * 5.5; K.rod([x, 2.0, z], [x, 13.4, z], 0.26, iron, { seg: 4 }); } for (const y of [6.0, 10.0]) K.ring(0, y, 0, 5.6, 0.14, iron);
    K.lathe([[17.4, 1.2], [16.8, 2.2], [15.4, 3.4], [14.0, 5.9], [13.2, 6.2]], P('#5a3a24'), { seg: 14, top: true, bot: dark }); K.lathe([[18.6, 1.7], [18.0, 1.9], [17.4, 1.2]], brass, { seg: 10, top: true }); for (const s of [-1, 1]) K.lathe([[2.0, 0.6], [1.0, 0.6]].map((e) => [e[0] - 0.4, e[1], e[1], s * 3.4, 4.8]), red, { seg: 8, cap: true });
    K.tube([[-5.6, 13.6, 0], [-6.6, 18.0, 0], [-3.4, 22.6, 0], [3.4, 22.6, 0], [6.6, 18.0, 0], [5.6, 13.6, 0]], 0.26, iron, { seg: 5 }); K.rod([-2.2, 22.6, 0], [2.2, 22.6, 0], 0.62, W('#7a4c2a'), { seg: 8 });
    const F = J('flame', 0, 5.6, 3.9); F.lathe([[4.4, 0.05], [2.8, 0.9], [1.0, 1.2], [0, 0.6]], G('#ffb030', 1), { seg: 6 }); F.lathe([[2.8, 0.05], [1.4, 0.5], [0.3, 0.3]].map((e) => [e[0], e[1], e[1], 0, -0.5]), G('#fff0b8', 1), { seg: 6 }); F.lathe([[0.1, 1.6], [-2.8, 1.9]], brass, { seg: 8, cap: true });
    const S = J('shut'); for (let i = 0; i < 9; i++) { const a = (i / 9 - 0.5) * 2.4; S.box(Math.sin(a) * 5.75, 8.0, -Math.cos(a) * 5.75, 1.75, 10.6, 0.3, P('#4a3020'), { ch: 0.04, r: [0, -a, 0] }); }
    return { neck: [0, 2.6, 0], k: 0.86, h: 23, mid: 9, rad: 7, hold: { at: [-0.11, -0.2, -0.1], turn: [-0.26, Math.PI - 0.42, 0.02], k: 0.36 }, step(j, s) { const f = (s.rs.hood ? 0.35 : 1) * s.on; j.flame.scale.set(1, Math.max(0.05, f * (0.9 + 0.14 * Math.sin(s.t * 13) + 0.1 * Math.sin(s.t * 21.7))), 1); j.shut.visible = !!s.rs.hood; } };
  },
  // ---- a stave with bells on it; one is known by one's staff
  staff(J) {
    const K = J('base'); for (let i = 0; i < 8; i++) K.lathe([[i * 4.6 + 4.7, 0.62 + (i % 2) * 0.06], [i * 4.6 + 2.2, 0.76], [i * 4.6, 0.6]].map((e) => [e[0], e[1], e[1], Math.sin(i * 1.3) * 0.16, 0]), W(i % 2 ? '#7e5430' : '#8a5c34'), { seg: 7 }); K.lathe([[1.6, 0.8], [0, 0.4]], iron, { seg: 8, cap: true });
    K.lathe([[24.4, 1.0], [15.2, 0.95]], L('#6a4022'), { seg: 8 }); for (let i = 0; i < 6; i++) K.ring(0, 16.4 + i * 1.5, 0, 1.0, 0.13, H('#cbb58a')); K.lathe([[37.4, 1.7], [36.6, 1.9], [35.0, 0.9]], brass, { seg: 10, top: true }); collar(K, 0, 37.8, 0, 1.0);
    K.tube([[0, 34.6, 0.6], [0, 37.4, 4.2], [0, 43.0, 5.8], [0, 48.4, 3.4], [0, 49.6, -0.4], [0, 47.6, -2.6]], (t) => 0.72 - t * 0.3, W('#8a5c34'), { seg: 6 });
    const B = J('bells', 0, 47.4, -2.6); B.rod([0, 0.2, 0], [0, -1.2, 0], 0.1, iron, { seg: 4 }); for (const [x, y, c] of [[-0.9, -1.8, brass], [0.9, -2.0, brass], [0, -2.8, M('#c3c7cc')]]) { B.lathe([[0.3, 0.16], [0, 0.42], [-0.9, 0.74], [-1.1, 0.8]].map((e) => [y + e[0], e[1], e[1], x, 0]), c, { seg: 8 }); }
    for (let i = 0; i < 3; i++) K.box((i - 1) * 0.9, 32.4 - i * 0.9, 1.0, 0.7, 4.4 - i, 0.12, C(['#b8402c', '#e8d7ac', '#3f6a8a'][i]), { ch: 0, r: [0.1, 0, (i - 1) * 0.16] });
    return { neck: [0, 37.8, 0], k: 0.9, h: 50, mid: 40, rad: 8, hold: { at: [-0.05, -0.98, -0.06], turn: [0.05, Math.PI - 0.45, 0.06], k: 0.54 }, step(j, s) { j.bells.rotation.z = Math.sin(s.t * 3.1) * 0.12; j.bells.rotation.x = Math.sin(s.t * 2.3) * 0.08; } };
  },
  // ---- a porter's frame, and somebody strapped to the top of it to see what is coming up behind
  frame(J) {
    const K = J('base'), wd = W('#8a5f38'); for (const s of [-1, 1]) { K.box(s * 4.6, 12, 0, 1.0, 24, 1.1, wd, { ch: 0.12 }); K.box(s * 3.9, 11, -1.4, 1.5, 15, 0.4, L('#5a3a22'), { ch: 0.1, r: [0.06, 0, s * 0.03] }); K.box(s * 3.9, 17.6, -1.75, 1.0, 1.2, 0.3, brass, { ch: 0.06 }); } for (const y of [1.6, 8.2, 15.0, 22.4]) K.box(0, y, 0.1, 9.6, 0.9, 0.9, wd, { ch: 0.1 }); K.box(0, 0.9, 3.0, 9.8, 0.7, 6.4, wd, { ch: 0.1 });
    K.push(0, 4.4, 3.2, 0, 0, Math.PI / 2); K.lathe([[5.8, 2.5], [5.4, 2.9], [-5.4, 2.9], [-5.8, 2.5]], C('#6a7a4e', { pat: [PAT.plaid, 0, 0, 0] }), { seg: 10, cap: true }); K.pop(); for (const s of [-1, 1]) K.ring(s * 3.2, 4.4, 3.2, 3.0, 0.24, L('#4a2f1c'), { r: [0, 0, Math.PI / 2] });
    K.box(0, 11.4, 2.6, 7.8, 6.2, 4.0, C('#8a7a56', { pat: [PAT.weave, 0, 0, 0] }), { ch: 0.7 }); K.box(0, 13.6, 4.7, 4.2, 2.4, 0.4, L('#6a4022'), { ch: 0.1 }); K.box(3.0, 9.6, 5.0, 1.8, 2.8, 1.4, M('#a9b0b4'), { ch: 0.3 });
    K.box(0, 23.4, 0.4, 5.6, 1.2, 3.4, iron, { ch: 0.2 }); collar(K, 0, 24.5, 0.4, 1.0); for (const s of [-1, 1]) K.tube([[s * 2.4, 23.6, 0.4], [s * 4.4, 26.6, 0.8], [s * 4.2, 30.4, 1.4]], 0.24, iron, { seg: 4 });
    const Q = J('mirror', 4.4, 30.4, 1.4); Q.disc(0, 0.8, 0, 1.5, brass, { th: 0.3 }); Q.disc(0, 0.8, -0.2, 1.2, M('#dfe6ea', { gloss: 0.95 }), { th: 0.1 }); const V = J('flag', -4.2, 30.4, 1.4); V.box(-1.4, 1.2, 0, 2.6, 1.5, 0.1, red, { ch: 0 });
    return { neck: [0, 24.5, 0.4], face: [0, Math.PI, 0], k: 0.92, h: 34, mid: 24, rad: 9, hold: { at: [-0.05, -0.62, -0.06], turn: [0.05, -0.55, 0.04], k: 0.5 }, step(j, s) { j.mirror.rotation.y = Math.sin(s.t * 0.7) * 0.5; j.flag.rotation.y = Math.sin(s.t * 5) * 0.24; } };
  },
  // ---- a speaking-horn: everything that goes in at the mouth comes out as if it mattered
  horn(J) {
    const K = J('base'); K.box(0, 2.0, 1.2, 2.2, 4.6, 2.4, L('#5a3a22'), { ch: 0.5, r: [0.16, 0, 0] }); K.box(0, 1.8, -0.4, 0.5, 1.9, 0.6, brass, { ch: 0.1 }); K.box(0, 4.6, 0, 4.6, 0.9, 4.4, brass, { ch: 0.24 }); collar(K, 0, 5.2, 0.4, 1.0);
    K.push(0, 7.9, -3.4, Math.PI / 2, 0, 0); K.lathe([[0.6, 1.1], [0, 1.5], [-3.4, 2.0], [-7.0, 3.4], [-9.4, 5.4], [-10.6, 7.2], [-11.0, 7.5]], brass, { seg: 14 }); K.lathe([[-10.8, 7.1], [-9.2, 5.1], [-6.8, 3.1], [-3.2, 1.7]], P('#6a2a22'), { seg: 14 }); K.ring(0, -11.0, 0, 7.4, 0.3, M('#a8792f')); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; K.rod([Math.sin(a) * 2.0, -3.4, Math.cos(a) * 2.0], [Math.sin(a) * 7.2, -10.6, Math.cos(a) * 7.2], 0.14, M('#a8792f'), { seg: 4 }); } K.pop();
    for (const s of [-1, 1]) K.tube([[s * 2.0, 5.0, 0.6], [s * 4.6, 6.4, -1.2], [s * 2.0, 7.6, -4.4]], 0.22, iron, { seg: 4 }); K.chain([[1.0, 0, 2.0], [2.2, -1.6, 2.6], [0.6, -2.6, 3.0]], [0.3, 0.3], iron, { n: 4 });
    return { neck: [0, 5.2, 0.4], k: 0.9, h: 15, mid: 8, rad: 7, hold: { at: [-0.03, -0.06, -0.1], turn: [0.06, 1.2, 0], k: 0.36 }, step(j, s) { j.base.scale.z = 1 + (s.talk || 0) * 0.05; } };
  },
  // ---- two handles and a prong; between them, somebody whose teeth sing
  fork(J) {
    const K = J('base'), cu = M('#b87333', { gloss: 0.6 }); for (const s of [-1, 1]) { K.tube([[0, 3.2, 0], [s * 2.6, 2.8, 4.0], [s * 5.6, 2.2, 10.2]], 0.62, W('#8a5c34'), { seg: 6 }); K.push(s * 5.2, 2.3, 9.2, Math.PI / 2 + 0.06, 0, -s * 0.42); K.lathe([[2.0, 0.9], [-2.0, 0.9]], L('#3a2a22'), { seg: 8, cap: true }); K.pop(); }
    K.lathe([[4.4, 1.6], [2.2, 1.9]], cu, { seg: 10, cap: true }); collar(K, 0, 4.8, 0, 1.0);
    K.tube([[0, 3.2, 0], [0, 3.0, -5.0], [0, 3.4, -11.6]], 0.4, cu, { seg: 6 }); { const p = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU * 6; p.push([Math.sin(a) * 1.3, 3.1 + Math.cos(a) * 1.3, -3.6 - i / 40 * 5.6]); } K.tube(p, 0.16, cu, { seg: 4 }); } K.wires(0, 4.0, 1.2, 3, 2.4);
    const T = J('tip', 0, 3.4, -11.8); T.ball(0, 0, -0.4, 0.9, G('#7fe0d0', 0.9), { seg: 8, n: 5 }); T.ring(0, 0, -0.4, 1.4, 0.14, cu); const N = J('needle', 0, 4.9, -2.4); N.disc(0, 0.6, 0, 1.4, bone, { th: 0.3 }); N.box(0, 1.0, -0.24, 0.2, 1.1, 0.08, red, { ch: 0 });
    return { neck: [0, 4.8, 0], face: [0, Math.PI, 0], k: 0.86, h: 13, mid: 7, rad: 6.5, hold: { at: [-0.04, -0.1, -0.1], turn: [0.14, 0.2, 0], k: 0.52 }, step(j, s) { const b = 0.5 + 0.5 * Math.sin(s.t * 7); j.tip.scale.setScalar(0.85 + 0.25 * b * s.on); j.tip.rotation.x = Math.sin(s.t * 23) * 0.04 * s.on; j.needle.rotation.z = Math.sin(s.t * 1.7) * 0.5 * s.on; } };
  },
  // ---- canvas, two sticks, a long tail: and what is tied where they cross
  kite(J) {
    const K = J('base'), A = C('#c8433a', { pat: [PAT.weave, 0, 0, 0] }), B = C('#f0e4c6', { pat: [PAT.weave, 0, 0, 0] }), top = [0, 36, 0], l = [-13, 23, 0], r = [13, 23, 0], bot = [0, 1.0, 0], m = [0, 23, -0.6];
    for (const [a, b, f] of [[top, l, A], [l, bot, B], [bot, r, A], [r, top, B]]) { K.quad(a, b, m, m, f, [0, 0, 6, 0, 0, 6, 0, 6], [8, 8]); K.quad(b, a, m, m, f, [0, 0, 6, 0, 0, 6, 0, 6], [8, 8]); K.chain([a, b], [0.3, 0.3], H('#cbb58a'), { n: 4 }); }
    K.rod([0, 0.6, 0.3], [0, 36.4, 0.3], 0.34, W('#9a6c40'), { seg: 5 }); K.chain([[-13.2, 23, 0.3], [0, 23.8, 0.5], [13.2, 23, 0.3]], [0.55, 0.5], W('#9a6c40'), { n: 6 }); K.lathe([[19.6, 1.7], [18.6, 1.9]].map((e) => [e[0], e[1], e[1], 0, -1.6]), L('#6a4022'), { seg: 10, cap: true }); collar(K, 0, 20.0, -1.6, 0.95); for (const s of [-1, 1]) K.chain([[s * 0.8, 19.0, -1.4], [s * 3.2, 21.6, -0.8], [s * 0.6, 27.6, -0.5]], [0.6, 0.16], L('#5a3a22'), { n: 5 });
    const T = J('tail', 0, 1.0, 0.2); for (let i = 0; i < 6; i++) { T.box(Math.sin(i * 1.3) * 0.7, -1.2 - i * 2.6, 0.6 + i * 0.7, 0.14, 2.8, 0.14, H('#cbb58a'), { ch: 0 }); for (const s of [-1, 1]) T.box(Math.sin(i * 1.3) * 0.7 + s * 0.9, -2.2 - i * 2.6, 0.6 + i * 0.7, 1.5, 0.9, 0.1, [C('#e8c23a'), C('#3f7fb8'), C('#d0453a')][i % 3], { ch: 0, t: [0.6, 1], r: [0, 0, s * 0.3] }); }
    const S = J('reel', 6.5, 4.0, -3.2); S.push(0, 0, 0, 0, 0, Math.PI / 2); S.lathe([[2.2, 0.8], [1.4, 0.7], [1.2, 1.5], [-1.2, 1.5], [-1.4, 0.7], [-2.2, 0.8]], W('#8a5c34'), { seg: 8, cap: true }); S.lathe([[1.1, 1.7], [-1.1, 1.7]], H('#e6dcc0'), { seg: 8 }); S.pop();
    return { neck: [0, 20.0, -1.6], k: 0.84, h: 37, mid: 21, rad: 10, lean: -0.5, hold: { at: [-0.07, -0.38, -0.32], turn: [-0.1, Math.PI - 0.4, 0.14], k: 0.44 }, step(j, s) { const w = s.rs.up ? 1 : 0.25, down = !s.worn && !s.rs.up; j.tail.rotation.z = Math.sin(s.t * 3.4) * 0.3 * w; j.tail.rotation.x = down ? -1.04 : 0.4 * w; j.base.rotation.z = Math.sin(s.t * 1.9) * 0.1 * w; j.reel.rotation.x += s.rs.up ? s.dt * 9 : 0; j.base.visible = j.tail.visible = !(s.rs.up && s.worn); } };
  },
  // ---- an adding machine with somebody to be ashamed of the total
  ledger(J) {
    const K = J('base'), gr = P('#2f5a4a'); K.box(0, 3.4, 0, 11.4, 6.8, 7.6, gr, { ch: 0.5, t: [0.92, 0.7], tz: 0.8 }); K.box(0, 0.3, 0, 12.0, 0.7, 8.2, brass, { ch: 0.14 }); collar(K, 0, 7.4, 1.0, 1.0);
    for (let r = 0; r < 3; r++) for (let i = 0; i < 5; i++) { K.push((i - 2) * 1.9, 2.4 + r * 1.55, -3.9 + r * 0.46, -0.3, 0, 0); K.lathe([[0.62, 0.62], [0, 0.7]], (i + r * 5) % 7 === 3 ? red : bone, { seg: 8, cap: true }); K.pop(); } K.box(0, 6.4, -2.6, 8.4, 1.5, 0.5, dark, { ch: 0.1 }); K.text('0412.60', 0, 6.4, -2.9, 0.2, G('#ffcf6a', 0.8));
    K.push(-3.6, 8.2, 1.4, 0, 0, Math.PI / 2); K.lathe([[1.5, 1.2], [-1.5, 1.2]], bone, { seg: 8, cap: true }); K.pop(); K.chain([[-3.6, 9.2, 0.4], [-3.6, 10.0, -1.8], [-3.6, 7.6, -4.4], [-3.4, 3.0, -5.6]], [2.4, 0.08], P('#f2eee0'), { n: 7 });
    const Q = J('crank', 6.2, 4.6, 0.6); Q.rod([0, 0, 0], [0.9, 0, 0], 0.4, iron, { seg: 6 }); Q.rod([0.9, 0, 0], [0.9, 3.0, 0], 0.26, iron, { seg: 4 }); Q.rod([0.6, 3.0, 0], [2.4, 3.0, 0], 0.5, red, { seg: 6 }); for (const s of [-1, 1]) K.chain([[s * 5.4, 6.4, 1.6], [s * 6.8, 10.0, 2.6], [s * 4.0, 15.0, 3.0]], [0.42, 0.42], brass, { n: 8 });
    return { neck: [0, 7.4, 1.0], k: 0.9, h: 17, mid: 8, rad: 7, hold: { at: [-0.08, -0.16, -0.08], turn: [0.24, Math.PI - 0.35, 0], k: 0.42 }, step(j, s) { j.crank.rotation.x -= (s.talk > 0.05 ? 6 : 0.4 * Math.max(0, Math.sin(s.t * 0.8))) * s.dt * s.on; } };
  },
  // ---- a bowl on chains.  What burns in it is under the chin
  censer(J) {
    const K = J('bowl', 0, 0, 0), S = M('#c3a14c', { gloss: 0.7 }); K.lathe([[5.4, 6.0], [4.2, 5.8], [2.2, 4.2], [1.2, 1.8], [0.6, 2.6], [0, 2.8]], S, { seg: 14, bot: true }); K.ring(0, 5.4, 0, 6.0, 0.34, brass); for (let i = 0; i < 10; i++) { const a = i / 10 * TAU; K.box(Math.sin(a) * 5.55, 3.7, Math.cos(a) * 5.55, 1.1, 1.3, 0.3, dark, { ch: 0.1, r: [0.3, a, 0] }); }
    K.lathe([[5.0, 5.4], [4.6, 5.0]], P('#2a2422'), { seg: 12, cap: true }); collar(K, 0, 5.4, 0, 1.0); for (let i = 0; i < 9; i++) { const a = i * 2.4, q = 2.4 + (i % 3) * 0.9; K.box(Math.sin(a) * q, 5.2, Math.cos(a) * q, 1.2, 0.8, 1.1, P(i % 2 ? '#3a2e2a' : '#4a3a34'), { ch: 0.24, r: [i, a, 0] }); }
    const E = J('coals'); for (let i = 0; i < 8; i++) { const a = i * 2.4 + 1, q = 2.2 + (i % 4) * 0.8; E.box(Math.sin(a) * q, 5.34, Math.cos(a) * q, 0.9, 0.7, 0.9, G('#ff6a24', 1), { ch: 0.2, r: [i, a, 0] }); }
    for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.5, x = Math.sin(a) * 6.0, z = Math.cos(a) * 6.0, n = 15; for (let k = 0; k < n; k++) { const t = (k + 0.5) / n, w = k % 2 ? 0.46 : 0.12, d = k % 2 ? 0.12 : 0.46; K.push(lerp(x, 0, t), lerp(5.6, 26, t), lerp(z, 0, t), Math.atan2(z, 20.4), a, -Math.atan2(x, 20.4)); for (const q of [-1, 1]) { K.box(w * q * (k % 2 ? 1 : 0), 0, d * q * (k % 2 ? 0 : 1), 0.2, 1.7, 0.2, S, { ch: 0 }); K.box(0, q * 0.8, 0, w * 2 + 0.16, 0.2, d * 2 + 0.16, S, { ch: 0 }); } K.pop(); } } K.lathe([[27.2, 0.3], [26.6, 1.4], [25.4, 1.7]], S, { seg: 8, bot: true }); K.ring(0, 28.4, 0, 1.3, 0.24, S, { r: [Math.PI / 2, 0, 0] });
    return { neck: [0, 5.4, 0], k: 0.86, h: 29, mid: 9, rad: 7, hold: { at: [-0.13, -0.2, -0.1], turn: [-0.1, Math.PI - 0.4, 0], k: 0.42 }, hang: 28.4, step(j, s) { j.coals.visible = !!s.rs.lit; const q = s.worn ? Math.sin(s.t * 1.7) * 0.12 : 0; j.bowl.rotation.z = q; j.bowl.position.set(Math.sin(q) * 28.4, 28.4 * (1 - Math.cos(q)), 0); } };
  },
  // ---- the shoulder of a coat, and what has been sewn to it
  whisper(J) {
    const K = J('base'), wool = C('#3a3640', { pat: [PAT.weave, 0, 0, 0] }), wool2 = C('#2c2932', { pat: [PAT.weave, 0, 0, 0] }), lin = C('#7a2f38');
    K.lathe([[4.0, 2.2, 2.0], [3.4, 4.6, 3.6], [1.6, 6.6, 4.8], [0, 6.9, 5.0]].map((e) => [e[0], e[1], e[2]]), wool, { seg: 12, top: true }); K.chain([[4.6, 2.6, 0], [8.2, 0.4, 0.2], [9.8, -5.0, 0.5]], (t) => [6.4 - t * 1.8, 6.4 - t * 1.6], wool, { n: 6, up: [0, 0, -1] }); K.box(9.9, -5.6, 0.5, 4.8, 0.5, 4.9, lin, { ch: 0.1 }); K.box(-5.0, 1.2, -2.6, 5.4, 4.2, 0.7, wool2, { ch: 0.14, r: [0.1, 0.3, -0.3] }); for (let i = 0; i < 3; i++) K.disc(-5.0 + i * 1.3, 1.6 - i * 0.2, -3.2, 0.42, brass, { th: 0.16, r: [0, 0.3, 0] });
    K.lathe([[4.6, 1.6], [4.0, 2.3], [3.4, 2.6]], lin, { seg: 10 }); collar(K, 0, 4.7, 0, 0.95); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; K.push(Math.sin(a) * 2.2, 4.3, Math.cos(a) * 2.2, 0, a, 0); stitch(K, [0, 0, 0], [0, 0, 0.01], 1, 1.7); K.pop(); }
    K.chain([[5.6, 3.0, -2.6], [2.0, 5.6, -3.0], [-1.6, 4.2, -3.2]], [0.22, 0.22], M('#d9dde0', { gloss: 0.9 }), { n: 6 }); K.lathe([[0.4, 0.06], [-3.0, 0.14]].map((e) => [e[0] + 3.8, e[1], e[1], 6.0, -2.4]), M('#d9dde0', { gloss: 0.9 }), { seg: 4 }); K.tube([[6.0, 4.2, -2.4], [7.6, 5.4, -3.0], [6.6, 2.2, -4.2], [8.4, 1.0, -3.6]], 0.08, H('#1c1a1e'), { seg: 4 });
    return { neck: [0, 4.7, 0], face: [0.06, 0.42, -0.24], k: 0.88, h: 14, mid: 7, rad: 6.5, hold: { at: [-0.06, -0.12, -0.06], turn: [-0.16, Math.PI - 0.6, 0.05], k: 0.44 }, step(j, s) { const b = Math.sin(s.t * 1.5) * 0.02; j.base.scale.set(1 + b, 1 - b, 1); } };
  },
  // ---- somebody to stand behind
  shield(J) {
    const K = J('base'), st = M('#7a828a', { gloss: 0.45 }), rd = P('#9a2f28'), out = [[0, 30], [8.6, 28.6], [12.2, 23], [12.4, 14], [9.4, 6], [0, 0]];
    for (let i = 0; i < out.length - 1; i++) for (const s of [-1, 1]) { const a = out[i], b = out[i + 1], c = [0, 15], z = (p) => Math.abs(p[0]) * 0.16, A = [s * a[0], a[1], z(a)], B = [s * b[0], b[1], z(b)], D = [0, c[1], -0.8], f = (i + (s > 0 ? 1 : 0)) % 2 ? st : rd; const X = s > 0 ? [B, A] : [A, B]; K.quad(X[0], D, X[1], X[1], f, [0, 0, 0, 8, 8, 0, 8, 0], [10, 10]); K.quad(X[1], D, X[0], X[0], W('#6a4a2a'), [0, 0, 0, 8, 8, 0, 8, 0], [10, 10]); K.chain([A, B], [1.2, 1.0], iron, { n: 3 }); }
    for (let i = 0; i < 14; i++) { const t = i / 14 * (out.length - 1), k = Math.floor(t), u = t - k, x = lerp(out[k][0], out[k + 1][0], u), y = lerp(out[k][1], out[k + 1][1], u); for (const s of [-1, 1]) K.ball(s * x * 0.93, lerp(y, 15, 0.07), x * 0.15 - 0.5, 0.5, brass, { seg: 5, n: 3 }); }
    K.ring(0, 15.6, -1.0, 5.8, 0.8, iron, { r: [Math.PI / 2, 0, 0] }); K.lathe([[0.8, 5.6], [-1.6, 5.2]].map((e) => [e[0], e[1]]), dark, { seg: 1 }); K.push(0, 15.6, 0.2, Math.PI / 2, 0, 0); K.lathe([[-0.6, 5.6], [-3.6, 5.0]], dark, { seg: 14, cap: true }); K.pop(); for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.78; K.lathe([[0, 0.7], [-0.2, 0.7]], iron, { seg: 4 }); K.push(Math.sin(a) * 6.0, 15.6 + Math.cos(a) * 6.0, -1.6, -Math.PI / 2, 0, 0); K.lathe([[2.4, 0.05], [0, 0.72]], st, { seg: 6 }); K.pop(); }
    for (const y of [19.4, 10.4]) K.tube([[-4.6, y, 1.6], [-2.4, y, 4.2], [2.4, y, 4.2], [4.6, y, 1.6]], 0.6, L('#4a2f1c'), { seg: 5 }); for (const [x, y] of [[-7.4, 21], [6.6, 9.6], [8.2, 18]]) { K.chain([[x - 1.4, y + 1.2, 0], [x, y, 0], [x + 1.6, y - 0.8, 0]], [0.4, 0.3], M('#c9d0d4'), { n: 3 }); }
    return { neck: [0, 12.2, -0.4], k: 0.84, h: 30, mid: 15, rad: 11, lean: -0.24, hold: { at: [-0.12, -0.44, -0.16], turn: [0.02, Math.PI * 2 - 0.34, 0.03], k: 0.46 }, step() {} };
  },
  // ---- a hook, two bottles, a line in and a line out
  drip(J) {
    const K = J('base'), S = M('#cfd3d8', { gloss: 0.8 }), blood = R('#a3201c', { gloss: 0.7 }), clear = G('#bfe8ee', 0.16); K.rod([0, 0.6, 1.6], [0, 32, 1.6], 0.42, S, { seg: 6 }); for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.78; K.rod([0, 1.2, 1.6], [Math.sin(a) * 5.2, 0.5, 1.6 + Math.cos(a) * 5.2], 0.34, S, { seg: 4 }); K.ball(Math.sin(a) * 5.2, 0.4, 1.6 + Math.cos(a) * 5.2, 0.55, R('#2a2a2e'), { seg: 6, n: 4 }); }
    for (const s of [-1, 1]) K.tube([[0, 31.4, 1.6], [s * 3.6, 32.6, 1.6], [s * 5.2, 30.8, 1.6], [s * 4.6, 29.4, 1.6]], 0.28, S, { seg: 5 });
    K.lathe([[29.0, 0.5], [28.2, 1.9], [21.6, 1.9], [20.4, 0.7]].map((e) => [e[0], e[1], e[1], -4.6, 1.6]), clear, { seg: 10, cap: true }); K.lathe([[26.0, 1.78], [21.6, 1.78], [20.6, 0.66]].map((e) => [e[0], e[1], e[1], -4.6, 1.6]), G('#8fe0dc', 0.3), { seg: 10, cap: true }); K.lathe([[29.0, 0.5], [28.2, 1.9], [21.6, 1.9], [20.4, 0.7]].map((e) => [e[0], e[1], e[1], 4.6, 1.6]), G('#d8c8c4', 0.05), { seg: 10, cap: true }); K.lathe([[24.4, 1.96], [21.6, 1.96], [20.5, 0.74]].map((e) => [e[0], e[1], e[1], 4.6, 1.6]), blood, { seg: 10, cap: true }); K.box(4.6, 26.6, -0.4, 2.2, 1.4, 0.1, bone, { ch: 0 }); K.text('A NEG', 4.6, 26.6, -0.5, 0.11, red);
    K.box(0, 11.4, -0.2, 6.0, 0.6, 5.6, S, { ch: 0.2 }); collar(K, 0, 12.4, -0.4, 1.0); K.tube([[-4.6, 20.4, 1.6], [-5.0, 15.0, 1.2], [-2.0, 11.8, 0.4], [-0.6, 12.0, 0.2]], 0.26, clear, { seg: 5 }); K.tube([[4.6, 20.4, 1.6], [5.4, 14.6, 1.0], [2.0, 11.6, 0.4], [0.6, 12.0, 0.2]], 0.28, blood, { seg: 5 }); K.tube([[1.6, 11.2, -1.8], [4.6, 7.0, -3.4], [2.0, 3.0, -4.4], [4.4, 1.0, -5.8]], 0.26, blood, { seg: 5 }); K.rod([4.4, 1.0, -5.8], [5.6, 0.4, -7.4], 0.14, S, { seg: 4 }); K.box(0, 8.4, 0.6, 3.4, 4.0, 1.6, P('#dfe6e4'), { ch: 0.24 }); K.disc(0, 9.2, -0.3, 1.0, dark, { th: 0.2 });
    const D = J('drop', 4.6, 20.2, 1.6); D.ball(0, 0, 0, 0.34, blood, { seg: 5, n: 3 }); const Q = J('pip', 0, 9.2, -0.5); Q.box(0, 0.34, 0, 0.16, 0.8, 0.06, G('#8affc0', 1), { ch: 0 });
    return { neck: [0, 12.4, -0.4], k: 0.86, h: 33, mid: 16, rad: 8, hold: { at: [-0.11, -0.44, -0.1], turn: [-0.2, Math.PI - 0.4, 0.02], k: 0.42 }, step(j, s) { const u = (s.t * 0.8) % 1; j.drop.position.y = 20.2 - u * u * 6; j.drop.visible = u < 0.9 && s.on > 0.1; j.pip.rotation.z = Math.sin(s.t * 6.2) * 0.8 * s.on; } };
  },
  // ---- jaws; and a tongue for the plate one steps on
  trap(J) {
    const K = J('base'), ir = M('#6a6a6e', { gloss: 0.3 }), rust = M('#6e4630', { gloss: 0.15 }); K.ring(0, 0.6, 0, 7.2, 0.5, ir); K.box(0, 0.45, 0, 20, 0.5, 1.8, rust, { ch: 0.1 }); K.box(0, 0.45, 0, 1.8, 0.5, 14, rust, { ch: 0.1 }); for (const s of [-1, 1]) { K.chain([[s * 8.0, 0.8, 0], [s * 11.0, 1.8, 0], [s * 13.4, 0.8, 0]], [2.0, 0.5], ir, { n: 4 }); K.lathe([[2.0, 1.0], [0.4, 1.1]].map((e) => [e[0], e[1], e[1], s * 8.2, 0]), rust, { seg: 8, cap: true }); }
    K.lathe([[1.4, 2.4], [0.4, 3.0]], ir, { seg: 10, cap: true }); collar(K, 0, 1.8, 0.4, 1.0); for (let i = 0; i < 9; i++) K.ring(9 + Math.sin(i) * 0.5, 0.4, 4.0 + i * 1.2, 0.8, 0.2, ir, { r: [i % 2 ? Math.PI / 2 : 0, 0.3, 0] }); K.rod([9, 2.6, 15], [9.4, -1.0, 15.4], 0.5, rust, { seg: 5 });
    const jaw = (n, d) => { const Q = J(n, 0, 0.9, 0), p = []; for (let i = 0; i <= 10; i++) { const a = i / 10 * Math.PI; p.push([Math.cos(a) * 7.4, 0, d * Math.sin(a) * 9.4]); } Q.chain(p, [0.9, 0.8], ir, { n: 12, up: [0, 1, 0] }); for (let i = 1; i < 10; i++) { const q = p[i]; Q.lathe([[2.4, 0.06], [0.2, 0.62]].map((e) => [e[0], e[1], e[1], q[0], q[2]]), M('#a9a49c', { gloss: 0.5 }), { seg: 5 }); } }; jaw('jf', -1); jaw('jb', 1);
    return { neck: [0, 1.8, 0.4], face: [0.16, 0, 0], k: 0.84, h: 12, mid: 6, rad: 8.5, hold: { at: [-0.09, -0.1, -0.16], turn: [0.5, Math.PI - 0.3, 0], k: 0.42 }, step(j, s) { const c = s.rs.set ? 0 : 1, k = 1 - Math.exp(-s.dt * (c ? 26 : 5)); j.k = (j.k ?? c) + (c - (j.k ?? c)) * k; const a = j.k * (s.rs.sprung ? 1.12 : 0.62); j.jf.rotation.x = -a * -1; j.jb.rotation.x = -a; } };
  },
  // ---- a frock with a hole in the bottom of it, for somebody's hand
  puppet(J) {
    const K = J('base'), fr = C('#5a7a9a', { pat: [PAT.checker, 1, 0, 0xe8dcc0] }), tr = C('#d9a441'); K.lathe([[13.2, 1.5, 1.3], [12.4, 3.0, 2.2], [9.4, 3.4, 2.6], [5.4, 4.2, 3.4], [0.6, 5.6, 4.8], [0, 5.5, 4.7]].map((e) => [e[0], e[1], e[2]]), fr, { seg: 12, bot: dark }); K.lathe([[1.5, 5.75, 4.95], [0.2, 5.95, 5.15]], tr, { seg: 12 }); K.lathe([[13.4, 1.7], [12.2, 3.0]], C('#f0ead8'), { seg: 10 }); collar(K, 0, 13.6, 0, 0.95); for (let i = 0; i < 3; i++) K.disc(0, 11.4 - i * 2.4, -2.7 - i * 0.36, 0.5, [red, tr, red][i], { th: 0.24 }); K.box(-2.2, 5.0, -3.4, 2.0, 1.8, 0.14, C('#b8402c', { pat: [PAT.plaid, 0, 0, 0] }), { ch: 0, r: [-0.14, 0.2, 0.1] });
    for (const [n, s] of [['al', -1], ['ar', 1]]) { const A = J(n, s * 2.8, 11.8, 0); A.chain([[0, 0, 0], [s * 3.0, -1.4, -0.6], [s * 5.2, -1.6, -1.6]], (t) => [2.4 - t * 0.5, 2.2 - t * 0.4], fr, { n: 4 }); A.ball(s * 5.8, -1.6, -1.9, [1.1, 1.0, 1.0], C('#eec9a0'), { seg: 6, n: 4 }); A.box(s * 5.0, -1.55, -1.5, 0.6, 2.3, 2.2, tr, { ch: 0.2 }); }
    return { neck: [0, 13.6, 0], k: 0.86, h: 22, mid: 14, rad: 7, hold: { at: [-0.03, -0.17, -0.06], turn: [-0.18, Math.PI - 0.3, 0], k: 0.4 }, step(j, s) { const w = s.worn ? 1 : 0.16, k = s.talk > 0.05 ? 1 : 0.3; j.al.rotation.set(0, 0, 0.12 * Math.sin(s.t * 3) * w - (s.worn ? 0.3 : -0.5)); j.ar.rotation.set(0, 0, -Math.sin(s.t * 7) * 0.4 * w * k + (s.worn ? 0.5 : -0.5)); j.base.rotation.z = Math.sin(s.t * 2.1) * 0.06 * w; } };
  },
};
export const RIG_KEYS = Object.keys(RIG);

const made = new Map();
// its geometry is made once; what moves is each one's own
export function rigOf(key) {
  if (!RIG[key]) return null;
  let e = made.get(key); if (e) return e;
  const kits = {}, at = {}, J = (n, x = 0, y = 0, z = 0) => { at[n] = [x, y, z]; return kits[n] || (kits[n] = new Kit({ wear: 0.16, seed: key.length * 7 })); }, o = RIG[key](J), parts = {};
  let low = 0; for (const n in kits) { const g = kits[n].build(); if (!g) continue; g.userData.shared = true; parts[n] = g; if (n === 'tail') continue; const a = g.attributes.position; for (let i = 0; i < a.count; i++) low = Math.min(low, a.getY(i) + at[n][1]); }
  e = { key, face: [0, 0, 0], stand: -low, ...o, parts, at }; made.set(key, e); return e;
}

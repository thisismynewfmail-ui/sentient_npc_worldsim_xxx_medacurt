// One part on the bench: its finishes (from its design's palette and its own paint genes), its joints' kits, and the ways a
// shell fails.  parts.js, heads.js and hair.js build with it.
//
// How worn a part is shows in three things at once: the shader's grime, chips, rust and cracks (mat.js, from the wear written
// on every vertex), the shell itself - whole at 5 and 4, a hole or two at 3, half its plates at 2, a few pieces round a bare
// frame at 1 - and what was under it: the bone, pistons and looms of the frame, hanging wires, a joint gone slack.
import { Kit, KIND, PAT, fin, tintHex, shadeHex, mixHex, strSeed, clamp, lerp, TAU } from './kit.js';
import { genes, Q_WEAR } from './designs.js';
import { liveryOf } from './livery.js';

const CLASS_KIND = { basic: KIND.paint, fembot: KIND.poly, nandroid: KIND.porc, labor: KIND.paint, tracked: KIND.paint, errand: KIND.paint };
const CLASS_GLOSS = { basic: 0.3, fembot: 0.6, nandroid: 0.62, labor: 0.34, tracked: 0.28, errand: 0.34 };
const KINDS = { porc: KIND.porc, poly: KIND.poly, paint: KIND.paint, chrome: KIND.chrome };
const JOINTS = { chrome: ['#cfd6e4', 0.95], steel: ['#9aa2ac', 0.6], brass: ['#c39a4c', 0.78], gold: ['#dcb45a', 0.9], pearl: ['#efe9f2', 0.92], wood: ['#8a5a32', 0.3] };
// how much of a shell is gone, by quality
const GONE = [0.66, 0.6, 0.36, 0.085, 0, 0];

export class Shop {
  // part: designs.js parseLook's; o: {side: -1 left, 1 right}
  constructor(part, o = {}) {
    this.p = part; this.d = part.d; this.q = part.q; this.c = part.c;
    this.g = genes(part.g);
    this.wear = Q_WEAR[part.q] ?? 0; if (part.c === 'errand') this.wear = 0.27 + this.wear * 0.7;                 // (a yard machine: nobody ever made one new)
    // (the same pattern of wear on the same part whatever its quality: what is worn at 3 is worse at 2)
    this.seed = strSeed(part.c + part.m + part.s + part.g);
    this.side = o.side || 0;
    this.k = {};
    const t = part.d.pal, r = part.col || {}, P = this.P = { ...t };
    if (r.s) P.s = r.s; if (r.a) { P.a = r.a; P.s2 = r.a; } if (r.h) P.h = r.h; if (r.e) P.e = r.e; if (r.g) P.g = r.g;
    this.lv = liveryOf(part);
    const nan = part.c === 'nandroid', dh = this.g.hue * (nan ? 0.008 : 0.016), dl = this.g.light * (nan ? 0.022 : 0.04);
    const T = (hex, k = 1) => tintHex(hex || '#808080', dh * k, 0, dl * k);
    const kind = part.d.k ? KINDS[part.d.k] : CLASS_KIND[part.c], gloss = part.d.gloss ?? (part.d.matte ? 0.12 : CLASS_GLOSS[part.c]);
    const cloth = part.d.cloth ? [PAT.weave, 0, 0, 0] : part.d.leather ? [PAT.leather, 0, 0, 0] : null;
    this.shellHex = T(P.s);
    const j = JOINTS[part.d.joint] || (part.c === 'fembot' ? ['#a9b0ba', 0.7] : ['#6f757c', 0.42]);
    const jv = this.g.joint[0] % 3;
    this.f = {
      s: fin(this.shellHex, { k: cloth && part.d.cloth ? KIND.cloth : kind, gloss, pat: cloth }),
      s2: fin(T(P.s2 || shadeHex(P.s, 0.82)), { k: kind, gloss }),
      a: fin(T(P.a || '#777777', 1.6), { k: kind === KIND.chrome ? KIND.paint : kind, gloss: Math.max(gloss, 0.4) }),
      d: fin('#2c2e33', { k: KIND.paint, gloss: 0.2 }),
      dk: fin('#17181b', { k: KIND.rubber, gloss: 0.1 }),
      j: fin(jv === 1 ? shadeHex(j[0], 0.72) : jv === 2 ? mixHex(j[0], P.a || '#888888', 0.28) : j[0], { k: KIND.chrome, gloss: j[1] }),
      bare: fin('#8b9097', { k: KIND.chrome, gloss: 0.42 }),
      brass: fin('#b98f45', { k: KIND.chrome, gloss: 0.62 }),
      rub: fin('#26282b', { k: KIND.rubber, gloss: 0.1 }),
      g: fin(P.g || '#ffffff', { k: KIND.glass, gloss: 0.6, glow: 1 }),
      glass: fin('#0d0f13', { k: KIND.glass, gloss: 0.95 }),
      ink: fin(shadeHex(this.shellHex, 0.34), { k: kind, gloss: 0.1 }),
      lite: fin('#f2efe6', { k: KIND.paint, gloss: 0.3 }),
      red: fin('#b3281f', { k: KIND.paint, gloss: 0.4 }),
      wood: fin(T('#8a5c34'), { k: KIND.wood, gloss: 0.35, pat: [PAT.grain, 0, 0, 0] }),
    };
    this.n2 = noise2(this.seed);
  }
  // the kit of one of the part's joints
  J(name) { return this.k[name] || (this.k[name] = new Kit({ wear: this.wear, seed: this.seed, fine: name === 'head' || name.startsWith('hair') })); }
  get open() { return this.q <= 3; }                 // can its insides be seen?

  // what is missing of a shell: for a lathe's o.hole.  fu, fv: how many patches round and along; bias: some places go first
  hole(fu = 4, fv = 3, salt = 0, bias = null) {
    const gone = GONE[this.q]; if (!gone) return null;
    const thr = 1 - gone * 1.12 - 0.02, n = this.n2;
    return (u, v) => n(u * fu, v * fv, salt, fu) + (bias ? bias(u, v) : 0) > thr;
  }
  // is plate i of a part one of those that have gone?
  lost(i) { return this.n2(i * 1.7 + 0.31, i * 0.63 + 3.7, 5) * 1.02 < GONE[this.q] * 1.15; }
  // is it still on, but hanging? -> its turn, or 0
  loose(i) { return this.q <= 2 && this.n2(i * 2.3 + 9.1, 1.1, 8) > 0.62 ? (this.n2(i, 4.4, 2) - 0.5) * 0.7 : 0; }

  // the frame a shell was fitted round: a bone with collars on it, a piston each side, a loom; from y0 down to y1
  bone(K, y0, y1, r, o = {}) {
    if (!this.open && !o.always) return;
    const f = this.f, h = y0 - y1, x = o.x || 0, z = o.z || 0;
    K.push(x, 0, z);
    K.lathe([[y0, r], [y0 - h * 0.12, r * 0.72], [y1 + h * 0.12, r * 0.66], [y1, r * 0.95]], f.bare, { seg: 8 });
    for (const t of [0.24, 0.52, 0.8]) K.ring(0, y0 - h * t, 0, r * 0.98, r * 0.2, f.d, { n: 10, seg: 4 });
    const w = r * 1.35;
    K.rod([w, y0 - h * 0.12, 0], [w * 0.8, y1 + h * 0.16, 0], r * 0.17, f.bare, { seg: 5 }); K.rod([w, y0 - h * 0.12, 0], [w * 0.92, y0 - h * 0.52, 0], r * 0.28, f.d, { seg: 5 });
    K.tube([[-w * 0.7, y0 - 0.1, r * 0.4], [-w * 1.15, y0 - h * 0.3, r * 0.7], [-w * 0.7, y0 - h * 0.62, r * 0.5], [-w * 0.9, y1 + 0.2, 0]], r * 0.15, fin('#a8392c', { k: KIND.rubber, gloss: 0.3 }), { seg: 4 });
    K.tube([[w * 0.2, y0 - 0.1, r], [w * 0.5, y0 - h * 0.4, r * 1.25], [0, y1 + 0.2, r * 0.8]], r * 0.13, fin('#3a5fa0', { k: KIND.rubber, gloss: 0.3 }), { seg: 4 });
    if (this.q <= 2) K.wires(w * 0.6, y0 - h * (0.3 + 0.3 * this.n2(1, 2, 3)), -r * 0.8, this.q <= 1 ? 4 : 2, 1.6 + r);
    K.pop();
  }

  // a shell turned round a bone.  rings as lathe's; f its finish; o: lathe's, bone: how thick a bone (0: none), salt, bias
  shell(K, rings, f, o = {}) {
    const top = rings[0][0], bot = rings[rings.length - 1][0], hi = Math.max(top, bot), lo = Math.min(top, bot);
    let r = 9; for (const g of rings.slice(1, -1)) r = Math.min(r, g[1]);
    const rr = rings.length > 5 || !this.open ? rings : dense(rings, 7);
    K.lathe(rr, f, { seg: o.seg || 14, ...o, hole: this.hole(o.fu || 4, o.fv || 3, o.salt || 0, o.bias) });
    if (o.bone !== 0 && this.open) this.bone(K, hi - 0.1, lo + 0.1, o.bone || r * 0.46, { x: o.bx, z: o.bz });
  }

  // a panel cut into the shell of a limb: a seam round it, one down it (what the panel gene picks)
  seams(across = 0, down = 0, dark = 0.5) {
    const v = this.g.panel[0];
    const a = v === 1 || v === 3 ? across : 0, b = v >= 2 ? down : 0;
    return a || b ? [PAT.seam, a, b, dark] : null;
  }
  // a plate, or the hole where it was: K.box, once this one has not gone; hanging if it hangs
  plate(K, i, x, y, z, w, h, d, f, o = {}) {
    if (this.lost(i)) { if (o.scar !== false) K.box(x, y, z, w * 0.72, h * 0.72, d * 0.45, this.f.d, { ch: 0.05, r: o.r }); return false; }
    const l = this.loose(i), r = o.r || [0, 0, 0];
    K.box(x + l * 0.5, y - Math.abs(l) * 0.6, z, w, h, d, f, { ...o, r: l ? [r[0] + l * 0.4, r[1], r[2] + l] : r });
    return true;
  }
  screw(K, x, y, z, r = 0.16, o = {}) { K.disc(x, y, z, r, this.f.bare, { n: 6, th: 0.1, ...o }); }

  // the maker's mark, a number, a stripe: what the decal gene put where the design left room (facing -z at x, y, z; w wide)
  decal(K, x, y, z, w, o = {}) {
    const [v, sh] = this.g.decal, f = o.f || this.f.ink, a = this.f.a, num = String(100 + (this.seed % 900));
    if (this.q <= 1) return;
    const r = o.r;
    if (v === 0) K.text(num, x, y, z, w / 12, f, { r });
    else if (v === 1) { K.box(x, y, z, w * 0.8, w * 0.13, 0.03, a, { ch: 0, r }); if (sh) K.box(x, y - w * 0.2, z, w * 0.8, w * 0.06, 0.03, a, { ch: 0, r }); }
    else if (v === 2) K.bits(sh ? ['.#.', '###', '.#.'] : ['#.#', '.#.', '#.#'], x, y, z, w / 6, { '#': a }, { r });
    else if (v === 3) K.bits(['#.##.#.#', '#.##.#.#', '#.##.#.#'], x, y, z, w / 11, { '#': f }, { r });
    else if (v === 4) K.bits(['.#.#.', '#o#o#', '.#.#.', '#o#o#', '.#.#.'].slice(0, 3 + (sh ? 2 : 0)), x, y, z, w / 8, { '#': a, o: f }, { r });
  }
  build() { const out = {}; for (const n in this.k) { const g = this.k[n].build(); if (g) out[n] = g; } return out; }
}

// more rings between those given (a broken shell needs a grid to break along)
export function dense(rings, n) {
  const out = [], m = rings.length - 1;
  for (let i = 0; i <= n; i++) {
    const t = (i / n) * m, k = Math.min(m - 1, Math.floor(t)), u = t - k, a = rings[k], b = rings[k + 1], q = [];
    for (let e = 0; e < Math.max(a.length, b.length); e++) q.push(lerp(a[e] ?? (e === 2 ? a[1] : 0), b[e] ?? (e === 2 ? b[1] : 0), u));
    out.push(q);
  }
  return out;
}

// a smooth noise on a sheet, whole round u every `per`: 0..1
function noise2(seed) {
  const H = (x, y, s) => { let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul((seed + s * 7919) | 0, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  return (u, v, s = 0, per = 0) => {
    const x = Math.floor(u), y = Math.floor(v), a = u - x, b = v - y, p = a * a * (3 - 2 * a), q = b * b * (3 - 2 * b), w = (i) => (per ? ((i % per) + per) % per : i);
    return lerp(lerp(H(w(x), y, s), H(w(x + 1), y, s), p), lerp(H(w(x), y + 1, s), H(w(x + 1), y + 1, s), p), q);
  };
}
export { clamp, lerp, TAU, KIND, PAT, fin, tintHex, shadeHex, mixHex };

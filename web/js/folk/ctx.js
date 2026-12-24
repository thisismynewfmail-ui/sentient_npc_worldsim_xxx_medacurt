// What is kept in hand while a person is made: their pixels, their sculptor, the room left on the atlas, their bones - and the
// few words everything on them is said in (hair.js, wear.js, hats.js, adorn.js):
//
//   region(w, h, d), paint(reg, fn)   a box's six faces somewhere on the atlas, painted: fn(face, x, y, fw, fh) -> a colour or null
//   rect(w, h), fill(rect, fn)        a flat piece of it: fn(x, y, w, h)
//   swatch(colour, o)                 the faces of any small hard thing of one colour (shared by all that are alike)
//   piece(joint, centre, size, faces) a box on a joint; bone(...) a joint of its own; chain(...) a row of them that hangs and
//                                     swings (chains.js), each end hung from the one above
import { boxFaces, partLayout, U, AU, AT } from '../skin.js';
import { Pix, solid, hexToRgb } from './paint.js';
import { Sculpt } from './mesh.js';
import { rng } from '../util.js';

class Shelf {
  constructor(areas) { this.a = areas.map(([x, y, w, h]) => ({ x, y, w, h, cx: x, cy: y, rh: 0 })); }
  get(w, h) {
    w = Math.ceil(w * U) / U; h = Math.ceil(h * U) / U;
    for (const a of this.a) {
      let cx = a.cx, cy = a.cy, rh = a.rh;
      if (cx + w > a.x + a.w) { cx = a.x; cy += rh; rh = 0; }
      if (cy + h > a.y + a.h || cx + w > a.x + a.w) continue;
      a.cx = cx + w; a.cy = cy; a.rh = Math.max(rh, h);
      return [cx, cy];
    }
    return null;
  }
}

export class Ctx {
  constructor(app, B, model) {
    this.app = app; this.B = B; this.m = model; this.o = app.outfit || {}; this.seed = Math.abs(app.seed | 0) || 7; this.R = rng(this.seed); this.sk = hexToRgb(app.skin || '#e6c4a0');
    this.P = new Pix(AT, AT); this.L = partLayout(B.slimTex); this.shelf = new Shelf([[64, 0, AU - 64, 64], [0, 64, AU, 64]]);
    this.bones = new Map(); this.list = []; this.S = new Sculpt(this.bones); this.chains = []; this.skirts = []; this.pieces = []; this.info = {}; this.sw = new Map(); this.full = 0;
  }

  // a joint (or a hair's, a sash's): x, y, z in its parent's frame
  bone(name, parent, x = 0, y = 0, z = 0, obj = null) {
    const up = parent ? this.bones.get(parent) : null, o = obj || this.m._joint(name, up ? up.o : this.m.root, x, y, z), at = up ? [up.at[0] + x, up.at[1] + y, up.at[2] + z] : [x, y, z];
    const b = { i: this.list.length, at, o, parent }; this.list.push(o); this.bones.set(name, b); return b;
  }

  // n bones in a row from a place on a joint, each `len` further along dir (its rest direction, in the joint's frame).
  // o: stiff 0..1 (how much it holds its shape), drag, weight, keep: what it may not go through ('back', 'head', ...), sway
  chain(name, parent, at, segs, o = {}) {
    while (this.bones.has(name + 0)) name += '_';                      // (two of a kind on one body: each has bones of its own)
    const b = []; let p = parent, x = at[0], y = at[1], z = at[2], d = o.dir || [0, -1, 0];
    for (let i = 0; i < segs.length; i++) { const nm = name + i; this.bone(nm, p, x, y, z); b.push(nm); p = nm; const dd = o.dirs ? o.dirs[i] : d; x = dd[0] * segs[i]; y = dd[1] * segs[i]; z = dd[2] * segs[i]; }
    const c = { name, parent, at, segs, bones: b.map((n) => this.bones.get(n).o), o: Object.assign({ stiff: 0.2, drag: 0.1, weight: 1 }, o), names: b }; this.chains.push(c); return b;
  }

  region(w, h, d) {
    const q = (v) => Math.max(0.5, Math.round(v * U) / U), tw = q(w), th = q(h), td = q(d), o = this.shelf.get(2 * (tw + td), td + th);
    if (!o) { this.full++; return null; }
    return { o, w: tw, h: th, d: td, faces: boxFaces(o, tw, th, td) };
  }
  paint(reg, fn) {
    if (!reg) return reg;
    for (const [f, r] of Object.entries(reg.faces)) {
      const fw = Math.round(r[2] * U), fh = Math.round(r[3] * U), X = Math.round(r[0] * U), Y = Math.round(r[1] * U);
      for (let y = 0; y < fh; y++) for (let x = 0; x < fw; x++) { const c = fn(f, x, y, fw, fh); if (c) this.P.set(X + x, Y + y, c, c[3] === undefined ? 255 : c[3]); }
    }
    return reg;
  }
  rect(w, h) { const tw = Math.max(0.5, Math.round(w * U) / U), th = Math.max(0.5, Math.round(h * U) / U), o = this.shelf.get(tw, th); if (!o) { this.full++; return null; } return [o[0], o[1], tw, th]; }
  fill(r, fn) {
    if (!r) return r;
    const w = Math.round(r[2] * U), h = Math.round(r[3] * U), X = Math.round(r[0] * U), Y = Math.round(r[1] * U);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = fn(x, y, w, h); if (c) this.P.set(X + x, Y + y, c, c[3] === undefined ? 255 : c[3]); }
    return r;
  }
  // (the last resort when the atlas is full: something of about that colour, so a piece is never drawn with nothing on it)
  swatch(col, o = {}) {
    const c = Array.isArray(col) ? col : hexToRgb(col), key = c.map(Math.round).join() + '|' + (o.gloss ?? 0.25) + '|' + (o.rough || 0);
    let r = this.sw.get(key);
    if (!r) { const g = this.region(1, 1, 1); if (!g) return this.sw.size ? [...this.sw.values()][0] : boxFaces(this.L.body.base, 1, 1, 1); this.paint(g, solid(c, { rough: 0.1, seed: this.seed, ...o })); r = g.faces; this.sw.set(key, r); }
    return r;
  }
  // a box of one colour, or one with a painter of its own (faces: a colour, a region, or faces)
  piece(j, c, s, faces, o = {}) {
    let F = faces;
    if (Array.isArray(faces) && typeof faces[0] === 'number') F = this.swatch(faces, o);
    else if (typeof faces === 'string') F = this.swatch(hexToRgb(faces), o);
    else if (faces && faces.faces) F = faces.faces;
    if (F) this.S.box(j, c, s, F, o);
  }
}

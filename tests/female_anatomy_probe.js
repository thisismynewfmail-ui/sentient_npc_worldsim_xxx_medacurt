// The female anatomy, executed for real (headless-js-project-verification, Tier 1): paintSkin runs in Node (three is
// vendored at web/lib and resolvable via node_modules/three), so this paints a woman and a man with the same seed and
// skin tone and compares the atlas.  The B objects match what person.js _measure() actually hands paintSkin: B.child is
// the GROWTH FRACTION (1 = adult), and a woman's form is 'slim' (slimTex true, armW 3).  The adult woman's chest, belly
// floor and back must differ from the adult man's at the anatomy rows (the breasts, the nipples, the vulva, the anus);
// the man must stay the plain mannequin, and so must a child woman (the pass is adults only).  Prints one JSON line.
//
//    node tests/female_anatomy_probe.js
import { paintSkin } from '../web/js/skin.js';

// the layout, straight from the module (the body's base rect and its face rects, in skin pixels)
import { partLayout, boxFaces, U, AU } from '../web/js/skin.js';
const L = partLayout(false);
const BF = boxFaces(L.body.base, L.body.w, L.body.h, L.body.d);

// the canvas is 256x256 (AU * U); paintSkin returns {canvas, texture}.  Node has no DOM, so paintSkin's
// document.createElement is stubbed, and Node has no ImageData either - the stub keeps the pixel data.
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };

// paintSkin builds the pixels in a Pix and putImageData's them; capture the data through the stub
function paint(app, B) {
  let data = null;
  globalThis.document = { createElement: () => ({ width: 0, height: 0, getContext: () => ({ putImageData: (d) => { data = d; } }) }) };
  paintSkin(app, B);
  return data;
}
const px = (d, x, y) => { const i = (y * AU * U + x) * 4; return [d.data[i], d.data[i + 1], d.data[i + 2]]; };
const dist = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]);

// the B objects as _measure() builds them (the growth fraction is B.child; a woman is slim, a man is classic)
const adultF = { sex: 'f', fem: 1, masc: 0, adultF: 1, child: 1, grow: 1, form: 'slim', slimTex: true,
                 chestW: 4, hipsW: 4, hipsD: 4, armW: 3, total: 32, legLen: 12 };
const adultM = { sex: 'm', fem: 0, masc: 1, adultF: 0, child: 1, grow: 1, form: 'classic', slimTex: false,
                 chestW: 4, hipsW: 4, hipsD: 4, armW: 4, total: 32, legLen: 12 };
const childF = { sex: 'f', fem: 0, masc: 0, adultF: 0, child: 0, grow: 0, form: 'slim', slimTex: true,
                 chestW: 4, hipsW: 4, hipsD: 4, armW: 3, total: 32, legLen: 12 };

const F = paint({ sex: 'f', age: 30, skin: '#e6c4a0', seed: 7, outfit: {} }, adultF);
const M = paint({ sex: 'm', age: 30, skin: '#e6c4a0', seed: 7, outfit: {} }, adultM);
const FC = paint({ sex: 'f', age: 0, skin: '#e6c4a0', seed: 7, outfit: {} }, childF);      // (every age to 18: test_client_state.py)

// the anatomy sites in face-local texel coords (faceIter's fx/fy), mapped to atlas pixels through boxFaces
const site = (face, fx, fy) => { const r = BF[face]; return [(r[0] * U + fx), (r[1] * U + fy)]; };
const sites = {
  nippleL: site('front', 4, 6), nippleR: site('front', 11, 6),
  breastL: site('front', 3, 4), breastR: site('front', 12, 4),   // the mound faces (light, not dark)
  sternum: site('front', 7, 7),                       // between the breasts: plain skin, no dark shading
  vulva: site('front', 7, 21), mons: site('front', 7, 19),
  cheekL: site('back', 4, 17), cheekR: site('back', 11, 17),     // the cheeks: no shading at all, plain like the man
  cleft: site('back', 7, 18), anus: site('back', 7, 22),         // the faint indent, then the anus at the bottom of the butt
  plain: site('front', 1, 1),                        // the shoulder corner, outside every mound: must match the man
};
const rows = {};
for (const [name, [x, y]] of Object.entries(sites)) {
  rows[name] = { f_vs_m: dist(px(F, x, y), px(M, x, y)), child_vs_m: dist(px(FC, x, y), px(M, x, y)) };
}
const changed = (n) => rows[n].f_vs_m > 6;          // a real difference (the grain alone is < 6)
const lum = (d, x, y) => { const p = px(d, x, y); return p[0] + p[1] + p[2]; };
const lumM = lum(M, ...site('front', 3, 4));
console.log(JSON.stringify({
  rows,
  assert: {
    nipples_distinct: rows.nippleL.f_vs_m > 20 && rows.nippleR.f_vs_m > 20,  // the warm tissue: the strongest delta
    nipples_centred: rows.nippleL.f_vs_m > rows.breastL.f_vs_m && rows.nippleR.f_vs_m > rows.breastR.f_vs_m,  // the point sits ON the mound
    breasts_light_not_dark: lum(F, ...site('front', 3, 4)) > lumM && lum(F, ...site('front', 12, 4)) > lumM,  // the mounds read as light
    no_dark_shading: lum(F, ...site('front', 7, 7)) >= lum(M, ...site('front', 7, 7)),   // between the breasts: light highlight, never a dark line
    vulva_shows: changed('vulva') && changed('mons'),
    cheeks_plain: rows.cheekL.f_vs_m < 6 && rows.cheekR.f_vs_m < 6,   // no cheek shading at all: plain like the man
    cleft_faint: rows.cleft.f_vs_m > 0 && rows.cleft.f_vs_m < 20,   // the indent is a whisper now, not a dark line
    anus_darker_than_cleft: lum(F, ...site('back', 7, 22)) < lum(F, ...site('back', 7, 18)),   // the anus point is the darkest thing on the back
    anus_below_cleft: lum(F, ...site('back', 7, 22)) < lum(M, ...site('back', 7, 22)),   // the anus sits at the bottom of the back
    man_plain: rows.plain.f_vs_m < 6,               // (a corner with no anatomy: the same grain, the same tone)
    child_plain: rows.nippleL.child_vs_m < 6 && rows.vulva.child_vs_m < 6 && rows.anus.child_vs_m < 6,   // (a child stays the plain mannequin: like the man)
  } }));

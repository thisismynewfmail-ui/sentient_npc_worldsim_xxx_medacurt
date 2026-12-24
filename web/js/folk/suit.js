// A skin file on a living body: 64 x 64 (or the old 64 x 32, or either drawn at a finer grain), with broad arms or with narrow ones.
//
// Such a file is a figure painted all in one: skin, face, hair and clothes on one sheet, and a second sheet over it. Here it is taken apart
// (takeApart) into what it shows, so that it can be worn, and taken off again:
//
//   the skin's own tone, the eyes, the colour of the hair      what is under it all is a body of ours, in that tone, with that face: it is
//                                                              generated (body.js), looks about and blinks, and stands there in its
//                                                              smallclothes when the outfit is off - whatever the file may have painted
//   the outfit      what on the trunk, the arms and the legs is not skin: cut out along its own edge, a layer over the body
//   the second sheet   a jacket, sleeves, trouser legs, and on the head hair or a hat: it stands off the first
//   the hair        painted on the head; where there is none under the second sheet, one of ours in the same colour is there when that is off
//
// narrow arms make it the thin-skinned form (measure.js thin_skin; the server sets the genes to it: npcs.py set_skin), so it is a body like any
// other - it has children, it grows old. What of it is on goes by what they have on: whoever takes a coat off in the game takes it off here.
//
// layers      which parts are looked at without (the inspector's and the settings' switches): hat, hair, jacket, sleeves, legs, top, bottom, shoes
import { boxFaces, U } from '../skin.js';
import { shell, tile } from './wear.js';
import { footBlocks } from './body.js';
import { band, faceIter, ramp, lum, noise } from './paint.js';

const SD = ['L', 'R'], FILES = new Map(), dist = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]), hex = (c) => '#' + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
// (a place on the atlas with a margin round it: nothing of its neighbours shows at an edge)
const room = (C, w, h, d) => { const o = C.shelf.get(2 * (w + d) + 1, d + h + 1); return o ? { w, h, d, r0: 0, base: [o[0] + 0.5, o[1] + 0.5], over: [o[0] + 0.5, o[1] + 0.5] } : null; };
const O = { body: [[16, 16], [16, 32]], rarm: [[40, 16], [40, 32]], larm: [[32, 48], [48, 48]], rleg: [[0, 16], [0, 32]], lleg: [[16, 48], [0, 48]] };

// the file by its name on the server (/api/skin/<id>.png) or as data; then(): when it has come, if it was not there yet
export function skinFile(id, then) {
  if (!id || typeof document === 'undefined') return null; let f = FILES.get(id); if (f && f.skin) return f.skin; if (f && f.bad) return null;
  if (!f) {
    f = { skin: null, bad: false, wait: [] }; FILES.set(id, f); const im = new Image();
    im.onload = () => { try { const q = read(im); f.skin = takeApart(q); } catch (e) { f.bad = true; } const L = f.wait; f.wait = []; if (f.skin) for (const g of L) g(); };
    im.onerror = () => { f.bad = true; f.wait = []; }; im.src = /^(data|blob):/.test(id) ? id : '/api/skin/' + encodeURIComponent(id) + '.png';
  }
  if (then) f.wait.push(then); return null;
}

function read(im) {
  const w = im.naturalWidth, h = im.naturalHeight; if (w < 64 || w % 64 || (h !== w && h * 2 !== w)) throw new Error('not a skin');
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, w, h).data, k = w / 64, px = new Uint8ClampedArray(64 * 64 * 4);
  for (let v = 0; v < (h === w ? 64 : 32); v++) for (let u = 0; u < 64; u++) { const i = ((v * k + (k >> 1)) * w + u * k + (k >> 1)) * 4, o = (v * 64 + u) * 4; for (let q = 0; q < 4; q++) px[o + q] = d[i + q]; }
  if (h !== w) {
    // (the old sheet has one arm and one leg: the left ones are the right ones in a mirror)
    const flip = (s, t, bw) => { const A = boxFaces(s, bw, 12, 4), B = boxFaces(t, bw, 12, 4); for (const [n, m] of [['front', 'front'], ['back', 'back'], ['top', 'top'], ['bottom', 'bottom'], ['left', 'right'], ['right', 'left']]) { const a = A[m], b = B[n]; for (let y = 0; y < b[3]; y++) for (let q = 0; q < b[2]; q++) { const i = ((a[1] + y) * 64 + a[0] + a[2] - 1 - q) * 4, o = ((b[1] + y) * 64 + b[0] + q) * 4; for (let e = 0; e < 4; e++) px[o + e] = px[i + e]; } } };
    flip([40, 16], [32, 48], 4); flip([0, 16], [16, 48], 4);
  }
  return px;
}

// the commonest of some colours (told apart as roughly as an eye does)
function commonest(L) { const m = new Map(); let best = null; for (const c of L) { const k = (c[0] >> 4) * 256 + (c[1] >> 4) * 16 + (c[2] >> 4), e = m.get(k) || { n: 0, s: [0, 0, 0] }; e.n++; for (let i = 0; i < 3; i++) e.s[i] += c[i]; m.set(k, e); if (!best || e.n > best.n) best = e; } return best && best.s.map((v) => v / best.n); }

export function takeApart(px) {
  const at = (u, v) => { const i = (v * 64 + u) * 4; return px[i + 3] < 40 ? null : [px[i], px[i + 1], px[i + 2]]; }, rect = (r, fn) => { const L = []; for (let y = 0; y < r[3]; y++) for (let x = 0; x < r[2]; x++) { const c = at(r[0] + x, r[1] + y); if (c && (!fn || fn(x, y, c))) L.push(c); } return L; };
  // narrow arms: the fourth column of the arm's back is not there
  let slim = true; for (let y = 20; y < 32 && slim; y++) if (at(54, y) || at(55, y)) slim = false;
  const fleshy = (c) => c[0] > c[2] + 6 && c[0] >= c[1] && c[1] >= c[2] - 14 && lum(c) > 0.16, H = boxFaces([0, 0], 8, 8, 8), low = rect([H.front[0] + 1, H.front[1] + 4, 6, 4]);
  const tone = commonest(low.filter(fleshy)) || commonest(low) || [226, 184, 150], lt = Math.max(0.05, lum(tone)), sat = (c) => (Math.max(...c) - Math.min(...c)) / Math.max(1, Math.max(...c)), ts = sat(tone);
  const isSkin = (c) => { const k = lum(c) / lt; return k > 0.62 && k < 1.32 && sat(c) > ts * 0.55 && sat(c) < ts * 1.7 + 0.06 && Math.abs(c[0] / (k || 1) - tone[0]) + Math.abs(c[1] / (k || 1) - tone[1]) + Math.abs(c[2] / (k || 1) - tone[2]) < 50; };
  // the eyes: in the rows they are painted in, what is neither skin nor white nor as dark as a lash
  const eyes = rect([H.front[0], H.front[1] + 3, 8, 3], (x, y, c) => !isSkin(c) && x > 0 && x < 7), iris = eyes.filter((c) => lum(c) < 0.82 && Math.max(...c) - Math.min(...c) > 26), eye = commonest(iris.length ? iris : eyes.filter((c) => lum(c) < 0.6));
  const crown = rect(H.top).concat(rect([H.back[0], H.back[1], 8, 4])), hairPx = crown.filter((c) => !isSkin(c)), own = hairPx.length > crown.length * 0.55, over = boxFaces([32, 0], 8, 8, 8), hatPx = Object.values(over).reduce((n, r) => n + rect(r).length, 0), hair = commonest(hairPx.length ? hairPx : rect(over.top));
  const aw = slim ? 3 : 4, legs = commonest(rect([4, 20, 4, 5]).concat(rect([20, 52, 4, 5])).filter((c) => !isSkin(c))), trunk = commonest(rect([20, 20, 8, 7]).filter((c) => !isSkin(c)));
  return { at, slim, tone, isSkin, eye, hair, own, hat: hatPx > 14, aw, legs, trunk, shoe: commonest(rect([4, 30, 4, 2]).concat(rect([20, 62, 4, 2])).filter((c) => !isSkin(c))), form: slim ? 'thin_skin' : 'classic' };
}

// the person the file shows, for everything that is ours: their skin's tone, their eyes, their hair's colour
export const asShown = (f, app) => ({ ...app, skin: hex(f.tone), ...(f.eye ? { eye: hex(f.eye) } : {}), ...(f.hair ? { hair: hex(f.hair) } : {}), form: f.slim ? (['skinny', 'slim', 'thin_skin'].includes(app.form) ? app.form : 'thin_skin') : app.form === 'sturdy' ? 'sturdy' : 'classic' });

// what of it is on: what they really have on, less what it is looked at without. (Nobody under 18 is looked at without their clothes.)
export function worn(app) {
  const o = app.outfit || {}, L = app.layers || {}, kid = !(app.age >= 18), dressed = !!(o.outer_top || o.dress), off = (k) => L[k] === false && !(kid && k !== 'hat' && k !== 'hair' && k !== 'jacket');
  const one = !!o.outer_top && !o.outer_bottom;
  return { top: dressed && !off('top'), bottom: (!!o.outer_bottom || one) && !off('bottom'), shoes: !!o.feet_outer && !off('shoes'), jacket: dressed && !off('jacket') && !off('top'), sleeves: dressed && !off('sleeves') && !off('top'), legs: (!!o.outer_bottom || one) && !off('legs') && !off('bottom'), hat: !off('hat'), hair: !off('hair') };
}

export function suit(C, f, on) {
  const { B } = C, lay = (pt, layer, key, sheet, rows, keep) => {
    const w = key === 'body' ? 8 : key[1] === 'a' ? f.aw : 4, F = boxFaces(O[key][sheet], w, 12, 4), px = (c, y) => { const r = F[c.face], x = Math.min(r[2] - 1, Math.floor((c.fx / c.fw) * r[2])); return f.at(r[0] + x, r[1] + Math.min(r[3] - 1, y)); };
    band(pt, layer, rows[0], rows[1], (c) => { const k = px(c, c.sy >> 1); if (k && keep(k, c.sy >> 1, c)) C.P.set(c.x, c.y, sheet ? ramp(k, 0.04) : k); });
    for (const n of ['top', 'bottom']) if (n === 'top' ? rows[0] === 0 : rows[1] === 12) faceIter(pt, layer, n, (c) => { const r = F[n], k = f.at(r[0] + Math.min(r[2] - 1, Math.floor((c.fx / c.fw) * r[2])), r[1] + Math.min(r[3] - 1, Math.floor((c.fy / c.fh) * r[3]))); if (k && keep(k, n === 'top' ? 0 : 11, c)) C.P.set(c.x, c.y, k); });
  };
  // the trunk: the top, and the waist of what they have on below it, which belongs to that
  const lower = (k, y) => y >= 9 && f.legs && dist(k, f.legs) < (f.trunk ? dist(k, f.trunk) : 90), L = C.L, G = 0.15;
  if (on.top || on.bottom) { lay(L.body, 'over', 'body', 0, [0, 12], (k, y) => !f.isSkin(k) && (lower(k, y) ? on.bottom : on.top)); shell(C, 'trunk', 'hips', L.body, 'over', 0, 12, () => G, { top: true, bottom: true, two: true }); }
  for (const s of SD) {
    const a = s === 'L' ? 'larm' : 'rarm', l = s === 'L' ? 'lleg' : 'rleg';
    if (on.top) { lay(L[a], 'over', a, 0, [0, 12], (k) => !f.isSkin(k)); shell(C, 'arm' + s, 'shoulder' + s, L[a], 'over', 0, 11.6, () => 0.13, { top: true, two: true }); }
    if (on.bottom || on.shoes) { lay(L[l], 'over', l, 0, [0, 12], (k, y) => !f.isSkin(k) && (y >= 10 ? on.shoes : on.bottom)); shell(C, 'leg' + s, 'hip' + s, L[l], 'over', 0, 11.3, () => 0.13, { two: true }); }
  }
  if (on.shoes && f.shoe) { const g = 0.2, k = footBlocks(B, g, 0.1), F = tile(C, 4, 2, 4, f.shoe, { lively: 0.05 }), S = tile(C, 4, 0.5, 4, ramp(f.shoe, -0.4)); for (const s of SD) { C.S.box('ankle' + s, k.heel[0], k.heel[1], F, { skip: ['bottom'] }); C.S.box('toe' + s, k.toe[0], k.toe[1], F, { skip: ['bottom'] }); C.S.box('ankle' + s, [0, -0.1, (k.q.ball + k.q.heel) / 2], [k.q.w + g * 2 + 0.1, 0.4, k.q.heel - k.q.ball + g], S); C.S.box('toe' + s, [0, -0.1, (k.q.toe - k.q.ball) / 2], [k.q.w + g * 2 + 0.1, 0.4, k.q.ball - k.q.toe + g], S); } }
  // the second sheet, twice over, so that its edge has a thickness
  const over = (key, nm, j, w, rows, g) => { const p = room(C, w, 12, 4); if (!p) return; let any = false; lay(p, 'base', key, 1, rows, () => (any = true)); if (any) for (const e of [g * 0.62, g]) shell(C, nm, j, p, 'base', rows[0], rows[1], () => e, { top: true, bottom: true, two: true, sh: e < g ? 0.8 : 1 }); };
  if (on.jacket) over('body', 'trunk', 'hips', 8, [0, 12], 0.46);
  for (const s of SD) { if (on.sleeves) over(s === 'L' ? 'larm' : 'rarm', 'arm' + s, 'shoulder' + s, C.L.larm.w, [0, 12], 0.42); if (on.legs) over(s === 'L' ? 'lleg' : 'rleg', 'leg' + s, 'hip' + s, 4, [0, 11.3], 0.4); }
}

// the head: what is painted on it and is not the face (that is ours, and alive), and the second sheet over it. -> whether it has hair of its own on
export function headdress(C, f, on) {
  const { B } = C, W = B.headW, box = (p, g, sh) => C.S.box('head', [0, 4 + g * 0.2, 0], [W + g * 2, 8 + g * 1.7, 8 + g * 2], boxFaces(p.base, 8, 8, 8), { sh, skip: g < 0.3 ? ['bottom'] : [] }), put = (p, src, keep) => { const F = boxFaces(src, 8, 8, 8); for (const n of Object.keys(F)) faceIter(p, 'base', n, (c) => { const x = c.fx >> 1, y = c.fy >> 1, k = f.at(F[n][0] + x, F[n][1] + y); if (k && keep(n, x, y, k)) C.P.set(c.x, c.y, ramp(k, (noise(c.fx, c.fy, 7) - 0.5) * 0.04)); }); };
  const near = (k) => f.hair && dist(k, f.hair) < 110, hair = f.own && on.hair;
  if (hair) { const p = room(C, 8, 8, 8); if (p) { put(p, [0, 0], (n, x, y, k) => n !== 'bottom' && !f.isSkin(k) && (n !== 'front' || y < 2 || (near(k) && (y < 4 || x < 1 || x > 6)))); for (const g of [0.14, 0.26]) box(p, g, g < 0.2 ? 0.86 : 1); } }
  if (f.hat && on.hat) { const p = room(C, 8, 8, 8); if (p) { put(p, [32, 0], () => true); for (const g of [0.34, 0.5, 0.66]) box(p, g, g < 0.6 ? 0.86 : 1); } }
  return hair;
}

// the same for clothes that are made of garments: an appearance without what is switched off (for a look at what is under it)
export function layered(app) {
  const L = app.layers; if (!L || app.skinfile) return app; const o = { ...(app.outfit || {}) }, kid = !(app.age >= 18), one = o.outer_top && !o.outer_bottom;
  if (L.hat === false) delete o.hat; if (L.face === false) delete o.face; if (L.jacket === false) delete o.jacket;
  if (!kid) { if (L.top === false || (one && L.bottom === false)) delete o.outer_top; if (L.bottom === false) delete o.outer_bottom; if (L.shoes === false) delete o.feet_outer; if (L.socks === false) delete o.feet_inner; }
  return { ...app, outfit: o, ...(L.hair === false ? { hairstyle: { style: 'bald' } } : {}) };
}

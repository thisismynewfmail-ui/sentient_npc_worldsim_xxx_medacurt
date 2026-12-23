// Weapon icons: the weapon's own boxes, faces and atlas texels (wmodel.js) projected into a 2D canvas - a three-quarter
// view from the side the concept art shows, a little from above, long guns laid on the diagonal - painted back to front
// with the face's own light (tops brighter, ends darker) and a dark pixel outline like every other item icon.  So the icon
// in the pack is exactly the model in the hand.  Cached by the weapon's id.
import { weaponFaces } from './wmodel.js';

const cache = new Map();
const SIZE = 64;
// is a face's fourth corner where a parallelogram's would be (the side of a block that tapers isn't one: it is drawn on the
// one its first three corners make, and cut to its own)
const flatQuad = (S) => S.length === 4 && Math.hypot(S[0][0] + S[2][0] - S[1][0] - S[3][0], S[0][1] + S[2][1] - S[1][1] - S[3][1]) < 0.05;

export function weaponIconCanvas(spec, size = SIZE) {
  const A = weaponFaces(spec);
  const c = document.createElement('canvas');
  c.width = c.height = size;
  const g = c.getContext('2d');
  g.imageSmoothingEnabled = false;
  // the view: turned a little toward us at the muzzle end, tilted to show the top
  const yaw = -0.42, tilt = 0.38;
  const cy = Math.cos(yaw), sy = Math.sin(yaw), ct = Math.cos(tilt), st = Math.sin(tilt);
  const view = (p) => {
    // rotate about Y (yaw), then about X (tilt); screen x right, screen y down; depth toward the viewer
    const x1 = p[0] * cy + p[2] * sy, z1 = -p[0] * sy + p[2] * cy;
    const y2 = p[1] * ct - z1 * st, z2 = p[1] * st + z1 * ct;
    return [x1, -y2, z2];
  };
  const faces = A.faces.filter((f) => f.P);
  // which faces face us: the normal through the same rotation
  const vis = [];
  let minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9;
  for (const f of faces) {
    const n = view(f.N);
    if (n[2] <= 0.02) continue;
    const S = f.P.map(view);
    const depth = S.reduce((a, s) => a + s[2], 0) / S.length;
    vis.push({ f, S, depth, light: n });
    for (const s of S) { minX = Math.min(minX, s[0]); maxX = Math.max(maxX, s[0]); minY = Math.min(minY, s[1]); maxY = Math.max(maxY, s[1]); }
  }
  if (!vis.length) return c;
  // the long guns on the diagonal (muzzle to the top right), the short ones level
  const w = maxX - minX, h = maxY - minY;
  const ang = spec.lvl ? 0 : w > h * 2.2 ? -0.62 : w > h * 1.4 ? -0.32 : 0;         // (lvl: always level - ammo.js)
  const ca = Math.cos(ang), sa = Math.sin(ang);
  const rot = (s) => [s[0] * ca - s[1] * sa, s[0] * sa + s[1] * ca];
  let a0 = 1e9, b0 = 1e9, a1 = -1e9, b1 = -1e9;
  for (const v of vis) for (const s of v.S) { const r = rot(s); a0 = Math.min(a0, r[0]); a1 = Math.max(a1, r[0]); b0 = Math.min(b0, r[1]); b1 = Math.max(b1, r[1]); }
  const margin = size * 0.06;
  const k = Math.min((size - margin * 2) / (a1 - a0), (size - margin * 2) / (b1 - b0));
  const ox = (size - (a1 - a0) * k) / 2 - a0 * k, oy = (size - (b1 - b0) * k) / 2 - b0 * k;
  const scr = (s) => { const r = rot(s); return [r[0] * k + ox, r[1] * k + oy]; };
  vis.sort((p, q) => p.depth - q.depth);
  // (faces that look the same way are told apart by how far out they lie, not by where their middles are: a band or a
  // plate a hair proud of the side it sits on is painted over that side, wherever on it it sits)
  for (const v of vis) {
    v.out = v.f.P[0][0] * v.f.N[0] + v.f.P[0][1] * v.f.N[1] + v.f.P[0][2] * v.f.N[2];
    v.x0 = Math.min(...v.S.map((s) => s[0])); v.x1 = Math.max(...v.S.map((s) => s[0]));
    v.y0 = Math.min(...v.S.map((s) => s[1])); v.y1 = Math.max(...v.S.map((s) => s[1]));
  }
  const under = (a, b) => a.out < b.out - 1e-3 && a.f.N[0] * b.f.N[0] + a.f.N[1] * b.f.N[1] + a.f.N[2] * b.f.N[2] > 0.999
    && a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;
  for (let i = vis.length - 1; i >= 0; i--) {
    let to = -1;
    for (let j = vis.length - 1; j > i; j--) if (under(vis[j], vis[i])) { to = j; break; }
    if (to > i) { const [v] = vis.splice(i, 1); vis.splice(to, 0, v); }
  }
  for (const v of vis) {
    const f = v.f;
    // (the rectangle its texels lie on: itself, or for an eight-sided end the square round it, cut to its corners)
    const Q = f.rect ? f.rect.map(view) : v.S;
    const P0 = scr(Q[0]), P1 = scr(Q[1]), P3 = scr(Q[3]);
    g.save();
    if (f.rect || !flatQuad(v.S)) {
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.beginPath();
      v.S.forEach((s, i) => { const p = scr(s); if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); });
      g.closePath(); g.clip();
    }
    const a = (P1[0] - P0[0]) / f.w, b = (P1[1] - P0[1]) / f.w, cc = (P3[0] - P0[0]) / f.h, d = (P3[1] - P0[1]) / f.h;
    g.setTransform(a, b, cc, d, P0[0] - a * f.ox - cc * f.oy, P0[1] - b * f.ox - d * f.oy);
    // (a hair of overlap closes the seams between faces)
    g.drawImage(A.canvas, f.ox, f.oy, f.w, f.h, f.ox - 0.02, f.oy - 0.02, f.w + 0.04, f.h + 0.04);
    // the face's light: the top bright, the side as painted, the ends darker
    const n = v.light;
    const dark = n[1] < -0.5 ? 0.0 : Math.abs(n[0]) > 0.6 ? 0.28 : n[2] > 0.7 ? 0.0 : 0.12;
    if (dark > 0) { g.fillStyle = 'rgba(0,0,0,' + dark + ')'; g.fillRect(f.ox, f.oy, f.w, f.h); }
    g.restore();
  }
  g.setTransform(1, 0, 0, 1, 0, 0);
  // a dark outline round the silhouette (the icons' house style)
  const img = g.getImageData(0, 0, size, size);
  const D = img.data, src = new Uint8ClampedArray(D);
  const op = (x, y) => x >= 0 && y >= 0 && x < size && y < size && src[(y * size + x) * 4 + 3] > 40;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const i = (y * size + x) * 4;
    if (src[i + 3] > 40) { D[i + 3] = 255; continue; }
    if (op(x + 1, y) || op(x - 1, y) || op(x, y + 1) || op(x, y - 1)) { D[i] = 18; D[i + 1] = 14; D[i + 2] = 12; D[i + 3] = 200; }
    else D[i + 3] = 0;
  }
  g.putImageData(img, 0, 0);
  return c;
}

export function weaponIcon(spec) {
  const key = spec.id + ':' + (spec.s || 0);
  let url = cache.get(key);
  if (!url) {
    try { url = weaponIconCanvas(spec).toDataURL(); } catch (e) { console.warn('weapon icon', e); url = ''; }
    cache.set(key, url);
    if (cache.size > 600) for (const k of cache.keys()) { cache.delete(k); if (cache.size < 450) break; }
  }
  return url;
}

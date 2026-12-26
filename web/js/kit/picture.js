// A piece of the kit by itself: its picture for the pack, and its model for the hand and the ground.  Both are the very model that
// stands in the world (model.js), so an armchair in the pack is the armchair one sat in.  And an ordinary block the same way
// (../blockmodel.js): its own faces on its own boxes.
import * as THREE from 'three';
import { T } from '../shapes.js';
import { modelOf, modelled } from './index.js';
import { blockModel, hasBlockModel } from '../blockmodel.js';

let TEX = null;
export function setPictureTextures(tex) { TEX = tex; PICS.clear(); }
const isKit = (id) => T.shape[id] === 'kit' || modelled(id);
export function hasModel(id) { return !!TEX && !!T.shape && (isKit(id) || hasBlockModel(id)); }
// (a whole cube's picture is the cube drawn by sprites.js; what is less than one is photographed as it is)
export function hasPicture(id) { return !!TEX && !!T.shape && (isKit(id) || (T.shape[id] !== 'cube' && T.shape[id] !== 'station' && hasBlockModel(id))); }

const layer = (name) => (TEX.index.has(name) ? TEX.index.get(name) : -1);
// the model as it is set down by hand, front to the viewer; the other half of what comes in two cells is left out
const model = (id, v) => (isKit(id) ? modelOf(id, (v & 63) << 2, 0, 0) : blockModel(id));

// ---- the picture: the model seen from its front, a little from the left and from above, drawn face by face into a small buffer
const PICS = new Map();
export function kitPicture(id, v = 0, size = 64) {
  const key = id + ':' + v + ':' + size; let c = PICS.get(key); if (c) return c;
  c = document.createElement('canvas'); c.width = c.height = size;
  const px = kitPixels(id, v, size); if (px) c.getContext('2d').putImageData(new ImageData(px, size, size), 0, 0);
  PICS.set(key, c); return c;
}
// (no canvas here, so the tests can look at it: tests/kit_check.mjs)
export function kitPixels(id, v, size, tex = TEX) {
  const m = model(id, v); if (!m || !m.n || !tex) return null;
  const SS = 2, W = size * SS, ca = Math.cos(0.56), sa = Math.sin(0.56), ce = Math.cos(0.46), se = Math.sin(0.46);
  // x right, y up, d toward the eye; the front of a piece is its north side
  const P = (x, y, z) => { const a = -(x * ca) - z * sa, b = x * sa - z * ca; return [a, y * ce - b * se * 1, b * ce + y * se]; };
  const n = m.n, q = new Float32Array(n * 12); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (let i = 0; i < n * 4; i++) { const p = P(m.pos[i * 3] - 8, m.pos[i * 3 + 1], m.pos[i * 3 + 2] - 8); q[i * 3] = p[0]; q[i * 3 + 1] = p[1]; q[i * 3 + 2] = p[2]; if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1]; }
  const s = Math.min((W - SS * 4) / Math.max(1, x1 - x0, y1 - y0), 6.2 * SS * size / 64), ox = W / 2 - (x0 + x1) / 2 * s, oy = W / 2 + (y0 + y1) / 2 * s;
  const z = new Float32Array(W * W).fill(-1e9), rgb = new Float32Array(W * W * 4), S = tex.size, L = [0.42, 0.78, 0.46];
  const face = (i, clear) => {
    const name = m.tex[i], l = tex.index.has(name) ? tex.index.get(name) : -1, off = l * S * S * 4;
    const nr = P(m.nor[i * 3], m.nor[i * 3 + 1], m.nor[i * 3 + 2]); let k = nr[0] * L[0] + nr[1] * L[1] + nr[2] * L[2]; if (nr[2] <= 0) { if (!m.two[i]) return; k = Math.abs(k); }
    const light = 0.6 + 0.46 * Math.max(0, k), e = m.e[i] / 255, col = [m.col[i * 3] / 255 * 1.275, m.col[i * 3 + 1] / 255 * 1.275, m.col[i * 3 + 2] / 255 * 1.275];
    for (const [a, b, c] of [[0, 1, 2], [0, 2, 3]]) {
      const A = (i * 4 + a) * 3, B = (i * 4 + b) * 3, C = (i * 4 + c) * 3, ax = q[A] * s + ox, ay = oy - q[A + 1] * s, bx = q[B] * s + ox, by = oy - q[B + 1] * s, cx = q[C] * s + ox, cy = oy - q[C + 1] * s, D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (Math.abs(D) < 1e-6) continue;
      const ua = m.uv[(i * 4 + a) * 2], va = m.uv[(i * 4 + a) * 2 + 1], ub = m.uv[(i * 4 + b) * 2], vb = m.uv[(i * 4 + b) * 2 + 1], uc = m.uv[(i * 4 + c) * 2], vc = m.uv[(i * 4 + c) * 2 + 1], oa = m.ao[i * 4 + a], ob = m.ao[i * 4 + b], oc = m.ao[i * 4 + c];
      for (let y = Math.max(0, Math.floor(Math.min(ay, by, cy))); y <= Math.min(W - 1, Math.ceil(Math.max(ay, by, cy))); y++) for (let x = Math.max(0, Math.floor(Math.min(ax, bx, cx))); x <= Math.min(W - 1, Math.ceil(Math.max(ax, bx, cx))); x++) {
        const w1 = ((x + 0.5 - ax) * (cy - ay) - (cx - ax) * (y + 0.5 - ay)) / D, w2 = ((bx - ax) * (y + 0.5 - ay) - (x + 0.5 - ax) * (by - ay)) / D, w0 = 1 - w1 - w2; if (w0 < -0.001 || w1 < -0.001 || w2 < -0.001) continue;
        const d = q[A + 2] * w0 + q[B + 2] * w1 + q[C + 2] * w2, o = y * W + x; if (d <= z[o] + 1e-4) continue;
        const tu = ((Math.floor((ua * w0 + ub * w1 + uc * w2) / 16 * S) % S) + S) % S, tv = ((Math.floor((va * w0 + vb * w1 + vc * w2) / 16 * S) % S) + S) % S, t = off + (tv * S + tu) * 4;
        const r = l < 0 ? 200 : tex.data[t], g = l < 0 ? 200 : tex.data[t + 1], bl = l < 0 ? 200 : tex.data[t + 2], al = l < 0 || m.full ? 1 : tex.data[t + 3] / 255; if (al < (clear ? 0.05 : 0.5)) continue;
        const takes = clear || al < 0.5 ? 1 : Math.max(0, Math.min(1, (al - 0.53) * 2.2)), sh = light * (0.55 + 0.45 * (oa * w0 + ob * w1 + oc * w2) / 255), f = (v0, c0) => { const u = v0 * (1 + (c0 - 1) * takes); return u * sh + (Math.min(255, u * 1.12) - u * sh) * e; };
        const R = f(r, col[0]), G = f(g, col[1]), BB = f(bl, col[2]), k4 = o * 4;
        if (clear) { const p = Math.max(0.18, al * 0.8), was = rgb[k4 + 3]; rgb[k4] = rgb[k4] * (1 - p) + R * p; rgb[k4 + 1] = rgb[k4 + 1] * (1 - p) + G * p; rgb[k4 + 2] = rgb[k4 + 2] * (1 - p) + BB * p; if (!was) { rgb[k4] = R; rgb[k4 + 1] = G; rgb[k4 + 2] = BB; } rgb[k4 + 3] = Math.max(was, was + (1 - was) * p); continue; }
        z[o] = d; rgb[k4] = R; rgb[k4 + 1] = G; rgb[k4 + 2] = BB; rgb[k4 + 3] = 1;
      }
    }
  };
  for (let i = 0; i < n; i++) if (!m.blend[i] && !(m.far && m.far[i])) face(i, false);
  for (let i = 0; i < n; i++) if (m.blend[i] && !(m.far && m.far[i])) face(i, true);
  const out = new Uint8ClampedArray(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    let r = 0, g = 0, b = 0, a = 0; for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) { const o = ((y * SS + j) * W + x * SS + i) * 4, w = rgb[o + 3]; r += rgb[o] * w; g += rgb[o + 1] * w; b += rgb[o + 2] * w; a += w; }
    const o = (y * size + x) * 4; if (a > 0) { out[o] = r / a; out[o + 1] = g / a; out[o + 2] = b / a; out[o + 3] = a / (SS * SS) * 255; }
  }
  return out;
}

// ---- the model for the hand and the ground: its faces on one small sheet of the textures it uses, each in the piece's colour
const SHEETS = new Map();
export function kitMesh(id, v = 0, size = 0.4) {
  const key = id + ':' + v; let q = SHEETS.get(key);
  if (!q) {
    const m = model(id, v); if (!m || !m.n || !TEX) return null;
    const S = TEX.size, at = new Map(), list = [];
    const cell = (i) => { const k = m.tex[i] + '|' + m.col[i * 3] + ',' + m.col[i * 3 + 1] + ',' + m.col[i * 3 + 2] + '|' + (m.blend[i] ? 1 : 0); let c = at.get(k); if (c === undefined) { c = list.length; at.set(k, c); list.push(i); } return c; };
    for (let i = 0; i < m.n; i++) if (!(m.far && m.far[i])) cell(i);
    const cols = Math.min(16, Math.ceil(Math.sqrt(list.length))), rows = Math.ceil(list.length / cols), d = new Uint8Array(cols * rows * S * S * 4);
    list.forEach((i, c) => {
      const l = layer(m.tex[i]), off = l * S * S * 4, X = (c % cols) * S, Y = Math.floor(c / cols) * S, tint = [0, 1, 2].map((k) => m.col[i * 3 + k] / 255 * 1.275);
      for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
        const o = ((Y + y) * cols * S + X + x) * 4, t = off + (y * S + x) * 4, al = l < 0 || m.full ? 1 : TEX.data[t + 3] / 255, takes = m.blend[i] || al < 0.5 ? 1 : Math.max(0, Math.min(1, (al - 0.53) * 2.2));
        for (let k = 0; k < 3; k++) d[o + k] = Math.min(255, (l < 0 ? 200 : TEX.data[t + k]) * (1 + (tint[k] - 1) * takes));
        d[o + 3] = m.blend[i] ? Math.max(70, al * 220) : al < 0.5 ? 0 : 255;
      }
    });
    const tex = new THREE.DataTexture(d, cols * S, rows * S, THREE.RGBAFormat); tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.colorSpace = THREE.SRGBColorSpace; tex.needsUpdate = true; tex.isShared = true;
    const b = m.box, big = Math.max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 0.5), mid = [(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2], parts = { solid: [], clear: [], glow: [] };
    for (let i = 0; i < m.n; i++) if (!(m.far && m.far[i])) parts[m.blend[i] ? 'clear' : m.e[i] > 120 ? 'glow' : 'solid'].push(i);
    const geo = (l) => {
      const pos = [], nor = [], uv = [], idx = []; let k = 0;
      for (const i of l) {
        const c = cell(i), X = c % cols, Y = Math.floor(c / cols);
        for (let j = 0; j < 4; j++) { for (let a = 0; a < 3; a++) { pos.push((m.pos[i * 12 + j * 3 + a] / 16 - mid[a]) / big); nor.push(m.nor[i * 3 + a]); } const u = Math.max(0.02, Math.min(15.98, m.uv[i * 8 + j * 2])) / 16, w = Math.max(0.02, Math.min(15.98, m.uv[i * 8 + j * 2 + 1])) / 16; uv.push((X + u) / cols, (Y + w) / rows); }
        idx.push(k, k + 1, k + 2, k, k + 2, k + 3); if (m.two[i]) idx.push(k, k + 2, k + 1, k, k + 3, k + 2); k += 4;
      }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.isShared = true; return g;
    };
    q = { tex, big, block: !!m.block, solid: parts.solid.length ? geo(parts.solid) : null, clear: parts.clear.length ? geo(parts.clear) : null, glow: parts.glow.length ? geo(parts.glow) : null }; SHEETS.set(key, q);
    if (SHEETS.size > 200) SHEETS.delete(SHEETS.keys().next().value);
  }
  const grp = new THREE.Group(), s = size * (q.block ? Math.min(0.9, Math.max(0.5, 0.6 * q.big)) : Math.min(1.25, 0.62 + 0.3 * q.big));     // (a block: all to one measure, so a slab is half a cube)
  if (q.solid) grp.add(new THREE.Mesh(q.solid, new THREE.MeshLambertMaterial({ map: q.tex, alphaTest: 0.5 })));
  if (q.glow) grp.add(new THREE.Mesh(q.glow, new THREE.MeshBasicMaterial({ map: q.tex, alphaTest: 0.5 })));
  if (q.clear) grp.add(new THREE.Mesh(q.clear, new THREE.MeshLambertMaterial({ map: q.tex, transparent: true, depthWrite: false })));
  grp.scale.setScalar(s); const out = new THREE.Group(); out.add(grp); if (q.block) out.userData.block = true;
  out.userData.free = () => out.traverse((o) => { if (o.material) o.material.dispose(); });      // (its geometry and its sheet are kept for the next)
  return out;
}

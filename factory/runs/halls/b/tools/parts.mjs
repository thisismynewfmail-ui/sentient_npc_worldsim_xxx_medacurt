// the relics on one sheet: node parts.mjs --out <png> [--only a,b] [--low]   (WEB = web folder)
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import * as THREE from 'three';
import { writePng } from './gl/png.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, r) => { if (v.startsWith('--')) a.push([v.slice(2), r[i + 1] && !r[i + 1].startsWith('--') ? r[i + 1] : true]); return a; }, []));
const mod = (p) => import(pathToFileURL(path.join(process.env.WEB, 'js/hollow', p)).href), K = await mod('halls_core.js'), R = await mod('halls_relics.js'), low = !!A.low;
const S = {
  skull: [(b) => R.skull(b, 'bone', { jaw: 0.1 }), 0.32], skull_side: [(b) => R.skull(b, 'bone', { jaw: 0.35, glow: [0.3, 1, 0.5] }), 0.32, 0.9], jaw: [(b) => R.jaw(b, 'bone'), 0.2, 0.4, [0, -0.05, 0]], face: [(b) => R.face(b, 'cart', {}), 0.3], face_side: [(b) => R.face(b, 'cart', { age: 0.9 }), 0.3, 0.8], face_veil: [(b) => R.face(b, 'chitin', { veil: 0.3, age: 0.7 }), 0.34, 0.35],
  open: [(b) => R.hand(b, 'bone', { pose: 'open' }), 0.24, 0.3, [0, 0.09, 0]], reach: [(b) => R.hand(b, 'bone', { pose: 'reach' }), 0.24, 0.9, [0, 0.09, 0]], grip: [(b) => R.hand(b, 'bone', { pose: 'grip' }), 0.24, 1.2, [0, 0.09, 0]], fist: [(b) => R.hand(b, 'bone', { pose: 'fist' }), 0.24, 0.6, [0, 0.07, 0]], palm: [(b) => R.hand(b, 'bone', { pose: 'cup' }), 0.24, 2.6, [0, 0.09, 0]], point: [(b) => R.hand(b, 'bone', { pose: 'point', left: true }), 0.24, 0.5, [0, 0.09, 0]],
  arm: [(b) => R.arm(b, 'bone', { pose: 'reach' }), 0.5, 0.5, [0, 0.22, 0]], cage: [(b) => R.cage(b, 'bone'), 0.5, 0.45], cage_front: [(b) => R.cage(b, 'bone'), 0.5, 0], spine: [(b) => R.spine(b, 'bone', [[0, 0.3, 0], [0.03, 0.1, 0.05], [0, -0.1, 0], [0, -0.3, 0.04]], 0.024, { n: 14 }), 0.66, 1.1], figure: [(b) => R.figure(b, {}), 1.95, 0.35, [0, 0.9, 0]], figure_skull: [(b) => R.figure(b, { head: 'skull', bow: 0.02 }), 0.8, 0.2, [0, 1.45, 0]],
};
const want = A.only ? String(A.only).split(',') : Object.keys(S), cw = 300, ch = 300, nx = Math.min(6, want.length), ny = Math.ceil(want.length / nx), W = cw * nx, H = ch * ny, px = new Uint8Array(W * H * 4).fill(255);
const COL = { bone: [0.7, 0.6, 0.45], cart: [0.62, 0.62, 0.6], chitin: [0.12, 0.13, 0.13], sinew: [0.35, 0.33, 0.26], metal: [0.2, 0.2, 0.21], flesh: [0.4, 0.12, 0.15], resin: [0.6, 0.35, 0.1] };
want.forEach((n, c) => {
  const [fn, size, yaw = 0, mid = [0, 0, 0]] = S[n], b = new K.Builder(null, null, null, { q: low ? 0.45 : 1 }); fn(b); let v = 0, t = 0; const Z = new Float32Array(cw * ch).fill(-1e9), ox = c % nx * cw, oy = Math.floor(c / nx) * ch, cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(0.14), sp = Math.sin(0.14), k = ch / size;
  for (const [m, p] of b.piles) { v += p.nv; t += p.ni / 3; const Q = [], C = COL[m] || [1, 1, 1], gl = /glow/.test(m);
    for (let i = 0; i < p.nv; i++) { const r = (x, y, z) => { const a = cy * x + sy * z, d = -sy * x + cy * z; return [a, cp * y - sp * d, sp * y + cp * d]; }, q = r(p.P[i * 3] - mid[0], p.P[i * 3 + 1] - mid[1], p.P[i * 3 + 2] - mid[2]), nn = r(p.N[i * 4] / 127, p.N[i * 4 + 1] / 127, p.N[i * 4 + 2] / 127); Q.push([q[0] * k + cw / 2, ch / 2 - q[1] * k, q[2], ...nn, p.O[i] / 255]); }
    for (let i = 0; i < p.ni; i += 3) { const [a, d, e] = [Q[p.I[i]], Q[p.I[i + 1]], Q[p.I[i + 2]]], ar = (d[0] - a[0]) * (e[1] - a[1]) - (d[1] - a[1]) * (e[0] - a[0]); if (Math.abs(ar) < 1e-9) continue; const back = ar > 0;
      for (let y = Math.max(0, Math.floor(Math.min(a[1], d[1], e[1]))); y <= Math.min(ch - 1, Math.ceil(Math.max(a[1], d[1], e[1]))); y++) for (let x = Math.max(0, Math.floor(Math.min(a[0], d[0], e[0]))); x <= Math.min(cw - 1, Math.ceil(Math.max(a[0], d[0], e[0]))); x++) {
        const u = ((d[0] - x) * (e[1] - y) - (d[1] - y) * (e[0] - x)) / ar, w = ((e[0] - x) * (a[1] - y) - (e[1] - y) * (a[0] - x)) / ar, s = 1 - u - w; if (u < 0 || w < 0 || s < 0) continue; const z = u * a[2] + w * d[2] + s * e[2], j = y * cw + x; if (z <= Z[j]) continue; Z[j] = z;
        const g = (f) => u * a[f] + w * d[f] + s * e[f]; let nx2 = g(3), ny2 = g(4), nz2 = g(5); const l = Math.hypot(nx2, ny2, nz2) || 1; nx2 /= l; ny2 /= l; nz2 /= l; const ao = g(6), li = Math.max(0, nx2 * -0.45 + ny2 * 0.75 + nz2 * 0.48) * 0.95 + Math.max(0, nx2 * 0.8 + ny2 * -0.1 + nz2 * 0.3) * 0.25 + 0.12, o = ((oy + y) * W + ox + x) * 4;
        const Lc = back ? [0.9, 0.1, 0.9] : gl ? [1, 1, 0.6] : C.map((q) => q * li * ao); for (let h = 0; h < 3; h++) px[o + h] = Math.min(255, 255 * Math.pow(Math.max(0, Lc[h]), 1 / 2.0)); } } }
  for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) if (Z[y * cw + x] < -1e8) { const o = ((oy + y) * W + ox + x) * 4; px[o] = px[o + 1] = px[o + 2] = 34; } console.log(n.padEnd(14), 'verts', v, 'tris', t);
});
await writePng(A.out, W, H, px); process.exit(0);

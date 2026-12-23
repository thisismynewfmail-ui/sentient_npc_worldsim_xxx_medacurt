// A quick look at a dressed hall without a client or a GPU: a small z-buffer of the voxels and the halls' meshes, shaded roughly as bmat.js would (a mood colour, baked light, rim, sheen).
//   WEB=$PWD/web node --import tools/gl/three_hook.mjs tools/quick.mjs --world <dir> --shots a,b --out <file.png> [--size 800x450] [--only ids] [--mood r,g,b,k] [--low] [--grey] [--bare]
import fs from 'node:fs';
import path from 'node:path';
import { lab, args } from './lab.mjs';
import { writePng } from './gl/png.mjs';
const A = args(), here = path.dirname(new URL(import.meta.url).pathname), [w, h] = (A.size || '800x450').split('x').map(Number), t0 = Date.now();
const all = JSON.parse(fs.readFileSync(path.join(here, 'shots.json'), 'utf8')); if (A.cams) Object.assign(all, JSON.parse(fs.readFileSync(path.join(here, 'cams.json'), 'utf8')));
const list = String(A.shots).split(',').flatMap((n) => (n.endsWith('*') ? Object.keys(all).filter((k) => k.startsWith(n.slice(0, -1))) : [n]));
const only = A.only ? A.only.split(',') : [...new Set(list.map((n) => all[n].hall).filter(Boolean))];
const L = await lab(A.world, { rails: A.rails, rename: A.rename, w, h, only, low: !!A.low }), { THREE, cam, halls, W } = L, { MATTERS } = await (await import('./lab.mjs')).mod('hollow/bmat.js');
const share = (s2) => { const r = L.P.halls.find((q) => q.id === s2.hall), b = r.box, f = (v) => [b[0] + v[0] * (b[3] - b[0] + 1), b[1] + v[1], b[2] + v[2] * (b[5] - b[2] + 1)]; return { p: f(s2.p), t: f(s2.t), fov: s2.fov || 80, hall: s2.hall, world: true }; };
if (A.cams) for (const n of list) if (all[n] && Math.abs(all[n].p[0]) <= 1.2 && Math.abs(all[n].p[2]) <= 1.2) all[n] = share(all[n]);
const mood = A.mood ? A.mood.split(',').map(Number) : [0.62, 0.95, 0.72, 1];
const BASE = { chitin: [0.075, 0.085, 0.08], bone: [0.62, 0.55, 0.42], metal: [0.11, 0.12, 0.125], sinew: [0.27, 0.27, 0.22], flesh: [0.38, 0.12, 0.17], resin: [0.6, 0.34, 0.1], cart: [0.6, 0.62, 0.62] }, GL = { chitin: 0.9, bone: 0.25, metal: 0.7, sinew: 0.8, flesh: 0.7, resin: 0.8, cart: 0.5 };
const VOX = { hollow_bone: [0.5, 0.36, 0.22], hollow_deck: [0.075, 0.085, 0.07], hollow_flesh: [0.2, 0.05, 0.07], hollow_lamp: [1.2, 1.2, 1.2], hollow_carapace: [0.06, 0.08, 0.07], hollow_resin: [0.2, 0.12, 0.05], hollow_glass: [0.1, 0.14, 0.13], hollow_bars: [0.05, 0.1, 0.06] };
const mats = [], N = w * h;
const Z = new Float32Array(N), Bn = new Float32Array(N * 3), Bl = new Float32Array(N), Bg = new Float32Array(N), Bm = new Int16Array(N), Bc = new Float32Array(N * 3), out = new Uint8Array(N * 4), px = new Float32Array(N * 3);
const pv = new THREE.Matrix4(), m4 = new THREE.Matrix4(), mvp = new THREE.Matrix4();
const matId = (base, gloss, em) => { mats.push({ base, gloss, em: em || 0 }); return mats.length - 1; };
const idOf = new Map(); const mid = (k, f) => { if (!idOf.has(k)) idOf.set(k, f()); return idOf.get(k); };
// one triangle through the buffers. v: 3 x [clip x, y, z, w, nx, ny, nz, light, gi]
const V = [new Float64Array(9), new Float64Array(9), new Float64Array(9), new Float64Array(9)];
function tri(a, b, c, mt, col) {
  const near = 0.05, I = [a, b, c].filter((v) => v[3] > near), O = [a, b, c].filter((v) => v[3] <= near);
  if (!I.length) return;
  if (!O.length) return fill(a, b, c, mt, col);
  const cut = (p, q) => { const t = (near - p[3]) / (q[3] - p[3]), r = new Float64Array(9); for (let i = 0; i < 9; i++) r[i] = p[i] + (q[i] - p[i]) * t; r[3] = near * 1.0001; return r; };
  if (I.length === 1) fill(I[0], cut(I[0], O[0]), cut(I[0], O[1]), mt, col);
  else { const x = cut(I[0], O[0]), y = cut(I[1], O[0]); fill(I[0], I[1], y, mt, col); fill(I[0], y, x, mt, col); }
}
function fill(a, b, c, mt, col) {
  const ax = (a[0] / a[3] * 0.5 + 0.5) * w, ay = (0.5 - a[1] / a[3] * 0.5) * h, bx = (b[0] / b[3] * 0.5 + 0.5) * w, by = (0.5 - b[1] / b[3] * 0.5) * h, cx = (c[0] / c[3] * 0.5 + 0.5) * w, cy = (0.5 - c[1] / c[3] * 0.5) * h;
  const x0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), x1 = Math.min(w - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), y1 = Math.min(h - 1, Math.floor(Math.max(ay, by, cy) - 0.5));
  if (x0 > x1 || y0 > y1) return;
  const ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax); if (Math.abs(ar) < 1e-9) return;
  const ia = 1 / a[3], ib = 1 / b[3], ic = 1 / c[3], k = 1 / ar;
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const qx = x + 0.5, qy = y + 0.5, u = ((bx - qx) * (cy - qy) - (by - qy) * (cx - qx)) * k, v = ((cx - qx) * (ay - qy) - (cy - qy) * (ax - qx)) * k, t = 1 - u - v;
    if (u < -1e-6 || v < -1e-6 || t < -1e-6) continue;
    const iw = u * ia + v * ib + t * ic, i = y * w + x; if (iw <= Z[i]) continue;
    Z[i] = iw; const pu = u * ia / iw, pv2 = v * ib / iw, pt = t * ic / iw, j = i * 3;
    Bn[j] = pu * a[4] + pv2 * b[4] + pt * c[4]; Bn[j + 1] = pu * a[5] + pv2 * b[5] + pt * c[5]; Bn[j + 2] = pu * a[6] + pv2 * b[6] + pt * c[6];
    Bl[i] = pu * a[7] + pv2 * b[7] + pt * c[7]; Bg[i] = pu * a[8] + pv2 * b[8] + pt * c[8]; Bm[i] = mt; if (col) { Bc[j] = col[0]; Bc[j + 1] = col[1]; Bc[j + 2] = col[2]; }
  }
}
const names = L.blocks.reduce((t, b) => { t[b.id] = b; return t; }, []);
function voxels(c, R) {
  const ck = (x, z) => L.chunks.get((x >> 4) + ',' + (z >> 4)), at = (x, y, z) => { const k = ck(x, z); return k && y >= 0 && y < 128 ? k.ids[(((x & 15) << 4) | (z & 15)) * 128 + y] : 1; }, li = (x, y, z) => { const k = ck(x, z); return k ? k.light[(((x & 15) << 4) | (z & 15)) * 128 + y] : 0; };
  const X = Math.floor(c[0]), Y = Math.floor(c[1]), Zz = Math.floor(c[2]), F = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], T = [[[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]], [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]], [[0, 1, 0], [0, 1, 1], [1, 1, 1], [1, 1, 0]], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], [[0, 0, 0], [0, 1, 0], [1, 1, 0], [1, 0, 0]]];
  const e = pv.elements, q = [V[0], V[1], V[2], V[3]];
  // only what an open way from the camera reaches
  const S = 2 * R + 1, seen = new Uint8Array(S * S * 64), st = [X, Y, Zz], id = (x, y, z) => ((x - X + R) * S + (z - Zz + R)) * 64 + (y - Y + 32); seen[id(X, Y, Zz)] = 1;
  for (let n = 0; n < st.length; n += 3) {
    const x = st[n], y = st[n + 1], z = st[n + 2];
    const me = names[at(x, y, z)], dev = me && me.id && !me.opaque;
    for (let f = 0; f < 6; f++) {
      const a = x + F[f][0], b = y + F[f][1], d = z + F[f][2]; if (Math.abs(a - X) > R || Math.abs(d - Zz) > R || Math.abs(b - Y) > 30) continue;
      const bl = names[at(a, b, d)], op = bl && (bl.opaque || /glass/.test(bl.name));
      if (!op) { const i = id(a, b, d); if (!seen[i]) { seen[i] = 1; st.push(a, b, d); } if (!(bl && bl.id && /^hdev|socket|belt|gullet|vault|conduit|pad/.test(bl.name)) || dev) continue; }
      const nm = bl.name, col = VOX[nm] || (op ? [0.07, 0.08, 0.075] : [0.1, 0.13, 0.12]), l = op ? li(x, y, z) / 15 : li(a, b, d) / 15, mt = mid('v' + nm, () => matId(col, 0.15, nm === 'hollow_lamp' ? 0.9 : 0)), g = f ^ 1, sh = 0.88 + 0.12 * (((a * 73 ^ b * 19 ^ d * 37) & 7) / 7);
      T[g].forEach((t, i) => { const px2 = a + t[0], py = b + t[1], pz = d + t[2], v = q[i]; v[0] = e[0] * px2 + e[4] * py + e[8] * pz + e[12]; v[1] = e[1] * px2 + e[5] * py + e[9] * pz + e[13]; v[2] = 0; v[3] = e[3] * px2 + e[7] * py + e[11] * pz + e[15]; v[4] = F[g][0]; v[5] = F[g][1]; v[6] = F[g][2]; v[7] = Math.pow(l, 1.5) * sh; v[8] = 0; });
      tri(q[0], q[1], q[2], mt); tri(q[0], q[2], q[3], mt);
    }
  }
}
// the goods on the ways (--rails): a rail and a dark box for every rack, so one sees what must stay free
function rails() {
  if (!A.rails) return; const e = pv.elements, q = [V[0], V[1], V[2], V[3]], rk = mid('rack', () => matId([0.5, 0.16, 0.1], 0.4, 0.05)), rl = mid('rail', () => matId([0.7, 0.62, 0.45], 0.4, 0.1));
  const box = (M, c, t, s, y0, y1, w2, l2, mt) => { const P = []; for (const a of [-1, 1]) for (const b of [y0, y1]) for (const d of [-1, 1]) { const v = new THREE.Vector3(c[0] + s[0] * a * w2 + t[0] * d * l2, c[1] + b, c[2] + s[2] * a * w2 + t[2] * d * l2).applyMatrix4(M); P.push([v.x, v.y, v.z]); }
    for (const [i, j, k, l] of [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]) { const F4 = [P[i], P[j], P[k], P[l]], u = F4[1].map((x, n) => x - F4[0][n]), w3 = F4[3].map((x, n) => x - F4[0][n]), n = [u[1] * w3[2] - u[2] * w3[1], u[2] * w3[0] - u[0] * w3[2], u[0] * w3[1] - u[1] * w3[0]], ln = Math.hypot(...n) || 1; F4.forEach((p, m) => { const v = q[m]; v[0] = e[0] * p[0] + e[4] * p[1] + e[8] * p[2] + e[12]; v[1] = e[1] * p[0] + e[5] * p[1] + e[9] * p[2] + e[13]; v[2] = 0; v[3] = e[3] * p[0] + e[7] * p[1] + e[11] * p[2] + e[15]; v[4] = n[0] / ln; v[5] = n[1] / ln; v[6] = n[2] / ln; v[7] = 0.35; v[8] = 0; }); tri(q[0], q[1], q[2], mt); tri(q[0], q[2], q[3], mt); } };
  for (const HV of halls.hives.values()) for (const w of HV.P._hallWays || []) { let d = 0; for (let i = 1; i < w.P.length; i++) { if (w.rock[i - 1]) continue; const a = w.P[i - 1], b = w.P[i], l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1, t = [(b[0] - a[0]) / l, 0, (b[2] - a[2]) / l], s = [-t[2], 0, t[0]], c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]; box(HV.group.matrixWorld, c, t, s, -0.12, 0.1, 0.12, l / 2 + 0.02, rl); d += l; if (d > 2) { d -= 2; box(HV.group.matrixWorld, c, t, s, -2.05, -0.45, 0.45, 0.6, rk); } } }
}
const glows = [];
function meshes() {
  for (const HV of halls.hives.values()) for (const hh of HV.halls) {
    if (!hh.meshes.length) continue;
    for (const o of hh.meshes) {
      const g = o.geometry, P = g.attributes.position, Nn = g.attributes.normal, iA = g.attributes.iA, iC = g.attributes.iC, I = g.index.array, cnt = o.isInstancedMesh ? o.count : 1, mn = o.material.name, bs = mn.split('+')[0];
      if (/^glow|haze|corona/.test(bs) && bs !== 'glow') { glows.push([o, bs]); continue; }
      const add = bs === 'glow', fl = bs === 'fluid', gl = bs === 'glassF'; if (gl) continue;
      const col = fl ? o.userData.dv.uC0 : null, mt = fl ? mid('f' + o.name, () => matId([col.r, col.g, col.b], 0.9, 0.55 * o.userData.dv.uI)) : add ? mid('g', () => matId([1, 1, 1], 0, 1)) : mid(bs, () => matId(BASE[bs] || [0.5, 0.5, 0.5], GL[bs] || 0.3));
      const nn = P.count, VV = new Float64Array(nn * 9), many = iA && iA.getZ(0) > 1.5, kb = many ? 255 : 1;
      for (let c = 0; c < cnt; c++) {
        m4.copy(o.matrixWorld); if (o.isInstancedMesh) { const im = new THREE.Matrix4().fromArray(o.instanceMatrix.array, c * 16); m4.multiply(im); }
        const e = mvp.multiplyMatrices(pv, m4).elements, r = m4.elements, inst = iA && iA.isInstancedBufferAttribute;
        for (let i = 0; i < nn; i++) {
          const x = P.getX(i), y = P.getY(i), z = P.getZ(i), a = Nn.getX(i), b = Nn.getY(i), d = Nn.getZ(i), k = i * 9;
          VV[k] = e[0] * x + e[4] * y + e[8] * z + e[12]; VV[k + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; VV[k + 3] = e[3] * x + e[7] * y + e[11] * z + e[15];
          VV[k + 4] = r[0] * a + r[4] * b + r[8] * d; VV[k + 5] = r[1] * a + r[5] * b + r[9] * d; VV[k + 6] = r[2] * a + r[6] * b + r[10] * d;
          VV[k + 7] = iA ? Math.pow(iA.getY(inst ? c : i) / kb, 1.5) : 0.6; VV[k + 8] = iA ? iA.getW(inst ? c : i) / kb : 0;
        }
        const s = (i) => VV.subarray(i * 9, i * 9 + 9);
        for (let i = 0; i < I.length; i += 3) tri(s(I[i]), s(I[i + 1]), s(I[i + 2]), many ? mid(MATTERS[iA.getZ(inst ? c : I[i]) - 2], () => matId(BASE[MATTERS[iA.getZ(inst ? c : I[i]) - 2]] || [0.5, 0.5, 0.5], GL[MATTERS[iA.getZ(inst ? c : I[i]) - 2]] || 0.3)) : mt, iC ? [iC.getX(inst ? c : I[i]), iC.getY(inst ? c : I[i]), iC.getZ(inst ? c : I[i])] : [1, 0.3, 0.1]);
      }
    }
  }
}
function shade(cx) {
  const R = cam.matrixWorld.elements, tf = Math.tan(cam.fov * Math.PI / 360), as = w / h;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 3; if (!Z[i]) { px[j] = px[j + 1] = px[j + 2] = 0; continue; }
    const vx = ((x + 0.5) / w * 2 - 1) * tf * as, vy = (1 - (y + 0.5) / h * 2) * tf, dl = Math.hypot(vx, vy, 1), dx = -(R[0] * vx + R[4] * vy - R[8]) / dl, dy = -(R[1] * vx + R[5] * vy - R[9]) / dl, dz = -(R[2] * vx + R[6] * vy - R[10]) / dl;
    let nx = Bn[j], ny = Bn[j + 1], nz = Bn[j + 2]; const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl; let nv = nx * dx + ny * dy + nz * dz; if (nv < 0) { nx = -nx; ny = -ny; nz = -nz; nv = -nv; }
    const M = mats[Bm[i]], E = Bl[i], hemi = 0.5 + 0.5 * Math.min(1, Math.max(0, (ny + 0.85) / 1.55)), hx = 0.3 + dx * 1.09, hy = 1 + dy * 1.09, hz = 0.25 + dz * 1.09, hl = Math.hypot(hx, hy, hz), nh = Math.max(0, (nx * hx + ny * hy + nz * hz) / hl), sp = Math.pow(nh, 34) * M.gloss, fr = Math.pow(1 - nv, 3), d = 1 / Z[i] * dl, fog = Math.exp(-d * 0.012), lum = E * hemi * (0.78 + 0.22 * ny);
    for (let c = 0; c < 3; c++) {
      let v = M.base[c] * (mood[c] * lum * mood[3] + 0.02 + 0.045 * hemi * (0.4 + 0.6 * nv)) + (sp + fr * M.gloss * 0.35) * (mood[c] * E * 0.9 + 0.02);
      if (M.em) v = M.base[c] * M.em + (M.base[0] === 1 && M.base[1] === 1 ? Bc[j + c] * Bg[i] - M.em * 1 + 0.2 : v * 0.6);
      if (!M.em) v += Bc[j + c] * (fr * 0.12 + Math.pow(1 - nv, 6) * 0.3) * E * (Bm[i] >= 0 && Bg[i] >= 0 ? 1 : 0);
      px[j + c] = v * fog + (1 - fog) * mood[c] * 0.035;
    }
  }
}
function glow() {
  for (const [o] of glows) {
    const g = o.geometry, P = g.attributes.position, U = g.attributes.uv, iA = g.attributes.iA, iC = g.attributes.iC, I = g.index.array, il = iA.isInstancedBufferAttribute;
    for (let c2 = 0; c2 < (o.isInstancedMesh ? o.count : 1); c2++) { m4.copy(o.matrixWorld); if (o.isInstancedMesh) m4.multiply(new THREE.Matrix4().fromArray(o.instanceMatrix.array, c2 * 16)); const e = mvp.multiplyMatrices(pv, m4).elements;
    for (let t = 0; t < I.length; t += 3) {
      const v = [0, 1, 2].map((k) => { const i = I[t + k], x = P.getX(i), y = P.getY(i), z = P.getZ(i); return [e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[3] * x + e[7] * y + e[11] * z + e[15], U.getX(i), U.getY(i)]; });
      if (v.some((q) => q[2] < 0.05)) continue;
      const S = v.map((q) => [(q[0] / q[2] * 0.5 + 0.5) * w, (0.5 - q[1] / q[2] * 0.5) * h, 1 / q[2], q[3] / q[2], q[4] / q[2]]), [a, b, c] = S, ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); if (Math.abs(ar) < 1e-6) continue;
      const i0 = I[t], K = iA.getW(il ? c2 : i0), C = [iC.getX(i0), iC.getY(i0), iC.getZ(i0)], x0 = Math.max(0, Math.floor(Math.min(a[0], b[0], c[0]))), x1 = Math.min(w - 1, Math.ceil(Math.max(a[0], b[0], c[0]))), y0 = Math.max(0, Math.floor(Math.min(a[1], b[1], c[1]))), y1 = Math.min(h - 1, Math.ceil(Math.max(a[1], b[1], c[1])));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
        const qx = x + 0.5, qy = y + 0.5, p = ((b[0] - qx) * (c[1] - qy) - (b[1] - qy) * (c[0] - qx)) / ar, q = ((c[0] - qx) * (a[1] - qy) - (c[1] - qy) * (a[0] - qx)) / ar, r = 1 - p - q; if (p < 0 || q < 0 || r < 0) continue;
        const iw = p * a[2] + q * b[2] + r * c[2], i = y * w + x; if (iw < Z[i]) continue;
        const uu = (p * a[3] + q * b[3] + r * c[3]) / iw - 0.5, vv = (p * a[4] + q * b[4] + r * c[4]) / iw - 0.5, rr = Math.hypot(uu, vv) * 2, qq = Math.max(0, 1 - rr), k = K * (Math.pow(qq, 2.4) * 0.6 + Math.exp(-rr * rr * 16) * 0.55 * qq);
        for (let n = 0; n < 3; n++) px[i * 3 + n] += C[n] * k;
      }
    } }
  }
}
const EXP = +(A.exp || 1.8);
const tone = (r, g, b) => { const l = r * 0.3 + g * 0.56 + b * 0.14, s = Math.max(r, g, b) - Math.min(r, g, b), wm = Math.min(1, Math.max(0, (r - Math.max(g, b)) * 5)), k = 0.1 + 0.28 * Math.min(1, Math.max(0, (s - 0.08) / 0.42)) + 0.4 * wm, m = 0.4; return [r, g, b].map((v, i) => v * (1 - m) + m * (l + (v - l) * k) * [0.86, 0.97, 1.04][i]); };
const cols = list.length < 2 ? 1 : 2, rows = Math.ceil(list.length / cols), S = new Uint8Array(cols * w * rows * h * 4).fill(255);
if (!A.bare) for (const id of only) { const hh = L.build(id); if (hh && hh.meter) console.log(id, JSON.stringify(Object.assign({}, hh.meter, { ms: Math.round(hh.meter.ms), step: +halls.ms.most.toFixed(0) }))); else console.log(id, 'not built', hh && hh.state); if (A.why && hh && hh.log) { const c = {}; for (const x of hh.log) { const k = x.split('@')[0]; c[k] = (c[k] || 0) + 1; } console.log('  refused', JSON.stringify(c)); } }
for (const HV of halls.hives.values()) HV.group.updateMatrixWorld(true);
list.forEach((n, k) => {
  const s = all[n], p = s.world ? s.p : W(s.p), t = s.world ? s.t : W(s.t); cam.fov = s.fov || 75; cam.updateProjectionMatrix(); cam.position.set(...p); cam.lookAt(t[0], t[1], t[2]); cam.updateMatrixWorld(true); pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorld.clone().invert());
  Z.fill(0); Bc.fill(0); glows.length = 0; voxels(p, 48); rails(); meshes(); shade(p); glow();
  let sum = 0;
  for (let i = 0; i < N; i++) { let [r, g, b] = tone(px[i * 3] * EXP, px[i * 3 + 1] * EXP, px[i * 3 + 2] * EXP); if (A.grey) r = g = b = r * 0.3 + g * 0.56 + b * 0.14; sum += r * 0.2126 + g * 0.7152 + b * 0.0722; const o = ((Math.floor(k / cols) * h + Math.floor(i / w)) * cols * w + (k % cols) * w + i % w) * 4; S[o] = Math.min(255, r * 255); S[o + 1] = Math.min(255, g * 255); S[o + 2] = Math.min(255, b * 255); }
  console.log(n, 'mean', (sum / N).toFixed(3), ((Date.now() - t0) / 1000).toFixed(1) + 's');
});
fs.mkdirSync(path.dirname(A.out), { recursive: true });
writePng(A.out, cols * w, rows * h, S);
if (halls.errors.length) console.log('ERRORS', halls.errors);
process.exit(0);

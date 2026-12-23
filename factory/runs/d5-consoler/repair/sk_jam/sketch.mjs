// sketch.mjs - run by sketch.py (never alone): the kind's real device round real women, drawn by a small rasteriser in Node:
// true shapes, true material colours, plain light. For silhouette, mass, value and fit; the shaders' surface is the gallery's.
import fs from 'node:fs';
import zlib from 'node:zlib';
import { CFG, THREE, D, dev, game, M, demo, out, sit, run, nameOf, shown, Y } from './_device.mjs';
const { LIT } = await import('./hollow/bmat.mjs');
const W = CFG.w, HH = CFG.h, SS = 2, night = { a: [0.2, 0.31, 0.235], b: [0.05, 0.075, 0.06], sun: [0.02, 0.03, 0.025], sky: [0.085, 0.115, 0.11] }, day = { a: [0.62, 0.65, 0.7], b: [0.4, 0.42, 0.45], sun: [0.5, 0.47, 0.42], sky: [0.77, 0.84, 0.92] };
const SUN = new THREE.Vector3(0.3, 0.75, -0.55).normalize(), CLS = { chitin: 0, metal: 0, throat: 0, flesh: 0, sinew: 1, cart: 1, resin: 1, membF: 1, membB: 1, bone: 2 };      // (LIT's colours: under 0.2, up to 0.7, over)

// ---- everything to draw as triangles in world space: {p: 9 numbers, n: 9, c: colour, gloss, alpha, glow, cls (0 dark, 1 middle, 2 bone, 3 light, -1 not the machine)}
const v = new THREE.Vector3(), nm = new THREE.Matrix3(), I4 = new THREE.Matrix4(), M4 = new THREE.Matrix4();
function meshTris(o, L, mat) {
  const g = o.geometry, pa = g.attributes.position, na = g.attributes.normal, ix = g.index, aK = g.attributes.aK, bones = o.userData.dv && o.userData.dv.uBones, n = Math.min(ix ? ix.count : pa.count, Number.isFinite(g.drawRange.count) ? g.drawRange.count : 1e9);
  for (let k = 0; k < (o.isInstancedMesh ? o.count : 1); k++) {
    M4.copy(o.matrixWorld); if (o.isInstancedMesh) { o.getMatrixAt(k, I4); M4.multiply(I4); }
    nm.getNormalMatrix(M4);
    for (let t = 0; t + 2 < n; t += 3) {
      const T = Object.assign({ p: new Float64Array(9), n: new Float64Array(9) }, mat);
      for (let c = 0; c < 3; c++) { const i = ix ? ix.getX(t + c) : t + c; v.fromBufferAttribute(pa, i); if (bones) v.applyMatrix4(bones[Math.max(0, Math.min(23, Math.floor((aK ? aK.getX(i) : 0) + 0.5)))]); v.applyMatrix4(M4); T.p.set([v.x, v.y, v.z], c * 3);
        if (na) { v.fromBufferAttribute(na, i).applyMatrix3(nm).normalize(); T.n.set([v.x, v.y, v.z], c * 3); } }
      L.push(T);
    }
  }
}
const colOf = (c) => (c && c.isColor ? [c.r, c.g, c.b] : null);
function machine() {
  const L = [];
  for (const root of [dev.vis.grp, dev.vis.att]) root.traverse((o) => {
    if (!o.isMesh || !shown(o) || !o.geometry.attributes.position) return;
    const k = nameOf(o), dv = o.userData.dv || {}, lit = LIT[k];
    if (k === 'haze' || k === 'corona') return;
    if (lit) meshTris(o, L, { c: lit[1], gloss: lit[3], alpha: 1, glow: 0, cls: CLS[k] === undefined ? 0 : CLS[k] });
    else if (/^glow|^glyph|^vein/.test(k)) { if (k !== 'glyph') meshTris(o, L, { c: colOf(dv.uColor) || [0.36, 1, 0.54], gloss: 0, alpha: Math.min(1, dv.uI === undefined ? 0.5 : dv.uI), glow: 1, cls: 3 }); }
    else if (k === 'fluid') meshTris(o, L, { c: colOf(dv.uC1) || [0.3, 0.6, 0.5], gloss: 0.3, alpha: 0.9, glow: 0.5, cls: 3 });
    else meshTris(o, L, { c: colOf(dv.uTint) || [0.3, 0.3, 0.28], gloss: 0.5, alpha: Math.min(1, dv.uAlpha || 0.4), glow: 0, cls: 1 });
  });
  return L;
}
const SKIN = [0.88, 0.7, 0.57], HAIR = [0.24, 0.15, 0.1], TOP = [0.5, 0.36, 0.44], LEGS = [0.24, 0.27, 0.4], FACES = [[0, 1, 3, 2], [5, 4, 6, 7], [4, 0, 2, 6], [1, 5, 7, 3], [4, 5, 1, 0], [2, 3, 7, 6]];
function person(e, L) {                               // her boxes (the base layer) and skirts, plain colours: enough to judge scale, posture and fit
  const m = e.model, dress = e.look === 'dress' || e.look === 'long skirt';
  m.group.traverse((o) => {
    if (!o.isMesh || !shown(o)) return;
    let q = o; while (q && !m.j[q.name]) q = q.parent;
    const j = q ? q.name : '', B = o.geometry.userData.boxes;
    if (m.skirts.some((s) => s.mesh === o)) { meshTris(o, L, { c: [0.36, 0.24, 0.3], gloss: 0, alpha: 1, glow: 0, cls: -1 }); return; }
    if (!B) return;
    B.forEach((b, i) => {
      if (Math.min(...b.s) < 0.35 || B.slice(0, i).some((a) => Math.hypot(a.c[0] - b.c[0], a.c[1] - b.c[1], a.c[2] - b.c[2]) < 0.2 && a.s[0] <= b.s[0] + 1e-6 && b.s[0] - a.s[0] < 1.2)) return;      // (the layer over a box)
      const c = j === 'head' || j === 'neck' ? (i === 0 && o === m.meshes.head ? SKIN : HAIR) : /elbow/.test(j) ? SKIN : /hip|knee|ankle/.test(j) ? (dress && !/ankle/.test(j) ? SKIN : LEGS) : TOP;
      const E = b.rot ? new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...b.rot)) : null, P = [];
      for (let k = 0; k < 8; k++) { v.set((k & 1 ? 1 : -1) * b.s[0] / 2, (k & 2 ? -1 : 1) * b.s[1] / 2, (k & 4 ? 1 : -1) * b.s[2] / 2); if (E) v.applyMatrix4(E); v.x += b.c[0]; v.y += b.c[1]; v.z += b.c[2]; v.applyMatrix4(o.matrixWorld); P.push(v.clone()); }
      for (const f of FACES) { const N = P[f[1]].clone().sub(P[f[0]]).cross(P[f[3]].clone().sub(P[f[0]])).normalize(), mid = P[0].clone().add(P[7]).multiplyScalar(0.5); if (N.dot(P[f[0]].clone().sub(mid)) < 0) N.negate();
        for (const t of [[0, 1, 2], [0, 2, 3]]) L.push({ p: Float64Array.from(t.flatMap((x) => P[f[x]].toArray())), n: Float64Array.from([N, N, N].flatMap((x) => x.toArray())), c, gloss: 0, alpha: 1, glow: 0, cls: -1 }); }
      if (c === SKIN && j === 'head') for (const [x, y, w, h, k] of [[-1.9, 3.4, 1.5, 0.9, [0.12, 0.1, 0.1]], [1.9, 3.4, 1.5, 0.9, [0.12, 0.1, 0.1]], [0, 1.3, 2, 0.5, [0.55, 0.3, 0.3]]]) {
        const Q = [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([a, d]) => v.set(x + a * w / 2, y + d * h / 2, -4.03).applyMatrix4(o.matrixWorld).clone()), N = v.set(0, 0, -1).transformDirection(o.matrixWorld).clone();
        for (const t of [[0, 1, 2], [0, 2, 3]]) L.push({ p: Float64Array.from(t.flatMap((z) => Q[z].toArray())), n: Float64Array.from([N, N, N].flatMap((z) => z.toArray())), c: k, gloss: 0, alpha: 1, glow: 0, cls: -1 }); }
    });
  });
}
function floor(L) {                                   // the deck, a line a metre
  const x0 = dev.ox, z0 = dev.oz, q = (a, b, c, d, y, col) => { for (const t of [[a, b, c, b, c, d], [a, b, c, d, a, d]]) L.push({ p: Float64Array.from([t[0], y, t[1], t[2], y, t[3], t[4], y, t[5]]), n: Float64Array.from([0, 1, 0, 0, 1, 0, 0, 1, 0]), c: col, gloss: 0, alpha: 1, glow: 0, cls: -1 }); };
  for (let i = -7; i < 7; i++) for (let k = -7; k < 7; k++) q(x0 + i, z0 + k, x0 + i + 1, z0 + k + 1, Y, (i + k) & 1 ? [0.105, 0.125, 0.115] : [0.12, 0.14, 0.13]);
}
// ---- draw
const cam = new THREE.PerspectiveCamera(45, W / HH, 0.05, 200);
function draw(L, w, h, light, o = {}) {
  cam.aspect = o.aspect || w / h; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
  const VP = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).elements, Z = new Float32Array(w * h).fill(1e9), C = new Float32Array(w * h * 3), K = new Int8Array(w * h).fill(-2), eye = cam.position;
  const cx = o.cx || 0, cy = o.cy || 0, kw = o.kw || w, kh = o.kh || h;            // (a crop: the pixel window of a larger picture)
  for (let i = 0; i < w * h; i++) C.set(light.sky, i * 3);
  const sx = [0, 0, 0], sy = [0, 0, 0], sz = [0, 0, 0];
  for (const pass of [0, 1]) for (const T of L) {
    if ((T.alpha < 1 || T.glow === 1) !== (pass === 1)) continue;
    let ok = true;
    for (let c = 0; c < 3; c++) { const x = T.p[c * 3], y = T.p[c * 3 + 1], z = T.p[c * 3 + 2], ww = VP[3] * x + VP[7] * y + VP[11] * z + VP[15]; if (ww < 0.05) { ok = false; break; }
      sx[c] = ((VP[0] * x + VP[4] * y + VP[8] * z + VP[12]) / ww * 0.5 + 0.5) * kw - cx; sy[c] = (0.5 - (VP[1] * x + VP[5] * y + VP[9] * z + VP[13]) / ww * 0.5) * kh - cy; sz[c] = ww; }
    if (!ok) continue;
    const x0 = Math.max(0, Math.floor(Math.min(...sx))), x1 = Math.min(w - 1, Math.ceil(Math.max(...sx))), y0 = Math.max(0, Math.floor(Math.min(...sy))), y1 = Math.min(h - 1, Math.ceil(Math.max(...sy)));
    const A = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0]);
    if (Math.abs(A) < 1e-9) continue;
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const px = x + 0.5, py = y + 0.5, a = ((sx[1] - px) * (sy[2] - py) - (sx[2] - px) * (sy[1] - py)) / A, b = ((sx[2] - px) * (sy[0] - py) - (sx[0] - px) * (sy[2] - py)) / A, c = 1 - a - b;
      if (a < 0 || b < 0 || c < 0) continue;
      const z = 1 / (a / sz[0] + b / sz[1] + c / sz[2]), i = y * w + x;
      if (z >= Z[i] - (pass ? 0.004 : 0)) continue;
      let r, g, bl, al = T.alpha;
      if (T.glow === 1) { C[i * 3] += T.c[0] * al; C[i * 3 + 1] += T.c[1] * al; C[i * 3 + 2] += T.c[2] * al; if (T.cls >= 0) K[i] = T.cls; continue; }
      let nx = a * T.n[0] + b * T.n[3] + c * T.n[6], ny = a * T.n[1] + b * T.n[4] + c * T.n[7], nz = a * T.n[2] + b * T.n[5] + c * T.n[8];
      const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
      const wx = a * T.p[0] + b * T.p[3] + c * T.p[6], wy = a * T.p[1] + b * T.p[4] + c * T.p[7], wz = a * T.p[2] + b * T.p[5] + c * T.p[8];
      let vx = eye.x - wx, vy = eye.y - wy, vz = eye.z - wz; const vl = Math.hypot(vx, vy, vz); vx /= vl; vy /= vl; vz /= vl;
      if (nx * vx + ny * vy + nz * vz < 0) { nx = -nx; ny = -ny; nz = -nz; }
      const hemi = 0.5 + 0.5 * ny, nd = Math.max(0, nx * SUN.x + ny * SUN.y + nz * SUN.z); let hx = SUN.x + vx, hy = SUN.y + vy, hz = SUN.z + vz; const hl = Math.hypot(hx, hy, hz) || 1;
      const s = Math.pow(Math.max(0, (nx * hx + ny * hy + nz * hz) / hl), 30) * T.gloss * (light === day ? 0.45 : 0.1), k = T.glow;
      r = T.c[0] * (light.b[0] + (light.a[0] - light.b[0]) * hemi + light.sun[0] * nd) * (1 - k) + s + T.c[0] * k; g = T.c[1] * (light.b[1] + (light.a[1] - light.b[1]) * hemi + light.sun[1] * nd) * (1 - k) + s + T.c[1] * k; bl = T.c[2] * (light.b[2] + (light.a[2] - light.b[2]) * hemi + light.sun[2] * nd) * (1 - k) + s + T.c[2] * k;
      if (al >= 1) { Z[i] = z; C[i * 3] = r; C[i * 3 + 1] = g; C[i * 3 + 2] = bl; K[i] = T.cls; } else { C[i * 3] += (r - C[i * 3]) * al; C[i * 3 + 1] += (g - C[i * 3 + 1]) * al; C[i * 3 + 2] += (bl - C[i * 3 + 2]) * al; if (al > 0.5) K[i] = T.cls; }
    }
  }
  return { C, K, w, h };
}
const aim = (t, dist, az, el, fov = 45) => { cam.fov = fov; cam.position.set(t[0] + Math.sin(az) * Math.cos(el) * dist, t[1] + Math.sin(el) * dist, t[2] - Math.cos(az) * Math.cos(el) * dist); cam.lookAt(t[0], t[1], t[2]); };
// ---- the sheet
const cols = 3, cells = [], sheet = [], FONT = { 1: '010110010010111', 2: '110001010100111', 3: '110001010001110', 4: '101101111001001', 5: '111100110001110', 6: '011100110101010', 7: '111001010010010', 8: '010101010101010', 9: '010101011001110' };
const down = (P) => { const w = P.w / SS, h = P.h / SS, R = new Float32Array(w * h * 3); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let c = 0; c < 3; c++) { let s = 0; for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) s += Math.min(1, P.C[((y * SS + j) * P.w + x * SS + i) * 3 + c]); R[(y * w + x) * 3 + c] = s / SS / SS; } return R; };
const add = (R, what) => { cells.push(R); sheet.push(what); };
const [up, dist, el, az, az2] = M.view, dt = M.detail, mid = [dev.ox, dev.oy + up, dev.oz], det = [dev.ox + dt[0], dev.oy + dt[1], dev.oz + dt[2]];
const hs = CFG.heights, looks = CFG.looks;
M.seats.forEach((_, s) => { if (s < (CFG.occ || 99)) sit(s, hs[s % hs.length], looks[s % looks.length]); });
dev.st = demo.st; run('endure',0,0,120); { const Q = Object.assign({}, demo.st, {jam:true,on:false,hand:0,hum:0}); dev.st = Q; Object.assign(demo.st, Q); Object.assign(demo.st2, Q, {ph: 0}); } run('endure',0,0,260);
const scene = (people) => { game.scene.updateMatrixWorld(true); const L = []; floor(L); L.push(...machine()); if (people) for (const e of game.entities.map.values()) person(e, L); return L; };
const full = (light, L, what) => add(down(draw(L, W * SS, HH * SS, light)), what);
let L = scene(true);
aim(mid, dist, az, el); full(day, L, 'view, day'); full(night, L, 'view, hive night');
aim(mid, dist, az2, el); full(night, L, 'the other side, night');
aim(mid, dist * 0.95, Math.PI / 2, 0.05); full(day, L, 'from her right, level');
aim(mid, dist, Math.PI, 0.12); full(day, L, 'from behind');
aim(mid, dist * 1.05, az, 1.25); full(day, L, 'from above');
// 30 m by night: the pixels a player has at 1080 lines, 60 degrees; shown four times as large
{ aim(mid, 30, az - 0.3, 0.1, 60); const kh = 1080, kw = 1920, w = W / 4, h = HH / 4; const P = draw(L, w, h, night, { aspect: kw / kh, kw, kh, cx: Math.round(kw / 2 - w / 2), cy: Math.round(kh / 2 - h / 2) });
  const R = new Float32Array(W * HH * 3); for (let y = 0; y < HH; y++) for (let x = 0; x < W; x++) for (let c = 0; c < 3; c++) R[(y * W + x) * 3 + c] = Math.min(1, P.C[(Math.floor(y / 4) * w + Math.floor(x / 4)) * 3 + c]); add(R, '30 m by night, x4'); }
// the shares of dark, middle, bone and light in the machine's own pixels, from the view
{ aim(mid, dist, az, el); const P = draw(L, W, HH, night), n = [0, 0, 0, 0], R = new Float32Array(W * HH * 3), S = [[0.13, 0.13, 0.15], [0.45, 0.42, 0.4], [0.95, 0.92, 0.82], [0.2, 1, 0.5]];
  for (let i = 0; i < W * HH; i++) { const k = P.K[i]; if (k >= 0) n[k]++; R.set(k >= 0 ? S[k] : k === -1 ? [0.3, 0.33, 0.5] : [0.24, 0.26, 0.3], i * 3); }
  const s = n.reduce((a, b) => a + b, 0) || 1; out.shares = n.map((x) => +(100 * x / s).toFixed(1)); add(R, 'value map: black, middle, bone, light (blue: not the machine)'); }
aim(det, dt[3], dt[4], dt[5]); if (demo.st2) { dev.st = demo.st2; run(CFG.mode[0], CFG.mode[1], CFG.mode[2], 40); L = scene(true); } full(day, L, 'detail, demo.st2, day');
if (CFG.empty) { for (const e of game.entities.map.values()) e.obj.visible = false; aim(mid, dist, az, el); full(night, scene(false), 'empty, night'); }
const rows = Math.ceil(cells.length / cols), TW = W * cols, TH = HH * rows, png = Buffer.alloc((TW * 3 + 1) * TH);
cells.forEach((R, k) => { const ox = (k % cols) * W, oy = Math.floor(k / cols) * HH; for (let y = 0; y < HH; y++) for (let x = 0; x < W; x++) { const o = (oy + y) * (TW * 3 + 1) + 1 + (ox + x) * 3, i = (y * W + x) * 3; for (let c = 0; c < 3; c++) png[o + c] = Math.max(0, Math.min(255, Math.round(R[i + c] * 255))); }
  const f = FONT[(k + 1) % 10] || ''; for (let j = 0; j < 15; j++) if (f[j] === '1') for (let a = 0; a < 9; a++) { const o = (oy + 6 + Math.floor(j / 3) * 3 + Math.floor(a / 3)) * (TW * 3 + 1) + 1 + (ox + 6 + (j % 3) * 3 + a % 3) * 3; png[o] = 255; png[o + 1] = 210; png[o + 2] = 60; } });
const crcT = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; }), crc = (b) => { let c = 0xffffffff; for (const x of b) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
const chunk = (t, d) => { const b = Buffer.alloc(12 + d.length); b.writeUInt32BE(d.length, 0); b.write(t, 4, 'ascii'); d.copy(b, 8); b.writeUInt32BE(crc(b.subarray(4, 8 + d.length)), 8 + d.length); return b; }, ih = Buffer.alloc(13);
ih.writeUInt32BE(TW, 0); ih.writeUInt32BE(TH, 4); ih[8] = 8; ih[9] = 2;
fs.writeFileSync(CFG.out, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(png, { level: 6 })), chunk('IEND', Buffer.alloc(0))]));
out.cells = sheet; out.errors.push(...D._errs.keys());
console.log(JSON.stringify(out));

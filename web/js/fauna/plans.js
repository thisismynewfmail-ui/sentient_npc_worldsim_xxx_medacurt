// How animals are put together (looks.js: who has what measures): each plan builds its limbs on the rig that model.js moves and
// weapons/beasts.js knocks about: M.root; M.legs (hips), M.knees; M.neck, M.head (a mesh whose geometry.parameters are its box), M.jaw,
// M.ears; M.tail, M.tails (the joints after it); M.wings (shoulders), M.folds, M.hands; M.claws; M.geo (measures for marks and aim).
//
// Measures are parts of H, the height it stands.  Front is -z.
import * as THREE from 'three';
import { Clay } from './clay.js';

const P = (parent, x = 0, y = 0, z = 0) => { const o = new THREE.Object3D(); o.position.set(x, y, z); if (parent) parent.add(o); return o; };
const mixc = (a, b, k) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();
export const tone = (c, k) => (k <= 1 ? '#' + new THREE.Color(c).multiplyScalar(k * k).getHexString() : mixc(c, '#ffffff', Math.min(1, k - 1)));
const TAU = Math.PI * 2;

// a kit for one animal: its colours, clay and measures
export function maker(M, S, snap, H, mat, rnd) {
  const den = Math.max(13, Math.min(64, 34 / Math.pow(H, 0.62)));
  const coat = snap.coat || '#806040';
  const X = { M, S, H, mat, rnd, den, coat, snap, male: snap.sex !== 'f', young: (snap.size || 1) < 0.62, px: 1 / den };
  X.C = (v, or) => { const q = v === undefined ? or : v; return q === undefined ? coat : typeof q === 'number' ? tone(coat, q) : q; };
  X.clay = () => new Clay(den, rnd);
  X.put = (clay, parent, x, y, z) => clay.empty ? null : clay.mesh(mat, parent, x, y, z);
  X.P = P;
  return X;
}

// ------------------------------------------------------------------------------------------------ heads (of what has a muzzle)
// skull [w, h, l], muz [w, h, l] (of H); its middle at the middle of skull and muzzle
export function head(X, parent, at, S = X.S) {
  const { M, H, C, px } = X, [sw, sh, sl] = S.skull.map((v) => v * H), [mw, mh, ml] = (S.muz || [0, 0, 0]).map((v) => v * H), c = X.clay(), t = S.headT || S.tile || 'fur', hc = C(S.headC), mc = C(S.muzC, S.headC), zs = ml / 2, zm = -sl / 2;
  c.box(0, 0, zs, sw, sh, sl, { t, c: hc, under: C(S.cheek, S.headC), front: [S.sf ?? 0.86, 0.92, -0.03], top: [0.86, 0.96] });
  const my = -sh * 0.5 + mh * (S.my ?? 0.62);
  if (ml) {
    const jaw = mh * 0.3;
    c.box(0, my + jaw * 0.5, zm + 0.004, mw, mh - jaw, ml + 0.01, { t: S.muzT || t, c: mc, under: C(S.lip, S.muzC ?? S.headC), front: [S.mf?.[0] ?? 0.78, S.mf?.[1] ?? 0.84, S.mf?.[2] ?? -0.05] });
    // the lower jaw: it opens to bite, to call, to chew
    M.jaw = P(null, 0, my - mh * 0.5 + jaw, zs - sl * 0.18); const j = X.clay(), jl = ml + sl * 0.3;
    j.box(0, -jaw * 0.5, -jl * 0.5, mw * 0.84, jaw, jl, { t: S.muzT || t, c: C(S.lip, S.muzC ?? S.headC), front: [0.74, 0.7, 0.1] });
    if (S.fangs) { for (const s of [-1, 1]) { c.box(s * mw * 0.3, my - mh * 0.2 + jaw * 0.3, zm - ml * 0.4, px * 1.1, jaw * 0.9, px * 1.1, { t: 'bone', c: '#efe8d6', bot: [0.4, 0.4] }); j.box(s * mw * 0.24, jaw * 0.25, -jl * 0.93, px, jaw * 0.6, px, { t: 'bone', c: '#efe8d6', top: [0.4, 0.4] }); } j.box(0, jaw * 0.04, -jl * 0.5, mw * 0.6, jaw * 0.1, jl * 0.8, { t: 'skin', c: '#b04a50' }); }
    X.jawClay = j;
    // the nose
    if (S.nose) {
      const nw = mw * (S.nose.w || 0.6), nh = mh * (S.nose.h || 0.34), nz = zm - ml * 0.5, ny = my + mh * (S.nose.y ?? 0.16);
      if (S.nose.cell) c.box(0, ny, nz, nw, nh, px * 0.9, { t: 'skin', c: S.nose.c || '#2a2220', face: { front: ['@' + S.nose.cell, '#ffffff', 'cell'] } });
      else { c.box(0, ny, nz, nw, nh, px * 0.9, { t: 'skin', c: S.nose.c || '#2a2220', bot: [0.6, 1] }); if (S.nose.holes !== false) for (const s of [-1, 1]) c.box(s * nw * 0.28, ny, nz - px * 0.46, px * 0.8, px * 0.8, px * 0.1, { t: 'skin', c: '#0e0a0a' }); }
    }
  }
  // eyes: on the sides of its head, or looking forward
  const e = sh * (S.eyeK ?? 0.26), ec = S.eye || 'dark', ey = sh * (S.eyeY ?? 0.12), ew = { front: ['@' + ec, '#ffffff', 'cell'], left: ['@' + ec, '#ffffff', 'cell'], right: ['@' + ec, '#ffffff', 'cell'] };
  const HE = X.snap.hostile && !S.lampEyes ? '@red' : S.lampEyes || '@' + ec; for (const k in ew) ew[k][0] = HE;
  if (S.fwd) for (const s of [-1, 1]) c.box(s * sw * (S.eyeX ?? 0.26), ey, zs - sl * 0.5 - 0.001, e, e, px * 0.7, { t: 'skin', c: '#181212', face: { front: ew.front } });
  else for (const s of [-1, 1]) c.box(s * sw * (S.eyeX ?? 0.45), ey, zs - sl * (S.eyeZ ?? 0.24), px * 1.1, e, e * 1.1, { t: 'skin', c: '#181212', face: ew });
  if (S.brow) for (const s of [-1, 1]) c.box(s * sw * 0.27, ey + e * 0.75, zs - sl * 0.5 - px * 0.3, e * 1.3, px * 1.1, px * 1.4, { t, c: C(S.brow), r: [0, 0, s * -0.3] });
  // ears, each on a joint of its own
  if (S.ears) {
    const q = S.ears, l = q.l * H, w = (q.w || 0.4) * l; M.ears = [];
    for (const s of [-1, 1]) {
      const p = P(null, s * sw * (q.x ?? 0.34), sh * (q.y ?? 0.44), zs + sl * (q.z ?? 0.18)), k = X.clay();
      k.box(0, l * 0.46, 0, w, l, Math.max(px, w * (q.t || 0.3)), { t: q.tile || t, c: C(q.c, S.headC), top: [q.tip ?? 0.4, 0.7], face: { front: [q.tile || 'skin', C(q.in, '#b88a7c')] } });
      if (q.tuft) k.box(0, l * 1.02, 0, px * 1.4, l * 0.3, px, { t: 'mane', c: C(q.tuft) });
      p.rotation.set(q.r?.[0] ?? -0.1, s * (q.r?.[1] ?? -0.25), -s * (q.a ?? 0.35)); p.userData.r = [p.rotation.x, p.rotation.y, p.rotation.z]; p.userData.s = s; X.put(k, p); M.ears.push(p);
    }
  }
  if (S.hornsF) S.hornsF(X, c, { sw, sh, sl, ml, mw, mh, zs, zm, my });
  if (S.faceF) S.faceF(X, c, { sw, sh, sl, ml, mw, mh, zs, zm, my, ey, e });
  const m = X.put(c, parent, ...at); m.geometry.parameters = { width: sw, height: sh, depth: sl + ml };
  if (M.jaw) { m.add(M.jaw); X.put(X.jawClay, M.jaw); }
  for (const p of M.ears || []) m.add(p);
  M.head = m; X.hd = { sw, sh, sl, ml, mw, mh, zs, zm, my };
  return m;
}

// ------------------------------------------------------------------------------------------------ four legs
export function quad(X) {
  const { M, S, H, C, px, rnd } = X, W = S.wid * H, back = S.back * H, rump = (S.rump ?? S.back) * H, belly = S.belly * H, L = S.len * H, bh = back - belly, by = (back + belly) / 2, t = S.tile || 'fur', root = M.root, B = X.clay(), under = S.under === undefined ? C() : mixc(C(), C(S.under), S.underK ?? 0.62), bt = S.bodyT || t;
  // ---- the trunk: chest, barrel, hindquarters
  const cw = S.chest?.[0] ?? 1, ch = S.chest?.[1] ?? 1, ww = S.waist?.[0] ?? 1, wh = S.waist?.[1] ?? 0.94, rw = S.hind?.[0] ?? 0.98, dr = rump - back;
  B.box(0, by - bh * 0.01, -L * 0.27, W * 1.01 * cw, bh * 1.02 * ch, L * 0.48, { t: S.chestT || bt, c: C(S.chestC), under: C(S.brisket, S.under), front: [S.cf?.[0] ?? 0.74, S.cf?.[1] ?? 0.8, S.cf?.[2] ?? 0.03], bot: [(S.keel ?? 0.76) * 0.96, 0.9], top: [0.86, 0.98] });
  B.box(0, by + dr * 0.45 + bh * (1 - wh) * 0.32, L * 0.05, W * 1.04 * ww, bh * wh, L * 0.52, { t: bt, c: C(), under, bot: [S.keel ?? 0.76, 1], top: [0.84, 1], front: [1, 1, -dr * 0.35 / bh], back: [1, 1, dr * 0.35 / bh] });
  B.box(0, by + dr * 0.85, L * 0.33, W * rw, bh * 0.97, L * 0.38, { t: S.hindT || bt, c: C(S.hindC), under, back: [S.rb?.[0] ?? 0.72, S.rb?.[1] ?? 0.76, S.rb?.[2] ?? 0.02], bot: [(S.keel ?? 0.76) * 0.96, 0.86], top: [0.8, 0.95] });
  if (S.saddle) B.box(0, back - bh * 0.1 + dr * 0.4, L * 0.02, W * 0.9, bh * 0.26, L * 0.86, { t: S.saddleT || 'shag', c: C(S.saddle), top: [0.7, 0.96], front: [0.8, 1, -dr / bh], back: [0.8, 1, dr / bh] });
  if (S.patchR) { B.box(0, by + dr * 0.9 + bh * 0.06, L * 0.525, W * 0.56, bh * 0.6, px * 0.8, { t: 'fur', c: C(S.patchR), bot: [0.7, 1] }); }
  if (S.hump) { const [hz, hw, hh, hl] = S.hump; B.box(0, back + hh * H * 0.26, hz * L, hw * W, hh * H, hl * L, { t: S.humpT || bt, c: C(S.humpC), top: [0.6, 0.5], front: [0.86, 0.9, -0.05] }); }
  if (S.ridge) { const n = Math.max(5, Math.round(L * 0.9 / (px * 2.4))); for (let i = 0; i < n; i++) { const z = (i / (n - 1) - 0.5) * 0.86, h = S.ridge.h * H * (1 - Math.abs(z) * 0.8) * (0.75 + rnd() * 0.5); B.box(0, back + dr * (z + 0.5) + h * 0.3, z * L, px * (S.ridge.w || 1.6), h, px * 2.1, { t: 'mane', c: C(S.ridge.c), top: [0.5, 0.8], r: [0.35, 0, 0] }); } }
  // long hair hanging from its flanks
  if (S.skirt) for (const s of [-1, 1]) { const n = 7; for (let i = 0; i < n; i++) { const l = S.skirt.l * H * (0.75 + rnd() * 0.45), z = ((i + 0.5) / n - 0.5) * L * 0.94; B.box(s * (W * 0.5 - px * 0.3), belly + bh * 0.42 - l * 0.4, z, px * 2.4, l + bh * 0.3, L * 0.94 / n * 1.06, { t: 'shag', c: C(S.skirt.c), under: C(S.skirt.u, S.skirt.c), bot: [0.7, 0.6], r: [0, 0, s * 0.1] }); } }
  // ---- wool: a cloud of it, laid on in lumps
  if (S.wool) { const a = 3, b = 4; for (let i = 0; i < b; i++) for (let j = 0; j < a; j++) { const z = ((i + 0.5) / b - 0.5) * L * 0.96, x = (j - 1) * W * 0.34, w = W * 0.52, h = bh * 0.92; B.box(x, by + bh * (j === 1 ? 0.12 : -0.02) + (rnd() - 0.5) * px * 2, z, w, h, L / b * 1.3, { t: 'wool', c: C(S.wool), top: [0.8, 0.8], bot: [0.8, 0.8] }); } }
  if (S.moreB) S.moreB(X, B, { W, L, bh, by, back, belly, dr });
  M.body = X.put(B, root, 0, 0, 0);
  // ---- the neck and the head on it
  const [nl, nw, nt, na] = S.neck, nx = nl * H, base = [0, back - bh * (S.nb ?? 0.3), -L * (S.nz ?? 0.44)], N = X.clay(), neck = M.neck = P(root, ...base), ex = [0, nx * Math.cos(na), -nx * Math.sin(na)], nd = S.nd ?? 1.25, nc = C(S.neckC), nT = S.neckT || t;
  if (S.sNeck) { const m = [0, nx * 0.18, -nx * 0.44]; N.limb([[0, -bh * 0.05, L * 0.06, nw * H, nw * H * nd], [...m, (nw + nt) / 2 * H, (nw + nt) / 2 * H * 1.15], [...ex, nt * H, nt * H * 1.1]], { t: nT, c: nc, under: C(S.throat, S.neckC) }); }
  else N.limb([[0, -bh * 0.1, L * 0.07, nw * H, nw * H * nd], [...ex, nt * H, nt * H * nd * 0.94]], { t: nT, c: nc, under: nc, over: 0.3 });
  const up = [Math.sin(na), Math.cos(na)];                       // (the way along its nape is (0, cos, -sin); out of the nape: (0, sin, cos))
  if (S.mane) {
    const k = S.mane, n = Math.max(4, Math.round(nx / (px * 3)));
    if (k.k === 'brush' || k.k === 'fall') for (let i = 0; i <= n; i++) {
      const f = i / n, th = (nw + (nt - nw) * f) * H * nd * 0.5, h = k.h * H * (0.8 + rnd() * 0.35) * (k.k === 'brush' ? 1 : 0.45);
      N.box(0, f * ex[1] + up[0] * (th + h * 0.22) - bh * 0.03, f * ex[2] + up[1] * (th + h * 0.22), px * 2.4, nx / n * 1.6, h, { t: 'mane', c: C(k.c), r: [na, 0, 0] });
      if (k.k === 'fall' && f > 0.12) N.box((nw + (nt - nw) * f) * H * 0.53, f * ex[1] - k.h * H * 0.3 + up[0] * th * 0.6, f * ex[2] + up[1] * th * 0.55, px * 1.3, k.h * H * (1.5 + rnd() * 0.5), nx / n * 1.9, { t: 'mane', c: C(k.c), under: C(k.c2, k.c), r: [na * 0.55, 0, -0.06] });
    } else if (k.k === 'ruff') { N.box(0, ex[1] * 0.4 - k.h * H * 0.08, ex[2] * 0.36, nw * H * 1.2, k.h * H, nw * H * nd * 1.12, { t: 'shag', c: C(k.c), under: C(k.c2, k.c), r: [na * 0.8, 0, 0], bot: [0.8, 0.84], top: [0.84, 0.86] }); for (let i = 0; i < 5; i++) N.box((i - 2) * nw * H * 0.24, ex[1] * 0.1 - k.h * H * 0.42, ex[2] * 0.3 - nw * H * 0.3, nw * H * 0.26, k.h * H * (0.4 + rnd() * 0.3), nw * H * 0.4, { t: 'shag', c: C(k.c2, k.c), bot: [0.4, 0.5], r: [na * 0.5, 0, 0] }); }
    else if (k.k === 'lion') { for (let i = 0; i < 14; i++) { const a = i / 14 * TAU, r = nt * H * 1.0; N.box(Math.sin(a) * r, ex[1] + Math.cos(a) * r * 1.05 - H * 0.01, ex[2] + H * 0.035 + (i % 2) * px, nt * H * 0.62, nt * H * 0.86, nt * H * 1.25, { t: 'shag', c: C(i % 2 ? k.c : k.c2), r: [0, 0, -a], top: [0.7, 0.6] }); } N.box(0, ex[1] * 0.25 - bh * 0.16, ex[2] * 0.2 - L * 0.01, nw * H * 1.25, bh * 0.95, nw * H * 1.3, { t: 'shag', c: C(k.c), under: C(k.c2), bot: [0.6, 0.6] }); }
  }
  if (S.moreN) S.moreN(X, N, { ex, nx, na, nw: nw * H, nt: nt * H, bh, L });
  X.put(N, neck);
  const hx = [0, ex[1] + (S.hy ?? 0.02) * H, ex[2] - (S.hz ?? 0.03) * H];
  head(X, neck, hx); M.head.rotation.x = S.hr || 0; M.headR = S.hr || 0;
  // ---- the legs, each with a joint
  const [lt, lb] = S.leg.map((v) => v * H), hipY = belly + bh * (S.hip ?? 0.34); M.legs = []; M.knees = [];
  for (let i = 0; i < 4; i++) {
    const s = i % 2 ? 1 : -1, front = i < 2, a = front ? S.fa?.[0] ?? 0.05 : S.ha?.[0] ?? 0.34, b = front ? S.fa?.[1] ?? -0.05 : S.ha?.[1] ?? -0.3, r1 = front ? 0.52 : 0.5, foot = (S.footH ?? 0.03) * H, hy = hipY + (front ? 0 : dr * 0.85), T = (hy - foot * 0.5) / (r1 * Math.cos(a) + (1 - r1) * Math.cos(b));
    const hip = P(root, s * W * (S.lx ?? 0.33), hy, front ? -L * (S.fz ?? 0.3) : L * (S.hz2 ?? 0.33)), U = X.clay(), kx = [0, -r1 * T * Math.cos(a), -r1 * T * Math.sin(a)], big = front ? S.arm ?? 1.25 : S.thigh ?? 1.75;
    // (its shoulder goes into the flank: narrow above, and leaning in)
    U.limb([[-s * lt * 0.8, bh * (S.sh ?? 0.36), 0, lt * 0.3, lt * big * 0.5], [0, 0, 0, lt * (front ? 1.0 : 1.06), lt * big], [...kx, lb * 1.18, lb * 1.35]], { t: S.legT || t, over: 0.02, each: (j) => (j ? { c: C(front ? S.armC : S.thighC, S.hindC), under: C(S.kneeC, S.sock) } : { c: C(front ? S.armC ?? S.chestC : S.thighC, S.hindC), under: C(front ? S.armC : S.thighC, S.hindC) }) });
    if (S.panta && front) U.box(0, kx[1] * 0.62, kx[2], lt * 1.3, -kx[1] * 0.9, lt * 1.5, { t: 'shag', c: C(S.panta), bot: [0.7, 0.7] });
    X.put(U, hip); const knee = P(hip, ...kx), D = X.clay(), l2 = (1 - r1) * T, fx = [0, -l2 * Math.cos(b), -l2 * Math.sin(b)], fc = C(S.footC, '#2a2420'), sock = C(S.sock);
    D.limb([[0, lb * 0.1, 0, lb * 1.16, lb * 1.3], [fx[0], fx[1] * 0.92, fx[2] * 0.92, lb, lb * (S.foot === 'pad' ? 1 : 0.95)]], { t: S.legT || t, c: C(S.shinC, S.sock), under: sock });
    if (S.foot === 'hoof') D.box(0, fx[1] + foot * 0.12, fx[2] - lb * 0.12, lb * 1.28, foot * 1.25, lb * 1.55, { t: 'horn', c: fc, top: [0.84, 0.8] });
    else if (S.foot === 'pad') { D.box(0, fx[1] + foot * 0.15, fx[2] - lb * 0.06, lb * 1.16, foot * 1.3, lb * 1.24, { t: S.legT || t, c: sock, top: [0.92, 0.9] }); for (let j = -1; j <= 1; j++) D.box(j * lb * 0.34, fx[1] - foot * 0.12, fx[2] - lb * 0.68, lb * 0.24, foot * 0.6, px * 0.8, { t: 'horn', c: fc }); }
    else { const pw = lb * (S.pawK || 1.45); D.box(0, fx[1] + foot * 0.1, fx[2] - pw * 0.34, pw, foot * 1.3, pw * 1.5, { t: S.legT || t, c: C(S.pawC, S.sock), front: [0.82, 0.7, -0.12] }); if (S.clawC) for (let j = -1; j <= 1; j++) D.box(j * pw * 0.28, fx[1] - foot * 0.2, fx[2] - pw * 1.12, px * 0.9, foot * 0.5, px * 2.2, { t: 'horn', c: S.clawC, front: [0.4, 0.4, -0.2] }); }
    if (S.moreL) S.moreL(X, D, { fx, lb, lt, front, s, l2 });
    X.put(D, knee); Object.assign(hip.userData, { y0: hy, b0: hy, toe: S.foot === 'paw' || !S.foot ? lb * (S.pawK || 1.45) * 0.95 : lb * 0.7, foot: [0, kx[1] + fx[1], kx[2] + fx[2]], path: [[hip, [-s * lt * 0.5, bh * 0.3, 0], [0, 0, 0], lt * 0.8, lt], [hip, [0, 0, 0], kx, lt, lb * 1.2], [knee, [0, 0, 0], fx, lb * 1.2, lb]] }); M.legs.push(hip); M.knees.push(knee);
  }
  // ---- the tail
  if (S.tail) tail(X, [0, rump - bh * (S.tail.y ?? 0.16), L * (S.tail.z ?? 0.5)], { W, L, bh });
  M.legH = belly; M.bodyY = by; M.bodyH = bh; M.bodyL = L; M.hipY = hipY;
  M.geo = { H, legH: hipY, y: by, W, Ho: bh, L, hs: (S.skull[1] + S.skull[0]) * 0.55 * H, round: false, legT: lt, coat: C(S.pelt), wool: !!S.wool, tail: M.geo?.tail || 0 };
}

// a tail: of two or three joints
export function tail(X, at, d) {
  const { M, H, C, px } = X, q = X.S.tail, l = q.l * H, w = (q.w || 0.03) * H, n = q.n || (l > H * 0.3 ? 3 : 2), T = M.tail = P(M.root, ...at), sg = l / n; M.tails = []; let par = T;
  for (let i = 0; i < n; i++) {
    const c = X.clay(), k0 = i / n, k1 = (i + 1) / n, th = (k) => w * (q.k === 'bush' ? 0.55 + 1.15 * Math.sin(Math.min(1, k * 1.12 + 0.08) * Math.PI * 0.86) : q.k === 'taper' ? 1 - k * 0.72 : q.k === 'hair' ? 0.8 + k * 0.5 - (k > 0.8 ? 0.4 : 0) : 1 - k * 0.3), tipC = i === n - 1 && q.tip ? C(q.tip) : null;
    const wd = Math.max(th(k0), th(k1)), lay = { t: q.t || (q.k === 'hair' ? 'mane' : q.k === 'bush' ? 'shag' : X.S.tile || 'fur'), c: q.ring && i % 2 ? C(q.ring) : tipC || C(q.c), under: q.u ? C(q.u) : undefined, turn: q.k === 'hair' || q.k === 'bush', front: [th(k0) / wd, th(k0) / wd, 0], back: [th(k1) / wd, th(k1) / wd, 0] };
    if (q.ring) { const m = 3; for (let j = 0; j < m; j++) c.box(0, 0, sg * (j + 0.5) / m, wd, wd, sg / m * 1.02, { ...lay, c: C((i * m + j) % 2 ? q.ring : q.c), front: [1, 1, 0], back: [1, 1, 0] }); }
    else c.box(0, 0, sg * 0.5, wd, wd, sg * 1.06, lay);
    if (i === n - 1 && q.k === 'tuft') { c.box(0, 0, sg * 1.02, w * 1.9, w * 1.9, l * 0.2, { t: 'mane', c: C(q.tip, q.c), turn: true, back: [0.4, 0.4, 0], front: [0.6, 0.6, 0] }); }
    X.put(c, par); if (i < n - 1) { par = P(par, 0, 0, sg); par.userData.r = q.bend || 0; par.rotation.x = q.bend || 0; M.tails.push(par); }
  }
  M.tailRest = q.rest ?? 0.9; T.rotation.x = M.tailRest; M.geo = { ...(M.geo || {}), tail: l };
}

// ------------------------------------------------------------------------------------------------ what is on their heads
export const HORNS = {
  // of three curved pieces: back (goats), out and up (cattle, yaks), round (rams)
  curve: (k) => (X, c, h) => { for (const s of [-1, 1]) { let p = [s * h.sw * (k.x ?? 0.3), h.sh * 0.42, h.zs + h.sl * (k.z ?? 0)], pts = [[...p, k.w * X.H, k.w * X.H]]; k.d.forEach(([dx, dy, dz], i) => { p = [p[0] + s * dx * X.H, p[1] + dy * X.H, p[2] + dz * X.H]; const w = k.w * X.H * (1 - (i + 1) / (k.d.length + 0.35)); pts.push([...p, w, w]); }); c.limb(pts, { t: 'horn', c: k.c }); } },
  antlers: (k) => (X, c, h) => {
    if (!X.male || X.young) return; const u = X.H * k.s, t = X.H * k.w; X.M.rack = 0.35 + k.s * 0.7;
    for (const s of [-1, 1]) {
      const at = (x, y, z) => [s * (h.sw * 0.26 + x * u), h.sh * 0.42 + y * u, h.zs + h.sl * 0.1 + z * u], beam = [at(0, 0, 0), at(0.3, 0.34, 0.22), at(0.62, 0.72, 0.18), at(0.74, 1.12, -0.06), at(0.62, 1.44, -0.26)];
      c.limb(beam.map((p, i) => [...p, t * (1 - i * 0.16)]), { t: 'horn', c: k.c }); const tine = (a, d, l) => c.limb([[...a, t * 0.7], [a[0] + s * d[0] * u * l, a[1] + d[1] * u * l, a[2] + d[2] * u * l, t * 0.36]], { t: 'horn', c: k.c });
      tine(at(0.03, 0.06, 0), [0.1, 0.35, -1], 0.36); tine(beam[1], [0.3, 0.5, -0.9], 0.42); tine(beam[2], [0.45, 0.85, -0.3], 0.4); if (k.n > 3) { tine(beam[3], [0.75, 0.5, 0.2], 0.42); tine(beam[2], [-0.1, 0.8, 0.6], 0.38); } if (k.n > 5) tine(beam[4], [0.6, 0.6, 0.3], 0.34);
    }
  },
};

// ------------------------------------------------------------------------------------------------ on two legs, with wings
export function bird(X) {
  const { M, S, H, C, px, rnd } = X, root = M.root, legH = S.legH * H, L = S.len * H, W = S.wid * H, bh = S.deep * H, y = legH + bh * 0.46, tilt = S.tilt ?? 0.3, B = X.clay(), t = S.tile || 'feather', bc = C(S.breast), R = [tilt, 0, 0], at = [0, y, 0];
  B.box(0, y + bh * 0.02, -L * 0.17, W, bh, L * 0.6, { t, c: C(S.backC), under: bc, front: [0.72, 0.74, 0.06], bot: [0.64, 0.8], r: R, at });
  B.box(0, y + bh * 0.05, L * 0.22, W * 0.92, bh * 0.82, L * 0.56, { t, c: C(S.backC), under: C(S.vent, S.breast), back: [0.42, 0.4, 0.14], bot: [0.66, 0.92], r: R, at });
  if (S.chestP) B.box(0, y + bh * 0.04, -L * 0.44, W * 0.62, bh * 0.56, L * 0.1, { t, c: C(S.chestP), r: R, at, front: [0.8, 0.8, 0] });
  if (S.moreB) S.moreB(X, B, { W, L, bh, y, tilt });
  M.body = X.put(B, root);
  const rot = (p) => { const s = Math.sin(tilt), c = Math.cos(tilt), q = p[1] - y; return [p[0], y + q * c - p[2] * s, q * s + p[2] * c]; };
  // ---- neck and head
  const [nl, nw, nt, na] = S.neck, base = rot([0, y + bh * 0.24, -L * 0.36]), neck = M.neck = P(root, ...base), nx = nl * H, ex = [0, nx * Math.cos(na), -nx * Math.sin(na)], N = X.clay();
  if (S.sNeck) N.limb([[0, -bh * 0.12, L * 0.04, nw * H, nw * H * 1.2], [0, nx * 0.3, -nx * 0.2, nw * H * 0.7], [0, nx * 0.72, -nx * 0.12, nt * H], [...ex, nt * H]], { t, c: C(S.neckC), each: S.neckEach && ((i) => S.neckEach(X, i)) });
  else N.limb([[0, -bh * 0.16, L * 0.06, nw * H, nw * H * 1.1], [...ex, nt * H, nt * H]], { t, c: C(S.neckC), over: 0.4 });
  if (S.ring) N.box(0, ex[1] * 0.45, ex[2] * 0.45, nt * H * 1.12, H * 0.035, nt * H * 1.12, { t, c: C(S.ring) });
  if (S.ruff) for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; N.box(Math.sin(a) * nw * H * 0.5, H * 0.015, -Math.cos(a) * nw * H * 0.5 - H * 0.01, nw * H * 0.42, H * 0.08, nw * H * 0.42, { t: 'shag', c: C(S.ruff), r: [0, -a, 0] }); }
  X.put(N, neck);
  const [sw, sh, sl] = S.skull.map((v) => v * H), hc = C(X.male && S.headM ? S.headM : S.headC), c = X.clay(), K = S.beak, kl = K.l * H, kw = K.w * H, kh = K.h * H, z0 = 0, eyC = X.snap.hostile ? '@red' : '@' + (S.eye || 'dark'), e = sh * (S.eyeK ?? 0.3), face = { front: [eyC, '#ffffff', 'cell'], left: [eyC, '#ffffff', 'cell'], right: [eyC, '#ffffff', 'cell'] };
  c.box(0, 0, z0, sw, sh, sl, { t: S.headT || t, c: hc, under: C(S.cheek, X.male && S.headM ? S.headM : S.headC), front: [0.84, 0.86, 0], top: [0.84, 0.86] });
  if (S.disk) { c.box(0, -sh * 0.02, -sl * 0.5, sw * 1.06, sh * 0.92, px * 1.2, { t, c: C(S.disk), top: [0.8, 1], bot: [0.7, 1] }); }
  if (S.fwd) for (const s of [-1, 1]) c.box(s * sw * 0.25, sh * 0.08, -sl * 0.5 - px * 0.7, e, e, px * 0.9, { t: 'skin', c: '#20160e', face: { front: face.front } });
  else for (const s of [-1, 1]) c.box(s * sw * 0.46, sh * 0.12, -sl * 0.14, px * 1.1, e, e, { t: 'skin', c: '#181010', face });
  // ---- the beak: two halves, and the lower one moves
  M.jaw = P(null, 0, -sh * 0.12, -sl * 0.36); const j = X.clay(), kz = -sl * 0.46, ky = -sh * (K.y ?? 0.06);
  if (K.k === 'hook') { c.box(0, ky + kh * 0.1, kz - kl * 0.36, kw, kh * 0.72, kl * 0.8, { t: 'horn', c: K.c, front: [0.72, 0.8, -0.1] }); c.box(0, ky - kh * 0.22, kz - kl * 0.78, kw * 0.66, kh * 0.9, kl * 0.26, { t: 'horn', c: K.tip || K.c, bot: [0.36, 0.5] }); j.box(0, -kh * 0.08, -kl * 0.34, kw * 0.7, kh * 0.3, kl * 0.66, { t: 'horn', c: K.c, front: [0.7, 0.7, 0] }); if (K.cere) c.box(0, ky + kh * 0.16, kz - kl * 0.06, kw * 1.1, kh * 0.76, kl * 0.24, { t: 'skin', c: K.cere }); }
  else if (K.k === 'flat') { c.box(0, ky, kz - kl * 0.45, kw, kh * 0.5, kl, { t: 'skin', c: K.c, front: [1.05, 0.5, -0.2] }); j.box(0, -kh * 0.1, -kl * 0.45, kw * 0.92, kh * 0.24, kl * 0.95, { t: 'skin', c: K.tip || K.c, front: [1, 0.6, 0.1] }); }
  else { c.box(0, ky + kh * 0.16, kz - kl * 0.48, kw, kh * 0.56, kl, { t: K.t || 'horn', c: K.c, under: K.tip, front: [0.3, 0.36, -0.12] }); j.box(0, -kh * 0.1, -kl * 0.46, kw * 0.86, kh * 0.34, kl * 0.94, { t: K.t || 'horn', c: K.c, front: [0.3, 0.4, 0.2] }); }
  if (S.comb) { for (let i = 0; i < 4; i++) c.box(0, sh * (0.56 + 0.1 * Math.sin(i * 0.9)), -sl * 0.36 + i * sl * 0.22, px * 1.3, sh * (0.26 + 0.12 * Math.sin(i * 0.9 + 0.4)), sl * 0.2, { t: 'skin', c: S.comb, top: [1, 0.6] }); for (const s of [-1, 1]) c.box(s * kw * 0.4, -sh * 0.44, kz, px * 1.2, sh * 0.34, px * 2, { t: 'skin', c: S.comb }); }
  if (S.crown) c.box(0, sh * 0.5, sl * 0.02, sw * 0.72, px * 1.2, sl * 0.7, { t: 'skin', c: S.crown });
  if (S.wattle && X.male) for (const s of [-1, 1]) c.box(s * sw * 0.49, sh * 0.02, -sl * 0.18, px * 0.9, sh * 0.6, sl * 0.6, { t: 'skin', c: S.wattle });
  if (S.stripeE) for (const s of [-1, 1]) c.box(s * sw * 0.475, sh * 0.12, sl * 0.18, px * 0.8, sh * 0.24, sl * 0.6, { t, c: C(S.stripeE) });
  if (S.horns2) for (const s of [-1, 1]) c.box(s * sw * 0.36, sh * 0.6, -sl * 0.06, sw * 0.22, sh * 0.46, px * 2, { t, c: hc, top: [0.3, 0.6], r: [0.1, 0, -s * 0.35] });
  if (S.crest) for (let i = 0; i < 4; i++) c.box(0, sh * 0.52, sl * (0.1 + i * 0.16), px * 1.4, sh * 0.2, sl * 0.6, { t: 'flight', c: C(S.crest), r: [-0.5 - i * 0.18, 0, 0] });
  if (S.faceF) S.faceF(X, c, { sw, sh, sl, kz, ky, kl, kw, kh });
  const m = X.put(c, neck, 0, ex[1] + sh * 0.24, ex[2] - sl * 0.1); m.geometry.parameters = { width: sw, height: sh, depth: sl }; M.head = m; m.add(M.jaw); X.put(j, M.jaw); M.jaw.position.y = ky - kh * 0.18; M.jaw.position.z = kz + kl * 0.02;
  // ---- legs: a knee that bends the other way, toes
  M.legs = []; M.knees = []; const lw = S.leg * H, lc = C(S.legC, '#d8a040');
  for (const s of [-1, 1]) {
    const hip = P(root, s * W * 0.24, legH, L * (S.lz ?? 0.02)), U = X.clay(), l1 = legH * 0.46, bend = S.knee ?? 0.2, kx = [0, -l1 * Math.cos(bend), l1 * Math.sin(bend)];
    U.limb([[0, bh * 0.2, 0, W * 0.34, L * 0.26], [0, kx[1] * (S.breech ?? 0.7), kx[2] * 0.7, lw * 1.7]], { t, c: C(S.thighC, S.breast) }); U.limb([[0, -l1 * 0.3, 0, lw], [...kx, lw]], { t: S.legT || 'scale', c: lc }); X.put(U, hip);
    const knee = P(hip, ...kx), D = X.clay(), l2 = legH + kx[1], fz = -kx[2]; D.limb([[0, 0, 0, lw * 1.15], [0, -l2 + lw * 0.4, fz, lw * 0.95]], { t: S.legT || 'scale', c: lc });
    const toe = (S.toe ?? 0.09) * H; for (const a of [-0.5, 0, 0.5]) D.box(Math.sin(a) * toe * 0.5, -l2 + lw * 0.32, fz - Math.cos(a) * toe * 0.5, lw * 0.9, lw * 0.62, toe, { t: S.legT || 'scale', c: lc, r: [0, -a, 0], front: [0.6, 0.6, -0.1] }); D.box(0, -l2 + lw * 0.32, fz + toe * 0.3, lw * 0.8, lw * 0.6, toe * 0.55, { t: S.legT || 'scale', c: lc }); if (S.web) D.box(0, -l2 + lw * 0.18, fz - toe * 0.42, toe * 0.95, lw * 0.3, toe * 0.8, { t: 'skin', c: lc, back: [0.3, 1, 0] });
    X.put(D, knee); Object.assign(hip.userData, { y0: legH, foot: [0, -legH, 0], path: [[hip, [0, 0, 0], kx, lw * 1.7, lw], [knee, [0, 0, 0], [0, -l2, fz], lw * 1.1, lw]] }); M.legs.push(hip); M.knees.push(knee);
  }
  // ---- the tail: a fan
  const tl = S.tailL * H, T = M.tail = P(root, ...rot([0, y + bh * 0.12, L * 0.44])), F = X.clay(), fn = S.fan ?? 3, tc = C(S.tailC, S.backC);
  for (let i = 0; i < fn; i++) { const a = fn > 1 ? (i / (fn - 1) - 0.5) * (S.spread ?? 0.5) : 0; F.box(Math.sin(a) * tl * 0.5, -Math.abs(a) * px, Math.cos(a) * tl * 0.5, W * (S.tw ?? 0.3), px * 1.1, tl * (1 - Math.abs(a) * (S.point ?? 0.3)), { t: 'flight', turn: true, c: S.tailE && i % 2 ? C(S.tailE) : tc, r: [0, a, 0] }); if (S.tailTip) F.box(Math.sin(a) * tl * 0.92, -Math.abs(a) * px + px * 0.1, Math.cos(a) * tl * 0.92, W * (S.tw ?? 0.3) * 1.02, px * 1.2, tl * 0.18, { t: 'flight', turn: true, c: C(S.tailTip), r: [0, a, 0] }); }
  X.put(F, T); M.tailRest = -tilt * 0.6 + (S.tailR ?? 0); T.rotation.x = M.tailRest; M.tails = [];
  // ---- wings: shoulder, fold, arm, hand
  if (S.wing) {
    const [sp, chord] = S.wing.map((v) => v * H), s1 = sp * 0.46, s2 = sp * 0.54; M.wings = []; M.folds = []; M.hands = [];
    for (const s of [-1, 1]) {
      const wp = P(root, ...rot([s * W * 0.42, y + bh * 0.26, -L * 0.2])), fold = P(wp), A = X.clay(), wc = C(S.wingC, S.backC), th = px * 1.2; fold.rotation.order = 'YXZ'; fold.userData.s = s; fold.userData.tilt = tilt;
      A.box(s * s1 * 0.5, 0, chord * 0.02, s1 * 1.04, th * 1.5, chord * 0.52, { t: S.wingT || t, c: wc, back: [1, 0.6, 0] }); A.box(s * s1 * 0.5, -th * 0.2, chord * 0.5, s1 * 1.04, th * 0.8, chord * 0.62, { t: 'flight', c: C(S.quill, S.wingC ?? S.backC) });
      if (S.bar) A.box(s * s1 * 0.56, th * 0.2, chord * 0.3, s1 * 0.8, th * 1.1, chord * 0.12, { t, c: C(S.bar) });
      X.put(A, fold); const hp = P(fold, s * s1, 0, 0), D = X.clay(), nf = S.fingers || 0; hp.userData.s = s;
      D.box(s * s2 * 0.3, 0, chord * 0.04, s2 * 0.62, th * 1.3, chord * 0.42, { t: S.wingT || t, c: wc, back: [1, 0.6, 0], ...(s > 0 ? {} : {}) });
      if (nf) for (let i = 0; i < nf; i++) { const f = i / (nf - 1), a = s * (0.1 + f * 0.95), l = s2 * (0.95 - f * 0.28); D.box(s * s2 * 0.12 + Math.cos(a) * s * l * 0.5, -th * 0.2 * i / nf, chord * (0.02 + f * 0.24) + Math.abs(Math.sin(a)) * l * 0.5, l, th * 0.7, chord * 0.17, { t: 'flight', turn: true, c: C(S.wingTip, S.quill), r: [0, -a, 0] }); }
      else { D.box(s * s2 * 0.42, -th * 0.2, chord * 0.42, s2 * 0.9, th * 0.7, chord * 0.56, { t: 'flight', c: C(S.quill, S.wingC ?? S.backC), back: [0.72, 1, 0] }); if (S.wingTip) D.box(s * s2 * 0.84, 0, chord * 0.2, s2 * 0.36, th * 1.4, chord * 0.7, { t: 'flight', turn: true, c: C(S.wingTip) }); }
      X.put(D, hp); root.add(wp); M.wings.push(wp); M.folds.push(fold); M.hands.push(hp);
    }
  }
  if (S.more) S.more(X, { W, L, bh, y, rot, legH });
  M.legH = legH; M.bodyY = y; M.bodyH = bh; M.bodyL = L; M.bird = true; M.tilt = tilt; M.long = nl > 0.3;
  M.geo = { H, legH, y, W, Ho: bh, L, hs: sh, round: false, legT: lw * 1.4, coat: C(S.backC), wool: false, tail: tl, span: S.wing ? S.wing[0] * H : 0 };
}

// ------------------------------------------------------------------------------------------------ in the water
export function fish(X) {
  const { M, S, H, C, px } = X, root = M.root, L = S.len * H, W = S.wid * H, D = S.deep * H, y = H * 0.5, t = S.tile || 'skin', B = X.clay(), back = C(S.backC), un = C(S.belly), lay = { t, c: back, under: un };
  // the trunk behind the head, going down to the root of the tail
  B.box(0, y, -L * 0.04, W, D, L * 0.38, { ...lay, top: [0.7, 1], bot: [0.76, 1], front: [0.98, 0.97, 0] });
  B.box(0, y + D * 0.02, L * 0.25, W * 0.9, D * 0.9, L * 0.28, { ...lay, top: [0.66, 1], bot: [0.7, 1], back: [0.52, 0.52, 0.02] });
  if (S.stripe) for (let i = 0; i < S.stripe.n; i++) for (const s of [-1, 1]) B.box(s * W * 0.44, y + D * 0.02, -L * 0.18 + i * L * 0.4 / S.stripe.n, px * 1.4, D * 0.72, L * 0.05, { t, c: S.stripe.c });
  // fins: one on the back, one at each side, one below
  if (S.fin) { const [h, l, z, lean] = S.fin; B.box(0, y + D * 0.5 + h * H * 0.42, z * L, px * 1.6, h * H, l * L, { t: S.finT || t, c: C(S.finC, S.backC), top: [0.5, 0.3], r: [-(lean ?? 0.5), 0, 0] }); }
  if (S.fin2) B.box(0, y + D * 0.34, L * 0.32, px * 1.4, D * 0.22, L * 0.05, { t, c: C(S.finC, S.backC), top: [0.5, 0.4], r: [-0.5, 0, 0] });
  if (S.keel) B.box(0, y - D * 0.46, L * 0.2, px * 1.3, D * 0.26, L * 0.1, { t: S.finT || t, c: C(S.finC, S.backC), bot: [0.5, 0.4], r: [0.4, 0, 0] });
  if (S.moreB) S.moreB(X, B, { L, W, D, y });
  M.body = X.put(B, root);
  // ---- the head: the front of it, with a mouth
  const hl = L * 0.32, neck = M.neck = P(root, 0, y, -L * 0.2), c = X.clay(), mh = D * (S.mouth ?? 0.24), hx = -hl * 0.5;
  c.box(0, mh * 0.42, 0, W * 0.98, D * 0.97 - mh * 0.84, hl, { ...lay, top: [0.7, 1], front: [S.snout?.[0] ?? 0.42, S.snout?.[1] ?? 0.4, S.snout?.[2] ?? -0.1] });
  const e = (S.eyeK ?? 0.16) * D, ec = '@' + (S.eye || 'dark'), face = { left: [ec, '#ffffff', 'cell'], right: [ec, '#ffffff', 'cell'], front: [ec, '#ffffff', 'cell'] };
  for (const s of [-1, 1]) c.box(s * W * (S.eyeX ?? 0.36), D * (S.eyeY ?? 0.06), -hl * (S.eyeZ ?? 0.12), px * 1.6, e, e, { t: 'skin', c: '#101418', face });
  if (S.beak) c.box(0, -D * 0.25, -hl * 0.6, W * 0.36, D * 0.13, hl * 0.46, { ...lay, front: [0.7, 0.7, 0] });
  if (S.teeth) c.box(0, -D * 0.5 + mh + D * 0.02, -hl * 0.28, W * 0.62, px * 1.6, hl * 0.42, { t: 'bone', c: '#f0ece0', front: [0.6, 1, 0], face: { front: ['@teeth', '#ffffff', 'cell'], left: ['@teeth', '#ffffff', 'cell'], right: ['@teeth', '#ffffff', 'cell'] } });
  if (S.gills) for (const s of [-1, 1]) for (let i = 0; i < 4; i++) c.box(s * W * 0.475, D * 0.02, hl * (0.2 + i * 0.075), px * 0.6, D * 0.32, px * 0.8, { t: 'skin', c: tone(back, 0.55), r: [0.12, 0, 0] });
  if (S.moreH) S.moreH(X, c, { hl, W, D });
  const m = X.put(c, neck, 0, 0, hx); m.geometry.parameters = { width: W, height: D, depth: hl }; M.head = m;
  M.jaw = P(m, 0, -D * 0.485 + mh, hl * 0.3); const j = X.clay(), jl = hl * (S.jawL ?? 0.72); j.box(0, -mh * 0.5, -jl * 0.5, W * 0.84, mh, jl, { t, c: un, front: [S.snout?.[0] ?? 0.42, 0.4, 0.2] }); if (S.teeth) j.box(0, px * 0.6, -jl * 0.62, W * 0.5, px * 1.4, jl * 0.5, { t: 'bone', c: '#f0ece0', front: [0.7, 1, 0] }); X.put(j, M.jaw);
  // ---- fins at its sides
  if (S.pect) { M.pect = []; const [pl, pw, py] = S.pect; for (const s of [-1, 1]) { const p = P(root, s * W * 0.42, y + (py ?? -0.24) * D, -L * 0.13), k = X.clay(), a = s * 0.45; k.box(s * pl * L * 0.46, 0, pw * L * 0.4, pl * L, px * 1.5, pw * L, { t: S.finT || t, c: C(S.finC, S.backC), under: S.pectU ? C(S.pectU) : undefined, r: [0, -a, 0], back: [1, 0.6, 0] }); X.put(k, p); p.userData.s = s; M.pect.push(p); } }
  // ---- the tail: two joints, a fin or a fluke
  const T = M.tail = P(root, 0, y + D * 0.03, L * 0.37), a = X.clay(), l1 = L * 0.12, l2 = L * 0.1; a.box(0, 0, l1 * 0.5, W * 0.47, D * 0.47, l1 * 1.08, { ...lay, back: [0.62, 0.62, 0] }); X.put(a, T); const T2 = P(T, 0, 0, l1), b = X.clay(); M.tails = [T2]; b.box(0, 0, l2 * 0.42, W * 0.28, D * 0.28, l2, { ...lay, back: [0.6, 0.6, 0] });
  const fc = C(S.finC, S.backC), ft = S.finT || t, q = S.caudal * H;
  if (S.fluke) for (const s of [-1, 1]) b.box(s * q * 0.36, 0, l2 * 0.9 + q * 0.12, q * 0.8, px * 2, q * 0.42, { t: ft, c: fc, under: S.pectU ? C(S.pectU) : undefined, r: [0, -s * 0.42, 0], back: [1, 0.5, 0] }); else for (const s of [-1, 1]) b.box(0, s * q * (s > 0 && S.shark ? 0.44 : 0.3), l2 * 0.8 + q * 0.16, px * 1.6, q * (s > 0 && S.shark ? 0.95 : 0.66), q * 0.36, { t: ft, c: fc, r: [-s * 0.62, 0, 0] });
  X.put(b, T2); M.fluke = S.fluke ? T2 : null; M.swimSide = !S.fluke;
  M.tailRest = 0; M.legs = []; M.knees = []; M.legH = 0; M.bodyY = y; M.bodyH = D; M.bodyL = L;
  M.geo = { H, legH: 0, y, W, Ho: D, L, hs: D * 0.6, round: false, legT: px, coat: back, wool: false, tail: l1 + l2 };
}

// ------------------------------------------------------------------------------------------------ many legs
// legs of two pieces, arched, on the pivots the reaction tilts (they are turned back upright inside them)
export function manyLegs(X, o) {
  const { M, C } = X; M.legs = []; M.knees = [];
  const reach = o.reach, up = o.up, th = o.w;
  for (let i = 0; i < 8; i++) {
    const s = i % 2 ? 1 : -1, r = Math.floor(i / 2), z = o.z0 + r * o.dz, hip = P(M.root, s * o.x, o.y, z), un = P(hip), c = X.clay(), a = (r - 1.5) * (o.fan ?? 0.42), k = [s * reach * 0.42 * Math.cos(a), up, reach * 0.42 * Math.sin(a)], f = [s * reach * Math.cos(a), -o.y + th * 0.4, reach * Math.sin(a)];
    un.rotation.z = s * 0.9; const mid = [(k[0] + f[0]) / 2 + s * reach * 0.12, k[1] * 0.4 - o.y * 0.3, (k[2] + f[2]) / 2];
    // (the thigh; and the rest of it on a joint, to be drawn in when it is dead)
    c.limb([[0, 0, 0, th * 1.3], [...k, th * 1.05]], { t: o.t || 'chitin', c: C(o.c), each: o.each }); X.put(c, un); const kn = P(un, ...k), d = X.clay(), rel = (q) => [q[0] - k[0], q[1] - k[1], q[2] - k[2]];
    d.limb([[0, 0, 0, th * 1.05], [...rel(mid), th * 0.85], [...rel(f), th * 0.4]], { t: o.t || 'chitin', c: C(o.c), each: o.each && ((j) => o.each(j + 1)) });
    X.put(d, kn); hip.rotation.z = -s * 0.9; Object.assign(hip.userData, { y0: o.y, knee: kn, foot: f, path: [[un, [0, 0, 0], k, th * 1.3, th], [kn, [0, 0, 0], rel(mid), th, th * 0.85], [kn, rel(mid), rel(f), th * 0.85, th * 0.5]] }); M.legs.push(hip);
  }
}

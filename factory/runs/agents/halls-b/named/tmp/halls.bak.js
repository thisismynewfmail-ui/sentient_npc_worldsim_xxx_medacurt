// The halls' architecture (WP-33): over the voxel shell of every hall of a second-generation hive stands a grown one - arches of vertebrae on
// the shell's bone strips, vault shells between them, keels and looms of cable, wall relief, portals, balustrades, and each hall's own
// set piece, so that a hall is known at a glance. halls_core.js reads the voxels, finds the bays, keeps what may not be hidden or
// crossed, and piles up the geometry; this file is the hub's part (which halls are built, drawn and freed) and the halls' own dress.
// The great spaces (the Vital Column, the Throat, the stairs, the Crown ...) are dressed by halls_great.js, a table of the same kind.
//
//   * Built in slices of BUILD_MS a frame, the hall nearest the camera first; drawn only where the camera's deck, the hall's box and
//     what can be seen through its doorways say so; freed once the hive is far.
//   * Never picked, never aimed at; draws with the devices' own programs (bmat.js): no shader of its own.
//   * Fail soft: no plan, no column, a chunk not there yet, a block dug away: nothing drawn, or the hall read and dressed again.
import * as THREE from 'three';
import { APPLY, makeUniforms, makeMaterials, deviceTextures } from './bmat.js';
import { rawCol } from './biomech.js';
import { junctions } from './decks.js';
import { densePath } from './conduits.js';
import { TAU, CLS, WHY, Builder, Cells, Mask, classTable, clamp, cross, curve, hang, hiveFrame, lerp, mat, maskBody, rail, ringSec, seeded, hashKey, shapeHall, sketch, smooth } from './halls_core.js';

const BUILD_MS = 3;                                  // the most a frame spends building
const NEAR = 62, FAR = 78;                           // a hall within NEAR metres is built, one drawn beyond FAR is not
const FREE_R = 260, FREE_S = 20;                     // a hive this far for this long gives its halls back

// ================================================================================================= the words every hall is built from
// Points along an arc in a hall's section: centre (um, y0), radius R (or [across, up]), from bearing t0 to t1 (0 the low side of u, PI the high one)
const arc = (h, um, y0, R, t0, t1, n, s) => {
  const a = Array.isArray(R) ? R[0] : R, b = Array.isArray(R) ? R[1] : R, o = [];
  for (let i = 0; i <= n; i++) { const t = lerp(t0, t1, i / n); o.push(h.P(um - a * Math.cos(t), y0 + b * Math.sin(t), s)); }
  return o;
};
// a place d metres along a rail: [point, way, outward, side]
const along = (F, d) => {
  let i = 0; while (i < F.n - 2 && F.s[i + 1] < d) i++;
  const k = clamp((d - F.s[i]) / Math.max(1e-6, F.s[i + 1] - F.s[i])), m = (a, b) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)], u = (v) => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
  const T = u(m(F.T[i], F.T[i + 1])), B = u(m(F.B[i], F.B[i + 1]));
  return [m(F.P[i], F.P[i + 1]), T, cross(B, T), B];
};
const neg = (v) => [-v[0], -v[1], -v[2]];
const add3 = (p, v, k = 1) => [p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k];
// a tapering blade along points: a flat diamond of half widths w (across `side`) and k * w (thick)
function blade(b, name, pts, side, w, k = 0.4) { b.loft(name, rail(pts, side), [[k, 0], [0, 1], [-k, 0], [0, -1]], (t, i) => w[i]); }

// ---- kit parts (each made once a hall, drawn many times by one draw)
// a vertebra: a spool of a body, two side processes - broad fins swept up over the next one's root - and a crest on its back. Its frame: x across, y along
// the spine, z its back
const vertebraGeo = (r, h, lat, dor, sides, q = 1) => sketch((b, n) => {
  const H = h / 2, fine = sides > 8;
  b.loft(n, rail((fine ? [-1, -0.8, -0.35, 0.35, 0.8, 1] : [-1, -0.45, 0.45, 1]).map((k) => [0, k * H, 0]), [1, 0, 0]), ringSec(sides, 1.14), (t, i) => r * (fine ? [0.86, 1, 0.68, 0.68, 1, 0.86] : [1, 0.68, 0.68, 1])[i]);
  // a fin: rings of four across its way out: its middle, half its breadth along the spine, how far back it lies, half its thickness
  const fin = (R, put) => b.skin(n, R.length, 4, (i, j) => { const [x, y, hh, z, th] = R[i]; return put(x, y + [hh, 0, -hh, 0][j], z + [0, th, 0, -th][j]); }, { closed: true });
  if (lat > 0) for (const s of [-1, 1]) { const R = [[r * 0.45, -H * 0.15, H * 0.62, r * 0.12, r * 0.3], [r + lat * 0.5, H * 0.1, H * 0.6, r * 0.34, r * 0.2], [r + lat, H * 0.85, H * 0.3, r * 0.2, r * 0.05]]; if (s > 0) R.reverse(); fin(R, (x, y, z) => [s * x, y, z]); }
  if (dor > 0) fin([[r * 0.5, -H * 0.2, H * 0.6, 0, r * 0.26], [r + dor * 0.55, H * 0.12, H * 0.55, 0, r * 0.17], [r + dor, H * 0.8, H * 0.24, 0, r * 0.05]], (x, y, z) => [z, y, x]);
}, q);
// vertebrae laid along a rail
function spine(B, key, F, o = {}) {
  const n = Math.max(1, Math.round(F.len / o.pitch)), d = F.len / n;
  for (let i = 0; i < n; i++) {
    const t = (i + 0.5) / n; if (o.skip && o.skip(t, i)) continue;
    const [p, T, N, S] = along(F, (i + 0.5) * d), s = (typeof o.scale === 'function' ? o.scale(t) : o.scale || 1) * (1 + (B.rnd() - 0.5) * 0.07);
    B.put(key, mat(p, [S, T, N], [s, s * d / o.pitch, s]), { n: neg(N), ao: o.ao, gi: o.gi });
  }
}
// a claw ring: a collar gripping a pipe - a band and knuckles round it. Its frame: y along the pipe
const collarGeo = (r, w, n, q = 1) => sketch((b, name) => {
  b.loft(name, rail([[0, -w / 2, 0], [0, -w * 0.3, 0], [0, w * 0.3, 0], [0, w / 2, 0]], [1, 0, 0]), ringSec(q < 0.7 ? 6 : 9), (t, i) => r * [1, 1.16, 1.16, 1][i]);
  for (let k = 0; k < n; k++) { const a = k / n * TAU, c = Math.cos(a), s = Math.sin(a); blade(b, name, [[c * r * 1.05, -w * 0.62, s * r * 1.05], [c * r * 1.42, 0, s * r * 1.42], [c * r * 1.05, w * 0.62, s * r * 1.05]], [-s, 0, c], [r * 0.12, r * 0.22, r * 0.12], 0.8); }
}, q);
// a ball knuckle flattened on its joint. Its frame: z out
const knuckleGeo = (r, q = 1) => sketch((b, n) => {
  const R = [[0.02, 0.62], [0.55, 0.52], [0.92, 0.2], [1, -0.12], [0.86, -0.4]], k = q < 0.7 ? 6 : 9;
  b.skin(n, R.length, k, (i, j) => { const a = j / k * TAU; return [Math.cos(a) * R[i][0] * r, Math.sin(a) * R[i][0] * r, R[i][1] * r]; }, { closed: true });
}, q);
// a lantern's cage: a cap, six claws round a lens, a pendant. Its frame: y up, hung at the origin
const cageGeo = (q = 1) => sketch((b, n) => {
  b.loft(n, rail([[0, 0.04, 0], [0, -0.06, 0], [0, -0.16, 0], [0, -0.22, 0]], [1, 0, 0]), ringSec(8), (t, i) => [0.05, 0.13, 0.25, 0.2][i]);
  const k = q < 0.7 ? 4 : 6;
  for (let j = 0; j < k; j++) { const a = (j + 0.5) / k * TAU, c = Math.cos(a), s = Math.sin(a), P = (r, y) => [c * r, y, s * r]; blade(b, n, [P(0.2, -0.18), P(0.31, -0.42), P(0.27, -0.7), P(0.07, -0.93)], [-s, 0, c], [0.035, 0.05, 0.036, 0.012], 0.9); }
  b.loft(n, rail([[0, -0.84, 0], [0, -0.93, 0], [0, -1.12, 0]], [1, 0, 0]), ringSec(6), (t, i) => [0.06, 0.085, 0.008][i]);
}, q);

// ---- light
// a soft halo: three crossed discs of additive light (col, k strong) round p
function halo(B, p, r, col, k) {
  for (const [a, b] of [[[1, 0, 0], [0, 1, 0]], [[0, 0, 1], [0, 1, 0]], [[1, 0, 0], [0, 0, 1]]]) disc(B, 'glowSoft', p, a, b, r, r, col, k);
}
// a soft disc of light in the plane of a and b (unit vectors), ra x rb
function disc(B, name, p, a, b, ra, rb, col, k, v0 = 0, v1 = 1) {
  const pl = B.pile(name); pl.need(4, 6);
  const i0 = pl.nv, n = cross(a, b);
  for (const [s, t] of [[-1, v0 * 2 - 1], [1, v0 * 2 - 1], [1, v1 * 2 - 1], [-1, v1 * 2 - 1]]) B._v(pl, p[0] + a[0] * s * ra + b[0] * t * rb, p[1] + a[1] * s * ra + b[1] * t * rb, p[2] + a[2] * s * ra + b[2] * t * rb, n[0], n[1], n[2], s / 2 + 0.5, t / 2 + 0.5, 0, k, col);
  pl.I.set([i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3], pl.ni); pl.ni += 6;
}
// a shaft of light falling from p: crossed sheets, brightest at the top, gone after `len` metres
function shaft(B, p, r, len, col, k, n = 3) {
  for (let i = 0; i < n; i++) { const a = i / n * Math.PI + 0.4; disc(B, 'glowSoft', p, [Math.cos(a), 0, Math.sin(a)], [0, -1, 0], r, len, col, k, 0.5, 1); }
}

// ================================================================================================= the Sanguine Hall
// A nave beside a gallery: every strip a flying arch of vertebrae, springing from the gallery's edge and coming down on the east wall; the
// gallery's own arcade of columns; ducted vault shells; and over it all the manifold - a glass main along the crown, red and amber, its
// branches swinging down to the frames and the gallery like the limbs of one great tree of vessels.
function* sanguine(B, h) {
  const T = h.top, q = B.q, low = B.low, bays = h.bays, P = h.P, S = h.S, V = h.V, Y = [0, 1, 0];
  const AMB = [1, 0.52, 0.14];
  const g = gallery(h), W = g ? g.u + 1 : h.u0, E = h.u1, um = (W + E) / 2, a = (E - W) / 2, yS = T - a - 0.5;       // (the nave's faces, its middle, its springing line)
  const RI = a - 0.24;                               // the arches' centre line
  const pitch = h.pitch, s0 = bays[0].s, shift = (s) => mat([S[0] * (s - s0), 0, S[2] * (s - s0)]);
  // the lamps: the ceiling's own, dressed as lanterns hung from every second arch
  const lanterns = [];
  for (const b of bays) for (const u of [um - 3, um + 3]) if (h.cell(Math.floor(u), T, Math.floor(b.s)) === CLS.LAMP) lanterns.push([u, b.s]);
  const tL = Math.acos(3 / RI), yL = yS + RI * Math.sin(tL) - 0.42;
  for (const [u, s] of lanterns) B.lamp(P(u, yL - 0.5, s), 3.4, 0.75);
  if (g) for (const b of bays) if (b.i % 2) B.lamp(P(h.u0 + 1.2, g.y + 2.9, b.s), 2.2, 0.35);
  yield;

  // ---- the kits
  B.kit('vert', 'bone', () => vertebraGeo(0.19, 0.52, 0.27, 0.2, low ? 5 : 7));
  B.kit('small', 'bone', () => vertebraGeo(0.105, 0.3, 0.14, 0, 5));
  B.kit('collar', 'metal', () => collarGeo(1, 1.1, low ? 0 : 5, q));
  B.kit('band', 'metal', () => collarGeo(1, 1.1, 0, 0.5));
  B.kit('knuckle', 'bone', () => knuckleGeo(1, q));
  B.kit('cage', 'metal', () => cageGeo(q));

  // ---- the flying arches
  const nA = B.n(26, 14), rib = (s) => rail([P(W + 0.16, yS - 0.75, s), P(W + 0.2, yS - 0.4, s), ...arc(h, um, yS, RI, 0, Math.PI, nA, s), P(E - 0.2, yS - 0.5, s), P(E - 0.15, yS - 1, s)], S);
  const arches = [];
  for (const b of bays) {
    const F = rib(b.s), n = 24; let hit = 0;
    for (let i = 0; i <= n; i++) { const [p, , N] = along(F, i / n * F.len), w = B.mask.hit(...add3(p, N, -0.2)); if (w && w !== WHY.RUN) hit++; }
    if (hit <= 2) arches.push(b);
  }
  yield;
  for (const b of arches) {
    spine(B, 'vert', rib(b.s), { pitch: low ? 0.9 : 0.52, scale: (t) => (low ? 1.5 : 1.06) * (0.86 + 0.42 * Math.pow(Math.abs(2 * t - 1), 1.6)) });
    yield;
  }
  const R = a + 0.28, tW = g ? Math.asin(clamp((g.y + 3.35 - yS) / R)) : 0.1, tE = Math.PI - Math.acos(clamp((a - 0.05) / R)), wide = [1.12, 0.5];       // (the vault's radius, where it starts and ends)
  // a dark plate behind the spine and cables along its flanks, by arcs of the same circle: a pipe on its way through takes one out, not the arch
  const nS = low ? 6 : 9, dT = Math.PI / nS, C0 = P(um, yS, 0);
  const seg = (fn) => () => sketch((b, n) => fn(b, n, (R, z, k) => { const t = -dT / 2 + dT * k; return [R * Math.sin(t), R * Math.cos(t), z]; }), q);
  B.kit('plate', 'chitin', seg((b, n, at) => {
    const X = [[0.1, -1], [-0.35, -0.8], [-0.05, -0.55], [-0.5, -0.3], [-0.5, 0.3], [-0.05, 0.55], [-0.35, 0.8], [0.1, 1]];
    b.skin(n, 4, X.length, (i, j) => at(RI + 0.24 + X[j][0] * 0.2, X[j][1] * 0.62, i / 3), { flip: true });
  }));
  B.kit('flank', 'sinew', seg((b, n, at) => { for (const d of [-0.4, 0.4]) b.loft(n, rail([0, 1, 2, 3].map((i) => at(RI + 0.06, d, i / 3)), [0, 0, 1]), ringSec(low ? 4 : 6), 0.075); }));
  for (const b of arches) {
    for (let k = 0; k < nS; k++) {
      const t = Math.PI / 2 - (k + 0.5) * dT, X = [V[0] * Math.cos(t), Math.sin(-t), V[2] * Math.cos(t)], N = [V[0] * Math.sin(t), Math.cos(t), V[2] * Math.sin(t)];
      const m = mat([C0[0] + S[0] * b.s, C0[1], C0[2] + S[2] * b.s], [X, N, S]), o = { n: neg(N), gi: 0.35 };
      if (Math.PI / 2 - t > tW - dT * 0.7) B.put('plate', m, o);
      B.put('flank', m, o);
    }
    yield;
  }
  // ---- the vault between: ducts laid along the nave, swelling between the arches; amber light in the seams
  const duct = []; { let t = tW, k = 0; while (t < tE - 0.05) { const w = wide[k % 2] / R; duct.push([t, Math.min(tE, t + w), k % 2]); t += w; k++; } }
  const nz = low ? 3 : 5;
  yield* B.module('shell', bays.slice(0, -1).map((b) => shift(b.s)), function* () {
    const PR = low ? [0, 0.5, 1] : [0, 0.14, 0.5, 0.86, 1];
    for (let k = 0; k < duct.length; k++) {
      const [ta, tb, small] = duct[k];
      B.skin(small ? 'chitin' : 'flesh', nz, PR.length + 2, (i, j) => {
        const z = i / (nz - 1), sw = 0.72 + 0.28 * Math.sin(z * Math.PI), jj = j - 1, e = j === 0 || j === PR.length + 1;
        const v = e ? (j ? 1 : 0) : PR[jj] * 0.94 + 0.03, t = lerp(ta, tb, v), up = Math.sqrt(Math.max(0, 1 - (2 * v - 1) ** 2));
        const r = R + 0.12 - (e ? 0 : (small ? 0.18 : 0.4) * up * sw), u = um - r * Math.cos(t);
        return [...P(Math.min(u, E + 0.05), yS + r * Math.sin(t), s0 + 0.3 + (pitch - 0.6) * z), e ? 0.25 : 0.55 + 0.45 * up];
      }, { gi: small ? 0.5 : 0.25 });
      if (k % 3 === 2) yield;
    }
  });
  // ---- purlins: looms slung from arch to arch, the long lines of the nave
  yield* B.module('loom', arches.slice(0, -1).filter((b, i) => arches[i + 1].s - b.s < pitch * 1.5).map((b) => shift(b.s)), function* () {
    for (const t of [0.62, 1.12, Math.PI - 1.12, Math.PI - 0.62]) for (let k = 0; k < (low ? 1 : 3); k++) {
      const r = RI - 0.3 - 0.05 * k, tk = t + (k - 1) * 0.035, u = um - r * Math.cos(tk), y = yS + r * Math.sin(tk);
      B.rope('sinew', hang(P(u, y, s0), P(u, y, s0 + pitch), 0.09 + 0.06 * k, B.n(6, 3)), [0.055, 0.035, 0.045][k], { radial: 5 });
    }
    yield;
  });
  // ---- the manifold: a glass main under the crown, hung from every arch; a branch to every frame and one to every pier
  const yM = yS + RI - 0.72, ends = [h.s0 + 0.1, h.s1 - 0.1];
  const main = []; for (let i = 0, n = Math.round((ends[1] - ends[0]) / 1.5); i <= n; i++) main.push(P(um, yM, lerp(ends[0], ends[1], i / n)));
  B.rope('fluid:red', main, 0.2, { radial: B.n(8, 5), k: 0 }); yield;
  B.rope('glass', main, 0.29, { radial: B.n(10, 6) }); yield;
  for (const d of [-0.42, 0.42]) { B.rope('fluid:amber', main.map((p) => add3(add3(p, V, d), Y, 0.2)), 0.085, { radial: B.n(6, 4) }); yield; }
  for (const b of arches) {
    const p = P(um, yM, b.s);
    B.put('collar', mat(p, [V, S, [0, -1, 0]], [0.3, 0.3, 0.3]), {}); B.put('collar', mat(P(um, yM, b.s + pitch / 2), [V, S, [0, -1, 0]], [0.3, 0.24, 0.3]), {});
    for (const d of [-0.42, 0.42]) B.put('band', mat(P(um + d, yM + 0.2, b.s), [V, S, [0, -1, 0]], [0.1, 0.2, 0.1]), {});
    // the claw it hangs in: two tendons from the arch
    for (const d of [-1, 1]) B.rope('bone', [P(um + d * 0.62, yS + RI - 0.16, b.s), P(um + d * 0.52, yM + 0.24, b.s), P(um + d * 0.3, yM - 0.06, b.s), P(um + d * 0.06, yM - 0.36, b.s)], (t) => 0.075 * (1 - 0.55 * t), { radial: 5 });
    B.put('knuckle', mat(P(um, yM - 0.38, b.s), [V, S, [0, -1, 0]], 0.12), { n: [0, -1, 0] });
    yield;
  }
  // the branches
  let n = 0;
  for (const d of B.devs('frame')) {
    const [u, , s] = h.U([d[0] + 0.5, 0, d[2] + 0.5]), yT = d[1] + 4.06, name = n++ % 3 === 2 ? 'fluid:amber' : 'fluid:red';
    const c = curve([P(um + 0.1, yM, s - 0.7), P(um + 0.55, yM - 0.12, s - 0.4), P(um + 1.7, yM - 0.75, s - 0.12), P(lerp(um, u, 0.86), lerp(yM, yT, 0.5), s), P(u, yT + 0.5, s), P(u, yT, s)], B.n(16, 8));
    if (B.rope(name, c, (t) => 0.115 - 0.035 * t, { radial: B.n(6, 4) })) {
      const F = rail(c);
      for (const k of [0.06, 0.5, 0.94]) { const [p, t, N, D] = along(F, F.len * k); B.put('band', mat(p, [D, t, N], [0.14, 0.14, 0.14]), {}); }
    }
    // its twin to the gallery's pier
    if (g) {
      const c2 = curve([P(um - 0.1, yM, s - 0.7), P(um - 0.55, yM - 0.12, s - 0.4), P(um - 1.9, yM - 0.7, s), P(W + 1.2, lerp(yM, g.y, 0.5), s + 0.3), P(W + 0.34, g.y + 0.6, s + 0.6), P(W + 0.2, g.y - 0.5, s + 0.7)], B.n(16, 8));
      if (B.rope(name === 'fluid:red' ? 'fluid:amber' : 'fluid:red', c2, (t) => 0.1 - 0.03 * t, { radial: B.n(6, 4) })) {
        const F = rail(c2);
        for (const k of [0.06, 0.5, 0.96]) { const [p, t, N, D] = along(F, F.len * k); B.put('band', mat(p, [D, t, N], [0.125, 0.14, 0.125]), {}); }
      }
    }
    yield;
  }
  // ---- the lanterns
  for (const [u, s] of lanterns) {
    const p = P(u, yL, s);
    if (!B.put('cage', mat(p), { ao: 1 })) continue;
    const L = rail([P(u, yL - 0.24, s), P(u, yL - 0.4, s), P(u, yL - 0.66, s), P(u, yL - 0.82, s)], V);
    B.rope('metal', [P(u, yL + 0.5, s), P(u, yL, s)], 0.045, { radial: 5 });
    B.loft('resin', L, ringSec(6), (t, i) => [0.13, 0.19, 0.18, 0.09][i], { cap: 3 });
    B.loft('glow', L, ringSec(6), (t, i) => [0.135, 0.195, 0.185, 0.095][i], { cap: 3, gi: 0.75, col: AMB });
    halo(B, P(u, yL - 0.52, s), 1.15, AMB, 0.32);
    if (!low) shaft(B, P(u, yL - 0.7, s), 1.5, 5.2, AMB, 0.1);
    yield;
  }
  // ---- the gallery: an arcade of columns on its edge, ribs to the west wall, corbels under its floor; then the walls
  if (g) yield* arcade(B, h, g, { shift, W, s0 });
  for (const e of [0, 1]) yield* rose(B, h, e, um, yM);
  for (const d of h.doors) yield* portal(B, h, d, { col: AMB });
  yield* wallRelief(B, h, { shift, s0, levels: g ? [[0, 0], [1, 0], [0, g.y - h.feet]] : [[0, 0], [1, 0]] });
}
// the gallery's edge: the longest line of rail cells at one height along the hall: { u (the rail's cell), y (its floor) } or null
function gallery(h) {
  let best = null, m = 0;
  for (let u = h.u0 + 2; u < h.u1 - 2; u++) for (let y = h.feet + 3; y < h.top - 2; y++) {
    let n = 0; for (let s = h.s0; s < h.s1; s++) if (h.cell(u, y, s) === CLS.BARS && h.isSolid(u, y - 1, s)) n++;
    if (n > m) { m = n; best = { u, y }; }
  }
  return m > h.len * 0.5 ? best : null;
}
function* arcade(B, h, g, o) {
  const { P, S, V } = h, low = B.low, { W, s0, shift } = o, Y = g.y, c = g.u + 0.52, pitch = h.pitch, yC = Y + 2.45, T0 = h.ceil(h.u0 + 0.5), T1 = h.ceil(g.u - 1);
  const bays = h.bays, col = (s) => rail([P(c, Y, s), P(c, Y + 0.9, s), P(c, Y + 1.7, s), P(c, yC, s)], S);
  for (const b of bays) { spine(B, 'vert', col(b.s), { pitch: low ? 0.62 : 0.4, scale: (t) => 0.8 + 0.22 * Math.abs(2 * t - 1) }); yield; }
  yield* B.module('pier', bays.map((b) => shift(b.s)), function* () {
    // the foot on the floor's edge, the flat capital, the rib over the gallery, the bracket under it
    B.loft('bone', rail([P(c, Y + 0.01, s0), P(c, Y + 0.16, s0), P(c, Y + 0.24, s0), P(c, Y + 0.42, s0)], S), ringSec(8, 1.15, TAU / 16), (t, i) => [0.36, 0.34, 0.24, 0.18][i], { cap: 2 });
    B.loft('bone', rail([P(c, yC - 0.36, s0), P(c, yC - 0.14, s0), P(c, yC - 0.02, s0), P(c, yC + 0.12, s0), P(c, yC + 0.13, s0)], S), ringSec(8, 1.3, TAU / 16), (t, i) => [0.17, 0.26, 0.4, 0.44, 0.1][i], { cap: 1 });
    yield;
    const RIB = [[1, -0.55, 0.4], [0.35, -1, 0.75], [-0.25, -0.8, 0.8], [-0.4, -0.42, 0.45], [-1, -0.2], [-1, 0.2], [-0.4, 0.42, 0.45], [-0.25, 0.8, 0.8], [0.35, 1, 0.75], [1, 0.55, 0.4]];
    const r = rail(curve([P(h.u0 + 0.13, Y + 2.0, s0), P(h.u0 + 0.13, Y + 2.85, s0), P(h.u0 + 0.75, Y + 3.62, s0), P(h.u0 + 1.9, T1 - 0.5, s0), P(lerp(h.u0, c, 0.66), T1 - 0.36, s0), P(c - 0.35, T1 - 0.62, s0), P(c, yC + 0.2, s0)], B.n(16, 9)), S);
    B.loft('bone', r, RIB, (t, i) => { const k = 0.62 + 0.38 * smooth(0.1, 0.32, t), u = i % 2 ? 1 : 0.9; return [0.19 * k * u, (0.24 + 0.12 * Math.abs(2 * t - 1)) * u]; }, {});
    yield;
    // the bracket under the gallery's floor, and the ducts that run through it
    const k = rail(curve([P(h.u0 + 0.13, Y - 2.75, s0), P(h.u0 + 0.13, Y - 2.1, s0), P(h.u0 + 0.7, Y - 1.62, s0), P(h.u0 + 1.7, Y - 1.36, s0), P(lerp(h.u0, W, 0.7), Y - 1.3, s0), P(W + 0.1, Y - 1.16, s0)], B.n(14, 8)), S);
    B.loft('bone', k, RIB, (t, i) => { const q = 0.62 + 0.38 * smooth(0.12, 0.3, t) - 0.3 * smooth(0.75, 1, t), u = i % 2 ? 1 : 0.88; return [0.2 * q * u, 0.3 * q * u]; }, {});
    yield;
  });
  yield* B.module('soffit', bays.slice(0, -1).map((b) => shift(b.s)), function* () {
    for (const [u, r, name] of [[0.9, 0.16, 'flesh'], [1.35, 0.09, 'chitin'], [2.3, 0.2, 'flesh'], [2.8, 0.09, 'chitin'], [3.7, 0.16, 'flesh'], [4.15, 0.07, 'chitin']]) {
      B.loft(name, rail([0, 0.18, 0.5, 0.82, 1].map((t) => P(h.u0 + u, Y - 1.02 - r * 0.6, s0 + pitch * t)), V), ringSec(B.n(8, 5)), (t, i) => r * [0.8, 0.97, 1.1, 0.97, 0.8][i], { gi: 0.3 });
    }
    yield;
  });
  // the arches between the columns, a beam over them, the spine along the floor's edge, the handrail
  yield* B.module('arcade', bays.slice(0, -1).map((b) => shift(b.s)), function* () {
    const n = B.n(12, 6), A = []; for (let i = 0; i <= n; i++) { const t = i / n, x = 2 * t - 1; A.push(P(c, yC + 0.1 + 0.62 * Math.pow(1 - Math.pow(Math.abs(x), 1.9), 0.6), s0 + 0.12 + (pitch - 0.24) * t)); }
    B.loft('bone', rail(A, neg(V)), [[1, 0, 0.6], [0.2, 0.9], [-0.9, 0.35], [-0.9, -0.35], [0.2, -0.9]], (t) => 0.14 + 0.06 * Math.abs(2 * t - 1), {});
    yield;
    const beam = []; for (let i = 0; i <= 4; i++) beam.push(P(W + 0.12, Y + 3.36, s0 + pitch * i / 4));
    B.loft('chitin', rail(beam, V), ringSec(B.n(9, 6)), (t) => 0.27 + 0.05 * Math.cos(t * TAU), { gi: 0.4 });
    B.rope('sinew', hang(P(W + 0.34, Y + 3.02, s0), P(W + 0.34, Y + 3.02, s0 + pitch), 0.12, B.n(6, 3)), 0.05, { radial: 5 });
    yield;
    B.loft('bone', rail([P(c, Y + 2.06, s0), P(c, Y + 2.12, s0 + pitch * 0.5), P(c, Y + 2.06, s0 + pitch)], V), ringSec(B.n(7, 5), 0.8), (t) => 0.075 + 0.03 * Math.abs(2 * t - 1), {});
    yield;
  });
  const edge = rail([P(W + 0.16, Y - 0.42, h.s0 + 0.2), P(W + 0.16, Y - 0.42, h.s1 - 0.2)], neg(V));
  B.loft('chitin', rail([P(W + 0.02, Y - 0.45, h.s0 + 0.05), P(W + 0.02, Y - 0.45, h.sm), P(W + 0.02, Y - 0.45, h.s1 - 0.05)], V), ringSec(8, 1), 0.36, { gi: 0.3, force: true });
  yield;
  spine(B, 'vert', edge, { pitch: low ? 1.2 : 0.62, scale: 0.92 });
  yield;
}
// the place across the hall from place m of a module drawn against its low wall: the same piece turned half round
const across = (h, s0, s) => { const C = h.P(h.um, 0, s0), E = h.P(h.um, 0, s); return new THREE.Matrix4().set(-1, 0, 0, C[0] + E[0], 0, 1, 0, 0, 0, 0, -1, C[2] + E[2], 0, 0, 0, 1); };
// the relief of the side walls between the strips, all of it within the skin of the wall no body can enter: a pilaster on every strip, and between two
// of them, turn about, a fan of ribs on a flat spine and a rank of pipes in their clamps; a skirting of ducts under both
function* wallRelief(B, h, o) {
  const { P, S, V } = h, { s0, shift } = o, low = B.low, f = h.feet, H = o.H || 2.9, pitch = h.pitch, bays = h.bays, D = 0.27, top = f + H + (o.over || 0.6);
  const at = (k, y, s) => P(h.u0 + k, y, s), key = o.key || '', levels = o.levels || [[0, 0], [1, 0]];                 // [the wall (0 the low one of u), how far up]
  const up = (m, y) => { m.elements[13] += y; return m; };
  const pl = (b) => levels.map(([d, y]) => up(d ? across(h, s0, b.s) : shift(b.s), y)), pm = (b) => levels.map(([d, y]) => up(d ? across(h, s0 + pitch / 2, b.s + pitch / 2) : shift(b.s), y));
  yield* B.module('pil' + key, bays.flatMap(pl), function* () {
    const Yk = [0.02, 0.32, 0.46, 0.62, H * 0.5, H - 0.25, H - 0.05, H + 0.2, top - f], K = [1, 1, 0.74, 0.62, 0.55, 0.62, 0.95, 1, 0.7];
    const X = [[-0.47, 0], [-0.45, 0.5], [-0.33, 0.78], [-0.24, 0.36], [-0.13, 0.98], [0, 0.7], [0.13, 0.98], [0.24, 0.36], [0.33, 0.78], [0.45, 0.5], [0.47, 0]];
    B.skin('bone', Yk.length, X.length, (i, j) => [...at(Math.max(0.004, X[j][1] * D * K[i]), f + Yk[i], s0 + X[j][0]), j === 3 || j === 7 ? 0.35 : j === 5 ? 0.7 : 1], { flip: true });
    yield;
  });
  const w = pitch / 2 - 0.5, m = s0 + pitch / 2, between = bays.slice(0, -1).filter((b, i) => bays[i + 1].s - b.s < pitch * 1.4);
  const skirt = () => { for (const [y, r, name] of [[f + 0.16, 0.15, 'chitin'], [f + 0.44, 0.07, 'metal']]) B.loft(name, rail([at(r * 0.88, y, s0 + 0.42), at(r * 0.88, y, s0 + pitch - 0.42)], V), ringSec(B.n(8, 5)), r, {}); };
  yield* B.module('ribs' + key, between.filter((b) => b.i % 2 === 0).flatMap(pm), function* () {
    skirt();
    const sp = [0.62, 1.2, 1.9, 2.6, H + 0.1, top - f - 0.05].map((y) => at(0.1, f + y, m));
    B.loft('bone', rail(sp, S), [[-1, 0], [-0.5, 0.75, 0.9], [0.6, 1, 0.5], [0.6, -1, 0.5], [-0.5, -0.75, 0.9]], (t, i) => 0.14 + 0.02 * (i % 2), {});
    yield;
    const n = low ? 4 : 8;
    for (let i = 0; i < n; i++) {
      const y = lerp(f + 0.95, top - 0.1, i / (n - 1)), r = 0.062 - 0.012 * (i % 2);
      for (const e of [-1, 1]) B.loft('bone', rail([at(0.12, y + 0.06, m + e * 0.08), at(0.215, y + 0.05, m + e * w * 0.4), at(0.17, y - 0.1, m + e * w * 0.78), at(0.05, y - 0.27, m + e * w)], Y3), [[0, -1, 0.6], [-1, 0], [0, 1], [1, 0, 0.5]], (t) => [r * (0.75 - 0.3 * t), r * (1.25 - 0.55 * t)], {});
      if (i % 2) yield;
    }
    for (const e of [-1, 1]) B.loft('flesh', rail([at(0.05, f + 0.56, m + e * w * 0.55), at(0.05, (f + top) / 2, m + e * w * 0.55), at(0.05, top - 0.1, m + e * w * 0.55)], S), ringSec(B.n(8, 5), 2.6), (t) => 0.11, { ao: 0.75 });
    yield;
  });
  yield* B.module('pipes' + key, between.filter((b) => b.i % 2 === 1).flatMap(pm), function* () {
    skirt();
    const R = [0.075, 0.11, 0.05, 0.12, 0.05, 0.11, 0.075], tot = R.reduce((a, b) => a + 2 * b + 0.02, 0), k = (2 * w + 0.02) / tot; let x = -w;
    for (let i = 0; i < R.length; i++) {
      const r = R[i] * k, s = m + x + r; x += 2 * r + 0.02 * k;
      if (low && i % 2 === 0) continue;
      B.loft(i % 2 ? 'chitin' : 'sinew', rail([at(Math.min(0.13, r), f + 0.52, s), at(Math.min(0.14, r * 1.05), f + H * 0.5, s), at(Math.min(0.13, r), top - 0.12 * Math.abs(i - 3), s)], S), ringSec(B.n(i % 2 ? 8 : 6, 4)), Math.min(r, 0.135), { gi: 0.35, cap: 2 });
      if (i === 3) yield;
    }
    for (const y of [0.9, H * 0.55, H - 0.1]) B.loft('bone', rail([at(0.02, f + y - 0.05, m - w - 0.02), at(0.24, f + y, m - w * 0.6), at(0.265, f + y + 0.02, m), at(0.24, f + y, m + w * 0.6), at(0.02, f + y - 0.05, m + w + 0.02)], Y3), [[0, -1, 0.6], [-1, 0], [0, 1], [1, 0, 0.5]], [0.028, 0.075], {});
    yield;
  });
}
const Y3 = [0, 1, 0];
// a doorway's portal, seen from inside the hall: jambs of small vertebrae beside the opening (in the wall's skin), a lintel over it, a pointed arch above
// where there is room, a lens of the hall's light in its keystone
function* portal(B, h, d, o = {}) {
  if (d.side === 'o' && !d.flat) return;
  const { R } = d, D = neg(d.O), w = d.w / 2, at = (r, y, k) => [d.at[0] + R[0] * r + D[0] * k, d.y0 + y, d.at[2] + R[2] * r + D[2] * k], low = B.low, col = o.col || B.glow;
  const under = B.above(at(0, 1, 0.5)), H = Math.min(d.y1, under - 0.62) - d.y0, room = Math.max(0, under - (d.y0 + H)), rise = clamp(Math.min(room - 0.75, w * 0.75 + 0.5), 0, 2.6), j = w + 0.36, yA = H + 0.42;
  // (an opening at the hall's own corner has no wall for a jamb to stand on)
  for (const e of [-1, 1]) { const p = at(e * j, 1.2, 0.1), b = at(e * j, 1.2, -0.4); if (!h.cells.solidAt(...b) || B.mask.hit(...p)) return; }
  for (const e of [-1, 1]) {
    spine(B, 'small', rail([at(e * j, 0.34, 0.09), at(e * j, H * 0.5, 0.09), at(e * j, H + 0.16, 0.09)], neg(R)), { pitch: low ? 0.58 : 0.3, scale: 1 });
    B.loft('bone', rail([at(e * j, 0.01, 0.1), at(e * j, 0.18, 0.1), at(e * j, 0.24, 0.1), at(e * j, 0.36, 0.1)], neg(R)), ringSec(8, 1.5), (t, i) => [0.17, 0.165, 0.12, 0.1][i], { cap: 2 });
    B.loft('sinew', rail([at(e * (j + 0.36), 0.02, 0.06), at(e * (j + 0.36), H, 0.06), at(e * (j + 0.3), H + 0.3, 0.12)], neg(R)), ringSec(B.n(6, 4)), 0.06, {});
    yield;
  }
  // the lintel: a keeled beam, its ends curling down on the jambs
  B.loft('bone', rail([at(-j - 0.3, H + 0.04, 0.1), at(-j, H + 0.2, 0.18), at(-w * 0.5, H + 0.25, 0.27), at(0, H + 0.28, 0.32), at(w * 0.5, H + 0.25, 0.27), at(j, H + 0.2, 0.18), at(j + 0.3, H + 0.04, 0.1)], Y3), [[0, -1, 0.7], [-0.8, -0.5], [-1, 0.1], [-0.5, 0.35, 0.5], [-0.75, 0.75], [0, 1], [1, 0.8, 0.5], [1, -0.8, 0.5]], (t) => { const k = Math.sin(Math.PI * clamp(t, 0.04, 0.96)); return [0.13 + 0.09 * k, 0.12 + 0.08 * k]; }, {});
  yield;
  if (rise > 0.5) {
    const F = [-1, 1].map((e) => { const p = []; for (let i = 0; i <= 8; i++) { const t = i / 8, a = t * Math.PI / 2; p.push(at(e * (j - 0.02) * (1 - Math.sin(a) * 0.35 - 0.65 * t), yA + rise * (0.55 * Math.sin(a) + 0.45 * t), 0.14 + 0.14 * t)); } return p; });
    for (const e of [0, 1]) {
      spine(B, 'small', rail(F[e], neg(D).map((v) => v * (e ? 1 : -1))), { pitch: low ? 0.56 : 0.3, scale: (t) => 1.12 - 0.2 * t });
      B.loft('chitin', rail(F[e].map((p) => add3(add3(p, D, -0.12), Y3, 0.16)), D), ringSec(B.n(6, 4), 1.5), 0.1, { gi: 0.4 });
      yield;
    }
    // the fan behind it: flutes from the keystone's foot out to the arch
    const n = low ? 5 : 9, K = at(0, H + 0.42, 0.1);
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, q = F[t < 0.5 ? 0 : 1], k = t < 0.5 ? t * 2 : (1 - t) * 2, p = q[Math.round(k * 8)]; B.loft(i % 2 ? 'flesh' : 'chitin', rail([K, add3([lerp(K[0], p[0], 0.55), lerp(K[1], p[1], 0.55), lerp(K[2], p[2], 0.55)], D, 0.04), add3(p, D, -0.1)], D), ringSec(5, 1.2), (u) => 0.03 + 0.1 * u, { gi: 0.3 }); }
    yield;
    B.put('knuckle', mat(at(0, yA + rise + 0.02, 0.34), [neg(R), Y3, D].map((v, i) => (i === 0 ? R : v)), 0.24), { n: D });
  }
  // the lens: what a passer-by steers for
  const L = at(0, H + 0.3, 0.56);
  B.put('knuckle', mat(add3(L, D, -0.14), [R, Y3, D], [0.24, 0.2, 0.2]), { n: D });
  B.loft('glow', rail([add3(L, D, -0.02), add3(L, D, 0.05)], R), ringSec(6), (t) => 0.1 - 0.04 * t, { cap: 2, gi: 0.8, col });
  halo(B, L, 0.55, col, 0.3);
  yield;
}
// where the hall's main meets an end wall: the crown of the tree of vessels - a ring boss, and from it pipes falling to either side in ranks, like an organ's
function* rose(B, h, end, u, y, o = {}) {
  const e = end ? -1 : 1, sW = end ? h.s1 : h.s0, { P, V, S } = h, low = B.low, at = (du, yy, k) => P(u + du, yy, sW + e * k), f = h.feet, D = [S[0] * e, 0, S[2] * e], n = low ? 5 : 9;
  // the boss: rings within rings
  for (const [r, t, k, name] of [[0.62, 0.13, 0.22, 'bone'], [0.98, 0.09, 0.14, 'chitin'], [1.34, 0.12, 0.12, 'bone']]) {
    const c = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * TAU; c.push(at(Math.cos(a) * r, y + Math.sin(a) * r, k)); }
    B.loft(name, rail(c, D), ringSec(B.n(6, 4)), (q, i) => t * (1 + 0.16 * Math.cos(i * Math.PI)), { gi: 0.4 });
    yield;
  }
  const over = (du) => { let yy = f + 0.55; for (const d of h.doors) if (d.side === (end ? 's1' : 's0') && Math.abs(u + du - (d.a0 + d.a1) / 2) < d.w / 2 + 0.95) yy = Math.max(yy, d.y1 + 0.5 + (Math.abs(u + du - (d.a0 + d.a1) / 2) < d.w / 2 ? 1.4 : 0.8)); return yy; };
  for (const s of [-1, 1]) for (let i = 0; i < n; i++) {
    const r0 = 1.34, w = 0.85 + i * 0.52, a = -0.9 + i * 0.24, du = s * w; if (u + du < h.u0 + 0.35 || u + du > h.u1 - 0.35) continue;
    const y1 = Math.max(over(du), B.floorAt(at(du, y - 1, 0.6)) + 0.55), yb = Math.min(y - 0.2 + Math.sin(a) * 1.1, h.ceil(u + du) - 0.45), k = 0.13 + 0.05 * (i % 2);
    if (yb - y1 < 0.8) continue;
    const c = curve([at(s * Math.cos(a) * r0 * 0.95, y + Math.sin(a) * r0 * 0.95, k), at(s * (Math.cos(a) * r0 + w) * 0.5, lerp(y + Math.sin(a) * r0, yb, 0.75) + 0.12, k + 0.05), at(du * 0.97, yb - 0.35, k), at(du, yb - 1.1, k), at(du, y1, k)], B.n(14, 8));
    const name = i % 3 === 0 ? 'fluid:red' : i % 3 === 1 ? 'chitin' : 'fluid:amber', r = i % 3 === 0 ? 0.085 : i % 3 === 1 ? 0.115 : 0.055;
    B.rope(name, c, r, { radial: B.n(6, 4), side: D, gi: 0.35 });
    for (const y2 of [lerp(y1, yb, 0.02), lerp(y1, yb, 0.4), lerp(y1, yb, 0.72)]) if (y2 < yb - 0.9) B.put('band', mat(at(du, y2, k), [V, Y3, S], [r * 1.12, r * 1.2, r * 1.12]), { n: D });
    if (i % 2) yield;
  }
  yield;
}

// ================================================================================================= which hall wears what
// by hall id (or its beginning, with *); halls_great.js brings the great spaces' own
const DRESS = { sanguine };
const LOOK = {                                       // a hall's glow (its seams and rims): [r, g, b]
  sanguine: [1, 0.24, 0.1],
};
const FLUID = {
  red: { c: [[0.62, 0.02, 0.05], [0.95, 0.16, 0.08], [1, 0.6, 0.45]], i: 1.0, flow: 0.045, a: 0.92 },
  amber: { c: [[0.9, 0.42, 0.06], [1, 0.7, 0.25], [1, 0.9, 0.6]], i: 0.8, flow: 0.03, a: 0.9 },
};
let GREAT = null, greatAsked = false;
function great(done) {
  if (greatAsked) return;
  greatAsked = true;
  import('./halls_great.js').then((m) => { GREAT = m && m.GREAT ? m.GREAT : null; done(); }, () => {});
}
function dressOf(id) {
  for (const T of [DRESS, GREAT]) {
    if (!T) continue;
    if (Object.prototype.hasOwnProperty.call(T, id)) return T[id];
    for (const k in T) if (k.endsWith('*') && id.startsWith(k.slice(0, -1))) return T[k];
  }
  return null;
}

// how far a run's pipe keeps everything else away from its middle line (its drawn radius, its collars, a capsule's car on the line)
const RUN_R = { trachea: 1.35, nerve: 0.62, heat: 0.3, shaft: 0.28, sap: 0.24, haem: 0.22, water: 0.22, plasma: 0.17, power: 0.17, ichor: 0.16, speak: 0.12, optic: 0.12 };
// the devices' keep-outs in their kinds' own frames (forward -z, the anchor cell's floor centre), as the hive's plan books them: a kind laid out in several
// ways lists them all, and the one its own blocks fill is taken
const HULL = {
  arbour: [[-1.5, 0, -2.5, 1.5, 4, 0.5]], bellows: [[-0.5, 0, -1.5, 0.5, 3, 0.5]], bloom: [[-0.5, 0, -0.5, 0.5, 4, 1.5]],
  carillon: [[-1.5, 4, -1.5, 1.5, 8, 1.5]], carousel: [[-4.5, 0, -4.5, 4.5, 9, 4.5]],
  censer: [[2.5, 5, -3.5, 5.5, 8, -0.5], [-9.5, 5, -3.5, -6.5, 8, -0.5], [-2.5, 2, -6.5, 0.5, 5, -3.5]], cocoon: [[-0.5, 1, -0.5, 0.5, 3, 0.5]],
  consoler: [[-1.5, 0, -1.5, 0.5, 3, 0.5], [-0.5, 0, -0.5, 0.5, 3, 0.5], [-0.5, 0, -1.5, 1.5, 3, 0.5]], drover: [[-3.5, 5, -10.5, 4.5, 9, -2.5]],
  dynamo: [[-3.5, -3, -3.5, 3.5, 4, 3.5]], frame: [[-0.5, 1, -0.5, 0.5, 4, 0.5]], galley: [[-4.5, 0, -2.5, 0.5, 4, 11.5], [-4.5, 0, -2.5, 0.5, 4, 9.5]],
  galvanic: [[-15.5, 0, -1.5, 1.5, 3, 0.5], [-1.5, 0, -1.5, 15.5, 3, 0.5]], ganglion: [[-0.5, 0, -0.5, 0.5, 3, 0.5]],
  ignition: [[-1.5, 0, -5.5, 5.5, 9, 1.5], [-5.5, 0, -9.5, 5.5, 9, 1.5]], inmost: [[-4.5, -6, -9.5, 3.5, 4, -1.5]],
  lattice: [[-3.5, 2, -6.5, 2.5, 5, -0.5]], lavage: [[-1.5, 0, -19.5, 1.5, 6, -0.5], [-1.5, 0, -7.5, 1.5, 4, -0.5]],
  lexicon: [[-0.5, 0, -1.5, 0.5, 5, 1.5]], loom: [[-0.5, 1, -1.5, 0.5, 3, -0.5]],
  lung: [[-1.5, 2, -11.5, 8.5, 10, -1.5], [-2.5, 2, -9.5, 7.5, 10, 0.5]], mimic: [[-0.5, 0, -2.5, 0.5, 3, 0.5]],
  mindseye: [[-1.5, 0, -2.5, 1.5, 4, -0.5]], mirrorhands: [[-1.5, 1, -1.5, 1.5, 3, -0.5]], murmur: [[-1.5, 0, -1.5, 0.5, 3, 0.5]],
  orchard: [[-2.5, 0, -5.5, 4.5, 5, 1.5]], orrery: [[-1.5, 1, -1.5, 1.5, 4, 2.5]], palate: [[-0.5, 0, -0.5, 0.5, 3, 0.5]],
  shelfward: [[-8.5, 0, -0.5, 10.5, 2, 1.5], [-10.5, 0, -0.5, 8.5, 2, 1.5]], skinvat: [[-1.5, 0, -1.5, 1.5, 4, 1.5]],
  somnarium: [[-6.5, 0, -1.5, 0.5, 4, 0.5]], spinneret: [[-1.5, 1, -0.5, 1.5, 4, 0.5]], stepmill: [[-2.5, 0, -7.5, 2.5, 4, 1.5]],
  tally: [[-1.5, 0, -1.5, 1.5, 8, 1.5]], thorn: [[-2.5, 3, -1.5, 2.5, 7, 2.5]],
  throatway: [[-0.5, 0, -0.5, 0.5, 3, 0.5], [-1.5, 0, -0.5, 0.5, 3, 1.5], [-0.5, 0, -0.5, 1.5, 4, 1.5]], vigil: [[-0.5, 0, -0.5, 0.5, 3, 0.5]],
  yoke: [[-6.5, 0, -1.5, 6.5, 4, 1.5]],
};

// of a kind's ways to lie, the one holding the most of its blocks (the smallest of equals)
function hullOf(cells, x, y, z, f, sets) {
  if (!sets || sets.length < 2) return sets ? sets[0] : null;
  let best = null, m = -1, vb = 0;
  for (const b of sets) {
    const [c, s] = [[1, 0], [0, 1], [-1, 0], [0, -1]][f & 3]; let n = 0;
    for (const d of cells.dev) { const dx = d[0] - x, dz = d[2] - z, u = dx * c + dz * s, w = -dx * s + dz * c, v = d[1] - y + 0.5; if (u > b[0] && u < b[3] && w > b[2] && w < b[5] && v > b[1] && v < b[4]) n++; }
    const vol = (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]);
    if (n > m || (n === m && vol < vb)) { m = n; best = b; vb = vol; }
  }
  return best;
}

// ================================================================================================= the hub's part
const _fr = new THREE.Frustum(), _pm = new THREE.Matrix4(), _bx = new THREE.Box3();
const NOPICK = () => {};
const now = () => performance.now();
export class Halls {
  constructor(game, hub, opts = {}) {
    this.game = game; this.hub = hub;
    const D = hub && hub.devices;
    this.U = opts.uniforms || (D && D.U) || makeUniforms();
    this.m = opts.materials || (D && D.S && D.S.m) || makeMaterials(this.U, deviceTextures());
    this.group = new THREE.Group(); this.group.name = 'hollow-halls';
    if (game && game.scene) game.scene.add(this.group);
    this.on = true; this.only = null; this.log = false; this.tune = { ms: BUILD_MS };
    this.hives = new Map();                          // hive id -> { P, F, group, halls: [hall], far }
    this.job = null; this._errs = new Set(); this._table = null; this._v = -1;
    this.ms = { build: 0, frame: 0, most: 0 };
    const w = game && game.world;
    this._edit = (x, y, z) => this._dirty(x, y, z);
    if (w && Array.isArray(w.listeners)) w.listeners.push(this._edit);
  }
  _fail(where, e) {
    const k = where + ': ' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k); console.warn('hollow halls ' + where + ':', e);
  }
  get errors() { return [...this._errs]; }
  get low() { const g = this.game && this.game.settings && this.game.settings.graphics; return !!(g && g.npc_detail === 'low'); }
  _dirty(x, y, z) {
    for (const H of this.hives.values()) for (const h of H.halls) { const b = h.box; if (x >= b[0] - 3 && x <= b[3] + 3 && y >= b[1] - 3 && y <= b[4] + 3 && z >= b[2] - 3 && z <= b[5] + 3) h.dirty = true; }
  }

  // the plans near: each its frame, its group, its halls (nothing is built here)
  _sync() {
    const L = this.hub && this.hub.decks ? this.hub.decks.list : [];
    for (const [id, H] of [...this.hives]) if (!L.some((P) => P === H.P)) this._drop(id, H);
    for (const P of L) {
      if (this.hives.has(P.id)) continue;
      const F = hiveFrame(P); if (!F) continue;
      const g = new THREE.Group(); g.name = 'halls:' + P.id; F.place(g); this.group.add(g);
      const H = { P, F, group: g, far: 0, halls: [] };
      for (const r of P.halls) {
        const dress = dressOf(r.id); if (!dress) continue;
        const hg = new THREE.Group(); hg.name = 'hall:' + r.id; hg.matrixAutoUpdate = false; hg.visible = false; g.add(hg); hg.updateMatrixWorld(true);
        H.halls.push({ id: r.id, rec: r, box: r.box, H, dress, group: hg, meshes: [], state: 0, wait: 0, dirty: false, sum: 0, meter: null, low: false, d: 1e9 });
      }
      this.hives.set(P.id, H);
    }
  }
  _clear(h) {
    for (const m of h.meshes) { h.group.remove(m); m.geometry.dispose(); if (m.isInstancedMesh) m.dispose(); }
    h.meshes.length = 0; h.state = 0; h.meter = null; h.group.visible = false;
  }
  _drop(id, H) {
    if (this.job && this.job.h.H === H) this.job = null;
    for (const h of H.halls) this._clear(h);
    this.group.remove(H.group); this.hives.delete(id);
  }

  // one hall from its voxels to its meshes, a step at a time
  *_make(h) {
    const w = this.game.world, P = h.H.P, F = h.H.F, t0 = now();
    if (!this._table) this._table = classTable(this.game.reg.blocks);
    const box = F.box(h.box), cells = new Cells(w, this._table, F, box, 3);
    yield* cells.read();
    if (!cells.ready || !cells.lit) { h.wait = 0.6; return false; }
    h.dirty = false;
    if (h.state === 2 && h.sum === cells.sum && h.low === this.low) return true;
    const H = shapeHall(h.rec, cells, box);
    if (!H.bays.length && !H.round) { this._clear(h); h.state = 2; h.sum = cells.sum; h.low = this.low; return true; }
    const mask = new Mask(cells);
    yield* this._mask(H, cells, mask, P, F);
    const B = new Builder(H, cells, mask, { q: this.low ? 0.45 : 1, glow: LOOK[h.id] || (h.dress.glow || [0.3, 1, 0.55]) });
    B.log = h.log = this.log ? [] : null; B.rnd = seeded(hashKey(P.id + h.id)); H.rnd = B.rnd; H.P0 = P; H.frame = F; H.mask = mask; H.low = B.low; H.q = B.q; H.seed = hashKey(h.id);
    B.devs = (kind) => H.devs.filter((d) => d[3] === kind);
    yield* h.dress(B, H);
    const made = [], floor = F.y0 + H.feet;
    yield* B.finish((name, geo, places, n, key) => { const m = this._mesh(name, geo, places, n, floor); if (m) { m.name = h.id + ':' + name + (key ? ':' + key : ''); made.push(m); } return m; });
    // (the old dress goes as the new one comes)
    this._clear(h);
    for (const m of made) { h.group.add(m); m.updateMatrixWorld(true); h.meshes.push(m); }
    B.meter.ms = now() - t0; h.meter = B.meter; h.state = 2; h.sum = cells.sum; h.low = B.low;
    return true;
  }
  // what may be neither hidden nor crossed in a hall
  *_mask(H, cells, mask, P, F) {
    const f = H.feet, seeds = [];
    for (let x = H.box[0]; x <= H.box[3]; x++) for (let z = H.box[2]; z <= H.box[5]; z++) if (((x * 7 + z * 3) % 5) === 0) seeds.push([x, f, z]);
    for (const d of H.doors) seeds.push([Math.floor(d.at[0] + d.O[0] * 0.5), f, Math.floor(d.at[2] + d.O[2] * 0.5)]);
    yield* mask.walk(f, seeds);
    // the devices: every block of theirs, and the body of the kind on its anchor
    const names = this.game.reg.blocks; H.devs = [];
    for (const [x, y, z, id, meta] of cells.dev) {
      mask.box(x - 0.04, y - 0.04, z - 0.04, x + 1.04, y + 1.04, z + 1.04, WHY.DEVICE);
      const nm = names[id] && names[id].name; if (!nm || !nm.startsWith('hdev_')) continue;
      const kind = nm.slice(5), fc = ((meta & 3) - F.rot + 4) & 3; H.devs.push([x, y, z, kind, fc]);
      const hull = hullOf(cells, x, y, z, fc, HULL[kind]); if (hull) maskBody(mask, [x, y, z], fc, [hull]);
    }
    yield;
    // the doorways: the opening itself, and a step to either side of it
    for (const d of H.doors) {
      if (d.side === 'o') continue;
      const n = 0.9, a = [d.at[0] - d.O[0] * n - d.R[0] * d.w / 2, d.at[2] - d.O[2] * n - d.R[2] * d.w / 2], b = [d.at[0] + d.O[0] * 1.6 + d.R[0] * d.w / 2, d.at[2] + d.O[2] * 1.6 + d.R[2] * d.w / 2];
      mask.box(Math.min(a[0], b[0]), d.y0, Math.min(a[1], b[1]), Math.max(a[0], b[0]), d.y1, Math.max(a[1], b[1]), WHY.DOOR);
    }
    // the pipe runs, the tanks, the buds, the doorway plaques
    const q = [0, 0, 0], r = [0, 0, 0];
    H.runs = [];
    for (const run of this._runs(P, F)) {
      // (a lane of its points close enough together: the curve the conduits draw, not the plan's few corners)
      let on = false;
      for (let i = 1; i < run.p.length; i++) if (mask.rod(run.p[i - 1], run.p[i], run.r, WHY.RUN)) on = true;
      if (on) H.runs.push(run);
    }
    for (const t of P.tanks || []) { const b = F.box(t.box); mask.box(b[0], b[1], b[2], b[3] + 1, b[4] + 1, b[5] + 1, WHY.TANK); }
    for (const b of P.buds || []) { F.toLocal([b.a[0] + 0.5, b.a[1], b.a[2] + 0.5], q); mask.box(q[0] - 0.8, q[1], q[2] - 0.8, q[0] + 0.8, q[1] + 1.6, q[2] + 0.8, WHY.BUD); }
    try {
      for (const j of junctions(P)) {
        F.toLocal([j.at[0], j.at[1], j.at[2]], q); F.toLocal([j.at[0] + j.dir[0], j.at[1], j.at[2] + j.dir[1]], r);
        const wx = Math.abs(r[2] - q[2]) > Math.abs(r[0] - q[0]) ? 0.75 : 0.35, wz = 1.1 - wx;
        mask.box(q[0] - wx, q[1] - 0.45, q[2] - wz, q[0] + wx, q[1] + 0.45, q[2] + wz, WHY.PLAQUE);
      }
    } catch (e) { this._fail('plaques', e); }
    yield;
  }
  // the plan's pipe runs in local metres, as the conduits draw them: [{ type, r (what they keep clear), p: points a half metre or so apart }], once a plan
  _runs(P, F) {
    if (P._hallRuns) return P._hallRuns;
    const out = [];
    for (const run of P.runs || []) {
      if (!run || !Array.isArray(run.pts) || run.pts.length < 2) continue;
      const D = densePath(run.pts), p = []; let last = -1;
      for (let i = 0; i < D.n; i++) if (i === 0 || i === D.n - 1 || D.cum[i] - last >= 0.45) { p.push(F.toLocal([D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2]], [0, 0, 0])); last = D.cum[i]; }
      out.push({ type: run.type, r: RUN_R[run.type] || 0.15, p });
    }
    P._hallRuns = out;
    return out;
  }
  // a mesh in the hub's materials: the lit ones and the glows through the batch program, the fluids and the glass through their own
  _mesh(name, geo, places, n, floor) {
    const m = this.m, [base, kind] = name.split(':');
    let mt, dv = {}, inst = true, order = 0;
    if (base === 'fluid') {
      const f = FLUID[kind] || FLUID.red, c = (v) => rawCol(v[0], v[1], v[2]);
      mt = m.fluid; inst = !!places; order = 2;
      dv = { uLL: new THREE.Vector3(0, 0.75, 1), uC0: c(f.c[0]), uC1: c(f.c[1]), uC2: c(f.c[2]), uMode: 2, uSep: 0.8, uFlow: f.flow, uBub: 0.5, uI: f.i, uAlpha: f.a, uSeed: 3 };
    } else if (base === 'glass') { mt = m.glassF; inst = false; order = 3; dv = { uLL: new THREE.Vector3(0, 0.6, 1), uTint: rawCol(0.1, 0.05, 0.04), uAlpha: 0.16 }; }
    else { mt = m.mv(base, 'BATCH'); dv = { uFloorY: floor }; if (base.startsWith('glow') || base === 'haze' || base === 'corona') order = 4; }
    if (!mt) { geo.dispose(); return null; }
    let o;
    if (inst) {
      o = new THREE.InstancedMesh(geo, mt, n);
      if (places instanceof Float32Array) o.instanceMatrix.array.set(places);
      else if (places) places.forEach((M, i) => M.toArray(o.instanceMatrix.array, i * 16));
      else o.instanceMatrix.array.set([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
    } else o = new THREE.Mesh(geo, mt);
    o.userData.dv = dv; o.onBeforeRender = APPLY; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = order; o.raycast = NOPICK;
    return o;
  }

  // the frame: the halls in reach and in view drawn, the nearest one still bare built a slice further
  update(dt, camera) {
    const t0 = now(), cam = camera || (this.game && this.game.camera);
    this.group.visible = this.on;
    if (!this.on || !cam) return;
    const D = this.hub && this.hub.decks;
    if (D && D.version !== this._v) { this._v = D.version; this._sync(); if (!greatAsked) great(() => { this._v = -1; for (const [id, H] of [...this.hives]) this._drop(id, H); }); }
    _fr.setFromProjectionMatrix(_pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const p = cam.position;
    let best = null, bd = 1e9;
    for (const H of this.hives.values()) {
      const e = H.P.ext, dx = Math.max(e[0] - p.x, 0, p.x - e[2] - 1), dz = Math.max(e[1] - p.z, 0, p.z - e[3] - 1), hd = Math.sqrt(dx * dx + dz * dz);
      H.group.visible = hd < FAR;
      if (hd > FREE_R) { H.far += dt; if (H.far > FREE_S) for (const h of H.halls) if (h.state) this._clear(h); continue; }
      H.far = 0;
      for (let i = 0; i < H.halls.length; i++) {
        const h = H.halls[i], b = h.box, ax = Math.max(b[0] - p.x, 0, p.x - b[3] - 1), ay = Math.max(b[1] - p.y, 0, p.y - b[4] - 1), az = Math.max(b[2] - p.z, 0, p.z - b[5] - 1), d = Math.sqrt(ax * ax + ay * ay * 4 + az * az);
        h.d = d;
        const seen = d < FAR && (!D || D.seenIn(H.P, h.rec.deck));
        if (h.state === 2) { _bx.min.set(b[0], b[1], b[2]); _bx.max.set(b[3] + 1, b[4] + 1, b[5] + 1); h.group.visible = seen && _fr.intersectsBox(_bx); }
        if (h.wait > 0) { h.wait -= dt; continue; }
        if (this.only && !this.only.has(h.id)) continue;
        if ((h.state !== 2 || h.dirty || h.low !== this.low) && d < NEAR && d < bd) { bd = d; best = h; }
      }
    }
    if (!this.job && best) this.job = { h: best, g: this._make(best) };
    if (this.job) this._step(t0 + this.tune.ms);
    this.ms.frame += (now() - t0 - this.ms.frame) * 0.05;
  }
  _step(until) {
    const J = this.job;
    try {
      while (now() < until) {
        const a = now(), r = J.g.next(), b = now() - a;
        if (b > this.ms.most) this.ms.most = b;
        this.ms.build += b;
        if (r.done) { this.job = null; if (r.value === false && !(J.h.wait > 0)) J.h.wait = 1; return; }
      }
    } catch (e) { this._fail('build ' + J.h.id, e); this._clear(J.h); J.h.state = 2; J.h.dirty = false; J.h.low = this.low; this.job = null; }
  }
  // everything in reach at once (the gallery tool, tests)
  buildNow() {
    const cam = this.game && this.game.camera, was = this.tune.ms;
    this.tune.ms = 1e9;
    try {
      for (let i = 0; i < 400; i++) {
        this.update(0.05, cam);
        if (this.job) continue;
        let more = false;
        for (const H of this.hives.values()) for (const h of H.halls) if (h.d < NEAR && (h.state !== 2 || h.dirty) && !(h.wait > 0) && (!this.only || this.only.has(h.id))) more = true;
        if (!more) break;
      }
    } finally { this.tune.ms = was; }
    this.update(0, cam);
  }
  stats() {
    const o = { halls: {}, draws: 0, tris: 0, verts: 0, ms: Object.assign({}, this.ms) };
    for (const H of this.hives.values()) for (const h of H.halls) {
      if (h.state !== 2 || !h.meter) continue;
      o.verts += h.meter.verts;
      if (h.group.visible && H.group.visible) { o.draws += h.meter.draws; o.tris += h.meter.tris; o.halls[h.id] = { draws: h.meter.draws, tris: Math.round(h.meter.tris), verts: h.meter.verts, inst: h.meter.inst, dropped: h.meter.dropped, why: h.meter.why, ms: Math.round(h.meter.ms) }; }
    }
    return o;
  }
  dispose() {
    const w = this.game && this.game.world;
    if (w && Array.isArray(w.listeners)) { const i = w.listeners.indexOf(this._edit); if (i >= 0) w.listeners.splice(i, 1); }
    for (const [id, H] of [...this.hives]) this._drop(id, H);
    this.job = null;
    if (this.group.parent) this.group.parent.remove(this.group);
  }
}

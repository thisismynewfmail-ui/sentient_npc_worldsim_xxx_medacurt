// The great spaces of a v2 hive (WP-33, layout.md 3, 4.1, 4.5, 4.7, 4.8, 5.4): the Vital Column and its three landings, the way
// down from the surface, the stair towers, the Long Throats, the Catacomb with the Bell-Well, the Choir Crown and the
// Paddock - every place with height and a long view. One function a hall, (B, h) => a generator that adds the hall's parts to
// its Builder in small steps (halls_core.js: the frame, the cells, the mask, the light); halls.js calls them.
//
//   GREAT: { <hall id, or a prefix with a *>: function* (B, h) }
//
// Everything is read from the voxels: where the rail stands, where the walls and the vault are, which bays are open. What
// has no wall behind it, or stands where a person, a device, a doorway or a main is, is left out piece by piece.
import { CLS, TAU, clamp, cross, curve, lerp, mat, rail, ringSec, sketch, smooth } from './halls_core.js';

const { PI, cos, sin, hypot, round, floor, ceil, max, min, abs, sqrt, atan2 } = Math;
const AXIS = [30, 30];                                 // the Vital Column's axis (layout.md 3.1)
const UP = [0, 1, 0];

// ------------------------------------------------------------------------------------------------- places
// a frame standing on a round hall's middle c, its x axis along the bearing a (radians, +x toward +z): (r, y, t) - out, up, round
const spoke = (c, a, y = 0) => mat([c[0], y, c[1]], [[cos(a), 0, sin(a)], UP, [-sin(a), 0, cos(a)]]);
const xp = (e, q) => [e[0] * q[0] + e[4] * q[1] + e[8] * q[2] + e[12], e[1] * q[0] + e[5] * q[1] + e[9] * q[2] + e[13], e[2] * q[0] + e[6] * q[1] + e[10] * q[2] + e[14], q[3]];
const xd = (e, q) => [e[0] * q[0] + e[4] * q[1] + e[8] * q[2], e[1] * q[0] + e[5] * q[1] + e[9] * q[2], e[2] * q[0] + e[6] * q[1] + e[10] * q[2]];
// the builder drawing under a matrix (a pure turn and shift): the parts keep their own mask and light where they land
function under(B, m) {
  const e = m.elements, o = Object.create(B);
  o.skin = (name, ni, nj, get, op) => B.skin(name, ni, nj, (i, j) => xp(e, get(i, j)), op);
  o.loft = (name, F, sec, r, op) => B.loft(name, { n: F.n, s: F.s, len: F.len, P: F.P.map((q) => xp(e, q)), T: F.T.map((q) => xd(e, q)), N: F.N.map((q) => xd(e, q)), B: F.B.map((q) => xd(e, q)) }, sec, r, op);
  o.add = (name, geo, mm, op) => B.add(name, geo, mm ? m.clone().multiply(mm) : m, op);
  o.put = (key, mm, op) => B.put(key, mm ? m.clone().multiply(mm) : m, op);
  o.free = (q, r) => { const w = xp(e, q); return B.mask.ball(w[0], w[1], w[2], r); };
  o.at = (q) => xp(e, q); o.dir = (q) => xd(e, q);
  return o;
}
// a build step's worth of vertices laid since the last one (the generators yield when it is so)
function due(B) { let n = 0; for (const p of B.piles.values()) n += p.nv; if (n - (B._due || 0) < 260) return false; B._due = n; return true; }

// ------------------------------------------------------------------------------------------------- the parts
const S4 = ringSec(4, 1, PI / 4), S5 = ringSec(5), S6 = ringSec(6), S8 = ringSec(8);
const LOBES = [0, 1, 2, 3, 4, 5, 6, 7].map((j) => { const k = j % 2 ? 0.8 : 1; return [cos(j / 8 * TAU) * k, sin(j / 8 * TAU) * k, j % 2 ? 0.6 : 1]; });
// a point at the fraction t of a line of points
function on(c, t) { const x = clamp(t) * (c.length - 1), i = min(c.length - 2, floor(x)), f = x - i, a = c[i], b = c[i + 1]; return [lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)]; }
const lenOf = (c) => c.reduce((s, q, j) => (j ? s + hypot(q[0] - c[j - 1][0], q[1] - c[j - 1][1], q[2] - c[j - 1][2]) : 0), 0);
// a ribbed hose along a line of points: a ring every `pitch` metres, the groove between two in shade; r a number, [rn, rb] or (t) => either
function hose(B, name, pts, r, pitch, side, o = {}) {
  const L = lenOf(pts), n = max(1, round(L / (pitch * (B.low ? 2 : 1)))), q = [], k = [];
  for (let i = 0; i < n; i++) { q.push(on(pts, i / n), on(pts, (i + 0.5) / n)); k.push([o.cut || 0.82, 0.45], [1, 1]); }
  q.push(on(pts, 1)); k.push(k[0]);
  const fn = typeof r === 'function' ? r : () => r;
  return B.loft(name, rail(q, side), o.sec || S6, (t, i) => { const v = fn(t); return Array.isArray(v) ? [v[0] * k[i][0], v[1] * k[i][0]] : v * k[i][0]; }, Object.assign({ ao: (i) => k[i][1] }, o));
}
// a vertebra: a waisted body between two thin scalloped plates, its middle at p, along `way` (unit), across `side`; r its radius (or [rn, rb]), h its height
const DRUM = [[-0.5, 0.6, 0.25], [-0.46, 0.99, 0.85], [-0.32, 0.98, 1], [0, 0.68, 0.6], [0.32, 0.98, 1], [0.46, 0.99, 0.85], [0.5, 0.6, 0.25]], DRUM_LOW = [DRUM[0], DRUM[2], DRUM[4], DRUM[6]];
const S10 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((j) => { const k = j % 2 ? 0.92 : 1; return [cos(j / 10 * TAU) * k, sin(j / 10 * TAU) * k, j % 2 ? 0.8 : 1]; });
function drum(B, name, p, way, side, r, h, o = {}) {
  const lo = B.low || o.low, R = lo ? DRUM_LOW : DRUM, F = rail(R.map((q) => [p[0] + way[0] * q[0] * h, p[1] + way[1] * q[0] * h, p[2] + way[2] * q[0] * h]), side);
  const rr = Array.isArray(r) ? r : [r, r];
  return B.loft(name, F, lo ? S6 : o.fine ? S10 : S8, (t, i) => [rr[0] * R[i][1], rr[1] * R[i][1]], Object.assign({ ao: (i) => R[i][2] }, o));
}
// a tapering process (a blade of bone) from a to b: half-height w0 -> w1, half-thickness th across `side`; bent by `bow` along `lift`
function blade(B, name, a, b, w0, w1, th, side, o = {}) {
  const n = o.n || (B.low ? 2 : 3), pts = [], lf = o.lift || UP, bow = o.bow || 0;
  for (let i = 0; i <= n; i++) { const t = i / n, k = 4 * bow * t * (1 - t); pts.push([lerp(a[0], b[0], t) + lf[0] * k, lerp(a[1], b[1], t) + lf[1] * k, lerp(a[2], b[2], t) + lf[2] * k]); }
  return B.loft(name, rail(pts, side), o.sec || S4, (t) => [lerp(w0, w1, t) * (t > 0.99 ? 0.4 : 1), lerp(th, th * 0.6, t) * (t > 0.99 ? 0.5 : 1)], o);
}
// a rib: a flattened band of bone along points, drawn out at its ends; w across `side`, d deep
function rib(B, name, pts, w, d, side, o = {}) {
  const e0 = o.e0 === undefined ? 0.55 : o.e0, e1 = o.e1 === undefined ? 0.4 : o.e1;
  return B.loft(name, rail(pts, side), o.sec || S6, (t) => { const k = t < 0.5 ? lerp(e0, 1, smooth(0, 0.35, t)) : lerp(1, e1, smooth(0.6, 1, t)); return [d * k, w * k]; }, o);
}
// a pointed arch over a span L with rise h: the height of its line at the fraction t of the span
const lancet = (L, h, t) => { const s = L / 2, R = (s * s + h * h) / (2 * s), x = min(t, 1 - t) * L; return sqrt(max(0, R * R - (R - x) * (R - x))); };
// light that adds itself: a soft sheet (name: 'haze', drifting, or 'glowSoft') in the plane of a and b, ra x rb round p
function sheet(B, name, p, a, b, ra, rb, col, k) {
  if (B.dir) { p = B.at(p); a = B.dir(a); b = B.dir(b); }
  const pl = B.pile(name), i0 = pl.nv; pl.need(4, 6); pl.mark();
  for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) B._v(pl, p[0] + a[0] * s * ra + b[0] * t * rb, p[1] + a[1] * s * ra + b[1] * t * rb, p[2] + a[2] * s * ra + b[2] * t * rb, 0, 1, 0, s / 2 + 0.5, t / 2 + 0.5, 0, k, col);
  pl.I.set([i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3], pl.ni); pl.ni += 6;
}
// a small lamp on a surface facing n: a bright bead in a soft halo
function bead(B, p, n, r, col, k) {
  const s = abs(n[1]) > 0.9 ? [1, 0, 0] : cross(n, UP), l = hypot(s[0], s[1], s[2]) || 1, b = [s[0] / l, s[1] / l, s[2] / l];
  sheet(B, 'glowSoft', p, b, cross(b, n), r, r, col, k);
}
// the free stretches of a line (u from 0 to L): where every ball of [[offset, r], ...] clears the mask, at least 0.4 m long
function runs(B, at, L, balls) {
  const n = max(4, ceil(L / 0.15)), o = []; let s = null;
  for (let i = 0; i <= n; i++) {
    const u = i / n * L, ok = balls.every(([q, r]) => { const p = at(u, q); return B.mask.ball(p[0], p[1], p[2], r); });
    if (ok && s === null) s = u;
    if ((!ok || i === n) && s !== null) { const e = ok ? u : (i - 1) / n * L; if (e - s > 0.4) o.push([s, e]); s = null; }
  }
  return o;
}

// ------------------------------------------------------------------------------------------------- the Vital Column
// The rail round the well as it really stands: an octagon through the rail cells' middles, its sides before the doors a from
// the axis and 2b long. null: no rail (a plan of another shape: nothing is dressed)
function octagon(h) {
  const c = h.cells, y = h.feet, x = floor(AXIS[0]), z = floor(AXIS[1]);
  let a = 0, b = 0;
  for (let i = 1; i < 9; i++) if (c.at(x + i, y, z + 1) === CLS.BARS || c.at(x - 1 - i, y, z + 1) === CLS.BARS) { a = i + 0.5; break; }
  if (!a) return null;
  for (let i = 0; i < 6; i++) { if (c.at(x + a - 0.5, y, z + i) === CLS.BARS || c.at(x - a - 0.5, y, z + i) === CLS.BARS) b = i + 0.5; else if (i) break; }
  if (!b) return null;
  const V = [[a, b], [b, a], [-b, a], [-a, b], [-a, -b], [-b, -a], [b, -a], [a, -b]].map(([p, q]) => [AXIS[0] + p, AXIS[1] + q]);
  const S = V.map((p, k) => {                         // (its sides: at(u, y, out) - u along, out from the well)
    const q = V[(k + 1) % 8], L = hypot(q[0] - p[0], q[1] - p[1]), t = [(q[0] - p[0]) / L, 0, (q[1] - p[1]) / L], n = [t[2], 0, -t[0]];
    return { L, t, n, at: (u, yy, o = 0) => [p[0] + t[0] * u + n[0] * o, yy, p[1] + t[2] * u + n[2] * o] };
  });
  return { r: hypot(a, b), V, S, at: V.map((p) => atan2(p[1] - AXIS[1], p[0] - AXIS[0])),
    edge: (q) => S.reduce((m, e) => { const d = (e.at(0, 0)[0] - AXIS[0]) * e.n[0] + (e.at(0, 0)[2] - AXIS[1]) * e.n[2], k = cos(q) * e.n[0] + sin(q) * e.n[2]; return d * k > 1e-3 ? min(m, d / k) : m; }, 99) };
}
// the well's light by its depth: the Lung's pale sea-green over the first landing, an ember below - the Heart's
const SEA = [0.42, 0.95, 0.74], DUSK = [0.78, 0.6, 0.42], EMBER = [1, 0.36, 0.18];
const mix3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const wellCol = (y) => (y > -22 ? mix3(DUSK, SEA, smooth(-22, -12, y)) : mix3(EMBER, DUSK, smooth(-33, -22, y)));
const WELL = [[-5.6, 6.5, 1.5], [-9.5, 7, 2.3], [-17.5, 6.5, 1.0], [-23.5, 6.5, 0.9], [-29.5, 7, 2.0], [-34.5, 7, 1.5]];
const wellLamps = (B, y0, y1) => { for (const [y, r, k] of WELL) if (y > y0 - 9 && y < y1 + 9) B.lamp([AXIS[0], y, AXIS[1]], r, k); };

// how far the wall is from a round hall's middle along a bearing at height y (metres), or 0
function wallR(h, a, y, r0 = 5) {
  const c = h.cells, dx = cos(a), dz = sin(a), Y = floor(y);
  for (let r = r0; r < 9.6; r += 0.05) if (c.solid(floor(AXIS[0] + dx * r), Y, floor(AXIS[1] + dz * r))) return r;
  return 0;
}

function* landing(B, h) {
  const O = octagon(h);
  if (!O) return;
  const f = h.feet, top1 = h.deck === 1, low = B.low, rim = top1 ? -4.75 : f + 9.7;       // (the ring the piers rise to: the crown's, or the next landing's)
  const X = AXIS[0], Z = AXIS[1], tint = wellCol;
  B.glow = tint(f + 3); B.amb = 0.03;
  wellLamps(B, f, f + 10);

  // ---- the piers: eight ribbed shafts through the whole well, a great vertebra clasped round each every metre and a half - its long
  // process raking down toward the light, its side ones up along the shaft - and a small lamp under every process: eight lines of light, 33 m long
  const nv = 7, y0 = f - 0.35, dy = (rim - y0) / nv;
  for (let k = 0; k < 8; k++) {
    const U = under(B, spoke(AXIS, O.at[k])), T = [0, 0, 1], R = O.r;
    for (let i = 0; i < nv; i++) {
      const a = y0 + i * dy, m = a + dy * 0.5, col = tint(m), w = 1 + 0.36 * smooth(5.5, 9.2, m - f);
      hose(U, 'chitin', [[R, a, 0], [R, a + dy, 0]], 0.265 * w, 0.5, T, { sec: LOBES, col, gi: 0.35 });
      if (drum(U, 'bone', [R - 0.02, m, 0], UP, T, [0.45 * w, 0.41 * w], 0.46, { col, fine: true })) {
        blade(U, 'bone', [R - 0.3, m + 0.04, 0], [R - 1.02 * w, m - 0.62, 0], 0.17, 0.03, 0.055, T, { bow: 0.12, col });
        for (const g of [-1, 1]) blade(U, 'bone', [R - 0.1, m + 0.05, g * 0.3 * w], [R - 0.28, m + 0.8, g * 0.52 * w], 0.09, 0.018, 0.045, [1, 0, 0], { lift: [0, 0, g], bow: 0.14, col });
        const p = [R - 0.52, m - 0.42, 0], q = U.at(p); if (!B.mask.hit(q[0], q[1], q[2])) bead(B, q, [-cos(O.at[k]), 0, -sin(O.at[k])], 0.22, col, 0.9);
      }
      if (due(B)) yield;
    }
    yield;
  }

  // ---- between them: the arcade, the fans that carry the next ring, the collar at the landing's edge, the balustrade
  for (const S of O.S) {
    const L = S.L, big = L > 3.6, ys = f + 3.25, H = big ? 3.15 : 2.8, Nn = S.n;
    // the arch: a ribbed hose between two ribs of bone, limb by limb, and a drop of bone where they meet
    for (const g of [0, 1]) {
      const c = [], n = low ? 5 : 8;
      for (let i = 0; i <= n; i++) { const t = 0.06 + 0.44 * i / n; c.push(S.at(g ? L * (1 - t) : L * t, ys + lancet(L, H, t) - lancet(L, H, 0.06))); }
      const col = tint(ys + 2), off = (d) => c.map((q) => [q[0] + Nn[0] * d, q[1], q[2] + Nn[2] * d]);
      hose(B, 'chitin', c, (t) => lerp(0.17, 0.13, t), 0.42, Nn, { col, gi: 0.3 });
      if (due(B)) yield;
      for (const d of [-0.17, 0.17]) rib(B, 'bone', off(d), 0.05, 0.13, Nn, { sec: S4, e0: 1.2, e1: 0.9, col });
      if (!low) for (let i = 2; i < n; i += 3) {         // (its crest: short blades standing off its back)
        const F = rail(c, Nn), s = F.N[i][1] > 0 ? 1 : -1, N = [F.N[i][0] * s, F.N[i][1] * s, F.N[i][2] * s], P = c[i];
        blade(B, 'bone', [P[0] + N[0] * 0.08, P[1] + N[1] * 0.08, P[2] + N[2] * 0.08], [P[0] + N[0] * 0.5, P[1] + N[1] * 0.5 + 0.1, P[2] + N[2] * 0.5], 0.1, 0.02, 0.05, Nn, { n: 2, col });
      }
      if (due(B)) yield;
    }
    const yk = ys + H - lancet(L, H, 0.06);
    if (drum(B, 'bone', S.at(L / 2, yk), UP, Nn, [0.2, 0.26], 0.36, { col: tint(yk) })) blade(B, 'bone', S.at(L / 2, yk - 0.12), S.at(L / 2, yk - 0.72), 0.1, 0.02, 0.09, Nn, { lift: Nn, col: tint(yk) });
    // the fans: ribs from each pier's head spreading up under the next ring
    for (const g of [0, 1]) for (const q of low ? [0.3] : [0.2, 0.42]) {
      const pts = []; for (let i = 0; i <= 5; i++) { const t = i / 5, u = 0.12 + (q * L - 0.12) * t * t; pts.push(S.at(g ? L - u : u, lerp(f + 6.0, rim - (top1 ? 0 : 1.05), sin(t * PI / 2)), -0.04 - 0.25 * sin(PI * t))); }
      rib(B, 'bone', pts, 0.045, 0.1, Nn, { sec: S5, e0: 1, e1: 0.8, col: tint(f + 8) });
      if (due(B)) yield;
    }
    // the collar round the slab's edge: a deep dark beam ribbed like the arches, dark treads under the bars, a roll of vertebrae along the
    // very edge and its teeth to the light
    for (const [u0, u1] of runs(B, (u, q) => S.at(u, f + q[1], q[0]), L, [[[0.1, 0.1], 0.18], [[-0.45, -0.4], 0.3], [[0.1, -1.0], 0.25]])) {
      const n = max(1, round((u1 - u0) / 0.6)), Q = [], at = (t, y, o) => S.at(lerp(u0, u1, t), y, o);
      for (let i = 0; i < n; i++) for (const q of low ? [[0, 0.9], [0.5, 1]] : [[0, 0.86], [0.18, 1], [0.82, 1]]) Q.push([(i + q[0]) / n, q[1]]);
      Q.push([1, 0.86]);
      const BEAM = [[0.47, 0.01], [0.44, 0.07], [-0.34, 0.11], [-0.62, -0.3], [-0.58, -0.78], [-0.26, -1.18], [0.3, -1.28], [0.5, -1.04]];
      B.skin('chitin', Q.length, BEAM.length, (i, j) => { const k = Q[i][1], p = at(Q[i][0], f + (j < 3 ? BEAM[j][1] * (k < 1 ? 0.4 : 1) : lerp(-0.45, BEAM[j][1], k)), BEAM[j][0] * (j < 3 ? 1 : k)); p.push(k < 0.95 ? 0.3 : 1); return p; }, { closed: true, col: tint(f), gi: 0.4, hard: (j) => j === 2 });
      if (due(B)) yield;
      hose(B, 'bone', [at(0, f + 0.1, -0.52), at(0.5, f + 0.1, -0.52), at(1, f + 0.1, -0.52)], [0.15, 0.19], (u1 - u0) / n, UP, { cut: 0.62, col: tint(f) });
      if (due(B)) yield;
      for (let i = 0; i < n; i++) {
        const u = (i + 0.5) / n;
        blade(B, 'bone', at(u, f + 0.02, -0.56), at(u, f - 0.86, -1.0), 0.14, 0.022, 0.07, S.t, { lift: Nn, bow: -0.2, col: tint(f) });
        if (due(B)) yield;
      }
    }
    // the balustrade: a slim hand rail over the bars on a few strong ribs bowed out over the well
    for (const [u0, u1] of runs(B, (u) => S.at(u, f + 2.08), L, [[0, 0.08]])) {
      B.loft('bone', rail([S.at(u0, f + 2.08), S.at((u0 + u1) / 2, f + 2.08), S.at(u1, f + 2.08)], UP), S6, [0.05, 0.075], { col: tint(f + 2), cap: 3 });
      const nb = max(1, round((u1 - u0) / 1.05));
      for (let i = 0; i < nb; i++) {
        const u = lerp(u0, u1, (i + 0.5) / nb), pts = []; for (let j = 0; j <= 5; j++) { const t = j / 5; pts.push(S.at(u, lerp(f + 0.12, f + 2.06, t), lerp(-0.5, 0, t * t) - 0.22 * sin(PI * t))); }
        rib(B, 'bone', pts, 0.05, 0.085, S.t, { sec: S5, e0: 1.4, e1: 0.7, col: tint(f + 1) });
      }
      if (due(B)) yield;
    }
    yield;
  }

  // ---- over the walk: sixteen pairs of ribs from the wall and from the arcade, meeting along a ribbed keel
  const yr = top1 ? -5.35 : f + 9.65, rk = 6.3, nr = 16;
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU, near = O.at.reduce((m, q) => min(m, abs(atan2(sin(q - a), cos(q - a)))), 9), U = under(B, spoke(AXIS, a)), T = [0, 0, 1], col = tint(f + 6);
    // (the wall's rib stands as low as there is a wall for it, never under 3.1 m)
    let yw = 0, w = 0;
    for (let y = f + 3.1; y < yr - 1.2; y += 0.5) { const r = wallR(h, a, y); if (r > 6.8 && r < 8.6) { if (!yw) { yw = y; w = r; } } else yw = 0; }
    const re = O.edge(a), foot = near < 0.12 ? [O.r + 0.3, f + 4.4, 0] : [re, f + 6.1, 0], legs = [[foot, [foot[0] + 0.06, lerp(foot[1], yr, 0.4), 0], [lerp(foot[0], rk, 0.45), lerp(foot[1], yr, 0.84), 0], [rk - 0.03, yr, 0]]];
    if (yw) legs.push([[w + 0.16, yw - 0.12, 0], [w - 0.2, lerp(yw, yr, 0.2), 0], [w - 0.24, lerp(yw, yr, 0.5), 0], [lerp(w, rk, 0.42), lerp(yw, yr, 0.86), 0], [rk + 0.03, yr, 0]]);
    for (const l of legs) { rib(U, 'bone', curve(l, low ? 5 : 7), 0.09, 0.2, T, { e0: 1.25, e1: 0.75, col, sec: S5 }); if (due(B)) yield; }
    if (yw && !low && i % 2) for (const g of [-1, 1]) { rib(U, 'chitin', curve([[w - 0.05, yw + 0.3, g * 0.2], [w - 0.16, lerp(yw, yr, 0.5), g * 0.24], [lerp(w, rk, 0.5), lerp(yw, yr, 0.86), g * 0.4], [rk + 0.1, yr + 0.05, g * 0.75]], 7), 0.04, 0.08, T, { sec: S4, e0: 1, e1: 0.8, col }); if (due(B)) yield; }
    drum(U, 'bone', [rk, yr - 0.06, 0], UP, T, [0.2, 0.2], 0.3, { col, low: true });
  }
  for (let i = 0; i < 16; i++) { const P = []; for (let j = 0; j <= 4; j++) { const a = (i + j / 4) / 16 * TAU; P.push([X + cos(a) * rk, yr + 0.02, Z + sin(a) * rk]); } hose(B, 'chitin', P, 0.13, 0.5, UP, { col: tint(f + 9), gi: 0.4, sec: S5 }); if (due(B)) yield; }
}
// the well itself, from the crown to the deepest floor
function* well(B, h) {
  const X = AXIS[0], Z = AXIS[1], yc = h.box[4] + 1, low = B.low;
  B.glow = SEA; B.amb = 0.03;
  wellLamps(B, yc - 12, yc);
  B.lamp([X, yc - 1.8, Z], 4, 1.3);
  // the crown: eight great ribs running on from the piers and eight lesser between them, to a boss ringed with vertebrae
  const O = octagonAt(h, h.box[1]) || { r: 4.74, at: [0, 1, 2, 3, 4, 5, 6, 7].map((k) => (k + 0.5) / 8 * TAU) }, T = [0, 0, 1];
  for (let k = 0; k < 8; k++) {
    const a = O.at[k], b = O.at[(k + 1) % 8], m = a + atan2(sin(b - a), cos(b - a)) / 2;
    for (const [q, r0, r1, w, d] of low ? [[a, O.r - 0.1, 1.2, 0.1, 0.28]] : [[a, O.r - 0.1, 1.2, 0.1, 0.28], [m, O.r - 0.4, 1.2, 0.055, 0.16]]) {
      const pts = [], U = under(B, spoke(AXIS, q)); for (let i = 0; i <= 8; i++) { const t = i / 8; pts.push([lerp(r0, r1, t), lerp(yc - 1.8, yc - 0.42, sin(t * PI / 2)), 0]); }
      rib(U, 'bone', pts, w, d, T, { e0: 1, e1: 0.8, col: SEA });
      if (q === a) { const n = 7; for (let i = 1; i < n; i++) { const p = on(pts, i / n); drum(U, 'bone', p, [cos(0.32), sin(0.32), 0], T, [0.2 - 0.008 * i, 0.24 - 0.012 * i], 0.2, { col: SEA }); if (!low) blade(U, 'bone', [p[0], p[1] - 0.12, 0], [p[0] + 0.1, p[1] - 0.5, 0], 0.08, 0.02, 0.04, T, { n: 2, lift: [1, 0, 0], col: SEA }); } }
      if (due(B)) yield;
    }
  }
  for (const [r, y, w, p] of low ? [[1.2, 0.5, 0.17, 0.3]] : [[1.2, 0.5, 0.17, 0.2], [2.35, 0.5, 0.1, 0.24], [3.5, 0.78, 0.1, 0.24]]) for (let q = 0; q < 4; q++) {
    const pts = []; for (let i = 0; i <= 6; i++) { const a = (q + i / 6) / 4 * TAU; pts.push([X + cos(a) * r, yc - y, Z + sin(a) * r]); }
    hose(B, r < 2 ? 'bone' : 'chitin', pts, w, p, UP, { col: SEA, gi: 0.5 }); if (due(B)) yield;
  }
  sheet(B, 'glowSoft', [X, yc - 0.12, Z], [1, 0, 0], [0, 0, 1], 1.5, 1.5, [0.7, 1, 0.86], 1);
  sheet(B, 'glowSoft', [X, yc - 0.9, Z], [1, 0, 0], [0, 0, 1], 3.4, 3.4, SEA, 0.6);
  yield;
  // the air in the well: slow mist lit from above, and from below by the Heart
  for (const [y, k] of [[yc - 2, 0.2], [yc - 6.5, 0.24], [-14.6, 0.16], [-19.5, 0.16], [-25.6, 0.2], [-30, 0.3], [-34, 0.42]]) sheet(B, 'haze', [X, y, Z], [1, 0, 0], [0, 0, 1], 5.6, 5.6, wellCol(y), k);
  const n = low ? 2 : 3;
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * PI, s = [cos(a), 0, sin(a)];
    sheet(B, 'haze', [X, -9.3, Z], s, UP, 5.2, 7.5, SEA, 0.34);
    sheet(B, 'haze', [X, -20, Z], s, UP, 5.2, 8, DUSK, 0.16);
    sheet(B, 'haze', [X, -30.5, Z], s, UP, 5.2, 7, EMBER, 0.36);
  }
  yield;
}
well.free = true;
function octagonAt(h, y) { return octagon({ cells: h.cells, feet: y }); }

// ------------------------------------------------------------------------------------------------- the ways
// the decks' own accents (layout.md 3.3): 1 green, 2 red, 3 cyan - and between two decks the one running into the other
const ACC = [SEA, [0.36, 1, 0.58], [1, 0.32, 0.22], [0.32, 0.84, 1]];
const accentAt = (y) => { const k = clamp((-13.5 - y) / 11, 0, 2), i = min(1, floor(k)); return mix3(ACC[i + 1], ACC[i + 2], smooth(0.15, 0.85, k - i)); };
// the highest open stretch over a floor cell, three metres high or more: [its foot, its ceiling, does a step lie there], or null
function gap(c, x, z, y1, y0) {
  let t = null;
  for (let y = y1; y >= y0 - 1; y--) {
    const o = c.open(x, y, z);
    if (o && t === null) t = y + 1;
    if (!o && t !== null) { if (t - y - 1 >= 3) return [y + 1, t, c.at(x, y + 1, z) === CLS.STEP]; t = null; }
  }
  return null;
}
// a straight way through the voxels in a frame of its own: u across it (0 .. w), y up, s along it (0 .. len) toward S
function lane(B, x0, z0, x1, z1, S) {
  const V = cross(UP, S), c = B.cells, X = S[0] || V[0], Z = S[2] || V[2], U = under(B, mat([X > 0 ? x0 : x1 + 1, 0, Z > 0 ? z0 : z1 + 1], [V, UP, S]));
  return { U, w: S[0] ? z1 - z0 + 1 : x1 - x0 + 1, len: S[0] ? x1 - x0 + 1 : z1 - z0 + 1,
    cls: (u, y, s) => { const p = U.at([u, y, s]); return c.at(floor(p[0]), floor(p[1]), floor(p[2])); },
    solid: (u, y, s) => { const p = U.at([u, y, s]); return c.solidAt(p[0], p[1], p[2]); },
    gap: (u, s, y1, y0) => { const p = U.at([u, 0, s]); return gap(c, floor(p[0]), floor(p[2]), y1, y0); } };
}
const WEDGE = [[1, 0.8, 0.3], [1, -0.8, 0.3], [-0.2, -1, 0.75], [-1, -0.42, 1], [-1, 0.42, 1], [-0.2, 1, 0.75]];   // (a rib's section: broad at the wall, a blunt edge to the way)
// an arch across a way at s: a leg up either wall - where there is one, no deeper than a body's half-width - and two limbs that meet at
// its point. o: y0 its feet, ys its springing, yc its point, d half its depth, b half its breadth along the way, pitch (its joints), name, col
function arch(L, s, o) {
  const U = L.U, d = o.d || 0.13, b = o.b || 0.17, w = L.w, name = o.name || 'bone', legs = [0, 0], op = { sec: o.sec || WEDGE, cut: o.cut || 0.84, col: o.col, gi: o.gi };
  let n = 0;
  if (!L.solid(-0.5, o.ys + 0.3, s) || !L.solid(w + 0.5, o.ys + 0.3, s)) return null;     // (half an arch would hang in the air)
  for (const g of [0, 1]) {
    const X = (a) => (g ? w - a : a), out = g ? w + 0.5 : -0.5, T = [0, 0, g ? -1 : 1];
    if (!o.bare && L.solid(out, o.y0 + 0.6, s) && L.solid(out, o.y0 + 1.7, s) && hose(U, name, [[X(d + 0.01), o.y0, s], [X(d + 0.01), o.ys, s]], [d, b], o.pitch || 0.5, T, op)) { legs[g] = 1; n++; }
    for (const drop of [0, 0.3, 0.6]) {
      const yc = o.yc - drop, pts = []; if (yc - o.ys < 0.25) break;
      for (let i = 0; i <= 6; i++) { const t = i / 6, q = t * PI / 2; pts.push([X(d + (w / 2 - d) * (1 - cos(q))), lerp(o.ys, yc, 0.86 * sin(q) + 0.14 * t), s]); }
      if (!pts.every((q) => U.free(q, d))) continue;
      if (hose(U, name, pts, (t) => [d * (1 + 0.25 * t), b * (1 - 0.15 * t)], o.pitch || 0.5, T, op)) n++;
      break;
    }
  }
  return n ? legs : null;
}
// a slit of light: a thin upright line in its own soft halo (n: the way it faces)
function slit(U, p, len, n, col, k = 1, r = 0.016) {
  const a = cross(UP, n);
  if (U.free && !U.free([p[0], p[1] + len / 2, p[2]], 0.01)) return;
  U.loft('glow', rail([p, [p[0], p[1] + len, p[2]]], a), S4, r, { col, gi: k });
  sheet(U, 'glowSoft', [p[0] + n[0] * 0.02, p[1] + len / 2, p[2] + n[2] * 0.02], a, UP, 0.28, len * 0.9 + 0.2, col, 0.42 * k);
}
// a cable from a to b, hanging g metres at its middle
const cable = (U, name, a, b, g, r, o = {}) => { const pts = []; for (let i = 0; i <= 4; i++) { const t = i / 4; pts.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t) - 4 * g * t * (1 - t), lerp(a[2], b[2], t)]); } return U.loft(name, rail(pts), o.sec || S4, r, o); };

// ---- the spokes: straight bone frames, a lighter one between two, cables slung from frame to frame, a keel along the ceiling; the light
// grows toward the column, and at every frame's foot stands a slit in the deck's own accent: two rows of them run together at the well
function* spokes(B, h) {
  const [x0, , z0, x1, , z1] = h.box, X = x1 - x0 > z1 - z0, f = h.feet, low = B.low, acc = ACC[h.deck] || SEA;
  const L = lane(B, x0, z0, x1, z1, X ? [x0 < AXIS[0] ? 1 : -1, 0, 0] : [0, 0, z0 < AXIS[1] ? 1 : -1]), U = L.U, w = L.w, S = [];
  B.glow = acc; B.amb = 0.025;
  for (let s = 0.5; s < L.len; s++) { let n = 0; for (const u of [-0.5, w + 0.5]) for (const y of [f + 1.5, f + 3.5]) if (L.cls(u, y, s) === CLS.BONE) n++; if (n > 1) S.push(s); }
  if (S.length < 2) return;
  const near = (s) => s / L.len;
  S.forEach((s, i) => { if (i % 2 === 0 || s > L.len - 3) B.lamp(U.at([w / 2, f + 3.9, s + 0.9]), 2.5, 0.35 + 0.75 * near(s)); });
  B.lamp(U.at([w / 2, f + 3.2, L.len + 1]), 5, 1.2);
  const roof = (s) => { const g = L.gap(w / 2, s, h.box[4], f); return g ? g[1] : f + 5; };
  for (let i = 0; i < S.length; i++) {
    const s = S[i], yc = roof(s), e = i + 1 < S.length ? S[i + 1] : L.len, m = (s + e) / 2;
    arch(L, s, { y0: f, ys: f + 3.1, yc: yc - 0.16, d: 0.135, b: 0.22, pitch: 0.62, name: 'bone', col: acc });
    if (due(B)) yield;
    if (!low && e - s > 1.5) { arch(L, m, { y0: f, ys: f + 3.15, yc: yc - 0.1, d: 0.08, b: 0.11, pitch: 0.7, name: 'chitin', col: acc, bare: true, sec: S5 }); if (due(B)) yield; }
    for (const g of [0, 1]) if (L.solid(g ? w + 0.5 : -0.5, f + 0.9, s)) slit(U, [g ? w - 0.285 : 0.285, f + 0.35, s], 0.7, [g ? -1 : 1, 0, 0], acc, 0.55 + 0.45 * near(s));
    // the keel, and the cables from this frame to the next
    hose(U, 'chitin', [[w / 2, yc - 0.13, s], [w / 2, yc - 0.13, e]], [0.1, 0.17], 0.5, [1, 0, 0], { col: acc, sec: S5 });
    if (due(B)) yield;
    for (const g of [0, 1]) for (const [a, y, r, sag] of low ? [[0.4, 3.62, 0.07, 0.16]] : [[0.34, 3.5, 0.07, 0.14], [0.52, 3.88, 0.05, 0.2]]) {
      const u = g ? w - a : a; if (L.solid(g ? w + 0.5 : -0.5, f + 3.6, m)) cable(U, 'chitin', [u, f + y, s], [u, f + y, e], sag, r, { col: acc });
    }
    if (due(B)) yield;
  }
}

// ---- the Long Throat: rings of cartilage open below, one every couple of metres, their horns rooted in the walls three metres up; on the
// shell's bone a leg under each; two nerve cables with their thin threads of light, and a keel along the crown - all round the deck
function* longThroat(B, h) {
  const f = h.feet, low = B.low, acc = ACC[h.deck] || SEA, c = B.cells, X = (h.box[0] + h.box[3] + 1) / 2, Z = (h.box[2] + h.box[5] + 1) / 2, R1 = (h.box[3] - h.box[0] + 1) / 2 + 1;
  const open = (a, r, y) => !c.solid(floor(X + cos(a) * r), floor(y), floor(Z + sin(a) * r));
  // the way's faces at a bearing: [the inner, the outer], 0: none there
  const band = (a, y) => {
    let r = R1; while (r > 6 && !open(a, r, y)) r -= 0.05; if (r > R1 - 0.1) { r = R1 - 3; let q = r; while (q > 6 && open(a, q, y)) q -= 0.05; return [q > 6 ? q : 0, 0]; }
    let q = r; while (q > 6 && open(a, q, y) && r - q < 6) q -= 0.05; return [r - q < 5.6 ? q : 0, r];
  };
  const mid = [], wide = [], roof = [0, 0.5, 1, 1.5, 2].map(() => []), nth = (v, k) => v.sort((p, q) => p - q)[floor((v.length - 1) * k)];
  for (let i = 0; i < 48; i++) {
    const a = (i + 0.37) / 48 * TAU, b = band(a, f + 3.5); if (!b[0] || !b[1]) continue;
    mid.push((b[0] + b[1]) / 2); wide.push((b[1] - b[0]) / 2);
    roof.forEach((v, k) => { for (const g of [-1, 1]) { const r = (b[0] + b[1]) / 2 + g * k * 0.5, y = c.top(floor(X + cos(a) * r), floor(Z + sin(a) * r), h.box[4], f + 2); if (y === y) v.push(y - f); } });
  }
  if (mid.length < 8) return;
  const R = nth(mid, 0.5), W = nth(wide, 0.5), top = roof.map((v) => (v.length ? nth(v, 0.4) : 5)), roofAt = (x) => { const t = clamp(x / 0.5, 0, 3.99), i = floor(t); return lerp(top[i], top[i + 1], t - i); };
  const nr = max(16, 4 * round(TAU * R / (low ? 4.4 : 2.2) / 4)), T = [0, 0, 1], flip = [[-1, 0, 0], UP, [0, 0, -1]];
  B.glow = acc; B.amb = 0.025;
  for (let i = 0; i < 16; i++) { const a = (i + 0.5) / 16 * TAU; B.lamp([X + cos(a) * R, f + 4.4, Z + sin(a) * R], 3, i % 2 ? 0.4 : 1.1); }
  yield;
  B.kit('ring', 'cart', () => sketch((b, name) => {
    const pts = [[W + 0.4, 3.1, 0], [W - 0.06, 3.2, 0], [W - 0.26, 3.75, 0]];
    for (let j = 1; j <= 5; j++) { const t = j / 5, x = lerp(W - 0.3, 0, t); pts.push([x, min(lerp(4.1, max(...top) - 0.2, sin(t * PI / 2)), roofAt(x) - 0.18), 0]); }
    b.loft(name, rail(pts, [0, 0, -1]), WEDGE, (t) => { const e = 1 + 0.5 * smooth(0.3, 0, t); return [0.14 * e, 0.24 * e]; }, { ao: (i) => (i < 2 ? 0.55 : 1) });
  }));
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU, F = band(a, f + 3.5), m = spoke([X, Z], a, f);
    for (const g of [0, 1]) if (F[g] && abs(F[g] - R) < 2.9) { const k = mat([R, 0, 0], g ? null : flip); B.put('ring', m.clone().multiply(k), { col: acc }); }
    if (i % 8 === 7) yield;
  }
  for (let i = 0; i < 32; i++) {
    const a = i / 32 * TAU, U = under(B, spoke([X, Z], a)), F = band(a, f + 1.5);
    for (const g of [0, 1]) {
      const v = F[g], sg = g ? -1 : 1; if (!v || abs(v - R) > 2.9) continue;
      if (i % 2 === 0) hose(U, 'bone', [[v + sg * 0.12, f, 0], [v + sg * 0.12, f + 3.12, 0]], [0.115, 0.16], low ? 1.6 : 0.8, [0, 0, g ? -1 : 1], { sec: WEDGE, col: acc }); 
      slit(U, [v + sg * 0.265, f + 0.35, 0], 0.7, [sg, 0, 0], acc, i % 2 ? 0.45 : 0.95);
      if (due(B)) yield;
    }
  }
  // the cables, an eighth of the round at a time, and the keel
  const m = nr / 8;
  for (let q = 0; q < 8; q++) {
    const line = (r, y, sag) => { const o = []; for (let i = 0; i <= m * 2; i++) { const a = (q * m + i / 2) / nr * TAU; o.push([X + cos(a) * r, f + y - (i % 2 ? sag : 0), Z + sin(a) * r]); } return o; };
    for (const g of [-1, 1]) {
      B.loft('bone', rail(line(R + g * 1.24, 3.34, 0.09), UP), S5, 0.07, { col: acc, ao: 0.3 }); if (due(B)) yield;
      const P = line(R + g * 1.12, 3.46, 0.07), F = rail(P, UP), s0 = (q * m) / nr * TAU * R;
      B.loft('vein:' + (h.deck | 0), F, S4, 0.024, { t: (i) => s0 + F.s[i] }); if (due(B)) yield;
    }
    B.loft('bone', rail(line(R, max(...top) - 0.36, -0.08), UP), S6, [0.13, 0.2], { col: acc, ao: 0.7 }); if (due(B)) yield;
  }
}

// ---- stairs: an arch over every step, going down with them, a hand rail along either wall, slits of light in the colour of the deck
// they are nearest to; at the turn the ribs spread from the wall between the flights
function* flight(B, L, y1, y0, o = {}) {
  const U = L.U, w = L.w, hand = [[], []], low = B.low, every = low ? 2 : 1;
  for (let i = 0; i < L.len; i++) {
    const s = i + 0.5, g = L.gap(w / 2, s, y1, y0);
    if (!g || g[1] - g[0] > 7) { for (const q of [0, 1]) yield* railing(q); continue; }
    const top = g[0] + (g[2] ? 4 : 3), col = o.col ? o.col(g[0]) : accentAt(g[0]);
    if (i % 3 === 1) B.lamp(U.at([w / 2, g[0] + 2.4, s]), 2.3, o.k ? o.k(g[0]) : 0.55);
    if (i % every === 0) {
      arch(L, s, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.1, d: 0.115, b: o.b || 0.15, pitch: 0.8, name: 'bone', col });
      if (due(B)) yield;
      if (o.tight && !low) { arch(L, s + 0.5, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.06, d: 0.06, b: 0.09, pitch: 0.6, name: 'chitin', col, bare: true }); if (due(B)) yield; }
    }
    for (const q of [0, 1]) {
      const x = q ? w - 0.2 : 0.2, y = g[0] + (g[2] ? 1.5 : 1);
      if (L.solid(q ? w + 0.5 : -0.5, y, s)) hand[q].push([x, y, s]); else yield* railing(q);
      if (i % 2 === 0 && L.solid(q ? w + 0.5 : -0.5, g[0] + 1.6, s)) slit(U, [q ? w - 0.24 : 0.24, g[0] + (g[2] ? 1.1 : 0.4), s], 0.45, [q ? -1 : 1, 0, 0], col, o.lit ? o.lit(g[0]) : 0.8);
    }
  }
  for (const q of [0, 1]) yield* railing(q);
  function* railing(q) {
    const P = hand[q]; hand[q] = []; if (P.length < 2) return;
    U.loft('bone', rail(P, [1, 0, 0]), S5, [0.045, 0.06], { col: accentAt(P[0][1]), cap: 3 }); if (due(B)) yield;
    U.loft('chitin', rail(P.map((p) => [q ? p[0] + 0.09 : p[0] - 0.09, p[1] - 0.12, p[2]]), [1, 0, 0]), S4, 0.05, { col: accentAt(P[0][1]) }); if (due(B)) yield;
  }
}
// ribs spreading from a corner or a wall's end over a turn: from p (x, z) at the bearings A out to the walls and down them
function* fan(B, p, A, y1, y0, col) {
  const c = B.cells;
  for (const a of A) {
    const dx = cos(a), dz = sin(a), g = gap(c, floor(p[0] + dx), floor(p[1] + dz), y1, y0); if (!g) continue;
    const U = under(B, spoke(p, a)), yc = g[1] - 0.12, T = [0, 0, 1]; let r = 0.3;
    while (r < 9 && !c.solid(floor(p[0] + dx * r), floor(yc - 0.6), floor(p[1] + dz * r))) r += 0.05;
    if (r > 8.9 || r < 1.2) continue;
    const pts = []; for (let i = 0; i <= 7; i++) { const t = i / 7, q = t * PI / 2; pts.push([lerp(0.02, r - 0.11, sin(q)), lerp(g[0] + 3.05, yc, cos(q) ** 0.6), 0]); }
    rib(U, 'bone', pts, 0.13, 0.12, T, { sec: WEDGE, e0: 0.7, e1: 1, col: col(g[0]) }); if (due(B)) yield;
    hose(U, 'bone', [[r - 0.11, g[0] + 3.08, 0], [r - 0.11, g[0], 0]], [0.1, 0.13], 0.5, T, { col: col(g[0]) }); if (due(B)) yield;
  }
}
function* stairs(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box;
  B.glow = accentAt(y0 + 3); B.amb = 0.03;
  for (const x of [x0, x1 - 2]) yield* flight(B, lane(B, x, z0, x + 2, z1, [0, 0, 1]), y1, y0, { col: accentAt });
  const m = (x0 + x1 + 1) / 2; let z = z1 + 1; const c = B.cells, g = gap(c, x0 + 1, z1, y1, y0); if (!g) return;
  while (z > z0 && !c.solid(floor(m), g[0] + 1, z - 1)) z--;                     // (where the wall between the flights ends)
  yield* fan(B, [m, z + 0.02], (B.low ? [30, 90, 150] : [12, 38, 64, 90, 116, 142, 168]).map((d) => d * PI / 180), y1, y0, accentAt);
}
// ---- the way down from the surface: the squeeze. The ribs stand twice as close, the daylight of the first steps dies into green
function* ramp(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, day = [0.72, 0.86, 1], col = (y) => mix3(ACC[1], day, smooth(-7, 0, y));
  B.glow = ACC[1]; B.amb = 0.02;
  const o = { col, tight: true, b: 0.19, k: (y) => 0.3 + 0.5 * smooth(-6, 0, y), lit: (y) => 0.55 + 0.25 * smooth(-9, -14, y) };
  yield* flight(B, lane(B, x1 - 2, z0, x1, z1 - 3, [0, 0, 1]), y1, y0, o);
  yield* fan(B, [x1 - 2 + 0.02, z1 - 2 + 0.02], (B.low ? [20, 45, 70] : [6, 26, 45, 64, 84]).map((d) => d * PI / 180), y1, y0, col);
  yield* flight(B, lane(B, x0, z1 - 2, x1 - 3, z1, [-1, 0, 0]), y1, y0, o);
}
function* foot(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box;
  B.glow = ACC[1]; B.amb = 0.02;
  yield* flight(B, lane(B, x0, z0, x1, z1, [-1, 0, 0]), y1, y0, { tight: true, b: 0.19, k: () => 0.35 });
}
// the towers' corridors: the spokes' frames, closer and lower
function* corridor(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, X = x1 - x0 > z1 - z0, col = ACC[h.deck] || SEA, L = lane(B, x0, z0, x1, z1, X ? [1, 0, 0] : [0, 0, 1]), n = max(1, round(L.len / 1.6));
  B.glow = col; B.amb = 0.025; B.lamp([(x0 + x1 + 1) / 2, y0 + 2.6, (z0 + z1 + 1) / 2], 4, 0.6);
  for (let i = 0; i < n; i++) {
    const s = (i + 0.5) * L.len / n, g = L.gap(L.w / 2, s, y1, y0); if (!g) continue;
    arch(L, s, { y0: g[0], ys: g[0] + 3.04, yc: g[1] - 0.1, d: 0.12, b: 0.17, name: 'bone', col }); if (due(B)) yield;
    for (const q of [0, 1]) if (L.solid(q ? L.w + 0.5 : -0.5, g[0] + 0.9, s)) slit(L.U, [q ? L.w - 0.27 : 0.27, g[0] + 0.35, s], 0.6, [q ? -1 : 1, 0, 0], col, 0.7);
    if (!B.low && i) arch(L, s - L.len / n / 2, { y0: g[0], ys: g[0] + 3.04, yc: g[1] - 0.06, d: 0.06, b: 0.09, name: 'chitin', col, bare: true }); if (due(B)) yield;
  }
}
for (const f of [longThroat, stairs, ramp, foot, corridor, spokes]) f.free = true;
for (const f of [foot, corridor, spokes]) f.way = true;                      // (these are drawn with their deck's other ways: one set of meshes)
// ---- the vestibule: ten ribs a metre apart pressing low over the seal-door, then rising toward the column's light
function* vestibule(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, L = lane(B, x0, z0, x1, z1, [0, 0, -1]), f = y0, low = B.low, col = SEA;
  B.glow = col; B.amb = 0.018;
  B.lamp([(x0 + x1 + 1) / 2 + 1, f + 3, z0 + (z1 - z0) * 0.55], 2.6, 0.5); B.lamp([x0 - 1, f + 3, z0 - 2], 5, 1.5);
  for (let i = 0; i < L.len; i += low ? 2 : 1) {
    const s = i + 0.5, t = i / (L.len - 1), yc = f + lerp(3.72, 6.3, smooth(0.45, 1, t));
    arch(L, s, { y0: f, ys: f + 3.04, yc, d: 0.13, b: 0.19, pitch: 0.42, name: 'bone', col }); if (due(B)) yield;
    if (!low) { arch(L, s + 0.5, { y0: f, ys: f + 3.1, yc: yc + 0.1, d: 0.07, b: 0.12, pitch: 0.4, name: 'chitin', col, bare: true }); if (due(B)) yield; }
    // (struts from each rib's back up into the dark)
    for (const u of [0.24, 0.5, 0.76]) if (f + 7 - yc > 0.8) { blade(L.U, 'chitin', [L.w * u, f + 7.02, s], [L.w * u, lerp(f + 3.2, yc, sin(PI * u) ** 0.6), s], 0.1, 0.05, 0.07, [0, 0, 1], { lift: [1, 0, 0], bow: 0.25 * (u - 0.5), n: 2, col }); if (due(B)) yield; }
    if (i % 2) for (const q of [0, 1]) if (L.solid(q ? L.w + 0.5 : -0.5, f + 0.9, s)) slit(L.U, [q ? L.w - 0.275 : 0.275, f + 0.35, s], 0.7, [q ? -1 : 1, 0, 0], col, 0.35 + 0.5 * t);
  }
  hose(B, 'cart', [[(x0 + x1 + 1) / 2, f + 3.72, z1 + 1], [(x0 + x1 + 1) / 2, f + 3.8, z0 + (z1 - z0) * 0.6]], [0.1, 0.16], 0.3, [1, 0, 0], { col });
}
vestibule.free = true;

// ------------------------------------------------------------------------------------------------- the great rooms
// how far the wall is from (x, z) along a bearing at height y (metres), or 0
function reach(c, x, z, a, y, r0, r1) { const dx = cos(a), dz = sin(a), Y = floor(y); for (let r = r0; r < r1; r += 0.05) if (c.solid(floor(x + dx * r), Y, floor(z + dz * r))) return r; return 0; }
// an organ pipe standing on p (or hanging from it: len < 0): foot, mouth, body and lip
const PIPE = [[0, 0.62, 0.5], [0.08, 1, 1], [0.2, 1, 1], [0.215, 0.7, 0.35], [0.25, 0.7, 0.35], [0.265, 1, 1], [0.94, 1, 1], [0.955, 1.22, 1], [1, 1.22, 0.8], [1, 0.8, 0.15]];
const pipeGeo = (n) => () => sketch((b, name) => b.loft(name, rail(PIPE.map((q) => [0, q[0], 0]), [0, 0, 1]), ringSec(n), (t, i) => PIPE[i][1], { ao: (i) => PIPE[i][2] }));
function pipe(B, p, len, r) { B.kit('pipe', 'bone', pipeGeo(B.low ? 5 : 8)); return B.put('pipe', mat(p, len < 0 ? [[-1, 0, 0], [0, -1, 0], [0, 0, 1]] : [[1, 0, 0], UP, [0, 0, 1]], [r, abs(len), r])); }

// ---- the Shelf Wards: two storeys of niches down either wall. Organ pipes stand between the niches, each niche has its hood of bone, a toothed
// edge and a rail of ribs run along the catwalks, and the vault's ribs meet on a hanging keel: a long nave with cold light from its walls
const COLD = [0.8, 0.95, 1];
function* shelf(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, xm = (x0 + x1 + 1) / 2, zm = (z0 + z1) >> 1, col = COLD, slabs = [];
  for (let y = f + 1; y < y1; y++) if (c.solid(x0, y, zm) && c.open(x0, y + 1, zm) && c.open(x0, y - 1, zm)) slabs.push(y);
  let W = 1; if (slabs.length) while (W < 5 && c.solid(x0 + W, slabs[0], zm)) W++;
  B.glow = col; B.amb = 0.025;
  const side = (g, z, y = 0) => (g ? mat([x1 + 1, y, z], [[-1, 0, 0], UP, [0, 0, -1]]) : mat([x0, y, z], [[1, 0, 0], UP, [0, 0, 1]])), wall = (g) => (g ? x1 + 1 : x0 - 1);
  const feet = [f, ...slabs.map((y) => y + 1)], last = feet[feet.length - 1], bone = (z) => c.at(x0 - 1, y1 - 1, z) === CLS.BONE || c.at(x1 + 1, y1 - 1, z) === CLS.BONE;
  const hoods = [], pillars = [], edges = [];
  for (let z = z0; z <= z1; z++) for (const g of [0, 1]) {
    feet.forEach((y, k) => {
      if (c.open(wall(g), y, z) && c.open(wall(g), y + 1, z) && c.solid(wall(g), y + 2, z) && !c.open(wall(g), y, z + 1) && !c.open(wall(g), y, z - 1)) {
        if (y === last) hoods.push(side(g, z + 0.5, y)); B.lamp([g ? x1 + 0.6 : x0 + 0.4, y + 1.4, z + 0.5], 1.5, 0.5);
      }
    });
    if (!bone(z) && bone(z - 1) && bone(z + 1) && c.solid(wall(g), f + 1, z) && c.solid(wall(g), last + 1, z)) pillars.push(side(g, z + 0.5));
  }
  for (const y of slabs) for (let z = z0; z + 1 <= z1; z += 2) for (const g of [0, 1]) {
    const x = g ? x1 + 1 - W : x0 + W - 1, o = g ? x - 1 : x + 1;
    if ([z, z + 1].every((q) => c.at(x, y + 1, q) === CLS.BARS && c.open(o, y, q))) edges.push(side(g, g ? z + 2 : z, y));
  }
  yield;
  const Tu = [1, 0, 0], Tz = [0, 0, 1], halves = [-1, 1];
  yield* B.module('hood', hoods, function* (b) {
    for (const g of halves) rib(b, 'bone', [[0.1, 0, 0.66 * g], [0.1, 1.1, 0.66 * g], [0.1, 2, 0.64 * g], [0.12, 2.44, 0.46 * g], [0.14, 2.8, 0.18 * g], [0.15, 3.05, 0]], 0.1, 0.085, Tu, { e0: 1.2, e1: 0.8, sec: S6, col });
    blade(b, 'bone', [0.14, 2.7, 0], [0.24, 3.5, 0], 0.1, 0.03, 0.06, Tz, { lift: Tu, n: 2, col });
    yield;
  });
  for (const m of hoods) { const U = under(B, m); sheet(U, 'glowSoft', [0.24, 2.42, 0], Tz, UP, 0.42, 0.42, col, 0.75); }
  // three pipes between two niches, through every storey
  yield* B.module('pillar', pillars, function* (b) {
    for (let k = 0; k < feet.length; k++) {
      const y = feet[k], top = k + 1 < feet.length ? feet[k + 1] - 1 : min(y + 3.2, y1 + 0.2), H = top - y;
      for (const [t, q, r] of low ? [[0, 1, 0.12]] : [[-0.23, k + 1 < feet.length ? 1 : 0.8, 0.085], [0, 1, 0.115], [0.23, k + 1 < feet.length ? 1 : 0.88, 0.085]]) {
        b.loft('bone', rail(PIPE.map((v) => [0.14, y + v[0] * H * q, t]), Tz), ringSec(low ? 5 : 7), (u, i) => r * PIPE[i][1], { ao: (i) => PIPE[i][2], col }); yield;
      }
    }
  });
  // the catwalk's edge: a dark ribbed fascia with bone teeth, ribs bowed out to a hand rail
  const E = [[0.01, 0.99], [0.2, 0.93], [0.27, 0.6], [0.2, 0.2], [0.01, 0.03]];
  for (const y of slabs) for (const g of [0, 1]) {
    const x = g ? x1 + 1 - W : x0 + W - 1, o = g ? x - 1 : x + 1; let a = -1;
    for (let z = z0; z <= z1 + 1; z++) {
      const on = z <= z1 && c.solid(x, y, z) && c.open(o, y, z); if (on && a < 0) a = z; if (on || a < 0) continue;
      const U = under(B, side(g, g ? z : a, y)), n = max(1, round((z - a) * (low ? 0.5 : 1))), R = [], l = z - a; for (let i = 0; i < n; i++) R.push([i / n * l, 0.8], [(i + 0.12) / n * l, 1], [(i + 0.88) / n * l, 1]); R.push([l, 0.8]); a = -1;
      for (let q = 0; q + 1 < R.length; q += 24) { const k = R.slice(q, q + 25); if (k.length > 1) U.skin('chitin', k.length, E.length, (i, j) => [W + E[j][0] * k[i][1], E[j][1], k[i][0], k[i][1] < 1 ? 0.35 : 1], { col, gi: 0.4 }); if (due(B)) yield; }
    }
  }
  yield* B.module('edge', edges, function* (b) {
    const n = low ? 2 : 4;
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n * 2; if (!low) blade(b, 'bone', [W + 0.17, 0.92, t], [W + 0.25, 0.04, t], 0.05, 0.02, 0.06, Tz, { lift: Tu, bow: 0.02, n: 2, col }); rib(b, 'bone', [[W + 0.05, 0.98, t], [W + 0.24, 1.25, t], [W + 0.26, 1.6, t], [W + 0.02, 1.92, t], [W - 0.45, 2.08, t]], 0.045, 0.05, Tz, { sec: S5, e0: 1.2, e1: 0.9, col }); yield; }
    b.loft('bone', rail([[W - 0.5, 2.08, 0], [W - 0.5, 2.08, 2]], UP), S6, [0.05, 0.075], { col }); yield;
  });
  // the vault: a rib from every pillar to the keel, a slighter one between; under the keel a second, tied to it
  const ys = min(last + 3.04, y1 + 0.2), top = (x, z) => { const y = c.top(floor(x), z, y1, f + 3); return y === y ? y : y1 + 1; };
  for (let z = z0; z <= z1; z++) {
    const big = !bone(z), Z = z + 0.5; if (low && !big) continue;
    for (const g of [0, 1]) {
      const wx = g ? x1 + 1 : x0, sg = g ? -1 : 1; if (!c.solid(wall(g), floor(ys + 0.4), z)) continue;
      const pts = []; for (let i = 0; i <= 8; i++) { const t = i / 8, x = lerp(wx + sg * 0.14, xm, 1 - cos(t * PI / 2)); pts.push([x, min(lerp(ys, y1 + 0.8, 0.9 * sin(t * PI / 2) + 0.1 * t), top(x, z) - 0.15), Z]); }
      if (big) hose(B, 'bone', pts, (t) => [0.15, 0.17 - 0.04 * t], 0.9, [0, 0, g ? -1 : 1], { sec: WEDGE, col }); else rib(B, 'chitin', pts, 0.09, 0.08, Tz, { e0: 1, e1: 1, sec: S4, col });
      if (due(B)) yield;
      if (big && !low) blade(B, 'bone', [xm - sg * 1.5, top(xm - sg * 1.5, z) - 0.25, Z], [xm - sg * 0.05, y1 - 0.55, Z], 0.08, 0.05, 0.07, Tz, { bow: -0.18, col });
    }
    if (big && z + 1 < z1) { hose(B, 'chitin', [[xm, y1 + 0.78, Z], [xm, y1 + 0.78, Z + 2]], [0.13, 0.17], 0.5, Tu, { col, sec: S5 }); if (!low) hose(B, 'bone', [[xm, y1 - 0.6, Z], [xm, y1 - 0.6, Z + 2]], [0.1, 0.13], 0.67, Tu, { col, sec: S5 }); if (due(B)) yield; }
    if (z % 8 === 1) B.lamp([xm, y1 - 0.8, Z], 3.4, 0.4);
  }
  // the far end: ribs rising from a boss over the bridge, a pale light behind them
  for (const [z, d] of [[z0, -1], [z1, 1]]) {
    if (!c.solid(floor(xm), last + 2, z + d)) continue;
    const Z = d < 0 ? z + 0.14 : z + 0.86, y = last + 3.1;
    for (let i = 0; i < 7; i++) { const a = (i + 0.5) / 7 * PI, r = min(3.6, 1.7 + 1.1 * sin(a)); if (!blade(B, 'bone', [xm + cos(a) * 0.3, y + sin(a) * 0.3, Z], [xm + cos(a) * r * 1.35, min(y + sin(a) * r, y1 + 0.7), Z], 0.12, 0.05, 0.08, Tz, { col })) continue; if (due(B)) yield; }
    drum(B, 'bone', [xm, y, Z], Tz, UP, 0.34, 0.24, { col }); sheet(B, 'glowSoft', [xm, y + 0.4, Z - d * 0.1], Tu, UP, 2.6, 2, col, 0.4); B.lamp([xm, y + 0.4, Z - d], 3, 0.8);
  }
}
shelf.free = true;

// ---- the Bell-Well: a cage of rods round the open middle, hung between a crown ring and the balcony's rail, the dome's ribs on its shoulders
const BRONZE = [1, 0.66, 0.3];
function* bellWell(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, X = (x0 + x1) / 2 + 0.5, Z = (z0 + z1) / 2, Zc = floor(Z) === Z ? Z : Z + 0.0, col = BRONZE, T = [0, 0, 1], n = low ? 8 : 16;
  let slab = 0, hand = 0; for (let y = f + 1; y < y1 - 1; y++) if (c.solid(floor(X + 3.6), y, floor(Zc)) && c.open(floor(X + 3.6), y + 1, floor(Zc))) { slab = y; break; }
  if (!slab) return;
  for (let y = slab + 1; y < slab + 4; y++) if (c.at(floor(X + 2.1), y, floor(Zc)) === CLS.BARS) hand = y + 1;
  B.glow = col; B.amb = 0.025; B.lamp([X, y1 - 1, Zc], 5, 1.2); B.lamp([X, slab + 0.4, Zc], 4, 0.5);
  const ring = function* (name, r, y, w, pitch, k = 8) { for (let q = 0; q < k; q++) { const P = []; for (let i = 0; i <= 4; i++) { const a = (q + i / 4) / k * TAU; P.push([X + cos(a) * r, y, Zc + sin(a) * r]); } hose(B, name, P, w, pitch, UP, { col, gi: 0.5 }); if (due(B)) yield; } };
  yield* ring('metal', 2.42, slab + 1.2, [0.13, 0.17], 0.3);
  yield* ring('metal', 2.16, y1 - 0.35, [0.14, 0.2], 0.3);
  if (hand) yield* ring('bone', 2.12, hand + 0.08, [0.06, 0.09], 0.26);
  if (!low) yield* ring('chitin', 1.25, y1 + 0.55, [0.1, 0.13], 0.22);
  const ys = slab + 4.05;
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * TAU, U = under(B, spoke([X, Zc], a)), wy = min(ys + 0.6, y1 + 0.4), w = reach(c, X, Zc, a, wy, 3, 9);
    // the rods, two and two, with a weight of bone on each
    if (hand) { U.loft('metal', rail([[2.16, y1 - 0.4, 0], [2.14, hand + 0.1, 0]], T), S5, 0.03, { col }); drum(U, 'bone', [2.15, lerp(hand, y1, 0.35 + 0.3 * (i % 2)), 0], UP, T, 0.1, 0.26, { col }); if (due(B)) yield; }
    if (w) {
      const top = (r) => { const y = c.top(floor(X + cos(a) * r), floor(Zc + sin(a) * r), y1, f + 3); return y === y ? y : y1 + 1; }, pts = [];
      for (let j = 0; j <= 7; j++) { const t = j / 7, r = lerp(w - 0.14, 2.2, 1 - cos(t * PI / 2)); pts.push([r, min(lerp(ys, y1 - 0.2, sin(t * PI / 2)), top(r) - 0.16), 0]); }
      hose(U, 'bone', pts, [0.14, 0.14], 0.5, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;
      blade(U, 'metal', [2.2, y1 - 0.3, 0], [1.3, y1 + 0.5, 0], 0.09, 0.05, 0.05, T, { col, n: 2 });
      // a chain from the shoulder, short, a plumb of bone at its end
      if (!low && i % 2) { const r = 3.5, yt = top(r) - 0.3, yb = max(ys + 0.1, yt - 1.6); if (yt - yb > 0.6) { hose(U, 'metal', [[r, yt, 0], [r, yb + 0.25, 0]], 0.035, 0.12, T, { cut: 0.4, sec: S4, col }); blade(U, 'bone', [r, yb + 0.36, 0], [r, yb, 0], 0.075, 0.02, 0.075, T, { n: 2, col }); } }
    }
    if (due(B)) yield;
  }
  sheet(B, 'glowSoft', [X, y1 + 0.4, Zc], [1, 0, 0], T, 2.4, 2.4, col, 0.5);
}
bellWell.free = true; bellWell.feet = [-11];

// ---- the Choir Crown: the dome is the organ. Its ribs run up to a sounding ring, pipes hang between them in long waves, the four bone pillars open into fans,
// and the whole north wall is a facade of pipes over the alcoves
const VIOLET = [0.62, 0.46, 1], INDIGO = [0.36, 0.42, 1];
function* choirCrown(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, X = (x0 + x1 + 1) / 2, Z = (z0 + z1 + 1) / 2, T = [0, 0, 1], col = VIOLET, yt = y1 + 1;
  B.glow = col; B.amb = 0.028;
  const top = (x, z) => { const y = c.top(floor(x), floor(z), y1, f + 2); return y === y ? y : yt; };
  B.lamp([X, yt - 1.6, Z], 7, 1.7); B.lamp([X, f + 4, Z - 1], 5, 0.7);
  for (const q of [-1, 1]) B.lamp([X + q * 7, f + 4.2, z0 + 5], 5, 0.8);
  const rr = 2.5, ring = function* (name, r, y, w, pitch, k = 8) { for (let q = 0; q < k; q++) { const P = []; for (let i = 0; i <= 4; i++) { const a = (q + i / 4) / k * TAU; P.push([X + cos(a) * r, y, Z + sin(a) * r]); } hose(B, name, P, w, pitch, UP, { col, gi: 0.5 }); if (due(B)) yield; } };
  yield* ring('bone', rr, yt - 0.42, [0.16, 0.24], 0.3); if (!low) { yield* ring('chitin', rr * 0.55, yt - 0.3, [0.1, 0.14], 0.24, 4); yield* ring('bone', 5.7, yt - 0.62, [0.09, 0.14], 0.8); }
  sheet(B, 'glowSoft', [X, yt - 0.3, Z], [1, 0, 0], T, 2.6, 2.6, col, 0.8);
  const n = low ? 8 : 16;
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * TAU, U = under(B, spoke([X, Z], a)); let w = 0, ys = f + 3.15;
    for (; ys < yt - 3; ys += 0.5) if ((w = reach(c, X, Z, a, ys, 5, 14)) && reach(c, X, Z, a, ys + 1, 5, 14)) break;
    if (!w) continue;
    const pts = [[w - 0.14, ys, 0]]; for (let j = 0; j <= 9; j++) { const t = j / 9, r = lerp(w - 0.2, rr, 1 - cos(t * PI / 2)); pts.push([r, min(lerp(max(ys + 0.5, yt - 5), yt - 0.36, sin(t * PI / 2)), top(X + cos(a) * r, Z + sin(a) * r) - 0.2), 0]); }
    hose(U, 'bone', pts, (t) => [0.2, 0.2 - 0.05 * t], 0.95, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;
    // the hung pipes between this rib and the next: two ranks, their length a slow wave round the dome
    for (const [r, m, len, wd] of low ? [[4.4, 2, 2.6, 0.13]] : [[4.1, 3, 2.9, 0.12], [7.2, 5, 1.9, 0.1]]) for (let k = 0; k < m; k++) {
      const b = a + (k + 1) / (m + 1) / n * TAU, x = X + cos(b) * r, z = Z + sin(b) * r, y = top(x, z) + 0.05, L = len * (0.72 + 0.28 * cos(b * 4)) * (0.86 + 0.14 * cos((k - (m - 1) / 2) * 1.6));
      if (y - L > f + 3.3 && y > f + 6) pipe(B, [x, y, z], -L, wd * (0.8 + 0.2 * cos(k * 2.1)));
    }
    if (due(B)) yield;
  }
  // the pillars (whatever single columns of bone stand in the room): a fluted sleeve, a fan of ribs to the vault
  for (let x = floor(X) - 8; x <= X + 8; x++) for (let z = floor(Z) - 8; z <= Z + 8; z++) {
    if (c.at(x, f + 1, z) !== CLS.BONE || c.at(x, f + 4, z) !== CLS.BONE || c.solid(x + 1, f + 1, z) || c.solid(x - 1, f + 1, z) || c.solid(x, f + 1, z + 1) || c.solid(x, f + 1, z - 1)) continue;
    const px = x + 0.5, pz = z + 0.5, yp = top(x + 1.5, z), Q = []; for (let y = f; y < yp - 2.2; y += 0.55) Q.push([px, y, pz], [px, y + 0.27, pz]); Q.push([px, yp - 2.2, pz]);
    B.loft('bone', rail(Q, T), LOBES, (t, i) => (i % 2 ? 0.78 : 0.74), { ao: (i) => (i % 2 ? 1 : 0.55), col, force: true }); if (due(B)) yield;
    for (let k = 0; k < (low ? 4 : 8); k++) { const a = (k + 0.5) / (low ? 4 : 8) * TAU, U = under(B, spoke([px, pz], a)), pts = []; for (let j = 0; j <= 5; j++) { const t = j / 5; pts.push([0.5 + 1.5 * t * t, lerp(yp - 3.4, yp - 0.12, sin(t * PI / 2)), 0]); } rib(U, 'bone', pts, 0.1, 0.13, T, { sec: S5, e0: 0.8, e1: 0.7, col }); if (due(B)) yield; }
  }
  // the facade over the alcoves: ranks of pipes on a wind chest, rising and falling like three towers
  let zf = null; for (let z = floor(Z); z > z0 - 4; z--) if (c.solid(floor(X) - 1, f + 4, z)) { zf = z + 1; break; }
  if (zf === null) return;
  const xa = X - 10.5, xb = X + 10.5, st = low ? 0.9 : 0.46; B.lamp([X, f + 5, zf + 2.6], 5, 1.1);
  for (let x = xa, k = 0; x <= xb; x += st, k++) {
    if (!c.solid(floor(x), f + 4, zf - 1)) continue;
    const u = (x - X) / 10.5, tw = 0.5 + 0.5 * cos(u * PI * 3), H = min(2 + 2.9 * tw * (1 - 0.35 * abs(u)) + 0.18 * (k % 2), top(x, zf) - f - 3.5), r = st * (0.3 + 0.12 * tw);
    if (H > 0.8) pipe(B, [x, f + 3.3, zf + 0.12 + r + (k % 2 ? 0.14 : 0)], H, r);
    if (k % 12 === 11) yield;
  }
  for (let x = xa; x < xb - 1; x += 2) { if (c.solid(floor(x + 1), f + 4, zf - 1)) { hose(B, 'chitin', [[x, f + 3.22, zf + 0.22], [x + 2, f + 3.22, zf + 0.22]], [0.13, 0.22], 0.28, T, { col, gi: 0.6 }); if (due(B)) yield; } }
  for (const q of [-7, 0, 7]) sheet(B, 'glowSoft', [X + q, f + 4.6, zf + 0.75], [1, 0, 0], UP, 2.6, 2.4, q ? INDIGO : col, 0.32);
}
choirCrown.free = true;

// ---- the Paddock: a socket of bone open to the sky. Ribs climb from the wall to a ring about the shaft; the day falls through it
const SKY = [0.62, 0.78, 1];
function* paddock(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, X = (x0 + x1 + 1) / 2, Z = (z0 + z1 + 1) / 2, T = [0, 0, 1], col = SKY, yt = y1 + 1, n = low ? 8 : 16;
  B.glow = col; B.amb = 0.03; B.lamp([X, yt - 0.6, Z], 6, 1.9); B.lamp([X, f + 1.2, Z], 5, 0.7);
  const top = (r, a) => { const y = c.top(floor(X + cos(a) * r), floor(Z + sin(a) * r), y1, f + 2); return y === y ? y : yt; };
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * TAU, U = under(B, spoke([X, Z], a)), w = reach(c, X, Z, a, f + 3.6, 5, 10); if (!w) continue;
    const glass = c.at(floor(X + cos(a) * (w + 0.2)), f + 3, floor(Z + sin(a) * (w + 0.2))) === CLS.GLASS, v = reach(c, X, Z, a, f + 1.5, 5, 10), W1 = reach(c, X, Z, a, f + 5.4, 5, 10) || w;
    const pts = [[w - 0.14, f + 3.1, 0], [W1 - 0.16, f + 5, 0]]; for (let j = 1; j <= 8; j++) { const t = j / 8, r = lerp(W1 - 0.3, 1.95, t), y = top(r, a); pts.push([r, min(lerp(f + 5.8, yt - 0.3, sin(t * PI / 2)), y - 0.16), 0]); }
    hose(U, 'bone', pts, (t) => [0.19, 0.24 - 0.09 * t], 0.8, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;
    if (v && !glass) { hose(U, 'bone', [[v - 0.13, f, 0], [v - 0.13, f + 3.1, 0]], [0.12, 0.2], 0.62, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield; }
    if (!low) { const b = a + PI / n, q = [], V = under(B, spoke([X, Z], b)), w2 = reach(c, X, Z, b, f + 5.4, 5, 10) || W1; for (let j = 0; j <= 7; j++) { const t = j / 7, r = lerp(w2 - 0.2, 2.1, t), y = top(r, b); q.push([r, min(lerp(f + 5.2, yt - 0.25, sin(t * PI / 2)), y - 0.1), 0]); } rib(V, 'chitin', q, 0.11, 0.09, T, { sec: S4, e0: 1, e1: 0.7, col }); if (due(B)) yield; }
  }
  for (const [name, r, y, w, p] of [['bone', 1.95, yt - 0.3, [0.2, 0.26], 0.32], ['chitin', 2.5, yt - 0.42, [0.1, 0.13], 0.24]]) for (let q = 0; q < 8; q++) { const P = []; for (let i = 0; i <= 4; i++) { const a = (q + i / 4) / 8 * TAU; P.push([X + cos(a) * r, y, Z + sin(a) * r]); } hose(B, name, P, w, p, UP, { col }); if (due(B)) yield; }
  for (let i = 0; i < 16; i++) { const a = (i + 0.5) / 16 * TAU, U = under(B, spoke([X, Z], a)); blade(U, 'bone', [1.82, yt - 0.35, 0], [1.3, yt - 0.85, 0], 0.13, 0.03, 0.07, T, { bow: 0.05, n: 2, col }); }
  // the day itself: a shaft of it to the floor, and the pool it makes there
  B.shaft([X, yt + 0.6, Z], 1.5, 11.5, col, 0.4, 3); B.shaft([X, yt + 0.6, Z], 0.8, 9, [0.86, 0.94, 1], 0.4, 2);
  sheet(B, 'glowSoft', [X, f + 0.04, Z], [1, 0, 0], T, 2.6, 2.6, col, 0.55);
}
function* lightShaft(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, X = (x0 + x1 + 1) / 2, Z = (z0 + z1 + 1) / 2, hw = (x1 - x0 + 1) / 2, col = SKY;
  B.glow = col; B.amb = 0.05; B.lamp([X, y1 + 0.7, Z], 3.5, 2.2);
  for (let y = y0 + 0.5; y < y1 + 1; y += 1) for (let k = 0; k < 4; k++) { const a = k * PI / 2, U = under(B, spoke([X, Z], a)); hose(U, 'bone', [[hw - 0.12, y, -hw], [hw - 0.12, y, hw]], [0.12, 0.16], 0.25, UP, { col }); if (due(B)) yield; }
  for (let k = 0; k < 4; k++) { const a = (k + 0.5) * PI / 2, U = under(B, spoke([X, Z], a)); hose(U, 'chitin', [[hw * 1.3, y0, 0], [hw * 1.3, y1 + 0.95, 0]], 0.15, 0.3, [0, 0, 1], { col }); }
  B.shaft([X, y1 + 0.9, Z], 1, 7, [0.86, 0.94, 1], 0.5, 2);
}
paddock.free = lightShaft.free = true;

// ------------------------------------------------------------------------------------------------- the table
export const GREAT = {
  column_core: well,
  'landing_d*': landing,
  'spoke*': spokes, 'throat_*': longThroat,
  'stair_*': stairs, masks_stair: stairs, ramp, ramp_foot: foot, 'tower_*': corridor, vestibule,
  shelf_n: shelf, shelf_s: shelf, bell_well: bellWell, choir_crown: choirCrown, paddock, light_shaft: lightShaft,
};

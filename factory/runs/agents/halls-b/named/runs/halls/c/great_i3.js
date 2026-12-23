// The great spaces of a v2 hive (WP-33, layout.md 3, 4.1, 4.5, 4.7, 4.8, 5.4): the Vital Column and its three landings, the way
// down from the surface, the stair towers, the Long Throats, the Catacomb with the Bell-Well, the Choir Crown and the
// Paddock - every place with height and a long view. One function a hall, (B, h) => a generator that adds the hall's parts to
// its Builder in small steps (halls_core.js: the frame, the cells, the mask, the light); halls.js calls them.
//
//   GREAT: { <hall id, or a prefix with a *>: function* (B, h) }
//
// Everything is read from the voxels: where the rail stands, where the walls and the vault are, which bays are open. What
// has no wall behind it, or stands where a person, a device, a doorway or a main is, is left out piece by piece.
import { CLS, TAU, clamp, cross, curve, lerp, mat, rail, ringSec, smooth } from './halls_core.js';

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
  o.at = (q) => xp(e, q);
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
// a vertebra: a short drum with a lip at each rim, its middle at p, along `way` (unit), across `side`; r its radius, h its height
const DRUM = [[-0.5, 0.62, 0.35], [-0.46, 0.95, 0.75], [-0.28, 1, 1], [0, 0.8, 0.8], [0.28, 1, 1], [0.46, 0.95, 0.75], [0.5, 0.62, 0.35]], DRUM_LOW = [DRUM[0], DRUM[2], DRUM[4], DRUM[6]];
function drum(B, name, p, way, side, r, h, o = {}) {
  const R = B.low ? DRUM_LOW : DRUM, F = rail(R.map((q) => [p[0] + way[0] * q[0] * h, p[1] + way[1] * q[0] * h, p[2] + way[2] * q[0] * h]), side);
  const rr = Array.isArray(r) ? r : [r, r];
  return B.loft(name, F, B.low ? S6 : S8, (t, i) => [rr[0] * R[i][1], rr[1] * R[i][1]], Object.assign({ ao: (i) => R[i][2] }, o));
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
  const pl = B.pile(name), i0 = pl.nv; pl.need(4, 6);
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
  return { r: hypot(a, b), V, S, at: V.map((p) => atan2(p[1] - AXIS[1], p[0] - AXIS[0])) };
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

  // ---- the piers: eight ribbed shafts through the whole well, a vertebra clasped round each every metre or so - its long process
  // raking down toward the light, its side ones up along the shaft - and a small lamp under every process: eight lines of light, 33 m long
  const nv = 9, y0 = f - 0.35, dy = (rim - y0) / nv;
  for (let k = 0; k < 8; k++) {
    const U = under(B, spoke(AXIS, O.at[k])), T = [0, 0, 1], R = O.r;
    for (let i = 0; i < nv; i++) {
      const a = y0 + i * dy, m = a + dy * 0.5, col = tint(m), w = 1 + 0.32 * smooth(5.5, 9.2, m - f);
      hose(U, 'chitin', [[R, a, 0], [R, a + dy, 0]], 0.27 * w, 0.28, T, { sec: LOBES, col, gi: 0.35 });
      if (drum(U, 'bone', [R - 0.02, m, 0], UP, T, [0.46 * w, 0.42 * w], 0.36, { col })) {
        blade(U, 'bone', [R - 0.36, m + 0.02, 0], [R - 1.0 * w, m - 0.5, 0], 0.15, 0.035, 0.05, T, { bow: 0.1, col });
        for (const g of [-1, 1]) blade(U, 'bone', [R - 0.12, m, g * 0.34 * w], [R - 0.3, m + 0.62, g * 0.5 * w], 0.085, 0.02, 0.045, [1, 0, 0], { lift: [0, 0, g], bow: 0.12, col });
        const p = [R - 0.52, m - 0.36, 0], q = U.at(p); if (!B.mask.hit(q[0], q[1], q[2])) bead(B, q, [-cos(O.at[k]), 0, -sin(O.at[k])], 0.2, col, 0.9);
      }
      if (due(B)) yield;
    }
    // (two cables a side, bound to it)
    if (!low) for (const g of [-1, 1]) for (const [x, z, r] of [[0.1, 0.36, 0.05], [-0.2, 0.3, 0.035]]) {
      const pts = []; for (let i = 0; i <= nv * 2; i++) { const o = i % 2 ? 0.055 : 0; pts.push([R + x * (1 + o), y0 + i * dy / 2, g * (z + o)]); }
      U.loft('chitin', rail(pts, T), S4, r, { col: tint(f + 3) });
      if (due(B)) yield;
    }
    yield;
  }

  // ---- between them: the arcade, the fans that carry the next ring, the collar at the landing's edge, the balustrade
  for (const S of O.S) {
    const L = S.L, big = L > 3.6, ys = f + 3.25, H = big ? 3.15 : 2.8, Nn = S.n;
    // the arch: a ribbed hose between two ribs of bone, limb by limb, and a drop of bone where they meet
    for (const g of [0, 1]) {
      const c = [], n = low ? 6 : 12;
      for (let i = 0; i <= n; i++) { const t = 0.06 + 0.44 * i / n; c.push(S.at(g ? L * (1 - t) : L * t, ys + lancet(L, H, t) - lancet(L, H, 0.06))); }
      const col = tint(ys + 2), off = (d) => c.map((q) => [q[0] + Nn[0] * d, q[1], q[2] + Nn[2] * d]);
      hose(B, 'chitin', c, (t) => lerp(0.17, 0.13, t), 0.17, Nn, { col, gi: 0.3 });
      if (due(B)) yield;
      for (const d of [-0.17, 0.17]) rib(B, 'bone', off(d), 0.05, 0.13, Nn, { sec: S4, e0: 1.2, e1: 0.9, col });
      if (!low) for (let i = 2; i < n - 1; i += 2) {     // (its crest: short blades standing off its back)
        const F = rail(c, Nn), s = F.N[i][1] > 0 ? 1 : -1, N = [F.N[i][0] * s, F.N[i][1] * s, F.N[i][2] * s], P = c[i];
        blade(B, 'bone', [P[0] + N[0] * 0.08, P[1] + N[1] * 0.08, P[2] + N[2] * 0.08], [P[0] + N[0] * 0.5, P[1] + N[1] * 0.5 + 0.1, P[2] + N[2] * 0.5], 0.1, 0.02, 0.05, Nn, { n: 2, col });
      }
      if (due(B)) yield;
    }
    const yk = ys + H - lancet(L, H, 0.06);
    if (drum(B, 'bone', S.at(L / 2, yk), UP, Nn, [0.2, 0.26], 0.36, { col: tint(yk) })) blade(B, 'bone', S.at(L / 2, yk - 0.12), S.at(L / 2, yk - 0.72), 0.1, 0.02, 0.09, Nn, { lift: Nn, col: tint(yk) });
    // the fans: ribs from each pier's head spreading up under the next ring
    for (const g of [0, 1]) for (const q of low ? [0.3] : [0.17, 0.33, 0.48]) {
      const pts = []; for (let i = 0; i <= 5; i++) { const t = i / 5, u = 0.12 + (q * L - 0.12) * t * t; pts.push(S.at(g ? L - u : u, lerp(f + 6.0, rim - (top1 ? 0 : 1.05), sin(t * PI / 2)), -0.04 - 0.25 * sin(PI * t))); }
      rib(B, 'bone', pts, 0.045, 0.1, Nn, { sec: S5, e0: 1, e1: 0.8, col: tint(f + 8) });
      if (due(B)) yield;
    }
    // the collar round the slab's edge: a deep dark beam ribbed like the arches, a curb of bone on it, its teeth to the light
    for (const [u0, u1] of runs(B, (u, q) => S.at(u, f + q[1], q[0]), L, [[[0.1, 0.1], 0.18], [[-0.45, -0.4], 0.3], [[0.1, -1.0], 0.25]])) {
      const n = max(1, round((u1 - u0) / 0.42)), Q = [], at = (t, y, o) => S.at(lerp(u0, u1, t), y, o);
      for (let i = 0; i < n; i++) for (const q of low ? [[0, 0.93], [0.5, 1]] : [[0, 0.88], [0.16, 1], [0.84, 1]]) Q.push([(i + q[0]) / n, q[1]]);
      Q.push([1, 0.88]);
      const BEAM = [[0.44, 0.02], [-0.44, 0.02], [-0.66, -0.3], [-0.6, -0.78], [-0.28, -1.18], [0.3, -1.28], [0.5, -1.04]], CURB = [[0.47, 0.01], [0.47, 0.17], [0.34, 0.29], [-0.3, 0.33], [-0.6, 0.2], [-0.66, 0.0], [-0.5, -0.06]];
      B.skin('chitin', Q.length, BEAM.length, (i, j) => { const k = Q[i][1], p = at(Q[i][0], f + (j < 2 ? BEAM[j][1] : lerp(-0.45, BEAM[j][1], k)), BEAM[j][0] * (j < 2 ? 1 : k)); p.push(k < 0.95 ? 0.35 : 1); return p; }, { closed: true, col: tint(f), gi: 0.5 });
      if (due(B)) yield;
      B.skin('bone', Q.length, CURB.length, (i, j) => { const k = Q[i][1] < 0.95 ? 0.9 : 1, p = at(Q[i][0], f + CURB[j][1] * (j > 0 && j < 6 ? k : 1), CURB[j][0] < -0.2 ? CURB[j][0] * k : CURB[j][0]); p.push(Q[i][1] < 0.95 ? 0.5 : 1); return p; }, { closed: true, col: tint(f), hard: (j) => j === 1 });
      if (due(B)) yield;
      for (let i = 0; i < n; i++) {
        const u = (i + 0.5) / n;
        blade(B, 'bone', at(u, f - 0.08, -0.52), at(u, f - 0.74, -1.02), 0.15, 0.03, 0.075, S.t, { lift: Nn, bow: -0.14, col: tint(f) });
        if (due(B)) yield;
      }
    }
    // the balustrade: a hand rail over the bars on a few strong ribs bowed out over the well
    for (const [u0, u1] of runs(B, (u) => S.at(u, f + 2.08), L, [[0, 0.08]])) {
      hose(B, 'bone', [S.at(u0, f + 2.09), S.at((u0 + u1) / 2, f + 2.09), S.at(u1, f + 2.09)], [0.06, 0.09], 0.22, UP, { cut: 0.86, col: tint(f + 2) });
      const nb = max(1, round((u1 - u0) / 1.05));
      for (let i = 0; i < nb; i++) {
        const u = lerp(u0, u1, (i + 0.5) / nb), pts = []; for (let j = 0; j <= 5; j++) { const t = j / 5; pts.push(S.at(u, lerp(f + 0.25, f + 2.06, t), -0.1 - 0.3 * sin(PI * t))); }
        rib(B, 'bone', pts, 0.045, 0.075, S.t, { sec: S5, e0: 1.3, e1: 0.8, col: tint(f + 1) });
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
    const foot = near < 0.12 ? [O.r + 0.4, f + 4.4, 0] : [O.r + 0.05, f + 6.4, 0], legs = [[foot, [foot[0] + 0.06, lerp(foot[1], yr, 0.4), 0], [lerp(foot[0], rk, 0.45), lerp(foot[1], yr, 0.84), 0], [rk - 0.03, yr, 0]]];
    if (yw) legs.push([[w - 0.05, yw, 0], [w - 0.2, lerp(yw, yr, 0.2), 0], [w - 0.24, lerp(yw, yr, 0.5), 0], [lerp(w, rk, 0.42), lerp(yw, yr, 0.86), 0], [rk + 0.03, yr, 0]]);
    for (const l of legs) { rib(U, 'bone', curve(l, low ? 6 : 10), 0.075, 0.2, T, { e0: 0.5, e1: 0.75, col }); if (due(B)) yield; }
    if (yw && !low) for (const g of [-1, 1]) { rib(U, 'chitin', curve([[w - 0.05, yw + 0.3, g * 0.2], [w - 0.16, lerp(yw, yr, 0.5), g * 0.24], [lerp(w, rk, 0.5), lerp(yw, yr, 0.86), g * 0.4], [rk + 0.1, yr + 0.05, g * 0.75]], 7), 0.04, 0.08, T, { sec: S4, e0: 1, e1: 0.8, col }); if (due(B)) yield; }
    drum(U, 'bone', [rk, yr - 0.06, 0], UP, T, [0.2, 0.2], 0.3, { col });
  }
  for (let i = 0; i < 16; i++) { const P = []; for (let j = 0; j <= 4; j++) { const a = (i + j / 4) / 16 * TAU; P.push([X + cos(a) * rk, yr + 0.02, Z + sin(a) * rk]); } hose(B, 'chitin', P, 0.13, 0.2, UP, { col: tint(f + 9), gi: 0.4 }); if (due(B)) yield; }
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

// ------------------------------------------------------------------------------------------------- the table
export const GREAT = {
  column_core: well,
  'landing_d*': landing,
};

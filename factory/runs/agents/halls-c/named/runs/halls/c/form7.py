p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
def block(a, b, t):
    global s
    assert s.count(a) == 1 and s.count(b) >= 1, (s.count(a), s.count(b), a[:80])
    i = s.index(a); j = s.index(b, i + 1); s = s[:i] + t + s[j:]

sub("import { CLS, TAU, clamp, cross, curve, lerp, mat, rail, ringSec, sketch, smooth } from './halls_core.js';", "import { CLS, TAU, WHY, clamp, cross, curve, lerp, mat, rail, ringSec, sketch, smooth } from './halls_core.js';")
# ---- the sections and the segmented limb
block("const LOBES = [0, 1, 2,", "// a point at the fraction t of a line of points", r'''const LOBES = [0, 1, 2, 3, 4, 5, 6, 7].map((j) => { const k = j % 2 ? 0.74 : 1; return [cos(j / 8 * TAU) * k, sin(j / 8 * TAU) * k, j % 2 ? 0.4 : 1]; });
// a rib that stands on a wall (n away from the way): a sharp keel between two flanges, the grooves beside it in shade, no back
const RIB = [[1, 0.94, 0.2], [0.02, 1, 0.85], [-0.12, 0.52, 0.22], [-1, 0.27, 1], [-1, -0.27, 1], [-0.12, -0.52, 0.22], [0.02, -1, 0.85], [1, -0.94, 0.2]];
// is a line of points clear of everything that must stay free, r metres round it
const clear = (B, pts, r) => pts.every((q) => (B.at ? B.free(q, r) : B.mask.ball(q[0], q[1], q[2], r)));
''')
block("// a ribbed hose along a line of points", "// a vertebra: a waisted body", r'''// a segmented limb along a line of points: barrels `pitch` metres long with a narrow groove between two; r a number, [rn, rb] or (t) => either
function hose(B, name, pts, r, pitch, side, o = {}) {
  const L = lenOf(pts), n = max(1, round(L / (pitch * (B.low ? 1.7 : 1)))), q = [], k = [], c = o.cut || 0.72, g = min(0.3, 0.045 * n / L);
  for (let i = 0; i < n; i++) for (const [t, v, a] of o.soft ? [[0, c, 0.4], [0.5, 1, 1]] : [[0, c, 0.3], [g, 1, 0.95], [1 - g, 1, 0.95]]) { q.push(on(pts, (i + t) / n)); k.push([v, a]); }
  q.push(on(pts, 1)); k.push([c, 0.3]);
  const fn = typeof r === 'function' ? r : () => r;
  return B.loft(name, rail(q, side), o.sec || S6, (t, i) => { const v = fn(t); return Array.isArray(v) ? [v[0] * k[i][0], v[1] * k[i][0]] : v * k[i][0]; }, Object.assign({ ao: (i) => k[i][1] }, o));
}
''')
sub("const S10 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((j) => { const k = j % 2 ? 0.92 : 1; return [cos(j / 10 * TAU) * k, sin(j / 10 * TAU) * k, j % 2 ? 0.8 : 1]; });",
    "const S12 = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((j) => { const k = j % 3 ? 1 : 0.93; return [cos((j + 0.5) / 12 * TAU) * k, sin((j + 0.5) / 12 * TAU) * k, j % 3 ? 1 : 0.75]; });")
sub("lo ? S6 : o.fine ? S10 : S8,", "lo ? S6 : o.fine ? S12 : S8,")
# ribs lie in shade where they are rooted
sub("return [d * k, w * k]; }, o);\n}", "return [d * k, w * k]; }, Object.assign({ ao: (i) => { const t = i / (pts.length - 1); return lerp(0.4, 1, smooth(0, 0.25, min(t, 1 - t))); } }, o));\n}")

# ---- the landing: the piers' processes end on one line, the arches are rows of vertebrae, what cannot stand whole does not stand
sub("  B.glow = tint(f + 3); B.amb = 0.03;\n  wellLamps(B, f, f + 10);\n", "  B.glow = tint(f + 3); B.amb = 0.03;\n  wellLamps(B, f, f + 10);\n")
sub("[R - 1.02 * w, m - 0.62, 0], 0.17, 0.03, 0.055, T, { bow: 0.12, col });", "[R - TIP, m - 0.62, 0], 0.17, 0.045, 0.055, T, { bow: 0.12, col });")
sub("        const p = [R - 0.52, m - 0.42, 0], q = U.at(p); if (!B.mask.hit(q[0], q[1], q[2])) bead(B, q, [-cos(O.at[k]), 0, -sin(O.at[k])], 0.22, col, 0.9);\n", "")
sub("function* landing(B, h) {", "const TIP = 1;                                       // (the piers' long processes reach this far in from the octagon's corners: the cords of light run down along their tips)\nfunction* landing(B, h) {")
block("    // the arch: a ribbed hose between two ribs of bone", "    // the fans: ribs from each pier's head", r'''    // the arch: two limbs of vertebrae on a dark fluted core, a process standing off every other one's back, and a boss with a drop of bone where they meet
    const limb = (g) => { const c = [], n = low ? 5 : 8; for (let i = 0; i <= n; i++) { const t = 0.06 + 0.44 * i / n; c.push(S.at(g ? L * (1 - t) : L * t, ys + lancet(L, H, t) - lancet(L, H, 0.06))); } return c; };
    const limbs = [limb(0), limb(1)], yk = ys + H - lancet(L, H, 0.06), whole = limbs.every((c) => clear(B, c, 0.2));
    if (whole) for (const c of limbs) {
      const F = rail(c, Nn), col = tint(ys + 2), n = low ? 4 : big ? 8 : 7, len = F.len;
      B.loft('chitin', F, LOBES, (t) => lerp(0.15, 0.11, t), { col, gi: 0.3 }); if (due(B)) yield;
      for (let i = 0; i < n; i++) {
        const [q, t, N] = along(F, len * (i + 0.5) / n), sg = N[1] > 0 ? 1 : -1, r = lerp(0.24, 0.18, i / n);
        drum(B, 'bone', q, t, Nn, [r, r * 1.12], len / n * 0.6, { col, low: true });
        if (!low && i % 2 === 0) blade(B, 'bone', [q[0] + N[0] * sg * 0.12, q[1] + N[1] * sg * 0.12, q[2] + N[2] * sg * 0.12], [q[0] + N[0] * sg * 0.58, q[1] + N[1] * sg * 0.58 + 0.12, q[2] + N[2] * sg * 0.58], 0.11, 0.02, 0.05, Nn, { n: 2, col });
        if (due(B)) yield;
      }
    }
    if (whole && drum(B, 'bone', S.at(L / 2, yk), UP, Nn, [0.22, 0.28], 0.4, { col: tint(yk) })) blade(B, 'bone', S.at(L / 2, yk - 0.12), S.at(L / 2, yk - 0.85), 0.11, 0.02, 0.1, Nn, { lift: Nn, col: tint(yk) });
''')
sub("      rib(B, 'bone', pts, 0.045, 0.1, Nn, { sec: S5, e0: 1, e1: 0.8, col: tint(f + 8) });", "      if (clear(B, pts, 0.08)) rib(B, 'bone', pts, 0.045, 0.1, Nn, { sec: S5, e0: 1, e1: 0.8, col: tint(f + 8) });")
sub("for (const l of legs) { rib(U, 'bone', curve(l, low ? 5 : 7), 0.09, 0.2, T, { e0: 1.25, e1: 0.75, col, sec: S5 }); if (due(B)) yield; }", "for (const l of legs) { const q = curve(l, low ? 5 : 8); if (!clear(U, q, 0.13)) continue; rib(U, 'bone', q, 0.1, 0.22, T, { e0: 1.25, e1: 0.75, col, sec: S6 }); if (due(B)) yield; }")
# ---- the well: a cord along the tips of the processes from the boss to the deepest floor, light running down it
sub("  sheet(B, 'glowSoft', [X, yc - 0.12, Z], [1, 0, 0], [0, 0, 1], 1.5, 1.5, [0.7, 1, 0.86], 1);", r'''  // the cords: from the boss out under the great ribs and straight down along the tips of the piers' processes, 33 metres: light runs down them
  const rt = O.r - TIP, yb = h.box[1] + 0.15;
  for (let k = 0; k < 8; k++) {
    const U = under(B, spoke(AXIS, O.at[k])), pts = [], n = low ? 5 : 8; for (let i = 0; i <= n; i++) { const t = i / n; pts.push([lerp(1.25, rt, t), lerp(yc - 0.95, yc - 2.3, 1 - cos(t * PI / 2)), 0]); }
    const m = max(2, round((yc - 2.3 - yb) / (low ? 4 : 2))); for (let i = 1; i <= m; i++) pts.push([rt, lerp(yc - 2.3, yb, i / m), 0]);
    U.loft('chitin', rail(pts, T), S5, 0.055, { col: SEA, ao: 0.8 }); if (due(B)) yield;
    const F = rail(pts.map((q) => [q[0] - 0.052, q[1] - (q[0] < rt - 0.01 ? 0.03 : 0), 0]), T), at = F.P.findIndex((q) => q[1] < -20.5), cut = at > 1 ? at : F.n - 1;
    for (const [i0, i1, d] of [[0, cut, 1], [cut, F.n - 1, 2]]) if (i1 > i0) { const G = rail(F.P.slice(i0, i1 + 1), T); U.loft('vein:' + d, G, S4, 0.026, { t: (i) => F.s[i0 + i] }); if (due(B)) yield; }
    for (let y = yc - 5; y > yb + 1; y -= 5) sheet(U, 'glowSoft', [rt - 0.07, y, 0], T, UP, 0.3, 4.2, wellCol(y), 0.42);
  }
  sheet(B, 'glowSoft', [X, yc - 0.12, Z], [1, 0, 0], [0, 0, 1], 1.5, 1.5, [0.7, 1, 0.86], 1);''')
# ---- the ways: the faces of their walls as they are, frames of keeled bone with a knuckle at either springing and a boss
sub("    gap: (u, s, y1, y0) => { const p = U.at([u, 0, s]); return gap(c, floor(p[0]), floor(p[2]), y1, y0); } };\n}", r'''    gap: (u, s, y1, y0) => { const p = U.at([u, 0, s]); return gap(c, floor(p[0]), floor(p[2]), y1, y0); },
    // the face of the wall on the side g (0: toward u = 0, 1: toward w) at height y, as far as `far` metres beyond the box; NaN: none
    face(g, y, s, far = 2) { const w = this.w, m = floor(w / 2) + 0.5; for (let u = m; g ? u < w + far + 1 : u > -far - 1; u += g ? 1 : -1) if (this.solid(u, y, s)) return g ? u - 0.5 : u + 0.5; return NaN; } };
}''')
block("const WEDGE = [[1, 0.8, 0.3]", "// a slit of light: a thin upright line", r'''// an arch across a way at s: a leg up either wall - where there is one, no deeper than a body's half-width - and from the lowest height where rock stands on both
// sides two limbs that meet at its point, a knuckle at either springing, a boss at the point. Where the ceiling leaves no room the legs run up to it.
// o: y0 its feet, ys its springing, yc its point, top the ceiling, d half its depth, b half its breadth along the way, pitch (its joints), name, col, bare (no legs), far
function arch(L, s, o) {
  const U = L.U, d = o.d || 0.13, b = o.b || 0.17, name = o.name || 'bone', op = { sec: o.sec || RIB, open: !o.sec, col: o.col, gi: o.gi }, p = o.pitch || 0.8, T = (g) => [0, 0, g ? -1 : 1], far = o.far || 0;
  let ys = o.ys, A = NaN, E = NaN;
  for (; ys < o.yc - 0.24; ys += 0.5) { A = L.face(0, ys + 0.2, s, far); E = L.face(1, ys + 0.2, s, far); if (A === A && E === E) break; }
  const span = ys < o.yc - 0.24 && E - A > 1.5, X = (g, a) => (g ? E - a : A + a), done = { legs: [0, 0], ys, yc: 0, A, E };
  if (span) for (const drop of [0, 0.3, 0.6]) {
    const yc = o.yc - drop; if (yc - ys < 0.24) break;
    const limbs = [0, 1].map((g) => { const q = []; for (let i = 0; i <= 7; i++) { const t = i / 7, k = t * PI / 2; q.push([X(g, d + ((E - A) / 2 - d) * (1 - cos(k))), lerp(ys, yc, 0.86 * sin(k) + 0.14 * t), s]); } return q; });
    if (!limbs.every((q) => clear(U, q, d))) continue;
    limbs.forEach((q, g) => hose(U, name, q, (t) => [d * (1 + 0.3 * t), b * (1 - 0.15 * t)], p, T(g), op));
    if (!o.bare) { for (const g of [0, 1]) drum(U, name, [X(g, d + 0.04), ys + 0.16, s], UP, T(g), [d * 1.5, b * 1.3], 0.26, { col: o.col, low: true }); drum(U, name, [(A + E) / 2, yc - 0.02, s], [0, 0, 1], [1, 0, 0], [d * 1.5, d * 1.5], b * 2.9, { col: o.col, low: true }); }
    done.yc = yc; break;
  }
  if (!o.bare) for (const g of [0, 1]) {
    const F = L.face(g, o.y0 + 0.6, s, far), H = L.face(g, o.y0 + 1.7, s, far), y1 = done.yc && abs(F - (g ? E : A)) < 0.1 ? ys : o.top || o.ys; if (!(F === F) || F !== H) continue;
    const x = g ? F - d - 0.01 : F + d + 0.01, q = [[x, o.y0, s], [x, y1, s]];
    if (hose(U, name, q, (t) => [d, b * (1 + 0.5 * smooth(0.14, 0, t))], p, T(g), op)) done.legs[g] = 1;
  }
  return done.yc || done.legs[0] || done.legs[1] ? done : null;
}
''')
open(p, "w", encoding="utf-8").write(s)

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
sub("import { CLS, TAU, WHY, clamp, cross,", "import { CLS, TAU, WHY, along, clamp, cross,")
# a dome's great rib
sub("// a pointed arch over a span L with rise h", r'''// a dome's great rib: a keeled limb with n vertebrae threaded on it, a spine under each (o.spine metres long) pointing into the room
function* great(B, U, pts, r, side, o) {
  const F = rail(pts, side), fr = typeof r === 'function' ? r : () => r;
  hose(U, 'bone', pts, r, o.pitch || 1.05, side, { sec: RIB, open: true, col: o.col }); if (due(B)) yield;
  for (let i = 1; i <= o.n; i++) {
    const t = i / (o.n + 1), [q, w, N] = along(F, F.len * t), v = fr(t);
    drum(U, 'bone', q, w, side, [v[0] * 1.35, v[1] * 1.4], v[1] * 1.7, { col: o.col, low: true });
    if (o.spine && !B.low) blade(U, 'bone', [q[0] - N[0] * v[0], q[1] - N[1] * v[0], q[2] - N[2] * v[0]], [q[0] - N[0] * (v[0] + o.spine), q[1] - N[1] * (v[0] + o.spine) - 0.1, q[2] - N[2] * (v[0] + o.spine)], 0.1, 0.02, 0.05, side, { n: 2, lift: w, bow: 0.04, col: o.col });
    if (due(B)) yield;
  }
}
// a pointed arch over a span L with rise h''')
# ---- the spokes: on their bone rows; where a way has none (deck 1's short, wide ones) a frame every two metres where both walls stand
sub("  if (S.length < 2) return;\n  const near", "  if (S.length < 2) { S.length = 0; for (let s = 0.75; s < L.len; s += 1.5) S.push(s); }\n  const near")
sub("arch(L, s, { y0: f, ys: f + 3.1, yc: yc - 0.16, d: 0.135, b: 0.22, pitch: 0.62, name: 'bone', col: acc });", "arch(L, s, { y0: f, ys: f + 3.1, yc: yc - 0.16, d: 0.135, b: 0.21, pitch: 0.8, col: acc, far: 2 });")
sub("arch(L, m, { y0: f, ys: f + 3.15, yc: yc - 0.1, d: 0.08, b: 0.11, pitch: 0.7, name: 'chitin', col: acc, bare: true, sec: S5 });", "arch(L, m, { y0: f, ys: f + 3.15, yc: yc - 0.1, d: 0.08, b: 0.11, pitch: 1.3, name: 'chitin', col: acc, bare: true, far: 2 });")
# ---- the Long Throat
block("  B.kit('ring', 'cart', () => sketch((b, name) => {", "  // the cables, an eighth of the round at a time, and the keel", r'''  // the ring's half (drawn on either side), its horn's root (a metre long, stretched to the wall as it stands) and the leg under it: three kits
  const x0 = W - 0.34, ring = (x) => min(lerp(3.85, max(...top) - 0.2, sin((1 - x / x0) * PI / 2)), roofAt(x) - 0.18);
  B.kit('ring', 'cart', () => sketch((b, name) => {
    const pts = []; for (let j = 0; j <= 6; j++) { const x = x0 * (1 - j / 6); pts.push([x, ring(x), 0]); }
    b.loft(name, rail(pts, [0, 0, -1]), RIB, (t) => [0.17 - 0.03 * t, 0.25 - 0.05 * t], { open: true, ao: (i) => (i < 1 ? 0.8 : 1) });
    drum(b, name, [0.02, ring(0) - 0.01, 0], [0, 0, 1], [1, 0, 0], 0.17, 0.6, { low: true });
  }));
  B.kit('horn', 'cart', () => sketch((b, name) => b.loft(name, rail([[1, -0.72, 0], [0.62, -0.5, 0], [0.2, -0.14, 0], [-0.04, 0.04, 0]], [0, 0, -1]), RIB, (t) => [0.19 - 0.02 * t, 0.3 - 0.05 * t], { open: true, ao: (i) => [0.4, 0.7, 0.95, 0.8][i] })));
  B.kit('leg', 'bone', () => sketch((b, name) => hose(b, name, [[-0.125, 0, 0], [-0.125, 3.16, 0]], (t) => [0.12, 0.17 * (1 + 0.5 * smooth(0.14, 0, t))], 0.79, [0, 0, -1], { sec: RIB, open: true })));
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU, F = band(a, f + 3.5), G = band(a, f + 1.5), m = spoke([X, Z], a, f), M = under(B, spoke([X, Z], a));
    for (const g of [0, 1]) {
      const v = F[g], sg = g ? 1 : -1; if (!v || abs(v - R) > 2.9) continue;
      const turn = g ? [[1, 0, 0], UP, [0, 0, 1]] : flip, reachX = abs(v - R) - x0; if (!(reachX > 0.05)) continue;
      if (!B.put('ring', m.clone().multiply(mat([R, 0, 0], turn)), { col: acc })) continue;
      B.put('horn', m.clone().multiply(mat([R + sg * x0, 3.85, 0], turn, [reachX, 1, 1])), { col: acc });
      if (G[g] !== v || i % 2) continue;
      if (B.put('leg', m.clone().multiply(mat([v, 0, 0], turn)), { col: acc })) slit(M, [v - sg * 0.27, f + 0.35, 0], 0.7, [-sg, 0, 0], acc, i % 4 ? 0.5 : 0.95);
    }
    if (i % 4 === 3) yield;
  }
''')
# ---- the stairs: a frame over every step, or its legs up to the ceiling; the rails end in the wall
sub("arch(L, s, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.1, d: 0.115, b: o.b || 0.15, pitch: 0.8, name: 'bone', col });", "arch(L, s, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.1, top: g[1], d: 0.115, b: o.b || 0.15, pitch: 0.95, col });")
sub("arch(L, s + 0.5, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.06, d: 0.06, b: 0.09, pitch: 0.6, name: 'chitin', col, bare: true });", "arch(L, s + 0.5, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.06, d: 0.06, b: 0.09, pitch: 1.3, name: 'chitin', col, bare: true });")
sub("    const P = hand[q]; hand[q] = []; if (P.length < 2) return;\n", "    const P = hand[q]; hand[q] = []; if (P.length < 2) return;\n    const a = P[0], b = P[P.length - 1], x = q ? w + 0.06 : -0.06; P.unshift([x, a[1] - 0.12, a[2] - 0.28]); P.push([x, b[1] - 0.12, b[2] + 0.28]);\n")
sub("    rib(U, 'bone', pts, 0.13, 0.12, T, { sec: WEDGE, e0: 0.7, e1: 1, col: col(g[0]) }); if (due(B)) yield;\n    hose(U, 'bone', [[r - 0.11, g[0] + 3.08, 0], [r - 0.11, g[0], 0]], [0.1, 0.13], 0.5, T, { col: col(g[0]) }); if (due(B)) yield;",
    "    if (!clear(U, pts, 0.1)) continue;\n    hose(U, 'bone', pts, (t) => [0.12, 0.1 + 0.06 * t], 1, T, { sec: RIB, open: true, col: col(g[0]) }); if (due(B)) yield;\n    hose(U, 'bone', [[r - 0.11, g[0] + 3.08, 0], [r - 0.11, g[0], 0]], [0.1, 0.15], 0.8, T, { sec: RIB, open: true, col: col(g[0]) }); if (due(B)) yield;")
sub("arch(L, s, { y0: g[0], ys: g[0] + 3.04, yc: g[1] - 0.1, d: 0.12, b: 0.17, name: 'bone', col });", "arch(L, s, { y0: g[0], ys: g[0] + 3.04, yc: g[1] - 0.1, top: g[1], d: 0.12, b: 0.17, col });")
# ---- the vestibule: low frames pressing over the seal-door, each a little higher than the last, and at their end a great portal of vertebrae with the column's light behind it
block("// ---- the vestibule: ten ribs", "vestibule.free = true;", r'''// ---- the vestibule: low frames pressing over the seal-door, each a little higher than the last, and at their end a portal of vertebrae with the column's light behind it
function* vestibule(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, L = lane(B, x0, z0, x1, z1, [0, 0, -1]), U = L.U, f = y0, low = B.low, col = SEA, both = (s) => L.face(0, f + 5.2, s, 2) === L.face(0, f + 5.2, s, 2) && L.face(1, f + 5.2, s, 2) === L.face(1, f + 5.2, s, 2);
  B.glow = col; B.amb = 0.018;
  let n = 0; while (n < L.len && both(n + 0.5)) n++;                              // (as far as both walls go: beyond them the landing begins)
  B.lamp([(x0 + x1 + 1) / 2 + 1, f + 3, z1 - 1], 2.6, 0.45); B.lamp([x0 + 1, f + 3.4, z1 - n - 1.5], 4.5, 1.5);
  for (let i = 0; i < n; i++) {
    const s = i + 0.5, t = n > 1 ? i / (n - 1) : 1, last = i === n - 1, yc = f + (last ? 6.55 : lerp(3.95, 5.6, t * t)), A = arch(L, s, { y0: f, ys: f + 3.04, yc, d: last ? 0.2 : 0.14, b: last ? 0.26 : 0.19, pitch: last ? 0.7 : 0.8, col, far: 2, bare: false }); if (due(B)) yield;
    if (!A) continue;
    if (!low && !last) { arch(L, s + 0.5, { y0: f, ys: f + 3.1, yc: yc + 0.35, d: 0.08, b: 0.12, pitch: 1.2, name: 'chitin', col, bare: true, far: 2 }); if (due(B)) yield; }
    if (!A.yc) continue;
    // (struts from each frame's back up into the dark)
    if (!last) for (const u of [0.25, 0.5, 0.75]) { const x = lerp(A.A, A.E, u), y = lerp(A.ys, A.yc, sin(PI * u) ** 0.6); if (f + 7 - y > 0.7) blade(U, 'chitin', [x, f + 7.02, s], [x, y, s], 0.11, 0.06, 0.08, [0, 0, 1], { lift: [1, 0, 0], bow: 0.25 * (u - 0.5), n: 2, col }); if (due(B)) yield; }
    for (const g of [0, 1]) if (A.legs[g] && i % 2) slit(U, [g ? A.E - 0.29 : A.A + 0.29, f + 0.35, s], 0.7, [g ? -1 : 1, 0, 0], col, 0.35 + 0.5 * t);
    if (last) for (let k = 1; k < (low ? 5 : 10); k++) {                          // (the portal's vertebrae, their processes leaning toward the column)
      const u = k / (low ? 5 : 10), e = min(u, 1 - u) * 2, c = 1 - cos(asin(clamp((A.yc - A.ys) > 0 ? 1 - (1 - e) : 0))), x = lerp(A.A, A.E, u), y = lerp(A.ys, A.yc, 0.86 * sqrt(max(0, 1 - (1 - e) * (1 - e))) + 0.14 * e), a = atan2(e < 1 ? (1 - e) : 0, 1) * (u < 0.5 ? 1 : -1);
      drum(U, 'bone', [x, y, s], [cos(a), sin(a), 0], [0, 0, 1], [0.26, 0.33], 0.3, { col }); blade(U, 'bone', [x, y - 0.12, s + 0.12], [x + (c - c), y - 0.62, s + 0.62], 0.12, 0.02, 0.06, [1, 0, 0], { lift: UP, bow: -0.08, n: 2, col }); if (due(B)) yield;
    }
  }
}
''')
sub("const { PI, cos, sin, hypot, round, floor, ceil, max, min, abs, sqrt, atan2 } = Math;", "const { PI, cos, sin, hypot, round, floor, ceil, max, min, abs, sqrt, atan2 } = Math;")
s = s.replace("c = 1 - cos(asin(clamp((A.yc - A.ys) > 0 ? 1 - (1 - e) : 0))), x = lerp", "x = lerp").replace("[x + (c - c), y - 0.62, s + 0.62]", "[x, y - 0.62, s + 0.62]")
# ---- the wards
sub("        b.loft('bone', rail(PIPE.map((v) => [0.14, y + v[0] * H * q, t]), Tz), ringSec(low ? 5 : 7), (u, i) => r * PIPE[i][1], { ao: (i) => PIPE[i][2], col }); yield;",
    "        b.loft('metal', rail(PIPE.map((v) => [0.14, y + v[0] * H * q, t]), Tz), PIPE_SEC(low ? 5 : 8), (u, i) => r * PIPE[i][1], { ao: (i) => PIPE[i][2], col, gi: 0 }); yield;")
sub("const pipeGeo = (n) =>", "const PIPE_SEC = (n) => ringSec(n).map(([a, b]) => [a, b, 0.3 + 0.7 * (0.5 - 0.5 * a)]);               // (round against its wall: its front in the light, its sides in shade)\nconst pipeGeo = (n) =>")
sub("[[-0.23, k + 1 < feet.length ? 1 : 0.8, 0.085], [0, 1, 0.115], [0.23, k + 1 < feet.length ? 1 : 0.88, 0.085]]", "[[-0.25, k + 1 < feet.length ? 1 : 0.8, 0.095], [0, 1, 0.125], [0.25, k + 1 < feet.length ? 1 : 0.88, 0.095]]")
block("  // the catwalk's edge: a dark ribbed fascia with bone teeth", "  // the vault: a rib from every pillar to the keel", r'''  // the catwalk's edge: a dark fascia, a roll of bone along its top, and from its foot ribs that bow out past it and up to a hand rail, two a metre
  const E = [[0.01, 0.97], [0.13, 0.9], [0.17, 0.5], [0.12, 0.1], [0.01, 0.03]];
  for (const y of slabs) for (const g of [0, 1]) {
    const x = g ? x1 + 1 - W : x0 + W - 1, o = g ? x - 1 : x + 1; let a = -1;
    for (let z = z0; z <= z1 + 1; z++) {
      const on = z <= z1 && c.solid(x, y, z) && c.open(o, y, z); if (on && a < 0) a = z; if (on || a < 0) continue;
      const l = z - a, U = under(B, side(g, g ? z : a, y)), n = max(1, round(l / (low ? 4 : 2))); a = -1;
      U.skin('chitin', n + 1, E.length, (i, j) => [W + E[j][0], E[j][1], i / n * l, j === 0 || j === 4 ? 0.4 : 0.8], { col, gi: 0.5 }); if (due(B)) yield;
      hose(U, 'bone', [[W + 0.1, 0.95, 0], [W + 0.1, 0.95, l / 2], [W + 0.1, 0.95, l]], [0.05, 0.075], low ? 2 : 1, UP, { sec: S5, col }); if (due(B)) yield;
    }
  }
  yield* B.module('edge', edges, function* (b) {
    const n = low ? 2 : 4;
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n * 2; rib(b, 'bone', [[W + 0.06, 0.05, t], [W + 0.24, 0.3, t], [W + 0.27, 0.72, t], [W + 0.36, 1.12, t], [W + 0.34, 1.55, t], [W + 0.04, 1.96, t], [W - 0.5, 2.1, t]], 0.055, 0.075, Tz, { sec: S5, e0: 0.7, e1: 0.9, col }); yield; }
    b.loft('bone', rail([[W - 0.5, 2.1, 0], [W - 0.5, 2.1, 2]], UP), S6, [0.05, 0.075], { col }); yield;
  });
''')
sub("if (big) hose(B, 'bone', pts, (t) => [0.15, 0.17 - 0.04 * t], 0.9, [0, 0, g ? -1 : 1], { sec: WEDGE, col });", "if (big) hose(B, 'bone', pts, (t) => [0.15, 0.19 - 0.05 * t], 1.05, [0, 0, g ? -1 : 1], { sec: RIB, open: true, col });")
# ---- Bell-Well, Crown, Paddock: great ribs
sub("hose(U, 'bone', pts, [0.14, 0.14], 0.5, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;", "yield* great(B, U, pts, () => [0.15, 0.17], [0, 0, -1], { col, n: 2, spine: 0.35 });")
sub("hose(U, 'bone', pts, (t) => [0.2, 0.2 - 0.05 * t], 0.95, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;", "yield* great(B, U, pts, (t) => [0.2, 0.22 - 0.06 * t], [0, 0, -1], { col, n: 3, spine: 0.5 });")
sub("hose(U, 'bone', pts, (t) => [0.19, 0.24 - 0.09 * t], 0.8, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;", "yield* great(B, U, pts, (t) => [0.2, 0.26 - 0.1 * t], [0, 0, -1], { col, n: low ? 2 : 4, spine: 0.5 });")
sub("[0.12, 0.2], 0.62, [0, 0, -1], { sec: WEDGE, col });", "(t) => [0.12, 0.2 * (1 + 0.4 * smooth(0.86, 1, 1 - t))], 0.8, [0, 0, -1], { sec: RIB, open: true, col });")
# the Crown: its pipes of dull metal, a light at each hung pipe's lip; its pillars bare (they are bone themselves), a collar where the fan springs
sub("function pipe(B, p, len, r) { B.kit('pipe', 'bone', pipeGeo(B.low ? 5 : 8));", "function pipe(B, p, len, r) { B.kit('pipe', 'metal', pipeGeo(B.low ? 5 : 8));")
sub("  B.lamp([X, yt - 1.6, Z], 7, 1.7); B.lamp([X, f + 4, Z - 1], 5, 0.7);", "  B.lamp([X, yt - 2.2, Z], 7, 1.25); B.lamp([X, f + 4, Z - 1], 5, 0.7);")
sub("if (y - L > f + 3.3 && y > f + 6) pipe(B, [x, y, z], -L, wd * (0.8 + 0.2 * cos(k * 2.1)));", "if (y - L > f + 3.3 && y > f + 6 && pipe(B, [x, y, z], -L, wd * (0.8 + 0.2 * cos(k * 2.1)))) sheet(B, 'glowSoft', [x, y - L - 0.03, z], [1, 0, 0], T, wd * 2.2, wd * 2.2, r < 5 ? col : INDIGO, 0.75);")
block("    const px = x + 0.5, pz = z + 0.5, yp = top(x + 1.5, z), Q = [];", "    for (let k = 0; k < (low ? 4 : 8); k++) {", "    const px = x + 0.5, pz = z + 0.5, yp = top(x + 1.5, z);\n    drum(B, 'bone', [px, yp - 3.3, pz], UP, T, 0.84, 0.5, { col, fine: true }); drum(B, 'bone', [px, yp - 2.75, pz], UP, T, 0.7, 0.34, { col, fine: true }); if (due(B)) yield;\n")
# the Paddock's day
sub("  B.shaft([X, yt + 0.6, Z], 1.5, 11.5, col, 0.4, 3); B.shaft([X, yt + 0.6, Z], 0.8, 9, [0.86, 0.94, 1], 0.4, 2);\n  sheet(B, 'glowSoft', [X, f + 0.04, Z], [1, 0, 0], T, 2.6, 2.6, col, 0.55);",
    "  B.shaft([X, yt + 0.6, Z], 1.7, 12.5, col, 0.55, 3); B.shaft([X, yt + 0.6, Z], 0.9, 10.5, [0.86, 0.94, 1], 0.5, 2);\n  for (const a of [0.3, 1.35, 2.4]) sheet(B, 'haze', [X, f + 5, Z], [cos(a), 0, sin(a)], UP, 1.9, 6.6, col, 0.5);\n  for (const [r, k] of [[1.5, 0.8], [3.4, 0.7]]) sheet(B, 'glowSoft', [X, f + 0.05, Z], [1, 0, 0], T, r, r, col, k);")
# ---- every dress: a rib may clasp a thin main; only the capsules' line keeps its room
sub("// ------------------------------------------------------------------------------------------------- the table\nexport const GREAT = {", r'''// ------------------------------------------------------------------------------------------------- the table
// (a rib or a rail may clasp a thin main: only the capsules' own line, by far the widest, keeps its room)
function clasped(fn) {
  const g = function* (B, h) { for (const L of B.mask.S.values()) for (const s of L) if (s.why === WHY.RUN && s.r2 < 1) s.r2 = -1; yield* fn(B, h); };
  return Object.assign(g, fn);
}
export const GREAT = {''')
s = s.rstrip() + "\nfor (const k in GREAT) GREAT[k] = clasped(GREAT[k]);\n"
open(p, "w", encoding="utf-8").write(s)

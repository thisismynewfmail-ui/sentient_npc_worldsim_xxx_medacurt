p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
# ---- the Long Throat: its rings one kit (a half ring, drawn on either side), their shape read from the vault itself
a = s.index("// ---- the Long Throat: rings of cartilage"); b = s.index("// ---- stairs: an arch over every step")
s = s[:a] + r'''// ---- the Long Throat: rings of cartilage open below, one every couple of metres, their horns rooted in the walls three metres up; on the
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

''' + s[b:]
# ---- the ways: leaner frames, one set of draws a deck (B's `way`)
a = s.index("  for (let i = 0; i < S.length; i++) {\n    const s = S[i], yc = roof(s)"); b = s.index("// ---- the Long Throat: rings of cartilage")
s = s[:a] + r'''  for (let i = 0; i < S.length; i++) {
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

''' + s[b:]
sub("name = o.name || 'bone', legs = [0, 0], op = { sec: WEDGE,", "name = o.name || 'bone', legs = [0, 0], op = { sec: o.sec || WEDGE,")
# ---- stairs: coarser joints
sub("arch(L, s, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.1, d: 0.105, b: o.b || 0.15, pitch: 0.5, name: 'bone', col });", "arch(L, s, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.1, d: 0.115, b: o.b || 0.15, pitch: 0.8, name: 'bone', col });")
sub("for (const f of [longThroat, stairs, ramp, foot, corridor, spokes]) f.free = true;", "for (const f of [longThroat, stairs, ramp, foot, corridor, spokes]) f.free = true;\nfor (const f of [foot, corridor, spokes]) f.way = true;                      // (these are drawn with their deck's other ways: one set of meshes)")
# ---- the wards: niche hood and pipes one module, the fascia one long skin
sub("      if (c.open(wall(g), y, z) && c.open(wall(g), y + 1, z) && c.solid(wall(g), y + 2, z) && !c.open(wall(g), y, z + 1) && !c.open(wall(g), y, z - 1)) {\n        (y === last ? hoods : posts).push(side(g, z + 0.5, y)); B.lamp(", "      if (c.open(wall(g), y, z) && c.open(wall(g), y + 1, z) && c.solid(wall(g), y + 2, z) && !c.open(wall(g), y, z + 1) && !c.open(wall(g), y, z - 1)) {\n        if (y === last) hoods.push(side(g, z + 0.5, y)); B.lamp(")
sub("const hoods = [], posts = [], pillars = [], edges = [];", "const hoods = [], pillars = [], edges = [];")
a = s.index("  yield* B.module('post', posts,"); b = s.index("  // three pipes between two niches")
s = s[:a] + s[b:]
sub("    sheet(b, 'glowSoft', [0.24, 2.42, 0], Tz, UP, 0.42, 0.42, col, 0.75); yield;\n  });", "    yield;\n  });\n  for (const m of hoods) { const U = under(B, m); sheet(U, 'glowSoft', [0.24, 2.42, 0], Tz, UP, 0.42, 0.42, col, 0.75); }")
a = s.index("  // the catwalk's edge, two metres of it"); b = s.index("  // the vault: a rib from every pillar to the keel")
s = s[:a] + r'''  // the catwalk's edge: a dark ribbed fascia with bone teeth, ribs bowed out to a hand rail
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
''' + s[b:]
sub("if (big) hose(B, 'bone', pts, (t) => [0.15, 0.17 - 0.04 * t], 0.5, [0, 0, g ? -1 : 1], { sec: WEDGE, col });", "if (big) hose(B, 'bone', pts, (t) => [0.15, 0.17 - 0.04 * t], 0.9, [0, 0, g ? -1 : 1], { sec: WEDGE, col });")
sub("[0.13, 0.17], 0.25, Tu, { col }); if (!low) hose(B, 'bone', [[xm, y1 - 0.6, Z], [xm, y1 - 0.6, Z + 2]], [0.1, 0.13], 0.34, Tu, { col });", "[0.13, 0.17], 0.5, Tu, { col, sec: S5 }); if (!low) hose(B, 'bone', [[xm, y1 - 0.6, Z], [xm, y1 - 0.6, Z + 2]], [0.1, 0.13], 0.67, Tu, { col, sec: S5 });")
# ---- the Crown and the Paddock: coarser joints
sub("hose(U, 'bone', pts, (t) => [0.2, 0.2 - 0.05 * t], 0.6, [0, 0, -1], { sec: WEDGE, col });", "hose(U, 'bone', pts, (t) => [0.2, 0.2 - 0.05 * t], 0.95, [0, 0, -1], { sec: WEDGE, col });")
sub("yield* ring('bone', 5.7, yt - 0.62, [0.09, 0.14], 0.4); }", "yield* ring('bone', 5.7, yt - 0.62, [0.09, 0.14], 0.8); }")
sub("hose(U, 'bone', pts, (t) => [0.19, 0.24 - 0.09 * t], 0.55, [0, 0, -1], { sec: WEDGE, col });", "hose(U, 'bone', pts, (t) => [0.19, 0.24 - 0.09 * t], 0.8, [0, 0, -1], { sec: WEDGE, col });")
sub("[0.12, 0.2], 0.44, [0, 0, -1], { sec: WEDGE, col });", "[0.12, 0.2], 0.62, [0, 0, -1], { sec: WEDGE, col });")
# ---- the landings: fewer rings where nobody counts them
sub("0.265 * w, 0.35, T, { sec: LOBES, col, gi: 0.35 });", "0.265 * w, 0.5, T, { sec: LOBES, col, gi: 0.35 });")
sub("const DRUM = [[-0.5, 0.6, 0.25], [-0.47, 0.98, 0.8], [-0.34, 1, 1], [-0.13, 0.7, 0.62], [0.13, 0.7, 0.62], [0.34, 1, 1], [0.47, 0.98, 0.8], [0.5, 0.6, 0.25]], DRUM_LOW = [DRUM[0], DRUM[2], DRUM[5], DRUM[7]];",
    "const DRUM = [[-0.5, 0.6, 0.25], [-0.46, 0.99, 0.85], [-0.32, 0.98, 1], [0, 0.68, 0.6], [0.32, 0.98, 1], [0.46, 0.99, 0.85], [0.5, 0.6, 0.25]], DRUM_LOW = [DRUM[0], DRUM[2], DRUM[4], DRUM[6]];")
sub("const c = [], n = low ? 6 : 10;", "const c = [], n = low ? 5 : 8;")
sub("lerp(0.17, 0.13, t), 0.3, Nn, { col, gi: 0.3 });", "lerp(0.17, 0.13, t), 0.42, Nn, { col, gi: 0.3 });")
sub("for (let i = 2; i < n - 1; i += 2) {     // (its crest", "for (let i = 2; i < n; i += 3) {         // (its crest")
sub("low ? [0.3] : [0.17, 0.33, 0.48]", "low ? [0.3] : [0.2, 0.42]")
sub("round((u1 - u0) / 0.46)), Q = []", "round((u1 - u0) / 0.6)), Q = []")
sub("0.09, 0.2, T, { e0: 1.25, e1: 0.75, col }); if (due(B)) yield; }", "0.09, 0.2, T, { e0: 1.25, e1: 0.75, col, sec: S5 }); if (due(B)) yield; }")
sub("curve(l, low ? 5 : 8)", "curve(l, low ? 5 : 7)")
sub("hose(B, 'chitin', P, 0.13, 0.31, UP, { col: tint(f + 9), gi: 0.4 });", "hose(B, 'chitin', P, 0.13, 0.5, UP, { col: tint(f + 9), gi: 0.4, sec: S5 });")
sub("drum(U, 'bone', [rk, yr - 0.06, 0], UP, T, [0.2, 0.2], 0.3, { col });", "drum(U, 'bone', [rk, yr - 0.06, 0], UP, T, [0.2, 0.2], 0.3, { col, low: true });")
sub("const R = B.low ? DRUM_LOW : DRUM, F = rail(R.map((q) => [p[0] + way[0] * q[0] * h, p[1] + way[1] * q[0] * h, p[2] + way[2] * q[0] * h]), side);\n  const rr", "const lo = B.low || o.low, R = lo ? DRUM_LOW : DRUM, F = rail(R.map((q) => [p[0] + way[0] * q[0] * h, p[1] + way[1] * q[0] * h, p[2] + way[2] * q[0] * h]), side);\n  const rr")
sub("return B.loft(name, F, B.low ? S6 : o.fine ? S10 : S8,", "return B.loft(name, F, lo ? S6 : o.fine ? S10 : S8,")
open(p, "w", encoding="utf-8").write(s)

p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def block(a, b, t):
    global s
    assert s.count(a) == 1 and s.count(b) >= 1, (s.count(a), s.count(b), a[:80])
    i = s.index(a); j = s.index(b, i + 1); s = s[:i] + t + s[j:]
block("  // the parts, for the ring's outer half (the inner one is the same turned round)", "  // the wall's face nearest to a bearing", "")
block("  for (let i = 0; i < nr; i++) {\n    const a = i / nr * TAU, m = spoke([X, Z], a, f), M = under(B, spoke([X, Z], a));", "  // from foot to foot a cable with the thread of light under it", r'''  // where the parts stand, for the ring's outer half and, the same turned round, its inner one
  const at = { leg: [], haunch: [], saddle: [], comb: [] }, half = (g) => (g ? [[1, 0, 0], UP, Tt] : flip);
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU; at.comb.push(spoke([X, Z], a, f).multiply(mat([R, 0, 0])));
    for (const g of [0, 1]) {
      const v = face(a, g); at.saddle.push(spoke([X, Z], a, f).multiply(mat([R, 0, 0], half(g)))); if (!v) continue;
      const d = abs(v.r - R) - wide1, w = v.n.map((q) => -q); if (d > 0.12) at.haunch.push(spoke([X, Z], v.a, f).multiply(mat([v.r, 0, 0], half(g), [d, 1, 1])));
      at.leg.push(mat([v.x, f, v.z], [w, UP, cross(w, UP)])); if (i % 2 === 0) slit(B, [v.x + v.n[0] * 0.27, f + 0.35, v.z + v.n[2] * 0.27], 0.7, v.n, acc, i % 4 ? 0.5 : 0.95);
    }
    if (i % 4 === 3) yield;
  }
  // a leg flat against the wall; the haunch: a web standing out from the wall with a flange along its edge, a metre deep and drawn in to the depth there is; the saddle's half; the comb
  const WEB = [[-0.25, 0.12, 0.25], [0.62, 0.07, 0.5], [0.82, 0.24, 0.8], [1, 0.08, 1], [1, -0.08, 1], [0.82, -0.24, 0.8], [0.62, -0.07, 0.5], [-0.25, -0.12, 0.25]], op = { sec: RIB, open: true, col: acc };
  yield* B.module('leg', at.leg, function* (b) { hose(b, 'cart', [[-0.125, 0, 0], [-0.125, 3.1, 0]], (t) => [0.12, 0.18 * (1 + 0.5 * smooth(0.14, 0, t))], 5, [0, 0, -1], op); yield; });
  yield* B.module('haunch', at.haunch, function* (b) {
    const Y = low ? [[3.02, 0.3, 0.5], [3.9, 0.92, 1], [crown - 0.9, 0.95, 0.5]] : [[3.02, 0.3, 0.5], [3.35, 0.56, 0.8], [3.95, 0.92, 1], [4.7, 1, 0.9], [crown - 0.9, 0.93, 0.4]];
    b.skin('cart', Y.length, 8, (i, j) => [-WEB[j][0] * (WEB[j][0] < 0 ? 1 : Y[i][1]), Y[i][0], WEB[j][1] * (0.75 + 0.5 * Y[i][1]), WEB[j][2] * Y[i][2]], { flip: true, col: acc }); yield;
  });
  yield* B.module('saddle', at.saddle, function* (b) { b.loft('cart', rail([[1.05, high + 0.15, 0], [0.5, high + 0.13, 0], [-0.02, crown - 0.16, 0]], [0, 0, -1]), RIB, (t) => [0.12, 0.26 - 0.06 * t], { open: true, col: acc, ao: (i) => (i < 1 ? 0.5 : 1) }); yield; });
  const foot = under1 - 0.02, thin = slot - 0.012, P = [[crown, 0.34, 0.5]], nc = low ? 2 : 4;
  for (let i = 0; i < nc; i++) { const y = lerp(crown - 0.6, foot + 0.5, i / (nc - 1)), v = lerp(0.32, 0.18, i / (nc - 1)); P.push([y + 0.22, v * 0.32, 0.55], [y, v, 1]); } P.push([foot, 0.03, 1]);
  const stand = yield* B.module('comb', at.comb, function* (b) { b.loft('bone', rail(P.map((q) => [0, q[0], 0]), [0, 0, 1]), [[1, 0, 1], [0, 1, 0.8], [-1, 0, 1], [0, -1, 0.8]], (t, i) => [thin, P[i][1]], { col: acc, ao: (i) => P[i][2] }); yield; }, { whole: true });
  for (const q of stand) { const M = under(B, q); M.loft('glow', rail([[0, foot - 0.13, 0], [0, foot + 0.02, 0]], Tt), S4, 0.036, { col: acc, gi: 1 }); sheet(M, 'glowSoft', [0, foot - 0.06, 0], [1, 0, 0], UP, 0.4, 0.4, acc, 0.6); }
  yield;
''')
open(p, "w", encoding="utf-8").write(s)

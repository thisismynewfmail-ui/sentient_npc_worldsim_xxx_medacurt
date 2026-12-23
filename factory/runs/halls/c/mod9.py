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
block("  // ---- the piers: eight ribbed shafts", "    // the collar round the slab's edge: a deep dark beam", r'''  // ---- the piers (one, drawn eight times): a fluted shaft through the whole well, a great vertebra clasped round it every metre and a half - its long process
  // raking down toward the light, its side ones up along the shaft - and from its head the ribs that carry the next ring
  const nv = 7, y0 = f - 0.35, dy = (rim - y0) / nv, T = [0, 0, 1], R = O.r;
  yield* B.module('pier', O.at.map((a) => spoke(AXIS, a)), function* (b) {
    for (let i = 0; i < nv; i++) {
      const a = y0 + i * dy, m = a + dy * 0.5, col = tint(m), w = 1 + 0.36 * smooth(5.5, 9.2, m - f);
      hose(b, 'chitin', [[R, a, 0], [R, a + dy, 0]], 0.265 * w, 2, T, { sec: LOBES, col, gi: 0.35 });
      drum(b, 'bone', [R - 0.02, m, 0], UP, T, [0.45 * w, 0.41 * w], 0.46, { col, fine: true });
      blade(b, 'bone', [R - 0.3, m + 0.04, 0], [R - TIP, m - 0.62, 0], 0.17, 0.045, 0.055, T, { bow: 0.12, col });
      for (const g of [-1, 1]) blade(b, 'bone', [R - 0.1, m + 0.05, g * 0.3 * w], [R - 0.28, m + 0.8, g * 0.52 * w], 0.09, 0.018, 0.045, [1, 0, 0], { lift: [0, 0, g], bow: 0.14, col });
      yield;
    }
    for (const g of [-1, 1]) for (const q of low ? [1] : [0.72, 1.35]) {
      const pts = []; for (let i = 0; i <= 5; i++) { const t = i / 5, u = 0.14 + (q - 0.14) * t * t; pts.push([R - 0.38 * u - 0.05 - 0.25 * sin(PI * t), lerp(f + 6.0, rim - (top1 ? 0 : 1.05), sin(t * PI / 2)), g * u * 0.93]); }
      rib(b, 'bone', pts, 0.05, 0.11, [0, 0, 1], { sec: S5, e0: 1, e1: 0.8, col: tint(f + 8) });
    }
    yield;
  });

  // ---- between them: the arcade, one arch for the short sides and one for the long ones. Two limbs of vertebrae on a dark fluted core, a process standing off every
  // other one's back, a boss with a drop of bone where they meet: whole, or not there
  for (const big of [false, true]) {
    const E = O.S.filter((S) => (S.L > 3.6) === big); if (!E.length) continue;
    const L = E[0].L, ys = f + 3.25, H = big ? 3.15 : 2.8, yk = ys + H - lancet(L, H, 0.06), N0 = [1, 0, 0], col = tint(ys + 2);
    yield* B.module(big ? 'bow' : 'bay', E.map((S) => mat(S.at(0, 0), [S.n, UP, S.t])), function* (b) {
      for (const g of [0, 1]) {
        const c = [], k = low ? 5 : 8; for (let i = 0; i <= k; i++) { const t = 0.06 + 0.44 * i / k; c.push([0, ys + lancet(L, H, t) - lancet(L, H, 0.06), g ? L * (1 - t) : L * t]); }
        const F = rail(c, N0), n = low ? 4 : big ? 8 : 7, len = F.len;
        b.loft('chitin', F, LOBES, (t) => lerp(0.15, 0.11, t), { col, gi: 0.3 }); yield;
        for (let i = 0; i < n; i++) {
          const [q, t, N] = along(F, len * (i + 0.5) / n), sg = N[1] > 0 ? 1 : -1, r = lerp(0.24, 0.18, i / n), P = (d, up = 0) => [q[0] + N[0] * sg * d, q[1] + N[1] * sg * d + up, q[2] + N[2] * sg * d];
          drum(b, 'bone', q, t, N0, [r, r * 1.12], len / n * 0.6, { col, low: true });
          if (!low && i % 2 === 0) blade(b, 'bone', P(0.12), P(0.58, 0.12), 0.11, 0.02, 0.05, N0, { n: 2, col });
        }
        yield;
      }
      drum(b, 'bone', [0, yk, L / 2], UP, N0, [0.22, 0.28], 0.4, { col: tint(yk) }); blade(b, 'bone', [0, yk - 0.12, L / 2], [0, yk - 0.85, L / 2], 0.11, 0.02, 0.1, N0, { lift: N0, col: tint(yk) }); yield;
    }, { whole: true });
  }

  // ---- the collar at the landing's edge and the balustrade over it
  for (const S of O.S) {
    const L = S.L, Nn = S.n;
''')
open(p, "w", encoding="utf-8").write(s)

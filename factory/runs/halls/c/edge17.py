p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
# ---- the debugging line out
i = s.index("    if (globalThis.DBG) {"); j = s.index("\n", i) + 1; s = s[:i] + s[j:]
# ---- the landing's collar: on the slanted sides the walked cells come up to the rail's line, the blocks' corners stick out into the well
i = s.index("    // the collar round the slab's edge: a deep dark beam"); j = s.index("    // the balustrade: a slim hand rail over the bars", i)
s = s[:i] + r'''    // the collar round the slab's edge: a deep dark beam ribbed like the arches, dark treads under the bars, a roll of vertebrae along the
    // very edge and its teeth to the light. (On the slanted sides one walks right up to the rail's line, and the blocks' corners stand out into the
    // well: there the beam lies under the floor outside the line, and reaches farther in)
    const sl = L > 3.6, e = sl ? 0.22 : 0, BEAM = sl ? [[0.42, -0.07], [-0.01, -0.06], [-0.05, 0.06], [-0.55, 0.11], [-0.84, -0.3], [-0.8, -0.78], [-0.42, -1.18], [0.42, -1.04]] : [[0.47, 0.01], [0.44, 0.07], [-0.34, 0.11], [-0.62, -0.3], [-0.58, -0.78], [-0.26, -1.18], [0.3, -1.28], [0.5, -1.04]], up = sl ? 4 : 3;
    for (const [u0, u1] of runs(B, (u, q) => S.at(u, f + q[1], q[0]), L, sl ? [[[-0.45, 0.1], 0.2], [[-0.6, -0.4], 0.3], [[0.05, -0.9], 0.25]] : [[[0.1, 0.1], 0.18], [[-0.45, -0.4], 0.3], [[0.1, -1.0], 0.25]])) {
      const n = max(1, round((u1 - u0) / 0.6)), Q = [], at = (t, y, o) => S.at(lerp(u0, u1, t), y, o);
      for (let i = 0; i < n; i++) for (const q of low ? [[0, 0.9], [0.5, 1]] : [[0, 0.86], [0.18, 1], [0.82, 1]]) Q.push([(i + q[0]) / n, q[1]]);
      Q.push([1, 0.86]);
      B.skin('chitin', Q.length, BEAM.length, (i, j) => { const k = Q[i][1], p = at(Q[i][0], f + (j < up ? BEAM[j][1] * (k < 1 && BEAM[j][1] > 0 ? 0.4 : 1) : lerp(-0.45, BEAM[j][1], k)), BEAM[j][0] * (j < up ? 1 : k)); p.push(k < 0.95 ? 0.3 : 1); return p; }, { closed: true, col: tint(f), gi: 0.4, hard: (j) => j === up - 1 });
      if (due(B)) yield;
      hose(B, 'bone', [at(0, f + 0.1, -0.52 - e), at(0.5, f + 0.1, -0.52 - e), at(1, f + 0.1, -0.52 - e)], [0.15, 0.19], (u1 - u0) / n, UP, { cut: 0.62, col: tint(f), sec: S5 });
      if (due(B)) yield;
      for (let i = 0; i < n; i++) {
        const u = (i + 0.5) / n;
        blade(B, 'bone', at(u, f + 0.02, -0.56 - e), at(u, f - 0.86, -1.0 - e), 0.14, 0.022, 0.07, S.t, { lift: Nn, bow: -0.2, n: 2, col: tint(f) });
        if (due(B)) yield;
      }
    }
''' + s[j:]
sub("const t = j / 5; pts.push(S.at(u, lerp(f + 0.12, f + 2.06, t), lerp(-0.5, 0, t * t) - 0.22 * sin(PI * t))); }", "const t = j / 5; pts.push(S.at(u, lerp(f + 0.12, f + 2.06, t), lerp(-0.5 - e, 0, t * t) - 0.22 * sin(PI * t))); }")
# ---- the Shelf Wards: the catwalk's edge
i = s.index("  // the catwalk's edge: a dark fascia,"); j = s.index("  // the vault: a rib from every pillar to the keel", i)
s = s[:i] + r'''  // the catwalk's edge: a dark fascia swelling between ribs, four a pace - they lie close along it as high as heads pass under, then bow out and up to the hand rail -,
  // a roll of bone along its top, and under its foot one line of cold light the whole length of the nave
  const E = [[0.0, 0.99, 0.5], [0.12, 0.93, 1], [0.2, 0.7, 0.9], [0.2, 0.34, 0.75], [0.1, 0.08, 0.6], [0.0, 0.0, 0.3]];
  for (const y of slabs) for (const g of [0, 1]) {
    const x = g ? x1 + 1 - W : x0 + W - 1, o = g ? x - 1 : x + 1; let a = -1;
    for (let z = z0; z <= z1 + 1; z++) {
      const on = z <= z1 && c.solid(x, y, z) && c.open(o, y, z); if (on && a < 0) a = z; if (on || a < 0) continue;
      const l = z - a, U = under(B, side(g, g ? z : a, y)), n = max(1, low ? ceil(l / 4) : l * 4); a = -1;
      for (let i0 = 0; i0 < n; i0 += 48) { const m = min(48, n - i0); U.skin('chitin', m + 1, E.length, (i, j) => { const q = low || (i0 + i) % 2 ? 1 : 0.35; return [W + 0.02 + E[j][0] * q, E[j][1], (i0 + i) / n * l, E[j][2] * (q < 1 ? 0.35 : 1)]; }, { col, gi: 0.5 }); if (due(B)) yield; }
      hose(U, 'bone', [[W + 0.1, 1.02, 0], [W + 0.1, 1.02, l / 2], [W + 0.1, 1.02, l]], [0.06, 0.09], 2, UP, { sec: S5, col }); if (due(B)) yield;
      for (let q = 0; q < l; q += 4) { const e = min(l, q + 4); U.loft('glow', rail([[W + 0.07, -0.035, q], [W + 0.07, -0.035, e]], UP), S4, 0.016, { col, gi: 0.8 }); sheet(U, 'glowSoft', [W + 0.1, -0.06, (q + e) / 2], Tz, UP, 2.6, 0.32, col, 0.34); if (due(B)) yield; }
      for (let q = 1; q < l; q += 2) B.lamp(U.at([W + 0.55, -0.35, q]), 1.5, 0.75);
    }
  }
  yield* B.module('edge', edges, function* (b) {
    const n = low ? 2 : 4;
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n * 2; rib(b, 'bone', [[W + 0.05, -0.03, t], [W + 0.17, 0.22, t], [W + 0.21, 0.62, t], [W + 0.21, 0.98, t], [W + 0.38, 1.34, t], [W + 0.34, 1.7, t], [W + 0.02, 1.99, t], [W - 0.5, 2.1, t]], 0.055, 0.07, Tz, { sec: S5, e0: 0.8, e1: 0.9, col }); yield; }
    b.loft('bone', rail([[W - 0.5, 2.1, 0], [W - 0.5, 2.1, 2]], UP), S6, [0.05, 0.075], { col }); yield;
  });
''' + s[j:]
open(p, "w", encoding="utf-8").write(s)
